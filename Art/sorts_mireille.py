"""Les cinq icones de sorts de Mireille (256 x 256), dans la peinture de icones.py.

P Dot   0 Aiguille ricochet   1 Elan   2 Fil de soie   3 Valse
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_mireille:P 0 1 2 3'   puis   'sorts_mireille:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_mireille as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

MAUVE = (.92, .78, 1.0)
VIO = [(0, (.012, .003, .030)), (.25, (.13, .025, .34)), (.55, (.70, .26, 1.45)), (.82, (1.7, 1.15, 2.4)), (1, (2.7, 2.4, 3.0))]
OR_ = [(0, (.030, .012, .003)), (.25, (.34, .13, .016)), (.55, (1.25, .66, .12)), (.82, (2.2, 1.6, .55)), (1, (2.9, 2.6, 1.7))]
LUNE = [(0, (.004, .012, .024)), (.25, (.05, .15, .28)), (.55, (.50, .90, 1.25)), (.82, (1.4, 1.9, 2.3)), (1, (2.5, 2.8, 3.0))]
ROSE = [(0, (.030, .003, .014)), (.25, (.36, .020, .12)), (.55, (1.30, .22, .60)), (.82, (2.2, 1.15, 1.6)), (1, (2.9, 2.4, 2.7))]
VERT = [(0, (.003, .020, .014)), (.25, (.03, .20, .13)), (.55, (.30, 1.05, .70)), (.82, (1.2, 2.1, 1.7)), (1, (2.4, 2.9, 2.7))]


def matieres_():
    socle(MAUVE)
    C_.matieres_()
    mk("or_b", (.560, .310, .080), .24, .95, lo=.45, hi=1.6, edge=1.8, scale=.08, ao=5, bump=.05, cavity=.9, genre=None)
    mk("cuir_i", (.430, .380, .450), .45, 0.0, lo=.55, hi=1.45, edge=1.6, scale=.09, ao=6, bump=.08, cavity=.9, genre=None)
    mk("ruban_i", (.300, .110, .420), .5, 0.0, lo=.55, hi=1.6, edge=1.3, scale=.08, ao=5, bump=.05, cavity=.9, genre=None)
    mk("dentelle_i", (.700, .640, .720), .6, 0.0, lo=.55, hi=1.3, edge=1.2, scale=.05, ao=8, bump=.08, cavity=.9, genre=None)
    gemme("pierre", (.060, .010, .16), (.55, .16, 1.0), (.92, .74, 1.0), 1.4)


def lum(k=2.8, g=(.60, .30, 1), d=(1, .85, .95), amb=(.12, .10, .14)):
    lumiere((1, .94, .92), k, g, 9, d, 8, amb)


def bague_noces(c, incl, R=17.0, ep=3.6, gemme_=False, mat="or_b"):
    """Une alliance : anneau bombe, filet, et une pierre tenue par six griffes."""
    a = np.linspace(0, TAU_, 65)
    o = [C_.bague_((0, 0, 0), [(R - ep * .5, -ep), (R + ep * .30, -ep * 1.05), (R + ep * .75, -ep * .5), (R + ep * .85, 0), (R + ep * .75, ep * .5), (R + ep * .30, ep * 1.05), (R - ep * .5, ep), (R - ep * .5, -ep)], mat, 56, (0, -1, 0), 30)]
    for s in (1, -1):
        o.append(tu(np.stack([np.cos(a) * (R + ep * .62), 0 * a + s * ep * .78, np.sin(a) * (R + ep * .62)], 1), ep * .17, 6, "argent_m"))
    if gemme_:
        z = R + ep * .7
        o += [C_.tailler(H.blob((0, 0, z + 8.6), (8.8, 7.6, 8.4), "pierre", sub=4), 5.5, .95)]
        for i in range(6):
            b = i * TAU_ / 6 + .3
            d = A3(math.cos(b), math.sin(b) * .86, 0)
            o.append(tu([d * 3 + (0, 0, z - 1), d * 7.4 + (0, 0, z + 3), d * 8.9 + (0, 0, z + 9), d * 6.4 + (0, 0, z + 14.2)], [1.5, 1.35, 1.2, .8], 7, mat))
        o.append(C_.tournage((0, 0, z - 1.5), [(0, 0), (4.8, 0), (7.4, 3.0), (6.2, 4.4), (0, 4.4)], mat, 20, (0, 0, 1), 24))
    pose(o, tuple(c), incl, 1.0)
    return o


def p():
    """Dot : trois alliances enfilees sur le meme fil ; la troisieme pierre vient de se rallumer."""
    matieres_()
    o = bague_noces((4, -6, -2), (0, 14, -22), 22, 4.6, True)
    o += bague_noces((-13, -4, -27), (8, 24, 58), 13.0, 3.0, False)
    o += bague_noces((-33, 4, -38), (-6, -30, -14), 10.5, 2.6, False)
    P = [(-64, 6, -58), (-44, 2, -44), (-30, 0, -33), (-14, 2, -26), (2, 4, -14), (24, 12, 8), (44, 8, 26), (64, 0, 50)]
    o += [tu(spline(np.array(P, float), 60), 1.25, 8, "soie_t"), C_.enroule_fil(P, 24, (1.5, 1.5), (1.5, 1.5), .45, "mauve_b", 330)]
    vue(56, 32, 4, 0)
    lum(3.0, (1, .30, .55), (1, .80, .45))
    im = photo(o)
    T = Toile()
    e = proj([tuple(A3(12, -9, 30))])[0]
    fond(T, (.024, .005, .014), (.095, .018, .044), (.62, .11, .20), tuple(e), 1.45, .95, 5, "rayons")
    rayons(T, e, (1.4, .75, .22), 1.3, 4, 8, 1.3)
    halo(T, e, .75, (1.3, .55, .30), .9, 1.8)
    sujet(T, im, (2.6, .7, 1.1), (3.0, 2.0, .8), 1.4, .95, 1.4)
    halo(T, e, .30, (1.0, .45, 1.9), .75, 1.7)
    for b, l in ((90, .46), (0, .34), (180, .34), (270, .22)):                       # la pierre scintille
        k_, _, _ = trait([e, e + rot2(b) * l], [.030, .002], 2)
        T.ajoute(np.clip(k_, 0, 1) ** .8 * 1.3, (2.7, 2.2, 3.0))
    fleche(T, (.05, -.02), .84, -58, 196, .085, OR_, .95, 3, .13)                    # les sorts reviennent
    etincelles(T, 44, tuple(e), 1.0, OR_, 6, None, .5, .006, .07, 2.4, .25)
    fini(T, "p53_P")


def a0():
    """Aiguille ricochet : le trait casse trois fois ; l'aiguille est au bout, plantee vers nous."""
    matieres_()
    o = C_.aiguille_soie()
    pose(o, (0, 0, -54), (0, 0, 72), 1.0)
    pose(o, (0, 0, 0), (0, 136, 0), .72)
    pose(o, (12, -10, -17), (0, 0, 0), 1.0)
    vue(56, 32, 3, 0)
    lum(3.0)
    im = photo(o)
    T = Toile()
    fond(T, (.010, .005, .030), (.044, .020, .125), (.34, .15, .85), (.2, -.2), 1.4, 1.0, 8, "spirale")
    N = [np.array(q) for q in ((-1.05, -.62), (-.70, .62), (-.12, -.06), (.16, .84), (.40, .20))]
    for i in range(4):
        a, b = N[i], N[i + 1]
        k = .55 + .15 * i
        q, t_, _ = trait([a, b], [.030 + .010 * i, .050 + .010 * i], 2)
        T.ajoute(I.flou(np.clip(q, 0, 1), 12) * .9 * k, VIO[2][1])
        T.couvre(np.asarray(I.rampe(np.clip(np.clip(q, 0, 1) ** .7, 0, 1), VIO)) * (k + .35), sstep(0, .22, q) * k)
    for i, c in enumerate(N[1:4]):                                                 # les rebonds : eclat et onde
        halo(T, c, .26, (1.2, .60, 2.3), 1.1, 1.6)
        halo(T, c, .08, (3, 2.8, 3), 1.6, 1.5)
        anneau(T, tuple(c), .17 + .02 * i, .022, (.75, .40, 1.0), .75, 1.3, i, .3)
        etincelles(T, 16, tuple(c), .42, VIO, 4 + i, None, .5, .007, .07, 2.7, .25)
    sujet(T, im, (1.6, .8, 3.0), (3.0, 2.5, 3.0), 1.5, .95, 1.4)
    etincelles(T, 24, (.2, -.1), 1.0, VIO, 9, -45, .5, .006, .09, 2.2, .1)
    fini(T, "p53_0")


def botte_():
    """La botte blanche lacee, en pleine course."""
    v = C_.Vol((-26, -48, -46), (26, 32, 58), 1.0)
    w = v.new()
    w.add(C_.limb([(0, 12, 62), (0, 9, 36), (0, 13, 12), (0, 9, -14)], [17.5, 15.5, 13.6, 9.4]))
    w.add(C_.limb([(0, 9, -14), (0, 6, -24), (0, -12, -28), (0, -34, -33)], [9.4, 9.8, 8.6, 5.6]), 5)
    w.add(C_.limb([(0, 12, -24), (0, 15, -31)], [8.4, 7.0]), 4)
    D = np.maximum(w.D, -(v.Z + 36 + .0 * v.Y)).astype(np.float32)
    D = np.maximum(D, v.Z - 50 - 4 * np.sin(np.arctan2(v.X, v.Y - 10) * 5)).astype(np.float32)
    D = D - (.8 * np.sin(v.Z * .55 + v.Y * .22) * sstep(2, -14, v.Z) * sstep(-30, -16, v.Z)).astype(np.float32)
    o = [C_.tailler(v.mesh(D, M["cuir_i"], 9000), 4.5, 1.0)]
    e = C_.arbre_(o[0])
    dev = lambda x, z: A3(x, -C_.hauteur_(e, A3(x, 0, z), A3(0, -1, 0), 90) - .6, z)
    Z = np.linspace(44, -12, 10)
    for i, z in enumerate(Z):                                                      # le lacage mauve, devant
        for s in (1, -1):
            o.append(H.blob(tuple(dev(s * 6.0, z) - (0, .4, 0)), (1.5, 1.2, 1.5), "argent_m", sub=2))
            if i < 9:
                o.append(tu([dev(s * 6.0, z) - (0, 1, 0), dev(0, (z + Z[i + 1]) / 2) - (0, 1.8, 0), dev(-s * 6.0, Z[i + 1]) - (0, 1, 0)], [1.0, 1.15, 1.0], 6, "ruban_i", 9))
    o.append(C_.tailler(v.mesh(np.maximum(w.D - 1.5, np.maximum(-(v.Z + 38.5), v.Z + 32.5)).astype(np.float32), M["prune_a"], 1800), 3, .5))
    o.append(C_.pointe([(0, 15, -30), (0, 17, -42), (0, 15.5, -54)], 6.6, 1.5, "prune_a", 10, 10))
    o.append(C_.bague_((0, 9, -10), [(12.2, -1.8), (14.4, -1.4), (14.4, 1.4), (12.2, 1.8), (12.2, -1.8)], "argent_m", 26, (0, .2, 1), 24))
    a = np.linspace(0, TAU_, 73)                                                    # volant de dentelle en haut
    G = np.stack([np.stack([np.sin(a) * (17.6 + l + 1.6 * k * np.sin(a * 14)), 11.5 + np.cos(a) * (17.6 + l + 1.6 * k * np.sin(a * 14)), 51 - 9 * k + 0 * a + 1.5 * k * np.abs(np.sin(a * 7))], 1) for k, l in ((0, .2), (.5, 2.6), (1, 3.4))])
    o.append(C_.coque(G, "dentelle_i", "ruban_i", (0, 11, 45), .7, .6, .2, .1, 0, 96, 8, True, (0, 0, 1, 0), True, angle=30))
    return o


def a1():
    """Elan : la botte blanche s'envole, des ailes de vent au talon ; l'aiguille monte toute seule derriere."""
    matieres_()
    o = botte_()
    pose(o, (0, 0, 4), (0, 0, 82), 1.0)
    pose(o, (0, 0, 0), (0, 34, 0), .80)
    pose(o, (3, 0, 1), (0, 0, 0), 1.0)
    vue(56, 32, 2, 0)
    lum(2.9, (.35, .70, 1), (.85, .95, 1), (.11, .13, .17))
    im = photo(o)
    T = Toile()
    fond(T, (.008, .020, .034), (.034, .080, .125), (.26, .58, .86), (0, .2), 1.4, 1.0, 6, (24,))
    halo(T, (0, .05), .85, (.35, .70, 1.05), .75, 1.8)
    r = np.random.default_rng(5)
    for i in range(20):                                                            # filets de vent
        y = r.uniform(-1.0, 1.0)
        x = r.uniform(-1.2, .3)
        q, t_, _ = trait([(x, y), (x + r.uniform(.4, .9), y + .22)], [.003, .006 + .010 * r.random()], 2)
        T.ajoute(np.clip(q, 0, 1) * (.25 + .75 * t_) * r.uniform(.25, .9), (1.2, 1.8, 2.3))
    bas = proj([tuple(A3(-22, 0, -18))])[0]
    for i in range(6):                                                             # l'aile au talon
        b = 172 - 21 * i
        l = .92 - .09 * i
        P = [bas + rot2(b) * .02, bas + rot2(b + 14) * l * .45, bas + rot2(b - 4) * l]
        q, t_, _ = trait(P, [.045, .085, .004], 26)
        i_ = np.clip(q, 0, 1)
        T.ajoute(I.flou(i_, 10) * .45, LUNE[2][1])
        T.couvre(np.asarray(I.rampe(np.clip(i_ ** .7 * (.50 + .5 * t_ + .25 * bruit(X * 6, Y * 6, 3, i)), 0, 1), LUNE)), sstep(0, .22, q) * .95)
    sujet(T, im, (.8, 1.6, 2.8), (2.6, 2.7, 3.0), 1.3, .95, 1.35)
    etincelles(T, 44, tuple(bas), 1.2, LUNE, 6, 200, .8, .006, .10, 2.3, .2)
    fini(T, "p53_1")


def a2():
    """Fil de soie : la bobine se devide, le fil est tendu ; la toile attend derriere."""
    matieres_()
    o = C_.bobine((0, 0, 0), (1, 0, 0), 25, 34)
    pose(o, (0, 0, 0), (0, -24, 24), 1.0)
    pose(o, (-14, -4, -14), (0, 0, 0), 1.0)
    a = A3(-10, -24, 6)
    b = A3(66, -4, 62)
    f = [a, a * .66 + b * .34 + (0, 0, -1.0), a * .33 + b * .67 + (0, 0, -.7), b]
    o += [tu(spline(np.array(f), 40), 2.0, 9, "soie_t"), C_.enroule_fil(f, 15, (2.3, 2.3), (2.3, 2.3), .75, "mauve_b", 240)]
    vue(56, 32, 6, 0)
    lum(2.9, (.20, 1, .65), (1, .90, .95), (.09, .13, .12))
    im = photo(o)
    T = Toile()
    c = np.array((.42, .40))
    fond(T, (.004, .020, .016), (.014, .070, .054), (.10, .52, .36), tuple(c), 1.45, .95, 7, "spirale")
    halo(T, c, .95, (.20, .85, .55), .75, 1.8)
    n = 11                                                                         # la toile d'araignee
    B_ = [8 + i * 360 / n for i in range(n)]
    for q in B_:
        k_, _, _ = trait([c, c + rot2(q) * 1.9], [.010, .013], 2)
        T.ajoute(np.clip(k_, 0, 1) * .85, (.75, 1.7, 1.35))
    for j_, R in enumerate((.16, .32, .50, .70, .92, 1.18, 1.46)):
        for i in range(n):
            p0, p1 = rot2(B_[i]) * R, rot2(B_[(i + 1) % n]) * R
            k_, _, _ = trait([c + p0, c + (p0 + p1) * .5 * .86, c + p1], [.009, .010, .009], 16)
            T.ajoute(np.clip(k_, 0, 1) * (.95 - .07 * j_), (.75, 1.7, 1.35))
    r = np.random.default_rng(3)
    for i in range(16):                                                            # rosee
        q, R = B_[r.integers(n)], r.uniform(.2, 1.3)
        halo(T, c + rot2(q) * R, .045, (1.8, 2.9, 2.5), 1.3, 1.5)
    sujet(T, im, (.7, 2.6, 1.8), (3.0, 2.6, 2.9), 1.4, .95, 1.4)
    e = proj([tuple(a), tuple(a * .35 + b * .65)])
    d = (e[1] - e[0]) / np.linalg.norm(e[1] - e[0])
    n_ = np.array((-d[1], d[0]))
    for s in (1, -1):                                                              # la traction : deux chevrons le long du fil
        for k in (.10, .30):
            m = e[1] + d * k + n_ * s * .02
            k_, _, _ = trait([m - d * .15 + n_ * s * .15, m], [.018, .034], 2)
            T.couvre(np.asarray(I.rampe(np.clip(k_, 0, 1) ** .7, VERT)) * 1.2, sstep(0, .25, k_))
    etincelles(T, 34, tuple(e[1]), 1.0, VERT, 5, 45, .7, .006, .07, 2.2, .2)
    fini(T, "p53_2")


def a3():
    """Valse : la robe tourne, vue d'en haut ; douze aiguilles partent en couronne."""
    matieres_()
    o = []
    n, m = 9, 145
    r, a = np.linspace(0, 1, n)[:, None], np.linspace(0, TAU_, m)[None]
    for et, (R1, z, tw, mat) in enumerate(((31, 0, .95, "dentelle_i"), (22, -9, .75, "cuir_i"), (13, -17, .55, "ruban_i"))):      # trois jupes en spirale
        b = a + tw * r ** 1.3
        R = 3.5 + (R1 - 3.5) * r * (1 + .10 * np.sin(a * 9) * r)
        h = z - 4.2 * np.sin(a * 11) * r * (1 if et < 2 else .7) + 5 * r ** 2
        G = np.stack([np.cos(b) * R, np.broadcast_to(h, R.shape), np.sin(b) * R], 2)
        o.append(C_.coque(G, mat, ("ruban_i", "argent_m", "argent_m")[et], (0, 60, 0), .7, .9, .2, .1, 0, 150, 10, True, (0, 0, 1, 0), True, angle=30))
    o += [q for q in C_.araignee((0, -22, 0), (0, -1, 0), (0, 0, 1), 1.25)]
    for i in range(12):
        L = [C_.pointe([(0, 0, 0), (0, 0, 9), (0, 0, 27)], 1.9, .05, ("nacre_t", "mauve_a")[i % 2], 8, 4, None, [.55, 1, .03]), C_.tournage((0, 0, -1), [(0, -2.5), (1.6, -1.5), (1.6, 0), (0, .6)], "argent_m", 8, (0, 0, 1), 20)]
        pose(L, (0, -4, 37), (0, 0, 0), 1.0)
        pose(L, (0, 0, 0), (0, 30 * i + 8, 0), 1.0)
        o += L
    vue(60, 32, 0, 0)
    lum(2.7, (1, .25, .55), (1, .85, .92))
    im = photo(o)
    T = Toile()
    fond(T, (.026, .004, .014), (.100, .016, .056), (.80, .13, .42), (0, 0), 1.6, 1.0, 4, "spirale")
    halo(T, (0, 0), .95, (1.3, .24, .70), .9, 1.8)
    for i in range(12):                                                            # sillage courbe de chaque aiguille
        b = 90 - 30 * i - 8
        P = [rot2(b + 46) * .60, rot2(b + 22) * .74, rot2(b) * .92]
        q, t_, _ = trait(P, [.004, .035, .060], 22)
        T.couvre(np.asarray(I.rampe(np.clip(np.clip(q, 0, 1) * (.3 + .7 * t_), 0, 1), ROSE)), sstep(0, .25, q) * (.2 + .8 * t_) * .9)
    sujet(T, im, (3.0, .8, 1.7), (3.0, 2.5, 2.8), 1.35, .95, 1.35)
    arc(T, (0, 0), .72, 200, 20, .085, ROSE, 1.0, 0, 5, .75, 1.3, .7)
    arc(T, (0, 0), .72, 20, -160, .085, ROSE, 1.0, 0, 8, .75, 1.3, .7)
    halo(T, (0, 0), .20, (1.4, .5, 2.2), .8, 1.7)
    etincelles(T, 50, (0, 0), 1.15, ROSE, 7, None, .5, .006, .08, 2.4, .5)
    fini(T, "p53_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 53)
