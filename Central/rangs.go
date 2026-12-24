package main

import (
	"math"
	"time"
)

// Paliers, du plus bas au plus haut. De Fer a Diamant : quatre divisions (4 a 1) de 100 LP. Au-dessus : une seule echelle de points.
const (
	NonClasse = iota - 1
	Fer
	Bronze
	Argent
	Or
	Platine
	Emeraude
	Diamant
	Maitre
	GrandMaitre
	Challenger
)

const (
	mmrDepart    = 1200.0 // une personne neuve : Argent II
	mmrPlancher  = 600.0  // Fer IV
	mmrDivision  = 60.0
	nbPlacements = 5
	lpGM         = 200
	lpChallenger = 500
)

type Rang struct {
	Mmr        float64
	Parties    int
	Palier     int
	Division   int
	LP         int
	Placements int
	Bouclier   int
	Victoires  int
	Defaites   int
	Reserve    int
	Sommet     int
	Derniere   *time.Time
}

func rangNeuf() Rang {
	return Rang{Mmr: mmrDepart, Palier: NonClasse, Division: 4, Placements: nbPlacements, Sommet: NonClasse}
}

// marche : la place d'un rang sur l'echelle, en divisions depuis Fer IV.
func marche(palier, division int) int {
	if palier >= Maitre {
		return 28
	}
	return palier*4 + 4 - division
}

func deMarche(m int) (palier, division int) {
	m = max(0, min(m, 27))
	return m / 4, 4 - m%4
}

// mmrDuRang : la force que ce rang suppose.
func (r Rang) mmrDuRang() float64 {
	return mmrPlancher + mmrDivision*(float64(marche(r.Palier, r.Division))+float64(r.LP)/100)
}

// chances de gagner contre une equipe de cette force (Elo).
func chances(moi, eux float64) float64 { return 1 / (1 + math.Pow(10, (eux-moi)/400)) }

func (r Rang) pas() float64 {
	switch {
	case r.Parties < 10:
		return 64 // on cherche encore ou est cette personne
	case r.Parties < 30:
		return 36
	}
	return 24
}

// Joue applique une partie : la force cachee d'abord, puis les points montres. Rend les LP gagnes ou perdus.
func (r *Rang) Joue(moi, eux float64, gagne bool, now time.Time) int {
	s := 0.0
	if gagne {
		s = 1
		r.Victoires++
	} else {
		r.Defaites++
	}
	r.Mmr = math.Max(100, r.Mmr+r.pas()*(s-chances(moi, eux)))
	r.Parties++
	r.Derniere = &now
	if r.Placements > 0 {
		r.Placements--
		if r.Placements > 0 {
			return 0
		}
		// Le premier rang se donne un peu sous la force estimee, et jamais plus haut que Diamant III
		m := int(math.Round((r.Mmr-mmrPlancher)/mmrDivision)) - 2
		r.Palier, r.Division = deMarche(min(m, marche(Diamant, 3)))
		r.LP, r.Bouclier = 0, 3
		r.reserve()
		r.Sommet = max(r.Sommet, r.Palier)
		return 0
	}
	// 20 points quand le rang dit vrai ; plus ou moins selon que la force cachee est au-dessus ou au-dessous
	ecart := (r.Mmr - r.mmrDuRang()) / 12
	avant := *r
	if gagne {
		g := int(math.Round(math.Max(12, math.Min(34, 20+ecart))))
		r.LP += g
		for r.Palier < Maitre && r.LP >= 100 {
			r.monte()
		}
	} else {
		p := int(math.Round(math.Max(12, math.Min(34, 20-ecart))))
		r.perd(p, true)
	}
	r.reserve()
	r.Sommet = max(r.Sommet, r.Palier)
	return r.total() - avant.total()
}

// total : les points depuis Fer IV, pour dire « +22 LP » meme en changeant de division.
func (r Rang) total() int { return marche(r.Palier, r.Division)*100 + r.LP }

func (r *Rang) monte() {
	r.LP -= 100
	if r.Division > 1 {
		r.Division--
		return
	}
	r.Palier++
	if r.Palier >= Maitre {
		r.Division, r.Bouclier = 1, 3
	} else {
		r.Division, r.Bouclier = 4, 10
	}
}

// perd retire des points. On s'arrete toujours a 0 LP avant de descendre ; le bouclier empeche de quitter un palier tout neuf.
func (r *Rang) perd(p int, partie bool) {
	protege := r.Bouclier > 0
	if partie && r.Bouclier > 0 {
		r.Bouclier--
	}
	if r.LP > 0 {
		r.LP = max(0, r.LP-p)
		return
	}
	haut := r.Palier >= Maitre
	if !haut && r.Division < 4 {
		r.Division++
		r.LP = 75
		return
	}
	if protege || r.Palier == Fer {
		return
	}
	// Changer de palier vers le bas : d'autant plus bas que la force cachee est loin
	r.Palier = min(r.Palier, Maitre) - 1
	r.Division, r.Bouclier = 1, 0
	switch d := r.mmrDuRang() + mmrDivision - r.Mmr; {
	case d < mmrDivision:
		r.LP = 75
	case d < 2*mmrDivision:
		r.LP = 50
	default:
		r.LP = 25
	}
}

// reserve : jours que l'on peut passer sans jouer, a partir de Diamant.
func (r *Rang) reserve() {
	switch {
	case r.Palier == Diamant:
		r.Reserve = min(28, max(r.Reserve, 0)+7)
	case r.Palier >= Maitre:
		r.Reserve = min(14, max(r.Reserve, 0)+1)
	default:
		r.Reserve = 0
	}
}

// Jour : un jour sans jouer. Vrai si quelque chose a change.
func (r *Rang) Jour() bool {
	if r.Palier < Diamant {
		return false
	}
	if r.Reserve > 0 {
		r.Reserve--
		return true
	}
	p := 50
	if r.Palier >= Maitre {
		p = 75
	}
	r.Bouclier = 0
	r.perd(p, false)
	return true
}

// Esquive : quitter la selection d'une partie classee coute des points, pas de la force cachee.
func (r *Rang) Esquive(lp int) int {
	if r.Palier == NonClasse {
		return 0
	}
	av := r.LP
	r.LP = max(0, r.LP-lp)
	return r.LP - av
}

// NouvelleSaison : cinq parties de placement, a partir de quatre divisions plus bas.
func (r Rang) NouvelleSaison() Rang {
	n := rangNeuf()
	n.Mmr = math.Max(mmrPlancher, r.Mmr-4*mmrDivision*0.5)
	return n
}

// deuxPeuvent : l'ecart de rang permis pour chercher ensemble une partie classee.
func deuxPeuvent(a, b Rang) bool {
	if a.Palier == NonClasse && b.Palier == NonClasse {
		return true
	}
	if a.Palier == NonClasse {
		a, b = b, a
	}
	if a.Palier >= Maitre || b.Palier >= Maitre {
		return false
	}
	if b.Palier == NonClasse {
		return a.Palier <= Platine
	}
	if a.Palier == Diamant || b.Palier == Diamant {
		d := marche(a.Palier, a.Division) - marche(b.Palier, b.Division)
		return d <= 4 && d >= -4
	}
	if max(a.Palier, b.Palier) <= Argent {
		return true
	}
	return a.Palier-b.Palier <= 1 && b.Palier-a.Palier <= 1
}
