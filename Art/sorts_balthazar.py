"""Les cinq icones de sorts de Balthazar (256 x 256), dans la peinture de icones.py.

P Rideau   0 En scene   1 Figurant   2 Changement de decor   3 Salut final
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_balthazar:P 0 1 2 3'   puis   'sorts_balthazar:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_balthazar as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

IVOIRE = (1.0, .84, .56)
R_ = [(0, (.022, .013, .006)), (.25, (.17, .095, .035)), (.55, (.95, .62, .28)), (.82, (2.0, 1.65, 1.10)), (1, (2.9, 2.7, 2.3))]
O_ = [(0, (.004, .002, .010)), (.30, (.026, .016, .055)), (.60, (.085, .055, .17)), (.85, (.24, .17, .42)), (1, (.60, .48, .90))]


def matieres_():
    socle(IVOIRE)
    C_.matieres_()
    mk("velours", (.115, .040, .085), .8, 0.0, lo=.40, hi=2.2, edge=1.5, scale=.05, ao=9, bump=.03, cavity=1.0)
    mk("carton_i", (.030, .024, .040), .55, 0.0, lo=.5, hi=2.4, edge=3.0, scale=.05, ao=5, bump=.02, cavity=.9)


def fond_(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.010, .008, .018), (.034, .026, .050), (.155, .105, .075), c, k, .85, seed, genre)


def lum(k=2.6):
    lumiere((1, .92, .78), k, (1, .74, .40), 8, (.55, .45, 1), 7, (.085, .075, .11))


def masque(P, c=(0, 0), s=1.0, a=0.0, flou_=1.0):
    """Polygone 2D (repere des marionnettes) -> couverture dans la toile."""
    P = np.asarray(P, float) * s @ np.array(((math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)))) + np.asarray(c, float)
    m = np.zeros((S, S), bool)
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
        if abs(y1 - y0) > 1e-9:
            m ^= ((Y > min(y0, y1)) & (Y <= max(y0, y1))) & (X < x0 + (Y - y0) * (x1 - x0) / (y1 - y0))
    return I.flou(m.astype(np.float32), flou_)


def jours(T, L, coul=(2.7, 2.2, 1.5), k=1.0):
    """Decoupes en losange qui laissent passer la lumiere : L = [(x, y, w, h)]."""
    for x, y, w, h in L:
        m = sstep(1.12, .80, np.abs(X - x) / w + np.abs(Y - y) / h)
        T.couvre(np.broadcast_to(np.float32(coul), (S, S, 3)), m * k)
        halo(T, (x, y), max(w, h) * 2.0, (.9, .55, .22), .6 * k, 1.6)


def ombre_(T, P, c, s, a=0.0, k=1.0, lisere=1.0, seed=0):
    """Marionnette d'ombre : corps presque noir, fil de lumiere sur le bord, fumee au pied."""
    m = masque(P, c, s, a, 1.0)
    T.couvre(np.asarray(I.rampe(np.clip(.10 + .22 * bruit(X * 4, Y * 4, 3, seed) + .10 * (Y - c[1]), 0, 1), O_)), m * k)
    b = np.clip(m - I.flou(m, 4), 0, 1) * 2.0
    T.ajoute(b * lisere * k, (1.6, 1.05, .52))
    return m


def p():
    """Rideau : le rideau s'ouvre sur une scene de lumiere ou se dresse une ombre."""
    matieres_()
    o = []
    g = np.random.default_rng(4)
    for s in (1, -1):                                                                          # deux pans releves, en plis
        n, m = 26, 60
        G = np.zeros((n, m, 3))
        for i in range(n):
            w = i / (n - 1)
            x1 = 40 - 27 * math.exp(-((w - .02) / .30) ** 2) + 3 * math.sin(w * 5)
            if w > .62:
                x1 -= 6 * (w - .62) / .38
            for j_ in range(m):
                u = j_ / (m - 1)
                G[i, j_] = (s * (x1 + (62 - x1) * u), -8 + 4.6 * math.cos(u * 26 + 1.2 * math.sin(w * 3)) - 3 * math.exp(-((w - .62) / .10) ** 2), 48 - 104 * w)
        V = G.reshape(-1, 3)
        F = [(i * m + j_, i * m + j_ + 1, (i + 1) * m + j_ + 1, (i + 1) * m + j_) for i in range(n - 1) for j_ in range(m - 1)]
        q = mesh("pan", V, F, M["velours"])
        o.append(q)
        a = np.linspace(0, 1, 20)
        o.append(tu([(s * 39, -15, -17), (s * 47, -18, -19), (s * 60, -14, -12)], [2.4, 2.8, 2.4], 10, "laiton_c", 24))
        o.append(tu([(s * 40, -16, -18), (s * 38, -18, -25), (s * 38, -17, -38)], [2.4, 4.2, 5.2], 12, "laiton_c", None, False))
        o.append(tu(G[:, 0] + (0, -1.5, 0), 1.3, 7, "laiton_a", 40))
    for k in range(5):                                                                         # lambrequin
        c = -44 + 22 * k
        a = np.linspace(-1, 1, 15)
        for r_ in range(4):
            o.append(tu(np.stack([c + a * 12.5, np.full(15, -15. + r_), 47 - (17 - 4.2 * r_) * (1 - a ** 2) ** .8], 1), 3.0, 8, "velours", 24))
        o.append(tu(np.stack([c + a * 12.5, np.full(15, -18.), 44 - 18.5 * (1 - a ** 2) ** .8], 1), 1.4, 7, "laiton_c", 24))
    vue(56, 32)
    lum(2.7)
    im = photo(o)
    T = Toile()
    fond_(T, (0, -.1), 1.2, 4, "rayons")
    halo(T, (0, -.10), .62, (1.7, 1.15, .60), 1.5, 2.2)
    r = np.hypot(X, Y + .06)
    T.couvre(np.asarray(I.rampe(np.clip(1.02 - r * .75, 0, 1), R_)), sstep(.60, .50, r) * .92)
    ombre_(T, C_.SOLDAT, (0, -.20), .0500, 0, 1.0, .5, 3)
    jours(T, [(0, .340, .062, .027), (0, .13, .050, .092)])
    sujet(T, im, (2.6, 1.7, .8), (2.6, 1.7, .8), 1.30, .95, 1.35)
    k = sstep(-.72, -.98, Y)                                                                    # feux de la rampe
    T.ajoute(k * .5, (1.0, .62, .28))
    for x in (-.52, -.18, .18, .52):
        halo(T, (x, -.96), .16, (2.2, 1.6, .9), .8, 1.6)
    etincelles(T, 26, (0, -.4), .9, R_, 5, 90, 1.0, .0055, .05, 2.0, .1)
    fini(T, "p34_P")


def a0():
    """En scene : le cerf de papier noir charge hors du cercle de lumiere."""
    matieres_()
    a = math.radians(-9)
    o = C_.decoupe(C_.CERF, (0, 0, 0), (math.cos(a), 0, math.sin(a)), (-math.sin(a), 0, math.cos(a)), 3.0, "carton_i", "laiton_c", 2.75, .75)
    for x, z in ((-5.5, 1.6), (4.6, 2.0)):                                                        # rivets des articulations
        p_ = (A3(math.cos(a), 0, math.sin(a)) * x + A3(-math.sin(a), 0, math.cos(a)) * z) * 2.75
        o.append(H.blob(tuple(p_ + (0, -2.0, 0)), (3.2, 1.8, 3.2), "ivoire_a", sub=3))
    pose(o, (-2, 0, -7), (0, 0, 0), 1.0)
    vue(56, 32, 3, 0)
    lum(2.8)
    im = photo(o)
    T = Toile()
    fond_(T, (-.1, .1), 1.3, 6)
    halo(T, (-.10, .06), .85, (1.0, .66, .32), .9, 2.0)
    r = np.hypot(X + .10, Y - .06)
    T.couvre(np.asarray(I.rampe(np.clip(.98 - r * .55, 0, 1), R_)), sstep(.80, .74, r) * .95)
    g = np.random.default_rng(4)
    L = []
    for i in range(12):                                                                          # l'ombre s'etire derriere lui
        q = np.array((g.uniform(-.65, .15), g.uniform(-.62, .10)))
        L.append(([q + (.12, 0), q - (.25, -.02), q - (.60, -.05 * g.normal()), q - (1.05, .06)], [.02, .075, .055, .004]))
    feu(T, L, O_, 4, .07, .70, 2.0, .4, 0.0, .95)
    sujet(T, im, (2.9, 2.0, 1.0), (2.0, 1.4, .8), 1.15, .7, 1.25)
    e = proj([(np.array((math.cos(a) * 8.6 - math.sin(a) * 7.8, -2.5, math.sin(a) * 8.6 + math.cos(a) * 7.8)) * 2.75 * (1, 1, 1)) + (-2, 0, -7)])[0]
    jours(T, [(e[0], e[1], .040, .030)])
    D = lambda x, z: proj([((x * math.cos(a) - z * math.sin(a)) * 2.75 - 2, -2, (x * math.sin(a) + z * math.cos(a)) * 2.75 - 7)])[0]
    jours(T, [(*D(x, z), .042, .070) for x, z in ((-2.8, 1.0), (-.4, .9), (2.0, 1.2))])
    etincelles(T, 34, (.3, 0), 1.1, R_, 5, 0, .6, .006, .09, 2.2, .1)
    fini(T, "p34_0")


def a1():
    """Figurant : une main gantee de blanc pose le soldat d'ombre au bout de ses fils."""
    matieres_()
    s = 2.35
    c = A3(0, 0, -16)
    o = C_.decoupe(C_.SOLDAT, c, (1, 0, 0), (0, 0, 1), 3.2, "carton_i", "laiton_c", s, .70)
    o += C_.decoupe([(-1.2, 1.4), (6.0, 1.0), (10.4, 5.2), (9.4, 6.4), (5.4, 3.4), (-1.4, 3.6)], c + A3(6, -3.0, 13), (1, 0, 0), (0, 0, 1), 2.2, "carton_i", "laiton_c", s * .95, .60)
    o += [H.blob(tuple(c + A3(7.4, -5.4, 18.5)), (2.8, 1.6, 2.8), "ivoire_a", sub=3)]
    o += [tu([c + A3(30, -4, -32), c + A3(30, -4, 42)], 1.5, 8, "ivoire_a"), tu([c + A3(30, -4, 40), c + A3(30, -4, 46), c + A3(30, -4, 60)], [1.2, 4.0, .1], 6, "laiton_c", None, False)]
    b = A3(0, -6, 53)                                                                            # croix de marionnettiste
    x_ = [tu([b + (-31, 0, 3), b + (31, 0, -3)], [2.6, 2.6], 8, "ivoire_a"), tu([b + (0, -10, 0), b + (0, 10, 0)], 2.4, 8, "ivoire_a"), H.blob(tuple(b), (4.2, 4.2, 4.2), "laiton_c", sub=3)]
    o += x_
    for h, q in (((-28, 0, 3), (-9.5, 0, 12)), ((0, 0, 0), (0, 0, 34)), ((28, 0, -3), (27.5, -3, 24))):
        o.append(tu([b + h, c + A3(*q)], .55, 5, "feu_b"))
    pose(o, (-3, 0, 2), (0, 0, 0), .86)
    vue(56, 32)
    lum(2.8)
    im = photo(o)
    T = Toile()
    fond_(T, (0, .4), 1.25, 8)
    yb = -.80                                                                                     # douche de lumiere
    w = .20 + .52 * np.clip((1.05 - Y) / 1.9, 0, 1)
    T.couvre(np.asarray(I.rampe(np.clip(.52 + .26 * (1 - np.abs(X + .05) / w) - .10 * Y, 0, 1), R_)), sstep(1.0, .80, np.abs(X + .05) / w) * .78 * sstep(yb - .03, yb + .02, Y))
    r = np.hypot((X + .05) / .80, (Y - yb) / .17)
    T.couvre(np.asarray(I.rampe(np.clip(1.0 - r * .35, 0, 1), R_)), sstep(1.02, .92, r) * .95)
    r = np.hypot((X + .02) / .44, (Y - yb + .01) / .070)                                              # flaque d'ombre
    T.couvre(np.broadcast_to(np.float32((.012, .008, .022)), (S, S, 3)), sstep(1.1, .7, r) * .92)
    sujet(T, im, (2.8, 1.9, .9), (2.2, 1.5, .9), 1.20, .9, 1.25)
    D = lambda x, z: proj([(c + A3(x * s, -2.5, z * s)) * .86 + (-3, 0, 2)])[0]
    jours(T, [(*D(0, 10.7), .058, .024), (*D(-.4, 5.6), .048, .085)])
    etincelles(T, 26, (-.05, -.6), .8, R_, 5, 90, 1.0, .0055, .06, 2.2, .1)
    fini(T, "p34_1")


def a2():
    """Changement de decor : la lanterne magique projette, l'homme passe d'un cote a l'autre."""
    matieres_()
    o = C_.lanterne_magique((0, 0, 0))
    pose(o, (0, 0, -7), (0, 0, 0), 1.75)
    pose(o, (0, 0, 0), (0, 0, 32), 1.0)
    pose(o, (-15, 0, 4), (0, 0, 0), .88)
    vue(60, 34, 12, 0)
    lum(2.8)
    im = photo(o)
    T = Toile()
    fond_(T, (.4, -.3), 1.3, 5)
    e = proj([((np.array((0, -20.5, .4 - 4)) * 1.75) @ np.array(rot(0, 0, 32)).T) * .88 + (-15, 0, 4)])[0]
    u = rot2(-28)
    n = np.array((-u[1], u[0]))
    q, w = (X - e[0]) * u[0] + (Y - e[1]) * u[1], (X - e[0]) * n[0] + (Y - e[1]) * n[1]
    halo(T, (-.2, .1), .85, (.62, .40, .20), .7, 2.0)
    sujet(T, im, (2.6, 1.7, .8), (2.6, 1.8, .9), 1.35, .9, 1.35)
    cone = sstep(1.05, .75, np.abs(w) / (.13 + .42 * np.clip(q, 0, 2))) * sstep(-.02, .06, q)
    T.couvre(np.asarray(I.rampe(np.clip(.93 - .35 * q, 0, 1), R_)), cone * np.clip(.95 - .30 * q, 0, 1) * .85)
    halo(T, e, .34, (2.6, 1.9, 1.1), 1.0, 1.6)
    halo(T, e, .11, (3, 2.9, 2.6), 1.5, 1.6)
    so = tuple(e + u * .78 + (.02, .02))
    halo(T, so, .42, (1.5, 1.05, .55), .7, 1.7)
    ombre_(T, C_.SOLDAT, so, .0400, -.10, 1.0, .6, 4)                                               # l'ombre dans le faisceau
    jours(T, [(so[0] + .043, so[1] + .426, .050, .021), (so[0] + .024, so[1] + .24, .038, .074)])
    fleche(T, (0, 0), .87, 168, 66, .13, R_, 1.15, 3, .16)
    fleche(T, (0, 0), .87, -12, -114, .13, R_, 1.15, 5, .16)
    etincelles(T, 30, tuple(e), 1.0, R_, 5, -28, .6, .006, .08, 2.2, .1)
    fini(T, "p34_2")


def a3():
    """Salut final : toute la troupe d'ombres charge, piques baissees, devant la grande lune de scene."""
    matieres_()
    T = Toile()
    fond_(T, (0, .1), 1.3, 9, "rayons")
    rayons(T, (0, .06), (1.5, 1.0, .5), 1.0, 5, 6, 1.4)
    r = np.hypot(X, Y - .06)
    halo(T, (0, .06), 1.0, (1.2, .78, .36), 1.0, 1.9)
    T.couvre(np.asarray(I.rampe(np.clip(1.02 - r * .52 + .06 * bruit(X * 3, Y * 3, 3, 4), 0, 1), R_)), sstep(.86, .81, r) * .96)
    g = np.random.default_rng(6)
    L = []
    for i in range(16):                                                                             # maree d'ombre au sol
        x = -1.15 + 2.3 * i / 15
        L.append(([(x, -1.15), (x + .04, -.85), (x + .10 * g.normal(), -.62 + .10 * g.normal()), (x + .16 * g.normal(), -.40)], [.16, .15, .08, .003]))
    PIQ = lambda c, s, a, l: [tuple(np.array(c) + np.array((3.6 * s, 4.0 * s))), tuple(np.array(c) + np.array((3.6 * s, 4.0 * s)) + rot2(a) * l)]
    for rg, (K, s, dk) in enumerate((([(-.66, .02), (.66, .02)], .0275, .30), ([(-.36, -.10), (.38, -.10)], .0350, .14), ([(.0, -.24)], .0465, 0))):
        for x, y in K:
            a, b = PIQ((x, y), s, 58 if x <= .1 else 122, 16.5 * s)
            if x > .1:
                a = (x - 3.6 * s, a[1])
                b = tuple(np.array(a) + rot2(122) * 16.5 * s)
            b0 = tuple(np.array(a) - (np.array(b) - np.array(a)) * .55)
            q, _, _ = trait([b0, a, b], [.012 * s / .035, .015 * s / .035, .010 * s / .035], 4)
            T.couvre(np.broadcast_to(np.float32((.012, .008, .020)), (S, S, 3)), sstep(0, .3, q))
            d = unit(np.array(b) - np.array(a))
            f, _, _ = trait([b, tuple(np.array(b) + d * 1.4 * s), tuple(np.array(b) + d * 5.2 * s)], [.010, 1.15 * s, .001], 8)
            T.couvre(np.broadcast_to(np.float32((.020, .012, .030)), (S, S, 3)), sstep(0, .2, f))
            P = np.array(C_.SOLDAT) * ((1, 1) if x <= .1 else (-1, 1))
            m = ombre_(T, P, (x, y), s, 0, 1.0, .55 if rg == 2 else .35, rg)
            T.ajoute(m * dk, (.22, .13, .08))
            jours(T, [(x, y + 10.7 * s, 1.25 * s, .52 * s), (x, y + 6.0 * s, .95 * s, 1.9 * s)] + ([(x - .2 * s, y + 2.6 * s, .6 * s, .9 * s)] if rg else []))
    feu(T, L, O_, 5, .08, .62, 2.0, .4, 0.0, .96)
    for i in range(3):                                                                              # couteaux de lumiere au bord du sol
        halo(T, (-.6 + .6 * i, -1.0), .22, (1.5, .95, .45), .5, 1.6)
    etincelles(T, 44, (0, -.1), 1.2, R_, 7, 90, 1.4, .0065, .06, 2.4, .3)
    fini(T, "p34_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 34)
