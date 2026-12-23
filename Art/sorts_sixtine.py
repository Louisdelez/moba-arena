"""Les cinq icones de sorts de Sixtine (256 x 256), dans la peinture de icones.py.

P Chance   0 Trois cartes   1 Tirage   2 Pari   3 Quitte ou double
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_sixtine:P 0 1 2 3'   puis   'sorts_sixtine:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_sixtine as C_
from sorts_lot40 import *
from sorts_lot40 import TAU_, H, M, PI, S, X, Y

ORJ = (1.0, .78, .20)
OP = [(0, (.040, .014, .001)), (.25, (.42, .170, .008)), (.55, (1.30, .72, .070)), (.82, (2.2, 1.65, .50)), (1, (2.9, 2.6, 1.7))]
VI = [(0, (.014, .003, .036)), (.25, (.110, .025, .32)), (.55, (.52, .19, 1.35)), (.82, (1.45, .95, 2.2)), (1, (2.6, 2.3, 3.0))]


def plein(T, c, m):
    T.couvre(np.ones((S, S, 1)) * np.array(c, np.float32), m)


def dedans(P, d=.008):
    from lot55 import poly2
    return sstep(d, -d, poly2(X, Y, P))


def mats_():
    socle(ORJ)
    C_.matieres_()
    mk("or_m", (.640, .400, .075), .24, 1.0, lo=.45, hi=1.7, edge=2.0, scale=.05, ao=6, bump=.04, cavity=.85, genre=None)


def piece(c, r, tour_, seed=0):
    """Piece d'or : cordon, face frappee d'un point de de."""
    L = [C_.net(lathe([(0, -.11), (.86, -.11), (.90, -.16), (1.0, -.13), (1.0, .13), (.90, .16), (.86, .11), (.70, .11), (.66, .15), (.62, .11), (0, .11)], 34, M["or_m"]), 24)]
    L.append(C_.net(lathe([(0, .19), (.20, .18), (.28, .10)], 14, M["or_m"]), 30))
    for i in range(4):
        a = i * TAU_ / 4 + PI / 4
        q = C_.net(lathe([(0, .17), (.10, .16), (.15, .10)], 10, M["or_m"]), 30)
        pose([q], (math.cos(a) * .40, math.sin(a) * .40, 0))
        L.append(q)
    pose(L, (0, 0, 0), tour_, r)
    pose(L, c)
    return L


def p():
    """Chance : une grosse piece tombe, et d'autres avec elle."""
    mats_()
    r = np.random.default_rng(5)
    L = piece((-3, -12, 2), 25, (66, 12, 0))
    for i, (x, y, z, s) in enumerate(((27, 6, 27, 9.5), (-31, 4, 26, 8.5), (29, -2, -14, 10.5), (-32, 0, -20, 9.0), (8, 12, 38, 7.0), (2, -6, -36, 10.0), (-13, 14, 40, 6.0), (36, 14, 6, 6.0))):
        L += piece((x, y, z), s, tuple(r.uniform((20, -50, 0), (110, 50, 180))))
    vue(68, 34, 0, 0)
    lumiere((1, .90, .66), 3.0, (.7, .3, 1), 8, (1, .72, .25), 9, (.14, .10, .10))
    im = photo(L)
    T = Toile()
    fond(T, (.022, .005, .040), (.085, .020, .140), (.36, .10, .52), (0, .1), 1.3, 1.1, 8, "rayons")
    halo(T, (0, 0), .85, (1.0, .55, .08), .9, 1.8)
    for x in (-.86, -.50, .20, .62, .92):
        q, t_, _ = trait([(x, 1.1), (x, -.5)], [.045, .002], 2)
        T.ajoute(np.clip(q, 0, 1) ** 1.4 * .55, (1.6, .95, .22))
    sujet(T, im, (1.6, .9, 2.6), (3.0, 2.1, .7), 1.35, .95, 1.35)
    for c, k in (((-.36, .30), .13), ((.70, .66), .07)):                           # eclats en croix
        for a in (0, 90):
            q, _, _ = trait([np.array(c) - rot2(a) * k * 1.9, np.array(c), np.array(c) + rot2(a) * k * 1.9], [.001, .022, .001], 6)
            T.ajoute(np.clip(q, 0, 1) * 2.4, (1.2, 1.1, .8))
    etincelles(T, 26, (0, .1), 1.1, OP, 4, 270, .3, .008, .05, 2.3, .4)
    fini(T, "p59_P")


def carte_2d(T, c, a, h, signe, pal, k=1.0):
    """Une carte tranchante : ivoire, bord de lumiere, un signe au milieu."""
    from lot55 import poly2
    q = math.radians(a)
    x, y = X - c[0], Y - c[1]
    u, w = (x * math.cos(q) + y * math.sin(q)) / h, (-x * math.sin(q) + y * math.cos(q)) / h
    d = np.hypot(np.maximum(np.abs(u) - .60, 0), np.maximum(np.abs(w) - .92, 0)) - .08
    m = sstep(.012, -.012, d)
    T.assombrit(np.clip(I.flou(m.astype(np.float32), 12) * .9 - m, 0, 1))
    T.couvre((np.array((1.35, 1.18, .86), np.float32) * (.86 + .22 * w - .16 * u + .10 * bruit(u * 6, w * 6, 3, 5))[..., None]) * k, m)
    T.couvre(np.asarray(I.rampe(np.full((S, S), .84), OP)), sstep(.030, .012, np.abs(d + .015)))
    T.couvre(np.ones((S, S, 1)) * np.array((.34, .10, .05)), sstep(.016, .004, np.abs(d + .115)) * m * .8)
    if signe == "losange":
        s = np.abs(u) / .36 + np.abs(w) / .54 - 1
    elif signe == "coeur":
        s = np.where(w > .02, np.hypot(np.abs(u) - .185, (w - .10)) - .215, np.abs(u) + (.02 - w) * .78 - .385) * 3
    else:
        s = poly2(u, w, C_.lisse_([(0, .56), (.10, .36), (.34, .14), (.42, -.06), (.36, -.24), (.20, -.28), (.05, -.18), (.16, -.50), (-.16, -.50), (-.05, -.18), (-.20, -.28), (-.36, -.24), (-.42, -.06), (-.34, .14), (-.10, .36)], 4)) * 3
    ms = sstep(.05, -.05, s) * m
    T.couvre(np.asarray(I.rampe(np.clip(.60 - .20 * u + .22 * w, 0, 1), pal)), ms)
    return m


def a0():
    """Trois cartes : elles partent en eventail et elles coupent."""
    T = Toile()
    c = np.array((0, -1.05))
    fond(T, (.040, .003, .008), (.170, .012, .024), (.80, .070, .070), tuple(c), 1.7, 1.2, 6, "rayons")
    RO = [(0, (.030, .001, .004)), (.25, (.32, .008, .018)), (.55, (1.05, .045, .055)), (.82, (1.7, .40, .30)), (1, (2.4, 1.6, 1.3))]
    for a in (128, 90, 52):                                                        # sillages
        d = rot2(a)
        n = np.array((-d[1], d[0]))
        for o_ in (-.15, 0, .15):
            q, t_, _ = trait([c + d * .1 + n * o_ * .5, c + d * 1.15 + n * o_], [.02, .085], 2)
            T.ajoute(np.clip(q, 0, 1) ** 1.3 * .70, (1.8, .85, .16))
    for a, s, pal in ((128, "coeur", RO), (52, "pique", VI), (90, "losange", OP)):
        R = 1.18 if a != 90 else 1.30
        carte_2d(T, c + rot2(a) * R * (1.02, 1), a - 90, .40 if a != 90 else .45, s, pal, .95 if a != 90 else 1.08)
    arc(T, tuple(c), 1.86, 32, 148, .11, OP, 1.0, 0, 5, 1.0, 1.4, .8)
    etincelles(T, 40, tuple(c), 1.9, OP, 5, 90, .55, .008, .08, 2.4, .4)
    fini(T, "p59_0")


def a1():
    """Tirage : trois des tournent, un bleu, un rouge, un d'or. On choisit au vol."""
    mats_()
    for n, c in (("de_b", (.045, .160, .620)), ("de_r", (.560, .035, .045)), ("de_o", (.700, .430, .060))):
        mk(n, c, .24, .1, lo=.55, hi=1.6, edge=1.8, scale=.06, ao=6, bump=.03, cavity=.85, genre=None)
    mk("blanc_d", (.85, .82, .74), .35, 0.0, lo=.8, hi=1.2, edge=1.1, scale=.05, ao=4, bump=.0, cavity=.6, genre=None)
    b = []
    for a, m_, r_, sd in ((90, "de_o", (28, 36, 14), 0), (212, "de_b", (40, 22, 50), 1), (328, "de_r", (18, 48, 74), 2)):
        d = rot2(a)
        b += C_.de_((d[0] * 20.5, 0, d[1] * 20.5 - 1.5), 21.5, C_.tourne_(r_), m_, "blanc_d", None, sd)
    vue(54, 34, 8, 0)
    lumiere((1, .96, .88), 3.0, (.5, .5, 1), 7, (1, .7, .3), 7, (.12, .11, .15))
    im = photo(b)
    T = Toile()
    fond(T, (.004, .020, .022), (.014, .070, .070), (.055, .27, .25), (0, 0), 1.4, 1.1, 9, "spirale")
    BL = [(0, (.004, .010, .050)), (.25, (.020, .090, .50)), (.55, (.16, .48, 1.6)), (.82, (.9, 1.4, 2.4)), (1, (2.2, 2.6, 3.0))]
    RO = [(0, (.050, .002, .004)), (.25, (.50, .014, .020)), (.55, (1.6, .12, .10)), (.82, (2.4, .85, .55)), (1, (3.0, 2.3, 1.9))]
    for a0_, pal in ((175, BL), (55, OP), (-65, RO)):
        arc(T, (0, -.03), .86, a0_ + 78, a0_ - 34, .24, pal, 1.0, 0, 5, 1.0, 1.3, .9)
    halo(T, (0, -.03), .34, (1.3, 1.2, .9), .7, 1.7)
    sujet(T, im, (1.2, 1.3, 2.0), (2.4, 1.8, 1.0), 1.40, 1.0, 1.35)
    etincelles(T, 30, (0, 0), 1.1, OP, 5, None, .5, .007, .06, 2.3, .5)
    fini(T, "p59_1")


def a2():
    """Pari : tout le tas de jetons, pousse au milieu du tapis vert ; le quatrieme rapporte."""
    mats_()
    for n, c in (("jv", (.170, .050, .330)), ("ji", (.640, .560, .420)), ("jr", (.420, .030, .040))):
        mk(n, c, .38, .0, lo=.55, hi=1.5, edge=1.7, scale=.06, ao=6, bump=.03, cavity=.85, genre=None)
    r = np.random.default_rng(4)

    def jeton(c, R, h, m_, m2, a0_):
        L = [C_.net(lathe([(0, 0), (R - .5, 0), (R, .5), (R, h - .5), (R - .5, h), (R * .72, h), (R * .69, h - .35), (0, h - .35)], 32, M[m_]), 22)]
        for i in range(8):
            a = i * TAU_ / 8 + a0_
            q = C_.poutre([(R * .96, 0, .25), (R * .96, 0, h - .25)], [R * .19], [R * .075], m2, (1, 0, 0), 4, 10, 3, 20)
            pose([q], (0, 0, 0), (0, 0, math.degrees(a)))
            L.append(q)
        pose(L, c)
        return L
    L = []
    for x, y, n, ms in ((-25, 6, 4, ("jr", "ji")), (-7, -4, 6, ("jv", "or_m")), (13, 0, 8, ("ji", "jv")), (30, 8, 11, ("or_m", "jv"))):      # quatre piles qui montent
        for i in range(n):
            L += jeton((x + r.uniform(-.8, .8), y + r.uniform(-.8, .8), -30 + i * 4.5), 9.2, 4.3, ms[0], ms[1], r.uniform(0, 1))
    vue(66, 34, 20, 0, (3, 0, -8))
    lumiere((1, .92, .74), 2.9, (.5, 1, .4), 6, (1, .8, .3), 8, (.10, .13, .10))
    im = photo(L)
    T = Toile()
    fond(T, (.002, .024, .010), (.008, .090, .036), (.030, .34, .12), (.1, .2), 1.4, 1.0, 5, (0,))
    pl = sstep(-.10, -.16, Y - .02 * X)                                            # le tapis
    T.couvre((np.array((.018, .200, .075), np.float32) * (.75 + .55 * bruit(X * 9, Y * 14, 4, 6) + .30 * np.exp(-(np.hypot(X, Y + .55) / .7) ** 2))[..., None]), pl)
    q, _, _ = trait([(-1.1, -.80), (0, -.86), (1.1, -.80)], [.018, .018, .018], 12)
    T.couvre(np.asarray(I.rampe(np.full((S, S), .62), OP)), sstep(0, .3, q) * .85)
    halo(T, (.62, .42), .62, (1.3, .85, .14), 1.0, 1.7)
    rayons(T, (.62, .42), (1.4, .95, .18), .8, 5, 6, 1.1)
    m = I.flou((np.exp(-(np.hypot((X - .02) / .95, (Y + .60) / .16)) ** 2.5)).astype(np.float32), 3)
    T.assombrit(m * .65)
    sujet(T, im, (.7, 1.9, .6), (3.0, 2.2, .7), 1.35, .8, 1.35)
    P = [(-.92, .10), (-.46, .36), (.02, .58), (.50, .88)]                         # la courbe monte
    q, t_, _ = trait(P, [.012, .030, .045, .060], 22)
    T.couvre(np.asarray(I.rampe(np.clip(np.clip(q, 0, 1) * .5 + .5, 0, 1), OP)) * 1.1, sstep(0, .2, q))
    m = dedans([(.36, .84), (.66, 1.02 - .08), (.62, .66)], .01)
    T.couvre(np.asarray(I.rampe(np.full((S, S), .90), OP)), m)
    etincelles(T, 30, (.62, .5), .8, OP, 5, None, .5, .008, .05, 2.4, .2)
    fini(T, "p59_2")


def a3():
    """Quitte ou double : l'as de pique ouvre un oeil, et l'on est deja ailleurs."""
    T = Toile()
    fond(T, (.012, .004, .044), (.055, .020, .190), (.34, .14, .95), (0, 0), 1.7, 1.2, 7, "spirale")
    for R, a, w in ((1.10, 0, .16), (.88, 130, .20), (1.24, 230, .12)):
        arc(T, (0, 0), R, a + 150, a, w, VI, 1.0, 0, int(R * 10), 1.0, 1.2, .85)
    halo(T, (0, 0), .85, (.75, .35, 1.9), 1.0, 1.7)
    from lot55 import poly2
    P = C_.lisse_([(0, .92), (.13, .64), (.50, .30), (.68, -.02), (.60, -.32), (.34, -.42), (.09, -.28), (.24, -.86), (-.24, -.86), (-.09, -.28), (-.34, -.42), (-.60, -.32), (-.68, -.02), (-.50, .30), (-.13, .64)], 5)
    d = poly2(X, Y, P)
    m = sstep(.008, -.008, d)
    T.assombrit(np.clip(I.flou(m.astype(np.float32), 14) - m, 0, 1))
    v = .16 + .16 * bruit(X * 3, Y * 3, 4, 3) + .20 * sstep(.2, 1.1, Y - X * .5 + .3)
    T.couvre(np.asarray(I.rampe(np.clip(v, 0, 1), VI)) * .75, m)
    T.couvre(np.asarray(I.rampe(np.clip(.70 + .3 * np.sin(X * 3 + Y * 4 + 1), 0, 1), OP)), sstep(.034, .018, np.abs(d + .012)))
    T.ajoute(np.exp(-np.clip(d, 0, 9) * 14) * (1 - m) * .8, (1.5, .85, .18))
    y = Y - .04                                                                    # l'oeil
    h = .235 * np.clip(1 - (X / .47) ** 2, 0, 1) ** .85
    q = np.abs(y) / np.maximum(h, .002)
    e = sstep(1.05, .95, q) * (np.abs(X) < .47)
    T.couvre(np.asarray(I.rampe(np.full((S, S), .78), OP)), sstep(1.34, 1.24, np.abs(y) / np.maximum(h + .012, .002)) * (np.abs(X) < .50) * (1 - e))
    T.couvre((np.array((1.7, 1.55, 1.30), np.float32) * (1.05 - .5 * np.abs(X / .47) ** 2)[..., None]), e)
    d2 = np.hypot(X, y)
    a = np.arctan2(y, X)
    T.couvre(np.asarray(I.rampe(np.clip(.96 - .55 * (d2 / .205) ** 2.4 + .16 * bruit(a * 4, d2 * 6, 3, 4), 0, 1), OP)) * 1.15, sstep(.210, .198, d2) * e)
    plein(T, (.020, .006, .050), sstep(1.08, .92, np.abs(X) / .070 + np.abs(y) / .125) * e)      # pupille en losange
    T.ajoute(sstep(1.1, .5, np.hypot((X + .075) / .035, (y - .085) / .032)) * e * 2, (1, 1, 1))
    for s in (1, -1):
        for i in range(3):                                                         # cils
            b = 90 - s * (18 + 21 * i)
            p0 = np.array((s * (.10 + .135 * i), .04 + .235 * (1 - ((.10 + .135 * i) / .47) ** 2) ** .85 + .035))
            q, _, _ = trait([p0, p0 + rot2(b) * .115], [.022, .003], 2)
            T.couvre(np.asarray(I.rampe(np.full((S, S), .80), OP)), sstep(0, .25, q))
    etincelles(T, 44, (0, 0), 1.2, OP, 6, None, .5, .008, .08, 2.5, .55)
    fini(T, "p59_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 59)
