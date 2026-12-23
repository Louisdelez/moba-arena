"""Icones de sorts d'Isaure (256 x 256, pleines, sans bord), dans la peinture de icones.py.

P Reflet   0 Entrave de plomb   1 Vitrail protecteur   2 Rosace   3 Plein midi
Lancer : pool.ps1 -Max 2 'sorts_isaure:P 0 1' 'sorts_isaure:2 3'      puis 'sorts_isaure:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import armes
import icones as I
import h_isaure as HI
import bd
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
SOL = (1.0, .82, .38)
MIDI = [(0, (.030, .014, .004)), (.28, (.28, .13, .020)), (.55, (1.05, .62, .13)), (.82, (2.1, 1.65, .72)), (1, (2.9, 2.7, 2.0))]
BLANC, OR_, AMBRE, RUBIS, SAPHIR, VERT, ROSE = HI.BLANC, HI.OR_, HI.AMBRE, HI.RUBIS, HI.SAPHIR, HI.VERT, HI.ROSE


def prepare():
    armes.tissus()
    HI.matieres_()


def cellules_rosace():
    """Rayon 18 : huit petales, huit losanges, une couronne."""
    po = lambda a, r: np.array((math.sin(a), math.cos(a))) * r

    def secteur(a0, a1, r0, r1, n=4, pointu=0.0):
        t = np.linspace(a0, a1, n)
        return np.array([po(a, r1 + pointu * (1 - abs(2 * k / (n - 1) - 1))) for k, a in enumerate(t)] + [po(a, r0) for a in t[::-1]])
    L, T_ = [], 2 * PI
    for i in range(8):
        a, b = i * T_ / 8, (i + .5) * T_ / 8
        L.append((secteur(a - T_ / 16, a + T_ / 16, 4.4, 9.4, 5, 1.7), OR_ if i % 2 == 0 else BLANC))
        L.append((np.array([po(b, 9.4), po(b - .25, 12.4), po(b, 13.6), po(b + .25, 12.4)]), RUBIS if i % 2 == 0 else SAPHIR))
    for i in range(16):
        a = (i + .5) * T_ / 16
        L.append((secteur(a - T_ / 32, a + T_ / 32, 13.9, 17.6, 3), (AMBRE, SAPHIR, BLANC, RUBIS, OR_, SAPHIR, BLANC, RUBIS)[i % 8]))
    return L


def rosace(s=1.0, cadre=True):
    """Rosace entiere, face a la camera (plan XZ)."""
    pl = lambda P, e: np.stack([np.asarray(P)[:, 0] * s, np.full(len(P), -float(e) * s), np.asarray(P)[:, 1] * s], 1)
    C = cellules_rosace()
    L = [HI.verre(P, m, pl, 1.1, .28, .8, True, 0, .6) for P, m in C]
    L += HI.plombs([P for P, _ in C], pl, .42 * s, "plomb", (0.0,), 4.0, 5)
    a = np.linspace(0, 2 * PI, 61)
    for R, e, m in ((4.1, .8, "or_b"), (13.8, .5, "argent"), (18.6, 1.35, "argent")):
        L.append(tu(np.stack([np.cos(a) * R * s, 0 * a, np.sin(a) * R * s], 1), e * s, 8, m))
    L.append(tu(np.stack([np.cos(a) * 18.6 * s, 0 * a - 1.2 * s, np.sin(a) * 18.6 * s], 1), .5 * s, 6, "or_b"))
    L.append(H.blob((0, 0, 0), (3.7 * s, 2.6 * s, 3.7 * s), "midi", sub=4))
    return L


def eclat(P, m, c, d, tour_, s):
    """Un verre de la rosace arrache : tourne sur lui-meme et vole."""
    c0 = P.mean(0)
    R = rot(*tour_)

    def ps(Q, e):
        q = np.stack([(np.asarray(Q)[:, 0] - c0[0]) * s, np.full(len(Q), -float(e) * s), (np.asarray(Q)[:, 1] - c0[1]) * s], 1)
        return q @ np.asarray(R).T + np.array((c0[0] * s, 0, c0[1] * s)) + d
    return HI.verre(P, m, ps, 1.1, .1, .8, True, 0, .6)


def sP():
    """Reflet : la marque de verre vole en eclats."""
    base()
    prepare()
    r = np.random.default_rng(4)
    o = []
    for P, m in cellules_rosace():
        c = P.mean(0)
        q = np.hypot(*c)
        u = c / q
        k = .22 + .055 * q * r.uniform(.6, 1.3)
        d = np.array((u[0] * k * 9, -r.uniform(0, 26) * (q / 18), u[1] * k * 9))
        o.append(eclat(P, m, None, d, tuple(r.uniform(-34, 34, 3) * (q / 14)), 2.05))
    a = np.linspace(0, 2 * PI, 61)
    o.append(H.blob((0, 0, 0), (8.5, 6, 8.5), "midi", sub=4))
    o.append(tu(np.stack([np.cos(a) * 9.6, 0 * a, np.sin(a) * 9.6], 1), 1.7, 8, "or_b"))
    pose(o, (0, 0, 0), (12, 0, 14), 1.0)
    vue(56, 40)
    lumiere((1, .96, .86), 2.8, (1, .75, .30), 9, (.70, .85, 1), 7, (.12, .11, .13))
    point((0, 16, 0), (1, .82, .40), 160, 6)
    im = photo(o)
    T = Toile()
    fond(T, (.012, .009, .014), (.070, .048, .040), (.75, .50, .14), (0, 0), 1.15, .85, 4, "rayons")
    rayons(T, (0, 0), (2.4, 1.75, .70), 1.2, 6, 6, 1.2)
    halo(T, (0, 0), .55, (1.7, 1.15, .36), .8)
    anneau(T, (0, 0), .86, .05, SOL, 1.0, .7, 3)
    sujet(T, im, (2.6, 1.9, .75), (2.0, 2.0, 2.0), 1.25, .75, 1.2, 1.0, 1.0)
    halo(T, (0, 0), .20, (2.6, 2.1, 1.1), .9, 1.5)
    etincelles(T, 80, (0, 0), 1.3, SOL, 5, None, .5, .006, .09, 2.4, .25)
    fini(T, "p11_P")


def s0():
    """Entrave de plomb : les baguettes de plomb jaillissent du sol et se referment sur une jambe."""
    base()
    prepare()
    mk("ombre_", (.105, .095, .110), .50, .5, lo=.35, hi=2.4, edge=1.8, scale=.05, ao=10, bump=.2, bump_scale=.3, cavity=.9)
    roche("dalle", (.115, .105, .110))
    v = Vol((-46, -30, -46), (40, 30, 66), .75)                                  # jambe de profil : botte, genouillere, mollet
    for p, q in (([(13, 0, 66), (6, 0, 48), (0, 0, 31)], [15, 13.5, 10.5]), ([(0, 0, 31), (5, 0, 17), (5.5, 0, 4), (3.5, 0, -14)], [10.0, 11.0, 9.4, 6.8]), ([(5, 0, -23), (-8, 0, -26), (-20, 0, -29), (-27, 0, -31)], [7.6, 6.8, 5.6, 3.6])):
        v.add(limb(p, q, 5 * (len(p) - 1) + 1), 2.0)
    leg = v.mesh(v.D, M["ombre_"], 40000)
    leg = [bd.tailler(leg, 6.0, .9) or leg]
    v = Vol((-26, -20, 14), (16, 20, 50), .6)
    v.add(ell((-6.5, 0, 32), (7.0, 9.5, 10.5)), 1)
    v.add(limb([(-9, 0, 40), (-14.5, 0, 32), (-9, 0, 23)], [2.5, 3.0, 2.5]), 2)
    q = v.mesh(v.D, M["argent"], 12000)
    leg.append(bd.tailler(q, 4.0, .9) or q)
    a = np.linspace(0, 2 * PI, 31)
    for x, z, r_, e in ((4.6, 21, 12.2, 1.5), (3.2, -12, 7.6, 1.3)):               # revers et bride de la botte
        leg.append(tu(np.stack([x + np.cos(a) * r_, np.sin(a) * r_, z + 0 * a], 1), e, 6, "or_b"))
    o, g = [], np.random.default_rng(3)
    for i, (a0, sens, tours, h) in enumerate(((.4, 1, 1.55, 62), (2.5, 1, 1.7, 48), (4.5, 1, 1.35, 78), (1.4, -1, 1.2, 36))):      # quatre rubans de plomb
        t = np.linspace(0, 1, 60)
        a = a0 + sens * t * tours * 2 * PI
        z = -44 + h * t ** .85 + 6 * np.sin(t * 6 + i)
        R = np.interp(t, [0, .16, .5, .92, 1], [40, 25, 15.0, 14.0, 10.5]) + np.clip((z - 14) / 6, 0, 1) * 2.0
        P = np.stack([4 + np.cos(a) * R, np.sin(a) * R * .95, z], 1)
        o.append(tu(P, np.interp(t, [0, .1, .8, 1], [4.4, 3.9, 2.9, .3]), 7, "plomb", lisse=False))
        o.append(tu(P + np.stack([np.cos(a) * 1.9, np.sin(a) * 1.9, 0 * a], 1), np.interp(t, [0, .1, .8, 1], [1.0, .95, .7, .1]), 5, "or_b"))
        for k in range(7, 57, 7):                                              # epines de verre
            u = np.array((math.cos(a[k]), math.sin(a[k]), .25 * (-1) ** k))
            l = g.uniform(9, 15)
            o.append(tu([P[k] + u, P[k] + u * l * .45, P[k] + u * l], [2.9, 2.6, .1], 5, (RUBIS, SAPHIR, OR_, BLANC, AMBRE)[(k // 7 + i) % 5], lisse=False))
    s = sol(8, "dalle", R=(24, 46, 74, 104), N=(8, 12, 16, 20), h=12, leve=20, creux=5)
    pose(s, (0, 0, -52))
    pose(leg + o + s, (0, 0, 0), (0, 0, 14))
    vue(56, 40, 9, 0, (-3, 0, 0))
    lumiere((1, .94, .82), 2.6, (1, .72, .26), 9, (.70, .85, 1), 7, (.10, .10, .13))
    point((0, 0, -42), (1, .78, .32), 160, 8)
    im = photo(leg + o + s)
    T = Toile()
    p = proj([(0, 0, -50)])[0]
    fond(T, (.010, .008, .014), (.060, .044, .042), (.70, .45, .12), p + (0, .25), 1.1, .85, 7, "rayons")
    rayons(T, p, (2.0, 1.4, .5), .9, 4, 5, 1.2)
    halo(T, p + (0, .1), .55, (1.6, 1.05, .32), .8, 1.5, .6)
    sujet(T, im, (2.8, 2.0, .75), (1.7, 1.9, 2.2), 1.35, .75, 1.25)
    halo(T, p + (0, .04), .40, (1.9, 1.3, .45), .55, 1.6, .25)
    etincelles(T, 60, p, 1.4, SOL, 4, 90, .7, .006, .07, 2.2)
    fini(T, "p11_0")


def s1():
    """Vitrail protecteur : une lancette de verre se dresse dans la lumiere."""
    base()
    prepare()
    w, z0, z1 = 27.0, -46.0, 12.0
    a = np.radians(np.linspace(0, 61, 9))
    R = 2 * w * .95
    arcd = [(w - R + math.cos(t) * R, z1 + math.sin(t) * R * .86) for t in a]
    K = np.array([(-w, z0), (w, z0), (w, -20)] + arcd + [(-x, z) for x, z in arcd[::-1][1:]] + [(-w, -20)])
    S_, m = [(0, 26)], [BLANC]
    for i in range(8):
        t = (i + .5) * PI / 4
        S_.append((math.sin(t) * 10.5, 26 + math.cos(t) * 10.5))
        m.append(OR_ if i % 2 else BLANC)
    for i in range(6):                                                         # losanges au bas, bordure saphir et rubis
        for j_ in range(-2, 3):
            x, z = (j_ + .5 * (i % 2)) * 9.6, 6 - i * 9.2
            if abs(x) < 19:
                S_.append((x, z))
                m.append((BLANC, OR_, BLANC, AMBRE)[(i + 2 * abs(j_)) % 4])
        for s in (1, -1):
            S_.append((s * 24.6, 5 - i * 9.2))
            m.append((SAPHIR, RUBIS)[i % 2])
    for s in (1, -1):
        for x, z, c in ((22.5, 17, RUBIS), (19.5, 29, SAPHIR), (13.5, 41, RUBIS)):
            S_.append((s * x, z))
            m.append(c)
    S_.append((0, 46))
    m.append(OR_)
    pl = lambda P, e: np.stack([np.asarray(P)[:, 0], -.0062 * (30 ** 2 - np.asarray(P)[:, 0] ** 2) * 1.6 - np.asarray(e, float), np.asarray(P)[:, 1]], 1)
    o = HI.vitrail(K, S_, m, pl, .85, "argent", 2.2, 1.5, True, 0, .4, 1.4, 4.0, (0.0,), "or_b")
    t = np.linspace(0, 2 * PI, 41)
    o.append(tu(pl(np.stack([np.sin(t) * 15.4, 26 + np.cos(t) * 15.4], 1), .4), 1.2, 6, "or_b"))
    o.append(H.blob(tuple(pl(np.array([(0, 26.0)]), 0.5)[0]), (3.8, 2.6, 3.8), "midi", sub=4))
    e = [HI.verre(np.array([(0, 6), (3, 0), (0, -6), (-3, 0)]) * q + (x, z), c, lambda P, e, y=y: np.stack([np.asarray(P)[:, 0], np.full(len(P), y - float(e)), np.asarray(P)[:, 1]], 1), 1.2, 0, 1.0, True, 0, .6) for x, z, y, q, c in ((-43, 22, -10, 1.1, SAPHIR), (42, -22, -14, 1.2, RUBIS), (-40, -28, 6, .8, OR_), (40, 30, 4, .9, OR_))]
    pose(o + e, (0, 0, 0), (4, 0, -20), .96)
    vue(55, 34)
    lumiere((1, .96, .86), 2.6, (1, .75, .30), 9, (1, .85, .5), 8, (.12, .11, .13))
    im, ie = photo(o), photo(e)
    T = Toile()
    fond(T, (.012, .009, .012), (.080, .052, .032), (.75, .48, .12), (0, .1), 1.15, .85, 5, "rayons")
    rayons(T, (0, .12), (2.4, 1.7, .62), 1.1, 6, 5, 1.2)
    halo(T, (0, .05), .62, (1.6, 1.1, .36), .75)
    for i, (a0, a1) in enumerate(((165, 20), (-15, -160))):                     # l'aller et le retour
        arc(T, (0, 0), .93, a0, a1, .15, MIDI, .98, 0, 3 + i, .95, 1.1, .8)
    sujet(T, ie, (2.4, 1.7, .6), (2.4, 1.7, .6), 1.2, .3)
    sujet(T, im, (2.8, 2.1, .85), (2.8, 2.2, 1.0), 1.25, .8, 1.25)
    p = proj([(0, -10, 26)])[0]
    halo(T, p, .16, (2.4, 2.0, 1.1), .75, 1.5)
    etincelles(T, 50, (0, 0), 1.25, SOL, 6, None, .5, .0055, .06, 2.2, .5)
    fini(T, "p11_1")


def s2():
    """Rosace : une fenetre de lumiere s'ouvre au sol et va eclater."""
    base()
    prepare()
    roche("dalle", (.085, .078, .088))
    o = rosace(3.0)
    pose(o, (0, 0, 0), (-90, 0, 0))
    pose(o, (0, 0, 2.2), (0, 0, 11))
    r = np.random.default_rng(5)
    s = [place(rock(60 + i, (q, q * .8, 9), 13, 3, .55, .94, .02, .035, M["dalle"]), (math.cos(a) * R, math.sin(a) * R, -2 + r.normal() * .8), (r.normal() * 5, r.normal() * 5, math.degrees(a))) for i, (a, R, q) in enumerate([(k * 2 * PI / 17, 68 + 4 * (k % 2), 27) for k in range(17)] + [((k + .5) * 2 * PI / 22, 96, 32) for k in range(22)])]
    e = []
    for i in range(12):
        a, R, z = r.uniform(0, 2 * PI), r.uniform(12, 50), r.uniform(16, 58)
        q = r.uniform(3, 6)
        e.append(tu([(math.cos(a) * R, math.sin(a) * R, z - q), (math.cos(a) * R, math.sin(a) * R, z), (math.cos(a) * R, math.sin(a) * R, z + q * 1.5)], [.1, q * .5, .1], 4, (RUBIS, SAPHIR, OR_, BLANC)[i % 4], lisse=False))
    vue(66, 40, 40, 0, (0, 0, 8))
    lumiere((1, .94, .84), 1.8, (1, .72, .28), 7, (.7, .85, 1), 6, (.085, .08, .11))
    for i in range(6):
        point((math.cos(i * PI / 3) * 40, math.sin(i * PI / 3) * 40, 18), (1, .80, .40), 40, 6)
    fs, im, ie = photo(s), photo(o), photo(e)
    T = Toile()
    p = proj([(0, 0, 2)])[0]
    fond(T, (.010, .008, .013), (.055, .040, .040), (.5, .32, .09), p, 1.0, .9, 8, "rayons")
    sujet(T, fs, None, None, 1.0, 0)
    halo(T, p, .80, (1.3, .85, .25), .7, 1.8, .66)
    sujet(T, im, (2.4, 1.8, .7), (2.4, 1.8, .7), 1.35, .5, 1.3)
    for i in range(16):                                                        # colonnes de lumiere qui montent des verres
        a = (i + .5) * PI / 8
        q = proj([(math.cos(a) * 50, math.sin(a) * 50, 2)])[0]
        c = ((1.8, .35, .40), (.40, .75, 2.2), (2.2, 1.6, .5), (2.1, 1.9, 1.4))[i % 4]
        k, t, _ = trait([q, q + (0, .22), q + (0, .55 + .10 * (i % 3))], [.045, .050, .035], 10)
        T.ajoute(np.clip(k, 0, 1) ** 1.2 * (1 - t) ** 1.3 * .62, c)
    k, t, _ = trait([p, p + (0, .5), p + (0, 1.4)], [.15, .17, .24], 10)
    T.ajoute(np.clip(k, 0, 1) ** 1.3 * (1 - .7 * t) * .85, (2.3, 1.7, .7))
    sujet(T, ie, (2.4, 1.8, .7), (2.4, 1.8, .7), 1.3, .3)
    halo(T, p + (0, .04), .22, (2.5, 2.0, 1.0), .8, 1.5, .7)
    etincelles(T, 70, p, 1.2, SOL, 7, 90, .8, .006, .07, 2.3)
    fini(T, "p11_2")


def s3():
    """Plein midi : la rosace de la crosse devient un soleil et crache un rayon immense."""
    base()
    prepare()
    L = HI.crosse()
    pose(L, (0, 0, -82), (0, 0, -90), 1.0)
    pose(L, (0, 0, 0), (0, 0, 26))
    pose(L, (-15, 0, 15), (0, -20, 0), .98)
    vue(43, 38)
    lumiere((1, .95, .84), 2.6, (1, .75, .30), 9, (1, .85, .5), 9, (.12, .11, .13))
    im = photo(L)
    T = Toile()
    c = proj([(-15, 0, 15)])[0]
    d = np.array((math.cos(math.radians(-42)), math.sin(math.radians(-42))))
    n = np.array((-d[1], d[0]))
    fond(T, (.014, .010, .012), (.100, .062, .030), (.95, .62, .16), c, 1.25, .95, 3, "rayons")
    rayons(T, c, (2.6, 1.9, .7), 1.2, 5, 6, 1.3)
    sujet(T, im, (2.8, 2.1, .85), (2.8, 2.2, 1.0), 1.25, .8, 1.2)
    u, v = (X - c[0]) * d[0] + (Y - c[1]) * d[1], (X - c[0]) * n[0] + (Y - c[1]) * n[1]        # le rayon : coeur blanc, lisieres d'arc-en-ciel
    w = (.20 + .30 * np.clip(u, 0, 2)) * (1 + .05 * bruit(u * 3, v * 2, 3, 4))
    q = v / w
    f = np.clip(.75 + .55 * bruit(q * 7, u * .8, 4, 6), 0, 1.3)
    m = sstep(1.0, .86, np.abs(q)) * sstep(.02, .22, u)
    C = rampe(np.clip((1.10 - np.abs(q) ** 1.5 * .72) * f, 0, 1), MIDI)
    for q0, col in ((.93, (2.0, .30, .22)), (.80, (2.2, 1.0, .20)), (-.80, (.35, 1.4, .8)), (-.93, (.30, .60, 2.3))):
        C = C + np.exp(-((q - q0) / .075) ** 2)[..., None] * np.array(col) * .75
    T.ajoute(np.exp(-np.maximum(np.abs(q) - 1, 0) / .30) * sstep(0, .3, u) * .55, (1.5, 1.0, .35))
    T.couvre(pinceau(C.astype(np.float32), 3, 6), m * .93)
    halo(T, c, .30, (2.6, 2.1, 1.0), .75, 1.6)
    halo(T, c, .11, (3.0, 2.9, 2.4), 1.2, 1.6)
    etincelles(T, 80, c, 1.9, SOL, 6, -42, .45, .0065, .11, 2.5)
    fini(T, "p11_3")


SORTS = {"P": sP, "0": s0, "1": s1, "2": s2, "3": s3}

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p11_" + q for q in SORTS], "sorts_isaure", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
