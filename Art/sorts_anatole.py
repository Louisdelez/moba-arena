"""Les cinq icones de sorts d'Anatole (256 x 256), dans la peinture de icones.py.

P Droite, gauche   0 Serie   1 Encaisser   2 Coup de tete   3 Projection
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_anatole:P 0 1' 'sorts_anatole:2 3'   puis   'sorts_anatole:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from sorts_hagen import *
from icones import H, M, PI, S, X, Y
import h_anatole as C_

GANT_ = [(0, (.034, .001, .004)), (.25, (.32, .006, .020)), (.55, (1.25, .070, .085)), (.82, (2.2, .55, .35)), (1, (2.9, 2.0, 1.5))]
ROUGE_ = (1.0, .14, .17)
G_, D_ = (3.0, .8, .6), (2.8, 1.4, .9)


def depart():
    base()
    C_.mats3(cuirb=C_.CUIR_((.120, .052, .030)), tweed=C_.S_((.210, .150, .108)), ceint=C_.S_((.360, .018, .026)), laine=C_.S_((.10, .082, .080)), chemise=C_.S_((.430, .375, .300)))
    C_.matieres_()
    mk("noir_", (.012, .008, .010), .6)
    mk("peau_", (.340, .185, .115), .52, lo=.45, hi=1.6, edge=1.5, scale=.06, ao=9, bump=.10)
    mk("dalle", (.105, .090, .100), .8, lo=.45, hi=1.9, edge=1.8, scale=.05, ao=8, bump=.5)
    mk("ombre_", (.040, .014, .020), .7, lo=.6, hi=1.8, edge=1.6, scale=.06, ao=8)


def lampe(k=1.0):
    lumiere((1, .95, .90), 2.6 * k, (1, .14, .12), 8 * k, (1, .60, .34), 7 * k, (.13, .10, .12))


def nuit(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.014, .005, .010), (.060, .012, .022), (.66, .040, .060), c, k, .85, seed, genre)


def poing(miroir=False):
    """Le gant-piston, face a nous : phalanges vers le spectateur, dos de la main en haut."""
    L = montre_seule_(C_.arme_seule())
    if miroir:
        for q in L:
            setV(q, getV(q) * (1, 1, -1))
            q.data.flip_normals()
    pose(L, (0, 0, 0), (90, 0, 0))
    return pose(L, (0, 0, 0), (0, 0, 90))


GARDE = []


def montre_seule_(L):
    """Comme montre_seule, mais garde ce qui a deja ete construit."""
    GARDE.extend(L)
    montre_seule(list(GARDE))
    return L


def p():
    """Droite, gauche : deux poings, l'un attend dans l'ombre, l'autre est chauffe a blanc."""
    depart()
    a, b = poing(), poing(True)
    pose(a, (0, 0, 0), (12, 0, -20), 1.42)
    pose(a, (17, -16, -12))
    pose(b, (0, 0, 0), (8, 0, 20), 1.42)
    pose(b, (-24, 10, 19))
    vue(55, 42)
    lampe(1.0)
    ia = photo(a)
    lumiere((.80, .86, 1), 1.5, (1, .14, .12), 5, (.6, .5, .8), 3, (.10, .09, .13))
    ib = photo(b)
    T = Toile()
    c = proj([(17, -50, -12)])[0]
    nuit(T, tuple(c), 1.4, 4, "rayons")
    sujet(T, ib, (1.6, .5, .5), (1.2, .7, .8), 1.05, .8, 1.2)
    rayons(T, c, (1.7, .20, .14), 1.2, 4, 5, 1.2)
    halo(T, c, .72, (1.5, .16, .12), .8, 1.8)
    for R, k in ((.80, .8), (.98, .45)):
        arc(T, tuple(c), R, 150, -60, .12, GANT_, 1.0, 0, int(R * 20), k, 1.6, .85)
    sujet(T, ia, G_, D_, 1.45, .95, 1.35)
    etincelles(T, 46, tuple(c), 1.15, GANT_, 6, None, .5, .006, .10, 2.4, .55)
    fini(T, "p62_P")


def a0():
    """Serie : le poing de fer part a l'horizontale, deux ondes de choc."""
    depart()
    L = montre_seule(C_.arme_seule())
    pose(L, (0, 0, 0), (0, 0, 180))                                                # l'avant vers la droite, le dos de la main vers nous
    pose(L, (0, 0, 0), (-14, 0, -24), 1.32)
    pose(L, (0, 0, 0), (0, -20, 0))
    pose(L, (-13, 0, -7))
    vue(55, 40)
    lampe(1.1)
    im = photo(L)
    T = Toile()
    c = np.array((.62, .33))
    nuit(T, tuple(c), 1.5, 6, (20,))
    d, n = u_(20), u_(110)
    feu(T, [([c - d * .35 + n * y * .6, c - d * 1.0 + n * y, c - d * 2.0 + n * y * 1.3], [.02, w, .01]) for y, w in ((-.42, .10), (-.18, .13), (.10, .13), (.36, .10), (.60, .05))], GANT_, 4, .05, .8, 2.2, .45, .5, .85)
    for q, R, k in ((.02, .50, 1.0), (-.36, .40, .65)):                              # deux coups : deux anneaux, vus de trois quarts
        e = c + d * q
        x, y = (X - e[0]) * d[0] + (Y - e[1]) * d[1], (X - e[0]) * n[0] + (Y - e[1]) * n[1]
        r = np.hypot(x / .34, y)
        w = np.exp(-((r - R) / .035) ** 2) + .35 * sstep(R, R - .22, R * 1.0 + np.abs(r - R)) * 0
        T.ajoute(w * k, (2.4, .60, .36))
        T.ajoute(np.exp(-np.abs(r - R) / .10) * .45 * k, (1.3, .10, .10))
    sujet(T, im, G_, D_, 1.40, .95, 1.35)
    eclat(T, c + d * .06, GANT_, .34, 1.1, ((20, .55), (110, .62), (-70, .62), (62, .36), (-22, .36)), .030)
    vitesse(T, [([c - d * .5 + n * y, c - d * 1.2 + n * y, c - d * 2 + n * y], .010) for y in (-.62, .52, .74)], (1.8, .40, .24), .9, im.a)
    etincelles(T, 54, tuple(c), 1.0, GANT_, 6, 20, .9, .0065, .11, 2.5)
    fini(T, "p62_0")


def a1():
    """Encaisser : le manometre monte dans le rouge, derriere un bouclier de vapeur."""
    depart()
    b = [C_.tour([(26, 0), (28, 5), (33, 6.5), (34, 14), (31, 17.5), (28.5, 16.6), (27.6, 12.5), (.05, 12.5)], "cuivre_a", "y", (0, 0, 0), 48)]
    b.append(C_.tour([(27.4, 12.7), (.05, 13.0)], "cadran", "y", (0, 0, 0), 48, angle=0))
    for i in range(12):
        a = i * TAU_ / 12
        b.append(H.blob((math.cos(a) * 31.2, 17.0, math.sin(a) * 31.2), (1.9, 1.4, 1.9), "fer_c", sub=2))
    at = lambda a, r, y=14.0: (-math.cos(math.radians(a)) * r, y, math.sin(math.radians(a)) * r)      # apres le demi-tour, a = angle lu par nous
    for i in range(15):
        a = 215 - i * 250 / 14
        g_ = i % 2 == 0
        b.append(tu([at(a, 24.5), at(a, 17.5 if g_ else 20.5)], [1.25 if g_ else .8] * 2, 6, "feu_r" if i > 9 else "noir_", None, False))
    a = np.linspace(38, -35, 25)
    b.append(tu([at(q, 25.6, 13.6) for q in a], 1.3, 6, "feu_r"))
    b.append(C_.net(C_.tranche([at(-14 + 180, 7, 15.6), at(-14, 0, 15.8), at(-14, 23, 15.4)], [(0, 3.0), (.25, 2.6), (1, .1)], [(0, 3.0), (.25, 2.6), (1, .1)], [(0, 1.0), (1, .6)], [(-1, .3, "laque"), (0, 1, "laque"), (1, .3, None)], 10, nrm=(0, 1, 0), angle=16)[0], 16))
    b.append(H.blob((0, 16.4, 0), (4.4, 2.2, 4.4), "cuivre_a", sub=3))
    b.append(tu([(0, 6, -33), (0, 6, -40), (0, 6, -52)], [6.5, 5.2, 5.2], 14, "cuivre_a"))      # raccord
    b.append(tu([(0, 6, -39), (0, 6, -43)], [7.6, 7.6], 6, "fer_h", None, False))
    b = [q for q in b]
    montre_seule(b)
    pose(b, (0, 0, 0), (0, 0, 180))
    pose(b, (0, 0, 0), (-8, 7, 14), 1.02)
    pose(b, (0, 0, 2))
    vue(56, 36)
    lampe(1.1)
    im = photo(b)
    T = Toile()
    nuit(T, (0, .05), 1.4, 8)
    m = np.exp(-(np.abs(np.hypot(X, Y - .02) - .86) / .16) ** 2) * (.35 + .9 * np.clip(.5 + bruit(X * 2.6, Y * 2.6, 4, 5), 0, 1))
    fumee(T, np.clip(m, 0, 1), (.10, .012, .022), (.80, .22, .20), 4, 2.6, (.4, .8), .9)
    for a0_, a1_ in ((205, 100), (85, -20), (-35, -140)):                            # trois plaques de bouclier
        arc(T, (0, .02), .90, a0_, a1_, .10, GANT_, 1.0, 0, 3 + a0_ % 7, 1.0, 1.0, .9, .6)
        arc(T, (0, .02), .90, a1_, a0_, .10, GANT_, 1.0, 0, 9 + a0_ % 7, .8, 1.0, .9, .6)
    sujet(T, im, G_, D_, 1.35, .95, 1.3)
    c = proj([(20, -16, -4)])[0]
    halo(T, c, .34, (2.4, .20, .12), .9, 1.6)
    halo(T, (-.26, .34), .16, (1.6, 1.4, 1.3), .5, 1.6)                             # reflet du verre
    etincelles(T, 36, (0, .05), 1.2, GANT_, 5, None, .5, .0055, .07, 2.2, .7)
    fini(T, "p62_1")


def casque(genre):
    """Heaume : timbre, bandeau, nasal, fente des yeux ; cimier de crin ou arete."""
    q = [lathe([(.05, 21), (6, 20.4), (12, 17.5), (15.5, 11), (16.2, 2), (15.4, -9), (14.2, -17), (12.6, -19)][::-1], 32, M["fer_c"], "heaume", cap=False)]
    s = np.linspace(0, TAU_, 41)
    for z, r, w, m_ in ((-18, 13.8, 1.5, "cuivre_a"), (5.5, 16.6, 1.7, "cuivre_a")):
        q.append(tu(np.stack([np.cos(s) * r, np.sin(s) * r, 0 * s + z], 1), w, 8, m_))
    q.append(tu([(0, -16.2, 6), (0, -18.4, -4), (0, -17.0, -17)], [2.8, 2.6, 1.6], 8, "cuivre_a", 11, False))
    for x in (1, -1):
        q.append(H.blob((x * 7.4, -14.6, -1.5), (5.2, 2.6, 1.9), "noir_", sub=3))
        q.append(H.blob((x * 7.2, -16.6, -1.4), (1.5, .8, .9), "feu_j", sub=2))
        for i in range(3):
            q.append(H.blob((x * (5.5 + 2.6 * i), -14.4 + 1.2 * i, -10.5), (.9, .8, .9), "noir_", sub=1))
    if genre:
        q.append(tu([(0, -13, 18), (0, -5, 27), (0, 8, 28), (0, 18, 19), (0, 22, 4)], [1.0, 4.0, 4.6, 3.6, .3], 9, "laque", 18))
    else:
        q.append(tu([(0, -15, 14), (0, -4, 22), (0, 9, 20), (0, 16, 10)], [.6, 2.0, 2.0, .6], 6, "fer_h", 16, False))
    return q


def a2():
    """Coup de tete : celui de devant et celui de derriere, tires l'un vers l'autre, front contre front."""
    depart()
    A_, B_ = casque(True), casque(False)
    montre_seule(A_ + B_)
    for L, s in ((A_, -1), (B_, 1)):
        pose(L, (0, 0, 0), (0, 0, 40 * -s), 1.52)                                    # chacun regarde vers le choc
        pose(L, (0, 0, 0), (0, -26 * s, 0))
        pose(L, (s * 30, 0, -13))
    vue(55, 36)
    lampe(1.0)
    im = photo(A_ + B_)
    T = Toile()
    c = np.array((0, .20))
    nuit(T, tuple(c), 1.5, 7, "rayons")
    for s in (1, -1):                                                              # l'attraction : deux trainees qui convergent
        feu(T, [([(s * .30, y * .4 - .1), (s * .70, y * .9 - .15), (s * 1.3, y * 1.4 - .2)], [.02, w, .02]) for y, w in ((-.55, .10), (-.15, .13), (.25, .12), (.62, .08))], GANT_, 5 + s, .05, .85, 2.2, .3, .5, .9)
    sujet(T, im, G_, D_, 1.20, .95, 1.35)
    halo(T, c, .50, (1.8, .30, .16), .9, 1.6)
    eclat(T, c, GANT_, .34, 1.15, ((90, .62), (-90, .50), (48, .46), (132, .46), (-48, .30), (228, .30)), .034)
    for i, (x, y, r) in enumerate(((-.50, .70, .12), (.46, .74, .14), (-.20, .86, .09), (-.80, .56, .08), (.82, .58, .09))):      # etoiles d'etourdissement
        a = np.arctan2(Y - y, X - x) + i * .4
        q = np.hypot(X - x, Y - y)
        b = np.abs(((a * 5 / TAU_ + .25) % 1) - .5) * 2
        k = sstep(0, .018, r * (.42 + .58 * b ** 1.25) - q)
        T.ajoute(flou(k, 5) * .6, (1.8, .55, .20))
        T.couvre(np.asarray((2.6, 1.8, .85)), k)
    etincelles(T, 40, tuple(c), 1.0, GANT_, 6, 90, 1.4, .006, .09, 2.3)
    fini(T, "p62_2")


def a3():
    """Projection : un corps decrit un grand arc et s'ecrase, les paves sautent."""
    depart()
    B_ = ((-60, -26, -64), (64, 26, 64))
    b = [silhouette([([(11, 0, -10), (6, 0, 1), (0, 0, 12)], [11.5, 9.0, 8.6]), ([(-3, 2, 13), (-19, 5, 22), (-17, 4, 41)], [7.4, 6.0, 4.6]), ([(1, -2, 15), (-13, -6, 5), (-31, -7, 9)], [7.4, 6.0, 4.6])], "ombre_", 2.6, .8, 20000, B_)]      # un corps lance tete la premiere
    b.append(silhouette([([(17, 1, -5), (33, 3, -1), (42, 2, 14)], [5.6, 4.6, 3.6]), ([(6, -2, -17), (-9, -7, -24), (-21, -8, -13)], [5.6, 4.6, 3.6])], "chemise", 1.6, .8, 14000, B_))
    b.append(silhouette([([(-17, 4, 38), (-16.4, 4, 47)], [5.6, 5.4]), ([(-16.4, 4, 48), (-8.5, 4, 51.5)], [5.2, 3.8]), ([(-28, -7, 8.4), (-38, -7.4, 10.4)], [5.6, 5.4]), ([(-38, -7.4, 10.6), (-41.5, -7.4, 19)], [5.2, 3.8])], "cuirb", 1.4, .8, 14000, B_))
    b += [H.blob((43, 2, 17.5), (4.4, 4.0, 4.8), "chemise", sub=3), H.blob((-23, -8, -9.5), (4.4, 4.0, 4.8), "chemise", sub=3)]
    h = [H.blob((0, 0, 0), (9.4, 9.8, 10.4), "fer_c", sub=3), tu([(0, -9.4, 7), (0, -11.6, -1), (0, -9.4, -8)], [1.2, 1.5, 1.0], 6, "cuivre_a", 9, False), tu(np.stack([np.cos(np.linspace(0, TAU_, 33)) * 9.7, np.sin(np.linspace(0, TAU_, 33)) * 10.1, 0 * np.linspace(0, 1, 33) - 1.0], 1), 1.5, 7, "cuivre_a")]
    pose(h, (0, 0, 0), (0, 150, 0))
    pose(h, (24, 0, -27))
    b += h
    s = np.linspace(0, TAU_, 33)
    b.append(tu(np.array([(2.5, 0, 7)]) + np.outer(np.cos(s), (.87, 0, .50)) * 9.6 + np.outer(np.sin(s), (0, 1, 0)) * 9.6, 1.9, 7, "laque"))
    pose(b, (0, 0, 8), (0, 0, 0), .92)
    g = np.random.default_rng(5)
    s_ = []
    for i in range(30):                                                            # paves souleves en couronne
        a = g.uniform(0, TAU_)
        r = g.uniform(14, 50)
        h = max(0, 1 - abs(r - 27) / 16) * g.uniform(6, 22)
        q = H.blob((0, 0, 0), tuple(g.uniform(4.5, 8.5, 3) * (1, 1, .7)), "dalle", sub=2)
        C_.tailler(q, 3.4, .95)
        pose([q], (16 + math.cos(a) * r, math.sin(a) * r * .8, -53 + h * .7), tuple(g.uniform(-30, 30, 3)))
        s_.append(q)
    montre_seule(b + s_)
    vue(56, 36, 7, 0)
    lampe(1.1)
    ib, is_ = photo(b), photo(s_)
    T = Toile()
    c = np.array((.36, -.52))
    nuit(T, tuple(c), 1.5, 5, "rayons")
    arc(T, (-.34, -.62), .92, 196, 30, .46, GANT_, 1.22, 0, 3, 1.0, 1.8, .95, .9)      # la trajectoire
    arc(T, (-.32, -.62), .70, 186, 40, .12, GANT_, 1.18, 0, 8, .6, 1.4, .8, .8)
    halo(T, c, .70, (1.8, .20, .12), 1.0, 1.7)
    rayons(T, c, (2.0, .35, .18), 1.3, 4, 5, 1.0)
    sujet(T, ib, (3.0, .9, .6), (3.0, 1.4, .8), 1.35, .9, 1.35)
    sujet(T, is_, (2.4, .8, .5), (2.8, 1.2, .7), 1.35, .9, 1.35)
    eclat(T, c, GANT_, .34, 1.1, ((0, .75), (180, .75), (28, .45), (152, .45), (62, .30), (118, .30)), .030)
    etincelles(T, 56, tuple(c), 1.15, GANT_, 6, 90, 1.0, .0065, .10, 2.5)
    fini(T, "p62_3")


if __name__ == "__main__":
    lancer(dict(zip("P0123", (p, a0, a1, a2, a3))), 62, "sorts_p62")
