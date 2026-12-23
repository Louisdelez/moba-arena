"""Les cinq icones de sorts de Thessaly (256 x 256), dans la peinture de icones.py.

P Charge   0 Arc   1 Champ statique   2 Chute de foudre   3 Nuage noir
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_thessaly:P 0 1 2 3'   puis   'sorts_thessaly:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_thessaly as C_
from icones_lotC import bourgeons, cumulus, trait_brise
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

VIOLET = (.66, .36, 1.0)
R_ = [(0, (.010, .003, .030)), (.25, (.085, .022, .26)), (.55, (.50, .20, 1.15)), (.82, (1.55, 1.05, 2.3)), (1, (2.7, 2.4, 3.0))]


def matieres_():
    socle(VIOLET)
    C_.matieres_()
    gemme("orage", (.030, .006, .10), (.42, .14, 1.0), (1.0, .7, 1.6), 1.0)
    mk("tranchant_c", (.840, .560, .400), .18, 1.0, lo=.7, hi=1.3, edge=1.4, scale=.05, ao=4, bump=.02, cavity=.8)
    mk("cuir_g", (.24, .125, .066), .5, 0.0, lo=.5, hi=1.8, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)


def fond_(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.006, .004, .016), (.020, .014, .048), (.075, .036, .19), c, k, .85, seed, genre)


def lum(k=2.6):
    lumiere((1, .86, .70), k, (.58, .32, 1), 5.5, (.45, .60, 1), 4.5, (.060, .050, .095))


def eclair(T, P, w, k=1.0, halo_=1.0, seed=0, casse=0, amp=.05):
    """Eclair epais, anguleux, au coeur blanc ; casse : nombre de brisures ajoutees par segment."""
    P = [np.asarray(q, float) for q in P]
    if casse:
        g = np.random.default_rng(seed)
        Q = [P[0]]
        for a, b in zip(P, P[1:]):
            n = np.array((-(b - a)[1], (b - a)[0])) / (np.linalg.norm(b - a) + 1e-9)
            for i in range(1, casse + 1):
                Q.append(a + (b - a) * (i / (casse + 1) + g.uniform(-.06, .06)) + n * amp * (1 if i % 2 else -1) * g.uniform(.6, 1.3))
            Q.append(b)
        P = Q
    q, u, _ = trait_brise(P, w)
    a = np.clip(q, 0, 1)
    b = np.clip(I.flou(a, 12), 0, 1)
    T.ajoute(b * 1.0 * halo_ * k, (.45, .18, 1.10))
    T.couvre(np.asarray(I.rampe(np.clip(.40 + .72 * a, 0, 1), R_)), sstep(.02, .22, q) * min(1, k))
    return q


def p():
    """Charge : trois charges tournent autour d'une boule de cuivre, la foudre va tomber."""
    matieres_()
    o = [H.blob((0, 0, 0), (13.5, 13.5, 13.5), "orage", sub=5)]
    for i in range(3):                                                                    # cage de cuivre
        a = i * PI / 3 + .2
        c = np.linspace(0, TAU_, 49)
        o.append(tu(np.stack([np.cos(c) * math.cos(a) * 15.2, np.cos(c) * math.sin(a) * 15.2, np.sin(c) * 15.2], 1), 1.35, 8, "cuivre_c"))
    for i in range(3):
        d = A3(math.cos(PI / 2 + i * TAU_ / 3), 0, math.sin(PI / 2 + i * TAU_ / 3))
        o.append(tu([d * 14, d * 19, d * 21.5, d * 30], [4.2, 5.0, 3.0, .1], 8, "cuivre_a", None, False))
    pose(o, (0, 0, 0), (0, 0, 0), 1.0)
    vue(56, 32, 8, 8)
    lum(2.8)
    im = photo(o)
    T = Toile()
    fond_(T, (0, 0), 1.4, 4, "rayons")
    halo(T, (0, 0), .80, (.26, .10, .70), .75, 1.9)
    anneau(T, (0, 0), .80, .030, VIOLET, 1.0, .9, 3, .4)
    sujet(T, im, (1.3, .7, 2.4), (.9, 1.0, 2.2), 1.05, 1.0, 1.4)
    halo(T, (0, 0), .16, (1.0, .5, 2.0), .45, 1.6)
    for i in range(3):                                                                    # trois eclairs, a 120 degres
        a = 30 + 120 * i
        c = rot2(a) * .72
        u, n = rot2(a - 72), rot2(a + 18)
        Z = [c + u * .36 + n * .05, c + u * .02 + n * .13, c + u * .07 - n * .03, c - u * .38 - n * .06]
        halo(T, c, .30, (.50, .20, 1.2), .6, 1.7)
        eclair(T, Z, .115, 1.0, .9)
    for i in range(3):
        fleche(T, (0, 0), .93, 58 + 120 * i, 92 + 120 * i, .06, R_, 1.0, i, .09)
    etincelles(T, 40, (0, 0), 1.1, R_, 5, None, .5, .0065, .06, 2.4, .3)
    fini(T, "p33_P")


def a0():
    """Arc : l'eclair rebondit d'un bouclier a l'autre, quatre fois."""
    matieres_()
    mk("fer_n", (.075, .070, .105), .38, 1.0, lo=.45, hi=1.9, edge=2.2, scale=.07, ao=7, bump=.12, cavity=.95)
    K = [np.array(q) for q in ((-1.15, 1.10), (-.50, .34), (.44, .62), (.06, -.30), (.70, -.64), (1.2, -1.10))]
    o = []
    for i, (c, r) in enumerate(zip(K[1:5], (17.5, 13.0, 11.5, 9.0))):                                       # quatre boucliers ennemis, de plus en plus loin
        ax = unit(A3((-.42, .38, -.30, .34)[i], -1, (.20, -.24, .30, .10)[i]))
        q = [L30.tournage((0, 0, 0), [(0, 0), (r * .92, 0), (r, r * .08), (r * .93, r * .17), (r * .80, r * .14), (r * .42, r * .27), (0, r * .32)], "fer_n", 40, tuple(ax), 24)]
        u = unit(np.cross(ax, (0, 0, 1)))
        w = np.cross(u, ax)
        t = np.linspace(0, TAU_, 49)[:, None]
        for R, e, m_ in ((r * .95, r * .075, "cuivre_c"), (r * .40, r * .05, "cuivre_a")):
            q.append(tu(ax * (r * (.13 if R > r * .5 else .28)) + u * np.cos(t) * R + w * np.sin(t) * R, e, 8, m_))
        for j in range(8):
            a = TAU_ * j / 8 + .2 * i
            p_ = ax * r * .17 + (u * math.cos(a) + w * math.sin(a)) * r * .70
            q.append(H.blob(tuple(p_), (r * .065,) * 3, "cuivre_c", sub=3))
        q.append(H.blob(tuple(ax * r * .33), (r * .17,) * 3, "cuivre_c", sub=4))
        pose(q, (c[0] * 41, 0, c[1] * 41), (0, 0, 0), 1.0)
        o += q
    vue(56, 32)
    lum(3.0)
    im = photo(o)
    T = Toile()
    fond_(T, (-.1, .1), 1.35, 6)
    halo(T, (0, .1), .85, (.24, .09, .66), .7, 1.9)
    sujet(T, im, (1.3, .7, 2.4), (.9, 1.0, 2.2), 1.10, 1.0, 1.4)
    for i, (a, b) in enumerate(zip(K, K[1:])):
        eclair(T, [a, b], (.105, .088, .074, .060, .040)[i], 1.0, .9, 11 + i, 3, .085)
    for i, (c, r) in enumerate(zip(K[1:5], (.20, .16, .14, .11))):                                          # impact serre au centre de chacun
        halo(T, c, r * 1.3, (.85, .42, 1.9), .7, 1.7)
        halo(T, c, r * .45, (3, 2.8, 3.2), 1.2, 1.7)
        for q in range(8):
            d = rot2(q * 45 + 20 * i + 10)
            k, _, _ = trait([tuple(c + d * r * .15), tuple(c + d * r * (1.7 if q % 2 else 1.0))], [.026 * r / .2, .001], 2)
            T.couvre(np.broadcast_to(np.float32((2.6, 2.3, 3.0)), (S, S, 3)), sstep(0, .5, k))
    etincelles(T, 44, (0, .1), 1.2, R_, 6, None, .5, .0065, .07, 2.4, .2)
    fini(T, "p33_0")


def a1():
    """Champ statique : la bobine de cuivre gronde sous une coupole d'eclairs."""
    matieres_()
    o = [L30.tournage((0, 0, -44), [(0, 0), (24, 0), (26, 2), (26, 6), (21, 8), (15, 9), (0, 9)], "cuivre_a", 36, (0, 0, 1), 22), tu([(0, 0, -36), (0, 0, 12)], 8.5, 24, "arc_v")]
    a = np.linspace(0, TAU_ * 9, 400)
    o.append(tu(np.stack([np.cos(a) * 11, np.sin(a) * 11, np.linspace(-33, 7, 400)], 1), 1.75, 8, "cuivre_c"))
    o += C_.isolateur((0, 0, 11), (0, 0, 1), 12, 2, 5.0, seg=28)
    c = np.linspace(0, TAU_, 61)
    o.append(tu(np.stack([np.cos(c) * 19, np.sin(c) * 19, np.full(61, 23.)], 1), 7.2, 16, "cuivre_c"))
    o.append(L30.tournage((0, 0, 20), [(0, 0), (19, 1), (19, 5), (0, 7)], "cuivre_a", 32, (0, 0, 1), 22))
    pose(o, (0, 0, -3), (0, 0, 0), .84)
    vue(56, 32, 14, 0)
    lum(2.8)
    im = photo(o)
    T = Toile()
    fond_(T, (0, .1), 1.4, 8)
    c = np.array((0, .22))
    halo(T, c, .75, (.24, .09, .65), .75, 1.9)
    r = np.hypot(X, (Y + .30) / 1.12)                                                       # coupole
    f = np.abs(np.sin(X * 8 + Y * 4.6) * np.sin(X * 8 - Y * 4.6) * np.sin(Y * 9.2))
    m = sstep(1.0, .95, r) * sstep(-.80, -.72, Y)
    T.ajoute(m * (.05 + .30 * r ** 6 + .16 * f * r), (.42, .18, 1.1))
    sujet(T, im, (1.3, .7, 2.4), (.9, 1.0, 2.2), 1.05, 1.0, 1.4)
    for i, (x, y) in enumerate(((-.86, .18), (.84, .30), (-.52, .72), (.44, .76), (-.88, -.42), (.90, -.30))):
        s = 1 if x > 0 else -1
        eclair(T, [c + (s * .26, .02 if y > 0 else -.06), (x, y)], .040, 1.0, .85, 5 + i, 3, .075)
        halo(T, (x, y), .13, (1.3, .8, 2.4), .9, 1.6)
    k = np.abs(r - .975)
    T.couvre(np.asarray(I.rampe(np.clip(.95 - k * 9, 0, 1), R_)), sstep(.045, .012, k) * sstep(-.80, -.72, Y) * .95)
    T.ajoute(np.exp(-(k / .06) ** 1.4) * .8 * sstep(-.80, -.72, Y), (.50, .22, 1.2))
    halo(T, c, .16, (1.0, .6, 2.1), .30, 1.7)
    etincelles(T, 40, tuple(c), 1.0, R_, 5, None, .5, .006, .06, 2.4, .3)
    fini(T, "p33_1")


def a2():
    """Chute de foudre : la lance a trois pointes tombe du ciel dans une colonne d'eclair."""
    matieres_()
    L30.gemme = gemme
    o = C_.lance_()
    pose(o, (0, 0, -88), (0, 0, 90), 1.0)                                                   # la tete a l'origine, le plat vers nous
    pose(o, (0, 0, 0), (0, 180, 0), 1.0)
    pose(o, (0, 0, -16), (0, 0, 0), .98)
    pose(o, (0, 0, 0), (0, 14, 0), 1.0)
    vue(56, 32, 0, 0)
    lum(2.9)
    im = photo(o)
    T = Toile()
    u = rot2(90 - 14 + 180)
    fond(T, (.006, .004, .016), (.020, .014, .048), (.075, .036, .19), (-.1, -.5), 1.4, .85, 5, (76,))
    b = np.array((-.16, -.70))
    h = b - u * 1.9
    halo(T, b, .80, (.28, .10, .75), .8, 1.8)
    n = np.array((-u[1], u[0]))
    w = np.abs((X - b[0]) * n[0] + (Y - b[1]) * n[1])
    v = -((X - b[0]) * u[0] + (Y - b[1]) * u[1])
    T.ajoute(np.exp(-(w / (.26 + .05 * v)) ** 2) * (v > -.05) * .42, (.45, .18, 1.15))                 # colonne
    for i, s in enumerate((-.42, .40)):
        eclair(T, [h + n * s * .8, b + n * s * .8 - u * .75, b + n * s * .22 - u * .06], .085, 1.0, 1.0, 21 + i, 3, .10)
    sujet(T, im, (1.3, .7, 2.4), (1.0, 1.0, 2.2), 1.10, 1.0, 1.4)
    halo(T, b, .28, (1.0, .55, 2.1), .75, 1.6)
    halo(T, b, .12, (3, 2.9, 3.2), 1.6, 1.6)
    for R, k in ((.42, 1.0), (.70, .75), (.98, .5)):                                         # onde au sol
        anneau(T, b, R, .045, VIOLET, .30, k * 1.3, 3, .3)
    g = np.random.default_rng(8)
    for i in range(9):                                                                     # eclats du sol
        a = 12 + 156 * i / 8
        q, _, _ = trait([tuple(b + rot2(a) * (.16, .10)), tuple(b + rot2(a) * (.62, .46) * g.uniform(.7, 1.2))], [.045, .001], 2)
        T.couvre(np.broadcast_to(np.float32((2.5, 2.2, 3.0)), (S, S, 3)), sstep(0, .5, q))
    etincelles(T, 54, tuple(b), 1.1, R_, 6, 90, 1.2, .0065, .10, 2.6, .1)
    fini(T, "p33_2")


def a3():
    """Nuage noir : un orage bas, eclaire du dedans, crache trois eclairs."""
    matieres_()
    T = Toile()
    fond_(T, (0, -.5), 1.4, 9)
    halo(T, (0, -.55), .75, (.24, .09, .68), .75, 1.8)
    for i in range(26):                                                                     # pluie
        g = np.random.default_rng(i)
        x, y = g.uniform(-1.1, 1.2), g.uniform(-1.0, .0)
        q, _, _ = trait([(x, y), (x - .05, y - .20)], [.002, .009], 2)
        T.ajoute(np.clip(q, 0, 1) * .8, (.45, .40, 1.1))
    for i, P in enumerate(([(-.52, .10), (-.42, -.34), (-.62, -.42), (-.50, -.98)], [(.02, .10), (.16, -.30), (-.08, -.42), (.08, -1.10)], [(.56, .10), (.48, -.30), (.70, -.40), (.62, -.92)])):
        eclair(T, P, (.070, .125, .065)[i], 1.0, 1.0, i, 0)
        halo(T, P[-1], .26, (.9, .45, 1.9), .8, 1.6)
    I.foudre(T, (.16, -.30), (.42, -.78), (.55, .30, 1.0), .013, 4, 3, .2, 1.0)
    I.foudre(T, (-.42, -.34), (-.86, -.70), (.55, .30, 1.0), .012, 6, 3, .2, 1.0)
    pal = [(0, (.012, .010, .030)), (.30, (.045, .038, .095)), (.58, (.15, .13, .28)), (.82, (.40, .36, .64)), (1, (.95, .88, 1.35))]
    arr = [(-.62, .52, .34), (0, .74, .40), (.62, .56, .34), (.30, .62, .36), (-.30, .62, .36)]
    cumulus(T, bourgeons(arr, 3, 7), [(q, tuple(np.array(c) * .55)) for q, c in pal], 5, (-.4, .8), 1.0)
    lueur = np.exp(-(((X - .02) / .55) ** 2 + ((Y - .10) / .26) ** 2))
    av = [(-.78, .20, .27), (-.42, .18, .32), (0, .16, .36), (.42, .18, .32), (.80, .22, .26), (-.2, .36, .32), (.24, .36, .32)]
    cumulus(T, bourgeons(av, 5, 8), pal, 8, (-.45, .78), 1.0)
    T.ajoute(lueur * .50, (.50, .20, 1.25))                                                    # lueur sous le ventre du nuage
    for x, y, r, k in ((-.40, .26, .16, .9), (.32, .36, .19, 1.1), (.70, .28, .12, .7)):
        halo(T, (x, y), r, (1.3, .8, 2.4), k, 1.5)
    for s in (1, -1):                                                                         # deux yeux de braise : l'orage suit sa proie
        c = np.array((.05 + s * .23, .20))
        x, y = (X - c[0]) * s, Y - c[1]
        m = sstep(.0, .022, .070 - np.abs(y + .02 - .42 * (x + .02)) - .35 * np.maximum(x - .06, 0)) * sstep(.17, .14, np.abs(x)) * sstep(-.02, .01, .055 - (y - .30 * x))
        T.couvre(np.broadcast_to(np.float32((2.8, 2.5, 3.1)), (S, S, 3)), m)
        T.ajoute(np.clip(I.flou(m.astype(np.float32), 10), 0, 1) * 1.6, (.9, .45, 1.9))
    etincelles(T, 34, (.05, -.7), .9, R_, 5, 90, 1.2, .006, .07, 2.4, .1)
    fini(T, "p33_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 33)
