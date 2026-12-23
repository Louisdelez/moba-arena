"""Sorts d'invocateur S2 a S8 (256 x 256, pleins, sans bord), dans la peinture de icones.py : sujet rendu en 3D, repeint en 2D.

S2 Celerite   S3 Egide   S4 Fatigue   S5 Brulure   S6 Delivrance   S7 Foudre sauvage   S8 Passage
Lancer : pool.ps1 -Max 2 'icones_sorts:S2 S3 S4 S5' 'icones_sorts:S6 S7 S8'      puis 'icones_sorts:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]             # blib a depuis une fonction du meme nom, qui masque le module dans icones.py

GLACE = [(0, (.004, .03, .10)), (.3, (.03, .18, .55)), (.6, (.16, .66, 1.5)), (.85, (.75, 1.6, 2.3)), (1, (1.9, 2.6, 2.9))]
SABLE = [(0, (.012, .008, .004)), (.25, (.075, .046, .018)), (.55, (.34, .215, .085)), (.82, (.88, .62, .29)), (1, (1.5, 1.2, .70))]
JADE = [(0, (.01, .03, .004)), (.28, (.07, .26, .010)), (.55, (.42, 1.05, .05)), (.82, (1.5, 2.3, .30)), (1, (2.6, 2.9, 1.3))]
VIOLA = [(0, (.012, .004, .035)), (.28, (.10, .025, .30)), (.55, (.42, .13, 1.15)), (.82, (1.3, .65, 2.4)), (1, (2.4, 1.9, 3.0))]


def facettes(o):
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    return o


def corps(v, L, k=3.0):
    """Corps d'un seul tenant : L = [(points, rayons)] ou [(centre, rayons d'ellipse)]."""
    for p, r in L:
        v.add(limb(p, r, 5 * (len(p) - 1) + 1) if isinstance(p, list) else ell(p, r), k)
    return v


def s2():
    """Celerite : un esprit du vent en pleine course."""
    base()
    gemme("vent", (.02, .12, .40), (.20, .60, 1.0), (.90, .98, 1), 1.7, .045, .12, .7)
    v = Vol((-64, -20, -52), (54, 20, 52), .7)
    corps(v, [([(13, 0, 21), (7, 0, 10), (0, 0, 0), (-5, 0, -8)], [8.6, 8.4, 6.6, 6.8]),                      # buste penche
              ([(13, 0, 22), (20, 0, 30)], [4.2, 3.6]),
              ([(-4, -4, -8), (12, -7, -7), (26, -8, -12), (24, -7, -26), (19, -6, -40), (29, -7, -45)], [7.6, 7.0, 5.0, 4.4, 2.6, .5]),
              ([(-5, 4, -9), (-13, 6, -20), (-20, 7, -29), (-34, 7, -29), (-48, 7, -24), (-58, 7, -14)], [7.4, 6.6, 4.8, 4.0, 2.2, .3]),
              ([(13, 8, 19), (26, 11, 12), (34, 10, 7), (42, 8, 18), (47, 6, 27)], [4.8, 4.2, 3.4, 2.7, .5]),
              ([(9, -9, 18), (-4, -13, 13), (-15, -13, 8), (-13, -13, -4), (-6, -12, -13)], [5.0, 4.3, 3.5, 2.8, .5])], 2.4)
    v.add(ell((24, 0, 34), (7.0, 6.2, 8.2), rot(0, 24, 0)), 1.6)
    v.add(limb([(29, 0, 31), (33, 0, 29.5)], [2.2, .5]), 1.5)
    for y, z, l, h in ((0, 41, 46, 6), (-4, 37, 38, 1), (4, 38, 40, 10), (0, 33, 30, -5)):                   # chevelure couchee par la vitesse
        v.add(limb([(23, y, z), (10, y * 1.4, z + 2), (-6, y * 1.6, z + h * .5 - 1), (-l * .55 - 6, y, z + h)], [4.6, 4.0, 2.6, .2], 24), 1.6)
    o = [v.mesh(v.D, M["vent"], 70000)]
    pose(o, (3, 0, 2), (0, 0, 0), .96)
    vue(54, 34, 0, 8)
    lumiere((.96, .99, 1), 2.8, (.25, .60, 1), 8, (.65, .90, 1), 8, (.075, .11, .18))
    im = photo(o)
    T = Toile()
    fond(T, (.004, .010, .024), (.016, .062, .135), (.08, .36, .80), (.10, .05), 1.15, .85, 5, (6,))
    r = np.random.default_rng(4)
    L = []
    for x, z, l, w in ((14, 40, 1.10, .085), (6, 30, 1.0, .10), (2, 14, 1.05, .13), (-6, 4, .95, .10), (-8, -10, .90, .12), (-24, -26, .72, .10), (14, -30, 1.15, .075), (8, -42, 1.0, .055)):
        p = proj([(x, 0, z)])[0]
        a = r.uniform(-.05, .05)
        L.append(([p, p + (-l * .33, .05 + a), p + (-l * .68, -.05 + a), p + (-l, .07 + a * 2)], [w * .5, w, w * .62, .004]))
    feu(T, L, GLACE, 3, .05, .62, 2.4, .55, .6, .80)
    halo(T, (.12, .05), .50, (.25, .85, 1.7), .55)
    sujet(T, im, (.8, 1.8, 3.0), (1.3, 2.3, 3.0), 1.15, .60, 1.1)
    arc(T, (-.10, -.62), .98, 205, 330, .10, (.45, .85, 1.0), .22, 6, 3, .9, .9, .75)                       # le sol file dessous
    arc(T, (.16, -.02), .86, 250, 395, .13, (.45, .85, 1.0), .90, 10, 7, .55, .8, .50)
    for i, (y, x0, x1) in enumerate(((.80, -.95, -.10), (.62, -.98, -.52), (-.30, -.98, -.62), (-.86, -.90, .20), (.20, .62, .97), (-.62, .55, .95))):
        q, t, _ = trait([(x0, y), ((x0 + x1) / 2, y + .015), (x1, y + .01)], [.002, .010, .003], 12)
        T.ajoute(np.clip(q, 0, 1) * .9, (.7, 1.5, 2.3))
    etincelles(T, 46, (.15, 0), 1.2, (.55, .85, 1), 5, 182, .32, .0055, .13, 2.0)
    fini(T, "S2")


def s3():
    """Egide : un ecu de lumiere en rayons de soleil, serti d'or."""
    base()
    gemme("egide", (.46, .19, .015), (1.0, .64, .13), (1, .96, .74), 1.5, .035, .10, .55)
    mk("feu_", (1.0, .86, .46), .3, emis=1.6, lo=.8, hi=1.2, edge=0, cavity=.1, ao=3)
    C_ = np.array([(-37, 34), (-20, 36), (0, 45), (20, 36), (37, 34), (38, 6), (27, -24), (0, -52), (-27, -24), (-38, 6)], float)
    v = Vol((-42, -34, -56), (42, 8, 50), .62)
    d = poly(v, C_)
    dome = 17 * np.clip(1 - (v.X / 46) ** 2 - (v.Z / 62) ** 2, 0, 1)
    q, a = np.hypot(v.X, v.Z - 3), np.arctan2(v.Z - 3, v.X)
    j = np.abs((a / (2 * PI) * 12 + .5) % 1 - .5)                                                          # 0 sur la rainure, .5 au faite du rayon
    larg = j * 2 * PI / 12 * np.maximum(q, 4)                                                              # distance a la rainure
    front = -(v.Y + dome) - .6 - 3.8 * np.clip(larg / 3.4, 0, 1) ** .8 - .10 * np.clip(q - 12, 0, 40) * (j * 2)
    D = np.maximum(np.maximum(np.maximum(d + 6.5, front), v.Y + dome - 2.5), 15.5 - q).astype(np.float32)
    o = [v.mesh(np.broadcast_to(D, v.n).copy(), M["egide"], 90000)]
    lit = np.maximum(np.maximum(d + 3.0, -(v.Y + dome) - 1.4), v.Y + dome - 1.0).astype(np.float32)        # la lumiere au fond des rainures
    o.append(v.mesh(np.broadcast_to(lit, v.n).copy(), M["feu_"], 20000))
    c = np.vstack([C_, C_[:1]])
    P = np.concatenate([np.linspace(p, q_, 14, endpoint=False) for p, q_ in zip(c, c[1:])] + [C_[:1]])
    y = -17 * np.clip(1 - (P[:, 0] / 46) ** 2 - (P[:, 1] / 62) ** 2, 0, 1)
    o.append(tu(np.c_[P[:, 0], y - 1, P[:, 1]], 3.6, 10, "gold"))
    o.append(tu(np.c_[P[:, 0] * 1.06, y + 2, P[:, 1] * 1.05], 1.6, 8, "gold"))
    for x, z in ((0, 45), (37, 34), (-37, 34), (0, -52)):                                                  # pointes d'or aux angles
        p = np.array((x, -17 * max(0, 1 - (x / 46) ** 2 - (z / 62) ** 2) - 3, z), float)
        u = np.array((x, 0, z), float) / math.hypot(x, z)
        o.append(tu([p - u * 7 + (0, -2, 0), p, p + u * 10], [1.0, 5.4, .2], 6, "gold", 14, False))
    a = np.linspace(0, 2 * PI, 49)
    o.append(tu(np.stack([np.cos(a) * 13.5, 0 * a - 20, 3 + np.sin(a) * 13.5], 1), 2.7, 10, "gold"))
    o.append(place(H.blob((0, 0, 0), (11, 7.5, 11), "feu_", sub=5), (0, -18, 3)))
    pose(o, (0, 3, 2), (4, 0, -20), .93)
    vue(55, 34)
    lumiere((1, .96, .84), 2.7, (1, .62, .12), 8, (1, .80, .35), 8, (.11, .095, .10))
    im = photo(o)
    T = Toile()
    fond(T, (.010, .006, .006), (.075, .036, .012), (.62, .32, .040), (0, 0), 1.1, .80, 4, "rayons")
    rayons(T, (0, 0), (2.4, 1.35, .26), .9, 6, 6, 1.1)
    anneau(T, (.02, .0), .92, .045, (1, .70, .22), 1.0, .70, 3)
    halo(T, (0, 0), .62, (1.5, .80, .12), .6)
    sujet(T, im, (2.8, 1.7, .40), (3.0, 2.0, .55), 1.0, .75, 1.3)
    p = proj([(0, -26, 5)])[0]
    halo(T, p, .26, (2.0, 1.4, .55), .50, 1.5)
    halo(T, p, .10, (3, 2.7, 1.9), .8, 1.6)
    arc(T, (0, 0), .95, 150, 30, .10, (1, .78, .32), 1.0, 0, 3, .8, .9, .6)
    arc(T, (0, 0), .95, -30, -150, .10, (1, .78, .32), 1.0, 0, 5, .8, .9, .6)
    etincelles(T, 54, (0, 0), 1.25, (1, .78, .30), 6, None, .5, .0055, .06, 2.2, .45)
    fini(T, "S3")


def s4():
    """Fatigue : un tourbillon de sable pese sur une silhouette courbee, bras ballants."""
    base()
    mk("las", (.070, .046, .030), .74, lo=.35, hi=2.3, edge=1.5, scale=.05, ao=12, bump=.4, bump_scale=.3, cavity=.9)
    roche("sable", (.17, .115, .062))
    v = Vol((-46, -26, -62), (50, 26, 24), .7)
    corps(v, [([(-14, 0, -16), (-12, 0, -4), (-4, 0, 5), (8, 0, 9), (17, 0, 7)], [8.4, 7.8, 9.0, 10.4, 8.4]),             # dos plie en deux
              ([(17, 0, 7), (26, 0, 1)], [5.2, 4.2]),
              ([(-12, -6, -18), (-3, -8, -25), (5, -9, -33), (0, -9, -45), (-4, -8, -55), (6, -9, -57)], [7.4, 6.6, 5.2, 4.4, 3.2, 2.0]),
              ([(-15, 6, -18), (-15, 8, -28), (-14, 8, -35), (-24, 8, -46), (-31, 8, -55), (-22, 8, -57)], [7.2, 6.2, 5.0, 4.2, 3.0, 2.0]),
              ([(15, -10, 8), (19, -13, -4), (21, -13, -13), (25, -12, -24), (27, -12, -33), (28, -12, -38)], [5.4, 4.6, 3.7, 3.2, 2.8, 1.2]),
              ([(17, 10, 7), (26, 12, -3), (30, 12, -10), (36, 11, -20), (38, 11, -29)], [5.0, 4.2, 3.4, 2.8, 1.4])], 2.2)
    v.add(ell((29.5, 0, -5), (7.6, 6.6, 8.6), rot(0, 18, 0)), 1.2)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    v.D = (v.D + .45 * fbm(P * (.12, .12, .05), 3, 4).reshape(v.n)).astype(np.float32)
    o = [v.mesh(v.D, M["las"], 60000)]
    pose(o, (-3, 0, -8), (0, 0, 0), .90)
    g = [place(rock(60 + i, (s, s * .8, s * .32), 13, 3, .5, .9, .03, .04, M["sable"]), (x, y, z), (0, 0, i * 50)) for i, (x, y, z, s) in enumerate(((0, 8, -72, 170), (-46, -8, -58, 22), (46, -10, -57, 20), (24, -18, -60, 12)))]
    vue(56, 34, 3, -4, (0, 0, -6))
    lumiere((1, .88, .66), 2.6, (1, .66, .26), 9, (1, .80, .46), 9, (.100, .084, .078), dc=(-.30, -.55, .85))
    im = photo(o + g)
    T = Toile()
    fond(T, (.012, .008, .007), (.080, .052, .027), (.42, .27, .095), (.05, -.25), 1.30, .80, 8, "spirale", 1.2)
    halo(T, (.02, -.34), .52, (1.3, .84, .34), .80, 1.8)                                                                  # clarte sourde derriere lui
    y0 = proj([(2, 0, 3)])[0][1] + .02
    ph, h = np.zeros((S, S)), np.zeros((S, S))
    for _ in range(5):                                                                                                    # entonnoir vu un peu d'en haut : les bandes pendent
        w = .11 + .90 * np.clip(h, 0, 1.2) ** 1.25
        u = (X - .04 - .10 * np.sin(h * 5) * (1 - np.clip(h, 0, 1))) / w
        ph = np.arcsin(np.clip(u, -1, 1))
        h = (Y + .30 * w * np.cos(ph) - y0) / (1.12 - y0)
    q = h * 6.0 - ph * .55
    n = bruit(ph * 1.1 + h * 2.0, q * 1.25, 5, 7)
    f = bruit(ph * 2.0, q * 5.0, 3, 9)
    i = np.clip(.44 + 1.05 * n + .28 * f + .13 * np.cos(q * 2 * PI), 0, 1) * (.34 + .66 * np.cos(ph + .55).clip(0, 1)) * (.72 + .45 * h.clip(0, 1))
    bord = np.abs(u) + .10 * bruit(X * 3, Y * 5, 3, 4) + .05 * f
    m = sstep(1.03, .86, bord) * sstep(-.02, .10, h)
    fumee(T, np.clip(sstep(1.45, .80, np.abs(u)) * sstep(.02, .35, h), 0, 1) * .8, (.016, .010, .006), (.26, .170, .072), 5, 1.9, (-.3, 1), .80, 1.1)
    T.assombrit(.55 * flou(m.astype(np.float32), 12) * (1 - m))
    T.couvre(pinceau(rampe(np.clip(i * 1.12, 0, 1), SABLE).astype(np.float32), 4, 6), m * .97)
    halo(T, (.04, y0 + .10), .20, (1.3, .92, .44), .50, 1.7)                                                              # la pointe pese sur son dos
    sujet(T, im, (2.6, 1.75, .80), (2.6, 1.8, .86), 1.0, .85, 1.25)
    pluie = np.clip(bruit(X * 13 + .8 * bruit(X * 2, Y * 1.5, 2, 3), Y * .9 + X * .3, 4, 12) * 2.6 - .55, 0, 1)             # rideaux de sable qui retombent
    pluie = pluie * sstep(.10, .55, np.abs(X - .02) + .12 * n) * sstep(-.80, -.25, Y) * (1 - .8 * m)
    T.ajoute(flou(pluie.astype(np.float32), 1) * .62, (1.0, .70, .32))
    etincelles(T, 54, (0, .55), 1.4, SABLE, 5, -90, .45, .005, .04, 1.5, .1)
    fini(T, "S4", vig=.60)


def s5():
    """Brulure : un fer a marquer chauffe a blanc, pris dans les flammes."""
    base(ember=((1.0, .22, .015), dict(glow=1, hi=2.0)))
    gemme("rouge", (.42, .018, .002), (1.0, .17, .010), (1, .62, .13), 1.9, .050, .30, .9)
    a = np.linspace(0, 2 * PI, 73)
    o = [tu(np.stack([np.cos(a) * 27, 0 * a, np.sin(a) * 27], 1), 5.2, 14, "rouge")]
    F = lissage(np.array(FLAMME, float) * .60, 5)
    o.append(relief(F, 5.5, "rouge", 1.0, .5, base_=1.6, rond=True, faces=16000))
    for q in (35, 145, 270):                                                                               # rayons qui tiennent le motif
        c, s = math.cos(math.radians(q)), math.sin(math.radians(q))
        o.append(tu([(c * 12, 1, s * 12 - 1), (c * 26, 0, s * 26)], [2.0, 3.0], 8, "rouge", 10))
    u = np.array((.62, .10, -.78))
    t = [tu([u * 27, u * 44], [6.6, 5.2], 8, "rouge", 10, False), tu([u * 42, u * 60, u * 130], [4.6, 4.2, 4.0], 10, "dsteel", 20)]
    t += [tu([u * 45, u * 49], 6.4, 10, "dsteel"), tu([u * 58, u * 61], 5.8, 10, "dsteel")]
    o += t
    pose(o, (-5, 0, 7), (0, 0, -16), .98)
    vue(55, 34)
    lumiere((1, .90, .78), 2.6, (1, .30, .04), 9, (1, .50, .14), 8, (.10, .075, .09))
    point((-5, -34, 6), (1, .28, .03), 16, 6)
    im = photo(o)
    T = Toile()
    fond(T, (.010, .004, .006), (.085, .016, .010), (.72, .13, .010), (-.05, .12), 1.1, .90, 5, "spirale", 1.4)
    r = np.random.default_rng(3)
    c = proj([(-5, 0, 7)])[0]
    L = []
    for i in range(19):                                                                                    # flammes portees par l'anneau
        q = math.radians(-20 + i * 220 / 18)
        p = c + np.array((math.cos(q), math.sin(q))) * .50
        l = r.uniform(.40, .72) * (1.15 - .45 * abs(math.cos(q)))
        k = r.choice((-1, 1)) * .10
        L.append(([p, p + (math.cos(q) * .12 + k, l * .36), p + (math.cos(q) * .10 - k, l * .70), p + (math.cos(q) * .06 + k * .6, l)], [.10, .125, .062, .004]))
    feu(T, L, FEU, 6, .085, 1.0)
    sujet(T, im, (2.8, .80, .10), (3.0, 1.0, .18), 1.12, .85, 1.1)
    halo(T, c, .46, (1.8, .42, .03), .42, 1.8)
    L = []
    for i in range(9):                                                                                     # langues devant, au bas de l'anneau
        q = math.radians(200 + i * 14)
        p = c + np.array((math.cos(q), math.sin(q))) * .52
        l = r.uniform(.16, .32)
        k = r.choice((-1, 1)) * .045
        L.append(([p + (0, -.03), p + (k, l * .4), p + (-k, l * .75), p + (k * .5, l)], [.034, .046, .022, .003]))
    feu(T, L, FEU, 9, .05, 1.0, 3.2, .62, .4, .9)
    etincelles(T, 64, (-.05, -.1), 1.35, FEU, 5, 82, .55, .006, .07, 2.3)
    fini(T, "S5")


def maillon(c, u, v, r, e, mat, a0=0., a1=360., n=30, bout=False):
    """Un maillon, entier ou ouvert, dans le plan (u, v)."""
    a = np.radians(np.linspace(a0, a1, n))
    c, u, v = (np.asarray(q, float) for q in (c, u, v))
    Q = c + np.outer(np.cos(a) * r * 1.62, u) + np.outer(np.sin(a) * r, v)
    w = np.full(n, float(e))
    if bout:
        w[0], w[-1] = e * .55, e * .40
    return tu(Q, w, 12, mat)


def s6():
    """Delivrance : la chaine eclate, la lumiere passe."""
    base()
    mk("fer", (.30, .36, .46), .34, .75, lo=.28, hi=2.2, edge=1.8, scale=.06, ao=10, bump=.25, bump_scale=.4, cavity=.9)
    r, e = 13.5, 4.3
    d = np.array((.80, 0, .60))
    n = np.array((-.60, 0, .80))
    o = []
    for s in (-1, 1):
        for i in range(4):
            c = d * s * (36 + i * 32) + (0, -2, 0)
            pl = n if i % 2 else (0, 1, 0)
            pl = (n * .92 + np.array((0, .38, 0))) if i % 2 == 0 else (np.array((0, .92, 0)) + n * .38)
            if i == 0:                                                                                     # le maillon rompu, ouvert vers le centre
                o.append(maillon(c - d * s * 4, d * -s, pl, r, e, "fer", 52, 330, 30, True))
            else:
                o.append(maillon(c, d, pl, r, e, "fer"))
    g = np.random.default_rng(9)
    for i in range(9):                                                                                     # eclats de fer
        q = g.uniform(0, 2 * PI)
        l = g.uniform(17, 50)
        c = (math.cos(q) * l, g.uniform(-26, 6), math.sin(q) * l)
        if abs(np.dot((c[0], 0, c[2]), n)) < 13:
            c = tuple(np.array(c) + n * 22 * g.choice((-1, 1)))
        if i < 4:
            u = g.normal(size=3)
            u /= np.linalg.norm(u)
            w = np.cross(u, g.normal(size=3))
            w /= np.linalg.norm(w)
            o.append(maillon(c, u, w, r * .72, e * .72, "fer", 0, g.uniform(70, 130), 14, True))
        else:
            s = g.uniform(3.5, 7)
            o.append(place(facettes(rock(300 + i, (s, s * .7, s * 1.3), 9, 2, .45, .85, .01, 0, M["fer"])), c, tuple(g.uniform(0, 360, 3))))
    vue(55, 38)
    lumiere((.97, .99, 1), 2.8, (.55, .80, 1), 8, (.70, .90, 1), 8, (.095, .12, .17))
    point((0, -4, 0), (.65, .85, 1), 60, 5)
    im = photo(o)
    T = Toile()
    fond(T, (.006, .012, .024), (.030, .070, .125), (.26, .52, .85), (0, 0), 1.25, .80, 7, "rayons")
    rayons(T, (0, 0), (1.3, 1.9, 2.6), 1.2, 5, 6, 1.25)
    anneau(T, (0, 0), .62, .055, (.60, .85, 1), 1.0, .85, 3)
    halo(T, (0, 0), .40, (.8, 1.5, 2.4), .80)
    sujet(T, im, (1.6, 2.3, 3.0), (1.6, 2.4, 3.0), 1.05, .95, 1.4)
    halo(T, (0, 0), .20, (1.5, 2.1, 2.8), .75, 1.6)
    halo(T, (0, 0), .085, (3, 3, 3), 1.6, 1.6)
    for q, l, w in ((127, 1.0, .030), (-53, 1.0, .030), (37, .42, .020), (217, .42, .020)):                  # croix de lumiere en travers de la chaine
        u = np.array((math.cos(math.radians(q)), math.sin(math.radians(q))))
        k, _, _ = trait([(0, 0), u * l], [w, .001], 2)
        T.ajoute(np.clip(k, 0, 1) ** .8 * 1.7, (1.5, 2.1, 2.6))
    etincelles(T, 70, (0, 0), 1.25, (.70, .90, 1), 4, None, .5, .006, .10, 2.4, .25)
    fini(T, "S6")


def s7():
    """Foudre sauvage : trois griffures ouvertes par l'eclair."""
    base()
    roche("peau_", (.085, .098, .078))
    v = Vol((-66, -12, -66), (66, 14, 66), .95)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    b = (fbm(P * .030, 4, 3) * 5.5 + np.abs(fbm(P * .055, 3, 8)) * 5 + fbm(P * .16, 3, 5) * 1.4).reshape(v.n)
    v.D = np.broadcast_to(np.maximum(-(v.Y + 1 - b), v.Y - 9), v.n).astype(np.float32).copy()
    G = [[(-10, 46), (-26, 20), (-33, -8), (-34, -36)], [(17, 52), (2, 22), (-5, -10), (-8, -48)], [(43, 42), (29, 16), (21, -10), (17, -38)]]
    for q in G:                                                                                             # levres relevees puis entaille
        for s in (-1, 1):
            v.add(limb([(x + s * w, 1.5, z) for (x, z), w in zip(q, (2, 8.5, 9, 2))], [.8, 4.2, 4.4, .8], 24), 4)
    for q in G:
        v.sub(limb([(x, -4, z) for x, z in q], [.4, 7.2, 7.6, .4], 28), 1.4)
    v.D = (v.D + .45 * fbm(P * .35, 3, 9).reshape(v.n)).astype(np.float32)
    o = [v.mesh(v.D, M["peau_"], 110000)]
    c = cailloux(16, (-2, -14, 2), 58, 4.2, 5, "peau_", r0=.45)
    for q in G:
        for x, z in q[1:3]:
            point((x, -1, z), (.62, 1, .10), 9, 3)
    vue(55, 38)
    lumiere((.96, 1, .86), 2.2, (.70, 1, .20), 6, (.60, 1, .35), 6, (.075, .095, .070))
    im, ic = photo(o), photo(c)
    T = Toile()
    fond(T, (.004, .008, .005), (.02, .05, .014), (.24, .50, .03), (0, 0), 1.0, .9, 4, "nuage")
    sujet(T, im, None, None, .95, 0, 1.3)
    T.assombrit(.62 * sstep(.45, 1.15, np.hypot(X + .02, Y * .95)))
    Q = [[tuple(proj([(x, -2, z)])[0]) for x, z in q] for q in G]
    for i, q in enumerate(Q):                                                                               # la seve electrique au fond des entailles
        feu(T, [(q, [.004, .078, .084, .004])], JADE, 5 + i, .022, 1.05, 4.0, .10, .75, .95)
    for i, (a, b_, w) in enumerate((((.62, 1.06), Q[1][1], .0125), (Q[1][1], Q[1][3], .010), ((.62, 1.06), Q[2][1], .009), (Q[1][1], Q[0][2], .008), (Q[2][2], (.80, -.72), .006), (Q[0][2], (-.92, -.34), .006), (Q[0][1], (-.78, .62), .005))):
        foudre(T, a, b_, (.80, 1.0, .16), w, 20 + i, 3 if i < 3 else 1, .13, .95, (1, 1, .78))
    sujet(T, ic, (1.4, 2.6, .4), (1.4, 2.6, .4), 1.0, .5)
    halo(T, Q[1][1], .34, (.90, 1.7, .14), .85, 1.5)
    halo(T, Q[1][1], .085, (2.8, 3, 1.6), 1.3, 1.6)
    halo(T, (.60, 1.0), .40, (.8, 1.5, .15), .7)
    etincelles(T, 64, Q[1][1], 1.2, JADE, 7, None, .5, .0055, .07, 2.3, .1)
    fini(T, "S7", vig=.72)


def megalithe(h, seed, loc, r, tasse):
    """Pierre levee : un bloc aux aretes mangees ; tasse : resserrement vers le haut."""
    h = np.array(h, float)
    v = Vol(-h - 4, h + 4, .8)
    f = 1 + tasse * v.Z / h[2]
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    n = lambda e, o_, s: fbm(P * e, o_, s).reshape(v.n)
    D = np.maximum(np.maximum(np.abs(v.X * f) - h[0], np.abs(v.Y * f) - h[1]), np.abs(v.Z) - h[2])
    g = np.random.default_rng(seed)
    for i in range(16):                                                                                    # eclats enleves sur les aretes
        u = g.choice((-1, 1), 3) * (g.uniform(.5, 1), g.uniform(.5, 1), g.choice((0, g.uniform(.2, .9))))
        u = u / np.linalg.norm(u)
        c = g.uniform(-.9, .9) * h[np.argmax(h)] * np.eye(3)[np.argmax(h)] * (1 - np.abs(u))
        e = float(np.abs(u) @ np.where(np.arange(3) == np.argmax(h), 0, h)) * g.uniform(.80, .98) + (0 if abs(u[np.argmax(h)]) < .1 else h.max() * abs(u[np.argmax(h)]) * g.uniform(.86, 1.0))
        D = np.maximum(D, (v.X - c[0]) * u[0] + (v.Y - c[1]) * u[1] + (v.Z - c[2]) * u[2] - e)
    D = np.broadcast_to(D, v.n) + 1.5 * n(.060, 3, seed) + .9 * np.abs(n(.15, 3, seed + 3)) + .35 * n(.5, 2, seed + 5)
    return place(v.mesh(D.astype(np.float32), M["menhir"], 40000), loc, r)


def s8():
    """Passage : deux pierres levees et leur linteau, un portail violet entre elles."""
    base()
    roche("menhir", (.112, .100, .135), mousse=.0)
    gemme("rune", (.10, .02, .30), (.55, .18, 1.0), (.95, .80, 1), 2.6, .08, .1, .4)
    o = [megalithe((11.5, 10, 43), 11, (-31, 0, -11), (0, 2.5, 5), .16), megalithe((12, 10, 43), 23, (32, 0, -11), (0, -3, -6), .16), megalithe((50, 11.5, 9.5), 37, (1, -1, 40.5), (0, 2.2, 2), 0)]
    for i, (x, y, z, s) in enumerate(((-47, -14, -46, 20), (48, -13, -47, 22), (-38, -22, -52, 13), (37, -24, -53, 14), (56, 6, -44, 17), (-57, 8, -44, 18))):
        o.append(place(rock(50 + i, (s, s * .9, s * .8), 15, 4, .5, .9, .03, .04, M["menhir"]), (x, y, z), (i * 20, i * 33, i * 70)))
    o.append(place(rock(71, (150, 90, 16), 20, 5, .6, .95, .03, .05, M["menhir"]), (0, 6, -60)))
    ru = []                                                                                                 # entailles lumineuses, sans aucune lettre
    for sx, x0 in ((-1, -30), (1, 31)):
        for j_, z in enumerate((18, 3, -12, -27)):
            y = -10.6
            ru.append(tu([(x0 - 4.6, y, z + 3.2), (x0, y - 1.2, z - 2.6), (x0 + 4.6, y, z + 3.2)], [.5, 1.15, .5], 6, "rune", 12))
            ru.append(H.blob((x0, y - 1.0, z + 4.4), (1.15, 1.0, 1.15), "rune", sub=2))
    a = np.linspace(0, 2 * PI, 33)
    ru.append(tu(np.stack([1 + np.cos(a) * 5.6, 0 * a - 13.0, 40.5 + np.sin(a) * 5.6], 1), 1.1, 6, "rune"))
    ru.append(H.blob((1, -13.0, 40.5), (2.0, 1.4, 2.0), "rune", sub=3))
    vue(57, 38, 3, 0, (0, 0, -3))
    lumiere((.96, .92, 1), 2.3, (.55, .22, 1), 9, (.75, .45, 1), 8, (.085, .070, .13))
    point((0, 10, -6), (.55, .20, 1), 60, 8)
    point((0, -18, -10), (.55, .22, 1), 16, 8)
    im = photo(o + ru)
    T = Toile()
    fond(T, (.007, .004, .016), (.036, .018, .085), (.20, .075, .50), (0, .05), 1.1, .95, 9, "spirale", 1.3)
    c = proj([(0, 0, -7)])[0]
    ux, uy = (X - c[0]) / .40, (Y - c[1]) / .74                                                            # la spirale du portail
    q, t = np.hypot(ux, uy), np.arctan2(uy, ux)
    w = t + 3.4 * np.log(q + .12)
    n = np.clip(.52 + 1.25 * bruit(np.cos(w) * 1.9, np.sin(w) * 1.9, 4, 5, z=q * 1.3), 0, 1)
    b = .55 + .45 * np.cos(w * 3 + 1.2 * n)
    i = np.clip((.30 + .75 * n * b) * (1.25 - .55 * q) + .55 * np.exp(-(q / .28) ** 1.6), 0, 1)
    T.couvre(pinceau(rampe(i, VIOLA).astype(np.float32), 5, 6), sstep(1.34, 1.05, q))
    halo(T, c, .55, (.75, .25, 1.9), .65)
    halo(T, c, .12, (2.6, 2.1, 3.0), 1.2, 1.6)
    rayons(T, c, (1.1, .5, 2.4), .7, 4, 5, .9)
    sujet(T, im, (1.5, .75, 3.0), (1.8, 1.0, 3.0), 1.22, .55, 1.2)
    m = sstep(-.50, -.86, Y + .10 * bruit(X * 2, Y * 2, 3, 6)) * .9
    fumee(T, m, (.018, .008, .045), (.34, .16, .80), 7, 2.2, (0, 1), .75, 1.0)                              # brume qui coule du seuil
    for k in range(3):
        arc(T, (c[0], c[1] - .02), .37 - .09 * k, 100 + 120 * k, 320 + 120 * k, .055, (.70, .32, 1), 1.75, 0, k, .75, .8, .6)
    etincelles(T, 54, c, 1.1, VIOLA, 6, 90, .9, .0055, .045, 2.3, .15)
    fini(T, "S8")


SORTS = {"S%d" % i: f for i, f in zip(range(2, 9), (s2, s3, s4, s5, s6, s7, s8))}

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["S%d" % i for i in range(9)], "sorts", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
