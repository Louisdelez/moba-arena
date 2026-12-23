"""Les cinq icones de sorts de Solveig (256 x 256).

P Veillee   0 Flammeche   1 Braise chaude   2 Pas de feu   3 Rallumer
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_solveig:P 0 1 2 3'   puis   'sorts_solveig:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_solveig as C_
from sorts_lot85 import *


def depart():
    scene(C_)
    gemme("braise_i", (.30, .030, .002), (1.0, .26, .015), (1, .86, .36), 2.2, .07, .20, .6)
    lave("charbon_i", (.030, .022, .024), (1.0, .28, .020), .050, .085, 9.0, .75, bosse=.9)


def p():
    """Veillee : une braise fendue, au creux de deux mitaines bleues."""
    depart()
    g = np.random.default_rng(3)
    v = Vol((-32, -30, -30), (32, 30, 32), .8)
    w = v.new()
    w.add(ell((0, 0, 0), (21, 18, 18)))
    w.add(ell((9, -4, 7), (12, 11, 11)), 4)
    w.add(ell((-10, -2, -5), (12, 12, 10)), 4)
    q = v.mesh(w.D, M["charbon_i"], 9000)
    q = C_.tailler(q, 11.0, .9, 14, 4)
    o = pose([q], (0, -3, 8), (10, 0, 14), 1.12)
    m = []
    for s in (1, -1):                                                              # les deux mitaines en coupe
        v = Vol((-50, -34, -52), (50, 34, 22), .9)
        w = v.new()
        w.add(limb([(s * 44, 6, -50), (s * 33, 3, -34), (s * 22, 0, -22)], [11, 11.5, 11]))
        w.add(limb([(s * 24, 1, -24), (s * 10, -2, -21), (s * -4, -4, -17)], [10.5, 9.5, 7.0]), 5)
        w.add(limb([(s * 28, -2, -20), (s * 31, -6, -4), (s * 27, -8, 8)], [7.0, 6.4, 5.2]), 3)
        q = C_.repere_etoffe(v.mesh(w.D, M["tricotm"], 9000), (s * 24, 0), 14.0)
        m.append(C_.net(q, 40))
        m.append(C_.laine([(s * 27, -11, -42), (s * 38, -12, -31), (s * 47, -4, -28)], 6.5, 3.2, 70, 5000, C_.LAINE, C_.LAINEC, 3 + s, h=.8))
    vue(54, 32, 6, 0, (0, 0, -4))
    lumiere((1, .90, .78), 2.3, (.30, .55, 1), 8, (1, .45, .10), 9, (.10, .10, .16))
    point((0, -26, 14), (1, .42, .08), 20, 8)
    point((0, 4, -8), (1, .40, .06), 14, 5)
    im = photo(o + m)
    T = Toile()
    fond(T, (.022, .006, .006), (.130, .028, .014), (.95, .24, .035), (0, .25), 1.2, .8, 4)
    flammes(T, (0, .30), 90, .72, .17, FEUO, 5, 4, 20)
    sujet(T, im, (.6, 1.3, 2.8), (2.2, .9, .2), .82, 1.0, 1.4)
    halo(T, (0, .15), .42, (1.6, .5, .08), .40, 1.8)
    etincelles(T, 30, (0, .25), 1.0, FEUO, 6, 90, .5, .0055, .09, 2.2)
    fini(T, "p85_P")


def a0():
    """Flammeche : une flamme bleue qui rebondit de cible en cible, quatre fois."""
    depart()
    T = Toile()
    fond(T, (.003, .010, .030), (.010, .045, .140), (.08, .36, .95), (.45, .45), 1.1, .8, 6, (35,))
    P = [np.array(q) for q in ((-1.05, -.50), (-.62, .42), (-.22, -.50), (.18, .30), (.50, -.12))]
    L = []
    for i, (a, b) in enumerate(zip(P, P[1:])):
        h = .16 + .05 * i
        m = (a + b) / 2 + np.array((.02, .10))
        L += [([a, m, b], [.035 + .02 * i, .075 + .015 * i, .05 + .02 * i]), ([a + (.03, .05), m + (-.05, .12), b + (-.04, .08)], [.01, .05, .01])]
    feu(T, L, FEUB, 5, .05, .85, 2.6, .10, .7)
    for i, q in enumerate(P[1:4]):                                                  # a chaque rebond, un eclat d'or
        eclat_(T, q, .12 + .02 * i, (2.2, 1.1, .2), .75, (20, 100, 160, 260), .26)
        etincelles(T, 9, tuple(q), .4, FEUO, i, 90 if i % 2 == 0 else 270, .8, .006, .10, 2.4)
    c = np.array((.50, .05))
    flammes(T, c - (.10, .34), 74, 1.02, .24, FEUB, 7, 9, 24, .35, 1.05)
    flammes(T, c - (.07, .26), 76, .62, .16, FEUO, 5, 3, 18, .30, 1.0)
    halo(T, c - (.04, .16), .20, (2.0, 1.2, .3), .35, 1.7)
    etincelles(T, 24, (.45, .3), .9, FEUB, 8, 60, .5, .0055, .09, 2.2)
    fini(T, "p85_0")


def a1():
    """Braise chaude : la lanterne de glace qui garde la flamme."""
    depart()
    o = C_.lanterne_glace((0, 0, -30), 46, 21, 5, 9, False, "corde", 27, 6, 6)
    F = C_.brasier((0, 0, -18), 40, 9.0, n=5, seed=4, dehors=C_.FEU_OR, coeur=3, seg=7, pts=13, lum=.35)
    pose(o + F, (0, 0, 0), (0, 9, 0), 1.10)
    vue(54, 32, 8, 0, (0, 0, 2))
    lumiere((.92, .97, 1), 2.6, (.20, .95, .85), 9, (.50, .80, 1), 9, (.07, .13, .15))
    point((0, 0, 2), (1, .45, .08), 7, 6)
    im = photo(o + F)
    T = Toile()
    fond(T, (.003, .018, .018), (.012, .085, .085), (.10, .62, .58), (0, 0), 1.1, .85, 7)
    anneau(T, (0, -.02), .94, .06, (.35, 1, .90), 1.0, 1.1, 3, .35)
    anneau(T, (0, -.02), .76, .035, (.35, 1, .90), 1.0, .6, 5, .35)
    sujet(T, im, (.8, 2.6, 2.4), (1.0, 1.7, 2.3), .62, 1.0, 1.5)
    halo(T, (.01, -.02), .36, (1.9, .60, .07), .55, 1.7)
    flammes(T, (.03, -.30), 88, .64, .17, FEUO, 5, 5, 20, .30, .95)
    poussieres(T, 26, (0, 0), 1.2, (1.4, 2.6, 2.6), 5)
    fini(T, "p85_1")


def a2():
    """Pas de feu : la botte lacee, le sol qui flambe doucement derriere."""
    depart()
    o = pieces_de(C_, 85, (4, -30, -2), (32, 20, 41))
    cadre_(o, (0, 0, 0), 80)
    recadre(o, (0, 0, 0), (0, 0, 66), 1.0)
    recadre(o, (0, 0, 0), (0, 20, 0), 1.0, (10, 0, 5))
    vue(54, 32, 6, 0)
    lumiere((1, .92, .86), 3.0, (1, .55, .15), 11, (.65, .35, 1), 9, (.14, .10, .18))
    point((-22, -24, -34), (1, .55, .10), 22, 9)
    im = photo(o)
    T = Toile()
    fond(T, (.014, .006, .034), (.060, .022, .135), (.42, .14, .82), (.2, .2), 1.1, .9, 6, (8,))
    g = np.random.default_rng(4)
    L = []
    for i in range(10):
        x = -1.15 + .17 * i
        h = .22 + .30 * math.sin(PI * min(1, i / 8)) + g.uniform(-.05, .08)
        b = np.array((x, -.80 + g.uniform(-.04, .04)))
        L.append(([b, b + (-.04, h * .4), b + (.03, h * .75), b + (-.07, h)], [.07, .10, .055, .004]))
    feu(T, L, FEUO, 5, .06, 1.0, 2.4, .35, .6)
    sujet(T, im, (2.4, 1.1, .2), (1.4, .7, 2.6), .80, 1.0, 1.4)
    feu(T, [([(-1.2, -.86), (-.4, -.80), (.35, -.88), (.8, -.93)], [.05, .09, .07, .01])] + [([(x, -.88), (x - .05, -.72), (x + .02, -.56)], [.05, .05, .004]) for x in (-.75, -.45, -.2, .1)], FEUO, 9, .05, 1.0, 2.6, .25, .5)
    for i in range(3):                                                             # l'air qui file
        y = .55 - .36 * i
        I_, _, _ = trait([(-1.1, y - .10), (-.62, y - .02), (-.24 + .07 * i, y + .03)], [.003, .017, .004], 14)
        T.ajoute(np.clip(I_, 0, 1) * 1.0, (1.6, 1.0, 2.4))
    etincelles(T, 26, (-.4, -.6), 1.0, FEUO, 3, 125, .4, .0055, .09, 2.2)
    fini(T, "p85_2")


def a3():
    """Rallumer : la grande torche, et l'aube qu'elle fait autour d'elle."""
    depart()
    L = C_.torche()
    P = [q for q in L if getV(q)[:, 2].max() < 96 or getV(q)[:, 2].min() < 90]
    o = [q for q in P if getV(q)[:, 2].max() > 22]
    for q in o:
        setV(q, getV(q) - (0, 0, 92))
    pose(o, (0, 0, 0), (0, 32, 0), 1.45)
    pose(o, (-3, 0, -14))
    vue(54, 32, 4, 0)
    lumiere((1, .93, .78), 2.7, (.25, .50, 1), 10, (1, .70, .25), 9, (.13, .11, .10))
    point((16, -30, 16), (1, .62, .18), 26, 8)
    im = photo(o)
    T = Toile()
    fond(T, (.060, .026, .008), (.300, .130, .030), (1.35, .72, .20), (.15, .25), 1.1, 1.0, 5, "rayons")
    f = proj([(3, 0, -4)])[0]
    rayons(T, tuple(f), (2.6, 1.6, .5), 1.5, 5, 6, 1.6)
    flammes(T, f, 66, 1.30, .30, FEUB, 9, 6, 38, .35, 1.0)
    sujet(T, im, (.7, 1.4, 3.0), (2.2, 1.4, .5), .80, 1.0, 1.4)
    flammes(T, f + u_(66) * .10, 68, .98, .20, FEUO, 7, 2, 24, .30, 1.1)
    halo(T, f + u_(66) * .26, .22, (2.2, 1.5, .5), .35, 1.7)
    etincelles(T, 40, tuple(f + u_(66) * .3), 1.3, FEUO, 6, None, .5, .006, .10, 2.4, .4)
    fini(T, "p85_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 85)
