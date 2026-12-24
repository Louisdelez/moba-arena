//go:build installeur && windows

package main

import (
	"bytes"
	"context"
	"errors"
	"math/rand/v2"
	"net/http"
	"net/http/httptest"
	"os"
	"path"
	"path/filepath"
	"strings"
	"sync/atomic"
	"testing"
	"time"
)

// fauxGitHub sert les paquets et la derniere liste. Il coupe une reponse sur trois au milieu, en refuse d'autres, et renvoie
// vers une autre adresse comme le vrai.
type fauxGitHub struct {
	dossiers []string
	liste    string
	octets   atomic.Int64
	pannes   atomic.Bool
	abime    atomic.Bool
	arret    func() // appele apres « apres » octets
	apres    int64
}

func (g *fauxGitHub) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	if strings.HasPrefix(r.URL.Path, "/Louisdelez/") || strings.HasPrefix(r.URL.Path, "/essai/") {
		http.Redirect(w, r, "/stock/"+path.Base(r.URL.Path), http.StatusFound)
		return
	}
	n := path.Base(r.URL.Path)
	if n == "moba-arena-serveur.json" {
		http.ServeFile(w, r, g.liste)
		return
	}
	if g.pannes.Load() && rand.IntN(4) == 0 {
		http.Error(w, "panne", http.StatusBadGateway)
		return
	}
	for _, d := range g.dossiers {
		if f, err := os.Open(filepath.Join(d, n)); err == nil {
			defer f.Close()
			s := &robinet{ResponseWriter: w, g: g, reste: 1 << 62}
			if g.pannes.Load() && rand.IntN(3) == 0 {
				s.reste = rand.Int64N(3 << 20)
			}
			http.ServeContent(s, r, "", time.Time{}, f)
			return
		}
	}
	http.NotFound(w, r)
}

type robinet struct {
	http.ResponseWriter
	g     *fauxGitHub
	reste int64
}

func (r *robinet) Write(o []byte) (int, error) {
	if r.reste -= int64(len(o)); r.reste < 0 {
		panic(http.ErrAbortHandler) // la ligne coupe
	}
	if r.g.abime.Load() {
		o = bytes.Clone(o)
		o[0] ^= 1
	}
	if t := r.g.octets.Add(int64(len(o))); r.g.arret != nil && t > r.g.apres {
		r.g.arret()
	}
	return r.ResponseWriter.Write(o)
}

// versEssai mene toutes les adresses de GitHub au faux.
type versEssai struct{ hote string }

func (v versEssai) RoundTrip(q *http.Request) (*http.Response, error) {
	q = q.Clone(q.Context())
	q.URL.Scheme, q.URL.Host = "http", v.hote
	return http.DefaultTransport.RoundTrip(q)
}

func TestServeurDedie(t *testing.T) {
	racine := t.TempDir()
	gros := hasard(1, 60<<20)
	jeu := map[string][]byte{
		"MobaArena.exe":                hasard(2, 300_000),
		"MobaArena/Content/gros.ucas":  gros,
		"MobaArena/Content/copie.ucas": gros[:7<<20],
		"MobaArena/Content/vide.txt":   {},
		"MobaArena/Content/vieux.txt":  []byte("vieux"),
		"serveur.json":                 []byte(`{"nom": "Mon serveur"}`),
		"Mods/GUIDE.html":              []byte("<h1>Guide</h1>"),
	}
	publie := func(version string, avant []string, jeu map[string][]byte) (sortie string) {
		d := filepath.Join(racine, "jeu"+version)
		sortie = filepath.Join(racine, "sortie"+version)
		ecris(t, d, jeu)
		if _, err := fabrique(options{Dossier: d, Version: version, Executable: "MobaArena.exe", Adresse: adresseEssai + version, Nom: "moba-arena-serveur", Sortie: sortie, Avant: avant, PaquetMax: 25 << 20}); err != nil {
			t.Fatal(err)
		}
		return
	}
	s1 := publie("0.1.0", nil, jeu)
	g := &fauxGitHub{dossiers: []string{s1}, liste: filepath.Join(s1, nomListe)}
	h := httptest.NewServer(g)
	defer h.Close()
	h.Config.ErrorLog = nil
	chez := filepath.Join(racine, "Téléchargements", nomDossier)
	va := func(ctx context.Context) (bool, error) {
		return (&pose{dossier: chez, attente: time.Millisecond, reseau: &http.Client{Transport: versEssai{h.Listener.Addr().String()}}}).installe(ctx)
	}
	comme := func(voulu map[string][]byte) {
		t.Helper()
		for c, o := range voulu {
			if d, err := os.ReadFile(filepath.Join(chez, filepath.FromSlash(c))); err != nil || !bytes.Equal(d, o) {
				t.Fatalf("%s differe (%v)", c, err)
			}
		}
		filepath.WalkDir(chez, func(p string, _ os.DirEntry, _ error) error {
			if strings.HasSuffix(p, ".neuf") || strings.HasSuffix(p, ".tmp") {
				t.Errorf("%s est reste", p)
			}
			return nil
		})
	}

	// La fenetre est fermee a mi-chemin : rien n'est pose, rien n'est perdu
	ctx, arret := context.WithCancel(context.Background())
	g.pannes.Store(true)
	g.apres, g.arret = 30<<20, arret
	if _, err := va(ctx); err == nil {
		t.Fatal("l'installation interrompue s'est dite finie")
	}
	if _, err := os.Stat(filepath.Join(chez, "MobaArena.exe")); err == nil {
		t.Fatal("un fichier est pose avant la fin")
	}
	g.arret = nil
	g.octets.Store(0)
	if change, err := va(context.Background()); err != nil || !change {
		t.Fatal(change, err)
	}
	comme(jeu)
	if o := g.octets.Load(); o > 60<<20 {
		t.Fatalf("la reprise a tout redemande : %s", poids(o))
	}

	// Rien de neuf : rien a telecharger, rien a faire
	g.octets.Store(0)
	if change, err := va(context.Background()); err != nil || change || g.octets.Load() != 0 {
		t.Fatal(change, err, g.octets.Load())
	}

	// Mise a jour : seulement la difference, sans toucher aux reglages, aux mods ni aux mondes de la personne
	aSoi := map[string][]byte{"serveur.json": []byte(`{"nom": "Chez moi"}`), "Mods/mien/mod.json": []byte("{}"), "MobaArena/Saved/Mondes/a/monde.bin": []byte("monde")}
	ecris(t, chez, aSoi)
	jeu2 := map[string][]byte{}
	for c, o := range jeu {
		jeu2[c] = o
	}
	jeu2["MobaArena/Content/gros.ucas"] = append([]byte("nouveau"), gros...)
	jeu2["serveur.json"] = []byte(`{"nom": "Mon serveur", "neuf": 1}`)
	delete(jeu2, "MobaArena/Content/vieux.txt")
	s2 := publie("0.2.0", []string{filepath.Join(s1, nomListe)}, jeu2)
	g.dossiers, g.liste = []string{s1, s2}, filepath.Join(s2, nomListe)

	// Le serveur tourne : rien ne bouge, et rien ne sera a retelecharger
	pris, err := os.Open(filepath.Join(chez, "MobaArena", "Content", "gros.ucas"))
	if err != nil {
		t.Fatal(err)
	}
	if _, err := va(context.Background()); err == nil || err.Error() != dit(tTourne) {
		t.Fatal(err)
	}
	pris.Close()
	if o := g.octets.Load(); o == 0 || o > 12<<20 {
		t.Fatalf("mise a jour de %s", poids(o))
	}
	g.octets.Store(0)
	if change, err := va(context.Background()); err != nil || !change || g.octets.Load() != 0 {
		t.Fatal(change, err, g.octets.Load())
	}
	for c, o := range aSoi {
		jeu2[c] = o
	}
	comme(jeu2)
	if _, err := os.Stat(filepath.Join(chez, "MobaArena", "Content", "vieux.txt")); err == nil {
		t.Fatal("l'ancien fichier est reste")
	}

	// Un fichier abime est refait, sans tout reprendre
	c := filepath.Join(chez, "MobaArena", "Content", "copie.ucas")
	o, _ := os.ReadFile(c)
	o[3<<20] ^= 1
	os.WriteFile(c, o, 0o644)
	g.octets.Store(0)
	if change, err := va(context.Background()); err != nil || !change || g.octets.Load() != 0 { // le bon morceau est dans gros.ucas
		t.Fatal(change, err, g.octets.Load())
	}
	comme(jeu2)

	// Un contenu en ligne different de la liste est refuse, sans rien poser
	os.Remove(filepath.Join(chez, "MobaArena.exe"))
	g.pannes.Store(false)
	g.abime.Store(true)
	if _, err := va(context.Background()); !errors.Is(err, errReponse) {
		t.Fatal(err)
	}
	if _, err := os.Stat(filepath.Join(chez, "MobaArena.exe")); err == nil {
		t.Fatal("un fichier abime a ete pose")
	}
}

func TestListeIntrouvable(t *testing.T) {
	h := httptest.NewServer(http.NotFoundHandler())
	defer h.Close()
	p := &pose{dossier: filepath.Join(t.TempDir(), "x"), attente: time.Millisecond, reseau: &http.Client{Transport: versEssai{h.Listener.Addr().String()}}}
	if _, err := p.installe(context.Background()); err == nil || !strings.Contains(err.Error(), "404") {
		t.Fatal(err)
	}
	if _, err := os.Stat(p.dossier); err == nil {
		t.Fatal("un dossier vide est reste")
	}
}
