package main

import (
	"context"
	"encoding/json"
	"errors"
	"log"
	"net/http"
	"net/netip"
	"sort"
	"sync"
	"sync/atomic"
	"time"

	"github.com/jackc/pgx/v5"
)

// Central garde en memoire ce qui est vivant (qui est la, qui cherche, quelles parties) ; la base garde ce qui dure.
// Un seul verrou, « mu », tenu tres peu de temps : jamais pendant une requete a la base. Une fonction qui finit par « _ » le veut deja pris.
type Central struct {
	cfg     Config
	b       *Base
	comptes *Comptes
	relais  *Relais
	portes  *Frein
	saison  int

	mandataires []netip.Prefix // serveurs web places devant nous

	mu         sync.Mutex
	joueurs    map[int64]*Joueur
	groupes    map[int64]*Groupe
	files      map[string]*File
	parties    map[int64]*Partie
	dansPartie map[int64]*Partie
	serveurs   map[int64]*Serveur
	jetonsHote map[string]*Droit
	prochain   int64
	stop       chan struct{}
	liens      atomic.Int64 // jeux et serveurs relies en ce moment

	seuils sync.Map   // par echelle : LP qu'il faut pour Grand Maitre et Challenger, [2]int
	suite  *Suite     // ecritures dans l'ordre
	plume  sync.Mutex // un profil change a la fois ; toujours prise avant « mu »
}

func nouveauCentral(cfg Config, b *Base, r *Relais) *Central {
	c := &Central{cfg: cfg, b: b, comptes: nouveauxComptes(b), relais: r, portes: nouveauFrein(60, time.Minute), saison: b.saison(context.Background()),
		joueurs: map[int64]*Joueur{}, groupes: map[int64]*Groupe{}, files: map[string]*File{}, parties: map[int64]*Partie{}, dansPartie: map[int64]*Partie{}, serveurs: map[int64]*Serveur{}, jetonsHote: map[string]*Droit{}, suite: nouvelleSuite(), stop: make(chan struct{})}
	c.comptes.epicube, _ = cleEpicube(cfg.Epicube) // deja verifies par litConfig
	c.comptes.hub, _ = nouveauHub(cfg.EpicubeService)
	c.mandataires, _ = plages(cfg.Mandataires)
	for _, d := range filesDefinies {
		c.files[d.ID] = &File{Def: d}
	}
	// Une partie que le service precedent n'a pas vue finir ne compte pour personne
	b.QueryRow(context.Background(), "select coalesce(max(id), 0) from parties").Scan(&c.prochain)
	b.Exec(context.Background(), "update parties set etat = 'interrompue', fin = now() where etat in ('preparation', 'choix', 'jeu')")
	return c
}

func (c *Central) numero_() int64 { c.prochain++; return c.prochain }

func (c *Central) routes() http.Handler {
	m := http.NewServeMux()
	compte := func(f http.HandlerFunc) http.HandlerFunc {
		return func(w http.ResponseWriter, r *http.Request) {
			c.liens.Add(1)
			defer c.liens.Add(-1)
			f(w, r)
		}
	}
	m.HandleFunc("GET /jeu", compte(c.jeu))
	m.HandleFunc("GET /serveur", compte(c.serveur))
	m.HandleFunc("GET /sante", func(w http.ResponseWriter, r *http.Request) {
		if c.b.Ping(r.Context()) != nil {
			http.Error(w, "base", http.StatusServiceUnavailable)
			return
		}
		w.Write([]byte("ok\n"))
	})
	return m
}

func (c *Central) tourne() {
	vite, lent, jour := time.NewTicker(time.Second), time.NewTicker(10*time.Second), time.NewTicker(10*time.Minute)
	for {
		select {
		case <-c.stop:
			return
		case <-vite.C:
			c.mu.Lock()
			c.absents_(time.Now())
			c.cherche_(time.Now())
			c.veille_(time.Now())
			c.mu.Unlock()
		case <-lent.C:
			c.relais.Menage()
		case <-jour.C:
			c.entretien()
		}
	}
}

// ------------------------------------------------------------------ Joueurs
type Profil struct {
	Niveau, XP, Essence, Icone int
	Statut                     string
	Victoires, Defaites        int
	Premiere                   *time.Time
	Prefs                      json.RawMessage
	H                          Honneur
	Esquives, Refus            int
	EsquiveQuand, RefusQuand   *time.Time
	Abandons                   int
	AbandonQuand               *time.Time
	LenteMinutes, LenteParties int
	Bloque                     *time.Time
	Hebergees, Interrompues    int
}

type Joueur struct {
	ID       int64
	Pseudo   string
	L        *Liaison
	Parti    time.Time // debranche depuis
	Jeton    string
	Version  string
	P        Profil
	Rangs    map[string]Rang
	Amis     map[int64]*Ami
	Bloques  map[int64]bool
	Tenues   map[[2]int]bool
	Absent   bool
	Heberge  bool
	Groupe   *Groupe
	Appel    *Appel
	Serveur  int64               // serveur ouvert ou rejoint, a la main ou par la recherche
	Evite    map[int64]time.Time // ou la recherche vient de l'envoyer : elle ne l'y ramene pas aussitot
	dits     seau
	appels   seau
	soloDe   time.Time
	soloQuoi string
}

type Ami struct {
	ID                                  int64
	Pseudo, Statut, Dossier, Note       string
	Icone, Niveau, Palier, Division, LP int
	Vu                                  time.Time
}

const colonnesProfil = `niveau, xp, essence, icone, statut, victoires, defaites, premiere_jour, prefs, honneur, honneur_points, honneur_dettes, votes, honore, esquives, esquive_quand, refus, refus_quand, abandons, abandon_quand, lente_minutes, lente_parties, bloque_jusqua, hebergees, interrompues`

func (p *Profil) champs() []any {
	return []any{&p.Niveau, &p.XP, &p.Essence, &p.Icone, &p.Statut, &p.Victoires, &p.Defaites, &p.Premiere, &p.Prefs, &p.H.Niveau, &p.H.Points, &p.H.Dettes, &p.H.Votes, &p.H.Honore, &p.Esquives, &p.EsquiveQuand, &p.Refus, &p.RefusQuand, &p.Abandons, &p.AbandonQuand, &p.LenteMinutes, &p.LenteParties, &p.Bloque, &p.Hebergees, &p.Interrompues}
}

type lecteur interface {
	QueryRow(context.Context, string, ...any) pgx.Row
	Query(context.Context, string, ...any) (pgx.Rows, error)
}

func litProfil(ctx context.Context, q lecteur, id int64, pour string) (p Profil, err error) {
	err = q.QueryRow(ctx, "select "+colonnesProfil+" from profils where compte = $1"+pour, id).Scan(p.champs()...)
	return
}

func ecritProfil(ctx context.Context, t pgx.Tx, id int64, p Profil) error {
	_, err := t.Exec(ctx, `update profils set niveau=$2, xp=$3, essence=$4, victoires=$5, defaites=$6, premiere_jour=$7, honneur=$8, honneur_points=$9, honneur_dettes=$10, votes=$11, honore=$12, esquives=$13, esquive_quand=$14, refus=$15, refus_quand=$16, abandons=$17, lente_minutes=$18, lente_parties=$19, bloque_jusqua=$20, hebergees=$21, interrompues=$22, abandon_quand=$23 where compte=$1`,
		id, p.Niveau, p.XP, p.Essence, p.Victoires, p.Defaites, p.Premiere, p.H.Niveau, p.H.Points, p.H.Dettes, p.H.Votes, p.H.Honore, p.Esquives, p.EsquiveQuand, p.Refus, p.RefusQuand, p.Abandons, p.LenteMinutes, p.LenteParties, p.Bloque, p.Hebergees, p.Interrompues, p.AbandonQuand)
	return err
}

const colonnesRang = "mmr, parties, palier, division, lp, placements, bouclier, victoires, defaites, reserve, sommet, derniere"

func (r *Rang) champs() []any {
	return []any{&r.Mmr, &r.Parties, &r.Palier, &r.Division, &r.LP, &r.Placements, &r.Bouclier, &r.Victoires, &r.Defaites, &r.Reserve, &r.Sommet, &r.Derniere}
}

func litRang(ctx context.Context, q lecteur, id int64, echelle string, saison int) (Rang, error) {
	r := rangNeuf()
	err := q.QueryRow(ctx, "select "+colonnesRang+" from classements where compte=$1 and echelle=$2 and saison=$3", id, echelle, saison).Scan(r.champs()...)
	if errors.Is(err, pgx.ErrNoRows) {
		// Premiere partie de la saison : on repart de la precedente, un peu plus bas
		v := rangNeuf()
		if q.QueryRow(ctx, "select "+colonnesRang+" from classements where compte=$1 and echelle=$2 and saison<$3 order by saison desc limit 1", id, echelle, saison).Scan(v.champs()...) == nil {
			return v.NouvelleSaison(), nil
		}
		return rangNeuf(), nil
	}
	return r, err
}

func ecritRang(ctx context.Context, t pgx.Tx, id int64, echelle string, saison int, r Rang) error {
	_, err := t.Exec(ctx, `insert into classements (compte, echelle, saison, mmr, parties, palier, division, lp, placements, bouclier, victoires, defaites, reserve, sommet, derniere)
		values ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15)
		on conflict (compte, echelle, saison) do update set mmr=excluded.mmr, parties=excluded.parties, palier=excluded.palier, division=excluded.division, lp=excluded.lp, placements=excluded.placements, bouclier=excluded.bouclier, victoires=excluded.victoires, defaites=excluded.defaites, reserve=excluded.reserve, sommet=excluded.sommet, derniere=excluded.derniere`,
		id, echelle, saison, r.Mmr, r.Parties, r.Palier, r.Division, r.LP, r.Placements, r.Bouclier, r.Victoires, r.Defaites, r.Reserve, r.Sommet, r.Derniere)
	return err
}

// montre : ce que l'on dit d'un rang. La force cachee le reste.
func (c *Central) montre(r Rang, echelle string) M {
	return M{"palier": c.palierMontre(r, echelle), "division": r.Division, "lp": r.LP, "placements": r.Placements, "victoires": r.Victoires, "defaites": r.Defaites, "reserve": r.Reserve, "bouclier": r.Bouclier}
}

// ------------------------------------------------------------------ Connexion d'un jeu
func (c *Central) jeu(w http.ResponseWriter, r *http.Request) {
	l := c.ouvreLiaison(w, r, 64<<10)
	if l == nil {
		return
	}
	ctx := context.Background()
	var j *Joueur
	hote, defi, ep := hoteDe(r), nouveauDefi(), c.comptes.epicube != nil
	l.Dit(M{"t": "salut", "relais": c.relais.Port(), "adresse_relais": c.cfg.AdresseRelais, "saison": c.saison, "files": c.filesMontrees(), "epicube": ep, "defi": defi})
	garde := time.AfterFunc(15*time.Minute, func() { l.Coupe("personne") }) // un ecran de connexion oublie
	version := ""
	l.lit(func(e *Entrant) {
		if j != nil {
			c.message(ctx, j, l, e)
			return
		}
		if e.Version != "" {
			version = e.Version
		}
		var id Identite
		var err error
		code := ""
		switch {
		case ep && e.T == "epicube":
			id, err = c.comptes.Epicube(ctx, l.ip, e.Jeton, e.Preuve, hote, defi)
		case ep && e.T == "connecte":
			id, err = c.comptes.EpicubeConnecte(ctx, l.ip, e.Identifiant, e.Mdp)
		case ep && (e.T == "inscrit" || e.T == "secours"): // l'identifiant est ici l'adresse e-mail
			attend := e.T == "secours"
			if attend {
				err = c.comptes.EpicubeOubli(ctx, l.ip, e.Identifiant)
			} else {
				id, attend, err = c.comptes.EpicubeInscrit(ctx, l.ip, e.Pseudo, e.Identifiant, e.Mdp)
			}
			if err == nil && attend { // la suite est dans l'e-mail recu
				l.oui(e.N, M{"attend": true})
				return
			}
		case e.T == "inscrit":
			id, code, err = c.comptes.Inscrit(ctx, l.ip, e.Identifiant, e.Pseudo, e.Mdp)
		case e.T == "connecte":
			id, err = c.comptes.Connecte(ctx, l.ip, e.Identifiant, e.Mdp)
		case e.T == "secours":
			id, code, err = c.comptes.Secours(ctx, l.ip, e.Identifiant, e.Code, e.Neuf)
		case e.T == "reprend":
			id, err = c.comptes.Reprend(ctx, l.ip, e.Jeton)
		default:
			err = erreurSession
		}
		if err != nil {
			l.non(e.N, err)
			return
		}
		jt := e.Jeton
		if e.T != "reprend" {
			if jt, err = c.comptes.OuvreSession(ctx, id.ID); err != nil {
				l.non(e.N, err)
				return
			}
		}
		n, err := c.charge(ctx, id)
		if err != nil {
			l.non(e.N, err)
			return
		}
		garde.Stop()
		n.Jeton, n.Version = jt, version
		j = c.entre(n, l)
		l.oui(e.N, M{"jeton": jt, "secours": code})
		c.bienvenue(ctx, j, l)
	})
	garde.Stop()
	if j != nil {
		c.mu.Lock()
		if j.L == l {
			j.L, j.Parti = nil, time.Now()
		}
		c.mu.Unlock()
	}
}

// charge lit tout ce qu'il faut savoir d'une personne.
func (c *Central) charge(ctx context.Context, id Identite) (*Joueur, error) {
	j := &Joueur{ID: id.ID, Pseudo: id.Pseudo, Amis: map[int64]*Ami{}, Bloques: map[int64]bool{}, Tenues: map[[2]int]bool{}, Rangs: map[string]Rang{}}
	var err error
	if j.P, err = litProfil(ctx, c.b, id.ID, ""); err != nil {
		return nil, err
	}
	for _, e := range echelles {
		if j.Rangs[e], err = litRang(ctx, c.b, id.ID, e, c.saison); err != nil {
			return nil, err
		}
	}
	l, err := c.b.Query(ctx, `select a.ami, c.pseudo, p.statut, a.dossier, a.note, p.icone, p.niveau, coalesce(k.palier, -1), coalesce(k.division, 4), coalesce(k.lp, 0), c.vu
		from amis a join comptes c on c.id = a.ami join profils p on p.compte = a.ami left join classements k on k.compte = a.ami and k.echelle = '5v5' and k.saison = $2 where a.compte = $1`, id.ID, c.saison)
	if err != nil {
		return nil, err
	}
	defer l.Close()
	for l.Next() {
		a := &Ami{}
		if err := l.Scan(&a.ID, &a.Pseudo, &a.Statut, &a.Dossier, &a.Note, &a.Icone, &a.Niveau, &a.Palier, &a.Division, &a.LP, &a.Vu); err != nil {
			return nil, err
		}
		j.Amis[a.ID] = a
	}
	if err := l.Err(); err != nil {
		return nil, err
	}
	b, err := c.b.Query(ctx, "select bloque from bloques where compte = $1", id.ID)
	if err != nil {
		return nil, err
	}
	n, err := pgx.CollectRows(b, pgx.RowTo[int64])
	for _, x := range n {
		j.Bloques[x] = true
	}
	if err != nil {
		return nil, err
	}
	t, _, _, err := c.biens(ctx, id.ID)
	for _, x := range t {
		j.Tenues[x] = true
	}
	return j, err
}

// entre branche la connexion. Une seule a la fois par compte : la nouvelle remplace l'ancienne, qui garde sa place dans le groupe, la file ou la partie.
func (c *Central) entre(n *Joueur, l *Liaison) *Joueur {
	c.mu.Lock()
	defer c.mu.Unlock()
	if j := c.joueurs[n.ID]; j != nil {
		if j.L != nil {
			j.L.Dit(M{"t": "ailleurs"})
			j.L.Coupe("connecte ailleurs")
		}
		j.L, j.Pseudo, j.Jeton, j.Version, j.Absent = l, n.Pseudo, n.Jeton, n.Version, false
		j.P, j.Rangs, j.Amis, j.Bloques, j.Tenues = n.P, n.Rangs, n.Amis, n.Bloques, n.Tenues
		return j
	}
	n.L = l
	c.joueurs[n.ID] = n
	return n
}

func (c *Central) bienvenue(ctx context.Context, j *Joueur, l *Liaison) {
	c.b.Exec(ctx, "update comptes set vu = now() where id = $1", j.ID)
	tenues, icones, maitrises, err1 := c.biens(ctx, j.ID)
	recues, envoyees, err2 := c.demandes(ctx, j.ID)
	dossiers, err3 := c.dossiers(ctx, j.ID)
	bloques, err4 := c.nomsBloques(ctx, j.ID)
	nonLus, err5 := c.nonLus(ctx, j.ID)
	if err := errors.Join(err1, err2, err3, err4, err5); err != nil {
		log.Printf("bienvenue : %v", err)
		l.Coupe("base")
		return
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	amis := []M{}
	for _, a := range j.Amis {
		amis = append(amis, c.ficheAmi_(j, a))
	}
	m := M{"t": "bienvenue", "id": j.ID, "pseudo": j.Pseudo, "profil": c.ficheProfil_(j), "tenues": tenues, "icones": icones, "maitrises": maitrises, "amis": amis, "demandes": recues, "envoyees": envoyees, "dossiers": dossiers, "bloques": bloques, "non_lus": nonLus}
	l.Dit(m)
	c.ditGroupe_(j.Groupe)
	if p := c.dansPartie[j.ID]; p != nil {
		l.Dit(c.ficheEnCours_(p, j.ID))
	} else if j.Groupe != nil && j.Groupe.Ticket != nil {
		l.Dit(c.ficheRecherche_(j.Groupe.Ticket))
	}
	c.notifie_(j)
}

// ficheProfil : ce que l'on dit a une personne d'elle-meme.
func (c *Central) ficheProfil_(j *Joueur) M {
	p := j.P
	r := M{}
	for _, e := range echellesClassees {
		r[e] = c.montre(j.Rangs[e], e)
	}
	m := M{"niveau": p.Niveau, "xp": p.XP, "xp_max": xpNiveau(p.Niveau), "essence": p.Essence, "icone": p.Icone, "statut": p.Statut, "victoires": p.Victoires, "defaites": p.Defaites, "honneur": p.H.Niveau, "honneur_part": partHonneur(p.H), "honneur_dettes": p.H.Dettes, "votes": p.H.Votes, "rangs": r, "prefs": p.Prefs, "lente_minutes": p.LenteMinutes, "lente_parties": p.LenteParties, "bloque": 0}
	if p.Bloque != nil {
		if d := time.Until(*p.Bloque); d > 0 {
			m["bloque"] = int(d.Seconds())
		}
	}
	return m
}

func partHonneur(h Honneur) float64 {
	switch h.Niveau {
	case 3:
		return float64(h.Points) / honneur4
	case 4:
		return float64(h.Points) / honneur5
	case 5:
		return 1
	}
	return 0
}

func (c *Central) ditProfil_(j *Joueur) { j.L.Dit(M{"t": "profil", "profil": c.ficheProfil_(j)}) }

// absents : vingt secondes de grace pour une coupure ; ensuite la personne n'est plus la.
func (c *Central) absents_(now time.Time) {
	for id, j := range c.joueurs {
		if j.L == nil && now.Sub(j.Parti) > 20*time.Second {
			c.quitteGroupe_(j)
			delete(c.joueurs, id)
			c.notifie_(j)
		}
	}
}

// ------------------------------------------------------------------ Presence
func (c *Central) etat_(j *Joueur) (etat, file string, depuis int64) {
	if p := c.dansPartie[j.ID]; p != nil {
		if p.Etat == enJeu {
			return "partie", p.Def.ID, p.Debut.Unix()
		}
		return "choix", p.Def.ID, 0
	}
	if j.L == nil {
		return "hors", "", 0
	}
	if j.Serveur != 0 {
		if s := c.serveurs[j.Serveur]; s != nil {
			return "partie", "carte:" + s.Carte, s.Depuis.Unix()
		}
	}
	if j.soloQuoi != "" {
		return "partie", "carte:" + j.soloQuoi, j.soloDe.Unix()
	}
	if g := j.Groupe; g != nil {
		if g.Ticket != nil || j.Appel != nil {
			return "file", g.File, g.Depuis.Unix()
		}
		return "salon", g.File, 0
	}
	if j.Absent {
		return "absent", "", 0
	}
	return "ligne", "", 0
}

// ficheAmi : ce que « v » a le droit de savoir de cet ami.
func (c *Central) ficheAmi_(v *Joueur, a *Ami) M {
	m := M{"id": a.ID, "pseudo": a.Pseudo, "icone": a.Icone, "niveau": a.Niveau, "statut": a.Statut, "dossier": a.Dossier, "note": a.Note, "palier": a.Palier, "division": a.Division, "lp": a.LP, "etat": "hors", "vu": a.Vu.Unix()}
	if j := c.joueurs[a.ID]; j != nil {
		e, f, d := c.etat_(j)
		r := j.Rangs["5v5"]
		a.Icone, a.Niveau, a.Statut, a.Palier, a.Division, a.LP, a.Vu = j.P.Icone, j.P.Niveau, j.P.Statut, c.palierMontre(r, "5v5"), r.Division, r.LP, time.Now()
		m["icone"], m["niveau"], m["statut"], m["palier"], m["division"], m["lp"] = a.Icone, a.Niveau, a.Statut, a.Palier, a.Division, a.LP
		m["etat"], m["file"], m["depuis"] = e, f, d
		if s := c.serveurs[j.Serveur]; s != nil && s.ouvert() && c.laisse_(s, v) {
			m["serveur"] = s.ID // on peut le rejoindre
		} else if p := c.dansPartie[j.ID]; p != nil && p.accueille(time.Now()) > 0 {
			m["serveur"] = p.ID
		}
		if g := j.Groupe; g != nil {
			m["groupe"], m["membres"] = g.ID, len(g.Membres)
		}
	}
	return m
}

// notifie dit aux amis presents ce que fait cette personne.
func (c *Central) notifie_(j *Joueur) {
	for id := range j.Amis {
		if a := c.joueurs[id]; a != nil && a.L != nil {
			if f := a.Amis[j.ID]; f != nil {
				a.L.Dit(M{"t": "ami", "ami": c.ficheAmi_(a, f)})
			}
		}
	}
}

// ------------------------------------------------------------------ Messages d'un jeu
func (c *Central) message(ctx context.Context, j *Joueur, l *Liaison, e *Entrant) {
	m, err := c.repond(ctx, j, e)
	if err != nil {
		l.non(e.N, err)
		return
	}
	if e.N != 0 {
		l.oui(e.N, m)
	}
}

func (c *Central) repond(ctx context.Context, j *Joueur, e *Entrant) (M, error) {
	switch e.T {
	// Compte
	case "deconnecte":
		c.comptes.FermeSession(ctx, j.Jeton)
		c.mu.Lock()
		c.quitteGroupe_(j)
		j.Parti = time.Time{}
		c.mu.Unlock()
		time.AfterFunc(200*time.Millisecond, func() { j.L.Coupe("deconnecte") })
		return nil, nil
	case "change_mdp":
		return nil, c.comptes.ChangeMdp(ctx, j.ID, e.Mdp, e.Neuf, j.Jeton)
	case "supprime_compte":
		if err := c.libre(j); err != nil {
			return nil, err
		}
		if err := c.comptes.Supprime(ctx, j.ID, e.Mdp); err != nil {
			return nil, err
		}
		time.AfterFunc(200*time.Millisecond, func() { j.L.Coupe("supprime") })
		return nil, nil
	// Profil
	case "prefs":
		return nil, c.gardePrefs(ctx, j, e.Prefs)
	case "icone":
		return nil, c.metIcone(ctx, j, e.Icone)
	case "statut":
		return nil, c.metStatut(ctx, j, e.Texte)
	case "absent":
		c.mu.Lock()
		j.Absent = e.Oui
		c.notifie_(j)
		c.mu.Unlock()
		return nil, nil
	case "achete_tenue":
		return c.acheteTenue(ctx, j, e.Hero, e.Chroma)
	case "achete_icone":
		return c.acheteIcone(ctx, j, e.Icone)
	case "voir_profil":
		return c.voirProfil(ctx, j, e.ID)
	case "historique":
		return c.historique(ctx, e.ID, e.Avant)
	case "tableau":
		return c.tableau(ctx, e.File, e.Avant, j.ID)
	case "solo_debut":
		return nil, c.soloDebut(j, e)
	case "solo_fin":
		return c.soloFin(ctx, j, e)
	// Amis
	case "ami_ajoute":
		return c.ajouteAmi(ctx, j, e.Pseudo)
	case "ami_repond":
		return nil, c.repondAmi(ctx, j, e.ID, e.Oui)
	case "ami_annule":
		_, err := c.b.Exec(ctx, "delete from demandes where de = $1 and vers = $2", j.ID, e.ID)
		return nil, err
	case "ami_retire":
		return nil, c.retireAmi(ctx, j, e.ID)
	case "ami_note":
		return nil, c.noteAmi(ctx, j, e.ID, e.Texte)
	case "ami_dossier":
		return nil, c.dossierAmi(ctx, j, e.ID, e.Nom)
	case "dossier_cree", "dossier_efface", "dossier_renomme":
		return nil, c.dossier(ctx, j, e)
	case "bloque":
		return nil, c.bloque(ctx, j, e.ID, e.Oui)
	case "dit":
		return c.dit(ctx, j, e.ID, e.Texte)
	case "messages":
		return c.messages(ctx, j, e.ID, e.Avant)
	case "lu":
		_, err := c.b.Exec(ctx, "update messages set lu = true where vers = $1 and de = $2 and not lu", j.ID, e.ID)
		return nil, err
	// Groupe et recherche
	case "groupe_ouvre":
		return nil, c.ouvreGroupe(j, e)
	case "groupe_file":
		return nil, c.fileGroupe(j, e.File)
	case "groupe_reglages":
		return nil, c.reglagesGroupe(j, e)
	case "groupe_invite":
		return nil, c.inviteGroupe(j, e.ID)
	case "groupe_repond":
		return nil, c.repondGroupe(j, e.ID, e.Oui)
	case "groupe_quitte":
		c.mu.Lock()
		c.quitteGroupe_(j)
		c.notifie_(j)
		c.mu.Unlock()
		return nil, nil
	case "groupe_retire", "groupe_chef":
		return nil, c.gereGroupe(j, e)
	case "groupe_dit":
		return nil, c.ditAuGroupe(j, e.Texte)
	case "cherche":
		return nil, c.lanceRecherche(j)
	case "annule":
		c.mu.Lock()
		c.annuleRecherche_(j.Groupe, "")
		c.mu.Unlock()
		return nil, nil
	case "repond_partie":
		return nil, c.repondAppel(j, e.Oui)
	case "hote_echoue":
		c.mu.Lock()
		if p := c.dansPartie[j.ID]; p != nil && p.Hote == j.ID && p.ID == e.Partie && p.S == nil {
			c.autreHote_(p)
		}
		c.mu.Unlock()
		return nil, nil
	// Parties et serveurs
	case "choix_vise", "choix_ban", "choix_verrou", "choix_tenue", "choix_relance", "choix_banc", "choix_echange", "choix_quitte", "choix_dit":
		return nil, c.choisit(j, e)
	case "revient":
		return c.revient(j)
	case "quitte_partie":
		return c.quittePartie(j, e.Partie), nil
	case "vu_fin":
		c.temoigne(j, e.Partie, e.Gagne)
		return nil, nil
	case "honore":
		return c.honore(ctx, j, e.Partie, e.ID)
	case "serveurs":
		return c.listeServeurs(j, e.Carte), nil
	case "rejoint":
		return c.rejointServeur(j, e.ID)
	case "serveur_invite":
		return nil, c.inviteServeur(j, e.ID)
	case "heberge":
		return c.hebergeMain(j)
	case "quitte_serveur":
		c.mu.Lock()
		j.Serveur = 0
		c.notifie_(j)
		c.mu.Unlock()
		return nil, nil
	}
	return nil, Dit("Votre jeu et le service ne sont pas de la même version")
}

// libre : personne ne change de partie au milieu d'une autre.
func (c *Central) libre(j *Joueur) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	if c.dansPartie[j.ID] != nil {
		return Dit("Votre partie n’est pas terminée")
	}
	return nil
}

func ordonne(l []M, cle string) {
	sort.SliceStable(l, func(a, b int) bool { x, _ := l[a][cle].(int); y, _ := l[b][cle].(int); return x > y })
}
