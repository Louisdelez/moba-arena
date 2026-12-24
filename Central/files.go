package main

import (
	"math"
	"math/rand/v2"
	"slices"
	"sort"
	"time"
)

// Une file : une carte et une facon d'y jouer.
type DefFile struct {
	ID, Carte string
	Genre     string // rapide (aveugle), draft, classee, hasard, libre (un monde ou l'on entre et sort)
	Regle     string // classique, melee, domination, royale, arene, nuee, terres
	Equipe    int    // personnes par equipe
	Equipes   int
	GroupeMax int
	Postes    []int // haut 0, bas 1, jungle 2, milieu 3, soutien 4
	Echelle   string
	Ordi      int  // 0 : jamais d'ordinateur ; sinon, combien de fois l'attente normale avant d'en mettre
	Unique    bool // un champion ne sert qu'une fois dans toute la partie, et non dans chaque equipe
	Souple    bool // la partie prend la taille du groupe, sans ordinateur
}

func (d DefFile) places() int   { return d.Equipe * d.Equipes }
func (d DefFile) choisit() bool { return d.Genre == "draft" || d.Genre == "classee" }

var (
	postes3 = []int{1, 0, 2}
	postes5 = []int{0, 2, 3, 1, 4}

	filesDefinies = []DefFile{
		{ID: "bois_rapide", Carte: "BoisTordu", Genre: "rapide", Regle: "classique", Equipe: 3, Equipes: 2, GroupeMax: 3, Postes: postes3, Echelle: "n3v3", Ordi: 1},
		{ID: "bois_draft", Carte: "BoisTordu", Genre: "draft", Regle: "classique", Equipe: 3, Equipes: 2, GroupeMax: 3, Postes: postes3, Echelle: "n3v3", Ordi: 2},
		{ID: "bois_classee", Carte: "BoisTordu", Genre: "classee", Regle: "classique", Equipe: 3, Equipes: 2, GroupeMax: 3, Postes: postes3, Echelle: "3v3"},
		{ID: "val_rapide", Carte: "Val", Genre: "rapide", Regle: "classique", Equipe: 5, Equipes: 2, GroupeMax: 5, Postes: postes5, Echelle: "n5v5", Ordi: 1},
		{ID: "val_draft", Carte: "Val", Genre: "draft", Regle: "classique", Equipe: 5, Equipes: 2, GroupeMax: 5, Postes: postes5, Echelle: "n5v5", Ordi: 2},
		{ID: "val_classee", Carte: "Val", Genre: "classee", Regle: "classique", Equipe: 5, Equipes: 2, GroupeMax: 5, Postes: postes5, Echelle: "5v5"},
		{ID: "pont", Carte: "Pont", Genre: "hasard", Regle: "melee", Equipe: 5, Equipes: 2, GroupeMax: 5, Echelle: "pont", Ordi: 1},
		{ID: "pont_duel", Carte: "Pont", Genre: "rapide", Regle: "melee", Equipe: 1, Equipes: 2, GroupeMax: 1, Echelle: "pont", Ordi: 1},
		{ID: "cratere_rapide", Carte: "Cratere", Genre: "rapide", Regle: "domination", Equipe: 5, Equipes: 2, GroupeMax: 5, Echelle: "dominion", Ordi: 1},
		{ID: "cratere_draft", Carte: "Cratere", Genre: "draft", Regle: "domination", Equipe: 5, Equipes: 2, GroupeMax: 5, Echelle: "dominion", Ordi: 2},
		{ID: "ile", Carte: "Ile", Genre: "rapide", Regle: "royale", Equipe: 1, Equipes: 50, GroupeMax: 1, Ordi: 1, Unique: true},
		{ID: "lice", Carte: "Lice", Genre: "rapide", Regle: "arene", Equipe: 2, Equipes: 8, GroupeMax: 2, Ordi: 1, Unique: true},
		{ID: "nuee", Carte: "Nuee", Genre: "rapide", Regle: "nuee", Equipe: 4, Equipes: 1, GroupeMax: 4, Ordi: 1, Unique: true, Souple: true},
		{ID: "terres", Carte: "Terres", Genre: "libre", Regle: "terres", Equipe: 10, Equipes: 1, GroupeMax: 10},
	}
	echellesClassees = []string{"3v3", "5v5"}
	echelles         = []string{"3v3", "5v5", "n3v3", "n5v5", "pont", "dominion"}
)

type File struct {
	Def     DefFile
	Attente []*Ticket
	Moyenne float64 // secondes d'attente, moyenne glissante
}

type Ticket struct {
	G      *Groupe
	Depuis time.Time
	Avant  time.Time // file lente : pas de partie avant cette heure
	Mmr    float64
	Manque string // « hote » quand il y a assez de monde mais personne pour heberger
	Chez   int64  // choisi dans la liste : le groupe qui heberge
}

func (t *Ticket) taille() int { return len(t.G.Membres) }

// pret : tout le groupe est bien la.
func (t *Ticket) pret(now time.Time) bool {
	for _, m := range t.G.Membres {
		if m.J.L == nil || m.J.Appel != nil {
			return false
		}
	}
	return !now.Before(t.Avant)
}

func (t *Ticket) heberge() bool {
	return slices.ContainsFunc(t.G.Membres, func(m *Membre) bool { return m.J.peutHeberger() })
}

// peutHeberger : a coche la case, et ne laisse pas tomber une partie sur quatre.
func (j *Joueur) peutHeberger() bool {
	return j.Heberge && !(j.P.Interrompues >= 3 && j.P.Interrompues*4 > j.P.Hebergees)
}

func (c *Central) filesMontrees() []M {
	r := []M{}
	for _, d := range filesDefinies {
		n := 1
		switch d.Genre {
		case "draft":
			n = c.cfg.NiveauDraft
		case "classee":
			n = c.cfg.NiveauClassee
		}
		r = append(r, M{"id": d.ID, "carte": d.Carte, "genre": d.Genre, "equipe": d.Equipe, "equipes": d.Equipes, "groupe_max": d.GroupeMax, "postes": len(d.Postes) > 0, "niveau": n})
	}
	return r
}

// ------------------------------------------------------------------ Recherche
func (c *Central) cherche_(now time.Time) {
	for _, d := range filesDefinies {
		f := c.files[d.ID]
		if len(f.Attente) == 0 {
			continue
		}
		avant := map[*Ticket]string{}
		for _, t := range f.Attente {
			avant[t] = t.Manque
		}
		if d.Genre == "libre" {
			c.chercheMonde_(f, now)
		} else {
			c.ouvertes_(f, now)
			for q := c.forme_(f, now); q != nil; q = c.forme_(f, now) {
				c.appelle_(f, q, nil, nil, now)
			}
			c.comble_(f, now)
		}
		for _, t := range f.Attente { // il manque quelqu'un pour heberger : on le dit
			if t.Manque != avant[t] {
				c.ditRecherche_(t.G, "")
			}
		}
	}
}

// ecart de force accepte : il s'elargit avec l'attente.
func (d DefFile) ecart(attente time.Duration) float64 {
	s := attente.Seconds()
	if d.Genre == "classee" {
		return 80 + 2.5*s
	}
	return 150 + 8*s
}

type quatuor struct { // une partie possible
	Tickets []*Ticket
	Equipes [][]*Ticket
}

func (c *Central) forme_(f *File, now time.Time) *quatuor {
	d := f.Def
	var l []*Ticket
	for _, t := range f.Attente {
		t.Manque = ""
		if t.pret(now) {
			l = append(l, t)
		}
	}
	sort.SliceStable(l, func(i, j int) bool { return l[i].Depuis.Before(l[j].Depuis) })
	public := c.serveurLibre_(d) != nil
	for _, a := range l {
		pres := []*Ticket{}
		for _, t := range l {
			if t != a && d.ensemble(a, t, now) {
				pres = append(pres, t)
			}
		}
		sort.SliceStable(pres, func(i, j int) bool {
			return a.loin(pres[i], now) < a.loin(pres[j], now)
		})
		hote := public || a.heberge()
		if !hote { // quelqu'un d'autre peut heberger : il passe devant
			if i := slices.IndexFunc(pres, (*Ticket).heberge); i >= 0 {
				h := pres[i]
				pres = append([]*Ticket{h}, append(slices.Clone(pres[:i]), pres[i+1:]...)...)
				hote = true
			}
		}
		q := remplit(d, append([]*Ticket{a}, pres...), true)
		if q == nil && d.Ordi > 0 && now.Sub(a.Depuis) >= time.Duration(d.Ordi)*secondes(c.cfg.Ordinateurs) {
			q = remplit(d, append([]*Ticket{a}, pres...), false)
		}
		if q == nil {
			continue
		}
		if !hote || (!public && !slices.ContainsFunc(q.Tickets, (*Ticket).heberge)) {
			a.Manque = "hote"
			continue
		}
		return q
	}
	return nil
}

// ensemble : ces deux groupes peuvent se trouver dans la meme partie. Qui a choisi une partie dans la liste y va, sans regarder les forces.
func (d DefFile) ensemble(a, b *Ticket, now time.Time) bool {
	if fache_(a, b) {
		return false
	}
	return a.Chez == b.G.ID || b.Chez == a.G.ID || math.Abs(a.Mmr-b.Mmr) <= math.Min(d.ecart(now.Sub(a.Depuis)), d.ecart(now.Sub(b.Depuis)))
}

// loin : le plus petit passe devant. D'abord ceux qui se sont choisis, a la fin ceux qui ont choisi quelqu'un d'autre.
func (a *Ticket) loin(t *Ticket, now time.Time) float64 {
	v := math.Abs(t.Mmr-a.Mmr) - 3*now.Sub(t.Depuis).Seconds()
	switch {
	case t.Chez == a.G.ID || a.Chez == t.G.ID:
		v -= 1e6
	case t.Chez != 0:
		v += 1e6
	}
	return v
}

func fache_(a, b *Ticket) bool {
	for _, x := range a.G.Membres {
		for _, y := range b.G.Membres {
			if x.J.Bloques[y.J.ID] || y.J.Bloques[x.J.ID] {
				return true
			}
		}
	}
	return false
}

// remplit prend des groupes dans l'ordre donne ; le premier y est toujours. Sans « plein », l'ordinateur prendra les places vides.
func remplit(d DefFile, l []*Ticket, plein bool) *quatuor {
	reste := make([]int, d.Equipes)
	for i := range reste {
		reste[i] = d.Equipe
	}
	eq := make([][]*Ticket, d.Equipes)
	if d.Equipes != 2 { // beaucoup de petites equipes, ou une seule : la premiere qui a la place
		q := &quatuor{}
		n := 0
		for _, t := range l {
			best := -1
			for i := range reste {
				if reste[i] >= t.taille() && (best < 0 || reste[i] < reste[best]) {
					best = i
				}
			}
			if best >= 0 {
				reste[best] -= t.taille()
				eq[best] = append(eq[best], t)
				q.Tickets = append(q.Tickets, t)
				n += t.taille()
			}
		}
		if n < d.places() && plein || n == 0 {
			return nil
		}
		q.Equipes = eq
		return q
	}
	// Deux equipes : on cherche une combinaison exacte, sans y passer la nuit
	pas := 0
	var pris []*Ticket
	var fouille func(i, a, b int) bool
	fouille = func(i, a, b int) bool {
		if a == 0 && b == 0 {
			return true
		}
		if pas++; i >= len(l) || pas > 4000 {
			return false
		}
		s := l[i].taille()
		pris = append(pris, l[i])
		if s <= a && fouille(i+1, a-s, b) {
			return true
		}
		if s <= b && a != b && fouille(i+1, a, b-s) {
			return true
		}
		pris = pris[:len(pris)-1]
		return i > 0 && fouille(i+1, a, b)
	}
	if !fouille(0, d.Equipe, d.Equipe) {
		if plein {
			return nil
		}
		pris = nil
		a, b := d.Equipe, d.Equipe
		for _, t := range l {
			if s := t.taille(); s <= a && (a >= b || s > b) {
				a, pris = a-s, append(pris, t)
			} else if s <= b {
				b, pris = b-s, append(pris, t)
			}
		}
	}
	return &quatuor{Tickets: pris, Equipes: partage(d, pris)}
}

// partage fait les deux equipes les plus egales : meme nombre, meme force, et une chance que chacun ait son poste.
func partage(d DefFile, l []*Ticket) [][]*Ticket {
	mieux, note := 0, math.Inf(1)
	for m := 0; m < 1<<max(0, len(l)-1); m++ {
		var n [2]int
		var s [2]float64
		var e [2][]*Membre
		for i, t := range l {
			k := m >> i & 1
			n[k] += t.taille()
			// un groupe entraine ensemble vaut un peu plus que la somme de ses membres
			s[k] += (t.Mmr + 12*float64(t.taille()-1)) * float64(t.taille())
			e[k] = append(e[k], t.G.Membres...)
		}
		if n[0] > d.Equipe || n[1] > d.Equipe {
			continue
		}
		v := 400 * math.Abs(float64(n[0]-n[1]))
		if n[0] > 0 && n[1] > 0 {
			v += math.Abs(s[0]/float64(n[0]) - s[1]/float64(n[1]))
		}
		if len(d.Postes) > 0 {
			_, c0 := attribue(d.Postes, e[0])
			_, c1 := attribue(d.Postes, e[1])
			v += 12 * (c0 + c1)
		}
		if v < note {
			mieux, note = m, v
		}
	}
	r := make([][]*Ticket, 2)
	cote := rand.IntN(2) // bleu ou rouge : au hasard
	for i, t := range l {
		k := (mieux>>i&1 + cote) % 2
		r[k] = append(r[k], t)
	}
	return r
}

// attribue donne a chacun un poste de la liste, au mieux de ses deux souhaits. Rend l'indice de place de chaque membre.
func attribue(postes []int, l []*Membre) ([]int, float64) {
	mieux, note := make([]int, len(l)), math.Inf(1)
	cours := make([]int, len(l))
	pris := make([]bool, len(postes))
	var essaie func(i int, v float64)
	essaie = func(i int, v float64) {
		if v >= note {
			return
		}
		if i == len(l) {
			note = v
			copy(mieux, cours)
			return
		}
		for k, p := range postes {
			if pris[k] {
				continue
			}
			x := 6.0
			switch {
			case l[i].Postes[0] == p:
				x = 0
			case l[i].Postes[0] < 0:
				x = 0.2
			case l[i].Postes[1] == p:
				x = 1
			case l[i].Postes[1] < 0:
				x = 2
			}
			pris[k], cours[i] = true, k
			essaie(i+1, v+x)
			pris[k] = false
		}
	}
	essaie(0, 0)
	if math.IsInf(note, 1) {
		note = 0
	}
	return mieux, note
}

// ------------------------------------------------------------------ « Partie trouvee »
type Appel struct {
	ID      int64
	F       *File
	Tickets []*Ticket
	Equipes [][]*Ticket
	Fin     time.Time
	Oui     map[int64]bool
	P       *Partie  // une place dans une partie deja commencee
	S       *Serveur // une place dans une partie ouverte par quelqu'un
	Equipe  int
}

func (a *Appel) membres(f func(*Joueur)) {
	for _, t := range a.Tickets {
		for _, m := range t.G.Membres {
			f(m.J)
		}
	}
}

func (a *Appel) total() (n int) { a.membres(func(*Joueur) { n++ }); return }

func (c *Central) appelle_(f *File, q *quatuor, p *Partie, s *Serveur, now time.Time) *Appel {
	a := &Appel{ID: c.numero_(), F: f, Tickets: q.Tickets, Equipes: q.Equipes, P: p, S: s, Fin: now.Add(secondes(c.cfg.Accepter)), Oui: map[int64]bool{}}
	for _, t := range q.Tickets {
		f.Attente = slices.DeleteFunc(f.Attente, func(x *Ticket) bool { return x == t })
		f.note(now.Sub(t.Depuis))
	}
	a.membres(func(j *Joueur) { j.Appel = a })
	c.appels_(a)
	time.AfterFunc(secondes(c.cfg.Accepter)+300*time.Millisecond, func() { // un peu de marge pour le trajet
		c.mu.Lock()
		defer c.mu.Unlock()
		c.finAppel_(a)
	})
	return a
}

func (f *File) note(d time.Duration) {
	if f.Moyenne == 0 {
		f.Moyenne = d.Seconds()
	} else {
		f.Moyenne += (d.Seconds() - f.Moyenne) * 0.15
	}
}

func (c *Central) appels_(a *Appel) {
	a.membres(func(j *Joueur) {
		j.L.Dit(M{"t": "trouvee", "appel": a.ID, "file": a.F.Def.ID, "reste": max(0, time.Until(a.Fin).Milliseconds()), "duree": c.cfg.Accepter, "oui": len(a.Oui), "total": a.total(), "moi": a.Oui[j.ID], "en_cours": a.P != nil})
	})
}

func (c *Central) repondAppel(j *Joueur, oui bool) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	a := j.Appel
	if a == nil {
		return Dit("Trop tard : cette partie est déjà partie")
	}
	if !oui {
		c.finAppel_(a, j.ID)
		return nil
	}
	a.Oui[j.ID] = true
	c.appels_(a)
	if len(a.Oui) == a.total() {
		c.finAppel_(a)
	}
	return nil
}

// finAppel : tout le monde a dit oui, ou le temps est passe, ou quelqu'un a refuse. Les autres reprennent leur place en tete de file.
func (c *Central) finAppel_(a *Appel, refus ...int64) {
	vivant := false
	a.membres(func(j *Joueur) { vivant = vivant || j.Appel == a })
	if !vivant {
		return
	}
	a.membres(func(j *Joueur) { j.Appel = nil })
	if a.S != nil {
		a.S.Promis = max(0, a.S.Promis-a.total())
	}
	if len(refus) == 0 && len(a.Oui) == a.total() {
		if a.S != nil {
			c.entreOuverte_(a)
		} else if a.P != nil {
			c.prendPlace_(a)
		} else {
			c.nouvellePartie_(a)
		}
		return
	}
	for _, t := range a.Tickets {
		fautifs := []*Joueur{}
		for _, m := range t.G.Membres {
			if !a.Oui[m.J.ID] && (len(refus) == 0 || slices.Contains(refus, m.J.ID)) {
				fautifs = append(fautifs, m.J)
			}
		}
		if len(fautifs) == 0 && c.groupes[t.G.ID] == t.G && t.G.Ticket == t {
			a.F.Attente = append(a.F.Attente, t)
			c.ditRecherche_(t.G, "Quelqu’un n’a pas accepté : la recherche continue")
			continue
		}
		t.G.Ticket = nil
		c.ditGroupe_(t.G)
		for _, m := range t.G.Membres {
			m.J.L.Dit(M{"t": "arret", "motif": "Partie refusée"})
			c.notifie_(m.J)
		}
		for _, j := range fautifs {
			c.puni_(j.ID, func(p *Profil, now time.Time) {
				p.Refus = redescend(p.Refus, p.RefusQuand, now, 24*time.Hour) + 1
				p.RefusQuand = &now
				if p.Refus >= 3 { // une fois ou deux, cela arrive a tout le monde
					bloqueJusqua(p, now, time.Duration(min(30, 2*(p.Refus-2)))*time.Minute)
				}
			})
		}
	}
}

func bloqueJusqua(p *Profil, now time.Time, d time.Duration) {
	f := now.Add(d)
	if p.Bloque == nil || p.Bloque.Before(f) {
		p.Bloque = &f
	}
}

// ------------------------------------------------------------------ Parties commencees avec l'ordinateur : ceux qui arrivent prennent ses places
const placesOuvertes = 8 * time.Minute

// libres : les places que l'ordinateur tient dans cette equipe, et que l'on peut encore lui prendre.
func (p *Partie) libres(equipe int, now time.Time) (n int) {
	d := p.Def
	if p.Ouverte || d.Genre != "rapide" && d.Genre != "hasard" || d.Souple {
		return 0
	}
	switch p.Etat {
	case enChoix:
		if p.C == nil || p.C.Phase != "choix" || p.C.Fin.Sub(now) < 25*time.Second {
			return 0
		}
	case enJeu:
		if d.Equipes != 2 || now.Sub(p.Debut) > placesOuvertes || p.S == nil {
			return 0
		}
	default:
		return 0
	}
	for _, s := range p.Sieges {
		if s.Equipe == equipe && s.Compte == 0 && !s.Garde {
			n++
		}
	}
	return
}

func (p *Partie) accueille(now time.Time) (n int) {
	for e := range p.Def.Equipes {
		n += p.libres(e, now)
	}
	return
}

func (c *Central) comble_(f *File, now time.Time) {
	d := f.Def
	for _, p := range c.parties {
		if p.Def.ID != d.ID {
			continue
		}
		for e := 0; e < d.Equipes; e++ {
			vides := p.libres(e, now)
			for _, t := range slices.Clone(f.Attente) {
				if vides < t.taille() || !t.pret(now) || now.Sub(t.Depuis) < 4*time.Second {
					continue
				}
				n := t.taille()
				for _, s := range p.Sieges {
					if n > 0 && s.Equipe == e && s.Compte == 0 && !s.Garde {
						s.Garde = true
						n--
					}
				}
				vides -= t.taille()
				a := c.appelle_(f, &quatuor{Tickets: []*Ticket{t}, Equipes: [][]*Ticket{{t}}}, p, nil, now)
				a.Equipe = e
				time.AfterFunc(secondes(c.cfg.Accepter)+time.Second, func() { // les places promises et non prises redeviennent libres
					c.mu.Lock()
					defer c.mu.Unlock()
					if c.parties[p.ID] == p {
						for _, s := range p.Sieges {
							s.Garde = false
						}
					}
				})
			}
		}
	}
}

// ------------------------------------------------------------------ Mondes de survie : on entre dans le premier qui a de la place, ou l'on ouvre le sien
func (c *Central) chercheMonde_(f *File, now time.Time) {
	for _, t := range slices.Clone(f.Attente) {
		if !t.pret(now) {
			continue
		}
		var s *Serveur
		for _, x := range c.serveurs {
			if x.Carte == f.Def.Carte && !x.Amis && x.P == nil && x.ouvert() && x.Joueurs+t.taille() <= x.Places && (s == nil || x.Joueurs > s.Joueurs) {
				s = x
			}
		}
		if s == nil {
			t.Manque = ""
			if h := slices.IndexFunc(t.G.Membres, func(m *Membre) bool { return m.J.peutHeberger() }); h >= 0 && now.Sub(t.Depuis) > 5*time.Second && !t.G.Ouvre {
				t.G.Ouvre = true
				t.G.Membres[h].J.L.Dit(M{"t": "heberge_monde"})
			} else if h < 0 {
				t.Manque = "hote"
			}
			continue
		}
		f.Attente = slices.DeleteFunc(f.Attente, func(x *Ticket) bool { return x == t })
		f.note(now.Sub(t.Depuis))
		t.G.Ticket, t.G.Ouvre = nil, false
		for _, m := range t.G.Membres {
			if m.J.ID == s.Hote { // il y est deja, sans passer par le relais
				continue
			}
			m.J.Serveur = s.ID
			s.Joueurs++
			m.J.L.Dit(c.entree_(s, m.J, -1, true))
			c.notifie_(m.J)
		}
		c.ditGroupe_(t.G)
	}
}
