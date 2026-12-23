"""Les cinq icones de sorts de Ferreol (256 x 256), dans la peinture de icones.py.

P Dans le mille   0 Traversier   1 Piege a rail   2 Filet   3 Terminus
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_ferreol:P 0 1 2 3'   puis   'sorts_ferreol:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_ferreol as F_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
PHARE = (1.0, .74, .16)
OR_ = [(0, (.030, .010, .002)), (.25, (.30, .11, .010)), (.55, (1.15, .55, .060)), (.82, (2.0, 1.45, .45)), (1, (2.9, 2.6, 1.7))]
G_, D_ = (3.0, 1.9, .5), (.55, .85, 1.6)                                         # contre-jours : phare a gauche, nuit a droite
CLE_ = dict(cle=(1, .93, .80), kc=2.5, g=(1, .62, .16), kg=9, d=(.40, .55, 1), kd=5, amb=(.085, .080, .090))


def mat_():
    base()
    sys.modules["atelier"].MOTIFS.clear()                                             # les images d'avant sont parties avec la scene
    F_.matieres_()
    mk("ame", (.34, .34, .36), .24, .95, lo=.5, hi=1.9, edge=2.0, scale=.05, ao=6, bump=.05, cavity=.9)
    mk("plomb", (.11, .11, .125), .42, .7, lo=.5, hi=1.9, edge=1.9, scale=.05, ao=6)
    mk("chanvre", (.62, .42, .17), .75, lo=.5, hi=1.7, edge=1.1, scale=.08, ao=5)


def nuit(T, c=(0, 0), k=1.0, seed=3, genre="spirale", acc=(.62, .30, .045)):
    fond(T, (.008, .007, .012), (.036, .030, .040), acc, c, k, .85, seed, genre)


def balle(L=60, r=11):
    """Cartouche de rail, couchee selon -Y (la pointe) : ogive d'acier, ceinture de cuivre, corps en locomotive."""
    o = [tu([(0, -L * .52, 0), (0, -L * .50, 0), (0, -L * .36, 0), (0, -L * .16, 0), (0, 0, 0)], [.2, r * .16, r * .62, r * .93, r], 28, "ame", 26)]
    o += [tu([(0, 0, 0), (0, 1, 0), (0, L * .09, 0), (0, L * .11, 0)], [r, r * 1.10, r * 1.10, r], 28, "cuivre_"), tu([(0, L * .11, 0), (0, L * .40, 0)], r * .97, 28, "laiton")]
    for y in (.17, .24, .31):
        o.append(tu([(0, L * y - .8, 0), (0, L * y + .8, 0)], r * 1.04, 28, "corps"))
    o.append(tu([(0, L * .40, 0), (0, L * .42, 0), (0, L * .47, 0), (0, L * .48, 0)], [r * .8, r * 1.12, r * 1.12, r], 28, "laiton"))
    return o


def p():
    """Dans le mille : la balle sort de la lunette, pile au centre du reticule."""
    mat_()
    o = []
    for r, a, m_ in ((46, 5.2, "laiton"), (39.5, 2.2, "corps")):
        q = np.linspace(0, TAU_, 73)
        o.append(tu(np.stack([np.cos(q) * r, 0 * q + 8, np.sin(q) * r], 1), a, 14, m_))
    for i in range(12):
        q = (i + .5) * TAU_ / 12
        o.append(H.blob((math.cos(q) * 46, 2.6, math.sin(q) * 46), (2.0, 1.6, 2.0), "fer", sub=2))
    for q in range(4):                                                            # fils du reticule
        d = np.array((math.cos(q * PI / 2), 0, math.sin(q * PI / 2)))
        o.append(tu([d * 40 + (0, 8, 0), d * 26 + (0, 8, 0), d * 17 + (0, 8, 0)], [1.9, 1.5, .3], 8, "corps"))
    b = balle(74, 15)
    pose(b, (0, -6, 0), (0, 0, 0))
    pose(b, (0, 0, 0), (-24, 0, 0))
    pose(b, (0, 0, 0), (0, 0, 32))
    pose(b, (2, -8, 1))
    vue(54, 34)
    lumiere(**CLE_)
    io, ib = photo(o), photo(b)
    T = Toile()
    nuit(T, (0, 0), 1.5, 4, "rayons")
    q = np.hypot(X, Y)
    T.couvre((.020, .014, .010), sstep(.80, .76, q) * .55)
    halo(T, (0, 0), .62, (1.6, .80, .10), 1.0, 1.8)
    for R, k in ((.60, .8), (.40, .9), (.22, 1.0)):
        anneau(T, (0, 0), R, .020, PHARE, 1.0, k, int(R * 9), .3)
    rayons(T, (0, 0), (2.2, 1.3, .25), 1.7, 5, 8, .95)
    sujet(T, io, G_, D_, 1.25, .85, 1.3)
    L = []
    g = np.random.default_rng(3)
    for i in range(14):                                                           # eclats qui jaillissent du centre
        a = i * TAU_ / 14 + g.normal() * .1
        u = np.array((math.cos(a), math.sin(a)))
        L.append(([u * .02, u * .20, u * g.uniform(.38, .62)], [.05, .035, .002]))
    feu(T, L, OR_, 5, .03, 1.0, 2.6, .35, .5, .9)
    sujet(T, ib, (3.4, 2.2, .6), (.9, 1.0, 1.4), 1.35, .95, 1.35)
    f = proj([np.array((0, -44, 0)) @ rot(-24, 0, 0).T @ rot(0, 0, 32).T + (2, -8, 1)])[0]
    halo(T, f, .20, (2.4, 1.7, .5), .8, 1.6)
    halo(T, f, .06, (3, 3, 2.6), 1.3, 1.6)
    etincelles(T, 40, (0, 0), 1.1, OR_, 6, None, .5, .006, .09, 2.4, .3)
    fini(T, "p42_P")


def a0():
    """Traversier : la balle perce deux plaques de tole d'affilee et ne ralentit pas."""
    mat_()
    g = np.random.default_rng(2)
    b = balle(70, 12.5)
    pose(b, (0, 0, 0), (0, 0, 90))
    pose(b, (14, 0, 0))
    pl, ec = [], []
    for i, x in enumerate((-30, 2)):                                               # plaques vues de trois quarts, dechirees autour du trou
        n, m = 48, 5
        r0 = 15.5 + 2.2 * np.abs(((np.arange(n) * 9 / n) % 1) - .5) * 2 + g.uniform(-.6, .6, n)
        a = np.arange(n) * TAU_ / n
        V = []
        for t in np.linspace(0, 1, m):
            c_ = np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a)))
            R = r0 * (1 - t) + 37 / c_ ** .9 * t
            V.append(np.stack([x + 9 * (1 - t) ** 5 + 0 * a, np.cos(a) * R, np.sin(a) * R], 1))
        G = np.array(V)
        G2 = G + (2.8, 0, 0)
        P = np.concatenate([G.reshape(-1, 3), G2.reshape(-1, 3)])
        K = lambda s, j_, k_: s * n * m + j_ * n + k_ % n
        Q = [f for j_ in range(m - 1) for k_ in range(n) for f in ((K(0, j_, k_), K(0, j_, k_ + 1), K(0, j_ + 1, k_ + 1), K(0, j_ + 1, k_)), (K(1, j_, k_), K(1, j_ + 1, k_), K(1, j_ + 1, k_ + 1), K(1, j_, k_ + 1)))]
        Q += [f for k_ in range(n) for f in ((K(0, 0, k_), K(1, 0, k_), K(1, 0, k_ + 1), K(0, 0, k_ + 1)), (K(0, m - 1, k_), K(0, m - 1, k_ + 1), K(1, m - 1, k_ + 1), K(1, m - 1, k_)))]
        q = mesh("plaque", P, Q, M["fonte" if i else "rouille_"])
        F_.bpy_normales(q)
        for y in (-30, 30):
            for z in (-30, 30):
                pl.append(H.blob((x - .6, y, z), (2.0, 3.0, 3.0), "laiton", sub=2))
        pl.append(q)
        for k_ in range(10):
            a_ = g.uniform(0, TAU_)
            r_ = g.uniform(16, 33)
            c = np.array((x + g.uniform(8, 26), math.cos(a_) * r_, math.sin(a_) * r_))
            d = np.array((.8, math.cos(a_) * .6, math.sin(a_) * .6))
            ec.append(tu([c - d * 3, c, c + d * g.uniform(5, 9)], [.2, g.uniform(1.0, 2.2), .1], 5, "fer", None, False))
    tout = pl + ec
    for grp in (b, tout):
        pose(grp, (0, 0, 0), (0, 0, -34))
        pose(grp, (0, 0, 0), (0, -14, 0))
    vue(56, 34, 4)
    lumiere(**CLE_)
    ip, ib = photo(tout), photo(b)
    T = Toile()
    u = proj([np.array((60., 0, 0)) @ rot(0, 0, -34).T @ rot(0, -14, 0).T])[0] - proj([np.array((-60., 0, 0)) @ rot(0, 0, -34).T @ rot(0, -14, 0).T])[0]
    u = u / np.linalg.norm(u)
    n_ = np.array((-u[1], u[0]))
    fond(T, (.008, .007, .012), (.036, .030, .040), (.70, .34, .05), tuple(u * .4), 1.4, .9, 6, (math.degrees(math.atan2(u[1], u[0])),))
    sujet(T, ip, G_, D_, 1.15, .8, 1.3)
    g = np.random.default_rng(8)
    L = []
    for i in range(9):
        q = n_ * g.uniform(-.15, .15) + u * .25
        L.append(([q, q - u * .5 + n_ * g.normal() * .02, q - u * 1.0 + n_ * g.normal() * .05, q - u * 1.8], [.05, .085, .05, .01]))
    feu(T, L, OR_, 4, .05, 1.0, 2.2, .45, .7, .92)
    for x in (-30, 2):                                                            # le bord des trous rougeoie
        c = proj([np.array((x + 6., 0, 0)) @ rot(0, 0, -34).T @ rot(0, -14, 0).T])[0]
        halo(T, c, .26, (1.9, .9, .12), .7, 1.7)
    sujet(T, ib, (3.2, 2.1, .6), (1.6, 1.5, 1.3), 1.45, .95, 1.35)
    f = proj([np.array((58., 0, 0)) @ rot(0, 0, -34).T @ rot(0, -14, 0).T])[0]
    halo(T, f, .26, (2.4, 1.6, .4), .9, 1.5)
    halo(T, f, .07, (3, 3, 2.6), 1.4, 1.6)
    for s in (1, -1):                                                             # onde de proue
        k, _, _ = trait([f + u * .03, f - u * .28 + n_ * s * .22, f - u * .70 + n_ * s * .40], [.004, .024, .002], 10)
        T.ajoute(np.clip(k, 0, 1) * 1.1, (2.4, 1.7, .6))
    etincelles(T, 44, tuple(f - u * .3), 1.1, OR_, 6, None, .5, .006, .10, 2.4)
    fini(T, "p42_0")


def a1():
    """Piege a rail : les machoires ouvertes, dents en tire-fonds, le ressort arme qui luit."""
    mat_()
    o = F_.piege()
    pose(o, (-5.0, -25.5, -122.0))
    for q in o:                                                                    # la chaine et son piquet restent au crochet
        q.hide_render = bool(getV(q)[:, 2].mean() < -27 or getV(q)[:, 2].min() < -36)
    pose(o[:11], (0, 0, 0), (-58, 0, 0))                                            # les machoires se relevent, pretes a claquer
    pose(o[11:22], (0, 0, 0), (12, 0, 0))
    pose(o, (0, 0, 0), (0, 0, 180))
    o = [q for q in o if not q.hide_render]
    for q in o[:22]:
        P = getV(q)
        setV(q, P * (1, 1.12, 1.12))
    pose(o, (0, 0, 0), (0, 0, 0), 1.42)
    pose(o, (0, 0, 0), (0, 14, 0))
    pose(o, (0, 0, 0), (-50, 0, 0))
    pose(o, (0, 0, -6))
    vue(47, 34, 0)
    lumiere(**CLE_)
    point((0, -8, 4), (1, .68, .16), 34, 6)
    im = photo(o)
    T = Toile()
    nuit(T, (0, -.05), 1.4, 9)
    halo(T, (0, -.02), .72, (1.6, .78, .09), 1.0, 1.9, .75)
    anneau(T, (0, -.10), .95, .034, PHARE, .62, .9, 4, .4)
    sujet(T, im, G_, D_, 1.45, .95, 1.35)
    c = proj([(0, 0, -6)])[0]
    halo(T, c, .30, (2.2, 1.3, .22), .9, 1.6, .8)
    halo(T, c, .10, (3, 2.8, 1.8), 1.0, 1.6, .8)
    for s in (1, -1):                                                             # crocs de lumiere : le piege va claquer
        arc(T, (0, .02), .86, 90 - s * 74, 90 - s * 16, .09, OR_, .92, 0, 3, .9, 1.0, .7)
    etincelles(T, 34, tuple(c), 1.0, OR_, 7, 90, .9, .006, .07, 2.2, .1)
    fini(T, "p42_1")


def a2():
    """Filet : la maille lestee s'ouvre en grand, tiree d'un canon en bas a gauche."""
    mat_()
    n = 8
    g = np.random.default_rng(5)

    def nappe(u, v):                                                              # u, v dans -1..1 : cloche qui s'ouvre vers nous
        r = np.hypot(u, v)
        bord = np.maximum(np.abs(u), np.abs(v))
        return np.stack([u * 45 * (1 + .10 * np.cos(v * 5)), -26 * bord ** 2 + 6 * np.sin(u * 4 + v * 3), v * 45 * (1 + .10 * np.cos(u * 5 + 1))], -1)
    o, t = [], np.linspace(-1, 1, 30)
    for i in range(n):
        q = i / (n - 1) * 2 - 1
        e = 1.15 + .9 * (abs(q) == 1)
        o += [tu(nappe(0 * t + q, t), e, 8, "chanvre"), tu(nappe(t, 0 * t + q), e, 8, "chanvre")]
        for k in range(n):
            w = k / (n - 1) * 2 - 1
            c = nappe(np.array(q), np.array(w))
            coin = abs(q) == 1 and abs(w) == 1
            o.append(H.blob(tuple(c), (2.2,) * 3, "chanvre", sub=2))
            if coin or (max(abs(q), abs(w)) == 1 and (i + k) % 3 == 0):
                r = 7.2 if coin else 4.4
                o += [H.blob(tuple(c * (1.06, 1, 1.06)), (r,) * 3, "plomb", sub=3)]
                a = np.linspace(0, TAU_, 25)
                o.append(tu(c * (1.06, 1, 1.06) + np.stack([np.cos(a) * r, np.sin(a) * r * .3, np.sin(a) * r], 1) * 1.02, .8, 6, "laiton"))
    pose(o, (0, 0, 0), (0, 14, 0))
    pose(o, (0, 0, 0), (-14, 0, -26))
    pose(o, (5, 0, 5), (0, 0, 0), .83)
    vue(58, 36)
    lumiere(**CLE_)
    im = photo(o)
    T = Toile()
    c = np.array((-.86, -.86))
    nuit(T, tuple(c * .4), 1.4, 6, "rayons")
    L = []
    for i in range(13):                                                           # depart de feu du canon
        a = math.radians(45 + (i - 6) * 9)
        u = np.array((math.cos(a), math.sin(a)))
        L.append(([c, c + u * .5, c + u * g.uniform(.8, 1.25)], [.12, .09, .004]))
    feu(T, L, OR_, 5, .10, .95, 2.0, .55, .7, .92)
    halo(T, c, .80, (1.8, .95, .14), 1.0, 1.7)
    sujet(T, im, G_, D_, 1.55, .9, 1.35)
    for a in (22, 45, 68):                                                        # lignes de vitesse vers l'exterieur
        u = np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))
        k, _, _ = trait([u * .62, u * 1.05, u * 1.4], [.002, .016, .010], 4)
        T.ajoute(np.clip(k, 0, 1) * .8, (2.0, 1.4, .5))
    etincelles(T, 44, tuple(c), 1.9, OR_, 7, 45, .4, .006, .09, 2.3)
    fini(T, "p42_2")


def a3():
    """Terminus : la gueule du fusil est une locomotive qui fonce sur vous, phare allume."""
    mat_()
    o = F_.terminus()
    o = [q for q in o if getV(q)[:, 1].min() < -88]                               # seulement la face avant
    pose(o, (0, 100, -10.5))
    pose(o, (0, 0, 0), (0, 0, 20), 2.45)
    pose(o, (0, 0, 2))
    vue(54, 40, 7)
    lumiere(**dict(CLE_, kc=2.0, kg=11, kd=7))
    im = photo(o)
    T = Toile()
    f = proj([np.array((0, -11.5, 9.1)) @ rot(0, 0, 20).T * 2.45 + (0, 0, 2)])[0]
    nuit(T, tuple(f), 1.7, 8, "rayons")
    g = np.random.default_rng(4)
    m = np.zeros((S, S), np.float32)                                              # panache de vapeur de part et d'autre
    for s, x in ((1, .74), (-1, -.74), (1, .30), (-1, -.35)):
        for i in range(4):
            c = (x + s * .06 * i, -.55 + .42 * i + g.normal() * .05)
            m = np.maximum(m, np.exp(-(np.hypot(X - c[0], Y - c[1]) / (.32 + .05 * i)) ** 2))
    fumee(T, m, (.040, .028, .028), (.60, .35, .12), 5, 2.4, (0, .6), .85)
    halo(T, f, .95, (1.5, .80, .13), 1.0, 1.7)
    rayons(T, f, (2.4, 1.6, .45), 1.5, 6, 7, 1.5)
    sujet(T, im, G_, D_, 1.30, 1.0, 1.35)
    halo(T, f, .34, (2.3, 1.5, .38), .75, 1.5)
    halo(T, f, .13, (3.2, 3.0, 2.1), 1.3, 1.9)
    b = proj([np.array((0, -12.0, -.5)) @ rot(0, 0, 20).T * 2.45 + (0, 0, 2)])[0]
    halo(T, b, .13, (2.6, 1.5, .30), 1.2, 2.2)
    halo(T, b, .05, (3, 2.8, 1.8), 1.0, 2.0)
    for q, l in ((0, .95), (180, .95), (90, .5), (270, .5)):
        d = np.array((math.cos(math.radians(q + 4)), math.sin(math.radians(q + 4))))
        k, _, _ = trait([f, f + d * l], [.034, .001], 2)
        T.ajoute(np.clip(k, 0, 1) ** .8 * 1.3, (2.6, 2.1, 1.0))
    for s in (1, -1):                                                             # etincelles des rails
        etincelles(T, 26, (s * .30, -.74), .9, OR_, 6 + s, 90 - s * 60, .35, .006, .11, 2.5)
    fini(T, "p42_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p42_P", "p42_0", "p42_1", "p42_2", "p42_3"], "sorts_p42", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
