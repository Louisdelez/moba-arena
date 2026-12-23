"""Outils communs aux icones des champions 30 a 34 : couleurs, fonds, lancement. Ne contient aucune icone."""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import lot30 as L30
import armes
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
A3 = L30.A3
unit = L30.unit


def rampe_(c, froid=.35):
    """Rampe d'energie : bord tres sombre et sature, milieu pur, coeur presque blanc."""
    c = np.asarray(c, float) / max(c)
    f = c ** 1.8
    return [(0, tuple(f * .03)), (.25, tuple(f * .30)), (.55, tuple(c ** 1.25 * .95)), (.82, tuple(c * 1.6 + .25)), (1, tuple(c * 1.6 + 1.0))]


def socle(accent, **mats_):
    """Matieres communes : metaux d'arme, noir, lueurs."""
    base(sombre=((.020, .018, .028), dict(rough=.45, lo=.5, hi=1.8, edge=1.6)), lueur=(accent, dict(glow=1, hi=1.7)), eclat=((1, 1, 1), dict(glow=1)), **mats_)
    nacre("crin", 1.0, .32)


def cercle(c, r, n=41, y=None, a0=0.0, a1=TAU_):
    a = np.linspace(a0, a1, n)
    return np.stack([c[0] + np.cos(a) * r, np.full(n, c[1]), c[2] + np.sin(a) * r], 1)


def rot2(a):
    a = math.radians(a)
    return np.array((math.cos(a), math.sin(a)))


def fleche(T, c, R, a0, a1, w, coul, k=1.0, seed=0, tete=.13, **kw):
    """Arc termine par une pointe de fleche : le sens de rotation se lit d'un coup d'oeil."""
    arc(T, c, R, a0, a1, w, coul, 1.0, 0, seed, k, 1.0, .85, **kw)
    s = 1 if a1 > a0 else -1
    p = np.asarray(c, float) + R * rot2(a1)
    t = rot2(a1 + 90 * s)
    n = rot2(a1)
    P = [p - n * tete, p + t * tete * 1.45, p + n * tete]
    D = np.full((S, S), -9., np.float32)
    for (a, b) in ((P[0], P[1]), (P[1], P[2]), (P[2], P[0])):
        e = (b - a) / (np.linalg.norm(b - a) + 1e-9)
        D = np.maximum(D, (X - a[0]) * e[1] * s - (Y - a[1]) * e[0] * s)
    m = sstep(.008, -.008, D)
    T.couvre(np.asarray(I.rampe(np.full((S, S), .86), coul if isinstance(coul, list) else rampe_(coul))), m)
    T.ajoute(np.clip(I.flou(m, 8) - m * .6, 0, 1) * .6, (coul[2][1] if isinstance(coul, list) else coul))


def silhouette(cx=0.0, cy=0.0, s=1.0, bras=0.0):
    """Masque d'un buste humain de face (tete, cou, epaules) ; bras : ecart des bras."""
    x, y = (X - cx) / s, (Y - cy) / s
    m = sstep(1.05, .95, np.hypot(x / .165, (y - .52) / .205))
    l_ = np.interp(y, [-1.2, -.75, -.30, -.08, .08, .17, .24, .42], [.34, .36, .42, .47, .43, .26, .095, .080])
    m = np.maximum(m, sstep(.015, -.015, np.abs(x) - l_) * (y < .42))
    if bras:
        m = m * (1 - sstep(.030, .010, np.abs(np.abs(x) - .30 - .03 * (y + .5))) * sstep(-.18, -.26, y))
    return I.flou(m.astype(np.float32), 2)


def lance(SORTS, num):
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p%d_%s" % (num, q) for q in "P0123"], "sorts_p%d" % num, 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
