"""Les cinq icones de sorts de Cassien (256 x 256), dans la peinture de icones.py.

P Coup de grace   0 Etoiles de cuivre   1 Ombre   2 Fauche   3 Marque de mort
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_cassien:P 0 1 2 3'   puis   'sorts_cassien:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_cassien as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

CUIVRE = (1.0, .34, .16)
R_ = [(0, (.030, .003, .002)), (.25, (.34, .040, .014)), (.55, (1.25, .32, .11)), (.82, (2.2, 1.05, .50)), (1, (2.9, 2.2, 1.6))]
LAMPE = [(0, (.020, .012, .002)), (.25, (.26, .13, .010)), (.55, (1.10, .72, .12)), (.82, (2.1, 1.7, .60)), (1, (2.8, 2.6, 1.7))]
FROID = [(0, (.004, .008, .020)), (.25, (.05, .10, .20)), (.55, (.50, .70, 1.0)), (.82, (1.4, 1.7, 2.1)), (1, (2.5, 2.7, 2.9))]


def matieres_():
    socle(CUIVRE)
    C_.matieres_()
    mk("cuivre_i", (.470, .150, .062), .60, .25, lo=.45, hi=1.55, edge=1.7, scale=.10, ao=7, bump=.08, cavity=.95, genre=None)
    mk("gant_i", (.050, .036, .040), .5, 0.0, lo=.5, hi=2.1, edge=1.8, scale=.10, ao=6, bump=.14, cavity=.9, genre=None)
    mk("laine", (.030, .027, .040), .85, 0.0, lo=.5, hi=2.0, edge=1.6, scale=.06, ao=9, bump=.16, cavity=.95, genre=None)
    mk("cire_b", (.640, .540, .400), .4, 0.0, lo=.7, hi=1.25, edge=1.0, scale=.08, ao=6, bump=.06, cavity=.8, genre=None)
    mk("cire", (.520, .026, .020), .26, 0.0, lo=.6, hi=1.5, edge=1.4, scale=.08, ao=5, bump=.05, cavity=.9, genre=None)
    mk("papier", (.600, .470, .290), .7, 0.0, lo=.6, hi=1.3, edge=1.6, scale=.05, ao=8, bump=.10, cavity=.9, genre=None)
    mk("etoffe_a", (.460, .080, .034), .7, 0.0, lo=.55, hi=1.5, edge=1.2, scale=.08, ao=6, bump=.10, cavity=.9, genre=None)
    mk("sombre_e", (.020, .015, .018), .7, 0.0, lo=.6, hi=1.6, edge=1.0, scale=.1, ao=3, bump=.0, cavity=.6, genre=None)


def lum(k=2.8, g=(1, .30, .14), d=(1, .62, .35), amb=(.12, .10, .12)):
    lumiere((1, .90, .78), k, g, 9, d, 8, amb)


def masque_(capuche=True, s=1.0):
    """Le masque, en gros : cuivre martele, fentes allumees, felure agrafee d'or."""
    v = C_.Vol((-34, -40, -48), (34, 26, 46), .85)
    w = v.new()
    w.add(C_.ell((0, 6, 4), (27, 27, 35)))
    w.add(C_.limb([(0, -6, -18), (0, -8, -34)], [20, 9]), 8)
    w.add(C_.limb([(0, -20, 14), (0, -29, -4), (0, -31, -12), (0, -25, -18)], [4.0, 4.6, 5.4, 2.6]), 4)
    w.add(C_.mir(C_.limb([(3, -21.5, 13.5), (14, -19.5, 16.5), (25, -5, 14)], [2.8, 4.0, 2.4])), 4)
    w.add(C_.mir(C_.limb([(9, -21, -8), (20, -12, -6), (26, 4, 2)], [2.2, 4.0, 2.2])), 6)
    ax = np.abs(v.X)
    f = np.minimum(C_.seg2(ax, v.Z, (6.5, 3.2), (13, 5.4))[0] - 2.7, C_.seg2(ax, v.Z, (13, 5.4), (21, 10.5))[0] - 1.7)
    f = np.maximum(f, v.Y - 2)
    D = np.maximum(w.D, -np.maximum(f, -(w.D + 6))).astype(np.float32)
    fe = np.minimum(C_.seg2(v.X, v.Z, (-12, 11), (-8, 20))[0], np.minimum(C_.seg2(v.X, v.Z, (-8, 20), (-13, 26))[0], C_.seg2(v.X, v.Z, (-13, 26), (-9, 38))[0])) - .8
    D = np.maximum(D, -np.maximum(np.maximum(fe, v.Y - 2), -(w.D + 3))).astype(np.float32)
    g = np.random.default_rng(3)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1)
    for i in range(80):
        c = C_.unit(A3(g.uniform(-1, 1), -1.0, g.uniform(-1.2, 1.1))) * (27, 27, 35) + (0, 6, 4)
        D = np.maximum(D, D + .9 * np.clip(1 - ((P - c) ** 2).sum(-1) / g.uniform(4.5, 8) ** 2, 0, 1)).astype(np.float32)
    o = [C_.tailler(v.mesh(D, M["cuivre_i"], 15000), 1.8, .45)]
    o.append(C_.plaque(v, w.D, -6.5, -5.5, (f - 2.0).astype(np.float32), "braise_d", 700, .1))
    e = C_.arbre_(o[0])
    sur = lambda x, z, off=.3: A3(x, C_.hauteur_(e, A3(x, 0, z), A3(0, -1, 0), 60) * -1 - off, z)
    for s_ in (1, -1):
        for i, (x0, z1) in enumerate(((8, -27), (13.5, -21), (18.5, -14))):
            o.append(tu([sur(s_ * (x0 + .5 * k), z) for k, z in enumerate(np.linspace(-3 + i, z1, 9))], [.5, .95, 1.0, .9, .1], 6, "acier_n"))
    for z in (17, 30):
        o.append(tu([sur(x, z + .8 * i, .5) for i, x in enumerate((-17, -13, -9, -5))], [.9, 1.15, 1.15, .9], 7, "or_a"))
    if capuche:
        u = C_.Vol((-52, -34, -58), (52, 50, 62), 1.25)
        k = u.new()
        k.add(C_.ell((0, 12, 8), (38, 36, 46)))
        k.add(C_.limb([(0, -8, 48), (0, -26, 46)], [16, 5]), 14)
        k.add(C_.ell((0, 14, -48), (54, 30, 22)), 16)
        th = np.arctan2(u.X, -(u.Y - 12))
        D2 = k.D - 2.0 * np.sin(u.Z * .20 + 2.4 * np.cos(th)) - 2.4 * (np.abs(np.sin(th * 4 + u.Z * .05)) - .5) * sstep(-10, -34, u.Z)
        D2 = np.maximum(D2, -u.full(C_.ell((0, -22, 2), (28.5, 44, 38.5))))
        o.append(C_.tailler(u.mesh(D2.astype(np.float32), M["laine"], 9000), 6.0, 1.3))
    return o


def p():
    """Coup de grace : la main griffee de cuivre mouche une bougie."""
    matieres_()
    o = []
    B_ = A3(-8, 0, -16)                                                             # la bougie
    o += [C_.tournage(B_ - (0, 0, 44), [(0, 0), (13, 0), (13.5, 3), (12.6, 30), (12.8, 40), (11.6, 44), (9, 42.5), (0, 41)], "cire_b", 22, (0, 0, 1), 24), tu([B_ - (0, 0, 3), B_ + (.8, 0, 3.5), B_ + (2, 0, 7)], [1.1, .9, .7], 7, "sombre")]
    g = np.random.default_rng(2)
    for i in range(7):                                                             # coulures
        b = i * TAU_ / 7 + g.uniform(-.3, .3)
        l = g.uniform(8, 26)
        d = A3(math.cos(b), math.sin(b), 0)
        o.append(tu([B_ + d * 11 - (0, 0, 1.0), B_ + d * 13.2 - (0, 0, 4), B_ + d * 13.4 - (0, 0, l * .7), B_ + d * 13.2 - (0, 0, l)], [1.6, 2.0, 2.2, 1.4], 8, "cire_b", 12))
    o.append(C_.tournage(B_ - (0, 0, 50), [(0, 0), (26, 0), (28, 3), (27, 6), (15, 6.5), (14, 12), (0, 12)], "cuivre_b", 26, (0, 0, 1), 24))
    F = B_ + A3(2, 0, 14)                                                          # la main vient d'en haut a droite
    doigts = [([(44, 6, 50), (30, -8, 44), (14, -14, 34), (F[0] + 5.5, -6, F[2] + 9)], (8.4, 7.4, 6.2, 5.0)), ([(42, 8, 58), (22, 2, 60), (3, 2, 50), (F[0] - 6, 3, F[2] + 12)], (8.0, 7.0, 5.9, 4.8)),
              ([(46, 12, 60), (28, 14, 68), (4, 14, 64), (-14, 8, 47)], (7.8, 6.8, 5.8, 4.6)), ([(50, 14, 52), (44, 20, 38), (36, 14, 20), (28, 6, 8)], (7.2, 6.2, 5.2, 4.2))]
    for k, (P, r) in enumerate(doigts):
        S_ = spline(np.array(P, float), 28)
        o.append(tu(S_, np.interp(np.linspace(0, 1, 28), [0, .33, .66, 1], r), 12, "gant_i"))
        T_ = C_.unit(np.gradient(S_, axis=0))
        for i in (8, 11, 17, 20, 24):
            rr = float(np.interp(i / 27, [0, .33, .66, 1], r))
            o.append(C_.bague_(S_[i], [(rr * .8, -2.0), (rr * 1.10, -1.7), (rr * 1.18, .8), (rr * .9, 1.6), (rr * .8, -2.0)], "cuivre_m", 14, tuple(T_[i]), 18))
        d = T_[-1]
        bas = (B_ + A3(2, 0, 9)) if k < 2 else S_[-1] + d * 16 + A3(-4, -2, -8)
        o.append(C_.pointe([S_[-1] - d * 2, S_[-1] * .5 + bas * .5 + A3(3.2 if k == 0 else -3.0, -1, 2), bas], r[3] * 1.08, .15, "cuivre_m", 10, 12, None, [1, .75, .04]))
    pose(o, (2, 0, -7), (0, 0, 0), 1.0)
    vue(58, 32, 4, -4, (2, 0, 2))
    lum(2.7, (1, .60, .16), (.30, .35, .85))
    point(tuple(B_ + A3(0, -14, 8)), (1, .60, .16), 5, 4)
    im = photo(o)
    T = Toile()
    e = proj([tuple(B_ + A3(4, 0, 10) + A3(0, 0, -7))])[0]
    fond(T, (.010, .010, .008), (.044, .040, .024), (.52, .36, .060), tuple(e), 1.35, .75, 4, "spirale")
    halo(T, e, .55, (1.5, .95, .20), .9, 1.7)
    sujet(T, im, (2.4, 1.6, .5), (.8, .9, 2.4), 1.35, .9, 1.35)
    feu(T, [([e + (-.01, -.03), e + (-.06, .05), e + (-.12, .10), e + (-.24, .15)], [.030, .050, .030, .004]), ([e + (.0, -.03), e + (.05, .04), e + (.13, .06), e + (.20, .12)], [.028, .045, .025, .004]), ([e + (0, -.05), e + (.0, .03), e + (.01, .10)], [.030, .045, .008])], LAMPE, 3, .03, 1.2, 3.0, .3, .8, 1.0)
    halo(T, e, .16, (2.6, 1.9, .7), 1.1, 1.6)
    for sx, l in ((-1, .9), (1, .7)):                                              # la fumee s'echappe deja
        P = [e + (sx * .10, .10), e + (sx * .30, .26), e + (sx * .20 - .12, .55), e + (sx * .42 - .2, l)]
        k_, t_, _ = trait(P, [.010, .035, .05, .02], 30, .02 * np.sin(Y * 16), 0)
        T.ajoute(np.clip(k_, 0, 1) * (1 - t_) * .55 * (1 - im.a), (.8, .75, .62))
    etincelles(T, 30, tuple(e), .7, LAMPE, 5, 100, .9, .006, .06, 2.4, .1)
    fini(T, "p52_P")


def a0():
    """Etoiles de cuivre : trois etoiles partent en eventail ; les traits font demi-tour."""
    matieres_()
    o = []
    for (x, z), s, r in (((-31, 13), .82, 20), ((2, 30), 1.0, -15), ((34, 8), .82, -40)):
        q = C_.etoile_((0, 0, 0), (0, -1, 0), (0, 0, 1), 20, 3.0, .32)
        q += [C_.bague_((0, 0, 0), [(3.4, -3.4), (5.6, -2.6), (5.6, 2.6), (3.4, 3.4), (3.4, -3.4)], "cuivre_b", 18, (0, -1, 0), 20)]
        pose(q, (0, 0, 0), (18, r, 14), s)
        pose(q, (x, 0, z), (0, 0, 0), 1.0)
        o += q
    vue(56, 32, 4, 0)
    lum(3.0, (.25, .80, .85), (1, .55, .28))
    im = photo(o)
    T = Toile()
    c = np.array((0, -.92))
    fond(T, (.003, .016, .020), (.010, .056, .064), (.05, .32, .36), (0, 0), 1.3, 1.1, 7, "rayons")
    for (x, y), k in (((-.55, .23), 1), ((.04, .54), 0), ((.61, .14), -1)):
        d = np.array((x, y)) - c
        n = np.array((-d[1], d[0])) / np.linalg.norm(d)
        k_, t_, _ = trait([c, c + d * .5 - n * .03 * k, np.array((x, y))], [.02, .055, .10], 24)
        T.ajoute(I.flou(np.clip(k_, 0, 1), 10) * .7, R_[2][1])
        T.couvre(np.asarray(I.rampe(np.clip(k_, 0, 1) * (.3 + .7 * t_), R_)), sstep(0, .25, k_) * (.15 + .85 * t_))
    fleche(T, (-.55, .20), .42, 62, 236, .11, R_, 1.0, 3, .11)
    fleche(T, (.60, .12), .42, 118, -56, .11, R_, 1.0, 5, .11)
    halo(T, (0, .3), .9, (1.1, .34, .13), .5, 1.8)
    sujet(T, im, (.7, 2.0, 2.2), (3.0, 1.3, .6), 1.45, .95, 1.4)
    for q in ((-.55, .23), (.04, .54), (.61, .14)):
        halo(T, q, .14, (2.2, .55, .18), .9, 1.6)
    etincelles(T, 44, tuple(c), 1.7, R_, 6, 90, .5, .006, .09, 2.4, .25)
    fini(T, "p52_0")


def a1():
    """Ombre : lui devant, son ombre derriere, plus grande, et qui regarde aussi."""
    matieres_()
    o = masque_(True)
    pose(o, (0, 0, 0), (0, 0, 24), .74)
    pose(o, (-18, 0, -14), (0, 0, 0), 1.0)
    vue(56, 32, 3, 0)
    lum(1.9, (.42, .24, 1), (.50, .22, 1))
    im = photo(o)
    T = Toile()
    fond(T, (.010, .005, .026), (.046, .020, .110), (.36, .14, .80), (.35, .3), 1.35, 1.0, 8, "spirale")
    halo(T, (.35, .30), .75, (.55, .20, 1.3), .7, 1.8)
    x, y = X - .34 + .05 * np.sin(Y * 6), Y - .18                                    # l'ombre : une capuche deux fois plus grande
    d = np.minimum(np.hypot(x / .43, (y - .14) / .56), np.hypot(x / .86, (y + 1.02) / .72))
    d = np.minimum(d, np.hypot((x + .05) / .24, (y - .52) / .32))
    b = 1.02 - d + .10 * bruit(X * 4, Y * 4, 4, 5)
    m = I.flou(sstep(-.02, .05, b).astype(np.float32), 2)
    T.couvre(np.ones((S, S, 1)) * np.array((.012, .005, .022)), m)
    T.ajoute(np.clip(m - I.flou(np.roll(np.roll(m, 6, 1), -5, 0), 3), 0, 1) * .9, (1.0, .42, 2.2))
    for s in (1, -1):                                                              # ses yeux
        P = [np.array((.34 + s * .07 - .06, .235)), np.array((.34 + s * .17 - .06, .265)), np.array((.34 + s * .27 - .06, .335))]
        k_, _, _ = trait(P, [.022, .036, .006], 24)
        T.ajoute(np.clip(k_, 0, 1) ** .7 * 1.6, (2.6, .70, .30))
        T.ajoute(I.flou(np.clip(k_, 0, 1), 12) * 1.3, (1.8, .30, .14))
    r = np.random.default_rng(4)
    L = []
    for i in range(9):                                                             # l'ombre fume
        a = np.array((r.uniform(.0, .95), r.uniform(.2, .75)))
        L.append(([a, a + (r.uniform(-.1, .1), .18), a + (r.uniform(-.18, .18), .38)], [.05, .035, .004]))
    feu(T, L, [(0, (.010, .004, .020)), (.25, (.03, .012, .07)), (.55, (.10, .04, .26)), (.82, (.35, .15, .8)), (1, (.8, .4, 1.6))], 5, .08, .9, 2.4, .5, .2, .8)
    sujet(T, im, (1.1, .5, 2.6), (1.2, .55, 2.8), 1.25, .95, 1.3)
    for q in proj([(-20.2, -18.8, -9.4), (-2.6, -11.0, -9.4)]):                      # la lueur des fentes
        halo(T, q, .085, (2.4, .85, .28), .9, 1.6)
    etincelles(T, 30, (.2, .1), 1.1, rampe_((.55, .25, 1.0)), 6, 80, .8, .0055, .07, 2.1, .2)
    fini(T, "p52_1")


def a2():
    """Fauche : la griffe double balaie tout autour ; deux sillons d'acier froid."""
    matieres_()
    o = C_.griffe_double()
    pose(o, (0, 0, -46), (0, 0, 90), 1.0)
    pose(o, (0, 0, 0), (0, 62, 0), .80)
    pose(o, (4, -6, -20), (-22, 0, 0), 1.0)
    vue(56, 32, 14, 0)
    lum(3.0, (.45, .70, 1), (1, .48, .24), (.10, .12, .16))
    im = photo(o)
    T = Toile()
    fond(T, (.006, .010, .018), (.028, .044, .072), (.18, .32, .52), (0, 0), 1.3, 1.0, 9, "spirale")
    halo(T, (0, -.05), .8, (.35, .60, 1.0), .7, 1.8)
    for R, w, k, inc in ((.98, .30, 1.0, -8), (.70, .24, .95, -8)):
        arc(T, (0, -.02), R, 190, -128, w, FROID, .60, inc, 3 + int(R * 10), k, 1.4, .92)
    arc(T, (0, -.02), .84, 178, -110, .05, R_, .60, -8, 9, 1.2, 1.3, .9)
    sujet(T, im, (.9, 1.6, 2.8), (3.0, 1.3, .6), 1.45, .95, 1.4)
    arc(T, (0, -.02), .98, 330, 232, .16, FROID, .60, -8, 4, 1.0, 1.4, .8)           # le sillon repasse devant
    etincelles(T, 56, (0, -.05), 1.15, FROID, 8, None, .5, .006, .09, 2.4, .5)
    etincelles(T, 20, (.3, -.2), .8, R_, 9, None, .5, .007, .07, 2.6, .2)
    fini(T, "p52_2")


def a3():
    """Marque de mort : le contrat, son sceau de cire, et la griffure qui le resilie."""
    matieres_()
    U, W_ = np.meshgrid(np.linspace(-1, 1, 23), np.linspace(-1, 1, 29))
    g = np.random.default_rng(5)
    bx = 1 + .035 * np.sin(W_ * 17) + .03 * np.sin(W_ * 41 + 1)
    bz = 1 + .03 * np.sin(U * 15 + 1) + .02 * np.sin(U * 37)
    G = np.stack([U * 31 * bx, -2.6 * np.sin(U * 2.2 + .5) - 9 * np.clip(np.abs(W_) - .80, 0, 1) * np.sign(W_) * 5, W_ * 41 * bz], 2)
    o = [C_.coque(G, "papier", None, (0, 60, 0), .7, .4, .2, .1, 0, 26, 34, False, (0, 0, 0, 0), True, angle=30)]
    y = lambda x: -2.6 * math.sin(x / 31 * 2.2 + .5) - 1.0
    for i in range(8):                                                             # l'ecriture
        z = 28 - 5.8 * i
        x = -23.0
        fin = 23 - (i * 7 % 11)
        while x < fin:
            l = g.uniform(3.5, 8)
            o.append(tu([(x, y(x), z), (x + l * .5, y(x + l * .5), z + g.uniform(-.7, .7)), (x + l, y(x + l), z)], [.55, .85, .4], 5, "sombre_e"))
            x += l + 2.2
    c = A3(6, y(6) - 1.5, -24)
    o += [C_.tailler(C_.tournage(c, [(0, 0), (12.5, 0), (13.8, 1.2), (12.8, 3.0), (10.0, 3.2), (9.4, 2.4), (0, 2.4)], "cire", 26, (0, -1, 0), 30), 3, .8)]
    f = c + A3(0, -2.9, 0)
    for s in (1, -1):                                                              # dans la cire : le masque
        o.append(tu([f + (s * 1.6, 0, 1.0), f + (s * 4.0, 0, 1.8), f + (s * 6.4, 0, 3.6)], [.7, 1.3, .3], 7, "braise_d"))
    o.append(tu(np.stack([f[0] + 7.4 * np.sin(np.linspace(0, TAU_, 33)) * (1 - .18 * (np.cos(np.linspace(0, TAU_, 33)) < 0)), np.full(33, f[1]), f[2] + 8.0 * np.cos(np.linspace(0, TAU_, 33))], 1), .55, 6, "cire"))
    pose(o, (-3, 0, 0), (0, -9, 0), 1.06)
    vue(56, 32, 3, 8)
    lum(2.6, (1, .22, .12), (1, .70, .45))
    im = photo(o)
    T = Toile()
    fond(T, (.026, .003, .006), (.105, .010, .016), (.80, .070, .050), (0, 0), 1.6, 1.0, 5, "rayons")
    rayons(T, (0, 0), (1.7, .30, .16), 1.2, 4, 6, 1.3)
    halo(T, (0, 0), .95, (1.3, .20, .10), .8, 1.8)
    sujet(T, im, (3.0, .8, .4), (3.0, 1.8, 1.0), 1.15, .95, 1.3)
    for i, (dx, w) in enumerate(((-.30, .075), (.0, .100), (.30, .075))):            # trois griffures en travers
        P = [np.array((.46 + dx * .9, .92 - .05 * i)), np.array((.12 + dx * .95, .28)), np.array((-.22 + dx, -.36)), np.array((-.40 + dx, -.94 + .06 * i))]
        q, t_, _ = trait(P, [.004, w * .9, w, .004], 26, .012 * bruit(X * 7, Y * 7, 3, i), 0)
        T.assombrit(I.flou(sstep(-.35, .15, q).astype(np.float32), 5) * .75)
        T.couvre(np.asarray(I.rampe(np.clip(np.clip(q, 0, 1) ** .6 * (1.05 + .4 * bruit(X * 9, Y * 9, 3, 4)), 0, 1), R_)) * 1.15, sstep(0, .20, q))
        T.ajoute(I.flou(np.clip(q, 0, 1), 16) * .75, (1.6, .34, .12))
    etincelles(T, 56, (0, 0), 1.1, R_, 7, None, .5, .0065, .08, 2.6, .2)
    fini(T, "p52_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 52)
