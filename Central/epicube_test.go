package main

import (
	"context"
	"crypto/ed25519"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"net/http"
	"net/netip"
	"strings"
	"testing"
	"time"
)

// Un faux Epicube Hub : il signe des jetons comme le vrai, et le « jeu » garde la cle privee de sa session.
type faussaire struct {
	service ed25519.PrivateKey
	session ed25519.PrivateKey
}

func nouveauFaussaire() *faussaire {
	return &faussaire{service: ed25519.NewKeyFromSeed(hasard(32)), session: ed25519.NewKeyFromSeed(hasard(32))}
}

func enUrl(o []byte) string { return base64.RawURLEncoding.EncodeToString(o) }

func (f *faussaire) publique() string { return enUrl(f.service.Public().(ed25519.PublicKey)) }

func (f *faussaire) jeton(uuid, pseudo string, fin time.Time, alg string) string {
	t, _ := json.Marshal(map[string]string{"alg": alg, "typ": "JWT"})
	c, _ := json.Marshal(map[string]any{"sub": uuid, "name": pseudo, "exp": fin.Unix(), "key": enUrl(f.session.Public().(ed25519.PublicKey))})
	s := enUrl(t) + "." + enUrl(c)
	return s + "." + enUrl(ed25519.Sign(f.service, []byte(s)))
}

func (f *faussaire) preuve(hote, defi string) string {
	return enUrl(ed25519.Sign(f.session, preuveEpicube(hote, defi)))
}

func uuidEssai() string {
	h := jeton()
	return fmt.Sprintf("%s-%s-%s-%s-%s", h[:8], h[8:12], h[12:16], h[16:20], h[20:])
}

func (m *monde) epicube(f *faussaire, uuid, pseudo string) (*robot, map[string]any) {
	m.t.Helper()
	r := m.relie("/jeu")
	r.nom = pseudo
	s := r.attend("salut", nil)
	if s["epicube"] != true || len(s["defi"].(string)) != 64 {
		m.t.Fatalf("salut : %v", s)
	}
	x := r.doit(M{"t": "epicube", "jeton": f.jeton(uuid, pseudo, time.Now().Add(time.Hour), "EdDSA"), "preuve": f.preuve("127.0.0.1", s["defi"].(string)), "version": "essai"})
	b := r.attend("bienvenue", nil)
	r.id, r.jeton = int64(b["id"].(float64)), x["jeton"].(string)
	return r, b
}

func TestEpicube(t *testing.T) {
	t.Parallel()
	f := nouveauFaussaire()
	m := ouvreMonde(t, func(c *Config) { c.Epicube = f.publique() })
	k := numero()
	nomA, nomB := fmt.Sprintf("Jean_%d", k), fmt.Sprintf("Jean%d", k)
	ua, ub := uuidEssai(), uuidEssai()
	a, ba := m.epicube(f, ua, nomA)
	if ba["pseudo"] != nomA {
		t.Fatalf("pseudo : %v", ba["pseudo"])
	}
	// Deux pseudos que seul un « _ » separe sont deux personnes chez Epicube
	b, _ := m.epicube(f, ub, nomB)
	if a.id == b.id {
		t.Fatal("deux comptes Epicube ne doivent pas se confondre")
	}
	a.doit(M{"t": "ami_ajoute", "pseudo": strings.ToUpper(nomB)})
	if x := b.attend("demande", nil); x == nil {
		t.Fatal("demande perdue")
	}
	// Le meme compte revient : meme personne, et l'ancienne connexion s'en va
	a2, _ := m.epicube(f, ua, nomA)
	if a2.id != a.id {
		t.Fatal("le compte doit etre retrouve")
	}
	a.attend("ailleurs", nil)
	// Retour apres une coupure, sans repasser par Epicube
	c := m.relie("/jeu")
	c.nom = "Retour"
	c.doit(M{"t": "reprend", "jeton": a2.jeton})
	c.attend("bienvenue", nil)
	// Il change de pseudo chez Epicube, et quelqu'un prend l'ancien
	neuf := fmt.Sprintf("Neuf-%d", k)
	uc := uuidEssai()
	d, bd := m.epicube(f, uc, nomA)
	if d.id == a.id || bd["pseudo"] != nomA {
		t.Fatal("le pseudo libere doit pouvoir servir a un autre")
	}
	a3, b3 := m.epicube(f, ua, neuf)
	if a3.id != a.id || b3["pseudo"] != neuf {
		t.Fatalf("le pseudo doit suivre celui d'Epicube : %v", b3["pseudo"])
	}
	b.doit(M{"t": "ami_ajoute", "pseudo": neuf})
	// Sans le service de comptes, rien ne se change et rien ne s'efface
	a3.refuse(M{"t": "change_mdp", "mdp": "", "neuf": "un-nouveau-secret"})
	a3.refuse(M{"t": "supprime_compte", "mdp": ""})
	// La session d'un compte Epicube dure un mois au plus
	var long bool
	baseEssai.QueryRow(context.Background(), "select bool_or(expire > now() + interval '721 hours') from sessions where compte = $1", b.id).Scan(&long)
	if long {
		t.Fatal("session trop longue")
	}
}

func TestEpicubeRefuse(t *testing.T) {
	t.Parallel()
	f, faux := nouveauFaussaire(), nouveauFaussaire()
	m := ouvreMonde(t, func(c *Config) { c.Epicube = f.publique() })
	u, nom, tard := uuidEssai(), fmt.Sprintf("Refus_%d", numero()), time.Now().Add(time.Hour)
	r := m.relie("/jeu")
	r.nom = "Refus"
	defi := r.attend("salut", nil)["defi"].(string)
	autre := m.relie("/jeu").attend("salut", nil)["defi"].(string)
	if autre == defi {
		t.Fatal("chaque connexion a son defi")
	}
	bon, ok := f.jeton(u, nom, tard, "EdDSA"), f.preuve("127.0.0.1", defi)
	p := strings.Split(bon, ".")
	corps, _ := json.Marshal(map[string]any{"sub": uuidEssai(), "name": nom, "exp": tard.Unix(), "key": enUrl(faux.session.Public().(ed25519.PublicKey))})
	for quoi, x := range map[string][2]string{
		"vide":                       {"", ""},
		"signe par un autre":         {faux.jeton(u, nom, tard, "EdDSA"), faux.preuve("127.0.0.1", defi)},
		"corps change":               {p[0] + "." + enUrl(corps) + "." + p[2], faux.preuve("127.0.0.1", defi)},
		"perime":                     {f.jeton(u, nom, time.Now().Add(-time.Second), "EdDSA"), ok},
		"autre algorithme":           {f.jeton(u, nom, tard, "none"), ok},
		"sans preuve":                {bon, ""},
		"preuve d'un autre":          {bon, faux.preuve("127.0.0.1", defi)},
		"preuve d'une autre liaison": {bon, f.preuve("127.0.0.1", autre)},
		"preuve pour un autre lieu":  {bon, f.preuve("ailleurs.example", defi)},
		"numero de compte faux":      {f.jeton("pas-un-numero", nom, tard, "EdDSA"), ok},
		"pseudo impossible":          {f.jeton(u, "<b>gras</b>", tard, "EdDSA"), ok},
	} {
		if s := r.refuse(M{"t": "epicube", "jeton": x[0], "preuve": x[1]}); s != string(erreurSession) {
			t.Fatalf("%s : %s", quoi, s)
		}
	}
	// Un compte Epicube n'a pas de mot de passe ici, meme vide
	for _, x := range []M{
		{"t": "connecte", "identifiant": "epicube:" + u, "mdp": ""},
		{"t": "secours", "identifiant": "epicube:" + u, "code": "", "neuf": "un-long-secret"},
	} {
		r.refuse(x)
	}
	// Et le bon jeton passe toujours, meme apres tous ces refus
	r.doit(M{"t": "epicube", "jeton": bon, "preuve": ok})
	r.attend("bienvenue", nil)

	// Sur un service sans Epicube, le jeton ne sert a rien et les comptes ordinaires restent
	n := ouvreMonde(t, nil)
	s := n.relie("/jeu")
	s.nom = "Sans"
	if x := s.attend("salut", nil); x["epicube"] != false {
		t.Fatalf("salut : %v", x["epicube"])
	}
	s.refuse(M{"t": "epicube", "jeton": bon, "preuve": ok})
	s.refuse(M{"t": "connecte", "identifiant": "epicube:" + u, "mdp": ""}) // un compte Epicube n'a pas de mot de passe, meme vide
	n.joueur()
}

func TestMandataires(t *testing.T) {
	l, err := plages(" 10.0.0.1, 172.16.0.0/12 ,")
	if err != nil || len(l) != 2 {
		t.Fatal(l, err)
	}
	if _, err := plages("n'importe quoi"); err == nil {
		t.Fatal("adresse illisible acceptee")
	}
	for _, x := range []struct {
		de, dit, veut string
		sur           []netip.Prefix
	}{
		{"10.0.0.1:4000", "203.0.113.9", "203.0.113.9", l},
		{"[::ffff:172.18.0.1]:4000", "203.0.113.9", "203.0.113.9", l},
		{"10.0.0.2:4000", "203.0.113.9", "10.0.0.2", l},
		{"198.51.100.4:4000", "203.0.113.9", "198.51.100.4", l},
		{"10.0.0.1:4000", "203.0.113.9", "10.0.0.1", nil},
		{"127.0.0.1:4000", "1.2.3.4, 203.0.113.9", "203.0.113.9", nil}, // seule la derniere est ecrite par le serveur web
		{"10.0.0.1:4000", "", "10.0.0.1", l},
	} {
		r := &http.Request{RemoteAddr: x.de, Header: http.Header{}}
		if x.dit != "" {
			r.Header.Set("X-Forwarded-For", x.dit)
		}
		if a := adresseIP(r, x.sur); a != x.veut {
			t.Fatalf("%s (%s) : %s au lieu de %s", x.de, x.dit, a, x.veut)
		}
	}
	if _, err := cleEpicube("trop-court"); err == nil {
		t.Fatal("cle illisible acceptee")
	}
}
