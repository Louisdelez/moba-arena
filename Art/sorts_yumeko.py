"""Les cinq icones de sorts de Yumeko (256 x 256).

P Petit nuage   0 Reve perdu   1 Bercer   2 Elan   3 Grand sommeil
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_yumeko:P 0 1 2 3'   puis   'sorts_yumeko:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_yumeko as C_
from sorts_lot80 import *

TAU = TAU_


def depart():
    scene(C_)
    mk("nuage", (.78, .84, .95), .75, lo=.55, hi=1.25, edge=.9, scale=.07, ao=16, cavity=.75, emis=.05)
    mk("lune_i", (.90, .60, .160), .38, lo=.5, hi=1.5, edge=1.5, scale=.045, ao=10, bump=.20, cavity=.9, emis=.10)
    mk("feutre_i", (.110, .380, .270), .7, lo=.5, hi=1.7, edge=1.5, scale=.05, ao=9, bump=.14, cavity=.9)
    mk("laine_i", (.80, .84, .76), .8, lo=.55, hi=1.3, edge=1.3, scale=.08, ao=9, bump=.25, cavity=.8)
    mk("semelle_i", (.40, .22, .11), .5, lo=.5, hi=1.7, edge=1.8, scale=.05, ao=8, bump=.16, cavity=.9)
    mk("plume_i", (.74, .92, .82), .5, lo=.55, hi=1.35, edge=1.6, scale=.05, ao=7, bump=.10, cavity=.85)
    mk("or_", (.86, .52, .110), .25, 1.0, lo=.45, hi=1.8, edge=2.0, scale=.05, ao=8, bump=.06, cavity=.9)
    gemme("reve_i", (.20, .010, .14), (1.0, .16, .56), (1, .72, .92), 1.1, .035, .06, .75)
    verre("bulle", (1, .97, .99), .8)


def p():
    """Petit nuage : il s'est couche sur elle et n'a pas l'intention de repartir."""
    depart()
    v = Vol((-46, -26, -30), (46, 26, 34), .8)
    v.D = np.full(v.n, 9., np.float32)
    g = np.random.default_rng(3)
    for x, y, z, r in ((0, 0, 0, 18), (-17, 1, -4, 14), (17, 1, -4, 15), (-30, 3, -9, 10), (31, 3, -9, 10.5), (-8, 2, 13, 12.5), (10, 2, 12, 13), (-20, 3, 7, 9.5), (22, 3, 7, 9), (1, 3, 21, 8.5), (-14, -5, -12, 10), (4, -7, -12, 11.5), (21, -5, -12, 9)):
        v.add(ell((x, y, z), (r, r * .86, r * .94)), 1.6)
    D = v.D + .9 * fbm(np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3) / 9, 3, 4).reshape(v.n)
    o = [v.mesh(np.maximum(D, -14 - v.Z).astype(np.float32), M["nuage"], 40000)]
    m = C_.masque_(None)[:13]
    recadre(m, C_.E0 + (0, -8.5, 8.2), (12, 0, 0), 2.15, (0, -19.5, 1.5))
    b = m
    b += [C_.astre5((x, -8, z), (0, -1, .1), r, 1.6, "or_", (s, 0, 1)) for x, z, r, s in ((-33, 21, 5.0, .3), (31, 24, 6.0, -.3), (38, 4, 3.6, .2))]
    b += [tu([(x, -8, z + r), (x, -4, z + r + 24)], .32, 5, "fil") for x, z, r in ((-33, 21, 4.0), (31, 24, 5.0), (38, 4, 2.8))]
    pose(o + b, (0, 0, -1), (0, -4, 0), 1.0)
    vue(60, 32, 2, 0)
    lumiere((1, .97, .92), 2.3, (.45, .72, 1), 8, (1, .72, .95), 7, (.16, .20, .30))
    im = photo(o + b)
    T = Toile()
    fond(T, (.010, .040, .105), (.050, .175, .385), (.42, .80, 1.20), (0, .05), 1.2, .9, 6)
    halo(T, (0, 0), .85, (.70, 1.05, 1.5), .75, 2.2)
    sujet(T, im, (1.6, 2.1, 2.9), (2.4, 1.5, 2.5), 1.05, .85, 1.3)
    r = np.hypot(X, Y)                                                               # la bulle qui protege
    T.ajoute(.95 * np.exp(-((r - .93) / .022) ** 2) + .40 * np.exp(-((r - .88) / .075) ** 2) * (r < .93), (.75, 1.25, 1.7))
    arc(T, (0, 0), .84, 118, 158, .055, BLEU, 1.0, 0, 3, .9)
    poussieres(T, 26, (0, 0), 1.1, (1.6, 2.0, 2.6), 5)
    fini(T, "p83_P")


def a0():
    """Reve perdu : une bulle de reve qui file, une etoile dedans, la queue qui s'effiloche."""
    depart()
    o = [H.blob((0, 0, 0), (20, 20, 20), "reve_i", sub=5)]
    b = [C_.astre5((0, -21.5, 0), (-.05, -1, .1), 14.5, 4.6, "or_", (.25, 0, 1))]
    b += [tu([(19.4 * math.cos(a) * math.cos(t), 19.4 * math.sin(t) * .5 - 6, 21.4 * math.sin(a)) for a in np.linspace(0, TAU, 41)], .9, 8, "or_") for t in (.35,)]
    pose(o + b, (15, 0, 11), (0, 0, 0), 1.0)
    vue(60, 32)
    lumiere((1, .92, .96), 1.5, (1, .30, .75), 9, (1, .62, .35), 7, (.14, .05, .12))
    im = photo(o + b)
    T = Toile()
    u, n = u_(36), u_(126)
    fond(T, (.030, .004, .022), (.175, .020, .105), (1.15, .20, .62), (.25, .2), 1.4, .9, 7, (36,))
    c = proj([(15, 0, 11)])[0]
    g = np.random.default_rng(2)
    L = []
    for i in range(9):
        w = (i / 8 * 2 - 1)
        q = c + n * w * .30 + u * (.06 - .20 * w * w)
        e = c - u * g.uniform(1.0, 1.55) + n * (w * .42 + g.normal(0, .05))
        s = n * .03 * math.sin(i * 1.9)
        L.append(([e, e * .62 + q * .38 + s, e * .3 + q * .7 - s, q], [.004, .050, .095, .080]))
    feu(T, L[::-1], ROSE, 3, .030, .75, 2.0, .3, .5)
    sujet(T, im, (3.0, .9, 2.2), (3.0, 1.9, 1.2), 1.10, .9, 1.35)
    eclat_(T, c + np.array((.24, .27)), .13, (2.8, 2.3, 2.6), .7, (45, 135, 225, 315), .30)
    etincelles(T, 34, tuple(c), 1.3, ROSE, 6, 216, .45, .0065, .12, 2.4, .3)
    fini(T, "p83_0")


def a1():
    """Bercer : un croissant de lune pour berceau, un oreiller, et l'on ne vous trouve plus."""
    depart()
    v = Vol((-44, -14, -44), (44, 14, 44), .7)
    X_, Y_, Z_ = v.X, v.Y, v.Z
    q = np.sqrt(X_ ** 2 + Z_ ** 2)
    a = np.sqrt((X_ - 7) ** 2 + (Z_ - 14.5) ** 2)
    D = np.maximum(q - 37, 29.5 - a)
    e = 10.5 * np.sqrt(np.clip(1 - (1 - np.clip(-D / 9.0, 0, 1)) ** 2, 0, 1))
    D = np.maximum(D, np.abs(Y_) - e).astype(np.float32)
    v.D = np.broadcast_to(D, v.n).astype(np.float32).copy()
    for x, z, r in ((-26, -14, 5.2), (-12, -29, 6.4), (12, -30, 4.6), (28, -17, 3.4), (-32, 3, 3.2), (-3, -25, 2.6)):
        v.sub(ell((x, -12.5, z), (r, 5.0, r)), 1.2)
    o = [v.mesh(v.D, M["lune_i"], 40000)]
    b = C_.oreiller_(17.5, 11.5, 8.0, "blanc", "lav", 4)
    pose(b, (5, -2, -5.5), (-12, 0, 0), 1.0)
    pose(b, (0, 0, 0), (0, 9, 0), 1.0)
    d = []
    for x, z, l, r in ((-8, 13, 60, 4.6), (12, 21, 60, 5.6), (27, 9, 60, 3.8)):
        d += [C_.astre5((x, -2, z), (0, -1, .1), r, 1.7, "or_", (.15, 0, 1)), tu([(x, -2, z + r * .9), (x, 0, z + l)], .35, 5, "fil")]
    pose(o + b + d, (0, 0, 0), (0, -10, 0), .98)
    vue(60, 32)
    lumiere((1, .95, .82), 2.6, (.30, .45, 1), 11, (1, .66, .25), 10, (.09, .10, .20))
    im = photo(o + b + d)
    T = Toile()
    fond(T, (.004, .006, .030), (.018, .028, .130), (.16, .26, .80), (0, .1), 1.2, .85, 5, "spirale")
    g = np.random.default_rng(6)
    for i in range(26):
        x, y = g.uniform(-1, 1, 2)
        halo(T, (x, y), g.uniform(.012, .035), (1.4, 1.5, 2.2), g.uniform(.8, 1.7), 1.4)
    halo(T, (0, -.05), .80, (1.1, .75, .22), .6, 2.0)
    sujet(T, im, (.7, 1.1, 2.9), (3.0, 1.9, .6), 1.30, .95, 1.35)
    for R, k in ((.98, .9), (1.12, .6)):                                              # le balancement
        arc(T, (0, .25), R, 215, 262, .035, JAUNE, 1.0, 0, 3, k)
        arc(T, (0, .25), R, 325, 278, .035, JAUNE, 1.0, 0, 5, k)
    fini(T, "p83_1")


def a2():
    """Elan : la pantoufle a pris des ailes ; elle, elle dort toujours."""
    depart()
    v = Vol((-40, -16, -30), (34, 16, 34), .7)
    v.D = np.full(v.n, 9., np.float32)
    v.add(limb([(15, 0, 24), (14, 0, 6), (13, 0, -8)], [10.5, 10.6, 10.8]), 1)
    v.add(limb([(14, 0, -12), (0, 0, -12.5), (-15, 0, -14), (-25, 0, -14.5)], [10.0, 10.0, 9.8, 8.4]), 5)
    D = v.D
    for x0 in (-6, 1, 8):                                                           # plis du cou-de-pied
        D = D + .9 * np.exp(-((v.X + v.Z * .55 - x0 - 2) / 1.0) ** 2) * (v.Z > -12)
    D = np.maximum(D, -21 - v.Z).astype(np.float32)
    o = [v.mesh(D, M["feutre_i"], 34000)]
    w = v.new() if hasattr(v, "new") else None
    s = Vol((-40, -16, -30), (34, 16, 0), .7)
    s.D = np.full(s.n, 9., np.float32)
    s.add(limb([(14, 0, -21), (0, 0, -21), (-15, 0, -21), (-25, 0, -21)], [11.4, 10.6, 11.2, 9.6]), 3)
    o.append(s.mesh(np.maximum(s.D, np.abs(s.Z + 22.5) - 2.2).astype(np.float32), M["semelle_i"], 14000))
    g = np.random.default_rng(4)
    for i in range(46):                                                             # revers de peluche
        a = i * 2.4
        o.append(H.blob((15 + math.cos(a) * 11.0, math.sin(a) * 10.4, 24 + g.uniform(-4.5, 4.5)), (g.uniform(3.0, 4.4),) * 3, "laine_i", sub=3))
    o.append(tu([(3.6 + 10.8 + 11.2 * math.cos(a), 11.2 * math.sin(a), 6 + 1.5 * math.cos(a)) for a in np.linspace(0, TAU, 41)], 1.5, 8, "lav"))
    o.append(C_.astre5((-24, -7.6, -8.5), (-.25, -.85, .55), 6.0, 2.0, "or_"))
    o += C_.oreiller_(1, 1, .1)[:0]
    b = []
    for rg, (n, l0, l1, a0_, a1_, w_) in enumerate(((7, 40, 24, 78, 14, 5.0), (6, 27, 17, 70, 6, 4.4), (5, 15, 11, 62, 0, 3.8))):      # l'aile
        for i in range(n):
            q = i / (n - 1)
            a = math.radians(a0_ + (a1_ - a0_) * q)
            d = np.array((math.cos(a), 0, math.sin(a)))
            b += C_.plume_(np.array((15 + 1.0 * q, -12.0 - 1.5 * rg, 3 - 5.5 * q)), tuple(d + (0, .10, 0)), (0, -1, 0), l0 + (l1 - l0) * q, w_, "plume_i")
    b.append(H.blob((14.6, -13.5, 0), (4.6, 3.0, 6.0), "or_", sub=3))
    pose(o + b, (-5, 0, -2), (0, 0, 0), 1.0)
    pose(o + b, (0, 0, 0), (0, 14, 0), .96)
    vue(60, 33, 6, 8)
    lumiere((1, .97, .88), 2.6, (.25, 1, .70), 10, (1, .85, .50), 9, (.09, .14, .13))
    im = photo(o + b)
    T = Toile()
    fond(T, (.003, .024, .020), (.014, .125, .095), (.18, 1.0, .68), (0, 0), 1.4, .9, 7, (14,))
    u = u_(14)
    g = np.random.default_rng(8)
    L = []
    for i in range(9):
        y = -.85 + 1.7 * i / 8
        q = np.array((.20 + g.uniform(-.1, .2), y))
        L.append(([q - u * .1, q + u * .30, q + u * .7, q + u * 1.2], [.004, .040, .050, .012]))
    feu(T, L, VERT, 4, .035, .85, 2.0, .3, .35, .75)
    sujet(T, im, (.6, 2.6, 1.7), (3.0, 2.4, 1.2), 1.32, .95, 1.35)
    poussieres(T, 26, (.2, 0), 1.1, (1.0, 2.6, 1.8), 6)
    fini(T, "p83_2")


def a3():
    """Grand sommeil : le grand attrape-reves, et les sept vagues qui en sortent."""
    depart()
    L = C_.mobile_()
    c = np.array((-18.0, 0, 74.0))
    k = []
    for q in L:
        m = getV(q).mean(0)
        if np.hypot(m[0] - c[0], m[2] - c[2]) < 17.8 and abs(m[0]) > 2.6 or (m[2] < 60 and m[2] > 24 and abs(m[0] - c[0]) < 15.6):
            k.append(q)
    recadre(k, c, (0, 0, 0), 1.75, (0, 0, 9))
    pose(k, (0, 0, 0), (0, -5, 0))
    vue(62, 32)
    lumiere((1, .92, 1), 2.6, (.55, .28, 1), 12, (1, .45, .85), 10, (.12, .09, .20))
    point((0, -10, 9), (.72, .45, 1), 16, 5)
    im = photo(k)
    T = Toile()
    fond(T, (.014, .004, .038), (.075, .026, .190), (.62, .28, 1.25), (0, .15), 1.4, .95, 5, "spirale")
    c = proj([(0, 0, 9)])[0]
    for i in range(7):                                                              # sept vagues
        anneau(T, c, .30 + .165 * i, .050, (.72, .42, 1.3), 1.0, 1.25 - .11 * i, i, .4)
    sujet(T, im, (1.5, .8, 3.0), (2.8, 1.2, 2.6), 1.45, 1.0, 1.4)
    halo(T, c, .24, (1.7, 1.0, 2.8), .8, 1.6)
    eclat_(T, c, .20, (2.2, 1.7, 3.0), .8, (45, 135, 225, 315), .34)
    poussieres(T, 36, (0, 0), 1.2, (1.7, 1.1, 2.7), 6)
    fini(T, "p83_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 83)
