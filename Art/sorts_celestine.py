"""Les cinq icones de sorts de Celestine (256 x 256).

P Butinage   0 Essaim   1 Miel   2 Cire   3 Reine
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_celestine:P 0 1 2 3'   puis   'sorts_celestine:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_celestine as C_
from sorts_lot80 import *

HEX = [(math.cos(a), math.sin(a)) for a in np.arange(6) * PI / 3 + PI / 6]


def depart():
    scene(C_)
    gemme("ambre", (.30, .085, .004), (1.0, .46, .030), (1, .90, .42), 1.5, .05, .06, .55)
    gemme("oeil_i", (.030, .010, .010), (.22, .070, .030), (.9, .62, .30), .8, .05, .05, .3)
    mk("noir_", (.040, .022, .018), .42, lo=.5, hi=2.4, edge=1.8, scale=.05, ao=6)
    mk("or_", (.86, .48, .080), .22, 1.0, lo=.45, hi=1.8, edge=2.0, scale=.05, ao=8, bump=.06, cavity=.9)
    mk("aile_i", (.70, .52, .29), .32, emis=.10, lo=.7, hi=1.25, edge=0, ao=3, cavity=.2)
    mk("nerv", (.55, .26, .05), .4, lo=.6, hi=1.5, edge=0)
    mk("cire_i", (.72, .44, .150), .34, lo=.55, hi=1.5, edge=1.5, scale=.07, ao=9, bump=.12, cavity=.85)


def bestiole(c, d, n, s=1.0, ouv=.5, reine=False, seed=1, aile_=1.0):
    """Une abeille detaillee : ventre raye, corselet de fourrure, gros yeux, ailes nervurees. d = vers l'avant, n = le dos."""
    c, d, n = np.asarray(c, float), C_.unit(d), C_.unit(n)
    n = C_.unit(n - d * (n @ d))
    l = np.cross(d, n)
    E = lambda x, y, z: c + (l * x + d * y + n * z) * s
    g = np.random.default_rng(seed)
    o = []
    Lg = 26.0 if reine else 19.0
    na = 8 if reine else 7
    for i in range(na):                                                            # anneaux du ventre
        t0, t1 = i / na, (i + 1) / na
        ax = lambda t: E(0, -5.5 - Lg * t, -1.0 - 5.0 * t ** 1.6)
        r = lambda t: (7.4 if not reine else 7.0) * math.sin(PI * min(1, .20 + .80 * t)) ** .62 * (1 - .25 * t) + .3
        T = np.linspace(0, 1, 7)
        P = np.array([ax(t0 + (t1 - t0) * q) for q in T])
        R = np.array([r(t0 + (t1 - t0) * q) * (1 + .055 * math.sin(PI * q)) for q in T]) * s
        o.append(tu(P, R, 22, "ambre" if i % 2 == 0 else "noir_"))
    p = E(0, -5.5 - Lg, -6.0)
    if not reine:
        o.append(tu([p, p - d * 4.5 * s - n * 1.5 * s], [1.1 * s, .05], 8, "noir_"))
    o.append(H.blob((0, 0, 0), (6.6 * s,) * 3, "noir_", sub=4))
    setV(o[-1], getV(o[-1]) * (1, 1, 1) + E(0, .5, .8))
    o.append(H.blob(tuple(E(0, 9.6, -.6)), (4.9 * s,) * 3, "noir_", sub=4))
    for w in (1, -1):
        q = H.blob((0, 0, 0), (2.5 * s, 2.5 * s, 3.7 * s), "oeil_i", sub=4)
        setV(q, getV(q) @ np.stack([l, d, n]) + E(3.4 * w, 10.4, .3))
        o.append(q)
        o.append(tu([E(1.2 * w, 13.0, 2.4), E(2.6 * w, 16.0, 6.0), E(5.4 * w, 19.6, 6.4), E(7.4 * w, 22.4, 4.4)], [.75 * s, .62 * s, .7 * s, .55 * s], 7, "noir_", 14))
        o.append(tu([E(1.3 * w, 13.6, -2.6), E(1.0 * w, 16.4, -3.6)], [1.0 * s, .35 * s], 6, "nerv", 6))
        for y0, y1, z1 in ((3.0, 9.0, -13.0), (.0, .5, -15.0), (-3.0, -8.5, -14.0)):
            o.append(tu([E(4.0 * w, y0, -3.6), E(9.0 * w, (y0 + y1) / 2, -4.6), E(10.6 * w, y1, z1 * .72), E(9.4 * w, y1 * 1.2, z1)], [1.0 * s, .95 * s, .75 * s, .35 * s], 7, "noir_", 14))
        for (a, b, r_) in (((2.6, 1.6, 5.4), (30.0, -7.0 - 6 * (1 - ouv), 6 + 18 * ouv), 7.4), ((2.4, -1.6, 4.8), (21.0, -16.0 - 4 * (1 - ouv), 4 + 11 * ouv), 5.4)):
            A, B_ = E(a[0] * w, a[1], a[2]), E(b[0] * w * aile_, b[1], b[2])
            t = B_ - A
            L_ = np.linalg.norm(t)
            t = t / L_
            e = C_.unit(np.cross(t, n)) * w
            e = e if e @ d > 0 else -e
            U = np.linspace(0, 1, 15)
            f = r_ * s * np.sin(PI * U ** .62) ** .75
            bord = np.vstack([[A + t * L_ * u + e * f_ * .80 for u, f_ in zip(U, f)], [A + t * L_ * u - e * f_ * 1.05 for u, f_ in zip(U[::-1][1:-1], f[::-1][1:-1])]])
            m = len(bord)
            C0 = A + t * L_ * .5
            q = mesh("aile", np.vstack([bord, [C0 + n * .6 * s]]), [(i, (i + 1) % m, m) for i in range(m)], M["aile_i"])
            apply_mod(q, "SOLIDIFY", thickness=.28 * s)
            o.append(q)
            o.append(tu(np.vstack([bord, bord[:1]]), .38 * s, 5, "nerv"))
            for k_ in (-.55, 0, .50):
                for h in (.35, -.35):
                    o.append(tu([A + n * h * s, A + t * L_ * .45 + e * r_ * s * k_ * .75 + n * (h + .5 * np.sign(h)) * s, A + t * L_ * .92 + e * r_ * s * k_ * .5 + n * h * s], .26 * s, 4, "nerv", 9))
    K = []
    for i in range(420 if s > .8 else 200):                                        # fourrure du corselet et du front
        v = C_.unit(g.normal(size=3))
        tete = i % 5 == 0
        p = E(0, 9.6, -.6) + v * 4.7 * s if tete else E(0, .5, .8) + v * 6.3 * s
        if tete and (abs(v @ l) > .55 or v @ d > .75):
            continue
        a = C_.unit(v + .35 * -d + g.normal(0, .25, 3))
        h = g.uniform(1.8, 3.4) * s * (.6 if tete else 1)
        co = np.array((.62, .30, .045)) * g.uniform(.6, 1.3)
        if reine:
            co = np.array((.86, .74, .55)) * g.uniform(.6, 1.15)
        K.append(([p - v * .3 * s, p + a * h * .35, p + a * h * .7, p + a * h], .34 * s, co * .7, co * 1.5, C_.unit(np.cross(a, d) + .01)))
    o.append(C_.poils(K))
    return o


def p():
    """Butinage : une piece d'or toute coulante de miel."""
    depart()
    o = [place(lathe([(.05, -4), (30, -4), (32.6, -3.2), (33.4, 0), (32.6, 3.2), (30, 4), (28.2, 2.2), (.05, 2.2)], 72, M["or_"], "piece"), (0, 0, 0), (90, 0, 0))]
    a = np.linspace(0, TAU_, 49)
    for i in range(36):                                                            # cannelures
        b = i * TAU_ / 36
        o.append(tu([(math.cos(b) * 33.2, -2.6, math.sin(b) * 33.2), (math.cos(b) * 33.2, 2.6, math.sin(b) * 33.2)], .8, 6, "or_"))
    o.append(relief([(x * 23, z * 23) for x, z in HEX], 2.6, "or_", .9))
    o.append(tu(np.array([(x * 23.5, -4.0, z * 23.5) for x, z in HEX + HEX[:1]]), 1.3, 7, "or_", None, False))
    b = [relief([(math.cos(t) * 5.6, math.sin(t) * 9.0 - 5) for t in np.linspace(0, TAU_, 25)[:-1]], 3.4, "or_", 1.0, rond=True), relief([(math.cos(t) * 5.0, math.sin(t) * 4.6 + 8) for t in np.linspace(0, TAU_, 21)[:-1]], 3.4, "or_", 1.0, rond=True)]
    for w in (1, -1):
        b.append(relief([(w * (4 + 12 * u), 9 + 6 * u + v * 4.6 * math.sin(PI * u ** .7)) for u, v in [(q, 1) for q in np.linspace(0, 1, 9)] + [(q, -1) for q in np.linspace(1, 0, 9)[1:-1]]][::w], 2.2, "or_", .9))
    pose(b, (0, -4.0, 0))
    o += b
    for z in (-1, -5.5, -10):
        o.append(tu([(-5, -8.6, z + .5), (0, -9.6, z), (5, -8.6, z + .5)], [.4, .9, .4], 6, "noir_"))
    m = []                                                                          # le miel : une nappe sur la tranche, trois coulures
    g = np.random.default_rng(5)
    v = Vol((-40, -16, -52), (40, 12, 42), .8)
    v.D = np.full(v.n, 9., np.float32)
    A_ = np.radians(np.linspace(28, 152, 13))
    v.add(limb([(math.cos(t) * 32.5, 0, math.sin(t) * 32.5) for t in A_], [2.5, 4.6, 5.6, 6.2, 6.6, 6.8, 6.8, 6.8, 6.6, 6.2, 5.6, 4.6, 2.5]), 2)
    for x, z0, z1, r in ((-17, 26, -4, 3.0), (-6, 31, 13, 2.6), (8, 31, -22, 3.4), (20, 24, 6, 2.8), (27, 17, -6, 2.4)):
        v.add(limb([(x, -4.4, z0), (x, -6.0, (z0 + z1) / 2), (x, -6.0, z1)], [r * 1.2, r * .75, r * 1.25]), 3.5)
    m.append(v.mesh(v.D, M["ambre"], 26000))
    pose(o + m, (0, 0, 3), (0, 12, 18), 1.05)
    vue(54, 32)
    lumiere((1, .96, .88), 2.7, (.35, .60, 1), 8, (1, .82, .40), 9, (.10, .12, .20))
    im = photo(o + m)
    T = Toile()
    fond(T, (.004, .014, .042), (.022, .090, .230), (.20, .50, 1.05), (0, .05), 1.3, .85, 4, "rayons")
    rayons(T, (0, 0), (.9, 1.6, 2.6), 1.0, 5, 6, 1.2)
    halo(T, (0, 0), .80, (.95, .75, .30), .55, 2.0)
    sujet(T, im, (1.2, 1.8, 2.8), (3.0, 2.3, 1.0), 1.25, .9, 1.35)
    eclat_(T, (.36, .52), .20, (2.8, 2.4, 1.4), .9, (45, 135, 225, 315), .30)
    poussieres(T, 26, (0, 0), 1.2, (2.6, 1.9, .5), 6)
    fini(T, "p81_P")


def a0():
    """Essaim : elles arrivent toutes en ligne, et la premiere a l'air decidee."""
    depart()
    o = bestiole((11, -6, 5), (.86, -.42, .26), (-.25, -.30, .9), 1.30, .75, seed=2)
    f = bestiole((-32, 26, 22), (.9, -.3, .2), (-.2, -.3, .9), .72, .3, seed=3) + bestiole((-26, 10, -30), (.9, -.3, .3), (-.3, -.3, .9), .80, .9, seed=4) + bestiole((30, 34, 38), (.9, -.2, .2), (-.2, -.4, .9), .52, .6, seed=5) + bestiole((-52, 40, -6), (.9, -.2, .3), (-.2, -.4, .9), .50, .8, seed=6)
    vue(54, 32, 4, 0)
    lumiere((1, .93, .80), 2.9, (1, .30, .05), 11, (1, .55, .12), 9, (.15, .09, .07))
    im, ib = photo(o), photo(f)
    T = Toile()
    u, n = u_(17), u_(107)
    fond(T, (.030, .006, .003), (.170, .030, .008), (1.10, .24, .030), (.35, .1), 1.4, .9, 7, (17,))
    g = np.random.default_rng(3)
    L = []
    for i in range(13):
        w = n * g.uniform(-.75, .75)
        q = w + u * g.uniform(-.2, .7)
        L.append(([q, q - u * .5 + n * g.normal() * .04, q - u * 1.0, q - u * 1.8], [.006, .035, .045, .01]))
    feu(T, L, ORANGE, 4, .04, .85, 2.0, .35, .4, .8)
    sujet(T, ib, (2.6, .9, .2), (2.8, 1.4, .4), 1.15, .8, 1.2)
    sujet(T, im, (2.8, 1.0, .2), (3.0, 1.8, .6), 1.45, .95, 1.35)
    etincelles(T, 34, (0, 0), 1.2, ORANGE, 6, 197, .3, .0055, .12, 2.0)
    fini(T, "p81_0")


def a1():
    """Miel : la cuillere, le fil d'ambre, et la goutte qui prend la forme d'un coeur."""
    depart()
    o = []
    for i, r in enumerate((6.5, 10.5, 13.2, 14.4, 14.4, 13.2, 10.5, 6.5)):              # la cuillere a miel, axe Z
        z = -14 + 4.1 * i
        o.append(lathe([(3.0, z - 1.6), (r - 1.0, z - 1.5), (r, z - .6), (r, z + .6), (r - 1.0, z + 1.5), (3.0, z + 1.6)], 30, M["bois_"], "disque"))
    o.append(tu([(0, 0, -16), (0, 0, 20), (0, 0, 74)], [3.6, 3.6, 3.0], 12, "bois_", 20))
    o.append(lathe([(3.1, 44), (4.4, 45), (4.4, 47), (3.1, 48)], 16, M["or_"], "bague"))
    pose(o, (0, 0, 0), (0, 40, 0))
    pose(o, (-8, 6, 24))
    v = Vol((-40, -22, -46), (30, 30, 52), .75)
    v.D = np.full(v.n, 9., np.float32)
    d = np.array((math.sin(math.radians(40)), 0, math.cos(math.radians(40))))
    c = np.array((-8, 6, 24.))
    v.add(limb([tuple(c - d * 13), tuple(c - d * 4), tuple(c + d * 7)], [9.0, 13.2, 11.0]), 3)
    for x, z in ((-20, 6), (-4, 8), (6, 18)):
        v.add(limb([(x, -2, z + 12), (x, -4, z), (x + .5, -4, z - 9)], [4.4, 2.6, 3.1]), 4)
    v.add(limb([(-14, 2, 12), (-10, 0, -2), (-6, -2, -14)], [5.5, 2.0, 1.7]), 5)
    m = [v.mesh(v.D, M["ambre"], 30000)]
    H2 = I.coeur_2d(1.32, 60)
    co = relief([(x, z) for x, z in H2], 9.5, "ambre", 1.0, .7, True, 16000)
    pose([co], (-5, -5, -32), (0, -8, 0), 1.0)
    vue(54, 32)
    lumiere((1, .96, .84), 2.8, (.35, 1, .45), 8, (1, .85, .40), 9, (.08, .14, .09))
    point((-5, -30, -20), (1, .62, .15), 12, 6)
    pose(o + m + [co], (1, 0, 6), (0, 0, 0), .95)
    im = photo(o + m + [co])
    T = Toile()
    fond(T, (.004, .020, .010), (.022, .105, .045), (.22, .85, .30), (0, -.2), 1.3, .85, 6)
    halo(T, (-.08, -.55), .75, (.60, 1.3, .35), .8, 1.9)
    for R, k in ((.42, 1.0), (.62, .7), (.84, .45)):
        anneau(T, (-.08, -.72), R, .045, (.55, 1, .45), .42, k, 3, .4)
    sujet(T, im, (.9, 2.4, 1.0), (3.0, 2.4, .9), 1.30, .9, 1.3)
    halo(T, proj([(-5, -16, -30)])[0], .30, (2.4, 1.5, .4), .55, 1.6)
    poussieres(T, 34, (-.05, -.2), 1.1, (1.2, 2.6, 1.0), 8)
    fini(T, "p81_1")


def a2():
    """Cire : sept alveoles se referment en bouclier."""
    depart()
    o = []
    g = np.random.default_rng(8)
    R = 17.0
    C = [(0, 0)] + [(math.cos(a) * R * 1.78, math.sin(a) * R * 1.78) for a in np.arange(6) * PI / 3]
    for i, (x, z) in enumerate(C):
        y = .0055 * (x * x + z * z)
        ti = (z * -.34, 0, x * .34) if i else (0, 0, 0)
        q = [relief([(a * R * .98, b * R * .98) for a, b in HEX], 5.0, "cire_i", .75, .6, False, 9000, 1.5, .25)]
        q.append(tu(np.array([(a * R * .80, -5.9, b * R * .80) for a, b in HEX + HEX[:1]]), .95, 7, "ambre", None, False))
        k = [relief([(a * R * .56, b * R * .56) for a, b in HEX], 4.0, "ambre", .8, .6, True)]
        pose(k, (0, -3.4, 0))
        q += k
        if i == 5:
            pose(q, (0, 0, 0), (0, g.uniform(-3, 3), 0), .94)
        pose(q, (0, 0, 0), (ti[0] * -1.0, 0, ti[2]))
        o += pose(q, (x, y, z))
    pose(o, (0, 0, 0), (0, 4, -14), 1.0)
    vue(55, 32, 2, 0)
    lumiere((1, .95, .86), 1.9, (1, .72, .30), 7, (.55, .80, 1), 9, (.10, .10, .12))
    im = photo(o)
    T = Toile()
    fond(T, (.020, .008, .012), (.120, .045, .040), (.70, .30, .14), (0, 0), 1.2, .9, 5, "spirale")
    halo(T, (0, 0), .95, (1.0, .55, .18), .6, 2.2)
    anneau(T, (0, 0), .97, .055, (1, .90, .62), 1.0, 1.1, 4, .4)
    sujet(T, im, (2.6, 1.7, .6), (1.6, 2.2, 2.9), 1.12, .95, 1.4)
    halo(T, (0, 0), .20, (2.4, 1.4, .3), .30, 1.6)
    for a, l, s in ((38, .55, 1), (205, .5, 2), (300, .45, 3)):                        # les coups glissent dessus
        c = u_(a) * .90
        eclat_(T, c, .16, (2.4, 2.2, 1.7), .9, (a + 90, a - 90, a), .36)
        etincelles(T, 12, tuple(c), .45, JAUNE, s, a, .7, .006, .10, 2.4)
    fini(T, "p81_2")


def a3():
    """Reine : elle se pose, couronnee, et tout le monde recule."""
    depart()
    o = bestiole((0, 0, -4), (0, -.50, .60), (0, -.90, .62), 1.50, .20, True, 7, 1.08)
    pose(o, (0, 0, 4), (0, 0, 0), 1.0)
    P = np.concatenate([getV(q) for q in o])
    haut = np.array((0, P[:, 1].min(), 0))
    t = np.array((0, -.5, .6)) / math.hypot(.5, .6)
    n = np.array((0, -.9, .62)) / math.hypot(.9, .62)
    c = np.array((0, 0, 0.)) + t * 10.5 * 1.5 + n * 5.4 * 1.5
    k = [lathe([(5.4, -1.5), (6.4, -1.4), (6.8, 1.2), (5.8, 1.4)], 28, M["or_"], "cour", cap=False), tu(np.stack([np.cos(np.linspace(0, TAU_, 33)) * 6.6, np.sin(np.linspace(0, TAU_, 33)) * 6.6, 0 * np.linspace(0, 1, 33) - 1.4], 1), .8, 7, "or_")]
    for i in range(7):
        a = i * TAU_ / 7 - PI / 2
        e = np.array((math.cos(a), math.sin(a), 0))
        k.append(tu([e * 6.4 + (0, 0, .5), e * 7.4 + (0, 0, 5.0), e * 8.4 + (0, 0, 10.0)], [2.3, 1.7, .25], 6, "or_", 9, False))
        k.append(H.blob(tuple(e * 8.6 + (0, 0, 10.6)), (1.25,) * 3, "ambre", sub=3))
    pose(k, (0, 0, 0), (14, 0, 0), 1.35)
    pose(k, tuple(c + np.array((0, -2, 7))))
    vue(56, 32, 0, 0, (0, 0, 4))
    lumiere((1, .92, .96), 2.7, (1, .20, .75), 11, (1, .70, .25), 9, (.13, .07, .15))
    im = photo(o + k)
    T = Toile()
    fond(T, (.020, .003, .020), (.120, .014, .100), (.85, .10, .60), (0, .0), 1.4, .95, 4, "rayons")
    rayons(T, (0, .1), (2.4, .7, 1.8), 1.4, 5, 5, 1.3)
    for R, k_ in ((.92, 1.3), (.70, .8)):
        anneau(T, (0, 0), R, .06, (1, .35, .80), 1.0, k_, 4, .4)
    halo(T, (0, .05), .70, (1.6, .55, .90), .7, 1.9)
    sujet(T, im, (2.8, .9, 2.2), (3.0, 1.9, .7), 1.45, .9, 1.35)
    halo(T, proj([tuple(c + np.array((0, -4, 18)))])[0], .26, (2.6, 1.8, .6), .7, 1.6)
    etincelles(T, 44, (0, 0), 1.3, JAUNE, 6, None, .5, .0055, .07, 2.2, .5)
    fini(T, "p81_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 81)
