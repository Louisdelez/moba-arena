"""Les cinq icones de sorts de Hagen (256 x 256), dans la peinture de icones.py.

P Plaie ouverte   0 Moulinet   1 Coup de jarret   2 Crochet   3 Sentence
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_hagen:P 0 1 2 3'   puis   'sorts_hagen:planche'
Les outils du debut servent aussi a sorts_bodil, sorts_anatole, sorts_jinpa et sorts_esteban.
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_hagen as C_
import armes
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y
from sorts_hilda import A3, au_plan, autour, lancer, montre_seule, silhouette

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
BRIQUE_ = [(0, (.030, .002, .001)), (.25, (.27, .010, .005)), (.55, (1.05, .095, .035)), (.82, (2.0, .52, .20)), (1, (2.9, 1.9, 1.3))]
ROUGE = (1.0, .20, .09)


# ------------------------------------------------------------------ Outils communs a mes cinq champions
def u_(a):
    return np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))


def eclat(T, c, pal, r=.30, k=1.0, branches=((0, .5), (90, .5), (180, .5), (270, .5)), w=.020):
    """Point d'impact : halo, coeur blanc, branches fines."""
    halo(T, c, r, pal[2][1], .9 * k, 1.5)
    halo(T, c, r * .25, (3, 3, 3), 1.4 * k, 1.6)
    for a, l in branches:
        q, _, _ = trait([c, np.asarray(c) + u_(a) * l], [w, .001], 2)
        T.ajoute(np.clip(q, 0, 1) ** .8 * 1.3 * k, pal[4][1])


def vitesse(T, traits, c, k=1.0, masque=None):
    """Filets de vitesse : [(points, largeur)]."""
    for P, w in traits:
        q, _, _ = trait(P, [.002, w, .002], 14)
        q = np.clip(q, 0, 1) * (1 if masque is None else 1 - .85 * masque)
        T.ajoute(flou(q, 4) * .7 * k, c)
        T.ajoute(q * k, np.asarray(c) * 1.2 + .3)


def ecrase(L, y=.45):
    """Aplatit dans la profondeur (evite les raccourcis illisibles)."""
    for q in L:
        P = getV(q)
        P[:, 1] *= y
        setV(q, P)
    return L


def poutre_(P, w, mat="semelle", h=2.2):
    """Semelle ou talon : barre plate, large dans la profondeur."""
    return armes.poutre(P, w, [h], mat, (0, 1, 0), 5, 12, 12, 20)


# ------------------------------------------------------------------ Hagen
def depart():
    base()
    C_.mats3(tablier=C_.CUIR_((.300, .040, .020)), tabb=C_.CUIR_((.110, .044, .030)), bande=C_.S_((.430, .355, .265)), lin=C_.S_((.150, .135, .128)))
    C_.matieres_()
    gemme("goutte", (.16, .003, .002), (.95, .050, .020), (1, .62, .42), 1.5, .07, .07, .55)
    gemme("vif", (.70, .06, .02), (1.0, .42, .16), (1, .95, .85), 2.4, .05, .10, .3)
    mk("fer_i", (.085, .082, .100), .36, .9, lo=.4, hi=2.4, edge=2.4, scale=.05, ao=10, bump=.20, cavity=.95)
    mk("fer_j", (.300, .300, .345), .28, .95, lo=.5, hi=1.9, edge=2.0, scale=.05, ao=8, bump=.08, cavity=.9)
    mk("noir_", (.012, .008, .010), .6)
    mk("semelle", (.040, .026, .028), .6, lo=.5, hi=2.0, edge=1.8, scale=.06, ao=6)
    mk("bois_i", (.085, .044, .026), .7, lo=.4, hi=1.8, edge=1.6, scale=.08, ao=8, bump=.25, streak=(1, 1, .1))


def lampe(k=1.0):
    lumiere((1, .95, .90), 2.6 * k, (1, .22, .08), 7 * k, (1, .55, .30), 7 * k, (.13, .10, .12))


def nuit(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.016, .005, .006), (.066, .018, .016), (.62, .085, .035), c, k, .85, seed, genre)


def hache(net_=True):
    L = C_.hache_sentence()
    return montre_seule(L) if net_ else L


def p():
    """Plaie ouverte : une goutte de sang gemme ou l'on compte jusqu'a cinq."""
    depart()
    n = 60
    t = np.linspace(0, PI, n)
    z = -math.cos(0) * np.cos(t)
    r = np.sin(t) * np.where(z > 0, (1 - z) ** .62 * 1.0, 1.0)
    G = lathe([(max(.02, a * 31), b * (31 if b < 0 else 49)) for a, b in zip(r, z)], 40, M["goutte"], "goutte")
    ecrase([G], .60)
    o = [G]
    y = -17.6
    for i in range(4):                                                             # quatre batons, puis la barre
        x = -14.5 + i * 9.6
        k = math.sqrt(max(.1, 1 - (x / 31) ** 2))
        h = (13, 20, 19, 12)[i]
        o.append(tu([(x - .6, y * k * .55, h), (x + .3, y * k - 1.0, h * .3 - 4), (x + .2, y * k - 1.0, -11), (x - .4, y * k * .72, -19.5)], [1.5, 2.3, 2.3, .9], 6, "vif", 9, False))
    b = [tu([(-33, y * .55, -24), (-14, y - 2.0, -12.5), (6, y - 3.4, 1), (33, y * .55, 19)], [.4, 2.7, 3.0, .4], 6, "vif", 13, False)]
    pose(o + b, (0, 0, -7), (0, 6, 0), 1.02)
    vue(56, 32, 0, 0, (0, 0, -2))
    lampe(1.1)
    im, ib = photo(o), photo(b)
    T = Toile()
    nuit(T, (0, -.1), 1.5, 4)
    halo(T, (0, -.12), .85, (1.0, .12, .05), .85, 2.0)
    L = []
    for i, (x, w) in enumerate(((-.62, .050), (.66, .044), (-.84, .030), (.87, .030), (-.42, .026))):      # coulures derriere
        L.append(([(x, 1.1), (x + .02, .55 - .1 * i), (x, .10 - .12 * i), (x, -.12 - .16 * i)], [w * .6, w * .7, w * .8, w]))
    feu(T, L, [(0, (.02, .001, .001)), (.25, (.14, .005, .004)), (.55, (.45, .020, .012)), (.82, (.95, .07, .04)), (1, (1.4, .30, .18))], 3, .012, .8, 2.0, .1, .3, .9)
    sujet(T, im, (2.6, .9, .5), (2.8, 1.5, .9), 1.25, .85, 1.3)
    T.ajoute(flou(ib.a, 12) * .9, (1.6, .35, .12))
    sujet(T, ib, (2.6, 1.6, 1.0), (2.8, 2.0, 1.5), 1.5, .8, 1.0)
    halo(T, (-.20, .30), .07, (3, 2.4, 2.1), .9, 1.8)
    etincelles(T, 26, (0, -.1), 1.1, BRIQUE_, 5, 270, .9, .0055, .06, 1.8, .6)
    fini(T, "p60_P")


def a0():
    """Moulinet : le grand fer tourne, le bord du cercle brule."""
    depart()
    o = au_plan(hache())
    autour(o, (72, 0, 14), (0, 28, 0), .92, (13, 0, 12))
    vue(55, 38)
    lampe(1.1)
    im = photo(o)
    T = Toile()
    c = np.array((-.30, -.34))
    nuit(T, tuple(c), 1.4, 5)
    for R, a0_, a1_, w, k in ((1.17, 208, -38, .34, 1.0), (.94, 190, 0, .12, .55)):    # deux croissants : le bord compte
        arc(T, tuple(c), R, a0_, a1_, w, BRIQUE_, 1.0, 0, 3, k, 1.6, .9, .8)
    anneau(T, tuple(c), 1.20, .030, ROUGE, 1.0, .9, 4, .5)
    g = np.random.default_rng(2)
    for i in range(12):
        a = g.uniform(100, 200)
        R = g.uniform(.45, 1.05)
        P = [c + u_(a + q) * R for q in (26, 13, 0)]
        vitesse(T, [(P, g.uniform(.006, .016))], (1.3, .28, .10), .8)
    sujet(T, im, (2.4, .8, .45), (3.0, 1.5, .8), 1.25, .9, 1.35)
    arc(T, tuple(c), 1.19, 95, -30, .14, BRIQUE_, 1.0, 0, 8, .75, 2.4, .6, .9)
    etincelles(T, 44, tuple(c + u_(35) * 1.05), .9, BRIQUE_, 6, 330, .8, .006, .08, 2.2)
    fini(T, "p60_0")


def a1():
    """Coup de jarret : la botte ne va plus nulle part, un boulet l'attend."""
    depart()
    L = []
    J = [(-13, 0, 62), (-13, 0, 40), (-14.5, 1.0, 14), (-14.5, 0, -12), (-13.5, 0, -24)]
    L.append((J, [15.0, 15.5, 13.5, 10.5, 11.0]))
    L.append(([(-14, 0, -27), (-2, 0, -31), (9, 0, -34.5), (15, 0, -36)], [9.5, 9.0, 8.0, 6.0]))
    L.append(([(-21, 0, -33), (-14, 0, -34)], [6.0, 7.0]))
    b = [silhouette(L, "tabb", 3.0, .8, 20000, ((-60, -26, -60), (60, 26, 70)))]
    a = np.linspace(0, TAU_, 41)
    for z, r, w in ((27, 16.2, 1.9), (31, 16.2, 1.4), (10, 14.6, 1.5)):
        b.append(tu(np.stack([-14 + np.cos(a) * r, np.sin(a) * r, z + 0 * a + 1.5 * np.cos(a)], 1), w, 7, "fer_i" if w < 1.8 else "tablier"))
    for z, r in ((-13.5, 14.0), (-7.5, 14.0)):                                       # la manille
        b.append(tu(np.stack([-14.5 + np.cos(a) * r, np.sin(a) * r, z + 0 * a], 1), 1.6, 8, "fer_j"))
    b.append(place(lathe([(12.4, -5), (13.8, -5), (14.2, 0), (13.8, 5), (12.4, 5)], 32, M["fer_i"], "man", cap=False), (-14.5, 0, -10.5)))
    b.append(tu([(-4, -14.5, -10.5), (2, -15.5, -10.5)], [3.2, 3.2], 8, "fer_j", None, False))
    b += C_.chaine_([(1, -15, -12), (9, -17, -20), (15, -17, -20), (20, -14, -8)], 5.4, "fer_j", .60, 7, 15)
    s_ = H.blob((31, -6, -20), (20.5, 20.5, 20.5), "fer_i", sub=4)
    b += [poutre_([(-25, 0, -41.5), (-14, 0, -41.5), (2, 0, -41.0), (16, 0, -40.0), (20.5, 0, -38)], [10, 10.5, 9.5, 8, 5]), poutre_([(-24, 0, -45), (-13, 0, -45)], [9, 9])]
    b += [H.blob((31 + math.cos(x) * 20.4, -6 + math.sin(x) * 20.4, -20), (2.4, 2.4, 2.4), "fer_j", sub=2) for x in np.linspace(PI, TAU_, 6)[1:-1]]
    b += [s_, tu(np.stack([31 + np.cos(a) * 20.9, -6 + np.sin(a) * 20.9, -20 + 0 * a], 1), 1.5, 7, "fer_j")]
    pose(b, (-3, 0, 1), (0, 0, 0), 1.0)
    vue(56, 34)
    lampe(1.1)
    im = photo(b)
    T = Toile()
    nuit(T, (.0, -.2), 1.3, 7, (-14,))
    arc(T, (.62, .60), 1.18, 128, 268, .30, BRIQUE_, .92, 0, 3, .9, 1.8, .9, .8)      # la taille arrive par derriere
    sujet(T, im, (3.0, 1.0, .5), (2.4, 1.2, .8), 1.45, .9, 1.35)
    arc(T, (.62, .60), 1.18, 168, 258, .12, BRIQUE_, .92, 0, 8, 1.0, 2.6, .9, .6)
    c = np.array((.62, .60)) + u_(203) * 1.17 * np.array((1, .92))
    eclat(T, c, BRIQUE_, .30, 1.0, ((112, .55), (292, .50), (200, .35), (20, .30)), .024)
    etincelles(T, 40, tuple(c), .9, BRIQUE_, 6, 180, .9, .006, .09, 2.4)
    fini(T, "p60_1")


def a2():
    """Crochet : le croc du dos de la hache emporte un casque, et tout le reste suit."""
    depart()
    ha = hache()
    P0 = [q for q in ha]
    au_plan(P0)
    autour(P0, (76, 0, -14), (0, -68, 0), 1.75, (-8, 0, 6))
    prof = [(.05, 21), (6, 20.4), (12, 17.5), (15.5, 11), (16.2, 2), (15.6, -8), (16.6, -14)]
    q = lathe(prof[::-1], 28, M["fer_j"], "casque", cap=False)
    cq = [q]
    a = np.linspace(0, TAU_, 41)
    cq.append(tu(np.stack([np.cos(a) * 16.6, np.sin(a) * 16.6, 0 * a - 13.5], 1), 1.6, 7, "fer_i"))
    cq.append(tu(np.stack([np.cos(a) * 16.5, np.sin(a) * 16.5, 0 * a + 4], 1), 1.4, 7, "fer_i"))
    cq.append(tu([(0, -16.6, 5), (0, -17.8, -3), (0, -17.0, -13)], [2.6, 2.2, 1.6], 6, "fer_i", 9, False))
    for s in (1, -1):
        cq.append(H.blob((s * 6.6, -14.8, -1.5), (4.6, 2.2, 2.0), "noir_", sub=3))
    cq += [tu([(0, -8, 21), (0, 2, 26), (0, 14, 21), (0, 22, 8)], [1.4, 3.4, 3.2, .3], 7, "tablier", 14)]
    pose(cq, (0, 0, 0), (14, -24, -34), 1.12)
    pose(cq, (17, -10, -19))
    vue(56, 36)
    lampe(1.1)
    ih, ic = photo(P0), photo(cq)
    T = Toile()
    nuit(T, (-.2, .2), 1.35, 6, (150,))
    g = np.random.default_rng(4)
    L = []
    for i in range(9):                                                             # tout file vers le croc
        y = -1.0 + .24 * i
        L.append(([(-.05 + g.normal() * .05, .10 + y * .10), (.45, -.10 + y * .45), (.95, -.25 + y * .8), (1.6, -.5 + y * 1.2)], [.012, .05, .07, .02]))
    feu(T, L, BRIQUE_, 5, .05, .60, 2.0, .45, .5, .75)
    sujet(T, ih, (2.6, .9, .5), (2.6, 1.2, .7), 1.30, .9, 1.35)
    sujet(T, ic, (2.2, .8, .5), (3.0, 1.5, .9), 1.35, .95, 1.3)
    for R, k in ((.52, .8), (.70, .5)):
        arc(T, (.10, .04), R, -70, 130, .06, BRIQUE_, 1.0, 0, int(R * 20), k, 1.0, .7)
    etincelles(T, 36, (.35, -.3), .9, BRIQUE_, 7, 140, .5, .0055, .10, 2.2)
    fini(T, "p60_2")


def a3():
    """Sentence : la hache tombe du ciel dans le billot, qui se fend."""
    depart()
    ha = hache()
    pose(ha, (0, 0, 0), (0, 0, 90))
    pose(ha, (0, 0, 0), (0, 180 - 12, 0), .82)                                      # tete en bas, le fer vers la droite
    b = []
    g = np.random.default_rng(3)
    for s in (1, -1):                                                              # deux moities de billot
        a = np.linspace(-PI / 2, PI / 2, 15)
        P = [(0, -24)] + [(math.cos(x) * 25, math.sin(x) * 24) for x in a] + [(0, 24)]
        n = len(P)
        V = [(x, y, z + (g.uniform(-1.4, 1.4) if z > 0 else 0)) for z in (0, 26) for x, y in P]
        F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        q = mesh("billot", V, F, M["bois_i"], False)
        apply_mod(q, "BEVEL", width=1.0, segments=2)
        if s < 0:
            pose([q], (0, 0, 0), (0, 0, 180))
        pose([q], (s * 3.0, 0, 0), (0, s * 13, 0))
        b.append(q)
    for z in (6, 19):
        for s in (1, -1):
            a = np.linspace(-1.35, 1.35, 21)
            q = tu(np.stack([np.cos(a) * 25.4, np.sin(a) * 24.4, z + 0 * a], 1), 1.4, 6, "fer_i")
            if s < 0:
                pose([q], (0, 0, 0), (0, 0, 180))
            b.append(pose([q], (s * 3.0, 0, 0), (0, s * 13, 0))[0])
    pose(b, (0, 6, -58), (0, 0, 0), 1.25)
    P = np.concatenate([getV(q) for q in ha])
    pose(ha, (-(P[:, 0].max() + P[:, 0].min()) / 2 - 2, 0, -34 - P[:, 2].min()))
    vue(56, 36, 5, 0, (0, 0, -2))
    lampe(1.15)
    ih, ib = photo(ha), photo(b)
    T = Toile()
    c = np.array((.02, -.46))
    nuit(T, tuple(c), 1.5, 5, "rayons")
    f = sstep(.46, .0, np.abs(X - .0) - .05 * Y) * sstep(-.7, .2, Y)                 # colonne de lumiere rouge
    T.ajoute(f ** 2 * (.45 + .45 * bruit(X * 9, Y * .8, 3, 3)), (1.5, .17, .06))
    rayons(T, c, (1.8, .30, .12), 1.5, 4, 5, 1.3)
    vitesse(T, [([(x, 1.1), (x, .6), (x * .96, y)], w) for x, y, w in ((-.46, .05, .012), (.52, .15, .014), (-.62, .30, .008), (.70, .35, .008), (-.30, .40, .010))], (1.5, .32, .12), .9)
    sujet(T, ib, (2.4, .8, .4), (2.6, 1.0, .5), 1.35, .8, 1.3)
    halo(T, c, .50, (1.6, .30, .10), .9, 1.6)
    sujet(T, ih, (2.6, .9, .5), (2.8, 1.3, .8), 1.30, .9, 1.35)
    eclat(T, c, BRIQUE_, .34, 1.0, ((0, .8), (180, .8), (32, .45), (148, .45), (64, .3), (116, .3)), .028)
    etincelles(T, 60, tuple(c), 1.2, BRIQUE_, 6, 90, .9, .0065, .10, 2.5)
    fini(T, "p60_3")


if __name__ == "__main__":
    lancer(dict(zip("P0123", (p, a0, a1, a2, a3))), 60, "sorts_p60")
