"""Les cinq icones de sorts d'Octave (256 x 256), dans la peinture de icones.py.

P Embuscade   0 Coups de griffes   1 Feulement   2 Grappin   3 Nuit noire
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_octave:P 0 1 2 3'   puis   'sorts_octave:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_octave as C_
from sorts_lot40 import *
from sorts_lot40 import TAU_, H, M, PI, S, X, Y

JAUNE = (1.0, .95, .10)
JA = [(0, (.040, .014, .001)), (.25, (.42, .170, .004)), (.55, (1.35, .86, .030)), (.82, (2.2, 1.9, .45)), (1, (2.9, 2.8, 1.9))]
VE = [(0, (.004, .016, .006)), (.25, (.014, .075, .022)), (.55, (.055, .260, .060)), (.82, (.20, .62, .13)), (1, (.55, 1.15, .32))]


def plein(T, c, m):
    T.couvre(np.ones((S, S, 1)) * np.array(c, np.float32), m)


def dedans(P, d=.008):
    """Masque d'un polygone (x, y) sur la toile."""
    from lot55 import poly2
    return sstep(d, -d, poly2(X, Y, P))


def feuille(T, p, a, l, w, k, seed):
    """Une feuille de buisson : limbe, nervure claire, une moitie dans l'ombre."""
    d, n = rot2(a), rot2(a + 90)
    p = np.asarray(p, float)
    q, t_, c_ = trait([p, p + d * l * .5 + n * l * .06, p + d * l], [.02, w, .002], 16)
    m = sstep(0, .10, q)
    T.assombrit(flou(m.astype(np.float32), 7) * .55 * (1 - m))
    i_ = np.clip((.50 + .28 * np.sign(c_) * np.clip(np.abs(c_) * 5, 0, 1) + .22 * bruit(X * 9, Y * 9, 3, seed)) * k, 0, 1)
    T.couvre(np.asarray(I.rampe(i_, VE)), m)
    T.ajoute(np.clip(1 - np.abs(c_) * 11, 0, 1) * m * (t_ < .92) * .28 * k, (.45, 1.1, .30))


def p():
    """Embuscade : deux yeux jaunes au fond d'un buisson."""
    T = Toile()
    fond(T, (.002, .008, .006), (.008, .030, .022), (.030, .110, .060), (0, .05), 1.2, 1.0, 5, (0,))
    r = np.random.default_rng(8)
    L = []
    for i in range(46):
        a = r.uniform(0, 360)
        R = r.uniform(.85, 1.35)
        L.append((R, a, r.uniform(.45, .80), r.uniform(.10, .17), r.uniform(.45, .85), i))
    for R, a, l, w, k, i in sorted(L, reverse=True)[:22]:
        feuille(T, rot2(a) * R * (1.05, .95), a + 180 + r.uniform(-34, 34), l, w, k * .55, i)
    plein(T, (.006, .008, .012), sstep(1.12, .86, np.hypot(X / .74, (Y - .04) / .42)) * .96)
    for s in (1, -1):
        c = np.array((s * .315, .05))
        halo(T, c, .36, (1.3, .95, .08), .9, 1.8)
        x, y = (X - c[0]) * s, Y - c[1]
        u, w = x * .97 + y * .24, y * .97 - x * .24                               # amande penchee
        haut, bas = .205 * np.clip(1 - (u / .275) ** 2, 0, 1) ** .62, -.165 * np.clip(1 - (u / .275) ** 2, 0, 1) ** .75
        m = sstep(.006, -.006, w - haut) * sstep(-.006, .006, w - bas) * (np.abs(u) < .275)
        d = np.hypot(u / .25, w / .20)
        T.couvre(np.asarray(I.rampe(np.clip(1.0 - .52 * d ** 1.6 + .16 * bruit(np.arctan2(w, u) * 4, d * 2, 3, 3), 0, 1), JA)) * 1.10, m)
        plein(T, (.004, .003, .002), sstep(1.12, .92, np.hypot(u / .046, w / .175)) * m)
        T.ajoute(sstep(1.1, .6, np.hypot((u + .09) / .034, (w - .070) / .040)) * m * 2.2, (1, 1, .9))
    for R, a, l, w, k, i in sorted(L)[:19]:
        q = rot2(a) * R * .98
        if abs(q[1] - .05) < .30 and abs(q[0]) < .75:
            continue
        feuille(T, q, a + 180 + r.uniform(-40, 40), l * .82, w, k * 1.15, i + 60)
    etincelles(T, 14, (0, .05), .8, JA, 5, None, .5, .006, .03, 1.8, .4)
    fini(T, "p56_P")


def a0():
    """Coups de griffes : quatre entailles dans la nuit, l'acier passe encore."""
    T = Toile()
    fond(T, (.034, .004, .002), (.150, .022, .006), (.80, .130, .015), (-.1, 0), 1.5, 1.1, 3, "rayons")
    for i in range(4):
        x0 = -.66 + .40 * i
        l = (.80, 1.0, .96, .74)[i]
        P = [np.array((x0 + .44, .92 * l)), np.array((x0 + .10, .30 * l)), np.array((x0 - .16, -.34 * l)), np.array((x0 - .26, -1.0 * l))]
        q, t_, c_ = trait(P, [.012, .098, .088, .003], 26)
        dent = .16 * bruit(X * 11, Y * 11, 3, i + 2)
        m = sstep(0, .10, q + dent * .5 - .03)
        plein(T, (.030, .002, .002), sstep(-.30, -.02, q + dent))
        T.couvre(np.asarray(I.rampe(np.clip(np.clip(q, 0, 1) ** .55 * 1.05 + dent * .4, 0, 1), JA)) * 1.15, m)
        T.ajoute(I.flou((np.clip(q, 0, 1) * m).astype(np.float32), 16) * .75, (1.8, .75, .05))
    etincelles(T, 60, (0, 0), 1.2, JA, 6, 246, .35, .008, .10, 2.4, .2)
    fini(T, "p56_0")


def a1():
    """Feulement : la gueule grande ouverte, les crocs, les moustaches a plat."""
    T = Toile()
    fond(T, (.030, .002, .026), (.120, .010, .085), (.68, .045, .40), (0, -.1), 1.5, 1.2, 9, "rayons")
    for R, k in ((1.28, .55), (1.05, .8)):
        anneau(T, (0, -.10), R, .040, (1.0, .22, .62), .95, k, 5, .35)
    # tete noire, oreilles rabattues
    tete_ = np.maximum(sstep(1.04, .96, np.hypot(X / .80, (Y + .06) / .78)), np.maximum(dedans([(-.76, .20), (-.86, .97), (-.20, .62)]), dedans([(.76, .20), (.86, .97), (.20, .62)])))
    v = np.clip(.55 + bruit(X * 5 + Y * 2, Y * 7, 4, 4) * .9, .15, 1.4)
    T.assombrit(flou(tete_.astype(np.float32), 9) * .6 * (1 - tete_))
    T.couvre(np.array((.030, .026, .044), np.float32) * v[..., None], tete_)
    e = np.clip(tete_ - decale(I.flou(tete_.astype(np.float32), 1), 5, 0), 0, 1) + np.clip(tete_ - decale(I.flou(tete_.astype(np.float32), 1), -4, 0), 0, 1)
    T.ajoute(np.clip(e, 0, 1) * .55, (1.6, .30, .90))
    for s in (1, -1):
        m = dedans([(s * .69, .42), (s * .77, .80), (s * .42, .61)], .03)
        T.couvre(np.array((.55, .075, .20), np.float32) * (1.3 - 1.1 * np.abs(Y - .72))[..., None], m)
    for s in (1, -1):                                                             # yeux plisses, tres en colere
        q, _, _ = trait([(s * .17, .32), (s * .36, .41), (s * .58, .52)], [.012, .080, .008], 12)
        T.couvre(np.asarray(I.rampe(np.clip(np.clip(q, 0, 1) * .9 + .25, 0, 1), JA)) * 1.1, sstep(0, .15, q))
        q2, _, _ = trait([(s * .385, .50), (s * .385, .34)], [.006, .006], 2)
        plein(T, (.01, .01, .01), sstep(-1.5, .2, q2) * sstep(0, .15, q))
        q, _, _ = trait([(s * .10, .44), (s * .36, .56), (s * .66, .66)], [.004, .060, .004], 12)
        plein(T, (.012, .009, .018), sstep(0, .2, q))
        for i in range(3):
            q, _, _ = trait([(s * .30, .10 - .05 * i), (s * .68, .20 - .13 * i), (s * 1.05, .22 - .26 * i)], [.014, .010, .001], 14)
            T.couvre(np.ones((S, S, 1)) * np.array((1.1, 1.0, 1.05)), sstep(0, .4, q))
    # gueule
    G_ = lambda k: sstep(1.03, .97, np.hypot(X / (.50 * k), (Y + .40) / (.44 * k * np.where(Y > -.40, .92, 1.10))))
    plein(T, (.36, .060, .090), G_(1.10))
    g = G_(1.0)
    T.couvre(np.asarray(I.rampe(np.clip(.62 - .55 * np.hypot(X / .5, (Y + .34) / .42) * -1 - .52, 0, 1), [(0, (.030, .002, .008)), (.5, (.26, .012, .040)), (1, (.75, .060, .11))])), g)
    q = np.hypot(X / .27, (Y + .72) / .23)
    T.couvre(np.array((1.05, .28, .34), np.float32) * (1.15 - .5 * q + .12 * bruit(X * 6, Y * 6, 3, 2))[..., None], sstep(1.05, .95, q) * g)
    trait_, _, _ = trait([(0, -.92), (0, -.58)], [.012, .004], 4)
    plein(T, (.40, .05, .08), sstep(0, .5, trait_) * g)
    for x0, y0, x1, y1, w in ((-.27, -.02, -.235, -.40, .072), (.27, -.02, .235, -.40, .072), (-.215, -.84, -.23, -.555, .052), (.215, -.84, .23, -.555, .052)) + tuple((.055 * i - .1375, -.005, .055 * i - .1375, -.075, .024) for i in range(6)):
        q, t_, c_ = trait([(x0, y0), ((x0 + x1) / 2 + .012 * np.sign(x0), (y0 + y1) / 2), (x1, y1)], [w, w * .80, .002], 12)
        m = sstep(0, .14, q)
        T.assombrit(flou(m.astype(np.float32), 4) * .5 * (1 - m) * g)
        T.couvre((np.array((1.75, 1.55, 1.15), np.float32) * (1.0 - .38 * np.clip(c_ * np.sign(x0 + .001), -1, 1))[..., None]), m)
    m = dedans([(-.12, .20), (.12, .20), (0, .05)], .02)                          # truffe
    plein(T, (.85, .26, .36), m)
    fini(T, "p56_1")


def a2():
    """Grappin : quatre crocs d'acier au bout d'une corde, droit sur nous."""
    socle(JAUNE)
    C_.matieres_()
    mk("corde_o", (.460, .300, .130), .7, 0.0, lo=.5, hi=1.7, edge=1.4, scale=.06, ao=5, bump=.08, cavity=.9, genre=None)
    mk("jaune_p", (.850, .560, .012), .40, .2, lo=.6, hi=1.5, edge=1.8, scale=.05, ao=5, bump=.06, cavity=.9, genre=None)
    L = C_.grappin()
    pose(L, (0, 0, -8), (0, 0, 18), 1.0)
    P = [(0, 0, -26), (5, 6, -38), (-6, 14, -56), (4, 22, -78), (-3, 30, -110)]
    L += C_.corde(P, 1.75, "corde_o", n=60, seg=7)
    a = np.linspace(0, TAU_, 40)
    L += C_.corde(np.stack([np.cos(a) * 3.0, np.sin(a) * 1.8, -24.5 + np.sin(a) * 2.6], 1), 1.3, "corde_o", n=30, seg=6)
    pose(L, (0, 0, 0), (-34, 0, 0), 1.0)
    pose(L, (9, 0, 13), (0, 40, 0), 1.42)
    vue(66, 34, 0, 0)
    lumiere((1, .92, .74), 3.0, (.15, .55, 1), 8, (1, .72, .15), 8, (.09, .11, .15))
    im = photo(L)
    T = Toile()
    fond(T, (.002, .016, .040), (.008, .062, .120), (.030, .28, .48), (.35, .35), 1.5, 1.0, 7, "rayons")
    rayons(T, (.42, .42), (.12, .75, 1.1), .9, 5, 6, 1.5)
    for i, (o_, w) in enumerate(((-.34, .06), (.30, .05), (-.62, .035), (.58, .03))):      # vitesse
        q, t_, _ = trait([(-1.1 + o_ * .7, -1.1 - o_ * .7), (.75 + o_ * .7, .75 - o_ * .7)], [w, .002], 3)
        T.ajoute(np.clip(q, 0, 1) ** 1.4 * .7 * (1 - t_), (.30, 1.1, 1.6))
    halo(T, (.30, .30), .65, (.10, .55, .95), .7, 1.8)
    sujet(T, im, (.4, 1.6, 2.6), (3.0, 2.2, .5), 1.40, 1.0, 1.4)
    etincelles(T, 30, (.3, .3), 1.0, JA, 6, 45, .5, .007, .08, 2.4, .3)
    fini(T, "p56_2")


def a3():
    """Nuit noire : la lune sur les toits, et un chat qui n'y est deja plus tout a fait."""
    T = Toile()
    fond(T, (.004, .004, .022), (.016, .018, .070), (.075, .080, .30), (.15, .25), 1.4, 1.0, 11, (0,))
    c = np.array((.12, .22))
    d = np.hypot(X - c[0], Y - c[1])
    halo(T, c, 1.05, (.42, .46, .95), .9, 1.9)
    cr = .5 + .5 * bruit(X * 3.2, Y * 3.2, 4, 6)
    T.couvre(np.asarray(I.rampe(np.clip(1.02 - .22 * d / .62 - .30 * sstep(.55, .75, cr), 0, 1), [(0, (.10, .12, .30)), (.45, (.62, .66, .95)), (.75, (1.55, 1.55, 1.50)), (1, (2.6, 2.5, 2.1))])), sstep(.635, .615, d))
    NOIR = (.008, .008, .022)
    y_ = -.52 + .05 * np.abs(((X * 2.2) % 1) - .5)
    m = np.maximum(sstep(.010, -.010, Y - (-.50 - .42 * np.abs(X + .10))), dedans([(-.98, -1), (-.98, -.30), (-.62, -.30), (-.62, -1)]))
    m = np.maximum(m, np.maximum(dedans([(.52, -1), (.52, -.42), (.90, -.42), (.90, -1)]), np.maximum(dedans([(-1.02, -.32), (-1.02, -.24), (-.58, -.24), (-.58, -.32)]), dedans([(.48, -.44), (.48, -.36), (.94, -.36), (.94, -.44)]))))
    # le chat : dos rond, queue en point d'interrogation, une oreille dechiree
    b = np.zeros((S, S), np.float32)
    for P, w in (([(-.34, -.20), (-.18, .10), (.10, .14), (.30, -.02)], [.13, .17, .165, .13]), ([(-.36, -.12), (-.38, -.36), (-.36, -.52)], [.095, .055, .045]), ([(-.24, -.10), (-.22, -.34), (-.20, -.50)], [.085, .052, .045]),
                 ([(.24, -.02), (.25, -.30), (.27, -.60)], [.085, .052, .042]), ([(.34, -.02), (.38, -.30), (.41, -.62)], [.085, .050, .042]), ([(-.38, -.14), (-.62, -.10), (-.76, .14), (-.66, .40), (-.48, .42), (-.50, .27)], [.055, .050, .046, .044, .040, .022])):
        q, _, _ = trait(P, w, 26)
        b = np.maximum(b, sstep(0, .14, q))
    b = np.maximum(b, sstep(1.05, .95, np.hypot((X - .45) / .165, (Y - .10) / .150)))
    b = np.maximum(b, np.maximum(dedans([(.32, .18), (.315, .40), (.45, .23)]), dedans([(.46, .22), (.535, .33), (.55, .27), (.585, .32), (.60, .14)])))
    m = np.maximum(m, b)
    plein(T, NOIR, m)
    e = np.clip(m - decale(I.flou(m.astype(np.float32), 1), 4, -2), 0, 1) + np.clip(m - decale(I.flou(m.astype(np.float32), 1), -4, 2), 0, 1)
    T.ajoute(np.clip(e, 0, 1) * .5, (.55, .62, 1.4))
    for x, s in ((.405, 1), (.515, 1)):
        q = np.hypot((X - x) / .042, (Y - .105) / .034)
        T.couvre(np.asarray(I.rampe(np.clip(1.15 - .4 * q, 0, 1), JA)) * 1.2, sstep(1.1, .85, q))
        halo(T, (x, .105), .11, (1.5, 1.1, .05), .8, 1.7)
    fu = np.exp(-(np.hypot((X + .45) / 1.0, (Y + .46) / .30)) ** 2.2)              # la nuit le reprend par la queue
    fumee(T, (fu * .85).astype(np.float32), (.006, .006, .020), (.10, .11, .26), 4, 1.6, op=.85, contraste=.8)
    etincelles(T, 26, (-.2, .4), 1.2, [(0, (.01, .01, .04)), (.25, (.10, .12, .36)), (.55, (.55, .62, 1.1)), (.82, (1.4, 1.5, 1.9)), (1, (2.4, 2.4, 2.6))], 9, None, .5, .006, .008, 2.0, .5)
    fini(T, "p56_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 56)
