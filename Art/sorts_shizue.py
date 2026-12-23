"""Les cinq icones de sorts de Shizue (256 x 256), dans la peinture de icones.py.

P Deuxieme souffle   0 Cent coups   1 Assise   2 Fil parfait   3 Sans bruit
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_shizue:P 0 1 2 3'   puis   'sorts_shizue:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_shizue as C_
from sorts_lot40 import *
from sorts_lot40 import TAU_, H, M, PI, S, X, Y

BORD = (.85, .12, .30)
BL = [(0, (.020, .022, .040)), (.25, (.22, .25, .36)), (.55, (.95, 1.0, 1.15)), (.82, (1.9, 1.9, 2.0)), (1, (3.0, 3.0, 3.0))]
RO = [(0, (.030, .001, .006)), (.25, (.36, .010, .045)), (.55, (1.25, .075, .20)), (.82, (2.1, .60, .75)), (1, (2.9, 2.0, 2.1))]
ORR = [(0, (.040, .008, .001)), (.25, (.42, .090, .005)), (.55, (1.35, .48, .050)), (.82, (2.3, 1.35, .38)), (1, (3.0, 2.6, 1.7))]


def p():
    """Deuxieme souffle : une taillade blanche, et la meme, rouge, juste derriere."""
    T = Toile()
    fond(T, (.030, .002, .010), (.130, .012, .034), (.62, .040, .110), (.1, .1), 1.4, 1.1, 4, "rayons")
    arc(T, (-.62, -.52), 1.16, 128, -34, .40, RO, 1.0, 0, 3, 1.05, 1.1, .95)
    arc(T, (-.92, -.86), 1.12, 122, -28, .34, BL, 1.0, 0, 6, 1.15, 1.5, .95)
    for c, k, g in (((.36, .30), 1.0, (2.6, .5, .8)), ((.02, -.02), 1.3, (2.6, 2.6, 2.8))):
        halo(T, c, .20, g, k, 1.7)
    etincelles(T, 34, (.2, .15), 1.0, BL, 5, 40, .7, .0065, .10, 2.4, .2)
    fini(T, "p55_P")


def a0():
    """Cent coups : elle a disparu ; il reste quatre ombres et un buisson de traits blancs."""
    T = Toile()
    fond(T, (.012, .014, .024), (.050, .058, .090), (.26, .30, .44), (0, .05), 1.5, 1.0, 8, "rayons")
    halo(T, (0, .05), .75, (.75, .85, 1.2), .8, 1.7)
    for x, y, s in ((-.66, -.30, .86), (.66, -.30, .86), (-.25, -.42, 1.04), (.27, -.42, 1.04)):
        b = silhouette(x, y, s, .4)
        T.couvre(np.ones((S, S, 1)) * np.array((.014, .010, .020)), b)
        T.ajoute(np.clip(b - decale(b, -4, 5 if x < 0 else -5), 0, 1) * .9, (2.2, .12, .30))
    r = np.random.default_rng(11)
    for i in range(17):
        a = math.radians(r.uniform(-62, 62) + (180 if i % 2 else 0))
        c = np.array((r.uniform(-.42, .42), r.uniform(-.16, .34)))
        d = np.array((math.cos(a), math.sin(a)))
        l = r.uniform(.7, 1.25)
        q, t_, _ = trait([c - d * l, c, c + d * l], [.001, .021 * r.uniform(.6, 1.5), .001], 10)
        T.ajoute(np.clip(I.flou(np.clip(q, 0, 1).astype(np.float32), 5), 0, 1) * .55, (1.4, .10, .28))
        T.ajoute(np.clip(q, 0, 1) ** .8 * 1.5, (2.2, 2.3, 2.6))
    halo(T, (0, .10), .22, (2.4, 2.4, 2.8), .9, 1.6)
    etincelles(T, 40, (0, .05), 1.1, RO, 4, None, .5, .008, .06, 2.4, .3)
    fini(T, "p55_0")


def a1():
    """Assise : jambes croisees devant la lune, le sabre sur les genoux. Rien ne bouge."""
    T = Toile()
    fond(T, (.002, .018, .020), (.010, .075, .072), (.050, .36, .30), (0, .2), 1.3, 1.0, 5, (0,))
    c = np.array((0, .16))
    d = np.hypot(X, Y - c[1])
    m = sstep(.70, .68, d)
    T.couvre(np.asarray(I.rampe(np.clip(.93 - .30 * d / .7 + .16 * bruit(X * 3, Y * 3, 4, 3), 0, 1), [(0, (.05, .12, .08)), (.4, (.42, .75, .42)), (.7, (1.35, 1.6, .80)), (1, (2.5, 2.4, 1.5))])), m)
    halo(T, c, 1.0, (.35, 1.1, .75), .6, 1.9)
    for k, (h, a_, col) in enumerate(((-.30, .16, (.020, .125, .120)), (-.50, .10, (.008, .060, .062)))):      # montagnes
        y = h + a_ * (2 * np.abs(((X * (1.1 + .5 * k) + .3 * k) % 1) - .5) - .3) + .03 * bruit(X * 7, X * 0, 3, k)
        T.couvre(np.ones((S, S, 1)) * np.array(col), sstep(.010, -.010, Y - y))
    from lot55 import poly2
    from h_sixtine import lisse_
    b = sstep(1.05, .95, np.hypot(X / .108, (Y - .345) / .142))                    # tete, chignon
    b = np.maximum(b, sstep(1.1, .9, np.hypot((X - .01) / .052, (Y - .510) / .048)))
    D_ = [(.052, .26), (.060, .195), (.150, .150), (.232, .085), (.262, -.02), (.292, -.13), (.360, -.225), (.520, -.275), (.680, -.350), (.730, -.440), (.640, -.525), (.360, -.560), (.0, -.555)]
    b = np.maximum(b, sstep(.008, -.008, poly2(X, Y, lisse_(D_ + [(-a, k) for a, k in D_[-2::-1]], 5))))
    q, _, _ = trait([(.03, .52), (.15, .555), (.27, .485), (.38, .47), (.50, .385)], [.026, .050, .055, .036, .002], 24)      # la queue de cheval, seule a bouger
    b = np.maximum(b, sstep(0, .2, q))
    q, _, _ = trait([(.05, .20), (.22, .235), (.36, .16), (.52, .17)], [.030, .038, .030, .002], 24)
    b = np.maximum(b, sstep(0, .2, q))
    for s in (1, -1):                                                             # le jour entre le bras et la taille
        b = b * (1 - sstep(.010, -.010, poly2(X * s, Y, [(.205, -.02), (.235, -.13), (.250, -.215), (.170, -.215), (.172, -.12)])))
    b = I.flou(b.astype(np.float32), 1)
    T.couvre(np.ones((S, S, 1)) * np.array((.006, .020, .026)), b)
    e = np.clip(b - decale(b, -5, 0), 0, 1) + np.clip(b - decale(b, 5, 0), 0, 1)
    T.ajoute(np.clip(e, 0, 1) * .8 * sstep(-.10, -.30, Y), (.55, 1.7, 1.0))
    q, _, _ = trait([(-.95, -.27), (0, -.325), (.95, -.38)], [.004, .028, .004], 10)      # le sabre pose
    T.couvre(np.asarray(I.rampe(np.clip(np.clip(q, 0, 1) * .5 + .5, 0, 1), BL)), sstep(0, .3, q))
    q, _, _ = trait([(-.62, -.285), (-.38, -.302)], [.035, .035], 2)
    T.couvre(np.ones((S, S, 1)) * np.array((.42, .020, .060)), sstep(0, .2, q))
    etincelles(T, 34, (0, -.5), 1.2, [(0, (.01, .05, .03)), (.25, (.06, .38, .20)), (.55, (.35, 1.2, .55)), (.82, (1.3, 2.2, 1.2)), (1, (2.4, 3.0, 2.2))], 9, 90, .45, .010, .035, 2.4, .2)
    fini(T, "p55_1")


def a2():
    """Fil parfait : la flamme d'une bougie, coupee en deux, et qui ne s'est pas encore eteinte."""
    socle(BORD)
    mk("cire_b", (.560, .420, .250), .45, 0.0, lo=.55, hi=1.5, edge=1.2, scale=.08, ao=6, bump=.05, cavity=.9, genre=None)
    L = [C_.net(lathe([(0, -46), (13.5, -46), (13.0, -24), (13.6, -20), (12.2, -17.6), (6, -19.4), (0, -20)], 22, M["cire_b"]), 24)]
    r = np.random.default_rng(2)
    for i in range(7):
        a = r.uniform(-2.8, -.3)
        p_ = np.array((math.cos(a) * 13.0, math.sin(a) * 13.0, -19))
        h = r.uniform(5, 17)
        L.append(tu([p_, p_ + (0, 0, -h * .6), p_ + (0, 0, -h)], [1.2, 1.5, 2.1], 7, "cire_b"))
    L.append(tu([(0, 0, -20), (.5, 0, -15.5), (1.2, 0, -12.5)], [.9, .8, .6], 6, "sombre"))
    vue(56, 32, 10, 0, (0, 0, 0))
    lumiere((1, .70, .35), 2.0, (1, .4, .1), 6, (1, .5, .2), 6, (.10, .06, .05))
    im = photo(L)
    T = Toile()
    fond(T, (.016, .006, .012), (.070, .022, .022), (.50, .140, .020), (0, .15), 1.2, 1.1, 6, "spirale")
    halo(T, (0, .10), .95, (1.5, .55, .06), .9, 1.7)
    sujet(T, im, (2.4, 1.0, .2), (2.4, 1.0, .2), 1.25, .8, 1.3)

    def flamme(dx, dy, m):
        x, y = X - dx, Y - dy
        t = (y + .44) / 1.22
        l = np.interp(t, [0, .06, .20, .36, .55, .75, .92, 1.0], [.02, .12, .235, .270, .215, .115, .035, 0])
        ax = .035 * np.sin(t * 5.2) * t
        q = 1 - np.abs(x - ax) / np.maximum(l, .002)
        q = np.where((t > 0) & (t < 1), q, 0)
        i_ = np.clip(q * 1.25, 0, 1) ** .55 * np.interp(t, [0, .10, .22, .6, 1], [.30, .55, 1.0, .92, .70])
        T.couvre(np.asarray(I.rampe(np.clip(i_, 0, 1), ORR)) * 1.05, sstep(0, .10, q) * m)
        T.ajoute(I.flou((np.clip(q, 0, 1) * m).astype(np.float32), 22) * .8, (1.8, .7, .08))
    u = (Y - .115) - X * .30                                                       # le plan de coupe
    flamme(.0, .0, sstep(-.022, -.034, u))
    flamme(.115, .075, sstep(.030, .042, u - .015))
    q, t_, _ = trait([(-1.05, -.20), (0, .115), (1.05, .43)], [.002, .030, .002], 14)
    T.ajoute(np.clip(I.flou(np.clip(q, 0, 1).astype(np.float32), 9), 0, 1) * .8, (1.4, 1.5, 2.0))
    T.couvre(np.asarray(I.rampe(np.clip(np.clip(q, 0, 1) * .8 + .45, 0, 1), BL)) * 1.15, sstep(0, .15, q))
    halo(T, (.62, .30), .13, (2.6, 2.6, 3.0), 1.3, 1.5)
    fini(T, "p55_2")


def a3():
    """Sans bruit : la clochette sans battant. On voit bien qu'il n'y a rien dedans."""
    socle(BORD)
    C_.matieres_()
    mk("argent_i", (.420, .400, .560), .24, 1.0, lo=.42, hi=1.7, edge=2.0, scale=.05, ao=7, bump=.03, cavity=.8, genre=None)
    mk("creux_i", (.012, .006, .030), .8, 0.0, lo=.6, hi=1.5, edge=1.0, scale=.05, ao=6, bump=.0, cavity=.8, genre=None)
    q = lathe([(4, 34), (13, 31), (18, 22), (19.5, 12), (21.5, 10), (20.5, 6), (21.5, -12), (30, -26), (33.5, -30), (32.5, -33), (28, -32)], 40, M["argent_i"])
    f = lathe([(28, -32), (20, -20), (16, 0), (12, 18), (.1, 24)], 40, M["creux_i"])
    L = [C_.net(q, 24), C_.net(f, 30), C_.anneau_((0, 0, 41), (1, 0, 0), (0, 0, 1), 7.4, 2.3, "argent_i", 33, 9)]
    L.append(C_.anneau_((0, 0, 11.0), (1, 0, 0), (0, 1, 0), 21.3, 1.0, "eclat_b" if "eclat_b" in M else "eclat", 49, 6))
    P = [(0, -2, 47), (-12, -3, 53), (-30, -3, 49), (-52, -4, 57)]
    L.append(tu(spline(np.array(P, float), 20), [2.6] * 20, 9, "laque_s" if "laque_s" in M else "sombre"))
    pose(L, (0, 0, 0), (-30, 0, 0), 1.0)
    pose(L, (3, 0, -2), (0, 18, 0), .98)
    vue(62, 32, 0, 0)
    lumiere((1, .96, 1), 2.8, (.55, .35, 1), 8, (1, .30, .55), 8, (.12, .10, .20))
    im = photo(L)
    T = Toile()
    fond(T, (.012, .006, .040), (.052, .030, .130), (.30, .16, .70), (0, 0), 1.4, 1.0, 7, (0,))
    for i in range(12):                                                            # elle file, l'air ne le sait pas
        y = -.88 + .16 * i
        q, t_, _ = trait([(-1.1, y), (.2, y + .03), (1.1, y + .05)], [.05, .032 * (1 + i % 3), .002], 8)
        T.ajoute(np.clip(q, 0, 1) ** 1.5 * (.55 + .3 * (i % 2)) * (1 - t_ * .8), (.55, .36, 1.25))
    halo(T, (.05, -.05), .70, (.85, .60, 1.9), .8, 1.8)
    sujet(T, im, (1.1, .8, 2.6), (2.6, .6, 1.3), 1.35, 1.0, 1.35)
    etincelles(T, 26, (-.3, 0), 1.2, BL, 8, 180, .25, .006, .12, 2.2, .3)
    fini(T, "p55_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 55)
