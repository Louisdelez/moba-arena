"""Les cinq icones de sorts de Magda (256 x 256), dans la peinture de icones.py.

P Elan   0 Bond du marteau / Tir d'enclume   1 Champ electrique / Surcadence   2 Coup de forge / Porte acceleratrice   3 Transformer
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_magda:P 0 1 2 3'   puis   'sorts_magda:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import atelier as AT
import numpy as np
import h_magda as C_
import armes
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y
from sorts_hagen import eclat, ecrase, u_, vitesse
from sorts_hilda import A3, au_plan, autour, lancer, montre_seule, silhouette

I.vecu = sys.modules["vecu"]
unit = C_.unit
BRAISE = [(0, (.030, .004, .001)), (.25, (.32, .040, .004)), (.55, (1.25, .36, .035)), (.82, (2.4, 1.35, .38)), (1, (3.0, 2.6, 1.8))]
ECLAIR = [(0, (.002, .010, .040)), (.28, (.02, .10, .42)), (.55, (.12, .50, 1.6)), (.82, (.85, 1.65, 2.6)), (1, (2.4, 2.8, 3.0))]


def depart():
    base()
    AT.MOTIFS.clear()                                                              # les images de l'icone precedente ont ete effacees
    C_.matieres_()
    gemme("lingot", (1.0, .26, .02), (1.0, .66, .20), (1, .97, .84), 3.2, .05, .30, .3)
    mk("fonte", (.050, .048, .056), .44, .9, lo=.4, hi=2.6, edge=2.6, scale=.05, ao=9, bump=.25, cavity=.95)
    mk("acier_i", (.270, .265, .285), .30, .95, lo=.5, hi=1.9, edge=2.1, scale=.05, ao=8, bump=.10, cavity=.9)
    mk("cuivre_i", (.500, .180, .062), .32, 1.0, lo=.45, hi=2.0, edge=2.1, scale=.05, ao=7, bump=.12, cavity=.9)
    mk("terre", (.420, .330, .230), .45, lo=.5, hi=1.7, edge=1.4, scale=.06, ao=7, bump=.1, cavity=.9)


def lampe(k=1.0, g=(1, .36, .08), d=(1, .60, .24), amb=(.12, .10, .10)):
    lumiere((1, .94, .86), 2.7 * k, g, 7 * k, d, 7 * k, amb)


def roue(R, r, n, ep, mat, moyeu, rayons_=5, axe=0):
    """Roue dentee dans le plan XZ."""
    P = []
    for i in range(n):
        a = 2 * PI * i / n
        w = PI / n
        for da, q in ((-.62, r), (-.40, R), (.40, R), (.62, r)):
            P.append((math.cos(a + da * w) * q, math.sin(a + da * w) * q))
    m = len(P)
    a = np.linspace(0, 2 * PI, m, endpoint=False) + math.atan2(P[0][1], P[0][0])
    Q = np.stack([np.cos(a) * r * .70, np.sin(a) * r * .70], 1)
    V = [(x, y, z) for y in (-ep, ep) for x, z in P] + [(x, y, z) for y in (-ep, ep) for x, z in Q]
    F = []
    for i in range(m):
        k = (i + 1) % m
        F += [(i, k, m + k, m + i), (2 * m + k, 2 * m + i, 3 * m + i, 3 * m + k), (k, i, 2 * m + i, 2 * m + k), (m + i, m + k, 3 * m + k, 3 * m + i)]
    o = mesh("roue", np.array(V, float), F, M[mat], False)
    C_.bpy_normales(o)
    apply_mod(o, "BEVEL", width=.9, segments=2, limit_method="ANGLE")
    L = [o]
    for i in range(rayons_):
        b = 2 * PI * i / rayons_ + .3
        u = A3(math.cos(b), 0, math.sin(b))
        L.append(armes.poutre([u * 4, u * r * .40, u * r * .76], [4.2, 2.8, 4.2], [ep * .85], mat, (0, 1, 0), 5, 10, 8, 20))
    L += [C_.tour([(r * .28, ep * 1.3), (r * .30, 0), (r * .28, -ep * 1.3), (r * .10, -ep * 1.6), (.1, -ep * 1.6)], moyeu, "y", (0, 0, 0), 24)]
    t = np.linspace(0, 2 * PI, 49)
    for q in (r * .78, r * .93):
        L.append(tu(np.stack([np.cos(t) * q, 0 * t - ep, np.sin(t) * q], 1), 1.0, 7, moyeu))
    return L


def p():
    """Elan : une roue de forge lancee, la jante deja rouge."""
    depart()
    o = roue(40, 32.5, 12, 6.0, "acier_i", "cuivre_i")
    b = H.blob((0, -11, 0), (6.0, 3.4, 6.0), "lingot", sub=4)
    o.append(b)
    pose(o, (8, 0, -2), (10, 0, 10), 1.0)
    pose(o, (0, 0, 0), (0, 0, -24), 1.0)
    vue(56, 32)
    lampe(1.15, (1, .42, .10), (.70, .80, 1))
    im = photo(o)
    T = Toile()
    fond(T, (.008, .010, .016), (.040, .050, .078), (.40, .30, .18), (.25, 0), 1.2, .85, 6, (4,))
    c = proj([(8, 0, -2)])[0]
    L = []
    g = np.random.default_rng(3)
    for i in range(11):                                                            # la roue laisse son feu derriere elle
        a = math.radians(96 + 17 * i)
        q = c + np.array((math.cos(a) * .62, math.sin(a) * .70))
        l = g.uniform(.5, 1.0)
        L.append(([q, q + (-l * .35, .05 + g.normal() * .05), q + (-l * .7, -.02), q + (-l, .06)], [.075, .085, .045, .004]))
    feu(T, L, BRAISE, 4, .06, .95, 2.4, .55, .6, .9)
    vitesse(T, [([(x, y), (x - .5, y + .015), (x - 1.0, y)], w) for x, y, w in ((-.10, .88, .013), (.25, .80, .008), (-.35, -.84, .013), (.55, -.90, .010), (-.60, .10, .010))], (1.6, 1.2, .8), .8)
    sujet(T, im, (3.0, 1.2, .3), (1.6, 1.9, 2.4), 1.35, .9, 1.35)
    arc(T, tuple(c), .76, 250, 95, .16, BRAISE, 1.0, 0, 4, 1.0, 2.0, .85, .8)
    halo(T, proj([(5, -11, -1)])[0], .16, (2.4, 1.3, .35), .8, 1.7)
    etincelles(T, 46, tuple(c + (-.3, -.3)), 1.1, BRAISE, 5, 190, .5, .0065, .12, 2.4)
    fini(T, "p66_P")


def a0():
    """Bond du marteau : il descend de tout son poids, la terre s'ouvre."""
    depart()
    L = [q for q in montre_seule(C_.marteau()) if not q.data.materials[0].name.startswith("foulard")]
    montre_seule(L)
    autour(au_plan(L), (52, 0, -2), (0, 0, 0), 1.0)
    autour(L, (0, 0, 0), (0, 0, 180), 1.0)                                          # la face polie vers le bas a gauche
    autour(L, (0, 0, 0), (0, 42, 0), 1.12, (-12, 0, -6))
    vue(56, 32)
    lampe(1.2)
    im = photo(L)
    T = Toile()
    c = np.array((-.36, -.62))
    fond(T, (.026, .005, .004), (.120, .026, .012), (1.05, .34, .040), tuple(c), 1.5, .8, 5, "rayons")
    rayons(T, c, (2.6, .95, .16), 1.5, 4, 5, 1.3)
    arc(T, (-.62, -.62), 1.42, 4, 92, .34, BRAISE, 1.0, 0, 3, .85, 1.6, .9, .9)
    sujet(T, im, (3.0, 1.2, .35), (2.8, 1.8, .9), 1.45, .95, 1.35)
    feu(T, langues(c, 40, 6, .50, .055, .7, 6, .25) + langues(c, 160, 5, .45, .050, .5, 9, .22), BRAISE, 5, .05, 1.0, 2.8, .5, .4, .85)
    eclat(T, c, BRAISE, .30, 1.1, ((178, .62), (-4, .70), (65, .30), (120, .34)), .026)
    etincelles(T, 60, tuple(c), 1.3, BRAISE, 7, 70, .9, .007, .11, 2.5)
    fini(T, "p66_0")


def a1():
    """Champ electrique : la bobine de sa chaudiere, et tout l'air autour qui claque."""
    depart()
    o = [lathe([(.1, -46), (17, -46), (18, -43), (18, -38), (13, -36), (11, -33), (11, -30)][::1], 28, M["fonte"], "pied"), lathe([(8.5, -34), (8.5, 14)], 24, M["terre"], "coeur", cap=False)]
    for i in range(11):                                                            # spires de cuivre
        t = np.linspace(0, 2 * PI, 33)
        o.append(tu(np.stack([np.cos(t) * 11.0, np.sin(t) * 11.0, -31 + 4.0 * i + 0 * t], 1), 1.75, 8, "cuivre_i"))
    o.append(lathe([(11.5, 14), (14, 15), (14, 18.5), (10, 20), (5.5, 22), (5.0, 25)], 28, M["fonte"], "col", cap=False))
    t = np.linspace(0, 2 * PI, 49)
    o.append(tu(np.stack([np.cos(t) * 17.5, np.sin(t) * 17.5, 28 + 0 * t], 1), 6.2, 16, "acier_i"))
    o.append(H.blob((0, 0, 31), (10.5, 10.5, 9.5), "acier_i", sub=4))
    for s in (1, -1):
        o.append(tu([(s * 14, -3, -40), (s * 21, -4, -30), (s * 21, -4, 2), (s * 14, -2, 15)], [1.5, 1.5, 1.5, 1.5], 8, "fonte", 20))
        o.append(H.blob((s * 21, -4, -14), (2.9, 2.9, 2.9), "cuivre_i", sub=2))
    pose(o, (0, 0, -6), (12, 0, 0), .98)
    vue(56, 32)
    lumiere((.90, .95, 1), 2.4, (.15, .45, 1), 9, (.35, .65, 1), 9, (.07, .09, .15))
    point((0, -6, 46), (.35, .65, 1), 30, 6)
    im = photo(o)
    T = Toile()
    c = proj([(0, -6, 24)])[0]
    fond(T, (.002, .005, .016), (.010, .026, .085), (.10, .34, 1.05), tuple(c), 1.3, .85, 5, "spirale")
    anneau(T, tuple(c), .80, .040, (.35, .65, 1.0), .96, .8, 4, .6)
    sujet(T, im, (.6, 1.5, 3.0), (.9, 1.9, 3.0), 1.30, .85, 1.3)
    for i, (a, l, w) in enumerate(((150, .98, .018), (24, 1.05, .018), (82, .52, .012), (196, 1.0, .015), (-22, .98, .015), (226, .98, .010), (-52, 1.0, .010), (118, .72, .010), (52, .74, .010))):
        q = c + u_(a) * np.array((.36, .15))
        foudre(T, q, c + u_(a) * l, (.25, .55, 1.0), w, 30 + i, 3 if i < 5 else 1, .15, .95, (.95, 1, 1))
        halo(T, q, .09, (1.2, 1.9, 2.8), .8, 1.7)
    halo(T, c, .50, (.25, .65, 1.8), .75, 1.7)
    etincelles(T, 50, tuple(c), 1.15, ECLAIR, 7, None, .5, .006, .07, 2.3, .3)
    fini(T, "p66_1")


def a2():
    """Coup de forge : le lingot blanc sur l'enclume, au moment du coup."""
    depart()
    v = Vol((-58, -20, -52), (58, 20, 30), .75)
    w = v.new()
    bo = lambda c, h, r=1.5: np.linalg.norm(np.stack([np.maximum(np.abs(q - a) - (b - r), 0) for q, a, b in zip(np.broadcast_arrays(v.X, v.Y, v.Z), c, h)]), axis=0) - r
    prof = np.interp(v.Z, [-50, -42, -36, -24, -12, -2], [30, 28, 19, 13.5, 17, 24])
    D = np.maximum(np.maximum(np.abs(v.X - 2) - prof, np.abs(v.Y) - np.interp(v.Z, [-50, -40, -24, -4], [17, 15, 10, 13])), np.maximum(-50 - v.Z, v.Z + 2))
    D = np.minimum(D, bo((8, 0, 7), (27, 13, 9.5)))
    corne = np.hypot(np.broadcast_to(v.Y, v.n) / np.interp(v.X, [-56, -19], [.10, 1.0]), (v.Z - 8.5) / np.interp(v.X, [-56, -19], [.10, .82])) - 10.5
    D = np.minimum(D, np.maximum(corne, np.maximum(v.X + 16, -56 - v.X)))
    D = np.minimum(D, np.maximum(bo((40, 0, 11), (11, 11, 5.5)), -9e9))
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    D = np.broadcast_to(D, v.n) + .7 * fbm(P * .11, 3, 3).reshape(v.n)
    o = [v.mesh(D.astype(np.float32), M["fonte"], 45000)]
    o += [armes.poutre([(-22, -1, 21), (2, -1, 20.0), (30, -1, 21.5)], [8.2, 9.0, 8.0], [4.0], "lingot", (0, 0, 1), 4, 12, 14, 0)]
    pose(o, (0, 0, -8), (13, 0, 14), 1.0)
    vue(56, 32)
    lampe(1.05, (1, .34, .05), (1, .55, .16))
    point((0, -14, 30), (1, .62, .20), 40, 6)
    im = photo(o)
    T = Toile()
    c = proj([(3, -6, 17)])[0]
    fond(T, (.012, .008, .006), (.060, .036, .020), (.95, .62, .20), tuple(c), 1.35, .75, 4, "nuage")
    anneau(T, tuple(c), .86, .07, (1, .72, .30), .62, .9, 5, .5)
    sujet(T, im, (3.0, 1.3, .3), (3.0, 1.6, .5), 1.45, .9, 1.3)
    halo(T, c, .46, (2.0, 1.15, .32), .85, 1.6)
    eclat(T, c, BRAISE, .34, 1.2, ((0, .92), (180, .92), (90, .74), (52, .52), (128, .52), (26, .42), (154, .42)), .032)
    etincelles(T, 90, tuple(c), 1.25, BRAISE, 7, 90, 1.0, .0075, .15, 2.8, .15)
    fini(T, "p66_2")


def a3():
    """Transformer : le canon, bouche rouge, et les deux fleches qui le font tourner."""
    depart()
    L = [q for q in montre_seule(C_.canon()) if not q.data.materials[0].name.startswith("foulard")]
    montre_seule(L)
    for q in L:                                                                    # tube en X, dessus en Z
        P = getV(q)
        setV(q, np.stack([P[:, 2], P[:, 1], P[:, 0]], 1))
    P = np.concatenate([getV(q) for q in L])
    c0 = (P.max(0) + P.min(0)) / 2
    autour(L, tuple(c0), (0, 0, 0), .84)
    autour(L, (0, 0, 0), (0, 0, -34), 1.0)
    autour(L, (0, 0, 0), (0, -24, 0), 1.0, (0, 0, 0))
    vue(56, 34)
    lampe(1.25, (.25, .70, .75), (1, .60, .22), (.10, .12, .13))
    im = photo(L)
    T = Toile()
    fond(T, (.004, .014, .016), (.018, .066, .070), (.14, .46, .44), (0, 0), 1.15, .9, 7, "spirale", 1.4)
    for a0_ in (196, 16):                                                          # deux fleches en cercle
        t = np.radians(np.linspace(a0_, a0_ + 118, 26))
        Q = np.stack([np.cos(t) * .86, np.sin(t) * .86], 1)
        q, _, _ = trait([tuple(x) for x in Q], [.012, .050, .058, .058], 40)
        e, d = Q[-1], unit(np.append(Q[-1] - Q[-3], 0))[:2]
        n = np.array((-d[1], d[0]))
        x, y = (X - e[0]) * d[0] + (Y - e[1]) * d[1], (X - e[0]) * n[0] + (Y - e[1]) * n[1]
        f = np.maximum(sstep(0, .25, q), sstep(.012, -.012, np.abs(y) - .150 * (1 - x / .24)) * (x > -.03) * (x < .24))
        T.assombrit(flou(f, 9) * .6)
        T.ajoute(flou(f, 16) * .5, (1.4, .60, .12))
        T.couvre(rampe(np.clip(.60 + .30 * bruit(X * 6, Y * 6, 3, 4) + .25 * Y, 0, 1), BRAISE), f)
    sujet(T, im, (.9, 2.0, 2.0), (3.0, 1.6, .5), 1.45, .95, 1.35)
    b = proj([tuple(np.mean([getV(q).mean(0) for q in L if q.data.materials[0].name.startswith("braise2")], 0))])[0]
    etincelles(T, 40, (0, 0), 1.2, BRAISE, 6, None, .5, .006, .08, 2.2, .4)
    fini(T, "p66_3")


if __name__ == "__main__":
    lancer(dict(zip("P0123", (p, a0, a1, a2, a3))), 66, "sorts_p66")
