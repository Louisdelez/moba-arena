"""Bouton de la camera, a gauche de la mini-carte : camera et cadenas ferme (T_UI_GCamV), camera et cadenas ouvert (T_UI_GCamL).

Meme fabrication que les autres signes (ui.py puis cadres.pictos).
Lancer : blender -b --factory-startup -P Art/pictos_camera.py
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
sys.argv = ["blender", "--"]
import numpy as np
import cadres as C
from ui import axes, poly_np, put, rrect

U, V = axes(128)
U, V = U / 64, V / 64


def un(*L):
    return np.minimum.reduce(L)


def ote(a, *L):
    for b in L:
        a = np.maximum(a, -b)
    return a


def rond(x, y, r):
    return np.hypot(U - x, V - y) - r


# Une camera de cinema vue de cote : deux bobines, un corps, un pare-soleil qui s'evase
bobines = un(ote(rond(-.62, -.56, .28), rond(-.62, -.56, .10)), ote(rond(-.04, -.60, .33), rond(-.04, -.60, .13)))
corps = rrect(U + .32, V - .10, .60, .40, .10)
soleil = poly_np(U, V, [(.34, .02), (.88, -.34), (.88, .50), (.34, .22)])
camera = un(bobines, corps, soleil)


def cadenas(bOuvert):
    """L'anse ouverte est relevee, et son pied droit ne touche plus la boite."""
    x, y, h = .48, .62, .20 if bOuvert else 0
    boite = rrect(U - x, V - y - .06, .42, .30, .07)
    trou = un(rond(x, y + .02, .085), rrect(U - x, V - y - .14, .04, .12, .02))
    haut = y - .22 - h
    anse = np.maximum(np.abs(rond(x, haut, .245)) - .085, V - haut)
    pieds = [rrect(U - x + .245, V - haut - .10 - h / 2, .085, .12 + h / 2, .02)]
    if not bOuvert:
        pieds.append(rrect(U - x - .245, V - haut - .10, .085, .12, .02))
    plein = un(rond(x, haut, .33), rrect(U - x, V - haut - .10 - h / 2, .33, .12 + h / 2, .02))
    return ote(un(boite, anse, *pieds), trou), un(boite, plein)


for nom, b in (("CamV", False), ("CamL", True)):
    plein, contour = cadenas(b)
    d = un(ote(camera, contour - .09), plein)       # un filet vide detache le cadenas de la camera
    p = os.path.join(C.OUT, "T_UI_G%s_plat.png" % nom)
    if os.path.exists(p):
        os.remove(p)
    put("T_UI_G" + nom, 1, .5 - d * 64)

src = C.pictos.__code__
liste = [c for c in src.co_consts if isinstance(c, tuple) and "Swords" in c][0]
C.pictos.__code__ = src.replace(co_consts=tuple(("CamV", "CamL") if c is liste else c for c in src.co_consts))
C.pictos()
