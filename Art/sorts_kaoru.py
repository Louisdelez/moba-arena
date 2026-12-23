"""Les cinq icones de sorts de Kaoru (256 x 256), dans la peinture de icones.py.

P Vent portant   0 Rafale   1 Paroi d'air   2 Fil tendu   3 Typhon
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_kaoru:P 0 1 2 3'   puis   'sorts_kaoru:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_kaoru as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

CIEL = (.36, .78, 1.0)
R_ = [(0, (.002, .010, .024)), (.25, (.014, .085, .20)), (.55, (.13, .52, .95)), (.82, (.95, 1.7, 2.1)), (1, (2.3, 2.7, 2.9))]


def matieres_():
    socle(CIEL)
    C_.matieres_()
    kw = dict(lo=.62, hi=1.4, edge=1.0, scale=.05, ao=6, bump=.05, cavity=.8)
    for n, c in (("papier", (.70, .64, .53)), ("papier_c", (.11, .38, .66)), ("ciel", (.09, .34, .64)), ("marine", (.030, .060, .130)), ("ecru", (.62, .56, .45)), ("toile", (.09, .13, .20))):
        mk(n, c, .62, 0.0, **kw)
    for n, c in (("botte", (.22, .115, .062)), ("liege", (.44, .29, .16)), ("cuirb", (.27, .135, .066)), ("cuir", (.27, .135, .066))):
        mk(n, c, .46, 0.0, lo=.5, hi=1.8, edge=1.8, scale=.07, ao=6, bump=.10, cavity=.9)
    mk("bois_f", (.30, .165, .080), .6, 0.0, lo=.5, hi=1.7, edge=1.4, scale=.06, ao=6, bump=.08, cavity=.9)


def fond_(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.004, .008, .018), (.012, .028, .055), (.028, .120, .230), c, k, .85, seed, genre)


def lum(k=2.6):
    lumiere((1, .94, .82), k * .85, (.30, .72, 1), 7, (.70, .88, 1), 6, (.055, .075, .115))


def vent(T, P, w, seed=0, k=1.0, n=3, ec=.05):
    """Ruban de vent : plusieurs filets paralleles, effiles, bord franc."""
    g = np.random.default_rng(seed)
    P = np.asarray(P, float)
    for i in range(n):
        o = (i - (n - 1) / 2) * ec
        Q = P + np.array((0, o)) + g.normal(0, ec * .18, P.shape)
        q, u, _ = trait([tuple(x) for x in Q], [.002, w * g.uniform(.6, 1.1), w * g.uniform(.5, 1.0), .002], 30)
        a = np.clip(q, 0, 1)
        T.couvre(np.asarray(I.rampe(np.clip(.45 + .5 * a, 0, 1), R_)), sstep(.0, .25, q) * .85 * k)
        T.ajoute(np.clip(I.flou(a, 9), 0, 1) * .5 * k, (.14, .55, 1.0))


def p():
    """Vent portant : sa botte prend appui sur l'air, le vent l'enveloppe et le porte."""
    matieres_()
    o = [relief([(-17, 34), (-15, 10), (-17, -4), (-22, -17), (-20, -25), (4, -26), (24, -26), (36, -24), (38, -18), (30, -12), (16, -8), (8, 0), (5, 12), (7, 34)], 10, "botte", .9, .8, True, 9000),
         relief([(-23, -24), (-23, -31), (-8, -31), (-6, -28), (6, -32), (34, -32), (40, -26), (39, -22), (4, -24)], 11.5, "liege", .5, .8, False, 5000)]
    for z, x0, x1 in ((27, -17.5, 7.5), (16, -16.5, 6.5), (5, -17, 8.5)):                          # sangles
        P = [(x0, 0, z), (x0 + 3, -10.5, z - .5), ((x0 + x1) / 2, -12.6, z - 1), (x1 - 3, -10.5, z + .4), (x1, 0, z + 1)]
        o.append(tu(P, [2.1, 2.3, 2.3, 2.3, 2.1], 8, "cuirb", 24))
        o += [H.blob((x0 + 13, -14.2, z - 1), (3.3, 1.8, 3.0), "argent_a", sub=3)]
    for i in range(5):                                                                              # fil enroule a la cheville
        z = -3.5 - 1.9 * i
        o.append(tu([(-19 - .8 * i, 0, z), (-12, -11.5, z), (0, -13.0, z - .6), (9 + 2.6 * i, -9, z - 1), (12 + 3 * i, 0, z - 1)], .85, 6, "fil_a", 24))
    o.append(tu([(-19, 0, 35), (-14, -11, 37), (-5, -13.5, 36), (5, -11, 37.5), (9.5, 0, 35)], [3.6, 4.2, 4.0, 4.3, 3.6], 10, "ecru", 24))
    for k, (dx, dz, l) in enumerate(((-1.0, .62, 34), (-1.0, .22, 30), (-.92, -.12, 22))):              # aile de papier au talon
        c = A3(-17, -8, -2 - 6 * k)
        d = unit(A3(dx, -.05, dz))
        o.append(L30.petale(c, d, (0, -1, 0), l, 5.8 - .8 * k, "papier" if k % 2 == 0 else "ciel", "laque_c", .10, .8, .12, 12, 8, .7))
    pose(o, (2, 0, 0), (0, -10, 0), .92)
    vue(56, 32, 5, -10)
    lum(2.7)
    im = photo(o)
    T = Toile()
    fond_(T, (0, -.2), 1.35, 4)
    halo(T, (0, -.1), .75, (.06, .30, .65), .65, 1.9)
    arc(T, (0, .0), .86, 200, 20, .16, R_, .92, -14, 3, .9, 1.0, .75)
    for y0, sd in ((.42, 1), (.02, 2)):
        vent(T, [(-1.15, y0 + .16), (-.5, y0 - .06), (.3, y0 + .16), (1.15, y0 + .02)], .030, sd, .55)
    sujet(T, im, (.8, 1.8, 2.8), (1.2, 1.6, 2.2), 1.05, .95, 1.4)
    vent(T, [(-1.2, -.80), (-.4, -.66), (.35, -.72), (1.2, -.48)], .046, 5, 1.0, 3, .085)
    arc(T, (0, .0), .86, 20, -158, .15, R_, .92, -14, 6, 1.0, 1.1, .85)
    etincelles(T, 40, (0, -.4), 1.1, R_, 5, 20, .6, .0065, .10, 2.4, .2)
    fini(T, "p32_P")


def a0():
    """Rafale : un tourbillon penche file droit devant et arrache des papiers."""
    matieres_()
    g = np.random.default_rng(5)
    o = []
    for x, z, t, m_ in ((-36, 14, 15, "papier"), (31, 33, 13, "papier"), (33, -8, 11, "papier_c"), (-27, -14, 10, "papier_c"), (13, -29, 9, "papier"), (-40, 38, 9, "ciel"), (3, 14, 12, "papier")):
        d, h = unit(A3(g.normal(), .3 * g.normal(), g.normal())), unit(A3(.5 * g.normal(), -1, .5 * g.normal()))
        n = np.cross(d, h)
        q = np.linspace(-1, 1, 6)[:, None, None]                                                       # feuille carree qui se cintre
        w = np.linspace(-1, 1, 5)[None, :, None]
        G = A3(x, -14, z) + d * q * t * .62 + n * w * t * .46 + h * (q ** 2 * t * .22)
        o.append(L30.coque(G, m_, "laque_c" if m_ == "papier" else None, tuple(A3(x, -14, z) - h * 30), .5, .7, .1, .1, 0, 8, 6, False, (1, 1, 1, 1), True, angle=24))
    vue(56, 32)
    lum(2.9)
    im = photo(o)
    T = Toile()
    fond_(T, (.1, .1), 1.35, 6)
    halo(T, (.1, .15), .85, (.06, .30, .65), .7, 1.9)
    c, s = math.cos(math.radians(-24)), math.sin(math.radians(-24))
    x, y = X * c + Y * s, -X * s + Y * c                                                                 # repere du tourbillon, penche vers l'avant
    v = np.clip((y + 1.05) / 2.1, 0, 1)
    w = .075 + .62 * v ** 1.55
    q = x - .10 * np.sin(y * 4.2) * (1 - v)
    u = q / w
    th = np.arcsin(np.clip(u, -1, 1))
    ban = .5 + .5 * np.sin((y * 15.5 / (.55 + .75 * v)) + th * 1.05 + 1.0 * bruit(th * 1.1, y * 2.2, 3, 2))    # bandes qui s'enroulent
    fin_ = bruit(th * 1.3 + y * 2.0, y * 11 + th * .8, 4, 4)
    L = np.clip(.10 + .60 * ban ** 1.6 + .30 * fin_ + .22 * (-u * .8) * np.sqrt(np.clip(1 - u ** 2, 0, 1)) + .12, 0, .97)
    bord = 1.0 + .13 * np.sin(y * 15.5 / (.55 + .75 * v) + 1.4) + .06 * fin_
    m = sstep(bord, bord - .16, np.abs(u)) * sstep(-1.05, -.95, y) * sstep(1.10, .92, y)
    T.ajoute(np.exp(-np.clip(np.abs(u) - 1, 0, 9) * 2.6) * .30, (.10, .50, 1.0))
    T.couvre(np.asarray(I.rampe(L, R_)), m * .97)
    for i, (t, k_) in enumerate(((.90, 1.0), (.66, .9), (.43, .8), (.24, .7))):                              # filets qui debordent
        yc, R = -1.05 + 2.1 * t, .075 + .62 * t ** 1.55
        P = np.array((-yc * s, yc * c)) + np.array((.10 * math.sin(yc * 4.2) * (1 - t) * c, .10 * math.sin(yc * 4.2) * (1 - t) * s))
        arc(T, tuple(P), R * 1.22, -200, 12, .085 + .06 * t, R_, .30, -24, 3 + i, k_, 1.1, .85)
    b = np.array((1.05 * s, -1.05 * c))
    halo(T, b, .42, (.5, 1.3, 2.0), .8, 1.6)
    sujet(T, im, (.8, 1.8, 2.8), (1.2, 1.6, 2.2), 1.0, .95, 1.3)
    etincelles(T, 46, (.05, 0), 1.2, R_, 6, 66, .8, .0065, .10, 2.4, .2)
    fini(T, "p32_0")


def a1():
    """Paroi d'air : une fleche se brise sur un mur de vent dresse."""
    matieres_()
    d = unit(A3(1, .30, -.16))
    e = A3(8, -8, 0)
    o = [tu([e - d * 78, e - d * 40, e - d * 15], 2.5, 10, "bois_f"), tu([e - d * 19, e - d * 15.5, e - d * 9, e + d * 7], [2.4, 7.2, 5.0, .1], 6, "argent_a", None, False)]
    for k in range(3):
        a = TAU_ * k / 3 + .5
        h = np.cross(d, (0, 0, 1)) * math.cos(a) + A3(0, 0, 1) * math.sin(a)
        o.append(L30.petale(e - d * 56, -d + h * .32, np.cross(h, d), 25, 5.5, "marine", "papier", 0, .8, .05, 8, 6, .5))
    ec = []
    g = np.random.default_rng(3)
    for i in range(9):                                                                                # eclats de bois
        c = e + A3(-4 + 6 * g.normal(), -6 + 4 * g.normal(), 14 * g.normal())
        v = unit(A3(-1, g.normal(), 1.3 * g.normal()))
        ec.append(tu([c, c + v * g.uniform(4, 9)], [1.3, .1], 5, "bois_f", None, False))
    pose(o + ec, (-4, 0, -2), (0, 0, 0), .95)
    vue(56, 32)
    lum(2.9)
    im = photo(o + ec)
    T = Toile()
    fond_(T, (.3, 0), 1.35, 7, "rayons")
    c = proj([(e + d * 6) * .95 + (-4, 0, -2)])[0]
    halo(T, (.45, 0), .75, (.06, .30, .65), .7, 1.9)
    xb = .30 + .16 * (1 - (Y / 1.05) ** 2)                                                             # le mur : bombe, a filets montants
    q = X - xb
    st = bruit(q * 9 - .7 * np.sin(Y * 3.2), Y * 1.7 + q * 2.2, 4, 4)
    m = sstep(-.03, .015, q) * sstep(.60, .30, q)
    T.couvre(np.asarray(I.rampe(np.clip(.48 + .55 * st - q * .5, 0, 1), R_)), m * .80)
    for j_, w_ in ((0, .026), (.13, .013), (.27, .010)):
        k = sstep(w_, w_ * .25, np.abs(q - j_ - .012 * np.sin(Y * 9 + j_ * 9)))
        T.couvre(np.broadcast_to(np.float32((1.9, 2.5, 2.9)), (S, S, 3)), k * (.95 if j_ == 0 else .55))
    T.ajoute(np.exp(-np.clip(-q, 0, 9) / .10) * (q < 0) * .75, (.14, .60, 1.1))
    sujet(T, im, (.8, 1.8, 2.8), (1.2, 1.7, 2.3), 1.10, .95, 1.4)
    for R, k in ((.16, 1.0), (.30, .65), (.45, .40)):                                                   # ondes de choc
        anneau(T, c, R, .018, CIEL, 1.35, k * .9, 3, .15)
    halo(T, c, .17, (.8, 1.7, 2.6), .7, 1.5)
    halo(T, c, .05, (3, 3, 3), 1.2, 1.6)
    etincelles(T, 44, tuple(c), .9, R_, 6, 180, 1.0, .0065, .09, 2.6, .08)
    fini(T, "p32_1")


def a2():
    """Fil tendu : la raie de papier file au bout d'un fil d'argent et l'entraine."""
    matieres_()
    o = C_.raie((0, 0, 0), (.62, -.30, .72), (-.35, -.86, .36), (-46, -14, -60))
    pose(o, (13, 0, 15), (0, 0, 0), .92)
    f = [tu([(-62, -30, -66), (-22, -18, -22), (8, -7, 9)], [1.5, 1.2, .8], 8, "fil_a", 40)]
    vue(60, 34, 0, 0)
    lum(2.9)
    im = photo(o + f)
    T = Toile()
    u, n = rot2(45), rot2(135)
    fond(T, (.004, .008, .018), (.012, .028, .055), (.034, .140, .260), tuple(u * .3), 1.35, .85, 6, (45,))
    halo(T, u * .3, .75, (.06, .30, .65), .7, 1.9)
    for i, s in enumerate((-.62, -.34, .36, .66)):
        P = [tuple(-u * 1.3 + n * s), tuple(-u * .5 + n * (s + .05)), tuple(u * .3 + n * (s - .04)), tuple(u * 1.0 + n * s)]
        q, _, _ = trait(P, [.002, .034, .026, .002], 24)
        T.ajoute(np.clip(q, 0, 1) ** .7 * .55, (.35, 1.1, 1.9))
    a, b = proj([(-62, -30, -66), (4, -8, 5)])
    q, _, _ = trait([tuple(a - (b - a) * .3), tuple(b)], [.034, .012], 3)
    T.ajoute(np.clip(I.flou(np.clip(q, 0, 1), 12), 0, 1) * 1.3, (.25, .9, 1.6))
    sujet(T, im, (.8, 1.8, 2.8), (1.2, 1.7, 2.2), 1.0, .95, 1.4)
    T.ajoute(np.clip(q, 0, 1) ** 1.5 * 1.2, (1.6, 2.4, 2.8))
    for t in (.30, .52):                                                                               # le fil vibre
        halo(T, a + (b - a) * t, .10, (1.4, 2.4, 3), .8, 1.6)
    etincelles(T, 18, tuple(a + (b - a) * .4), 1.1, R_, 5, 45, .35, .006, .14, 2.4, .1)
    fini(T, "p32_2")


def a3():
    """Typhon : l'oeil du cyclone vu d'en haut, la carpe de papier y tourne."""
    matieres_()
    o = C_.carpe((0, 0, 0), (.92, -.25, .30), (.25, -.90, -.34), (0, 60, 0))
    pose(o, (-1, 0, 27), (0, 0, 0), .74)
    vue(56, 32)
    lum(2.9)
    im = photo(o)
    T = Toile()
    fond_(T, (0, 0), 1.5, 9)
    r, a = np.hypot(X, Y / .94) + .012, np.arctan2(Y / .94, X)
    ph = a * 3 + 5.6 * np.log(r)                                                                         # bras spiraux
    st = .5 + .5 * np.sin(ph + 1.1 * bruit(X * 3, Y * 3, 3, 2))
    fin_ = bruit(np.cos(a + 1.9 * np.log(r)) * 3.4, np.sin(a + 1.9 * np.log(r)) * 3.4, 4, 5)
    v = np.clip(.12 + .62 * st ** 1.4 + .34 * fin_ + .10 * (1 - r), 0, .92)
    m = sstep(.17, .30, r) * sstep(1.30, .95, r)
    T.couvre(np.asarray(I.rampe(v, R_)), m * .92)
    T.ajoute(np.exp(-((r - .235) / .045) ** 2) * 1.1, (.45, 1.5, 2.2))
    halo(T, (0, 0), .16, (.5, 1.5, 2.6), .75, 1.6)
    halo(T, (0, 0), .06, (3, 3, 3), 1.2, 1.7)
    T.C *= (1 - .45 * np.exp(-((X / .62) ** 2 + ((Y - .50) / .30) ** 2)))[..., None]                         # la carpe se detache
    sujet(T, im, (.8, 1.8, 2.8), (1.2, 1.7, 2.2), 1.05, 1.0, 1.4)
    for a0_, a1_, R, sd in ((-150, -290, .74, 3), (20, -118, .88, 5)):
        arc(T, (0, 0), R, a0_, a1_, .13, R_, .94, 0, sd, 1.0, 1.1, .85)
    etincelles(T, 54, (0, 0), 1.2, R_, 7, None, .5, .0065, .08, 2.4, .35)
    fini(T, "p32_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 32)
