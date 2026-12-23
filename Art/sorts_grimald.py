"""Les cinq icones de sorts de Grimald (256 x 256), dans la peinture de icones.py.

P Rien ne bouge   0 Spores aveuglantes   1 Mycelium   2 Moisissure   3 Champignon piege
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_grimald:P 0 1 2 3'   puis   'sorts_grimald:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_grimald as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

ORANGE = (1.0, .58, .12)
R_ = [(0, (.030, .010, .002)), (.25, (.32, .095, .008)), (.55, (1.15, .46, .045)), (.82, (1.95, 1.25, .40)), (1, (2.8, 2.4, 1.4))]
V_ = [(0, (.006, .014, .004)), (.25, (.050, .120, .020)), (.55, (.30, .62, .080)), (.82, (1.05, 1.55, .40)), (1, (2.2, 2.6, 1.4))]


def matieres_():
    socle(ORANGE)
    sys.modules["atelier"].MOTIFS.clear()
    C_.matieres_()
    roche("terre", (.070, .046, .032))
    mk("feutre", (.150, .090, .050), .85, .0, lo=.4, hi=1.8, edge=1.8, scale=.08, ao=6, bump=.12, cavity=.9, genre=None)
    if "corde" not in M:
        mk("corde", (.330, .235, .130), .8, .0, lo=.4, hi=1.6, edge=1.6, scale=.05, ao=6, bump=.12, cavity=.9, genre=None)
    if "cuirb" not in M:
        mk("cuirb", (.130, .064, .034), .5, .0, lo=.4, hi=1.8, edge=1.8, scale=.05, ao=6, bump=.12, cavity=.9, genre=None)


def fond_(T, c=(0, 0), k=1.0, seed=3, genre="spirale", vert=0.0):
    a = np.array((.26, .115, .020)) * (1 - vert) + np.array((.085, .155, .030)) * vert
    fond(T, (.010, .010, .007), (.040, .036, .020), tuple(a), c, k, .85, seed, genre)


def lum(k=2.5):
    lumiere((1, .93, .80), k, (1, .52, .12), 8, (.55, .80, .30), 7, (.100, .095, .070))


def p():
    """Rien ne bouge : un vieux dormeur sous son chapeau, un oiseau pose dessus, le corps deja a moitie efface dans la brume."""
    matieres_()
    pr = np.array([(0, 34), (9, 33), (17, 28), (22, 19), (24, 9), (25, 2), (30, -1), (41, -2), (54, -6), (60, -10), (59, -12.5), (48, -7), (30, -4), (24, -3)], float)
    m = 72
    a = np.linspace(0, TAU_, m, endpoint=False)

    def f(P):
        r, b = np.hypot(P[..., 0], P[..., 1]), np.arctan2(P[..., 1], P[..., 0])
        P[..., 2] += np.clip((r - 26) / 34, 0, 1.2) ** 1.4 * (4 * np.sin(b * 2 + .5) + 3 * np.sin(b * 3 + 2))
        h = np.clip(P[..., 2] / 34, 0, 1) * (r < 26)
        P[..., 0] += 9 * h ** 2
        return P * (1, .85, 1)
    V = np.concatenate([f(np.stack([np.cos(a) * max(r, .1), np.sin(a) * max(r, .1), 0 * a + z], 1)) for r, z in pr])
    F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(len(pr) - 1) for j in range(m)] + [tuple(range(m))[::-1]]
    q = mesh("feutre", V, F, M["feutre"])
    L30.bpy_normales(q)
    o = [L30.net(q, 40)]

    def s(t, b):
        x = t * 9.5
        r, z = np.interp(x, range(len(pr)), pr[:, 0]), np.interp(x, range(len(pr)), pr[:, 1])
        p0 = f(A3(math.cos(b * TAU_) * r, math.sin(b * TAU_) * r, z))
        e = unit(A3(math.cos(b * TAU_), math.sin(b * TAU_), .7 if x > 5 else .9))
        return p0, e, .3
    o.append(C_.tapis(lambda i, j: s(i * .98, j), 26, 80, 5.2, -.05, 5, True, .17))
    for t, b, h, R in ((.70, .66, 12, 8.5), (.74, .72, 8, 5.5), (.66, .61, 7, 4.5), (.62, .86, 9, 6.5)):
        p0, e, _ = s(t, b)
        o += C_.champi(p0, unit(e + (0, 0, 1.2)), h, R, "chapl", .66, 16, (1.5, 0))
    n = C_.nid(A3(0, 0, 0), 5.8)
    pose(n, tuple(f(A3(2, -12, 31.5))), (0, 0, -60), 2.3)
    o += n
    B = []                                                                           # la barbe qui sort de l'ombre
    g = np.random.default_rng(5)
    for i in range(26):
        x = (i / 25 * 2 - 1) * 20
        B.append(C_.meche4([(x * .85, -14, -27), (x, -20, -38), (x * .85 + 2, -20, -54), (x * .5 + 3, -18, -72 + abs(x) * .6)], 3.6 * g.uniform(.7, 1.3), C_.BARBE * g.uniform(.8, 1.5), C_.BARBEC * g.uniform(.8, 1.1), 10, (.6, 1, 1, .7, .04), dehors=(0, -1, 0), ep=.5))
    pose(o + B, (0, 0, 5), (0, -6, 0), .82)
    vue(56, 32, 5, 0)
    lum(2.3)
    im, ib = photo(o), photo(B)
    T = Toile()
    fond_(T, (0, .2), 1.3, 7, "nuage", .55)
    halo(T, (0, .10), .85, (.55, .42, .10), .8, 2.0)
    T.assombrit(sstep(.52, .30, np.hypot(X / 1.25, (Y + .30) / .9)) * .85)                 # l'ombre sous le bord
    sujet(T, ib, (1.6, 1.0, .35), (.8, 1.1, .4), .75, .5, 1.2)
    q = np.hypot((X - .02) / .34, (Y + .36) / .20)                                     # le visage : une ombre, deux yeux mi-clos
    T.couvre(np.array((.040, .024, .012)) + (np.array((.16, .080, .025)) * (sstep(.35, 1.0, q) * sstep(0, .30, X))[..., None]), sstep(1.08, .84, q))
    sujet(T, im, (2.4, 1.4, .4), (.9, 1.5, .5), 1.25, .9, 1.3)
    for s_ in (1, -1):                                                                # deux yeux ouverts, tres calmes
        c = np.array((s_ * .135 + .02, -.350))
        k = sstep(1.05, .75, np.hypot((X - c[0]) / .082, (Y - c[1]) / .046)) * sstep(.018, .004, Y - c[1] + .10 * (X - c[0]) * s_)
        T.couvre(np.array((2.3, 1.35, .30)), k)
        T.couvre(np.array((.03, .02, .01)), sstep(1.1, .7, np.hypot((X - c[0]) / .024, (Y - c[1]) / .044)) * k)
        halo(T, c, .16, (1.7, .80, .12), .65, 1.5)
    fumee(T, sstep(-.36, -.95, Y + .10 * np.sin(X * 4)) * 1.0, (.030, .034, .018), (.34, .33, .16), 4, 2.2, op=.92)
    etincelles(T, 30, (0, -.4), 1.1, R_, 5, 90, 1.0, .0065, .02, 2.0, .2)
    fini(T, "p36_P")


def a0():
    """Spores aveuglantes : un oeil pris dans le nuage, les paupieres se ferment sur la poudre."""
    matieres_()
    mk("blanc_o", (.72, .62, .46), .18, .0, lo=.6, hi=1.4, edge=.6, scale=.2, ao=4, bump=.02, cavity=.4, genre=None)
    gemme("iris_o", (.09, .025, .003), (.95, .40, .030), (1.0, .82, .30), 1.3)
    mk("paup", (.30, .140, .080), .6, .0, lo=.45, hi=1.6, edge=1.2, scale=.10, ao=6, bump=.12, cavity=.9, genre=None)
    c = A3(0, 0, 0)
    o = [H.blob((0, 0, 0), (31, 31, 31), "blanc_o", sub=5), H.blob((0, -19.5, 0), (15.5, 13, 15.5), "iris_o", sub=4), H.blob((0, -29.2, 0), (6.4, 4.6, 6.4), "sombre", sub=4), H.blob((-5.5, -33.0, 6.5), (2.3, 1.0, 2.0), "eclat", sub=2)]
    for s, ouv in ((1, .34), (-1, .30)):                                              # paupieres epaisses et plissees
        a, b = np.meshgrid(np.linspace(-1.62, 1.62, 61), np.linspace(0, 1, 15))
        lim = ouv * np.cos(a / 1.62 * PI / 2) ** .8 - .04
        el = s * (lim + (1.75 - lim) * b)
        R = 33.5 + 3.6 * np.sin(np.clip(b * 3.2, 0, 1) * PI / 2) + 1.5 * np.sin(b * 17 + .8 * np.sin(a * 4)) * sstep(0, .15, b) + 2.8 * np.exp(-(b / .06) ** 2)
        G = np.stack([np.sin(a) * np.cos(el) * R, -np.cos(a) * np.cos(el) * R, np.sin(el) * R], 2)
        q = C_.coque(G, "paup", None, (0, 0, 0), 2.0, .8, .3, .2, -.3, 50, 14, False, (0, 0, 0, 0), angle=0)
        o.append(q)
        for i in range(13):                                                          # cils
            x = -1.15 + 2.3 * i / 12
            l = ouv * math.cos(x / 1.62 * PI / 2) ** .8 - .04
            p0 = A3(math.sin(x) * math.cos(l), -math.cos(x) * math.cos(l), s * math.sin(l)) * 37
            d = unit(A3(x * .8, -.9, s * .55))
            o.append(tu([p0, p0 + d * 7, p0 + d * 12 + (0, 0, s * 4)], [1.5, 1.0, .1], 6, "sombre", 9))
    g = np.random.default_rng(8)
    sp = []
    for i in range(70):                                                              # grosses spores collees partout
        a, b = g.uniform(-1.4, 1.4), g.uniform(-1.1, 1.1)
        r = g.uniform(38, 50)
        R = g.uniform(.9, 3.0) * (1.4 if i % 9 == 0 else 1)
        p0 = (math.sin(a) * math.cos(b) * r, -math.cos(a) * math.cos(b) * r, math.sin(b) * r)
        if abs(p0[0]) < 9 and abs(p0[2]) < 8:
            continue
        sp.append(H.blob(p0, (R, R, R), ("chapl", "spore_a", "verrue")[i % 3], sub=2))
    pose(o + sp, (0, 0, 0), (0, 8, 0), .95)
    vue(56, 32, 0, 0)
    lum(2.5)
    im, isp = photo(o), photo(sp)
    T = Toile()
    fond_(T, (0, 0), 1.8, 5)
    halo(T, (0, 0), 1.0, (.75, .34, .05), .8, 2.1)
    sujet(T, im, (2.6, 1.3, .3), (1.1, 1.2, .4), 1.2, .8, 1.3)
    d = np.hypot(X, Y)
    fumee(T, np.clip(sstep(.42, 1.0, d) + .55 * sstep(.5, 0, np.hypot(X - .52, Y - .36) / .7) + .5 * sstep(.5, 0, np.hypot(X + .55, Y + .42) / .75), 0, 1), (.105, .040, .006), (1.35, .72, .14), 6, 2.4, op=.90)
    sujet(T, isp, (2.8, 1.7, .5), (1.6, 1.4, .5), 1.35, .5, 1.1)
    halo(T, (0, 0), .22, (1.6, .7, .10), .5, 1.6)
    etincelles(T, 80, (0, 0), 1.25, R_, 7, None, .5, .008, .02, 2.2, .35)
    fini(T, "p36_0")


def a1():
    """Mycelium : coupe de terre ; en haut deux champignons, en bas les fils blancs filent comme une riviere et une trace de pas les suit."""
    matieres_()
    mk("fil", (.66, .45, .20), .5, 0, emis=.10, lo=.35, hi=1.5, edge=1.2, scale=.08, ao=3, bump=0, cavity=.2, genre=None)
    g = np.random.default_rng(3)
    o = []
    for i in range(26):                                                              # la berge : blocs de terre et de racines
        x = -58 + 116 * (i % 13) / 12 + g.uniform(-3, 3)
        z = (18 if i < 13 else 6) + 3 * math.sin(x * .08) + g.uniform(-2, 2)
        o.append(pose([rock(40 + i, (17, 19, 15), 14, 3, .45, .9, .02, .05, M["terre"])], (x, 2 + 5 * (i < 13), z), (g.uniform(0, 90), g.uniform(0, 90), 0))[0])
    o.append(C_.tapis(lambda u, v: (A3(-64 + 128 * v, -9 + 26 * u, 25 + 3 * math.sin((-64 + 128 * v) * .08) - 5 * (1 - u) ** 2), A3(0, -.4, 1), .6), 9, 60, 5.0, -.25, 4, False, .20))
    for x, h, R, k in ((-20, 22, 17, 0), (2, 14, 10.5, 0), (-40, 12, 9, 0), (17, 8, 6, 0)):
        o += C_.champi((x, -6, 25 + 3 * math.sin(x * .08)), (.05, -.10, 1), h, R, "chapl", .66, 22, (1.0, 0), verrues=9 if R > 15 else 0)
    F = []
    for i in range(15):                                                              # la course des filaments
        z0, y = -6 - 3.1 * i + g.uniform(-2, 2), -10 - g.uniform(0, 8)
        P = [(-20 + g.uniform(-6, 6), y, 14), (-26 + g.uniform(-5, 5), y, z0 * .4), (-12, y, z0), (14 + g.uniform(-6, 6), y, z0 - 5 + g.uniform(-6, 6)), (42, y, z0 * .6 - 8 + g.uniform(-4, 4)), (70, y, z0 * .25 - 6)]
        r = g.uniform(.9, 2.2) * (1.5 if i % 5 == 0 else 1)
        F.append(tu(P, [r * .6, r, r * 1.2, r, r * .8, r * .5], 7, "fil", 44))
        for q in range(3):
            t = P[2 + q % 3]
            F.append(tu([t, A3(*t) + (6, 0, g.uniform(-7, 7)), A3(*t) + (g.uniform(11, 17), 0, g.uniform(-13, 13))], [r * .55, r * .35, .1], 5, "fil", 12))
    vue(56, 32, 4, 0)
    lum(2.4)
    point((-20, -26, 22), (1, .60, .18), 10, 5)
    im, ifi = photo(o), photo(F)
    T = Toile()
    fond_(T, (.35, -.30), 1.5, 6, (-8,))
    T.assombrit(sstep(.42, .20, Y) * .45)
    halo(T, (.10, -.38), .75, (.70, .34, .06), .8, 1.9)
    L = [([np.array((-.62, -.12 - .10 * i)), np.array((-.1, -.24 - .11 * i)), np.array((.45, -.26 - .08 * i)), np.array((1.15, -.16 - .06 * i))], [.02, .07, .08, .03]) for i in range(6)]
    feu(T, L, R_, 5, .05, .45, 2.0, .2, .4, .45)
    sujet(T, ifi, (1.7, .95, .30), (1.0, .8, .3), .95, .75, 1.35)
    sujet(T, im, (2.6, 1.3, .3), (.9, 1.4, .4), 1.3, .9, 1.35)
    halo(T, proj([(-20, -12, 42)])[0], .42, (1.3, .55, .08), .65, 1.7)
    c = np.array((.66, -.34))                                                         # quelqu'un file dedans : une boule de lumiere et son sillage
    halo(T, c, .34, (1.9, .95, .20), 1.0, 1.5)
    halo(T, c, .10, (3, 2.7, 1.9), 1.5, 1.6)
    arc(T, c, .30, 200, -40, .11, R_, .72, 0, 4, 1.0, 1.0, .8)
    etincelles(T, 54, tuple(c), 1.2, R_, 5, 184, .35, .0065, .08, 2.3, .1)
    fini(T, "p36_1")


def a2():
    """Moisissure : la pomme de quelqu'un d'autre, deja a moitie gagnee, le duvet orange remonte de la plaie."""
    matieres_()
    gemme("pomme", (.060, .006, .006), (.62, .055, .030), (1.0, .42, .20), 1.1)
    mk("queue", (.12, .070, .036), .7, .0, lo=.4, hi=1.6, edge=1.8, scale=.05, ao=6, bump=.2, cavity=.9, genre=None)
    prof = [(.1, 25), (5, 27.5), (13, 32), (24, 32), (33, 23), (37, 8), (35.5, -9), (28, -24), (18, -33), (9, -34.5), (3, -31), (.1, -30)]
    sp = spline(np.array([(r, z, 0) for r, z in prof], float), 40)
    a = np.linspace(0, TAU_, 80, endpoint=False)
    k = 1 + .030 * np.cos(a * 5)
    V = np.concatenate([np.stack([np.cos(a) * max(r, .1) * k, np.sin(a) * max(r, .1) * k, 0 * a + z - 1.6 * np.cos(a * 5) * (z < -20)], 1) for r, z, _ in sp])
    F = [(i * 80 + j, i * 80 + (j + 1) % 80, (i + 1) * 80 + (j + 1) % 80, (i + 1) * 80 + j) for i in range(39) for j in range(80)]
    q = mesh("pomme", V, F, M["pomme"])
    L30.bpy_normales(q)
    o = [L30.net(q, 0), tu([(0, 0, 25), (1, 0, 36), (6, -1, 47)], [2.0, 1.8, 2.8], 9, "queue", 12)]
    fe = C_.feuille(A3(4, -1, 42), unit(A3(1, -.3, .25)), (0, -.5, 1), 30, 9.5, A3(.20, .26, .05), 3)
    o.append(fe)
    g = np.random.default_rng(6)
    c = unit(A3(.50, -.78, -.12))
    D = []
    pt = lambda n: n * np.interp(n[2], [-.95, -.75, -.3, .2, .65, .95], [34, 36, 37.5, 38, 39, 33])
    for i in range(420):                                                             # duvet : fils et tetes
        n = unit(c + g.normal(size=3) * .42)
        w = 1 - np.linalg.norm(n - c) / 1.05
        if w < .06:
            continue
        p0 = pt(n)
        l = (3 + 9 * w) * g.uniform(.6, 1.2)
        d = unit(n + g.normal(size=3) * .28)
        D.append(tu([p0 - n, p0 + d * l * .6, p0 + d * l], [.55, .40, .35], 4, "pied"))
        r = g.uniform(.9, 1.9) * (.6 + .7 * w)
        D.append(H.blob(tuple(p0 + d * l), (r, r, r), ("spore_a", "chapl", "chapl", "verrue")[i % 4], sub=1))
    for i, (x, y, z, h, R) in enumerate(((.62, -.70, .20, 13, 9.5), (.86, -.45, -.10, 11, 7.5), (.25, -.92, -.22, 10, 7.0), (.55, -.72, -.45, 8, 5.5))):
        n = unit(A3(x, y, z))
        D += C_.champi(pt(n) - n * 2, unit(n + (0, 0, .55)), h, R, "chapl", .7, 18, (0, 2))
    pose(o + D, (-3, 0, -4), (0, -10, 0), .98)
    vue(56, 32, 6, 0)
    lum(2.5)
    im = photo(o + D)
    T = Toile()
    fond_(T, (.3, -.1), 1.5, 9, "spirale", .5)
    halo(T, (.25, -.05), .80, (.80, .40, .06), .8, 1.9)
    sujet(T, im, (.8, 1.5, .4), (2.8, 1.5, .4), 1.3, .9, 1.35)
    halo(T, proj([pt(c) * .98 + (-3, 0, -4)])[0], .44, (1.5, .68, .10), .60, 1.7)
    L = []
    for i in range(7):                                                               # la plaie fume
        b = np.array((.42 + g.uniform(-.2, .3), .0 + g.uniform(-.3, .25)))
        L.append(([b, b + (.12, .24), b + (.05, .50), b + (.20, .82)], [.02, .055, .045, .005]))
    feu(T, L, V_, 6, .08, .55, 2.2, .5, .4, .45)
    etincelles(T, 44, (.35, .0), .9, R_, 6, 75, .7, .0075, .03, 2.2, .1)
    fini(T, "p36_2")


def a3():
    """Champignon piege : le chapeau geant s'ouvre en deux et crache son nuage, un crane de fumee au-dessus."""
    matieres_()
    g = np.random.default_rng(4)
    o = [L30.net(tu([(0, 0, -62), (1, 0, -44), (-1, 0, -26), (0, 0, -8)], [17, 13.5, 12, 14], 20, "pied", 14), 40)]
    a = np.linspace(0, TAU_, 60, endpoint=False)[None]
    w = np.linspace(0, 1, 7)[:, None]
    r = 13 + 13 * w ** 1.4 + 2.2 * w * np.cos(a * 9)
    o.append(C_.coque(np.stack([np.cos(a) * r, np.sin(a) * r, -26 - 11 * w + 1.4 * w * np.sin(a * 5)], 2), "pied", None, (0, 0, -30), .9, .5, .15, .1, -.2, 60, 7, True, (0, 0, 0, 0), True, angle=34))
    n = 9
    for i in range(n):                                                               # le chapeau eclate en petales
        t = (i + .5) * TAU_ / n
        d = A3(math.cos(t), math.sin(t), 0)
        s = A3(-d[1], d[0], 0)
        U, W = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(0, 1, 14))
        la = np.interp(W, [0, .25, .6, .85, 1], [.30, .62, .95, .72, .06]) * 17.5
        rr = 7 + 47 * W * (.94 + .06 * math.sin(i * 2.1))
        zz = -10 + 23 * np.sin(np.clip(W * 1.12, 0, 1) * PI * .62) - 15 * W ** 3 + 2.6 * (1 - U ** 2)
        G = d * rr[..., None] + s * (U * la)[..., None] + A3(0, 0, 1) * zz[..., None]
        o.append(C_.coque(G, "chap1", "lamelle", (0, 0, -40), 1.6, 1.4, .3, .2, -.3, 10, 13, False, (1, 1, 1, 1), True, doublure="lamelle", angle=30))
        for q in range(5):
            u, v = g.uniform(-.55, .55), g.uniform(.25, .85)
            p0 = G[int(v * 13), int((u + 1) * 5)]
            R = g.uniform(1.4, 2.8)
            o.append(H.blob(tuple(p0 + (0, 0, 1.0)), (R, R, R * .7), "verrue", sub=2))
    o += [H.blob((0, 0, -6), (12, 12, 9), "spore_a", sub=4)]
    vue(57, 32, 13, 8, (0, 0, -6))
    lum(2.5)
    point((0, 0, 14), (1, .62, .16), 16, 6)
    im = photo(o)
    T = Toile()
    fond_(T, (0, .2), 1.8, 8, "rayons")
    halo(T, (0, .15), .95, (.95, .44, .06), .9, 1.9)
    c = proj([(0, 0, 0)])[0]
    m = np.clip(1.25 - np.hypot(X / .80, (Y - .52) / .52), 0, 1) + np.clip(1 - np.hypot((X - c[0]) / .34, (Y - .10) / .34), 0, 1)
    fumee(T, np.clip(m, 0, 1), (.090, .034, .004), (1.45, .82, .17), 9, 2.2, op=.95, contraste=1.2)
    e = np.maximum.reduce([sstep(1.1, .8, np.hypot((X - s * .165) / .115, (Y - .54 + .10 * s * (X - s * .165)) / .100)) for s in (1, -1)] + [sstep(1.1, .7, np.hypot(X / .045, (Y - .385) / .055))] + [sstep(1.1, .7, np.hypot((X - q * .075) / .022, (Y - .235) / .070)) for q in (-1.5, -.5, .5, 1.5)])
    T.couvre(np.array((.028, .010, .002)), flou(e.astype(np.float32), 5) * .93)
    sujet(T, im, (2.6, 1.3, .3), (1.6, 1.4, .4), 1.25, .8, 1.35)
    halo(T, tuple(c), .34, (2.2, 1.1, .22), .9, 1.6)
    halo(T, tuple(c), .10, (3, 2.6, 1.6), 1.0, 1.6)
    etincelles(T, 90, (0, .1), 1.15, R_, 7, 90, .9, .008, .03, 2.3, .2)
    fini(T, "p36_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 36)