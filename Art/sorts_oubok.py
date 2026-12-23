"""Icones des sorts d'Oubok (p21) : P Peau toxique, 0 Camouflage, 1 Calebasse, 2 Contagion, 3 Grand souffle.

Lancer : pool.ps1 -Max 2 'sorts_oubok:P 0 1 2 3'      puis 'sorts_oubok:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_oubok as C_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
VENIN = [(0, (.030, .008, .002)), (.28, (.30, .050, .004)), (.55, (1.15, .26, .010)), (.82, (2.3, .90, .07)), (1, (2.9, 2.1, .70))]
MARE = [(0, (.004, .016, .006)), (.28, (.030, .15, .030)), (.55, (.22, .75, .10)), (.82, (1.1, 1.9, .45)), (1, (2.3, 2.8, 1.5))]
ORA, VER = (1, .34, .02), (.35, .95, .20)


def atelier_():
    base()
    C_.matieres_()
    mk("mouille", (.115, .330, .055), .20, lo=.30, hi=2.2, edge=1.7, scale=.05, ao=9, bump=.15, cavity=.9)
    mk("feuille", (.030, .150, .050), .42, lo=.30, hi=2.3, edge=1.7, scale=.06, ao=9, bump=.15, cavity=.9)
    mk("feuille_c", (.110, .300, .050), .42, lo=.35, hi=2.1, edge=1.6, scale=.06, ao=9, bump=.15, cavity=.9)
    mk("fleur", (.420, .052, .003), .40, lo=.40, hi=2.0, edge=1.6, scale=.06, ao=9, bump=.12, cavity=.9)
    gemme("venin", (.34, .050, .002), (1.0, .24, .008), (1, .62, .12), 1.0, .05, .06, .5)


def goutte(p, r, l=1.9, mat="venin"):
    p = np.array(p, float)
    return tu([p - (0, 0, r), p - (0, 0, r * .55), p, p + (0, 0, r * .75), p + (0, 0, r * l)], [.1, r * .82, r, r * .62, .06], 14, mat, 20)


def splash(T, c, n, R, w, pal, seed=0, d0=0, ouv=360, k=1.0):
    """Eclaboussure epaisse : langues de liquide a bouts ronds, et gouttes detachees."""
    g = np.random.default_rng(seed)
    D = np.full((S, S), 9.0, np.float32)
    for i in range(n):
        a = math.radians(d0 - ouv / 2 + ouv * (i + g.uniform(.2, .8)) / n)
        l = R * g.uniform(.55, 1.1)
        u = np.array((math.cos(a), math.sin(a)))
        k_ = np.clip((X - c[0]) * u[0] + (Y - c[1]) * u[1], 0, l)                       # langue continue, qui s'amincit
        D = np.minimum(D, np.hypot(X - c[0] - u[0] * k_, Y - c[1] - u[1] * k_) - w * (.22 + 1.05 * (1 - k_ / l) ** 1.6))
        D = np.minimum(D, np.hypot(X - c[0] - u[0] * l, Y - c[1] - u[1] * l) - w * g.uniform(.40, .62))
        for j_ in range(2):
            q = l * g.uniform(1.12, 1.45)
            b = a + g.uniform(-.16, .16)
            D = np.minimum(D, np.hypot(X - c[0] - math.cos(b) * q, Y - c[1] - math.sin(b) * q) - w * g.uniform(.16, .36))
    D = D + bruit(X * 4, Y * 4, 3, seed + 2) * w * .30
    m = sstep(.010, -.010, D)
    h = np.clip(-D / w, 0, 1)
    f_ = flou(np.sqrt(h).astype(np.float32), 2)
    l = -(np.gradient(f_, axis=1) * -.6 + np.gradient(f_, axis=0) * .8) * S / 20
    T.assombrit(flou(m, 9) * .55 * (1 - m))
    T.couvre(rampe(np.clip(.34 + .28 * h + l * .55, 0, 1), pal) * k, m)
    T.ajoute(sstep(.62, .95, l) * m * 1.3, (2.6, 2.3, 1.6))


def pP():
    """Peau toxique : la face de la rainette, la peau perle de venin."""
    atelier_()
    _, o = C_.tete_rainette()
    o = [q for q in o]
    pose(o, tuple(-np.array(C_.E0) + (0, 0, 1.0)))
    pose(o, (0, 0, 0), (0, 0, 0), 3.15)
    r = np.random.default_rng(4)
    for x, y, z, s in ((-24, -30, -19, 4.6), (-9, -36, -23, 6.2), (8, -36, -22, 4.2), (22, -30, -18, 5.6), (-31, -14, 1, 4.0), (33, -14, -2, 4.6), (1, -34, 6, 3.6)):
        o.append(goutte((x, y, z - s), s, 2.2))
    pose(o, (0, 0, 2), (0, 0, 0), .98)
    pose(o, (0, 0, 0), (6, 0, -16))
    vue(56, 34, 0, 0)
    lumiere((.96, 1, .92), 2.1, (1, .30, .02), 6, (.40, 1, .25), 9, (.085, .105, .080))
    im = photo(o)
    T = Toile()
    fond(T, (.004, .012, .006), (.022, .070, .026), (.10, .30, .070), (0, -.1), 1.2, .90, 5, "spirale", 1.3)
    halo(T, (0, 0), .75, (.35, .80, .15), .45)
    m = np.clip(sstep(-.35, -.95, Y + .14 * bruit(X * 2, Y * 2, 3, 6)), 0, 1) * .8
    fumee(T, m, (.020, .028, .008), (.85, .24, .02), 7, 2.4, (0, 1), .8, 1.0)
    sujet(T, im, (2.3, .70, .05), (1.2, 2.6, .8), 1.15, .78, 1.3)
    for s in (1, -1):
        for x, y, z in ((s * 17.5, -26, 14.5),):
            halo(T, proj([(x, y, z)])[0], .13, (2.0, .95, .08), .16, 1.4)
    etincelles(T, 40, (0, -.2), 1.2, VENIN, 6, 90, .8, .006, .04, 2.2, .35)
    fini(T, "p21_P")


def p0():
    """Camouflage : la peau devient feuille ; seuls deux yeux d'or restent dans le vert."""
    atelier_()
    o = []
    for s in (1, -1):
        o += C_.oeil_bete((s * 17.5, -16, 5), (s * .18, -1, .05), 10.2, "iris", .84, .30, 2.1, paup=(36, -34, 7, np.array((.050, .165, .045))))
        o.append(tu([(s * 5, -18, 9), (s * 13, -24, 17.5), (s * 24, -22, 18), (s * 31, -12, 10)], [.4, 2.8, 3.2, .4], 10, "mouille", 20))
    v = Vol((-40, -22, -30), (40, 22, 26), .6)
    v.add(ell((0, 6, -6), (33, 21, 19)), 1)
    v.add(mir(ell((17.5, -3, 5), (13.5, 13, 13.5))), 4)
    v.sub(mir(ell((17.5, -19, 5), (9.6, 9, 9.6))), 1.2)
    v.sub(limb([(-30, -9, -10), (-14, -21, -14.5), (0, -23, -15.5), (14, -21, -14.5), (30, -9, -10)], [.4, 1.3, 1.5, 1.3, .4], 30), .6)
    o.append(v.mesh(v.D, M["feuille"], 40000))
    n = C_.nenuphar
    f = []
    for i, (x, y, z, R, nx, nz, tx, tz, m) in enumerate(((-34, -26, -30, 24, .25, .42, .5, -1, "feuille_c"), (31, -27, -33, 26, -.25, .42, -.4, -1, "feuille"), (0, -32, -42, 21, 0, .5, .2, -1, "feuille_c"),
                                                        (-47, -10, 14, 22, .35, .1, 1, -.2, "feuille"), (48, -8, 10, 23, -.35, .1, -1, -.2, "feuille_c"), (-22, 0, 42, 24, .1, -.35, .4, 1, "feuille_c"), (24, -2, 44, 25, -.1, -.35, -.3, 1, "feuille"))):
        f += n((x, y, z), (nx, -1, nz), (tx, 0, tz), R, m, "nerv", seed=i + 3, creux=-.10, t="cape", wave=0, bord=.8)
    f += [q for i in range(5) for q in (tu([(-52 + i * 26, 14 + 3 * (i % 2), -56), (-50 + i * 25, 12, 0), (-46 + i * 23 + 6 * (-1) ** i, 10, 58)], [2.0, 1.7, 1.0], 8, "roseau", 16),)]
    vue(56, 36, 0, 0)
    lumiere((.90, 1, .80), 2.3, (.45, 1, .30), 7, (1, .62, .12), 6, (.055, .090, .050))
    for s in (1, -1):
        point((s * 17.5, -34, 5), (1, .45, .04), 12, 5)
    im, imf = photo(o), photo(f)
    T = Toile()
    fond(T, (.003, .010, .005), (.016, .055, .024), (.10, .30, .070), (0, .05), 1.1, .95, 5, "spirale", 1.1)
    halo(T, (0, .05), .60, (.35, .55, .08), .55)
    sujet(T, imf, (.8, 2.0, .5), (1.6, 1.7, .4), 1.25, .75, 1.2)
    motif = np.clip(.5 + bruit(X * 3.2, Y * 3.2, 4, 12) * 1.8, 0, 1)                 # le corps s'efface par plaques
    voile = Img()
    voile.a, voile.N, voile.C = im.a * np.clip(1.0 - .72 * sstep(.45, .62, motif) * sstep(.30, .42, np.minimum(np.hypot(X - .32, Y - .10), np.hypot(X + .32, Y - .10))), 0, 1), im.N, im.C
    sujet(T, voile, (.9, 2.2, .6), (1.8, 1.8, .4), 1.30, .60, 1.2)
    devant = Img()                                                                  # les feuilles du bas passent devant
    bas = sstep(-.18, -.30, Y + .10 * np.abs(X))
    devant.a, devant.N, devant.C = imf.a * bas, imf.N, imf.C
    sujet(T, devant, (.8, 2.2, .5), (1.8, 1.7, .4), 1.45, .8, 1.2)
    for s in (1, -1):
        p = proj([(s * 17.5, -26, 5)])[0]
        halo(T, p, .19, (2.2, 1.1, .08), .22, 1.5)
        halo(T, p, .38, (.9, .42, .03), .4, 1.5)
    etincelles(T, 34, (0, 0), 1.1, MARE, 6, 90, .9, .0055, .035, 2.0, .3)
    fini(T, "p21_0")


def p1():
    """Calebasse : elle eclate au sol, le venin s'etale en flaque collante."""
    atelier_()
    mk("gourde", (.400, .180, .038), .30, lo=.34, hi=2.0, edge=1.6, scale=.05, ao=9, bump=.12, cavity=.9)
    g = np.random.default_rng(6)
    v = Vol((-32, -30, -32), (32, 30, 44), .6)
    prof = np.interp(v.Z, [-28, -24, -14, 0, 12, 20, 28, 34, 38], [0, 13, 24, 26.5, 20, 11.5, 9.5, 8.0, 5.0])
    q = np.hypot(v.X, v.Y)
    d = (q - prof) * .85
    a = np.arctan2(v.X, -v.Y)
    fente = np.abs(v.Z + 3 - 6.5 * np.abs(((a * 2.4 / PI) % 1) - .5) * 2.4) - .7                 # ligne de cassure en dents
    coq = np.maximum(d, -(d + 2.6))
    bas = np.maximum(np.maximum(coq, v.Z + 3 - 13 * np.abs(((a * 2.4 / PI) % 1) - .5)), -v.Z - 40).astype(np.float32)
    haut = np.maximum(np.maximum(coq, -(v.Z - 1 - 13 * np.abs(((a * 2.4 / PI) % 1) - .5))), v.Z - 40).astype(np.float32)
    B = [v.mesh(np.broadcast_to(bas, v.n).copy(), M["gourde"], 16000), H.blob((0, 0, -7), (21.5, 21.5, 9.5), "venin", sub=5)]
    H_ = [v.mesh(np.broadcast_to(haut, v.n).copy(), M["gourde"], 16000), tu([(0, 0, 36), (0, 0, 42), (0, 0, 46)], [5.6, 6.4, 5.4], 10, "racine")]
    A = np.linspace(0, 2 * PI, 41)
    for z, r in ((25, 11.0), (22.4, 11.6)):
        H_.append(tu(np.stack([np.cos(A) * r, np.sin(A) * r, 0 * A + z], 1), 1.5, 7, "corde"))
    for z, r in ((-16, 23.6), (-13.4, 25.0)):
        B.append(tu(np.stack([np.cos(A) * r, np.sin(A) * r, 0 * A + z], 1), 1.5, 7, "corde"))
    pose(B, (-4, 0, -14), (8, 10, 12), .98)
    pose(H_, (0, 0, 0), (-10, 34, 0))
    pose(H_, (2, 4, 10), (0, 0, 0), .98)
    e = [place(rock(40 + i, (s, s * .3, s * .8), 6, 2, .4, .7, .02, .04, M["gourde"]), (x, y, z), (i * 50, i * 35, i * 70)) for i, (x, y, z, s) in enumerate(((-38, -14, 24, 6), (-30, -20, 40, 4), (38, -18, -2, 6.5), (44, -8, 30, 4.5), (-46, -10, 2, 4)))]
    f = [goutte((x, y, z), s, 1.8) for x, y, z, s in ((-22, -22, 26, 4.2), (18, -26, 14, 4.8), (-34, -16, 12, 3.0), (31, -14, 40, 3.2), (-10, -26, 40, 2.8))]
    vue(57, 36, 10, 0)
    lumiere((1, .98, .92), 2.0, (1, .30, .02), 6, (.45, 1, .28), 8, (.095, .100, .075))
    point((0, -2, 8), (1, .28, .02), 36, 6)
    im = photo(B + H_ + e + f)
    T = Toile()
    fond(T, (.004, .012, .006), (.024, .066, .026), (.10, .30, .070), (0, .1), 1.15, .90, 8, "spirale", 1.2)
    c = np.array((-.06, -.60))
    q = np.hypot((X - c[0]) / .98, (Y - c[1]) / .34) + .10 * bruit(X * 3.2, Y * 6, 3, 5)                 # la flaque
    m = sstep(1.02, .97, q)
    n = np.clip(.5 + bruit(X * 3 + 1, Y * 10, 4, 8) * 1.4, 0, 1)
    T.assombrit(sstep(1.25, .9, q) * .5)
    T.couvre(rampe(np.clip(.30 + .34 * n + .30 * np.exp(-((q - .97) / .05) ** 2) + .20 * (1 - q), 0, 1), VENIN), m)
    for x, y, r in ((-.62, -.62, .055), (-.44, -.80, .040), (.52, -.72, .060), (.70, -.55, .035), (.22, -.86, .035)):         # bulles
        h = np.hypot(X - x, (Y - y) * 1.2)
        T.couvre(rampe(np.clip(.42 + .5 * (Y - y) / r, 0, 1), VENIN), sstep(r, r * .92, h))
        T.ajoute(np.exp(-(np.hypot(X - x + r * .3, Y - y - r * .35) / (r * .22)) ** 2) * 2.0, (1, .95, .8))
    splash(T, np.array((-.05, -.18)), 9, .78, .085, VENIN, 5, 90, 230, 1.0)
    halo(T, (0, -.05), .40, (1.7, .50, .03), .5)
    sujet(T, im, (2.2, .68, .05), (1.2, 2.4, .7), 1.12, .80, 1.3)
    splash(T, np.array((-.05, -.50)), 5, .42, .050, VENIN, 9, 80, 130, 1.0)
    etincelles(T, 40, (0, -.2), 1.2, VENIN, 6, 90, .8, .006, .06, 2.2, .2)
    fini(T, "p21_1")


def p2():
    """Contagion : le venin accumule eclate de l'interieur et gagne les voisins."""
    atelier_()
    mk("os2", (.560, .500, .350), .42, lo=.32, hi=1.9, edge=1.6, scale=.05, ao=10, bump=.2, cavity=.95)
    v = Vol((-34, -34, -44), (34, 32, 34), .58)
    v.add(ell((0, 2, 6), (22, 25, 20)), 1)
    v.add(limb([(0, -6, -2), (0, -20, -10), (0, -24, -16)], [15, 10.5, 7.5], None, ((0, 0, 1), .9)), 5)
    v.add(mir(limb([(8, -20, 1), (19, -14, -1), (23, -2, 0)], [2.8, 4.0, 2.4])), 2.5)
    v.sub(mir(ell((9.4, -24, 2.2), (6.8, 11, 6.2), rot(0, -12, 0))), 1.4)
    v.sub(mir(limb([(1.7, -33, -5.5), (2.4, -28, -10.5)], [1.0, 2.2])), .8)
    v.sub(limb([(0, -40, -22), (0, 4, -17)], [3.0, 6.0], None, ((0, 0, 1), .5)), 1.0)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    a = np.arctan2(v.X, v.Z - 6)
    cr = np.abs(v.X - 7 - 3.2 * np.sin(v.Z * .55)) - .55                              # fissures par ou le venin sort
    cr2 = np.abs(v.Z - 15 - 3.0 * np.sin(v.X * .5) - .3 * v.X) - .5
    fis = np.minimum(np.maximum(cr, np.maximum(8 - v.Z, v.Y + 2)), np.maximum(cr2, np.maximum(v.X - 7, v.Y + 2)))
    D = np.maximum(v.D, -(fis - 0)).astype(np.float32)
    o = [v.mesh(np.maximum(D, -(v.D + 4.0) * 1.0 + 0 * D).astype(np.float32), M["os2"], 60000)]
    o.append(H.blob((0, 2, 5), (18.5, 20, 16.5), "venin", sub=5))
    for s in (1, -1):
        o.append(H.blob((s * 9.4, -15, 2.2), (4.6, 4, 4.4), "venin_c", sub=3))
    for i in range(6):                                                              # dents du haut
        x = (i - 2.5) * 2.7
        o.append(tu([(x, -27.0 + abs(x) * .5, -15), (x, -28 + abs(x) * .5, -19), (x * .97, -27.6 + abs(x) * .5, -22.5)], [1.4, 1.35, .5], 7, "os2", 8))
    pose(o, (0, 0, 1), (0, 0, 0), 1.18)
    pose(o, (0, 0, 0), (8, 6, 16))
    pt = []
    for i, (x, z, s, r) in enumerate(((-43, 31, .30, -40), (44, 26, .34, 30), (38, -37, .28, 10), (-41, -34, .32, -15))):       # les voisins deja gagnes
        c = [H.blob((0, 0, 0), (22, 20, 21), "venin", sub=4)]
        for j_ in range(9):
            q = j_ * 2.4
            zc = 1 - 2 * (j_ + .5) / 9
            u = np.array((math.sqrt(1 - zc * zc) * math.cos(q), math.sqrt(1 - zc * zc) * math.sin(q), zc))
            c.append(tu([u * 17, u * 27, u * 36], [6.0, 3.4, .3], 8, "venin", 10))
        pose(c, (0, 0, 0), (r, i * 20, 0), s)
        pt += pose(c, (x, -4, z))
    vue(57, 34, 2, 0)
    lumiere((1, .98, .92), 2.0, (1, .30, .02), 6, (.45, 1, .28), 9, (.090, .095, .075))
    point((0, -6, 4), (1, .28, .02), 34, 6)
    im, ip = photo(o), photo(pt)
    T = Toile()
    fond(T, (.004, .010, .005), (.024, .062, .026), (.14, .34, .070), (0, 0), 1.2, .90, 5, "rayons")
    rayons(T, (0, 0), (.6, 1.3, .20), .7, 6, 6, 1.1)
    splash(T, np.array((0.0, .02)), 13, .86, .105, VENIN, 4, 90, 360, 1.0)
    sujet(T, ip, (2.3, .70, .05), (1.3, 2.6, .7), 1.30, .70, 1.1)
    halo(T, (0, 0), .50, (1.7, .45, .03), .4)
    sujet(T, im, (2.3, .70, .05), (1.3, 2.6, .7), 1.10, .80, 1.3)
    anneau(T, (0, 0), .88, .035, ORA, 1.0, .9, 3, .4)
    etincelles(T, 60, (0, 0), 1.25, VENIN, 6, None, .5, .0065, .08, 2.4, .4)
    fini(T, "p21_2")


def p3():
    """Grand souffle : la flechette sort de la fleur et traverse tout ce qu'elle touche."""
    atelier_()
    o = C_.souffle_fleur()
    o = [q for q in o if C_.getV(q)[:, 1].mean() < -40 and C_.getV(q)[:, 2].min() > -12]
    P = np.concatenate([C_.getV(q) for q in o])
    pose(o, (0, 62, -12.5))
    pose(o, (0, 0, 0), (0, 0, 66), 1.12)                                            # la fleur vers la droite, un peu vers nous
    pose(o, (-34, 0, -30), (0, -34, 0))
    fl = [tu([(-20, 0, 0), (12, 0, 0)], 1.7, 8, "os_d", 6), tu([(8, 0, 0), (14, 0, 0), (32, 0, 0)], [2.0, 4.0, .1], 8, "venin_c", 14)]
    for h in range(4):
        b = h * PI / 2 + .4
        f = np.array((0, math.cos(b), math.sin(b)))
        fl.append(C_.petale(np.array((-10.0, 0, 0)), C_.unit(np.array((-1.0, 0, 0)) + f * .35), C_.unit(np.cross((1, 0, 0), f)), 19, 8, "fleur" if h % 2 else "nenu_c", None, .02, .5, .05, 7, 5))
    pose(fl, (0, 0, 0), (0, 0, 0), 1.0)
    pose(fl, (25, -14, 11), (0, -36, 0))
    vue(56, 36, 4, 0)
    lumiere((1, .92, .80), 1.7, (1, .30, .02), 5, (.60, 1, .28), 2.5, (.095, .105, .078))
    im, ifl = photo(o), photo(fl)
    T = Toile()
    a, b = proj([(-22, 0, -22)])[0], proj([(25, -14, 11)])[0]
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array((-d[1], d[0]))
    ang = math.degrees(math.atan2(d[1], d[0]))
    fond(T, (.004, .012, .006), (.026, .070, .028), (.10, .32, .070), (.05, .05), 1.2, .95, 6, (ang,))
    rayons(T, a + d * .25, (1.2, .50, .05), .5, 5, 6, 1.0)
    for i, (k, r_) in enumerate(((.60, .46), (.98, .37), (1.32, .28))):               # voiles perces l'un apres l'autre
        p = a + d * k
        u, w = (X - p[0]) * d[0] + (Y - p[1]) * d[1], (X - p[0]) * n[0] + (Y - p[1]) * n[1]
        h = np.hypot(u / (r_ * .34), w / r_) + .05 * bruit(X * 7, Y * 7, 3, i)
        m = sstep(1.0, .94, h) * sstep(.26, .36, h + .09 * bruit(X * 9, Y * 9, 2, 5 + i))
        T.couvre(rampe(np.clip(.22 + .55 * np.exp(-((h - .95) / .07) ** 2) + .55 * np.exp(-((h - .36) / .08) ** 2), 0, 1), MARE), m * .72)
        T.ajoute(np.exp(-((h - .97) / .035) ** 2) * .8, (.5, 1.6, .35))
        for j_ in range(6):
            q = j_ * PI / 3 + i
            v0 = p + d * math.cos(q) * r_ * .11 + n * math.sin(q) * r_ * .32
            f, _, _ = trait([v0, v0 + (n * math.sin(q) * .10 + d * .16)], [.022, .001], 8)
            T.ajoute(np.clip(f, 0, 1) * 1.1, (1.0, 2.0, .5))
    q, _, _ = trait([a + d * .18, (a + b) / 2, b], [.10, .085, .030], 14)
    n_ = np.clip(.5 + bruit(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) * 3, ((X - a[0]) * n[0] + (Y - a[1]) * n[1]) * 16, 3, 4) * 1.5, 0, 1)
    i_ = np.clip(q, 0, 1) * (.45 + .8 * n_)
    T.ajoute(flou(i_, 12) * .7, (1.4, .6, .05))
    T.couvre(rampe(np.clip(i_, 0, 1), VENIN) + T.C * .25, sstep(.02, .5, i_) * .85)
    sujet(T, im, (2.2, .68, .05), (1.6, 1.4, .25), 1.15, .80, 1.35, .7, .30, sat=1.3)
    halo(T, a + d * .22, .12, (2.2, .75, .05), .6, 1.5)
    sujet(T, ifl, (2.3, .75, .06), (1.3, 2.6, .7), 1.20, .80, 1.3)
    t = b + d * .50
    halo(T, t, .11, (2.8, 1.5, .25), 1.1, 1.4)
    for s in (1, -1):
        f, _, _ = trait([t, t - d * .22 + n * .12 * s, t - d * .60 + n * .22 * s], [.020, .018, .001], 10)
        T.ajoute(np.clip(f, 0, 1) * 1.1, (2.8, 1.8, .5))
    etincelles(T, 54, a + d * .3, 1.4, VENIN, 6, ang, .5, .006, .10, 2.4, .1)
    fini(T, "p21_3")


SORTS = {"P": pP, "0": p0, "1": p1, "2": p2, "3": p3}

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p21_P"] + ["p21_%d" % i for i in range(4)], "sorts21", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
