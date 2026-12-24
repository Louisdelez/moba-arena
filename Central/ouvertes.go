package main

import (
	"context"
	"fmt"
	"slices"
	"sort"
	"time"
)

// Une seule liste de parties par mode. A la main, on y choisit ; la recherche automatique y choisit pour nous.
// Une partie ouverte par quelqu'un compte comme les autres : experience, maitrise, honneur, et l'on y revient si l'on en sort.

const (
	modsApres  = 15 * time.Second // une partie avec des mods : seulement si rien d'autre ne vient
	eviteDuree = 10 * time.Minute
	cheminMax  = 25 * time.Second
)

// fileOuverte : de quelle file releve une partie ouverte sur cette carte, avec tant de places.
func fileOuverte(carte string, places int) (r DefFile, la bool) {
	for _, d := range filesDefinies {
		if d.Carte == carte && (d.Genre == "rapide" || d.Genre == "hasard") && (!la || d.places() == places) {
			r, la = d, true
		}
	}
	return
}

// enChemin : ceux que le service vient d'y envoyer, et que le serveur ne voit pas encore.
func (c *Central) enChemin_(s *Serveur, now time.Time) (n int) {
	for id, k := range s.Canaux {
		if j := c.joueurs[id]; j != nil && j.Serveur == s.ID && now.Sub(k.cree) < cheminMax && !slices.Contains(s.Presents, id) {
			n++
		}
	}
	return
}

// placesOuverte : combien de personnes peuvent encore entrer et jouer tout de suite, ou a la partie qui se prepare.
func (c *Central) placesOuverte_(s *Serveur, now time.Time) int {
	if !s.ouvert() || s.pris() || s.Amis { // une partie privee n'est que pour les amis : la recherche n'y envoie personne
		return 0
	}
	n := 0
	switch s.Etape {
	case "", "salon":
		n = s.Places - s.Joueurs
	case "partie": // commencee depuis peu : on prend la place de l'ordinateur
		if p := s.P; p != nil && p.Def.Equipes == 2 && now.Sub(p.Debut) < placesOuvertes {
			for _, x := range p.Sieges {
				if x.Compte == 0 {
					n++
				}
			}
		}
	}
	return n - s.Promis - c.enChemin_(s, now)
}

// serveurOuvert : la partie de la liste qui convient le mieux a ce groupe. Celle qui se prepare d'abord, puis la plus remplie.
func (c *Central) serveurOuvert_(d DefFile, t *Ticket, now time.Time) *Serveur {
	var r *Serveur
	mieux := 0
	for _, s := range c.serveurs {
		if x, la := fileOuverte(s.Carte, s.Places); !la || x.ID != d.ID || c.placesOuverte_(s, now) < t.taille() {
			continue
		}
		if s.Auto && s.Joueurs == 0 || s.Mods != "" && now.Sub(t.Depuis) < modsApres { // un serveur public vide attend une partie entiere
			continue
		}
		if slices.ContainsFunc(t.G.Membres, func(m *Membre) bool {
			q, vu := m.J.Evite[s.ID]
			return m.J.ID == s.Hote || vu && now.Sub(q) < eviteDuree || s.Version != "" && m.J.Version != "" && s.Version != m.J.Version || c.facheIci_(s, m.J)
		}) {
			continue
		}
		n := 1 + s.Joueurs
		if s.Etape != "partie" {
			n += 1000
		}
		if s.Mods != "" {
			n -= 5000
		}
		if r == nil || n > mieux || n == mieux && s.ID < r.ID {
			r, mieux = s, n
		}
	}
	return r
}

// facheIci : quelqu'un de cette partie l'a bloque, ou l'inverse.
func (c *Central) facheIci_(s *Serveur, j *Joueur) bool {
	return slices.ContainsFunc(append([]int64{s.Hote}, s.Presents...), func(id int64) bool {
		o := c.joueurs[id]
		return j.Bloques[id] || o != nil && o.Bloques[j.ID]
	})
}

// ouvertes : avant de monter une partie de plus, la recherche remplit celles qui sont ouvertes.
func (c *Central) ouvertes_(f *File, now time.Time) {
	if f.Def.Genre != "rapide" && f.Def.Genre != "hasard" {
		return
	}
	for _, t := range slices.Clone(f.Attente) {
		if !t.pret(now) {
			continue
		}
		if s := c.serveurOuvert_(f.Def, t, now); s != nil {
			s.Promis += t.taille()
			c.appelle_(f, &quatuor{Tickets: []*Ticket{t}, Equipes: [][]*Ticket{{t}}}, nil, s, now)
		}
	}
}

func (c *Central) entreOuverte_(a *Appel) {
	now, s, t := time.Now(), a.S, a.Tickets[0]
	if c.serveurs[s.ID] != s || c.placesOuverte_(s, now) < t.taille() {
		a.F.Attente = append(a.F.Attente, t)
		c.ditRecherche_(t.G, "Cette partie n’a plus de place : la recherche continue")
		return
	}
	t.G.Ticket = nil
	for _, m := range t.G.Membres {
		j := m.J
		for k, q := range j.Evite {
			if now.Sub(q) > eviteDuree {
				delete(j.Evite, k)
			}
		}
		if j.Evite == nil {
			j.Evite = map[int64]time.Time{}
		}
		j.Evite[s.ID], j.Serveur, j.soloQuoi = now, s.ID, ""
		j.L.Dit(c.entree_(s, j, -1, true))
		c.notifie_(j)
	}
	c.ditGroupe_(t.G)
}

// rejointPartie : a la main, dans une partie que la recherche a ouverte et ou l'ordinateur tient des places.
func (c *Central) rejointPartie_(j *Joueur, p *Partie, now time.Time) (M, error) {
	e, n := -1, 0
	for k := range p.Def.Equipes {
		if v := p.libres(k, now); v > n {
			e, n = k, v
		}
	}
	if e < 0 {
		return nil, Dit("Il n’y a plus de place dans cette partie")
	}
	if b := j.P.Bloque; b != nil && b.After(now) {
		return nil, Dit(fmt.Sprintf("Vous pourrez rejouer dans %s", dureeDite(int(b.Sub(now).Seconds())+1)))
	}
	c.quitteGroupe_(j)
	g := &Groupe{ID: c.numero_(), Chef: j.ID, File: p.Def.ID, Invites: map[int64]time.Time{}, Membres: []*Membre{{J: j, Postes: [2]int{-1, -1}}}}
	g.Ticket, g.Depuis = &Ticket{G: g, Depuis: now, Avant: now}, now
	j.Groupe, c.groupes[g.ID] = g, g
	c.prendPlace_(&Appel{F: c.files[p.Def.ID], Tickets: []*Ticket{g.Ticket}, P: p, Equipe: e})
	return M{"partie": p.ID}, nil
}

// manche : une partie commence sur un serveur ouvert a la main, ou quelqu'un vient d'y prendre la place de l'ordinateur.
// Une partie privee ne compte pas : entre amis, on y entre et on en sort comme on veut.
func (c *Central) manche_(s *Serveur, e *Entrant, now time.Time) {
	if p := s.P; p != nil {
		if p.Ouverte && p.Etat == enJeu && len(e.Sieges) == len(p.Sieges) {
			c.attable_(p, e.Sieges)
		}
		return
	}
	n := len(e.Sieges)
	d, la := fileOuverte(e.Carte, n)
	if !la || s.Prive || s.Amis || s.Ferme || s.Mods != "" || n > 200 || n < d.Equipes || n%d.Equipes != 0 {
		return
	}
	d.Equipe, d.Echelle = n/d.Equipes, "" // les equipes ne sont pas faites par le service : la force de chacun n'y bouge pas
	p := &Partie{ID: c.numero_(), Def: d, Etat: enJeu, S: s, Ouverte: true, Cree: now, Debut: now, Vide: now, Essayes: map[int64]bool{}, Gagnant: -1}
	for i := range n {
		p.Sieges = append(p.Sieges, &Siege{Num: i, Equipe: i / d.Equipe, Poste: -1, Hero: -1, Vise: -1, Ban: -1, Sorts: [2]int{-1, -1}})
	}
	if c.attable_(p, e.Sieges); p.personnes() == 0 {
		return
	}
	s.P, c.parties[p.ID] = p, p
	id, saison := p.ID, c.saison
	c.suite.Fait(func(ctx context.Context) error {
		_, err := c.b.Exec(ctx, "insert into parties (id, file, carte, saison, etat, cree, debut) values ($1, $2, $3, $4, 'jeu', $5, $5)", id, d.ID, d.Carte, saison, now)
		return err
	})
	c.notifieTous_(p)
}

// attable donne leur place a ceux qui jouent. Un serveur ne parle que pour les personnes qui y sont entrees.
func (c *Central) attable_(p *Partie, l []SiegeDit) {
	for _, x := range l {
		if x.Siege < 0 || x.Siege >= len(p.Sieges) || p.Sieges[x.Siege].Compte != 0 {
			continue
		}
		s := p.Sieges[x.Siege]
		s.Hero, s.Poste = x.Hero, x.Poste
		j := c.joueurs[x.Compte]
		if j == nil || c.dansPartie[j.ID] != nil || j.Appel != nil || j.Serveur != p.S.ID && p.S.Hote != j.ID {
			continue
		}
		c.annuleRecherche_(j.Groupe, "")
		c.assied_(p, s, j)
		j.Serveur, s.La, s.Venu, p.Vide = p.S.ID, true, true, time.Time{}
		j.L.Dit(M{"t": "manche", "partie": p.ID, "file": p.Def.ID, "carte": p.Def.Carte})
		c.notifie_(j)
	}
}

// ------------------------------------------------------------------ Les parties qui attendent du monde
// Des que quelqu'un qui heberge lance une recherche, sa partie est dans la liste : aveugle, draft ou classee. On y entre d'un clic, ou la recherche y amene.

// rassemble : ceux qui joueraient avec ce groupe si la partie partait maintenant.
func (c *Central) rassemble_(d DefFile, h *Ticket, l []*Ticket, pris map[*Ticket]bool, now time.Time) (r []*Ticket, n int) {
	r, n = []*Ticket{h}, h.taille()
	pris[h] = true
	v := slices.Clone(l)
	sort.SliceStable(v, func(i, j int) bool { return h.loin(v[i], now) < h.loin(v[j], now) })
	for _, t := range v {
		if !pris[t] && n+t.taille() <= d.places() && d.ensemble(h, t, now) {
			pris[t], r, n = true, append(r, t), n+t.taille()
		}
	}
	return
}

func (c *Central) attentes_(j *Joueur, carte string, now time.Time) (r []M) {
	for _, d := range filesDefinies {
		if d.Genre == "libre" || carte != "" && d.Carte != carte {
			continue
		}
		l := slices.Clone(c.files[d.ID].Attente)
		sort.SliceStable(l, func(a, b int) bool { return l[a].Depuis.Before(l[b].Depuis) })
		pris := map[*Ticket]bool{}
		for _, h := range l {
			if pris[h] || h.Chez != 0 || !h.heberge() {
				continue
			}
			q, n := c.rassemble_(d, h, l, pris, now)
			amis, hote := 0, ""
			for _, t := range q {
				for _, m := range t.G.Membres {
					if j.Amis[m.J.ID] != nil {
						amis++
					}
					if t == h && hote == "" && m.J.peutHeberger() {
						hote = m.J.Pseudo
					}
				}
			}
			r = append(r, M{"id": h.G.ID, "nom": "", "carte": d.Carte, "file": d.ID, "etape": "attente", "joueurs": n, "places": d.places(), "privee": false, "version": "", "mods": "", "officiel": false, "amis": amis, "hote": hote, "libres": max(0, d.places()-n)})
		}
	}
	return
}

// rejointAttente : choisie dans la liste, une partie qui se remplit. On y va avec son groupe ; elle part des qu'elle est pleine.
func (c *Central) rejointAttente_(j *Joueur, h *Groupe, now time.Time) (M, error) {
	f := c.files[h.File]
	d := f.Def
	i := slices.Index(f.Attente, h.Ticket)
	if i < 0 {
		return nil, Dit("Cette partie n’est plus ouverte")
	}
	g := j.Groupe
	if g != nil && g.Chef != j.ID {
		return nil, Dit("Seule la personne qui mène le groupe peut le faire")
	}
	n := 1
	if g != nil {
		n = len(g.Membres)
	}
	if n > d.GroupeMax {
		return nil, Dit(fmt.Sprintf("Ce mode se joue à %d par groupe au plus", d.GroupeMax))
	}
	if _, la := c.rassemble_(d, h.Ticket, f.Attente, map[*Ticket]bool{}, now); la+n > d.places() {
		return nil, Dit("Il n’y a plus de place dans cette partie")
	}
	if d.Genre == "classee" {
		for _, m := range h.Membres {
			if !deuxPeuvent(m.J.Rangs[d.Echelle], j.Rangs[d.Echelle]) {
				return nil, Dit(fmt.Sprintf("%s et %s ont des rangs trop éloignés", m.J.Pseudo, j.Pseudo))
			}
		}
	}
	neuf, avant := g == nil, ""
	if neuf {
		g = &Groupe{ID: c.numero_(), Chef: j.ID, File: d.ID, Invites: map[int64]time.Time{}, Membres: []*Membre{{J: j, Postes: [2]int{-1, -1}}}}
		j.Groupe, c.groupes[g.ID] = g, g
	} else {
		avant, g.File = g.File, d.ID
	}
	if err := c.lanceRecherche_(j, h.ID); err != nil {
		if neuf {
			j.Groupe = nil
			delete(c.groupes, g.ID)
		} else {
			g.File = avant
		}
		return nil, err
	}
	return M{"cherche": true}, nil
}
