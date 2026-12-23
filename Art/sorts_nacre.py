"""Les cinq icones de sorts de Nacre (256 x 256).

P Longue vie   0 Vague de coquillages   1 Repli   2 Courant   3 Dome de nacre
Lancer : pool.ps1 'sorts_nacre:P 0 1 2 3'   puis   'sorts_nacre:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
from icones import *
from icones import PI, S, X, Y
from sorts_theodule import morceaux, recadre, figure, ombre_chinoise, eclat_, seg_, bulles, lance

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
A3 = lambda *q: np.array(q, float)
MER = [(0, (.001, .010, .028)), (.25, (.008, .085, .22)), (.55, (.06, .52, 1.05)), (.82, (.80, 1.70, 2.1)), (1, (2.6, 2.9, 3.0))]
JADE = [(0, (.001, .022, .016)), (.25, (.010, .17, .12)), (.55, (.12, 1.05, .72)), (.82, (1.0, 2.2, 1.65)), (1, (2.6, 3.0, 2.8))]
NACRE = [(0, (.022, .008, .034)), (.25, (.20, .080, .27)), (.55, (.95, .52, 1.10)), (.82, (2.0, 1.55, 2.1)), (1, (3.0, 2.8, 3.0))]
MIEL = [(0, (.030, .014, .004)), (.25, (.28, .13, .040)), (.55, (1.10, .62, .24)), (.82, (2.1, 1.65, .95)), (1, (3.0, 2.8, 2.2))]
BRAISE = [(0, (.030, .008, .001)), (.25, (.32, .080, .010)), (.55, (1.35, .48, .070)), (.82, (2.4, 1.45, .42)), (1, (3.0, 2.6, 1.6))]


def matiere_(q):
    return q.data.materials[0].name.split(".")[0] if q.data.materials else ""


def p():
    """Longue vie : son vieux visage, tout pres, dans une lumiere de nacre doree."""
    import h_nacre as C_
    o, H_ = C_.champion79()
    b = H_ + [q for q in morceaux(o, (-26, -30, 136), (26, 6, 172)) if matiere_(q) not in ("corail_", "lampe", "argent2")]
    recadre(b, (0, -7, 168.5), (0, 0, 34), 2.30, (3, 0, -3))
    vue(50, 28, 0, 0)
    lumiere((1, .92, .78), 2.9, (1, .55, .45), 7, (1, .80, .45), 8, (.055, .046, .044))
    im = photo(b)
    T = Toile()
    c = (.05, .02)
    fond(T, (.012, .006, .004), (.070, .034, .020), (.80, .42, .16), c, 1.4, .95, 4)
    halo(T, c, .90, (1.4, .80, .32), .6, 1.8)
    for i in range(7):                                                              # les cernes du temps, comme sur un coquillage
        anneau(T, c, .52 + .13 * i, .022 + .004 * i, (1.0, .64 - .03 * i, .30), 1.0, .90 - .09 * i, 3 + i, .35)
    sujet(T, im, (2.2, 1.2, .8), (2.4, 1.7, .9), .92, .9, 1.35)
    etincelles(T, 26, c, 1.3, MIEL, 6, 90, .9, .0055, .04, 2.3, .4)
    fini(T, "p79_P")


def a0():
    """Vague de coquillages : le rouleau se dresse et jette ses coquilles."""
    import h_nacre as C_
    base()
    C_.matieres_()
    M.setdefault("sombre", M["cuirb"])
    o = []
    for (x, z), n_, haut, l, m_ in (((-12, -9), (-.25, -1, .25), (-.55, 0, .85), 21, "nacre1"), ((15, -22), (.30, -1, .15), (.30, 0, 1), 16, "nacre2"), ((13, 5), (.15, -1, -.1), (.75, 0, .55), 13, "nacre1"), ((-31, -27), (-.3, -1, .2), (-.9, 0, .4), 13, "nacre3")):
        o += C_.coquille((x, 0, z), n_, haut, l, m_, "argent", 9, .32, .9)
    vue(50, 30, 0, 0)
    lumiere((1, .97, .92), 3.6, (.15, .55, 1), 9, (.45, .85, 1), 9, (.10, .13, .17))
    im = photo(o)
    T = Toile()
    fond(T, (.002, .007, .018), (.010, .046, .100), (.10, .40, .75), (.2, .4), 1.5, .9, 7)
    g = np.random.default_rng(5)
    c = np.array((.30, .10))
    L = []
    for i in range(20):                                                             # le dos du rouleau : il monte de gauche et s'enroule a droite
        k = i / 19
        R = .98 - .60 * k
        t = np.radians(np.linspace(232 - 10 * k, 18 - 55 * k, 13))
        w = np.interp(np.linspace(0, 1, 13), [0, .3, .8, 1], [.10, .085, .055, .004])
        L.append((np.stack([c[0] + np.cos(t) * R * 1.12 - .30 * (1 - np.linspace(0, 1, 13)) ** 2, c[1] + np.sin(t) * R - .10], 1), w * (1.0 - .35 * k)))
    feu(T, L, MER, 5, .035, .62, 2.0, .42, .30, .97)
    L = [([(-1.3, -.98 + .13 * i), (-.4, -.92 + .10 * i + g.normal() * .03), (.4, -.90 + .09 * i), (1.3, -.98 + .12 * i)], [.10, .10, .10, .08]) for i in range(4)]
    feu(T, L, MER, 9, .05, .55, 2.4, .35, .25, .95)
    ec = []
    for i in range(9):                                                             # ecume qui part de la crete
        a = math.radians(120 - 120 * i / 8 + g.uniform(-5, 5))
        q = c + (math.cos(a) * 1.08, math.sin(a) * .97 - .08)
        d = A3(math.cos(a - .9), math.sin(a - .9))
        ec.append(([q - d * .06, q + d * .07, q + d * g.uniform(.16, .30)], [.05, .040, .003]))
    feu(T, ec, [(0, (.02, .06, .09)), (.25, (.25, .50, .62)), (.55, (1.0, 1.4, 1.5)), (.82, (2.2, 2.5, 2.6)), (1, (3, 3, 3))], 8, .05, 1.1, 3, .2, .5, .95)
    sujet(T, im, (1.0, 2.0, 2.8), (1.9, 2.2, 2.4), .90, .95, 1.4)
    bulles(T, 26, (.0, -.4), 1.1, 5, (.6, 1.3, 1.6), .9)
    etincelles(T, 40, (.1, .4), 1.2, MER, 6, 35, .8, .007, .05, 2.4, .2)
    fini(T, "p79_0")


def a1():
    """Repli : plus rien qu'une carapace, et les coups qui ricochent."""
    import h_nacre as C_
    o, _ = C_.champion79()
    b = [q for q in o if matiere_(q) in ("carap", "crete", "nacre1", "nacre2", "nacre3", "lampe", "argent") and getV(q)[:, 1].mean() > 9 and 52 < getV(q)[:, 2].mean() < 166 and abs(getV(q)[:, 0].mean()) < 30]
    recadre(b, (0, 22, 114), (0, 0, 180 - 24), .80, (0, 0, 0))
    pose(b, (0, 0, 0), (0, 32, 0))
    vue(50, 30, 6, 0)
    lumiere((.92, 1, .95), 3.2, (1, .40, .18), 8, (1, .60, .25), 8, (.060, .080, .076))
    im = photo(b)
    T = Toile()
    fond(T, (.018, .003, .003), (.090, .016, .012), (.72, .11, .045), (0, 0), 1.4, .95, 8)
    halo(T, (0, 0), .90, (1.5, .30, .12), .7, 1.9)
    sujet(T, im, (2.4, .9, .4), (2.6, 1.3, .5), 1.05, .95, 1.4)
    for c, a, r_ in (((-.52, .34), 145, 200), ((.50, .20), 35, 330), ((-.22, -.52), 235, 290)):      # trois coups arrives de face, renvoyes de travers
        c = np.array(c)
        d, e = (A3(math.cos(math.radians(q)), math.sin(math.radians(q))) for q in (a, r_))
        feu(T, [([c + d * .95, c + d * .45, c], [.004, .045, .060])], BRAISE, 4, .02, 1.25, 3, .05, .8, .95)
        feu(T, [([c, c + e * .22, c + e * .46], [.045, .025, .003])], BRAISE, 7, .03, 1.1, 3, .1, .7, .95)
        eclat_(T, c, .20, (2.8, 1.6, .55), .9, (a + 60, a - 60, r_ + 50), .24)
    etincelles(T, 36, (0, 0), 1.0, BRAISE, 6, None, .5, .006, .08, 2.4, .5)
    fini(T, "p79_1")


def a2():
    """Courant : la lampe de la crosse au coeur d'un tourbillon."""
    import h_nacre as C_
    base()
    C_.matieres_()
    M.setdefault("sombre", M["cuirb"])
    o = C_.crosse()
    recadre(o, (0, 13, 77), (0, 0, 90), 1.28)
    pose(o, (0, 0, 0), (0, -14, 0))
    vue(50, 30, 2, 0)
    lumiere((1, .95, .88), 3.3, (.10, 1, .75), 8, (.35, 1, .80), 9, (.090, .120, .110))
    im = photo(o)
    T = Toile()
    c = np.array((.02, .02))
    fond(T, (.001, .014, .014), (.006, .070, .064), (.06, .55, .45), tuple(c), 1.5, .9, 9, "spirale")
    L = []
    for i in range(6):                                                             # bras du courant, derriere
        a0_ = i * 60
        t = np.linspace(0, 1, 13)
        r = .30 + 1.05 * t ** .9
        a = np.radians(a0_ + 175 * t)
        L.append((np.stack([c[0] + np.cos(a) * r, c[1] + np.sin(a) * r * .92], 1), np.interp(t, [0, .3, .8, 1], [.02, .075, .10, .02])))
    feu(T, L, JADE, 5, .045, .78, 2.2, .35, .35, .92)
    halo(T, c, .55, (.4, 1.5, 1.1), .5, 1.7)
    sujet(T, im, (2.2, 1.3, 1.0), (1.0, 2.4, 1.8), .85, .95, 1.4)
    halo(T, c, .26, (2.6, 1.9, .9), .85, 1.7)
    L = []
    for a0_, R in ((205, .90), (25, .80)):                                             # deux bras passent devant
        t = np.linspace(0, 1, 11)
        a = np.radians(a0_ + 110 * t)
        r = R - .12 * t
        L.append((np.stack([c[0] + np.cos(a) * r, c[1] + np.sin(a) * r * .55 - .28 * (1 if a0_ > 90 else -1.2)], 1), np.interp(t, [0, .4, 1], [.004, .080, .004])))
    feu(T, L, JADE, 11, .04, 1.1, 2.6, .15, .5, .92)
    bulles(T, 34, (0, -.1), 1.2, 7, (.6, 1.6, 1.3), 1.0)
    fini(T, "p79_2")


def a3():
    """Dome de nacre : une coupole de plaques irisees, les tirs s'y brisent."""
    import h_nacre as C_
    base()
    C_.matieres_()
    M.setdefault("sombre", M["cuirb"])
    g = np.random.default_rng(3)
    J = g.random((9, 18))

    def sph(u, v, R=36.0):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        a, e = (u * 2 - 1) * PI * .62, PI / 2 * (1 - v) * .985
        return np.stack([np.sin(a) * np.cos(e) * R, -np.cos(a) * np.cos(e) * R, np.sin(e) * R], -1)
    mt = lambda i, j_: ("nacre1", "nacre2", "nacre1", "nacre3", "nacre2")[int(J[i % 9, j_ % 18] * 5) % 5]
    o = C_.tuiles(sph, 6, 13, mt, .10, 1.3, .06, (0, 0, 0), True, .40, "chest", 22)
    for v in (1.0,):
        a = np.linspace(-PI * .62, PI * .62, 40)
        o.append(C_.net(C_.tube(np.stack([np.sin(a) * 37, -np.cos(a) * 37, 0 * a - .5], 1), 1.7, 8, M["argent"]), 30))
    q = C_.H.blob((0, 0, 0), (34.6, 34.6, 34.6), "eau2", sub=4)                     # fond sombre sous les plaques
    V = getV(q)
    V[:, 2] = np.maximum(V[:, 2], -.6)
    setV(q, V)
    o.append(q)
    pose(o, (0, 4, -19), (0, 0, 0), 1.02)
    vue(50, 30, 14, 0)
    lumiere((1, .92, .98), 3.3, (.75, .35, 1), 9, (1, .55, .85), 9, (.110, .085, .130))
    im = photo(o)
    T = Toile()
    c = np.array((0, -.10))
    fond(T, (.010, .004, .018), (.056, .024, .090), (.52, .26, .72), tuple(c), 1.5, .95, 5, "rayons")
    halo(T, c, 1.0, (1.0, .50, 1.5), .55, 1.9)
    sujet(T, im, (1.7, 1.2, 2.6), (2.4, 1.5, 2.2), .74, .9, 1.4)
    for a, R in ((148, .80), (92, .74), (35, .80)):                                    # trois traits qui s'ecrasent dessus
        d = A3(math.cos(math.radians(a)), math.sin(math.radians(a)))
        q = c + d * R
        feu(T, [([q + d * .75, q + d * .35, q], [.004, .035, .050])], BRAISE, 4, .02, 1.25, 3, .05, .8, .95)
        eclat_(T, q, .20, (2.8, 1.7, .9), .9, (a + 90, a - 90, a + 50, a - 50), .26)
    anneau(T, (0, -.58), .96, .055, (.95, .60, 1.0), .30, 1.4, 3, .4)
    anneau(T, (0, -.62), 1.22, .040, (.80, .50, 1.0), .30, .9, 5, .4)
    etincelles(T, 34, (0, .2), 1.2, NACRE, 6, 90, .9, .006, .05, 2.4, .3)
    fini(T, "p79_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, ["p79_P", "p79_0", "p79_1", "p79_2", "p79_3"], "sorts_p79")
