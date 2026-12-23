"""Les cinq icones de Cheneval (256 x 256) : P Seve, A Coup de tronc, Z Racines avancantes, E Gland eveille, R Foret en marche.

Lancer : pool.ps1 -Max 2 'sorts_cheneval:p26_P p26_0 p26_1' 'sorts_cheneval:p26_2 p26_3'      puis 'sorts_cheneval:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y
import h_cheneval as hc

I.vecu = sys.modules["vecu"]
SEVE = [(0, (.030, .008, .001)), (.28, (.32, .075, .005)), (.55, (1.10, .34, .025)), (.82, (2.2, .95, .14)), (1, (3.0, 2.0, .75))]
ECORCE, ECLAIR, FENTE = np.array((.150, .088, .052)), np.array((.480, .310, .170)), np.array((.020, .010, .010))
MOUSSE = np.array((.150, .190, .040))


def matieres_():
    base(fer_=((.100, .100, .115), dict(rough=.42, metal=.9, edge=2.0, scale=.06, ao=6, bump=.1, cavity=.9)), braise=((1.0, .34, .030), dict(glow=1, hi=2.0)))
    gemme("ambre", (.30, .055, .003), (1.0, .36, .025), (1, .80, .34), 1.7, .045, .06, .6)
    I.nacre("ecorce", 1.0, .72)
    for q in M["ecorce"].node_tree.nodes:
        if q.type == "BSDF_PRINCIPLED":
            q.inputs["Coat Weight"].default_value = 0
    M["crin"] = M["ecorce"]


def peint_(o, c, lueur=0.0):
    """Couleurs assombries : l'ecorce reste brune sous des lampes fortes."""
    return hc.peint(o, np.clip(np.asarray(c, float), 0, 1) ** 1.35 * .62, lueur)


def fini(T, nom):
    """Etalonnage : l'ambre tire vers le roux, jamais vers le citron."""
    l = T.C.max(2)[..., None]
    T.C = (T.C * np.array((1.0, .76, .66), np.float32) * (1 - .10 * sstep(.2, 1.0, l))).astype(np.float32)
    I.fini(T, nom)


def bois(P, R, seed=0, n=190, seg=60, prof=.24, cannel=7, clair=1.0, mousse=0.0, bout=None, tors=.35):
    """Racine sculptee : cannelures qui filent et se rejoignent, crevasses sombres, aretes claires."""
    P = spline(np.asarray(P, float), n)
    r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R)
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    A = np.zeros_like(P)
    a = np.cross(T_[0], (.3, 1, .2))
    for i in range(n):
        a = a - T_[i] * (a @ T_[i])
        a /= np.linalg.norm(a)
        A[i] = a
    B_ = np.cross(T_, A)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] / max(r.max(), 1)
    th = np.linspace(0, 2 * PI, seg, endpoint=False)
    L_, TH = np.meshgrid(l, th, indexing="ij")
    Q = np.stack([np.cos(TH) * 1.3, np.sin(TH) * 1.3, L_ * .35], -1).reshape(-1, 3)
    w = fbm(Q, 3, seed + 1).reshape(n, seg)
    f = fbm(Q * (3.2, 3.2, 2.2), 3, seed + 2).reshape(n, seg)
    q = np.abs(np.sin((TH + L_ * tors) * cannel / 2 + 3.2 * w + .8 * f))
    h = q ** .6 * (1 - .55 * np.clip(-f * 3.2 - .35, 0, 1))
    k = 1 + prof * (h - .62) + .16 * w
    V = P[:, None] + (A[:, None] * np.cos(TH)[..., None] + B_[:, None] * np.sin(TH)[..., None]) * (r[:, None] * k)[..., None]
    F = [(i * seg + j_, i * seg + (j_ + 1) % seg, (i + 1) * seg + (j_ + 1) % seg, (i + 1) * seg + j_) for i in range(n - 1) for j_ in range(seg)] + [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    o = mesh("bois", V.reshape(-1, 3), F, M["ecorce"])
    N = getN(o)
    h, f, w = h.ravel(), f.ravel(), w.ravel()
    c = FENTE + (ECORCE * clair * 1.25 - FENTE) * sstep(.12, .55, h)[:, None]
    c = c + (ECLAIR * clair - c) * (sstep(.72, 1.0, h) * np.clip(.55 + 1.6 * f, 0, 1))[:, None]
    if bout is not None:
        t = np.repeat(np.linspace(0, 1, n), seg)
        c = c + (np.asarray(bout) - c) * (sstep(.72, 1, t) * .85)[:, None]
    if mousse:
        c = c + (MOUSSE * (1 + 1.5 * np.clip(f, 0, 1))[:, None] - c) * (sstep(.1, .75, N[:, 2] + 1.2 * w) * mousse)[:, None]
    return peint_(o, c)


def eclat_(c, r, seed):
    """Eclat d'ecorce qui vole."""
    g = np.random.default_rng(seed)
    d = g.normal(0, 1, 3)
    d /= np.linalg.norm(d)
    return bois([np.asarray(c) - d * r, np.asarray(c) + g.normal(0, .1, 3) * r, np.asarray(c) + d * r], [r * .18, r * .42, r * .10], seed, 26, 9, .3, 3, 1.3)


def feuille_(L, seed=1):
    return hc.feuilles([(np.asarray(p, float), np.asarray(d, float) / np.linalg.norm(d), np.asarray(h, float) / np.linalg.norm(h), l, np.asarray(c)) for p, d, h, l, c in L], seed)


def p26_P():
    """Seve : une grosse goutte d'ambre coule de l'ecorce fendue, une feuille prise dedans."""
    matieres_()
    o = [bois([(-92, 10, 46), (-46, 2, 40), (0, 0, 47), (48, 4, 40), (92, 14, 52)], [25, 23, 21, 22, 26], 3, 230, 90, .26, 9, 1.15, .95)]
    o.append(bois([(-34, -8, 44), (-52, -16, 22), (-50, -18, -2), (-60, -14, -24)], [11, 7.5, 4.5, .3], 8, 110, 36, .26, 5, 1.3))
    o.append(bois([(40, -6, 40), (56, -14, 20), (52, -16, 4)], [10, 6, .3], 9, 90, 34, .26, 5, 1.3))
    v = Vol((-34, -34, -66), (34, 26, 66), .62)
    v.add(ell((0, -14, -27), (25, 21, 26)), 1)
    v.add(limb([(0, -14, -20), (0, -16, 6), (1, -19, 26), (-3, -20, 44)], [20, 9.5, 6.0, 7.5], 24), 9)
    v.add(limb([(-3, -20, 46), (-15, -19, 38), (-19, -17, 27)], [6, 4.4, 2.6], 14), 4)
    v.add(limb([(0, -20, 48), (12, -20, 42), (15, -18, 34)], [5, 3.8, 2.2], 14), 4)
    g = v.mesh(v.D, M["ambre"], 60000)
    fl = feuille_([((-1, -36, -46), (.18, 0, 1), (0, -1, 0), 40, (1.0, .74, .30))], 3)
    P = getV(fl)
    setV(fl, P - (0, 1, 0) * (((P[:, 0]) ** 2 + (P[:, 2] + 27) ** 2) * -.010)[:, None])
    hc.peint(fl, get_col(fl, "peint")[:, :3] * (.30, .10, .05), 0)
    fis = tu([(-8, -23, 52), (-3, -24, 46), (3, -23, 53), (9, -21, 57)], [.3, 4.2, 3.6, .2], 8, "braise", 20)
    vue(60, 36)
    lumiere((1, .92, .78), 2.6, (1, .45, .08), 8, (1, .60, .20), 9, (.105, .085, .080))
    point((0, -34, -26), (1, .42, .05), 9, 6)
    im = photo(o)
    ig = photo([g, fis, fl])
    T = Toile()
    fond(T, (.008, .005, .004), (.060, .030, .010), (.72, .24, .020), (0, -.25), 1.15, .85, 4, "rayons")
    rayons(T, (0, -.30), (2.0, .80, .10), .60, 6, 6, 1.1)
    sujet(T, im, (2.6, 1.0, .20), (2.8, 1.4, .40), 1.35, .85, 1.35)
    halo(T, (0, -.40), .62, (1.7, .55, .05), .95)
    sujet(T, ig, (3.0, 1.5, .35), (3.0, 1.9, .60), 1.10, .55, 1.1)
    halo(T, (0, -.42), .26, (2.0, .95, .16), .45, 1.6)
    halo(T, (-.17, -.24), .070, (3, 2.8, 2.2), 1.5, 1.6)
    halo(T, (.19, -.62), .050, (3, 2.2, 1.2), .8, 1.6)
    anneau(T, (0, -.42), .66, .030, (1, .55, .10), 1.0, .55, 3)
    etincelles(T, 46, (0, -.4), 1.2, SEVE, 6, 90, 1.0, .0060, .05, 2.3, .35)
    fini(T, "p26_P")


def p26_0():
    """Coup de tronc : le poing d'ecorce arrive de face, quatre jointures sciees, l'air se brise autour."""
    matieres_()
    v = Vol((-56, -46, -46), (56, 60, 48), .84)
    v.add(limb([(-24, 14, 4), (24, 14, 4)], [23, 22], 14), 1)
    v.add(limb([(0, 18, 2), (6, 44, 8), (12, 74, 14)], [25, 23, 26], 14), 6)
    F_ = [(-28.5, 9.9, 0), (-9.6, 10.5, 1.5), (9.6, 10.2, .5), (27.6, 9.2, -2)]
    for x, r, dz in F_:                                                                        # quatre doigts replies, vus de face
        v.add(limb([(x * .95, 14, 20 + dz), (x, -13, 21 + dz), (x, -20, 4 + dz), (x, -19, -10 + dz), (x, -4, -20 + dz)], [r * .95, r, r * 1.03, r * .95, r * .8], 30), .2)
    X0 = (-19.0, 0.0, 18.6)
    for x in X0:
        v.sub(limb([(x, 10, 36), (x, -18, 35), (x, -34, 14), (x, -34, -10), (x, -20, -32)], [.6, 2.6, 2.9, 2.6, .6], 30), .5)
    v.add(limb([(-44, 12, 4), (-45, -8, -14), (-30, -25, -25), (-8, -31, -27), (9, -29, -25)], [10.5, 10.5, 10, 9.0, 7.0], 30), .3)
    v.D = np.broadcast_to(v.D, v.n).astype(np.float32).copy()
    ec = hc.Ecorce((4, 0, 0), (10, 76, 14), 9.5, 24.0, .010, 7, 2.2)
    J_, P = hc.bande(v, v.D, 5)
    e, r, q = ec(P)
    k = sstep(4, 18, P[:, 1])                                                                  # l'ecorce sur le bras, du bois use sur les doigts
    fil = fbm(P * (.42, .42, .055), 4, 6)
    v.D[J_] += ((3.6 * (1 - sstep(0, .26, e)) - 2.4 * (r - .5) - 1.0 * q) * k + (1 - k) * (2.0 * np.clip(-fil * 2.2 - .15, 0, 1) - .8 * fil) + .7 * fbm(P * .12, 3, 5)).astype(np.float32)
    f = v.mesh(v.D, M["ecorce"], 150000)
    P, N = getV(f), getN(f)
    e, r, q = ec(P)
    k = sstep(4, 18, P[:, 1])[:, None]
    fil = fbm(P * (.42, .42, .055), 4, 6)
    c = ECORCE * (.85 + .8 * r)[:, None] * 1.25
    c = c + (ECLAIR - c) * (sstep(.16, .55, e + .25 * q) * (.40 + .45 * r))[:, None]
    c = c + (FENTE - c) * sstep(.17, .03, e)[:, None]
    d = np.array((.50, .235, .090)) * (1 + 1.1 * fil)[:, None]
    d = d + (np.array((.82, .50, .22)) - d) * (sstep(.10, .85, N[:, 2]) * .55)[:, None]
    d = d + (FENTE - d) * (np.clip(-fil * 3.0 - .30, 0, 1) * .8)[:, None]
    g = np.min(np.abs(P[:, 0][:, None] - np.array(X0)[None]), 1)
    d = d + (FENTE - d) * (sstep(3.2, .8, g) * (P[:, 2] > -22 + .0 * P[:, 0]) * (P[:, 1] > -27) * .85)[:, None]
    peint_(f, d * (1 - k) + c * k)
    o = [f]
    for i, (x, r, dz) in enumerate(F_):                                                        # jointures sciees : on lit les cernes
        n = np.array((0, -.80, .60))
        ce = hc.cernes(np.array((x, -13, 21 + dz)) + n * (r + .1), n, lambda t, r=r, i=i: r * (.80 + .05 * math.sin(t * 3 + i)), 4, 40, bombe=1.6, seed=i + 2, clair=1.5, sombre=.5)
        for q in ce:
            peint_(q, get_col(q, "peint")[:, :3])
        o += ce
    for y, R in ((40, 27.0), (50, 28.0)):
        a = np.linspace(0, 2 * PI, 49)
        G = np.stack([5 + .12 * (y - 40) + np.cos(a) * R, 0 * a + y, 7 + np.sin(a) * R], 1)
        for h in (-2.2, 0, 2.2):
            o.append(tu(G + (0, h, 0), 2.6, 8, "fer_"))
        o += [H.blob((5 + math.cos(b) * (R + 2.4), y, 7 + math.sin(b) * (R + 2.4)), (2.6,) * 3, "gold", sub=3) for b in np.linspace(0, 2 * PI, 12)[:-1]]
    s = [tu([(x, 0, 32), (x, -17, 29), (x, -25, 12), (x, -25.5, -6), (x, -22, -14)], [.3, 1.0, 1.3, 1.0, .3], 8, "braise", 26) for x in X0]
    pose(o + s, (0, 0, 0), (-7, 0, 0), 1.0)
    pose(o + s, (0, 0, 0), (0, 0, 20), 1.0)
    pose(o + s, (0, 0, -1), (0, -7, 0), 1.0)
    vue(66, 52, 8, 0)
    lumiere((1, .92, .80), 3.0, (1, .45, .08), 10, (1, .62, .25), 9, (.105, .090, .090))
    im = photo(o + s)
    T = Toile()
    p = np.array((0, .02))
    fond(T, (.008, .005, .005), (.060, .032, .014), (.75, .25, .025), p, 1.15, 1.0, 5, "rayons")
    rayons(T, p, (2.3, .90, .12), 1.1, 5, 7, 1.7)
    for R_, k in ((.98, .9), (.80, .5)):
        anneau(T, p, R_, .045, (1, .50, .09), 1.0, k, int(R_ * 30), .6)
    for i in range(16):                                                                        # le choc part dans toutes les directions
        a = math.radians(i * 22.5 + 7 * math.sin(i * 3))
        u = np.array((math.cos(a), math.sin(a)))
        k_, t, _ = trait([p + u * .66, p + u * (1.12 + .22 * math.sin(i * 2.3))], [.050, .003], 9)
        T.ajoute(rampe(np.clip(k_, 0, 1) * (1 - .4 * t), SEVE) * sstep(0, .3, k_)[..., None] * .8)
    sujet(T, im, (3.0, 1.3, .25), (3.0, 1.6, .50), 1.45, .95, 1.4)
    im = photo([eclat_((x, -10, z), r, i) for i, (x, z, r) in enumerate(((50, 40, 9), (54, -34, 10), (18, 53, 7), (22, -54, 8), (-28, 50, 7), (-56, 20, 7), (-50, -46, 9)))])
    sujet(T, im, (2.8, 1.2, .25), (2.8, 1.4, .40), 1.3, .5, 1.2)
    etincelles(T, 64, p, 1.35, SEVE, 7, None, .5, .0065, .12, 2.4, .45)
    fini(T, "p26_0")


def p26_1():
    """Racines avancantes : trois racines jaillissent du sol, pointes en avant."""
    matieres_()
    o = [bois([(-86, 40, -78), (-52, 20, -44), (-26, 0, -34), (0, -14, -4), (22, -26, 10), (52, -40, 50)], [24, 20, 17, 13, 9, .2], 2, 260, 84, .26, 8, 1.2, .5, (.90, .46, .14), .8),
         bois([(-96, 60, -26), (-60, 40, -14), (-34, 26, 14), (-6, 20, 20), (12, 10, 44), (28, 4, 66)], [18, 15, 12, 9, 6, .2], 5, 220, 64, .26, 7, 1.05, .5, (.90, .46, .14), .8),
         bois([(-40, 60, -96), (-14, 40, -62), (14, 24, -50), (36, 12, -22), (58, 4, -18), (80, -8, 4)], [18, 15, 12, 9, 6, .2], 7, 220, 64, .26, 7, 1.05, .5, (.90, .46, .14), .8)]
    o += [bois([(-60, 0, -60), (-44, -16, -26), (-52, -18, 0), (-36, -18, 24), (-40, -16, 40)], [8, 6.5, 5, 3, .2], 11, 150, 36, .26, 5, 1.35, 0, None, 1.0),
          bois([(-34, -10, -70), (-8, -24, -58), (4, -28, -36), (26, -30, -38), (38, -32, -28)], [8, 6.5, 5, 3, .2], 12, 150, 36, .26, 5, 1.35, 0, None, 1.0)]
    m = [eclat_((x, y, z), r, 20 + i) for i, (x, y, z, r) in enumerate(((-64, -20, -30, 9), (-46, -30, -58, 11), (-12, -30, -66, 8), (-70, -10, 8, 7), (8, -30, -56, 6), (36, -20, 38, 5), (-22, 0, 44, 6)))]
    vue(60, 44, 4, 0)
    lumiere((1, .92, .78), 2.8, (1, .42, .06), 10, (1, .60, .20), 10, (.105, .090, .085))
    im, ie = photo(o), photo(m)
    T = Toile()
    c = np.array((-.80, -.80))
    fond(T, (.008, .005, .004), (.055, .030, .012), (.75, .25, .022), (-.45, -.45), 1.25, 1.1, 8, (45,))
    rayons(T, c, (2.2, .85, .10), 1.0, 4, 8, 2.2)
    for x0, y0, x1, y1, w in ((-.9, -.2, .30, .98, .09), (-.3, -.95, .98, .16, .09), (-.95, -.75, .85, .90, .22)):
        q, t, _ = trait([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2), (x1, y1)], [.004, w, .006], 14)
        T.ajoute(rampe(np.clip(q, 0, 1) * (.15 + .60 * t), SEVE) * sstep(0, .3, q)[..., None] * .75)
    sujet(T, im, (2.8, 1.1, .20), (2.8, 1.4, .40), 1.45, .9, 1.4)
    for p, r in ((o[0], .16), (o[1], .11), (o[2], .11)):
        q = proj([getV(p)[-30:].mean(0)])[0]
        halo(T, q, r, (2.8, 1.2, .16), 1.3, 1.5)
        halo(T, q, r * .32, (3, 2.6, 1.7), 1.2, 1.5)
    mm = sstep(-.10, -.95, (X + Y) * .62 + .16 * bruit(X * 2, Y * 2, 3, 6)) * .85
    fumee(T, mm, (.020, .012, .007), (.36, .185, .070), 7, 2.4, (.6, .8), .85, 1.0)
    sujet(T, ie, (2.6, 1.0, .20), (2.8, 1.4, .40), 1.3, .5, 1.2)
    etincelles(T, 60, (-.4, -.4), 1.7, SEVE, 5, 45, .40, .0065, .10, 2.4, .2)
    fini(T, "p26_1")


def p26_2():
    """Gland eveille : un gland aux yeux de braise detale sur ses racines."""
    matieres_()
    v = Vol((-40, -38, -48), (40, 36, 52), .62)
    x, y, z = v.X, v.Y, v.Z
    R = 27.0 * np.clip(1 - np.clip(-(z + 4) / 38, 0, 1) ** 2.3, 0, 1) ** .62 + .1
    noix = np.maximum(np.hypot(x, y) - R, np.maximum(z - 16, -41 - z)) * .75
    noix = np.minimum(noix, np.hypot(np.hypot(x, y), z + 40) - 3.4)
    v.D = np.broadcast_to(noix, v.n).astype(np.float32).copy()
    for s in (1, -1):
        v.sub(ell((s * 11.0, -27, 1.5), (7.6, 7, 5.0), rot(0, s * 24, 0)), 1.0)                # orbites en colere
    v.sub(limb([(-11, -24.5, -12.5), (-5, -26.5, -16.5), (4, -26.5, -16.5), (12, -24, -10.0)], [.4, 1.5, 1.5, .4], 20), .6)
    n_ = v.mesh(v.D, M["ecorce"], 90000)
    P, N = getV(n_), getN(n_)
    a = np.arctan2(P[:, 1], P[:, 0])
    f = fbm(np.stack([np.cos(a) * 4, np.sin(a) * 4, P[:, 2] * .02], 1), 4, 3)
    c = np.array((.52, .185, .045)) * (1 + 1.5 * f)[:, None]
    c = c + (np.array((.95, .52, .16)) - c) * (sstep(-24, 14, P[:, 2]) * .30 + .5 * sstep(.25, .6, f))[:, None]
    d = np.minimum(np.hypot((P[:, 0] - 11) / 8.6, (P[:, 2] - 1.5) / 6.4), np.hypot((P[:, 0] + 11) / 8.6, (P[:, 2] - 1.5) / 6.4))
    b_ = np.abs(P[:, 2] + 17.0 - .10 * P[:, 0] - .040 * P[:, 0] ** 2) + np.maximum(np.abs(P[:, 0]) - 11, 0)
    c = c + (FENTE - c) * (np.maximum(sstep(1.15, .8, d), sstep(2.6, 1.0, b_)) * (P[:, 1] < -8))[:, None]
    peint_(n_, c)
    o = [n_]
    v = Vol((-42, -42, 2), (42, 42, 52), .70)
    dome = np.maximum(np.sqrt((v.X / 33.5) ** 2 + (v.Y / 33.5) ** 2 + ((v.Z - 12) / 25.0) ** 2) - 1, 0) * 26 + np.minimum(np.sqrt((v.X / 33.5) ** 2 + (v.Y / 33.5) ** 2 + ((v.Z - 12) / 25.0) ** 2) - 1, 0) * 26
    v.D = np.broadcast_to(np.maximum(dome, 10.5 - v.Z + .0 * v.X), v.n).astype(np.float32).copy()
    v.add(limb([(0, 0, 34), (2, 0, 44), (9, 0, 50)], [5.5, 3.8, 4.4], 14), 3)
    J_, P = hc.bande(v, v.D, 5)                                                               # ecailles de la cupule, en quinconce
    zz, aa = (P[:, 2] - 10) / 5.2, np.arctan2(P[:, 1], P[:, 0])
    rg = np.floor(zz)
    nb = np.maximum(4, np.round(24 * np.sqrt(np.clip(1 - ((P[:, 2] - 12) / 26) ** 2, .02, 1))))
    u, w = ((aa / (2 * PI) + .5) * nb + .5 * (rg % 2)) % 1 - .5, zz - rg
    v.D[J_] += np.where(P[:, 2] < 35, 2.6 * (np.abs(u) * 2) ** 2.2 - 2.4 * (1 - w) + 1.2, 0).astype(np.float32)
    q = v.mesh(v.D, M["ecorce"], 100000)
    P = getV(q)
    zz, aa = (P[:, 2] - 10) / 5.2, np.arctan2(P[:, 1], P[:, 0])
    rg = np.floor(zz)
    nb = np.maximum(4, np.round(24 * np.sqrt(np.clip(1 - ((P[:, 2] - 12) / 26) ** 2, .02, 1))))
    u, w = ((aa / (2 * PI) + .5) * nb + .5 * (rg % 2)) % 1 - .5, zz - rg
    k = np.clip((1 - w) * 1.1 - (np.abs(u) * 2) ** 2.5 * .9, 0, 1)
    c = ECORCE * .55 + (np.array((.46, .300, .150)) - ECORCE * .55) * k[:, None]
    c = c + (MOUSSE * 1.3 - c) * (sstep(.1, .5, fbm(P * .05, 3, 4) + .010 * (P[:, 2] - 24)) * .6)[:, None]
    peint_(q, c)
    o.append(q)
    co = np.array((.86, .30, .035))
    o.append(feuille_([((7, 0, 48), (.9, -.2, .55), (-.4, -.6, .8), 34, co), ((6, 2, 48), (.25, .3, 1), (-.8, -.6, .1), 27, (.62, .13, .02))], 5))
    y_ = []
    for s in (1, -1):
        y_.append(place(H.blob((0, 0, 0), (6.0, 3.0, 3.5), "braise", sub=4), (s * 11.0, -23.5, 1.2), (0, s * 24, 0)))
        y_.append(place(H.blob((0, 0, 0), (1.3, 1.6, 2.9), "noir_", sub=3) if "noir_" in M else H.blob((0, 0, 0), (1.3, 1.6, 2.9), "void", sub=3), (s * 10.2, -26.0, 1.4)))
        o.append(bois([(s * 2.5, -23.0, 5.5 if s > 0 else 5.0), (s * 11, -26.0, 9.5), (s * 21, -20.0, 15.0)], [1.2, 3.4, .4], 30 + s, 60, 20, .25, 4, .75))    # sourcils d'ecorce
    pose(o + y_, (4, 0, 10), (0, 17, 0), .98)
    J = [[(-6, -8, -14), (-22, -14, -26), (-38, -12, -22), (-50, -10, -34), (-62, -12, -30)], [(8, -10, -16), (26, -16, -26), (24, -14, -42), (34, -18, -54), (48, -20, -52)]]        # jambes en pleine course
    for i, p in enumerate(J):
        o.append(bois(p, [7.5, 5.4, 4.4, 3.8, .3], 40 + i, 130, 36, .26, 5, 1.3))
        e = np.array(p[3], float)
        for a in (-.6, .5):
            o.append(bois([e, e + (7, 0, 3 * a - 1), e + (15, -4, 9 * a - 3)], [3.4, 2.4, .2], 44 + i, 50, 20, .25, 4, 1.3))
    for p in ([(-20, -6, 10), (-36, -14, 6), (-44, -20, 18), (-54, -20, 22)], [(26, -10, 4), (40, -20, 2), (50, -26, 14), (60, -26, 12)]):          # bras de brindille
        o.append(bois(p, [4.6, 3.2, 2.6, .3], 50, 90, 26, .26, 4, 1.3))
    vue(60, 38, 2, 0, (0, 0, 2))
    lumiere((1, .92, .78), 2.8, (1, .45, .08), 9, (1, .62, .22), 10, (.110, .092, .088))
    im = photo(o + y_)
    T = Toile()
    fond(T, (.008, .005, .004), (.060, .034, .012), (.72, .25, .022), (.05, .05), 1.15, .90, 6, (8,))
    halo(T, (.05, .10), .75, (1.5, .50, .05), .75)
    for y0, x1, w in ((.42, -.30, .055), (.12, -.45, .075), (-.14, -.40, .05), (-.42, -.62, .06), (.66, -.25, .03)):               # la course
        q, t, _ = trait([(-1.25, y0 - .03), ((x1 - 1.25) / 2, y0 + .02), (x1, y0)], [.003, w, .006], 14)
        T.ajoute(rampe(np.clip(q, 0, 1) * (.15 + .55 * t), SEVE) * sstep(0, .3, q)[..., None] * .8)
    m = sstep(-.52, -.98, Y + .16 * bruit(X * 2.2, Y * 2.2, 3, 6) + .25 * np.clip(X, -1, 1)) * .95
    fumee(T, m, (.020, .012, .007), (.38, .20, .075), 7, 2.5, (.3, 1), .9, 1.0)
    sujet(T, im, (2.8, 1.2, .20), (3.0, 1.6, .45), 1.45, .9, 1.35)
    for q in (y_[0], y_[2]):
        p = proj([getV(q).mean(0)])[0]
        halo(T, p, .15, (2.8, 1.0, .10), 1.0, 1.5)
        halo(T, p, .045, (3, 2.4, 1.2), .8, 1.6)
    etincelles(T, 46, (-.2, -.2), 1.2, SEVE, 9, 180, .5, .0060, .09, 2.3, .25)
    fini(T, "p26_2")


def p26_3():
    """Foret en marche : une deferlante de racines roule comme une vague."""
    matieres_()
    o, L = [], []
    g = np.random.default_rng(9)
    for i in range(9):                                                                     # la crete : chaque racine monte puis se referme en crochet
        t = i / 8
        y = 34 - 60 * t
        k = 1.0 - .36 * t
        dx = -30 + 7 * math.sin(i * 2.4) + 20 * t
        P = np.array([(-70, 0, -92), (-52, 0, -40), (-40, 0, 6), (-14, 0, 42), (22, 0, 52), (48, 0, 34), (50, 0, 8), (32, 0, 0), (24, 0, 13)], float)
        P = P * (k * (1 + .06 * math.sin(i * 1.7)), 1, k) + (dx + 24 * t, y, -30 * t + 5 * math.sin(i * 3.1))
        P[:, 1] += np.linspace(0, -10, len(P))
        o.append(bois(P, np.array([20, 18, 16, 13.5, 11, 8.5, 6.2, 4.0, .3]) * (.92 - .24 * t), 60 + i, 250, 60, .27, 7, .95 + .35 * t, .75, (.80, .40, .12), .5))
    for i in range(6):                                                                     # ecume de radicelles
        x, z = -58 + 24 * i, -58 + 5 * math.sin(i * 2)
        o.append(bois([(x - 20, -34, -96), (x - 4, -40, z - 6), (x + 12, -42, z + 10 + 3 * i % 7), (x + 26, -40, z - 2), (x + 20, -38, z - 12)], [9, 7.5, 5.5, 3, .2], 80 + i, 150, 40, .27, 5, 1.35, .3, None, .8))
    for i in range(24):                                                                    # feuilles arrachees
        p = np.array((g.uniform(-60, 70), g.uniform(-46, -10), g.uniform(-20, 66)))
        d = g.normal(0, 1, 3) + (1.0, 0, .3)
        L.append((p, d, g.normal(0, .5, 3) + (0, -1, .4), g.uniform(11, 20), ((.86, .30, .035), (.56, .10, .015), (.86, .50, .10))[i % 3]))
    vue(66, 42, 2, 0, (0, 0, -4))
    lumiere((1, .92, .78), 2.4, (1, .42, .06), 8, (1, .55, .14), 13, (.095, .085, .085))
    point((30, 10, 8), (1, .40, .05), 60, 10)
    im, il = photo(o), photo([feuille_(L, 4)])
    T = Toile()
    c = np.array((.36, .06))
    fond(T, (.008, .005, .005), (.060, .030, .014), (.95, .33, .030), c, 1.3, .95, 7, "spirale", 1.2)
    halo(T, c, .62, (2.3, .85, .08), 1.2, 1.7)
    halo(T, c, .20, (3, 2.0, .7), .9, 1.6)
    rayons(T, c, (2.3, .90, .10), .9, 6, 7, 1.5)
    sujet(T, im, (2.4, .85, .12), (3.0, 1.5, .35), 1.45, .9, 1.4)
    m = sstep(-.55, -1.0, Y + .16 * bruit(X * 2, Y * 2, 3, 6)) * .95
    fumee(T, m, (.018, .010, .006), (.42, .20, .065), 7, 2.5, (.6, .8), .9, 1.0)
    sujet(T, il, (2.6, 1.0, .15), (3.0, 1.5, .35), 1.3, .45, 1.0)
    arc(T, (.10, -.04), .98, 175, 60, .10, (1, .50, .09), .90, 0, 3, .7, .9, .5)
    etincelles(T, 60, c, 1.5, SEVE, 7, 20, 1.0, .0060, .08, 2.4, .25)
    fini(T, "p26_3")


if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p26_P", "p26_0", "p26_1", "p26_2", "p26_3"], "sorts26", 5)
            continue
        try:
            globals()[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
