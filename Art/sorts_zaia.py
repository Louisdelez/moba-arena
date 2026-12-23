"""Icones des sorts de Zaia (p20) : P Course du sable, 0 Aller-retour, 1 Ricochet, 2 Voile du sort, 3 Chasse ouverte.

Lancer : pool.ps1 -Max 2 'sorts_zaia:P 0 1 2 3'      puis 'sorts_zaia:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_zaia as C_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
SABLE = [(0, (.022, .010, .003)), (.28, (.20, .080, .012)), (.55, (.95, .42, .050)), (.82, (2.0, 1.15, .30)), (1, (2.9, 2.3, 1.2))]
TURQ = [(0, (.002, .018, .022)), (.28, (.010, .15, .16)), (.55, (.05, .85, .80)), (.82, (.70, 2.1, 1.9)), (1, (2.0, 2.9, 2.7))]
SAF, TUR = (1, .62, .10), (.12, .95, .88)


def atelier_():
    base()
    C_.matieres_()
    mk("or2", (.62, .36, .075), .24, 1.0, lo=.30, hi=2.0, edge=1.9, scale=.05, ao=9, bump=.10, bump_scale=.4, cavity=.9)
    mk("peau_z", (.120, .052, .032), .46, lo=.42, hi=1.9, edge=1.4, scale=.05, ao=10, bump=.12, cavity=.85)


def disque(s=1.0):
    """Le croissant de jet, centre sur son oeil de verre, face a la camera."""
    o = [q for q in C_.vent_de_sable() if C_.getV(q)[:, 2].min() > -47 or q.data.materials[0] not in (M["safran"], M["safran_s"])]
    pose(o, (0, 13.5, 0))
    pose(o, (0, 0, 0), (0, 0, 90), s)                                              # le plan YZ devient XZ
    return o


def fuse(T, P, w, pal, seed=0, k=1.0):
    """Trainee : sillage large et doux, puis fil clair."""
    q, t, _ = trait(P, w, 26)
    n = np.clip(.5 + bruit(X * 9, Y * 9, 3, seed) * 1.3, 0, 1)
    i = np.clip(q, 0, 1) ** 1.2 * (.45 + .75 * n)
    T.ajoute(flou(i, 12) * .5 * k, pal[2][1])
    T.couvre(rampe(np.clip(i, 0, 1), pal) * k + T.C * .2, sstep(.02, .5, i) * .85)
    f, _, _ = trait(P, [x * .16 for x in w], 26)
    T.ajoute(np.clip(f, 0, 1) * 1.3 * k, pal[4][1])


def pP():
    """Course du sable : Zaia lancee, le foulard en flamme derriere elle, le sable qui gicle."""
    atelier_()
    v = Vol((-66, -24, -56), (52, 24, 54), .66)
    for p, r in (([(15, 0, 22), (9, 0, 9), (3, 0, -3)], [8.4, 6.8, 7.6]),                                    # buste penche
                 ([(16, 0, 23), (22, 0, 30)], [3.6, 3.2]),
                 ([(4, -5, -5), (19, -7, -9), (31, -7, -16), (27, -7, -30), (22, -7, -45), (31, -8, -49)], [8.4, 7.4, 5.4, 4.9, 2.7, 1.8]),
                 ([(2, 5, -6), (-9, 6, -19), (-18, 7, -29), (-33, 7, -26), (-48, 7, -21), (-54, 7, -30)], [8.2, 7.2, 5.2, 4.6, 2.5, 1.5]),
                 ([(16, 8, 20), (28, 11, 11), (35, 10, 5), (43, 8, 15), (49, 6, 25)], [5.0, 4.0, 3.2, 2.6, 1.8]),
                 ([(12, -9, 20), (-2, -13, 15), (-13, -13, 9), (-10, -13, -3), (-3, -12, -11)], [5.2, 4.2, 3.3, 2.7, 1.8])):
        v.add(limb(p, r, 5 * (len(p) - 1) + 1), 2.2)
    v.add(ell((26.5, 0, 35), (6.4, 6.0, 7.8), rot(0, 24, 0)), 1.2)
    v.add(limb([(31, 0, 33), (34, 0, 31.5)], [2.0, .6]), 1.2)
    o = [v.mesh(v.D, M["peau_z"], 70000)]
    q = np.hypot(v.Y * .95, 0)
    a_ = (v.X - 9) * .43 + (v.Z - 9) * .90                                          # le long du buste
    pl = np.maximum(v.D - .9, np.maximum(np.maximum(a_ - 11.5, -a_ - 11), np.maximum(-(v.D + 1.5), np.maximum(-v.X - 4 + .0 * q, v.X - 25))))
    pl = np.maximum(pl, v.full(ell((9, 0, 9), (13, 9.2, 17), rot(0, 26, 0))))
    o.append(v.mesh(pl.astype(np.float32), M["cuirp"], 9000))
    A = np.linspace(0, 2 * PI, 25)
    for c, d, R_ in (((25.5, -7, -35), (-.32, 0, -.95), 4.6), ((23.8, -7, -40), (-.32, 0, -.95), 4.0), ((-39, 7, -24), (-.95, 0, .3), 4.4), ((-44, 7, -22.4), (-.95, 0, .3), 3.6), ((-10.5, -13, .5), (.2, 0, -.98), 4.0), ((5.5, 0, 1.0), (-.43, 0, -.9), 8.9)):
        n = np.array((d[2], 0, -d[0]))
        o.append(tu(np.array(c, float) + n * np.cos(A)[:, None] * R_ + np.array((0, 1, 0)) * np.sin(A)[:, None] * R_, 1.35, 8, "or2"))
    for i in range(9):                                                              # tresses couchees par la course
        y, z = (i % 3 - 1) * 3.2, 39 - 2.0 * (i // 3)
        l = 24 + 5 * ((i * 7) % 4)
        o += C_.tresse([(22, y, z), (13, y * 1.3, z + 3.5), (13 - l * .5, y * 1.6, z + 1 + (i % 3)), (13 - l, y * 1.5, z - 2 + 2 * (i % 4))], 1.7, C_.NUIT, C_.CUIVRE, 22, 8, or_=(.9,))
    for i in range(6):                                                              # lanieres de la jupe
        p = np.array((6 - i * 1.6, -9.5 + i * 3.4, -3))
        o.append(C_.ruban([p, p + (-7, -1, -7 - (i % 2) * 3), p + (-17, -2, -9 - (i % 3) * 3)], 4.6, ("cuirp", "turq", "safran_s")[i % 3], "orc", (0, .5, 1), "skirt", 0, .8, .8, 14, [1, 1.05, 1.0]))
    A = np.linspace(0, 2 * PI, 41)
    o.append(tu(np.stack([18.5 + np.cos(A) * 6.4, np.sin(A) * 7.2, 26 - np.cos(A) * 3.4], 1), 3.2, 12, "safran"))
    for y, dz, w, l in ((-4, 4, 11.5, 78), (5, -9, 9.0, 66)):                       # le foulard : la grande flamme safran
        P = [(14, y, 27), (0, y * 1.6, 29 + dz * .4), (-l * .28, y * 2, 21 + dz), (-l * .52, y * 1.6, 27 + dz * 1.6), (-l * .78, y, 18 + dz * 2), (-l * .98, y, 25 + dz * 2.6)]
        o.append(C_.ruban(P, w, "safran", "turq", (0, .35, 1), "cape", 0, .8, 1.1, 48, [.35, .7, 1.0, 1.1, 1.05, .6], vrille=[0, .3, -.35, .4, -.2, .3]))
    pose(o, (4, 0, 2), (0, 0, 0), .92)
    vue(54, 34, 0, 6)
    lumiere((1, .94, .82), 2.5, (1, .58, .14), 9, (.20, .85, .85), 8, (.090, .070, .058))
    im = photo(o)
    T = Toile()
    fond(T, (.014, .008, .004), (.095, .048, .012), (.72, .34, .040), (-.05, -.15), 1.2, .90, 6, (8,))
    c = proj([(24, 0, -48)])[0]
    m = np.clip(1.15 * np.exp(-((X - c[0] + .45) / .70) ** 2 - ((Y - c[1] - .02) / .20) ** 2) + sstep(-.70, -.97, Y), 0, 1)
    fumee(T, m, (.080, .036, .010), (1.25, .72, .24), 7, 2.6, (-.5, .8), .9, 1.1)
    for i, (y, x0, x1) in enumerate(((.88, -.90, .20), (-.16, -.99, -.62), (.06, -.99, -.70), (-.34, -.99, -.55), (.74, .55, .98))):
        q, t, _ = trait([(x0, y), ((x0 + x1) / 2, y + .015), (x1, y + .01)], [.002, .013, .003], 12)
        T.ajoute(np.clip(q, 0, 1), (2.2, 1.3, .35) if i % 2 else (.3, 1.6, 1.5))
    sujet(T, im, (2.8, 1.7, .5), (.8, 2.4, 2.2), 1.35, .75, 1.2)
    L = [([c + (.02, -.02), c + (-dx * .4, dy * .5), c + (-dx * .75, dy * .95), c + (-dx, dy)], [w * .8, w, w * .5, .003]) for dx, dy, w in ((.85, .30, .07), (.70, .10, .08), (.50, .42, .05), (.95, -.02, .06))]
    feu(T, L, SABLE, 3, .11, .85, 3.2, .45, .35, .75)
    etincelles(T, 60, c, 1.2, SABLE, 6, 158, .45, .0065, .08, 2.2, .05)
    fini(T, "p20_P")

def p0():
    """Aller-retour : le croissant tournoie entre deux arcs, l'un part, l'autre revient."""
    atelier_()
    o = disque(1.12)
    pose(o, (0, 0, 0), (0, -28, 0))
    pose(o, (2, 0, 1), (14, 0, 22), .86)
    vue(56, 34, 0, 0)
    lumiere((1, .95, .86), 3.0, (1, .62, .16), 10, (.18, .90, .90), 9, (.10, .092, .085))
    im = photo(o)
    T = Toile()
    fond(T, (.012, .008, .005), (.080, .044, .014), (.62, .32, .045), (0, 0), 1.15, .90, 4, "spirale", 1.6)
    halo(T, (0, 0), .62, (1.3, .68, .10), .7)
    arc(T, (0, 0), .97, 195, 25, .24, list(SABLE), .62, 26, 3, 1.15, 1.2, .9)
    sujet(T, im, (2.8, 1.8, .6), (.9, 2.6, 2.4), 1.40, .80, 1.25)
    arc(T, (0, 0), .97, 15, -155, .22, list(TURQ), .62, 26, 7, 1.10, 1.2, .85)
    for k, (a, pal) in enumerate(((28, SABLE), (-158, TURQ))):                        # pointe de fleche au bout de chaque arc
        q, i = math.radians(a), math.radians(26)
        x, y = math.cos(q) * .93, math.sin(q) * .93 * .62
        p = np.array((x * math.cos(i) - y * math.sin(i), x * math.sin(i) + y * math.cos(i)))
        t = np.array((math.sin(q), -math.cos(q) * .62))
        t = np.array((t[0] * math.cos(i) - t[1] * math.sin(i), t[0] * math.sin(i) + t[1] * math.cos(i)))
        t /= np.linalg.norm(t)
        n = np.array((-t[1], t[0]))
        u, w = (X - p[0]) * t[0] + (Y - p[1]) * t[1], (X - p[0]) * n[0] + (Y - p[1]) * n[1]
        m = sstep(.012, -.012, np.maximum(np.abs(w) - (.13 - u * .62), -u - .04)) * (u < .24)
        T.ajoute(flou(m, 8) * .6, pal[2][1])
        T.couvre(np.broadcast_to(np.array(pal[3][1], np.float32) * .85, (S, S, 3)), m)
    halo(T, proj([(2, -4, 1)])[0], .16, (.6, 2.0, 1.9), .8, 1.5)
    etincelles(T, 44, (0, 0), 1.2, SABLE, 6, None, .5, .0055, .07, 2.2, .45)
    fini(T, "p20_0")


def p1():
    """Ricochet : la lame rebondit d'un choc a l'autre en zigzag."""
    atelier_()
    o = disque(.74)
    pose(o, (0, 0, 0), (0, 40, 0))
    pose(o, (15, -6, 19), (18, 0, -20))
    vue(56, 34, 0, 0)
    lumiere((1, .95, .86), 3.0, (1, .62, .16), 10, (.18, .90, .90), 9, (.10, .092, .085))
    im = photo(o)
    c = proj([(15, -6, 19)])[0]
    T = Toile()
    fond(T, (.004, .012, .014), (.012, .062, .070), (.045, .34, .34), (.1, .1), 1.15, .95, 6, (35,))
    Z = [np.array(p) for p in ((-1.08, .74), (-.62, .12), (-.02, .56), (.14, -.60), (.44, .30))]
    Z[0], Z[1], Z[2], Z[3] = np.array((-1.05, -.05)), np.array((-.74, -.72)), np.array((-.52, .66)), np.array((.16, -.70))
    for i in range(4):
        a, b = Z[i], (Z[i + 1] if i < 3 else c)
        k = .55 + .15 * i
        fuse(T, [a, (a + b) / 2, b], [.030 + .012 * i, .060 + .012 * i, .040 + .014 * i], SABLE if i % 2 else SABLE, i, k + .15)
    for i, p in enumerate(Z[1:4]):                                                   # les chocs
        k = .75 + .22 * i
        halo(T, p, .20 * k, (2.4, 1.5, .4), .9, 1.5)
        rayons(T, p, (2.2, 1.4, .4), .9 * k, 4 + i, 7, .28)
        anneau(T, p, .20 * k, .022, SAF, .9, 1.2, i, .3)
        for a in np.linspace(0, 2 * PI, 8)[:-1] + i:
            u = np.array((math.cos(a), math.sin(a)))
            q, _, _ = trait([p + u * .05, p + u * .15 * k, p + u * .30 * k], [.016, .018, .001], 8)
            T.ajoute(np.clip(q, 0, 1) * 1.3, (2.8, 2.1, .9))
        halo(T, p, .06, (3, 2.8, 2.0), 1.6, 1.5)
    halo(T, c, .46, (.2, 1.1, 1.05), .7)
    sujet(T, im, (2.8, 1.8, .6), (.9, 2.6, 2.4), 1.50, .75, 1.25)
    arc(T, c, .50, 250, 60, .09, list(TURQ), .85, 0, 3, 1.0, 1.0, .7)
    arc(T, c, .50, 70, -120, .07, list(SABLE), .85, 0, 5, .9, 1.0, .6)
    etincelles(T, 40, Z[3], .9, SABLE, 6, None, .5, .0055, .08, 2.3, .15)
    fini(T, "p20_1")


def p2():
    """Voile du sort : le foulard safran se dresse en voile, le sort ennemi s'y ecrase."""
    atelier_()
    o = []
    n, m = 40, 60
    u, w = np.meshgrid(np.linspace(-1, 1, m), np.linspace(0, 1, n))
    W_ = 7 + 37 * w ** .62 + 3 * np.sin(w * 5)                                       # fronce en haut dans un croissant d'or, evase en bas
    choc = np.exp(-((u * W_ + 10) / 17) ** 2 - ((46 - 88 * w - 4) / 18) ** 2)        # l'etoffe se creuse sous le choc
    G = np.stack([u * W_ + 7 * w ** 2 + 5 * np.sin(w * 3.2), (1.5 + 5.0 * w) * np.sin(u * 10.5 + w * 1.6) * (1 - .6 * choc) + 2.0 * np.sin(u * 21 + w * 4) * w + 15 * choc + 12 * u ** 2 * w, 46 - 88 * w + 6.0 * np.cos(u * 3.0) * -w ** 3 + 1.6 * np.sin(u * 10.5) * w ** 6], 2)
    o.append(C_.coque(G, "safran", "turq", (0, 60, 0), 1.0, 3.0, .3, .2, 0, 58, 38, False, (0, 1, 1, 1), True, angle=40))
    o.append(C_.croissant3((5 * 0, 0, 47), 11, 5.5, "or2", None, 2.2, 2.0, "xz", 50, PI))
    o.append(tu([(-9, 0, 45), (0, -2, 44), (9, 0, 45)], [2.2, 3.4, 2.2], 10, "or2", 14))
    o.append(H.blob((0, -4.5, 45), (3.4, 2.6, 3.4), "turq_b", sub=4))
    for i in range(13):                                                              # franges et perles d'or
        p = G[-1, 2 + i * 4 + (i > 6)] if 2 + i * 4 + (i > 6) < m else G[-1, -1]
        o.append(tu([p, p - (0, 0, 5), p - (0, 0, 10)], [1.3, 1.0, .3], 6, "safran_s"))
        o.append(H.blob(tuple(p - (0, 0, 3)), (2.0, 2.0, 2.0), "or2", sub=2))
    pose(o, (3, 0, 0), (0, 6, -14), .98)
    vue(56, 36, 2, 0)
    lumiere((1, .94, .82), 2.8, (.55, .20, 1), 8, (1, .70, .22), 10, (.105, .088, .085))
    point((-14, -26, 2), (.55, .22, 1), 45, 6)
    im = photo(o)
    T = Toile()
    b = np.array((-.20, .02))                                                       # point d'impact
    fond(T, (.008, .007, .012), (.042, .030, .040), (.42, .24, .060), (.2, 0), 1.15, .90, 5, (12,))
    halo(T, (.20, 0), .75, (1.2, .62, .10), .7)
    sujet(T, im, (1.6, .8, 2.6), (2.8, 1.9, .6), 1.25, .75, 1.3)
    V_ = [(0, (.012, .004, .035)), (.28, (.12, .03, .34)), (.55, (.55, .16, 1.35)), (.82, (1.5, .8, 2.6)), (1, (2.6, 2.1, 3.0))]
    feu(T, [([b + (.02, 0), b + (-.28, .06), b + (-.55, .10), b + (-.85, .20)], [.13, .15, .10, .02]), ([b, b + (-.10, .26), b + (-.05, .52), b + (.10, .74)], [.09, .07, .04, .004]), ([b, b + (-.12, -.26), b + (-.08, -.50), b + (.06, -.72)], [.09, .07, .04, .004]), ([b, b + (-.26, .30), b + (-.50, .52)], [.06, .05, .004]), ([b, b + (-.28, -.28), b + (-.52, -.44)], [.06, .05, .004])], V_, 3, .08, 1.0, 2.8, .4, .5, .95)
    for r_, k in ((.22, .9), (.40, .55)):                                            # l'onde court sur le tissu
        anneau(T, b + (.02, 0), r_, .022, TUR, 1.15, k, 3, .3)
    halo(T, b, .13, (2.0, 2.8, 2.7), 1.2, 1.4)
    etincelles(T, 54, b, 1.0, V_, 6, 180, .9, .006, .09, 2.4, .1)
    etincelles(T, 24, b, .9, TURQ, 8, None, .5, .0055, .06, 2.2, .3)
    fini(T, "p20_2")


def p3():
    """Chasse ouverte : la corne d'appel sonne, toute la caravane s'elance."""
    atelier_()
    mk("corne", (.300, .165, .070), .34, lo=.34, hi=2.0, edge=1.5, scale=.05, ao=9, bump=.25, bump_scale=.5, cavity=.9)
    P = spline(np.array([(-44, 0, -30), (-36, 0, -40), (-18, 0, -42), (2, 0, -30), (16, 0, -8), (24, 0, 14)], float), 60)
    r = np.interp(np.linspace(0, 1, 60), [0, .2, .5, .8, 1], [2.2, 3.6, 7.0, 12.0, 17.0])
    r = r * (1 + .025 * np.sin(np.linspace(0, 60, 60)))
    o = [tu(P, r, 26, "corne")]
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    A = np.linspace(0, 2 * PI, 45)

    def bague_(i, dr, e, mat):
        n = np.array((T_[i][2], 0, -T_[i][0]))
        return tu(P[i] + n * np.cos(A)[:, None] * (r[i] + dr) + np.array((0, 1, 0)) * np.sin(A)[:, None] * (r[i] + dr), e, 9, mat)
    o += [bague_(59, .2, 2.6, "or2"), bague_(55, .6, 1.2, "peint_t"), bague_(50, .5, 1.8, "or2"), bague_(34, .5, 1.6, "or2"), bague_(31, .5, 1.0, "peint_t"), bague_(28, .5, 1.6, "or2"), bague_(9, .4, 1.3, "or2"), bague_(3, .3, 1.5, "or2")]
    e = P[59] - T_[59] * 2.2
    o.append(tu([e, e + T_[59] * .5], [14.5, 14.0], 26, "sombre", None, True))
    for i in range(7):                                                              # losanges d'or graves sur la corne
        q = 36 + i * 2
        p = P[q] + np.array((0, -r[q] * 1.0, 0))
        o.append(tu([p - T_[q] * 1.8, p + (0, -.7, 0), p + T_[q] * 1.8], [.1, 1.4, .1], 4, "or2", 8, False))
    s0 = P[31] + (0, -7, -4)
    for (dx, dz, w) in ((-8, -30, 6.5), (6, -26, 5.4)):
        o.append(C_.ruban([s0, s0 + (dx * .3, -3, dz * .3), s0 + (dx * .8, -2, dz * .65), s0 + (dx * 1.6, -4, dz)], w, "safran", "turq", (1, 0, .2), "cape", 0, .8, .9, 26, [.5, 1, 1.15, 1.1], vrille=[0, .3, -.2, .3]))
    o.append(H.blob(tuple(s0), (4.2, 3.6, 4.0), "safran", sub=4))
    pose(o, (4, 0, 14), (0, 0, 0), .98)
    pose(o, (0, 0, 0), (0, 34, 0))                                                  # le pavillon vers la droite, puis vers nous
    pose(o, (-8, 0, -6), (0, 0, -42))
    vue(56, 34, 2, 0)
    lumiere((1, .94, .82), 2.4, (1, .62, .16), 9, (.18, .90, .90), 8, (.100, .080, .064))
    im = photo(o)
    T = Toile()
    q3 = C_.getV(o[1]).mean(0)
    b = proj([q3])[0]
    d = np.array((.82, .57))
    fond(T, (.014, .008, .004), (.095, .050, .012), (.74, .38, .045), b, 1.2, 1.0, 5, "rayons")
    rayons(T, b, (2.4, 1.5, .35), 1.3, 6, 6, 1.1)
    for i, R in enumerate((.24, .42, .60, .80)):                                    # ondes de l'appel
        q0 = math.degrees(math.atan2(d[1], d[0]))
        a = np.degrees(np.arctan2(Y - b[1], X - b[0]))
        da = np.abs((a - q0 + 180) % 360 - 180)
        h = np.hypot(X - b[0], Y - b[1])
        k = np.exp(-((h - R) / (.022 + .006 * i)) ** 2) * sstep(58, 34, da)
        T.ajoute(k * (1.5 - .22 * i), (2.6, 1.7, .55) if i % 2 == 0 else (.5, 2.3, 2.1))
        T.ajoute(flou(k, 9) * .5, (1.4, .8, .15) if i % 2 == 0 else (.1, .9, .85))
    sujet(T, im, (2.8, 1.8, .6), (.9, 2.6, 2.4), 1.25, .80, 1.25)
    halo(T, b + d * .06, .16, (2.6, 1.8, .7), .7, 1.5)
    for x, y, s in ((-.66, .40, .19), (-.40, .66, .22), (-.74, .78, .14)):              # chevrons : la troupe qui file
        u, w = (X - x) * .80 + (Y - y) * .60, -(X - x) * .60 + (Y - y) * .80
        m = sstep(.010, -.010, np.abs(u + np.abs(w) * .95) - s * .22) * sstep(s + .01, s - .01, np.abs(w))
        T.ajoute(flou(m, 7) * .5, (1.2, .7, .1))
        T.couvre(np.broadcast_to(np.array((2.3, 1.5, .42), np.float32), (S, S, 3)), m * .92)
    etincelles(T, 54, b, 1.3, SABLE, 6, 68, .7, .006, .08, 2.3, .1)
    fini(T, "p20_3")


SORTS = {"P": pP, "0": p0, "1": p1, "2": p2, "3": p3}

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p20_P"] + ["p20_%d" % i for i in range(4)], "sorts20", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
