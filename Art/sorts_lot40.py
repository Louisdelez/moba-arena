"""Outils communs aux icones des champions 40, 41, 47, 48, 49 (terrain, signes en relief, planche). Ne contient aucune icone."""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from sorts_lot30 import *
import sorts_lot30 as S30
import lot40 as L40
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
TAU_, A3, unit, rampe_, fleche, silhouette, cercle, rot2, lance = 2 * PI, S30.A3, S30.unit, S30.rampe_, S30.fleche, S30.silhouette, S30.cercle, S30.rot2, S30.lance


def scene(module, accent=None, **mats_):
    """Scene vide, matieres des icones puis celles du champion (ses motifs aussi)."""
    base(**(dict(lueur=(accent, dict(glow=1, hi=1.7)), eclat=((1, 1, 1), dict(glow=1)), **mats_) if accent else mats_))
    sys.modules["atelier"].MOTIFS.clear()
    module.matieres_()
    _crin_l()
    for n, c, r, m in (("sombre", (.030, .024, .034), .45, .0), ("botte", (.060, .040, .040), .45, .0), ("rose_s", (.640, .300, .420), .55, .0)):
        if n not in M:
            mk(n, c, r, m, lo=.5, hi=1.8, edge=1.6, scale=.06, ao=6, bump=.08, cavity=.9)


def _crin_l():
    for n in ("crin", "crin_l"):
        if n not in M:
            I.nacre(n, 1.0, .24 if n == "crin_l" else .40)


def terrain(f, x0, x1, y0, y1, n, m, mat):
    """Sol en champ de hauteur z = f(x, y)."""
    y, x = np.meshgrid(np.linspace(y0, y1, n), np.linspace(x0, x1, m), indexing="ij")
    V = np.stack([x, y, f(x, y)], -1).reshape(-1, 3)
    i, j_ = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a = (i * m + j_).ravel()
    o = mesh("terrain", V, np.stack([a, a + 1, a + m + 1, a + m], 1).tolist(), M[mat])
    return net(o, 60)


def forme(sdf, s, ep, mat, pas=.5, faces=6000, marge=1.3, biseau=.6):
    """Plaque decoupee selon une distance signee sdf(u, w) en unites -1..1, face a nous, demi-taille s."""
    v = Vol((-s * marge, -ep - 1.5, -s * marge), (s * marge, ep + 1.5, s * marge), pas)
    d = (sdf(v.X / s, v.Z / s) * s * np.ones_like(v.Y)).astype(np.float32)
    D = np.maximum(d, np.abs(v.Y) - np.clip(-d * biseau, .15, ep)).astype(np.float32)
    return v.mesh(np.broadcast_to(D, v.n).copy(), M[mat], faces)


def net(o, angle=30):
    return S30.L30.net(o, angle)


def trainees(T, L, pal, seed=0, k=1.0, ond=.03, ech=2.0, queue=.3, h=.4, op=.85):
    """Sillages : liste de (points, largeurs)."""
    feu(T, L, pal, seed, ond, k, ech, queue, h, op)


def figure(J, c=(0, 0), s=1.0, gros=1.0):
    """Silhouette humaine en mouvement : J = points (hanche, cou, tete, genou_a, pied_a, orteil_a, genou_b, ..., coude_a, main_a, coude_b, main_b), hauteur 1."""
    P = {k: np.asarray(c, float) + np.asarray(v, float) * s for k, v in J.items()}
    m = np.zeros((S, S), np.float32)
    e = s * gros
    ax = P["cou"] - P["hanche"]
    ax = ax / np.linalg.norm(ax)
    ep = P["cou"] - ax * .045 * s

    def seg(L, w):
        nonlocal m
        q, _, _ = trait([P[k] if isinstance(k, str) else k for k in L], [x * e for x in w], 16)
        m = np.maximum(m, sstep(0, .22, q))
    seg(["hanche", (P["hanche"] + ep) / 2, ep], (.062, .064, .088))
    seg([ep, P["cou"] + (P["tete"] - P["cou"]) * .6], (.040, .034))
    for a in "ab":
        seg(["hanche", "genou_" + a, "pied_" + a], (.064, .046, .026))
        seg(["pied_" + a, "orteil_" + a], (.026, .016))
        seg([ep, "coude_" + a, "main_" + a], (.040, .030, .024))
    d = P["tete"] - P["cou"]
    q = math.atan2(d[1], d[0])
    x, y = X - P["tete"][0], Y - P["tete"][1]
    u, w = x * math.cos(q) + y * math.sin(q), -x * math.sin(q) + y * math.cos(q)
    m = np.maximum(m, sstep(1.10, .90, np.hypot(u / (.072 * s), w / (.054 * s))))
    return I.flou(np.clip(m, 0, 1).astype(np.float32), 1), P


def peint(T, m, sombre, g=None, d=None, k=1.0, o=1.0):
    """Pose une silhouette : corps sombre, lisere a gauche (g) et a droite (d)."""
    v = np.clip(.6 + bruit(X * 5, Y * 5, 3, 4) * .9, .2, 1.3)
    T.assombrit(flou(m, 9) * .5 * (1 - m))
    T.couvre(np.asarray(sombre, np.float32) * v[..., None], m * o)
    b = I.flou(m, 1)
    if g is not None:
        T.ajoute(np.clip(m - decale(b, -4, 5), 0, 1) * k, g)
    if d is not None:
        T.ajoute(np.clip(m - decale(b, -3, -5), 0, 1) * k, d)

def bloc(c, s, mat, seed=0, r=(0, 0, 0), n=11, amp=.5, eclats=5):
    """Pierre de taille : boite aux aretes usees, coins ebreches. s = cotes (x, y, z)."""
    q = [np.linspace(-1, 1, n)] * 2
    a, b = [w.ravel() for w in np.meshgrid(*q, indexing="ij")]
    V, F = [], []
    i, j_ = [w.ravel() for w in np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij")]
    k = i * n + j_
    for ax in range(3):
        for sg in (1, -1):
            P = np.zeros((n * n, 3))
            P[:, ax], P[:, (ax + 1) % 3], P[:, (ax + 2) % 3] = sg, a, b * sg
            F += (np.stack([k, k + n, k + n + 1, k + 1], 1) + len(V) * n * n).tolist()
            V.append(P)
    V, h = np.concatenate(V), np.asarray(s, float) / 2
    m = min(h) * .16
    P = V * h
    C = np.clip(P, -(h - m), h - m)
    d = P - C
    L = np.linalg.norm(d, axis=1, keepdims=True)
    P = C + d / np.maximum(L, 1e-6) * np.minimum(L, m)
    g = np.random.default_rng(seed + 900)
    for _ in range(eclats):                                                        # coups sur les aretes
        e = g.choice((-1, 1), 3) * h
        ax = int(g.integers(0, 3))
        e[ax] = g.uniform(-1, 1) * h[ax]
        w = min(h) * g.uniform(.25, .55)
        l = np.linalg.norm(P - e, axis=1)
        P = P - np.sign(e) * (np.clip(1 - l / w, 0, 1) * w * .42)[:, None]
    P = P + (fbm(P / max(4.0, min(h) * .7) + seed * 1.7, 3, seed) * amp)[:, None] * np.sign(V)
    o = mesh("bloc", P, F, M[mat])
    apply_mod(o, "WELD", merge_threshold=.02)
    return place(net(o, 34), c, r)