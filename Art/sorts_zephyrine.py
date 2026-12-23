"""Les cinq icones de sorts de Zephyrine (256 x 256), dans la peinture de icones.py.

P A quatre mains   0 Va !   1 Danse   2 Fil gardien   3 Tous les fils
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_zephyrine:P 0 1 2 3'   puis   'sorts_zephyrine:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_zephyrine as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

BLEU = (.35, .50, 1.0)
B_ = [(0, (.004, .006, .034)), (.25, (.030, .050, .34)), (.55, (.22, .40, 1.25)), (.82, (1.05, 1.35, 2.05)), (1, (2.4, 2.6, 3.0))]
A_ = [(0, (.014, .016, .026)), (.25, (.12, .14, .22)), (.55, (.62, .70, .95)), (.82, (1.55, 1.65, 1.90)), (1, (2.7, 2.8, 3.0))]


def matieres_():
    socle(BLEU)
    sys.modules["atelier"].MOTIFS.clear()
    for n, c, r in (("cuirb", (.075, .045, .046), .5), ("cuir", (.075, .045, .046), .5), ("roi", (.030, .075, .400), .4), ("nuit", (.020, .030, .098), .6), ("dentelle", (.66, .64, .64), .7)):
        if n not in M:
            mk(n, c, r, .0, lo=.45, hi=1.8, edge=1.4, scale=.06, ao=6, bump=.08, cavity=.9, genre=None)
    C_.matieres_()


def fond_(T, c=(0, 0), k=1.0, seed=3, genre="spirale", rose=0.0):
    a = np.array((.040, .065, .26)) * (1 - rose) + np.array((.22, .040, .10)) * rose
    fond(T, (.006, .007, .022), (.020, .026, .070), tuple(a), c, k, .85, seed, genre)


def lum(k=2.5):
    lumiere((1, .96, .90), k, (.30, .45, 1.0), 9, (.80, .86, 1.0), 7, (.085, .095, .150))


def fil_(T, P, w=.010, k=1.0, c=B_, n=20):
    """Un fil tendu : ame blanche, lueur bleue."""
    q, t, _ = trait(P, [w] * len(P), n)
    h = np.clip(q, 0, 1)
    T.ajoute(flou(h, 9) * .75 * k, c[2][1])
    T.couvre(np.array(c[4][1]) * .80 * k, sstep(.05, .5, q))


def etoile_2d(T, c, R, coul, k=1.0, br=4):
    a, d = np.arctan2(Y - c[1], X - c[0]), np.hypot(X - c[0], Y - c[1])
    b = np.abs((a * br / TAU_ + .5) % 1 - .5) * 2
    T.ajoute(np.clip(1 - d / (R * (.12 + .88 * (1 - b) ** 5)), 0, 1) ** .8 * k, coul)


def poupee(pose_, loc, r=(0, 0, 0), s=1.0, fils=False):
    L, G = C_.pantin(pose_, fils)
    pose(L, (0, 0, -30), (0, 0, 0), 1.0)
    pose(L, loc, r, s)
    return L


def p():
    """A quatre mains : la main de l'actrice, la main de bois ; elles frappent ensemble."""
    matieres_()
    o = []
    mk("gant", (.030, .070, .330), .42, .0, lo=.45, hi=1.8, edge=1.6, scale=.06, ao=6, bump=.05, cavity=.9, genre=None)
    for s, m1, m2 in ((1, "laquew", "roil"), (-1, "gant", "argent")):                  # deux avant-bras qui se croisent, la paume ouverte
        c = A3(s * 24, 0, -34)
        d = unit(A3(-s * .16, 0, 1))
        L = C_.main_bois(A3(0, 0, 0), (0, 0, 1), (0, -1, 0), 7.6, m1, s, .55)
        pose(L, (0, 0, 0), (0, math.degrees(math.atan2(d[0], d[2])), 0), 1.0)
        pose(L, tuple(c + d * 14), (0, 0, 0), 1.0)
        o += L
        o += [C_.bague_(c, [(0, -16), (9.5, -16), (8.0, 0), (6.2, 12), (6.0, 14), (0, 15)], m1 if s > 0 else "gant", 26, d, 24), C_.bague_(c + d * 5, [(6.0, -4), (10.2, -3.4), (11.4, 0), (10.2, 3.4), (6.0, 4)], m2, 28, d, 24)]
        if s > 0:
            o.append(H.blob(tuple(c + d * 14), (6.4, 6.4, 6.4), "argent", sub=3))
        else:
            a, w = np.meshgrid(np.linspace(0, TAU_, 73)[:-1], np.linspace(0, 1, 6))
            F_ = C_.cadre_(d, (0, -1, 0))
            R = 8 + 9 * w + 1.4 * w * np.sin(a * 11)
            P = c - d * 2 + (F_[0][None, None] * np.cos(a)[..., None] + F_[1][None, None] * np.sin(a)[..., None]) * R[..., None] - d[None, None] * (10 * w)[..., None]
            o.append(C_._coque(P, "dentelle", "argent", tuple(c), .6, .7, .2, .15, -.2, 72, 5, True, (0, 1, 0, 0), True, angle=26))
    vue(56, 32, 0, 0)
    lum(2.6)
    im = photo(o)
    T = Toile()
    fond_(T, (0, .25), 1.8, 4, "rayons")
    c = np.array((0, .42))
    halo(T, tuple(c), .80, (.30, .45, 1.25), .9, 1.8)
    rayons(T, tuple(c), (.8, 1.0, 2.0), 1.7, 6, 6, 1.0)
    for x in (-.86, -.66, -.44, .44, .66, .86):                                         # les fils montent hors du cadre
        fil_(T, [(x * .82, .28), (x * .95, .7), (x * 1.02, 1.1)], .008, .8)
    sujet(T, im, (1.0, 1.4, 2.6), (1.7, 1.8, 2.3), 1.35, .9, 1.35)
    halo(T, tuple(c), .30, (1.0, 1.3, 2.6), 1.0, 1.6)
    etoile_2d(T, c, .46, (2.6, 2.7, 3.0), 1.5)
    halo(T, tuple(c), .08, (3, 3, 3), 1.5, 1.6)
    etincelles(T, 48, tuple(c), 1.1, B_, 5, None, .5, .0070, .06, 2.4, .2)
    fini(T, "p39_P")


def a0():
    """Va ! : Pantin file tete la premiere, le fil derriere lui coupe tout ce qu'il croise."""
    matieres_()
    o = poupee("file", (9, 0, 3), (58, 0, 66), 1.50)
    vue(58, 32, 4, 0)
    lum(2.7)
    im = photo(o)
    T = Toile()
    fond_(T, (.3, .15), 1.7, 6, (17,))
    u = rot2(17)
    n = np.array((-u[1], u[0]))
    c = np.array((.12, .06))
    halo(T, tuple(c), .85, (.26, .40, 1.15), .9, 1.8)
    L = [([c + u * .30 + n * s * .05, c + n * s * .26, c - u * .55 + n * s * .33, c - u * 1.5 + n * s * .36], [.03, .10, .11, .01]) for s in (-1, -.5, .5, 1)]
    feu(T, L, B_, 5, .05, .85, 2.2, .3, .6, .80)
    a, b = np.array((-1.08, -.82)), c - u * .18                                          # le fil, tendu a rompre
    fil_(T, [a, (a + b) / 2, b], .016, 1.25)
    for q, w in ((.25, .20), (.52, .26), (.76, .18)):                                      # ce qu'il coupe
        m = a + (b - a) * q
        d = unit(np.append(b - a, 0))[:2]
        k = np.array((-d[1], d[0]))
        f, t, _ = trait([m - k * w - d * .04, m, m + k * w + d * .04], [.002, .020, .002], 10)
        T.ajoute(np.clip(f, 0, 1) ** .8 * 1.3, (1.9, 2.1, 2.9))
        halo(T, tuple(m), .13, (1.0, 1.3, 2.6), 1.0, 1.5)
        etincelles(T, 12, tuple(m), .40, B_, int(q * 90), 110, .7, .0065, .06, 2.4, .1)
    sujet(T, im, (1.1, 1.5, 2.7), (1.8, 1.9, 2.4), 1.4, .9, 1.35)
    etincelles(T, 40, tuple(c), 1.3, A_, 6, 197, .35, .0065, .09, 2.3, .2)
    fini(T, "p39_0")


def a1():
    """Danse : Pantin tourne sur une pointe, vu d'en haut, ses fils font une roue."""
    matieres_()
    o = poupee("danse", (0, 0, 1), (0, 0, -20), 1.42)
    vue(58, 32, 27, 0, (0, 0, 2))
    lum(2.6)
    im = photo(o)
    T = Toile()
    fond_(T, (0, 0), 1.8, 8)
    c = (0, -.10)
    halo(T, c, .95, (.24, .36, 1.05), .8, 2.0)
    for R, k, sd in ((.98, .8, 3), (.74, 1.0, 5)):
        anneau(T, c, R, .035, (.55, .70, 1.0), .62, k, sd, .4)
    for q, R, sd, P_ in ((195, .92, 4, B_), (15, .92, 6, B_), (105, .66, 8, A_), (285, .66, 9, A_)):       # la partie qui passe derriere
        arc(T, c, R, q, q + 125, .17, P_, .62, 0, sd, 1.0, 1.0, .85)
    sujet(T, im, (1.1, 1.5, 2.7), (1.8, 1.9, 2.4), 1.4, .9, 1.35)
    arc(T, c, .80, 205, 325, .13, B_, .62, 0, 11, 1.05, 1.0, .80)                          # et celle qui passe devant ses jambes
    for i in range(10):
        a = i * TAU_ / 10 + .2
        q = np.array((c[0] + math.cos(a) * .92, c[1] + math.sin(a) * .92 * .62))
        etoile_2d(T, q, .085 + .035 * (i % 3), (1.6, 1.9, 2.9), 1.1)
    etincelles(T, 60, c, 1.15, A_, 7, None, .5, .0070, .06, 2.4, .5)
    fini(T, "p39_1")


def a2():
    """Fil gardien : une bobine d'argent enroule son fil autour d'un coeur et le met a l'abri."""
    matieres_()
    gemme("coeur_b", (.10, .004, .020), (.95, .055, .150), (1.0, .55, .66), 1.4)
    mk("fil_m", (.42, .48, .66), .35, .4, lo=.4, hi=1.6, edge=1.6, scale=.06, ao=5, bump=.05, cavity=.9, genre=None)
    v = C_.Vol((-40, -26, -40), (40, 26, 40), .8)
    w = v.new()
    for s in (1, -1):
        w.add(C_.limb([(s * 10.5, 0, 9.5), (s * 8.0, 0, -2), (0, 0, -21)], [11.5, 11.0, 2.4]), 3)
    q = v.mesh(w.D, M["coeur_b"], 7000)
    o = [C_.tailler(q, 6.0, .55, 16, 3)]
    K = []
    g = np.random.default_rng(3)
    for i in range(8):                                                               # les tours de fil
        a = np.linspace(0, TAU_, 60)
        t = (i - 3.5) / 3.6
        R = 31 * math.sqrt(max(.05, 1 - (t * .86) ** 2))
        inc = .30 * (-1) ** i + g.uniform(-.10, .10)
        P = np.stack([np.cos(a) * R, np.sin(a) * R * .80, t * 25 + np.cos(a) * R * inc], 1)
        K.append(tu(P, .85 if i % 3 else 1.25, 7, "fil_m"))
    K += C_.bobine(A3(33, -16, -30), (.35, 0, 1), 11.5, 22, 26, "roil")                     # la bobine qui se vide
    K.append(tu([(24, -14, -30), (12, -30, -27), (-10, -31, -24), (-28, -14, -20), (-31, 0, -12)], .95, 7, "fil_m", 40))
    vue(57, 32, 6, 0, (0, 0, -3))
    lum(2.6)
    im, ik = photo(o + K), photo(K)
    T = Toile()
    fond_(T, (0, 0), 1.8, 3)
    halo(T, (0, .05), .95, (.28, .42, 1.2), 1.0, 1.9)
    anneau(T, (0, .05), .86, .05, (.45, .62, 1.0), 1.0, 1.0, 4, .35)
    sujet(T, im, (1.1, 1.5, 2.7), (1.8, 1.9, 2.4), 1.35, .85, 1.35)
    halo(T, (0, .06), .50, (.9, .20, .45), .35, 1.6)
    sujet(T, ik, (.9, 1.2, 2.2), (1.2, 1.3, 1.8), 1.05, .55, 1.25)
    halo(T, (-.14, .24), .07, (3, 2.6, 2.8), .9, 1.6)
    etincelles(T, 34, (0, .05), 1.05, B_, 6, None, .5, .0065, .04, 2.3, .55)
    fini(T, "p39_2")


def a3():
    """Tous les fils : la croix d'attelle vue d'en dessous, tous les fils tires d'un coup, des silhouettes au bout."""
    matieres_()
    L = C_.croix()
    keep = []
    for q in L:                                                                      # on garde le croisillon, pas la hampe ni les fils courts
        z = C_.getV(q)[:, 2]
        if z.min() > 57 and z.max() < 101:
            keep.append(q)
        else:
            q.hide_render = True
    pose(keep, (0, 0, -78), (0, 0, 0), 1.0)
    pose(keep, (0, 0, 27), (-24, 9, 24), .98)
    vue(58, 32, 0, 0)
    lum(2.7)
    im = photo(keep)
    T = Toile()
    fond_(T, (0, .4), 1.9, 5, "rayons")
    halo(T, (0, .42), .85, (.30, .45, 1.25), .9, 1.8)
    G_ = ((-.64, -.52, .74), (.02, -.68, .92), (.68, -.50, .74))
    g = np.random.default_rng(5)
    for i, (x, y, s) in enumerate(G_):                                                # cinq pantins malgre eux, tires vers le haut
        for e, h in ((-.34, .92), (.34, .92), (0, .96)):
            a = np.array((x + e * s, y + h * s))
            b = np.array(((x * .62 + e * .12), .40 + .05 * g.uniform(-1, 1)))
            fil_(T, [a, (a + b) / 2, b], .008, .85, n=10)
        m = sstep(1.1, .9, np.hypot((X - x) / (.085 * s), (Y - y - .86 * s) / (.105 * s)))
        for P, w in (([(x, y + .78 * s), (x, y + .70 * s), (x + .03 * s, y + .50 * s), (x, y + .27 * s)], [.05 * s, .125 * s, .115 * s, .10 * s]),) + tuple(([(x + e * .08 * s, y + .70 * s), (x + e * .29 * s, y + (.62 + .04 * (i % 2)) * s), (x + e * .34 * s, y + .92 * s)], [.055 * s, .042 * s, .032 * s]) for e in (1, -1)) + tuple(([(x + e * .055 * s, y + .30 * s), (x + (e * .15 + .05) * s, y + (.03 + .07 * (e > 0)) * s), (x + (e * .09 - .04 * (i - 1)) * s, y - .24 * s), (x + (e * .09 - .04 * (i - 1) + .07 * e) * s, y - .27 * s)], [.075 * s, .058 * s, .036 * s, .028 * s]) for e in (1, -1)):
            q, _, _ = trait(P, w, 10)
            m = np.maximum(m, sstep(0, .22, q))
        T.ajoute(flou(m, 8) * .8, (.30, .46, 1.30))
        T.couvre(np.array((.012, .014, .046)) + (np.clip(m - flou(decale(m.astype(np.float32), 4, 0), 1), 0, 1) * 1.6)[..., None] * np.array((1.0, 1.3, 2.4)), m)
    sujet(T, im, (1.1, 1.5, 2.7), (1.8, 1.9, 2.4), 1.45, .9, 1.35)
    q = (0, .46)
    halo(T, q, .26, (.7, .9, 2.2), .6, 1.6)
    etoile_2d(T, q, .26, (2.2, 2.4, 3.0), 1.0)
    etincelles(T, 54, (0, .1), 1.15, B_, 7, 90, .8, .0070, .07, 2.4, .2)
    fini(T, "p39_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 39)
