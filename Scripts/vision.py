"""Murs qui arretent la vue, calcules depuis layout.py : Content/Moba/Donnees/murs.bin (304 x 192 cases de 50 cm).

0 = la vue passe, 1 = mur (ilots, parapets, bord de la carte). Les gouffres derriere les Nexus sont du vide : on voit par-dessus.
Relancer apres tout changement du plan : python Scripts/vision.py
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import layout as L

W, H, C = 304, 192, 50.0
X, Y = np.meshgrid(L.MIN_X + (np.arange(W) + .5) * C, L.MIN_Y + (np.arange(H) + .5) * C)


def dedans(poly):
    r = np.zeros(X.shape, bool)
    ax, ay = poly[-1]
    for bx, by in poly:
        if ay != by:
            r ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
        ax, ay = bx, by
    return r


M = ~dedans(L.OUTER)
for n, p in L.ISLANDS:
    if n not in L.CHASMS:
        M |= dedans(p)
for p in L.RAMPARTS:
    M |= dedans(p)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Moba", "Donnees")
os.makedirs(out, exist_ok=True)
M.astype(np.uint8).tofile(os.path.join(out, "murs.bin"))
print("murs : %d cases sur %d" % (M.sum(), M.size))
if len(sys.argv) > 1:
    for y in range(0, H, 6):
        print("".join("#" if M[y, x] else "." for x in range(0, W, 3)))