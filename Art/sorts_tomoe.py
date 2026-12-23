"""Les cinq icones de sorts de Tomoe (256 x 256), dans la peinture de icones.py.

P Lames tombees   0 Double envol   1 Tempo   2 Rappel   3 Dernier acte
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_tomoe:P 0 1 2 3'   puis   'sorts_tomoe:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_tomoe as T_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
CINABRE = (1.0, .26, .11)
SANG = [(0, (.030, .003, .005)), (.25, (.38, .030, .018)), (.55, (1.30, .20, .060)), (.82, (2.2, .85, .38)), (1, (2.9, 2.2, 1.6))]
G_, D_ = (3.0, .85, .35), (.75, .85, 1.5)
LUM = dict(cle=(1, .95, .90), kc=2.6, g=(1, .24, .09), kg=10, d=(.50, .60, 1), kd=6, amb=(.085, .075, .095))
A3 = lambda *q: np.array(q, float)


def mat_():
    base()
    sys.modules["atelier"].MOTIFS.clear()                                             # les images d'avant sont parties avec la scene
    T_.matieres_()
    mk("plancher", (.085, .040, .030), .42, lo=.5, hi=1.8, edge=1.4, scale=.05, ao=9, bump=.18, cavity=.95)


def nuit(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.010, .005, .009), (.040, .018, .028), (.55, .080, .045), c, k, .85, seed, genre)


def lame_(l=70, w=8.0, ep=2.2, feuille=False):
    """Une lame de l'eventail, debout, le plat vers nous, pied a l'origine ; feuille = ventre au milieu, longue pointe."""
    if feuille:
        W = [(0, w * .30), (.035, w * .34), (.075, w), (.30, w * .94), (.60, w * .74), (.84, w * .40), (1, 0)]
        o = T_.tranche([(0, 0, 0), (0, 0, l * .5), (0, 0, l)], W, W, [(0, .34), (.6, .42), (1, .10)], [(-1, .05, "tranchant"), (-.52, 1, "laque"), (-.14, 1.25, "orm"), (.14, 1.25, "laque"), (.52, 1, "tranchant"), (1, .05, None)], 17, angle=16)
    else:
        o = T_.lame_ev(l, w, 0.0)
    pose(o, (0, 0, 0), (0, 0, 90))
    for q in o:
        setV(q, getV(q) * (1, ep, 1))
    return o + [T_.poutre([(0, 0, 3), (0, 0, -11)], [w * .34, w * .24], [1.5], "orm", (0, 1, 0), 3, 10, 5, 20), tu([(0, -1.8, -7), (0, 1.8, -7)], [1.7, 1.7], 12, "lueur")]


def eventail_(ouv=74.0):
    """Le vrai eventail, face a nous."""
    o = T_.eventail("cinabre", ouv=ouv)
    pose(o, (0, 0, 0), (0, 0, 90))
    return o


def p():
    """Lames tombees : trois lames fichees dans le plancher de la scene, qui attendent."""
    mat_()
    o = []
    for i in range(7):
        x = -72 + 24 * i
        o.append(T_.poutre([(x, -60, -36), (x + .5, 90, -36)], [11.4], [3.0], "plancher", (0, 0, 1), 7, 12, 8, 20))
    L, B = [], []
    for (x, y, a, b, l, w) in ((-2, -12, 5, -6, 82, 8.6), (-35, 12, 17, 8, 62, 7.0), (35, 8, -15, 6, 68, 7.2)):
        q = lame_(l, w, feuille=True)
        for z_, l_ in ((-7, 1.0), (-9, .7)):                                       # soie nouee au pied, dans le vent
            q.append(T_.ruban([(0, -2, z_), (-7 * l_, -5, z_ - 3), (-15 * l_, -3, z_ + 2), (-24 * l_, -5, z_ - 2 + 6 * l_)], 2.3, "cinabre", None, (0, .3, 1), "head", .3, .5, .3, 20, [.4, .9, 1.1, 1.0, .5]))
        pose(q, (0, 0, 0), (0, 180, 0))                                            # la pointe en bas
        pose(q, (0, 0, l * .955))
        pose(q, (0, 0, 0), (b, a, 0))
        pose(q, (x, y, -34))
        L += q
        B.append((x, y - 2, -33))
    vue(56, 34, 13, 0, (0, 0, 4))
    lumiere(**LUM)
    for b in B:
        point((b[0], b[1] - 8, b[2] + 6), (1, .22, .08), 16, 4)
    im = photo(o + L)
    T = Toile()
    nuit(T, (0, -.2), 1.4, 4)
    halo(T, (0, .1), .85, (1.2, .20, .10), .8, 1.9)
    sujet(T, im, G_, D_, 1.40, .95, 1.35)
    for b, r in zip(B, (.52, .34, .34)):
        c = proj([b])[0]
        anneau(T, c, r, .030, CINABRE, .30, 1.1, 3, .4)
        halo(T, c, r * .55, (2.6, .80, .30), 1.0, 1.5, .6)
        for i in range(5):
            a = PI * (i + .5) / 5
            k, _, _ = trait([c, c + np.array((math.cos(a) * 1.2, math.sin(a) * .7)) * r * .9], [.012, .001], 2)
            T.ajoute(np.clip(k, 0, 1) * .8, (2.4, 1.0, .5))
    etincelles(T, 34, (0, -.35), 1.2, SANG, 6, 90, .7, .0055, .06, 2.3)
    fini(T, "p45_P")


def a0():
    """Double envol : les deux eventails filent cote a cote en tournant."""
    mat_()
    a, b = eventail_(), eventail_()
    pose(a, (0, 0, -20), (0, 0, 0))
    pose(a, (0, 0, 0), (-16, -62, 0), 1.0)
    pose(a, (15, -10, 25))
    pose(b, (0, 0, -20), (0, 0, 0))
    pose(b, (0, 0, 0), (-16, 118, 0), 1.0)
    pose(b, (-13, 4, -25))
    vue(54, 34)
    lumiere(**LUM)
    im, ib = photo(a), photo(b)
    T = Toile()
    u = np.array((.88, .47))
    n_ = np.array((-u[1], u[0]))
    fond(T, (.010, .005, .009), (.040, .018, .028), (.60, .090, .050), (0, 0), 1.4, .9, 6, (28,))
    g = np.random.default_rng(3)
    for c, s in (((.22, .44), 1), ((-.20, -.44), -1)):                             # disques de vitesse, trainees
        c = np.array(c)
        L = []
        for i in range(6):
            q = c + n_ * g.uniform(-.30, .30)
            L.append(([q, q - u * .6, q - u * 1.1 + n_ * g.normal() * .05, q - u * 1.8], [.03, .07, .05, .004]))
        feu(T, L, SANG, 4 + s, .05, .85, 2.2, .35, .6, .8)
        halo(T, c, .55, (1.4, .22, .10), .9, 1.8)
    for (im_, c) in ((ib, (-.20, -.44)), (im, (.24, .44))):
        arc(T, c, .62, 205, 20, .13, SANG, 1.0, 0, 3, .9, 1.0, .7)
        sujet(T, im_, G_, D_, 1.45, .95, 1.35)
        arc(T, c, .64, 20, -120, .08, SANG, 1.0, 0, 5, .9, 1.1, .6)
    etincelles(T, 40, (0, 0), 1.2, SANG, 6, 28, .3, .0055, .10, 2.3)
    fini(T, "p45_0")


def a1():
    """Tempo : une lame rebondit en zigzag, chaque choc marque la mesure."""
    mat_()
    o = lame_(66, 11.0)
    pose(o, (0, 0, -28))
    pose(o, (0, 0, 0), (0, 52, 0), 1.0)
    pose(o, (15, -6, 18))
    vue(54, 34)
    lumiere(**LUM)
    im = photo(o)
    T = Toile()
    P = [np.array(q) for q in ((-1.15, .30), (-.62, .74), (-.52, -.66), (.20, .02), (.02, -.86), (.86, .72))]
    P = [np.array(q) for q in ((-1.2, .02), (-.64, .72), (-.40, -.70), (.02, .12), (.86, .72))]
    nuit(T, (.2, .1), 1.4, 6, "rayons")
    halo(T, (.2, .2), .85, (1.1, .17, .08), .8, 1.9)
    for i, (a, b) in enumerate(zip(P, P[1:])):                                     # le trajet, de plus en plus vif
        w = .034 + .016 * i
        k, t, _ = trait([a, (a + b) / 2, b], [w * .5, w, w * .9], 6)
        T.ajoute(flou(np.clip(k, 0, 1), 9) * .8, (1.5, .24, .10))
        T.couvre(rampe(np.clip(k, 0, 1) ** .7 * (.62 + .12 * i), SANG), sstep(0, .15, k) * .95)
    g = np.random.default_rng(4)
    for i, c in enumerate(P[1:4]):                                                # chocs
        r = .24 + .05 * i
        for j_ in range(9):
            a = j_ * TAU_ / 9 + g.normal() * .15
            u = np.array((math.cos(a), math.sin(a)))
            k, _, _ = trait([c + u * .03, c + u * r * g.uniform(.7, 1.35)], [.026, .001], 2)
            T.ajoute(np.clip(k, 0, 1) ** .7 * 1.3, (2.6, 1.3, .7))
        anneau(T, c, r * .85, .022, CINABRE, 1.0, 1.0, 3, .3)
        halo(T, c, .16, (3, 1.9, 1.2), 1.1, 1.5)
        etincelles(T, 14, tuple(c), .55, SANG, 5 + i, None, .5, .006, .08, 2.4, .1)
    sujet(T, im, G_, D_, 1.50, 1.0, 1.35)
    f = proj([A3(0, 0, 38) @ rot(0, 52, 0).T + (15, -6, 18)])[0]
    halo(T, f, .20, (2.8, 1.2, .5), .9, 1.5)
    halo(T, f, .05, (3, 3, 2.6), 1.2, 1.6)
    fini(T, "p45_1")


def a2():
    """Rappel : toutes les lames reviennent d'un coup vers la main."""
    mat_()
    g = np.random.default_rng(5)
    o = []
    for i in range(11):
        a = i * 360 / 11 + 8
        l = (50, 42)[i % 2]
        q = lame_(l, 8.6 if i % 2 == 0 else 7.2, 2.0)
        pose(q, (0, 0, -l - (17 if i % 2 == 0 else 25)))                            # la pointe vers le centre
        pose(q, (0, 0, 0), (14, 0, 0))
        pose(q, (0, 0, 0), (0, a, 0))
        o += q
    vue(60, 36)
    lumiere(**LUM)
    point((0, -14, 0), (1, .26, .10), 60, 6)
    im = photo(o)
    T = Toile()
    nuit(T, (0, 0), 1.5, 8)
    halo(T, (0, 0), .85, (1.5, .24, .11), 1.0, 1.8)
    for i in range(6):                                                            # tourbillon vers le centre
        arc(T, (0, 0), (.95, .72, .50)[i % 3], 60 * i + 150, 60 * i, .10, SANG, 1.0, 0, i, .75, .9, .55)
    rayons(T, (0, 0), (2.2, .60, .24), 1.6, 5, 8, 1.1)
    sujet(T, im, G_, D_, 1.45, .95, 1.35)
    L = []
    for i in range(12):
        a = i * TAU_ / 12 + g.normal() * .1
        u = np.array((math.cos(a), math.sin(a)))
        L.append(([u * .02, u * .13, u * g.uniform(.22, .34) + np.array((-u[1], u[0])) * .08], [.06, .045, .002]))
    feu(T, L, SANG, 5, .03, 1.0, 2.6, .35, .5, .9)
    halo(T, (0, 0), .30, (2.6, .90, .35), 1.0, 1.5)
    halo(T, (0, 0), .10, (3, 2.8, 2.2), 1.5, 1.6)
    etincelles(T, 40, (0, 0), 1.2, SANG, 6, None, .5, .0055, .10, 2.2, .3)
    fini(T, "p45_2")


def a3():
    """Dernier acte : l'eventail grand ouvert lache une pluie de lames en cone."""
    mat_()
    ev = eventail_(80.0)
    pose(ev, (0, 0, -8))
    pose(ev, (0, 0, 0), (0, 180, 0), .94)
    pose(ev, (0, 6, 47))
    o = []
    for i, (a, l, w, d) in enumerate(((0, 48, 9.6, 58), (27, 42, 8.4, 60), (-27, 42, 8.4, 60), (13, 30, 6.4, 40), (-13, 30, 6.4, 40), (47, 34, 6.8, 58), (-47, 34, 6.8, 58))):
        q = lame_(l, w, 2.0)
        pose(q, (0, 0, d - 6))
        pose(q, (0, 0, 0), (14 if i < 3 else 4, 180 + a, 0))
        pose(q, (0, -8 - 2 * (i < 3), 48))
        o += q
    vue(56, 36, 0, 0, (0, 0, -2))
    lumiere(**LUM)
    point((0, -10, 44), (1, .26, .10), 40, 6)
    ie, im = photo(ev), photo(o)
    T = Toile()
    c = np.array((0, .84))
    nuit(T, tuple(c), 1.7, 5, "rayons")
    rayons(T, c, (2.4, .55, .20), 2.0, 6, 7, 1.9)
    f, _, _ = trait([(0, .8), (0, -.2), (0, -1.5)], [.12, .62, 1.3], 12)
    T.ajoute(flou(np.clip(f, 0, 1), 8) * .45, (1.2, .16, .08))
    halo(T, c, .85, (1.5, .25, .11), .9, 1.8)
    sujet(T, ie, G_, D_, 1.25, .8, 1.35)
    L = []
    for a in (0, 27, -27, 47, -47, 13, -13):                                       # sillage derriere chaque lame
        u = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a))))
        L.append(([c + u * .25, c + u * .60, c + u * .95, c + u * 1.2], [.02, .06, .05, .01]))
    feu(T, L, SANG, 5, .04, .9, 2.2, .1, .6, .85)
    sujet(T, im, G_, D_, 1.55, 1.0, 1.35)
    halo(T, c, .30, (2.4, .80, .30), .9, 1.5)
    halo(T, c, .09, (3, 2.6, 2.0), 1.2, 1.6)
    etincelles(T, 46, tuple(c), 1.9, SANG, 6, -90, .7, .0055, .10, 2.3)
    fini(T, "p45_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p45_P", "p45_0", "p45_1", "p45_2", "p45_3"], "sorts_p45", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
