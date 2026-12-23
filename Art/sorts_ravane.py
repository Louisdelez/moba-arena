"""Les cinq icones de sorts de Ravane (256 x 256), dans la peinture de icones.py.

P Mot de la fin   0 Plume volante   1 Tache   2 Rature   3 Signature
Lancer : pool.ps1 -Max 2 'sorts_ravane:P 0 1 2 3'   puis   'sorts_ravane:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_ravane as R_
import armes
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
CIRE = (.95, .07, .10)
SANG = [(0, (.030, .001, .003)), (.25, (.22, .005, .012)), (.55, (.95, .030, .045)), (.82, (1.9, .28, .22)), (1, (2.9, 1.5, 1.2))]
NOIR_ = [(0, (.004, .004, .010)), (.3, (.010, .011, .024)), (.6, (.030, .034, .070)), (.85, (.13, .15, .28)), (1, (.55, .60, .85))]


def encre(nom="encre_i", c=(.012, .014, .030)):
    mk(nom, c, .07, .35, lo=.6, hi=2.6, edge=0, scale=.03, ao=6, cavity=.5, bump=.02)


def papier_():
    mk("page_", (.60, .52, .39), .85, lo=.62, hi=1.28, edge=.7, scale=.05, ao=8, bump=.10, cavity=.7)


def arme_ravane():
    """Sa vraie plume-lame, couchee dans le plan de l'image : tranche vers le haut, pointe en +X."""
    armes.tissus()
    mk("cuir_r", (.200, .030, .030), .5, lo=.5, hi=1.8, edge=1.6, scale=.07, ao=6)
    mk("papier", (.60, .52, .39), .85, lo=.6, hi=1.3, scale=.05, ao=6)
    mk("cire", (.46, .018, .030), .22, lo=.55, hi=1.9, edge=1.6, scale=.06, ao=4)
    mk("cire_f", (.15, .006, .012), .4)
    encre("encre_l")
    o = R_.plume_lame()
    for q in o:                                                                  # (x, y, z) arme -> (z, x, y) image
        P = getV(q)
        setV(q, np.stack([P[:, 2], P[:, 0], P[:, 1]], 1))
    return o


def eclaboussure(seed, R, c=(0, 0, 0), n=15, ecr=.30, ep=4.0, pas=.7, gouttes=10, k=1.0):
    """Tache d'encre en volume : coeur bombe, langues qui giclent, perles au bout."""
    g = np.random.default_rng(seed)
    v = Vol((c[0] - R * 1.25, c[1] - 14, c[2] - R * 1.25), (c[0] + R * 1.25, c[1] + 12, c[2] + R * 1.25), pas)
    v.add(ell(c, (R * .56, ep * 1.5, R * .54)))
    for i in range(n):
        a = TAU_ * (i + g.uniform(-.35, .35)) / n
        l, u = R * g.uniform(.62, 1.08) * k, np.array((math.cos(a), 0, math.sin(a)))
        s = np.array((-u[2], 0, u[0])) * g.normal() * R * .05
        w = ep * g.uniform(.55, 1.15)
        v.add(limb([np.array(c) + u * R * .30, np.array(c) + u * l * .66 + s, np.array(c) + u * l + s * 1.6], [w * 2.0, w * .62, w * .42], 16), 5.0)
        v.add(ell(tuple(np.array(c) + u * l + s * 1.6), (w * .95, w * .8, w * .95)), 1.6)
    for i in range(gouttes):
        a, l = g.uniform(0, TAU_), R * g.uniform(.95, 1.20)
        v.add(ell((c[0] + math.cos(a) * l, c[1], c[2] + math.sin(a) * l), (g.uniform(.6, 2.2),) * 3), .5)
    return v.mesh(v.D, M["encre_i"], 60000)


TAU_ = 2 * PI


def masque_blanc():
    """Le masque de Ravane, seul : ovale lisse, fentes obliques. Yeux au niveau z = 0."""
    v = Vol((-11, -16, -16), (11, 6, 13), .16)
    v.add(ell((0, .2, -.6), (7.9, 10.5, 12.0)))
    v.add(ell((0, -3.6, -6.8), (4.4, 5.5, 5.8)), 3.0)
    v.add(limb([(0, -9.2, 4.0), (0, -10.6, .4), (0, -11.5, -3.4)], [.5, .75, .95]), 2.6)
    for s in (1, -1):
        v.add(limb([(s * 1.6, -9.6, 2.4), (s * 4.0, -8.8, 2.9), (s * 6.4, -5.8, 2.4)], [.5, .85, .5]), 1.8)
    for s in (1, -1):
        v.sub(ell((s * 3.5, -10.8, .1), (2.9, 1.7, 1.5)), 1.8)
        v.sub(ell((s * 7.2, -9.0, -5.6), (1.9, 2.6, 3.6)), 3.0)
    D0 = v.D.copy()
    for s in (1, -1):
        v.sub(limb([(s * 1.45, -9.5, -.55), (s * 3.4, -9, .10), (s * 5.5, -7, .95)], [.16, .80, .12]), .1)
    bord = np.maximum(v.Y + 1.0, -v.Z - 11.7)
    mk("masque_", (.74, .72, .69), .24, lo=.86, hi=1.12, edge=.8, scale=.05, ao=6, bump=.02, cavity=.6)
    mk("creux_", (.010, .010, .018), .6)
    o = [v.mesh(np.maximum(np.maximum(v.D, -D0 - 1.1), bord).astype(np.float32), M["masque_"], 60000), v.mesh(np.maximum(D0 + 1.0, bord + .3).astype(np.float32), M["creux_"], 9000)]
    return o


def fond_encre(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.007, .006, .014), (.036, .032, .066), (.36, .024, .042), c, k, .85, seed, genre)


def lignes_ecrites(T, coul, seed=2, k=.5, inc=-.10, m=1.0, pas=.17):
    """Lignes d'ecriture au loin, tracees d'un doigt."""
    g = np.random.default_rng(seed)
    for i in range(int(2.6 / pas)):
        y0 = -1.25 + i * pas
        x = -1.05
        while x < 1.05:
            l = g.uniform(.08, .26)
            n = max(3, int(l / .028))
            P = [(x + l * j / (n - 1), y0 + inc * (x + l * j / (n - 1)) + (.022 if j % 2 else -.018) * g.uniform(.4, 1.5)) for j in range(n)]
            q, _, _ = trait(P, [.005, .009, .006], 6 * n)
            T.ajoute(np.clip(q, 0, 1) * k * m, coul)
            x += l + g.uniform(.04, .09)


def p():
    """Mot de la fin : le bec d'une plume d'or se plante, le point final est rouge."""
    base()
    encre()
    mk("or_i", (.52, .29, .075), .26, 1.0, lo=.5, hi=1.8, edge=1.9, scale=.05, ao=8, bump=.06, cavity=.95)
    gemme("rouge", (.30, .004, .012), (1.0, .050, .065), (1, .62, .50), 1.8, .05, .12, .8)
    G = [(0, -47), (3.2, -34), (8.0, -20), (14.5, -5), (17.5, 9), (15.5, 22), (11.5, 31), (-11.5, 31), (-15.5, 22), (-17.5, 9), (-14.5, -5), (-8.0, -20), (-3.2, -34)]
    b = relief(lissage(np.array(G, float), 4), 7.0, "or_i", .62, .42, rond=True, faces=40000)
    o = [b, tu([(0, -9.2, 4), (0, -8.6, -16), (0, -4.0, -43)], [.85, .85, .35], 8, "encre_i", 24)]
    a = np.linspace(0, TAU_, 33)
    o += [H.blob((0, -7.6, 8), (4.0, 2.6, 4.0), "rouge", sub=4), tu(np.stack([np.cos(a) * 4.6, 0 * a - 8.4, 8 + np.sin(a) * 4.6], 1), .95, 8, "or_i")]
    for s in (1, -1):                                                            # gravure : deux volutes
        o.append(tu([(s * 5, -8.6, 21), (s * 9.5, -7.4, 15), (s * 10.5, -6.6, 5), (s * 6.6, -7.2, -6), (s * 2.6, -7.8, -14)], [.3, .8, .8, .6, .2], 6, "encre_i", 26))
    o += [tu([(0, 1, 26), (0, 1, 38), (0, 1, 44)], [10.5, 11.5, 9.5], 18, "encre_i"), tu([(0, 1, 34), (0, 1, 37.5)], 12.4, 18, "or_i"), tu([(0, 1, 43), (0, 1, 100)], [8.8, 7.0], 18, "encre_i")]
    e = eclaboussure(7, 34, (0, 2, 0), 17, ep=3.4, gouttes=8)
    e.data.materials.clear()
    e.data.materials.append(M["rouge"])
    P = getV(e)
    setV(e, np.stack([P[:, 0] * 1.20, P[:, 2] * .85, P[:, 1] * .8 - 47], 1))         # couchee : le point final s'ecrase
    pose(o, (0, 0, 0), (0, 17, 0))
    P = np.array([(0, 0, -47)]) @ rot(0, 17, 0).T
    setV(e, getV(e) + (P[0][0], 0, 0) + (0, 0, P[0][2] + 47))
    vue(56, 34, 16, 0, (0, 0, -6))
    lumiere((1, .93, .82), 2.7, (1, .16, .14), 8, (.60, .70, 1), 7, (.095, .085, .12))
    point((P[0][0], -10, P[0][2] + 8), (1, .08, .08), 14, 5)
    im = photo(o + [e])
    T = Toile()
    c = proj([(P[0][0], 0, P[0][2])])[0]
    fond_encre(T, c, 1.2, 5, "rayons")
    lignes_ecrites(T, (.75, .16, .18), 4, .26)
    halo(T, c, .62, (1.3, .06, .08), .85)
    anneau(T, c, .86, .05, CIRE, .34, .9, 4, .6)
    sujet(T, im, (2.4, .40, .36), (1.1, 1.3, 2.3), 1.12, .85, 1.25)
    halo(T, c, .13, (3.0, .9, .7), .9, 1.6)
    for q, l in ((14, .95), (166, .95), (52, .6), (128, .6)):
        u = np.array((math.cos(math.radians(q)), math.sin(math.radians(q)) * .5))
        k, _, _ = trait([c, c + u * l], [.022, .001], 2)
        T.ajoute(np.clip(k, 0, 1) ** .8 * .9, (2.2, .35, .30))
    etincelles(T, 46, c, 1.0, SANG, 5, 80, .8, .006, .08, 2.2)
    fini(T, "p14_P")


def a0():
    """Plume volante : la plume-lame file, ses doubles d'encre dans son sillage."""
    base()
    encre()
    o = arme_ravane()
    C_ = np.concatenate([getV(q) for q in o])
    m = np.array(((C_[:, 0].min() + C_[:, 0].max()) / 2, 0, 0))
    for q in o:
        setV(q, (getV(q) - m) * (1, 1, 1.35) @ rot(-26, 0, 0).T)
    pose(o, (0, 0, 0), (0, -38, 0), .82)
    vue(54, 32)
    lumiere((.95, .97, 1), 1.5, (1, .10, .12), 9, (.62, .72, 1), 3.5, (.070, .075, .12))
    im = photo(o)
    T = Toile()
    fond(T, (.007, .006, .014), (.040, .034, .070), (.36, .024, .042), (.2, .15), 1.2, .9, 6, (38,))
    d, n = np.array((math.cos(math.radians(38)), math.sin(math.radians(38)))), np.array((-math.sin(math.radians(38)), math.cos(math.radians(38))))
    for k, (e, r, al) in enumerate(((.50, .20, .75), (-.50, .20, .75))):           # les doubles : des ombres d'encre cernees de rouge
        A = transforme(im, .74, *(n * e - d * r))
        A.C = A.C * 0 + np.array((.030, .012, .030))
        sujet(T, A, (1.5, .10, .14), (1.5, .10, .14), 1, .25, 0, o=al)
    L = []
    g = np.random.default_rng(2)
    for i in range(9):
        q = n * g.uniform(-.26, .26) + d * g.uniform(-.25, .1)
        L.append(([q, q - d * .45 + n * g.normal() * .05, q - d * .95 + n * g.normal() * .08, q - d * 1.7], [.03, .075, .055, .01]))
    feu(T, L, SANG, 4, .06, .85, 2.0, .45, .5, .8)
    sujet(T, im, (2.6, .30, .30), (1.0, 1.2, 2.0), 1.0, .85, 1.4)
    for k in (1,):                                                               # la nervure rougeoie
        a, b = proj([np.array((-34, -2, -27)), np.array((52, -2, 41))])
        q, t, _ = trait([a, (a + b) / 2 + n * -.012, b], [.012, .016, .004], 20)
        T.ajoute(flou(np.clip(q, 0, 1), 5) * im.a * .9, (2.2, .10, .12))
    for i, (e, a, b) in enumerate(((.30, -1.3, .5), (-.28, -1.3, .65), (.72, -1.0, .1), (-.76, -1.0, .1))):
        q, t, _ = trait([n * e + d * a, n * e * .92 + d * b], [.002, .009, .002], 10)
        T.ajoute(np.clip(q, 0, 1) * .8, (2.0, .6, .6))
    p_ = proj([np.array((58, 0, 45.5))])[0]
    halo(T, d * .92, .22, (2.2, .55, .50), .6)
    etincelles(T, 44, (0, 0), 1.3, SANG, 5, 218, .35, .0055, .10, 2.0)
    fini(T, "p14_0")


def a1():
    """Tache : le masque blanc remonte d'une flaque d'encre."""
    base()
    encre()
    e = eclaboussure(11, 46, (0, 6, 0), 19, ep=5.2, gouttes=14)
    m = masque_blanc()
    pose(m, (0, 0, 0), (0, 0, 0), 3.05)
    pose(m, (0, -3, 6), (10, 0, -16))
    for q in m:                                                                  # legere inclinaison de tete
        setV(q, getV(q) @ rot(0, -9, 0).T)
    v = Vol((-66, -52, -68), (66, 14, 6), .9)                                       # l'encre avale le bas du masque
    v.add(ell((0, -8, -55), (62, 26, 14)))
    v.add(ell((0, -8, -44), (27, 19, 9)), 10.0)
    g = np.random.default_rng(3)
    for i in range(11):
        a = -1.35 + 2.7 * i / 10
        x, y = math.sin(a) * 28, -8 - math.cos(a) * 19
        h = g.uniform(-22, -4) if abs(i - 5) > 2 else g.uniform(-34, -27)
        q = 1.0 if abs(i - 5) <= 2 else 1.35
        v.add(limb([(x, y, -48), (x * (.95 + .10 * q), y - 1, (h - 46) / 2), (x * q * .98, y + 1, h)], [7, 2.8, 1.4], 14), 7.0)
        v.add(ell((x * q * .98, y + 1, h + .5), (2.7, 2.7, 3.2)), 1.5)
    b = v.mesh(v.D, M["encre_i"], 50000)
    vue(57, 34)
    lumiere((1, .96, .92), 2.7, (1, .10, .13), 9, (.55, .66, 1), 9, (.10, .10, .15))
    ie, im, ib = photo([e]), photo(m), photo([b])
    T = Toile()
    fond_encre(T, (0, .1), 1.5, 8, "rayons")
    halo(T, (0, .05), .85, (1.0, .045, .07), .9, 1.8)
    sujet(T, ie, (2.4, .22, .28), (1.0, 1.2, 2.2), 1.3, .55, 1.0)
    sujet(T, im, (2.4, .60, .56), (1.4, 1.6, 2.4), .92, .9, 1.35)
    al = im.a                                                                    # le trait de pinceau, peint sur le masque
    f = lambda x, z: proj([(np.array((x, -10.5, z)) * 3.05 @ rot(10, 0, -16).T + (0, -3, 6)) @ rot(0, -9, 0).T])[0]
    Q = [f(-6.6, 8.0), f(-3.2, 5.0), f(.6, 2.0), f(3.6, -.8), f(6.2, -4.6)]
    I_, t_, c_ = trait(Q, [.045, .080, .085, .080, .060], 24)
    poils = np.clip(.5 + bruit(c_ * 7, t_ * 1.4, 3, 4) * 1.5, 0, 1)
    m_ = sstep(.02, .16, I_) * (1 - sstep(.45, 1.0, t_) * sstep(.62, .42, poils))
    for x, z, l, w in ((-4.4, 4.6, 3.6, .015), (-1.2, 2.2, 6.4, .022), (3.0, -1.8, 5.2, .020)):
        k, _, _ = trait([f(x, z), f(x + .1, z - l * .6), f(x + .1, z - l)], [w * 1.4, w * .8, w * 1.4], 12)
        m_ = np.maximum(m_, sstep(.02, .25, k))
    T.couvre(np.array((.020, .020, .040)) * (1 + 1.6 * poils[..., None]), m_ * al * .97)
    for s in (1, -1):                                                            # le regard
        q = f(s * 3.3, .05)
        k, _, _ = trait([f(s * 1.2, -.9), f(s * 3.3, .15), f(s * 6.0, 1.5)], [.010, .052, .006], 16)
        T.couvre((.016, .006, .012), sstep(.05, .30, k) * al)
        T.ajoute(sstep(.034, .018, np.hypot(X - q[0], Y - q[1])) * sstep(.05, .30, k) * 1.5, (2.6, .30, .26))
        T.ajoute(sstep(.012, .004, np.hypot(X - q[0] + .008, Y - q[1] - .010)) * 1.6, (2, 1.7, 1.6))
        halo(T, q, .15, (1.6, .06, .08), .6, 1.3, .6)
    sujet(T, ib, (2.2, .20, .26), (1.0, 1.2, 2.2), 1.3, .5, 1.0)
    etincelles(T, 30, (0, 0), 1.2, SANG, 5, None, .5, .0055, .05, 2.0, .6)
    fini(T, "p14_1")


def a2():
    """Rature : un grand cercle d'encre a la plume, des pages tranchees volent."""
    base()
    encre()
    papier_()
    g = np.random.default_rng(6)
    o = []
    for i, (x, y, z, s, r) in enumerate(((-6, -4, 7, 25, (18, 24, -14)), (12, -14, -12, 21, (-22, -30, 30)), (-22, 4, -20, 15, (40, 20, 60)), (25, 2, 20, 15, (-35, 38, -40)), (-26, -6, 27, 12, (20, -44, 20)), (4, 8, 33, 11, (50, 10, 80)), (30, -8, -28, 11, (-50, 30, 10)))):
        u, w = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(-1, 1, 33))
        coupe = .42 * u + .10 + .05 * np.sin(u * 9 + i)                           # chaque page est tranchee en biais
        for cote in (0, 1):
            h = np.where(cote, np.maximum(w, coupe), np.minimum(w, coupe))
            V = np.stack([u * s * .72, 2.2 * np.sin(u * 2 + i) + 1.5 * h ** 2 * (1 if i % 2 else -1), h * s + (s * .11 if cote else -s * .11)], 2)
            F = [(a * 25 + b, a * 25 + b + 1, a * 25 + b + 26, a * 25 + b + 25) for a in range(32) for b in range(24)]
            q = mesh("page", V.reshape(-1, 3), F, M["page_"])
            apply_mod(q, "SOLIDIFY", thickness=.7)
            o.append(place(q, (x, y, z), r))
            for j_ in range(int(s / 3.2)):                                          # lignes d'ecriture
                z0 = -.86 + 1.72 * j_ / max(1, int(s / 3.2) - 1)
                m_ = (z0 > .42 * 0 + .22) if cote else (z0 < -.10)
                if m_:
                    P = np.array([(uu * s * .72, 2.2 * math.sin(uu * 2 + i) + 1.5 * z0 ** 2 * (1 if i % 2 else -1) - .8, z0 * s + (s * .11 if cote else -s * .11) + (.35 if k % 2 else -.35)) for k, uu in enumerate(np.linspace(-.80, g.uniform(.45, .80), 22))])
                    o.append(place(tu(P, .32, 4, "encre_i"), (x, y, z), r))
    vue(55, 36)
    lumiere((1, .94, .84), 2.6, (1, .14, .14), 8, (.62, .72, 1), 8, (.10, .095, .13))
    im = photo(o)
    T = Toile()
    fond_encre(T, (0, 0), 1.4, 3)
    halo(T, (0, 0), .70, (1.1, .05, .07), .8)
    sujet(T, im, (2.0, .50, .42), (1.2, 1.4, 2.2), .92, .85, 1.1)

    def cercle(R, a0, a1, w, inc, ecr, seed, op=1.0):
        """Coup de pinceau circulaire : noir d'encre, bord de cire en feu, fin seche."""
        q = math.radians(inc)
        x, y = X * math.cos(q) + Y * math.sin(q), (-X * math.sin(q) + Y * math.cos(q)) / ecr
        r, s = np.hypot(x, y), 1 if a1 > a0 else -1
        t = ((np.degrees(np.arctan2(y, x)) - a0) * s % 360) / abs(a1 - a0)
        W = w * np.where(t <= 1, np.clip(t * 6, 0, 1) ** .5 * (1 - .55 * t), 0) + 1e-4
        u = (r - R) / W + .16 * bruit(np.cos(t * 6) * 2, np.sin(t * 6) * 2, 3, seed)
        poil = np.clip(.5 + 1.6 * bruit(u * 5, t * 2.5, 3, seed + 2), 0, 1)
        plein = sstep(1.0, .86, np.abs(u)) * (t <= 1) * (1 - sstep(.40, 1.0, t) * sstep(.62, .40, poil))
        bord = np.exp(-((u + .98) / .15) ** 2) * (t <= 1) * np.clip(t * 8, 0, 1) * np.clip(1 - t, 0, 1) ** .3
        T.assombrit(flou(plein.astype(np.float32), 8) * .55 * (1 - plein))
        T.couvre(np.array((.012, .012, .026)) * (1 + 3.4 * poil ** 3)[..., None], plein * op)
        T.ajoute(flou(bord.astype(np.float32), 6) * .8, (1.7, .07, .09))
        T.ajoute(bord * 1.25, (2.4, .30, .26))
    cercle(.74, 215, -95, .155, 0, .94, 4)
    cercle(.60, 20, 175, .060, 24, .62, 9)
    for a in np.radians((-98, -60, -20, 200, 130)):                                 # gouttes projetees
        for k in range(4):
            c = np.array((math.cos(a + g.normal() * .15), math.sin(a + g.normal() * .15))) * g.uniform(.86, 1.05)
            r = g.uniform(.008, .026)
            T.couvre((.014, .014, .030), sstep(r + .006, r, np.hypot(X - c[0], Y - c[1])))
    q, t, _ = trait([(-1.05, -.50), (0, .02), (1.05, .54)], [.004, .040, .004], 20)     # la rature traverse tout
    T.ajoute(flou(np.clip(q, 0, 1), 7) * 1.1, (1.8, .08, .10))
    T.ajoute(np.clip(q, 0, 1) ** .7 * 1.6, (2.6, .75, .62))
    etincelles(T, 50, (0, 0), 1.2, SANG, 7, None, .5, .0055, .08, 2.1, .5)
    fini(T, "p14_2")


def a3():
    """Signature : son sceau de cire se fend, la lumiere va jaillir."""
    base()
    encre()
    papier_()
    mk("cire_i", (.50, .016, .028), .20, lo=.5, hi=1.9, edge=1.8, scale=.05, ao=9, bump=.05, cavity=.95)
    gemme("rouge", (.60, .010, .012), (1.0, .16, .10), (1, .85, .62), 2.6, .05, .2, .5)
    g = np.random.default_rng(4)
    v = Vol((-52, -18, -52), (52, 12, 52), .75)
    a, q = np.arctan2(v.Z, v.X), np.hypot(v.X, v.Z)
    Rb = 41 + 2.8 * np.sin(a * 3 + 1) + 2.4 * np.sin(a * 5 + 2.2) + 1.6 * np.sin(a * 9 + 1)
    corps_ = np.sqrt(np.maximum(q - Rb + 5, 0) ** 2 + np.maximum(np.abs(v.Y) - 2, 0) ** 2) - 5 + np.minimum(np.maximum(q - Rb + 5, np.abs(v.Y) - 2), 0)
    v.D = np.broadcast_to(corps_, v.n).astype(np.float32).copy()
    cuv = np.maximum(q - 30.5, v.Y + 4.0)                                          # cuvette frappee
    v.D = smax_(v.D, -cuv, 1.4)
    v.add(limb([(x, -3.4, z) for x, z in ((-16, -22), (-3, -4), (13, 22))], [1.6, 2.6, .5], 24), 1.0)
    for t in np.linspace(.22, .90, 7):                                             # plume en relief
        x, z = np.interp(t, [0, .5, 1], [-16, -3, 13]), np.interp(t, [0, .5, 1], [-22, -4, 22])
        l = 17 * math.sin(.5 + 2.1 * t)
        for s, (dx, dz) in ((1, (.95, .30)), (-1, (-.42, .91))):
            v.add(limb([(x, -3.2, z), (x + dx * l * .55, -3.4, z + dz * l * .55 + 1), (x + dx * l * .95, -3.0, z + dz * l * .95 + 4)], [1.3, 2.0, .3], 14), .8)
    fissure = [[(-3, 2), (-14, 9), (-20, 20), (-33, 27), (-46, 38)], [(-3, 2), (8, -7), (13, -19), (26, -26), (34, -44)], [(-3, 2), (10, 8), (22, 7), (34, 14), (50, 13)], [(-14, 9), (-25, 3), (-37, 4), (-50, -4)], [(8, -7), (2, -20), (-4, -30), (-3, -50)]]
    for i, P in enumerate(fissure):
        w = (2.3, 2.1, 1.9, 1.4, 1.4)[i]
        v.sub(limb([(x, -6, z) for x, z in P], [w] * len(P), 30, ((0, 1, 0), 14.0)), .3)
    o = [v.mesh(v.D, M["cire_i"], 90000)]
    lu = [tu([(x, 1.5, z) for x, z in P], w * 1.5, 6, "rouge", 30) for P, w in zip(fissure, (2.3, 2.1, 1.9, 1.4, 1.4))]
    r = []
    for s, x0, inc in ((1, 0, 20), (-1, 0, -26)):                                    # rubans de papier sous le sceau
        u, w = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 60))
        V = np.stack([u * 10, 11 + 3 * np.sin(w * 6 + s), w * 86], 2)
        F = [(a_ * 9 + b, a_ * 9 + b + 1, a_ * 9 + b + 10, a_ * 9 + b + 9) for a_ in range(59) for b in range(8)]
        k = mesh("ruban", V.reshape(-1, 3), F, M["page_"])
        apply_mod(k, "SOLIDIFY", thickness=1.0)
        r.append(place(k, (0, s * 1.5, 0), (0, 45 * s + inc * .3, 0)))
        for j_ in range(26):
            z = -80 + j_ * 6.4
            P = [(xx, 11 + 3 * math.sin(z / 86 * 6 + s) - .8, z + (.7 if i % 2 else -.7)) for i, xx in enumerate(np.linspace(-7.5, g.uniform(4, 7.5), 11))]
            r.append(place(tu(P, .45, 4, "encre_i"), (0, s * 1.5, 0), (0, 45 * s + inc * .3, 0)))
    pose(o + lu, (0, 0, 0), (6, 0, -10))
    vue(55, 34)
    lumiere((1, .95, .90), 2.7, (1, .20, .16), 8, (.70, .75, 1), 7, (.10, .085, .12))
    im = photo(o + lu + r)
    T = Toile()
    fond_encre(T, (0, 0), 1.5, 9, "rayons")
    rayons(T, (0, 0), (2.4, .16, .16), 1.3, 5, 6, 1.25)
    halo(T, (0, 0), .72, (1.7, .07, .08), .7)
    sujet(T, im, (2.6, .50, .40), (1.6, .80, 1.1), .80, .9, 1.7)
    c = proj([(-3, -4, 2)])[0]
    for P, w in zip(fissure, (1, .95, .9, .6, .6)):                                    # lumiere qui sort des fentes
        Q = proj([np.array((x, -6, z)) for x, z in P])
        k, t, _ = trait([tuple(q_) for q_ in Q], [.030 * w, .022 * w, .010 * w], 30)
        T.assombrit(flou(np.clip(k * 2, 0, 1), 5) * .55)
        T.ajoute(flou(np.clip(k, 0, 1), 5) * .75, (2.4, .22, .14))
        T.ajoute(np.clip(k, 0, 1) ** 1.3 * 1.1, (2.4, .9, .55))
        d = Q[-1] - Q[-2]
        d = d / np.linalg.norm(d)
        k, _, _ = trait([Q[-1] - d * .1, Q[-1] + d * .5], [.05 * w, .10 * w], 6)
        T.ajoute(flou(np.clip(k, 0, 1), 5) * .8, (2.0, .28, .18))
    halo(T, c, .26, (2.4, .40, .22), .40, 1.5)
    halo(T, c, .07, (3, 2.2, 1.6), .9, 1.6)
    etincelles(T, 64, c, 1.3, SANG, 6, None, .5, .006, .08, 2.4, .3)
    fini(T, "p14_3")


def smax_(a, b, k):
    h = np.clip(.5 + .5 * (a - b) / k, 0, 1)
    return b * (1 - h) + a * h + k * h * (1 - h)


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p14_P", "p14_0", "p14_1", "p14_2", "p14_3"], "sorts_p14", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
