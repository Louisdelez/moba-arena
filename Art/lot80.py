"""Outils communs aux champions 80 a 84 (Hector, Celestine, Bram, Yumeko, Florimond). Ne contient aucun champion."""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import lot76
from lot76 import *
from h_marla import seul, sourire

brancher(sys.modules[__name__])
_coque = bd._coque


# ------------------------------------------------------------------ Etoffe posee sur le vrai corps
def dist_corps(k, P):
    """Distance au corps (tronc et bras) des points P."""
    P = np.asarray(P, float)
    return np.minimum(k.vt.at(k.T, P), k.vb.at(k.A, np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1)))


def repousse(k, G, off, n=4, lisse=1.0):
    """Ecarte une grille d'etoffe pour qu'elle passe a off cm du corps au moins."""
    S = G.shape
    P = np.asarray(G, float).reshape(-1, 3)
    o_ = np.broadcast_to(np.asarray(off, float), S[:2]).reshape(-1)
    for i in range(n):
        g = np.stack([dist_corps(k, P + e) - dist_corps(k, P - e) for e in np.eye(3) * .5], 1)
        P = P + unit(g) * np.clip(o_ - dist_corps(k, P), 0, 3)[:, None]
        if lisse and i < n - 1:
            Q = P.reshape(S)
            P = flou(flou(Q, lisse, 0), lisse, 1).reshape(-1, 3)
    return P.reshape(S)


# profils d'un collet d'homme, du cou (0) au bras (1) : cote (x, z), devant (y, z), dos (y, z)
COLLET = dict(t=(0, .15, .30, .50, .70, .85, 1.0), cx=(9.0, 13, 17.5, 23, 28.5, 33, 36.5), cz=(154, 153.4, 152.8, 151, 147, 142, 136), ay=(8.4, 10.2, 12.6, 15.2, 17.0, 18.0, 18.8), az=(151, 149, 145.5, 140.5, 135, 130, 125), dy=(9.4, 11.5, 13.4, 15.2, 16.6, 17.5, 18.4), dz=(154, 152.4, 149.5, 144.5, 138.5, 133, 127))


def collet(k, a0, a1, s0, s1, off, plis=9, amp=.6, ourlet=None, n=16, m=64, seed=1, prof=None, haut=0.0, evase=0.0):
    """Grille d'un collet pose sur les epaules : angles a0 .. a1 (0 = devant, + = gauche), du cou (s0) au bord (s1)."""
    p = dict(COLLET, **(prof or {}))
    g = np.random.default_rng(seed).uniform(0, TAU, 3)
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(0, 1, m)[None]
    a = a0 + (a1 - a0) * u
    s = s0 + (s1 - s0) * w + (ourlet(u) if ourlet else 0) * w ** 3
    f = lambda q: np.interp(s, p["t"], p[q])
    c, d = np.cos(a), np.sin(a)
    av = c > 0
    Y, Z = np.where(av, f("ay"), f("dy")), np.where(av, f("az"), f("dz"))
    q = pli(a * plis + g[0] + .7 * np.sin(a * 2 + g[1])) * amp * w ** 1.2 + evase * w ** 2
    G = np.stack([d * (f("cx") + q), -c * (Y + q), f("cz") * d * d + Z * c * c + haut], 2)
    return repousse(k, G, off, 4, .8)


FORMES["trou"] = lambda u, k: (lambda x, y: (x * (1 + .16 * np.sin(3 * np.arctan2(y, x) + 1)), y * (1 + .12 * np.sin(5 * np.arctan2(y, x)))))(*disque_(u, k))


# ------------------------------------------------------------------ Paille
PAILLE, PAILLEC, PAILLES = A3(.560, .350, .115), A3(.920, .690, .320), A3(.300, .170, .055)


def brins(c, d, n, l, ouv=.35, r=.8, seed=1, w=.30, tombe=0.0, courbe=.25, fonce=.0):
    """Touffe de paille : n brins qui partent de c vers d. Rend une liste pour poils()."""
    g = np.random.default_rng(seed)
    c, d = np.asarray(c, float), unit(d)
    K = []
    for i in range(n):
        e = unit(d + g.normal(0, ouv, 3))
        p = c + (lambda q: q - d * (q @ d))(g.normal(0, r, 3))
        L = l * g.uniform(.55, 1.25)
        o = unit(np.cross(e, g.normal(size=3)))
        k = g.uniform(-courbe, courbe) * L
        z = A3(0, 0, -tombe * L)
        s = g.uniform(.6, 1.05) * (1 - fonce)
        K.append(([p - e * L * .12, p + e * L * .3 + o * k * .3, p + e * L * .68 + o * k * .7 + z * .4, p + e * L + o * k + z], w * g.uniform(.7, 1.25), PAILLE * s, PAILLEC * s * g.uniform(.7, 1.1), unit(np.cross(e, o))))
    return K


def ronde(P, N, n, l, dirs, seed=1, w=.30, jeu=.35, tombe=0.0):
    """Paille qui depasse d'un bord ferme : P(a) -> point, N(a) -> dehors, dirs = (vers le dehors, vers d) ou d est donne par N."""
    g = np.random.default_rng(seed)
    K = []
    for i in range(n):
        a = (i + g.uniform(-.4, .4)) * TAU / n
        p, o, d = P(a), unit(N(a)), unit(A3(*dirs[1]))
        e = unit(d + o * dirs[0] + g.normal(0, jeu, 3))
        L = l * g.uniform(.55, 1.3)
        s = g.uniform(.6, 1.05)
        z = A3(0, 0, -tombe * L)
        K.append(([p - e * L * .25, p + e * L * .28, p + e * L * .66 + o * L * .05 + z * .4, p + e * L + o * L * g.uniform(-.05, .18) + z], w * g.uniform(.7, 1.25), PAILLE * s, PAILLEC * s * g.uniform(.7, 1.1), o))
    return K


# ------------------------------------------------------------------ Pieces libres
def garde_cote(o, n0, s):
    """Ne garde, parmi les pieces ajoutees depuis n0, que celles du cote s (1 gauche, -1 droite)."""
    for q in list(o[n0:]):
        if getV(q)[:, 0].mean() * s < 0:
            o.remove(q)
            bpy.data.objects.remove(q)


def bosses(q, amp, freq, seed=1, garde=None):
    """Petits creux et bosses doux d'un rembourrage."""
    g = np.random.default_rng(seed)
    P, N = getV(q), getN(q)
    h = 0
    for _ in range(7):
        h = h + np.sin(P @ (unit(g.normal(size=3)) * freq * g.uniform(.6, 1.5)) + g.uniform(0, TAU))
    h = h / 2.6 * amp
    if garde is not None:
        h = h * garde(P)
    setV(q, P + N * h[:, None])
    return q


def carreaux(nom="carreaux", res=256, L=((.18, .10, .6), (.42, .025, 1), (.66, .10, .6), (.90, .025, 1))):
    """Tissu a carreaux : bandes croisees, plus fortes a leur croisement."""
    y, x, aa = xy(res)
    f = lambda q: np.max([np.clip((w - np.abs((q - c + .5) % 1 - .5)) / aa + .5, 0, 1) * v for c, w, v in L], 0)
    a, b = f(x), f(y)
    return image_motif(nom, np.clip((a + b) * .62, 0, 1))


def anneau_libre(c, d, r, mat, e=.5, brins_=2, n=32, tours=None, ecrase=1.0, seg=4):
    """Corde torsadee fermee autour de l'axe d, au point c."""
    c, d = np.asarray(c, float), unit(d)
    u = unit(np.cross(d, (.1, 1, .05)))
    w = np.cross(d, u)
    a = np.linspace(0, TAU, 25)
    return corde(c + u * (np.cos(a) * r)[:, None] + w * (np.sin(a) * r * ecrase)[:, None], e, mat, tours, n, brins_, seg)


# ------------------------------------------------------------------ Femmes : meme collet, epaules plus etroites
COLLETF = dict(t=(0, .15, .30, .50, .70, .85, 1.0), cx=(8.0, 11.4, 15.2, 20.0, 25.0, 29.0, 32.4), cz=(153.4, 152.8, 151.8, 149.6, 145.4, 140.4, 134.4), ay=(7.6, 9.6, 12.0, 14.4, 16.2, 17.2, 18.0), az=(150.5, 148.5, 145, 140, 134, 129, 124), dy=(8.2, 9.8, 11.4, 13.0, 14.4, 15.4, 16.4), dz=(153, 151.5, 148.5, 143.5, 137.5, 132, 126))


def alveoles(nom="alveoles", res=512, n=4, trait=.10, plein=0.0, seed=3):
    """Rayons de cire : hexagones qui se repetent sans couture. plein = part de cellules pleines."""
    y, x, _ = xy(res)
    m = max(2, int(round(n / math.sqrt(3) / 1.0)) * 1)
    X, Y = x * n, y * m * math.sqrt(3)
    d1, id_ = np.full(x.shape, 9.0), np.zeros(x.shape, int)
    d2 = np.full(x.shape, 9.0)
    k = 0
    for i in range(-1, n + 2):
        for j_ in range(-1, 2 * m + 2):
            cx, cy = i + .5 * (j_ % 2), j_ * math.sqrt(3) / 2
            u, w = np.abs(X - cx), np.abs(Y - cy)
            h = np.maximum(u, u * .5 + w * math.sqrt(3) / 2)
            q = h < d1
            d2 = np.where(q, d1, np.minimum(d2, h))
            id_ = np.where(q, (i % n) * 97 + (j_ % (2 * m)) * 13, id_)
            d1 = np.where(q, h, d1)
    A = sstep(.5 - trait, .5 - trait * .45, d1)
    if plein:
        g = np.random.default_rng(seed).random(4000)
        A = np.maximum(A, (g[id_ % 4000] < plein) * .75 * sstep(.44, .38, d1))
    return image_motif(nom, A)


def abeille_(c, d, n, s=1.0, ouv=.6, clair="abeille", sombre="abeille2", aile="aile"):
    """Grosse abeille : corselet, ventre raye dont une bande sur deux luit, quatre ailes d'un seul plan."""
    c, d, n = np.asarray(c, float), unit(d), unit(n)
    n = unit(n - d * (n @ d))
    l = np.cross(d, n)
    E = lambda x, y, z: c + (l * x + d * y + n * z) * s
    S = [(1.0, .30, .62), (.55, .28, .95), (.05, .22, 1.12), (-.5, .12, 1.14), (-1.05, -.02, 1.0), (-1.6, -.18, .72), (-2.2, -.36, .10)]
    L = []
    for i in range(6):
        (y0, z0, r0), (y1, z1, r1) = S[i], S[i + 1]
        L.append(net(tube([E(0, y0 - .6, z0 + .75), E(0, y1 - .6, z1 + .75)], [r0 * s, r1 * s], 7, M[clair if i % 2 == 0 else sombre]), 20))
    L.append(net(H.blob(tuple(E(0, 1.05, 1.15)), (.98 * s,) * 3, sombre, sub=1), 24))
    L.append(net(H.blob(tuple(E(0, 2.05, .95)), (.62 * s,) * 3, clair, sub=1), 24))
    for w in (1, -1):
        for a, b, r in (((.25, .9, 1.95), (3.3, -.9, 2.6), .95), ((.2, .3, 1.85), (2.5, -1.9, 2.2), .65)):
            p, q = E(a[0] * w, a[1], a[2]), E((a[0] + (b[0] - a[0]) * (.35 + ouv)) * w, b[1], b[2])
            t = unit(q - p)
            e = unit(np.cross(t, n)) * r * s
            V = [p, p + (q - p) * .45 + e * .8, p + (q - p) * .85 + e, q + t * .5 * s, p + (q - p) * .9 - e * .7, p + (q - p) * .4 - e * .5]
            V = V + [v_ + n * .06 * s for v_ in V]
            L.append(net(mesh("aile", np.array(V), [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)], M[aile]), 0))
    return L


def paupieres(haut=1.0, bas=1.0, tombe=0.0):
    """Regard : hauteur des paupieres peintes (1 = ouvert), tombe = coin externe qui descend (cm). A appeler avant tete4."""
    import anatomie as AN
    if not hasattr(AN, "_P0"):
        AN._P0 = (list(AN.PAUP), list(AN.PAUB), list(AN.PLI))
    f = lambda L, k: [(a, b * k - tombe * max(0, (a - 3.0) / 1.7)) for a, b in L]
    AN.PAUP, AN.PAUB, AN.PLI = f(AN._P0[0], haut), f(AN._P0[1], bas), [(a, b - (1 - haut) * .55 - tombe * max(0, (a - 3.0) / 1.7)) for a, b in AN._P0[2]]

def poils_ras(v, D, zb, zh, a0, a1, n, l, w, c, clair, dirs=(0, .35, -1), seed=1, off=.25, jeu=.16, gris=None, part=.0):
    """Cheveux courts couches sur le crane : n brins entre les angles a0 et a1 (0 = devant, degres) et les hauteurs zb(a), zh(a) sous E0. dirs = (cote, arriere, bas)."""
    g = np.random.default_rng(seed)
    c0 = E0 + A3(0, 1.7, 0)
    t = np.arange(17, 3, -.2)
    K = []
    for i in range(n):
        a = math.radians(g.uniform(a0, a1)) * (1 if i % 2 else -1)
        lo, hi = (f(math.degrees(abs(a))) if callable(f) else f for f in (zb, zh))
        z = lo + (hi - lo) * g.random()
        d = A3(math.sin(a), -math.cos(a), 0)
        q = v.at(D, c0 + A3(0, 0, z) + d * t[:, None]) < 0
        if not q.any():
            continue
        p = c0 + A3(0, 0, z) + d * t[int(np.argmax(q))]
        u = np.cross((0, 0, 1), d)
        e = unit(A3(0, dirs[1], dirs[2]) + u * (dirs[0] * np.sign(a) + g.normal(0, jeu)) + d * .06)
        L = l * g.uniform(.6, 1.25)
        co = np.asarray(gris if gris is not None and g.random() < part else c) * g.uniform(.6, 1.35)
        P = [p + d * (off - .25), p + d * (off + .30) + e * L * .35, p + d * (off + .28) + e * L * .7, p + d * (off + .05) + e * L]
        P[2:] = [P_ + d * .0 for P_ in P[2:]]
        K.append((P, w * g.uniform(.7, 1.25), co * .8, np.asarray(clair) * g.uniform(.6, 1.1) if g.random() < .5 else co * 1.4, d))
    return poils(K, .5)


def tour_etoffe(c, rx, ry, r, mat, dz=(2.0, -1.6), plis=7, seed=3, n=11, m=61, t="chest", ecrase=.8, nu=52, angle=30):
    """Foulard roule autour du cou : tore plisse, plus haut derriere (dz[0]) que devant (dz[1])."""
    g = np.random.default_rng(seed).uniform(0, TAU, 4)

    def f(u, w):
        a, b = TAU * u, TAU * w
        z0 = c[2] + dz[0] * np.clip(-np.cos(a), 0, 1) + dz[1] * np.clip(np.cos(a), 0, 1)
        R = r * (1 + .14 * np.sin(2 * a + g[0]) + .20 * pli(b * 2 + a * plis * .5 + g[1]) + .10 * pli(a * plis + b + g[2]))
        q = np.cos(b) * R * ecrase
        return np.sin(a) * (rx + q) + c[0], c[1] - np.cos(a) * (ry + q), z0 + np.sin(b) * R
    G = grille(f, n, m)[:, :-1]
    return tag(coque(G, mat, None, tuple(c), .2, .2, .05, .05, 0, nu, n - 1, True, (0, 0, 0, 0), True, angle=angle), t)


def tresse_(P, r, c, bout, n=16, dehors=(0, -1, 0), t="hair", brins=2, plat=.80, seed=1, m=6):
    """Natte plate a trois brins, chaque brin en plusieurs meches. Rend les pieces et le trajet."""
    g = np.random.default_rng(seed)
    A = spline(np.asarray(P, float), 100)
    T_ = unit(np.gradient(A, axis=0))
    R = np.interp(np.linspace(0, 1, 100), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r))
    O = np.broadcast_to(np.asarray(dehors, float), A.shape)
    O = unit(O - T_ * (O * T_).sum(1)[:, None])
    S = np.cross(T_, O)
    c, bout = np.asarray(c, float), np.asarray(bout, float)
    core = tube(A[::5], R[::5] * .68, 6, M["crin"])
    set_col(core, "peint", np.tile((*c * .45, 0), (len(core.data.vertices), 1)).astype(np.float32))
    L, dt = [tag(net(core, 34), t)], 1.0 / (n + 1.4)

    def p(q, x, y):
        i = float(np.clip(q, 0, 1)) * 99
        k = int(min(i, 98))
        h = i - k
        l = lambda Q: Q[k] * (1 - h) + Q[k + 1] * h
        return l(A) + l(S) * x * l(R) + l(O) * y * l(R)
    for i in range(n):
        s, q = (1 if i % 2 else -1), i * dt
        w = float(np.interp(q, np.linspace(0, 1, 100), R))
        cc = c + (bout - c) * q * .7
        for b in range(brins):
            e = (b + .5) / brins - .5
            X = [p(q + (x + e * .85) * dt, s * y, z * plat) for x, y, z in ((-.3, .20, .40), (.35, .94, .60), (1.15, .76, 1.02), (1.9, .02, 1.03), (2.4, -.34, .55))]
            k = cc * g.uniform(.75, 1.25)
            L.append(tag(meche4(X, w * .74 / brins ** .8, k, k + (bout - k) * g.uniform(.2, .7), m, (.35, .95, 1.05, .9, .25), dehors=p(q + dt, 0, 1) - p(q + dt, 0, 0), ep=.62), t))
    return L, A


def capte(fn, *a, **kw):
    """Appelle fn et rend aussi la nappe de points donnee a son premier `coque`."""
    d, C = fn.__globals__, []
    vieux = d["coque"]
    d["coque"] = lambda G, *b, **k: (C.append(np.asarray(G, float)), vieux(G, *b, **k))[1]
    try:
        r = fn(*a, **kw)
    finally:
        d["coque"] = vieux
    return r, C[0]


def piquer(q, G, nc, nr, centre, mat="lavs", larg=.24, pas=2.3, ferme=False, marge=.03, off=.26):
    """Fil de piqure pose au creux des losanges d'une couette (u * nc +- w * nr entier). centre(P) = axe de la piece."""
    e = arbre_(q)
    if ferme:
        G = np.concatenate([G, G[:, :1]], 1)
    V, F = [], []
    lon = np.linalg.norm(np.diff(G, axis=0), axis=2).sum(0).mean()
    n = max(4, int(lon * 1.3 / pas))
    W = np.linspace(marge, 1 - marge, n)
    for sg in (1, -1):
        for m_ in range(0, nc) if ferme else range(int(-nr) - 1, int(nc + nr) + 2):
            U = (m_ - sg * W * nr) / nc
            U = U % 1 if ferme else U
            P = bil(G, U[None], W[None])[0]
            N = unit(P - centre(P))
            bon = (U > .015) & (U < .985) if not ferme else np.ones(n, bool)
            X = np.array([p + d * (hauteur_(e, p - d * 4, d, 14) - 4 + off) if b else p for p, d, b in zip(P, N, bon)])
            T_ = unit(np.gradient(X, axis=0))
            S = np.cross(T_, N) * larg
            k = len(V)
            V += [y for x, s in zip(X, S) for y in (x - s, x + s)]
            for i in range(n - 1):
                if bon[i] and bon[i + 1] and np.linalg.norm(X[i + 1] - X[i]) < pas * 4:
                    f = (k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2)
                    a, b, c_ = (np.array(V[j_]) for j_ in f[:3])
                    F.append(f if np.cross(b - a, c_ - b) @ N[i] > 0 else f[::-1])
    V = np.array(V)
    u_ = np.unique(np.array(F))
    r = np.full(len(V), -1)
    r[u_] = np.arange(len(u_))
    return mesh("fil_pique", V[u_], [tuple(int(r[j_]) for j_ in f) for f in F], M[mat])


def froisse(q, a, b, n=9, amp=.9, seed=1, zones=((.5, .15),), larg=(1.0, 1.9), lon=(.5, 1.2), pente=2.2):
    """Plis francs en travers d'un tuyau d'etoffe (axe a-b) : aretes courtes et obliques, un versant raide, serrees autour des zones (t, etalement)."""
    g = np.random.default_rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    d, f, l = repere(a, b)
    P = getV(q)
    L = np.linalg.norm(b - a)
    s = (P - a) @ d
    R = P - a - d * s[:, None]
    th = np.arctan2(R @ l, R @ f)
    h = np.zeros(len(P))
    for i in range(n):
        z, e = zones[i % len(zones)]
        s0, t0, p = (z + g.normal(0, e)) * L, g.uniform(-PI, PI), g.uniform(-pente, pente)
        w, o, k = g.uniform(*larg), g.uniform(*lon), amp * g.uniform(.6, 1.15)
        x = (th - t0 + PI) % TAU - PI
        y = s - s0 - p * x - .5 * np.sin(x * 3 + i)
        w = np.where(y > 0, w, w * .5)
        h = np.maximum(h, k * np.exp(-(y / w) ** 2) * np.exp(-(x / o) ** 4))
    h = h * np.clip(np.minimum(s, L - s) / 2.0 + 1, 0, 1)
    setV(q, P + unit(R) * h[:, None])
    return q
