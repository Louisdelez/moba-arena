"""Les cinq icones d'Odile (256 x 256) : P Dernier point, A Coup d'aiguille, Z Pluie d'epingles, E De a coudre, R Bastien.

Lancer : pool.ps1 -Max 2 'sorts_odile:p6_P p6_0 p6_1' 'sorts_odile:p6_2 p6_3'      puis 'sorts_odile:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
FIL = (1.0, .10, .05)
FILS = [(0, (.030, .003, .004)), (.28, (.30, .014, .012)), (.55, (1.05, .085, .045)), (.82, (2.2, .42, .22)), (1, (3.0, 1.5, 1.0))]


def matieres_(**k):
    base(fil=((1.0, .060, .035), dict(glow=1, hi=1.9)), **k)
    gemme("rouge", (.28, .008, .006), (1.0, .075, .035), (1, .50, .30), 1.5, .060, .32, .5)
    mk("argent", (.42, .45, .55), .22, 1.0, lo=.28, hi=2.0, edge=1.8, scale=.06, ao=8, bump=.10, bump_scale=.4, cavity=.9)


def cordon(P, r, mat, tours=6, n=220, brins=3, k=.56):
    """Cordon a trois brins le long d'une courbe."""
    P = spline(np.asarray(P, float), n)
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    A = np.cross(T_, (0, 1, 0)) + 1e-6
    A /= np.linalg.norm(A, axis=1)[:, None]
    B_ = np.cross(T_, A)
    r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r))
    o = []
    for i in range(brins):
        a = np.linspace(0, tours * 2 * PI, n) + i * 2 * PI / brins
        o.append(tu(P + (A * np.cos(a)[:, None] + B_ * np.sin(a)[:, None]) * (r * k)[:, None], r * .62, 8, mat))
    return o


def epingle(l, r, tete, mat="argent", R=5.0):
    """Epingle de verre : pointe vers +Z."""
    return [tu([(0, 0, -l / 2), (0, 0, l * .2), (0, 0, l / 2)], [r, r * .85, .08], 10, mat, 12, False), H.blob((0, 0, -l / 2), (R, R, R), tete, sub=4), tu([(0, 0, -l / 2 + R * .8), (0, 0, -l / 2 + R * 1.5)], [r * 1.9, r * 1.2], 10, "gold")]


def p6_P():
    """Dernier point : le noeud se serre, l'aiguille au travers."""
    matieres_()
    t = np.linspace(0, 2 * PI, 60)
    P = np.stack([np.sin(t) + 2 * np.sin(2 * t), -1.25 * np.sin(3 * t), np.cos(t) - 2 * np.cos(2 * t)], 1) * 11.5
    n = cordon(P, 7.0, "rouge", 9, 300)
    a = [tu([(0, 0, -72), (0, 0, -60), (0, 0, 20), (0, 0, 74)], [3.0, 3.8, 3.4, .1], 12, "argent", 40)]
    q = np.linspace(0, 2 * PI, 33)
    a.append(tu(np.stack([np.cos(q) * 4.2, 0 * q, -82 + np.sin(q) * 12], 1), 2.5, 10, "argent"))
    a.append(tu([(0, 0, -66), (0, 0, -62)], 4.6, 12, "gold"))
    pose(a, (0, 0, 0), (0, 0, 0), .88)
    pose(a, (2, -1, 3), (10, 45, 0))
    b = np.array((-54.0, 0, -50.0))
    f = cordon([b + (4, 0, 6), b + (-6, -6, 10), b + (-10, -4, 30), b + (-22, 0, 44), b + (-34, 4, 74)], 3.0, "rouge", 7, 120)
    vue(52, 36)
    lumiere((1, .95, .90), 2.6, (1, .22, .10), 9, (1, .40, .25), 9, (.10, .075, .10))
    im = photo(n + a + f)
    T = Toile()
    fond(T, (.010, .004, .008), (.075, .012, .020), (.70, .060, .035), (0, 0), 1.1, .85, 4, "rayons")
    rayons(T, (0, 0), (2.4, .45, .25), 1.1, 6, 6, 1.2)
    anneau(T, (0, 0), .80, .05, (1, .20, .10), 1.0, .9, 3)
    halo(T, (0, 0), .55, (1.7, .20, .10), .7)
    sujet(T, im, (2.8, .60, .35), (3.0, .90, .55), 1.1, .85, 1.3)
    p = proj([(45, -8, 47)])[0]
    halo(T, p, .11, (3, 2.2, 1.8), 1.3, 1.4)
    for q, l, w in ((45, .60, .020), (135, .30, .018), (-45, .30, .018)):
        u = np.array((math.cos(math.radians(q)), math.sin(math.radians(q))))
        k, _, _ = trait([p - u * l * .5, p + u * l * .5], [.001, w, .001], 9)
        T.ajoute(np.clip(k, 0, 1) ** .8 * 1.7, (2.6, 1.9, 1.6))
    etincelles(T, 60, (0, 0), 1.25, FILS, 6, None, .5, .006, .09, 2.4, .35)
    fini(T, "p6_P")


def p6_0():
    """Coup d'aiguille : l'aiguille geante file, son fil rouge en vrille derriere elle."""
    from h_odile import aiguille
    import armes
    matieres_()
    armes.tissus()
    o = aiguille(False)
    gemme("rouge", (.28, .008, .006), (1.0, .075, .035), (1, .50, .30), 1.5, .060, .32, .5)      # tissus() a vide la palette
    tr = [((0, 0, -4), (0, 0, -90), (1.62, 1.62, .66)), ((0, 0, 0), (0, 0, 24), .76), ((0, -6, 2), (18, 0, 0), 1), ((-3, 0, -3), (0, 46, 0), 1)]
    for l, r, s in tr:
        pose(o, l, r, s)
    z = np.linspace(-68, -250, 70)
    a = (z + 68) * -.062
    R = 3 + np.clip((-68 - z) / 60, 0, 1) * 9
    f = cordon(np.stack([np.sin(a) * R, np.cos(a) * R * .6, z], 1), 1.9, "rouge", 26, 260)
    for l, r, s in tr:
        pose(f, l, r, s)
    vue(50, 44)
    lumiere((.96, .97, 1), 3.0, (1, .24, .10), 9, (1, .55, .35), 8, (.10, .085, .12))
    im = photo(o + f)
    T = Toile()
    p = np.array((.52, .52))
    fond(T, (.008, .005, .012), (.055, .014, .030), (.60, .055, .035), p, 1.1, .95, 5, (45,))
    d, n = np.array((.707, .707)), np.array((-.707, .707))
    for e, l0, l1, w in ((.30, -1.5, .10, .05), (-.30, -1.4, .18, .055), (.52, -1.2, -.1, .03), (-.55, -1.0, .0, .03), (.0, -1.9, .3, .22)):
        q, t, _ = trait([p + d * l0 + n * e * 1.3, p + d * (l0 + l1) / 2 + n * e * 1.15, p + d * l1 + n * e * .55], [.004, w, .005], 16)
        T.ajoute(rampe(np.clip(q, 0, 1) * (.25 + .60 * t), FILS) * sstep(0, .3, q)[..., None] * .8)
    sujet(T, im, (2.8, .60, .35), (2.6, 1.2, .9), 1.25, .85, 1.2)
    for R_, k in ((.40, .6), (.26, .7)):
        anneau(T, p + d * .02, R_, .035, (1, .28, .14), .42, k, int(R_ * 30), .6, -45)
    t = p + d * .46
    halo(T, t, .10, (3, 1.9, 1.4), .8, 1.4)
    etincelles(T, 60, t, 1.3, FILS, 3, 225, .5, .006, .12, 2.3)
    fini(T, "p6_0")


def p6_1():
    """Pluie d'epingles : une volee d'epingles a tete de verre jaillit en cone."""
    matieres_()
    gemme("jaune", (.30, .12, .008), (.95, .50, .06), (1, .90, .50), .9, .08, .10, .3)
    gemme("canard_", (.004, .06, .08), (.03, .45, .52), (.55, 1, 1), .9, .08, .10, .3)
    gemme("nacre_", (.25, .22, .20), (.75, .70, .64), (1, .97, .92), .5, .08, .12, .3)
    c = np.array((-74.0, 0, -70.0))
    L, B_ = [], []
    for i, (a, q, y, k) in enumerate(((45, 104, -26, 1.12), (27, 96, -6, .98), (64, 96, -6, .98), (9, 104, 14, .90), (82, 104, 14, .90), (36, 60, 18, .72), (55, 60, 18, .72), (17, 62, 34, .66), (73, 62, 34, .66))):
        o = epingle(62, 2.0, ("rouge", "jaune", "canard_", "nacre_", "rouge", "canard_", "jaune", "rouge", "nacre_")[i], R=7.4)
        u = np.array((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
        L.append(pose(o, tuple(c + u * q + (0, y, 0)), (0, 90 - a, 0), k))
        B_.append((c + u * (q - 31 * k) + (0, y, 0), u, k))
    vue(56, 38)
    lumiere((1, .97, .92), 2.9, (1, .25, .12), 8, (1, .50, .32), 8, (.10, .085, .12))
    loin, pres = photo(sum(L[5:], [])), photo(sum(L[:5], []))
    T = Toile()
    p = proj([tuple(c + (10, 0, 10))])[0]
    fond(T, (.008, .005, .012), (.065, .014, .028), (.75, .070, .040), p, 1.2, 1.15, 7, "rayons")
    rayons(T, p, (2.4, .42, .22), 1.3, 4, 7, 1.7)
    for R_, k in ((1.05, .55), (1.55, .7)):
        arc(T, tuple(p), R_, 2, 88, .10, (1, .20, .10), 1.0, 0, int(R_ * 9), .8, .8, .55)
    for q, u, k in B_:
        a_, b_ = proj([q])[0], proj([q - u * 46 * k])[0]
        I_, t, _ = trait([b_, (a_ + b_) / 2, a_], [.002, .030 * k, .060 * k], 12)
        T.ajoute(rampe(np.clip(I_, 0, 1) * (.15 + .65 * t), FILS) * sstep(0, .3, I_)[..., None] * .75)
    sujet(T, loin, (2.0, .45, .25), (2.2, .7, .45), .85, .7, 1.1)
    sujet(T, pres, (2.8, .60, .35), (3.0, 1.1, .8), 1.25, .9, 1.2)
    halo(T, p, .36, (2.4, .60, .32), .9, 1.5)
    etincelles(T, 64, p, 2.3, FILS, 9, 45, .42, .006, .11, 2.3, .3)
    fini(T, "p6_1")


def p6_2():
    """De a coudre : le de d'argent, herisse de pointes, dans une spirale de fil."""
    matieres_()
    v = Vol((-36, -36, -36), (36, 36, 40), .72)
    r = np.hypot(v.X, v.Y)
    z = np.clip((v.Z + 34) / 68, 0, 1)
    prof = 29.5 - 6.5 * z - 14.0 * np.clip((z - .72) / .28, 0, 1) ** 2.6
    D = np.maximum(np.maximum((r - prof) * .94, v.Z - 34 + r ** 2 * .006), -34 - v.Z)
    D = np.maximum(D, -np.maximum(np.maximum((r - prof + 4), v.Z - 28), -v.Z - 60))
    D = np.minimum(D, np.maximum(np.maximum(np.abs(r - 30.5) - 3.0, np.abs(v.Z + 30) - 4.0), -9))
    v.D = np.broadcast_to(D, v.n).astype(np.float32).copy()
    for k in range(7):                                                         # picots en quinconce
        zz = -12 + k * 6.3
        t = (zz + 34) / 68
        R = 29.5 - 6.5 * t - 14.0 * max(0, (t - .72) / .28) ** 2.6
        m = max(6, int(round(2 * PI * R / 8.4)))
        for i in range(m):
            a = (i + .5 * (k % 2)) * 2 * PI / m
            if math.sin(a) < .35:
                v.sub(ell((math.cos(a) * (R + .8), math.sin(a) * (R + .8), zz), (2.6, 2.6, 2.6)), .5)
    for R, m, zz in ((13.5, 8, 32.0), (5.5, 4, 34.0)):
        for i in range(m):
            a = i * 2 * PI / m
            v.sub(ell((math.cos(a) * R, math.sin(a) * R, zz), (2.4, 2.4, 2.6)), .5)
    o = [v.mesh(v.D, M["argent"], 120000)]
    o += cordon([(math.cos(a) * (30.6 - .55 * i), math.sin(a) * (30.6 - .55 * i), -21.5 + i * .16) for i, a in enumerate(np.linspace(0, 4 * PI, 30))], 2.1, "rouge", 34, 300)
    pose(o, (0, 0, -2), (22, 0, 0), 1.02)
    pose(o, (0, 0, 0), (0, -13, 0))
    e = []
    for i in range(13):                                                        # epingles tournees vers l'ennemi
        a = math.radians(-62 + i * 304 / 12)
        k = 1.0 if i % 2 else .78
        e.append(pose(epingle(46, 2.0, "rouge", R=5.2), (math.cos(a) * 39 * (1 if i % 2 else .93), 16, math.sin(a) * 39 * (1 if i % 2 else .93)), (0, 90 - math.degrees(a), 0), k))
    e = sum(e, [])
    vue(55, 36)
    lumiere((.97, .98, 1), 2.7, (1, .25, .12), 9, (1, .45, .28), 9, (.10, .09, .125))
    ie, im = photo(e), photo(o)
    T = Toile()
    fond(T, (.008, .005, .012), (.060, .013, .026), (.72, .065, .040), (0, 0), 1.1, .85, 6, "spirale", 1.3)
    anneau(T, (0, 0), .90, .06, (1, .20, .10), 1.0, 1.0, 5)
    halo(T, (0, 0), .60, (1.6, .20, .10), .7)
    sujet(T, ie, (2.6, .60, .35), (2.8, .9, .6), 1.15, .75, 1.1)
    halo(T, (0, .05), .46, (1.2, .14, .07), .6)
    sujet(T, im, (2.8, .55, .30), (3.0, .85, .55), 1.12, .95, 1.3)
    arc(T, (0, -.04), .80, 205, 338, .12, (1, .20, .10), .52, -8, 6, .95, 1.0, .75)
    arc(T, (0, .02), .98, 40, 140, .09, (1, .20, .10), 1.0, 0, 8, .8, .8, .55)
    halo(T, (-.17, .36), .10, (2.6, 2.4, 2.4), .9, 1.5)
    etincelles(T, 52, (0, 0), 1.25, FILS, 4, None, .5, .006, .07, 2.2, .5)
    fini(T, "p6_2")


def p6_3():
    """Bastien : la tete du grand ours rapiece, un oeil de braise, un oeil en bouton."""
    matieres_()
    I.nacre("etoffe", 1.0, .92)
    for q in M["etoffe"].node_tree.nodes:
        if q.type == "BSDF_PRINCIPLED":
            q.inputs["Coat Weight"].default_value = 0
    mk("cuir_", (.030, .020, .022), .40, lo=.4, hi=2.6, edge=1.7, scale=.10, ao=9, bump=.3, cavity=.9)
    v = Vol((-58, -56, -50), (58, 36, 58), .95)
    v.add(ell((0, 0, 2), (38, 32, 33)), 1)
    for s in (1, -1):
        v.add(ell((s * 31, 4, 33), (16.5, 7.5, 16.5)), 4)
        v.add(ell((s * 20, -14, -10), (18, 17, 16)), 8)
        v.add(limb([(s * 27, -22, 21), (s * 16, -29, 17), (s * 6, -31, 9)], [5.0, 6.4, 4.0]), 4)       # sourcils fronces
    v.add(ell((0, -30, -9), (19, 19, 14)), 7)
    v.add(ell((0, -24, -24), (15, 16, 9)), 5)
    for s in (1, -1):
        v.sub(ell((s * 32, -6, 35), (10.5, 6.5, 10.5)), 2)
        v.sub(ell((s * 15.5, -32, 7), (7.4, 6.5, 6.2)), 2)
    v.sub(limb([(-22, -36, -13), (-12, -48, -19), (0, -51, -20.5), (12, -48, -19), (22, -36, -13)], [.8, 2.0, 2.4, 2.0, .8], 24), 1)
    v.D = np.broadcast_to(v.D, v.n).astype(np.float32).copy()
    t = v.mesh(v.D, M["etoffe"], 130000)
    P, N = getV(t), getN(t)
    N2 = N / np.maximum(np.linalg.norm(N, axis=1)[:, None], 1e-6)
    G = np.array([(-26, -20, 30), (12, -28, 32), (36, -12, 14), (-34, -18, 2), (0, -44, 2), (-20, -30, -16), (20, -30, -18), (-34, 0, 44), (34, 0, 44), (0, 0, 40), (0, -34, -32), (-5, -34, 18), (44, 0, -10), (-44, 6, -14)], float)
    pal = [(.018, .110, .130), (.170, .088, .042), (.250, .036, .022), (.165, .085, .040), (.430, .320, .190), (.170, .090, .044), (.180, .096, .046), (.165, .085, .040), (.170, .088, .042), (.330, .180, .030), (.150, .076, .036), (.165, .085, .044), (.160, .080, .038), (.165, .086, .040)]
    Q = P + 3.0 * np.stack([fbm(P * .05, 2, i) for i in range(3)], 1)
    d = np.linalg.norm(Q[:, None] - G[None], axis=2)
    o_ = np.argsort(d, axis=1)
    i0, i1 = o_[:, 0], o_[:, 1]
    r_ = np.arange(len(P))
    e = d[r_, i1] - d[r_, i0]
    C = np.array(pal)[i0]
    k = i0 % 4
    m = np.where(k == 1, np.sin(P[:, 0] * 1.1 + P[:, 2] * .5) > .5, np.where(k == 2, np.sin(P[:, 0] * 1.0) * np.sin(P[:, 2] * 1.0) > .45, np.where(k == 3, np.sin(P[:, 2] * 1.2 - P[:, 0] * .3) > .72, False)))
    C = C * np.where(m, 1.9, 1.0)[:, None]
    C = C * (1 + .7 * fbm(P * .5, 3, 5))[:, None] * (1 + .5 * fbm(P * (.09, .09, .09), 3, 8))[:, None]
    C = C * (.16 + .84 * sstep(.2, 2.6, e))[:, None] * (1 + .35 * np.exp(-((e - 4) / 1.6) ** 2))[:, None]
    set_col(t, "peint", np.concatenate([np.clip(C, 0, 1), 0 * C[:, :1]], 1).astype(np.float32))
    setV(t, P - N2 * (1.1 * np.exp(-(e / 1.8) ** 2))[:, None])
    o = [t]
    g = np.random.default_rng(3)                                               # gros points de fil sur toutes les coutures
    pris = []
    for i in g.permutation(np.where((e < .5) & (N2[:, 1] < .15) & (P[:, 1] < 10))[0]):
        if (C[i] is not None) and all(np.linalg.norm(P[i] - q) > 8.2 for q in pris) and (min(i0[i], i1[i]) in (0, 2, 4, 9) or i1[i] in (0, 2, 4, 9) or g.random() < .25):
            pris.append(P[i])
            u = G[i1[i]] - G[i0[i]]
            u = u - N2[i] * (u @ N2[i])
            u /= np.linalg.norm(u)
            u = u + .35 * np.cross(N2[i], u)
            o.append(tu([P[i] - u * 3.6 - N2[i] * .6, P[i] + N2[i] * 1.5, P[i] + u * 3.6 - N2[i] * .6], [.7, 1.25, .7], 7, "rouge", 9))
    o.append(place(H.blob((0, 0, 0), (7.4, 5.2, 5.0), "cuir_", sub=4), (0, -48, .5)))
    o.append(tu([(0, -50, -5), (0, -52, -12), (0, -51.5, -19)], [1.4, 1.2, 1.2], 8, "rouge", 12))
    for x in np.linspace(-16, 16, 6):                                          # la bouche recousue
        y = -51.5 + (x / 17) ** 2 * 11
        zz = -21 + (x / 17) ** 2 * 5.5
        o.append(tu([(x - .8, y + 1.5, zz + 3.6), (x, y - 1.6, zz), (x + .8, y + 1.5, zz - 3.6)], [.8, 1.3, .8], 7, "rouge", 9))
    o.append(H.blob((15.5, -30.5, 7), (6.2, 5.2, 5.6), "fil", sub=4))           # oeil de braise
    o.append(H.blob((15.8, -35.5, 6.6), (1.7, 1.2, 4.2), "cuir_", sub=3))
    b = [lathe([(.1, -1.6), (7.4, -1.6), (8.6, -.6), (8.6, 1.0), (7.2, 1.9), (6.0, .9), (.1, .9)], 36, M["gold"])]
    for x, zz in ((2, 2), (-2, 2), (2, -2), (-2, -2)):
        b.append(H.blob((x, zz, .9), (1.2, 1.2, .5), "cuir_", sub=2))
    for s in (1, -1):
        b.append(tu([(-2.2, -2.2 * s, .6), (0, 0, 2.0), (2.2, 2.2 * s, .6)], [.75, .9, .75], 7, "rouge", 9))
    pose(b, (0, 0, 0), (90, 0, 0))
    pose(b, (-15.5, -34.5, 7.5), (0, 0, -14))
    o += b
    pose(o, (0, 4, -3), (0, 0, 0), 1.0)
    pose(o, (0, 0, 0), (7, 0, 9))
    vue(50, 40, -6, 0, (0, 0, 2))
    lumiere((1, .92, .82), 2.6, (1, .22, .10), 10, (1, .40, .22), 10, (.095, .080, .115))
    point((26, -62, 2), (1, .12, .05), 14, 4)
    im = photo(o)
    T = Toile()
    fond(T, (.008, .004, .010), (.070, .012, .020), (.85, .070, .035), (.05, .25), 1.2, .95, 8, "rayons")
    rayons(T, (.05, .2), (2.3, .36, .18), 1.1, 3, 6, 1.3)
    sujet(T, im, (2.8, .50, .26), (3.0, .75, .42), 1.18, .9, 1.35)
    p = proj([getV(o[-len(b) - 2]).mean(0)])[0]
    halo(T, p, .22, (2.6, .34, .16), 1.0, 1.5)
    halo(T, p, .060, (3, 1.8, 1.2), 1.1, 1.6)
    u = np.array((1, .22))
    k_, _, _ = trait([p - u * .30, p, p + u * .34], [.001, .018, .001], 9)      # le regard qui file
    T.ajoute(np.clip(k_, 0, 1) * 1.3, (2.6, .60, .32))
    m = sstep(-.45, -.95, Y + .12 * bruit(X * 2, Y * 2, 3, 6)) * .8
    fumee(T, m, (.012, .004, .008), (.34, .050, .035), 7, 2.2, (0, 1), .65, .9)
    etincelles(T, 54, (.05, .0), 1.25, FILS, 7, 90, .9, .006, .06, 2.2, .35)
    fini(T, "p6_3")


if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p6_P", "p6_0", "p6_1", "p6_2", "p6_3"], "sorts6", 5)
            continue
        try:
            globals()[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
