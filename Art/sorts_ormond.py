"""Les cinq icones de sorts d'Ormond (256 x 256), dans la peinture de icones.py.

P Coups de maree   0 Lame de fond   1 Je suis la   2 Porte de nacre   3 Raz-de-maree
Lancer : pool.ps1 -Max 2 'sorts_ormond:P 0 1 2 3'   puis   'sorts_ormond:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_ormond as HM
from sorts_hilda import *

MER = [(0, (.003, .022, .032)), (.28, (.010, .14, .19)), (.56, (.05, .72, .78)), (.82, (.65, 1.9, 1.85)), (1, (2.0, 2.8, 2.7))]
CORAIL_ = [(0, (.03, .004, .004)), (.28, (.26, .030, .020)), (.56, (1.0, .22, .12)), (.82, (2.1, .85, .50)), (1, (2.9, 1.9, 1.4))]
FOND_M = ((.004, .011, .016), (.012, .052, .070), (.04, .38, .42))


def depart():
    base()
    HM.matieres_ormond()
    M["pierrem"] = paint("pierrem", (.080, .090, .092), (.190, .200, .185), (.360, .360, .310), .06, .80, moss=.55, edge=1.8, bump=.30, bump_scale=.3, cavity=.95, ao=8, genre=None)
    gemme("eau_i", (.004, .055, .080), (.02, .42, .48), (.60, 1, .96), 1.0, .035, .06, .8)
    gemme("perle_i", (.05, .45, .46), (.35, .95, .92), (1, 1, 1), 1.7, .06, .08, .4)
    mk("ecume_i", (.50, .70, .70), .6, lo=.45, hi=1.5, edge=1.3, scale=.10, ao=9, bump=.25, bump_scale=.6, cavity=.95)
    mk("eau_s", (.018, .250, .275), .10, lo=.22, hi=2.8, edge=2.2, scale=.045, ao=16, bump=.22, bump_scale=.35, cavity=.95)
    mk("eau_c", (.080, .520, .520), .12, lo=.35, hi=2.0, edge=2.0, scale=.05, ao=12, bump=.20, bump_scale=.4, cavity=.95)
    roche("roc_i", (.090, .105, .105))


def lumiere_mer(k=1.0):
    lumiere((1, .97, .88), 2.8 * k, (.15, .95, 1), 9, (1, .55, .38), 7, (.080, .125, .135))


def ecumes(P, r0, r1, seed, mat="ecume_i", n=3, h=.7):
    """Ecume en volume : boules fondues ensemble puis rongees, comme un chou-fleur d'eau battue."""
    g = np.random.default_rng(seed)
    C = [(A3(*q) + g.normal(size=3) * r1 * .55, g.uniform(r0, r1)) for q in P for _ in range(n)]
    Q = np.array([c for c, _ in C])
    v = Vol(Q.min(0) - r1 * 1.7, Q.max(0) + r1 * 1.7, h)
    for c, r_ in C:
        v.add(ell(tuple(c), (r_, r_, r_ * .9)), 1.4)
    D = v.D.copy()
    m = np.abs(D) < 4
    A = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1)[m]
    D[m] += 1.7 * fbm(A * .30, 3, seed) + .8 * fbm(A * .85, 2, seed + 1)
    return [v.mesh(D, M[mat], 60000)]

def rouleau(prof, y0, y1, seed=0, mat="eau_i", pas=1.0, ride=1.4):
    """Vague en volume : prof = contour (x, z) ferme, extrude de y0 a y1, stries qui suivent la montee de l'eau."""
    P = np.asarray(prof, float)
    v = Vol((P[:, 0].min() - 4, y0 - 2, P[:, 1].min() - 4), (P[:, 0].max() + 4, y1 + 2, P[:, 1].max() + 4), pas)
    d = np.broadcast_to(I.poly(v, P), v.n)
    Q = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    b = fbm(Q * (.035, .16, .035), 4, seed).reshape(v.n)
    D = np.maximum(d + ride * b * 2.0, np.abs(v.Y - (y0 + y1) / 2) - (y1 - y0) / 2 + 2.0 * b)
    return v.mesh(D.astype(np.float32), M[mat], 90000)


def goutte(c, r, d=(0, 0, 1), mat="eau_i"):
    c, d = A3(*c), A3(*d) / np.linalg.norm(d)
    return tu([c - d * r, c - d * r * .4, c + d * r * .8, c + d * r * 2.6], [r * .35, r, r * .72, .05], 12, mat, 16)


def p():
    """Coups de maree : le trident frappe, quatre perles s'allument, la derniere eclate."""
    depart()
    L = [q for q in HM.trident_maree() if getV(q)[:, 2].max() > 40 and getV(q)[:, 2].min() > 15 or getV(q)[:, 2].max() > 60]
    au_plan(L)
    autour(L, (84, 0, 0), (-26, 0, 0), 1.42)
    autour(L, (0, 0, 0), (0, -58, 0), 1.0, (-7, 0, -9))
    pe = []
    C = [A3(47 * math.cos(math.radians(a)), -12, 45 * math.sin(math.radians(a))) for a in (156, 118, 80, 36)]
    for i, c in enumerate(C):
        r_ = (6.2, 7.0, 7.8, 10.5)[i]
        pe.append(H.blob(tuple(c), (r_,) * 3, "perle_i", sub=5))
        a = np.linspace(0, TAU_, 33)
        pe.append(tu(c + np.stack([np.cos(a) * r_ * 1.28, 0 * a + .5, np.sin(a) * r_ * 1.28], 1), 1.25, 8, "bronzc"))
    vue(56, 34)
    lumiere_mer()
    im = photo(montre_seule(L + pe))
    T = Toile()
    fond(T, *FOND_M, (.2, .2), 1.2, .95, 5, "spirale", 1.8)
    arc(T, (0, -.02), .86, 205, 25, .20, (.08, .85, .85), .96, 0, 5, .9, 1.0, .85)
    arc(T, (0, -.02), .62, 20, -170, .14, (.08, .85, .85), .96, 0, 7, .65, .9, .65)
    sujet(T, im, (.6, 2.2, 2.3), (2.4, 1.1, .7), 1.15, .85, 1.2)
    for i, q in enumerate(proj(C)):
        halo(T, q, .12 + .05 * (i == 3), (.5, 2.0, 2.0), .5 + .22 * i, 1.5)
    c = proj([C[3]])[0]
    g = np.random.default_rng(2)
    for i in range(13):
        b = g.uniform(0, TAU_)
        u = A3(math.cos(b), math.sin(b))
        k, _, _ = trait([c + u * .18, c + u * g.uniform(.32, .60)], [.020, .001], 3)
        T.ajoute(np.clip(k, 0, 1) ** .7 * .95, (1.3, 2.6, 2.5))
    halo(T, c, .10, (2.4, 2.9, 2.8), .8, 1.5)
    etincelles(T, 44, c, 1.0, MER, 5, None, .5, .0055, .06, 2.2, .15)
    fini(T, "p25_P")


def a0():
    """Lame de fond : une crete d'eau file au ras du sol, tranchante comme une lame."""
    depart()
    prof = [(-62, -26), (-44, -24), (-26, -15), (-12, 2), (0, 18), (14, 27), (30, 27), (42, 18), (46, 5), (41, -4), (37, 4), (30, 11), (20, 11), (12, 3), (9, -9), (14, -20), (30, -26), (30, -36), (-62, -36)]
    P = [tuple(q) for q in lissage(np.array(prof, float), 4)]
    L = [rouleau(P, -20, 58, 3)]
    g = np.random.default_rng(1)
    E = [(x, y, z) for y in np.linspace(-20, 56, 12) for x, z in ((36, 24), (44, 14), (46, 4))]
    ec = ecumes([(x + g.normal() * 1.5, y, z + g.normal() * 1.5) for x, y, z in E], 1.5, 3.8, 2, n=2)
    ec += ecumes([(x, -21 + g.uniform(-4, 6), -31 + g.uniform(-3, 4) + 5 * (x > 8)) for x in np.linspace(-58, 62, 40)], 1.6, 4.4, 4, n=2)
    ec += [goutte((44 + g.uniform(-14, 22), g.uniform(-22, 20), 12 + g.uniform(-8, 34)), g.uniform(1.2, 2.8), (-.8, 0, .4)) for _ in range(16)]
    dl = [place(rock(80 + i, (s, s * .8, s * .5), 13, 3, .5, .9, .03, .04, M["roc_i"]), (x, y, z), (0, 0, i * 40)) for i, (x, y, z, s) in enumerate(((0, 24, -60, 170), (-34, -26, -47, 22), (22, -30, -50, 26)))]
    pose(L + ec + dl, (0, 0, 0), (0, 0, 24), 1.0)
    vue(57, 34, 12, 0, (4, 0, -4))
    lumiere_mer()
    point((14, -30, 6), (.2, .95, 1), 9, 8)
    im = photo(montre_seule(L + ec + dl))
    T = Toile()
    fond(T, *FOND_M, (.2, .1), 1.15, .95, 7, (8,))
    for y, x0, x1, w in ((.72, -1.05, .20, .020), (.52, -1.05, -.10, .032), (.30, -1.05, -.30, .026), (.88, -.8, .5, .012)):
        q, t, _ = trait([(x0, y - .06), ((x0 + x1) / 2, y), (x1, y + .02)], [w * .3, w, .002], 14)
        T.couvre(rampe(np.clip(q, 0, 1), MER), sstep(0, .3, q) * .7)
    sujet(T, im, (.6, 2.2, 2.3), (.9, 2.2, 2.2), 1.25, .85, 1.25)
    fumee(T, sstep(-.42, -.95, Y + .10 * np.sin(X * 4 + 1)) * .95, (.010, .070, .085), (.30, .95, .95), 6, 2.4, (0, 1), .85)
    q, _, _ = trait([tuple(x) for x in proj(np.array([(-58, -20, -26), (-10, -20, 3), (14, -20, 27), (36, -20, 25), (46, -20, 6)]) @ rot(0, 0, 24).T)], [.004, .012, .022, .020, .006], 30)
    T.ajoute(np.clip(q, 0, 1) * .7, (1.2, 2.4, 2.3))
    etincelles(T, 56, (.35, .1), 1.0, MER, 5, 20, .6, .006, .08, 2.2, .1)
    fini(T, "p25_0")


def a1():
    """Je suis la : la grande carapace s'abat entre l'allie et le danger."""
    depart()
    o = []
    HM.carapace(o)
    o = [q for q in o if getV(q)[:, 2].min() > 62]                                 # sans les algues pendantes
    autour(o, (0, 30, 121), (0, 0, 180), .84)                                       # dos vers nous
    autour(o, (0, 0, 0), (28, 0, 0), 1.0)
    autour(o, (0, 0, 0), (0, -28, 0), 1.0, (5, 0, 13))
    e = silhouette([([(0, 0, -8), (0, 0, 2), (0, 0, 9)], [4.4, 5.2, 5.4]), ((1.0, 0, 16.5), (4.2, 4.2, 4.8)), ([(-3, 0, 10), (-9, -2, 5), (-10, -5, 13)], [2.7, 2.2, 1.4]), ([(3, 0, 10), (8, -3, 5), (13, -5, 9)], [2.7, 2.2, 1.4]), ([(-2, 0, -8), (-6, -2, -13), (-5, 2, -21)], [3.3, 2.6, 1.8]), ([(2, 0, -8), (6, -3, -13), (6, -1, -21)], [3.3, 2.6, 1.8])], "perle_i", 2.0, .45, 24000, ((-16, -12, -26), (18, 12, 26)))
    pose([e], (-29, -30, -31), (0, 0, 20), .95)
    vue(57, 34)
    lumiere_mer()
    point((-28, -26, -20), (.2, .95, 1), 8, 6)
    im, im2 = photo(montre_seule(o + [e]) and o), photo([e])
    T = Toile()
    fond(T, *FOND_M, (0, 0), 1.2, .95, 6, (62,))
    d = A3(math.cos(math.radians(58)), math.sin(math.radians(58)))
    n = A3(-d[1], d[0])
    L = [([n * e_ * .7 - d * .2, d * .35 + n * e_ * 1.0, d * .8 + n * e_ * 1.15, d * 1.6 + n * e_ * 1.1], [.05, .13, .10, .03]) for e_ in (-.48, -.22, .05, .30, .55)]
    feu(T, L, MER, 3, .07, .85, 2.0, .45, .5, .85)
    sujet(T, im, (.6, 2.2, 2.3), (2.4, 1.1, .7), 1.25, .85, 1.2)
    c = proj([(-29, -30, -31)])[0]
    halo(T, c, .30, (.25, 1.3, 1.4), .8, 1.7)
    anneau(T, c - (0, .15), .46, .05, (.10, .90, .90), .34, 1.1, 4)
    sujet(T, im2, (.9, 2.4, 2.4), (.9, 2.4, 2.4), 1.1, .8, 1.1)
    arc(T, (.05, .05), .93, 120, 280, .13, (.10, .90, .90), .96, 0, 4, .9, 1.0, .75)
    etincelles(T, 46, c, 1.2, MER, 5, 60, .6, .0055, .07, 2.1, .2)
    fini(T, "p25_1")


def a2():
    """Porte de nacre : le bouclier rond arrete les traits, qui se brisent."""
    depart()
    o = HM.porte_nacre()
    for q in o:                                                                    # face (+Z) vers la camera (-Y)
        P = getV(q)
        setV(q, np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1))
    autour(o, (0, 0, 0), (0, 0, -30), 1.44)
    autour(o, (0, 0, 0), (-6, 0, 0), 1.0, (-10, 0, -2))
    mk("trait_i", (.10, .05, .055), .5, lo=.4, hi=2.2, edge=1.5, scale=.06, ao=6)
    mk("fer_t", (.30, .30, .34), .3, .95, lo=.45, hi=2, edge=2, scale=.05, ao=6)
    R_ = rot(0, 0, -30).T @ np.eye(3)
    N_ = A3(0, -1, 0) @ rot(0, 0, -30).T                                             # normale du bouclier
    fl, imp = [], []
    g = np.random.default_rng(6)
    for i, (x, z, l) in enumerate(((10, 22, 46), (21, -3, 52), (6, -24, 40))):        # fleches brisees au contact
        c = (A3(x, -9, z) * 1.44) @ rot(0, 0, -30).T + A3(-10, 0, -2)
        imp.append(c)
        d = A3(.92, -.36, .16 - .16 * i) / np.linalg.norm((.92, -.36, .16 - .16 * i))
        fl.append(tu([c + d * 1, c + d * l * .45], 1.35, 8, "trait_i"))
        p0 = c + d * l * .55 + A3(1.5, 0, 3.5)
        d2 = d + A3(0, 0, .35 * (-1) ** i)
        d2 /= np.linalg.norm(d2)
        fl.append(tu([p0, p0 + d2 * l * .55], 1.35, 8, "trait_i"))
        for s in (1, -1):                                                         # empennage de corail
            for q in np.linspace(.36, .54, 4):
                a = p0 + d2 * l * q
                fl.append(tu([a, a + A3(1.5, 0, s * 5.0) + d2 * 3.0], [.9, .15], 5, "laqr"))
        for _ in range(5):
            a = c + d * g.uniform(3, 14) + g.normal(size=3) * 5
            fl.append(tu([a, a + g.normal(size=3) * 3.4], [.9, .1], 5, "trait_i"))
    vue(56, 34)
    lumiere_mer()
    im = photo(montre_seule(o + fl))
    T = Toile()
    fond(T, *FOND_M, (-.15, 0), 1.2, .9, 4, "rayons")
    c = proj([(-10, 0, -2)])[0]
    anneau(T, c + (.05, 0), .92, .07, (.10, .90, .90), 1.0, 1.1, 5)
    halo(T, c, .75, (.10, .75, .80), .55)
    sujet(T, im, (.6, 2.2, 2.3), (2.6, 1.2, .8), 1.12, .85, 1.2)
    halo(T, proj([(-10, -14, -2)])[0], .15, (.5, 2.0, 2.0), .6, 1.5)
    for q in proj(imp):
        halo(T, q, .17, (.9, 2.3, 2.3), .8, 1.5)
        halo(T, q, .05, (2.8, 3, 3), 1.2, 1.5)
        for i in range(9):
            b = math.radians(g.uniform(-110, 110))
            u = A3(math.cos(b), math.sin(b))
            k, _, _ = trait([q + u * .03, q + u * g.uniform(.12, .30)], [.014, .001], 3)
            T.ajoute(np.clip(k, 0, 1) ** .7 * .95, (1.6, 2.7, 2.6))
    etincelles(T, 44, (.3, 0), .9, MER, 5, 0, .8, .0055, .07, 2.2, .1)
    fini(T, "p25_2")


def mur_deau():
    """Muraille d'eau vue de face : elle monte, se creuse et deferle vers nous. Renvoie (objet, grille)."""
    n, m = 190, 90
    pr = spline(np.array([(-16, -68, 0), (12, -46, 0), (24, -14, 0), (23, 14, 0), (10, 35, 0), (-10, 44, 0), (-27, 39, 0), (-33, 30, 0)], float), 60)[:, :2]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))])
    s = np.linspace(0, 1, m)
    y, z = np.interp(s * L[-1], L, pr[:, 0]), np.interp(s * L[-1], L, pr[:, 1])
    x = np.linspace(-80, 80, n)
    k = .93 - .20 * (x / 62) ** 2 + .035 * np.sin(x * .11 + 1) + .02 * np.sin(x * .27)
    A = np.stack([np.repeat(x[None], m, 0) * .060 + .35 * np.sin(s * 5)[:, None], np.repeat(s[:, None], n, 1) * 2.4, np.zeros((m, n))], 2)
    d = 8.0 * fbm(A.reshape(-1, 3), 5, 6).reshape(m, n) + .5 * np.sin(x[None] * .55 + 3.0 * np.sin(s[:, None] * 4 + x[None] * .05))
    G = np.stack([np.repeat(x[None], m, 0) * (1 - .10 * s[:, None] ** 3), y[:, None] - 12 * (x / 62) ** 2 + d * np.interp(s, [0, .6, .85, 1], [1, 1, .6, .4])[:, None], (z[:, None] + 68) * k - 68 + .35 * d * (s[:, None] > .5)], 2)
    F = [(a * n + b, a * n + b + 1, a * n + n + b + 1, a * n + n + b) for a in range(m - 1) for b in range(n - 1)]
    mk("eau_m", (.040, .400, .420), .14, lo=.30, hi=2.2, edge=2.0, scale=.045, ao=14, bump=.20, bump_scale=.35, cavity=.95)
    o = mesh("mur", G.reshape(-1, 3), F, M["eau_m"])
    apply_mod(o, "SOLIDIFY", thickness=2.2, offset=0)
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    return o, G


def a3():
    """Raz-de-maree : la mer se dresse et prend le visage d'Ormond, deux silhouettes fuient."""
    depart()
    mk("eau_p", (.006, .080, .100), .16, lo=.30, hi=2.4, edge=2.4, scale=.05, ao=12, bump=.18, bump_scale=.35, cavity=.95)
    mk("bec_i", (.430, .560, .440), .35, lo=.40, hi=1.7, edge=1.8, scale=.06, ao=9, bump=.15, cavity=.95)
    v_, T_ = HM.tete_tortue()
    g = np.random.default_rng(4)
    s_, tour, P0 = 1.95, 30, A3(-5, -30, -1)
    A = np.stack(np.broadcast_arrays(v_.X, v_.Y, v_.Z), -1).reshape(-1, 3)
    tete = [v_.mesh((v_.D + .55 * fbm(A * (.55, .18, .30), 3, 3).reshape(v_.n)).astype(np.float32), M["eau_p"], 70000)]
    for q in T_[1:3]:                                                              # le bec, plus clair
        q.data.materials.clear()
        q.data.materials.append(M["bec_i"])
        apply_mod(q, "SUBSURF", levels=2, render_levels=2)
        apply_mod(q, "SMOOTH", factor=.6, iterations=14)
        q.data.polygons.foreach_set("use_smooth", np.ones(len(q.data.polygons), bool))
        tete.append(q)
    tete += T_[3:]                                                                 # yeux, sourcils et barbe d'anemones, ouies : son vrai visage
    autour(tete, tuple(HM.TC + A3(0, -4, -1)), (0, 0, 0), s_)
    pose(tete, tuple(P0), (0, 0, tour), 1.0)                                       # de trois quarts : le bec se lit
    pt = lambda x, y, z: tuple(A3(x, y + 4, z + 1) * s_ @ rot(0, 0, tour).T + P0)
    mur, G = mur_deau()
    v = Vol((-60, -26, -70), (60, 44, 34), 1.1)                                     # le cou se fond dans la vague
    v.add(limb([(-8, -6, 4), (-10, 12, -2), (-6, 34, -14)], [19, 25, 40], 12))
    v.add(limb([(-9, -8, -10), (-8, -4, -34), (0, -4, -70)], [13, 18, 32], 12), 8)
    A = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    cou = [v.mesh((v.D + 3.6 * fbm(A * (.13, .06, .035), 4, 8).reshape(v.n)).astype(np.float32), M["eau_s"], 60000)]
    ec = []
    ec += ecumes([tuple(G[int(g.uniform(78, 89)), i] + g.normal(size=3) * 1.2) for i in range(6, 186, 3)], 1.6, 4.0, 5, n=2)        # la crete
    ec += ecumes([(x, -30 + .010 * x * x + g.uniform(-3, 3), -51 + g.uniform(-4, 5)) for x in np.linspace(-66, 66, 46)], 2.0, 5.2, 21, n=2)
    e = []
    for x, z, a, s in ((-37, -35, 14, .44), (35, -36, -18, .40)):
        f = 1 if x > 0 else -1
        q = silhouette([([(0, 0, -8), (0, 0, 2), (0, 0, 9)], [4.6, 5.2, 5.4]), ((0, 0, 17), (4.2, 4.2, 4.8)), ([(-3, 0, 10), (-10, -2, 14), (-14, -3, 21)], [2.8, 2.2, 1.4]), ([(3, 0, 10), (10, -3, 13), (16, -5, 9)], [2.8, 2.2, 1.4]), ([(-2, 0, -8), (-7, 0, -15), (-4, 3, -23)], [3.4, 2.6, 1.8]), ([(2, 0, -8), (7, -1, -14), (13, -1, -18)], [3.4, 2.6, 1.8])], "roc_i", 2.0, .5, 16000, ((-20, -12, -28), (20, 12, 26)))
        e.append(place(q, (x, -44, z), (0, a, 0 if f > 0 else 180), s * 1.2))
    vue(57, 34, -4, 0, (0, 0, -4))
    lumiere_mer()
    point((0, -52, 26), (.3, 1, 1), 7, 10)
    ob = tete + [mur] + cou + ec
    im, im2 = photo(montre_seule(ob + e) and ob), photo(e)
    T = Toile()
    fond(T, *FOND_M, (0, .55), 1.4, .95, 10, "rayons")
    halo(T, (0, .6), .8, (.10, .75, .80), .6)
    sujet(T, im, (.7, 2.2, 2.3), (.7, 2.2, 2.3), 1.22, .8, 1.35)
    for q, k in zip(proj([pt(s * 7.0, -13.0, 1.7) for s in (-1, 1)]), (1, .45)):
        halo(T, q, .13 * (.5 + .5 * k), (.5, 2.0, 2.0), .7 * k, 1.5)
        halo(T, q, .024 * (.5 + .5 * k), (2.8, 3, 3), 1.2 * k, 1.6)
    fumee(T, sstep(-.62, -1.0, Y + .08 * np.sin(X * 5)) * .9, (.010, .070, .085), (.30, .95, .95), 6, 2.4, (0, 1), .8)
    sujet(T, im2, (2.4, .9, .5), (2.4, .9, .5), .45, .9, 1.1)
    etincelles(T, 60, (0, -.2), 1.3, MER, 5, 90, .9, .006, .05, 2.1)
    fini(T, "p25_3")

SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lancer(SORTS, 25, "sorts_p25")
