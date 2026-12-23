"""Les cinq icones de sorts de Viperine (256 x 256), dans la peinture de icones.py.

P Demangeaison   0 Vapeur   1 Flaque   2 Purge   3 Trainee toxique
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_viperine:P 0 1 2 3'   puis   'sorts_viperine:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_viperine as C_
from sorts_lot40 import *
from sorts_lot40 import TAU_, H, M, PI, S, X, Y

VERT = (.45, 1.0, .05)
VP = [(0, (.004, .018, .001)), (.25, (.050, .240, .004)), (.55, (.42, 1.10, .035)), (.82, (1.30, 2.1, .45)), (1, (2.4, 2.9, 1.6))]
PALE = [(0, (.010, .040, .038)), (.25, (.075, .230, .195)), (.55, (.42, .85, .68)), (.82, (1.2, 1.75, 1.40)), (1, (2.3, 2.7, 2.3))]


def plein(T, c, m):
    T.couvre(np.ones((S, S, 1)) * np.array(c, np.float32), m)


def dedans(P, d=.008):
    from lot55 import poly2
    return sstep(d, -d, poly2(X, Y, P))


def bulle(T, c, r, k=1.0):
    """Bulle ronde : bord vif, creux sombre, un reflet."""
    q = np.hypot(X - c[0], Y - c[1]) / r
    T.couvre(np.asarray(I.rampe(np.clip(.30 + .55 * q ** 3, 0, 1), VP)) * k, sstep(1.06, .94, q) * .92)
    T.ajoute(sstep(1.1, .5, np.hypot((X - c[0] + r * .36) / (r * .26), (Y - c[1] - r * .40) / (r * .20))) * 1.8 * k, (1.2, 1.5, .8))


def p():
    """Demangeaison : une goutte pend a l'aiguille ; il y a une tete de mort dedans."""
    T = Toile()
    fond(T, (.022, .004, .036), (.080, .016, .120), (.34, .070, .46), (0, -.15), 1.4, 1.1, 5, "spirale")
    for s, col in ((1, (1.25, 1.30, 1.45)), (-1, (.36, .38, .50))):                # l'aiguille, taillee en biseau
        P = [(0, 1.1), (s * .135, 1.1), (s * .118, .74), (0, .47)]
        m = dedans(P, .006)
        T.couvre((np.array(col, np.float32) * (1 + .25 * bruit(X * 26, Y * 2, 3, 3))[..., None]), m)
    q, _, _ = trait([(0, 1.1), (0, .56)], [.030, .012], 3)
    T.couvre(np.asarray(I.rampe(np.clip(np.clip(q, 0, 1) * .8 + .2, 0, 1), VP)) * 1.2, sstep(0, .2, q))
    halo(T, (0, -.22), .78, (.42, 1.2, .05), .95, 1.8)
    c, R = np.array((0, -.28)), .50
    y = Y - c[1]
    l = np.where(y < 0, R * np.sqrt(np.clip(1 - (y / R) ** 2, 0, 1)), R * np.clip(1 - y / .80, 0, 1) ** 1.25 * (1 + .75 * np.clip(y / .80, 0, 1)))
    d = np.abs(X) / np.maximum(l, .003)
    m = sstep(1.03, .97, d) * (y > -R) * (y < .80)
    prof = np.hypot(X / R, (y + .02) / (R * 1.1))
    T.couvre(np.asarray(I.rampe(np.clip(.92 - .52 * np.clip(prof, 0, 1.2) ** 2.2 + .10 * bruit(X * 4, Y * 4, 4, 6) + .12 * sstep(.86, 1.0, d) + .16 * sstep(-.20, -.5, y), 0, 1), VP)), m)
    N = (.012, .050, .010)                                                         # le crane, en creux
    cr = np.maximum(sstep(1.04, .96, np.hypot(X / .245, (y - .035) / .225)), dedans([(-.135, -.61), (.135, -.61), (.160, -.41), (-.160, -.41)], .012))
    T.couvre(np.asarray(I.rampe(np.clip(.98 - .8 * np.hypot(X + .06, y - .10), 0, 1), VP)) * 1.05, cr * m)
    e = np.clip(I.flou(cr.astype(np.float32), 5) - cr, 0, 1)
    plein(T, N, np.clip(e * 1.6, 0, .85) * m)
    for s in (1, -1):
        plein(T, N, sstep(1.1, .9, np.hypot((X - s * .108) / .075, (y - .015 + s * X * .15) / .078)))
    plein(T, N, dedans([(0, -.330), (.042, -.415), (-.042, -.415)]))
    for x in (-.066, 0, .066):
        plein(T, N, dedans([(x - .013, -.50), (x + .013, -.50), (x + .013, -.62), (x - .013, -.62)]))
    T.ajoute(sstep(1.1, .3, np.hypot((X + .27) / .055, (y - .12 - X * .6) / .17)) * 1.7 * m, (1.5, 2.0, 1.2))
    for i in range(6):                                                             # six doses
        a = 200 + 28 * i
        c_ = np.array((0, -.28)) + rot2(a) * .80 * (1, .82)
        bulle(T, c_, .062, 1.0)
    fini(T, "p57_P")


def a0():
    """Vapeur : il ne reste d'elle que deux verres de lunettes dans la buee."""
    T = Toile()
    fond(T, (.003, .020, .024), (.012, .066, .070), (.050, .26, .24), (0, .1), 1.4, 1.0, 8, (1,))
    m = np.zeros((S, S), np.float32)
    r = np.random.default_rng(4)
    for x, y, w in ((0, .26, .42), (-.12, .50, .30), (.16, .44, .30), (-.34, -.20, .40), (.34, -.20, .40), (0, -.10, .46), (-.58, -.52, .36), (.60, -.50, .34), (0, -.62, .50), (.44, .62, .20), (.66, .80, .16), (-.50, .72, .17)):
        m = np.maximum(m, np.exp(-(np.hypot(X - x, Y - y) / w) ** 2.6))
    fumee(T, m, (.055, .180, .160), (.95, 1.45, 1.20), 6, 1.35, op=1.0, contraste=1.0)
    for i in range(7):                                                             # filets qui s'en vont vers le haut
        x0 = -.75 + .25 * i
        P = [(x0, -.9), (x0 + .18 * (-1) ** i, -.3), (x0 * .8 - .16 * (-1) ** i, .30), (x0 * 1.1 + .14, .95)]
        q, t_, _ = trait(P, [.10, .085, .055, .002], 24)
        T.ajoute(np.clip(q, 0, 1) ** 1.5 * .34, (.45, 1.2, .85))
    q, _, _ = trait([(-.66, .26), (-.34, .235), (.34, .235), (.66, .26)], [.050, .060, .060, .050], 12)
    plein(T, (.020, .024, .022), sstep(0, .2, q) * .95)
    for s in (1, -1):
        c = (s * .285, .235)
        d = np.hypot(X - c[0], Y - c[1])
        a = np.arctan2(Y - c[1], X - c[0])
        T.assombrit(np.exp(-(d / .30) ** 3) * .62)
        T.couvre((np.array((1.05, .66, .17), np.float32) * (.55 + .75 * np.clip(np.cos(a - 2.2), 0, 1) + .22 * np.cos(a * 12))[..., None]), sstep(.250, .240, d))
        T.couvre(np.asarray(I.rampe(np.clip(1.02 - .50 * (d / .185) ** 2 + .14 * bruit(X * 5, Y * 5, 3, 2), 0, 1), VP)) * 1.15, sstep(.188, .178, d))
        T.ajoute(sstep(1.1, .4, np.hypot((X - c[0] + .07 + (Y - c[1]) * .4) / .030, (Y - c[1] - .06) / .075)) * 1.6, (1.6, 1.8, 1.4))
        halo(T, c, .34, (.55, 1.4, .10), .55, 1.8)
    q, _, _ = trait([(-.06, .25), (0, .275), (.06, .25)], [.030, .030, .030], 8)
    plein(T, (.85, .52, .13), sstep(0, .2, q))
    fini(T, "p57_0")


def a1():
    """Flaque : la fiole a casse sur le pave, et la flaque bout."""
    socle(VERT)
    C_.matieres_()
    mk("pave", (.170, .115, .085), .8, 0.0, lo=.45, hi=1.7, edge=1.9, scale=.10, ao=7, bump=.20, cavity=.95, genre=None)
    g = np.random.default_rng(12)
    L = []
    for i in range(-5, 6):                                                         # paves
        for j_ in range(-4, 7):
            x, y = i * 15.5 + (j_ % 2) * 7.7, j_ * 14.5
            L.append(bloc((x, y, -5.0 + g.uniform(-.9, .9)), (13.8, 12.8, 9), "pave", i * 13 + j_, (g.uniform(-3, 3), g.uniform(-3, 3), g.uniform(-4, 4)), 7, .7, 4))
    f = lathe([(0, 0), (12.5, 0), (15.5, 3.5), (15.8, 9.5), (11.2, 15.2), (5.8, 18), (4.9, 28), (6.6, 29.4), (6.6, 32), (4.6, 32.4), (3.6, 28)], 26, M["verre_v"])
    f = C_.net(f, 24)
    c = C_.net(lathe([(0, 31), (4.1, 31), (4.8, 39), (0, 39.4)], 12, M["cuir_v"]), 24)
    b = [f, c, C_.net(lathe([(5.1, 22.2), (6.3, 22.6), (6.3, 25), (5.1, 25.4)], 20, M["laiton_v"]), 24)]
    pose(b, (0, 0, 0), (0, 74, 0), 1.25)
    pose(b, (-20, 6, 13), (0, 0, 28), 1.0)
    for i in range(11):
        a = g.uniform(0, TAU_)
        r_ = g.uniform(14, 34)
        L.append(C_.cristal_((math.cos(a) * r_ - 14, math.sin(a) * r_ - 2, 1), (math.cos(a) * .6, math.sin(a) * .6, 1.0), g.uniform(5, 10), g.uniform(1.6, 3.0), "verre_v", 5, i, .35))
    vue(98, 36, 50, 0, (0, 4, 0))
    lumiere((1, .88, .70), 2.7, (.4, 1, .1), 8, (.5, 1, .15), 6, (.11, .10, .08))
    imp, im = photo(L), photo(b)
    T = Toile()
    T.couvre(np.ones((S, S, 1)) * np.array((.030, .020, .016)), np.ones((S, S)))
    sujet(T, imp, None, None, 1.10, .5, 1.5)
    w = np.hypot((X - .10) / .92, (Y + .20) / .62)                                 # la flaque
    a = np.arctan2((Y + .20) / .62, (X - .10) / .92)
    bord = .86 + .10 * np.sin(a * 3 + 1) + .07 * np.sin(a * 7 + 2) + .05 * np.sin(a * 13)
    m = sstep(1.02, .97, w / bord)
    T.assombrit(np.exp(-np.clip(w / bord - 1, 0, 9) * 9) * .6 * (1 - m))
    i_ = .52 + .34 * sstep(.80, .99, w / bord) - .16 * w + .26 * bruit(X * 3 + 2, Y * 6, 4, 9)
    T.couvre(np.asarray(I.rampe(np.clip(i_, 0, 1), VP)), m * .97)
    T.ajoute(sstep(.62, .80, bruit(X * 2.2, Y * 7, 3, 21) * .5 + .5) * m * .9, (.95, 1.6, .5))
    r = np.random.default_rng(3)
    for i in range(15):
        a_, q = r.uniform(0, 360), r.uniform(.1, .72)
        bulle(T, np.array((.10, -.20)) + rot2(a_) * q * (.92, .62), r.uniform(.030, .095), 1.05)
    sujet(T, im, (.9, 2.2, .3), (.9, 2.2, .3), 1.45, .9, 1.4)
    halo(T, (.1, -.2), .8, (.40, 1.1, .05), .45, 1.9)
    for x, h, w_ in ((.36, .74, .05), (.62, .52, .04), (.12, .56, .035)):          # fumets
        P = [(x, -.05), (x + .07, .18), (x - .05, .36), (x + .06, h)]
        q, t_, _ = trait(P, [w_, w_ * .9, w_ * .7, .002], 22)
        T.ajoute(np.clip(q, 0, 1) ** 1.3 * .55 * (1 - t_ * .7), (.55, 1.4, .15))
    fini(T, "p57_1")


def a2():
    """Purge : la seringue s'enfonce, et tout le venin eclate d'un coup."""
    socle(VERT)
    C_.matieres_()
    L = C_.seringue()
    pose(L, (0, 0, -52), (0, 0, 64), 1.0)
    pose(L, (0, 0, 0), (0, 218, 0), .80)
    pose(L, (15, 0, 15), (0, 0, 0), 1.0)
    vue(66, 34, 0, 0)
    lumiere((1, .94, .80), 3.0, (.4, 1, .1), 8, (1, .85, .3), 8, (.10, .13, .09))
    im = photo(L)
    T = Toile()
    c = np.array((-.40, -.40))
    fond(T, (.050, .003, .016), (.210, .012, .060), (1.05, .10, .26), tuple(c), 1.7, 1.2, 4, "rayons")
    rayons(T, c, (1.5, .42, .30), 1.1, 7, 6, 1.7)
    for R, w, k in ((.98, .10, .9), (.60, .13, 1.2)):
        anneau(T, c, R, w, VERT, 1.0, k, 3, .3)
    halo(T, c, .50, (1.5, 2.2, .35), 1.2, 1.6)
    r = np.random.default_rng(6)
    for i in range(12):                                                            # les doses qui sautent
        a = i * 30 + r.uniform(-9, 9)
        R = r.uniform(.42, .92)
        p_ = c + rot2(a) * R
        q, t_, _ = trait([c + rot2(a) * R * .45, p_], [.004, .055], 2)
        T.couvre(np.asarray(I.rampe(np.clip(np.clip(q, 0, 1) * .8 + .15, 0, 1), VP)), sstep(0, .25, q) * .9)
        bulle(T, p_, r.uniform(.05, .10), 1.15)
    sujet(T, im, (1.2, 2.6, .3), (2.4, 2.4, .6), 1.40, 1.0, 1.4)
    halo(T, c, .16, (2.4, 3.0, 1.6), 1.6, 1.5)
    etincelles(T, 40, tuple(c), 1.3, VP, 5, None, .5, .010, .06, 2.4, .3)
    fini(T, "p57_2")


def a3():
    """Trainee toxique : elle court, et derriere elle le nuage a pris une tete."""
    T = Toile()
    fond(T, (.060, .012, .003), (.260, .062, .010), (1.25, .46, .05), (.45, -.05), 1.4, 1.0, 10, (180,))
    halo(T, (.45, -.15), .75, (1.6, .72, .09), 1.0, 1.7)
    r = np.random.default_rng(9)
    m = np.zeros((S, S), np.float32)
    for x, y, w in ((-.36, .22, .52), (-.76, .48, .36), (-.80, -.10, .42), (-.30, .66, .30), (.04, .46, .30), (-.42, -.44, .32), (-.95, -.50, .34), (-.05, -.10, .30), (.12, -.52, .20)):
        m = np.maximum(m, np.exp(-(np.hypot(X - x, Y - y) / w) ** 2.8))
    fumee(T, m, (.030, .110, .008), (.60, 1.25, .070), 3, 1.5, op=1.0, contraste=1.05)
    c = np.array((-.36, .22))                                                       # la tete de mort dans le nuage
    for s in (1, -1):
        q = np.hypot((X - c[0] - s * .195) / .125, (Y - c[1] - .05 + s * (X - c[0]) * .30) / .135) + .22 * bruit(X * 5, Y * 5, 3, 7 + s)
        plein(T, (.010, .028, .006), sstep(1.12, .72, q) * .93)
        halo(T, c + (s * .185, .045), .062, (1.9, 2.6, .5), 1.5, 1.7)
    plein(T, (.010, .028, .006), sstep(1.15, .75, np.hypot((X - c[0]) / .055, (Y - c[1] + .13) / .075)) * .9)
    q, _, k_ = trait([(c[0] - .24, c[1] - .29), (c[0], c[1] - .35), (c[0] + .24, c[1] - .27)], [.035, .085, .035], 14)
    plein(T, (.010, .028, .006), sstep(0, .35, q) * .92)
    for i in range(4):
        x = c[0] - .135 + .09 * i
        plein(T, (.34, .80, .06), dedans([(x - .024, c[1] - .24), (x + .024, c[1] - .24), (x + .010, c[1] - .325), (x - .010, c[1] - .325)], .012))
    J = dict(hanche=(.02, .46), cou=(.18, .80), tete=(.25, .905), genou_a=(.25, .36), pied_a=(.26, .13), orteil_a=(.35, .10), genou_b=(-.10, .28), pied_b=(-.33, .30), orteil_b=(-.37, .20), coude_a=(.36, .66), main_a=(.44, .82), coude_b=(-.02, .62), main_b=(-.15, .52))
    f, P = figure(J, (.38, -.88), 1.34, 1.16)
    for K, w in (([P["cou"] + (0, -.05), P["hanche"] + (-.16, .04), P["hanche"] + (-.42, -.10)], [.09, .15, .01]), ([P["cou"] + (-.10, -.10), P["cou"] + (-.17, -.28)], [.115, .125])):      # manteau et reservoir
        q, _, _ = trait(K, w, 18)
        f = np.maximum(f, sstep(0, .2, q))
    T.assombrit(np.clip(I.flou(f.astype(np.float32), 6) - f, 0, 1) * .5)
    peint(T, f, (.012, .012, .014), (.8, 2.2, .12), (2.4, 1.3, .25), .55)
    q = np.hypot(X - P["cou"][0] + .135, Y - P["cou"][1] + .20)
    bulle(T, P["cou"] + (-.135, -.19), .085, 1.2)
    q, _, _ = trait([(-.2, -.86), (.3, -.90), (1.05, -.88)], [.05, .035, .01], 8)
    T.ajoute(np.clip(q, 0, 1) * .5, (.6, 1.3, .10))
    etincelles(T, 34, (-.4, .1), 1.2, VP, 6, 180, .5, .009, .05, 2.2, .3)
    fini(T, "p57_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 57)
