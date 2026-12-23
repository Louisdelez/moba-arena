"""Outils communs aux icones des champions 85 a 89 : palettes, flammes, pieces d'un champion. Ne contient aucune icone."""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from sorts_lot80 import *
from sorts_lot80 import u_
from sorts_theodule import seg_
from sorts_lot40 import bloc, forme, trainees

FEUB = [(0, (.003, .010, .045)), (.25, (.020, .10, .50)), (.55, (.06, .40, 1.45)), (.82, (.30, 1.1, 2.3)), (1, (1.2, 2.1, 2.9))]
FEUO = [(0, (.040, .010, .001)), (.25, (.42, .095, .006)), (.55, (1.35, .42, .025)), (.82, (2.1, .95, .11)), (1, (2.5, 1.65, .42))]
FUCHSIA = [(0, (.030, .002, .014)), (.25, (.32, .012, .13)), (.55, (1.25, .10, .62)), (.82, (2.4, .80, 1.6)), (1, (3.0, 2.0, 2.6))]
FEUILLE = [(0, (.004, .016, .003)), (.25, (.040, .15, .015)), (.55, (.30, .80, .070)), (.82, (1.3, 2.0, .45)), (1, (2.6, 2.9, 1.6))]
TURQ = [(0, (.002, .018, .020)), (.25, (.010, .16, .15)), (.55, (.08, .82, .72)), (.82, (.70, 2.1, 1.9)), (1, (2.0, 3.0, 2.8))]
LAGON = [(0, (.002, .012, .026)), (.25, (.008, .11, .22)), (.55, (.05, .60, .90)), (.82, (.60, 1.8, 2.2)), (1, (2.2, 2.9, 3.0))]
AUBE = [(0, (.040, .020, .004)), (.25, (.40, .20, .035)), (.55, (1.35, .88, .26)), (.82, (2.4, 1.95, .95)), (1, (3.0, 2.9, 2.3))]


def flammes(T, p, d, L, w, pal, n=7, seed=0, ouv=26, courbe=.30, k=1.0, ond=.06, queue=.45):
    """Une vraie flamme : n langues parties du meme foyer p dans la direction d (degres), la plus haute au milieu."""
    g = np.random.default_rng(seed)
    p = np.asarray(p, float)
    out = []
    for i in range(n):
        x = (i - (n - 1) / 2) / max((n - 1) / 2, 1)
        a = d + x * ouv + g.normal() * 3
        l = L * (1 - .50 * abs(x) ** 1.2) * g.uniform(.86, 1.10)
        u, v = u_(a), u_(a + 90)
        s = -np.sign(x) if x else g.choice((-1, 1))
        b = p + u_(d + 90) * x * w * 1.1
        out.append(([b, b + u * l * .35 - v * s * courbe * l * .22, b + u * l * .70 + v * s * courbe * l * .10, b + u * l + v * s * courbe * l * .30], [w * .55, w * (1.0 - .25 * abs(x)), w * .55, .004]))
    return feu(T, out, pal, seed, ond, k, 2.4, queue, .5, .95)


def grille_icones(noms, sortie):
    import icones
    icones.bande_(noms, sortie, 5)


def pieces_de(module, n, lo, hi, prep=None):
    """Corps complet du champion, dont on garde les pieces au centre dans la boite."""
    o, T = getattr(module, "champion%d" % n)()
    return morceaux(o + T, lo, hi)
