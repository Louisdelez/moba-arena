"""Kit du Val d'Orsombre : vallee de moulins, de forets et de rivieres. Pierre grise tiedie, mousse, bois noyes, signe de la roue.

Lancer : pool.ps1 'kit_val:marche0 marche1' ...      (essai marche0 : apercu rapide sans cuisson)
Repere : pivot au sol au milieu de la base, pieces longues sur Y, face vers +X, pied enterre de 40.
Les outils communs aux trois kits (fini, latte, mur, lierre, sculpture par volumes...) sont ici.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
import decor as D
import histoires as H
import nature as N
import units as U
from apparition import assise, courbe, taille
from blib import *
from buildings import M, disc, flag_cull, gem, gold_ring, horn, ring
from decor import tronc
from sdf import Vol, box, ell, smax, smin
from sdf import limb as trait

TAU = 2 * math.pi
ESSAI = [False]


# ================================================================== Outils communs
def rng(s):
    return np.random.default_rng(s)


def synchro():
    M.update(U.M)
    U.M.update(M)


def fini(obs, nom, res=2048, sol=-38, cible=(0, 0, 60), dist=600, touche=None, az=-30, el=38, az2=0, dist2=None, cible2=None):
    """Assemble, retire le dessous enterre, cuit, exporte, puis deux apercus : trois quarts et camera du jeu."""
    nm = "SM_K_" + nom
    obs = [q for q in obs if q]
    for q in [q for q in bpy.data.objects if q.type == "MESH" and q not in obs]:      # pieces ecartees en route
        bpy.data.objects.remove(q)
    for q in obs:
        b = bmesh.new()                                      # volume ferme retourne : on le remet a l'endroit
        b.from_mesh(q.data)
        if b.edges and all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(b, faces=b.faces[:])
            b.to_mesh(q.data)
        b.free()
        if "cull" not in q.data.color_attributes:
            flag_cull(q, np.zeros(len(q.data.vertices)))
    o = join(obs, nm)
    c, P = get_col(o, "cull")[:, 0], getV(o)
    b = bmesh.new()
    b.from_mesh(o.data)
    b.verts.ensure_lookup_table()
    mort = [f for f in b.faces if all(c[v.index] > .9 or P[v.index][2] < sol for v in f.verts)]
    bmesh.ops.delete(b, geom=mort, context="FACES")
    b.to_mesh(o.data)
    b.free()
    o.data.color_attributes.remove(o.data.color_attributes["cull"])
    a, z = P.min(0), P.max(0)
    log(nm, "taille X %.0f Y %.0f H %.0f (de %.0f a %.0f)" % (z[0] - a[0], z[1] - a[1], z[2], a[2], z[2]), "x", a[0].round(), z[0].round(), "y", a[1].round(), z[1].round(), len(o.data.polygons), "faces")
    s = "_essai" if ESSAI[0] else ""
    if not ESSAI[0]:
        unwrap(o, 62, .0015)
        bake(o, nm[3:], res, 16, touche=touche)
        export(o, nm)
    q = dict(samples=28, res=(700, 700))
    preview(nm + s, cible, dist, az=az, el=el, **q)
    preview(nm + s + "_jeu", cible2 or cible, dist2 or dist, az=az2, el=56, **q)
    bpy.data.objects.remove(o)


def teinte(o, t):
    set_col(o, "tint", np.full(len(o.data.vertices), t, np.float32))
    return o


def net(o, a=30):
    """Plans francs : aretes vives au-dela de l'angle."""
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    o.data.set_sharp_from_angle(angle=math.radians(a))
    return o


def aligne(o, a, b, x=(1, 0, 0)):
    """Couche une piece modelisee le long de Z entre deux points ; x : direction du X local."""
    a, b, x = (np.asarray(q, float) for q in (a, b, x))
    d = (b - a) / np.linalg.norm(b - a)
    x = x - d * (x @ d)
    if np.linalg.norm(x) < 1e-3:
        x = np.cross(d, (0, 1, .1))
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    P = getV(o)
    setV(o, a + P[:, :1] * x + P[:, 1:2] * y + P[:, 2:] * d)
    return o


def latte(P, w, h, seed, mat="wood", x=(1, 0, 0), casse=(0, 0), usure=1.0, t=None, ch=.17):
    """Piece de bois equarrie le long d'un chemin : section a pans coupes, un peu tordue, bouts en echardes si casse. w : le long de x."""
    g = rng(seed)
    P = np.asarray(P, float)
    n = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    x = np.asarray(x, float)
    X = x - T * (T @ x)[:, None]
    X /= np.linalg.norm(X, axis=1)[:, None] + 1e-9
    Y = np.cross(T, X)
    c = min(w, h) * ch
    S = np.array([(-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c)])
    m = len(S)
    J = g.normal(0, min(w, h) * .022 * usure, (n, m, 2)) + g.normal(0, min(w, h) * .018 * usure, (n, 1, 2))
    Q = S[None] * (1 + g.normal(0, .02, (n, 1, 1)) * usure) + J
    V = P[:, None] + X[:, None] * Q[..., :1] + Y[:, None] * Q[..., 1:]
    C = [P[0] - T[0] * h * .03, P[-1] + T[-1] * h * .03]
    for e, i in ((0, 0), (1, n - 1)):
        if casse[e]:
            s = 1 if e else -1
            k = max(w, h)
            V[i] += T[i] * (s * g.uniform(-1.5, .9, (m, 1)) * k * casse[e])
            C[e] = P[i] + T[i] * s * k * g.uniform(-.2, 1.0) * casse[e] + X[i] * g.normal() * w * .2
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n - 1) for k in range(m)]
    a = n * m
    F += [(k, a, (k + 1) % m)[::-1] if False else ((k + 1) % m, k, a) for k in range(m)] + [((n - 1) * m + k, (n - 1) * m + (k + 1) % m, a + 1) for k in range(m)]
    o = mesh("latte", np.concatenate([V.reshape(-1, 3), np.array(C)]), F, M[mat] if isinstance(mat, str) else mat)
    net(o, 28)
    return teinte(o, g.uniform(.1, .9) if t is None else t)


def madrier(a, b, w, h, seed, mat="wood", x=(1, 0, 0), casse=(0, 0), arc=0.0, usure=1.0, t=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    n = int(np.clip(L / 22, 3, 24))
    q = np.linspace(0, 1, n)
    P = a + (b - a) * q[:, None] + np.array((0, 0, 1.0)) * (arc * 4 * q * (1 - q))[:, None]
    return latte(P, w, h, seed, mat, x, casse, usure, t)


def echine(K, n):
    """Chemin lisse passant par des points."""
    return np.array(spline([tuple(map(float, k)) for k in K], n))


def eclat(o, c, R, seed, rug=.34):
    """Creuse une morsure rugueuse centree en c (hors de la matiere) ; elle ne pousse jamais la pierre dehors."""
    P = getV(o)
    v = P - np.asarray(c, float)
    l = np.linalg.norm(v, axis=1) + 1e-6
    r = R * (1 + rug * fbm(v / l[:, None] * 2.3 + seed % 97, 3, seed + 3))
    setV(o, np.where((l < r)[:, None], np.clip(c + v / l[:, None] * r[:, None], P.min(0), P.max(0)), P))
    return o


def bloc(w, d, h, seed, mat, n=11, b=5.0, casse=1.6, rug=.8):
    """Gros bloc taille : faces planes, chanfreins francs, aretes ebrechees par des morsures nettes."""
    g = rng(seed * 13 + 5)
    q = taille(w, d, h, seed, M[mat], n, b, casse, .8)
    lo, hi = getV(q).min(0), getV(q).max(0)
    for i in range(g.poisson(casse * 1.3)):
        k, u = int(g.integers(3)), np.sign(g.normal(size=3)) * (1, 1, 1 if g.random() < .7 else -1)
        R = min(w, d, h) * g.uniform(.20, .42)
        u[k] *= g.uniform(-.9, .9)
        c = (lo + hi) / 2 + u * (hi - lo) / 2 + np.sign(u) * R * g.uniform(.25, .5) * (np.arange(3) != k)
        eclat(q, c, R, seed * 7 + i)
    P = getV(q)
    setV(q, P + getN(q) * (np.clip(fbm(P / 21 + seed, 4, seed), -1, .5) * rug)[:, None])
    return net(q, 27)


def rabot(o, f):
    """Coupe le haut : z ne depasse pas f(x, y)."""
    P = getV(o)
    P[:, 2] = np.minimum(P[:, 2], f(P[:, 0], P[:, 1]))
    setV(o, P)
    return o


def brisure(z, amp, seed, R=40.0, k=6):
    """Surface de cassure : une pente franche, brisee en marches et en pans par cellules."""
    g = rng(seed)
    a = g.uniform(0, TAU)
    S = g.uniform(-R, R, (k, 2))
    D = g.uniform(-.38, .38, k) * amp
    T = g.normal(0, .22, (k, 2)) * amp / R

    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        q = np.stack([x, y], -1)
        w = q + np.stack([fbm(np.stack([x / 14, y / 14, 0 * x + j * 7 + seed], -1), 3, seed + j) for j in range(2)], -1) * R * .16
        d = ((w[..., None, :] - S) ** 2).sum(-1)
        d = np.exp(-(d - d.min(-1, keepdims=True)) / (R * 5.0))          # passage raide mais sans dents de scie
        d /= d.sum(-1, keepdims=True)
        h = (d * (D + ((q[..., None, :] - S) * T).sum(-1))).sum(-1)
        return z + (x * math.cos(a) + y * math.sin(a)) / R * amp * .72 + h + fbm(np.stack([x / 8, y / 8, 0 * x + seed], -1), 3, seed) * amp * .10
    return f


def facette(o, seed, taille_=26.0, amp=(.16, 2.2), z=.8):
    """Casse la surface en petits pans plats."""
    P, Nn = getV(o), getN(o)
    g = rng(seed)
    aire = float(np.prod(np.sort(np.ptp(P, axis=0))[1:]))
    n = int(np.clip(aire / taille_ ** 2 * 3.2, 8, 900))
    S = P[g.choice(len(P), min(n, len(P)), replace=False)]
    G, O = g.normal(size=(len(S), 3)) * amp[0], g.uniform(-1, 1, len(S)) * amp[1]
    k = np.array((1, 1, z))
    out = np.zeros(len(P))
    for i in range(0, len(P), 5000):
        d = ((P[i:i + 5000, None] * k - (S * k)[None]) ** 2).sum(-1)
        j = d.argmin(1)
        out[i:i + 5000] = np.clip(((P[i:i + 5000] - S[j]) * G[j]).sum(1), -amp[1] * 1.6, amp[1] * 1.6) + O[j]
    setV(o, P + Nn * out[:, None])
    return o


def caillou(w, d, h, seed, mat, cuts=16, sub=3, rough=.05):
    return teinte(rock(seed, (w, d, h), cuts, sub, .5, .92, .03, rough, M[mat]), float(rng(seed).uniform(.1, .9)))


def racine(P, R, seed, mat="root", vrille=.004, maille=1.0):
    """Racine : epaisseur irreguliere, cotes longues, ecorce fendue dans le sens du bois ; presque pas de vrille."""
    P, R = np.asarray(P, float), np.asarray(R, float)
    g = rng(seed)
    lg = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    n, seg = int(np.clip(lg / 3.4 / maille, 12, 260)), int(np.clip(TAU * R.max() / 2.3 / maille, 12, 84))
    P = echine(P[np.unique(np.linspace(0, len(P) - 1, min(len(P), 40)).astype(int))], n)
    R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    A = np.cross(T[0], (1.0, 0, 0) if abs(T[0][0]) < .9 else (0, 1.0, 0))
    N_ = np.zeros_like(P)
    for i in range(n):
        A = A - T[i] * (A @ T[i])
        A /= np.linalg.norm(A) + 1e-9
        N_[i] = A
    B_ = np.cross(T, N_)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    l, a = np.meshgrid(L, np.arange(seg) / seg * TAU, indexing="ij")
    tw = a + vrille * l + .5 * np.sin(l * .013 + seed) + .25 * np.sin(l * .031 + seed * 2)
    ep = 1 + .16 * fbm(np.stack([l / 46, 0 * l + seed, 0 * l], -1).reshape(-1, 3), 2, seed).reshape(l.shape)
    lob = 1 + .15 * np.cos(tw * 3 + seed) + .09 * np.cos(tw * 5 + l * .012 + seed * 1.3)
    q = np.stack([np.cos(tw) * R.max() / 7, np.sin(tw) * R.max() / 7, l / 74 + seed], -1).reshape(-1, 3)
    f = fbm(q * 1.5, 4, seed, ridged=True).reshape(l.shape)
    h = fbm(q * (4, 4, 7), 3, seed + 3).reshape(l.shape)
    K = R[:, None] * ep * lob + np.minimum(R[:, None] * .20, 4.0) * (np.clip(.50 - f, -.45, .40) * 1.8 + h * .30)
    for _ in range(int(lg / 110) + 1):                       # noeuds et moignons
        a0, l0, w = g.uniform(0, TAU), g.uniform(.1, .85) * lg, g.uniform(.35, .6)
        d = np.sqrt((np.angle(np.exp(1j * (a - a0))) / w) ** 2 + ((l - l0) / (R.max() * w * 1.2)) ** 2)
        K = K + R[:, None] * (.30 * np.exp(-d * d * 1.6) - .26 * np.exp(-d * d * 9))
    V = (P[:, None] + (N_[:, None] * np.cos(a)[..., None] + B_[:, None] * np.sin(a)[..., None]) * K[..., None]).reshape(-1, 3)
    V = np.concatenate([V, P[:1] - T[:1] * R[0] * .3, P[-1:] + T[-1:] * R[-1] * 1.4])
    F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)]
    F += [((k + 1) % seg, k, n * seg) for k in range(seg)] + [((n - 1) * seg + k, (n - 1) * seg + (k + 1) % seg, n * seg + 1) for k in range(seg)]
    return teinte(mesh("racine", V, F, M[mat]), g.uniform(.15, .85))


def eboulis(o, n, zone, seed, k=(8, 34), mats_=("st", "mid", "sd"), z=0.0):
    """Blocs tombes dans zone = (x0, x1, y0, y1)."""
    g = rng(seed)
    for i in range(n):
        s = k[0] + (k[1] - k[0]) * g.random() ** 1.8
        o.append(place(caillou(s * 1.15, s, s * .8, seed * 31 + i, mats_[i % len(mats_)], 14, 3 if s > 12 else 2), (g.uniform(*zone[:2]), g.uniform(*zone[2:]), z + s * .16), tuple(g.uniform(-35, 35, 3))))


def rangee(o, x, y0, y1, z, h, ep, larg, seed, mats_=("mid", "sd", "st"), wear=1.1, n=7, jeu=1.4, trous=()):
    """Assise de gros blocs le long de Y, face vers +X a l'abscisse x ; les bouts tombent juste."""
    g = rng(seed)
    nb = max(1, int(round((y1 - y0) / larg)))
    J = np.linspace(y0, y1, nb + 1)
    J[1:-1] += g.uniform(-.16, .16, nb - 1) * (y1 - y0) / nb if nb > 1 else 0
    for i, (a, b) in enumerate(zip(J, J[1:])):
        if i in trous:
            continue
        e = ep * g.uniform(.97, 1.03)
        q = bloc(e, b - a + .3, h, seed * 17 + i, mats_[int(g.integers(len(mats_)))], n, 4 * wear, 1.4 * wear)
        o.append(place(q, (x - e / 2 + g.normal() * jeu, (a + b) / 2, z)))


def mur(L, haut_, ep, seed, trous=(), crete=None, mats_=("mid", "sd", "st"), z0=-40, hc=34, lc=62, wear=1.1, n=3):
    """Mur de pierres le long de Y (0 a L), face exterieure en x = 0 vers +X ; trous = (y0, y1, z0, z1), crete(y) : hauteur restante."""
    g, o, z, k = rng(seed), [], z0, 0
    while z < haut_ - 1:
        h = hc * g.uniform(.86, 1.14)
        if haut_ - z - h < hc * .45:
            h = haut_ - z
        J, y = [0.0], lc * g.uniform(.35, 1.0)
        while y < L - lc * .3:
            J.append(y)
            y += lc * g.uniform(.75, 1.25)
        J.append(L)
        T = [t for t in trous if z + h * .5 > t[2] and z + h * .5 < t[3]]
        for t in T:
            J = [j for j in J if abs(j - t[0]) > 12 and abs(j - t[1]) > 12 or j in (0, L)] + [t[0], t[1]]
        J = sorted(J)
        for i, (a, b) in enumerate(zip(J, J[1:])):
            m = (a + b) / 2
            if b - a < 5 or any(t[0] < m < t[1] for t in T) or (crete and z + h * .55 > crete(m)):
                continue
            e = ep * g.uniform(.96, 1.05)
            q = block(e, b - a - .4, h - .3, seed * 211 + k * 23 + i, M[mats_[int(g.integers(len(mats_)))]], n, wear)
            o.append(place(q, (-ep / 2 + g.normal() * ep * .03, m, z), (0, 0, g.normal() * .8)))
        z += h
        k += 1
    return o


def pose(L, loc=(0, 0, 0), r=(0, 0, 0), s=1.0):
    for q in L:
        place(q, loc, r, s)
    return L


# ------------------------------------------------------------------ Lierre
FE = np.array([(0, 0), (-.14, .24), (.16, .60), (.40, .28), (.66, .30), (1.05, 0), (.66, -.30), (.40, -.28), (.16, -.60), (-.14, -.24), (.42, 0)])
FO = [5, 4, 3, 2, 1, 0, 9, 8, 7, 6]


class Peau:
    """Surface de tout un groupe de pieces, pour y coller des plantes."""

    def __init__(s, obs):
        V, F, n = [], [], 0
        for q in obs:
            P = getV(q)
            V += [tuple(p) for p in P.tolist()]
            F += [tuple(v + n for v in p.vertices) for p in q.data.polygons]
            n += len(P)
        s.t = BVHTree.FromPolygons(V, F)

    def pres(s, p):
        a, b, _, d = s.t.find_nearest(tuple(p))
        return np.array(a), np.array(b)


def feuillage(P, Nn, Dd, S, seed, mat="feuil"):
    """Feuilles de lierre a trois pointes : position, normale, direction, taille."""
    g = rng(seed)
    P, Nn, Dd, S = (np.asarray(q, float) for q in (P, Nn, Dd, S))
    Nn = Nn / (np.linalg.norm(Nn, axis=1)[:, None] + 1e-9)
    Dd = Dd - Nn * (Dd * Nn).sum(1)[:, None]
    Dd = Dd / (np.linalg.norm(Dd, axis=1)[:, None] + 1e-9)
    W = np.cross(Nn, Dd)
    u, v = FE[:, 0], FE[:, 1]
    hh = .16 * (1 - np.abs(v) * 2.4) - .30 * np.clip(u, 0, 2) ** 2
    V = P[:, None] + (Dd[:, None] * u[None, :, None] + W[:, None] * v[None, :, None] * g.uniform(.85, 1.15, (len(P), 1, 1)) + Nn[:, None] * hh[None, :, None]) * S[:, None, None]
    F = [(i * 11 + 10, i * 11 + a, i * 11 + b) for i in range(len(P)) for a, b in zip(FO, FO[1:] + FO[:1])]
    o = mesh("lierre", V.reshape(-1, 3), F, M[mat], False)
    T = g.uniform(.15, .85, (len(P), 1)) + np.array([-.25, -.05, .1, 0, .1, .22, .1, 0, .1, -.05, -.2])[None]
    set_col(o, "tint", np.clip(T, 0, 1).reshape(-1).astype(np.float32))
    return o


def lierre(o, peau, p0, d0, L, seed, S=13.0, dens=.8, r=1.8, chute=.12, errance=.32, tige="root", mat="feuil", pas=6.0):
    """Tige qui rampe sur les pierres, feuilles serrees de part et d'autre."""
    g = rng(seed)
    p, d = np.asarray(p0, float), np.asarray(d0, float)
    d /= np.linalg.norm(d)
    C, NN = [], []
    for i in range(int(L / pas)):
        a, n = peau.pres(p)
        C.append(a + n * 1.4)
        NN.append(n)
        d = d + g.normal(0, errance, 3) + np.array((0, 0, -chute))
        d -= n * (d @ n) * .9
        d /= np.linalg.norm(d) + 1e-9
        p = a + n * 1.4 + d * pas
    C, NN = np.array(C), np.array(NN)
    if len(C) < 5:
        return
    o.append(tube(echine(C[::2], len(C)), np.linspace(r, r * .35, len(C)), 6, M[tige]))
    A, B_, E, Z = [], [], [], []
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    for i in range(len(C)):
        for s in (-1, 1):
            for _ in range(2):
                if g.random() > dens:
                    continue
                lat = np.cross(NN[i], T[i]) * s
                q = C[i] + lat * g.uniform(0, S * .55) + T[i] * g.uniform(-3, 3)
                a, n = peau.pres(q)
                A.append(a + n * g.uniform(1.0, 5.0))
                B_.append(n * .9 + np.array((0, 0, .45)) + g.normal(0, .28, 3))
                E.append(lat * .8 + T[i] * .35 + np.array((0, 0, -.55)) + g.normal(0, .30, 3))
                Z.append(S * g.uniform(.62, 1.2) * (1 - .35 * i / len(C)))
    if A:
        o.append(feuillage(A, B_, E, Z, seed + 5, mat))


# ------------------------------------------------------------------ Sculpture par volumes
def plan(v, n, d):
    """Champ d'un demi-espace : garde n.p < d."""
    n = np.asarray(n, float) / np.linalg.norm(n)
    return (v.X * n[0] + v.Y * n[1] + v.Z * n[2] - d).astype(np.float32)


def taille_v(v, F, c, S, seed, n=8, prof=.12, biseau=.05):
    """Abime un volume a peu pres rectangulaire : aretes biseautees, coins sautes. c centre, S demi-dimensions."""
    g = rng(seed)
    c, S = np.asarray(c, float), np.asarray(S, float)
    m = float(S.min()) * 2
    for a in range(3):
        for b in range(a + 1, 3):
            for sa in (-1, 1):
                for sb in (-1, 1):
                    q = np.zeros(3)
                    q[a], q[b] = sa, sb
                    q /= math.sqrt(2)
                    F = np.maximum(F, plan(v, q, float(q @ c + np.abs(q) @ S) - m * biseau * g.uniform(.7, 1.6)))
    for _ in range(n):
        q = np.sign(g.normal(size=3)) * g.uniform(.35, 1, 3)
        q /= np.linalg.norm(q)
        F = np.maximum(F, plan(v, q, float(q @ c + np.abs(q) @ S) - m * g.uniform(.3, 1.6) * prof))
    return F


def sculpte(v, F, mat, seed, faces=9000, rug=.9, ech=16.0, t=None):
    o = v.mesh(np.broadcast_to(F, v.n).astype(np.float32).copy(), M[mat], faces)
    P = getV(o)
    setV(o, P + getN(o) * ((fbm(P / ech + seed, 4, seed) - .8 * np.clip(fbm(P / ech * .7 + 9, 3, seed + 9, ridged=True) - .62, 0, 1)) * rug)[:, None])
    net(o, 38)
    return teinte(o, float(rng(seed).uniform(.25, .8)) if t is None else t)


def roue_v(v, c, R, e, nb=8, rayon=.085, jante=.27, moyeu=.30):
    """Le signe du Val : roue de pierre a jour, axe X."""
    y, z = v.Y - c[1], v.Z - c[2]
    r = np.sqrt(y * y + z * z) + 1e-6
    a = np.arctan2(z, y)
    pas = TAU / nb
    da = np.abs(np.mod(a + pas / 2, pas) - pas / 2)
    jour = np.maximum(np.maximum(r - R * (1 - jante), R * moyeu - r), R * rayon - r * np.sin(da))
    F = np.maximum(np.abs(v.X - c[0]) - e / 2, r - R)
    F = np.maximum(F, plan(v, (1, 0, 0), 1e4))
    F = np.maximum(F, -np.broadcast_to(jour, v.n))
    F = np.maximum(F, (r - R) * .7 + (np.abs(v.X - c[0]) - e / 2) * .7 + e * .10)      # biseau du bord
    return np.minimum(F, np.maximum(np.abs(v.X - c[0]) - e * .68, r - R * moyeu * .72))


# ================================================================== Matieres du Val
def mats():
    H.mats()
    Q = U.M
    Q["st"] = paint("pierre", (.072, .071, .086), (.192, .185, .194), (.372, .354, .332), .035, .83, tint=.75, edge=1.3, cavity=.92, ao=18, bump=.45, moss=.22, bump_scale=.18)
    Q["mid"] = paint("pierre_moyenne", (.054, .054, .070), (.142, .138, .154), (.284, .272, .270), .035, .84, tint=.75, edge=1.3, cavity=.92, ao=18, bump=.45, moss=.30, bump_scale=.18)
    Q["sd"] = paint("pierre_sombre", (.034, .035, .048), (.092, .091, .108), (.196, .188, .196), .035, .84, tint=.7, edge=1.3, cavity=.92, ao=18, bump=.45, moss=.34, bump_scale=.18)
    Q["mou"] = paint("pierre_moussue", (.040, .042, .048), (.116, .114, .116), (.236, .226, .210), .03, .88, tint=.6, edge=1.1, cavity=.95, ao=20, bump=.5, moss=.95, bump_scale=.2)
    Q["root"] = paint("racine", (.024, .017, .014), (.088, .064, .052), (.205, .160, .125), .05, .84, tint=.6, edge=1.3, cavity=.95, ao=14, bump=.55, moss=.55, bump_scale=.4)
    Q["wood"] = paint("bois", (.028, .020, .016), (.092, .066, .050), (.215, .165, .122), .05, .9, tint=.7, streak=(1, 1, .14), edge=1.3, ao=12, bump=.6, moss=.12, bump_scale=.4)
    Q["clair"] = paint("bois_coeur", (.082, .052, .032), (.205, .140, .085), (.360, .270, .172), .06, .86, tint=.6, edge=1.1, ao=8, bump=.6, bump_scale=.5)
    Q["feuil"] = paint("feuille_lierre", (.010, .024, .016), (.036, .082, .036), (.150, .225, .070), .05, .60, tint=1.6, edge=1.0, bump=.15, ao=16, cavity=.9, cool=.2, genre=None)
    Q["rune"] = paint("rune_val", (.02, .19, .17), (.06, .46, .38), (.30, .80, .64), .05, .4, emis=.55, edge=.3, cavity=.2, ao=4, cool=0)
    Q["toile"] = paint("tissu_toile", (.075, .058, .040), (.190, .152, .108), (.330, .280, .210), .05, .92, tint=.5, edge=.8, ao=10, bump=.5, bump_scale=.7)
    Q["torchis"] = paint("torchis", (.080, .066, .052), (.205, .176, .142), (.345, .310, .262), .03, .92, tint=.5, edge=.9, cavity=1.0, ao=18, bump=.6, bump_scale=.3)
    Q["ardoise"] = paint("bardeau_bois", (.022, .022, .027), (.066, .063, .068), (.152, .144, .140), .05, .86, tint=.8, edge=1.4, cavity=.95, ao=10, bump=.6, moss=.40, bump_scale=.4)
    synchro()


def debut():
    reset()
    mats()


# ================================================================== Lot 1 : marches, murailles, bornes, colonnes
def marche(v):
    """Grande marche : 200 (Y) x 84 (X), dessus a z = 26, nez en +X qui deborde d'un pouce sur la contremarche."""
    debut()
    g = rng(510 + v)
    J = ([-100, 100], [-100, 24, 100], [-100, 100], [-100, -44, 38, 100])[v]
    o = []
    for i, (a, b) in enumerate(zip(J, J[1:])):
        L, m = b - a + .3, (a + b) / 2
        o.append(place(block(75, L, 55, 520 + v * 9 + i, M[("sd", "mid", "sd")[(i + v) % 3]], 9, .85), (-4, m, -40)))

        def dalle(i=i, L=L):
            q = taille(84, L, 15, 540 + v * 9 + i, M[("st", "mid", "st", "st")[(i * 2 + v) % 4]], 46, 3.6, .6, .5)
            P = getV(q)
            haut = sstep(9, 14, P[:, 2])
            bout = sstep(0, 26, 100 - np.abs(P[:, 1] + m))   # les bouts du module restent a la meme hauteur
            P[:, 2] -= haut * bout * (2.4 * np.exp(-((P[:, 1] + m - (18, -20, 6, -4)[v]) / 52) ** 2) * sstep(-42, 30, P[:, 0]) + 1.1 * np.clip(fbm(P / 38 + v * 3, 3, 9 + v), -1, 1))
            P[:, 2] -= sstep(30, 42, P[:, 0]) * haut * 2.2 * bout      # nez arrondi par les pas
            setV(q, P)
            for k in range((5, 3, 4, 3)[v]):                  # eclats du nez, francs
                R = g2.uniform(9, 17) if k else g2.uniform(19, 25)
                y = g2.uniform(-L / 2 + R + 4, L / 2 - R - 4)
                eclat(q, (42 + R * .34, y, 15 + R * .30), R, 60 + k + v * 7 + i * 3)
            for k in range(2):                                # fentes courtes parties du nez
                y, d = g2.uniform(-L * .4, L * .4), g2.normal() * .5
                P = getV(q)
                t = 42 - P[:, 0]
                e = np.abs(P[:, 1] - y - d * t - 2.4 * np.sin(t / 7 + k))
                P[:, 2] -= 1.8 * np.clip(1 - e / 2.6, 0, 1) * sstep(g2.uniform(30, 62), 8, t) * (P[:, 2] > 12)
                setV(q, P)
            return net(q, 27)
        s0 = 700 + v * 9 + i
        if v == 2:
            def fab():
                global g2
                g2 = rng(s0)
                return dalle()
            ab = fendre(fab, 6, .8)
            o += pose(ab, (0, m, 11))
        else:
            global g2
            g2 = rng(s0)
            o.append(place(dalle(), (0, m, 11 + (g.uniform(-.7, .3) if len(J) > 2 else 0))))
    for i in range((3, 4, 5, 4)[v]):                         # petits eclats restes au pied du nez
        s = g.uniform(4, 11)
        o.append(place(caillou(s * 1.3, s, s * .7, 560 + i + v * 9, "st", 12, 2), (g.uniform(37, 41), g.uniform(-88, 88), 1 + s * .1), tuple(g.uniform(-30, 30, 3))))
    peau = Peau(o)
    fe = [[], [], [], []]
    for i in range((3, 3, 4, 3)[v]):                         # pousses dans les joints
        y = float(J[1] if len(J) > 2 and i == 0 else g.uniform(-80, 80))
        for k in range(5):
            p, n = peau.pres((34 + g.normal() * 3, y + g.normal() * 5, 8 + g.normal() * 3))
            fe[0].append(p + n * 1.5), fe[1].append(n + (0, 0, .7) + g.normal(0, .3, 3)), fe[2].append((1, g.normal(), -.2)), fe[3].append(g.uniform(5, 9))
    o.append(feuillage(*fe, 580 + v))
    fini(o, "Marche%d" % v, 1024, cible=(0, 0, 6), dist=420, az=-28, el=40)


def muraille(v):
    """Rempart de base : 300 (Y) x 130 (X) x 210. Soubassement en saillie, gros blocs, chemin de ronde et merlons larges."""
    debut()
    g = rng(610 + v)
    o = []
    rangee(o, 65, -150, 150, -40, 62, 130, 150, 611 + v, ("sd", "sd", "mid"), 1.2, 10)
    trou = {(1, 1), (2, 2)} if v else {(2, 1)}
    z = 21
    for k, h in enumerate((44, 42, 40)):                      # trois assises : une pierre sur deux est boutisse
        dec = k % 2
        J = np.array([-150, -50, 50, 150], float) if not dec else np.array([-150, -100, 0, 100, 150], float)
        J[1:-1] += g.uniform(-9, 9, len(J) - 2)
        if k == 1 - v:                                       # agrafe de fer a cheval sur un joint
            y = J[2 - v]
            o.append(place(taille(3.4, 46, 7, 694, M["rust"], 6, 1.0, 0, 0), (58.6, y, z + h * .52)))
            o += [place(taille(7, 9, 12, 695, M["rust"], 6, 2.0, 0, 0), (58.4, y + s_ * 20, z + h * .52 - 2.5)) for s_ in (-1, 1)]
        for i, (a, b) in enumerate(zip(J, J[1:])):
            e = 112 + g.uniform(-3, 5)
            if (k, i) in trou:                               # pierre retiree : trou d'ombre
                o.append(place(block(70, b - a + .4, h, 640 + i, M["void"], 4, .3), (-10, (a + b) / 2, z)))
                o.append(place(block(26, (b - a) * .46, h * .62, 645 + i + v, M["mid"], 7, 2.0), (28, a + (b - a) * .32, z + 1), (3, 8, 9)))
                continue
            o.append(place(bloc(e, b - a + .3, h + .4, 620 + v * 40 + k * 7 + i, ("mid", "sd", "mid", "st")[int(g.integers(4))], 15, 5.5, 1.5), (57 - e / 2 + g.normal() * 1.5, (a + b) / 2, z)))
        z += h
    # Bandeau, chemin de ronde
    for i, (a, b) in enumerate(((-150, -52), (-52, 48), (48, 150))):
        o.append(place(taille(128, b - a + .2, 19, 660 + i + v * 5, M["st"], 13, 5, 1.0), (0, (a + b) / 2, 146)))
    for i, (a, b) in enumerate(((-150, -96), (-96, -30), (-30, 44), (44, 104), (104, 150))):
        o.append(vecu(place(taille(74, b - a - 1.6, 8, 670 + i + v * 7, M[("mid", "sd", "mid", "st", "mid")[i]], 10, 2.4, .8), (-13, (a + b) / 2, 161)), 675 + i + v * 5, 1.4, .012, .3, 1, (6, 14)))
    # Merlons larges devant, muret bas derriere ; pas de 150 pour se raccorder
    for i, y in enumerate((-75, 75)):
        if v and i:                                          # merlon ebreche
            q = place(bloc(38, 98, 46, 684, "mid", 30, 4, 1), (43, y, 163))
            f = brisure(186, 20, 8, 46, 7)
            rabot(q, lambda a, b: f((a - 43) * 1.4, b - y))
            o.append(net(q, 30))
            o.append(place(block(26, 40, 24, 686, M["st"], 8, 2.0), (6, y + 26, 166), (9, -12, 34)))
            continue
        o.append(place(bloc(38, 98, 33, 680 + i + v * 3, ("st", "mid")[i], 13, 4, 1.4), (43, y, 163)))
        o.append(place(taille(47, 107, 15, 682 + i + v * 3, M["st"], 13, 5.5, 1.4), (43, y, 195)))
    for i, (a, b) in enumerate(((-150, -58), (-58, 42), (42, 150))):
        o.append(place(block(24, b - a + .3, 20 + g.uniform(-1, 2), 690 + i + v * 5, M[("sd", "mid", "sd")[i]], 8, 1.3), (-52, (a + b) / 2, 163)))
    pe = Peau(o)
    eboulis(o, 5 + 5 * v, (60, 74, -130, 130), 697 + v, (8, 26))
    if v:
        lierre(o, pe, (40, -128, 212), (.3, .4, -1), 250, 1, 15, .85)
        lierre(o, pe, (50, -60, 205), (.4, -.2, -1), 190, 2, 14, .8)
        lierre(o, pe, (62, 148, 150), (.1, -.7, -.6), 230, 3, 15, .85)
        lierre(o, pe, (64, 30, 160), (.2, .5, -1), 120, 4, 13, .7)
        lierre(o, pe, (30, -100, 212), (-1, -.3, 0), 110, 5, 14, .8)
    else:
        lierre(o, pe, (50, 118, 205), (.4, -.3, -1), 210, 6, 14, .8)
        lierre(o, pe, (64, 20, 160), (.2, .6, -1), 130, 7, 13, .75)
        lierre(o, pe, (30, 96, 212), (-1, .2, 0), 80, 8, 13, .8)
    fini(o, "Muraille%d" % v, 2048, cible=(0, 0, 95), dist=790)


def anneau(o, r0, ep, h, z, nb, mats_, seed, gap=1.4, wear=1.2, sub=6, da=0.0, prof=None, skip=(), jit=1.4):
    """ring() avec un ton par pierre."""
    g = rng(seed)
    for q in ring(r0, ep, h, z, nb, M[mats_[0]], seed, gap, prof, sub, wear, da, jit, skip):
        q.data.materials[0] = M[mats_[int(g.integers(len(mats_)))]]
        o.append(q)


def muraillebout():
    """Tour ronde basse qui finit un rempart : diametre 210, haut 270, vasque de bronze."""
    debut()
    o = []
    anneau(o, 60, 45, 60, -40, 12, ("sd", "sd", "mid"), 1, 1.4, 1.3, 9)
    for k, (z, h) in enumerate(((19, 42), (60, 40), (99, 38), (136, 36))):
        anneau(o, 54, 38, h, z, 10, ("mid", "sd", "mid", "st"), 5 + k, 1.4, 1.2, 9, k * .33, None, (3,) if k == 2 else ())
    o.append(lathe([(56, 90), (56, 145)], 30, M["void"], cap=False))
    anneau(o, 48, 57, 18, 171, 13, ("st",), 12, 1.4, 1.1, 8, .1)
    o.append(disc(60, 184, M["mid"], 40))
    anneau(o, 8, 52, 9, 181, 8, ("mid", "sd", "st"), 14, 1.6, 1.0, 6, .2)
    for i in range(6):                                       # six merlons courbes
        a = (i + .5) * 60
        o.append(courbe(68, 103, a - 19, a + 19, 187, 226 - (15 if i == 1 else 0), "mid", 20 + i, 11, 4.0, .5, .6))
        if i != 1:
            o.append(courbe(64, 106, a - 21, a + 21, 224, 238, "st", 30 + i, 12, 5.0, .5, .9))
    # Pied de pierre et vasque
    o += [place(taille(50, 50, 14, 40, M["sd"], 10, 4, .5), (0, 0, 188), (0, 0, 20)), lathe([(.01, 200), (21, 200), (16, 206), (14, 222), (18, 230), (.01, 230)], 8, M["mid"], smooth=False)]
    v = lathe([(.01, 227), (15, 227), (24, 231), (38, 242), (45, 256), (46, 264), (42, 266), (37, 262), (30, 252), (.01, 250)], 40, M["bronze"])
    P = getV(v)
    a = np.arctan2(P[:, 1], P[:, 0])
    P[:, :2] *= (1 + .035 * np.cos(a * 8) * sstep(232, 262, P[:, 2]))[:, None]
    setV(v, P)
    o.append(v)
    for k in range(4):
        a = k * TAU / 4 + .5
        c, s = math.cos(a), math.sin(a)
        o += horn([(c * 18, s * 18, 224), (c * 41, s * 41, 236), (c * 51, s * 51, 256), (c * 47, s * 47, 270)], 4.6, 1.2, M["iron"], 18, 0, 9)
    for k in range(24):
        a, q = k * 2.4, 3 + 6.6 * math.sqrt(k)
        o.append(place(caillou(17, 14, 13, 70 + k, "sd", 14, 2), (math.cos(a) * q, math.sin(a) * q, 256), (k * 40, k * 25, k * 70)))
    o.append(place(lathe([(.01, 0), (36, 0), (26, 6), (.01, 9)], 24, M["fire"]), (0, 0, 251)))
    pe = Peau(o)
    lierre(o, pe, (95, 34, 170), (.2, -.4, -1), 200, 41, 14, .8)
    lierre(o, pe, (88, -52, 236), (.4, -.1, -1), 190, 42, 14, .8)
    lierre(o, pe, (40, -96, 168), (.2, -.2, -1), 150, 43, 13, .7)
    eboulis(o, 5, (84, 104, -60, 60), 44, (8, 22))
    fini(o, "MurailleBout", 2048, cible=(0, 0, 118), dist=880)


def borne():
    """Borne de voie : fut taille a pans, roue de pierre a jour au sommet."""
    debut()
    o = [place(block(60, 60, 54, 1, M["sd"], 11, 1.1), (0, 0, -40)), place(taille(49, 49, 11, 2, M["st"], 11, 4, 1.0), (0, 0, 13))]
    v = Vol((-22, -34, 20), (22, 34, 152), .9)
    k = np.clip((v.Z - 22) / 78, 0, 1)
    ax, ay = 18.5 - 4.5 * k, 20.5 - 5.0 * k
    F = np.maximum(np.maximum(np.abs(v.X) - ax, np.abs(v.Y) - ay), np.abs(v.Z - 58) - 40)
    F = np.maximum(F, (np.abs(v.X) + np.abs(v.Y) - (ax + ay - 7.5)) * .707)
    for s in (-1, 1):                                        # panneau creuse et vague gravee sur les deux faces
        p = np.maximum(np.maximum(np.abs(v.Y) - 9.6, np.abs(v.Z - 57) - 27), -(s * v.X - ax + 2.4))
        F = np.maximum(F, -p)
        for j in range(3):
            q = np.linspace(-1, 1, 9)
            pts = [(s * (ax_(40 + j * 17) - 1.6), 8.4 * u, 40 + j * 17 + 5.5 * math.sin(u * 3.1)) for u in q]
            F = smin(F, trait(pts, [2.0] * 9)[0](v.X, v.Y, v.Z), 1.0)
    F = np.minimum(F, np.maximum(np.maximum(np.abs(v.X) - 17, np.abs(v.Y) - 18.5), np.abs(v.Z - 97) - 4.5))
    F = np.minimum(F, roue_v(v, (0, 0, 121), 29.5, 19, 8, .125, .30, .32))
    a = np.arctan2(v.Z - 121, v.Y) + .10 * np.sin(v.X / 4)   # la roue a perdu un morceau de jante
    r = np.sqrt(v.Y ** 2 + (v.Z - 121) ** 2)
    F = np.maximum(F, -np.maximum(np.maximum((.52 - a) * r, (a - 1.22) * r), 14 + 1.5 * np.sin(v.X / 3) - r))
    o.append(sculpte(v, F, "st", 5, 15000, .55, 9))
    o += [place(q, (0, 0, 0)) for q in ()]
    q = np.linspace(0, TAU, 33)                              # cercle de bronze autour du fut
    o.append(latte(np.stack([np.sign(np.cos(q)) * np.minimum(np.abs(np.cos(q)) * 25, 19.4), np.sign(np.sin(q)) * np.minimum(np.abs(np.sin(q)) * 27, 21.4), 0 * q + 26.5], 1), 7, 3, 7, "bronze", (0, 0, 1), usure=.4))
    pe = Peau(o)
    lierre(o, pe, (16, 20, 60), (.3, -.6, -.6), 80, 11, 9, .7, 1.2)
    lierre(o, pe, (-18, -16, 80), (.3, -.6, -.6), 110, 12, 9, .7, 1.2)
    eboulis(o, 7, (-32, 32, 26, 36), 13, (6, 15))
    fini(o, "Borne", 1024, cible=(0, 0, 66), dist=430, az=-32, el=30)


def ax_(z):
    return 18.5 - 4.5 * min(1, max(0, (z - 22) / 78))


def tambour(R, h, seed, mat="st", can=16, prof=.085, n=None):
    """Tambour de colonne cannele, dense pour pouvoir le casser."""
    nz = n or max(8, int(h / 3.4))
    z = np.linspace(0, h, nz)
    b = 2.2
    pr = [(.01, 0), (R * .35, 0), (R * .7, 0), (R - b, 0)] + [(R, q) for q in np.clip(z, b, h - b)] + [(R - b, h)] + [(R * k, h) for k in np.linspace(.92, .06, 12)] + [(.01, h)]
    o = lathe(pr, 112, M[mat])
    P = getV(o)
    a = np.arctan2(P[:, 1], P[:, 0])
    r = np.hypot(P[:, 0], P[:, 1])
    k = 1 - prof * np.abs(np.cos(a * can / 2)) ** .55 * sstep(R * .8, R * .97, r) * sstep(0, 3, P[:, 2]) * sstep(h, h - 3, P[:, 2]) + prof * .35
    P[:, :2] *= k[:, None]
    setV(o, P)
    P = getV(o)
    setV(o, P + getN(o) * (fbm(P / 13 + seed, 4, seed) * 1.0)[:, None])
    g = rng(seed)
    for i in range(3):
        a, zz, q = g.uniform(0, TAU), h * float(g.integers(0, 2)), g.uniform(6, 15)
        eclat(o, (math.cos(a) * (R + q * .45), math.sin(a) * (R + q * .45), zz), q, seed * 3 + i)
    net(o, 34)
    return teinte(o, g.uniform(.25, .8))


def chapiteau():
    """Chapiteau a deux rouleaux, volutes gravees sur les faces +X et -X."""
    v = Vol((-42, -54, -4), (42, 54, 46), .95)
    r = np.sqrt(v.X ** 2 + v.Y ** 2)
    F = np.maximum(r - 30 - np.clip(v.Z, 0, 28) * .22, np.abs(v.Z - 13) - 14)
    for s in (-1, 1):
        k = 16.5 - 4.5 * (1 - np.clip(np.abs(v.X) / 34, 0, 1) ** 2) + 1.2 * np.cos(v.X / 34 * 9.4)
        F = np.minimum(F, np.maximum(np.sqrt((v.Y - s * 33) ** 2 + (v.Z - 13) ** 2) - k, np.abs(v.X) - 35))
    F = np.minimum(F, np.maximum(np.maximum(np.abs(v.X) - 31, np.abs(v.Y) - 33), np.abs(v.Z - 22) - 6))
    F = np.minimum(F, taille_v(v, np.maximum(np.maximum(np.abs(v.X) - 36, np.abs(v.Y) - 48), np.abs(v.Z - 35) - 7), (0, 0, 35), (36, 48, 7), 4, 5, .3, .10))
    q = np.linspace(0, 4.4 * math.pi, 46)
    for x in (-1, 1):
        for s in (-1, 1):
            w = 13.6 * (1 - q / 15.5) + .4
            F = np.maximum(F, -trait([(x * 35.5, s * (33 + math.cos(a + 1.57) * b), 13 + math.sin(a + 1.57) * b) for a, b in zip(q, w)], np.linspace(2.5, 1.7, 46))[0](v.X, v.Y, v.Z))
    F = np.maximum(F, plan(v, (.5, -.75, .45), 52))
    return sculpte(v, F, "st", 77, 15000, .7, 10)


def colonne(v):
    """Colonnes brisees : 0 haute de 260, 1 haute de 120 avec son chapiteau tombe."""
    debut()
    g = rng(720 + v)
    o = [place(block(104, 104, 52, 1 + v, M["sd"], 12, 1.2), (0, 0, -40)), place(taille(88, 88, 11, 3 + v, M["mid"], 12, 4, 1.2), (0, 0, 11), (0, 0, g.normal() * 2))]
    o.append(teinte(U.displace(lathe([(.01, 21), (36, 21), (41, 24), (42, 28), (39, 32), (35, 34), (38, 37), (38, 40), (34, 43), (.01, 43)], 72, M["st"]), lambda P: .8 * fbm(P / 14, 3, 5)), .6))
    H_ = [(43, 66), (109, 64), (173, 96)] if v == 0 else [(43, 78)]
    for i, (z, h) in enumerate(H_):
        q = tambour(32.5 - i * .8, h, 10 + i + v * 5, ("st", "mid", "st")[i])
        if i == len(H_) - 1:
            f = brisure(h - (24 if v == 0 else 20), 21 if v == 0 else 20, 8 + v * 3, 32, 6)
            rabot(q, f)
        o.append(place(q, (g.normal() * 1.3 * i, g.normal() * 1.3 * i, z), (0, 0, g.uniform(0, 40))))
    if v == 0:
        t = rabot(tambour(31, 52, 23, "mid"), brisure(40, 14, 4, 32, 3))
        o.append(place(t, (62, 44, 2), (82, 8, 34)))
    else:
        t = tambour(31, 56, 24, "st")
        o.append(place(t, (26, 92, -2), (84, 0, 66)))
        o.append(place(chapiteau(), (70, -54, 27), (6, -74, 24)))
    pe = Peau(o)
    if v == 0:
        lierre(o, pe, (30, -10, 215), (.1, .5, -.8), 250, 31, 13, .85, 2.0, .16, .22)
        lierre(o, pe, (-10, -34, 190), (.7, -.2, -.6), 210, 32, 13, .8, 2.0, .10, .25)
        lierre(o, pe, (-34, 0, 160), (.0, .5, -.6), 160, 33, 12, .75)
    else:
        lierre(o, pe, (32, 6, 100), (0, .6, -.7), 150, 34, 13, .85)
        lierre(o, pe, (30, 80, 34), (.2, .6, .2), 110, 35, 12, .8)
    eboulis(o, 11 + 4 * v, (20, 84, -70, 84), 36 + v, (8, 26))
    fini(o, "Colonne%d" % v, 2048, cible=(16, 0, 108 if v == 0 else 42), dist=760 if v == 0 else 600, el=32)


# ================================================================== Bois et eau
def souche():
    """Vieille souche abattue a la hache : charniere d'echardes, cernes, racines en serres."""
    debut()
    g = rng(31)
    o = []
    S = echine([(0, 0, -40), (0, 0, 0), (3, 1, 34), (5, 0, 66), (6, -2, 92)], 60)
    u = np.linspace(0, 1, 60)
    o.append(tronc(S, 58 * (1 - .10 * u) * (1 + .75 * np.exp(-u * 7)), 1.2, 4, M["root"]))
    top = getV(o[0])[-1, 2]
    n, m = 34, 90                                            # coupe : cernes et fentes rayonnantes
    A, R_ = np.meshgrid(np.arange(m) / m * TAU, np.linspace(.02, 1, n))
    bord = np.array([np.max([(p[:2] - (6, -2)) @ (math.cos(a), math.sin(a)) for p in getV(o[0])[-150:]]) for a in np.arange(m) / m * TAU]) * .985
    x, y = 6 + np.cos(A) * R_ * bord, -2 + np.sin(A) * R_ * bord
    P0 = np.stack([x.ravel() / 30, y.ravel() / 30, 0 * x.ravel()], 1)
    w = R_ + .05 * fbm(P0, 3, 3).reshape(R_.shape)
    z = top - 1 + .7 * np.sin(w * 46) * (R_ > .1) + 5 * fbm(P0 * 1.4, 3, 7).reshape(R_.shape)
    for a, d in ((.4, 9), (2.1, 6), (3.6, 10), (5.0, 7)):
        z -= d * np.exp(-((np.angle(np.exp(1j * (A - a - .12 * np.sin(R_ * 7)))) * R_ * 40) / 2.4) ** 2) * sstep(.05, .5, R_)
    z += 9 * sstep(-10, -46, x)                              # le cote de la charniere est reste plus haut
    F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)] + [tuple(range(m))]
    c = mesh("coupe", np.stack([x, y, z], -1).reshape(-1, 3), F, M["clair"])
    if getN(c)[m * 10, 2] < 0:
        c.data.flip_normals()
    set_col(c, "tint", np.clip(.5 + .45 * np.sin(w * 46), 0, 1).ravel().astype(np.float32))
    o.append(c)
    for i in range(13):                                      # echardes de la charniere
        a = math.pi + g.normal() * .55
        r = 50 * g.uniform(.72, 1.0)
        p = np.array((6 + math.cos(a) * r, -2 + math.sin(a) * r, top - 6))
        l = g.uniform(16, 52)
        o.append(madrier(p, p + (g.normal() * 5 - 4, g.normal() * 5, l), g.uniform(5, 12), g.uniform(3, 6), 40 + i, "clair", (-math.sin(a), math.cos(a), 0), (0, .9)))
    for i in range(8):
        a = i * TAU / 8 + g.normal() * .18
        c_, s, l = math.cos(a), math.sin(a), g.uniform(110, 172)
        k = g.normal() * 24
        K = [(c_ * 26, s * 26, 66), (c_ * 62, s * 62, 34), (c_ * l * .68 - s * k, s * l * .68 + c_ * k, 15), (c_ * l - s * k * 1.8, s * l + c_ * k * 1.8, -26)]
        o.append(tronc(echine(K, 44), 25 - 20 * np.linspace(0, 1, 44) ** .8, 1.2, 60 + i, M["root"]))
    # Hache oubliee dans la coupe
    h = [madrier((0, 0, 0), (0, 0, 84), 5.2, 3.8, 90, "wood", arc=0, usure=.6)]
    v = Vol((-6, -34, 60), (6, 10, 98), .7)
    b = np.maximum(np.maximum(np.abs(v.X) - np.clip(3.6 + (v.Y + 4) * .10, .3, 4), -(v.Y + 28)), np.maximum(v.Y - 6, np.abs(v.Z - 79) - (8 + np.clip(-v.Y - 4, 0, 40) * .42)))
    h.append(sculpte(v, b, "rust", 91, 1500, .4, 6))
    o += pose(h, (0, 0, 0), (118, 0, 28))
    P = np.concatenate([getV(q) for q in h[1:]])
    d = np.array((14, 4, top - 3)) - P[P[:, 2].argmin()]
    pose(h, tuple(d))
    for i in range(9):                                       # champignons en consoles
        a = g.uniform(-1.3, 1.0)
        q, nn = Peau(o[:1]).pres((math.cos(a) * 90, math.sin(a) * 90, 18 + i * 7)) if i else Peau(o[:1]).pres((90, 0, 30))
        s = g.uniform(8, 17)
        k = lathe([(.01, 5), (s * .5, 4.2), (s, 1), (s * .96, -1.2), (.01, -2.6)], 22, M["toile"])
        o.append(place(k, tuple(q + nn * s * .2), (g.normal() * 6, g.normal() * 6, 0)))
    pe = Peau(o)
    lierre(o, pe, (40, 40, 70), (.2, .3, -.8), 130, 95, 12, .75)
    fini(o, "Souche", 2048, cible=(0, 0, 40), dist=640, el=36)


def racines(v):
    """Racines geantes qui sortent d'un talus (-X) et retombent vers le joueur (+X) : 300 (Y) x 160 (X) x 90."""
    debut()
    g = rng(740 + v)
    o = []
    for i in range(6):                                       # grosses racines, du haut du talus au sol
        y = -112 + i * 44 + g.normal() * 9
        d = g.normal() * 42
        zt = g.uniform(52, 76)
        K = [(-92, y - d * .4, zt - 34), (-62, y - d * .2, zt), (-22, y + d * .1, zt * .86), (18, y + d * .55, zt * .36), (50 + g.uniform(0, 14), y + d * 1.0, 9), (84, y + d * 1.5, -30)]
        S = echine(K, 70)
        t = np.linspace(0, 1, 70)
        S[:, 1] = np.clip(S[:, 1] + 7 * np.sin(t * 7 + i) * t, -140, 140)
        o.append(tronc(S, (g.uniform(17, 25) if i % 2 == 0 else g.uniform(11, 16)) * (1 - .72 * t ** 1.3) + 1, 1.2, 750 + i + v * 11, M["root"]))
    for i in range(5):                                       # talus moussu sous les racines
        q = caillou(g.uniform(96, 120), g.uniform(84, 108), g.uniform(72, 92), 730 + i + v * 7, ("mou", "mou", "sd")[i % 3], 12, 4)
        o.append(place(q, (-52 + g.normal() * 8, -108 + i * 54 + g.normal() * 6, 2), (g.normal() * 8, 16 + g.normal() * 8, g.uniform(0, 360))))
    for i in range(4 + v):                                   # traverses qui passent par-dessus
        y0, y1 = (g.uniform(-138, -40), g.uniform(40, 138)) if i % 2 else (g.uniform(50, 138), g.uniform(-130, 0))
        x0 = -52 + i * 26
        z = 58 - i * 9
        K = [(x0 - 14, y0 - 16 * np.sign(y1 - y0), -20), (x0, y0, z * .62), (x0 + g.normal() * 8, (y0 * .6 + y1 * .4), z + 16), (x0 + 12, (y0 * .25 + y1 * .75), z * .8), (x0 + 24, y1, -22)]
        o.append(tronc(echine(K, 70), np.linspace(g.uniform(9, 14), 3.0, 70), 1.2, 770 + i + v * 11, M["root"]))
    if v:                                                    # une crosse qui se dresse
        o.append(tronc(D.crook((-10, 60, 0), .3, 52, 26, 24, 1.3, -30, 8, 5, 80), 15 * (1 - .88 * np.linspace(0, 1, 80)), 1.2, 5, M["root"]))
    for i in range(16):                                      # radicelles
        y = g.uniform(-140, 140)
        x = g.uniform(-30, 40)
        l = g.uniform(24, 52)
        a = g.uniform(-.9, .9)
        K = [(x, y, g.uniform(10, 22)), (x + math.cos(a) * l * .5, np.clip(y + math.sin(a) * l * .5, -144, 144), g.uniform(5, 9)), (x + math.cos(a) * l, np.clip(y + math.sin(a) * l, -146, 146), -8)]
        o.append(tube(echine(K, 12), np.linspace(3.4, .8, 12), 6, M["root"], wob=.6, seed=i))
    pe = Peau(o)
    eboulis(o, 14, (-60, 62, -138, 138), 790 + v, (12, 42), ("sd", "mid", "mou"), -5)
    for i in range(4):
        y = g.uniform(-120, 120)
        lierre(o, pe, (-40, y, 80), (.8, g.normal() * .4, -.3), 120, 795 + i + v * 5, 12, .7)
    fini(o, "Racines%d" % v, 2048, cible=(-5, 0, 22), dist=640, el=42)


def galet(v):
    """Galets de riviere, roules mais ebreches ; quelques-uns mouilles, plus sombres."""
    debut()
    Q = U.M
    Q["g0"] = paint("pierre_galet", (.050, .056, .068), (.132, .140, .156), (.280, .280, .282), .06, .62, tint=1.1, edge=1.0, cavity=.95, ao=14, bump=.3, moss=.10, bump_scale=.3)
    Q["g1"] = paint("pierre_galet_brun", (.058, .046, .040), (.158, .130, .112), (.315, .275, .236), .06, .66, tint=1.1, edge=1.0, cavity=.95, ao=14, bump=.3, moss=.14, bump_scale=.3)
    Q["g2"] = paint("pierre_galet_vert", (.034, .048, .046), (.092, .122, .110), (.205, .240, .205), .06, .62, tint=1.1, edge=1.0, cavity=.95, ao=14, bump=.3, moss=.45, bump_scale=.3)
    synchro()
    g = rng(810 + v)
    pris, o = [], []
    L, W = ((74, 50), (56, 48), (112, 40))[v]
    for i in range(700):
        s = (50, 40, 31, 23, 16, 11)[min(5, i // 60 if i < 240 else 3 + i // 160)] * g.uniform(.8, 1.2)
        a, d = g.uniform(0, TAU), math.sqrt(g.random()) * (1 if i > 60 else .7)
        y, x = math.cos(a) * d * L, math.sin(a) * d * W + (12 * math.cos(math.cos(a) * d * 2.4) if v == 2 else 0)
        if any(math.hypot(x - p[0], y - p[1]) < (s + p[2]) * .47 for p in pris) or len(pris) > (40, 32, 52)[v]:
            continue
        pris.append((x, y, s))
        q = ico(4 if s > 24 else 3, M["g%d" % int(g.integers(3))], "galet")
        P = getV(q)
        P = P * (1 + .13 * fbm(P * 1.1 + i * 3.1, 2, i))[:, None]
        P = chiseled(P, rng(820 + i + v * 60), 5, .74, .96, .16)       # quelques meplats doux
        P = chiseled(P, rng(920 + i + v * 60), 2, .80, .95, .02)       # un ou deux eclats francs
        P /= np.abs(P).max(0)
        setV(q, P * np.array((s * g.uniform(.8, 1.0), s * g.uniform(.95, 1.35), s * g.uniform(.46, .66))) * .5)
        net(q, 32)
        o.append(place(teinte(q, g.uniform(0, 1)), (x, y, s * .10), (g.normal() * 9, g.normal() * 9, g.uniform(0, 360))))
    fini(o, "Galet%d" % v, 1024, -8, cible=(0, 0, 4), dist=330 if v < 2 else 420, el=42)


VERTS = [(.030, .086, .052), (.044, .108, .050), (.026, .070, .056), (.070, .124, .046)]


def roseau(v):
    """Roseaux peints par sommet, vent dans l'alpha ; 0 : massettes hautes, 1 : iris et tiges cassees."""
    reset()
    g = rng(840 + v)
    if v == 0:
        parts = [N.strips(841, 34, 168, 4.2, 40, [(.050, .098, .052), (.070, .124, .050), (.040, .082, .056), (.112, .136, .056)], .50, 8, 1.8, .06), N.strips(842, 16, 92, 6.0, 44, VERTS, 1.1, 6, 1.4, .25)]
        nb = 9
    else:
        parts = [N.strips(843, 30, 104, 7.4, 34, VERTS, .85, 7, 1.7, .12), N.strips(844, 14, 58, 9.0, 40, [(.030, .080, .058), (.050, .100, .050)], 1.3, 6, 1.3, .35), N.strips(845, 9, 120, 3.0, 34, [(.150, .120, .062), (.180, .150, .080)], .9, 6, 1.4, .2)]
        nb = 3
    V, F, C, A = [], [], [], []

    def tige(P, R, cs, seg=7, a0=0.0):
        b = len(V)
        P = np.asarray(P, float)
        for i, p in enumerate(P):
            for k in range(seg):
                a = k * TAU / seg
                V.append((p[0] + math.cos(a) * R[i], p[1] + math.sin(a) * R[i], p[2]))
                C.append(np.array(cs[i]) * (.78 + .34 * (math.sin(a) * .6 + .5)))
                A.append(min(1.0, max(0, p[2] / 170)) ** 2)
        for i in range(len(P) - 1):
            for k in range(seg):
                F.append((b + i * seg + k, b + i * seg + (k + 1) % seg, b + (i + 1) * seg + (k + 1) % seg, b + (i + 1) * seg + k))
        F.append(tuple(b + (len(P) - 1) * seg + k for k in range(seg)))
    for i in range(nb):
        a, d = g.uniform(0, TAU), 34 * math.sqrt(g.random())
        x, y, h = math.cos(a) * d, math.sin(a) * d, g.uniform(128, 186) * (1 if v == 0 else .72)
        l = g.normal(0, 9, 2)
        q = np.linspace(0, 1, 9)
        P = np.stack([x + l[0] * q ** 2, y + l[1] * q ** 2, -36 + (h + 36) * q], 1)
        tige(P, [1.5] * 9, [(.080, .110, .045)] * 9, 6)
        t = P[-1]
        z = np.array([-30, -28, -24, -6, -2, 0])             # massette brune, puis pointe
        tige(np.stack([t[0] + 0 * z, t[1] + 0 * z, t[2] + z], 1), [1.4, 4.2, 5.0, 5.0, 4.0, 1.4], [(.060, .030, .016), (.110, .056, .028), (.150, .078, .038), (.170, .092, .046), (.120, .066, .034), (.08, .05, .03)], 9)
        tige([t, t + (0, 0, 9), t + (0, 0, 18)], [1.3, .9, .2], [(.13, .12, .06)] * 3, 5)
    if v:                                                    # fleurs d'iris, jaune sourd
        for i in range(6):
            a, d = g.uniform(0, TAU), 30 * math.sqrt(g.random())
            x, y, h = math.cos(a) * d, math.sin(a) * d, g.uniform(78, 112)
            tige([(x, y, -30), (x, y, h * .5), (x + 2, y, h)], [1.2, 1.1, 1.0], [(.07, .11, .045)] * 3, 5)
            for k in range(6):
                q, r = k * TAU / 6 + i, 11 if k % 2 else 7.5
                c, s = math.cos(q), math.sin(q)
                b = len(V)
                z = h + (6 if k % 2 == 0 else 0)
                V.extend([(x + 2, y, h), (x + 2 + c * r * .55 - s * 3.6, y + s * r * .55 + c * 3.6, z + 5), (x + 2 + c * r * .55 + s * 3.6, y + s * r * .55 - c * 3.6, z + 5), (x + 2 + c * r, y + s * r, z + (10 if k % 2 == 0 else -1))])
                C.extend([np.array((.30, .16, .03)), np.array((.62, .42, .09)), np.array((.62, .42, .09)), np.array((.78, .60, .20))])
                A.extend([.5] * 4)
                F.append((b, b + 2, b + 3, b + 1))
    parts.append((np.array(V), F, np.array(C), np.array(A)))
    plante("Roseau%d" % v, parts, 80 if v == 0 else 52, 620 if v == 0 else 440)


def plante(nom, parts, z, dist, haut=.6):
    nm = "SM_K_" + nom
    vm = vc_mat()
    obs = []
    for V, F, C, A in parts:
        o = mesh("p", V, F, vm)
        vcol(o, C, A)
        obs.append(o)
    o = join(obs, nm)
    Nn = getN(o) * (1 - haut) + np.array([0, 0, 1]) * haut
    Nn /= np.linalg.norm(Nn, axis=1)[:, None]
    P = getV(o)
    log(nm, "taille", np.ptp(P, axis=0).round(), "z", P[:, 2].min().round(), P[:, 2].max().round())
    s = "_essai" if ESSAI[0] else ""
    if not ESSAI[0]:
        export(o, nm, get_col(o, "col"), Nn)
    preview(nm + s, (0, 0, z), dist, az=-30, el=36, samples=28, res=(700, 700))
    preview(nm + s + "_jeu", (0, 0, z), dist, az=0, el=56, samples=28, res=(700, 700))
    bpy.data.objects.remove(o)


def nenuphar(v):
    """Nenuphars peints par sommet, au niveau de l'eau (z = 0) ; 1 : avec fleurs pales."""
    reset()
    g = rng(860 + v)
    V, F, C, A = [], [], [], []
    pris = []
    for i in range(300):
        R = (34, 27, 20, 14)[min(3, len(pris) // 3)] * g.uniform(.85, 1.15)
        a, d = g.uniform(0, TAU), 84 * math.sqrt(g.random())
        x, y = math.cos(a) * d * .8, math.sin(a) * d
        if any(math.hypot(x - p[0], y - p[1]) < (R + p[2]) * .86 for p in pris) or len(pris) >= (13, 11)[v]:
            continue
        pris.append((x, y, R))
        n, m, a0, b = 7, 34, g.uniform(0, TAU), len(V)
        c = np.array(((.034, .096, .056), (.050, .118, .050), (.030, .078, .062))[int(g.integers(3))]) * g.uniform(.85, 1.2)
        z0, tx, ty = g.uniform(.4, 2.4), g.normal() * .03, g.normal() * .03
        for j in range(n + 1):
            t = j / n
            for k in range(m + 1):
                q = a0 + .16 + (TAU - .32) * k / m
                r = R * t * (1 + .035 * math.sin(q * 5 + i) + .02 * math.sin(q * 11))
                dx, dy = math.cos(q) * r, math.sin(q) * r
                V.append((x + dx, y + dy, z0 + dx * tx + dy * ty + 3.4 * t ** 5 * (1 + .6 * math.sin(q * 3 + i)) - .9 * math.sin(t * 3) + .5 * math.cos(k * TAU / m * 11) * t))
                nerv = abs(math.sin((k / m) * math.pi * 11)) ** .4
                e = c * (.62 + .50 * t) * (.72 + .34 * nerv)
                e = e + (np.array((.200, .062, .046)) - e) * max(0, t - .80) * 3.2
                C.append(e * (1.25 if j == n else 1))
                A.append(.06)
        for j in range(n):
            for k in range(m):
                q = b + j * (m + 1) + k
                F.append((q, q + m + 1, q + m + 2, q + 1))
        b = len(V)                                           # tige sous l'eau
        for z in (-38, 0):
            for k in range(5):
                V.append((x + math.cos(k * TAU / 5) * 1.2 + (6 if z else 0), y + math.sin(k * TAU / 5) * 1.2, z))
                C.append(np.array((.05, .06, .03)))
                A.append(0)
        F += [(b + k, b + (k + 1) % 5, b + 5 + (k + 1) % 5, b + 5 + k) for k in range(5)]
    for i, (x, y, R) in enumerate(pris[:0] if v == 0 else (pris[1], pris[4], (pris[0][0] + 30, pris[0][1] + 10, 12), pris[7])):
        for rang, (nb, r, el, c0, c1) in enumerate(((9, 17, .30, (.40, .24, .32), (.74, .60, .62)), (8, 14, .78, (.52, .34, .40), (.84, .74, .72)), (6, 10, 1.15, (.60, .42, .42), (.90, .84, .78)))):
            for k in range(nb):
                q = k * TAU / nb + rang * .4 + i
                c, s, b = math.cos(q), math.sin(q), len(V)
                for t, w in ((0, .25), (.45, 1), (.8, .7), (1, .04)):
                    e = el * (.4 + .9 * t)
                    d, z = r * t * math.cos(e), 3.5 + r * t * math.sin(e) + 1.5
                    for u in (-1, 0, 1):
                        V.append((x + c * d - s * w * r * .24 * u, y + s * d + c * w * r * .24 * u, z + abs(u) * 1.6 * w))
                        C.append((np.array(c0) + (np.array(c1) - c0) * t) * (.82 if u == 0 else 1))
                        A.append(.08)
                for j in range(3):
                    for u in range(2):
                        F.append((b + j * 3 + u, b + j * 3 + u + 1, b + j * 3 + u + 4, b + j * 3 + u + 3))
        b = len(V)
        for k in range(8):
            V.append((x + math.cos(k * TAU / 8) * 3.4, y + math.sin(k * TAU / 8) * 3.4, 9))
            C.append(np.array((.52, .30, .05)))
            A.append(.08)
        V.append((x, y, 12))
        C.append(np.array((.82, .56, .14)))
        A.append(.08)
        F += [(b + k, b + (k + 1) % 8, b + 8) for k in range(8)]
    plante("Nenuphar%d" % v, [(np.array(V), F, np.array(C), np.array(A))], 2, 400, .75)


# ================================================================== Falaises et fosses
NIV = (-40, 26, 74, 128, 166, 226, 272, 312)                 # hauteur des bancs : la meme pour les trois pans, ils se raccordent


def banc(dx, dy, dz, seed, mat, n=15, cuts=10):
    """Bloc de roche litee : pans verticaux francs, dessus plat, lits creuses dans l'epaisseur."""
    g = rng(seed)
    o = grid_box(n)
    P = getV(o) * 2
    for _ in range(cuts):
        a = g.uniform(0, TAU)
        q = np.array((math.cos(a), math.sin(a), g.normal() * .16))
        P = cut(P, q, (abs(q[0]) + abs(q[1])) * g.uniform(.70, .98), .02)
    for _ in range(7):                                       # coins du dessus et du dessous
        q = np.sign(g.normal(size=3)) * g.uniform(.4, 1, 3)
        q /= np.linalg.norm(q)
        P = cut(P, q, float(np.abs(q).sum()) * g.uniform(.76, .93), .02)
    S = np.array((dx, dy, dz)) * .5
    P = P * S
    lit = np.abs(np.mod(P[:, 2] / g.uniform(11, 17) + .5 * fbm(P / 50 + seed, 2, seed), 1) - .5) * 2
    cr = np.clip(1 - lit / .20, 0, 1) * (np.abs(P[:, 2]) < dz * .42)
    r = np.hypot(P[:, 0], P[:, 1])[:, None] + 1e-6
    P[:, :2] -= P[:, :2] / r * (cr * 3.6)[:, None]
    e = P / (np.linalg.norm(P, axis=1)[:, None] + 1e-6)
    P = P + e * (fbm(P / 24 + seed, 4, seed) * 4.2 - np.clip(fbm(P / (30, 30, 80) + 9, 3, seed + 9, ridged=True) - .60, 0, 1) * 17)[:, None]
    setV(o, P)
    o.data.materials.append(M[mat])
    net(o, 40)
    return teinte(o, g.uniform(.1, .9))


def falaise(v):
    """Pan de falaise litee : 420 (Y) x 200 (X) x 340, face +X ; bancs durs en surplomb, mousse et racines en haut."""
    debut()
    U.M["roc"] = paint("pierre_falaise", (.046, .045, .058), (.134, .127, .138), (.292, .274, .262), .022, .86, tint=.8, edge=1.15, cavity=1.0, ao=34, bump=.5, moss=.18, bump_scale=.16)
    U.M["rocf"] = paint("pierre_falaise_fonce", (.030, .030, .042), (.084, .081, .096), (.190, .180, .182), .022, .86, tint=.8, edge=1.15, cavity=1.0, ao=34, bump=.5, moss=.24, bump_scale=.16)
    synchro()
    g = rng(900 + v)
    o = []
    AV = (88, 70, 86, 58, 74, 52, 66)                        # avancee de chaque banc
    for k, (z0, z1) in enumerate(zip(NIV, NIV[1:])):
        y = -210 - g.uniform(0, 30)
        i = 0
        while y < 208:
            w = g.uniform(92, 168) * (1.1 if z1 - z0 > 50 else .9)
            if y + w > 170:
                w = max(w, 214 + g.uniform(0, 12) - y)
            av = AV[k] + g.uniform(-17, 15) + (16 * math.sin((y + w / 2) / 95 + v * 2.1)) * (abs(y + w / 2) < 170)
            dep = 175 + g.uniform(-8, 10)
            m = "mou" if k == 6 else ("roc" if (k + i) % 3 else "rocf")
            o.append(place(banc(dep, w * 1.10, (z1 - z0) * 1.14, 910 + v * 70 + k * 9 + i, m, 17), (av - dep / 2, y + w / 2, (z0 + z1) / 2), (g.normal() * 1.6, g.normal() * 1.8, g.normal() * 6)))
            y += w * .97
            for q in o[-1:]:                                 # les bouts s'arretent franchement pour s'imbriquer sans depasser
                P = getV(q)
                P[:, 1] = np.clip(P[:, 1], -222, 222)
                setV(q, P)
            i += 1
    for i in range(3):                                       # bosses de terre moussue au sommet
        q = caillou(g.uniform(110, 150), g.uniform(120, 180), g.uniform(48, 66), 980 + i + v * 9, "mou", 12, 4)
        o.append(place(q, (-34 + g.normal() * 10, -140 + i * 140 + g.normal() * 14, 312), (g.normal() * 5, g.normal() * 5, g.uniform(0, 360))))
    for i in range(7):                                       # blocs tombes au pied
        s = g.uniform(26, 66)
        o.append(place(banc(s * 1.2, s, s * .8, 990 + i + v * 9, "roc" if i % 2 else "rocf", 9, 9), (g.uniform(74, 96), g.uniform(-185, 185), s * .14), (g.normal() * 14, g.normal() * 14, g.uniform(0, 360))))
    pe = Peau(o)
    for i in range(3 + v % 2):                               # racines qui retombent du bord
        y = g.uniform(-170, 170)
        K, p = [], np.array((-10.0, y, 338))
        for j in range(9):
            a, n = pe.pres(p)
            K.append(a + n * 3)
            p = a + n * 7 + np.array((20 if j < 3 else 3, g.normal() * 13, 0 if j < 3 else -30))
        o.append(tronc(echine(K, 60), np.linspace(g.uniform(7, 11), 1.6, 60), 1.2, 995 + i, M["root"]))
    for i in range(5):
        y = -170 + i * 85 + g.normal() * 16
        lierre(o, pe, (20, y, 336), (1, g.normal() * .3, -.2), g.uniform(120, 230), 1000 + i + v * 9, 17, .8, 2.0, .16, .30)
    fini(o, "Falaise%d" % v, 2048, cible=(0, 0, 150), dist=1180, el=34, touche=4.0)


def stele(L, ep, h, seed, signe, faces=9000):
    """Pierre levee en griffe : large au pied, sommet en biseau, gravee sur ses deux faces. Face vers +X. Renvoie pierre et filets de lumiere."""
    g = rng(seed)
    v = Vol((-ep * .8, -L * .72, -42), (ep * .8, L * .72, h + 6), 2.6 if h < 260 else 3.0)
    k = np.clip(v.Z / h, 0, 1)
    F = np.maximum(np.abs(v.X) - ep / 2 * (1.08 - .42 * k), np.abs(v.Y) - L / 2 * (1.10 - .30 * k))
    F = np.maximum(F, v.Z - h)
    s = 1 if seed % 2 else -1
    F = np.maximum(F, plan(v, (0, s * .62, .78), h * .78 - L * .02))       # biseau du sommet
    F = np.maximum(F, plan(v, (.12, -s * .93, .34), h * .34 + L * .28))
    for _ in range(9):
        q = np.array((g.choice((-1, 1)) * g.uniform(.3, 1), g.choice((-1, 1)) * g.uniform(.3, 1), g.uniform(-.25, .5)))
        q /= np.linalg.norm(q)
        c = np.array((0, 0, g.uniform(.1, .9) * h))
        z = c[2] / h
        F = np.maximum(F, plan(v, q, float(q @ c) + abs(q[0]) * ep / 2 * (1.08 - .42 * z) + abs(q[1]) * L / 2 * (1.10 - .30 * z) - ep * g.uniform(.08, .20)))
    # Gravure : roue ou spirale, vagues, encoches
    zc = h * .50
    R = L * .27
    T = []
    if signe == 0:
        q = np.linspace(0, TAU, 25)
        T.append([(math.cos(a) * R, math.sin(a) * R) for a in q])
        T += [[(math.cos(a) * R * .28, math.sin(a) * R * .28), (math.cos(a) * R, math.sin(a) * R)] for a in np.arange(8) * TAU / 8]
    elif signe == 1:
        q = np.linspace(.4, 4.3 * math.pi, 40)
        T.append([(math.cos(a) * R * a / 13.5, math.sin(a) * R * a / 13.5) for a in q])
    else:
        T += [[(R * 1.05 * u, R * .20 * math.sin(u * 6.28 + k) + dz) for u in np.linspace(-1, 1, 19)] for k, dz in enumerate((-R * .75, -R * .1, R * .55))]
    T += [[(-R * .9, -R * 1.45), (R * .9, -R * 1.45)], [(-R * .5, -R * 1.75), (R * .5, -R * 1.75)], [(0, R * 1.2), (0, R * 1.75)]]
    lu = []
    for s in (-1, 1):
        for t in T:
            pts = [(s * (ep / 2 * (1.08 - .42 * min(1, max(0, (zc + b) / h)))), a, zc + b) for a, b in t]
            F = smax(F, -trait(pts, [4.6] * len(pts), n=max(4, len(pts)))[0](v.X, v.Y, v.Z), .8)
            if s > 0 and (len(t) > 12 or signe == 0 and len(t) == 2 and t not in T[-3:]):      # lumiere au fond des traits, cote fosse
                lu.append(tube([(x - 3.6, a, b) for x, a, b in pts], [1.9] * len(pts), 5, M["rune"]))
    p = sculpte(v, F, ("st", "mid", "mou")[seed % 3], seed, faces, 2.2, 26)
    return [p] + lu


def courbure(L, h, k):
    """Penche le haut d'une pierre levee vers +X."""
    for q in L:
        P = getV(q)
        z = np.clip(P[:, 2] / h, 0, 1)
        P[:, 0] += k * z ** 2
        setV(q, P)
    return L


def fossen():
    """Couronne de pierres levees gravees : rayon interieur 560, ouverte de 120 degres vers -X."""
    debut()
    g = rng(1100)
    o = []
    A = np.linspace(-113, 113, 15)
    for i, a in enumerate(A):
        t = 1 - abs(a) / 113
        h = (168 + 130 * t) * (1.0 if i % 2 == 0 else .66) * g.uniform(.94, 1.06)
        L, ep = (112 if i % 2 == 0 else 84) * g.uniform(.94, 1.08), g.uniform(50, 60)
        if i == 7:
            h, L, ep = 332, 138, 68
        s = stele(L, ep, h, 1110 + i, 0 if i == 7 else i % 3, 15000 if i == 7 else 9500)
        if i in (4, 11):                                     # deux pierres cassees, le haut est a terre
            zc = h * .52
            f = brisure(zc, 34, 1130 + i, 60, 4)
            for q in s:
                rabot(q, f)
            s = [q for q in s if np.ptp(getV(q)[:, 2]) > 4 or q is s[0]]
            b = stele(L * .8, ep * .9, h * .55, 1140 + i, 1, 6000)
            r = 560 + 150
            q = math.radians(a + (9 if i == 4 else -9))
            o += pose(pose(b, (0, 0, 0), (6, 84, 0)), (math.cos(q) * r, math.sin(q) * r, 22), (0, 0, a + 120))
        courbure(s, h, 24 * h / 300)                         # face +X : vers le centre une fois tournee
        r = 560 + ep / 2 + 26 + (0 if i % 2 == 0 else 10)
        q = math.radians(a)
        o += pose(s, (math.cos(q) * r, math.sin(q) * r, 0), (g.normal() * 2.5, 0, a + 180 + g.normal() * 5))
        if i in (2, 6, 8, 12):                               # collier de fer et chaine rompue
            z = h * .24
            n = np.array((math.cos(q), math.sin(q), 0))
            tg = np.array((-n[1], n[0], 0))
            c = n * (r - 1) + np.array((0, 0, z))
            w, e = L / 2 * 1.04 + 4, ep / 2 * 1.02 + 5
            K = [c + tg * w * u + n * e * k_ for u, k_ in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
            o.append(latte(np.concatenate([np.linspace(p_, q_, 5)[:-1] for p_, q_ in zip(K, K[1:])] + [K[-1:]]), 13, 4, 1150 + i, "rust", (0, 0, 1), usure=.6))
            o += H.chaine(c - n * (e + 3), c - n * (e + 8) + tg * 14 * (1 if i < 7 else -1) - (0, 0, z - 6), 6.5, "rust")
    # Margelle basse entre les pierres : la fosse a un bord continu
    for q in assise(566, 636, -40, 26, 30, ("sd", "mid", "sd", "mou"), 1160, -118, 118, b=6, n=9, eclats=1.2):
        if q:
            o.append(vecu(q, len(o), 5, .03, .4, 2.5, (10, 26)))
    for q in assise(630, 690, -40, 8, 24, ("mou", "sd", "mid"), 1200, -119, 119, .5, b=6, n=8, eclats=1.4):
        if q:
            o.append(vecu(q, len(o), 5, .04, .5, 2.5, (10, 26)))
    for i in range(34):
        a, r, s = math.radians(g.uniform(-118, 118)), g.uniform(640, 716), g.uniform(12, 46)
        o.append(place(caillou(s * 1.2, s, s * .8, 1230 + i, ("mou", "mid", "sd")[i % 3]), (math.cos(a) * r, math.sin(a) * r, s * .12), tuple(g.uniform(-30, 30, 3))))
    pe = Peau([q for q in o if len(q.data.vertices) > 600])
    for i, a in enumerate((-100, -62, -20, 14, 48, 92)):
        q = math.radians(a)
        lierre(o, pe, (math.cos(q) * 590, math.sin(q) * 590, 190), (-math.cos(q) * .2, g.normal() * .4, -1), 190, 1270 + i, 18, .75, 2.4)
    fini(o, "FosseN", 4096, cible=(60, 0, 40), dist=2650, az=-60, el=42, az2=-90, touche=4.0)


def fosses():
    """Couronne de racines et d'os : rayon interieur 560, ouverte de 120 degres vers -X ; crane de bete au fond."""
    debut()
    g = rng(1300)
    o = []
    A = [a for a in np.linspace(-112, 112, 13) if abs(a) > 14]
    for i, a in enumerate(A):                                # racines en serres : montent dehors, se penchent dedans
        t = 1 - abs(a) / 112
        q = math.radians(a + g.normal() * 2)
        n, tg = np.array((math.cos(q), math.sin(q), 0)), np.array((-math.sin(q), math.cos(q), 0))
        h = (118 + 150 * t) * g.uniform(.86, 1.16)
        for j in range(3):
            s = (g.normal() * 40, 70 + g.uniform(0, 40), -80 - g.uniform(0, 40))[j]
            hj, R0 = h * (1, .60, .46)[j], (30, 17, 14)[j] * g.uniform(.88, 1.12)
            f = g.uniform(-26, 26)
            K = [n * 762 + tg * s * 1.5 - (0, 0, 44), n * 716 + tg * s + (0, 0, hj * .30), n * 676 + tg * (s * .55 + f * .3) + (0, 0, hj * .72), n * 636 + tg * (s * .25 + f) + (0, 0, hj), n * 596 + tg * (f * 1.3) + (0, 0, hj * .98), n * 566 + tg * (f * 1.1) + (0, 0, hj * .76)]
            u = np.linspace(0, 1, 80)
            o.append(racine(echine(K, 80), R0 * (1 - u ** 1.25) + 1.4 + 8 * np.exp(-u * 9), 1310 + i * 3 + j, maille=1.9))
    for i in range(9):                                       # longues racines couchees, tressees le long du bord
        for j in range(2):
            c = -100 + i * 25 + j * 11
            u = np.linspace(0, 1, 9)
            b = np.radians(np.clip(c - 20 + 40 * u, -119, 119))
            r = 612 + (26 if j else -12) + 24 * np.sin(u * 6 + i * 2 + j * 3)
            K = np.stack([np.cos(b) * r, np.sin(b) * r, 16 + 20 * np.sin(u * 8 + i + j * 3.1) - 52 * np.abs(u * 2 - 1) ** 5], 1)
            o.append(racine(echine(K, 90), np.interp(np.linspace(0, 1, 90), [0, .3, .75, 1], [15, 22, 17, 5]) * (1 if j else 1.15), 1360 + i * 2 + j, maille=1.9))
    for i, a in enumerate((-101, -83, -64, -46, -28, 28, 46, 64, 83, 101)):       # cotes geantes dressees
        q = math.radians(a + g.normal() * 2)
        n, tg = np.array((math.cos(q), math.sin(q), 0)), np.array((-math.sin(q), math.cos(q), 0))
        h = 178 + 90 * (1 - abs(a) / 101) + g.normal() * 12
        k = 1 if i not in (2, 8) else .60
        u = np.linspace(0, 1, 60) * k
        P = n * (668 + 22 * np.sin(u * 3) - 118 * u ** 2.2)[:, None] + tg * (8 * np.sin(u * 4 + i))[:, None] + np.stack([0 * u, 0 * u, -44 + (h + 44) * np.sin(u * 1.75) / math.sin(1.75)], 1)
        R = 15 * (1 - .80 * u ** 1.6) * (1 + .07 * np.sin(u * 13))
        c = tube(P, R, 14, M["bone"])
        V = getV(c)
        if k < 1:                                            # cote brisee : bout en dents
            e = P[-1]
            d = (V - e) @ (P[-1] - P[-4]) / np.linalg.norm(P[-1] - P[-4])
            V = V + np.where(d > -14, (g.uniform(-16, 12, len(V))), 0)[:, None] * (P[-1] - P[-4]) / np.linalg.norm(P[-1] - P[-4])
            setV(c, V)
            net(c, 30)
        setV(c, V + getN(c) * (fbm(V / 17, 4, i) * 2.6)[:, None])
        o.append(c)
    # Crane de la bete au fond, face a l'entree
    cr = [H.crane((0, 0, 0), 6.4, (0, 0, 0), True)]
    for s in (1, -1):
        L = [(s * 46, 40, 58), (s * 128, 56, 104), (s * 178, 4, 156), (s * 160, -70, 186), (s * 118, -120, 172)]
        L = L if s > 0 else L[:3] + [(s * 176, -26, 172)]
        cr += horn([(x * .84, y * .84, z * .84) for x, y, z in L], 20, 1.5 if s > 0 else 11, M["bone"], 54, 0, 16)
    o += pose(cr, (746, 0, 84), (14, 0, -90))         # le museau s'arrete au bord du rayon libre
    for i in range(9):                                       # vertebres derriere le crane
        o.append(place(teinte(rock(1400 + i, (52, 46, 40), 12, 3, .6, .95, .05, .05, M["bone"]), .5), (796 + 3 * i, -96 + i * 24, 12 + 16 * math.sin(i * .5)), tuple(g.uniform(-20, 20, 3))))
    for i, (a, r, s) in enumerate(((-108, 640, 2.4), (96, 612, 2.0), (-40, 622, 1.7), (56, 700, 2.6))):
        q = math.radians(a)
        o.append(H.crane((math.cos(q) * r, math.sin(q) * r, 22 * s / 2 + 26), s, (g.normal() * 16, g.normal() * 16, a + 90 + g.normal() * 30), i % 2 == 0))
    for i in range(30):                                      # longs os et eboulis
        a, r = math.radians(g.uniform(-117, 117)), g.uniform(578, 716)
        c = np.array((math.cos(a) * r, math.sin(a) * r, g.uniform(4, 16)))
        if i % 2:
            b, l = g.uniform(0, TAU), g.uniform(34, 88)
            e = np.array((math.cos(b), math.sin(b), g.uniform(-.2, .2))) * l / 2
            o.append(tube(echine([c - e, c + (0, 0, 3), c + e], 17), np.interp(np.linspace(0, 1, 17), [0, .10, .25, .75, .90, 1], [4.4, 7.4, 3.8, 3.6, 7.0, 4.0]) * l / 66, 9, M["bone"]))
        else:
            s = g.uniform(16, 52)
            o.append(place(caillou(s * 1.2, s, s * .8, 1420 + i, ("mou", "mid", "sd")[i % 3]), tuple(c * (1, 1, .4)), tuple(g.uniform(-30, 30, 3))))
    for q in assise(576, 640, -40, 6, 26, ("mou", "sd", "sd"), 1440, -118, 118, b=6, n=8, eclats=1.6):
        if q:
            o.append(vecu(q, len(o), 6, .05, .5, 3, (10, 26)))
    fini(o, "FosseS", 4096, cible=(60, 0, 40), dist=2650, az=-60, el=42, az2=-90, touche=4.0)


# ================================================================== Ouvrages de bois
def bardeaux(o, c, u, d, nu, nv, wu, wd, seed, sauf=None, mat="ardoise", ep=4.4):
    """Pan de toit : c coin haut, u le long du faite, d vers le bas de la pente (unitaires)."""
    g = rng(seed)
    c, u, d = (np.asarray(q, float) for q in (c, u, d))
    n = np.cross(u, d)
    n = n if n[2] > 0 else -n
    for j in range(nv):
        for i in range(-1, nu + 1):
            a = (i + .5 * (j % 2)) * wu + g.normal() * wu * .05
            if a < -wu * .55 or a > nu * wu - wu * .45 or (sauf and sauf(a + wu / 2, j * wd, g)):
                continue
            l = wd * g.uniform(1.42, 1.72)
            p = c + u * (a + wu / 2) + d * (j * wd) + n * (2.6 + g.uniform(-.5, .9))
            e = g.normal(0, .035)
            q = p + (d + u * e + n * .055) * l
            o.append(madrier(p, q, wu * g.uniform(.86, 1.02), ep * g.uniform(.8, 1.2), int(g.integers(1e6)), mat, u, (0, .10 if g.random() < .8 else .55), usure=1.5))


def moulin():
    """Moulin a eau en ruine : 500 (Y) x 420 (X) x 620. Roue brisee devant (+X), rez de pierre, etage de bois, toit a demi ecroule."""
    debut()
    g = rng(1500)
    o = []
    X0, X1, Y0, Y1, Z1 = -205, 78, -240, 118, 224            # murs du rez
    LY, LX = Y1 - Y0, X1 - X0
    cr = lambda y: 230 if y < 250 else 230 - (y - 250) * .55 + 14 * math.sin(y / 9)
    o += pose(mur(LY, Z1, 40, 1, [(44, 122, -50, 146), (158, 206, 92, 158)], None, hc=36, lc=70), (X1, Y0, 0))
    o += pose(mur(LX, Z1, 40, 2, [(110, 160, 96, 160)], lambda y: 224 - max(0, y - 90) * .20, hc=36, lc=70), (X1, Y1, 0), (0, 0, 90))
    o += pose(mur(LX, Z1, 40, 3, [(120, 170, 96, 160)], None, hc=36, lc=70), (X0, Y0, 0), (0, 0, -90))
    o += pose(mur(LY, Z1, 40, 4, (), None, hc=38, lc=84), (X0, Y1, 0), (0, 0, 180))
    # Porte : linteau, vantail entrouvert ; fenetre barree
    yp = Y0 + 83
    o += [madrier((X1 - 14, yp - 58, 152), (X1 - 14, yp + 58, 154), 30, 19, 10, x=(1, 0, 0)), place(taille(56, 98, 13, 11, M["st"], 11, 4, 1.4), (X1 + 14, yp, -6)), place(block(8, 78, 180, 12, M["void"], 4, .2), (X1 - 34, yp, -38))]
    for i in range(5):
        a = 34 + i * 0
        k = 7 + i * 15.4
        p = np.array((X1 - 8 + math.sin(math.radians(a)) * k, yp - 38 + math.cos(math.radians(a)) * k, 0))
        o.append(madrier(p + (0, 0, 2), p + (0, 0, 138 - (30 if i == 3 else 0)), 14.6, 4.4, 20 + i, x=(math.sin(math.radians(a)), math.cos(math.radians(a)), 0), casse=(0, .8 if i == 3 else 0)))
    for z in (28, 106):
        d = np.array((math.sin(math.radians(34)), math.cos(math.radians(34)), 0))
        b = np.array((X1 - 5 + 2.4, yp - 38 - 1.6, z))
        o.append(madrier(b, b + d * 72, 9, 2.4, 26, "rust", (0, 0, 1), usure=.5))
    yf = Y0 + 182
    o += [place(block(8, 48, 66, 30, M["void"], 4, .2), (X1 - 32, yf, 92)), madrier((X1 - 14, yf - 36, 162), (X1 - 14, yf + 36, 162), 26, 12, 31), madrier((X1 - 10, yf - 34, 88), (X1 - 8, yf + 34, 88), 30, 9, 32)]
    for y in (-13, 3, 16):
        o.append(tube([(X1 - 12, yf + y, 92), (X1 - 11, yf + y + 1, 124), (X1 - 12, yf + y, 158)], [2.0] * 3, 6, M["rust"]))
    # Etage en encorbellement : poteaux, sablieres, torchis tombe par plaques
    z0, z1, e = 224, 366, 16
    XA, XB, YA, YB = X0 - 4, X1 + e, Y0 - e, Y1 + e
    yr = 34.0                                                # au-dela, le toit s'est effondre
    for x in (XA + 9, XB - 9):
        o += [madrier((x, YA, z0 + 8), (x, YB, z0 + 8), 20, 20, 40 + int(x) % 7), madrier((x, YA, z1), (x, yr + 40, z1), 18, 18, 44 + int(x) % 7, casse=(0, .8))]
    for y in np.arange(YA + 30, YB, 47):                     # abouts de solives
        o.append(madrier((XB - 30, y, z0 - 6), (XB + 9 + g.uniform(-3, 3), y, z0 - 6), 13, 14, int(y) + 900, x=(0, 1, 0)))
    P_ = [YA + 9, YA + 84, YA + 160, YA + 236, YA + 306, YB - 9]
    for i, y in enumerate(P_):
        zt = z1 if y < yr + 30 else z1 - (30, 74)[i - 4] if i >= 4 else z1
        o.append(madrier((XB - 9, y, z0 + 16), (XB - 9 + (0 if i < 4 else 5), y + (0 if i < 4 else 6), zt), 17, 17, 60 + i, casse=(0, 0 if i < 4 else .8)))
        o.append(madrier((XA + 9, y, z0 + 16), (XA + 9, y, zt), 17, 17, 70 + i, casse=(0, 0 if i < 4 else .8)))
    for i, (a, b) in enumerate(zip(P_[:4], P_[1:5])):        # panneaux et echarpes
        q = place(block(11, b - a - 12, z1 - z0 - 26, 80 + i, M["torchis"], 13, 1.0), (XB - 11, (a + b) / 2, z0 + 17))
        if i in (1, 3):
            f = (lambda x, y, i=i: z0 + 62 + 20 * np.sin(y / 11 + i) + 12 * np.sin(y / 5.3) + (y - (a + b) / 2) * (.7 if i == 3 else -.5))
            rabot(q, f)
            for k in range(6):                               # clayonnage nu
                y = a + 14 + k * (b - a - 28) / 5
                o.append(tube([(XB - 12, y, z0 + 30), (XB - 9 + g.normal() * 2, y, z0 + 78), (XB - 12, y + g.normal() * 3, z1 - 10 - g.uniform(0, 26))], [2.4, 2.2, 1.7], 6, M["wood"]))
            for k in range(4):
                zz = z0 + 78 + k * 15
                o.append(tube(echine([(XB - 12 + 4 * (-1) ** j * (1 if k % 2 else -1), a + 9 + j * (b - a - 18) / 5, zz + g.normal() * 1.5) for j in range(6)], 16), [1.6] * 16, 5, M["wood"]))
        o.append(q)
        s = 1 if i % 2 else -1
        o.append(madrier((XB - 6, (a + b) / 2 - s * (b - a) * .40, z0 + 18), (XB - 6, (a + b) / 2 + s * (b - a) * .40, z1 - 12), 9, 13, 90 + i, x=(1, 0, 0)))
    o.append(place(block(XB - XA - 40, YB - YA - 60, 14, 100, M["void"], 6, .3), ((XA + XB) / 2, (YA + YB) / 2, z0 - 12)))
    for i in range(9):                                       # plancher visible par le trou du toit
        y = yr - 20 + i * 14
        o.append(madrier((XA + 22, y, z0 + 8), (XB - 24 - (g.uniform(20, 120) if i > 5 else 0), y + g.normal() * 2, z0 + 8), 5, 12.6, 110 + i, x=(0, 0, 1), casse=(0, .7)))
    # Toit : faite le long de Y, pan avant large ; bardeaux, chevrons nus du cote ecroule
    xf, zf = (XA + XB) / 2, 588
    da, db = np.array((XB + 26 - xf, 0, z1 - 26 - zf), float), np.array((XA - 26 - xf, 0, z1 - 26 - zf), float)
    La = np.linalg.norm(da)
    da, db = da / La, db / La
    na = np.array((-da[2], 0, da[0]))
    YT = YA - 20
    lt = yr - YT
    o.append(madrier((xf, YT - 6, zf - 4), (xf, yr + 74, zf - 18), 15, 18, 120, casse=(0, 1)))
    for i, y in enumerate(np.arange(YT + 12, YB, 44)):
        if y < yr + 90:
            k = 1 if y < yr + 20 else (.82 if y < yr + 60 else .46)
            zr = zf - 8 - max(0, y - yr) * .16
            for d in (da, db):
                p = np.array((xf, y, zr))
                o.append(madrier(p, p + d * La * k, 10, 13, 130 + i + (20 if d is da else 0), x=(0, 1, 0), casse=(0, 0 if k == 1 else 1)))
    for z_, d in ((.5, da), (.5, db)):
        p = np.array((xf, YT, zf - 2)) + d * La * z_
        o.append(madrier(p, p + (0, lt + 60, -4), 11, 11, 150, casse=(0, 1)))
    trou = lambda a, b, r: a > lt - 6 - 30 * math.sin(b / 31) or ((a - 128) / 40) ** 2 + ((b - 190) / 46) ** 2 < 1 or r.random() < .035
    nv = int(La / 25)
    bardeaux(o, (xf, YT, zf + 5), (0, 1, 0), da, int(lt / 27) + 1, nv, 27, 25, 160, trou)
    bardeaux(o, (xf, YT, zf + 5), (0, 1, 0), db, int(lt / 27) + 1, nv, 27, 25, 161, lambda a, b, r: a > lt - 6 - 24 * math.sin(b / 27 + 2) or r.random() < .04)
    for i in range(9):                                       # faitieres
        y = YT + 4 + i * 33
        if y < yr - 16:
            o.append(place(taille(30, 36, 9, 170 + i, M["ardoise"], 8, 3, .6), (xf, y + 14, zf + 5 + g.normal()), (g.normal() * 3, 0, g.normal() * 3)))
    # Pignon de planches cote -Y
    for i in range(12):
        x = XA + 14 + i * (XB - XA - 28) / 11
        zt = zf - 14 - abs(x - xf) * (zf - z1 + 26) / (XB + 26 - xf)
        if i != 7:
            o.append(madrier((x, YA + 6, z0 + 14), (x, YA + 5 + g.normal() * 1.4, zt), 21, 5, 180 + i, casse=(0, .3)))
    # Cheminee de pierre ebrechee
    c = []
    for k in range(9):
        z = 400 + k * 25
        rangee(c, 27, -29, 29, z, 25.4, 27, 30, 190 + k, ("sd", "mid", "mid"), 1.2, 4, .8)
        rangee(c, 0, -29, 29, z, 25.4, 27, 30, 200 + k, ("sd", "mid", "mid"), 1.2, 4, .8)
    c = [q for q in c if getV(q)[:, 2].min() < 575 or g.random() < .5]
    o += pose(c, (xf - 74, YA + 74, 0)) + [place(taille(66, 72, 9, 210, M["st"], 9, 3, 2.0), (xf - 74, YA + 74, 566), (3, 4, 2))]
    # Roue a aubes
    yw, zw, R, xw = 86, 138, 166, X1 + 46
    ax = [madrier((X1 - 30, yw, zw), (xw + 62, yw, zw), 25, 25, 220, usure=.7)]
    ph = .20
    vide = lambda a: 28 < math.degrees(a) % 360 < 96
    w = []
    for s in (-1, 1):
        xx = xw + s * 27
        for i in range(12):
            a0, a1 = ph + i * TAU / 12, ph + (i + 1) * TAU / 12
            am = (a0 + a1) / 2
            if vide(am):
                continue
            k = 1.0
            bout = vide(am + TAU / 12), vide(am - TAU / 12)
            q = np.linspace(a0 - .01, a1 + .01 - (.16 if bout[0] else 0), 7)
            w.append(latte(np.stack([0 * q + xx, yw + np.cos(q) * R, zw + np.sin(q) * R], 1), 9, 24, 230 + i + (20 if s > 0 else 0), "wood", (1, 0, 0), (0, .5 if bout[0] else 0)))
            w.append(place(taille(13, 9, 20, 260 + i, M["rust"], 6, 1.4, 0, 0), (0, 0, -10)))
            aligne(w[-1], (xx, yw + math.cos(a0) * (R - 10), zw + math.sin(a0) * (R - 10)), (xx, yw + math.cos(a0) * (R + 10), zw + math.sin(a0) * (R + 10)))
        for i in range(8):                                   # rayons
            a = ph + .26 + i * TAU / 8
            k = 1 if not vide(a) else (.42 + .12 * (i % 2))
            w.append(madrier((xx, yw + math.cos(a) * 10, zw + math.sin(a) * 10), (xx, yw + math.cos(a) * R * k * .97, zw + math.sin(a) * R * k * .97), 8, 13, 270 + i + (10 if s > 0 else 0), casse=(0, 0 if k == 1 else 1)))
    for i in range(16):                                      # aubes
        a = ph + .1 + i * TAU / 16
        if vide(a) or i in (9, 13):
            continue
        r = np.array((0, math.cos(a), math.sin(a)))
        c_ = np.array((xw, yw, zw)) + r * (R - 4)
        k = .55 if i == 6 else 1
        w.append(madrier(c_ - (32, 0, 0), c_ + (32 * (2 * k - 1), 0, 0), 46, 5.5, 290 + i, x=tuple(r), casse=(0, .5 if k < 1 else .12)))
    w.append(lathe([(24, -34), (28, -32), (28, 32), (24, 34)], 12, M["rust"], smooth=False, cap=False))
    aligne(w[-1], (xw, yw, zw), (xw + 1, yw, zw))
    for q in w:                                              # la roue a pris du gite
        P = getV(q) - (xw, yw, zw)
        setV(q, P @ rot(0, 0, 0).T @ rot(0, 5.0, 0).T + (xw, yw, zw))
    o += ax + w
    c = []                                                   # pile qui porte l'axe
    for k, (h, s) in enumerate(((52, 62), (40, 54), (38, 48))):
        c.append(place(block(s - 8, s, h, 310 + k, M[("sd", "mid", "st")[k]], 9, 1.3), (g.normal() * 2, g.normal() * 2, -40 + (0, 51, 90)[k]), (0, 0, g.normal() * 4)))
    o += pose(c, (xw + 62, yw, 0))
    for i in range(3):                                       # chutes : bardeaux et poutres a terre
        o.append(madrier((X1 + 20 + i * 30, Y1 + 26 + i * 16, 4), (X1 - 120 + i * 40, Y1 + 60 + i * 12, 30 - i * 8), 14, 16, 320 + i, casse=(1, .8)))
    for i in range(12):
        x, y = g.uniform(X0 + 40, X1 + 40), g.uniform(Y1 + 14, Y1 + 100)
        o.append(place(madrier((0, 0, 0), (38, 0, 0), 25, 4.4, 330 + i, "ardoise", (0, 1, 0), (0, .5)), (x, y, 4 + g.uniform(0, 6)), (g.normal() * 14, g.normal() * 14, g.uniform(0, 360))))
    eboulis(o, 22, (X0 + 30, X1 + 40, Y1 + 8, Y1 + 92), 340, (14, 46), ("mid", "sd", "mou"))
    eboulis(o, 8, (X1 + 6, X1 + 34, Y0, Y0 + 150), 341, (8, 24))
    # Sacs de farine oublies pres de la porte, lierre sur l'angle
    pe = Peau([q for q in o if len(q.data.vertices) > 200])
    for i, (y, z, l) in enumerate(((Y0 + 6, 214, 230), (Y0 + 26, 330, 260), (Y0 + 146, 214, 170), (Y0 + 2, 120, 130), (Y0 + 235, 216, 160))):
        lierre(o, pe, (X1 + 12, y, z), (.1, g.normal() * .3, -1), l, 350 + i, 17, .8, 2.4)
    lierre(o, pe, (X0 + 80, Y0 - 16, 300), (.3, -.1, -1), 230, 356, 17, .8, 2.4)
    fini(o, "Moulin", 4096, cible=(0, 0, 250), dist=1750, az=-38, el=30, touche=3.2)


def corde(o, P, r, seed, mat="toile"):
    P = np.asarray(P, float)
    n = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    X = np.cross(T, (0, 0, 1.0)) + 1e-6
    X /= np.linalg.norm(X, axis=1)[:, None]
    Y = np.cross(T, X)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for k in range(2):
        a = L / (r * 2.6) + k * math.pi
        o.append(tube(P + (X * np.cos(a)[:, None] + Y * np.sin(a)[:, None]) * r * .48, [r * .62] * n, 5, M[mat]))


def pontet():
    """Petit pont de bois casse : 380 (Y) x 160 (X) x 90, tablier cintre, planches manquantes, garde-corps d'un cote arrache."""
    debut()
    g = rng(1600)
    o = []
    zt = lambda y: 48 * (1 - (y / 215) ** 2) + 4
    ys = np.linspace(-190, 190, 26)
    for i, x in enumerate((-56, 0, 56)):                     # longerons
        for a, b, c in (((-190, 190, (0, 0)),) if i != 2 else ((-190, 28, (0, 1.0)), (74, 190, (1.0, 0)))):
            y = np.linspace(a, b, 14)
            z = zt(y) - 11 - (np.clip(y + 10, 0, 40) * .18 if (i, b) == (2, 28) else 0)
            o.append(latte(np.stack([0 * y + x, y, z], 1), 17, 17, 1610 + i, "wood", (1, 0, 0), c))
    n = 21
    for i in range(n):                                       # platelage
        y = -183 + i * 366 / (n - 1)
        if i in (8, 13, 14):
            continue
        w = 17.4 * g.uniform(.88, 1.02)
        z = zt(y) + g.uniform(-.8, 1.2)
        t = math.degrees(math.atan2(zt(y + 1) - zt(y - 1), 2))
        a, b, c = -77 + g.normal() * 4, 77 + g.normal() * 4, (0, 0)
        if i in (11, 12):
            b, c = (22, -6)[i - 11] + g.normal() * 3, (0, .8)
        if i == 15:
            a, c = 6, (.8, 0)
        q = madrier((a, 0, 0), (b, 0, 0), w, 6.4, 1620 + i, x=(0, 1, 0), casse=c, usure=1.3)
        o.append(place(q, (0, y, z), (t, (g.normal() * 1.2 if i not in (12, 15) else (7, -9)[i == 15]), g.normal() * 1.6)))
        for x in (-56, 0, 56):                               # clous
            if a + 6 < x < b - 6 and i % 2 == 0:
                o.append(place(lathe([(.01, 0), (2.4, 0), (1.8, 1.6), (.01, 2.0)], 7, M["rust"]), (x + g.normal(), y + g.normal() * 2, z + 2.6)))
    PT = {}
    for s in (-1, 1):                                        # potelets et main courante
        for i, y in enumerate((-176, -90, 0, 90, 176)):
            if s > 0 and i == 2:
                continue
            x, z = s * 66, zt(y)
            d = np.array((s * g.uniform(0, 5), g.normal() * 3, 0))
            h = (44 if s < 0 or i != 3 else 20)
            p = np.array((x, y, z - 34 if abs(y) < 170 else -40))
            q = np.array((x, y, z + h)) + d
            o.append(madrier(p, q, 12, 12, 1650 + i + 10 * (s > 0), casse=(0, 0 if h > 30 else 1)))
            if h > 30:
                o.append(place(taille(17, 17, 6, 1670 + i, M["wood"], 7, 2.4, .6), tuple(q + (0, 0, -1))))
            PT[s, i] = q - (0, 0, 9)
    for i in range(4):
        o.append(madrier(PT[-1, i], PT[-1, i + 1], 7, 9.5, 1680 + i, arc=2))
    P = PT[1, 0] + (PT[1, 1] - PT[1, 0]) * np.linspace(0, 1, 30)[:, None]
    P[:, 2] -= 13 * np.sin(np.linspace(0, math.pi, 30))
    corde(o, P, 2.6, 1)
    q = np.linspace(0, 1, 26)
    P = PT[1, 1] + np.stack([6 * q, 40 * q ** 1.4, -62 * q], 1)
    corde(o, P, 2.6, 2)
    # Culees de pierre
    for s in (-1, 1):
        for i, x in enumerate((-54, 0, 54)):
            o.append(place(block(54, 34, 48, 1690 + i + 4 * (s > 0), M[("sd", "mid", "mou")[i]], 9, 1.4), (x, s * 178, -40), (0, 0, g.normal() * 3)))
    for i in range(3):                                       # planches tombees dessous
        o.append(madrier((46 + i * 14, 20 + i * 24, -6), (86 - i * 6, 66 + i * 22, 5), 17, 6, 1700 + i, x=(0, 1, .2), casse=(.8, .4)))
    # Lanterne au bout du garde-corps
    a = PT[-1, 4] + (0, 0, 12)
    o.append(tube(echine([a, a + (4, 2, 14), a + (16, 2, 17), a + (24, 2, 11)], 14), [2.0] * 14, 7, M["rust"]))
    l = a + (24, 2, 4)
    o += [place(lathe([(.01, 7), (3, 6), (8, 1), (8.4, -1), (.01, -1)], 6, M["rust"], smooth=False), tuple(l)), place(lathe([(.01, -20), (7.4, -20), (7.8, -17), (.01, -17)], 6, M["rust"], smooth=False), tuple(l)), place(lathe([(.01, -17), (4.4, -15), (5.2, -9), (3.4, -3), (.01, -1)], 12, M["fire"]), tuple(l))]
    o += [tube([l + (math.cos(k) * 7, math.sin(k) * 7, -18), l + (math.cos(k) * 7.2, math.sin(k) * 7.2, 0)], [.9, .9], 5, M["rust"]) for k in np.arange(6) * TAU / 6]
    pe = Peau(o)
    lierre(o, pe, (-66, -176, 40), (.2, .8, -.2), 150, 1710, 12, .75)
    lierre(o, pe, (70, 176, 20), (.3, -.7, -.2), 110, 1711, 12, .75)
    eboulis(o, 8, (-70, 78, 170, 196), 1712, (10, 26), ("mou", "mid"))
    eboulis(o, 6, (-70, 78, -196, -170), 1713, (10, 26), ("mou", "mid"))
    fini(o, "Pontet", 2048, cible=(0, 0, 28), dist=880, az=-36, el=36)


def barque():
    """Vieille barque a clins, 280 (Y) x 100 (X) : bordage creve, filet, rame, lanterne eteinte. Quille a z = -10."""
    debut()
    g = rng(1800)
    b_, k_, g_ = (lambda t: 47 * np.clip(1 - np.abs(t) ** 2.5, 0, 1) ** .72 + 1.2), (lambda t: 34 * np.abs(t) ** 3.2), (lambda t: 44 + 26 * np.abs(t) ** 2.6)

    def pt(t, q, d=0.0):
        """Section a la fraction q (0 quille, 1 lisse), decalee de d vers l'exterieur."""
        x = b_(t) * np.sin(q * math.pi / 2) ** .82
        z = k_(t) + (g_(t) - k_(t)) * (1 - np.cos(q * math.pi / 2)) ** .92
        return x + d * np.cos(1.2 - q), 140 * t, z - d * (1 - q) * .8
    o = []
    n, m = 44, 6
    for s in (-1, 1):
        for j in range(m):                                   # clins : chaque virure recouvre la precedente
            T = np.linspace(-.985, .985, n)
            q0, q1 = j / m, (j + 1.18) / m
            A, B_ = pt(T, np.full(n, q0), 3.0), pt(T, np.full(n, min(1, q1)), .6)
            V = [(s * x, y, z) for x, y, z in zip(*A)] + [(s * x, y, z) for x, y, z in zip(*B_)]
            F = []
            for i in range(n - 1):
                tm = (T[i] + T[i + 1]) / 2
                if s > 0 and j in (2, 3) and -.52 < tm < (-.22 if j == 2 else -.30):      # brèche
                    continue
                F.append((i, i + 1, n + i + 1, n + i) if s < 0 else (i, n + i, n + i + 1, i + 1))
            q = mesh("clin", V, F, M["wood"], False)
            apply_mod(q, "SOLIDIFY", thickness=2.6, offset=-1)
            if s < 0:
                pass
            P = getV(q)
            setV(q, P + (fbm(P / 26 + j, 3, j + 5) * 1.3)[:, None] * (1, 0, .6))
            o.append(teinte(net(q, 30), g.uniform(.15, .9)))
        T = np.linspace(-.99, .99, 34)                       # lisse
        x, y, z = pt(T, np.ones(34), 1.5)
        o.append(latte(np.stack([s * x, y, z + 1], 1), 8, 6, 1810 + (s > 0), "clair" if False else "wood", (1, 0, 0)))
    y = np.linspace(-138, 138, 30)                           # quille et etraves
    o.append(latte(np.stack([0 * y, y, k_(y / 140) - 4], 1), 8, 9, 1815, "wood", (1, 0, 0)))
    for s in (-1, 1):
        o.append(latte(echine([(0, s * 124, 24), (0, s * 137, 42), (0, s * 145, 66), (0, s * 148, 86)], 10), 9, 12, 1816 + (s > 0), "wood", (1, 0, 0)))
    for i, t in enumerate(np.linspace(-.74, .74, 7)):        # membrures
        q = np.linspace(-1, 1, 21)
        x, y, z = pt(np.full(21, t), np.abs(q) * .97, -3.0)
        o.append(latte(np.stack([np.sign(q) * x, y, z + 1.6], 1), 7, 5, 1820 + i, "wood", (0, 1, 0)))
    for i, t in enumerate((-.50, .06, .56)):                 # bancs
        w = float(b_(np.array(t))) * .97
        o.append(madrier((-w, 140 * t, 33), (w if i != 1 else w * .2, 140 * t + (0 if i != 1 else 3), 33 if i != 1 else 30), 21, 4.4, 1830 + i, x=(0, 1, 0), casse=(0, 0 if i != 1 else .7)))
    o.append(madrier((-30, 60, 8), (28, 62, 8), 30, 3, 1835, x=(0, 1, 0)))
    # Rame posee en travers, filet et flotteurs, corde lovee
    r = [tube([(0, -92, 0), (0, 30, 0), (0, 66, 0)], [2.7, 2.6, 2.2], 8, M["clair"]), latte(np.stack([0 * np.linspace(0, 1, 7), np.linspace(58, 104, 7), 0 * np.linspace(0, 1, 7)], 1), 15, 3.0, 1836, "clair", (1, 0, 0))]
    o += pose(r, (18, 6, 48), (8, 5, 21))
    F_ = []
    nu, nv = 15, 22                                          # filet : mailles en losange
    G = lambda u, v: np.array((-8 + 52 * (v - .2) * (1 - .25 * u), -108 + 78 * u + 9 * math.sin(v * 7), 0))
    for a in range(nu + nv):
        for s in (0, 1):
            K = []
            for k in np.linspace(0, 1, 26):
                v = k
                u = (a / (nu + nv) * 2 - .5) + (k - .5) * (.9 if s else -.9)
                if 0 <= u <= 1:
                    p = G(u, v)
                    x = float(np.clip(abs(p[0]) / max(4, float(b_(np.array(p[1] / 140)))), 0, 1.25))
                    z = float(k_(np.array(p[1] / 140))) + (float(g_(np.array(p[1] / 140))) + 4) * min(1, x) ** 2.2 - max(0, x - 1) * 160
                    K.append((p[0] * (1 if x < 1 else 1.02), p[1], max(z + 7 + 5 * math.sin(u * 9) * math.sin(v * 8), 6)))
            if len(K) > 5:
                o.append(tube(np.array(K), [1.15] * len(K), 4, M["toile"]))
    for i in range(6):
        o.append(place(lathe([(.01, -5), (5.4, -4), (6.4, 0), (5.4, 4), (.01, 5)], 12, M["clair"]), (-10 + i * 7.5, -106 + 6 * math.sin(i * 2), 56 - abs(i - 2) * 5 + g.normal() * 2), (g.uniform(0, 80), g.uniform(0, 80), 0)))
    q = np.linspace(0, 7 * TAU, 150)
    corde(o, np.stack([np.cos(q) * (18 - q * .12), 96 + np.sin(q) * (15 - q * .1), 17 + q * .26], 1), 1.9, 3)
    pose(o, (0, 0, 0), (2.0, 11, 0))
    pe = Peau(o)
    lierre(o, pe, (-40, 70, 60), (.4, .8, -.1), 100, 1840, 11, .7)
    fini(o, "Barque", 2048, -30, cible=(0, 0, 26), dist=700, az=-38, el=42)


def sac(c, s, seed, mat="toile", couche=False):
    g = rng(seed)
    q = U.blob((0, 0, 0), (1, 1, 1), mat, sub=4)
    P = getV(q)
    z = P[:, 2]
    a = np.arctan2(P[:, 1], P[:, 0])
    k = np.interp(z, [-1, -.85, -.3, .25, .55, .76, .86, 1], [.96, 1.12, 1.10, .98, .80, .38, .30, .74])
    P[:, :2] *= (k * (1 + .16 * np.cos(a * 7 + seed + z * 2) * sstep(.30, .80, z)))[:, None] * (1, .74)
    P[:, 2] = np.maximum(z, -.80) + .10 * np.cos(a - seed) * (1 - np.abs(z))
    P = P * np.array((21, 21, 32)) * s
    P += (fbm(P / (15, 15, 9) + seed, 3, seed) * 4.2)[:, None] * (P / (np.linalg.norm(P, axis=1)[:, None] + 1e-6))
    setV(q, P)
    teinte(q, g.uniform(.15, .85))
    t = np.linspace(0, TAU, 21)
    L = [q, tube(np.stack([np.cos(t) * 7.6 * s, np.sin(t) * 6.0 * s, 0 * t + 27 * s], 1), [1.5 * s] * 21, 5, M["root"])]
    return pose(L, c, (0, 82 if couche else g.normal() * 7, g.uniform(0, 360)) if not couche else (0, 80, g.uniform(-30, 30)))


def charrette():
    """Charrette de meunier versee sur un moyeu : 240 (Y) x 150 (X) x 120, sacs de farine, roue detachee."""
    debut()
    g = rng(1900)
    c = []
    for i in range(6):                                       # plancher
        x = -45 + i * 18
        c.append(madrier((x, -84 + g.normal() * 3, 0), (x, 84 + g.normal() * 4, 0), 16.6, 5.4, 1910 + i, x=(1, 0, 0), casse=(0, .5 if i == 4 else 0)))
    for y in (-66, 0, 66):
        c.append(madrier((-58, y, -8), (58, y, -8), 12, 10, 1920 + y, x=(0, 1, 0)))
    for s in (-1, 1):                                        # ridelles
        for y in (-78, -28, 26, 78):
            c.append(madrier((s * 55, y, -10), (s * 63, y, 46 + g.uniform(-4, 3)), 8, 9, 1930 + y + s, x=(0, 1, 0)))
        for k, z in enumerate((14, 34)):
            if (s, k) != (1, 1):
                c.append(madrier((s * (57 + z * .12), -88, z), (s * (57 + z * .12), 88, z + g.normal()), 4.4, 14, 1940 + k + s, x=(1, 0, 0)))
            else:
                c.append(madrier((s * (57 + z * .12), -88, z), (s * (57 + z * .12), 14, z), 4.4, 14, 1945, x=(1, 0, 0), casse=(0, .9)))
    c.append(madrier((0, 0, 0), (0, 0, 0.1), 1, 1, 1)) if False else None
    for z in (12, 30):
        c.append(madrier((-54, -86, z), (54, -86, z), 4.4, 14, 1950 + z, x=(0, 1, 0)))
    for x in (-34, 34):                                      # brancards
        c.append(latte(echine([(x, 60, -12), (x, 104, -12), (x * .8, 150, -6), (x * .72, 188, -10)], 16), 9, 9, 1955 + x, "wood", (1, 0, 0)))
    c.append(madrier((-27, 150, -5), (27, 150, -5), 7, 7, 1957, x=(0, 1, 0)))
    c.append(madrier((-84, -14, -20), (84, -14, -20), 13, 13, 1958, x=(0, 1, 0)))
    c = [q for q in c if q]
    for i, (x, y, z, s, k) in enumerate(((-28, -52, 24, 1.0, 0), (22, -56, 22, .95, 0), (-26, -4, 22, .92, 0), (18, -10, 14, 1.0, 1), (-6, -34, 50, .9, 1))):
        c += sac((x, y, z), s, 1960 + i, couche=bool(k))
    o = pose(c, (0, 0, 58), (-7, 14, 0))
    r1 = H.roue(48, (), 1)
    o += pose(r1, (-72, -16, 48), (0, 0, 90)) + pose(H.roue(48, (3, 4), 2), (84, 62, 14), (74, 0, 24))
    pe0 = place(caillou(52, 58, 44, 1970, "mou", 18, 4), (62, -20, 8))
    o += [pe0, place(block(40, 44, 34, 1971, M["mid"], 8, 1.6), (54, -6, -10), (4, 6, 20))]
    o += sac((92, -52, 16), 1.0, 1980, couche=True) + sac((70, -88, 20), .92, 1981)
    U.M["farine"] = paint("farine", (.24, .215, .185), (.42, .385, .335), (.56, .525, .47), .04, .96, edge=.4, cavity=.9, ao=12, bump=.4, bump_scale=.5, genre=None)
    synchro()
    r_ = np.linspace(0, 1, 16)
    q = lathe([(.01 + 30 * t, 9 * (1 - t) ** 1.7 - .5) for t in r_] + [(31, -3), (.01, -3)], 60, M["farine"])       # farine repandue
    P = getV(q)
    a = np.arctan2(P[:, 1], P[:, 0])
    P[:, :2] *= (1 + .55 * fbm(np.stack([np.cos(a) * .9, np.sin(a) * .9, 0 * a], 1), 4, 4))[:, None] * (1, 1.25)
    P[:, 2] += fbm(P / 7, 3, 5) * 1.2 * (P[:, 2] > 0)
    setV(q, P)
    o.append(place(q, (106, -42, 0)))
    eboulis(o, 6, (-60, 100, -100, 90), 1985, (8, 20), ("mou", "mid"))
    pe = Peau(o)
    lierre(o, pe, (-86, -20, 90), (.3, .7, .2), 120, 1990, 12, .75)
    lierre(o, pe, (60, 60, 70), (.2, -.8, 0), 90, 1991, 12, .7)
    fini(o, "Charrette", 2048, -12, cible=(6, 18, 40), dist=780, az=-34, el=36)


def autelmousse():
    """Autel de la riviere : 160 (Y) x 120 (X) x 150, table sur deux montants, stele a la roue, vasque d'eau claire."""
    debut()
    U.M["eau"] = paint("eau_vive", (.010, .085, .100), (.030, .230, .240), (.240, .600, .560), .05, .22, emis=.30, edge=.3, cavity=.2, ao=4, cool=0, genre=None)
    synchro()
    g = rng(2000)
    o = []
    for i, (y, w) in enumerate(((-52, 56), (2, 52), (54, 52))):       # emmarchement
        o.append(place(block(118, w, 50, 2010 + i, M[("mou", "sd", "mid")[i]], 10, 1.4), (0, y, -40), (0, 0, g.normal() * 1.4)))
    o += [place(block(88, 66, 13, 2015, M["mid"], 11, 1.5), (-8, -32, 9)), place(block(88, 64, 12, 2016, M["mou"], 11, 1.5), (-8, 33, 9), (1, 0, 1))]
    # Stele : roue en relief dans une niche
    v = Vol((-26, -54, 14), (24, 54, 152), 1.1)
    F = np.maximum(np.maximum(np.abs(v.X) - 13, np.abs(v.Y) - 46 + np.clip(v.Z - 90, 0, 80) * .10), v.Z - 149)
    F = np.maximum(F, plan(v, (0, .55, .83), 137))
    F = np.maximum(F, plan(v, (0, -.62, .78), 131))
    F = taille_v(v, F, (0, 0, 80), (13, 46, 68), 7, 9, .16)
    r = np.sqrt(v.Y ** 2 + (v.Z - 98) ** 2)
    F = np.maximum(F, -np.maximum(r - 35, 7 - v.X))
    F = np.minimum(F, roue_v(v, (5, 0, 98), 31, 14, 8, .095, .25, .30))
    for k in range(3):
        F = smax(F, -trait([(13, 33 * u, 48 - k * 11 + 4.6 * math.sin(u * 6.2 + k)) for u in np.linspace(-1, 1, 15)], [2.3] * 15)[0](v.X, v.Y, v.Z), .6)
    F = np.maximum(F, plan(v, (.35, .80, .50), 104))
    o.append(place(sculpte(v, F, "st", 2020, 20000, .8, 11), (-32, 0, 4), (0, -4, 0)))
    # Table et montants
    for s in (-1, 1):
        o.append(place(block(38, 22, 34, 2025 + s, M["sd"], 9, 1.2), (22, s * 42, 20)))
        o.append(place(taille(44, 28, 7, 2027 + s, M["mid"], 9, 2.6, .8), (22, s * 42, 52)))
    o.append(place(block(58, 130, 15, 2030, M["st"], 15, 1.5), (20, 0, 58), (1.2, 1.5, -1)))
    o.append(lathe([(.01, 0), (15, 0), (24, 7), (29, 15), (30, 19), (27, 20), (23, 15), (.01, 14)], 36, M["mid"]))
    place(o[-1], (22, 0, 71))
    o.append(place(lathe([(.01, 0), (24.5, 0), (24.5, .6), (.01, .9)], 30, M["eau"]), (22, 0, 87)))
    for i, (x, y, h) in enumerate(((36, -48, 15), (26, -56, 24), (12, -46, 11), (38, 46, 21), (24, 56, 13), (40, 58, 9), (62, -38, 12), (58, 30, 17), (66, 22, 9))):
        o += H.bougie((x, y, 73 if x < 45 else 9), g.uniform(3.0, 4.4), h, 2035 + i, i % 4 != 2)
    # Gerbe de ble sur la marche
    for i in range(26):
        a = g.normal() * .10
        p = np.array((50 + g.normal() * 3, -8 + g.normal() * 4, 17 + g.uniform(0, 4)))
        d = np.array((g.normal() * .10, 1, g.uniform(-.02, .16) + abs(a)))
        o.append(tube([p - d * 18, p + d * 6 + (0, 0, 1), p + d * 24 + (g.normal() * 4, 0, 1)], [.8, .8, .7], 4, M["clair"]))
        e = p + d * 24 + (g.normal() * 4, 0, 1)
        o.append(tube([e, e + d * 5, e + d * 12], [1.2, 2.4, .3], 5, M["clair"]))
    t = np.linspace(0, TAU, 17)
    o.append(tube(np.stack([50 + np.cos(t) * 7, 0 * t - 6, 19 + np.sin(t) * 5], 1), [1.6] * 17, 5, M["cloth"]))
    pe = Peau([q for q in o if len(q.data.vertices) > 200])
    lierre(o, pe, (-20, 44, 140), (.5, .1, -.9), 170, 2040, 12, .85)
    lierre(o, pe, (-24, -40, 128), (.5, -.2, -.9), 130, 2041, 12, .8)
    lierre(o, pe, (46, 62, 72), (.4, .2, -.8), 90, 2042, 11, .8)
    lierre(o, pe, (-40, 10, 150), (-.6, .4, -.6), 120, 2043, 12, .8)
    eboulis(o, 8, (-50, 66, -84, 84), 2044, (7, 20), ("mou", "mid"))
    fini(o, "AutelMousse", 2048, cible=(0, 0, 56), dist=580, az=-30, el=32)


def lance(espace):
    """Noms en ligne de commande : 'essai' passe en apercu rapide ; un chiffre final choisit la variante."""
    A = sys.argv[sys.argv.index("--") + 1:]
    ESSAI[0] = "essai" in A
    for w in A:
        if w == "essai":
            continue
        if w in espace:
            espace[w]()
        else:
            espace[w[:-1]](int(w[-1]))
    log("FINI")


if __name__ == "__main__":
    lance(globals())
