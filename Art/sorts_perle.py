"""Les cinq icones de sorts de Perle (256 x 256), dans la peinture de icones.py.

P Eclaboussures   0 Perle filante   1 Trouvaille   2 Bulle du sommeil   3 Porte d'eau
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_perle:P 0 1 2 3'   puis   'sorts_perle:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_perle as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

CORAIL = (1.0, .48, .50)
R_ = [(0, (.034, .006, .008)), (.25, (.34, .050, .055)), (.55, (1.15, .30, .27)), (.82, (1.95, 1.0, .88)), (1, (2.8, 2.2, 2.0))]
E_ = [(0, (.003, .016, .022)), (.25, (.016, .15, .18)), (.55, (.10, .72, .78)), (.82, (.75, 1.75, 1.75)), (1, (2.0, 2.8, 2.7))]
F_ = (0, -1, 0)


def matieres_():
    socle(CORAIL)
    C_.matieres_()
    gemme("eau", (.004, .040, .055), (.050, .42, .50), (.62, .98, .96), 1.3)
    gemme("eau_c", (.020, .14, .17), (.22, .72, .74), (.90, 1.0, .98), 1.5)
    gemme("rose_c", (.13, .012, .016), (.95, .20, .17), (1.0, .70, .60), 1.35)


def fond_(T, c=(0, 0), k=1.0, seed=3, genre="spirale", rose=0.0):
    a = np.array((.022, .150, .175)) * (1 - rose) + np.array((.27, .075, .070)) * rose
    fond(T, (.004, .010, .016), (.010, .046, .060), tuple(a), c, k, .85, seed, genre)


def lum(k=2.5, **kw):
    lumiere((1, .94, .86), k, (.20, .85, .95), 8, (1, .45, .38), 8, (.070, .115, .130), **kw)


def boule(T, c, r, k=1.0, creux=.42, teinte_=(.10, .55, .60), haut=(1.9, 2.4, 2.3), bas_=(1.8, .62, .52)):
    """Bulle peinte : bord fin et lumineux, coeur transparent, croissant blanc en haut a gauche, reflet corail en bas a droite."""
    dx, dy = (X - c[0]) / r, (Y - c[1]) / r
    q = np.hypot(dx, dy)
    m = sstep(1.02, .985, q)
    T.C = T.C * (1 - m * creux)[..., None]
    f = np.clip(q, 0, 1)
    T.ajoute(m * (f ** 7 * .95 + f ** 2.5 * .20) * k, np.array(teinte_) * 1.7)
    a = np.arctan2(dy, dx)
    dans_ = lambda a0, l: np.exp(-((((a - math.radians(a0) + PI) % TAU_ - PI) / l) ** 2))
    T.ajoute(m * np.exp(-((q - .80) / .085) ** 2) * dans_(135, .52) * 1.15 * k, haut)
    T.ajoute(m * np.exp(-((q - .86) / .055) ** 2) * dans_(-42, .62) * .85 * k, bas_)
    T.ajoute(np.exp(-(np.hypot(dx + .36, dy - .36) / .085) ** 2) * 1.2 * k, haut)
    T.ajoute(np.exp(-((q - 1) / (.020 + .004 / r)) ** 2) * .85 * k, haut)


def p():
    """Eclaboussures : la couronne d'eau qui jaillit autour de l'impact, une goutte de corail au milieu."""
    matieres_()
    g = np.random.default_rng(7)
    c, n = A3(0, 0, -30), 12
    a, w = np.meshgrid(np.linspace(-PI, PI, 97)[:-1], np.linspace(1, 0, 14))
    d_ = np.abs(np.cos(a * n / 2)) ** 2.2
    r = 25 + 8.5 * w ** 1.8 + 1.2 * d_ * w
    z = (17 + 13 * d_) * w
    G = np.stack([np.sin(a) * r, -np.cos(a) * r, z], 2) + c
    o = [C_.coque(G, "eau", None, tuple(c), 1.5, .5, .2, .2, -.5, 96, 14, True, (0, 0, 0, 0), angle=0)]
    for i in range(n):
        b = i * TAU_ / n
        e, f = A3(math.sin(b), -math.cos(b), 0), A3(math.cos(b), math.sin(b), 0)
        h = g.uniform(20, 38) * (1.12 if math.cos(b) < 0 else .90)
        P = [c + e * 32 + (0, 0, 22), c + e * 36 + (0, 0, 30), c + e * (39 + h * .12) + f * g.uniform(-3, 3) + (0, 0, 30 + h * .55), c + e * (41 + h * .30) + f * g.uniform(-5, 5) + (0, 0, 29 + h)]
        o.append(tu(P, [5.0, 3.8, 2.2, 1.7], 10, "eau", 16))
        t = np.array(P[-1])
        o.append(H.blob(tuple(t), (3.5, 3.5, 3.9), "eau_c", sub=3))
        if i % 3 == 0:
            o.append(H.blob(tuple(t + e * 5 + (0, 0, 8.5)), (2.2, 2.2, 2.6), "eau_c", sub=3))
    o += [H.blob(tuple(c + (0, 0, 1)), (27, 27, 3.2), "eau", sub=4), tu([c, c + (0, 0, 12), c + (0, 0, 27), c + (0, 0, 36)], [10, 5.2, 3.0, 2.2], 14, "eau", 18), H.blob(tuple(c + (0, 0, 47)), (10.5, 10.5, 11.5), "rose_c", sub=4)]
    vue(57, 32, 24, 0, (0, 0, -1))
    lum(2.6)
    im = photo(o)
    T = Toile()
    fond_(T, (0, -.1), 1.9, 5, "rayons")
    halo(T, (0, .0), .80, (.12, .62, .68), .8, 1.9)
    q = proj([c])[0]
    for R, k in ((.96, .7), (.78, 1.0)):
        anneau(T, tuple(q), R, .040, (.45, .95, .95), .40, k, 3, .4)
    sujet(T, im, (.8, 2.3, 2.5), (2.6, 1.0, .85), 1.35, .9, 1.35)
    q = proj([c + (0, 0, 47)])[0]
    halo(T, tuple(q), .36, (1.8, .55, .45), .75, 1.7)
    halo(T, tuple(q + (-.045, .05)), .045, (3, 2.8, 2.7), 1.3, 1.6)
    etincelles(T, 54, (0, -.2), 1.25, E_, 5, 90, .8, .0075, .05, 2.3, .3)
    fini(T, "p35_P")


def a0():
    """Perle filante : la perle s'est arretee, puis elle est repartie d'un trait ; sa route casse en deux."""
    matieres_()
    c = A3(24, 0, 20)
    o = [H.blob(tuple(c), (25, 25, 25), "nac", sub=5)]
    for i in range(3):                                                               # l'eau qui l'enveloppe encore
        a = np.linspace(.3, 4.6, 40) + i * TAU_ / 3
        k = np.linspace(0, 1, 40)
        ax, u, v = unit(A3(1, 0, .55)), unit(A3(-.55, 0, 1)), A3(0, 1, 0)
        P = c - ax * (-14 + 40 * k)[:, None] + (u * np.cos(a)[:, None] + v * np.sin(a)[:, None]) * (26.5 - 7 * k)[:, None]
        o.append(tu(P, np.sin(np.linspace(.12, .98, 40) * PI) * 2.7, 9, "eau_c" if i else "rose_c"))
    vue(56, 32, 0, 0)
    lum(2.7)
    im = photo(o)
    T = Toile()
    u = rot2(29)
    fond_(T, (.3, .3), 1.7, 4, (29,))
    q = proj([c])[0]
    coude = np.array((-.42, -.36))
    halo(T, tuple(q), .85, (.95, .34, .32), .8, 1.9)
    n_ = np.array((-u[1], u[0]))
    L = [([coude + n_ * s * .02, coude + (q - coude) * .35 + n_ * s * .13, coude + (q - coude) * .7 + n_ * s * .25, q + n_ * s * .26], [.02, .09, .13, .10]) for s in (-1, -.35, .35, 1)]
    feu(T, L, R_, 4, .05, .95, 2.2, -.4, .6, .9)
    v = np.array((-.46, .88))                                                        # premiere partie : elle venait d'en haut a gauche
    L = [([coude + v * 1.4 + (s * .02, 0), coude + v * .8 + (s * .03, 0), coude + v * .35, coude], [.008, .05, .075, .05]) for s in (-1, 1)]
    feu(T, L, E_, 6, .04, .9, 2.2, -.4, .6, .9)
    rayons(T, tuple(coude), (.6, 1.6, 1.7), 1.2, 5, 6, .6)                           # l'arret
    anneau(T, tuple(coude), .25, .030, (.5, 1, 1), 1.0, 1.1, 4, .4)
    halo(T, tuple(coude), .22, (1.4, 2.0, 2.0), 1.0, 1.5)
    halo(T, tuple(coude), .06, (3, 3, 3), 1.4, 1.6)
    sujet(T, im, (.8, 2.2, 2.4), (2.8, 1.1, .9), 1.25, .9, 1.2)
    halo(T, tuple(q + (-.15, .17)), .10, (3, 3, 2.9), 1.0, 1.7)
    arc(T, tuple(q), .53, -60, 118, .13, R_, 1.0, 0, 5, .9, 1.0, .75)
    etincelles(T, 46, tuple(q), 1.3, R_, 5, 209, .35, .0065, .09, 2.4, .3)
    fini(T, "p35_0")


def a1():
    """Trouvaille : une coquille s'ouvre dans le sable, la petite cle d'or brille dedans et trois bulles s'en vont."""
    matieres_()
    gemme("or_c", (.18, .060, .006), (1.0, .50, .06), (1.0, .88, .45), 1.4)
    Rm = lambda f, n: np.stack([np.cross(unit(A3(*f)), unit(A3(*n))), unit(A3(*f)), unit(A3(*n))])
    ch = A3(-4, 16, -20)
    o = C_.pose_([C_.coquille(50, "laquec", "nac", 9, 1.10, .20, (0, 0), 1.6, 1.8, 14, fil=(1.6, .9))], ch, Rm((.10, .20, 1), (0, 1, -.2)))
    o += C_.pose_([C_.coquille(46, "laquec", "nac", 9, 1.10, .24, (0, 0), 1.6, 1.8, 14, fil=(1.6, .9))], ch + (0, -1, -2), Rm((.02, -1, -.02), (0, .02, -1)))
    o += [H.blob(tuple(ch + (0, -23, -1.0)), (31, 20, 3.4), "nac", sub=4), C_.tournage(ch, [(0, -7), (4.5, -7), (4.5, 7), (0, 7)], "cuivr", 14, (1, 0, 0), 20)]
    K = []                                                                           # la cle, debout au milieu
    b = np.linspace(0, TAU_, 41)
    for s in (-1, 0, 1):
        K.append(tu(np.stack([s * 6.4 + np.cos(b) * 5.6, 0 * b, 27 + (5.5 if s == 0 else 0) + np.sin(b) * 5.6], 1), 1.9, 9, "or_c"))
    K += [tu([(0, 0, 22), (0, 0, 8), (0, 0, -14)], [2.6, 2.1, 2.1], 10, "or_c", 12), H.blob((0, 0, 20), (3.8, 3.8, 2.4), "or_c", sub=3)]
    K += [tu([(0, 0, z), (l, 0, z)], [2.0, 2.0], 6, "or_c", None, False) for z, l in ((-12.5, 8.5), (-7.0, 6.5))]
    pose(K, (3, -24, 0), (0, 24, 0), 1.0)
    pose(o + K, (0, 0, -7), (0, 0, -9), .92)
    vue(56, 32, 13, 0)
    lum(2.6)
    point((0, -26, -8), (1, .72, .36), 9, 6)
    im = photo(o + K)
    T = Toile()
    fond_(T, (0, .1), 1.7, 8, "rayons")
    rayons(T, (.0, -.1), (1.5, .80, .45), 1.4, 6, 6, 1.2)
    halo(T, (0, .0), .80, (.95, .40, .30), .75, 1.9)
    sujet(T, im, (.8, 2.2, 2.4), (2.8, 1.2, .9), 1.25, .9, 1.35)
    halo(T, (.05, .0), .38, (1.7, 1.0, .40), .55, 1.7)
    for c, r in (((-.62, .56), .25), ((.56, .66), .20), ((.02, .84), .125)):
        boule(T, c, r, 1.15)
    etincelles(T, 40, (0, -.1), 1.1, R_, 6, 90, .8, .0065, .05, 2.3, .2)
    fini(T, "p35_1")


def a2():
    """Bulle du sommeil : un oeil ferme derriere la paroi d'une grosse bulle, des dormeuses montent."""
    matieres_()
    mk("paupiere", (.62, .20, .15), .55, 0.0, lo=.55, hi=1.5, edge=1.2, scale=.10, ao=5, bump=.05, cavity=.6, genre=None)
    mk("paupiere2", (.38, .085, .080), .55, 0.0, lo=.55, hi=1.5, edge=1.0, scale=.10, ao=5, bump=.05, cavity=.6, genre=None)
    o = [H.blob((0, 6, 0), (33, 20, 21), "paupiere", sub=5)]
    t = np.linspace(-1, 1, 41)                                                       # ligne des cils, pli de la paupiere
    y_ = lambda x, z: 6 - 20 * math.sqrt(max(.02, 1 - (x / 33) ** 2 - (z / 21) ** 2)) - .6
    B = np.array([(x * 31, y_(x * 31, -5 - 7 * (1 - x * x)), -5 - 7 * (1 - x * x)) for x in t])
    o.append(tu(B, np.interp(t, [-1, -.6, 0, .6, 1], [.6, 2.2, 2.9, 2.4, .7]), 9, "sombre"))
    B2 = np.array([(x * 29, y_(x * 29, 13 - 9 * x * x), 13 - 9 * x * x) for x in t])
    o.append(tu(B2, np.sin(np.linspace(.03, .97, 41) * PI) * 1.5, 7, "paupiere2"))
    for i in range(9):                                                               # cils
        x = -.88 + 1.76 * i / 8
        a = B[int((x + 1) * 20)]
        d = unit(A3(x * 1.05, -.62, -1.0 + .30 * abs(x)))
        l = 13.5 + 4 * abs(x)
        o.append(tu([a, a + d * l * .5, a + d * l * .9 + (x * 2.5, 0, 1.6), a + d * l + (x * 5.0, 0, 4.6)], [1.9, 1.5, .8, .1], 7, "sombre", 14))
    B3 = np.array([(x * 33 + 1, y_(x * 24, 16) - 1.5, 25 + 6.5 * (1 - (x - .15) ** 2) - 3) for x in t])             # sourcil
    o.append(tu(B3, np.interp(t, [-1, -.5, .3, 1], [2.6, 3.2, 2.4, .2]), 8, "eau"))
    pose(o, (0, 0, -2), (0, 6, 0), .92)
    vue(56, 32, 0, 0)
    lum(2.5)
    im = photo(o)
    T = Toile()
    fond_(T, (0, 0), 1.6, 9)
    halo(T, (0, 0), 1.0, (.10, .55, .62), .8, 2.2)
    sujet(T, im, (.7, 1.8, 2.0), (2.6, 1.0, .85), 1.15, .7, 1.2)
    boule(T, (0, -.01), .86, 1.25, .10)
    for q, sd in ((200, 3), (20, 6)):                                                 # la torpeur tourne autour
        arc(T, (0, -.01), .97, q, q + 105, .09, E_, 1.0, 0, sd, .8, .9, .7)
    for c, r in (((.70, .74), .17), ((.86, .40), .085), ((-.80, .74), .11), ((-.86, -.70), .09)):
        boule(T, c, r, 1.2)
    etincelles(T, 26, (0, 0), 1.2, E_, 4, 90, .9, .006, .03, 2.0, .3)
    fini(T, "p35_2")


def a3():
    """Porte d'eau : un hublot de cuivre ouvert en plein courant, l'eau y tourne et une lumiere attend au bout."""
    matieres_()
    c = A3(6, 0, -2)
    o = [C_.bague_(c, [(33, -5), (44, -5), (46, -1), (46, 3), (43, 6), (37, 7), (34, 5), (33, 1), (33, -5)], "cuivr", 56, F_, 24), C_.bague_(c + (0, -5.4, 0), [(37.5, 0), (41.5, 0), (41, 1.8), (38, 1.8), (37.5, 0)], "nac", 56, F_, 24)]
    for i in range(12):
        d = A3(math.sin(i * TAU_ / 12 + .13), 0, math.cos(i * TAU_ / 12 + .13))
        o.append(H.blob(tuple(c + d * 43.6 + (0, -5.4, 0)), (2.7, 2.2, 2.7), "nac", sub=2))
    V = [C_.bague_((0, 0, 0), [(0, 1), (32, 1), (37, 0), (39.5, -1.5), (39.5, -4), (36, -5), (0, -5)], "cuivr", 48, F_, 24)]                      # le battant, rabattu a gauche
    V += [C_.bague_((0, 0, 0), [(20, .8), (24, .8), (24, 3.2), (20, 3.2), (20, .8)], "nac", 40, F_, 24)]
    for i in range(4):
        d = A3(math.sin(i * PI / 2 + .4), 0, math.cos(i * PI / 2 + .4))
        V.append(tu([(0, -5, 0), d * 13 + (0, -5, 0), d * 25 + (0, -3.8, 0)], [3.0, 2.2, 2.4], 9, "laquec", 10))
    V += [tu(cercle((0, 0, 0), 15, 41, y=0) + (0, -6.4, 0), 2.7, 9, "laquec"), H.blob((0, -6, 0), (5.2, 3.4, 5.2), "nac", sub=3)]
    pose(V, (39.5, 0, 0), (0, 0, 0), 1.0)
    pose(V, tuple(c + (-46, -6, 0)), (0, 0, 118), 1.0)
    pose(o + V, (5, 0, 0), (0, 0, -8), .90)
    vue(56, 32, 6, 4)
    lum(2.6)
    im, ib = photo(o), photo(V)
    T = Toile()
    q = proj([np.array(c) * .9 + (5, 0, 0)])[0]
    R = .555
    fond_(T, (-.4, .2), 1.3, 7)
    d = np.hypot(X - q[0], Y - q[1])
    T.assombrit(sstep(R * 1.1, R * .9, d) * .9)
    a, l = np.arctan2(Y - q[1], X - q[0]), np.log(d + .03)                            # le tourbillon, dans le cadre
    v = np.clip(.5 + .5 * np.sin(a * 5 + l * 6.5 + bruit(X * 3, Y * 3, 3, 4) * 2.2), 0, 1) ** 1.6
    v = v * (.55 + .7 * np.exp(-(d / .26) ** 2)) + np.exp(-(d / .12) ** 2) * .8
    T.couvre(np.asarray(I.rampe(np.clip(v, 0, 1).astype(np.float32), E_)), sstep(R * 1.06, R * .98, d))
    halo(T, tuple(q), .34, (.9, 2.0, 2.0), 1.0, 1.6)
    halo(T, tuple(q), .11, (3, 2.7, 2.5), 1.5, 1.6)
    sujet(T, im, (.8, 2.2, 2.4), (2.8, 1.2, .9), 1.25, .3, 1.35)
    L = []
    g = np.random.default_rng(4)
    for i in range(9):                                                               # l'eau deborde vers nous
        b = -112 + g.uniform(-62, 62)
        p0 = q + rot2(b) * R * .86
        L.append(([q + rot2(b - 40) * R * .5, p0, p0 + rot2(b + 12) * .26, p0 + rot2(b + 35) * g.uniform(.42, .62)], [.03, .075, .06, .01]))
    feu(T, L, E_, 5, .05, .9, 2.2, .35, .45, .92)
    sujet(T, ib, (.8, 2.2, 2.4), (2.8, 1.2, .9), 1.35, .9, 1.35)
    arc(T, tuple(q), .72, 95, -60, .10, R_, 1.0, 0, 5, .9, .9, .7)
    etincelles(T, 50, tuple(q), 1.2, E_, 6, None, .5, .007, .06, 2.3, .4)
    fini(T, "p35_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 35)
