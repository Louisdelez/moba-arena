"""Foret du Bois-sans-Aube : arbres griffus a feuillage en rosettes, hautes herbes violettes, sous-bois.

Lancer : blender -b --factory-startup -P Art/foret.py -- griffu0 griffu1 griffu2 griffu3 herbes
         essai_griffu0 ... : apercu rapide, sans cuisson
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import apparition as A
import decor as D
import nature as N
from blib import *
from buildings import finish

BRUN = ((.030, .021, .026), (.092, .064, .066), (.190, .138, .122))
SOMBRE = ((.022, .020, .034), (.070, .060, .090), (.150, .128, .170))
# Feuillages : ombre, corps, lumiere
SARCELLE = ((.006, .038, .046), (.018, .125, .128), (.120, .400, .340))
PRUNE = ((.026, .010, .046), (.105, .038, .150), (.400, .190, .420))


def feuilles(c, R, n, L, w, seed, mat, plat=.62):
    """Rosette de grandes feuilles pliees qui retombent autour d'un point ; dessus clair, dessous dans l'ombre."""
    g = np.random.default_rng(seed)
    V, F, T = [], [], []
    for i in range(n):
        q = math.sqrt((i + .5) / n)                          # du sommet vers le tour
        a = i * 2.39996 + g.normal() * .25
        el = math.radians(84 - 96 * q + g.normal() * 7)
        d = np.array((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        p = np.asarray(c) + d * R * (.04 + .52 * q) * (1, 1, plat)
        s = np.array((-math.sin(a), math.cos(a), 0.0))
        l, b = L * g.uniform(.75, 1.2) * (.72 + .45 * q), w * g.uniform(.8, 1.15) * (.8 + .3 * q)
        out = np.array((math.cos(a), math.sin(a), 0))
        k0, m = len(V), 6
        for j in range(m + 1):
            t = j / m
            x = p + out * l * t * (.55 + .45 * q) + np.array((0, 0, 1.0)) * l * ((1 - q) * .62 * t + .20 * math.sin(t * 2.2) - .52 * t * t * (.35 + q))
            e = b * max(.03, math.sin(math.pi * min(1, t ** .72 * .97 + .03)) ** .85)
            for u in (-1, 0, 1):
                V.append(tuple(x + s * e * u + np.array((0, 0, 1.0)) * (abs(u) * e * .42 - (u == 0) * .4)))
                T.append(.10 + .55 * t + .28 * (1 - q) + .10 * u + g.normal() * .02 + (i * .618 % 1 - .5) * .35)
            if j:
                r = k0 + (j - 1) * 3
                F += [(r, r + 1, r + 4, r + 3), (r + 1, r + 2, r + 5, r + 4)]
    o = mesh("feuillage", V, F, mat)
    apply_mod(o, "SOLIDIFY", thickness=1.1, offset=-1)
    P = getV(o)
    n0 = len(V)
    T = np.array(T, np.float32)
    set_col(o, "tint", np.clip(np.concatenate([T, T * .35]) if len(P) == 2 * n0 else np.resize(T, len(P)), 0, 1))
    return o


def branche(P0, d, L, seed, haut=.35, onde=.24, crochet=1.0, n=60):
    """Branche sinueuse qui s'ecarte puis se recourbe en griffe."""
    g = np.random.default_rng(seed)
    d = np.asarray(d, float)
    d[2] = 0
    d /= np.linalg.norm(d)
    s = np.array((-d[1], d[0], 0))
    p = [np.asarray(P0, float)]
    for i in range(1, 6):
        t = i / 5
        p.append(p[0] + d * L * t * (1 - .10 * crochet * t * t) + s * L * onde * math.sin(t * 5.2 + seed) * t + np.array((0, 0, L * (haut * math.sin(t * 2.0) - .30 * crochet * max(0, t - .55) ** 1.5 + g.normal() * .03))))
    return np.array(spline([tuple(q) for q in p], n))


def griffu(kind):
    reset()
    N_ = dict(h=(210, 165, 250, 130)[kind], rad=(38, 46, 34, 42)[kind], nb=(5, 6, 5, 6)[kind], L=(190, 215, 165, 200)[kind], bk=(SOMBRE, BRUN, SOMBRE, BRUN)[kind], fe=(SARCELLE, SARCELLE, PRUNE, PRUNE)[kind], seed=(3, 11, 21, 34)[kind])
    g = np.random.default_rng(N_["seed"])
    h, rad = N_["h"], N_["rad"]
    eco = paint("ecorce", *[tuple(np.array(c) * k) for c, k in zip(N_["bk"], (1.0, 1.35, 1.7))], .045, .82, tint=.9, moss=.45, edge=1.5, bump=.55, bump_scale=.30, ao=17, cavity=1.0, height=(-20, 60))
    feu = paint("feuille_arbre", *N_["fe"], .030, .62, tint=1.5, edge=1.5, bump=.2, bump_scale=.4, ao=26, cavity=1.0, cool=.2)
    o = []
    # Tronc tresse en S, puis branches maitresses
    q0 = g.uniform(0, TAU)
    c, s = math.cos(q0), math.sin(q0)
    S = spline([(0, 0, -26), (c * 14, s * 14, h * .22), (-c * 26 - s * 14, -s * 26 + c * 14, h * .55), (c * 18, s * 18, h * .86), (c * 34, s * 34, h)], 90)
    u = np.linspace(0, 1, 90)
    o.append(D.tronc(S, rad * (1 - .50 * u) * (1 + .75 * np.exp(-u * 13)), 1.2, N_["seed"], eco))
    bouts = []
    for i in range(N_["nb"]):
        a = q0 + i * TAU / N_["nb"] + g.normal() * .22
        k = int(90 * (.99 if i < 2 else g.uniform(.56, .94))) - 1
        L_ = N_["L"] * g.uniform(.78, 1.15)
        B = branche(S[k], (math.cos(a), math.sin(a), 0), L_, N_["seed"] * 7 + i, g.uniform(.25, .60), .20, 1.2)
        r0 = rad * (.46 if k > 80 else .38)
        o.append(D.tronc(B, r0 * (1 - .84 * np.linspace(0, 1, 60) ** .9), 1.2, N_["seed"] + i * 3 + 1, eco))
        bouts.append((B[-1], 1.0))
        for j in range(3):                                   # rameaux griffus
            w = int(g.uniform(.34, .82) * 59)
            t = B[min(59, w + 2)] - B[w]
            b = math.atan2(t[1], t[0]) + (1 if j % 2 else -1) * g.uniform(.7, 1.25)
            l = L_ * g.uniform(.28, .46)
            R_ = branche(B[w], (math.cos(b), math.sin(b), 0), l, N_["seed"] * 31 + i * 9 + j, g.uniform(.2, .75), .22, 1.6, 34)
            o.append(D.tronc(R_, r0 * (1 - .84 * (w / 59) ** .9) * .62 * (1 - .9 * np.linspace(0, 1, 34) ** .8) + .5, 1.2, N_["seed"] + 60 + i * 5 + j, eco))
            if g.random() < .58:
                bouts.append((R_[-1], g.uniform(.6, .9)))
    # Racines en serres
    for i in range(7):
        a = q0 + .3 + i * TAU / 7 + g.normal() * .2
        c, s, l = math.cos(a), math.sin(a), rad * g.uniform(2.5, 4.4)
        w = g.normal() * 26
        P = [(c * rad * .5, s * rad * .5, rad * 1.5), (c * rad * 1.35, s * rad * 1.35, rad * .62), (c * l * .7 - s * w, s * l * .7 + c * w, 14), (c * l - s * w * 1.8, s * l + c * w * 1.8, -18)]
        o.append(D.tronc(spline(P, 44), rad * (.46 - .38 * np.linspace(0, 1, 44) ** .8), 1.2, N_["seed"] + 90 + i, eco))
    # Feuillage : quelques rosettes bien separees, le bois reste visible entre elles
    pris = []
    for p, z in sorted(bouts, key=lambda q: -q[1]):
        if all(np.linalg.norm((p - q)[:2]) > 74 for q in pris) and len(pris) < 10:
            pris.append(p)
            R = 46 * z * g.uniform(.9, 1.2)
            o.append(feuilles(p + (0, 0, -6), R, int(40 + 18 * z), R * .98, R * .27, N_["seed"] * 13 + len(pris), feu))
    finish(o, "SM_TreeN%d" % kind, 2048, -24, (0, 0, h * .55), 1150, touche=4.0, az=-90, el=48)


def griffu0():
    griffu(0)


def griffu1():
    griffu(1)


def griffu2():
    griffu(2)


def griffu3():
    griffu(3)


def herbes():
    """Buissons : larges lames violettes a pointe lilas, epis lumineux ; on les reconnait d'un coup d'oeil."""
    reset()
    V_ = [(.120, .070, .260), (.085, .085, .270), (.165, .075, .270), (.070, .120, .250)]
    B_ = [(.040, .060, .130), (.055, .045, .140)]
    for i in range(3):
        epis = N.strips(320 + i, 7, 150, 1.5, 26, [(.210, .110, .300)], .55, 8, 1.3, .08)
        g = np.random.default_rng(330 + i)
        V, F, C, W = list(map(tuple, epis[0])), list(epis[1]), list(map(tuple, epis[2])), list(epis[3])
        nb = len(V) // 7
        for k in range(7):                                   # grains en epi au bout des tiges
            a, b = np.array(V[(k + 1) * nb - 2]), np.array(V[(k + 1) * nb - 8])
            d = (a - b) / (np.linalg.norm(a - b) + 1e-6)
            for j in range(7):
                p = a - d * (j * 4.6) + g.normal(size=3) * .6
                an = g.uniform(0, 6.28)
                e = np.array((math.cos(an), math.sin(an), .5)) * (3.6 + j * .35)
                t = np.cross(d, e)
                t = t / (np.linalg.norm(t) + 1e-6) * 2.0
                n0 = len(V)
                V += [tuple(p), tuple(p + e * .6 + t), tuple(p + e * 1.5 + d * 4), tuple(p + e * .6 - t)]
                F.append((n0, n0 + 1, n0 + 2, n0 + 3))
                C += [(.52, .30, .62)] * 2 + [(.95, .72, .92)] + [(.52, .30, .62)]
                W += [1.0] * 4
        N.save_plant("SM_Haute%d" % i, [N.strips(300 + i, 34, 122, 5.6, 32, V_, .80, 7, 2.3, .10), N.strips(310 + i, 14, 78, 7.5, 36, B_, 1.15, 6, 1.3, .32), (np.array(V), F, np.array(C), np.array(W))], 55, 420)


TAU = 2 * math.pi
if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        if what.startswith("essai_"):
            finish = A.brouillon
            what = what[6:]
        globals()[what]()
    log("FINI")
