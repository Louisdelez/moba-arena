"""Les cinq icones de sorts d'Absalon (256 x 256).

P Registre   0 Menottes   1 Bouclier noir   2 Cour de prison   3 Chaines
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_absalon:P 0 1 2 3'   puis   'sorts_absalon:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_absalon as C_
from sorts_lot85 import *
from h_absalon import H, net, tailler, poutre, lathe, tube, chaine_, cabochon, fers, ame_, tag_noir, cle_, tourne, coque

A3, TAU = C_.A3, 2 * math.pi
SPECTRE = [(0, (.001, .020, .016)), (.25, (.006, .17, .13)), (.55, (.05, .80, .60)), (.82, (.45, 1.9, 1.45)), (1, (1.3, 2.6, 2.2))]
VENIN = [(0, (.012, .018, .001)), (.25, (.10, .16, .008)), (.55, (.55, .85, .040)), (.82, (1.4, 2.0, .22)), (1, (2.3, 2.7, .95))]


def depart():
    scene(C_)


def p():
    """Registre : le grand livre rouge ouvert, trois noms qui brulent en turquoise."""
    depart()
    o = []
    for s in (1, -1):
        x, w = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 9))
        G = np.stack([s * (1.5 + 38 * x), 6 - 9 * np.sin(np.clip(x * 1.15, 0, 1) * PI) ** .8 * .62 - 5.5 * x, 30 - 58 * w], 2)
        q = coque(G, "papier", None, (0, 60, 0), 3.0, .4, .2, .1, -.2, 16, 9, False, (0, 0, 0, 0), True, angle=30)
        o.append(q)
        Gc = np.stack([s * (0 + 43 * x), 8.5 - 5.5 * x + 0 * w, 33 - 64 * w], 2)
        o.append(coque(Gc, "rouge", None, (0, 60, 0), 2.4, .4, .2, .1, -.2, 10, 6, False, (0, 0, 0, 0), True, angle=30))
        for z in (31, -29):                                                         # coins de laiton
            o.append(tailler(poutre([(s * 36, 2.4, z), (s * 44.5, 1.4, z)], [4.6, 5.4], [2.6, 2.6], "laiton", (0, 1, 0), 5, 8, 4, 20), 5, .5))
    o.append(tailler(poutre([(0, 8, -32), (0, 8, 34)], [3.6, 3.6], [3.0, 3.0], "rouge", (0, 1, 0), 3, 10, 6, 20), 5, .5))
    o.append(C_.ruban([(1, -1.0, 30), (3, -4.5, 6), (2, -5.5, -18), (6, -6.5, -36), (3, -6, -46)], 2.6, "lis", None, (1, 0, 0), "chest", 0, .6, .3, 24, dehors=(0, 60, 0)))
    g = np.random.default_rng(4)
    for s in (1, -1):                                                               # lignes d'encre
        for i in range(7):
            z = 21 - 6.6 * i
            if s > 0 and i in (1, 3, 5):
                continue
            x = np.linspace(7, 7 + g.uniform(19, 26), 9)
            yy = lambda v: 6 - 9 * np.sin(np.clip((v - 1.5) / 38 * 1.15, 0, 1) * PI) ** .8 * .62 - 5.5 * (v - 1.5) / 38 - 3.4
            o.append(net(tube(np.stack([s * x, yy(x), z + .5 * np.sin(x * 2.1)], 1), .85, 5, M["noir"]), 20))
    pose(o, (0, 0, 0), (-16, 0, -5), 1.08)
    vue(54, 32, 4, 0, (0, 0, 0))
    lumiere((1, .94, .80), 2.6, (.15, 1, .75), 7, (1, .60, .22), 9, (.15, .13, .10))
    im = photo(o)
    T = Toile()
    fond(T, (.030, .015, .004), (.170, .085, .020), (.85, .45, .10), (0, .1), 1.1, .9, 4)
    sujet(T, im, (2.2, 1.4, .45), (.6, 2.0, 1.6), .90, 1.0, 1.4)
    for i, z in enumerate((14.4, 1.2, -12.0)):                                       # les trois noms
        x = np.linspace(8, 33, 9)
        P = [tuple(proj([(v * 1.08 - 1, -9, z * 1.06 + 1.6 * math.sin(v * .9 + i) + 1.0)])[0]) for v in x]
        feu(T, [(P, [.014, .040, .030, .042, .012])], SPECTRE, 3 + i, .03, 1.15, 2.6, .12, .8)
        halo(T, P[4], .20, (.2, 1.5, 1.1), .45, 1.6)
    etincelles(T, 26, (.35, .1), 1.0, SPECTRE, 6, 80, .6, .006, .09, 2.2)
    fini(T, "p87_P")


def a0():
    """Menottes : deux gros bracelets de face, l'un ouvert, relies par une chaine, dans une bulle lourde et lente."""
    depart()

    def bracelet(c, R, bas, ouv):
        b = A3(math.cos(bas), 0, math.sin(bas))
        w = A3(-b[2], 0, b[0])
        L = []
        for k in (1, -1):
            a = np.linspace(.12, PI - .10, 13)
            P = np.stack([np.cos(a), np.sin(a) * k], 1) * R
            q = -ouv if k > 0 else 0.0                                               # une seule machoire s'ouvre
            P = np.stack([(P[:, 0] - R) * math.cos(q) - P[:, 1] * math.sin(q) + R, (P[:, 0] - R) * math.sin(q) + P[:, 1] * math.cos(q)], 1)
            X = np.asarray(c, float) + b * P[:, :1] + w * P[:, 1:]
            L.append(tailler(poutre(X, [4.4, 4.6, 4.4], [2.9, 3.0, 2.7], "fer_c", tuple(C_.unit(X[6] - X.mean(0))), 5, 10, 13, 20), 5, .5, 14, 3))
            L.append(net(tube(X[1:-1] + (0, -4.7, 0), 1.05, 6, M["ame_l"]), 0))
        p0 = np.asarray(c, float) + b * R
        L.append(tailler(poutre([p0 - b * 1.5, p0 + b * 6.0], [5.4, 5.0], [5.0, 4.2], "fer_n", tuple(w), 5, 8, 5, 20), 4, .6, 14))
        L.append(net(H.blob(tuple(p0 + b * 2.4 + (0, -5.6, 0)), (1.9, 1.3, 1.9), "laiton", sub=2), 24))
        return L
    o = bracelet((-17.5, 0, 7), 13.5, -1.15, .62)
    o += bracelet((17.5, 0, 7), 13.5, -1.99, 0.0)
    L = chaine_([(-9.5, 0, -11), (-8, 0, -19), (0, 0, -27), (8, 0, -19), (9.5, 0, -11)], 5.2, "fer_c", .66, 7, 14)
    pose(o + L, (0, 0, 2), (0, 8, 0), 1.06)
    vue(54, 32, 5, 0, (0, 0, 0))
    lumiere((.94, 1, 1), 3.2, (.10, 1, .75), 12, (.35, .95, 1), 9, (.12, .19, .19))
    im = photo(o + L)
    T = Toile()
    fond(T, (.001, .018, .016), (.006, .085, .074), (.05, .62, .50), (0, 0), 1.1, .85, 7)
    halo(T, (0, .02), .85, (.10, 1.0, .75), .55, 2.2)
    sujet(T, im, (.5, 2.6, 2.0), (1.0, 2.2, 2.4), 1.0, 1.0, 1.4)
    anneau(T, (0, .02), .93, .075, (.25, 1, .80), 1.0, 1.0, 3, .30)
    arc(T, (0, .02), .80, 100, 165, .050, (.8, 1, .95), 1.0) if False else None
    feu(T, [([(-.62, .46), (-.44, .66), (-.18, .78)], [.01, .045, .01]), ([(.60, -.44), (.68, -.28), (.72, -.10)], [.008, .026, .008])], SPECTRE, 3, .02, 1.2, 2.4, 0, .6)
    etincelles(T, 22, (0, -.3), 1.0, SPECTRE, 6, 90, .5, .006, .07, 2.0)
    fini(T, "p87_0")


def a1():
    """Bouclier noir : ecu de fer noir au trou de serrure, la magie s'y casse."""
    depart()
    n, m = 19, 21
    w, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
    larg = np.interp(w, [0, .08, .45, .72, .90, 1], [36, 37, 35, 25, 11, .6])
    haut_ = 41 + 5 * np.abs(u) ** 1.6 * (1 - w) - 2 * np.cos(u * PI) * (1 - w)
    G = np.stack([u * larg, -13 * (1 - (u * larg / 38) ** 2) * (1 - .35 * w) - 3 * np.exp(-(u / .10) ** 2), haut_ - 90 * w], 2)
    o = [tailler(coque(G, "fer_n", None, (0, 40, 0), 3.4, .4, .2, .1, -.4, 20, 18, False, (0, 0, 0, 0), True, angle=26), 9, 1.1, 14, 3)]
    bord = np.concatenate([G[0], G[1:, -1], G[-1, ::-1], G[::-1, 0][1:]])
    o.append(tailler(net(tube(bord + (0, -1.5, 0), 3.0, 8, M["fer_c"]), 24), 5, .6))
    for i in range(0, len(bord) - 2, 5):
        o.append(net(H.blob(tuple(bord[i] * (.985, 1, .985) + (0, -4.0, 0)), (1.9, 1.5, 1.9), "laiton", sub=2), 24))
    o += cabochon((0, -17.5, 4), 13.0, 14.5, "laiton", "fer_c", (0, -1, 0), 3.0, 26, 1.8)
    o.append(net(H.blob((0, -21.0, 8.6), (5.0, 1.4, 5.0), "noir", sub=3), 40))
    o.append(net(poutre([(0, -20.8, 6), (0, -20.4, -5.8)], [2.0, 4.6], [1.3, 1.3], "noir", (0, 1, 0), 5, 8, 4), 24))
    pose(o, (0, 0, 0), (0, 0, 20), 1.02)
    vue(54, 32, 5, 0, (0, 0, -1))
    lumiere((.95, .90, 1), 3.4, (.55, .30, 1), 16, (.80, .55, 1), 12, (.17, .13, .24))
    im = photo(o)
    T = Toile()
    fond(T, (.010, .004, .028), (.055, .020, .150), (.52, .20, 1.15), (-.3, .3), 1.1, 1.0, 6, "rayons")
    halo(T, (-.1, .1), .75, (.8, .35, 1.8), .65, 2.0)
    sujet(T, im, (1.3, .7, 3.0), (2.0, 1.4, 3.0), 1.0, 1.0, 1.4)
    V_ = [(0, (.006, .001, .030)), (.25, (.10, .02, .35)), (.55, (.55, .20, 1.45)), (.82, (1.4, .85, 2.5)), (1, (2.2, 1.8, 2.9))]
    c = np.array((-.48, .42))
    eclat_(T, c, .26, (1.6, 1.1, 2.9), 1.0, (15, 80, 140, 200, 255, 320), .30)
    feu(T, [([(-1.15, 1.02), (-.80, .74), tuple(c)], [.02, .085, .05]), ([tuple(c), (-.72, .20), (-1.05, .10)], [.05, .035, .004]), ([tuple(c), (-.30, .72), (-.22, 1.0)], [.05, .035, .004])], V_, 5, .05, 1.0, 2.6, .15, .7)
    etincelles(T, 26, tuple(c), .9, V_, 6, 120, .9, .006, .10, 2.4)
    fini(T, "p87_1")


def a2():
    """Cour de prison : une grille de fer se dresse, le sol ronge en vert dessous."""
    depart()
    o = []
    for i in range(5):
        x = -34 + 17 * i
        z = 34 - abs(i - 2) * 6.0
        o.append(tailler(net(tube([(x, 0, -40), (x, 0, 0), (x, 0, z)], [3.2, 2.9, 2.9], 7, M["fer_c"]), 22), 5, .5, 14, i))
        o.append(net(C_.pointe([(x, 0, z - 1), (x, 0, z + 5), (x, 0, z + 17)], 5.2, .1, "fer_c", 9, 6, None, [.7, 1.1, .03]), 16))
        o.append(net(lathe([(3.0, z - 4), (4.6, z - 3), (4.6, z - .5), (3.0, z + .5)], 9, M["laiton"], "bague"), 22))
        q = o[-1]
        setV(q, getV(q) + (x, 0, 0))
    for z in (8, -22):
        o.append(tailler(poutre([(-43, -2.6, z), (43, -2.6, z)], [3.4, 3.4], [2.0, 2.0], "fer_n", (0, 1, 0), 4, 8, 12, 20), 5, .6))
        for i in range(5):
            o.append(net(H.blob((-34 + 17 * i, -5.0, z), (2.0, 1.4, 2.0), "laiton", sub=2), 22))
    pose(o, (0, 0, 0), (0, 0, -24), 1.06)
    pose(o, (2, 0, 2))
    vue(54, 32, 9, 0, (0, 0, 2))
    lumiere((1, 1, .86), 3.4, (.55, 1, .08), 15, (1, .90, .40), 9, (.15, .19, .09))
    point((0, -30, -46), (.6, 1, .08), 24, 10)
    im = photo(o)
    T = Toile()
    fond(T, (.012, .018, .002), (.070, .105, .010), (.42, .70, .05), (0, -.55), 1.1, 1.0, 9)
    halo(T, (0, -.78), .85, (1.0, 1.7, .10), .85, 1.8)
    for r_ in (.98, .66):
        th = np.linspace(0, TAU, 50)
        feu(T, [([(math.cos(t) * r_, -.74 + math.sin(t) * r_ * .26) for t in th], [.018, .045, .018])], VENIN, 3, .03, .8, 2.3, 0, .6)
    sujet(T, im, (1.2, 2.4, .25), (2.0, 2.0, .7), 1.0, 1.0, 1.4)
    g = np.random.default_rng(5)
    feu(T, [([(x, -1.0), (x + g.uniform(-.05, .05), -.78 + g.uniform(0, .1)), (x + g.uniform(-.1, .1), -.52 + g.uniform(-.05, .16))], [.10, .08, .004]) for x in (-.86, -.55, -.20, .14, .46, .82)], VENIN, 5, .07, 1.0, 2.4, .35, .6)
    etincelles(T, 30, (0, -.5), 1.3, VENIN, 6, 90, .6, .007, .08, 2.2)
    fini(T, "p87_2")


def a3():
    """Chaines : quatre chaines tendues vers les coins, un cadenas ferme au milieu."""
    depart()
    o = []
    for i, (x, z) in enumerate(((-60, 52), (60, 56), (-60, -54), (60, -50))):
        d = C_.unit(A3(x, 0, z))
        o += chaine_([d * 13 + (0, 4, 0), d * 40 + (0, 2 - 2 * (i % 2), 0), A3(x, -4, z) * 1.12], 6.6, "fer_c", .66, 7, 14)
    L = [tailler(poutre([(0, -7, -21), (0, -9, -4), (0, -7, 9)], [16.5, 18.5, 16.0], [7, 9, 7], "laiton", (0, 1, 0), 5, 14, 8, 20), 7, .8)]
    L.append(net(tube([(math.cos(a) * 11.0, -7, 8 + math.sin(a) * 17) for a in np.linspace(0, PI, 17)], 3.6, 10, M["fer_c"]), 26))
    L.append(net(H.blob((0, -18.6, -4), (4.8, 1.4, 4.8), "noir", sub=3), 40))
    L.append(net(poutre([(0, -18.4, -6), (0, -17.6, -15)], [2.0, 4.4], [1.3, 1.3], "noir", (0, 1, 0), 5, 8, 4), 24))
    for x in (-1, 1):
        for z in (4.5, -16):
            L.append(net(H.blob((x * 12.5, -15.5, z), (2.0, 1.4, 2.0), "fer_c", sub=2), 22))
    pose(L, (0, 0, 2), (0, 0, 0), 1.12)
    vue(54, 34, 3, 0, (0, 0, 0))
    lumiere((1, .92, .84), 3.3, (1, .12, .06), 14, (1, .55, .20), 10, (.20, .10, .09))
    im = photo(o + L)
    T = Toile()
    fond(T, (.026, .003, .002), (.150, .014, .010), (1.15, .13, .07), (0, 0), 1.1, 1.0, 5, "rayons")
    halo(T, (0, 0), .75, (2.0, .30, .12), .75, 1.9)
    ROUGE_ = [(0, (.030, .002, .001)), (.25, (.32, .020, .012)), (.55, (1.35, .16, .07)), (.82, (2.1, .75, .30)), (1, (2.6, 1.6, .9))]
    for x, z in ((-1.1, .95), (1.1, 1.0), (-1.1, -1.0), (1.1, -.92)):
        feu(T, [([(x * .2, z * .2), (x * .62 + .04, z * .62 - .03), (x, z)], [.05, .11, .13])], ROUGE_, 3, .05, .55, 2.2, .1, .5)
    sujet(T, im, (2.6, .6, .30), (2.6, 1.6, .6), .95, 1.0, 1.4)
    etincelles(T, 34, (0, 0), 1.3, ROUGE_, 6, None, .5, .007, .10, 2.4, .4)
    fini(T, "p87_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 87)
