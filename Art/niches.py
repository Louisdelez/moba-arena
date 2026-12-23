"""Niches des camps de la jungle : petites cavites de roche creusees dans les murs, une par sorte de camp.

Lancer : blender -b --factory-startup -P Art/niches.py -- golem | wolf | wisp
Origine au centre du camp, au niveau du sol. Haute et en surplomb au fond (nord de l'ecran), basse au sud pour ne rien cacher a la camera.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Scripts")]
import numpy as np
import caverne as C
import histoires as H
import layout as L
from blib import *
from buildings import M, finish
from decor import tronc

HAUT = {"golem": 345, "wolf": 300, "wisp": 315}


def contour(typ):
    x, y = next(c[1:3] for c in L.CAMPS_SYM if c[0] == typ)
    P = np.array([(a - x, -(b - y)) for a, b in L.niche_edge(typ)], float)
    S = spline(np.array([(*p, 0.0) for p in P]), 240)[:, :2]
    lg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    if (np.diff(S[:, 0]) * -S[:-1, 1] + np.diff(S[:, 1]) * S[:-1, 0]).sum() > 0:      # bord() veut l'interieur a droite du parcours
        S, lg = S[::-1], (lg[-1] - lg)[::-1]
    C.E, C.LG = S, lg


def gabarit(typ, d):
    """Avancee et hauteur de la roche : selon qu'elle est derriere ou devant le camp, et effilee aux deux levres."""
    d = np.asarray(d, float)
    p, _ = C.bord(d)
    t = np.clip((p[..., 1] + 150) / 330, 0, 1)
    t = t * t * (3 - 2 * t)
    e = np.clip(np.minimum(d, C.LG[-1] - d) / 170, 0, 1) ** .7
    n = fbm(np.stack([np.ravel(d) / 95, np.ravel(d) * 0 + len(typ) * 3, np.ravel(d) * 0], 1), 3, 5).reshape(np.shape(d))
    return (12 + 118 * t * e) * (1 + .35 * n), (62 + (HAUT[typ] - 62) * t * (.35 + .65 * e)) * (1 + .20 * n)


def coupe(ov, h):
    return [(6, -70), (-12, .12 * h), (-24, .36 * h), (-12, .60 * h), (.36 * ov, .83 * h), (.86 * ov, .96 * h), (ov + 4, h + 12), (.62 * ov, h + 38), (-40, h + 44), (-100, .84 * h + 14), (-150, .42 * h), (-178, -70)]


def niche(typ):
    reset()
    C.mats()
    contour(typ)
    seed = {"golem": 1, "wolf": 2, "wisp": 3}[typ]
    g = np.random.default_rng(4100 + seed)
    lt = C.LG[-1]
    nu, nv = int(lt / 4.2), 200
    d = np.linspace(0, lt, nu)
    p, n = C.bord(d)
    ov, h = gabarit(typ, d)
    V = np.zeros((nu, nv, 3))
    for i in range(nu):
        S = spline(np.array([(q[0], q[1], 0.0) for q in coupe(ov[i], h[i])]), nv)
        V[i, :, :2] = p[i] + n[i] * S[:, :1]
        V[i, :, 2] = S[:, 1]
    P = V.reshape(-1, 3)
    I, J = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij")
    q = (I * nv + J).ravel()
    o = mesh("coque", P, np.stack([q, q + 1, q + nv + 1, q + nv], 1).tolist(), M["roche"])
    if (getN(o)[int(nu / 2) * nv + 40, :2] * n[int(nu / 2)]).sum() < 0:
        o.data.flip_normals()
    N = getN(o)
    P = P + (C.facettes_monde(P * 1.5 + (300 * seed, 0, 0), N) - P * 1.5 - (300 * seed, 0, 0)) * .62      # memes pans que la grotte, a l'echelle de la niche
    P = P + N * (fbm(P / 44 + seed, 4, 5) * 8 + fbm(P / 13, 3, 6) * 2.4)[:, None]
    setV(o, P)
    set_col(o, "tint", np.clip(.5 + .9 * fbm(P / 160, 3, 12), 0, 1).astype(np.float32))
    obs = [o]
    x, s = 0, 0
    while x < lt - 40:                                       # blocs eboules au pied, colles a la paroi
        w = g.uniform(52, 104)
        (c,), (m,) = C.bord([x + w / 2])
        (o1,), (h1,) = gabarit(typ, [x + w / 2])
        s += 1
        cap = math.degrees(math.atan2(m[1], m[0]))
        if g.random() < .72:
            q = c - m * g.uniform(0, 20)
            C.gros(obs, (q[0], q[1], g.uniform(4, 18)), (g.uniform(54, 84), w, min(g.uniform(60, 130), h1 * .9)), cap, 50 * seed + s, 5)
        if g.random() < .30:
            q = c + m * g.uniform(6, 20)
            C.pointe(obs, (q[0], q[1], -5), g.uniform(8, 14), min(g.uniform(30, 74), h1 * .8), 300 + 50 * seed + s, False)
        x += w * g.uniform(.95, 1.4)
    x = 20
    while x < lt - 30:                                       # gros blocs casses sur la levre : la silhouette
        w = g.uniform(70, 140)
        (c,), (m,) = C.bord([x + w / 2])
        (o1,), (h1,) = gabarit(typ, [x + w / 2])
        s += 1
        cap = math.degrees(math.atan2(m[1], m[0]))
        k = np.clip((h1 - 60) / 200, .28, 1)
        q = c + m * (o1 - g.uniform(8, 40))
        C.gros(obs, (q[0], q[1], h1 + g.uniform(4, 26) * k), (g.uniform(80, 120) * k, w, g.uniform(60, 100) * k), cap, 700 + 50 * seed + s, 8, 18)
        if g.random() < .75:
            q = c - m * g.uniform(40, 120)
            C.gros(obs, (q[0], q[1], h1 * .82 + g.uniform(10, 40) * k), (g.uniform(100, 160) * max(k, .5), w * 1.3, g.uniform(80, 150) * k), cap, 900 + 50 * seed + s, -8, 18)
        if h1 > 170 and g.random() < .8:                     # dents de pierre sous le surplomb
            q = c + m * o1 * g.uniform(.35, .8)
            C.pointe(obs, (q[0], q[1], h1 * .92), g.uniform(9, 15), g.uniform(34, 86), 500 + 50 * seed + s)
        x += w * g.uniform(.9, 1.35)
    hauts = [v for v in np.linspace(60, lt - 60, 60) if gabarit(typ, [v])[1][0] > 200]
    for i in range(3 if typ != "wisp" else 4):               # vieilles racines qui passent la levre et retombent devant la paroi
        r = np.random.default_rng(60 * seed + i)
        v = hauts[int(len(hauts) * (i + .5) / (3 if typ != "wisp" else 4))] + r.uniform(-20, 20)
        (c,), (m,) = C.bord([v])
        (o1,), (h1,) = gabarit(typ, [v])
        t = np.array([-m[1], m[0]]) * r.uniform(-70, 70)
        K = [(-150, h1 * .5), (-60, h1 + 66), (o1 * .5, h1 + 74), (o1 + 22, h1 + 14), (o1 + 26, h1 * .66), (o1 * .7 + 10, h1 * r.uniform(.22, .42))]
        S = spline([(c[0] + m[0] * u + t[0] * j / 5, c[1] + m[1] * u + t[1] * j / 5, z) for j, (u, z) in enumerate(K)], 60)
        f = np.linspace(0, 1, 60)
        S = S + np.stack([fbm(np.stack([f * 7, f * 0 + i + j * 9, f * 0], 1), 2, 60 * seed + j) for j in range(3)], 1) * 15
        obs.append(tronc(S, r.uniform(11, 18) * (1 - f) ** .8 + 1.8, 0, 60 * seed + i, M["racine"]))
    # Traces de l'habitant, contre la paroi : le milieu reste libre
    if typ == "wolf":                                        # restes de proies
        for i in range(9):
            (c,), (m,) = C.bord([lt * g.uniform(.18, .82)])
            q = c + m * g.uniform(26, 64)
            obs += [place(z, (q[0], q[1], 2), (0, 0, g.uniform(0, 360))) for z in os_epars(g, i)]
    if typ == "golem":                                       # dalles et eclats arraches par les golems
        for i in range(12):
            (c,), (m,) = C.bord([lt * g.uniform(.12, .88)])
            q = c + m * g.uniform(22, 78)
            t = g.uniform(14, 40)
            C.gros(obs, (q[0], q[1], t * .12), (t * 1.5, t * 1.2, t * .7), g.uniform(0, 360), 1300 + i, 4, 12)
    finish(obs, "SM_Niche%s" % typ.capitalize(), 4096, -40, (0, 0, 120), 1050, az=-90, el=52)


def os_epars(g, i):
    """Un os long ou une cote, a poser au sol."""
    lg = g.uniform(20, 44)
    t = np.linspace(0, 1, 18)
    cb = g.uniform(4, 18) if i % 3 else g.uniform(16, 24)
    S = np.stack([(t - .5) * lg, cb * np.sin(t * math.pi), 2 + 3 * np.sin(t * math.pi)], 1)
    r = 1.7 + 1.5 * (np.exp(-(t / .10) ** 2) + np.exp(-((1 - t) / .10) ** 2)) if i % 3 else 1.6 * (1 - t) + .6
    return [tube(S, r * np.ones(18), 9, M["bone"] if "bone" in M else C.U.M["bone"])]


if __name__ == "__main__":
    for w in sys.argv[sys.argv.index("--") + 1:]:
        niche(w)
    log("FINI")
