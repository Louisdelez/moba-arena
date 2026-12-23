"""Les cinq icones de sorts de Gudrun (256 x 256).

P Coups lourds   0 Eclat de mur   1 Derriere moi   2 Porte fermee   3 Fissure
Lancer : pool.ps1 'sorts_gudrun:P 0 1 2 3'   puis   'sorts_gudrun:planche'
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
GLACE = [(0, (.002, .010, .030)), (.25, (.020, .090, .240)), (.55, (.16, .52, 1.10)), (.82, (.95, 1.55, 2.1)), (1, (2.4, 2.7, 3.0))]
POUSSE = [(0, (.020, .014, .010)), (.25, (.17, .12, .080)), (.55, (.62, .47, .32)), (.82, (1.45, 1.20, .90)), (1, (2.4, 2.2, 1.8))]
BRAISE = [(0, (.030, .006, .001)), (.25, (.32, .060, .006)), (.55, (1.25, .38, .040)), (.82, (2.3, 1.20, .26)), (1, (3.0, 2.4, 1.2))]
MAUVE = [(0, (.014, .004, .034)), (.25, (.11, .040, .27)), (.55, (.52, .24, 1.15)), (.82, (1.50, 1.05, 2.3)), (1, (2.8, 2.5, 3.0))]
SAUGE = [(0, (.002, .016, .014)), (.25, (.020, .130, .100)), (.55, (.18, .62, .42)), (.82, (1.0, 1.7, 1.15)), (1, (2.4, 2.8, 2.2))]


def p():
    """Coups lourds : la masse tombe, l'air sonne quatre fois."""
    import h_gudrun as C_
    base()
    C_.matieres_()
    M.setdefault("sombre", M["creux"])
    o = C_.masse()
    recadre(o, (0, 0, 44), (0, 0, 90), 1.55)
    pose(o, (-6, 0, -2), (0, -132, 0))
    vue(50, 32, 8, 0)
    lumiere((.98, .93, 1), 3.1, (.55, .25, 1), 9, (.75, .50, 1), 9, (.075, .060, .12))
    im = photo(o)
    T = Toile()
    c = np.array((-.52, -.50))
    fond(T, (.008, .004, .018), (.050, .020, .095), (.42, .15, .85), c, 1.5, .9, 4, "rayons")
    for R, k in ((.42, 1.5), (.72, 1.2), (1.04, .9), (1.40, .65)):                     # quatre ondes, comme quatre coups
        anneau(T, c, R, .06, (.72, .42, 1.0), .92, k, 3, .35)
    halo(T, c, .48, (1.5, .85, 2.6), 1.0, 1.7)
    sujet(T, im, (1.5, .8, 2.6), (1.8, 1.2, 2.6), 1.35, .9, 1.3)
    L = []
    for i in range(9):
        a = math.radians(150 + i * 25)
        d = np.array((math.cos(a), math.sin(a)))
        L.append(([c + d * .10, c + d * (.32 + .10 * (i % 2)), c + d * (.55 + .22 * (i % 2))], [.05, .045, .002]))
    feu(T, L, MAUVE, 6, .02, 1.15, 3, .3, .6, .95)
    eclat_(T, c, .30, (2.4, 1.8, 3.0), 1.0, (20, 75, 160, 250, 320), .46)
    etincelles(T, 44, tuple(c), 1.2, MAUVE, 6, None, .5, .006, .08, 2.4, .2)
    fini(T, "p76_P")


def a0():
    """Eclat de mur : un morceau de muraille arrache, qui file."""
    import h_gudrun as C_
    base()
    C_.matieres_()
    o = []
    for i, (c, h, r, sd) in enumerate((((0, 0, 0), (10, 15, 9.5), (8, 0, 4), 1), ((-3, -2, 18.5), (9.5, 11, 8.5), (-6, 3, -5), 2), ((13, 1, -18), (9, 10, 8), (4, -5, 7), 3), ((-16.5, 2, -17), (8.5, 9, 7.5), (-3, 6, 9), 4), ((20, 0, 12), (8, 8.5, 7), (12, 8, -4), 5))):
        q = C_.bloc((0, 0, 0), h, "pierre", (0, 0, 0), sd)
        q = q[0] if isinstance(q, (list, tuple)) else q
        pose([q], (0, 0, 0), (0, 0, 90))
        pose([q], c, r)
        o.append(q)

    pose(o, (0, 0, 0), (0, 0, 24))
    pose(o, (8, 0, 6), (12, 38, 0), 1.0)
    vue(47, 34)
    lumiere((1, .93, .82), 3.6, (.95, .60, .32), 9, (.35, .60, 1), 7, (.150, .130, .120))
    im = photo(o)
    T = Toile()
    u, n = np.array((.80, .60)), np.array((-.60, .80))
    fond(T, (.012, .009, .007), (.075, .056, .040), (.55, .40, .25), (.3, .2), 1.4, .9, 6, (37,))
    g = np.random.default_rng(4)
    L = []
    for i in range(14):
        q = n * g.uniform(-.55, .55) - u * g.uniform(.0, .25)
        L.append(([q, q - u * .5 + n * g.normal() * .04, q - u * 1.0 + n * g.normal() * .07, q - u * 1.8], [.05, .11, .08, .01]))
    feu(T, L, POUSSE, 4, .08, .80, 2.0, .45, .4, .85)
    fumee(T, np.clip(1.2 * np.exp(-(((X * u[0] + Y * u[1] + .75) / .60) ** 2 + ((X * n[0] + Y * n[1]) / .55) ** 2)), 0, 1), (.060, .046, .034), (.80, .64, .46), 5, 1.4, op=.95)
    sujet(T, im, (1.8, 1.3, .8), (.7, 1.3, 2.3), 1.40, .9, 1.35)
    for i in range(16):                                                             # eclats de pierre qui sautent
        q = np.array((g.uniform(-1.0, .3), g.uniform(-.95, .9)))
        r = g.uniform(.020, .055)
        a = g.uniform(0, PI)
        x, y = (X - q[0]) * math.cos(a) + (Y - q[1]) * math.sin(a), -(X - q[0]) * math.sin(a) + (Y - q[1]) * math.cos(a)
        m = sstep(.012, -.004, np.maximum(np.abs(x) * .8 + np.abs(y) * .7, np.abs(y) * 1.3) - r)
        T.couvre(np.array((.40, .33, .27)) * (.45 + 1.5 * sstep(-r, r, y))[..., None], m)
    halo(T, u * .92, .30, (2.0, 1.7, 1.2), .9, 1.6)
    fini(T, "p76_0")


def a1():
    """Derriere moi : elle se met devant, un pan de lumiere se dresse."""
    import h_gudrun as C_
    r = C_.champion76()
    o, H_ = r
    b = H_ + morceaux(o, (-34, -30, 98), (34, 26, 176))
    b = [q for q in b if not q.data.materials or q.data.materials[0].name not in ("planche", "planche2", "planche3")]
    recadre(b, (0, 0, 158), (0, 0, 26), 1.62, (5, 0, -4))
    vue(50, 30, -4, 0)
    lumiere((1, .92, .82), 2.9, (.25, .95, .65), 8, (.55, 1, .80), 9, (.060, .085, .080))
    im = photo(b)
    T = Toile()
    fond(T, (.003, .012, .011), (.014, .062, .052), (.14, .52, .36), (.1, .1), 1.5, .9, 8)
    halo(T, (.60, .10), .60, (.30, 1.2, .8), .8, 1.7)
    sujet(T, im, (.5, 1.7, 1.2), (.9, 2.0, 1.4), 1.40, .95, 1.25)
    for R, w, a, b_, k in ((1.24, .20, 118, 250, 1.0), (1.06, .11, 245, 125, .9)):          # pan de lumiere, courbe comme un bouclier
        arc(T, (.42, -.02), R, a, b_, w, SAUGE, 1.0, 0, 3 + int(w * 20), k, 1.4, .85)
    for i in range(6):
        t = math.radians(135 + 18 * i)
        halo(T, (.42 + math.cos(t) * 1.20, -.02 + math.sin(t) * 1.20), .10, (1.6, 2.8, 2.0), .9, 1.6)
    etincelles(T, 30, (-.6, 0), .9, SAUGE, 5, 180, .9, .0055, .06, 2.2, .3)
    fini(T, "p76_1")


def a2():
    """Porte fermee : la porte plantee, tout vient s'y casser."""
    import h_gudrun as C_
    base()
    C_.matieres_()
    o = C_.porte()
    for q in o:                                                                    # les runes se lisent dans le bon sens une fois retournees
        setV(q, getV(q) * (-1, 1, 1))
        q.data.flip_normals()
    recadre(o, (0, 0, 0), (0, 0, -20), .76, (4, 0, 4))
    vue(50, 30, 6, 0)
    lumiere((.96, .97, 1), 3.2, (.25, .55, 1), 9, (.55, .80, 1), 9, (.07, .085, .13))
    im = photo(o)
    T = Toile()
    fond(T, (.004, .006, .016), (.018, .034, .085), (.16, .34, .80), (0, 0), 1.4, .9, 9)
    halo(T, (.05, 0), .85, (.25, .60, 1.4), .8, 1.9)
    fumee(T, np.clip(1.2 * np.exp(-((X / 1.0) ** 2 + ((Y + .92) / .22) ** 2)), 0, 1), (.030, .036, .050), (.42, .50, .62), 5, 1.3, op=.9)
    sujet(T, im, (.7, 1.5, 2.6), (.9, 1.6, 2.4), 1.55, .95, 1.35)
    fumee(T, np.clip(1.3 * np.exp(-((X / .8) ** 2 + ((Y + 1.0) / .16) ** 2)), 0, 1), (.036, .042, .056), (.55, .64, .78), 7, 1.5, op=.9)
    for y, sd in ((.52, 1), (.08, 2), (-.36, 3)):                                      # trois traits qui s'ecrasent
        q = np.array((-.44, y))
        L = [([(-1.25, y + .20), (-.85, y + .10), q], [.004, .035, .055])]
        feu(T, L, BRAISE, sd, .02, 1.2, 3, .0, .7, .95)
        eclat_(T, q, .20, (2.8, 1.7, .6), .9, (110, 165, 200, 250), .26)
    etincelles(T, 34, (-.5, .1), .7, BRAISE, 6, 180, .9, .006, .07, 2.4, .1)
    fini(T, "p76_2")


def a3():
    """Fissure : la terre s'ouvre et jette tout en l'air."""
    import h_gudrun as C_
    base()
    C_.matieres_()
    g = np.random.default_rng(11)
    o = []
    for j in range(6):                                                              # dalles relevees des deux cotes
        y = -44 + 21 * j
        for s in (1, -1):
            for l in range(2):
                q = C_.bloc((0, 0, 0), (13.0 + g.uniform(-1, 2), 12.5 + g.uniform(-1.5, 1.5), 5.0), "pierre", (0, 0, 0), int(g.integers(99)))
                q = q[0] if isinstance(q, (list, tuple)) else q
                pose([q], (0, 0, 0), (g.uniform(-9, 9), s * (30 - 20 * l) * -1 + g.uniform(-6, 6), g.uniform(-12, 12)))
                pose([q], (s * (22 + 25 * l) + 5 * math.sin(j * 1.9), y, (6.5 if l == 0 else -4.5) + g.uniform(-2, 2) - 8))
                o.append(q)
    for c, h, r in (((-17, 40, 27), (9.5, 8, 6.5), (24, 30, 12)), ((13, 34, 36), (7.5, 7, 6), (-30, -22, 40)), ((27, 22, 21), (6, 6.5, 5), (40, 12, -20)), ((-33, 20, 16), (5.5, 5, 4.5), (12, -40, 30))):      # blocs projetes en l'air
        q = C_.bloc((0, 0, 0), h, "pierre", (0, 0, 0), int(g.integers(99)))
        q = q[0] if isinstance(q, (list, tuple)) else q
        pose([q], c, r)
        o.append(q)
    vue(52, 40, 34, 0, (0, 0, -4))
    lumiere((.90, .88, .95), 1.9, (1, .40, .08), 8, (1, .50, .12), 8, (.070, .055, .060), bas=((1, .42, .08), 5))
    im = photo(o)
    T = Toile()
    fond(T, (.010, .004, .003), (.070, .024, .010), (.85, .34, .05), (0, .1), 1.5, .9, 7, "rayons")
    P = np.array([(5 * math.sin(j * 1.9), -58 + 21 * j, -6) for j in np.linspace(0, 7.2, 24)])
    Q = proj(P)
    w = np.interp(np.arange(24), [0, 23], [.26, .03])
    feu(T, [([tuple(q) for q in Q], list(w))], BRAISE, 5, .05, 1.35, 2.4, .1, .9)
    sujet(T, im, (2.4, 1.0, .25), (2.6, 1.2, .3), 1.15, .7, 1.35)
    feu(T, [([tuple(q) for q in Q], list(w * .42))], BRAISE, 8, .04, 1.4, 2.8, .0, .9, .95)
    L = []
    for i in range(1, 20, 2):                                                       # lumiere qui jaillit
        q = Q[i]
        L.append(([q + (g.uniform(-.03, .03), 0), q + (g.uniform(-.08, .08), .30 * w[i] / .15), q + (g.uniform(-.12, .12), .70 * w[i] / .15)], [w[i] * .30, w[i] * .24, .003]))
    feu(T, L, BRAISE, 9, .05, 1.1, 2.6, .55, .5, .80)

    etincelles(T, 48, (0, -.2), 1.3, BRAISE, 6, 90, .6, .006, .08, 2.4, .1)
    fini(T, "p76_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, ["p76_P", "p76_0", "p76_1", "p76_2", "p76_3"], "sorts_p76")
