"""Aire d'apparition et murs des bases : pierre taillee nette, larges moulures, filets de bronze, tres peu de pieces mais grandes.

Lancer : blender -b --factory-startup -P Art/apparition.py -- fontaine gradins enceinte portail statue murb
Repere Blender : avant = +X (vers le centre de la carte), Y vers le haut de l'ecran ; z = 0 au niveau du disque.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Scripts")]
import numpy as np
import decor as D
import layout as L
from blib import *
from buildings import M, banner, disc, finish, gem, gold_ring, horn, rune

TAU = 2 * math.pi
BAS = L.BASE_Z - L.SPAWN_Z                                   # niveau de la base vu du disque
H = -BAS / L.SPAWN_STEPS


def taille(w, d, h, seed, mat, n=10, b=4.0, eclats=1.0, jeu=.7):
    """Pierre taillee nette : faces planes, chanfreins francs et reguliers, quelques angles sautes. Posee sur z=0."""
    r = np.random.default_rng(seed)
    o = grid_box(n)
    S = np.array([w, d, h], np.float32)
    b = min(b * .72, float(S.min()) * .24)
    m = n + 1
    i = np.round((getV(o) + .5) * m).astype(int)
    P = np.zeros((len(i), 3), np.float32)
    for ax in range(3):                                      # rangees serrees pres des aretes : le chanfrein reste net
        s = float(S[ax])
        q = np.concatenate([[0, b, b * 1.7], np.linspace(b * 1.7, s - b * 1.7, m - 3)[1:-1], [s - b * 1.7, s - b, s]])
        P[:, ax] = q[i[:, ax]] - s / 2
    for ax in range(3):
        for bx in range(ax + 1, 3):
            for sa in (-1, 1):
                for sb in (-1, 1):
                    q = np.zeros(3)
                    q[ax], q[bx] = sa, sb
                    P = cut(P, q, ((S[ax] + S[bx]) / 2 - b * r.uniform(.8, 1.15)) / math.sqrt(2), b * .10)
    for _ in range(r.poisson(eclats)):                       # angle saute : un seul plan franc
        q = np.sign(r.normal(size=3)) * r.uniform(.55, 1.0, 3)
        q /= np.linalg.norm(q)
        P = cut(P, q, float(np.abs(q) @ S) / 2 - float(S.min()) * r.uniform(.16, .34), .4)
    if jeu:
        P = P + (fbm(P / 70 + seed * 1.7, 2, seed) * jeu)[:, None] * np.sign(P) * (np.abs(P) > S * .49)
    P[:, 2] += h / 2
    setV(o, P)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    o.data.set_sharp_from_angle(angle=math.radians(27))      # chanfreins francs, pas de coussin
    if mat:
        o.data.materials.append(mat)
    set_col(o, "tint", np.full(len(P), r.uniform(.2, .8), np.float32))
    return o


def courbe(ra, rb, a0, a1, z0, z1, mat, seed, n=12, b=4.0, joint=2.2, eclats=.5):
    """Pierre courbe entre deux rayons (nombres ou fonctions de l'angle en degres) et deux angles, de z0 a z1."""
    fa, fb = (q if callable(q) else (lambda a, q=q: np.full(np.shape(a), float(q))) for q in (ra, rb))
    am = (a0 + a1) / 2
    ep, rm = float(fb(am) - fa(am)), float(fb(am) + fa(am)) / 2
    w = math.radians(a1 - a0) * rm - joint
    if w < 14 or ep < 4:
        return None
    o = taille(ep, w, z1 - z0, seed, M[mat], n, b, eclats)
    P = getV(o)
    a = am + np.degrees(P[:, 1] / rm)
    A, B = fa(a), fb(a)
    r = A + (P[:, 0] / ep + .5) * (B - A)
    q = np.radians(a)
    setV(o, np.stack([np.cos(q) * r, np.sin(q) * r, z0 + P[:, 2]], 1))
    return o


def assise(ra, rb, z0, z1, nb, mat, seed, a0=-60.0, a1=60.0, dec=0.0, **k):
    """Rangee de pierres courbes."""
    pas = (a1 - a0) / nb
    A = [a0] + [a0 + (i + dec) * pas for i in range(1 if dec == 0 else 0, nb) if (i + dec) * pas > 1] + [a1]
    return [courbe(ra, rb, p, q, z0, z1, mat if isinstance(mat, str) else mat[i % len(mat)], seed + i, **k) for i, (p, q) in enumerate(zip(A, A[1:]))]


def filet(R, z, w, mat, a0=-60.0, a1=60.0, n=160, garde=None, manque=0.0, seed=0):
    """Jonc de metal le long d'un rayon ; garde(x, y) coupe ce qui sort de la carte."""
    a = np.linspace(a0, a1, n)
    r = R(a) if callable(R) else np.full(n, float(R))
    P = np.stack([np.cos(np.radians(a)) * r, np.sin(np.radians(a)) * r, np.full(n, float(z))], 1)
    ok = np.array([garde(p[0], p[1]) for p in P]) if garde else np.ones(n, bool)
    if manque:                                               # morceaux arraches, jonc un peu gondole
        ok &= fbm(np.stack([a / 9 + seed, a * 0 + 3, a * 0], 1), 3, 50 + seed) > np.quantile(fbm(np.stack([a / 9 + seed, a * 0 + 3, a * 0], 1), 3, 50 + seed), manque)
        P[:, 2] += 1.3 * fbm(np.stack([a / 5, a * 0 + seed, a * 0], 1), 2, 60 + seed)
    out, i = [], 0
    while i < n:
        if not ok[i]:
            i += 1
            continue
        j = i
        while j < n and ok[j]:
            j += 1
        if j - i > 4:
            out.append(tube(P[i:j], [w] * (j - i), 8, M[mat]))
        i = j
    return out


def bord(k):
    return lambda a: L.spawn_edge(k, np.asarray(a, float), np)


def dedans(x, y, marge=46):
    """Vrai si le point (repere du disque) est dans la carte ou juste sous le mur du fond."""
    return L.poly_sdf(L.OUTER, L.FOUNTAIN_BLUE[0] + x, -y) < marge


def lame(r0, rm, r1, w, z, hz, mat, a):
    """Lame de rose des vents : losange a arete vive."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    V = [(r0, 0, z), (rm, w, z), (r1, 0, z), (rm, -w, z), (rm, 0, z + hz), (r0, 0, z - 9), (rm, w, z - 9), (r1, 0, z - 9), (rm, -w, z - 9)]
    F = [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 0, 5, 8)]
    return mesh("lame", [(x * c - y * s, x * s + y * c, q) for x, y, q in V], F, M[mat], False)


def plat(o, i, R, a, z, s, w):
    o += D.flat(rune(i, R, 0, 0, s, w), R, math.radians(a), z)


# ------------------------------------------------------------------ Disque
def fontaine():
    """Petit disque a dix pans : cinq grandes dalles calmes, cinq panneaux sombres a rune, rose de bronze et source au centre."""
    reset()
    D.mats()
    o = [disc(398, -6, M["void"], 60)]

    def pans(R):
        return lambda a: R * math.cos(math.radians(18)) / np.cos(np.radians(np.mod(np.asarray(a, float) + 18, 36) - 18))
    for i in range(10):                                      # margelle : trois pierres fendues, toutes tassees a leur facon
        f = lambda i=i: courbe(394, pans(440), i * 36 - 18, i * 36 + 18, -52, 11, "st", 10 + i, 18, 8.0, 3.4, 1.2)
        o += fendre(f, 10 + i) if i in (2, 5, 9) else [vecu(f(), 10 + i, 2.0, .012, .25, 2.2, (9, 24))]
    o += [courbe(pans(430), pans(449), i * 36 - 18, i * 36 + 18, -58, -14, "sd", 30 + i, 10, 5.0, 2.4, .3) for i in range(10)]
    o += filet(391, 4.5, 4.0, "bronze", 0, 360, 300, None, .58, 1)
    for i in range(7):                                       # sept grandes dalles inegales, sans rune ni rose de bronze
        a, b = ((0, 58), (58, 101), (101, 160), (160, 206), (206, 262), (262, 309), (309, 360))[i]
        f = lambda i=i, a=a, b=b: courbe(215, 388, a, b, -34, (5, 3.4, 5, 4, 5, 3, 4.4)[i], ("st", "mid", "st", "sd", "st", "mid", "st")[i], 50 + i, 22, 5.0, 3.0, .9)
        o += fendre(f, 50 + i) if i in (0, 2, 4, 6) else [vecu(f(), 50 + i, 1.8, .010, .2, 3, (10, 26))]
    for i in range(8):
        f = lambda i=i: courbe(96, 206, i * 45 - 9, i * 45 + 36, -30, 3, ("mid", "st", "sd", "st")[i * 3 % 4], 80 + i, 16, 3.6, 3.0, .7)
        o += fendre(f, 80 + i) if i in (3, 6) else [vecu(f(), 80 + i, 1.4, .014, .25, 1.8, (6, 17))]
    for i in range(3):                                       # coeur : trois pierres basses, une fendue
        f = lambda i=i: courbe(3, 92, i * 120 + 20, i * 120 + 140, -26, 4.5, ("st", "mid", "st")[i], 90 + i, 16, 4.0, 3.0, .6)
        o += fendre(f, 90 + i) if i == 1 else [vecu(f(), 90 + i, 1.4, .014, .2, 1.8, (6, 15))]
    finish(o, "SM_Fountain", 4096, -60, (0, 0, 0), 1500, el=50)


# ------------------------------------------------------------------ Palier et escalier en eventail
def arete(k, recul=0.0):
    """Arete de la contremarche k : fonction de l'avancee s (0 contre la corne, 1 sous le mur du fond)."""
    ix, iy, dx, dy, d, b = L.MARCHES[k]

    def f(s):
        s = np.asarray(s, float)
        e = 4 * b * s * (1 - s) + recul
        return np.stack([ix + dx * d * s + dy * e, iy + dy * d * s - dx * e], -1)
    return f


def dalle(fa, fb, s0, s1, z0, z1, mat, seed, dos=14.0, nez=1.0, joint=15.0, R=52.0, n=24, b=6.5, eclats=.6):
    """Longue dalle aux coins arrondis, posee entre deux aretes, de s0 a s1. dos : vide laisse derriere elle ; nez : retrait devant."""
    sm = (s0 + s1) / 2
    long_ = float(np.linalg.norm(((fa(s1) + fb(s1)) - (fa(s0) + fb(s0))) / 2))
    ep, w = float(np.linalg.norm(fb(sm) - fa(sm))) - dos - nez, long_ - joint
    o = taille(ep, w, z1 - z0, seed, M[mat], n, b, eclats)
    P = getV(o)
    if R:
        r = min(R, ep * .46)
        x, y = np.abs(P[:, 0]), np.abs(P[:, 1])
        u, v = np.maximum(x - ep / 2 + r, 0) / r, np.maximum(y - w / 2 + r, 0) / r
        k = np.where((u > 0) & (v > 0), np.maximum(u, v) / (np.hypot(u, v) + 1e-9), 1)
        P[:, 0] = np.where((u > 0) & (v > 0), np.sign(P[:, 0]) * (ep / 2 - r + u * k * r), P[:, 0])
        P[:, 1] = np.where((u > 0) & (v > 0), np.sign(P[:, 1]) * (w / 2 - r + v * k * r), P[:, 1])
        q = np.stack([P[:, 0], P[:, 1], np.zeros(len(P))], 1) / 85 + seed * 2.3       # contour a la main, jamais tout droit
        P[:, 0] += fbm(q, 2, seed) * 7 * np.clip(2 * np.abs(P[:, 0]) / ep, 0, 1)
        P[:, 1] += fbm(q + 7, 2, seed + 1) * 6 * np.clip(2 * np.abs(P[:, 1]) / w, 0, 1)
    s = s0 + (s1 - s0) * (.5 + P[:, 1] / long_)
    A, B = fa(s), fb(s)
    T = np.linalg.norm(B - A, axis=1)
    t = (dos + (T - dos - nez) * (P[:, 0] / ep + .5)) / T
    C = A + (B - A) * t[:, None]
    setV(o, np.stack([C[:, 0], C[:, 1], z0 + P[:, 2]], 1))
    return o


def tranche(S, d, n):
    """Coupe un polygone convexe : garde n.p < d."""
    out = []
    for p, q in zip(S, S[1:] + S[:1]):
        a, b = p @ n - d, q @ n - d
        if a <= 0:
            out.append(p)
        if a * b < 0:
            out.append(p + (q - p) * (a / (a - b)))
    return out


def pave(S, z0, z1, mat, seed, b=5.0, coupe=None):
    """Grande dalle polygonale : coins ronds, dessus maille en anneaux. coupe : ramene sous une limite."""
    for _ in range(3):
        S = [q for p, r in zip(S, S[1:] + S[:1]) for q in (p + (r - p) * .14, p + (r - p) * .86)]
    S = np.array(S)
    c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([S, S[:1]]), axis=0), axis=1))])
    m = max(40, int(c[-1] / 8))
    t = np.arange(m) / m * c[-1]
    Q = np.stack([np.interp(t, c, np.append(S[:, i], S[0, i])) for i in (0, 1)], 1)
    o_ = Q.mean(0)
    r = float(np.linalg.norm(Q - o_, axis=1).mean())
    N = np.concatenate([[0.02], np.linspace(.12, 1 - 3 * b / r, max(4, int(r / 11))), [1 - 1.6 * b / r, 1 - b / r, 1, 1]])
    V = np.concatenate([np.column_stack([o_ + (Q - o_) * k, np.full(m, z1)]) for k in N])
    V[-2 * m:-m, 2], V[-m:, 2] = z1 - b, z0
    if coupe:
        V[:, :2] = coupe(V[:, :2])
    j = np.arange(m)
    F = [tuple(int(v) for v in j)]
    for i in range(len(N) - 1):
        F += [(int(i * m + u), int((i + 1) * m + u), int((i + 1) * m + (u + 1) % m), int(i * m + (u + 1) % m)) for u in j]
    g = np.random.default_rng(seed)
    o = mesh("pave", V, F, M[mat], True)
    o.data.set_sharp_from_angle(angle=math.radians(27))
    set_col(o, "tint", np.full(len(V), g.uniform(.2, .8), np.float32))
    return o


def gradins():
    """Aile nord : palier de grandes dalles irregulieres au niveau du disque, puis sept degres de longues dalles rondes, en eventail."""
    reset()
    D.mats()
    M["terre"] = paint("terre_joint", (.014, .012, .014), (.042, .034, .034), (.092, .074, .066), .06, .9, tint=.4, edge=.5, cavity=.9, ao=16, bump=.6, moss=.30, bump_scale=.3)
    o = []
    nez0, bas0 = arete(0), arete(0, -86.0)
    # Palier : dallage irregulier, du disque au mur du fond
    g = np.random.default_rng(11)
    G = [np.array(p, float) for p in ((-470, 40), (-505, 190), (-440, 330), (-470, 500), (-300, 440), (-330, 640), (-120, 520), (-440, 720), (-165, 660), (-300, 830), (-420, 930), (30, 560))]
    ix, iy, dx, dy, d, b = L.MARCHES[0]

    W = [np.array((x - L.FOUNTAIN_BLUE[0], y)) for x, y in L.OUTER if x < -6600 and y > -60]

    def limite(P):                                           # ne depasse pas la rangee de bordure
        q = np.clip(((P[:, 0] - ix) * dx + (P[:, 1] - iy) * dy) / d, 0, 1)
        e = (P[:, 0] - ix) * dy - (P[:, 1] - iy) * dx - 4 * b * q * (1 - q) + 92
        return P - np.array((dy, -dx)) * np.maximum(e, 0)[:, None]
    for i, p in enumerate(G):
        S = [np.array(q, float) for q in ((-640, 2), (90, 2), (90, 1120), (-640, 1120))]
        for j, q in enumerate(G):
            if i != j:
                n = (q - p) / np.linalg.norm(q - p)
                S = tranche(S, float(n @ (p + q) / 2) - 3.4, n)
        for u, v in zip(W, W[1:]):                            # s'arrete sous le mur du fond
            n = np.array((u[1] - v[1], v[0] - u[0])) / np.linalg.norm(v - u)
            S = tranche(S, float(n @ u) + 24, n) if S else S
        if len(S) < 3:
            continue
        f = lambda S=S, i=i: pave(S, -40, (-1, 0, -2)[i % 3], ("st", "mid", "st", "mid", "sd")[i % 5], 40 + i, 5.0, limite)
        o += fendre(f, 40 + i, 1.2) if i in (1, 5, 9) else [vecu(f(), 40 + i, 1.6, .006, .2, 1.6, (9, 22))]
    # Lit sombre sous les dalles, puis les dalles elles-memes
    C = [[0, .52, 1], [0, .30, .66, 1], [0, .47, 1], [0, .28, .64, 1], [0, .38, .72, 1], [0, .22, .53, .79, 1], [0, .34, .69, 1], [0, .21, .49, .76, 1]]
    for k in range(-1, L.SPAWN_STEPS - 1):
        fa, fb = (bas0, nez0) if k < 0 else (arete(k), arete(k + 1))
        z = -H * (k + 1)
        o.append(dalle(fa, fb, 0, 1, z - H - 26, z - 11, "terre", 300 + k, -34, 9, 0, 0, 52, 4, 0))
        c = C[k + 1]
        for i, (p, q) in enumerate(zip(c, c[1:])):
            sd = 100 + k * 20 + i
            f = lambda p=p, q=q, i=i, sd=sd: dalle(fa, fb, p, q, z - 25, z, ("st", "mid", "mid", "st", "mid")[(k * 2 + i * 3) % 5], sd, 6.0 if k < 0 else 15.0)
            o += fendre(f, sd, 1.3) if (k, i) in ((0, 1), (2, 2), (4, 1), (5, 0), (6, 2)) else [vecu(f(), sd, 1.8, .008, .25, 1.1, (8, 18))]
    fa, fb = arete(7), arete(7, 58.0)                        # pierres enterrees au pied, a fleur du sol
    for i, (p, q) in enumerate(zip((0, .18, .37, .60, .80), (.18, .37, .60, .80, 1))):
        o.append(vecu(dalle(fa, fb, p, q, BAS - 26, BAS + 3, "sd", 400 + i, 6, 2, 6, 16, 16, 4), 400 + i, 1.8, .012, .3, 2, (8, 20)))
    finish([q for q in o if q], "SM_Gradins", 4096, BAS - 12, (-30, 1130, -120), 2300, az=20, el=52)


# ------------------------------------------------------------------ Parapet en croissant
def pylone(x, y, dg, s, z0, z1, seed, coeur=True):
    """Pile carree a chapiteaux etages, couronnee d'une pointe."""
    p = [place(taille(s, s, z1 - z0, seed, M["mid"], 11, 6, .5), (0, 0, z0)),
         place(taille(s * 1.22, s * 1.22, 26, seed + 1, M["st"], 10, 8, .5), (0, 0, z1 - 4)),
         place(taille(s * .96, s * .96, 18, seed + 2, M["sd"], 9, 5, 0), (0, 0, z1 + 21)),
         place(taille(s * 1.10, s * 1.10, 14, seed + 3, M["st"], 9, 5, .3), (0, 0, z1 + 38)),
         place(taille(s * 1.08, s * 1.08, 7, seed + 4, M["bronze"], 8, 2, 0, 0), (0, 0, z1 - 14))]
    for k in range(4):                                       # losange lumineux dans un cadre de bronze, sur chaque face
        g = math.radians(90 * k)
        for r, t, m in ((s * .19, 2.0, "bronze"), (s * .13, 4.0, "glow")):
            p.append(place(lathe([(.01, 0), (r, 0), (.01, t * 1.8)], 4, M[m], smooth=False), (math.cos(g) * s * .5, math.sin(g) * s * .5, z1 - s * .52), (0, 90, 90 * k), (1.5, 1, 1)))
    if coeur:
        p.append(place(lathe([(.01, 0), (s * .52, 0), (s * .52, 6), (s * .30, 18), (.01, 22)], 4, M["bronze"], smooth=False), (0, 0, z1 + 52), (0, 0, 45)))
        p.append(place(gem(s * .62, s * .17, seed + 5, waist=.4), (0, 0, z1 + 66)))
        for k in range(4):
            g = math.radians(45 + 90 * k)
            c, q = math.cos(g), math.sin(g)
            p += horn([(c * s * .52, q * s * .52, z1 + 50), (c * s * .66, q * s * .66, z1 + 78), (c * s * .42, q * s * .42, z1 + 112)], s * .075, .8, M["bronze"], 16, 0, 10)
    c, q = math.cos(math.radians(dg)), math.sin(math.radians(dg))
    return [place(k, (x, y, 0), (0, 0, dg)) for k in p]


def enceinte():
    """Croissant : grand mur mouluré vu de la base, parapet vu du disque, cornes a redents qui bordent les escaliers."""
    reset()
    D.mats()
    o = assise(560, bord(6), BAS - 20, BAS + 2 * H, 10, ("mid", "st"), 1, -53, 53, b=5.5, n=13)            # ressaut en ogive au pied
    o += assise(lambda a: bord(6)(a) - 24, bord(7), BAS - 20, BAS + H, 11, ("st", "mid"), 20, -53, 53, b=5.5, n=13)
    for k, z in ((6, 2 * H), (7, H)):
        o += filet(lambda a, k=k: bord(k)(a) - 10, BAS + z + .4, 3.6, "bronze", -53, 53)
    o += assise(470, 604, BAS + 2 * H - 6, -112, 11, "sd", 40, b=7, n=11)
    o += assise(470, 594, -114, -96, 13, "st", 60, b=7, n=11)
    o += assise(470, 570, -98, -26, 13, "mid", 80, b=5, n=11)
    o += assise(450, 598, -28, -4, 13, "st", 100, b=8, n=11)
    n0, n1 = L.ECHOPPE_BORDS                                 # le parapet s'arrete a la boutique : rien devant elle
    for p, q, nb, g in ((-60, n0, 9, 0), (n1, 60, 2, 640)):  # il reprend apres elle, pour finir comme de l'autre cote
        o += assise(464, 550, -6, 52, nb, "sd", 120 + g, p, q, b=5, n=11)
        o += assise(450, 568, 50, 78, nb, "st", 140 + g, p, q, b=9, n=11)
        o += filet(592, -118, 3.6, "bronze", p, q) + filet(596, -30, 3.2, "bronze", p, q) + filet(552, 47, 3.2, "bronze", p, q) + filet(509, 78.5, 4.2, "bronze", p, q) + filet(462, 46, 2.2, "glow", p, q)
    # Niche de la boutique : la muraille s'epaissit et l'enveloppe par derriere et par les cotes
    R = L.ECHOPPE_OUT
    o += assise(560, R + 4, BAS - 20, BAS + 28, 4, ("mid", "st"), 501, n0, n1, b=6, n=13) + assise(560, R - 6, BAS + 26, -112, 4, "sd", 510, n0, n1, b=7, n=12) + assise(560, R + 6, -114, -94, 5, "st", 520, n0, n1, b=6, n=11)
    o += assise(560, R - 10, -96, -28, 4, "mid", 530, n0, n1, b=5, n=12) + assise(560, R + 10, -30, -4, 5, "st", 540, n0, n1, b=8, n=11)
    o += assise(R - 46, R - 4, -6, 34, 4, "sd", 550, n0, n1, b=5, n=11) + assise(R - 56, R + 6, 32, 54, 5, "st", 560, n0, n1, b=8, n=11)
    for i, (p, q) in enumerate(((n0, n0 + 3.6), (n1 - 3.6, n1))):
        o += [courbe(548, R - 44, p, q, -6, 34, "sd", 570 + i, 11, 5, 1.5, .4), courbe(540, R - 54, p - .5, q + .5, 32, 54, "st", 580 + i, 11, 8, 1.5, .5)]
    o += filet(R + 2, -118, 3.4, "bronze", n0, n1, 60) + filet(R + 8, -32, 3.2, "bronze", n0, n1, 60) + filet(R - 25, 54.5, 3.6, "bronze", n0 + 1, n1 - 1, 60)
    o += banner(math.radians((n0 + n1) / 2), R + 8, R + 16, -32, -160, 96, 590)
    for i, a in enumerate((-46, -23, 1)):                   # pilastres
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        o += [place(taille(34, 74, 74, 160 + i, M["st"], 9, 5, .4), (c * 574, s * 574, -99), (0, 0, a)), place(taille(42, 86, 12, 170 + i, M["bronze"], 8, 3, 0, 0), (c * 575, s * 575, -40), (0, 0, a))]
    for i, a in enumerate((-35, -11, 12.5)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        o += pylone(c * 508, s * 508, a, 100, -6, 72, 200 + i * 10)
        o += banner(math.radians(a), 604, 612, -32, -150, 92, 70 + i)
    F = L.spawn_corne
    for s in (-1, 1):                                        # cornes : le parapet serre le disque jusqu'au palier, un massif a redents borde l'escalier
        def coin(p, q):
            return sorted((s * p, s * q))
        for (p, q), nb, g in (((60, 92), 3, 0),):
            p, q = coin(p, q)
            o += assise(464, 550, -6, 52, nb, "sd", 700 + 40 * s, p, q, b=5, n=11) + assise(450, 568, 50, 78, nb, "st", 720 + 40 * s, p, q, b=9, n=11)
            o += assise(470, 570, -98, -26, nb, "mid", 740 + 40 * s, p, q, b=5, n=11) + assise(450, 598, -28, -4, nb, "st", 760 + 40 * s, p, q, b=8, n=11)
            o += filet(552, 47, 3.2, "bronze", p, q) + filet(509, 78.5, 4.2, "bronze", p, q) + filet(462, 46, 2.2, "glow", p, q)
        for i, (p, q, z) in enumerate(((78, 92, 14), (65.5, 78, -40), (53.4, 65.5, -96))):
            face = lambda e: (lambda t: np.array([F(v) for v in np.ravel(t)]).reshape(np.shape(t)) + e)
            p, q = coin(p, q)
            zs = np.linspace(BAS - 20, z, 2 + (z > -90) + (z > 0))
            for j, (z0, z1) in enumerate(zip(zs, zs[1:])):    # assises croisees, deux pierres ou une
                m = (p + q) / 2 + (1.6 if j % 2 else -1.6)
                for t, (u, v) in enumerate(((p, m), (m, q))):
                    o.append(courbe(548, face(-3 if j else 3), u, v, z0, z1, ("sd", "mid")[(i + j + t) % 2], 800 + 40 * s + i * 8 + j * 2 + t, 13, 6, 2.4, .7))
            f = lambda p=p, q=q, z=z, i=i: courbe(540, face(9), p - .5, q + .5, z - 2, z + 24, "st", 900 + 40 * s + i, 15, 9, 1.6, .8)
            o += [vecu(f(), 900 + 40 * s + i, 1.6, .008, .2, 3, (9, 22))]
        a = s * 58.2
        c, t = math.cos(math.radians(a)), math.sin(math.radians(a))
        o += pylone(c * 822, t * 822, a, 92, BAS - 10, -138, 360)
        a = s * 90.5
        c, t = math.cos(math.radians(a)), math.sin(math.radians(a))
        o += pylone(c * 516, t * 516, a, 106, -40, 66, 340, False)
    finish([q for q in o if q], "SM_Enceinte", 4096, BAS - 12, (560, 0, -80), 1750, az=-28, el=36)


# ------------------------------------------------------------------ Porte du fond
def portail():
    """Grande porte fermee derriere le disque : deux piles, arc brise, vantaux de fer a nervures, cornes qui portent un cristal."""
    reset()
    D.mats()
    o = [place(taille(230, 660, 150, 1, M["sd"], 12, 9), (-30, 0, -152)), place(taille(250, 690, 260, 2, M["sd"], 12, 9), (-40, 0, -412)), place(taille(210, 640, 16, 3, M["st"], 12, 6), (-20, 0, -14))]
    for s in (-1, 1):
        y = s * 222
        o += [place(taille(184, 158, 62, 10 + s, M["sd"], 11, 8), (0, y, 0)), place(taille(150, 128, 210, 20 + s, M["mid"], 12, 7, .8), (0, y, 60)), place(taille(26, 60, 200, 30 + s, M["st"], 10, 6), (78, y, 62))]
        o += [place(taille(196, 172, 34, 40 + s, M["st"], 11, 10), (0, y, 268)), place(taille(176, 152, 9, 50 + s, M["bronze"], 9, 2.5, 0, 0), (0, y, 258)), place(taille(146, 122, 64, 60 + s, M["mid"], 11, 7), (0, y, 300)), place(taille(170, 146, 22, 70 + s, M["st"], 10, 8), (0, y, 362))]
        o.append(place(lathe([(.01, 0), (92, 0), (92, 8), (52, 34), (16, 84), (.01, 96)], 4, M["bronze"], smooth=False), (0, y, 384), (0, 0, 45)))
        o.append(place(lathe([(.01, 0), (30, 0), (.01, 12)], 4, M["glow"], smooth=False), (92, y, 172), (0, 90, 0), (1.9, 1, 1)))
        o.append(place(lathe([(.01, 0), (42, 0), (.01, 7)], 4, M["bronze"], smooth=False), (91, y, 172), (0, 90, 0), (1.8, 1, 1)))
        o += horn([(10, s * 170, 330), (24, s * 226, 420), (22, s * 214, 520), (14, s * 120, 612), (8, s * 44, 604)], 30, 2.5, M["iron"], 60, 3, 22, .05)
        o += horn([(12, s * 222, 440), (30, s * 268, 470), (24, s * 276, 530)], 13, 1.2, M["bronze"], 24, 0, 14)
    for i in range(9):                                       # arc brise
        for s in (-1, 1):
            t = i / 8
            if t == 1 and s > 0:
                continue
            y, z = s * 146 * math.cos(t * 1.36), 150 + 176 * math.sin(t * 1.30)
            o.append(place(taille(96, 46, 52, 100 + i + 10 * s, M["st" if i % 2 else "mid"], 8, 5), (6, y, z - 10), (s * -(18 + t * 52), 0, 0)))
    o.append(place(taille(110, 58, 84, 130, M["st"], 9, 7), (12, 0, 300)))
    o.append(place(taille(20, 296, 330, 140, M["void"], 6, 2, 0, 0), (-32, 0, 0)))
    for s in (-1, 1):
        o.append(place(taille(16, 132, 292, 150 + s, M["iron"], 11, 4, 0), (-6, s * 70, 0)))
        for z in (34, 122, 210):
            o.append(place(taille(9, 128, 15, 160 + z, M["bronze"], 8, 3, 0, 0), (7, s * 70, z)))
        for k in range(3):
            o.append(place(taille(7, 9, 268, 170 + k, M["bronze"], 9, 2.4, 0, 0), (6, s * (26 + k * 44), 6)))
        for k in range(3):                                   # clous et anneau
            for z in (41, 129, 217):
                o.append(place(lathe([(.01, 0), (8, 0), (6, 5), (.01, 7)], 10, M["bronze"]), (13, s * (26 + k * 44), z), (0, 90, 0)))
    o.append(tube([(2, 0, 4), (2, 0, 150), (2, 0, 286)], [2.6] * 3, 8, M["glow"]))
    o += [place(gem(150, 36, 5, waist=.42), (12, 0, 470)), place(gem(60, 13, 6, waist=.4), (16, 46, 500), (18, 0, 0)), place(gem(54, 12, 7, waist=.4), (16, -44, 512), (-20, 0, 0))]
    o += [place(taille(60, 420, 16, 190, M["st"], 12, 6), (118, 0, -10)), place(taille(56, 480, 10, 191, M["mid"], 12, 5), (166, 0, -12))]
    finish(o, "SM_Portail", 4096, -390, (0, 0, 180), 1500, az=-32, el=30)


def statue():
    """Le Veilleur, en gardien de pierre sur un haut piedestal."""
    vrai = D.finish

    def pose(o, *_a, **_k):
        o = [place(q, (0, 0, 108), (0, 0, 0), .86) for q in o]
        o += [place(taille(212, 212, 40, 1, M["sd"], 11, 8), (0, 0, -30)), place(taille(176, 176, 84, 2, M["mid"], 12, 7), (0, 0, 8)), place(taille(206, 206, 26, 3, M["st"], 11, 9), (0, 0, 90)), place(taille(184, 184, 8, 4, M["bronze"], 9, 2.5, 0, 0), (0, 0, 82))]
        for k in range(4):
            g = math.radians(90 * k)
            for r, t, m in ((30, 5, "bronze"), (20, 9, "glow")):
                o.append(place(lathe([(.01, 0), (r, 0), (.01, t)], 4, M[m], smooth=False), (math.cos(g) * 88, math.sin(g) * 88, 48), (0, 90, 90 * k), (1.3, 1, 1)))
        vrai(o, "SM_Statue", 4096, -40, (0, 0, 220), 1250, az=-32, el=32)
    D.puits, D.finish = (lambda o, seed=0: []), pose
    D.veilleur()


# ------------------------------------------------------------------ Parapet des bases
def murb():
    """Parapet massif des bases : 200 le long de Y, haut de 118, face jouable +X. 0 : uni ; 1 : plaque de bronze et rune."""
    for v in range(2):
        reset()
        D.mats()
        o = []
        for i in range(2):
            y = -50 + i * 100
            o += [place(taille(112, 99.4, 46, 10 + i + v * 9, M["sd"], 11, 7, .6), (-6, y, -18)), place(taille(100, 99.4, 16, 20 + i + v * 9, M["st"], 11, 6, .3), (-6, y, 27)),
                  place(taille(78, 99.4, 52, 30 + i + v * 9, M["mid"], 11, 5, .5), (-7, y, 42)), place(taille(114, 99.4, 27, 40 + i + v * 9, M["st"], 12, 9, .8), (-6, y, 92))]
            o.append(place(taille(14, 30, 52, 50 + i, M["st"], 8, 4, .2), (35, y, 41)))
            o.append(place(taille(16, 36, 8, 60 + i, M["bronze"], 7, 2.2, 0, 0), (35.5, y, 83)))
        o += [place(taille(7, 200, 5, 70, M["bronze"], 8, 1.8, 0, 0), (45, 0, 33)), place(taille(9, 200, 5, 71, M["bronze"], 8, 1.8, 0, 0), (30, 0, 116.5))]
        if v:
            o.append(place(lathe([(.01, 0), (32, 0), (.01, 8)], 4, M["bronze"], smooth=False), (32, 0, 67), (0, 90, 0), (.72, 1, 1)))
            o.append(place(lathe([(.01, 0), (19, 0), (.01, 13)], 4, M["iron"], smooth=False), (32, 0, 67), (0, 90, 0), (.72, 1, 1)))
        finish(o, "SM_MurB%d" % v, 2048, -17, (0, 0, 50), 480, az=-25, el=35)


def brouillon(o, nm, res=0, ground=-14, target=(0, 0, 150), dist=1000, export_=True, touche=None, **pv):
    """Apercu rapide de la forme, sans cuisson : matieres simples."""
    import bpy
    tons = {"or": (.42, .23, .06), "bronze": (.26, .15, .07), "fer": (.10, .10, .13), "pierre": (.25, .24, .30), "pierre_moyenne": (.17, .165, .22), "pierre_sombre": (.10, .10, .145), "rune": (.2, .6, 1.0), "cristal": (.2, .55, 1.0), "tissu": (.10, .22, .55), "ombre": (.01, .01, .015)}
    for q in list(bpy.data.materials):
        k = q.name.split(".")[0]
        n = Nodes("b_" + k)
        b, s = n.n("BsdfPrincipled"), n.n("OutputMaterial")
        b.inputs["Base Color"].default_value = (*tons.get(k, (.2, .2, .2)), 1)
        b.inputs["Metallic"].default_value = .8 if k in ("or", "bronze", "fer") else 0
        b.inputs["Roughness"].default_value = .5
        if k in ("rune", "cristal"):
            b.inputs["Emission Color"].default_value = (*tons[k], 1)
            b.inputs["Emission Strength"].default_value = 1.5
        n.l(b.outputs[0], s.inputs[0])
        q.user_remap(n.m)
    log("brouillon", nm, len(o), "pieces")
    preview(nm + "_essai", target, dist, samples=20, res=(900, 700), **pv)


def flamme():
    """Coque simple d une flamme (la matiere animee de Unreal fait le reste). UV : tour, hauteur."""
    import struct
    n, m = 20, 14
    V, N, T = [], [], []
    for j in range(m + 1):
        h = j / m
        r = 25 * (math.sin(math.pi * min(1, h * .62 + .30)) ** .9) * (1 - h ** 2.2) + .4
        for i in range(n + 1):
            a = TAU * i / n
            V.append((math.cos(a) * r, math.sin(a) * r, h * 86))
            N.append((math.cos(a) * .95, math.sin(a) * .95, .25 + h * .3))
    U = [(i / n, j / m) for j in range(m + 1) for i in range(n + 1)]
    for j in range(m):
        for i in range(n):
            a = j * (n + 1) + i
            T += [(a, a + n + 1, a + 1), (a + 1, a + n + 1, a + n + 2)]
    with open(os.path.join(OUT, "SM_Flamme.mesh"), "wb") as h:
        h.write(struct.pack("<II", len(V), len(T)))
        for A in (V, N, U, np.ones((len(V), 4))):
            h.write(np.asarray(A, "<f4").tobytes())
        h.write(np.asarray(T, "<i4").tobytes())
    log("SM_Flamme", len(T), "tri")


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        if what == "essai":
            finish = D.finish = brouillon
            continue
        globals()[what]()
    log("FINI")
