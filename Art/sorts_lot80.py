"""Outils communs aux icones des champions 80 a 84 : palettes, cadrage, pieces d'un champion. Ne contient aucune icone."""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y
from sorts_lot40 import A3, TAU_, fleche, lance, net, rampe_, rot2, scene, terrain
from sorts_theodule import bulles, eclat_, morceaux, recadre

I.vecu = sys.modules["vecu"]
JAUNE = [(0, (.030, .014, .001)), (.25, (.30, .13, .010)), (.55, (1.15, .62, .06)), (.82, (2.1, 1.5, .36)), (1, (2.9, 2.6, 1.5))]
ORANGE = [(0, (.030, .006, .001)), (.25, (.32, .055, .004)), (.55, (1.25, .33, .020)), (.82, (2.3, 1.05, .16)), (1, (2.9, 2.2, 1.0))]
VERT = [(0, (.002, .018, .008)), (.25, (.012, .16, .060)), (.55, (.10, .82, .32)), (.82, (.80, 2.0, 1.0)), (1, (2.2, 2.9, 2.2))]
VIOLET = [(0, (.012, .003, .030)), (.25, (.11, .022, .28)), (.55, (.52, .13, 1.15)), (.82, (1.5, .70, 2.4)), (1, (2.6, 2.0, 3.0))]
BLEU = [(0, (.003, .008, .028)), (.25, (.022, .080, .30)), (.55, (.12, .46, 1.20)), (.82, (.85, 1.5, 2.3)), (1, (2.2, 2.6, 2.9))]
ROSE = [(0, (.028, .003, .014)), (.25, (.28, .020, .11)), (.55, (1.10, .16, .46)), (.82, (2.2, .85, 1.4)), (1, (2.9, 2.1, 2.5))]
ROUGE = [(0, (.030, .002, .001)), (.25, (.30, .012, .006)), (.55, (1.15, .095, .040)), (.82, (2.2, .55, .20)), (1, (2.9, 2.0, 1.3))]


def u_(a):
    return np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))


def boite(o):
    P = np.concatenate([getV(q) for q in o])
    return P.min(0), P.max(0)


def cadre_(o, r=(0, 0, 0), taille=100.0, loc=(0, 0, 0)):
    """Centre les pieces, les tourne, et regle leur plus grande dimension vue de face."""
    a, b = boite(o)
    recadre(o, (a + b) / 2, r)
    a, b = boite(o)
    s = taille / max(b[0] - a[0], b[2] - a[2])
    return recadre(o, (a + b) / 2, (0, 0, 0), s, loc)


def flux(T, c, n, R0, R1, pal, seed=0, tour=140, w=.06, k=1.0, sens=1, ecr=1.0, queue=.3):
    """Courants qui s'enroulent vers le point c."""
    g = np.random.default_rng(seed)
    L = []
    for i in range(n):
        a = 360 * i / n + g.uniform(-16, 16)
        t = np.linspace(0, 1, 9)
        r = R0 + (R1 - R0) * t ** 1.2 * g.uniform(.85, 1.15)
        q = np.radians(a + sens * tour * t)
        L.append((np.stack([c[0] + np.cos(q) * r, c[1] + np.sin(q) * r * ecr], 1), w * g.uniform(.6, 1.15) * np.array([.5, 1, 1, .8, .5, .1])))
    feu(T, L, pal, seed, .04, k, 2.4, queue, .5, .9)


def poussieres(T, n, c, R, coul, seed=0, r=(.006, .022), k=1.0):
    """Grains de lumiere ronds et doux."""
    g = np.random.default_rng(seed)
    for _ in range(n):
        p = np.asarray(c, float) + g.normal(size=2) * R * .55
        e = r[0] + (r[1] - r[0]) * g.random() ** 2
        q = np.hypot(X - p[0], Y - p[1]) / e
        T.ajoute((np.exp(-q ** 2) * 1.5 + np.exp(-q * .8) * .25) * k * g.uniform(.5, 1.1), coul)