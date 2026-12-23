"""Les cinq icones de sorts de Boniface (256 x 256).

P Pause   0 Tonneau roulant   1 Rasade   2 Coup de bedaine   3 Foudre explosive
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_boniface:P 0 1 2 3'   puis   'sorts_boniface:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from icones import *
from icones import H, M, PI, S, X, Y
import icones as I
from sorts_theodule import TAU_, bulles, eclat_, figure, lance, morceaux, ombre_chinoise, recadre

AMBRE = (1.0, .58, .10)
BIERE = [(0, (.030, .010, .001)), (.25, (.30, .095, .008)), (.55, (1.10, .42, .035)), (.82, (2.1, 1.20, .22)), (1, (2.9, 2.4, 1.3))]


def fond_cave(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.012, .008, .008), (.050, .030, .024), (.52, .22, .030), c, k, .85, seed, genre)


def lampes(kc=2.6):
    lumiere((1, .92, .78), kc, (1, .55, .14), 9, (.55, .70, 1), 6, (.085, .070, .075))


def eclabousse(T, c, n, R, seed=0, w=.05, d=None, ouv=1.0, op=.95):
    """Gerbes de biere : langues courtes, une goutte au bout."""
    g = np.random.default_rng(seed)
    L = []
    for i in range(n):
        a = g.uniform(0, TAU_) if d is None else math.radians(d) + g.normal() * ouv
        u = np.array((math.cos(a), math.sin(a)))
        v = np.array((-u[1], u[0]))
        l = R * g.uniform(.5, 1.1)
        q = np.asarray(c, float) + u * R * .15
        L.append(([q, q + u * l * .5 + v * l * g.uniform(-.15, .15), q + u * l + (0, -l * .15)], [w, w * .6, w * .08]))
        p_ = q + u * l * 1.12 + (0, -l * .18)
        L.append(([p_, p_ + u * w * .5, p_ + u * w], [w * .30, w * .34, w * .10]))
    feu(T, L, BIERE, seed + 3, .04, 1.0, 3.0, .25, .45, op)


def p():
    """Pause : une chope qui deborde, et l'on va mieux."""
    import h_boniface as C_
    base()
    C_.matieres_boniface()
    o = C_.chope(16.0, 34.0, "chenec", "cercle", False, True, 16)
    g = np.random.default_rng(3)
    for i in range(26):                                                            # la mousse monte et coule
        a, r = g.uniform(0, TAU_), g.uniform(0, 14)
        e = g.uniform(4, 7.5)
        o.append(H.blob((math.cos(a) * r, math.sin(a) * r, 35 + 6 * (1 - r / 15) + g.uniform(-1, 2)), (e, e, e * .85), "creme", sub=3))
    mk("creme", (.78, .66, .44), .55, lo=.62, hi=1.25, edge=.8, scale=.10, ao=9)
    for q in o[-26:]:
        q.data.materials.clear()
        q.data.materials.append(M["creme"])
    for x, l in ((-9, 17), (-3.5, 9), (4, 21), (10.5, 12)):
        y = -math.sqrt(max(0, 17.2 ** 2 - x * x))
        o.append(tu([(x, y + 2, 35), (x, y - .6, 33), (x * 1.02, y - 1.0, 33 - l * .6), (x * 1.02, y - .8, 33 - l)], [3.0, 2.8, 2.0, 2.7], 10, "creme", 12))
    recadre(o, (0, 0, 20), (0, 0, -58), 1.70, (-6, 0, 0))
    pose(o, (0, 0, -3), (0, -9, 0))
    vue(56, 32, 12, 0)
    lampes(3.0)
    im = photo(o)
    T = Toile()
    fond_cave(T, (0, .1), 1.7, 4)
    halo(T, (0, .1), .85, (1.2, .52, .07), .85, 1.9)
    for R, k in ((.78, .8), (.95, .5)):
        anneau(T, (0, 0), R, .035, AMBRE, 1.0, k, 3, .7)
    eclabousse(T, (-.05, .38), 13, .62, 5, .055, 90, .75)
    sujet(T, im, (2.5, 1.5, .5), (1.2, 1.5, 2.0), 1.30, .9, 1.25)
    g = np.random.default_rng(5)
    for i in range(9):                                                              # petites croix de sante
        q, e = np.array((g.uniform(-.88, .88), g.uniform(-.75, .88))), g.uniform(.030, .060)
        if abs(q[0]) < .42 and q[1] < .7:
            q[0] = math.copysign(.62 + .2 * g.random(), q[0])
        m = np.maximum((np.abs(X - q[0]) < e * .30) & (np.abs(Y - q[1]) < e), (np.abs(X - q[0]) < e) & (np.abs(Y - q[1]) < e * .30)).astype(np.float32)
        T.ajoute(flou(m, 7) * .9, (1.3, .7, .12))
        T.couvre((2.6, 2.0, .9), flou(m, 1))
    etincelles(T, 30, (0, 0), 1.0, BIERE, 6, 90, .6, .0055, .06, 2.2)
    fini(T, "p73_P")


def a0():
    """Tonneau roulant : il roule, il enfle, il va sauter."""
    import h_boniface as C_
    base()
    C_.matieres_boniface()
    o = C_.tonneau(60.0, 25.0, 19.5, 15, True)
    pose(o, (0, 0, 0), (0, 0, 25))
    pose(o, (0, 0, 0), (0, 90, 0))
    pose(o, (0, 0, 0), (0, 0, 52))
    pose(o, (5, 0, -5), (0, -9, 0), 1.06)
    vue(56, 34, 14, 0)
    lampes(3.0)
    im = photo(o)
    T = Toile()
    fond(T, (.012, .008, .008), (.050, .030, .024), (.52, .22, .030), (.2, 0), 1.5, .85, 5, (12,))
    g = np.random.default_rng(4)
    L = []
    for i in range(13):                                                             # trainee
        y = g.uniform(-.62, .62)
        L.append(([(.45, y * .55), (-.15, y * .9), (-.60, y + .05 * g.normal()), (-1.0 - .3 * g.random(), y + .08 * g.normal())], [.05, .085, .050, .004]))
    feu(T, L, BIERE, 5, .12, .85, 2.0, .55, .6, .85)
    fumee(T, np.clip(1.5 * np.exp(-(((X + .30) / .95) ** 2 + ((Y + .86) / .30) ** 2)), 0, 1), (.070, .042, .026), (.62, .46, .30), 5, 1.25, op=.88)
    for i, (R, k) in enumerate(((.86, 1.0), (.98, .6))):                                 # il tourne
        arc(T, (.06, -.04), R, 200 + 30 * i, 60, .07, BIERE, .92, 0, 4 + i, k, 1.0, .55)
    sujet(T, im, (2.6, 1.5, .4), (1.2, 1.5, 2.0), 1.35, .95, 1.3)
    f = np.array((.52, .52))                                                          # la bonde siffle
    eclabousse(T, f, 9, .42, 8, .04, 55, .5)
    eclat_(T, f, .24, (2.6, 1.7, .5), .9)
    etincelles(T, 44, tuple(f), .9, BIERE, 6, None, .5, .0055, .09, 2.3)
    fini(T, "p73_0")


def a1():
    """Rasade : une gorgee pour lui, une pour le maillet."""
    import h_boniface as C_
    base()
    C_.matieres_boniface()
    o = [q for q in C_.maillet73() if getV(q)[:, 2].mean() > -20]
    recadre(o, (0, 0, 82), (0, 0, 62), 1.22)
    pose(o, (4, 0, 12), (0, 28, 0))
    vue(56, 34, 8, 0)
    lampes(2.9)
    im = photo(o)
    T = Toile()
    fond_cave(T, (.1, .2), 1.6, 7)
    c = (.05, .16)
    halo(T, c, .8, (1.2, .50, .06), .8, 1.9)

    def ruban_(a0, a1, R0, R1, z0, z1, w):                                                # la biere s'enroule en montant
        t = np.linspace(0, 1, 13)
        a = np.radians(a0 + (a1 - a0) * t)
        r = R0 + (R1 - R0) * t
        x, y = np.cos(a) * r, np.sin(a) * r * .34 + z0 + (z1 - z0) * t
        q = math.radians(14)
        return np.stack([c[0] + x * math.cos(q) - y * math.sin(q), c[1] + x * math.sin(q) + y * math.cos(q)], 1), w * np.sin(PI * np.clip(t * .86 + .07, 0, 1)) ** .5
    feu(T, [ruban_(-5, 185, .82, .86, -.10, .04, .085), ruban_(-5, 185, .78, .70, .26, .40, .060)], BIERE, 4, .05, .80, 2.6, .0, .5, .95)
    sujet(T, im, (2.6, 1.5, .4), (1.2, 1.5, 2.0), 1.35, .95, 1.3)
    feu(T, [ruban_(178, 366, .84, .80, -.34, -.10, .115), ruban_(182, 358, .86, .78, .04, .26, .085)], BIERE, 7, .05, 1.05, 2.6, .0, .6, .97)
    eclabousse(T, (.66, .52), 7, .40, 4, .050, 60, .5)
    eclabousse(T, (-.70, -.32), 6, .34, 9, .045, 215, .5)
    bulles(T, 26, (0, .1), 1.0, 5, (1.6, 1.0, .35))
    etincelles(T, 30, c, 1.0, BIERE, 6, None, .5, .0055, .07, 2.2, .3)
    fini(T, "p73_1")


def a2():
    """Coup de bedaine : le ventre d'abord."""
    import h_boniface as C_
    o, H_ = C_.champion73()
    b = H_ + [q for q in morceaux(o, (-60, -60, 62), (60, 40, 178)) if getV(q)[:, 0].min() > -44 and not (getV(q)[:, 1].min() < -62)]
    recadre(b, (0, -8, 122), (0, 0, 58), 1.02)
    pose(b, (-16, 0, -4), (0, -8, 0))
    vue(56, 34, 4, 0)
    lampes(2.8)
    im = photo(b)
    T = Toile()
    f = np.array((.44, -.10))
    fond_cave(T, tuple(f), 1.6, 5, "rayons")
    rayons(T, f, (1.5, .70, .12), 1.2, 4, 6, 1.3)
    g = np.random.default_rng(3)
    L = []
    for i in range(10):
        y = g.uniform(-.75, .65)
        L.append(([(-.15, y), (-.6, y + .02), (-1.3, y)], [.02, .07, .02]))
    feu(T, L, BIERE, 5, .05, .65, 2.4, .5, .4, .5)
    for R, k in ((.30, 1.2), (.50, .9), (.72, .6)):
        anneau(T, f, R, .05, AMBRE, 1.25, k, 4, .7)
    sujet(T, im, (2.6, 1.5, .4), (1.4, 1.6, 2.0), 1.40, .9, 1.25)
    ombre_chinoise(T, figure((.76, .36), .52, -38), (.016, .010, .010), (2.5, 1.5, .5), 1.0, (-2, 4))
    eclat_(T, f + (.05, 0), .30, (2.7, 1.8, .6), 1.0, (0, 60, 120, 240, 300, 180), .44)
    etincelles(T, 50, tuple(f), 1.0, BIERE, 6, 0, 1.0, .006, .10, 2.4)
    fini(T, "p73_2")


def a3():
    """Foudre explosive : le gros fut s'ouvre, tout le monde s'en va."""
    import h_boniface as C_
    base()
    C_.matieres_boniface()
    o = C_.tonneau(52.0, 22.0, 17.0, 15, False)
    g = np.random.default_rng(8)
    pose(o, (0, 0, 0), (18, 24, 10))
    for q in o:                                                                       # chaque piece part de son cote
        V = getV(q)
        c = V.mean(0)
        n = np.linalg.norm(c)
        d = c / n if n > 4 else np.zeros(3)
        R_ = rot(*(g.normal(size=3) * 14)).T
        setV(q, (V - c) @ R_ + c + d * g.uniform(5, 15))
    vue(56, 36, 8, 0)
    lumiere((1, .92, .78), 2.3, (1, .55, .14), 10, (1, .60, .20), 9, (.085, .065, .06))
    point((0, 0, 0), (1, .50, .10), 70, 6)
    im = photo(o)
    T = Toile()
    fond(T, (.012, .007, .006), (.060, .030, .020), (.70, .27, .030), (0, 0), 1.9, .85, 5, "rayons")
    rayons(T, (0, 0), (1.9, .90, .15), 1.6, 3, 6, 1.4)
    halo(T, (0, 0), .75, (1.9, .85, .12), 1.0, 1.7)
    L = []
    for i in range(15):                                                                # boule de feu ambree, a grosses langues
        a = (i + g.uniform(-.3, .3)) * TAU_ / 15
        u = np.array((math.cos(a), math.sin(a)))
        n = np.array((-u[1], u[0]))
        l = (1.02, .74, .88)[i % 3] * g.uniform(.92, 1.08)
        L.append(([u * .10, u * l * .5 + n * g.normal() * .04, u * l * .8 + n * g.normal() * .06, u * l], [.16, .19, .10, .006]))
    feu(T, L, BIERE, 6, .09, 1.0, 1.8, .45, .7, .95)
    fumee(T, np.clip(1.6 * sstep(.62, 1.05, np.hypot(X, Y)) * sstep(1.45, 1.05, np.hypot(X, Y)), 0, 1), (.040, .022, .014), (.36, .20, .10), 8, 1.3, op=.80)
    for i, (c, h, a) in enumerate((((-.70, .52), .42, 60), ((.72, .60), .40, -50), ((.74, -.50), .38, -140))):
        ombre_chinoise(T, figure(c, h, a), (.016, .009, .008), (2.6, 1.5, .4), 1.0, (int(-4 * np.sign(c[1])), int(-4 * np.sign(c[0]))))
    sujet(T, im, (2.6, 1.5, .4), (2.6, 1.5, .4), 1.30, .8, 1.35)
    L = []
    for i in range(11):                                                                # le feu passe entre les douves
        a = (i + g.uniform(-.3, .3)) * TAU_ / 11
        u = np.array((math.cos(a), math.sin(a)))
        n = np.array((-u[1], u[0]))
        l = g.uniform(.34, .62)
        L.append(([u * .02, u * l * .5 + n * g.normal() * .05, u * l], [.10, .085, .005]))
    feu(T, L, BIERE, 12, .08, 1.05, 2.4, .50, .7, .88)
    halo(T, (0, 0), .22, (2.8, 2.0, .9), 1.1, 1.7)
    for i in range(20):                                                                 # gouttes projetees
        a, r = g.uniform(0, TAU_), g.uniform(.62, 1.0)
        q, e = np.array((math.cos(a), math.sin(a))) * r, g.uniform(.014, .034)
        u = q / r
        x, y = (X - q[0]) * u[0] + (Y - q[1]) * u[1], -(X - q[0]) * u[1] + (Y - q[1]) * u[0]
        m = sstep(1.1, .85, np.hypot(np.where(x > 0, x / e, x / (e * 2.8)), y / (e * (1 + np.clip(x / (e * 2.8), -1, 0) * .9) + 1e-3)))
        T.couvre(rampe(np.clip(m * (.62 + 9 * (Y - q[1])), 0, 1), BIERE), m)
    etincelles(T, 70, (0, 0), 1.2, BIERE, 6, None, .6, .0065, .12, 2.5, .2)
    fini(T, "p73_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, ["p73_P", "p73_0", "p73_1", "p73_2", "p73_3"], "sorts_p73")
