"""Planche de 16 images de particules peintes a la main (par calcul) : 4 x 4 cases de 512.

Rouge : forme. Vert : coeur clair et tons poses par aplats. Bleu : ordre dans lequel l'image se ronge en disparaissant.
Lancer : blender -b --factory-startup -P Art/particules.py -- atlas | quad
"""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import numpy as np
from blib import OUT, PREVIEW, fbm, log, save_png, sstep

N = 512
a = (np.arange(N) + .5) / N * 2 - 1
U, V = np.meshgrid(a, -a)                                    # V vers le haut
R = np.hypot(U, V)
A = np.arctan2(V, U)


def br(f, o=4, s=0, x=None, y=None):
    x, y = U if x is None else x, V if y is None else y
    return fbm(np.stack([np.ravel(x) * f, np.ravel(y) * f, np.full(x.size, s * 3.7)], 1), o, s).reshape(x.shape)


def norme(n):
    return np.clip((n - np.quantile(n, .02)) / (np.quantile(n, .98) - np.quantile(n, .02)), 0, 1)


def seg(p, q):
    """Distance a un segment et position le long du segment."""
    p, q = np.array(p, float), np.array(q, float)
    d = q - p
    t = np.clip(((U - p[0]) * d[0] + (V - p[1]) * d[1]) / (d @ d + 1e-9), 0, 1)
    return np.hypot(U - p[0] - d[0] * t, V - p[1] - d[1] * t), t


def aplats(x, n=3):
    """Tons poses par aplats, bords un peu fondus : la touche BD."""
    x = np.clip(x, 0, 1) * n
    k = np.floor(x)
    return np.clip((k + sstep(.38, .62, x - k)) / n, 0, 1)


def lueur():
    return np.exp(-R * R * 5.5), np.exp(-R * R * 22), br(2, 3, 1)


def etoile():
    def rayon(x, y, l, w):
        return np.clip(1 - np.abs(y) / l, 0, 1) ** 1.6 * np.exp(-(np.abs(x) / (w * np.clip(1 - np.abs(y) / l, .02, 1))) ** 1.4)
    c = math.sqrt(.5)
    f = np.maximum(np.maximum(rayon(U, V, .95, .055), rayon(V, U, .70, .05)), .65 * np.maximum(rayon((U + V) * c, (U - V) * c, .42, .04), rayon((U - V) * c, (U + V) * c, .42, .04)))
    f = np.maximum(f, np.exp(-R * R * 60))
    return np.clip(f * 1.25 + .16 * np.exp(-R * R * 9), 0, 1), np.clip(f * 1.4 - .25, 0, 1), br(2, 3, 2)


def fumee():
    g = np.random.default_rng(4)
    best, lum = np.full((N, N), -9.0), np.zeros((N, N))
    n = br(3.5, 4, 5) * .11
    B = []
    for i in range(17):
        t, d = i * 2.4, .52 * math.sqrt((i + .5) / 17)
        B.append((math.cos(t) * d + g.normal() * .04, math.sin(t) * d * .85 + g.normal() * .04, g.uniform(.20, .36) * (1.25 - d)))
    for i, (cx, cy, r) in enumerate(sorted(B, key=lambda b: -b[1] + b[2] * .4)):      # du fond vers l'avant, chaque bouffee recouvre la precedente
        c = (cx, cy)
        n = br(3.5, 4, 5 + i) * .10
        q = r - np.hypot(U - c[0], V - c[1]) + n
        m = sstep(-.004, .020, q)
        x, y = (U - c[0]) / r, (V - c[1]) / r
        z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
        l = np.clip(-.50 * x + .62 * y + .50 * z + n * 1.4, 0, 1)
        lum = lum + (l * sstep(-.01, .05, q) - lum) * m      # trait sombre au bord de chaque bouffee
        best = np.maximum(best, q)
    return sstep(0, .035, best), aplats(lum, 3) * .9 + .1 * norme(br(9, 3, 6)), br(2.6, 4, 7)


def flamme():
    s = np.clip((V + .86) / 1.74, 0, 1)
    w = .50 * np.sin(math.pi * np.clip(s, 0, 1) ** .55) * (1 - s) ** .45 + .02 * (1 - s)
    sw = .20 * np.sin(s * 5.2 + .4) * s
    n = br(3.2, 3, 9, U, V * .6) * .20 * (.3 + s)
    d = np.abs(U - sw) - w + n
    d = np.where((V < -.88) | (V > .90), 1, d)
    h = np.abs(U - sw - .30) - .10 * np.sin(math.pi * np.clip((s - .30) / .42, 0, 1)) + n * .4      # langue detachee
    d = np.minimum(d, np.where((s > .30) & (s < .72), h, 1))
    return sstep(.015, -.03, d), aplats(sstep(.0, -.34, d) * (1.15 - .75 * s), 3), .7 * (1 - s) + .6 * norme(br(4, 3, 10))


def eclat():
    k = np.where(V > -.15, (V + .15) / 1.08, (-.15 - V) / .72)
    d = np.abs(U - .05 * V) / .34 + k - 1
    c = np.where(U > .10 * V + .06, np.where(V > -.15, .30, .10), np.where(V > -.15, .95, .55))
    ar = np.exp(-np.minimum(np.abs(U - .10 * V - .06), np.abs(V + .15 + .25 * U)) / .012) * .5
    return sstep(.02, -.03, d), np.clip(c + ar, 0, 1), br(3, 3, 12)


def traits(L, w):
    d = np.full((N, N), 9.0)
    for p, q in L:
        d = np.minimum(d, seg(p, q)[0])
    return d - w


GLYPHES = [[((0, -.75), (0, .75)), ((0, .75), (.42, .30)), ((0, .05), (.42, -.38)), ((0, .05), (-.36, .42)), ((-.20, -.75), (.20, -.75))],
           [((-.4, -.7), (0, .75)), ((0, .75), (.4, -.7)), ((-.24, -.12), (.24, -.12)), ((0, -.12), (0, -.6))],
           [((0, .75), (.42, 0)), ((.42, 0), (0, -.75)), ((0, -.75), (-.42, 0)), ((-.42, 0), (0, .75)), ((-.42, 0), (.42, 0))]]


def rune():
    d = traits(GLYPHES[0], .055) + br(6, 3, 14) * .03
    f = sstep(.012, -.012, d)
    return np.clip(f + .30 * np.exp(-np.clip(d, 0, 9) / .09), 0, 1), sstep(-.005, -.035, d), br(3, 3, 15)


def feuille(dents=0.0, seed=16):
    s = np.clip((V + .85) / 1.7, 0, 1)
    c = .16 * np.sin(s * 3.0)
    w = .36 * np.sin(math.pi * s ** .8) ** .85 * (1 + dents * (np.mod(s * 11 + np.abs(U - c) * 3, 1) - .5))
    d = np.abs(U - c) - w + br(5, 3, seed) * .04
    d = np.where(np.abs(V) > .86, 1, d)
    q = np.exp(-np.abs(U - c) / .014)
    v = np.exp(-np.abs(np.mod(s * 8 + np.abs(U - c) * 2.6, 1) - .5) / .06) * .4
    return sstep(.01, -.02, d), np.clip(np.where(U > c, .72, .38) - v * .5 + q * .5, 0, 1), br(3, 3, seed + 1)


def entaille():
    """Croissant de lame : bord exterieur net, trainees de pinceau vers l'interieur."""
    q = np.clip((np.degrees(A) + 112) / 224, 0, 1)           # centre vers la droite
    e = np.sin(math.pi * q ** .8) ** .8
    ext = .93 - .05 * (1 - e)
    ep = .40 * e
    x = (ext - R) / np.maximum(ep, 1e-3)
    poil = norme(br(1, 4, 20, A * 1.1, R * 17))
    f = sstep(0, .05, x) * np.clip(1 - x, 0, 1) ** .8 * sstep(x * 1.1 - .12, x * 1.1 + .10, poil + .18)
    f = np.where((np.abs(np.degrees(A)) > 111), 0, f)
    return np.clip(f * 1.25, 0, 1), sstep(.38, .03, x) * e, q * .7 + .5 * poil


def onde():
    poil = norme(br(1, 4, 23, np.cos(A) * 5, np.sin(A) * 5 + R * 1.5))
    ext = .93 + br(3, 3, 24) * .035
    x = (ext - R) / .34
    f = sstep(0, .06, x) * np.clip(1 - x, 0, 1) ** 1.7 * (.45 + .75 * poil)
    return np.clip(f * 1.2, 0, 1), sstep(.24, .04, x) * sstep(-.02, .05, x), poil


def fissures():
    g = np.random.default_rng(31)
    d, co = np.full((N, N), 9.0), np.zeros((N, N))

    def branche(p, an, l, w, prof):
        nonlocal d
        for _ in range(int(l / .09)):
            q = (p[0] + math.cos(an) * .09, p[1] + math.sin(an) * .09)
            if math.hypot(*q) > .93:
                break
            dd, _t = seg(p, q)
            d = np.minimum(d, dd - w)
            w = max(w * .86, .003)
            if prof < 2 and g.random() < .30:
                branche(q, an + g.choice((-1, 1)) * g.uniform(.5, 1.0), l * .45, w * .75, prof + 1)
            p, an = q, an + g.normal() * .32
    for i in range(9):
        branche((0, 0), i * 6.283 / 9 + g.normal() * .16, g.uniform(.62, .95), g.uniform(.026, .042), 0)
    d = d + br(9, 3, 32) * .012
    c = sstep(.17, .10, R + br(5, 3, 33) * .06)
    f = np.maximum(sstep(.006, -.006, d), c)
    return np.clip(f + .35 * np.exp(-np.clip(d, 0, 9) / .035) * sstep(1, .6, R), 0, 1), np.maximum(sstep(0, -.018, d), c * .8), 1 - R + .3 * br(4, 3, 34)


def poussiere():
    n = norme(br(2.1, 5, 40))
    f = sstep(.10, .62, (1 - R) * .95 + (n - .5) * .62) * sstep(.98, .80, R)
    return f * (.55 + .45 * norme(br(5, 4, 41))), aplats(norme(br(3, 4, 42) + (V - U) * .22), 3), n


def eclair():
    g = np.random.default_rng(52)
    L = []

    def fil(p, q, amp, prof):
        P = [np.array(p, float), np.array(q, float)]
        for k in range(5):
            Q = [P[0]]
            for x, y in zip(P, P[1:]):
                n = np.array((-(y - x)[1], (y - x)[0]))
                Q += [(x + y) / 2 + n * g.normal() * amp, y]
            P = Q
        L.extend((x, y, prof) for x, y in zip(P, P[1:]))
        return P
    P = fil((.02, .94), (-.02, -.94), .20, 0)
    for i in (8, 15, 22):
        fil(P[i], P[i] + np.array((g.choice((-1, 1)) * g.uniform(.25, .45), -g.uniform(.28, .5))), .22, 1)
    d0 = d1 = np.full((N, N), 9.0)
    for x, y, p in L:
        dd = seg(x, y)[0]
        if p:
            d1 = np.minimum(d1, dd)
        else:
            d0 = np.minimum(d0, dd)
    b = sstep(1, .85, np.abs(V))
    d = np.minimum(d0, d1 + .010)
    return np.clip(sstep(.034, .012, d) + .32 * np.exp(-d / .08) * sstep(1, .7, np.abs(U)), 0, 1) * b, sstep(.022, .006, d) * b, br(3, 3, 53)


def spirale():
    lr = np.log(np.clip(R, .03, 1))
    p = np.mod((A + 2.4 * lr) * 3 / (2 * math.pi), 1)
    e = np.abs(p - .5) * 2
    w = np.clip(1.05 - R, 0, 1) ** .6 * sstep(.04, .22, R)
    x = e / np.maximum(.62 * w, 1e-3)
    poil = norme(br(1, 4, 61, p * 3, lr * 3 + p * 6))
    f = sstep(1, .80, x + (poil - .5) * .5) * sstep(.96, .84, R)
    return np.clip(f + .25 * np.exp(-R * R * 9), 0, 1), np.clip(sstep(.6, .1, x) + np.exp(-R * R * 40), 0, 1), poil * .6 + .5 * (1 - R)


def trait():
    s = np.clip((V + .95) / 1.9, 0, 1)
    w = .20 * s ** .9 * np.clip((1 - s) / .12, 0, 1) ** .5 + 1e-3
    f = np.exp(-(U / w) ** 2 * 1.3) * sstep(0, .25, s) * (np.abs(V) < .95)
    return f, np.exp(-(U / (w * .45)) ** 2) * sstep(.35, .85, s), 1 - s + br(4, 3, 70) * .3


def plume():
    return feuille(.55, 74)


def cercle():
    d = np.minimum(np.abs(R - .93) - .012, np.minimum(np.abs(R - .82) - .006, np.abs(R - .50) - .009))
    for k in range(2):
        P = [(.80 * math.cos(k * math.pi / 3 + i * 2.0944 + math.pi / 6), .80 * math.sin(k * math.pi / 3 + i * 2.0944 + math.pi / 6)) for i in range(3)]
        d = np.minimum(d, traits(list(zip(P, P[1:] + P[:1])), .006))
    t = np.abs(np.mod(A * 36 / (2 * math.pi), 1) - .5) / 36 * 2 * math.pi * R
    d = np.minimum(d, np.where((R > .86) & (R < .90), t - .006, 9))
    for i in range(6):                                       # petites runes entre les pointes
        an = i * math.pi / 3
        c, s = math.cos(an), math.sin(an)
        x, y = (U * c + V * s - .67) / .105, (-U * s + V * c) / .105
        for p, q in GLYPHES[i % 3]:
            p, q = np.array(p), np.array(q)
            e = q - p
            tt = np.clip(((x - p[1]) * e[1] + (-y - p[0]) * e[0]) / (e @ e), 0, 1)
            d = np.minimum(d, np.hypot(x - p[1] - e[1] * tt, -y - p[0] - e[0] * tt) * .105 - .007)
    d = d + (norme(br(5, 4, 80)) - .5) * .008
    f = sstep(.006, -.004, d) * (.55 + .6 * norme(br(3, 4, 81)))
    return np.clip(f + .22 * np.exp(-np.clip(d, 0, 9) / .03) + .05 * (R < .93), 0, 1) * (R < .97), sstep(.0, -.008, d), norme(br(3, 4, 82))


CASES = [lueur, etoile, fumee, flamme, eclat, rune, feuille, entaille, onde, fissures, poussiere, eclair, spirale, trait, plume, cercle]


def atlas():
    img = np.zeros((4 * N, 4 * N, 4), np.float32)
    img[..., 3] = 1
    marge = sstep(1, .955, np.maximum(np.abs(U), np.abs(V)))
    for i, f in enumerate(CASES):
        r, g, b = f()
        y, x = (i // 4) * N, (i % 4) * N
        img[y:y + N, x:x + N, 0] = np.clip(r, 0, 1) * marge
        img[y:y + N, x:x + N, 1] = np.clip(g, 0, 1)
        img[y:y + N, x:x + N, 2] = norme(b)
        log("case", i, f.__name__)
    save_png("T_Particules", img[::-1])
    # apercu : comme dans le jeu, couleurs de feu sur fond sombre
    r, g = img[..., :1], img[..., 1:2]
    c = np.array((1.0, .34, .07)) * (.45 + .75 * g) + np.array((.9, .75, .45)) * g ** 3 * .8
    p = np.concatenate([.05 * (1 - r) + np.clip(c, 0, 1) * r, np.ones_like(r)], 2)
    save_png("particules", p[::-1].astype(np.float32), folder=PREVIEW)


def quad():
    """Carre porteur : ses quatre coins touchent les bords d'un cube de 100, pour que la boite englobante couvre toute la carte."""
    P = np.array([(-50, -50, -50), (50, -50, -50), (50, 50, 50), (-50, 50, 50)], "<f4")
    T = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], "<f4")
    with open(os.path.join(OUT, "SM_Quad.mesh"), "wb") as h:
        h.write(struct.pack("<II", 4, 2))
        for q in (P, np.tile(np.array([(0, 0, 1)], "<f4"), (4, 1)), T, np.ones((4, 4), "<f4")):
            h.write(q.astype("<f4").tobytes())
        h.write(np.array([(0, 1, 2), (0, 2, 3)], "<i4").tobytes())
    log("carre ecrit")


if __name__ == "__main__":
    for w in sys.argv[sys.argv.index("--") + 1:]:
        globals()[w]()
    log("FINI")