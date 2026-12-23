"""Les cinq icones de sorts d'Olga (256 x 256).

P Instinct   0 Ruade   1 Morsure   2 Grognement   3 Tonnerre de Skarn
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_olga:P 0 1 2 3'   puis   'sorts_olga:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from icones import *
from icones import H, M, PI, S, X, Y
import icones as I
from sorts_theodule import TAU_, eclat_, figure, lance, morceaux, ombre_chinoise, recadre, seg_

ROUGE = (1.0, .24, .18)
SANG = [(0, (.030, .002, .003)), (.25, (.28, .018, .016)), (.55, (1.05, .11, .085)), (.82, (2.0, .60, .42)), (1, (2.9, 1.9, 1.5))]


def fond_skarn(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.007, .008, .014), (.034, .036, .056), (.50, .055, .045), c, k, .85, seed, genre)


def lampes(kc=2.6):
    lumiere((1, .93, .84), kc, (1, .30, .22), 9, (.60, .75, 1), 7, (.075, .075, .11))


def patte(c, h, inc=0.0):
    """Empreinte d'ours : un coussin, quatre doigts, quatre griffes."""
    a = math.radians(inc)
    x, y = (X - c[0]) / h, (Y - c[1]) / h
    x, y = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
    m = sstep(1.04, .94, np.hypot(x / .40, (y + .16 + .30 * x * x) / .27))
    for dx, dy, r in ((-.41, .16, .115), (-.16, .33, .13), (.14, .34, .13), (.40, .18, .115)):
        m = np.maximum(m, sstep(1.06, .92, np.hypot((x - dx) / r, (y - dy) / (r * 1.28))))
        u = np.clip((y - dy - r * 1.35) / .15, 0, 1)
        m = np.maximum(m, sstep(.006, -.006, np.abs(x - dx * (1 + .15 * u)) - .034 * (1 - u)) * (y > dy + r * 1.35) * (y < dy + r * 1.35 + .15))
    return m


def p():
    """Instinct : la marmite fume, et la vapeur prend la forme d'une patte."""
    import h_olga as C_
    base()
    C_.matieres_olga()
    o = [q for q in C_.marmite() if (getV(q)[:, 2].min() + getV(q)[:, 2].max()) / 2 < 12]
    recadre(o, (0, 0, 0), (0, 0, 36), 1.78, (0, 0, -30))
    vue(62, 32, 15, 0)
    lumiere((1, .90, .80), 3.6, (1, .26, .16), 12, (1, .40, .25), 9, (.11, .085, .095))
    point((0, 0, 8), (1, .30, .10), 60, 9)
    im = photo(o)
    T = Toile()
    fond_skarn(T, (0, .25), 1.6, 4)
    c = (-.02, .34)
    m = patte(c, 1.04, 4)
    v = np.clip(.75 * np.exp(-((X / .62) ** 2 + ((Y - .38) / .50) ** 2)) + .5 * np.exp(-((X / .32) ** 2 + ((Y + .05) / .35) ** 2)), 0, 1)
    fumee(T, v, (.10, .012, .014), (.52, .11, .09), 6, 1.3, op=.85)
    halo(T, c, .62, (1.5, .20, .13), .9, 1.8)
    g = np.clip(.62 + .9 * bruit(X * 4, Y * 4, 4, 3), .25, 1.3)
    T.couvre(rampe(np.clip(m * g, 0, 1), SANG), flou(m, 1.5) * .95)
    T.ajoute(flou(m, 10) * .8, (1.4, .22, .15))
    T.ajoute(np.clip(m - flou(decale(m, 3, -3), 1.5), 0, 1), (2.6, 1.3, 1.0))
    sujet(T, im, (2.4, .7, .5), (1.0, 1.4, 2.0), 1.35, .9, 1.25)
    f = proj([(0, 0, -30 + 13.5 * 1.75)])[0]
    halo(T, f, .42, (1.8, .32, .16), .75, 1.7, .40)
    L = []
    r = np.random.default_rng(4)
    for i in range(9):
        x = r.uniform(-.24, .24)
        L.append(([(x * .8, f[1] - .04), (x * .9 + r.normal() * .05, f[1] + .10), (x * .5, f[1] + .24)], [.075, .060, .006]))
    feu(T, L, SANG, 6, .10, .9, 2.0, .5, .4, .80)
    etincelles(T, 40, (0, .1), 1.0, SANG, 6, 90, .6, .0055, .08, 2.2)
    fini(T, "p72_P")


def a0():
    """Ruade : epaule basse, et l'autre passe par-dessus."""
    import h_olga as C_
    o, H_ = C_.champion72()
    b = H_ + morceaux(o, (-40, -40, 118), (40, 26, 175))
    recadre(b, (0, -4, 158), (0, 0, 40), 1.42)
    pose(b, (0, 0, 0), (0, 20, 0))
    pose(b, (-9, 0, -22))
    vue(56, 32, 4, 0)
    lampes(1.7)
    im = photo(b)
    T = Toile()
    fond_skarn(T, (.1, .1), 1.5, 7)
    c = (-.06, -.30)
    L = []
    for R, w, k in ((.98, .15, 128), (.84, .10, 118), (1.12, .07, 122)):                 # la trajectoire, par-dessus l'epaule
        t = np.radians(np.linspace(-24, k, 13))
        L.append((np.stack([c[0] + np.cos(t) * R, c[1] + np.sin(t) * R], 1), [.004, w * .4, w * .8, w, w * .7]))
    feu(T, L, SANG, 4, .06, 1.0, 2.2, .0, .7, .92)
    halo(T, (-.32, .56), .50, (2.3, .55, .36), 1.3, 1.8)
    g = np.random.default_rng(3)
    L = []
    for i in range(9):                                                             # la course, derriere elle
        y = g.uniform(-.85, .25)
        L.append(([(.0, y), (-.55, y + .02), (-1.25, y + .05)], [.02, .055, .02]))
    feu(T, L, SANG, 5, .05, .7, 2.4, .5, .4, .6)
    sujet(T, im, (2.4, .7, .5), (2.0, .9, .8), 1.45, .9, 1.25)
    m = figure((-.34, .56), .86, 118)
    ombre_chinoise(T, m, (.016, .008, .012), (2.8, 1.1, .8), 1.2, (3, 4))
    fumee(T, np.clip(1.0 * np.exp(-((X / 1.1) ** 2 + ((Y + 1.0) / .24) ** 2)), 0, 1), (.05, .045, .05), (.42, .40, .44), 5, 1.3, op=.8)
    etincelles(T, 44, (-.06, .3), 1.0, SANG, 6, None, .6, .0055, .09, 2.2, .3)
    fini(T, "p72_0")


def a1():
    """Morsure : la gueule se referme."""
    import h_olga as C_
    base()
    C_.matieres_olga()
    mk("gencive", (.190, .022, .028), .32, lo=.45, hi=1.8, edge=1.5, scale=.07, ao=7)
    mk("gorge", (.040, .004, .008), .6, lo=.6, hi=1.4, edge=.6, scale=.05, ao=9)
    mk("langue", (.330, .045, .055), .35, lo=.5, hi=1.7, edge=1.3, scale=.07, ao=7)
    mk("croc", (.640, .560, .430), .34, lo=.42, hi=1.5, edge=1.7, scale=.05, ao=7, bump=.10, cavity=.95)
    o = []
    g = np.random.default_rng(72)
    for s in (1, -1):                                                              # s = 1 : haut
        a = np.linspace(-1.35, 1.35, 23)
        zg = lambda x: s * (13 + 26 * np.cos(x * 1.08))
        P = np.stack([np.sin(a) * 43, -np.cos(a) * 24, zg(a)], 1)
        q = tu(P, 8.0 * np.interp(np.abs(a), [0, 1.35], [1, .75]), 14, "gencive")
        C_.tailler(q, 5.0, .7, 18, 2)
        o.append(q)
        for i, (b, l, r) in enumerate(((-1.12, 11, 4.4), (-.88, 13, 4.6), (-.60, 31, 6.2), (-.36, 11, 3.6), (-.13, 12, 3.8), (.13, 12, 3.8), (.36, 11, 3.6), (.60, 31, 6.2), (.88, 13, 4.6), (1.12, 11, 4.4))):
            l = l * (1 if s > 0 else .84) * g.uniform(.92, 1.08)
            b = b * (1 if s > 0 else .90)
            p0 = np.array((math.sin(b) * 42, -math.cos(b) * 25.5 - 1.5, float(zg(b)) - s * 4.0))
            d = np.array((-math.sin(b) * .42, -.05, -s))
            l = l * (.86 if l > 20 else 1.0)
            o.append(C_.net(C_.pointe([p0 - d * 4, p0 + d * l * .5 + (0, -2.0 if l > 20 else -.6, 0), p0 + d * l], r, .15, "croc", 12, 9, None, [.85, 1.0, .72, .05], 22), 20))
    o.append(C_.tailler(tu([(0, 14, -30), (0, -4, -25), (1, -18, -24), (2, -29, -30)], [13, 15, 13, 5], 14, "langue", 14), 5.0, .6, 18, 3))
    q = H.blob((0, 22, 0), (46, 14, 40), "gorge", sub=4)                                 # le fond de la gueule
    o.append(q)
    vue(58, 40, -2, 0)
    lumiere((1, .90, .80), 2.6, (1, .22, .14), 11, (.55, .70, 1), 8, (.055, .045, .07))
    point((0, 6, 0), (1, .16, .10), 40, 10)
    im = photo(o)
    T = Toile()
    fond(T, (.004, .003, .005), (.030, .008, .012), (.55, .045, .035), (0, 0), 1.7, .60, 5, "rayons")
    halo(T, (0, 0), .55, (1.5, .14, .08), .9, 1.7, .8)
    sujet(T, im, (2.4, .6, .4), (1.0, 1.4, 2.0), 1.35, .9, 1.35)
    for s in (1, -1):                                                              # les deux taillades qui se rejoignent
        arc(T, (0, s * -.62), 1.02, 90 + s * 62 + (0 if s > 0 else 180), 90 - s * 62 + (0 if s > 0 else 180), .06, SANG, 1.0, 0, 4 + s, .55, 1.0, .5)
    etincelles(T, 46, (0, 0), 1.0, SANG, 6, None, .6, .006, .10, 2.4, .15)
    fini(T, "p72_1")


def a2():
    """Grognement : la voix sort en anneaux."""
    import h_olga as C_
    o, H_ = C_.champion72()
    b = H_ + morceaux(o, (-40, -40, 138), (40, 34, 175))
    recadre(b, (0, -8, 164), (0, 0, -24), 2.05, (15, 0, 4))
    vue(56, 40, -8, 0)
    lampes(1.9)
    im = photo(b)
    T = Toile()
    c = np.array(proj([(15 - 9 * 2.05, -30, -12)])[0]) + (.04, .26)
    fond_skarn(T, tuple(c), 1.7, 9, "rayons")
    rayons(T, c, (1.5, .20, .14), 1.3, 4, 6, 1.4)
    sujet(T, im, (2.6, .7, .45), (1.8, .9, .9), 1.45, .9, 1.3)
    L = []
    for i, (R, w) in enumerate(((.26, .050), (.44, .065), (.63, .080), (.83, .095))):       # la voix, en croissants de plus en plus larges
        t = np.radians(200 + np.linspace(-58 - 3 * i, 58 + 3 * i, 13))
        L.append((np.stack([c[0] + np.cos(t) * R, c[1] + np.sin(t) * R], 1), [.004, w * .7, w, w * .7, .004]))
    feu(T, L, SANG, 4, .06, 1.05, 2.6, .0, .7, .92)
    etincelles(T, 44, tuple(c), 1.1, SANG, 6, None, .6, .006, .10, 2.3, .35)
    fini(T, "p72_2")


def a3():
    """Tonnerre de Skarn : la foudre saute de griffe en griffe, puis plus loin."""
    import h_olga as C_
    o, _ = C_.champion72()
    o = morceaux(o, (36, -48, 70), (76, 4, 117))
    x, n = C_.unit(C_.A3(.46, -.62, -.64)), C_.A3(.65, -.26, .72)                        # vers les griffes, vers le dos de la main
    n = C_.unit(n - x * (n @ x))
    R_ = np.stack([np.cross(n, x), n, x], 1)
    for q in o:
        setV(q, (getV(q) - (47.5, -17.5, 100.0)) @ R_ * 1.95)
    pose(o, (0, 0, 0), (0, 0, -128))
    pose(o, (-4, 0, -14), (0, 14, 0))
    vue(56, 34, 0, 0)
    lampes(2.9)
    im = photo(o)
    T = Toile()
    fond_skarn(T, (.25, .45), 1.6, 6)
    halo(T, (.3, .5), .7, (1.2, .16, .12), .8, 1.7)
    f = np.array((.30, .46))
    for i, q in enumerate(((1.10, 1.05), (-.55, 1.10), (1.15, .10))):
        foudre(T, f, np.array(q), ROUGE, .013, 3 + i, 4, .16, .9, (1.6, 1.2, 1.15))
    sujet(T, im, (2.6, .7, .5), (1.1, 1.5, 2.2), 1.45, .9, 1.3)
    pts = [np.array(q) for q in ((-.28, .52), (-.02, .70), (.24, .74), (.46, .58))]
    for i in range(3):
        foudre(T, pts[i], pts[i + 1], ROUGE, .010, 21 + i, 2, .22, 1.0, (1.7, 1.3, 1.2))
    for q in ((-.74, -.42), (.74, -.46)):                                               # elle retombe sur deux ennemis
        halo(T, np.array(q), .42, (2.0, .42, .28), 1.0, 1.8)
        foudre(T, pts[0] if q[0] < 0 else pts[3], np.array(q) + (0, .26), ROUGE, .013, 40 + int(q[0] * 9), 3, .15, 1.0, (1.6, 1.2, 1.15))
        ombre_chinoise(T, figure((q[0], q[1] - .06), .74, 0, "garde"), (.016, .008, .012), (2.8, 1.1, .8), 1.2, (-3, 0))
        halo(T, np.array(q) + (0, .28), .14, (2.2, .7, .5), .9, 1.6)
    eclat_(T, pts[2], .22, (2.6, .9, .65), .8, (90, 0, 180, 45, 135), .30)
    etincelles(T, 44, (.2, .5), 1.0, SANG, 6, None, .6, .0055, .08, 2.3)
    fini(T, "p72_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, ["p72_P", "p72_0", "p72_1", "p72_2", "p72_3"], "sorts_p72")
