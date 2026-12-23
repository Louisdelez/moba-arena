"""Les cinq icones de sorts de Noor (256 x 256), dans la peinture de icones.py.

P Mirage   0 Eventail de lames   1 Tempete de sable   2 Salto   3 Execution
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_noor:P 0 1 2 3'   puis   'sorts_noor:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_noor as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

SAFRAN = (1.0, .70, .12)
R_ = [(0, (.030, .010, .002)), (.25, (.34, .095, .006)), (.55, (1.25, .55, .055)), (.82, (2.2, 1.45, .40)), (1, (2.9, 2.5, 1.5))]
SANG = [(0, (.030, .002, .004)), (.25, (.36, .020, .012)), (.55, (1.30, .16, .050)), (.82, (2.3, .95, .35)), (1, (3.0, 2.4, 1.6))]


def matieres_():
    socle(SAFRAN)
    C_.matieres_()
    mk("bois", (.300, .150, .060), .6, 0.0, lo=.6, hi=1.5, edge=1.4, scale=.08, ao=5, bump=.08, cavity=.9, genre=None)
    gemme("verre_d", (.16, .040, .004), (1.0, .42, .030), (1.0, .80, .40), 1.15)
    gemme("verre_f", (.42, .22, .050), (1.0, .72, .24), (1.0, .95, .72), 1.15)


def lum(k=2.8, g=(1, .55, .15), d=(1, .80, .45)):
    lumiere((1, .93, .80), k, g, 8, d, 8, (.13, .10, .085))


def dague(l=52.0, w=6.4):
    """Petite lame de jet en verre : manche d'or, ventre large."""
    L = C_.tranche([(0, 0, 14), (0, .6, 14 + l * .5), (0, 0, 14 + l)], [(0, w * .45), (.45, w), (.8, w * .62), (1, 0)], [(0, w * .45), (.45, w), (.8, w * .62), (1, 0)], [(0, 2.4), (.5, 2.0), (1, .1)],
                   [(-1, .05, "verre_f"), (-.45, .6, "verre_d"), (0, 1.0, "verre_f"), (.45, .6, "verre_d"), (1, .05, None)], 26, angle=10)
    L += [tu([(0, 0, -6), (0, 0, 14)], [1.9, 2.3], 8, "cuir_n"), C_.tournage((0, 0, 12), [(2.4, 0), (4.4, 1.2), (4.0, 2.8), (2.4, 3.6)], "or_n", 12, (0, 0, 1), 20), tu(cercle((0, 0, -10), 3.8, 25), 1.2, 7, "or_n")]
    return L


def p():
    """Mirage : elle sort du cercle ; dessous, la meme, a l'envers, tremble dans la chaleur."""
    T = Toile()
    fond(T, (.030, .008, .030), (.120, .034, .070), (.95, .36, .080), (0, .22), 1.5, 1.0, 4, (2,))
    c = np.array((0, .20))
    d = np.hypot(X, Y - c[1])
    m = sstep(.665, .640, d) * (Y > -.12)
    T.couvre(np.asarray(I.rampe(np.clip(1.02 - .42 * d / .65 + .10 * bruit(X * 3, Y * 14, 3, 3), 0, 1), R_)) * 1.05, m)
    halo(T, c, .95, (1.5, .60, .12), .75, 1.8)
    # le desert : dunes sombres et miroir
    y0 = -.12
    dune = y0 + .10 * np.sin(X * 2.4 + 1.0) * (np.abs(X) > 0) * .6 + .02 * np.sin(X * 9)
    q = sstep(.012, -.012, Y - dune)
    sable = np.stack([.42 + .30 * bruit(X * 2 + 3, Y * 16, 3, 5)] * 3, 2) * np.array((.62, .215, .085)) * 1.0
    T.couvre(np.clip(sable, 0, 2), q)

    def femme(x, y):
        """Silhouette : capuchon d'echarpe, hanche, pan qui vole, sabre a la main."""
        b = np.maximum(sstep(1.06, .94, np.hypot(x / .105, (y - .56) / .135)), 0)
        l = np.interp(y, [-.62, -.36, -.20, -.19, -.02, .08, .16, .30, .40, .46], [.115, .165, .165, .255, .185, .115, .115, .185, .15, .06])
        b = np.maximum(b, sstep(.014, -.014, np.abs(x + .02 * np.sin(y * 8)) - l) * (y < .46) * (y > -.62))
        b = b * (1 - sstep(.020, .004, np.abs(x) - .028 * np.clip((-.12 - y) / .5, 0, 1)) * (y < -.20))
        return b
    for sens, k in ((1, 1.0), (-1, .62)):
        yy = (Y - y0 - .015) * sens
        xx = X + (0 if sens > 0 else (.055 * np.sin(Y * 34) + .03 * np.sin(Y * 71 + 1)) * np.clip((-Y + y0) * 2.2, .15, 1))
        u, w = xx / .74, yy / .74 - .62
        b = femme(u, w)
        P = [np.array(q_) for q_ in ((-.05, .44), (-.30, .43), (-.52, .30), (-.80, .36))]
        t = np.clip((-.04 - u) / .78, 0, 1)
        for off, larg in ((.0, .062), (-.13, .045)):                               # l'echarpe
            ax = .42 + off * t - .10 * np.sin(t * 5.2 + off * 9) * t
            b = np.maximum(b, sstep(.010, -.010, np.abs(w - ax) - larg * (1.05 - .85 * t ** 3)) * (u < .02) * (u > -.82))
        ax = np.interp(u, [.10, .26, .40, .58, .80], [.26, .08, -.02, .04, .26])     # le bras et la lame courbe
        lw = np.interp(u, [.10, .26, .38, .40, .60, .80], [.050, .040, .034, .018, .030, .001])
        b = np.maximum(b, sstep(.008, -.008, np.abs(w - ax) - lw) * (u > .08) * (u < .80))
        b = np.clip(b, 0, 1) * (yy > 0)
        if sens < 0:
            T.couvre(np.ones((S, S, 1)) * np.array((.060, .014, .030)), b * k * np.clip(1.15 + (Y - y0) * 1.1, 0, 1))
        else:
            T.couvre(np.ones((S, S, 1)) * np.array((.022, .008, .016)), b)
            e = np.clip(b - np.roll(np.roll(b, 4, 1), -3, 0), 0, 1)
            T.ajoute(e * .9, (2.4, 1.1, .30))
            for s in (1, -1):
                g = np.hypot((u - s * .036) / 1.6, w - .575)
                T.ajoute(np.exp(-(g / .013) ** 2) * 1.6, (2.8, 1.9, .7))
    for i in range(7):                                                             # rides de chaleur sur le miroir
        y_ = y0 - .06 - .10 * i
        k_, _, _ = trait([(-.62 + .05 * i, y_), (0, y_ + .012 * (-1) ** i), (.62 - .05 * i, y_)], [.002, .012, .002], 30)
        T.ajoute(np.clip(k_, 0, 1) * (.95 - .10 * i), (2.0, 1.0, .30))
    anneau(T, (0, y0), .78, .030, SAFRAN, .17, 1.3, 3, .4)
    etincelles(T, 40, (0, y0), .95, R_, 5, 80, .7, .005, .06, 2.2, .1)
    fini(T, "p51_P")


def a0():
    """Eventail de lames : cinq dagues de verre partent en cone."""
    matieres_()
    o = []
    for i in range(5):
        L = dague(58 - 4 * abs(i - 2), 6.8)
        pose(L, (0, 0, 0), (0, 0, 90), 1.0)
        pose(L, (0, -1.2 * i, 0), (0, -52 + 26 * i, 0), 1.0)
        o += L
    pose(o, (0, 0, -32), (0, 0, 0), 1.0)
    vue(56, 32, 4, 0, (0, 0, 2))
    lum(3.0, (.20, .70, .80), (1, .70, .25))
    im = photo(o)
    T = Toile()
    c = np.array((0, -.62))
    fond(T, (.003, .014, .018), (.010, .052, .060), (.06, .34, .36), tuple(c), 1.5, 1.2, 6, "rayons")
    rayons(T, c, (.9, .9, .45), 1.0, 4, 5, 1.6)
    for i in range(5):
        b = 90 - (-52 + 26 * i)
        k_, t_, _ = trait([c + rot2(b) * .30, c + rot2(b) * 1.75], [.10, .19], 2)
        T.ajoute(np.clip(k_, 0, 1) ** 1.6 * (1 - t_) * .85, (1.4, .85, .25))
    halo(T, c, .75, (1.2, .70, .16), .8, 1.7)
    sujet(T, im, (.6, 1.8, 2.0), (3.0, 1.9, .8), 1.35, .95, 1.35)
    arc(T, tuple(c), 1.50, 38, 142, .10, R_, 1.0, 0, 5, .9, 1.4, .8)
    etincelles(T, 44, tuple(c), 1.7, R_, 5, 90, .55, .0065, .09, 2.5, .3)
    fini(T, "p51_0")


def a1():
    """Tempete de sable : la fiole se brise, une colonne de sable monte et avale le ciel."""
    matieres_()
    mk("sable_c", (.560, .340, .160), .9, 0.0, lo=.5, hi=1.5, edge=1.2, scale=.12, ao=6, bump=.2, cavity=.9, genre=None)
    f = C_.fiole((0, 0, 0), (.35, 0, 1), (0, -1, 0), 38, 9.5, "verre_d")
    pose(f, (-1, -14, -33), (0, 10, 0), 1.0)
    g = np.random.default_rng(3)
    k = []
    for i in range(13):
        b = g.uniform(0, TAU_)
        r = g.uniform(16, 44)
        k.append(C_.cristal_((math.cos(b) * r, -14 + 6 * math.sin(b), -34 + g.uniform(-9, 22)), (math.cos(b), -.3, g.uniform(-.2, 1.2)), g.uniform(5, 10), g.uniform(1.4, 2.6), "verre_f", 5, i))
    vue(56, 32, 4, 0)
    lum(2.8)
    im = photo(f + k)
    T = Toile()
    fond(T, (.040, .030, .024), (.150, .110, .080), (.62, .46, .30), (0, .3), 1.0, 1.1, 8, "spirale")
    r = np.random.default_rng(5)
    axe = lambda y: .16 * np.sin(y * 2.6 + .6) * (y + .9)                          # la trombe
    larg = lambda y: .10 + .30 * np.clip((y + .75) / 1.75, 0, 1.2) ** 1.35 * 1.6
    m = np.clip(1.25 - (np.abs(X - axe(Y)) / larg(Y)) ** 2.4, 0, 1) * sstep(-.86, -.62, Y)
    fumee(T, m.astype(np.float32), (.34, .190, .090), (1.10, .78, .46), 4, 1.5, op=1.0, contraste=.8)
    for i in range(17):                                                            # bandes de sable qui tournent
        y = -.66 + 1.72 * (i + r.uniform(-.3, .3)) / 17
        a, w = axe(y), larg(y) * r.uniform(.90, 1.18)
        a0_ = r.uniform(150, 215)
        arc(T, (a, y), w, a0_, a0_ + r.uniform(130, 215), .040 + .055 * (y + .8), [(0, (.10, .045, .015)), (.25, (.42, .23, .09)), (.55, (1.05, .68, .34)), (.82, (1.7, 1.25, .75)), (1, (2.3, 1.9, 1.3))], .26, 6, i, 1.0, 1.0, .85)
    m2 = np.zeros((S, S), np.float32)
    for i in range(14):
        c = (r.uniform(-1, 1), -.86 + r.uniform(-.12, .10))
        m2 = np.maximum(m2, np.exp(-(np.hypot((X - c[0]) / 1.5, Y - c[1]) / r.uniform(.12, .24)) ** 2.4))
    fumee(T, m2, (.30, .165, .075), (1.05, .72, .42), 9, 1.7, op=1.0, contraste=.7)
    halo(T, (axe(.35), .35), .42, (1.3, .72, .20), .45, 1.8)
    sujet(T, im, (2.6, 1.6, .7), (3.0, 2.2, 1.1), 1.35, .9, 1.35)
    halo(T, (-.02, -.55), .30, (1.8, .85, .14), .60, 1.7)
    etincelles(T, 60, (axe(.2), .1), 1.1, [(0, (.10, .045, .015)), (.25, (.42, .23, .09)), (.55, (1.0, .66, .34)), (.82, (1.7, 1.25, .75)), (1, (2.3, 1.9, 1.3))], 6, 15, .6, .006, .10, 2.0, .2)
    fini(T, "p51_1")


def a2():
    """Salto : le sabre tourne dans la nuit, elle recule d'un bond ; la fleche dit qu'on peut revenir."""
    matieres_()
    o = C_.lame_mirage()
    pose(o, (0, 0, -44), (0, 0, -90), 1.0)
    pose(o, (0, 0, 0), (0, 128, 0), .80)
    vue(56, 32, 6, -8)
    lum(3.0, (.25, .40, 1), (1, .75, .35))
    im = photo(o)
    T = Toile()
    fond(T, (.004, .006, .030), (.016, .024, .100), (.10, .16, .62), (.1, .1), 1.5, .95, 9, "spirale")
    halo(T, (0, 0), .85, (.18, .26, 1.1), .8, 1.8)
    B_ = [(0, (.004, .006, .030)), (.25, (.03, .06, .42)), (.55, (.24, .42, 1.5)), (.82, (1.0, 1.3, 2.4)), (1, (2.3, 2.6, 3.0))]
    for R, w, k, a in ((.90, .30, .95, 0), (.62, .20, .75, 25)):                      # le cercle du tournoiement
        arc(T, (0, 0), R, 205 + a, 25 + a, w, B_, 1.0, 0, 4, k, 1.2, .85)
        arc(T, (0, 0), R, 25 + a, -155 + a, w, R_, 1.0, 0, 6, k, 1.2, .85)
    sujet(T, im, (.7, 1.0, 3.0), (3.0, 2.0, .9), 1.4, .95, 1.35)
    fleche(T, (0, 0), .90, 150, 62, .16, R_, 1.2, 5, .17)
    etincelles(T, 46, (0, 0), 1.1, R_, 8, None, .5, .006, .07, 2.4, .45)
    fini(T, "p51_2")


def a3():
    """Execution : une ombre barree deux fois ; un bout d echarpe safran sort deja du cadre."""
    T = Toile()
    fond(T, (.028, .003, .006), (.110, .010, .014), (.85, .075, .040), (0, .1), 1.6, 1.0, 5, "rayons")
    halo(T, (0, .15), .80, (1.6, .30, .10), .9, 1.7)
    b = silhouette(-.03, -.10, 1.22, .7)
    u = (Y - .12) - (X + .05) * 1.0                                               # le buste est tranche, le haut glisse
    haut = u > 0
    T.couvre(np.ones((S, S, 1)) * np.array((.020, .006, .012)), np.where(haut, np.roll(np.roll(b, 12, 0), -10, 1), b))
    e = np.clip(b - np.roll(np.roll(b, -5, 1), -4, 0), 0, 1)
    T.ajoute(e * .8, (2.4, .50, .20))
    for P, w, pal, k in (([(-1.05, .92), (-.30, .30), (.34, -.26), (1.02, -.86)], [.004, .060, .110, .03], SANG, 1.0), ([(1.02, .98), (.40, .42), (-.28, -.22), (-1.0, -.90)], [.03, .125, .080, .004], R_, 1.1)):
        q, t_, c_ = trait(P, w, 26)
        i_ = np.clip(q, 0, 1) ** .7
        T.ajoute(I.flou(i_.astype(np.float32), 18) * .8, pal[2][1])
        T.couvre(np.asarray(I.rampe(np.clip(i_ * (1 + .4 * bruit(X * 9, Y * 9, 3, 4)), 0, 1), pal)) * k, sstep(0, .22, q))
    halo(T, (.02, .04), .30, (2.6, 1.7, .8), 1.0, 1.6)
    halo(T, (.02, .04), .10, (3, 3, 2.6), 1.5, 1.6)
    for P in ([(.62, -.98), (.80, -.66), (.70, -.40), (1.02, -.30)], [(.80, -.98), (.96, -.72), (.90, -.52), (1.08, -.42)]):      # l echarpe qui sort du cadre : elle est deja passee
        q, t_, _ = trait(P, [.10, .085, .03, .004], 26)
        T.couvre(np.asarray(I.rampe(np.clip(np.clip(q, 0, 1) * .62, 0, 1), R_)), sstep(0, .18, q))
    etincelles(T, 60, (.02, .04), 1.1, R_, 7, None, .5, .0065, .09, 2.6, .12)
    fini(T, "p51_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 51)
