"""Les cinq icones de sorts de Tancrede (256 x 256).

P Bravoure   0 Lumiere douce   1 Rempart   2 Rai   3 Aube
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_tancrede:P 0 1 2 3'   puis   'sorts_tancrede:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_tancrede as C_
from sorts_lot85 import *
from h_tancrede import H, net, tailler, poutre, tube, pointe, lathe, cabochon, coque, pli, spline, unit

A3, TAU = C_.A3, 2 * math.pi
ROSE = [(0, (.035, .006, .012)), (.25, (.34, .055, .085)), (.55, (1.30, .36, .34)), (.82, (2.2, 1.2, .90)), (1, (2.8, 2.3, 1.8))]
MIEL = [(0, (.040, .016, .001)), (.25, (.40, .17, .012)), (.55, (1.30, .72, .10)), (.82, (2.1, 1.55, .50)), (1, (2.7, 2.4, 1.5))]
CIEL = [(0, (.002, .010, .040)), (.25, (.012, .080, .34)), (.55, (.08, .42, 1.25)), (.82, (.60, 1.4, 2.3)), (1, (2.0, 2.6, 2.9))]


def depart():
    scene(C_)


def p():
    """Bravoure : la masse-soleil frappe deux fois."""
    depart()
    C_.AXE, C_.vers_arme = (lambda: A3(0, 0, 1)), (lambda axe, dw: np.asarray(dw, float))     # l'arme seule, debout
    o = C_.masse()
    recadre(o, (0, 0, 79), (0, 50, 0), 1.12, (11, 0, 3))                              # le soleil au centre, le manche sort en bas a gauche
    vue(56, 32, 4, 0, (0, 0, 0))
    lumiere((1, .96, .88), 3.0, (.25, .50, 1), 12, (1, .60, .20), 10, (.16, .14, .14))
    im = photo(o)
    T = Toile()
    fond(T, (.040, .008, .006), (.240, .045, .025), (1.2, .34, .12), (.2, .2), 1.1, 1.0, 4, (32,))
    for k, (r, w) in enumerate(((1.04, .20), (.76, .13))):
        c = np.array((-.18, -.24))
        feu(T, [([tuple(c + (math.cos(x) * r, math.sin(x) * r)) for x in np.linspace(2.75, .25, 14)], [.004, w * .6, w, .03])], MIEL, 3 + k, .04, .8, 2.2, .3, .85)
    sujet(T, im, (2.4, 1.1, .3), (2.0, 1.6, .8), .84, 1.0, 1.4)
    etincelles(T, 30, (.3, .3), 1.1, MIEL, 6, 40, .6, .007, .11, 2.4, .3)
    fini(T, "p89_P")


def a0():
    """Lumiere douce : une fiole de matin, tenue par un petit soleil de laiton."""
    depart()
    o = []
    o += cabochon((0, 0, -4), 21.0, 23.5, "sol_l", None, (0, -1, 0), 13.0, 34)
    o.append(net(H.blob((0, 2, -4), (21.5, 14.0, 24.0), "creme", sub=4), 80))
    for x in (0, PI / 3, -PI / 3):
        b = np.linspace(-PI / 2, PI / 2, 21)
        o.append(net(tube([(math.sin(x) * math.cos(t) * 22.6, -math.cos(x) * math.cos(t) * 17.0, -4 + math.sin(t) * 25.0) for t in b], 1.7, 7, M["or_p"]), 26))
    b = np.linspace(0, TAU, 37)
    o.append(net(tube([(math.cos(t) * 23.0, math.sin(t) * 17.0, -4) for t in b], 1.8, 7, M["or_p"]), 26))
    q = [net(lathe([(8.0, 17), (10.5, 19), (10.5, 22), (6.0, 24.5), (6.0, 33), (8.4, 34.5), (8.4, 37), (.1, 38.5)], 18, M["laiton"], "goulot"), 24), net(lathe([(.1, -36), (4.0, -34), (8.5, -30), (10.0, -27.5), (6.0, -25)], 18, M["laiton"], "pied"), 24)]
    o += q
    pose(o, (0, 0, 0), (0, 14, 0), 1.0)
    vue(56, 32, 5, 0, (0, 0, 1))
    lumiere((1, .97, .90), 2.6, (.30, .90, .60), 9, (1, .85, .50), 9, (.17, .19, .15))
    im = photo(o)
    T = Toile()
    fond(T, (.010, .035, .022), (.050, .190, .115), (.35, .85, .45), (0, 0), 1.1, 1.0, 7)
    halo(T, (0, -.05), .95, (1.5, 1.35, .60), .75, 2.0)
    sujet(T, im, (2.2, 1.9, .8), (1.4, 2.0, 1.2), .80, 1.0, 1.4)
    halo(T, (0, -.08), .42, (1.8, 1.5, .70), .60, 1.7)
    for i, (x, y, s) in enumerate(((-.70, .46, .20), (.72, -.44, .16), (.68, .58, .12))):          # croix de soin
        for dx, dy in ((1, 0), (0, 1)):
            feu(T, [([(x - dx * s, y - dy * s), (x, y), (x + dx * s, y + dy * s)], [s * .10, s * .50, s * .10])], AUBE, 3 + i, .0, 1.4, 1.8, .25, .9)
    etincelles(T, 20, (0, 0), 1.1, AUBE, 6, 90, .9, .006, .06, 2.2, .4)
    fini(T, "p89_0")


def a1():
    """Rempart : le grand ecu blanc au soleil d'or, un rayon l'attache a un autre."""
    depart()
    n, m = 21, 23
    w, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
    larg = np.interp(w, [0, .10, .5, .75, .92, 1], [33, 34, 33, 25, 11, .6])
    G = np.stack([u * larg, -13 * (1 - (u * larg / 36) ** 2) * (1 - .30 * w) - 2.4 * np.exp(-(u / .09) ** 2), 40 - 5 * np.abs(u) * (1 - w) ** 3 - 84 * w], 2)
    q = tailler(coque(G, "blanc", None, (0, 40, 0), 3.2, .4, .2, .1, -.4, 22, 20, False, (0, 0, 0, 0), True, angle=26), 7, .8, 14, 3)
    o = [C_.cabosse(q, 5, 8, (4, 7), (1.0, 2.0), (0, 30, 0))]
    bord = np.concatenate([G[0], G[1:, -1], G[-1, ::-1], G[::-1, 0][1:]])
    o.append(tailler(net(tube(bord + (0, -1.4, 0), 2.8, 8, M["or_p"]), 24), 5, .5))
    c = A3(0, -16.0, 6)
    o += cabochon(tuple(c), 10.5, 10.5, "sol_l", "or_p", (0, -1, 0), 4.0, 26, 1.8)
    for i in range(12):
        x = i * TAU / 12
        d = A3(math.cos(x), 0, math.sin(x))
        l = 24 if i % 2 == 0 else 19
        o.append(tailler(poutre([c + d * 11.5, c + d * (l * .75) + (0, 1.6, 0), c + d * l + (0, 4.0, 0)], [3.0, 2.3, .15], [1.5, 1.3, .3], "or_p", (0, -1, 0), 1.3, 8, 7, 18), 5, .5))
    pose(o, (0, 0, 0), (0, 0, -26), 1.04)
    vue(56, 32, 4, 0, (0, 0, -2))
    lumiere((1, .97, .92), 3.0, (.20, .50, 1), 14, (1, .80, .45), 9, (.15, .17, .22))
    im = photo(o)
    T = Toile()
    fond(T, (.003, .012, .055), (.012, .060, .240), (.12, .45, 1.2), (0, 0), 1.1, 1.0, 6, "rayons")
    halo(T, (0, .05), .80, (.5, .9, 1.8), .60, 2.0)
    P = [(-1.2, -.66), (-.60, -.86), (.20, -.62), (.74, -.10), (1.2, .62)]
    feu(T, [(P, [.10, .12, .09, .12, .10])], AUBE, 3, .03, .7, 2.2, .3, .9)
    sujet(T, im, (1.0, 1.4, 2.6), (2.0, 1.6, .9), .84, 1.0, 1.4)
    feu(T, [([(-1.2, -.66), (-.86, -.80), (-.52, -.82), (-.22, -.72)], [.10, .12, .10, .01])], AUBE, 4, .03, .9, 2.2, .3, .85)
    etincelles(T, 22, (0, 0), 1.2, AUBE, 6, 40, .7, .006, .07, 2.2, .4)
    fini(T, "p89_1")


def a2():
    """Rai : un seul trait de lumiere qui descend a travers les nuages."""
    depart()
    T = Toile()
    fond(T, (.012, .010, .045), (.055, .050, .190), (.42, .36, .95), (-.3, .4), 1.1, 1.0, 8, (-48,))
    g = np.random.default_rng(3)
    a, b = np.array((-1.05, 1.12)), np.array((.42, -.50))
    d = (b - a) / np.linalg.norm(b - a)
    w = np.array((-d[1], d[0]))
    halo(T, b, .85, (2.0, 1.5, .55), .80, 1.9)
    feu(T, [([tuple(a), tuple((a + b) / 2), tuple(b + d * .06)], [.10, .20, .30])], MIEL, 3, .02, .5, 2.0, .35, 1.0)
    feu(T, [([tuple(a), tuple((a + b) / 2), tuple(b + d * .02)], [.03, .075, .13])], AUBE, 4, .01, .6, 1.8, .2, 1.0)
    for s, o_ in ((1, .30), (-1, .34)):
        feu(T, [([tuple(a + w * s * o_ * .5), tuple((a + b) / 2 + w * s * o_ * .8), tuple(b + w * s * o_ - d * .22)], [.008, .035, .004])], MIEL, 6 + s, .02, .9, 2.4, .1, .7)
    for i, x in enumerate(np.linspace(-62, 62, 7)):                                  # gerbe a l'impact
        r = math.radians(x)
        u = -d * math.cos(r) + w * math.sin(r)
        l = .52 - .10 * (i % 2)
        if abs(x) < 25:
            continue
        feu(T, [([tuple(b), tuple(b + u * l * .5), tuple(b + u * l)], [.10, .06, .004])], AUBE, 10 + i, .03, 1.0, 2.0, .2, .85)
    for i in range(5):
        r = math.radians(-60 + 30 * i)
        u = d * math.cos(r) + w * math.sin(r)
        feu(T, [([tuple(b), tuple(b + u * .20), tuple(b + u * .46)], [.12, .08, .004])], MIEL, 20 + i, .03, 1.0, 2.0, .2, .85)
    eclat_(T, b, .30, (2.6, 2.3, 1.4), 1.0, (20, 65, 110, 155, 200, 245, 290, 335), .32)
    etincelles(T, 30, tuple(b), 1.0, MIEL, 6, 130, .8, .007, .10, 2.4)
    fini(T, "p89_2")


def a3():
    """Aube : le soleil se leve derriere une muraille, ciel rose."""
    depart()
    o = []
    for i in range(16):
        x = i * TAU / 16
        d = A3(math.cos(x), 0, math.sin(x))
        w = A3(-d[2], 0, d[0])
        l = 52 if i % 2 == 0 else 42
        o.append(tailler(poutre([d * 25, d * (l * .7) + w * (0 if i % 2 == 0 else 2.6), d * l], [6.4, 5.0, .2], [3.0, 2.4, .3], "or_p", (0, -1, 0), 1.3, 8, 8, 18), 6, .6))
    o += cabochon((0, -2, 0), 23.0, 23.0, "sol_l", "or_p", (0, -1, 0), 8.0, 36, 3.0)
    for s in (-1, 1):                                                               # paupieres et sourire du soleil
        o.append(net(tube([(s * 8 + 5 * math.cos(a), -11.6 + .012 * (s * 8 + 5 * math.cos(a)) ** 2, 4 - 3 * math.sin(a)) for a in np.linspace(.1, PI - .1, 11)], np.r_[.4, [1.15] * 9, .4], 6, M["laiton"]), 26))
    o.append(net(tube([(8 * math.cos(a), -11.8 + .012 * (8 * math.cos(a)) ** 2, -5 - 4 * math.sin(a)) for a in np.linspace(.2, PI - .2, 13)], np.r_[.4, [1.2] * 11, .4], 6, M["laiton"]), 26))
    pose(o, (0, 12, 4), (0, 0, 0), .92)
    L = []
    for i, x in enumerate((-46, -27, -9, 9, 27, 46)):                                # merlons de pierre blanche
        h = -20 + 1.2 * (i % 2)
        L.append(tailler(poutre([(x, -8, -70), (x, -8, -44), (x, -8, h - 8)], [7.6, 7.6, 7.4], [6, 6, 6], "blanc", (0, -1, 0), 5, 8, 7, 20), 8, 1.0, 14, i))
    for z in (-37, -48):
        L.append(tailler(poutre([(-64, -11, z), (64, -11, z)], [5.0, 5.0], [6, 6], "blanc", (0, -1, 0), 5, 8, 14, 20), 8, 1.0, 14, 9))
    vue(56, 32, 4, 0, (0, 0, 0))
    lumiere((1, .92, .86), 2.4, (1, .45, .50), 12, (1, .60, .45), 12, (.22, .15, .19))
    im = photo(o + L)
    T = Toile()
    fond(T, (.065, .014, .030), (.330, .090, .130), (1.35, .55, .42), (0, .05), 1.2, 1.0, 5, "rayons")
    halo(T, (0, .08), 1.0, (2.0, 1.0, .60), .80, 1.9)
    sujet(T, im, (2.4, 1.3, .8), (2.4, 1.6, 1.2), .80, 1.0, 1.4)
    halo(T, (0, .08), .42, (1.5, 1.0, .35), .45, 1.7)
    etincelles(T, 24, (0, .2), 1.2, ROSE, 6, 90, .9, .006, .07, 2.2, .5)
    fini(T, "p89_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 89)
