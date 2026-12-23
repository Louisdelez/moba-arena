"""Les cinq icones de sorts de Moussa (256 x 256).

P Laine chargee   0 Roulade d'orage   1 Carapace electrique   2 Defi du tambour   3 Quatre tonnerres
Lancer : pool.ps1 'sorts_moussa:P 0 1 2 3'   puis   'sorts_moussa:planche'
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
A3 = lambda *q: np.array(q, float)
BLEU = [(0, (.002, .008, .034)), (.25, (.020, .080, .30)), (.55, (.14, .52, 1.35)), (.82, (.95, 1.65, 2.4)), (1, (2.6, 2.9, 3.0))]
VIOLET = [(0, (.014, .004, .036)), (.25, (.12, .040, .32)), (.55, (.52, .26, 1.30)), (.82, (1.45, 1.10, 2.4)), (1, (2.8, 2.6, 3.0))]
CUIVRE = [(0, (.030, .008, .002)), (.25, (.32, .090, .020)), (.55, (1.25, .46, .11)), (.82, (2.3, 1.30, .48)), (1, (3.0, 2.5, 1.6))]
JAUNE = [(0, (.030, .020, .002)), (.25, (.30, .20, .020)), (.55, (1.25, .95, .16)), (.82, (2.4, 2.1, .85)), (1, (3.0, 3.0, 2.2))]


def p():
    """Laine chargee : une toison ronde comme un nuage d'orage, et l'orage dedans."""
    import h_moussa as C_
    base()
    C_.matieres_()
    M.setdefault("sombre", M["cuirb"])
    g = np.random.default_rng(4)
    o = []
    for i, (x, z, r) in enumerate(((0, 2, 21), (-19, -3, 15), (20, -4, 15.5), (-9, 14, 13.5), (11, 15, 13), (0, -12, 14))):      # le nuage : six boules de laine
        o += C_.boucles([(x - r * .35, 2, z), (x, -2, z + 1), (x + r * .35, 2, z)], r * .92, 700, 40, 5.6, 2.35, C_.LAINE0 * 2.6, C_.LAINE1 * 2.0, 11 + i, "head", (.9, 1.1, .9), .9, bas_=-1.1, teinte=lambda q, i=i: C_.charge_(q, i))
    pose(o, (0, 0, 1), (0, 0, 0), 1.06)
    vue(50, 30, 4, 0)
    lumiere((.90, .95, 1), 3.4, (.20, .50, 1), 11, (.45, .75, 1), 11, (.060, .080, .15))
    im = photo(o)
    T = Toile()
    fond(T, (.003, .005, .016), (.014, .030, .090), (.14, .34, .95), (0, 0), 1.5, .95, 4)
    halo(T, (0, .05), .95, (.20, .60, 1.7), .7, 1.9)
    for p0, p1, sd, w in (((-.10, -.30), (-.42, -1.10), 3, .018), ((.16, -.30), (.34, -1.12), 6, .018), ((.55, .10), (1.10, .42), 9, .012), ((-.55, .10), (-1.12, .38), 12, .012)):
        foudre(T, p0, p1, (.30, .66, 1.0), w, sd, 4, .13, 1.35)
    sujet(T, im, (.5, 1.4, 2.8), (.9, 1.7, 2.8), .66, .95, 1.45)
    for p0, p1, sd, w in (((-.66, .20), (.10, .02), 21, .016), ((.02, .06), (.66, .26), 25, .016), ((-.20, .42), (.30, -.34), 31, .013)):      # etincelles qui courent dessus
        foudre(T, p0, p1, (.36, .72, 1.0), w * .8, sd, 3, .17, 1.15)
    halo(T, (.04, .05), .14, (1.0, 1.9, 3.0), .7, 1.6)
    etincelles(T, 34, (0, 0), 1.2, BLEU, 6, None, .5, .0055, .06, 2.4, .5)
    fini(T, "p78_P")


def corne_(C_, s=1.0):
    """La corne vue de profil, ses cercles de cuivre et son bout ferre, centree."""
    q, P, r = C_.corne_spirale(1, (0, 0, 0), -.30, 1.42 * TAU_, 10.2, 4.0, 0, 5.5, 4.3, "spire")
    L = [q]
    for t in (.07, .30, .50, .69):
        i = int(t * (len(P) - 1))
        d = C_.unit(P[i + 1] - P[i - 1])
        k = r[i] * 1.06
        L.append(C_.net(C_.tube([P[i] - d * 1.1, P[i] - d * .85, P[i] + d * .85, P[i] + d * 1.1], [k, k * 1.13, k * 1.13, k], 14, M["cuivre"]), 24))
    d = C_.unit(P[-1] - P[-4])
    L.append(C_.net(C_.tube([P[-12], P[-8], P[-4], P[-1] + d], [r[-12] * 1.35, r[-8] * 1.4, r[-4] * 1.5, .06], 9, M["cuivre"]), 22))
    recadre(L, (2, 0, 0), (0, 0, -90), s)
    return L


def a0():
    """Roulade d'orage : sa corne devient une roue qui laboure le sol."""
    import h_moussa as C_
    base()
    C_.matieres_()
    M.setdefault("sombre", M["cuirb"])
    o = corne_(C_, 2.75)
    pose(o, (0, 0, 0), (0, 40, 0))
    pose(o, (8, 0, 3), (0, 0, 16))
    vue(50, 30, 2, 0)
    lumiere((.96, .94, 1), 3.4, (.45, .30, 1), 10, (.45, .70, 1), 10, (.080, .070, .13))
    im = photo(o)
    T = Toile()
    c = np.array((.16, .06))
    fond(T, (.008, .004, .020), (.046, .022, .110), (.42, .24, .95), tuple(c), 1.5, .95, 6)
    arc(T, c, 1.02, 250, 20, .22, VIOLET, 1.0, 0, 4, .75, 1.3, .85)
    arc(T, c, .93, 95, -120, .18, VIOLET, 1.0, 0, 7, .85, 1.0, .75)
    g = np.random.default_rng(3)
    L = []
    for i in range(10):                                                            # terre et eclairs arraches derriere la roue
        y = -.86 + .10 * i
        L.append(([(.05, -.78 + .02 * i), (-.45, y + .02), (-.95, y + .16 + g.normal() * .05), (-1.4, y + .34)], [.03, .09, .07, .005]))
    feu(T, L, VIOLET, 5, .07, .72, 2.4, .45, .35, .9)
    sujet(T, im, (1.3, 1.0, 2.8), (1.2, 1.6, 2.8), .84, .95, 1.4)
    halo(T, c, .13, (1.3, 1.5, 3.0), .7, 1.6)
    for p0, p1, sd in (((-.30, -.82), (-1.1, -.98), 4), ((.30, -.90), (1.05, -.98), 8), ((.10, -.88), (-.62, -.42), 12)):
        foudre(T, p0, p1, (.55, .45, 1.0), .013, sd, 4, .12, 1.15)
    etincelles(T, 44, (-.1, -.8), 1.1, VIOLET, 6, 155, .5, .006, .09, 2.4, .1)
    fini(T, "p78_0")


def a1():
    """Carapace electrique : son visage dans une cage d'eclairs, les coups repartent."""
    import h_moussa as C_
    o, H_ = C_.champion78()
    b = H_ + morceaux(o, (-34, -34, 128), (34, 30, 172))
    recadre(b, (0, -5, 169), (0, 0, 30), 2.05, (0, 0, -5))
    vue(52, 30, 0, 0)
    lumiere((.97, 1, .95), 3.2, (.20, .95, .40), 8, (.40, 1, .55), 8, (.055, .080, .070))
    im = photo(b)
    T = Toile()
    fond(T, (.002, .012, .005), (.012, .062, .026), (.10, .56, .20), (0, 0), 1.4, .9, 8)
    halo(T, (0, 0), .85, (.16, 1.1, .40), .5, 2.0)
    sujet(T, im, (.6, 2.0, .9), (.9, 2.2, 1.2), .50, .95, 1.5)
    q = np.hypot(X, Y)
    T.ajoute(sstep(.97, .90, q) * sstep(.62, .95, q) * (.15 + .4 * np.clip(.5 + bruit(X * 4, Y * 4, 3, 5), 0, 1)), (.14, .90, .34))
    g = np.random.default_rng(6)
    for i in range(9):                                                              # la cage
        a = i * TAU_ / 9 + .2
        b_ = a + TAU_ / 9 * 1.15
        foudre(T, (math.cos(a) * .93, math.sin(a) * .93), (math.cos(b_) * .93, math.sin(b_) * .93), (.26, 1.0, .42), .013, 40 + i, 2, .13, 1.1)
    for a in (200, 330, 75):                                                       # trois coups renvoyes
        d = A3(math.cos(math.radians(a)), math.sin(math.radians(a)))
        eclat_(T, d * .93, .19, (1.4, 2.8, 1.6), .8, (a, a + 40, a - 40), .30)
    etincelles(T, 30, (0, 0), 1.3, [(0, (0, .01, .004)), (.25, (.015, .11, .04)), (.55, (.14, .85, .32)), (.82, (1.0, 2.0, 1.2)), (1, (2.6, 3, 2.7))], 6, None, .5, .0055, .07, 2.3, .65)
    fini(T, "p78_1")


def a2():
    """Defi du tambour : la mailloche s'abat sur la peau, tout le monde se retourne."""
    import h_moussa as C_
    base()
    C_.matieres_()
    M.setdefault("sombre", M["cuirb"])
    o = C_.tambour(11.0, 7.5, 3)
    pose(o, (0, 0, 0), (0, 0, 10), 3.0)
    pose(o, (-4, 0, -27), (0, 0, 0))
    m = C_.mailloche(0)
    recadre(m, (0, 0, 61.5), (0, 0, 20), 1.35)
    pose(m, (-2, -3, -1.0), (22, 142, 0))
    vue(50, 32, 27, 0)
    lumiere((1, .90, .78), 3.2, (1, .42, .10), 9, (1, .62, .22), 9, (.095, .070, .060))
    im = photo(o + m)
    T = Toile()
    c = np.array((-.06, .02))
    fond(T, (.014, .005, .003), (.085, .030, .012), (.90, .38, .07), tuple(c), 1.5, .95, 5, "rayons")
    for R, k in ((.62, 1.5), (.90, 1.2), (1.22, .85)):                                # le son
        anneau(T, c, R, .075, (1.0, .52, .14), .80, k, 3, .35)
    sujet(T, im, (2.6, 1.1, .3), (2.8, 1.5, .5), .82, .95, 1.4)
    eclat_(T, c + (0, -.04), .25, (2.8, 1.9, .8), .9, (12, 60, 120, 168, 200, 340), .42)
    anneau(T, c + (0, -.05), .38, .040, (1.0, .70, .28), .46, 1.4, 5, .3)
    etincelles(T, 40, tuple(c), 1.1, CUIVRE, 6, 90, .9, .006, .08, 2.4, .1)
    fini(T, "p78_2")


def a3():
    """Quatre tonnerres : les deux mailloches s'ecrasent, quatre eclairs tombent."""
    import h_moussa as C_
    base()
    C_.matieres_()
    M.setdefault("sombre", M["cuirb"])
    o = []
    for s in (1, -1):
        m = C_.mailloche(0)
        recadre(m, (0, 0, 47), (0, 0, 15), 1.42)
        pose(m, (s * 17.5, -4 * s, -19), (0, 180 - s * 27, 0))
        o += m
    vue(50, 32, 8, 0)
    lumiere((1, .97, .86), 3.1, (1, .85, .25), 9, (1, .90, .35), 9, (.085, .080, .095))
    im = photo(o)
    T = Toile()
    c = np.array((0, -.62))
    fond(T, (.008, .007, .014), (.050, .042, .072), (.70, .56, .14), tuple(c), 1.5, .95, 9, "rayons")
    for i, (x, x1) in enumerate(((-.86, -.80), (-.30, -.26), (.30, .26), (.86, .80))):
        foudre(T, (x, 1.12), (x1, -.70 + .10 * (i in (1, 2))), (1.0, .78, .16), .026 if i in (0, 3) else .018, 4 + i * 5, 5, .085, 1.2)
    fumee(T, np.clip(1.2 * np.exp(-((X / 1.0) ** 2 + ((Y + .86) / .24) ** 2)), 0, 1), (.034, .028, .030), (.46, .36, .18), 5, 1.4, op=.92)
    for R, k in ((.55, 1.4), (.90, 1.1)):
        anneau(T, c, R, .07, (1.0, .80, .26), .34, k, 3, .4)
    sujet(T, im, (2.4, 1.9, .6), (2.6, 2.1, .7), .84, .95, 1.4)
    for x in (-.80, .80):
        eclat_(T, np.array((x, -.72)), .20, (2.8, 2.4, 1.0), .9, (90, 40, 140), .30)
    etincelles(T, 46, tuple(c), 1.2, JAUNE, 6, 90, .9, .006, .08, 2.4, .1)
    fini(T, "p78_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, ["p78_P", "p78_0", "p78_1", "p78_2", "p78_3"], "sorts_p78")
