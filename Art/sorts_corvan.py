"""Les cinq icones de sorts de Corvan (256 x 256), dans la peinture de icones.py.

P Panache   0 Estoc   1 Voile de plumes   2 Passe   3 Envol final
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_corvan:P 0 1 2 3'   puis   'sorts_corvan:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_corvan as C_
import armes
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
AZUR = (.45, .70, 1.0)
CIEL = [(0, (.003, .008, .030)), (.25, (.016, .060, .26)), (.55, (.10, .38, 1.15)), (.82, (.60, 1.2, 2.1)), (1, (1.9, 2.4, 2.9))]
NUIT, BLEU, REFLET = C_.NUIT, C_.BLEU, C_.REFLET


def matieres_(lueur=1.0):
    base(iris=((.30, .62, 1.0), dict(glow=1, hi=1.8)), lueur=((.36, .66, 1.0), dict(glow=1, hi=1.8)), eclat=((1, 1, 1), dict(glow=1)))
    nacre("crin", lueur, .30)
    mk("argent_", (.40, .43, .52), .24, 1.0, lo=.5, hi=1.8, edge=1.9, scale=.05, ao=6, bump=.05, cavity=.9)
    mk("bec", (.060, .068, .100), .18, .35, lo=.55, hi=2.4, edge=2.0, scale=.05, ao=6, bump=.03, cavity=.9)
    mk("soie_r", (.46, .024, .034), .55, lo=.55, hi=1.7, edge=1.0, scale=.06, ao=7, bump=.08, cavity=.8)
    mk("cuir_r", (.36, .026, .032), .42, lo=.55, hi=1.8, edge=1.6, scale=.07, ao=6)
    mk("noir", (.012, .012, .020), .4)


def arme_corvan(large=1.0):
    """Sa vraie rapiere, debout, le plat de la lame vers nous ; large : lame epaissie pour rester lisible en petit."""
    armes.tissus()                                                               # vide le nuancier : on y remet le cuir et la soie
    mk("soie_r", (.46, .024, .034), .55, lo=.55, hi=1.7, edge=1.0, scale=.06, ao=7, bump=.08, cavity=.8)
    mk("cuir_r", (.36, .026, .032), .42, lo=.55, hi=1.8, edge=1.6, scale=.07, ao=6)
    o = C_.rapiere()
    pose(o, (0, 0, 0), (0, 0, 90))
    for q in o:
        P = getV(q)
        k = 1 + (large - 1) * np.clip((P[:, 2] - 24) / 10, 0, 1) * (np.abs(P[:, 0]) < 4)
        P[:, 0] *= k
        setV(q, P)
    return o


def plumes(c, d, L, w, seed=0, courbe=.08, c0=NUIT * .8, c1=BLEU * .85, haut=(0, -1, 0), n=14, accroc=1, lueur=0.0):
    return C_.plume(c, d, haut, L, w, courbe, c0, c1, n, accroc, seed, .20, lueur=lueur)


def fond_nuit(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.005, .007, .018), (.018, .032, .080), (.07, .20, .52), c, k, .85, seed, genre)


def p():
    """Panache : une aigrette de plumes noires dressee dans son bouclier de lune."""
    matieres_()
    g = np.random.default_rng(3)
    o = []
    for r_, (nb, ouv, L, w, y) in enumerate(((7, 1.02, 78, 8.6, 4), (6, .78, 64, 8.0, 0), (5, .52, 47, 7.2, -4))):
        for i in range(nb):
            a = ouv * ((i + .5) / nb * 2 - 1)
            d = (math.sin(a), 0, math.cos(a))
            o.append(plumes((math.sin(a) * 5, y, -40), d, L * (1 - .10 * abs(a)) * g.uniform(.95, 1.05), w, i + r_ * 10, .10, c1=REFLET * .75 if (i + r_) % 3 == 0 else BLEU * .85))
    o += [tu([(0, -2, -52), (0, -2, -38), (0, -2, -33)], [6.0, 8.6, 9.6], 18, "argent_"), tu([(0, -2, -47), (0, -2, -44)], 8.8, 18, "soie_r"), tu([(0, -2, -64), (0, -2, -52)], [1.0, 5.2], 14, "argent_")]
    o += [H.blob((0, -10.0, -38.5), (4.6, 3.2, 4.6), "lueur", sub=4)]
    a = np.linspace(0, TAU_, 33)
    o.append(tu(np.stack([np.cos(a) * 5.2, 0 * a - 10.4, -38.5 + np.sin(a) * 5.2], 1), 1.0, 8, "argent_"))
    pose(o, (0, 0, 4), (0, 10, 0), .96)
    vue(56, 32)
    lumiere((.96, .98, 1), 2.6, (.25, .55, 1), 9, (.70, .85, 1), 7, (.07, .085, .14))
    im = photo(o)
    T = Toile()
    fond_nuit(T, (0, .05), 1.35, 4)
    halo(T, (0, .08), .80, (.20, .55, 1.3), .75, 2.0)
    q = np.hypot(X, (Y - .02) * 1.0)                                              # bouclier : bulle nacree a facettes
    b = sstep(.92, .86, q) * sstep(.45, .92, q)
    h = np.abs(np.sin(X * 9 + Y * 5.2) * np.sin(X * 9 - Y * 5.2) * np.sin(Y * 10.4))
    T.ajoute(b * (.20 + .35 * h), (.25, .60, 1.3))
    anneau(T, (0, .02), .90, .040, AZUR, 1.0, 1.0, 3, .5)
    sujet(T, im, (.9, 1.7, 3.0), (1.1, 1.8, 3.0), 1.35, .85, 1.25)
    c = proj([(-6, -10, -33)])[0]
    halo(T, c, .16, (.8, 1.6, 2.8), .7, 1.6)
    arc(T, (0, .02), .90, 160, 40, .085, AZUR, 1.0, 0, 3, .85, 1.0, .5)
    etincelles(T, 34, (0, .0), 1.15, CIEL, 5, 90, .8, .0055, .05, 2.0, .5)
    fini(T, "p15_P")


def a0():
    """Estoc : la rapiere jaillit, le vent s'enroule autour de la lame."""
    matieres_()
    o = arme_corvan(2.1)
    pose(o, (0, 0, -52))
    pose(o, (0, 0, 0), (-18, 0, 0), .80)
    pose(o, (0, 0, 0), (0, 47, 0))
    vue(55, 38)
    lumiere((.96, .98, 1), 2.5, (.25, .55, 1), 9, (.80, .90, 1), 8, (.085, .10, .16))
    im = photo(o)
    T = Toile()
    u, n = np.array((math.sin(math.radians(47)), math.cos(math.radians(47)))), np.array((-math.cos(math.radians(47)), math.sin(math.radians(47))))
    fond(T, (.005, .007, .018), (.018, .032, .080), (.08, .22, .55), tuple(u * .4), 1.3, .85, 6, (43,))
    L = []
    g = np.random.default_rng(4)
    for i in range(8):                                                           # sillage
        q = n * g.uniform(-.24, .24) + u * g.uniform(-.1, .5)
        L.append(([q, q - u * .5 + n * g.normal() * .05, q - u * 1.0 + n * g.normal() * .10, q - u * 1.7], [.02, .06, .05, .01]))
    feu(T, L, CIEL, 4, .06, .75, 2.0, .5, .5, .7)
    for i, (t, R) in enumerate(((.02, .46), (.30, .36), (.56, .24))):              # tourbillon : derriere la lame
        arc(T, tuple(u * t), R, 175, 5, .12, CIEL, .42, 47 - 90, 3 + i, .8, 1.1, .8)
    sujet(T, im, (.9, 1.7, 3.0), (1.3, 1.9, 3.0), 1.15, .85, 1.3)
    for i, (t, R) in enumerate(((.02, .46), (.30, .36), (.56, .24))):              # puis devant
        arc(T, tuple(u * t), R, -5, -175, .12, CIEL, .42, 47 - 90, 7 + i, 1.0, 1.2, .85)
    f = proj([np.array((0, 0, 76 * .80)) @ rot(-18, 0, 0).T @ rot(0, 47, 0).T])[0]
    halo(T, f, .30, (.7, 1.4, 2.6), .8, 1.5)
    halo(T, f, .07, (3, 3, 3), 1.5, 1.6)
    for q, l in ((47, .5), (137, .42), (227, .42), (317, .42)):
        d = np.array((math.cos(math.radians(q)), math.sin(math.radians(q))))
        k, _, _ = trait([f, f + d * l], [.022, .001], 2)
        T.ajoute(np.clip(k, 0, 1) ** .8 * 1.4, (1.5, 2.1, 2.9))
    etincelles(T, 46, tuple(f), 1.0, CIEL, 6, None, .5, .0055, .08, 2.2)
    fini(T, "p15_0")


def a1():
    """Voile de plumes : un mur courbe de plumes dressees, les fleches s'y brisent."""
    matieres_()
    mk("bois_", (.28, .16, .080), .7, lo=.5, hi=1.7, edge=1.3, scale=.06, ao=6)
    mk("fer_", (.34, .34, .38), .3, .9, lo=.5, hi=1.8, edge=1.8, scale=.05, ao=6)
    g = np.random.default_rng(5)
    o = []
    for r_, (nb, L, w, R, z0) in enumerate(((13, 74, 7.4, 66, -46), (12, 58, 7.0, 62, -50), (11, 40, 6.4, 58, -54))):
        for i in range(nb):
            a = 1.02 * ((i + .5 + .25 * (r_ % 2)) / nb * 2 - 1)
            p_ = (math.sin(a) * R, R - math.cos(a) * R - 6 * r_, z0)
            d = (math.sin(a) * .30 + g.normal() * .03, -.10, 1)
            o.append(plumes(p_, d, L * g.uniform(.93, 1.07) * (1 - .10 * abs(a)), w, i + 20 * r_, .10, haut=(-math.sin(a) * .4, -1, 0), c1=REFLET * .75 if (i * 2 + r_) % 5 == 0 else BLEU * .8))
    f = []
    for (x, z, a, l) in ((-22, 20, -20, 46), (17, 2, 26, 50), (-4, -20, 4, 44)):      # fleches, pointe contre le voile
        d = np.array((math.sin(math.radians(a)) * .55, 1.0, .10))
        d /= np.linalg.norm(d)
        p_ = np.array((x, -20.0, z))
        f += [tu([p_ - d * l, p_ - d * 4], 1.15, 8, "bois_"), tu([p_ - d * 6, p_ - d * 4.5, p_ + d * 3], [.5, 3.0, .1], 6, "fer_", None, False)]
        for k in range(3):
            q = TAU_ * k / 3 + a
            h = np.cross(d, (0, 0, 1)) * math.cos(q) + np.array((0, 0, 1)) * math.sin(q)
            f.append(plumes(p_ - d * (l - 10), -d + h * .25, 13, 2.6, 3, 0, (.40, .03, .03), (.75, .10, .08), tuple(np.cross(h, d)), 7, 0))
    vue(56, 34, 6, 0, (0, 0, -8))
    lumiere((.96, .98, 1), 2.6, (.25, .55, 1), 9, (.70, .85, 1), 7, (.07, .085, .14))
    im, if_ = photo(o), photo(f)
    T = Toile()
    fond_nuit(T, (0, .3), 1.35, 7, "rayons")
    halo(T, (0, .25), .85, (.18, .50, 1.25), .8, 2.0)
    sujet(T, im, (.9, 1.7, 3.0), (1.1, 1.8, 3.0), 1.30, .8, 1.25)
    for (x, z) in ((-22, 20), (17, 2), (-4, -20)):                                  # ondes d'arret
        c = proj([(x, -20, z)])[0]
        for R, k in ((.10, 1.0), (.19, .6), (.29, .35)):
            anneau(T, c, R, .018, AZUR, .92, k, 3, .3)
        halo(T, c, .16, (.6, 1.3, 2.6), .7, 1.5)
    sujet(T, if_, (2.2, 1.2, .9), (1.6, 1.5, 1.8), 1.25, .9, 1.2)
    for i, (x, z) in enumerate(((-22, 20), (17, 2), (-4, -20))):
        c = proj([(x, -20, z)])[0]
        halo(T, c, .05, (3, 3, 3), 1.2, 1.6)
        etincelles(T, 16, tuple(c), .42, CIEL, 4 + i, None, .5, .0055, .07, 2.4, .1)
    fini(T, "p15_1")


def tete_(monocle=True):
    """Sa vraie tete, de profil vers la droite ; l'oeil a l'origine."""
    from atelier import E0
    v, T = C_.tete_corbeau()
    for q in T:
        P = getV(q) - E0 - (0, -2, 0)
        setV(q, np.stack([-P[:, 1], -P[:, 0], P[:, 2]], 1))                         # le bec (-Y) part vers +X ; son flanc gauche (monocle) vers nous
        q.data.flip_normals()
    return T


def a2():
    """Passe : le corbeau file, bec en avant, a travers une silhouette qui se defait."""
    matieres_()
    o = tete_()
    g = np.random.default_rng(6)
    for i in range(64):                                                          # le corps n'est deja plus que plumes au vent
        a, x_ = g.uniform(0, TAU_), g.uniform(-20, 5)
        r = 6.6 + .12 * abs(x_)
        p_ = (x_, math.cos(a) * r * .9, -10.5 + .10 * x_ + math.sin(a) * r * .9)
        o.append(plumes(p_, (-1, math.cos(a) * .10, g.normal() * .10 - .22), g.uniform(12, 22), g.uniform(1.8, 2.8), i, .06 * g.normal(), haut=(0, math.cos(a), math.sin(a) + .01), n=9, c0=NUIT * .8, c1=BLEU * (.9 if i % 4 == 0 else .6)))
    pose(o, (0, 0, 0), (0, 0, 14), 1.0)
    pose(o, (0, 0, 0), (0, 8, 0), 1.62)
    pose(o, (3, 0, -4))
    vue(55, 34)
    lumiere((.96, .98, 1), 1.5, (.25, .55, 1), 7, (.70, .85, 1), 5, (.06, .075, .13))
    im = photo(o)
    T = Toile()
    fond(T, (.005, .007, .018), (.018, .032, .080), (.08, .22, .55), (.3, .1), 1.3, .9, 6, (-6,))
    corps = np.zeros((S, S), np.float32)                                          # la silhouette traversee : tete, torse, epaules
    corps = sstep(1.05, .95, np.hypot((X - .30) / .185, (Y - .70) / .225))        # tete, puis cou, epaules tombantes et bras
    l_ = np.interp(Y, [-1.0, -.55, -.10, .12, .25, .34, .40, .56], [.40, .47, .53, .52, .44, .24, .10, .085])
    corps = np.maximum(corps, sstep(.015, -.015, np.abs(X - .30) - l_) * (Y < .56))
    for s_ in (1, -1):                                                           # le jour entre le bras et le torse
        corps = corps * (1 - sstep(.030, .010, np.abs(np.abs(X - .30) - .33 - .03 * (Y + .5))) * sstep(-.08, -.16, Y))
    corps = flou(corps, 3)
    t = (Y + .16 + .10 * X)
    fente = sstep(.17, .28, np.abs(t) + .10 * bruit(X * 4, Y * 4, 3, 4))              # une breche a hauteur de coeur
    corps = corps * fente * np.clip(.80 + .8 * (.5 + bruit(X * 3 - Y, Y * 9, 4, 5)), 0, 1)
    T.couvre((.330, .022, .030), corps * .95)
    b = np.clip(corps - flou(corps, 6), 0, 1)
    T.ajoute(b * 2.4, (1.9, .20, .18))
    L = []
    for i in range(12):
        y = g.uniform(-.55, .55)
        L.append(([(.55, y * .35), (.0, y * .7), (-.6, y * 1.0 + g.normal() * .05), (-1.4, y * 1.25)], [.03, .08, .07, .02]))
    feu(T, L, CIEL, 5, .06, .7, 2.0, .3, .5, .75)
    sujet(T, im, (.8, 1.6, 2.9), (1.0, 1.7, 2.8), 1.05, .85, 1.35)
    for y, a, b_, w, c in ((-0.12, -1.0, 1.05, .020, (1.2, 1.9, 2.8)), (-0.34, -.9, .95, .012, (.8, 1.5, 2.6)), (0.08, -1.0, .7, .008, (.8, 1.5, 2.6)), (-0.58, -1.0, .6, .008, (.8, 1.5, 2.6))):
        q, t_, _ = trait([(a, y + .10), ((a + b_) / 2, y + .03), (b_, y - .08)], [.002, w, .002], 14)
        T.ajoute(flou(np.clip(q, 0, 1), 4) * .7 * (1 - .8 * im.a), c)
        T.ajoute(np.clip(q, 0, 1) * 1.1 * (1 - .8 * im.a), c)
    c = proj([(np.array((0, -7, 0)) @ rot(0, 0, 14).T @ rot(0, 8, 0).T) * 1.62 + (3, 0, -4)])[0]
    halo(T, c, .06, (.6, 1.4, 2.8), .55, 1.6)
    etincelles(T, 44, (.45, 0), 1.0, [(0, (.03, .002, .004)), (.25, (.25, .02, .03)), (.55, (1.0, .09, .10)), (.82, (1.9, .5, .4)), (1, (2.8, 1.8, 1.6))], 5, 0, .9, .006, .09, 2.2)
    fini(T, "p15_2")


def aile(s, g, k=1.0):
    """Une aile ouverte, face a nous : primaires en eventail, secondaires, couvertures."""
    o = []
    A = spline(np.array([(5, 3, -8), (20, 3, 6), (33, 2, 16), (44, 2, 16)], float), 40)
    for rang, (nb, l0, l1, w, y) in enumerate(((13, 28, 60, 5.4, 5), (11, 19, 40, 4.8, 1), (10, 12, 24, 4.2, -3), (8, 8, 14, 3.4, -6))):
        for i in range(nb):
            t = (i + .5) / nb
            c = A[int(t * 39)]
            a = math.radians(-78 + 118 * t ** 1.15)                                 # du bas vers l'exterieur, puis le haut
            d = (math.cos(a) * s, 0, math.sin(a))
            L = l0 + (l1 - l0) * math.sin(min(1, t * 1.05) * PI * .62)
            o.append(plumes((c[0] * s, y, c[2]), d, L * g.uniform(.95, 1.05) * k, w * (1 - .15 * t), i + rang * 20, .06 * s, c1=REFLET * .75 if (i + rang) % 4 == 0 else BLEU * .85))
    return o


def a3():
    """Envol final : ailes grandes ouvertes, la rapiere monte vers le ciel."""
    matieres_()
    g = np.random.default_rng(8)
    ai = aile(1, g) + aile(-1, g)
    ar = arme_corvan(2.6)
    pose(ar, (0, -12, -36), (0, 0, 0), .78)
    pose(ai, (0, 0, -6), (0, 0, 0), .98)
    vue(56, 34, -6, 0, (0, 0, 2))
    lumiere((.96, .98, 1), 3.0, (.25, .55, 1), 10, (.80, .90, 1), 10, (.10, .12, .19))
    ia, ir = photo(ai), photo(ar)
    T = Toile()
    c = np.array((0, .55))
    fond_nuit(T, tuple(c), 1.6, 5, "rayons")
    rayons(T, c, (.35, .85, 1.8), 1.2, 4, 6, 1.3)
    halo(T, c, .75, (.25, .65, 1.5), .8, 1.7)
    g = np.random.default_rng(3)
    L = []
    for i in range(9):                                                           # colonne d'air qui monte
        x = g.uniform(-.40, .40)
        L.append(([(x * .5, -.2), (x * .9, -.55), (x * 1.4, -.9), (x * 2, -1.3)], [.03, .08, .08, .03]))
    feu(T, L, CIEL, 5, .05, .7, 2.2, .3, .6, .7)
    sujet(T, ia, (.9, 1.7, 3.0), (1.1, 1.8, 3.0), 1.40, .8, 1.25)
    sujet(T, ir, (1.0, 1.8, 3.0), (1.4, 2.0, 3.0), 1.15, .95, 1.3)
    f = proj([(0, -12, 128 * .78 - 36)])[0]
    f = np.array((f[0], min(f[1], .86)))
    halo(T, f, .32, (.7, 1.4, 2.6), .9, 1.5)
    halo(T, f, .08, (3, 3, 3), 1.4, 1.6)
    for q, l in ((0, .55), (180, .55), (270, .8)):
        d = np.array((math.cos(math.radians(q)), math.sin(math.radians(q))))
        k, _, _ = trait([f, f + d * l], [.020, .001], 2)
        T.ajoute(np.clip(k, 0, 1) ** .8 * 1.2, (1.5, 2.1, 2.9))
    etincelles(T, 50, (0, -.2), 1.2, CIEL, 6, 90, .7, .0055, .09, 2.2)
    fini(T, "p15_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p15_P", "p15_0", "p15_1", "p15_2", "p15_3"], "sorts_p15", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
