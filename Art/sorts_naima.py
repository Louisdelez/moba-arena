"""Les cinq icones de sorts de Naima (256 x 256).

P Ferveur   0 Ruee   1 Garde des lames   2 Duo parfait   3 Etau
Lancer : pool.ps1 'sorts_naima:P 0 1 2 3'   puis   'sorts_naima:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
from icones import *
from icones import PI, S, X, Y
from sorts_theodule import morceaux, recadre, figure, ombre_chinoise, eclat_, seg_, lance

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
CORAIL = [(0, (.040, .003, .003)), (.25, (.34, .025, .012)), (.55, (1.25, .24, .10)), (.82, (2.4, .95, .50)), (1, (3.0, 2.3, 1.6))]
OR = [(0, (.030, .012, .001)), (.25, (.28, .12, .010)), (.55, (1.10, .55, .070)), (.82, (2.1, 1.45, .42)), (1, (2.9, 2.6, 1.6))]
LUNE = [(0, (.006, .008, .030)), (.25, (.050, .070, .220)), (.55, (.34, .42, .95)), (.82, (1.25, 1.35, 2.0)), (1, (2.6, 2.6, 2.9))]
ROSE = [(0, (.030, .002, .016)), (.25, (.26, .012, .10)), (.55, (1.15, .10, .42)), (.82, (2.3, .80, 1.15)), (1, (3.0, 2.2, 2.4))]


LAGON = [(0, (.001, .022, .016)), (.25, (.010, .18, .12)), (.55, (.10, 1.00, .66)), (.82, (.90, 2.1, 1.55)), (1, (2.5, 3.0, 2.7))]


def soeur_(C_, i, s=1.0, tourne=0):
    """Une lame, ramenee a son milieu, pointe vers le haut, plat vers la camera."""
    L = C_.soeur(i)
    z0, z1 = min(getV(q)[:, 2].min() for q in L), max(getV(q)[:, 2].max() for q in L)
    recadre(L, (0, 0, (z0 + z1) / 2), (0, 0, 90 + tourne), s)
    return L


def p():
    """Ferveur : son visage dans la braise, quatre eclats allumes au-dessus d'elle."""
    import h_naima as C_
    o, H_ = C_.champion70()
    b = H_ + morceaux(o, (-28, -30, 140), (28, 22, 178))
    for q in b:                                                                    # cheveux plus noirs : le visage se detache a 40 pixels
        if q.data.materials and q.data.materials[0].name.startswith("crin"):
            K = C_.get_col(q, "peint")
            K[:, :3] *= .30
            C_.set_col(q, "peint", K.astype(np.float32))
    recadre(b, (0, -2, 165.0), (0, 0, -30), 2.55, (0, 0, -8))
    vue(50, 28, -3, 0)
    lumiere((1, .86, .72), 2.7, (1, .22, .10), 4.0, (1, .42, .18), 4.5, (.075, .050, .062))
    im = photo(b)
    T = Toile()
    fond(T, (.014, .004, .010), (.085, .018, .022), (.75, .16, .06), (0, -.1), 1.5, .85, 4)
    g = np.random.default_rng(3)
    L = []
    for i in range(17):                                                            # brasier derriere les epaules
        x = -1.0 + 2.0 * i / 16 + g.uniform(-.05, .05)
        h = .55 + .75 * (1 - abs(x)) + g.uniform(-.12, .18)
        L.append(([(x, -1.15), (x * .96, -.55), (x * .82 + g.uniform(-.08, .08), -1 + h), (x * .80 + g.uniform(-.1, .1), -.72 + h)], [.16, .15, .08, .004]))
    feu(T, L, CORAIL, 5, .07, .9, 2.4, .45, .7, .92)
    sujet(T, im, (1.5, .42, .18), (1.9, .70, .30), 1.35, .95, 1.35)
    L = [([(s * x, -1.1), (s * (x + .02), -.78), (s * (x - .03), -.45 + .1 * k)], [.13, .10, .004]) for s in (1, -1) for k, x in enumerate((.50, .74, .95))]
    feu(T, L, CORAIL, 9, .06, 1.0, 2.6, .35, .5, .95)
    for i, x in enumerate((-.63, -.23, .23, .63)):                                      # les quatre coups
        c = np.array((x, .80 - .16 * abs(x) ** 1.5))
        halo(T, c, .17, (1.9, .55, .22), .8, 1.6)
        feu(T, [([c + (0, -.15), c + (.012, -.01), c + (0, .17)], [.075, .066, .002])], CORAIL, 12 + i, .02, 1.0, 3, .1, .5)
    etincelles(T, 44, (0, -.6), 1.5, CORAIL, 6, 90, .7, .0055, .06, 2.4, .2)
    fini(T, "p70_P")


def a0():
    """Ruee : la lame traverse sa cible de part en part."""
    import h_naima as C_
    base()
    C_.matieres_()
    o = soeur_(C_, 0, 1.38)
    pose(o, (2, 0, 2), (0, 47, 0))
    vue(43, 30)
    lumiere((1, .93, .82), 3.0, (1, .30, .10), 9, (1, .66, .20), 9, (.08, .06, .08))
    im = photo(o)
    T = Toile()
    u, n = np.array((.731, .682)), np.array((-.682, .731))
    fond(T, (.020, .008, .003), (.120, .048, .010), (.95, .42, .06), (.3, .25), 1.5, .85, 6, (43,))
    g = np.random.default_rng(4)
    L = []
    for i in range(13):
        q = n * g.uniform(-.34, .34) - u * g.uniform(.0, .25)
        L.append(([q, q - u * .5 + n * g.normal() * .03, q - u * 1.0 + n * g.normal() * .05, q - u * 1.9], [.02, .075, .06, .01]))
    feu(T, L, OR, 4, .05, .95, 2.0, .45, .5, .85)
    c = u * .10
    for R, k in ((.44, 1.3), (.66, 1.0), (.90, .7)):                                  # l'air s'ouvre en anneaux autour du fer
        anneau(T, c + u * (.30 - .5 * (R - .44)), R, .075, (1.0, .50, .12), .34, k, 3, .45, 133)
    sujet(T, im, (2.6, 1.0, .4), (2.8, 1.8, .6), 1.45, .95, 1.35)
    eclat_(T, u * .98, .30, (2.8, 1.9, .7), 1.0)
    etincelles(T, 46, tuple(c), 1.0, OR, 6, None, .5, .006, .10, 2.4, .25)
    fini(T, "p70_0")


def a1():
    """Garde des lames : les soeurs se rangent en eventail devant elle, puis balaient."""
    import h_naima as C_
    base()
    C_.matieres_()
    o = []
    for j, i in enumerate((4, 2, 0, 1, 3)):
        L = soeur_(C_, i, .98)
        a = (j - 2) * 34
        q = math.radians(a)
        pose(L, (math.sin(q) * 38, 2.5 * abs(j - 2), math.cos(q) * 38 - 32), (0, a, 0))
        o += L
    vue(50, 30, 0, 0)
    lumiere((.86, .90, 1), 3.0, (.35, .45, 1), 9, (.75, .55, 1), 8, (.055, .065, .13))
    im = photo(o)
    T = Toile()
    c = (0, -.62)
    fond(T, (.004, .006, .020), (.022, .030, .095), (.20, .26, .70), c, 1.5, 1.0, 8)
    halo(T, c, .8, (.45, .55, 1.5), .9, 1.7)
    arc(T, c, 1.36, 178, 20, .30, LUNE, 1.0, 0, 4, .9, 1.0, .8)
    sujet(T, im, (.7, .9, 2.4), (1.5, 1.2, 2.6), 1.45, .9, 1.3)
    arc(T, c, .82, 188, -12, .16, LUNE, .92, 0, 7, 1.15, 1.2, .9)
    arc(T, c, .52, 200, -24, .10, LUNE, .92, 0, 9, .9, 1.0, .8)
    halo(T, c, .30, (2.0, 2.2, 2.8), 1.1, 1.6)
    etincelles(T, 30, c, 1.4, LUNE, 5, 90, .8, .005, .07, 2.2, .4)
    fini(T, "p70_1")


def a2():
    """Duo parfait : deux lames, un trait qui claque entre elles et saisit celui du milieu."""
    import h_naima as C_
    base()
    C_.matieres_()
    A_, B_ = soeur_(C_, 1, 1.12), soeur_(C_, 3, 1.16)
    pose(A_, (-21, 0, 3), (0, -11, 0))
    pose(B_, (21, 0, -3), (0, 169, 0))
    o = A_ + B_
    vue(47, 30)
    lumiere((1, .86, .92), 2.9, (1, .15, .45), 9, (1, .35, .60), 9, (.085, .045, .085))
    im = photo(o)
    T = Toile()
    fond(T, (.012, .003, .014), (.070, .012, .055), (.55, .05, .26), (0, 0), 1.5, .8, 9, "rayons")
    halo(T, (0, 0), .62, (1.5, .20, .65), .9, 1.7)
    sujet(T, im, (2.6, .5, 1.2), (2.8, .9, 1.5), 1.50, .95, 1.35)
    for (y0, y1), sd, w in (((.10, -.08), 3, .017), ((.52, .30), 5, .010), ((-.34, -.52), 8, .010)):
        foudre(T, (-.40, y0), (.40, y1), (1.0, .26, .52), w, sd, 3, .13, 1.0)
    halo(T, (0, .0), .20, (2.4, 1.1, 1.6), .55, 1.6)
    etincelles(T, 30, (0, 0), .9, ROSE, 7, None, .5, .0055, .07, 2.3, .2)
    fini(T, "p70_2")


def a3():
    """Etau : un mur de lames plantees en cercle se referme."""
    import h_naima as C_
    base()
    C_.matieres_()
    o = []
    n = 8
    for i in range(n):
        a = (i + .5) * TAU_ / n
        L = soeur_(C_, i % 5, .92, 0)
        pose(L, (0, 0, 0), (180, 0, 0))                                            # pointe en bas : plantees
        pose(L, (0, 0, 27), (17, 0, 0))
        pose(L, (0, 0, 0), (0, 0, 0))
        for q in L:
            P = getV(q) + (0, -46, 0)
            c, s = math.cos(a), math.sin(a)
            setV(q, np.stack([P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c, P[:, 2]], 1))
        o += L
    vue(63, 32, 30, 0, (0, 0, 14))
    lumiere((1, .92, .84), 2.8, (.05, 1, .60), 8, (.15, 1, .70), 8, (.045, .080, .070))
    arr, av = [q for q in o if getV(q)[:, 1].mean() > -6], [q for q in o if getV(q)[:, 1].mean() <= -6]
    ia, iv = photo(arr), photo(av)
    T = Toile()
    c = (0, -.20)
    fond(T, (.001, .012, .010), (.008, .062, .046), (.05, .52, .34), c, 1.5, .9, 7)
    halo(T, c, .75, (.12, 1.4, .85), .8, 1.9, .55)
    anneau(T, c, .78, .10, (.14, 1.0, .62), .52, 1.4, 3, .5)
    anneau(T, c, .46, .05, (.24, 1.0, .70), .52, .9, 5, .5)
    sujet(T, ia, (.4, 2.0, 1.4), (.6, 2.4, 1.7), 1.15, .8, 1.25)
    L = [([(x, -.34), (x * .70, -.02 - .15 * abs(x)), (x * .25, .62 - .9 * abs(x))], [.11, .10, .003]) for x in np.linspace(-.50, .50, 9)]
    feu(T, L, LAGON, 6, .05, .75, 2.6, .4, .5, .75)
    sujet(T, iv, (.5, 2.6, 1.8), (.9, 2.8, 2.0), 1.40, .9, 1.3)
    etincelles(T, 34, c, 1.1, LAGON, 9, 90, .9, .0055, .07, 2.3, .3)
    fini(T, "p70_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, ["p70_P", "p70_0", "p70_1", "p70_2", "p70_3"], "sorts_p70")
