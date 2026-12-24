package main

import (
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"strings"
)

const (
	format   = "epicube-morceaux/1"
	nomListe = "morceaux.json"
	// Le lanceur ne telecharge que depuis GitHub.
	origine = "https://github.com/"
)

type empreinte [32]byte

func (e empreinte) String() string { return hex.EncodeToString(e[:]) }

func lisEmpreinte(s string) (e empreinte, err error) {
	if len(s) != 64 {
		return e, fmt.Errorf("empreinte illisible : %q", s)
	}
	if _, err := hex.Decode(e[:], []byte(s)); err != nil {
		return e, fmt.Errorf("empreinte illisible : %q", s)
	}
	return e, nil
}

// Liste est le contenu de morceaux.json, lu par Epicube Hub (client/src/chunks.rs).
type Liste struct {
	Format     string    `json:"format"`
	Version    string    `json:"version"`
	Executable string    `json:"executable"`
	Taille     int64     `json:"taille"`
	Paquets    []Paquet  `json:"paquets"`
	Morceaux   []Morceau `json:"morceaux"`
	Fichiers   []Fichier `json:"fichiers"`
}

type Paquet struct {
	URL    string `json:"url"`
	Taille int64  `json:"taille"`
}

// Morceau s'ecrit ["<sha256>", paquet, position, taille] : il y en a des milliers.
type Morceau struct {
	Empreinte empreinte
	Paquet    int
	Position  int64
	Taille    int64
}

type Fichier struct {
	Chemin   string `json:"chemin"`
	Taille   int64  `json:"taille"`
	Sha256   string `json:"sha256"`
	Morceaux []int  `json:"morceaux"`
}

func (m Morceau) MarshalJSON() ([]byte, error) {
	return fmt.Appendf(nil, `["%s",%d,%d,%d]`, m.Empreinte, m.Paquet, m.Position, m.Taille), nil
}

func (m *Morceau) UnmarshalJSON(b []byte) error {
	var l []json.RawMessage
	if err := json.Unmarshal(b, &l); err != nil {
		return err
	}
	if len(l) != 4 {
		return errors.New("un morceau s'ecrit [empreinte, paquet, position, taille]")
	}
	var e string
	for i, v := range []any{&e, &m.Paquet, &m.Position, &m.Taille} {
		if err := json.Unmarshal(l[i], v); err != nil {
			return err
		}
	}
	var err error
	m.Empreinte, err = lisEmpreinte(e)
	return err
}

func lisListe(chemin string) (*Liste, error) {
	b, err := os.ReadFile(chemin)
	if err != nil {
		return nil, err
	}
	l := new(Liste)
	if err := json.Unmarshal(b, l); err != nil {
		return nil, fmt.Errorf("%s : %w", chemin, err)
	}
	if err := l.valide(); err != nil {
		return nil, fmt.Errorf("%s : %w", chemin, err)
	}
	return l, nil
}

// valide fait les memes verifications que le lanceur : une liste qu'il refuserait ne doit pas sortir d'ici.
func (l *Liste) valide() error {
	if l.Format != format {
		return fmt.Errorf("format inconnu : %q", l.Format)
	}
	for _, p := range l.Paquets {
		if !strings.HasPrefix(p.URL, origine) || p.Taille <= 0 {
			return fmt.Errorf("paquet refuse : %q", p.URL)
		}
	}
	for i, m := range l.Morceaux {
		if m.Paquet < 0 || m.Paquet >= len(l.Paquets) || m.Taille <= 0 || m.Taille > tailleMax ||
			m.Position < 0 || m.Position > l.Paquets[m.Paquet].Taille-m.Taille {
			return fmt.Errorf("le morceau %d sort de son paquet", i)
		}
	}
	vus := map[string]bool{}
	var total int64
	trouve := false
	for _, f := range l.Fichiers {
		if err := verifieChemin(f.Chemin); err != nil {
			return err
		}
		if c := strings.ToLower(f.Chemin); vus[c] {
			return fmt.Errorf("chemin present deux fois : %q", f.Chemin)
		} else {
			vus[c] = true
		}
		if _, err := lisEmpreinte(f.Sha256); err != nil {
			return err
		}
		var t int64
		for _, i := range f.Morceaux {
			if i < 0 || i >= len(l.Morceaux) {
				return fmt.Errorf("%s : le morceau %d n'existe pas", f.Chemin, i)
			}
			t += l.Morceaux[i].Taille
		}
		if t != f.Taille {
			return fmt.Errorf("%s : %d octets de morceaux pour %d annonces", f.Chemin, t, f.Taille)
		}
		total += t
		trouve = trouve || f.Chemin == l.Executable
	}
	// Un meme nom ne peut pas etre a la fois un fichier et un dossier.
	for _, f := range l.Fichiers {
		c := strings.ToLower(f.Chemin)
		for i := range c {
			if c[i] == '/' && vus[c[:i]] {
				return fmt.Errorf("%q est a la fois un fichier et un dossier", f.Chemin[:i])
			}
		}
	}
	if total != l.Taille {
		return fmt.Errorf("%d octets de fichiers pour %d annonces", total, l.Taille)
	}
	if !trouve {
		return fmt.Errorf("l'executable %q n'est pas dans le jeu", l.Executable)
	}
	return nil
}

// Noms que Windows reserve, avec ou sans extension.
var reserves = func() map[string]bool {
	r := map[string]bool{"con": true, "prn": true, "aux": true, "nul": true, "conin$": true, "conout$": true}
	for _, c := range []string{"0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "\u00b9", "\u00b2", "\u00b3"} {
		r["com"+c], r["lpt"+c] = true, true
	}
	return r
}()

// verifieChemin n'accepte que des chemins relatifs, ecrits avec des /, sans rien de special sous Windows.
func verifieChemin(c string) error {
	refus := func(pourquoi string) error { return fmt.Errorf("chemin refuse (%s) : %q", pourquoi, c) }
	if c == "" || len(c) > 400 {
		return refus("vide ou trop long")
	}
	parts := strings.Split(c, "/")
	for i, p := range parts {
		if p == "" || strings.HasSuffix(p, ".") || strings.HasSuffix(p, " ") {
			return refus("dossier vide, point ou espace final")
		}
		if strings.ContainsFunc(p, func(r rune) bool { return r < 32 || r == 127 || strings.ContainsRune(`\:*?"<>|`, r) }) {
			return refus("caractere interdit")
		}
		base, _, _ := strings.Cut(p, ".")
		if reserves[strings.ToLower(strings.TrimRight(base, " "))] {
			return refus("nom reserve par Windows")
		}
		bas := strings.ToLower(p)
		if i == 0 && bas == ".epicube" || strings.HasSuffix(bas, ".neuf") || strings.HasSuffix(bas, ".reste") {
			return refus("nom reserve par le lanceur")
		}
	}
	return nil
}
