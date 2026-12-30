# Finit le ciel choisi : agrandi deux fois, puis les fils de la Tisseuse tendus des grands arbres jusqu'au-dessus des nuages.
#   python ciel_fils.py D:\Film\ciel_essais\peint_2.png D:\Film\ciel.png
import sys

import cv2
import numpy as np

im = cv2.imread(sys.argv[1])
h, l = im.shape[:2]
K = 2
im = cv2.resize(im, (l * K, h * K), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
H, L = im.shape[:2]
r = np.random.default_rng(4)
S = 2
c = np.zeros((H * S, L * S), np.float32)
#   depart (dans un arbre), arrivee (hors de l'image), fleche, epaisseur, force
for x0, y0, x1, y1, f, e, fo in ((303, 672, 1230, -30, 60, 5, 1.0), (1462, 575, 640, -30, 52, 5, 0.9), (1094, 722, 1500, -30, 30, 3, 0.6), (138, 725, 520, -30, 20, 2, 0.45)):
    u = np.linspace(0, 1, 400)
    px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 4 * f * u * (1 - u)
    p = np.stack([px, py], 1) * K * S
    for i in range(399):
        a = fo * min(1, u[i] * 9 + 0.1)
        cv2.line(c, tuple(p[i].astype(int)), tuple(p[i + 1].astype(int)), a, e, cv2.LINE_AA)
    for _ in range(9):
        i = r.integers(30, 380)
        q = (p[i] + [r.uniform(-8, 8), r.uniform(30, 130)]).astype(int)
        cv2.line(c, tuple(p[i].astype(int)), tuple(q), 0.28 * fo, 1, cv2.LINE_AA)
c = cv2.resize(c, (L, H), interpolation=cv2.INTER_AREA)
y, x = np.mgrid[0:H, 0:L].astype(np.float32)
lum = 0.42 + 0.58 * np.exp(-np.hypot(x - 605 * K, y - 305 * K) / (420 * K))
a = ((c * 0.75 + cv2.GaussianBlur(c, (0, 0), 7) * 0.7) * lum)[..., None]
im = im + a * np.array([200, 176, 150], np.float32)
im += cv2.GaussianBlur(r.normal(0, 5, im.shape).astype(np.float32), (0, 0), 1.2)      # grain de toile : evite les bandes
cv2.imwrite(sys.argv[2], np.clip(im, 0, 255).astype(np.uint8))
