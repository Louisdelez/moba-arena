"""Phalene, la Charmeuse : femme-papillon de nuit des Canopees d'Ilune (voir CHAMPIONS.md, fiche 28).

Lancer : pool.ps1 'h_phalene:croquis28' | 'h_phalene:champion28'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *

brancher(sys.modules[__name__])

TEINT = (.500, .385, .590)
NEIGE, OMBRE = A3(.660, .620, .690), A3(.270, .200, .350)
OR_, PRUNE = A3(.800, .500, .160), A3(.085, .035, .120)

_tube0 = tube


def tube(P, R, seg=8, mat=None):
    """Tube dont les rayons sont donnes en quelques points."""
    R = np.atleast_1d(np.asarray(R, float))
    if len(R) != len(P):
        R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R)
    return _tube0(P, R, seg, mat)


def peint(o, C, lueur=0.0):
    C = np.asarray(C, float)
    C = np.broadcast_to(C, (len(o.data.vertices), 3)) if C.ndim == 1 else C
    L = np.broadcast_to(np.asarray(lueur, float), (len(C),))
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), L[:, None]], 1).astype(np.float32))
    return o


def lune(c, R, w, e, a0, a1, U, V_, mat, n=30, p=.75):
    """Croissant taille en losange : arc de rayon R dans le plan (U, V), pointes fines."""
    c, U, V_ = np.asarray(c, float), unit(np.asarray(U, float)), unit(np.asarray(V_, float))
    N = np.cross(U, V_)
    P, F = [], []
    for i, a in enumerate(np.linspace(a0, a1, n)):
        t = i / (n - 1)
        k = max(.02, math.sin(PI * t)) ** p
        d = U * math.cos(a) + V_ * math.sin(a)
        q = c + d * R
        P += [q + d * w * k * .55, q + N * e * k, q - d * w * k, q - N * e * k]
    for i in range(n - 1):
        F += [(4 * i + j_, 4 * i + (j_ + 1) % 4, 4 * i + 4 + (j_ + 1) % 4, 4 * i + 4 + j_) for j_ in range(4)]
    F += [(3, 2, 1, 0), tuple(4 * (n - 1) + j_ for j_ in range(4))]
    o = mesh("lune", P, F, M[mat])
    bpy_normales(o)
    return net(o, 24)


def poils(B, l, w, c0, c1, g, brins=3, ouv=.42):
    """Une touffe de duvet : quelques brins fins en eventail. B = (pied, cote ou elle se souleve, sens du poil)."""
    p, e, t = [np.asarray(x, float) for x in B]
    s = np.cross(t, e)
    V, F, C = [], [], []
    for i in range(brins):
        a = ouv * (i - (brins - 1) / 2) + g.uniform(-.14, .14)
        d = t * math.cos(a) + s * math.sin(a)
        q = l * g.uniform(.78, 1.15) * (1 - .12 * abs(i - (brins - 1) / 2))
        o = unit(np.cross(d, e))
        w_ = w * g.uniform(.8, 1.2)
        a0 = len(V)
        for u, h, k in ((-.12, 0, .55), (.28, .32, 1.0), (.66, .40, .72)):
            m = p + d * q * u + e * q * h * g.uniform(.85, 1.15) + s * (i - (brins - 1) / 2) * w * .5
            V += [m - o * w_ * k, m + e * w_ * k * .62, m + o * w_ * k]
            f = float(sstep(-.05, .75, np.array(u)))
            C += [melange(c0[None], c1, np.array([f]))[0] * x for x in (.82, 1.08, .82)]
        V.append(p + d * q + e * q * .30 + s * (i - (brins - 1) / 2) * w * .5)
        C.append(c1 * 1.04)
        F += [(a0 + 3 * j_ + m, a0 + 3 * j_ + (m + 1) % 3, a0 + 3 * j_ + 3 + (m + 1) % 3, a0 + 3 * j_ + 3 + m) for j_ in range(2) for m in range(3)] + [(a0 + 6 + m, a0 + 6 + (m + 1) % 3, a0 + 9) for m in range(3)]
    return V, F, C


def duvet(L, l, w, c0, c1, seed, brins=3, angle=48):
    """Toutes les touffes d'un meme morceau de fourrure, en une seule piece."""
    g = np.random.default_rng(seed)
    V, F, C = [], [], []
    for B in L:
        k = g.uniform(.72, 1.0)
        v, f, c = poils(B[:3], (B[3] if len(B) > 3 else l) * g.uniform(.82, 1.18), w * g.uniform(.85, 1.2), np.asarray(c0, float) * g.uniform(.8, 1.2), melange(np.asarray(c0, float)[None], np.asarray(c1, float), np.array([k]))[0], g, brins)
        F += [tuple(x + len(V) for x in q) for q in f]
        V += v
        C += c
    o = mesh("duvet", V, F, M["crin"])                                                  # brins deja orientes : (sens, dehors, cote) est direct
    return peint(net(o, angle), np.array(C))


def boudin(P, ext, l, base, rangs_, par, seed, w=.95, c0=None, c1=None):
    """Grande collerette de duvet autour d'un trajet : du rang du dessous au rang du dessus."""
    g = np.random.default_rng(seed)
    S_ = spline(np.asarray(P, float), 60)
    T_ = unit(np.gradient(S_, axis=0))
    B0 = np.interp(np.linspace(0, 1, 60), [0, .12, .88, 1], [.55, 1, 1, .55]) * base
    q = tube(S_[::3], B0[::3] * .92, 9, M["crin"])
    out, L = [peint(net(q, 30), c0 * .55)], []
    rg_ = [(x, 1) for x in np.linspace(-.95, 1.35, rangs_ - 2)] + [(3.05, -1), (2.45, -1), (1.85, -1)]         # dehors, puis le versant qui retombe vers le cou
    for r, (a, sens) in enumerate(rg_):
        for i in range(par):
            f = min(max((i + .5 * (r % 2) + g.uniform(-.25, .25)) / par, 0), 1)
            k = int(f * 59)
            d = unit(ext(S_[k]) * (1, 1, 0))
            d = unit(d - T_[k] * (d @ T_[k]))
            h = np.cross(T_[k], d)
            h = h if h[2] > 0 else -h
            al = a + g.uniform(-.14, .14)
            e = d * math.cos(al) + h * math.sin(al)
            t = unit((d * math.sin(al) - h * math.cos(al)) * sens + T_[k] * g.uniform(-.30, .30) + e * .16)
            e = unit(e - t * (e @ t))
            L.append((S_[k] + e * B0[k] * .9, e, t, l * (.62 + .38 * B0[k] / base) * (1 if sens > 0 else .72)))
    return out + [duvet(L, l, w, c0, c1, seed)]


# ------------------------------------------------------------------ Ailes
class Voile:
    """Surface d'aile : quelques nervures (courbes de la racine au bord), le reste est tendu entre elles."""
    def __init__(s, nerv, s_, creux=1.0, n=70, m=90, feston=.045, nb=7, plats=()):
        K = np.array(nerv, float) * (s_, 1, 1)
        A = np.array([spline(q, n) for q in K])                                    # (nervures, n, 3)
        s.D = np.array([spline(A[:, i], m) for i in range(n)])                       # (n, m, 3)
        s.n, s.m, s.s, s.k, s.feston, s.nb = n, m, s_, len(K), feston, nb
        v, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
        N = s.normales(s.D)
        q = np.abs(np.sin(u * (len(K) - 1) * PI))
        for u0, v0, r in plats:                                                      # la toile est bien tendue sous les yeux
            q = q + (.45 - q) * np.exp(-((((u - u0) / r) ** 2 + ((v - v0) / r) ** 2) ** 2))
        s.D = s.D + N * (creux * (1 - q) * v ** .6 - creux * .4 + .8 * np.sin(u * 9 + v * 5) * v ** 2)[..., None]
        s.N = s.normales(s.D)

    def normales(s, D):
        N = unit(np.cross(np.gradient(D, axis=0), np.gradient(D, axis=1)))
        d = D * (1, 1, 0) - (0, -8, 0)
        return N * np.sign((N * d).sum(-1).mean() or 1)

    def lire(s, A, u, v):
        x, y = np.clip(np.asarray(u, float), 0, 1) * (s.m - 1), np.clip(np.asarray(v, float), 0, 1) * (s.n - 1)
        i, j_ = np.minimum(x.astype(int), s.m - 2), np.minimum(y.astype(int), s.n - 2)
        fx, fy = (x - i)[..., None], (y - j_)[..., None]
        return (A[j_, i] * (1 - fx) + A[j_, i + 1] * fx) * (1 - fy) + (A[j_ + 1, i] * (1 - fx) + A[j_ + 1, i + 1] * fx) * fy

    def P(s, u, v, off=0.0):
        return s.lire(s.D, u, v) + s.lire(s.N, u, v) * np.asarray(off, float)[..., None]

    def bord(s, u):
        """Bord festonne."""
        return 1 - s.feston * np.abs(np.sin(u * s.nb * PI)) ** .7

    def toile(s, couleur, nu, nv, frange, dechirure=None):
        f = lambda u, v: tuple(np.moveaxis(s.P(u, v * s.bord(u) * (1 - (dechirure(u) if dechirure else 0))), -1, 0))
        q = coque(grille(f, 40, 91), "crin", frange, (0, -8, 95), .35, .75, .16, .10, 0, nu, nv, False, (0, 1, 1, 1), True, angle=34)
        V = getV(q)
        G, UV = s.D.reshape(-1, 3), np.stack(np.meshgrid(np.linspace(0, 1, s.n), np.linspace(0, 1, s.m), indexing="ij"), -1).reshape(-1, 2)
        ix = np.concatenate([np.argmin(((V[a:a + 256, None] - G[None]) ** 2).sum(-1), 1) for a in range(0, len(V), 256)])
        dehors = ((V - G[ix]) * s.N.reshape(-1, 3)[ix]).sum(1) > -.08
        C, L = couleur(UV[ix, 1], UV[ix, 0], dehors)
        return peint(q, C, L)

    def nervure(s, u, v0, v1, r, mat, n=16):
        v = np.linspace(v0, v1, n)
        return net(tube(s.P(np.full(n, u), v * (s.bord(np.array(u)) - .005), .18), [r, r * .8, r * .5, r * .2], 5, M[mat]), 24)

    def oeil(s, u0, v0, r, incl=0.0):
        """Ocelle dore : anneaux poses sur la toile, prunelle fendue d'une lune."""
        e = 1e-2
        Pu, Pv = (s.P(np.array(u0 + e), np.array(v0)) - s.P(np.array(u0 - e), np.array(v0))) / (2 * e), (s.P(np.array(u0), np.array(v0 + e)) - s.P(np.array(u0), np.array(v0 - e))) / (2 * e)
        E2 = unit(-Pv)
        E1 = unit(Pu - E2 * (Pu @ E2))
        A = np.linalg.pinv(np.stack([Pu, Pv], 1))
        L = []

        def anneau_(r0, r1, h, mat, dx=0.0, dy=0.0, n=26):
            a = np.linspace(0, TAU, n, endpoint=False)
            X = []
            h = h + .42
            plein = r0 < .2 * r                                                        # disque : couronnes serrees pour suivre la toile
            Rg = [(r1 * 1.05, .24), (r1, h)] + ([(r1 * f, h + .02) for f in (.72, .44)] if plein else []) + [(r0, h + .05)]
            nr = len(Rg)
            for rr, hh in Rg:
                X.append((np.cos(a) * rr * .90 + dx, np.sin(a) * rr + dy, np.full(n, hh)))
            Q = np.concatenate([np.stack(q, 1) for q in X])
            d = Q[:, :1] * E1 + Q[:, 1:2] * E2
            uv = d @ A.T
            P = s.P(u0 + uv[:, 0], v0 + uv[:, 1], Q[:, 2])
            F = [(j_ * n + i, j_ * n + (i + 1) % n, (j_ + 1) * n + (i + 1) % n, (j_ + 1) * n + i) for j_ in range(nr - 1) for i in range(n)]
            if plein:
                P = np.vstack([P, s.P(np.array([u0 + (A @ (E1 * dx + E2 * dy))[0]]), np.array([v0 + (A @ (E1 * dx + E2 * dy))[1]]), np.array([h + .06]))])
                F += [((nr - 1) * n + i, (nr - 1) * n + (i + 1) % n, nr * n) for i in range(n)]
            o = mesh("anneau", P, F, M[mat])
            nn = s.lire(s.N, np.array(u0), np.array(v0))
            if np.array(o.data.polygons[n].normal) @ nn < 0:
                o.data.flip_normals()
            L.append(net(o, 30))
        anneau_(.05 * r, 1.0 * r, .22, "prune")
        anneau_(.68 * r, .90 * r, .62, "oeil_or")
        anneau_(.05 * r, .64 * r, .50, "mauve", 0, .02 * r)
        anneau_(.05 * r, .48 * r, .78, "prune", 0, .04 * r)
        anneau_(.05 * r, .33 * r, 1.04, "lueur_or", .08 * r, .10 * r, 18)
        anneau_(.05 * r, .25 * r, 1.30, "prune", 0, .17 * r, 18)
        return L


def ailes():
    onde = lambda P: .60 * np.clip((142 - P[:, 2]) / 115, 0, 1) ** 1.3
    HAUTE = [[(7, 11, 148), (25, 12.5, 153), (38, 16, 132), (47, 20, 98), (54, 23, 56)],
             [(6.5, 11.5, 147), (20, 17, 138), (31, 21, 114), (39, 25, 84), (45, 28, 50)],
             [(6, 12, 146), (15, 19, 130), (22, 25, 104), (28, 30, 78), (32, 33, 52)],
             [(5, 12.5, 145), (9, 19, 126), (13.5, 26.5, 101), (16.5, 32, 78), (18.5, 36, 58)],
             [(2.5, 13, 143), (3.2, 19.5, 124), (4.0, 26, 102), (4.6, 31, 84), (5.4, 34, 70)]]
    BASSE = [[(8, 10.5, 126), (21, 15, 98), (31, 19, 66), (37, 21, 40), (36, 22, 20)],
             [(6, 11, 126), (15, 17, 98), (22, 22, 66), (27, 25, 36), (28, 27, 8)],
             [(4, 11.5, 126), (9, 18.5, 98), (13, 25, 66), (16, 29, 38), (17, 31, 16)],
             [(2, 12, 126), (3, 19.5, 98), (4, 26.5, 68), (4.5, 31, 46), (4.6, 33, 30)]]
    g = np.random.default_rng(8)
    b_ = lambda x, a, l=.012: sstep(a - l, a + l, x)

    def haute(u, v, dehors):
        s = .022 * np.sin(u * 23) + .012 * np.sin(u * 51 + 2) + .05 * np.sin(u * 3.1)
        C = melange(np.tile(A3(.300, .190, .420), (len(u), 1)), A3(.560, .440, .640), sstep(.35, .0, v) + .55 * sstep(.4, 1, np.sin(v * 21 + u * 9 + 2 * np.sin(u * 13)) * .5 + .5))
        C = melange(C, A3(.185, .095, .270), (b_(v + s, .30) - b_(v + s, .385)) * 1.0)
        C = melange(C, A3(.800, .680, .600), (b_(v + s, .385) - b_(v + s, .415)))
        C = melange(C, A3(.420, .230, .480), (b_(v + s, .45) - b_(v + s, .72)) * .55)
        C = melange(C, A3(.140, .062, .215), (b_(v + s * 1.4, .735) - b_(v + s * 1.4, .80)))
        C = melange(C, A3(.820, .700, .620), (b_(v + s * 1.4, .80) - b_(v + s * 1.4, .825)))
        C = melange(C, A3(.110, .050, .175), sstep(.90, .985, v + .05 * np.abs(np.sin(u * 7 * PI))))
        C = melange(C, A3(.120, .055, .190), sstep(.11, .02, u + .03 * np.sin(v * 26)) * sstep(.12, .3, v) * .85)                 # bord d'attaque sombre, mouchete
        C = C * (1 + .10 * np.sin(u * 170) * np.sin(v * 40))[:, None]
        I_ = melange(np.tile(A3(.430, .300, .620), (len(u), 1)), A3(.720, .520, .560), sstep(.25, .85, v))                          # dessous : lavande a rose dore
        I_ = melange(I_, A3(.150, .070, .240), (b_(v + s, .72) - b_(v + s, .77)) + sstep(.90, .985, v))
        return np.where(dehors[:, None], C, I_), 0.0

    def basse(u, v, dehors):
        s = .025 * np.sin(u * 17) + .03 * np.sin(u * 5)
        C = melange(np.tile(A3(.560, .300, .520), (len(u), 1)), A3(.740, .520, .560), sstep(.45, .75, v))
        C = melange(C, A3(.130, .055, .200), (b_(v + s, .84) - b_(v + s, .89)))
        C = melange(C, A3(.110, .050, .175), sstep(.92, .985, v))
        C = melange(C, A3(.300, .140, .380), sstep(.5, 0, v))
        I_ = melange(np.tile(A3(.500, .340, .640), (len(u), 1)), A3(.150, .070, .240), sstep(.88, .98, v))
        return np.where(dehors[:, None], C, I_), 0.0
    L = []
    for s in (1, -1):
        va, vb = Voile(HAUTE, s, 1.3, feston=.05, nb=7, plats=[(.375, .60, .17)]), Voile(BASSE, s, 1.0, feston=.06, nb=6, plats=[(.50, .68, .20)])
        trou = (lambda u: .10 * np.exp(-((u - .30) / .025) ** 2) + .05 * np.exp(-((u - .37) / .015) ** 2)) if s > 0 else (lambda u: .07 * np.exp(-((u - .62) / .02) ** 2))
        L += [va.toile(haute, 52, 34, "frange", trou), vb.toile(basse, 38, 30, "frange")]
        for i in range(5):
            L.append(va.nervure(min(max(i / 4, .012), .985), .02, 1.0, 1.0 if i == 0 else .62, "or_mat" if i == 0 else "nerv"))
        for i in range(4):
            L.append(vb.nervure(min(max(i / 3, .015), .985), .05, 1.0, .5, "nerv"))
        L += va.oeil(.375, .60, 9.2) + vb.oeil(.50, .68, 7.6)
        L.append(net(tube(va.P(np.full(18, .0), np.linspace(0, .9, 18), .0), [1.5, 1.7, 1.3, .9, .3], 7, M["crin"]), 26))
        peint(L[-1], PRUNE * 1.4)
    return [tag(q, "cape", onde) for q in L]


def antenne(s):
    """Antenne plumeuse : une hampe et deux rangs de barbes."""
    P = spline([E0 + A3(s * x, y, z) for x, y, z in ((2.2, -6.6, 8.2), (4.0, -10.2, 13.6), (8.6, -11.0, 20.0), (15.0, -8.0, 24.4), (21.5, -2.6, 25.0), (26.0, 3.0, 21.5))], 40)
    T_ = unit(np.gradient(P, axis=0))
    L = [peint(net(tube(P[::2], [.85, .62, .42, .12], 6, M["crin"]), 24), A3(.330, .170, .200))]
    V, F, C = [], [], []
    for rg in (1, -1):
        for i in range(27):
            t = .16 + .83 * i / 26
            k = min(38, int(t * 39))
            p, tg = P[k] + (P[k + 1] - P[k]) * (t * 39 - k), T_[k]
            n = unit(np.cross(tg, A3(.15 * s, -.9, .35)))
            l = 6.6 * math.sin(PI * min(1, .10 + t * .92)) ** .75 + .3
            d = unit(n * rg + tg * .62)
            h = unit(np.cross(d, tg))
            a = len(V)
            for q, w, e in ((0, .42, .20), (.45, .52, .20), (.82, .34, .14)):
                c = p + d * l * q + tg * l * .16 * q * q - A3(0, 0, .6) * q * q
                V += [c + tg * w, c + h * e, c - tg * w, c - h * e]
            V.append(p + d * l + tg * l * .22 - A3(0, 0, .7))
            F += [(a + 4 * j_ + m, a + 4 * j_ + (m + 1) % 4, a + 4 * j_ + 4 + (m + 1) % 4, a + 4 * j_ + 4 + m) for j_ in range(2) for m in range(4)] + [(a + 8 + m, a + 8 + (m + 1) % 4, a + 12) for m in range(4)]
            C += [A3(.420, .230, .240)] * 4 + [A3(.760, .560, .400)] * 4 + [A3(.840, .690, .520)] * 5
    o = mesh("barbes", V, F, M["crin"])
    bpy_normales(o)
    L.append(peint(net(o, 20), np.array(C)))
    return [tag(q, "head") for q in L]


def lanterne(C, main):
    """La lune-lanterne : un petit astre dore dans son croissant, qui flotte au-dessus de la main."""
    C = np.asarray(C, float)
    R = 7.6
    L = []
    q = H.blob(tuple(C), (R, R, R), "crin_l", sub=4)
    V = getV(q)
    d = unit(V - C)
    g = np.random.default_rng(5)
    c = np.tile(A3(.98, .80, .46), (len(V), 1))
    creux = np.zeros(len(V))
    for i in range(17):                                                             # crateres
        a, r_ = unit(g.normal(0, 1, 3)), g.uniform(.10, .36)
        x = np.arccos(np.clip(d @ a, -1, 1)) / r_
        creux += -.055 * sstep(1, .72, x) * r_ / .3 + .03 * np.exp(-((x - 1.05) / .16) ** 2) * r_ / .3
        c = melange(c, A3(.66, .42, .42), sstep(1.0, .8, x) * .65)
    setV(q, C + d * R * (1 + creux)[:, None])
    peint(q, np.clip(c, 0, 1) ** 1.6 * (.92, .84, .70), .34)
    L.append(net(q, 30))
    U, W = unit(A3(-.80, -.60, 0)), A3(0, 0, 1)
    U2 = unit(A3(-.55, -.80, .2))
    L += [lune(C, 10.4, 3.2, 1.5, math.radians(-215), math.radians(20), U, W, "or_mat", 34), lune(C, 9.6, .8, .8, math.radians(-200), math.radians(5), U, W, "prune", 26)]
    N = np.cross(U, W)
    a = np.linspace(0, TAU, 41)
    for rr, tl, w_ in ((12.6, .42, .30), (13.4, -.55, .24)):
        X = unit(U2 + N * tl)
        Y_ = unit(np.cross(np.cross(X, W + U * tl), X))
        L.append(net(tube(C + (np.cos(a)[:, None] * X + np.sin(a)[:, None] * Y_) * rr, [w_] * 41, 5, M["or_mat"]), 24))
        for i, k in enumerate((3, 17, 29)):                                            # lucioles sur les anneaux
            p = C + (X * math.cos(a[k + 4 * (tl < 0)]) + Y_ * math.sin(a[k + 4 * (tl < 0)])) * rr
            L.append(net(H.blob(tuple(p), (.95 - .15 * i,) * 3, "lueur", sub=2), 0))
            for s in (1, -1):
                L.append(petale(p, (s * .7, .1, .75), (0, -1, .2), 2.6 - .4 * i, .85, "voile", None, .2, .12, .1, 6, 5))
    h = C + (0, 0, R + 2.6)                                                          # bouton et fil de soie jusqu'a la main
    L += [net(H.blob(tuple(h), (1.5, 1.5, 1.2), "or_mat", sub=2), 22), net(H.blob(tuple(h + (0, 0, 1.7)), (.8, .8, .9), "lueur", sub=2), 0)]
    P = spline([h + (0, 0, .6), h + (7, 3, 4.5), (C + main) / 2 + (6, 6, 8), main + (1, -1, 4), main], 26)
    L.append(net(tube(P, [.22] * 26, 5, M["voile"]), 0))
    b = C - (0, 0, 10.4)                                                             # pendeloques : trois quartiers et un gland de soie
    for i, (dx, l) in enumerate(((-3.0, 4.5), (0, 9.0), (3.0, 5.5))):
        p = b + U * dx + (0, 0, .6 + .12 * abs(dx))
        e = p - (0, 0, l)
        L.append(net(tube([p, (p + e) / 2, e], [.20] * 3, 5, M["or_mat"]), 24))
        if i == 1:
            L += gland(e, 8.0, "voile", "or_mat", 1.1)
        else:
            L.append(lune(e - (0, 0, 1.5), 1.6, .9, .45, math.radians(-200 + 180 * (i == 2)), math.radians(20 + 180 * (i == 2)), U, W, "oeil_or", 14))
    return [tag(q, "hand_r") for q in L]


# ------------------------------------------------------------------ Tete
def tete(k):
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v, T = tete4(k, TEINT, dict(menton=(0, .22, 1.05), menton2=(-.60, .2, 1.0), angle=(-.68, 0, .90), arcade=(0, .55, .30), racine=(0, .34, 0), nez=(0, .68, .62), base_nez=(0, .32, .48), aile=(-.22, .2, .42), pommette=(.14, -.28, .18), joue=(.30, -.32, .30), bouche=(-.06, 0, .60), levre=(0, -.30, .58), front=(0, -.20, .05), coin_ext=(.34, 0, .42)), 14000, 1.04,
                 iris=(1.0, .44, .06), iris_g=None, brillant=.5, sourcil=NEIGE * .9, levres=(.300, .070, .200), fard=(.170, .050, .230), cils=True, fronce=.02, epais=.62,
                 marques=[([(4.6, .55), (6.2, 1.5), (7.4, 3.1)], [.20, .26, .02], (.130, .045, .190), .95, True), ([(4.5, -.6), (5.8, -.7), (6.9, .2)], [.05, .16, .02], (.130, .045, .190), .9, True),
                          ([(3.3, -1.75), (3.3, -1.80)], [.20, .20], (1.0, .74, .30), 1, True, .8), ([(4.5, -1.85), (4.5, -1.90)], [.14, .14], (1.0, .74, .30), 1, True, .8), ([(5.5, -1.6), (5.5, -1.65)], [.10, .10], (1.0, .74, .30), 1, True, .8),
                          ([(-.9, 5.2), (0, 4.3), (.9, 5.2)], [.02, .30, .02], (1.0, .74, .30), 1, False, .7)])
    T.append(tag(tailler(crane_cheveux(v, OMBRE * 1.25, 7.4, 1.8, -7.0, .9, .3, 4.5, gonfle=1.0, faces=3600), 2.4, .85), "head"))
    cap = v.nu - 1.2
    r = np.random.default_rng(23)
    for rg, (nb, z_, l0, w_) in enumerate(((14, .05, 7.2, 2.6), (13, .40, 5.6, 2.5), (11, .75, 4.6, 2.3))):                                # cheveux courts, plumeux, qui rebiquent
        for i in range(nb):
            a = -2.15 + 4.3 * (i + .5 * (rg % 2)) / (nb - 1)
            x, y = math.sin(a), math.cos(a)
            q = sur_crane(v, cap, [(x * .35, y * .35 + .05, 1.0), (x * .82, y * .82, .60 + z_ * .3), (x, y, .02 + z_ * .5)], .2 + .5 * rg, 1.5 + .5 * rg, n=5)
            l = l0 + 1.6 * (abs(a) > 1.55) + r.uniform(-1.0, 1.0)
            b = q[-1]
            P = np.vstack([q, [b + (x * .9, y * .8, -l * .50), b + (x * (.6 + 1.6 * rg * .5), y * (.6 + .8 * rg) - .5 * (y < 0), -l * .92 + .7 * rg)]])
            T.append(tag(meche4(P, w_ * r.uniform(.8, 1.2), melange(OMBRE[None], NEIGE, np.array([r.uniform(.45, .85)]))[0], NEIGE * r.uniform(.98, 1.10), 11, (.4, 1, 1.05, .8, .03), vrille=r.uniform(-.35, .35)), "head"))
    for i in range(9):                                                              # frange balayee vers la droite
        x = .85 - 1.5 * i / 8
        q = sur_crane(v, cap, [(x * .35 + .25, .15, 1.10), (x * .70 + .10, -.48, 1.0), (x * .92 - .04, -.90 + .35 * x * x, .64)], .4, 1.7, n=5)
        b = q[-1]
        T.append(tag(meche4(np.vstack([q, [b + (-1.4, -.9, -1.6), b + (-3.3 - r.uniform(0, .8), -.2 + .5 * (x < -.4), -3.0 - r.uniform(0, .8))]]), 2.0 * r.uniform(.8, 1.2), melange(OMBRE[None], NEIGE, np.array([r.uniform(.5, .9)]))[0], NEIGE * 1.06, 11, (.4, 1, 1, .8, .03), dehors=(0, -1, .3)), "head"))
    for i in range(10):                                                             # houppe
        a = i * 2.4 + .4
        d = A3(math.sin(a) * .55, math.cos(a) * .55 + .15, 1.0)
        q = sur_crane(v, cap, [tuple(d * (.8, .8, 1)), tuple(d * (1.5, 1.5, .9))], .9, 2.1, n=4)
        b = q[-1]
        T.append(tag(meche4(np.vstack([q, [b + (d[0] * 5, d[1] * 5, 1.6), b + (d[0] * 9, d[1] * 9, .2 + r.uniform(-1, 1.5))]]), 1.9 * r.uniform(.8, 1.2), melange(OMBRE[None], NEIGE, np.array([r.uniform(.5, .9)]))[0], NEIGE * 1.08, 10, (.4, 1, .95, .7, .03), vrille=r.uniform(-.5, .5)), "head"))
    for s in (1, -1):
        T += antenne(s)
        T.append(tag(peint(net(H.blob(e(s * 2.2, -6.9, 8.4), (1.5, 1.3, 1.4), "crin", sub=2), 18), OR_), "head"))
        p = E0 + (s * 7.9, 1.6, -2.6)                                                 # boucles : gouttes d'or
        T += [tag(net(tube([p, p + (0, -.1, -2.2)], [.16, .16], 5, M["or_mat"]), 24), "head"), tag(net(pointe([p + (0, -.1, -2.0), p + (0, -.1, -3.4), p + (0, -.1, -6.0)], .75, .03, "oeil_or", 6, 6, None, [.2, 1, .03], 16), 14), "head")]
    P = spline([e(-6.8, -5.0, 6.8), e(-3.4, -7.9, 7.2), e(0, -8.7, 6.4), e(3.4, -7.9, 7.2), e(6.8, -5.0, 6.8)], 17)                       # fil d'or au front, une larme de lune
    P = np.array([v.onto(v.nu, [(q[0], 0, q[2])], (0, -1, 0), .35)[0] for q in P])
    T.append(tag(net(tube(P, [.17] * 17, 5, M["or_mat"]), 24), "head"))
    return v, T


# ------------------------------------------------------------------ La championne
def champion28():
    reset()
    rig("Quinn")
    mats3(perle=((.430, .385, .530), dict(soie=1)), perle2=((.600, .550, .680), dict(soie=1)), bandep=((.600, .550, .680), dict(soie=1)), cendre=((.155, .110, .240), dict(soie=1)), voile=((.600, .500, .700), dict(soie=1)), prune=((.070, .028, .100), dict(soie=1)), mauve=((.330, .130, .470), dict(soie=1)), nerv=((.150, .075, .200), dict(soie=1)), frange=((.660, .560, .640), dict(soie=1)), gantp=((.110, .055, .150), dict(rough=.5, edge=1.9, scale=.07, ao=6, bump=.08, cavity=.9)),
          botte=((.120, .062, .160), dict(rough=.55, edge=1.8, scale=.07, ao=6, bump=.1, cavity=.9)), or_mat=((.600, .400, .150), dict(rough=.30, metal=1.0, edge=1.7, scale=.05, ao=5, bump=.04, cavity=.9)), oeil_or=((.860, .560, .160), dict(soie=1, lo=.75, hi=1.3)), lueur=((.55, .24, 1.0), dict(glow=1)), lueur_or=((1.0, .52, .10), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    brode("perle", "ecailles", 4.6, (.560, .420, .200), None, .5, .45)
    M["crin_l"].diffuse_color = (.95, .78, .45, 1)
    bd.PLANS.clear()
    bd.PLANS.update(perle=8.0, botte=6.0)
    o = []
    k = Chair(o, "femme", {"chest": .99, "neck": .95, "spine": .95, "upper": .97, "fore": .98, "mi": .98, "thigh": 1.0, "shin": .99}, poing=False)
    v, T = tete(k)
    log("tete")
    T += ailes()
    log("ailes")
    tv = k.vt
    D = (k.T + 1.5 * np.exp(-((tv.Z - 110) / 9.0) ** 2)).astype(np.float32)                     # taille bien prise
    # --- Peau
    q = k.peau(TRONC, lambda p: (p[:, 2] > 130) & (p[:, 2] < 151), teint=TEINT, nom="gorge")
    setV(q, getV(q) + getN(q) * .14)
    o.append(tag(q, "auto"))
    q = k.peau(BRAS + AVANT, None, teint=TEINT, nom="bras")
    apply_mod(q, "DECIMATE", ratio=.42)
    o.append(tag(net(q, 24), "auto"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        q = k.peau(MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, "gantp", nom="main")
        apply_mod(q, "DECIMATE", ratio=.5)
        o.append(tag(net(q, 24), t))
    q = k.peau(CUISSE + TIBIA, lambda p: (p[:, 2] < 86) & (p[:, 2] > 40), teint=TEINT, nom="jambes")
    apply_mod(q, "DECIMATE", ratio=.45)
    o.append(tag(net(q, 24), "auto"))
    # --- Robe de cocon : corsage, bandes de soie croisees a la taille
    corsage(k, D, lambda a: 137.5 + 3.0 * np.exp(-((np.abs(a) - .42) / .26) ** 2) - 6.0 * np.exp(-((np.abs(a) - 1.55) / .5) ** 2), lambda a: 98.0 + 0 * a, "perle", "or_mat", .5, .5, .25, .3, None, .45, lisse=.8)
    for i, (z, tl, ph, h_, m_) in enumerate(((121.5, 2.6, .5, 1.9, "perle2"), (118.0, -2.4, .2, 1.9, "voile"), (114.2, 2.2, .9, 2.0, "perle2"), (110.4, -2.2, .1, 2.0, "perle2"), (106.6, 1.8, .6, 2.1, "voile"), (103.0, -1.4, .4, 2.1, "perle2"))):
        o.append(bague(tv, D, z, h_, tl, ph, "bandep" if m_ == "perle2" else m_, None, 1.55 + .28 * (i % 3), .5, t="auto", bord=.2))
    # ras de cou de soie, un quartier de lune au creux de la gorge
    o.append(bague(tv, D, 150.6, 1.5, -1.7, PI / 2, "gantp", "or_mat", .55, .5, t="neck", bord=.35))
    p = tv.onto(D, [(0, 0, 148.6)], (0, -1, 0), 1.3)[0]
    o += [tag(lune(p + (0, 0, -1.6), 1.9, 1.0, .5, math.radians(-200), math.radians(20), (1, 0, 0), (0, 0, 1), "oeil_or", 18), "chest"), tag(net(H.blob(tuple(p + (0, -.2, -1.2)), (.8, .6, .8), "lueur", sub=2), 0), "chest")]
    for s in (1, -1):                                                               # petales de corsage, comme deux ailes fermees
        def f(u, w, s=s):
            x = u * 2 - 1
            X_ = s * (5.4 + 5.6 * w ** .8 + x * 5.2 * np.sin(PI * np.clip(.12 + .88 * w, 0, 1)) ** .8)
            Z_ = 123.0 + 18.5 * w - 1.8 * x * x
            P = tv.onto(D, np.stack([X_.ravel(), 0 * X_.ravel(), Z_.ravel()], 1), (0, -1, 0), 1.2).reshape(*X_.shape, 3)
            return P[..., 0], P[..., 1] - .5 * (1 - x * x), P[..., 2]
        o.append(tag(coque(grille(f, 12, 11), "perle2", "or_mat", (0, 20, 130), .45, .4, .2, .12, -.2, 10, 11, False, (1, 1, 1, 1), angle=26), "chest"))
    # --- Jupe : un fond fronce, puis six petales en ailes, plus longs a gauche
    long_ = lambda a: 27.0 + 13.0 * np.exp(-((a - 1.2) / 1.1) ** 2) + 4.0 * np.exp(-((np.abs(a) - PI) / .8) ** 2)

    def fond_(u, w):
        a = u * TAU - PI
        R = 13.8 + 7.4 * w ** .85 + (.25 + 1.5 * w) * pli(a * 13 + .6 * np.sin(a * 2))
        return np.sin(a) * R, -1.3 - np.cos(a) * R * .84, 100.5 - (long_(a) - 3.0) * w + .8 * np.sin(a * 13) * w ** 3
    G = grille(fond_, 18, 131)[:, :-1]
    o.append(tag(coque(G, "cendre", "voile", (0, -1.3, 85), .4, .5, .2, .12, 0, 72, 8, True, (0, 1, 0, 0), True, doublure="prune", angle=30), "skirt", .25))
    for i, (a0, half, dl, m_) in enumerate(((-2.35, .62, 0, "perle"), (2.45, .62, 0, "perle"), (-1.35, .60, -1, "perle2"), (1.45, .62, 4, "perle2"), (-.42, .56, -3, "perle"), (.55, .60, 3, "perle"))):
        def f(u, w, a0=a0, half=half, dl=dl, i=i):
            x = u * 2 - 1
            a = a0 + half * x * np.interp(w, [0, .15, .55, .85, 1], [.72, .85, 1.0, .72, .10]) + .10 * w * w
            R = 15.0 + .45 * (i % 3) + 9.6 * w ** .9 - 1.4 * np.abs(x) ** 2 * w + .9 * np.sin(x * 7 + i) * w
            return np.sin(a) * R, -1.3 - np.cos(a) * R * .84, 101.0 - (long_(a0) + dl) * w - 1.5 * (1 - x * x) * w
        o.append(pan(f, m_, "or_mat", 18, 15, .95, .45, (0, -1.3, 85), "skirt", .28, (0, 1, 1, 1), "mauve", None, 13, 15))
    o.append(bague(tv, D, 99.6, 1.5, .8, .9, "or_mat", None, 2.6, .8, t="pelvis", bord=.35))
    p = tv.onto(D, [(5.4, 0, 100.2)], (0, -1, 0), 4.0)[0]                              # fermoir : lune et ocelle
    o += [tag(q, "pelvis") for q in cabochon(tuple(p), 2.6, 2.6, "lueur_or", "or_mat", (.35, -1, 0), 1.2, 16, .5)] + [tag(lune(p + (0, -.4, 0), 4.0, 1.4, .7, math.radians(-200), math.radians(20), (1, .35, 0), (0, 0, 1), "or_mat", 20), "pelvis")]
    for i, (x, l) in enumerate(((4.2, 26), (6.0, 33), (7.8, 22))):                         # fils de soie, une luciole au bout
        a, b = A3(x, p[1] - .4, 98), A3(x + 2.6, p[1] - 9.5 - .10 * l, 98 - l)
        P = spline([a, a * .6 + b * .4 + (0, -2.6, 0), b], 12)
        o += [tag(net(tube(P, [.30] * 12, 5, M["voile"]), 0), "skirt", .3), tag(net(H.blob(tuple(b), (1.0, 1.0, 1.3), "lueur" if i != 1 else "lueur_or", sub=2), 0), "skirt", .3)]
    # --- Fourrure blanche : grande collerette ouverte sur la gorge, plus epaisse a gauche
    A_ = [(-5.0, -11.4, 137.5), (-9.8, -10.0, 143.5), (-14.6, -4.4, 149.2), (-14.2, 3.8, 152.6), (-6.4, 9.6, 154.6), (0, 11.0, 155.0), (6.4, 9.6, 154.6), (14.8, 3.8, 152.8), (15.6, -4.6, 149.2), (10.4, -10.6, 143.0), (4.0, -12.4, 136.0)]
    T += [tag(q, "chest") for q in boudin(A_, lambda p: p - A3(0, -1.0, p[2]), 7.4, 3.5, 7, 42, 6, 1.05, OMBRE * 1.15, NEIGE * 1.06)]
    p = A3(-.4, -14.6, 135.6)                                                         # broche : papillon de lune
    o += [tag(q, "chest") for q in cabochon(tuple(p), 1.7, 2.2, "lueur", "or_mat", (0, -1, .1), 1.0, 14, .5)]
    for s in (1, -1):
        for dz, l, w_ in ((.75, 6.0, 2.1), (-.55, 4.4, 1.7)):
            o.append(tag(petale(p + (s * 1.0, .3, dz), (s * .85, .10, dz), (0, -1, .1), l, w_, "oeil_or", "or_mat", .15, .35, .25, 9, 7, .3), "chest"))
    # --- Bras : bracelet en spirale a droite, gant long a gauche, manchettes de fourrure
    for t0 in (.40, .47, .54):
        TH = np.linspace(-PI, PI, 30, endpoint=False)[None]
        G = enroule(k.vb, k.A, k.b, k.a, TH, t0 + np.linspace(.018, -.018, 3)[:, None] + .035 * np.sin(TH + 1), .5, 16, .6, True)
        k.membre(coque(G, "or_mat", None, tuple((k.a + k.b) / 2), .45, .3, .1, .1, -.1, 30, 2, True, (0, 0, 0, 0), angle=26), "upperarm_l", "r")
    k.membre(fourreau(k.c + (k.b - k.c) * .10, k.a, (0, .80), ([0, .2, .5, .62, .80], [3.4, 4.4, 5.2, 5.4, 5.8]), "gantp", "or_mat", 5, .28, 26, 40, .5, .45, (0, 1), fronce=((.60, .08, 40, .4),), dos=True, seed=5, nv=24), "auto", "l")
    for q in bandage(k.vb, k.A, k.c, k.b, .12, .78, 7, 1.7, "bandep", .75, 9):
        k.membre(q, "lowerarm_l", "r")
    d_, f_, l_ = repere(k.c, k.b)
    a = np.linspace(0, TAU, 13)
    c0 = k.c + (k.b - k.c) * .13
    Q_ = [c0 + (f_ * math.cos(x) + l_ * math.sin(x)) * 3.6 for x in a]
    g = np.random.default_rng(4)
    B_ = []
    for rg in range(4):                                                             # touffes couchees vers la main
        for i in range(15):
            x = (i + .5 * rg) * TAU / 15 + g.uniform(-.1, .1)
            n_ = f_ * math.cos(x) + l_ * math.sin(x)
            B_.append((c0 + (k.b - k.c) * (.02 + .040 * rg) + n_ * (3.7 + .25 * rg), n_, -d_ if np.dot(d_, k.b - k.c) > 0 else d_))
    k.membre(duvet(B_, 5.0, .85, OMBRE * 1.2, NEIGE * 1.04, 4), "lowerarm_l")
    # --- Jambes : bas de soie, jarretiere, bottines souples a revers de fourrure
    k.membre(fourreau(k.p, k.g + (k.h - k.g) * .34, (.12, 1), ([.12, .3, .5, .62, .70, .85, 1], [4.4, 5.6, 6.2, 6.3, 6.6, 7.4, 8.0]), "cendre", "or_mat", 3, .18, 34, 44, .45, .5, (0, 1), fronce=((.68, .06, 40, .4),), dos=True, seed=6, nv=26), "auto", "l")
    k.membre(fourreau(k.p, k.g + (0, 0, -3), (.12, 1), ([.12, .35, .62, .85, 1], [4.4, 5.8, 6.3, 6.3, 6.5]), "cendre", "or_mat", 3, .18, 26, 44, .45, .5, (0, 1), dos=True, seed=7, nv=20), "auto", "r")
    for t0 in (.30, .42, .54):                                                        # liens de soie croises
        TH = np.linspace(-PI, PI, 36, endpoint=False)[None]
        for s in (1, -1):
            G = enroule(k.vj, k.L, k.p, k.g, TH, t0 + .05 * s * np.cos(TH) + np.linspace(.013, -.013, 3)[:, None], 1.35 + .2 * (s > 0), 16, 1.2, True)
            k.membre(coque(G, "voile", None, tuple((k.p + k.g) / 2), .35, .25, .1, .1, -.1, 34, 2, True, (0, 0, 0, 0), angle=26), "calf_l")
    F = chausse(k, "botte", "sombre", 16, pointe_=1.04)
    sangles_nettes(k, F, (10.5,), "voile", "or_mat", .7)
    B_ = []
    for rg in range(3):
        for i in range(17):
            x = (i + .5 * rg) * TAU / 17 + g.uniform(-.1, .1)
            n_ = A3(math.cos(x), math.sin(x), 0)
            B_.append((A3(k.p[0], k.p[1], 0) + (k.g - k.p) * A3(.18, .18, 0) + (0, 0, 14.6 + 1.5 * rg) + n_ * (5.0 + .15 * rg), n_, A3(0, 0, -1)))
    k.membre(duvet(B_, 5.4, .95, OMBRE * 1.2, NEIGE * 1.04, 7), "calf_l")
    T += lanterne((-57.0, -27.0, 113.0), A3(-49.0, -20.0, 98.0))
    log("corps")
    return o, T


if __name__ == "__main__":
    principal(globals())
