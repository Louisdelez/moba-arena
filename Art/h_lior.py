"""Lior, le Voleur de Cartes : aventurier des Marches, gantelet-boussole au bras droit (voir CHAMPIONS.md, fiche 10).

Lancer : pool.ps1 'h_lior:croquis10' | 'h_lior:champion10' | 'h_lior:arme10'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot10 import *

brancher(sys.modules[__name__])

TEINT = (.500, .290, .180)
CHATAIN, MIEL = A3(.120, .052, .026), A3(.420, .200, .075)
ELEC = A3(.18, .62, 1.0)
YC = 2.5                                                                        # axe de l'avant-bras dans le repere de la main


# ------------------------------------------------------------------ Carte volee : motif du foulard et des papiers
def motif_carte(res=512):
    """Courbes de niveau, route en pointilles et croix du tresor ; se repete sans couture."""
    y, x = np.meshgrid((np.arange(res) + .5) / res * TAU, (np.arange(res) + .5) / res * TAU, indexing="ij")
    h = np.sin(x + 1.1) * np.cos(y) + .6 * np.sin(2 * y + 1.6 * np.sin(x)) + .35 * np.cos(3 * x - y + 1)
    f = np.abs((h * 2.4) % 1 - .5) * 2
    g = np.hypot(np.gradient(h, axis=0), np.gradient(h, axis=1)) * 2.4 * 2
    A = np.clip(1.4 - (1 - f) / np.maximum(g, 1e-4) / 1.5, 0, 1) * .55
    r = np.abs(y - (3.1 + .9 * np.sin(x + .4) + .35 * np.sin(2 * x))) - .085                                  # la route
    A = np.maximum(A * (r > .16), (r < 0) * ((x / TAU * 14) % 1 < .58))
    for cx, cy in ((4.7, 4.9), (1.5, .95)):
        a, b = (x - cx) * .707 + (y - cy) * .707, (x - cx) * .707 - (y - cy) * .707
        k = np.maximum(np.minimum(np.abs(a), np.abs(b)) - .085, np.maximum(np.abs(a), np.abs(b)) - .46)
        A = np.maximum(A * (np.hypot(a, b) > .62), k < 0)
    motif("carte", A)


# ------------------------------------------------------------------ L'arme
def matieres_():
    matieres()
    braise_("cristal", (.045, .33, 1.0))
    braise_("cristal2", (.42, .80, 1.0))
    acier_("laiton_a", (.520, .290, .085), rough=.27)
    acier_("email", (.018, .058, .150), metal=.45, rough=.2, hi=1.9)
    mk("cadran", (.600, .510, .360), .5, .0, lo=.75, hi=1.25, edge=1.0, scale=.12, ao=4, bump=.03, cavity=.9, genre=None)
    M["cristal"].diffuse_color, M["cristal2"].diffuse_color = (.06, .45, 1, 1), (.6, .9, 1, 1)


def boussole():
    """Gantelet-boussole : avant-bras cuirasse de laiton, cadran, aiguille-lame, arc gradue de sextant tendu de lumiere ; un cristal dans le poing."""
    A, B_ = [], []
    P_ = lambda x, a, r: (x, YC + math.cos(a) * r, math.sin(a) * r)
    # Fourreau de cuir, ecailles d'email cerclees
    A.append(tour([(4.6, 9.0), (5.3, 9.6), (5.2, 20), (6.4, 33.5), (5.4, 35)], "cuir", "x", (0, YC, 0), 16))
    for i, (x0, x1, r0, r1) in enumerate(((9.0, 18.0, 6.3, 7.2), (16.6, 26.5, 7.2, 8.3), (25.0, 35.5, 8.2, 10.4))):
        def pl(u, v, x0=x0, x1=x1, r0=r0, r1=r1):
            a = (u * 2 - 1) * 1.95
            x = x0 - 2.0 * (1 - np.abs(u * 2 - 1) ** 1.3) + (x1 - x0) * v
            r = (r0 + (r1 - r0) * v) + .55 * np.cos(a * 3) ** 2
            return x, YC + np.cos(a) * r, np.sin(a) * r
        A.append(coque(grille(pl, 9, 27), "email", "laiton_a", (x0 + 5, YC, 0), .75, .85, .34, .18, -.6, 24, 8, False, (1, 1, 1, 1), fil=(.55, .30), angle=20))
        for s in (1, -1):                                                         # meridiens graves
            for a in (.95, 1.45):
                q = np.linspace(0, 1, 8)
                r = r0 + (r1 - r0) * q + .55 * math.cos(a * 3) ** 2 + .80
                P = np.stack([x0 + 1.2 + (x1 - x0 - 2.6) * q, YC + math.cos(a) * r, s * math.sin(a) * r], 1)
                A.append(net(tube(P, [.04, .20, .20, .20, .20, .20, .20, .04], 4, M["cristal"]), 24))
    for x, r in ((12.5, 5.6), (21.5, 6.2), (30.5, 7.0)):                          # sangles sous le bras
        th = np.linspace(-1.35, 1.35, 13) + PI
        for dx in (0,):
            G = np.array([[(x + k, YC + math.cos(a) * (r + .5), math.sin(a) * (r + .5)) for a in th] for k in (-1.1, -.4, .4, 1.1)])
            A.append(coque(G, "cuirb" if "cuirb" in M else "cuir", None, (x, YC, 0), .5, .3, .1, .1, -.3, 12, 3, False, (0, 0, 0, 0), angle=26))
        A += boucle4((x, YC - r - .9, 0), (0, -1, 0), (0, 0, 1), 1.5, 1.7, "laiton_a", .34)
    # Rose des vents ouverte au coude
    for i in range(7):
        a = (i - 3) * .60
        l = 13.0 if i % 2 else 7.5
        e = A3(0, math.cos(a), math.sin(a))
        c = A3(33.0, YC, 0) + e * 9.6
        A += tranche([c, c + A3(.55, 0, 0) * l * .5 + e * l * .22, c + A3(.92, 0, 0) * l + e * l * .55], [(0, 2.4), (.3, 2.7), (1, 0)], [(0, 2.4), (.3, 2.7), (1, 0)], [(0, 1.0), (1, .12)],
                     [(-1, .05, "laiton_a"), (-.45, .8, "email" if i % 2 else "laiton_a"), (0, 1.25, "email" if i % 2 else "laiton_a"), (.45, .8, "laiton_a"), (1, .05, None)], 12, nrm=unit(e - A3(.45, 0, 0)), angle=14)
    # Cadran
    c = A3(21.0, 0, 0)
    A.append(tour([(6.0, 8.5), (9.4, 10.2), (11.4, 11.6), (11.7, 12.6), (11.7, 13.6), (10.9, 14.3), (10.0, 14.1), (9.8, 13.3), (.05, 13.3)], "laiton_a", "y", c, 32, angle=20))
    A.append(tour([(9.7, 13.2), (9.6, 13.45), (.05, 13.45)], "cadran", "y", c, 32, angle=0))
    for i in range(32):
        a = i * TAU / 32
        l = 1.9 if i % 8 == 0 else 1.3 if i % 4 == 0 else .8
        A.append(net(tube([c + (math.cos(a) * 9.4, 13.55, math.sin(a) * 9.4), c + (math.cos(a) * (9.4 - l), 13.55, math.sin(a) * (9.4 - l))], .17, 4, M["corps"]), 0))
    for i in range(8):                                                            # rose a huit branches, une moitie claire, une moitie sombre
        a = i * TAU / 8
        l, w = (7.6, 1.5) if i % 2 == 0 else (5.2, 1.1)
        d, e = A3(math.cos(a), 0, math.sin(a)), A3(-math.sin(a), 0, math.cos(a))
        b, z = c + (0, 13.5, 0), A3(0, .75, 0)
        for s, m_ in ((1, "email"), (-1, "laiton_a")):
            V = [b + z * .1, b + d * w * 1.2 + e * s * w, b + d * l, b + d * w * 1.2 + z]
            o = mesh("rose", V, [(0, 1, 3), (1, 2, 3), (0, 3, 2)], M[m_])
            bpy_normales(o)
            A.append(net(o, 5))
    for i in range(8):
        a = (i + .5) * TAU / 8
        A.append(net(H.blob(tuple(c + (math.cos(a) * 11.1, 14.0, math.sin(a) * 11.1)), (.75, .6, .75), "laiton_a", sub=1), 20))
    # Arc gradue de sextant : il porte la corde de lumiere
    R, ya = 26.0, 13.6
    a = np.radians(np.linspace(0, 74, 9))
    C = [(c[0] - math.cos(t) * R, ya, math.sin(t) * R) for t in a] + [(c[0] - 8.5, ya, 30.0), (c[0] - 13.5, ya, 33.6), (c[0] - 19.0, ya, 34.5)]
    wa = [(0, 2.5), (.55, 2.3), (.72, 1.7), (.86, 1.5), (1, 0)]
    arc_ = tranche(C, wa, wa, [(0, 1.15), (.7, .95), (1, .12)], [(-1, .06, "tranchant"), (-.60, .8, "laiton_a"), (-.42, 1.0, "cadran"), (.38, 1.0, "laiton_a"), (.60, .9, "corps"), (1, .35, None)], 46, nrm=(0, 1, 0), angle=20)
    for i in range(1, 15):
        t = math.radians(i * 5.0)
        r0, r1 = R - 1.1, R + (.9 if i % 3 == 0 else .1)
        for s in (1, -1):
            arc_.append(net(tube([(c[0] - math.cos(t) * r0, ya + s * 1.12, math.sin(t) * r0), (c[0] - math.cos(t) * r1, ya + s * 1.12, math.sin(t) * r1)], .15, 4, M["corps"]), 0))
    t = math.radians(47)
    e = A3(-math.cos(t), 0, math.sin(t))
    arc_ += tranche([c + (0, ya, 0) + e * 10.8, c + (0, ya, 0) + e * 17, c + (0, ya, 0) + e * 24], [(0, 2.0), (.5, 1.0), (1, 1.7)], [(0, 2.0), (.5, 1.0), (1, 1.7)], .75, [(-1, .3, "laiton_a"), (0, 1, "laiton_a"), (1, .3, None)], 12, nrm=(0, 1, 0), angle=18)
    b = A3(c[0] - 9.5, ya, 31.0)                                                  # moyeu et cristal au bout de la branche
    arc_ += [net(q, 24) for q in cabochon(tuple(b + (0, 1.0, 0)), 1.5, 1.5, "cristal2", "laiton_a", (0, 1, 0), .8, 9, .6)] + [net(q, 24) for q in cabochon(tuple(b - (0, 1.0, 0)), 1.5, 1.5, "cristal2", "laiton_a", (0, -1, 0), .8, 9, .6)]
    q = A3(c[0] + 23.5, 15.4, 0)
    arc_ += [net(tube([b + (.8, .6, .3), q + (0, 0, .7)], .34, 5, M["cristal"]), 0), net(tube([b + (.8, -.6, .3), q + (-1.5, 0, .7)], .22, 4, M["cristal2"]), 0)]
    A += deux(arc_, 2)
    # Aiguille : une lame de boussole, moitie lumiere, moitie acier
    y0 = 16.2
    W = [(0, 1.7), (.10, 3.6), (.24, 5.0), (.40, 4.6), (.72, 2.6), (1, 0)]
    A += tranche([(c[0], y0, 0), (c[0] - 60.0, y0, 0)], W, W, [(0, 1.5), (.3, 1.7), (.8, 1.1), (1, .1)], [(-1, 0, "tranchant"), (-.60, .72, "laiton_a"), (-.50, .90, "corps"), (-.28, 1.0, "laiton_a"), (-.20, 1.15, "cristal"), (0, 1.45, "cristal2"), (.20, 1.15, "laiton_a"), (.28, 1.0, "corps"), (.50, .90, "laiton_a"), (.60, .72, "tranchant"), (1, 0, None)], 46, nrm=(0, 1, 0), angle=18)
    W = [(0, 1.7), (.18, 2.6), (.5, 2.0), (.72, 1.9), (.86, 4.4), (1, .2)]
    A += tranche([(c[0], y0, 0), (c[0] + 28.0, y0, 0)], W, W, [(0, 1.5), (.8, 1.0), (1, .15)], [(-1, .05, "argent_a"), (-.35, .85, "corps"), (0, 1.1, "corps"), (.35, .85, "argent_a"), (1, .05, None)], 26, nrm=(0, 1, 0), angle=18)
    A.append(tour([(2.6, 13.4), (2.9, 14.2), (2.9, y0 + 1.6), (2.1, y0 + 2.6), (.05, y0 + 2.7)], "laiton_a", "y", c, 14))
    A += [net(q, 24) for q in cabochon(tuple(c + (0, y0 + 2.5, 0)), 1.7, 1.7, "cristal2", "laiton_a", (0, 1, 0), 1.3, 10, .5)]
    # Lunette de visee sur le cote, niveau a bulle de l'autre
    A += [tour([(1.5, 9), (2.2, 8.4), (2.2, 6.0), (1.6, 5.4)], "laiton_a", "x", (4, YC + 5.0, 8.8), 12), tour([(1.4, 9), (1.4, 24), (1.8, 24.5), (1.8, 28), (1.3, 28.6), (.05, 28.6)], "corps", "x", (4, YC + 5.0, 8.8), 12), net(H.blob((10.2, YC + 5.0, 8.8), (.5, 1.7, 1.7), "cristal2", sub=2), 0)]
    for x in (15.5, 26.0):
        A.append(tour([(1.35, x - .9), (2.0, x - .6), (2.0, x + .6), (1.35, x + .9)], "laiton_a", "x", (4, YC + 5.0, 8.8), 12))
    A += [tour([(.05, 12), (1.2, 12.3), (1.2, 26.7), (.05, 27)], "cristal", "x", (0, YC + 4.6, -8.6), 9)] + [tour([(1.0, x - 1.1), (1.75, x - .8), (1.75, x + .8), (1.0, x + 1.1)], "laiton_a", "x", (0, YC + 4.6, -8.6), 10) for x in (13, 19.5, 26)]
    # Main : gant cuirasse
    B_.append(tour([(4.5, 5.4), (5.4, 6.0), (5.7, 8.5), (5.2, 9.6)], "laiton_a", "x", (0, 3.0, 0), 16, (1.0, 1.06)))
    B_.append(poutre([(7.8, 5.0, 0), (4.0, 5.9, -.1), (.2, 5.1, -.2)], [3.2, 4.0, 4.1], [.8, 1.0, .7], "email", (0, 1, 0), 4, 12, 6, 20))
    B_ += [net(q, 24) for q in cabochon((3.6, 6.7, 0), 1.6, 1.6, "cristal", "laiton_a", (0, 1, 0), .8, 10, .6)]
    for z, g_ in ((2.85, 1.0), (.85, 1.05), (-1.25, 1.0), (-3.2, .88)):
        N = [A3(-.2, 3.35, z), A3(-3.9 * g_, 2.5 * g_, z), A3(-3.7 * g_, -1.5 * g_, z), A3(-.7, -3.0 * g_, z)]
        for i in range(3):
            p, q_ = N[i], N[i + 1]
            d = unit(q_ - p)
            o_ = unit(np.cross(d, (0, 0, 1))) * (1 if i != 9 else 1)
            o_ = o_ if o_ @ ((p + q_) / 2 - A3(-1.2, .6, z)) > 0 else -o_
            B_.append(poutre([p + d * .5 + o_ * .95, (p + q_) / 2 + o_ * 1.15, q_ - d * .3 + o_ * .95], [.92 * g_, 1.0 * g_, .85 * g_], [.42, .52, .36], "laiton_a" if i != 1 else "email", tuple(o_), 4, 8, 4, 22))
        B_.append(net(H.blob((-.6, 4.7, z), (1.05, .8, .95), "laiton_a", sub=2), 22))
        B_.append(net(pointe([(-.9, 5.2, z), (-1.6, 6.1, z), (-3.0, 6.6, z)], .62, .04, "laiton_a", 6, 5, None, [1, .8, .03]), 16))
    for s, L_, r_ in ((1, 15.5, 2.7), (-1, 12.0, 2.3)):                            # le cristal traverse la paume
        B_.append(net(pointe([(0, 0, 0), (0, 0, s * 5.0), (0, 0, s * (L_ * .62)), (0, 0, s * L_)], r_, .04, "cristal", 10, 6, None, [.72, .74, 1.0, .72, .03], 8), 8))
        B_.append(net(pointe([(1.3, .9, s * 5), (1.7, 1.2, s * 8), (2.0, 1.5, s * 11.5)], 1.1, .04, "cristal2", 6, 5, None, [.8, 1, .03], 8), 8))
        B_.append(tour([(2.0, 4.6), (3.0, 5.0), (3.0, 5.8), (2.2, 6.2)] if s > 0 else [(2.0, -6.2), (3.0, -5.8), (3.0, -5.0), (2.0, -4.6)], "laiton_a", "z", (0, 0, 0), 12))
        for i in range(3):
            a = i * TAU / 3 + .5
            e = A3(math.cos(a), math.sin(a), 0)
            B_.append(net(pointe([e * 2.7 + (0, 0, s * 5.4), e * 3.7 + (0, 0, s * 7.8), e * 2.5 + (0, 0, s * 10.6)], .62, .05, "laiton_a", 7, 5, None, [1, .9, .05]), 18))
    return A, B_


def arme_seule():
    A, B_ = boussole()
    return A + B_


def vues_arme(c, h):
    c = (10, 9, 0)
    return [("a", 90, 0, 235, (900, 620), c), ("b", 60, 25, 235, (900, 620), c), ("c", 180, 8, 235, (900, 620), c)]


# ------------------------------------------------------------------ Coiffure
def boucles(v, cap):
    """Tignasse bouclee : de grosses anglaises courtes qui partent en tous sens depuis l'epi du sommet."""
    T = [tag(tailler(crane_cheveux(v, CHATAIN * .75, 7.4, 1.4, -7.8, .9, .5, 4.0, gonfle=.7), 2.6, .8), "head")]
    r = np.random.default_rng(21)
    c0 = E0 + A3(0, 1.7, 2.6)
    L = []
    for el, nb, l0, y_ in ((1.38, 5, 6.2, .2), (1.12, 11, 7.2, 0), (.86, 16, 7.6, 0), (.60, 18, 7.6, 0), (.34, 18, 7.2, 0), (.08, 16, 6.8, 0), (-.18, 14, 6.4, 0), (-.42, 11, 5.8, 0), (-.66, 8, 5.2, 0)):
        for i in range(nb):
            a = TAU * (i + .5 * (len(L) % 2)) / nb + r.uniform(-.10, .10)                      # 0 = devant
            e = el + r.uniform(-.07, .07)
            dv = math.cos(a)
            if dv > .15 and e < .62 - .10 * abs(math.sin(a)) or dv > .08 and e < .36 or dv > -.35 and e < .12 or dv > -.75 and e < -.05:
                continue
            L.append((a, e, l0 * r.uniform(.8, 1.2)))
    for a, e, l in L:
        d = A3(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))
        p = sur_crane(v, cap, [tuple(d), tuple(d * (1.01, 1, 1))], .2, .4, n=2)[0]
        fuit = unit(A3(math.sin(a) + .25, -math.cos(a) * .9 + .10, 0) * (.55 + .5 * math.cos(e)) + A3(0, 0, -.55 + .75 * math.sin(e) ** 3))
        t = unit(fuit - d * (fuit @ d) * .95 + r.normal(0, .16, 3))
        b = unit(np.cross(d, t))
        s = r.choice((-1, 1))
        n = 12
        u = np.linspace(0, 1, n)
        tours = r.uniform(.75, 1.15)
        R_ = np.interp(u, [0, .25, .8, 1], [.3, 1.5, 1.7, 1.0]) * r.uniform(.85, 1.15)
        ph = u * tours * TAU + 2.6
        X = p + np.outer(1.0 + 1.3 * np.sin(u * PI * .62), d) + np.outer(u * l * .82, t) + np.outer(np.cos(ph) * R_, d) + np.outer(np.sin(ph) * R_ * s, b)
        c = CHATAIN * r.uniform(.85, 1.9)
        T.append(tag(meche4(X, r.uniform(1.45, 2.05), c, MIEL * r.uniform(.6, 1.15), n, (.55, 1, 1.05, .9, .05), dehors=d, ep=.62), "head"))
    for x, z, dx, l, w in ((-2.8, 8.2, -1.6, 5.4, 1.35), (-.6, 8.6, -.9, 4.4, 1.25), (1.6, 8.6, 1.5, 5.8, 1.45), (3.9, 7.9, 1.7, 5.0, 1.25), (-4.9, 7.2, -1.5, 5.2, 1.2), (.6, 9.4, .7, 3.4, 1.1)):          # frange qui tombe sur le front
        u = np.linspace(0, 1, 11)
        k = 1 if dx > 0 else -1
        X = E0 + np.stack([x + dx * u + k * .9 * np.sin(u * TAU * 1.05), -6.4 - 2.4 * np.sin(u * PI * .7) - .7 * np.cos(u * TAU * 1.05), z + 1.4 * np.sin(u * PI) - l * u], 1)
        T.append(tag(meche4(X, w, CHATAIN * r.uniform(1.0, 1.8), MIEL * .95, 11, (.6, 1, 1, .8, .04), dehors=(k * .2, -1, .1), ep=.55), "head"))
    return T


def sourire(Y):
    """Coin gauche de la bouche et sourcil gauche releves : le sourire de celui qui a deja vole ta carte."""
    x, z = Y[:, 0], Y[:, 2]
    av = Y[:, 1] < 0
    k = np.exp(-((x - 3.2) / 1.9) ** 2 - ((z + 6.7) / 1.8) ** 2) * av
    q = np.exp(-((x + 2.9) / 1.3) ** 2 - ((z + 6.9) / 1.2) ** 2) * av
    s = np.exp(-((x - 3.8) / 2.0) ** 2 - ((z - 3.0) / 1.2) ** 2) * av
    Y = Y.copy()
    Y[:, 2] += .62 * k + .16 * q + .42 * s
    Y[:, 0] += .30 * k
    Y[:, 1] += .22 * k
    return Y


# ------------------------------------------------------------------ Le champion
def tube_carte(a, b, r, mat, ouvert=False, m_="laiton"):
    """Etui a cartes : corps de cuir, cerclages, couvercle bombe ou rouleaux de papier qui depassent."""
    a, b = A3(*a), A3(*b)
    d = unit(b - a)
    l = np.linalg.norm(b - a)
    p = lambda t: a + d * t
    L = [net(tube([p(0), p(.8), p(l * .5), p(l - .8), p(l)], [r * .92, r, r, r, r * .94], 12, M[mat]), 24)]
    for t, h, k in ((2.0, 2.0, 1.13), (l * .36, .9, 1.10), (l * .66, .9, 1.10), (l - 2.4, 2.2, 1.14)):
        L.append(net(tube([p(t - h), p(t - h * .7), p(t + h * .7), p(t + h)], [r * k * .93, r * k, r * k, r * k * .93], 12, M[m_]), 24))
    L.append(net(tube([p(0), p(-1.6), p(-2.8)], [r, r * .8, r * .25], 12, M[m_]), 24))
    if ouvert:
        u = unit(np.cross(d, (0, 1, .2)))
        w = np.cross(d, u)
        for i, (x, y, h, k) in enumerate(((.30, .2, 13, .52), (-.38, .1, 9, .44), (.05, -.42, 6.5, .40))):
            c = p(l - 3) + (u * x + w * y) * r
            q = np.linspace(0, 3.4 * PI, 26)                                      # papier roule en spirale
            R_ = r * k * (.35 + .65 * q / q[-1])
            G = np.array([[c + (u * math.cos(t) + w * math.sin(t)) * R__ + d * z for t, R__ in zip(q, R_)] for z in np.linspace(h + 3, 0, 4)])
            L.append(_papier(G, c - d * 0))
    else:
        L.append(net(tube([p(l), p(l + 1.6), p(l + 2.8)], [r * 1.05, r * .85, r * .3], 12, M[m_]), 24))
        L.append(net(H.blob(tuple(p(l + 3.3)), (1.1, 1.1, 1.1), m_, sub=2), 22))
    return L


def _papier(G, c):
    return coque(G, "papier", None, tuple(c), .16, .2, .05, .05, -.05, 25, 3, False, (0, 0, 0, 0), True, angle=28)


def champion10():
    reset()
    rig("Manny")
    motif_carte()
    mats3(fauve=CUIR_((.330, .140, .045)), cuirb=CUIR_((.105, .046, .026)), fonce=CUIR_((.062, .034, .028)), creme=S_((.580, .510, .390)), foulard=S_((.022, .150, .640)), pantalon=S_((.070, .066, .082)), papier=S_((.640, .530, .350)), doubl=S_((.235, .165, .105)), tricot=S_((.075, .040, .030)),
          laiton=LAITON_((.430, .245, .068)), lueur=GLOW_(tuple(ELEC)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("foulard", "carte", 15.0, (.420, .660, .900), None, .0, .85)
    brode("papier", "carte", 9.0, (.230, .100, .050), None, .0, .8)
    brode("doubl", "carte", 17.0, (.520, .390, .230), None, .0, .6)
    M["crin"].diffuse_color = (.25, .12, .06, 1)
    bd.PLANS.clear()
    bd.PLANS.update(fauve=6.5, creme=6.0, pantalon=6.0, cuirb=4.5, fonce=5.0)
    o = []
    k = Chair(o, "homme", {"chest": .93, "clav": .95, "spine": .90, "pelvis": .93, "neck": .98, "upper": .94, "fore": .95, "mi": .96, "thigh": .92, "shin": .96})
    v, T = tete4(k, TEINT, dict(menton=(0, .10, .85), menton2=(-.10, .05, .80), angle=(-.15, 0, .60), arcade=(0, .30, .18), racine=(0, .20, 0), nez=(0, .30, .35), base_nez=(0, .15, .30), aile=(.02, .10, .15), pommette=(-.05, 0, .05), joue=(.42, -.45, .20), bouche=(.05, 0, .20), levre=(0, -.18, .22)), 14000, 1.02, retouche=sourire,
                 iris=(.44, .235, .050), sourcil=CHATAIN * .55, levres=(.400, .175, .130), fronce=.05, epais=1.12, taches=230, regard=(.05, .02),
                 marques=[([(4.7, 3.55), (4.25, 2.5), (4.35, 1.7)], [.02, .085, .02], (.690, .440, .330), .95, False),
                          ([(-5.35, -1.7), (-4.05, -3.0)], [.05, .12, .05], tuple(ELEC * .75), .95, False), ([(-4.0, -1.75), (-5.3, -3.0)], [.05, .12, .05], tuple(ELEC * .75), .95, False)])
    T += boucles(v, v.nu - 1.2)
    T.append(tag(anneau_(E0 + (8.2, 2.0, -3.6), (0, 1, 0), (0, 0, 1), 1.0, .22, "laiton", 13, 5), "head"))
    log("tete")
    tv, D = k.vt, k.T
    # Peau visible, chemise ouverte
    o.append(chair_(k, TRONC, lambda p: (p[:, 2] > 121) & (p[:, 2] < 151) & (np.abs(p[:, 0]) < 11) & (p[:, 1] < 6), TEINT, "gorge", .7))
    dc = dechire(20, 3, (0, 1.4), 1)
    q, _ = veste_(tv, D, "creme", None, None, 150.0, 97.0, lambda w: np.interp(w, [0, .12, .36, .50, 1], [.62, .50, .24, .035, .03]), .75, lambda w: .5 * np.sin(w * PI), 9, .45, seed=4)
    o.append(q)
    for s in (1, -1):                                                           # col de chemise rabattu
        P = tv.onto(D, [(s * 6.8, 0, 150), (s * 7.4, 0, 144), (s * 6.6, 0, 136), (s * 3.6, 0, 128)], (0, -1, 0), 1.9)
        o.append(ruban(P, 2.7, "creme", None, (1, 0, -.1), "chest", 0, .45, .4, 16, [.8, 1.15, .95, .15], dehors=(0, 30, 135)))
    for z in (121, 114.5, 108):
        p = tv.onto(D, [(.6, 0, z)], (0, -1, 0), 1.7)[0]
        o.append(tag(net(H.blob(tuple(p), (.75, .4, .75), "laiton", sub=2), 20), "belly"))
    P = np.concatenate([[(-7.0, 2.0, 153)], tv.onto(D, [(-5.4, 0, 146), (-2.2, 0, 136.5), (.3, 0, 132.5), (2.8, 0, 137), (5.6, 0, 146)], (0, -1, 0), .7), [(7.0, 2.0, 153)]])           # cordon et cle volee
    o.append(tag(net(tube(spline(P, 26), .24, 5, M["fonce"]), 24), "chest"))
    p = P[3] + (0, -.8, -1.4)
    o += [tag(anneau_(p, (1, 0, 0), (0, 0, 1), 1.15, .34, "laiton", 13, 5), "chest"), tag(net(tube([p + (0, 0, -1.1), p + (0, 0, -5.6)], .34, 5, M["laiton"]), 22), "chest")] + [tag(poutre([p + (0, 0, z), p + (1.5, 0, z)], [.3], [.36], "laiton", (0, 0, 1), 5, 6, 2, 22), "chest") for z in (-5.3, -4.0)]
    # Blouson d'aviateur : cuir fauve, bas tricote, col de mouton
    ouv = lambda w: np.interp(w, [0, .25, .6, 1], [.78, .74, .62, .52])
    q, G = veste_(tv, D, "fauve", "cuirb", "doubl", 149.5, 109.0, ouv, 1.4, lambda w: 1.9 * np.sin(np.clip(w, 0, 1) ** 1.5 * PI * .80) ** 1.2, 6, .7, seed=2, fil=(.75, .30), bord=.95)
    o.append(q)
    a = np.linspace(.50, TAU - .50, 90)[None]                                    # taille tricotee, a cotes
    w = np.linspace(0, 1, 5)[:, None]
    G2 = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), a, (109.6 - 6.4 * w - 70) / 90, 2.0 + .6 * np.sin(w * PI), 34, .8)
    G2 = G2 + unit(G2 * (1, 1, 0) + (0, 1.2, 0)) * (.32 * np.sin(a * 46))[..., None]
    o.append(tag(coque(G2, "tricot", None, (0, -1, 106), .5, .4, .12, .1, 0, 178, 4, False, (0, 0, 0, 0), True, angle=30), "belly"))
    for s in (1, -1):                                                           # revers fourres, fermeture eclair
        n = 20
        e = G[:n, 0] if s > 0 else G[:n, -1]                                     # u = 0 : bord gauche du personnage
        i_ = G[:n, 7] if s > 0 else G[:n, -8]
        d = unit(e * (1, 1, 0) + (0, 1.2, 0))
        t_ = np.linspace(0, 1, 7)[None, :, None]
        larg = np.interp(np.linspace(0, 1, n), [0, .3, .75, 1], [.70, .80, .55, .15])[:, None, None]
        Q = e[:, None] + (i_ - e)[:, None] * t_ * larg * 1.25 + d[:, None] * (1.0 + .8 * np.sin(t_ * PI * .62))
        o.append(tag(coque(Q, "doubl", "cuirb", (0, 0, 130), .7, .7, .26, .16, -.4, 8, 16, False, (0, 1, 1, 1), True, angle=24), "chest"))
        for j_ in range(2, 25, 1):
            p = (G[j_, 0] if s > 0 else G[j_, -1]) + d[min(j_, n - 1)] * .9
            if j_ >= 17:
                o.append(tag(net(H.blob(tuple(p), (.42, .42, .42), "laiton", sub=1), 20), "chest"))
    o += [applique(tv, D, 12.2, 127.0, 4.3, 4.4, 4.0, "fauve", "cuirb", .7, .55, fil=(.5, .25)), applique(tv, D, 12.2, 130.6, 4.6, 1.8, 4.9, "cuirb", "laiton", .6, .35)]        # poche de poitrine
    p = tv.onto(D, [(12.4, 0, 129.6)], (0, -1, 0), 6.0)[0]
    o.append(tag(net(H.blob(tuple(p), (.9, .6, .9), "laiton", sub=2), 20), "chest"))
    p = tv.onto(D, [(9.6, 0, 134)], (0, -1, 0), 4.2)[0]                          # carte pliee qui depasse de la poche
    f = lambda u, w: (9.8 + 5.4 * u, p[1] - .4 + .5 * np.abs((u * 3) % 1 - .5) + 1.0 * u ** 2, 132.0 + (6.0 - 1.4 * u) * (1 - w))
    o.append(pan(f, "papier", None, 5, 13, .2, .2, (10, 30, 130), "chest", 0, (0, 0, 0, 0), None, None, 12, 4))
    haut = lambda p: A3(p[0], p[1] - .5, 0) * (1, 1, 1)
    o.append(mouton([(-6.6, -13.0, 134.5), (-10.4, -11.8, 142.0), (-12.4, -6.5, 148.6), (-12.0, .5, 152.8), (-7.6, 8.4, 155.0), (0, 11.0, 155.6), (7.6, 8.4, 155.0), (12.0, .5, 152.8), (12.4, -6.5, 148.6), (10.4, -11.8, 142.0), (6.6, -13.0, 134.5)], 2.7, 1.45, 260, 6500, seed=3, larg=(.35, .85, 1, 1.1, 1.1, 1.1, 1, .85, .35)))
    # Manches : couture d'epaule, coudieres ; la droite s'arrete au gantelet
    k.membre(fourreau(k.c + (k.b - k.c) * .24, k.a, (0, .97), ([0, .10, .34, .50, .70, .86, 1], [5.4, 5.9, 6.5, 6.9, 7.0, 7.0, 6.2]), "fauve", None, 4, .55, 30, 44, fronce=((.36, .12, 30, .8), (.62, .10, 34, .6), (.12, .06, 44, .5)), seed=5, nv=26), "auto", "l")
    k.membre(fourreau(k.b, k.a, (.02, .97), ([0, .12, .40, .70, .86, 1], [6.9, 7.6, 7.2, 7.1, 7.0, 6.2]), "fauve", "cuirb", 4, .6, 22, 44, .5, .9, (1, 0), fronce=((.14, .10, 34, .8), (.45, .12, 30, .6)), dos=True, seed=8, nv=18), "auto", "r")
    for c_, m_, l0 in (("l", "fauve", 11.0), ("r", "cuirb", 13.5)):                # epaulettes de cuir qui couvrent la couture
        S = k.a + A3(-2.4, 0, 2.2)

        def ep_(u, w, l0=l0):
            x = u * 2 - 1
            q = w * (l0 - 1.6 * np.abs(x) ** 2.2)
            return np.moveaxis(S + A3(.88, 0, -.40) * q[..., None] + A3(0, 1, 0) * (np.sin(x * 1.35) * (7.0 + .9 * np.sin(w * PI)))[..., None] + A3(.42, 0, .92) * (np.cos(x * 1.35) * 7.0 + .3 - 2.4 * w ** 2.2)[..., None], -1, 0)
        k.membre(coque(grille(ep_, 11, 17), m_, "cuirb" if m_ == "fauve" else "laiton", tuple(S - (0, 0, 9)), .7, .8, .30, .18, -.5, 16, 9, False, (0, 1, 1, 1), fil=(.7, .32), angle=22), "pad_l", c_)
        for u_ in (.16, .84):
            p = np.array([float(x) for x in ep_(np.array(u_), np.array(.80))])
            k.membre(net(H.blob(tuple(p + unit(p - S) * .8), (.95, .95, .95), "laiton", sub=2), 22), "pad_l", c_)
    d_, f_, l_ = repere(k.b, k.c)
    k.membre(tailler(H.blob(tuple(k.b - unit(A3(-.6, -1.0, .2)) * 3.2), (5.6, 5.6, 6.6), "cuirb", sub=3), 3.6, .8), "auto", "l")
    P0 = k.c + (k.b - k.c) * .25                                                 # poignet de mouton a gauche
    ax_ = unit(k.b - k.c)
    ring = [P0 + (f_ * math.cos(a) + l_ * math.sin(a)) * 4.9 for a in np.linspace(0, TAU, 14)]
    o.append(mouton(ring, 1.5, 1.15, 70, 1900, seed=9, larg=(1, 1), t="lowerarm_l"))
    G = lambda u, w: np.moveaxis(k.a + (k.b - k.a) * (.24 + .30 * w)[..., None] + A3(.76, 0, .64) * 0 + (lambda a: (repere(k.a, k.b)[1] * np.cos(a)[..., None] + repere(k.a, k.b)[2] * np.sin(a)[..., None]) * 7.9)((u - .5) * 1.25 + 1.45), -1, 0)
    k.membre(coque(grille(G, 7, 9), "foulard", "creme", tuple(k.a + (k.b - k.a) * .4), .45, .5, .18, .12, -.3, 10, 7, False, (1, 1, 1, 1), angle=24), "upperarm_l", "l")          # ecusson cousu
    # Mains : mitaine a gauche, gant de cuir sous le gantelet
    o.append(main_(k, 1, "chair", TEINT))
    q = main_(k, 1, "fonce", None, .28, .4, lambda p: np.linalg.norm(p - k.c, axis=1) < 10.2)
    o.append(q)
    o.append(main_(k, -1, "fonce", None, .20, .34))
    # Foulard bleu : deux tours, un noeud, deux longues pointes qui volent derriere l'epaule gauche
    o += echarpe(((151.6, 9.6, 2.7, 1.4), (155.6, 8.7, 2.3, -1.2)), "foulard")
    o.append(tag(tailler(H.blob((8.6, 2.6, 153.0), (3.4, 3.6, 3.3), "foulard", sub=3), 2.2, .8), "neck"))
    onde = lambda z0, z1: (lambda P: .85 * np.clip((z0 - P[:, 2]) / (z0 - z1), 0, 1) ** 1.1)
    ch = dechire(9, 2, (0, 5), 1)
    for (X, w_, sd) in (([(8.6, 4, 153), (13.5, 13.0, 152), (17.0, 21.0, 138), (20.5, 26.5, 116), (22.0, 33.0, 93), (27.0, 40.0, 70)], 6.0, 0), ([(8.6, 4, 152), (10.0, 14.5, 148), (9.5, 21.0, 132), (12.0, 27.0, 112), (9.0, 30.5, 94)], 5.0, 2)):
        P = spline(A3(*X), 40)
        t_ = np.linspace(0, 1, 40)
        tg = unit(np.gradient(P, axis=0))
        sd_ = unit(np.cross(tg, A3(-.2, 1.0, .25)))
        no = np.cross(tg, sd_)
        u = np.linspace(-1, 1, 9)
        W = w_ * np.interp(t_, [0, .12, .4, 1], [.30, .62, .95, 1.10])
        G = P[:, None] + sd_[:, None] * (W[:, None] * u)[..., None] + no[:, None] * ((1.5 * np.sin(u[None] * 3.4 + t_[:, None] * 7 + sd) + 1.0 * np.sin(u[None] * 7 + t_[:, None] * 4)) * np.interp(t_, [0, .2, 1], [.3, .8, 1.3])[:, None])[..., None]
        G[-1] += tg[-1] * ch((u + 1) / 2)[:, None]
        o.append(tag(coque(G, "foulard", "creme", tuple(P.mean(0) - no.mean(0) * 40), .35, .7, .14, .10, 0, 12, 34, False, (0, 1, 1, 1), True, angle=26), "cape", onde(150, 72)))
    # Tubes a cartes dans le dos, harnais
    for a, b, r_, m_, ou in (((11.5, 17.5, 101), (-13.5, 14.5, 170), 4.4, "cuirb", True), ((17.5, 15.5, 112), (-5.0, 19.0, 174), 3.6, "fauve", False), ((5.0, 17.5, 97), (-20.0, 13.0, 160), 3.5, "fonce", False)):
        o += tags(tube_carte(a, b, r_, m_, ou), "chest")
    for t in (.28, .62):                                                        # sangles qui serrent les trois tubes
        c = [A3(*a) + (A3(*b) - A3(*a)) * t for a, b in (((17.5, 15.5, 112), (-5.0, 19.0, 174)), ((11.5, 17.5, 101), (-13.5, 14.5, 170)), ((5.0, 17.5, 97), (-20.0, 13.0, 160)))]
        P = [c[0] + (4.0, -3.0, 1.0), c[0] + (3.0, 3.4, 1.0), c[1] + (0, 5.2, 0), c[2] + (-3.0, 3.6, -1.0), c[2] + (-4.0, -3.0, -1.0)]
        o.append(ruban(P, 1.5, "fonce", "laiton", (.4, 0, 1), "chest", 0, .6, .35, 26, dehors=(0, 0, 135)))
    for s, X in ((1, [(8, 12.5, 106), (15.2, 7.0, 109), *tv.onto(D, [(13.5, 0, 113), (9.0, 0, 122), (2, 0, 131), (-6, 0, 140), (-10.5, 0, 145)], (0, -1, 0), 5.2), (-14.0, -4.0, 153.0), (-13.0, 5, 153.5), (-9, 13.5, 148)]),):
        o.append(ruban(X, 1.9, "fonce", "laiton", (1, 0, .3), "auto", 0, .7, .4, 60, dehors=(0, 0, 130)))
    p = tv.onto(D, [(5.4, 0, 127)], (0, -1, 0), 6.0)[0]
    o += tags(boucle4(p + (0, -.6, 0), (.1, -1, .1), unit(A3(.72, 0, -.7)), 2.6, 2.5, "laiton", .42), "chest")
    # Ceintures, boucle en rose des vents, longue-vue, corde, sacoches
    o.append(bague(tv, D, 100.0, 2.5, .3, .8, "fonce", "laiton", 1.9, .8, t="pelvis", bord=.4))
    o.append(bague(tv, D, 94.5, 2.0, 4.5, -1.2, "cuirb", "laiton", 3.0, .8, t="pelvis", bord=.35))
    p = tv.onto(D, [(0, 0, 100)], (0, -1, 0), 3.0)[0]
    o += tags(cabochon(tuple(p), 2.9, 2.9, "laiton", "laiton", (0, -1, 0), .7, 14, .6), "pelvis")
    for i in range(8):
        a = i * TAU / 8
        l = 2.6 if i % 2 == 0 else 1.7
        o.append(tag(net(pointe([p + (0, -.8, 0), p + (math.cos(a) * l * .4, -.9, math.sin(a) * l * .4), p + (math.cos(a) * l, -.7, math.sin(a) * l)], .5, .03, "lueur" if i % 2 == 0 else "fonce", 5, 4, None, [.6, 1, .03]), 14), "pelvis"))
    for x, y, z, sx, sz in ((12.0, -11.5, 91.5, 3.8, 4.6), (17.3, -5.0, 92.0, 3.3, 4.0)):
        rz = math.degrees(math.atan2(-x, -y))
        for q in (poutre([(0, 0, -sz), (0, 0, sz)], [sx], [2.5], "cuirb", (0, 1, 0), 3.4, 12, 4, 20), poutre([(0, -.3, sz * .1), (0, -.3, sz * 1.05)], [sx * 1.08], [2.9], "fauve", (0, 1, 0), 3.4, 12, 3, 20), net(H.blob((0, -3.2, sz * .15), (.9, .6, .9), "laiton", sub=2), 25)):
            o.append(tag(place(tailler(q, 2.6, .5), (x, y, z), (0, 0, -rz)), "pelvis"))
    for i, (x, l) in enumerate(((10.4, 7.5), (13.4, 9.0))):                       # rouleaux dans la sacoche
        o.append(tag(net(tube([(x, -10.2 + i, 94), (x + .8, -9.8 + i, 97 + l)], [1.25, 1.2], 9, M["papier"]), 25), "pelvis"))
        o.append(tag(net(tube([(x + .4, -10.0 + i, 97 + l * .35), (x + .5, -9.95 + i, 98.2 + l * .35)], [1.45, 1.45], 9, M["foulard"]), 25), "pelvis"))
    for i in range(5):                                                          # rouleau de corde sur la hanche droite
        a = np.linspace(0, TAU, 25)
        c = A3(-19.2 - .5 * (i % 2), 1.5 + .5 * i, 87.0 - .8 * i)
        P = c + np.stack([.9 * np.sin(a * 2 + i) + (i - 2) * .75, np.cos(a) * (6.6 + .35 * (i % 3)), np.sin(a) * (9.6 - .3 * i)], 1)
        o.append(tag(net(tube(P, .82, 6, M["corde"]), 30), "pelvis"))
    o.append(tag(poutre([(-18.4, 1.5, 98.0), (-21.8, 2.2, 97.6), (-22.6, 2.4, 94)], [1.8], [.5], "fonce", (0, 1, 0), 4, 8, 6, 22), "pelvis"))
    # Pantalon de toile, genouilleres, hautes bottes a revers
    k.membre(fourreau(k.g + (0, 0, -8), k.h + (.4, 0, 0), (0, 1), ([0, .10, .26, .62, 1], [5.6, 6.1, 6.9, 8.7, 9.6]), "pantalon", None, 4, .7, 28, 52, fronce=((.12, .08, 46, .9), (.82, .12, 34, .8)), seed=3, nv=24))
    for t in (.40, .68):                                                        # etui de cuisse : couteau et carte
        P_ = k.g + (k.h - k.g) * t
        TH = np.linspace(-PI, PI, 34, endpoint=False)[None]
        L_ = np.linspace(1.1, -1.1, 4)[:, None]
        G = np.stack([P_[0] + np.sin(TH) * (8.8 + .9 * (t > .5)) + 0 * L_, P_[1] - np.cos(TH) * (9.3 + .9 * (t > .5)) + 0 * L_, P_[2] + L_ + 1.0 * np.sin(TH)], 2)
        k.membre(coque(G, "cuirb", None, tuple(P_), .7, .3, .16, .12, -.4, 34, 4, True, (0, 0, 0, 0)), "thigh_l", "l")
    o += tags([poutre([(22.6, -5.0, 84), (23.4, -5.6, 63)], [2.8, 1.9], [1.3, .9], "cuirb", (1, 0, 0), 3, 10, 5, 22), poutre([(22.6, -4.8, 86), (22.3, -4.4, 94)], [1.25, 1.45], [1.15, 1.35], "bois", (1, 0, 0), 2.4, 8, 4, 22), poutre([(22.6, -7.6, 85.2), (22.6, -2.2, 85.6)], [.9], [1.4], "laiton", (1, 0, 0), 4, 8, 3, 22)], "thigh_l")
    F = chausse(k, "fonce", "sombre", 47, pointe_=1.02)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, .9, np.maximum(vj.Y + 13.0 + .30 * vj.Z, 1.2 - vj.Z), "fauve", 1200, .3), 3.0, .8), "foot_l")
    k.membre(tailler(plaque(vj, F, .1, 1.3, np.maximum(vj.Z - 2.3, .02 - vj.Z), "sombre", 1400, .3), 3.0, .6), "foot_l")
    k.membre(fourreau(k.p, k.g, (.76, 1.03), ([.76, .84, 1.03], [7.7, 8.1, 7.4]), "fauve", "cuirb", 3, .3, 14, 44, .8, .9, (1, 0), dos=True, seed=6, nv=9), "calf_l")
    k.membre(fourreau(k.p, k.g, (.12, .80), ([.12, .22, .45, .80], [5.8, 5.6, 6.5, 7.1]), "fonce", None, 3, .4, 18, 40, .6, .5, (0, 0), fronce=((.20, .07, 60, .7), (.40, .10, 44, .4)), seed=12, nv=16), "calf_l")
    for t in (.27, .56):
        r_ = float(np.interp(t, [.12, .22, .45, .80], [5.8, 5.6, 6.5, 7.1])) + .9
        k.membre(fourreau(k.p, k.g, (t - .032, t + .032), ([0, 1], [r_, r_]), "cuirb", None, 0, 0, 4, 32, .7, .3, (0, 0), nv=3), "calf_l")
        k.membre(net(H.blob(tuple(k.p + (k.g - k.p) * t + (.3, -r_ - .7, 0)), (1.3, .8, 1.5), "laiton", sub=2), 22), "calf_l")
    for c_, m_, tr_, L_ in (("l", "cuirb", "fauve", 1), ("r", "laiton", "laiton_a", 3)):    # genouillere de cuir cousue, genouillere de laiton a trois lames
        for i in range(L_):
            def gen(u, w, i=i, L_=L_):
                x = u * 2 - 1
                z = (7.6 - 15.0 * w - 2.4 * (np.abs(x) ** 2) * (w * 2 - 1)) if L_ == 1 else (7.4 - 4.6 * i - 6.0 * w - 1.6 * (1 - np.abs(x) ** 1.6) * w)
                r = 8.2 + 1.4 * np.cos(np.clip(z / 9, -1, 1) * PI / 2) + (.9 - .35 * i if L_ > 1 else 0) + .8 * w * (L_ > 1) + 1.1 * np.exp(-(x / .16) ** 2) * (L_ > 1)
                a = x * (.92 - .10 * np.abs(z) / 8)
                return k.g[0] + .4 + np.sin(a) * r, k.g[1] - np.cos(a) * r, k.g[2] + 1.5 + z
            k.membre(coque(grille(gen, 9, 15), m_, tr_, tuple(k.g + (0, 6, 1)), .7, .7, .26, .16, -.5, 14, 8, False, (1, 1, 1, 1), fil=(.5, .25), angle=20), "calf_l" if i else "calf_l", c_)
    A, B_ = boussole()
    o += [tag(to_hand(q, -1), "lowerarm_r") for q in A] + [to_hand(q, -1) for q in B_]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
