"""Cheneval, le Dernier Chene : homme-arbre du Bois-sans-Aube (voir CHAMPIONS.md, fiche 26).

Lancer : pool.ps1 'h_cheneval:croquis26' | 'h_cheneval:champion26'
Le corps est fait de deux bois : un coeur de racines tressees (plus rouge) et, par-dessus, des plaques d'ecorce grise crevassee.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *

brancher(sys.modules[__name__])

ECORCE, ECLAIR, FENTE = A3(.138, .088, .060), A3(.370, .275, .185), A3(.028, .016, .016)
RACINE, AUBIER, CERNE = A3(.200, .100, .052), A3(.560, .350, .165), A3(.215, .100, .040)
MOUSSE, MOUSSE2 = A3(.082, .094, .030), A3(.245, .245, .085)
ROUX, ORANGE, POURPRE, BLOND = A3(.560, .120, .018), A3(.860, .300, .035), A3(.270, .036, .024), A3(.860, .520, .110)
_G = np.random.default_rng(77)
_HASARD = _G.random((65536, 4)).astype(np.float32)


_tube0 = tube


def tube(P, R, seg=8, mat=None):
    """Tube dont les rayons sont donnes en quelques points."""
    R = np.atleast_1d(np.asarray(R, float))
    if len(R) != len(P):
        R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R)
    return _tube0(P, R, seg, mat)


# ------------------------------------------------------------------ Bois
def cellules(X):
    """Cellules irregulieres : distance au bord, hasard et centre de la cellule la plus proche."""
    X = np.asarray(X, np.float32)
    I = np.floor(X).astype(np.int64)
    n = len(X)
    f1, f2 = np.full(n, 9e9, np.float32), np.full(n, 9e9, np.float32)
    r, c = np.zeros(n, np.float32), np.zeros((n, 3), np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                K = I + (dx, dy, dz)
                h = _HASARD[(K[:, 0] * 73856093 ^ K[:, 1] * 19349663 ^ K[:, 2] * 83492791) & 65535]
                C = K + h[:, :3]
                d = np.sqrt(((X - C) ** 2).sum(1))
                p = d < f1
                f2 = np.where(p, f1, np.minimum(f2, d))
                f1 = np.where(p, d, f1)
                r[p], c[p] = h[p, 3], C[p]
    return f2 - f1, r, c


class Ecorce:
    """Plaques allongees le long de l'axe a-b, un peu vrillees."""
    def __init__(s, a, b, larg=6.0, long=17.0, tors=.012, graine=1, onde=1.3):
        s.a, s.larg, s.long, s.tors, s.gr, s.onde = np.asarray(a, float), larg, long, tors, graine, onde
        s.d, s.f, s.l = repere(np.asarray(a, float), np.asarray(b, float))

    def __call__(s, P):
        Q = np.asarray(P, float) - s.a
        t, x, y = Q @ s.d, Q @ s.f, Q @ s.l
        an = t * s.tors
        x, y = x * np.cos(an) - y * np.sin(an), x * np.sin(an) + y * np.cos(an)
        x, y = x + s.onde * np.sin(t * .23 + s.gr), y + s.onde * np.sin(t * .19 + s.gr * 2.1)
        X = np.stack([x / s.larg + s.gr * 13.7, y / s.larg + s.gr * 5.1, t / (s.long * 2.1) + s.gr * 3.3], 1)
        e, r, c = cellules(X)
        f = .5 + .5 * np.sin(np.arctan2(y, x) * np.round(np.hypot(x, y).mean() * 6.3 / s.larg * 1.5) + 1.1 * np.sin(t * .31 + r * 9) + r * 6)      # cannelures
        return e * (.80 + .20 * f), r, (X[:, 2] - c[:, 2]) * .8 + (f - .5) * .9


class Tresse:
    """Racines tressees autour de l'axe a-b : deux familles qui se croisent."""
    def __init__(s, a, b, n=9, pas=.13, graine=0):
        s.a, s.n, s.pas, s.gr = np.asarray(a, float), n, pas, graine
        s.d, s.f, s.l = repere(np.asarray(a, float), np.asarray(b, float))

    def __call__(s, P):
        Q = np.asarray(P, float) - s.a
        t, th = Q @ s.d, np.arctan2(Q @ s.l, Q @ s.f)
        t = t + 1.6 * np.sin(th * 2 + s.gr)
        a, b = s.n * th / 2 + s.pas * t + s.gr, s.n * th / 2 - s.pas * t * 1.15 + 1 + s.gr
        w = .20 * np.sin(t * .42 + th * 2)
        h1, h2 = np.abs(np.cos(a)) ** .6 + w, np.abs(np.cos(b)) ** .6 - w
        return np.maximum(h1, h2), .5 + .5 * np.sin(np.floor(np.where(h1 > h2, a, b * 1.7) / PI) * 2.4)


def bande(v, D, e=5.0):
    I = np.nonzero(np.abs(D) < e)
    return I, np.stack([v.ax[a][I[a]] for a in range(3)], 1)


def peint(o, c, lueur=0.0):
    lu = np.broadcast_to(np.asarray(lueur, float), len(c))
    set_col(o, "peint", np.concatenate([np.clip(c, 0, 1), lu[:, None]], 1).astype(np.float32))
    return o


def teinte_ecorce(o, ec, clair=1.0, mousse=.0, z0=0.0, seed=1):
    P, N = getV(o), getN(o)
    e, r, q = ec(P)
    c = ECORCE * clair * (.70 + .75 * r)[:, None]
    c = melange(c, ECLAIR * clair, sstep(.16, .55, e + .22 * q) * (.40 + .45 * r))
    c = melange(c, A3(.330, .325, .250), sstep(.45, .95, N[:, 2]) * .45)                   # lichen gris sur le dessus
    c = melange(c, RACINE * .8, sstep(-.35, -.95, N[:, 2]) * .6)
    c = melange(c, FENTE, sstep(.17, .03, e))
    if mousse:
        g = np.sin(P @ A3(.31, .22, .17) + seed) + np.sin(P @ A3(-.19, .33, .25) + 2 * seed)
        c = melange(c, MOUSSE + (MOUSSE2 - MOUSSE) * r[:, None], sstep(.2, 1.1, g) * sstep(-.2, .5, N[:, 2]) * mousse)
    return peint(o, c)


def coquille(v, D, ec, ep, reg, faces, prof=1.8, bosse=1.2, dedans=1.3, clair=1.0, mousse=0.0, taille=2.6, seed=1):
    """Ecorce posee sur le corps D, d'epaisseur ep, la ou reg(P, hasard) < 0 : les plaques se detachent une a une."""
    bosse, taille = bosse * .75, taille * .62
    I, P = bande(v, D)
    e, r, q = ec(P)
    d = D[I] + prof * (1 - sstep(0, .26, e)) - bosse * (r - .5) - .55 * q
    S = np.full(v.n, 9., np.float32)
    S[I] = np.maximum(np.maximum(d - ep, -(D[I] + dedans)), reg(P, r))
    o = v.mesh(S, M["crin"], faces)
    tailler(o, taille, .55, 16, seed)
    return net(teinte_ecorce(o, ec, clair, mousse, seed=seed), 13)


def tresse(v, D, tr, reg, faces, amp=1.5, clair=1.0, seve=None, taille=2.0):
    """Coeur de racines tressees."""
    I, P = bande(v, D)
    h, r = tr(P)
    S = np.full(v.n, 9., np.float32)
    S[I] = np.maximum(D[I] + amp * (1 - h), reg(P))
    S[np.logical_and(D <= -5, True)] = np.where(D[D <= -5] < -5, 9, 9)
    o = v.mesh(np.maximum(S, -(D + 3.4)).astype(np.float32), M["crin"], faces)
    P = getV(o)
    h, r = tr(P)
    c = RACINE * clair * (.65 + .7 * r)[:, None]
    c = melange(c, AUBIER * .75, sstep(.82, 1.08, h) * .55)
    c = melange(c, FENTE, sstep(.72, .45, h))
    return net(peint(o, c), 20)


def racine(P, R, c=RACINE, bout=None, n=14, seg=7, noue=.13, seed=0, mousse=0.0, angle=22):
    """Racine ou branche noueuse, peinte."""
    P = spline(np.asarray(P, float), n) if len(P) > 2 else np.linspace(P[0], P[1], n)
    k = np.linspace(0, 1, n)
    g = np.random.default_rng(seed)
    R_ = np.interp(k, np.linspace(0, 1, len(R)), R)
    P = P + g.normal(0, 1, P.shape) * (R_ * .16)[:, None] * (np.sin(k * PI) > .2)[:, None]
    R_ = np.maximum(R_ * (1 + noue * g.uniform(-1, 1.4, n)), .03)
    o = tube(P, R_, seg, M["crin"])
    V, N = getV(o), getN(o)
    t = np.concatenate([np.repeat(k, seg), np.zeros(max(0, len(V) - n * seg))])[:len(V)]
    c = np.asarray(c, float)
    C = c * (.72 + .5 * np.sin(np.arange(len(V)) * 2.4) ** 2)[:, None]
    if bout is not None:
        C = melange(C, bout, sstep(.3, 1, t))
    C = melange(C, ECLAIR, sstep(.35, .95, N[:, 2]) * .45)
    C = melange(C, FENTE, sstep(-.3, -.95, N[:, 2]) * .55)
    if mousse:
        C = melange(C, MOUSSE2, sstep(.2, .7, N[:, 2]) * mousse)
    return net(peint(o, C), angle)


def cernes(c, n, R, nr, nt=30, haut=(0, 0, 1), bombe=.5, seed=1, fente=None, clair=1.0, sombre=1.1):
    """Bois scie : cernes de croissance en relief, une fente en etoile. R(theta) = contour."""
    c, n = np.asarray(c, float), unit(n)
    u = unit(np.cross(haut, n))
    w = np.cross(n, u)
    th = np.linspace(0, TAU, nt, endpoint=False)
    g = np.random.default_rng(seed)
    dec = A3(g.uniform(-.14, .14), g.uniform(-.14, .14))                             # coeur excentre
    Rt = np.array([R(t) for t in th]) if callable(R) else np.full(nt, float(R))
    V, C, F = [], [], []
    ray = [1.0]
    for i in range(nr):
        ray += [1 - (i + .70) / (nr + .4), 1 - (i + 1) / (nr + .4)]
    for i, f in enumerate(ray):
        q = f ** .9
        rel = bombe * (1 - f * f) + (.0 if i % 2 == 0 else .16) - (.10 if i == 0 else 0)
        onde = 1 + .03 * np.sin(th * 5 + i * .3 + seed) * f
        x = np.cos(th) * Rt * q * onde + dec[0] * Rt.mean() * (1 - f)
        y = np.sin(th) * Rt * q * onde + dec[1] * Rt.mean() * (1 - f)
        cr = np.zeros(nt)
        if fente:
            for a0, l in fente:
                cr = np.maximum(cr, np.exp(-(np.angle(np.exp(1j * (th - a0))) / .13) ** 2) * (f > 1 - l))
        V.append(c + u * x[:, None] + w * y[:, None] + n * (rel - 1.5 * cr)[:, None])
        k = (.80 + .45 * g.random()) * clair
        col = (AUBIER * k if i % 2 == 0 else CERNE * k * sombre) * (1 + .12 * np.sin(th * 3 + seed))[:, None]
        if i == 0:
            col = np.tile(CERNE * .7, (nt, 1))
        C.append(melange(col, FENTE, cr))
    m = len(ray)
    V.append((c + u * dec[0] * Rt.mean() + w * dec[1] * Rt.mean() + n * (bombe + .1))[None])
    C.append((CERNE * .8)[None])
    for i in range(m - 1):
        F += [(i * nt + a, i * nt + (a + 1) % nt, (i + 1) * nt + (a + 1) % nt, (i + 1) * nt + a) for a in range(nt)]
    F += [((m - 1) * nt + a, (m - 1) * nt + (a + 1) % nt, m * nt) for a in range(nt)]
    V, C, out = np.concatenate(V), np.concatenate(C), []
    pas = max(nt, (330 // nt) * nt)                                                  # par couronnes de moins de 700 triangles : le jeu n'y touche pas
    for a in range(0, len(F), pas):
        G = np.array([q if len(q) == 4 else (*q, q[-1]) for q in F[a:a + pas]])
        u_, inv = np.unique(G, return_inverse=True)
        o = mesh("cernes", V[u_], [tuple(dict.fromkeys(q)) for q in inv.reshape(-1, 4).tolist()], M["crin"])
        out.append(net(peint(o, C[u_]), 26))
    return out


CHENE = np.array([(0, .05), (.15, .24), (.25, .13), (.39, .43), (.50, .22), (.65, .50), (.77, .25), (.90, .33), (1, .09)])


def feuilles(L, seed=1, t="head", wave=0.0):
    """Feuilles de chene, un seul maillage : L = [(pied, direction, dessus, longueur, couleur)]."""
    g = np.random.default_rng(seed)
    V, F, C = [], [], []
    n = len(CHENE)
    for c, d, h, l, col in L:
        c, d = np.asarray(c, float), unit(d)
        h = np.asarray(h, float) + g.normal(0, .25, 3)
        h = unit(h - d * (h @ d))
        s = np.cross(d, h)
        cb, pl = g.uniform(-.28, .34), g.uniform(.10, .45)
        o0 = sum(len(q) for q in V)
        for face in (0, 1):
            X, K = [], []
            for i, (u, w) in enumerate(CHENE):
                m = c + d * u * l - h * (cb * u * u * l) + s * (.05 * l * math.sin(u * 5 + o0))
                for x in (-1, 0, 1):
                    X.append(m + s * x * w * l * .95 + h * (abs(x) * w * l * pl + (.16 if face == 0 else -.16)))
                    k = 1.0 if x else 1.45
                    K.append(np.asarray(col) * k * (1.0 if face == 0 else .62) * (.72 + .5 * u) * (1.12 if x > 0 else .86))
            V.append(np.array(X)), C.append(np.array(K))
            b = o0 + face * n * 3
            for i in range(n - 1):
                for x in (0, 1):
                    q = (b + i * 3 + x, b + i * 3 + x + 1, b + (i + 1) * 3 + x + 1, b + (i + 1) * 3 + x)
                    F.append(q if face else q[::-1])
    o = mesh("feuilles", np.concatenate(V), F, M["crin"])
    q = o.data.polygons[0]
    if np.array(q.normal) @ unit(np.cross(*(np.asarray(L[0][i], float) for i in (1, 1))) + np.asarray(L[0][2], float)) < 0:
        o.data.flip_normals()
    return tag(net(peint(o, np.concatenate(C)), 12), t, wave)


def couleur_feuille(g):
    r = g.random()
    return (ROUX if r < .42 else ORANGE if r < .70 else POURPRE if r < .88 else BLOND) * g.uniform(.80, 1.15)


# ------------------------------------------------------------------ Tete
def ramure(s):
    """Bois de cerf en vraies branches ; la gauche est cassee et reprise par la resine."""
    e = lambda x, y, z: E0 + (s * x, y, z)
    T, L = [], []
    g = np.random.default_rng(21 + s)
    k = 1.0 if s > 0 else .93
    C = spline([e(3.6, 3.0, 6.0), e(9.5, 3.0, 11.0), e(19.0, 4.0, 13.5), e(28.5, 5.0, 18.5 * k), e(33.5, 3.0, 26.0 * k), e(31.0, -1.0, 34.0 * k)], 40)
    T.append(racine(C[::3], [3.1, 2.7, 2.35, 2.0, 1.5, .25], ECORCE * 1.5, ECLAIR * .9, 20, 8, .16, 3 + s, .5))
    B_ = [(9, (3.5, -5.5, 5.5), (5.0, -8.5, 13.0), 1.55), (15, (1.0, -1.5, 8.0), (-2.5, -3.0, 16.5), 1.6), (21, (8.0, 0.0, 0.5), (15.5, -1.5, 5.0), 1.6), (27, (6.5, 1.0, 4.0), (11.0, -2.0, 10.5), 1.35), (30, (-5.0, 0, 4.5), (-7.5, -2.5, 9.5), 1.15), (13, (3.0, 6.0, 3.0), (6.0, 11.0, 7.5), 1.3)]
    bouts = []
    for i, d1, d2, r in B_:
        p = C[i]
        q1, q2 = p + A3(s * d1[0], d1[1], d1[2]), p + A3(s * d2[0], d2[1], d2[2])
        T.append(racine([p, q1, q2], [r, r * .72, .16], ECORCE * 1.5, ECLAIR, 9, 6, .16, 40 + i, .3))
        bouts += [(q1, q2 - q1, .35), (q2, q2 - q1, 1.0), ((q1 + q2) / 2, q2 - q1, .7)]
        a = (q1 + q2) / 2
        for _ in range(2):                                                         # brindilles
            v_ = unit(q2 - q1 + g.normal(0, 7, 3)) * g.uniform(4, 7)
            T.append(racine([a, a + v_], [r * .36, .10], ECORCE * 1.5, ECLAIR, 4, 4, .1, _))
            bouts.append((a + v_, v_, 1.0))
    bouts += [(C[-1], C[-1] - C[-4], 1.0), (C[35], C[36] - C[33], .8), (C[24], C[25] - C[22], .5)]
    for p, d, f in bouts:                                                          # bouquets : trois a cinq feuilles qui tombent un peu
        for _ in range(int(1.4 + 2.2 * f)):
            a = unit(unit(d) * .8 + g.normal(0, .75, 3) + (0, -.18, -.28))
            L.append((p + g.normal(0, .8, 3), a, unit(A3(0, -.75, .8) + g.normal(0, .4, 3)), g.uniform(7.6, 11.6) * (.75 + .25 * f), couleur_feuille(g)))
    if s < 0:                                                                      # cicatrice de resine, ficelle et offrandes
        for i, m_ in ((6, "garance"), (7, "garance"), (8, "lin"), (9, "garance")):
            d_ = C[i + 1] - C[i]
            T.append(net(tube([C[i] - d_ * .52, C[i] - d_ * .3, C[i] + d_ * .3, C[i] + d_ * .52], [2.3, 2.75, 2.75, 2.3], 12, M[m_]), 30))
    return T, L


def tete_chene():
    """Souche brisee pour crane, arcades lourdes, braises dans l'ombre des orbites ; a la place de la bouche, un noeud creux ou brule la seve."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v = Vol(E0 + (-15, -18, -25), E0 + (15, 17, 17), .28)
    w = v.new()
    w.add(limb([e(0, 3.0, -15), e(0, 2.0, -7), e(0, 2.4, 2), e(0, 3.2, 10.5)], [6.4, 7.7, 8.1, 6.6]))
    w.add(limb([e(0, -3.2, 5.5), e(0, -4.6, -2), e(0, -3.6, -10.5)], [4.6, 4.7, 4.2]), 3.0)                 # plan du visage
    w.add(mir(limb([e(.7, -9.2, 1.7), e(4.4, -8.8, 3.6), e(8.3, -4.6, 5.0), e(9.4, .5, 4.6)], [1.5, 2.1, 1.7, .8])), .9)       # arcades
    w.add(mir(limb([e(6.6, -5.4, -1.6), e(6.4, -5.8, -5.6), e(4.0, -7.0, -10.8)], [2.2, 2.4, 1.6])), 1.4)       # pommettes en racines
    w.add(limb([e(-3.4, -7.4, -10.5), e(-1.4, -9.2, -13.5), e(1.8, -9.0, -13.2), e(4.0, -7.0, -10.0)], [1.6, 2.2, 2.2, 1.5]), 1.0)       # racine en travers, sous le noeud
    w.sub(mir(ell(e(4.3, -8.4, .9), (2.9, 3.0, 1.55))), .6)                                                           # orbites
    an = math.radians(9)
    RN = np.array([[math.cos(an), 0, math.sin(an)], [0, 1, 0], [-math.sin(an), 0, math.cos(an)]])
    X_ = lambda x, z: ((x - .2) * math.cos(an) - (z + 5.2) * math.sin(an), (x - .2) * math.sin(an) + (z + 5.2) * math.cos(an))
    w.add(ell(e(.2, -8.2, -5.2), (4.1, 2.5, 5.7), RN), 1.0)                                                       # le noeud creux : une lanterne au milieu du visage
    w.sub(ell(e(.2, -10.4, -5.2), (2.05, 5.6, 3.5), RN), .5)
    for x, y, a in ((-4, 5, 4.0), (1.5, 7.5, 6.5), (4.8, 2.5, 3.2), (-1.5, -1.5, 5.2), (3.0, -2.5, 2.0), (-5.2, 0, 2.0)):          # sommet eclate en echardes
        w.add(limb([e(x, y, 7), e(x * 1.08, y + .4, 11 + a)], [2.7, .25]), .5)
    ec = Ecorce(e(0, 2, -20), e(0, 2.5, 14), 3.9, 11.0, .02, 4, .7)
    I, P = bande(v, w.D, 3)
    er, r, q = ec(P)
    doux = sstep(3.0, 1.4, np.hypot((np.abs(P[:, 0]) - 4.3) * .8, P[:, 2] - E0[2] - .9)) * (P[:, 1] < E0[1] - 4)        # orbites lisses
    doux = np.maximum(doux, sstep(1.4, .95, np.hypot((P[:, 0] - .2) / 3.9, (P[:, 2] - E0[2] + 5.2) / 5.3)) * (P[:, 1] < E0[1] - 4))
    w.D[I] = w.D[I] + (1.05 * (1 - sstep(0, .26, er)) - .7 * (r - .5) - .35 * q) * (1 - doux)
    a_, b_ = X_(P[:, 0], P[:, 2] - E0[2])
    rr = np.hypot(a_ / 2.35, b_ / 3.9) + .05 * np.sin(3 * np.arctan2(b_, a_) + 1)
    w.D[I] += .34 * np.sin(rr * 13) * sstep(.95, 1.12, rr) * sstep(1.95, 1.6, rr) * (P[:, 1] < E0[1] - 5)           # bourrelets autour du noeud
    o = v.mesh(w.D, M["crin"], 12500)
    tailler(o, 1.9, .65, 15, 3, lambda P: sstep(3.6, 2.2, np.hypot(np.abs(P[:, 0]) - 4.3, P[:, 2] - E0[2] - .9)) * (P[:, 1] < E0[1] - 4))
    teinte_ecorce(o, ec, 1.35, .25)
    P, C = getV(o) - E0, get_col(o, "peint")[:, :3].astype(float)
    av = P[:, 1] < -4
    C = melange(C, ECLAIR * 1.25, sstep(.4, 1.2, P[:, 2] - 2.4 + .0 * P[:, 0]) * sstep(6.4, 4.6, P[:, 2]) * av * (np.abs(P[:, 0]) < 9) * .55)   # arcades claires
    C = melange(C, FENTE, sstep(3.0, 2.2, np.hypot((np.abs(P[:, 0]) - 4.3) * .82, (P[:, 2] - .9) * 1.45)) * av)
    a_, b_ = X_(P[:, 0], P[:, 2])
    rr = np.hypot(a_ / 2.25, b_ / 3.8)
    C = melange(C, AUBIER * (.55 + .35 * np.sin(rr * 13)[:, None]), sstep(1.85, 1.45, rr) * sstep(.95, 1.1, rr) * av * .75)
    C = melange(C, A3(.80, .26, .030), sstep(1.22, .98, rr) * av)                                                    # la lueur lechee sur le bord
    C = melange(C, A3(.22, .045, .008), sstep(.86, .62, rr) * av)
    C = melange(C, AUBIER * .8, sstep(11.5, 14.5, P[:, 2]))                                                          # bois frais des echardes
    peint(o, C)
    T = [net(o, 19)]
    for s in (1, -1):
        n_ = unit(A3(s * .30, -.95, 0))
        for d_, r_, m_ in ((0, .92, "iris"), (.34, .46, "seve2")):                                                 # fentes de braise, plus hautes vers la tempe
            P = np.array([e(s * 2.0, -7.6, .10), e(s * 3.1, -8.0, .52), e(s * 4.4, -7.9, .98), e(s * 5.6, -7.1, 1.40), e(s * 6.7, -5.9, 1.85)]) + n_ * d_
            T.append(net(pointe(P, r_, .03, m_, 11, 7, (tuple(n_), .55), [.04, .80, 1.0, .62, .04]), 0))
        T.append(net(H.blob(e(s * 4.0, -8.42, .82), (.34, .30, .62), "noir", sub=1), 0))
    noeud_ = lambda y, L, x=0: np.array([e(.2 + x + q * math.sin(an), y, -5.2 + q * math.cos(an)) for q in L])
    T.append(net(tube(noeud_(-5.6, (-3.2, -1.7, 0, 1.6, 3.0)), [.3, 1.75, 2.0, 1.5, .3], 9, M["seve"]), 0))      # la seve au fond du noeud
    for x, z0, h, r_ in ((0, -2.5, 4.6, .74), (-.95, -2.4, 2.8, .50), (.95, -2.5, 3.3, .52)):                              # et sa flamme
        T.append(net(pointe(noeud_(-7.9, (z0, z0 + h * .35, z0 + h * .7, z0 + h), x), r_, .03, "seve2", 9, 6, None, [.5, 1, .55, .03]), 0))
    g = np.random.default_rng(9)
    for i in range(17):                                                            # barbe de racines, mousse et feuilles
        a = (i - 8) / 8
        p = E0 + (a * 7.0, -8.0 + 7.4 * abs(a) ** 1.6, -12.2 + 6.4 * abs(a) ** 1.7)
        l = (10.5 - 3.0 * abs(a)) * g.uniform(.62, 1.25)
        T.append(racine([p + (0, 1.5, 2.6), p + (a * 1.4, -1.6, -l * .28), p + (a * 2.6 + g.uniform(-1, 1), -3.6, -l * .66), p + (a * 4.2 + g.uniform(-1.4, 1.4), -4.4, -l)], [1.35, 1.35, .85, .07], RACINE * g.uniform(.8, 1.5), ECLAIR, 9, 5, .2, i))
    for s in (1, -1):                                                              # racines qui prennent le noeud en etau, du front a la gorge
        for i, (K, r_) in enumerate((([(5.2, -6.6, -1.6), (5.6, -8.6, -4.2), (4.9, -9.6, -8.4), (2.2, -9.8, -12.4)], 1.15), ([(8.0, -4.0, -1.6), (7.4, -6.8, -5.4), (5.6, -8.4, -10.0), (4.6, -9.2, -15.0)], 1.2))):
            T.append(racine([e(s * x + (.4 if s > 0 else 0), y, z) for x, y, z in K], [r_ * .4, r_, r_ * 1.05, r_ * .8, .06], RACINE * (1.35 - .3 * i), ECLAIR, 14, 6, .15, 120 + i))
    for i in range(12):
        a = (i - 5.5) / 6
        p = E0 + (a * 7.6, -8.2 + 7.6 * abs(a) ** 1.6, -12.8 + 6.6 * abs(a) ** 1.7)
        T.append(meche4([p, p + (a, -2.6, -2.5), p + (a * 1.3, -3.4, -6.5 - 3 * g.random())], 1.1, MOUSSE * g.uniform(.9, 1.5), MOUSSE2 * g.uniform(.8, 1.2), 6, (.7, 1, .8, .03), dehors=(a, -1, 0), ep=.45, vrille=g.uniform(-.5, .5)))
    L = []
    for s in (1, -1):
        t_, l_ = ramure(s)
        T += t_
        L += l_
    for i in range(16):                                                            # feuilles restees sur la souche et dans la barbe
        a = i * 2.4
        p = E0 + ((math.sin(a) * 6.8, 3 + math.cos(a) * 6.5, 9.0 + g.uniform(-1, 3)) if i < 11 else (g.uniform(-6, 6), -13.0, g.uniform(-22, -15)))
        L.append((p, unit(p - E0 - (0, 2, 4) + g.normal(0, 3, 3)), unit(A3(0, -.8, .6) + g.normal(0, .3, 3)), g.uniform(5.5, 8.5), couleur_feuille(g)))
    T = [tag(q, "head") for q in T] + [feuilles(L, 5, "head")]
    log("tete", len(L), "feuilles")
    return v, T


# ------------------------------------------------------------------ Petites choses qui vivent sur lui
def champignon(p, n, r, h, c=A3(.52, .235, .085), seed=0):
    p, n = np.asarray(p, float), unit(n)
    g = np.random.default_rng(seed)
    d = unit(n + g.normal(0, .22, 3))
    L = [racine([p - d * .8, p + d * h * .5 + g.normal(0, .12, 3) * h, p + d * h], [r * .34, r * .26, r * .30], A3(.62, .52, .36), None, 5, 6, .08, seed)]
    q = lathe([(0, r * .52), (r * .45, r * .44), (r * .82, r * .20), (r, -.08 * r), (r * .90, -.20 * r), (r * .30, -.02 * r), (0, 0)][::-1], 11, M["crin"], "chapeau")
    P = getV(q)
    k = np.hypot(P[:, 0], P[:, 1]) / r
    c_ = melange(np.tile(np.asarray(c), (len(P), 1)), BLOND * .8, sstep(.75, 1.0, k) * (P[:, 2] > -.1 * r) * .5)
    c_ = melange(c_, A3(.50, .40, .26), (P[:, 2] < r * .03) * 1.0 * (k < .95))
    peint(q, c_)
    u = unit(np.cross(d, (.3, 1, .2)))
    R = np.stack([u, np.cross(d, u), d], 1)
    setV(q, P @ R.T + p + d * h)
    return L + [net(q, 22)]


def etagere(p, n, r, c=A3(.44, .20, .085)):
    """Polypore : demi-lune plate plantee dans l'ecorce."""
    p, n = np.asarray(p, float), unit(np.asarray(n, float) * (1, 1, 0))
    s = np.cross((0, 0, 1), n)
    a = np.linspace(-1.75, 1.75, 13)
    V, C = [], []
    for z, k, col in ((.26, .55, c * .7), (.16, .85, c), (-.02, 1.0, BLOND * .9), (-.16, .92, A3(.55, .47, .34)), (-.50, .30, A3(.30, .22, .15))):
        V.append(p + (n * np.cos(a)[:, None] + s * np.sin(a)[:, None] * 1.1) * r * k + A3(0, 0, 1) * z * r - n * r * .25)
        C.append(np.tile(col, (13, 1)))
    F = [(i * 13 + j_, i * 13 + j_ + 1, (i + 1) * 13 + j_ + 1, (i + 1) * 13 + j_) for i in range(4) for j_ in range(12)] + [tuple(range(13))[::-1]]
    o = mesh("etagere", np.concatenate(V), F, M["crin"])
    bpy_normales(o)
    return net(peint(o, np.concatenate(C)), 24)


def nid(c, r=8.0):
    """Nid de brindilles, trois oeufs, un rouge-gorge qui veille."""
    c = np.asarray(c, float)
    g = np.random.default_rng(4)
    L = []
    for i in range(46):
        a, l = g.uniform(0, TAU), g.uniform(.45, .85)
        q = i / 46
        rr = r * (.72 + .24 * math.sin(q * PI) + g.uniform(-.07, .07))
        P = [c + (math.cos(a + x) * rr * (1 + .05 * k), math.sin(a + x) * rr * (1 + .05 * k), -2.6 + 5.0 * q + g.uniform(-.7, .7) + .7 * k) for k, x in enumerate((-l, 0, l))]
        L.append(racine(P, [.18, .46, .15], (RACINE if i % 3 else ECLAIR * 1.3) * g.uniform(.8, 1.5), None, 6, 4, .1, i))
    f = lathe([(0, -2.6), (r * .55, -2.4), (r * .80, -.2), (r * .84, 1.4), (r * .62, 1.0), (r * .42, -.6), (0, -1.0)], 14, M["crin"], "fond")
    peint(f, np.tile(ECORCE * .7, (len(f.data.vertices), 1)))
    setV(f, getV(f) + c)
    L.append(net(f, 20))
    for x, y in ((-2.0, .8), (1.3, 2.2), (.2, -1.9)):
        q = net(H.blob(tuple(c + (x, y, .7)), (1.35, 1.35, 1.75), "crin", sub=2), 0)
        L.append(peint(q, np.tile(A3(.42, .52, .50), (len(q.data.vertices), 1))))
    b = c + (r * .52, -r * .62, 4.0)                                                 # l'oiseau, pose sur le bord
    v = Vol(b - 7, b + 7, .24)
    w = v.new()
    w.add(ell(tuple(b + (0, .4, 1.0)), (2.3, 2.9, 2.5)))
    w.add(ell(tuple(b + (.2, -1.6, 3.6)), (1.75, 1.8, 1.7)), .8)
    w.add(limb([tuple(b + (.2, -3.0, 3.6)), tuple(b + (.25, -4.5, 3.4))], [.55, .08]), .2)
    w.add(limb([tuple(b + (0, 2.4, 1.2)), tuple(b + (-.1, 6.0, .3))], [1.15, .55], None, ((0, 0, 1), .45)), .8)
    q = v.mesh(w.D, M["crin"], 1000)
    P = getV(q) - b
    cc = np.tile(A3(.215, .150, .095), (len(P), 1))
    cc = melange(cc, ORANGE, sstep(-.2, -1.2, P[:, 1] + .35 * (P[:, 2] - 2)) * sstep(-1.2, .2, P[:, 2]))
    cc = melange(cc, A3(.62, .56, .44), sstep(.2, -1.0, P[:, 2]) * sstep(1.5, -.5, P[:, 1]))
    cc = melange(cc, A3(.03, .025, .03), sstep(-3.1, -3.4, P[:, 1]))
    L.append(net(peint(tailler(q, 1.0, .5, 18, 2), cc), 22))
    for s in (1, -1):
        L.append(net(H.blob(tuple(b + (.2 + s * 1.35, -2.5, 4.1)), (.34, .34, .36), "noir", sub=1), 0))
    return L


def mousse_(v, D, reg, faces, ep=1.5, seed=2):
    """Coussin de mousse sur le corps."""
    I, P = bande(v, D)
    g = sum(np.sin(P @ q + i) for i, q in enumerate(np.random.default_rng(seed).uniform(-1.25, 1.25, (6, 3)))) / 6
    S = np.full(v.n, 9., np.float32)
    S[I] = np.maximum(np.maximum(D[I] - ep - 1.7 * g, -(D[I] + .6)), reg(P) + 2.2 * g)
    o = v.mesh(S, M["crin"], faces)
    P, N = getV(o), getN(o)
    g = sum(np.sin(P @ q + i) for i, q in enumerate(np.random.default_rng(seed).uniform(-1.25, 1.25, (6, 3)))) / 6
    c = melange(np.tile(MOUSSE, (len(P), 1)), MOUSSE2, sstep(-.15, .45, g + .3 * N[:, 2]))
    return net(peint(o, melange(c, A3(.40, .36, .10), sstep(.35, .6, g) * .6)), 14)


# ------------------------------------------------------------------ Poing et bouclier
def poing(k):
    """Poing droit : souche noueuse cerclee de fer, quatre doigts en billots, jointures sciees. Modele a gauche puis retourne."""
    b, c = k.b, k.c
    d = unit(c - b)
    ext = unit(A3(.78, -.10, .55) - d * (A3(.78, -.10, .55) @ d))
    cot = np.cross(d, ext)
    F_ = lambda x, y, z: tuple(c + d * x + ext * y + cot * z)
    L = []
    v = Vol(c + d * 6 - 31, c + d * 6 + 31, .5)
    w = v.new()
    w.add(limb([F_(-3, .5, 0), F_(3, .8, 0), F_(9, .6, 0)], [10.6, 11.8, 11.0]))
    w.add(limb([F_(4, 2.5, -7.5), F_(4, 3.0, 7.5)], [8.8, 9.2]), 2.5)
    w.add(limb([F_(10.5, 2.0, -9.0), F_(10.5, 2.2, 9.4)], [7.8, 8.2]), 2.0)
    Z = [(12.4, 3.75), (4.5, 4.15), (-3.6, 3.95), (-11.0, 3.45)]
    for z, r in Z:                                                                 # doigts replies
        w.add(limb([F_(13.0, 5.4, z), F_(19.6, 2.0, z * 1.02), F_(19.2, -6.0, z), F_(11.0, -9.8, z * .95)], [r, r * 1.06, r * .96, r * .80]), .15)
    for z in (8.5, .5, -7.4):                                                      # l'entaille entre les doigts
        w.sub(limb([F_(11.5, 11.5, z), F_(18.0, 8.5, z), F_(24.5, 3.0, z), F_(24.0, -7.0, z)], [.5, 1.5, 1.7, .8]), .4)
    w.add(limb([F_(2.0, -1.5, 13.0), F_(11.0, -4.0, 16.6), F_(18.5, -9.6, 13.4), F_(22.6, -11.0, 5.0)], [5.0, 4.8, 4.2, 3.2]), .3)       # pouce
    ec = Ecorce(F_(-12, 0, 0), F_(24, 0, 0), 5.2, 10.5, .01, 7, .9)
    I, P = bande(v, w.D, 4)
    e, r, q = ec(P)
    X = (P - c) @ d
    k_ = sstep(16, 9, X) * .85 + .15
    w.D[I] += ((1.6 * (1 - sstep(0, .26, e)) - 1.2 * (r - .5) - .4 * q) * k_).astype(np.float32)
    o = v.mesh(np.maximum(w.D, np.broadcast_to(0, v.n)) * 0 + w.D, M["crin"], 12500)
    tailler(o, 2.9, .75, 14, 2)
    teinte_ecorce(o, ec, 1.10, .15)
    P, C = getV(o) - c, get_col(o, "peint")[:, :3].astype(float)
    x, y, z = P @ d, P @ ext, P @ cot
    C = melange(C, RACINE * 1.55, sstep(11.5, 16, x) * .80)                             # doigts : bois use, plus rouge et plus clair
    C = melange(C, AUBIER * .95, sstep(20.0, 23.6, x) * .8)
    zz = np.min(np.abs(z[:, None] - A3(8.5, .5, -7.4)[None]), 1)
    C = melange(C, FENTE, sstep(1.5, .4, zz) * sstep(12, 15, x) * (np.abs(z) < 13) * .9)
    peint(o, C)
    L.append((net(o, 17), "hand_l"))
    for i, (z, r) in enumerate(Z):                                                   # jointures sciees : on voit les cernes
        n = unit(d * .74 + ext * .70)
        p = A3(*F_(15.4, 7.0, z))
        q = racine([p - n * 3, p + n * 1.7], [r * 1.02, r * .95], ECORCE * 1.5, None, 4, 12, .03, i, angle=20)
        L.append((q, "hand_l"))
        L += [(q, "hand_l") for q in cernes(p + n * 1.72, n, lambda t, r=r, i=i: r * (.93 + .05 * math.sin(t * 3 + i)), 4, 16, bombe=.35, seed=i + 2, clair=1.15)]
    for z in (8.5, .5, -7.4):                                                         # seve entre les doigts
        L.append((net(tube(spline([F_(12.5, 10.6, z), F_(16.5, 7.6, z), F_(20.6, 3.2, z), F_(21.0, -2.5, z)], 9), [.1, .8, 1.0, .9, .1], 5, M["seve"]), 0), "hand_l"))
    for i in range(6):                                                              # racines qui montent de l'avant-bras sur le dos de la main
        a = (i - 2.5) * .42
        y0 = math.cos(a) * 11.8 + 1.0
        z0 = math.sin(a) * 13.0
        L.append((racine([F_(-16, y0 * .82, z0 * .72), F_(-7, y0 * 1.02, z0 * .90 + 1.0), F_(2, y0 * 1.05, z0), F_(9, y0 * .90, z0 * .95 + 1.2 * (-1) ** i)], [1.7, 2.0, 1.5, .2], RACINE * (1.1 + .3 * (i % 2)), None, 11, 6, .16, i + 60), "hand_l"))
    for t_, r_ in ((-6.0, 14.2), (-10.6, 13.6)):                                       # deux cercles de tonneau, rives
        a = np.linspace(0, TAU, 27)
        G = np.array([[A3(*F_(t_ + h, (math.cos(q) * r_ + .5) * f, math.sin(q) * r_ * 1.02 * f)) for q in a[:-1]] for h, f in ((-1.5, .985), (-.5, 1.0), (.5, 1.0), (1.5, .985))])
        L.append((coque(G, "fer", None, F_(t_, 0, 0), .9, .4, .1, .1, 0, 26, 3, True, (0, 0, 0, 0), angle=24), "lowerarm_l"))
        for q in a[:-1:4]:
            L.append((net(H.blob(F_(t_, math.cos(q) * (r_ + 1.0) + .5, math.sin(q) * (r_ + 1.0) * 1.02), (.85, .85, .85), "laiton", sub=1), 24), "lowerarm_l"))
    return L


def souche(k):
    """Bouclier : tranche d'un frere abattu ; la hache du bucheron y est restee."""
    b, c = k.b, k.c
    d = unit(c - b)
    ext = unit(A3(.80, -.30, .46) - d * (A3(.80, -.30, .46) @ d))
    m = b + (c - b) * .56 + ext * 13.0
    X_, Z_ = np.cross(-ext, -d), -d                                                 # local : x, y = -ext, z = vers le coude
    R3 = np.stack([X_, -ext, Z_], 1)
    ici = lambda q: setV(q, getV(q) @ R3.T + m)
    Rf = lambda t: 24.5 * (1 + .055 * np.sin(3 * t + .6) + .035 * np.sin(7 * t + 2) + .06 * np.cos(2 * t))
    L = []
    v = Vol((-30, -8, -30), (30, 9, 30), .55)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1)
    th, rr = np.arctan2(P[..., 2], P[..., 0]), np.hypot(P[..., 0], P[..., 2])
    D = np.maximum(rr - Rf(th), np.abs(P[..., 1]) - 4.6).astype(np.float32)
    D = np.maximum(D, -(np.maximum(np.abs(np.angle(np.exp(1j * (th - 2.2)))) * rr - .16 * (rr - 8), 9 - rr))).astype(np.float32)      # grande fente
    I, Q = bande(v, D, 4)
    t_, r_ = np.arctan2(Q[:, 2], Q[:, 0]), np.hypot(Q[:, 0], Q[:, 2])
    e, h, _ = cellules(np.stack([np.cos(t_) * 24 / 6.0 + 40, np.sin(t_) * 24 / 6.0 + 40, Q[:, 1] / 9.0 + 7], 1))
    bord = sstep(19.5, 22, r_)
    D[I] += ((2.0 * (1 - sstep(0, .26, e)) - 1.8 * (h - .5)) * bord).astype(np.float32)
    D = np.maximum(D, -(np.maximum(P[..., 1] + 1.6, rr - 21.0 + 1.0 * np.sin(th * 9)))).astype(np.float32)       # creux de la face sciee (devant = -y)
    o = v.mesh(D, M["crin"], 7600)
    tailler(o, 2.8, .75, 14, 3)
    P, N = getV(o), getN(o)
    t_, r_ = np.arctan2(P[:, 2], P[:, 0]), np.hypot(P[:, 0], P[:, 2])
    e, h, _ = cellules(np.stack([np.cos(t_) * 24 / 6.0 + 40, np.sin(t_) * 24 / 6.0 + 40, P[:, 1] / 9.0 + 7], 1))
    cc = melange(ECORCE * (.75 + .8 * h)[:, None], ECLAIR, sstep(.2, .6, e) * .55)
    cc = melange(cc, FENTE, sstep(.16, .03, e))
    cc = melange(cc, RACINE * 1.2, (r_ < 20.5) * 1.0)
    L.append(net(peint(o, cc), 17))
    L += cernes((0, -2.6, 0), (0, -1, 0), lambda t: float(min(21.9, Rf(-t) - 2.0)), 8, 46, (0, 0, 1), 1.0, 6, [(-2.2 % TAU, .72), (.5, .30), (4.4, .22)], 1.25, .55)
    f = lambda r, a: (math.cos(a) * r, -3.9 + r * .035, math.sin(a) * r)
    L.append(net(tube(spline([f(8.5, 2.2), f(12.5, 2.24), f(16.5, 2.16), f(20.5, 2.21)], 9), [.1, .9, 1.1, 1.3, .3], 5, M["seve"]), 0))
    # Cercle de fer brise et clous
    a = np.linspace(-1.35, 1.55, 24)
    for y0 in (0.6,):
        G = np.array([[(math.cos(t) * (Rf(t) + 1.0), y0 + h, math.sin(t) * (Rf(t) + 1.0)) for t in a] for h in (-1.7, -.6, .6, 1.7)])
        L.append(coque(G, "fer", None, (0, 0, 0), .9, .4, .1, .1, 0, 26, 3, False, (0, 0, 0, 0), angle=24))
        for t in a[1::4]:
            L.append(net(H.blob((math.cos(t) * (Rf(t) + 2.0), y0, math.sin(t) * (Rf(t) + 2.0)), (.95,) * 3, "laiton", sub=1), 24))
    # La hache : fer mange de rouille, manche casse
    import armes
    q = armes.tranche([(0, 0, 0), (0, 4.5, .4), (0, 9.5, 0)], [(0, 2.6), (.5, 3.2), (1, 6.6)], [(0, 2.6), (.5, 3.4), (1, 7.4)], [(0, 1.9), (.6, 1.2), (1, .15)], [(-1, .75, "fer"), (-.4, 1, "fer"), (.4, 1, "fer"), (1, .75, None)], 12, angle=16)
    q += armes.tranche([(0, 8.2, 0), (0, 10.6, 0)], [(0, 5.7), (1, 7.2)], [(0, 6.4), (1, 8.1)], [(0, .55), (1, .05)], [(-1, .8, "tranchant"), (0, 1, "tranchant"), (1, .8, None)], 5, angle=16)
    q.append(poutre([(0, -2.2, 0), (0, 1.6, 0)], [2.2, 2.4], [3.3, 3.3], "fer", (0, 0, 1), 4, 10, 3, 20))
    q.append(racine([(0, -.3, -4.5), (0, -.5, 3), (.4, -1.4, 9.0), (0, -2.0, 14.5)], [1.25, 1.35, 1.4, 1.1], A3(.36, .21, .10), AUBIER, 8, 8, .06, 3))
    for i in range(4):
        q.append(racine([(0, -2.0, 13.8), (.6 * math.cos(i * 1.6), -2.2 + .6 * math.sin(i * 1.6), 17.5 + i % 3)], [.55, .05], AUBIER, None, 3, 4, .1, i))
    for x in q:                                                                     # plantee de biais dans la face
        P = getV(x) * 1.12
        P = P @ np.array([[1, 0, 0], [0, -1, 0], [0, 0, 1.0]])
        x.data.flip_normals()
        an, bn = math.radians(24), math.radians(-34)
        Rz = np.array([[math.cos(an), -math.sin(an), 0], [math.sin(an), math.cos(an), 0], [0, 0, 1]])
        Ry = np.array([[math.cos(bn), 0, math.sin(bn)], [0, 1, 0], [-math.sin(bn), 0, math.cos(bn)]])
        P = (P * (1, -1, 1)) @ Rz.T @ Ry.T
        setV(x, P * (1, 1, 1) + (7.0, -10.6, 7.5))
        x.data.flip_normals()
        L.append(x)
    for q in L:
        ici(q)
    # Racines du bras qui agrippent la souche
    for i, a in enumerate((.2, 1.25, 2.9, 3.9, 5.2)):
        p0 = b + (c - b) * (.50 + .10 * math.sin(a)) + ext * 5
        g_ = lambda r, y: m + X_ * math.cos(a) * r + Z_ * math.sin(a) * r - ext * y
        L.append(racine([p0, g_(13, 6.4), g_(23, 5.8), g_(27.0, 1.0), g_(24.0, -5.4), g_(18.5, -5.6)], [3.0, 2.6, 2.2, 1.9, 1.3, .12], RACINE * (1.0 + .2 * (i % 2)), ECLAIR, 14, 6, .15, 80 + i))
    return [tag(q, "lowerarm_l") for q in L]


# ------------------------------------------------------------------ Le champion
def champion26():
    reset()
    rig("Manny")
    mats3(seve=((1.0, .25, .018), dict(glow=1)), seve2=((1.0, .42, .055), dict(glow=1)), iris=((1.0, .34, .025), dict(glow=1)), eclat=((1.0, .95, .80), dict(glow=1)), laiton=((.300, .165, .050), dict(rough=.36, metal=1.0, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.9)),
          lin=((.420, .350, .250), dict(soie=1)), garance=((.420, .070, .022), dict(soie=1)))
    import armes
    armes.matieres()
    mk("fer", (.085, .062, .056), .52, .85, lo=.45, hi=2.4, edge=2.1, scale=.06, ao=5, bump=.12, cavity=.9, genre=None)
    M["fer"].diffuse_color = (.17, .12, .11, 1)
    bd.PLANS.clear()
    o = []
    k = Chair(o, "homme", {"pelvis": 1.10, "spine": 1.20, "chest": 1.36, "neck": 1.55, "clav": 1.40, "upper": 1.55, "fore": 1.50, "mi": 1.50, "hand": 1.30, "thigh": 1.32, "shin": 1.40, "foot": 1.25, "toes": 1.25}, poing=False)
    v, T = tete_chene()
    d1 = unit(k.b - k.a)
    # --- Tronc : racines a la taille, plastron d'ecorce fendu
    tv = Vol((-46, -34, 76), (46, 32, 168), .6)
    D = niveau(k.P, k.F, tv.lo, tv.n, tv.h, 12)
    D = smax(D, -tv.full(mir(limb([k.a + d1 * 9, k.b, k.c], [12.5] * 3, 3))), 1.0).astype(np.float32)
    w = tv.new()
    w.D = D
    w.add(limb([(0, 4, 143), (0, 2, 154), (0, 0, 162)], [14.5, 11.5, 9.0]), 5)
    w.add(limb([(-20, 4, 147), (0, 7, 150), (20, 4, 147)], [8.5, 10.5, 8.5]), 5)                                      # trapezes en racines maitresses
    D = w.D
    fente_ = lambda z: 4.6 + 1.7 * np.sin(z * .33) + .8 * np.sin(z * .9 + 1) - .16 * (z - 130)
    lf = lambda z: 1.6 * np.clip(1 - ((z - 131) / 15.5) ** 2, 0, 1) ** .5
    ec = Ecorce((0, 0, 80), (0, 0, 160), 4.3, 36.0, .010, 2, 2.4)
    reg = lambda P, r: np.maximum(np.maximum(111.5 + 11 * (r - .5) + 5 * np.cos(np.arctan2(P[:, 0], -P[:, 1])) - P[:, 2], P[:, 2] - 154.5 - 7 * (r - .5)), np.where(P[:, 1] < -2, lf(P[:, 2]) - np.abs(P[:, 0] - fente_(P[:, 2])), -9))
    o.append(tag(coquille(tv, D, ec, 2.3, reg, 19500, 2.9, 1.3, 1.4, 1.0, .35, 2.8, 2), "auto"))
    reg2 = lambda P, r: np.maximum(np.maximum(P[:, 2] - 97.5 - 6 * (r - .5) - 3.0 * np.abs(np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 1.5)), 82 - P[:, 2]), -9)
    o.append(tag(coquille(tv, D, ec, 2.0, reg2, 6500, 2.0, 1.4, 1.4, .92, .2, 3.4, 5), "auto"))
    tr = Tresse((0, -1, 80), (0, -1, 160), 13, .10, 1)
    o.append(tag(tresse(tv, D, tr, lambda P: np.maximum(P[:, 2] - 121, 92 - P[:, 2]), 9000, 1.9, 1.0), "auto"))
    z_ = np.linspace(117.5, 144.5, 13)                                                # seve dans la grande fente
    P = tv.onto(D, [(fente_(z), 0, z) for z in z_], (0, -1, 0), .1)
    o.append(tag(net(tube(P, [.1, .5, .8, 1.0, 1.2, 1.1, 1.3, 1.1, 1.0, .9, .7, .4, .1], 6, M["seve"]), 0), "chest"))
    # Racines maitresses : de la hanche a l'epaule, devant et derriere
    for i, (K, r_) in enumerate((([(-13, 95), (-14.5, 107), (-9, 119), (-12, 133), (-18, 146)], 2.4), ([(-9, 94), (-10, 106), (-4, 117), (-6.5, 128)], 1.7), ([(14, 95), (13, 106), (15, 117), (13.5, 127)], 2.0))):
        P = tv.onto(D, [(x, 0, z) for x, z in K], (0, -1, 0), 1.6 if i else 2.2)
        o.append(tag(racine(P, [r_ * .7, r_, r_ * .95, r_ * .8, .15], RACINE * 1.25, None, 16, 7, .14, 10 + i), "auto"))
    for i, (K, r_) in enumerate((([(12, 93), (9, 107), (13, 121), (6, 137), (12, 150)], 2.6), ([(-12, 94), (-10, 110), (-14, 126), (-7, 142)], 2.2))):
        P = tv.onto(D, [(x, 0, z) for x, z in K], (0, 1, 0), 2.0)
        o.append(tag(racine(P, [r_ * .7, r_, r_ * .95, r_ * .8, .15], RACINE * 1.2, None, 16, 7, .14, 20 + i, .4), "auto"))
    # --- Bras
    bv = Vol((6, -42, 78), (70, 22, 162), .55)
    A = niveau(k.P, k.F, bv.lo, bv.n, bv.h, 12)
    A = smax(A, bv.full(limb([k.a - d1 * 3, k.b, k.c, k.c + unit(k.c - k.b) * 24], [15, 13, 12, 14], 4)), .6).astype(np.float32)
    w = bv.new()
    w.D = A
    w.add(ell(tuple(k.a + A3(2.5, 0, 1.5)), (12.0, 12.5, 11.5)), 4)
    d2 = unit(k.c - k.b)
    lon = lambda P, a, d: (np.asarray(P, float) - a) @ d
    trb = Tresse(k.b - d1 * 10, k.b + d1 * 10, 9, .16, 2)
    k.membre(tresse(bv, w.D, trb, lambda P: np.maximum(np.linalg.norm(P - k.b, axis=1) - 15.5, -9), 3800, 1.5), "auto")
    ec1 = Ecorce(k.a - d1 * 12, k.b, 6.0, 15.0, .02, 3, 1.4)
    k.membre(coquille(bv, w.D, ec1, 2.2, lambda P, r: np.maximum(np.maximum(3.0 * (r - .5) - 9.0 - lon(P, k.a, d1), lon(P, k.a, d1) - 21.5 - 6 * (r - .5)), -(np.abs(P[:, 0]) - 12.5)), 8000, 2.1, 1.8, 1.4, 1.0, .25, 3.0, 4), "auto")
    ec2 = Ecorce(k.b, k.c, 5.4, 14.0, .015, 5, 1.2)
    k.membre(coquille(bv, w.D, ec2, 2.0, lambda P, r: np.maximum(6.5 + 5 * (r - .5) - lon(P, k.b, d2), lon(P, k.b, d2) - 27.0 - 2 * (r - .5)), 7600, 1.9, 1.5, 1.4, 1.0, .2, 2.8, 6), "lowerarm_l", "l")
    g_ = bv.new()                                                                   # avant-bras droit : il s'elargit jusqu'au poing
    g_.D = w.D.copy()
    g_.add(limb([k.b + d2 * 1, k.b + d2 * 11, k.b + d2 * 27], [9.0, 11.6, 12.6]), 3)
    k.membre(coquille(bv, g_.D, ec2, 2.0, lambda P, r: np.maximum(4.0 + 5 * (r - .5) - lon(P, k.b, d2), lon(P, k.b, d2) - 27.0), 9500, 2.1, 1.7, 1.4, 1.0, .3, 3.0, 8), "lowerarm_l", "r")
    for q, t in poing(k):
        k.membre(q, t, "r")
    q = k.peau(MAIN, lambda p: p[:, 0] > 0, "crin", nom="main")                         # main gauche : doigts de bois
    apply_mod(q, "DECIMATE", ratio=.5)
    tailler(q, 2.0, .8, 15, 5)
    ecm = Ecorce(k.c - d2 * 6, k.c + d2 * 20, 3.0, 8.0, 0, 9, .4)
    P = getV(q)
    e_, r_, _ = ecm(P)
    peint(q, melange(melange(RACINE * (.75 + .6 * r_)[:, None], AUBIER * .7, sstep(.25, .6, e_) * .5), FENTE, sstep(.12, .02, e_)))
    o.append(tag(net(q, 20), "hand_l"))
    o += souche(k)
    # --- Epaules : mousse, champignons, nid
    S = k.a + A3(0, 0, 0)
    gz = lambda P: np.maximum(147.5 + .012 * (np.abs(P[:, 0]) - 20) ** 2 - P[:, 2], 11 - np.abs(P[:, 0]))
    w2 = bv.new()
    w2.D = w.D - 2.0
    k.membre(mousse_(bv, w2.D, lambda P: np.maximum(150.0 - P[:, 2] + .35 * np.abs(P[:, 0] - 23), 14.5 - np.abs(P[:, 0])), 3600, 1.3, 3), "pad_l")
    g = np.random.default_rng(6)
    for s, t in ((1, "pad_l"), (-1, "pad_r")):
        for i in range(27):                                                         # la mousse pend en barbes
            a = -1.9 + i * .147 + g.uniform(-.05, .05)
            p = S + A3(7.0 + 6.8 * math.cos(a) * 1.0, 11.8 * math.sin(a), 6.5 - 1.2 * abs(math.sin(a)))
            p = p * (s, 1, 1)
            n_ = A3(math.cos(a) * s, math.sin(a), 0)
            l = g.uniform(3.5, 9) + 5 * (g.random() < .3)
            o.append(tag(meche4([p - n_ * 1.5 + (0, 0, 2.5), p + n_ * 1.6, p + n_ * 2.0 + (0, 0, -l * .5), p + n_ * 1.6 + (g.uniform(-1, 1), 0, -l)], .85 * g.uniform(.7, 1.4), MOUSSE * g.uniform(.9, 1.6), MOUSSE2 * g.uniform(.7, 1.2), 5, (.7, 1, .8, .5, .03), dehors=n_, ep=.4, vrille=g.uniform(-.4, .4)), t))
    for i, (x, y, z, r, h) in enumerate(((23, -7.0, 154.5, 4.2, 5.5), (28.5, -4.5, 152.5, 3.1, 4.5), (19.5, -8.5, 153.5, 2.4, 3.4), (26.0, -10.0, 151.0, 2.0, 3.0), (30.0, 1.5, 151.5, 2.4, 4.0))):
        o += [tag(q, "pad_l") for q in champignon((x, y, z - 1.5), (.25, -.35, 1), r, h, seed=i)]
    for q in nid((-22.5, .5, 157.0), 8.0):
        o.append(tag(q, "pad_r"))
    for x, y, z, r in ((-7, 0, 139, 5.6), (-10.5, 0, 132.5, 4.4), (-6.5, 0, 126.5, 3.4)):              # polypores dans le dos
        p = tv.onto(D, [(x, 0, z)], (0, 1, 0), 2.0)[0]
        o.append(tag(etagere(p, (x * .04, 1, 0), r), "chest"))
    # Branches rompues et rejets dans le dos
    Lf = []
    for i, (x, z, dx, l, r) in enumerate(((9, 146, .5, 17, 2.3), (-15, 145, -.7, 13, 1.9), (3, 134, .15, 9, 1.7), (15, 133, .7, 8, 1.5))):
        p = tv.onto(D, [(x, 0, z)], (0, 1, 0), 0)[0]
        d_ = unit(A3(dx, .75, .75))
        q = p + d_ * l
        o.append(tag(racine([p - d_ * 2, p + d_ * l * .5 + (0, .8, 0), q], [r * 1.3, r, r * .72], ECORCE * 1.4, None, 8, 8, .12, 30 + i, .5), "chest"))
        o += [tag(x_, "chest") for x_ in cernes(q + d_ * .1, d_, r * .74, 2, 9, seed=i, bombe=.25)]
        if i < 2:
            for _ in range(7):
                c_ = p + d_ * l * g.uniform(.45, .95)
                Lf.append((c_, unit(d_ + g.normal(0, .8, 3)), unit(A3(0, .5, .9) + g.normal(0, .3, 3)), g.uniform(6, 9), couleur_feuille(g)))
    o += [feuilles(Lf[:7], 8, "chest"), feuilles(Lf[7:], 9, "chest")]
    # --- Ceinture : corde a voeux, rubans, clochettes, rideau de racines
    TH = np.linspace(-PI, PI, 60, endpoint=False)
    for z0, dz, r_ in ((99.5, 1.6, 1.9), (103.5, -2.0, 1.4)):
        R_ = enroule(tv, D, (0, -1, 80), (0, -1, 120), TH[None], (z0 + dz * np.sin(TH + .8) - 80)[None] / 40, 2.6, 40, 1, True)[0]
        o += [tag(q, "pelvis") for q in corde(np.concatenate([R_, R_[:1]]), r_, "corde", n=84, brins=3)]
    for i, (th, l, m_, w_) in enumerate(((-.62, 30, "garance", 2.7), (-.36, 21, "lin", 2.2), (.55, 25, "garance", 2.4), (.86, 33, "lin", 2.6), (1.9, 26, "garance", 2.4), (-1.75, 24, "lin", 2.2), (2.9, 30, "garance", 2.6))):
        p = enroule(tv, D, (0, -1, 80), (0, -1, 120), np.array([[th]]), np.array([[(99.5 - 80) / 40]]), 4.8, 40, 0)[0, 0]
        n_ = A3(math.sin(th), -math.cos(th), 0)
        s_ = A3(math.cos(th), math.sin(th), 0)
        o.append(ruban([p + (0, 0, 2.2), p + n_ * 1.2 + (0, 0, -l * .25), p + n_ * 3.6 + s_ * 1.4 * (-1) ** i + (0, 0, -l * .62), p + n_ * 5.4 + s_ * 1.0 + (0, 0, -l)], w_, m_, None, tuple(s_), "skirt", .35, .35, .3, 22, [.55, 1, .95, 1.05], vrille=[0, .3 * (-1) ** i, -.2, .25]))
        o.append(tag(net(H.blob(tuple(p + n_ * .4), (1.7, 1.7, 1.5), m_, sub=2), 18), "pelvis"))
    for th, z in ((.10, 91.5), (.27, 88.0), (-1.1, 90)):                                 # grelots ternis
        p = enroule(tv, D, (0, -1, 80), (0, -1, 120), np.array([[th]]), np.array([[(97 - 80) / 40]]), 5.0, 40, 0)[0, 0]
        q = lathe([(0, 2.6), (1.0, 2.4), (1.7, .8), (2.4, -1.6), (2.7, -2.3), (2.2, -2.2), (0, -1.6)], 10, M["laiton"], "cloche")
        o.append(tag(place(net(q, 24), (p[0], p[1], z)), "skirt", .12))
        o.append(tag(net(tube([(p[0], p[1], z + 2.4), (p[0], p[1] + .6, 99.0)], .32, 5, M["corde"]), 20), "skirt", .06))
    for i in range(22):                                                              # rideau de racines et de lierre
        th = -PI + TAU * (i + .5) / 22 + g.uniform(-.08, .08)
        if .05 < abs(th) < .28:
            continue
        p = enroule(tv, D, (0, -1, 80), (0, -1, 120), np.array([[th]]), np.array([[(96.0 - 80) / 40]]), .5, 40, 0)[0, 0]
        n_, s_ = A3(math.sin(th), -math.cos(th), 0), A3(math.cos(th), math.sin(th), 0)
        l = g.uniform(17, 33)
        o.append(tag(racine([p, p + n_ * 1.6 + (0, 0, -l * .3), p + n_ * 2.6 + s_ * g.uniform(-2, 2) + (0, 0, -l * .66), p + n_ * 2.2 + s_ * g.uniform(-3, 3) + (0, 0, -l)], [2.1, 1.9, 1.2, .1], RACINE * g.uniform(.7, 1.3), ECLAIR * .9, 9, 6, .18, 90 + i), "skirt", lambda P: .22 * np.clip((96 - P[:, 2]) / 32, 0, 1)))
    # --- Jambes : deux troncs
    lv = Vol((-3, -30, -1), (36, 22, 102), .5)
    J_ = niveau(k.P, k.F, lv.lo, lv.n, lv.h, 10)
    w = lv.new()
    w.D = J_
    w.add(limb([k.p + (0, .5, 20), k.p + (0, 0, 8), k.p + (.4, -1.5, 1)], [8.0, 9.2, 11.0]), 4)                    # pied evase comme une souche
    w.D = smax(w.D, np.broadcast_to(.2 - lv.Z, lv.n).astype(np.float32), .3)
    d3, d4 = unit(k.g - k.h), unit(k.p - k.g)
    trg = Tresse(k.g + (0, 0, 20), k.g - (0, 0, 20), 9, .14, 4)
    k.membre(tresse(lv, w.D, trg, lambda P: np.maximum(np.abs(P[:, 2] - k.g[2] - 2) - 15.5, .4 - P[:, 0]), 4600, 1.5), "auto")
    ec3 = Ecorce(k.h, k.g, 6.4, 17.0, .012, 6, 1.6)
    k.membre(coquille(lv, w.D, ec3, 1.9, lambda P, r: np.maximum(np.maximum(k.g[2] + 13 + 8 * (r - .5) - P[:, 2], P[:, 2] - 93), 1.2 - P[:, 0]), 7000, 2.0, 1.5, 1.4, .95, .1, 3.2, 7), "auto")
    ec4 = Ecorce(k.g, k.p, 5.8, 17.0, .012, 8, 1.5)
    k.membre(coquille(lv, w.D, ec4, 2.0, lambda P, r: np.maximum(P[:, 2] - k.g[2] + 5.5 - 7 * (r - .5) - 4 * (P[:, 1] < -4), 5.0 + 3 * (r - .5) - P[:, 2]), 9500, 2.1, 1.7, 1.4, 1.0, .25, 3.2, 9), "calf_l")
    fo = v_ = lv.new()
    v_.D = np.maximum(w.D, np.broadcast_to(lv.Z - 9.5, lv.n)).astype(np.float32)
    k.membre(tresse(lv, v_.D, Tresse(k.p + (0, 0, 12), k.p - (0, 0, 8), 11, .2, 5), lambda P: P[:, 2] - 9, 1500, 1.3), "foot_l")
    for i, (a, l, r_) in enumerate(((-1.95, 20, 3.4), (-1.50, 23, 3.8), (-1.02, 21, 3.4), (-.35, 15, 2.9), (.6, 13, 2.8), (1.6, 14, 3.0), (2.6, 13, 2.7), (3.45, 14, 2.8))):       # racines-orteils
        c_ = k.p + (.6, -2.0, 0)
        e_ = A3(math.cos(a), math.sin(a), 0)
        k.membre(racine([c_ + e_ * 6 + (0, 0, 7.5), c_ + e_ * (l * .62) + (0, 0, 4.4), c_ + e_ * l * .88 + (.6, 0, 2.2), c_ + e_ * l * 1.08 + (0, 0, .7)], [r_ * 1.15, r_, r_ * .72, .25], ECORCE * (1.1 + .3 * (i % 2)), RACINE, 11, 8, .09, 50 + i, .15, 34), "foot_l")
    for s, L_ in ((1, ((17.5, -13.5, 26, 3.6), (19.0, -11.5, 20.5, 2.8))), (-1, ((16.5, -13.0, 63, 3.0),))):              # polypores aux jambes
        for x, y, z, r in L_:
            q = etagere((x, y + 1.5, z), (.45, -1, 0), r)
            if s < 0:
                setV(q, getV(q) * (-1, 1, 1))
                q.data.flip_normals()
            o.append(tag(q, ("calf_l" if s > 0 else "thigh_r")))
    # Fleches oubliees : on lui a deja tire dessus
    for i, (x, y, z, d_) in enumerate(((-9.5, -20, 139.5, (-.45, -.85, .25)), (11.5, 19, 128, (.35, .90, .30)))):
        d_ = unit(d_)
        p = tv.onto(D, [(x, 0, z)], (0, 1 if y > 0 else -1, 0), 0)[0]
        o.append(tag(net(tube([p, p + d_ * 17], .42, 6, M["bois"]), 25), "chest"))
        for q in range(3):
            a = q * TAU / 3
            u_ = unit(np.cross(d_, (.2, .1, 1)))
            n_ = u_ * math.cos(a) + np.cross(d_, u_) * math.sin(a)
            o.append(petale(p + d_ * 11.0, d_, n_, 6.5, 1.1, "lin" if q else "garance", None, .05, .12, 0, 5, 5, t="chest"))
    log("corps")
    return o, T


if __name__ == "__main__":
    principal(globals())
