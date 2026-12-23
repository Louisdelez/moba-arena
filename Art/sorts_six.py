"""Les passifs des six premiers champions (256 x 256) : Kaldor, Sylve, Ignara, Gorn, Vesper, Elwen.

Lancer : pool.ps1 -Max 1 'sorts_six:p0_P p1_P p2_P p3_P p4_P p5_P'      puis 'sorts_six:planche'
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


# ------------------------------------------------------------------ Outils
def bruit3(v, e, o=3, seed=0):
    """Bruit sur la grille d'un volume."""
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    return fbm(P / e, o, seed).reshape(v.n)


def solide(v, D, mat, faces):
    return v.mesh(np.broadcast_to(D, v.n).astype(np.float32).copy(), M[mat], faces)


def griffe(P, r, mat, seg=8, n=20, r1=.1, lisse=True):
    k = np.linspace(0, 1, n)
    return tu(P, r1 + (r - r1) * (1 - k) ** .75, seg, mat, n, lisse)


def nappe(f, n, m, mat, ep=.8):
    """Surface f(u, v) -> (x, y, z), epaissie."""
    V = [tuple(f(i / (n - 1), k / (m - 1))) for i in range(n) for k in range(m)]
    F = [(i * m + k, i * m + k + 1, i * m + m + k + 1, i * m + m + k) for i in range(n - 1) for k in range(m - 1)]
    o = mesh("nappe", V, F, M[mat])
    if ep:
        apply_mod(o, "SOLIDIFY", thickness=ep, offset=0)
    return o


def centre(o):
    return proj([getV(o).mean(0)])[0]


# ------------------------------------------------------------------ 0 : Kaldor
def p0_P():
    """Second souffle : le coeur de metal fendu se ressoude a la braise, porte par l'air chaud."""
    base()
    mk("acierk", (.150, .175, .235), .34, .90, lo=.28, hi=2.2, edge=2.1, scale=.07, ao=9, bump=.22, bump_scale=.4, cavity=.95)
    mk("ork", (.78, .40, .10), .26, 1.0, lo=.30, hi=1.9, edge=1.8, scale=.07, ao=8, bump=.12, bump_scale=.4, cavity=.95)
    mk("fonte_", (1.0, .40, .06), .35, emis=1.7, lo=.8, hi=1.2, edge=0, cavity=.1, ao=3)
    c2 = coeur_2d(2.35) + (0, 3)
    v = Vol((-44, -24, -46), (44, 24, 38), .66)
    d = poly(v, c2)
    q = np.maximum(-d, 0)
    e = 17 * np.sqrt(np.clip(1 - (1 - np.clip(q / 17, 0, 1)) ** 2, 0, 1))
    D = np.maximum(d * .85, np.abs(v.Y) - e)
    D = np.broadcast_to(D, v.n) + 1.5 * np.abs(bruit3(v, 12, 3, 4))                       # martele
    za = np.array([-48, -30, -20, -11, -2, 8, 18, 40.])
    xc = np.interp(v.Z, za, [2, 1, -5, 4, -5, 5, -1, 0])
    w = np.interp(v.Z, za, [.0, .5, 1.6, 2.4, 3.2, 4.2, 5.6, 8.0])
    fente = np.abs(v.X - xc) * .80 - w
    o = [solide(v, np.maximum(D, -fente), "acierk", 60000), solide(v, np.maximum(D + 3.6, fente - 2.5), "fonte_", 9000)]
    t = np.linspace(.055, .945, 90) * 60                                                  # lisere d'or, ouvert en haut
    k = np.arange(61)
    C = np.vstack([c2, c2[:1]])
    P = np.stack([np.interp(t, k, C[:, 0]), 0 * t, np.interp(t, k, C[:, 1])], 1)
    o.append(tu(P * (1.0, 1, 1.0), np.interp(np.linspace(0, 1, 90), [0, .04, .96, 1], [.4, 3.0, 3.0, .4]), 10, "ork"))
    Dc = np.broadcast_to(D, v.n).astype(np.float32).copy()
    for z, l in ((9, 13.5), (-6, 12), (-19, 9)):                                          # trois agrafes d'or, rougies au milieu
        x = float(np.interp(z, za, [2, 1, -5, 4, -5, 5, -1, 0]))
        Q = v.onto(Dc, [(x - l, 0, z - 2), (x - l * .55, 0, z - .6), (x + l * .55, 0, z + .6), (x + l, 0, z + 2)], (0, -1, 0), 1.6)
        Q[1:3, 1] = Q[1:3, 1].min() - 1.0
        o.append(tu(Q, [1.6, 2.9, 2.9, 1.6], 8, "ork", 18, False))
        for s in (0, 3):
            o.append(H.blob(tuple(Q[s]), (2.7, 2.4, 2.7), "ork", sub=3))
    pose(o, (0, 0, 1), (0, 0, 0), 1.02)
    pose(o, (0, 0, 0), (4, 10, 14))
    vue(54, 34)
    lumiere((1, .92, .80), 3.0, (1, .42, .08), 10, (1, .60, .20), 8, (.10, .095, .13))
    point((0, -26, 6), (1, .38, .05), 16, 6)
    im = photo(o)
    T = Toile()
    fond(T, (.012, .006, .012), (.085, .026, .018), (.70, .20, .025), (0, -.1), 1.1, .85, 9, "spirale", 1.2)
    L = []
    r = np.random.default_rng(6)
    for i, (x, w_, k_) in enumerate(((-.74, .15, .8), (-.30, .20, 1.0), (.16, .22, 1.0), (.62, .18, .9))):       # l'air chaud monte derriere en larges rubans
        q, t, _ = trait([(x * .7, -1.15), (x + .20, -.45), (x - .16, .25), (x + .16, 1.15)], [w_ * .5, w_, w_ * .9, w_ * .3], 20, bruit(X * 2, Y * 2, 3, 20 + i) * .06)
        st = np.clip(.45 + bruit(X * 7 + i * 3, Y * 1.1, 3, 30 + i) * 1.3, 0, 1)
        T.ajoute(np.clip(q, 0, 1) ** 1.2 * st * (1 - .5 * t) * k_ * .85, (1.35, .34, .04))
    halo(T, (0, .05), .62, (1.5, .42, .05), .55)
    sujet(T, im, (3.0, 1.15, .20), (2.8, 1.0, .16), 1.18, .95, 1.25)
    f = proj([(0, -14, 10)])[0]
    halo(T, f, .22, (1.8, .70, .10), .55, 1.5)
    for a0, a1, R_, w_, s in ((198, 385, .93, .30, 2), (12, 192, .95, .27, 4)):             # deux souffles qui l'enveloppent
        arc(T, (0, -.02), R_, a0, a1, w_, (1, .52, .12), .94, 14, s, 1.0, .9, .72)
    etincelles(T, 60, (0, .0), 1.1, FEU, 5, 90, .8, .006, .08, 2.4, .1)
    fini(T, "p0_P")


# ------------------------------------------------------------------ 1 : Sylve
def piece(R=41, trou=True, seed=3):
    """Piece d'or : grenetis, couronne de feuilles, et le trou dechire du carreau."""
    v = Vol((-R - 3, -9, -R - 3), (R + 3, 9, R + 3), .55)
    r, a = np.hypot(v.X, v.Z), np.arctan2(v.Z, v.X)
    n = 10
    h = 3.0 + 2.4 * sstep(R - 8.0, R - 6.0, r) - .9 * sstep(R - 2.0, R, r)
    for k, (r0, l, ph) in enumerate(((R * .60, R * .20, 0.), )):
        b = ((a + ph) * n / (2 * PI)) % 1 - .5                                            # laurier : feuilles pointues a arete vive, couchees dans la ronde
        x0, y0 = b * 2 * PI * r / n, r - r0
        x, y = x0 * .84 + y0 * .54, -x0 * .54 + y0 * .84
        w_ = R * .115 * np.clip(1 - (x / (R * .205)) ** 2, 0, 1)
        h = h + 2.6 * np.clip(1 - np.abs(y) / (w_ + 1e-3), 0, 1) * (w_ > .15)
    D = np.maximum(r - R, (np.abs(v.Y) - h) * .8)
    if trou:
        z = 10.5 + 3.2 * np.abs(((a * 7 / (2 * PI)) % 1) * 2 - 1) + 1.0 * np.sin(a * 3 + 1)
        D = np.maximum(D, (z - r) * .8)
        g = np.random.default_rng(seed)
        w = v.new()
        for a0 in (.4, 1.75, 2.9, 4.1, 5.35):                                             # fentes qui partent du trou
            P, b = [], a0
            for q in np.linspace(10, g.uniform(24, 37), 6):
                P.append((math.cos(b) * q, 0, math.sin(b) * q))
                b += g.uniform(-.12, .12)
            for s in (-1, 1):
                Q = [(p[0], s * 5.0, p[2]) for p in P]
                for i, (p, q) in enumerate(zip(Q, Q[1:])):
                    w.add(limb([p, q], [2.6 - .42 * i, 2.2 - .42 * i], 5), .3)
        D = np.maximum(np.broadcast_to(D, v.n), -w.D)
    o = [solide(v, D, "orp", 60000)]
    for i in range(44):                                                                   # grenetis
        b = i * 2 * PI / 44
        o.append(H.blob((math.cos(b) * (R - 9.6), -3.3, math.sin(b) * (R - 9.6)), (1.25, 1.1, 1.25), "orp", sub=2))
    return o


def p1_P():
    """La prime : le carreau perce la piece d'or."""
    base(leaf=((.300, .950, .220), dict(glow=1)), plumev=((.10, .40, .07), dict(rough=.7, lo=.4, hi=2.2)))
    mk("orp", (.95, .41, .045), .25, 1.0, lo=.26, hi=1.9, edge=1.9, scale=.07, ao=8, bump=.14, bump_scale=.4, cavity=.95)
    mk("fer_", (.36, .40, .43), .26, .95, lo=.30, hi=2.2, edge=2.0, scale=.07, ao=8, bump=.10, cavity=.95)
    o = piece()
    for i in range(7):                                                                    # le metal se retrousse autour du trou
        a = (i + .5) * 2 * PI / 7 + .1
        u = np.array((math.cos(a), 0, math.sin(a)))
        o.append(griffe([u * 15.5 + (0, -2.5, 0), u * 11.5 + (0, -6.5, 0), u * 12.5 + (0, -11 - 2 * (i % 2), 0)], 5.0, "orp", 5, 12, .2, False))
    pose(o, (0, 0, 0), (10, 0, 0))
    pose(o, (0, 0, 0), (0, 0, -24))
    b = carreau(150, 3.5, "fer_", s=1.0, fs=1.9)
    from mathutils import Vector
    u = np.array((-.66, -.50, -.56))                                                      # le carreau traverse de biais : empennage derriere, pointe devant
    rot = Vector(tuple(u)).to_track_quat("Z", "Y").to_euler()
    pose(b, (0, 0, 0), tuple(math.degrees(x) for x in rot))
    pose(b, tuple(-u / np.linalg.norm(u) * 17))
    pose(o + b, (3, 0, 3), (0, 0, 0), 1.0)
    e = []
    g = np.random.default_rng(4)
    for i, (x, y, z, k) in enumerate(((-43, -10, 34, .20), (44, -12, -36, .24), (10, -20, -47, .18), (-50, 8, 4, .13))):      # la monnaie qui jaillit
        q = piece(41, False)
        pose(q, (0, 0, 0), (g.uniform(-50, 50), 0, 0))
        pose(q, (0, 0, 0), (0, g.uniform(0, 90), g.uniform(-60, 60)))
        e += pose(q, (x, y, z), (0, 0, 0), k)
    vue(56, 38)
    lumiere((1, .94, .82), 3.2, (.60, 1, .20), 5, (1, .72, .22), 9, (.13, .10, .07))
    im, ie = photo(o + b), photo(e)
    T = Toile()
    c = proj([(3, 0, 3)])[0]
    fond(T, (.003, .011, .010), (.012, .080, .040), (.16, .62, .06), c, 1.15, .9, 6, "rayons")
    rayons(T, c, (.50, 1.7, .22), 1.0, 7, 5, 1.2)
    halo(T, c, .80, (.35, 1.1, .10), .45)
    sujet(T, ie, (1.2, 2.2, .4), (2.4, 1.8, .4), 1.05, .7, 1.1)
    sujet(T, im, (2.0, 2.2, .45), (3.0, 1.9, .45), 1.28, 1.0, 1.25)
    p = np.concatenate([getV(x) for x in b])
    t = proj([p[p[:, 1].argmin()]])[0]
    halo(T, t, .12, (2.2, 2.6, 1.2), 1.1, 1.4)
    for i in range(4):                                                                    # l'eclat du coup, a la pointe
        a = math.radians(20 + i * 90)
        q, _, _ = trait([t, t + np.array((math.cos(a), math.sin(a))) * (.30 if i % 2 == 0 else .20)], [.018, .001], 8)
        T.ajoute(np.clip(q, 0, 1) * 1.4, (2.0, 2.4, 1.0))
    etincelles(T, 64, c, 1.3, [(0, (.02, .01, .0)), (.28, (.30, .16, .01)), (.55, (1.0, .62, .08)), (.82, (2.2, 1.6, .4)), (1, (2.8, 2.5, 1.4))], 3, None, .8, .006, .09, 2.2, .35)
    fini(T, "p1_P")


# ------------------------------------------------------------------ 2 : Ignara
def p2_P():
    """Verre en fusion : la goutte incandescente au bout de la canne, trois eclats qui partent."""
    base()
    gemme("goutte_", (.40, .012, .001), (1.0, .20, .008), (1, .80, .26), 3.6, .030, .05, .30)
    gemme("eclat_f", (.55, .030, .002), (1.0, .42, .022), (1, .94, .58), 3.4, .050, .06, .45)
    mk("canne", (.150, .155, .180), .34, .9, lo=.28, hi=2.2, edge=2.0, scale=.07, ao=9, bump=.14, bump_scale=.4, cavity=.95)
    mk("laiton", (.70, .34, .09), .28, 1.0, lo=.3, hi=1.9, edge=1.8, scale=.07, ao=8, cavity=.95)
    mk("rouge_", (1.0, .16, .012), .4, emis=1.1, lo=.8, hi=1.2, edge=0, cavity=.2, ao=3)
    v = Vol((-40, -32, -48), (44, 32, 50), .8)
    v.add(limb([(22, 0, 38), (15, 0, 25), (5, 0, 8), (-3, 0, -13)], [6.0, 8.0, 17.0, 28.0]), 7)
    g = [solide(v, v.D + .5 * bruit3(v, 16, 2, 3), "goutte_", 40000)]
    a_, b_ = np.array((19.0, 0, 33.0)), np.array((60.0, 14, 112.0))
    u = (b_ - a_) / np.linalg.norm(b_ - a_)
    c = [tu([a_ - u * 2, a_ + u * 11], [5.6, 5.0], 18, "rouge_"), tu([a_ + u * 10, b_], [4.8, 4.8], 18, "canne")]
    for t, r in ((13, 6.6), (17, 6.0), (36, 6.4)):
        c.append(tu([a_ + u * (t - 1.8), a_ + u * (t - 1), a_ + u * (t + 1), a_ + u * (t + 1.8)], [r * .86, r, r, r * .86], 18, "laiton"))
    pose(g + c, (-3, 0, -5), (0, 0, 0), .90)
    e = []
    F = [[(0, 21), (6, 8), (9, -5), (1, -17), (-6, -9), (-8, 5)], [(1, 20), (8, 4), (5, -13), (-4, -18), (-9, -3), (-4, 9)], [(-1, 19), (5, 9), (8, -7), (0, -19), (-7, -6), (-6, 8)]]
    for i, (x, y, z, a, k) in enumerate(((-41, -10, 24, -52, 1.06), (40, -14, -16, 108, 1.10), (-34, -16, -42, 215, .98))):                                         # trois eclats, pas un de plus
        q = facettes_(relief(F[i], 5.0, "eclat_f", 1.0, .6, base_=.4, faces=1400))
        pose([q], (0, 0, 0), (0, 0, 24 * (-1) ** i), 1.0)
        e.append(pose([q], (x, y, z), (0, a, 0), k)[0])
    vue(54, 36)
    lumiere((1, .86, .68), 1.6, (1, .34, .05), 7, (1, .62, .22), 6, (.060, .035, .050))
    im, ic, ie = photo(g), photo(c), photo(e)
    T = Toile()
    p = proj([(-5.7, 0, -16.7)])[0]
    fond(T, (.008, .003, .012), (.030, .007, .020), (.24, .022, .010), p, 1.0, .75, 5, "spirale", 1.0)
    rayons(T, p, (1.2, .20, .02), .42, 5, 5, 1.0)
    for a0, a1 in ((100, 168), (205, 250), (-70, 10), (35, 62)):                          # l'onde de l'explosion, par morceaux
        arc(T, p, .90, a0, a1, .13, (1, .34, .05), 1, 0, abs(a0), .75, .7, .55)
    halo(T, p, .56, (1.5, .24, .02), .50)
    L = []
    for q in e:                                                                           # trainees : de la goutte vers les eclats
        z = centre(q)
        d = z - p
        n = np.array((-d[1], d[0]))
        for s in (-1, 0, 1):
            L.append(([z - d * .02 + n * s * .10, z - d * .18 + n * s * .11, z - d * .36 + n * s * .05], [.055, .045, .003]))
    feu(T, L, FEU, 4, .06, .95, 2.6, .75, .5, .95)
    sujet(T, ic, (2.6, 1.2, .5), (2.8, 1.5, .6), 1.7, .8, 1.2)
    sujet(T, im, (2.8, .80, .08), (3.0, 1.3, .25), 1.12, .75, .8, sat=1.15)
    cx, cy = p
    q = np.hypot((X - cx - .05) / .37, (Y - cy + .06) / .39)                                # le coeur chauffe a blanc, la peau rouge sombre
    n = bruit(X * 3.2 + bruit(X * 2, Y * 2, 2, 8), Y * 3.2, 4, 9)
    a0 = proj([(a_ + b_) * 0 + np.array((19.0, 0, 33.0)) * .9 + (-3, 0, -5)])[0]
    I_, _, _ = trait([p + (.02, .10), (p + a0) / 2 + (.02, .02), a0 + (.02, .04)], [.20, .12, .075], 16)          # le col reste liquide et clair jusqu'a la canne
    i = np.clip(np.maximum(1.02 - .55 * q ** 1.5, .40 + .42 * np.clip(I_, 0, 1) ** .7) + .30 * n, .34, 1)
    T.couvre(rampe(i, FEU) * 1.08, im.a * .80)
    for (x0, y0), (x1, y1), (x2, y2), w in (((-.31, .20), (-.40, .02), (-.33, -.20), .034), ((-.21, .33), (-.24, .30), (-.27, .27), .026)):                       # reflets du verre
        q, _, _ = trait([(cx + x0, cy + y0), (cx + x1, cy + y1), (cx + x2, cy + y2)], [.004, w, .004], 14)
        T.couvre(np.array((2.6, 2.1, 1.35)), np.clip(q * 1.6, 0, 1) * .82)
    q, _, _ = trait([(cx + .16, cy - .40), (cx + .34, cy - .27), (cx + .42, cy - .05)], [.003, .022, .003], 14)
    T.ajoute(np.clip(q, 0, 1) * .9, (2.4, 1.1, .25))
    halo(T, p + (.04, -.06), .24, (2.4, 1.5, .45), .55, 1.6)
    sujet(T, ie, (3.0, 1.2, .2), (3.0, 1.5, .4), 1.2, .9, 1.2)
    etincelles(T, 56, p, 1.2, FEU, 6, None, .5, .006, .09, 2.4, .45)
    fini(T, "p2_P")


def facettes_(o):
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    return o


# ------------------------------------------------------------------ 3 : Gorn
def p3_P():
    """Coeur de pierre : les plaques de granit se referment sur la geode d'or."""
    base()
    roche("roc", (.180, .178, .184), .10)
    gemme("orc", (.30, .10, .004), (1.0, .50, .045), (1, .93, .55), 2.6, .055, .10, .5)
    mk("coeur_", (1.0, .62, .14), .3, emis=1.6, lo=.8, hi=1.2, edge=0, cavity=.1, ao=3)
    n = 15
    i = np.arange(n) + .5
    z, a = 1 - 2 * i / n, i * PI * (3 - math.sqrt(5)) + .5
    U = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1)
    v = Vol((-43, -43, -43), (43, 43, 43), .95)
    r = np.sqrt(v.X ** 2 + v.Y ** 2 + v.Z ** 2) + 1e-3
    f = 1.7 * np.abs(bruit3(v, 13, 3, 4)) + .8 * bruit3(v, 5, 3, 5)
    K_ = np.stack([(v.X * u[0] + v.Y * u[1] + v.Z * u[2]) / r for u in U])                  # voisinage sur la sphere
    o, front = [], np.argsort(-(U @ np.array((-.12, -.97, .20))))
    fv = np.array((-.12, -.97, .20))
    for k in range(n):
        autre = np.max(np.delete(K_, k, 0), axis=0)
        cell = (autre - K_[k]) * r * .62
        facette = (K_[k] * r) - 35.5                                                       # dessus taille a plat
        D = np.maximum.reduce([r - 38.5, 25 - r, cell + .5, facette]) + f
        q = solide(v, D, "roc", 5200)
        u = U[k]
        rang = int(np.where(front == k)[0][0])
        l = u - fv * (u @ fv)
        l = l / (np.linalg.norm(l) + 1e-6)
        ec = u * 2.4 if rang > 4 else (l * (0, 9, 7, 5, 4)[rang] + u * (0, 7, 5, 4, 3)[rang])     # les plaques de devant arrivent
        if rang == 0:
            ec = np.array((-27.0, -22.0, 25.0))
        ax = np.cross(u, (0, 0, 1))
        c = u * 32
        pose([q], tuple(-c))
        w = (0, 0, 0) if rang > 4 else tuple(np.array((1, -1, 1)) * np.array((20, 9, 7, 5, 4))[rang] * np.sign(l + .01))
        pose([q], tuple(c + ec), w)
        o.append(q)
    g = [H.blob((0, 0, 0), (19, 19, 19), "orc", sub=5)]
    rr = np.random.default_rng(5)
    for i in range(46):                                                                    # cristaux d'or au coeur
        u = rr.normal(size=3)
        u[1] = -abs(u[1]) - .2
        u /= np.linalg.norm(u)
        el, az = math.degrees(math.acos(np.clip(u[2], -1, 1))), math.degrees(math.atan2(u[1], u[0]))
        g.append(cristal(tuple(u * 14), rr.uniform(3.4, 5.6), rr.uniform(12, 20), (0, el, az), 6, "orc"))
    e = cailloux(12, (0, -6, 0), 60, 3.4, 9, r0=.75)
    pose(o + g, (1, 0, -3), (0, 0, 0), 1.06)
    vue(56, 36)
    lumiere((1, .93, .82), 3.0, (1, .66, .20), 8, (1, .78, .35), 7, (.095, .095, .115))
    point((0, -25, 0), (1, .62, .14), 26, 6)
    im, ie = photo(o + g), photo(e)
    T = Toile()
    c = proj([(1, 0, -3)])[0]
    fond(T, (.008, .007, .010), (.060, .042, .024), (.52, .26, .035), c, 1.1, .8, 7, "rayons")
    halo(T, c, .78, (1.3, .62, .08), .6)
    for i in range(18):                                                                    # tout est attire vers le centre
        a = i * 2 * PI / 18 + rr.normal() * .08
        u = np.array((math.cos(a), math.sin(a)))
        l0, l1 = rr.uniform(1.05, 1.35), rr.uniform(.70, .82)
        q, _, _ = trait([c + u * l0, c + u * (l0 + l1) / 2, c + u * l1], [.001, .010, .024], 8)
        T.ajoute(np.clip(q, 0, 1) * .75, (1.6, .85, .16))
    sujet(T, ie, (2.0, 1.1, .25), (2.2, 1.2, .3), 1.0, .5, 1.1)
    sujet(T, im, (2.4, 1.35, .32), (2.6, 1.5, .4), 1.30, .95, 1.25)
    halo(T, c, .30, (1.7, .85, .12), .32, 1.6)
    etincelles(T, 44, c, 1.15, (1, .66, .20), 6, None, .5, .0055, .06, 2.2, .4)
    fini(T, "p3_P")


# ------------------------------------------------------------------ 4 : Vesper
def p4_P():
    """Entree en scene : le rideau s'entrouvre, une lame passe dans le rai de lumiere."""
    mats_vesper()
    d = arme_()
    mk("rideau", (.150, .020, .290), .60, lo=.22, hi=2.5, edge=1.3, scale=.06, ao=13, cavity=.95)
    mk("rideau2", (.260, .020, .230), .60, lo=.22, hi=2.4, edge=1.3, scale=.06, ao=12, cavity=.95)
    mk("orv", (.72, .38, .10), .30, 1.0, lo=.3, hi=1.9, edge=1.8, scale=.07, ao=8, cavity=.95)
    ZT = -14.0
    zz = [-66, -40, ZT, 10, 34, 52, 66]
    o = []

    def bords(z):
        return float(np.interp(z, zz, [27, 31, 41, 27, 12, 4, 3])), float(np.interp(z, zz, [70, 66, 57, 63, 68, 70, 70]))
    for s in (1, -1):
        def f(u, w, s=s):
            z = 66 - 132 * w
            a, b = bords(z)
            p = u ** .9
            pl = abs(math.sin(PI * (p * 5.5 + .15))) ** .75                                 # gros plis, serres a l'embrasse
            am = 7.5 * float(np.interp(z, [-66, ZT - 12, ZT, ZT + 14, 66], [1.15, .9, .45, .8, 1.1]))
            return s * (a + (b - a) * p), -am * pl - 3 * math.exp(-((z - ZT) / 16) ** 2), z
        o.append(nappe(f, 78, 60, "rideau", .9))
        o.append(tu([f(0, w) for w in np.linspace(.0, 1, 40)], 1.25, 8, "orv"))             # galon du bord
        Q = [(s * (38 + 21 * t), -10.5 - 3.5 * math.sin(t * PI), ZT + 5 * (t - .5) - 3 * math.sin(t * PI)) for t in np.linspace(0, 1, 14)]
        o.append(tu(Q, 2.7, 10, "orv"))
        o.append(tu(np.array(Q) + (0, -1.0, 4.6), 1.5, 8, "orv"))
        p = np.array((s * 41.0, -15.0, ZT - 4))                                             # gland
        o += [H.blob(tuple(p), (3.6, 3.6, 3.8), "orv", sub=3), tu([p - (0, 0, 2), p - (0, 0, 6), p - (0, 0, 19)], [2.6, 3.4, 4.8], 10, "orv")]
    def lamb(u, w):                                                                        # lambrequin a festons
        x = -70 + 140 * u
        b = 45 - 13 * abs(math.sin(PI * (u * 4))) ** .8
        z = 68 + (b - 68) * w
        return x, -14 - 3.0 * math.sin(w * PI) - 2.4 * abs(math.sin(PI * (u * 4 * (3 + 0 * w)))) * (1 - .4 * w), z
    o.append(nappe(lamb, 121, 14, "rideau2", .9))
    o.append(tu([np.array(lamb(u, 1.0)) + (0, -1.2, 0) for u in np.linspace(0, 1, 121)], 1.5, 8, "orv"))
    for u in np.linspace(.004, .996, 97):
        p = np.array(lamb(u, 1.0)) + (0, -1, 0)
        o.append(tu([p, p - (0, 0, 5.4)], [.75, .55], 5, "orv"))
    d += [tu([(0, 0, -3), (0, 0, 12)], [2.0, 2.3], 10, "rideau2"), H.blob((0, 0, -5), (3.0, 3.0, 3.0), "orv", sub=3)]
    d += [tu([(math.cos(q) * 2.5, math.sin(q) * 2.5, z + .3 * q / PI) for q in np.linspace(0, 2 * PI, 17)], .55, 6, "orv") for z in (-1, 2, 5, 8, 11)]
    pose(d, (0, 0, -30), (0, 0, 90), 1.0)                                                  # la lame, pointe en bas, sort de la fente
    for x in d[:-7]:                                                                      # une vraie lame de scene, plus large
        P = getV(x)
        P[:, 0] *= 1.32
        setV(x, P)
    pose(d, (0, 0, 0), (0, 205, 0), 1.33)
    pose(d, (0, 0, 0), (-16, 0, 0))
    pose(d, (1, -34, 0))
    vue(54, 34)
    lumiere((.95, .88, 1), 2.6, (.75, .20, 1), 6, (1, .30, .85), 6, (.075, .060, .115))
    point((0, 14, 6), (1, .45, .95), 170, 8)
    ir, il = photo(o), photo(d)
    l = il.C.max(2)[..., None]                                                             # le reflet de l'acier ne brule plus
    il.C = il.C * np.minimum(1, (.62 + .30 * np.tanh(np.maximum(l - .62, 0) / .9)) / np.maximum(l, 1e-3))
    T = Toile()
    fond(T, (.008, .002, .016), (.040, .006, .060), (.26, .030, .26), (0, -.05), 1.0, .70, 5, "rayons")
    q, t, _ = trait([(.0, 1.15), (0, .2), (0, -.95)], [.07, .17, .34], 12, bruit(X * 2, Y * 1, 2, 4) * .04)
    T.couvre(rampe(np.clip(q * .80, 0, .66), teinte((1, .24, .86))), sstep(0, .45, q) * .85)
    halo(T, (0, -.92), .60, (1.4, .30, 1.2), .30, 1.8, .22)
    sujet(T, ir, (1.3, .25, 2.0), (1.9, .35, 1.7), .84, .55, 1.3)
    for a, w in ((-.36, .05), (.36, .05), (.0, .07)):                                     # le rai deborde sur la scene
        q, t, _ = trait([(a * .15, .62), (a * .7, -.2), (a * 1.35, -1.1)], [.004, w, w * 1.6], 10)
        T.ajoute(np.clip(q, 0, 1) * (1 - .4 * t) * .16, (1.5, .45, 1.4))
    sujet(T, il, (2.9, 2.3, 3.0), (3.0, 2.3, 3.0), 1.45, 1.6, 1.4)
    P = np.concatenate([getV(x) for x in d])
    p = proj([P[P[:, 2].argmin()]])[0]
    halo(T, p, .09, (2.6, 1.6, 2.8), .8, 1.4)
    for i in range(4):
        a = math.radians(12 + i * 90)
        q, _, _ = trait([p, p + np.array((math.cos(a), math.sin(a))) * (.18 if i % 2 == 0 else .12)], [.012, .001], 8)
        T.ajoute(np.clip(q, 0, 1) * 1.2, (2.4, 1.6, 2.6))
    etincelles(T, 40, (0, -.1), .9, (1, .40, .95), 7, 90, 1.2, .005, .035, 2.0, .05)        # poussiere dans la lumiere
    fini(T, "p4_P")


# ------------------------------------------------------------------ 5 : Elwen
def p5_P():
    """Goutte de lune : elle se detache du croissant et tombe sur l'eau."""
    mats_elwen()
    gemme("goutte_", (.004, .115, .110), (.045, .72, .50), (.86, 1, .94), 2.3, .035, .05, .30)
    gemme("lune_", (.05, .14, .40), (.36, .66, 1.0), (.95, .99, 1), 1.5, .05, .20, .35)
    mk("eau", (.010, .050, .110), .10, .0, lo=.6, hi=1.6, edge=.4, scale=.05, ao=6, cavity=.4)
    L = [croissant((0, 0, 0), 19.5, 8.0, "lune_", 1.5, 56), croissant((0, -5.0, .4), 20, 1.2, "silver", 1.6, 56)]
    for i in range(4):
        a = -.95 + i * .55
        p, u = np.array((math.sin(a) * 26.5, 0, -math.cos(a) * 26.5)), np.array((math.sin(a), 0, -math.cos(a)))
        L.append(tu([p, p + u * 3.5, p + u * (12 - 4 * abs(a))], [2.1, 1.7, .06], 5, "silver", lisse=False))
    pose(L, (0, 0, 0), (0, 114, 0))
    pose(L, (-9.5, 4, 30), (0, 0, 0), 1.0)
    v = Vol((-22, -22, -34), (22, 22, 24), .55)
    v.add(limb([(0, 0, 21), (0, 0, 13), (0, 0, 1), (0, 0, -12)], [.25, 3.2, 10.5, 18.0]), 4)
    g = [solide(v, v.D, "goutte_", 30000)]
    pose(g, (1, -4, -7), (0, 0, 0), 1.0)
    ZE, n, m = -43.0, 110, 120
    V = []
    for i in range(n):                                                                     # l'eau et ses cercles
        r = 1.0 + 150 * (i / (n - 1)) ** 1.25
        for k in range(m):
            a = k * 2 * PI / m
            V.append((math.cos(a) * r, math.sin(a) * r - 4, ZE + 3.4 * math.cos(r * .30) * math.exp(-r / 48) + .35 * math.sin(math.cos(a) * r * .31 + 1) * min(1, r / 40)))
    F = [(i * m + k, i * m + (k + 1) % m, i * m + m + (k + 1) % m, i * m + m + k) for i in range(n - 1) for k in range(m)]
    w = [mesh("eau", V, F, M["eau"])]
    vue(56, 34, 15, 0, (0, 0, 0))
    lumiere((.92, .97, 1), 2.8, (.25, .85, 1), 8, (.35, 1, .75), 8, (.055, .095, .150))
    point((1, -4, -30), (.35, 1, .72), 90, 8)
    point((0, 50, 20), (.35, .65, 1), 300, 14)
    ie, il, im = photo(w), photo(L), photo(g)
    T = Toile()
    c = proj([(1, -4, -16)])[0]
    fond(T, (.003, .007, .022), (.016, .055, .140), (.06, .38, .62), (0, .25), 1.1, .85, 8, "spirale", .8)
    r = np.random.default_rng(3)
    for i in range(26):
        halo(T, (r.uniform(-1, 1), r.uniform(-.1, 1)), r.uniform(.004, .009), (1.0, 1.6, 2.2), r.uniform(.4, 1.5), 1.5)
    rayons(T, c, (.25, 1.2, 1.0), .7, 5, 5, 1.1)
    sujet(T, ie, None, None, 1.25, 0, 1.2)
    e = proj([(1, -4, ZE)])[0]
    for R_, k in ((.24, 1.0), (.52, .9), (.86, .7), (1.24, .45)):                            # cercles lumineux
        anneau(T, e, R_, .030, (.30, 1, .78), .27, k, int(R_ * 20), .6)
    halo(T, e, .45, (.35, 1.8, 1.3), .8, 1.5, .28)
    halo(T, proj([(-9.5, 4, 30)])[0], .55, (.35, .85, 1.8), .6)
    sujet(T, il, (1.0, 2.0, 3.0), (1.0, 2.2, 3.0), 1.55, .9, 1.15)
    h = proj([(1, -4, 15)])[0]
    q, _, _ = trait([h + (0, .16), h, h + (0, -.10)], [.003, .014, .010], 8)                 # le filet qui la retenait
    T.ajoute(np.clip(q, 0, 1) * 1.0, (.7, 2.2, 1.7))
    halo(T, c, .44, (.25, 1.6, 1.1), .75)
    sujet(T, im, (.6, 2.6, 2.0), (.8, 2.8, 2.2), 1.18, .8, .9)
    cx, cy = c
    for P, w_ in ((((-.17, .10), (-.245, -.03), (-.19, -.18)), .026), (((-.10, .20), (-.12, .175), (-.135, .15)), .018)):                                         # reflets
        q, _, _ = trait([(cx + a, cy + b) for a, b in P], [.003, w_, .003], 12)
        T.couvre(np.array((2.2, 2.7, 2.6)), np.clip(q * 1.6, 0, 1) * .85)
    halo(T, c + (.05, -.08), .16, (1.2, 2.7, 2.1), .55, 1.6)
    etincelles(T, 34, e, .9, (.35, 1, .78), 6, 90, .9, .005, .04, 2.1, .1)
    fini(T, "p5_P")


if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p%d_P" % i for i in range(6)], "sorts_six", 6)
            continue
        try:
            globals()[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
