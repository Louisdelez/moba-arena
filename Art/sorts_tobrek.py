"""Les cinq icones de Tobrek (256 x 256) : P Bon voisinage, A Tourelle de fortune, Z Volee de boulons, E Grenade a ressort, R Surchauffe.

Lancer : pool.ps1 -Max 2 'sorts_tobrek:p8_P p8_0 p8_1' 'sorts_tobrek:p8_2 p8_3'      puis 'sorts_tobrek:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
VERT = (.16, 1.0, .58)
VERTS = [(0, (.003, .020, .014)), (.28, (.010, .17, .095)), (.55, (.075, .86, .46)), (.82, (.62, 2.1, 1.30)), (1, (1.9, 2.9, 2.3))]


def matieres_():
    base()
    mk("cuivre", (.62, .205, .075), .26, 1.0, lo=.26, hi=2.0, edge=1.9, scale=.06, ao=9, bump=.14, bump_scale=.4, cavity=.95)
    mk("fer_", (.150, .165, .195), .36, .9, lo=.28, hi=2.2, edge=1.9, scale=.07, ao=9, bump=.18, bump_scale=.4, cavity=.95)
    mk("cuirt", (.150, .062, .026), .55, lo=.34, hi=2.3, edge=1.6, scale=.08, ao=10, bump=.25, bump_scale=.4, cavity=.95)
    gemme("vert", (.004, .10, .055), (.045, .85, .42), (.72, 1, .88), 2.0, .055, .16, .5)
    mk("coeur_", (.60, 1.0, .82), .3, emis=1.7, lo=.8, hi=1.2, edge=0, cavity=.1, ao=3)


def tourne_(prof, seg, mat, loc, r, s=1.0, lisse=True):
    o = place(lathe(prof, seg, M[mat]), loc, r, s)
    if not lisse:
        o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    return o


def rivet(p, r=1.2, mat="cuivre"):
    return H.blob(tuple(p), (r, r, r), mat, sub=3)


def cercle(c, u, v, R, w, mat, n=49, seg=9):
    a = np.linspace(0, 2 * PI, n)
    return tu(np.asarray(c, float) + np.outer(np.cos(a) * R, u) + np.outer(np.sin(a) * R, v), w, seg, mat)


def p8_P():
    """Bon voisinage : brodequin ferre a tuyeres, lance a fond devant une tour allumee."""
    matieres_()
    v = Vol((-46, -22, -46), (50, 22, 46), .72)
    v.add(limb([(-16, 0, 44), (-17, 0, 18), (-14, 0, -6), (-11, 0, -22)], [13.5, 12.5, 11.5, 11.5]), 1)
    v.add(limb([(-13, 0, -24), (4, 0, -22), (20, 0, -26), (35, 0, -28)], [12.0, 11.5, 11.0, 9.5]), 5)
    D = np.maximum(v.D, np.maximum(-v.Z - 34, v.Z - 36))
    fut = v.sub
    cav = v.full(limb([(-16, 0, 60), (-16.5, 0, 18)], [10.8, 9.5]))
    D = np.maximum(D, -cav)
    o = [v.mesh(np.broadcast_to(D, v.n).astype(np.float32).copy(), M["cuirt"], 60000)]
    full = lambda E: np.broadcast_to(E, v.n).astype(np.float32).copy()
    o.append(v.mesh(full(np.maximum(np.maximum(D - 2.4, -D - 1.0), np.maximum(26 - v.X - .35 * (v.Z + 28), -v.Z - 33))), M["fer_"], 16000))          # coque de fer
    o.append(v.mesh(full(np.maximum(D - 2.6, np.maximum(v.Z + 32, -v.Z - 40))), M["fer_"], 14000))                                                     # semelle
    for z0, z1 in ((27, 33), (6, 12)):
        o.append(v.mesh(full(np.maximum(np.maximum(D - 2.0, -D - .8), np.maximum(z0 - v.Z, v.Z - z1))), M["cuivre"], 9000))
    for x, z in ((-14, 30), (-14, 9), (-24, 30), (-24, 9)):
        o.append(rivet(v.onto(full(D), [(x, 0, z)], (0, -1, 0), 2.6)[0], 1.7, "fer_"))
    for i, (x, z) in enumerate(((2, -14), (9, -17), (16, -19))):               # lacets
        P = v.onto(full(D), [(x - 4, 0, z - 3), (x, 0, z + 3), (x + 3, 0, z + 9)], (0, -1, 0), 1.0)
        o.append(tu(P, 1.6, 8, "cuivre", 14))
    for i in range(7):
        a = v.onto(full(D), [(26 - (i - 3) ** 2 * .3, 0, -31 + i * 3.6)], (0, -1, 0), 2.6)[0]
        o.append(rivet(a, 1.3))
    j = []
    for y, z, r in ((-11, -8, 7.5), (-7, 8, 6.0)):                             # tuyeres au talon
        j.append(tourne_([(5.0 * r / 7.5, 13), (6.0 * r / 7.5, 11), (r * .82, 3), (r * .80, 0), (r * 1.10, -5), (r * 1.25, -12), (r * 1.05, -12.5), (r * .72, -4), (.1, -2)], 28, "cuivre", (-34, y, z), (0, 78, 0)))
        j.append(H.blob((-38, y, z - .8), (3, r * .78, r * .78), "coeur_", sub=3))
        j.append(tourne_([(r * .95, 1.6), (r * 1.08, 0), (r * .95, -1.6)], 28, "fer_", (-33, y, z), (0, 78, 0)))
    pose(o + j, (6, 0, 3), (0, 0, 0), 1.02)
    pose(o + j, (0, 0, 0), (0, 13, 13))
    vue(56, 34)
    lumiere((1, .92, .80), 2.8, (.12, 1, .58), 9, (.35, 1, .75), 8, (.085, .105, .11))
    im = photo(o + j)
    T = Toile()
    fond(T, (.005, .012, .013), (.022, .062, .058), (.05, .46, .28), (.30, .40), 1.1, .85, 5, (12,))
    c = np.array((.52, .36))                                                   # la tour amie, au loin
    tour = np.maximum(np.abs(X - c[0]) - (.17 + .10 * np.clip(-(Y - .1), 0, 1) + .055 * (Y > c[1]) * (Y < c[1] + .20)), Y - c[1] - .20 + .10 * ((((X - c[0]) * 9) % 1) > .5) * (Y > c[1] + .05))
    halo(T, c + (0, .05), .55, (.20, 1.7, 1.0), .9)
    T.couvre(np.array((.010, .030, .030)), sstep(.012, -.012, tour) * .92)
    halo(T, c + (0, -.06), .085, (1.4, 3, 2.3), 1.2, 1.5)
    halo(T, c + (0, -.06), .22, (.30, 1.8, 1.0), .7, 1.5)
    L = []
    for y, z in ((-11, -8), (-7, 8)):
        q = proj([np.array((-38, y, z)) * 1.0])[0] + (.02, .10)
        L += [([q, q + (-.30, -.04 + s), q + (-.62, -.10 - s), q + (-1.1, -.15 + s * 2)], [.10, .135, .085, .004]) for s in (-.05, .06)]
    feu(T, L, VERTS, 4, .08, 1.0, 2.4, .5, .6, .95)
    sujet(T, im, (.5, 2.4, 1.5), (.7, 2.5, 1.7), 1.2, .85, 1.25)
    for i, (y, x0, x1) in enumerate(((.62, -.98, -.35), (.84, -.80, .02), (-.52, -.98, -.42), (-.88, -.95, .30), (-.70, .35, .97))):
        q, _, _ = trait([(x0, y - .10), ((x0 + x1) / 2, y), (x1, y + .08)], [.002, .013, .003], 12)
        T.ajoute(np.clip(q, 0, 1) * .9, (.45, 1.9, 1.2))
    etincelles(T, 54, (-.35, -.1), 1.2, VERTS, 5, 192, .35, .006, .12, 2.2)
    fini(T, "p8_P")


def p8_0():
    """Tourelle de fortune : chaudron rivete sur trepied, deux canons qui tirent."""
    matieres_()
    o = []
    for a in (205, 335, 90):                                                   # trepied
        u = np.array((math.cos(math.radians(a)), -abs(math.sin(math.radians(a))) if a != 90 else .8, 0))
        o.append(tu([(0, 0, -8), u * 20 + (0, 0, -22), u * 40 + (0, 0, -48)], [4.6, 4.0, 3.2], 8, "wood", 14, False))
        o.append(tu([u * 38 + (0, 0, -45), u * 42 + (0, 0, -51)], [4.8, 5.2], 8, "fer_"))
        o.append(tu([u * 17 + (0, 0, -18), u * 21 + (0, 0, -23.5)], [5.2, 5.2], 10, "cuivre"))
    c = []
    c.append(tourne_([(.1, -20), (9, -19), (17, -14), (21, -5), (21.5, 4), (19, 13), (12, 20), (5, 23), (.1, 23.5)], 40, "cuivre", (0, 0, 6), (0, 0, 0)))
    c.append(tourne_([(20.6, -2.6), (23.2, -2.2), (23.6, 0), (23.2, 2.2), (20.6, 2.6)], 40, "fer_", (0, 0, 5), (0, 0, 0)))
    for i in range(16):
        a = i * PI / 8
        c.append(rivet((math.cos(a) * 23.4, math.sin(a) * 23.4, 5), 1.5))
    c.append(tourne_([(5.5, 0), (6.4, 2), (5.4, 4), (5.0, 12), (7.8, 16), (8.6, 18), (7.4, 18.4), (4.4, 13)], 24, "fer_", (-7, 6, 26), (0, -9, 0)))                                   # petite cheminee
    c.append(H.blob((3, -19.5, 12), (8.4, 5, 8.4), "vert", sub=5))             # l'oeil
    c.append(tourne_([(8.0, 0), (10.6, 0), (11.0, 2), (9.8, 3.6), (8.4, 3.2)], 32, "fer_", (3, -19, 12), (90, 0, 0)))
    for i in range(6):
        a = i * PI / 3 + .3
        c.append(rivet((3 + math.cos(a) * 9.8, -22.4, 12 + math.sin(a) * 9.8), 1.2))
    f = []
    for s in (-1, 1):                                                          # canons jumeles
        y = -10 + s * 0
        x = s * 12.5
        b = [tourne_([(.1, -12), (8, -11), (8.4, -4), (7.2, 0), (5.6, 4), (5.4, 24), (7.2, 26), (7.6, 33), (6.2, 34), (4.2, 33), (4.0, 20), (.1, 19)], 26, "fer_", (0, 0, 0), (0, 0, 0))]
        for z in (6, 14):
            b.append(tourne_([(5.2, -1.4), (7.0, -1.2), (7.0, 1.2), (5.2, 1.4)], 26, "cuivre", (0, 0, z), (0, 0, 0)))
        b.append(tourne_([(.1, 22), (3.9, 22), (3.9, 24)], 20, "coeur_", (0, 0, 0), (0, 0, 0)))
        pose(b, (0, 0, 0), (82, 0, 0))
        f += pose(b, (s * 6 + 5, -10, 1 + s * 9.5), (0, 0, 30))
    t = c + f
    pose(t, (0, 0, 0), (0, 0, 34))
    pose(o + t, (-15, 0, 3), (0, 0, 0), 1.0)
    vue(58, 34, 5, 0, (0, 0, -3))
    lumiere((1, .92, .80), 2.8, (.12, 1, .58), 9, (.35, 1, .75), 9, (.085, .10, .11))
    im = photo(o + t)
    T = Toile()
    b = [proj([getV(q).mean(0)])[0] for q in f if q.data.materials[0].name == M["coeur_"].name]
    fond(T, (.006, .012, .013), (.030, .058, .052), (.07, .48, .30), (.1, .05), 1.1, .90, 6, "rayons")
    halo(T, (0, .05), .60, (.12, 1.0, .60), .6)
    fumee(T, sstep(.55, .10, np.hypot((X + .22 - .25 * (Y - .5)) * 1.7, (Y - .72) * .9)) * .85, (.010, .030, .026), (.20, .52, .40), 5, 2.6, (-.4, 1), .8)
    sujet(T, im, (.5, 2.2, 1.4), (.7, 2.4, 1.6), 1.18, .95, 1.3)
    for i, q in enumerate(b):
        d = np.array((.97, .14 - .10 * i))
        d /= np.linalg.norm(d)
        q = q + d * .07
        feu(T, langues(q, math.degrees(math.atan2(d[1], d[0])), 7, .46, .070, .22, 3 + i, .2, .01), VERTS, 6 + i, .05, 1.0, 3.0, .5, .5, .95)
        halo(T, q + d * .02, .085, (1.2, 2.8, 2.1), .9, 1.5)
    e = proj([getV(c[-8]).mean(0)])[0] if 0 else proj([getV(c[2 + 16 + 1 - 1 + 0]).mean(0)])[0]
    halo(T, e, .16, (.35, 2.0, 1.2), .6, 1.5)
    etincelles(T, 60, (.42, -.25), 1.1, VERTS, 5, -28, .7, .006, .11, 2.4, .15)
    fini(T, "p8_0")


def fusee():
    """Boulon-fusee : tete a six pans, corps filete, tuyere ; la tete vers +Z."""
    o = [tourne_([(.1, 30), (6, 29.5), (11.5, 26), (12.5, 23), (12.5, 13), (11, 11), (.1, 11)], 6, "cuivre", (0, 0, 0), (0, 0, 0), 1.0, False)]
    p = [(.1, 12), (6.6, 12)]
    for i in range(8):
        z = 10 - i * 3.6
        p += [(6.6, z), (7.6, z - 1.2), (7.6, z - 2.0), (6.2, z - 3.0)]
    p += [(6.0, -20), (4.6, -23), (6.8, -30), (5.6, -30.5), (3.4, -24), (.1, -23)]
    o.append(tourne_(p, 26, "fer_", (0, 0, 0), (0, 0, 0)))
    for i in range(3):                                                         # ailerons
        a = i * 2 * PI / 3 + .4
        u = np.array((math.cos(a), math.sin(a), 0))
        o.append(tu([u * 6 + (0, 0, -10), u * 13 + (0, 0, -19), u * 14.5 + (0, 0, -31)], [2.2, 1.8, .4], 4, "cuivre", 10, False))
    o.append(H.blob((0, 0, -27.5), (4.4, 4.4, 3), "coeur_", sub=3))
    o.append(H.blob((0, 0, 29.4), (4.6, 4.6, 2.2), "vert", sub=4))
    return o


def p8_1():
    """Volee de boulons : cinq fusees bricolees partent en eventail."""
    matieres_()
    c = np.array((-70.0, 0, -66.0))
    L, B_ = [], []
    for i, (a, q, y, k) in enumerate(((45, 104, -24, 1.12), (22, 98, 0, .90), (68, 98, 0, .90), (33, 52, 26, .62), (58, 54, 26, .62))):
        o = fusee()
        pose(o, (0, 0, 0), (0, 0, 20 + i * 25))
        u = np.array((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
        L.append(pose(o, tuple(c + u * q + (0, y, 0)), (12, 90 - a, 0), k))
        B_.append((c + u * (q - 29 * k) + (0, y, 0), u, k))
    vue(56, 38)
    lumiere((1, .92, .80), 2.9, (.12, 1, .58), 9, (.40, 1, .75), 8, (.09, .105, .115))
    loin, pres = photo(sum(L[3:], [])), photo(sum(L[:3], []))
    T = Toile()
    p = proj([tuple(c)])[0]
    fond(T, (.005, .012, .013), (.025, .066, .060), (.06, .56, .34), p, 1.2, 1.15, 7, "rayons")
    rayons(T, p, (.35, 1.9, 1.15), 1.1, 4, 7, 1.7)
    tr = []
    for q, u, k in B_:
        a_, b_ = proj([q])[0], proj([q - u * 80 * k])[0]
        n = np.array((-(b_ - a_)[1], (b_ - a_)[0]))
        tr.append(([a_, a_ + (b_ - a_) * .35 + n * .06, a_ + (b_ - a_) * .7 - n * .06, b_], [.060 * k, .092 * k, .070 * k, .004]))
    feu(T, tr[3:], VERTS, 3, .05, .75, 3.0, .6, .4, .85)
    sujet(T, loin, (.4, 1.9, 1.2), (.5, 1.9, 1.3), .85, .7, 1.1)
    feu(T, tr[:3], VERTS, 5, .06, 1.1, 2.6, .55, .55, .95)
    sujet(T, pres, (.5, 2.4, 1.5), (.8, 2.6, 1.9), 1.25, .9, 1.25)
    for q, u, k in B_[:3]:
        halo(T, proj([q])[0], .11 * k, (1.5, 3, 2.3), 1.1, 1.5)
    etincelles(T, 64, p, 2.3, VERTS, 9, 45, .42, .006, .11, 2.3, .3)
    fini(T, "p8_1")


def p8_2():
    """Grenade a ressort : la bombe rivetee bondit sur son gros ressort."""
    matieres_()
    n = 260
    a = np.linspace(0, 5.2 * 2 * PI, n)
    z = np.linspace(-56, -10, n)
    R = np.interp(np.linspace(0, 1, n), [0, .08, .8, 1], [15, 19, 17, 11])
    o = [tu(np.stack([np.cos(a) * R, np.sin(a) * R, z], 1), 2.9, 10, "fer_")]
    o.append(tourne_([(.1, -3), (21, -3), (23, -1), (23, 1.5), (20, 3), (.1, 3)], 40, "cuivre", (0, 0, -57), (0, 0, 0)))
    b = [H.blob((0, 0, 0), (27, 27, 27), "cuivre", sub=6)]
    P = getV(b[0])
    q = np.min(np.abs(P[:, (0, 1, 2)]), axis=1)
    fente = np.exp(-(q / 1.7) ** 4)
    setV(b[0], P * (1 - .11 * fente)[:, None])
    b.append(H.blob((0, 0, 0), (25.2, 25.2, 25.2), "coeur_", sub=5))
    for ax in range(3):                                                        # cercles de fer de part et d'autre des fentes lumineuses
        for s in (-1, 1):
            e = [np.eye(3)[(ax + 1) % 3], np.eye(3)[(ax + 2) % 3]]
            d = 4.3 * s
            b.append(cercle(np.eye(3)[ax] * d, e[0], e[1], math.sqrt(27.2 ** 2 - d * d), 1.6, "fer_", 65, 8))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                u = np.array((sx, sy, sz)) / math.sqrt(3)
                b.append(tourne_([(.1, 3.2), (3.6, 3.0), (4.6, 1.8), (4.6, -.5)], 6, "fer_", (0, 0, 0), (0, 0, 0), 1.0, False))
                from mathutils import Vector
                r = Vector(u).to_track_quat("Z", "Y").to_euler()
                place(b[-1], tuple(u * 26.6), tuple(math.degrees(x) for x in r))
    b.append(tourne_([(.1, 34), (4, 34), (5, 32), (5, 30), (8, 29), (8.6, 25)], 18, "fer_", (0, 0, 0), (0, 0, 0)))
    b.append(cercle((4, 0, 41), (1, 0, 0), (0, 0, 1), 7.5, 1.5, "fer_", 33, 8))
    pose(b, (0, 0, 0), (24, 16, 34))
    pose(b, (0, 0, 14))
    pose(o + b, (0, 0, 3), (0, 0, 0), 1.0)
    pose(o + b, (0, 0, 0), (8, 14, 0))
    vue(57, 34)
    lumiere((1, .92, .80), 2.8, (.12, 1, .58), 9, (.35, 1, .75), 9, (.085, .10, .11))
    im = photo(o + b)
    T = Toile()
    c, g = proj([getV(b[1]).mean(0)])[0], proj([getV(o[1]).mean(0)])[0]
    fond(T, (.005, .012, .013), (.024, .062, .056), (.07, .56, .34), c, 1.15, .85, 4, "spirale", 1.4)
    anneau(T, g, .52, .05, VERT, .30, 1.0, 3)
    anneau(T, g, .84, .05, VERT, .30, .7, 6)
    halo(T, g, .42, (.30, 1.8, 1.0), .8, 1.5, .4)
    for s in (-1, 1):                                                          # l'elan
        for k in (.52, .68, .82):
            q, t, _ = trait([g + (s * k, .02), g + (s * (k + .02), .40), g + (s * (k - .03), .40 + .9 * (1.1 - k))], [.003, .017, .002], 12)
            T.ajoute(np.clip(q, 0, 1) * .8, (.40, 1.9, 1.15))
    halo(T, c, .62, (.18, 1.3, .75), .7)
    sujet(T, im, (.5, 2.4, 1.5), (.7, 2.5, 1.7), 1.15, .95, 1.3)
    halo(T, c, .40, (.25, 1.5, .9), .45, 1.6)
    etincelles(T, 60, c, 1.25, VERTS, 5, None, .5, .006, .09, 2.3, .45)
    fini(T, "p8_2")


def p8_3():
    """Surchauffe : le manometre explose dans le rouge, la vapeur verte jaillit."""
    matieres_()
    mk("email", (.62, .56, .43), .35, lo=.55, hi=1.4, edge=1.2, scale=.10, ao=9, bump=.10, cavity=.9)
    mk("encre_", (.020, .018, .020), .5, lo=.8, hi=1.2, edge=0, cavity=.2)
    mk("rouge_", (.95, .055, .020), .35, emis=.9, lo=.8, hi=1.2, edge=0, cavity=.2)
    ry = lambda r: (90, 0, 0)
    o = [tourne_([(.1, -6), (40, -6), (45, -3), (46, 2), (44, 6), (40, 7.5), (38, 6), (37.5, 1.5)], 64, "cuivre", (0, 0, 0), (90, 0, 0)), tourne_([(.1, 0), (38, 0), (38, 1.6), (.1, 1.6)], 64, "email", (0, 0, 0), (90, 0, 0))]
    for i in range(12):
        a = i * PI / 6 + .26
        o.append(tourne_([(.1, 3), (3.0, 2.8), (3.8, 1.6), (3.8, -1)], 6, "fer_", (math.cos(a) * 42.4, -7, math.sin(a) * 42.4), (90, 0, 0), 1.0, False))
    for i in range(25):                                                        # graduations, sans chiffre
        a = math.radians(225 - i * 270 / 24)
        d = np.array((math.cos(a), 0, math.sin(a)))
        l = 8.5 if i % 4 == 0 else 5
        o.append(tu([d * (34.5 - l) + (0, -2.4, 0), d * 34.5 + (0, -2.4, 0)], 1.35 if i % 4 == 0 else .8, 6, "rouge_" if i >= 18 else "encre_"))
    a = np.radians(np.linspace(225 - 18 * 270 / 24, -45, 18))
    o.append(tu(np.stack([np.cos(a) * 21.5, 0 * a - 2.6, np.sin(a) * 21.5], 1), 2.0, 8, "rouge_"))
    q = math.radians(-58)                                                      # l'aiguille, au-dela du dernier trait
    d, n = np.array((math.cos(q), 0, math.sin(q))), np.array((-math.sin(q), 0, math.cos(q)))
    o.append(tu([-d * 13 + (0, -5, 0), -d * 6 + (0, -5, 0), (0, -5, 0), d * 16 + n * 1.5 + (0, -5.5, 0), d * 33 + n * 5 + (0, -7, 0)], [3.6, 2.2, 2.8, 2.0, .2], 6, "encre_", 24, False))
    o.append(tourne_([(.1, 4), (4, 3.6), (5.4, 1.5), (5.4, -2)], 24, "cuivre", (0, -4, 0), (90, 0, 0)))
    g = np.random.default_rng(6)
    fe = []                                                                    # le cadran se fend, la lumiere passe
    for a0 in (18, 95, 152, 205, 262, 320):
        P = [np.array((math.cos(math.radians(a0)), 0, math.sin(math.radians(a0)))) * 7]
        b = a0
        for r in (15, 23, 31, 38):
            b += g.uniform(-14, 14)
            P.append(np.array((math.cos(math.radians(b)), 0, math.sin(math.radians(b)))) * r)
        fe.append(tu([p + (0, -2.0, 0) for p in P], [.6, 1.3, 1.0, 1.7, 2.2], 5, "coeur_", 26, False))
    s = [tu([(-3, 2, -46), (-3, 2, -58), (-3, 2, -80)], [9, 8, 8], 20, "cuivre"), tourne_([(7, -5), (13, -5), (13, 5), (7, 5)], 6, "fer_", (-3, 2, -53), (0, 0, 0), 1.0, False)]
    e = []
    for i in range(9):                                                         # boulons ejectes
        a, l = g.uniform(0, 2 * PI), g.uniform(48, 62)
        e.append(tourne_([(.1, 3), (3.4, 2.8), (4.2, 1.6), (4.2, -1), (2, -1), (2, -9), (.1, -9)], 6, "cuivre", (math.cos(a) * l, g.uniform(-30, -5), math.sin(a) * l), tuple(g.uniform(0, 360, 3)), .9, False))
    pose(o + fe + s, (0, 0, 2), (0, 0, 0), 1.0)
    pose(o + fe + s, (0, 0, 0), (6, 0, -16))
    vue(55, 34)
    lumiere((1, .92, .80), 2.6, (.12, 1, .58), 10, (.35, 1, .75), 10, (.085, .10, .11))
    im, ie = photo(o + fe + s), photo(e)
    T = Toile()
    fond(T, (.005, .012, .013), (.026, .070, .060), (.10, .80, .46), (0, 0), 1.25, .95, 4, "rayons")
    rayons(T, (0, 0), (.50, 2.4, 1.5), 1.5, 6, 6, 1.4)
    L = []
    r = np.random.default_rng(5)
    for i in range(17):                                                        # jets de vapeur tout autour
        a = math.radians(i * 360 / 17 + r.uniform(-8, 8))
        u, v_ = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        k, l = r.choice((-1, 1)) * .08, r.uniform(.42, .72)
        L.append(([u * .62, u * (.62 + l * .35) + v_ * k, u * (.62 + l * .7) - v_ * k, u * (.62 + l) + v_ * k], [.050, .115, .085, .004]))
    feu(T, L, VERTS, 5, .08, 1.0, 2.4, .5, .6, .95)
    sujet(T, im, (.6, 2.6, 1.7), (.8, 2.7, 1.9), 1.12, .7, 1.3)
    halo(T, (0, 0), .55, (.25, 1.4, .85), .45, 1.6)
    sujet(T, ie, (.6, 2.4, 1.5), (.8, 2.5, 1.7), 1.1, .5, 1.1)
    etincelles(T, 80, (0, 0), 1.35, VERTS, 6, None, .5, .0065, .12, 2.5, .5)
    fini(T, "p8_3")


if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p8_P", "p8_0", "p8_1", "p8_2", "p8_3"], "sorts8", 5)
            continue
        try:
            globals()[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
