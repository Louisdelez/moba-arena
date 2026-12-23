"""Icones de sorts de Brannoc (256 x 256, pleines, sans bord), dans la peinture de icones.py.

P Droit de passage   0 Ancre jetee   1 Lanterne   2 Coup de gaffe   3 Rive des noyes
Lancer : pool.ps1 -Max 2 'sorts_brannoc:P 0 1' 'sorts_brannoc:2 3'      puis 'sorts_brannoc:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import armes
import icones as I
import h_brannoc as HB
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
AME_C = (.30, 1.0, .50)
AMES = [(0, (.002, .016, .014)), (.28, (.010, .130, .085)), (.55, (.070, .72, .34)), (.82, (.62, 1.95, 1.05)), (1, (1.9, 2.8, 2.1))]
EAU = [(0, (.004, .016, .022)), (.30, (.014, .085, .095)), (.60, (.075, .38, .34)), (.85, (.55, 1.25, 1.05)), (1, (1.7, 2.3, 2.0))]


def prepare():
    armes.tissus()
    HB.matieres_()


def crin_(L):
    """Les meches de varech peintes par sommet : la nacre des icones lit la meme couleur."""
    nacre("nacre_i", .0, .5)
    for o in L:
        for i, m in enumerate(o.data.materials):
            if m and m.name.startswith("crin"):
                o.data.materials[i] = M["nacre_i"]
    return L


def ame(T, tete, queue, s, seed=0, k=1.0):
    """Une ame : larme de lumiere, orbites creuses, trainee qui ondule."""
    tete, queue = np.asarray(tete, float), np.asarray(queue, float)
    d = queue - tete
    l = np.linalg.norm(d)
    u = d / l
    n = np.array((-u[1], u[0]))
    P = [tete - u * s * .55, tete, tete + d * .35 + n * s * .5, tete + d * .68 - n * s * .45, queue]
    feu(T, [(P, [s * .62, s, s * .72, s * .38, .004])], AMES, seed, .035, k, 3.0, .62, .55, .9)
    v = -u if u[1] < .3 else np.array((0, 1.0))
    for q in (-1, 1):                                                          # orbites
        c = tete + np.array((q * s * .36, s * .10))
        T.assombrit(np.clip(1.5 - np.hypot((X - c[0]) / (s * .19), (Y - c[1]) / (s * .27)) * 1.2, 0, 1) * .88)
    c = tete - np.array((0, s * .46))
    T.assombrit(np.clip(1.5 - np.hypot((X - c[0]) / (s * .15), (Y - c[1]) / (s * .27)) * 1.2, 0, 1) * .80)


def sP():
    """Droit de passage : l'obole du mort, et son ame qui passe au travers."""
    base()
    prepare()
    mk("bronze", (.300, .215, .080), .38, 1.0, lo=.30, hi=2.2, edge=2.0, scale=.05, ao=8, bump=.25, bump_scale=.35, cavity=.95)
    v = Vol((-44, -8, -44), (44, 8, 44), .55)
    q = np.hypot(v.X, v.Z)
    a = np.arctan2(v.Z, v.X)
    D = np.maximum(np.maximum(q - 39 - .7 * np.sin(a * 3 + 1) - .5 * np.sin(a * 7), np.abs(v.Y) - 3.2), 9.5 - np.maximum(np.abs(v.X), np.abs(v.Z)) - .8)
    D = np.minimum(D, np.maximum(np.maximum(np.abs(q - 35.5) - 2.6, np.abs(v.Y) - 5.4), q - 39.5))
    D = np.minimum(D, np.maximum(np.abs(np.maximum(np.abs(v.X), np.abs(v.Z)) - 12.0) - 1.7, np.abs(v.Y) - 5.0))
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    D = np.broadcast_to(D, v.n) + .5 * fbm(P * .10, 3, 4).reshape(v.n) + .35 * np.abs(fbm(P * .3, 3, 6).reshape(v.n))
    o = [v.mesh(D.astype(np.float32), M["bronze"], 60000)]
    f = lambda p, r: o.append(tu([(x, -3.6, z) for x, z in p], r, 7, "bronze", 20))
    f([(-24, -17), (-14, -24.5), (0, -26.5), (14, -24.5), (25, -16)], [.6, 2.0, 2.5, 2.0, .6])                 # la barque
    f([(-25, -16), (-10, -18.5), (10, -18.5), (26, -15)], [.6, 1.3, 1.3, .6])
    f([(20, 26), (24, 6), (27, -10)], [.5, 1.2, .6])                                                           # la gaffe et la lune
    for i in range(3):
        f([(-27 + i * 2, 15 + i * 3.2), (-20 + i * 2, 20 + i * 2.8), (-15 + i * 3, 25 + i * 1.6)], [.4, 1.2, .4])
    for x, z in ((-15, -31), (0, -33), (15, -31)):
        o.append(H.blob((x, -3.4, z), (1.5, 1.2, 1.0), "bronze", sub=2))
    pose(o, (0, 0, 0), (-6, 0, -26))
    pose(o, (4, 0, -10), (0, 12, 0), 1.0)
    vue(52, 36)
    lumiere((.92, .98, 1), 2.6, (.20, 1, .45), 9, (.35, 1, .65), 8, (.075, .11, .11))
    point((4, 14, -10), (.20, 1, .45), 60, 5)
    im = photo(o)
    T = Toile()
    c = proj([(4, 0, -10)])[0]
    fond(T, (.003, .008, .012), (.012, .045, .050), (.06, .46, .26), c, 1.1, .85, 5, "spirale", 1.4)
    halo(T, c, .62, (.12, .80, .38), .7, 1.7)
    feu(T, [([c + (.05, -.1), c + (.30, .25), c + (.72, .30), c + (1.05, .62)], [.10, .17, .13, .01]), ([c + (0, 0), c + (.35, -.10), c + (.85, -.12), c + (1.15, .10)], [.06, .10, .08, .01])], AMES, 4, .08, .8, 2.4, .5, .5, .8)      # la trainee derriere la piece
    sujet(T, im, (.6, 2.2, 1.1), (.6, 2.0, 1.2), 1.25, .85, 1.25)
    halo(T, c, .13, (1.0, 2.4, 1.5), 1.0, 1.4)
    ame(T, c + (-.26, .56), c + (.02, -.02), .235, 7, 1.12)
    etincelles(T, 50, c, 1.2, AME_C, 5, 110, .8, .0055, .06, 2.1)
    fini(T, "p12_P")


def s0():
    """Ancre jetee : l'ancre rouillee fonce droit devant, sa chaine se deroule."""
    base()
    prepare()
    o = crin_(HB.ancre())
    o = [q for q in o if not (getV(q)[:, 2].mean() < 8 and math.hypot(*getV(q).mean(0)[:2]) > 4.5)]                # entiere, sans sa chaine de repos
    pose(o, (0, 0, -52), (0, 0, 0))
    pose(o, (0, 0, 0), (0, 0, 82))
    pose(o, (0, 0, 0), (-20, 0, 0))
    pose(o, (8, 0, 6), (0, 47, 0), .74)
    ch = chaine([(-36, 14, -36), (-42, 16, -48), (-34, 20, -58), (-48, 28, -62), (-72, 40, -56)], 4.6, 1.7, "rouille2", 3)
    vue(52, 40)
    lumiere((1, .95, .86), 2.8, (.20, 1, .45), 9, (.35, 1, .65), 7, (.080, .11, .12))
    ic, im = photo(ch), photo(o)
    T = Toile()
    d = np.array((.74, .67))
    n = np.array((-d[1], d[0]))
    q = np.array((.30, .26))
    fond(T, (.003, .008, .013), (.012, .044, .054), (.05, .40, .24), q, 1.15, .9, 6, (43,))
    rayons(T, q + d * .3, (.35, 1.7, .8), .8, 4, 5, 1.1)
    for k, w in ((-.42, .055), (.42, .055), (-.66, .03), (.66, .03), (.05, .12)):
        I_, t, _ = trait([q - d * 1.6 + n * k * 1.1, q - d * .5 + n * k, q + d * .35 + n * k * .8], [.003, w, .004], 14)
        T.ajoute(np.clip(I_, 0, 1) ** 1.5 * t * .85, (.12, 1.1, .50))
    for R, k in ((.60, .55), (.38, .8)):
        anneau(T, q + d * (.55 - R), R, .05, AME_C, .42, k, int(R * 20), .8, 133)
    sujet(T, ic, (.3, 1.5, .7), (.3, 1.2, .6), .95, .7, 1.1)
    sujet(T, im, (.6, 2.3, 1.1), (.8, 2.2, 1.3), 1.45, .9, 1.15)
    p = proj([(40, -10, 40)])[0]
    halo(T, p, .16, (.8, 2.4, 1.3), .7, 1.4)
    etincelles(T, 46, p, 1.4, AME_C, 3, 222, .8, .006, .09, 2.0)
    fini(T, "p12_0")


def s1():
    """Lanterne : la flamme verte des noyes, tendue a qui veut rentrer."""
    base()
    prepare()
    o = HB.lanterne((0, 0, 0), 3.1)
    o += HB.chaine_([(0, 0, 58), (2, 0, 74), (0, 0, 96)], 6.5, "rouille2", .72, 6, 13)
    pose(o, (0, 0, -8), (0, 0, 14))
    pose(o, (0, 0, 0), (8, 11, 0), .98)
    vue(58, 34)
    lumiere((.92, 1, .94), 2.2, (.20, 1, .45), 9, (.35, 1, .65), 9, (.070, .105, .10))
    point((0, -34, -10), (.25, 1, .48), 30, 8)
    im = photo(o)
    T = Toile()
    c = proj([(0, 0, -8)])[0]
    fond(T, (.002, .007, .010), (.010, .042, .044), (.07, .58, .30), c, 1.25, .9, 7, "nuage")
    fumee(T, np.exp(-(np.hypot(X - c[0], (Y - c[1]) * 1.1) - .72) ** 2 / .06), (.004, .020, .020), (.10, .40, .26), 6, 2.0, (.0, 1), .8)
    rayons(T, c, (.45, 2.1, 1.0), 1.1, 4, 5, 1.2)
    halo(T, c, .62, (.18, 1.15, .52), .85, 1.6)
    ame(T, (-.72, .30), (-.40, -.55), .125, 3, .75)
    ame(T, (.74, .02), (.46, -.72), .105, 5, .65)
    sujet(T, im, (.6, 2.3, 1.1), (.7, 2.4, 1.3), 1.2, .85, 1.15)
    halo(T, c, .30, (.7, 2.3, 1.2), .75, 1.6)
    halo(T, c + (0, .02), .10, (2.0, 3.0, 2.3), .9, 1.6)
    etincelles(T, 60, c, 1.2, AME_C, 6, 90, .9, .0055, .05, 2.2, .3)
    fini(T, "p12_1")


def s2():
    """Coup de gaffe : l'ancre balaie, une lame d'eau noire part avec elle."""
    base()
    prepare()
    o = crin_(HB.ancre())
    o = [q for q in o if not (getV(q)[:, 2].mean() < 8 and math.hypot(*getV(q).mean(0)[:2]) > 4.5)]
    pose(o, (0, 0, -52), (0, 0, 90))
    pose(o, (0, 0, 0), (-16, 0, 0))
    pose(o, (-5, 0, -9), (0, -103, 0), .70)
    vue(60, 40)
    lumiere((1, .95, .86), 2.8, (.20, 1, .45), 8, (.35, 1, .65), 8, (.080, .11, .12))
    im = photo(o)
    T = Toile()
    fond(T, (.003, .009, .014), (.012, .046, .056), (.05, .36, .24), (.0, .0), 1.1, .9, 3, "spirale", 1.6)
    c = np.array((.80, .10))
    arc(T, c, 1.42, 92, 193, .95, EAU, .92, 0, 4, 1.45, 1.4, .95)
    arc(T, c, 1.06, 88, 190, .30, AMES, .92, 0, 8, 1.0, 1.2, .85)
    r = np.random.default_rng(6)
    L = []
    for i in range(30):                                                        # l'embrun se dechire au bord
        a = math.radians(r.uniform(104, 186))
        p = c + np.array((math.cos(a), math.sin(a) * .92)) * r.uniform(1.44, 1.56)
        u = np.array((math.cos(a + .9), math.sin(a + .9)))
        l = r.uniform(.10, .30)
        L.append(([p, p + u * l * .5, p + u * l], [.040, .032, .002]))
    feu(T, L, EAU, 9, .05, 1.0, 3.5, .5, .2, .9)
    sujet(T, im, (.6, 2.2, 1.1), (.8, 2.2, 1.3), 1.45, .9, 1.15)
    arc(T, c, 1.60, 112, 197, .09, AMES, .92, 0, 12, 1.1, .9, .8)
    etincelles(T, 90, (-.45, .35), 1.2, (.55, 1, .80), 5, 200, .9, .0075, .035, 2.0)
    fini(T, "p12_2")


def s3():
    """Rive des noyes : cinq murs d'eau morte se levent en cercle, des mains y poussent."""
    base()
    prepare()
    gemme("mur", (.004, .050, .050), (.030, .420, .270), (.50, 1.0, .72), 1.15, .045, .16, .9)
    mk("noye", (.030, .060, .052), .55, lo=.4, hi=2.2, edge=1.6, scale=.06, ao=8, cavity=.9)
    g = np.random.default_rng(3)
    murs, mains = [], []
    for i in range(5):
        a = math.radians(90 + i * 72 + 36)
        c, s = math.cos(a), math.sin(a)
        v = Vol((-31, -9, -6), (31, 9, 46), .85)
        cr = 28 + 6.5 * np.sin(v.X * .17 + i * 1.7) + 4.0 * np.sin(v.X * .41 + i) - .010 * v.X ** 2                # crete dechiquetee
        devant = s < -.9
        cr = cr - 9 * devant                                                   # le mur de devant laisse voir le centre
        ep = 5.6 * np.clip(1 - v.Z / 60, .3, 1)
        y0 = 3.4 * np.sin(v.X * .09 + i) + .0038 * np.clip(v.Z, 0, 99) ** 2 * 1.4
        D = np.maximum(np.maximum(np.abs(v.Y - y0) - ep, v.Z - cr), np.abs(v.X) - 26)
        P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
        D = np.broadcast_to(D, v.n) + 2.2 * fbm(P * (.09, .09, .030), 4, i).reshape(v.n) + 1.1 * np.abs(fbm(P * (.22, .22, .07), 3, i + 9).reshape(v.n))
        m = [v.mesh(D.astype(np.float32), M["mur"], 16000)]
        b = []
        for k in range(0 if devant else 3):                                    # bras qui sortent de la crete
            x = -16 + 15 * k + g.uniform(-3, 3)
            h = 26 + g.uniform(-3, 6)
            t = g.uniform(-.25, .25)
            b.append(tu([(x, 0, h - 12), (x + t * 6, -1, h), (x + t * 14, -1, h + 10)], [2.5, 2.1, 1.7], 7, "noye", 12))
            for f in range(4):
                q = -.6 + .4 * f + t
                b.append(tu([(x + t * 14, -1, h + 10), (x + t * 14 + math.sin(q) * 4, -1.4, h + 10 + math.cos(q) * 4), (x + t * 14 + math.sin(q) * 6.4, -3.6, h + 10 + math.cos(q) * 6.6)], [1.2, .85, .25], 5, "noye", 8))
        pose(m + b, (0, 0, 0), (0, 0, math.degrees(a) + 90))
        pose(m + b, (c * 45, s * 45, 0))
        murs += m
        mains += b
    vue(68, 40, 38, 0, (0, 0, 12))
    lumiere((.92, 1, .96), 2.2, (.20, 1, .45), 8, (.35, 1, .65), 8, (.060, .10, .10))
    point((0, 0, 14), (.22, 1, .48), 330, 10)
    im = photo(murs + mains)
    T = Toile()
    p = proj([(0, 0, 0)])[0]
    fond(T, (.002, .007, .011), (.010, .036, .046), (.05, .38, .22), p, 1.0, .9, 6, "nuage")
    q = np.hypot(X - p[0], (Y - p[1]) / .62)
    on = np.clip(.5 + bruit(np.cos(np.arctan2((Y - p[1]) / .62, X - p[0]) + q * 3) * 2, np.sin(np.arctan2((Y - p[1]) / .62, X - p[0]) + q * 3) * 2, 4, 5, z=q * 2.5) * 1.4, 0, 1)
    T.couvre(rampe(np.clip(.22 + .55 * on * np.exp(-(q / .75) ** 2) + .40 * np.exp(-(q / .28) ** 2), 0, 1), AMES), sstep(1.15, .85, q) * .9)      # l'eau noire tourne au centre
    for R, k in ((.80, .8), (.50, .7)):
        anneau(T, p, R, .035, AME_C, .62, k, int(R * 10), .8)
    halo(T, p, .30, (.6, 2.0, 1.0), .8, 1.5, .6)
    sujet(T, im, (.5, 1.9, 1.0), (.5, 1.9, 1.0), 1.30, .55, 1.25)
    k, t, _ = trait([p, p + (0, .5), p + (.02, 1.3)], [.10, .13, .20], 10)
    T.ajoute(np.clip(k, 0, 1) ** 1.3 * (1 - .7 * t) * .55, (.5, 2.0, 1.0))
    fumee(T, sstep(-.55, -.95, Y + .1 * bruit(X * 2, Y * 2, 3, 6)) * .8, (.003, .016, .018), (.08, .32, .22), 7, 2.2, (0, 1), .75)
    etincelles(T, 60, p, 1.2, AME_C, 6, 90, .9, .0055, .055, 2.2)
    fini(T, "p12_3")


SORTS = {"P": sP, "0": s0, "1": s1, "2": s2, "3": s3}

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p12_" + q for q in SORTS], "sorts_brannoc", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
