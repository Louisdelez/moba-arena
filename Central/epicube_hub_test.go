package main

import (
	"context"
	"crypto/ed25519"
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
)

// fauxHub repond comme le service de comptes d'Epicube Hub (server/src/auth.rs) : memes adresses, memes codes, memes phrases.
type fauxHub struct {
	mu       sync.Mutex
	gens     map[string]*fauxCompte // par adresse e-mail
	sessions map[string]*fauxCompte
	verifie  bool // une inscription attend la confirmation de l'adresse
	oublis   []string
	panne    bool
}

type fauxCompte struct {
	uuid, pseudo, courriel, mdp string
	confirme, suspendu          bool
}

func nouveauFauxHub(verifie bool) *fauxHub {
	return &fauxHub{gens: map[string]*fauxCompte{}, sessions: map[string]*fauxCompte{}, verifie: verifie}
}

func (h *fauxHub) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	h.mu.Lock()
	defer h.mu.Unlock()
	dit := func(code int, v any) {
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(code)
		json.NewEncoder(w).Encode(v)
	}
	non := func(code int, s string) { dit(code, M{"error": s}) }
	if h.panne {
		http.Error(w, "<html>502</html>", http.StatusBadGateway)
		return
	}
	var q struct {
		Login    string `json:"login"`
		Username string `json:"username"`
		Email    string `json:"email"`
		Password string `json:"password"`
		Ancien   string `json:"current_password"`
		Neuf     string `json:"new_password"`
	}
	json.NewDecoder(r.Body).Decode(&q)
	ouvre := func(c *fauxCompte) {
		j := jeton()
		h.sessions[j] = c
		dit(200, M{"token": j, "user": M{"id": c.uuid, "username": c.pseudo, "email": c.courriel}, "refresh_token": "r", "expires_at": time.Now().Add(time.Hour).Unix(), "verification_required": false})
	}
	porteur := h.sessions[strings.TrimPrefix(r.Header.Get("Authorization"), "Bearer ")]
	switch r.Method + " " + r.URL.Path {
	case "POST /api/auth/register":
		for _, c := range h.gens {
			if strings.EqualFold(c.pseudo, q.Username) || c.courriel == q.Email {
				non(409, "Ce pseudo ou cet e-mail est déjà utilisé.")
				return
			}
		}
		if q.Password == "refuse-par-epicube" {
			non(400, "Choisissez un autre mot de passe, d’au moins 8 caractères.")
			return
		}
		c := &fauxCompte{uuid: uuidEssai(), pseudo: q.Username, courriel: q.Email, mdp: q.Password, confirme: !h.verifie}
		h.gens[q.Email] = c
		if h.verifie {
			dit(200, M{"token": "", "user": M{"id": c.uuid, "username": c.pseudo, "email": c.courriel}, "verification_required": true})
			return
		}
		ouvre(c)
	case "POST /api/auth/login":
		var c *fauxCompte
		for _, x := range h.gens {
			if strings.EqualFold(x.pseudo, q.Login) || x.courriel == q.Login {
				c = x
			}
		}
		switch {
		case c == nil || c.mdp != q.Password:
			non(401, "Identifiants incorrects.")
		case !c.confirme:
			non(401, "Confirmez votre adresse e-mail avant de vous connecter.")
		case c.suspendu:
			non(403, "Ce compte est suspendu.")
		default:
			ouvre(c)
		}
	case "POST /api/auth/password":
		if porteur == nil || porteur.mdp != q.Ancien {
			non(401, "Identifiants incorrects, lien expiré ou session invalide.")
			return
		}
		porteur.mdp = q.Neuf
		ouvre(porteur)
	case "POST /api/auth/recover":
		h.oublis = append(h.oublis, q.Email)
		dit(200, M{"ok": true})
	case "POST /api/auth/logout":
		delete(h.sessions, strings.TrimPrefix(r.Header.Get("Authorization"), "Bearer "))
		dit(200, M{"ok": true})
	default:
		non(404, "introuvable")
	}
}

func (h *fauxHub) change(f func()) { h.mu.Lock(); f(); h.mu.Unlock() }

// S'inscrire et se connecter dans le jeu : le compte est celui d'Epicube, dans les deux sens.
func TestEpicubeDansLeJeu(t *testing.T) {
	t.Parallel()
	f, h := nouveauFaussaire(), nouveauFauxHub(true)
	s := httptest.NewServer(h)
	defer s.Close()
	m := ouvreMonde(t, func(c *Config) { c.Epicube, c.EpicubeService = f.publique(), s.URL })
	k := numero()
	nom, courriel, mdp := fmt.Sprintf("Lea_%d", k), fmt.Sprintf("Lea.%d@Essai.test", k), "un-long-secret-de-lea"
	r := m.relie("/jeu")
	r.nom = nom
	inscrit := func(pseudo, courriel, mdp string) M {
		return M{"t": "inscrit", "pseudo": pseudo, "identifiant": courriel, "mdp": mdp}
	}
	connecte := func(qui, mdp string) M {
		return M{"t": "connecte", "identifiant": qui, "mdp": mdp, "version": "essai"}
	}
	refuse := func(x M, veut Dit) {
		t.Helper()
		if s := r.refuse(x); s != string(veut) {
			t.Fatalf("%v : %q au lieu de %q", x["t"], s, veut)
		}
	}
	refuse(inscrit("Léa", courriel, mdp), "Le pseudo doit avoir de 3 à 16 lettres sans accent, chiffres ou tirets")
	refuse(inscrit(nom, "pas une adresse", mdp), "Cette adresse e-mail n’est pas valable")
	refuse(inscrit(nom, courriel, "court"), "Le mot de passe doit avoir au moins 8 caractères")
	refuse(inscrit(nom, courriel, "refuse-par-epicube"), "Choisissez un autre mot de passe")
	// L'inscription cree le compte chez Epicube, et attend que l'adresse soit confirmee
	if x := r.doit(inscrit(nom, courriel, mdp)); x["attend"] != true || x["jeton"] != nil {
		t.Fatalf("inscription : %v", x)
	}
	c := h.gens[strings.ToLower(courriel)]
	if c == nil || c.pseudo != nom {
		t.Fatal("le compte Epicube n'existe pas")
	}
	refuse(inscrit(nom, "autre@essai.test", mdp), "Ce pseudo ou cette adresse e-mail est déjà pris")
	refuse(connecte(nom, mdp), "Confirmez votre adresse avec l’e-mail reçu, puis connectez-vous")
	h.change(func() { c.confirme = true })
	refuse(connecte(nom, "pas-le-bon"), erreurPseudoMdp)
	refuse(connecte("personne", mdp), erreurPseudoMdp)
	// Avec le pseudo, ou avec l'adresse
	x := r.doit(connecte(strings.ToUpper(nom), mdp))
	b := r.attend("bienvenue", nil)
	if b["pseudo"] != nom || len(x["jeton"].(string)) != 64 {
		t.Fatalf("bienvenue : %v", b)
	}
	id := int64(b["id"].(float64))
	r2 := m.relie("/jeu")
	r2.doit(connecte(courriel, mdp))
	if y := int64(r2.attend("bienvenue", nil)["id"].(float64)); y != id {
		t.Fatal("l'adresse et le pseudo menent au meme compte")
	}
	// Lance par Epicube Hub : toujours la meme personne
	r3, _ := m.epicube(f, c.uuid, nom)
	if r3.id != id {
		t.Fatal("le launcher et le jeu menent au meme compte")
	}
	// Le mot de passe se change dans le jeu, et vaut partout
	if s := r3.refuse(M{"t": "change_mdp", "mdp": "pas-le-bon", "neuf": "un-autre-secret"}); s != "L’ancien mot de passe est incorrect" {
		t.Fatal(s)
	}
	r3.doit(M{"t": "change_mdp", "mdp": mdp, "neuf": "un-autre-secret"})
	if c.mdp != "un-autre-secret" {
		t.Fatal("le mot de passe d'Epicube doit changer")
	}
	r4 := m.relie("/jeu")
	r4.refuse(M{"t": "reprend", "jeton": x["jeton"]}) // les autres sessions sont fermees
	r4.refuse(connecte(nom, mdp))
	// Oubli : la reponse est la meme, que l'adresse existe ou non
	for _, a := range []string{courriel, "inconnu@essai.test"} {
		if y := r4.doit(M{"t": "secours", "identifiant": a}); y["attend"] != true {
			t.Fatalf("oubli : %v", y)
		}
	}
	if len(h.oublis) != 2 || h.oublis[0] != strings.ToLower(courriel) {
		t.Fatalf("e-mails : %v", h.oublis)
	}
	// Suspendu chez Epicube, ou service en panne : une phrase claire, jamais « mauvais mot de passe »
	h.change(func() { c.suspendu = true })
	if s := r4.refuse(connecte(nom, "un-autre-secret")); s != "Ce compte est suspendu" {
		t.Fatal(s)
	}
	h.change(func() { c.suspendu, h.panne = false, true })
	if s := r4.refuse(connecte(nom, "un-autre-secret")); s != string(erreurHub) {
		t.Fatal(s)
	}
	h.change(func() { h.panne = false })
	// Effacer ses parties redemande le mot de passe ; le compte Epicube, lui, reste
	if s := r3.refuse(M{"t": "supprime_compte", "mdp": mdp}); s != "Mot de passe incorrect" {
		t.Fatal(s)
	}
	r3.doit(M{"t": "supprime_compte", "mdp": "un-autre-secret"})
	var reste int
	baseEssai.QueryRow(context.Background(), "select count(*) from comptes where epicube = $1::uuid", c.uuid).Scan(&reste)
	if reste != 0 || h.gens[c.courriel] == nil {
		t.Fatal("seules les donnees du jeu doivent partir")
	}
	// Aucune session n'est laissee ouverte chez Epicube
	for i := 0; ; i++ {
		h.mu.Lock()
		n := len(h.sessions)
		h.mu.Unlock()
		if n == 0 {
			break
		}
		if i > 100 {
			t.Fatalf("%d sessions oubliees", n)
		}
		time.Sleep(20 * time.Millisecond)
	}
	// Aucun mot de passe d'Epicube dans la base
	baseEssai.QueryRow(context.Background(), "select count(*) from comptes where epicube is not null and (mot_de_passe <> '' or secours <> '')").Scan(&reste)
	if reste != 0 {
		t.Fatal("un mot de passe est reste dans la base")
	}
}

// Sans confirmation par e-mail, on entre des l'inscription ; et trop d'essais sur un compte le ferment un moment.
func TestEpicubeInscriptionDirecte(t *testing.T) {
	t.Parallel()
	f, h := nouveauFaussaire(), nouveauFauxHub(false)
	s := httptest.NewServer(h)
	defer s.Close()
	m := ouvreMonde(t, func(c *Config) { c.Epicube, c.EpicubeService = f.publique(), s.URL })
	nom := fmt.Sprintf("Tom-%d", numero())
	r := m.relie("/jeu")
	if x := r.doit(M{"t": "inscrit", "pseudo": nom, "identifiant": nom + "@essai.test", "mdp": "un-long-secret-de-tom"}); x["jeton"] == nil {
		t.Fatalf("inscription : %v", x)
	}
	if b := r.attend("bienvenue", nil); b["pseudo"] != nom {
		t.Fatalf("pseudo : %v", b["pseudo"])
	}
	q := m.relie("/jeu")
	dit := ""
	for range 9 {
		dit = q.refuse(M{"t": "connecte", "identifiant": nom, "mdp": "au-hasard"})
	}
	if dit != string(erreurTrop) {
		t.Fatal(dit)
	}
	for _, a := range []string{"epicube.ch", "ftp://epicube.ch", "https://"} {
		if _, err := nouveauHub(a); err == nil {
			t.Fatalf("adresse acceptee : %s", a)
		}
	}
}

// Pour Scripts\essai_compte.ps1 -Epicube : de quoi lancer de vrais jeux contre un faux Epicube, avec des cles jetables. Le fichier donne la cle publique,
// l'adresse du faux service de comptes, puis une ligne par joueur (jeton, graine). Il repond jusqu'a ce que le fichier disparaisse, trois minutes au plus.
func TestFauxEpicube(t *testing.T) {
	f := os.Getenv("FAUX_EPICUBE")
	if f == "" {
		t.Skip("seulement a la demande")
	}
	x := nouveauFaussaire()
	h := nouveauFauxHub(os.Getenv("FAUX_EPICUBE_VERIFIE") != "")
	e, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	go http.Serve(e, h)
	l := []string{x.publique(), "http://" + e.Addr().String()}
	for i := range 4 {
		graine := hasard(32)
		x.session = ed25519.NewKeyFromSeed(graine)
		l = append(l, x.jeton(uuidEssai(), fmt.Sprintf("Essai_%c", 'A'+i), time.Now().Add(time.Hour), "EdDSA")+" "+enUrl(graine))
	}
	if err := os.WriteFile(f+".part", []byte(strings.Join(l, "\n")), 0o600); err != nil {
		t.Fatal(err)
	}
	if err := os.Rename(f+".part", f); err != nil {
		t.Fatal(err)
	}
	for fin := time.Now().Add(3 * time.Minute); time.Now().Before(fin); time.Sleep(300 * time.Millisecond) {
		if _, err := os.Stat(f); err != nil {
			return
		}
	}
	os.Remove(f)
}
