package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"math/rand/v2"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

const adresseEssai = "https://github.com/essai/jeu/releases/download/v"

// hasard rend toujours les memes octets pour la meme graine.
func hasard(graine uint64, n int) []byte {
	d := make([]byte, n)
	r := rand.New(rand.NewPCG(graine, 1))
	for i := 0; i+8 <= n; i += 8 {
		v := r.Uint64()
		for j := range 8 {
			d[i+j] = byte(v >> (8 * j))
		}
	}
	return d
}

func morceauxDe(t *testing.T, d []byte) (l []empreinte, tailles []int) {
	t.Helper()
	err := decoupe(bytes.NewReader(d), make([]byte, 4*tailleMax), func(m []byte) error {
		l = append(l, sha256.Sum256(m))
		tailles = append(tailles, len(m))
		return nil
	})
	if err != nil {
		t.Fatal(err)
	}
	return l, tailles
}

func ecris(t *testing.T, dossier string, fichiers map[string][]byte) {
	t.Helper()
	for c, d := range fichiers {
		p := filepath.Join(dossier, filepath.FromSlash(c))
		if err := os.MkdirAll(filepath.Dir(p), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(p, d, 0o644); err != nil {
			t.Fatal(err)
		}
	}
}

// Le decoupage ne doit plus jamais changer : ce resultat est celui de la premiere version.
func TestDecoupageFigeAJamais(t *testing.T) {
	_, tailles := morceauxDe(t, hasard(7, 64<<20))
	e := sha256.Sum256(fmt.Append(nil, tailles))
	if voulu := "8d60737d356374bbe2b767d87ce8fc21d92bdff6eab2fa54867119ca1378f2c7"; hex.EncodeToString(e[:]) != voulu {
		t.Fatalf("le decoupage a change : %x\n%v", e, tailles)
	}
}

func TestTaillesDesMorceaux(t *testing.T) {
	_, tailles := morceauxDe(t, hasard(3, 256<<20))
	somme := 0
	for i, n := range tailles {
		somme += n
		if n > tailleMax || n < tailleMin && i < len(tailles)-1 {
			t.Fatalf("morceau %d de %d octets", i, n)
		}
	}
	if somme != 256<<20 {
		t.Fatalf("%d octets en tout", somme)
	}
	moyenne := somme / len(tailles)
	t.Logf("%d morceaux, %d Kio en moyenne", len(tailles), moyenne>>10)
	if moyenne < 900<<10 || moyenne > 1300<<10 {
		t.Fatalf("moyenne de %d octets", moyenne)
	}
	// Un fichier de zeros ne declenche aucune coupe : il doit quand meme etre coupe a la taille maximale.
	if _, z := morceauxDe(t, make([]byte, 9<<20)); len(z) != 3 || z[0] != tailleMax {
		t.Fatalf("zeros : %v", z)
	}
}

// Quelques octets ajoutes au debut ne changent qu'une petite part des morceaux.
func TestInsertionAuDebut(t *testing.T) {
	d := hasard(11, 128<<20)
	avant, _ := morceauxDe(t, d)
	apres, _ := morceauxDe(t, append([]byte("sept !!"), d...))
	connus := map[empreinte]bool{}
	for _, e := range avant {
		connus[e] = true
	}
	nouveaux := 0
	for _, e := range apres {
		if !connus[e] {
			nouveaux++
		}
	}
	t.Logf("%d morceaux nouveaux sur %d", nouveaux, len(apres))
	if nouveaux == 0 || nouveaux > 4 {
		t.Fatalf("%d morceaux nouveaux sur %d", nouveaux, len(apres))
	}
}

func TestAllerRetourPuisMiseAJour(t *testing.T) {
	gros := hasard(1, 40<<20)
	copie := gros[:5<<20]
	jeu := map[string][]byte{
		"Jeu.exe":                 hasard(2, 300_000),
		"Jeu/Contenu/gros.ucas":   gros,
		"Jeu/Contenu/double.ucas": copie,
		"Jeu/Contenu/vide.txt":    {},
		"Jeu/été.txt":             []byte("bonjour"),
		"Central/donnees/base":    []byte("secret"),
	}
	racine := t.TempDir()
	v1, s1 := filepath.Join(racine, "v1"), filepath.Join(racine, "s1")
	ecris(t, v1, jeu)
	o := options{Dossier: v1, Version: "0.1.0", Executable: "Jeu.exe", Adresse: adresseEssai + "0.1.0", Nom: "jeu", Sortie: s1,
		Exclus: []string{`Central\Donnees`}, PaquetMax: 16 << 20}
	b1, err := fabrique(o)
	if err != nil {
		t.Fatal(err)
	}
	if len(b1.Paquets) != 3 {
		t.Fatalf("%d paquets", len(b1.Paquets))
	}
	texte1, _ := os.ReadFile(filepath.Join(s1, nomListe))
	if bytes.Contains(texte1, []byte("donnees")) {
		t.Fatal("un dossier exclu est dans la liste")
	}
	// Les doublons ne sont gardes qu'une fois.
	if n := sommeMorceaux(b1.Liste); n >= b1.Liste.Taille-3<<20 {
		t.Fatalf("%d octets de morceaux pour %d de fichiers", n, b1.Liste.Taille)
	}

	// Meme entree, meme sortie, octet pour octet.
	o.Sortie = filepath.Join(racine, "s1bis")
	if _, err := fabrique(o); err != nil {
		t.Fatal(err)
	}
	for _, n := range []string{nomListe, "jeu-windows-x86_64.zip", "jeu-0.1.0-01.morceaux", "jeu-0.1.0-03.morceaux"} {
		a, err1 := os.ReadFile(filepath.Join(s1, n))
		b, err2 := os.ReadFile(filepath.Join(o.Sortie, n))
		if err1 != nil || err2 != nil || !bytes.Equal(a, b) {
			t.Fatalf("%s differe : %v %v", n, err1, err2)
		}
	}
	// Des paquets deja la ne sont jamais recouverts.
	if _, err := fabrique(o); err == nil {
		t.Fatal("les paquets deja faits auraient ete recouverts")
	}

	delete(jeu, "Central/donnees/base")
	os.RemoveAll(filepath.Join(v1, "Central"))
	r1 := filepath.Join(racine, "r1")
	if _, err := verifie(filepath.Join(s1, nomListe), []string{s1}, r1); err != nil {
		t.Fatal(err)
	}
	memeJeu(t, r1, jeu)

	// Version suivante : quelques octets en plus au debut du gros fichier, un fichier en moins.
	jeu["Jeu/Contenu/gros.ucas"] = append([]byte("nouveau"), gros...)
	delete(jeu, "Jeu/Contenu/vide.txt")
	v2, s2 := filepath.Join(racine, "v2"), filepath.Join(racine, "s2")
	ecris(t, v2, jeu)
	b2, err := fabrique(options{Dossier: v2, Version: "0.2.0", Executable: "Jeu.exe", Adresse: adresseEssai + "0.2.0", Nom: "jeu", Sortie: s2,
		Avant: []string{filepath.Join(s1, nomListe)}, PaquetMax: 16 << 20})
	if err != nil {
		t.Fatal(err)
	}
	t.Logf("mise a jour : %s sur %s", poids(b2.NouveauxPoids), poids(b2.Liste.Taille))
	if b2.NouveauxPoids == 0 || b2.NouveauxPoids > 9<<20 || len(b2.Paquets) != 1 {
		t.Fatalf("mise a jour de %d octets dans %d paquets", b2.NouveauxPoids, len(b2.Paquets))
	}
	if u := b2.Liste.Paquets[0].URL; u != adresseEssai+"0.1.0/jeu-0.1.0-01.morceaux" {
		t.Fatalf("premier paquet : %s", u)
	}
	// Les anciens paquets restent necessaires.
	if _, err := verifie(filepath.Join(s2, nomListe), []string{s2}, ""); err == nil || !strings.Contains(err.Error(), "introuvables") {
		t.Fatalf("erreur attendue, recu : %v", err)
	}
	r2 := filepath.Join(racine, "r2")
	if _, err := verifie(filepath.Join(s2, nomListe), []string{s2, s1}, r2); err != nil {
		t.Fatal(err)
	}
	memeJeu(t, r2, jeu)

	// Un seul octet abime dans un paquet se voit.
	p := b2.Paquets[0]
	d, _ := os.ReadFile(p)
	d[len(d)/2] ^= 1
	os.WriteFile(p, d, 0o644)
	if _, err := verifie(filepath.Join(s2, nomListe), []string{s2, s1}, ""); err == nil || !strings.Contains(err.Error(), "abime") {
		t.Fatalf("erreur attendue, recu : %v", err)
	}
}

func memeJeu(t *testing.T, dossier string, voulu map[string][]byte) {
	t.Helper()
	l, err := inventaire(options{Dossier: dossier})
	if err != nil {
		t.Fatal(err)
	}
	if len(l) != len(voulu) {
		t.Fatalf("%d fichiers au lieu de %d", len(l), len(voulu))
	}
	for _, f := range l {
		d, err := os.ReadFile(filepath.Join(dossier, filepath.FromSlash(f.Chemin)))
		if err != nil || !bytes.Equal(d, voulu[f.Chemin]) {
			t.Fatalf("%s differe (%v)", f.Chemin, err)
		}
	}
}

func TestExclusionMalEcrite(t *testing.T) {
	d := t.TempDir()
	ecris(t, d, map[string][]byte{"a.exe": []byte("x")})
	if _, err := inventaire(options{Dossier: d, Exclus: []string{"donees"}}); err == nil {
		t.Fatal("une exclusion qui ne designe rien doit etre refusee")
	}
}

func TestCheminsRefuses(t *testing.T) {
	for _, c := range []string{"", "/a", "a/", "a//b", "../a", "a/../b", "./a", "C:/a", "C:a", `a\b`, "a/b:flux", "CON", "a/nul.txt",
		"Com1.dll", "a /b", "a./b", "a?", "a\x00b", ".epicube/x", ".Epicube/x", "a.neuf", "a.RESTE", strings.Repeat("a", 401)} {
		if verifieChemin(c) == nil {
			t.Errorf("%q aurait du etre refuse", c)
		}
	}
	for _, c := range []string{"a", "a/b.c", ".a/..b", "Jeu/été.txt", "console/com10", "a b/c"} {
		if err := verifieChemin(c); err != nil {
			t.Error(err)
		}
	}
}

func TestListesRefusees(t *testing.T) {
	bonne := func() *Liste {
		e := empreinte(sha256.Sum256([]byte("abc")))
		return &Liste{Format: format, Version: "1", Executable: "a.exe", Taille: 3,
			Paquets:  []Paquet{{adresseEssai + "1/p", 3}},
			Morceaux: []Morceau{{e, 0, 0, 3}},
			Fichiers: []Fichier{{"a.exe", 3, e.String(), []int{0}}}}
	}
	if err := bonne().valide(); err != nil {
		t.Fatal(err)
	}
	for nom, change := range map[string]func(*Liste){
		"format":     func(l *Liste) { l.Format = "autre" },
		"adresse":    func(l *Liste) { l.Paquets[0].URL = "https://github.com.exemple.org/p" },
		"position":   func(l *Liste) { l.Morceaux[0].Position = 1 },
		"paquet":     func(l *Liste) { l.Morceaux[0].Paquet = 1 },
		"indice":     func(l *Liste) { l.Fichiers[0].Morceaux[0] = 5 },
		"somme":      func(l *Liste) { l.Fichiers[0].Taille = 4 },
		"total":      func(l *Liste) { l.Taille = 4 },
		"executable": func(l *Liste) { l.Executable = "b.exe" },
		"doublon": func(l *Liste) {
			f := l.Fichiers[0]
			f.Chemin = "A.EXE"
			l.Fichiers, l.Taille = append(l.Fichiers, f), 6
		},
		"fichier et dossier": func(l *Liste) {
			f := l.Fichiers[0]
			f.Chemin = "a.exe/b"
			l.Fichiers, l.Taille = append(l.Fichiers, f), 6
		},
	} {
		l := bonne()
		change(l)
		if l.valide() == nil {
			t.Errorf("%s : la liste aurait du etre refusee", nom)
		}
	}
}

// Le jeu et son serveur ont les memes gros fichiers : le serveur se sert des paquets du jeu, au meme numero de version.
func TestDeuxPartiesDuMemeJeu(t *testing.T) {
	r := t.TempDir()
	gros := hasard(5, 20<<20)
	jeu, serveur := map[string][]byte{"Jeu.exe": hasard(6, 400_000), "gros.ucas": gros}, map[string][]byte{"Serveur.exe": hasard(8, 500_000), "gros.ucas": gros}
	ecris(t, filepath.Join(r, "jeu"), jeu)
	ecris(t, filepath.Join(r, "serveur"), serveur)
	coupe := func(nom, exe, version string, avant ...string) *bilan {
		t.Helper()
		b, err := fabrique(options{Dossier: filepath.Join(r, nom), Version: version, Executable: exe, Adresse: adresseEssai + version, Nom: nom, Sortie: filepath.Join(r, "s-"+nom+version), Avant: avant})
		if err != nil {
			t.Fatal(err)
		}
		return b
	}
	liste := func(nom string) string { return filepath.Join(r, "s-"+nom, nomListe) }
	coupe("jeu", "Jeu.exe", "1")
	if b := coupe("serveur", "Serveur.exe", "1", liste("jeu1")); b.NouveauxPoids != 500_000 {
		t.Fatalf("le serveur ajoute %s", poids(b.NouveauxPoids))
	}
	// La version suivante retrouve ses morceaux dans les deux listes
	ecris(t, filepath.Join(r, "jeu"), map[string][]byte{"neuf.txt": []byte("neuf")})
	coupe("jeu", "Jeu.exe", "2", liste("jeu1"))
	if b := coupe("serveur", "Serveur.exe", "2", liste("jeu2"), liste("serveur1")); b.NouveauxPoids != 0 || len(b.Liste.Paquets) != 2 {
		t.Fatalf("le serveur ajoute %s, %d paquets", poids(b.NouveauxPoids), len(b.Liste.Paquets))
	}
	vers := filepath.Join(r, "refait")
	if _, err := verifie(liste("serveur2"), []string{filepath.Join(r, "s-jeu1"), filepath.Join(r, "s-serveur1")}, vers); err != nil {
		t.Fatal(err)
	}
	memeJeu(t, vers, serveur)
	if _, err := fabrique(options{Dossier: filepath.Join(r, "jeu"), Version: "2", Executable: "Jeu.exe", Adresse: adresseEssai + "2", Nom: "jeu", Sortie: filepath.Join(r, "x"), Avant: []string{liste("jeu2")}}); err == nil {
		t.Fatal("un numero de version a servi deux fois")
	}
}
