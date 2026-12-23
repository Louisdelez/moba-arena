"""Lieux de jeu : autels a capturer, source de soin, tourelle de la fontaine, boutique et son marchand.

Lancer : blender -b --factory-startup -P Art/sanctuaires.py -- autel source fruit anneau tourelle boutique marchand
         essai_autel ... : apercu de la forme en quelques secondes, sans cuisson
Repere Blender : avant = +X, z = 0 au niveau ou marchent les champions.
"""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Scripts")]
import numpy as np
import apparition as A
import decor as D
import histoires as H
import layout as L
import units as U
from apparition import courbe, filet, taille
from blib import *
from buildings import M, disc, finish, gem, gold_ring, horn, rune

TAU = 2 * math.pi
Q = U.M


def mats():
    H.mats()
    Q["etoffe"] = paint("tissu_equipe", (.17, .17, .17), (.40, .40, .40), (.66, .66, .66), .035, .9, team=1, streak=(1, 1, .25), edge=.6, cavity=.8, ao=14, bump=.3, bump_scale=.9, cool=0, cav_col=(.05, .05, .05))
    Q["toile"] = paint("tissu_ecru", (.120, .095, .070), (.300, .245, .180), (.500, .430, .330), .04, .92, streak=(1, 1, .22), edge=.6, cavity=.85, ao=14, bump=.35, bump_scale=.8)
    Q["seve"] = paint("seve", (.02, .30, .10), (.08, .78, .30), (.62, 1.0, .62), .03, .25, emis=1.0, edge=.4, cavity=.1, ao=5, cool=0)
    Q["feuille"] = paint("feuille", (.020, .060, .030), (.060, .165, .070), (.200, .360, .120), .05, .6, edge=1.2, cavity=.8, ao=8, bump=.3, bump_scale=.5)
    Q["rubis"] = paint("fiole_rouge", (.35, .01, .03), (.85, .05, .08), (1.0, .45, .35), .06, .2, emis=.55, edge=1.0, cavity=.2, ao=5, cool=0)
    Q["saphir"] = paint("fiole_bleue", (.02, .08, .40), (.06, .28, .95), (.50, .80, 1.0), .06, .2, emis=.55, edge=1.0, cavity=.2, ao=5, cool=0)
    Q["poil"] = paint("fourrure_grise", (.045, .042, .050), (.135, .125, .135), (.300, .280, .275), .06, .9, streak=(1, 1, .3), edge=.8, cavity=.9, ao=9, bump=.6, bump_scale=.9)
    Q["poilb"] = paint("fourrure_blanche", (.200, .185, .180), (.470, .440, .410), (.760, .720, .660), .06, .9, streak=(1, 1, .3), edge=.5, cavity=.85, ao=9, bump=.5, bump_scale=.9)
    Q["manteau"] = paint("tissu_manteau", (.045, .022, .040), (.140, .058, .095), (.290, .150, .180), .04, .92, streak=(1, 1, .22), edge=.8, cavity=.9, ao=12, bump=.4, bump_scale=.8)
    if M is not Q:
        M.update(Q)


def plie(o, pts, bout=(1, 1), haut=None, vrille=0.0, axe=(0, 1, 0)):
    """Courbe une piece droite (posee sur z=0) le long d'une ligne ; elle s'affine vers bout = (largeur, epaisseur)."""
    P = getV(o)
    h = haut or float(P[:, 2].max())
    S = spline(pts, 80)
    T = np.gradient(S, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    B = np.asarray(axe, float)
    t = np.clip(P[:, 2] / h, 0, 1) * 79
    i = np.clip(np.floor(t).astype(int), 0, 78)
    f = (t - i)[:, None]
    C, W = S[i] * (1 - f) + S[i + 1] * f, T[i] * (1 - f) + T[i + 1] * f
    W /= np.linalg.norm(W, axis=1)[:, None]
    N = np.cross(np.broadcast_to(B, W.shape), W)
    N /= np.linalg.norm(N, axis=1)[:, None]
    K = np.cross(W, N)
    u = (t / 79)[:, None]
    a = vrille * u[:, 0]
    x, y = P[:, 0] * np.cos(a) - P[:, 1] * np.sin(a), P[:, 0] * np.sin(a) + P[:, 1] * np.cos(a)
    e = 1 + (np.asarray(bout, float)[None] - 1) * u ** 1.15
    setV(o, C + N * (x * e[:, 0])[:, None] + K * (y * e[:, 1])[:, None])
    return o


def fut(w, d, h, seed, mat, n=22):
    """Pierre longue : rangees regulieres sur la hauteur pour pouvoir la courber."""
    o = taille(w, d, h, seed, Q[mat], n, 9, 1.4, 1.6)
    P = getV(o)
    z = P[:, 2]
    r = np.unique(np.round(z, 1))
    P[:, 2] = np.where((z > h * .06) & (z < h * .94), z, z)
    P[:, 0] += np.sin(z * .055 + seed) * w * .030 - np.abs(np.mod(z + seed * 13, 74) - 37 < 1.4) * 2.2 * np.sign(P[:, 0])
    setV(o, P)
    return o


def tourne(o, a, c=(0, 0, 0)):
    return [place(q, c, (0, 0, a)) for q in o]


def pans(R, n=8, ph=None):
    """Rayon d'un polygone regulier dont la distance au cote vaut R."""
    p = 360.0 / n
    ph = p / 2 if ph is None else ph
    return lambda a: R / np.cos(np.radians(np.mod(np.asarray(a, float) + ph + p / 2, p) - p / 2))


def rang(ra, rb, z0, z1, nb, mat, seed, dec=0.0, sauf=(), **k):
    """Couronne de pierres ; quelques-unes peuvent manquer."""
    o = []
    for i in range(nb):
        if i in sauf:
            continue
        o.append(courbe(ra, rb, (i + dec) * 360 / nb, (i + 1 + dec) * 360 / nb, z0, z1, mat if isinstance(mat, str) else mat[i % len(mat)], seed + i, **k))
    return [q for q in o if q]


# ------------------------------------------------------------------ Autel de la lune captive
RUNES, RUNE_R = 24, 196.0
TRAITS = [[(0, -1.3, 0, 1.3), (0, .9, .8, .2), (0, .1, .8, -.6)], [(-.7, -1.3, -.7, 1.3), (-.7, 1.3, .7, .3), (.7, .3, -.7, -.4)], [(0, -1.3, 0, 1.3), (-.8, .5, .8, 1.1), (-.8, -.5, .8, .1)], [(-.7, -1.2, 0, 1.3), (0, 1.3, .7, -1.2), (-.4, -.1, .4, -.1)],
          [(0, -1.3, 0, .2), (0, .2, -.8, 1.3), (0, .2, .8, 1.3)], [(0, 1.3, .8, 0), (.8, 0, 0, -1.3), (0, -1.3, -.8, 0), (-.8, 0, 0, 1.3)], [(-.8, 1.2, .8, -1.2), (-.8, -1.2, .8, 1.2), (0, 1.3, 0, .5)], [(-.6, -1.3, -.6, 1.3), (.6, -1.3, .6, 1.3), (-.6, .5, .6, -.5)],
          [(.6, 1.3, -.6, .4), (-.6, .4, .6, -.4), (.6, -.4, -.6, -1.3)], [(0, -1.3, 0, 1.3), (-.8, .2, 0, 1.3), (.8, .2, 0, 1.3), (-.6, -.7, .6, -.7)], [(-.7, 1.2, .7, 1.2), (0, 1.2, 0, -1.3), (-.6, -.5, 0, 0), (.6, -.5, 0, 0)], [(-.8, -1.2, 0, 0), (.8, -1.2, 0, 0), (0, 0, 0, 1.3), (-.5, .8, .5, .8)]]


def tourne_rune(i, s=9.0, w=1.5):
    """Glyphe debout sur le cercle, a l'angle 0 ; D.flat le couche ensuite."""
    out = []
    for x0, y0, x1, y1 in TRAITS[i * 5 % len(TRAITS)]:
        L_ = [(x0 + (x1 - x0) * t, (y0 + (y1 - y0) * t)) for t in np.linspace(0, 1, 4)]
        out.append(tube([(math.cos(x * s / RUNE_R) * RUNE_R, math.sin(x * s / RUNE_R) * RUNE_R, y * s) for x, y in L_], [w] * 4, 6, Q["glow"]))
    return out


def runes_autel():
    """Lumiere des runes : le glyphe pose sur la pierre, et la lame de lumiere qui s'en eleve. u = place dans le cercle, v = hauteur, rouge = lame, vert = largeur."""
    V, U_, C, T = [], [], [], []

    def quad(p, u, c):
        k = len(V)
        V.extend(p)
        U_.extend(u)
        C.extend(c)
        T.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
    for i in range(RUNES):
        # Dans le sens des aiguilles, en partant du haut de l'ecran (repere Unreal : -Y en haut)
        a, u, s = -math.pi / 2 + (i + .5) * TAU / RUNES, (i + .5) / RUNES, 9.0
        er, et = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        for x0, y0, x1, y1 in TRAITS[i * 5 % len(TRAITS)]:
            p, q = np.array([x0, y0]) * s, np.array([x1, y1]) * s
            d = (q - p) / np.linalg.norm(q - p)
            n = np.array([-d[1], d[0]]) * 3.4
            P = [p - d * 2 - n, q + d * 2 - n, q + d * 2 + n, p - d * 2 + n]
            quad([er * (RUNE_R + b) + et * g + np.array([0, 0, 4.0]) for g, b in P], [(u, 0)] * 4, [(0, g, 0, 1) for g in (0, 0, 1, 1)])
        for r, w, h in ((RUNE_R + 4, 11, 46), (RUNE_R - 3, 7, 62)):
            b = er * r
            quad([b - et * w + np.array([0, 0, 3.]), b + et * w + np.array([0, 0, 3.]), b + et * w + np.array([0, 0, 3. + h]), b - et * w + np.array([0, 0, 3. + h])], [(u, 0), (u, 0), (u, 1), (u, 1)], [(1, 0, 0, 1), (1, 1, 0, 1), (1, 1, 0, 1), (1, 0, 0, 1)])
    V, U_, C, T = (np.asarray(x, np.float32) for x in (V, U_, C, T))
    N = np.tile(np.array([0, 0, 1], np.float32), (len(V), 1))
    with open(os.path.join(OUT, "SM_RunesAutel.mesh"), "wb") as f:
        f.write(struct.pack("<II", len(V), len(T)))
        for x in (V, N, U_, C):
            f.write(x.astype("<f4").tobytes())
        f.write(T.astype("<i4").tobytes())
    log("export SM_RunesAutel", len(V), "sommets", len(T), "triangles")


def autel():
    """Estrade a huit pans, quatre crocs de pierre penches vers le centre, et une couronne de bronze enchainee autour du cristal."""
    reset()
    mats()
    h = L.ALTAR_H
    R0, R1, R2, R3 = 240.0, 276.0, 312.0, 350.0
    o = rang(R1 - 52, pans(R3 - 2), -h - 26, -h + 3, 16, "sd", 1, .5, b=6, n=11)
    o += rang(R1 - 40, pans(R2), -h - 10, -h * .66, 16, ("mid", "st"), 20, 0, sauf=(5,), b=7, n=12, eclats=.9)
    o += rang(R0 - 40, pans(R1), -h, -h * .33, 8, ("st", "mid"), 40, 0, b=7, n=13, eclats=.9)
    o += rang(150, pans(R0), -h * .6, 0, 8, ("mid", "st"), 60, .5, b=7, n=14, eclats=.8)
    for R, z in ((R2, -h * .66), (R1, -h * .33), (R0, 0)):
        f = pans(R)
        o += filet(lambda a, f=f: f(a) - 11, z + .5, 3.4, "bronze", 0, 360, 420)
    # Cercle de runes gravees, sombres : le jeu les allume une a une (voir runes_autel). Au centre, une grille de bronze sur fond noir.
    o += rang(181, 211, -9, 1.6, RUNES, "sd", 300, 0, b=3, n=8, eclats=.25)
    o += gold_ring(178.5, -3, 6, 2.6, 0, "bronze", 120) + gold_ring(211.5, -3, 6, 2.6, 0, "bronze", 120)
    for i in range(RUNES):
        g = D.flat(tourne_rune(i), RUNE_R, (i + .5) * TAU / RUNES, 2.1)
        for q in g:
            q.data.materials.clear()
            q.data.materials.append(Q["void"])
        o += g
    o += [disc(156, -20, Q["void"], 72), lathe([(.01, -13), (112, -13), (112, -12), (.01, -11)], 64, Q["sd"])]
    o += rang(114, 152, -26, 3, 12, "sd", 80, 0, b=4, n=11, eclats=.2)
    o += gold_ring(150, -2, 9, 4, 0, "bronze", 96) + gold_ring(111, -2, 9, 4, 0, "bronze", 84)
    for i in range(8):
        a = math.radians(i * 45)
        for s, w in ((1, 5.0), (-1, 3.6)):
            q = np.linspace(0, 1, 18)
            r = 46 + 66 * q
            t = a + s * .62 * np.sin(q * math.pi) ** 1.2
            o.append(tube(np.stack([np.cos(t) * r, np.sin(t) * r, np.full(18, -3.0 + (s > 0) * 2)], 1), [w] * 18, 8, Q["bronze" if s > 0 else "rust"]))
    o += rang(24, 48, -18, 9, 8, "st", 100, 0, b=5, n=9)
    o += gold_ring(24, 2, 9, 3, 0, "bronze", 40)
    o.append(lathe([(.01, 4), (24, 4), (17, 9), (.01, 10)], 32, Q["bronze"]))
    # Quatre crocs de pierre, un par diagonale : le deuxieme s'est rompu
    for k in range(4):
        dg = 45 + 90 * k
        p = [place(taille(104, 120, 34, 200 + k, Q["sd"], 12, 9), (308, 0, -h - 6)), place(taille(84, 98, 30, 210 + k, Q["st"], 12, 8), (308, 0, -h + 26))]
        p.append(place(taille(88, 102, 7, 215 + k, Q["bronze"], 9, 2.4, 0, 0), (308, 0, -h + 22)))
        ligne = [(306, 0, -h + 50), (338, 0, 40), (330, 0, 138), (276, 0, 224), (188, 0, 282)]
        c = plie(fut(70, 84, 400, 220 + k, "mid"), ligne, (.16, .20)) if k != 1 else None
        if k == 1:                                           # casse net a mi-hauteur, le bout git au pied
            c = fut(70, 84, 176, 221, "mid")
            P = getV(c)
            haut = np.clip((P[:, 2] - 118) / 58, 0, 1)
            P[:, 2] -= haut * (34 + 20 * np.sign(P[:, 0] + P[:, 1] * .4) * np.clip(np.abs(P[:, 0] + P[:, 1] * .4) / 40, 0, 1) + 15 * fbm(P * (.05, .05, 0) + 3, 3, 5))
            setV(c, P)
            c = plie(c, ligne[:3] + [(322, 0, 160)], (.74, .76), 176)
            m = place(plie(fut(52, 60, 190, 240, "mid"), [(0, 0, 0), (0, 0, 70), (-22, 0, 130), (-70, 0, 182)], (.24, .28)), (0, 0, 0), (0, 84, 0), .92)
            p += [place(m, (352, 66, -h + 26), (0, 0, 62))]
            p += [place(q, (330, 40, -h)) for q in H.eboulis(7, 92, 9, 0, .2, (.4, 1.2))]
        p.append(c)
        if k != 1:
            for z, w in ((.10, 78), (.44, 60)):              # colliers de bronze
                S = spline(ligne, 80)
                i = int(z * 79)
                T = S[i + 1] - S[i]
                an = math.degrees(math.atan2(T[0], T[2]))
                kk = 1 + (.17 - 1) * z ** 1.15
                p.append(place(taille(74 * kk + 12, 88 * kk + 12, 15, 250 + k, Q["bronze"], 10, 4, 0, 0), S[i], (0, an, 0)))
            S = spline(ligne, 80)                            # veine de lumiere sur la face interieure
            V = []
            for i in range(12, 66, 3):
                T = S[i + 1] - S[i]
                T /= np.linalg.norm(T)
                N = np.array([-T[2], 0, T[0]])
                kk = 1 + (.16 - 1) * (i / 79) ** 1.15
                V.append(S[i] + N * (35.0 * kk + 1.0) + np.array([0, math.sin(i * .9) * 5 * kk, 0]))
            p.append(tube(V, np.linspace(1.7, .8, len(V)), 6, Q["glow"]))
        if k == 2:                                           # la foret remonte sur un croc
            p.append(H.lierre([(372, -30, -h - 10), (352, -52, -10), (366, 6, 60), (330, 48, 112), (300, 10, 176), (262, -28, 206)], 9, 4, "root", 60, 5))
            p.append(H.lierre([(380, 36, -h - 10), (374, 44, -6), (344, 56, 60), (346, 0, 128)], 6, 7, "root", 40, 4))
        o += tourne(p, dg)
    finish(o, "SM_AutelLune", 4096, -h - 12, (0, 0, 60), 1500, az=-62, el=40)


# ------------------------------------------------------------------ Source de seve : le soin
def feuille(Lg, w, seed, mat="feuille", creux=.18):
    """Feuille epaisse et courbe, attache a l'origine, pointe vers +X."""
    n, m = 18, 9
    V, F = [], []
    g = np.random.default_rng(seed)
    a = g.uniform(.10, .30)
    for i in range(n):
        t = i / (n - 1)
        b = w * (math.sin(min(1, t * 1.02) ** .62 * math.pi) * .95 + .04)
        for k in range(m):
            u = k / (m - 1) * 2 - 1
            V.append((t * Lg, u * b, math.sin(t * 2.4) * Lg * a - t * t * Lg * .12 + abs(u) ** 1.4 * b * creux * 2 + (.9 if abs(u) < .1 else 0) - .8 * (abs(math.sin((t * 9 + abs(u) * 1.6) * math.pi)) < .22)))
    for i in range(n - 1):
        for k in range(m - 1):
            q = i * m + k
            F.append((q, q + m, q + m + 1, q + 1))
    o = mesh("feuille", V, F, Q[mat])
    apply_mod(o, "SOLIDIFY", thickness=1.4, offset=0)
    return o


def source():
    """Clairiere de pierre a sept petales autour d'un bassin de seve ; six jeunes pousses de bronze portent des bourgeons."""
    reset()
    mats()
    h = L.RELIC_H
    o = rang(236, lambda a: 300 + 9 * np.cos(np.radians(np.asarray(a, float) * 7)), -h - 26, -h + 5, 14, ("sd", "mid"), 1, .3, b=6, n=11)
    o += rang(190, lambda a: 262 + 13 * np.cos(np.radians(np.asarray(a, float) * 7)), -h - 8, -h * .5, 14, ("mid", "st"), 20, .0, sauf=(3,), b=7, n=12)
    petale = lambda a: 206 + 20 * np.abs(np.cos(np.radians(np.asarray(a, float) * 3.5))) ** .7
    o += rang(112, petale, -h, 0, 7, ("st", "mid"), 40, .5, b=8, n=16, eclats=.8, joint=4.0)
    o += filet(lambda a: petale(a) - 13, .6, 3.4, "bronze", 0, 360, 420)
    for i in range(7):                                       # nervure de seve dans chaque petale
        a = math.radians((i + .5) * 360 / 7 + 360 / 14)
        c, s = math.cos(a), math.sin(a)
        q = np.linspace(0, 1, 16)
        r = 116 + 62 * q
        o.append(tube(np.stack([np.cos(a + .05 * np.sin(q * 7)) * r, np.sin(a + .05 * np.sin(q * 7)) * r, np.full(16, .6)], 1), 3.6 * (1 - q) + .8, 6, Q["seve"]))
        for z in (-1, 1):
            t = a + z * .20 * q
            r = 140 + 26 * q
            o.append(tube(np.stack([np.cos(t) * r, np.sin(t) * r, np.full(16, .6)], 1), 2.4 * (1 - q) + .6, 6, Q["seve"]))
    o += rang(88, 114, -26, 7, 11, "st", 80, .2, b=6, n=10, eclats=.6)          # margelle basse
    o += gold_ring(89, -2, 7, 3.5, 0, "bronze", 72)
    o.append(lathe([(.01, -8), (88, -8), (88, -7), (.01, -6.5)], 64, Q["seve"]))
    for r, w in ((66, 1.8), (43, 1.5), (22, 1.2)):           # ondes figees
        t = np.linspace(0, TAU, 49)
        o.append(tube(np.stack([np.cos(t) * r, np.sin(t) * r, np.full(49, -6.0)], 1), [w] * 49, 5, Q["glow"] if False else Q["seve"]))
    for x, y, r in ((52, 30, 15), (-44, 46, 12), (-30, -56, 17), (60, -28, 10)):   # feuilles posees sur l'eau
        q = lathe([(.01, 0), (r * .6, .4), (r, 2.4), (r * .97, 3.2), (.01, 1.6)], 24, Q["feuille"])
        o.append(place(q, (x, y, -6.2)))
    for k in range(6):                                       # pousses : deux par cote, passages libres entre elles
        dg = (28, 62, 118, 152, 236, 304)[k]
        s = (1.0, .82, 1.1, .78, 1.15, .95)[k]
        p = [H.lierre([(0, 0, -h - 12), (6, 4, 26), (22, -4, 78), (16, 2, 132), (-22, 4, 166), (-50, 0, 152)], 11, 30 + k, "bronze", 60, 3)]
        for j, (x, y, z, rz, ry) in enumerate(((16, 0, 60, 40, -24), (20, 0, 92, -120, -30), (4, 0, 146, 100, -34), (-12, 0, 162, -60, -40))):
            p.append(place(feuille(54 - j * 5, 15, k * 7 + j), (x, y, z), (0, ry, rz)))
        p += [place(lathe([(.01, -20), (7, -16), (12, -5), (10, 5), (4, 12), (.01, 15)], 18, Q["seve"]), (-52, 0, 138)), place(lathe([(3, 3), (12.6, 1), (9, 12), (3, 18), (.01, 19)], 10, Q["bronze"], cap=False), (-52, 0, 138))]
        for j in range(3):
            a = j * TAU / 3
            p += horn([(math.cos(a) * 17, math.sin(a) * 17, -h - 8), (math.cos(a) * 34, math.sin(a) * 34, -h + 6), (math.cos(a) * 52, math.sin(a) * 52, -h - 9)], 8, 2, Q["root"], 16, 0, 10)
        o += [place(q, (math.cos(math.radians(dg)) * 252, math.sin(math.radians(dg)) * 252, 0), (0, 0, dg), s) for q in p]
    o += [place(q, (-190, 170, -h)) for q in H.eboulis(5, 60, 21, 0, .2, (.4, 1.0))]
    finish(o, "SM_Source", 4096, -h - 12, (0, 0, 30), 1250, az=-62, el=42)


def fruit():
    """Fruit de seve : une croix de cristal vert dans une coque de feuilles dorees."""
    reset()
    mats()
    o = []
    for k in range(4):
        o.append(place(gem(40, 15, 3 + k, "seve", 6, waist=.30), (0, 0, 0), (90 * k, 0, 0)))
    o.append(U.blob((0, 0, 0), 17, "seve", sub=3))
    t = np.linspace(0, TAU, 65)
    o.append(tube(np.stack([0 * t, np.cos(t) * 50, np.sin(t) * 50], 1), 2.6 + .9 * np.abs(np.sin(t * 4)), 10, Q["gold"]))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        o += [place(q, (0, 0, 0), (45 + 90 * k, 0, 0)) for q in horn([(0, 0, 50), (6, 4, 62), (0, 14, 74)], 4, .6, Q["gold"], 14, 0, 8)]
        f = place(feuille(34, 10, k), (0, 0, 0), (0, -90, 0))
        o.append(place(place(f, (0, 0, 46)), (0, 0, 0), (45 + 90 * k, 0, 0)))
    finish(o, "SM_Relic", 1024, -99, (0, 0, 0), 300, az=-20, el=18)


# ------------------------------------------------------------------ Anneau de runes (tourne dans le jeu)
def anneau():
    reset()
    mats()
    o = [lathe([(88, -7), (100, -7), (104, -3), (104, 3), (100, 7), (88, 7), (85, 0)], 96, Q["bronze"], cap=False)]
    P = [(88, -7), (85, 0), (88, 7)]
    o.append(lathe([(88.5, 7), (88.5, -7)], 96, Q["dark"], cap=False))
    for i in range(12):
        a = i * 30
        o += tourne([place(taille(14, 26, 20, i, Q["st" if i % 3 else "gold"], 8, 4, .2), (97, 0, -10))], a)
        if i % 3:
            o += rune(i, 104.8, math.radians(a), 0, 6.5, 1.5)
        else:
            o += tourne(horn([(102, 0, 0), (122, 0, 4), (136, 0, 22)], 6, .7, Q["gold"], 14, 0, 10) + horn([(102, 0, 0), (118, 0, -6), (124, 0, -22)], 5, .7, Q["gold"], 14, 0, 10), a)
    finish(o, "SM_AnneauRunes", 1024, -99, (0, 0, 0), 520, az=-50, el=30)


# ------------------------------------------------------------------ Tourelle de la fontaine
def tourelle():
    """Gardienne du seuil : colonne de quatre contreforts tordus autour d'une ame de lumiere, ailes de pierre, quatre griffes levees."""
    reset()
    mats()
    o = [place(taille(236, 236, 46, 1, Q["sd"], 13, 11, .8), (0, 0, -30)), place(taille(196, 196, 34, 2, Q["mid"], 13, 9, .6), (0, 0, 14)), place(taille(206, 206, 8, 3, Q["bronze"], 9, 2.6, 0, 0), (0, 0, 12)),
         place(taille(166, 166, 26, 4, Q["st"], 12, 9, .6), (0, 0, 46))]
    for k in range(4):                                       # contreforts vrilles
        a0 = 45 + 90 * k
        t = np.linspace(0, 1, 7)
        an = np.radians(a0 + 118 * t)
        r = 62 - 34 * np.sin(t * math.pi * .86) + 16 * t
        S = np.stack([np.cos(an) * r, np.sin(an) * r, 66 + 268 * t], 1)
        c = plie(fut(46, 56, 330, 20 + k, "mid" if k % 2 else "st", 24), S, (.92, .92), vrille=math.radians(96))
        o.append(c)
        o += tourne([place(taille(40, 74, 58, 40 + k, Q["st"], 10, 7, .4), (92, 0, 4)), place(lathe([(.01, 0), (17, 0), (.01, 8)], 4, Q["bronze"], smooth=False), (112, 0, 34), (0, 90, 0), (1.5, 1, 1)), place(lathe([(.01, 0), (11, 0), (.01, 11)], 4, Q["glow"], smooth=False), (112, 0, 34), (0, 90, 0), (1.5, 1, 1))], 90 * k)
    o.append(lathe([(.01, 60), (27, 60), (17, 130), (14, 200), (18, 270), (30, 340), (.01, 340)], 24, Q["glow"]))
    for z, r in ((150, 60), (246, 64)):
        o += [place(q, (0, 0, z)) for q in gold_ring(r, 0, 11, 5, 8, "bronze", 48)]
    o += [place(taille(150, 150, 30, 50, Q["st"], 12, 9, .5), (0, 0, 326), (0, 0, 45)), place(taille(132, 132, 9, 51, Q["bronze"], 9, 2.6, 0, 0), (0, 0, 354), (0, 0, 45)), place(taille(112, 112, 34, 52, Q["mid"], 11, 8, .4), (0, 0, 362), (0, 0, 45)), place(taille(138, 138, 18, 53, Q["st"], 11, 7, .3), (0, 0, 394), (0, 0, 45))]
    o.append(lathe([(.01, 410), (50, 410), (44, 420), (20, 430), (.01, 432)], 32, Q["bronze"]))
    for k in range(4):                                       # griffes de fer noir qui tiennent le cristal
        o += tourne(horn([(44, 0, 404), (104, 0, 446), (120, 0, 530), (78, 0, 612), (34, 0, 634)], 19, 1.6, Q["iron"], 46, 2, 18, .05), 45 + 90 * k)
    for s in (-1, 1):                                        # ailes : cinq grandes plumes de pierre par cote
        for i in range(6):
            f = D.feather(190 - i * 17, 25 - i * 1.4, 60 + i + 10 * s, "st" if i % 2 else "mid")
            f = place(f, (0, 0, 0), (0, 180, 0))             # pointe vers le haut
            f = place(f, (-34 - i * 5, s * (58 + i * 3), 346 - i * 17), (-s * (26 + i * 17), -10, 0))
            o.append(f)
        o.append(place(taille(50, 40, 74, 80 + s, Q["st"], 10, 9, .4), (-30, s * 62, 286), (s * -14, 0, 0)))
        o.append(place(taille(54, 44, 10, 82 + s, Q["bronze"], 8, 3, 0, 0), (-30, s * 66, 322), (s * -14, 0, 0)))
    o += H.lierre([(-96, -80, -20), (-84, -96, 60), (-40, -70, 130), (30, -64, 176)], 8, 3, "root", 50, 4), H.lierre([(100, 78, -20), (88, 88, 40), (56, 74, 108)], 6, 5, "root", 40, 4)
    finish(o, "SM_TourSource", 4096, -26, (0, 0, 290), 1500, az=-32, el=26)


# ------------------------------------------------------------------ Boutique
def toile(G, mat, ep=1.6):
    n, m = G.shape[:2]
    F = [(i * m + k, (i + 1) * m + k, (i + 1) * m + k + 1, i * m + k + 1) for i in range(n - 1) for k in range(m - 1)]
    o = mesh("toile", G.reshape(-1, 3), F, Q[mat])
    apply_mod(o, "SOLIDIFY", thickness=ep, offset=0)
    return o


def auvent(x0, x1, w, z0, z1, seed):
    """Auvent raye, creuse entre ses montants, bord en festons ; cousu de pieces."""
    n, larg = 30, 8                                          # huit laizes
    o = []
    for l in range(larg):
        m = 9
        G = np.zeros((n, m, 3))
        for i in range(n):
            t = i / (n - 1)
            for k in range(m):
                u = (l + k / (m - 1)) / larg * 2 - 1
                y = u * w * (1 + .04 * t)
                z = z0 + (z1 - z0) * t - 15 * math.sin(t * math.pi) * (1 - .5 * u * u) + 5.0 * math.cos(u * 12 + seed) * t * (1 - t) * 2 + 2.4 * abs(math.sin((u + 1) * larg / 2 * math.pi)) * (1 - t)
                x = x0 + (x1 - x0) * t
                if t > .86:                                  # retombee
                    f = (t - .86) / .14
                    x, z = x0 + (x1 - x0) * (.86 + .08 * f), z - 30 * f * (1 - .55 * abs((k / (m - 1)) * 2 - 1) ** 2)
                G[i, k] = (x + 1.2 * math.sin(u * 23 + t * 9), y, z)
        o.append(toile(G, "etoffe" if l % 2 == 0 else "toile"))
        e = [tuple(G[-1, k] + (0, 0, 1)) for k in range(m)]
        o.append(tube(e, [2.2] * m, 6, Q["gold"]))
        o.append(place(lathe([(.01, -9), (4.4, -5), (3.2, 0), (.01, 2)], 10, Q["gold"]), tuple(G[-1, m // 2] - (0, 0, 2))))
    return o


def fiole(c, r, h, mat, seed):
    g = np.random.default_rng(seed)
    o = [lathe([(.01, 0), (r * .8, 0), (r, h * .16), (r * .96, h * .42), (r * .34, h * .62), (r * .32, h * .84), (r * .46, h * .88), (.01, h * .88)], 18, Q[mat]), lathe([(.01, h * .84), (r * .30, h * .84), (r * .34, h), (.01, h)], 10, Q["wood"]), lathe([(r * .36, h * .66), (r * .46, h * .69), (r * .36, h * .72)], 14, Q["gold"], cap=False)]
    return [place(q, c, (0, 0, g.uniform(0, 360))) for q in o]


def lanterne(c, s=1.0, mat="amber"):
    """Lanterne de fer a six pans ; accrochee par le haut en c."""
    o = [lathe([(.01, -16), (13, -16), (15, -12), (12, -9), (.01, -9)], 6, Q["iron"], smooth=False), lathe([(.01, -44), (12, -44), (15, -40), (12, -37), (.01, -37)], 6, Q["iron"], smooth=False),
         lathe([(.01, -4), (4, -5), (13, -15), (.01, -15)], 6, Q["bronze"], smooth=False), lathe([(.01, -37), (9.5, -37), (10.5, -26), (9.5, -16), (.01, -16)], 12, Q[mat])]
    for k in range(6):
        a = k * TAU / 6
        o.append(tube([(math.cos(a) * 12.4, math.sin(a) * 12.4, -40), (math.cos(a) * 13.6, math.sin(a) * 13.6, -26), (math.cos(a) * 12.4, math.sin(a) * 12.4, -13)], [1.1] * 3, 6, Q["iron"]))
    t = np.linspace(0, TAU, 17)
    o.append(tube(np.stack([np.cos(t) * 4.5, 0 * t, np.sin(t) * 4.5 + .5], 1), [.9] * 17, 6, Q["iron"]))
    return [place(q, c, (0, 0, 17), s) for q in o]


def caisse(w, d, h, seed):
    o = []
    for i in range(4):
        z = i * h / 4
        o += [place(taille(d, 4, h / 4 - 1, seed + i, Q["wood"], 7, 1.4, .3), (0, s * w / 2, z)) for s in (-1, 1)] + [place(taille(4, w, h / 4 - 1, seed + 9 + i, Q["wood"], 7, 1.4, .3), (s * d / 2, 0, z)) for s in (-1, 1)]
    for a in (-1, 1):
        for b in (-1, 1):
            o.append(place(taille(7, 7, h + 3, seed + 20, Q["wood"], 6, 1.5, 0), (a * d / 2, b * w / 2, -1)))
            o.append(place(taille(9, 9, 7, seed + 21, Q["iron"], 5, 1.2, 0, 0), (a * d / 2, b * w / 2, h - 5)))
    o.append(place(taille(d - 3, w - 3, 5, seed + 30, Q["dleather"] if "dleather" in Q else Q["leather"], 6, 1, 0), (0, 0, h * .72)))
    return o


def tonneau(R, h, seed):
    o = []
    for i in range(14):
        q = taille(6, TAU * R * 1.08 / 14 - .8, h, seed + i, Q["wood"], 10, 1.4, .2)
        P = getV(q)
        P[:, 0] += R - 3 + 6 * np.sin(P[:, 2] / h * math.pi)
        setV(q, P)
        o.append(place(q, (0, 0, 0), (0, 0, i * 360 / 14)))
    for z in (.13, .36, .66, .88):
        r = R + 6 * math.sin(z * math.pi)
        o.append(lathe([(r - 1, z * h - 3.4), (r + 2, z * h - 3), (r + 2, z * h + 3), (r - 1, z * h + 3.4)], 40, Q["iron"], cap=False))
    o.append(lathe([(.01, h - 7), (R - 2, h - 7), (.01, h - 6)], 28, Q["wood"]))
    return o


def boutique():
    """Echoppe ambulante juchee sur un socle de pierre : auvent aux couleurs du camp, comptoir garni, ratelier d'armes, lanternes."""
    reset()
    mats()
    g = np.random.default_rng(3)
    B = L.BASE_Z - L.SPAWN_Z
    o = [place(taille(326, 372, -B - 26, 1, Q["mid"], 15, 10, 1.2), (2, 0, B - 6)), place(taille(356, 402, 40, 2, Q["sd"], 14, 11, .8), (2, 0, B - 12)), place(taille(360, 406, 26, 3, Q["st"], 15, 10, 1.4), (2, 0, -34)), place(taille(344, 390, 6, 4, Q["bronze"], 9, 2.2, 0, 0), (2, 0, -40))]
    for i in range(4):                                       # plancher de planches inegales
        for k in range(6):
            o.append(place(taille(78, 60, 9, 10 + i * 6 + k, Q["wood"], 8, 2, .4), (-116 + i * 79, -152 + k * 61, -8 + g.uniform(-1.2, 1.2)), (0, 0, g.normal(0, .8))))
    for s in (-1, 1):                                        # poteaux de bois tordu : arriere hauts, avant bas
        o.append(D.tronc(spline([(-134, s * 168, -20), (-128, s * 176, 90), (-138, s * 164, 190), (-126, s * 172, 296)], 40), np.linspace(15, 9, 40), 1.2, 5 + s, Q["wood"]))
        o.append(D.tronc(spline([(-6, s * 176, -20), (2, s * 170, 80), (-8, s * 178, 170), (0, s * 172, 244)], 40), np.linspace(13, 8, 40), 1.2, 8 + s, Q["wood"]))
        o += horn([(-126, s * 172, 290), (-150, s * 184, 326), (-128, s * 196, 352)], 9, 1, Q["wood"], 22, 1, 12) + horn([(0, s * 172, 240), (46, s * 182, 256), (74, s * 180, 236)], 7, 1.2, Q["iron"], 22, 1, 12)
        o += [q for q in H.chaine((74, s * 180, 238), (74, s * 180, 212), 3.6, "iron")] + lanterne((74, s * 180, 210), 1.45)
    o += [tube([(-130, -180, 292), (-130, 0, 284), (-130, 180, 292)], [6.5, 6, 6.5], 10, Q["wood"]), tube([(-2, -184, 242), (-2, 0, 236), (-2, 184, 242)], [6, 5.4, 6], 10, Q["wood"])]
    o += auvent(-150, 22, 188, 302, 243, 2)
    for x, y, a in ((-60, 104, 9), (-96, -58, -14)):         # pieces cousues sur la toile
        z = 302 + (243 - 302) * ((x + 150) / 172) - 9
        o.append(place(taille(44, 38, 2.4, int(abs(x)), Q["leather"], 6, .6, 0, 0), (x, y, z + 1.0), (0, 19, a)))
    # Enseigne : une bourse et une epee, dressee au-dessus de l'auvent
    p = [tube([(0, 0, -70), (0, 0, 78)], [5.5, 4.5], 10, Q["wood"])]
    p += [place(q, (3, 0, 70)) for q in (lathe([(.01, 0), (30, 0), (44, 22), (38, 46), (15, 62), (20, 74), (.01, 74)], 26, Q["gold"], squash=.62), lathe([(16, 58), (20, 62), (16, 66)], 24, Q["rubis"], squash=.62, cap=False))]
    o += [place(q, (-128, 0, 318)) for q in p]
    # Comptoir : tablier de tissu, plateau epais
    o += [place(taille(40, 296, 66, 60, Q["wood"], 14, 3, .8), (124, 0, 0)), place(taille(66, 326, 12, 61, Q["wood"], 14, 3.5, 1.0), (124, 0, 66)), place(taille(8, 328, 5, 62, Q["bronze"], 8, 1.6, 0, 0), (157, 0, 69))]
    n, m = 12, 40
    G = np.zeros((n, m, 3))
    for i in range(n):
        for k in range(m):
            t, u = i / (n - 1), k / (m - 1)
            G[i, k] = (148 + 3.6 * math.sin(u * 34) * t + 2, -92 + 184 * u, 80 - t * (50 + 12 * abs(math.sin(u * math.pi * 4))) if t > 0 else 80)
    o += [toile(G, "etoffe"), tube([tuple(q + (1, 0, 0)) for q in G[-1]], [1.9] * m, 6, Q["gold"])]
    o.append(place(lathe([(.01, 0), (17, 0), (.01, 6)], 4, Q["gold"], smooth=False), (153, 0, 54), (0, 90, 0), (1.4, 1, 1)))
    for i, (y, r, h, k) in enumerate(((-140, 11, 34, "rubis"), (-116, 9, 28, "saphir"), (-96, 12, 38, "seve"), (-128, 8, 24, "seve"), (-108, 8, 22, "rubis"), (132, 12, 36, "saphir"), (112, 9, 26, "rubis"))):
        o += fiole((134 if i % 2 else 116, y, 78), r, h, k, i)
    for i in range(26):                                      # tas de pieces
        a, d = g.uniform(0, TAU), 17 * math.sqrt(g.random())
        o.append(place(lathe([(.01, 0), (5.4, 0), (5.4, 1.7), (.01, 1.7)], 14, Q["gold"]), (130 + math.cos(a) * d, 62 + math.sin(a) * d, 78 + (17 - d) * .42 * g.random()), tuple(g.uniform(-22, 22, 2)) + (0,)))
    o += [place(taille(34, 46, 8, 70, Q["leather"], 7, 2, 0), (128, -46, 78), (0, 0, 14)), place(taille(30, 42, 3, 71, Q["toile"], 7, 1, 0), (128, -46, 85), (0, 0, 14)), place(taille(26, 34, 7, 72, Q["manteau"], 7, 2, 0), (122, -50, 88), (0, 0, -20))]
    o += H.bougie((142, 92, 78), 4.4, 20, 5) + H.bougie((132, 84, 78), 3.4, 12, 6) + H.bougie((112, -72, 78), 4.0, 16, 7) + [H.crane((138, 24, 87), 1.05, (0, 0, 100))]
    # Ratelier derriere : epees, bouclier, hache
    o += [place(taille(12, 300, 12, 80, Q["wood"], 12, 2.5, .3), (-120, 0, 128)), place(taille(12, 300, 12, 81, Q["wood"], 12, 2.5, .3), (-120, 0, 52))]
    for i, (y, lg, w) in enumerate(((-128, 118, 9), (-96, 96, 7), (-62, 130, 11), (44, 104, 8), (78, 124, 9))):
        o += [place(q, (-104, y, 6), (0, -5, 90 + g.uniform(-9, 9))) for q in H.epee(lg, w, 20 + i, "gold" if i % 2 else "bronze")]
    b = [lathe([(.01, 9), (18, 8), (38, 3), (42, 0), (38, -3), (.01, -1)], 36, Q["iron"]), lathe([(36, 1), (43, 3), (45, 0), (43, -3), (36, -2)], 40, Q["gold"], cap=False), lathe([(.01, 9), (12, 9), (8, 16), (.01, 19)], 20, Q["gold"])]
    o += [place(q, (-102, -8, 104), (0, 82, 0)) for q in b]
    # Reserve sur les cotes : caisses, tonneau, rouleaux de tissu, besace ventrue
    o += [place(q, (-70, 150, 2), (0, 0, 8)) for q in caisse(70, 62, 52, 100)] + [place(q, (-76, 150, 56), (0, 0, -12)) for q in caisse(50, 46, 38, 140)] + [place(q, (-10, 158, 0)) for q in tonneau(27, 66, 180)]
    for i, (y, z, k) in enumerate(((-146, 14, "manteau"), (-118, 14, "etoffe"), (-132, 38, "toile"))):
        o.append(place(lathe([(.01, -46), (13, -46), (13.6, 0), (13, 46), (.01, 46)], 22, Q[k]), (-54, y, z), (0, 90, 6)))
        o.append(place(lathe([(13.4, -5), (15.4, 0), (13.4, 5)], 22, Q["gold"], cap=False), (-54, y, z), (0, 90, 6)))
    o += H.lierre([(-160, 190, B - 10), (-166, 178, B + 90), (-150, 196, -60), (-140, 186, 40), (-128, 176, 120)], 10, 6, "root", 70, 5), H.lierre([(172, -196, B - 10), (180, -170, B + 70), (172, -196, -90), (172, -150, -30)], 8, 9, "root", 60, 5)
    finish(o, "SM_Boutique", 4096, B - 10, (-10, 0, 90), 1300, az=-30, el=40)


def marchand():
    """Vieux blaireau marchand : grand chapeau couvert de bougies, manteau trop long, sac plus gros que lui, lanterne au bout d'un baton."""
    reset()
    mats()
    g = np.random.default_rng(8)
    o = [U.robe([(46, 0), (43, 10), (38, 40), (33, 72), (25, 96), (16, 108)], 9, .10, "manteau", 72, .86, 2, 3.0)]
    o.append(U.robe([(50, 60), (43, 76), (33, 94), (20, 110), (14, 114)], 11, .09, "leather", 66, .86, 5, 5.0))        # pelerine
    o += [place(q, (0, 0, 58)) for q in gold_ring(36.5, 0, 9, 2.4, 0, "bronze", 40)]
    o.append(place(taille(7, 20, 16, 1, Q["gold"], 8, 2.4, 0, 0), (36, 0, 55)))
    for y in (-13, 0, 13):
        o.append(U.blob((37.4 - abs(y) * .2, y * .1, 88 - abs(y) * 1.1), (2.6, 2.6, 2.6), "gold", sub=2))
    # Tete : museau raye
    t = [U.blob((9, 0, 124), (20, 19, 18), "poil", sub=4, rough=.05, seed=2), U.blob((27, 0, 118), (15, 10.5, 9.5), "poilb", sub=4), U.blob((41, 0, 119.6), (4.6, 5.0, 3.8), "void", sub=3)]
    t.append(place(U.blob((0, 0, 0), (17, 5.6, 5.0), "poilb", sub=3), (22, 0, 131), (0, 24, 0)))
    for s in (-1, 1):
        t += [place(U.blob((0, 0, 0), (15, 3.4, 8), "void", sub=3), (20, s * 10.4, 127), (s * 8, 20, s * 14)), U.blob((26.5, s * 9.8, 127.6), (2.6, 2.4, 2.9), "amber", sub=3), place(U.blob((0, 0, 0), (3.2, 6, 7), "poil", sub=3), (4, s * 18, 134), (s * -24, 0, 0)),
              place(U.blob((0, 0, 0), (13, 5.4, 7.5), "poilb", sub=3), (17, s * 15.5, 115), (0, 14, s * 22))]
        a = np.linspace(0, TAU, 25)                          # lorgnons
        t.append(tube(np.stack([30.6 + 0 * a, s * 9.6 + np.cos(a) * 6.4, 127.4 + np.sin(a) * 6.4], 1), [.9] * 25, 6, Q["gold"]))
    t.append(tube([(31.4, -3.4, 128), (32.4, 0, 129.6), (31.4, 3.4, 128)], [.8] * 3, 6, Q["gold"]))
    t.append(U.hairs(t[0], 240, 11, 1.3, "poil", 3, (-.5, 0, -1.0), .30, lambda p: (p[:, 2] < 122) * (p[:, 0] < 22)))
    t.append(U.hairs(t[1], 130, 9, 1.0, "poilb", 5, (-.2, 0, -1.1), .22, lambda p: p[:, 2] < 116))
    o += t
    # Chapeau large, bord ondule et use, pointe cassee
    V, F = [], []
    n, m = 14, 72
    for i in range(n):
        q = i / (n - 1)
        for k in range(m):
            a = k * TAU / m
            r = 21 + 36 * q * (1 + .07 * math.sin(a * 3 + 1) + .025 * math.sin(a * 11))
            V.append((math.cos(a) * r + 2, math.sin(a) * r * .96, 139 - 7 * q ** 2 + 6 * q * q * math.sin(a * 2 + .6) + 2.0 * q * math.sin(a * 5 + 2)))
    for i in range(n - 1):
        for k in range(m):
            F.append((i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m))
    b = mesh("bord", V, F, Q["leather"])
    apply_mod(b, "SOLIDIFY", thickness=2.6, offset=0)
    c = tube(spline([(2, 0, 136), (1, 0, 152), (-3, 2, 168), (-13, 5, 181), (-27, 9, 184), (-38, 12, 177)], 34), np.interp(np.linspace(0, 1, 34), [0, .25, .5, .75, 1], [23.5, 20, 15, 9, 2.5]), 30, Q["leather"], wob=1.6, seed=4)
    chap = [b, c] + [place(q, (2, 0, 140)) for q in gold_ring(22.8, 0, 9, 1.8, 0, "gold", 40)]
    for i, (a, r, h) in enumerate(((.5, 41, 17), (1.25, 36, 11), (2.2, 43, 20), (3.3, 40, 13), (4.1, 45, 16), (5.0, 37, 10), (5.7, 44, 14))):
        x, y = math.cos(a) * r + 2, math.sin(a) * r * .96
        q = (r - 21) / 36
        z = 140 - 7 * q ** 2 + 6 * q * q * math.sin(a * 2 + .6) + 2 * q * math.sin(a * 5 + 2)
        chap += H.bougie((x, y, z), 3.6, h, 30 + i)
    for q in chap:
        U.tilt(q, (-8, 0, 138), (0, -17, 0))
    o += chap
    # Sac enorme, casserole, rouleaux, epee qui depasse
    s = U.blob((-40, 0, 84), (31, 42, 45), "toile", sub=5, rough=.12, seed=4)
    o += [s, tube([(-40 + math.cos(a) * 32, math.sin(a) * 43.5, 78 + 5 * math.sin(a * 2)) for a in np.linspace(0, TAU, 49)], [2.4] * 49, 8, Q["leather"]), tube([(-40 + math.cos(a) * 31.5, 0, 84 + math.sin(a) * 46) for a in np.linspace(0, TAU, 49)], [2.4] * 49, 8, Q["leather"])]
    for i, (y, k, L_) in enumerate(((-20, "manteau", 62), (4, "etoffe", 74), (24, "toile", 56))):
        o.append(place(lathe([(.01, -L_ / 2), (8.6, -L_ / 2), (9, 0), (8.6, L_ / 2), (.01, L_ / 2)], 20, Q[k]), (-46, y * .5, 128 + i * 3), (90, 0, 10 * (i - 1))))
    o += [place(q, (-62, 24, 178), (164, 8, 0), .82) for q in H.epee(96, 8, 44, "gold")]
    o += [place(q, (-66, -34, 70), (0, 0, 0)) for q in (lathe([(.01, -8), (13, -7), (17, 6), (15, 6), (12, -4), (.01, -5)], 26, Q["iron"]),)]
    o += lanterne((-30, 44, 92), .72, "seve")
    # Bras et baton-lanterne
    o += [U.limb([(8, 27, 98), (22, 40, 82), (38, 38, 78)], [9, 8.4, 6.6], "manteau", 16, wob=.8), U.blob((44, 37, 78), (7, 5.6, 5.4), "poil", sub=3), U.limb([(8, -27, 98), (24, -36, 80), (40, -24, 74)], [9, 8.4, 6.6], "manteau", 16, wob=.8), U.blob((46, -21, 74), (7, 5.6, 5.4), "poil", sub=3)]
    for (x, y, z), s in (((38, 38, 78), 7.6), ((40, -24, 74), 7.6)):
        o.append(place(lathe([(s * .8, -3), (s + 1.4, -2), (s + 1.4, 2), (s * .8, 3)], 24, Q["gold"], cap=False), (x, y, z), (0, 78, 20)))
    o.append(D.tronc(spline([(48, 40, 0), (46, 38, 60), (49, 37, 120), (44, 36, 172), (58, 34, 196), (80, 32, 190)], 50), np.linspace(4.4, 2.2, 50), 1.2, 3, Q["wood"]))
    o += H.chaine((79, 32, 189), (79, 32, 176), 2.4, "iron") + lanterne((79, 32, 175), .95)
    for s in (-1, 1):
        o.append(U.blob((27, s * 16, 5), (17, 10, 7), "leather", sub=3))
    finish(o, "SM_Marchand", 2048, -8, (0, 0, 92), 460, az=-28, el=26, touche=1.5)


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        if what.startswith("essai_"):
            finish = A.brouillon
            what = what[6:]
        globals()[what]()
    log("FINI")
