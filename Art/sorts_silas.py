"""Icones des sorts de Silas (p19) : P Pas de repos, 0 Pas de cote, 1 Carreaux d'argent, 2 Refus, 3 Heure du crepuscule.

Lancer : pool.ps1 -Max 2 'sorts_silas:P 0 1 2 3'      puis 'sorts_silas:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_silas as C_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
LUNE = [(0, (.004, .010, .030)), (.28, (.030, .085, .26)), (.55, (.20, .46, 1.05)), (.82, (1.05, 1.6, 2.4)), (1, (2.4, 2.7, 3.0))]
BLEU, PALE = (.42, .66, 1.0), (.80, .92, 1.0)


def atelier_():
    C_.AT.MOTIFS.clear()                                                            # les images d'avant sont parties avec la scene
    base()
    C_.matieres_()
    mk("argent2", (.40, .44, .53), .24, 1.0, lo=.26, hi=2.1, edge=2.0, scale=.05, ao=9, bump=.10, bump_scale=.4, cavity=.9)
    mk("nuit_", (.012, .013, .022), .75, .0, lo=.45, hi=2.2, edge=1.5, scale=.07, ao=9, bump=.15, cavity=.8)
    mk("ombre", (.020, .024, .040), .55, .2, lo=.35, hi=2.4, edge=1.8, scale=.06, ao=9, bump=.2, cavity=.9)


def filets(T, L, coul, k=1.0, w=.012):
    """Traits de vitesse horizontaux : (y, x0, x1)."""
    for y, x0, x1 in L:
        q, _, _ = trait([(x0, y), ((x0 + x1) / 2, y + .015), (x1, y + .01)], [.002, w, .003], 12)
        T.ajoute(np.clip(q, 0, 1) * k, coul)


def carreau_(l=92, r=2.5, s=1.0):
    """Carreau d'argent, pointe a trois ailes vers +Z, empennage bleu."""
    o = [tu([(0, 0, -l / 2), (0, 0, l * .30)], r, 10, "ombre", 8), tu([(0, 0, l * .24), (0, 0, l * .33)], [r * 1.9, r * 1.5], 10, "argent2")]
    for i in range(3):
        a = i * 2 * PI / 3 + PI / 2
        d = np.array((math.cos(a), math.sin(a), 0))
        n = np.array((-math.sin(a), math.cos(a), 0))
        o += C_.tranche([d * 1.0 + (0, 0, l * .26), d * 1.0 + (0, 0, l * .36), (0, 0, l * .56)], [(0, 1.0), (.34, 9.0), (1, 0)], [(0, 1.0), (.34, 2.0), (1, 0)], [(0, 1.3), (1, .1)], [(-1, .3, "argent2"), (.2, 1, "argent2"), (.62, .8, "tranchant"), (1, .05, None)], 18, nrm=n)
        o += C_.tranche([d * 1.0 + (0, 0, -l * .50), d * 1.0 + (0, 0, -l * .36), d * 1.0 + (0, 0, -l * .22)], [(0, 7.5), (.4, 7.0), (1, 0)], .4, .45, [(-1, .5, "bleu"), (.72, 1, "argent2"), (1, .4, None)], 12, nrm=n)
    for z in (-.50, -.20, .02):
        o.append(tu([(0, 0, l * z - 1.4), (0, 0, l * z + 1.4)], r * 1.5, 10, "argent2"))
    o.append(tu([(0, 0, l * .30), (0, 0, l * .44), (0, 0, l * .60)], [r * .9, r * 1.1, .1], 10, "lune_b", 12))
    return pose(o, (0, 0, 0), (0, 0, 0), s)


def pP():
    """Pas de repos : sous le chapeau, deux yeux pales qui foncent vers la proie."""
    atelier_()
    o = pose(C_.haut_de_forme(), (0, .2, -176.6))
    o.append(H.blob((0, 0, -8.0), (8.3, 9.3, 10.0), "nuit_", sub=5))
    v = Vol((-14, -16, -30), (14, 16, 0), .4)                                      # foulard tendu sur le nez, plis obliques
    q = np.hypot(v.X * 1.02, (v.Y + .3) * .94)
    a_ = np.arctan2(v.X, -v.Y)
    pl = .75 * np.abs(np.sin(v.Z * .36 + .95 * a_ + .55 * np.sin(a_ * 1.7 + v.Z * .22))) ** .55
    D = np.maximum(q - 9.3 - pl + .035 * np.clip(-v.Z - 13, 0, 20) ** 1.5, np.maximum(v.Z + 9.6 + .10 * np.abs(v.X) - 2.0 * np.exp(-(v.X / 2.8) ** 2), -v.Z - 21))
    o.append(v.mesh(D.astype(np.float32), M["nuit_"], 14000))
    A = np.linspace(0, 2 * PI, 60)
    for z, r, e, t in ((-26.0, 11.0, 3.4, 1.6), (-21.6, 9.8, 3.1, -1.4)):
        o.append(tu(np.stack([np.sin(A) * (r + .5 * np.sin(A * 4)), .4 - np.cos(A) * (r + .5 * np.sin(A * 3 + 1)), z + t * np.cos(A) + .5 * np.sin(A * 5)], 1), e * (1 + .16 * np.sin(A * 7 + z)), 12, "nuit_"))
    o.append(pose([C_.col_montant(148.5, 169.5, 13.5, 20.0, "manche", "argent2", 1.05, 1.95, h=lambda u: 4.6 * np.sin(PI * u), doublure="doublure", evase=1.6, bord=1.0)], (0, .2, -176.6))[0])     # col dresse
    for s in (1, -1):
        o.append(C_.ruban([(s * 5, -13, -30), (s * 13, -12, -29), (s * 24, -4, -31), (s * 34, 6, -36)], 9, "manche", "argent2", (0, -.5, 1), "cape", 0, .8, .8, 20, [.8, 1, 1.05, 1.0]))
    for s in (1, -1):                                                              # regard en biais, dur
        o.append(tu([(s * 1.9, -9.6, -5.7), (s * 3.9, -9.2, -5.0), (s * 6.4, -7.2, -3.7)], [.5, 1.45, .2], 10, "lune_c", 16))
        o.append(tu([(s * 1.5, -10.0, -4.0), (s * 4.0, -9.7, -3.2), (s * 7.0, -7.2, -1.6)], [.7, 1.0, .4], 8, "ombre", 12))
    for (x, z, l, w) in ((4, -18, 58, 6.0), (6, -24, 46, 4.6)):                    # l'echarpe claque derriere
        o.append(C_.ruban([(x, 6, z), (x + l * .28, 9, z + 4), (x + l * .58, 10, z - 3), (x + l * .82, 9, z + 5), (x + l, 8, z + 1)], w, "echarpe", "bleu", (0, .25, 1), "cape", 0, .5, .9, 40, [.6, .9, 1.1, 1.2, 1.0], vrille=[0, .3, -.3, .4, .1]))
    o += [H.blob((0, 4, -36), (25, 13, 10), "manche", sub=5)]
    pose(o, (0, 0, 8), (0, 0, 0), 1.92)
    pose(o, (-9, 0, -6), (-4, -9, -20))
    vue(58, 34, -3, 0)
    lumiere((.90, .95, 1), 1.55, (.40, .62, 1), 8, (.70, .84, 1), 8, (.045, .055, .085))
    im = photo(o)
    T = Toile()
    fond(T, (.004, .006, .014), (.022, .042, .095), (.13, .26, .58), (-.10, .05), 1.15, .90, 5, (4,))
    c = proj([(-14, 0, 4)])[0]
    halo(T, c + (.06, .10), .60, (.35, .62, 1.4), .75)
    filets(T, ((.82, -.35, .98), (.60, .30, .99), (.18, .50, .99), (-.12, .45, .99), (-.55, .25, .99), (-.80, -.30, .95)), (.7, 1.1, 1.9), 1.0)
    sujet(T, im, (.9, 1.5, 2.8), (1.1, 1.7, 2.8), 1.15, .75, 1.25, .8, .8)
    for s in (1, -1):                                                              # trainee des yeux
        P = np.concatenate([C_.getV(q) for q in o if q.data.materials and q.data.materials[0] == M["lune_c"]])
        P = P[P[:, 0] > np.median(P[:, 0])] if s > 0 else P[P[:, 0] <= np.median(P[:, 0])]
        e = proj([P.mean(0)])[0]
        halo(T, e, .085, (1.4, 2.0, 3.0), .8, 1.4)
        q, _, _ = trait([e, e + (.30, .05), e + (.75, .04)], [.040, .024, .002], 14)
        T.ajoute(np.clip(q, 0, 1) ** 1.2 * .9, (.6, 1.1, 2.2))
    etincelles(T, 40, c, 1.3, LUNE, 6, 0, .5, .0055, .10, 2.2, .2)
    fini(T, "p19_P")


def p0():
    """Pas de cote : le chasseur roule sur lui-meme, le manteau en couronne."""
    atelier_()
    v = Vol((-40, -22, -42), (44, 22, 42), .62)
    L = [([(-16, 0, -14), (-20, 0, 2), (-12, 0, 17), (4, 0, 23)], [8.6, 9.6, 10.4, 8.4]),                     # dos rond
         ([(4, 0, 23), (13, 0, 22)], [5.0, 4.4]),
         ([(-14, -7, -15), (4, -9, -4), (17, -9, 3), (8, -9, -14), (0, -9, -27), (11, -10, -31)], [8.0, 7.6, 6.2, 5.2, 3.6, 2.4]),
         ([(-14, 7, -17), (6, 8, -10), (21, 8, -6), (13, 8, -22), (7, 8, -34), (18, 8, -37)], [7.8, 7.2, 6.0, 4.8, 3.4, 2.2]),
         ([(4, -10, 21), (19, -13, 12), (29, -13, 4), (36, -13, 12)], [5.2, 4.6, 3.6, 3.0])]
    for p, r in L:
        v.add(limb(p, r, 5 * (len(p) - 1) + 1), 2.4)
    v.add(ell((19, 0, 20), (7.4, 6.6, 8.0), rot(0, 60, 0)), 1.0)
    o = [v.mesh(v.D, M["ombre"], 52000)]
    h = C_.haut_de_forme()                                                          # le chapeau tient bon
    pose(h, (0, .2, -176.6), (0, 0, 0), .92)
    pose(h, (24.5, 0, 22.5), (0, 62, 0))
    o += h
    for y, z0, k_, w_ in ((-5, 0, 1.0, 15), (6, 3, .94, 13)):                       # pans du manteau, emportes par la roulade
        a = np.radians(np.linspace(200, 20, 7))
        P = [np.array((math.cos(q) * r_ * k_ - 3, y, math.sin(q) * r_ * k_ + z0 - 2)) for q, r_ in zip(a, (26, 33, 38, 41, 43, 44, 45))]
        o.append(C_.ruban(P, w_, "manche", "argent", (0, 1, 0), "cape", 0, .9, 1.4, 48, [.7, .95, 1.0, .95, .8, .6, .25], vrille=[0, .15, -.1, .2, 0, .3, .2]))
    pose(o, (-2, 0, -2), (0, 0, 0), .98)
    vue(56, 34, 4, 6)
    lumiere((.92, .96, 1), 2.9, (.40, .62, 1), 11, (.70, .84, 1), 11, (.085, .10, .15))
    im = photo(o)
    T = Toile()
    fond(T, (.004, .006, .014), (.020, .040, .090), (.12, .26, .60), (0, 0), 1.2, .90, 8, "spirale", 1.7)
    halo(T, (0, 0), .62, (.35, .62, 1.4), .75)
    arc(T, (0, 0), .93, 230, 500, .20, (.42, .68, 1), .92, 8, 3, 1.0, 1.1, .8)
    sujet(T, im, (1.2, 1.9, 3.0), (1.4, 2.0, 3.0), 1.65, .70, 1.25)
    arc(T, (0, -.02), .80, 20, 200, .09, (.66, .84, 1), .90, 8, 7, .85, .9, .6)
    for i, a in enumerate((205, 222, 238)):                                         # images remanentes du mouvement
        q = math.radians(a)
        p = np.array((math.cos(q), math.sin(q) * .92)) * .86
        halo(T, p, .05, (1.2, 1.8, 2.8), .7 - .15 * i, 1.4)
    m = sstep(-.60, -.92, Y + .08 * bruit(X * 3, Y * 3, 3, 6)) * .8
    fumee(T, m, (.012, .018, .040), (.32, .42, .62), 7, 2.6, (0, 1), .7, 1.0)
    etincelles(T, 44, (0, 0), 1.2, LUNE, 6, None, .5, .0055, .07, 2.2, .45)
    fini(T, "p19_0")


def p1():
    """Carreaux d'argent : trois traits qui percent, le troisieme brule."""
    atelier_()
    L = []
    for i, (a, x, z, s) in enumerate(((-60, 3, 38, .84), (-32, 39, 3, .84), (-46, 15, 15, 1.12))):
        o = carreau_(86, 2.5, s)
        pose(o, (0, 0, 0), (0, 0, 20 + 30 * i))
        pose(o, (x, -10 if i == 2 else 6, z), (0, 270 + a, 0))
        L.append(o)
    vue(56, 34, 0, 0)
    lumiere((.94, .97, 1), 3.0, (.42, .64, 1), 10, (.74, .86, 1), 10, (.085, .10, .15))
    im = [photo(o) for o in L]
    T = Toile()
    fond(T, (.004, .006, .014), (.020, .038, .088), (.13, .27, .60), (.1, .1), 1.15, .90, 6, (46,))
    halo(T, (.05, 0), .60, (.32, .60, 1.4), .7)
    for i, (o, q) in enumerate(zip(L, im)):
        P = np.concatenate([C_.getV(x) for x in o])
        d3 = np.linalg.svd(P - P.mean(0), full_matrices=False)[2][0]
        w = (P - P.mean(0)) @ d3
        a, b = proj([P[np.argmin(w)]])[0], proj([P[np.argmax(w)]])[0]
        t = a if a[0] < b[0] else b                                                 # la pointe file vers le bas a gauche
        t, f = (t, b) if t is a else (t, a)
        d = (t - f) / np.linalg.norm(t - f)
        I_, _, _ = trait([f - d * .9, f, (t + f) / 2], [.004, .11, .02], 12)
        T.ajoute(np.clip(I_, 0, 1) ** 1.5 * (.75 if i < 2 else 1.1), (.30, .60, 1.5))
        sujet(T, q, (1.1, 1.9, 3.0), (1.6, 2.1, 3.0), 1.45, .85, 1.2)
        halo(T, t - d * .03, .10 if i < 2 else .19, (1.6, 2.2, 3.0), 1.0 if i < 2 else 1.6, 1.4)
        if i == 2:
            rayons(T, t - d * .03, (.9, 1.4, 2.6), 1.2, 4, 7, .55)
            for s in (1, -1):
                n = np.array((-d[1], d[0])) * s
                q2, _, _ = trait([t, t - d * .10 + n * .16, t - d * .34 + n * .24], [.030, .022, .002], 10)
                T.ajoute(np.clip(q2, 0, 1) * 1.1, (1.0, 1.6, 2.8))
    etincelles(T, 50, (-.3, -.35), 1.4, LUNE, 6, 46, .6, .0055, .09, 2.3, .1)
    fini(T, "p19_1")


def p2():
    """Refus : le pieu d'argent enfonce dans le mur, la pierre eclate autour."""
    atelier_()
    roche("mur", (.090, .100, .130))
    g = np.random.default_rng(3)
    mur = []
    for i in range(4):                                                              # appareil de grosses pierres
        for j_ in range(4):
            x, z = (j_ - 1.5) * 44 + (22 if i % 2 else 0) - 10, (i - 1.5) * 33
            d = math.hypot(x, z)
            r = place(rock(20 + i * 5 + j_, (47, 28, 35), 9, 4, .42, .7, .02, .03, M["mur"]), (x, 26 + (5 if d < 34 else 0) + g.uniform(-1.5, 1.5), z), (g.uniform(-5, 5), g.uniform(-3, 3) + (8 if d < 34 else 0) * np.sign(x or 1), g.uniform(-5, 5)))
            mur.append(r)
    for i in range(9):                                                              # eclats projetes
        a = i * 2 * PI / 9 + g.uniform(-.2, .2)
        q = g.uniform(26, 42)
        s = g.uniform(2.4, 5.4)
        mur.append(place(rock(80 + i, (s * 1.9, s * 1.5, s * 1.4), 6, 2, .5, .6, .03, .05, M["mur"]), (math.cos(a) * q, -14 - g.uniform(0, 16), math.sin(a) * q), (i * 40, i * 25, i * 60)))
    n = [tu([(0, 14, 0), (0, -8, 0), (0, -46, 0)], [4.4, 5.6, 6.2], 6, "argent2", 8, False), tu([(0, -45, 0), (0, -48, 0), (0, -52, 0)], [12.0, 13.5, 11.0], 8, "argent2", None, False), tu([(0, -52, 0), (0, -53.4, 0)], [8.0, 6.8], 8, "ombre", None, False)]
    for y in (-14, -26, -36):
        n.append(tu([(0, y, 0), (0, y - 2.6, 0)], 7.6, 8, "lune_b"))
    n.append(C_.croissant3((0, -53.8, 0), 4.6, 2.4, "lune_c", None, 2.3, .9, "xz"))
    c0 = C_.chaine([(0, -40, -7), (6, -46, -24), (18, -44, -36), (34, -38, -40), (58, -30, -30)], 4.2, "argent2", 6)
    pose(n + c0, (0, 0, 0), (0, 0, 0), .98)
    pose(n + c0, (0, 4, 1), (16, 0, 34))
    vue(56, 40, 0, 0)
    lumiere((.94, .97, 1), 2.9, (.40, .62, 1), 9, (.70, .84, 1), 9, (.085, .10, .15))
    point((0, -4, 0), (.35, .62, 1), 90, 6)
    im = photo(mur + n + c0)
    T = Toile()
    fond(T, (.004, .006, .014), (.020, .036, .080), (.10, .22, .50), (0, 0), 1.1, .90, 6, "rayons")
    sujet(T, im, (1.0, 1.7, 2.8), (1.2, 1.8, 2.8), 1.35, .3, 1.2)
    c = proj([(0, 6, 0)])[0]
    I_ = np.clip(1 - np.abs(np.hypot(X - c[0], Y - c[1]) - .52) / .16, 0, 1) ** 2
    T.ajoute(I_ * (.45 + .8 * np.clip(.5 + bruit(X * 5, Y * 5, 3, 4), 0, 1)) * (1 - im.a * .3) * .55, (.40, .75, 1.7))
    r = np.random.default_rng(9)
    for i in range(9):                                                              # fissures de lumiere
        a = i * 2 * PI / 9 + r.uniform(-.2, .2)
        l = r.uniform(.45, .95)
        P = [c + np.array((math.cos(a + r.uniform(-.25, .25)), math.sin(a + r.uniform(-.25, .25)))) * q for q in (.16, l * .4, l * .7, l)]
        q, _, _ = trait(P, [.022, .018, .011, .002], 12)
        T.ajoute(np.clip(q, 0, 1) * 1.2 * (1 - sstep(.0, .3, im.a * 0)), (.55, 1.0, 2.2))
    sujet(T, photo(n + c0), (1.3, 2.0, 3.0), (1.5, 2.1, 3.0), 1.45, .85, 1.2)
    halo(T, c, .20, (.9, 1.5, 2.8), .55, 1.5)
    etincelles(T, 54, c, 1.3, LUNE, 6, None, .5, .006, .09, 2.4, .25)
    fini(T, "p19_2")


def p3():
    """Heure du crepuscule : la montre des morts, lune au cadran, la brume l'avale."""
    atelier_()
    o = []
    a = np.linspace(0, 2 * PI, 81)
    R = 32.0
    ci = lambda r, y: np.stack([np.cos(a) * r, 0 * a + y, np.sin(a) * r], 1)
    o.append(place(H.blob((0, 0, 0), (R, 7.5, R), "ombre", sub=5), (0, 10, 0)))
    o += [tu(ci(R, 0), 4.6, 12, "argent2"), tu(ci(R - 5.4, -3.2), 1.7, 8, "argent2"), tu(ci(R + 3.4, 1), 1.5, 8, "bleu")]
    d = H.blob((0, -1.4, 0), (R - 4.6, .9, R - 4.6), "nuit_", sub=5)                # cadran plat et sombre : la lune et les aiguilles ressortent
    o.append(d)
    for i in range(12):
        q = i * PI / 6
        e = np.array((math.sin(q), 0, math.cos(q)))
        g = 1.9 if i % 3 == 0 else 1.0
        o.append(tu([e * (R - 7.6) + (0, -3.2, 0), e * (R - (14 if i % 3 == 0 else 11)) + (0, -3.2, 0)], [g, g * .5], 6, "lune_c" if i % 3 == 0 else "argent2"))
    o.append(C_.croissant3((-3.0, -4.2, 3.0), 11.5, 7.0, "lune_c", None, 2.2, 1.6, "xz", 60, -1.0))
    for ang, l, w in ((-128, 17, 1.9), (-52, 23, 1.5)):                             # aiguilles en becs de corbeau
        q = math.radians(ang)
        e = np.array((math.sin(q), 0, math.cos(q)))
        n = np.array((e[2], 0, -e[0]))
        o.append(tu([-e * 5 + (0, -6, 0), (0, -6, 0), e * l * .55 + n * 1.2 + (0, -6, 0), e * l + (0, -6, 0)], [w * .5, w, w * 1.5, .1], 8, "argent2", 20))
    o.append(H.blob((0, -7, 0), (2.8, 2.2, 2.8), "argent2", sub=3))
    o.append(tu([(0, 0, R + 3), (0, 0, R + 8), (0, 0, R + 11)], [3.4, 4.4, 3.4], 10, "argent2"))
    o.append(tu(np.stack([np.cos(a) * 6.6, 0 * a, np.sin(a) * 6.6 + R + 15.5], 1), 1.7, 8, "argent2"))
    ch = C_.chaine([(3, 0, R + 20), (16, 2, R + 19), (30, 0, R + 6), (42, -4, R - 12), (54, -2, R - 14), (70, 0, R + 6)], 4.4, "argent2", 6)
    pose(o + ch, (0, 0, -7), (0, 0, 0), .98)
    pose(o + ch, (-5, 0, 0), (6, -8, -16))
    vue(56, 34, 0, 0)
    lumiere((.92, .96, 1), 2.1, (.46, .55, 1), 8, (.74, .86, 1), 7, (.080, .092, .15))
    im = photo(o + ch)
    T = Toile()
    fond(T, (.005, .005, .016), (.030, .032, .090), (.18, .22, .62), (0, .05), 1.15, .95, 9, "spirale", 1.4)
    c = proj([(-5, 0, -7)])[0]
    halo(T, c, .80, (.42, .55, 1.6), .85)
    anneau(T, c, .86, .045, (.55, .70, 1), 1.0, .8, 3)
    sujet(T, im, (1.1, 1.5, 3.0), (1.4, 1.9, 3.0), 1.40, .75, 1.25)
    halo(T, c + (-.04, .06), .26, (1.2, 1.7, 2.8), .30, 1.5)
    m = np.clip(sstep(-.05, -.80, Y + .16 + .20 * X + .16 * bruit(X * 2, Y * 2, 3, 6)), 0, 1) * .95                    # la brume monte et efface la montre
    fumee(T, m, (.010, .012, .034), (.36, .44, .82), 7, 2.2, (0, 1), .88, 1.1)
    arc(T, c, .72, 200, 330, .07, (.55, .70, 1), 1.0, 0, 5, .7, .9, .6)
    etincelles(T, 44, c, 1.2, LUNE, 6, 90, .9, .0055, .05, 2.2, .3)
    fini(T, "p19_3")


SORTS = {"P": pP, "0": p0, "1": p1, "2": p2, "3": p3}

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p19_P"] + ["p19_%d" % i for i in range(4)], "sorts19", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
