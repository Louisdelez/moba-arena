"""Les cinq icones de sorts d'Esteban (256 x 256), dans la peinture de icones.py.

P Point faible   0 Estocade   1 Veronique   2 Banderilles   3 Grande faena
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_esteban:P 0 1' 'sorts_esteban:2 3'   puis   'sorts_esteban:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from sorts_hagen import *
from icones import H, M, PI, S, X, Y
import h_esteban as C_

CRAM_ = [(0, (.034, .001, .008)), (.25, (.30, .004, .040)), (.55, (1.15, .050, .150)), (.82, (2.1, .50, .55)), (1, (2.9, 2.0, 1.9))]
OR_ = [(0, (.030, .010, .002)), (.25, (.26, .085, .012)), (.55, (.95, .42, .080)), (.82, (1.9, 1.15, .40)), (1, (2.8, 2.3, 1.5))]
CRAMOISI = (1.0, .10, .24)
G_, D_ = (3.0, .7, .9), (2.6, 1.6, .7)


def depart():
    base()
    C_.mats3(cape_c=C_.S_((.560, .014, .048)), cape_o=C_.S_((.085, .012, .040)), noir_v=C_.S_((.056, .040, .052)), noir_s=C_.S_((.034, .026, .036)))
    C_.matieres_()
    C_.acier_("fer_c", (.300, .290, .320), rough=.26, lo=.60, hi=1.7)
    gemme("vif", (.70, .02, .08), (1.0, .26, .32), (1, .90, .85), 2.4, .05, .10, .3)
    mk("taureau", (.052, .024, .040), .52, lo=.35, hi=2.3, edge=2.0, scale=.05, ao=10, bump=.35)
    mk("corne_", (.520, .370, .210), .32, lo=.40, hi=1.8, edge=1.5, scale=.08, ao=8, bump=.10)
    mk("rose", (.500, .008, .030), .50, lo=.30, hi=1.9, edge=1.6, scale=.06, ao=12, bump=.08, cavity=.95)
    mk("feuille", (.050, .080, .030), .6, lo=.5, hi=1.8, edge=1.5, scale=.06, ao=8)
    mk("noir_", (.012, .006, .010), .6)


def lampe(k=1.0):
    lumiere((1, .95, .90), 2.6 * k, (1, .10, .20), 8 * k, (1, .62, .26), 7 * k, (.13, .09, .12))


def nuit(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.013, .004, .011), (.054, .010, .026), (.60, .028, .085), c, k, .85, seed, genre)


def lame(a, s=1.0, loc=(0, 0, 0), c=62):
    """L'estoc dans le plan de l'image, pointe vers l'angle a."""
    o = au_plan(montre_seule(C_.estoc()))
    return autour(o, (c, 0, 0), (0, -a, 0), s, loc)


def p():
    """Point faible : une rose epinglee par la lame, la ou il fallait toucher."""
    depart()
    b = []
    g = np.random.default_rng(6)
    for n, r0, h, ouv, w in ((3, 3.0, 15, .10, 9), (4, 6.5, 16, .22, 12), (5, 11.0, 17, .42, 15), (6, 16.0, 18, .75, 18), (7, 20.5, 19, 1.12, 20)):      # petales en rangs serres
        for i in range(n):
            a = (i + .5 * (n % 2)) * TAU_ / n + g.normal() * .08
            d, e = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a)))
            G = []
            for q in np.linspace(0, 1, 11):
                th = ouv * (.4 + .9 * q)
                c = d * (r0 * .55 + h * q * math.sin(th) + 3 * q) + np.array((0, 9 - (h * 1.25 * q * math.cos(th)) + 9 * (r0 / 20) - 3, 0))
                W = w * (math.sin(PI * min(1, q * .72 + .10)) ** .6)
                G.append([c + e * W * x - d * (x * x) * W * .42 + d * 2.2 * max(0, q - .82) / .18 * (1 - x * x) + np.array((0, 1.4 * math.sin(x * 5 + i) * q, 0)) for x in np.linspace(-1, 1, 13)])
            b.append(C_.coque(np.array(G), "rose", None, tuple(-d * 6 + np.array((0, 30, 0))), .7, .6, .3, .1, 0, 12, 10, False, (0, 0, 0, 0), angle=30))
    for a in (200, 318, 78):                                                       # trois feuilles
        d, e = np.array((u_(a)[0], 0, u_(a)[1])), np.array((-u_(a)[1], 0, u_(a)[0]))
        G = [[d * (22 + 27 * q) + e * x * 10.5 * math.sin(PI * min(1, q * .92 + .06)) ** .8 + np.array((0, 12 - 4 * abs(x) + 5 * q * q, 0)) for x in np.linspace(-1, 1, 9)] for q in np.linspace(0, 1, 13)]
        b.append(C_.coque(np.array(G), "feuille", None, (0, 40, 0), .7, .6, .3, .1, 0, 8, 12, False, (0, 0, 0, 0), angle=30))
    e = au_plan(C_.estoc())
    autour(e, (128, 0, 0), (0, 0, 0), 1.02)
    pose(e, (0, 0, 0), (0, 0, -34))                                                # la lame vient du devant
    pose(e, (0, 0, 0), (0, 42, 0))
    pose(e, (0, -20, 0))
    montre_seule(b + e)
    pose(b, (7, 0, -7), (0, 0, 0), 1.08)
    pose(e, (7, 0, -7))
    vue(56, 34)
    lampe(1.05)
    ib, ie = photo(b), photo(e)
    T = Toile()
    c = proj([(7, -20, -7)])[0]
    nuit(T, tuple(c), 1.5, 4, "rayons")
    halo(T, c, .85, (1.2, .06, .16), .9, 2.0)
    anneau(T, tuple(c), .92, .022, (1.6, .80, .22), 1.0, 1.0, 3, .3)               # viseur d'or a quatre crans
    for a in (0, 90, 180, 270):
        d = u_(a + 45)
        q, w = (X - c[0]) * d[0] + (Y - c[1]) * d[1], np.abs(-(X - c[0]) * d[1] + (Y - c[1]) * d[0])
        T.couvre(np.asarray(OR_[3][1]), sstep(0, .02, np.minimum((q - .74) * .42 - w, 1.03 - q)))
    sujet(T, ib, G_, D_, 1.30, .95, 1.4)
    sujet(T, ie, G_, D_, 1.45, .9, 1.3)
    eclat(T, c, CRAM_, .26, 1.0, ((48, .34), (-48, .34), (138, .0), (222, .34)), .024)
    etincelles(T, 34, tuple(c), 1.1, OR_, 5, None, .5, .0058, .07, 2.2, .5)
    fini(T, "p64_P")


def a0():
    """Estocade : la lame fend l'image en diagonale."""
    depart()
    o = lame(36, .84, (0, 0, 0), 58)
    vue(56, 34)
    lampe(1.15)
    im = photo(o)
    T = Toile()
    d, n = u_(36), u_(126)
    c = proj([(77 * math.cos(math.radians(36)) * .84, 0, 77 * math.sin(math.radians(36)) * .84)])[0]
    nuit(T, tuple(c * .6), 1.5, 6, (36,))
    feu(T, [([c + d * .05 + n * y * .15, c - d * .7 + n * y * .7, c - d * 1.5 + n * y, c - d * 2.4 + n * y * 1.2], [.01, w, w, .01]) for y, w in ((-.44, .10), (-.20, .13), (.16, .13), (.42, .10), (.70, .05), (-.72, .05))], CRAM_, 4, .05, .85, 2.2, .45, .5, .9)
    q, w = (X - c[0]) * d[0] + (Y - c[1]) * d[1], np.abs((X - c[0]) * n[0] + (Y - c[1]) * n[1])
    k = np.clip(1 - w / np.maximum(.004, .34 * np.clip(-q / 1.5, 0, 1) ** .7), 0, 1) * (q < 0)      # cone d'air perce
    T.ajoute(k ** .6 * np.exp(q / .9) * .55, (1.9, .30, .38))
    sujet(T, im, G_, D_, 1.55, .95, 1.35)
    T.ajoute(flou(im.a, 5) * .12, (1.2, .2, .3))
    eclat(T, c, CRAM_, .32, 1.1, ((36, .40), (126, .46), (-54, .46), (81, .26), (-9, .26)), .028)
    vitesse(T, [([c - d * .3 + n * y, c - d * 1.1 + n * y, c - d * 1.9 + n * y], .010) for y in (-.56, .30, .58)], (2.0, .50, .40), .9, im.a)
    etincelles(T, 44, tuple(c), 1.0, CRAM_, 6, 36, .8, .0062, .11, 2.5)
    fini(T, "p64_0")


def a1():
    """Veronique : la cape pendue a la lame balaie et avale le coup."""
    depart()

    def f(u, w):
        """La cape pend de la lame, le bas balaie vers la gauche et s'evase."""
        u, w = np.asarray(u), np.asarray(w)
        q = np.sin((u + .035 * np.sin(u * 9)) * 9.0 * PI + 1.1 * w)
        x = -27 + 52 * u + (u - .42) * 34 * w ** 1.2 - 13 * np.sin(w * PI * .62) * w + 2.6 * q * w
        z = 27 - 5.0 * u + -(64 - 10 * np.sin(u * PI) + 5 * np.sin(u * 14 + 1)) * w - 1.6 * np.abs(np.sin(u * 4 * PI)) * (1 - w)
        return x, (1.2 + 9.0 * w) * q - 9 * np.sin(w * PI * .8), z
    q = C_.pan(f, "cape_c", "orv", 28, 110, .9, 2.0, (0, 80, 0), "cape", 0, (0, 1, 1, 1), None, None, 100, 26)
    b = [q]
    s = np.linspace(0, 1, 101)
    b.append(tu(np.stack([np.asarray(x) for x in f(s, np.full(101, .84))], 1) + (0, -1.1, 0), .85, 5, "orv"))
    e = au_plan(C_.estoc())
    autour(e, (62, 0, 0), (0, 5.5, 0), .74, (2, -2.0, 27.5))
    b += e
    for k in range(5):                                                             # anneaux qui tiennent la cape a la lame
        x = -25 + 12.5 * k
        s = np.linspace(0, TAU_, 17)
        b.append(tu(np.stack([0 * s + x, np.cos(s) * 3.0 - 1.5, 26.6 - 5.0 * (x + 27) / 52 + np.sin(s) * 3.2], 1), .8, 6, "orv"))
    montre_seule(b)
    pose(b, (0, 0, 0), (0, -9, 0), 1.08)
    pose(b, (0, 0, 2))
    vue(56, 34)
    lumiere((1, .95, .90), 3.0, (1, .10, .20), 7, (1, .16, .20), 4, (.14, .09, .12))      # contre-jour rouge : la cape reste cramoisie
    im = photo(b)
    T = Toile()
    c = np.array((0, -.26))
    nuit(T, tuple(c), 1.5, 8)
    halo(T, (0, .1), .95, (1.1, .05, .14), .9, 2.2)
    sujet(T, im, G_, (2.8, .45, .55), 1.30, .95, 1.4)
    arc(T, tuple(c), 1.02, 218, -38, .13, CRAM_, 1.0, 0, 3, 1.0, 1.8, .95, .8)
    arc(T, tuple(c), 1.10, 198, -8, .05, OR_, 1.0, 0, 6, .9, 1.4, .95, .7)
    for a, k in ((70, 1.0), (128, .8), (12, .7)):                                  # les coups qui ripent
        e = c + u_(a) * 1.0
        eclat(T, e, OR_, .15, k, ((a + 90, .30), (a - 90, .30), (a, .18)), .018)
    etincelles(T, 40, tuple(c), 1.3, OR_, 6, 90, .9, .006, .09, 2.3, .8)
    fini(T, "p64_1")


def a2():
    """Banderilles : les deux dards croises, papier au vent."""
    depart()
    b = []
    for s in (1, -1):
        d = np.array((s * .62, .03 * s, -1.0))
        d /= np.linalg.norm(d)
        L = C_.banderille(tuple(-d * 40 + np.array((0, s * 4.5, 0))), tuple(d), 70, 12)
        for q in L:
            P = getV(q)                                                            # plus epais : lisible en petit
            c = np.array((0, s * 4.5, 0))
            t = (P - c) @ d
            A = c + t[:, None] * d
            setV(q, A + (P - A) * 3.1)
        b += L
    montre_seule(b)
    pose(b, (0, 0, 1), (0, 0, 0), .98)
    vue(56, 34)
    lampe(1.15)
    im = photo(b)
    T = Toile()
    nuit(T, (0, 0), 1.5, 5)
    for s in (1, -1):                                                              # deux coups, deux trainees
        d = np.array((s * .62, -1.0)) / math.hypot(.62, 1)
        n = np.array((-d[1], d[0]))
        feu(T, [([d * .5 + n * y * .5, -d * .3 + n * y, -d * 1.2 + n * y * 1.2], [.01, w, .02]) for y, w in ((-.14, .09), (.0, .12), (.15, .09))], CRAM_ if s > 0 else OR_, 4 + s, .05, .75, 2.2, .45, .45, .85)
    halo(T, (0, .02), .55, (1.3, .10, .20), .7, 1.8)
    sujet(T, im, G_, D_, 1.45, .95, 1.35)
    for s, C in ((1, CRAM_), (-1, OR_)):
        e = np.array((s * .62, -1.0)) / math.hypot(.62, 1) * .72
        eclat(T, e, C, .20, 1.0, ((200, .34), (-20, .34), (250, .26), (290, .26)), .022)
        etincelles(T, 22, tuple(e), .7, C, 6 + s, -90, 1.2, .006, .08, 2.4)
    fini(T, "p64_2")


def a3():
    """Grande faena : la tete du taureau d'ombre, quatre points faibles allumes."""
    depart()
    L = [((0, 4, 8), (19, 15, 17)), ([(0, 0, 6), (0, -7, -12), (0, -11, -30)], [15.5, 12.5, 11.5]), ((0, -12, -32), (12.0, 9.0, 9.0)), ([(-14, -1, 12), (0, -5, 15), (14, -1, 12)], [6.2, 7.0, 6.2]), ([(-26, 6, 20), (0, 4, 22), (26, 6, 20)], [6.0, 9.0, 6.0]),
         ([(18, 6, 9), (30, 5, 6), (39, 4, 0)], [4.8, 5.4, 1.4]), ([(-18, 6, 9), (-30, 5, 6), (-39, 4, 0)], [4.8, 5.4, 1.4])]
    b = [silhouette(L, "taureau", 3.0, .7, 40000, ((-46, -30, -52), (46, 30, 44)))]
    for s in (1, -1):                                                              # cornes, naseaux, yeux
        K = C_.spline(np.array([(s * 20, 5, 21), (s * 36, 3, 23), (s * 45, -3, 34), (s * 41, -8, 52)], float), 30)
        b.append(tu(K, np.interp(np.linspace(0, 1, 30), [0, .3, .75, 1], [6.8, 6.0, 3.2, .1]), 16, "corne_"))
        b.append(tu([K[1], K[3]], [7.4, 7.2], 14, "orv"))
        b.append(H.blob((s * 6.0, -20.0, -32), (2.6, 1.6, 2.0), "noir_", sub=2))
    a = np.linspace(-PI * .92, -PI * .08, 21)
    b.append(tu(np.stack([np.cos(a) * 6.0, -21.4 + 0 * a, -37 + np.sin(a) * 7.0], 1), 1.4, 7, "orv"))      # anneau
    e = []
    for s in (1, -1):
        e.append(tu([(s * 7.0, -14.8, 1.0), (s * 11.5, -13.2, 3.4), (s * 16.0, -9.6, 6.8)], [.5, 2.0, .3], 7, "vif", 9, False))
    P4 = [(0, -15, 15), (0, -19.5, -14), (24, -4, 22), (-24, -4, 22)]
    montre_seule(b + e)
    pose(b + e, (0, 0, -6), (10, 0, 0), 1.0)
    vue(57, 34)
    lampe(1.15)
    im, ie = photo(b), photo(e)
    T = Toile()
    nuit(T, (0, .1), 1.5, 5, "rayons")
    halo(T, (0, .1), .95, (1.3, .06, .17), 1.0, 2.2)
    m = np.exp(-((np.hypot(X, (Y + .10)) - .70) / .24) ** 2) * np.clip(.4 + bruit(X * 2.4, Y * 2.4, 4, 7), 0, 1) * sstep(.7, -.6, Y)
    fumee(T, np.clip(m, 0, 1), (.020, .003, .010), (.36, .020, .060), 4, 2.6, (.3, .9), .95)
    anneau(T, (0, -.70), .92, .040, (1.5, .75, .20), .24, 1.3, 3, .3)              # la zone de soin, au sol
    anneau(T, (0, -.70), .70, .020, CRAMOISI, .24, 1.2, 5, .3)
    sujet(T, im, G_, D_, 1.55, 1.0, 1.4)
    T.ajoute(flou(ie.a, 8) * 1.0, (1.8, .10, .20))
    sujet(T, ie, G_, D_, 1.6, .5, 1.0)
    R = C_.rot(10, 0, 0)
    for i, q in enumerate(P4):                                                     # quatre points faibles : losanges d'or a coeur blanc
        c = proj([np.asarray(q, float) @ R.T + (0, 0, -6)])[0]
        u, v = np.abs(X - c[0]), np.abs(Y - c[1])
        k = u * 1.25 + v
        T.ajoute(np.exp(-k / .13) * .9, (1.6, .70, .18))
        T.couvre(np.asarray(OR_[3][1]) * 1.1, sstep(.012, 0, np.abs(k - .115) - .016))
        T.couvre(np.asarray((2.8, 2.5, 2.0)), sstep(.062, .046, k))
    etincelles(T, 36, (0, -.2), 1.2, CRAM_, 6, 90, .9, .006, .08, 2.3, .5)
    fini(T, "p64_3")


if __name__ == "__main__":
    lancer(dict(zip("P0123", (p, a0, a1, a2, a3))), 64, "sorts_p64")
