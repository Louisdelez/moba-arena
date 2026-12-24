package main

import (
	"math/rand/v2"
	"slices"
	"time"
)

// La selection des champions. Trois facons :
//
//	rapide : tout le monde choisit en meme temps, sans voir ceux d'en face, puis dix secondes pour se preparer
//	draft et classee : on annonce, on bannit tous ensemble, on decouvre les bannissements, on choisit chacun son tour, puis on echange
//	hasard : des champions tires au sort, un banc commun et deux relances
const (
	dureeDeclare = 15 * time.Second
	dureeBan     = 30 * time.Second
	dureeRevele  = 5 * time.Second
	dureeTour    = 30 * time.Second
	dureeFinal   = 30 * time.Second
	dureeAveugle = 60 * time.Second
	dureeHasard  = 45 * time.Second
	dureePret    = 10 * time.Second
)

type Tour struct{ Equipe, Nombre int }

// ordreDraft : bleu 1, rouge 2, bleu 2, ... et le dernier rouge seul.
func ordreDraft(n int) []Tour {
	r := []Tour{{0, 1}}
	fait := [2]int{1, 0}
	for e := 1; fait[0] < n || fait[1] < n; e = 1 - e {
		if k := min(2, n-fait[e]); k > 0 {
			r = append(r, Tour{e, k})
			fait[e] += k
		}
	}
	return r
}

type Choix struct {
	Phase    string // declare, ban, revele, tour, choix, final
	Debut    time.Time
	Fin      time.Time
	Tour     int
	Tours    []Tour
	Bancs    [2][]int
	Echanges map[[2]int]bool // qui propose a qui
	Ordis    time.Time       // quand l'ordinateur jouera
	rythme   float64
}

func (c *Choix) phase(nom string, now time.Time, d time.Duration) {
	c.Phase, c.Debut, c.Fin = nom, now, now.Add(c.vite(d))
	c.Ordis = now.Add(c.vite(time.Duration(2500+rand.IntN(3000)) * time.Millisecond))
}

func (c *Choix) vite(d time.Duration) time.Duration { return time.Duration(float64(d) * c.rythme) }

func (c *Central) commenceChoix_(p *Partie, now time.Time) {
	x := &Choix{Echanges: map[[2]int]bool{}, rythme: c.cfg.Rythme}
	p.C = x
	switch {
	case p.Def.choisit():
		x.Tours = ordreDraft(p.Def.Equipe)
		x.phase("declare", now, dureeDeclare)
	case p.Def.Genre == "hasard":
		for _, s := range p.Sieges {
			s.Hero, s.Relances = p.pioche(s), 2
			s.Verrou = s.Compte == 0
		}
		x.phase("choix", now, dureeHasard)
	default:
		x.phase("choix", now, dureeAveugle)
	}
	c.ditChoix_(p)
}

// convient : 3 pour le poste reve d'un champion, 0 pour un poste ou il n'a rien a faire. Les memes regles que dans le jeu.
func convient(h, poste int) int {
	r := roles[h] | 0x20
	loin := roles[h]&0x20 == 0
	v := func(m map[byte]int) int { return m[r] }
	switch poste {
	case 0:
		return v(map[byte]int{'c': 3, 'k': 3, 'a': 1, 'm': 1})
	case 1:
		return v(map[byte]int{'t': 3, 'm': 1})
	case 2:
		if loin || r == 's' {
			return 0
		}
		return v(map[byte]int{'a': 3, 'c': 3, 't': 2, 'm': 2, 'k': 2})
	case 3:
		return v(map[byte]int{'m': 3, 'a': 3, 't': 1})
	case 4:
		return v(map[byte]int{'s': 3, 'k': 2, 'm': 1})
	}
	return 3
}

func valable(h int) bool { return h >= 0 && h < nbHeros }

// indisponible : banni, ou deja pris la ou il ne peut servir qu'une fois.
func (p *Partie) indisponible(h int, s *Siege) bool {
	for _, x := range p.Sieges {
		if p.Def.choisit() && x.BanOk && x.Ban == h {
			return true
		}
		if x != s && x.Hero == h && (x.Verrou || p.Def.Genre == "hasard") && (x.Equipe == s.Equipe || p.Def.choisit() || p.Def.Unique || p.Def.Genre == "hasard") {
			return true
		}
	}
	return p.C != nil && p.Def.Genre == "hasard" && (slices.Contains(p.C.Bancs[0], h) || slices.Contains(p.C.Bancs[1], h))
}

func (p *Partie) pioche(s *Siege) int {
	bons, tous := []int{}, []int{}
	for h := range nbHeros {
		if p.indisponible(h, s) {
			continue
		}
		tous = append(tous, h)
		if s.Poste >= 0 && convient(h, s.Poste) == 3 {
			bons = append(bons, h)
		}
	}
	if len(bons) > 0 {
		return bons[rand.IntN(len(bons))]
	}
	if len(tous) == 0 {
		return rand.IntN(nbHeros)
	}
	return tous[rand.IntN(len(tous))]
}

// actifs : ceux dont c'est le tour.
func (p *Partie) actifs() []*Siege {
	x := p.C
	if x == nil || x.Phase != "tour" || x.Tour >= len(x.Tours) {
		return nil
	}
	n := 0 // places deja servies dans cette equipe
	for _, t := range x.Tours[:x.Tour] {
		if t.Equipe == x.Tours[x.Tour].Equipe {
			n += t.Nombre
		}
	}
	r := []*Siege{}
	for _, s := range p.Sieges {
		if s.Equipe == x.Tours[x.Tour].Equipe {
			if n--; n < 0 && len(r) < x.Tours[x.Tour].Nombre {
				r = append(r, s)
			}
		}
	}
	return r
}

// avanceChoix fait jouer l'ordinateur et passe a la suite quand c'est le moment.
func (c *Central) avanceChoix_(p *Partie, now time.Time) {
	x := p.C
	change := false
	if now.After(x.Ordis) {
		x.Ordis = now.Add(x.vite(time.Duration(1500+rand.IntN(2500)) * time.Millisecond))
		for _, s := range p.Sieges { // un a la fois, comme des gens
			if s.Compte != 0 || s.Garde {
				continue
			}
			if x.Phase == "ban" && !s.BanOk {
				s.Ban, s.BanOk = -1, true
				if rand.IntN(4) > 0 {
					s.Ban = rand.IntN(nbHeros)
				}
				change = true
				break
			}
			if !s.Verrou && (x.Phase == "choix" && len(p.Sieges) <= 10 || x.Phase == "tour" && slices.Contains(p.actifs(), s)) {
				s.Hero, s.Verrou = p.pioche(s), true
				change = true
				break
			}
		}
	}
	fini := !now.Before(x.Fin)
	tous := func(l []*Siege, f func(*Siege) bool) bool {
		return !slices.ContainsFunc(l, func(s *Siege) bool { return !f(s) })
	}
	switch x.Phase {
	case "declare":
		if fini {
			x.phase("ban", now, dureeBan)
			change = true
		}
	case "ban":
		if fini || tous(p.Sieges, func(s *Siege) bool { return s.BanOk }) {
			for _, s := range p.Sieges { // un bannissement montre mais pas confirme compte quand meme
				s.BanOk = true
			}
			for _, s := range p.Sieges { // et l'on n'annonce plus un champion banni
				if s.Vise >= 0 && p.indisponible(s.Vise, s) {
					s.Vise = -1
				}
			}
			x.phase("revele", now, dureeRevele)
			change = true
		}
	case "revele":
		if fini {
			x.phase("tour", now, dureeTour)
			change = true
		}
	case "tour":
		l := p.actifs()
		if tous(l, func(s *Siege) bool { return s.Verrou }) {
			x.Tour++
			change = true
			if x.Tour < len(x.Tours) {
				x.phase("tour", now, dureeTour)
			} else {
				x.phase("final", now, dureeFinal)
			}
		} else if fini {
			coupables := []int64{}
			for _, s := range l {
				if s.Compte == 0 {
					s.Hero, s.Verrou = p.pioche(s), true
				} else if !s.Verrou {
					coupables = append(coupables, s.Compte)
				}
			}
			if len(coupables) > 0 {
				c.esquive_(p, coupables, "Un champion n’a pas été choisi à temps")
				return
			}
		}
	case "choix":
		hasard := p.Def.Genre == "hasard"
		if fini || (!hasard && tous(p.Sieges, func(s *Siege) bool { return s.Verrou || s.Compte == 0 && !s.Garde })) {
			for _, s := range p.Sieges {
				if s.Verrou {
					continue
				}
				if s.Compte != 0 {
					if h := s.Vise; valable(h) && !hasard && !p.indisponible(h, s) {
						s.Hero = h
					} else if !valable(s.Hero) {
						s.Hero = p.pioche(s)
					}
					s.Verrou = true
				} else if len(p.Sieges) <= 10 {
					s.Hero, s.Verrou = p.pioche(s), true
				}
			}
			if hasard {
				c.lance_(p, now)
				return
			}
			x.phase("final", now, dureePret)
			change = true
		}
	case "final":
		if fini {
			c.lance_(p, now)
			return
		}
	}
	if change {
		c.ditChoix_(p)
	}
}

// ------------------------------------------------------------------ Ce que chacun fait
func (c *Central) choisit(j *Joueur, e *Entrant) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	p := c.dansPartie[j.ID]
	if p == nil || p.Etat != enChoix || p.C == nil {
		return Dit("La sélection est terminée")
	}
	s, x, now := p.siege(j.ID), p.C, time.Now()
	hasard := p.Def.Genre == "hasard"
	switch e.T {
	case "choix_quitte":
		c.esquive_(p, []int64{j.ID}, j.Pseudo+" a quitté la sélection")
		return nil
	case "choix_dit":
		t := propre(e.Texte, 200)
		if t == "" || !j.dits.prend(1, 1, 8, now) {
			return nil
		}
		for _, o := range p.Sieges {
			if o.Equipe == s.Equipe && o.Compte != 0 {
				if v := c.joueurs[o.Compte]; v != nil && !v.Bloques[j.ID] {
					v.L.Dit(M{"t": "choix_message", "siege": s.Num, "pseudo": p.nomPour(s, o), "texte": t})
				}
			}
		}
		return nil
	case "choix_vise":
		if s.Verrou || hasard || e.Hero >= nbHeros {
			return nil
		}
		s.Vise = max(-1, e.Hero)
	case "choix_ban":
		if x.Phase != "ban" || s.BanOk {
			return nil
		}
		s.Ban = -1
		if valable(e.Hero) {
			s.Ban = e.Hero
		}
		s.BanOk = e.Oui // sans « oui », il n'est que montre aux allies
	case "choix_verrou":
		if s.Verrou || hasard || !valable(e.Hero) || !(x.Phase == "choix" || slices.Contains(p.actifs(), s)) {
			return nil
		}
		if p.indisponible(e.Hero, s) {
			return Dit("Ce champion n’est plus disponible")
		}
		s.Hero, s.Vise, s.Verrou, s.Chroma = e.Hero, e.Hero, true, 0
	case "choix_tenue":
		if e.Chroma >= 0 && e.Chroma <= nbChromas {
			s.Chroma = e.Chroma // le jeu ne montre que les tenues du joueur ; « possede » le verifie ici
			if s.Chroma > 0 && !j.Tenues[[2]int{s.Hero, s.Chroma}] {
				s.Chroma = 0
			}
		}
		if len(e.Sorts) == 2 && e.Sorts[0] != e.Sorts[1] && min(e.Sorts[0], e.Sorts[1]) >= 0 && max(e.Sorts[0], e.Sorts[1]) < 32 {
			s.Sorts = [2]int{e.Sorts[0], e.Sorts[1]}
		}
		if e.Page != "" && len(e.Page) <= 600 {
			s.Page = propre(e.Page, 400)
		}
	case "choix_relance":
		if !hasard || s.Relances <= 0 {
			return nil
		}
		s.Relances--
		b := &x.Bancs[s.Equipe]
		v := s.Hero
		*b = append(*b, v)
		s.Hero, s.Chroma = p.pioche(s), 0
	case "choix_banc":
		b := &x.Bancs[s.Equipe]
		i := slices.Index(*b, e.Hero)
		if !hasard || i < 0 {
			return nil
		}
		(*b)[i], s.Hero, s.Chroma = s.Hero, e.Hero, 0
	case "choix_echange":
		o := (*Siege)(nil)
		if e.ID >= 0 && int(e.ID) < len(p.Sieges) {
			o = p.Sieges[e.ID]
		}
		if o == nil || o == s || o.Equipe != s.Equipe || !s.Verrou && !hasard || !o.Verrou && !hasard {
			return nil
		}
		a, b := [2]int{s.Num, o.Num}, [2]int{o.Num, s.Num}
		switch {
		case !e.Oui:
			delete(x.Echanges, a)
			delete(x.Echanges, b)
		case x.Echanges[b] || o.Compte == 0: // l'ordinateur dit toujours oui
			s.Hero, o.Hero, s.Chroma, o.Chroma = o.Hero, s.Hero, 0, 0
			for k := range x.Echanges {
				if k[0] == s.Num || k[1] == s.Num || k[0] == o.Num || k[1] == o.Num {
					delete(x.Echanges, k)
				}
			}
		default:
			x.Echanges[a] = true
		}
	}
	c.ditChoix_(p)
	c.avanceChoix_(p, now)
	return nil
}

// ------------------------------------------------------------------ Ce que chacun voit
// nomPour : en draft et en classe, on ne sait pas contre qui l'on joue avant que la partie commence.
func (p *Partie) nomPour(s, moi *Siege) string {
	if s.Compte == 0 {
		return ""
	}
	if s.Equipe != moi.Equipe {
		return ""
	}
	return s.Pseudo
}

func (c *Central) ficheChoix_(p *Partie, moi *Siege) M {
	x := p.C
	l := []M{}
	bans := [][]int{{}, {}}
	reveles := x.Phase != "declare" && x.Phase != "ban"
	for _, s := range p.Sieges {
		ami := s.Equipe == moi.Equipe
		if !ami && !p.Def.choisit() {
			continue // en face : rien, pas meme ce qui est pris
		}
		m := M{"siege": s.Num, "equipe": s.Equipe, "poste": -1, "pseudo": p.nomPour(s, moi), "ordi": s.Compte == 0, "hero": -1, "vise": -1, "verrou": s.Verrou}
		if ami {
			m["poste"], m["vise"], m["chroma"], m["sorts"], m["icone"], m["relances"] = s.Poste, s.Vise, s.Chroma, s.Sorts, s.Icone, s.Relances
			if s.Compte != 0 && c.joueurs[s.Compte] == nil {
				m["absent"] = true
			}
		}
		if ami && p.Def.Genre == "hasard" || s.Verrou {
			m["hero"] = s.Hero
		}
		if p.Def.choisit() {
			m["ban_ok"] = s.BanOk
			if ami || reveles {
				m["ban"] = s.Ban
			} else {
				m["ban"] = -1
			}
			if reveles && s.Equipe < 2 {
				bans[s.Equipe] = append(bans[s.Equipe], s.Ban)
			}
		}
		l = append(l, m)
	}
	pris := []int{}
	if p.Def.Unique { // ces modes n'ont pas de camps fixes : on sait seulement ce qui n'est plus libre
		for _, s := range p.Sieges {
			if s.Equipe != moi.Equipe && s.Verrou && s.Hero >= 0 {
				pris = append(pris, s.Hero)
			}
		}
	}
	tour := []int{}
	for _, s := range p.actifs() {
		tour = append(tour, s.Num)
	}
	ech := [][2]int{}
	for k := range x.Echanges {
		if p.Sieges[k[0]].Equipe == moi.Equipe {
			ech = append(ech, k)
		}
	}
	m := M{"t": "choix", "partie": p.ID, "file": p.Def.ID, "carte": p.Def.Carte, "genre": p.Def.Genre, "phase": x.Phase, "reste": max(0, time.Until(x.Fin).Milliseconds()), "duree": x.Fin.Sub(x.Debut).Milliseconds(), "moi": moi.Num, "sieges": l, "bans": bans, "tour": tour, "tours": x.Tours, "tour_i": x.Tour, "echanges": ech, "pris": pris, "places": len(p.Sieges), "personnes": p.personnes()}
	if p.Def.Genre == "hasard" {
		m["banc"] = append([]int{}, x.Bancs[moi.Equipe]...)
	}
	return m
}

func (c *Central) ditChoix_(p *Partie) {
	for _, s := range p.Sieges {
		if s.Compte != 0 {
			if j := c.joueurs[s.Compte]; j != nil && j.L != nil {
				j.L.Dit(c.ficheChoix_(p, s))
			}
		}
	}
}
