"""Monstres et petites betes des nouvelles cartes (SM_C_...).  Avant = +X, gauche = +Y, pieds a z=0, centimetres du jeu.

Croquis (quelques secondes) : pool.ps1 'monstres_val:k_gardeau'   -> Saved/Art/preview/K_SM_C_Gardeau.png
Version peinte, exportee :    pool.ps1 'monstres_val:gardeau'     -> SM_C_Gardeau.mesh, T_C_Gardeau_*.png, V_SM_C_Gardeau.png
Squelettes et mouvements : Art/betes_val.py
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import compagnons as CP
from compagnons import *
from betes_val import ETIQ


# ------------------------------------------------------------------ Outils
def eti(o, nom):
    """Etiquette de partie, lue par betes_val.py. nom : texte, ou f(P) -> tableau de textes."""
    P = getV(o)
    A = np.zeros((len(P), 4), np.float32)
    A[:, 0], A[:, 3] = .5, 1
    if callable(nom):
        L = nom(P)
        A[:, 1] = [ETIQ.index(q) / 64 for q in L]
    else:
        A[:, 1] = ETIQ.index(nom) / 64
    if "tt" in o.data.color_attributes:                        # place le long de la tige : 0 a la racine, 1 au bout
        A[:, 3] = get_col(o, "tt")[:, 0]
    set_col(o, "anim", A)
    return o


def relief(o, amp, ech, seed=0, oct=4, crete=0.0, ech2=None, ou=None, etire=(1, 1, 1)):
    """Bosses et sillons sculptes dans la peau."""
    P, N = getV(o), getN(o)
    Q = P * np.asarray(etire, np.float32)
    d = amp * fbm(Q / ech + seed * 3.1, oct, seed)
    if crete:
        d = d - crete * np.clip(fbm(Q / (ech2 or ech * .8) + 9 + seed, 3, seed + 5, ridged=True) - .56, 0, 1) * 3
    if ou is not None:
        d = d * ou(P)
    setV(o, P + N * d[:, None])
    return o


def seme(o, R, seed=1, ou=None, serre=.92, n=9000):
    """Semis serre de points de tailles variees : R = [(rayon min, rayon max, combien au plus)], des grands aux petits."""
    P, N = surface(o, n, seed, ou)
    g = np.random.default_rng(seed)
    C, r = np.zeros((0, 3)), np.zeros(0)
    K = []
    for a, b, m in R:
        k = 0
        for i in g.permutation(len(P)):
            if k >= m:
                break
            q = g.uniform(a, b)
            if len(C) and (((C - P[i]) ** 2).sum(1) < ((r + q) * serre) ** 2).any():
                continue
            C, r = np.vstack([C, P[i]]), np.append(r, q)
            K.append(i)
            k += 1
    K = np.array(K, int)
    return P[K], N[K], r


def galets(P, N, R, C, mat="peint_pierre", seed=1, haut=.62, creux=.40, seg=9, mousse=None, axe=None):
    """Pierres roulees serties dans la vase : calottes irregulieres, toutes dans un seul maillage."""
    g = np.random.default_rng(seed)
    V, F, K = [], [], []
    A = np.arange(seg) * TAU / seg
    prof = ((-creux, .84), (.10, 1.0), (.62, .86), (.93, .50))
    for p, n, r, c in zip(np.asarray(P, float), unit(N), R, C):
        u = unit(np.cross(n, g.normal(size=3)) if axe is None else np.cross(np.cross(n, axe), n) + g.normal(0, .25, 3))
        u = unit(u - n * (u @ n))
        w = np.cross(n, u)
        e = g.uniform(1.0, 1.32)
        ph = g.uniform(0, TAU, 3)
        f = 1 + .10 * np.cos(2 * A + ph[0]) + .07 * np.cos(3 * A + ph[1]) + g.normal(0, .025, seg)
        dx, dy = g.normal(0, .16, 2)
        h = r * haut * g.uniform(.75, 1.25)
        o0 = len(V)
        for z, k in prof:
            q = p + n * (h * z if z > 0 else r * z) + (u[None] * (np.cos(A) * e * f)[:, None] + w[None] * (np.sin(A) * f / e ** .5)[:, None]) * r * k + (u * dx + w * dy) * r * max(z, 0) * .5
            V += list(q)
            K += [c * (.62 if z < 0 else .92 if z < .3 else 1.06)] * seg
        V.append(p + n * h + (u * dx + w * dy) * r * .5)
        K.append(c * 1.12)
        for i in range(3):
            F += [(o0 + i * seg + k, o0 + i * seg + (k + 1) % seg, o0 + (i + 1) * seg + (k + 1) % seg, o0 + (i + 1) * seg + k) for k in range(seg)]
        F += [(o0 + 3 * seg + k, o0 + 3 * seg + (k + 1) % seg, o0 + 4 * seg) for k in range(seg)]
    o = mesh("galets", V, F, M[mat])
    bpy_normales(o)
    K = np.array(K)
    if mousse is not None:
        K = mel(K, mousse[1], mousse[0](getV(o), getN(o)))
    teint(o, K)
    return net(o, 0)


def brins(P, D, L, w, c0, c1, mat, chute=.4, n=6, seed=1, ep=.35, larg=(.55, 1, .95, .7, .04), torsion=.6, onde=0.0, bas=(0, 0, -1)):
    """Longues feuilles, algues, herbes : lames qui ploient sous leur poids, toutes dans un seul maillage."""
    g = np.random.default_rng(seed)
    P, D = np.atleast_2d(np.asarray(P, float)), unit(np.atleast_2d(np.asarray(D, float)))
    m = len(P)
    L, w, ch = (np.broadcast_to(np.asarray(q, float), (m,)) for q in (L, w, chute))
    t = np.linspace(0, 1, n)
    W = np.interp(t, np.linspace(0, 1, len(larg)), larg)
    G = np.asarray(bas, float)
    V, K, F = [], [], []
    c0, c1 = np.broadcast_to(np.asarray(c0, float), (m, 3)), np.broadcast_to(np.asarray(c1, float), (m, 3))
    for i in range(m):
        s = unit(np.cross(D[i], G) + g.normal(0, .18, 3))
        X = P[i] + D[i] * (L[i] * t)[:, None] + G * (L[i] * ch[i] * t ** 2)[:, None]
        T = unit(np.gradient(X, axis=0))
        a = g.normal(0, torsion) + g.normal(0, torsion) * t
        S0 = unit(s - T * (T @ s)[:, None])
        N0 = np.cross(T, S0)
        S_, N_ = S0 * np.cos(a)[:, None] + N0 * np.sin(a)[:, None], N0 * np.cos(a)[:, None] - S0 * np.sin(a)[:, None]
        if onde:
            X = X + S_ * (onde * w[i] * np.sin(t * 7 + g.uniform(0, 6)) * t)[:, None]
        q = (w[i] * W)[:, None]
        k = c0[i] + (c1[i] - c0[i]) * sstep(.15, 1, t)[:, None]
        k = k * g.uniform(.78, 1.22)
        for j_ in range(n):
            V += [X[j_] - S_[j_] * q[j_], X[j_] + N_[j_] * q[j_] * ep, X[j_] + S_[j_] * q[j_], X[j_] - N_[j_] * q[j_] * ep * .4]
            K += [k[j_] * .92, k[j_] * 1.15, k[j_] * .92, k[j_] * .55]
        o0 = i * n * 4
        F += [(o0 + a_ * 4 + b, o0 + a_ * 4 + (b + 1) % 4, o0 + a_ * 4 + 4 + (b + 1) % 4, o0 + a_ * 4 + 4 + b) for a_ in range(n - 1) for b in range(4)]
    o = mesh("brins", V, F, M[mat])
    bpy_normales(o)
    teint(o, np.array(K))
    set_col(o, "tt", np.tile(np.repeat(t, 4), m).astype(np.float32))
    return net(o, 40)


def epines(P, D, L, r, mat, c0, c1, seg=4, seed=1, courbe=.25, bas=(0, 0, 1)):
    """Epines courbes, toutes dans un seul maillage."""
    g = np.random.default_rng(seed)
    P, D = np.asarray(P, float), unit(np.asarray(D, float))
    m = len(P)
    L, r = np.broadcast_to(np.asarray(L, float), (m,)), np.broadcast_to(np.asarray(r, float), (m,))
    V, F, K = [], [], []
    c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
    A = np.arange(seg) * TAU / seg
    for i in range(m):
        u = unit(np.cross(D[i], g.normal(size=3)))
        w = np.cross(D[i], u)
        o0 = len(V)
        for t, k in ((0, 1.15), (.45, .60)):
            c = P[i] + D[i] * L[i] * t + np.asarray(bas) * L[i] * courbe * t * t
            V += [c + (u * math.cos(a) + w * math.sin(a)) * r[i] * k for a in A]
            K += [c0 * (.8 + .3 * t)] * seg
        V.append(P[i] + D[i] * L[i] + np.asarray(bas) * L[i] * courbe)
        K.append(c1)
        F += [(o0 + k, o0 + (k + 1) % seg, o0 + seg + (k + 1) % seg, o0 + seg + k) for k in range(seg)] + [(o0 + seg + k, o0 + seg + (k + 1) % seg, o0 + 2 * seg) for k in range(seg)]
    o = mesh("epines", V, F, M[mat])
    bpy_normales(o)
    return net(teint(o, np.array(K)), 50)


def long_(o, P):
    """Place de chaque sommet le long d'un trajet (0 a 1)."""
    P, Q = np.asarray(P, float), getV(o).astype(float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    X = np.stack([np.interp(np.linspace(0, s[-1], 90), s, P[:, k]) for k in range(3)], 1)
    set_col(o, "tt", (((Q[:, None] - X[None]) ** 2).sum(2).argmin(1) / 89).astype(np.float32))
    return o


def cordon(P, r, mat, c, seg=6, n=None, seed=0, noue=0.0, bout=None, angle=45):
    """Racine, tige, corde peinte : tube irregulier colore par sommet. bout : couleur de la pointe."""
    P = spline(np.asarray(P, float), n) if n else np.asarray(P, float)
    k = np.linspace(0, 1, len(P))
    R = np.interp(k, np.linspace(0, 1, len(r)), r) if np.ndim(r) else np.full(len(P), float(r))
    if noue:
        R = R * (1 + noue * fbm(np.stack([k * 9 + seed, 0 * k, 0 * k], 1), 2, seed))
    o = tube(P, np.maximum(R, .03), seg, M[mat])
    c = np.asarray(c, float)
    long_(o, P)
    if bout is None:
        teint(o, c)
    else:
        a, b = P[0], P[-1]
        teint(o, lambda P_, N: mel(c, bout, np.clip(((P_ - a) @ (b - a)) / max((b - a) @ (b - a), 1e-6), 0, 1)))
    return net(o, angle)


def pierre(c, s, seed, col, cuts=14, sub=3, r=(0, 0, 0), mat="peint_pierre", lisse=.10, mousse=None):
    """Grosse pierre roulee, un peu eclatee."""
    q = rock(seed, s, cuts, sub, .60, .96, lisse, .035, M[mat])
    place(q, c, r)
    teint(q, lambda P, N: np.asarray(col) * (1 + .22 * fbm(P / 9, 3, seed))[:, None])
    if mousse is not None:
        P, N = getV(q), getN(q)
        teint(q, mel(get_col(q, "peint")[:, :3], mousse[1], mousse[0](P, N)))
    return q


def mousse_(vert=(.060, .085, .022), clair=(.120, .150, .040), bas=.15, haut=.75, force=1.0, ech=16, seed=3, seuil=0.0):
    """Mousse posee sur le dessus : (masque, couleur) pour mel()."""
    return (lambda P, N: sstep(bas, haut, N[:, 2] + .55 * fbm(P / ech, 3, seed) - seuil) * force), np.asarray(vert)


def ecailles(nom, taille, creux=1.0, etire=(1, 1, 1), sombre=.55):
    """Ajoute des ecailles a une matiere : cellules en relief et joints assombris."""
    k, p = CP._noeuds(nom)
    co = k.n("TexCoord")
    mp = k.n("Mapping")
    k.l(co.outputs["Object"], mp.inputs[0])
    mp.inputs["Scale"].default_value = tuple(e / taille for e in etire)
    nz = k.n("TexNoise")
    k.l(mp.outputs[0], nz.inputs["Vector"])
    nz.inputs["Scale"].default_value = .8
    ad = k.n("VectorMath", operation="MULTIPLY_ADD")
    k.l(nz.outputs["Color"], ad.inputs[0])
    ad.inputs[1].default_value = (.5, .5, .5)
    k.l(mp.outputs[0], ad.inputs[2])
    v = k.n("TexVoronoi", feature="DISTANCE_TO_EDGE")
    k.l(ad.outputs[0], v.inputs["Vector"])
    v.inputs["Scale"].default_value = 1
    h = k.ramp(v.outputs["Distance"], .0, .22)
    b = next(x for x in k.t.nodes if x.type == "BUMP")
    s = b.inputs["Height"].links[0].from_socket
    k.l(k.math("ADD", k.math("MULTIPLY", s, .35), k.math("MULTIPLY", h, 1.0)), b.inputs["Height"])
    b.inputs["Strength"].default_value = min(1.0, .8 * creux)
    b.inputs["Distance"].default_value = taille * .30 * creux
    p["C"] = k.mix(k.ramp(v.outputs["Distance"], .10, .02), p["C"], k.mix(1.0, p["C"], (sombre,) * 3, "MULTIPLY"))


def ronge(D, v, amp, ech, seed=0, crete=0.0):
    """Bruit dans le volume avant de tirer la peau : bords manges, creux."""
    X, Y, Z = np.broadcast_arrays(v.X, v.Y, v.Z)
    m = np.abs(D) < amp * 3 + 3 * v.h
    P = np.stack([X[m], Y[m], Z[m]], 1)
    d = amp * fbm(P / ech + seed, 3, seed)
    if crete:
        d = d + crete * np.clip(fbm(P / ech * 1.3 + 7 + seed, 3, seed + 5, ridged=True) - .55, 0, 1) * 3
    D = D.copy()
    D[m] += d
    return D


def coule(o, D, v, p, d, n, pas, off, g=None, tour=0.0, axe=None):
    """Trajet qui file sur une surface de volume : part de p dans la direction d, recolle a chaque pas."""
    e = v.h * .8
    out = []
    p = np.asarray(p, float)
    d = unit(np.asarray(d, float))

    def grad(q):
        E = np.eye(3) * e
        a = v.at(D, np.array([q + E[0], q - E[0], q + E[1], q - E[1], q + E[2], q - E[2]]))
        return unit(np.array([a[0] - a[1], a[2] - a[3], a[4] - a[5]]))
    for i in range(n):
        for _ in range(3):
            q = grad(p)
            p = p - q * (float(v.at(D, p[None])[0]) - off)
        out.append((p.copy(), q))
        if g is not None:
            d = d + g.normal(0, .22, 3)
        if tour:
            d = d + np.cross(q, d) * tour
        if axe is not None:
            d = d * .8 + np.asarray(axe(p), float) * .35
        d = unit(d - q * (d @ q))
        p = p + d * pas
    return np.array([a for a, _ in out]), np.array([b for _, b in out])


def tuyaux(L, mat, seg=5, angle=80):
    """Beaucoup de tiges en un seul maillage. L : [(trajet, rayons, couleur racine, couleur pointe)]."""
    V, F, K, T, o0 = [], [], [], [], 0
    a = np.arange(seg) * TAU / seg
    for P, r, c0, c1 in L:
        P = np.asarray(P, float)
        n = len(P)
        t = np.linspace(0, 1, n)
        r = np.maximum(np.interp(t, np.linspace(0, 1, len(r)), r) if np.ndim(r) else np.full(n, float(r)), .05)
        D = unit(np.gradient(P, axis=0))
        u = unit(np.cross(D[0], (0, 0, 1) if abs(D[0][2]) < .9 else (1, 0, 0)))
        for i in range(n):
            u = unit(u - D[i] * (u @ D[i]))
            w = np.cross(D[i], u)
            V.append(P[i] + (u[None] * np.cos(a)[:, None] + w[None] * np.sin(a)[:, None]) * r[i])
        F += [(o0 + i * seg + k, o0 + i * seg + (k + 1) % seg, o0 + (i + 1) * seg + (k + 1) % seg, o0 + (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)]
        F += [tuple(o0 + seg - 1 - k for k in range(seg)), tuple(o0 + (n - 1) * seg + k for k in range(seg))]
        K.append(np.repeat(mel(np.asarray(c0, float), c1, t), seg, 0))
        T.append(np.repeat(t, seg))
        o0 += n * seg
    o = mesh("tiges", np.concatenate(V), F, M[mat])
    bpy_normales(o)
    teint(o, np.concatenate(K))
    set_col(o, "tt", np.concatenate(T).astype(np.float32))
    return net(o, angle)


def axe_(*L):
    """Direction du plus proche segment d'une liste de lignes brisees : guide pour coule()."""
    A = np.array([p for q in L for p in q[:-1]], float)
    B = np.array([p for q in L for p in q[1:]], float)

    def f(p):
        t = np.clip(((p - A) * (B - A)).sum(1) / ((B - A) ** 2).sum(1), 0, 1)
        i = int(np.argmin(np.linalg.norm(A + (B - A) * t[:, None] - p, axis=1)))
        return unit(B[i] - A[i])
    return f


def pose_(o, r, c, e=1.0):
    """Place une piece modelee a part : rotation (degres) puis position."""
    setV(o, getV(o) * e)
    place(o, c, r)
    return o


# ================================================================== 1. Gardeau, gardien de source
def gardeau():
    reset()
    commun()
    PS.GR["degats"] = .75
    peinte("peint_vase", .42, edge=.8, ao=16, bump=1.0, bump_scale=.22, lo=.50, hi=1.35, streak=(1, 1, .35), genre=None)
    peinte("peint_pierre", .70, edge=1.0, ao=12, bump=.6, bump_scale=.3, lo=.62, hi=1.22, genre="pierre")
    peinte("peint_bois", .85, edge=1.2, ao=9, bump=.6, streak=(1, 1, .15), genre="bois")
    peinte("peint_herbe", .72, edge=.7, ao=8, bump=.3, streak=(1, 1, .2), genre=None)
    lueur("eau", (.030, .300, .900), .85, lo=.35, hi=2.2, scale=.075, grain=.55)
    lueur("ecume", (.30, .80, 1.0), 1.0)
    mk("bronze", (.120, .115, .075), .55, .6, lo=.35, hi=2.0, edge=1.6, ao=7)
    vase, vasef, sec = np.array((.092, .078, .046)), np.array((.030, .032, .024)), np.array((.170, .142, .092))
    vert = np.array((.070, .098, .024))
    ardoise = np.array([(.150, .170, .190), (.235, .215, .180), (.090, .102, .122), (.290, .215, .130), (.200, .215, .205), (.360, .350, .315)]) * .78
    o = []
    # ---- corps de vase, d'une piece
    L = [(ell3((-14, 0, 92), (38, 46, 30)), 0), (ell3((-6, 0, 122), (42, 52, 36)), 16), (ell3((-16, 0, 170), (52, 70, 46)), 18), (ell3((-44, 0, 196), (42, 54, 36)), 14), (miy(ell3((-4, 70, 180), (34, 30, 33))), 14),
         (limb3([(8, 0, 184), (32, 0, 186), (54, 0, 184)], [30, 25, 20]), 14)]
    L += [(miy(limb3([(0, 74, 182), (6, 102, 142), (22, 108, 96), (34, 103, 58)], [27, 18, 24, 19])), 12), (miy(ell3((40, 102, 44), (20, 19, 19))), 8)]
    L += [(miy(limb3([(-12, 32, 90), (0, 40, 52), (-8, 42, 20)], [30, 23, 22])), 12), (miy(ell3((6, 44, 11), (32, 24, 14))), 8)]
    for s in (1, -1):                                          # paume et naissance des doigts
        for k, (dy, dx) in enumerate(((-14, 6), (0, 11), (13, 5))):
            L.append((limb3([(40, s * (102 + dy * .7), 42), (50 + dx, s * (102 + dy * 1.2), 31)], [10, 7.5]), 4))
        L.append((limb3([(38, s * 88, 48), (48, s * 80, 43)], [8.5, 6.5]), 4))
    g = np.random.default_rng(3)
    for s in (1, -1):                                          # coulures sous les avant-bras et le ventre
        for x, y, z, l in ((8, 104, 118, 40), (18, 110, 100, 44), (2, 98, 138, 30), (28, 112, 78, 34)):
            L.append((limb3([(x, s * y, z), (x - 1, s * (y + 1), z - l * .7), (x - 1, s * (y + 1), z - l)], [9, 4.5, .8]), 6))
    for x, y, l in ((26, 14, 40), (18, -22, 46), (6, 34, 36), (-24, 20, 40), (30, -4, 34)):
        L.append((limb3([(x, y, 100), (x, y, 100 - l * .7), (x, y, 100 - l)], [10, 5, .8]), 6))
    L.append(("-", ell3((60, 0, 134), (42, 29, 31)), 7))       # la niche de la lanterne
    v = fonds(L, 2.3, 8)
    D = ronge(v.D, v, 5.0, 26, 3, 3.4)
    corps = v.mesh(D, M["peint_vase"], 9500, 1)
    relief(corps, 2.0, 9, 4, 3, 1.2, 12)
    P = getV(corps)
    P[:, 2] = np.where(P[:, 2] < 3, np.maximum(P[:, 2] * .3, 0), P[:, 2])
    setV(corps, P)
    fige(tailler(corps, 6.5, .45, 30, 3))
    masq, _ = mousse_(bas=.35, haut=.95, ech=22, seed=8)

    def boue(P, N):
        x, y, z = P.T
        c = mel(vase, vasef, sstep(.15, -.55, N[:, 2]) * .75 + sstep(.05, -.3, fbm(P / 14, 3, 5)) * .6)
        c = mel(c, sec, sstep(.06, .32, fbm(P * (1, 1, .5) / 20 + 4, 3, 9)) * .8)
        c = mel(c, vert, masq(P, N) * sstep(120, 175, z) * .9)
        niche = gs(P, (40, 0, 134), (34, 32, 34))
        return mel(mel(c, vasef * .6, niche * 1.4 * (x > 4)), np.array((.030, .130, .300)), niche * .55 * (x > 0))      # la lanterne colore la vase autour
    o.append(teint(corps, boue))

    def partie(P):                                             # etiquettes par position
        x, y, z = np.asarray(P).T
        g_ = np.full(len(P), "", object)
        a = np.abs(y)
        br = (a > 80) & (z < 172) | (a > 74) & (z < 150)
        ja = (z < 78) & (a < 74) & (a > 8) & (x < 60)
        g_[br & (y > 0)], g_[br & (y < 0)] = "BRG", "BRD"
        g_[ja & (y > 0)], g_[ja & (y < 0)] = "JAG", "JAD"
        g_[(x > 44) & (z > 158) & (a < 46)] = "TETE"
        return g_
    eti(corps, partie)
    # ---- galets sertis : gros sur le dos et les epaules, petits aux avant-bras et aux tibias
    def lit(P):
        x, y, z = P.T
        a = np.abs(y)
        k = np.ones(len(P))
        k *= 1 - gs(P, (48, 0, 134), (30, 34, 40)) * 1.6       # la niche
        k *= 1 - .85 * gs(P * (1, 0, 1) + (0, 1, 0) * a[:, None], (4, 100, 146), (30, 30, 15))      # coudes
        k *= 1 - .9 * np.exp(-((z - 76) / 14) ** 2) * (a < 74)   # hanches
        k *= 1 - .9 * np.exp(-((z - 50) / 9) ** 2) * (a < 74)    # genoux
        k *= np.where((z < 46) & (a > 74), 0, 1) * np.where(z < 16, .3, 1) * np.where((x > 40) & (z > 160) & (a < 40), 0, 1)
        return np.clip(k - .12, 0, 1)
    P, N, R = seme(corps, [(17, 22, 9), (11, 16, 30), (7, 10, 62), (4, 6, 80)], 5, lit, .90)
    z_ = P[:, 2]
    ch = np.random.default_rng(6).choice(6, len(P), p=[.30, .22, .20, .09, .14, .05])
    Cc = ardoise[ch] * np.random.default_rng(7).uniform(.8, 1.15, (len(P), 1))
    mm = mousse_(bas=.30, haut=.95, ech=15, seed=5)
    q = galets(P - N * R[:, None] * .12, N, R, Cc, seed=8, mousse=(lambda P_, N_: mm[0](P_, N_) * sstep(90, 170, P_[:, 2]), mm[1]))
    o.append(eti(q, partie))
    # ---- grosses pierres : epaules, echine
    mo = mousse_(bas=.05, haut=.6, ech=14, seed=4)
    for c, s, sd, k, r in (((-6, 80, 200), (70, 62, 42), 11, 2, (-14, 6, 0)), ((-8, -82, 198), (64, 58, 46), 12, 0, (16, 4, 30)), ((-62, 22, 214), (56, 60, 38), 13, 0, (-8, -22, 0)), ((-50, -30, 216), (50, 46, 34), 14, 4, (10, -14, 40)), ((-78, -8, 178), (40, 62, 50), 15, 2, (0, -50, 0)),
                           ((-20, 2, 224), (46, 52, 28), 16, 1, (4, 8, 60))):
        q = pierre(c, s, sd, ardoise[k] * .95, 12, 4, r, lisse=.14, mousse=mo)
        o.append(eti(q, ""))
    # ---- tete : un cairn. Machoire plate, fente sombre ou luisent les yeux, dalle en visiere, deux pierres en equilibre
    for c, s, sd, k, r in (((58, 0, 173), (60, 54, 20), 21, 2, (0, 10, 10)), ((57, 0, 205), (76, 66, 30), 27, 0, (0, 17, 0)), ((40, 3, 224), (46, 50, 19), 23, 3, (6, 4, 40)), ((35, -2, 238), (26, 28, 13), 24, 4, (-5, -4, 10))):
        o.append(eti(pierre(c, s, sd, ardoise[k], 16, 4, r, lisse=.07, mousse=mousse_(bas=.30, haut=.85, ech=13, seed=4) if sd != 21 else None), "MACH" if sd == 21 else "TETE"))
    o.append(eti(net(teint(H.blob((48, 0, 189), (32, 26, 15), "peint_vase", (0, 12, 0), 3), vasef * .55), 0), "TETE"))
    for s in (1, -1):
        c, n = np.array((73.0, s * 13.0, 187.0)), unit((.93, s * .36, -.05))
        o.append(eti(net(H.blob(tuple(c), (4.4, 6.8, 3.1), "eau", (s * 20, 0, s * 20), 2), 0), "TETE"))
        o.append(eti(net(H.blob(tuple(c + n * 3.2 + (0, -s * .8, -.2)), (1.7, 2.7, 1.5), "ecume", (s * 20, 0, s * 20), 2), 0), "TETE"))
    g = np.random.default_rng(12)
    dents = []
    for a in (-1.05, -.72, .52, .95, 1.25):                    # cailloux coinces dans la fente
        dents.append((54 + 26 * math.cos(a), 25 * math.sin(a), 181 + g.uniform(-1, 1)))
    dents = np.array(dents)
    o.append(eti(galets(dents, np.tile((.25, 0, 1.0), (len(dents), 1)), g.uniform(3.4, 5.2, len(dents)), ardoise[g.choice([1, 4, 5], len(dents))], seed=9, haut=1.1, seg=7), "MACH"))
    # ---- doigts et orteils de pierre
    gd = np.random.default_rng(33)
    for s in (1, -1):
        for k, (dy, dx, l) in enumerate(((-14, 6, 1.0), (0, 11, 1.12), (13, 5, .95))):
            b0, y0 = np.array((51 + dx, s * (102 + dy * 1.25), 30.0)), s * (101 + dy * 1.38)
            b1, b2 = np.array((60 + dx, y0, 21.0 - 2 * l)), np.array((60 + dx, y0 - s * dy * .1, 6.0 - 3 * l + 3))
            for a_, b_, w_ in ((b0, b1, 15.5), (b1, b2, 12.5)):
                d_ = b_ - a_
                q = pierre(tuple((a_ + b_) / 2), (w_, w_ * 1.05, np.linalg.norm(d_) * 1.5), 60 + k + int(w_) + (s > 0) * 7, ardoise[gd.choice([0, 2, 4])], 9, 2, (0, math.degrees(math.atan2(d_[0], d_[2])), 0), lisse=.12)
                o.append(eti(q, "ORG" if s > 0 else "ORD"))
        q = pierre((55, s * 77, 36), (14, 14, 26), 80 + s, ardoise[0], 9, 2, (0, 140, 0), lisse=.12)
        o.append(eti(q, "ORG" if s > 0 else "ORD"))
        for k, (x, y, r_) in enumerate(((37, 30, 17), (42, 45, 19), (33, 60, 16))):
            o.append(eti(pierre((x, s * y, 8), (r_ * 1.35, r_, r_), 90 + k + s * 4, ardoise[gd.choice([0, 1, 2])], 9, 2, (0, 8, s * (k - 1) * 14), lisse=.12), "JAG" if s > 0 else "JAD"))
    # ---- la lanterne d'eau : boule, calotte et coupelle de bronze, montants, crochet
    c = np.array((49.0, 0, 133.0))
    o.append(eti(net(H.blob(tuple(c), (21, 21, 22.5), "eau", sub=4), 0), "CAGE"))
    for i, (t0, h0, e) in enumerate(((.3, -9, 1), (2.2, 6, -1), (4.4, -2, 1), (5.4, 13, -1))):                      # remous dans la boule
        a = np.linspace(0, 2.3, 9)
        h_ = h0 + e * 7 * np.sin(a * 1.4)
        r_ = np.sqrt(np.maximum(21.2 ** 2 - (h_ * .94) ** 2, 4))
        o.append(eti(net(tube(c + np.stack([r_ * np.cos(a + t0 - 1.2), r_ * np.sin(a + t0 - 1.2), h_], 1), [.1, .8, 1.3, 1.5, 1.5, 1.4, 1.1, .7, .1], 5, M["ecume"]), 0), "CAGE"))
    for x, y, z, r in ((66, 9, 139, 1.7), (68, 5, 144, 1.1), (67.5, -8, 127, 1.4), (63, -13, 138, 1.9), (69, -2, 122, 1.2)):
        o.append(eti(net(H.blob((x, y, z), (r, r, r), "ecume", sub=1), 0), "CAGE"))
    pr = [(.01, 34), (5, 33.5), (6, 30), (15, 24), (20, 19.5), (21.5, 17), (19, 16.5)]
    o.append(eti(tour(pr, 14, "bronze", (0, 0, 0), tuple(c), 28), "CAGE"))
    o.append(eti(tour([(19, -16.5), (22, -17.5), (20, -20.5), (12, -25), (7, -27), (4, -31), (.01, -33)], 14, "bronze", (0, 0, 0), tuple(c), 28), "CAGE"))
    for k in range(6):                                         # montants
        a = k * TAU / 6 + .35
        d = np.array((math.cos(a), math.sin(a), 0))
        o.append(eti(net(tube(c + np.array([d * 20.5 + (0, 0, 18), d * 23.6 + (0, 0, 8), d * 24.0, d * 23.6 - (0, 0, 8), d * 20.5 - (0, 0, 18)]), [1.3, 1.1, 1.1, 1.1, 1.3], 5, M["bronze"]), 30), "CAGE"))
    a = np.linspace(0, TAU, 15)
    o.append(eti(net(tube(np.stack([c[0] + 0 * a, c[1] + 5.2 * np.cos(a), c[2] + 38 + 5.2 * np.sin(a)], 1), [1.3] * 15, 5, M["bronze"]), 30), "CAGE"))
    # cotes de racines qui la retiennent
    rac, racc = np.array((.095, .066, .042)), np.array((.200, .155, .105))
    for i, (y0, y1, y2, z0, z1) in enumerate(((-34, -25, -17, 172, 98), (-19, -10, -2, 176, 92), (22, 17, 7, 176, 93), (37, 30, 22, 168, 100))):
        P_ = [(26, y0, z0 + 6), (56, y0 * .95, z0 - 9), (77 - .25 * abs(y1), y1, 136), (60, y2, z1 + 8), (30, y2 * 1.1, z1 - 4)]
        o.append(eti(cordon(P_, [6.5, 4.6, 3.4, 4.4, 6.0], "peint_bois", rac, 7, 17, 30 + i, .5, None, 40), ""))
        teint(o[-1], lambda P, N: mel(rac, racc, sstep(-.1, .3, fbm(P / 5, 3, 4))))
    o.append(eti(teint(cordon([(38, -40, 148), (64, -24, 112), (74, -2, 106), (66, 20, 113), (42, 38, 122)], [4, 2.8, 2.3, 2.6, 4], "peint_bois", rac, 6, 15, 40, .5), lambda P, N: mel(rac, racc, sstep(-.1, .3, fbm(P / 5, 3, 4)))), ""))
    # filets d'eau qui suintent sur le ventre
    for y, l, sd in ((-9, 34, 1), (5, 48, 2), (13, 26, 3)):
        T_, N_ = coule(None, D, v, (46, y, 100), (0, 0, -1), 12, l / 11, .6, np.random.default_rng(sd), axe=lambda p: (0, 0, -1))
        o.append(eti(net(tube(T_, np.interp(np.linspace(0, 1, 12), [0, .15, .7, 1], [.4, 1.9, 1.2, .1]), 5, M["eau"]), 0), ""))
    # ---- roseaux : touffes sur l'echine, massettes brunes, longues feuilles
    g = np.random.default_rng(21)
    base = [((-58, 6, 224), 9, 1.0), ((-74, -26, 206), 6, .82), ((-34, -44, 218), 5, .75), ((-46, 42, 218), 5, .9)]
    P_, D_, L_, w_ = [], [], [], []
    for (x, y, z), n_, e in base:
        for i in range(n_):
            p = np.array((x, y, z)) + g.normal(0, 1, 3) * (9, 9, 2)
            d = unit((-.38 + g.normal(0, .20), y * .006 + g.normal(0, .20), 1))
            l = g.uniform(36, 55) * e
            casse = i % 5 == 4
            pts = [p - d * 12, p + d * l * .5, p + d * l + (-2, 0, 0)] if not casse else [p - d * 12, p + d * l * .5, p + d * l * .52 + unit((-1, g.normal(), -.35)) * l * .45]
            o.append(eti(cordon(pts, [1.5, 1.2, .8], "peint_herbe", (.105, .120, .040), 5, 6 if not casse else 5, 50 + i, 0, (.230, .200, .085)), "ROS"))
            if not casse and i % 3 != 2:                       # massette
                a_ = np.asarray(pts[-1])
                t_ = [a_ - d * 13, a_ - d * 12, a_ - d * 2, a_, a_ + d * 8]
                o.append(eti(cordon(t_, [1.0, 3.3, 3.3, 1.2, .3], "peint_herbe", (.140, .062, .026), 6, None, 0, 0, None, 30), "ROS"))
                Q_ = get_col(o[-1], "anim")
                Q_[:, 3] = .85
                set_col(o[-1], "anim", Q_)
            for _ in range(3):
                P_.append(p + g.normal(0, 3, 3) * (1, 1, 0) - d * 6)
                D_.append(d + g.normal(0, .30, 3))
                L_.append(l * g.uniform(.6, 1.0))
                w_.append(g.uniform(2.0, 3.2))
    o.append(eti(brins(P_, D_, L_, w_, (.055, .085, .022), (.250, .235, .080), "peint_herbe", g.uniform(.10, .55, len(P_)), 6, 22, .25, (.6, 1, .9, .6, .04)), "ROS"))
    # ---- algues qui pendent : avant-bras, epaules, menton
    def pendants(ou, n, l, w, seed, nom, c0=(.040, .060, .020), c1=(.110, .130, .035)):
        P, N = surface(corps, 5000, seed, ou)
        k = espace(P, 5.0)[:n]
        gg = np.random.default_rng(seed)
        q = brins(P[k] - N[k] * 1.5, N[k] * .55 + (0, 0, -.55), gg.uniform(.6, 1.25, len(k)) * l, gg.uniform(.7, 1.3, len(k)) * w, c0, c1, "peint_herbe", .75, 6, seed, .22, (.7, 1, .9, .75, .10), .5, .35)
        o.append(eti(q, nom))
    for s, nm in ((1, "ALG"), (-1, "ALD")):
        pendants(lambda P: ((P[:, 1] * s > 84) & (P[:, 2] > 74) & (P[:, 2] < 150)) * 1.0, 22 if s > 0 else 15, 34, 3.0, 31 + s, nm)
        pendants(lambda P: ((P[:, 1] * s > 58) & (P[:, 2] > 160)) * 1.0, 16, 40, 3.2, 41 + s, "")
    g = np.random.default_rng(51)
    b = np.concatenate([np.linspace(-1.45, -.55, 9), np.linspace(.62, 1.45, 8)]) + g.normal(0, .05, 17)
    o.append(eti(brins(np.stack([58 + 25 * np.cos(b), 25 * np.sin(b), 167 + 0 * b], 1), np.stack([np.cos(b) * .15, np.sin(b) * .55, -1 + 0 * b], 1), g.uniform(14, 40, 17) * (.55 + .45 * np.abs(b)), g.uniform(1.8, 3.2, 17), (.040, .060, .020), (.120, .135, .038), "peint_herbe", .2, 6, 5, .22, (.7, 1, .9, .7, .08), .4, .4), "BARBE"))
    # ---- vieux pieu d'amarrage arrache, sa corde, plante dans l'epaule gauche
    p0, d = np.array((-24.0, 60, 206)), unit((-.42, .34, 1))
    o.append(eti(teint(net(tube([p0 - d * 20, p0 + d * 4, p0 + d * 34, p0 + d * 52, p0 + d * 55], [7.4, 7.2, 6.6, 6.4, 4.2], 9, M["peint_bois"]), 34), lambda P, N: mel((.150, .115, .080), (.055, .044, .036), sstep(.05, -.25, fbm(P * (1, 1, .2) / 4, 3, 6)) + sstep(230, 212, P[:, 2]) * .6)), ""))
    for i in range(4):
        a = np.linspace(0, TAU, 13)
        u = unit(np.cross(d, (1, 0, 0)))
        w = np.cross(d, u)
        q = p0 + d * (30 + i * 3.1)
        o.append(eti(net(tube(q + (u[None] * np.cos(a)[:, None] + w[None] * np.sin(a)[:, None]) * 7.8 + d[None] * (np.sin(a + i) * .9)[:, None], [1.7] * 13, 5, M["corde"]), 40), ""))
    q = p0 + d * 30
    o.append(eti(net(tube(spline([q + (6, 4, 0), q + (14, 10, -14), q + (12, 16, -34), q + (15, 17, -54)], 10), [1.7, 1.7, 1.6, 1.6, 1.6, 1.6, 1.6, 1.7, 2.2, .6], 5, M["corde"]), 40), ""))
    finir(o, "SM_C_Gardeau", 29000, 1024, pied=(0, 200, .62), az=-32, el=24, vues=(("jeu", -38, 34), ("face", -12, 8, .72, (20, 0, 150)), ("cote", -90, 6), ("dos", 148, 26)))


# ================================================================== 2. Roncier, taureau de ronces
def roncier():
    reset()
    commun()
    PS.GR["degats"] = .8
    peinte("peint_braise", .88, lueur_=True, edge=.6, ao=10, bump=.9, bump_scale=.25, lo=.55, hi=1.3, genre=None)
    peinte("peint_ronce", .58, edge=1.3, ao=10, bump=.55, bump_scale=.35, streak=(1, 1, .3), lo=.55, hi=1.3, genre=None)
    peinte("peint_brule", .74, lueur_=True, edge=1.5, ao=9, bump=1.0, bump_scale=.3, lo=.55, hi=1.5, genre="bois")
    peinte("peint_epine", .42, edge=1.0, ao=5, bump=.1, genre=None)
    peinte("peint_feuille", .66, edge=.8, ao=6, bump=.15, genre=None)
    peinte("peint_mure", .22, edge=1.2, ao=5, bump=.1, genre=None)
    lueur("braise", (1.0, .27, .035), 1.0)
    o = []
    char, cendre = np.array((.026, .021, .019)), np.array((.150, .135, .120))
    rouge, brun, vif = np.array((.074, .0075, .0060)), np.array((.036, .017, .012)), np.array((.135, .0150, .0080))
    bras = [(4, 62, 182), (-9, 90, 138), (24, 92, 92)]
    cuisse, jambe, cheville = [(-12, 27, 106), (15, 35, 66)], [(15, 35, 66), (-22, 37, 33)], [(-22, 37, 33), (4, 37, 10)]
    L = [(ell3((-14, 0, 106), (27, 32, 23)), 0), (ell3((-7, 0, 133), (25, 30, 27)), 16), (ell3((0, 0, 166), (38, 48, 35)), 16), (ell3((-22, 0, 193), (37, 41, 29)), 16),
         (limb3([(-4, 0, 188), (26, 0, 194), (50, 0, 190)], [33, 26, 19]), 14), (miy(ell3((4, 57, 180), (25, 24, 26))), 12),
         (miy(limb3(bras, [20, 12.5, 14.5])), 10), (miy(ell3((29, 92, 80), (14, 13, 15))), 7), (miy(ell3((2, 76, 160), (15, 14, 20))), 8),
         (miy(limb3(cuisse, [25, 14.5])), 12), (miy(limb3(jambe, [14.5, 8.5])), 7), (miy(limb3(cheville, [8.5, 9.0])), 5)]
    v = fonds(L, 2.0, 12)
    D = ronge(v.D, v, 3.0, 17, 6, 2.6)
    corps = v.mesh(D, M["peint_braise"], 3800, 1)
    P = getV(corps)
    P[:, 2] = np.maximum(P[:, 2], 2)
    setV(corps, P)
    relief(corps, 2.2, 7, 6, 3, 1.6, 9)
    fige(tailler(corps, 7, .5, 30, 4))

    def feu(P, N):
        x, y, z = P.T
        k = sstep(.62, .84, fbm(P / 13 + 2, 3, 11, ridged=True)) * sstep(-.12, .22, fbm(P / 34, 2, 4))
        zone = np.clip(gs(P, (24, 0, 156), (30, 34, 30)) * 1.5 + gs(P, (-26, 0, 204), (34, 34, 26)) * 1.0 + gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(y)[:, None], (-9, 90, 138), (18, 18, 20)) + gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(y)[:, None], (14, 35, 66), (18, 18, 18)) + .15, 0, 1)
        return k * zone
    teint(corps, lambda P, N: mel(mel(char, cendre, sstep(.12, .4, fbm(P / 7, 3, 2)) * .5), mel(np.array((.95, .12, .015)), np.array((1.0, .52, .10)), sstep(.45, 1, feu(P, N))), sstep(.08, .4, feu(P, N))), lambda P, N: feu(P, N) * .95)

    def partie(P):
        x, y, z = np.asarray(P).T
        a = np.abs(y)
        g_ = np.full(len(P), "", object)
        br = (a > 66) & (z < 196) | (a > 56) & (z < 158) & (a - 56 > (150 - z) * -.6)
        ja = (z < 96) & (a > 7)
        g_[br & (y > 0)], g_[br & (y < 0)] = "BRG", "BRD"
        g_[ja & (y > 0) & (a < 62)], g_[ja & (y < 0) & (a < 62)] = "JAG", "JAD"
        return g_
    o.append(eti(corps, partie))
    # ---- les ronces : elles courent sur le corps comme des muscles
    g = np.random.default_rng(5)
    mi = lambda q, s: [(x, s * y, z) for x, y, z in q]
    tiges_, piques = [], []

    def liane(p, d, n, pas, r, axe=None, tour=0.0, ou=1, agit=.8, c=None, col=.62):
        X, N = coule(None, D, v, p, d, n, pas, r * col, g if agit else None, tour, axe)
        e_ = np.linalg.norm(np.diff(X, axis=0), axis=1)
        ko = np.where((e_ < pas * .35) | (e_ > pas * 1.7) | (np.abs(v.at(D, X[1:]) - r * col) > 2.5))[0]
        if len(ko):                                            # la tige a quitte la peau : on la coupe la
            n = int(ko[0]) + 1
            X, N = X[:n], N[:n]
        if n < 5:
            return
        k = np.linspace(0, 1, n)
        X = X + N * (r * .9 * np.sin(k * n * 1.1 + g.uniform(0, 6)) * agit)[:, None]
        X[0] -= N[0] * r * 1.6
        X[-1] -= N[-1] * r * 1.2
        X2 = spline(X, n + 1)
        q = c if c is not None else (rouge, vif, brun, vif, rouge)[g.integers(5)] * g.uniform(.85, 1.4)
        tiges_.append((X2, [r * .65, r, r * 1.05, r * .85, r * .30], q * .75, q * 1.15))
        for i in range(1, n - 1):
            if g.random() < ou * .85:
                t = unit(X[i + 1] - X[i])
                piques.append((X[i] + N[i] * r * .6, unit(N[i] + t * .35 + g.normal(0, .35, 3)), r))
    for s in (1, -1):
        B, J = mi(bras, s), mi(cuisse + jambe[1:] + cheville[1:], s)
        ab, aj = axe_(B), axe_(J)
        for i in range(10):                                    # epaules et bras
            a = i * TAU / 10 + g.uniform(-.2, .2)
            liane((4 + 26 * math.cos(a), s * 66, 178 + 22 * math.sin(a)), (0, s * .6, -1), int(g.integers(8, 11)), 10, g.uniform(3.4, 4.8) if i % 2 else g.uniform(5.2, 6.6), ab, (.32 if i % 3 else -.4) * s, .5)
        for i in range(9):                                     # avant-bras
            a = i * TAU / 9 + g.uniform(-.2, .2)
            liane((-8 + 13 * math.cos(a), s * (88 + 13 * math.sin(a)), 136 + g.uniform(-6, 10)), (.6, 0, -1), int(g.integers(6, 8)), 9, g.uniform(2.6, 3.4) if i % 2 else g.uniform(3.8, 4.8), ab, (.25 if i % 3 else -.35) * s, .5)
        for i in range(10):                                    # cuisses
            a = i * TAU / 10 + g.uniform(-.2, .2)
            liane((-12 + 27 * math.cos(a), s * (28 + 20 * math.sin(a)), 108), (0, 0, -1), int(g.integers(7, 10)), 9.6, g.uniform(3.2, 4.4) if i % 2 else g.uniform(5.0, 6.4), aj, (.28 if i % 3 else -.35) * s, .4)
        for i in range(6):                                     # jarrets
            a = i * TAU / 6 + g.uniform(-.2, .2)
            liane((13 + 12 * math.cos(a), s * (35 + 12 * math.sin(a)), 64), (-.6, 0, -1), int(g.integers(6, 9)), 8.6, g.uniform(2.6, 3.8), aj, (.25 if i % 2 else -.3) * s, .4)
        for i, (p, d, n, r) in enumerate((((30, 10, 150), (.1, 1, .5), 9, 5.6), ((34, 6, 164), (0, 1, .35), 8, 6.2), ((28, 8, 178), (0, 1, -.1), 8, 5.4), ((22, 12, 138), (-.2, 1, .7), 9, 4.6),       # poitrine
                                          ((-40, 6, 150), (0, 1, .6), 9, 5.0), ((-48, 4, 172), (.2, 1, .2), 9, 5.8), ((-46, 6, 196), (.4, 1, -.1), 9, 5.4), ((-20, 6, 218), (.3, 1, -.4), 9, 5.2),            # dos
                                          ((12, 14, 116), (-.4, .6, 1), 9, 4.4), ((-6, 30, 112), (0, .1, 1), 8, 5.0), ((-32, 16, 112), (-.1, .5, 1), 9, 4.6), ((16, 4, 120), (0, .25, 1), 7, 3.6),
                                          ((8, 26, 206), (1, -.35, .1), 8, 5.4), ((0, 34, 194), (1, -.35, -.2), 9, 4.8), ((10, 10, 216), (1, -.1, -.1), 7, 5.0), ((12, 24, 176), (1, -.4, .1), 8, 4.4))):
            liane((p[0], s * p[1], p[2]), (d[0], s * d[1], d[2]), n - 1, 10, r * g.uniform(1.0, 1.25), None, .12 * s, .55)
            liane((p[0], s * (p[1] + 5), p[2] - 9), (d[0], s * d[1], d[2] + .3), n - 2, 10, r * g.uniform(.55, .8), None, -.15 * s, .5)
    for i in range(12):                                        # au hasard, fines, pour nouer le tout
        q, nn = surface(corps, 1, 60 + i, lambda P: (P[:, 2] > 90) * 1.0)
        liane(q[0], g.normal(size=3), 8, 9, g.uniform(1.5, 2.5), None, g.uniform(-.5, .5), .7)
    # ---- criniere : arceaux de ronce qui sortent de la bosse
    P, N = surface(corps, 700, 9, lambda P: np.clip((P[:, 2] - 196) / 10, 0, 1) * (np.abs(P[:, 1]) < 44) * (P[:, 0] < 26) * (P[:, 0] > -56))
    k = espace(P, 12.5)[:22]
    for i, (p, n) in enumerate(zip(P[k], N[k])):
        l = g.uniform(20, 36)
        d = unit(n * .8 + (-.55, 0, .5) + g.normal(0, .28, 3))
        f = unit((-1, np.sign(p[1]) * g.uniform(0, .9), 0) + g.normal(0, .3, 3))
        bout = p + d * l * .75 + f * l * 1.05 + (0, 0, -l * g.uniform(.1, .9))
        X = spline([p - n * 4, p + d * l * .55, p + d * l * .95 + f * l * .4, bout], 9)
        r = g.uniform(1.9, 3.6)
        tiges_.append((X, [r * 1.2, r, r * .85, r * .55, .2], (rouge if i % 3 else brun) * .8, vif * g.uniform(.9, 1.3)))
        for j_ in range(2, 8):
            t = unit(X[min(j_ + 1, 8)] - X[j_])
            u = unit(np.cross(t, g.normal(size=3)))
            piques.append((X[j_] + u * r * .5, unit(u + t * .4), r * .95))
    # ---- queue : trois tiges tressees
    A = spline([(-34, 0, 112), (-58, 2, 104), (-76, 5, 78), (-80, 4, 48), (-92, 0, 30)], 13)
    q0 = len(tiges_)
    for i in range(3):
        a = np.linspace(0, 7, 13) + i * TAU / 3
        w = np.linspace(3.6, 1.8, 13)
        X = A + np.stack([np.cos(a) * w, np.sin(a) * w, 0 * a], 1)
        tiges_.append((X, [3.6, 3.2, 2.6, 2.0, .4], (rouge, brun, vif)[i] * .8, (rouge, brun, vif)[i]))
    for j_ in range(3, 13):
        u = unit(np.cross(unit(A[min(j_ + 1, 12)] - A[j_ - 1]), g.normal(size=3)))
        r = np.interp(j_, [3, 9, 12], [4.6, 2.6, .3])
        piques.append((A[j_] + u * r, unit(u + (0, 0, -.3)), 3.2))
    queue_ = tuyaux(tiges_[q0:], "peint_ronce")
    set_col(queue_, "tt", np.clip(((112 - getV(queue_)[:, 2]) * .55 + (-34 - getV(queue_)[:, 0]) * .6) / 78, 0, 1).astype(np.float32))
    o.append(eti(queue_, "QUEUE"))
    o.append(fige(eti(tuyaux(tiges_[:q0], "peint_ronce"), partie)))
    # ---- epines
    pp, dd, rr = (np.array(q) for q in zip(*piques))
    qd = np.arange(len(pp)) >= len(pp) - 10
    l = rr * g.uniform(1.5, 2.9, len(rr)) + 1.6
    clair = (.400, .235, .150)
    o.append(fige(eti(epines(pp[~qd], dd[~qd], l[~qd], rr[~qd] * .36 + .35, "peint_epine", (.085, .030, .024), clair, 3, 4, .15, (0, 0, .5)), partie)))
    q = epines(pp[qd], dd[qd], l[qd] * 1.3, rr[qd] * .4 + .3, "peint_epine", (.085, .030, .024), clair, 3, 4, .15, (0, 0, -.5))
    set_col(q, "tt", np.clip(((112 - getV(q)[:, 2]) * .55 + (-34 - getV(q)[:, 0]) * .6) / 78, 0, 1).astype(np.float32))
    o.append(eti(q, "QUEUE"))
    P, N = surface(corps, 900, 19, lambda P: np.clip((P[:, 2] - 150) / 40, 0, 1) * ((P[:, 0] < -4) | (np.abs(P[:, 1]) > 50)))
    k = espace(P, 15)[:26]
    q = epines(P[k] - N[k] * 2, unit(N[k] + (-.35, 0, .45)), g.uniform(15, 27, len(k)), g.uniform(2.6, 4.0, len(k)), "peint_brule", (.030, .022, .020), (.330, .200, .135), 5, 8, .22)
    o.append(eti(q, partie))
    # ---- feuilles mortes et mures
    P, N = surface(corps, 1600, 29, lambda P: np.clip((P[:, 2] - 120) / 60, 0, 1) * (P[:, 0] < 30))
    k = espace(P, 9)[:50]
    o.append(eti(brins(P[k] + N[k] * 5, unit(N[k] * .7 + g.normal(0, .7, (len(k), 3))), g.uniform(8, 15, len(k)), g.uniform(2.6, 4.2, len(k)), (.060, .042, .018), (.165, .050, .022), "peint_feuille", .35, 4, 3, .22, (.12, 1, .85, .05)), partie))
    B_ = []
    for i in range(4):
        p, n = P[k[-1 - i * 5]], N[k[-1 - i * 5]]
        for _ in range(5):
            c = p + n * 7.5 + g.normal(0, 2.6, 3)
            q = net(teint(H.blob(tuple(c), (2.3, 2.3, 2.5), "peint_mure", sub=1), np.array((.030, .008, .030)) * g.uniform(.7, 1.9)), 0)
            o.append(eti(q, partie))
    # ---- tete : bois calcine, fendu, la braise au fond
    tt = []
    Lt = [(ell3((3, 0, 3), (18, 16, 14)), 0), (miy(ell3((14, 9.5, 10), (11, 6.5, 5))), 4), (limb3([(8, 0, 1), (28, 0, -2), (44, 0, -5)], [14, 11, 10.5]), 6), (ell3((47, 0, -4), (8.5, 11.5, 8.5)), 5), (miy(ell3((12, 11, -6), (11, 6, 8))), 5),
          ("-", miy(ell3((22, 13.0, 4.2), (6.5, 5.5, 3.6))), 1.5), ("-", miy(ell3((55, 5.8, -2.5), (5, 2.8, 3.2))), 1.2), ("-", ell3((34, 0, -17), (30, 9, 7)), 2.0)]
    vt = fonds(Lt, .9, 4)
    crane = vt.mesh(ronge(vt.D, vt, 1.2, 8, 5, 1.5), M["peint_brule"], 2600, 1)
    vj = fonds([(limb3([(2, 0, -13), (24, 0, -20), (42, 0, -21)], [8.5, 7, 6]), 0), (ell3((43, 0, -20), (6, 7.5, 5.5)), 3), ("-", ell3((30, 0, -13.5), (22, 5.0, 5)), 1.5)], .9, 3)
    mach = vj.mesh(ronge(vj.D, vj, .9, 7, 8, 1.2), M["peint_brule"], 900, 1)

    def calcine(P, N):
        f = sstep(.70, .88, fbm(P * (.5, 1, 1) / 7 + 3, 3, 21, ridged=True)) * sstep(.05, .35, fbm(P / 18, 2, 7))
        c = mel(char * 1.6, cendre * 1.35, sstep(.05, .35, fbm(P * (.35, 1, 1) / 4, 3, 5)) * .85)
        c = mel(c, (.10, .055, .035), sstep(.1, .4, fbm(P / 13, 2, 9)) * .6)
        return mel(c, (1.0, .24, .03), f), f * .9
    for q, nm in ((crane, "TETE"), (mach, "MACH")):
        tailler(q, 4.5, .5, 26, 5)
        teint(q, lambda P, N: calcine(P, N)[0], lambda P, N: calcine(P, N)[1])
        tt.append(eti(fige(q), nm))
    tt.append(eti(net(H.blob((22, 0, -12), (17, 7.5, 4.5), "braise", sub=2), 0), "TETE"))
    for s in (1, -1):
        tt.append(eti(net(H.blob((21.0, s * 10.4, 4.0), (4.2, 2.6, 2.6), "braise", (0, 0, s * -14), 2), 0), "TETE"))
        tt.append(eti(net(H.blob((51, s * 5.2, -2.6), (2.6, 2.2, 2.2), "braise", sub=1), 0), "TETE"))
        q = cordon([(8, s * 13, 14), (18, s * 14.5, 11.5), (27, s * 11.5, 7.5), (33, s * 7, 6)], [3.2, 3.4, 2.6, 1.0], "peint_ronce", brun * 1.5, 6, 8, 3, .2)      # arcade
        tt.append(eti(q, "TETE"))
        q = cordon([(4, s * 16, 4), (16, s * 15, -5), (30, s * 11.6, -8), (43, s * 10, -9), (50, s * 7, -11)], [2.6, 3.2, 2.8, 2.4, .8], "peint_ronce", rouge, 6, 11, 5, .2, vif)
        tt.append(eti(q, "TETE"))
        # oreille : une feuille roulee
        tt.append(eti(brins([(-2, s * 15, 6)] * 2, [(-.35, s * 1, .10), (-.5, s * 1, -.2)], (19, 15), (4.6, 3.4), (.060, .036, .018), (.150, .046, .022), "peint_feuille", .3, 5, 3 + s, .35, (.35, 1, .8, .05), .2), "TETE"))
        # cornes
        X = spline([(1, s * 11, 11), (-3, s * 27, 15), (0, s * 46, 23), (14, s * 57, 40), (32, s * 55, 61)] if s > 0 else [(1, s * 11, 11), (-3, s * 27, 16), (0, s * 45, 25), (11, s * 54, 39)], 15 if s > 0 else 11)
        R_ = np.interp(np.linspace(0, 1, len(X)), [0, .15, .5, .8, 1], [8.4, 7.6, 6.2, 3.8, .5] if s > 0 else [8.4, 7.8, 7.0, 6.0, 5.4])
        R_ = R_ * (1 + .07 * fbm(np.arange(len(X))[:, None] * (.7, 0, 0) + s, 2, 4))
        c_ = tube(X, R_, 9, M["peint_brule"])
        relief(c_, .9, 5, 6 + s, 3, .8, 4, etire=(1, .35, .6))
        f_ = lambda P, N: sstep(.70, .88, fbm(P * (1, .4, .7) / 6 + 5, 3, 31, ridged=True)) * np.clip(1.15 - np.linalg.norm(P - (0, s * 12, 11), axis=1) / 42, 0, 1)
        teint(c_, lambda P, N: mel(mel(mel(char * 1.2, cendre * 1.25, np.clip(np.linalg.norm(P - (0, s * 12, 11), axis=1) / 95 + .35 * fbm(P / 6, 2, 8), 0, .9)), char, sstep(.05, .3, fbm(P * (1, .3, .6) / 4, 3, 3)) * .7), (1.0, .24, .03), f_(P, N)), lambda P, N: f_(P, N) * .9)
        tt.append(eti(fige(net(c_, 40)), "TETE"))
        if s < 0:                                              # l'autre est cassee : echardes
            for i in range(7):
                a = i * TAU / 7
                e = unit(X[-1] - X[-2])
                u = unit(np.cross(e, (0, 0, 1)))
                w = np.cross(e, u)
                b = X[-1] + (u * math.cos(a) + w * math.sin(a)) * 3.6 - e * 2
                q = epines([b], [e + g.normal(0, .12, 3)], g.uniform(5, 13), 2.1, "peint_brule", (.060, .040, .030), (.260, .170, .110), 4, i, 0)
                tt.append(eti(q, "TETE"))
    for x, y, h in ((44, 5, 4.5), (39, 6.6, 6.5), (33, 6.6, 4), (26, 6.0, 5), (44, -4.4, 6), (38, -6.4, 4), (31, -6.4, 5.5)):   # chicots de bois
        tt.append(eti(epines([(x, y, -17.5)], [(.15, y * .02, 1)], h, 1.7, "peint_epine", (.090, .060, .040), (.34, .25, .17), 4, int(x), 0), "MACH"))
    for x, y, h in ((49, 5.5, 5), (42, 7.4, 6.5), (35, 7.6, 4.5), (28, 7.4, 6), (49, -5, 4), (43, -7.2, 5), (34, -7.4, 6)):
        tt.append(eti(epines([(x, y, -9.5)], [(.1, 0, -1)], h, 1.8, "peint_epine", (.090, .060, .040), (.34, .25, .17), 4, int(x), 0), "TETE"))
    for q in tt:
        pose_(q, (0, 24, 0), (52, 0, 194), 1.14)
        o.append(q)
    # ---- mains : griffes de bois brule ; sabots fendus
    for s in (1, -1):
        nm = "ORG" if s > 0 else "ORD"
        for i, (dy, dx, l) in enumerate(((-9, 6, 24), (1, 10, 28), (10, 5, 23))):
            b = np.array((33 + dx * .4, s * (92 + dy), 73.0))
            X = spline([b, b + (dx * .9, s * dy * .35, -l * .38), b + (dx * .9 - 1, s * dy * .4, -l * .75), b + (dx * .3 - 5, s * dy * .3, -l * 1.08)], 8)
            c_ = tube(X, [5.4, 5.6, 5.0, 4.6, 4.0, 3.0, 1.8, .3], 6, M["peint_brule"])
            teint(c_, lambda P, N, z0=b[2], l=l: mel(char * 1.6, cendre * 1.5, np.clip((z0 - P[:, 2]) / l - .1, 0, 1) * .8))
            o.append(eti(net(c_, 40), nm))
        X = spline([(34, s * 80, 80), (43, s * 75, 72), (45, s * 76, 60)], 6)
        c_ = tube(X, [5.2, 4.8, 4.0, 3.0, 1.8, .3], 6, M["peint_brule"])
        teint(c_, mel(char * 1.6, cendre, .4))
        o.append(eti(net(c_, 40), nm))
        for dy in (-6.2, 6.2):
            q = pierre((7.5, s * 37 + dy, 8.0), (29, 12.5, 18), 70 + int(dy) + s, char * 1.7, 10, 2, (0, -8, dy * 1.2), "peint_brule", .10)
            P = getV(q)
            P[:, 2] = np.maximum(P[:, 2], 0)
            setV(q, P)
            teint(q, lambda P, N: mel(char * 1.5, cendre * 1.1, sstep(.0, .35, fbm(P * (1, 1, .3) / 4, 3, 5)) * .6 + sstep(3, 0, P[:, 2]) * .3))
            o.append(eti(q, "PIG" if s > 0 else "PID"))
        q, n_ = [], []
        for i in range(12):                                    # fanons de brindilles
            a = i * TAU / 12
            q.append((-3 + 8 * math.cos(a), s * 37 + 9 * math.sin(a), 21))
            n_.append((math.cos(a) * .5 - .15, math.sin(a) * .5, -1))
        o.append(eti(brins(q, n_, g.uniform(10, 17, 12), 1.5, rouge * .7, vif, "peint_ronce", .05, 4, 3, .5, (1, 1, .6, .05)), "PIG" if s > 0 else "PID"))
    finir(o, "SM_C_Roncier", 30000, 1024, pied=(0, 200, .6), az=-32, el=22, vues=(("jeu", -38, 34), ("face", -14, 6, .72, (20, 0, 160)), ("cote", -90, 6), ("dos", 146, 24)))


# ================================================================== 3. Crapaud des marais
def pres(P, L, r):
    """Distance a une ligne brisee, en fraction de son rayon."""
    P, L = np.asarray(P, float), np.asarray(L, float)
    r = np.broadcast_to(np.asarray(r, float), (len(L),))
    m = np.full(len(P), 1e9)
    for i in range(len(L) - 1):
        d = L[i + 1] - L[i]
        t = np.clip(((P - L[i]) @ d) / (d @ d), 0, 1)
        m = np.minimum(m, np.linalg.norm(P - L[i] - t[:, None] * d, axis=1) / (r[i] + (r[i + 1] - r[i]) * t))
    return m


def champignon(c, d, h, r, seed, creux=.30, dessus=(.070, .016, .115), bord=(.170, .055, .300), pied=(.200, .165, .180), seg=11, plat=.55):
    """Un champignon luisant : pied courbe, chapeau irregulier, lamelles qui eclairent par-dessous."""
    g = np.random.default_rng(seed)
    d = unit(d)
    u = unit(np.cross(d, g.normal(size=3)))
    w = np.cross(d, u)
    pl = u * g.normal(0, .16) + w * g.normal(0, .16)
    X = np.array([c - d * 3, c + d * h * .5 + pl * h * .4, c + d * h])
    X = spline(X, 5)
    s = tuyaux([(X, [r * .26, r * .17, r * .16, r * .22], np.asarray(pied) * .55, pied)], "peint_champi", 6)
    dn = unit(d + pl * .8 + g.normal(0, .10, 3))
    u = unit(np.cross(dn, u))
    w = np.cross(dn, u)
    prof = [(0, -.10, 0), (.55, -.16, 1), (.93, -creux * .8, 1), (1.0, -creux, 2), (.96, -creux * .30, 3), (.72, plat * .55, 4), (.38, plat * .90, 4), (0, plat, 4)]
    a = np.arange(seg) * TAU / seg
    f = 1 + .09 * np.cos(2 * a + g.uniform(0, 6)) + .05 * np.cos(3 * a + g.uniform(0, 6)) + g.normal(0, .025, seg)
    V, K, F = [], [], []
    de, bo = np.asarray(dessus, float), np.asarray(bord, float)
    lam = np.array((.62, .22, 1.0))
    q = X[-1]
    ec = g.uniform(.78, 1.25)
    for rr, z, t in prof:
        c_ = {0: (lam * .8, .75), 1: (lam, .85), 2: (mel(bo, lam, .5), .42), 3: (bo * ec, .07), 4: (de * ec, .015)}[t]
        for k in range(seg):
            V.append(q + dn * z * r + (u * math.cos(a[k]) + w * math.sin(a[k])) * rr * r * f[k] + dn * (r * .05 * math.sin(3 * a[k] + seed) if rr > .8 else 0))
            K.append((*c_[0], c_[1]))
    n = len(prof)
    F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(1, n - 2) for k in range(seg)]
    F += [(k, seg + (k + 1) % seg, seg + k) for k in range(0)] + [tuple(seg + seg - 1 - k for k in range(seg)), tuple((n - 2) * seg + k for k in range(seg))]
    o = mesh("chapeau", V, F, M["peint_champi"])
    bpy_normales(o)
    set_col(o, "peint", np.clip(np.array(K), 0, 1).astype(np.float32))
    L = [s, net(o, 50)]
    nt = int(2 + r / 3.2)                                        # pustules pales sur le chapeau
    al, rr = g.uniform(0, TAU, nt), np.sqrt(g.uniform(.03, .75, nt))
    zz = np.interp(rr, [0, .38, .72, .96], [plat, plat * .9, plat * .55, -creux * .3])
    P = q + dn * (zz * r)[:, None] + (u * np.cos(al)[:, None] + w * np.sin(al)[:, None]) * (rr * r * .97)[:, None]
    N = unit(dn + (u * np.cos(al)[:, None] + w * np.sin(al)[:, None]) * (rr * .9)[:, None])
    t_ = galets(P, N, g.uniform(.055, .12, nt) * r, np.tile((.55, .40, .70), (nt, 1)), "peint_champi", seed, .5, .3, 4)
    C_ = get_col(t_, "peint")
    C_[:, 3] = .20
    set_col(t_, "peint", C_)
    return L + [t_]


def crapaud():
    reset()
    commun()
    PS.GR["degats"] = .6
    peinte("peint_peau", .46, edge=.8, ao=14, bump=1.0, bump_scale=.35, lo=.55, hi=1.25, genre=None)
    peinte("peint_verrue", .38, edge=1.2, ao=7, bump=.5, genre=None)
    peinte("peint_mousse", .92, edge=.7, ao=9, bump=.6, genre=None)
    peinte("peint_champi", .40, lueur_=True, edge=.5, ao=6, bump=.15, lo=.75, hi=1.2, genre=None)
    peinte("peint_chair", .30, edge=.4, ao=9, bump=.4, genre=None)
    peinte("peint_dent", .45, edge=1.0, ao=6, bump=.2, genre="pierre")
    peinte("peint_oeil", .10, lueur_=True, edge=.2, ao=3, bump=0, genre=None)
    o = []
    AV = [(34, 54, 50), (16, 88, 36), (48, 86, 11)]
    AR = [(-56, 44, 46), (-6, 84, 46), (-66, 84, 14)]
    L = [(ell3((-16, 0, 62), (70, 66, 46)), 0), (ell3((-28, 0, 92), (50, 50, 31)), 14), (ell3((-62, 0, 46), (34, 46, 32)), 14), (ell3((44, 0, 76), (50, 58, 34)), 16), (ell3((70, 0, 64), (38, 53, 22)), 12), (ell3((52, 0, 38), (46, 48, 25)), 14),
         (miy(ell3((44, 34, 104), (18, 17, 16))), 9), (miy(ell3((8, 46, 98), (30, 16, 14))), 9), (miy(ell3((82, 12, 82), (12, 8, 6))), 7),
         (miy(limb3(AV[:2], [21, 15])), 12), (miy(limb3(AV[1:], [15, 9.5])), 6), (miy(limb3(AR[:2], [27, 17])), 10), (miy(limb3(AR[1:], [17, 9])), 5), (miy(limb3([(-66, 84, 13), (-26, 96, 7)], [9, 8.5])), 5)]
    for i, (dx, dy) in enumerate(((23, -13), (30, 1), (25, 15), (8, 25))):                            # doigts avant
        for s in (1, -1):
            L.append((limb3([(47, s * 86, 9), (47 + dx * .6, s * (86 + dy * .6), 6), (47 + dx, s * (86 + dy), 3.4)], [6.5, 4.4, 4.8]), 2.5))
    for i, (dx, dy) in enumerate(((14, -14), (27, -9), (36, 1), (32, 13), (16, 20))):                 # orteils arriere, palmes
        for s in (1, -1):
            L.append((limb3([(-28, s * 96, 7), (-28 + dx * .6, s * (96 + dy * .6), 5), (-28 + dx, s * (96 + dy), 3.4)], [6.5, 4.0, 4.4]), 2.5))
    L.append((miy(ell3((-12, 98, 2.0), (24, 18, 3.2))), 2))
    L.append(("-", ell3((78, 0, 58.5), (54, 60, 5.2)), 2.0))   # la gueule, une longue fente
    L.append(("-", ell3((52, 0, 57), (36, 36, 12)), 5.0))
    L.append(("-", miy(ell3((104, 9, 82), (5, 3, 3))), 1.5))
    v = fonds(L, 2.1, 8)
    D = ronge(v.D, v, 2.2, 20, 3, 1.6)
    corps = v.mesh(D, M["peint_peau"], 12500, 1)
    relief(corps, 1.5, 8, 4, 3, 1.0, 10, ou=lambda P: 1 - .8 * (P[:, 0] > 30) * (P[:, 2] < 52))
    P = getV(corps)
    P[:, 2] = np.where(P[:, 2] < 2, np.maximum(P[:, 2] * .3, 0), P[:, 2])
    setV(corps, P)
    fige(tailler(corps, 5.5, .28, 30, 3))
    olive, boue_, pale, viol = np.array((.075, .078, .030)), np.array((.040, .030, .022)), np.array((.265, .225, .130)), np.array((.120, .050, .110))
    mo = np.array((.050, .085, .018))
    dedans = lambda P: np.clip(1.15 - np.sqrt(((P[:, 0] - 74) / 56) ** 2 + (P[:, 1] / 60) ** 2 + ((P[:, 2] - 58) / 7.5) ** 2), 0, .25) * 4 * (P[:, 0] > 14)

    def peau(P, N):
        x, y, z = P.T
        c = mel(olive, boue_, sstep(-.05, .22, fbm(P / 24, 3, 4)))
        c = mel(c, viol * .8, sstep(.12, .34, fbm(P / 17 + 5, 3, 14)) * .7)
        ventre = sstep(.1, -.55, N[:, 2]) * sstep(66, 40, z) * (np.abs(y) < 72)
        gorge = gs(P, (60, 0, 34), (44, 52, 24)) * sstep(60, 50, z)
        c = mel(c, pale * (1 + .3 * fbm(P / 9, 3, 6))[:, None], np.clip(ventre + gorge * 1.1, 0, 1) * .9)
        c = mel(c, np.array((.30, .10, .17)), gorge * sstep(.60, .8, fbm(P / 15 + 3, 3, 9, ridged=True)) * .75)      # veines sous la peau fine
        c = mel(c, mo, sstep(.25, .8, N[:, 2] + .5 * fbm(P / 14, 3, 7)) * sstep(82, 104, z) * (x < 40) * .95)
        c = mel(c, boue_ * .8, sstep(16, 3, z) * .7)
        return mel(c, np.array((.125, .018, .030)), dedans(P))
    o.append(teint(corps, peau))
    rAV, rAR = [22, 15, 9], [28, 18, 10]

    def partie(P):
        P = np.asarray(P, float)
        x, y, z = P.T
        a = np.abs(y)
        Q = np.stack([x, a, z], 1)
        g_ = np.full(len(P), "", object)
        dv = np.minimum(pres(Q, AV, rAV), pres(Q, [(47, 86, 8), (74, 88, 3)], [22, 14]))
        dr = np.minimum(pres(Q, AR, rAR), pres(Q, [(-66, 84, 12), (-28, 96, 7), (6, 98, 3)], [12, 14, 26]))
        ma = (z < 58.5) & (x > 22) & (a < 62) & (dv > 1.15)
        g_[ma] = "MACH"
        av, ar = (dv < 1.35) & (a > 56 - .2 * (46 - z)) & (dv < dr), (dr < 1.35) & (a > 50) & (dr <= dv)
        for q, k in ((av, "BR"), (ar, "JA")):
            g_[q & (y > 0)], g_[q & (y < 0)] = k + "G", k + "D"
        return g_
    eti(corps, partie)
    # ---- verrues et glandes
    def lit(P):
        x, y, z = P.T
        return np.clip(sstep(34, 74, z) + .3 * (np.abs(y) > 60), 0, 1) * (1 - dedans(P)) * np.where((x > 30) & (z < 62), .05, 1) * (1 - .9 * gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(P[:, 1])[:, None], (48, 38, 106), (17, 17, 14)))
    P, N, R = seme(corps, [(5, 7.5, 12), (3.2, 5, 34), (1.8, 3, 56)], 6, lit, 1.25)
    g = np.random.default_rng(3)
    Cc = mel(olive * 1.5, np.array((.190, .110, .125)), g.random(len(P)))
    q = galets(P, N, R, Cc, "peint_verrue", 5, .60, .35, 7)
    o.append(eti(net(q, 60), partie))
    # ---- yeux d'or a pupille couchee, paupieres lourdes
    for s in (1, -1):
        c, n = np.array((50.0, s * 40.5, 108.0)), unit((.62, s * .74, .18))
        b = H.blob(tuple(c), (13, 13, 13), "peint_oeil", sub=3)
        w = np.cross((0, 0, 1), n)
        w = unit(w)
        h = np.cross(n, w)

        def iris(P, N, c=c, n=n, w=w, h=h):
            q = P - c
            a, b_ = q @ w, q @ h
            r = np.sqrt(a * a + b_ * b_)
            f = q @ n > 0
            col = mel((.62, .33, .035), (.20, .070, .010), sstep(4.5, 10.5, r + 1.5 * fbm(P * 1.2, 2, 3)))
            col = mel(col, (.95, .66, .14), sstep(.0, .3, fbm(np.stack([np.arctan2(b_, a) * 3, 0 * a, 0 * a], 1), 2, 5)) * sstep(9, 4, r) * .6)
            return mel(np.array((.05, .02, .012)), col, sstep(11.6, 10.0, r) * f)
        teint(b, iris, lambda P, N, c=c, n=n, w=w, h=h: .30 * ((P - c) @ n > 0) * sstep(10.5, 8, np.sqrt(((P - c) @ w) ** 2 + ((P - c) @ h) ** 2)))
        o.append(eti(fige(net(b, 0)), "OEIL"))
        q = H.blob((0, 0, 0), (1, 1, 1), "noir", sub=3)        # pupille couchee, un peu tombante
        P = getV(q).astype(float)
        a, b_, k_ = P[:, 0], P[:, 1], P[:, 2]
        S_ = w[None] * (a * 7.2)[:, None] + h[None] * (b_ * 2.5 * (1 - .25 * np.abs(a)) - .8 * a * a)[:, None]
        r2 = np.minimum((S_ ** 2).sum(1), 150)
        setV(q, c + S_ + n[None] * (np.sqrt(13.15 ** 2 - r2) + .25 * k_)[:, None])
        o.append(eti(fige(net(q, 0)), "OEIL"))
        V, F = [], []                                          # paupiere : calotte epaisse
        nl, nt = 11, 6
        for e_ in (14.0, 15.9):
            for i in range(nl):
                for j_ in range(nt):
                    a = -PI * .52 + PI * 1.04 * i / (nl - 1)
                    t = PI * (.10 + .69 * j_ / (nt - 1))       # du bord avant vers l'arriere, par-dessus
                    d = (w * math.sin(a) + h * math.cos(a) * math.sin(t) + n * math.cos(a) * math.cos(t))
                    V.append(c + unit(d) * e_ * (1 + (.07 if j_ == 0 and e_ > 15 else 0)))
        m_ = nl * nt
        F += [(i * nt + j_, i * nt + j_ + 1, (i + 1) * nt + j_ + 1, (i + 1) * nt + j_) for i in range(nl - 1) for j_ in range(nt - 1)]
        F += [tuple(m_ + q for q in f[::-1]) for f in F]
        F += [(i * nt, (i + 1) * nt, m_ + (i + 1) * nt, m_ + i * nt) for i in range(nl - 1)]
        p_ = mesh("paupiere", V, F, M["peint_peau"])
        bpy_normales(p_)
        o.append(eti(net(teint(p_, lambda P, N: mel(olive * 1.25, viol, sstep(-.1, .25, fbm(P / 6, 3, 8)) * .7)), 60), "P1" if s > 0 else "P2"))
    # ---- langue rangee, dents, bave
    X = np.stack([np.linspace(-34, 92, 16), 0 * np.arange(16.0), np.interp(np.linspace(-34, 92, 16), [-34, 30, 60, 92], [56, 55, 52, 54])], 1)
    lg = tube(X, np.interp(np.arange(16), [0, 9, 12, 14, 15], [4.4, 5.6, 9.0, 8.2, 3.0]), 9, M["peint_chair"])
    P = getV(lg)
    P[:, 2] = 54 + (P[:, 2] - 54) * .55
    setV(lg, P)
    o.append(eti(net(teint(lg, lambda P, N: mel((.300, .050, .085), (.420, .110, .200), sstep(60, 92, P[:, 0]))), 0), "P3"))
    g = np.random.default_rng(8)
    pts, dr_, ln, hb = [], [], [], []
    for i, a in enumerate(np.linspace(-1.12, 1.12, 21)):
        if g.random() < .30:
            continue
        haut = i % 2 == 0
        x, y = 66 + 36 * math.cos(a), 49 * math.sin(a)
        pts.append((x - 2, y * .97, 63.0 if haut else 54.0))
        dr_.append((.10, 0, -1 if haut else 1))
        ln.append(g.uniform(4.5, 9.5))
        hb.append(haut)
    pts, dr_, ln, hb = np.array(pts), np.array(dr_), np.array(ln), np.array(hb)
    for q_, nm in ((hb, "TETE"), (~hb, "MACH")):
        o.append(eti(epines(pts[q_], dr_[q_], ln[q_], 1.9, "peint_dent", (.150, .110, .060), (.420, .350, .220), 5, 4, .05, (-1, 0, 0)), nm))
    # ---- champignons : une grappe sur le dos, d'autres au hasard
    g = np.random.default_rng(15)
    grands = [((-36, 4, 122), (-.10, .05, 1), 26, 27), ((-14, -20, 120), (.12, -.30, 1), 20, 20), ((-56, -18, 114), (-.30, -.28, 1), 20, 22), ((-30, 30, 114), (-.05, .45, 1), 17, 17), ((-66, 14, 104), (-.6, .15, 1), 15, 16), ((2, 12, 116), (.25, .10, 1), 13, 12)]
    k = 0
    for c, d, h, r in grands:
        for q in champignon(np.array(c, float), d, h, r, 40 + k, seg=13):
            o.append(eti(q, "P4"))
        k += 1
    P, N = surface(corps, 4000, 25, lambda P: (P[:, 2] > 66) * (np.abs(P[:, 1]) > 20) * (P[:, 0] < 30) * (1.0 + 2 * (P[:, 0] < -30)))
    kk = espace(P, 21)
    kk = [i for i in kk if min(np.linalg.norm(P[i] - np.array(c)) for c, *_ in grands) > 24][:9]
    for i in kk:
        for m in range(int(g.integers(1, 4))):
            t = unit(np.cross(N[i], g.normal(size=3)))
            r = g.uniform(4.5, 9.5) * (1 if m == 0 else .65)
            p = P[i] + t * (0 if m == 0 else r * 1.7) - N[i] * 1.5
            for q in champignon(p, unit(N[i] + (0, 0, .8) + t * .3), r * g.uniform(.9, 1.4), r, 60 + k, seg=8):
                o.append(eti(q, partie))
            k += 1
    # ---- mousse en touffes, brins d'herbe
    P, N = surface(corps, 6000, 35, lambda P: sstep(88, 108, P[:, 2]) * (P[:, 0] < 34))
    kk = espace(P, 6.2)[:190]
    g = np.random.default_rng(6)
    o.append(eti(brins(P[kk] - N[kk] * .8, unit(N[kk] + g.normal(0, .45, (len(kk), 3))), g.uniform(3.5, 7.5, len(kk)), g.uniform(1.8, 3.0, len(kk)), (.026, .046, .010), (.110, .165, .034), "peint_mousse", .25, 3, 3, .5, (1, .9, .05)), partie))
    kk = kk[::9]
    o.append(eti(brins(P[kk], unit(N[kk] + (-.4, 0, .5) + g.normal(0, .3, (len(kk), 3))), g.uniform(12, 24, len(kk)), 1.2, (.050, .070, .018), (.200, .200, .060), "peint_mousse", .5, 5, 9, .3), partie))
    # ---- une vieille epee restee plantee
    d, p0 = unit((-.55, .52, .80)), np.array((-58.0, 34, 84))
    u = unit(np.cross(d, (0, 0, 1)))
    w = np.cross(u, d)
    lame = tuyaux([(np.array([p0 - d * 8, p0 + d * 16, p0 + d * 34]), [3.6, 3.4, 3.3], (.115, .070, .045), (.150, .110, .080))], "peint_dent", 4, 20)
    P = getV(lame)
    q = P - p0
    setV(lame, P - np.outer(q @ w, w) * .72)
    o.append(eti(lame, ""))
    o.append(eti(net(tube(p0 + d * 34 + u[None] * np.array([-10, -5, 0, 5, 10])[:, None] - d[None] * np.array([2.5, .6, 0, .6, 2.5])[:, None], [1.5, 1.7, 2.1, 1.7, 1.5], 6, M["laiton"]), 40), ""))
    o.append(eti(net(tube(np.array([p0 + d * 34, p0 + d * 40, p0 + d * 47]), [1.7, 1.9, 1.6], 7, M["cuir_n"]), 40), ""))
    o.append(eti(net(H.blob(tuple(p0 + d * 49), (2.8, 2.8, 2.8), "laiton", sub=2), 30), ""))
    finir(o, "SM_C_Crapaud", 29500, 1024, pied=(0, 200, .6), az=-32, el=22, vues=(("jeu", -38, 34), ("face", -20, 8, .8, (30, 0, 80)), ("cote", -90, 6), ("dos", 146, 24)))


# ================================================================== 4. Rapace coureur
def rapace():
    reset()
    commun()
    PS.GR["degats"] = .6
    peinte("peint_peau", .80, edge=.9, ao=8, bump=.9, bump_scale=.6, lo=.55, hi=1.2, genre=None)
    peinte("peint_plume", .66, edge=1.0, ao=9, bump=.35, bump_scale=.8, streak=(1, .3, .3), lo=.6, hi=1.25, genre=None)
    peinte("peint_bec", .40, edge=1.3, ao=6, bump=.6, bump_scale=.5, streak=(.35, 1, 1), lo=.5, hi=1.25, genre="pierre")
    peinte("peint_patte", .55, edge=1.1, ao=6, bump=.5, lo=.6, hi=1.2, genre=None)
    ecailles("peint_patte", 2.3, 1.0, (1, 1, 1.5), .45)
    peinte("peint_oeil", .10, lueur_=True, edge=.2, ao=2, bump=0, genre=None)
    o = []
    g = np.random.default_rng(4)
    COU = [(24, 0, 88), (38, 0, 101), (37, 0, 115), (45, 0, 126)]
    hanche, genou, jarret, cheville = np.array((-6, 13, 74.0)), np.array((11, 15, 53.0)), np.array((-14, 15, 29.0)), np.array((1, 15, 6.5))
    # ---- corps (presque tout sous les plumes)
    L = [(ell3((-8, 0, 80), (34, 18, 20)), 0), (ell3((17, 0, 82), (20, 16, 20)), 10), (ell3((-38, 0, 83), (20, 12, 13)), 10), (limb3(COU, [15, 9.0, 7.4, 8.2]), 8),
         (ell3((50, 0, 128.5), (13.5, 8.2, 9)), 5), (miy(ell3((54, 5.6, 134), (8, 3.4, 2.8))), 2.5), (miy(ell3((50, 6, 123.5), (9, 3.6, 4.5))), 3), (ell3((43, 0, 119), (5, 4, 7)), 4),
         (miy(limb3([hanche, genou], [15, 7.0])), 8), (miy(limb3([(12, 14, 87), (-6, 19, 80)], [7, 4])), 4), ("-", miy(ell3((55.5, 8.0, 130.4), (4.4, 3.0, 3.4))), 1.2)]
    v = fonds(L, 1.3, 5)
    D = ronge(v.D, v, .9, 9, 3, .9)
    corps = v.mesh(D, M["peint_peau"], 4600, 1)
    fige(tailler(corps, 3.0, .30, 28, 3))
    noir, brun = np.array((.024, .022, .028)), np.array((.070, .044, .030))
    ocre, ocref, rouge = np.array((.420, .185, .030)), np.array((.230, .085, .018)), np.array((.185, .055, .045))
    o.append(teint(corps, lambda P, N: mel(mel(noir * 1.4, brun, sstep(-.1, .3, fbm(P / 8, 3, 2))), mel(np.array((.105, .080, .078)), rouge, np.clip(gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(P[:, 1])[:, None], (55, 7, 130), (6.5, 6, 6)) * 1.1 + sstep(.1, .35, fbm(P / 3.5, 3, 6)) * .35, 0, 1)), sstep(40, 47, P[:, 0]) * sstep(111, 118, P[:, 2]))))

    def partie(P):
        x, y, z = np.asarray(P).T
        g_ = np.full(len(P), "", object)
        ja = (z < np.minimum(73, 72 - .25 * (x + 6))) & (np.abs(y) > 5.5) & (x > -27)
        g_[ja & (y > 0)], g_[ja & (y < 0)] = "JAG", "JAD"
        return g_
    eti(corps, partie)
    # ---- plumage
    def sens(P, N):
        x, y, z = P.T
        co = sstep(18, 30, x) * sstep(84, 98, z)
        cu = sstep(5, 9, np.abs(y)) * sstep(72, 64, z)
        d = np.stack([-1 + 0 * x, np.sign(y) * .06, -.22 - .5 * sstep(8, 26, x)], 1)
        d = d + ((-.45, 0, -1.0) - d) * co[:, None]
        d = d + ((-.35, 0, -1.0) - d) * cu[:, None]
        return unit(d - N * ((d * N).sum(1) * .85)[:, None])

    def ou(P):
        x, y, z = P.T
        return (1 - sstep(41, 46, x) * sstep(114, 120, z)) * np.where(z < 50, 0, 1) * (1 + 1.4 * sstep(88, 100, z))
    P, N = surface(corps, 9000, 11, ou)
    ordre = np.argsort(-P[:, 0] * .2 + g.uniform(0, 1, len(P)))
    P, N = P[ordre], N[ordre]
    petit = (P[:, 2] > 92) | ((np.abs(P[:, 1]) > 5) & (P[:, 2] < 73))
    ia, ib = np.where(~petit)[0], np.where(petit)[0]
    ia, ib = ia[espace(P[ia], 6.2)], ib[espace(P[ib], 3.9)]
    for ii, l0, l1, w0, sd in ((ia, 13, 20, 3.7, 1), (ib, 7, 12, 2.1, 2)):
        p, n = P[ii], N[ii]
        x, y, z = p.T
        col = mel(noir * 1.25, np.array((.030, .046, .060)), sstep(-.1, .25, fbm(p / 11, 2, 8)))      # reflet bleu nuit
        col = mel(col, brun, sstep(.02, .3, fbm(p / 14 + 4, 3, 3)) * .8)
        bout = mel(col * 1.9, ocref, (sstep(92, 108, z) * .75 + .55 * sstep(.05, .3, fbm(p / 9 + 2, 2, 5)) * sstep(20, -30, x)))
        col = mel(col, np.array((.180, .140, .100)), sstep(22, 32, x) * sstep(100, 88, z) * sstep(.3, .9, n[:, 0]) * .55)      # plastron clair, sali
        gg = np.random.default_rng(sd)
        o.append(eti(touffes(p, sens(p, n) + gg.normal(0, .12, p.shape), n, gg.uniform(l0, l1, len(ii)), gg.uniform(.8, 1.25, len(ii)) * w0, "peint_plume", col, bout, sd, 4, .22), partie))
    # ---- grandes plumes : queue, moignons d'aile
    for i in range(9):
        k = (i - 4) / 4
        d = unit((-1, k * .42, .16 - .22 * k * k + g.normal(0, .03)))
        c = (-52, k * 6.5, 86 - 2.5 * abs(k))
        l = 46 - 9 * abs(k) + g.uniform(-3, 3)
        q = plume_(c, d, (0, k * .5, 1), l, 6.0, [(0, noir * 1.6, 0), (.55, (.034, .044, .058), 0), (.80, ocref * .8, 0), (.88, noir, 0), (1, noir, 0)], i, .16, .10, "peint_plume", 7, .5)
        o.append(eti(q, "QUEUE"))
    for s in (1, -1):
        for i in range(8):
            k = i / 7
            c = np.array((10 - 18 * k, s * (15.5 + 3.5 * k), 88 - 5 * k))
            d = unit((-1, s * (.18 + .22 * k), -.62 + .42 * k + g.normal(0, .04)))
            q = plume_(c, d, (0, s, .45), 22 + 15 * math.sin(PI * (.25 + .6 * k)), 4.4, [(0, noir * 1.5, 0), (.6, (.030, .040, .052), 0), (1, ocref * (.4 + .7 * (i % 2)), 0)], 20 + i, .12, .16, "peint_plume", 6, .4)
            o.append(eti(q, "AIG" if s > 0 else "AID"))
    # ---- crete ocre, eventail herisse
    LC = spline([(55, 0, 135.5), (47, 0, 137.5), (39.5, 0, 131), (33.5, 0, 119), (31, 0, 107)], 19)      # du front jusque sur la nuque
    for i in range(19):
        k = i / 18
        c = LC[i] + (0, g.normal(0, 1.5), 0)
        t_ = unit(LC[min(i + 1, 18)] - LC[max(i - 1, 0)])
        d = unit(t_ * (.95 - .25 * k) + np.cross((0, 1, 0), t_) * (.42 + .30 * k) + (0, g.normal(0, .20), 0))
        l = 9 + 15 * math.sin(PI * (.16 + .66 * k)) + g.uniform(-3, 3)
        q = plume_(c - d * 2, d, (g.normal(0, .3), 1, 0), l, 2.2, [(0, ocref, 0), (.35, ocre, 0), (.75, ocre * 1.25, 0), (.86, noir, 0), (1, noir, 0)], 40 + i, .12, .14 if i % 2 else -.04, "peint_plume", 6, .3)
        o.append(eti(q, "CRETE"))
    # ---- bec en hache : grand, ebreche
    h_ = lambda x, y, z: 121.6 - z                              # dessous plat
    B = [(ell3((62, 0, 126.5), (15.5, 5.6, 9.5)), 0), (limb3([(68, 0, 128), (79, 0, 125), (85, 0, 116.5), (84.4, 0, 111)], [6.6, 4.8, 2.6, .4]), 3), (ell3((60, 0, 134.5), (13, 2.0, 3.4)), 2)]
    vb = fonds(B, .62, 3)
    Db = np.maximum(vb.D, np.where(vb.X < 80, 121.4 + .02 * (vb.X - 60) ** 2 * (vb.X < 60) - vb.Z, -9))
    for x, y, r in ((71, 4.6, 1.5), (76.5, -3.8, 1.2), (65, -5.4, 1.1)):
        Db = np.maximum(Db, r - np.sqrt((vb.X - x) ** 2 + (vb.Y - y) ** 2 + (vb.Z - 121.6) ** 2))
    Db = np.maximum(Db, 1.0 - np.sqrt(((vb.X - 66) / 2.2) ** 2 + ((np.abs(vb.Y) - 5.0) / 1.2) ** 2 + ((vb.Z - 129.5) / .9) ** 2) * 1.0)
    bec = vb.mesh(ronge(Db, vb, .35, 4, 5, .5), M["peint_bec"], 1500, 1)
    vm = fonds([(limb3([(48, 0, 119.5), (62, 0, 117.6), (75, 0, 118.8), (80, 0, 119.4)], [5.4, 4.6, 3.0, .6]), 0)], .62, 3)
    Dm = np.maximum(vm.D, vm.Z - (120.4 - .5 * np.exp(-((vm.X - 70) / 3) ** 2)))
    mach = vm.mesh(ronge(Dm, vm, .3, 4, 8, .4), M["peint_bec"], 700, 1)
    corne = np.array((.170, .130, .085))
    for q, nm in ((bec, "TETE"), (mach, "MACH")):
        tailler(q, 2.6, .4, 24, 5)
        teint(q, lambda P, N: mel(mel(mel(corne * 1.5, np.array((.050, .040, .036)), sstep(64, 84, P[:, 0] + 3 * fbm(P / 4, 2, 3))), np.array((.30, .105, .040)), sstep(60, 53, P[:, 0]) * .8), (.030, .022, .020), sstep(.12, .35, fbm(P * (.4, 1, 1) / 2.4, 3, 7)) * .7))
        setV(q, (getV(q) - (48, 0, 122)) * (1.14, 1.10, 1.16) + (48, 0, 122))
        o.append(eti(fige(q), nm))
    o.append(eti(net(teint(H.blob((58, 0, 120.8), (13, 3.6, 1.3), "peint_peau", sub=2), (.150, .020, .024)), 0), "TETE"))
    lg = tuyaux([(spline([(48, 0, 120.4), (62, 0, 120.8), (71, 0, 120.9)], 5), [1.8, 1.8, .4], (.20, .035, .05), (.26, .05, .07))], "peint_peau", 6)
    o.append(eti(lg, "MACH"))
    for s in (1, -1):
        c, n = np.array((55.0, s * 6.4, 130.6)), unit((.42, s, .10))
        b = H.blob(tuple(c), (3.5, 3.5, 3.5), "peint_oeil", sub=3)
        an = lambda P, c=c, n=n: np.linalg.norm((P - c) - np.outer((P - c) @ n, n), axis=1) + 9 * ((P - c) @ n < 0)
        teint(b, lambda P, N, an=an: mel(mel((.95, .50, .05), (.60, .13, .015), sstep(1.4, 2.5, an(P))), (.005, .004, .004), np.maximum(sstep(1.25, 1.0, an(P)), sstep(2.6, 2.9, an(P)))), lambda P, N, an=an: .45 * sstep(1.0, 1.3, an(P)) * sstep(2.8, 2.4, an(P)))
        o.append(eti(fige(net(b, 0)), "TETE"))
        q = cordon([(47, s * 8.2, 134.6), (54, s * 8.6, 134.2), (60.5, s * 6.0, 131.6), (64, s * 4.0, 130.6)], [1.2, 1.9, 1.6, .4], "peint_peau", rouge * .55, 6, 9, 3)      # arcade froncee
        o.append(eti(q, "TETE"))
        for i, (z, l) in enumerate(((113.5, 8.5), (115, 6))):  # barbillons
            X = [(51 - 3 * i, s * 3.0, z + 3.5), (52 - 3 * i, s * 4.2, z), (51.5 - 3 * i, s * 4.0, z - l)]
            o.append(eti(cordon(X, [1.4, 1.8, 1.4, .4], "peint_peau", (.105, .070, .068), 6, 6, i), "TETE"))
    # ---- longues pattes ecailleuses
    pt = [(limb3([genou + (-1, 0, 1), (genou + jarret) / 2 + (1.0, 0, 0), jarret], [6.4, 4.6, 3.7]), 0), (ell3(tuple(jarret + (-1.4, 0, .4)), (4.6, 4.0, 4.8)), 2), (limb3([jarret, (jarret + cheville) / 2, cheville], [3.6, 3.0, 3.6]), 1.5)]
    griffes = []
    for dx, dy, r, l in ((21, .5, 2.9, 7), (16, 10.5, 2.6, 6), (14, -8.5, 2.7, 0), (-11, -2, 2.2, 5)):
        b = cheville + (0, 0, -1)
        e_ = np.array((cheville[0] + dx, 15 + dy, 2.3 if l else 8.0))
        m_ = (b + e_) / 2 + (0, 0, 1.6 if l else 2.6)
        pt += [(limb3([b, m_, e_], [3.2, r, r * .92]), 1.6), (ell3(tuple(m_ + (0, 0, -.8)), (r * 1.25, r * 1.2, r * 1.05)), 1), (ell3(tuple(e_), (r * 1.15, r * 1.1, r * 1.0)), 1)]
        u = unit(np.array((dx, dy, 0.0)))
        if l:
            griffes.append([e_ + u * 1.0 + (0, 0, .6), e_ + u * l * .6 + (0, 0, 1.0), e_ + u * l * 1.05 + (0, 0, -1.9)])
        else:                                                   # l'ergot dresse, en faucille
            griffes.append([e_ + (0, 0, .5), e_ + u * 6 + (0, 0, 6.5), e_ + u * 13 + (0, 0, 3.5), e_ + u * 13.5 + (0, 0, -3.5)])
    vp = fonds(pt, .75, 3)
    pat = vp.mesh(ronge(vp.D, vp, .35, 4, 5, .4), M["peint_patte"], 2300, 1)
    tailler(pat, 2.2, .3, 26, 5)
    P = getV(pat)
    P[:, 2] = np.maximum(P[:, 2], 0)
    setV(pat, P)
    teint(pat, lambda P, N: mel(mel((.205, .125, .050), (.080, .058, .042), sstep(-.1, .25, fbm(P / 5, 3, 6))), (.040, .034, .032), sstep(12, 3, P[:, 2]) * .6 + sstep(44, 54, P[:, 2]) * .5))
    pat = [fige(pat)]
    for i, q in enumerate(griffes):
        X = spline(q, 7)
        r = 2.0 if i != 2 else 2.4
        c_ = tuyaux([(X, [r, r * .85, r * .5, .12], (.060, .048, .042), (.260, .210, .150))], "peint_bec", 6, 60)
        P = getV(c_)
        P[:, 2] = np.maximum(P[:, 2], .1)
        setV(c_, P)
        pat.append(c_)
    for q in o:                                                # hautes pattes : le corps monte, les tarses s'etirent
        setV(q, getV(q) + (0, 0, 8))
    for q in pat:
        setV(q, getV(q) * (1, 1, 61 / 53))
        o += [eti(q, "JAG"), eti(reflet(q), "JAD")]
    # ---- une fleche brisee, vieille blessure ; bague de cuir et plume de quelqu'un
    d, p0 = unit((-.35, .75, .62)), np.array((-24.0, 13, 100))
    o.append(eti(tuyaux([(np.array([p0 - d * 5, p0 + d * 9, p0 + d * 17]), [.9, .85, .8], (.150, .100, .060), (.210, .150, .090))], "peint_bec", 6), ""))
    o.append(eti(epines([p0 + d * 17] * 3, [d + (.2, 0, .1), d + (-.1, .2, 0), d + (0, -.2, .2)], (4, 2.6, 3.2), .55, "peint_bec", (.21, .15, .09), (.33, .25, .16), 3, 2, 0), ""))
    finir(o, "SM_C_Rapace", 29500, 1024, pied=(0, 200, .55), az=-32, el=18, vues=(("jeu", -38, 34), ("face", -28, 6, .60, (30, 0, 105)), ("cote", -90, 4), ("dos", 146, 24)))


# ================================================================== 5. Crabe lanternier
CRABE_P = [((19, 27, 27), (37, 48, 43), (51, 61, 21), (57, 67, 0)), ((7, 31, 27), (13, 55, 47), (18, 70, 23), (20, 75.5, 0)), ((-6, 31, 27), (-12, 54, 46), (-18, 69, 23), (-20, 74.5, 0)), ((-18, 26, 27), (-33, 45, 41), (-46, 58, 20), (-51, 64, 0))]


def crabe():
    reset()
    commun()
    PS.GR["degats"] = .7
    peinte("peint_carapace", .42, edge=1.1, ao=11, bump=.8, bump_scale=.45, lo=.55, hi=1.3, genre=None)
    peinte("peint_pierre", .78, lueur_=True, edge=1.1, ao=9, bump=.9, bump_scale=.4, lo=.55, hi=1.25, genre="pierre")
    peinte("peint_mousse", .92, edge=.7, ao=8, bump=.5, genre=None)
    peinte("peint_poil", .80, edge=.6, ao=5, bump=.1, genre=None)
    lueur("flamme", (.72, 1.0, .30), 1.0, lo=.6, hi=1.6)
    lueur("coeur", (1.0, .95, .62), 1.0)
    o = []
    g = np.random.default_rng(7)
    brun, rouille, sombre_, pale = np.array((.105, .062, .034)), np.array((.250, .092, .030)), np.array((.036, .034, .026)), np.array((.300, .235, .150))
    mo, moc = np.array((.048, .080, .018)), np.array((.120, .165, .040))
    # ---- carapace
    L = [(ell3((-2, 0, 30), (30, 38, 14.5)), 0), (ell3((14, 0, 31), (18, 28, 10)), 8), (ell3((-1, 0, 23), (26, 31, 11)), 6), (miy(ell3((4, 18, 39), (13, 11, 6.5))), 5), (ell3((-14, 0, 40), (12, 13, 6)), 5), (ell3((12, 0, 40), (10, 9, 5)), 5)]
    for (x, y), l in (((26, 21), 6), ((20, 29), 7), ((11, 35.5), 7.5), ((0, 38), 5)):
        L.append((miy(limb3([(x - 3, y - 3, 31.5), (x + l * .55, y + l * .72, 33.5)], [4.5, .5])), 2.5))
    L += [(miy(limb3([(28, 4, 34), (34, 5.5, 34.5)], [3.0, .5])), 2), ("-", miy(ell3((31, 9.5, 36), (6, 4.5, 4.5))), 2)]
    v = fonds(L, .95, 4)
    D = ronge(v.D, v, 1.3, 10, 3, 1.0)
    corps = v.mesh(D, M["peint_carapace"], 4800, 1)
    relief(corps, .7, 4, 4, 3, .5, 6)
    fige(tailler(corps, 3.4, .35, 28, 3))

    def coque_(P, N):
        x, y, z = P.T
        c = mel(brun, rouille, sstep(-.05, .28, fbm(P / 13, 3, 4)) * .8)
        c = mel(c, sombre_, sstep(.1, .35, fbm(P / 7 + 4, 3, 9)) * .75)
        c = mel(c, pale, sstep(-.1, -.6, N[:, 2]) * .8)
        c = mel(c, rouille * 1.4, sstep(33, 41, np.abs(y)) * .7)
        return mel(c, mo, sstep(.35, .9, N[:, 2] + .5 * fbm(P / 8, 3, 6)) * sstep(36, 43, z) * .85)
    o.append(eti(teint(corps, coque_), ""))
    P, N, R = seme(corps, [(2.0, 3.2, 14), (1.1, 1.9, 34)], 6, lambda P: sstep(30, 37, P[:, 2]), 1.35, 4000)
    o.append(eti(net(galets(P, N, R, mel(rouille * 1.3, pale, g.random(len(P)) * .7), "peint_carapace", 5, .6, .35, 6), 60), ""))
    # ---- la lanterne de pierre, plantee de travers
    X0 = np.array((-4.0, 0, 41))
    Rl = (7, -6, 14)
    pl = []
    B = [(box((0, 0, 1.0), (17.5, 17, 5.0), 1.8), 0), (box((0, 0, 9.5), (10, 10, 5), 2.2), 2.5), (box((0, 0, 15.8), (15, 15, 2.7), 1.4), 1.2), (box((0, 0, 26), (12, 12, 8.6), 1.6), 1.0),
         (box((0, 0, 36.4), (20, 20, 2.1), 1.4), 1.0), (box((0, 0, 39.6), (14.5, 14.5, 2.6), 2), 4), (box((0, 0, 43.5), (8.6, 8.6, 3), 2), 5), (ell3((0, 0, 50), (4.8, 4.8, 5.4)), 1.5),
         ("-", box((0, 0, 26), (8.6, 8.6, 7.6), 1.0), .4), ("-", box((0, 0, 26.2), (24, 5.4, 5.6), 2.4), .8), ("-", box((0, 0, 26.2), (5.4, 24, 5.6), 2.4), .8),
         ("-", ell3((19, 19, 36), (9, 8, 8)), 1.5), ("-", ell3((-20, 9, 38), (4, 5, 4)), 1.0), ("-", ell3((17, -17, 2), (6, 6, 5)), 1.5)]
    for s in (1, -1):                                          # coins releves, sillons du socle
        for q in (1, -1):
            B.append((ell3((s * 17.5, q * 17.5, 38.2), (4.4, 4.4, 2.6)), 2.5) if (s, q) != (1, 1) else (ell3((0, 0, 40), (3, 3, 3)), 1))
    B.append(("-", (lambda x, y, z: np.sqrt((np.maximum(np.abs(x) - 0, np.abs(y)) - 17.6) ** 2 + (z - 2.2) ** 2) - 1.0, np.array((-20, -20, 0)), np.array((20, 20, 5))), .5))
    vl = fonds(B, .72, 3)
    lan = vl.mesh(ronge(vl.D, vl, .9, 7, 8, .9), M["peint_pierre"], 5200, 1)
    relief(lan, .35, 2.6, 6, 3, .3, 4)
    tailler(lan, 2.6, .4, 26, 5)
    gris, gris2 = np.array((.165, .165, .150)), np.array((.085, .088, .086))
    fl = np.array((0, 0, 26.0))

    def grav(P):                                               # clarte de la flamme sur les parois du dedans
        return np.clip(1.25 - np.abs(P - fl).max(1) / 9.4, 0, .28) / .28

    def roche(P, N):
        c = mel(gris * 1.15, gris2, sstep(-.1, .25, fbm(P / 7, 3, 3)))
        c = mel(c, (.250, .215, .150), sstep(.12, .34, fbm(P / 5 + 3, 3, 8)) * .6)          # lichen
        m = sstep(.2, .75, N[:, 2] + .55 * fbm(P / 6, 3, 5)) * sstep(30, 38, P[:, 2]) + .8 * sstep(.45, .8, N[:, 2] + .4 * fbm(P / 5, 2, 2)) * sstep(8, 2, P[:, 2]) + sstep(.1, .35, fbm(P / 6 + 9, 3, 4)) * .5
        return mel(mel(c, mo * 1.1, m), (.62, .85, .24), grav(P) * .9)
    teint(lan, roche, lambda P, N: grav(P) * .55)
    pl.append(fige(lan))
    q = H.blob((0, 0, 24.5), (4.6, 4.6, 6.2), "flamme", sub=2)
    pl.append(net(q, 0))
    pl.append(net(H.blob((0, 0, 23.0), (2.6, 2.6, 3.6), "coeur", sub=2), 0))
    pl.append(eti(net(teint(tour([(4.8, 18.0), (6.6, 19.6), (6.4, 20.6), (5.0, 20.0), (.01, 19.4)], 10, "peint_pierre", angle=40), (.09, .075, .05)), 40), ""))
    P, N = surface(lan, 3000, 5, lambda P: (P[:, 2] > 37.5) * 1.0 + (P[:, 2] < 7) * .3)
    k = espace(P, 3.0)
    k = k[N[k][:, 2] > .15][:135]
    pl.append(brins(P[k] - N[k] * .4, unit(N[k] + g.normal(0, .5, (len(k), 3))), g.uniform(1.8, 4.2, len(k)), g.uniform(.9, 1.6, len(k)), mo * .6, moc, "peint_mousse", .25, 3, 3, .5, (1, .9, .05)))
    a = g.uniform(0, TAU, 30)                                  # mousse qui pend du toit
    s_ = np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a)))
    p = np.stack([19.0 * np.cos(a) / s_, 19.0 * np.sin(a) / s_, 35.6 + 0 * a], 1)
    p = p[~((p[:, 0] > 11) & (p[:, 1] > 11))]
    pl.append(eti(brins(p, np.array([[x * .02, y * .02, -1] for x, y, z in p]), g.uniform(3.5, 10, len(p)), g.uniform(.8, 1.5, len(p)), mo * .7, moc * .9, "peint_mousse", .1, 4, 5, .3), "P5"))
    # un petit escargot sur le toit
    e_ = np.linspace(0, 11, 26)
    r_ = 3.6 * np.exp(-e_ * .19)
    pl.append(net(teint(tube(np.stack([9 + r_ * np.cos(e_), -8 + .9 * e_ * .16, 43.6 + r_ * np.sin(e_)], 1), r_ * .56 + .1, 6, M["peint_carapace"]), lambda P, N: mel((.36, .235, .12), (.13, .066, .035), sstep(-.1, .2, fbm(P / 1.6, 2, 3)))), 60))
    pl.append(net(teint(tube(spline([(4.6, -8, 41.2), (9, -8, 40.0), (14.5, -8.2, 39.2), (16.6, -8.2, 41.0)], 8), [.3, 1.2, 1.5, 1.5, 1.3, 1.2, 1.0, .5], 6, M["peint_carapace"]), (.19, .150, .100)), 60))
    for q in pl:
        nm = "P5" if "anim" in q.data.color_attributes and get_col(q, "anim")[0, 1] > .2 else "LANT"
        pose_(q, Rl, tuple(X0))
        o.append(eti(q, nm))
    # ---- cordes : elles tiennent la lanterne a la carapace
    from mathutils import Euler, Vector
    Me = Euler([math.radians(q) for q in Rl]).to_matrix()
    wl = lambda x, y, z: np.array(Me @ Vector((x, y, z))) + X0
    a = np.linspace(0, TAU, 17)
    for z, k in ((8.2, 1.0), (11.0, 1.03)):
        s_ = np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))) ** .75
        o.append(eti(tuyau(np.array([wl(11.6 * k * c / q, 11.6 * k * s / q, z) for c, s, q in zip(np.cos(a), np.sin(a), s_)]), 1.25, "corde", 6), "LANT"))
    for (x, y), (ex, ey, ez) in zip(((11, 9), (11, -9), (-10, 10), (-11, -9)), ((23, 24, 31), (23, -24, 31), (-20, 28, 29), (-21, -27, 29))):
        b = wl(x, y, 9.5)
        m_ = (b + (ex, ey, ez)) / 2
        d_ = float(v.at(D, m_[None])[0])
        m_ = m_ + (0, 0, max(0, 1.5 - d_))
        P = spline([b, m_, (ex, ey, ez + 1.5), (ex * 1.02, ey * 1.03, ez - 6), (ex * .6, ey * .7, ez - 14)], 13)
        for i in range(len(P)):
            for _ in range(3):
                d_ = float(v.at(D, P[i][None])[0])
                if d_ < 1.0 and i > 1:
                    P[i] = P[i] + unit(P[i] - (0, 0, 27)) * (1.1 - d_)
        o.append(eti(tuyau(P, 1.15, "corde", 6), ""))
        o.append(eti(net(H.blob(tuple(P[7]), (2.4, 2.4, 2.4), "corde", sub=1), 30), ""))
    # ---- yeux sur tiges, bouche, antennes
    for s in (1, -1):
        nm = "P6" if s > 0 else "P7"
        o.append(eti(cordon([(28, s * 9, 35), (32, s * 10.5, 41), (33.5, s * 11.5, 47)], [2.3, 1.7, 2.2], "peint_carapace", rouille, 7, 6, s, .1), nm))
        c = np.array((34.2, s * 11.8, 49.2))
        q = H.blob(tuple(c), (3.5, 3.4, 4.2), "peint_carapace", sub=2)
        o.append(eti(net(teint(q, lambda P, N, c=c: mel((.014, .012, .014), (.30, .22, .10), sstep(-.3, -1.4, P[:, 2] - c[2]) * .8)), 0), nm))
        o.append(eti(net(H.blob(tuple(c + (2.4, s * .4, 1.9)), (.9, .9, .9), "coeur", sub=1), 0), nm))
        q = H.blob((33.5, s * 3.4, 25.5), (2.2, 3.0, 6.2), "peint_carapace", (s * 6, 12, 0), 2)
        o.append(eti(net(teint(q, lambda P, N: mel(pale, rouille, sstep(24, 31, P[:, 2]))), 30), "BARBE"))
        o.append(eti(cordon([(32, s * 5, 32), (42, s * 8, 38), (50, s * 13, 37), (57, s * 17, 33)], [.9, .6, .4, .1], "peint_carapace", rouille * .8, 5, 8, s), nm))
    # ---- huit pattes
    for i, (h, k, c, b) in enumerate(CRABE_P):
        h, k, c, b = (np.array(q, float) for q in (h, k, c, b))
        L_ = []
        L_.append(cordon([h, h + (k - h) * .45 + (0, 0, 1.5), k], [3.2, 5.6, 5.2, 3.2], "peint_carapace", rouille * .7, 7, 7, i, .1, brun * 1.1, 50))
        L_.append(cordon([k, k + (c - k) * .5 + (.6, 1.2, .6), c], [3.0, 4.3, 3.7, 2.4], "peint_carapace", rouille * .9, 7, 7, i + 5, .1, brun * .9, 50))
        L_.append(cordon([c, c + (b - c) * .5 + (.6, 1.4, 0), b + (0, 0, .2)], [2.3, 2.7, 1.8, .4], "peint_carapace", rouille * 1.2, 6, 6, i + 9, 0, sombre_, 50))
        L_.append(net(teint(H.blob(tuple(k), (3.9, 3.9, 3.9), "peint_carapace", sub=1), rouille * 1.5), 30))
        t = np.array([.35, .6, .85])
        e_ = unit(np.cross(k - h, np.cross((0, 0, 1), k - h)))
        L_.append(epines(h + (k - h) * t[:, None] + e_ * 4.4, [e_ + unit(k - h) * .8] * 3, 3.6, 1.1, "peint_carapace", rouille, pale, 4, i, .1))
        pp = np.array([c + (b - c) * u for u in g.uniform(0, .75, 9)])
        L_.append(brins(pp, unit(g.normal(0, .8, (9, 3)) + (b - c) / 20), g.uniform(3, 5.5, 9), .5, (.07, .045, .02), (.22, .15, .06), "peint_poil", .1, 3, i, .4, (1, .8, .05)))
        for q in L_:
            o += [eti(q, "BA BB BC BD".split()[i]), eti(reflet(q), "BE BF ECH FIX".split()[i])]
    # ---- pinces : une grosse, une petite
    for s, e in ((1, 1.22), (-1, .92)):
        nm, nd = ("BRG", "PIG") if s > 0 else ("BRD", "PID")
        ep, co, po = np.array((24.0, s * 21, 27)), np.array((37.0, s * 43, 31)), np.array((51.0, s * 39, 25))
        o.append(eti(cordon([ep, (ep + co) / 2 + (0, 0, 2), co], [3.6 * e, 5.6 * e, 6.0 * e, 4.0 * e], "peint_carapace", rouille * .7, 8, 7, 3, .1, brun, 50), nm))
        o.append(eti(net(teint(H.blob(tuple(co), (4.8 * e,) * 3, "peint_carapace", sub=2), rouille * 1.4), 30), nm))
        o.append(eti(cordon([co, (co + po) / 2 + (1, s * 1.5, .5), po], [4.0 * e, 5.6 * e, 5.0 * e, 3.6 * e], "peint_carapace", rouille * .9, 8, 6, 6, .1, brun, 50), nm))
        pf = [(ell3((11, 0, 0), (14, 6.6, 9.4)), 0), (limb3([(17, 0, -4), (29, .5, -5.5), (38, 0, -1.4)], [5.4, 3.6, .8]), 3)] + [(ell3((x, 0, z), (1.6, 1.5, 1.6)), .8) for x, z in ((24, -1.6), (28.5, -2.0), (33, -1.8))]
        mf = [(limb3([(15, 0, 5.5), (26, .3, 9.0), (34, .2, 6.5), (38.5, 0, 1.4)], [4.4, 3.7, 2.5, .7]), 0)] + [(ell3((x, 0, z), (1.5, 1.4, 1.5)), .8) for x, z in ((23, 5.0), (27.5, 5.3), (32, 4.4))]
        for F_, nn, tr in ((pf, nm, 1500), (mf, nd, 650)):
            vp = fonds(F_, .62, 3)
            q = vp.mesh(ronge(vp.D, vp, .45, 5, 4 + s, .5), M["peint_carapace"], tr, 1)
            tailler(q, 2.4, .35, 26, 4)
            teint(q, lambda P, N: mel(mel(mel(rouille, brun, sstep(-.1, .25, fbm(P / 6, 3, 5)) * .8), pale, sstep(-.2, -.8, N[:, 2]) * .4), (.030, .024, .022), sstep(27, 35, P[:, 0] + 3 * fbm(P / 5, 2, 2)) * .9))
            pose_(q, (0, 14, -s * 34), tuple(po), e)
            o.append(eti(fige(q), nn))
        q = galets([(8, s * 5.6, 4), (13, s * 6.0, 1), (6, s * 5.4, -2), (16, s * 4.6, 6)], [(0, s, .3)] * 4, (1.7, 1.4, 1.2, 1.1), np.tile(pale * .8, (4, 1)), "peint_carapace", 3, .8, .3, 6)
        o.append(eti(pose_(q, (0, 14, -s * 34), tuple(po), e), nm))
    # ---- mousse et herbes d'eau sur la carapace
    P, N = surface(corps, 3000, 15, lambda P: sstep(34, 40, P[:, 2]))
    k = espace(P, 3.4)[:110]
    o.append(eti(brins(P[k] - N[k] * .4, unit(N[k] + g.normal(0, .5, (len(k), 3))), g.uniform(1.8, 4.2, len(k)), g.uniform(.9, 1.5, len(k)), mo * .6, moc, "peint_mousse", .25, 3, 8, .5, (1, .9, .05)), ""))
    P, N = surface(corps, 1500, 25, lambda P: (P[:, 0] < -10) * (P[:, 2] > 28) * (P[:, 2] < 38))
    k = espace(P, 4)[:16]
    o.append(eti(brins(P[k], unit(N[k] * .6 + (-.4, 0, -.2)), g.uniform(9, 19, len(k)), g.uniform(1.1, 1.8, len(k)), (.035, .055, .016), (.110, .135, .036), "peint_mousse", .5, 5, 9, .25), "P8"))
    finir(o, "SM_C_Crabe", 28500, 1024, pied=(0, 200, .55), az=-32, el=24, vues=(("jeu", -38, 34), ("face", -22, 10, .75, (5, 0, 48)), ("cote", -90, 6), ("dos", 146, 24)))


# ================================================================== 6. Vouivre
def veines(nom, taille, sombre=.45, relief_=.6):
    """Reseau de veines sombres et un peu saillantes dans une peau fine."""
    k, p = CP._noeuds(nom)
    co, mp = k.n("TexCoord"), k.n("Mapping")
    k.l(co.outputs["Object"], mp.inputs[0])
    mp.inputs["Scale"].default_value = (1 / taille,) * 3
    nz = k.n("TexNoise")
    k.l(mp.outputs[0], nz.inputs["Vector"])
    nz.inputs["Scale"].default_value = 1.7
    ad = k.n("VectorMath", operation="MULTIPLY_ADD")
    k.l(nz.outputs["Color"], ad.inputs[0])
    ad.inputs[1].default_value = (.9, .9, .9)
    k.l(mp.outputs[0], ad.inputs[2])
    c = p["C"]
    b = next(x for x in k.t.nodes if x.type == "BUMP")
    h = k.math("MULTIPLY", b.inputs["Height"].links[0].from_socket, .4)
    for e, f in ((1.0, 1.0), (3.1, .5)):
        v = k.n("TexVoronoi", feature="DISTANCE_TO_EDGE")
        k.l(ad.outputs[0], v.inputs["Vector"])
        v.inputs["Scale"].default_value = e
        m = k.ramp(v.outputs["Distance"], .055, .0)
        c = k.mix(k.math("MULTIPLY", m, f), c, k.mix(1.0, c, (sombre,) * 3, "MULTIPLY"))
        h = k.math("ADD", h, k.math("MULTIPLY", m, relief_ * f))
    k.l(h, b.inputs["Height"])
    p["C"] = c


def panneau(A, B, nom, nu, nv, creux, bombe, ep=1.1, seed=0, dechire=.10, retour=(0, 0, -1), mat="peint_membrane", c=(.34, .34, .34)):
    """Membrane tendue entre deux lignes A(s) et B(s), s de 0 a 1 ; bord de fuite echancre et use. Place notee pour betes_val : rouge = s, alpha = t."""
    g = np.random.default_rng(seed)
    t = np.linspace(0, 1, nv)
    sm = 1 - creux * (4 * t * (1 - t)) ** .85
    q = np.interp(np.linspace(0, 7, nv), np.arange(8), g.random(8))
    sm = sm - dechire * np.clip(q - .45, 0, 1) * (t > .04) * (t < .96)
    X, S_ = np.zeros((nu, nv, 3)), np.zeros((nu, nv))
    for j_ in range(nv):
        s = np.linspace(0, 1, nu) ** .9 * sm[j_]
        X[:, j_] = A(s) * (1 - t[j_]) + B(s) * t[j_]
        S_[:, j_] = s
    du, dv = np.gradient(X, axis=0), np.gradient(X, axis=1)
    N = np.cross(du, dv)
    N = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-6)
    m = unit(N.reshape(-1, 3).mean(0))
    if m @ np.asarray(retour, float) < 0:
        N, m = -N, -m
    lar = np.linalg.norm(X[:, -1] - X[:, 0], axis=1)[:, None]
    pli_ = .035 * np.sin(S_ * 17 + 5 * t[None] + seed) + .022 * np.sin(t[None] * 21 + seed)
    X = X + N * (lar * np.sin(PI * t)[None] ** .8 * (bombe + pli_ * sstep(.1, .4, S_)))[..., None]
    n = nu * nv
    V = np.concatenate([(X + N * ep / 2).reshape(-1, 3), (X - N * ep / 2).reshape(-1, 3)])
    ii = lambda a, b: a * nv + b
    F = [(ii(a, b), ii(a + 1, b), ii(a + 1, b + 1), ii(a, b + 1)) for a in range(nu - 1) for b in range(nv - 1)]
    F += [tuple(n + q for q in f[::-1]) for f in F]
    F += [(ii(nu - 1, b), n + ii(nu - 1, b), n + ii(nu - 1, b + 1), ii(nu - 1, b + 1)) for b in range(nv - 1)]
    o = mesh("membrane", V, F, M[mat])
    bpy_normales(o)
    c = np.asarray(c, float)
    f = fbm(X.reshape(-1, 3) / 34, 3, seed)
    lum = 1.0 + .35 * f - .45 * sstep(.80, 1.0, (S_ / sm[None]).ravel()) - .32 * (np.abs(np.tile(t, nu) - .5) * 2) ** 5
    K = np.clip(c[None] * lum[:, None], .03, .8)
    teint(o, np.concatenate([K, K * .92]))
    net(o, 0)
    Q = np.zeros((2 * n, 4), np.float32)
    Q[:, 0], Q[:, 1], Q[:, 3] = np.tile(S_.ravel(), 2), ETIQ.index(nom) / 64, np.tile(np.tile(t, nu), 2)
    set_col(o, "anim", Q)
    return fige(o)


def ligne(P):
    """f(s) : points a la fraction s de la longueur d'une ligne brisee."""
    P = np.asarray(P, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return lambda s: np.stack([np.interp(np.asarray(s) * L[-1], L, P[:, k]) for k in range(3)], -1)


def vouivre():
    reset()
    commun()
    PS.GR["degats"] = .7
    peinte("peint_ecaille", .46, edge=1.1, ao=20, bump=.7, bump_scale=.3, lo=.55, hi=1.3, genre=None)
    ecailles("peint_ecaille", 8.5, 1.0, (1, 1.25, 1.25), .50)
    peinte("peint_tete", .44, edge=1.2, ao=12, bump=.8, bump_scale=.4, lo=.55, hi=1.3, genre=None)
    ecailles("peint_tete", 4.4, .8, (1, 1, 1), .55)
    peinte("peint_plaque", .40, edge=1.4, ao=10, bump=.45, bump_scale=.5, lo=.55, hi=1.35, genre=None)
    peinte("peint_corne", .50, edge=1.2, ao=9, bump=.7, streak=(1, 1, .4), lo=.5, hi=1.3, genre="pierre")
    peinte("peint_membrane", .58, team=1, edge=.7, ao=12, bump=.5, bump_scale=.4, lo=.62, hi=1.3, genre=None, cool=0)
    veines("peint_membrane", 26)
    peinte("peint_goitre", .50, team=1, edge=.7, ao=9, bump=.5, lo=.6, hi=1.3, genre=None, cool=0)
    veines("peint_goitre", 11)
    peinte("peint_gueule", .32, edge=.5, ao=10, bump=.5, genre=None)
    peinte("peint_oeil", .10, lueur_=True, edge=.2, ao=2, bump=0, genre=None)
    lueur("escarboucle", (.85, .85, .85), .85, lo=.45, hi=1.8, scale=.12, grain=.5, team=1)
    o = []
    g = np.random.default_rng(17)
    ard, ardf, ventre, brun = np.array((.078, .085, .092)), np.array((.031, .034, .040)), np.array((.240, .200, .150)), np.array((.098, .072, .052))
    corne, cornef = np.array((.235, .195, .145)), np.array((.050, .042, .038))
    COU = np.array([(60, 0, 188), (105, 0, 205), (150, 0, 243), (184, 0, 280), (208, 0, 289)], float)
    QUE = np.array([(-80, 0, 152), (-130, 0, 150), (-200, 0, 130), (-270, 0, 96), (-332, 0, 74)], float)
    EP, CO, WR = np.array((52, 46, 192.0)), np.array((5, 118, 205.0)), np.array((85, 225, 220.0))
    HA, GE, JA_, CH = np.array((-50, 34, 142.0)), np.array((-12, 47, 90.0)), np.array((-70, 48, 50.0)), np.array((-38, 48, 10.0))
    # ---- corps
    L = [(ell3((-66, 0, 150), (52, 37, 39)), 0), (ell3((-8, 0, 158), (62, 39, 42)), 22), (ell3((46, 0, 178), (54, 45, 48)), 22), (ell3((52, 0, 148), (46, 20, 32)), 16),
         (limb3(COU, [42, 32, 23.5, 18, 17.5]), 16), (limb3(QUE, [35, 27, 18, 10, 3.0]), 14),
         (miy(ell3((46, 40, 200), (34, 25, 25))), 14), (miy(ell3((38, 33, 170), (44, 22, 34))), 12), (miy(ell3((-50, 32, 138), (33, 21, 34))), 14),
         (miy(limb3([EP, (EP + CO) / 2 + (-3, 2, 4), CO], [25, 19, 14.5])), 14), (miy(ell3(tuple(CO), (15, 14, 14))), 6), (miy(limb3([CO, (CO + WR) / 2 + (-3, 3, 0), WR], [15, 13.5, 9.5])), 8), (miy(ell3(tuple(WR), (12, 12, 11))), 5),
         (miy(limb3([HA, (HA + GE) / 2 + (6, 0, 0), GE], [33, 26, 17])), 14), (miy(limb3([GE, (GE + JA_) / 2 + (-4, 0, -2), JA_], [17.5, 13, 9.5])), 8), (miy(ell3(tuple(JA_ + (-3, 0, 1)), (11, 9.5, 11))), 4), (miy(limb3([JA_, CH], [9.8, 9.5])), 4)]
    for x, z, r in ((20, 201, 9), (-20, 197, 8), (-58, 188, 8)):  # vertebres
        L.append((ell3((x, 0, z), (15, 7, r)), 8))
    v = fonds(L, 3.0, 10)
    D = ronge(v.D, v, 2.6, 30, 3, 1.8)
    corps = v.mesh(D, M["peint_ecaille"], 24000, 1)
    AX = np.concatenate([QUE[::-1], [(-30, 0, 152), (10, 0, 160)], COU])      # colonne, de la queue a la tete
    sa = np.r_[0, np.cumsum(np.linalg.norm(np.diff(AX, axis=0), axis=1))]
    Xa = np.stack([np.interp(np.linspace(0, sa[-1], 220), sa, AX[:, k]) for k in range(3)], 1)

    def le_long(P):
        P = np.asarray(P, float)
        i = np.concatenate([((q[:, None] - Xa[None]) ** 2).sum(2).argmin(1) for q in np.array_split(P, max(1, len(P) // 4000))])
        return i / 219 * sa[-1]

    def dessous(P, N, s):                                      # bande du ventre et de la gorge
        i = np.clip((s / sa[-1] * 219).astype(int), 1, 218)
        T_ = unit(Xa[i + 1] - Xa[i - 1])
        B_ = unit(np.stack([T_[:, 2], 0 * T_[:, 0], -T_[:, 0]], 1))
        return sstep(.45, .75, (N * B_).sum(1)) * (np.abs(P[:, 1]) < 40) * (((P - Xa[i]) * B_).sum(1) > 0)
    P, N = getV(corps).astype(float), getN(corps).astype(float)
    s = le_long(P)
    w = dessous(P, N, s)
    f = (s / 13.0) % 1
    setV(corps, P + N * (w * (2.4 * f - 1.2) + (1 - w) * 1.1 * fbm(P / 13, 3, 5))[:, None])
    fige(tailler(corps, 7, .22, 32, 3))

    def cuir_(P, N):
        x, y, z = P.T
        s = le_long(P)
        c = mel(ard, ardf, sstep(-.05, .28, fbm(P / 38, 3, 4)) * .8)
        c = mel(c, brun, sstep(.10, .34, fbm(P / 24 + 5, 3, 9)) * .55)
        c = mel(c, ardf, sstep(.35, .9, N[:, 2]) * .65)
        w = dessous(P, N, s)
        f = (s / 13.0) % 1
        c = mel(c, ventre * (.55 + .55 * f)[:, None] * (1 + .4 * fbm(P / 9, 2, 6))[:, None], w * .92)
        c = mel(c, ventre * .55, sstep(-.35, -.85, N[:, 2]) * (1 - w) * .5)
        cic = sstep(.80, .92, fbm(P * (1, .25, .25) / 16 + 11, 2, 31, ridged=True)) * sstep(.1, .3, fbm(P / 60, 2, 12))
        return mel(c, (.200, .135, .120), cic * .6)             # vieilles cicatrices
    o.append(teint(corps, cuir_))
    rb, rj = [27, 17, 13], [36, 20, 11, 10]

    def partie(P):
        P = np.asarray(P, float)
        x, y, z = P.T
        a = np.abs(y)
        Q = np.stack([x, a, z], 1)
        g_ = np.full(len(P), "", object)
        br = (a > 60) & (z > 150) | (pres(Q, [EP, CO, WR], rb) < 1.25) & (a > 52) & (x < 90) & (z > 160)
        ja = (z < 128 - .25 * (x + 50)) & (a > 16) & (x < 40)
        for q, k in ((br, "BR"), (ja, "JA")):
            g_[q & (y > 0)], g_[q & (y < 0)] = k + "G", k + "D"
        return g_
    eti(corps, partie)
    # ---- pieds et serres
    pied, gr = [(limb3([JA_, (JA_ + CH) / 2 + (-2, 0, 0), CH], [9.6, 8.6, 9.6]), 0), (ell3(tuple(CH + (0, 0, -1)), (12, 12, 8.5)), 4)], []
    for (dx, dy), r, l in (((40, 1), 7.2, 17), ((34, 17), 6.6, 15), ((34, -16), 6.6, 15), ((-27, -3), 5.8, 13)):
        b, u = CH + (0, 0, -1), unit(np.array((dx, dy, 0.0)))
        e_ = np.array((CH[0] + dx, CH[1] + dy, 5.6))
        m_ = (b + e_) / 2 + (0, 0, 4.0)
        pied += [(limb3([b, m_, e_], [8.5, r, r]), 3), (ell3(tuple(m_ + (0, 0, -2)), (r * 1.25, r * 1.15, r * 1.1)), 2), (ell3(tuple(e_), (r * 1.2, r * 1.12, r)), 2)]
        gr.append([e_ + u * 3 + (0, 0, 2.5), e_ + u * (l * .55) + (0, 0, 4.5), e_ + u * l + (0, 0, 1.0), e_ + u * l * 1.18 + (0, 0, -5.0)])
    vp = fonds(pied, 1.35, 5)
    pat = vp.mesh(ronge(vp.D, vp, 1.0, 9, 5, 1.0), M["peint_tete"], 3000, 1)
    tailler(pat, 4, .3, 28, 5)
    P = getV(pat)
    P[:, 2] = np.maximum(P[:, 2], 0)
    setV(pat, P)
    teint(pat, lambda P, N: mel(mel(ard, ardf, sstep(-.1, .25, fbm(P / 9, 3, 6))), brun * 1.3, sstep(16, 4, P[:, 2]) * .6))
    pr_ = [(fige(pat), "PIG")]
    for i, q in enumerate(gr):
        X = spline(q, 7)
        c_ = tuyaux([(X, [5.6, 5.0, 3.0, .25], cornef, corne)], "peint_corne", 8, 60)
        P = getV(c_)
        P[:, 2] = np.maximum(P[:, 2], .1)
        setV(c_, P)
        pr_.append((c_, "PIG"))
    # ---- mains : le poignet marche au sol, trois griffes
    mn, gm = [(ell3(tuple(WR + (3, 0, -5)), (12.5, 12, 11)), 0)], []
    for (dx, dy), r, l in (((27, -2), 6.4, 17), ((22, 13), 5.8, 15), ((20, -16), 5.8, 15)):
        b, u = WR + (4, 0, -7), unit(np.array((dx, dy, 0.0)))
        e_ = np.array((WR[0] + dx, WR[1] + dy, WR[2] - 11.0))
        mn += [(limb3([b, (b + e_) / 2 + (0, 0, 3), e_], [8, r, r]), 3), (ell3(tuple(e_), (r * 1.2, r * 1.12, r)), 2)]
        gm.append([e_ + u * 3 + (0, 0, 2), e_ + u * (l * .55) + (0, 0, 3.5), e_ + u * l, e_ + u * l * 1.16 + (0, 0, -5.4)])
    vm = fonds(mn, 1.35, 5)
    mm_ = vm.mesh(ronge(vm.D, vm, .9, 9, 8, .9), M["peint_tete"], 1500, 1)
    tailler(mm_, 4, .3, 28, 5)
    P = getV(mm_)
    P[:, 2] = np.maximum(P[:, 2], WR[2] - 16)
    setV(mm_, P)
    teint(mm_, lambda P, N: mel(mel(ard, ardf, sstep(-.1, .25, fbm(P / 9, 3, 7))), brun * 1.3, sstep(WR[2] - 4, WR[2] - 14, P[:, 2]) * .6))
    pr_.append((fige(mm_), "AVG"))
    for q in gm:
        pr_.append((tuyaux([(spline(q, 7), [5.0, 4.6, 2.7, .25], cornef, corne)], "peint_corne", 8, 60), "AVG"))
    # ---- doigts de l'aile
    DO = [[WR, np.array((95, 340, 238.0)), np.array((58, 456, 236.0))], [WR, np.array((8, 326, 230.0)), np.array((-80, 414, 210.0))], [WR, np.array((-26, 272, 214.0)), np.array((-132, 320, 184.0))]]
    LD = []
    for i, q in enumerate(DO):
        X = np.concatenate([np.linspace(q[0], q[1], 8), np.linspace(q[1], q[2], 8)[1:]])
        X = X + unit(np.cross(q[2] - q[0], (0, 0, 1)))[None] * (4 * np.sin(np.linspace(0, TAU, 15)))[:, None]
        X = X + np.array((0, 0, 1.0))[None] * (5 * np.sin(np.linspace(0, PI, 15)))[:, None]
        LD.append(ligne(X))
        R_ = np.array([9.5, 7.2, 5.8, 5.3, 5.2, 5.4, 6.4, 7.6, 6.2, 4.6, 4.0, 3.4, 2.8, 2.0, .5]) * (1.0, .92, .85)[i]
        d_ = tuyaux([(X, R_, ard * .9, ardf * 1.3)], "peint_plaque", 8, 60)
        relief(d_, .5, 6, i, 3, .4, 7)
        o1 = "P%d" % (i + 1)
        A_ = get_col(d_, "tt")[:, 0]
        for q_, s_ in ((d_, 1), (reflet(d_), -1)):
            set_col(q_, "tt", A_)
            o.append(fige(eti(q_, o1 if s_ > 0 else "P%d" % (i + 4))))
        c_ = tuyaux([(np.array([X[-1] - unit(X[-1] - X[-2]) * 2, X[-1] + unit(X[-1] - X[-2]) * 6, X[-1] + unit(X[-1] - X[-2]) * 10 + (0, 0, -4)]), [2.0, 1.6, .2], cornef, corne)], "peint_corne", 6)
        set_col(c_, "tt", np.ones(len(getV(c_)), np.float32))
        for q_, s_ in ((c_, 1), (reflet(c_), -1)):
            set_col(q_, "tt", np.ones(len(getV(q_)), np.float32))
            o.append(eti(q_, o1 if s_ > 0 else "P%d" % (i + 4)))
    # ---- membranes, couleur d'equipe
    FL = [WR + (-8, -2, 0), (WR + CO) / 2 + (-13, 4, 0), CO + (-14, 0, 0), np.array((-14, 74, 194.0)), np.array((-26, 44, 180.0)), np.array((-66, 33, 170.0)), np.array((-104, 25, 160.0))]
    memb = [(LD[0], LD[1], "BA", 17, 13, .20, .10, 1), (LD[1], LD[2], "BB", 17, 11, .16, .11, 2), (LD[2], ligne(FL), "BC", 20, 15, .15, .10, 3)]
    for A, B, nm, nu, nv, cr, bo, sd in memb:
        q = panneau(A, B, nm, nu, nv, cr, bo, 1.4, sd)
        r = reflet(q)
        Q = get_col(r, "anim")
        Q[:, 1] = ETIQ.index({"BA": "BD", "BB": "BE", "BC": "BF"}[nm]) / 64
        set_col(r, "anim", Q)
        o += [q, fige(r)]
    BR = ligne([EP + (24, 6, 12), CO + (6, 4, 10), WR + (6, -6, 6)])                                                          # petite voile devant le coude
    DR_ = lambda s: np.array((78.0, 40, 196))[None] * (1 - np.asarray(s))[:, None] + (WR + (8, -8, 2))[None] * np.asarray(s)[:, None]
    AV_ = lambda s: BR(s) + (DR_(s) - BR(s)) * .55              # bord libre creuse, tendu vers le bras
    q = panneau(BR, AV_, "BRG", 14, 5, 0, .06, 1.4, 7, 0, c=(.20, .20, .20))
    P = getV(q)
    for q_, nm in ((q, "BRG"), (reflet(q), "BRD")):
        o.append(eti(fige(q_), nm))
    # ---- tete : longue, osseuse ; une escarboucle sertie au front
    tt = []
    Lt = [(ell3((6, 0, 3), (25, 18.5, 17)), 0), (limb3([(16, 0, 2), (48, 0, -3), (80, 0, -9)], [16.5, 12.0, 8.6]), 8), (ell3((80, 0, -6.5), (9.5, 9.6, 7.0)), 5), (miy(limb3([(10, 11, 14), (31, 12, 12), (47, 7, 5)], [6.5, 5.6, 2.2])), 4), (miy(ell3((10, 15, -5), (17, 7.5, 9.5))), 6),
          (limb3([(20, 0, 14), (50, 0, 7), (74, 0, .5)], [5, 3.4, 2.2]), 4), (miy(ell3((84, 5, .5), (5, 3.4, 3.2))), 2.5),
          ("-", miy(ell3((31, 15.5, 5.0), (8, 5, 5.0))), 2), ("-", miy(ell3((89, 5.4, -2.5), (4.4, 2.4, 2.6))), 1.2), ("-", ell3((50, 0, -17.5), (46, 9.5, 6.5)), 2), ("-", miy(ell3((48, 13.5, -1), (18, 3.5, 3))), 3), ("-", ell3((17, 0, 20.5), (9, 6.0, 4.5)), 1.5)]
    vt = fonds(Lt, 1.15, 5)
    crane = vt.mesh(ronge(vt.D, vt, 1.1, 10, 5, 1.3), M["peint_tete"], 7500, 1)
    vj = fonds([(limb3([(-2, 0, -13), (34, 0, -21.5), (72, 0, -21)], [10.5, 8.6, 6.6]), 0), (ell3((74, 0, -20), (8.5, 8.4, 6)), 4), (miy(limb3([(-4, 13, -8), (24, 10, -17)], [6, 5])), 5), ("-", ell3((46, 0, -13.2), (42, 6.4, 6.0)), 2)], 1.15, 5)
    mach = vj.mesh(ronge(vj.D, vj, .9, 9, 8, 1.0), M["peint_tete"], 3000, 1)

    def peau_t(P, N):
        c = mel(ard * 1.05, ardf, sstep(-.05, .28, fbm(P / 14, 3, 4)) * .85)
        c = mel(c, brun * 1.2, sstep(.05, .3, fbm(P / 9 + 5, 3, 9)) * .5)
        c = mel(c, corne * .8, sstep(68, 92, P[:, 0]) * .55 + sstep(-.3, -.9, N[:, 2]) * .45)
        ded = (np.abs(P[:, 1]) < 9.5) * sstep(-9.5, -12, P[:, 2]) * sstep(-20.5, -17, P[:, 2]) * (P[:, 0] > 2) * (P[:, 0] < 90) * (np.abs(N[:, 2]) > .3)
        return mel(c, (.115, .022, .026), ded)
    for q, nm in ((crane, "TETE"), (mach, "MACH")):
        relief(q, .5, 5, 5, 3, .5, 7)
        tailler(q, 4.2, .32, 26, 5)
        teint(q, peau_t)
        tt.append(eti(fige(q), nm))
    tt.append(eti(net(teint(H.blob((22, 0, -12.5), (24, 8.5, 4), "peint_gueule", sub=3), (.105, .016, .020)), 0), "TETE"))
    tt.append(eti(tuyaux([(spline([(8, 0, -15), (34, 0, -14.6), (56, 0, -14.2), (68, 0, -12.6)], 9), [5.4, 5.6, 4.2, .6], (.150, .030, .040), (.230, .050, .060))], "peint_gueule", 8), "MACH"))
    for i in range(24):                                        # crocs
        s = 1 if i % 2 else -1
        k = (i // 2) / 11
        if g.random() < .12:
            continue
        a = PI * .5 * (1 - min(1, max(0, (k - .82) / .18)))
        x = 26 + 60 * min(k, .86) / .86 + 3.4 * max(0, k - .86) / .14
        y = s * (9.4 - 2.2 * k) * (1 if k < .86 else .55)
        h = g.uniform(4.5, 7.5) + 6.0 * math.exp(-((k - .78) / .07) ** 2) + 3 * math.exp(-((k - .35) / .08) ** 2)
        tt.append(eti(epines([(x, y, -9.6 - .8 * k)], [(.16, s * .12, -1)], h, 1.9 if h < 9 else 2.5, "peint_corne", (.130, .095, .060), (.420, .360, .250), 6, i, .10, (-1, 0, 0)), "TETE"))
        if i % 3:
            tt.append(eti(epines([(x - 3.5, y * .92, -18.0)], [(.16, s * .16, 1)], h * .72, 1.7, "peint_corne", (.130, .095, .060), (.420, .360, .250), 6, i, .10, (-1, 0, 0)), "MACH"))
    for s in (1, -1):
        c, n = np.array((31.0, s * 12.0, 4.8)), unit((.42, s, .16))
        b = H.blob(tuple(c), (5.4, 4.6, 4.6), "peint_oeil", sub=3)
        w = unit(np.cross((0, 0, 1), n))
        h = np.cross(n, w)

        def oeil(P, N, c=c, n=n, w=w, h=h):
            q = P - c
            a, b_ = q @ w, q @ h
            r = np.hypot(a, b_)
            col = mel((.80, .62, .22), (.32, .150, .030), sstep(1.6, 3.9, r))
            return mel(col, (.004, .004, .003), np.maximum(sstep(1.0, .75, np.hypot(a / .75, b_ / 3.6)), 1.0 * (q @ n < 0)))
        teint(b, oeil, lambda P, N, c=c, n=n, w=w, h=h: .55 * ((P - c) @ n > 0) * sstep(.8, 1.2, np.hypot(((P - c) @ w) / .75, ((P - c) @ h) / 3.6)))
        tt.append(eti(fige(net(b, 0)), "TETE"))
        # cornes principales, annelees
        X = spline([(-2, s * 13, 14), (-20, s * 20, 25), (-46, s * 25, 31), (-74, s * 23, 27), (-92, s * 17, 32)], 17)
        k = np.linspace(0, 1, 17)
        R_ = np.interp(k, [0, .2, .6, .9, 1], [9.0, 7.8, 5.2, 2.4, .4]) * (1 + .07 * np.sin(np.arange(17) * 2.6))
        c_ = tuyaux([(X, R_, cornef * 1.2, corne)], "peint_corne", 9, 40)
        relief(c_, .5, 6, 3 + s, 3, .5, 7)
        tt.append(eti(c_, "TETE"))
        for (x, y, z), d, l, r in (((-6, 17, 4), (-1, .55, .22), 24, 4.4), ((-6, 17, -6), (-1, .6, -.18), 18, 3.6), ((12, 14, 15), (-.8, .35, .7), 9, 2.8), ((-10, 12, -14), (-1, .45, -.5), 13, 3.0)):
            d = unit((d[0], d[1] * s, d[2]))
            b = np.array((x, y * s, z), float)
            c_ = tuyaux([(np.array([b - d * 3, b + d * l * .4, b + d * l * .8 + (0, 0, 1.5), b + d * l * 1.05 + (0, 0, 4)]), [r, r * .8, r * .4, .2], cornef * 1.2, corne)], "peint_corne", 7, 40)
            tt.append(eti(c_, "MACH" if z < -10 else "TETE"))
        a1, a2 = ligne([(-4, s * 17, 5), (-28, s * 29, 10.5)]), ligne([(-4, s * 17, -5), (-22, s * 27, -8.5)])                # voile de joue
        q = panneau(a1, a2, "TETE", 6, 5, .25, .05, .9, 5, .1, (0, s, 0), "peint_membrane")
        tt.append(eti(q, "TETE"))
    q = H.blob((17.5, 0, 17.6), (7.4, 5.2, 5.0), "escarboucle", (0, 12, 0), 2)
    tailler(q, 3.2, 1.0, 20, 4)
    tt.append(eti(net(q, 20), "TETE"))
    a = np.linspace(0, TAU, 15)
    q = tuyaux([(np.stack([17 + 8.6 * np.cos(a), 6.3 * np.sin(a), 16.6 - 1.8 * np.cos(a)], 1), [1.7] * 15, corne * .8, corne)], "peint_corne", 6)
    tt.append(eti(q, "TETE"))
    P, N = surface(crane, 2600, 5, lambda P: (P[:, 2] > 2) * 1.0 + .5 * (P[:, 0] < 10))
    k = espace(P, 4.6)
    k = [i for i in k if np.linalg.norm(P[i] - (17, 0, 18)) > 10 and np.linalg.norm(P[i] * (1, 0, 1) + (0, abs(P[i][1]), 0) - (31, 13, 5)) > 7.5][:120]
    q = touffes(P[k], unit(np.array((-1, 0, .10)) - N[k] * (N[k] @ np.array((-1, 0, .10)))[:, None] * .9), N[k], g.uniform(6, 10, len(k)), g.uniform(2.2, 3.2, len(k)), "peint_plaque", ard * .9, brun * 1.5, 4, 4, .26)
    tt.append(eti(q, "TETE"))
    for q in tt:
        A_ = get_col(q, "anim")
        pose_(q, (0, 13, 0), (203, 0, 287), 1.06)
        set_col(q, "anim", A_)
        o.append(q)
    # ---- goitre souple sous la gorge, couleur d'equipe
    vg = fonds([(limb3([(232, 0, 256), (211, 0, 260), (190, 0, 258), (168, 0, 238), (146, 0, 214)], [4, 11, 15, 14, 6]), 0)], 1.6, 5)
    goi = vg.mesh(ronge(vg.D, vg, 1.0, 9, 4, 1.0), M["peint_goitre"], 1500, 1)
    P, N = getV(goi).astype(float), getN(goi).astype(float)
    s = le_long(P)
    setV(goi, P + N * (1.2 * np.sin(s * .9))[:, None])
    teint(goi, lambda P, N: mel((.40, .40, .40), (.20, .20, .20), sstep(-.1, .3, fbm(P / 9, 3, 5))))
    o.append(eti(fige(goi), "GORGE"))
    # ---- crete : une voile de la nuque au garrot, puis une arete d'epines, et la voile du bout de queue
    def dos(s):
        """Point et normale du dos a la distance s de la queue."""
        c = np.stack([np.interp(s, sa, AX[:, k]) for k in range(3)], -1)
        e_ = np.stack([np.interp(s + 3, sa, AX[:, k]) for k in range(3)], -1) - np.stack([np.interp(s - 3, sa, AX[:, k]) for k in range(3)], -1)
        t_ = unit(e_)
        n = unit(np.stack([-t_[..., 2], 0 * t_[..., 0], t_[..., 0]], -1))
        d = np.zeros(len(c))
        for _ in range(40):
            f = v.at(D, c + n * d[:, None])
            d = d - np.minimum(f, 6) * .9 * (np.abs(f) > .3)
        return c + n * d[:, None], n, t_

    def voile(s0, s1, n, h, nom, couche, sd):
        S_ = np.linspace(s0, s1, n)
        B_, N_, T_ = dos(S_)
        k = np.linspace(0, 1, n)
        gg = np.random.default_rng(sd)
        ep_ = (np.arange(n) % 3 == 0)
        H_ = h(k) * (1 + gg.normal(0, .04, n))
        L_ = np.where(ep_, 1.0, .74) * H_
        d = unit(N_ - T_ * couche)
        nv = 5
        X = np.stack([B_ - N_ * 3 + d * (L_ + 3)[:, None] * j_ / (nv - 1) for j_ in range(nv)], 1)
        X[:, :, 1] += (gg.normal(0, .8, n)[:, None] * np.linspace(0, 1, nv)[None] * 2)
        V = np.concatenate([(X + (0, .7, 0)).reshape(-1, 3), (X - (0, .7, 0)).reshape(-1, 3)])
        m_ = n * nv
        F = [(a * nv + b, (a + 1) * nv + b, (a + 1) * nv + b + 1, a * nv + b + 1) for a in range(n - 1) for b in range(nv - 1)]
        F += [tuple(m_ + q for q in f[::-1]) for f in F]
        F += [(a * nv + nv - 1, (a + 1) * nv + nv - 1, m_ + (a + 1) * nv + nv - 1, m_ + a * nv + nv - 1) for a in range(n - 1)]
        q = mesh("crete", V, F, M["peint_membrane"])
        bpy_normales(q)
        lum = np.tile(np.tile(np.linspace(1.15, .60, nv), n), 2) * (1 + .3 * fbm(V / 12, 2, sd))
        o.append(eti(fige(net(teint(q, np.clip(.36 * lum, .05, .7)[:, None] * np.ones(3)), 0)), nom))
        o.append(eti(tuyaux([(np.array([B_[i] - N_[i] * 4, B_[i] + d[i] * H_[i] * .5, B_[i] + d[i] * H_[i] * 1.0, B_[i] + d[i] * H_[i] * 1.16 - T_[i] * 2]), [3.0, 2.0, 1.2, .2], cornef, corne) for i in np.where(ep_)[0]], "peint_corne", 6), nom))
    LT = sa[-1]
    voile(LT - 6, LT - 175, 31, lambda k: 13 + 26 * np.sin(PI * (.12 + .80 * k)) ** 1.3, "", .75, 5)
    voile(4, 78, 19, lambda k: 8 + 21 * np.sin(PI * (.10 + .84 * k)), "", .35, 6)
    S_ = np.arange(88, LT - 178, 15.5)
    B_, N_, T_ = dos(S_)
    hh = np.interp(S_, [80, 200, 330, LT - 180], [8, 13, 17, 20]) * g.uniform(.85, 1.15, len(S_))
    o.append(eti(epines(B_ - N_ * 2.5, unit(N_ - T_ * .9), hh, hh * .30, "peint_corne", cornef, corne, 5, 3, .25, (0, 0, -.4)), ""))
    # ---- grandes ecailles en tuiles : dos, epaules, cuisses, queue, bras
    def ou(P):
        a = np.abs(P[:, 1])
        s = le_long(P)
        return np.clip(1 - dessous(P, unit(P - Xa[np.clip((s / LT * 219).astype(int), 0, 219)]), s) * 1.0, 0, 1) * (P[:, 2] > 62) * np.where((a > 60) & (P[:, 2] > 160), .8, 1)
    P, N = surface(corps, 9000, 9, ou)
    s = le_long(P)
    i = np.clip((s / LT * 219).astype(int), 1, 218)
    T_ = unit(Xa[i + 1] - Xa[i - 1])
    Q = P * (1, 0, 1) + (0, 1, 0) * np.abs(P[:, 1])[:, None]
    sg = np.sign(P[:, 1])[:, None]
    dA = np.where((Q[:, 1] > 118)[:, None], unit(WR - CO), unit(CO - EP)) * np.concatenate([np.ones_like(sg), sg, np.ones_like(sg)], 1)
    bras_ = ((np.abs(P[:, 1]) > 58) & (P[:, 2] > 155))[:, None]
    jam_ = ((P[:, 2] < 128) & (np.abs(P[:, 1]) > 16) & (P[:, 0] < 40) & (P[:, 0] > -95))[:, None]
    d = np.where(bras_, dA, np.where(jam_, np.array((-.35, 0, -1.0)), -T_))
    d = unit(d - N * ((d * N).sum(1) * .92)[:, None])
    z_ = np.interp(s, [0, 60, 200, 300, LT - 150, LT - 40, LT], [4.5, 6.5, 11, 13, 12, 8, 7])
    z_ = np.where(bras_[:, 0], 8.0, np.where(jam_[:, 0], np.interp(P[:, 2], [60, 90, 125], [6, 8.5, 12]), z_))
    gros_, prises, cell = [], [], {}
    for a in range(len(P)):                                    # semis dont le pas suit la taille des ecailles
        c = tuple(np.floor(P[a] / 14).astype(int))
        vo = [b for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) for b in cell.get((c[0] + x, c[1] + y, c[2] + z), ())]
        if all(((P[b] - P[a]) ** 2).sum() > (.82 * max(z_[a], z_[b])) ** 2 for b in vo):
            cell.setdefault(c, []).append(a)
            prises.append(a)
    k = np.array(prises)[:760]
    f = fbm(P[k] / 30, 3, 4)
    c0 = mel(mel(ard * 1.05, ardf, sstep(-.05, .25, f)), brun, sstep(.05, .3, fbm(P[k] / 20 + 5, 2, 9)) * .5)
    q = touffes(P[k], d[k], N[k], z_[k] * g.uniform(1.25, 1.6, len(k)), z_[k] * .56, "peint_plaque", c0, c0 * 1.5 + .012, 8, 4, .20)
    o.append(eti(q, partie))
    for q, nm in pr_:
        r = reflet(q)
        o += [eti(q, nm), eti(r, nm[:2] + "D")]
    o[-1]["fige"] = o[-1].get("fige", 0) or 1
    finir(o, "SM_C_Vouivre", 68000, 2048, pied=(0, 200, .45), az=-38, el=20, vues=(("jeu", -38, 34), ("face", -30, 6, .42, (190, 0, 250)), ("cote", -90, 4), ("dos", 140, 30)))


# ================================================================== 7. Silure centenaire
def caisses(L, mat, seed=1, jeu=.10):
    """Planches et poutres : [(bas, haut, normale, demi-largeur, demi-epaisseur, couleur)], toutes dans un seul maillage, un peu voilees."""
    g = np.random.default_rng(seed)
    V, F, K = [], [], []
    for a, b, n, w, e, c in L:
        a, b = np.asarray(a, float), np.asarray(b, float)
        z = unit(b - a)
        n = unit(np.asarray(n, float) - z * (np.asarray(n, float) @ z))
        u = np.cross(z, n)
        o0 = len(V)
        for q, k in ((a, 1), (b, 1)):
            for su, sn in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                V.append(q + u * su * w * (1 + g.normal(0, jeu)) + n * sn * e * (1 + g.normal(0, jeu)) + z * g.normal(0, jeu * w * .9))
        F += [(o0, o0 + 3, o0 + 2, o0 + 1), (o0 + 4, o0 + 5, o0 + 6, o0 + 7)] + [(o0 + k, o0 + (k + 1) % 4, o0 + 4 + (k + 1) % 4, o0 + 4 + k) for k in range(4)]
        c = np.asarray(c, float) * g.uniform(.72, 1.25)
        K += [c * .85] * 4 + [c * 1.08] * 4
    o = mesh("planches", V, F, M[mat])
    bpy_normales(o)
    return net(teint(o, np.array(K)), 20)


def silure():
    reset()
    commun()
    PS.GR["degats"] = .75
    peinte("peint_peau", .30, edge=.6, ao=34, bump=1.0, bump_scale=.16, lo=.55, hi=1.3, genre=None)
    peinte("peint_nageoire", .42, edge=.9, ao=20, bump=.6, bump_scale=.3, lo=.6, hi=1.25, genre=None)
    veines("peint_nageoire", 34, .6)
    peinte("peint_mousse", .92, edge=.7, ao=14, bump=.6, genre=None)
    peinte("peint_herbe", .74, edge=.7, ao=9, bump=.3, streak=(1, 1, .2), genre=None)
    peinte("peint_pierre", .74, edge=1.1, ao=12, bump=.7, bump_scale=.3, lo=.6, hi=1.22, genre="pierre")
    peinte("peint_bois", .86, edge=1.4, ao=12, bump=.8, bump_scale=.5, streak=(1, 1, .15), lo=.5, hi=1.3, genre="bois")
    peinte("peint_toile", .95, edge=.8, ao=9, bump=.4, genre="tissu")
    peinte("peint_gueule", .34, edge=.5, ao=24, bump=.7, bump_scale=.3, genre=None)
    peinte("peint_dent", .42, edge=1.1, ao=8, bump=.4, genre="pierre")
    peinte("peint_oeil", .12, lueur_=True, edge=.2, ao=3, bump=0, genre=None)
    mk("rouille", (.150, .062, .030), .78, .35, lo=.35, hi=1.8, edge=1.6, ao=7)
    lueur("fenetre", (1.0, .52, .12), .7)
    o = []
    g = np.random.default_rng(23)
    vase, olive, pale, sombre_ = np.array((.056, .050, .034)), np.array((.092, .092, .048)), np.array((.290, .255, .185)), np.array((.024, .025, .022))
    mo, moc = np.array((.044, .076, .017)), np.array((.110, .150, .036))
    DOS = [(-400, 0, -190), (-335, 0, 5), (-215, 0, 155), (-60, 0, 206), (80, 0, 196)]
    EP, CO, WR = np.array((62, 128, 128.0)), np.array((38, 232, 150.0)), np.array((132, 268, 40.0))
    # ---- corps
    L = [(limb3(DOS, [104, 112, 121, 127, 124], 26), 0), (ell3((140, 0, 192), (135, 146, 86)), 40), (ell3((235, 0, 176), (108, 136, 56)), 34), (ell3((225, 0, 122), (118, 134, 42)), 26), (ell3((105, 0, 122), (125, 118, 78)), 40),
         (ell3((-72, 0, 312), (84, 74, 30)), 26), (miy(ell3((232, 96, 214), (34, 26, 22))), 18), (miy(limb3([(330, 40, 178), (300, 100, 176), (235, 134, 168)], [12, 15, 12])), 12), (miy(ell3((315, 26, 200), (14, 9, 8))), 9),
         (miy(limb3([EP, (EP + CO) / 2 + (-4, 0, 10), CO], [58, 42, 32])), 26), (miy(limb3([CO, (CO + WR) / 2 + (-6, 6, 4), WR], [33, 28, 23])), 12), (miy(ell3(tuple(WR + (6, 0, -12)), (32, 34, 20))), 12),
         ("-", ell3((270, 0, 150), (150, 170, 8.5)), 5), ("-", ell3((205, 0, 148), (112, 98, 34)), 16), ("-", miy(ell3((322, 27, 206), (7, 4.5, 6))), 3), ("-", miy(ell3((240, 119, 217), (13, 8, 11))), 4)]
    for k, x in enumerate((88, 62, 38)):                       # ouies
        L.append(("-", miy(limb3([(x + 14, 122, 228), (x - 6, 146, 186), (x + 4, 134, 138)], [2.5, 5.5, 2.5])), 5))
    v = fonds(L, 4.4, 14)
    D = ronge(v.D, v, 5.5, 80, 3, 5.0)
    corps = v.mesh(D, M["peint_peau"], 30000, 1)
    relief(corps, 2.2, 22, 4, 3, 2.6, 34)
    P, N = getV(corps).astype(float), getN(corps).astype(float)
    pl_ = sstep(150, 90, P[:, 2]) * (P[:, 0] > 10) * (P[:, 0] < 300) * (np.abs(P[:, 1]) < 128)          # plis de la gorge
    setV(corps, P + N * (pl_ * 3.0 * np.sin(P[:, 0] / 5.2 + 1.6 * np.sin(P[:, 1] / 40)))[:, None])
    fige(tailler(corps, 13, .25, 32, 3))
    dedans = lambda P: np.clip(1.2 - np.sqrt(((P[:, 0] - 225) / 135) ** 2 + (P[:, 1] / 118) ** 2 + ((P[:, 2] - 149) / 33) ** 2), 0, .3) / .3 * (P[:, 0] > 88)

    def peau(P, N):
        x, y, z = P.T
        c = mel(olive, vase, sstep(-.05, .25, fbm(P / 70, 3, 4)))
        c = mel(c, sombre_, sstep(.06, .30, fbm(P / 34 + 5, 3, 9)) * .8)                                  # marbrures de silure
        c = mel(c, pale * (1 + .35 * fbm(P / 16, 3, 6))[:, None], np.clip(sstep(.05, -.6, N[:, 2]) * sstep(175, 110, z) + sstep(135, 95, z) * (x > 0) * (np.abs(y) < 135) * .6, 0, 1) * .85)
        c = mel(c, np.array((.250, .190, .160)), sstep(.80, .92, fbm(P * (1, .3, .3) / 40 + 11, 2, 31, ridged=True)) * sstep(.0, .25, fbm(P / 150, 2, 12)) * .7)       # balafres
        c = mel(c, mo, np.clip(sstep(.25, .85, N[:, 2] + .55 * fbm(P / 38, 3, 7)) * sstep(215, 285, z) * sstep(175, 90, x), 0, 1) * .95)
        c = mel(c, vase * .7, sstep(60, -20, z) * .8)
        return mel(c, mel(np.array((.120, .026, .034)), np.array((.032, .008, .012)), sstep(230, 130, x)), dedans(P))
    o.append(teint(corps, peau))
    rb = [62, 36, 30]

    def partie(P):
        P = np.asarray(P, float)
        x, y, z = P.T
        a = np.abs(y)
        Q = np.stack([x, a, z], 1)
        g_ = np.full(len(P), "", object)
        dB = pres(Q, [EP, CO, WR + (10, 0, -10)], rb)
        br = (a > 118) & (dB < 1.45) & (z < 215 - .55 * (x + 40).clip(0)) & (x < 190) & ((a > 165) | (z < 168) & (x < 128))
        ma = (z < 149.5) & (x > 118) & ~br & (a < 160)
        g_[ma] = "MACH"
        g_[br & (y > 0)], g_[br & (y < 0)] = "BRG", "BRD"
        return g_
    eti(corps, partie)
    # ---- nageoires-mains : rayons et palme
    rayons = []
    for i, (dx, dy, l) in enumerate(((58, -66, 118), (92, -40, 138), (112, -8, 148), (108, 26, 146), (84, 56, 134), (44, 78, 116))):
        u = unit(np.array((dx, dy, 0.0)))
        b = WR + (8, 0, -20) + u * 12
        X = spline([b, b + u * l * .30 + (0, 0, 7), b + u * l * .68 + (0, 0, -3), b + u * l + (0, 0, -13)], 11)
        X[:, 2] = np.maximum(X[:, 2], 4.5)
        rayons.append(ligne(X))
        q = tuyaux([(X, [12, 9.5, 7.5, 7.8, 5.0, .8], vase * 1.3, pale * .7)], "peint_nageoire", 7, 60)
        relief(q, .9, 9, i, 3, .6, 11)
        for q_, nm in ((q, "ARG"), (reflet(q), "ARD")):
            o.append(eti(q_, nm))
        c_ = epines([X[-1] - u * 4], [u + (0, 0, -.12)], 17, 4.2, "peint_dent", sombre_ * 1.5, pale, 6, i, -.08)
        for q_, nm in ((c_, "ARG"), (reflet(c_), "ARD")):
            set_col(q_, "tt", np.ones(len(getV(q_)), np.float32))
            o.append(eti(q_, nm))
    for i in range(5):
        q = panneau(rayons[i], rayons[i + 1], "ARG", 9, 6, .26, .05, 3.2, 10 + i, .14, (0, 0, 1), "peint_nageoire", (.100, .082, .055))
        r = reflet(q)
        for q_, nm in ((q, "ARG"), (r, "ARD")):
            A_ = get_col(q_, "anim")
            A_[:, 3], A_[:, 1] = A_[:, 0], ETIQ.index(nm) / 64
            set_col(q_, "anim", A_)
            o.append(fige(q_))
    # ---- yeux laiteux, crocs, hamecons
    for s in (1, -1):
        c, n = np.array((238.0, s * 112, 217)), unit((.40, s, .28))
        b = H.blob(tuple(c), (12.5, 11, 11), "peint_oeil", sub=3)
        teint(b, lambda P, N, c=c, n=n: mel(mel((.60, .62, .56), (.34, .37, .33), sstep(-.1, .25, fbm(P / 4, 3, 5))), (.16, .13, .09), sstep(6.5, 9.5, np.linalg.norm((P - c) - np.outer((P - c) @ n, n), axis=1))), lambda P, N, c=c, n=n: .22 * sstep(8, 5, np.linalg.norm((P - c) - np.outer((P - c) @ n, n), axis=1)) * ((P - c) @ n > 0))
        o.append(eti(fige(net(b, 0)), "OEIL"))
        X = [c + (-15, 0, 7), c + n * 3 + (-8, s * 1, 12), c + n * 4 + (7, 0, 12.5), c + (17, -s * 4, 6)]
        o.append(eti(teint(net(tube(spline(X, 9), [3, 6, 7.5, 8, 8, 7.5, 7, 5, 2.5], 7, M["peint_peau"]), 60), lambda P, N: mel(olive * .9, sombre_, sstep(-.1, .2, fbm(P / 9, 2, 3)))), "OEIL"))
    pts, dd, ln, rr, hb = [], [], [], [], []
    for rang in range(3):                                      # trois rangs de crocs en aiguille
        for i, a in enumerate(np.linspace(-1.42, 1.42, 34 - rang * 4)):
            if g.random() < .16:
                continue
            for haut in (1, 0):
                rx_, ry_ = 104 - rang * 15, 122 - rang * 15
                x, y = 226 + rx_ * math.cos(a) * 1.02, ry_ * math.sin(a)
                h = g.uniform(9, 17) * (1.25 if rang == 0 else .85) + (13 if g.random() < .09 else 0)
                zz = float(v.at(D, np.array([(x, y, 149.0)]))[0])
                z = 149.0
                for _ in range(24):                            # remonte jusqu'a la gencive
                    if float(v.at(D, np.array([(x, y, z)]))[0]) < 1:
                        break
                    z += 1.6 if haut else -1.6
                if abs(z - 149) > 37:
                    continue
                pts.append((x, y, z + (3 if haut else -3)))
                dd.append((-.20 * math.cos(a), -.20 * math.sin(a), -1 if haut else 1))
                ln.append(h + 3)
                rr.append(1.7 + h * .085)
                hb.append(haut)
    pts, dd, ln, rr, hb = np.array(pts), np.array(dd), np.array(ln), np.array(rr), np.array(hb, bool)
    for k, nm in ((hb, "TETE"), (~hb, "MACH")):
        o.append(eti(epines(pts[k], dd[k], ln[k], rr[k], "peint_dent", (.150, .110, .066), (.440, .390, .270), 5, 4, .10, (-1, 0, 0)), nm))
    lg = H.blob((205, 0, 126), (98, 62, 15), "peint_gueule", sub=4)
    relief(lg, 3, 16, 5, 3, 2, 14)
    o.append(eti(net(teint(lg, lambda P, N: mel((.150, .040, .046), (.085, .046, .040), sstep(-.1, .25, fbm(P / 16, 3, 5)))), 0), "MACH"))
    for i, (x, y, z, s_, nm) in enumerate(((318, 62, 172, 1.0, "TETE"), (296, -96, 166, 1.25, "TETE"), (322, -34, 118, .9, "MACH"), (262, 128, 164, 1.1, "TETE"))):         # hamecons rouilles et bouts de ligne
        c = np.array((x, y, z), float)
        u = unit(np.array((x - 180, y, 0.0)))
        X = [c + u * 6 + (0, 0, 22 * s_), c + u * 10 + (0, 0, 6 * s_), c + u * 7 + (0, 0, -9 * s_), c - u * 2 + (0, 0, -11 * s_), c - u * 7 + (0, 0, -3 * s_)]
        o.append(eti(net(tube(spline(X, 12), np.interp(np.arange(12), [0, 9, 11], [1.9 * s_, 1.7 * s_, .3]), 6, M["rouille"]), 50), nm))
        o.append(eti(net(tube(spline([X[0], X[0] + u * 8 + (0, 0, 3), X[0] + u * 13 + (-4, 5, -26), X[0] + u * 12 + (-8, 3, -58 * s_)], 10), [1.1] * 10, 5, M["corde"]), 50), nm))
    # ---- barbillons
    BL = [(302, 104, 172), (352, 150, 176), (396, 214, 130), (420, 262, 62), (452, 290, 22), (505, 296, 12), (560, 276, 9)]
    X = spline(BL, 40)
    q = tuyaux([(X, [15, 12.5, 11, 9.5, 8, 6, 4, 1.2], olive * .8, pale * .75)], "peint_peau", 9, 80)
    relief(q, .8, 9, 4, 3, .7, 12)
    r = reflet(q)
    set_col(r, "tt", get_col(q, "tt")[:, 0])
    o += [fige(eti(q, "P1")), fige(eti(r, "P2"))]
    for i, (x, y, l) in enumerate(((316, 36, 96), (290, 82, 112))):
        X = spline([(x, y, 92), (x + 16, y * 1.10, 84), (x + 26, y * 1.18, 50), (x + 30, y * 1.25, 18), (x + 40, y * 1.4, 7), (x + 40 + l * .3, y * 1.5, 5)], 18)
        q = tuyaux([(X, [9, 7.5, 6.5, 5, 3.5, .8], pale * .7, pale * .9)], "peint_peau", 7, 80)
        r = reflet(q)
        set_col(r, "tt", get_col(q, "tt")[:, 0])
        o += [eti(q, "P%d" % (3 + i)), eti(r, "P%d" % (5 + i))]
    # ---- mousse, coquillages, galets pris dans la peau
    def lit(P):
        return sstep(205, 270, P[:, 2]) * (P[:, 0] < 150) * (np.abs(P[:, :2] - (-78, 0)).max(1) > 50)
    P, N = surface(corps, 9000, 35, lambda P: lit(P) * 1.0 + .25 * (P[:, 2] > 120) * (P[:, 0] < -120))
    k = espace(P, 13.5)[:400]
    o.append(eti(brins(P[k] - N[k] * 2, unit(N[k] + g.normal(0, .45, (len(k), 3))), g.uniform(8, 19, len(k)), g.uniform(3.6, 6.4, len(k)), mo * .55, moc, "peint_mousse", .25, 3, 3, .5, (1, .9, .05)), ""))
    P, N, R = seme(corps, [(12, 19, 8), (7, 11, 26), (4, 6.5, 60)], 6, lambda P: .15 * (P[:, 2] > 110) * (P[:, 0] < 60) * (np.abs(P[:, 1]) > 40) + lit(P) * .5 + .1 * (np.abs(P[:, 1]) > 90) * (P[:, 2] > 170), 1.1)
    ch = g.integers(0, 4, len(P))
    Cc = np.array([(.150, .165, .175), (.090, .098, .110), (.210, .185, .140), (.120, .112, .098)])[ch]
    q = galets(P - N * R[:, None] * .1, N, R, Cc, "peint_pierre", 5, .55, .35, 8, (mousse_(ech=14)[0], mo))
    o.append(eti(q, partie))
    # ---- moulin brise
    ml, al = [], []
    bw, bw2, chaume = np.array((.120, .092, .064)), np.array((.070, .056, .044)), np.array((.135, .125, .095))
    PZ = []
    Bx, By, Tx, Ty, Hm = 40, 36, 30, 27, 106
    for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for i in range(7):
            f = (i - 3) / 3.5
            b = np.array((nx * Bx + ny * 0 + (0 if nx else f * Bx), ny * By + (f * By if nx else 0), -14.0))
            h = np.array((nx * Tx + (0 if nx else f * Tx), ny * Ty + (f * Ty if nx else 0), float(Hm)))
            k0, k1 = 0, 1
            if (nx, ny, i) in ((1, 0, 3), (1, 0, 4)):          # la porte, de travers
                k0 = .50
            if (nx, ny, i) in ((0, -1, 1), (0, 1, 5), (-1, 0, 2)):
                k1 = g.uniform(.45, .7)
            if (nx, ny, i) in ((0, -1, 2), (-1, 0, 5)):
                k0 = g.uniform(.35, .5)
            PZ.append((b + (h - b) * k0, b + (h - b) * k1, (nx, ny, 0), (Bx if ny else By) / 7 * .90, 1.9, bw if g.random() < .6 else bw2))
    for sx in (1, -1):
        for sy in (1, -1):
            PZ.append(((sx * (Bx + 1), sy * (By + 1), -16), (sx * (Tx + 1), sy * (Ty + 1), Hm + 3), (sx, sy, 0), 4.2, 4.2, bw2))
    for z, k in ((6, 0), (56, .5), (Hm, 1)):
        x_, y_ = Bx + (Tx - Bx) * (z + 14) / (Hm + 14) + 2.6, By + (Ty - By) * (z + 14) / (Hm + 14) + 2.6
        for sg_ in (1, -1):
            PZ.append(((-x_ - 2, sg_ * y_, z), (x_ + 2, sg_ * y_, z + g.normal(0, 1.5)), (0, sg_, 0), 3.4, 2.0, bw2 * 1.2))
            if z != 6 or sg_ < 0:
                PZ.append(((sg_ * x_, -y_ - 2, z), (sg_ * x_, y_ + 2, z + g.normal(0, 1.5)), (sg_, 0, 0), 3.4, 2.0, bw2 * 1.2))
    for sg_ in (1, -1):                                        # toit de bardeaux, troue
        for r in range(6):
            for i in range(9):
                if g.random() < .17 or (sg_ < 0 and r > 2 and 2 < i < 6):
                    continue
                x = -44 + 88 * (i + .5 + .5 * (r % 2) - .25) / 9
                y0, z0 = sg_ * (40 - 40 * r / 6), Hm - 5 + 46 * r / 6
                y1, z1 = sg_ * (40 - 40 * (r + 1.45) / 6), Hm - 5 + 46 * (r + 1.45) / 6
                PZ.append(((x + g.normal(0, .8), y0, z0 + 2.6), (x + g.normal(0, .8), y1, z1 + 1.0), (0, sg_ * .75, 1), 5.0, 1.1, chaume if g.random() < .7 else mo * 1.4))
        for x in (-34, 0, 33):
            PZ.append(((x, sg_ * 42, Hm - 8), (x, 0, Hm + 41), (0, sg_ * .75, 1), 2.6, 1.8, bw2))
    PZ.append(((-47, 0, Hm + 42), (46, 0, Hm + 44), (0, 0, 1), 3.2, 3.2, bw2))
    for sg_ in (1, -1):                                        # pignons
        for i in range(5):
            y = (i - 2) * 11.0
            PZ.append(((sg_ * Tx, y, Hm - 2), (sg_ * (Tx + 1), y, Hm + 40 - abs(y) * 1.12), (sg_, 0, 0), 5.0, 1.6, bw))
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):        # jambes de force
        PZ.append(((sx * 70, sy * 58, -26), (sx * 34, sy * 31, 44), (sx, sy, 1), 4.0, 4.0, bw2))
    ml.append(caisses(PZ, "peint_bois", 5))
    q = H.blob((0, 0, 44), (27, 25, 62), "noir", sub=2)
    ml.append(net(q, 0))
    ml.append(net(H.blob((Tx + 1.0, -10, 82), (2.0, 5.5, 7), "fenetre", sub=2), 0))
    ml.append(caisses([((Tx + 6.4, -17, 82), (Tx + 6.4, -3, 82.5), (1, 0, 0), 1.0, 1.0, bw2), ((Tx + 6.4, -10, 73), (Tx + 6.4, -10, 91), (1, 0, 0), 1.0, 1.0, bw2)], "peint_bois", 7))
    ml.append(tuyau([(20, 0, 112), (50, 0, 113)], 5.5, "rouille", 9))
    # ailes : quatre bras de treillis, un casse
    hub = np.array((50.0, 0, 113.0))
    TZ, toiles = [], []
    for i in range(4):
        a = math.radians(56 + 90 * i)
        d, w = np.array((0, math.cos(a), math.sin(a))), np.array((0, -math.sin(a), math.cos(a)))
        l = 101 if i != 3 else 46
        TZ.append((hub - d * 6, hub + d * l, (1, 0, 0), 3.4, 3.0, bw))
        rs = np.arange(26, l + 1, 15.5)
        for j_, r in enumerate(rs):
            if g.random() < .14:
                continue
            TZ.append((hub + d * r - w * 3 + (1, 0, 0), hub + d * r + w * g.uniform(24, 29) + (1, 0, 0), (1, 0, 0), 1.5, 1.2, bw2 * 1.3))
        TZ.append((hub + d * 24 + w * 26 + (1, 0, 0), hub + d * (l - 2) + w * 26.5 + (1, 0, 0), (1, 0, 0), 1.6, 1.2, bw2 * 1.3))
        if i != 3:
            A_ = lambda s, d=d, w=w: hub + (3.4, 0, 0) + d * (28 + 64 * np.asarray(s))[:, None] + w * 2.5
            B_ = lambda s, d=d, w=w: hub + (3.4, 0, 0) + d * (28 + 64 * np.asarray(s))[:, None] + w * 26
            q = panneau(A_, B_, "AILES", 9, 5, .22 if i != 1 else .62, .16, .9, 30 + i, .5, (1, 0, 0), "peint_toile", (.200, .180, .140))
            al.append(q)
        else:                                                  # le bout casse pend a sa corde
            e_ = hub + d * 46
            f_ = unit(np.array((.12, .25, -1.0)))
            TZ.append((e_ + (2, 0, 0), e_ + f_ * 52, (1, 0, 0), 3.0, 2.6, bw))
            for r in (14, 29, 44):
                TZ.append((e_ + f_ * r - (0, 3, 0), e_ + f_ * r + (0, -24, -5), (1, 0, 0), 1.5, 1.2, bw2 * 1.3))
            al.append(epines([e_ + d * 1] * 3, [d + (.2, .1, 0), d + (-.1, .3, 0), d + (0, -.3, .1)], (9, 6, 7), 2.0, "peint_bois", bw, bw * 1.7, 4, 3, 0))
    al.append(caisses(TZ, "peint_bois", 9))
    al.append(net(H.blob(tuple(hub + (3, 0, 0)), (6.5, 8.5, 8.5), "rouille", sub=2), 30))
    P = np.array([(x, y, z) for x in np.linspace(-40, 40, 12) for y, z in ((40, Hm - 1), (-40, Hm - 1))]) + g.normal(0, 2, (24, 3))
    ml.append(brins(P, np.tile((0, 0, -1.0), (24, 1)) + g.normal(0, .15, (24, 3)), g.uniform(9, 30, 24), g.uniform(1.8, 3.4, 24), mo * .6, moc * .9, "peint_mousse", .1, 5, 5, .3))
    for L_, nm in ((ml, "MOUL"), (al, "AILES")):
        for q in L_:
            pose_(q, (8, -9, 9), (-80, 0, 268), 1.34)
            o.append(eti(q, nm))
    # ---- roseaux et bouleau mort
    P, N = surface(corps, 1500, 45, lambda P: lit(P) * (np.abs(P[:, :2] - (-78, 0)).max(1) > 62) * (np.linalg.norm(P[:, :2] - (-78, 0), axis=1) < 215) * (P[:, 2] > 256))
    k = espace(P, 21)[:30]
    tg, pp, D_, L_, w_ = [], [], [], [], []
    for i in k:
        d = unit(N[i] * .35 + (-.20, 0, 1) + g.normal(0, .16, 3))
        l = g.uniform(48, 92)
        A = P[i] - d * 8
        B = P[i] + d * l
        casse = g.random() < .22
        X = spline([A, A + (B - A) * .5 + g.normal(0, 2, 3), B] if not casse else [A, A + (B - A) * .55, A + (B - A) * .6 + unit((g.normal(), g.normal(), -.4)) * l * .4], 6)
        tg.append((X, [2.5, 2.1, 1.3], (.095, .110, .038), (.240, .205, .090)))
        if not casse and g.random() < .75:
            u = unit(X[-1] - X[-2])
            tg.append((np.array([X[-1] - u * 21, X[-1] - u * 20, X[-1] - u * 3, X[-1], X[-1] + u * 12]), [1.5, 5.0, 5.0, 1.6, .4], (.125, .056, .025), (.160, .075, .032)))
        for _ in range(4):
            pp.append(P[i] + g.normal(0, 4, 3) * (1, 1, 0) - d * 6)
            D_.append(d + g.normal(0, .28, 3))
            L_.append(l * g.uniform(.6, 1.05))
            w_.append(g.uniform(3.0, 4.8))
    q = tuyaux(tg, "peint_herbe", 5)
    set_col(q, "tt", np.clip((getV(q)[:, 2] - 272) / 100, 0, 1).astype(np.float32))
    o.append(eti(q, "ROS"))
    q = brins(pp, D_, L_, w_, (.050, .078, .022), (.230, .215, .078), "peint_herbe", g.uniform(.1, .55, len(pp)), 6, 22, .25, (.6, 1, .9, .6, .04))
    o.append(eti(q, "ROS"))
    b0 = np.array((-196.0, 58, 262))
    tr = [(spline([b0 - (0, 0, 22), b0 + (-8, 8, 40), b0 + (-26, 12, 86), b0 + (-24, 26, 140)], 9), [9, 7, 5, 1.2], (.330, .310, .280), (.210, .190, .170))]
    for z, d, l in ((52, (-.7, -.7, .7), 46), (70, (.6, .6, .7), 52), (92, (-.9, .3, .6), 40), (108, (.3, -.8, .8), 34), (40, (.5, .9, .3), 26)):
        c = np.array([np.interp(z, [0, 40, 86, 140], [b0[k] + q for q in (0, (-8, 8, 40)[k], (-26, 12, 86)[k], (-24, 26, 140)[k])]) for k in range(3)])
        d = unit(np.array(d, float))
        tr.append((spline([c, c + d * l * .5 + (0, 0, 3), c + d * l + g.normal(0, 5, 3)], 6), [2.8, 1.9, .3], (.230, .210, .190), (.130, .115, .100)))
        tr.append((np.array([c + d * l * .5, c + d * l * .75 + g.normal(0, 7, 3), c + d * l + g.normal(0, 12, 3) + (0, 0, 6)]), [1.4, .9, .2], (.170, .150, .130), (.110, .100, .090)))
    q = tuyaux(tr, "peint_bois", 7, 60)
    C_ = get_col(q, "peint")
    P = getV(q)
    C_[:, :3] = mel(C_[:, :3], (.030, .027, .025), sstep(.12, .3, fbm(P * (1, 1, 2.4) / 7, 3, 5)) * .85)
    set_col(q, "peint", C_)
    A_ = np.ones(len(P), np.float32)
    set_col(q, "tt", A_)
    o.append(eti(q, ""))
    # ---- harpons brises, cordes et vieux filet
    for (x, y, z), d, l in (((-30, 118, 268), (-.35, .85, .75), 92), ((-150, -106, 238), (-.5, -.9, .6), 74), ((96, -112, 262), (.15, -.75, .9), 58)):
        d, p0 = unit(np.array(d, float)), np.array((x, y, z), float)
        p0 = p0 - d * float(v.at(D, p0[None])[0])
        o.append(eti(tuyaux([(np.array([p0 - d * 14, p0 + d * l * .5, p0 + d * l]), [3.0, 2.8, 2.6], bw, bw * 1.3)], "peint_bois", 7), ""))
        o.append(eti(epines([p0 + d * l] * 3, [d + (.25, 0, .1), d + (-.1, .2, 0), d + (0, -.25, .2)], (11, 7, 9), 1.5, "peint_bois", bw, bw * 1.8, 4, 2, 0), ""))
        o.append(eti(net(tube(np.array([p0 - d * 4, p0 + d * 3, p0 + d * 13, p0 + d * 15]), [5.0, 5.0, 3.6, 2.8], 7, M["rouille"]), 30), ""))
        a = np.linspace(0, TAU * 3, 28)
        u = unit(np.cross(d, (0, 0, 1)))
        w = np.cross(d, u)
        o.append(eti(net(tube(p0 + d * 24 + u[None] * (np.cos(a) * 4.2)[:, None] + w[None] * (np.sin(a) * 4.2)[:, None] + d[None] * (a * .45)[:, None], [1.6] * 28, 5, M["corde"]), 50), ""))
        X, _ = coule(None, D, v, p0 + d * 6, (-.6, np.sign(y) * .2, -1), 11, 15, 1.6, np.random.default_rng(int(x) % 97))
        X = np.concatenate([[p0 + d * 26, p0 + d * 14 + (0, np.sign(y) * 9, -6)], X])
        o.append(eti(net(tube(spline(X, 24), [1.9] * 24, 5, M["corde"]), 50), ""))
    # ---- nageoire dorsale en lambeaux, de l'arriere du moulin a la fosse
    LX = spline([(-182, 0, 268), (-262, 0, 214), (-330, 0, 132), (-372, 0, 40), (-398, 0, -30)], 27)
    T_ = unit(np.gradient(LX, axis=0))
    N_ = unit(np.stack([T_[:, 2] * -1, 0 * T_[:, 0], T_[:, 0]], 1))
    N_ = N_ * np.sign((N_ @ np.array((-1, 0, .5))))[:, None]
    for i in range(27):
        for _ in range(14):
            f_ = float(v.at(D, LX[i][None])[0])
            LX[i] -= N_[i] * f_ * .8
    h_ = 22 + 44 * np.sin(PI * np.linspace(.12, .85, 27)) * g.uniform(.82, 1.1, 27)
    ray_ = np.arange(27) % 3 == 0
    d_ = unit(N_ + T_ * .45)
    A = ligne(LX - N_ * 5)
    nv = 6
    X = np.stack([LX - N_ * 6 + d_ * ((np.where(ray_, 1.0, .70 - .18 * g.random(27)) * h_ + 6) * j_ / (nv - 1))[:, None] for j_ in range(nv)], 1)
    V = np.concatenate([(X + (0, 1.6, 0)).reshape(-1, 3), (X - (0, 1.6, 0)).reshape(-1, 3)])
    m_ = 27 * nv
    F = [(a * nv + b, (a + 1) * nv + b, (a + 1) * nv + b + 1, a * nv + b + 1) for a in range(26) for b in range(nv - 1) if not (a in (7, 8, 16) and b > 1)]
    F += [tuple(m_ + q for q in f[::-1]) for f in F]
    q = mesh("dorsale", V, F, M["peint_nageoire"])
    bpy_normales(q)
    o.append(eti(fige(net(teint(q, np.array((.095, .080, .052)) * (1.1 + .5 * fbm(V / 22, 3, 4))[:, None]), 0)), ""))
    o.append(eti(tuyaux([(np.array([LX[i] - N_[i] * 7, LX[i] + d_[i] * h_[i] * .5, LX[i] + d_[i] * h_[i] * 1.10]), [5.0, 3.4, .5], vase * 1.3, pale * .8) for i in np.where(ray_)[0]], "peint_nageoire", 6), ""))
    finir(o, "SM_C_Silure", 69000, 2048, pied=(0, 200, .4), az=-38, el=16, vues=(("jeu", -38, 34), ("face", -18, 6, .72, (150, 0, 200)), ("cote", -90, 4), ("dos", 140, 28)))


# ================================================================== 8. Givrette
def pelage(corps, n, pas, sens, l, w, ou, seed, robe, mat="peint_poil", c0=.7, c1=1.5, arc=.30, lift=.30, seg=4, tir=9000):
    """Touffes plantees sur une chair. sens(P, N) : sens du poil ; l, w : longueur et demi-largeur (nombre ou f(P)) ; robe(P, N) : couleur."""
    P, N = surface(corps, tir, seed, ou)
    k = espace(P, pas)[:n]
    P, N = P[k], N[k]
    g = np.random.default_rng(seed + 50)
    d = np.asarray(sens(P, N), float) * np.ones((len(P), 3))
    d = d + g.normal(0, .13, d.shape)
    d = unit(d - N * ((d * N).sum(1) * .9)[:, None]) + N * lift
    L_ = (l(P) if callable(l) else l) * g.uniform(.72, 1.28, len(P))
    w_ = (w(P) if callable(w) else w) * g.uniform(.85, 1.2, len(P))
    c = robe(P, N)
    return touffes(P, d, N, L_, w_, mat, c * c0, np.clip(c * c1, 0, .92), seed, seg, arc)


def paupiere(c, n, R, mat, col, ep=.10, nl=9, nt=6):
    """Calotte qui glisse sur l'oeil : au repos elle est rangee au-dessus et en arriere ; elle se ferme en tournant autour de l'axe horizontal de l'oeil."""
    c, n = np.asarray(c, float), unit(np.asarray(n, float))
    w = unit(np.cross((0, 0, 1), n))
    h = np.cross(n, w)
    V, F = [], []
    for e_ in (R * 1.06, R * (1.06 + ep)):
        for i in range(nl):
            for j_ in range(nt):
                a = -PI * .52 + PI * 1.04 * i / (nl - 1)
                t = PI * (.19 + .62 * j_ / (nt - 1))
                d = w * math.sin(a) + h * math.cos(a) * math.sin(t) + n * math.cos(a) * math.cos(t)
                V.append(c + unit(d) * e_ * (1 + (.05 if j_ == 0 and e_ > R * 1.08 else 0)))
    m_ = nl * nt
    F = [(i * nt + j_, i * nt + j_ + 1, (i + 1) * nt + j_ + 1, (i + 1) * nt + j_) for i in range(nl - 1) for j_ in range(nt - 1)]
    F += [tuple(m_ + q for q in f[::-1]) for f in F]
    F += [(i * nt, (i + 1) * nt, m_ + (i + 1) * nt, m_ + i * nt) for i in range(nl - 1)]
    q = mesh("paupiere", V, F, M[mat])
    bpy_normales(q)
    return net(teint(q, col), 60)


def tricot(X, haut, w, e, cotes, mat, c0, c1, raie=None, na=30, seed=1):
    """Echarpe de laine : une bande a cotes balayee le long d'une ligne. X lignes centrales, haut : sens de la largeur en chaque point, w et e : demi-largeur et epaisseur."""
    X = np.asarray(X, float)
    n = len(X)
    T_ = unit(np.gradient(X, axis=0))
    H_ = np.asarray(haut, float) * np.ones((n, 3))
    H_ = unit(H_ - T_ * (H_ * T_).sum(1)[:, None])
    N_ = np.cross(T_, H_)
    w, e = np.broadcast_to(w, (n,)), np.broadcast_to(e, (n,))
    a = np.arange(na) * TAU / na
    g = np.random.default_rng(seed)
    r = 1 + .16 * np.cos(cotes * a)[None] + .035 * g.normal(0, 1, (n, na)) + .05 * np.sin(np.arange(n)[:, None] * 2.1 + np.round(a * cotes / TAU)[None] * 1.7)
    V = X[:, None] + H_[:, None] * (w[:, None] * np.cos(a)[None])[..., None] + N_[:, None] * (e[:, None] * np.sign(np.sin(a))[None] * np.abs(np.sin(a))[None] ** .6 * r)[..., None]
    F = [(i * na + j_, i * na + (j_ + 1) % na, (i + 1) * na + (j_ + 1) % na, (i + 1) * na + j_) for i in range(n - 1) for j_ in range(na)]
    F += [tuple(range(na))[::-1], tuple((n - 1) * na + j_ for j_ in range(na))]
    o = mesh("tricot", V.reshape(-1, 3), F, M[mat])
    bpy_normales(o)
    k = np.repeat(np.linspace(0, 1, n), na)
    cr = np.tile(np.cos(cotes * a), n)
    C = mel(np.asarray(c0, float) * .55, np.asarray(c1, float), .5 + .5 * cr)
    if raie is not None:
        C = mel(C, np.asarray(raie[0], float) * (.7 + .3 * cr)[:, None], raie[1](k))
    C = C * (1 + .30 * fbm(V.reshape(-1, 3) / 4.5, 3, seed))[:, None]
    return net(teint(o, C), 60)


def givrette():
    reset()
    commun()
    PS.GR["degats"] = .35
    peinte("peint_poil", .90, streak=(1, 1, .35), edge=.6, bump=.5, bump_scale=1.2, ao=7, lo=.72, hi=1.15, genre=None)
    peinte("peint_peau", .58, edge=.6, ao=3, bump=.5, lo=.65, hi=1.2, genre=None)
    peinte("peint_laine", .96, edge=.7, ao=4, bump=.4, lo=.62, hi=1.2, genre="tissu")
    ecailles("peint_laine", 1.0, .8, (.8, .8, 1.3), .62)
    peinte("peint_corne", .45, edge=.8, ao=2, bump=.3, genre="pierre")
    peinte("peint_oeil", .06, lueur_=True, edge=.1, ao=1, bump=0, genre=None)
    o = []
    g = np.random.default_rng(12)
    neige, gris, ardoise, roux = np.array((.560, .540, .510)), np.array((.235, .235, .255)), np.array((.055, .055, .070)), np.array((.330, .205, .105))
    # ---- corps assis, en poire
    L = [(ell3((-3, 0, 12.5), (13.5, 13.5, 12.5)), 0), (ell3((0, 0, 21), (12, 12.2, 13)), 6), (ell3((1.5, 0, 33), (9.5, 10.2, 10.5)), 6), (ell3((3, 0, 42), (8, 7.8, 8)), 5),
         (ell3((5.5, 0, 50), (9.6, 8.6, 8.0)), 3), (ell3((13.2, 0, 47.6), (6.0, 4.9, 4.3)), 3.5), (miy(ell3((8.5, 5.4, 46.6), (5.4, 4.0, 4.6))), 2.5), (ell3((11.5, 0, 52.6), (5.5, 4.0, 2.6)), 2.5), (ell3((12.0, 0, 44.4), (4.4, 3.4, 2.0)), 1.5),
         (miy(ell3((3.5, 10.0, 9.5), (9.5, 5.2, 8.5))), 4), (miy(limb3([(-3, 11, 3.8), (6, 11.8, 3.2)], [4.0, 3.4])), 3), (limb3([(-13, 0, 8), (-22, 0, 5.5), (-32, 1.5, 6)], [5.5, 4.4, 2.8]), 5),
         (miy(limb3([(4.5, 8.0, 36), (6.5, 11.2, 27.5)], [4.6, 3.5])), 3), (miy(limb3([(6.5, 11.2, 27.5), (13.8, 7.0, 25.2)], [3.4, 2.5])), 1.6),
         ("-", miy(ell3((12.6, 5.2, 50.6), (2.2, 1.6, 2.1))), 1.0), ("-", limb3([(17.5, -3.6, 45.6), (18.4, 0, 46.2), (17.5, 3.6, 45.6)], [.25, .4, .25]), .5), ("-", box((0, 0, -20), (60, 60, 20)), .4)]
    v = fonds(L, .82, 4)
    D = ronge(v.D, v, .55, 7, 3, .3)
    corps = v.mesh(D, M["peint_poil"], 6200, 1)
    fige(tailler(corps, 2.6, .25, 26, 3))

    def robe(P, N):
        x, y, z = P.T
        a = np.abs(y)
        c = mel(neige, gris, sstep(2, -9, x + .20 * (z - 25)) * sstep(9, 16, z) * .85 * (z < 46) + sstep(3, -3, x) * (z >= 46) * .75)      # manteau argente du dos
        c = mel(c, ardoise, sstep(.12, .32, fbm(P * (1, 1, .5) / 6, 3, 5)) * sstep(3, -8, x) * .6)
        c = mel(c, ardoise * 1.5, sstep(48.5, 51.5, z) * sstep(9, 13.5, x) * sstep(5.5, 3.0, a) * .8 + sstep(5, -3, x) * sstep(53, 57, z) * .55)      # chanfrein et calotte sombres
        c = mel(c, neige * 1.25, gs(P * (1, 0, 1) + (0, 1, 0) * a[:, None], (13, 4.5, 45.5), (6, 4, 3.5)) * 1.1)
        c = mel(c, roux, gs(P * (1, 0, 1) + (0, 1, 0) * a[:, None], (6, 9, 45), (5, 4, 4)) * .75 + sstep(16, 6, z) * sstep(-4, 6, x) * .5 + gs(P, (12, 0, 28), (6, 7, 9)) * .35)      # joues et ventre fauves
        c = mel(c, ardoise * 1.3, sstep(-24, -31, x) + sstep(3.4, 1.4, z) * .6 + sstep(11, 13.5, x) * (z > 22) * (z < 31) * .75)
        return c * (1 + .22 * fbm(P / 5, 2, 3))[:, None]
    o.append(teint(corps, robe))

    def partie(P):
        x, y, z = np.asarray(P, float).T
        Q = np.stack([x, np.abs(y), z], 1)
        g_ = np.full(len(P), "", object)
        br = (pres(Q, [(5.5, 10.0, 31), (6.5, 11.2, 27.5), (13.8, 7.0, 25.2)], [4.4, 4.0, 3.2]) < 1.15) & (np.abs(y) > 7.0 - .35 * (x - 6).clip(0)) & (z < 33)
        ja = (z < 5.5) & (np.abs(y) > 6.5) & (x > -9)
        for q, k in ((br, "BR"), (ja, "JA")):
            g_[q & (y > 0)], g_[q & (y < 0)] = k + "G", k + "D"
        g_[x < -17] = "QUEUE"
        g_[(z > 43) & (x > -8)] = "TETE"
        return g_
    eti(corps, partie)

    def sens(P, N):
        x, y, z = P.T
        d = np.stack([-.35 - .4 * (z > 46), np.sign(y) * .12, -1.0 + 0 * x], 1)
        d = d + (np.array((-1.0, 0, -.10)) - d) * sstep(-13, -18, x)[:, None]
        d = d + (np.stack([-1.0 + 0 * x, np.sign(y) * .5, -.25 + 0 * x], 1) - d) * (sstep(5, 9, x) * sstep(43, 45, z))[:, None]
        br = sstep(7, 9, x) * sstep(33, 30, z) * sstep(21, 24, z)
        return d + (np.array((.8, 0, -.6)) - d) * br[:, None]
    nu = lambda P: (P[:, 2] > 3.5) * (1 - gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(P[:, 1])[:, None], (13.5, 5, 50.6), (2.6, 2.4, 2.6)) > .45) * (1 - gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(P[:, 1])[:, None], (15.6, 4.2, 50.2), (3.2, 3.0, 2.6)) > .42) * (1 - (P[:, 2] > 36.2) * (P[:, 2] < 42.4)) * (P[:, 0] < 16.2) * (1 - sstep(10.5, 12.5, P[:, 0]) * (P[:, 2] < 31) * (P[:, 2] > 21))
    o.append(eti(pelage(corps, 900, 1.75, sens, lambda P: np.where(P[:, 2] > 43, 3.4, 6.2) + 3.5 * sstep(-14, -24, P[:, 0]), lambda P: np.where(P[:, 2] > 43, .75, 1.15), nu, 3, robe, c0=.72, c1=1.45, arc=.30, lift=.26, seg=3), partie))
    joue = lambda P: gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(P[:, 1])[:, None], (4, 8.5, 45), (4, 3, 4))
    o.append(eti(pelage(corps, 60, 1.5, lambda P, N: np.stack([-.7 + 0 * P[:, 0], np.sign(P[:, 1]) * .75, -.55 + 0 * P[:, 0]], 1), 6.0, 1.0, joue, 5, robe, c0=.8, c1=1.5, lift=.55, seg=3), "TETE"))
    # ---- oreilles touffues, l'une ebrechee
    for s in (1, -1):
        for i, (c0, c1, L_, w_, nx) in enumerate(((ardoise * 2.2, gris * 1.6, 7.5, 1.5, -.5), (roux * .9, neige * 1.1, 5.5, 1.2, .8))):
            n = 13
            a = np.linspace(-1.1, 1.1, n)
            C = np.stack([2.2 + .6 * nx + 0 * a, s * (6.4 + 1.9 * np.sin(a) * 1.0), 55.6 + 2.0 * np.cos(a)], 1)
            d = np.stack([-.18 + .1 * nx + 0 * a, s * (.38 + .55 * np.sin(a)), 1.0 * np.cos(a * .8)], 1)
            l = L_ * (1.0 + .25 * np.cos(a)) * np.where((s < 0) & (np.abs(a - .35) < .25), .45, 1)
            q = touffes(C, d + g.normal(0, .07, d.shape), np.tile((nx, 0, .1), (n, 1)), l, w_, "peint_poil", c0, c1, 7 + i + s, 4, .10)
            o.append(eti(q, "ORG" if s > 0 else "ORD"))
        q = H.blob((1.8, s * 6.6, 56.0), (1.6, 3.0, 3.2), "peint_poil", sub=2)
        o.append(eti(net(teint(q, roux * .55), 0), "ORG" if s > 0 else "ORD"))
    # ---- yeux noirs et vifs, truffe, incisives, moustaches givrees
    for s in (1, -1):
        c, n = np.array((12.0, s * 4.75, 50.7)), unit((.62, s * .78, .10))
        b = H.blob(tuple(c), (2.15, 2.15, 2.15), "peint_oeil", sub=3)
        hl = c + unit(n + (.10, -s * .22, .42)) * 2.15
        teint(b, lambda P, N, c=c, n=n, hl=hl: mel(mel((.030, .016, .010), (.095, .045, .018), sstep(1.5, 1.95, np.linalg.norm((P - c) - np.outer((P - c) @ n, n), axis=1)) * sstep(.4, -.6, (P - c)[:, 2])), (.95, .95, 1.0), sstep(.62, .42, np.linalg.norm(P - hl, axis=1))), lambda P, N, hl=hl: .5 * sstep(.62, .42, np.linalg.norm(P - hl, axis=1)))
        o.append(eti(fige(net(b, 0)), "OEIL"))
        o.append(eti(paupiere(c, n, 2.15, "peint_poil", ardoise * 1.6, .16), "P2" if s > 0 else "P3"))
        for k in range(4):
            y0 = s * (2.6 + .5 * (k % 2))
            X = spline([(16.6 - .5 * k, y0, 47.2 - .6 * k), (17.4, s * 7, 47.6 - 1.4 * k), (15.0, s * 12.5, 47.8 - 2.6 * k)], 6)
            o.append(eti(net(teint(tube(X, [.13, .12, .11, .09, .07, .03], 4, M["peint_corne"]), (.62, .64, .68)), 60), "TETE"))
    tr = H.blob((19.0, 0, 48.9), (1.5, 2.1, 1.4), "peint_peau", sub=3)
    relief(tr, .10, 1.0, 3, 2, 0)
    o.append(eti(net(teint(tr, lambda P, N: mel((.060, .036, .040), (.014, .010, .012), sstep(.5, .1, np.hypot(np.abs(P[:, 1]) - .95, P[:, 2] - 48.6)))), 0), "P4"))
    for s in (1, -1):
        o.append(eti(fige(net(teint(H.blob((17.2, s * .72, 44.6), (.45, .68, 1.5), "peint_corne", sub=2), lambda P, N: mel((.55, .40, .18), (.70, .60, .42), sstep(44.6, 43.4, P[:, 2]))), 30)), "TETE"))
    # ---- mains et pieds
    for s in (1, -1):
        for k in range(4):
            b = np.array((14.0, s * (5.9 + .95 * k), 25.4 - .2 * k))
            X = [b, b + (2.3, -s * .35, -.9), b + (3.9, -s * .6, -2.4)]
            o.append(eti(net(teint(tube(spline(X, 5), [.85, .85, .72, .58, .42], 6, M["peint_peau"]), ardoise * 1.4), 60), "AVG" if s > 0 else "AVD"))
            o.append(eti(net(teint(tube([X[2] + (-.1, 0, .1), X[2] + (.7, 0, -.9), X[2] + (.75, 0, -2.0)], [.42, .30, .03], 5, M["peint_corne"]), (.075, .062, .055)), 60), "AVG" if s > 0 else "AVD"))
        for k in range(4):
            b = np.array((6.5, s * (9.4 + 1.6 * k), 2.2))
            l = (6.6, 8.0, 8.0, 6.4)[k]
            X = [b, b + (l * .6, s * (.12 * (k - 1.5)), .5), b + (l, s * .2 * (k - 1.5), -.8)]
            o.append(eti(net(teint(tube(spline(X, 5), [1.35, 1.30, 1.15, 1.05, .75], 6, M["peint_peau"]), ardoise * 1.5), 60), "JAG" if s > 0 else "JAD"))
            o.append(eti(net(teint(tube([X[2] + (-.2, 0, .2), X[2] + (1.2, 0, .1), X[2] + (2.4, 0, -1.2)], [.55, .42, .04], 5, M["peint_corne"]), (.075, .062, .055)), 60), "JAG" if s > 0 else "JAD"))
    # ---- echarpe rouge passe, a cotes, effilochee
    r0, r1, creme = np.array((.215, .040, .034)), np.array((.330, .075, .058)), np.array((.440, .380, .290))
    a = np.linspace(-.2, TAU + .35, 46)
    R_ = 10.0 + 1.3 * (a / TAU) + .5 * np.sin(a * 3)
    A = np.stack([3.0 + R_ * np.cos(a), (R_ * .96) * np.sin(a), 38.8 + 2.6 * -np.cos(a) + 1.1 * (a / TAU) + .5 * np.sin(a * 2)], 1)
    dh = unit(np.stack([-.34 * np.cos(a), -.34 * np.sin(a), np.ones(46)], 1))
    ray = (creme, lambda k: sstep(.62, .66, np.abs(((k * 9) % 1) - .5) * 2))
    o.append(eti(tricot(A, dh, 3.7, 1.75, 6, "peint_laine", r0, r1, None, 30, 3), "ECH"))
    PEN = np.array([(12.6, 4.5, 39.5), (14.9, 6.0, 35.5), (16.2, 6.8, 30), (16.8, 7.0, 24), (16.6, 6.6, 17.5)])
    B = spline(PEN, 24)
    o.append(eti(tricot(B, (0.10, 1, .12), np.interp(np.arange(24), [0, 4, 20, 23], [2.4, 3.3, 3.5, 3.3]), 1.05, 6, "peint_laine", r0, r1, ray, 26, 5), "P1"))
    kn = H.blob((13.2, 5.0, 38.6), (3.2, 3.6, 3.4), "peint_laine", (0, 20, 30), 3)
    relief(kn, .5, 2.2, 5, 2, .5)
    o.append(eti(net(teint(kn, lambda P, N: mel(r0 * .6, r1, .5 + .5 * np.sin(P[:, 1] * 3.2 + P[:, 2] * .8))), 0), "ECH"))
    fr = []
    for k in range(13):                                        # franges et mailles filees
        y = 6.6 + (k - 6) * .52
        b = np.array((16.6, y, 18.2 + .25 * g.random()))
        l = g.uniform(2.6, 5.2)
        fr.append((np.array([b, b + (.3 * g.normal(), .3 * g.normal(), -l * .5), b + (.6 * g.normal(), .7 * g.normal(), -l)]), [.42, .38, .16], r0, r1 * 1.1))
    for (x, y, z), d in (((-7.6, 4, 42.5), (-.8, .4, -.5)), ((-6.5, -6, 40), (-.6, -.7, -.6)), ((13.5, -2.5, 34.5), (.6, -.3, -1))):
        b = np.array((x, y, z), float)
        fr.append((np.array([b, b + np.array(d) * 1.6, b + np.array(d) * 2.4 + (0, 0, -1.8)]), [.35, .30, .10], r0, r1))
    q = tuyaux(fr, "peint_laine", 5)
    o.append(eti(q, lambda P: np.where(P[:, 2] < 25, "P1", "ECH").astype(object)))
    # une feuille de saule prise dans la laine, un bouton de bois
    q = H.blob((14.7, 3.2, 40.6), (.7, 1.7, 1.7), "peint_corne", (0, 12, 0), 2)
    o.append(eti(net(teint(q, lambda P, N: mel((.150, .085, .045), (.030, .018, .012), sstep(.45, .25, np.hypot(np.abs(P[:, 1] - 3.2) - .55, P[:, 2] - 40.6)))), 20), "ECH"))
    for q in o:                                                # le poil se couche sur la neige, il ne la traverse pas
        P = getV(q)
        if P[:, 2].min() < .15:
            P[:, 2] = np.where(P[:, 2] < 1.2, .15 + 1.05 * np.exp((P[:, 2] - 1.2) / 1.05), P[:, 2])
            setV(q, P)
    finir(o, "SM_C_Givrette", 29000, 1024, pied=(0, 60, .30), az=-32, el=16, vues=(("jeu", -38, 34), ("face", -24, 6, .60, (5, 0, 44)), ("cote", -90, 4), ("dos", 146, 22)))


# ================================================================== 9. Brumeloup
def brumeloup():
    reset()
    commun()
    PS.GR["degats"] = .5
    peinte("peint_poil", .88, streak=(.35, 1, 1), edge=.8, bump=.6, bump_scale=.7, ao=12, lo=.62, hi=1.2, genre=None)
    peinte("peint_peau", .62, edge=.8, ao=5, bump=.6, bump_scale=.7, lo=.6, hi=1.2, genre=None)
    peinte("peint_jonc", .80, edge=.8, ao=8, bump=.3, streak=(1, 1, .2), lo=.62, hi=1.25, genre=None)
    peinte("peint_lichen", .96, edge=.5, ao=8, bump=.5, genre=None)
    peinte("peint_corne", .48, edge=1.1, ao=4, bump=.5, genre="pierre")
    peinte("peint_gueule", .34, edge=.4, ao=6, bump=.4, genre=None)
    peinte("peint_oeil", .10, lueur_=True, edge=.2, ao=2, bump=0, genre=None)
    o = []
    g = np.random.default_rng(31)
    brume, nuit, pale = np.array((.165, .176, .190)), np.array((.040, .045, .055)), np.array((.360, .362, .350))
    rosee = np.array((.205, .135, .125))
    TP, TR, TS = np.array((90, 0, 132.0)), (0, 15, 0), 1.0
    # ---- corps : haut sur pattes, cotes saillantes, ventre creux
    OS_ = [(ell3((14, 0, 97), (30, 14, 24)), 0), (ell3((26, 0, 116), (19, 8.5, 10)), 9), (limb3([(2, 0, 104), (-26, 0, 106), (-48, 0, 104)], [15, 10.5, 11.5]), 9), (ell3((-50, 0, 98), (16, 11.5, 13)), 7),
           (limb3([(28, 0, 107), (54, 0, 121), (78, 0, 129)], [18.5, 13, 10.5]), 9), (limb3([(-62, 0, 102), (-88, 0, 90), (-110, 0, 68), (-122, 0, 46)], [6.0, 4.6, 3.6, 1.4]), 6),
           (miy(ell3((30, 8.6, 103), (12, 7.0, 20), rot(0, 18, 0))), 5), (miy(ell3((-45, 9.0, 84), (14.5, 7.0, 21), rot(0, -16, 0))), 6),
           (miy(limb3([(34, 10.5, 96), (18, 13.6, 76)], [9.0, 5.8])), 5), (miy(limb3([(18, 13.6, 76), (24, 14.2, 53), (29, 14.5, 30)], [5.8, 4.3, 3.5])), 2.5), (miy(ell3((29.5, 14.5, 29), (4.4, 4.2, 5.0))), 1.5), (miy(limb3([(29, 14.5, 29), (32, 15, 8)], [3.6, 3.7])), 1.5),
           (miy(limb3([(-44, 10, 82), (-29, 14.6, 62)], [11.5, 6.4])), 5), (miy(limb3([(-29, 14.6, 62), (-46, 14.4, 50), (-64, 14, 39)], [6.4, 4.4, 3.1])), 2.5), (miy(ell3((-64.5, 14, 39.5), (3.8, 3.4, 4.8))), 1.5), (miy(limb3([(-64, 14, 38), (-58.5, 14.3, 21), (-54, 14.5, 8)], [3.3, 2.9, 3.6])), 1.5)]
    for x, z in ((-54, 110), (-46, 113), (-37, 115), (-28, 116), (-19, 117), (-10, 118.5), (-1, 120)):       # l'echine a nu
        OS_.append((ell3((x, 0, z), (3.6, 2.2, 3.0)), 2.2))
    v = fonds(OS_, 1.15, 5)
    D = ronge(v.D, v, .9, 11, 3, .8)
    corps = v.mesh(D, M["peint_poil"], 6000, 1)
    P, N = getV(corps).astype(float), getN(corps).astype(float)
    x, y, z = P.T
    fl = sstep(4, 9, np.abs(y)) * sstep(-22, -10, x) * sstep(34, 20, x) * sstep(80, 88, z) * sstep(116, 108, z)          # cotes
    setV(corps, P + N * (fl * 1.15 * np.sin((x + .42 * (z - 98)) / 6.4 * TAU / 1.25))[:, None])
    fige(tailler(corps, 4.5, .3, 26, 3))
    BAL = [((-6, 1, 112), (10, 1, 92)), ((2, 1, 113), (17, 1, 90)), ((-46, 1, 96), (-34, 1, 78)), ((40, -1, 116), (22, -1, 100)), ((-20, -1, 110), (-8, -1, 97)), ((-15, -1, 111), (-2, -1, 95))]      # griffures : (haut, bas), signe = cote

    def bal(P, w=1.1):
        d = np.full(len(P), 99.0)
        for a, b in BAL:
            A, B = np.array((a[0], a[2]), float), np.array((b[0], b[2]), float)
            q = P[:, (0, 2)]
            t = np.clip((q - A) @ (B - A) / ((B - A) @ (B - A)), 0, 1)
            e_ = np.linalg.norm(q - A - t[:, None] * (B - A), axis=1) + 40 * (P[:, 1] * a[1] < 2)
            d = np.minimum(d, e_ / np.maximum(.25, np.sin(PI * np.clip(t, .06, .94))))
        return d / w

    def robe(P, N):
        x, y, z = P.T
        c = mel(brume, nuit, sstep(96, 116, z + 6 * fbm(P / 14, 2, 4)) * (x < 60) * .75 + sstep(44, 24, z) * .65 + sstep(-86, -116, x) * .8)
        c = mel(c, pale, sstep(.1, -.6, N[:, 2]) * sstep(70, 80, z) * .8 + gs(P, (52, 0, 104), (16, 12, 12)) * .7)
        c = mel(c, nuit * 1.3, sstep(.10, .34, fbm(P * (1, 1, .6) / 10, 3, 9)) * .55)
        c = mel(c, rosee, sstep(1.35, .8, bal(P)))
        return c * (1 + .18 * fbm(P / 6, 2, 3))[:, None]
    o.append(teint(corps, robe))

    def partie(P):
        x, y, z = np.asarray(P, float).T
        a = np.abs(y)
        g_ = np.full(len(P), "", object)
        br = (z < 80 + .1 * (x - 20)) & (x > 2) & (a > 4)
        ja = (z < np.where(x < -56, 92 + (x + 56) * 1.2, 72 - .55 * (x + 40))) & (x < -14) & (x > -84) & (a > 4)
        for q, k in ((br, "BR"), (ja, "JA")):
            g_[q & (y > 0)], g_[q & (y < 0)] = k + "G", k + "D"
        g_[(x < -66) & (a < 9) & (z > 42) & (g_ == "")] = "QUEUE"
        return g_
    eti(corps, partie)
    # ---- pattes
    for (cx, cy), nm, e_ in (((36, 15), "BR", 1.0), ((-50, 14.5), "JA", .94)):
        w = [(ell3((cx - 1, cy, 6.0), (8.2 * e_, 6.0 * e_, 5.0)), 0), (limb3([(cx - 4, cy, 10), (cx - 1, cy, 6)], [3.8, 4.6]), 3)]
        gr = []
        for k, (dx, dy) in enumerate(((6.0, -5.2), (9.0, -1.8), (9.2, 1.9), (6.2, 5.3))):
            w += [(ell3((cx + dx * e_, cy + dy * e_, 3.9), (4.6 * e_, 2.5 * e_, 3.3)), 1.4)]
            b = np.array((cx + (dx + 3.4) * e_, cy + dy * e_ * 1.06, 3.9))
            gr.append(np.array([b, b + (2.6, dy * .05, .5), b + (5.0, dy * .10, -1.6), b + (5.6, dy * .10, -3.6)]))
        w.append(("-", box((cx, cy, -20), (40, 40, 20)), .3))
        q = fonds(w, .72, 3)
        m_ = q.mesh(ronge(q.D, q, .35, 4, 5, .3), M["peint_poil"], 760, 1)
        fige(tailler(m_, 2.6, .25, 26, 5))
        teint(m_, lambda P, N: mel(brume * .75, nuit, sstep(8, 3, P[:, 2]) * .9))
        c_ = tuyaux([(X, [1.35, 1.2, .75, .08], (.035, .032, .034), (.135, .120, .105)) for X in gr], "peint_corne", 6, 60)
        for q in (m_, c_):
            r = reflet(q)
            o += [eti(q, nm + "G"), eti(r, nm + "D")]
    # ---- poil court et rude, plus long a la queue, aux coudes et aux cuisses
    def sens(P, N):
        x, y, z = P.T
        d = np.stack([-1.0 + 0 * x, np.sign(y) * .05, -.40 + 0 * x], 1)
        d = d + (np.array((-.35, 0, -1.0)) - d) * sstep(84, 72, z)[:, None]
        d = d + (np.array((-.55, 0, -.85)) - d) * (sstep(30, 46, x) * sstep(100, 108, z))[:, None]
        return d + (np.array((-.75, 0, -.85)) - d) * sstep(-68, -76, x)[:, None]
    ou = lambda P: (P[:, 2] > 44) * (bal(P, 1.6) > 1) * (1 + 1.6 * (P[:, 0] < -70) + .7 * (P[:, 2] > 104)) * (1 - .6 * (np.abs(P[:, 1]) > 7) * (P[:, 0] > -20) * (P[:, 0] < 30) * (P[:, 2] > 80) * (P[:, 2] < 108)) * np.where(P[:, 2] < 62, .7, 1)
    o.append(eti(pelage(corps, 500, 4.6, sens, lambda P: 9.5 + 9 * sstep(-70, -84, P[:, 0]) + 4 * (P[:, 2] > 106) - 3 * (P[:, 2] < 66), lambda P: np.where(P[:, 0] < -70, 2.0, 2.3), ou, 6, robe, c0=.75, c1=1.7, arc=.22, lift=.24, seg=3), partie))
    # ---- criniere de joncs : une crete raide, deux longs pans qui tombent
    LN = spline([(92, 0, 142), (76, 0, 139), (56, 0, 134), (38, 0, 128), (20, 0, 126), (0, 0, 121)], 40)
    jo, jof, vert = np.array((.205, .185, .115)), np.array((.075, .075, .050)), np.array((.110, .130, .070))
    pp, dd, ll, ww, ch, cc = [], [], [], [], [], []
    for i in range(46):                                        # crete
        k = g.random() ** .85
        c = LN[int(k * 39)]
        pp.append(c + (0, g.normal(0, 2.2), -4))
        dd.append((-.75 - .3 * k + g.normal(0, .1), g.normal(0, .22), .85 - .35 * k))
        ll.append(g.uniform(18, 32) * (1 - .35 * k))
        ww.append(g.uniform(1.0, 1.7))
        ch.append(.12)
        cc.append(jo if g.random() < .6 else vert)
    q = brins(pp, dd, ll, ww, jof, np.array(cc) * 1.25, "peint_jonc", ch, 4, 5, .3, (.7, 1, .8, .5, .04), .8)
    o.append(eti(q, "CRETE"))
    for s, nm in ((1, "P1"), (-1, "P2")):
        pp, dd, ll, ww, ch, cc = [], [], [], [], [], []
        for i in range(44):
            k = g.random() * .93
            c = LN[int(k * 39)]
            pp.append(c + (g.normal(0, 1.5), s * g.uniform(3, 8), -5 - g.uniform(0, 5)))
            dd.append((-.42 + g.normal(0, .18), s * (.72 + g.normal(0, .15)), .30 + g.normal(0, .15)))
            ll.append(g.uniform(30, 52) * (1 - .30 * k))
            ww.append(g.uniform(1.2, 2.3))
            ch.append(g.uniform(.75, 1.15))
            cc.append((jo, vert, np.array((.270, .245, .165)))[int(g.integers(0, 3))])
        o.append(eti(brins(pp, dd, ll, ww, jof, np.array(cc) * 1.15, "peint_jonc", ch, 6, 9 + s, .3, (.7, 1, .9, .7, .04), .5), nm))
    # ---- mousse grise : barbe du poitrail, coudes, ventre, dessous des joncs
    ga, gb = np.array((.150, .158, .135)), np.array((.330, .345, .300))
    P, N = surface(corps, 7000, 9, lambda P: (P[:, 2] > 72) * (P[:, 2] < 118) * (P[:, 0] > 20) * (P[:, 0] < 74) + .6 * (P[:, 2] < 88) * (P[:, 2] > 70) * (P[:, 0] > -20) * (P[:, 0] < 30))
    k = [i for i in range(len(P)) if N[i][2] < .25]
    k = np.array(k)[espace(P[k], 6.2)][:88]
    l_ = np.where(P[k][:, 0] > 26, g.uniform(16, 34, len(k)), g.uniform(8, 17, len(k)))
    o.append(eti(brins(P[k] - N[k] * 1.0, N[k] * .5 + np.array((-.1, 0, -.6)), l_, g.uniform(1.6, 3.0, len(k)), ga, gb, "peint_lichen", .5, 5, 12, .5, (.8, 1, .8, .5, .05), .7, .5), "BARBE"))
    # ---- tete : longue, creusee
    tt = []
    Lt = [(ell3((0, 0, 0), (13, 9.6, 9.4)), 0), (limb3([(8, 0, -1.5), (24, 0, -4.8), (37, 0, -6.2)], [7.4, 5.0, 4.0]), 5), (miy(ell3((3, 7.0, -3.5), (8, 3.6, 5.2))), 3), (miy(limb3([(7, 3.5, 6.5), (13, 6.6, 4.4), (15, 8.2, 1.2)], [2.6, 2.3, 1.2])), 1.8), (ell3((38.5, 0, -5.4), (3.6, 3.7, 3.4)), 1.5),
          (limb3([(10, 0, 4.4), (26, 0, .4), (37, 0, -2.6)], [2.4, 1.7, 1.5]), 2), ("-", miy(ell3((12.8, 7.2, 1.7), (3.4, 2.6, 2.3))), 1.0), ("-", miy(ell3((22, 5.6, -3.0), (9, 1.5, 1.6))), 1.5), ("-", box((46, 0, -30), (40, 20, 21.0)), .5)]
    vt = fonds(Lt, .72, 4)
    crane = vt.mesh(ronge(vt.D, vt, .5, 6, 5, .5), M["peint_poil"], 3000, 1)
    vj = fonds([(limb3([(-2, 0, -10.5), (16, 0, -13.0), (32, 0, -12.6)], [4.6, 3.6, 2.7]), 0), (miy(limb3([(-3, 5.2, -7), (12, 4.6, -11.6)], [3.4, 2.4])), 3), ("-", ell3((22, 0, -9.0), (16, 2.6, 2.4)), 1.0), ("-", box((40, 0, 11), (34, 20, 20.6)), .4)], .72, 4)
    mach = vj.mesh(ronge(vj.D, vj, .4, 6, 8, .4), M["peint_poil"], 1300, 1)
    CIC = [((10, 6.4, 6.6), (24, -2.0, -.5)), ((29, 4.0, -1.0), (33, -3.0, -1.6)), ((15, 8.0, 4.8), (12, 8.6, -5))]

    def tete_(P, N):
        x, y, z = P.T
        c = mel(brume * .95, nuit, sstep(1.5, -1.5, np.abs(y) - 3.2 + .05 * x) * sstep(-3, 2, z) * .7 + sstep(24, 36, x) * .75)
        c = mel(c, pale, gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(y)[:, None], (7, 7.5, -6), (8, 4, 4)) * 1.0 + sstep(-10.5, -13.5, z) * .6)
        c = mel(c, nuit * .8, gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(y)[:, None], (13, 7.2, 1.7), (4.0, 3.0, 3.0)) * 1.2)
        ded = (z > -10.6) * (z < -8.0) * (np.abs(N[:, 2]) > .55) * (x > 3) * (x < 37) * (np.abs(y) < 4.6)
        c = mel(c, (.105, .022, .026), ded)
        for a, b in CIC:
            a, b = np.array(a, float), np.array(b, float)
            t = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            c = mel(c, rosee * 1.15, sstep(1.25, .7, np.linalg.norm(P - a - t[:, None] * (b - a), axis=1)))
        return c * (1 + .18 * fbm(P / 4, 2, 3))[:, None]
    for q, nm in ((crane, "TETE"), (mach, "MACH")):
        fige(tailler(q, 2.6, .28, 26, 5))
        teint(q, tete_)
        tt.append(eti(q, nm))
    relief_ = H.blob((41.6, 0, -4.6), (2.4, 2.9, 2.2), "peint_peau", sub=3)
    relief(relief_, .16, 1.6, 3, 2, 0)
    tt.append(eti(net(teint(relief_, lambda P, N: mel((.034, .034, .038), (.006, .006, .008), sstep(.8, .3, np.hypot(np.abs(P[:, 1]) - 1.4, P[:, 2] + 4.9)))), 0), "TETE"))
    tt.append(eti(tuyaux([(spline([(4, 0, -10.6), (18, 0, -10.4), (28, 0, -9.9), (33, 0, -10.2)], 7), [2.2, 2.5, 2.1, .5], (.150, .030, .036), (.250, .070, .078))], "peint_gueule", 7), "MACH"))
    for s in (1, -1):
        ff = [((35.0, s * 2.7, -9.0), (.10, s * .10, -1), 6.4, .95, "TETE"), ((33.0, s * 2.3, -11.2), (.18, s * .14, 1), 5.2, .85, "MACH")]
        for i in range(6):
            x = 30 - 4.2 * i
            y = s * (3.4 + .30 * i)
            ff.append(((x, y, -8.8), (0, s * .1, -1), g.uniform(1.8, 2.9), .8, "TETE"))
            if i:
                ff.append(((x + 2, y * .86, -11.0), (0, s * .1, 1), g.uniform(1.6, 2.6), .75, "MACH"))
        for i in range(3):
            tt.append(eti(epines([(38.6 - .5 * i, s * (.6 + 1.0 * i), -9.0)], [(.1, 0, -1)], 2.0, .55, "peint_corne", (.30, .24, .15), (.56, .50, .38), 5, i, .05, (-1, 0, 0)), "TETE"))
        for b, d, l, r, nm in ff:
            tt.append(eti(epines([b], [d], l, r, "peint_corne", (.26, .20, .12), (.58, .52, .40), 5, 3, .16, (-1, 0, 0)), nm))
        c, n = np.array((12.6, s * 6.3, 1.7)), unit((.72, s * .66, .10))
        b = H.blob(tuple(c), (2.35, 2.35, 2.35), "peint_oeil", sub=3)
        an = lambda P, c=c, n=n: np.linalg.norm((P - c) - np.outer((P - c) @ n, n), axis=1) + 9 * ((P - c) @ n < 0)
        teint(b, lambda P, N, an=an: mel(mel((.74, .90, .86), (.30, .46, .47), sstep(1.0, 1.7, an(P))), (.008, .010, .012), np.maximum(sstep(.55, .38, an(P)), sstep(1.75, 1.95, an(P)))), lambda P, N, an=an: .62 * sstep(.5, .7, an(P)) * sstep(1.9, 1.6, an(P)))
        tt.append(eti(fige(net(b, 0)), "OEIL"))
        tt.append(eti(paupiere(c, n, 2.35, "peint_poil", nuit * 1.5, .16), "P3" if s > 0 else "P4"))
        # oreilles : l'une dechiree
        w = fonds([(limb3([(-6, s * 6.0, 6), (-8.5, s * 8.2, 14), (-11.5, s * 9.6, 22.5)], [4.4, 3.2, .5], None, ((1, -.4 * s, .1), .5)), 0), ("-", limb3([(-2.6, s * 7.6, 7), (-5.6, s * 9.4, 13.5), (-9.4, s * 10.0, 19.5)], [3.0, 2.0, .3]), .6)] + ([("-", ell3((-9, s * 11.2, 18.5), (3.2, 2.4, 3.0)), .3)] if s < 0 else []), .55, 3)
        q = fige(tailler(w.mesh(w.D, M["peint_poil"], 460, 1), 2.2, .25, 24))
        tt.append(eti(teint(q, lambda P, N: mel(mel(brume, nuit, sstep(12, 21, P[:, 2])), rosee * .8, sstep(.3, .75, N[:, 0]) * .55)), "ORG" if s > 0 else "ORD"))
        n_ = 7
        a = np.linspace(-.8, .8, n_)
        q = touffes(np.stack([-4.4 + 0 * a, s * (7.0 + 1.6 * a), 7.5 + 0 * a], 1), np.stack([-.25 + 0 * a, s * (.32 + .3 * a), 1 + 0 * a], 1), np.tile((1, 0, .1), (n_, 1)), g.uniform(5, 9, n_), .8, "peint_poil", brume * .8, pale, 5, 3, .1)
        tt.append(eti(q, "ORG" if s > 0 else "ORD"))
        for k in range(3):
            tt.append(eti(net(teint(tube(spline([(34 - 2 * k, s * 3.8, -6.5 - .4 * k), (33 - 2 * k, s * 9, -6.4 - 1.4 * k), (28 - 2 * k, s * 14, -7.5 - 2.6 * k)], 5), [.18, .15, .12, .09, .03], 4, M["peint_corne"]), (.42, .43, .43)), 60), "TETE"))
    P, N = surface(crane, 3000, 5, lambda P: (P[:, 0] < 9) * (P[:, 2] < 5) * (np.abs(P[:, 1]) > 4) * 1.0)
    k = espace(P, 3.2)[:46]
    tt.append(eti(touffes(P[k], np.stack([-.9 + 0 * k, np.sign(P[k][:, 1]) * .35, -.55 + 0 * k], 1), N[k], g.uniform(8, 13, len(k)), 1.5, "peint_poil", tete_(P[k], N[k]) * .8, np.clip(tete_(P[k], N[k]) * 1.9, 0, .6), 8, 3, .2), "TETE"))
    for q in tt:
        A_ = get_col(q, "anim")
        pose_(q, TR, TP, TS)
        set_col(q, "anim", A_)
        o.append(q)
    finir(o, "SM_C_Brumeloup", 29800, 1024, pied=(0, 100, .45), az=-36, el=16, vues=(("jeu", -38, 34), ("face", -28, 5, .52, (72, 0, 122)), ("cote", -90, 4), ("dos", 146, 22)))


# ================================================================== 10. Meulier
FARINE, ORGE = np.array((.470, .435, .360)), np.array((.340, .240, .085))


def bloc_(c, h, seed, col, n=520, rot_=(0, 0, 0), arr=.10, eclats=6, mat="peint_pierre", usure=.030, robe=None, fruit=.13, ciseau=.62):
    """Pierre de taille : boite de travers (fruit), aretes vives, coins ebreches, faces dressees au ciseau.
    h : demi-dimensions ; robe(P, N, C) -> couleur finale (repere du modele)."""
    seed = abs(int(seed))
    g = np.random.default_rng(seed)
    h = np.asarray(h, float)
    m = float(h.min())
    v = Vol(-h * (1.12 + fruit) - 1.5, h * (1.12 + fruit) + 1.5, float(h.max()) / 14)
    r = m * arr
    f_ = g.uniform(-fruit, fruit, 6)                           # aucune face n'est d'equerre
    X_, Y_, Z_ = np.broadcast_arrays(v.X, v.Y, v.Z)
    kx, ky = 1 + f_[0] * Z_ / h[2] + f_[1] * Y_ / h[1] * .5, 1 + f_[2] * Z_ / h[2] + f_[3] * X_ / h[0] * .5
    D = np.asarray(box((0, 0, 0), tuple(h), r)[0](X_ / kx, Y_ / ky, Z_ + h[2] * .5 * (f_[4] * X_ / h[0] + f_[5] * Y_ / h[1])), np.float32).copy()
    for _ in range(eclats):                                    # coins et aretes casses
        d = unit(g.choice([-1, 1], 3) * g.uniform(.25, 1, 3) * np.array([1, 1, 1]) * (g.random(3) > .22))
        if np.linalg.norm(d) < .5:
            continue
        s = (np.abs(d) * h).sum() * g.uniform(.66, .88)
        D = np.maximum(D, v.X * d[0] + v.Y * d[1] + v.Z * d[2] - s + m * .06 * np.sin(v.X / m * 5 + v.Y / m * 4 + seed))
    if ciseau and m > 9:                                       # une fente dans les grosses pierres
        d, e_ = unit(g.normal(size=3) * (1, 1, .4)), unit(g.normal(size=3))
        w_ = X_ * d[0] + Y_ * d[1] + Z_ * d[2] + m * .10 * np.sin((X_ + Y_ * .7 - Z_ * .8) / m * 2.6 + seed)
        D = np.maximum(D, np.where(X_ * e_[0] + Y_ * e_[1] + Z_ * e_[2] > m * .1, m * .045 - np.abs(w_), -9) - np.clip(-D - m * .30, 0, 99))
    D = ronge(D, v, m * usure * 1.5, m * .8, seed, m * usure * 1.6)
    q = v.mesh(D, M[mat], n, 1)
    if ciseau:
        tailler(q, m * ciseau, .72, 27, seed)
    place(q, tuple(np.asarray(c, float)), rot_)
    col = np.asarray(col, float) * g.uniform(.86, 1.14)

    def f(P, N):
        C = col * (1 + .24 * fbm(P / (m * .7) + seed, 3, seed))[:, None]
        return robe(P, N, C) if robe else C
    return fige(net(teint(q, f), 0))


def ble(P, D, L, seed=1, col=None):
    """Tiges de ble sec avec leurs epis : (tiges, epis)."""
    g = np.random.default_rng(seed)
    T_, ep, ed, el = [], [], [], []
    for p, d, l in zip(np.asarray(P, float), unit(np.asarray(D, float)), np.broadcast_to(L, (len(P),))):
        s = unit(np.array((g.normal(), g.normal(), 0.0)))
        X = spline([p - d * 4, p + d * l * .55 + s * l * .05, p + d * l * .92 + s * l * .16, p + d * l + s * l * .34 - (0, 0, l * .10)], 7)
        T_.append((X, [.75, .70, .60, .55], (.150, .125, .050), (.330, .250, .100)))
        u = unit(X[-1] - X[-2])
        T_.append((np.array([X[-1] - u * 1, X[-1] + u * 2.5, X[-1] + u * 8, X[-1] + u * 11.5]), [.7, 1.7, 1.5, .3], ORGE * .8, ORGE * 1.25))
        for k in range(5):
            ep.append(X[-1] + u * (2 + 1.8 * k))
            ed.append(u + unit(g.normal(size=3)) * .45)
            el.append(g.uniform(6, 10))
    q = tuyaux(T_, "peint_paille", 5)
    return q, epines(ep, ed, el, .32, "peint_paille", ORGE, ORGE * 1.4, 3, seed, .05)


def meule(c, R, e, seed=3, n=7000, mat="peint_pierre", ecl=()):
    """Vieille meule courante debout, face vers +X : rayonnage en huit secteurs, oeillard, rive ebrechee. Renvoie l'objet au centre, non place."""
    v = Vol((-e / 2 - 3, -R - 3, -R - 3), (e / 2 + 3, R + 3, R + 3), R / 60)
    X, Y, Z = np.broadcast_arrays(v.X, v.Y, v.Z)
    r = np.hypot(Y, Z)
    a = np.arctan2(Z, Y)
    qx, qr = np.abs(X + .8 * np.cos(r / 15)) - e / 2, r - R * (1 + .006 * np.sin(5 * a + seed))
    D = np.minimum(np.maximum(qx, qr), 0) + np.hypot(np.maximum(qx, 0), np.maximum(qr, 0)) - 2.0
    s = np.floor(a / (TAU / 8)) * (TAU / 8)                    # secteur, puis sillons paralleles a son premier rayon
    w = -Y * np.sin(s) + Z * np.cos(s)
    u = Y * np.cos(s) + Z * np.sin(s)
    pas = R / 4.6
    k = np.abs((w + pas * .06) / pas - np.round((w + pas * .06) / pas)) * pas
    sil = np.exp(-(k / (R * .026)) ** 4) * np.clip((r - R * .26) / (R * .06), 0, 1) * np.clip((u - .1 * R) / 4, 0, 1)
    D = D + sil * R * .040 * np.clip((X - e * .1) / (e * .2), 0, 1)
    D = np.maximum(D, R * .19 - r)                             # oeillard
    fel = np.abs(Y * .55 + (Z + R * .1) * .84 + 3.2 * np.sin(Y / 9) + 1.6 * np.sin(Z / 4.3))      # longue felure
    D = np.maximum(D, (R * .022 - fel) * (r > R * .2) * (Y * .84 - Z * .55 > 0) + -9 * ((r <= R * .2) | (Y * .84 - Z * .55 <= 0)))
    for y, z, rr in ecl:
        D = np.maximum(D, rr - np.sqrt((X * .55) ** 2 + (Y - y) ** 2 + (Z - z) ** 2) + 1.8 * np.sin(Y / 4) + 1.4 * np.sin(Z / 3.1 + X / 5))
    D = ronge(D, v, R * .007, R * .20, seed, R * .007)
    return net(v.mesh(D, M[mat], n, 1), 34)


def patine(P, N, C, farine=1.0, lichen=1.0, seed=4):
    """Lichens jaunes et gris, coulures sombres, farine blanchie sur le dessus et dans les creux."""
    f = fbm(P / 15, 3, seed)
    C = mel(C, np.array((.205, .165, .045)), sstep(.24, .36, fbm(P / 11 + 9, 3, seed + 2)) * sstep(-.3, .3, N[:, 2] + f) * .75 * lichen)
    C = mel(C, np.array((.215, .235, .190)), sstep(.22, .30, fbm(P / 8 + 3, 3, seed + 5)) * .7 * lichen)
    C = mel(C, np.asarray((.028, .026, .024)), sstep(.10, .40, fbm(P * (1, 1, .22) / 8, 3, seed + 7)) * sstep(.6, .0, np.abs(N[:, 2])) * .55)
    return mel(C, FARINE, sstep(.45, .92, N[:, 2] + .55 * f) * .72 * farine)


def pierres_():
    peinte("peint_pierre", .86, edge=1.4, ao=16, bump=.9, bump_scale=.45, lo=.55, hi=1.28, genre="pierre")
    peinte("peint_mortier", .97, edge=.6, ao=12, bump=1.0, bump_scale=.8, lo=.5, hi=1.25, genre=None)
    peinte("peint_paille", .84, edge=.7, ao=6, bump=.3, streak=(1, 1, .2), lo=.65, hi=1.2, genre=None)
    peinte("peint_bois", .86, edge=1.4, ao=10, bump=.8, bump_scale=.6, streak=(.15, 1, 1), lo=.5, hi=1.3, genre="bois")
    peinte("peint_oeil", .20, lueur_=True, edge=.3, ao=2, bump=0, genre=None)
    mk("rouille", (.150, .062, .030), .78, .35, lo=.35, hi=1.8, edge=1.6, ao=7)


def meulier():
    reset()
    commun()
    PS.GR["degats"] = .9
    pierres_()
    o = []
    g = np.random.default_rng(8)
    PC = [np.array(q) for q in ((.205, .185, .155), (.150, .145, .140), (.245, .215, .170), (.125, .115, .105))]
    grain = np.array((.300, .200, .070))
    NM = unit(np.array((.955, 0, -.295)))                      # la meule regarde un peu vers le sol
    CM = np.array((14, 0, 116.0))
    # ---- le corps de mortier, de terre et de grain qui tient les blocs
    EP, CO, WR = np.array((14, 54, 150.0)), np.array((24, 82, 100.0)), np.array((44, 78, 46.0))
    HA, GE, CH = np.array((-26, 27, 66.0)), np.array((-14, 33, 40.0)), np.array((-24, 34, 14.0))
    L = [(ell3((-22, 0, 118), (30, 48, 50)), 0), (ell3((-26, 0, 78), (26, 34, 24)), 12), (ell3((4, 0, 152), (26, 50, 24)), 14), (limb3([(10, 0, 160), (38, 0, 174)], [22, 15]), 10),
         (miy(limb3([EP, (EP + CO) / 2 + (0, 4, 2), CO]  , [25, 17, 15])), 10), (miy(limb3([CO, (CO + WR) / 2 + (2, 2, 0), WR], [15, 16, 13])), 4), (miy(limb3([WR, WR + (4, 0, -30)], [14, 17])), 4),
         (miy(limb3([HA, GE, CH], [21, 15, 13])), 8)]
    v = fonds(L, 3.0, 8)
    corps = v.mesh(ronge(v.D, v, 3.2, 18, 3, 3.4), M["peint_mortier"], 5600, 1)
    fige(tailler(corps, 6, .3, 32, 3))

    def terre(P, N):
        c = mel(np.array((.085, .068, .052)), np.array((.040, .034, .029)), sstep(-.1, .3, fbm(P / 16, 3, 4)))
        c = mel(c, grain, sstep(.08, .20, fbm(P / 13 + 6, 3, 9)) * .85)
        return mel(c, FARINE * .9, sstep(.2, .9, N[:, 2] + .6 * fbm(P / 9, 2, 6)) * .8)
    o.append(teint(corps, terre))

    def partie(P):
        P = np.asarray(P, float)
        x, y, z = P.T
        Q = np.stack([x, np.abs(y), z], 1)
        g_ = np.full(len(P), "", object)
        br = (np.abs(y) > 58) | (pres(Q, [EP + (4, 14, -10), CO, WR, WR + (4, 0, -30)], [18, 16, 14, 17]) < 1.1) & (np.abs(y) > 50)
        ja = (z < 60 + .1 * x) & (np.abs(y) > 10) & ~br
        for q, k in ((br, "BR"), (ja, "JA")):
            g_[q & (y > 0)], g_[q & (y < 0)] = k + "G", k + "D"
        return g_
    eti(corps, partie)
    pat = lambda P, N, C: patine(P, N, C)
    # ---- la meule
    q = meule(CM, 59, 30, 3, 5600, "peint_pierre", ((40, 44, 17), (-57, 14, 9), (-20, -58, 10)))
    a_ = math.degrees(math.asin(-NM[2]))
    place(q, tuple(CM), (4, a_, 0))

    def pm(P, N):
        X = (P - CM) @ NM
        r = np.linalg.norm(P - CM - X[:, None] * NM, axis=1)
        c = mel(np.array((.255, .232, .196)), np.array((.150, .140, .130)), sstep(-.15, .3, fbm(P / 17, 3, 8)))
        c = mel(c, np.array((.075, .062, .050)), sstep(.35, -.25, N @ NM) * (X > 0) * .75)            # sillons encrasses
        c = mel(c, grain * 1.1, sstep(.75, .35, N @ NM) * (X > 2) * (X < 17) * sstep(.02, .2, fbm(P / 12 + 2, 3, 3)) * .9)
        c = mel(c, FARINE * 1.1, sstep(26, 14, r) * .75 + sstep(.0, .3, fbm(P / 14 + 7, 3, 2)) * .35)
        return patine(P, N, c, .7, .8)
    o.append(eti(fige(teint(q, pm)), "LANT"))
    U = unit(np.cross((0, 1, 0), NM))                           # cerclage de fer, rompu en haut a gauche
    V_ = np.array((0, 1.0, 0))
    for dx in (-8.5, 7.5):
        a = np.linspace(1.35, 1.35 + TAU * .86, 46)
        rr = 60.8 + .7 * np.sin(a * 6)
        rr[-3:] += (1.5, 4, 8)
        X = CM + NM * dx + (np.cos(a) * rr)[:, None] * V_ - (np.sin(a) * rr)[:, None] * U * -1
        o.append(eti(net(tube(X, [2.4] * 46, 6, M["rouille"]), 40), "LANT"))
    # l'arbre de bois casse dans l'oeillard, le grain qui en coule
    ax = tuyaux([(np.array([CM - NM * 30, CM + NM * 12, CM + NM * 25]), [8.6, 8.4, 7.8], (.100, .072, .048), (.140, .100, .064))], "peint_bois", 9, 50)
    o.append(eti(ax, "LANT"))
    o.append(eti(epines([CM + NM * 25 + V_ * 4 * math.cos(k) + U * 4 * math.sin(k) for k in range(0, 7)], [NM + g.normal(0, .16, 3) for _ in range(7)], g.uniform(6, 15, 7), 2.8, "peint_bois", (.150, .108, .068), (.240, .180, .115), 4, 3, 0), "LANT"))
    Ub = U if U[2] < 0 else -U
    P = np.array([CM + NM * (17.0 + 2.0 * g.random()) + V_ * g.normal(0, 4.5) + Ub * (9 + 30 * g.random() ** 1.4) for _ in range(90)])
    o.append(eti(galets(P, np.tile(NM, (len(P), 1)), g.uniform(1.0, 1.9, len(P)), np.tile(ORGE * 1.1, (len(P), 1)) * g.uniform(.7, 1.3, (len(P), 1)), "peint_paille", 5, .8, .2, 5), "CAGE"))
    # ---- blocs
    BL = []
    for s, c_ in ((1, "G"), (-1, "D")):                        # epaules en claveaux, avant-bras en montants, poings en seuils
        k = 0 if s > 0 else 40
        BL += [((4, s * 61, 161), (30, 25, 18), 11 + k, 0, (s * 22, 8, s * 10), 620, "EP" + c_), ((8, s * 74, 141), (21, 12, 13), 19 + k, 3, (s * 30, 10, s * 6), 340, "EP" + c_), ((22, s * 82, 117), (15, 15, 17), 12 + k, 1, (s * 6, 14, 5), 400, "BR" + c_), ((33, s * 82, 77), (19, 20, 25), 13 + k, 2, (0, 16, s * -8), 620, "AR" + c_), ((47, s * 78, 25), (30, 25, 22), 14 + k, 0, (0, 2, s * 6), 700, "AV" + c_),
               ((-24, s * 32, 60), (20, 15, 15), 15 + k, 3, (0, -8, s * 8), 420, "P1" if s > 0 else "P2"), ((-18, s * 34, 34), (15, 15, 11), 16 + k, 1, (0, 6, 0), 380, "P3" if s > 0 else "P4"), ((-17, s * 35, 11), (24, 18, 11), 17 + k, 2, (0, 0, s * 4), 480, "PI" + c_)]
        for i, (dx, dy) in enumerate(((22, -15), (25, 0), (22, 15))):          # phalanges
            BL.append(((50 + dx, s * (78 + dy), 15), (9, 7, 14.5), 20 + i + k, 1 + i % 2, (0, 8, 0), 240, "AV" + c_))
    BL += [((-44, 0, 74), (17, 30, 17), 61, 1, (0, -10, 0), 520, "P5"), ((-46, 23, 110), (17, 22, 18), 62, 0, (4, -4, 8), 460, "CAGE"), ((-47, -22, 112), (17, 21, 17), 63, 3, (-3, -6, -6), 460, "CAGE"),
           ((-38, 2, 148), (20, 27, 17), 64, 2, (3, 16, 2), 500, "CAGE"), ((-26, 34, 140), (15, 14, 15), 65, 1, (10, 10, 20), 340, "CAGE"), ((-26, -35, 142), (16, 14, 15), 66, 0, (-12, 6, -16), 340, "CAGE"), ((-10, 12, 170), (18, 20, 11), 67, 3, (6, 14, 12), 420, "CAGE"), ((-8, -20, 168), (15, 15, 10), 68, 1, (-10, 10, -14), 340, "CAGE")]
    for c, h, sd, ic, r, n, nm in BL:
        o.append(eti(bloc_(c, h, sd, PC[ic], n, r, .10, 6, robe=pat), "EP" if nm.startswith("EP") else nm))
    # ---- tete : un linteau, deux braises de meunier, une machoire de pierre de seuil
    o.append(eti(bloc_((44, 0, 188), (21, 25, 12), 71, PC[2], 760, (0, 10, 0), .10, 7, robe=pat), "TETE"))
    o.append(eti(bloc_((40, 0, 174), (15, 19, 8), 72, PC[3], 380, (0, 8, 0), .14, 4, robe=lambda P, N, C: C * .6), "TETE"))
    o.append(eti(bloc_((46, 0, 161), (18, 21, 7.5), 73, PC[0], 520, (0, 14, 0), .12, 6, robe=pat), "MACH"))
    for s in (1, -1):
        o.append(eti(bloc_((58, s * 13, 180), (6, 8, 4.0), 75 + s, PC[1], 220, (s * -14, 12, 0), .2, 3, robe=pat), "TETE"))       # arcades
        q = H.blob((56.5, s * 10.5, 174.5), (2.6, 3.9, 2.9), "peint_oeil", (0, 0, 0), 2)
        c0 = np.array((58.5, s * 10.5, 174.5))
        o.append(eti(net(teint(q, lambda P, N, c0=c0: mel((1.0, .62, .16), (.60, .16, .02), sstep(1.0, 3.2, np.linalg.norm(P - c0, axis=1))), lambda P, N, c0=c0: .9 * sstep(4.0, 1.2, np.linalg.norm(P - c0, axis=1)) + .15), 0), "TETE"))
        for i in range(3):                                     # dents de gravats
            if (s, i) == (-1, 1):
                continue
            hd = (4.6, 3.0, 3.9, 2.6, 4.2, 3.4)[i + 3 * (s < 0)]
            o.append(eti(bloc_((61 - 2.5 * i, s * (4 + 6.6 * i) + g.normal(0, .7), 164.4 + hd), (2.6, g.uniform(2.0, 3.3), hd), 80 + i + 5 * s, PC[2], 120, (g.normal(0, 7), 14, g.normal(0, 14)), .3, 5, robe=lambda P, N, C: C * 1.1, fruit=.3), "MACH"))
    # ---- gravats dans les joints, corde de levage et crochet, ble qui a pris racine
    P, N, R = seme(corps, [(6.5, 9.5, 46), (3.5, 6, 110)], 7, lambda P: 1.0 * (P[:, 2] > 12), 1.0)
    col = np.array(PC)[g.integers(0, 4, len(P))]
    q = galets(P - N * R[:, None] * .2, N, R, col, "peint_pierre", 5, .7, .4, 7)
    o.append(eti(q, partie))
    a = np.linspace(0, TAU, 21)
    X = np.stack([34 + 24 * np.cos(a) * .92, 81 + 23.5 * np.sin(a), 90 + 4 * np.cos(a + 1)], 1)
    for dz in (0, 5.0):
        o.append(eti(net(tube(X * (1, -1, 1) - (0, 0, dz), [2.2] * 21, 6, M["corde"]), 50), "ARD"))
    o.append(eti(net(tube(spline([(56, -90, 86), (62, -92, 74), (61, -93, 58), (64, -92, 46)], 9), [1.8] * 9, 6, M["corde"]), 50), "ARD"))
    o.append(eti(net(tube(spline([(64, -92, 47), (64, -92, 41), (68, -92, 35), (64, -92, 29), (59, -92, 33)], 11), np.interp(np.arange(11), [0, 8, 10], [1.7, 1.6, .3]), 6, M["rouille"]), 50), "ARD"))
    P, N = surface(corps, 3000, 21, lambda P: (P[:, 2] > 150) * (P[:, 0] < 24) * 1.0 + .25 * (P[:, 2] > 120) * (P[:, 0] < -30))
    k = [i for i in range(len(P)) if N[i][2] > .2]
    pp = np.concatenate([[(-16, 6, 184), (-24, -4, 172), (6, -40, 180), (-8, 46, 176), (18, 44, 180), (-30, 18, 165), (0, -8, 178), (-20, -20, 172)], P[k][:6]])
    pp = np.concatenate([pp + g.normal(0, 3, pp.shape) * (1, 1, .2) for _ in range(2)])
    dd = np.stack([-.25 + g.normal(0, .22, len(pp)), pp[:, 1] / 120 + g.normal(0, .2, len(pp)), np.ones(len(pp))], 1)
    ti, ep = ble(pp - (0, 0, 9), dd, g.uniform(26, 44, len(pp)), 5)
    o += [eti(ti, "ROS"), eti(ep, "ROS")]
    finir(o, "SM_C_Meulier", 29800, 1024, pied=(0, 90, .45), az=-34, el=16, vues=(("jeu", -38, 34), ("face", -20, 5, .62, (30, 0, 140)), ("cote", -90, 4), ("dos", 146, 22)))


# ================================================================== 11. Meulot
def meulot():
    """Un galet de rive fendu en deux : le dessus fait couvercle, le dessous fait machoire. Quatre pattes de cailloux."""
    reset()
    commun()
    PS.GR["degats"] = .6
    pierres_()
    o = []
    g = np.random.default_rng(15)
    PC = [np.array(q) for q in ((.215, .195, .165), (.150, .145, .140), (.245, .215, .170), (.125, .115, .105))]
    C0 = np.array((2, 0, 45.0))
    fente = lambda X, Y: 42.5 + .10 * X + 2.6 * np.sin(X / 6.5 + 1) + 1.6 * np.sin(Y / 4.6) + 3.4 * np.exp(-((np.abs(Y) - 12) / 6) ** 2) * (X > 8)
    v = fonds([(ell3(tuple(C0), (31, 27, 23), rot(0, -8, 0)), 0)], 1.1, 5)
    X, Y, Z = np.broadcast_arrays(v.X, v.Y, v.Z)
    B = ronge(v.D, v, 1.6, 17, 3, 1.2)
    for d, s in (((.6, .5, .62), 27.0), ((-.7, .6, .35), 28.0), ((.2, -.85, .5), 27.5), ((-.4, -.3, .86), 24.0)):          # grands eclats
        d = unit(np.array(d))
        B = np.maximum(B, (X - C0[0]) * d[0] + (Y - C0[1]) * d[1] + (Z - C0[2]) * d[2] - s + .8 * np.sin(X / 4 + Y / 5))
    F_ = fente(X, Y)
    creux = np.sqrt(((X - 10) / 21) ** 2 + (Y / 18) ** 2 + ((Z - F_) / 9.5) ** 2) - 1       # le dedans de la gueule
    haut = np.maximum(np.maximum(B, F_ + .8 - Z), -creux * 9)
    bas = np.maximum(np.maximum(B, Z - F_ + .8), -creux * 9)
    for s in (1, -1):                                          # orbites
        haut = np.maximum(haut, 5.2 - np.sqrt((X - 27) ** 2 * .7 + (Y - s * 10.5) ** 2 + ((Z - 52.5) * 1.3) ** 2))

    def galet(P, N):
        c = mel(PC[2], PC[1], sstep(-.1, .3, fbm(P / 14, 3, 5)))
        c = mel(c, np.array((.300, .280, .240)), sstep(.86, .95, fbm(P * (1, .4, 1) / 22 + 4, 2, 6, ridged=True)) * .8)      # veine de quartz
        n_ = unit((P - C0) / (31, 27, 23))
        ded = sstep(.25, -.25, (N * n_).sum(1)) * (np.abs(P[:, 2] - fente(P[:, 0], P[:, 1])) < 9.5)
        c = patine(P, N, c, .9, .9, 7)
        c = mel(c, np.array((.050, .036, .026)), ded)
        return mel(c, ORGE * .8, ded * sstep(.05, .25, fbm(P / 5, 3, 3)) * .8)
    for D, n, nm in ((haut, 3400, "TETE"), (bas, 2400, "MACH")):
        q = v.mesh(D, M["peint_pierre"], n, 1)
        o.append(eti(fige(net(teint(q, galet), 0)), nm))
    for s in (1, -1):
        c0 = np.array((27.5, s * 10.5, 52.5))
        q = H.blob((24.6, s * 10.3, 52.3), (2.6, 3.1, 2.3), "peint_oeil", sub=3)
        o.append(eti(net(teint(q, lambda P, N, c0=c0: mel((1.0, .64, .18), (.60, .16, .02), sstep(1.2, 3.4, np.linalg.norm(P - c0, axis=1))), lambda P, N, c0=c0: .9 * sstep(4.2, 1.4, np.linalg.norm(P - c0, axis=1)) + .12), 0), "TETE"))
        o.append(eti(bloc_((23.8, s * 11.2, 57.4), (5.6, 7.4, 3.0), 30 + s, PC[0], 220, (s * -9 + 5, 20, s * 16), .8, 4, ciseau=.4, robe=lambda P, N, C: patine(P, N, C, .8, .3)), "TETE"))
    P, N = surface(o[0], 2600, 9, lambda P: (P[:, 0] < 16) * 1.0)      # gravier pris dans une croute de limon
    k = np.where(fbm(P / 13 + 4, 3, 14) > .06)[0]
    k = k[espace(P[k], 3.4)][:70]
    R = g.uniform(.9, 2.3, len(k))
    o.append(eti(galets(P[k], N[k], R, np.array(PC)[g.integers(0, 4, len(k))] * 1.1, "peint_pierre", 5, .75, .3, 6), "TETE"))
    for i, a in enumerate(np.linspace(-1.05, 1.05, 11)):       # dents de gravier
        x, y = 10 + 20.5 * math.cos(a), 18.5 * math.sin(a)
        for haut_ in (1, 0):
            if g.random() < .18:
                continue
            z = float(fente(np.array(x + .4), np.array(y)))
            l = g.uniform(2.6, 4.6)
            q = bloc_((x - (0 if haut_ else 1.8), y * (1 if haut_ else .93), z + (1.4 if haut_ else -1.4) * 1), (1.9, 1.9, l), 40 + i + 20 * haut_, PC[int(g.integers(0, 4))] * 1.25, 90, (0, 0, math.degrees(a)), .22, 4)
            o.append(eti(q, "TETE" if haut_ else "MACH"))
    # ---- pattes : trois cailloux chacune, liees de terre et de paille
    for i, (hx, hy, kx, ky, fx, fy) in enumerate(((17, 17, 30, 35, 37, 40), (-15, 18, -28, 35, -35, 40))):
        for s, c_ in ((1, "G"), (-1, "D")):
            sd = 50 + 10 * i + (5 if s < 0 else 0)
            h_, k_, f_ = np.array((hx, s * hy, 38.0)), np.array((kx, s * ky, 41.0)), np.array((fx, s * fy, 9.0))
            nm = ("BA", "BB", "BD", "BE")[2 * (s < 0) + i]
            for a, b, r, n in ((h_, k_, (8.6, 7.4), 260), (k_, f_, (8.2, 6.8), 260)):
                m_ = (a + b) / 2
                d = unit(b - a)
                L_ = float(np.linalg.norm(b - a)) / 2 + 2.5
                rx_, rz_ = math.degrees(math.atan2(math.hypot(d[0], d[1]), d[2])), math.degrees(math.atan2(d[1], d[0]))
                q = bloc_((0, 0, 0), (r[0], r[1], L_), sd, PC[(i + (n > 0) + sd) % 4], n, (0, 0, 0), .92, 3, robe=lambda P, N, C: C, fruit=.24, ciseau=.42)
                setV(q, getV(q))
                place(q, tuple(m_), (0, rx_, rz_))
                P, N = getV(q), getN(q)
                teint(q, patine(P, N, get_col(q, "peint")[:, :3], .7, .8, sd))
                o.append(eti(q, nm))
                sd += 1
            o.append(eti(bloc_((fx + 3, s * fy, 5.2), (9.5, 7.6, 5.2), sd, PC[(i + 1) % 4], 260, (0, 0, s * 14), .85, 3, ciseau=.42, robe=lambda P, N, C: patine(P, N, C, .4, .5)), {"BA": "BC", "BB": "FIX", "BD": "BF", "BE": "ECH"}[nm]))
            q = H.blob(tuple(k_), (5.6, 5.6, 5.6), "peint_mortier", sub=2)
            relief(q, .9, 4, sd, 2, .8)
            o.append(eti(net(teint(q, lambda P, N: mel((.080, .062, .046), ORGE * .7, sstep(.0, .25, fbm(P / 4, 2, 3)))), 0), nm))
            q = H.blob(tuple(h_ * (.92, .92, 1)), (7.4, 7.4, 6.4), "peint_mortier", sub=2)
            relief(q, 1.0, 5, sd, 2, .8)
            o.append(eti(net(teint(q, (.066, .052, .040)), 0), "MACH"))
    # ---- un bouquet de ble et de mousse sur le crane, un bout de cerclage rouille
    P = np.array([(-6 + g.normal(0, 3.4), g.normal(0, 4.5), 63.5) for _ in range(9)])
    ti, ep = ble(P, np.stack([-.30 + g.normal(0, .25, 9), g.normal(0, .32, 9), np.ones(9)], 1), g.uniform(10, 17, 9), 4)
    o += [eti(ti, "ROS"), eti(ep, "ROS")]
    P = np.array([(-6 + g.normal(0, 8), g.normal(0, 9), 0) for _ in range(46)])
    P[:, 2] = [float(z) for z in 45 + 23 * np.sqrt(np.clip(1 - ((P[:, 0] - 2) / 31) ** 2 - (P[:, 1] / 27) ** 2, 0, 1))]
    o.append(eti(brins(P - (0, 0, 2.6), np.stack([g.normal(-.2, .5, 46), g.normal(0, .5, 46), np.ones(46)], 1), g.uniform(4, 8.5, 46), g.uniform(1.3, 2.2, 46), (.050, .070, .020), (.150, .165, .055), "peint_paille", .3, 3, 6, .5), "TETE"))
    a = np.linspace(.35, 2.2, 15)
    X = np.stack([-27.5 * np.sin(a) * .55 - 12, 28.0 * np.cos(a) * 1.0, 47 + 21 * np.sin(a) * .9], 1)
    P0 = np.stack([(X[:, 0] - 2) / 32.0, X[:, 1] / 28.0, (X[:, 2] - 45) / 24.0], 1)
    P0 = unit(P0)
    o.append(eti(net(tube(C0 + P0 * (32.2, 28.2, 24.2), [1.9] * 15, 6, M["rouille"]), 40), "TETE"))
    finir(o, "SM_C_Meulot", 15500, 1024, pied=(0, 40, .4), az=-34, el=16, vues=(("jeu", -38, 34), ("face", -20, 6, .70, (10, 0, 44)), ("cote", -90, 4), ("dos", 146, 22)))


# ================================================================== 12. Rapaceau
def rapaceau():
    """Un jeune Rapace mal emplume : boule de duvet sale, bec d'adulte sur une tete d'enfant, plumes neuves encore en tuyau."""
    reset()
    commun()
    PS.GR["degats"] = .4
    peinte("peint_peau", .74, edge=.8, ao=5, bump=.8, bump_scale=.8, lo=.6, hi=1.2, genre=None)
    peinte("peint_duvet", .95, edge=.5, ao=8, bump=.4, bump_scale=1.2, streak=(1, 1, .4), lo=.66, hi=1.2, genre=None)
    peinte("peint_plume", .66, edge=1.0, ao=5, bump=.3, streak=(1, .3, .3), lo=.6, hi=1.25, genre=None)
    peinte("peint_bec", .40, edge=1.2, ao=4, bump=.6, bump_scale=.7, streak=(.35, 1, 1), lo=.5, hi=1.25, genre="pierre")
    peinte("peint_patte", .55, edge=1.0, ao=4, bump=.5, lo=.6, hi=1.2, genre=None)
    ecailles("peint_patte", 1.3, 1.0, (1, 1, 1.5), .45)
    peinte("peint_oeil", .08, lueur_=True, edge=.2, ao=1, bump=0, genre=None)
    o = []
    g = np.random.default_rng(14)
    hanche, genou, jarret, cheville = np.array((-3, 7.5, 41.0)), np.array((6.5, 9.0, 31.0)), np.array((-7.5, 9.0, 17.5)), np.array((.5, 9.0, 3.6))
    noir, brun, cendre = np.array((.026, .024, .030)), np.array((.105, .072, .046)), np.array((.265, .225, .170))
    ocre, ocref, rose = np.array((.420, .185, .030)), np.array((.230, .085, .018)), np.array((.290, .130, .105))
    # ---- corps rond sur des cuisses maigres, jabot plein, cou deplume
    L = [(ell3((-4, 0, 47), (17, 12.5, 13)), 0), (ell3((8, 0, 47.5), (10, 9.5, 10.5)), 6), (ell3((-17, 0, 49.5), (8.5, 7, 7)), 6), (limb3([(12, 0, 52), (17, 0, 58), (17.5, 0, 65)], [7.0, 4.6, 5.0]), 4),
         (ell3((20, 0, 69), (8.6, 7.2, 7.4)), 3), (miy(ell3((22.5, 4.8, 73.2), (4.4, 2.2, 1.7))), 1.6), (miy(ell3((20, 4.8, 66), (5, 2.6, 3.2))), 2),
         (miy(limb3([hanche, genou], [7.4, 3.6])), 4), (miy(limb3([(7, 9, 50), (-3, 12, 45.5)], [4, 2.4])), 2.5), ("-", miy(ell3((23.6, 6.4, 70.0), (3.0, 2.0, 2.6))), .8)]
    v = fonds(L, .72, 4)
    corps = v.mesh(ronge(v.D, v, .5, 6, 3, .6), M["peint_peau"], 4000, 1)
    fige(tailler(corps, 2.0, .28, 28, 3))

    def peau(P, N):
        c = mel(rose * .8, rose * 1.15, sstep(-.2, .3, fbm(P / 4, 3, 2)))
        c = mel(c, np.array((.100, .075, .090)), sstep(.05, .3, fbm(P / 5 + 3, 3, 6)) * .7 + gs(P * (1, 0, 1) + (0, 1, 0) * np.abs(P[:, 1])[:, None], (23.6, 6, 70), (4, 3, 3.6)) * .9)      # tour de l'oeil meurtri
        nu = np.clip(face(P) + cou_(P), 0, 1)
        return mel(mel(brun * .55, cendre * .45, sstep(-.1, .2, fbm(P / 5, 2, 9))), c, nu)
    face = lambda P: sstep(20.5, 24.5, P[:, 0]) * sstep(62, 65, P[:, 2])
    cou_ = lambda P: sstep(12, 16, P[:, 0]) * sstep(55.5, 58, P[:, 2]) * sstep(65, 62.5, P[:, 2])
    o.append(teint(corps, peau))

    def partie(P):
        x, y, z = np.asarray(P, float).T
        g_ = np.full(len(P), "", object)
        ja = (z < 40 - .2 * x) & (np.abs(y) > 3.5) & (x > -13)
        g_[ja & (y > 0)], g_[ja & (y < 0)] = "JAG", "JAD"
        return g_
    eti(corps, partie)

    def sens(P, N):
        x, y, z = P.T
        d = np.stack([-1 + 0 * x, np.sign(y) * .2, -.35 - .5 * sstep(3, 14, x)], 1)
        d = d + (np.array((-.6, 0, -.8)) - d) * (sstep(8, 15, x) * sstep(50, 56, z) * sstep(64, 60, z))[:, None]
        d = d + (np.array((-.95, 0, .55)) - d) * sstep(66, 72, z)[:, None]
        cu = sstep(3, 6, np.abs(y)) * sstep(40, 35, z)
        return d + (np.array((-.3, 0, -1.0)) - d) * cu[:, None]
    # ---- le duvet, en paquets colles, dans tous les sens
    P, N = surface(corps, 16000, 11, lambda P: (P[:, 2] > 29.5) * (1 - face(P)) * (1 - .86 * cou_(P)) * np.where(fbm(P / 6 + 8, 2, 4) > .34, .25, 1))
    k = espace(P, 1.95)
    P, N = P[k], N[k]
    x, y, z = P.T
    pq = fbm(P / 5.5, 2, 21)                                   # meches collees par paquets
    d = unit(sens(P, N) + np.stack([fbm(P / 7 + 30 * i, 2, 31 + i) for i in range(3)], 1) * 1.7 + g.normal(0, .20, P.shape))
    c = mel(brun, cendre, sstep(-.12, .16, pq))
    c = mel(c, noir * 1.8, sstep(-4, -16, x) * .45 + sstep(.12, .3, fbm(P / 9 + 5, 3, 7)) * .5)
    c = mel(c, cendre * 1.25, sstep(4, 12, x) * sstep(54, 46, z) * .55)
    l = np.where(z > 62, 5.0, np.where((z < 38) & (np.abs(y) > 3.5), 4.6, 7.6)) * g.uniform(.75, 1.35, len(P))
    o.append(eti(touffes(P, d, N, l, g.uniform(1.15, 1.9, len(P)) * np.where(z > 62, .82, 1.05), "peint_duvet", c * .72, c * 1.45, 3, 3, .34), partie))
    P, N = surface(corps, 1500, 12, lambda P: (P[:, 2] > 40) * (1 - face(P)) * (1 - cou_(P)))
    k = espace(P, 5.2)                                         # filaments qui depassent
    P, N = P[k], N[k]
    o.append(eti(epines(P, unit(N * .9 + sens(P, N) * .6 + g.normal(0, .35, P.shape)), g.uniform(7, 12, len(P)), .22, "peint_duvet", cendre * .8, cendre * 1.7, 3, 5, .3, (0, 0, -1)), partie))
    # ---- premieres vraies plumes : quelques-unes ouvertes, d'autres encore dans leur gaine
    P, N = surface(corps, 1800, 14, lambda P: sstep(8, 0, P[:, 0]) * sstep(48, 54, P[:, 2]) * (P[:, 2] < 62))
    k = espace(P, 6.0)[:20]
    P, N = P[k], N[k]
    o.append(eti(touffes(P + N * 1.2, unit(np.stack([-1 + 0 * P[:, 0], np.sign(P[:, 1]) * .3, .05 + 0 * P[:, 0]], 1) + g.normal(0, .22, P.shape)), N, g.uniform(8, 13, len(P)), g.uniform(1.8, 2.6, len(P)), "peint_plume", noir * 1.3, np.array((.050, .062, .080)), 8, 4, .16), ""))
    ga = []
    for s in (1, -1):
        for i in range(6):                                     # moignons d'aile
            kk = i / 5
            c0 = np.array((5 - 9 * kk, s * (11.2 + 1.8 * kk), 50.5 - 3.0 * kk))
            dd = unit((-1, s * (.30 + .28 * kk), -.55 + .5 * kk + g.normal(0, .12)))
            if (i + (s > 0)) % 3 == 0:
                ga.append((s, c0, dd, g.uniform(6.5, 9)))
                continue
            q = plume_(c0, dd, (0, s, .5), 11 + 6 * math.sin(PI * (.25 + .6 * kk)), 2.3, [(0, noir * 1.5, 0), (.6, (.034, .042, .054), 0), (1, ocref * (.5 + .6 * (i % 2)), 0)], 30 + i, .14, .20, "peint_plume", 6, .5)
            o.append(eti(q, "AIG" if s > 0 else "AID"))
    for s, c0, dd, l_ in ga:
        nm = "AIG" if s > 0 else "AID"
        o.append(eti(tuyaux([(np.array([c0, c0 + dd * l_ * .6, c0 + dd * l_]), [.55, .62, .45], (.130, .150, .175), (.260, .250, .230))], "peint_bec", 6), nm))
        o.append(eti(epines([c0 + dd * (l_ - .4)] * 4, [dd + g.normal(0, .35, 3) for _ in range(4)], g.uniform(2.4, 4, 4), .45, "peint_plume", noir * 1.5, ocref, 3, 4, .1), nm))
    for i in range(5):                                         # la queue : cinq plumes, dont une cassee
        kk = (i - 2) / 2
        c0, dd = np.array((-23.5, kk * 2.6, 51.0)), unit((-1, kk * .5, .30 - .1 * kk * kk + g.normal(0, .08)))
        if i == 3:
            dd = unit(dd + (0, .1, -.75))
        q = plume_(c0, dd, (0, kk * .5, 1), 13 + 3 * g.random() - 4 * (i == 3), 2.6, [(0, noir * 1.6, 0), (.6, (.034, .044, .058), 0), (.85, ocref, 0), (1, noir, 0)], 60 + i, .18, .10, "peint_plume", 6, .6)
        o.append(eti(q, "QUEUE"))
    # ---- crete naissante : des piquants d'ocre encore courts
    LC = spline([(24, 0, 75.2), (19, 0, 76.2), (14.6, 0, 72.5), (12.8, 0, 66)], 11)
    for i in range(11):
        kk = i / 10
        t_ = unit(LC[min(i + 1, 10)] - LC[max(i - 1, 0)])
        dd = unit(t_ * .75 + np.cross((0, 1, 0), t_) * (.62 + .2 * kk) + (0, g.normal(0, .30), 0))
        q = plume_(LC[i] + (0, g.normal(0, .9), 0) - dd, dd, (g.normal(0, .3), 1, 0), 5.5 + 5.5 * math.sin(PI * (.15 + .7 * kk)) + g.uniform(-1.5, 1.5), 1.15, [(0, ocref, 0), (.4, ocre, 0), (.8, ocre * 1.2, 0), (1, noir, 0)], 80 + i, .14, .12, "peint_plume", 5, .3)
        o.append(eti(q, "CRETE"))
    # ---- le bec, trop grand pour lui, avec sa dent d'eclosion
    B = [(ell3((29, 0, 68.6), (9.6, 4.4, 6.0)), 0), (limb3([(33, 0, 69.4), (40.5, 0, 67.6), (44.6, 0, 62.2), (44.4, 0, 58.2)], [4.9, 3.5, 1.9, .3]), 2), (ell3((28, 0, 73.6), (7.5, 1.5, 2.2)), 1.4)]
    vb = fonds(B, .46, 3)
    Db = np.maximum(vb.D, np.where(vb.X < 41.4, 64.9 + .02 * (vb.X - 28) ** 2 * (vb.X < 28) - vb.Z, -9))
    Db = np.maximum(Db, .8 - np.sqrt(((vb.X - 32.5) / 1.5) ** 2 + ((np.abs(vb.Y) - 4.0) / .9) ** 2 + ((vb.Z - 70.2) / .7) ** 2))
    Db = np.maximum(Db, 1.0 - np.sqrt((vb.X - 36.5) ** 2 + (vb.Y + 3.2) ** 2 + (vb.Z - 64.9) ** 2))
    bec = vb.mesh(ronge(Db, vb, .2, 3, 5, .3), M["peint_bec"], 1300, 1)
    vm = fonds([(limb3([(19.5, 0, 63.4), (29, 0, 62.4), (37, 0, 63.2), (40.8, 0, 63.6)], [3.8, 3.5, 2.3, .45]), 0)], .46, 3)
    mach = vm.mesh(ronge(np.maximum(vm.D, vm.Z - 64.2), vm, .2, 3, 8, .3), M["peint_bec"], 650, 1)
    corne = np.array((.200, .140, .085))
    for q, nm in ((bec, "TETE"), (mach, "MACH")):
        tailler(q, 1.7, .35, 24, 5)
        teint(q, lambda P, N: mel(mel(mel(corne * 1.4, np.array((.055, .042, .038)), sstep(32, 44, P[:, 0] + 2 * fbm(P / 3, 2, 3))), np.array((.46, .24, .075)), sstep(28.5, 24, P[:, 0]) * .9), (.032, .022, .020), sstep(.12, .35, fbm(P * (.4, 1, 1) / 1.7, 3, 7)) * .7))      # commissures jaunes d'oisillon
        o.append(eti(fige(q), nm))
    o.append(eti(epines([(43.0, 0, 67.2)], [(.8, 0, .7)], [2.0], .8, "peint_bec", (.42, .36, .26), (.62, .56, .44), 4, 3, 0), "TETE"))
    o.append(eti(net(teint(H.blob((26.5, 0, 64.6), (8.6, 2.8, .9), "peint_peau", sub=2), (.170, .024, .028)), 0), "TETE"))
    o.append(eti(tuyaux([(spline([(20, 0, 64.4), (29, 0, 64.6), (34.5, 0, 64.8)], 5), [1.4, 1.4, .3], (.22, .04, .05), (.28, .06, .08))], "peint_peau", 6), "MACH"))
    for s in (1, -1):
        c0, n = np.array((23.4, s * 5.5, 70.2)), unit((.42, s, .08))
        b = H.blob(tuple(c0), (2.75, 2.75, 2.75), "peint_oeil", sub=3)
        an = lambda P, c0=c0, n=n: np.linalg.norm((P - c0) - np.outer((P - c0) @ n, n), axis=1) + 9 * ((P - c0) @ n < 0)
        teint(b, lambda P, N, an=an: mel(mel((.95, .56, .08), (.58, .15, .02), sstep(1.3, 2.0, an(P))), (.005, .004, .004), np.maximum(sstep(1.20, 1.0, an(P)), sstep(2.05, 2.3, an(P)))), lambda P, N, an=an: .40 * sstep(1.0, 1.25, an(P)) * sstep(2.2, 1.9, an(P)))
        o.append(eti(fige(net(b, 0)), "TETE"))
        o.append(eti(cordon([(18.2, s * 6.6, 73.0), (22.6, s * 7.0, 73.2), (27.0, s * 5.0, 71.4), (29.4, s * 3.6, 70.4)], [.8, 1.3, 1.1, .3], "peint_peau", rose * .55, 6, 8, 3), "TETE"))
    # ---- pattes de heron, genoux noueux, doigts trop longs
    pt = [(limb3([genou + (-.6, 0, .6), (genou + jarret) / 2 + (.4, 0, 0), jarret], [3.2, 2.0, 1.75]), 0), (ell3(tuple(jarret + (-.7, 0, .2)), (2.7, 2.4, 2.8)), 1), (limb3([jarret, (jarret + cheville) / 2, cheville], [1.75, 1.40, 1.8]), .8)]
    griffes = []
    for dx, dy, r, l_ in ((14, .4, 1.45, 4), (10.5, 7.2, 1.3, 3.5), (9.5, -5.6, 1.35, 0), (-7.5, -1.2, 1.1, 3)):
        b = cheville + (0, 0, -.8)
        e_ = np.array((cheville[0] + dx, 9 + dy, 1.2 if l_ else 4.4))
        m_ = (b + e_) / 2 + (0, 0, .9 if l_ else 1.5)
        pt += [(limb3([b, m_, e_], [1.6, r, r * .9]), .8), (ell3(tuple(m_ + (0, 0, -.4)), (r * 1.3, r * 1.25, r * 1.05)), .5), (ell3(tuple(e_), (r * 1.2, r * 1.15, r)), .5)]
        u = unit(np.array((dx, dy, 0.0)))
        griffes.append([e_ + u * .5 + (0, 0, .3), e_ + u * l_ * .6 + (0, 0, .6), e_ + u * l_ * 1.05 + (0, 0, -1.0)] if l_ else [e_ + (0, 0, .3), e_ + u * 3 + (0, 0, 3.0), e_ + u * 6.2 + (0, 0, 1.4), e_ + u * 6.4 + (0, 0, -1.6)])
    vp = fonds(pt, .42, 3)
    pat = vp.mesh(ronge(vp.D, vp, .2, 3, 5, .25), M["peint_patte"], 1900, 1)
    tailler(pat, 1.4, .3, 26, 5)
    teint(pat, lambda P, N: mel(mel((.250, .165, .085), (.105, .078, .060), sstep(-.1, .25, fbm(P / 3, 3, 6))), (.046, .038, .034), sstep(7, 2, P[:, 2]) * .6))
    pat = [fige(pat)]
    for i, q in enumerate(griffes):
        pat.append(tuyaux([(spline(q, 6), [1.0, .85, .5, .08], (.060, .048, .042), (.260, .210, .150))], "peint_bec", 5, 60))
    for q in pat:
        P = getV(q)
        P[:, 2] = np.maximum(P[:, 2], .05)
        setV(q, P)
        o += [eti(q, "JAG"), eti(reflet(q), "JAD")]
    finir(o, "SM_C_Rapaceau", 25500, 1024, pied=(0, 60, .4), az=-32, el=16, vues=(("jeu", -38, 34), ("face", -28, 6, .62, (16, 0, 60)), ("cote", -90, 4), ("dos", 146, 22)))


# ================================================================== 13. Vasard
def meches(corps, n, pas, sens, l, w, ou, seed, robe, mat="peint_poil", c0=.66, c1=1.34, lift=.20, arc=.26, tir=16000):
    """Laine en meches de neuf triangles : assez legeres pour couvrir une grosse bete."""
    P, N = surface(corps, tir, seed, ou)
    k = espace(P, pas)[:n]
    P, N = P[k], N[k]
    m = len(P)
    g = np.random.default_rng(seed + 50)
    d = np.asarray(sens(P, N), float) * np.ones((m, 3)) + g.normal(0, .17, (m, 3))
    d = unit(unit(d - N * ((d * N).sum(1) * .9)[:, None]) + N * lift)
    L, W = l(P) * g.uniform(.70, 1.30, m), w(P) * g.uniform(.8, 1.25, m)
    s = unit(np.cross(d, N))
    cb = g.normal(0, .16, m) * L                                # chaque meche part un peu de travers
    V = []
    for t, q in ((0, .8), (.48, 1.0)):
        X = P - N * (W * .4)[:, None] + d * (L * t)[:, None] + N * (L * arc * (t - .75 * t * t))[:, None] + s * (cb * t * t)[:, None]
        V += [X - s * (W * q)[:, None], X + N * (W * q * .62)[:, None], X + s * (W * q)[:, None]]
    V.append(P - N * (W * .4)[:, None] + d * L[:, None] + N * (L * arc * .25)[:, None] + s * cb[:, None])
    V = np.stack(V, 1)
    o0 = np.arange(m) * 7
    F = [tuple(int(o + q) for q in f_) for o in o0 for f_ in ((0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6))]
    q = mesh("meches", V.reshape(-1, 3), F, M[mat])
    bpy_normales(q)
    c = robe(P, N) * g.uniform(.80, 1.18, m)[:, None]
    f = np.array([.9, 1.1, .9, 1.0, 1.2, 1.0, 0]) * np.array([c0, c0, c0, (c0 + c1) / 2, (c0 + c1) / 2, (c0 + c1) / 2, 0]) + np.array([0, 0, 0, 0, 0, 0, c1])
    teint(q, np.clip(c[:, None] * f[None, :, None], 0, .92).reshape(-1, 3))
    return net(q, 30)


def coquille(c, n, d, R, w, h, cotes, seed, c0, c1, nacre=0.0, mat="peint_coque"):
    """Valve de moule, d'huitre ou de peigne posee sur la peau : c charniere, n dehors, d vers le bord. Dessus bombe et dessous plat."""
    g = np.random.default_rng(seed)
    n, d = unit(np.asarray(n, float)), np.asarray(d, float)
    d = unit(d - n * (d @ n))
    b = np.cross(n, d)
    nu, nv = 8, 5
    a = np.linspace(-1, 1, nu)
    r = np.linspace(.04, 1, nv)
    A, B_ = np.meshgrid(a, r)
    th = A * 1.36
    bord = 1 + .06 * np.sin(th * cotes * 1.7 + seed) + .05 * np.sin(th * 5 + seed * 2)
    X = B_ * np.cos(th * .92) * bord
    Y = B_ * np.sin(th) * bord * w
    Z = h * np.sqrt(np.clip(1 - (1.55 * (B_ - .42)) ** 2, .02, 1)) * (1 - .55 * A ** 2) * (1 + .10 * np.cos(th * cotes)) - h * .12 * (B_ > .98)
    H_ = np.asarray(c, float) + R * (X[..., None] * d + Y[..., None] * b + Z[..., None] * n)
    m = nu * nv
    V = np.concatenate([H_.reshape(-1, 3), (np.asarray(c, float) + R * .45 * d - n * R * .10)[None]])
    F = [(i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu - 1)]
    tour = [(nv - 1) * nu + j for j in range(nu)] + [i * nu + nu - 1 for i in range(nv - 2, -1, -1)] + [j for j in range(nu - 2, -1, -1)] + [i * nu for i in range(1, nv - 1)]
    F += [(tour[(i + 1) % len(tour)], tour[i], m) for i in range(len(tour))]                     # le dessous, invisible : un simple bouchon
    q = mesh("coquille", V, F, M[mat])
    bpy_normales(q)
    st, aa = B_.ravel(), A.ravel()
    an = .5 + .5 * np.sin(st * 26 + 2 * np.sin(aa * 4 + seed))                                  # stries de croissance
    C = mel(np.asarray(c0, float), np.asarray(c1, float), an * .6 + .4 * st)
    C = mel(C, (.42, .43, .40), nacre * sstep(.93, 1.0, st) * .6)
    s_ = fbm(V[:m] / 7.5 + 3, 3, 6)
    C = mel(C, (.062, .052, .034), np.clip(sstep(-.20, .20, s_) * .85 + sstep(.50, .05, st) * .60, 0, .94))       # vase sechee dans les creux
    C = mel(C, (.058, .078, .026), sstep(.10, .34, fbm(V[:m] / 11 + 9, 3, 15)) * .60)
    teint(q, np.concatenate([C, C[:1] * .5]))
    return net(q, 50)


def escargot(c, ax, R, tours, seed, c0, c1, plat=.55, mat="peint_coque", seg=8):
    """Coquille d'escargot d'eau, enroulee autour de ax."""
    ax = unit(np.asarray(ax, float))
    u = unit(np.cross(ax, (.3, .8, .5)))
    w = np.cross(ax, u)
    n = int(11 * tours)
    a = np.linspace(0, TAU * tours, n)
    k = np.linspace(.10, 1, n) ** 1.35
    X = np.asarray(c, float) + R * ((k * .60 * np.cos(a))[:, None] * u + (k * .60 * np.sin(a))[:, None] * w + (plat * (1 - k) * 1.35)[:, None] * ax)
    q = tube(X, R * .44 * k, seg, M[mat])
    P = getV(q)
    i = np.argmin(((P[:, None] - X[None]) ** 2).sum(2), 1)
    s = i / (n - 1)
    st = .5 + .5 * np.sin(s * 120)
    K = mel(mel(np.asarray(c0, float), np.asarray(c1, float), st * .5 + .5 * s), np.asarray(c0, float) * .35, sstep(.955, 1.0, s) * .8)
    N_ = ((P - X[i]) @ ax) / (R * .44 * k[i] + 1e-6)                                            # -1 dessous, +1 dessus de la spire
    K = mel(K, (.062, .052, .034), sstep(-.16, .24, fbm(P / (R * .42) + seed, 3, seed % 50)) * .72 + sstep(.1, -.8, N_) * .5)
    teint(q, mel(K, (.050, .070, .022), sstep(.06, .32, fbm(P / (R * .3) + 9, 3, 3 + seed % 50)) * .65))
    return net(q, 40)


VAS = [(-76, 13, 14), (-56, 21, 21), (-33, 28, 28), (-8, 32, 32), (17, 31, 32), (40, 26, 30), (58, 20, 30)]      # anneaux : x, rayon, hauteur du centre


def vasard():
    reset()
    commun()
    PS.GR["degats"] = .5
    peinte("peint_vase", .34, edge=.8, ao=14, bump=.9, bump_scale=.5, lo=.5, hi=1.25, genre=None)
    peinte("peint_coque", .46, edge=1.4, ao=8, bump=.7, bump_scale=.7, lo=.55, hi=1.3, genre="pierre")
    peinte("peint_bois", .82, edge=1.3, ao=8, bump=.9, bump_scale=.6, streak=(.2, 1, 1), lo=.5, hi=1.3, genre="bois")
    peinte("peint_herbe", .78, edge=.8, ao=6, bump=.2, lo=.6, hi=1.2, genre=None)
    peinte("peint_oeil", .06, lueur_=True, edge=.2, ao=1, bump=0, genre=None)
    o = []
    g = np.random.default_rng(31)
    vase, creme, noir = np.array((.105, .088, .060)), np.array((.330, .270, .185)), np.array((.030, .027, .024))
    # ---- le ver : sept anneaux gras, ventre pale et plat, bourrelets qui servent de pieds
    L = []
    for i, (x, r, z) in enumerate(VAS):
        L.append((ell3((x, 0, z), (r * .62 + 6, r * 1.04, r)), 0 if i == 0 else 3.2))
        if 0 < i < 6:
            L.append((miy(ell3((x + 1, r * .66, 6.5), (7.5, 7.5, 7.0))), 4.0))
    L += [(limb3([(-80, 0, 13), (-92, 0, 8)], [9, 3.5]), 4), (ell3((66, 0, 36), (13, 15, 14)), 5)]
    v = fonds(L, 1.45, 5)
    X, Y, Z = np.broadcast_arrays(v.X, v.Y, v.Z)
    D = v.D + 1.1 * np.exp(-((((X + 3 * np.abs(Y) / 30) / 7.6) % 1 - .5) / .13) ** 2) * (X < 62)      # plis fins entre les anneaux
    D = np.maximum(D, .3 - Z)
    corps = v.mesh(ronge(D, v, 1.2, 12, 3, 1.0), M["peint_vase"], 6600, 1)
    fige(tailler(corps, 3.2, .25, 30, 3))

    def chair(P, N):
        x, y, z = P.T
        c = mel(vase, vase * .55, sstep(-.1, .3, fbm(P / 13, 3, 4)))
        c = mel(c, creme, sstep(.25, -.75, N[:, 2]) * .8 * sstep(34, 14, z) + gs(P, (66, 0, 36), (16, 18, 16)) * .35)
        c = mel(c, np.array((.185, .080, .060)), sstep(.10, .34, fbm(P * (1, .5, .5) / 5 + 7, 3, 9)) * sstep(40, 15, z) * .5)      # veines rosies sous le ventre
        c = mel(c, np.array((.060, .078, .030)), sstep(.05, .35, fbm(P / 9 + 3, 3, 12)) * sstep(.1, .7, N[:, 2]) * .75)
        return mel(c, noir * 1.2, sstep(5, .5, z) * .6)
    o.append(teint(corps, chair))
    # ---- tete : une capsule de corne noire, bouche de travers, yeux par grappes
    vt = fonds([(ell3((76, 0, 37), (13, 13.5, 12)), 0), (ell3((84, 0, 33), (8, 10, 7.5)), 4), (miy(ell3((78, 8, 43), (7, 4.5, 4.5))), 3), ("-", ell3((92, 0, 30.5), (8, 7.0, 4.6)), 1.2)], .8, 4)
    Xt = np.broadcast_to(vt.X, vt.D.shape)
    tete = vt.mesh(ronge(vt.D + .9 * np.exp(-(vt.Y / .7) ** 2) * (Xt < 86), vt, .6, 7, 6, .7), M["peint_coque"], 2200, 1)
    tailler(tete, 2.2, .35, 26, 4)
    o.append(eti(fige(teint(tete, lambda P, N: mel(mel(np.array((.075, .042, .024)), noir, sstep(-.1, .25, fbm(P / 6, 3, 5))), np.array((.180, .040, .034)), gs(P, (88, 0, 30.5), (5, 7, 4)) * 1.2))), "TETE"))
    for s in (1, -1):
        for i, (dx, dy, dz, r) in enumerate(((84.0, 8.6, 41.5, 2.5), (80.0, 11.2, 42.5, 1.9), (86.6, 6.0, 43.0, 1.7), (81.5, 8.8, 45.6, 1.5), (77, 12.6, 39.5, 1.4))):
            c0 = np.array((dx, s * dy, dz))
            hl = c0 + unit((.7, s * .35, .65)) * r
            b = H.blob(tuple(c0), (r, r, r), "peint_oeil", sub=2)
            o.append(eti(fige(net(teint(b, lambda P, N, hl=hl, r=r: mel((.018, .020, .012), (.80, .92, .45), sstep(r * .75, r * .3, np.linalg.norm(P - hl, axis=1))), lambda P, N, hl=hl, r=r: .55 * sstep(r * .8, r * .3, np.linalg.norm(P - hl, axis=1))), 0)), "TETE"))
    # ---- machoires de bois flotte : deux fourches grises, polies, garnies d'echardes
    gris0, gris1 = np.array((.175, .155, .130)), np.array((.330, .305, .265))
    for s, nm, ex in ((1, "BA", 1.0), (-1, "BB", .90)):
        A = spline([(80, s * 11, 31), (90, s * 21, 30), (103, s * 23 * ex, 29), (113 * (.5 + .5 * ex), s * 14, 27.5), (116 * (.5 + .5 * ex), s * 5.5, 26.5)], 15)
        T_ = [(A, np.interp(np.linspace(0, 1, 15), [0, .12, .45, .85, 1], [4.6, 5.4, 4.6, 2.6, .5]), gris0, gris1)]
        for k_, l_, up in ((5, 9, .5), (8, 12, -.1), (10, 8, .35)):
            d = unit((.35, -s * 1.0, up))
            T_.append((np.array([A[k_], A[k_] + d * l_ * .5, A[k_] + d * l_ + (0, 0, .8)]), [2.6, 1.7, .25], gris0, gris1 * 1.1))
        T_.append((np.array([A[4], A[4] + (1, s * 5, 3), A[4] + (4, s * 11, 4)]), [2.4, 1.7, .7], gris0 * .8, gris1))      # chicot mort, vers dehors
        q = tuyaux(T_, "peint_bois", 8, 50)
        relief(q, .55, 3.2, 7 + s, 3, .8, etire=(.35, 1, 1))
        o.append(eti(fige(q), nm))
        o.append(eti(escargot(A[3] + (0, s * 2.6, 3.4), (.2, s * .7, .7), 3.6, 2.2, 5 + s, (.150, .105, .060), (.330, .250, .150), .5, seg=6), nm))
    # ---- le fourreau : coquilles cimentees en tuiles, de la queue vers la tete
    moule, huitre, brune = (np.array((.026, .032, .062)), np.array((.090, .105, .165))), (np.array((.118, .106, .086)), np.array((.240, .218, .178))), (np.array((.092, .050, .026)), np.array((.205, .128, .068)))
    P, N = surface(corps, 9000, 5, lambda P: sstep(18, 30, P[:, 2]) * (P[:, 0] < 52) * (P[:, 0] > -78) * 1.0)
    k = np.where(N[:, 2] > -.10)[0]
    k = k[espace(P[k], 10.6)]
    k = k[np.argsort(P[k, 0])]
    for j, i in enumerate(k):
        t_ = [(moule, 1.0, 8, .62, .9), (huitre, 1.25, 5, .95, .5), (brune, 1.05, 11, .85, .3), (moule, 1.15, 8, .55, .9)][int(g.integers(0, 4))]
        (c0, c1), e_, ct, w, na = t_
        R = g.uniform(11, 15.5) * e_ * (.62 + .38 * sstep(-80, -40, P[i, 0]))
        d = np.array((-1.0, np.sign(P[i, 1]) * .25, -.10)) + g.normal(0, .30, 3)
        n = unit(N[i] + .34 * np.array((1.0, 0, 0)) + g.normal(0, .13, 3))
        o.append(coquille(P[i] - N[i] * .6 + np.array((R * .40, 0, 0)), n, d, R, w, .40, ct, 100 + j, c0 * g.uniform(.8, 1.25), c1 * g.uniform(.8, 1.2), na))
    # ---- quelques grands escargots d'etang, des galets, un manche d'outil casse, des herbes d'eau
    for j, (c0, ax, R, t_) in enumerate((((-6, 5, 67), (-.50, .42, .76), 31, 3.0), ((-36, -12, 57), (-.5, -.6, .7), 13.5, 2.6), ((22, -17, 62), (.1, -.7, .75), 12, 2.6), ((-22, 27, 45), (-.2, .95, .35), 10, 2.4), ((32, 17, 58), (.3, .6, .75), 8.5, 2.4), ((-58, 5, 42), (-.6, .2, .75), 9, 2.3))):
        o.append(escargot(c0, ax, R, t_, 60 + j, *((np.array((.115, .070, .036)), np.array((.235, .158, .084))) if j % 2 == 0 else (np.array((.120, .112, .092)), np.array((.285, .262, .210)))), .75, seg=13 if j == 0 else 7))
    Pg, Ng = P[~np.isin(np.arange(len(P)), k)], N[~np.isin(np.arange(len(P)), k)]
    kk = espace(Pg, 8.5)[:80]
    R = g.uniform(1.6, 3.6, len(kk))
    o.append(galets(Pg[kk], Ng[kk], R, np.array([(.150, .140, .120), (.095, .090, .085), (.230, .200, .150)])[g.integers(0, 3, len(kk))], "peint_coque", 5, .7, .3, 7))
    bois = [(np.array([(-46, -20, 50), (-30, -25, 55), (-12, -28, 59)]), [2.2, 2.4, 1.5], gris0, gris1), (np.array([(4, 27, 52), (-12, 30, 49), (-27, 28, 46)]), [1.6, 1.9, 1.0], gris0, gris1), (np.array([(30, -6, 62), (18, -2, 68), (9, -4, 77)]), [1.8, 1.6, .6], gris0, gris1)]
    o.append(tuyaux(bois, "peint_bois", 7, 50))
    kk = espace(Pg, 7.0)
    kk = kk[g.permutation(len(kk))[:70]]
    q = brins(Pg[kk], unit(Ng[kk] * .8 + (-.7, 0, -.2) + g.normal(0, .3, (len(kk), 3))), g.uniform(12, 26, len(kk)), g.uniform(1.2, 2.2, len(kk)), (.040, .056, .018), (.115, .140, .045), "peint_herbe", .8, 5, 9, .35)
    o.append(eti(fige(q), "ROS"))
    # ---- filets de vase aux flancs
    P2, N2 = surface(corps, 1200, 17, lambda P: (P[:, 2] > 14) * (P[:, 2] < 34) * (P[:, 0] < 60) * 1.0)
    kk = espace(P2, 7.5)[:44]
    o.append(epines(P2[kk] - N2[kk] * .8, unit(N2[kk] * .55 + (0, 0, -1.0)), g.uniform(5, 11, len(kk)), 1.5, "peint_vase", vase * .8, vase * .5, 5, 4, .1))
    for q in o:                                                # rien sous le sol
        P = getV(q)
        if P[:, 2].min() < 0:
            P[:, 2] = np.maximum(P[:, 2], .05)
            setV(q, P)
    finir(o, "SM_C_Vasard", 29000, 1024, pied=(0, 60, .4), az=-34, el=18, vues=(("jeu", -38, 34), ("face", -20, 8, .62, (55, 0, 42)), ("cote", -90, 4), ("dos", 146, 24)))


# ================================================================== 14. Belier des Ecluses
def chainette(X, mat, a=6.4, b=4.2, r=1.55, pas=9.6, seed=1, seg=5, tt=None):
    """Chaine le long d'un trajet : maillons ovales, un sur deux de champ. tt(k) : valeur portee par chaque maillon (0 au debut, 1 au bout)."""
    X = np.asarray(X, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    n = max(2, int(s[-1] / pas))
    g = np.random.default_rng(seed)
    L, T_ = [], []
    h0 = None
    for i in range(n):
        k = (i + .5) / n
        c = np.array([np.interp(k * s[-1], s, X[:, j_]) for j_ in range(3)])
        e = np.array([np.interp(min(k * s[-1] + 4, s[-1]), s, X[:, j_]) - np.interp(max(k * s[-1] - 4, 0), s, X[:, j_]) for j_ in range(3)])
        d = unit(e)
        h = np.array((0, 0, 1.0)) if h0 is None else h0
        h = h - d * (h @ d)
        h = unit(h) if np.linalg.norm(h) > .1 else unit(np.cross(d, (0, 1, 0)))
        h0 = h
        w = np.cross(d, h)
        q = (45 if i % 2 else -45) + g.normal(0, 9)
        u = h * math.cos(math.radians(q)) + w * math.sin(math.radians(q))
        A = np.linspace(0, TAU, 9)
        ca, sa = np.cos(A), np.sin(A)
        P = c + (np.sign(ca) * np.abs(ca) ** .8 * a)[:, None] * d + (np.sign(sa) * np.abs(sa) ** .8 * b)[:, None] * u
        L.append((P, [r, r], (.30, .30, .30), (.30, .30, .30)))
        T_.append(np.full(9 * seg, k if tt is None else tt(k)))
    q = tuyaux(L, mat, seg, 60)
    set_col(q, "tt", np.concatenate(T_).astype(np.float32))
    return fige(q)


BEL = dict(EP=(62, 38, 160), CO=(32, 46, 108), CA=(53, 48, 56), BO=(49, 49, 20), HA=(-98, 34, 158), GE=(-70, 44, 104), JR=(-122, 45, 64), CH=(-103, 46, 20))


def belier():
    """Une grande bete de halage qui a grandi dans l'ecluse : les vantaux lui ont pousse sur le front, le tablier du pont sur le dos."""
    reset()
    commun()
    PS.GR["degats"] = .9
    peinte("peint_peau", .70, edge=.8, ao=30, bump=1.0, bump_scale=.18, lo=.5, hi=1.25, genre=None)
    peinte("peint_poil", .90, edge=.7, ao=20, bump=.6, bump_scale=.4, streak=(1, 1, .35), lo=.6, hi=1.2, genre=None)
    peinte("peint_bois", .84, edge=1.5, ao=12, bump=.9, bump_scale=.35, streak=(1, 1, .12), lo=.48, hi=1.3, genre="bois")
    peinte("peint_bois_y", .86, edge=1.4, ao=12, bump=.9, bump_scale=.35, streak=(1, .12, 1), lo=.48, hi=1.3, genre="bois")
    peinte("peint_bois_eq", .80, team=1, edge=1.6, ao=12, bump=.9, bump_scale=.35, streak=(1, 1, .12), lo=.45, hi=1.4, genre="bois", cool=0)
    peinte("peint_corne", .52, edge=1.4, ao=14, bump=.7, bump_scale=.4, lo=.5, hi=1.3, genre="bois")
    peinte("peint_mousse", .94, edge=.7, ao=12, bump=.5, genre=None)
    peinte("peint_oeil", .10, lueur_=True, edge=.2, ao=2, bump=0, genre=None)
    mk("rouille", (.150, .062, .030), .74, .45, lo=.32, hi=1.9, edge=1.8, ao=10)
    mk("ferrure", (.075, .070, .072), .52, .75, lo=.32, hi=2.4, edge=2.0, ao=10)
    o = []
    g = np.random.default_rng(41)
    B_ = {k: np.array(v, float) for k, v in BEL.items()}
    EP, CO, CA, BO, HA, GE, JR, CH = (B_[k] for k in ("EP", "CO", "CA", "BO", "HA", "GE", "JR", "CH"))
    cuir, terre, laine0, laine1 = np.array((.062, .052, .046)), np.array((.118, .088, .062)), np.array((.088, .070, .052)), np.array((.240, .200, .145))
    mo, moc = np.array((.044, .072, .018)), np.array((.125, .160, .040))
    ch0, ch1 = np.array((.090, .066, .046)), np.array((.215, .180, .138))
    # ---- le corps : tout dans l'avant-train
    L = [(limb3([(-122, 0, 158), (-62, 0, 156), (0, 0, 164), (58, 0, 176)], [46, 57, 64, 60]), 0), (ell3((44, 0, 206), (68, 44, 42)), 26), (ell3((-22, 0, 128), (84, 48, 38)), 18), (miy(ell3((-104, 26, 156), (36, 30, 44))), 16),
         (miy(ell3((58, 36, 154), (36, 26, 50))), 16), (limb3([(74, 0, 186), (116, 0, 178), (146, 0, 172)], [54, 45, 36]), 20), (ell3((160, 0, 172), (38, 33, 36)), 10), (limb3([(172, 0, 160), (199, 0, 126), (212, 0, 107)], [31, 23, 19]), 8),
         (ell3((214, 0, 105), (16, 20, 14)), 5), (miy(ell3((198, 21, 152), (10, 9, 5))), 4),
         (miy(limb3([EP, CO], [31, 23])), 14), (miy(limb3([CO, (CO + CA) / 2 + (1, 1, 0), CA], [22, 17.5, 15])), 7), (miy(ell3(tuple(CA + (2, 0, 0)), (16, 15.5, 15))), 5), (miy(limb3([CA, BO], [13.5, 12.5])), 5), (miy(ell3(tuple(BO + (3, 0, -2)), (16, 15, 11))), 5),
         (miy(limb3([HA, GE], [38, 27])), 16), (miy(limb3([GE, (GE + JR) / 2 + (0, 0, -2), JR], [25, 17, 13.5])), 8), (miy(ell3(tuple(JR), (14.5, 13, 14.5))), 4), (miy(limb3([JR, CH], [12.5, 12.0])), 5), (miy(ell3(tuple(CH + (3, 0, -2)), (15.5, 14.5, 11))), 5),
         ("-", miy(ell3((226, 9.5, 108), (8, 4.2, 4.6))), 2), ("-", miy(ell3((199, 25, 144), (8.5, 6, 6.5))), 3)]
    v = fonds(L, 2.1, 6)
    D = ronge(v.D, v, 2.2, 22, 3, 2.0)
    corps = v.mesh(D, M["peint_peau"], 6800, 1)
    fige(tailler(corps, 6.0, .32, 28, 3))

    def peau(P, N):
        c = mel(cuir, terre, sstep(-.1, .3, fbm(P / 22, 3, 4)) * .7)
        c = mel(c, np.array((.150, .110, .092)), gs(P, (214, 0, 105), (17, 24, 17)) * .9 + sstep(.12, .35, fbm(P / 9 + 4, 3, 8)) * .3)      # mufle depigmente
        c = mel(c, mo * .9, sstep(.1, .8, N[:, 2]) * sstep(.0, .3, fbm(P / 18 + 2, 3, 6)) * (P[:, 0] < 120) * .7)
        return mel(c, (.030, .027, .025), sstep(40, 12, P[:, 2]) * .65)
    o.append(teint(corps, peau))

    def partie(P):
        x, y, z = np.asarray(P, float).T
        g_ = np.full(len(P), "", object)
        for q, k in (((z < 122) & (np.abs(y) > 20) & (x > 6) & (x < 100), "BR"), ((z < 122) & (np.abs(y) > 14) & (x < -44), "JA")):
            g_[q & (y > 0)], g_[q & (y < 0)] = k + "G", k + "D"
        return g_
    eti(corps, partie)
    # ---- machoire, naseaux, anneau d'amarrage, yeux d'eau sale
    m_ = fonds([(limb3([(172, 0, 126), (200, 0, 96), (214, 0, 87)], [17, 14, 11]), 0)], 1.2, 4)
    q = m_.mesh(ronge(m_.D, m_, 1.0, 12, 5, .8), M["peint_peau"], 800, 1)
    o.append(eti(fige(teint(tailler(q, 4, .35, 28, 3), lambda P, N: mel(cuir * 1.1, (.135, .100, .085), sstep(196, 212, P[:, 0])))), "MACH"))
    a = np.linspace(-1.9, 4.4, 18)
    o.append(eti(net(tube(np.stack([228 + 1.5 * np.sin(a), 11.5 * np.cos(a), 95 + 11.5 * np.sin(a)], 1), [2.0] * 18, 7, M["rouille"]), 50), "TETE"))
    for s in (1, -1):
        c0, n = np.array((195.5, s * 21.5, 143.5)), unit((.62, s * .78, .02))
        b = H.blob(tuple(c0), (5.6, 5.6, 5.6), "peint_oeil", sub=3)
        an = lambda P, c0=c0, n=n: np.abs((P - c0) @ unit(np.cross((0, 0, 1), n))) + 9 * ((P - c0) @ n < 0)
        ha = lambda P, c0=c0: np.abs(P[:, 2] - c0[2])
        teint(b, lambda P, N, an=an, ha=ha: mel(mel((.62, .86, .52), (.12, .30, .20), sstep(1.5, 5, np.hypot(an(P) * .8, ha(P)))), (.006, .010, .008), sstep(1.0, .7, ha(P)) * sstep(3.6, 3.2, an(P))),      # pupille couchee, comme un belier
              lambda P, N, an=an, ha=ha: .55 * sstep(5.2, 2.0, np.hypot(an(P) * .8, ha(P))) * (1 - sstep(1.0, .7, ha(P)) * sstep(3.6, 3.2, an(P))))
        o.append(eti(fige(net(b, 0)), "TETE"))
    # ---- le front : deux vantaux busques, montants, traverses, pentures, poteau ferre
    NG, UG = unit((.90, 0, .43)), unit((-.43, 0, .90))
    CG = np.array((201, 0, 197.0))
    AB = math.radians(23)

    def ang(X, Y_, Z_):
        """Angles x, y, z (degres) du repere de colonnes X, Y, Z."""
        R = np.stack([X, Y_, Z_], 1)
        return tuple(math.degrees(q) for q in (math.atan2(R[2, 1], R[2, 2]), -math.asin(max(-1, min(1, R[2, 0]))), math.atan2(R[1, 0], R[0, 0])))

    def bois(c0, c1, mouille=0.0, usure=0.0):
        def f(P, N, C):
            c = mel(c0, c1, sstep(-.2, .35, fbm(P * (1, 1, .16) / 4.5, 3, 3)))
            h = (P - CG) @ UG
            c = mel(c, (.034, .036, .024), mouille * sstep(-14, -40, h))
            c = mel(c, mo * 1.2, sstep(.12, .34, fbm(P / 10 + 5, 3, 12)) * (.35 * sstep(-.2, .6, N[:, 2]) + .55 * mouille * sstep(-8, -36, h)))
            return c
        return f

    def equipe_(P, N, C):
        """Peinture de port ecaillee."""
        k = sstep(.02, .16, fbm(P * (1, 1, .4) / 7 + 9, 3, 21) + .10 * sstep(.2, -.6, (P - CG) @ UG / 45))
        return mel(np.full((len(P), 3), .46), np.full((len(P), 3), .075), k)
    for s in (1, -1):
        T_ = np.array((0, s * 1.0, 0)) * math.cos(AB) - NG * math.sin(AB)
        N_ = NG * math.cos(AB) + np.array((0, s * 1.0, 0)) * math.sin(AB)
        r_ = ang(N_, np.cross(UG, N_), UG)                     # x : epaisseur, y : largeur, z : hauteur
        for i, d in enumerate((12.5, 26.1, 39.7, 53.3)):
            top, bas = 50 + g.uniform(-3, 4) - (15 if (i == 3 and s < 0) else 0), -45 + g.uniform(-5, 4) + (10 if (i == 2 and s > 0) else 0)
            eq = i in (1, 3)
            q = bloc_(CG + T_ * d + UG * (top + bas) / 2 + N_ * g.normal(0, .5), (4.0, 6.5, (top - bas) / 2), 10 + i + (20 if s < 0 else 0), ch1, 240, r_, .22, 3, "peint_bois_eq" if eq else "peint_bois", .05, equipe_ if eq else bois(ch0, ch1, 1), .05, 0)
            o.append(eti(net(q, 30), "TETE"))
        for h_, e_ in ((31, 0), (-24, 1)):
            q = bloc_(CG + T_ * 32 + UG * h_ + N_ * 6.6, (3.6, 30, 5.6), 50 + e_ + (5 if s < 0 else 0), ch1 * .8, 260, r_, .22, 3, "peint_bois_y", .05, bois(ch0 * .9, ch1 * .85, .4), .04, 0)
            o.append(eti(net(q, 30), "TETE"))
            fe = [(CG + T_ * 4 + UG * h_ + N_ * 11.0, CG + T_ * 58 + UG * (h_ + .6) + N_ * 11.0, N_, 3.3, 1.0, (1, 1, 1))]
            q = caisses(fe, "ferrure", 7 + e_, .03)
            o.append(eti(q, "TETE"))
            Pc = [CG + T_ * d + UG * h_ + N_ * 11.9 for d in (12, 23, 34, 45, 55)]
            o.append(eti(galets(Pc, [N_] * 5, [2.5] * 5, [np.ones(3)] * 5, "rouille", 4, .7, .1, 5), "TETE"))
        # penture qui relie le vantail a la corne
        X = spline([CG + T_ * 57 + UG * 31 + N_ * 8, CG + T_ * 64 + UG * 28 + N_ * 0, np.array((168, s * 58, 212.0)), np.array((150, s * 52, 214.0))], 9)
        o.append(eti(net(tube(X, [3.4] * 9, 6, M["ferrure"]), 40), "TETE"))
    q = bloc_(CG + UG * 4 + NG * 1.5, (6.0, 6.4, 57), 70, ch1, 420, ang(NG, np.array((0, 1.0, 0)), UG), .22, 4, "peint_bois", .05, bois(ch0, ch1, 1), .05, 0)
    o.append(eti(net(q, 30), "TETE"))
    o.append(eti(caisses([(CG + UG * -51 + NG * 9.0, CG + UG * 60 + NG * 8.6, NG, 3.0, 2.8, (1, 1, 1))] + [(CG + UG * h_ + NG * 6 - np.array((0, 9.2, 0)), CG + UG * h_ + NG * 6 + np.array((0, 9.2, 0)), NG, 4.2, 5.0, (1, 1, 1)) for h_ in (54, 4, -46)], "ferrure", 9, .06), "TETE"))
    # la cremaillere de vanne, restee dressee sur le vantail gauche
    T_, N_ = np.array((0, 1.0, 0)) * math.cos(AB) - NG * math.sin(AB), NG * math.cos(AB) + np.array((0, 1.0, 0)) * math.sin(AB)
    A0, A1 = CG + T_ * 39 + UG * -6 + N_ * 14, CG + T_ * 38 + UG * 74 + N_ * 13.4
    o.append(eti(caisses([(A0, A1, N_, 2.4, 1.6, (1, 1, 1))] + [(A0 + (A1 - A0) * k + T_ * 2.0, A0 + (A1 - A0) * k + T_ * 6.4, UG, 1.5, 1.6, (1, 1, 1)) for k in np.linspace(.06, .97, 12)], "rouille", 11, .06), "TETE"))
    # algues et mousses qui gouttent des vantaux
    P, d_ = [], []
    for s in (1, -1):
        T_ = np.array((0, s * 1.0, 0)) * math.cos(AB) - NG * math.sin(AB)
        N_ = NG * math.cos(AB) + np.array((0, s * 1.0, 0)) * math.sin(AB)
        for h_, n in ((-43, 9), (-28, 4), (27, 3)):
            for d in np.concatenate([g.normal(39.7, 3.2, n - n // 3), g.normal(12.5, 2.5, n // 3)]):
                P.append(CG + T_ * d + UG * (h_ + g.normal(0, 1.4)) + N_ * (3 if h_ == -43 else 10.5))
                d_.append(N_ * .45 - np.array((0, 0, 1.0)))
    o.append(eti(fige(brins(np.array(P), np.array(d_) + g.normal(0, .12, (len(P), 3)), g.uniform(9, 24, len(P)), g.uniform(1.5, 2.8, len(P)), (.034, .050, .016), (.105, .130, .042), "peint_mousse", .35, 5, 3, .3)), "BARBE"))
    # ---- cornes : deux souches enroulees, bagues de fer, pointes forgees
    XC = spline([(146, 22, 204), (138, 50, 226), (110, 82, 228), (84, 101, 196), (88, 108, 152), (118, 105, 122), (156, 97, 124), (186, 89, 142), (204, 84, 166)], 46)
    kc = np.linspace(0, 1, 46)
    Rc = np.interp(kc, [0, .12, .4, .7, .86, 1], [20, 21, 18.5, 13, 8.8, 3]) * (1 + .055 * np.sin(kc * 84) * (kc < .84))
    for s, nm in ((1, "ORG"), (-1, "ORD")):
        X = XC * (1, s, 1) + (np.stack([0 * kc, 0 * kc, -7 * kc ** 2], 1) if s < 0 else 0)
        n = 41 if s > 0 else 38
        q = tube(X[:n], Rc[:n] * (1 if s > 0 else 1.0), 13, M["peint_corne"])
        relief(q, 1.0, 17, 4 + s, 2, 1.1, etire=(.6, .6, .6))
        teint(q, lambda P, N: mel(mel(ch0 * 1.1, ch1 * 1.15, sstep(-.25, .35, fbm(P / 7, 3, 5))), mo, sstep(.35, .9, N[:, 2] + .7 * fbm(P / 14, 2, 8)) * .65))
        o.append(eti(fige(net(q, 58)), "TETE"))
        if s > 0:                                              # la gauche est ferree, la droite s'est rompue
            o.append(eti(net(tube(X[38:], [r * f for r, f in zip(Rc[38:], (1.16, 1.18, 1.10, 1.06, 1.0, .82, .55, .10))], 9, M["ferrure"]), 34), "TETE"))
        else:
            o.append(eti(epines([X[n - 1]] * 6, [unit(X[n - 1] - X[n - 3]) + g.normal(0, .28, 3) for _ in range(6)], g.uniform(5, 13, 6), 3.4, "peint_corne", ch1, ch1 * 1.6, 4, 5, 0), "TETE"))
        for k in (7, 17, 27):
            o.append(eti(net(tube(X[k:k + 3], Rc[k:k + 3] * 1.10 + .6, 13, M["ferrure"]), 40), "TETE"))
            Pc, Nc = [], []
            t_ = unit(X[k + 2] - X[k])
            u = unit(np.cross(t_, (0, 0, 1)))
            for a in np.arange(5) * TAU / 5 + k:
                n_ = u * math.cos(a) + np.cross(t_, u) * math.sin(a)
                Pc.append(X[k + 1] + n_ * (Rc[k + 1] * 1.10 + .6))
                Nc.append(n_)
            o.append(eti(galets(Pc, Nc, [2.1] * 5, [np.ones(3)] * 5, "rouille", 4, .7, .1, 5), "TETE"))
    # ---- sabots fendus, ferres
    for c0, nm in ((BO, "BR"), (CH, "JA")):
        for s in (1, -1):
            for dy in (-6.8, 6.8):
                q = bloc_((c0[0] + 9.5, s * c0[1] + dy, 8.4), (14.5, 6.3, 8.4), int(80 + c0[0] + dy + 3 * s), (.070, .056, .044), 170, (0, 0, dy * .8), .5, 2, "peint_corne", .05, lambda P, N, C: mel(C, ch1 * .8, sstep(9, 16, P[:, 2]) * .5), .10, 0)
                Q = getV(q)
                Q[:, 0] -= (Q[:, 2] - 8) * .55
                Q[:, 2] = np.maximum(Q[:, 2], .1)
                setV(q, Q)
                o.append(eti(net(q, 34), nm + ("G" if s > 0 else "D")))
            a = np.linspace(-1.25, 1.25, 9)
            X = np.stack([c0[0] + 7 + 18.2 * np.cos(a), s * c0[1] + 14.4 * np.sin(a), 0 * a + 3.2], 1)
            o.append(eti(net(tube(X, [2.6] * 9, 6, M["ferrure"]), 40), nm + ("G" if s > 0 else "D")))
    # ---- le tablier : madriers en travers du dos, joints moussus, longerons de fer
    def surf(x, ph, z0=160.0):
        """Point de la peau a la station x, angle ph (0 dessus, + gauche)."""
        d = np.array((0, math.sin(ph), math.cos(ph)))
        r = np.linspace(20, 130, 120)
        Q = np.array((x, 0, z0)) + r[:, None] * d
        k = np.where(v.at(v.D, Q) > 0)[0]
        return Q[k[0] if len(k) else -1], d
    st = np.arange(-128, 96, 18.6)
    for i, x in enumerate(st):
        for ph0, w_ in ((0, 23), (.80, 22), (-.80, 22)):
            ph = ph0 + g.normal(0, .05)
            if (i, ph0) in ((2, -.80), (6, .80), (9, -.80), (0, .80)) or (ph0 and x > 78):
                continue
            p0, _ = surf(x, ph)
            pa, pb, px, py = surf(x, ph - .18)[0], surf(x, ph + .18)[0], surf(x - 7, ph)[0], surf(x + 7, ph)[0]
            Y_ = unit(pb - pa)
            X_ = unit(py - px)
            Z_ = unit(np.cross(X_, Y_))
            X_ = np.cross(Y_, Z_)
            if Z_[2] < 0 and abs(ph) < 1:
                Z_, X_ = -Z_, -X_
            q = bloc_(p0 + Z_ * (3.0 + 1.6 * (i % 2)), (8.9, w_ * g.uniform(.86, 1.08), 3.1), 200 + 3 * i + int(ph0 * 5), ch1, 128, tuple(np.array(ang(X_, Y_, Z_)) + g.normal(0, 2.6, 3)), .22, 3, "peint_bois_y", .05,
                      lambda P, N, C: mel(mel(ch0, ch1, sstep(-.2, .35, fbm(P * (1, .16, 1) / 4.5, 3, 3))), mo * 1.3, sstep(.0, .3, fbm(P / 13 + 3, 3, 15)) * sstep(-.1, .6, N[:, 2]) * .85), .05, 0)
            o.append(eti(net(q, 30), "CAGE"))
    for ph in (.34, -.34):
        X = np.array([surf(x, ph)[0] + surf(x, ph)[1] * 8.4 for x in np.linspace(-126, 84, 22)])
        o.append(eti(net(tube(X, [2.6] * 22, 6, M["ferrure"]), 40), "P2"))
        k = np.arange(2, 21, 3)
        o.append(eti(galets(X[k] + (0, 0, 1.4), [surf(-126 + 10 * i, ph)[1] for i in k], [3.2] * len(k), [np.ones(3)] * len(k), "rouille", 5, .7, .2, 5), "CAGE"))
    # garde-corps casse, treuil de vanne
    for j_, (x, ph, l, inc) in enumerate(((-108, .42, 46, -.22), (-52, -.46, 58, -.10), (2, .44, 34, .12), (60, -.36, 44, .10))):
        p0, d = surf(x, ph)
        u = unit((inc, .35 * math.sin(ph), 1))
        q = bloc_(p0 + u * l * .5, (4.2, 4.2, l * .56), 300 + j_, ch1 * .9, 200, ang(unit(np.cross((0, 1.0, 0), u)), unit(np.cross(u, unit(np.cross((0, 1.0, 0), u)))), u), .2, 3, "peint_bois", .06, bois(ch0, ch1, 0), .06, 0)
        o += [eti(net(q, 30), "CAGE"), eti(epines([p0 + u * l * 1.02] * 4, [u + g.normal(0, .22, 3) for _ in range(4)], g.uniform(5, 12, 4), 2.2, "peint_bois", ch1, ch1 * 1.5, 4, j_, 0), "CAGE")]
    p0, _ = surf(26, 0)
    ct = p0 + (0, 0, 19)
    a = np.linspace(0, TAU, 25)
    roue = [(np.stack([ct[0] + 17 * np.cos(a), 0 * a, ct[2] + 17 * np.sin(a)], 1), [2.6, 2.6], (1, 1, 1), (1, 1, 1))] + [(np.array([ct, ct + (17 * math.cos(b), 0, 17 * math.sin(b))]), [2.0, 1.7], (1, 1, 1), (1, 1, 1)) for b in np.arange(5) * TAU / 5 + .3]
    roue += [(np.array([ct - (0, 15, 0), ct + (0, 15, 0)]), [3.0, 3.0], (1, 1, 1), (1, 1, 1)), (np.array([ct + (0, 14, 0), ct + (6, 15, 11), ct + (6, 23, 11)]), [1.8, 1.8, 2.0], (1, 1, 1), (1, 1, 1))]
    o.append(eti(tuyaux(roue, "ferrure", 7, 40), "CAGE"))
    o.append(eti(caisses([(ct + 16 * np.array((math.cos(b), 0, math.sin(b))), ct + 23 * np.array((math.cos(b), 0, math.sin(b))), (0, 1, 0), 2.0, 2.0, (1, 1, 1)) for b in np.arange(12) * TAU / 12] + [(p0 + (dx, s * 10, -3), ct + (0, s * 10, 3), (0, 1, 0), 3.0, 1.6, (1, 1, 1)) for s in (1, -1) for dx in (-13, 13)], "rouille", 13, .05), "CAGE"))
    # ---- laine de chien mouille, pleine de vase
    def sens(P, N):
        x, y, z = P.T
        d = np.stack([-.35 + 0 * x, np.sign(y) * .10, -1.0 + 0 * x], 1)
        return d + (np.array((-1.0, 0, -.35)) - d) * (sstep(120, 160, x) * sstep(120, 150, z))[:, None]

    def ou(P):
        x, y, z = P.T
        ph = np.abs(np.arctan2(y, z - 160))
        dos = sstep(.98, 1.10, ph) + sstep(86, 94, x) + sstep(-120, -128, x)         # rien sous les madriers
        r = np.clip(dos, 0, 1) * (z > 44) * (x < 176)
        av = sstep(-20, 40, x) * .9 + .55
        genou = np.where((z < 104) & (x < 100), sstep(48, 80, z) * .6, 1)
        return r * av * genou * (1 - .9 * sstep(170, 178, x))
    robe = lambda P, N: mel(mel(laine0, laine1, sstep(-.1, .35, fbm(P / 17, 3, 3))), mo * 1.4, sstep(.14, .36, fbm(P / 20 + 8, 3, 7)) * .55)
    lo = lambda P: 20 + 11 * sstep(10, 80, P[:, 0]) * sstep(80, 120, P[:, 2]) + 8 * sstep(135, 105, P[:, 2]) * (P[:, 2] > 88) - 5 * (P[:, 2] < 84)
    o.append(eti(fige(meches(corps, 1120, 7.3, sens, lambda P: lo(P) * 1.12, lambda P: 4.1 + 1.0 * sstep(10, 80, P[:, 0]), ou, 3, robe)), partie))
    # queue de cordage
    X = spline([(-164, 0, 172), (-178, 0, 158), (-182, 2, 130), (-176, 3, 104)], 14)
    o.append(eti(net(tube(X, np.interp(np.arange(14), [0, 9, 13], [6.5, 4.5, 5.5]), 8, M["corde"]), 50), "QUEUE"))
    o.append(eti(epines([X[-1]] * 14, [np.array((.1, 0, -1.0)) + g.normal(0, .22, 3) for _ in range(14)], g.uniform(14, 28, 14), 2.0, "peint_poil", laine0, laine1 * 1.2, 4, 3, 0), "QUEUE"))
    # ---- mousse et herbes entre les madriers
    P, d_ = [], []
    while len(P) < 105:
        x, ph = g.uniform(-126, 88), g.normal(0, .55)
        if abs(ph) < 1.15 and fbm(np.array([[x / 26, ph * 2, 3.0]]), 2, 5)[0] > -.12:
            p0, d = surf(x, ph)
            P.append(p0 + d * 4.5)
            d_.append(d + g.normal(0, .35, 3))
    o.append(eti(fige(brins(np.array(P), np.array(d_), g.uniform(9, 24, len(P)), g.uniform(1.8, 3.4, len(P)), mo * .9, moc, "peint_mousse", .55, 4, 5, .35)), "CAGE"))
    # ---- chaines : le collier d'equipe, deux haubans vers les epaules, un bout rompu
    a = np.linspace(.04, TAU - .04, 48)
    col = np.stack([112 + 7 * np.cos(a), 57 * np.sin(a) * (1 + .04 * np.cos(a)), 170 + 60 * np.cos(a) - 20 * sstep(2.0, PI, np.minimum(a, TAU - a))], 1)
    for k in range(len(col)):                                  # pose sur la laine
        q = col[k]
        if v.at(v.D, q[None])[0] < 6:
            d = unit(np.array((0, q[1], q[2] - 170)))
            r = np.linspace(20, 120, 100)
            m0 = np.where(v.at(v.D, np.array((q[0], 0, 170.0)) + r[:, None] * d) > 6.5)[0]
            col[k] = np.array((q[0], 0, 170.0)) + r[m0[0] if len(m0) else -1] * d
    o.append(eti(chainette(col, "equipe_m", 8.0, 5.4, 2.1, 12.2, 3, 5, lambda k: math.sin(PI * k) ** 3), "ECH"))
    for s, nm in ((1, "AIG"), (-1, "AID")):
        X = spline([(176, s * 56, 206), (148, s * 78, 186), (112, s * 78, 172), (74, s * 66, 184)], 20)
        o.append(eti(chainette(X, "ferrure", 6.6, 4.4, 1.7, 10.0, 5, 5), nm))
    X = np.array([(84.0, 61, 158), (85, 67, 140), (85, 68, 112), (85, 68, 86)])
    o.append(eti(chainette(spline(X, 12), "equipe_m", 8.0, 5.4, 2.1, 12.2, 7, 5), "P1"))
    finir(o, "SM_C_Belier", 45000, 2048, pied=(0, 200, .45), az=-36, el=16, vues=(("jeu", -38, 34), ("face", -24, 6, .55, (170, 0, 165)), ("cote", -90, 4), ("dos", 142, 28)))


# ------------------------------------------------------------------ Lancement
if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        if what.startswith("rig="):                            # rig=crapaud+gros : os et clips dans la foulee (betes_val.py)
            import betes_val
            betes_val.lance(what[4:].split("/"))
            continue
        CUIT[0] = not what.startswith("k_")
        globals()[what[2:] if what.startswith("k_") else what]()
    log("FINI")
