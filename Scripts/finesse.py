"""Taille utile des images de chaque objet : la camera du jeu montre au plus 3 points d'image par centimetre, meme en 4K. Au-dela, la memoire de la carte graphique se remplit pour rien.

Ecrit Scripts/finesse.json, que art_import lit : {objet: [taille de la couleur et du relief, taille de la matiere]}.
Les champions n'y sont pas : ils se voient de pres dans les menus.
  python finesse.py [dossier des anciennes images]      puis  run_unreal.ps1 -Module art_import -Steps finesse
"""
import json
import os
import re
import struct
import sys

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(ICI), "Saved", "Art")
ANCIEN = sys.argv[1] if len(sys.argv) > 1 else ""
MINI = 3.0          # points par centimetre


def cote(p):
    try:
        with open(p, "rb") as h:
            b = h.read(24)
        return max(struct.unpack(">II", b[16:24]))
    except OSError:
        return 0


def densite(p):
    b = open(p, "rb").read()
    nv, nt = struct.unpack("<II", b[:8])
    q = np.frombuffer(b, "<f4", nv * 8, 8)
    V, U = q[:nv * 3].reshape(-1, 3), q[nv * 6:].reshape(-1, 2)
    T = np.frombuffer(b, "<i4", nt * 3, 8 + nv * 48).reshape(-1, 3)
    a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1)
    d, e = U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]
    return float(np.sqrt(np.abs(d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]).sum() / max(a.sum(), 1e-6)))


D, avant, apres = {}, 0, 0
for f in sorted(os.listdir(ART)):
    m = re.fullmatch(r"T_(.+)_C\.png", f)
    s = os.path.join(ART, "SM_%s.mesh" % m[1]) if m else ""
    if not m or re.fullmatch(r"H\d+B?", m[1]) or not os.path.exists(s):
        continue
    n, d = m[1], densite(s)
    t = min(4096, cote(os.path.join(ART, f)))
    c, vieux = t, cote(os.path.join(ANCIEN, f)) if ANCIEN else 0
    while c > max(512, vieux) and c / 2 * d >= MINI:
        c //= 2
    k = c // 2 if c > 512 else c                    # brillance et creux : la moitie suffit
    avant, apres = avant + 3 * t * t, apres + 2 * c * c + k * k
    if (c, k) != (t, t):
        D[n] = [c, k]
json.dump(D, open(os.path.join(ICI, "finesse.json"), "w"), indent=0, sort_keys=True)
print("%d objets, images : %.0f Mo -> %.0f Mo" % (len(D), avant * 4 / 3 / 2**20, apres * 4 / 3 / 2**20))