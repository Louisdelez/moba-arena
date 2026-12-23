"""Les cinq icones de sorts de Dorian (256 x 256), dans la peinture de icones.py.

P Trac   0 Replique   1 Trou du souffleur   2 Cauchemar   3 Noir salle
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_dorian:P 0 1 2 3'   puis   'sorts_dorian:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_dorian as C_
from sorts_lot40 import *
from sorts_lot40 import TAU_, H, M, PI, S, X, Y

BLEU = (.25, .55, 1.0)
BP = [(0, (.003, .008, .040)), (.25, (.020, .080, .42)), (.55, (.16, .52, 1.5)), (.82, (.95, 1.55, 2.4)), (1, (2.2, 2.6, 3.0))]
OP = [(0, (.030, .012, .002)), (.25, (.30, .130, .014)), (.55, (1.0, .56, .080)), (.82, (1.9, 1.35, .42)), (1, (2.8, 2.5, 1.6))]


def plein(T, c, m):
    T.couvre(np.ones((S, S, 1)) * np.array(c, np.float32), m)


def dedans(P, d=.008):
    from lot55 import poly2
    return sstep(d, -d, poly2(X, Y, P))


def couronne_2d(c, s, tour=0.0):
    """Masque et ombre d'une couronne de carton a cinq pointes, une pliee."""
    a = math.radians(tour)
    x, y = (X - c[0]) / s, (Y - c[1]) / s
    x, y = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
    P = [(-1.0, 0), (-1.10, .92), (-.66, .40), (-.50, 1.16), (-.18, .46), (0, 1.36), (.20, .46), (.52, 1.10), (.66, .42), (.86, .62), (1.24, .46), (1.0, 0), (.5, -.16), (0, -.21), (-.5, -.16)]
    from lot55 import poly2
    d = poly2(x, y, P)
    return sstep(.02, -.02, d), x, y, d


def p():
    """Trac : seul dans le rond de lumiere ; le cercle bleu part de ses pieds."""
    T = Toile()
    fond(T, (.006, .005, .018), (.024, .018, .055), (.090, .070, .22), (0, .2), 1.3, 1.0, 6, (0,))
    t = np.clip((1.05 - Y) / 1.65, 0, 1)
    l = .10 + .56 * t
    q = np.clip(1 - np.abs(X - .10 * (1 - t)) / l, 0, 1)
    T.ajoute(q ** .55 * (.95 - .45 * t) * (Y > -.62) * (.85 + .3 * bruit(X * 3, Y * 2, 3, 3)), (1.25, 1.0, .58))      # le projecteur
    so = np.hypot(X / .74, (Y + .56) / .26)
    T.couvre((np.array((1.7, 1.38, .82), np.float32) * (1.05 - .45 * so + .10 * np.sin(X * 40 / (1.6 + Y)))[..., None]), sstep(1.03, .95, so))
    for R, w, k in ((.98, .20, 1.2), (.62, .10, .8)):                              # le cercle
        for a0_, a1_ in ((200, 20), (20, -160)):
            arc(T, (0, -.56), R, a0_, a1_, w, BP, .36, 0, 4, k, 1.2, .9)
    J = dict(hanche=(0, .47), cou=(.0, .80), tete=(.0, .905), genou_a=(.07, .25), pied_a=(.085, .03), orteil_a=(.13, .0), genou_b=(-.08, .25), pied_b=(-.10, .03), orteil_b=(-.15, .0), coude_a=(.20, .68), main_a=(.30, .83), coude_b=(-.19, .62), main_b=(-.26, .46))
    f, P = figure(J, (0, -.58), 1.20, 1.18)
    for K, w in (([P["cou"] + (.02, -.05), P["hanche"] + (.02, 0), P["hanche"] + (.10, -.34)], [.10, .13, .20]), ([P["cou"] + (0, -.02), P["cou"] + (.17, .09)], [.05, .012]), ([P["cou"] + (0, -.02), P["cou"] + (-.17, .09)], [.05, .012])):
        q, _, _ = trait(K, w, 16)
        f = np.maximum(f, sstep(0, .2, q))
    m, _, _, _ = couronne_2d(P["tete"] + (0, .055), .082)
    q, _, _ = trait([P["main_a"], P["main_a"] + (.20, .50)], [.022, .003], 3)
    f = np.maximum(np.maximum(f, m), sstep(0, .2, q))
    peint(T, f, (.012, .014, .035), (2.6, 2.2, 1.3), (.5, 1.3, 3.0), .95)
    for a0_, a1_ in ((-20, -160),):
        arc(T, (0, -.56), .98, 340, 200, .20, BP, .36, 0, 7, .9, 1.2, .9)
    etincelles(T, 34, (0, -.5), 1.1, BP, 5, 90, .7, .008, .05, 2.3, .5)
    fini(T, "p58_P")


def a0():
    """Replique : la lame part, et la phrase reste ecrite derriere elle."""
    socle(BLEU)
    C_.matieres_()
    mk("carton_o", (.620, .400, .095), .40, .55, lo=.5, hi=1.7, edge=1.9, scale=.05, ao=6, bump=.08, cavity=.9, genre=None)
    mk("carton_b", (.290, .200, .115), .8, 0.0, lo=.5, hi=1.7, edge=1.6, scale=.05, ao=6, bump=.08, cavity=.9, genre=None)
    mk("papier", (.62, .58, .46), .8, 0.0, lo=.6, hi=1.3, edge=1.2, scale=.05, ao=5, bump=.05, cavity=.8, genre=None)
    mk("fil", (.5, .5, .5), .8, 0.0, lo=.6, hi=1.3, edge=1.2, scale=.05, ao=5, bump=.05, cavity=.8, genre=None)
    L = C_.epee_noire()
    pose(L, (0, 0, -56), (0, 0, 70), 1.0)
    pose(L, (0, 0, 0), (0, 52, 0), .86)
    pose(L, (4, 0, 2), (0, 0, 0), 1.0)
    vue(62, 32, 4, 0)
    lumiere((.90, .95, 1), 3.0, (.2, .5, 1), 10, (.4, .75, 1), 10, (.09, .12, .20))
    im = photo(L)
    T = Toile()
    fond(T, (.050, .016, .003), (.220, .075, .010), (1.10, .48, .06), (.4, .3), 1.5, 1.1, 5, (38,))
    b_ = I.flou(sstep(.62, .10, np.abs(-X * .616 + Y * .788)).astype(np.float32), 8)      # la nuit que la lame traine avec elle
    T.couvre(np.ones((S, S, 1)) * np.array((.004, .014, .060), np.float32), b_ * .93)
    d = np.array((math.cos(math.radians(38)), math.sin(math.radians(38))))
    n = np.array((-d[1], d[0]))
    for o_, w, k in ((0, .30, 1.0), (.26, .10, .8), (-.24, .13, .8), (.46, .05, .6), (-.46, .05, .6)):
        P = [d * -1.7 + n * o_ * 1.5, d * -.7 + n * (o_ * 1.25 + .05), d * .15 + n * o_, d * 1.05 + n * o_ * .15]
        q, t_, _ = trait(P, [w * 1.3, w, w * .7, .004], 22)
        i_ = np.clip(q, 0, 1) ** .8 * (.55 + .6 * bruit((X * d[0] + Y * d[1]) * 2, (X * n[0] + Y * n[1]) * 12, 3, 4))
        T.ajoute(I.rampe(np.clip(i_, 0, 1), BP) * k * .55 * np.clip(1.2 - t_ * .5, 0, 1)[..., None])
    sujet(T, im, (.5, 1.3, 2.8), (2.4, 1.6, .6), 1.45, 1.0, 1.45)
    halo(T, d * .92, .20, (1.6, 2.1, 3.0), 1.3, 1.5)
    etincelles(T, 44, tuple(d * .5), 1.2, BP, 5, 218, .3, .007, .12, 2.5, .2)
    fini(T, "p58_0")


def a1():
    """Trou du souffleur : le rideau rouge se ferme, le sort s'ecrase dessus."""
    T = Toile()
    T.couvre(np.ones((S, S, 1)) * np.array((.012, .003, .006)), np.ones((S, S)))
    x = X + .055 * np.sin(Y * 2.1 + 1) + .11 * np.exp(-(np.hypot(X - .08, Y - .10) / .42) ** 2) * np.sign(X - .08) * -1 * np.clip(np.abs(X - .08) / .2, 0, 1)
    ph = x * 15.5 + .7 * np.sin(x * 5 + 1)
    pl = .5 + .5 * np.sin(ph)
    i_ = .16 + .62 * pl ** 1.25 + .10 * bruit(X * 3, Y * 8, 4, 3) - .16 * sstep(-.3, -1, Y)
    T.couvre(np.asarray(I.rampe(np.clip(i_, 0, 1), [(0, (.020, .001, .004)), (.25, (.150, .006, .014)), (.55, (.62, .028, .040)), (.82, (1.35, .16, .12)), (1, (2.0, .75, .50))])), np.ones((S, S)))
    y0 = -.74 + .030 * np.sin(ph + .8)                                             # franges d'or
    T.couvre(np.asarray(I.rampe(np.clip(.42 + .40 * np.sin(X * 95) + .2 * pl, 0, 1), OP)), sstep(.012, -.012, Y - y0) * sstep(-.97, -.93, Y))
    T.couvre(np.asarray(I.rampe(np.clip(.65 + .25 * pl, 0, 1), OP)), sstep(.045, .030, np.abs(Y - y0 - .015)))
    q = np.interp(X, np.linspace(-1, 1, 9), [.70, .56, .52, .58, .72, .58, .52, .56, .70])      # lambrequin
    T.assombrit(np.clip(sstep(-.22, .02, Y - q) * .55, 0, 1))
    m = sstep(-.012, .012, Y - q)
    T.couvre(np.asarray(I.rampe(np.clip(.34 + .24 * np.sin(np.abs(((X * 2) % 1) - .5) * 26 + Y * 7), 0, 1), [(0, (.020, .001, .004)), (.3, (.20, .008, .018)), (.7, (.85, .050, .060)), (1, (1.6, .35, .25))])), m)
    T.couvre(np.asarray(I.rampe(np.full((S, S), .72), OP)), sstep(.040, .026, np.abs(Y - q)))
    c = np.array((.08, .02))                                                       # l'impact, arrete net
    halo(T, c, .52, (.30, .75, 2.4), 1.2, 1.7)
    for R, w, k in ((.44, .055, 1.3), (.64, .030, .9)):
        anneau(T, c, R, w, BLEU, 1.0, k, 4, .4)
    r = np.random.default_rng(2)
    for i in range(12):
        a = 30 * i + r.uniform(-8, 8)
        q_, t_, _ = trait([c, c + rot2(a) * r.uniform(.22, .46)], [.060, .002], 2)
        T.couvre(np.asarray(I.rampe(np.clip(np.clip(q_, 0, 1) * .8 + .3, 0, 1), BP)), sstep(0, .25, q_))
    halo(T, c, .14, (2.2, 2.6, 3.0), 1.7, 1.5)
    etincelles(T, 44, tuple(c), .9, BP, 4, None, .5, .008, .08, 2.6, .35)
    fini(T, "p58_1")


def a2():
    """Cauchemar : le masque de la tragedie, fendu, tenu par ses fils."""
    T = Toile()
    fond(T, (.018, .004, .040), (.070, .022, .140), (.30, .090, .62), (0, .1), 1.4, 1.1, 12, "spirale")
    for x0, x1 in ((-.62, -.42), (.62, .42), (0, 0)):                               # les fils
        q, _, _ = trait([(x0 * 1.3, 1.1), (x1, .34)], [.010, .010], 2)
        T.couvre(np.ones((S, S, 1)) * np.array((1.1, .8, 1.7)), sstep(0, .5, q))
    y = Y + .02
    l = np.interp(y, [-.80, -.74, -.58, -.34, -.05, .25, .50, .66, .74], [.04, .20, .36, .50, .585, .60, .54, .38, .10])
    d = np.abs(X) - l
    m = sstep(.010, -.010, d) * (y > -.80) * (y < .74)
    T.assombrit(np.clip(flou(m.astype(np.float32), 12) * .9 - m, 0, 1))
    nz = np.exp(-(X / .075) ** 2) * sstep(-.18, -.02, y) * sstep(.42, .20, y)
    i_ = .80 - .42 * (np.hypot(X + .16, y - .20) / .8) ** 1.6 + .14 * nz * np.sign(-X + .01) + .10 * bruit(X * 6, Y * 6, 4, 5) - .22 * sstep(-.14, 0, d)
    PL = [(0, (.030, .026, .075)), (.3, (.20, .19, .36)), (.6, (.78, .78, .95)), (.85, (1.6, 1.6, 1.65)), (1, (2.4, 2.4, 2.4))]
    T.couvre(np.asarray(I.rampe(np.clip(i_, 0, 1), PL)), m)
    N = (.012, .006, .030)
    for s in (1, -1):                                                              # yeux qui tombent
        u, w = X * s - .255, y - .150
        e = np.maximum(np.abs(u) / .180, 0)
        haut, bas = .125 - .62 * u - .10 * e ** 2, -.095 - .42 * u + .06 * e ** 2
        mm = sstep(.012, -.012, w - haut) * sstep(-.012, .012, w - bas) * sstep(1.04, .97, e)
        plein(T, N, mm)
        halo(T, (s * .245, .150), .060, (.35, .95, 2.8), 1.7, 1.6)
        q, _, _ = trait([(s * .07, .40), (s * .26, .42), (s * .47, .24)], [.012, .040, .006], 14)
        plein(T, (.075, .055, .16), sstep(0, .3, q))
        for x_, y1, w_ in ((.225, -.44, .034), (.330, -.22, .024)):                # larmes noires
            q, _, _ = trait([(s * x_, .06), (s * (x_ + .012), (y1 + .06) / 2), (s * (x_ - .004), y1)], [w_ * .7, w_ * .6, w_], 10)
            plein(T, N, sstep(0, .2, q))
    q, _, _ = trait([(-.30, -.56), (-.17, -.365), (0, -.315), (.17, -.365), (.30, -.56)], [.010, .075, .095, .075, .010], 24)
    plein(T, N, sstep(0, .14, q))
    P = [(.30, .78), (.20, .56), (.30, .42), (.12, .24), (.20, .06), (.06, -.12), (.14, -.24)]
    q, _, _ = trait(P, [.034, .020, .022, .016, .018, .012, .002], 7)
    T.ajoute(I.flou(np.clip(q, 0, 1).astype(np.float32), 9) * .9 * m, (.25, .65, 2.4))
    T.couvre(np.asarray(I.rampe(np.clip(np.clip(q, 0, 1) * .5 + .5, 0, 1), BP)) * 1.2, sstep(0, .25, q) * m)
    fu = np.exp(-(np.hypot(X / 1.0, (Y + .98) / .34)) ** 2.4) + .7 * np.exp(-(np.hypot((X + .92) / .30, (Y + .3) / .6)) ** 2.4) + .7 * np.exp(-(np.hypot((X - .92) / .30, (Y + .3) / .6)) ** 2.4)
    fumee(T, np.clip(fu, 0, 1).astype(np.float32), (.030, .010, .070), (.42, .20, .90), 6, 1.6, op=.95, contraste=.9)
    fini(T, "p58_2")


def a3():
    """Noir salle : plus une lampe. Une couronne, deux yeux, et le rond noir qui se ferme."""
    T = Toile()
    T.couvre(np.ones((S, S, 1)) * np.array((.004, .005, .014)), np.ones((S, S)))
    d = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    q = np.exp(-((d - .90 - .02 * np.sin(a * 5)) / .085) ** 2)                      # le cercle qui se referme
    T.ajoute(I.rampe(np.clip(q * (.62 + .5 * bruit(np.cos(a) * 3, np.sin(a) * 3 + d * 3, 4, 4)), 0, 1), BP) * 1.2)
    k = np.clip(d - .86, 0, 1) * 4
    T.ajoute(np.clip(k, 0, 1) * (.5 + .5 * bruit(a * 5, d * 2, 3, 8)) * .8, (.05, .18, .75))
    m = np.exp(-(np.hypot(X / .60, (Y + .18) / .62)) ** 3)
    fumee(T, m.astype(np.float32), (.004, .006, .018), (.030, .060, .19), 5, 1.4, op=.9, contraste=.9)
    m, x, y, dd = couronne_2d((0, .16), .42, -6)
    T.assombrit(np.clip(I.flou(m.astype(np.float32), 14) - m, 0, 1))
    i_ = .50 + .20 * np.sin(x * 4.0 + 1.0) + .16 * bruit(X * 7, Y * 7, 4, 3) - .30 * sstep(.4, 1.0, x) + .28 * sstep(-.055, -.01, dd) * (x < .3)
    T.couvre(np.asarray(I.rampe(np.clip(i_, 0, 1), OP)), m)
    for yy in (.03, .27):
        T.couvre(np.asarray(I.rampe(np.full((S, S), .26), OP)), m * sstep(.032, .012, np.abs(y - yy + .14 * (1 - x * x) * 1.0 - .02)))
    q = np.abs(x) / .13 + np.abs(y - .52) / .20                                    # le saphir
    T.couvre(np.asarray(I.rampe(np.clip(1.1 - .6 * q + .2 * np.sign(x) * .5, 0, 1), BP)) * 1.1, sstep(1.05, .95, q))
    halo(T, (.02, .38), .16, (.25, .8, 2.6), .9, 1.6)
    for s in (1, -1):
        c = np.array((s * .225, -.20))
        u, w = (X - c[0]) * s, Y - c[1]
        u, w = u * .95 + w * .30, w * .95 - u * .30
        h = .085 * np.clip(1 - (u / .175) ** 2, 0, 1)
        q = np.abs(w + .02 * np.cos(u * 9)) / np.maximum(h, .002)
        halo(T, c, .26, (.12, .42, 1.7), 1.0, 1.7)
        T.couvre(np.asarray(I.rampe(np.clip(1.15 - .45 * q, 0, 1), BP)) * 1.25, sstep(1.1, .85, q) * (np.abs(u) < .175))
    etincelles(T, 20, (0, 0), 1.0, BP, 5, 90, .6, .007, .03, 1.8, .6)
    fini(T, "p58_3", vig=.35)


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 58)
