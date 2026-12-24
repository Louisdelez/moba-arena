package main

import (
	"context"
	"encoding/json"
	"errors"
	"log"
	"slices"
	"sync"
	"time"

	"github.com/jackc/pgx/v5"
)

// ------------------------------------------------------------------ Ecritures dans l'ordre, sans jamais faire attendre le reste
type Suite struct {
	mu   sync.Mutex
	l    []func(context.Context) error
	cond *sync.Cond
	fin  bool
	fait chan struct{}
}

func nouvelleSuite() *Suite {
	s := &Suite{fait: make(chan struct{})}
	s.cond = sync.NewCond(&s.mu)
	go func() {
		defer close(s.fait)
		for {
			s.mu.Lock()
			for len(s.l) == 0 && !s.fin {
				s.cond.Wait()
			}
			if len(s.l) == 0 {
				s.mu.Unlock()
				return
			}
			f := s.l[0]
			s.l = s.l[1:]
			s.mu.Unlock()
			for i := 0; ; i++ { // la base peut redemarrer : on insiste un peu
				ctx, x := context.WithTimeout(context.Background(), 20*time.Second)
				err := f(ctx)
				x()
				if err == nil {
					break
				}
				log.Printf("ecriture : %v", err)
				if i >= 3 {
					break
				}
				time.Sleep(time.Duration(i+1) * time.Second)
			}
		}
	}()
	return s
}

func (s *Suite) Fait(f func(context.Context) error) {
	s.mu.Lock()
	s.l = append(s.l, f)
	s.cond.Signal()
	s.mu.Unlock()
}

// Fin attend que tout soit ecrit.
func (s *Suite) Fin() {
	s.mu.Lock()
	s.fin = true
	s.cond.Signal()
	s.mu.Unlock()
	<-s.fait
}

// modifie change un profil d'un bloc : dans la base d'abord, puis en memoire.
func (c *Central) modifie(ctx context.Context, id int64, f func(context.Context, pgx.Tx, *Profil) error) error {
	c.plume.Lock()
	defer c.plume.Unlock()
	var p Profil
	err := pgx.BeginFunc(ctx, c.b, func(t pgx.Tx) error {
		var err error
		if p, err = litProfil(ctx, t, id, " for update"); err != nil {
			return err
		}
		if err = f(ctx, t, &p); err != nil {
			return err
		}
		return ecritProfil(ctx, t, id, p)
	})
	if errors.Is(err, pgx.ErrNoRows) {
		return nil // compte efface entre-temps
	}
	if err != nil {
		return err
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	if j := c.joueurs[id]; j != nil {
		p.Prefs, p.Icone, p.Statut = j.P.Prefs, j.P.Icone, j.P.Statut
		j.P = p
		c.ditProfil_(j)
	}
	return nil
}

func (c *Central) puni_(id int64, f func(*Profil, time.Time)) {
	c.suite.Fait(func(ctx context.Context) error {
		return c.modifie(ctx, id, func(_ context.Context, _ pgx.Tx, p *Profil) error { f(p, time.Now()); return nil })
	})
}

func (c *Central) dit1(id int64, m M) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if j := c.joueurs[id]; j != nil {
		j.L.Dit(m)
	}
}

// ------------------------------------------------------------------ Ce que le compte possede
func (c *Central) biens(ctx context.Context, id int64) (tenues [][2]int, icones []int, maitrises []M, err error) {
	tenues, icones, maitrises = [][2]int{}, []int{}, []M{}
	l, err := c.b.Query(ctx, "select hero, chroma from tenues where compte = $1", id)
	if err != nil {
		return
	}
	for l.Next() {
		var t [2]int
		if err = l.Scan(&t[0], &t[1]); err != nil {
			break
		}
		tenues = append(tenues, t)
	}
	l.Close()
	if err = errors.Join(err, l.Err()); err != nil {
		return
	}
	if l, err = c.b.Query(ctx, "select icone from icones where compte = $1", id); err != nil {
		return
	}
	if icones, err = pgx.CollectRows(l, pgx.RowTo[int]); err != nil {
		return
	}
	if icones == nil {
		icones = []int{}
	}
	maitrises, err = c.maitrises(ctx, id, 200)
	return
}

func (c *Central) maitrises(ctx context.Context, id int64, n int) ([]M, error) {
	r := []M{}
	l, err := c.b.Query(ctx, "select hero, points, niveau, marques, etape, saison, meilleure, jouees, gagnees from maitrises where compte = $1 order by points desc limit $2", id, n)
	if err != nil {
		return nil, err
	}
	defer l.Close()
	for l.Next() {
		var h int
		var m Maitrise
		if err := l.Scan(&h, &m.Points, &m.Niveau, &m.Marques, &m.Etape, &m.Saison, &m.Meilleure, &m.Jouees, &m.Gagnees); err != nil {
			return nil, err
		}
		r = append(r, c.ficheMaitrise(h, m))
	}
	return r, l.Err()
}

func (c *Central) gardePrefs(ctx context.Context, j *Joueur, p json.RawMessage) error {
	var x map[string]json.RawMessage
	if len(p) > 48<<10 || json.Unmarshal(p, &x) != nil || x == nil {
		return Dit("Votre jeu et le service ne sont pas de la même version")
	}
	if _, err := c.b.Exec(ctx, "update profils set prefs = $2 where compte = $1", j.ID, []byte(p)); err != nil {
		return err
	}
	c.mu.Lock()
	j.P.Prefs = p
	c.mu.Unlock()
	return nil
}

func iconeGratuite(i int) bool { return i >= 0 && i < nbIcones-nbHeros }

func (c *Central) metIcone(ctx context.Context, j *Joueur, i int) error {
	if i < 0 || i >= nbIcones {
		return nil
	}
	if !iconeGratuite(i) {
		var a bool
		if err := c.b.QueryRow(ctx, "select exists(select 1 from icones where compte = $1 and icone = $2)", j.ID, i).Scan(&a); err != nil {
			return err
		}
		if !a {
			return Dit("Cette icône n’est pas à vous")
		}
	}
	if _, err := c.b.Exec(ctx, "update profils set icone = $2 where compte = $1", j.ID, i); err != nil {
		return err
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	j.P.Icone = i
	c.ditProfil_(j)
	c.ditGroupe_(j.Groupe)
	c.notifie_(j)
	return nil
}

func (c *Central) metStatut(ctx context.Context, j *Joueur, t string) error {
	t = propre(t, 60)
	if _, err := c.b.Exec(ctx, "update profils set statut = $2 where compte = $1", j.ID, t); err != nil {
		return err
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	j.P.Statut = t
	c.ditProfil_(j)
	c.notifie_(j)
	return nil
}

func (c *Central) achete(ctx context.Context, j *Joueur, prix int, sql string, args ...any) error {
	return c.modifie(ctx, j.ID, func(ctx context.Context, t pgx.Tx, p *Profil) error {
		if p.Essence < prix {
			return Dit("Il vous manque de l’essence")
		}
		r, err := t.Exec(ctx, sql, append([]any{j.ID}, args...)...)
		if err != nil {
			return err
		}
		if r.RowsAffected() > 0 { // deux clics ne paient qu'une fois
			p.Essence -= prix
		}
		return nil
	})
}

func (c *Central) acheteTenue(ctx context.Context, j *Joueur, h, k int) (M, error) {
	if !valable(h) || k < 1 || k > nbChromas {
		return nil, Dit("Cette tenue n’existe pas")
	}
	if err := c.achete(ctx, j, prixTenue, "insert into tenues (compte, hero, chroma) values ($1, $2, $3) on conflict do nothing", h, k); err != nil {
		return nil, err
	}
	c.mu.Lock()
	j.Tenues[[2]int{h, k}] = true
	c.mu.Unlock()
	return M{"hero": h, "chroma": k}, nil
}

func (c *Central) acheteIcone(ctx context.Context, j *Joueur, i int) (M, error) {
	if i < 0 || i >= nbIcones || iconeGratuite(i) {
		return nil, Dit("Cette icône n’existe pas")
	}
	return M{"icone": i}, c.achete(ctx, j, prixIcone, "insert into icones (compte, icone) values ($1, $2) on conflict do nothing", i)
}

// ------------------------------------------------------------------ Profils, historique, classement
func (c *Central) voirProfil(ctx context.Context, _ *Joueur, id int64) (M, error) {
	var nom string
	var cree time.Time
	err := c.b.QueryRow(ctx, "select pseudo, cree from comptes where id = $1", id).Scan(&nom, &cree)
	if errors.Is(err, pgx.ErrNoRows) {
		return nil, Dit("Ce compte n’existe plus")
	}
	if err != nil {
		return nil, err
	}
	p, err := litProfil(ctx, c.b, id, "")
	if err != nil {
		return nil, err
	}
	rangs := M{}
	for _, e := range echellesClassees {
		r, err := litRang(ctx, c.b, id, e, c.saison)
		if err != nil {
			return nil, err
		}
		rangs[e] = c.montre(r, e)
	}
	ma, err := c.maitrises(ctx, id, 6)
	if err != nil {
		return nil, err
	}
	h, err := c.historique(ctx, id, 0)
	if err != nil {
		return nil, err
	}
	return M{"id": id, "pseudo": nom, "icone": p.Icone, "niveau": p.Niveau, "statut": p.Statut, "honneur": p.H.Niveau, "victoires": p.Victoires, "defaites": p.Defaites, "depuis": cree.Unix(), "rangs": rangs, "maitrises": ma, "parties": h["parties"]}, nil
}

func (c *Central) historique(ctx context.Context, id, avant int64) (M, error) {
	if avant <= 0 {
		avant = 1 << 62
	}
	l, err := c.b.Query(ctx, `select p.id, p.file, p.fin, p.duree, j.hero, j.k, j.d, j.a, j.cs, j.gold, j.niveau, j.objets, j.place, j.gagne, j.abandon, j.note, j.lp from partie_joueurs j join parties p on p.id = j.partie
		where j.compte = $1 and j.partie < $2 order by j.partie desc limit 20`, id, avant)
	if err != nil {
		return nil, err
	}
	defer l.Close()
	r := []M{}
	for l.Next() {
		var pid int64
		var file, note string
		var fin *time.Time
		var du, h, k, d, a, cs, or, n, pl, lp int
		var ob []int
		var g, ab bool
		if err := l.Scan(&pid, &file, &fin, &du, &h, &k, &d, &a, &cs, &or, &n, &ob, &pl, &g, &ab, &note, &lp); err != nil {
			return nil, err
		}
		m := M{"partie": pid, "file": file, "duree": du, "hero": h, "k": k, "d": d, "a": a, "cs": cs, "or": or, "niveau": n, "objets": ob, "place": pl, "gagne": g, "abandon": ab, "note": note, "lp": lp, "fin": 0}
		if fin != nil {
			m["fin"] = fin.Unix()
		}
		r = append(r, m)
	}
	return M{"parties": r}, l.Err()
}

// tableau : le classement d'une echelle, cinquante lignes a la fois, et la place de qui demande.
func (c *Central) tableau(ctx context.Context, echelle string, avant int64, moi int64) (M, error) {
	if !slices.Contains(echellesClassees, echelle) {
		return nil, Dit("Ce classement n’existe pas")
	}
	const ordre = "palier desc, division asc, lp desc, victoires desc, compte"
	l, err := c.b.Query(ctx, `select c.id, c.pseudo, f.icone, f.niveau, k.palier, k.division, k.lp, k.victoires, k.defaites from classements k join comptes c on c.id = k.compte join profils f on f.compte = c.id
		where k.echelle = $1 and k.saison = $2 and k.palier >= 0 order by k.palier desc, k.division asc, k.lp desc, k.victoires desc, k.compte limit 50 offset $3`, echelle, c.saison, max(0, min(avant, 100000)))
	if err != nil {
		return nil, err
	}
	defer l.Close()
	r := []M{}
	for l.Next() {
		var id int64
		var nom string
		var ic, ni int
		var g Rang
		if err := l.Scan(&id, &nom, &ic, &ni, &g.Palier, &g.Division, &g.LP, &g.Victoires, &g.Defaites); err != nil {
			return nil, err
		}
		r = append(r, M{"id": id, "pseudo": nom, "icone": ic, "niveau": ni, "palier": c.palierMontre(g, echelle), "division": g.Division, "lp": g.LP, "victoires": g.Victoires, "defaites": g.Defaites})
	}
	if err := l.Err(); err != nil {
		return nil, err
	}
	var place, total int
	err = c.b.QueryRow(ctx, "select coalesce((select n from (select compte, row_number() over (order by "+ordre+") n from classements where echelle = $1 and saison = $2 and palier >= 0) x where compte = $3), 0), (select count(*) from classements where echelle = $1 and saison = $2 and palier >= 0)", echelle, c.saison, moi).Scan(&place, &total)
	return M{"echelle": echelle, "avant": avant, "lignes": r, "place": place, "total": total}, err
}

// palierMontre : au-dessus de Diamant, les meilleurs du jour sont Grand Maitre et Challenger.
func (c *Central) palierMontre(r Rang, echelle string) int {
	if r.Palier < Maitre {
		return r.Palier
	}
	s, la := c.seuils.Load(echelle)
	if !la {
		return Maitre
	}
	x := s.([2]int)
	switch {
	case r.LP >= x[1]:
		return Challenger
	case r.LP >= x[0]:
		return GrandMaitre
	}
	return Maitre
}

// ------------------------------------------------------------------ Honneur
func (c *Central) honore(ctx context.Context, j *Joueur, partie, vers int64) (M, error) {
	if vers == j.ID {
		return nil, nil
	}
	var ens, groupe bool
	if err := c.b.QueryRow(ctx, `select count(*) = 2, count(distinct x.groupe) = 1 and min(x.groupe) > 0 from partie_joueurs x join parties p on p.id = x.partie
		where x.partie = $1 and x.compte in ($2, $3) and coalesce(p.fin, now()) > now() - $4::interval`, partie, j.ID, vers, honneurDelai).Scan(&ens, &groupe); err != nil {
		return nil, err
	}
	if !ens {
		return nil, Dit("Il est trop tard pour honorer cette partie")
	}
	restent := 0
	err := c.modifie(ctx, j.ID, func(ctx context.Context, t pgx.Tx, p *Profil) error {
		if p.H.Votes <= 0 {
			return Dit("Vous n’avez plus de voix à donner")
		}
		r, err := t.Exec(ctx, "insert into honneurs (partie, de, vers) values ($1, $2, $3) on conflict do nothing", partie, j.ID, vers)
		if err != nil {
			return err
		}
		if r.RowsAffected() == 0 {
			return Dit("Vous avez déjà honoré cette personne")
		}
		p.H.Votes--
		restent = p.H.Votes
		return nil
	})
	if err != nil {
		return nil, err
	}
	if err := c.modifie(ctx, vers, func(_ context.Context, _ pgx.Tx, p *Profil) error { p.H.Recoit(groupe); return nil }); err != nil {
		return nil, err
	}
	c.dit1(vers, M{"t": "honore", "de": j.Pseudo, "partie": partie})
	return M{"votes": restent, "vers": vers}, nil
}

// ------------------------------------------------------------------ Parties contre l'ordinateur, sur sa propre machine
func (c *Central) soloDebut(j *Joueur, e *Entrant) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	if err := c.occupe_(j); err != nil {
		return err
	}
	j.soloQuoi, j.soloDe = propre(e.Carte, 20), time.Now()
	c.notifie_(j)
	return nil
}

// soloFin : le jeu dit ce qui s'est passe, mais c'est la montre du service qui compte.
func (c *Central) soloFin(ctx context.Context, j *Joueur, e *Entrant) (M, error) {
	c.mu.Lock()
	joue, carte := time.Since(j.soloDe), j.soloQuoi
	j.soloQuoi = ""
	c.notifie_(j)
	c.mu.Unlock()
	if carte == "" || e.Stats == nil || !e.Oui { // « oui » : la partie est allee au bout
		return nil, nil
	}
	regle := ""
	for _, d := range filesDefinies {
		if d.Carte == carte {
			regle = d.Regle
		}
	}
	b := Bilan{Compte: j.ID, Hero: e.Hero, Gagne: e.Gagne}
	now := time.Now()
	err := c.modifie(ctx, j.ID, func(ctx context.Context, t pgx.Tx, p *Profil) error {
		jour := time.Date(now.Year(), now.Month(), now.Day(), 0, 0, 0, 0, time.UTC)
		premiere := e.Gagne && (p.Premiere == nil || p.Premiere.Before(jour))
		b.XP, b.Essence, b.Maitrise, b.Note = Gains(*e.Stats, Contexte{Regle: regle, Duree: min(e.Duree, int(joue.Seconds())), Gagne: e.Gagne, Joueurs: 10}, premiere)
		if premiere && b.XP > 0 {
			p.Premiere = &jour
		}
		b.Niveaux = p.ajoute(b.XP, b.Essence)
		if valable(e.Hero) && b.Maitrise > 0 {
			var err error
			b.M, b.NiveauxMaitrise, err = ajouteMaitrise(ctx, t, j.ID, e.Hero, b.Maitrise, b.Note, e.Gagne, c.saison, now)
			return err
		}
		return nil
	})
	if err != nil {
		return nil, err
	}
	m := M{"solo": true, "carte": carte, "xp": b.XP, "essence": b.Essence, "niveaux": b.Niveaux, "maitrise": b.Maitrise, "maitrise_niveaux": b.NiveauxMaitrise}
	if b.Maitrise > 0 {
		m["champion"] = c.ficheMaitrise(e.Hero, b.M)
	}
	return m, nil
}

// ------------------------------------------------------------------ Entretien
// entretien : une fois par jour, les rangs endormis, les places de Grand Maitre et de Challenger, et le menage.
func (c *Central) entretien() {
	ctx, f := context.WithTimeout(context.Background(), 5*time.Minute)
	defer f()
	jour := time.Now().UTC().Format("2006-01-02")
	if c.b.reglage(ctx, "entretien", "") != jour {
		if err := c.endort(ctx); err != nil {
			log.Printf("entretien : %v", err)
			return
		}
		for _, q := range []string{"delete from sessions where expire < now()", "delete from messages where quand < now() - interval '1 year'", "delete from demandes where quand < now() - interval '90 days'"} {
			if _, err := c.b.Exec(ctx, q); err != nil {
				log.Printf("menage : %v", err)
			}
		}
		c.b.regle(ctx, "entretien", jour)
	}
	c.places(ctx)
}

func (c *Central) places(ctx context.Context) {
	for _, e := range echellesClassees {
		seuil := func(rang, mini int) int {
			n := 0
			if err := c.b.QueryRow(ctx, "select lp from classements where echelle = $1 and saison = $2 and palier = $3 order by lp desc offset $4 limit 1", e, c.saison, Maitre, max(0, rang-1)).Scan(&n); err != nil {
				return mini // moins de monde que de places
			}
			return max(mini, n)
		}
		c.seuils.Store(e, [2]int{seuil(c.cfg.PlacesCh+c.cfg.PlacesGM, lpGM), seuil(c.cfg.PlacesCh, lpChallenger)})
	}
}

func (c *Central) endort(ctx context.Context) error {
	return pgx.BeginFunc(ctx, c.b, func(t pgx.Tx) error {
		for _, e := range echellesClassees {
			l, err := t.Query(ctx, "select compte, "+colonnesRang+" from classements where echelle = $1 and saison = $2 and palier >= $3 and (derniere is null or derniere < now() - interval '1 day') for update", e, c.saison, Diamant)
			if err != nil {
				return err
			}
			type L struct {
				id int64
				r  Rang
			}
			var v []L
			for l.Next() {
				var x L
				if err := l.Scan(append([]any{&x.id}, x.r.champs()...)...); err != nil {
					l.Close()
					return err
				}
				v = append(v, x)
			}
			l.Close()
			if err := l.Err(); err != nil {
				return err
			}
			for _, x := range v {
				if x.r.Jour() {
					if err := ecritRang(ctx, t, x.id, e, c.saison, x.r); err != nil {
						return err
					}
				}
			}
		}
		return nil
	})
}
