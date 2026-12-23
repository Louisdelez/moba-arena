"""Les cinq icones de Nerys (256 x 256) : P Eclats d'etoile, A Pose d'etoile, Z Main du ciel, E Vent solaire, R Conjonction.

Lancer : pool.ps1 -Max 2 'sorts_nerys:p7_P p7_0 p7_1' 'sorts_nerys:p7_2 p7_3'      puis 'sorts_nerys:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
ASTRE = (.34, .38, 1.0)
CIEL = [(0, (.006, .006, .035)), (.28, (.040, .045, .34)), (.55, (.24, .28, 1.35)), (.82, (.95, 1.05, 2.5)), (1, (2.2, 2.3, 3.0))]
OR_F = (1.0, .66, .24)


def fini(T, nom):
    """Nuit plus profonde, indigo plus franc que le reglage commun."""
    l = T.C.mean(2)[..., None]
    T.C = np.maximum(l + (T.C - l) * 1.22, 0)
    I.fini(T, nom, expo=.66, lueur=.30, contraste=.95, sat=1.18)


def matieres_():
    base()
    gemme("astre", (.020, .022, .24), (.18, .22, 1.0), (.86, .90, 1), 2.0, .050, .14, .5)
    mk("coeur_", (.86, .90, 1.0), .3, emis=2.0, lo=.8, hi=1.2, edge=0, cavity=.1, ao=3)
    mk("laiton", (.62, .36, .10), .24, 1.0, lo=.28, hi=2.0, edge=1.8, scale=.06, ao=8, bump=.10, bump_scale=.4, cavity=.9)
    roche("nuitr", (.050, .052, .095))


def etoile(R, r, e, n=5, mat="astre", tour=0.0):
    """Etoile taillee a facettes, dans le plan (x, z)."""
    V = [(0, -e, 0), (0, e, 0)]
    for i in range(2 * n):
        a = tour + i * PI / n
        q = R if i % 2 == 0 else r
        V.append((math.sin(a) * q, 0, math.cos(a) * q))
    m = 2 * n
    F = [(0, 2 + i, 2 + (i + 1) % m) for i in range(m)] + [(1, 2 + (i + 1) % m, 2 + i) for i in range(m)]
    o = mesh("etoile", np.array(V, float), F, M[mat], False)
    return o


def eclat_(T, p, r, k=1.0, tour=0.0, coul=(1.5, 1.7, 3.0)):
    """Croix de lumiere a quatre branches."""
    for i, l in enumerate((1.0, .62, 1.0, .62)):
        a = tour + i * PI / 2
        u = np.array((math.sin(a), math.cos(a)))
        q, _, _ = trait([p, np.asarray(p) + u * r * l], [r * .060, .001], 2)
        T.ajoute(np.clip(q, 0, 1) ** .8 * 1.5 * k, coul)
    halo(T, p, r * .24, (1.5, 1.7, 3.0), .85 * k, 1.6)


def constell(T, P, L, w=.006, k=1.0):
    """Etoiles reliees d'un fil d'or."""
    for a, b in L:
        a, b = np.array(P[a], float), np.array(P[b], float)
        q, _, _ = trait([a + (b - a) * .10, b - (b - a) * .10], [w, w], 2)
        T.ajoute(np.clip(q, 0, 1) * .9 * k, (1.4, .90, .32))
    for i, p in enumerate(P):
        eclat_(T, np.array(p, float), (.13, .09, .11)[i % 3], .8 * k)


def p7_P():
    """Eclats d'etoile : l'etoile se brise, ses morceaux filent."""
    matieres_()
    g = np.random.default_rng(4)
    o, V = [], []
    for i in range(5):                                                         # cinq branches qui s'ecartent
        a = i * 2 * PI / 5 + .10
        u = np.array((math.sin(a), 0, math.cos(a)))
        v = np.array((math.cos(a), 0, -math.sin(a)))
        d = u * (13 + 5 * (i % 2)) + (0, -4 * (i % 3), 0)
        P = np.array([(0, 0, 0), u * 44, u * 15 + v * 11.5, u * 15 - v * 11.5, u * 13 + (0, -11, 0), u * 13 + (0, 11, 0)], float)
        q = mesh("branche", P + d, [(4, 1, 2), (4, 3, 1), (5, 2, 1), (5, 1, 3), (0, 4, 2), (0, 3, 4), (0, 2, 5), (0, 5, 3)], M["astre"], False)
        o.append(place(q, (0, 0, 0), (g.normal() * 7, g.normal() * 7, 0)))
        V.append((d + u * 24, u))
    for i in range(16):
        a, l = g.uniform(0, 2 * PI), g.uniform(26, 60)
        s = g.uniform(2.5, 6.5)
        q = etoile(s * 1.5, s * .6, s * .6, 3)
        o.append(place(q, (math.sin(a) * l, g.uniform(-26, 10), math.cos(a) * l), tuple(g.uniform(0, 360, 3))))
    vue(56, 36)
    lumiere((.95, .96, 1), 2.6, (.35, .40, 1), 9, (1, .70, .30), 7, (.08, .085, .15))
    point((0, -10, 0), (.55, .60, 1), 60, 5)
    im = photo(o)
    T = Toile()
    fond(T, (.005, .005, .020), (.030, .024, .110), (.16, .18, .95), (0, 0), 1.2, .90, 4, "rayons")
    rayons(T, (0, 0), (.8, .95, 2.6), 1.3, 6, 6, 1.3)
    anneau(T, (0, 0), .70, .05, ASTRE, 1.0, .9, 3)
    for c, u in V:
        a, b = proj([c - u * 26])[0], proj([c + u * 4])[0]
        q, t, _ = trait([a, (a + b) / 2, b], [.004, .075, .03], 10)
        T.ajoute(rampe(np.clip(q, 0, 1) * (1 - .5 * t), CIEL) * sstep(0, .3, q)[..., None] * .7)
    sujet(T, im, (.9, 1.0, 2.8), (2.4, 1.6, .8), 1.15, .85, 1.3)
    eclat_(T, np.array((0, 0)), .62, 1.0, .35)
    halo(T, (0, 0), .30, (.6, .7, 2.6), .6)
    etincelles(T, 70, (0, 0), 1.3, CIEL, 6, None, .5, .006, .11, 2.4, .3)
    fini(T, "p7_P")


def p7_0():
    """Pose d'etoile : une etoile a cinq branches se plante au sol, dans un cercle grave."""
    matieres_()
    s = sol(7, "nuitr", R=(20, 42, 68, 98), N=(8, 12, 17, 22), h=12, leve=7, creux=3)
    e = etoile(35, 15.5, 11)
    pose([e], (0, 0, 33), (0, 0, 0), 1.0)
    pose([e], (0, 0, 0), (-8, 0, 16))
    b = [tu(np.stack([np.cos(q) * R, np.sin(q) * R, 0 * q + 4.5], 1), w, 8, "laiton") for q in [np.linspace(0, 2 * PI, 65)] for R, w in ((44, 1.5), (52, .8))]
    for i in range(24):
        a = i * PI / 12
        b.append(tu([(math.cos(a) * 45, math.sin(a) * 45, 4.6), (math.cos(a) * 51, math.sin(a) * 51, 4.6)], .7 if i % 3 else 1.4, 6, "laiton"))
    vue(56, 40, 24, 0, (0, 0, 24))
    lumiere((.95, .96, 1), 2.2, (.35, .40, 1), 8, (1, .72, .32), 8, (.07, .075, .13))
    point((0, -6, 14), (.35, .42, 1), 240, 7)
    point((0, 24, 12), (.35, .42, 1), 200, 8)
    fs, im = photo(s + b), photo([e])
    T = Toile()
    p, c = proj([(0, 0, 4)])[0], proj([(0, 0, 33)])[0]
    fond(T, (.005, .005, .020), (.028, .022, .100), (.15, .17, .90), c, 1.2, .90, 9, (88,))
    q, t, _ = trait([c + (.02, 1.4), c + (.01, .6), p], [.34, .22, .17], 12)                                                      # la colonne par ou elle est tombee
    T.ajoute(np.clip(q, 0, 1) ** 1.3 * (.35 + .5 * t), (.50, .58, 2.2))
    sujet(T, fs, (.7, .8, 2.4), (.7, .8, 2.4), 1.0, .4, 1.2)
    halo(T, p, .50, (.7, .85, 2.8), 1.0, 1.5, .42)
    anneau(T, p, .66, .05, ASTRE, .44, 1.0, 5)
    sujet(T, im, (1.2, 1.4, 3.0), (2.4, 1.9, 1.4), 1.25, .9, 1.4)
    eclat_(T, c + (-.10, .16), .34, .9)
    halo(T, c, .46, (.6, .7, 2.6), .55)
    etincelles(T, 60, p, 1.4, CIEL, 5, 90, .5, .006, .08, 2.3)
    fini(T, "p7_0")


def main_(v, k=1.0):
    """Main gauche ouverte, paume vers nous, doigts en serre."""
    v.add(ell((0, 0, 0), (17.0, 7.5, 18.0)), 1)
    v.add(ell((-12, -4, -7), (8.5, 7, 11), rot(0, 28, 0)), 4)
    v.add(limb([(0, 2, -14), (0, 4, -30), (0, 6, -56)], [11.5, 9.5, 12.5]), 5)
    for x, a, l in ((-13, -21, 34), (-4.6, -6, 39), (4.6, 7, 37), (13, 21, 30)):
        d = np.array((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
        p = np.array((x, 0, 14.0))
        v.add(limb([p - d * 5, p + d * l * .36 + (0, 1.5, 0), p + d * l * .74 + (0, -5.5, 0), p + d * l * .96 + (0, -16, 0)], [5.2, 5.0, 4.3, 2.9], 22), 2.4)
    v.add(limb([(-14, -3, -8), (-27, -8, 2), (-32, -14, 13), (-30, -21, 23)], [6.2, 5.4, 4.6, 3.0], 22), 3.5)
    return v


def p7_1():
    """Main du ciel : une main geante d'etoiles, bardee d'or, se referme sur sa proie."""
    matieres_()
    gemme("ciel_", (.012, .012, .10), (.085, .095, .62), (.70, .74, 1), 1.3, .075, .30, 1.2)
    v = main_(Vol((-48, -34, -62), (44, 20, 60), .8))
    o = [v.mesh(np.broadcast_to(v.D, v.n).astype(np.float32).copy(), M["ciel_"], 90000)]
    b = []
    for z, r in ((-34, 12.4), (-41, 13.4), (-52, 15.0)):                       # bracelets
        a = np.linspace(0, 2 * PI, 41)
        b.append(tu(np.stack([np.cos(a) * r, 4.5 + np.sin(a) * r * .98, 0 * a + z], 1), 2.2 if z != -41 else 1.2, 8, "laiton"))
    for x, a, l in ((-13, -21, 34), (-4.6, -6, 39), (4.6, 7, 37), (13, 21, 30)):       # bagues d'or au milieu des doigts
        d = np.array((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
        w = np.cross(d, (0, 1, 0))
        c = np.array((x, 0, 14.0)) + d * l * .36 + (0, 1.2, 0)
        q = np.linspace(0, 2 * PI, 25)
        b.append(tu(c + np.outer(np.cos(q) * 5.7, w) + np.outer(np.sin(q) * 5.7, (0, 1, 0)), 1.25, 7, "laiton"))
    e = etoile(12, 5, 6, 4)
    pose([e], (1, -13, 0), (0, 0, 0))
    a = o + b + [e]
    pose(a, (0, 0, 0), (12, 0, 0))
    pose(a, (3, 0, -3), (0, 14, 0), .98)
    vue(54, 32)
    lumiere((.95, .96, 1), 2.6, (.35, .40, 1), 10, (1, .72, .32), 9, (.08, .085, .16))
    point((2, -34, -2), (.45, .52, 1), 26, 5)
    im = photo(a)
    T = Toile()
    fond(T, (.005, .005, .020), (.028, .022, .105), (.16, .16, .85), (0, .1), 1.15, .90, 6, "spirale", 1.5)
    halo(T, (0, .05), .70, (.35, .40, 1.8), .8)
    constell(T, [(-.82, .72), (-.58, .88), (-.86, .30), (.80, .80), (.90, .42), (.74, .08), (-.80, -.40), (.86, -.52)], [(0, 1), (0, 2), (3, 4), (4, 5)], .005, .8)
    sujet(T, im, (1.0, 1.2, 3.0), (2.6, 1.7, .8), 1.25, .9, 1.35)
    p = proj([getV(e).mean(0)])[0]
    eclat_(T, p, .30, .9)
    halo(T, p, .26, (.5, .6, 2.5), .5)
    r = np.random.default_rng(3)                                               # etoiles prises dans la chair de la main
    m = flou(im.a, 6)
    n = 0
    while n < 26:
        q = r.uniform(-.9, .9, 2)
        i, k = int((q[1] + 1) / 2 * S), int((q[0] + 1) / 2 * S)
        if m[i, k] > .92:
            eclat_(T, q, r.uniform(.025, .065), .7)
            n += 1
    for k in range(3):
        arc(T, (0, .02), .96 - .10 * k, 200 + 118 * k, 320 + 118 * k, .06, ASTRE, .9, 10, k, .75, .8, .55)
    etincelles(T, 44, (0, 0), 1.3, CIEL, 8, None, .5, .0055, .06, 2.2, .5)
    fini(T, "p7_1")


def p7_2():
    """Vent solaire : le disque d'or souffle ses rayons, tout est repousse."""
    matieres_()
    a = np.linspace(0, 2 * PI, 73)
    c = np.array((-34.0, 0, -4.0))
    o = [place(lathe([(.1, -7), (10, -6.4), (17, -3.4), (20.5, 0), (17, 3.0), (10, 5), (.1, 5)], 48, M["laiton"]), (0, 0, 0), (90, 0, 0))]
    o.append(tu(np.stack([np.cos(a) * 24, 0 * a, np.sin(a) * 24], 1), 2.2, 10, "laiton"))
    o.append(H.blob((0, -4.5, 0), (9.5, 6, 9.5), "astre", sub=5))
    for i in range(16):
        q = i * PI / 8
        l = 41 if i % 2 == 0 else 33
        d, n = np.array((math.cos(q), 0, math.sin(q))), np.array((-math.sin(q), 0, math.cos(q)))
        if i % 2 == 0:
            o.append(tu([d * 25, d * 31, d * l], [3.8, 3.0, .15], 5, "laiton", 12, False))
        else:
            o.append(tu([d * 25, d * 29 + n * 3.0, d * 34 - n * 2.0, d * (l + 6) + n * 1.0], [2.4, 2.6, 1.7, .15], 6, "laiton", 20))
    pose(o, tuple(c), (0, 0, 0), .96)
    pose(o, (0, 0, 0), (0, 0, 22))
    pose(o, (3, 0, 0), (0, 0, 0))
    e = cailloux(20, (34, 0, 4), 40, 5.5, 5, "nuitr", r0=.2)
    vue(56, 38)
    lumiere((1, .96, .88), 2.7, (.40, .45, 1), 9, (.45, .50, 1), 10, (.08, .085, .15))
    point((2, -24, -2), (.40, .46, 1), 40, 6)
    im, ie = photo(o), photo(e)
    T = Toile()
    p = proj([(-28, 0, -4)])[0]
    fond(T, (.005, .005, .020), (.028, .024, .110), (.20, .20, .95), p, 1.2, 1.0, 6, "rayons")
    rayons(T, p, (.9, 1.05, 2.8), 1.3, 3, 6, 1.6)
    r = np.random.default_rng(6)
    L = []
    for i in range(13):                                                        # nappes de vent
        q = math.radians(-52 + i * 104 / 12)
        d, n = np.array((math.cos(q), math.sin(q))), np.array((-math.sin(q), math.cos(q)))
        s = .10 * r.choice((-1, 1))
        l = r.uniform(1.25, 1.75)
        L.append(([p + d * .34, p + d * l * .45 + n * s, p + d * l * .75 - n * s * .8, p + d * l + n * s], [.030, .070 * r.uniform(.6, 1.2), .050, .004]))
    feu(T, L, CIEL, 4, .07, .85, 2.2, .45, .6, .85)
    for R, k in ((.86, .8), (1.18, .9), (1.52, .8)):
        arc(T, tuple(p), R, -50, 52, .13, ASTRE, 1.0, 0, int(R * 10), .9, 1.0, .75)
    sujet(T, ie, (1.4, 1.6, 3.0), None, 1.0, .5, 1.1)
    sujet(T, im, (1.0, 1.2, 3.0), (2.2, 1.7, 1.2), 1.15, .9, 1.35)
    halo(T, p + (.02, .01), .22, (1.0, 1.15, 2.9), .9, 1.5)
    halo(T, p + (.02, .01), .09, (2.6, 2.7, 3.0), 1.0, 1.6)
    etincelles(T, 80, p, 1.7, CIEL, 7, 0, .55, .006, .13, 2.4, .3)
    fini(T, "p7_2")


def p7_3():
    """Conjonction : les astres s'alignent dans l'astrolabe et le ciel s'abat."""
    matieres_()
    o = []
    a = np.linspace(0, 2 * PI, 97)
    for R, w, r in ((47, 2.4, (0, 0, 0)), (39, 1.4, (0, 0, 28)), (31, 1.8, (0, 0, -34))):
        o.append(place(tu(np.stack([np.cos(a) * R, 0 * a, np.sin(a) * R], 1), w, 10, "laiton"), (0, 0, 0), r))
    for i in range(36):
        q = i * PI / 18
        l = 5.5 if i % 3 == 0 else 3
        o.append(tu([(math.cos(q) * 45, -1.6, math.sin(q) * 45), (math.cos(q) * (45 - l), -1.6, math.sin(q) * (45 - l))], .9 if i % 3 == 0 else .55, 6, "laiton"))
    for i in range(8):
        q = i * PI / 4 + PI / 8
        o.append(tu([(math.cos(q) * 47, 0, math.sin(q) * 47), (math.cos(q) * 52, 0, math.sin(q) * 52), (math.cos(q) * 60, 0, math.sin(q) * 60)], [3.0, 2.8, .1], 5, "laiton", 10, False))
    pose(o, (0, 14, 2), (0, 0, 0), .98)
    e = etoile(33, 9.5, 11, 4, "astre")
    e2 = etoile(20, 8, 8, 4, "astre", PI / 4)
    c = [pose([etoile(s, s * .42, s * .5, 4, "astre", t)], (x, -8, z))[0] for x, z, s, t in ((-31, 31, 12, .5), (31, 31, 12, -.5), (-31, -29, 12, -.5), (31, -29, 12, .5), (0, 45, 9, 0), (0, -43, 9, 0), (-44, 1, 9, 0), (44, 1, 9, 0))]
    pose([e, e2], (0, -10, 2))
    vue(58, 34)
    lumiere((1, .96, .90), 2.7, (.35, .40, 1), 9, (.45, .50, 1), 9, (.08, .085, .15))
    point((0, -34, 2), (.40, .46, 1), 16, 6)
    point((0, 6, 2), (.40, .46, 1), 90, 6)
    ia, ie = photo(o), photo([e, e2] + c)
    T = Toile()
    p = proj([(0, -10, 2)])[0]
    fond(T, (.005, .004, .020), (.034, .022, .115), (.20, .18, 1.0), p, 1.25, .95, 3, "rayons")
    rayons(T, p, (.9, 1.05, 2.9), 1.5, 4, 6, 1.5)
    halo(T, p, .62, (.45, .50, 2.2), .8)
    sujet(T, ia, (1.0, 1.2, 3.0), (2.4, 1.8, 1.2), 1.2, .85, 1.3)
    for q in c:                                                                # chaque etoile tire vers le centre
        b = proj([getV(q).mean(0)])[0]
        k, t, _ = trait([b, (b + p) / 2, p], [.030, .016, .034], 8)
        T.ajoute(rampe(np.clip(k, 0, 1) * (.5 + .5 * t), CIEL) * sstep(0, .4, k)[..., None] * .8)
        halo(T, b, .12, (.8, .95, 2.8), .8)
    sujet(T, ie, (1.4, 1.6, 3.0), (2.0, 2.0, 3.0), 1.3, .7, 1.4)
    eclat_(T, p, .95, .8)
    eclat_(T, p, .50, .55, PI / 4)
    halo(T, p, .08, (3, 3, 3), 1.1, 1.6)
    etincelles(T, 70, p, 1.35, CIEL, 9, None, .5, .006, .10, 2.4, .4)
    fini(T, "p7_3")


if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p7_P", "p7_0", "p7_1", "p7_2", "p7_3"], "sorts7", 5)
            continue
        try:
            globals()[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
