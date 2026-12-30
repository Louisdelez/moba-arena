package main

import (
	"context"
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net"
	"net/http"
	"net/http/httptest"
	"os"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/coder/websocket"
	"github.com/jackc/pgx/v5"
)

// Ces essais font tourner le vrai service, avec une vraie base jetable, des joueurs et des serveurs robots.
var baseEssai *Base

func TestMain(m *testing.M) {
	if os.Getenv("FIGURANTS") != "" || os.Getenv("FAUX_EPICUBE") != "" { // ils parlent au service en marche : aucune base a ouvrir
		os.Exit(m.Run())
	}
	ctx := context.Background()
	outils, err := cherchePostgres("")
	if err != nil {
		fmt.Println(err)
		os.Exit(1)
	}
	d, _ := os.MkdirTemp("", "moba_central")
	l, err := ouvreLocale(ctx, outils, d, 0)
	if err == nil {
		baseEssai, err = ouvreBase(ctx, l.Url)
	}
	code := 1
	if err != nil {
		fmt.Println(err)
	} else {
		code = m.Run()
		baseEssai.Close()
		l.Ferme()
	}
	os.RemoveAll(d)
	os.Exit(code)
}

// Un autre programme a pris le port de la base depuis la derniere fois : elle s'ouvre ailleurs, avec tout ce qu'elle contenait.
func TestPortPris(t *testing.T) {
	ctx := context.Background()
	outils, err := cherchePostgres("")
	if err != nil {
		t.Fatal(err)
	}
	d := t.TempDir()
	l, err := ouvreLocale(ctx, outils, d, 0)
	if err != nil {
		t.Fatal(err)
	}
	b, err := ouvreBase(ctx, l.Url)
	if err == nil {
		_, err = b.Exec(ctx, "create table temoin (n int); insert into temoin values (7)")
		b.Close()
	}
	avant := l.Port
	l.Ferme()
	if err != nil {
		t.Fatal(err)
	}
	intrus, err := net.Listen("tcp", fmt.Sprintf("127.0.0.1:%d", avant))
	if err != nil {
		t.Fatal(err)
	}
	defer intrus.Close()
	for i := 0; i < 2; i++ { // la deuxieme fois, la base tourne deja : on retrouve son nouveau port
		if l, err = ouvreLocale(ctx, outils, d, 0); err != nil {
			t.Fatal(err)
		}
		if i == 0 {
			defer l.Ferme()
		}
		if l.Port == avant {
			t.Fatal("meme port")
		}
		if b, err = ouvreBase(ctx, l.Url); err != nil {
			t.Fatal(err)
		}
		var n int
		err = b.QueryRow(ctx, "select n from temoin").Scan(&n)
		b.Close()
		if err != nil || n != 7 {
			t.Fatal(n, err)
		}
	}
}

type monde struct {
	t   *testing.T
	c   *Central
	url string
}

var nombre int
var nombreMu sync.Mutex

func numero() int { nombreMu.Lock(); defer nombreMu.Unlock(); nombre++; return nombre }

func ouvreMonde(t *testing.T, regle func(*Config)) *monde {
	cfg := configDefaut()
	cfg.Accepter, cfg.Ordinateurs, cfg.NiveauClassee, cfg.Rythme = 2, 2, 1, 0.12
	if regle != nil {
		regle(&cfg)
	}
	r, err := ouvreRelais("127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	c := nouveauCentral(cfg, baseEssai, r)
	c.portes = nouveauFrein(100000, time.Minute)
	c.comptes.parIP, c.comptes.creation = nouveauFrein(100000, time.Minute), nouveauFrein(100000, time.Minute)
	c.mu.Lock()
	c.prochain += int64(numero()) * 100000 // plusieurs services partagent la meme base d'essai
	c.mu.Unlock()
	go c.tourne()
	s := httptest.NewServer(c.routes())
	t.Cleanup(func() { close(c.stop); s.Close(); c.suite.Fin(); r.Ferme() })
	return &monde{t: t, c: c, url: "ws" + strings.TrimPrefix(s.URL, "http")}
}

// ------------------------------------------------------------------ Un robot : joueur ou serveur
type robot struct {
	t      *testing.T
	m      *monde
	ws     *websocket.Conn
	nom    string
	id     int64
	mu     sync.Mutex
	recus  []map[string]any
	n      int64
	quand  func(map[string]any)
	ident  string
	mdp    string
	jeton  string
	secret string
}

func (m *monde) relie(chemin string) *robot {
	ws, _, err := websocket.Dial(context.Background(), m.url+chemin, nil)
	if err != nil {
		m.t.Fatal(err)
	}
	ws.SetReadLimit(1 << 20)
	r := &robot{t: m.t, m: m, ws: ws}
	m.t.Cleanup(func() { ws.CloseNow() })
	go func() {
		for {
			_, o, err := ws.Read(context.Background())
			if err != nil {
				return
			}
			var x map[string]any
			json.Unmarshal(o, &x)
			r.mu.Lock()
			r.recus = append(r.recus, x)
			q := r.quand
			r.mu.Unlock()
			if q != nil {
				q(x)
			}
		}
	}()
	return r
}

func (r *robot) dit(m M) int64 {
	r.mu.Lock()
	r.n++
	n := r.n
	r.mu.Unlock()
	m["n"] = n
	o, _ := json.Marshal(m)
	r.ws.Write(context.Background(), websocket.MessageText, o)
	return n
}

// attend le premier message qui convient, et l'enleve.
func (r *robot) attend(quoi string, f func(map[string]any) bool) map[string]any {
	r.t.Helper()
	return r.attendMax(quoi, 12*time.Second, f)
}

func (r *robot) attendMax(quoi string, d time.Duration, f func(map[string]any) bool) map[string]any {
	r.t.Helper()
	fin := time.Now().Add(d)
	for time.Now().Before(fin) {
		r.mu.Lock()
		for i, x := range r.recus {
			if x["t"] == quoi && (f == nil || f(x)) {
				r.recus = append(r.recus[:i:i], r.recus[i+1:]...)
				r.mu.Unlock()
				return x
			}
		}
		r.mu.Unlock()
		time.Sleep(5 * time.Millisecond)
	}
	r.mu.Lock()
	defer r.mu.Unlock()
	l := []any{}
	for _, x := range r.recus {
		l = append(l, x["t"])
	}
	r.t.Fatalf("%s attend toujours « %s » ; recus : %v", r.nom, quoi, l)
	return nil
}

func (r *robot) vide() { r.mu.Lock(); r.recus = nil; r.mu.Unlock() }

// demande envoie et attend la reponse ; l'erreur est la phrase montree au joueur.
func (r *robot) demande(m M) (map[string]any, string) {
	r.t.Helper()
	n := r.dit(m)
	x := r.attend("r", func(x map[string]any) bool { return x["n"] == float64(n) })
	s, _ := x["non"].(string)
	return x, s
}

func (r *robot) doit(m M) map[string]any {
	r.t.Helper()
	x, non := r.demande(m)
	if non != "" {
		r.t.Fatalf("%s : %v refuse : %s", r.nom, m["t"], non)
	}
	return x
}

func (r *robot) refuse(m M) string {
	r.t.Helper()
	_, non := r.demande(m)
	if non == "" {
		r.t.Fatalf("%s : %v aurait du etre refuse", r.nom, m["t"])
	}
	return non
}

func (m *monde) joueur() *robot {
	m.t.Helper()
	r := m.relie("/jeu")
	k := numero()
	r.nom, r.ident, r.mdp = fmt.Sprintf("Robot %d", k), fmt.Sprintf("robot%d", k), "essai-"+jeton()
	x := r.doit(M{"t": "inscrit", "identifiant": r.ident, "pseudo": r.nom, "mdp": r.mdp, "version": "essai"})
	r.jeton, r.secret = x["jeton"].(string), x["secours"].(string)
	r.id = int64(r.attend("bienvenue", nil)["id"].(float64))
	return r
}

func (m *monde) joueurs(n int) []*robot {
	r := make([]*robot, n)
	var w sync.WaitGroup
	for i := range r {
		w.Add(1)
		go func() { defer w.Done(); r[i] = m.joueur() }()
	}
	w.Wait()
	return r
}

func (r *robot) cherche(file string, heberge bool) {
	r.t.Helper()
	r.doit(M{"t": "groupe_ouvre", "file": file, "hote": heberge})
	r.doit(M{"t": "cherche"})
}

// serveurRobot tient une partie comme le ferait le jeu : il s'inscrit au relais, attend les joueurs, puis annonce la fin.
type serveurRobot struct {
	*robot
	udp    *net.UDPConn
	canaux map[uint32]int64
	partie map[string]any
	la     chan int64
	port   int
}

func (m *monde) heberge(jetonHote string) *serveurRobot {
	s := &serveurRobot{robot: m.relie("/serveur"), canaux: map[uint32]int64{}, la: make(chan int64, 64)}
	s.nom = "Serveur"
	s.dit(M{"t": "ouvre", "jeton": jetonHote, "nom": "Essai", "places": 10})
	s.branche()
	return s
}

func (s *serveurRobot) branche() {
	a := s.attend("admis", nil)
	s.port = int(a["relais"].(float64))
	s.udp = versRelais(s.t, s.port)
	k, _ := hex.DecodeString(a["salle"].(string))
	inscritRelais(s.t, s.udp, rInscrit, k)
	go func() {
		o := make([]byte, 2048)
		for {
			n, err := s.udp.Read(o)
			if err != nil {
				return
			}
			if n > entete && binary.LittleEndian.Uint32(o) == signeRelais && o[4] == rDonnees { // echo, comme un serveur qui repond
				s.udp.Write(o[:n])
			}
		}
	}()
}

func versRelais(t *testing.T, port int) *net.UDPConn {
	u, err := net.DialUDP("udp", nil, &net.UDPAddr{IP: net.IPv4(127, 0, 0, 1), Port: port})
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { u.Close() })
	return u
}

func inscritRelais(t *testing.T, u *net.UDPConn, genre byte, jeton []byte) byte {
	t.Helper()
	p := make([]byte, 64)
	binary.LittleEndian.PutUint32(p, signeRelais)
	p[4] = genre
	copy(p[5:], jeton)
	copy(p[21:], "echo1234")
	o := make([]byte, 128)
	for range 5 {
		u.Write(p)
		u.SetReadDeadline(time.Now().Add(400 * time.Millisecond))
		if n, err := u.Read(o); err == nil && n == 13 && string(o[5:13]) == "echo1234" {
			u.SetReadDeadline(time.Time{})
			return o[4]
		}
	}
	t.Fatal("le relais ne repond pas")
	return 0
}

// entre fait le trajet d'un joueur : le relais, puis un aller-retour avec le serveur.
func (r *robot) entre(va map[string]any) *net.UDPConn {
	r.t.Helper()
	u := versRelais(r.t, int(va["relais"].(float64)))
	k, _ := hex.DecodeString(va["jeton"].(string))
	if g := inscritRelais(r.t, u, rJoint, k); g != rJointOK {
		r.t.Fatalf("relais : reponse %d", g)
	}
	r.parle(u)
	return u
}

func (r *robot) parle(u *net.UDPConn) {
	r.t.Helper()
	p := append(binary.LittleEndian.AppendUint32(nil, signeJeu), []byte("bonjour de "+r.nom)...)
	o := make([]byte, 2048)
	for range 10 {
		u.Write(p)
		u.SetReadDeadline(time.Now().Add(400 * time.Millisecond))
		if n, err := u.Read(o); err == nil && string(o[:n]) == string(p) {
			return
		}
	}
	r.t.Fatalf("%s n'atteint pas le serveur par le relais", r.nom)
}

// partie mene des robots d'une recherche jusqu'au debut du jeu.
func (m *monde) partie(l []*robot, choix func(*robot, map[string]any)) (*serveurRobot, int64) {
	m.t.Helper()
	for _, r := range l {
		r.accepte(choix)
	}
	var srv *serveurRobot
	fin := time.Now().Add(25 * time.Second)
	for srv == nil && time.Now().Before(fin) {
		for _, r := range l {
			r.mu.Lock()
			for i, x := range r.recus {
				if x["t"] == "heberge" {
					r.recus = append(r.recus[:i:i], r.recus[i+1:]...)
					r.mu.Unlock()
					srv = m.heberge(x["jeton"].(string))
					r.mu.Lock()
					break
				}
			}
			r.mu.Unlock()
		}
		time.Sleep(5 * time.Millisecond)
	}
	if srv == nil {
		m.t.Fatal("personne n'a heberge")
	}
	srv.partie = srv.attendMax("partie", 100*time.Second, nil)
	srv.dit(M{"t": "pret"})
	la := []int64{}
	for _, r := range l {
		r.entre(r.attend("va", nil))
		la = append(la, r.id)
	}
	srv.dit(M{"t": "presence", "comptes": la})
	srv.dit(M{"t": "debut"})
	id := int64(srv.partie["partie"].(float64))
	m.attendQue("le debut", func() bool { p := m.c.parties[id]; return p != nil && p.Etat == enJeu })
	return srv, id
}

func (m *monde) attendQue(quoi string, f func() bool) {
	m.t.Helper()
	for range 2000 {
		m.c.mu.Lock()
		ok := f()
		m.c.mu.Unlock()
		if ok {
			return
		}
		time.Sleep(5 * time.Millisecond)
	}
	m.t.Fatalf("on attend toujours : %s", quoi)
}

// accepte dit oui a « partie trouvee », et choisit un champion quand c'est le moment.
func (r *robot) accepte(choix func(*robot, map[string]any)) {
	if choix == nil {
		choix = premierLibre
	}
	f := func(x map[string]any) {
		switch x["t"] {
		case "trouvee":
			if x["moi"] != true {
				go r.dit(M{"t": "repond_partie", "oui": true})
			}
		case "choix":
			go choix(r, x)
		}
	}
	r.mu.Lock()
	r.quand = f
	l := append([]map[string]any{}, r.recus...)
	r.mu.Unlock()
	for _, x := range l {
		f(x)
	}
}

func monSiege(x map[string]any) map[string]any {
	for _, s := range x["sieges"].([]any) {
		if s := s.(map[string]any); s["siege"] == x["moi"] {
			return s
		}
	}
	return nil
}

// premierLibre : bannit personne, et prend le champion qui porte son numero de siege.
func premierLibre(r *robot, x map[string]any) {
	s := monSiege(x)
	h := int(x["moi"].(float64)) + 20
	switch x["phase"] {
	case "ban":
		if s["ban_ok"] != true {
			r.dit(M{"t": "choix_ban", "hero": -1, "oui": true})
		}
	case "choix":
		if s["verrou"] != true {
			r.dit(M{"t": "choix_verrou", "hero": h})
		}
	case "tour":
		for _, k := range x["tour"].([]any) {
			if k == x["moi"] && s["verrou"] != true {
				r.dit(M{"t": "choix_verrou", "hero": h})
			}
		}
	}
}

func resultats(l []*robot, f func(int) M) []M {
	r := []M{}
	for i, x := range l {
		m := f(i)
		m["compte"] = x.id
		r = append(r, m)
	}
	return r
}

// vieillit fait comme si la partie avait commence plus tot.
func (m *monde) vieillit(id int64, d time.Duration) {
	m.c.mu.Lock()
	m.c.parties[id].Debut = time.Now().Add(-d)
	m.c.mu.Unlock()
}

func (m *monde) pardonne(r *robot) {
	m.t.Helper()
	if err := m.c.modifie(context.Background(), r.id, func(_ context.Context, _ pgx.Tx, p *Profil) error {
		p.Bloque, p.LenteMinutes, p.LenteParties = nil, 0, 0
		return nil
	}); err != nil {
		m.t.Fatal(err)
	}
}

// ------------------------------------------------------------------ Comptes
func TestComptes(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, nil)
	a := m.joueur()
	b := m.relie("/jeu")
	b.nom = "Inconnu"
	if s := b.refuse(M{"t": "groupe_ouvre", "file": "val_rapide"}); s != string(erreurSession) {
		t.Fatalf("sans compte, rien ne doit passer : %s", s)
	}
	for _, x := range []M{
		{"identifiant": "ab", "pseudo": "Quelquun", "mdp": "un-long-secret"},
		{"identifiant": "correct1", "pseudo": "a", "mdp": "un-long-secret"},
		{"identifiant": "correct1", "pseudo": "<b>gras</b>", "mdp": "un-long-secret"},
		{"identifiant": "correct1", "pseudo": "Correct", "mdp": "court"},
		{"identifiant": "correct1", "pseudo": "Correct", "mdp": "password"},
		{"identifiant": a.ident, "pseudo": "Correct", "mdp": "un-long-secret"},
		{"identifiant": "correct1", "pseudo": strings.ToUpper(strings.ReplaceAll(a.nom, " ", "")), "mdp": "un-long-secret"},
	} {
		x["t"] = "inscrit"
		b.refuse(x)
	}
	s1 := b.refuse(M{"t": "connecte", "identifiant": a.ident, "mdp": "faux-mot-de-passe"})
	s2 := b.refuse(M{"t": "connecte", "identifiant": "personne-ici", "mdp": "faux-mot-de-passe"})
	if s1 != s2 {
		t.Fatal("la reponse ne doit pas dire si l'identifiant existe")
	}
	// Connexion ailleurs : la premiere est debranchee
	x := b.doit(M{"t": "connecte", "identifiant": strings.ToUpper(a.ident), "mdp": a.mdp})
	b.attend("bienvenue", nil)
	a.attend("ailleurs", nil)
	// Retour avec le jeton garde
	c := m.relie("/jeu")
	c.nom = "Retour"
	c.doit(M{"t": "reprend", "jeton": x["jeton"]})
	c.attend("bienvenue", nil)
	c.refuse(M{"t": "change_mdp", "mdp": "pas-le-bon-du-tout", "neuf": "un-nouveau-secret"})
	c.doit(M{"t": "change_mdp", "mdp": a.mdp, "neuf": "un-nouveau-secret"})
	// Code de secours : une seule fois
	d := m.relie("/jeu")
	d.nom = "Secours"
	d.refuse(M{"t": "secours", "identifiant": a.ident, "code": "AAAA-AAAA-AAAA-AAAA", "neuf": "encore-un-secret"})
	y := d.doit(M{"t": "secours", "identifiant": a.ident, "code": strings.ToLower(a.secret), "neuf": "encore-un-secret"})
	if y["secours"] == "" || y["secours"] == a.secret {
		t.Fatal("un nouveau code doit remplacer l'ancien")
	}
	e := m.relie("/jeu")
	e.nom = "Vieux"
	e.refuse(M{"t": "secours", "identifiant": a.ident, "code": a.secret, "neuf": "encore-un-secret"})
	e.refuse(M{"t": "reprend", "jeton": x["jeton"]})
	// Rien de lisible dans la base
	var mdp, sec string
	baseEssai.QueryRow(context.Background(), "select mot_de_passe, secours from comptes where identifiant = $1", a.ident).Scan(&mdp, &sec)
	if !strings.HasPrefix(mdp, "argon2id$") || !strings.HasPrefix(sec, "argon2id$") {
		t.Fatal("mots de passe mal gardes")
	}
	// Trop d'essais
	bloque := false
	for range 12 {
		bloque = bloque || strings.HasPrefix(e.refuse(M{"t": "connecte", "identifiant": a.ident, "mdp": "devine-devine"}), "Trop")
	}
	if !bloque {
		t.Fatal("on peut deviner sans fin")
	}
}

// ------------------------------------------------------------------ Amis et messages
func TestAmis(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, nil)
	l := m.joueurs(3)
	a, b, c := l[0], l[1], l[2]
	a.refuse(M{"t": "ami_ajoute", "pseudo": "Personne De Ce Nom"})
	a.refuse(M{"t": "ami_ajoute", "pseudo": a.nom})
	a.doit(M{"t": "ami_ajoute", "pseudo": strings.ToLower(b.nom)})
	b.attend("demande", nil)
	a.refuse(M{"t": "dit", "id": b.id, "texte": "pas encore amis"})
	b.doit(M{"t": "ami_repond", "id": a.id, "oui": true})
	f := a.attend("ami", nil)["ami"].(map[string]any)
	if f["etat"] != "ligne" || f["pseudo"] != b.nom {
		t.Fatalf("presence : %v", f)
	}
	a.doit(M{"t": "dit", "id": b.id, "texte": "  salut\n<script>  "})
	if x := b.attend("message", nil); x["texte"] != "salut<script>" || int64(x["de"].(float64)) != a.id {
		t.Fatalf("message : %v", x)
	}
	if x := b.doit(M{"t": "messages", "id": a.id}); len(x["messages"].([]any)) != 1 {
		t.Fatalf("historique : %v", x)
	}
	a.doit(M{"t": "dossier_cree", "nom": "Duo"})
	a.doit(M{"t": "ami_dossier", "id": b.id, "nom": "Duo"})
	a.attend("ami", func(x map[string]any) bool { return x["ami"].(map[string]any)["dossier"] == "Duo" })
	a.doit(M{"t": "dossier_renomme", "nom": "Duo", "neuf": "Trio"})
	a.attend("ami", func(x map[string]any) bool { return x["ami"].(map[string]any)["dossier"] == "Trio" })
	a.doit(M{"t": "dossier_efface", "nom": "Trio"})
	a.attend("ami", func(x map[string]any) bool { return x["ami"].(map[string]any)["dossier"] == "" })
	// Demandes croisees : amis tout de suite
	a.doit(M{"t": "ami_ajoute", "pseudo": c.nom})
	c.attend("demande", nil)
	c.doit(M{"t": "ami_ajoute", "pseudo": a.nom})
	c.attend("ami", nil)
	// Presence : il ouvre un salon, puis s'en va
	b.vide()
	a.doit(M{"t": "groupe_ouvre", "file": "val_rapide"})
	b.attend("ami", func(x map[string]any) bool { return x["ami"].(map[string]any)["etat"] == "salon" })
	// Bloquer : plus d'amitie, plus de messages, et la personne bloquee ne l'apprend pas
	c.doit(M{"t": "bloque", "id": a.id, "oui": true})
	a.attend("ami_parti", nil)
	a.refuse(M{"t": "dit", "id": c.id, "texte": "tu es la ?"})
	a.doit(M{"t": "ami_ajoute", "pseudo": c.nom})
	c.vide()
	time.Sleep(100 * time.Millisecond)
	c.mu.Lock()
	defer c.mu.Unlock()
	if len(c.recus) != 0 {
		t.Fatalf("une personne bloquee ne doit plus rien envoyer : %v", c.recus)
	}
}

// ------------------------------------------------------------------ Une partie rapide complete, hebergee par une des personnes
func TestPartieRapide(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, func(c *Config) { c.Ordinateurs = 60 })
	l := m.joueurs(6)
	for i, r := range l {
		r.cherche("bois_rapide", i == 3) // une seule accepte d'heberger
	}
	// La selection cache ceux d'en face
	vu := make(chan string, 1)
	srv, id := m.partie(l, func(r *robot, x map[string]any) {
		for _, s := range x["sieges"].([]any) {
			if s.(map[string]any)["equipe"] != monSiege(x)["equipe"] {
				select {
				case vu <- "on voit l'equipe d'en face en partie rapide":
				default:
				}
			}
		}
		premierLibre(r, x)
	})
	select {
	case s := <-vu:
		t.Fatal(s)
	default:
	}
	if n := len(srv.partie["sieges"].([]any)); n != 6 {
		t.Fatalf("%d sieges", n)
	}
	eq := map[int64]float64{}
	for _, s := range srv.partie["sieges"].([]any) {
		s := s.(map[string]any)
		if s["hero"].(float64) < 0 || s["compte"].(float64) == 0 {
			t.Fatalf("siege incomplet : %v", s)
		}
		eq[int64(s["compte"].(float64))] = s["equipe"].(float64)
	}
	// Quelqu'un ferme son jeu : il ne peut pas en commencer une autre, et revient dans celle-ci
	q := l[0]
	q.ws.CloseNow()
	n := m.relie("/jeu")
	n.nom, n.id = q.nom+" revenu", q.id
	n.doit(M{"t": "reprend", "jeton": q.jeton})
	n.attend("bienvenue", nil)
	if x := n.attend("en_cours", nil); int64(x["partie"].(float64)) != id {
		t.Fatalf("en cours : %v", x)
	}
	n.refuse(M{"t": "groupe_ouvre", "file": "pont"})
	n.refuse(M{"t": "cherche"})
	n.refuse(M{"t": "rejoint", "id": 1})
	n.entre(n.doit(M{"t": "revient"}))
	l[0] = n
	// Fin : tout le monde recoit son bilan
	m.vieillit(id, 20*time.Minute)
	srv.dit(M{"t": "fin", "vainqueur": 0, "resultats": resultats(l, func(i int) M { return M{"k": 5, "d": 3, "a": 7, "cs": 120, "degats": 15000, "niveau": 15} })})
	for _, r := range l {
		b := r.attend("bilan", nil)
		if b["gagne"] != (eq[r.id] == 0) || b["xp"].(float64) < 50 || b["maitrise"].(float64) <= 0 || b["note"] == "" {
			t.Fatalf("bilan : %v", b)
		}
		if b["lp"] != nil {
			t.Fatal("pas de LP en partie rapide")
		}
	}
	// Honneur : une voix, pas deux, pas a soi
	x := l[1].doit(M{"t": "honore", "partie": id, "id": l[2].id})
	if x["votes"].(float64) != 1 {
		t.Fatalf("voix : %v", x)
	}
	l[2].attend("honore", nil)
	l[1].refuse(M{"t": "honore", "partie": id, "id": l[2].id})
	l[1].refuse(M{"t": "honore", "partie": id + 777, "id": l[3].id})
	h := l[1].doit(M{"t": "voir_profil", "id": l[2].id})
	if len(h["parties"].([]any)) != 1 || len(h["maitrises"].([]any)) != 1 {
		t.Fatalf("profil : %v", h)
	}
	// La partie finie, on peut rejouer
	l[4].doit(M{"t": "groupe_ouvre", "file": "pont", "hote": true})
}

// ------------------------------------------------------------------ Seul a chercher : la partie commence avec l'ordinateur, et les suivants y prennent place
func TestPartieCompletee(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, nil)
	l := m.joueurs(3)
	l[1].cherche("pont", false)
	// Personne n'heberge : on le dit
	l[1].attend("recherche", func(x map[string]any) bool { return x["manque"] == "hote" })
	l[1].doit(M{"t": "annule"})
	l[0].cherche("pont", true)
	srv, id := m.partie(l[:1], func(*robot, map[string]any) {})
	n := 0
	for _, s := range srv.partie["sieges"].([]any) {
		if s.(map[string]any)["compte"].(float64) != 0 {
			n++
		}
	}
	if n != 1 || len(srv.partie["sieges"].([]any)) != 10 {
		t.Fatalf("%d personnes", n)
	}
	for _, r := range l[1:] {
		r.accepte(nil)
		r.cherche("pont", false)
	}
	for _, r := range l[1:] {
		v := r.attendMax("va", 15*time.Second, nil)
		if int64(v["partie"].(float64)) != id || v["siege"].(float64) < 0 {
			t.Fatalf("place : %v", v)
		}
		r.entre(v)
	}
	if a := srv.attend("attend", func(x map[string]any) bool { return int64(x["compte"].(float64)) == l[2].id }); a["siege"].(float64) < 0 {
		t.Fatalf("le serveur doit savoir ou l'asseoir : %v", a)
	}
}

// Contre l'ordinateur seul, partir arrete la partie : rien n'attend, et l'on peut rejouer aussitot. Avec quelqu'un d'autre, elle continue.
func TestQuitteLesOrdinateurs(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, nil)
	l := m.joueurs(2)
	a, b := l[0], l[1]
	a.cherche("pont", true)
	srv, id := m.partie(l[:1], nil)
	if x := a.doit(M{"t": "quitte_partie", "partie": id + 1}); x["finie"] != true {
		t.Fatalf("une autre partie : %v", x)
	}
	m.attendQue("la partie est toujours la", func() bool { return m.c.parties[id] != nil })
	if x := a.doit(M{"t": "quitte_partie", "partie": id}); x["finie"] != true {
		t.Fatalf("seule contre l'ordinateur : %v", x)
	}
	srv.attend("annule", nil)
	m.attendQue("plus de partie", func() bool { return m.c.parties[id] == nil && m.c.dansPartie[a.id] == nil })
	a.refuse(M{"t": "revient"})
	// Aussitot une autre ; puis le jeu se ferme d'un coup : au retour, il sait qu'il n'y avait que l'ordinateur
	a.vide()
	a.doit(M{"t": "cherche"})
	_, id2 := m.partie(l[:1], nil)
	a.ws.CloseNow()
	n := m.relie("/jeu")
	n.nom, n.id = a.nom+" revenu", a.id
	n.doit(M{"t": "reprend", "jeton": a.jeton})
	if x := n.attend("en_cours", nil); int64(x["partie"].(float64)) != id2 || x["seule"] != true {
		t.Fatalf("en cours : %v", x)
	}
	if x := n.doit(M{"t": "quitte_partie", "partie": id2}); x["finie"] != true {
		t.Fatalf("au retour : %v", x)
	}
	// Quelqu'un prend une place de l'ordinateur : partir n'arrete plus rien
	n.cherche("pont", true)
	srv3, id3 := m.partie([]*robot{n}, nil)
	b.accepte(nil)
	b.cherche("pont", false)
	b.entre(b.attendMax("va", 15*time.Second, nil))
	srv3.dit(M{"t": "presence", "comptes": []int64{a.id, b.id}})
	if x := n.doit(M{"t": "quitte_partie", "partie": id3}); x["finie"] != false {
		t.Fatalf("a deux : %v", x)
	}
	n.entre(n.doit(M{"t": "revient"}))
	n.refuse(M{"t": "cherche"})
}

// Une partie commence sans que personne ne soit arrive : elle s'arrete d'elle-meme, au lieu de tourner pour rien chez qui heberge.
func TestPersonneNeVient(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, nil)
	l := m.joueurs(1)
	l[0].cherche("pont", true)
	srv, id := m.partie(l, func(*robot, map[string]any) {})
	srv.dit(M{"t": "presence", "comptes": []int64{}})
	m.attendQue("le depart", func() bool { return !m.c.parties[id].siege(l[0].id).La })
	m.c.mu.Lock()
	p := m.c.parties[id]
	p.Etat, p.Vide = enLance, time.Time{}
	m.c.debute_(p, time.Now().Add(-2*videMax))
	m.c.mu.Unlock()
	l[0].attend("interrompue", nil)
}

// ------------------------------------------------------------------ Draft classee : ordre, bannissements, LP, et un hebergeur qui triche
func TestClassee(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, func(c *Config) { c.Ordinateurs = 60 })
	l := m.joueurs(6)
	ctx := context.Background()
	for _, r := range l { // deja classes, pour voir bouger les points
		m.c.mu.Lock()
		j := m.c.joueurs[r.id]
		g := Rang{Mmr: 1230, Parties: 40, Palier: Argent, Division: 2, LP: 50, Sommet: Argent}
		j.Rangs["3v3"] = g
		m.c.mu.Unlock()
		if _, err := baseEssai.Exec(ctx, "insert into classements (compte, echelle, saison, mmr, parties, palier, division, lp, placements, sommet) values ($1, '3v3', $2, $3, 40, $4, 2, 50, 0, $4)", r.id, m.c.saison, g.Mmr, Argent); err != nil {
			t.Fatal(err)
		}
		r.cherche("bois_classee", true)
	}
	var mu sync.Mutex
	phases, faute := map[string]bool{}, ""
	const banni = 77
	srv, id := m.partie(l, func(r *robot, x map[string]any) {
		s := monSiege(x)
		mu.Lock()
		phases[x["phase"].(string)] = true
		for _, o := range x["sieges"].([]any) {
			o := o.(map[string]any)
			if o["equipe"] != s["equipe"] && (o["pseudo"] != "" || o["vise"].(float64) >= 0 || (x["phase"] == "ban" && o["ban"].(float64) >= 0)) {
				faute = fmt.Sprintf("on voit trop de l'adversaire : %v", o)
			}
		}
		mu.Unlock()
		if x["phase"] == "ban" && s["ban_ok"] != true {
			r.dit(M{"t": "choix_ban", "hero": banni, "oui": true})
			return
		}
		if x["phase"] == "tour" && s["verrou"] != true {
			r.dit(M{"t": "choix_verrou", "hero": banni}) // interdit : ne doit rien faire
		}
		premierLibre(r, x)
	})
	mu.Lock()
	if faute != "" || !phases["declare"] || !phases["ban"] || !phases["revele"] || !phases["tour"] || !phases["final"] {
		t.Fatalf("phases %v ; %s", phases, faute)
	}
	mu.Unlock()
	eq := map[int64]int{}
	for _, s := range srv.partie["sieges"].([]any) {
		s := s.(map[string]any)
		if s["hero"].(float64) == banni {
			t.Fatal("champion banni en jeu")
		}
		eq[int64(s["compte"].(float64))] = int(s["equipe"].(float64))
	}
	m.vieillit(id, 25*time.Minute)
	srv.dit(M{"t": "fin", "vainqueur": 1, "resultats": resultats(l, func(i int) M { return M{"k": 4, "d": 4, "a": 4, "cs": 100, "degats": 9000} })})
	for _, r := range l {
		r.dit(M{"t": "vu_fin", "partie": id, "gagne": eq[r.id] == 1})
	}
	for _, r := range l {
		b := r.attend("bilan", nil)
		lp := b["lp"].(float64)
		if eq[r.id] == 1 && lp < 12 || eq[r.id] == 0 && lp > -12 {
			t.Fatalf("LP : %v", b["lp"])
		}
	}
	x := l[0].doit(M{"t": "tableau", "file": "3v3"})
	if len(x["lignes"].([]any)) < 6 || x["place"].(float64) < 1 {
		t.Fatalf("classement : %v", x)
	}
	// Deuxieme partie : l'hebergeur annonce la victoire de son camp, tous les autres ont vu le contraire
	for _, r := range l {
		r.vide()
		r.doit(M{"t": "cherche"})
	}
	srv, id = m.partie(l, nil)
	clear(eq)
	for _, s := range srv.partie["sieges"].([]any) {
		s := s.(map[string]any)
		eq[int64(s["compte"].(float64))] = int(s["equipe"].(float64))
	}
	m.vieillit(id, 25*time.Minute)
	m.c.mu.Lock()
	hote := m.c.parties[id].Hote
	m.c.mu.Unlock()
	srv.dit(M{"t": "fin", "vainqueur": eq[hote], "resultats": []M{}})
	for _, r := range l {
		r.dit(M{"t": "vu_fin", "partie": id, "gagne": (eq[r.id] != eq[hote]) != (r.id == hote)})
	}
	for _, r := range l {
		r.attend("interrompue", nil)
	}
}

// ------------------------------------------------------------------ Esquive, refus, abandon, serveur qui lache
func TestEsquiveEtAbandon(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, func(c *Config) { c.Ordinateurs = 60 })
	l := m.joueurs(2)
	// Refuser la partie trouvee : l'autre continue de chercher
	for _, r := range l {
		r.cherche("pont_duel", true)
	}
	l[0].attend("trouvee", nil)
	l[0].doit(M{"t": "repond_partie", "oui": false})
	l[0].attend("arret", nil)
	l[1].attend("recherche", func(x map[string]any) bool { return x["avis"] != "" })
	// Quitter la selection : sanction pour l'un, retour en file pour l'autre
	l[0].vide()
	l[1].vide()
	for _, r := range l {
		r.accepte(func(*robot, map[string]any) {})
	}
	l[0].doit(M{"t": "cherche"})
	l[0].attend("choix", nil)
	l[0].doit(M{"t": "choix_quitte"})
	if s := l[0].attend("sanction", nil); s["secondes"].(float64) < 300 {
		t.Fatalf("sanction : %v", s)
	}
	l[1].attend("annulee", nil)
	if s := l[0].refuse(M{"t": "cherche"}); !strings.Contains(s, "min") {
		t.Fatalf("il doit attendre : %s", s)
	}
	m.pardonne(l[0])
	// Abandonner : defaite, honneur en baisse, file lente
	l[0].vide()
	l[1].vide()
	l[0].doit(M{"t": "cherche"})
	srv, id := m.partie(l, nil)
	m.vieillit(id, 20*time.Minute)
	srv.dit(M{"t": "presence", "comptes": []int64{l[1].id}})
	m.attendQue("le depart", func() bool { return !m.c.parties[id].siege(l[0].id).La })
	m.c.mu.Lock()
	m.c.parties[id].siege(l[0].id).Absent = time.Now().Add(-10 * time.Minute)
	v := m.c.parties[id].siege(l[0].id).Equipe
	m.c.mu.Unlock()
	srv.dit(M{"t": "fin", "vainqueur": v, "resultats": []M{}}) // meme si son camp gagne
	if b := l[0].attend("bilan", nil); b["abandon"] != true || b["gagne"] == true || b["xp"].(float64) != 0 || b["sanction"] == nil {
		t.Fatalf("abandon : %v", b)
	}
	if b := l[1].attend("bilan", nil); b["abandon"] == true {
		t.Fatalf("l'autre n'a rien abandonne : %v", b)
	}
	// L'hebergeur coupe son PC : la partie ne compte pas
	l[0].vide()
	l[1].vide()
	m.pardonne(l[0])
	for _, r := range l {
		r.doit(M{"t": "cherche"})
	}
	srv, id = m.partie(l, nil)
	srv.ws.CloseNow()
	m.attendQue("la coupure", func() bool { p := m.c.parties[id]; return p.S.L == nil })
	m.c.mu.Lock()
	m.c.parties[id].S.Perdu = time.Now().Add(-2 * time.Minute)
	m.c.mu.Unlock()
	l[0].attend("interrompue", nil)
	l[1].attend("interrompue", nil)
	l[1].doit(M{"t": "groupe_ouvre", "file": "pont"})
}

// ------------------------------------------------------------------ Groupes, serveurs a la main, mondes
func TestGroupesEtServeurs(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, nil)
	l := m.joueurs(4)
	a, b := l[0], l[1]
	a.doit(M{"t": "ami_ajoute", "pseudo": b.nom})
	b.doit(M{"t": "ami_repond", "id": a.id, "oui": true})
	a.doit(M{"t": "groupe_ouvre", "file": "val_rapide", "postes": []int{2, 3}, "hote": true})
	a.refuse(M{"t": "groupe_invite", "id": l[2].id}) // pas un ami
	a.doit(M{"t": "groupe_invite", "id": b.id})
	i := b.attend("invitation", nil)
	l[2].refuse(M{"t": "groupe_repond", "id": i["groupe"], "oui": true})
	b.doit(M{"t": "groupe_repond", "id": i["groupe"], "oui": true})
	b.refuse(M{"t": "cherche"})
	a.refuse(M{"t": "groupe_file", "file": "ile"}) // on y va seul
	b.doit(M{"t": "groupe_dit", "texte": "pret"})
	a.attend("groupe_message", nil)
	a.doit(M{"t": "cherche"})
	b.attend("recherche", nil)
	b.doit(M{"t": "groupe_quitte"})
	a.attend("arret", nil)
	// Un serveur ouvert a la main, puis un public, dans la meme liste
	j := a.doit(M{"t": "heberge"})
	s := m.heberge(j["jeton"].(string))
	s.dit(M{"t": "etat", "nom": "Chez moi", "carte": "Val", "joueurs": 1, "places": 10, "etat": "salon"})
	p := m.relie("/serveur")
	p.nom = "Public"
	p.dit(M{"t": "annonce", "nom": "Public", "carte": "Terres", "cartes": []string{"Terres"}, "places": 10})
	p.attend("admis", nil)
	m.attendQue("la liste", func() bool {
		n := 0
		for _, x := range m.c.serveurs {
			if x.Carte == "Val" || x.Carte == "Terres" {
				n++
			}
		}
		return n == 2
	})
	x := l[2].doit(M{"t": "serveurs", "carte": "Val"})["serveurs"].([]any)
	if len(x) != 1 || x[0].(map[string]any)["hote"] != a.nom {
		t.Fatalf("liste : %v", x)
	}
	l[2].entre(l[2].doit(M{"t": "rejoint", "id": x[0].(map[string]any)["id"]}))
	// L'ami invite entre d'un clic ; les autres ne peuvent pas etre deranges, ni invites ailleurs que chez soi
	a.refuse(M{"t": "serveur_invite", "id": l[2].id})
	b.refuse(M{"t": "serveur_invite", "id": a.id})
	b.vide()
	a.doit(M{"t": "serveur_invite", "id": b.id})
	i = b.attend("invitation", nil)
	if i["nom"] != "Chez moi" || i["carte"] != "Val" || i["serveur"] != x[0].(map[string]any)["id"] {
		t.Fatalf("invitation : %v", i)
	}
	b.entre(b.doit(M{"t": "rejoint", "id": i["serveur"]}))
	k := m.relie("/serveur")
	k.nom = "Sans droit"
	k.refuse(M{"t": "ouvre", "jeton": "0123"})
	k = m.relie("/serveur")
	k.nom = "Fausse cle"
	k.refuse(M{"t": "annonce", "nom": "Faux", "carte": "Val", "code": "0123"})
	// Survie : la recherche mene au monde public
	l[3].cherche("terres", false)
	if v := l[3].attend("va", nil); v["carte"] != "Terres" {
		t.Fatalf("monde : %v", v)
	}
}

// ------------------------------------------------------------------ Une seule liste, pour la recherche et pour qui choisit a la main
func (r *robot) liste(carte string) []map[string]any {
	r.t.Helper()
	l := []map[string]any{}
	for _, x := range r.doit(M{"t": "serveurs", "carte": carte})["serveurs"].([]any) {
		l = append(l, x.(map[string]any))
	}
	return l
}

func (r *robot) ouvre(m *monde, nom, carte string, places int, privee bool) *serveurRobot {
	r.t.Helper()
	s := &serveurRobot{robot: m.relie("/serveur"), canaux: map[uint32]int64{}}
	s.nom = nom
	s.dit(M{"t": "ouvre", "jeton": r.doit(M{"t": "heberge"})["jeton"], "nom": nom, "carte": carte, "places": places, "joueurs": 1, "privee": privee})
	s.branche()
	s.dit(M{"t": "etat", "nom": nom, "carte": carte, "joueurs": 1, "places": places, "etat": "salon"})
	s.dit(M{"t": "presence", "comptes": []int64{r.id}})
	m.attendQue(nom, func() bool { j := m.c.joueurs[r.id]; return j != nil && j.Serveur != 0 })
	return s
}

// Une partie privee : seuls les amis de la personne qui l'ouvre la voient, y entrent, et y sont invites. La recherche n'y envoie personne.
func TestPartiePrivee(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, nil)
	l := m.joueurs(3)
	a, b, c := l[0], l[1], l[2]
	for _, x := range [][2]*robot{{a, b}, {b, c}} {
		x[0].doit(M{"t": "ami_ajoute", "pseudo": x[1].nom})
		x[1].doit(M{"t": "ami_repond", "id": x[0].id, "oui": true})
	}
	a.ouvre(m, "Entre nous", "Pont", 10, true)
	if x := c.liste("Pont"); len(x) != 0 {
		t.Fatalf("une inconnue ne doit pas la voir : %v", x)
	}
	x := b.liste("Pont")
	if len(x) != 1 || x[0]["privee"] != true || x[0]["hote"] != a.nom {
		t.Fatalf("l'ami doit la voir : %v", x)
	}
	if s := c.refuse(M{"t": "rejoint", "id": x[0]["id"]}); !strings.Contains(s, "privée") {
		t.Fatalf("refus : %s", s)
	}
	b.entre(b.doit(M{"t": "rejoint", "id": x[0]["id"]}))
	b.refuse(M{"t": "serveur_invite", "id": c.id}) // son amie a lui, pas celle de l'hote
	c.vide()
	c.cherche("pont", false)
	c.attend("recherche", func(x map[string]any) bool { return x["manque"] == "hote" })
}

// Une partie publique ouverte a la main : la recherche y amene du monde, elle compte, et l'on y revient si l'on en sort.
func TestPartieOuverte(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, nil)
	l := m.joueurs(3)
	a, b, c := l[0], l[1], l[2]
	s := a.ouvre(m, "Chez moi", "Val", 10, false)
	x := b.liste("Val")
	if len(x) != 1 || x[0]["privee"] != false {
		t.Fatalf("liste : %v", x)
	}
	id := x[0]["id"].(float64)
	b.accepte(nil)
	b.cherche("val_rapide", false)
	va := b.attend("va", nil)
	if va["serveur"] != id || va["partie"].(float64) != 0 {
		t.Fatalf("la recherche doit choisir dans la liste : %v", va)
	}
	b.entre(va)
	if v := s.attend("attend", func(x map[string]any) bool { return int64(x["compte"].(float64)) == b.id }); v["auto"] != true {
		t.Fatalf("le serveur doit savoir qu'il vient de la recherche : %v", v)
	}
	s.dit(M{"t": "presence", "comptes": []int64{a.id, b.id}})
	sieges := []M{}
	for i := range 10 {
		q := int64(0)
		if i == 0 {
			q = a.id
		} else if i == 5 {
			q = b.id
		} else if i == 6 {
			q = c.id // elle n'est jamais entree : le serveur ne peut pas parler pour elle
		}
		sieges = append(sieges, M{"siege": i, "poste": i % 5, "compte": q, "hero": i})
	}
	s.dit(M{"t": "etat", "nom": "Chez moi", "carte": "Val", "joueurs": 2, "places": 10, "etat": "partie"})
	s.dit(M{"t": "manche", "carte": "Val", "sieges": sieges})
	p := int64(b.attend("manche", nil)["partie"].(float64))
	a.attend("manche", nil)
	m.attendQue("la partie", func() bool { return m.c.parties[p] != nil && m.c.parties[p].personnes() == 2 })
	if x := c.liste("Val"); len(x) != 1 || x[0]["etape"] != "partie" {
		t.Fatalf("une seule ligne, en partie : %v", x)
	}
	// Une place que tient l'ordinateur : la recherche y mene aussi
	c.accepte(nil)
	c.cherche("val_rapide", false)
	if v := c.attend("va", nil); v["serveur"] != id {
		t.Fatalf("en cours de route : %v", v)
	}
	s.dit(M{"t": "presence", "comptes": []int64{a.id, b.id, c.id}})
	s.dit(M{"t": "manche", "carte": "Val", "sieges": sieges})
	c.attend("manche", nil)
	// Sortir ne libere pas : on revient dans la meme partie
	b.refuse(M{"t": "cherche"})
	s.dit(M{"t": "presence", "comptes": []int64{a.id, c.id}})
	v := b.doit(M{"t": "revient"})
	if v["serveur"] != id || int64(v["manche"].(float64)) != p {
		t.Fatalf("retour : %v", v)
	}
	b.entre(v)
	s.dit(M{"t": "presence", "comptes": []int64{a.id, b.id, c.id}})
	m.vieillit(p, 20*time.Minute)
	s.dit(M{"t": "fin", "vainqueur": 0, "resultats": resultats(l, func(i int) M { return M{"k": 5, "d": 3, "a": 7, "cs": 120, "degats": 15000, "niveau": 15} })})
	for i, r := range l {
		if q := r.attend("bilan", nil); int64(q["partie"].(float64)) != p || q["xp"].(float64) <= 0 || q["gagne"] != (i == 0) || q["lp"] != nil {
			t.Fatalf("bilan : %v", q)
		}
	}
	// Le serveur reste ouvert, et la partie suivante est une autre
	s.dit(M{"t": "etat", "nom": "Chez moi", "carte": "Val", "joueurs": 3, "places": 10, "etat": "salon"})
	s.dit(M{"t": "manche", "carte": "Val", "sieges": sieges})
	if q := int64(a.attend("manche", nil)["partie"].(float64)); q == p {
		t.Fatal("une nouvelle partie doit avoir son numero")
	}
	// Tout le monde s'en va : elle ne compte pas
	a.vide()
	s.dit(M{"t": "etat", "nom": "Chez moi", "carte": "Val", "joueurs": 0, "places": 10, "etat": "salon"})
	a.attend("interrompue", nil)
}

// Heberger une aveugle, une draft ou une classee : la partie est dans la liste pendant qu'elle se remplit. On y entre d'un clic ou par la recherche.
func TestPartieQuiSeRemplit(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, func(c *Config) { c.Ordinateurs, c.NiveauDraft = 600, 1 })
	l := m.joueurs(7)
	for _, r := range l {
		r.accepte(func(*robot, map[string]any) {})
	}
	l[1].cherche("bois_draft", false) // sans heberger : rien a montrer
	if x := l[6].liste("BoisTordu"); len(x) != 0 {
		t.Fatalf("personne n'heberge : %v", x)
	}
	l[0].cherche("bois_draft", true)
	une := func(n float64) map[string]any {
		t.Helper()
		x := l[6].liste("BoisTordu")
		if len(x) != 1 || x[0]["etape"] != "attente" || x[0]["file"] != "bois_draft" || x[0]["hote"] != l[0].nom || x[0]["joueurs"] != n || x[0]["places"] != 6.0 {
			t.Fatalf("on attend %v personnes : %v", n, x)
		}
		return x[0]
	}
	id := une(2)["id"]
	if x := l[2].doit(M{"t": "rejoint", "id": id}); x["cherche"] != true {
		t.Fatalf("a la main : %v", x)
	}
	une(3)
	l[3].cherche("bois_draft", false)
	l[4].doit(M{"t": "rejoint", "id": id})
	une(5)
	l[4].refuse(M{"t": "rejoint", "id": id}) // il y est deja
	l[5].doit(M{"t": "rejoint", "id": id})
	for _, r := range l[:6] {
		if x := r.attend("choix", nil); x["genre"] != "draft" {
			t.Fatalf("selection : %v", x)
		}
	}
	x := l[6].liste("BoisTordu")
	if len(x) != 1 || x[0]["etape"] != "choix" || x[0]["libres"] != 0.0 || x[0]["joueurs"] != 6.0 {
		t.Fatalf("elle reste dans la liste, complete : %v", x)
	}
	l[6].refuse(M{"t": "rejoint", "id": x[0]["id"]})
	l[6].refuse(M{"t": "rejoint", "id": id})
	// Une classee aussi
	l[6].cherche("val_classee", true)
	if x := l[6].liste("Val"); len(x) != 1 || x[0]["file"] != "val_classee" || x[0]["etape"] != "attente" {
		t.Fatalf("classee : %v", x)
	}
}

// Une partie rapide commencee avec l'ordinateur : on peut aussi la choisir a la main.
func TestPartieEnCoursALaMain(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, nil)
	l := m.joueurs(2)
	l[0].cherche("pont", true)
	_, id := m.partie(l[:1], func(*robot, map[string]any) {})
	x := l[1].liste("Pont")
	if len(x) != 1 || x[0]["etape"] != "partie" || x[0]["libres"] != 9.0 || x[0]["hote"] != l[0].nom {
		t.Fatalf("liste : %v", x)
	}
	l[1].doit(M{"t": "rejoint", "id": x[0]["id"]})
	v := l[1].attend("va", nil)
	if int64(v["partie"].(float64)) != id {
		t.Fatalf("place : %v", v)
	}
	l[1].entre(v)
}

// ------------------------------------------------------------------ Un serveur public prend les parties automatiques avant les joueurs
func TestServeurPublic(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, nil)
	s := &serveurRobot{robot: m.relie("/serveur"), canaux: map[uint32]int64{}}
	s.nom = "Public"
	s.dit(M{"t": "annonce", "nom": "Public", "carte": "Lice", "cartes": []string{"Lice", "Ile", "Nuee"}, "places": 50, "auto": true})
	s.branche()
	r := m.joueur()
	r.accepte(nil)
	r.cherche("lice", false)
	s.attend("reserve", nil)
	p := s.attendMax("partie", 40*time.Second, nil)
	if len(p["sieges"].([]any)) != 16 {
		t.Fatal("seize places dans la Lice")
	}
	s.dit(M{"t": "pret"})
	r.entre(r.attend("va", nil))
	s.dit(M{"t": "presence", "comptes": []int64{r.id}})
	s.dit(M{"t": "debut"})
	id := int64(p["partie"].(float64))
	m.attendQue("le debut", func() bool { p := m.c.parties[id]; return p != nil && p.Etat == enJeu })
	m.vieillit(id, 10*time.Minute)
	// Elimine avant la fin : libre tout de suite
	s.dit(M{"t": "sortie", "resultats": []M{{"compte": r.id, "place": 5, "k": 3}}})
	if b := r.attend("bilan", nil); b["abandon"] == true || b["xp"].(float64) <= 0 {
		t.Fatalf("bilan : %v", b)
	}
	r.doit(M{"t": "groupe_file", "file": "nuee"})
	// Entrainement : gains reduits, mesures par le service
	r.doit(M{"t": "groupe_quitte"})
	r.doit(M{"t": "solo_debut", "carte": "Val"})
	x := r.doit(M{"t": "solo_fin", "oui": true, "gagne": true, "hero": 3, "duree": 99999, "stats": M{"k": 50}})
	if x["xp"].(float64) != 0 {
		t.Fatalf("une partie d'une seconde ne rapporte rien : %v", x)
	}
}

// ------------------------------------------------------------------ Boutique
func TestBoutique(t *testing.T) {
	t.Parallel()
	m := ouvreMonde(t, nil)
	r := m.joueur()
	r.doit(M{"t": "achete_tenue", "hero": 4, "chroma": 2})
	r.attend("profil", func(x map[string]any) bool {
		return x["profil"].(map[string]any)["essence"].(float64) == essenceDeb-prixTenue
	})
	r.doit(M{"t": "achete_tenue", "hero": 4, "chroma": 2}) // deja a lui : gratuit
	r.doit(M{"t": "achete_tenue", "hero": 5, "chroma": 1})
	if _, err := baseEssai.Exec(context.Background(), "update profils set essence = $2 where compte = $1", r.id, prixTenue-1); err != nil {
		t.Fatal(err)
	}
	if s := r.refuse(M{"t": "achete_tenue", "hero": 6, "chroma": 1}); !strings.Contains(s, "essence") {
		t.Fatal(s)
	}
	r.refuse(M{"t": "icone", "icone": nbIcones - 1})
	r.doit(M{"t": "icone", "icone": 3})
	r.doit(M{"t": "prefs", "prefs": M{"poste": 2}})
	r.refuse(M{"t": "prefs", "prefs": []int{1}})
	r.refuse(M{"t": "n_existe_pas"})
}

// ------------------------------------------------------------------ Relais : ni jeton, ni passage
func TestRelais(t *testing.T) {
	t.Parallel()
	r, err := ouvreRelais("127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	defer r.Ferme()
	s := r.OuvreSalle(1)
	su, a, b := versRelais(t, r.Port()), versRelais(t, r.Port()), versRelais(t, r.Port())
	if inscritRelais(t, su, rInscrit, make([]byte, 16)) != rInconnu {
		t.Fatal("un faux jeton passe")
	}
	if inscritRelais(t, su, rInscrit, s.jeton[:]) != rInscritOK {
		t.Fatal("le vrai jeton ne passe pas")
	}
	ka, kb := r.Invite(s), r.Invite(s)
	inscritRelais(t, a, rJoint, ka.jeton[:])
	inscritRelais(t, b, rJoint, kb.jeton[:])
	p := append(binary.LittleEndian.AppendUint32(nil, signeJeu), make([]byte, 1196)...) // le plus gros paquet du jeu
	a.Write(p)
	o := make([]byte, 2048)
	su.SetReadDeadline(time.Now().Add(2 * time.Second))
	n, err := su.Read(o)
	if err != nil || n != len(p)+entete || binary.LittleEndian.Uint32(o[5:]) != ka.id {
		t.Fatalf("recu %d octets, %v", n, err)
	}
	su.Write(o[:n])
	a.SetReadDeadline(time.Now().Add(2 * time.Second))
	if n, err = a.Read(o); err != nil || n != len(p) {
		t.Fatalf("retour : %d octets, %v", n, err)
	}
	// La box change de port en route : le meme jeton suffit pour continuer
	a2 := versRelais(t, r.Port())
	inscritRelais(t, a2, rJoint, ka.jeton[:])
	a2.Write(p)
	su.SetReadDeadline(time.Now().Add(2 * time.Second))
	if n, err = su.Read(o); err != nil || binary.LittleEndian.Uint32(o[5:]) != ka.id {
		t.Fatalf("apres le changement de port : %v", err)
	}
	// Un inconnu ne traverse pas, et un joueur ne peut pas se faire passer pour le serveur
	x := versRelais(t, r.Port())
	x.Write(p)
	f := binary.LittleEndian.AppendUint32(nil, signeRelais)
	f = append(f, rDonnees)
	f = binary.LittleEndian.AppendUint32(f, kb.id)
	b.Write(append(f, p...))
	x.Write(append(f, p...))
	b.SetReadDeadline(time.Now().Add(200 * time.Millisecond))
	su.SetReadDeadline(time.Now().Add(200 * time.Millisecond))
	if n, _ = b.Read(o); n != 0 {
		t.Fatal("un inconnu parle a la place du serveur")
	}
	if n, _ = su.Read(o); n != 0 {
		t.Fatal("un inconnu atteint le serveur")
	}
	r.FermeSalle(s)
	if inscritRelais(t, b, rJoint, kb.jeton[:]) != rInconnu {
		t.Fatal("la salle fermee repond encore")
	}
}

// Le moteur du jeu se presente avec l'adresse du service sans le port ; une page web d'ailleurs reste dehors.
func TestOrigine(t *testing.T) {
	m := ouvreMonde(t, nil)
	for origine, passe := range map[string]bool{"": true, "http://127.0.0.1": true, "https://ailleurs.example": false, "http://127.0.0.1:3000": false} {
		h := http.Header{}
		if origine != "" {
			h.Set("Origin", origine)
		}
		ws, _, err := websocket.Dial(context.Background(), m.url+"/jeu", &websocket.DialOptions{HTTPHeader: h})
		if (err == nil) != passe {
			t.Errorf("origine %q : %v", origine, err)
		}
		if err == nil {
			ws.CloseNow()
		}
	}
}
