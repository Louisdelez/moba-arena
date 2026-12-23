"""Deux signes de plus pour la mini-carte : autel et boutique. Meme fabrication que les autres (ui.py puis cadres.pictos).

Lancer : blender -b --factory-startup -P Art/pictos_carte.py
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
sys.argv = ["blender", "--"]
import numpy as np
import cadres as C
import ui
from ui import axes, poly_np, put, rrect

U, V = axes(128)
U, V = U / 64, V / 64


def croc(s):
    """Croissant : un disque prive d'un autre."""
    return np.maximum(np.hypot(U, V + .02) - .80, .74 - np.hypot(U + s * .30, V + .10))


def g(name, d):
    p = os.path.join(C.OUT, "T_UI_G%s_plat.png" % name)
    if os.path.exists(p):
        os.remove(p)
    put("T_UI_G" + name, 1, .5 - d * 64)


croix, droit = croc(-1), croc(1)
g("Altar", np.minimum.reduce([croix, droit, poly_np(U, V, [(0, -.62), (.25, -.05), (0, .52), (-.25, -.05)]), rrect(U, V - .80, .46, .09, .03)]))
bourse = np.minimum.reduce([np.hypot(U / 1.08, (V - .22)) - .50, rrect(U, V + .36, .20, .13, .03), poly_np(U, V, [(-.34, -.78), (-.10, -.66), (0, -.80), (.10, -.66), (.34, -.78), (.16, -.42), (-.16, -.42)])])
g("Shop", bourse)
src = C.pictos.__code__
liste = [c for c in src.co_consts if isinstance(c, tuple) and "Swords" in c][0]
C.pictos.__code__ = src.replace(co_consts=tuple(("Altar", "Shop") if c is liste else c for c in src.co_consts))
C.pictos()
