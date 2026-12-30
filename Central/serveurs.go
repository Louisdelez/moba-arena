package main

import (
	"context"
	"net/http"
	"slices"
	"time"
)

// Serveur : un programme « serveur de partie » relie au service. Trois sortes :
//
//	prive   : ouvert pour une seule partie trouvee automatiquement, chez une des personnes ; invisible dans la liste
//	joueur  : ouvert a la main par quelqu'un depuis son jeu
//	public  : un serveur qui tourne tout seul ; avec « auto », il prend aussi des parties automatiques
//
// Tous passent par le relais : aucun n'a de port a ouvrir.
type Serveur struct {
	ID       int64
	L        *Liaison
	Nom      string
	Carte    string
	Cartes   []string
	Etape    string
	Version  string
	Mods     string
	Places   int
	Joueurs  int
	Amis     bool // partie privee : seuls les amis de la personne qui l'ouvre la voient et y entrent
	Auto     bool
	Officiel bool
	Prive    bool
	Ferme    bool
	Hote     int64
	P        *Partie
	Salle    *Salle
	Canaux   map[int64]*Canal
	Invites  map[int64]time.Time
	Presents []int64   // ceux qu'il voit
	Promis   int       // places offertes par la recherche, en attente d'un oui
	Change   time.Time // depuis quand il en est a cette etape
	Depuis   time.Time
	Perdu    time.Time
	Jeton    string // pour revenir apres une coupure
}

// Droit : la permission d'ouvrir un serveur, donnee a un compte.
type Droit struct {
	P      *Partie
	Compte int64
	Fin    time.Time
}

func (s *Serveur) ouvert() bool { return s.L != nil && !s.Prive && !s.Ferme }

// laisse : cette personne peut-elle voir ce serveur, et y entrer ?
func (c *Central) laisse_(s *Serveur, j *Joueur) bool {
	return !s.Amis || s.Hote == j.ID || j.Amis[s.Hote] != nil
}

// pris : reserve a une partie de la recherche automatique.
func (s *Serveur) pris() bool { return s.P != nil && !s.P.Ouverte }

func (s *Serveur) prend(carte string) bool {
	return s.Carte == carte || slices.Contains(s.Cartes, carte)
}

// serveurLibre : un serveur public qui accepte les parties automatiques. En classe, seulement ceux que la personne qui tient le service a reconnus.
func (c *Central) serveurLibre_(d DefFile) *Serveur {
	var r *Serveur
	for _, s := range c.serveurs {
		if s.Auto && s.L != nil && !s.Ferme && s.P == nil && s.Joueurs == 0 && s.Mods == "" && (s.Officiel || d.Genre != "classee") && s.prend(d.Carte) && (r == nil || s.Officiel && !r.Officiel || s.ID < r.ID && s.Officiel == r.Officiel) {
			r = s
		}
	}
	return r
}

// entree prepare le passage d'une personne vers un serveur, et rend ce que son jeu doit savoir pour y aller.
func (c *Central) entree_(s *Serveur, j *Joueur, siege int, auto ...bool) M {
	if v := s.Canaux[j.ID]; v != nil {
		c.relais.Retire(v)
	}
	k := c.relais.Invite(s.Salle)
	s.Canaux[j.ID] = k
	seul, g := len(auto) > 0, int64(0)
	if j.Groupe != nil && len(j.Groupe.Membres) > 1 {
		g = j.Groupe.ID
	}
	s.L.Dit(M{"t": "attend", "canal": k.id, "compte": j.ID, "pseudo": j.Pseudo, "icone": j.P.Icone, "niveau": j.P.Niveau, "siege": siege, "hote": s.Hote == j.ID && !s.pris(), "auto": seul, "groupe": g})
	m := M{"t": "va", "serveur": s.ID, "nom": s.Nom, "carte": s.Carte, "siege": siege, "jeton": k.jeton.Texte(), "relais": c.relais.Port(), "adresse_relais": c.cfg.AdresseRelais, "privee": s.Amis, "partie": 0}
	if s.P != nil && s.P.Ouverte {
		if c.dansPartie[j.ID] == s.P {
			m["manche"], m["file"] = s.P.ID, s.P.Def.ID
		}
	} else if s.P != nil {
		m["partie"], m["carte"], m["file"] = s.P.ID, s.P.Def.Carte, s.P.Def.ID
	}
	return m
}

func (c *Central) fermeServeur_(s *Serveur) {
	if c.serveurs[s.ID] != s {
		return
	}
	delete(c.serveurs, s.ID)
	c.relais.FermeSalle(s.Salle)
	if s.P != nil && s.P.S == s {
		p := s.P
		s.P = nil
		switch p.Etat {
		case enChoix, enLance:
			p.S = nil
			c.autreHote_(p)
		case enJeu:
			p.S = nil
			c.interrompt_(p, "Le serveur de la partie ne répond plus")
		}
	}
	for id := range s.Canaux {
		if j := c.joueurs[id]; j != nil && j.Serveur == s.ID {
			j.Serveur = 0
			c.notifie_(j)
		}
	}
	s.L.Coupe("ferme")
}

// ------------------------------------------------------------------ Connexion d'un serveur
func (c *Central) serveur(w http.ResponseWriter, r *http.Request) {
	l := c.ouvreLiaison(w, r, 256<<10)
	if l == nil {
		return
	}
	var s *Serveur
	garde := time.AfterFunc(15*time.Second, func() { l.Coupe("personne") })
	l.lit(func(e *Entrant) {
		if s != nil {
			c.messageServeur(s, e)
			return
		}
		var err error
		if s, err = c.inscritServeur(l, e); err != nil {
			l.non(e.N, err)
			time.AfterFunc(300*time.Millisecond, func() { l.Coupe("refuse") })
			return
		}
		garde.Stop()
	})
	garde.Stop()
	if s != nil {
		c.mu.Lock()
		if s.L == l {
			s.L, s.Perdu = nil, time.Now()
			if s.Ferme {
				c.fermeServeur_(s)
			}
		}
		c.mu.Unlock()
	}
}

func (c *Central) inscritServeur(l *Liaison, e *Entrant) (*Serveur, error) {
	officiel := false
	if e.T == "annonce" && e.Code != "" {
		if err := c.b.QueryRow(context.Background(), "select coalesce((select officiel from cles_serveurs where cle = $1), false)", empreinte(e.Code)).Scan(&officiel); err != nil {
			return nil, err
		}
		if !officiel {
			return nil, Dit("Cette clé de serveur n’est pas connue")
		}
	}
	now := time.Now()
	c.mu.Lock()
	defer c.mu.Unlock()
	admet := func(s *Serveur) {
		l.Dit(M{"t": "admis", "serveur": s.ID, "salle": s.Salle.jeton.Texte(), "relais": c.relais.Port(), "adresse_relais": c.cfg.AdresseRelais, "jeton": s.Jeton})
	}
	if e.T == "reprend" { // le reseau a coupe un instant : la partie n'a pas cesse
		for _, s := range c.serveurs {
			if s.Jeton == e.Jeton && e.Jeton != "" {
				s.L.Coupe("remplace")
				s.L = l
				admet(s)
				if s.P != nil {
					c.envoieCompo_(s.P, now)
				}
				return s, nil
			}
		}
		return nil, Dit("Ce serveur n’est plus connu")
	}
	n := 0
	for _, s := range c.serveurs {
		if s.L != nil && s.L.ip == l.ip {
			n++
		}
	}
	if n >= 40 {
		return nil, Dit("Trop de serveurs à cette adresse")
	}
	s := &Serveur{L: l, Nom: propre(e.Nom, 40), Carte: e.Carte, Version: e.Version, Mods: propre(e.Mods, 200), Places: max(1, min(e.Places, 200)), Joueurs: max(0, e.Joueurs), Etape: "salon", Depuis: now, Jeton: jeton(), Canaux: map[int64]*Canal{}, Invites: map[int64]time.Time{}}
	switch e.T {
	case "ouvre":
		d := c.jetonsHote[e.Jeton]
		if d == nil || now.After(d.Fin) {
			return nil, Dit("Cette partie n’attend plus de serveur")
		}
		delete(c.jetonsHote, e.Jeton)
		s.Hote = d.Compte
		if d.P != nil {
			if c.parties[d.P.ID] != d.P || d.P.S != nil {
				return nil, Dit("Cette partie n’attend plus de serveur")
			}
			s.Prive, s.P, d.P.S = true, d.P, s
		} else {
			s.Amis = e.Privee
		}
	case "annonce":
		s.Officiel, s.Auto, s.Cartes = officiel, e.Auto, e.Cartes
	default:
		return nil, Dit("Votre jeu et le service ne sont pas de la même version")
	}
	if s.Nom == "" {
		s.Nom = "Moba Arena"
	}
	s.ID = c.numero_()
	s.Salle = c.relais.OuvreSalle(s.ID)
	c.serveurs[s.ID] = s
	admet(s)
	if s.P != nil {
		c.envoieCompo_(s.P, now)
	}
	return s, nil
}

func (c *Central) messageServeur(s *Serveur, e *Entrant) {
	c.mu.Lock()
	defer c.mu.Unlock()
	now := time.Now()
	p := s.P
	if p != nil && p.S != s {
		p = nil
	}
	switch e.T {
	case "etat": // ce que montre la liste
		if e.Carte != "" {
			s.Carte = e.Carte
		}
		if s.Etape != e.Etat {
			s.Change = now
		}
		s.Etape, s.Joueurs = e.Etat, max(0, e.Joueurs)
		if e.Places > 0 {
			s.Places = min(e.Places, 200)
		}
		if e.Nom != "" {
			s.Nom = propre(e.Nom, 40)
		}
		if p != nil && p.Ouverte && p.Etat == enJeu && e.Etat == "salon" { // tout le monde est parti avant la fin
			c.interrompt_(p, "Il n’y avait plus personne")
		}
	case "pret":
		if p != nil {
			c.prete_(p, now)
		}
	case "debut":
		if p != nil {
			c.debute_(p, now)
		}
	case "manche":
		c.manche_(s, e, now)
	case "presence":
		s.Presents = e.Comptes
		if p != nil {
			c.presents_(p, e.Comptes, now)
		} else { // serveur ordinaire : qui y joue vraiment
			for _, id := range e.Comptes {
				if j := c.joueurs[id]; j != nil && j.Serveur != s.ID && c.dansPartie[id] == nil {
					j.Serveur = s.ID
					c.notifie_(j)
				}
			}
			for id := range s.Canaux {
				if j := c.joueurs[id]; j != nil && j.Serveur == s.ID && !slices.Contains(e.Comptes, id) && now.Sub(s.Canaux[id].cree) > 30*time.Second {
					j.Serveur = 0
					c.notifie_(j)
				}
			}
		}
	case "sortie":
		if p != nil {
			c.sortie_(p, e.Resultats)
		}
	case "fin":
		if p != nil {
			c.finit_(p, e.Vainqueur, e.Resultats)
		}
	case "echec":
		if p != nil {
			c.autreHote_(p)
		}
	case "ferme":
		s.Ferme = true
		c.fermeServeur_(s)
	}
}

// ------------------------------------------------------------------ La liste, a la main
func (c *Central) listeServeurs(j *Joueur, carte string) M {
	c.mu.Lock()
	defer c.mu.Unlock()
	l := []M{}
	for _, s := range c.serveurs {
		if !s.ouvert() || s.pris() || !c.laisse_(s, j) || carte != "" && !s.prend(carte) {
			continue
		}
		m := M{"id": s.ID, "nom": s.Nom, "carte": s.Carte, "etape": s.Etape, "joueurs": s.Joueurs, "places": s.Places, "privee": s.Amis, "version": s.Version, "mods": s.Mods, "officiel": s.Officiel, "amis": 0, "libres": max(0, s.Places-s.Joueurs)}
		n := 0
		for id := range s.Canaux {
			if a := c.joueurs[id]; a != nil && a.Serveur == s.ID && j.Amis[id] != nil {
				n++
			}
		}
		m["amis"] = n
		if h := c.joueurs[s.Hote]; h != nil {
			m["hote"] = h.Pseudo
		}
		l = append(l, m)
	}
	// Et celles de la recherche, en cours ou qui attendent du monde : c'est la meme liste pour tout le monde
	now := time.Now()
	l = append(l, c.attentes_(j, carte, now)...)
	for _, p := range c.parties {
		e := map[string]string{enChoix: "choix", enLance: "chargement", enJeu: "partie"}[p.Etat]
		if p.Ouverte || e == "" || carte != "" && p.Def.Carte != carte {
			continue
		}
		m := M{"id": p.ID, "nom": "", "carte": p.Def.Carte, "file": p.Def.ID, "etape": e, "joueurs": p.personnes(), "places": len(p.Sieges), "privee": false, "version": "", "mods": "", "officiel": false, "amis": 0, "libres": p.accueille(now)}
		if s := p.S; s != nil && !s.Prive {
			m["nom"], m["officiel"] = s.Nom, s.Officiel
		}
		qui, n := p.Hote, 0
		for _, s := range p.Sieges {
			if s.Compte != 0 && qui == 0 {
				qui = s.Compte
			}
			if j.Amis[s.Compte] != nil {
				n++
			}
		}
		m["amis"] = n
		if s := p.siege(qui); s != nil {
			m["hote"] = s.Pseudo
		}
		l = append(l, m)
	}
	ordonne(l, "joueurs")
	return M{"serveurs": l[:min(len(l), 300)]}
}

func (c *Central) rejointServeur(j *Joueur, id int64) (M, error) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if err := c.occupe_(j); err != nil {
		return nil, err
	}
	if p := c.parties[id]; p != nil && !p.Ouverte {
		return c.rejointPartie_(j, p, time.Now())
	}
	if g := c.groupes[id]; g != nil && g.Ticket != nil {
		return c.rejointAttente_(j, g, time.Now())
	}
	s := c.serveurs[id]
	if s == nil || !s.ouvert() || s.pris() {
		return nil, Dit("Cette partie n’est plus ouverte")
	}
	if !c.laisse_(s, j) {
		return nil, Dit("Cette partie est privée : seuls les amis de la personne qui l’a ouverte peuvent entrer")
	}
	if s.Joueurs >= s.Places+10 {
		return nil, Dit("Ce serveur est plein")
	}
	c.quitteGroupe_(j)
	j.Serveur, j.soloQuoi = s.ID, ""
	c.notifie_(j)
	return c.entree_(s, j, -1), nil
}

// inviteServeur appelle un ami dans la partie ouverte ou l'on est : il entre d'un clic, par le relais. Dans une partie privee, seuls les amis de la personne qui l'a ouverte.
func (c *Central) inviteServeur(j *Joueur, id int64) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	s := c.serveurs[j.Serveur]
	if s == nil {
		for _, x := range c.serveurs {
			if x.Hote == j.ID && !x.pris() {
				s = x
			}
		}
	}
	if s == nil || !s.ouvert() || s.pris() {
		return Dit("Cette partie n’est pas ouverte aux autres")
	}
	if j.Amis[id] == nil {
		return Dit("Vous n’êtes plus amis")
	}
	v := c.joueurs[id]
	if v == nil || v.L == nil {
		return Dit("Cette personne n’est pas en ligne")
	}
	if c.dansPartie[id] != nil {
		return Dit("Cette personne est déjà en partie")
	}
	if !c.laisse_(s, v) {
		return Dit("Cette partie est privée : seuls les amis de la personne qui l’a ouverte peuvent entrer")
	}
	if v.Serveur == s.ID || time.Since(s.Invites[id]) < 5*time.Second {
		return nil
	}
	s.Invites[id] = time.Now()
	v.L.Dit(M{"t": "invitation", "serveur": s.ID, "nom": s.Nom, "carte": s.Carte, "de": M{"id": j.ID, "pseudo": j.Pseudo, "icone": j.P.Icone}, "duree": int(invitationDure.Seconds())})
	return nil
}

// hebergeMain : la permission d'ouvrir un serveur a soi, visible dans la liste.
func (c *Central) hebergeMain(j *Joueur) (M, error) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if c.dansPartie[j.ID] != nil {
		return nil, Dit("Votre partie n’est pas terminée")
	}
	k := jeton()
	c.jetonsHote[k] = &Droit{Compte: j.ID, Fin: time.Now().Add(5 * time.Minute)}
	return M{"jeton": k}, nil
}

// revient : la partie que l'on a quittee continue ; on y rentre.
func (c *Central) revient(j *Joueur) (M, error) {
	c.mu.Lock()
	defer c.mu.Unlock()
	p := c.dansPartie[j.ID]
	if p == nil {
		return nil, Dit("Cette partie est terminée")
	}
	s := p.siege(j.ID)
	switch p.Etat {
	case enChoix:
		j.L.Dit(c.ficheChoix_(p, s))
		return nil, nil
	case enJeu:
	default:
		if p.Prete.IsZero() {
			j.L.Dit(M{"t": "chargement", "partie": p.ID, "carte": p.Def.Carte})
			return nil, nil
		}
	}
	if p.S == nil || p.S.L == nil {
		return nil, Dit("Le serveur de la partie ne répond pas : réessayez dans un instant")
	}
	return c.entree_(p.S, j, s.Num), nil
}

func (c *Central) ficheEnCours_(p *Partie, id int64) M {
	m := M{"t": "en_cours", "partie": p.ID, "etat": p.Etat, "file": p.Def.ID, "carte": p.Def.Carte, "depuis": 0, "seule": p.seule()}
	if !p.Debut.IsZero() {
		m["depuis"] = int(time.Since(p.Debut).Seconds())
	}
	if s := p.siege(id); s != nil {
		m["hero"] = s.Hero
	}
	return m
}
