"""Les cinq icones de sorts de Regnault (256 x 256), dans la peinture de icones.py.

P Tour en ruine   0 En avant   1 Pion   2 Roque   3 Rang de tours
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_regnault:P 0 1 2 3'   puis   'sorts_regnault:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_regnault as C_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
TAU_ = 2 * PI
SOLEIL = (1.0, .74, .28)
ORS = [(0, (.020, .008, .002)), (.25, (.17, .070, .012)), (.55, (.90, .46, .080)), (.82, (1.9, 1.25, .42)), (1, (2.9, 2.5, 1.5))]
PION = [(0, 0), (9.2, 0), (9.9, 1.4), (9.5, 3.4), (7.4, 5.0), (7.0, 6.4), (7.9, 7.5), (7.2, 9.0), (4.9, 12), (3.7, 17), (3.3, 21), (3.6, 23), (6.0, 24.2), (6.3, 25.4), (5.5, 26.7), (3.0, 27.8), (0, 28)]
TOUR = [(0, 0), (12.4, 0), (13.2, 1.8), (12.7, 4.6), (10.2, 6.8), (9.6, 8.6), (10.6, 10.0), (9.7, 11.8), (8.0, 16), (7.3, 25), (7.5, 31.5), (9.2, 33.6), (11.0, 35.2), (11.6, 36.8), (11.6, 42), (8.2, 42), (8.2, 39.5), (0, 39.5)]
ROI = [(0, 0), (12.6, 0), (13.4, 1.8), (12.9, 4.8), (10.4, 7.0), (9.8, 8.8), (10.8, 10.2), (9.9, 12), (7.6, 17), (6.0, 26), (5.6, 34), (6.2, 37.5), (9.4, 39), (10.2, 40.4), (9.0, 41.8), (6.4, 42.8), (7.6, 44), (7.2, 45.6), (5.8, 46.6), (6.6, 52), (9.4, 60), (10.0, 62), (8.8, 63.6), (5.0, 65.8), (2.4, 67.2), (0, 67.6)]


def matieres_():
    base(feu_=((1.0, .66, .20), dict(glow=1, hi=2.0)))
    mk("ivoire", (.60, .54, .43), .22, lo=.62, hi=1.25, edge=.9, scale=.05, ao=9, bump=.04, cavity=.8)
    mk("ebene", (.040, .036, .052), .16, .15, lo=.55, hi=2.4, edge=2.0, scale=.05, ao=9, bump=.04, cavity=.8)
    mk("or_", (.60, .36, .095), .22, 1.0, lo=.5, hi=1.8, edge=1.8, scale=.05, ao=8, bump=.05, cavity=.95)


def tourne(prof, mat, P=(0, 0, 0), k=1.0):
    return C_.tournage(P, [(r * k, z * k) for r, z in prof], mat, 56, (0, 0, 1), 42)


def filets(P, L, k=1.0, e=.55, mat="or_"):
    a = np.linspace(0, TAU_, 49)
    return [tu(np.stack([P[0] + np.cos(a) * r * k, P[1] + np.sin(a) * r * k, 0 * a + P[2] + z * k], 1), e * k, 8, mat) for r, z in L]


def pion(P, mat="ivoire", k=1.0):
    P = np.asarray(P, float)
    return [tourne(PION, mat, P, k), H.blob(tuple(P + (0, 0, 32.4 * k)), (6.5 * k,) * 3, mat, sub=4)] + filets(P, ((9.9, 1.5), (7.9, 7.6), (6.3, 25.5)), k)


def tour(P, mat="ebene", k=1.0, a0=0.0, trim=True):
    P = np.asarray(P, float)
    o = [tourne(TOUR, mat, P, k)] + C_.creneaux(P + (0, 0, 41.8 * k), (0, 0, 1), 11.3 * k, 6, 6.6 * k, 3.0 * k, [(mat, None)], .60, a0)
    return o + (filets(P, ((13.2, 1.9), (10.6, 10.1), (11.8, 36.6)), k) if trim else [])


def roi(P, mat="ivoire", k=1.0):
    P = np.asarray(P, float)
    o = [tourne(ROI, mat, P, k)] + filets(P, ((13.4, 1.9), (10.8, 10.3), (10.2, 40.4), (10.0, 62)), k)
    c = P + (0, 0, 76 * k)
    for d, l in (((0, 0, 1), 7.8), ((0, 0, -1), 8.6), ((1, 0, 0), 7.2), ((-1, 0, 0), 7.2)):
        d = np.asarray(d, float)
        o.append(tu([c, c + d * l * .45 * k, c + d * l * .92 * k, c + d * l * k], [1.9 * k, 1.7 * k, 3.4 * k, 2.8 * k], 4, "or_", None, False))
    o.append(H.blob(tuple(c + (0, -1.4 * k, 0)), (2.6 * k,) * 3, "feu_", sub=3))
    return o


def echiquier(n=9, c=16.0, z=0.0, h=5.0, y0=-2, seed=1, jeu=.35):
    """Cases d'un echiquier, a peine descellees."""
    g = np.random.default_rng(seed)
    o = []
    for i in range(-n // 2 + 1, n // 2 + 1):
        for j_ in range(y0, n + y0):
            m = "ivoire" if (i + j_) % 2 else "ebene"
            w = c / 2 - jeu
            V = [(sx * (w - e), sy * (w - e), zz) for e, zz in ((0, -h), (0, -.8), (.8, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            F = [(3, 2, 1, 0), (8, 9, 10, 11)] + [(r * 4 + k, r * 4 + (k + 1) % 4, r * 4 + 4 + (k + 1) % 4, r * 4 + 4 + k) for r in range(2) for k in range(4)]
            q = mesh("case", np.array(V, float), F, M[m])
            q.data.polygons.foreach_set("use_smooth", [False] * len(q.data.polygons))
            o.append(place(q, (i * c, j_ * c, z + g.uniform(-.5, .3)), (g.normal() * .8, g.normal() * .8, 0)))
    return o


def fond_roi(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.012, .009, .012), (.055, .038, .030), (.42, .23, .055), c, k, .85, seed, genre)


LUM = dict(cle=(1, .95, .86), kc=2.5, g=(1, .62, .16), kg=8, d=(.75, .80, 1), kd=7, amb=(.095, .088, .10))


def p():
    """Tour en ruine : les pierres d'une tour brisee remontent a leur place dans la lumiere."""
    matieres_()
    v = Vol((-19, -19, -1), (19, 19, 52), .42)
    r = np.hypot(v.X, v.Y)
    z_, r_ = np.array([q[1] for q in TOUR[1:15]], float), np.array([q[0] for q in TOUR[1:15]], float)
    z_ = np.append(z_, 49)
    r_ = np.append(r_, 11.6)
    D = np.maximum(r - np.interp(v.Z, z_, r_), np.maximum(-v.Z, v.Z - 48.6))
    D = np.maximum(D, -np.maximum(r - 8.2, 39.5 - v.Z))                            # le creux du sommet
    a = np.arctan2(v.Y, v.X)
    cr = np.abs(((a / TAU_ * 6 + .25) % 1) - .5) * TAU_ / 6 * np.maximum(r, 1)
    D = np.maximum(D, -np.maximum(cr - 2.4, 42.0 - v.Z))                           # creneaux
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    b = (fbm(P * .10, 3, 4) * 6.5 + np.abs(fbm(P * .22, 3, 8)) * 3.2).reshape(v.n)
    coupe = (v.Z - 29) * .80 + (v.X + 1) * .72 - v.Y * .10 + b                     # la cassure, en biais
    joints = np.minimum(np.abs((v.Z - 14) % 7.2 - 3.6) - .22, 9)                   # assises de pierre
    corps = np.maximum(np.maximum(D, coupe), -np.maximum(joints, -(D + .75)))
    o = [v.mesh(np.broadcast_to(corps, v.n).astype(np.float32).copy(), M["ivoire"], 60000)]
    lit = np.maximum(np.maximum(D + 2.6, coupe - 1.1), 6 - v.Z)
    o.append(v.mesh(np.broadcast_to(lit, v.n).astype(np.float32).copy(), M["feu_"], 9000))
    o += filets((0, 0, 0), ((13.2, 1.9), (10.6, 10.1)))
    haut = np.maximum(D, -(coupe - 3.4))                                         # le haut, en blocs qui reviennent
    g = np.random.default_rng(5)
    C = np.array([(-9, -4, 45), (3, -10, 45), (11, -1, 45), (2, 9, 45), (-4, -8, 36), (8, -7, 35), (7, 5, 33), (6, -4, 25)], float)
    d = np.stack([np.linalg.norm(P - c, axis=1) for c in C], 1)
    q = d.argmin(1).reshape(v.n)
    d2 = np.sort(d, 1)
    ecart = ((d2[:, 1] - d2[:, 0]) * .5).reshape(v.n)
    for i, c in enumerate(C):
        E = np.maximum(haut, np.where(q == i, .30 - ecart, 3.0)).astype(np.float32)
        if (E < 0).sum() < 60:
            continue
        k = v.mesh(E, M["ivoire"], 5000)
        s = np.array((c[0] * .30 + 2.5, c[1] * .30, (c[2] - 25) * .30 + 5.0))
        setV(k, (getV(k) - c) @ rot(*g.uniform(-15, 15, 3)).T + c + s)
        o.append(k)
    pi = []
    for i in range(16):
        a_ = g.uniform(0, TAU_)
        s = g.uniform(1.0, 2.8)
        pi.append(place(rock(200 + i, (s, s * .8, s * 1.1), 9, 2, .45, .9, .01, 0, M["ivoire" if i % 3 else "ebene"]), (math.cos(a_) * g.uniform(13, 27) + 3, math.sin(a_) * 9 - 5, g.uniform(4, 62)), tuple(g.uniform(0, 360, 3))))
    pose(o + pi, (-2, 0, -29), (0, 0, 0), 1.0)
    pose(o + pi, (0, 0, 0), (0, -5, 14), 1.52)
    vue(55, 32, 10)
    lumiere(**LUM)
    point((3, 2, 10), (1, .62, .18), 60, 4)
    im = photo(o + pi)
    T = Toile()
    c = np.array((.12, .10))
    fond_roi(T, c, 1.45, 4, "rayons")
    rayons(T, (.05, -.55), (1.5, .85, .22), .8, 5, 5, 1.5)
    halo(T, c, .60, (1.4, .78, .18), .8, 1.7)
    sujet(T, im, (2.6, 1.6, .45), (1.7, 1.7, 2.2), 1.05, .85, 1.25)
    halo(T, c, .30, (1.8, 1.05, .30), .45, 1.6)
    for i, (x, y0, y1, w) in enumerate(((-.42, -.7, .55, .014), (.46, -.75, .75, .018), (.30, -.3, .95, .012), (-.20, -.1, .85, .010), (.62, -.5, .35, .010))):
        q, t, _ = trait([(x, y0), (x + .015, (y0 + y1) / 2), (x, y1)], [.001, w, .001], 12)
        T.ajoute(flou(np.clip(q, 0, 1), 3) * .6 + np.clip(q, 0, 1) * .8, (1.9, 1.15, .38))
    m = sstep(-.52, -.95, Y + .10 * bruit(X * 2, Y * 2, 3, 6)) * .8
    fumee(T, m, (.030, .020, .016), (.50, .36, .20), 7, 2.2, (0, 1), .6)
    etincelles(T, 50, (.05, -.4), 1.3, ORS, 6, 90, .5, .0055, .08, 2.2)
    fini(T, "p16_P")


def a0():
    """En avant : trois pions blancs glissent en ligne, l'or dans leur sillage."""
    matieres_()
    o, G = [], []
    for i, (x, y, k) in enumerate(((22, -34, 1.30), (-6, 0, 1.18), (-32, 32, 1.10))):
        q = pion((0, 0, 0), "ivoire", k)
        pose(q, (0, 0, 0), (0, 13, 0))
        G.append(pose(q, (x, y, .5)))
    s = echiquier(9, 17, 0, 5, -4, 3)
    vue(54, 38, 24, -24, (5, -8, 16))
    lumiere(**LUM)
    im = [photo(q) for q in G]
    is_ = photo(s)
    T = Toile()
    fond_roi(T, (.4, .2), 1.4, 6, (22,))
    is_.a = is_.a * sstep(1.25, .55, np.hypot(X - .1, (Y + .45) * 1.0))
    sujet(T, is_, None, None, .62, 0, 1.0)
    base_ = [proj([(x, y, 0)])[0] for x, y in ((22, -34), (-6, 0), (-32, 32))]
    haut = [proj([(x, y, 38 * k)])[0] for x, y, k in ((22, -34, 1.30), (-6, 0, 1.18), (-32, 32, 1.10))]
    d = proj([(40, 0, 0)])[0] - proj([(0, 0, 0)])[0]
    d = d / np.linalg.norm(d)
    g = np.random.default_rng(3)
    for i in (2, 1, 0):
        L = []
        h = haut[i] - base_[i]
        for j_ in range(6):                                                      # sillage : l'air dore derriere chaque pion
            p_ = base_[i] + h * (.06 + .17 * j_)
            l = g.uniform(.55, .95)
            L.append(([p_, p_ - d * l * .4 + (0, .02), p_ - d * l * .75 - (0, .01), p_ - d * l], [.05, .055, .03, .004]))
        feu(T, L, ORS, 4 + i, .03, .75, 2.2, .55, .5, .75)
        q, t, _ = trait([base_[i] - d * 1.1, base_[i] + d * .10], [.004, .055], 14)   # trainee sur les cases
        T.ajoute(flou(np.clip(q, 0, 1), 5) * .8 + np.clip(q, 0, 1) ** 2 * .7, (1.7, .95, .25))
        sujet(T, im[i], (2.8, 1.7, .45), (1.7, 1.7, 2.2), (1.18, 1.0, .82)[i], .85, 1.25)
    c = base_[0] + d * .17
    arc(T, tuple(c - d * .42 + (0, .28)), .66, -72, 24, .10, ORS, 1.0, 0, 4, .8, 1.0, .6)
    etincelles(T, 48, tuple(base_[0]), 1.1, ORS, 5, 20, .7, .0055, .09, 2.2)
    fini(T, "p16_0")


def a1():
    """Pion : une piece blanche se pose, sa case s'allume."""
    matieres_()
    q = pion((0, 0, 0), "ivoire", 1.62)
    s = echiquier(9, 27, 0, 7, -3, 4)
    a = np.array([(-13.5, -13.5), (13.5, -13.5), (13.5, 13.5), (-13.5, 13.5), (-13.5, -13.5)], float)
    li = [tu(np.c_[np.concatenate([np.linspace(p_, r_, 8, endpoint=False) for p_, r_ in zip(a, a[1:])] + [a[:1]]), np.full(33, .5)], .75, 6, "feu_")]
    vue(47, 34, 27, 24, (0, 0, 27))
    lumiere(**LUM)
    point((0, -20, 6), (1, .66, .20), 26, 4)
    point((16, 6, 5), (1, .66, .20), 14, 4)
    im, is_ = photo(q), photo(s + li)
    T = Toile()
    c = proj([(0, 0, 0)])[0]
    fond_roi(T, (0, .25), 1.35, 9, "nuage")
    is_.a = is_.a * sstep(1.30, .55, np.hypot(X, (Y - c[1]) * 1.25))
    sujet(T, is_, None, None, .85, 0, 1.1)
    Q = proj([(x, y, 0) for x, y in a[:4]])                                         # colonne de lumiere au-dessus de la case
    x0, x1, yb = Q[:, 0].min(), Q[:, 0].max(), c[1]
    col = sstep(x0 - .02, x0 + .07, X) * sstep(x1 + .02, x1 - .07, X) * sstep(yb - .30 * (1 - np.abs(X - c[0]) / (x1 - c[0])).clip(0, 1) - .02, yb + .05, Y)
    bord = np.exp(-((np.abs(X - c[0]) - (x1 - c[0]) + .04) / .030) ** 2) * sstep(yb - .05, yb + .05, Y)
    f = np.clip(.6 + bruit(X * 9, Y * .8, 3, 5) * 1.1, 0, 1)
    T.ajoute(col * f * .55 * sstep(1.25, -.4, Y) + bord * .55 * sstep(1.1, -.3, Y), (1.5, .88, .26))
    anneau(T, c, .80, .06, SOLEIL, .46, .8, 4, .5)
    anneau(T, c, 1.05, .04, SOLEIL, .46, .4, 5, .5)
    sujet(T, im, (2.8, 1.7, .45), (1.9, 1.7, 1.9), 1.08, .8, 1.25)
    halo(T, c, .42, (1.5, .85, .22), .45, 1.7, .5)
    etincelles(T, 46, tuple(c), 1.25, ORS, 6, 90, .55, .0055, .07, 2.2)
    fini(T, "p16_1")


def a2():
    """Roque : le roi blanc et la tour noire echangent leurs cases."""
    matieres_()
    r_, t_ = roi((0, 0, 0), "ivoire", .98), tour((0, 0, 0), "ebene", 1.22, .3)
    pose(r_, (0, 0, 0), (0, 12, 0))
    pose(r_, (-25, -4, -37))
    pose(t_, (0, 0, 0), (0, 10, 0))
    pose(t_, (23, 4, -35))
    vue(55, 34, 9)
    lumiere(**dict(LUM, kd=9, kg=9))
    ir, it = photo(r_), photo(t_)
    T = Toile()
    fond_roi(T, (0, 0), 1.45, 5)
    halo(T, (0, 0), .80, (1.0, .55, .13), .75, 1.9)

    def fleche(a0, a1, R, w, ecr, inc, devant):
        """Ruban d'or qui tourne et finit en pointe."""
        a = np.radians(np.linspace(a0, a1, 40))
        k = math.radians(inc)
        x, y = np.cos(a) * R, np.sin(a) * R * ecr
        P = np.stack([x * math.cos(k) - y * math.sin(k), x * math.sin(k) + y * math.cos(k)], 1)
        q, t, c = trait([tuple(p_) for p_ in P[::5]] + [tuple(P[-1])], [.012, w * .8, w, w], 40)
        m = sstep(.02, .14, q)
        T.assombrit(flou(m.astype(np.float32), 8) * .5 * (1 - m))
        T.couvre(rampe(np.clip(.38 + .50 * t + .30 * (1 - np.abs(c)) - .15, 0, 1), ORS), m)
        d = P[-1] - P[-3]
        d /= np.linalg.norm(d)
        n = np.array((-d[1], d[0]))
        u, v_ = (X - P[-1][0]) * d[0] + (Y - P[-1][1]) * d[1], (X - P[-1][0]) * n[0] + (Y - P[-1][1]) * n[1]
        L = w * 3.6
        pt = sstep(.012, -.004, np.maximum(np.abs(v_) - (L - u) * .62, -u - .01))
        T.assombrit(flou(pt.astype(np.float32), 6) * .4 * (1 - pt))
        T.couvre(rampe(np.clip(.95 - .35 * np.abs(v_) / w, 0, 1), ORS), pt)
        T.ajoute(flou(np.maximum(m * t, pt).astype(np.float32), 12) * .55, (1.6, .85, .20))
    fleche(165, 28, .84, .058, .82, 0, False)                                      # par-dessus, derriere les pieces
    sujet(T, it, (2.4, 1.4, .40), (2.2, 1.8, 1.6), 1.25, .9, 1.25)
    sujet(T, ir, (2.8, 1.7, .45), (1.8, 1.7, 2.0), 1.02, .9, 1.25)
    fleche(-15, -152, .84, .058, .82, 0, True)                                     # et par-dessous, devant
    etincelles(T, 44, (0, 0), 1.2, ORS, 6, None, .5, .0055, .06, 2.0, .4)
    fini(T, "p16_2")


def a3():
    """Rang de tours : un rempart de tours surgit et repousse tout devant lui."""
    matieres_()
    G = []
    for i, x in enumerate((-46, -23, 0, 23, 46)):
        y = -3.0 * (1 - (x / 46) ** 2) * 4
        G.append(tour((x, y, -30 + (0 if i % 2 else 2)), "ebene" if i % 2 else "ivoire", 1.24, .26))
    g = np.random.default_rng(4)
    s = []
    roche("dalle", (.15, .125, .105))
    for i in range(30):                                                          # le sol se souleve a leur pied
        x = g.uniform(-62, 62)
        k = g.uniform(4, 9)
        s.append(place(rock(400 + i, (k * 1.3, k, k * .8), 11, 3, .5, .9, .02, .03, M["dalle"]), (x, -20 - g.uniform(0, 14), -33 - g.uniform(0, 7)), tuple(g.uniform(0, 360, 3))))
    vue(56, 40, 7, 0, (0, 0, -4))
    lumiere(**dict(LUM, kc=2.7))
    point((0, -46, -20), (1, .62, .18), 60, 8)
    im, is_ = photo([q for t_ in G for q in t_]), photo(s)
    T = Toile()
    fond_roi(T, (0, .1), 1.5, 8, "rayons")
    rayons(T, (0, -.25), (1.6, .92, .24), 1.0, 4, 6, 1.4)
    halo(T, (0, .15), .85, (1.1, .60, .14), .7, 1.9)
    sujet(T, im, (2.7, 1.6, .45), (2.2, 1.8, 1.4), 1.12, .85, 1.25)
    for i, (y, R, w, k) in enumerate(((-.14, 1.05, .30, 1.0), (-.40, 1.22, .24, .9))):    # l'onde qui repousse, vers nous
        arc(T, (0, y + .16), R, 200, 270, w, ORS, .42, 0, 3 + i, k, 1.2, .75)
        arc(T, (0, y + .16), R, 340, 270, w, ORS, .42, 0, 6 + i, k, 1.2, .75)
    sujet(T, is_, (2.4, 1.4, .40), (2.4, 1.5, .50), 1.1, .7, 1.2)
    m = sstep(-.60, -.98, Y + .10 * bruit(X * 2, Y * 2, 3, 6)) * .8
    fumee(T, m, (.030, .020, .016), (.52, .36, .19), 7, 2.2, (0, 1), .65)
    etincelles(T, 56, (0, -.45), 1.3, ORS, 6, 90, .9, .006, .08, 2.3)
    fini(T, "p16_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p16_P", "p16_0", "p16_1", "p16_2", "p16_3"], "sorts_p16", 5)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
