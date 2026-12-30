package main

import (
	"context"
	"log"
	"math"
	"slices"
	"time"

	"github.com/jackc/pgx/v5"
)

const (
	enChoix = "choix"
	enLance = "preparation" // la selection est finie, le serveur charge
	enJeu   = "jeu"
	enVerif = "verification" // classee chez un joueur : on attend ce que les autres ont vu

	absenceMax     = 5 * time.Minute  // en tout ; au-dela, c'est un abandon
	absenceFin     = 90 * time.Second // et a la fin de la partie
	serveurPerdu   = 60 * time.Second
	videMax        = 3 * time.Minute
	honneurDelai   = 10 * time.Minute
	chargementMax  = 150 * time.Second
	partieMax      = 3 * time.Hour
	temoinsAttente = 15 * time.Second
)

type Siege struct {
	Num, Equipe, Poste int
	Compte             int64 // 0 : l'ordinateur
	Pseudo             string
	Icone, Niveau      int
	Groupe             int64
	Mmr                float64
	Hero, Chroma       int
	Sorts              [2]int
	Page               string // runes et reglages d'arene : lus par le serveur de jeu seulement
	Vise, Ban          int
	BanOk, Verrou      bool
	Relances           int
	Garde              bool // promis a quelqu'un qui n'a pas encore dit oui
	La                 bool
	Venu               bool
	Absent             time.Time
	AbsentTotal        time.Duration
	Fini               bool // deja sorti du classement (battle royale, arene) : libre de partir
	Temoin             int  // ce que son jeu a vu : 1 gagne, -1 perdu
}

type Partie struct {
	ID      int64
	Def     DefFile
	Etat    string
	Tickets []*Ticket
	Sieges  []*Siege
	C       *Choix
	Cree    time.Time
	Debut   time.Time
	Fin     time.Time
	Vide    time.Time
	// Serveur
	S        *Serveur
	Hote     int64 // compte de la personne qui heberge ; 0 : serveur public
	Jeton    string
	Appele   time.Time // quand on a demande a quelqu'un d'ouvrir
	Essayes  map[int64]bool
	Envoyee  bool // le serveur a la composition
	Prete    time.Time
	R        []ResultatJoueur
	Gagnant  int
	Demandee time.Time // fin annoncee, en attente des temoins
	Ouverte  bool      // jouee sur un serveur ouvert a la main : il reste dans la liste, et y revient apres
}

type ResultatJoueur struct {
	Compte int64 `json:"compte"`
	Gagne  bool  `json:"gagne"`
	Stats
}

func (p *Partie) siege(id int64) *Siege {
	for _, s := range p.Sieges {
		if s.Compte == id && id != 0 {
			return s
		}
	}
	return nil
}

func (p *Partie) personnes() (n int) {
	for _, s := range p.Sieges {
		if s.Compte != 0 {
			n++
		}
	}
	return
}

func (p *Partie) complete() bool { return p.personnes() == len(p.Sieges) }

// seule : une personne, et l'ordinateur partout ailleurs, avec elle comme en face.
func (p *Partie) seule() bool { return p.personnes() == 1 }

// ------------------------------------------------------------------ Naissance
func (c *Central) nouvellePartie_(a *Appel) {
	now, d := time.Now(), a.F.Def
	p := &Partie{ID: c.numero_(), Def: d, Etat: enChoix, Tickets: a.Tickets, Cree: now, Essayes: map[int64]bool{}, Gagnant: -1}
	for e := 0; e < d.Equipes; e++ {
		n := d.Equipe
		l := []*Membre{}
		if e < len(a.Equipes) {
			for _, t := range a.Equipes[e] {
				l = append(l, t.G.Membres...)
			}
		}
		if d.Souple {
			n = max(1, len(l))
		}
		qui := make([]*Membre, n)
		if len(d.Postes) > 0 {
			k, _ := attribue(d.Postes, l)
			for i, m := range l {
				qui[k[i]] = m
			}
		} else {
			copy(qui, l)
		}
		for i := range n {
			s := &Siege{Num: len(p.Sieges), Equipe: e, Poste: -1, Hero: -1, Vise: -1, Ban: -1, Sorts: [2]int{-1, -1}}
			if len(d.Postes) > 0 {
				s.Poste = d.Postes[i]
			}
			if qui[i] != nil {
				c.assied_(p, s, qui[i].J)
			}
			p.Sieges = append(p.Sieges, s)
		}
	}
	c.parties[p.ID] = p
	id, file, carte, saison := p.ID, d.ID, d.Carte, c.saison
	c.suite.Fait(func(ctx context.Context) error {
		_, err := c.b.Exec(ctx, "insert into parties (id, file, carte, saison, etat, cree) values ($1, $2, $3, $4, 'choix', $5)", id, file, carte, saison, now)
		return err
	})
	for _, t := range a.Tickets {
		c.ditGroupe_(t.G)
	}
	c.choisitHote_(p)
	if p.Etat == enChoix {
		c.commenceChoix_(p, now)
		c.notifieTous_(p)
	}
}

func (c *Central) assied_(p *Partie, s *Siege, j *Joueur) {
	s.Compte, s.Pseudo, s.Icone, s.Niveau, s.Garde = j.ID, j.Pseudo, j.P.Icone, j.P.Niveau, false
	s.Mmr = mmrDepart
	if r, la := j.Rangs[p.Def.Echelle]; la {
		s.Mmr = r.Mmr
	}
	if j.Groupe != nil {
		s.Groupe = j.Groupe.ID
	}
	c.dansPartie[j.ID], j.soloQuoi = p, ""
	if !p.Ouverte {
		j.Serveur = 0
	}
}

func (c *Central) notifieTous_(p *Partie) {
	for _, s := range p.Sieges {
		if j := c.joueurs[s.Compte]; j != nil {
			c.notifie_(j)
		}
	}
}

func (c *Central) ditTous_(p *Partie, m M) {
	for _, s := range p.Sieges {
		if j := c.joueurs[s.Compte]; j != nil && c.dansPartie[s.Compte] == p {
			j.L.Dit(m)
		}
	}
}

// prendPlace : quelqu'un arrive dans une partie commencee avec l'ordinateur.
func (c *Central) prendPlace_(a *Appel) {
	p, t := a.P, a.Tickets[0]
	libres := []*Siege{}
	for _, s := range p.Sieges {
		if s.Equipe == a.Equipe && s.Compte == 0 {
			libres = append(libres, s)
		}
	}
	if c.parties[p.ID] != p || p.Etat != enChoix && p.Etat != enJeu || len(libres) < t.taille() || p.Etat == enJeu && p.S == nil {
		a.F.Attente = append(a.F.Attente, t)
		c.ditRecherche_(t.G, "Cette partie vient de se terminer : la recherche continue")
		return
	}
	p.Tickets = append(p.Tickets, t)
	for i, m := range t.G.Membres {
		s := libres[i]
		c.assied_(p, s, m.J)
		if p.Etat == enChoix {
			if p.Def.Genre != "hasard" {
				s.Hero, s.Verrou = -1, false
			} else {
				s.Relances, s.Verrou = 2, false
			}
			continue
		}
		s.Absent = time.Now()
		m.J.L.Dit(c.entree_(p.S, m.J, s.Num))
	}
	c.ditGroupe_(t.G)
	if p.Etat == enChoix {
		c.ditChoix_(p)
	}
	for _, m := range t.G.Membres {
		c.notifie_(m.J)
	}
}

// ------------------------------------------------------------------ Qui heberge
// choisitHote : un serveur public libre d'abord ; sinon une des personnes de la partie qui a accepte.
func (c *Central) choisitHote_(p *Partie) {
	now := time.Now()
	p.S, p.Hote, p.Envoyee, p.Prete, p.Appele = nil, 0, false, time.Time{}, now
	if p.Jeton != "" {
		delete(c.jetonsHote, p.Jeton)
		p.Jeton = ""
	}
	if s := c.serveurLibre_(p.Def); s != nil {
		p.S, s.P = s, p
		s.L.Dit(M{"t": "reserve", "partie": p.ID, "carte": p.Def.Carte})
		return
	}
	var h *Joueur
	for _, s := range p.Sieges {
		j := c.joueurs[s.Compte]
		if j == nil || j.L == nil || !j.peutHeberger() || p.Essayes[j.ID] {
			continue
		}
		if h == nil || j.P.Interrompues < h.P.Interrompues || j.P.Interrompues == h.P.Interrompues && j.P.Hebergees > h.P.Hebergees {
			h = j
		}
	}
	if h == nil {
		c.annule_(p, nil, "Personne n’a pu héberger la partie")
		return
	}
	p.Hote, p.Jeton, p.Essayes[h.ID] = h.ID, jeton(), true
	c.jetonsHote[p.Jeton] = &Droit{P: p, Compte: h.ID, Fin: now.Add(10 * time.Minute)}
	h.L.Dit(M{"t": "heberge", "partie": p.ID, "jeton": p.Jeton, "carte": p.Def.Carte})
}

func (c *Central) autreHote_(p *Partie) {
	if p.Etat != enChoix && p.Etat != enLance {
		return
	}
	if s := p.S; s != nil {
		s.P = nil
		s.L.Dit(M{"t": "annule", "partie": p.ID})
		if s.Prive {
			c.fermeServeur_(s)
		}
	}
	if h := c.joueurs[p.Hote]; h != nil {
		h.L.Dit(M{"t": "heberge_plus", "partie": p.ID})
	}
	c.choisitHote_(p)
}

// ------------------------------------------------------------------ De la selection a la partie
func (c *Central) lance_(p *Partie, now time.Time) {
	p.Etat, p.C = enLance, nil
	c.ditTous_(p, M{"t": "chargement", "partie": p.ID, "carte": p.Def.Carte})
	c.envoieCompo_(p, now)
}

func (c *Central) envoieCompo_(p *Partie, now time.Time) {
	if p.S == nil || p.S.L == nil || p.Envoyee || p.Etat != enLance {
		return
	}
	p.Envoyee, p.Appele = true, now
	l := []M{}
	for _, s := range p.Sieges {
		l = append(l, M{"siege": s.Num, "equipe": s.Equipe, "poste": s.Poste, "compte": s.Compte, "pseudo": s.Pseudo, "icone": s.Icone, "niveau": s.Niveau, "hero": s.Hero, "chroma": s.Chroma, "sorts": s.Sorts, "page": s.Page})
	}
	p.S.L.Dit(M{"t": "partie", "partie": p.ID, "file": p.Def.ID, "carte": p.Def.Carte, "genre": p.Def.Genre, "equipe": p.Def.Equipe, "sieges": l})
}

// prete : le serveur attend ses joueurs ; chacun recoit son entree.
func (c *Central) prete_(p *Partie, now time.Time) {
	if p.Etat != enLance || !p.Prete.IsZero() {
		return
	}
	p.Prete = now
	for _, s := range p.Sieges {
		if j := c.joueurs[s.Compte]; j != nil {
			j.L.Dit(c.entree_(p.S, j, s.Num))
		}
	}
}

func (c *Central) debute_(p *Partie, now time.Time) {
	if p.Etat != enLance {
		return
	}
	p.Etat, p.Debut, p.Vide = enJeu, now, now // si personne n'est venu, la partie s'arretera d'elle-meme
	for _, s := range p.Sieges {
		if s.Compte != 0 && !s.La {
			s.Absent = now
		} else if s.Compte != 0 {
			p.Vide = time.Time{}
		}
	}
	id, h := p.ID, p.Hote
	c.suite.Fait(func(ctx context.Context) error {
		var x *int64
		if h != 0 {
			x = &h
		}
		_, err := c.b.Exec(ctx, "update parties set etat = 'jeu', debut = $2, hote = $3 where id = $1", id, now, x)
		return err
	})
	c.notifieTous_(p)
}

// presents : ceux que le serveur voit en ce moment.
func (c *Central) presents_(p *Partie, l []int64, now time.Time) {
	la := 0
	for _, s := range p.Sieges {
		if s.Compte == 0 {
			continue
		}
		v := slices.Contains(l, s.Compte)
		if v {
			la++
		}
		if v == s.La {
			continue
		}
		s.La = v
		if v {
			s.Venu = true
			if !s.Absent.IsZero() && p.Etat == enJeu {
				s.AbsentTotal += now.Sub(s.Absent)
			}
			s.Absent = time.Time{}
		} else {
			s.Absent = now
		}
	}
	if la > 0 {
		p.Vide = time.Time{}
	} else if p.Vide.IsZero() {
		p.Vide = now
	}
}

// abandonne : cette personne a-t-elle laisse les autres ?
func (s *Siege) abandonne(now time.Time) bool {
	if s.Fini {
		return false
	}
	t := s.AbsentTotal
	if !s.La && !s.Absent.IsZero() {
		d := now.Sub(s.Absent)
		if d >= absenceFin {
			return true
		}
		t += d
	}
	return t >= absenceMax
}

// ------------------------------------------------------------------ Surveillance, chaque seconde
func (c *Central) veille_(now time.Time) {
	for _, p := range c.parties {
		switch p.Etat {
		case enChoix:
			if p.C != nil {
				c.avanceChoix_(p, now)
			}
			if p.Etat == enChoix && p.S == nil && now.Sub(p.Appele) > secondes(c.cfg.Ouverture) {
				c.autreHote_(p)
			}
		case enLance:
			switch {
			case !p.Envoyee && now.Sub(p.Appele) > secondes(c.cfg.Ouverture), p.Envoyee && p.Prete.IsZero() && now.Sub(p.Appele) > 2*secondes(c.cfg.Ouverture):
				c.autreHote_(p)
			case !p.Prete.IsZero() && now.Sub(p.Prete) > chargementMax:
				c.interrompt_(p, "La partie n’a pas pu commencer")
			}
		case enJeu:
			switch {
			case p.S == nil || p.S.L == nil && now.Sub(p.S.Perdu) > serveurPerdu:
				c.interrompt_(p, "Le serveur de la partie ne répond plus")
			case !p.Vide.IsZero() && now.Sub(p.Vide) > videMax:
				c.interrompt_(p, "Il n’y avait plus personne")
			case now.Sub(p.Debut) > partieMax:
				c.interrompt_(p, "Cette partie durait depuis trop longtemps")
			}
		case enVerif:
			if now.Sub(p.Demandee) > temoinsAttente {
				c.tranche_(p)
			}
		}
	}
	for id, s := range c.serveurs {
		if s.L == nil && now.Sub(s.Perdu) > serveurPerdu || s.L == nil && s.P == nil && now.Sub(s.Perdu) > 10*time.Second {
			c.fermeServeur_(s)
			delete(c.serveurs, id)
		}
	}
	for k, d := range c.jetonsHote {
		if now.After(d.Fin) {
			delete(c.jetonsHote, k)
		}
	}
}

// ------------------------------------------------------------------ Fins
// esquive : quelqu'un a quitte la selection. La partie est annulee, les autres repartent en tete de file.
func (c *Central) esquive_(p *Partie, coupables []int64, motif string) {
	seul := p.personnes() == len(coupables)
	for _, id := range coupables {
		s := p.siege(id)
		if seul { // il n'y avait que l'ordinateur : cela ne gene personne
			continue
		}
		classee, ech := p.Def.Genre == "classee", p.Def.Echelle
		c.suite.Fait(func(ctx context.Context) error {
			var att time.Duration
			lp := 0
			err := c.modifie(ctx, s.Compte, func(ctx context.Context, t pgx.Tx, x *Profil) error {
				now := time.Now()
				var r Rang
				if classee {
					var err error
					if r, err = litRang(ctx, t, s.Compte, ech, c.saison); err != nil {
						return err
					}
				}
				x.Esquives = redescend(x.Esquives, x.EsquiveQuand, now, 24*time.Hour) + 1
				x.EsquiveQuand = &now
				att, lp = sanctionEsquive(x.Esquives, r.Palier >= Maitre)
				bloqueJusqua(x, now, att)
				if classee {
					lp = r.Esquive(lp)
					return ecritRang(ctx, t, s.Compte, ech, c.saison, r)
				}
				lp = 0
				return nil
			})
			if err == nil {
				c.dit1(s.Compte, M{"t": "sanction", "genre": "esquive", "secondes": int(att.Seconds()), "lp": lp})
			}
			return err
		})
	}
	c.annule_(p, coupables, motif)
}

// annule : pas de partie. Ceux qui n'y sont pour rien reprennent leur place dans la file.
func (c *Central) annule_(p *Partie, coupables []int64, motif string) {
	c.defait_(p, "annulee")
	for _, t := range p.Tickets {
		if c.groupes[t.G.ID] != t.G || t.G.Ticket != t {
			continue
		}
		if slices.ContainsFunc(t.G.Membres, func(m *Membre) bool { return slices.Contains(coupables, m.J.ID) }) {
			t.G.Ticket = nil
			c.ditGroupe_(t.G)
			for _, m := range t.G.Membres {
				m.J.L.Dit(M{"t": "arret", "motif": motif})
				c.notifie_(m.J)
			}
			continue
		}
		f := c.files[p.Def.ID]
		f.Attente = append(f.Attente, t)
		c.ditGroupe_(t.G)
		for _, m := range t.G.Membres {
			m.J.L.Dit(M{"t": "annulee", "partie": p.ID, "motif": motif})
			c.notifie_(m.J)
		}
		c.ditRecherche_(t.G, motif)
	}
}

// interrompt : le serveur a lache, ou plus personne n'est la. La partie ne compte pour personne.
func (c *Central) interrompt_(p *Partie, motif string) {
	h, jouait := p.Hote, p.Etat == enJeu
	c.ditTous_(p, M{"t": "interrompue", "partie": p.ID, "motif": motif})
	c.defait_(p, "interrompue")
	c.rend_(p)
	if h != 0 && jouait && p.personnes() > 1 && p.Vide.IsZero() {
		c.puni_(h, func(x *Profil, _ time.Time) { x.Hebergees++; x.Interrompues++ })
	}
}

// quittePartie : cette personne s'en va pour de bon. Contre l'ordinateur seul, la partie s'arrete la : elle ne manque a personne.
// S'il y a quelqu'un d'autre, elle continue, et l'on y revient. Rend « finie » quand plus rien n'attend cette personne.
func (c *Central) quittePartie(j *Joueur, id int64) M {
	c.mu.Lock()
	defer c.mu.Unlock()
	p := c.dansPartie[j.ID]
	if p == nil || p.ID != id {
		return M{"finie": true}
	}
	if !p.seule() || p.Etat != enLance && p.Etat != enJeu {
		return M{"finie": false}
	}
	if h := c.joueurs[p.Hote]; h != nil && p.S == nil { // son serveur n'est pas encore la : il n'a plus a venir
		h.L.Dit(M{"t": "heberge_plus", "partie": p.ID})
	}
	c.defait_(p, "annulee")
	c.rend_(p)
	c.notifie_(j)
	return M{"finie": true}
}

// rend libere les groupes : leur recherche est finie.
func (c *Central) rend_(p *Partie) {
	for _, t := range p.Tickets {
		if t.G.Ticket == t {
			t.G.Ticket = nil
			c.ditGroupe_(t.G)
		}
	}
	c.notifieTous_(p)
}

func (c *Central) defait_(p *Partie, etat string) {
	p.Etat, p.C, p.Fin = etat, nil, time.Now()
	delete(c.parties, p.ID)
	delete(c.jetonsHote, p.Jeton)
	for _, s := range p.Sieges {
		if c.dansPartie[s.Compte] == p {
			delete(c.dansPartie, s.Compte)
		}
	}
	if s := p.S; s != nil {
		s.P = nil
		if etat != "finie" {
			s.L.Dit(M{"t": "annule", "partie": p.ID})
		}
		if s.Prive {
			s.Ferme = true // il se retire de lui-meme ; sinon, dans un instant
			time.AfterFunc(2*time.Minute, func() { c.mu.Lock(); c.fermeServeur_(s); c.mu.Unlock() })
		}
	}
	if etat != "finie" {
		id := p.ID
		c.suite.Fait(func(ctx context.Context) error {
			_, err := c.b.Exec(ctx, "update parties set etat = $2, fin = now() where id = $1", id, etat)
			return err
		})
	}
}

// sortie : ces personnes ont fini avant les autres (battle royale, arene).
func (c *Central) sortie_(p *Partie, l []ResultatJoueur) {
	if p.Etat != enJeu || p.Def.Equipes <= 2 {
		return
	}
	now := time.Now()
	r := []Solde{}
	for _, x := range l {
		s := p.siege(x.Compte)
		if s == nil || s.Fini {
			continue
		}
		r = append(r, Solde{S: *s, R: x, Abandon: s.abandonne(now)})
		s.Fini = true
	}
	if len(r) == 0 {
		return
	}
	c.solde_(p, r, now, false)
	for _, x := range r {
		delete(c.dansPartie, x.S.Compte)
		if j := c.joueurs[x.S.Compte]; j != nil {
			if g := j.Groupe; g != nil && g.Ticket != nil && slices.Contains(p.Tickets, g.Ticket) && !slices.ContainsFunc(g.Membres, func(m *Membre) bool { return c.dansPartie[m.J.ID] == p }) {
				g.Ticket = nil
				c.ditGroupe_(g)
			}
			c.notifie_(j)
		}
	}
}

func (c *Central) finit_(p *Partie, vainqueur int, l []ResultatJoueur) {
	if p.Etat != enJeu {
		return
	}
	p.R, p.Gagnant, p.Demandee = l, vainqueur, time.Now()
	if p.Def.Genre == "classee" && p.S != nil && !p.S.Officiel {
		p.Etat = enVerif
		c.temoins_(p)
		return
	}
	c.tranche_(p)
}

// temoigne : chaque jeu dit ce qu'il a vu a la fin. Un hebergeur ne peut pas changer seul le vainqueur.
func (c *Central) temoigne(j *Joueur, id int64, gagne bool) {
	c.mu.Lock()
	defer c.mu.Unlock()
	p := c.dansPartie[j.ID]
	if p == nil || p.ID != id {
		return
	}
	s := p.siege(j.ID)
	s.Temoin = -1
	if gagne {
		s.Temoin = 1
	}
	if p.Etat == enVerif {
		c.temoins_(p)
	}
}

func (c *Central) temoins_(p *Partie) {
	for _, s := range p.Sieges {
		if s.La && s.Temoin == 0 {
			return
		}
	}
	c.tranche_(p)
}

// litige : des personnes des deux camps contredisent le serveur, et elles sont les plus nombreuses.
func (p *Partie) litige() bool {
	oui, non, contre := 0, 0, false
	for _, s := range p.Sieges {
		if s.Compte == 0 || s.Temoin == 0 {
			continue
		}
		gagne := s.Equipe == p.Gagnant
		if gagne == (s.Temoin > 0) {
			oui++
		} else {
			non++
			contre = contre || gagne // un vainqueur qui dit avoir perdu n'a rien a y gagner
		}
	}
	return contre && non > oui
}

func (c *Central) tranche_(p *Partie) {
	now := time.Now()
	if p.Etat == enVerif && p.litige() {
		log.Printf("partie %d : resultat conteste, elle ne compte pas", p.ID)
		c.ditTous_(p, M{"t": "interrompue", "partie": p.ID, "motif": "Le résultat est contesté : la partie ne compte pas"})
		h := p.Hote
		c.defait_(p, "litige")
		c.rend_(p)
		if h != 0 {
			c.puni_(h, func(x *Profil, _ time.Time) { x.Hebergees++; x.Interrompues += 2 })
		}
		return
	}
	r := []Solde{}
	for _, s := range p.Sieges {
		if s.Compte == 0 || s.Fini {
			continue
		}
		x := ResultatJoueur{Compte: s.Compte, Gagne: s.Equipe == p.Gagnant}
		for _, y := range p.R {
			if y.Compte == s.Compte {
				x.Stats = y.Stats
				if p.Def.Equipes != 2 {
					x.Gagne = y.Gagne
				}
			}
		}
		r = append(r, Solde{S: *s, R: x, Abandon: s.abandonne(now)})
	}
	h := p.Hote
	c.solde_(p, r, now, true)
	c.defait_(p, "finie")
	c.rend_(p)
	if h != 0 {
		c.puni_(h, func(x *Profil, _ time.Time) { x.Hebergees++ })
	}
}

// ------------------------------------------------------------------ Les comptes d'une partie
type Solde struct {
	S       Siege
	R       ResultatJoueur
	Abandon bool
}

type Bilan struct {
	Compte                  int64
	XP, Essence, Maitrise   int
	Niveaux                 int
	Note                    string
	LP                      int
	Avant, Apres            Rang
	M                       Maitrise
	NiveauxMaitrise, Hero   int
	Abandon, Classee, Gagne bool
	Sanction                Sanction
	P                       Profil
}

// solde calcule et garde ce que chacun gagne ou perd. Tout se fait d'un bloc dans la base, a la suite des autres parties.
func (c *Central) solde_(p *Partie, l []Solde, now time.Time, fin bool) {
	d, id, saison, gagnant, debut, vrai := p.Def, p.ID, c.saison, p.Gagnant, p.Debut, p.personnes() > 1
	places, complete, classee := len(p.Sieges), p.complete(), d.Genre == "classee"
	duree := int(now.Sub(debut).Seconds() * math.Max(1, c.cfg.Temps))
	// Force moyenne de chaque camp, au depart
	var force [2]float64
	if d.Equipes == 2 {
		var n [2]float64
		for _, s := range p.Sieges {
			if s.Compte != 0 {
				force[s.Equipe] += s.Mmr
				n[s.Equipe]++
			}
		}
		for k := range force {
			force[k] /= math.Max(1, n[k])
		}
	}
	tues, degats, groupe := map[int]int{}, map[int]int{}, map[int64]int{}
	for _, x := range p.R {
		if s := p.siege(x.Compte); s != nil {
			tues[s.Equipe] += x.K
			degats[s.Equipe] += x.Degats + x.Soins
		}
	}
	laches := map[int]bool{}
	for _, x := range l {
		if x.Abandon {
			laches[x.S.Equipe] = true
		}
	}
	for _, s := range p.Sieges {
		if s.Groupe != 0 {
			groupe[s.Groupe]++
		}
	}
	avec := []M{}
	for _, s := range p.Sieges {
		if s.Compte != 0 {
			avec = append(avec, M{"id": s.Compte, "pseudo": s.Pseudo, "icone": s.Icone, "equipe": s.Equipe, "hero": s.Hero, "groupe": s.Groupe})
		}
	}
	slices.SortFunc(l, func(a, b Solde) int { return int(a.S.Compte - b.S.Compte) }) // toujours dans le meme ordre : deux ecritures ne s'attendent jamais
	c.suite.Fait(func(ctx context.Context) error {
		b := make([]Bilan, len(l))
		err := pgx.BeginFunc(ctx, c.b, func(t pgx.Tx) error {
			for i, x := range l {
				if err := c.solde1(ctx, t, &b[i], x, soldeCtx{d: d, id: id, saison: saison, duree: duree, places: places, complete: complete, classee: classee, vrai: vrai, force: force, tues: tues[x.S.Equipe], degats: degats[x.S.Equipe], groupe: groupe[x.S.Groupe], laches: laches[x.S.Equipe], now: now}); err != nil {
					return err
				}
			}
			if fin {
				_, err := t.Exec(ctx, "update parties set etat = 'finie', fin = $2, duree = $3, vainqueur = $4 where id = $1", id, now, duree, gagnant)
				return err
			}
			return nil
		})
		if err != nil {
			return err
		}
		c.mu.Lock()
		defer c.mu.Unlock()
		for i := range b {
			j := c.joueurs[b[i].Compte]
			if j == nil {
				continue
			}
			j.P = b[i].P
			if d.Echelle != "" && b[i].Classee || complete && d.Echelle != "" {
				j.Rangs[d.Echelle] = b[i].Apres
			}
			j.L.Dit(c.ficheBilan_(&b[i], d, id, duree, avec))
			c.ditProfil_(j)
			c.notifie_(j)
		}
		return nil
	})
}

type soldeCtx struct {
	d                       DefFile
	id                      int64
	saison, duree, places   int
	complete, classee, vrai bool
	force                   [2]float64
	tues, degats, groupe    int
	laches                  bool
	now                     time.Time
}

func (c *Central) solde1(ctx context.Context, t pgx.Tx, b *Bilan, x Solde, k soldeCtx) error {
	id := x.S.Compte
	p, err := litProfil(ctx, t, id, " for update")
	if err != nil {
		return err
	}
	b.Compte, b.Hero, b.Abandon, b.Gagne = id, x.S.Hero, x.Abandon && k.vrai, x.R.Gagne && !(x.Abandon && k.vrai)
	if b.Gagne {
		p.Victoires++
	} else {
		p.Defaites++
	}
	if b.Abandon {
		palier := redescend(p.Abandons, p.AbandonQuand, k.now, 7*24*time.Hour)
		b.Sanction = sanctionAbandon(palier)
		p.Abandons, p.AbandonQuand = palier+1, &k.now
		p.LenteMinutes, p.LenteParties = b.Sanction.Minutes, b.Sanction.Parties
		if b.Sanction.Blocage > 0 {
			bloqueJusqua(&p, k.now, b.Sanction.Blocage)
		}
		p.H.Penalite(palier)
	} else {
		if p.LenteParties > 0 {
			if p.LenteParties--; p.LenteParties == 0 {
				p.LenteMinutes = 0
			}
		}
		if k.vrai && k.duree >= 300 {
			p.H.Finit()
		}
		jour := time.Date(k.now.Year(), k.now.Month(), k.now.Day(), 0, 0, 0, 0, time.UTC)
		premiere := b.Gagne && (p.Premiere == nil || p.Premiere.Before(jour))
		b.XP, b.Essence, b.Maitrise, b.Note = Gains(x.R.Stats, Contexte{Regle: k.d.Regle, Duree: k.duree, Gagne: b.Gagne, Joueurs: k.places, TuesEq: k.tues, DegatsEq: k.degats, Taille: k.d.Equipe, Reelle: k.vrai, Groupe: k.groupe}, premiere)
		if premiere && b.XP > 0 {
			p.Premiere = &jour
		}
		b.Niveaux = p.ajoute(b.XP, b.Essence)
	}
	if valable(x.S.Hero) {
		if b.M, b.NiveauxMaitrise, err = ajouteMaitrise(ctx, t, id, x.S.Hero, b.Maitrise, b.Note, b.Gagne, k.saison, k.now); err != nil {
			return err
		}
	}
	// Le rang, quand il n'y avait que des personnes
	if k.d.Equipes == 2 && k.complete && k.d.Echelle != "" && (k.duree >= 180 || b.Abandon) {
		r, err := litRang(ctx, t, id, k.d.Echelle, k.saison)
		if err != nil {
			return err
		}
		b.Avant = r
		moi, eux := k.force[x.S.Equipe], k.force[1-x.S.Equipe]
		// La force cachee bouge avec le resultat de l'equipe, mesuree a la sienne
		g := b.Gagne
		avant := r
		b.LP = r.Joue(moi, eux, g, k.now)
		if !g && !b.Abandon && k.laches && b.LP < 0 && r.Palier == avant.Palier && r.Division == avant.Division {
			// Quelqu'un a laisse l'equipe : la defaite coute deux fois moins
			r.LP -= b.LP / 2
			b.LP -= b.LP / 2
		}
		b.Apres, b.Classee = r, k.classee
		if err := ecritRang(ctx, t, id, k.d.Echelle, k.saison, r); err != nil {
			return err
		}
	} else if k.d.Echelle != "" {
		if b.Apres, err = litRang(ctx, t, id, k.d.Echelle, k.saison); err != nil {
			return err
		}
		b.Avant = b.Apres
	}
	if err := ecritProfil(ctx, t, id, p); err != nil {
		return err
	}
	b.P = p
	palier, division, lp := -1, 4, 0
	if b.Classee {
		palier, division, lp = b.Apres.Palier, b.Apres.Division, b.Apres.LP
	} else {
		b.LP = 0
	}
	s := x.R.Stats
	if s.Objets == nil {
		s.Objets = []int{}
	}
	_, err = t.Exec(ctx, `insert into partie_joueurs (partie, compte, siege, equipe, groupe, poste, hero, k, d, a, cs, gold, degats, soins, niveau, objets, place, gagne, abandon, note, xp, essence, maitrise, lp, palier, division, lp_apres)
		values ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15,$16,$17,$18,$19,$20,$21,$22,$23,$24,$25,$26,$27) on conflict do nothing`,
		k.id, id, x.S.Num, x.S.Equipe, x.S.Groupe, x.S.Poste, x.S.Hero, s.K, s.D, s.A, s.CS, s.Or, s.Degats, s.Soins, s.Niveau, s.Objets, s.Place, b.Gagne, b.Abandon, b.Note, b.XP, b.Essence, b.Maitrise, b.LP, palier, division, lp)
	return err
}

// ajoute donne experience et essence ; rend les niveaux gagnes.
func (p *Profil) ajoute(xp, essence int) (n int) {
	p.XP += xp
	p.Essence += essence
	for p.XP >= xpNiveau(p.Niveau) {
		p.XP -= xpNiveau(p.Niveau)
		p.Niveau++
		p.Essence += essenceNiveau(p.Niveau)
		n++
	}
	return
}

func ajouteMaitrise(ctx context.Context, t pgx.Tx, id int64, hero, points int, note string, gagne bool, saison int, now time.Time) (m Maitrise, montees int, err error) {
	m = Maitrise{Niveau: 1, Saison: saison}
	err = t.QueryRow(ctx, "select points, niveau, marques, etape, saison, meilleure, jouees, gagnees from maitrises where compte = $1 and hero = $2", id, hero).Scan(&m.Points, &m.Niveau, &m.Marques, &m.Etape, &m.Saison, &m.Meilleure, &m.Jouees, &m.Gagnees)
	if err != nil && err != pgx.ErrNoRows {
		return
	}
	montees = m.Ajoute(points, note, gagne, saison)
	_, err = t.Exec(ctx, `insert into maitrises (compte, hero, points, niveau, marques, etape, saison, meilleure, jouees, gagnees, vu) values ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11)
		on conflict (compte, hero) do update set points=excluded.points, niveau=excluded.niveau, marques=excluded.marques, etape=excluded.etape, saison=excluded.saison, meilleure=excluded.meilleure, jouees=excluded.jouees, gagnees=excluded.gagnees, vu=excluded.vu`,
		id, hero, m.Points, m.Niveau, m.Marques, m.Etape, m.Saison, m.Meilleure, m.Jouees, m.Gagnees, now)
	return
}

func (c *Central) ficheMaitrise(h int, m Maitrise) M {
	return M{"hero": h, "points": m.Points, "niveau": max(1, m.Niveau), "marques": m.Marques, "de": seuilMaitrise(max(1, m.Niveau)), "vers": seuilMaitrise(max(1, m.Niveau) + 1), "marques_vers": marquesPour(max(1, m.Niveau) + 1), "meilleure": m.Meilleure, "jouees": m.Jouees, "gagnees": m.Gagnees}
}

func (c *Central) ficheBilan_(b *Bilan, d DefFile, id int64, duree int, avec []M) M {
	m := M{"t": "bilan", "partie": id, "file": d.ID, "carte": d.Carte, "duree": duree, "gagne": b.Gagne, "abandon": b.Abandon, "xp": b.XP, "essence": b.Essence, "niveaux": b.Niveaux, "note": b.Note, "maitrise": b.Maitrise, "maitrise_niveaux": b.NiveauxMaitrise, "votes": b.P.H.Votes, "avec": avec}
	if valable(b.Hero) {
		m["champion"] = c.ficheMaitrise(b.Hero, b.M)
	}
	if b.Classee {
		m["lp"], m["avant"], m["apres"] = b.LP, c.montre(b.Avant, d.Echelle), c.montre(b.Apres, d.Echelle)
	}
	if b.Abandon {
		m["sanction"] = M{"minutes": b.Sanction.Minutes, "parties": b.Sanction.Parties, "secondes": int(b.Sanction.Blocage.Seconds())}
	}
	return m
}
