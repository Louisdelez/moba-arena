"""Les cinq icones de sorts de Maelle (256 x 256).

P Houle   0 Prison d'eau   1 Ressac   2 Benediction   3 Raz-de-maree
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_maelle:P 0 1 2 3'   puis   'sorts_maelle:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_maelle as C_
from sorts_lot85 import *
from h_maelle import H, net, tailler, poutre, tube, pointe, conque, cauri, tourne, repere_, coquille, spline, unit

A3, TAU = C_.A3, 2 * math.pi
VERTE = [(0, (.001, .018, .012)), (.25, (.006, .16, .095)), (.55, (.040, .75, .42)), (.82, (.50, 1.9, 1.2)), (1, (1.6, 2.6, 2.1))]
NUIT = [(0, (.001, .004, .030)), (.25, (.006, .040, .26)), (.55, (.030, .30, 1.10)), (.82, (.40, 1.3, 2.4)), (1, (1.7, 2.4, 2.8))]
CORAIL = [(0, (.040, .006, .004)), (.25, (.34, .050, .030)), (.55, (1.35, .34, .20)), (.82, (2.1, 1.1, .75)), (1, (2.6, 2.0, 1.6))]


def depart():
    scene(C_)


def crochet(R, larg, sens=1, n=30, tours=1.15):
    """Volute de vague : points d'ecran d'une crete qui s'enroule."""
    t = np.linspace(0, 1, n)
    a = -PI * .5 + sens * t * TAU * tours
    r = R * (1 - .80 * t)
    return [(r_ * math.cos(a_), r_ * math.sin(a_)) for r_, a_ in zip(r, a)]


def p():
    """Houle : la conque chante, trois ondes en sortent, sur fond de sable."""
    depart()
    ex, ey, ez = repere_((-.62, .15, .77), (.50, -.86, .10))
    o = tourne(conque(25.0, 4.2, 26, 9, pic=.30), (-3, 0, 5), ex, ey, ez)
    vue(56, 32, 5, 0, (0, 0, 0))
    lumiere((1, .94, .84), 3.0, (.15, .75, 1), 9, (1, .70, .40), 9, (.17, .14, .11))
    im = photo(o)
    T = Toile()
    fond(T, (.060, .030, .010), (.330, .175, .060), (1.0, .60, .20), (.2, -.1), 1.1, 1.0, 4)
    sujet(T, im, (2.0, 1.2, .5), (.6, 1.6, 2.0), .84, 1.0, 1.4)
    c = np.array((.06, -.18))
    for i, r in enumerate((.46, .64, .82)):
        a = np.linspace(-1.25, .55, 13)
        feu(T, [([tuple(c + (math.cos(x) * r, math.sin(x) * r)) for x in a], [.004, .060 - .010 * i, .004])], LAGON, 3 + i, .02, .9, 2.4, .10, .6)
    etincelles(T, 20, (.4, -.4), 1.0, LAGON, 6, 0, .9, .007, .08, 2.2, .3)
    fini(T, "p88_P")


def a0():
    """Prison d'eau : une bulle lourde, des cordes d'eau et une etoile de mer enfermee."""
    depart()
    o = []
    A = [(math.cos(a) * r, math.sin(a) * r) for a, r in zip(np.arange(10) * TAU / 10 + PI / 2, [27, 10.5] * 5)]
    for i in range(5):
        a = i * TAU / 5 + PI / 2 + .12
        d = A3(math.cos(a), 0, math.sin(a))
        w = A3(-d[2], 0, d[0])
        q = tailler(net(tube(spline(np.array([d * 1, d * 12 + w * 1.5, d * 23 + w * (3.5 if i % 2 else -2.5) + (0, -2, 0), d * 30 + w * (6 if i % 2 else -4) + (0, -4, 0)]), 14), np.interp(np.linspace(0, 1, 14), [0, .4, .9, 1], [11.0, 7.4, 3.6, .6]), 11, M["corail"]), 40), 5, .7, 14, i)
        V = getV(q)
        V[:, 1] *= .62
        setV(q, V)
        o.append(q)
        for j in range(5):
            p_ = d * (5 + 4.6 * j) + w * (0, .7, 1.8, 2.8, 3.8)[j] * (1 if i % 2 else -.7) + (0, -6.6 + .9 * j, 0)
            o.append(net(H.blob(tuple(p_), (1.5 - .15 * j,) * 3, "fil", sub=2), 30))
    o.append(net(H.blob((0, -7.0, 0), (3.2, 1.6, 3.2), "fil", sub=2), 30))
    pose(o, (0, 0, 0), (12, 0, 0), .86)
    vue(56, 32, 4, 0, (0, 0, 0))
    lumiere((.90, .97, 1), 3.0, (.10, .55, 1), 12, (.30, .85, 1), 10, (.13, .16, .22))
    im = photo(o)
    T = Toile()
    fond(T, (.002, .010, .050), (.006, .050, .200), (.03, .36, 1.0), (0, 0), 1.1, 1.0, 7)
    halo(T, (0, 0), .85, (.10, .70, 1.8), .65, 2.2)
    sujet(T, im, (.4, 1.6, 3.0), (.8, 1.8, 2.6), .92, 1.0, 1.4)
    anneau(T, (0, 0), .92, .10, (.22, .72, 1), 1.0, 1.0, 3, .30)
    feu(T, [([(-.66, .42), (-.48, .64), (-.20, .78)], [.01, .055, .01]), ([(.60, -.46), (.70, -.28), (.74, -.08)], [.008, .030, .008])], NUIT, 3, .02, 1.4, 2.4, 0, .7)
    for s in (0, PI):
        feu(T, [([(math.cos(a + s) * .84, math.sin(a + s) * .84 * math.cos(a * .5)) for a in np.linspace(-.5, 2.0, 12)], [.004, .06, .004])], NUIT, 5 + int(s), .04, .9, 2.4, .10, .55)
    fini(T, "p88_0")


def a1():
    """Ressac : trois volutes d'ecume qui rebondissent, vert de lagune."""
    depart()
    T = Toile()
    fond(T, (.003, .030, .020), (.012, .150, .095), (.10, .85, .50), (.1, .2), 1.1, 1.0, 9, (24,))
    for i, (x, y, k) in enumerate(((.52, .44, .40), (-.02, .02, .54), (-.50, -.46, .66))):
        V = crochet(.72, 1, 1, 14)
        P = [(x + k * a, y + k * b) for a, b in V]
        queue = [(x + k * 2.6, y - k * 1.05), (x + k * 1.3, y - k * .98)]
        halo(T, (x, y), .55 * k * 1.6, (.10, 1.1, .65), .6, 2.0)
        feu(T, [(queue + P, [.10 * k, .30 * k, .40 * k, .34 * k, .24 * k, .12 * k, .01])], VERTE, 3 + i, .05, .62, 2.2, .22, .95)
        feu(T, [([(a * 1.0 + .02 * k, b + .05 * k) for a, b in P[1:9]], [.01, .07 * k, .05 * k, .01])], [(0, (.4, 1.2, .9)), (.3, (.9, 2.0, 1.6)), (.6, (1.8, 2.6, 2.3)), (1, (2.6, 2.9, 2.7))], 7 + i, .05, 1.0, 2.0, .1, .7)
        etincelles(T, 12, (x - k * .5, y + k * .65), .5 * k * 2, VERTE, 6 + i, 130, .6, .008, .06, 2.4, .1)
    fini(T, "p88_1")


def a2():
    """Benediction : une grande coquille de corail ouverte sur sa perle, trois gouttes."""
    depart()
    o = tourne([coquille(41.0, "corail", "fil", 11, 1.10, .30, (0, 0), 3.0, 1.6, 22, dents=.07)], (0, 7, -34), (1, 0, 0), (0, .10, 1), (0, -1, .10))
    o += tourne([coquille(33.0, "nacre", "filb", 9, 1.22, .26, (0, 0), 2.6, 1.4, 18, dents=.07)], (0, -3, -34), (1, 0, 0), (0, -.80, .42), (0, -.42, -.80))
    q = net(H.blob((0, -9, -13), (12.5, 12.5, 12.5), "nacre", sub=4), 80)
    o.append(q)
    vue(56, 32, 12, 0, (0, 0, -4))
    lumiere((1, .95, .92), 3.0, (.20, .85, 1), 9, (1, .55, .40), 12, (.20, .15, .15))
    point((0, -26, -6), (.6, .95, 1), 10, 8)
    im = photo(o)
    T = Toile()
    fond(T, (.060, .012, .010), (.330, .080, .060), (1.25, .45, .30), (0, .1), 1.1, 1.0, 6, "rayons")
    halo(T, (0, .1), .85, (1.7, .75, .50), .70, 2.0)
    sujet(T, im, (2.4, 1.2, .9), (1.2, 1.8, 2.2), .84, 1.0, 1.4)
    c = proj([(0, -20, -9)])[0]
    halo(T, c, .30, (.7, 1.6, 2.0), .75, 1.8)
    for i, a in enumerate((-38, 0, 38)):
        d = np.array((math.sin(math.radians(a)), math.cos(math.radians(a))))
        g0 = np.array((0, -.02)) + d * .78
        feu(T, [([tuple(g0 - d * .13), tuple(g0 - d * .02), tuple(g0 + d * .17)], [.035, .085, .004])], LAGON, 3 + i, .01, 1.2, 1.8, .3, .9)
    etincelles(T, 20, (0, .1), 1.1, CORAIL, 6, 90, .9, .006, .08, 2.2, .4)
    fini(T, "p88_2")


def a3():
    """Raz-de-maree : le harpon a la conque file devant un mur d'eau bleu nuit."""
    depart()
    C_.AXE, C_.vers_arme = (lambda: A3(0, 0, 1)), (lambda axe, dw: np.asarray(dw, float))     # l'arme seule, debout
    o = C_.crosse()
    recadre(o, (-13, 0, 78), (0, 12, 0), .86, (-4, 0, 0))                             # la tete de l'arme au centre, le manche plonge dans l'ecume
    vue(56, 32, 4, 0, (0, 0, 0), 0)
    lumiere((.92, .97, 1), 3.2, (.10, .50, 1), 12, (.9, .75, .45), 9, (.13, .16, .22))
    im = photo(o)
    T = Toile()
    fond(T, (.001, .006, .040), (.004, .030, .170), (.02, .22, .85), (.2, .3), 1.1, 1.0, 5)
    P = [(1.15, -.95), (.98, -.10), (.66, .56), (.06, .86), (-.52, .70), (-.74, .28), (-.52, -.02), (-.28, .16)]
    feu(T, [(P, [.62, .60, .46, .36, .27, .19, .11, .01])], NUIT, 3, .04, .85, 2.0, .30, 1.0)
    feu(T, [([(1.05, .30), (.74, .82), (.06, 1.04), (-.62, .86), (-.94, .36), (-.80, .02)], [.02, .09, .12, .11, .08, .01])], [(0, (.35, .9, 1.4)), (.3, (.9, 1.7, 2.2)), (.6, (1.8, 2.4, 2.7)), (1, (2.6, 2.8, 2.9))], 7, .07, 1.0, 1.9, .2, .8)
    sujet(T, im, (.4, 1.2, 2.8), (1.0, 1.8, 2.8), .92, 1.0, 1.4)
    feu(T, [([(-1.1, -.92), (-.4, -.80), (.3, -.92), (1.1, -.80)], [.16, .22, .20, .24])], NUIT, 9, .06, .85, 2.0, .3, .95)
    etincelles(T, 34, (-.5, .5), 1.0, NUIT, 6, 160, .9, .008, .08, 2.4, .1)
    fini(T, "p88_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 88)
