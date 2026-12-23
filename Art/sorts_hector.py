"""Les cinq icones de sorts de Hector (256 x 256).

P Immobile   0 Terreur   1 Moisson   2 Coup de fourche   3 Envol des corbeaux
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_hector:P 0 1 2 3'   puis   'sorts_hector:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_hector as C_
from sorts_lot80 import *


def dedans(x, y, P):
    """Masque d'un polygone (regle pair-impair), bords adoucis."""
    m = np.zeros(x.shape, bool)
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        m ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0)
    return flou(m.astype(np.float32), 1)


def p():
    """Immobile : un chapeau sur un piquet, une pancarte, le ble jusqu'aux genoux. Rien ne bouge."""
    scene(C_)
    E = C_.E0
    o = C_.chapeau_()
    recadre(o, E + (0, 2, 12), (0, 0, 14), 1.62, (0, 0, 27))
    b = [C_.tailler(C_.poutre([(1, 2, -90), (0, 1.5, -20), (0, 1, 24)], [5.4, 5.6, 5.0], [4.6], "bois2", (0, 1, 0), 6, 10, 12, 22), 7.0, .7, 16)]
    G = np.array([[(x * 34 + (1.5 * math.sin(y * 9) if abs(x) > .95 else 0), -7.0 + .5 * math.sin(x * 3), -17 + y * 15 - x * 3.4) for x in np.linspace(-1, 1, 13)] for y in np.linspace(1, -1, 9)])
    q = C_.coque(G, "planche", None, (0, 40, -17), 2.0, .5, .15, .1, -.5, 12, 8, False, (0, 0, 0, 0), True, angle=22)
    b.append(q)
    for z in (-12, -22):
        b.append(tu([(-33, -8.6, z + 3.3), (0, -8.8, z), (33, -8.6, z - 3.3)], .55, 5, "bois2"))
    for x, z in ((-3, -6), (3, -27)):
        b.append(H.blob((x, -9.2, z), (1.5, 1.0, 1.5), "rouille", sub=2))
    b += C_.anneau_libre((0, 1, 6), (0, .1, 1), 6.4, "corde", 1.5, 2, 40, 8)
    g = np.random.default_rng(3)
    K, D = [], []
    for i in range(120):                                                           # les epis
        x, y = g.uniform(-70, 70), g.uniform(-34, 34)
        h, w = g.uniform(-34, -20) - (y < 0) * 14, g.uniform(-5, 5)
        L = K if y > 0 else D
        s = g.uniform(.7, 1.1)
        L.append(([(x, y, -92), (x + w * .2, y, -76), (x + w * .5, y, -58), (x + w, y, h - 9)], .55, C_.PAILLE * s, C_.PAILLEC * s, (0, -1, 0)))
        for j_ in range(7):
            q_, v = np.array((x + w + j_ * .22 * w / 5, y, h - 9 + j_ * 2.1)), (-1) ** j_
            L.append(([q_, q_ + (v * 1.3, -.3, 1.4), q_ + (v * 2.1, -.5, 3.6), q_ + (v * 2.3, -.5, 6.5)], 1.15, C_.PAILLE * s * 1.2, C_.PAILLEC * s * 1.25, (0, -1, 0)))
    f, d = C_.poils(K), C_.poils(D)
    vue(62, 32, 2, 0, (0, 0, -6))
    lumiere((1, .88, .60), 2.8, (1, .55, .10), 9, (1, .80, .30), 9, (.12, .10, .09))
    im, ia, ib = photo(o + b), photo([f]), photo([d])
    T = Toile()
    fond(T, (.030, .012, .004), (.21, .095, .018), (1.15, .60, .09), (.0, .12), 1.5, .95, 4, "rayons")
    m = sstep(.74, .70, np.hypot(X, Y - .16))                                         # le soleil bas, derriere lui
    T.couvre(pinceau((np.array((1.5, .82, .16)) * (1.15 - .35 * (Y[..., None] - .16)) * (1 + .22 * bruit(X * 1.2, Y * 6, 3, 5))[..., None]).astype(np.float32), 5, 6), m * .95)
    halo(T, (0, .16), .95, (1.2, .60, .08), .8, 2.2)
    sujet(T, ia, (2.4, 1.5, .4), (2.4, 1.5, .4), 1.0, .5, 1.0)
    sujet(T, im, (2.8, 1.5, .3), (3.0, 1.8, .4), 1.28, .9, 1.35)
    c = proj([(0, -8, -17)])[0]                                                       # le corbeau barre, peint a la chaux noire
    a, r0 = math.radians(-6), .205
    x, y = X - c[0], Y - c[1]
    x, y = (x * math.cos(a) + y * math.sin(a)) / r0, (-x * math.sin(a) + y * math.cos(a)) / r0
    gr = bruit(X * 26, Y * 26, 3, 6) * .10
    m = dedans(x, y, [(-.66, -.12), (-.30, .10), (0, .34), (.14, .50), (.36, .52), (.48, .40), (.74, .30), (.46, .24), (.44, -.02), (.30, -.32), (.02, -.44), (-.30, -.30)])
    q = np.hypot(x, y) + gr
    m = np.maximum(m, sstep(.115, .080, np.abs(q - .92)))
    b_ = sstep(.115, .080, np.abs(x + y) / 1.414 + gr * .5) * (q < .95)
    T.couvre((.030, .018, .022), m * im.a * .95)
    T.couvre((.42, .045, .012), np.maximum(b_, sstep(.115, .080, np.abs(q - .92))) * im.a * .95)
    sujet(T, ib, (2.4, 1.5, .4), (2.6, 1.7, .5), 1.35, .8, 1.1)
    for R, k in ((.50, .8), (.80, .5)):                                              # l'air tremble autour du piquet
        anneau(T, (0, -.86), R * 1.2, .035, (1, .55, .10), .26, k, 3, .4)
    etincelles(T, 26, (0, -.2), 1.2, JAUNE, 5, 90, .9, .005, .03, 1.6)
    fini(T, "p80_P")


def a0():
    """Terreur : le sourire de fil, de tout pres, et les ondes de la peur."""
    o, H_ = C_.champion80()
    lo, hi = C_.E0 + (-13, -20, -19), C_.E0 + (13, 20, 11)
    b = [q for q in H_ if np.all((getV(q).min(0) + getV(q).max(0)) / 2 > lo) and np.all((getV(q).min(0) + getV(q).max(0)) / 2 < hi)]
    recadre(b, C_.E0 + (0, 0, -3.4), (0, 0, 13), 4.9)
    vue(54, 30, -12, 0)
    lumiere((.86, .74, 1), 1.25, (.55, .14, 1), 9, (1, .42, .06), 6, (.07, .045, .13), bas=((1, .36, .04), .8))
    im = photo(b)
    T = Toile()
    fond(T, (.012, .004, .026), (.065, .020, .130), (.46, .10, .95), (0, 0), 1.4, .9, 5, "spirale", 1.6)
    for i, R in enumerate((.98, 1.16, 1.34)):
        anneau(T, (0, 0), R, .07, (.66, .22, 1.0), 1.0, 1.1 - .2 * i, 3 + i, .6)
    flux(T, (0, 0), 9, 1.5, .75, VIOLET, 4, 70, .12, 1.0)
    sujet(T, im, (1.3, .45, 2.8), (2.6, 1.0, .2), 1.0, .8, 1.5)
    halo(T, proj([(3.5 * 4.9 - 2, -30, 17)])[0], .26, (2.0, .75, .08), .55, 1.6)
    etincelles(T, 40, (0, 0), 1.3, VIOLET, 6, None, .5, .0055, .08, 2.2, .6)
    fini(T, "p80_0")


def a1():
    """Moisson : une main de paille se referme sur la vie des autres."""
    o, _ = C_.champion80()
    b = [q for q in morceaux(o, (42, -50, 74), (85, 10, 116))]
    b = [q for q in b if np.ptp(getV(q)[:, 0]) < 40]
    recadre(b, (54, -20, 96), (0, 180, 0), 4.0, (3, 0, -16))
    vue(56, 32, 6, 0)
    lumiere((.98, 1, .86), 2.7, (.12, 1, .40), 10, (.40, 1, .55), 9, (.06, .11, .08))
    point((0, -26, 40), (.30, 1, .45), 16, 8)
    im = photo(b)
    T = Toile()
    c = np.array((.0, .56))
    fond(T, (.002, .009, .006), (.008, .045, .024), (.06, .40, .15), tuple(c), 1.2, .7, 6)
    flux(T, c, 7, 1.65, .22, VERT, 3, 130, .11, .62)
    halo(T, c, .50, (.10, .80, .30), .6, 1.8)
    sujet(T, im, (.4, 2.2, .9), (.7, 2.4, 1.1), 1.35, .9, 1.35)
    flux(T, c, 3, 1.05, .16, VERT, 8, 190, .050, 1.0)
    m = np.hypot(X - c[0], Y - c[1])                                                   # la perle de vie
    T.couvre(rampe(np.clip(.48 + .60 * bruit(X * 5 + 3 * m, Y * 5, 3, 4) + .30 * sstep(.24, .0, m), 0, 1), VERT).astype(np.float32), sstep(.235, .215, m))
    anneau(T, tuple(c), .235, .035, (.5, 1, .6), 1.0, 1.3, 3, .3)
    halo(T, c + (-.07, .08), .07, (3, 3, 3), 1.2, 1.7)
    halo(T, c, .36, (.3, 1.4, .6), .35, 1.5)
    etincelles(T, 46, tuple(c), 1.2, VERT, 6, None, .5, .0055, .08, 2.2, .3)
    fini(T, "p80_1")


def a2():
    """Coup de fourche : quatre dents rougies fauchent la zone."""
    scene(C_)
    o = [q for q in C_.fourche_() if getV(q)[:, 2].mean() > 30]
    recadre(o, (0, 0, 104), (0, 0, 90), 1.72)
    pose(o, (4, 0, 4), (0, 38, 0))
    vue(54, 32)
    lumiere((1, .94, .84), 2.9, (1, .28, .04), 10, (1, .55, .12), 9, (.12, .09, .09))
    im = photo(o)
    T = Toile()
    c = np.array((-.62, -.70))
    fond(T, (.018, .005, .004), (.100, .024, .010), (.95, .22, .020), (.2, .2), 1.3, .9, 7, (40,))
    for i, (R, w, k) in enumerate(((1.72, .22, 1.0), (1.46, .19, .95), (1.20, .17, .9), (.96, .12, .7))):    # un croissant par dent
        arc(T, tuple(c), R, 118 + 3 * i, 8 - 4 * i, w, ORANGE, 1.0, 0, 3 + i, k, 1.5, .92, .8)
    sujet(T, im, (2.6, .7, .15), (3.0, 1.5, .4), 1.30, .95, 1.4)
    arc(T, tuple(c), 1.72, 72, 6, .09, ORANGE, 1.0, 0, 9, .9, 2.2, .6, .6)
    eclat_(T, c + u_(14) * 1.66, .24, (2.6, 1.2, .25), .9, (104, 284, 14, 194), .40)
    etincelles(T, 46, tuple(c + u_(30) * 1.4), .9, ORANGE, 6, -50, .6, .006, .10, 2.4)
    fini(T, "p80_2")


def vol_(c, av, s=1.0, bat=.55, seed=1, bec=.20, tete=None):
    """Corbeau en plein vol, ailes ouvertes : trois rangs de plumes par aile. bat = angle des ailes au-dessus du dos."""
    g = np.random.default_rng(seed)
    av = C_.unit(av)
    up = C_.unit(A3(0, 0, 1) - av * av[2])
    l = np.cross(av, up)
    c = np.asarray(c, float)
    L = C_.corbeau_(c - up * 6.4 * s, av if tete is None else tete, s * 1.12, up, True, seed, bec)
    E = lambda x, y, z: c + (l * x + av * y + up * z) * s
    for i in range(7):
        x = (i - 3) * .85
        L.append(C_.meche4([E(x * .35, -.8, -4.4), E(x * .9, -4.0, -8.0), E(x * 1.7, -7.0, -12.5)], 1.5 * s, C_.NOIRB * g.uniform(1.0, 1.8), C_.REFLET * 1.2, 7, (.6, 1, 1, .9, .25), dehors=av, ep=.22))
    for w in (1, -1):
        b0, b1, b2 = E(w * 2.0, .6, -.4), E(w * 9.0, -.6, 8.5 * bat * 1.6), E(w * 17.5, .2, 8.0 * bat * 2.2)
        bras = C_.spline(np.array([b0, b1, b2]), 24)
        t_ = C_.unit(b2 - b0)
        bas = C_.unit(-up * 1.0 - av * .15 + 0 * t_)
        for rang, (n, lo, w_, k) in enumerate(((13, 15.0, 1.75, 1.0), (11, 8.4, 1.5, 1.7), (10, 4.6, 1.3, 2.4))):
            for i in range(n):
                f = i / (n - 1)
                p = bras[int(f * 23)]
                d = C_.unit(bas * (1 - f) ** .8 + t_ * (.15 + 1.15 * f) + up * .32 * f)
                h = lo * (.72 + .55 * math.sin(PI * min(1, f * .75 + .12))) * s
                q = p + av * (.35 + .45 * rang) * s
                L.append(C_.meche4([q, q + d * h * .5 + av * .25 * s, q + d * h], w_ * s, C_.NOIRB * g.uniform(.9, 1.4) * k, (C_.REFLET if i % 3 else C_.VIOLET) * (1.0 + .35 * rang), 8, (.55, 1, 1.05, .9, .10), dehors=av, ep=.20))
        L.append(tu(bras, np.linspace(1.6, .7, 24) * s, 7, "plume_"))
    return L


def a3():
    """Envol des corbeaux : la nuee s'ouvre droit sur nous, la lune derriere."""
    scene(C_)
    mk("plume_", (.045, .055, .095), .45, lo=.5, hi=2.0, edge=1.6, scale=.05, ao=5)
    o = vol_((3, -8, -4), (.10, -1, -.10), 2.65, .62, 3, .34, (-.95, -.52, -.02))
    f = vol_((-42, 40, 44), (.55, -1, -.1), 1.15, .35, 5) + vol_((46, 46, 36), (-.5, -1, 0), 1.05, .9, 6) + vol_((-50, 50, -34), (.8, -.8, .2), 1.0, .85, 7) + vol_((50, 40, -40), (-.7, -.8, .1), 1.05, .3, 8)
    vue(56, 32, -4, 0)
    lumiere((.80, .92, 1), 3.4, (.30, .60, 1), 13, (.45, .70, 1), 13, (.15, .20, .34))
    im, ib = photo(o), photo(f)
    T = Toile()
    fond(T, (.006, .014, .040), (.030, .085, .230), (.22, .55, 1.10), (0, .1), 1.3, .95, 6, "nuage")
    m = np.hypot(X - .0, Y - .10)
    T.couvre(pinceau((np.array((.40, .62, .95)) * (1 + .30 * bruit(X * 2.4, Y * 2.4, 4, 8))[..., None]).astype(np.float32), 5, 6), sstep(.70, .67, m))
    halo(T, (0, .10), .90, (.18, .48, 1.2), .6, 2.2)
    sujet(T, ib, (.9, 1.7, 2.6), (.9, 1.7, 2.6), 1.7, .4, 1.0)
    g = np.random.default_rng(4)
    L = []
    for i in range(16):                                                            # tourbillon de plumes et de vent
        a = i * 22.5 + g.uniform(-8, 8)
        L.append(([u_(a) * .62, u_(a + 14) * .92, u_(a + 30) * 1.35], [.004, .035, .07]))
    feu(T, L, BLEU, 5, .05, .8, 2.4, .2, .4, .65)
    sujet(T, im, (1.0, 1.9, 2.8), (1.2, 2.0, 2.9), 1.7, .9, 1.5)
    for q in proj([getV(o_).mean(0) for o_ in o if o_.data.materials and o_.data.materials[0].name.startswith("braise2")]):
        halo(T, q, .050, (2.8, 1.0, .10), .8, 1.6)
    etincelles(T, 34, (0, 0), 1.3, BLEU, 6, None, .5, .0055, .06, 2.0, .5)
    fini(T, "p80_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 80)