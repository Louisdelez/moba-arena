"""Les cinq icones de sorts de Ferrante (256 x 256).

P Vieux fer   0 Ecrasement   1 Carapace   2 Main vide   3 Champ clos
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_ferrante:P 0 1 2 3'   puis   'sorts_ferrante:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from icones import *
from icones import H, M, PI, S, X, Y
import icones as I
from sorts_theodule import TAU_, eclat_, figure, lance, morceaux, ombre_chinoise, recadre

VIOLET = (.66, .30, 1.0)
AME = [(0, (.008, .002, .024)), (.25, (.070, .018, .24)), (.55, (.42, .12, 1.15)), (.82, (1.25, .62, 2.3)), (1, (2.4, 1.9, 3.0))]


def fond_nuit(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.006, .005, .011), (.028, .024, .046), (.17, .050, .40), c, k * .8, .80, seed, genre)


def lampes(kc=2.6):
    lumiere((1, .94, .88), kc, (.55, .22, 1), 6, (.70, .80, 1), 4.5, (.075, .072, .100))


def flammes(T, c, n, L_, w, seed=0, d=90, ouv=.35, etale=.12, k=1.0, op=.9):
    feu(T, langues(c, d, n, L_, w, ouv, seed, .30, etale), AME, seed, .08, k, 2.6, .45, .6, op)


def p():
    """Vieux fer : le plastron fendu, et ses propres eclats qui tournent autour."""
    import h_ferrante as C_
    o, H_ = C_.champion74()
    b = [q for q in morceaux(o, (-46, -34, 98), (46, 34, 158)) if getV(q)[:, 2].min() > 88 and getV(q)[:, 1].min() > -42]
    recadre(b, (0, -2, 132), (0, 0, 16), 1.12)
    e = []
    g = np.random.default_rng(4)
    for i in range(17):                                                             # eclats de tole en orbite
        a = i * TAU_ / 17 + g.uniform(-.1, .1)
        r = 58 + g.uniform(-4, 4)
        q = C_.poutre([(-7 * g.uniform(.6, 1.2), 0, 0), (0, 0, 1.2), (8 * g.uniform(.7, 1.3), 0, 0)], [.6, 4.2 * g.uniform(.6, 1.2), .3], [.4, 1.1, .3], "arete" if i % 3 == 0 else "noirci", (0, 0, 1), 3, 8, 6, 18)
        C_.tailler(q, 3.0, .8, 14, i)
        place(q, (0, 0, 0), (g.uniform(-40, 40), g.uniform(-25, 25), math.degrees(a) + 90), 1.5)
        place(q, (math.cos(a) * r, math.sin(a) * r, 0))
        e.append(q)
    pose(e, (0, 0, -14), (14, -10, 0))
    vue(64, 34, 14, 0)
    lampes(2.9)
    der, dev = [q for q in e if getV(q)[:, 1].mean() > 0], [q for q in e if getV(q)[:, 1].mean() <= 0]
    ib, i1, i2 = photo(b), photo(der), photo(dev)
    T = Toile()
    fond_nuit(T, (0, 0), 1.6, 4)
    halo(T, (0, .1), .75, (.30, .09, .85), .8, 1.8)
    c, inc = (0, -.24), 9
    t = np.linspace(0, TAU_, 25)
    q = math.radians(inc)
    cer = lambda a0, a1, R: (lambda t: np.stack([c[0] + np.cos(t) * R * math.cos(q) - np.sin(t) * R * .36 * math.sin(q), c[1] + np.cos(t) * R * math.sin(q) + np.sin(t) * R * .36 * math.cos(q)], 1))(np.radians(np.linspace(a0, a1, 13)))
    feu(T, [(cer(0, 180, .92), [.05, .075, .05]), (cer(0, 180, .74), [.03, .045, .03])], AME, 3, .07, .8, 2.6, .0, .6, .9)
    sujet(T, i1, (1.0, .45, 1.9), (1.0, .45, 1.9), 1.3, .7, 1.3)
    f = proj([(0, 0, 28)])[0]
    flammes(T, f, 9, .60, .085, 7, 90, .22, .10, 1.0, .95)                               # personne dedans
    sujet(T, ib, (1.0, .45, 1.9), (.8, .9, 1.4), 1.35, .9, 1.25)
    feu(T, [(cer(180, 360, .92), [.06, .095, .06]), (cer(180, 360, .74), [.03, .05, .03])], AME, 6, .07, 1.0, 2.6, .0, .7, .9)
    sujet(T, i2, (1.0, .45, 1.9), (1.0, .45, 1.9), 1.5, .8, 1.3)
    etincelles(T, 40, (0, 0), 1.0, AME, 6, None, .6, .0055, .08, 2.3, .3)
    fini(T, "p74_P")


def a0():
    """Ecrasement : la masse tombe."""
    import h_ferrante as C_
    base()
    C_.matieres_ferrante()
    o = C_.masse_armes()
    recadre(o, (0, 0, 52), (0, 0, 14), 1.18)
    pose(o, (8, 0, -8), (0, 141, 0))
    vue(56, 34, 6, 0)
    lampes(2.6)
    im = photo(o)
    T = Toile()
    f = np.array((.26, -.42))
    fond(T, (.007, .006, .012), (.034, .030, .052), (.30, .09, .62), tuple(f), 1.7, .85, 6, "rayons")
    g = np.random.default_rng(5)
    for i in range(3):                                                               # le coup vient d'en haut
        arc(T, (-.62, -.66), 1.10 + .13 * i, 118, 14, .16, AME, 1.0, 0, 3 + i, .8 - .2 * i, 1.0, .6)
    rayons(T, f, (.8, .35, 1.7), 1.3, 4, 6, 1.2)
    fumee(T, np.clip(1.2 * np.exp(-(((X - .15) / 1.0) ** 2 + ((Y + .78) / .26) ** 2)), 0, 1), (.045, .038, .060), (.44, .38, .52), 5, 1.3, op=.88)
    for i in range(11):
        t = PI + (i + .5) * PI / 11 + g.uniform(-.1, .1)
        L_ = I.ligne_brisee(f + (0, -.12), f + (0, -.12) + np.array((math.cos(t) * 1.1, math.sin(t) * .62)), i, .13, 5)
        D = I.distance(L_)
        T.ajoute(np.exp(-(D / .011) ** 2) * 1.7 + np.exp(-D / .045) * .45, (.95, .42, 1.9))
    im.C = np.minimum(im.C, 1.2) ** 1.35
    halo(T, f + (-.12, .20), .55, (.55, .18, 1.4), .8, 1.7)
    sujet(T, im, (.7, .30, 1.5), (.6, .6, 1.1), 1.10, .95, 1.5, .55, .45)
    eclat_(T, f + (.06, -.18), .34, (1.2, .55, 2.3), .8, (0, 180, 25, 155, 55, 125), .62)
    for i in range(12):                                                              # pierres qui sautent
        q = f + np.array((g.uniform(-.75, .65), g.uniform(-.25, .30)))
        r = g.uniform(.020, .050)
        m = sstep(r, r * .8, np.hypot((X - q[0]) * g.uniform(.7, 1.3), (Y - q[1])) + .012 * bruit(X * 14, Y * 14, 2, i))
        ombre_chinoise(T, m, (.030, .026, .042), (1.2, .6, 2.2), .9, (3, 0))
    etincelles(T, 54, tuple(f), 1.0, AME, 6, 90, .9, .006, .10, 2.4, .1)
    fini(T, "p74_0")


def a1():
    """Carapace : ce qui frappe reste colle au bouclier."""
    import h_ferrante as C_
    o, H_ = C_.champion74()
    b = [q for q in H_ if getV(q)[:, 2].max() < 196] + morceaux(o, (-36, -34, 138), (36, 30, 172))
    recadre(b, (0, -2, 168), (0, 0, -18), 2.05, (0, 0, -4))
    vue(56, 32, -4, 0)
    lampes(2.8)
    ib = photo(b)
    T = Toile()
    fond_nuit(T, (0, .05), 1.6, 7)
    halo(T, (0, .05), .85, (.30, .09, .85), .8, 1.9)
    ib.C = np.minimum(ib.C, 1.5)
    sujet(T, ib, (1.0, .45, 1.9), (.8, .9, 1.4), 1.35, .9, 1.25)
    a, q = np.arctan2(Y, X), np.hypot(X, Y)                                           # ecailles de tole : secteurs a trois etages
    g = np.random.default_rng(6)
    for et, (r0, r1, n) in enumerate(((.62, .76, 11), (.74, .90, 13), (.88, 1.06, 15))):
        for i in range(n):
            t = (i + .5 * (et % 2)) * TAU_ / n
            if g.random() < (.42, .20, .10)[et]:
                continue
            d = (a - t + PI) % TAU_ - PI
            w = PI / n * .84
            m = (np.abs(d) < w * 1.6) * sstep(.012, -.012, np.abs(d) * q - w * (r0 + r1) / 2) * sstep(r0 - .008, r0 + .008, q + .05 * (np.abs(d) / w) ** 2) * sstep(r1 + .008, r1 - .008, q + .03 * (np.abs(d) / w) ** 2)
            l = .5 + .5 * math.sin(t + 2.2) + g.uniform(-.15, .15)
            T.assombrit(flou(m, 5) * .35 * (1 - m))
            C = np.array((.058, .054, .080)) * (.6 + 1.6 * l) * (1 + .9 * bruit(X * 9, Y * 9, 3, i))[..., None]
            T.couvre(np.clip(C, 0, 3), m * .94)
            T.ajoute(np.clip(m - flou(decale(m, 3, -3), 1), 0, 1) * (.35 + .5 * l), (.75, .70, .95))
            T.ajoute(np.clip(m - flou(decale(m, -3, 2), 1.5), 0, 1), (.75, .28, 1.6))
    for i, t in enumerate((35, 152, 262)):                                            # trois coups encaisses
        f = np.array((math.cos(math.radians(t)), math.sin(math.radians(t)))) * .86
        foudre(T, f, f * .45 + g.normal(size=2) * .1, VIOLET, .009, 5 + i, 3, .2, .8, (1.4, 1.1, 1.7))
        eclat_(T, f, .17, (1.3, .60, 2.5), .75, (t, t + 90, t - 90, t + 45, t - 45), .26)
        etincelles(T, 12, tuple(f), .4, AME, 4 + i, t, .6, .006, .08, 2.4, .1)
    fini(T, "p74_1")


def a2():
    """Main vide : une main que personne ne tend."""
    import h_ferrante as C_
    base()
    C_.matieres_ferrante()
    rig("Manny")
    o = C_.gant_fer(False)
    P = np.concatenate([getV(q) for q in o])
    c = (P.min(0) + P.max(0)) / 2
    x, n = C_.unit(C_.A3(.46, -.62, -.64)), C_.A3(.65, -.26, .72)                        # vers les doigts, vers le dos de la main
    n = C_.unit(n - x * (n @ x))
    R_ = np.stack([np.cross(n, x), n, x], 1)                                            # doigts vers le haut, le dos vers le fond
    for q in o:
        V = (getV(q) - c) @ R_ * 1.62
        setV(q, V)

    pose(o, (0, 0, 0), (28, 0, 0))
    pose(o, (2, 0, 4), (0, -16, 0))
    vue(50, 40, 0, 0)
    lumiere((.80, .62, 1), 1.5, (.55, .22, 1), 8, (.80, .55, 1), 7, (.05, .03, .10))
    im = photo(o)
    T = Toile()
    c = np.array((.02, .02))
    fond_nuit(T, tuple(c), 1.8, 5)
    halo(T, c, .8, (.30, .09, .90), .8, 1.9)
    for i in range(5):                                                                 # tout est aspire vers la paume
        t0 = 40 + i * 72
        arc(T, c, .95 - .06 * i, t0, t0 + 130, .12, AME, 1.0, 0, 3 + i, .8, 1.0, .65)
    for (q, h, a) in (((-.74, -.52), .44, 40), ((.76, -.42), .40, -50), ((.68, .66), .34, -150)):
        q = np.array(q)
        L = [([q + (q - c) * .25 + (0, d), q + (0, d), q + (c - q) * .45], [.004, .040, .004]) for d in (-.06, .06)]
        feu(T, L, AME, int(h * 90), .05, .8, 3.0, .3, .4, .6)
        ombre_chinoise(T, figure(q, h, a), (.010, .006, .020), (1.4, .7, 2.6), 1.0, (3, -3))
    l = np.clip(im.C.mean(2) * 1.5, 0, 1.4)                                                    # un fantome de fer : sombre au coeur, bords de flamme
    im.C = rampe(np.clip(.06 + .60 * l ** 1.7, 0, 1), AME)
    g = np.clip(.75 + .8 * bruit(X * 3, Y * 3 - .5, 4, 6), .3, 1.3)
    flammes(T, (.02, -.35), 16, .95, .13, 9, 90, .55, .30, .8, .85)
    T.ajoute(flou(im.a, 16) * .5, (.42, .12, 1.2))
    sujet(T, im, (1.5, .8, 2.6), (1.5, .8, 2.6), 1.0, .8, 1.6, o=.95)
    T.ajoute(im.a * sstep(.50, .05, im.N[..., 2]) * g * .6, (.70, .28, 1.8))
    etincelles(T, 44, tuple(c), 1.1, AME, 6, None, .6, .0055, .08, 2.3, .4)
    fini(T, "p74_2")


def a3():
    """Champ clos : une lice de lances, une porte de flammes, deux combattants."""
    import h_ferrante as C_
    base()
    C_.matieres_ferrante()
    roche("roc", (.095, .088, .118))
    o = [C_.plein([(56, -7), (57, -2), (54, 0), (.02, .6)], 48, "roc", 12)]
    C_.tailler(o[0], 7.0, .5, 14, 3)
    n, av, ar = 18, [], []
    for i in range(n):
        a = (i + .5) * TAU_ / n
        e = np.array((math.cos(a), math.sin(a), 0))
        p_ = e * 52
        q = [tu([p_ - (0, 0, 2), p_ + (0, 0, 30), p_ + (0, 0, 46)], [1.7, 1.5, 1.2], 8, "bruni"), C_.pointe([p_ + (0, 0, 45), p_ + (0, 0, 50), p_ + (0, 0, 59)], 3.0, .1, "arete", 8, 6, None, [.5, 1, .05], 14)]
        t = np.array((-e[1], e[0], 0))
        q.append(C_.ruban([p_ + (0, 0, 42), p_ + t * 6 + (0, 0, 40), p_ + t * 12 + (0, 0, 41.5), p_ + t * 17 + (0, 0, 38)], 4.4, "tabard", "galon", (0, 0, 1), "auto", 0, .5, .8, 14, [1, .85, .6, .1], 0, 7, tuple(-e * 200)))
        (av if e[1] < 0 else ar).extend(q)
    vue(66, 34, 30, 0, (0, 0, 14))
    lampes(3.0)
    point((0, 0, 20), (.6, .25, 1), 60, 10)
    i0, i1, i2 = photo(o), photo(ar), photo(av)
    T = Toile()
    c = np.array(proj([(0, 0, 0)])[0])
    fond_nuit(T, (0, .3), 1.7, 6, "rayons")
    halo(T, (0, .1), .9, (.45, .15, 1.2), .9, 1.9)
    sujet(T, i0, (1.0, .5, 2.0), (1.0, .5, 2.0), 1.7, .8, 1.2)
    r = 52 / 66 * .94
    anneau(T, c, r * .55, .03, VIOLET, .50, .9, 3, .6)
    anneau(T, c, r * 1.02, .05, VIOLET, .50, 1.1, 4, .6)
    g = np.random.default_rng(3)

    def mur(a0, a1, n_, h, s, op):
        L = []
        for a in np.linspace(a0, a1, n_):
            q = c + np.array((math.cos(a) * r * 1.06, math.sin(a) * r * .53))
            l = h * g.uniform(.6, 1.2)
            L.append(([q, q + (g.normal() * .03, l * .5), q + (g.normal() * .05, l)], [.060, .050, .004]))
        feu(T, L, AME, s, .06, 1.0, 2.8, .45, .6, op)
    mur(-.05, PI + .05, 24, .52, 5, .85)
    sujet(T, i1, (1.0, .45, 1.9), (1.0, .45, 1.9), 1.5, .7, 1.2)
    for x, h, gn, k in ((-.24, .68, "garde", 1), (.27, .58, "garde", -1)):                    # face a face
        m = figure((c[0] + x, c[1] + h * .42), h, 0, gn)
        if k < 0:
            m = figure((-(c[0] + x), c[1] + h * .42), h, 0, gn)[:, ::-1]
        ombre_chinoise(T, m, (.010, .007, .018), (1.6, .8, 2.8), 1.1, (2, 4 * k))
    q = c + (.02, .30)
    foudre(T, q + (-.10, .03), q + (.13, -.02), VIOLET, .008, 4, 2, .2, .8, (1.5, 1.2, 1.8))
    eclat_(T, q, .16, (1.6, .9, 2.8), .8, (90, 270, 0, 180), .22)
    mur(PI + .12, TAU_ - .12, 20, .22, 8, .75)
    sujet(T, i2, (1.1, .5, 2.0), (1.1, .5, 2.0), 1.6, .8, 1.25)
    etincelles(T, 40, (0, .2), 1.1, AME, 6, 90, .6, .0055, .08, 2.2)
    fini(T, "p74_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, ["p74_P", "p74_0", "p74_1", "p74_2", "p74_3"], "sorts_p74")
