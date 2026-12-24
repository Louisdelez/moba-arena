package main

import (
	"math/rand"
	"testing"
	"time"
)

func TestMarches(t *testing.T) {
	for m := 0; m < 28; m++ {
		p, d := deMarche(m)
		if marche(p, d) != m || d < 1 || d > 4 || p < Fer || p > Diamant {
			t.Fatalf("marche %d : palier %d division %d", m, p, d)
		}
	}
}

func TestMonteeEtDescente(t *testing.T) {
	now := time.Now()
	r := Rang{Mmr: mmrPlancher + 60*3.9, Parties: 50, Palier: Fer, Division: 1, LP: 90}
	r.Joue(r.Mmr, r.Mmr, true, now)
	if r.Palier != Bronze || r.Division != 4 || r.LP <= 0 || r.LP >= 40 || r.Bouclier != 10 {
		t.Fatalf("montee : %+v", r)
	}
	// Bouclier : dix defaites sans quitter le palier, la suivante fait descendre
	for i := 0; i < 10; i++ {
		r.Joue(r.Mmr, r.Mmr, false, now)
		if r.Palier != Bronze {
			t.Fatalf("tombe au bout de %d defaites", i+1)
		}
	}
	r.Joue(r.Mmr, r.Mmr, false, now)
	if r.Palier != Fer || r.Division != 1 || r.LP == 0 {
		t.Fatalf("descente : %+v", r)
	}
	// Dans un palier : on s'arrete a 0, puis on descend d'une division avec 75
	r = Rang{Mmr: 1000, Parties: 50, Palier: Argent, Division: 2, LP: 5}
	r.Joue(1000, 1000, false, now)
	if r.Division != 2 || r.LP != 0 {
		t.Fatalf("arret a zero : %+v", r)
	}
	r.Joue(1000, 1000, false, now)
	if r.Division != 3 || r.LP != 75 {
		t.Fatalf("division perdue : %+v", r)
	}
	// Le plancher
	r = Rang{Mmr: 100, Parties: 50, Palier: Fer, Division: 4}
	if d := r.Joue(100, 100, false, now); d != 0 || r.Palier != Fer || r.Division != 4 || r.LP != 0 {
		t.Fatalf("plancher : %d %+v", d, r)
	}
}

func TestPlacements(t *testing.T) {
	r := rangNeuf()
	for i := 0; i < nbPlacements; i++ {
		if r.Palier != NonClasse {
			t.Fatal("classe trop tot")
		}
		r.Joue(r.Mmr, r.Mmr, true, time.Now())
	}
	if r.Palier < Argent || r.Palier > Platine {
		t.Fatalf("cinq victoires : %+v", r)
	}
	r = rangNeuf()
	r.Mmr = 4000
	for i := 0; i < nbPlacements; i++ {
		r.Joue(r.Mmr, r.Mmr, true, time.Now())
	}
	if r.Palier != Diamant || r.Division != 3 {
		t.Fatalf("plafond du placement : %+v", r)
	}
}

func TestAuDessusDeDiamant(t *testing.T) {
	r := Rang{Mmr: 2280, Parties: 90, Palier: Diamant, Division: 1, LP: 95}
	r.Joue(2280, 2280, true, time.Now())
	if r.Palier != Maitre || r.Bouclier != 3 {
		t.Fatalf("passage en Maitre : %+v", r)
	}
	for i := 0; i < 20; i++ {
		r.Joue(r.Mmr, r.Mmr, true, time.Now())
	}
	if r.Palier != Maitre || r.LP < 200 {
		t.Fatalf("les points doivent s'ajouter sans fin : %+v", r)
	}
	// Sans jouer : la reserve d'abord, puis 75 points par jour
	av := r.LP
	for i := r.Reserve; i > 0; i-- {
		r.Jour()
	}
	if r.LP != av {
		t.Fatal("la reserve doit proteger les points")
	}
	r.Jour()
	if r.LP != av-75 {
		t.Fatalf("perte par jour : %d -> %d", av, r.LP)
	}
}

// Mille personnes de forces connues jouent beaucoup : leur rang doit finir par suivre leur force.
func TestLeRangSuitLaForce(t *testing.T) {
	al := rand.New(rand.NewSource(4))
	type P struct {
		vraie float64
		r     Rang
	}
	var l []*P
	for i := 0; i < 400; i++ {
		l = append(l, &P{vraie: 1200 + al.NormFloat64()*260, r: rangNeuf()})
	}
	for tour := 0; tour < 160; tour++ {
		al.Shuffle(len(l), func(i, j int) { l[i], l[j] = l[j], l[i] })
		// La file reunit des forces cachees proches
		for i := 1; i < len(l); i++ {
			for j := i; j > 0 && l[j].r.Mmr+al.Float64()*60 < l[j-1].r.Mmr; j-- {
				l[j], l[j-1] = l[j-1], l[j]
			}
		}
		for i := 0; i+9 < len(l); i += 10 {
			g := l[i : i+10]
			al.Shuffle(10, func(a, b int) { g[a], g[b] = g[b], g[a] })
			moy := func(q []*P, vrai bool) (s float64) {
				for _, p := range q {
					if vrai {
						s += p.vraie / 5
					} else {
						s += p.r.Mmr / 5
					}
				}
				return
			}
			gagne := al.Float64() < chances(moy(g[:5], true), moy(g[5:], true))
			a, b := moy(g[:5], false), moy(g[5:], false)
			for k, p := range g {
				if k < 5 {
					p.r.Joue(a, b, gagne, time.Now())
				} else {
					p.r.Joue(b, a, !gagne, time.Now())
				}
			}
		}
	}
	var sx, sy, sxx, syy, sxy float64
	for _, p := range l {
		x, y := p.vraie, float64(p.r.total())
		sx, sy, sxx, syy, sxy = sx+x, sy+y, sxx+x*x, syy+y*y, sxy+x*y
	}
	n := float64(len(l))
	c := (n*sxy - sx*sy)
	d := (n*sxx - sx*sx) * (n*syy - sy*sy)
	if c <= 0 || c*c/d < 0.5 {
		t.Fatalf("le rang suit mal la force : r2 = %.2f", c*c/d)
	}
	t.Logf("r2 = %.2f", c*c/d)
}

func TestDuo(t *testing.T) {
	r := func(p, d int) Rang { return Rang{Palier: p, Division: d} }
	for _, x := range []struct {
		a, b Rang
		oui  bool
	}{{r(Fer, 4), r(Argent, 1), true}, {r(Fer, 4), r(Or, 4), false}, {r(Or, 1), r(Platine, 4), true}, {r(Diamant, 3), r(Emeraude, 1), true}, {r(Diamant, 1), r(Emeraude, 4), false}, {r(Maitre, 1), r(Diamant, 1), false}, {rangNeuf(), r(Diamant, 1), false}, {rangNeuf(), rangNeuf(), true}} {
		if deuxPeuvent(x.a, x.b) != x.oui || deuxPeuvent(x.b, x.a) != x.oui {
			t.Errorf("%d.%d avec %d.%d : attendu %v", x.a.Palier, x.a.Division, x.b.Palier, x.b.Division, x.oui)
		}
	}
}

func TestNiveaux(t *testing.T) {
	if xpNiveau(1) != 144 || xpNiveau(5) != 336 || xpNiveau(30) != 2688 || xpNiveau(49) != 3456 {
		t.Fatal("courbe", xpNiveau(1), xpNiveau(5), xpNiveau(30), xpNiveau(49))
	}
	for n := 1; n < 5000; n++ {
		if x := xpNiveau(n); x < 100 || x > 4000 {
			t.Fatalf("niveau %d : %d", n, x)
		}
	}
	var m Maitrise
	for i := 0; i < 400; i++ {
		m.Ajoute(900, "S", true, 1)
	}
	if m.Niveau < 25 || seuilMaitrise(m.Niveau) > m.Points {
		t.Fatalf("la maitrise doit monter sans fin : %+v", m)
	}
	m = Maitrise{}
	for i := 0; i < 400; i++ {
		m.Ajoute(900, "C", false, 1)
	}
	if m.Niveau != 4 {
		t.Fatalf("sans marque on s'arrete au niveau 4 : %+v", m)
	}
}

func TestNotes(t *testing.T) {
	c := Contexte{Regle: "melee", Duree: 1500, Gagne: true, Joueurs: 10, TuesEq: 30, DegatsEq: 100000, Taille: 5, Reelle: true}
	_, _, m1, bon := Gains(Stats{K: 12, D: 2, A: 10, CS: 190, Degats: 34000}, c, false)
	c.Gagne = false
	_, _, m2, mauvais := Gains(Stats{K: 0, D: 11, A: 2, CS: 60, Degats: 6000}, c, false)
	if ordreNote(bon) < ordreNote("S-") || ordreNote(mauvais) > ordreNote("D+") || m1 <= m2 || m2 <= 0 {
		t.Fatalf("notes : %s (%d) et %s (%d)", bon, m1, mauvais, m2)
	}
	if x, e, m, _ := Gains(Stats{}, Contexte{Duree: 60}, true); x+e+m != 0 {
		t.Fatal("une partie d'une minute ne rapporte rien")
	}
}

func TestHonneur(t *testing.T) {
	h := Honneur{Niveau: 3, Votes: 1}
	for i := 0; i < 40; i++ {
		h.Finit()
		h.Recoit(false)
	}
	if h.Niveau != 5 || h.Votes != votesMax {
		t.Fatalf("honneur : %+v", h)
	}
	h.Penalite(1)
	if h.Niveau != 2 || h.Dettes != 3 {
		t.Fatalf("penalite : %+v", h)
	}
	for i := 0; i < 3; i++ {
		h.Finit()
	}
	if h.Niveau != 3 {
		t.Fatalf("retour : %+v", h)
	}
}
