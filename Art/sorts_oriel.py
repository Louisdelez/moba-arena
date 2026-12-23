"""Les cinq icones d'Oriel (256 x 256) : P Accord, A Refrain vaillant, Z Berceuse, E Air de route, R Note tenue.

Lancer : pool.ps1 -Max 2 'sorts_oriel:p29_P p29_0 p29_1' 'sorts_oriel:p29_2 p29_3'      puis 'sorts_oriel:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y
import h_oriel as ho

I.vecu = sys.modules["vecu"]
SOLEIL = [(0, (.034, .016, .002)), (.28, (.36, .17, .018)), (.55, (1.20, .70, .10)), (.82, (2.4, 1.75, .45)), (1, (3.0, 2.7, 1.5))]
CIEL = [(0, (.004, .018, .045)), (.28, (.020, .140, .360)), (.55, (.12, .55, 1.15)), (.82, (.65, 1.45, 2.3)), (1, (1.9, 2.6, 3.0))]


def matieres_():
    import armes
    reset()
    ho.mats3(ciel=((.120, .335, .560), dict(soie=1)), azur=((.050, .200, .460), dict(soie=1)), marine=((.028, .055, .125), dict(soie=1)), jaune=((.820, .500, .050), dict(soie=1)), creme=((.640, .560, .430), dict(soie=1)),
             boisc=((.560, .320, .130), dict(rough=.34, streak=(1, .15, 1), edge=1.4, scale=.30, ao=8, bump=.10, cavity=.9)), boisf=((.250, .110, .045), dict(rough=.34, streak=(1, .15, 1), edge=1.6, scale=.30, ao=8, bump=.10, cavity=.9)), table=((.680, .450, .220), dict(rough=.38, streak=(1, 1, .08), edge=1.2, scale=.35, ao=8, bump=.10, cavity=.85)),
             cuirv=((.230, .105, .045), dict(rough=.42, edge=1.8, scale=.10, ao=9, bump=.25, bump_scale=.8, cavity=.9)), cuirn=((.085, .042, .026), dict(rough=.42, edge=1.8, scale=.10, ao=9, bump=.25, bump_scale=.8, cavity=.9)),
             corde_l=((1.0, .78, .24), dict(glow=1)), or_n=((.780, .470, .105), dict(rough=.20, metal=1.0, edge=1.5, scale=.05, ao=8, bump=.03, cavity=.85)))
    armes.matieres()
    sys.modules["vecu"].matieres()
    I.nacre("plume", 1.0, .60)
    for q in M["plume"].node_tree.nodes:
        if q.type == "BSDF_PRINCIPLED":
            q.inputs["Coat Weight"].default_value = .05


def col(o, C, lueur=0.0):
    C = np.asarray(C, float)
    C = np.broadcast_to(C, (len(o.data.vertices), 3)) if C.ndim == 1 else C
    L = np.broadcast_to(np.asarray(lueur, float), (len(C),))
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), L[:, None]], 1).astype(np.float32))
    return o


def m3(a, b, k):
    k = np.clip(k, 0, 1)[..., None]
    return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


def note(s=1.0, mat="or_n", double=False):
    """Une croche d'or, pleine et biseautee ; double : deux tetes reliees."""
    L = []

    def tete(x):
        o = H.blob((0, 0, 0), (13.5, 9.0, 9.6), mat, sub=5)
        P = getV(o)
        P[:, 1] = np.sign(P[:, 1]) * np.minimum(np.abs(P[:, 1]), 7.0)
        setV(o, P)
        return place(o, (x, 0, -34), (0, -24, 0))
    if double:
        L += [tete(-26), tete(24)]
        L += [tu([(-14.5, 0, -30), (-14.5, 0, 33)], 2.9, 14, mat), tu([(35.5, 0, -30), (35.5, 0, 42)], 2.9, 14, mat)]
        v = Vol((-22, -8, 20), (42, 8, 54), .6)
        z0 = 31 + (v.X + 14.5) * .18
        for dz in (6, -8):
            v.D = np.minimum(v.D, np.maximum(np.maximum(np.abs(v.Z - z0 - dz) - 4.6, np.abs(v.Y) - 4.4), np.abs(v.X - 10.5) - 28)).astype(np.float32)
        o = v.mesh(np.broadcast_to(v.D, v.n).astype(np.float32).copy(), M[mat], 20000)
        L.append(o)
    else:
        L += [tete(-6), tu([(5.6, 0, -30), (5.6, 0, 48)], 3.2, 16, mat)]
        o = tu([(5.6, 0, 46), (9, 0, 34), (22, 0, 22), (27, 0, 6), (20, 0, -12)], [3.4, 6.4, 6.6, 4.6, .3], 14, mat, 60)
        P = getV(o)
        P[:, 1] *= .62
        setV(o, P)
        L.append(o)
    return pose(L, (0, 0, 0), (0, 0, 0), s)


def portee(P, N, ecart=5.0, r=.75, mat="corde_l", n=120, notes=()):
    """Cinq fils de lumiere le long d'un chemin ; N : direction de la largeur. notes : (t, rang, taille)."""
    P = spline(np.asarray(P, float), n)
    N = np.asarray(N, float)
    N = np.tile(N, (n, 1)) if N.ndim == 1 else spline(N, n)
    N = N / np.linalg.norm(N, axis=1)[:, None]
    k = np.sin(PI * np.linspace(0, 1, n)) ** .5
    L = [tu(P + N * ((i - 2) * ecart * (.35 + .65 * k))[:, None], r * (.25 + .75 * k), 6, mat) for i in range(5)]
    for t, h, s in notes:
        q = int(t * (n - 1))
        L += pose(note(s * .20, "or_n"), tuple(P[q] + N[q] * h * ecart * .5 + (0, -3, 5 * s)), (0, 10, 0))
    return L


def p29_P():
    """Accord : trois cordes de lumiere vibrent d'un coup au-dessus de la rosace."""
    matieres_()
    o = []
    t = H.blob((0, 0, 0), (1, 1, 1), "table", sub=3)
    bpy.data.objects.remove(t)
    n, m = 60, 60
    w, u = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m), indexing="ij")
    x_, z_ = u * 120, w * 120
    r = np.hypot(x_, z_)
    V = np.stack([x_, 12 + .0009 * r * r, z_], -1).reshape(-1, 3)
    q = mesh("table", V, [(i * m + j_, i * m + j_ + 1, (i + 1) * m + j_ + 1, (i + 1) * m + j_) for i in range(n - 1) for j_ in range(m - 1)], M["table"])
    if getN(q)[:, 1].mean() > 0:
        q.data.flip_normals()
    v = Vol((-125, 6, -125), (125, 30, 125), 1.3)
    rr = np.hypot(v.X, v.Z)
    D = np.maximum(np.abs(v.Y - 16 - .0009 * rr * rr) - 3, 46 - rr)
    v.D = np.broadcast_to(D, v.n).astype(np.float32).copy()
    bpy.data.objects.remove(q)
    o.append(v.mesh(v.D, M["table"], 60000))
    a = np.linspace(0, 2 * PI, 97)
    for R, e, mt in ((47, 3.2, "gold"), (55, 1.4, "azur"), (59, 1.2, "gold"), (66, 2.0, "azur"), (72, 1.2, "gold"), (17, 2.2, "gold")):
        o.append(tu(np.stack([np.cos(a) * R, 0 * a + 12.5 + (0 if R > 47 else 2), np.sin(a) * R], 1), e, 10, mt))
    for i in range(16):                                                             # dentelle de la rosace : un soleil
        b = i * PI / 8
        d = np.array((math.cos(b), 0, math.sin(b)))
        o.append(tu([d * 17 + (0, 15, 0), d * 32 + (0, 15, 0), d * 46 + (0, 15, 0)], [2.8, 3.6 if i % 2 else 2.2, .6 if i % 2 else 2.4], 7, "boisc", 14))
    o += [H.blob((0, 13, 0), (9, 5, 9), "corde_l", sub=4), place(H.blob((0, 0, 0), (150, 150, 3), "void", sub=2), (0, 46, 0), (90, 0, 0))]
    c = []
    d, nr = np.array((.80, 0, .60)), np.array((-.60, 0, .80))
    for i, h in enumerate((-23, 0, 23)):
        s = np.linspace(-1, 1, 160)
        for ph, k in ((0, 1.0), (PI, .62), (PI / 2, .35)):
            am = (6.0 + 1.5 * i) * np.sin((s + 1) * PI * (1.5 + .5 * i)) * math.cos(ph) * np.cos(s * PI / 2) ** .5
            c.append(tu(d * (s * 125)[:, None] + nr * (h + am)[:, None] + (0, -8, 0), 1.7 * k, 8, "corde_l"))
    vue(62, 32, 8, -8)
    lumiere((1, .95, .84), 2.4, (.25, .55, 1), 9, (1, .75, .30), 8, (.10, .105, .125))
    im, ic = photo(o), photo(c)
    T = Toile()
    fond(T, (.006, .010, .016), (.030, .060, .100), (.10, .26, .50), (0, 0), 1.1, .9, 4)
    im.C = im.C ** 1.25 * .62
    sujet(T, im, (.6, 1.4, 2.6), (.6, 1.4, 2.6), 1.0, 0, 1.3)
    T.C = T.C * np.array((.62, .80, 1.15), np.float32)                                        # le bois dans l'ombre bleue, les cordes seules sont d'or
    T.assombrit(sstep(.35, 1.25, np.hypot(X, Y)) * .55)
    dd, nn = np.array((.80, .60)), np.array((-.60, .80))
    for h in (-.37, 0, .37):
        q, t, _ = trait([nn * h - dd * 1.5, nn * h + dd * 1.5], [.20, .20], 6)
        T.ajoute(np.clip(q, 0, 1) ** 2 * .26, (1.9, 1.05, .16))
    sujet(T, ic, None, None, .62, .75, .6)
    p = nn * .0 + dd * .10
    for q_, k in ((nn * -.37 + dd * -.18, .8), (p, 1.2), (nn * .37 + dd * .30, .9)):
        halo(T, q_, .26 * k, (2.2, 1.25, .22), .42, 1.5)
        halo(T, q_, .070 * k, (3, 2.6, 1.6), .9, 1.6)
        for g in (-37, 53, 98):
            u = np.array((math.cos(math.radians(g + 90)), math.sin(math.radians(g + 90))))
            k_, _, _ = trait([q_ - u * .30 * k, q_, q_ + u * .30 * k], [.001, .018, .001], 9)
            T.ajoute(np.clip(k_, 0, 1) * .8, (2.6, 1.8, .6))
    for R in (.62, .88):
        anneau(T, p, R, .030, (.35, .72, 1), 1.0, .55, int(R * 10), .5)
    etincelles(T, 54, p, 1.25, SOLEIL, 5, None, .5, .0062, .07, 2.3, .3)
    fini(T, "p29_P")


def p29_0():
    """Refrain vaillant : la harpe-luth lance deux lames de son."""
    matieres_()
    o = [q for q in ho.harpe()]
    P = np.concatenate([getV(q) for q in o])
    # Repere de la harpe : S (vers la caisse), H (haut), N (face)
    S_ = np.array((-.91, -.36, .12)) / np.linalg.norm((-.91, -.36, .12))
    N = np.array((-.30, -.93, .22))
    N = N - S_ * (N @ S_)
    N /= np.linalg.norm(N)
    H_ = np.cross(N, S_)
    H_ = H_ if H_[2] > 0 else -H_
    o0 = np.array((49.95, -20.53, 96.6))
    for q in o:                                                                      # le manche en haut a droite, la caisse en bas a gauche
        A = getV(q) - o0
        s, h, n_ = A @ S_ - 24, A @ H_ - 9, A @ N
        a = math.radians(222)
        x, z = s * math.cos(a) - h * math.sin(a) * -1, s * math.sin(a) + h * math.cos(a) * -1
        setV(q, np.stack([x, -n_, z], 1))
    pose(o, (0, 0, 0), (0, 0, 0), 1.42)
    P = np.concatenate([getV(q) for q in o])
    c = (P.min(0) + P.max(0)) / 2
    pose(o, tuple(-c + (4, 0, -2)), (0, 0, 0), 1.0)
    pose(o, (0, 0, 0), (0, 0, 14), 1.0)
    m = np.mean([(np.array(p.normal) @ (np.array(p.center) - np.array(q.data.vertices[0].co))) for q in o[:1] for p in q.data.polygons])
    vue(63, 34)
    lumiere((1, .96, .88), 2.9, (.25, .60, 1), 9, (1, .78, .32), 9, (.115, .115, .140))
    im = photo(o)
    T = Toile()
    p = np.array((-.10, -.12))
    fond(T, (.004, .010, .020), (.018, .060, .130), (.12, .34, .66), p, 1.15, 1.0, 5, "rayons")
    rayons(T, p, (.55, 1.15, 1.9), .55, 6, 7, 1.6)
    halo(T, p, .60, (1.5, .95, .22), .55)
    for a0, a1, R, k, C_ in ((-62, 62, 1.02, 1.1, (1, .78, .28)), (-50, 50, .80, .8, (1, .78, .28)), (118, 242, 1.02, 1.1, (.30, .65, 1)), (130, 230, .80, .8, (.30, .65, 1))):              # deux ennemis, deux lames
        arc(T, p + (.02, .08), R, a0, a1, .13, C_, .95, 0, int(R * 10 + a0), k, 1.0, .75)
    sujet(T, im, (.8, 1.7, 3.0), (3.0, 2.2, .7), 1.40, .95, 1.3)
    etincelles(T, 60, p, 1.35, SOLEIL, 3, None, .5, .0062, .10, 2.4, .35)
    fini(T, "p29_0")


def p29_1():
    """Berceuse : un petit faucon dort, enroule dans l'echarpe jaune, sous une bulle de son."""
    matieres_()
    v = Vol((-46, -40, -44), (46, 36, 50), .72)
    v.add(ell((0, 0, -10), (30, 26, 28)), 1)
    v.add(ell((-4, -8, 18), (21, 19, 18.5), rot(0, 0, 0)), 9)
    v.add(limb([(18, 6, -14), (34, 10, -20), (44, 12, -30)], [11, 8, 3], 16), 5)
    v.D = np.broadcast_to(v.D, v.n).astype(np.float32).copy()
    b = v.mesh(v.D, M["plume"], 60000)
    P = getV(b)
    clair = sstep(-12, -22, P[:, 1] + .02 * P[:, 0] ** 2)
    n1 = fbm(P * .10, 3, 2)
    col(b, m3(np.tile((.070, .105, .170), (len(P), 1)), (.52, .46, .36), clair * .8) * (1 + .7 * n1)[:, None])
    o = [b]
    g = np.random.default_rng(3)
    N = getN(b)
    pris = []
    I0 = g.permutation(np.where((P[:, 1] < 12) & (P[:, 2] > -40))[0])
    for i in I0:                                                                      # duvet et plumes en tuiles
        r = 4.4 if P[i, 2] > 6 else 6.2
        if len(pris) > 330:
            break
        if pris and np.min(np.linalg.norm(np.array(pris) - P[i], axis=1)) < r:
            continue
        if P[i, 1] < -14 and abs(P[i, 0] + 4) < 18 and 3 < P[i, 2] < 25:                     # la face reste nette : on doit voir les yeux clos
            continue
        pris.append(P[i])
        nn = N[i] / np.linalg.norm(N[i])
        d = np.array((P[i, 0] * .012, 0, -1.0)) + (nn * 0)
        d -= nn * (d @ nn)
        d /= np.linalg.norm(d) + 1e-6
        l = r * 1.9 * g.uniform(.85, 1.2)
        s = np.cross(d, nn)
        t = np.linspace(0, 1, 7)
        W = np.array([.35, .85, 1, .95, .75, .45, .06]) * r * .62
        Vv, F = [], []
        for k in range(7):
            m = P[i] + nn * (.4 + 1.9 * math.sin(t[k] * 2.0)) + d * l * (t[k] - .15)
            Vv += [m - s * W[k] - nn * .5, m + nn * .8, m + s * W[k] - nn * .5]
        F = [(3 * k + q, 3 * k + q + 1, 3 * k + q + 4, 3 * k + q + 3) for k in range(6) for q in (0, 1)]
        q = mesh("plume", Vv, F, M["plume"])
        if (getN(q) @ nn).mean() < 0:
            q.data.flip_normals()
        ventre = float(sstep(-10, -20, P[i, 1] + .025 * P[i, 0] ** 2)) * (P[i, 2] < 30)
        c0 = np.array((.62, .55, .43)) if ventre > .5 else np.array((.105, .165, .270))
        c1 = np.array((.36, .24, .13)) if ventre > .5 and i % 3 == 0 else (c0 * 1.15 if ventre > .5 else np.array((.30, .42, .58)))
        o.append(col(q, m3(c0 * g.uniform(.8, 1.2), c1, sstep(.55, .95, np.repeat(t, 3)))))
    for s in (1, -1):                                                                 # paupieres closes, masque sombre
        a = np.linspace(-1, 1, 12)
        q = np.stack([-4 + s * 9.6 + a * 6.0, 0 * a, 17.0 - 4.2 * (1 - a * a)], 1)
        q[:, 1] = [-8 - 19 * math.sqrt(max(.02, 1 - ((x + 4) / 21) ** 2 - ((z - 18) / 18.5) ** 2)) - 1.2 for x, _, z in q]
        o.append(tu(q, [.4, 1.7, 1.9, 1.7, .4], 8, "sombre"))
        for i in (2, 5, 9):                                                             # cils
            d = np.array((s * (.4 + .10 * i) * (1 if s * a[i] > -.5 else .2), -.5, -1.0))
            o.append(tu([q[i], q[i] + d * 2.0, q[i] + d * 3.8], [.9, .7, .1], 6, "sombre", 8))
        o.append(tu([(-4 + s * 5.0, -26.5, 24.5), (-4 + s * 10, -25.0, 26.0), (-4 + s * 15.5, -21.0, 23.5)], [.3, 1.5, .2], 7, "or_n", 12))
    o.append(tu([(-4, -23, 14), (-4, -30.5, 12.0), (-4, -33.0, 6.5), (-4, -31.0, 3.0)], [4.2, 3.8, 2.4, .3], 12, "gold", 24))
    # L'echarpe jaune qui l'enveloppe
    for i, (z, R, dz, e) in enumerate(((-17, 35, 5, 8.6), (-29, 35.5, -4, 8.8), (-6, 31.5, -5, 6.6))):
        a = np.linspace(0, 2 * PI, 90)
        n, m = 90, 22
        c = np.linspace(0, 2 * PI, m, endpoint=False)
        A, C = np.meshgrid(a[:-1], c, indexing="ij")
        f = 1 + .11 * np.sin(C * 5 + A * 2.2 + i) + .05 * np.sin(A * 9 + C * 2)
        V = np.stack([np.cos(A) * (R + np.cos(C) * e * f), np.sin(A) * (R * .90 + np.cos(C) * e * f), z + dz * np.cos(A - .6) + np.sin(C) * e * .92 * f], -1).reshape(-1, 3)
        k = n - 1
        q = mesh("echarpe", V, [(i_ * m + j_, ((i_ + 1) % k) * m + j_, ((i_ + 1) % k) * m + (j_ + 1) % m, i_ * m + (j_ + 1) % m) for i_ in range(k) for j_ in range(m)], M["jaune"])
        if (getN(q) * (V - np.stack([np.cos(A) * R, np.sin(A) * R * .9, z + 0 * A], -1).reshape(-1, 3))).sum() < 0:
            q.data.flip_normals()
        o.append(q)
    for x, l in ((-20, 26), (-10, 20)):
        n = 30
        t = np.linspace(0, 1, n)
        C = spline([(x, -40, -24), (x - 4, -47, -32), (x - 6 + 3 * (x > -15), -47, -38 - l * .4), (x - 9, -46, -30 - l)], n)
        W = np.stack([1 + 0 * t, .2 * np.sin(t * 7), 0 * t], 1) * (5.2 * (.6 + .4 * t))[:, None]
        q = mesh("pan", np.concatenate([C + W, C - W]), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], M["jaune"])
        apply_mod(q, "SOLIDIFY", thickness=1.4)
        o.append(q)
    pose(o, (2, 0, 4), (0, 0, 0), .86)
    pose(o, (0, 0, 0), (0, -9, 10), 1.0)
    vue(58, 36, 6, 0, (0, 0, 0))
    lumiere((1, .95, .84), 2.6, (.30, .65, 1), 10, (1, .78, .32), 8, (.120, .130, .165))
    im = photo(o)
    T = Toile()
    p = np.array((0, -.02))
    fond(T, (.004, .010, .022), (.020, .062, .130), (.12, .34, .66), p, 1.15, .95, 6, "spirale", 1.1)
    halo(T, p, .72, (.40, .85, 1.5), .75)
    sujet(T, im, (.9, 1.9, 3.0), (3.0, 2.2, .7), 1.45, .9, 1.25)
    r = np.hypot(X - p[0], Y - p[1])
    k = np.exp(-(np.clip(.90 - r, 0, 9) / .085)) * (r < .90)                             # la bulle
    n = np.clip(.55 + 1.1 * bruit(X * 2.2, Y * 2.2, 3, 5), 0, 1)
    T.ajoute(rampe(np.clip(k * (.45 + .6 * n), 0, 1), CIEL) * k[..., None] * .95)
    anneau(T, p, .90, .018, (.40, .75, 1), 1.0, .9, 4, .25)
    arc(T, p, .84, 160, 100, .09, (.75, .92, 1), 1.0, 0, 6, .9, .9, .55)
    T.ajoute(np.clip(sstep(.88, .60, r) * sstep(.30, .85, r), 0, 1) * .10, (.5, 1.0, 1.7))
    nt = photo_note([((44, -40, 36), .30, -12), ((-46, -40, 30), .22, 14), ((20, -40, 50), .17, 8)])
    sujet(T, nt, (3.0, 2.2, .7), (3.0, 2.4, 1.0), 1.5, .5, 1.0)
    for q in ((.74, .56), (-.80, .46), (.33, .82)):
        halo(T, q, .15, (2.2, 1.5, .4), .7, 1.6)
    etincelles(T, 40, p, 1.1, SOLEIL, 8, 90, 1.0, .0058, .04, 2.2, .5)
    fini(T, "p29_1")


def photo_note(L, double=False):
    """Des notes d'or, seules : rendues a part pour passer devant."""
    for q in list(bpy.context.scene.objects):
        if q.type == "MESH":
            q.hide_render = True
    o = []
    for c, s, a in L:
        o += pose(note(s, "or_n", double), c, (0, a, 0))
    return photo(o)


def p29_2():
    """Air de route : la botte de voyage file, une portee de musique l'emporte."""
    matieres_()
    v = Vol((-52, -26, -54), (56, 26, 56), .80)
    v.add(limb([(-22, 0, 48), (-22, 0, 20), (-20, 0, -8), (-18, 0, -28)], [20, 17.5, 14.5, 15.5], 24), 1)
    v.add(limb([(-20, 0, -31), (4, 0, -31), (26, 0, -34), (39, 0, -36)], [15.0, 14.5, 13.0, 10.0], 24), 8)
    v.add(ell((-26, 0, -34), (14, 13, 13)), 6)
    for x, z, r in ((-6, -10, 1.3), (-4, -17, 1.3)):                        # plis de la cheville
        v.sub(limb([(x - 14, -17, z + 5), (x + 2, -15, z), (x + 8, -3, z - 1), (x + 2, 15, z)], [.6, r, r, .6], 18), 2.2)
    v.D = np.broadcast_to(np.maximum(np.maximum(v.D, -44 - v.Z), v.Z - 46), v.n).astype(np.float32).copy()
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    v.D = (v.D + .55 * fbm(P * .07, 3, 4).reshape(v.n)).astype(np.float32)
    o = [v.mesh(v.D, M["cuirv"], 90000)]
    w = v.new()
    w.D = np.broadcast_to(np.maximum(np.maximum(v.D - 2.4, np.abs(v.Z + 45.5) - 3.2), -99), v.n).astype(np.float32).copy()
    o.append(w.mesh(w.D, M["cuirn"], 20000))
    w.D = np.maximum(np.maximum(v.D - 2.2, v.Z + 28 + 0 * v.X), np.maximum(26 - v.X - .4 * (v.Z + 42), -43.5 - v.Z)).astype(np.float32)
    o.append(w.mesh(w.D, M["cuirn"], 20000))                                              # bout renforce
    talon = Vol((-46, -20, -62), (-4, 20, -40), .7)
    talon.D = np.broadcast_to(np.maximum(np.hypot((talon.X + 26) / 1.05, talon.Y) - 14.5, np.maximum(-58 - talon.Z, talon.Z + 44)), talon.n).astype(np.float32).copy()
    o.append(talon.mesh(talon.D, M["cuirn"], 12000))
    n, m = 16, 60                                                                         # revers rabattu, double jaune
    a, h = np.meshgrid(np.linspace(0, 2 * PI, m, endpoint=False), np.linspace(0, 1, n), indexing="xy")
    R = 20.5 + 7.5 * np.sin(h * PI * .62) - 1.5 * h
    Z = 50 - 24 * h ** 1.2 - 4 * np.cos(a) * h
    V = np.stack([-22 + np.cos(a) * R, np.sin(a) * R, Z], -1).reshape(-1, 3)
    q = mesh("revers", V, [(i * m + j_, i * m + (j_ + 1) % m, (i + 1) * m + (j_ + 1) % m, (i + 1) * m + j_) for i in range(n - 1) for j_ in range(m)], M["jaune"])
    if (getN(q) * (V - np.array((-22, 0, 30)))).sum() < 0:
        q.data.flip_normals()
    apply_mod(q, "SOLIDIFY", thickness=1.6)
    o += [q, tu(np.r_[V[-m:], V[-m:-m + 1]], 1.3, 8, "gold")]
    for z, R in ((14, 19.6), (-3, 16.8)):                                                    # sangles et boucles
        a = np.linspace(0, 2 * PI, 60)
        for dz in (-2.2, 0, 2.2):
            o.append(tu(np.stack([-21 + np.cos(a) * R, np.sin(a) * R, z + dz + 2 * np.cos(a)], 1), 1.9, 8, "cuirn"))
        for s in ((-5, -5, 5, 5, -5),):
            o.append(tu([(-16 + x_, -R - 2.6, z + z__) for x_, z__ in ((-5, -5), (-5, 5), (5, 5), (5, -5), (-5, -5))], 1.4, 8, "gold"))
    pose(o, (0, 0, 0), (0, 0, 0), .90)
    pose(o, (10, 0, 4), (0, 17, -22), 1.0)
    ail = []
    for i in range(6):                                                                   # aileron de plumes bleues au talon
        b = math.radians(166 - i * 15)
        l = 52 - 5.5 * i
        d = np.array((math.cos(b), 0, math.sin(b)))
        c = np.array((-22, -24, -10 + 3.4 * i))
        nrm = np.array((-d[2], 0, d[0]))
        t = np.linspace(0, 1, 26)
        W = np.interp(t, [0, .15, .55, .85, 1], [2, 5.4, 6.8, 4.6, .2])
        C = c + d * (l * t)[:, None] + nrm * (7 * np.sin(t * 2.4))[:, None] - np.array((0, 1, 0)) * (i * .9)
        Vv = np.stack([C - nrm * W[:, None], C + np.array((0, -1.8, 0)), C + nrm * W[:, None]], 1).reshape(-1, 3)
        q = mesh("penne", Vv, [(3 * k + e, 3 * k + e + 1, 3 * k + e + 4, 3 * k + e + 3) for k in range(25) for e in (0, 1)], M["plume"])
        apply_mod(q, "SOLIDIFY", thickness=.7)
        P = getV(q)
        tt = np.clip((P - c) @ d / l, 0, 1)
        ail.append(col(q, m3(np.tile((.080, .30, .62), (len(P), 1)), (.72, .86, .95), sstep(.45, .95, tt) * .9) * (1 + .35 * np.sin(tt * 60))[:, None], .05))
    vue(60, 36, 3, 0)
    lumiere((1, .96, .88), 2.9, (.30, .62, 1), 10, (1, .78, .32), 9, (.115, .115, .140))
    im = photo(o + ail)
    po = portee([(-110, -34, -34), (-54, -46, -50), (6, -50, -30), (52, -30, 2), (46, 34, 34), (-10, 46, 40), (-70, 20, 56)], [(0, .2, 1), (0, .1, 1), (-.2, 0, 1), (-.5, 0, .8), (-.2, 0, 1), (0, 0, 1), (.2, 0, 1)], 4.4, .85, notes=())
    derriere, devant = [], []
    ip = photo(po)
    no = photo_note([((-64, -50, -40), .34, 6), ((-8, -56, -36), .40, 12), ((44, -46, 6), .34, 20)])
    T = Toile()
    fond(T, (.005, .010, .018), (.022, .064, .125), (.16, .36, .62), (.05, 0), 1.15, 1.05, 6, (14,))
    for y0, x1, w in ((.62, -.35, .05), (.30, -.50, .08), (-.02, -.55, .055), (-.62, -.25, .07), (.84, .0, .03), (-.86, .15, .035)):
        q, t, _ = trait([(-1.25, y0 - .12), ((x1 - 1.25) / 2, y0), (x1, y0 + .06)], [.003, w, .006], 14)
        T.ajoute(rampe(np.clip(q, 0, 1) * (.15 + .55 * t), CIEL) * sstep(0, .3, q)[..., None] * .85)
    halo(T, (.05, .05), .70, (.85, .75, .55), .7)
    sujet(T, im, (.9, 1.9, 3.0), (3.0, 2.2, .7), 1.40, .9, 1.3)
    T.ajoute(flou(ip.a, 9) * .55, (1.6, 1.05, .25))
    T.couvre(np.array((2.2, 1.55, .42), np.float32) * np.ones((S, S, 1), np.float32), np.clip(ip.a, 0, 1) * .85 * np.clip(.35 + sstep(.55, -.10, Y), 0, 1))
    sujet(T, no, (3.0, 2.2, .7), (3.0, 2.4, 1.0), 1.55, .75, 1.0)
    etincelles(T, 50, (-.2, -.1), 1.3, SOLEIL, 4, 185, .4, .0060, .10, 2.3, .2)
    fini(T, "p29_2")


def p29_3():
    """Note tenue : une double croche d'or traversee par un trait de son qui n'en finit pas."""
    matieres_()
    o = note(1.0, "or_n", True)
    pose(o, (0, 0, 0), (0, -12, 0), 1.06)
    pose(o, (0, 0, 0), (0, 0, 24), 1.0)
    pose(o, (-2, -10, 6), (0, 0, 0), 1.0)
    vue(60, 34)
    lumiere((1, .96, .86), 2.8, (.25, .60, 1), 10, (1, .80, .35), 10, (.115, .115, .140))
    im = photo(o)
    T = Toile()
    d, n = np.array((math.cos(math.radians(16)), math.sin(math.radians(16)))), np.array((-math.sin(math.radians(16)), math.cos(math.radians(16))))
    p = np.array((-.02, -.06))
    fond(T, (.004, .010, .022), (.018, .064, .140), (.12, .34, .66), p, 1.2, 1.0, 5, (16,))
    u, w = (X - p[0]) * d[0] + (Y - p[1]) * d[1], (X - p[0]) * n[0] + (Y - p[1]) * n[1]
    onde = .055 * np.sin(u * 7.5) * np.exp(-(u / 1.2) ** 2)
    larg = .30 + .10 * u
    g_ = np.clip(.62 + 1.0 * bruit(u * 1.6, w * 9, 4, 6), 0, 1.3)
    k = np.clip(1 - np.abs(w - onde) / larg, 0, 1)
    T.ajoute(flou((k ** .8).astype(np.float32), 22) * .8, (1.5, .95, .20))
    T.couvre(rampe(np.clip(k ** 1.1 * g_ * .92, 0, 1), SOLEIL), sstep(0, .25, k) * .92)
    for i in range(5):                                                                     # la portee vibre dans le trait
        q = np.abs(w - onde * (1 + .25 * (i - 2)) - (i - 2) * .072 * (1 + .30 * u))
        T.couvre(np.array((.045, .11, .24), np.float32) * np.ones((S, S, 1), np.float32), sstep(.0125, .0060, q) * .70 * sstep(1.3, .6, np.abs(u)))
    im.C = im.C ** 1.15 * np.array((1.0, .88, .62), np.float32)
    sujet(T, im, (.8, 1.8, 3.0), (3.0, 2.2, .7), 1.25, 1.0, 1.35)
    for s in (1, -1):                                                                      # cretes de bruit de part et d'autre
        for i in range(4):
            e = p + d * (-.70 + .46 * i) + n * s * (.44 + .06 * math.sin(i * 2))
            q, t, _ = trait([e - d * .16 - n * s * .02, e + n * s * .06, e + d * .18 - n * s * .02], [.003, .022, .003], 12)
            T.ajoute(rampe(np.clip(q, 0, 1) * .8, CIEL) * sstep(0, .3, q)[..., None])
    halo(T, proj([getV(o[0]).mean(0) + (-3, -9, 5)])[0], .16, (3, 2.5, 1.4), .7, 1.5)
    halo(T, proj([getV(o[1]).mean(0) + (-3, -9, 5)])[0], .13, (3, 2.5, 1.4), .6, 1.5)
    etincelles(T, 66, p, 1.4, SOLEIL, 7, 16, .5, .0062, .12, 2.4, .2)
    fini(T, "p29_3")


if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p29_P", "p29_0", "p29_1", "p29_2", "p29_3"], "sorts29", 5)
            continue
        try:
            globals()[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
