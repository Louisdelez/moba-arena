"""Les cinq icones de sorts de Nayeli (256 x 256).

P Jardin   0 Epines mortelles   1 Semis   2 Racines   3 Fouillis
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_nayeli:P 0 1 2 3'   puis   'sorts_nayeli:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_nayeli as C_
from sorts_lot85 import *
from lot85 import feuille_, fleur_, gobeuse, tige_, epine_, liane_, VERTF, VERTC, FUCH, ROSE, H, net, tailler, poutre, lathe

A3, TAU = C_.A3, 2 * math.pi


def depart():
    scene(C_)


def graine_(p, r, c0, c1, axe=(0, 0, 1), long=1.35, raies=5.0, sub=3):
    """Une grosse graine peinte, rayee dans sa longueur."""
    q = H.blob((0, 0, 0), (1, .82, long), "crin", sub=sub)
    V = getV(q)
    a = np.arctan2(V[:, 1], V[:, 0])
    k = np.clip(.5 + .7 * np.sin(a * raies) * (1 - (V[:, 2] / long) ** 4), 0, 1)[:, None]
    C = A3(*c0) + (A3(*c1) - A3(*c0)) * k
    C = C * (.75 + .35 * (V[:, 2:3] / long * .5 + .5))
    C_.set_col(q, "peint", np.concatenate([np.clip(C, 0, 1), np.zeros((len(V), 1))], 1).astype(np.float32))
    z = C_.unit(axe)
    x = C_.unit(np.cross(z, (.2, 1, .1)))
    y = np.cross(z, x)
    setV(q, A3(*p) + (V[:, :1] * x + V[:, 1:2] * y + V[:, 2:3] * z) * r)
    return net(q, 40)


def ronce(P, r, c0, c1, n=9, l=1.0, seed=0, seg=8):
    """Tige epaisse qui finit en pointe, avec de grandes epines recourbees."""
    g = np.random.default_rng(seed)
    L = [tige_(P, r, c0, c1, 26, seg, (1.25, 1.1, .92, .66, .06))]
    S = C_.spline(np.asarray(P, float), 60)
    T_ = C_.unit(np.gradient(S, axis=0))
    for i in range(n):
        x = .10 + .74 * (i + .5) / n
        k = int(x * 59)
        a = i * 2.4 + g.uniform(-.4, .4)
        u = C_.unit(np.cross(T_[k], (.2, 1, .1)))
        w = np.cross(T_[k], u)
        d = u * math.cos(a) + w * math.sin(a)
        e = r * float(np.interp(x, [0, .5, 1], [1.1, .9, .3]))
        L.append(epine_(S[k] + d * e * .7, C_.unit(d + T_[k] * .45), r * 2.3 * l * (1.1 - .5 * x), r * .42, c1, A3(1.0, .85, .78), -T_[k] * .8))
    return L


def p():
    """Jardin : une graine fendue qui germe, deux feuilles neuves, racines dans la terre."""
    depart()
    o = [graine_((-1, 0, -13), 16.5, (.330, .050, .022), (.720, .240, .050), (.22, 0, 1), 1.18, 4.0, 4)]
    o.append(tige_([(3, -4, -2), (6, -8, 6), (3, -9, 15), (-1, -7, 22), (0, -5, 28)], 3.4, VERTC * 1.1, VERTC * 1.5, 18, 9, (1.3, 1, 1, 1, .9)))
    o.append(feuille_((0, -5, 26), (-.86, -.15, .55), (.3, -.75, .75), 40, 12.5, VERTF * 2.2, VERTC * 1.5, A3(.62, .85, .25), "coeur", .30, .22, 14, 7, 1.2, .04, seed=2))
    o.append(feuille_((0, -5, 26), (.86, -.20, .60), (-.3, -.75, .75), 37, 12.0, VERTF * 2.4, VERTC * 1.6, A3(.62, .85, .25), "coeur", .26, .22, 14, 7, 1.2, .04, seed=3))
    o.append(feuille_((0, -5, 28), (.05, -.1, 1), (0, -1, .1), 13, 4.0, VERTC * 1.2, VERTC * 1.9, None, "lance", .10, .25, 9, 5, .8, seed=4))
    for i, (x, y) in enumerate(((-24, -40), (-10, -47), (4, -44), (17, -48), (28, -38))):
        o.append(tige_([(x * .22, -5, -27), (x * .55, -7, -33), (x * .9, -6, y * .93), (x * 1.25, -4, y - 5)], 2.3, A3(.72, .58, .36), A3(.92, .82, .60), 14, 7, (1.2, 1, .7, .4, .08)))
    vue(54, 32, 6, 0, (0, 0, 0))
    lumiere((1, .97, .82), 2.8, (.75, 1, .20), 10, (1, .72, .20), 9, (.13, .14, .08))
    point((10, -30, 6), (.9, 1, .3), 12, 8)
    im = photo(o)
    T = Toile()
    fond(T, (.045, .024, .006), (.210, .115, .022), (.95, .66, .12), (0, .25), 1.1, .9, 4, "rayons")
    halo(T, (0, .18), .75, (1.6, 1.2, .25), .75, 1.8)
    sujet(T, im, (2.6, 2.4, .7), (1.2, 2.4, .5), .82, 1.0, 1.4)
    halo(T, (.04, -.02), .20, (2.4, 2.6, .8), .8, 1.7)
    etincelles(T, 30, (0, .1), 1.2, FEUILLE, 6, 90, .6, .006, .09, 2.2)
    fini(T, "p86_P")


def a0():
    """Epines mortelles : trois ronces geantes qui jaillissent du sol."""
    depart()
    c0, c1 = A3(.180, .012, .090), A3(.780, .050, .340)
    o = ronce([(2, 0, -60), (-3, 0, -30), (4, -2, 0), (1, -4, 26), (7, -6, 53)], 9.0, c0, c1, 10, 1.0, 1, 10)
    o += ronce([(-22, 6, -62), (-26, 4, -34), (-20, 2, -8), (-30, 0, 12), (-39, -2, 30)], 6.2, c0, c1, 8, 1.05, 2)
    o += ronce([(24, 5, -62), (26, 3, -36), (21, 1, -14), (31, 0, 3), (42, -2, 17)], 6.2, c0, c1, 8, 1.05, 5)
    o += ronce([(-8, -10, -62), (-13, -14, -44), (-10, -17, -30), (-17, -20, -18)], 4.0, c0, c1, 5, 1.0, 7)
    o += ronce([(13, -10, -62), (15, -15, -46), (11, -18, -34), (18, -20, -24)], 4.0, c0, c1, 5, 1.0, 8)
    vue(54, 34, 2, 0, (0, 0, -2))
    lumiere((1, .86, .92), 2.7, (1, .16, .55), 13, (1, .50, .20), 9, (.16, .07, .13))
    im = photo(o)
    T = Toile()
    fond(T, (.018, .002, .012), (.110, .008, .062), (1.05, .07, .48), (0, -.25), 1.1, 1.0, 5, "rayons")
    rayons(T, (0, -.95), (1.8, .25, .95), 1.6, 5, 3, 1.4)
    halo(T, (0, -.85), .75, (2.4, .5, 1.3), .85, 1.8)
    sujet(T, im, (3.0, .8, 1.9), (2.8, 1.3, .7), .82, 1.0, 1.4)
    feu(T, [([(x, -.98), (x + .02, -.80), (x - .03, -.62)], [.07, .06, .004]) for x in (-.62, -.30, .04, .34, .66)], FUCHSIA, 3, .05, .9, 2.4, .3, .5)
    etincelles(T, 34, (0, -.4), 1.3, FUCHSIA, 6, 90, .5, .006, .10, 2.4)
    fini(T, "p86_0")


def a1():
    """Semis : la bourse de cuir renversee, une pluie de graines de toutes les couleurs."""
    depart()
    R = C_.repere_etoffe
    q = net(lathe([(.4, -27), (10, -25.5), (18.5, -17), (20.5, -5), (17, 7), (10.5, 13), (9.6, 16), (14.5, 22), (18.0, 27), (16.2, 27.6), (9.0, 17.5), (.4, 15)], 26, M["cuirb"], "bourse"), 30)
    V = getV(q)
    a = np.arctan2(V[:, 1], V[:, 0])
    setV(q, V * (1 + .055 * np.sin(a * 7) * np.clip((V[:, 2:3] + 10) / 20, 0, 1)[:, 0])[:, None] ** np.array([1, 1, 0]))
    R(q, (0, 0), 18.0)
    o = [q]
    b = np.linspace(0, TAU, 29)
    for z, m_, r in ((13.4, "filf", 1.25), (15.6, "fil", 1.05)):
        o.append(net(C_.tube(np.stack([np.cos(b) * 11.2, np.sin(b) * 11.2, z + .5 * np.sin(b * 3)], 1), r, 8, M[m_]), 30))
    o += fleur_((0, -21.5, -4), (0, -1, .1), 13.0, FUCH, ROSE, n=6, rangs=2, ouv=.15, seed=3)
    pose(o, (0, 0, 0), (0, 128, 0))
    pose(o, (-15, 0, 25), (0, 0, 0), 1.08)
    g = np.random.default_rng(5)
    K = (((.560, .035, .022), (.80, .30, .16)), ((.800, .520, .110), (.98, .85, .45)), ((.030, .150, .040), (.42, .72, .12)), ((.820, .720, .520), (.45, .20, .08)), ((.560, .020, .220), (1.0, .42, .66)))
    for i in range(17):
        x = (i + .5) / 17
        p_ = A3(8 + 25 * x + g.uniform(-5, 5) * (.4 + x), -10 + g.uniform(-9, 7), 8 - 58 * x ** 1.25 + g.uniform(-4, 4))
        o.append(graine_(p_, g.uniform(4.0, 5.6), *K[i % 5], axe=g.normal(size=3), sub=3))
    vue(54, 32, 8, 0, (0, 0, 0))
    lumiere((1, .96, .86), 3.0, (.20, .90, 1), 10, (1, .80, .35), 9, (.12, .16, .18))
    im = photo(o)
    T = Toile()
    fond(T, (.002, .022, .040), (.012, .120, .190), (.10, .75, .95), (.2, .2), 1.1, .95, 6, (300,))
    c = (.50, -.72)
    for r_, k in ((.62, .9), (.40, .7), (.20, .6)):                                # la terre s'ouvre et montre ce qu'elle cache
        th = np.linspace(0, TAU, 40)
        feu(T, [([(c[0] + math.cos(t) * r_, c[1] + math.sin(t) * r_ * .34) for t in th], [.012, .030, .012])], FEUILLE, 3, .02, k, 2.2, 0, .5)
    halo(T, c, .42, (1.2, 2.2, .5), .8, 1.7)
    sujet(T, im, (.9, 2.4, 3.0), (3.0, 2.2, .8), .82, 1.0, 1.4)
    etincelles(T, 26, (.4, -.4), .9, FEUILLE, 6, 90, .7, .006, .08, 2.2)
    fini(T, "p86_1")


def a2():
    """Racines : une griffe de racines sort de terre et se referme sur sa prise."""
    depart()
    o = []
    g = np.random.default_rng(7)
    W = [([(-12, 6, -62), (-36, 4, -42), (-47, 0, -8), (-38, -4, 24), (-15, -8, 33), (-4, -10, 22)], 8.8),
         ([(12, 6, -62), (37, 4, -44), (48, 0, -12), (41, -4, 20), (20, -8, 32), (7, -10, 24)], 8.8),
         ([(-6, 12, -60), (-20, 14, -20), (-18, 12, 24), (4, 8, 47), (22, 2, 40), (20, -4, 22)], 7.4),
         ([(-22, -8, -62), (-42, -14, -50), (-46, -18, -30), (-30, -22, -12), (-15, -22, -9)], 6.2),
         ([(22, -8, -62), (40, -14, -52), (47, -18, -34), (33, -22, -16), (16, -22, -12)], 6.2)]
    for i, (P, r) in enumerate(W):
        t = np.linspace(0, 1, 34)
        q = tailler(net(C_.tube(C_.spline(np.array(P, float), 34), np.interp(t, [0, .3, .7, 1], [1.35, 1.05, .70, .05]) * r * (1 + .10 * np.sin(t * 24 + i)), 10, M["boisn"]), 22), 4.6, .9, 16, i)
        o.append(q)
        S = C_.spline(np.array(P, float), 34)
        for j_ in range(3):                                                          # radicelles
            k = int((9, 16, 23)[j_])
            d = C_.unit((S[k] - A3(0, 0, -4)) * (1, 0, 1) + (0, -g.uniform(2, 14), g.uniform(-8, 14)))
            o.append(net(C_.tube([S[k], S[k] + d * r * 1.3, S[k] + d * r * 2.0 + (0, 0, 2)], [r * .30, r * .20, .1], 7, M["boisn"]), 24))
    vue(56, 32, 5, 0, (0, 0, -7))
    lumiere((1, .90, .74), 3.0, (1, .25, .04), 13, (1, .55, .12), 10, (.16, .09, .07))
    point((0, -10, 0), (.35, 1, .30), 9, 8)
    im = photo(o)
    T = Toile()
    fond(T, (.040, .007, .002), (.230, .040, .010), (1.25, .28, .045), (0, 0), 1.1, 1.0, 8, "rayons")
    halo(T, (0, .02), .42, (1.1, 1.7, .20), .55, 1.9)
    eclat_(T, (0, .02), .22, (1.5, 2.4, .6), .8, (10, 70, 130, 190, 250, 310), .30)
    sujet(T, im, (2.6, .9, .2), (2.2, 1.5, .4), .88, 1.0, 1.4)
    etincelles(T, 30, (0, -.2), 1.1, FEUO, 6, 90, .6, .006, .09, 2.2)
    fini(T, "p86_2")


def a3():
    """Fouillis : la grande gueule fuchsia au milieu d'une couronne de ronces."""
    depart()
    o = gobeuse((0, 14, -5), (0, -1, .10), (0, 0, 1), 25, 1.28, 4, 15)
    c0, c1 = A3(.030, .120, .030), A3(.240, .480, .080)
    for k in range(5):                                                             # ronces qui tournent autour
        a = k * TAU / 5 + .3 + np.linspace(0, 1.75, 7)
        R = np.interp(np.linspace(0, 1, 7), [0, .5, 1], [43, 49, 40])
        o += ronce(np.stack([np.cos(a) * R, 10 - 14 * np.linspace(0, 1, 7), np.sin(a) * R - 1], 1), 4.6, c0, c1, 7, 1.15, k + 3)
    for a, l in ((.6, 24), (2.4, 25), (3.7, 23), (5.6, 23)):
        d = A3(math.cos(a), .1, math.sin(a))
        o.append(feuille_(d * 27 + (0, 18, -2), d, (0, -1, .1), l, 8.5, VERTF * 1.6, VERTC * 1.2, A3(.75, .07, .30), "large", .1, .18, 12, 5, 1.0, .05, .22, seed=int(l)))
    vue(56, 32, 4, 0, (0, 0, -1))
    lumiere((1, .92, 1), 2.8, (.60, 1, .20), 10, (.75, .30, 1), 11, (.12, .10, .18))
    point((0, -14, 0), (1, .25, .65), 16, 6)
    im = photo(o)
    T = Toile()
    fond(T, (.012, .004, .034), (.062, .020, .160), (.42, .14, 1.0), (0, 0), 1.1, .9, 7)
    halo(T, (0, 0), .75, (1.6, .35, 1.5), .75, 1.8)
    sujet(T, im, (1.6, 2.8, .6), (1.7, .8, 3.0), .82, 1.0, 1.4)
    halo(T, (0, .02), .22, (2.8, .7, 1.7), .65, 1.6)
    etincelles(T, 34, (0, 0), 1.3, FUCHSIA, 6, None, .7, .006, .10, 2.4, .5)
    fini(T, "p86_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 86)
