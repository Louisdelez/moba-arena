"""Les cinq icones de sorts de Jinpa (256 x 256), dans la peinture de icones.py.

P Souffle   0 Onde   1 Garde   2 Tremblement   3 Coup de la montagne
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_jinpa:P 0 1' 'sorts_jinpa:2 3'   puis   'sorts_jinpa:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from sorts_hagen import *
from icones import H, M, PI, S, X, Y
import h_jinpa as C_

SAFR_ = [(0, (.030, .008, .001)), (.25, (.30, .070, .006)), (.55, (1.20, .42, .040)), (.82, (2.2, 1.25, .30)), (1, (2.9, 2.5, 1.6))]
SAFRAN = (1.0, .50, .08)
G_, D_ = (3.0, 1.5, .45), (2.8, 1.8, .9)


def depart():
    base()
    C_.mats3(safran=C_.S_((.640, .215, .022)), bordeaux=C_.S_((.190, .022, .042)), bande=C_.S_((.520, .420, .300)), laine=C_.S_((.300, .120, .060)), cuirh=C_.CUIR_((.130, .062, .034)))
    C_.matieres_()
    gemme("petale", (.42, .060, .010), (1.0, .34, .040), (1, .86, .48), 1.3, .05, .16, .35)
    gemme("coeur_", (.80, .28, .03), (1.0, .70, .22), (1, .98, .80), 2.4, .05, .10, .3)
    mk("chair_", (.500, .270, .150), .55, lo=.55, hi=1.55, edge=1.3, scale=.07, ao=8, bump=.10)
    mk("roche_", (.110, .080, .070), .85, lo=.40, hi=2.0, edge=1.9, scale=.05, ao=9, bump=.7)
    mk("noir_", (.014, .010, .010), .6)


def lampe(k=1.0):
    lumiere((1, .94, .84), 2.7 * k, (1, .42, .06), 8 * k, (1, .70, .30), 7 * k, (.13, .105, .10))


def nuit(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.015, .007, .009), (.062, .024, .020), (.70, .24, .030), c, k, .85, seed, genre)


def p():
    """Souffle : un lotus s'ouvre, deux vents tournent autour."""
    depart()
    b = []
    for n, l, w, ouv, z, h_ in ((8, 47, 14.0, 74, -15, .2), (8, 42, 13.5, 50, -12, .7), (6, 35, 12.0, 26, -9, .1)):
        for i in range(n):
            a = (i + h_) * TAU_ / n
            t = math.radians(ouv)
            d, e = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
            u, v = np.linspace(-1, 1, 11), np.linspace(0, 1, 15)
            G = []
            for q in v:
                th = t * (1 - .45 * q)                                             # la pointe se redresse
                c = d * (4 + l * q * math.sin(th)) + np.array((0, 0, z + l * q * math.cos(th)))
                W = w * (math.sin(PI * min(1, q * .92 + .05)) ** .75) * (1 - q ** 5)
                nn = -d * math.cos(th) + np.array((0, 0, math.sin(th)))
                G.append([c + e * W * x + nn * (x * x) * W * .42 for x in u])
            b.append(C_.coque(np.array(G), "petale", "coeur_", tuple(d * 4 + np.array((0, 0, 60))), .8, .8, .3, .1, 0, 10, 14, False, (0, 1, 1, 1), True, angle=30))
    b.append(H.blob((0, 0, 3), (7.5, 7.5, 8.5), "coeur_", sub=3))
    montre_seule(b)
    pose(b, (0, 0, -9), (16, 0, 11), 1.0)
    vue(56, 36)
    lampe(1.0)
    im = photo(b)
    T = Toile()
    nuit(T, (0, .05), 1.5, 4)
    halo(T, (0, .05), .85, (1.2, .42, .05), .8, 2.0)
    arc(T, (0, .0), .93, 212, 28, .20, SAFR_, .92, -10, 3, 1.0, 1.8, .95, .9)
    arc(T, (0, .0), .93, 32, -152, .20, SAFR_, .92, -10, 8, 1.0, 1.8, .95, .9)
    sujet(T, im, G_, D_, 1.15, .95, 1.3)
    c = proj([(0, -4, 2)])[0]
    halo(T, c, .30, (2.4, 1.4, .4), .9, 1.6)
    halo(T, c, .09, (2.8, 2.6, 2.0), 1.0, 1.8)
    etincelles(T, 34, tuple(c), 1.1, SAFR_, 5, 90, 1.0, .0058, .06, 2.2, .3)
    fini(T, "p63_P")


def a0():
    """Onde : la tete du baton, et la ligne de vagues qu'elle chasse devant elle."""
    depart()
    o = au_plan(montre_seule(C_.baton()))
    autour(o, (96, 0, 0), (0, -30, 0), 1.42, (-21, 0, -14))
    vue(56, 38)
    lampe(1.1)
    im = photo(o)
    T = Toile()
    P0 = np.concatenate([getV(q) for q in o])
    a = 30
    d, n = u_(a), u_(a + 90)
    c = np.array((.10, .02))
    nuit(T, tuple(c), 1.5, 5, (a,))
    vitesse(T, [([c + n * y - d * .2, c + n * y + d * .7, c + n * y + d * 1.6], w) for y, w in ((-.46, .012), (-.24, .009), (.30, .012), (.52, .009))], (1.7, .70, .10), .8)
    for i, (r, k) in enumerate(((.36, 1.0), (.62, 1.0), (.90, .85), (1.18, .6))):     # croissants qui filent
        e = c + d * (r - .34)
        arc(T, tuple(e), .40 + .26 * r, a - 70, a + 70, .30, SAFR_, 1.0, 0, 3 + i, k * 1.3, 1.4, .95, .7)
        arc(T, tuple(e), .40 + .26 * r, a + 70, a - 70, .20, SAFR_, 1.0, 0, 13 + i, k, 1.0, .9, .7)
    sujet(T, im, G_, D_, 1.60, .95, 1.35)
    halo(T, c, .20, (2.2, 1.0, .2), .8, 1.6)
    etincelles(T, 40, tuple(c), 1.2, SAFR_, 6, a, .6, .006, .10, 2.3)
    fini(T, "p63_0")


def a1():
    """Garde : le chapelet geant se referme en bouclier, l'oeil ouvert au centre."""
    depart()
    b = []
    n = 14
    for i in range(n):
        a = PI / 2 + i * TAU_ / n
        g_ = i % 7 == 0
        c = np.array((math.cos(a) * 36, 0, math.sin(a) * 36))
        q = H.blob((0, 0, 0), (8.6, 8.6, 8.6) if g_ else (7.7, 7.7, 7.7), "perle2" if g_ else "perle", sub=3)
        pose([q], tuple(c))
        b.append(q)
        t = np.array((-math.sin(a), 0, math.cos(a)))
        w = np.array((math.cos(a), 0, math.sin(a)))
        s = np.linspace(0, TAU_, 25)
        b.append(tu(c + np.outer(np.cos(s), w) * (8.7 if g_ else 7.8) + np.outer(np.sin(s), (0, 1, 0)) * (8.7 if g_ else 7.8), .85 if g_ else .55, 6, "coeur_" if g_ else "bronze"))
    s = np.linspace(0, TAU_, 61)
    b.append(tu(np.stack([np.cos(s) * 36, 0 * s, np.sin(s) * 36], 1), 1.6, 8, "bordeaux"))
    b += C_.gland((0, -2, -45), 15, "bordeaux", "coeur_", 2.0)
    e = [H.blob((0, -4, 0), (8.6, 5, 8.6), "coeur_", sub=3), H.blob((0, -8.2, 0), (3.6, 1.8, 3.6), "noir_", sub=3)]
    u = np.linspace(-1, 1, 21)
    for s_ in (1, -1):
        e.append(tu([(x * 24, -2 - 4 * (1 - x * x), s_ * 12.5 * (1 - x * x) ** .9) for x in u], np.interp(np.abs(u), [0, 1], [2.5, .3]), 8, "bronze"))
    montre_seule(b + e)
    pose(b + e, (0, 0, 3), (0, 6, -8), .98)
    vue(56, 34)
    lampe(1.05)
    ib, ie = photo(b), photo(e)
    T = Toile()
    c = np.array((0, .05))
    nuit(T, tuple(c), 1.4, 8, "rayons")
    q = np.hypot(X - c[0], Y - c[1])
    a = np.arctan2(Y - c[1], X - c[0])
    m = sstep(.70, .66, q)
    T.ajoute(m * (.20 + .5 * sstep(.2, .68, q)), (1.1, .42, .05))
    w = np.abs((a * 16 / TAU_ + 40) % 1 - .5)
    T.ajoute(m * sstep(.03, 0, w - .30 * np.clip((.62 - q) / .18, 0, 1)) * sstep(.42, .45, q), (1.3, .60, .10))      # soleil du bandeau
    anneau(T, tuple(c), .93, .035, SAFRAN, 1.0, 1.2, 3, .4)
    sujet(T, ib, G_, D_, 1.40, .9, 1.3)
    halo(T, c, .44, (1.6, .70, .10), .8, 1.8)
    sujet(T, ie, G_, D_, 1.40, .8, 1.3)
    halo(T, c + (0, .0), .26, (2.2, 1.2, .3), .6, 1.6)
    etincelles(T, 32, (0, 0), 1.25, SAFR_, 5, None, .5, .0055, .07, 2.2, .75)
    fini(T, "p63_1")


def a2():
    """Tremblement : le pied bande frappe le sol, les cercles s'ouvrent."""
    depart()
    L = [([(-6, 0, 66), (-6, 0, 44), (-7, 1, 18), (-7, 0, -4), (-6, 0, -14)], [13.5, 13.2, 9.6, 7.4, 8.2]), ([(-6, 0, -16), (6, 0, -20), (18, 0, -24), (26, 0, -25.5)], [8.0, 7.8, 6.6, 5.2]), ([(-13, 0, -22), (-7, 0, -23)], [5.4, 6.0])]
    for i, y in enumerate((-6.4, -2.6, 1.0, 4.2, 7.0)):                             # orteils
        L.append(([(22, y, -25.4), (30 - .9 * i, y, -25.6), (33.5 - 1.6 * i, y * 1.02, -26.4)], [3.1 - .25 * i, 2.9 - .25 * i, 2.3 - .2 * i]))
    b = [silhouette(L, "chair_", 1.6, .6, 40000, ((-40, -24, -36), (46, 24, 72)))]
    s = np.linspace(0, TAU_, 41)
    J = C_.spline(np.array([(-6, 0, 40), (-7, .6, 18), (-7, 0, -4), (-6, 0, -12)], float), 11)
    for i, (P, r) in enumerate(zip(J, np.interp(np.linspace(0, 1, 11), [0, .35, .7, 1], [12.8, 10.6, 8.4, 9.4]))):
        t = .34 * (-1) ** i
        b.append(tu(np.stack([P[0] + np.cos(s) * r * 1.0, P[1] + np.sin(s) * r * 1.0, P[2] + np.cos(s) * r * t], 1), [1.45], 6, "bande" if i % 4 != 2 else "bordeaux"))
    for x, r, t in ((-1, 9.4, .5), (6, 8.6, .3), (12.5, 7.8, .2), (18, 7.2, .15)):
        z = -16 - 4.2 * (x + 6) / 12
        b.append(tu(np.stack([x + np.sin(s) * r * t, np.cos(s) * r * 1.05, z - 1.2 + np.sin(s) * r * .92], 1), [1.35], 6, "bande"))
    pose(b, (0, 0, 0), (0, 0, -34), 1.18)
    pose(b, (-6, 0, 2))
    g = np.random.default_rng(5)
    s_ = []
    for i in range(34):                                                            # dalles soulevees, en anneau
        a = g.uniform(0, TAU_)
        r = g.uniform(30, 62)
        q = H.blob((0, 0, 0), tuple(g.uniform(4.5, 9.0, 3) * (1, 1, .6)), "roche_", sub=2)
        C_.tailler(q, 3.4, .95)
        pose([q], (4 + math.cos(a) * r, math.sin(a) * r, -31 + max(0, 1 - abs(r - 48) / 14) * g.uniform(3, 14)), tuple(g.uniform(-28, 28, 3)))
        s_.append(q)
    montre_seule(b + s_)
    vue(56, 36, 17, 0)
    lampe(1.1)
    im, is_ = photo(b), photo(s_)
    T = Toile()
    c = proj([(4, 0, -30)])[0]
    nuit(T, tuple(c), 1.5, 7, "rayons")
    halo(T, c, .80, (1.4, .50, .06), .9, 1.8, .5)
    for i, (R, k) in enumerate(((.42, 1.0), (.72, 1.0), (1.05, .7))):
        anneau(T, tuple(c), R, .045, SAFRAN, .36, 1.5 * k, 3 + i, .3)
        anneau(T, tuple(c), R, .014, (2.4, 1.6, .6), .36, 1.2 * k, 7 + i, .1)
    sujet(T, is_, G_, D_, 1.35, .9, 1.35)
    sujet(T, im, G_, D_, 1.35, .95, 1.3)
    f = sstep(.5, 0, np.abs(Y - c[1]) * 2.6 + np.abs(X - c[0]) * .55)
    T.ajoute(f ** 2 * .9, (2.0, .85, .14))
    vitesse(T, [([(x, y), (x * .99, y + .3), (x * .97, y + .75)], .010) for x, y in ((-.55, .05), (.42, .10), (.62, -.05), (-.72, -.10))], (1.7, .70, .10), .8, im.a)
    etincelles(T, 48, tuple(c), 1.15, SAFR_, 6, 90, 1.2, .0062, .09, 2.4)
    fini(T, "p63_2")


def a3():
    """Coup de la montagne : la paume ouverte, et derriere elle toute la montagne."""
    depart()
    L = [([(0, 0, -62), (0, 0, -40), (0, 0, -27)], [11.5, 9.6, 9.8]), ((0, -1, -9), (17.5, 8.0, 18.5)), ([(-11, -1, 3), (0, -1, 6), (11, -1, 4)], [6.4, 6.8, 6.2])]
    for x, l, a in ((-13.0, 27, -9), (-4.6, 32, -2), (4.2, 30, 4), (12.4, 23, 11)):    # quatre doigts
        d = u_(90 - a)
        P = [(x + d[0] * t * l, -1 - y, 5 + d[1] * t * l) for t, y in ((0, 0), (.45, 1.5), (.95, 0))]
        L.append((P, [5.1, 4.7, 3.9]))
    L.append(([(14, -3, -17), (24, -6, -5), (29, -6, 8)], [6.6, 5.2, 4.1]))            # pouce
    b = [silhouette(L, "chair_", 1.5, .6, 44000, ((-44, -24, -72), (44, 24, 48)))]
    s = np.linspace(0, TAU_, 41)
    for i, z in enumerate((-57, -51.5, -46, -40.5, -35, -29.5)):                      # bandes du poignet
        r = np.interp(z, [-62, -40, -27], [12.3, 10.6, 10.8])
        b.append(tu(np.stack([np.cos(s) * r, np.sin(s) * r, z + np.cos(s) * r * .24 * (-1) ** i], 1), [2.3], 6, "bande" if i != 2 else "bordeaux"))
    e = [H.blob((0, -9.5, -8), (4.6, 1.6, 4.6), "coeur_", sub=3)]
    u = np.linspace(-1, 1, 21)
    for q in (1, -1):                                                              # l'oeil peint dans la paume
        e.append(tu([(x * 12.5, -9.0 + 2.6 * x * x, -8 + q * 7.0 * (1 - x * x)) for x in u], np.interp(np.abs(u), [0, 1], [1.35, .2]), 7, "coeur_"))
    montre_seule(b + e)
    pose(b + e, (0, 0, 0), (12, -5, 0), .86)
    pose(b + e, (0, -10, -13))
    vue(56, 34)
    lampe(1.05)
    ib, ie = photo(b), photo(e)
    T = Toile()
    c = proj([(0, -20, -19)])[0]
    nuit(T, (0, .1), 1.5, 6, "rayons")
    halo(T, (0, .25), .95, (1.3, .46, .05), .9, 2.2)
    g = np.random.default_rng(3)
    for (x0, y0, w, k) in ((-.66, .56, .95, .75), (.70, .44, .95, .75), (.02, .96, 1.05, 1.5)):      # trois cimes
        r = bruit(X * 3.2 + x0 * 7, Y * 3.2, 4, 6, True)
        h = y0 - np.abs(X - x0) * 1.42 + .10 * r
        m = sstep(0, .02, h - Y)
        f = np.clip(.5 + ((X - x0) * 1.4 + .30 * bruit(X * 5, Y * 2.2, 4, 9) + .12 * (y0 - Y)) * 2.4, 0, 1)      # versant clair, versant sombre
        T.C = T.C * (1 - m[..., None]) + (np.asarray((.52, .155, .030)) * (1 - f[..., None]) + np.asarray((.035, .010, .012)) * f[..., None]) * k * (.55 + .7 * np.clip((Y + .9) / 1.8, 0, 1))[..., None] * m[..., None]
        T.ajoute(np.exp(-np.abs(h - Y) / .018) * .8 * k, (1.8, .85, .20))
        n_ = m * sstep(.34, .30, y0 - Y + .16 * np.abs(((X - x0) * 7) % 1 - .5) * 2 + .10 * r)                     # neige doree
        T.ajoute(n_ * (1 - .80 * f) * 1.1 * k, (1.9, 1.35, .70))
    for R, k in ((.50, 1.0), (.76, .7), (1.04, .4)):
        anneau(T, tuple(c), R, .030, SAFRAN, 1.0, 1.1 * k, int(R * 20), .3)
    sujet(T, ib, G_, D_, 1.35, 1.0, 1.3)
    halo(T, c, .34, (1.9, .90, .16), .8, 1.7)
    sujet(T, ie, G_, D_, 1.5, .5, 1.0)
    halo(T, c, .12, (2.8, 2.3, 1.4), .8, 1.7)
    etincelles(T, 44, tuple(c), 1.25, SAFR_, 6, None, .5, .006, .10, 2.4, .4)
    fini(T, "p63_3")


if __name__ == "__main__":
    lancer(dict(zip("P0123", (p, a0, a1, a2, a3))), 63, "sorts_p63")
