"""T_Bruit : le bruit des sols en une image qui se repete, 64 mailles sur 2048 points.

r, g : deux bruits de quatre octaves (les memes poids que la formule b() des matieres) ; b, a : pente du premier sur 0,16 maille, en x et en y (vagues de l'eau).

Lancer : <python de Blender> Art/bruits.py
"""
import os
import struct
import zlib

import numpy as np

SORTIE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Saved", "Art", "T_Bruit.png")
N, C = 64, 2048


def valeur(r, x, y, n):
    """Bruit de valeurs adouci, de periode n mailles."""
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = r[j % n, i % n], r[j % n, (i + 1) % n], r[(j + 1) % n, i % n], r[(j + 1) % n, (i + 1) % n]
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def bruit(graine):
    g = np.random.default_rng(graine)
    oct_ = [(k, p, d, g.random((N * k, N * k))) for k, p, d in ((1, .5, 0), (2, .27, 7), (4, .15, 3), (9, .08, 1))]
    return lambda x, y: sum(p * valeur(r, x * k + d, y * k + d, N * k) for k, p, d, r in oct_)


def png(f, A):
    h, w = A.shape[:2]
    raw = np.concatenate([np.zeros((h, 1), np.uint8), A.reshape(h, -1)], 1).tobytes()
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    with open(f, "wb") as o:
        o.write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 6)) + ch(b"IEND", b""))


if __name__ == "__main__":
    t = (np.arange(C) + .5) * N / C
    X, Y = np.meshgrid(t, t)
    b1, b2 = bruit(11), bruit(23)
    a = b1(X, Y)
    A = np.stack([a, b2(X, Y), (b1(X + .16, Y) - a) * 2 + .5, (b1(X, Y + .16) - a) * 2 + .5], -1)
    print("moyennes", A.mean((0, 1)).round(3), "ecarts", A.std((0, 1)).round(3), "bornes", A.min((0, 1)).round(3), A.max((0, 1)).round(3))
    png(SORTIE, (np.clip(A, 0, 1) * 255 + .5).astype(np.uint8))
    print("ecrit", SORTIE)
