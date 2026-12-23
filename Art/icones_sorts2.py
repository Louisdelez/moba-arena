"""Sorts d'invocateur S9 a S19 (256 x 256, pleins, sans bord), dans la peinture de icones.py et icones_sorts.py : sujet rendu en 3D, repeint en 2D.

S9 Clarte   S10 Boule de neige   S11 Clairvoyance   S12 Garnison   S13 Resurrection   S14 Ralliement
S15 Promotion   S16 Sursaut   S17 Fortification   S18 Etouffement   S19 Retour arriere
Lancer : pool.ps1 -Max 1 -Timeout 900 'icones_sorts2:S9 S10 S11 S12 S13 S14' 'icones_sorts2:S15 S16 S17 S18 S19'      puis 'icones_sorts2:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
import icones_sorts as Z7
from icones import *
from icones import H, M, PI, S, X, Y
from icones_sorts import GLACE, JADE, SABLE, VIOLA, corps, facettes

MANA = [(0, (.004, .012, .10)), (.3, (.015, .09, .62)), (.6, (.10, .42, 1.8)), (.85, (.60, 1.25, 2.7)), (1, (1.8, 2.4, 3.0))]
NEIGE = [(0, (.010, .016, .06)), (.3, (.08, .13, .34)), (.6, (.40, .58, 1.05)), (.85, (1.3, 1.6, 2.2)), (1, (2.5, 2.7, 3.0))]
SPECTRE = [(0, (.002, .03, .03)), (.28, (.010, .20, .19)), (.55, (.10, .95, .78)), (.82, (.70, 2.0, 1.7)), (1, (2.0, 2.9, 2.6))]
OMBRE = [(0, (.002, .010, .006)), (.30, (.004, .050, .026)), (.60, (.020, .30, .13)), (.85, (.16, 1.15, .50)), (1, (.80, 2.3, 1.2))]
SANG = [(0, (.02, .002, .003)), (.28, (.18, .006, .010)), (.55, (.85, .030, .030)), (.82, (2.0, .28, .12)), (1, (2.8, 1.2, .55))]


# ================================================================== Petits outils
def pts(v):
    return np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)


def grain(v, e, o_=3, seed=0, a=1.0, **k):
    """Bruit sur toute la grille d'un volume, amplitude a."""
    return a * fbm(pts(v) * e, o_, seed, **k).reshape(v.n)


def fini_vol(v, D, mat, faces=60000):
    return v.mesh(np.broadcast_to(D, v.n).astype(np.float32).copy(), M[mat], faces)


def etoffe(f, n, m, mat, trim=None, edge=(1, 1, 0), thick=.9):
    """Tissu : f(u, t) avec u de -1 a 1 en travers, t de 0 (haut) a 1 (bas)."""
    return cloth([[f(u, t) for u in np.linspace(-1, 1, m)] for t in np.linspace(0, 1, n)], mat, trim, edge, False, thick)


def flocon(T, c, R, a=0., k=1.0, coul=(1.2, 1.7, 2.6), w=.014):
    """Cristal de neige peint, six branches barbelees."""
    c = np.asarray(c, float)
    F = np.zeros((S, S), np.float32)
    for i in range(6):
        q = math.radians(a + i * 60)
        u, n = np.array((math.cos(q), math.sin(q))), np.array((-math.sin(q), math.cos(q)))
        L = [((c, c + u * R), (w, w * .5))]
        for t, l in ((.45, .34), (.72, .22)):
            L += [((c + u * R * t, c + u * R * (t + l * .75) + n * s * R * l * .75), (w * .7, w * .3)) for s in (1, -1)]
        for p, ww in L:
            F = np.maximum(F, np.clip(trait(p, ww, 2)[0], 0, 1) ** .6)
    T.ajoute(flou(F, 4) * .6 * k, coul)
    T.ajoute(F * k, np.asarray(coul) * 1.1)


def rideau(T, p, q, w0, w1, coul, k=1.0, seed=0):
    """Faisceau de lumiere de p (largeur w0) a q (largeur w1)."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    v = q - p
    L = float(np.hypot(*v))
    u = v / L
    t = ((X - p[0]) * u[0] + (Y - p[1]) * u[1]) / L
    c = -(X - p[0]) * u[1] + (Y - p[1]) * u[0]
    w = w0 + (w1 - w0) * np.clip(t, 0, 1)
    s = .60 + .8 * bruit(c / w * 2.4, t * .5, 3, seed)
    T.ajoute(sstep(1.05, .35, np.abs(c / w)) * sstep(-.02, .10, t) * sstep(1.06, .80, t) * np.clip(s, 0, 1.3) * k, coul)


def estompe(im, q, a=1.0, b=.6):
    """Le bord d'une prise de vue se perd dans la brume : q = distance normee."""
    im.a = im.a * sstep(a, b, q)
    return im


# ================================================================== Sorts
def s9():
    """Clarte : la goutte de mana frappe l'eau et leve une couronne."""
    base()
    gemme("mana", (.004, .018, .30), (.045, .24, 1.0), (.60, .88, 1), 2.0, .045, .04, .8)
    gemme("goutte", (.012, .07, .62), (.14, .46, 1.0), (.88, .98, 1), 3.0, .05, .03, .5)
    v = Vol((-60, -60, -44), (60, 60, 36), .9)
    rr, an = np.hypot(v.X, v.Y), np.arctan2(v.Y, v.X)
    N = 10
    R = 24 + 12 * sstep(-42, 8, v.Z) ** 1.5
    D = np.maximum(np.maximum(np.abs(rr - R) * .92 - (5.0 - 2.9 * sstep(-38, -14, v.Z)), v.Z - (-19 + 4 * np.cos(an * N))), -40 - v.Z)
    v.D = np.broadcast_to(D, v.n).astype(np.float32).copy()
    r = np.random.default_rng(3)
    o = []
    for i in range(N):                                                                                     # pointes, perles au bout
        a = i * 2 * PI / N + r.normal() * .04
        c, s = math.cos(a), math.sin(a)
        h, e = r.uniform(-4, 9), r.uniform(43, 48)
        v.add(limb([(c * 31, s * 31, -27), (c * 36, s * 36, -13), (c * e, s * e, h)], [5.2, 3.7, 1.3], 14), 5)
        k = r.uniform(2.6, 3.8)
        v.add(ell((c * (e + 1), s * (e + 1), h + 2), (k, k, k * 1.15)), 2)
        o.append(H.blob((c * (e + 6), s * (e + 6), h + r.uniform(9, 17)), r.uniform(1.4, 2.6), "goutte", sub=3))
    o.append(v.mesh(v.D, M["mana"], 90000))
    g = Vol((-15, -15, 10), (17, 15, 58), .55)
    g.add(limb([(0, 0, 25), (0, 0, 31), (.6, 0, 43), (2.2, 0, 56)], [11.8, 10.6, 4.6, .2], 26))
    o.append(g.mesh(g.D, M["goutte"], 20000))
    q = np.linspace(.01, 190, 150)
    eau = lathe([(a, -40 + 2.0 * math.cos(a * .34) * math.exp(-((a - 26) / 60) ** 2)) for a in q], 96, M["mana"], cap=False)
    vue(57, 36, 20)
    lumiere((.95, .98, 1), 2.8, (.12, .38, 1), 9, (.40, .75, 1), 9, (.06, .09, .17))
    point((0, 0, -26), (.20, .50, 1), 60, 6)
    im, ie = photo(o), photo([eau])
    T = Toile()
    c, b = proj([(0, 0, 27)])[0], proj([(0, 0, -40)])[0]
    fond(T, (.002, .004, .016), (.006, .020, .085), (.025, .15, .80), c, 1.2, .75, 5, "rayons")
    rayons(T, c, (.30, .85, 2.6), .85, 4, 5, 1.1)
    estompe(ie, np.hypot((X - b[0]) / 1.35, (Y - b[1]) / .62), 1.0, .45)
    sujet(T, ie, None, None, .80, 0, 1.2)
    for R_, k in ((1.02, .5), (.80, .8)):
        anneau(T, b, R_, .035, (.20, .55, 1), .36, k, 3, .8)
    halo(T, b, .50, (.35, .95, 2.6), .7, 1.6, .42)
    halo(T, c, .42, (.20, .70, 2.2), .6)
    sujet(T, im, (.7, 1.6, 3.0), (1.0, 1.9, 3.0), .98, .70, 1.3)
    halo(T, b + (0, .28), .30, (1.0, 1.9, 3.0), .85, 1.7, .62)                                           # le choc, au coeur de la couronne
    halo(T, c + (-.05, .06), .10, (1.6, 2.3, 3.0), .75, 1.6)
    etincelles(T, 44, b + (0, .3), 1.2, MANA, 6, 90, .9, .0055, .05, 2.2, .4)
    fini(T, "S9")


def s10():
    """Boule de neige : elle file, et celui qui l'a lancee bondit derriere elle."""
    base()
    mk("neige_", (.56, .67, .84), .80, lo=.42, hi=1.6, edge=.5, scale=.09, ao=13, bump=1.0, bump_scale=.6, cavity=.9, cool=.5)
    mk("nuitee", (.030, .038, .095), .60, lo=.40, hi=2.2, edge=1.2, scale=.05, ao=10, cavity=.9)
    r = np.random.default_rng(8)
    v = Vol((-36, -36, -36), (36, 36, 36), .7)
    v.add(ell((0, 0, 0), 26.5))
    for _ in range(46):                                                                                    # paquets de neige tassee
        u = r.normal(size=3)
        u /= np.linalg.norm(u)
        k = r.uniform(3.5, 8.5)
        v.add(ell(tuple(u * (27.5 - k * .45)), (k, k * r.uniform(.7, 1), k * r.uniform(.6, 1))), 2.2)
    v.D = (v.D + grain(v, .10, 3, 4, 2.0) + np.abs(grain(v, .32, 3, 6, 1.5))).astype(np.float32)
    b = [v.mesh(v.D, M["neige_"], 80000)]
    pose(b, (17, -16, -15))
    d = np.array((-.76, 0, .65))
    for i in range(20):                                                                                    # mottes semees dans le sillage
        l = r.uniform(22, 80)
        k = r.uniform(1.6, 5.2) * (1.15 - l / 110)
        p = np.array((17, -10, -15)) + d * l + np.array((.65, 0, .76)) * r.choice((-1, 1)) * r.uniform(22, 31) + (0, r.uniform(-8, 14), 0)    # jamais devant le coureur
        if np.hypot(p[0] + 20, p[2] - 21) < 34:
            continue
        b.append(place(rock(80 + i, (k * 2, k * 1.8, k * 1.7), 9, 3, .6, .95, .04, .10, M["neige_"]), tuple(p), tuple(r.uniform(0, 360, 3))))
    v = Vol((-46, -18, -34), (44, 18, 40), .7)
    corps(v, [([(8, 0, 15), (5, 0, 8), (1, 0, 1), (-1, 0, -3)], [7.4, 6.6, 5.4, 6.4]),
              ([(9, 0, 16), (14, 0, 25)], [3.6, 3.0]),
              ([(9, -6, 15), (20, -9, 8), (27, -9, 13), (34, -9, 18)], [4.6, 4.0, 3.3, 1.2]),
              ([(6, 6, 15), (-6, 9, 18), (-13, 9, 28), (-15, 8, 36)], [4.6, 3.9, 3.2, 1.2]),
              ([(1, -4, -3), (16, -7, -5), (13, -7, -20), (21, -8, -23)], [6.8, 5.6, 3.9, 1.5]),
              ([(-3, 4, -4), (-13, 6, -14), (-29, 7, -12), (-35, 7, -19)], [6.6, 5.2, 3.7, 1.4])], 2.0)
    v.add(ell((17, 0, 31), (6.4, 5.8, 7.4), rot(0, 20, 0)), 1.2)
    for i, (y, l, h) in enumerate(((0, 30, 4), (3, 24, -3))):                                 # echarpe au vent
        v.add(limb([(12, y, 21), (0, y * 1.5, 22 + h * .4), (12 - l, y, 22 + h)], [3.0, 2.6, .2], 18), 1.2)
    p = [v.mesh(v.D, M["nuitee"], 50000)]
    pose(p, (-22, 22, 20), (0, 6, 0), .92)
    vue(55, 36)
    lumiere((1, .98, .96), 2.6, (.35, .50, 1), 8, (.60, .80, 1), 9, (.10, .125, .21))
    ib, ip = photo(b), photo(p)
    T = Toile()
    c, q = proj([(17, -16, -15)])[0], proj([(-19, 22, 21)])[0]
    fond(T, (.008, .009, .032), (.034, .044, .125), (.20, .30, .72), (-.15, .15), 1.2, .9, 6, (-41,))
    u = np.array((-.76, .65))
    n = np.array((.65, .76))
    halo(T, q, .60, (.60, .85, 1.7), .60)
    L = [([c + n * e * .5, c + u * .55 + n * e, c + u * 1.1 + n * e * 1.15, c + u * l + n * e * 1.3], [w, w * .95, w * .6, .004]) for e, w, l in ((0, .30, 1.75), (.30, .15, 1.55), (-.30, .15, 1.6), (.46, .07, 1.2), (-.46, .07, 1.3))]
    feu(T, L, NEIGE, 4, .075, .80, 2.6, .55, .55, .85)
    halo(T, q, .50, (1.1, 1.5, 2.5), .85, 1.7)
    sujet(T, ip, (1.0, 1.5, 2.8), (1.0, 1.5, 2.8), .45, .55, 1.0, .45, .45)
    L = [([c + n * e * .8, c + u * .38 + n * e * 1.2, c + u * .72 + n * e * 1.5, c + u * l + n * e * 2.1], [w, w, w * .55, .004]) for e, w, l in ((.36, .11, 1.05), (-.36, .11, 1.0), (.18, .10, .85), (-.18, .10, .82))]
    feu(T, L, NEIGE, 9, .06, 1.0, 3.0, .60, .3, .55)
    halo(T, c, .56, (.55, .85, 1.7), .55)
    sujet(T, ib, (1.5, 2.0, 3.0), (1.6, 2.2, 3.0), 1.10, .80, 1.3)
    for i in range(3):                                                                                     # l'air fendu devant elle
        arc(T, c, .60 + .055 * i, -112 + 9 * i, 28 - 9 * i, .045, (.70, .86, 1.0), 1, 0, 3 + i, .8 - .2 * i, .8, .55)
    flocon(T, (-.72, -.42), .15, 12, .85)
    flocon(T, (.66, .62), .19, 25, .95)
    flocon(T, (-.18, -.76), .10, 5, .7)
    flocon(T, (.30, .84), .075, 18, .6)
    etincelles(T, 60, c, 1.5, NEIGE, 5, 139, .5, .0065, .07, 2.0)
    fini(T, "S10")


def s11():
    """Clairvoyance : un grand oeil d'or veille sur une carte endormie."""
    base(orlu=((1.0, .56, .10), dict(glow=1, hi=1.8)), eau_=((.06, .42, 1.0), dict(glow=1, hi=1.6)))
    mk("carte_", (.040, .060, .125), .70, lo=.35, hi=2.4, edge=1.5, scale=.05, ao=9, bump=.6, bump_scale=.4, cavity=.9)
    gemme("globe", (.010, .012, .030), (.035, .045, .095), (.20, .22, .32), .5, .05, .06, .6)
    haut, bas = lambda x: 27 * (1 - (x / 51) ** 2), lambda x: -20 * (1 - (x / 51) ** 2)
    hi, bi = lambda x: 19 * (1 - (x / 39) ** 2), lambda x: -14.5 * (1 - (x / 39) ** 2)
    x, y = np.linspace(-51, 51, 33), np.linspace(-39, 39, 33)
    v = Vol((-55, -24, -24), (55, 18, 32), .62)
    d, e = poly(v, np.r_[np.c_[x, haut(x)], np.c_[x[::-1], bas(x[::-1])][1:-1]]), poly(v, np.r_[np.c_[y, hi(y)], np.c_[y[::-1], bi(y[::-1])][1:-1]])
    dome = 15 * np.clip(1 - (v.X / 56) ** 2 - (v.Z / 36) ** 2, 0, 1)
    bd = np.minimum(np.maximum(-d, 0), np.maximum(e, 0))                                                    # bombe entre les deux bords
    D = np.maximum(np.maximum(d, -e), np.abs(v.Y + dome) - 1.2 - 4.6 * np.sqrt(np.clip(1 - (1 - np.clip(bd / 4.2, 0, 1)) ** 2, 0, 1)))
    D = D + 1.5 * np.exp(-((bd - 3.6) / .55) ** 2)
    o = [fini_vol(v, D, "gold", 60000), H.blob((0, 3, 1.5), (36, 15.5, 19.5), "globe", sub=5)]
    for i in range(11):                                                                                    # cils en rayons
        q = -44 + i * 8.8
        p = np.array((q, -5 - 9 * (1 - (q / 51) ** 2), haut(q) - 1))
        u = np.array((q * .95, 0, haut(q) + 16))
        u /= np.linalg.norm(u)
        l = (9 + 12 * math.cos(q / 51 * 1.35) ** 2) * (1.0 if i % 2 else .66)
        o.append(tu([p - u * 2, p + u * l * .4, p + u * l], [2.7, 2.5, .12], 5, "gold", 10, False))
    for i in range(5):
        q = -30 + i * 15
        p = np.array((q, -5 - 9 * (1 - (q / 51) ** 2), bas(q) + 1))
        u = np.array((q * .8, 0, bas(q) - 14))
        u /= np.linalg.norm(u)
        o.append(tu([p - u * 2, p + u * 4, p + u * (9 if i % 2 else 6)], [2.2, 1.9, .12], 5, "gold", 10, False))
    pose(o, (0, 0, 21), (-22, 0, 0), .90)
    LX, LY = 37.0, 27.0                                                                                    # la carte : un velin sombre a demi deroule, trois chemins, une riviere
    v = Vol((-LX - 4, -LY - 3, -6), (LX + 4, LY + 3, 7), .55)
    sx, sy = v.X * 30 / 33, v.Y * 30 / 22                                                                    # carre de jeu, -30..30
    dg, rv = np.abs(sx - sy) / 1.414, np.abs(sx + sy + 5 * np.sin((sx - sy) / 11)) / 1.414
    vo = np.minimum(dg, np.abs(np.maximum(np.abs(sx), np.abs(sy)) - 25))
    z = .6 + (.7 + np.abs(grain(v, .16, 3, 5, 3.6))) * np.clip((vo - 2.0) / 3, 0, 1) * np.clip((rv - 2.4) / 3, 0, 1)
    D = np.maximum(np.maximum(np.maximum(np.abs(v.X) - LX, np.abs(v.Y) - LY + 1.2 * np.abs(grain(v, .13, 3, 9, 1.0))), (v.Z - z) * .7), -2 - v.Z)
    c_ = [fini_vol(v, D, "carte_", 90000)]
    P_ = lambda x, y, h=.9: (x * 33 / 30, y * 22 / 30, h)
    for L_ in ([(-25, -25), (-25, 25), (25, 25)], [(-25, -25), (25, -25), (25, 25)], [(-25, -25), (25, 25)]):
        for p0, p1 in zip(L_, L_[1:]):
            c_.append(tu([P_(*p0), P_(*p1)], .70, 6, "orlu", 2))
    c_.append(tu([P_(-q - 5 * math.sin(2 * q / 11) / 2, q - 5 * math.sin(2 * q / 11) / 2, 1.3) for q in np.linspace(-23, 23, 60)], 1.35, 6, "eau_"))
    for a in ((-25, -25), (25, 25)):
        c_.append(H.blob(P_(*a, 1.4), (3.6, 3.2, 2.2), "orlu", sub=3))
    for a in ((-25, 0), (0, 25), (0, -25), (25, 0), (-11, -11), (11, 11)):
        c_.append(H.blob(P_(*a, 1.2), (1.9, 1.7, 1.8), "gold", sub=3))
    for s in (1, -1):                                                                                       # les deux rouleaux et leurs pommeaux
        c_.append(tu([(s * (LX + 3), -LY - 1, 3.0), (s * (LX + 3), LY + 1, 3.0)], 5.2, 20, "carte_", 12))
        for y in (-1, 1):
            c_.append(tu([(s * (LX + 3), y * (LY + 1), 3), (s * (LX + 3), y * (LY + 3), 3), (s * (LX + 3), y * (LY + 5), 3), (s * (LX + 3), y * (LY + 9), 3)], [6.2, 6.4, 3.0, .6], 16, "gold", 14))
    pose(c_, (0, 0, -36), (17, 0, 0), .98)
    vue(56, 34, 22)
    lumiere((1, .95, .84), 2.6, (.25, .42, 1), 8, (1, .70, .22), 8, (.055, .070, .135))
    point((0, -6, -8), (1, .62, .18), 30, 6)
    im, ic = photo(o), photo(c_)
    T = Toile()
    e_, m = proj([place_pts(np.array([(0., -13, 1.5)]), ((0, 0, 21), (-22, 0, 0), .90))[0]])[0], proj([(0, 0, -36)])[0]
    fond(T, (.003, .005, .020), (.012, .022, .080), (.07, .10, .28), e_, 1.1, .85, 7, "rayons")
    rayons(T, e_, (1.5, .85, .20), .55, 5, 6, 1.0)
    halo(T, e_, .60, (.95, .52, .10), .55)
    sujet(T, ic, (.45, .8, 2.0), (.9, .7, .5), 1.05, .6, 1.3, .7, .6)
    rideau(T, e_ + (0, -.20), m + (0, -.02), .10, .40, (1.5, .86, .20), .34, 3)
    halo(T, m, .40, (1.2, .70, .15), .28, 1.8, .50)
    sujet(T, im, (2.4, 1.6, .50), (2.8, 1.8, .45), 1.05, .85, 1.3)
    R = .245                                                                                               # iris peint : fibres, anneau sombre, pupille
    dx, dy = (X - e_[0]) / R, (Y - e_[1]) / R
    q, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    f = bruit(np.cos(a) * 7, np.sin(a) * 7, 3, 4, z=q * .7)
    i = np.clip(.86 - .52 * q + 1.0 * f + .22 * np.clip(-dy, -.6, 1) - .55 * sstep(.80, 1.0, q), 0, 1)
    T.assombrit(.75 * sstep(1.30, .98, q))
    T.couvre(rampe(i, [(0, (.05, .012, .002)), (.3, (.42, .13, .010)), (.6, (1.5, .68, .07)), (.85, (2.6, 1.7, .40)), (1, (3, 2.7, 1.4))]), sstep(1.0, .93, q))
    T.couvre((.004, .003, .006), sstep(.44, .37, q))
    halo(T, e_, .30, (1.6, .95, .22), .40, 1.6)
    halo(T, e_ + (-.075, .085), .042, (3, 2.9, 2.6), 1.5, 2.2)
    halo(T, e_ + (.07, -.07), .022, (2.4, 2.0, 1.4), .9, 2.2)
    etincelles(T, 46, e_, 1.2, (1, .76, .30), 6, None, .5, .0055, .05, 2.0, .45)
    fini(T, "S11")


ECU = np.array([(-9, 11), (-4.5, 11.6), (0, 14), (4.5, 11.6), (9, 11), (9.6, 1), (6.8, -7.5), (0, -14.5), (-6.8, -7.5), (-9.6, 1)], float)


def s12():
    """Garnison : une ronde de boucliers d'or autour de la tour."""
    base()
    roche("pierre_", (.120, .128, .160))
    gemme("egide", (.46, .19, .015), (1.0, .62, .12), (1, .95, .70), 1.7, .06, .10, .5)
    v = Vol((-28, -28, -62), (28, 28, 52), .66)
    rr, an, z = np.hypot(v.X, v.Y), np.arctan2(v.Y, v.X), v.Z
    R = np.interp(z, [-62, -52, -44, -20, 8, 20, 29, 32, 52], [25, 22.5, 18, 15.5, 14.2, 14.4, 20.5, 21, 21])
    rang = np.floor((z + 62) / 8.2)
    u = an / (2 * PI) * 11 + .5 * (rang % 2)
    j = np.minimum((.5 - np.abs(((z + 62) / 8.2) % 1 - .5)) * 8.2, (.5 - np.abs(u % 1 - .5)) * 2 * PI * R / 11)
    h = np.sin(rang * 12.9898 + (np.floor(u) % 11) * 78.233) * 43758.5
    h = h - np.floor(h)
    D = (rr - R - .9 * h) * .9 + 1.7 * (1 - np.clip(j / 1.3, 0, 1)) ** 1.5
    D = np.maximum(D, 15.5 - rr - 99 * (z < 35))                                                           # le chemin de ronde
    k = (an / (2 * PI) * 9 + .25) % 1
    D = np.maximum(D, np.where(z > 40, np.minimum(np.abs(k - .5) * 2 * PI * 21 / 9 - 4.3, z - 40), -99))    # les merlons
    v.D = np.broadcast_to(np.maximum(D, z - 50), v.n).astype(np.float32).copy()
    for a, zz in ((-90, 4), (-32, 12), (-148, -12)):                                                       # meurtrieres
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        v.sub(limb([(c * 16, s * 16, zz - 6), (c * 16, s * 16, zz + 6)], [3.0, 3.2]), .6)
    v.D = (v.D + grain(v, .16, 3, 5, .9) + np.abs(grain(v, .42, 2, 8, .5))).astype(np.float32)
    t = [v.mesh(v.D, M["pierre_"], 110000), *[H.blob((math.cos(math.radians(a)) * 12.6, math.sin(math.radians(a)) * 12.6, zz), (3.2, 3.2, 8), "egide", sub=3) for a, zz in ((-90, 4), (-32, 12), (-148, -12))]]
    t.append(tu([(math.cos(a) * 20.6, math.sin(a) * 20.6, 31) for a in np.linspace(0, 2 * PI, 49)], 1.5, 8, "gold"))
    for i in range(9):
        a = math.radians(i * 40)
        t.append(place(rock(20 + i, (22, 18, 14), 13, 3, .5, .9, .03, .05, M["pierre_"]), (math.cos(a) * 25, math.sin(a) * 25, -58), (0, 0, i * 70)))
    ar, av = [], []
    for i in range(8):
        f = 22.5 + i * 45
        q = [relief(ECU * 1.22, 3.6, "gold", .9, .5, base_=1.2, faces=7000), relief(ECU * .84, 2.0, "egide", .8, .45, base_=1.0, rond=True, faces=5000), H.blob((0, -6.6, 1), (3.2, 2.2, 3.2), "gold", sub=3)]
        place(q[1], (0, -3.4, 0))
        pose(q, (0, 0, 0), (-10, 0, 0))
        c, s = math.sin(math.radians(f)), -math.cos(math.radians(f))
        pose(q, (c * 43, s * 43, -17), (0, 0, f))
        (av if s < 0 else ar).extend(q)
    vue(63, 34, 15, 0, (0, 0, 3))
    lumiere((1, .94, .82), 2.7, (.30, .55, 1), 8, (1, .72, .24), 9, (.085, .095, .14))
    point((0, -30, -20), (1, .66, .20), 26, 8)
    it, ir, iv = photo(t), photo(ar), photo(av)
    T = Toile()
    b, h_ = proj([(0, 0, -17)])[0], proj([(0, 0, 44)])[0]
    fond(T, (.004, .009, .020), (.016, .046, .090), (.07, .20, .34), (0, .10), 1.15, .95, 11, "nuage")
    rayons(T, h_, (1.5, .95, .28), .45, 3, 5, .9)
    e = math.sin(math.radians(15)) * 1.10
    arc(T, b, .84, 4, 176, .16, (1, .76, .28), e, 0, 4, 1.4, 1.4, .9)
    halo(T, b, .74, (1.2, .72, .14), .42, 1.8, .50)
    sujet(T, ir, (2.4, 1.6, .5), (2.4, 1.6, .5), .95, .6)
    feu(T, langues(h_ + (0, -.02), 90, 9, .34, .070, .30, 5, .25, .05), FEU, 5, .05, 1.0, 3.0, .55, .5, .95)     # le feu de guet, tout en haut
    sujet(T, it, (.9, 1.3, 2.2), (2.4, 1.6, .50), 1.45, .80, 1.3)
    halo(T, h_, .22, (2.0, 1.0, .22), .6)
    arc(T, b, .92, 184, 356, .20, (1, .76, .28), e, 0, 7, 1.6, 1.7, 1.0)
    halo(T, b + (0, -.16), .55, (1.5, .92, .20), .45, 1.8, .40)
    sujet(T, iv, (2.8, 2.0, .7), (2.8, 2.0, .7), 1.15, .90, 1.2)
    etincelles(T, 54, b, 1.2, (1, .78, .30), 6, 90, .9, .0055, .05, 2.1, .3)
    fini(T, "S12")


def main_ouverte(v, k=2.0):
    """Main droite tendue vers le haut, paume vers nous, doigts ecartes ; l'avant-bras descend."""
    v.add(box((0, 0, 3), (10.5, 4.4, 11.5), 4))
    v.add(limb([(0, 1, -7), (1, 2, -20), (1.5, 3, -36), (2, 4, -62)], [8.4, 7.0, 8.6, 11.0], 18, ((0, 1, 0), .80)), 5)
    v.add(ell((8.2, -3.0, -3.5), (5.6, 4.6, 8.0), rot(0, 18, 0)), 3.5)
    v.add(ell((-7.6, -2.4, -3), (4.6, 4.0, 8.0)), 3.5)
    for x, a, l, y in ((-9.4, -21, 23, 0), (-3.4, -7, 28, -.6), (3.2, 5, 29, -.6), (9.4, 17, 26, 0)):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        P = [(x + s * l * t, y - 6.5 * t * t, 11 + c * l * t - (1.5 if abs(x) > 8 else 0)) for t in (-.12, .22, .52, .80, 1.0)]
        v.add(limb(P, [4.0, 3.9, 3.5, 3.0, 1.9], 26), k)
        for t in (.45, .76):                                                                               # jointures
            v.add(ell((x + s * l * t, y - 6.5 * t * t + .6, 11 + c * l * t - (1.5 if abs(x) > 8 else 0)), (3.9 - t, 3.7 - t, 2.4)), 1.4)
    v.add(limb([(8, -2, -6), (15, -5, 0), (20.5, -8, 7), (24, -10.5, 14.5)], [5.2, 4.8, 3.9, 2.0], 22), 2.6)
    return v


def s13():
    """Resurrection : une main de lumiere jaillit de la tombe fendue."""
    base()
    roche("tombe", (.105, .118, .122), .22)
    roche("terre_", (.052, .048, .044))
    gemme("ame", (.004, .13, .115), (.10, .82, .66), (.90, 1, .95), 2.2, .055, .10, .7)
    v = Vol((-30, -20, -64), (32, 14, 46), .66)
    main_ouverte(v)
    v.D = (v.D + grain(v, .20, 3, 3, .45)).astype(np.float32)
    m = [v.mesh(v.D, M["ame"], 60000)]
    pose(m, (2, -14, 6), (6, 4, -8), .98)
    fente = [(4, 60), (-3, 44), (5, 30), (-4, 14), (4, -2), (-3, -18), (3, -34), (0, -60)]
    G = [(-36, -60), (-36, 20)] + [(-36 * math.cos(a), 20 + 27 * math.sin(a)) for a in np.linspace(0, PI / 2, 12)][1:]
    p = []
    for s in (1, -1):
        C_ = [(x * s, z) for x, z in G] + [(x, z) for x, z in fente if z < 47]
        v = Vol((-42, -12, -62), (42, 12, 52), .75)
        d = poly(v, C_)
        cadre = np.exp(-((d + 6.0) / 1.1) ** 2)
        D = np.maximum(d, np.abs(v.Y) - 7.5 + 1.8 * np.clip(1 + d / 2.4, 0, 1) ** 2 + 1.6 * cadre * (v.Y < 0))
        D = np.maximum(D, -(np.hypot(v.X * s + 19, v.Z - 20) - 1.0) * 0 - 99)
        D = D + grain(v, .10, 4, 6, 1.6) + np.abs(grain(v, .30, 3, 9, .9))
        q = [fini_vol(v, D, "tombe", 60000)]
        for a0 in (0, 1, 2):                                                                               # entailles, sans aucune lettre
            z = 20 - a0 * 11
            q.append(tu([(-s * 26, -7.4, z), (-s * 19, -7.8, z - 1.5), (-s * (12 - a0), -7.4, z)], [.5, 1.1, .4], 6, "ame", 10))
        pose(q, (0, 0, 60), (0, 0, 0))
        pose(q, (-s * 6.5, 6, -58), (4, -s * 11, s * 9), .93)
        p += q
    s_ = []
    r = np.random.default_rng(5)
    for i in range(30):
        a = r.uniform(0, 2 * PI)
        q = 14 + 46 * r.random() ** .7
        k = r.uniform(7, 20)
        s_.append(place(rock(140 + i, (k * 1.3, k, k * .8), 13, 3, .5, .9, .03, .06, M["terre_" if i % 3 else "tombe"]), (math.cos(a) * q, math.sin(a) * q * .7 - 14, -50 + r.normal() * 2), tuple(r.uniform(0, 360, 3))))
    s_.append(place(rock(71, (190, 130, 22), 20, 5, .6, .95, .03, .05, M["terre_"]), (0, 0, -61)))
    vue(61, 36, 8, 0, (0, 0, -3))
    lumiere((1, .97, .92), 2.8, (.20, .75, .80), 6, (.30, 1, .85), 7, (.080, .085, .105))
    point((0, 4, -30), (.15, 1, .80), 90, 6)
    point((0, -26, -34), (.15, 1, .80), 26, 6)
    im, ip = photo(m), photo(p + s_)
    T = Toile()
    c = proj([(2, -14, 20)])[0]
    b = proj([(0, 0, -42)])[0]
    fond(T, (.004, .007, .014), (.014, .030, .052), (.04, .34, .32), c, 1.1, .75, 8, "rayons")
    rayons(T, b, (.35, 1.9, 1.55), 1.3, 6, 6, 1.5)
    halo(T, c, .60, (.22, 1.3, 1.05), .75)
    L = [([b + (x * .3, .05), b + (x * .7, .55), b + (x * 1.2, 1.1), b + (x * 1.9, 1.75)], [w, w * 1.05, w * .8, .01]) for x, w in ((0, .20), (-.16, .13), (.16, .13))]
    feu(T, L, SPECTRE, 5, .11, .80, 2.4, .35, .6, .80)
    sujet(T, ip, (.4, 1.5, 1.4), (.4, 1.7, 1.5), 1.30, .55, 1.3, .6, .6)
    halo(T, b, .34, (.45, 2.1, 1.75), .70, 1.5, .9)
    sujet(T, im, (1.0, 2.8, 2.4), (1.2, 2.9, 2.5), .92, .90, 1.4)
    halo(T, proj([(2, -16, -46)])[0], .30, (.6, 2.3, 1.9), .8, 1.6, .55)                                   # la terre s'ouvre au pied du bras
    etincelles(T, 60, b, 1.7, SPECTRE, 5, 90, .5, .006, .05, 2.2)
    fini(T, "S13")


def s14():
    """Ralliement : l'etendard plante appelle les troupes."""
    base(pourpre=((.36, .010, .016), dict(cloth=1)), rougev=((.62, .020, .022), dict(cloth=1)))
    roche("terre_", (.085, .066, .062))

    def drap(u, t):
        """Le tissu, gonfle par le vent, fendu en deux pointes."""
        b = max(0, (t - .70) / .30) ** 1.2 * (abs(u) * 18 - 8)
        return (u * (22 + 2 * t) + 10 * t ** 1.6, -2.4 + 4.2 * math.sin(t * 5.2 + u * 1.7) * t ** .7 + 2.4 * math.cos(u * 5.2 + t * 2.2) * (.25 + t), 27 - 58 * t + 5 * t * t - b)
    o = [tu([(0, 0, -62), (.4, 0, 0), (0, 0, 42)], 2.4, 12, "wood", 24), tu([(-26, 0, 29.3), (0, -.6, 30.2), (26, 0, 29.3)], 2.1, 10, "wood", 14)]
    o.append(place(facettes(lathe([(.01, -9), (3.4, -7), (7.6, 2), (3.4, 12), (.01, 25)], 4, M["gold"], smooth=False)), (0, 0, 46), (0, 0, 12), (.72, .42, .66)))
    o += [H.blob((0, 0, 39), (4.2, 4.2, 2.8), "gold", sub=3), H.blob((0, 0, 30), (4.4, 4.4, 4.8), "gold", sub=3)]
    for s in (-1, 1):
        o += [H.blob((s * 26, 0, 29.3), 3.5, "gold", sub=3), tu([(s * 28, 0, 29.3), (s * 35, 0, 29.3)], [2.6, .1], 6, "gold", 6, False)]
    d = etoffe(drap, 44, 29, "pourpre", "gold", (2, 1, 2), 1.1)
    e = []                                                                                                  # embleme : un anneau, une lame dressee, deux ailerons
    f = lambda u, t, h=1.5: np.array(drap(u, t)) - (0, h + 2.2, 0)
    a = np.linspace(0, 2 * PI, 41)
    e.append(tu([f(.56 * math.cos(q), .42 + .225 * math.sin(q)) for q in a], 1.7, 8, "gold"))
    e.append(tu([f(0, t, 2.2) for t in (.10, .20, .42, .60, .78)], [.2, 3.6, 3.0, 2.2, .2], 6, "gold", 24, False))
    for s in (-1, 1):
        e.append(tu([f(s * .02, .54, 2.0), f(s * .24, .51, 2.0), f(s * .44, .39, 2.0)], [2.2, 2.0, .2], 6, "gold", 14))
        e.append(tu([f(s * .02, .63, 2.0), f(s * .18, .61, 2.0), f(s * .31, .54, 2.0)], [1.8, 1.6, .2], 6, "gold", 12))
    rb = []
    for x0, z0, L, w, ph, y0, mt in ((27, 29, 40, 4.0, 2.0, 4, -14), (0, 39, 62, 4.4, .9, 6, 10)):          # deux rubans au vent
        rb.append(etoffe(lambda u, t: (x0 + L * t ** .95, y0 * t + 5 * math.cos(t * 8 + ph + u * .5) * t ** .5, z0 + 5.5 * math.sin(t * 7.0 + ph) * t ** .6 + mt * t + u * w * (1 - .75 * t ** 2)), 44, 5, "rougev", None, (0, 0, 0), .7))
    tout = o + [d] + e + rb
    pose(tout, (0, 0, 0), (0, 0, 8), .95)
    pose(tout, (-9, 0, 0), (0, 7, 0))
    s_ = sol(31, "terre_", R=(15, 34, 58, 92), N=(6, 11, 16, 22), h=15, leve=16, creux=6)
    pose(s_, (-17, 0, -62))
    vue(60, 38, 11, 0, (0, 0, 0))
    lumiere((1, .90, .78), 3.0, (1, .22, .10), 8, (1, .50, .20), 9, (.095, .070, .085))
    point((-17, -10, -48), (1, .14, .05), 60, 7)
    im, ig = photo(tout), photo(s_)
    T = Toile()
    b = proj([(-17, 0, -54)])[0]
    c = proj([(-4, 0, 14)])[0]
    fond(T, (.006, .007, .012), (.030, .030, .046), (.34, .075, .035), c, 1.15, .80, 9, (8,))
    rayons(T, b, (2.1, .42, .14), .75, 4, 5, 1.4)
    halo(T, c, .62, (.95, .30, .12), .45)
    sujet(T, ig, (1.6, .30, .10), (1.6, .40, .12), 1.0, .4, 1.2)
    for R, k in ((1.12, 1.3), (.56, 1.7)):                                                     # l'appel court au ras du sol
        arc(T, b + (0, .07), R, 90, 450, .13, (1, .34, .10), .24, 0, int(R * 10), k, 1.3, .9)
    halo(T, b, .30, (2.4, .60, .16), .8, 1.5, .5)
    sujet(T, im, (2.6, .85, .30), (2.8, 1.3, .45), 1.35, .85, 1.2)
    etincelles(T, 64, b, 1.7, SANG, 5, 70, .55, .006, .07, 2.4)
    fini(T, "S14")


def s15():
    """Promotion : le casque d'un simple sbire grandit et recoit la couronne."""
    base()
    mk("casque", (.135, .150, .205), .34, .80, lo=.32, hi=2.2, edge=2.0, scale=.06, ao=9, bump=.3, bump_scale=.5, cavity=.9)
    mk("regard", (.70, .92, 1.0), .3, emis=2.6, lo=.8, hi=1.2, edge=0, cavity=.1, ao=3)
    gemme("saphir", (.01, .05, .34), (.08, .42, 1.0), (.80, .95, 1), 2.4, .06, .04, .5)
    v = Vol((-32, -34, -36), (32, 30, 36), .6)

    def bol(w, e=0.):
        """Le heaume : un dome sur un fut a peine evase, une arete au milieu du front."""
        w.add(ell((0, 1, 7), (21.5 - e, 24.5 - e, 24 - e)))
        w.add(limb([(0, 0, 8), (0, -.5, -10), (0, -1, -40)], [21 - e, 19.6 - e, 21.5 - e], 14, ((0, 1, 0), 1.13)), 4)
        return w
    bol(v)
    v.add(limb([(0, -20.5, 24), (0, -24.2, 8), (0, -23.4, -30)], [1.5, 2.2, 1.6], 20), 5)
    C = v.new()
    C.D = v.D.copy()
    v.D = np.maximum(v.D, -bol(v.new(), 3.2).D)
    v.D = np.maximum(v.D, -(v.Z + 26 - .12 * np.abs(v.X))).astype(np.float32)
    v.sub(limb([(0, -30, -4), (0, -30, -18), (0, -30, -34)], [2.3, 2.3, 2.5], 12), .5)                        # la fente en T
    v.sub(limb([(0, -16, -4), (0, -16, -18), (0, -16, -34)], [2.3, 2.3, 2.5], 12), .5)
    v.sub(limb([(0, -23, -4), (0, -23, -18), (0, -23, -34)], [2.3, 2.3, 2.5], 12), .5)
    for s in (1, -1):
        for y in (-27, -21, -16):
            v.sub(limb([(s * 1.0, y, -2.2), (s * 8.5, y, -.4), (s * 16.0, y + 3, 3.4)], [2.4, 4.0, 1.0], 12), .6)
    v.D = (v.D + grain(v, .16, 3, 4, .35)).astype(np.float32)
    o = [v.mesh(v.D, M["casque"], 90000), H.blob((0, 3, -4), (15.5, 15, 20), "void", sub=4)]
    for s in (1, -1):
        o.append(tu([(s * 4.0, -13.4, -2.0), (s * 8.5, -12.6, -.6), (s * 13, -9.8, 1.8)], [1.2, 3.0, .7], 8, "regard", 12))
    ligne = lambda P, r, m="gold", n=30, h=.4: o.append(tu(v.onto(C.D, spline(np.array(P, float), n), (0, -1, 0), h), r, 9, m))
    for s in (1, -1):
        ligne([(s * .2, -20, 4.2), (s * 8.5, -20, 6.4), (s * 17.0, -20, 9.0)], [2.3, 2.1, 1.1])
        for z in (-9, -15, -21):                                                                            # rivets de la joue
            o.append(H.blob(tuple(v.onto(C.D, np.array([(s * 11.5, -20, z)], float), (0, -1, 0), .3)[0]), (1.35, 1.0, 1.35), "gold", sub=3))
        o.append(tu([(s * 19, -2, 3), (s * 26, -3, 5)], [5.6, 4.6], 12, "gold", 6))                         # cornes, comme les sbires
        o.append(horn([(s * 23, -3, 4), (s * 34, -5, 9), (s * 40, -8, 22), (s * 37, -11, 36)], 4.6, .3, "bone", 26, 12))
    k = []                                                                                                  # couronne
    n = 8
    R = lambda a: np.array((math.sin(a) * 19.6, 1.5 - math.cos(a) * 22.0, 0))
    k.append(lathe([(18.6, -4), (20.0, -4.6), (20.8, -3), (20.4, 0), (20.8, 3), (20.0, 4.4), (18.6, 4)], 64, M["gold"], squash=1.12, cap=False))
    for i in range(n):
        a = i * 2 * PI / n
        p = R(a)
        g = [relief([(-8.4, -3), (-8.2, 3), (-4.6, 9), (0, 23), (4.6, 9), (8.2, 3), (8.4, -3)], 2.2, "gold", .7, .45, base_=1.3, faces=4000)]
        g.append(H.blob((0, 0, 24), 2.7, "gold", sub=3))
        g.append(place(H.blob((0, 0, 0), (3.0, 2.0, 4.2), "saphir", sub=3), (0, -3.0, 6.4)))
        k += pose(g, tuple(p + (0, 0, 2)), (-9, 0, math.degrees(a)))
    pose(k, (0, 0, 17.5), (6, 0, 0), 1.04)
    o += k
    pose(o, (0, 0, -5), (0, 0, -22), 1.0)
    pose(o, (0, 0, -3), (5, 0, 0), 1.14)
    vue(55, 34)
    lumiere((1, .95, .84), 2.8, (.35, .55, 1), 9, (1, .74, .26), 9, (.10, .10, .13))
    im = photo(o)
    T = Toile()
    c = proj([(0, 0, 6)])[0]
    fond(T, (.006, .007, .018), (.022, .028, .070), (.30, .19, .07), c, 1.15, .75, 6, "rayons")
    rayons(T, c, (2.2, 1.35, .32), .75, 7, 6, 1.4)
    for q, a in ((1.62, .45), (1.30, .85)):                                                                # il grandit : ses silhouettes d'or s'ouvrent derriere lui
        g = transforme(im, q, c[0] * (1 - q), c[1] * (1 - q) + .02)
        l = np.clip(flou(flou(flou(g.a, 15), 15), 15), 0, 1)
        T.ajoute(sstep(.36, .46, l) * (.30 + .70 * sstep(.95, .40, l)) * .42 * a, (1.7, .98, .20))          # plus vive sur son bord
    h_ = proj([(1, 0, 26)])[0]
    halo(T, h_, .56, (1.7, 1.05, .22), .55)
    sujet(T, im, (1.2, 1.7, 2.8), (3.0, 2.0, .60), 1.15, .90, 1.3)
    for s in (1, -1):                                                                                       # deux yeux clairs au fond de la fente
        w = proj([place_pts(np.array([(s * 8.0, -14.5, -.8)]), ((0, 0, -5), (0, 0, -22), 1.0), ((0, 0, -3), (5, 0, 0), 1.14))[0]])[0]
        halo(T, w, .060, (1.3, 2.3, 3.0), 1.1, 1.5, .62)
        halo(T, w, .15, (.30, .80, 1.8), .55, 1.8, .7)
    r = np.random.default_rng(4)
    for i in range(12):                                                                                     # la montee
        x = r.uniform(-.95, .95)
        if abs(x) < .50:
            x = math.copysign(.52 + .4 * r.random(), x)
        y, l = r.uniform(-.95, .1), r.uniform(.35, .8)
        q, t, _ = trait([(x, y), (x, y + l * .5), (x, y + l)], [.002, .013, .003], 8)
        T.ajoute(np.clip(q, 0, 1) * (.3 + .7 * t) * .9, (1.9, 1.2, .34))
    etincelles(T, 54, (0, -.3), 1.4, (1, .78, .30), 6, 90, .8, .0058, .06, 2.2)
    fini(T, "S15")


def s16():
    """Sursaut : le poing se serre, l'eclair court dans les veines."""
    base()
    mk("main_skin", (.105, .050, .085), .50, lo=.34, hi=2.2, edge=.8, scale=.08, ao=9, bump=.5, bump_scale=.9, cavity=.95)
    mk("bandage", (.085, .060, .085), .85, lo=.40, hi=2.3, edge=1.4, scale=.10, ao=6, bump=.8, bump_scale=.9, cavity=.95, streak=(1, 1, .3))
    gemme("veine", (.16, .015, .55), (.58, .12, 1.0), (.92, .60, 1), 2.6, .08, .10, .4)
    v = Vol((-38, -36, -70), (40, 28, 38), .68)
    v.add(box((0, 3, 2), (20.5, 9, 17.5), 7))
    v.add(limb([(0, 4, -10), (0, 4, -28), (1, 5, -46), (2, 6, -74)], [14.5, 11.6, 14.2, 18.0], 20, ((0, 1, 0), .84)), 6)
    v.add(ell((12.5, -5, -13), (9.5, 8, 10.5)), 4)
    v.add(ell((-12.5, -4, -12), (8.5, 7, 10.5)), 4)
    for i, (z0, e) in enumerate(((18.5, .94), (22, 1.0), (22.5, 1.0), (20, .96))):
        x = -16.6 + 10.9 * i
        v.add(limb([(x, 7, z0 - 2), (x, -6, z0 + 3), (x, -16, z0 - 3), (x, -18, z0 - 13), (x, -10, z0 - 20)], [6.1 * e, 6.5 * e, 6.2 * e, 5.6 * e, 4.8 * e], 26), 1.0)
        v.add(ell((x, -5.5, z0 + 5), (5.4 * e, 5.6, 4.2)), 2.0)                                              # jointure saillante
    v.add(limb([(23, 2, -12), (26, -10, -8), (18.5, -21.5, -3.5), (6, -25, -2.5), (-4, -23, -2)], [8.0, 7.2, 6.6, 6.0, 4.4], 26), 1.6)
    for x in (-5, 1.5, 7):                                                                                  # tendons du poignet
        v.add(limb([(x * .8, -6, -18), (x, -7.2, -30), (x * 1.3, -8.4, -46)], [1.0, 2.0, 1.6], 12), 3)
    v.D = (v.D + grain(v, .13, 3, 3, .8) + np.abs(grain(v, .40, 3, 6, .35))).astype(np.float32)
    o = [v.mesh(v.D, M["main_skin"], 110000)]
    V_ = [[(3, -66), (-3, -52), (2, -40), (-4, -28), (-1, -17), (-6, -9)], [(-3, -52), (-10, -44), (-9, -32), (-13, -20), (-12, -8)], [(2, -40), (9, -33), (8, -22), (13, -13), (22, -9)], [(12, -66), (9, -54), (13, -44), (9, -33)],
          [(-13, -20), (-19, -10), (-19, 2)], [(22, -9), (15, -3), (5, -2.5)]]
    for q in V_:
        P = spline(np.array([(x, 0, z) for x, z in q], float), 8 * len(q))
        o.append(tu(v.onto(v.D, P, (0, -1, 0), .15), [.7, 1.15, 1.0, .8, .25], 7, "veine"))
    for i in range(6):                                                                                      # bandes de toile au poignet
        z = -47 - i * 5.0
        a = np.linspace(0, 2 * PI, 49)
        e = float(np.interp(z, [-74, -46], [18.6, 15.0]))
        if i != 2:
            o.append(tu(np.stack([1.4 + np.cos(a) * e * 1.02, 5.4 + np.sin(a) * e * .90, z + np.cos(a + i * 2.1) * 2.2 + .5 * np.sin(a * 5 + i)], 1), 2.7, 8, "bandage"))
    pose(o, (0, 0, 9), (0, 0, 14), .98)
    pose(o, (-2, 0, 2), (6, 10, 0))
    vue(55, 36, -4)
    lumiere((.98, .94, 1), 2.8, (.60, .20, 1), 9, (.85, .40, 1), 9, (.085, .070, .13))
    point((-34, -30, 24), (.62, .22, 1), 7, 5)
    im = photo(o)
    T = Toile()
    c = proj([(0, 0, 18)])[0]
    fond(T, (.008, .004, .016), (.046, .018, .085), (.36, .09, .62), c, 1.1, .85, 12, "spirale", 1.4)
    rayons(T, c, (1.4, .50, 2.6), 1.0, 5, 6, 1.2)
    halo(T, c, .62, (.75, .22, 1.7), .6)
    m = np.clip(sstep(.20, .62, np.hypot(X - c[0], (Y - c[1]) * .8)) * sstep(1.25, .75, np.hypot(X - c[0], (Y - c[1]) * .8)), 0, 1) * (.55 + .45 * sstep(-.6, .7, Y))
    fumee(T, m, (.022, .010, .042), (.34, .20, .56), 5, 1.7, (-.4, 1), .60, .7)                            # vapeur
    g = np.random.default_rng(6)
    for i, a in enumerate((28, 62, 100, 138, 172, -18, 205)):
        a = math.radians(a + g.normal() * 5)
        u = np.array((math.cos(a), math.sin(a)))
        foudre(T, c + u * .36, c + u * 1.35, (.72, .28, 1.0), .0085, 40 + i, 2, .15, .75, (1, .90, 1))
    sujet(T, im, (1.5, .6, 2.9), (2.0, 1.0, 3.0), 1.30, .95, 1.3, .65, .65)
    q = [tuple(proj([p])[0]) for p in ((-22, -20, 30), (24, -20, 26), (-20, -20, 0), (28, -24, -6), (0, -20, -30))]
    for i, (a, b, w) in enumerate(((q[0], q[1], .009), (q[4], q[3], .006))):    # l'eclair ceint le poing
        foudre(T, a, b, (.75, .32, 1.0), w, 60 + i, 1, .19, .95, (1, .92, 1))
    halo(T, q[1], .13, (1.6, 1.0, 2.9), .9, 1.5)
    halo(T, q[0], .10, (1.5, .9, 2.8), .8, 1.5)
    m = sstep(-.42, -.95, Y + .14 * bruit(X * 2, Y * 2, 3, 8)) * .8
    fumee(T, m, (.022, .010, .042), (.34, .20, .56), 9, 1.9, (-.3, 1), .55, .7)
    etincelles(T, 60, c, 1.3, VIOLA, 5, None, .5, .006, .08, 2.3, .4)
    fini(T, "S16")


def s17():
    """Fortification : la muraille chauffe a coeur, sa cle de voute tient tout."""
    base()
    roche("mur_", (.115, .102, .100))
    gemme("chaud", (.50, .040, .002), (1.0, .27, .016), (1, .78, .26), 3.0, .05, .3, .9)
    v = Vol((-70, -24, -66), (70, 20, 66), .85)
    x, z = v.X, v.Z
    zs, r0, r1 = -16.0, 23.0, 41.0
    q, a = np.hypot(x, z - zs), np.degrees(np.arctan2(z - zs, x))
    voute = (z > zs) & (q > r0) & (q < r1)
    pied = (z <= zs) & (np.abs(x) > r0) & (np.abs(x) < r1)
    creux = ((z > zs) & (q <= r0)) | ((z <= zs) & (np.abs(x) <= r0))
    J, B_, K = np.full(q.shape, 9.), np.zeros(q.shape), np.zeros(q.shape)

    def lits(m, h, w, dec, e, y, k0):
        """Assises de pierres : h hauteur, w largeur, decalees d'un rang sur l'autre."""
        rg = np.floor((z + 200) / h)
        u = (x + 200) / w + dec * (rg % 2) + .13 * np.sin(rg * 2.3)
        d = np.minimum((.5 - np.abs(((z + 200) / h) % 1 - .5)) * h, (.5 - np.abs(u % 1 - .5)) * w)
        J[m], B_[m], K[m] = np.minimum(d, e)[m], y, (k0 + rg * 17.0 + np.floor(u) * 5.3)[m]
    bord = np.where(z > zs, np.abs(q - r1), np.abs(np.abs(x) - r1))
    lits(np.ones(q.shape, bool), 14.5, 25.0, .5, bord, 0, 3)
    lits(creux, 9.5, 15.5, .5, np.where(z > zs, r0 - q, r0 - np.abs(x)), 5.0, 71)
    t = a / 20.0
    J[voute] = np.minimum(np.minimum(q - r0, r1 - q), (.5 - np.abs(t % 1 - .5)) * 20 * PI / 180 * q)[voute]
    B_[voute], K[voute] = -5.0, (300 + np.floor(t) * 7.7)[voute]
    rg = np.floor((z - zs) / 14.0)
    J[pied] = np.minimum(np.minimum(np.abs(x) - r0, r1 - np.abs(x)), (.5 - np.abs(((z - zs) / 14.0) % 1 - .5)) * 14)[pied]
    B_[pied], K[pied] = -5.0, (400 + rg * 3.3 + 50 * (x > 0))[pied]
    f = lambda s: np.modf(np.abs(np.sin(K * 12.9898 + s) * 4375.85))[0]
    face = B_ - 3.6 * np.sqrt(np.clip(1 - (1 - np.clip(J / 4.6, 0, 1)) ** 2, 0, 1)) + 7.5 * np.clip(1 - J / 1.25, 0, 1) - 2.4 * (f(0) - .5) + (f(1) - .5) * .10 * (x % 13 - 6) + (f(2) - .5) * .12 * (z % 11 - 5)
    n = grain(v, .075, 4, 5, 2.4) + np.abs(grain(v, .24, 3, 9, 1.5)) + 2.2 * np.clip(grain(v, .06, 3, 12, 1.0, ridged=True) - .70, 0, 1) * 4
    D = (face - v.Y) * .72 + n * .8
    o = [fini_vol(v, D, "mur_", 190000), fini_vol(v, B_ + 1.6 - v.Y, "chaud", 9000)]
    C_ = [(-14.0, 50), (14.0, 50), (11.2, 36), (7.6, 17), (-7.6, 17), (-11.2, 36)]                          # la cle
    c = [relief([(p, w + zs) for p, w in C_][::-1], 6.0, "mur_", 1.2, .6, base_=4.0, faces=30000, bosse=.7)]
    c.append(tu([(p * .72, -10.3, zs + 34 + (w - 34) * .74) for p, w in C_ + C_[:1]], 1.0, 7, "chaud"))
    c.append(place(facettes(lathe([(.01, -9), (6.4, 0), (.01, 11)], 4, M["chaud"], smooth=False)), (0, -9.6, zs + 35), (0, 0, 0), (1, .62, 1)))
    pose(c, (0, -5, 0))
    vue(52, 36, 5, -14, (0, 0, 2))
    lumiere((1, .92, .82), 2.6, (1, .36, .08), 7, (.45, .60, 1), 7, (.080, .078, .105))
    k_ = np.array((0, -17, zs + 35))
    point(tuple(k_ + (0, -16, 0)), (1, .34, .05), 26, 5)
    im, ic = photo(o), photo(c)
    T = Toile()
    p = proj([k_])[0]
    fond(T, (.010, .005, .006), (.06, .020, .012), (.6, .12, .010), p, 1.0, .9, 4, "nuage")
    sujet(T, im, None, None, 1.30, 0, 1.4)
    chaud = np.clip((im.C[..., 0] - im.C[..., 2] * 2.0) * .9 - .35, 0, 1) * im.a                              # la chaleur deborde des joints
    T.ajoute(flou(chaud.astype(np.float32), 5) * .55, (1.6, .34, .03))
    T.ajoute(flou(chaud.astype(np.float32), 18) * .60, (1.3, .22, .02))
    T.assombrit(.62 * sstep(.55, 1.35, np.hypot(X - p[0] * .6, (Y - p[1] * .5) * .95)))
    halo(T, p, .70, (1.0, .24, .025), .45)
    sujet(T, ic, (2.6, .90, .16), (2.8, 1.1, .22), 1.40, .95, 1.4)
    halo(T, p, .22, (2.2, .70, .08), .55, 1.6)
    halo(T, p, .075, (3, 2.3, 1.1), 1.1, 1.7)
    etincelles(T, 60, (p[0], -.3), 1.4, FEU, 5, 90, .8, .0058, .06, 2.3)
    fini(T, "S17", vig=.55)


def visage_(v):
    """Tete encapuchonnee, sculptee a la main : le ruban fera le reste."""
    v.add(ell((0, 3, 10), (15.5, 18, 17)))
    v.add(ell((0, -4.5, -2), (12.4, 12, 16)), 6)
    v.add(ell((0, -6.5, -14), (9.4, 8.6, 8)), 5)
    v.add(ell((0, -13.4, -19.5), (4.2, 3.4, 3.4)), 3.5)
    v.add(mir(ell((8.6, -10.8, -2), (4.4, 4.0, 3.2), rot(0, 20, 0))), 3)
    v.add(mir(limb([(1.8, -16.8, 7.4), (6.8, -16.2, 9.2), (12.4, -11.0, 6.4)], [1.8, 2.2, 1.3], 12)), 2.4)
    v.add(limb([(0, -15.5, 6), (0, -19.0, -.5), (0, -21.2, -5.0)], [1.7, 2.2, 2.7], 12), 1.8)
    v.add(mir(ell((2.7, -17.4, -5.6), (2.0, 2.3, 1.7))), 1.2)
    v.sub(mir(ell((6.4, -18.4, 2.0), (4.9, 5.2, 3.9), rot(0, -6, 0))), 1.4)
    v.add(limb([(0, 4, -16), (0, 6, -46)], [9.4, 11.0], 6), 4)
    return v


def rayonne(v, D, th, z, ax=(0, 0), R=36.):
    """Rayon de la surface D vue de l'axe vertical, a l'angle th (0 : devant) et a la hauteur z."""
    t = np.arange(R, 2, -v.h * .6)
    u = np.array((math.sin(th), -math.cos(th), 0))
    d = v.at(D, np.array((ax[0], ax[1], z)) + u * t[:, None])
    k = int(np.argmax(d < 0))
    return t[k] if d[k] < 0 else 2.


def s18():
    """Etouffement : un ruban d'ombre verte scelle la bouche."""
    base(blanc=((.62, .64, .58), dict(rough=.25)))
    mk("capuche", (.016, .024, .026), .85, lo=.35, hi=2.6, edge=1.2, scale=.06, ao=10, bump=.5, bump_scale=.7, cavity=.9)
    mk("face_skin", (.360, .250, .195), .50, lo=.40, hi=1.8, edge=.6, scale=.07, ao=8, bump=.35, bump_scale=.8, cavity=.95)
    mk("ruban_", (.016, .115, .058), .55, lo=.35, hi=2.6, edge=1.3, scale=.07, ao=6, bump=.5, bump_scale=.6, cavity=.9, streak=(.4, .4, 1))
    gemme("vert_", (.004, .16, .06), (.10, 1.0, .40), (.80, 1, .85), 2.6, .08, .1, .4)
    v = Vol((-27, -31, -46), (27, 27, 32), .56)
    visage_(v)
    v.D = (v.D + grain(v, .16, 3, 4, .35)).astype(np.float32)
    o = [v.mesh(v.D, M["face_skin"], 90000)]
    for s in (1, -1):                                                                                       # les yeux ecarquilles
        o.append(H.blob((s * 6.4, -11.9, 2.0), (4.0, 3.9, 3.6), "blanc", sub=4))
        o.append(H.blob((s * 6.1, -15.2, 1.9), (1.75, .8, 1.75), "vert_", sub=3))
        o.append(H.blob((s * 6.1, -15.9, 1.9), (.75, .5, .75), "void", sub=2))
    W = v.new()
    W.D = v.D.copy()
    W.sub(ell((0, -20.5, -12.0), (5.0, 5.2, 3.6)), 2.0)                                                       # la bouche ouverte creuse l'etoffe
    lar = 9
    bandes = []
    for zc, pente, w, e in ((-12.6, 9, 5.0, 1.1), (-10.0, -13, 4.2, 2.0), (-14.2, -2, 3.4, 2.8)):
        th = np.radians(np.linspace(-104, 104, 61))
        G = np.zeros((lar, 61, 3))
        for i in range(lar):
            y = i / (lar - 1) * 2 - 1
            zz = zc + math.tan(math.radians(pente)) * np.sin(th) * 15 + y * w * (.82 + .18 * np.cos(th * 2))
            r = np.array([rayonne(v, W.D, a, b) for a, b in zip(th, zz)])
            r = np.convolve(np.r_[[r[0]] * 2, r, [r[-1]] * 2], [.1, .2, .4, .2, .1], "valid") + e + .35 * math.cos(y * 7) + .4 * np.sin(th * 9 + y * 3 + zc)
            G[lar - 1 - i] = np.stack([np.sin(th) * r, -np.cos(th) * r, zz], 1)
        bandes.append(cloth(G, "ruban_", None, (0, 0, 0), False, .8))
        for i in (0, lar - 1):
            bandes.append(tu(G[i], .55, 6, "vert_"))
    o += bandes
    h = Vol((-46, -34, -66), (46, 40, 50), .85)                                                             # le capuchon : une coque epaisse, ouverte sur le visage
    h.add(ell((0, 5, 7), (24, 25, 29)))
    h.add(ell((0, 14, 26), (13, 17, 14)), 9)
    h.add(limb([(0, 6, -8), (0, 5, -28), (0, 6, -70)], [20, 26, 44], 14, ((0, 1, 0), .85)), 9)
    h.sub(ell((0, -13, -1), (15.4, 24, 23.5)), 3)
    a = np.arctan2(h.X, -(h.Y - 5))
    h.D = (h.D + .9 * np.sin(a * 9 + h.Z * .10 + 1.5 * np.sin(h.Z * .07)) * sstep(20, -20, h.Z) + .6 * np.sin(h.Z * .42 + np.abs(a) * 3) + grain(h, .08, 3, 8, 1.2)).astype(np.float32)
    o.append(h.mesh(h.D, M["capuche"], 60000))
    q = []
    for x0, s, L, dz, ph, w in ((13, 1, 44, 20, .3, 4.6), (13, 1, 42, -12, 1.8, 3.8), (-13, -1, 42, 15, 1.2, 4.4), (-13, -1, 44, -16, 2.6, 3.6)):    # les bouts flottent
        G = [[(x0 + s * L * t, -17 - 14 * math.sin(t * 2.4) + 3 * math.cos(t * 8 + ph), -12 + dz * t ** 1.3 + 5 * math.sin(t * 7 + ph) * t ** .6 + u * w * (1 - .8 * t ** 2)) for t in np.linspace(0, 1, 40)] for u in np.linspace(1, -1, 5)]
        q.append(cloth(G, "ruban_", None, (0, 0, 0), False, .7))
        q += [tu(np.array(G[i]), np.linspace(.6, .15, 40), 6, "vert_") for i in (0, 4)]
    tout = o + q
    pose(tout, (0, 0, 6), (0, 0, 17), 1.62)
    pose(tout, (0, 0, 0), (3, -4, 0))
    vue(52, 34)
    lumiere((1, .96, .90), 3.0, (.10, 1, .42), 9, (.25, 1, .55), 9, (.075, .085, .090))
    point((4, -56, -22), (.10, 1, .40), 6, 5)
    im, iq = photo(o), photo(q)
    T = Toile()
    c = proj([(-6, -30, -16)])[0]
    fond(T, (.003, .009, .008), (.012, .042, .034), (.035, .33, .16), (0, 0), 1.15, .9, 10, "spirale", 1.7)
    r = np.random.default_rng(5)
    L = []
    for i in range(18):                                                                                     # l'ombre s'enroule autour de la tete
        a = math.radians(i * 20 + r.normal() * 6)
        n, t = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        l = r.uniform(.30, .55)
        L.append(([n * .70, n * (.70 + l * .4) + t * l * .30, n * (.70 + l * .75) + t * l * .85, n * (.68 + l * .8) + t * l * 1.5], [.11, .12, .06, .005]))
    feu(T, L, OMBRE, 4, .08, .95, 2.6, .45, .5, .85)
    halo(T, (0, 0), .75, (.10, .75, .34), .60)
    sujet(T, im, (.45, 2.0, .95), (.6, 2.4, 1.1), 1.35, .85, 1.3, .7, .7)
    sujet(T, iq, (.5, 2.2, 1.0), (.5, 2.2, 1.0), 1.25, .7, 1.2, .8, .8)
    halo(T, c, .42, (.14, 1.0, .42), .32, 1.8, .45)
    for s in (1, -1):
        e = proj([place_pts(place_pts(np.array([(s * 6.2, -15.5, 2.0)]), ((0, 0, 6), (0, 0, 17), 1.62)), ((0, 0, 0), (3, -4, 0), 1.0))[0]])[0]
        halo(T, e, .075, (.5, 2.2, 1.0), .45, 1.6)
    etincelles(T, 44, c, 1.2, OMBRE, 6, None, .6, .0055, .05, 2.2, .35)
    fini(T, "S18")


def s19():
    """Retour arriere : le sable remonte l'anneau de verre, le marcheur revient sur ses pas."""
    base()
    mk("sable_", (.62, .36, .115), .85, lo=.40, hi=1.9, edge=.5, scale=.22, ao=7, bump=1.6, bump_scale=1.6, cavity=.8, emis=.10)
    mk("ombre_", (.040, .030, .038), .65, lo=.40, hi=2.2, edge=1.2, scale=.05, ao=9, cavity=.9)
    gemme("ambre", (.30, .085, .006), (1.0, .50, .07), (1, .93, .60), 1.8, .06, .05, .6)
    verre("verre_", (.92, .97, 1), 1.0)
    R = 38.5
    a = np.radians(np.linspace(150, 428, 140))                                                              # sens inverse des aiguilles : on remonte le temps
    P = np.stack([np.cos(a) * R, 0 * a, np.sin(a) * R], 1)
    t = np.linspace(0, 1, 140)
    g = tu(P, 5.0 * np.interp(t, [0, .10, .5, 1], [.12, .45, .80, 1.0]) * (1 + .05 * np.sin(t * 60)), 18, "sable_")
    Q = getV(g)
    setV(g, Q + getN(g) * (fbm(Q * .30, 4, 3) * 1.8)[:, None])
    fl = [g, tu(P, 8.2 * np.interp(t, [0, .06, 1], [.55, .95, 1.0]), 24, "verre_")]
    for u in (.045, .33, .66, .965):                                                                        # colliers d'or
        i = int(u * 139)
        w = P[min(i + 1, 139)] - P[max(i - 1, 0)]
        w /= np.linalg.norm(w)
        fl.append(tu([P[i] - w * 2.4, P[i] - w * 1.4, P[i] + w * 1.4, P[i] + w * 2.4], [8.6, 9.6, 9.6, 8.6], 20, "gold"))
    p, w = P[-1], np.array((-math.sin(math.radians(456)), 0, math.cos(math.radians(456))))                                          # la pointe : un prisme d'ambre
    n = np.array((-w[2], 0, w[0]))
    b = p + w * 1.0
    F = [b + n * 16, b + w * 27 + n * 2.5, b - n * 16, b + w * 5]
    f = relief([(q[0], q[2]) for q in F], 7.5, "ambre", .9, .5, base_=2.0, faces=20000)
    fl.append(facettes(f))
    c_ = [(q[0], -2.0, q[2]) for q in F + F[:1]]
    fl += [tu([u, v_], 1.5, 8, "gold", 6) for u, v_ in zip(c_, c_[1:])]
    pose(fl, (0, 0, -3), (0, 0, 0), .98)
    pose(fl, (0, 0, 0), (10, 0, -12))
    v = Vol((-32, -18, -50), (34, 18, 42), .7)                                                              # le marcheur, de profil, vers la gauche
    corps(v, [([(-2, 0, 18), (-1, 0, 9), (1, 0, 0), (1, 0, -4)], [8.0, 7.8, 6.4, 6.8]),
              ([(-2, 0, 19), (-4, 0, 27)], [4.0, 3.4]),
              ([(0, -3, -4), (-9, -6, -15), (-11, -6, -27), (-15, -6, -39), (-22, -7, -42)], [7.2, 6.0, 4.6, 3.4, 1.0]),
              ([(2, 4, -4), (7, 6, -17), (15, 6, -27), (24, 6, -36), (20, 6, -42)], [7.0, 5.8, 4.4, 3.2, 1.0]),
              ([(-1, -8, 16), (7, -12, 6), (3, -13, -4), (-2, -13, -9)], [4.8, 4.0, 3.2, 1.0]),
              ([(-3, 8, 16), (-12, 11, 8), (-20, 11, 12), (-26, 11, 17)], [4.8, 4.0, 3.2, .9])], 2.4)
    v.add(ell((-5, 0, 30), (6.8, 6.2, 8.0), rot(0, -10, 0)), 1.6)
    v.add(limb([(1, 0, 17), (9, 0, 2), (15, 0, -14), (22, 0, -24)], [7.0, 7.0, 5.0, .6], 20, ((0, 1, 0), 1.3)), 3)   # manteau que le vent ramene
    m = [v.mesh(v.D, M["ombre_"], 50000)]
    pose(m, (-1, 0, -4), (0, 0, 0), .62)
    vue(56, 34)
    lumiere((1, .94, .82), 2.8, (.40, .75, 1), 9, (1, .70, .25), 9, (.090, .095, .115))
    im, ih = photo(fl), photo(m)
    T = Toile()
    fond(T, (.003, .010, .018), (.014, .058, .086), (.06, .30, .36), (0, 0), 1.2, .70, 6, "spirale", 2.4)
    halo(T, (0, -.05), .50, (.55, 1.25, 1.35), .85, 2.2)
    for i, (d, k) in enumerate(((.52, .45), (.36, .65), (.19, .85))):                                       # ses pas d'avant, en sable
        g = transforme(ih, 1.0, d, 0)
        g.a = np.clip(g.a * (.45 + 1.1 * bruit(X * 14, Y * 5, 3, 5 + i) + .35), 0, 1) * k
        g.C = np.broadcast_to(np.array((.95, .52, .15), np.float32), g.C.shape) * (.55 + .7 * np.clip(g.N[..., 0] * -.5 + g.N[..., 1] * .5 + .3, 0, 1))[..., None]
        sujet(T, g, None, None, 1.0, 0, 1.0)
    sujet(T, ih, (1.8, 2.0, 2.2), (2.8, 1.9, .70), .85, .55, 1.1, 1.3, 1.3)
    sujet(T, im, (1.2, 1.9, 2.8), (2.8, 1.9, .60), 1.30, .75, 1.2)
    p0 = proj([place_pts(place_pts(P[:1], ((0, 0, -3), (0, 0, 0), .98)), ((0, 0, 0), (10, 0, -12), 1.0))[0]])[0]
    r = np.random.default_rng(7)
    for i in range(150):                                                                                    # l'anneau se defait en grains a sa queue
        s = r.random() ** 1.4
        q = math.radians(152 - 30 * s)
        d = R / 56 * .98 + r.normal() * (.02 + .10 * s)
        halo(T, (math.cos(q) * d, math.sin(q) * d - .05), r.uniform(.006, .017) * (1.2 - .6 * s), (2.2, 1.3, .42), 1.3 * (1 - .6 * s), 2.2)
    e = proj([place_pts(place_pts(np.array([b + w * 12]), ((0, 0, -3), (0, 0, 0), .98)), ((0, 0, 0), (10, 0, -12), 1.0))[0]])[0]
    halo(T, e, .24, (1.9, 1.15, .28), .55)
    arc(T, (0, -.05), .92, 200, 420, .07, (1, .76, .34), 1.0, 0, 5, .7, .8, .45)
    etincelles(T, 54, (0, -.05), 1.15, SABLE, 5, None, .5, .0058, .04, 2.0, .3)
    fini(T, "S19")


SORTS = {"S%d" % i: f for i, f in zip(range(9, 20), (s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19))}


def planche():
    """Les onze nouveaux, puis des temoins deja en jeu ; a 256, 66 et 40 pixels."""
    N = list(SORTS) + ["S1", "S4", "S7"]
    reset()
    P = I.PREVIEW
    I.bande_(N, "sorts2", 5)
    os.replace(os.path.join(P, "icones_sorts2.png"), os.path.join(P, "planche_sorts2.png"))


if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            planche()
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
