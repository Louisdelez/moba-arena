"""Icones des sorts de Marla (p18) : P Que la fete commence, 0 Chargement, 1 Tir de chasse, 2 Machoires, 3 Salve royale.

Lancer : pool.ps1 -Max 2 'sorts_marla:P 0 1 2 3'      puis 'sorts_marla:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_marla as C_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
ROUGE = [(0, (.030, .003, .006)), (.28, (.30, .012, .028)), (.55, (1.15, .10, .13)), (.82, (2.4, .62, .48)), (1, (3.0, 1.9, 1.4))]
ROSE = [(0, (.030, .003, .016)), (.28, (.34, .018, .13)), (.55, (1.25, .16, .52)), (.82, (2.5, .85, 1.5)), (1, (3.0, 2.2, 2.5))]


def atelier_():
    base()
    C_.matieres_()
    mk("fonte", (.050, .052, .068), .36, .8, lo=.30, hi=2.4, edge=2.0, scale=.05, ao=9, bump=.25, bump_scale=.35, cavity=.9)


def boulet(c, r, mat="fonte", anneau_=True, sub=5):
    """Boulet de fonte : couture du moule et rivets."""
    o = [H.blob(c, (r, r, r), mat, sub=sub)]
    if anneau_:
        a = np.linspace(0, 2 * PI, 61)
        c = np.array(c, float)
        o.append(tu(c + np.stack([np.cos(a) * r * .985, np.sin(a) * r * .985, 0 * a], 1), r * .045, 6, "laiton"))
    return o


def confettis(T, n, seed, c=(0, 0), R=1.25, t=(.018, .040)):
    """Bouts de papier qui tournent : petits losanges francs, roses, rouges et or."""
    g = np.random.default_rng(seed)
    for i in range(n):
        a, q = g.uniform(0, 2 * PI), R * (.35 + .65 * g.random())
        x, y, h = c[0] + math.cos(a) * q, c[1] + math.sin(a) * q, g.uniform(0, PI)
        l, w = g.uniform(*t), g.uniform(*t) * .5
        u, v = (X - x) * math.cos(h) + (Y - y) * math.sin(h), -(X - x) * math.sin(h) + (Y - y) * math.cos(h)
        m = sstep(1.12, .92, np.maximum(np.abs(u + v * .4) / l, np.abs(v) / w))
        c_ = ((1.6, .30, .75), (1.5, .10, .14), (1.5, .95, .28), (1.7, 1.4, 1.4))[int(g.integers(4))]
        T.couvre(np.broadcast_to(np.array(c_, np.float32) * g.uniform(.45, 1.1), (S, S, 3)), m)


def pP():
    """Que la fete commence : la jambe de laiton part en trombe, feu rose au talon, confettis."""
    atelier_()
    v = Vol((-46, -20, -50), (50, 20, 60), .7)
    v.add(limb([(-24, 0, 52), (-18, 0, 34), (-10, 0, 12), (-5, 0, -8), (-4, 0, -20)], [13.5, 15.0, 13.0, 9.0, 9.5], 24), 1)
    v.add(limb([(-9, 0, -24), (4, 0, -23), (20, 0, -27), (36, 0, -33)], [10.0, 9.4, 8.2, 6.2], 18, ((0, 1, 0), .92)), 4)
    v.D = np.maximum(v.D, -(v.Z + 40 + .16 * (v.X - 10)))
    o = [H.net(v.mesh(v.D, M["laiton"], 26000), 30) if hasattr(H, "net") else v.mesh(v.D, M["laiton"], 26000)]
    b = lambda z, r, x: [tu([(x + math.cos(a) * r, math.sin(a) * r, z + math.cos(a) * r * .30) for a in np.linspace(0, 2 * PI, 41)], 2.2, 8, "bronze")]
    o += b(50, 16.0, -23) + b(26, 16.4, -15.5) + b(-8, 11.0, -5)
    for i in range(5):                                                             # fentes de chaudiere
        z = 42 - i * 4.4
        o.append(tu([(-19 + i * 1.5 + 14.9 * math.sin(a), -15.0 * math.cos(a), z + 4 * math.sin(a)) for a in np.linspace(-.65, .85, 13)], [.1, 1.3, 1.5, 1.5, 1.3, .1], 8, "braise_r", 13))
    o.append(tu([(-15, 0, -36), (6, 0, -39), (24, 0, -42), (40, 0, -43.5)], [7, 8, 7.4, 5], 10, "corps", 20))
    for x, y, z in ((-8, -11, -24), (-7, -10.4, -13)):
        o.append(H.blob((x, y, z), (3.6, 2.2, 3.6), "bronze", sub=3))
    o.append(tu([(-33, -4, 40), (-30, -4, 22), (-20, -3, -6)], 2.6, 10, "corps"))
    o.append(tu([(-24, -4, 6), (-15, -3, -22)], 1.6, 8, "tranchant"))
    for i in range(3):
        x = 10 + i * 8
        o.append(tu([(x, -9.4, -29 - i * 2.4), (x + 1, 0, -14.2 - i * 3.6), (x, 9.4, -29 - i * 2.4)], 1.7, 8, "bronze", 14))
    pose(o, (6, 0, 0), (0, -20, 0), .94)
    vue(58, 34, 6, -14)
    lumiere((1, .92, .88), 2.7, (1, .16, .42), 10, (1, .45, .40), 8, (.10, .07, .095))
    im = photo(o)
    T = Toile()
    fond(T, (.014, .004, .012), (.095, .012, .050), (.80, .070, .30), (-.05, -.05), 1.15, .90, 5, (14,))
    c = proj([(-14, 0, -30)])[0]
    L = []
    for dx, dy, w in ((-1.15, -.10, .17), (-1.0, .22, .13), (-1.05, -.42, .12), (-.75, .46, .09), (-.60, -.62, .08)):
        L.append(([c + (.10, 0), c + (dx * .35, dy * .55 + .05), c + (dx * .7, dy * .85 - .05), c + (dx, dy)], [w * .7, w, w * .6, .004]))
    feu(T, L, ROSE, 3, .09, .95, 2.6, .55, .7, .95)
    halo(T, c, .40, (2.2, .40, .90), .8)
    confettis(T, 34, 5, (.1, .1), 1.2)
    sujet(T, im, (3.0, .60, 1.3), (3.0, 1.2, .90), 1.25, .70, 1.2)
    feu(T, [([c + (.06, -.04), c + (-.22, -.06), c + (-.45, .02), c + (-.70, -.05)], [.06, .10, .06, .004])], ROSE, 8, .05, 1.1, 3, .5, .3, .9)
    for y, x0, x1 in ((.80, -.98, -.35), (.62, -.98, -.62), (-.86, -.55, .55), (.30, -.99, -.66)):
        q, t, _ = trait([(x0, y), ((x0 + x1) / 2, y + .02), (x1, y + .05)], [.002, .013, .003], 12)
        T.ajoute(np.clip(q, 0, 1) * 1.0, (2.4, .9, 1.5))
    etincelles(T, 44, c, 1.3, ROSE, 6, 180, .55, .006, .11, 2.2, .1)
    confettis(T, 9, 15, (.35, .1), .95, (.030, .055))
    fini(T, "p18_P")


def p0():
    """Chargement : le gros boulet et la poignee de grenaille s'echangent en tournant."""
    atelier_()
    g = boulet((0, 0, 0), 27)
    pose(g, (0, 0, 0), (62, 20, 0))
    e = [H.blob((0, -25, 9), (9.5, 4.0, 9.5), "braise_r", sub=4)]
    a = np.linspace(0, 2 * PI, 41)
    e.append(tu(np.stack([np.cos(a) * 10.5, -23.8 + 0 * a, 9 + np.sin(a) * 10.5], 1), 2.4, 8, "laiton"))
    for q in np.linspace(0, 2 * PI, 9)[:-1]:
        d = np.array((math.cos(q), 0, math.sin(q)))
        e += C_.dents_([np.array((0, -26.0, 9)) + d * 10.0], [-d + (0, -.25, 0)], [6.0], 2.4, "os_d")
    gros = pose(g + e, (-19, 0, 15))
    r = np.random.default_rng(7)
    pt = []
    for x, y, z, s in ((19, -8, -31, 11.0), (39, 0, -24, 10.0), (30, -14, -14, 9.0), (4, -4, -40, 9.0), (30, 4, -44, 10.0), (46, -6, -8, 7.0), (15, 6, -48, 7.5), (48, -2, -40, 6.5)):
        b = boulet((0, 0, 0), s, "fonte", s > 8, 4)
        pt += pose(b, (x, y, z), (r.uniform(0, 180), r.uniform(0, 90), 0))
    vue(58, 34, 5, 6)
    lumiere((1, .94, .88), 2.8, (1, .20, .24), 10, (1, .34, .45), 9, (.095, .075, .095))
    ima, imb = photo(gros), photo(pt)
    T = Toile()
    fond(T, (.012, .004, .008), (.080, .012, .026), (.66, .055, .10), (.02, -.02), 1.15, .90, 4, "spirale", 1.4)
    halo(T, (0, 0), .75, (1.5, .16, .24), .65)
    for k, (a0, a1, c) in enumerate(((-150, 20, (1, .22, .28)), (30, 200, (1, .42, .62)))):                 # les deux fleches qui tournent
        arc(T, (0, -.02), .93, a0, a1, .24, c, .95, 0, 3 + k, 1.25, 1.4, .95)
        q = math.radians(a1 + 4)
        p, d = np.array((math.cos(q) * .84, math.sin(q) * .80)), np.array((-math.sin(q), math.cos(q)))
        n = np.array((d[1], -d[0]))
        u, w = (X - p[0]) * d[0] + (Y - p[1]) * d[1], (X - p[0]) * n[0] + (Y - p[1]) * n[1]
        m = sstep(.012, -.012, np.maximum(np.abs(w) - (.15 - u * .62), -u - .03))
        T.couvre(np.broadcast_to(np.array(c, np.float32) * 2.3 + .35, (S, S, 3)) * np.array((1.0, .45, .55), np.float32), m * (u < .26))
    sujet(T, imb, (2.8, .55, .70), (3.0, 1.0, 1.1), 1.35, .80, 1.2)
    sujet(T, ima, (2.8, .55, .60), (3.0, .9, 1.1), 1.30, .85, 1.2)
    halo(T, proj([(-19, -26, 24)])[0], .20, (2.6, .50, .45), .9, 1.6)
    etincelles(T, 40, (0, 0), 1.2, ROUGE, 6, None, .5, .0055, .06, 2.2, .4)
    fini(T, "p18_0")


def p1():
    """Tir de chasse : la gueule du requin crache une longue ligne de feu."""
    atelier_()
    o = C_.marteau()
    o = [q for q in o if C_.getV(q)[:, 2].min() > -26]
    pose(o, (0, 28, -14))
    pose(o, (0, 0, 0), (0, 0, 56), .92)                                            # la gueule vers la droite et un peu vers nous
    pose(o, (-26, 0, -20), (0, -30, 0))
    vue(57, 38, 8, 0)
    lumiere((1, .93, .88), 2.9, (1, .22, .26), 9, (1, .42, .30), 11, (.10, .08, .10))
    im = photo(o)
    P = np.concatenate([C_.getV(q) for q in o])
    T = Toile()
    b = proj([P[P[:, 0] > np.quantile(P[:, 0], .985)].mean(0)])[0] + (.03, .02)
    d = np.array((.80, .60))
    fond(T, (.012, .004, .007), (.090, .014, .022), (.75, .080, .070), b, 1.15, .95, 6, (37,))
    rayons(T, b, (2.4, .60, .40), .9, 5, 6, 1.0)
    e = b + d * 1.5
    n_ = np.array((-d[1], d[0]))
    feu(T, [([b - d * .10, b + d * .5, b + d * 1.0, e], [.24, .19, .15, .10])], ROUGE, 3, .05, 1.0, 2.4, .25, .5, 1.0)
    feu(T, langues(b, 37, 9, .75, .12, .75, 4), ROUGE, 5, .09, .9, 2.4, .6, .3, .9)
    sujet(T, im, (2.8, .55, .55), (3.0, 1.2, .80), 1.30, .75, 1.2)
    q, t, _ = trait([b, b + d * .6, e], [.03, .075, .06], 12)
    T.ajoute(np.clip(q, 0, 1) ** 1.2 * 1.6, (3.0, 1.7, 1.2))
    halo(T, b, .13, (3.0, 1.5, 1.0), 1.1, 1.5)
    for k, r in ((.30, .28), (.58, .22)):                                           # ondes de choc sur la ligne
        anneau(T, b + d * k, r, .035, (1, .40, .34), .34, .9, 3, .3, 127)
    etincelles(T, 54, b, 1.4, ROUGE, 6, 37, .55, .006, .11, 2.4, .05)
    fini(T, "p18_1")


def p2():
    """Machoires : le piege a dents de requin, ouvert, chaine tendue."""
    atelier_()
    o = []
    R = 41.0
    for s, e, t_ in ((1, (0, .22, .975), (0, -.975, .22)), (-1, (0, -.42, -.907), (0, -.907, .42))):      # machoire du haut, machoire du bas, ouvertes face a nous
        e, t_ = np.array(e), np.array(t_)
        A = np.linspace(.02, PI - .02, 40)
        P = np.stack([np.cos(A) * R, 0 * A, 0 * A], 1) + e * (np.sin(A) * R * .86)[:, None]
        o.append(tu(P, 5.4, 12, "requin"))
        o.append(tu(P + t_ * 3.4, 2.5, 8, "laiton"))
        B_ = np.linspace(.22, PI - .22, 9)
        for i, a in enumerate(B_):
            p = np.array((math.cos(a) * R, 0, 0)) + e * math.sin(a) * R * .86
            c = np.array((-math.cos(a) * .75, 0, 0)) - e * (.45 + .45 * math.sin(a)) + t_ * .28
            c /= np.linalg.norm(c)
            l = 21 * (1.0 if i % 2 else .78)
            o.append(H.blob(tuple(p + t_ * 3), (4.6, 4.6, 4.6), "corps", sub=3))
            o.append(tu([p + t_ * 2, p + t_ * 2 + c * l * .5 + t_ * 1.2, p + t_ * 2 + c * l], [4.7, 3.5, .1], 9, "os_d", 14, False))
    for s in (1, -1):
        o.append(tu([(s * (R - 5), 0, 0), (s * (R + 9), 0, 0)], 7.0, 14, "laiton"))
        o.append(tu([(s * (R + 8), 0, 0), (s * (R + 11), 0, 0)], [4.0, 3.0], 8, "corps"))
        o.append(tu([(s * R, 0, -3), (s * R * .8, 2, -11), (0, 3, -14)], 4.2, 10, "corps", 20))
    a = np.linspace(0, 2 * PI, 41)
    o.append(H.blob((0, 9, 0), (13.5, 4.0, 13.5), "laiton", sub=4))
    o.append(H.blob((0, 6, 0), (9.0, 3.6, 9.0), "braise_c", sub=4))
    for s in (1, -1):
        o.append(tu([(s * 12, 10, 0), (s * 26, 8, 0), (s * R, 0, 0)], [2.4, 2.8, 3.6], 8, "corps", 16))
    for i in range(7):                                                              # chaine qui part vers nous
        p = np.array((29 + i * 6.8, -20 - i * 3.0, -30 - i * 4.0))
        d = np.array((.80, -.42, -.38))
        d /= np.linalg.norm(d)
        u = np.cross(d, (0, 0, 1) if i % 2 else (0, 1, .3))
        u /= np.linalg.norm(u)
        o.append(tu([p + d * math.cos(b) * 6.0 + u * math.sin(b) * 3.6 for b in a[::2]], 1.6, 8, "corps"))
    pose(o, (0, 0, -10), (0, -5, 10))
    vue(54, 38, 6, -10, (1, 0, -7))
    lumiere((1, .94, .88), 2.7, (1, .16, .24), 10, (1, .30, .42), 9, (.095, .075, .10))
    point((0, -4, 10), (1, .20, .24), 70, 7)
    im = photo(o)
    T = Toile()
    fond(T, (.012, .004, .008), (.075, .010, .022), (.72, .045, .10), (0, .02), 1.2, .85, 9, "rayons")
    c = proj([(0, 0, 0)])[0]
    halo(T, c + (0, .10), .55, (2.0, .20, .32), .9)
    rayons(T, c, (2.2, .30, .42), .8, 6, 6, 1.0)
    m = np.exp(-((X - c[0]) / .95) ** 4 - ((Y + .62) / .26) ** 2)
    T.assombrit(m * .8)
    sujet(T, im, (2.8, .50, .70), (3.0, .9, 1.1), 1.30, .85, 1.25)
    halo(T, c, .24, (2.8, .65, .60), 1.0, 1.6)
    etincelles(T, 44, c, 1.2, ROUGE, 6, 90, .9, .0055, .06, 2.2, .1)
    fini(T, "p18_2")


def p3():
    """Salve royale : le boulet geant couronne d'or, en flammes, au-dessus de la carte."""
    atelier_()
    b = boulet((0, 0, 0), 35, "fonte", False, 6)
    k = []
    a = np.linspace(0, 2 * PI, 73)
    k.append(tu(np.stack([np.cos(a) * 27.5, np.sin(a) * 27.5, 0 * a + 24], 1), 4.2, 10, "laiton"))
    for i in range(9):                                                              # couronne aux pointes en dents de requin
        q = i * 2 * PI / 9 + .2
        d = np.array((math.cos(q), math.sin(q), 0))
        k.append(tu([d * 28 + (0, 0, 24), d * 31 + (0, 0, 36), d * 31.5 + (0, 0, 50)], [6.4, 4.2, .1], 9, "laiton", 14, False))
        k.append(H.blob(tuple(d * 30.5 + (0, 0, 25)), (3.4, 3.4, 3.4), "braise_r" if i % 2 else "os_d", sub=3))
    v = [q for q in C_.dents_([(math.sin(x) * 21, -31.0 * math.cos(x * .9) - 2.5, -4 - 13 * math.cos(x)) for x in np.linspace(-1.0, 1.0, 8)], [(-.15 * x, -.25, 1) for x in np.linspace(-1, 1, 8)], [10.5] * 8, 3.4, "os_d")]          # un sourire de requin rive sur la fonte
    v += [q for q in C_.dents_([(math.sin(x) * 22, -31.0 * math.cos(x * .9) - 2.0, 7 - 5.5 * math.cos(x)) for x in np.linspace(-1.05, 1.05, 9)], [(-.1 * x, -.25, -1) for x in np.linspace(-1, 1, 9)], [9.5] * 9, 3.2, "os_d")]
    for s in (1, -1):
        v.append(H.blob((s * 14, -30.0, 13.5), (5.4, 3.0, 3.2), "braise_c", sub=4))
        v.append(tu([(s * 5.5, -34.5, 13.5), (s * 14, -32.0, 19.0), (s * 22, -26.5, 20.0)], [.6, 2.6, .5], 8, "laiton", 14))
    o = pose(b + k + v, (0, 0, 0), (0, 16, 0), .84)
    pose(o, (-9, 0, -8), (0, 0, 14))
    vue(58, 38, 4, 0)
    lumiere((1, .92, .84), 2.7, (1, .24, .22), 10, (1, .50, .24), 11, (.10, .07, .09))
    im = photo(o)
    T = Toile()
    c = proj([(-9, 0, -8)])[0]
    fond(T, (.012, .004, .008), (.090, .014, .030), (.80, .080, .085), c + (.15, .15), 1.2, 1.0, 6, (47,))
    L = []
    for a_, l, w in ((47, 1.75, .40), (30, 1.55, .26), (64, 1.60, .27), (12, 1.05, .15), (84, 1.05, .15)):
        d = np.array((math.cos(math.radians(a_)), math.sin(math.radians(a_))))
        n_ = np.array((-d[1], d[0]))
        L.append(([c + d * .20, c + d * l * .45 + n_ * .05, c + d * l * .75 - n_ * .05, c + d * l], [w * .9, w, w * .6, .01]))
    feu(T, L, ROUGE, 3, .13, 1.0, 2.2, .5, .7, 1.0)
    halo(T, c, .70, (2.0, .35, .22), .8)
    sujet(T, im, (2.8, .60, .45), (3.0, 1.4, .70), 1.35, .70, 1.25)
    feu(T, [([c + (.44 * math.cos(q), .44 * math.sin(q)), c + (.56 * math.cos(q + .12), .56 * math.sin(q + .12)), c + (.75 * math.cos(q + .10) + .10, .75 * math.sin(q + .10) + .12)], [.05, .06, .004]) for q in np.radians((-32, 128, 146))], ROUGE, 9, .06, .95, 3, .5, .3, .9)
    arc(T, c, .66, 170, 285, .10, (1, .42, .30), 1.0, 0, 3, .9, 1.0, .7)             # l'air chauffe a l'avant
    etincelles(T, 60, c, 1.5, ROUGE, 6, 47, .75, .0065, .12, 2.4, .2)
    fini(T, "p18_3")


SORTS = {"P": pP, "0": p0, "1": p1, "2": p2, "3": p3}

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p18_P"] + ["p18_%d" % i for i in range(4)], "sorts18", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
