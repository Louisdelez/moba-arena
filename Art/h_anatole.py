"""Anatole, le Boxeur des Docks : deux gants-pistons rouges, casquette, bretelles, dragon tatoue ; port de Hoshira (CHAMPIONS_60.md, 62).

Lancer : pool.ps1 'h_anatole:croquis62' | 'h_anatole:champion62' | 'h_anatole:arme62'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from h_hagen import *

brancher(sys.modules[__name__])

SQUELETTE = "Manny"
TEINT = (.400, .232, .150)
NOIR_, NOIRC = A3(.022, .016, .016), A3(.090, .060, .048)
YC = 2.5                                                                        # axe de l'avant-bras dans le repere de la main


def matieres_():
    matieres()
    acier_("fer_h", (.066, .068, .082), rough=.40, lo=.50, hi=2.1, edge=2.3, bump=.10, scale=.06)
    acier_("fer_c", (.270, .275, .315), rough=.32, lo=.60, hi=1.7)
    acier_("laque", (.520, .020, .028), metal=.25, rough=.26, lo=.55, hi=1.55, edge=2.4, scale=.09, bump=.04)
    mk("cadran", (.600, .510, .360), .5, .0, lo=.75, hi=1.25, edge=1.0, scale=.12, ao=4, bump=.03, cavity=.9, genre=None)
    braise_("feu_r", (1.0, .10, .060))
    braise_("feu_j", (1.0, .48, .20))
    for n, c in (("feu_r", (1, .16, .12, 1)), ("feu_j", (1, .6, .3, 1)), ("laque", (.62, .06, .07, 1))):
        M[n].diffuse_color = c


def gant():
    """Gant-piston droit : poing emaille de rouge, quatre pistons aux phalanges, foyer sur le dos de la main, verins le long du bras. Avant = -X, dos de la main = +Y."""
    A, B_ = [], []
    ax = lambda pr, m, seg=20: tour([(r, x) for r, x in pr], m, "x", (0, YC, 0), seg)
    # Poing : trois coques bombees, une ceinture de fer
    B_.append(poutre([(7.5, 2.2, 0), (2.5, 2.0, 0), (-4.6, 1.6, 0)], [8.0, 10.8, 12.3], [7.0, 9.4, 10.5], "laque", (0, 1, 0), 2.9, 28, 12, 22))
    B_.append(poutre([(-3.9, 1.6, 0), (-4.4, 1.6, 0), (-6.7, 1.5, 0), (-7.2, 1.5, 0)], [12.4, 13.2, 13.2, 12.4], [10.6, 11.4, 11.4, 10.6], "fer_h", (0, 1, 0), 2.9, 28, 8, 20))
    B_.append(poutre([(-6.6, 1.5, 0), (-12.0, 1.2, 0), (-17.0, 1.0, 0), (-20.8, 1.3, 0)], [12.3, 12.7, 11.6, 8.2], [10.5, 10.8, 9.8, 6.4], "laque", (0, 1, 0), 2.9, 28, 14, 22))
    for i in range(14):
        a = (i + .5) * TAU / 14
        c, s = math.cos(a), math.sin(a)
        e = (abs(c) ** 2.9 + abs(s) ** 2.9) ** (-1 / 2.9)
        B_.append(net(H.blob((-5.6, 1.55 + s * e * 11.5, c * e * 13.3), (1.0, .9, .9), "fer_c", sub=1), 18))
    # Barre des phalanges, quatre pistons
    B_.append(poutre([(-16.0, 6.4, -11.6), (-18.0, 6.9, -6), (-18.6, 7.1, 0), (-18.0, 6.9, 6), (-16.0, 6.4, 11.6)], [2.6, 3.0, 3.0, 3.0, 2.6], [2.9, 3.3, 3.4, 3.3, 2.9], "fer_h", (-.25, 1, 0), 3.4, 14, 16, 20))
    for i, z in enumerate((-8.3, -2.8, 2.8, 8.3)):
        d = unit(A3(-1, .10, z * .006))
        b = A3(-18.2 + .035 * abs(z) ** 1.5, 7.0, z)
        p = lambda s: b + d * s
        B_.append(net(tube([p(0), p(3.2), p(3.6)], [2.65, 2.65, 2.2], 12, M["fer_h"]), 20))
        B_.append(net(tube([p(2.2), p(2.4), p(3.5), p(3.7)], [2.6, 3.0, 3.0, 2.6], 12, M["cuivre_a"]), 20))
        B_.append(net(tube([p(3.5), p(7.6)], [1.55, 1.55], 10, M["cuivre_a"]), 24))
        B_.append(net(tube([p(4.4), p(5.6)], [1.85, 1.85], 10, M["feu_r"]), 24))
        B_.append(net(tube([p(6.6), p(7.1), p(9.6), p(10.6)], [2.3, 2.85, 2.95, 2.1], 8, M["fer_c"]), 14))
    # Machoire basse, pouce
    B_.append(poutre([(-15.0, -5.2, -10.6), (-18.6, -5.6, -5), (-19.4, -5.7, 0), (-18.6, -5.6, 5), (-15.0, -5.2, 10.6)], [2.0, 2.4, 2.4, 2.4, 2.0], [2.6, 3.0, 3.1, 3.0, 2.6], "fer_h", (-.2, -1, 0), 3.4, 14, 16, 20))
    for z in (-6.4, 6.4):
        B_.append(net(H.blob((-21.0, -5.7, z), (.9, 1.3, 1.3), "fer_c", sub=2), 18))
    B_.append(poutre([(4.0, -2.0, 8.8), (-1.5, -3.6, 13.6), (-7.5, -5.2, 14.4)], [3.4, 4.2, 4.1], [3.2, 3.9, 3.8], "laque", (.2, 1, -.4), 2.8, 18, 10, 22))
    B_.append(poutre([(-7.0, -5.1, 14.5), (-8.6, -5.6, 14.3)], [4.7, 4.7], [4.4, 4.4], "cuivre_a", (.2, 1, -.4), 2.8, 18, 4, 20))
    B_.append(poutre([(-8.4, -5.5, 14.3), (-12.8, -6.6, 12.8), (-16.6, -7.4, 9.6)], [4.1, 3.8, 2.4], [3.8, 3.5, 2.2], "fer_h", (.2, 1, -.4), 2.8, 18, 10, 20))
    # Foyer sur le dos de la main : grille de fer devant la braise
    c = (1.2, 0, 0)
    B_.append(tour([(6.6, 8.4), (6.9, 11.2), (6.5, 12.6), (5.4, 13.2), (4.9, 12.9), (4.8, 11.6), (.05, 11.6)], "cuivre_a", "y", c, 20))
    B_.append(tour([(4.75, 11.75), (4.2, 12.1), (.05, 12.4)], "feu_r", "y", c, 16, angle=0))
    B_.append(net(H.blob((1.2, 12.0, 0), (2.2, .8, 2.2), "feu_j", sub=2), 0))
    for z in (-2.7, 0, 2.7):
        l = math.sqrt(5.2 ** 2 - z * z)
        B_.append(poutre([(1.2 - l, 12.6, z), (1.2, 13.4, z), (1.2 + l, 12.6, z)], [.55], [.6], "fer_h", (0, 1, 0), 4, 8, 8, 20))
    for i in range(6):
        a = i * TAU / 6 + .5
        B_.append(net(H.blob((1.2 + math.cos(a) * 6.0, 12.9, math.sin(a) * 6.0), (.75, .6, .75), "fer_c", sub=1), 18))
    # Arete de fer sur le dessus, du foyer a la barre
    B_ += tranche([(-5.4, 12.2, 0), (-11.5, 12.4, 0), (-17.0, 10.2, 0)], [(0, 2.6), (.5, 1.9), (1, 1.6)], [(0, 2.6), (.5, 1.9), (1, 1.6)], [(0, 1.0), (1, .8)], [(-1, .2, "fer_c"), (-.55, 1, "fer_h"), (.55, 1, "fer_c"), (1, .2, None)], 14, nrm=(-.12, 1, 0), angle=16)
    # Poignet, manchon, cercle du coude
    B_.append(ax([(8.0, 6.0), (9.9, 6.6), (10.2, 8.6), (9.0, 9.4)], "cuivre_a", 22))
    A.append(ax([(8.6, 8.8), (8.2, 10.0), (8.5, 15.5), (8.0, 16.6)], "fer_h", 22))
    A.append(ax([(8.4, 15.4), (9.7, 15.8), (9.9, 17.8), (8.4, 18.4)], "cuivre_a", 22))
    A.append(ax([(7.0, 17.5), (7.0, 24), (7.9, 30), (8.2, 33)], "cuirb" if "cuirb" in M else "cuir", 18))
    A.append(ax([(8.3, 30.6), (9.9, 31.0), (10.4, 33.6), (9.6, 35.2), (8.6, 35.0)], "fer_h", 22))
    A.append(ax([(10.0, 31.4), (10.7, 31.8), (10.8, 32.8), (10.1, 33.2)], "laque", 22))
    for x in (21.4, 26.0):
        A.append(ax([(7.3 + .02 * x, x - .9), (8.0 + .02 * x, x - .6), (8.0 + .02 * x, x + .6), (7.3 + .02 * x, x + .9)], "cuivre_a", 20))
    for a in (.95, -.95, PI):                                                      # verins
        e = A3(0, math.cos(a), math.sin(a))
        q = lambda x, r: A3(x, YC, 0) + e * r
        A.append(net(tube([q(17.6, 10.6), q(18.0, 10.6), q(25.6, 10.7), q(26.0, 10.7)], [1.5, 1.95, 1.95, 1.5], 10, M["fer_h"]), 20))
        A.append(net(tube([q(25.4, 10.7), q(32.4, 10.8)], [1.05, 1.05], 8, M["fer_c"]), 24))
        A.append(net(tube([q(24.4, 10.7), q(25.4, 10.7)], [2.2, 2.2], 10, M["cuivre_a"]), 20))
        A.append(net(tube([q(20.6, 10.6), q(21.4, 10.6)], [2.12, 2.12], 10, M["feu_r"]), 20))
        for x in (17.4, 32.6):
            A.append(net(H.blob(tuple(q(x, 10.6)), (1.8, 1.8, 1.8), "fer_h", sub=2), 24))
    # Manometre, deux echappements
    g = (12.4, 0, 0)
    A.append(tour([(3.2, 9.4), (3.4, 11.4), (4.0, 11.8), (4.1, 13.2), (3.6, 13.8), (3.1, 13.6), (3.0, 13.0), (.05, 13.0)], "cuivre_a", "y", g, 18))
    A.append(tour([(3.0, 13.05), (.05, 13.15)], "cadran", "y", g, 16, angle=0))
    A.append(poutre([(12.4 + .5, 13.45, -.5), (12.4 - 1.9, 13.4, 1.9)], [.45, .12], [.16], "feu_r", (0, 1, 0), 4, 6, 3, 20))
    for i in range(7):
        a = -.6 + i * .72
        A.append(net(tube([(12.4 + math.cos(a) * 2.7, 13.2, math.sin(a) * 2.7), (12.4 + math.cos(a) * 2.0, 13.25, math.sin(a) * 2.0)], .14, 4, M["corps"]), 0))
    for s in (1, -1):
        P = [(9.4, 7.0, s * 7.2), (13.0, 10.6, s * 9.4), (18.5, 13.6, s * 10.6), (24.0, 14.6, s * 11.2)]
        A.append(net(tube(spline(np.array(P, float), 12), [1.55] * 12, 9, M["cuivre_a"]), 24))
        d = unit(A3(*P[3]) - A3(*P[2]))
        e = A3(*P[3])
        A.append(net(tube([e - d * .8, e - d * .4, e + d * 2.6, e + d * 3.4, e + d * 3.2], [1.6, 2.1, 2.3, 2.6, 1.9], 9, M["fer_h"]), 20))
        A.append(net(H.blob(tuple(e + d * 2.6), (1.7, 1.7, 1.7), "feu_r", sub=2), 0))
    # Boulons du poignet
    for i in range(8):
        a = i * TAU / 8 + .39
        A.append(net(H.blob((12.6, YC + math.cos(a) * 8.5, math.sin(a) * 8.5), (.9, .8, .8), "fer_c", sub=1), 18))
    return A, B_


def arme_seule():
    A, B_ = gant()
    return A + B_


def vues_arme(c, h):
    return [("a", 180, 8, 130, (900, 800), (5, 2, 0)), ("b", 232, 22, 130, (900, 800), (5, 2, 0)), ("c", -58, 22, 130, (900, 800), (3, 2, 0))]


def dragon(t):
    """Dragon enroule du coude a l'epaule : corps ecailleux, criniere, griffes, braise dans la gueule."""
    encre, rouge = (.030, .042, .075), (.500, .035, .035)
    s = np.linspace(0, 1, 90)
    x = 4.3 * np.sin(s * TAU * 1.10 - 1.3) * (1 - .35 * s ** 3)
    z = -.4 + 6.6 * s                                                              # tient entre la manche dechiree et la bande du coude
    w = np.interp(s, [0, .15, .55, .85, 1], [.05, .36, .74, .70, .52])
    P = np.stack([x, z], 1)
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    for i in range(0, 87, 1):
        t.trace([tuple(P[i]), tuple(P[i + 2])], [w[i], w[i + 2]], encre, .90, False)
    for i in range(6, 84, 3):                                                      # ecailles claires, crete
        a, b = P[i] + n[i] * w[i] * .72, P[i] - n[i] * w[i] * .30
        t.trace([tuple(a), tuple(b + d[i] * .35)], [.05, .10], (.300, .200, .140), .85, False)
        c = P[i] + n[i] * w[i] * .9
        t.trace([tuple(c), tuple(c + n[i] * .55 - d[i] * .45)], [.20, .02], rouge if i % 2 else encre, .92, False)
    for i, sg in ((26, 1), (30, -1), (58, 1), (62, -1)):                           # pattes griffues
        c = P[i] + n[i] * w[i] * sg * .8
        e = c + n[i] * sg * 1.3 + d[i] * .5
        t.trace([tuple(c), tuple(e)], [.36, .22], encre, .9, False)
        for k_ in (-.7, 0, .7):
            t.trace([tuple(e), tuple(e + n[i] * sg * .6 + d[i] * (k_ + .35))], [.15, .02], encre, .9, False)
    h, u, v = P[-1], d[-1], n[-1]                                                  # tete
    t.trace([tuple(h), tuple(h + u * 1.3), tuple(h + u * 2.7 + v * .2)], [.80, .72, .28], encre, .92, False)
    t.trace([tuple(h + u * .9 - v * .5), tuple(h + u * 2.3 - v * 1.05)], [.34, .12], encre, .92, False)
    t.trace([tuple(h + u * 1.3 + v * .25), tuple(h + u * 1.62 + v * .30)], [.15, .15], (.72, .42, .16), .95, False)
    for k_, l in ((.2, 1.3), (.6, 1.7), (1.0, 1.2)):
        t.trace([tuple(h + u * .3 + v * k_ * .6), tuple(h - u * l * .5 + v * (k_ + .7)), tuple(h - u * l + v * (k_ + .8))], [.26, .16, .02], rouge if k_ == .6 else encre, .92, False)
    for a, l in ((-.55, 2.0), (-.25, 2.8), (.05, 2.2)):
        q = h + u * 2.5 - v * .5
        t.trace([tuple(q), tuple(q + u * l * .5 + v * (a * 1.2)), tuple(q + u * l + v * a * 2.6)], [.24, .20, .02], rouge, .92, False)


def ancre(t):
    """Ancre cordee, banderole vide."""
    e, r = (.030, .042, .075), (.500, .035, .035)
    X, Z = .4, 3.4
    p = lambda *L: [(X + a, Z + b) for a, b in L]
    t.trace(p((0, 2.6), (0, -2.6)), [.26, .30], e, .9, False)
    t.trace(p((-1.3, 1.6), (1.3, 1.6)), [.22, .22], e, .9, False)
    a = np.linspace(0, TAU, 13)
    t.trace(p(*[(math.cos(x) * .5, 3.05 + math.sin(x) * .5) for x in a]), [.14] * 13, e, .9, False)
    a = np.linspace(PI + .25, TAU - .25, 11)
    t.trace(p(*[(math.cos(x) * 2.2, -.7 + math.sin(x) * 2.0) for x in a]), [.10, .18, .26, .31, .34, .35, .34, .31, .26, .18, .10], e, .9, False)
    for s in (1, -1):
        t.trace(p((s * 2.9, -.7), (s * 2.1, -.2), (s * 1.6, -1.5)), [.05, .28, .05], e, .9, False)
    t.trace(p((-2.6, .7), (-.8, .1), (.9, .9), (2.7, .3)), [.30, .40, .40, .26], r, .92, False)


def casquette():
    """Casquette de docker : huit quartiers de drap, visiere courte, bouton ; un peu de travers."""
    L = []
    c0 = E0 + A3(0, 1.3, 6.0)

    def dome(u, w):
        a = TAU * u
        r = np.interp(w, [0, .10, .28, .52, .76, 1], [1.0, 1.10, 1.30, 1.24, .76, .02]) * (1 + .030 * pli(a * 8, .6) * np.sin(np.clip(w, 0, 1) * PI))
        z = np.interp(w, [0, .10, .28, .52, .76, 1], [0, 1.4, 3.6, 6.8, 8.4, 8.6])
        x, y = np.sin(a) * 8.9 * r, -np.cos(a) * 10.4 * r
        return x, y - 2.4 * np.sin(w * PI * .62), z - .16 * y - .9 * np.clip(-y / 10, 0, 1.4) * np.sin(w * PI)
    G = grille(dome, 16, 57)[:, :-1]
    L.append(coque(G, "tweed", "cuirb", (0, 0, -6), .6, 1.1, .3, .16, 0, 56, 15, True, (1, 0, 0, 0), angle=26))

    def vis(u, w):
        a = (u * 2 - 1) * 1.12
        k = np.clip(1 - np.abs(u * 2 - 1) ** 2.4, 0, 1) ** .7
        r = .98 + (.05 + .60 * k) * w
        return np.sin(a) * 9.0 * r, -np.cos(a) * 10.5 * r, .5 - .16 * (-np.cos(a) * 10.5 * r) - (2.0 + 1.9 * k) * w ** 1.2 - .6 * (1 - np.cos(a))
    L.append(coque(grille(vis, 9, 27), "tweed", "cuirb", (0, 0, -8), .8, .7, .3, .16, 0, 26, 8, False, (0, 1, 1, 1), True, angle=26))
    L.append(net(H.blob((0, -2.2, 8.8 + .2), (1.2, 1.2, .8), "cuirb", sub=2), 24))
    L += [net(q, 24) for q in cabochon((6.4, -8.0, 2.6), 1.25, 1.25, "feu_r", "cuivre_a", (.62, -.78, .05), .6, 10, .5)]
    R = rot(5, -5, -4).T
    for q in L:
        setV(q, getV(q) @ R + c0)
        tag(q, "head")
    return L


def lanterne(c, s=1.0):
    """Petite lampe de papier de Hoshira."""
    c = A3(*c)
    L = [tour([(1.3 * s, -4.3 * s), (3.0 * s, -3.0 * s), (3.5 * s, 0), (3.0 * s, 3.0 * s), (1.3 * s, 4.3 * s)], "papier", "z", tuple(c), 12)]
    L += [tour([(.05, z - .5 * s), (1.7 * s, z - .4 * s), (1.7 * s, z + .4 * s), (.05, z + .5 * s)], "bois", "z", tuple(c), 10) for z in (-4.5 * s, 4.5 * s)]
    for z in (-2.4, 0, 2.4):
        r = 3.62 * s * math.sqrt(max(.1, 1 - (z / 5.6) ** 2))
        L.append(anneau_(c + (0, 0, z * s), (1, 0, 0), (0, 1, 0), r, .16, "cuirb", 13, 4))
    L += gland(tuple(c - (0, 0, 5.2 * s)), 6.5 * s, "ceint", "cuivre_a", .75 * s)
    return L


bd.VUES += (("bras_d", -150, 12, 190, (700, 700), (-34, 0, 132)), ("bras_g", -30, 12, 190, (700, 700), (34, 0, 132)))


def champion62():
    reset()
    rig("Manny")
    mats3(chemise=S_((.430, .375, .300)), laine=S_((.082, .066, .062)), tweed=S_((.150, .108, .078)), cuirb=CUIR_((.120, .052, .030)), ceint=S_((.360, .018, .026)), eponge=S_((.560, .500, .420)), bande=S_((.500, .430, .330)), corde_=S_((.330, .235, .130)),
          papier=((1.0, .26, .14), dict(glow=1)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    taches()
    image_motif("plein", np.ones((64, 64)))
    brode("chemise", "taches", 24.0, (.55, .50, .50), None, .0, .8, ton=True)
    brode("laine", "taches", 26.0, (1.9, 1.7, 1.6), None, .0, .6, ton=True)
    brode("tweed", "asanoha", 2.6, (.075, .052, .040), None, .0, .6)
    brode("tweed", "taches", 14.0, (.55, .55, .62), None, .0, .7, ton=True)
    brode("ceint", "vagues", 6.0, (.560, .070, .055), None, .0, .60)
    brode("eponge", "plein", 9.0, (.420, .022, .030), (2.2, 4.6), .0, .92, .15)
    brode("eponge", "plein", 9.0, (.420, .022, .030), (5.6, 6.6), .0, .92, .15)
    M["crin"].diffuse_color = (.07, .05, .05, 1)
    bd.PLANS.clear()
    bd.PLANS.update(chemise=5.5, laine=6.0, eponge=4.0, tweed=4.0)
    o = []
    k = Chair(o, "homme", {"chest": 1.26, "clav": 1.32, "spine": 1.18, "pelvis": 1.04, "neck": 1.36, "upper": 1.60, "fore": 1.30, "mi": 1.32, "hand": 1.05, "thigh": 1.10, "shin": 1.10, "foot": 1.08, "toes": 1.08})
    bleu = (.250, .120, .150)
    v, T = tete4(k, TEINT, dict(menton=(0, -.30, -.10), menton2=(.55, -.20, -.10), angle=(.95, 0, -.10), arcade=(.15, -.35, -.10), racine=(.25, .35, 0), nez=(.40, .10, -.10), base_nez=(.25, .10, 0), aile=(.45, .05, .05), pommette=(.40, -.25, 0), joue=(.45, 0, .10), bouche=(.20, 0, 0), levre=(0, -.25, -.05)), 15000, 1.05,
                 iris=(.200, .105, .045), sourcil=NOIR_, levres=(.270, .120, .100), poil=NOIR_, barbe=.62, fronce=.48, epais=1.5, regard=(0, -.04),
                 marques=[([(3.9, 3.5), (4.35, 2.3), (4.4, 1.6)], [.03, .17, .05], (.62, .40, .30), .95, False), ([(-3.2, -6.6), (-2.7, -7.6), (-2.9, -8.4)], [.02, .12, .02], (.62, .40, .30), .9, False), ([(-4.7, -1.6), (-3.5, -2.0), (-2.6, -1.8)], [.10, .42, .08], bleu, .38, False)])
    crane_rase(T[0], NOIR_ * 1.4, .86)
    q = crane_cheveux(v, NOIR_ * 1.3, 13.0, 2.2, -5.2, .10, 0, 5.0, faces=2200, gonfle=.12)      # cheveux ras, de la tempe a la nuque
    T.append(tag(tailler(q, 1.8, .7), "head"))

    def casse(P):                                                                 # nez casse : l'arete part a gauche, la pointe revient
        d = P - E0
        k_ = sstep(-5.6, -7.2, d[..., 1]) * np.exp(-(d[..., 0] / 2.3) ** 2) * (.80 * np.exp(-((d[..., 2] + 1.5) / 1.3) ** 2) - .45 * np.exp(-((d[..., 2] + 4.0) / 1.2) ** 2))
        return P + k_[..., None] * A3(1, 0, 0)
    setV(T[0], casse(getV(T[0])))
    T += casquette()
    G = np.array([v.onto(v.nu, [(E0[0] + x, 0, E0[2] - 2.25 + .16 * x - .10 * abs(x) + h) for x in np.linspace(-1.75, 1.75, 11)], (0, -1, 0), .05) for h in (.55, .2, -.2, -.55)], float)      # sparadrap moule sur le nez
    T.append(tag(coque(casse(G), "bande", None, tuple(E0 + (0, 3, -2.2)), .10, .12, .04, .04, 0, 11, 4, False, (0, 0, 0, 0), angle=40), "head"))
    r = np.random.default_rng(62)
    for s in (1, -1):                                                             # boucles courtes sous la casquette
        for i in range(9):
            a = 1.35 + 1.55 * i / 8
            p = E0 + (s * math.sin(a) * 7.9, 1.5 - math.cos(a) * 9.3, 4.4 - 3.2 * max(0, a - 1.5) - (i % 2) * 1.0)
            e = A3(s * math.sin(a), -math.cos(a), 0)
            T.append(tag(meche4([p, p + e * 1.0 + (0, 0, -.6), p + e * .9 + (0, .5, -2.0), p + e * .1 + (0, .7, -2.6)], 1.15, NOIR_ * r.uniform(.8, 1.6), NOIRC, 6, (.7, 1.1, .95, .2), dehors=tuple(e)), "head"))
        for j, z in enumerate((4.6, 2.4, .2, -1.8)):                               # nuque : meches courtes couchees, qui se recouvrent
            for i in range(6):
                a = 1.80 + (PI - 1.80) * (i + .5 * (j % 2) + .1) / 5.8
                e = A3(s * math.sin(a), -math.cos(a), 0)
                g_ = s * r.uniform(-.7, .9)
                p = [np.asarray(v.onto(v.nu, [(E0[0] + e[1] * h * g_, E0[1] + 1.0 - e[0] * h * g_, E0[2] + z - 2.6 * h)], tuple(e), w_)[0], float) for h, w_ in ((0, .35), (.45, .75), (1.0, .55), (1.45, .15))]
                T.append(tag(meche4(p, 1.75 - .16 * j, NOIR_ * r.uniform(.8, 1.7), NOIRC, 6, (.8, 1.1, .8, .10), dehors=tuple(e), ep=.36), "head"))
    log("tete")
    tv, D = k.vt, k.T
    av = lambda P, e=1.6: tv.onto(D, P, (0, -1, 0), e)
    dos = lambda P, e=1.6: tv.onto(D, P, (0, 1, 0), e)
    # Peau : torse, bras nus tatoues
    o.append(chairm_(k, TRONC, lambda p: p[:, 2] > 118, TEINT, "auto", .6, nom="gorge", gonfle=.35))
    q = chairm_(k, BRAS + AVANT, lambda p: p[:, 0] < 0, TEINT, "auto", .85, nom="bras")
    o.append(tatoue(q, k.a * (-1, 1, 1), (k.b * 2 - k.a) * (-1, 1, 1), "dragon", dragon, tour=.95))
    q = chairm_(k, BRAS + AVANT, lambda p: p[:, 0] > 0, TEINT, "auto", .85, nom="bras")
    o.append(tatoue(q, k.a, k.b * 2 - k.a, "ancre", ancre, tour=-.95))
    # Chemise ouverte sur le torse, une manche roulee, l'autre arrachee
    q, G = veste_(tv, D, "chemise", None, None, 152.5, 103.0, lambda w: np.interp(w, [0, .10, .30, .46, 1], [.66, .56, .30, .05, .035]), .85, lambda w: .3 + 1.5 * np.sin(np.clip(w * 1.02, 0, 1) ** 2.2 * PI), 10, .62, n=26, m=80, nu=70, seed=4)
    o.append(q)
    for i, w in enumerate((13, 16, 19, 22)):
        p = (G[w, 0] + G[w, -1]) / 2 + (0, -1.0, 0)
        o.append(tag(net(H.blob(tuple(p), (.65, .4, .65), "bois", sub=2), 20), "auto"))
    k.membre(fourreau(k.b, k.a, (.70, .985), ([.70, .78, .88, .985], [10.4, 10.7, 10.4, 8.4]), "chemise", None, 4, .8, 16, 44, .6, .5, (0, 0), fronce=((.80, .08, 30, .7),), dos=True, seed=5, nv=12), "auto", "l")
    k.membre(fourreau(k.b, k.a, (.64, .74), ([.64, .69, .74], [10.8, 11.7, 11.0]), "chemise", None, 6, .5, 8, 40, 1.1, .5, (0, 0), dos=True, seed=9, nv=6), "auto", "l")
    dm = dechire(22, 6, (0, .07), 0)
    TH = np.linspace(-PI, PI, 44, endpoint=False)[None]
    G = enroule(k.vb, k.A, k.b, k.a, TH, .885 + dm(TH[0] / TAU + .5) + (.985 - .885 - dm(TH[0] / TAU + .5)) * np.linspace(0, 1, 8)[:, None], 1.0, 20, 1.0, True)
    k.membre(coque(G, "chemise", None, tuple(k.a), .5, .4, .1, .1, 0, 42, 7, True, (0, 0, 0, 0), True, angle=28), "auto", "r")
    # Pantalon de laine taille haute, bretelles de cuir a pinces de cuivre
    o.append(repere_etoffe(chairm_(k, TRONC, lambda p: (p[:, 2] < 107) & (p[:, 2] > 86), TEINT, "auto", .4, "laine", "taille", 1.5)))
    for s in (1, -1):
        zv, zd = np.linspace(111, 145, 9), np.linspace(147, 111, 9)
        P = np.concatenate([[av([(s * float(np.interp(z, [111, 122, 134, 145], [9.0, 10.4, 12.6, 14.6])), 0, z)], float(np.interp(z, [111, 118, 128, 145], [4.3, 4.7, 4.0, 3.1])))[0] for z in zv], [(s * 15.4, -3.5, 152.2), (s * 14.4, 4.0, 153.6)], dos([(s * float(np.interp(z, [111, 122, 132, 147], [-6.5, -2.0, 5.0, 11.4])), 0, z) for z in zd], 3.0 + .5 * (s > 0))])
        o.append(ruban(P, 1.7, "cuirb", "ceint", (1, 0, 0), "auto", 0, .7, .4, 64, dehors=(0, 0, 130)))
        for P_ in (P[:4], P[::-1][:4]):
            S_p = spline(np.asarray(P_), 40)
            c = S_p[3]
            n_ = rayon_(c)
            o += tags(boucle4(c + n_ * 1.0, n_, (0, 0, 1), 2.6, 2.2, "cuivre_a", .42), "belly")
            o.append(tag(net(H.blob(tuple(c + n_ * .8 + (0, 0, -2.4)), (1.0, .8, 1.0), "cuivre_a", sub=2), 20), "belly"))
        c = np.asarray(P[4])                                       # coulant
        o += tags(boucle4(c + rayon_(c) * 1.0, rayon_(c), (0, 0, 1), 2.5, 1.7, "cuivre_a", .40), "chest")
    # Serviette autour du cou
    P = np.concatenate([av([(6.4, 0, 129), (6.4, 0, 134), (6.8, 0, 139), (7.8, 0, 144)], 4.0), [(9.2, -5.5, 151.8), (9.4, 3.5, 156.6), (4.5, 8.8, 157.8), (-4.5, 8.8, 157.8), (-9.4, 3.5, 156.6), (-9.2, -5.5, 151.8)], av([(-7.8, 0, 144), (-6.8, 0, 137), (-6.2, 0, 130), (-5.6, 0, 122)], 4.0)])
    q = ruban(P, 3.7, "eponge", None, (1, 0, 0), "chest", 0, 1.1, .5, 76, [1.05, 1, .95, .92, .85, .85, .92, .95, 1, 1.05], m=9, dehors=(0, 0, 128))
    o.append(q)
    for e, d_ in ((P[0], unit(P[0] - P[1])), (P[-1], unit(P[-1] - P[-2]))):         # franges
        for i in range(9):
            x = (i - 4) * .86
            o.append(tag(meche4([e + (x, -.3, .4), e + d_ * 1.5 + (x, -.5, 0), e + d_ * 3.0 + (x * 1.04, -.3, 0)], .5, (.50, .44, .36), (.62, .56, .46), 4, (1, .9, .4), dehors=(0, -1, 0)), "chest"))
    # Ceinture de soie, noeud, lanterne, croc de docker, corde
    for i in range(5):
        o.append(bague(tv, D, 108.4 - 2.5 * i, 1.9, .5 * (-1) ** i, .8 + i, "ceint", None, 2.7 + .25 * (i % 3), .8, t="belly" if i < 2 else "pelvis", bord=.3))
    n0 = tv.onto(D, [(0, -4.5, 101)], (1, 0, 0), 3.4)[0]
    o.append(tag(tailler(H.blob(tuple(n0), (2.6, 2.9, 3.1), "ceint", sub=3), 2.4, .7), "pelvis"))
    ond = lambda P: .30 * np.clip((100 - P[:, 2]) / 50, 0, 1) ** 1.3
    for l, w, y, sd in ((40, 3.6, -6.0, 0), (29, 3.0, -1.0, 1)):
        P = [n0, n0 + (2.2, y * .4, -l * .25), n0 + (4.4, y * .8, -l * .62), n0 + (4.8, y, -l)]
        o.append(ruban(P, w, "ceint", None, (.25, -1, 0), "skirt", ond, .5, .4, 24, [.45, .85, 1, 1.05], vrille=.25 * (-1) ** sd, dehors=(0, 0, 80)))
    c = tv.onto(D, [(0, 5.0, 101)], (1, 0, 0), 4.2)[0]
    o.append(tag(net(tube([c, c + (1.2, .6, -3), c + (1.8, .8, -7)], .22, 5, M["corde_"]), 0), "skirt"))
    o += tags(lanterne(c + (1.8, .8, -12.0), 1.12), "skirt")
    c = tv.onto(D, [(0, -5.0, 102)], (-1, 0, 0), 3.2)[0]                            # croc : poignee de bois en T, pointe d'acier
    K = spline(np.array([c + (-.6, 0, 2.0), c + (-1.0, 0, -8), c + (-1.6, -.5, -18), c + (-1.8, -4.5, -24.5), c + (-1.8, -10.5, -24.0), c + (-1.8, -13.0, -18.0)], float), 24)
    o.append(tag(net(tube(K, np.interp(np.linspace(0, 1, 24), [0, .7, 1], [1.05, 1.0, .05]), 8, M["fer_h"]), 22), "pelvis"))
    o.append(tag(poutre([c + (-.6, -6.2, 3.4), c + (-1.0, 0, 3.0), c + (-.6, 6.2, 3.4)], [1.3, 1.7, 1.3], [1.4, 1.8, 1.4], "bois", (0, 0, 1), 2.6, 10, 10, 20), "pelvis"))
    o.append(tag(anneau_(c + (-.7, 0, .4), (0, 1, 0), (1, 0, 0), 1.7, .5, "cuivre_a", 11, 6), "pelvis"))
    for i in range(4):                                                              # glene de corde dans le dos
        a = np.linspace(0, TAU, 25)
        c = A3(-10.5, 17.0 + .7 * (i % 2), 94.0)
        o += tags(corde(np.stack([c[0] + np.cos(a) * (8.6 + .5 * math.sin(i * 2)), c[1] + .5 * np.sin(a * 2 + i) + i * .5, c[2] + np.sin(a) * (10.2 + .6 * math.cos(i * 3))], 1), 1.0, "corde_", n=44, seg=5), "pelvis")
    o += tags(corde([(-10.5, 17.2, 103.5), (-10.9, 20.4, 101.5), (-10.4, 20.2, 98.5), (-10.4, 16.0, 98.0)], .8, "corde_", n=16, seg=5), "pelvis")
    # Jambes
    k.membre(fourreau(k.g + (0, 0, -8), k.h + (.4, 0, 0), (0, 1), ([0, .10, .30, .62, 1], [7.6, 8.4, 9.8, 11.0, 11.4]), "laine", None, 7, 1.25, 28, 52, fronce=((.12, .10, 40, 1.0), (.80, .12, 34, .8)), seed=3, nv=24))
    k.membre(fourreau(k.p, k.g, (.26, 1.02), ([.26, .34, .52, .80, 1.02], [7.6, 8.4, 8.8, 9.0, 8.4]), "laine", None, 6, 1.15, 22, 48, .6, .5, (0, 0), fronce=((.38, .10, 40, 1.0), (.60, .10, 34, .6)), dos=True, seed=12, nv=20), "calf_l")
    k.membre(fourreau(k.p, k.g, (.22, .33), ([.22, .275, .33], [8.5, 9.1, 8.6]), "laine", None, 5, .4, 7, 44, 1.0, .5, (0, 0), dos=True, seed=14, nv=5), "calf_l")
    F = chausse(k, "cuirb", "sombre", 24, 0, 1.08)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, 1.3, np.maximum(vj.Z - 2.4, .02 - vj.Z), "sombre", 1300, .3), 3.0, .6), "foot_l")
    k.membre(tailler(plaque(vj, F, .2, 1.2, np.maximum(vj.Y + 12.5 + .3 * vj.Z, 1.6 - vj.Z), "fer_h", 900, .3), 3.0, .8), "foot_l")
    I_ = np.argwhere(np.asarray(F) < 0)                                            # bout reel du pied dans le volume
    I_ = I_[I_[:, 1] < I_[:, 1].min() + 8]
    tx, ty = float(vj.X.ravel()[I_[:, 0]].mean()), float(vj.Y.ravel()[I_[:, 1].min()])
    q = H.blob((tx - .3, ty + 5.4, 4.0), (6.1, 6.6, 4.7), "fer_h", sub=3)              # coque de docker : bout rond et large
    P = getV(q)
    P[:, 2] = np.maximum(P[:, 2], 1.0)
    setV(q, P)
    k.membre(tailler(q, 2.6, .8), "foot_l")
    q = H.blob((tx - .3, ty + 6.0, 1.2), (6.7, 7.8, 1.6), "sombre", sub=3)
    P = getV(q)
    P[:, 2] = np.maximum(P[:, 2], .02)
    setV(q, P)
    k.membre(q, "foot_l")
    for i in range(5):                                                             # lacets
        z = 8.0 + 2.4 * i
        p = vj.onto(F, [(k.p[0] - 1.9, 0, z), (k.p[0], 0, z + .9), (k.p[0] + 1.9, 0, z + 1.8)], (0, -1, 0), .5)
        p2 = vj.onto(F, [(k.p[0] + 1.9, 0, z), (k.p[0], 0, z + .9), (k.p[0] - 1.9, 0, z + 1.8)], (0, -1, 0), .75)
        k.membre(net(tube(p, .30, 4, M["ceint"]), 0), "calf_l" if z > 11 else "foot_l")
        k.membre(net(tube(p2, .30, 4, M["ceint"]), 0), "calf_l" if z > 11 else "foot_l")
    for s_, dx in ((1, 0), (-1, .5)):                                               # poches a rabat, coutures claires, clous de cuivre
        P = [k.h + A3(3.4, -11.4, -6.5), k.h + A3(7.4, -9.6, -10.5), k.h + A3(10.6, -4.6, -13.0)]
        k.membre(ruban(P, 1.0, "cuirb", None, (0, 0, 1), "auto", 0, .5, .3, 14, dehors=tuple(k.h + A3(0, 0, -10))), "auto", "l" if s_ > 0 else "r")
        for q_ in (P[0], P[2]):
            k.membre(net(H.blob(tuple(q_ + unit(q_ - k.h - A3(0, 0, -10)) * .6), (.9, .9, .9), "cuivre_a", sub=2), 20), "auto", "l" if s_ > 0 else "r")
    c = k.g + A3(.4, 0, 3.0)                                                         # piece cousue au genou droit
    P = np.array([[c + (x, -10.2 - .5 * (1 - (x / 5) ** 2), z) for x in np.linspace(-4.6, 4.6, 7)] for z in np.linspace(5, -7, 7)])
    k.membre(coque(P, "tweed", None, tuple(c), .5, .4, .1, .1, 0, 8, 8, False, (0, 0, 0, 0), angle=26), "calf_l", "r")
    k.membre(tirets([c + (-3.8, -11.4, 4.2), c + (3.8, -11.4, 4.2), c + (3.9, -11.2, -6.2), c + (-3.9, -11.2, -6.2), c + (-3.8, -11.4, 4.2)], (0, -1, 0), "corde_", 1.6, 1.0, .22, .3, "calf_l"), "calf_l", "r")
    # Coussin de portefaix : cuir cloute sur la seule epaule droite
    f_, S, nn_ = epauliere_(k, "r", 2, 7.4, "cuirb", "ceint", None, 1.12, 7.4, -7.0, 1.2, 1.12, 1.3, 1.0)
    for u_ in np.linspace(.08, .92, 8):
        p = f_(u_, 5.6, 1.5)
        k.membre(net(H.blob(tuple(p), (.95, .95, .95), "cuivre_a", sub=1), 20), "pad_l", "r")
    # Bandes aux coudes, gants-pistons
    for q in bandage(k.vb, k.A, k.c, k.b, .70, 1.12, 5, 2.0, "bande", .5, 4):
        k.membre(q, "lowerarm_l", "lr")
    A, B_ = gant()
    for L, t in ((A, "lowerarm_l"), (B_, "hand_l")):
        for q in L:
            to_hand(q, -1)
            setV(q, getV(q) * (-1, 1, 1))
            q.data.flip_normals()
            k.membre(q, t, "lr")
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
