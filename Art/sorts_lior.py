"""Icones de sorts de Lior (256 x 256, pleines, sans bord), dans la peinture de icones.py.

P Elan du voleur   0 Tir franc   1 Marque au tresor   2 Raccourci   3 Grande traversee
Lancer : pool.ps1 -Max 2 'sorts_lior:P 0 1' 'sorts_lior:2 3'      puis 'sorts_lior:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import armes
import icones as I
import h_lior as HL
import bd
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
BLEU = (.16, .60, 1.0)
AZUR = [(0, (.004, .010, .050)), (.28, (.012, .075, .42)), (.55, (.07, .42, 1.55)), (.82, (.55, 1.45, 2.6)), (1, (2.0, 2.7, 3.0))]


def facettes(o):
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    return o


def gantelet_():
    armes.tissus()
    HL.matieres_()
    return HL.boussole()


def aiguille(l=60.0, w=5.0):
    """L'aiguille-lame de la boussole, pointe vers +X, face a la camera."""
    W = [(0, w * .34), (.10, w * .72), (.24, w), (.40, w * .92), (.72, w * .52), (1, 0)]
    c = [(-1, 0, "tranchant"), (-.60, .72, "laiton_a"), (-.50, .90, "corps"), (-.30, 1.0, "laiton_a"), (-.22, 1.15, "cristal"), (0, 1.5, "cristal2"), (.22, 1.15, "laiton_a"), (.30, 1.0, "corps"), (.50, .90, "laiton_a"), (.60, .72, "tranchant"), (1, 0, None)]
    o = armes.tranche([(0, 0, 0), (l, 0, 0)], W, W, [(0, w * .30), (.3, w * .36), (.8, w * .2), (1, .1)], c, 50, nrm=(0, 1, 0), angle=18)
    W = [(0, w * .34), (.3, w * .5), (.7, w * .36), (.86, w * .95), (1, .1)]
    return o + armes.tranche([(0, 0, 0), (-l * .42, 0, 0)], W, W, [(0, w * .30), (1, .2)], [(-1, .05, "argent_a"), (-.35, .85, "corps"), (0, 1.1, "corps"), (.35, .85, "argent_a"), (1, .05, None)], 26, nrm=(0, 1, 0), angle=18)


def sP():
    """Elan du voleur : la boussole s'emballe, l'aiguille tourne a toute vitesse."""
    base()
    A, _ = gantelet_()
    pose(A, (0, 0, 0), (0, 0, 180))
    pose(A, (21, 0, 0), (0, 0, 0))
    pose(A, (0, 0, 0), (14, 0, 0))
    pose(A, (-3, 0, -3), (0, -42, 0), 1.0)
    vue(38, 34)
    lumiere((1, .93, .80), 2.7, (.16, .55, 1), 9, (.45, .80, 1), 8, (.085, .11, .18))
    im = photo(A)
    T = Toile()
    c = np.array((-.08, -.08))
    fond(T, (.004, .008, .026), (.016, .050, .150), (.07, .34, .95), c, 1.15, .85, 4, "spirale", 1.5)
    rayons(T, c, (.30, 1.0, 2.3), .7, 3, 6, 1.1)
    for i, (R, a, b, w) in enumerate(((.93, 200, 20, .22), (.90, 20, -150, .20), (.70, 290, 120, .12))):
        arc(T, c, R, a, b, w, AZUR, 1.0, 0, i + 2, 1.0, 1.0, .85)
    sujet(T, im, (.5, 1.5, 3.0), (.8, 1.9, 3.0), 1.30, .85, 1.1)
    for i, (R, a, b, w) in enumerate(((.62, 118, 40, .13), (.62, -62, -140, .13), (.99, 100, 47, .12))):
        arc(T, c, R, a, b, w, AZUR, 1.0, 0, i + 9, .95, 1.2, .80)
    halo(T, c, .13, (1.1, 1.9, 2.8), .9, 1.5)
    u = np.array((math.cos(math.radians(42)), math.sin(math.radians(42))))
    halo(T, c + u * 1.0, .16, (.9, 1.9, 2.9), .9, 1.4)
    etincelles(T, 54, c, 1.25, BLEU, 5, None, .5, .0055, .08, 2.2, .5)
    fini(T, "p10_P")


def s0():
    """Tir franc : l'aiguille de lumiere file droit et creve l'air."""
    base()
    armes.tissus()
    HL.matieres_()
    o = aiguille(64, 11.5)
    pose(o, (-12, 0, 0), (28, 0, 0))
    pose(o, (0, 0, 0), (0, 0, -30))
    pose(o, (0, 0, 0), (0, -40, 0), 1.0)
    e = [place(facettes(rock(80 + i, (s, s * .6, s * .5), 9, 2, .45, .85, .01, 0, M["cristal"])), p, (i * 40, i * 77, i * 23)) for i, (p, s) in enumerate((((30, 0, 46), 8), ((44, 6, 24), 6), ((12, 5, 44), 5), ((46, 0, 6), 5), ((0, 0, 46), 4)))]
    vue(50, 38)
    lumiere((1, .95, .85), 2.6, (.16, .55, 1), 9, (.45, .80, 1), 8, (.085, .11, .18))
    im, ie = photo(o), photo(e)
    T = Toile()
    q = np.array((.50, .44))
    d = np.array((math.cos(math.radians(40)), math.sin(math.radians(40))))
    n = np.array((-d[1], d[0]))
    fond(T, (.003, .007, .022), (.012, .045, .135), (.08, .36, 1.0), q, 1.2, .9, 6, (40,))
    rayons(T, q, (.30, 1.1, 2.4), 1.0, 7, 5, 1.0)
    feu(T, [([q - d * .1 + n * k * .5, q - d * .75 + n * k, q - d * 1.3 + n * k * 1.1, q - d * 1.95 + n * k * .7], [w, w * 1.2, w * .8, .01]) for k, w in ((0, .24), (.13, .15), (-.13, .15), (.26, .07), (-.27, .07))], AZUR, 3, .06, .95, 2.4, .42, .6, .9)
    for R, k in ((.62, .6), (.42, .9), (.24, .9)):
        anneau(T, q - d * (.62 - R) * .5, R, .05, BLEU, .42, k, int(R * 20), .7, 130)
    sujet(T, ie, (.4, 1.3, 2.6), (.4, 1.3, 2.6), 1.2, .3)
    sujet(T, im, (.6, 1.7, 3.0), (.9, 2.0, 3.0), 1.35, .9, 1.1)
    p = proj([np.concatenate([getV(x) for x in o[:12]])[np.concatenate([getV(x) for x in o[:12]]) @ np.array((.7, 0, .7)) > -1e9][np.argmax(np.concatenate([getV(x) for x in o[:12]]) @ np.array((.7, 0, .7)))]])[0]
    halo(T, p, .17, (1.4, 2.3, 3.0), 1.1, 1.3)
    etincelles(T, 64, p, 1.7, BLEU, 3, 220, .5, .006, .12, 2.2)
    fini(T, "p10_0")


def carte(w=52, h=46, seed=3):
    """Parchemin dechire aux coins roules, trace a l'encre."""
    r = np.random.default_rng(seed)
    P = []
    for (a, b) in (((-w, -h), (w, -h)), ((w, -h), (w, h)), ((w, h), (-w, h)), ((-w, h), (-w, -h))):
        a, b = np.array(a, float), np.array(b, float)
        for t in np.linspace(0, 1, 13)[:-1]:
            P.append(a + (b - a) * t + r.normal(0, 1.5, 2) * (0 < t))
    o = relief(P, 1.0, "papier_", 1.0, .8, base_=.7, faces=24000)

    def plie(V):
        V = V.copy()
        q = np.abs(V[:, 0] / w) ** 3 * np.abs(V[:, 2] / h) ** 2
        V[:, 1] += -15 * q + 2.6 * np.sin(V[:, 0] * .07 + 1) + 1.8 * np.sin(V[:, 2] * .10)
        V[:, 0] *= 1 - .10 * q
        return V
    setV(o, plie(getV(o)))
    L = [o]
    enc = lambda q, e: L.append(tu(plie(np.c_[np.asarray(q)[:, 0], np.full(len(q), -1.9), np.asarray(q)[:, 1]]), e, 5, "encre"))
    for cx, cz, R in ((-27, 24, (5, 9.5, 14.5, 20)), (31, -22, (5, 10, 15, 21)), (-34, -27, (4, 8, 12.5))):          # courbes de niveau
        for R_ in R:
            a = np.linspace(0, 2 * PI, 60)
            k = R_ * (1 + .16 * np.sin(a * 3 + cx) + .10 * np.sin(a * 5 + cz))
            q = np.stack([cx + np.cos(a) * k * 1.2, cz + np.sin(a) * k], 1)
            g = (np.abs(q[:, 0]) < w - 4) & (np.abs(q[:, 1]) < h - 4)
            for s in np.split(np.arange(60), np.where(~g)[0]):
                s = s[g[s]]
                if len(s) > 3:
                    enc(q[s], .42)
    return L, plie


def s1():
    """Marque au tresor : la croix bleue s'embrase sur la carte, prete a sauter."""
    base(encre=((.050, .022, .012), dict(rough=.8)), rouge_=((.420, .040, .018), dict(rough=.7)))
    mk("papier_", (.470, .330, .165), .8, lo=.45, hi=1.7, edge=1.5, scale=.05, ao=9, bump=.25, bump_scale=.35, cavity=.9)
    gemme("croix", (.010, .10, .52), (.10, .52, 1.0), (.90, .98, 1), 2.4, .05, .10, .6)
    L, plie = carte()
    route = spline(np.array([(-46, 0, 34), (-34, 0, 4), (-14, 0, -26), (12, 0, -34), (30, 0, -8), (18, 0, 8), (6, 0, 2)], float), 90)
    for i in range(0, 78, 7):
        L.append(tu(plie(route[i:i + 4] + (0, -2.4, 0)), 1.5, 6, "rouge_"))
    x_ = []
    for s in (1, -1):                                                           # deux coups de lame croises
        P = [(-27, -26), (-20, -30), (1, -5.5), (22, -25), (30, -29), (8, 3), (30, 29), (22, 31), (0, 9)]
        q = relief([(-s * a, b) for a, b in [(-29, -27), (-19, -31), (4.5, -5), (28, 24), (31, 32), (22, 29), (-5, 5)]][::s], 6.5, "croix", .95, .6, base_=.8, faces=14000)
        setV(q, plie(getV(q)) + (3, -3.5 - (s > 0) * 1.5, 0))
        x_.append(q)
    r = np.random.default_rng(6)
    e = []
    for i in range(11):
        a, l = r.uniform(0, 2 * PI), r.uniform(28, 50)
        s = r.uniform(2.5, 5.5)
        e.append(place(facettes(rock(300 + i, (s, s * .7, s * 1.4), 9, 2, .45, .85, .01, 0, M["croix"])), (3 + math.cos(a) * l, -16 - r.uniform(0, 20), math.sin(a) * l), tuple(r.uniform(0, 360, 3))))
    pose(L + x_ + e, (0, 0, 0), (0, 0, 0), .96)
    pose(L + x_ + e, (0, 0, 0), (-16, 0, 0))
    pose(L + x_ + e, (0, 0, 0), (0, 12, 12))
    vue(48, 34)
    lumiere((1, .90, .74), 2.2, (.16, .55, 1), 8, (.45, .80, 1), 7, (.080, .085, .13))
    point((3, -18, 0), (.10, .45, 1), 42, 6)
    fnd, im, ie = photo(L), photo(x_), photo(e)
    T = Toile()
    c = proj([(3, -6, 0)])[0]
    fond(T, (.004, .007, .024), (.014, .042, .120), (.06, .28, .85), c, 1.1, .9, 8, "rayons")
    sujet(T, fnd, (.3, 1.0, 2.2), (.3, 1.0, 2.2), 1.0, .8, 1.2)
    T.assombrit(.40 * sstep(.45, 1.2, np.hypot(X - c[0], Y - c[1])))
    halo(T, c, .52, (.10, .60, 1.9), .95, 1.7)
    for i, a in enumerate((8, 62, 112, 168, 230, 300)):                         # le papier se fend autour
        u = np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))
        foudre(T, c + u * .12, c + u * (.80 + .15 * (i % 2)), BLEU, .0085, 30 + i, 2, .12, .75)
    anneau(T, c, .70, .05, BLEU, .92, .85, 4, .8)
    sujet(T, im, (.8, 1.9, 3.0), (1.0, 2.2, 3.0), 1.35, .8, 1.3)
    sujet(T, ie, (.6, 1.6, 3.0), (.6, 1.6, 3.0), 1.3, .3)
    halo(T, c, .16, (1.2, 2.1, 3.0), .85, 1.4)
    etincelles(T, 60, c, 1.15, BLEU, 4, None, .5, .006, .07, 2.3, .3)
    fini(T, "p10_1")


def s2():
    """Raccourci : il surgit d'une dechirure de lumiere, l'arbalete-boussole deja pointee."""
    base()
    mk("ombre_", (.050, .062, .095), .60, lo=.40, hi=2.4, edge=1.6, scale=.05, ao=10, bump=.2, bump_scale=.3, cavity=.9)
    mk("foul", (.030, .200, .800), .60, lo=.45, hi=1.9, edge=1.4, scale=.06, ao=8, cavity=.9, emis=.10)
    mk("cuir_", (.330, .150, .034), .55, lo=.40, hi=2.1, edge=1.6, scale=.06, ao=8, bump=.2, bump_scale=.3, cavity=.9)
    gemme("vif", (.010, .10, .52), (.10, .52, 1.0), (.90, .98, 1), 2.2, .05, .10, .6)
    mk("peau_", (.215, .098, .052), .55, lo=.45, hi=1.8, edge=1.4, scale=.06, ao=8, cavity=.9)
    mk("botte_", (.120, .058, .030), .5, lo=.40, hi=2.3, edge=1.7, scale=.06, ao=8, bump=.2, bump_scale=.3, cavity=.9)

    def vol(L, mat, d=1.8, s=7.0, pas=.6):
        """Membres soudes puis tailles au ciseau : des plans, pas des ballons."""
        v = Vol((-62, -28, -64), (60, 28, 60), pas)
        for q in L:
            v.add(ell(*q[1:]) if q[0] == "e" else limb(q[0], q[1], 5 * (len(q[0]) - 1) + 1), d)
        q = v.mesh(v.D, M[mat], 40000)
        return bd.tailler(q, s, .9) or q
    jam = [vol([([(6, 0, -7), (7, 0, 2)], [7.0, 6.6]),
                ([(8, -5, -8), (17, -7, -11.5), (25.5, -8.5, -15), (26.5, -8.5, -20)], [6.6, 6.7, 4.5, 3.8]),
                ([(3, 5, -9), (-5, 6.5, -17), (-13, 7, -24), (-18, 7, -26)], [6.8, 6.6, 4.4, 3.8])], "ombre_"),
           vol([([(26, -8.5, -17.5), (25.6, -8.4, -23), (28.4, -8, -32)], [5.2, 5.0, 3.1]), ([(28.0, -8, -33), (33, -9, -34.5), (39, -9.5, -34)], [3.4, 3.0, 1.9])], "botte_", 1.2, 5.0),
           vol([([(-15.5, 7, -25), (-22, 7, -28.5), (-33, 7, -27.5)], [5.2, 5.0, 3.1]), ([(-34, 7, -27), (-38, 7, -31.5), (-40.5, 7, -38)], [3.4, 3.0, 1.8])], "botte_", 1.2)]
    bu = [vol([([(7, 0, 0), (8, 0, 8), (10.5, 0, 17), (12.5, 0, 24)], [7.4, 7.0, 9.0, 8.6]),
               ([(13, -9, 25), (20, -12, 24), (27, -13.5, 23)], [5.6, 4.8, 3.9]),
               ([(10, 9, 24), (2, 13, 20), (-5, 15, 15)], [5.4, 4.6, 3.8]), ([(-5, 15, 15), (-11, 14, 9), (-14, 13, 3)], [3.9, 3.9, 3.0])], "cuir_"),
          vol([([(27, -13.5, 23), (32, -14, 23.8), (40, -14, 25)], [3.6, 3.9, 2.6]), ("e", (-15, 13, .5), (2.9, 2.3, 3.6))], "peau_", 1.2, 4.0)]
    bu += [tu([(7 + math.cos(a_) * 7.8, math.sin(a_) * 7.8, 1.5 - math.cos(a_) * .8) for a_ in np.linspace(0, 2 * PI, 17)], 1.3, 6, "gold"),
           tu([(4, -9.5, 26), (9, -10.5, 15), (13.5, -8, 3)], 1.1, 6, "botte_")]
    for x_, y_, z_, dx, dz in ((26.0, -8.5, -18, 0, 1), (-16.5, 7, -25.6, 1, .4)):   # revers des bottes
        u_ = np.array((dz, 0, -dx), float) / math.hypot(dx, dz)
        bu.append(tu([np.array((x_, y_, z_)) + u_ * math.cos(a_) * 5.4 + np.array((0, math.sin(a_) * 5.4, 0)) for a_ in np.linspace(0, 2 * PI, 15)], 1.3, 6, "gold"))
    te = [vol([("e", (18.4, 0, 37), (6.0, 5.4, 7.2), rot(0, 10, 0)), ("e", (22.2, 0, 33.6), (3.6, 3.4, 3.2)), ("e", (24.9, 0, 37.4), (1.7, 1.3, 1.8)), ([(14, 0, 26), (17, 0, 33)], [4.0, 3.6])], "peau_", 1.0, 3.6, .5)]
    r = np.random.default_rng(2)
    for i in range(44):                                                         # boucles taillees une a une
        a, b = r.uniform(0, 2 * PI), r.uniform(.05, 1.4)
        d = np.array((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
        if d[0] > .30 and d[2] < .80:
            continue
        te.append(place(H.blob((0, 0, 0), (2.9, 2.5, 2.3), "botte_", sub=2), tuple(np.array((16.6, 0, 39.4)) + d * (7.4, 6.8, 7.8)), (r.uniform(0, 90), r.uniform(0, 90), 0)))
    f = [tu([(12, -3, 29), (0, -5, 32), (-14, -2, 27), (-30, 2, 34), (-48, 4, 28)], [4.4, 4.6, 4.2, 3.4, .4], 8, "foul", 40), tu([(12, 2, 28), (-2, 3, 25), (-16, 6, 18), (-34, 6, 20)], [3.6, 3.8, 3.0, .3], 8, "foul", 36), tu([(18, -7, 28), (10, -8, 28), (7, 0, 29), (10, 8, 28), (18, 7, 28), (22, 0, 27), (18, -7, 28)], 3.0, 8, "foul", 30)]
    for q in f[:2]:                                                             # l'etoffe est plate
        V = getV(q)
        V[:, 1] = V[:, 1] * .45 - 1
        setV(q, V)
    a = np.radians(np.linspace(-72, 72, 26))
    arb = [tu(np.stack([41 + np.cos(a) * 15 - 3, 0 * a - 14, 25 + np.sin(a) * 17], 1), np.interp(np.linspace(0, 1, 26), [0, .5, 1], [.5, 2.1, .5]), 6, "gold"),
           tu([(42.5, -14, 41), (34, -14, 25), (42.5, -14, 9)], .7, 6, "vif"), tu([(34, -14, 25), (54, -14, 25.6), (68, -14, 26)], [1.2, 3.2, .2], 6, "vif", 16, False), place(H.blob((0, 0, 0), (6.4, 4.2, 6.4), "gold", sub=3), (37, -15, 25))]
    o = jam + bu + te + f + arb
    pose(o, (-8, 0, 0), (0, -8, -6), .98)
    vue(53, 34, 0, 0)
    lumiere((1, .92, .80), 2.5, (.16, .55, 1), 10, (.45, .80, 1), 7, (.085, .10, .17))
    im = photo(o)
    T = Toile()
    c = np.array((-.30, .02))
    fond(T, (.003, .006, .020), (.012, .036, .110), (.05, .26, .80), c, 1.1, .85, 9, "spirale", 1.4)
    ux, uy = (X - c[0]) / .46, (Y - c[1]) / .93                                  # la dechirure : un ovale de lumiere aux levres effilochees
    q, t = np.hypot(ux, uy), np.arctan2(uy, ux)
    b = q + .16 * bruit(np.cos(t) * 4, np.sin(t) * 4, 4, 5)
    w = t + 2.6 * np.log(q + .12)
    n = np.clip(.55 + 1.2 * bruit(np.cos(w) * 1.8, np.sin(w) * 1.8, 4, 6, z=q * 1.4), 0, 1)
    T.ajoute(np.exp(-np.maximum(b - 1, 0) / .16) * .65, (.12, .65, 2.0))
    T.couvre(pinceau(rampe(np.clip(.38 + .55 * n * (1.15 - .4 * q) + .42 * np.exp(-((b - .97) / .10) ** 2), 0, 1), AZUR).astype(np.float32), 4, 6), sstep(1.04, .98, b))
    feu(T, [([c + (.46 * math.cos(a_) * .95, .93 * math.sin(a_) * .95), c + (.46 * math.cos(a_) * 1.25 + .05, .93 * math.sin(a_) * 1.12), c + (.46 * math.cos(a_) * 1.7 + .10, .93 * math.sin(a_) * 1.25)], [.05, .045, .003]) for a_ in np.linspace(-2.9, 2.9, 22)], AZUR, 6, .06, .9, 3, .5, .3, .9)
    for i, (y0, l) in enumerate(((.40, .75), (.10, .60), (-.25, .85), (-.50, .7), (.62, .5))):
        k, t_, _ = trait([(-.55, y0), (-.55 + l * .5, y0 + .02), (-.55 + l, y0 + .03)], [.004, .018, .003], 10)
        T.ajoute(np.clip(k, 0, 1) * .9, (.4, 1.2, 2.4))
    sujet(T, im, (.7, 1.9, 3.0), (.6, 1.3, 2.2), 1.25, .85, 1.25, 1.3)
    p = proj([getV(arb[2])[getV(arb[2])[:, 0].argmax()]])[0]
    halo(T, p, .15, (1.4, 2.3, 3.0), 1.1, 1.3)
    foudre(T, p - (.05, 0), p + (.45, .06), BLEU, .009, 4, 2, .10, .8)
    etincelles(T, 54, c, 1.4, BLEU, 5, 0, .8, .0055, .09, 2.1)
    fini(T, "p10_2")


def s3():
    """Grande traversee : la rose des vents lancee d'un bord a l'autre du monde, une vague de lumiere devant elle."""
    base()
    armes.tissus()
    HL.matieres_()
    gemme("vif", (.010, .10, .52), (.10, .52, 1.0), (.90, .98, 1), 2.0, .035, .10, .6)
    o = []
    for i in range(8):
        a = i * PI / 4
        l, w = (46, 9.0) if i % 2 == 0 else (28, 6.6)
        d, e = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a)))
        for s, m_ in ((1, "vif"), (-1, "laiton_a" if i % 2 == 0 else "email")):
            for f in (1, -1):
                V = [d * 1, d * w * 1.15 + e * s * w, d * l, d * w * 1.15 + np.array((0, -6.0 * f, 0))]
                o.append(facettes(mesh("rose", V, [(0, 1, 3), (1, 2, 3)] if s * f > 0 else [(1, 0, 3), (2, 1, 3)], M[m_], False)))
    a = np.linspace(0, 2 * PI, 61)
    for R, e in ((20.5, 1.7), (23.6, .8)):
        o.append(tu(np.stack([np.cos(a) * R, 0 * a, np.sin(a) * R], 1), e, 8, "laiton_a"))
    o += [H.blob((0, -4, 0), (6.4, 5, 6.4), "cristal2", sub=4), place(lathe([(6.0, 0), (8.2, .6), (8.4, 3.0), (6.4, 4.4)], 24, M["laiton_a"], cap=False), (0, -2.0, 0), (90, 0, 0))]
    pose(o, (0, 0, 0), (0, 14, 0), 1.0)
    pose(o, (0, 0, 0), (-18, 0, -34))
    pose(o, (-9, 0, -10), (0, 0, 0), .92)
    vue(52, 36)
    lumiere((1, .95, .85), 2.8, (.16, .55, 1), 9, (.45, .80, 1), 9, (.085, .11, .18))
    im = photo(o)
    T = Toile()
    c = proj([(-9, 0, -10)])[0]
    d = np.array((.72, .69))
    fond(T, (.003, .007, .024), (.012, .045, .140), (.08, .36, 1.0), c + d * .5, 1.25, .95, 3, (44,))
    n_ = np.array((-d[1], d[0]))
    for i, (k, w) in enumerate(((-.62, .05), (-.40, .035), (.40, .035), (.62, .05), (-.84, .03), (.86, .03))):    # sillages
        I_, t, _ = trait([c - d * 1.3 + n_ * k, c - d * .3 + n_ * k * .95, c + d * .45 + n_ * k * .8], [.003, w, .004], 14)
        T.ajoute(np.clip(I_, 0, 1) ** 1.5 * t * .9, (.12, .62, 1.9))
    feu(T, [([c + n_ * k * .4, c - d * .5 + n_ * k, c - d * 1.0 + n_ * k * 1.15, c - d * 1.6 + n_ * k], [w, w * 1.15, w * .7, .01]) for k, w in ((0, .30), (.24, .20), (-.24, .20), (.42, .10), (-.42, .10))], AZUR, 5, .09, .85, 2.2, .50, .6, .85)
    for i, (R, w, k) in enumerate(((1.02, .34, 1.0), (.82, .16, .8))):           # la grande vague
        arc(T, c - d * (.26 - .05 * i), R + .06, 44 - 78, 44, w, AZUR, 1.0, 0, 5 + i, k, 1.6, .92)
        arc(T, c - d * (.26 - .05 * i), R + .06, 44 + 78, 44, w, AZUR, 1.0, 0, 8 + i, k, 1.6, .92)
    sujet(T, im, (.6, 1.7, 3.0), (.9, 2.1, 3.0), 1.3, .85, 1.2)
    halo(T, c, .15, (1.3, 2.2, 3.0), .8, 1.4)
    halo(T, c + d * .80, .26, (.9, 1.9, 3.0), .7, 1.6)
    etincelles(T, 70, c + d * .5, 1.5, BLEU, 6, 224, .9, .006, .11, 2.3)
    fini(T, "p10_3")


SORTS = {"P": sP, "0": s0, "1": s1, "2": s2, "3": s3}

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p10_" + q for q in SORTS], "sorts_lior", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
