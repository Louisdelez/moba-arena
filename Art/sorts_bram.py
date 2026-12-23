"""Les cinq icones de sorts de Bram (256 x 256).

P Bonne odeur   0 Coup de poele   1 Ration   2 Piment   3 Grande table
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_bram:P 0 1 2 3'   puis   'sorts_bram:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_bram as C_
from sorts_lot80 import *

TAU = TAU_


def depart():
    scene(C_)
    gemme("soupe", (.30, .050, .004), (1.0, .34, .020), (1, .80, .30), 1.2, .07, .16, .7)
    gemme("piment_i", (.16, .002, .002), (.86, .030, .010), (1, .34, .10), .75, .035, .10, .28)
    mk("jambon", (.62, .17, .10), .30, lo=.55, hi=1.5, edge=1.5, scale=.06, ao=9, bump=.12, cavity=.8)
    mk("bois_i", (.30, .150, .070), .42, lo=.5, hi=1.7, edge=1.9, scale=.05, ao=9, bump=.22, cavity=.95)
    mk("nappe_i", (.62, .52, .42), .6, lo=.6, hi=1.4, edge=1.2, scale=.08, ao=10, cavity=.7)
    mk("or_", (.86, .48, .080), .22, 1.0, lo=.45, hi=1.8, edge=2.0, scale=.05, ao=8, bump=.06, cavity=.9)
    mk("verdure", (.16, .36, .060), .42, lo=.55, hi=1.6, edge=1.5, scale=.06, ao=6)
    mk("os_i", (.82, .74, .58), .35, lo=.6, hi=1.3, edge=1.3, scale=.06, ao=6)


def volute(T, P, w, coul, k=1.0, seed=0, fin=None):
    """Ruban de vapeur : corps doux, bord clair d'un cote, stries dans le sens du courant."""
    m, t, c = trait(P, w, 60, .02 * bruit(X * 3, Y * 3, seed, 4), .02 * bruit(X * 3 + 5, Y * 3, seed + 1, 4))
    q = np.clip(m, 0, 1) * sstep(0, .14, t) * sstep(1, .72, t)
    s = .55 + .45 * np.sin(c * 9 + 2.5 * bruit(X * 3, Y * 3, seed + 3, 4) + t * 3)
    coul = np.array(coul)
    T.ajoute(k * .55 * q ** .8 * (.6 + .5 * s), tuple(coul * .55))
    T.ajoute(k * .85 * sstep(.05, .30, m) * sstep(.62, .30, m) * (c > 0) * sstep(0, .14, t) * sstep(1, .72, t), tuple(coul))


def p():
    """Bonne odeur : la marmite, et la vapeur qui vient vous chercher par le nez."""
    depart()
    pr = [(.1, -26), (12, -25.6), (21, -23), (28, -16), (31, -6), (30.4, 4), (27.6, 11), (27.0, 13.5), (30.6, 15.4), (30.8, 17.6), (27.0, 18.0), (25.2, 14), (26, 4), (.1, 4)]
    o = [lathe(pr, 72, M["fonte"], "marmite"), lathe([(31.2, -3.6), (32.4, -3), (32.4, -.6), (31.2, 0)], 72, M["fonte2"], "cercle", cap=False)]
    for s in (1, -1):
        a = np.linspace(-PI * .5, PI * .5, 21)
        o.append(tu(np.stack([s * (29.6 + np.cos(a) * 9.5), 0 * a, 6 + np.sin(a) * 6.5], 1), 2.1, 12, "fonte2"))
        for z in (12.5, -.5):
            o.append(H.blob((s * 30.4, 0, z), (2.4, 3.0, 2.6), "fonte2", sub=3))
        o.append(tu([(s * 17, -10, -22), (s * 20, -14, -30), (s * 21, -15, -34)], [3.2, 2.6, 2.8], 10, "fonte2", 8))
    o.append(tu([(0, 14, -22), (0, 18, -34)], [3.2, 2.6], 10, "fonte2", 8))
    f = lambda x, y: 13.2 + .7 * np.sin(x * .35 + 1) * np.cos(y * .4) + .5 * np.sin(x * .8 + y * .7)
    a, r = np.linspace(0, TAU, 49), np.linspace(.02, 1, 12)
    V = [(rr * 26.2 * math.cos(b), rr * 26.2 * math.sin(b), float(f(rr * 26 * math.cos(b), rr * 26 * math.sin(b)))) for rr in r for b in a[:-1]]
    o.append(mesh("soupe", np.array(V), [(i * 48 + j_, i * 48 + (j_ + 1) % 48, (i + 1) * 48 + (j_ + 1) % 48, (i + 1) * 48 + j_) for i in range(11) for j_ in range(48)], M["soupe"]))
    g = np.random.default_rng(4)
    for i in range(13):                                                             # legumes, os a moelle, laurier
        b, rr = i * 2.4, 4 + 5.2 * math.sqrt(i)
        c = np.array((math.cos(b) * rr, math.sin(b) * rr, 14.2))
        m_ = ("queue", "ail", "piment", "or_", "verdure")[i % 5] if i % 5 != 3 else "jambon"
        o.append(place(H.blob((0, 0, 0), (3.6, 2.8, 2.2), m_, sub=2), tuple(c), (g.uniform(-30, 30), g.uniform(-30, 30), g.uniform(0, 180))))
    o.append(tu([(6, 4, 12), (15, 2, 30), (27, 0, 54)], [1.6, 1.5, 1.9], 10, "bois_i", 14))
    vue(58, 32, 24, 0, (0, 0, -3))
    lumiere((1, .92, .78), 2.6, (1, .38, .08), 11, (1, .72, .30), 8, (.12, .10, .09), bas=((1, .36, .06), 5))
    point((0, -4, 34), (1, .55, .15), 26, 10)
    im = photo(o)
    T = Toile()
    fond(T, (.034, .012, .004), (.195, .070, .016), (1.05, .42, .06), (0, .15), 1.4, .9, 3, "spirale")
    feu(T, [([(x, -1.02), (x * .96, -.86), (x * .90 + .02, -.70), (x * .82, -.52)], [.12, .11, .07, .004]) for x in np.linspace(-.62, .62, 8)], FEU, 3, .05, 1.0, 2.6, .5, .5)
    sujet(T, im, (2.6, 1.0, .25), (2.8, 1.9, .8), 1.30, .95, 1.35)
    halo(T, (0, .20), .50, (1.3, .72, .22), .6, 1.8, .5)
    c = (1.35, 1.10, .72)
    volute(T, [(-.16, .20), (-.40, .42), (-.05, .60), (-.38, .82), (-.22, 1.04)], [.04, .13, .14, .10, .03], c, 1.05, 3)
    volute(T, [(.14, .20), (.42, .38), (.16, .58), (.52, .74), (.40, 1.02)], [.04, .12, .13, .10, .03], c, 1.0, 9)
    volute(T, [(-.02, .22), (.14, .42), (-.04, .66), (.12, .92)], [.03, .09, .09, .02], (1.4, 1.0, .5), .8, 14)
    poussieres(T, 24, (0, .5), .8, (2.4, 1.5, .5), 5)
    fini(T, "p82_P")


def a0():
    """Coup de poele : le fond de la poele, vu par celui qui le recoit."""
    depart()
    L = C_.poele_()
    L = [q for q in L if getV(q)[:, 0].mean() < 1.2 or getV(q)[:, 2].mean() < 42]
    pose(L, (0, 0, -66))
    pose(L, (0, 0, 0), (0, 0, 90))                                                     # -X (le fond) regarde -Y
    pose(L, (0, 0, 0), (-12, 36, 20), 1.46)
    pose(L, (4, 0, 8))
    vue(60, 34, 0, 0)
    lumiere((.92, .96, 1), 2.8, (.30, .62, 1), 12, (1, .60, .25), 9, (.10, .13, .20))
    im = photo(L)
    T = Toile()
    fond(T, (.004, .012, .036), (.022, .085, .210), (.25, .62, 1.10), (0, 0), 1.4, .9, 5, "rayons")
    a = np.arctan2(Y - .06, X - .04)                                                   # onomatopee sans lettre : une etoile de choc derriere
    r = np.hypot(X - .04, Y - .06)
    n = 11
    q = np.abs(((a / TAU * n + .5 * np.sin(a * 2 + 1) * .3) % 1) - .5) * 2
    R = .78 + .30 * (q ** 1.4) * (1 + .22 * np.sin(a * 3 + 2))
    T.couvre((1.25, 1.15, .90), sstep(.025, -.005, r - R) * .95)
    T.couvre((1.25, .74, .10), sstep(.02, -.005, r - R * .90) * .95)
    T.couvre((.90, .22, .03), sstep(.10, -.05, r - R * .70) * .85)
    sujet(T, im, (.7, 1.6, 2.9), (3.0, 1.8, .8), 1.35, .95, 1.35)
    c = proj([(3, -8, 5)])[0]
    halo(T, c, .26, (2.4, .8, .15), .35, 1.7)
    for (x, y), s in (((-.70, .62), .24), ((.76, .56), .20), ((-.74, -.50), .17)):
        eclat_(T, (x, y), s, (2.6, 2.5, 2.0), 1.0, (45, 135, 225, 315), .36)
    etincelles(T, 40, tuple(c), 1.2, JAUNE, 5, None, .5, .0065, .11, 2.6, .55)
    fini(T, "p82_0")


def a1():
    """Ration : une assiette posee par terre. Pain, jambon, fromage : la strategie, c'est ca."""
    depart()
    o = [lathe([(.1, -3.4), (17, -3.4), (19, -2.6), (30, 1.8), (36, 3.6), (37.6, 4.4), (37.0, 5.6), (30, 4.2), (20, 0), (.1, -.6)], 80, M["ail"], "assiette")]
    o += [lathe([(33.6, 4.55), (34.8, 4.9), (35.2, 5.5), (33.6, 5.1)], 80, M["filr"], "filet", cap=False)]
    b = C_.pain_((-27, 9, 7.6), (20, 14, 13.0), 8.6, 5)
    # Cuisse rotie
    v = Vol((-6, -34, -4), (42, 14, 26), .6)
    v.D = np.full(v.n, 9., np.float32)
    v.add(limb([(4, -8, 8), (13, -9, 9), (22, -11, 7), (29, -13, 6)], [8.6, 9.8, 6.4, 2.9]), 3)
    b.append(v.mesh(v.D, M["jambon"], 16000))
    b.append(tu([(27, -12.6, 6.3), (36, -15, 6.6), (39, -15.8, 6.8)], [1.9, 1.7, 2.2], 10, "os_i", 10))
    b += [H.blob(q, (2.6, 2.6, 2.6), "os_i", sub=3) for q in ((40.4, -14.2, 8.2), (40.6, -17.6, 6.4))]
    P = [(-24, -13), (-7, -19), (-9, -4)]                                             # fromage
    V = np.array([(x, y, z) for z in (.5, 11) for x, y in P], float)
    q = mesh("fromage", V, [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], M["or_"] if False else M["mie"], False)
    apply_mod(q, "BEVEL", width=.9, segments=2)
    b.append(q)
    b += [H.blob(c, (r, r * .5, r), "croute", sub=3) for c, r in (((-17.5, -15.8, 6.5), 1.9), ((-12.0, -17.6, 4.0), 1.3), ((-20.6, -14.6, 3.4), 1.2))]
    for i, (x, y, r) in enumerate(((-1, -18, 0), (4, -20.5, 40), (-4, -20.5, -50))):
        b.append(C_.pointe([(x, y, 2), (x + 3 * math.sin(math.radians(r)), y - 3, 6.5), (x + 6 * math.sin(math.radians(r)), y - 6.0, 8)], 2.6, .1, "verdure", 9, 6, ((0, 0, 1), .22), [.3, 1, .05]))
    pose(o + b, (0, 0, -6), (0, 0, 0), 1.0)
    vue(59, 32, 33, 0, (0, -1, 3))
    lumiere((1, .96, .84), 2.6, (.30, 1, .40), 9, (1, .85, .45), 8, (.10, .14, .10))
    im = photo(o + b)
    T = Toile()
    fond(T, (.004, .022, .010), (.022, .115, .040), (.28, .95, .30), (0, -.1), 1.4, .9, 6)
    for R, k in ((.98, 1.3), (.80, .8)):
        anneau(T, (0, -.16), R, .055, (.55, 1.15, .40), .56, k, 4, .4)
    halo(T, (0, -.1), .95, (.75, 1.5, .40), .75, 2.0, .7)
    sujet(T, im, (.8, 2.5, .8), (3.0, 2.3, .9), 1.32, .95, 1.35)
    c = (.95, 1.35, .75)
    volute(T, [(-.34, .28), (-.50, .48), (-.26, .66), (-.42, .94)], [.03, .08, .08, .02], c, .9, 4)
    volute(T, [(.20, .24), (.38, .46), (.14, .66), (.32, .96)], [.03, .08, .09, .02], c, .9, 8)
    for x, y, s in ((-.74, .56, .085), (.76, .60, .10), (.70, -.72, .07)):                # croix de soin
        m = np.maximum(sstep(s, s * .8, np.abs(X - x)) * sstep(s * .38, s * .26, np.abs(Y - y)), sstep(s, s * .8, np.abs(Y - y)) * sstep(s * .38, s * .26, np.abs(X - x)))
        halo(T, (x, y), s * 2.2, (.5, 1.6, .5), .8, 1.6)
        T.couvre((1.1, 2.0, .95), m)
    fini(T, "p82_1")


def a2():
    """Piment : un seul, mais il a deja mis le feu a l'icone."""
    depart()
    P = spline(np.array([(20, 0, 31), (10, -2, 22), (0, -4, 6), (-9, -4, -12), (-24, -2, -27), (-39, 0, -28)], float), 60)
    t = np.linspace(0, 1, 60)
    r = np.interp(t, [0, .05, .16, .38, .62, .84, .96, 1], [5.0, 10.4, 13.2, 12.6, 9.6, 5.4, 1.9, .25])
    q = tu(P, r, 40, "piment_i")
    V = getV(q)
    k = np.argmin(((V[:, None] - P[None]) ** 2).sum(-1), 1)
    d = V - P[k]
    T_ = np.gradient(P, axis=0)[k]
    u = np.cross(T_ / np.linalg.norm(T_, axis=1)[:, None], (0, 1, 0))
    a = np.arctan2(d[:, 1], (d * u).sum(1))
    setV(q, P[k] + d * (1 - .11 * np.abs(np.cos(a * 1.5 + 1.2 * t[k])) ** 5 * sstep(1, .5, t[k]) + .02 * np.sin(t[k] * 40 + a * 2))[:, None])
    o = [q]
    c, e = np.array((20, 0, 31.)), np.array((.62, .0, .78))
    o.append(tu([c - e * 3.5, c + e * 3, c + e * 7, c + e * 16 + (3, 0, 3), c + e * 25 + (12, 0, 0)], [10.0, 9.2, 4.2, 2.8, 3.4], 14, "queue", 30))
    for i in range(6):
        b = i * TAU / 6
        w = np.array((math.cos(b) * .78, math.sin(b), -math.cos(b) * .62))
        o.append(tu([c + e * 1.5 + w * 7, c - e * 3 + w * 11, c - e * 10 + w * 12.6], [3.4, 2.8, .3], 8, "queue", 12))
    vue(58, 32)
    lumiere((1, .90, .78), 2.7, (1, .26, .03), 14, (1, .62, .18), 12, (.12, .06, .05))
    im = photo(o)
    T = Toile()
    fond(T, (.030, .003, .004), (.190, .014, .008), (1.20, .16, .02), (-.1, -.1), 1.5, .95, 8, "rayons")
    g = np.random.default_rng(6)
    L = [([(x, -1.05), (x + g.normal(0, .06), -.55 + g.uniform(-.1, .2)), (x * .8 + g.normal(0, .10), .10 + g.uniform(-.2, .3)), (x * .7 + g.normal(0, .14), .62 + g.uniform(-.2, .3))], [.20, .19, .11, .004]) for x in np.linspace(-.95, .95, 13)]
    feu(T, L, FEU, 4, .09, .85, 2.2, .5, .5)
    sujet(T, im, (3.0, .9, .1), (3.0, 1.8, .4), 1.55, 1.0, 1.35)
    L = [([(x, y), (x + g.normal(0, .04), y + .16), (x + g.normal(0, .07), y + .36), (x + g.normal(0, .09), y + l)], [.06, .055, .03, .003]) for x, y, l in ((-.60, -.52, .60), (-.36, -.40, .50), (-.10, .02, .46), (.18, .34, .42), (-.80, -.55, .45))]
    feu(T, L, FEU, 9, .05, .95, 3.0, .5, .5)
    etincelles(T, 44, (-.1, -.2), 1.3, FEU, 6, 90, 1.0, .006, .09, 2.8, .3)
    fini(T, "p82_2")


def a3():
    """Grande table : les bougies sont allumees, la place est gardee, et la mort attendra dehors."""
    depart()
    o = []
    for i in range(6):                                                              # planches, vues en enfilade
        x = -25 + 10 * i
        o.append(poutre_([(x, -46, 0), (x, 90, 0)], 4.75, 1.8, "bois_i"))
    f = lambda x, y: 2.1 + .35 * np.sin(y * .22) * np.abs(x) / 10
    o.append(terrain(f, -11, 11, -44, 90, 20, 60, "nappe_i"))
    for s in (1, -1):
        o.append(tu(np.array([(s * 10.6, y, 2.6) for y in np.linspace(-44, 90, 30)]), .55, 6, "filr"))
    # Volaille rotie au milieu
    v = Vol((-20, -34, -2), (20, 6, 26), .7)
    v.D = np.full(v.n, 9., np.float32)
    v.add(ell((0, -14, 10), (12.5, 11, 9)), 1)
    v.add(ell((0, -20, 12), (9, 6, 7)), 4)
    for s in (1, -1):
        v.add(limb([(s * 9, -17, 9), (s * 14.5, -21, 13), (s * 12.5, -25, 18)], [5.6, 4.4, 2.0]), 2.5)
        v.add(limb([(s * 10, -8, 12), (s * 15, -9, 8), (s * 12.5, -15, 6)], [3.4, 2.6, 1.6]), 2)
    o.append(v.mesh(v.D, M["jambon"], 20000))
    for s in (1, -1):
        o.append(tu([(s * 12.6, -24.6, 17.4), (s * 12.0, -26.6, 22.4)], [1.5, 1.3], 8, "os_i", 6))
        o.append(H.blob((s * 11.8, -27, 23.4), (2.2, 2.2, 1.8), "os_i", sub=2))
    o.append(place(lathe([(.1, 0), (15, .4), (20, 2.2), (20.4, 3.2), (15, 1.8), (.1, 1.4)], 48, M["or_"], "plat"), (0, -14, 2.2)))
    for i in range(12):
        a = i * TAU / 12
        o.append(H.blob((math.cos(a) * 16.4, -14 + math.sin(a) * 13, 5.2), (2.6, 2.6, 2.3), ("verdure", "piment", "ail")[i % 3], sub=2))
    fl = []
    for s in (1, -1):                                                                # chandeliers et verres
        for y, h in ((-20, 20), (18, 19), (56, 18)):
            c = np.array((s * 23.0, y, 2.0))
            o.append(place(lathe([(.1, 0), (4.6, .3), (4.4, 1.4), (1.2, 2.4), (1.0, 6), (2.0, 7), (1.0, 8), (1.4, 10), (3.4, 11), (3.4, 12), (.1, 12)], 24, M["or_"], "bougeoir"), tuple(c)))
            o.append(tu([c + (0, 0, 12), c + (0, 0, 12 + h * .7)], [1.7, 1.6], 12, "ail"))
            fl.append(c + np.array((0, 0, 12 + h * .7 + 2.4)))
            point(tuple(fl[-1] + (0, -2, 1)), (1, .60, .20), 16, 3)
        for y in (-34, 2, 36):
            c = np.array((s * 15.5, y, 2.4))
            o.append(place(lathe([(.1, 0), (3.0, .3), (.7, 1.2), (.6, 5), (2.8, 7), (3.6, 10.5), (3.3, 13.5), (3.0, 13.4), (3.2, 10.6), (.1, 8.5)], 20, M["or_"], "coupe"), tuple(c)))
    vue(44, 46, 27, 0, (0, -8, 9))
    lumiere((1, .86, .66), 1.9, (.55, .28, 1), 11, (.45, .35, 1), 10, (.10, .08, .16))
    im = photo(o)
    T = Toile()
    fond(T, (.012, .005, .036), (.062, .026, .165), (.55, .26, 1.10), (0, .3), 1.3, .9, 6, "rayons")
    c0 = (0, -.10)
    r = np.hypot((X - c0[0]) / .98, (Y - c0[1]) / 1.04)                                 # la voute qui garde les convives
    T.ajoute(.30 * sstep(1.0, .75, r) * (.6 + .4 * bruit(X * 3, Y * 3, 3, 4)), (.80, .50, .20))
    sujet(T, im, (1.2, .6, 2.6), (1.2, .7, 2.8), 1.35, .9, 1.35)
    T.ajoute(1.05 * np.exp(-((r - .97) / .030) ** 2) + .45 * np.exp(-((r - .93) / .09) ** 2) * (r < .97), (1.5, 1.05, .35))
    for q in fl:
        x, y = proj([tuple(q)])[0]
        k = .8 + .2 * (q[1] < 0)
        halo(T, (x, y), .17 * k, (2.2, 1.2, .35), .9, 1.5)
        feu(T, [([(x, y - .02), (x - .01, y + .05 * k), (x + .005, y + .13 * k)], [.024 * k, .028 * k, .002])], FEU, int(q[1]) + 60, .01, 1.2, 3.0, .5, .6)
    poussieres(T, 30, (0, .2), 1.0, (2.4, 1.6, .6), 5)
    fini(T, "p82_3")


def poutre_(P, w, e, mat):
    q = C_.poutre(P, [w, w], [e], mat, (0, 0, 1), 3, 10, 10, 22)
    return C_.tailler(q, 7.0, .5, 16)


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 82)
