"""Icones de sorts d'Ysra (256 x 256, pleines, sans bord), dans la peinture de icones.py.

P Pistage   0 Javelot   1 Collet cache   2 Chant de lune   3 Peau-de-Lune   4 Morsure   5 Bond   6 Coup de griffes
Lancer : pool.ps1 -Max 2 'sorts_ysra:P 0 1 2' 'sorts_ysra:3 4 5 6'      puis 'sorts_ysra:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import armes
import icones as I
import h_ysra as HY
import bd
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
LUNE_C = (.45, .76, 1.0)
LUNES = [(0, (.004, .010, .034)), (.28, (.028, .090, .30)), (.55, (.22, .60, 1.35)), (.82, (1.05, 1.75, 2.45)), (1, (2.4, 2.8, 3.0))]
A3 = lambda *q: np.array(q, float)
mele = HY.mele


def prepare():
    armes.tissus()
    HY.matieres_()
    nacre("nacre_i", .0, .55)


def crin_(L):
    for o in L:
        for i, m in enumerate(o.data.materials):
            if m and m.name.startswith("crin"):
                o.data.materials[i] = M["nacre_i"]
    return L


def pleine_lune(T, c, R, k=1.0, seed=3):
    """Disque de lune peint : mers sombres, bord net, halo froid."""
    q = np.hypot(X - c[0], Y - c[1])
    T.ajoute(np.exp(-np.maximum(q - R, 0) / (R * .42)) * .62 * k, (.22, .55, 1.15))
    n = bruit(X * 2.2 / R * .6, Y * 2.2 / R * .6, 4, seed)
    f = np.clip(.80 + .75 * np.minimum(n, .1) - .22 * (q / R) ** 3 + .10 * bruit(X * 9, Y * 9, 3, seed + 2), 0, 1)
    T.couvre(pinceau((np.stack([f ** 1.6 * 1.15, f ** 1.35 * 1.55, f * 2.0], 2) * .92 * k).astype(np.float32), 3, 6), sstep(R + .008, R - .012, q))


def feuilles(n, seed, garde, L=(16, 30), mat="feuille", y=(-30, 24)):
    """Grandes feuilles lancolees, pliees sur leur nervure ; garde(x, z) dit ou elles poussent."""
    r = np.random.default_rng(seed)
    out = []
    while len(out) < n:
        x, z = r.uniform(-66, 66), r.uniform(-66, 66)
        if not garde(x, z):
            continue
        l, w = r.uniform(*L), r.uniform(6.0, 9.5)
        a = math.atan2(-z, -x) + r.normal() * .5 + (PI if r.random() < .22 else 0)
        d, e = A3(math.cos(a), 0, math.sin(a)), A3(-math.sin(a), 0, math.cos(a))
        cb, y0, m = r.uniform(-.28, .28) * l, r.uniform(*y), 17
        t = np.linspace(0, 1, m)
        C = A3(x, y0, z) + np.outer(l * (t - .5), d) + np.outer(cb * t ** 2, e) + np.outer(5 * t ** 2 - 6 * np.sin(t * PI), (0, 1, 0))
        s = np.maximum(np.sin(np.clip(t ** .72, 0, 1) * PI), 0) ** .85 * w + .12
        V, F = [], []
        for i in range(m):
            for q, h in ((-1, 2.6), (-.55, 1.5), (0, 0), (.55, 1.5), (1, 2.6)):
                V.append(C[i] + e * s[i] * q + (0, h * s[i] / w, 0))
        for i in range(m - 1):
            for k in range(4):
                F.append((i * 5 + k, i * 5 + k + 1, i * 5 + k + 6, i * 5 + k + 5))
        o = mesh("feuille", V, F, M[mat], True)
        apply_mod(o, "SOLIDIFY", thickness=.5)
        out += [o, tu(C + (0, -.35, 0), np.interp(t, [0, .8, 1], [.62, .30, .05]), 5, "nerv")]
    return out


GR, CL, SO = A3(.125, .145, .225), A3(.430, .480, .620), A3(.030, .032, .050)


def taille_(v, s=4.0, mat="pel", faces=40000):
    q = v.mesh(v.D, M[mat], faces)
    return bd.tailler(q, s, .9) or q


def trace_(v, P, w, mat, off=.15, d=(0, -1, 0), n=22):
    """Marque peinte : un cordon a demi noye dans la peau. P = points (x, z) vus de face."""
    S_ = np.array([(x, 0.0, z) for x, z in P])
    S_ = S_ if len(S_) < 3 else spline(S_, n)
    X_ = v.onto(v.D, S_, d, off, 70)
    return tu(X_, np.interp(np.linspace(0, 1, len(X_)), np.linspace(0, 1, len(w)), w), 6, mat)


def meche_(F, p, d, l, w, c, b, dehors, tombe=.12, bombe=1.2, n=8):
    d, p, h = np.asarray(d, float), np.asarray(p, float), np.asarray(dehors, float)
    d = d / np.linalg.norm(d)
    F.append(HY.meche4([p, p + d * l * .5 + h * bombe, p + d * l + (0, 0, -l * tombe)], w, c, b, n, (.75, 1.05, .95, .62, .03), dehors=tuple(h), ep=.34))


def oreille(F, p, d, l, w, face=(0, -1, 0)):
    d, p = np.asarray(d, float), np.asarray(p, float)
    d = d / np.linalg.norm(d)
    f = np.asarray(face, float)
    F.append(HY.meche4([p, p + d * l * .5, p + d * l], w, GR * 1.2, GR * .7, 8, (1.0, 1.05, .88, .58, .10), dehors=face, ep=.36))
    F.append(HY.meche4([p + f * 2.2 + d * 1.5, p + f * 2.4 + d * l * .45, p + f * 1.0 + d * l * .82], w * .62, A3(.180, .110, .150), GR * .8, 8, (1.0, 1.05, .85, .5, .05), dehors=face, ep=.25))
    for q in (-1, 0, 1):
        k = np.cross(d, f)
        F.append(HY.meche4([p + d * l * .93 + k * q * .5, p + d * l * 1.15 + k * q * 1.1, p + d * l * (1.42 - .08 * abs(q)) + k * q * 1.9], w * .20, SO, SO, 6, (.9, 1, .7, .04), dehors=face, ep=.5))


def tete_lynx():
    """Tete du lynx de lune, de face : plans nets, masque sombre, croissant au front, collerette en meches."""
    v = Vol((-26, -36, -26), (26, 26, 28), .6)
    v.add(ell((0, 4, 5), (17.5, 17, 15)), 2)
    for x in (1, -1):
        v.add(ell((x * 11, -4, -4), (8.6, 9.5, 8.0)), 3)                       # pommettes
        v.add(limb([(x * 3, -16.5, 6.2), (x * 9, -14.5, 9.6), (x * 16, -7, 11.5)], [2.8, 3.2, 2.0]), 2)   # arcades
    v.add(limb([(0, -11, 11), (0, -18, 3), (0, -25, -3)], [5.0, 4.4, 3.5]), 3)   # chanfrein
    v.add(ell((0, -15.5, -8), (8.6, 11, 6.6)), 3)
    v.add(ell((0, -16, -14.5), (5.4, 6.5, 4.0)), 2)
    for x in (1, -1):
        v.add(ell((x * 4.0, -22, -8.8), (5.0, 5.2, 4.5)), 1.2)                   # babines
        v.sub(ell((x * 9.7, -18.5, 3.0), (5.0, 4.6, 3.1), rot(0, x * -22, 0)), 1.0)
    v.sub(limb([(0, -30, -6), (0, -28, -11)], [.7, .7]), .5)
    o = [taille_(v, 4.2)]
    yeux = []
    for x in (1, -1):
        e = place(H.blob((0, 0, 0), (4.5, 2.6, 2.75), "oeil", sub=4), (0, 0, 0), (0, x * -22, 0))
        yeux.append(place(e, (x * 9.6, -13.9, 3.1)))
        o.append(place(H.blob((0, 0, 0), (.75, 1.0, 2.3), "noir_", sub=3), (x * 9.4, -16.0, 3.1)))
        o += [trace_(v, [(x * 4.0, .6), (x * 6.6, 4.6), (x * 11.5, 6.9), (x * 16.2, 6.6)], [.5, 1.2, 1.5, .3], "noir_", .1),
              trace_(v, [(x * 4.0, .4), (x * 8.6, -.4), (x * 13.6, 2.2), (x * 18.0, .4)], [.6, 1.0, 1.2, .2], "noir_", .1),
              trace_(v, [(x * 2.6, 9.5), (x * 4.4, 14.5), (x * 4.4, 19)], [.2, 1.1, .3], "noir_", .1),
              trace_(v, [(x * 7.6, 11.5), (x * 9.6, 15.5), (x * 10.2, 19)], [.2, 1.2, .3], "noir_", .1),
              trace_(v, [(x * 10.5, -5.5), (x * 14.5, -5.0), (x * 18, -2.0)], [.2, 1.1, .2], "noir_", .1),
              trace_(v, [(x * 9.5, -9.6), (x * 13.5, -10.0), (x * 17, -7.5)], [.2, 1.0, .2], "noir_", .1)]
        for k in range(3):                                                      # moustaches, crocs
            o.append(tu([(x * 6, -25, -7.6 - k * 1.3), (x * 17, -26, -6 - k * 3.2), (x * 27, -23, -7.5 - k * 5.6)], [.30, .24, .05], 5, "griffe", 18))
            o.append(H.blob((x * (4.0 + 1.6 * k), -26.6 + .5 * k, -7.4 - .9 * (k % 2)), (.5, .4, .5), "noir_", sub=1))
        o.append(tu([(x * 3.4, -24.4, -11.5), (x * 3.5, -24.8, -14.0), (x * 3.3, -24.0, -17.4)], [1.25, 1.0, .1], 6, "griffe", 12))
    o.append(place(relief([(-4.2, 2.2), (4.2, 2.2), (2.2, -1.8), (0, -3.2), (-2.2, -1.8)], 2.2, "nez", .9, .35, rond=True, faces=3000), (0, -27.4, -3.6)))
    o.append(trace_(v, [(-4.8, 18.6), (-3.8, 14.2), (0, 11.8), (3.8, 14.2), (4.8, 18.6)], [.1, 1.5, 2.3, 1.5, .1], "vif_", .2, n=30))      # croissant de lune
    F, r = [], np.random.default_rng(3)
    for x in (1, -1):
        oreille(F, (x * 13.2, 3, 15), (x * .36, .05, 1), 20, 7.4, (x * .25, -1, 0))
        for k, (R, y, l, w, a0, a1, m) in enumerate(((21, 9, 20, 5.4, 14, 92, 9), (18.5, 3, 16, 4.6, 8, 92, 9), (15.5, -4, 11.5, 3.6, -2, 80, 8))):
            for i in range(m):                                                  # trois rangs de collerette, sombres a la racine
                a = math.radians(a0 + (a1 - a0) * (i + .5 * (k % 2)) / (m - 1))
                p = (x * R * math.cos(a), y, -2 - R * .82 * math.sin(a))
                c = (SO * 1.6, GR * .8, GR * 1.15)[k]
                meche_(F, p, (x * math.cos(a), .10, -math.sin(a) - .28), l * r.uniform(.85, 1.15), w, c, mele(c, CL, (.45, .72, .95)[k]), (x * .15, -1, 0), .10)
    return o + crin_(F), yeux


def mats_lynx():
    mk("pel", tuple(GR * 1.45), .62, lo=.45, hi=2.1, edge=1.7, scale=.07, ao=9, bump=.25, bump_scale=.35, cavity=.95)
    mk("noir_", (.020, .021, .034), .45, lo=.6, hi=2.0, edge=1.1, scale=.1, ao=4)
    mk("nez", (.120, .050, .062), .3, lo=.6, hi=1.8, edge=1.4, scale=.1, ao=4)
    mk("griffe", (.560, .570, .580), .28, lo=.45, hi=1.5, edge=1.6, scale=.06, ao=7, cavity=.9)
    gemme("oeil", (.010, .20, .62), (.08, .62, 1.0), (.55, .95, 1), 2.0, .05, .06, .3)
    gemme("vif_", (.012, .22, .70), (.10, .62, 1.0), (.62, .95, 1), 2.0, .05, .12, .3)


def patte(c, s, ouv=1.0):
    """Empreinte : coussinet et quatre doigts, dans le plan (x, z)."""
    L = [place(relief([(-9, -6), (-10.5, 0), (-6, 6.5), (0, 9.5), (6, 6.5), (10.5, 0), (9, -6), (4, -5), (0, -7.5), (-4, -5)], 2.6, "trace", .8, .45, rond=True, faces=5000), (0, 0, -7))]
    for x, z, a in ((-13.5, 5.5, 24), (-5.6, 13.5, 8), (5.6, 13.5, -8), (13.5, 5.5, -24)):
        L.append(place(H.blob((0, 0, 0), (3.9, 2.4, 5.6), "trace", sub=4), (x, 0, z), (0, a * -1, 0)))
    return pose(pose(L, (0, 0, 0), (0, 0, 0), s), c)


def sP():
    """Pistage : des empreintes de lune s'allument dans les fourres."""
    base()
    prepare()
    gemme("trace", (.020, .14, .46), (.22, .66, 1.0), (.94, .99, 1), 2.3, .05, .12, .4)
    mk("feuille", (.014, .066, .068), .5, lo=.4, hi=2.2, edge=.9, scale=.05, ao=9, cavity=.9)
    mk("nerv", (.050, .150, .140), .5, lo=.6, hi=1.6, edge=1.1, scale=.05, ao=6, cavity=.9)
    roche("terre", (.040, .050, .070), .3)
    s = [place(rock(12, (190, 170, 24), 18, 5, .6, .95, .03, .05, M["terre"]), (0, 0, -20))]
    p = []
    for c, k, a in (((-4, -30, 0), 1.35, -14), ((23, 16, 0), .98, -24), ((14, 58, 0), .74, -8)):
        L = patte((0, 0, 0), k)
        pose(L, (0, 0, 0), (-90, 0, 0))
        p += pose(L, (c[0], c[1], 7.0), (0, 0, a))
    vue(54, 40, 46, 0, (0, 6, 0))
    lumiere((.80, .92, 1), 2.0, (.35, .70, 1), 8, (.60, .85, 1), 8, (.060, .085, .14))
    for c, k in (((-4, -30, 14), 90), ((23, 16, 12), 60), ((14, 58, 12), 40)):
        point(c, (.35, .72, 1), k, 5)
    fs, im = photo(s), photo(p)
    vue(60, 40)
    ff = photo(feuilles(46, 4, lambda x, z: np.hypot(x * .92 - 3, z) > 50 and not (z < -30 and -38 < x < 30), (26, 46)))
    T = Toile()
    fond(T, (.003, .007, .016), (.012, .034, .056), (.08, .30, .55), (0, 0), 1.0, .9, 4, "nuage")
    sujet(T, fs, None, None, 1.1, 0, 1.2)
    q = [proj([c])[0] for c in ()]
    T.ajoute(flou(im.a, 26) * .85, (.16, .55, 1.25))
    T.ajoute(flou(im.a, 9) * .40, (.22, .75, 1.6))
    sujet(T, im, (1.2, 2.1, 3.0), (1.2, 2.1, 3.0), 1.45, .3, 1.2)
    k, t, _ = trait([(-.55, -.95), (.05, -.25), (.42, .22), (.28, .95)], [.10, .16, .10, .02], 24)
    T.ajoute(np.clip(k, 0, 1) ** 1.4 * .22, (.35, .85, 1.6))
    sujet(T, ff, (.45, 1.0, 1.7), (.45, 1.0, 1.7), .95, .9, 1.1)
    etincelles(T, 44, (.05, -.05), 1.0, LUNE_C, 5, 80, .8, .0055, .035, 2.0)
    fini(T, "p13_P")


def s0():
    """Javelot : le bois blanc et sa lune d'argent percent la nuit."""
    base()
    prepare()
    o = crin_(HY.javelot())
    o = [q for q in o if getV(q)[:, 2].min() > -56]
    pose(o, (0, 0, -90), (0, 0, 90))
    pose(o, (0, 0, 0), (0, 0, -18))
    pose(o, (0, 0, 0), (26, 0, 0))
    pose(o, (13, 0, 13), (0, 46, 0), .92)
    vue(48, 40)
    lumiere((1, .98, .95), 2.8, (.35, .70, 1), 9, (.60, .85, 1), 8, (.085, .105, .16))
    im = photo(o)
    T = Toile()
    d = np.array((.72, .69))
    n = np.array((-d[1], d[0]))
    q = np.array((.42, .40))
    fond(T, (.004, .008, .024), (.020, .050, .115), (.14, .40, .85), q, 1.15, .9, 5, (44,))
    pleine_lune(T, (.36, .34), .46, .62)
    for k, w, c in ((0, .15, 1.0), (.18, .06, .9), (-.18, .06, .9), (.38, .028, .8), (-.38, .028, .8)):
        I_, t, _ = trait([q - d * 1.9 + n * k * .5, q - d * .8 + n * k, q - d * .05 + n * k * .8], [.004, w, w * .4], 14)
        T.ajoute(rampe(np.clip(I_, 0, 1) * (.3 + .7 * t), LUNES) * sstep(0, .3, I_)[..., None] * .7 * c)
    sujet(T, im, (1.0, 1.9, 3.0), (1.3, 2.2, 3.0), 1.45, .9, 1.15)
    p = q + d * .42
    halo(T, p, .14, (1.6, 2.4, 3.0), 1.0, 1.3)
    etincelles(T, 60, p, 1.6, LUNE_C, 3, 224, .45, .006, .11, 2.2)
    fini(T, "p13_0")


def s1():
    """Collet cache : un noeud de fil d'argent attend sous les feuilles."""
    base()
    prepare()
    mk("feuille", (.016, .076, .074), .5, lo=.4, hi=2.2, edge=.9, scale=.05, ao=9, cavity=.9)
    mk("nerv", (.055, .165, .150), .5, lo=.6, hi=1.6, edge=1.1, scale=.05, ao=6, cavity=.9)
    mk("fil_", (.520, .600, .720), .25, 1.0, lo=.45, hi=1.7, edge=1.8, scale=.05, ao=6, cavity=.9)
    gemme("vif", (.020, .14, .46), (.22, .66, 1.0), (.94, .99, 1), 2.2, .05, .12, .4)
    a = np.linspace(-.30, 2 * PI - .30, 90)
    A = np.stack([np.cos(a) * 30, 3 * np.sin(a * 2), np.sin(a) * 26 - 5], 1)
    o = []
    for d in range(3):                                                         # trois brins tordus
        q = a * 13 + d * 2 * PI / 3
        u = A - (0, 0, -5)
        u = u / np.linalg.norm(u, axis=1)[:, None]
        o.append(tu(A + u * (np.cos(q) * 1.9)[:, None] + np.stack([0 * q, np.sin(q) * 1.9, 0 * q], 1), 1.75, 8, "fil_"))
    bout = [A3(28.7, 0, -12.5), A3(36, -2, -2), A3(38, -3, 16), A3(48, -4, 40), A3(66, -6, 70)]
    for d in range(2):
        t = np.linspace(0, 1, 60)
        P = spline(np.array(bout), 60)
        o.append(tu(P + np.stack([np.cos(t * 40 + d * PI) * 1.5, np.sin(t * 40 + d * PI) * 1.5, 0 * t], 1), 1.6, 8, "fil_"))
    for z, r in ((-13.5, 4.6), (-9.5, 5.2), (-5.5, 4.6)):                       # noeud coulant
        b = np.linspace(0, 2 * PI, 25)
        c = A3(30.0 + (z + 13.5) * .5, -1, z)
        o.append(tu(c + np.stack([np.cos(b) * r, np.sin(b) * r, np.cos(b) * 1.2], 1), 1.6, 8, "fil_"))
    for t in (.16, .34, .52, .70, .88):                                        # perles et griffes de lune
        k = int(t * 89)
        o.append(H.blob(tuple(A[k] + (0, -2.4, 0)), (2.8, 2.6, 2.8), "vif", sub=3))
        u = A3(-A[k][0], 0, -5 - A[k][2])
        u = u / np.linalg.norm(u)
        o.append(tu([A[k], A[k] + u * 5, A[k] + u * 10.5 + (0, -2, 0)], [1.7, 1.4, .1], 6, "griffe" if "griffe" in M else "argent", 10))
    pose(o, (-3, 0, 2), (-16, 0, 0), 1.05)
    vue(56, 38)
    lumiere((.90, .96, 1), 2.6, (.35, .70, 1), 9, (.60, .85, 1), 8, (.075, .10, .15))
    point((-3, -8, 0), (.35, .72, 1), 40, 6)
    dos = feuilles(40, 7, lambda x, z: True, (26, 46), y=(20, 44))
    dev = feuilles(20, 9, lambda x, z: z < -24 - .10 * abs(x) or (x < -40 and z < 10) or (x > 44 and z < 0), (30, 48), y=(-26, -10))
    fd, im, fv = photo(dos), photo(o), photo(dev)
    T = Toile()
    c = proj([(-3, 0, -3)])[0]
    fond(T, (.003, .007, .016), (.012, .034, .056), (.08, .30, .55), c, 1.0, .9, 4, "nuage")
    sujet(T, fd, (.20, .50, .9), (.20, .50, .9), .62, .4)
    halo(T, c, .40, (.22, .62, 1.35), .95, 1.7, .86)
    sujet(T, im, (1.2, 2.1, 3.0), (1.2, 2.1, 3.0), 1.5, .9, 1.2)
    sujet(T, fv, (.45, 1.0, 1.7), (.45, 1.0, 1.7), .95, .9, 1.1)
    halo(T, c, .24, (.5, 1.1, 2.0), .5, 1.7)
    etincelles(T, 40, c, .8, LUNE_C, 5, None, .8, .0055, .03, 2.0)
    fini(T, "p13_1")


def s2():
    """Chant de lune : le croissant verse une lumiere qui referme les plaies."""
    base()
    prepare()
    gemme("lun", (.10, .26, .56), (.50, .80, 1.0), (.97, 1, 1), 1.5, .040, .14, .7)
    a = np.radians(np.linspace(118, 402, 70))
    t = np.linspace(0, 1, 70)
    w = np.sin(t * PI) ** .72
    ex = np.stack([np.cos(a) * 36, np.sin(a) * 36], 1)
    q = np.stack([-math.cos(math.radians(80)) * 0 + np.cos(a) * (36 - 21 * w), np.sin(a) * (36 - 21 * w)], 1)
    o = [relief(np.r_[ex, q[::-1]], 7.5, "lun", .75, .6, base_=.8, faces=30000)]
    b = np.radians(np.linspace(126, 394, 60))
    s_ = np.sin(np.linspace(0, 1, 60) * PI) ** .72
    o.append(tu(np.stack([np.cos(b) * (36 - 10.5 * s_), np.full(60, -7.6), np.sin(b) * (36 - 10.5 * s_)], 1), np.interp(np.linspace(0, 1, 60), [0, .2, .8, 1], [.2, 1.1, 1.1, .2]), 6, "argent"))
    pe = [H.blob((9, -4, 4), (6.4, 6.0, 6.4), "lune2", sub=4)]
    for i in range(6):
        c = 2 * PI * i / 6
        pe.append(tu([(9 + math.cos(c) * 8, -4, 4 + math.sin(c) * 8), (9 + math.cos(c) * 11, -5, 4 + math.sin(c) * 11), (9 + math.cos(c) * 16, -4, 4 + math.sin(c) * 16)], [.8, 2.0, .1], 5, "argent", 10, False))
    pose(o + pe, (0, 0, 6), (0, 24, 0), 1.0)
    vue(52, 34)
    lumiere((1, .98, .95), 2.7, (.35, .70, 1), 8, (.70, .90, 1), 8, (.10, .125, .19))
    im = photo(o + pe)
    T = Toile()
    c = proj([(0, 0, 6)])[0]
    fond(T, (.005, .010, .030), (.024, .058, .130), (.16, .46, .90), c, 1.2, .9, 6, "spirale", 1.2)
    rayons(T, c, (.7, 1.3, 2.2), .8, 4, 6, 1.1)
    for i, (R, k) in enumerate(((.98, .55), (.80, .6))):                         # les ondes du chant
        anneau(T, c, R, .035, LUNE_C, 1.0, k, 3 + i, .7)
    for i, (x0, l, s) in enumerate(((-.62, .9, 1), (-.30, .7, -1), (.05, .8, 1), (.38, .65, -1), (.68, .95, 1))):       # rubans de lumiere qui montent
        k, t_, z = trait([(x0, -1.05), (x0 + .07 * s, -.80), (x0 - .06 * s, -.80 + l * .30), (x0 + .04 * s, -.80 + l * .62)], [.040, .060, .034, .003], 22)
        T.ajoute(rampe(np.clip(k, 0, 1) * (1 - .6 * t_), LUNES) * sstep(0, .3, k)[..., None] * .75)
    halo(T, c, .50, (.35, .80, 1.5), .6, 1.7)
    sujet(T, im, (1.2, 2.1, 3.0), (1.4, 2.2, 3.0), 1.25, .85, 1.25)
    halo(T, proj([(9, 0, 10)])[0], .15, (1.8, 2.4, 3.0), .8, 1.5)
    etincelles(T, 66, (0, -.5), 1.4, LUNE_C, 7, 90, .5, .0065, .025, 2.3)
    fini(T, "p13_2")


def s3():
    """Peau-de-Lune : devant la pleine lune, la chasseuse a deja le visage du lynx."""
    base()
    prepare()
    mats_lynx()
    o, yeux = tete_lynx()
    o += yeux
    pose(o, (0, 0, -4), (4, 0, -13), 1.13)
    vue(50, 34)
    lumiere((.92, .96, 1), 2.6, (.35, .70, 1), 10, (.60, .85, 1), 10, (.075, .095, .15))
    im = photo(o)
    T = Toile()
    fond(T, (.003, .007, .022), (.014, .040, .100), (.12, .36, .80), (0, .05), 1.2, .95, 5, "spirale", 1.5)
    pleine_lune(T, (.02, .10), .80, .85)
    for i, (R, a0, a1, w) in enumerate(((.99, 250, 80, .20), (.99, 70, -100, .20))):
        arc(T, (.02, .08), R, a0, a1, w, LUNES, 1.0, 0, i + 3, .9, 1.1, .85)
    sujet(T, im, (1.2, 2.1, 3.0), (1.2, 2.1, 3.0), 1.12, 1.0, 1.2)
    for q in yeux:
        halo(T, proj([getV(q).mean(0)])[0], .13, (.12, .65, 1.5), .6, 1.6)
    etincelles(T, 50, (0, 0), 1.3, LUNE_C, 5, None, .5, .0055, .05, 2.0, .5)
    fini(T, "p13_3")


def s4():
    """Morsure : la gueule se referme, crocs de lune en haut et en bas."""
    base()
    prepare()
    mats_lynx()
    mk("gencive", (.110, .030, .060), .3, lo=.5, hi=2.0, edge=1.4, scale=.06, ao=9, bump=.2, bump_scale=.3, cavity=.9)
    o, g = [], []
    for s in (1, -1):                                                          # s = 1 : machoire du haut
        z0 = s * 41
        arcz = lambda x: z0 - s * (x / 52) ** 2 * 15
        X_ = np.linspace(-52, 52, 40)
        g.append(tu(np.stack([X_, -4 + (X_ / 52) ** 2 * 22, arcz(X_) + s * 6], 1), 12.5, 12, "gencive"))
        for x, l, r_ in ((-22, 45, 7.6), (22, 45, 7.6), (-7.6, 17, 4.4), (7.6, 17, 4.4), (0, 13, 3.2), (-35, 23, 6.0), (35, 23, 6.0), (-46, 17, 5.4), (46, 17, 5.4)):
            if s < 0:
                x, l = x * .82, l * .86
            y = -9 + (x / 52) ** 2 * 22
            z = arcz(x)
            o.append(tu([(x, y, z + s * 5), (x, y - 2.5, z - s * l * .40), (x * .96, y - 1.5, z - s * l * .78), (x * .90, y + 1.5, z - s * l)], [r_ * .95, r_, r_ * .58, .15], 9, "griffe", 22))
            g.append(H.blob((x, y + .6, z + s * 1.5), (r_ * 1.28, r_ * .9, r_ * .9), "gencive", sub=3))
    pose(o + g, (0, 0, 0), (0, 8, -10), .98)
    vue(50, 40)
    lumiere((.96, .98, 1), 2.8, (.35, .70, 1), 9, (.60, .85, 1), 9, (.080, .095, .15))
    point((0, 20, 0), (.35, .72, 1), 200, 8)
    im = photo(o + g)
    T = Toile()
    fond(T, (.003, .006, .018), (.014, .040, .100), (.16, .50, 1.0), (0, 0), 1.25, .75, 3, "spirale", 1.8)
    rayons(T, (0, 0), (.7, 1.5, 2.6), 1.1, 4, 6, 1.0)
    halo(T, (0, 0), .40, (.35, 1.0, 2.0), 1.0, 1.6, .7)
    k, t, _ = trait([(-1.05, .06), (-.4, -.04), (.3, .05), (1.05, -.05)], [.01, .055, .055, .01], 24)
    T.ajoute(np.clip(k, 0, 1) ** 1.2 * 1.1, (1.0, 2.0, 3.0))
    sujet(T, im, (1.1, 2.0, 3.0), (1.2, 2.1, 3.0), 1.30, .8, 1.25)
    for x, a in ((-.42, 62), (.42, 118), (-.36, -58), (.36, -122)):              # le croc fend l'air
        u = np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))
        k, t, _ = trait([(x, 0) - u * .02, (x, 0) + u * .5], [.022, .002], 2)
        T.ajoute(np.clip(k, 0, 1) * .6, (.8, 1.7, 2.8))
    etincelles(T, 60, (0, 0), 1.1, LUNE_C, 6, None, .5, .006, .08, 2.3, .15)
    fini(T, "p13_4")


def corps_lynx():
    """Le lynx de profil, en pleine detente : epaules hautes, tete large, queue courte, mouchetures et croissants."""
    v = Vol((-68, -20, -48), (70, 20, 46), .7)
    for p, q in (([(-24, 0, 0), (-4, 0, 4), (16, 0, 7)], [10.5, 9.2, 11.0]), ([(20, 0, 9), (34, 0, 18)], [10.5, 8.6]),
                 ([(20, -5, 5), (30, -8, -4), (42, -8, -3), (53, -8, -1)], [8.0, 5.8, 4.4, 4.2]),
                 ([(18, 5, 4), (28, 8, -11), (39, 8, -15), (47, 8, -17)], [7.6, 5.4, 4.2, 4.0]),
                 ([(-25, -5, -2), (-33, -8, -16), (-46, -8, -17), (-55, -8, -26)], [11.0, 8.2, 4.6, 4.0]),
                 ([(-23, 5, -3), (-25, 8, -19), (-38, 8, -25), (-45, 8, -35)], [10.0, 7.4, 4.4, 3.8]),
                 ([(-32, 0, 5), (-41, 0, 11), (-46, 0, 18)], [4.8, 4.6, 3.8])):
        v.add(limb(p, q, 5 * (len(p) - 1) + 1), 2.4)
    for c, r_, k, a in (((21, 0, 5), (12, 9.6, 12.5), 3, 0), ((39, 0, 21), (10.5, 9.2, 9.4), 2, 0), ((48.5, 0, 17.0), (6.0, 5.4, 4.8), 2, 0), ((58, -8, -.6), (6.4, 5.0, 4.4), 1.5, 0), ((51, 8, -18), (6.2, 5.0, 4.2), 1.5, 0),
                        ((-58, -8, -30), (4.6, 4.6, 6.4), 1.5, 40), ((-48, 8, -39), (4.4, 4.4, 6.2), 1.5, 40)):
        v.add(ell(c, r_, rot(0, a, 0)), k)
    v.add(limb([(43, -4, 26.0), (47, -4.6, 24.6)], [2.4, 1.8]), 1.2)
    o = [taille_(v, 4.6, faces=60000)]
    r = np.random.default_rng(6)
    for x, z, s in ((-28, 5, 2.0), (-34, -2, 1.8), (-21, 2, 1.5), (-15, 7, 1.9), (-9, 2, 1.5), (-3, 7.5, 1.8), (3, 3, 1.4), (9, 8, 1.7), (-24, -9, 1.7), (-31, -13, 1.6), (-41, -17, 1.3), (12, 0, 1.4), (26, -2, 1.5), (34, -5, 1.2), (43, -3.2, 1.0), (-17, -4, 1.3)):
        q = v.onto(v.D, np.array([(x, 0.0, z)]), (0, -1, 0), 0, 40)[0]
        o.append(place(H.blob((0, 0, 0), (s * 1.35, .7, s), "noir_", sub=2), tuple(q), (0, r.uniform(-40, 40), 0)))
    o += [trace_(v, [(-36, 3), (-31, -4), (-24, -6.5), (-18, -3)], [.1, 1.6, 1.6, .1], "vif_", .2), trace_(v, [(13, 14), (16, 6), (22, 2), (28, 3)], [.1, 1.6, 1.6, .1], "vif_", .2),
          trace_(v, [(-7, 11), (-2, 9.6), (4, 10.4)], [.1, 1.2, .1], "vif_", .2), trace_(v, [(38, 29), (42, 25.6), (46.5, 25.4)], [.1, 1.2, .2], "vif_", .2)]
    e = place(H.blob((0, 0, 0), (2.5, 1.5, 1.7), "oeil", sub=3), (0, 0, 0), (0, 14, 0))
    q = v.onto(v.D, np.array([(45.0, 0.0, 21.2)]), (0, -1, 0), -.4, 40)[0]
    oeil = place(e, tuple(q))
    o += [trace_(v, [(41.0, 22.6), (45.0, 23.3), (48.6, 20.8)], [.3, .9, .3], "noir_", .1), trace_(v, [(35.5, 21.5), (41.0, 20.0), (45, 19.0), (48.6, 20.0)], [.2, .9, .8, .3], "noir_", .1)]
    o += [H.blob((54.2, 0, 18.6), (1.6, 2.4, 1.5), "nez", sub=2), trace_(v, [(54, 14.6), (50, 13.6), (46, 15.0)], [.3, .5, .1], "noir_", .05)]
    F = []
    oreille(F, (34.5, 5, 28), (-.40, .10, 1), 13.5, 4.6, (.35, -1, 0))
    oreille(F, (36.0, -5.5, 27.5), (-.30, -.05, 1), 14.5, 5.2, (.35, -1, 0))
    for k, (x0, l, w, m) in enumerate(((26, 15, 4.2, 7), (31, 13, 3.8, 7), (36, 10, 3.2, 6))):      # collerette de profil
        for i in range(m):
            z = 25 - i * 3.3 - k
            y = v.onto(v.D, np.array([(x0 - .2 * i, 0.0, z)]), (0, -1, 0), .2, 40)[0][1]
            y = y if y > -18 else -6
            c = (SO * 1.6, GR * .8, GR * 1.15)[k]
            meche_(F, (x0 - .2 * i, y, z), (-1, -.12, -.35 - .13 * i), l * r.uniform(.85, 1.15), w, c, mele(c, CL, (.45, .72, .95)[k]), (.1, -1, .1), .08, .9)
    for i in range(15):                                                        # criniere de l'echine, hanche, queue
        x = 24 - i * 4.0
        z = v.onto(v.D, np.array([(x, 0.0, 0.0)]), (0, 0, 1), .0, 44)[0][2]
        z = z if abs(z) < 40 else 14
        c = GR * r.uniform(.7, 1.1)
        meche_(F, (x, -1.5 * (i % 2), z - .8), (-1, 0, .34), r.uniform(8, 11), 3.0, c, mele(c, CL, .85), (0, -.8, .6), .05, .8)
    for i in range(6):
        meche_(F, (-44 - i * .5, -2 + (i % 3) * 1.5, 13 + i * 1.6), (-.5, 0, 1), 7.5, 2.6, GR, SO, (0, -1, 0), 0, .4)
    o += crin_(F)
    for x, y, z in ((62, -8, -1.6), (55, 8, -19)):                             # griffes dehors
        for q in (-3.0, -1.0, 1.0, 3.0):
            o.append(tu([(x, y + q, z + .6), (x + 4.0, y + q * 1.2, z + .4), (x + 7.0, y + q * 1.3, z - 3.4)], [1.4, 1.1, .1], 6, "griffe", 10))
    return o, oeil


def s5():
    """Bond : le lynx de lune jaillit, griffes en avant."""
    base()
    prepare()
    mats_lynx()
    o, oeil = corps_lynx()
    o.append(oeil)
    pose(o, (0, 0, 0), (0, 0, -12))
    pose(o, (0, 0, 0), (0, -20, 0), .76)
    vue(52, 34)
    lumiere((.92, .96, 1), 2.8, (.35, .70, 1), 10, (.60, .85, 1), 9, (.085, .105, .16))
    im = photo(o)
    T = Toile()
    fond(T, (.003, .007, .022), (.014, .040, .100), (.12, .36, .80), (.2, .2), 1.15, .95, 7, (24,))
    pleine_lune(T, (.20, .26), .58, .62)
    d = np.array((math.cos(math.radians(22)), math.sin(math.radians(22))))
    n = np.array((-d[1], d[0]))
    L = []
    for k, w, l in ((.10, .13, 1.25), (-.08, .11, 1.15), (-.26, .07, 1.0), (.26, .06, 1.0)):
        p = np.array((-.10, -.06)) + n * k
        L.append(([p + d * .25, p - d * l * .35 + n * .03, p - d * l * .7 - n * .04, p - d * l], [w * .5, w, w * .6, .004]))
    feu(T, L, LUNES, 3, .05, .75, 2.4, .5, .5, .82)
    arc(T, (-.05, -.30), 1.02, 172, 62, .16, LUNES, .80, 14, 5, .8, 1.0, .7)
    sujet(T, im, (1.2, 2.1, 3.0), (1.2, 2.1, 3.0), 1.18, .95, 1.2)
    halo(T, proj([getV(oeil).mean(0)])[0], .07, (.3, 1.2, 2.4), .8, 1.5)
    etincelles(T, 56, (.1, .1), 1.3, LUNE_C, 5, 202, .4, .006, .11, 2.1)
    fini(T, "p13_5")


def s6():
    """Coup de griffes : quatre sillons de lune dechirent la nuit."""
    base()
    prepare()
    mats_lynx()
    v = Vol((-34, -30, -30), (34, 60, 36), .7)
    v.add(limb([(0, 54, 27), (0, 26, 15), (0, 8, 4)], [11.5, 11.5, 12.0]), 2)
    v.add(ell((0, -1, -1), (18.5, 14, 11.5)), 4)
    B_ = [(-17.5, -10, -6), (-6.3, -17, -2), (6.3, -17, -2), (17.5, -10, -6)]
    for x, y, z in B_:
        v.add(ell((x, y, z), (6.0, 9.0, 7.0)), 1.0)
        v.add(ell((x * 1.02, y - 6.5, z - 1.0), (4.3, 4.6, 4.8)), .8)
    o = [taille_(v, 4.2)]
    for x, z, s in ((-9, 10, 2.0), (3, 13, 2.2), (11, 7, 1.8), (-2, 5, 1.6), (-14, 2, 1.5), (16, 0, 1.4), (6, 2, 1.4)):
        q = v.onto(v.D, np.array([(x, 0.0, z)]), (0, -1, 0), 0, 60)[0]
        o.append(place(H.blob((0, 0, 0), (s * 1.3, .8, s), "noir_", sub=2), tuple(q), (0, 20 * x % 90, 0)))
    o.append(trace_(v, [(-12, 14), (-6, 8.4), (0, 7), (6, 8.4), (12, 14)], [.1, 1.5, 2.1, 1.5, .1], "vif_", .25, n=30))
    F, r = [], np.random.default_rng(4)
    for k, (z0, l, w) in enumerate(((31, 17, 5.0), (25, 15, 4.6), (19, 12, 4.0))):   # manchette de fourrure en trois rangs
        for i in range(9):
            a = math.radians(-100 + 200 * (i + .5 * (k % 2)) / 8)
            y = 34 - (31 - z0) * 1.9
            p = (math.sin(a) * 13.0, y - math.cos(a) * 12.0, z0 - 3 + math.cos(a) * 1.0)
            c = (SO * 1.6, GR * .8, GR * 1.15)[k]
            meche_(F, p, (math.sin(a) * .5, -.75, -.62), l * r.uniform(.85, 1.15), w, c, mele(c, CL, (.45, .72, .95)[k]), (math.sin(a) * .7, -.7, .7), 0, 1.0)
    o += crin_(F)
    g = []
    for x, y, z in B_:
        g.append(tu([(x, y - 7, z + .5), (x * 1.05, y - 14.5, z - 1), (x * 1.10, y - 19.5, z - 9), (x * 1.08, y - 18, z - 22)], [3.5, 3.6, 2.5, .15], 9, "griffe", 24))
    pose(o + g, (0, 0, 0), (30, 0, 0))
    pose(o + g, (15, 0, 15), (0, 40, 0), .92)
    vue(50, 40)
    lumiere((.92, .96, 1), 2.8, (.35, .70, 1), 10, (.60, .85, 1), 9, (.085, .105, .16))
    im = photo(o + g)
    T = Toile()
    fond(T, (.003, .007, .022), (.014, .040, .100), (.12, .36, .80), (-.1, -.1), 1.15, .9, 9, (50,))
    d = np.array((-.66, -.75))
    n = np.array((-d[1], d[0]))
    for i, (k, w, l) in enumerate(((-.40, .070, 1.25), (-.14, .095, 1.5), (.13, .090, 1.45), (.39, .062, 1.15))):       # sillons courbes
        c = np.array((.22, .24)) + n * k
        P = [c - d * .22 + n * .10, c + d * l * .30 + n * .02, c + d * l * .66 + n * .03, c + d * l + n * .14]
        q, t, _ = trait(P, [.012, w * 1.0, w * .8, .003], 26)
        T.ajoute(flou(np.clip(q, 0, 1), 12) * .8, (.18, .60, 1.5))
        T.assombrit(sstep(-.35, .05, q) * .75)
        T.couvre(rampe(np.clip(np.clip(q, 0, 1) ** .55 * (1.05 - .3 * t), 0, 1), LUNES), sstep(0, .14, q))
    sujet(T, im, (1.2, 2.1, 3.0), (1.2, 2.1, 3.0), 1.15, 1.0, 1.2)
    for q in g:
        V = getV(q)
        halo(T, proj([V[V[:, 2].argmin()]])[0], .06, (1.2, 2.1, 3.0), .9, 1.4)
    etincelles(T, 60, (-.1, -.1), 1.2, LUNE_C, 5, 229, .5, .006, .10, 2.2)
    fini(T, "p13_6")


SORTS = {"P": sP, "0": s0, "1": s1, "2": s2, "3": s3, "4": s4, "5": s5, "6": s6}

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p13_" + q for q in SORTS], "sorts_ysra", 4)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
