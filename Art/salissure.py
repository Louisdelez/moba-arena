"""Salissures posees sur les voies et les bases : gravats, dalles cassees qui se soulevent, coulees de terre. Tout reste bas : on marche dessus.

Lancer : blender -b --factory-startup -P Art/salissure.py -- gravats0 gravats1 gravats2 | dallec0 dallec1 dallec2 | talus0 talus1 talus2
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Scripts")]
import numpy as np
from blib import *
from buildings import M, finish
import caverne
from decor import tronc


def mats():
    caverne.mats()
    # meme gris mauve que les dalles des voies, presque sans mousse
    M["sale"] = paint("pierre_voie", (.056, .053, .068), (.142, .134, .160), (.275, .262, .295), .04, .88, tint=.7, edge=1.2, cavity=1.0, ao=16, bump=.55, moss=.03, bump_scale=.22)


def dalle(w, h, seed, mat, coupe=None, long=1.0):
    """Morceau de dalle a pans irreguliers, dessus plat ; coupe = (angle, recul, cote) garde un seul cote d'une cassure."""
    g = np.random.default_rng(seed)
    o = block(w, w * long, h, seed, mat, 13 if w > 60 else 6, 1.2)
    P = getV(o)
    a0 = g.uniform(0, 6.28)
    for i in range(6):
        a = a0 + i * 1.047 + g.normal() * .22
        P = cut(P, (math.cos(a), math.sin(a), g.normal() * .10), w * .5 * g.uniform(.70, .98), w * .012)
    if coupe:
        a, d, c = coupe
        q = np.array((math.cos(a), math.sin(a), .12)) * c
        P = cut(P, q, d * c - 1.2, .5)
        P = P + q * (fbm(P / 9 + seed % 50, 3, seed) * 2.2 * (np.abs(P @ (q / np.linalg.norm(q)) - d * c) < 4))[:, None]      # cassure rugueuse
    setV(o, P)
    set_col(o, "tint", np.full(len(P), g.uniform(.2, .8), np.float32))
    return o


def gravats(v):
    """Eclats de dalles et cailloux eparpilles sur 170, plus denses au centre, hauts de 9 au plus."""
    reset()
    mats()
    r = np.random.default_rng(1200 + v)
    o = []
    pieces = ("sale", "mid", "sd")
    for i in range(9 + v * 2):                               # eclats plats
        d, a = 78 * r.random() ** .7, r.uniform(0, 6.28)
        w, h = r.uniform(12, 34) * (1.25 if i < 2 else 1), r.uniform(5, 8)
        o.append(place(dalle(w, h, 1210 + i + v * 30, M[pieces[i % 3]], None, r.uniform(.6, 1)), (math.cos(a) * d, math.sin(a) * d * .8, -h * r.uniform(.15, .55)), (r.normal() * 7, r.normal() * 7, r.uniform(0, 360))))
    for i in range(34):                                      # cailloux
        d, a, k = 88 * r.random() ** .6, r.uniform(0, 6.28), r.uniform(3, 9)
        o.append(place(rock(1300 + i + v * 40, (k, k * .9, k * .7), 12, 2, .5, .9, .03, .05, M[pieces[i % 3]]), (math.cos(a) * d, math.sin(a) * d * .8, k * .12), tuple(r.uniform(-40, 40, 3))))
    finish(o, "SM_Gravats%d" % v, 1024, -7, (0, 0, 0), 330, az=-40, el=46)


def dallec(v):
    """Dalle de 110 fendue en deux ou trois : les morceaux ont joue, un bord ressort de 8 au plus."""
    reset()
    mats()
    r = np.random.default_rng(1400 + v)
    m, w, sd = M[("sale", "mid", "sale")[v]], (112, 96, 124)[v], 1410 + v
    a, l = r.uniform(0, 3.1), r.uniform(.78, .95)
    o = [place(dalle(w, 17, sd, m, (a, 4, 1), l), (r.normal(), r.normal(), -14), (r.normal() * 1.6, 3.4, 0)),
         place(dalle(w, 17, sd, m, (a, 1, -1), l), (-3 * math.cos(a), -3 * math.sin(a), -12.5), (-3.0, r.normal() * 1.8, r.uniform(-3, 3)))]
    for i in range(5):
        k, d = r.uniform(5, 15), r.uniform(-w * .4, w * .4)
        o.append(place(dalle(k * 1.5, 6, 1440 + i + v * 9, m), (-math.sin(a) * d + r.normal() * 5, math.cos(a) * d + r.normal() * 5, -1.5), (r.normal() * 12, r.normal() * 12, r.uniform(0, 360))))
    finish(o, "SM_DalleC%d" % v, 1024, -9, (0, 0, 0), 330, az=-40, el=46)


def talus(v):
    """Coulee de terre seche, 260 sur 130, haute de 9 : elle deborde des murs et mange le bord des dalles."""
    reset()
    mats()
    r = np.random.default_rng(1500 + v)
    n, k = 150, 54
    a, t = np.meshgrid(np.arange(n) / n * 2 * math.pi, np.linspace(0, 1, k), indexing="ij")
    c = np.stack([np.cos(a), np.sin(a)], -1)
    B = 1 + .75 * fbm(np.stack([c[..., 0].ravel() * 2.1 + v * 5, c[..., 1].ravel() * 2.1, a.ravel() * 0], 1), 5, 130 + v).reshape(a.shape)
    x, y = c[..., 0] * t * B * 130, c[..., 1] * t * B * 64
    q = np.stack([x.ravel() / 34, y.ravel() / 34, 0 * x.ravel()], 1)
    z = 8 * (1 - t ** 2.0) * (1 + .5 * fbm(q, 3, 150 + v).reshape(t.shape)) + 4.5 * fbm(q * 3.1, 3, 152 + v).reshape(t.shape) * (1 - t ** 4) - 9 * t ** 3 + 1
    P = np.stack([x, y, z], -1).reshape(-1, 3)
    F = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]
    o = [mesh("terre", P, F, M["terre"])]
    if getN(o[0])[20 * k + 12, 2] < 0:
        o[0].data.flip_normals()
    set_col(o[0], "tint", np.clip(.5 + fbm(P / 26, 3, 9 + v), 0, 1).astype(np.float32))
    haut = lambda u, w: float(P[np.argmin((P[:, 0] - u) ** 2 + (P[:, 1] - w) ** 2), 2])
    for i in range(20):
        u, w, s = r.uniform(-112, 112), r.uniform(-50, 50), r.uniform(4, 13)
        f = rock(1560 + i + v * 30, (s, s * .9, s * .7), 13, 2, .5, .9, .03, .05, M[("sale", "mid", "sd")[i % 3]]) if i % 4 else dalle(s * 2, 6, 1590 + i + v * 9, M["sale"])
        o.append(place(f, (u, w, haut(u, w) + s * .05), tuple(r.uniform(-22, 22, 3))))
    for i in range(2):                                       # racine seche
        u, w, l, b = r.uniform(-60, 60), r.uniform(-24, 24), r.uniform(40, 70), r.uniform(0, 6.28)
        K = [(u + math.cos(b) * l * s, w + math.sin(b) * l * s * .6, max(haut(u + math.cos(b) * l * s, w + math.sin(b) * l * s * .6), -2) + (2.5 if abs(s) < .5 else -4)) for s in (-.8, -.4, 0, .4, .8)]
        o.append(tronc(spline(K, 24), np.linspace(2.8, .8, 24), 0, 180 + i + v * 5, M["racine"]))
    finish(o, "SM_Talus%d" % v, 1024, -7, (0, 0, 0), 460, az=-40, el=46)


if __name__ == "__main__":
    for w in sys.argv[sys.argv.index("--") + 1:]:
        globals()[w[:-1]](int(w[-1]))
    log("FINI")