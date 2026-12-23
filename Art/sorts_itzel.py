"""Les cinq icones de sorts d'Itzel (256 x 256), dans la peinture de icones.py.

P Danse du jaguar   0 Trois piqures   1 Souffle de plumes   2 Plongeon   3 Cercle du soleil
Lancer : pool.ps1 -Max 2 'sorts_itzel:P 0 1 2 3'   puis   'sorts_itzel:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_itzel as HI
from sorts_hilda import *

JADE_ = [(0, (.004, .030, .018)), (.28, (.015, .19, .085)), (.56, (.10, .95, .45)), (.82, (.75, 2.0, 1.15)), (1, (1.9, 2.8, 2.1))]
OR_ = [(0, (.030, .012, .002)), (.28, (.24, .10, .010)), (.56, (.95, .48, .06)), (.82, (2.0, 1.25, .30)), (1, (2.9, 2.3, 1.1))]
FOND_I = ((.004, .012, .010), (.014, .058, .044), (.05, .42, .24))


def depart():
    base()
    HI.matieres_itzel()
    gemme("jade_i", (.006, .10, .055), (.04, .62, .30), (.72, 1, .82), 1.3, .06, .12, .7)
    mk("or_i", (.50, .285, .070), .28, 1.0, lo=.45, hi=1.8, edge=1.9, scale=.05, ao=9, bump=.08, cavity=.95)
    mk("obs_i", (.020, .028, .032), .16, .5, lo=.5, hi=2.8, edge=2.4, scale=.05, ao=9, bump=.10, cavity=.9)
    roche("roc_i", (.110, .098, .080))


def lumiere_jungle(k=1.0):
    lumiere((1, .95, .80), 2.8 * k, (.15, 1, .55), 9, (1, .78, .30), 8, (.085, .115, .095))


def fer_de_lance(zmin=58):
    """Le bout de la lance : gueule d'or, longue lame d'obsidienne, collerette de plumes. Pointe vers +X."""
    L = [q for q in HI.lance_serpent() if getV(q)[:, 2].max() > zmin and getV(q)[:, 2].min() > -30]
    return au_plan(L)


def p():
    """Danse du jaguar : la tete du jaguar rugit, une griffure de jade devant."""
    depart()
    mk("pelage_i", (.470, .205, .040), .55, lo=.45, hi=1.7, edge=1.3, scale=.06, ao=12, bump=.25, bump_scale=.6, cavity=.95)
    mk("creme_i", (.560, .470, .330), .6, lo=.5, hi=1.4, edge=1.2, scale=.08, ao=9, bump=.2, cavity=.9)
    mk("gueule_i", (.150, .020, .030), .4, lo=.4, hi=1.8, edge=1.0, scale=.08, ao=9)
    v = Vol((-48, -46, -48), (48, 30, 48), .72)
    w = v.new()
    w.add(ell((0, 4, 9), (27.5, 26, 24)))
    w.add(ell((0, -14, -1), (17, 17, 13)), 9)                                      # museau
    w.add(mir(ell((8.2, -24, -5.5), (8.6, 8.5, 7.4))), 3.0)                         # babines
    w.add(mir(ell((20, -3, -4), (12, 14, 13))), 8)                                 # joues
    w.add(mir(limb([(5, -21, 13), (13, -21, 17.5), (23, -13, 18)], [3.6, 4.6, 2.6])), 3.5)      # arcades en colere
    w.add(limb([(0, -30, -.5), (0, -24, 7), (0, -20, 16), (0, -10, 28)], [5.2, 5.0, 5.5, 5.0], 24), 4.5)      # nez
    w.add(ell((0, -8, -26), (17, 17, 9)), 5)                                       # machoire ouverte
    w.add(mir(limb([(21, 0, -6), (18, -3, -17), (13, -9, -27)], [10, 9, 7], 20)), 5)      # muscles de la machoire
    w.add(ell((0, -19, -28), (10, 9, 5.5)), 4)
    for s in (1, -1):
        w.add(ell((s * 22.5, 9, 30), (8.6, 5.0, 9.4), rot(0, s * 26, 0)), 5)
    w.sub(mir(ell((23.0, 3.8, 31), (5.2, 4.6, 6.0), rot(0, 26, 0))), 2)
    w.sub(mir(ell((12.0, -25.5, 10.0), (6.0, 5.4, 4.0), rot(0, -16, 0))), 1.8)
    w.sub(mir(ell((3.6, -36.5, .4), (1.9, 3.0, 1.4))), 1.0)
    G = ell((0, -25, -17.5), (12.5, 19, 8.6))
    w.sub(G, 2.0)
    creme = v.full(ell((0, -30, -18), (16.5, 19, 15.0)))                          # menton et babines clairs
    corps_ = np.maximum(w.D, -creme)
    o = [v.mesh(corps_.astype(np.float32), M["pelage_i"], 70000), v.mesh(np.maximum(w.D, creme - .05).astype(np.float32), M["creme_i"], 30000)]
    o.append(H.blob((0, -14, -17.5), (13.5, 14, 9.5), "gueule_i", sub=4))
    o.append(tu([(0, -12, -23), (0, -24, -23.5), (0, -31, -21.5)], [6.5, 6.2, 2.0], 12, "sang_l", 18) if "sang_l" in M else H.blob((0, -21, -22.5), (6.6, 11, 2.6), "gueule_i", sub=4))
    mk("nez_i", (.090, .030, .032), .3, lo=.5, hi=2, edge=1.2, scale=.08, ao=6)
    o.append(H.blob((0, -34.0, 1.4), (5.4, 3.4, 3.4), "nez_i", sub=4))
    for s in (1, -1):
        o += [tu([(s * 7.6, -30, -10), (s * 8.0, -32.5, -17), (s * 6.8, -31.0, -24.5)], [3.0, 2.4, .2], 9, "nacre", 16), tu([(s * 6.6, -27, -27), (s * 7.0, -29.5, -21), (s * 6.4, -28.5, -15.5)], [2.5, 1.9, .2], 9, "nacre", 16)]
        o += [tu([(s * x, -31.5, -10.5), (s * x, -32, -14)], [1.3, .5], 7, "nacre") for x in (1.4, 4.0)]
        o.append(H.blob((s * 12.0, -22.0, 9.3), (4.9, 3.6, 3.1), "jade_i", sub=4))
        o.append(tu([(s * 11.8, -25.8, 12.6), (s * 11.8, -26.4, 9.6), (s * 11.8, -25.6, 6.6)], [.2, 1.0, .2], 6, "obs_i", 12))
        for z in (-2.5, -6.0, -9.0):                                               # points des moustaches
            o.append(H.blob((s * (12 + (z + 6) * .2), -31.3 + abs(z + 6) * .2, z), (.8, .6, .8), "obs_i", sub=2))
    g = np.random.default_rng(3)                                                  # robe : rosettes noires, un cran au-dessus du poil
    R_ = np.full(v.n, 99.0, np.float32)
    for x, z, r_ in ((8.5, 27, 2.7), (16.5, 25, 3.0), (5.0, 33, 2.4), (13.5, 32.5, 2.6), (24, 16, 3.0), (27.5, 8, 3.1), (22, 0.5, 2.9), (28, -2.5, 3.1), (21.5, -8.5, 2.9), (26.5, -13, 2.8), (17.5, 17.8, 1.7), (20.5, -17.5, 2.6), (31, 3.5, 2.6)):
        for s in (1, -1):
            dx, dz = v.X - s * x - g.uniform(-.8, .8), (v.Z - z - g.uniform(-.8, .8)) / .85
            an = np.arctan2(dz, dx)
            R_ = np.minimum(R_, np.maximum(np.abs(np.hypot(dx, dz) - r_) - 1.0 - .25 * np.sin(an * 3 + x), .9 - np.abs(np.arctan2(np.sin(an - x), np.cos(an - x))) * r_))
    for x, z, a_ in ((14, -1.5, .3), (15.5, -6, .1), (3.4, 22, 1.2), (8.5, 21.5, .9), (11, -29, .4), (17, -24, .5)):      # traits du visage
        for s in (1, -1):
            dx, dz = (v.X - s * x) * s, v.Z - z
            R_ = np.minimum(R_, np.hypot(np.maximum(np.abs(dx * math.cos(a_) + dz * math.sin(a_)) - 2.0, 0), dz * math.cos(a_) - dx * math.sin(a_)) - .85)
    o.append(v.mesh(np.maximum(np.maximum(w.D - .45, R_), v.Y - 9).astype(np.float32), M["obs_i"], 40000))
    # Collier : un croissant d'or et de jade au front
    q = [tu([(-13, -21.5, 25), (0, -25.5, 20.5), (13, -21.5, 25)], [.5, 2.0, .5], 8, "or_i", 20), H.blob((0, -26.5, 24.5), (3.6, 2.6, 4.6), "jade_i", sub=4)]
    pose(o + q, (0, 0, 0), (0, 0, 16), 1.13)
    vue(54, 34, 0, 0, (1, 0, 1.5))
    lumiere_jungle()
    im = photo(montre_seule(o + q))
    T = Toile()
    fond(T, *FOND_I, (0, .1), 1.2, .9, 4, "spirale", 1.4)
    halo(T, (0, .1), .72, (.10, .85, .42), .55)
    sujet(T, im, (.5, 2.4, 1.2), (2.4, 1.6, .5), 1.10, .85, 1.2)
    c = proj(np.array([(s * 12.0 * 1.13, -28 * 1.13, 9.6 * 1.13) for s in (1, -1)]) @ rot(0, 0, 16).T)
    for q in c:
        halo(T, q, .13, (.35, 1.9, .9), .45, 1.6)
    for i, (x, w_) in enumerate(((-.42, .040), (-.10, .052), (.24, .040))):          # griffure
        q, t, _ = trait([(x + .50, .88), (x + .20, .05), (x - .24, -.86)], [.004, w_, .003], 26)
        T.ajoute(flou(np.clip(q, 0, 1), 8) * .6, (.12, 1.1, .55))
        T.couvre(rampe(np.clip(q * 1.15, 0, 1), JADE_), sstep(0, .30, q) * .92)
    etincelles(T, 44, (0, 0), 1.25, OR_, 5, 100, .9, .0055, .05, 2.0)
    fini(T, "p23_P")


def a0():
    """Trois piqures : trois pointes d'obsidienne en eventail, la derniere transperce."""
    depart()
    ims = []
    for ang, s, dx, dz in ((68, .92, -20, 6), (10, .92, 6, -22), (39, 1.28, 2, 2)):
        L = autour(montre_seule(fer_de_lance(66)), (112, 0, 0), (0, 0, 0), s)
        autour(L, (0, 0, 0), (24, 0, 0), 1.0)
        autour(L, (0, 0, 0), (0, -ang, 0), 1.0, (dx, 0, dz))
        vue(55, 32)
        lumiere_jungle()
        ims.append((photo(L), ang, proj([A3(dx, 0, dz) + A3(math.cos(math.radians(ang)), 0, math.sin(math.radians(ang))) * 45 * s])[0], s))
    T = Toile()
    fond(T, *FOND_I, (.35, .3), 1.2, .95, 6, (39,))
    for im, ang, c, s in ims:
        u = A3(math.cos(math.radians(ang)), math.sin(math.radians(ang)))
        n = A3(-u[1], u[0])
        gros = s > 1
        L = [([c + n * e * .8, c - u * .5 + n * e, c - u * 1.2 + n * e * 1.4, c - u * 1.9 + n * e], [.02, .05, .06, .02]) for e in ((-.10, .10) if not gros else (-.14, 0, .14))]
        feu(T, L, JADE_, int(ang), .05, .8, 2.0, .4, .5, .75)
        if gros:
            halo(T, c, .34, (.35, 1.9, .95), .8, 1.6)
        sujet(T, im, (.5, 2.4, 1.2), (2.4, 1.6, .5), 1.15 if gros else .85, .9, 1.2)
        g = np.random.default_rng(int(ang))
        halo(T, c, .13 if gros else .08, (2.0, 2.9, 2.2), 1.2 if gros else .8, 1.5)
        for i in range(12 if gros else 7):
            a = math.radians(ang + g.uniform(-100, 100))
            w = A3(math.cos(a), math.sin(a))
            k, _, _ = trait([c + w * .03, c + w * g.uniform(.15, .46) * (1 if gros else .6)], [.018 * s, .001], 3)
            T.ajoute(np.clip(k, 0, 1) ** .7 * .9, (.9, 2.4, 1.4))
    etincelles(T, 46, (.4, .4), 1.0, JADE_, 5, 39, .7, .0055, .07, 2.2)
    fini(T, "p23_0")


def a1():
    """Souffle de plumes : un tourbillon de plumes de quetzal autour de la pointe de lance."""
    depart()
    g = np.random.default_rng(12)
    L = []
    for i in range(40):                                                            # deux rubans de plumes en spirale
        t = i / 39
        a = 5.2 * PI * t + (PI if i % 2 else 0)
        r_ = 11 + 36 * t
        c = A3(math.cos(a) * r_, math.sin(a) * 12 - 6 + 8 * t, math.sin(a) * r_ * .92)
        d = A3(-math.sin(a), -.05, math.cos(a) * .92) + A3(math.cos(a), 0, math.sin(a)) * .42
        l = 15 + 21 * t
        L.append(HI.plume_(c, d, A3(math.cos(a), -.9, math.sin(a)), l * g.uniform(.85, 1.15), l * .21, HI.NUIT * 2.2, (HI.JADEC, HI.TURQ * 1.8, HI.JADE * 2.4)[i % 3], .30, seed=i, bout=(HI.TURQ * 2, HI.JADEC * 1.2, HI.OR * 1.5)[i % 3], n=12, fentes=3))
    lance_ = autour(fer_de_lance(66), (118, 0, 0), (22, 0, 0), .92)
    autour(lance_, (0, 0, 0), (0, -52, 0), 1.0, (0, 0, -1))
    vue(56, 34)
    lumiere_jungle()
    im = photo(montre_seule(L + lance_))
    T = Toile()
    fond(T, *FOND_I, (0, 0), 1.3, .95, 9, "spirale", 2.4)
    for R_, a0_, w in ((.95, 200, .16), (.95, 20, .16), (.66, 110, .12), (.66, 290, .12), (.40, 30, .08)):
        arc(T, (0, 0), R_, a0_ - 150, a0_, w, (.12, .95, .50), .93, 0, int(a0_), .8, .8, .7)
    halo(T, (0, 0), .55, (.25, 1.6, .80), .6, 1.6)
    sujet(T, im, (.5, 2.4, 1.2), (2.4, 1.7, .5), 1.18, .8, 1.15)
    etincelles(T, 50, (0, 0), 1.25, JADE_, 5, None, .5, .0055, .06, 2.0, .4)
    fini(T, "p23_1")


def a2():
    """Plongeon : le serpent a plumes pique droit sur sa proie."""
    depart()
    g = np.random.default_rng(5)
    o = HI.serpent_or(1.0)
    autour(au_plan(o), (14, 0, 0), (0, 0, 0), 1.55)                                # gueule vers +X, crane vers +Z
    P = [(-8, 0, 0), (-30, 3, 4), (-54, 6, -2), (-80, 8, 10), (-108, 10, 26)]
    C_ = spline(np.array(P, float), 40)
    v = tu(P, [8.5, 9.0, 8.0, 6.0, 1.0], 12, "obs_i", 40)
    o.append(v)
    for i in range(9):                                                             # ventre annele d'or
        k = 2 + i * 4
        d = C_[k + 1] - C_[k]
        d /= np.linalg.norm(d)
        a = np.linspace(0, TAU_, 21)
        e = np.cross(d, (0, 1, 0))
        r_ = np.interp(k, [0, 10, 20, 30, 39], [8.5, 9.0, 8.0, 6.0, 1.0]) + .3
        o.append(tu(C_[k] + np.outer(np.cos(a) * r_, e) + np.outer(np.sin(a) * r_, (0, 1, 0)), 1.0, 6, "or_i"))
    for i in range(46):                                                            # plumes couchees par la vitesse
        t = i / 45
        k = int(2 + t * 34)
        d = C_[k + 1] - C_[k]
        d /= np.linalg.norm(d)
        a = (i % 6) / 6 * TAU_ + g.uniform(-.2, .2)
        e = np.cross(d, (0, 1, 0)) * math.cos(a) + A3(0, 1, 0) * math.sin(a)
        r_ = np.interp(k, [0, 10, 20, 30, 39], [8.5, 9.0, 8.0, 6.0, 1.0])
        L_ = (32 - 10 * t) * g.uniform(.8, 1.2)
        o.append(HI.plume_(C_[k] + e * r_ * .8, d + e * .42, e, L_, 4.4, HI.NUIT * 2.0, (HI.JADEC, HI.TURQ * 1.8, HI.JADE * 2.2)[i % 3], -.12, seed=i, bout=(HI.TURQ * 2, HI.JADEC * 1.2, HI.OR * 1.4)[i % 3], n=9, fentes=2))
    for i in range(11):                                                            # collerette derriere la tete
        a = i / 11 * TAU_
        e = A3(0, math.sin(a), math.cos(a))
        o.append(HI.plume_(A3(-6, 0, 0) + e * 8, A3(-1, 0, 0) + e * .95, e, 25 + 6 * max(0, math.cos(a)), 4.6, HI.OR * .5, HI.OR * 1.3 if i % 2 else HI.JADEC, -.10, seed=80 + i, bout=HI.JADEC if i % 2 else HI.TURQ * 2, n=9))
    autour(o, (0, 0, 0), (0, 0, 14))
    autour(o, (0, 0, 0), (0, 47, 0), .92, (10, 0, -10))
    vue(56, 34)
    lumiere_jungle()
    im = photo(montre_seule(o))
    T = Toile()
    d = A3(math.cos(math.radians(-47)), math.sin(math.radians(-47)))
    fond(T, *FOND_I, (.3, -.35), 1.2, .95, 5, (-47,))
    c = d * .86
    n = A3(-d[1], d[0])
    L = [([c * .8 + n * e * .7, d * .1 + n * e * 1.4, -d * .7 + n * e * 1.9, -d * 1.6 + n * e * 1.6], [.03, .09, .08, .02]) for e in (-.32, -.16, .16, .32)]
    feu(T, L, JADE_, 4, .06, .85, 2.0, .45, .5, .8)
    for e, a, b in ((.62, -1.2, .3), (-.60, -1.2, .4), (.85, -.9, -.1), (-.86, -.8, .0)):
        q, _, _ = trait([n * e + d * a, n * e * .85 + d * b], [.002, .009, .002], 10)
        T.ajoute(np.clip(q, 0, 1) * .8, (.8, 2.2, 1.3))
    sujet(T, im, (.5, 2.4, 1.2), (2.4, 1.7, .5), 1.18, .85, 1.2)
    halo(T, c, .26, (.5, 2.0, 1.1), .6, 1.6)
    etincelles(T, 48, (0, 0), 1.3, JADE_, 5, 133, .35, .0055, .10, 2.0)
    fini(T, "p23_2")


def a3():
    """Cercle du soleil : un soleil d'or grave, l'onde de la lance repousse tout autour."""
    depart()
    v = Vol((-46, -16, -46), (46, 12, 46), .62)
    q, a = np.hypot(v.X, v.Z), np.arctan2(v.Z, v.X)
    D = np.maximum(q - 33.5, np.abs(v.Y) - 4.2)
    D = np.maximum(D, -np.maximum(np.maximum(q - 29.0, 20.5 - q), v.Y + 1.6))      # gorge entre deux anneaux
    D = np.maximum(D, -np.maximum(np.maximum(q - 17.5, 11.0 - q), v.Y + 2.0))
    v.D = np.broadcast_to(D, v.n).astype(np.float32).copy()
    for i in range(16):                                                            # rayons en gradins
        b = i * TAU_ / 16
        u = A3(math.cos(b), 0, math.sin(b))
        L_ = 45 if i % 2 == 0 else 39.5
        v.add(limb([u * 30, u * 36, u * L_], [4.6, 3.6 if i % 2 == 0 else 2.8, .3], 10, ((0, 1, 0), .8)), .4)
    for i in range(12):                                                            # glyphes dans la gorge
        b = (i + .5) * TAU_ / 12
        u, t = A3(math.cos(b), 0, math.sin(b)), A3(-math.sin(b), 0, math.cos(b))
        c = u * 24.8 + A3(0, -2.0, 0)
        if i % 3 == 0:
            v.add(ell(tuple(c), (2.6, 2.4, 2.6)), .3)
        else:
            v.add(limb([tuple(c - t * 3.2 - u * 2.2), tuple(c - t * 3.2 + u * 2.0), tuple(c + t * 1.0 + u * 2.0), tuple(c + t * 1.0 - u * .8), tuple(c + t * 3.4 - u * .8)], [1.15] * 5, 30), .3)
    o = [v.mesh(v.D, M["or_i"], 120000)]
    ja = [H.blob((0, -4.5, 0), (10.2, 6.0, 10.2), "jade_i", sub=5)]
    for i in range(8):
        b = (i + .5) * TAU_ / 8
        ja.append(H.blob((math.cos(b) * 14.3, -2.4, math.sin(b) * 14.3), (2.3, 2.0, 2.3), "jade_i", sub=3))
    for s in (1, -1):                                                              # visage du soleil sur le jade : yeux et bouche
        ja.append(tu([(s * 2.0, -10.3, 2.2), (s * 4.0, -9.9, 3.2), (s * 6.2, -8.8, 2.4)], [.3, 1.0, .3], 7, "obs_i", 12))
        ja.append(tu([(s * 1.6, -10.4, 5.0), (s * 4.4, -9.6, 6.4), (s * 7.0, -8.0, 5.2)], [.3, .75, .2], 7, "or_i", 12))
    ja += [tu([(-3.8, -9.8, -4.0), (0, -10.6, -5.2), (3.8, -9.8, -4.0)], [.3, 1.1, .3], 7, "obs_i", 14), tu([(0, -10.7, 3.6), (0, -11.8, -.6)], [.5, 1.1], 7, "or_i")]
    pose(o + ja, (0, 0, 0), (14, 0, 12), .86)
    l_ = autour(fer_de_lance(60), (112, 0, 0), (24, 0, 0), .84)
    autour(l_, (0, 0, 0), (0, 40, 0), 1.0, (26, -26, -29))
    vue(55, 34)
    lumiere_jungle(1.05)
    point((0, -40, 0), (.2, 1, .5), 8, 8)
    im = photo(montre_seule(o + ja + l_))
    T = Toile()
    fond(T, (.010, .010, .005), (.055, .042, .014), (.55, .36, .06), (0, 0), 1.2, .9, 4, "rayons")
    rayons(T, (0, 0), (2.2, 1.35, .30), 1.0, 6, 7, 1.2)
    anneau(T, (0, -.02), .93, .06, (.10, .95, .50), .96, 1.1, 5)
    sujet(T, im, (.6, 2.4, 1.2), (2.8, 1.9, .5), 1.05, .85, 1.25)
    arc(T, (0, -.02), .97, 150, -62, .20, (.12, .95, .50), .94, 0, 5, .95, 1.1, .85)
    arc(T, (0, -.02), .97, -70, -200, .15, (.12, .95, .50), .94, 0, 8, .85, 1.0, .75)
    halo(T, proj([(0, -10, 0)])[0], .20, (.5, 2.0, 1.1), .55, 1.6)
    g = np.random.default_rng(8)
    for i in range(14):                                                            # tout est repousse vers le dehors
        b = g.uniform(0, TAU_)
        u = A3(math.cos(b), math.sin(b))
        k, _, _ = trait([u * .97, u * g.uniform(1.12, 1.35)], [.016, .001], 3)
        T.ajoute(np.clip(k, 0, 1) * .9, (.8, 2.2, 1.2))
    etincelles(T, 50, (0, 0), 1.25, OR_, 5, None, .5, .0055, .06, 2.0, .5)
    fini(T, "p23_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lancer(SORTS, 23, "sorts_p23")
