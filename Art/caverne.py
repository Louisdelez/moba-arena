"""Grotte de l'araignee (vraie voute de roche), marches enterrees de la jungle, terre eboulee, barriere du gouffre, ossements.

Lancer : blender -b --factory-startup -P Art/caverne.py -- voute0 | voute1 | voute2 | stalactites | marchesales | terreau | barriere | ossuaire
Avant = +X. Blender : Y vers le haut de l'ecran.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Scripts")]
import numpy as np
import decor as D
import histoires as H
import layout as L
import units as U
from blib import *
from buildings import M, finish
from decor import tronc

ROCHE = ((.012, .012, .017), (.040, .040, .050), (.105, .102, .116))
BOIS = ((.016, .012, .012), (.056, .043, .039), (.135, .108, .094))
TERRE = ((.016, .013, .012), (.046, .037, .032), (.098, .080, .068))


def mats():
    H.mats()
    M["roche"] = paint("pierre_grotte", *ROCHE, .016, .86, tint=.7, edge=1.05, cavity=1.0, ao=46, bump=.55, moss=.06, bump_scale=.14)
    M["racine"] = paint("racine_grotte", *BOIS, .05, .82, tint=.6, edge=1.2, cavity=1.0, ao=14, bump=.55, bump_scale=.4)
    M["sale"] = paint("pierre_sale", (.052, .050, .056), (.132, .126, .132), (.250, .240, .240), .04, .9, tint=.8, edge=1.2, cavity=1.0, ao=16, bump=.6, moss=.12, bump_scale=.22, height=(-20, 2))
    M["terre"] = paint("terre_grasse", *TERRE, .06, .95, tint=.5, edge=.5, cavity=.9, ao=9, bump=.9, moss=.12, bump_scale=.35)
    M["soie"] = paint("soie_sale", (.050, .050, .052), (.100, .100, .102), (.190, .188, .184), .08, .9, edge=.4, ao=6)


# ------------------------------------------------------------------ Voute
E = np.array([(x - L.LAIR[0], -(y - L.LAIR[1])) for x, y in L.lair_edge()], float)
LG = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))])


def bord(d):
    """Point du bord et direction vers l'interieur, a la longueur d (tableaux)."""
    d = np.asarray(d, float)
    p = np.stack([np.interp(d, LG, E[:, i]) for i in (0, 1)], -1)
    q = np.stack([np.interp(np.minimum(d + 90, LG[-1]), LG, E[:, i]) - np.interp(np.maximum(d - 90, 0), LG, E[:, i]) for i in (0, 1)], -1)
    q /= np.linalg.norm(q, axis=-1, keepdims=True)
    return p, np.stack([q[..., 1], -q[..., 0]], -1)


def gabarit(d):
    """Avancee du toit et hauteur de la levre : basse a l'entree, haute et profonde au fond."""
    p, _ = bord(d)
    t = np.clip((p[..., 1] + 330) / 800, 0, 1)
    t = t * t * (3 - 2 * t)
    n = fbm(np.stack([np.ravel(d) / 170, np.ravel(d) * 0 + 3, np.ravel(d) * 0], 1), 3, 8).reshape(np.shape(d))
    e = np.clip((p[..., 1] + 720) / 330, 0, 1)               # s'abaisse jusqu'au sol aux deux bouts
    return (30 + 385 * t) * (1 + .30 * n), (215 + 85 * e + 440 * t + 95 * n)


def coupe(ov, h):
    """Section de la roche : (vers l'interieur, hauteur), du pied interieur jusqu'au dos, en passant par la levre."""
    return [(4, -90), (-34, 40), (-58, .30 * h), (-34, .58 * h), (.26 * ov - 8, .80 * h), (.72 * ov, .95 * h), (ov, h + 4), (ov + 6, h + 62), (.72 * ov - 10, h + 128), (.10 * ov - 60, h + 176), (-230, .93 * h + 90), (-370, .55 * h), (-455, -40), (-500, -330)]


def facettes(P, N, taille, amp, seed, z=.55, joint=.10):
    """Casse la surface en pans plats separes par des fentes, comme une roche eclatee."""
    g = np.random.default_rng(seed)
    n = max(12, int(len(P) * taille))
    S = P[g.choice(len(P), n, replace=False)]
    G = g.normal(size=(n, 3)) * amp[0]
    O = g.uniform(-1, 1, n) * amp[1]
    k = np.array((1, 1, z))
    out = np.zeros(len(P))
    for i in range(0, len(P), 6000):
        Q = P[i:i + 6000] * k
        d = np.sqrt(((Q[:, None] - (S * k)[None]) ** 2).sum(-1))
        o = np.argpartition(d, 1, axis=1)[:, :2]
        r = np.arange(len(Q))
        a, b = d[r, o[:, 0]], d[r, o[:, 1]]
        sw = a > b
        j = np.where(sw, o[:, 1], o[:, 0])
        a, b = np.minimum(a, b), np.maximum(a, b)
        out[i:i + 6000] = np.clip(((P[i:i + 6000] - S[j]) * G[j]).sum(1), -amp[1] * 1.6, amp[1] * 1.6) + O[j] - amp[1] * 1.1 * np.exp(-((b - a) / (joint * (a + b) + 2)) ** 2)
    return P + N * out[:, None]


def gros(o, c, dim, cap, seed, penche=0.0, cuts=20, up=.35):
    g = np.random.default_rng(seed)
    q = ico(5 if max(dim) > 150 else 4, M["roche"], "bloc")
    P = getV(q)
    P = P * (1 + .10 * fbm(P * 1.4 + seed % 97, 2, seed))[:, None]
    P = chiseled(P, g, cuts, .56, .92, .02, up)
    P /= np.abs(P).max(0)
    u = P / (np.linalg.norm(P, axis=1)[:, None] + 1e-6)
    P = P + u * (fbm(P * 3 + seed % 31, 4, seed) * .045 - np.clip(fbm(P * (3.5, 3.5, 1.1) + 9, 3, seed + 9, ridged=True) - .60, 0, 1) * .16)[:, None]
    setV(q, P * np.array(dim) * .5)
    set_col(q, "tint", np.full(len(P), g.uniform(.05, .95), np.float32))
    o.append(place(q, c, (g.normal() * 5, penche + g.normal() * 4, cap + g.normal() * 14)))


def pointe(o, c, r0, lg, seed, bas=True):
    """Stalactite (bas) ou stalagmite : cone de roche a bourrelets, tordu, casse au bout une fois sur trois."""
    g = np.random.default_rng(seed)
    n, seg = int(max(16, lg / 5)), int(max(14, r0 * 1.1))
    t = np.linspace(0, 1, n)
    fin = .72 if g.random() < .33 else 1.0
    R = r0 * ((1 - t * fin) ** 1.25 + .05) * (1 + .10 * np.sin(t * lg / 9 + seed)) + 6 * np.exp(-t * 9)
    a = np.arange(seg) / seg * 2 * math.pi
    A, T = np.meshgrid(a, t)
    RR = R[:, None] * (1 + .16 * np.cos(A * 3 + T * 5 + seed) + .10 * np.cos(A * 7 - T * 3 + seed * 2))
    s = -1 if bas else 1
    P = np.stack([np.cos(A) * RR + 10 * np.sin(T * 2.4 + seed) * T, np.sin(A) * RR + 10 * np.cos(T * 2.1 + seed) * T, s * T * lg - s * 14], -1).reshape(-1, 3)
    P += (fbm(P / 13 + seed, 4, seed) * r0 * .16)[:, None] * np.stack([np.cos(A).ravel(), np.sin(A).ravel(), 0 * A.ravel()], 1)
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)] + [tuple(range((n - 1) * seg, n * seg))]
    if bas:
        F = [tuple(reversed(f)) for f in F]
    q = mesh("pointe", P, F, M["roche"])
    set_col(q, "tint", np.full(len(P), g.uniform(.2, .9), np.float32))
    o.append(place(q, c, (g.normal() * 4, g.normal() * 4, 0)))


def voute(k):
    """Un tiers de la grotte (0 ouest, 1 fond, 2 est) : coque de roche continue, du pied des parois jusqu'au toit en surplomb."""
    reset()
    mats()
    g = np.random.default_rng(900 + k)
    a, b = LG[-1] * k / 3 - (0 if k == 0 else 30), LG[-1] * (k + 1) / 3 + (0 if k == 2 else 30)
    nu, nv = int((b - a) / 5.6), 300
    d = np.linspace(a, b, nu)
    p, n = bord(d)
    ov, h = gabarit(d)
    V = np.zeros((nu, nv, 3))
    for i in range(nu):
        S = spline(np.array([(q[0], q[1], 0.0) for q in coupe(ov[i], h[i])]), nv)
        V[i, :, :2] = p[i] + n[i] * S[:, :1]
        V[i, :, 2] = S[:, 1]
    P = V.reshape(-1, 3)
    I, J = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij")
    q = (I * nv + J).ravel()
    F = np.stack([q, q + 1, q + nv + 1, q + nv], 1)
    o = mesh("coque", P, F.tolist(), M["roche"])
    # la face visible depuis l'interieur doit regarder l'interieur
    if (getN(o)[int(nu / 2) * nv + 40, :2] * n[int(nu / 2)]).sum() < 0:
        o.data.flip_normals()
    N = getN(o)
    # memes graines partout : les trois tiers se raccordent sans couture
    P = facettes_monde(P, N)
    P = P + N * (fbm(P / 60, 4, 5) * 11 + fbm(P / 17, 3, 6) * 3.2)[:, None]
    setV(o, P)
    set_col(o, "tint", np.clip(.5 + .9 * fbm(P / 210, 3, 12), 0, 1).astype(np.float32))
    obs = [o]
    x = a
    s = 0
    while x < b:                                             # blocs eboules au pied, jamais dans le passage
        w = g.uniform(70, 150)
        c, m = (v[0] for v in bord([x + w / 2]))
        s += 1
        if g.random() < .80:
            q = c - m * g.uniform(4, 34)
            gros(obs, (q[0], q[1], g.uniform(8, 40)), (g.uniform(80, 125), w * 1.15, g.uniform(110, 230)), math.degrees(math.atan2(m[1], m[0])), 40 * k + s, 5)
        if g.random() < .55:
            q = c + m * g.uniform(8, 34)
            pointe(obs, (q[0] + g.normal() * 20, q[1] + g.normal() * 20, -6), g.uniform(12, 22), g.uniform(46, 130), 300 + 40 * k + s, False)
        x += w * g.uniform(.95, 1.35)
    x = a + 40
    while x < b:                                             # gros blocs sur la levre : la silhouette de l'arche
        w = g.uniform(120, 230)
        c, m = (v[0] for v in bord([x + w / 2]))
        (o1,), (h1,) = gabarit([x + w / 2])
        s += 1
        q = c + m * (o1 - g.uniform(10, 60))
        gros(obs, (q[0], q[1], h1 + g.uniform(30, 80)), (g.uniform(110, 170), w * 1.05, g.uniform(90, 150)), math.degrees(math.atan2(m[1], m[0])), 600 + 40 * k + s, 8, 18)
        if g.random() < .7:                                  # et sur le dos, pour casser la grande courbe
            q = c - m * g.uniform(60, 300)
            gros(obs, (q[0], q[1], h1 * .86 + g.uniform(60, 130)), (g.uniform(170, 270), w * 1.5, g.uniform(150, 260)), math.degrees(math.atan2(m[1], m[0])), 800 + 40 * k + s, -8, 18)
        x += w * g.uniform(.95, 1.5)

    def racine(d0, z0, reach, fat, seed):
        """Racine qui creve la roche, longe la levre et retombe dans le vide."""
        r = np.random.default_rng(seed)
        (c,), (m,) = bord([d0])
        (o1,), (h1,) = gabarit([d0])
        t = np.array([-m[1], m[0]]) * r.uniform(-90, 90)
        K = [(-260, h1 * .8 + 120), (-60, h1 + 196), (o1 * .6, h1 + 150), (o1 + 26, h1 + 60), (o1 + 34 + reach * .4, h1 - 90), (o1 + reach, h1 * z0)]
        S = spline([(c[0] + m[0] * u + t[0] * i / 5, c[1] + m[1] * u + t[1] * i / 5, v) for i, (u, v) in enumerate(K)], 60)
        f = np.linspace(0, 1, 60)
        S = S + np.stack([fbm(np.stack([f * 7, f * 0 + seed + j * 9, f * 0], 1), 2, seed + j) for j in range(3)], 1) * 24
        obs.append(tronc(S, fat * (1 - f) ** .8 + 2.5, 0, seed, M["racine"]))
    for i in range(4 if k == 1 else 3):
        racine(a + (b - a) * (i + .5) / (4 if k == 1 else 3) + g.uniform(-60, 60), g.uniform(.35, .62), g.uniform(-10, 40), g.uniform(20, 34), 70 + i + 10 * k)
    if k != 1:                                               # deux grands crochets de bois encadrent l'entree
        for i, e in enumerate((70, 250)):
            (c,), (m,) = bord([e if k == 0 else LG[-1] - e])
            K = [(-190, -60), (-170, 180), (-90, 400 - 60 * i), (60, 470 - 80 * i), (190 - 40 * i, 390 - 60 * i), (215 - 50 * i, 285 - 50 * i), (150 - 40 * i, 250 - 40 * i)]
            S = spline([(c[0] + m[0] * u, c[1] + m[1] * u + 14 * j * (1 - 2 * i), v) for j, (u, v) in enumerate(K)], 90)
            obs.append(tronc(S, (50 - 12 * i) * (1 - np.linspace(0, 1, 90)) ** .7 + 4, 0, 95 + i + 7 * k, M["racine"]))
    finish(obs, "SM_Grotte%d" % k, 4096, -88, ((-720, 0, 740)[k], (0, 520, 0)[k], 260), 2300, az=-90, el=48)


def facettes_monde(P, N):
    """Facettes calees sur des graines fixes reparties dans tout le volume, identiques pour chaque tiers."""
    out = np.zeros(len(P))
    for taille, pente, creux, seed in ((165, .30, 30, 21), (62, .26, 9, 22)):
        g = np.random.default_rng(seed)
        lo, hi = np.array((-1500, -900, -500)), np.array((1500, 1400, 1400))
        n = ((hi - lo) / taille / (1, 1, 1.7)).astype(int) + 1
        G = g.normal(size=(*n, 3)) * pente
        O = g.uniform(-1, 1, n) * creux
        Jt = g.uniform(.12, .88, (*n, 3))
        C = np.array((taille, taille, taille * 1.7))         # pans plus hauts que larges
        q = (P - lo) / C
        i0 = np.floor(q).astype(int)
        b1, b2 = np.full(len(P), 1e9), np.full(len(P), 1e9)
        val = np.zeros(len(P))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    i = np.clip(i0 + (dx, dy, dz), 0, n - 1)
                    s = i + Jt[i[:, 0], i[:, 1], i[:, 2]]
                    e = np.sqrt(((q - s) ** 2).sum(1))
                    v = np.clip((((q - s) * C) * G[i[:, 0], i[:, 1], i[:, 2]]).sum(1), -creux * 1.7, creux * 1.7) + O[i[:, 0], i[:, 1], i[:, 2]]
                    m = e < b1
                    b2 = np.where(m, b1, np.minimum(b2, e))
                    val = np.where(m, v, val)
                    b1 = np.where(m, e, b1)
        out += val - creux * .95 * np.exp(-((b2 - b1) / .075) ** 2)
    return P + N * out[:, None]


def stalactites():
    """Dents de pierre pendues sous la voute et a sa levre, avec quelques vieux fils gris de poussiere."""
    reset()
    mats()
    g = np.random.default_rng(77)
    o, pts = [], []
    for i in range(400):
        d = g.uniform(LG[-1] * .16, LG[-1] * .84)
        (c,), (m,) = bord([d])
        (o1,), (h1,) = gabarit([d])
        f = g.uniform(.30, 1.0) ** .6
        S = spline(np.array([(q[0], q[1], 0.0) for q in coupe(o1, h1)]), 120)
        j = int(np.argmin(np.abs(S[:66, 0] - o1 * f) + (np.arange(66) < 24) * 1e3))
        p = np.array((*(c + m * S[j, 0]), S[j, 1]))
        if o1 < 110 or any(np.hypot(*(p - q)[:2]) < 62 for q, _ in pts):
            continue
        lg = g.uniform(60, 130) + 150 * (g.random() < .30) * f
        pts.append((p, lg))
        pointe(o, p + (0, 0, 16), 15 + lg * .13 * g.uniform(.8, 1.2), lg, 500 + i)
        if len(pts) >= 40:
            break
    log("stalactites", len(pts))
    for i in range(16):                                      # fils casses entre deux pointes voisines
        p, l = pts[int(g.integers(len(pts)))]
        v = sorted(pts, key=lambda q: np.linalg.norm(q[0] - p))[1 + int(g.integers(3))]
        for u in range(3):
            A, B = p - (0, 0, l * g.uniform(.15, .8)), v[0] - (0, 0, v[1] * g.uniform(.15, .8))
            o.append(tube(spline([A, (A + B) / 2 - (0, 0, g.uniform(14, 60)), B], 14), np.linspace(.9, .5, 14), 5, M["soie"]))
    finish(o, "SM_Stalactites", 4096, -400, (0, 420, 520), 1700, az=-90, el=18)


# ------------------------------------------------------------------ Marches enterrees
def marchesales(vs=range(4)):
    """Marches de la jungle, 100 de large (Y), 62 de profond, dessus vers z=0 : fendues, de travers, mangees de mousse et de terre."""
    for v in vs:
        reset()
        mats()
        r = np.random.default_rng(410 + v)
        m = M["sale"]
        if v == 0:                                           # usee en creux au milieu
            o = [place(block(64, 100, 34, 510, m, 15, 1.25), (0, 0, -34))]
            P = getV(o[0])
            P[:, 2] -= 4.5 * np.exp(-(P[:, 1] / 30) ** 2) * sstep(-20, 0, P[:, 2])
            setV(o[0], P)
        elif v == 1:                                         # fendue en deux, les moities ont bascule
            o = [place(block(62, 57, 34, 511, m, 13, 1.35), (-2, -22, -35), (2, -4, 3)), place(block(60, 42, 32, 512, m, 13, 1.45), (3, 29, -38), (-6, 3, -6))]
        elif v == 2:                                         # coin arrache, gravats
            o = [place(block(64, 74, 34, 513, m, 14, 1.4), (0, -13, -34), (2, 2, -2)), place(block(40, 26, 26, 514, m, 9, 1.6), (8, 38, -33), (10, -9, 14))]
        else:                                                # trois morceaux inegaux, a demi avales
            o = [place(block(60, 40, 30, 515, m, 12, 1.4), (-3, -30, -32), (3, 4, 5)), place(block(54, 30, 30, 516, m, 11, 1.5), (4, 6, -37), (-4, -6, -7)), place(block(56, 29, 28, 517, m, 11, 1.5), (-3, 36, -33), (6, 3, 4))]
        for i in range(5):
            z = r.uniform(.25, .75)
            o.append(place(rock(540 + i + v * 9, (26 * z, 24 * z, 18 * z), 14, 3, .5, .9, .03, .06, m), (r.uniform(24, 42), r.uniform(-46, 46), -20 + 4 * z), tuple(r.uniform(-30, 30, 3))))
        finish(o, "SM_MarcheS%d" % v, 1024, -60, (0, 0, -10), 240, az=-30, el=42)


def terreau(vs=range(3)):
    """Coulees de terre qui recouvrent les marches : langue bosselee de 200 sur 130, cailloux, racines et feuilles."""
    for v in vs:
        reset()
        mats()
        r = np.random.default_rng(440 + v)
        n = 120
        a, t = np.meshgrid(np.arange(n) / n * 2 * math.pi, np.linspace(0, 1, 46), indexing="ij")
        c = np.stack([np.cos(a), np.sin(a)], -1)
        B = 1 + .55 * fbm(np.stack([c[..., 0].ravel() * 1.5 + v * 5, c[..., 1].ravel() * 1.5, a.ravel() * 0], 1), 4, 30 + v).reshape(a.shape)
        x, y = c[..., 0] * t * B * 96, c[..., 1] * t * B * 64
        q = np.stack([x.ravel() / 34, y.ravel() / 34, 0 * x.ravel()], 1)
        z = 17 * (1 - t ** 2.2) * (1 + .5 * fbm(q, 3, 50 + v).reshape(t.shape)) + 5.5 * fbm(q * 3.1, 3, 52 + v).reshape(t.shape) * (1 - t ** 4) - 15 * t ** 3 + 1
        P = np.stack([x, y, z], -1).reshape(-1, 3)
        F = [(i * 46 + j, i * 46 + j + 1, ((i + 1) % n) * 46 + j + 1, ((i + 1) % n) * 46 + j) for i in range(n) for j in range(45)]
        o = [mesh("terre", P, [tuple(reversed(f)) for f in F], M["terre"])]
        if getN(o[0])[20 * 46 + 12, 2] < 0:
            o[0].data.flip_normals()
        set_col(o[0], "tint", np.clip(.5 + fbm(P / 26, 3, 9 + v), 0, 1).astype(np.float32))
        haut = lambda x_, y_: float(P[np.argmin((P[:, 0] - x_) ** 2 + (P[:, 1] - y_) ** 2), 2])
        for i in range(15):
            u, w, k = r.uniform(-86, 86), r.uniform(-52, 52), r.uniform(.22, .70) * (1.5 if i < 2 else 1)
            o.append(place(rock(560 + i + v * 20, (26 * k, 23 * k, 16 * k), 14, 3, .5, .9, .03, .06, M[("sale", "sale", "sd")[i % 3]]), (u, w, haut(u, w) + 1.5 * k), tuple(r.uniform(-25, 25, 3))))
        for i in range(3):
            u, w, l = r.uniform(-40, 40), r.uniform(-30, 30), r.uniform(50, 90)
            b = r.uniform(0, 6.28)
            K = [(u + math.cos(b) * l * s, w + math.sin(b) * l * s + 9 * math.sin(s * 6 + i), max(haut(u + math.cos(b) * l * s, w + math.sin(b) * l * s), -2) + (5 if abs(s) < .5 else -6)) for s in (-.8, -.4, 0, .4, .8)]
            o.append(tronc(spline(K, 26), np.linspace(r.uniform(3.4, 5.4), 1.2, 26), 0, 80 + i + v * 5, M["racine"]))
        finish(o, "SM_Terreau%d" % v, 1024, -13, (0, 0, 0), 420, az=-40, el=42)


# ------------------------------------------------------------------ Barriere du gouffre
def barriere(vs=range(2)):
    """Barriere continue, 200 le long de Y : socle de pierre profond, borne a chaque bout, fer forge ; face jouable +X. 1 : reparee avec des planches."""
    for v in vs:
        reset()
        mats()
        r = np.random.default_rng(460 + v)
        o = []
        for i in range(3):                                   # socle : descend loin pour rester ferme sur les pentes
            w = (76, 58, 66)[i]
            y = (-62, 5, 67)[i]
            o.append(place(block(40, w + .6, 124, 620 + i + v * 9, M["sd"], 11, 1.3), (r.normal() * 1.4, y, -112), (0, 0, r.normal() * 1.2)))
            o.append(place(block(50, w + .8, 13, 630 + i + v * 9, M["mid"], 9, 1.7), (r.normal() * 1.6, y, 10), (r.normal() * 1.2, r.normal() * 1.2, r.normal())))
        o += [place(block(46, 42, 120, 640 + v, M["mid"], 11, 1.4), (0, -100, -10)), place(block(58, 54, 13, 641 + v, M["st"], 9, 1.5), (0, -100, 110)), place(rock(642 + v, (34, 34, 30), 16, 4, .55, .92, .02, .03, M["mid"]), (0, -100, 132), (0, 0, 30))]
        for z, e in ((42, 3.0), (104, 3.0)):
            o.append(tube(spline([(0, -100, z), (r.normal() * 2, -40, z + r.normal() * 2.5), (r.normal() * 3, 30, z + r.normal() * 3), (0, 100, z)], 40), [e] * 40, 9, M["rust"]))
        for i in range(1, 13):
            y = -92 + i * 15.2
            if v and i in (6, 7):
                continue
            h = 128 + 10 * math.sin(i * 1.05) + r.normal() * 3
            x, q = r.normal() * 1.6, r.normal() * 2.2
            o.append(tube(spline([(0, y, 18), (x, y, 66), (x * 2, y + q, h)], 16), [2.3] * 16, 8, M["rust"]))
            o.append(place(lathe([(.01, -3), (2.8, 0), (6.4, 8), (3.4, 14), (.01, 31)], 4, M["rust"], smooth=False), (x * 2, y + q, h), (r.normal() * 5, r.normal() * 5, 45), (.6, 1, 1)))
            if i % 3 == 1:
                o.append(place(lathe([(.01, -5), (4.6, -3), (5.4, 0), (4.6, 3), (.01, 5)], 10, M["bronze"]), (x, y, 73)))
        if v:                                                # trou bouche a la hate : planches clouees et chaine
            for i, (z, a) in enumerate(((46, 7), (72, -11), (98, 4))):
                p = [H.planche(96 - i * 8, 17, 5, 70 + i, casse=i == 1)]
                P = np.concatenate([getV(q) for q in p])
                c, s = (P.min(0) + P.max(0)) / 2, P.max(0) - P.min(0)
                rt = (0, 0, 90) if s[0] > max(s[1], s[2]) else ((90, 0, 0) if s[2] > s[1] else (0, 0, 0))      # la longueur part le long de Y
                for q in p:
                    setV(q, getV(q) - c)
                    place(q, (0, 0, 0), rt)
                Q_ = np.concatenate([getV(q) for q in p])
                if np.ptp(Q_[:, 2]) < np.ptp(Q_[:, 0]):      # posee sur la tranche
                    for q in p:
                        place(q, (0, 0, 0), (0, 90, 0))
                o += [place(q, (6 + i * 1.5, 6 + i * 3, z), (a, 0, 0)) for q in p]
            o += H.chaine((8, -40, 118), (8, 52, 112), 3.0, "rust", .16)
        for i in range(2 + v * 2):                           # racines mortes prises dans les barreaux
            y0, y1 = r.uniform(-80, 0), r.uniform(10, 90)
            K = [(-14, y0, -8), (9, y0 + 12, 34 + 12 * i), (-8, (y0 + y1) / 2, 70 + 9 * i), (10, y1 - 10, 60 + 14 * i), (4, y1, 112 + 8 * i)]
            o.append(tronc(spline(K, 44), np.linspace(r.uniform(4, 6.4), 1.1, 44), 0, 90 + i + v * 5, M["racine"]))
        finish(o, "SM_Barriere%d" % v, 2048, -106, (0, 0, 60), 560, az=-22, el=26)


def ossuaire():
    """Restes des proies de l'araignee : cranes, cotes, longs os, un heaume creve."""
    reset()
    mats()
    r = np.random.default_rng(481)
    o = [H.crane((0, -6, 13), 1.35, (18, 6, 30), False, 1), H.crane((-34, 22, 10), 1.25, (-26, 60, -40), False, 2), H.crane((44, 18, 14), 1.5, (8, -10, 150), True, 3), H.crane((22, -44, 9), 1.2, (70, 10, 80), False, 4)]
    for i in range(18):                                      # longs os
        a, d, l = r.uniform(0, 6.28), 74 * math.sqrt(r.uniform(.05, 1)), r.uniform(26, 52)
        b = r.uniform(0, 6.28)
        c = np.array((math.cos(a) * d, math.sin(a) * d * .8, 3 + r.uniform(0, 5)))
        e = np.array((math.cos(b), math.sin(b), r.uniform(-.12, .12))) * l / 2
        o.append(tube(spline([c - e, c + (0, 0, 1.5), c + e], 15), np.interp(np.linspace(0, 1, 15), [0, .10, .25, .75, .90, 1], [2.6, 4.4, 2.2, 2.1, 4.2, 2.4]), 10, M["bone"] if "bone" in M else U.M["bone"]))
    for i in range(9):                                       # cage thoracique a demi enfouie
        t = np.linspace(-.2, 1.9, 16)
        w = 30 - abs(i - 4) * 2.6
        o.append(tube(np.stack([-62 + i * 9 + 3 * np.sin(t), 52 + np.cos(t) * w, np.sin(t) * w * 1.05 - 3], 1), np.linspace(2.4, 1.1, 16), 8, U.M["bone"]))
    o += [place(q, (70, -26, 6), (0, 62, 20)) for q in H.epee(74, 8, 9)]
    o += H.eboulis(10, 78, 5, 0, .1, (.25, .7))
    finish(o, "SM_Ossuaire", 2048, -9, (0, 0, 10), 420, az=-60, el=42)


if __name__ == "__main__":
    for w in sys.argv[sys.argv.index("--") + 1:]:
        if w.startswith("voute"):
            voute(int(w[5:]))
        elif w[-1].isdigit():
            globals()[w[:-1]]([int(w[-1])])
        else:
            globals()[w]()
    log("FINI")
