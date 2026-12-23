"""Decor de la foret maudite : murets, braseros, grilles, arbres en spirale, champignons, toiles, escaliers, autels,
statues-tours, Nexus, inhibiteurs et socles.   Avant = +X.

Lancer : blender -b --factory-startup -P Art/decor.py -- murs piliers grille tordus0 racines champis voile perron autel sanctuaire socles veilleur ruine nexus inhib
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import buildings as B
import units as U
import nature as N
import peintre
from blib import *
from buildings import M, banner, disc, finish, flag_cull, gem, gold_ring, horn, paving, ring, rune
from units import displace

SOMBRE = ((.012, .011, .022), (.052, .046, .080), (.150, .135, .195))
BRUN = ((.020, .012, .014), (.082, .055, .056), (.210, .155, .135))


def mats():
    peintre.GR["arete"] = 1.9                                 # trait clair des aretes, assez large pour se lire de loin
    B.mats()
    M["st"] = paint("pierre", (.088, .086, .122), (.205, .200, .258), (.375, .360, .410), .035, .82, tint=.75, edge=1.3, cavity=.92, ao=18, bump=.45, moss=.10, bump_scale=.18)
    M["sd"] = paint("pierre_sombre", (.038, .038, .064), (.095, .092, .140), (.190, .182, .235), .035, .8, tint=.7, edge=1.3, cavity=.92, ao=18, bump=.45, moss=.22, bump_scale=.18)
    M["bronze"] = paint("bronze", (.075, .040, .022), (.210, .125, .068), (.430, .290, .165), .06, .48, .7, edge=1.4, cavity=.9, ao=9, bump=.3, bump_scale=.35, cool=.2)
    M["rust"] = paint("rouille", (.030, .018, .016), (.095, .052, .036), (.210, .120, .075), .07, .7, .5, edge=1.4, cavity=.8, ao=7, bump=.5, bump_scale=.5)
    M["void"] = paint("ombre", (.004, .004, .008), (.008, .008, .014), (.014, .013, .022), .05, .9, edge=.2, ao=6)
    M["mid"] = paint("pierre_moyenne", (.066, .065, .098), (.155, .150, .205), (.300, .288, .340), .035, .81, tint=.75, edge=1.3, cavity=.92, ao=18, bump=.45, moss=.16, bump_scale=.18)
    M["root"] = paint("racine_mur", *BRUN, .05, .8, tint=.6, edge=1.2, cavity=.9, ao=10, bump=.5, bump_scale=.4)
    U.M.update(M)


def blob(c, r, mat, rt=(0, 0, 0), sub=4):
    return U.blob(c, r, mat, rt, sub)


def flat(pieces, R, a0, z):
    """Couche a plat, sur un cercle de rayon R, des pieces modelisees debout sur ce cercle a l'angle 0."""
    for q in pieces:
        P = getV(q)
        u, v = np.arctan2(P[:, 1], P[:, 0]), P[:, 2]
        d = np.hypot(P[:, 0], P[:, 1]) - R
        setV(q, np.stack([np.cos(a0 + u) * (R + v), np.sin(a0 + u) * (R + v), z + d], 1))
        q.data.flip_normals()
    return pieces


def flames(c, r, h, mat, n=9, seed=0):
    g = np.random.default_rng(seed)
    o = [blob((c[0], c[1], c[2] + r * .5), (r * .8, r * .8, r * .8), mat, sub=3)]
    for i in range(n):
        a = i * 2 * math.pi / n + g.normal() * .2
        k, s = math.cos(a), math.sin(a)
        H = h * g.uniform(.65, 1.15)
        o.append(tube(spline([(c[0] + k * r * .5, c[1] + s * r * .5, c[2]), (c[0] + k * r, c[1] + s * r, c[2] + H * .35), (c[0] + k * r * .6 + g.normal() * 2, c[1] + s * r * .6, c[2] + H * .7), (c[0] + g.normal() * r * .3, c[1] + g.normal() * r * .3, c[2] + H)], 14), np.linspace(1, 0, 14) ** .8 * r * .42 + .2, 8, M[mat]))
    return o


# ------------------------------------------------------------------ Murets
def murs():
    """Parapet de pierre : 200 le long de Y, haut de 76, face jouable +X. Deux variantes dont une ebrechee."""
    for v in range(2):
        reset()
        mats()
        r = np.random.default_rng(30 + v)
        o = []
        for i in range(2):
            o.append(place(block(58, 101, 26, 10 + i + v * 9, M["sd"], 9, 1.4), (r.normal() * 1.2, -50 + i * 100, -12)))
        for i in range(3):
            o.append(place(block(36, 67, 44, 20 + i + v * 9, M["sd"], 9, 1.0), (-1, -66.5 + i * 66.5, 13)))
        for i in range(4):                                   # pilastres et arcatures
            y = -75 + i * 50
            o.append(place(block(9, 12, 40, 40 + i + v * 9, M["st"], 6, 1.0), (19, y, 14)))
            if v == 0 or i != 2:
                o.append(place(block(8, 26, 7, 50 + i, M["bronze"], 5, .6), (18.5, y + 25 if i < 3 else y - 175, 46)))
        for i in range(10):                                  # denticules
            o.append(place(block(7, 9, 8, 60 + i, M["st"], 3, .8), (22, -90 + i * 20, 52)))
        for i in range(2 if v == 0 else 3):
            w = 101 if v == 0 else 66
            if v == 1 and i == 1:                            # dalle cassee, basculee
                o.append(place(block(52, 44, 15, 75, M["st"], 9, 2.6), (24, 6, 38), (12, 38, 14)))
                for u in range(8):
                    z = r.uniform(.35, 1.0)
                    o.append(place(rock(700 + u, (26 * z, 24 * z, 18 * z), 14, 3, .5, .9, .03, .05, M[("st", "mid", "sd")[u % 3]]), (r.uniform(34, 70), r.uniform(-56, 56), -6 + 3 * z), tuple(r.uniform(-30, 30, 3))))
                continue
            o.append(place(block(62, w, 16, 70 + i + v * 9, M["st"], 10, 1.3), (r.normal() * 1.2, -100 + w / 2 + i * w, 58)))
        o.append(place(block(10, 200 if v == 0 else 90, 4, 90, M["bronze"], 8, .4), (24, 0 if v == 0 else -50, 74)))
        if v:
            for i in range(5):
                s = r.uniform(.5, 1)
                o.append(place(block(22 * s, 28 * s, 18 * s, 95 + i, M["st"], 6, 2.0), (r.uniform(34, 62), r.uniform(-60, 60), -4), tuple(r.uniform(-25, 25, 3))))
        finish(o, "SM_Mur%d" % v, 1024, -13, (0, 0, 40), 460, az=-25, el=35)


def piliers():
    """Pilier a vasque : flamme orange (F) ou flamme d'equipe (T)."""
    for v, fire in (("F", "fire"), ("T", "glow")):
        reset()
        mats()
        o = [place(block(96, 96, 24, 1, M["sd"], 10, 1.4), (0, 0, -12)), place(block(74, 74, 66, 2, M["sd"], 11, 1.2), (0, 0, 11)), place(block(98, 98, 17, 3, M["st"], 11, 1.3), (0, 0, 76)), place(block(76, 76, 10, 4, M["st"], 9, 1.0), (0, 0, 92))]
        for s in range(4):
            a = s * 90
            o.append(place(block(6, 40, 40, 5 + s, M["st"], 7, .8), (math.cos(math.radians(a)) * 37, math.sin(math.radians(a)) * 37, 24), (0, 0, a)))
            t = lathe([(.01, 0), (13, 0), (.01, 5)], 4, M["bronze" if v == "F" else "glow"], smooth=False)
            o.append(place(t, (math.cos(math.radians(a)) * 40, math.sin(math.radians(a)) * 40, 44), (0, 90, a)))
        o += gold_ring(0, 0, 0, 0)[:0] if False else []
        o += [lathe([(.01, 100), (24, 100), (18, 106), (17, 112), (33, 122), (38, 132), (35, 134), (28, 126), (.01, 124)], 36, M["bronze"])]
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            c, s = math.cos(a), math.sin(a)
            o += horn([(c * 26, s * 26, 116), (c * 46, s * 46, 128), (c * 48, s * 48, 150), (c * 34, s * 34, 172)], 7, 1, M["gold" if v == "F" else "iron"], 24, 0, 12)
        for k in range(9):                                   # braises ; la flamme animee est posee par Unreal (SM_Flamme)
            a, q = k * 2.4, 6 + 2.6 * k
            o.append(place(rock(70 + k, (15, 13, 10), 14, 2, .5, .9, .03, .05, M["sd"]), (math.cos(a) * q, math.sin(a) * q, 127 + (9 - k) * .7), (k * 40, k * 25, k * 70)))
        o.append(place(lathe([(.01, 0), (27, 0), (20, 5), (.01, 7)], 24, M[fire]), (0, 0, 121)))
        finish(o, "SM_Pilier" + v, 1024, -13, (0, 0, 80), 560, az=-30, el=30)


def grille():
    """Grille de fer forge tordue, 200 le long de Y."""
    reset()
    mats()
    r = np.random.default_rng(3)
    o = [U.limb([(0, -100, -14), (2, -99, 60), (-1, -101, 128)], [4.4, 3.8, 3.4], "rust", 10, 14, .6), place(blob((0, 0, 0), 6.4, "rust", sub=3), (-1, -101, 132))]
    for z in (30, 96):
        o.append(tube(spline([(0, -100, z), (r.normal() * 3, -40, z + r.normal() * 4), (r.normal() * 4, 30, z + r.normal() * 4), (0, 100, z)], 30), [2.2] * 30, 8, M["rust"]))
    for i in range(1, 10):
        y = -100 + i * 20
        h = r.uniform(108, 128)
        x = r.normal() * 3
        o.append(tube(spline([(0, y, 4), (x * .4, y, 50), (x, y + r.normal() * 2.5, h)], 12), [1.7] * 12, 7, M["rust"]))
        o.append(place(lathe([(.01, -2), (2.2, 0), (5.2, 6), (.01, 24)], 4, M["rust"], smooth=False), (x, y, h), (r.normal() * 5, r.normal() * 5, 45), (.55, 1, 1)))
    for i in range(4):                                       # volutes
        y0, s = -76 + i * 50, (-1) ** i
        t = np.linspace(0, 9.5, 40)
        R = 15 * np.exp(-t * .17)
        o.append(tube(np.stack([np.zeros(40), y0 + np.cos(t) * R * s, 63 + np.sin(t) * R], 1), np.linspace(1.9, 1.0, 40), 7, M["rust"]))
    finish(o, "SM_Grille", 1024, -99, (0, 0, 65), 520, az=-20, el=22)


# ------------------------------------------------------------------ Arbres en spirale
def crook(base, az, h, lean, R, turns, z0=-26, wob=14, seed=0, n=120):
    """Chemin qui monte en se tordant puis s'enroule en crosse dans le plan vertical d'azimut az."""
    r = np.random.default_rng(seed)
    c, s = math.cos(az), math.sin(az)
    P = [(0, 0, z0), (lean * .30 + r.normal() * wob, r.normal() * wob, h * .30), (lean * .25 + r.normal() * wob, r.normal() * wob, h * .62), (lean, 0, h)]
    m = max(8, int(turns * 12))
    for i in range(1, m + 1):
        f = i / m
        q = math.pi - f * turns * 2 * math.pi
        k = R * (1 - f * .84)
        P.append((lean + R + math.cos(q) * k, wob * 1.3 * f * math.sin(seed + 1), h + math.sin(q) * k))
    S = spline(P, n)
    return np.stack([base[0] + S[:, 0] * c - S[:, 1] * s, base[1] + S[:, 0] * s + S[:, 1] * c, base[2] + S[:, 2]], 1)


def tronc(path, rad, twist, seed, mat):
    """Bois vivant : torons tresses, ecorce fendue en longues plaques, noeuds creux. Toute la matiere est sculptee."""
    P, R = np.asarray(path, float), np.asarray(rad, float)
    r = np.random.default_rng(seed)
    lg = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    pas = float(np.clip(R.max() * .062, 1.5, 3.8))
    n, seg = int(np.clip(lg / pas / 1.5, 10, 420)), int(np.clip(2 * math.pi * R.max() / pas, 12, 150))
    P = spline(P[np.unique(np.linspace(0, len(P) - 1, min(len(P), 46)).astype(int))], n)
    R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    A = np.cross(T[0], (1.0, 0, 0) if abs(T[0][0]) < .9 else (0, 1.0, 0))
    NN = np.zeros_like(P)
    for i in range(n):
        A = A - T[i] * np.dot(A, T[i])
        A /= np.linalg.norm(A) + 1e-9
        NN[i] = A
    BB = np.cross(T, NN)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    a = np.arange(seg) / seg * 2 * math.pi
    l, a = np.meshgrid(L, a, indexing="ij")
    RR = np.repeat(R[:, None], seg, 1)
    tk = .46 / max(R.mean(), 7.0)                                             # pente des torons : environ 25 degres
    tw = a + tk * l + .5 * np.sin(l * .010 + seed)
    nb = int(np.clip(round(R.max() / 8), 2, 6))
    s1 = np.abs(np.cos(tw * nb / 2 + .5 * np.sin(l * .021 + seed * 1.7))) ** .50
    s2 = np.abs(np.cos((a + tk * .72 * l) * (nb * 2 + 1) / 2 + .8 * np.sin(l * .033 + seed))) ** .6
    q = np.stack([np.cos(tw), np.sin(tw)], -1) * (R.max() / 5.5)
    Q = np.concatenate([q, (l / 62 + seed * 3.7)[..., None]], -1).reshape(-1, 3)
    f = fbm(Q, 4, seed, ridged=True).reshape(l.shape)                       # longues fentes
    g = fbm(Q * (2.6, 2.6, 5) + 9, 3, seed + 4).reshape(l.shape)
    K = RR * (.64 + .43 * s1 + .08 * s2) + np.minimum(RR * .17, 4.2) * (np.clip(.52 - f, -.40, .45) * 1.6 + g * .22)
    if R.max() > 13:                                                        # noeuds : bourrelet et trou
        for _ in range(int(lg / 95) + 1):
            a0, l0, w = r.uniform(0, 6.28), r.uniform(.08, .8) * lg, r.uniform(.30, .46)
            rk = np.interp(l0, L, R)
            d = np.sqrt((np.angle(np.exp(1j * (a - a0))) / w) ** 2 + ((l - l0) / (rk * w * 1.35)) ** 2)
            K += rk * (.13 * np.exp(-((d - .85) / .36) ** 2) - .30 * np.exp(-(d / .55) ** 2))
    V = P[:, None] + (NN[:, None] * np.cos(a)[..., None] + BB[:, None] * np.sin(a)[..., None]) * K[..., None]
    i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing="ij")
    j2 = (j + 1) % seg
    F = np.stack([i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j], -1).reshape(-1, 4).tolist() + [tuple(range((n - 1) * seg, n * seg))]
    o = mesh("tronc", V.reshape(-1, 3), F, mat)
    set_col(o, "tint", np.clip(.10 + .42 * s1 + .16 * s2 + .5 * np.clip(.62 - f, 0, .6) + .3 * g, 0, 1).reshape(-1).astype(np.float32))
    return o


def bois(nm, parts, H, glow=(), dist=1300, moss=.5, tint=(.050, .085, .080)):
    """parts = [(chemin, rayons, cotes, torsion, graine, ecorce)]. Ecorce sculptee puis passee au peintre."""
    mt = {}
    o = []
    for S, R, seg, tw, sd, bk in parts:
        if bk not in mt:
            mt[bk] = paint("ecorce%d" % len(mt), *[tuple(np.array(c) * k) for c, k in zip(bk, (1.0, 1.35, 1.7))], .045, .82, tint=.9, moss=moss, edge=1.5, bump=.55, bump_scale=.30, ao=17, cavity=1.0, height=(-20, 60))
        o.append(tronc(S, R, tw, sd, mt[bk]))
    finish(o, nm, 2048, -24, (0, 0, H * .5), dist, touche=5.0, az=-90, el=42)


def mort():
    """Arbre mort : le squelette vient de l'atelier vegetal, la matiere est sculptee ici."""
    pris = []
    vrai = N.trunk

    def note(path, rad, seg, twist, seed, *a, **k):
        pris.append((np.array(path), np.array(rad), seg, twist, seed, BRUN))
        return vrai(path, rad, 6, twist, seed, *a, **k)
    N.trunk, N.export, N.preview = note, lambda *a, **k: None, lambda *a, **k: None
    N.arbre("D")
    reset()
    bois("SM_TreeDead", pris, 330, dist=1500, moss=.45)

def epines(S, R, k0, k1, n, L, seed, bk):
    r = np.random.default_rng(seed)
    out = []
    T = np.gradient(S, axis=0)
    for i in np.linspace(k0, k1, n).astype(int):
        d = np.cross(T[i], r.normal(size=3))
        d /= np.linalg.norm(d) + 1e-6
        l = L * r.uniform(.6, 1.3)
        p = [S[i] + d * R[i] * .6, S[i] + d * (R[i] + l * .5) + T[i] / np.linalg.norm(T[i]) * l * .15, S[i] + d * (R[i] + l) + T[i] / np.linalg.norm(T[i]) * l * .5]
        out.append((spline(p, 10), np.linspace(R[i] * .22 + 1.2, .3, 10), 8, 0, seed + i, bk))
    return out


def tordus(kind):
    reset()
    cfg = [dict(seed=3, h=230, R=88, lean=70, rad=40, nb=4, bk=SOMBRE), dict(seed=9, h=300, R=70, lean=-60, rad=34, nb=5, bk=BRUN), dict(seed=14, h=150, R=115, lean=100, rad=46, nb=5, bk=SOMBRE), dict(seed=26, h=105, R=92, lean=-85, rad=54, nb=6, bk=BRUN)][kind]
    r = np.random.default_rng(cfg["seed"])
    h, rad, bk = cfg["h"], cfg["rad"], cfg["bk"]
    q0 = r.uniform(0, 6.28)
    parts = []
    if kind < 9:
        S = crook((0, 0, 0), q0, h, cfg["lean"], cfg["R"], 1.45, seed=cfg["seed"], n=170)
        u = np.linspace(0, 1, 170)
        Rr = rad * (1 - .86 * u ** 1.15) * (1 + .5 * np.exp(-u * 12))
        parts.append((S, Rr, 60, .018, cfg["seed"], bk))
        parts += epines(S, Rr, 60, 150, 9, 26, 40 + kind, bk)
    else:                                                    # vieille souche creuse, gueule ronde
        S = np.array([(0, 0, z) for z in (-20, 0, 25, 55, 85, 108, 116, 108, 80, 40)], float)
        S[:, 0] += np.linspace(0, 22, 10)
        parts.append((spline(S, 60), np.interp(np.linspace(0, 9, 60), range(10), [128, 108, 86, 78, 86, 106, 100, 88, 82, 78]), 90, .003, 5, bk))
        S = parts[0][0]
        Rr = parts[0][1]
    for i in range(cfg["nb"]):                               # crosses filles
        a = q0 + 1.1 + i * 6.283 / cfg["nb"] + r.normal() * .3
        if kind < 9:
            k = int(170 * r.uniform(.16, .46))
            b, br = S[k], Rr[k] * .55
        else:
            b, br = np.array([math.cos(a) * 88, math.sin(a) * 88, 10.0]), 20
        hh = r.uniform(60, 140)
        C = crook(b, a, hh, r.uniform(30, 80), r.uniform(30, 56), r.uniform(1.1, 1.6), 0, 9, cfg["seed"] + i, 90)
        cr = br * (1 - .88 * np.linspace(0, 1, 90) ** 1.1)
        parts.append((C, cr, 26, .03, cfg["seed"] + 20 + i, bk))
        parts += epines(C, cr, 30, 74, 4, 17, 60 + i, bk)
    for i in range(8):                                       # racines rampantes et enroulees
        a = q0 + i * 6.283 / 8 + r.normal() * .2
        c, s, L = math.cos(a), math.sin(a), rad * r.uniform(2.8, 4.8) if kind < 9 else r.uniform(150, 230)
        b0 = rad * .5 if kind < 9 else 80
        w = r.normal() * 30
        P = [(c * b0, s * b0, rad * 1.6 if kind < 9 else 50), (c * b0 * 2, s * b0 * 2, rad * .7 if kind < 9 else 26), (c * L * .7 - s * w, s * L * .7 + c * w, 14), (c * L - s * w * 2, s * L + c * w * 2, -16)]
        parts.append((spline(P, 50), rad * (.48 - .38 * np.linspace(0, 1, 50) ** .8) if kind < 9 else np.linspace(24, 4, 50), 24, .02, cfg["seed"] + 50 + i, bk))
    bois("SM_TreeT%d" % kind, parts, h, dist=1250 if kind != 2 else 1150)


def racines():
    for v in range(2):
        reset()
        r = np.random.default_rng(70 + v)
        parts = []
        bk = (SOMBRE, BRUN)[v]
        for i in range(6 + v):
            a = i * 6.283 / (6 + v) + r.normal() * .4
            b = (math.cos(a + 2) * 40, math.sin(a + 2) * 40, 0)
            C = crook(b, a, r.uniform(26, 70), r.uniform(20, 70), r.uniform(24, 46), r.uniform(1.0, 1.55), -24, 10, 80 + i + v * 10, 80)
            R = r.uniform(12, 20) * (1 - .86 * np.linspace(0, 1, 80) ** 1.1)
            parts.append((C, R, 22, .03, 90 + i, bk))
            parts += epines(C, R, 24, 66, 3, 13, 20 + i, bk)
        for i in range(6):                                   # arches de racines
            a, L = r.uniform(0, 6.28), r.uniform(90, 160)
            c, s = math.cos(a), math.sin(a)
            x, y = r.uniform(-40, 40, 2)
            parts.append((spline([(x - c * L * .5, y - s * L * .5, -16), (x - c * L * .25, y - s * L * .25, r.uniform(22, 44)), (x + c * L * .2, y + s * L * .2, r.uniform(20, 50)), (x + c * L * .6, y + s * L * .6, -16)], 50), np.linspace(13, 6, 50), 20, .02, 130 + i, bk))
        bois("SM_TreeR%d" % v, parts, 60, dist=720, moss=.75)


def champis():
    """A : gros dômes pales ; B : bouquet de petites lampes bleues ; C : touffe violette."""
    pal = {"A": ((.030, .110, .125), (.100, .300, .310), (.330, .620, .580), .16), "B": ((.030, .200, .420), (.080, .480, .850), (.500, .900, 1.0), .95), "C": ((.120, .040, .280), (.330, .130, .650), (.720, .450, 1.0), .75)}
    for v, (d, m, l, e) in pal.items():
        reset()
        mats()
        M["cap"] = paint("chapeau", d, m, l, .03, .55, emis=e, edge=.6, cavity=.6, ao=10, bump=.35, bump_scale=.3, cool=.1)
        M["stem"] = paint("pied", (.050, .060, .080), (.130, .150, .180), (.260, .290, .320), .05, .7, streak=(1, 1, .2), edge=.6)
        U.M.update(M)
        r = np.random.default_rng(ord(v))
        o = []
        S = [(0, 0, 62, 62), (66, 28, 40, 40), (-52, 46, 34, 30), (22, -62, 30, 46), (-58, -34, 24, 22)] if v == "A" else [(*(r.normal(size=2) * 26), r.uniform(6, 13), r.uniform(26, 92)) for _ in range(11 if v == "B" else 15)]
        for i, (x, y, R, h) in enumerate(S):
            lx, ly = x * (1.25 if v != "A" else 1.06), y * (1.25 if v != "A" else 1.06)
            o.append(U.limb([(x * .75, y * .75, -14), (x * .9, y * .9 + r.normal() * 3, h * .5), (lx, ly, h)], [R * .30 + 1.2, R * .20 + .9, R * .22 + .9], "stem", 12, 16, .4))
            c = lathe([(.01, -R * .10), (R * .55, -R * .16), (R * .98, -R * .10), (R * 1.03, R * .02), (R * .90, R * .30), (R * .62, R * .52), (R * .28, R * .64), (.01, R * .67)] if v == "A" else [(.01, -R * .5), (R * .6, -R * .45), (R, R * .1), (R * .8, R * .75), (R * .3, R * 1.1), (.01, R * 1.2)], 40, M["cap"])
            if v == "A":
                displace(c, lambda P: 2.4 * fbm(P / 18 + i, 3, i) + 1.6 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 11 + i))
            o.append(place(c, (lx, ly, h), (r.normal() * 9, r.normal() * 9, 0)))
        finish(o, "SM_Champ" + v, 1024, -15, (0, 0, 40), 460, az=-60, el=32)


def voile():
    """Toile en drape : travee de 420 le long de Y, haute de 380, fils tendus et voiles dechires."""
    reset()
    r = np.random.default_rng(6)
    vm = vc_mat()
    obs = []

    def fil(P, w0, w1, c):
        o = tube(P, np.linspace(w0, w1, len(P)), 5, vm)
        vcol(o, np.full((len(o.data.vertices), 3), c) * (.80, 1.0, .88), 0)
        obs.append(o)
    top = spline([(0, -215, 380), (10, -110, 318), (16, 0, 296), (8, 110, 322), (0, 215, 386)], 60)
    for q in range(5):                                       # cable du haut, plusieurs brins
        fil(top + r.normal(size=3) * 5 + np.sin(np.linspace(0, 9, 60) + q)[:, None] * 3.5, 3.4, 3.0, .30)
    feet = [(-150, 60), (-40, 95), (70, 70), (165, 100)]
    for fy, fx in feet:                                      # faisceaux qui tombent au sol
        for q in range(17):                                  # fils fins serres en faisceau, quelques-uns rompus en route
            k = int(np.clip((fy + 215) / 430 * 59 + r.normal() * (4 if q % 3 else 10), 0, 59))
            a = top[k]
            b = np.array([fx + r.normal() * 7, fy + r.normal() * 8, -8 if q % 6 else r.uniform(90, 200)])
            mid = (a + b) / 2 + (r.normal() * 14 + 16, (fy - a[1]) * .25 + r.normal() * 8, -34 + r.normal() * 14)
            fil(spline([a, mid, b], 18), r.uniform(.4, 1.25), r.uniform(.3, .9), r.uniform(.09, .24))
    for i in range(len(feet) - 1):                           # voiles entre faisceaux
        (y0, x0), (y1, x1) = feet[i], feet[i + 1]
        for q in range(22):
            t = r.uniform(.12, .95)
            za, zb = 300 * (1 - t), 300 * (1 - t) + r.normal() * 22
            a, b = np.array([x0 * t, y0, za]), np.array([x1 * t, y1, zb])
            m = (a + b) / 2 + (10, 0, -r.uniform(14, 46))
            fil(spline([a, m, b], 12), .42, .32, r.uniform(.10, .20))
        n, m_ = 26, 17                                       # lambeaux pleins, manges de trous
        G = [[(x0 * (.2 + .5 * j / n) + 6, y0 + (y1 - y0) * (.12 + .76 * k / m_) + 4 * math.sin(j + k), 292 - (165 + 60 * math.sin(k * .8 + i) + 28 * math.sin(k * 2.3 + i * 2)) * j / n - 24 * math.sin(math.pi * k / m_)) for k in range(m_ + 1)] for j in range(n + 1)]
        o = mesh("voile", [p for g in G for p in g], [(j * (m_ + 1) + k, j * (m_ + 1) + k + 1, (j + 1) * (m_ + 1) + k + 1, (j + 1) * (m_ + 1) + k) for j in range(n) for k in range(m_) if math.sin(j * .55 + i) * math.sin(k * .8 + j * .21) + r.normal() * .22 < .42 - .35 * j / n], vm)
        vcol(o, np.full((len(o.data.vertices), 3), .085) * (.80, 1.0, .88), .6)
        obs.append(o)
    for i in range(7):                                       # os et brindilles pris dans les fils
        c = top[int(r.integers(6, 54))] + (r.normal() * 10 + 14, r.normal() * 16, -r.uniform(40, 210))
        d = r.normal(0, 1, 3) * (6, 9, 9)
        o = tube(spline([c - d, c + r.normal(0, 1, 3), c + d], 9), np.interp(np.linspace(0, 1, 9), [0, .1, .3, .7, .9, 1], [1.5, 2.3, 1.0, 1.0, 2.2, 1.4]), 6, vm)
        vcol(o, np.tile((.260, .215, .145), (len(o.data.vertices), 1)), 0)
        obs.append(o)
    o = join(obs, "SM_WebArch")
    export(o, "SM_WebArch", get_col(o, "col"))
    preview("SM_WebArch", (0, 0, 190), 1000, az=-20, el=25, samples=24, res=(560, 560))


# ------------------------------------------------------------------ Marches et autels
def enceinte():
    """Mur courbe du plateau d'apparition, face vers +X : z=0 au niveau du plateau, 170 de soutenement dessous, parapet dessus."""
    reset()
    mats()
    A = 60.0

    def arc(r0, depth, h, z, n, mat, seed, wear=1.3, sub=6, full=False):
        sk = [i for i in range(n) if abs((i / n + .5) % 1 - .5) * 360 > A - 170 / n]
        q = ring(r0, depth, h, z, n, M[mat], seed, 2.2, None, sub, wear, 0, 1.4, sk)
        if full:                                             # vu aussi de l'interieur
            for o in q:
                flag_cull(o, np.zeros(len(o.data.vertices)))
        return q
    o = arc(624, 88, 36, -174, 54, "sd", 1, 1.6)
    o += arc(634, 62, 44, -138, 60, "mid", 2) + arc(634, 60, 42, -94, 64, "sd", 3) + arc(634, 62, 40, -52, 60, "mid", 4)
    o += arc(604, 106, 15, -13, 54, "st", 5, 1.1, 6, True)
    o += arc(636, 38, 42, 2, 66, "sd", 6, 1.1, 6, True) + arc(622, 66, 15, 43, 50, "st", 7, 1.2, 7, True)
    t = np.radians(np.linspace(-A + 1, A - 1, 150))

    def cord(R, z, w, m):
        return tube(np.stack([np.cos(t) * R, np.sin(t) * R, np.full(150, z)], 1), [w] * 150, 8, M[m])
    o += [cord(690, 52, 3.4, "bronze"), cord(712, -6, 3.0, "bronze"), cord(699, -34, 2.6, "bronze"), cord(701, -128, 2.6, "bronze"), cord(612, 3.5, 3.0, "glow")]
    n = 8
    for i in range(n + 1):                                   # contreforts a chapiteau
        a = math.radians(-56 + 112 * i / n)
        c, s, dg = math.cos(a), math.sin(a), math.degrees(a)
        o.append(place(block(38, 56, 158, 40 + i, M["st"], 11, .8), (c * 702, s * 702, -176), (0, 0, dg)))
        o.append(place(block(54, 72, 22, 60 + i, M["sd"], 8, 1.2), (c * 704, s * 704, -178), (0, 0, dg)))
        o.append(place(block(52, 70, 18, 80 + i, M["st"], 9, 1.0), (c * 702, s * 702, -22), (0, 0, dg)))
        o.append(place(block(42, 60, 7, 100 + i, M["bronze"], 7, .5), (c * 703, s * 703, -31), (0, 0, dg)))
        o.append(place(block(78, 62, 20, 120 + i, M["st"], 9, 1.0), (c * 655, s * 655, 50), (0, 0, dg)))
        lo = lathe([(.01, 0), (15, 0), (.01, 7)], 4, M["glow"], smooth=False)
        o.append(place(lo, (c * 721, s * 721, -92), (0, 90, dg)))
    for i in range(n):                                       # grandes runes d'equipe entre les contreforts
        a = math.radians(-56 + 112 * (i + .5) / n)
        o += rune(i + 3, 699, a, -82, 21, 3.6)
        for s in (-1, 1):                                    # cadre de bronze
            q = a + s * 46 / 700
            o.append(tube([(math.cos(q) * 699, math.sin(q) * 699, z) for z in (-126, -82, -36)], [2.4] * 3, 8, M["bronze"]))
    finish(o, "SM_Enceinte", 4096, -200, (560, 0, -40), 1750, az=-28, el=36)


def parvis():
    """Dallage du plateau autour de la fontaine et quatre dalles runiques lumineuses."""
    reset()
    mats()
    o = paving([(442, 520, 36), (524, 604, 42)], 3, 13, M["st"], 45, 2.4, 6)
    for R in (438, 522, 607):
        o += gold_ring(R, 0, 5, 3, 0, "bronze", 128)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        c, s, dg = math.cos(a) * 523, math.sin(a) * 523, math.degrees(a)
        o.append(place(block(136, 136, 13, 10 + i, M["sd"], 11, .9), (c, s, -3), (0, 0, dg + 45)))
        for k in range(4):                                   # filet
            b = math.radians(dg + 45 + 90 * k)
            o.append(place(block(5, 112, 4, 20 + k + 4 * i, M["bronze"], 7, .4), (c + math.cos(b) * 54, s + math.sin(b) * 54, 8), (0, 0, math.degrees(b))))
        o += flat(rune(i * 2 + 1, 523, 0, 0, 27, 4.6), 523, a, 11)
    finish(o, "SM_Parvis", 4096, -14, (0, 0, 0), 2300, el=55)


def remparts():
    """Mur de soutenement haut : 200 le long de Y, haut de 150, face jouable +X. 0 : entier, 1 : ebreche et envahi de racines."""
    for v in range(2):
        reset()
        mats()
        r = np.random.default_rng(130 + v)
        o = [place(block(66, 101, 32, 300 + i + v * 9, M["sd"], 9, 1.4), (r.normal() * 1.2, -50 + i * 100, -16)) for i in range(2)]
        for k in range(3):                                   # trois assises a joints decales
            w = 200 / 3
            for i in range(3 if k % 2 == 0 else 4):
                ww = w if k % 2 == 0 or i in (1, 2) else w / 2
                y = -100 + (i + .5) * w if k % 2 == 0 else (-100 + w / 4, -100 + w, -100 + 2 * w, 100 - w / 4)[i]
                if (v == 1 and k == 2 and i in (1, 2)) or (v == 0 and k == 1 and i == 2):      # pierre tombee : trou sombre
                    o.append(place(block(22, ww + .5, 38, 900 + i, M["void"], 4, .3), (-12, y, 14 + k * 37.5)))
                    q = 40 + r.uniform(0, 16)
                    o.append(place(block(40, ww * .72, 34, 940 + i + v, M["mid"], 9, 2.4), (q + 14, y + r.uniform(-9, 9), -13), (r.uniform(-14, 14), r.uniform(16, 30), r.uniform(-28, 28))))
                    continue
                o.append(place(block(46 - k * 2, ww + .5, 38, 320 + i + k * 5 + v * 20, M[("sd", "mid", "sd")[k]], 9, 1.1), (r.normal() * 1.5, y, 14 + k * 37.5)))
        for y in (-100 + 25, 25):                            # contreforts
            o.append(place(block(16, 28, 116, 360 + int(y) % 7 + v * 9, M["st"], 9, .9), (25, y, 12)))
            o.append(place(block(24, 38, 11, 370 + int(y) % 7 + v * 9, M["st"], 7, .9), (26, y, 118)))
        n = 2 if v == 0 else 3
        for i in range(n):
            if v and i == 1:
                o.append(place(block(54, 48, 15, 385, M["st"], 9, 2.4), (22, 4, 112), (9, 24, 11)))
                for u in range(9):                           # eboulis au pied
                    z = r.uniform(.35, 1.1)
                    o.append(place(rock(600 + u, (30 * z, 26 * z, 20 * z), 14, 3, .5, .9, .03, .05, M[("st", "mid", "sd")[u % 3]]), (r.uniform(36, 78), r.uniform(-62, 62), -9 + 4 * z), tuple(r.uniform(-30, 30, 3))))
                continue
            o.append(place(block(66, 200 / n + .5, 17, 380 + i + v * 9, M["st"], 10, 1.2), (r.normal() * 1.2, -100 + (i + .5) * 200 / n, 126)))
        o.append(place(block(9, 200 if v == 0 else 70, 4, 390, M["bronze"], 8, .4), (27, 0 if v == 0 else -62, 143)))
        if v:                                                # racines qui retombent du haut
            for i in range(6):
                y0, y1 = r.uniform(-80, 80), r.uniform(-90, 90)
                q = np.linspace(0, 1, 16)
                P = np.stack([-20 + 52 * np.clip(q * 3, 0, 1) + 5 * np.sin(q * 9 + i), y0 + (y1 - y0) * q + 7 * np.sin(q * 7 + i * 2), 146 + 10 * np.sin(np.clip(q * 3, 0, 1) * math.pi) - 148 * np.clip(q * 1.25 - .25, 0, 1) * r.uniform(.55, 1)], 1)
                o.append(tronc(P, np.linspace(r.uniform(6, 10), 1.5, 16), 0, 40 + i, M["root"]))
        finish(o, "SM_Rempart%d" % v, 2048, -17, (0, 0, 60), 520, az=-25, el=30)

def marches():
    """Pierres d'escalier : 100 de large (Y), 62 de profond (X), dessus a z=0. N : rangee du palier, filet de bronze."""
    for v in range(4):
        reset()
        mats()
        r = np.random.default_rng(70 + v)
        m = M["st"] if v != 1 else M["mid"]
        if v == 2:                                           # deux pierres inegales
            o = [place(block(62, 60.5, 34, 171, m, 11, .75), (0, -19.5, -34)), place(block(62, 38.5, 33, 172, M["mid"], 11, .85), (1.5, 30.5, -34.5), (0, 0, 1.5))]
        else:
            o = [place(block(62, 99.5, 34, 160 + v, m, 13, .8), (0, 0, -34))]
        if v == 3:
            o += [place(block(9, 99, 5, 190, M["bronze"], 7, .5), (20, 0, -3.2))]
            for y in (-33, 0, 33):
                o.append(place(lathe([(.01, 0), (6, 0), (.01, 4)], 4, M["bronze"], smooth=False), (-6, y, -1), (0, 0, 45)))
        else:                                                # nez use, eclats
            o.append(place(block(5, 100, 2, 231, M["st"], 7, .6), (28, 0, -1.6)))
            for i in range(3):
                q = r.uniform(.5, 1)
                o.append(place(block(9 * q, 12 * q, 6 * q, 200 + i + v * 7, M["st"], 5, 2.2), (r.uniform(31, 38), r.uniform(-45, 45), -19), tuple(r.uniform(-20, 20, 3))))
        finish(o, "SM_Marche" + "012N"[v], 1024, -60, (0, 0, -10), 230, az=-30, el=40)


def estrades():
    """Socles a degres : sous le Nexus (N : 440 -> 560, haut de 54) et sous les tours (T : 262 -> 334, haut de 36)."""
    for nm, R, n, h in (("N", 440, 3, 54), ("T", 262, 2, 36)):
        reset()
        mats()
        o = []
        for k in range(n):
            zt = h - k * h / n
            nb = int((R + k * 38) / 15)
            g = np.random.default_rng(40 + k + int(R))
            trous = set(int(q) for q in g.choice(nb, (1, 3, 4)[k + 3 - n] if n == 3 else (1, 3)[k], replace=False))
            c = ring(R - 8 + k * 38, 50, 30, zt - 28, nb, M["st" if k % 2 == 0 else "sd"], 15 + k, 3.4, None, 6, 1.7, k * .05, 2.6, trous)
            o += [vecu(q, 900 + k * 60 + i + int(R), 2.0, .035, .22, .9, (7, 16)) for i, q in enumerate(c)]
            for i in trous:                                  # pierre manquante : il n'en reste que des morceaux
                a = k * .05 + 2 * math.pi * i / nb
                for u in range(4):
                    z, d = g.uniform(.5, 1.05), R + 8 + k * 38 + g.uniform(-4, 34)
                    b = a + g.uniform(-.8, .8) * math.pi / nb
                    o.append(place(rock(1700 + u + i * 5 + k * 300, (24 * z, 20 * z, 15 * z), 14, 3, .5, .9, .03, .05, M[("st", "mid", "sd")[u % 3]]), (math.cos(b) * d, math.sin(b) * d, zt - h / n - 2 + 3 * z), tuple(g.uniform(-30, 30, 3))))
        t = np.linspace(0, 2 * math.pi, 260)
        for d, z, w, mt, part, sd in ((12, .8, 3.0, "bronze", .62, 5),):      # il ne reste que des bouts du vieux jonc
            f = fbm(np.stack([np.cos(t) * 5 + sd, np.sin(t) * 5, t * 0 + R / 100], 1), 3, sd)
            ok = f > np.quantile(f, part)
            for i in np.split(np.arange(260), np.nonzero(np.diff(ok.astype(int)))[0] + 1):
                if ok[i[0]] and len(i) > 4:
                    o.append(tube(np.stack([np.cos(t[i]) * (R - d), np.sin(t[i]) * (R - d), h + z + .8 * f[i]], 1), [w] * len(i), 8, M[mt]))
        finish(o, "SM_Estrade" + nm, 2048, -20, (0, 0, 10), R * 4.4, az=-25, el=42)


def escalier(i):
    """Grand escalier en eventail (layout.STAIRS[i]) : quatre marches profondes en longues dalles courbes. Origine : bout du mur interieur, z=0 au palier."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Scripts"))
    import layout as L
    reset()
    mats()
    st = L.STAIRS[i]
    m, rise = st["grand"][0], (st["hi"] - st["lo"]) / (st["grand"][0] + 1)
    r = np.random.default_rng(900 + i)
    p, q, n = (np.array(st[k], float) for k in "pqn")
    q, p0, p = q - p, p, np.zeros(2)
    Lg = np.linalg.norm(q)
    t = q / Lg
    q, t, n = q * (1, -1), t * (1, -1), n * (1, -1)          # Blender : Y vers le haut de l'ecran
    # Ligne directrice : tourne autour du bout du mur, puis longe le palier jusque sous le mur exterieur
    fan = np.radians(np.linspace(150, 0, 40))[:-1]
    P = np.concatenate([np.zeros((39, 2)), np.outer(np.linspace(0, 1.18, 90), q)])
    D_ = np.concatenate([np.outer(np.cos(fan), n) - np.outer(np.sin(fan), t), np.tile(n, (90, 1))])
    c = np.concatenate([np.zeros(39), np.clip(np.linspace(0, 1.18, 90), 0, 1)])
    R = st["R0"] + (st["R1"] - st["R0"]) * c * c * (3 - 2 * c)
    sg = 1 if n[0] * t[1] - n[1] * t[0] > 0 else -1

    def world(x):
        return p0[0] + x[0], p0[1] - x[1]
    o = []

    def bande(ra, rb, z, h, mat, seg, w0, first=0, wear=1.0, grid=13, seed=0, tint=None, perdu=0.0, vieux=0.0):
        """Une rangee de dalles entre deux distances ra(R) et rb(R) du palier, dessus a z."""
        mid = P + D_ * ((ra(R) + rb(R)) / 2)[:, None]
        S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))])
        s0 = S[first] + w0
        while s0 < S[-1]:
            ln = seg * r.uniform(.82, 1.22)
            a, b = max(s0, S[first]), min(s0 + ln, S[-1])
            s0 += ln
            if b - a < 40 or (perdu and r.random() < perdu):      # piece disparue
                continue
            k = np.interp((a + b) / 2, S, np.arange(len(S)))
            f = lambda A, u: np.stack([np.interp(u, np.arange(len(S)), A[:, j]) for j in (0, 1)], -1)
            g = lambda A, u: np.interp(u, np.arange(len(S)), A)
            e = [min(L.sdf(*world(f(P, w) + f(D_, w) * (g(ra(R), w) * v + g(rb(R), w) * (1 - v)))) for v in (.1, .5, .9)) for w in (np.interp(a + 8, S, np.arange(len(S))), k, np.interp(b - 8, S, np.arange(len(S))))]
            if min(e) > 38:                                  # entierement dans un mur
                continue
            if L.in_chasm(*world(f(P, k) + f(D_, k) * (g(ra(R), k) + g(rb(R), k)) / 2)) and sorted(e)[1] > 24:      # pas de dalle suspendue au-dessus du gouffre
                continue
            dep = float(g(rb(R), k) - g(ra(R), k))
            seed += 1
            x = block(dep, b - a - 2.2, h, 1000 + i * 100 + seed, M[mat], grid, wear)
            V = getV(x)
            w = np.interp((a + b) / 2 + V[:, 1] * sg, S, np.arange(len(S)))
            rr = g(ra(R), w) + (V[:, 0] / dep + .5) * (g(rb(R), w) - g(ra(R), w))
            xy = f(P, w) + f(D_, w) * rr[:, None]
            dz = r.uniform(-1.2, 1.0) if grid > 9 else 0
            setV(x, np.stack([xy[:, 0], xy[:, 1], z - h + V[:, 2] + dz], 1))
            if vieux:
                vecu(x, 3000 + i * 500 + seed, 2.2 * vieux, .010 * vieux, .25, 2.0, (9, 24))
            o.append(x)
    for k in range(m):
        z = -(k + 1) * rise
        bande(lambda R: R * k / m - 20, lambda R: R * (k + 1) / m + 5, z, rise + 16, "mid" if k % 2 else "sd", 205, -r.uniform(0, 160), 0, 1.15, 17, 20 * k, vieux=1.0)
        bande(lambda R: R * (k + 1) / m - 17, lambda R: R * (k + 1) / m + 7, z + 1.6, 9, "st", 150, -r.uniform(0, 160), 0, 1.3, 11, 300 + 20 * k, perdu=.16, vieux=.6)      # nez clair, use
        bande(lambda R: R * (k + 1) / m - 25, lambda R: R * (k + 1) / m - 20, z + 2.2, 5, "bronze", 170, 0, 0, .3, 9, 500 + 20 * k, perdu=.36)                       # filet de bronze derriere le nez
    bande(lambda R: R * 0 - 96, lambda R: R * 0 + 9, 3, rise + 16, "st", 175, -40, 39, 1.1, 13, 700, vieux=.7)
    bande(lambda R: R * 0 - 14, lambda R: R * 0 - 6, 5, 6, "bronze", 170, 0, 39, .4, 7, 800, perdu=.32)
    finish(o, "SM_GrandEsc%d" % i, 4096, -(st["hi"] - st["lo"]) - 8, (q[0] * .5 + n[0] * 250, q[1] * .5 + n[1] * 250, -80), 2100, az=-90 if n[1] < 0 else 90, el=44)


def grotte(k):
    """Parois de la grotte de l'araignee, tiers k (0 ouest, 1 nord, 2 est) : blocs tailles qui penchent vers l'interieur, racines crochues."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Scripts"))
    import layout as L
    reset()
    mats()
    m = paint("pierre_grotte", (.022, .023, .038), (.066, .066, .096), (.160, .156, .192), .02, .84, tint=.6, edge=1.2, cavity=.95, ao=34, bump=.5, moss=.22, bump_scale=.16)
    M["root"] = paint("racine_grotte", (.014, .010, .018), (.052, .040, .056), (.135, .108, .130), .05, .8, tint=.6, edge=1.3, cavity=.95, ao=14, bump=.55, bump_scale=.4)
    r = np.random.default_rng(700 + k)
    E = np.array([(x - L.LAIR[0], -(y - L.LAIR[1])) for x, y in L.lair_edge()], float)      # Blender : Y vers le haut de l'ecran
    D = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))])

    def at(d):
        """Point du bord, direction vers l'interieur, hauteur de paroi."""
        p = np.array([np.interp(d, D, E[:, i]) for i in (0, 1)])
        q = np.array([np.interp(min(d + 40, D[-1]), D, E[:, i]) - np.interp(max(d - 40, 0), D, E[:, i]) for i in (0, 1)])
        q /= np.linalg.norm(q)
        n = np.array([q[1], -q[0]])                          # bord parcouru d'ouest en est par le nord : l'interieur est a droite
        t = np.clip((p[1] + 720) / 1200, 0, 1)
        return p, n, 150 + 250 * t * t * (3 - 2 * t)
    o = []

    def bloc(d, off, w, dep, h, base, lean, cuts=20, up=.4):
        p, n, _ = at(d)
        s = int(r.integers(1e6))
        q = ico(4, m, "bloc")
        P = getV(q)
        P = P * (1 + .10 * fbm(P * 1.4 + s % 97, 2, s))[:, None]
        P = chiseled(P, np.random.default_rng(s), cuts, .56, .92, .03, up)
        P /= np.abs(P).max(0)
        u = P / (np.linalg.norm(P, axis=1)[:, None] + 1e-6)
        P = P + u * (fbm(P * 3 + s % 31, 4, s) * .045 - np.clip(fbm(P * (3.5, 3.5, 1.1) + 9, 3, s + 9, ridged=True) - .60, 0, 1) * .14)[:, None]
        P[:, :2] *= (1 - .22 * np.clip(P[:, 2:3], 0, 1))     # plus etroit en haut
        setV(q, P * np.array([dep, w, h]) * .5)
        set_col(q, "tint", np.full(len(P), r.uniform(.05, .95), np.float32))
        c = p - n * off
        o.append(place(q, (c[0], c[1], base + h * .5), (r.normal() * 4, lean + r.normal() * 3, math.degrees(math.atan2(n[1], n[0])) + r.normal() * 12)))
    a, b = D[-1] * k / 3, D[-1] * (k + 1) / 3
    d = a
    while d < b:                                             # grande paroi
        w = r.uniform(130, 210)
        h = at(d + w / 2)[2] * r.uniform(.82, 1.18)
        bloc(d + w / 2, 96, w * 1.28, r.uniform(170, 220), h + 110, -110, 9)
        d += w * .9
    d = a - 40
    while d < b:                                             # blocs plus hauts derriere
        w = r.uniform(190, 280)
        h = at(d + w / 2)[2] * r.uniform(1.10, 1.45)
        bloc(d + w / 2, 230, w * 1.25, r.uniform(220, 280), h + 170, -170, 7, 18)
        d += w * .92
    d = a
    while d < b:                                             # eboulis au pied
        w = r.uniform(60, 125)
        if r.random() < .82:
            bloc(d + w / 2, r.uniform(14, 34), w * 1.2, r.uniform(70, 105), r.uniform(80, 190), -50, 4, 22)
        d += w * r.uniform(1.0, 1.4)

    def racine(d, off, up, reach, fat, seed):
        """Racine crochue : sort de la roche, monte, se penche vers l'interieur et finit en griffe."""
        g = np.random.default_rng(seed)
        p, n, h = at(d)
        s = np.array([-n[1], n[0]]) * g.uniform(-60, 60)
        z = h * up
        K = [(-off, -40), (-off * .8, z * .55), (-off * .2, z * .98), (reach * .45, z * 1.10), (reach * .85, z * .93), (reach, z * .62)]
        q = spline([(p[0] + n[0] * u + s[0] * i / 5, p[1] + n[1] * u + s[1] * i / 5, v) for i, (u, v) in enumerate(K)], 46)
        t = np.linspace(0, 1, len(q))
        q = q + np.stack([fbm(np.stack([t * 6, t * 0 + seed + j * 9, t * 0], 1), 2, seed + j) for j in range(3)], 1) * 16
        R = fat * (1 - t) ** .75 + 3
        o.append(tronc(q, R * 1.12, 0, seed, M["root"]))
    for i in range(4 if k != 1 else 5):
        d = a + (b - a) * (i + .5) / (4 if k != 1 else 5) + r.uniform(-40, 40)
        racine(d, r.uniform(110, 170), r.uniform(.92, 1.25), r.uniform(70, 130), r.uniform(24, 36), 40 + i + k * 10)
    if k != 1:                                               # grandes griffes de l'entree
        for i, e in enumerate((60, 190)):
            racine(e if k == 0 else D[-1] - e, 150, 2.2 - i * .3, 300 - i * 90, 52 - i * 10, 90 + i + k * 7)
    finish(o, "SM_Grotte%d" % k, 4096, -75, ((-760, 0, 820)[0] if k == 0 else (760 if k == 2 else 0), 560 if k == 1 else 0, 140), 2000, az=-90 + (0, 0, 0)[k], el=42)


def autel():
    """Autel de pierre et de bronze (hauteur 30, rayon 235 a 345) avec grille centrale."""
    reset()
    mats()
    o = []
    for k, zt in enumerate((32, 23, 12)):
        o += ring(226 + k * 38, 44, 20, zt - 20, 16 + k * 2, M["bronze" if k == 1 else "st"], 5 + k, 2.0, None, 6, 1.5, k * .1, 1.2)
    for i in range(8):                                       # lames de bronze aux angles
        a = i * math.pi / 4 + .39
        c, s = math.cos(a), math.sin(a)
        o += horn([(c * 236, s * 236, 26), (c * 292, s * 292, 38), (c * 338, s * 338, 30), (c * 372, s * 372, 52)], 13, 1.4, M["bronze"], 26, 1, 12)
    o.append(disc(226, 28, M["void"], 64))
    o += paving([(176, 224, 20)], 33, 10, M["st"], 25, 2.0, 6)
    for i in range(16):
        o += flat(rune(i, 199, 0, 0, 10, 2.0), 199, i * math.pi / 8, 34)
    o += gold_ring(172, 28, 8, 4, 0, "bronze", 72) + gold_ring(62, 28, 8, 4, 0, "bronze", 40)
    for i in range(12):                                      # grille ajouree
        a = i * math.pi / 6
        c, s = math.cos(a), math.sin(a)
        o.append(tube(spline([(c * 60, s * 60, 32), (math.cos(a + .22) * 115, math.sin(a + .22) * 115, 33), (c * 174, s * 174, 32)], 14), [4.2] * 14, 8, M["bronze"]))
        o.append(tube(spline([(c * 60, s * 60, 31), (math.cos(a - .22) * 115, math.sin(a - .22) * 115, 32), (c * 174, s * 174, 31)], 14), [3.2] * 14, 8, M["rust"]))
    o.append(lathe([(.01, 26), (170, 26), (170, 27), (.01, 27.5)], 60, M["glow"]))
    o += ring(20, 38, 9, 27, 8, M["st"], 60, 1.6)
    o.append(lathe([(.01, 30), (20, 31), (17, 37), (.01, 38)], 6, M["glow"], smooth=False))
    finish(o, "SM_Autel", 2048, -14, (0, 0, 20), 1150, el=45)


def sanctuaire():
    """Dalle sacree au centre de la jungle : sceau lumineux au ras du sol."""
    reset()
    mats()
    M["lune"] = paint("lune", (.10, .34, .60), (.22, .62, .95), (.70, .95, 1.0), .05, .3, emis=1, edge=.3, cavity=.2, ao=4, cool=0)
    o = paving([(176, 236, 14), (70, 150, 9)], 4, 14, M["st"], 5, 2.4, 7) + [disc(240, -1, M["void"], 64)]
    o += [lathe([(150, -2), (151, 4), (175, 4), (176, -2)], 72, M["sd"], cap=False)]
    o += gold_ring(150, 1, 4, 3, 0, "gold", 72) + gold_ring(174, 1, 4, 3, 0, "gold", 72) + gold_ring(68, 1, 4, 3, 0, "gold", 48)
    for i in range(12):
        q = flat(rune(i, 163, 0, 0, 7, 1.7), 163, i * math.pi / 6, 5)
        for x in q:
            x.data.materials[0] = M["lune"]
        o += q
    for k in range(3):                                       # triskele : trois spirales
        q = np.linspace(0, 1, 60)
        for s, w in ((0, 3.4), (.20, 2.0)):
            R = 66 + 78 * np.sin(q * math.pi * .62) ** 1.2 - s * 60 * q
            a = k * 2 * math.pi / 3 + q * 2.5 + s
            o.append(tube(np.stack([np.cos(a) * R, np.sin(a) * R, np.full(60, 5.2)], 1), w * (1 - .7 * q), 6, M["lune"]))
    o.append(lathe([(.01, 2), (62, 3), (50, 6), (.01, 7)], 40, M["lune"]))
    for i in range(6):                                       # pointes du blason
        a = i * math.pi / 3
        c, s = math.cos(a), math.sin(a)
        o.append(place(block(74, 60, 14, 80 + i, M["sd"], 8, 1.2), (c * 262, s * 262, -9), (0, 0, math.degrees(a))))
        o.append(place(lathe([(.01, 0), (17, 0), (.01, 7)], 4, M["gold"], smooth=False), (c * 262, s * 262, 4), (0, 0, math.degrees(a))))
    finish(o, "SM_Sanctuaire", 2048, -12, (0, 0, 0), 1000, el=52)


def dallage_nu(rings, z, h, seed, gap=3.2):
    """Cercles de pierres usees, sans aucun ornement : tons meles, joints inegaux, pierres tassees."""
    o = []
    for k, q in enumerate(rings):
        c = paving([q], z, h, M["st"], seed + 7 * k, gap, 6)
        g = np.random.default_rng(seed + k)
        for i, x in enumerate(c):
            x.data.materials[0] = M[("st", "mid", "st", "sd")[g.integers(4)]]
            o.append(vecu(x, seed + 100 * k + i, 1.8, .03, .24, 1.1, (7, 16)))
    return o


def socles():
    """Dalles sobres sous les tours et inhibiteurs (Pad) et sous le Nexus (PadN) : que de la pierre usee, ni rune ni metal."""
    reset()
    mats()
    finish([disc(208, -1, M["void"], 72)] + dallage_nu([(108, 156, 13), (158, 206, 19)], 3, 12, 5), "SM_Pad", 2048, -12, (0, 0, 0), 900, el=55)
    reset()
    mats()
    finish([disc(436, -1, M["void"], 96)] + dallage_nu([(190, 248, 19), (250, 312, 25), (314, 372, 32), (374, 432, 38)], 3, 12, 25), "SM_PadN", 2048, -12, (0, 0, 0), 1800, el=55)


# ------------------------------------------------------------------ Statue-tour : le Veilleur au bec de corbeau
def feather(L, w, seed, mat):
    """Plume de pierre : lame epaisse a arete centrale, pointe en bas, attache en z=0."""
    q = blob((0, 0, 0), (1, 1, 1), mat, sub=4)
    P = getV(q)
    t = (P[:, 2] + 1) / 2                                    # 0 = pointe, 1 = attache
    k = np.clip(np.sin(np.clip(t, 0, 1) ** .62 * math.pi) * .75 + .32 * t, .02, 1)
    y = np.sign(P[:, 1]) * np.abs(P[:, 1]) ** .7 * w * k
    x = P[:, 0] * w * .20 + w * .16 * (1 - np.abs(P[:, 1])) * (P[:, 0] > 0)
    P = np.stack([x, y, (t - 1) * L], 1)
    P[:, 0] += 1.3 * (np.abs(np.mod(P[:, 1] + P[:, 2] * .45, 13) - 6.5) < 1.1) * -1
    P += (fbm(P / 14 + seed, 3, seed) * 1.3)[:, None] * (1, 0, 0)
    setV(q, P)
    set_col(q, "tint", np.full(len(P), .2 + .6 * ((seed * .37) % 1), np.float32))
    return q


def puits(o, seed=0):
    o += ring(94, 34, 26, -8, 15, M["sd"], 10 + seed, 2.0, None, 7, 1.6, 0, 2.0)
    o += ring(88, 28, 18, 16, 13, M["st"], 11 + seed, 2.0, None, 7, 1.4, .1, 1.5)
    o += gold_ring(118, 10, 5, 3, 0, "bronze", 72)
    return o


def veilleur():
    reset()
    mats()
    o = puits([])
    o += [disc(92, 16, M["void"], 48), lathe([(80, 17), (81, 21), (87, 21), (88, 17)], 64, M["glow"], cap=False)]
    # Robe de pierre a grands plis
    prof = [(80, 14), (74, 40), (66, 90), (58, 140), (52, 178), (57, 204), (64, 226), (54, 246), (32, 260)]
    z = np.linspace(14, 260, 54)
    R = np.interp(z, [p[1] for p in prof], [p[0] for p in prof])
    b = lathe(list(zip(R, z)), 120, M["st"])
    P = getV(b)
    a = np.arctan2(P[:, 1], P[:, 0])
    k = 1 + .085 * np.cos(a * 11 + .6 * np.sin(P[:, 2] / 40)) * sstep(214, 20, P[:, 2]) - .05 * np.abs(np.cos(a * 5.5)) * sstep(190, 40, P[:, 2])
    P[:, 0] *= k * .92
    P[:, 1] *= k
    setV(b, P)
    o.append(displace(b, lambda P: 1.4 * fbm(P / 22, 4, 3)))
    o += banner(0, 60, 84, 196, 34, 52, 4)
    for s in (-1, 1):
        o.append(tube(spline([(50 * math.cos(.62 * s), 50 * math.sin(.62 * s), 218), (56 * math.cos(.66 * s), 56 * math.sin(.66 * s), 130), (78 * math.cos(.72 * s), 78 * math.sin(.72 * s), 22)], 30), [3.2] * 30, 8, M["bronze"]))
    o += gold_ring(58, 190, 9, 4, 0, "bronze", 60)
    # Ailes repliees en manteau : trois rangs de plumes
    for s in (-1, 1):
        for row, (n, L, w, rr, zz, a0, da) in enumerate(((6, 150, 21, 70, 200, 78, 17), (5, 104, 20, 78, 224, 66, 19), (4, 62, 18, 82, 240, 58, 21))):
            for i in range(n):
                an = math.radians(a0 + i * da) * s
                q = feather(L * (1 - .05 * i), w, 7 * row + i, "sd" if row != 1 else "st")
                o.append(place(q, (math.cos(an) * rr * .92, math.sin(an) * rr, zz - i * 3), (0, -9 - 3 * row, math.degrees(an))))
                if row == 2:
                    o.append(place(blob((0, 0, 0), (5, 6, 5), "gold", sub=2), (math.cos(an) * rr * .97, math.sin(an) * rr * 1.04, zz - 4 - i * 3)))
        c = U.sculpt([blob((0, s * 60, 232), (32, 30, 22), "st"), blob((4, s * 74, 222), (24, 20, 17), "st")], "st", 2.2, 3, 2400)
        o.append(displace(c, lambda P: 1.0 * fbm(P / 12, 3, 5)))
        o.append(tube(spline([(30, s * 44, 238), (31, s * 66, 226), (20, s * 88, 212), (-8, s * 94, 214), (-28, s * 78, 226)], 40), [3.6] * 40, 8, M["bronze"]))
    # Tete encapuchonnee, bec de bronze
    h = U.sculpt([blob((-6, 0, 280), (32, 29, 33), "st"), blob((0, 0, 256), (36, 36, 18), "st"), U.limb([(-12, 0, 302), (-34, 0, 320), (-58, 0, 314)], [20, 12, 2])], "st", 1.8, 4, 6000)
    P = getV(h)
    f = sstep(1.0, .72, np.hypot(P[:, 1] / 21, (P[:, 2] - 279) / 25)) * (P[:, 0] > 0)
    P[:, 0] -= f * (P[:, 0] + 8) * .92
    setV(h, P)
    o.append(displace(h, lambda P: 1.0 * fbm(P / 13, 3, 8)))
    t = np.linspace(0, 2 * math.pi, 49)
    o.append(tube(np.stack([21 - 5 * np.sin(t) + 0 * t, np.cos(t) * 21, 279 + np.sin(t) * 25], 1), [3.4] * 49, 9, M["bronze"]))
    o += [blob((0, 0, 278), (13, 18, 21), "void", sub=3)]
    o += horn([(6, 0, 284), (30, 0, 284), (46, 0, 272), (50, 0, 252)], 12, 1.0, M["bronze"], 30, 0, 18)
    o += horn([(6, 0, 272), (26, 0, 270), (38, 0, 262)], 8, 1.0, M["bronze"], 18, 0, 14)
    for s in (-1, 1):
        o.append(blob((15, s * 11.5, 290), (4, 5.6, 3.4), "glow", (s * -18, 0, s * 20), 3))
        o += horn([(-2, s * 24, 300), (-8, s * 40, 316), (-22, s * 44, 338), (-34, s * 38, 352)], 7, .9, M["iron"], 26, 1, 12)
    o.append(place(gem(30, 9, 5, waist=.5), (58, 0, 204), (0, 0, 0)))
    # Bras droit et baton a cristal
    X, Y = 60, 78
    o += [U.limb([(4, 70, 222), (34, 92, 194), (X - 2, Y, 186)], [19, 16, 11], "st", 18, 26, .8), U.limb([(4, -70, 222), (40, -78, 188), (66, -40, 178)], [19, 16, 11], "st", 18, 26, .8)]
    for c in ((X, Y, 186), (70, -34, 178)):
        g = [blob(c, (13, 12, 13), "iron")] + [U.limb([(c[0] + 7, c[1] - 9, c[2] - 8 + 5.5 * i), (c[0] + 14, c[1], c[2] - 8 + 5.5 * i), (c[0] + 6, c[1] + 9, c[2] - 8 + 5.5 * i)], [3.4] * 3) for i in range(4)]
        o.append(U.sculpt(g, "iron", 1.5, 2, 1400))
    for a_, b_ in (((34, 90, 194), (46, 85, 190)), ((48, -69, 185), (57, -55, 181))):
        a_, b_ = np.array(a_, float), np.array(b_, float)
        o.append(tube([a_, a_ + (b_ - a_) * .1, b_, b_ + (b_ - a_) * .1], [14, 19, 21, 15], 22, M["bronze"]))
    o.append(U.limb([(X, Y, 6), (X, Y, 170), (X, Y, 312)], [5.2, 5.0, 6.0], "iron", 14, 30))
    for zz in (40, 120, 230, 296):
        o += [place(q, (X, Y, 0)) for q in gold_ring(5, zz, 11, 4, 0, "bronze", 24)]
    for i in range(4):
        a = i * math.pi / 2 + .5
        c, s = math.cos(a), math.sin(a)
        o += horn([(X + c * 5, Y + s * 5, 300), (X + c * 27, Y + s * 27, 318), (X + c * 34, Y + s * 34, 346), (X + c * 20, Y + s * 20, 376)], 7.5, .9, M["bronze"], 30, 1, 12)
    # Epee-clef posee devant, main gauche
    o.append(place(block(7, 20, 128, 77, M["iron"], 9, .7), (72, -34, 34)))
    o += [U.limb([(72, -58, 166), (72, -34, 160), (72, -10, 166)], [2, 6, 2], "bronze", 12, 16), blob((72, -34, 192), (7, 7, 8), "gold", sub=2)]
    finish(o, "SM_Turret", 2048, -14, (0, 0, 190), 1150, az=-32, el=35)


def ruine():
    reset()
    mats()
    r = np.random.default_rng(5)
    o = puits([])
    o.append(disc(92, 16, M["void"], 48))
    z = np.linspace(14, 120, 26)
    b = lathe(list(zip(np.interp(z, [14, 40, 90, 120], [80, 74, 64, 50]), z)), 100, M["st"])
    P = getV(b)
    a = np.arctan2(P[:, 1], P[:, 0])
    cutz = 62 + 34 * np.sin(a * 2 + .5) + 16 * np.sin(a * 5) + 8 * np.sin(a * 13)
    k = 1 + .085 * np.cos(a * 11)
    P[:, 0] *= k * .92
    P[:, 1] *= k
    P[:, 2] = np.minimum(P[:, 2], cutz)
    setV(b, P)
    o.append(b)
    for i in range(12):
        a, d = r.uniform(0, 6.28), r.uniform(100, 180)
        o.append(place(feather(r.uniform(60, 130), 20, i, "sd" if i % 2 else "st"), (math.cos(a) * d * .7, math.sin(a) * d * .7, 24 + r.uniform(0, 8)), (r.uniform(-12, 12), 82 + r.uniform(-8, 8), r.uniform(0, 360))))
    for i in range(16):
        a, d, s = r.uniform(0, 6.28), r.uniform(80, 180), r.uniform(.5, 1.1)
        o.append(place(block(26 * s, 36 * s, 24 * s, 400 + i, M["st" if r.random() < .6 else "sd"], 6, 2.0), (math.cos(a) * d, math.sin(a) * d, -5 + (24 if d < 118 else 0)), tuple(r.uniform(-24, 24, 2)) + (r.uniform(0, 360),)))
    h = U.sculpt([blob((0, 0, 0), (32, 29, 33), "st"), U.limb([(-6, 0, 20), (-28, 0, 38), (-50, 0, 34)], [20, 12, 2])], "st", 2.2, 4, 3000)
    o.append(place(h, (120, 60, 16), (70, 20, 40)))
    o += [place(q, (0, 0, 0)) for q in horn([(60, -60, 20), (120, -100, 26), (178, -120, 10)], 7, 5, M["iron"], 26, 2)]
    finish(o, "SM_TurretRuin", 1024, -14, (0, 0, 40), 850)


# ------------------------------------------------------------------ Nexus et inhibiteurs
def nexus():
    reset()
    mats()
    o = ring(146, 48, 26, -8, 20, M["sd"], 1, 2.2, None, 7, 1.5, 0, 2)
    o += ring(122, 40, 40, 16, 15, M["st"], 2, 2.2, [(16, 0), (56, -10)], 8, 1.5, .1, 2, (3, 8, 12))
    o += gold_ring(128, 50, 8, 4, 0, "bronze", 84)
    o += [disc(128, 24, M["void"], 60), *dallage_nu([(34, 78, 9), (80, 126, 14)], 34, 12, 61, 2.6)]      # fond de pierre : la couleur vient des cristaux seuls
    o += ring(26, 40, 40, 26, 9, M["sd"], 5, 1.8, [(26, 0), (66, -12)], 7, 1.4)
    r = np.random.default_rng(4)
    for i in range(9):                                       # eclats autour du grand cristal
        a = i * 2 * math.pi / 9 + r.normal() * .15
        d = r.uniform(74, 104)
        o.append(place(gem(r.uniform(44, 88), r.uniform(9, 14), 30 + i), (math.cos(a) * d, math.sin(a) * d, 26), (0, 24, math.degrees(a))))
    for i in range(4):                                       # blocs a griffes dorees
        a = i * math.pi / 2 + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        dg = math.degrees(a)
        o += [place(block(74, 82, 44, 60 + i, M["sd"], 10, 1.6), (c * 170, s * 170, 8), (0, 0, dg)), place(block(58, 64, 30, 70 + i, M["st"], 9, 1.3), (c * 168, s * 168, 50), (0, 0, dg))]
        o.append(place(lathe([(.01, 0), (46, 0), (46, 7), (30, 14), (24, 24), (.01, 26)], 4, M["gold"], smooth=False), (c * 168, s * 168, 78), (0, 0, dg + 45)))
        o.append(place(gem(46, 13, 80 + i, waist=.4), (c * 168, s * 168, 98)))
        for t in (-1, 1):
            e = a + t * .20
            L = [(math.cos(e) * 176, math.sin(e) * 176, 62), (math.cos(e + t * .10) * 204, math.sin(e + t * .10) * 204, 92), (math.cos(e + t * .08) * 190, math.sin(e + t * .08) * 190, 128), (math.cos(e) * 150, math.sin(e) * 150, 146)]
            if (i, t) == (1, 1):                             # une griffe a casse
                o += horn(L[:2] + [tuple((np.array(L[1]) + L[2]) / 2)], 11, 6.4, M["gold"], 18, 0, 14)
            else:
                o += horn(L, 11, 1.2, M["gold"], 30, 0, 14)
    for i, (h, pen, tw) in enumerate(((132, 9, 4), (74, 3, -9), (150, 13, -3), (112, 6, 8))):      # steles gravees, une brisee en deux
        a = i * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        dg = math.degrees(a) + tw
        o.append(place(block(30, 84 - 5 * i, h, 90 + i, M["st" if i % 2 else "sd"], 11, 2.3), (c * 160, s * 160, 4), (r.uniform(-4, 4), pen, dg)))
        if i == 1:
            o += [place(block(28, 74, 56, 96, M["st"], 9, 2.4), (c * 226, s * 226 + 6, -8), (68, 14, dg + 32)), place(block(24, 30, 22, 97, M["mid"], 6, 2.2), (c * 214 - 46, s * 214, -8), (12, -20, 40))]
        th = math.radians(pen)
        for k, S_ in enumerate((((-18, .34), (0, .52), (18, .34)), ((0, .20), (0, .80)), ((-14, .70), (0, .60), (14, .70)))):      # rune qui luit dans la cassure
            Q = []
            for y, u in S_:
                z = u * h
                X = 16.2 + .6 * math.sin(y)
                x_, z_ = X * math.cos(th) + z * math.sin(th), -X * math.sin(th) + z * math.cos(th)
                w_ = math.radians(dg)
                Q.append((c * 160 + x_ * math.cos(w_) - y * math.sin(w_), s * 160 + x_ * math.sin(w_) + y * math.cos(w_), 4 + z_))
            o.append(tube(Q, [2.3] * len(Q), 5, M["void"]))      # gravure eteinte
        o += horn([(c * 184, s * 184, 6), (c * 214, s * 214, 40), (c * 196, s * 196, 92), (c * 156, s * 156, 118)], 15, 1.6, M["iron"], 34, 2, 16)
    finish(o, "SM_NexusBase", 2048, -14, (0, 0, 60), 1050, el=42)


def inhib():
    reset()
    mats()
    o = ring(84, 34, 24, -8, 14, M["sd"], 11, 2.0, None, 7, 1.6, 0, 2)
    o += ring(62, 34, 40, 14, 9, M["st"], 12, 2.4, [(14, 0), (54, -12)], 9, 1.7, .2, 2.5, (2,))
    o += gold_ring(70, 48, 6, 3, 0, "bronze", 48)
    o += [disc(72, 18, M["void"], 48), *dallage_nu([(4, 34, 4), (36, 70, 9)], 28, 10, 71, 2.6)]
    r = np.random.default_rng(9)
    for i in range(6):
        a = i * math.pi / 3 + .3
        d = r.uniform(40, 58)
        o.append(place(gem(r.uniform(34, 62), r.uniform(7, 10), 50 + i), (math.cos(a) * d, math.sin(a) * d, 20), (0, 26, math.degrees(a))))
    for i in range(3):
        a = i * 2 * math.pi / 3
        c, s = math.cos(a), math.sin(a)
        o.append(place(block(40, 46, 46, 20 + i, M["sd"], 9, 1.5), (c * 104, s * 104, 6), (0, 0, math.degrees(a))))
        o += horn([(c * 104, s * 104, 46), (c * 130, s * 130, 72), (c * 116, s * 116, 112), (c * 78, s * 78, 128)], 12, 1.4, M["iron"], 34, 2, 14)
        o.append(place(gem(26, 8, 90 + i, waist=.4), (c * 124, s * 124, 20)))
    for i in range(4):
        a, d = r.uniform(0, 6.28), r.uniform(112, 140)
        o.append(place(block(22, 28, 18, 30 + i, M["st"], 6, 2.0), (math.cos(a) * d, math.sin(a) * d, -5), tuple(r.uniform(-20, 20, 3))))
    finish(o, "SM_InhibBase", 1024, -14, (0, 0, 45), 700, el=42)


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        if what[-1].isdigit():
            globals()[what[:-1]](int(what[-1]))
        else:
            globals()[what]()
    log("FINI")
