package main

import (
	"context"
	"errors"
	"strings"
	"time"
	"unicode"

	"github.com/jackc/pgx/v5"
)

const (
	amisMax     = 300
	demandesMax = 100
	dossiersMax = 30
)

// propre : une ligne ecrite par quelqu'un, sans caracteres caches ni retours forces.
func propre(s string, n int) string {
	var b strings.Builder
	k := 0
	for _, r := range strings.TrimSpace(s) {
		if unicode.Is(unicode.Cf, r) || unicode.IsControl(r) || r == 0x2028 || r == 0x2029 {
			continue
		}
		if k++; k > n {
			break
		}
		b.WriteRune(r)
	}
	return b.String()
}

func (c *Central) demandes(ctx context.Context, id int64) (recues, envoyees []M, err error) {
	recues, envoyees = []M{}, []M{}
	l, err := c.b.Query(ctx, `select d.de = $1, c.id, c.pseudo, p.icone, p.niveau from demandes d join comptes c on c.id = case when d.de = $1 then d.vers else d.de end join profils p on p.compte = c.id
		where d.de = $1 or d.vers = $1 order by d.quand desc`, id)
	if err != nil {
		return
	}
	defer l.Close()
	for l.Next() {
		var moi bool
		var x int64
		var n string
		var ic, ni int
		if err = l.Scan(&moi, &x, &n, &ic, &ni); err != nil {
			return
		}
		m := M{"id": x, "pseudo": n, "icone": ic, "niveau": ni}
		if moi {
			envoyees = append(envoyees, m)
		} else {
			recues = append(recues, m)
		}
	}
	return recues, envoyees, l.Err()
}

func (c *Central) dossiers(ctx context.Context, id int64) ([]string, error) {
	l, err := c.b.Query(ctx, "select nom from dossiers where compte = $1 order by rang, nom", id)
	if err != nil {
		return nil, err
	}
	n, err := pgx.CollectRows(l, pgx.RowTo[string])
	if n == nil {
		n = []string{}
	}
	return n, err
}

func (c *Central) nomsBloques(ctx context.Context, id int64) ([]M, error) {
	r := []M{}
	l, err := c.b.Query(ctx, "select c.id, c.pseudo from bloques b join comptes c on c.id = b.bloque where b.compte = $1 order by c.pseudo", id)
	if err != nil {
		return nil, err
	}
	defer l.Close()
	for l.Next() {
		var x int64
		var n string
		if err := l.Scan(&x, &n); err != nil {
			return nil, err
		}
		r = append(r, M{"id": x, "pseudo": n})
	}
	return r, l.Err()
}

func (c *Central) nonLus(ctx context.Context, id int64) ([]M, error) {
	r := []M{}
	l, err := c.b.Query(ctx, "select de, count(*) from messages where vers = $1 and not lu group by de", id)
	if err != nil {
		return nil, err
	}
	defer l.Close()
	for l.Next() {
		var x int64
		var n int
		if err := l.Scan(&x, &n); err != nil {
			return nil, err
		}
		r = append(r, M{"id": x, "nb": n})
	}
	return r, l.Err()
}

// ajouteAmi envoie une demande ; si l'autre en avait deja envoye une, l'amitie est faite.
func (c *Central) ajouteAmi(ctx context.Context, j *Joueur, pseudo string) (M, error) {
	c.mu.Lock()
	vite := !j.appels.prend(1, 0.2, 10, time.Now())
	c.mu.Unlock()
	if vite {
		return nil, Dit("Doucement : attendez quelques secondes")
	}
	var id int64
	var nom string
	err := c.b.QueryRow(ctx, "select id, pseudo from comptes where pseudo_cle = $1", c.comptes.cle(pseudo)).Scan(&id, &nom)
	if errors.Is(err, pgx.ErrNoRows) {
		return nil, Dit("Personne ne porte ce pseudo")
	}
	if err != nil {
		return nil, err
	}
	if id == j.ID {
		return nil, Dit("C’est votre propre pseudo")
	}
	var ami, moi, lui, croise bool
	var na, nd int
	if err := c.b.QueryRow(ctx, `select exists(select 1 from amis where compte=$1 and ami=$2), exists(select 1 from bloques where compte=$1 and bloque=$2), exists(select 1 from bloques where compte=$2 and bloque=$1), exists(select 1 from demandes where de=$2 and vers=$1),
		(select count(*) from amis where compte=$1), (select count(*) from demandes where de=$1)`, j.ID, id).Scan(&ami, &moi, &lui, &croise, &na, &nd); err != nil {
		return nil, err
	}
	switch {
	case ami:
		return nil, Dit("Vous êtes déjà amis")
	case moi:
		return nil, Dit("Vous avez bloqué cette personne")
	case na >= amisMax:
		return nil, Dit("Votre liste d’amis est pleine")
	case nd >= demandesMax:
		return nil, Dit("Trop de demandes en attente")
	case croise:
		return M{"ami": true, "pseudo": nom}, c.repondAmi(ctx, j, id, true)
	case lui: // rien ne le dit a la personne bloquee
		return M{"pseudo": nom}, nil
	}
	t, err := c.b.Exec(ctx, "insert into demandes (de, vers) values ($1, $2) on conflict do nothing", j.ID, id)
	if err != nil {
		return nil, err
	}
	if t.RowsAffected() > 0 {
		c.mu.Lock()
		if v := c.joueurs[id]; v != nil {
			v.L.Dit(M{"t": "demande", "de": M{"id": j.ID, "pseudo": j.Pseudo, "icone": j.P.Icone, "niveau": j.P.Niveau}})
		}
		c.mu.Unlock()
	}
	return M{"pseudo": nom, "id": id}, nil
}

func (c *Central) repondAmi(ctx context.Context, j *Joueur, de int64, oui bool) error {
	t, err := c.b.Exec(ctx, "delete from demandes where de = $1 and vers = $2", de, j.ID)
	if err != nil {
		return err
	}
	if t.RowsAffected() == 0 {
		return Dit("Cette demande n’existe plus")
	}
	if !oui {
		return nil
	}
	if _, err := c.b.Exec(ctx, "insert into amis (compte, ami) values ($1, $2), ($2, $1) on conflict do nothing", j.ID, de); err != nil {
		return err
	}
	c.b.Exec(ctx, "delete from demandes where de = $1 and vers = $2", j.ID, de)
	lit := func(id int64) (*Ami, error) {
		a := &Ami{ID: id, Vu: time.Now()}
		return a, c.b.QueryRow(ctx, `select c.pseudo, p.statut, p.icone, p.niveau, coalesce(k.palier, -1), coalesce(k.division, 4), coalesce(k.lp, 0), c.vu from comptes c join profils p on p.compte = c.id left join classements k on k.compte = c.id and k.echelle = '5v5' and k.saison = $2 where c.id = $1`, id, c.saison).Scan(&a.Pseudo, &a.Statut, &a.Icone, &a.Niveau, &a.Palier, &a.Division, &a.LP, &a.Vu)
	}
	lui, e1 := lit(de)
	moi, e2 := lit(j.ID)
	if err := errors.Join(e1, e2); err != nil {
		return err
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	j.Amis[de] = lui
	j.L.Dit(M{"t": "ami", "ami": c.ficheAmi_(j, lui)})
	if v := c.joueurs[de]; v != nil {
		v.Amis[j.ID] = moi
		v.L.Dit(M{"t": "ami", "ami": c.ficheAmi_(v, moi), "neuf": true})
	}
	return nil
}

func (c *Central) retireAmi(ctx context.Context, j *Joueur, id int64) error {
	if _, err := c.b.Exec(ctx, "delete from amis where (compte = $1 and ami = $2) or (compte = $2 and ami = $1)", j.ID, id); err != nil {
		return err
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	delete(j.Amis, id)
	j.L.Dit(M{"t": "ami_parti", "id": id})
	if v := c.joueurs[id]; v != nil {
		delete(v.Amis, j.ID)
		v.L.Dit(M{"t": "ami_parti", "id": j.ID})
	}
	return nil
}

func (c *Central) noteAmi(ctx context.Context, j *Joueur, id int64, t string) error {
	t = propre(t, 100)
	if _, err := c.b.Exec(ctx, "update amis set note = $3 where compte = $1 and ami = $2", j.ID, id, t); err != nil {
		return err
	}
	c.changeAmi(j, id, func(a *Ami) { a.Note = t })
	return nil
}

func (c *Central) changeAmi(j *Joueur, id int64, f func(*Ami)) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if a := j.Amis[id]; a != nil {
		f(a)
		j.L.Dit(M{"t": "ami", "ami": c.ficheAmi_(j, a)})
	}
}

func (c *Central) dossierAmi(ctx context.Context, j *Joueur, id int64, nom string) error {
	nom = propre(nom, 24)
	if nom != "" {
		var la bool
		if err := c.b.QueryRow(ctx, "select exists(select 1 from dossiers where compte = $1 and nom = $2)", j.ID, nom).Scan(&la); err != nil {
			return err
		}
		if !la {
			return Dit("Ce dossier n’existe plus")
		}
	}
	if _, err := c.b.Exec(ctx, "update amis set dossier = $3 where compte = $1 and ami = $2", j.ID, id, nom); err != nil {
		return err
	}
	c.changeAmi(j, id, func(a *Ami) { a.Dossier = nom })
	return nil
}

func (c *Central) dossier(ctx context.Context, j *Joueur, e *Entrant) error {
	nom, neuf := propre(e.Nom, 24), propre(e.Neuf, 24)
	if nom == "" {
		return Dit("Donnez un nom au dossier")
	}
	vers := "" // ou vont les amis de ce dossier
	switch e.T {
	case "dossier_cree":
		var n int
		if err := c.b.QueryRow(ctx, "select count(*) from dossiers where compte = $1", j.ID).Scan(&n); err != nil {
			return err
		}
		if n >= dossiersMax {
			return Dit("Vous avez trop de dossiers")
		}
		if t, err := c.b.Exec(ctx, "insert into dossiers (compte, nom, rang) values ($1, $2, $3) on conflict do nothing", j.ID, nom, n); err != nil {
			return err
		} else if t.RowsAffected() == 0 {
			return Dit("Ce dossier existe déjà")
		}
		return c.ditDossiers(ctx, j)
	case "dossier_renomme":
		if neuf == "" {
			return Dit("Donnez un nom au dossier")
		}
		if t, err := c.b.Exec(ctx, "update dossiers set nom = $3 where compte = $1 and nom = $2 and not exists (select 1 from dossiers where compte = $1 and nom = $3)", j.ID, nom, neuf); err != nil {
			return err
		} else if t.RowsAffected() == 0 {
			return Dit("Ce dossier existe déjà")
		}
		vers = neuf
	default:
		if _, err := c.b.Exec(ctx, "delete from dossiers where compte = $1 and nom = $2", j.ID, nom); err != nil {
			return err
		}
	}
	if _, err := c.b.Exec(ctx, "update amis set dossier = $3 where compte = $1 and dossier = $2", j.ID, nom, vers); err != nil {
		return err
	}
	c.mu.Lock()
	for _, a := range j.Amis {
		if a.Dossier == nom {
			a.Dossier = vers
			j.L.Dit(M{"t": "ami", "ami": c.ficheAmi_(j, a)})
		}
	}
	c.mu.Unlock()
	return c.ditDossiers(ctx, j)
}

func (c *Central) ditDossiers(ctx context.Context, j *Joueur) error {
	d, err := c.dossiers(ctx, j.ID)
	if err != nil {
		return err
	}
	c.mu.Lock()
	j.L.Dit(M{"t": "dossiers", "dossiers": d})
	c.mu.Unlock()
	return nil
}

func (c *Central) bloque(ctx context.Context, j *Joueur, id int64, oui bool) error {
	if id == j.ID {
		return nil
	}
	var err error
	if oui {
		if _, err = c.b.Exec(ctx, "insert into bloques (compte, bloque) select $1, id from comptes where id = $2 on conflict do nothing", j.ID, id); err != nil {
			return err
		}
		if _, err = c.b.Exec(ctx, "delete from demandes where (de = $1 and vers = $2) or (de = $2 and vers = $1)", j.ID, id); err != nil {
			return err
		}
		if err = c.retireAmi(ctx, j, id); err != nil {
			return err
		}
	} else if _, err = c.b.Exec(ctx, "delete from bloques where compte = $1 and bloque = $2", j.ID, id); err != nil {
		return err
	}
	l, err := c.nomsBloques(ctx, j.ID)
	if err != nil {
		return err
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	if oui {
		j.Bloques[id] = true
	} else {
		delete(j.Bloques, id)
	}
	j.L.Dit(M{"t": "bloques", "bloques": l})
	return nil
}

// ------------------------------------------------------------------ Messages entre amis
func (c *Central) dit(ctx context.Context, j *Joueur, a int64, texte string) (M, error) {
	texte = propre(texte, 500)
	if texte == "" {
		return nil, nil
	}
	c.mu.Lock()
	ami, vite := j.Amis[a] != nil, !j.dits.prend(1, 1, 8, time.Now())
	c.mu.Unlock()
	if !ami {
		return nil, Dit("Vous n’êtes plus amis")
	}
	if vite {
		return nil, Dit("Doucement : attendez quelques secondes")
	}
	var id int64
	now := time.Now()
	if err := c.b.QueryRow(ctx, "insert into messages (de, vers, texte, quand) values ($1, $2, $3, $4) returning id", j.ID, a, texte, now).Scan(&id); err != nil {
		return nil, err
	}
	m := M{"t": "message", "id": id, "de": j.ID, "vers": a, "texte": texte, "quand": now.Unix()}
	c.mu.Lock()
	if v := c.joueurs[a]; v != nil {
		v.L.Dit(m)
	}
	j.L.Dit(m)
	c.mu.Unlock()
	return nil, nil
}

func (c *Central) messages(ctx context.Context, j *Joueur, avec, avant int64) (M, error) {
	if avant <= 0 {
		avant = 1 << 62
	}
	l, err := c.b.Query(ctx, "select id, de, texte, quand from messages where least(de, vers) = least($1::bigint, $2::bigint) and greatest(de, vers) = greatest($1::bigint, $2::bigint) and id < $3 order by id desc limit 50", j.ID, avec, avant)
	if err != nil {
		return nil, err
	}
	defer l.Close()
	r := []M{}
	for l.Next() {
		var id, de int64
		var t string
		var q time.Time
		if err := l.Scan(&id, &de, &t, &q); err != nil {
			return nil, err
		}
		r = append(r, M{"id": id, "de": de, "texte": t, "quand": q.Unix()})
	}
	return M{"avec": avec, "messages": r}, l.Err()
}
