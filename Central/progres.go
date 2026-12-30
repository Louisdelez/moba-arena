package main

import (
	"math"
	"time"
)

// ------------------------------------------------------------------ Niveau du compte, sans fin
// Points d'experience pour passer du niveau n au suivant : la courbe monte jusqu'a 50, puis se repete par tranches de 25 niveaux.
var reperesXP = [][2]int{{1, 144}, {5, 336}, {10, 816}, {15, 1344}, {20, 1968}, {25, 2496}, {30, 2688}, {40, 3072}, {49, 3456}}

func xpNiveau(n int) int {
	n = max(1, n)
	if n >= 50 {
		return 2592 + (n-50)%25*44
	}
	for i := 1; i < len(reperesXP); i++ {
		a, b := reperesXP[i-1], reperesXP[i]
		if n <= b[0] {
			return a[1] + (b[1]-a[1])*(n-a[0])/(b[0]-a[0])
		}
	}
	return 3456
}

// essenceNiveau : ce que rapporte un niveau de plus.
func essenceNiveau(n int) int { return min(300, 50+5*n) }

// ------------------------------------------------------------------ Une partie jouee par une personne
type Stats struct {
	K, D, A, CS, Or, Degats, Soins, Niveau, Place int
	Objets                                        []int
}

type Contexte struct {
	Regle    string // melee, royale, arene, nuee, terres
	Duree    int    // secondes, mesurees par le service
	Gagne    bool
	Joueurs  int // places de la partie
	TuesEq   int // eliminations de son equipe
	DegatsEq int
	Taille   int  // personnes par equipe
	Reelle   bool // au moins une autre personne ; seul contre l'ordinateur rapporte moins
	Groupe   int  // amis venus ensemble
}

// Gains rend l'experience, l'essence et les points de maitrise.
func Gains(s Stats, c Contexte, premiere bool) (xp, essence, maitrise int, note string) {
	if c.Duree < 180 && c.Regle != "arene" { // trop court pour compter
		return 0, 0, 0, ""
	}
	t := float64(min(c.Duree, 3600))
	x := t*0.09 + 7.56
	if c.Gagne {
		x = t*0.11 + 9.24
	}
	if c.Regle == "royale" || c.Regle == "arene" {
		x += 40 * part(s.Place, c)
	}
	e := t/30 + 15
	if c.Gagne {
		e += 30
	}
	v := valeur(s, c)
	note = lettre(v)
	m := (120 + 780*v) * math.Min(1, t/1200)
	if c.Gagne {
		m *= 1.25
	}
	switch {
	case c.Groupe >= 5:
		m *= 1.10
	case c.Groupe >= 2:
		m *= 1 + 0.02*float64(c.Groupe-1)
	}
	if !c.Reelle {
		x, e, m = x*0.75, e*0.5, m*0.5
		note = ""
	}
	if premiere {
		x, e = x+400, e+50
	}
	return int(x), int(e), int(m), note
}

// part : de 1 pour la premiere place a 0 pour la derniere.
func part(place int, c Contexte) float64 {
	n := c.Joueurs
	if c.Regle == "arene" {
		n = c.Joueurs / 2
	}
	if place <= 0 || n < 2 {
		return 0
	}
	return math.Max(0, float64(n-place)/float64(n-1))
}

// valeur : ce que cette personne a fait de sa partie, de 0 a 1, comme un professeur qui regarde plusieurs choses.
func valeur(s Stats, c Contexte) float64 {
	min_ := math.Max(3, float64(c.Duree)/60)
	borne := func(x float64) float64 { return math.Max(0, math.Min(1, x)) }
	ratio := borne((float64(s.K) + 0.7*float64(s.A)) / math.Max(1, float64(s.D)) / 5)
	switch c.Regle {
	case "royale", "arene":
		return borne(0.60*part(s.Place, c) + 0.25*ratio + 0.15*borne(float64(s.K)/6))
	case "nuee", "terres":
		g := 0.35
		if c.Gagne {
			g = 0.75
		}
		return borne(g + 0.25*borne(float64(s.Degats)/(min_*9000)))
	}
	presence := 0.5
	if c.TuesEq > 0 {
		presence = borne(float64(s.K+s.A) / float64(c.TuesEq) / 0.75)
	}
	degats := 0.5
	if c.DegatsEq > 0 && c.Taille > 0 {
		degats = borne(float64(s.Degats+s.Soins) / float64(c.DegatsEq) * float64(c.Taille) / 1.5)
	}
	fermes := borne(float64(s.CS) / min_ / 8)
	v := 0.34*ratio + 0.26*presence + 0.22*degats + 0.18*fermes
	if c.Gagne {
		v += 0.08
	}
	return borne(v)
}

var lettres = []struct {
	v float64
	s string
}{{0.86, "S+"}, {0.79, "S"}, {0.73, "S-"}, {0.67, "A+"}, {0.61, "A"}, {0.55, "A-"}, {0.50, "B+"}, {0.45, "B"}, {0.40, "B-"}, {0.35, "C+"}, {0.30, "C"}, {0.25, "C-"}, {0.20, "D+"}, {0.14, "D"}, {0, "D-"}}

func lettre(v float64) string {
	for _, l := range lettres {
		if v >= l.v {
			return l.s
		}
	}
	return "D-"
}

// ordreNote : plus c'est grand, mieux c'est ; 0 sans note.
func ordreNote(s string) int {
	for i, l := range lettres {
		if l.s == s {
			return len(lettres) - i
		}
	}
	return 0
}

// ------------------------------------------------------------------ Maitrise d'un champion, sans fin
type Maitrise struct {
	Points          int64
	Niveau, Marques int
	Etape, Saison   int
	Meilleure       string
	Jouees, Gagnees int
}

// seuilMaitrise : points en tout pour atteindre un niveau.
func seuilMaitrise(n int) int64 {
	t := []int64{0, 0, 1800, 6000, 12600, 21600, 31600}
	if n < len(t) {
		return t[max(0, n)]
	}
	return 31600 + 11000*int64(n-6)
}

// marquesPour : marques a depenser pour atteindre un niveau.
func marquesPour(n int) int {
	switch {
	case n < 5:
		return 0
	case n < 10:
		return 1
	}
	return 2
}

// Ajoute compte une partie. Les marques se gagnent par de belles parties : quatre etapes par saison, puis une marque toutes les deux notes S- ou plus.
func (m *Maitrise) Ajoute(points int, note string, gagne bool, saison int) (montees int) {
	if m.Saison != saison {
		m.Saison, m.Etape = saison, 0
	}
	m.Niveau = max(1, m.Niveau)
	m.Points += int64(points)
	m.Jouees++
	if gagne {
		m.Gagnees++
	}
	if ordreNote(note) > ordreNote(m.Meilleure) {
		m.Meilleure = note
	}
	bon, tresBon := ordreNote(note) >= ordreNote("A-"), ordreNote(note) >= ordreNote("S-")
	switch {
	case m.Etape < 2 && bon:
		m.Etape++
		m.Marques++
	case m.Etape < 4 && m.Etape >= 2 && tresBon:
		m.Etape++
		m.Marques += 2
	case m.Etape >= 4 && tresBon:
		m.Etape++
		if m.Etape%2 == 0 {
			m.Marques++
		}
	}
	for m.Points >= seuilMaitrise(m.Niveau+1) && m.Marques >= marquesPour(m.Niveau+1) {
		m.Marques -= marquesPour(m.Niveau + 1)
		m.Niveau++
		montees++
	}
	return montees
}

// ------------------------------------------------------------------ Honneur, de 1 a 5
type Honneur struct {
	Niveau, Points, Dettes, Votes int
	Honore                        bool
}

const (
	honneur4 = 100 // points pour passer de 3 a 4
	honneur5 = 220 // puis de 4 a 5
	votesMax = 4
)

// Finit : une partie terminee sans quitter. Donne les voix a distribuer.
func (h *Honneur) Finit() {
	if h.Dettes > 0 {
		h.Dettes--
		if h.Dettes == 0 && h.Niveau < 3 {
			h.Niveau, h.Points = 3, 0
		}
	} else {
		h.gagne(2)
	}
	v := 1
	if h.Honore {
		v++
	}
	if h.Niveau >= 5 {
		v++
	}
	h.Votes = min(votesMax, h.Votes+v)
	h.Honore = false
}

// Recoit une voix ; celle d'un ami de groupe compte un peu plus.
func (h *Honneur) Recoit(groupe bool) {
	h.Honore = true
	if h.Dettes == 0 {
		if groupe {
			h.gagne(12)
		} else {
			h.gagne(10)
		}
	}
}

func (h *Honneur) gagne(p int) {
	h.Points += p
	if h.Niveau == 3 && h.Points >= honneur4 {
		h.Niveau, h.Points = 4, h.Points-honneur4
	}
	if h.Niveau == 4 && h.Points >= honneur5 {
		h.Niveau, h.Points = 5, 0
	}
}

// Penalite : un abandon. D'abord on retombe sous 3, puis il faut jouer des parties propres pour remonter.
func (h *Honneur) Penalite(palier int) {
	h.Points = 0
	switch {
	case palier <= 1:
		h.Niveau = max(3, h.Niveau-1) // une premiere fois : on perd un cran, sans passer sous 3
		if palier <= 0 {
			return
		}
		h.Niveau, h.Dettes = 2, 3
	default:
		h.Niveau, h.Dettes = 1, min(10, 3+2*palier)
	}
}

// ------------------------------------------------------------------ Quitter une partie, esquiver, ne pas repondre
type Sanction struct {
	Minutes, Parties int           // file lente
	Blocage          time.Duration // pas de recherche du tout
}

// sanctionAbandon : le palier monte a chaque abandon.
func sanctionAbandon(palier int) Sanction {
	s := []Sanction{{1, 1, 0}, {5, 5, 0}, {10, 5, 0}, {15, 5, 0}, {15, 5, 24 * time.Hour}, {15, 5, 72 * time.Hour}, {15, 5, 7 * 24 * time.Hour}, {15, 5, 14 * 24 * time.Hour}}
	return s[max(0, min(palier, len(s)-1))]
}

// sanctionEsquive : quitter la selection des champions. LP seulement en classe.
func sanctionEsquive(palier int, haut bool) (attente time.Duration, lp int) {
	switch {
	case palier <= 1:
		attente, lp = 6*time.Minute, 5
		if haut {
			lp = 20
		}
	case palier == 2:
		attente, lp = 30*time.Minute, 15
	default:
		attente, lp = 12*time.Hour, 15
	}
	if haut {
		lp = max(lp, 20)
	}
	return
}

// redescend : un palier de moins chaque fois que ce temps passe.
func redescend(palier int, quand *time.Time, now time.Time, par time.Duration) int {
	if quand == nil || palier <= 0 {
		return max(0, palier)
	}
	return max(0, palier-int(now.Sub(*quand)/par))
}

// ------------------------------------------------------------------ Magasin : memes prix que dans le jeu
const (
	nbHeros    = 90
	nbIcones   = 2*nbHeros + 5
	nbChromas  = 7
	prixTenue  = 290
	prixIcone  = 120
	essenceDeb = 500000 // comme dans sql/003_essence.sql
)
