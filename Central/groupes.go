package main

import (
	"fmt"
	"slices"
	"time"
)

type Membre struct {
	J      *Joueur
	Postes [2]int // -1 : n'importe lequel
}

type Groupe struct {
	ID      int64
	Chef    int64
	Membres []*Membre
	File    string
	Depuis  time.Time
	Ticket  *Ticket
	Invites map[int64]time.Time
	Ouvre   bool // quelqu'un du groupe est en train d'ouvrir un monde
}

const invitationDure = 2 * time.Minute

func (g *Groupe) membre(id int64) *Membre {
	for _, m := range g.Membres {
		if m.J.ID == id {
			return m
		}
	}
	return nil
}

// occupe : ce qui empeche de changer de groupe ou de file.
func (c *Central) occupe_(j *Joueur) error {
	switch {
	case c.dansPartie[j.ID] != nil:
		return Dit("Votre partie n’est pas terminée")
	case j.Appel != nil:
		return Dit("Une partie vous attend")
	case j.Groupe != nil && j.Groupe.Ticket != nil:
		return Dit("Arrêtez d’abord la recherche")
	}
	return nil
}

func (c *Central) ficheGroupe_(g *Groupe) M {
	l := []M{}
	e := c.files[g.File].Def.Echelle
	for _, m := range g.Membres {
		x := M{"id": m.J.ID, "pseudo": m.J.Pseudo, "icone": m.J.P.Icone, "niveau": m.J.P.Niveau, "postes": m.Postes, "heberge": m.J.Heberge, "honneur": m.J.P.H.Niveau, "la": m.J.L != nil}
		if slices.Contains(echellesClassees, e) {
			x["rang"] = c.montre(m.J.Rangs[e], e)
		}
		l = append(l, x)
	}
	inv := []M{}
	for id := range g.Invites {
		if j := c.joueurs[id]; j != nil {
			inv = append(inv, M{"id": id, "pseudo": j.Pseudo, "icone": j.P.Icone})
		}
	}
	m := M{"t": "groupe", "id": g.ID, "chef": g.Chef, "file": g.File, "membres": l, "invites": inv, "cherche": g.Ticket != nil, "souci": ""}
	if err := c.peutChercher_(g); err != nil {
		m["souci"] = err.Error()
	}
	return m
}

func (c *Central) ditGroupe_(g *Groupe) {
	if g == nil {
		return
	}
	f := c.ficheGroupe_(g)
	for _, m := range g.Membres {
		m.J.L.Dit(f)
	}
}

func (c *Central) ouvreGroupe(j *Joueur, e *Entrant) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	if err := c.occupe_(j); err != nil {
		return err
	}
	if c.files[e.File] == nil {
		return Dit("Ce mode n’existe pas")
	}
	if g := j.Groupe; g != nil && g.Chef == j.ID {
		return c.fileGroupe_(j, e.File)
	} else if g != nil {
		c.quitteGroupe_(j)
	}
	g := &Groupe{ID: c.numero_(), Chef: j.ID, File: e.File, Invites: map[int64]time.Time{}}
	g.Membres = []*Membre{{J: j, Postes: postesVoulus(e.Postes)}}
	j.Groupe, j.Heberge = g, e.Hote
	c.groupes[g.ID] = g
	c.ditGroupe_(g)
	c.notifie_(j)
	return nil
}

func postesVoulus(l []int) [2]int {
	r := [2]int{-1, -1}
	for i := 0; i < 2 && i < len(l); i++ {
		if l[i] >= 0 && l[i] <= 4 {
			r[i] = l[i]
		}
	}
	if r[0] < 0 || r[0] == r[1] {
		r[1] = -1
	}
	return r
}

func (c *Central) fileGroupe(j *Joueur, file string) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.fileGroupe_(j, file)
}

func (c *Central) fileGroupe_(j *Joueur, file string) error {
	g := j.Groupe
	if g == nil || g.Chef != j.ID {
		return Dit("Seule la personne qui mène le groupe peut le faire")
	}
	if err := c.occupe_(j); err != nil {
		return err
	}
	f := c.files[file]
	if f == nil {
		return Dit("Ce mode n’existe pas")
	}
	if len(g.Membres) > f.Def.GroupeMax {
		return Dit(fmt.Sprintf("Ce mode se joue à %d par groupe au plus", f.Def.GroupeMax))
	}
	g.File = file
	c.ditGroupe_(g)
	for _, m := range g.Membres {
		c.notifie_(m.J)
	}
	return nil
}

// reglagesGroupe : postes voulus et case « j'accepte d'heberger ». Chacun regle les siens, meme pendant la recherche pour la case.
func (c *Central) reglagesGroupe(j *Joueur, e *Entrant) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	j.Heberge = e.Hote
	g := j.Groupe
	if g == nil {
		return nil
	}
	if e.Postes != nil && g.Ticket == nil {
		g.membre(j.ID).Postes = postesVoulus(e.Postes)
	}
	c.ditGroupe_(g)
	return nil
}

func (c *Central) inviteGroupe(j *Joueur, id int64) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	g := j.Groupe
	if g == nil {
		return Dit("Choisissez d’abord un mode de jeu")
	}
	if g.Ticket != nil || j.Appel != nil || c.dansPartie[j.ID] != nil {
		return Dit("Arrêtez d’abord la recherche")
	}
	v := c.joueurs[id]
	if j.Amis[id] == nil {
		return Dit("Vous n’êtes plus amis")
	}
	if v == nil || v.L == nil {
		return Dit("Cette personne n’est pas en ligne")
	}
	if g.membre(id) != nil {
		return nil
	}
	if len(g.Membres) >= c.files[g.File].Def.GroupeMax {
		return Dit("Le groupe est plein")
	}
	if c.dansPartie[id] != nil {
		return Dit("Cette personne est déjà en partie")
	}
	if t, la := g.Invites[id]; la && time.Since(t) < 5*time.Second {
		return nil
	}
	g.Invites[id] = time.Now()
	v.L.Dit(M{"t": "invitation", "groupe": g.ID, "file": g.File, "de": M{"id": j.ID, "pseudo": j.Pseudo, "icone": j.P.Icone}, "duree": int(invitationDure.Seconds())})
	c.ditGroupe_(g)
	time.AfterFunc(invitationDure, func() {
		c.mu.Lock()
		defer c.mu.Unlock()
		if t, la := g.Invites[id]; la && time.Since(t) >= invitationDure {
			delete(g.Invites, id)
			c.ditGroupe_(g)
		}
	})
	return nil
}

func (c *Central) repondGroupe(j *Joueur, id int64, oui bool) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	g := c.groupes[id]
	if g == nil {
		if !oui {
			return nil
		}
		return Dit("Ce groupe n’existe plus")
	}
	if _, la := g.Invites[j.ID]; !la {
		return Dit("Cette invitation n’est plus valable")
	}
	if !oui {
		delete(g.Invites, j.ID)
		c.ditGroupe_(g)
		return nil
	}
	if err := c.occupe_(j); err != nil {
		return err
	}
	if g.Ticket != nil || c.dansPartie[g.Chef] != nil {
		return Dit("Le groupe a déjà commencé")
	}
	if len(g.Membres) >= c.files[g.File].Def.GroupeMax {
		return Dit("Le groupe est plein")
	}
	c.quitteGroupe_(j)
	delete(g.Invites, j.ID)
	g.Membres = append(g.Membres, &Membre{J: j, Postes: [2]int{-1, -1}})
	j.Groupe = g
	c.ditGroupe_(g)
	c.notifie_(j)
	return nil
}

func (c *Central) quitteGroupe_(j *Joueur) {
	g := j.Groupe
	if g == nil {
		return
	}
	if j.Appel != nil {
		c.finAppel_(j.Appel, j.ID)
	}
	c.annuleRecherche_(g, j.Pseudo)
	g.Membres = slices.DeleteFunc(g.Membres, func(m *Membre) bool { return m.J == j })
	j.Groupe = nil
	j.L.Dit(M{"t": "groupe", "id": 0})
	if len(g.Membres) == 0 {
		delete(c.groupes, g.ID)
		return
	}
	if g.Chef == j.ID {
		g.Chef = g.Membres[0].J.ID
	}
	c.ditGroupe_(g)
	for _, m := range g.Membres {
		c.notifie_(m.J)
	}
}

func (c *Central) gereGroupe(j *Joueur, e *Entrant) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	g := j.Groupe
	if g == nil || g.Chef != j.ID {
		return Dit("Seule la personne qui mène le groupe peut le faire")
	}
	m := g.membre(e.ID)
	if m == nil || m.J == j {
		return nil
	}
	if err := c.occupe_(j); err != nil {
		return err
	}
	if e.T == "groupe_chef" {
		g.Chef = e.ID
		c.ditGroupe_(g)
		return nil
	}
	c.quitteGroupe_(m.J)
	m.J.L.Dit(M{"t": "avis", "texte": "Vous ne faites plus partie du groupe"})
	c.notifie_(m.J)
	return nil
}

func (c *Central) ditAuGroupe(j *Joueur, texte string) error {
	texte = propre(texte, 300)
	c.mu.Lock()
	defer c.mu.Unlock()
	if texte == "" || j.Groupe == nil {
		return nil
	}
	if !j.dits.prend(1, 1, 8, time.Now()) {
		return Dit("Doucement : attendez quelques secondes")
	}
	for _, m := range j.Groupe.Membres {
		m.J.L.Dit(M{"t": "groupe_message", "de": j.ID, "pseudo": j.Pseudo, "texte": texte})
	}
	return nil
}

// ------------------------------------------------------------------ Lancer et arreter la recherche
func (c *Central) peutChercher_(g *Groupe) error {
	d := c.files[g.File].Def
	n := len(g.Membres)
	if n > d.GroupeMax {
		return Dit(fmt.Sprintf("Ce mode se joue à %d par groupe au plus", d.GroupeMax))
	}
	niveau := 1
	switch d.Genre {
	case "draft":
		niveau = c.cfg.NiveauDraft
	case "classee":
		niveau = c.cfg.NiveauClassee
		if n == 4 {
			return Dit("En classé, un groupe de quatre laisserait une personne seule : venez à 1, 2, 3 ou 5")
		}
	}
	for i, m := range g.Membres {
		if m.J.P.Niveau < niveau {
			return Dit(fmt.Sprintf("%s doit atteindre le niveau %d", m.J.Pseudo, niveau))
		}
		if d.Genre == "classee" && m.J.P.H.Niveau < 2 {
			return Dit(fmt.Sprintf("%s doit remonter son honneur avant de jouer en classé", m.J.Pseudo))
		}
		if d.Genre == "classee" && n < d.Equipe { // une equipe complete peut melanger les rangs
			for _, o := range g.Membres[:i] {
				if !deuxPeuvent(m.J.Rangs[d.Echelle], o.J.Rangs[d.Echelle]) {
					return Dit(fmt.Sprintf("%s et %s ont des rangs trop éloignés", o.J.Pseudo, m.J.Pseudo))
				}
			}
		}
	}
	return nil
}

func (c *Central) lanceRecherche(j *Joueur) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.lanceRecherche_(j, 0)
}

// chez : le groupe qui heberge, quand on l'a choisi dans la liste.
func (c *Central) lanceRecherche_(j *Joueur, chez int64) error {
	g := j.Groupe
	if g == nil {
		return Dit("Choisissez d’abord un mode de jeu")
	}
	if g.Chef != j.ID {
		return Dit("Seule la personne qui mène le groupe peut le faire")
	}
	if c.dansPartie[j.ID] != nil {
		return Dit("Votre partie n’est pas terminée")
	}
	if g.Ticket != nil {
		return nil
	}
	if err := c.peutChercher_(g); err != nil {
		return err
	}
	now := time.Now()
	f := c.files[g.File]
	t := &Ticket{G: g, Depuis: now, Avant: now, Chez: chez}
	for _, m := range g.Membres {
		if c.dansPartie[m.J.ID] != nil {
			return Dit(m.J.Pseudo + " n’a pas fini sa partie")
		}
		if m.J.Appel != nil {
			return Dit("Une partie vous attend")
		}
		if b := m.J.P.Bloque; b != nil && b.After(now) {
			s := int(b.Sub(now).Seconds()) + 1
			if m.J == j {
				return Dit(fmt.Sprintf("Vous pourrez rejouer dans %s", dureeDite(s)))
			}
			return Dit(fmt.Sprintf("%s pourra rejouer dans %s", m.J.Pseudo, dureeDite(s)))
		}
		if m.J.P.LenteParties > 0 {
			if a := now.Add(time.Duration(m.J.P.LenteMinutes) * time.Minute); a.After(t.Avant) {
				t.Avant = a
			}
		}
		if f.Def.Echelle != "" {
			t.Mmr += m.J.Rangs[f.Def.Echelle].Mmr / float64(len(g.Membres))
		}
		m.J.Serveur, m.J.soloQuoi = 0, ""
	}
	if f.Def.Echelle == "" {
		t.Mmr = mmrDepart
	}
	g.Ticket, g.Depuis, g.Ouvre = t, now, false
	clear(g.Invites)
	f.Attente = append(f.Attente, t)
	c.ditGroupe_(g)
	c.ditRecherche_(g, "")
	for _, m := range g.Membres {
		c.notifie_(m.J)
	}
	return nil
}

func dureeDite(s int) string {
	if s < 60 {
		return fmt.Sprintf("%d s", s)
	}
	if s < 3600 {
		return fmt.Sprintf("%d min", (s+59)/60)
	}
	return fmt.Sprintf("%d h", (s+3599)/3600)
}

func (c *Central) ficheRecherche_(t *Ticket) M {
	f := c.files[t.G.File]
	est := f.Moyenne
	if est == 0 {
		est = float64(c.cfg.Ordinateurs * max(1, f.Def.Ordi))
	}
	return M{"t": "recherche", "file": t.G.File, "depuis": time.Since(t.Depuis).Milliseconds(), "estime": int(est), "lente": max(0, int(time.Until(t.Avant).Seconds())), "manque": t.Manque}
}

func (c *Central) ditRecherche_(g *Groupe, avis string) {
	if g.Ticket == nil {
		return
	}
	m := c.ficheRecherche_(g.Ticket)
	m["avis"] = avis
	for _, x := range g.Membres {
		x.J.L.Dit(m)
	}
}

func (c *Central) annuleRecherche_(g *Groupe, qui string) {
	if g == nil || g.Ticket == nil || slices.ContainsFunc(g.Membres, func(m *Membre) bool { return m.J.Appel != nil }) {
		return
	}
	f := c.files[g.File]
	f.Attente = slices.DeleteFunc(f.Attente, func(t *Ticket) bool { return t == g.Ticket })
	g.Ticket, g.Ouvre = nil, false
	motif := ""
	if qui != "" && len(g.Membres) > 1 {
		motif = qui + " a quitté le groupe"
	}
	c.ditGroupe_(g)
	for _, m := range g.Membres {
		m.J.L.Dit(M{"t": "arret", "motif": motif})
		c.notifie_(m.J)
	}
}
