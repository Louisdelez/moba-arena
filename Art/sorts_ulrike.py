"""Les cinq icones de sorts d'Ulrike (256 x 256), dans la peinture de icones.py.

P Glanage   0 Trois coupes   1 Lien de paille   2 Pas de cote   3 Moisson noire
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_ulrike:P 0 1 2 3'   puis   'sorts_ulrike:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import atelier as AT
import numpy as np
import h_ulrike as C_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y
from sorts_hagen import eclat, ecrase, u_, vitesse
from sorts_hilda import A3, au_plan, autour, lancer, montre_seule, silhouette

I.vecu = sys.modules["vecu"]
unit = C_.unit
BLE_ = [(0, (.026, .012, .002)), (.25, (.24, .115, .010)), (.55, (1.00, .58, .075)), (.82, (2.1, 1.6, .52)), (1, (2.9, 2.7, 1.8))]
NOIRE = [(0, (.002, .001, .004)), (.40, (.016, .010, .020)), (.66, (.10, .050, .030)), (.86, (1.10, .62, .10)), (1, (2.7, 2.2, 1.1))]


def depart():
    base()
    AT.MOTIFS.clear()                                                              # les images de l'icone precedente ont ete effacees
    C_.matieres_()
    gemme("grain", (.50, .20, .012), (1.0, .62, .10), (1, .94, .62), 1.7, .05, .16, .5)
    mk("paille_i", (.640, .410, .140), .60, lo=.40, hi=1.8, streak=(1, 1, .15), edge=1.5, scale=.08, ao=8, bump=.3, cavity=.95)
    mk("paille_s", (.360, .200, .058), .62, lo=.40, hi=1.8, streak=(1, 1, .15), edge=1.5, scale=.08, ao=8, bump=.3, cavity=.95)
    mk("bois_i", (.340, .180, .078), .46, lo=.40, hi=1.9, streak=(.12, 1, 1), edge=1.8, scale=.07, ao=9, bump=.25, cavity=.95)
    mk("cuir_i", (.230, .040, .026), .50, lo=.45, hi=1.9, edge=1.8, scale=.06, ao=7, bump=.16, cavity=.9)
    mk("or_i", (.62, .37, .085), .28, 1.0, lo=.45, hi=1.9, edge=2.0, scale=.05, ao=7, bump=.05, cavity=.9)
    mk("noir_i", (.030, .026, .034), .30, .55, lo=.4, hi=2.8, edge=2.8, scale=.05, ao=8, bump=.10, cavity=.9)


def lampe(k=1.0, g=(1, .72, .28), d=(1, .82, .42), amb=(.12, .11, .10)):
    lumiere((1, .95, .84), 2.6 * k, g, 7 * k, d, 7 * k, amb)


def brin(P, r, mat="paille_i", n=8):
    return tu(P, [r * .8, r, r * .8, r * .12], 5, mat, n)


def p():
    """Glanage : un seul epi, lourd, dont un grain tombe et brille."""
    depart()
    o, G = [], []
    t = lambda q: A3(-14 + 24 * q ** 1.6, 0, -54 + 98 * q)                            # tige qui plie sous le poids
    o.append(tu([t(q) for q in np.linspace(0, 1, 12)], np.linspace(2.4, 1.2, 12), 8, "paille_s"))
    for i in range(8):
        q = .30 + .085 * i
        c, e = t(q), unit(t(q + .03) - t(q))
        n = A3(e[2], 0, -e[0])
        k = math.sin(PI * (.24 + .66 * i / 7)) ** .7
        for s in (1, -1, 0):
            b = c + (n * s * 5.4 if s else A3(0, -5.5, 0)) * k + e * (3.0 if s < 0 else 0)
            d = unit(e + n * s * .60 + A3(0, -.12 if s else -.25, 0))
            G.append(tu([b - d * 4, b + d * 2, b + d * 8, b + d * 14.5], [.8, 5.2 * k + .6, 4.6 * k + .5, .1], 12, "grain", 16))
            o.append(tu([b + d * 12, b + d * 24 + e * 2, b + d * (32 + 3 * (i % 3)) + e * 8], [.75, .5, .06], 5, "paille_i", 9))
    G.append(tu([t(.985), t(1.0) + (1.5, 0, 6), t(1.0) + (3.0, 0, 15)], [4.6, 3.8, .1], 12, "grain", 12))
    f = tu([(-13.6, 0, -40), (4, -6, -30), (22, -8, -32), (38, -4, -46)], [1.0, 5.0, 4.4, .1], 8, "paille_s", 20)
    P = getV(f)
    P[:, 1] *= .35
    setV(f, P)
    o.append(f)
    ch = tu([(28, -8, -2), (28.8, -8, -8), (29, -8, -14), (28.6, -8, -20)], [.5, 5.4, 4.6, .3], 14, "grain", 18)      # le grain qui tombe
    pose(o + G, (-6, 0, 0), (0, 0, 0), 1.0)
    montre_seule(o + G + [ch])
    vue(56, 32)
    lampe(1.1, (.40, .70, 1), (1, .85, .45))
    im, ig, ic = photo(o + G), photo(G), photo([ch])
    T = Toile()
    fond(T, (.006, .010, .016), (.026, .044, .062), (.34, .30, .16), (-.02, .15), 1.2, .9, 5, "nuage")
    halo(T, (.0, .15), .70, (1.0, .62, .14), .7, 2.0)
    sujet(T, im, (1.2, 1.6, 2.2), (2.8, 2.0, .7), 1.25, .9, 1.25)
    T.ajoute(flou(ig.a, 14) * .22, (1.4, .74, .12))
    c = proj([(28.6, -8, -10)])[0]
    halo(T, c, .34, (2.0, 1.3, .32), 1.0, 1.6)
    rayons(T, c, (2.0, 1.4, .4), 1.0, 4, 6, .5)
    sujet(T, ic, (2.8, 2.2, 1.0), (2.8, 2.2, 1.0), 1.5, .4, 1.0)
    vitesse(T, [([c + (0, .55), c + (0, .36), c + (0, .18)], .012), ([c + (.06, .42), c + (.06, .30), c + (.06, .18)], .007)], (2.2, 1.6, .5), .9)
    etincelles(T, 34, (0, .1), 1.1, BLE_, 6, 90, 1.2, .006, .04, 2.0, .3)
    fini(T, "p68_P")


def a0():
    """Trois coupes : trois croissants noirs bordes d'or, l'un sur l'autre."""
    depart()
    g = np.random.default_rng(6)
    o = []
    for i in range(20):                                                            # brins tranches net
        a = g.uniform(0, 2 * PI)
        c = A3(math.cos(a) * g.uniform(18, 50), g.uniform(-14, 6), math.sin(a) * g.uniform(18, 48))
        d = unit(A3(g.normal(), 0, g.normal()))
        l = g.uniform(7, 15)
        o.append(tu([c - d * l, c + d * l], [1.3, 1.1], 6, "paille_i" if i % 2 else "paille_s", None, False))
    vue(56, 32)
    lampe(1.2)
    im = photo(o)
    T = Toile()
    fond(T, (.030, .012, .004), (.165, .078, .022), (1.15, .68, .15), (-.05, -.05), 1.35, .95, 4, (38,))
    sujet(T, im, (2.6, 1.7, .6), (2.8, 2.0, .8), 1.30, .7, 1.2)
    for i, (c, R, a0_, a1_, w) in enumerate((((.52, 1.14), 1.50, 184, 292, .30), ((.24, .74), 1.36, 178, 300, .33), ((-.06, .32), 1.20, 172, 308, .36))):
        q = 0
        x, y = X - c[0], Y - c[1]
        r = np.hypot(x, y)
        t = ((np.degrees(np.arctan2(y, x)) - a0_) % 360) / (a1_ - a0_)
        W = w * np.where(t <= 1, np.maximum(np.sin(PI * np.clip(t, 0, 1)), 0) ** .8, 0) + 1e-4
        u = (R - r) / W
        m = sstep(-.02, .05, u) * sstep(1.02, .90, u) * (t <= 1)
        n = bruit(r * 20, t * 2.2, 3, 5 + i)
        T.assombrit(flou(m, 10) * .85)
        T.ajoute(flou(m, 22) * .35, (1.3, .70, .12))
        I_ = np.clip(.16 + .20 * n + .95 * np.exp(-u / .10) + .55 * np.exp(-((u - .62 - .10 * n) / .035) ** 2) * (np.abs(n) < .32), 0, 1)
        T.couvre(rampe(I_.astype(np.float32), NOIRE), m)
        b = np.exp(-(np.abs(r - R) / .012) ** 1.5) * np.maximum(np.sin(PI * np.clip(t, 0, 1)), 0) ** .6 * (t <= 1)
        T.ajoute(b * 1.3, (2.4, 1.9, .9))
    c = np.array((.62, -.66))
    eclat(T, c, BLE_, .26, 1.0, ((38, .40), (218, .40), (128, .30), (-52, .30)), .022)
    etincelles(T, 44, tuple(c), 1.3, BLE_, 6, 128, .8, .0065, .10, 2.3)
    fini(T, "p68_0")


def torsade(P, r, k=2.2, n=150, mats_=("paille_i", "paille_s", "paille_i")):
    """Corde de paille : trois brins tournes le long d'une courbe."""
    Q = I.spline(np.asarray(P, float), n)
    t = unit(np.gradient(Q, axis=0))
    a = unit(np.cross(t, (0, 1, 0)))
    b = np.cross(t, a)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]) / (r * k)
    o = []
    for i, m_ in enumerate(mats_):
        q = s + i * 2 * PI / 3
        o.append(tu(Q + a * (np.cos(q) * r * .56)[:, None] + b * (np.sin(q) * r * .56)[:, None], r * .66, 8, m_))
    return o, Q


def a1():
    """Lien de paille : la boucle se referme."""
    depart()
    K = [(-70, 4, -44), (-40, 2, -34), (-8, -6, -24), (24, -8, -14), (34, -4, 10), (18, 2, 32), (-10, 6, 32), (-26, 8, 10), (-14, 8, -12), (8, 6, -30), (22, 4, -42), (34, 2, -56)]
    o, Q = torsade(K, 6.4)
    g = np.random.default_rng(3)
    for i in range(70):                                                            # brins qui s'echappent
        q = int(g.integers(3, 146))
        t = unit(Q[q + 2] - Q[q])
        d = unit(g.normal(size=3) * (1, .5, 1))
        d = unit(d - t * (d @ t))
        l = g.uniform(9, 19)
        o.append(brin([Q[q] + d * 4.5, Q[q] + d * 8 + t * l * .4, Q[q] + d * 9.5 + t * l * .8, Q[q] + d * g.uniform(8, 13) + t * l * 1.2], .72, "paille_i" if i % 3 else "paille_s"))
    for z0 in (0, 1):                                                              # ligature noire au croisement
        o.append(tu([(-3 + 5 * z0, -13, -33 + 3 * z0), (2 + 5 * z0, -16, -23 + 2 * z0), (6 + 5 * z0, -12, -12 + 2 * z0)], [2.2, 2.6, 2.2], 8, "cuir_i", 14))
    pose(o, (0, 0, 3), (0, 0, 0), .98)
    vue(56, 32)
    lampe(1.2, (.55, .85, .70), (1, .85, .45))
    im = photo(o)
    T = Toile()
    c = proj([(3, 0, 11)])[0]
    fond(T, (.007, .012, .009), (.034, .056, .040), (.30, .42, .20), tuple(c), 1.2, .8, 6, "spirale", 1.6)
    anneau(T, tuple(c), .30, .050, (1, .78, .30), 1.0, .9, 3, .4)
    halo(T, c, .34, (1.1, .80, .22), .8, 1.8)
    for k_ in range(3):                                                            # tout est tire vers le centre
        arc(T, tuple(c), .92 - .14 * k_, 60 + 120 * k_, 170 + 120 * k_, .05, BLE_, 1.0, 0, k_, .7, .9, .6)
    sujet(T, im, (1.6, 2.2, 1.4), (2.8, 2.1, .8), 1.35, .95, 1.3)
    etincelles(T, 34, tuple(c), 1.1, BLE_, 6, None, .5, .0055, .05, 2.0, .4)
    fini(T, "p68_1")


def a2():
    """Pas de cote : le sabot a deja quitte sa place."""
    depart()
    v = Vol((-52, -24, -32), (54, 24, 40), .7)
    w = v.new()
    w.add(limb([(-30, 0, -4), (-10, 0, -8), (14, 0, -9), (32, 0, -8), (44, 0, 3)], [16.5, 16.0, 15.0, 11.5, 3.2]), 2.5)
    w.add(limb([(-34, 0, 2), (-32, 0, 14)], [13, 12.5]), 3.0)
    w.add(limb([(-4, 0, 2), (10, 0, 1)], [15.5, 13]), 3.0)
    w.sub(ell((-20, 0, 20), (17.5, 11.0, 21)), 1.6)
    n = np.interp(v.X, [-60, -46, -14, -10, 26, 60], [-22, -22.5, -22.5, -18.5, -20, -8])
    D = np.maximum(w.D, n - v.Z)
    D = np.maximum(D, v.Z - 20)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    D = D + .5 * fbm(P * (.05, .16, .16), 3, 3).reshape(v.n)
    o = [v.mesh(D.astype(np.float32), M["bois_i"], 40000)]
    pl = lambda x, z, y0=-1: (x, -float(np.interp(x, [-34, -10, 14, 32], [16.0, 15.6, 14.6, 11.2])) * math.sqrt(max(.05, 1 - ((z + 7) / 17.5) ** 2)) - .3, z)
    for q in (0, 1):                                                               # epi grave, dore
        o.append(tu([pl(-4 + 6 * q, -14 + 3 * q), pl(10 + 5 * q, -9 + 3 * q), pl(24 + 3 * q, -7 + 2 * q)], [.5, 1.5, .4], 6, "or_i", 14))
    a = np.linspace(-.25, PI + .25, 20)                                              # bride de cuir
    o.append(tu(np.stack([-2 + 0 * a, -np.cos(a) * 16.8, -4 + np.sin(a) * 18.5], 1), 3.0, 8, "cuir_i"))
    o += [H.blob((-2, -17.8, -7), (3.6, 2.2, 3.6), "or_i", sub=3)]
    g = np.random.default_rng(5)
    for i in range(46):                                                            # paille qui deborde
        b = g.uniform(0, 2 * PI)
        c = A3(-20 + math.cos(b) * 13.5, math.sin(b) * 8.0, 14)
        d = unit(A3(math.cos(b) * .5 - .25, math.sin(b) * .4, 1.0) + g.normal(size=3) * .22)
        l = g.uniform(12, 25)
        o.append(brin([c, c + d * l * .4, c + d * l * .8 + (-1, 0, 0), c + d * l * 1.1 + (-3, 0, -2)], .95, "paille_i" if i % 3 else "paille_s"))
    pose(o, (6, 0, -2), (0, 0, -16), 1.02)
    pose(o, (0, 0, 0), (0, 13, 0), 1.0)
    vue(56, 32)
    lampe(1.2, (1, .45, .40), (1, .80, .50))
    im = photo(o)
    T = Toile()
    fond(T, (.018, .006, .010), (.086, .028, .042), (.62, .20, .20), (.15, .0), 1.2, .9, 6, (6,))
    for k_, dx, dy, op in ((.90, -.52, .05, .28), (.95, -.28, .03, .42)):                # la place qu'il a quittee
        j_ = transforme(im, k_, dx, dy)
        sujet(T, j_, (1.8, .8, .5), (1.8, .8, .5), .50, .25, .9, o=op)
    m = sstep(-.38, -.90, Y + .10 * bruit(X * 3, Y * 3, 3, 2)) * sstep(.75, -.4, X) * .95
    fumee(T, m, (.060, .024, .022), (.80, .48, .30), 4, 2.4, (-.4, 1), .75, 1.1)
    vitesse(T, [([(x, y), (x - .45, y + .02), (-1.1, y + .01)], w) for x, y, w in ((-.30, .30, .013), (-.36, .02, .014), (-.30, -.22, .012), (-.05, .62, .008), (.05, -.52, .010))], (2.2, 1.3, .7), .85)
    sujet(T, im, (2.6, 1.2, .8), (3.0, 2.0, 1.0), 1.40, .9, 1.35)
    etincelles(T, 38, (-.1, -.4), 1.1, BLE_, 6, 165, .6, .0065, .08, 2.1, .1)
    fini(T, "p68_2")


def a3():
    """Moisson noire : la faux geante devant une lune de ble."""
    depart()
    L = [q for q in montre_seule(C_.faux_()) if not q.data.materials[0].name.startswith(("chale", "rubann"))]
    montre_seule(L)
    for q in L:                                                                    # la lame part vers la gauche
        P = getV(q)
        setV(q, np.stack([-P[:, 1], P[:, 0], P[:, 2]], 1))
    autour(L, (-34, 0, 72), (0, 0, 0), .86)
    autour(L, (0, 0, 0), (0, 20, 0), 1.0, (-3, 0, 12))
    vue(56, 32)
    lampe(1.25, (1, .66, .22), (1, .80, .36), (.09, .08, .12))
    im = photo(L)
    T = Toile()
    fond(T, (.007, .003, .022), (.040, .016, .100), (.22, .085, .46), (0, .1), 1.2, 1.0, 8, "nuage")
    c = np.array((-.06, .08))
    r = np.hypot(X - c[0], Y - c[1])
    halo(T, c, 1.0, (.70, .30, .80), .55, 2.6)
    n = bruit(X * 3.2, Y * 3.2, 5, 6)
    T.couvre(pinceau(rampe(np.clip(.70 + .34 * n - .16 * (r / .68) ** 3, 0, 1).astype(np.float32), BLE_), 4, 6), sstep(.685, .67, r))
    sujet(T, im, (2.8, 1.7, .4), (2.8, 1.9, .6), 1.15, .95, 1.4)
    g = np.random.default_rng(7)
    B = np.zeros((S, S), np.float32)
    for i in range(26):                                                            # champ noir, au premier plan
        x = -1.08 + 2.16 * i / 25 + g.uniform(-.03, .03)
        h = -.52 - .10 * math.cos(x * 2) + g.uniform(-.14, .12)
        k = g.uniform(-.08, .10)
        q, _, _ = trait([(x, -1.1), (x + k * .2, -.8), (x + k, h)], [.008, .008, .006], 10)
        B = np.maximum(B, sstep(0, .3, q))
        for j_ in range(5):
            z = h - .02 + .042 * j_
            for s in (1, -1):
                q, _, _ = trait([(x + k, z), (x + k + s * .026, z + .034), (x + k + s * .020, z + .078)], [.010, .018, .002], 8)
                B = np.maximum(B, sstep(0, .3, q))
        q, _, _ = trait([(x + k, h + .16), (x + k + .02, h + .30)], [.006, .001], 6)
        B = np.maximum(B, sstep(0, .4, q))
    T.assombrit(flou(B, 8) * .35)
    e = np.clip(B - flou(decale(B, -3, 2), 1), 0, 1)
    T.couvre(np.array((.010, .006, .016)) + e[..., None] * np.array((1.5, .85, .18)), B)
    etincelles(T, 46, (0, -.3), 1.2, BLE_, 6, 90, .9, .006, .05, 2.2, .1)
    fini(T, "p68_3")


if __name__ == "__main__":
    lancer(dict(zip("P0123", (p, a0, a1, a2, a3))), 68, "sorts_p68")
