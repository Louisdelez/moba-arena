"""Outils communs aux champions 55 a 59 (Shizue, Octave, Viperine, Dorian, Sixtine). Ne contient aucun champion.

Les outils venus de lot50.py et de lot65.py sont recopies ici : ces deux fichiers vivent leur vie dans un autre atelier.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import lot40
from lot40 import *
from h_ferreol import anneau_membre, boulons, poche_
from h_marla import seul, tournee
from h_hilda import trace_peau

brancher(sys.modules[__name__])
_coque = bd._coque


# ------------------------------------------------------------------ Recopie de lot50
def disque_(u, k):
    return u * np.sqrt(1 - k * k / 2), k * np.sqrt(1 - u * u / 2)


FORMES = {"carre": lambda u, k: (u, k), "rond": disque_,
          "ecu": lambda u, k: (u * np.interp(k, [-1, -.75, -.4, 0, 1], [.04, .50, .84, 1, 1]), k + .10 * (1 - u * u) * (k > .9)),
          "losange": lambda u, k: ((u + k) / 2, (k - u) / 2),
          "poche": lambda u, k: (u * np.interp(k, [-1, -.8, 1], [.80, 1, .94]), k)}


def cousu(G, u0, v0, w, h, off, mat, trim=None, forme="carre", tour=0.0, dehors=(0, -1, 120), n=8, m=11, ep=.40, bord=.45, fil=None, points=None, bombe=0.0, gonf=None, retourne=False, lisse=.8, sur=None, bas=None, **kw):
    """Piece, poche ou ecusson pose sur la grille d'une etoffe deja faite, au point (u0, v0), demi-tailles en cm. Rend une liste de pieces sans etiquette."""
    G = np.asarray(G, float)
    lu = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1)
    LU, LV = float(np.interp(v0, np.linspace(0, 1, len(lu)), lu)), float(np.linalg.norm(np.diff(G, axis=0), axis=2).sum(0).mean())
    u, k = np.meshgrid(np.linspace(-1, 1, m), np.linspace(1, -1, n))
    D = np.asarray(dehors, float)

    def P(x, y, o):
        U, V = np.clip(u0 + x / LU, 0, 1), np.clip(v0 - y / LV, 0, 1)
        e = .8
        Q = bil(G, U, V)
        a = bil(G, np.clip(U + e / LU, 0, 1), V) - bil(G, np.clip(U - e / LU, 0, 1), V)
        b = bil(G, U, np.clip(V - e / LV, 0, 1)) - bil(G, U, np.clip(V + e / LV, 0, 1))
        N = unit(np.cross(a, b))
        s = 1 if (N * (Q - D)).sum() > 0 else -1
        return Q + N * s * np.asarray(o)[..., None], N * s, s
    s = P(u * w, k * h, 0 * u)[2]                                                # sens de la grille : le dessin ne doit pas etre a l'envers
    s = -s if retourne else s
    c_, s_ = math.cos(tour), math.sin(tour)
    X, Y = FORMES[forme](u, k)
    X, Y = X * w, Y * h
    b_ = off + bombe * np.sqrt(np.clip((1 - u ** 2) * (1 - k ** 2), 0, 1)) + (gonf(u, k) if gonf else 0)
    if sur is not None:                                                          # la piece se couche sur le vrai relief de l'etoffe
        Q, N, _ = P(s * (X * c_ - Y * s_), X * s_ + Y * c_, 0 * u)
        e = arbre_(sur)
        d_ = np.array([[hauteur_(e, Q[i, j_], N[i, j_]) for j_ in range(m)] for i in range(n)])
        d_ = np.maximum(flou(flou(d_, 1.2, 0), 1.2, 1), d_ - .1)
        Q = Q + N * (d_ + b_)[..., None]
    else:
        Q, N, _ = P(s * (X * c_ - Y * s_), X * s_ + Y * c_, b_)
        if lisse:
            Q = flou(flou(Q, lisse, 0), lisse, 1)
    L = [coque(Q, mat, trim, tuple(D), ep, bord, .20, .13, (-.9 if sur is not None else -.35) if bas is None else bas, m + 2, n + 2, False, (1, 1, 1, 1) if trim else (0, 0, 0, 0), angle=24, fil=fil, **kw)]
    if points:
        i = np.concatenate([[(0, j_) for j_ in range(m)], [(i, m - 1) for i in range(1, n)], [(n - 1, j_) for j_ in range(m - 2, -1, -1)], [(i, 0) for i in range(n - 2, -1, -1)]])
        c = Q.mean((0, 1))
        B_ = Q[i[:, 0], i[:, 1]]
        B_ = c + (B_ - c) * (1 + (.35 if not trim else -.9) / np.maximum(np.linalg.norm(B_ - c, axis=1, keepdims=True), 1)) + N[i[:, 0], i[:, 1]] * (ep if trim else .10)
        L.append(tirets(B_, lambda p: p - D, points, pas=1.5, l=.85, w=.15, biais=0 if trim else 1.1))
    return L


def arbre_(o):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([tuple(p) for p in getV(o)], [tuple(f.vertices) for f in o.data.polygons])


def hauteur_(e, p, n, loin=14.0):
    """Hauteur de la surface au-dessus du point p, le long de n (0 si on ne la trouve pas)."""
    from mathutils import Vector
    h = e.ray_cast(Vector(p + n * loin), Vector(-n), loin * 2)[0]
    return float((np.array(h) - p) @ n) if h is not None else 0.0


def gaine_grille(v, D, a, b, off=0.0, T=(0, 1), n=24, m=49, far=18, lisse=1.0):
    """Grille qui fait le tour d'un membre (u : -pi..pi, v : de T[1] a T[0]), pour y coudre des pieces."""
    TH, t = np.linspace(-PI, PI, m)[None], np.linspace(T[1], T[0], n)[:, None]
    return enroule(v, D, a, b, TH, t, off if np.isscalar(off) else np.interp(t, *off), far, lisse)


def poils(L, ep=.55, mat="crin", lueur=0.0, larg=(.62, 1.0, .72), angle=16):
    """Beaucoup de petites meches en une seule piece, 15 triangles chacune. L = [(4 points, demi-largeur, couleur racine, couleur pointe, dehors)]."""
    V, F, C = [], [], []
    for P, w, c0, c1, d in L:
        P = np.asarray(P, float)
        T = unit(np.gradient(P, axis=0))
        O = np.asarray(d, float)[None] - T * (T @ np.asarray(d, float))[:, None]
        O = unit(O)
        S = np.cross(T, O)
        o0 = len(V)
        c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
        for i in range(3):
            q = w * larg[i]
            V += [P[i] - S[i] * q, P[i] + O[i] * q * ep + S[i] * q * .15, P[i] + S[i] * q]
            c = c0 + (c1 - c0) * (0, .25, .85)[i]
            C += [c * .72, c * 1.08, c * .86]
        V.append(P[3])
        C.append(c1)
        for i in range(2):
            a, b = o0 + i * 3, o0 + i * 3 + 3
            F += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1), (a + 2, a, b, b + 2)]
        a = o0 + 6
        F += [(a, a + 1, o0 + 9), (a + 1, a + 2, o0 + 9), (a + 2, a, o0 + 9)]
    o = mesh("poils", np.array(V), F, M[mat])
    n = np.array([getN(o)[i * 10 + 1] @ np.asarray(L[i][4], float) for i in range(len(L))])
    if (n > 0).mean() < .5:
        o.data.flip_normals()
    set_col(o, "peint", np.concatenate([np.clip(np.array(C), 0, 1), np.full((len(C), 1), lueur)], 1).astype(np.float32))
    return net(o, angle)


def fourrure_(P, dehors, L, rangs_=6, par=40, w=1.1, c=(.17, .125, .10), bout=(.52, .42, .31), seed=1, t="chest", base=4.2, a0=1.75, a1=-.75, gonfle=1.0, ferme=False):
    """Meme idee que heros4.fourrure, en meches fines : boudin sombre et rangs couches comme des tuiles."""
    g = np.random.default_rng(seed)
    P = np.asarray(P, float)
    S = spline(np.concatenate([P, P[:1]]) if ferme else P, 60)
    c, bout = np.asarray(c, float), np.asarray(bout, float)
    B0 = np.full(60, base) if ferme else np.interp(np.linspace(0, 1, 60), [0, .12, .88, 1], [.55, 1, 1, .55]) * base
    q = tube(S[::3], B0[::3] * .98, 8, M["crin"])
    set_col(q, "peint", np.tile((*c * .40, 0), (len(q.data.vertices), 1)).astype(np.float32))
    T = unit(np.gradient(S, axis=0))
    K = []
    for r in range(rangs_):
        f_ = r / max(1, rangs_ - 1)
        for i in range(par):
            f = np.clip((i + .5 * (r % 2) + g.uniform(-.35, .35)) / par, 0, 1)
            k = int(f * 59)
            p, d = S[k], unit(np.asarray(dehors(S[k]), float) * (1, 1, 0))
            d = unit(d - T[k] * (d @ T[k]))
            h_ = np.cross(T[k], d)
            h_ = h_ if h_[2] > 0 else -h_
            b = B0[k]
            l = (L(f) if callable(L) else L) * g.uniform(.75, 1.25) * (1.15 - .25 * f_)
            al = a1 + (a0 - a1) * f_ + g.uniform(-.15, .15)
            tg = d * math.sin(al) - h_ * math.cos(al)
            s, X = T[k] * g.uniform(-.45, .45), []
            for u, hh in ((-.10, .05), (.28, .60), (.65, .95), (1.0, 1.0)):
                bb = al - u * l / b * .62
                X.append(p + (d * math.cos(bb) + h_ * math.sin(bb)) * (b + hh * gonfle * 1.3) + tg * u * l * .38 + s * l * u ** 1.5)
            cc = c * g.uniform(.75, 1.25)
            K.append((X, w * g.uniform(.75, 1.25), cc, cc + (bout - cc) * g.uniform(.5, 1.0), d * math.cos(al) + h_ * math.sin(al)))
    return [tag(net(q, 30), t), tag(poils(K), t)]


def pelisse_(A, B_, T, R, par=12, rangs_=9, L=5.0, w=1.0, c=(.17, .16, .17), bout=(.33, .31, .31), seed=2, couche=.75):
    """Poil couche le long d'un membre, de A vers B_. R = rayons sur l'etendue T."""
    g = np.random.default_rng(seed)
    A, B_, c, bout = np.asarray(A, float), np.asarray(B_, float), np.asarray(c, float), np.asarray(bout, float)
    d, f, l = repere(A, B_)
    K = []
    for i in range(rangs_):
        for j_ in range(par):
            a = (j_ + .5 * (i % 2) + g.uniform(-.3, .3)) * TAU / par
            t = T[0] + (T[1] - T[0]) * (i + g.uniform(-.3, .3)) / max(1, rangs_ - 1)
            n = f * math.cos(a) + l * math.sin(a)
            r = np.interp(t, np.linspace(T[0], T[1], len(R)), R)
            p, q = A + (B_ - A) * t + n * r * .88, L * g.uniform(.75, 1.25)
            cc = c * g.uniform(.75, 1.2)
            K.append(([p - d * q * .1, p + d * q * .3 + n * q * .15 * couche, p + d * q * .68 + n * q * .20 * couche, p + d * q + n * q * .14 * couche], w * g.uniform(.75, 1.25), cc, cc + (bout - cc) * g.uniform(.4, 1), n))
    return poils(K)


def toison(P, R, coul, L=7.0, rangs=22, par=11, w=1.5, seed=1, bouffe=1.0, t="pelvis", wave=None, coeur=.80, fin=1.0):
    """Queue touffue : un coeur couvert de rangs de poils couches vers le bout. coul(s) -> couleur, s = 0 (racine) .. 1 (bout)."""
    g = np.random.default_rng(seed)
    S = spline(np.asarray(P, float), 90)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    Lt, s = s[-1], s / s[-1]
    T = unit(np.gradient(S, axis=0))
    N = np.zeros_like(S)
    N[0] = unit(np.cross(T[0], (1, .2, .1)))
    for i in range(1, 90):                                                       # repere transporte : le poil ne tourne pas sur lui-meme
        N[i] = unit(N[i - 1] - T[i] * (N[i - 1] @ T[i]))
    B_ = np.cross(T, N)
    Rf = lambda x: float(np.interp(x, np.linspace(0, 1, len(R)), R))

    def at(x):
        y = min(x, 1.0)
        q = [np.array([np.interp(y, s, A[:, i]) for i in range(3)]) for A in (S, T, N, B_)]
        q[0] = q[0] + q[1] * max(0, x - 1) * Lt
        return q
    q = tube(S[::4], [max(.3, Rf(x) * coeur) for x in s[::4]], 10, M["crin"])
    V = getV(q)
    k = s[np.argmin(((V[:, None] - S[None]) ** 2).sum(-1), 1)]
    set_col(q, "peint", np.concatenate([np.array([np.asarray(coul(x), float) * .55 for x in k]), np.zeros((len(V), 1))], 1).astype(np.float32))
    K = []
    for i in range(rangs):
        f = i / max(1, rangs - 1) * fin
        for j_ in range(par):
            x0 = max(0, f + g.uniform(-.45, .45) / rangs)
            a = (j_ + .5 * (i % 2) + g.uniform(-.3, .3)) * TAU / par
            l = L * g.uniform(.75, 1.3)
            X = []
            da = g.uniform(-.18, .18)
            for u, h in ((-.12, .66), (.28, 1.0), (.65, 1.0 + .16 * bouffe), (1.0, .98 + .22 * bouffe)):
                x = max(0, x0 + u * l / Lt)
                p, _, n_, b_ = at(x)
                X.append(p + (n_ * math.cos(a + da * u) + b_ * math.sin(a + da * u)) * max(.25, Rf(min(x, 1))) * h)
            c0, c1 = np.asarray(coul(x0), float) * g.uniform(.78, 1.12), np.asarray(coul(min(1, x0 + .85 * l / Lt)), float) * g.uniform(.95, 1.40)
            K.append((X, w * g.uniform(.75, 1.25) * min(1, .5 + Rf(x0) / max(R)), c0, c1, X[1] - at(x0)[0]))
    return [tag(x, t, wave) if wave is not None else tag(x, t) for x in (net(q, 30), poils(K))]


def patte_(k, c_, coul, griffe="croc", ratio=.42, L=3.4, r=.72, gonfle=.12, poing_=False, bouts=None):
    """Main de bete : poil ras, doigts plus sombres, griffes. poing_ : la main est fermee sur l'arme."""
    q = k.peau(MAIN, lambda p: p[:, 0] * c_ > 0, "crin", nom="patte")
    setV(q, getV(q) + getN(q) * gonfle)
    apply_mod(q, "DECIMATE", ratio=ratio)
    coul = np.asarray(coul, float)
    pelage(q, lambda p: np.tile(coul, (len(p), 1)) * (1 + .25 * np.sin(p[:, 2:3] * 2.1 + p[:, :1] * 1.3)))
    t = "hand_l" if c_ > 0 else "hand_r"
    out = [tag(net(q, 24), t)]
    if poing_:
        for z, g_ in ((2.85, 1.0), (.85, 1.05), (-1.25, 1.0), (-3.2, .88)):
            out.append(to_hand(pointe([(-1.6 * g_, -3.2 * g_, z), (.2, -3.9 * g_, z), (1.9, -3.7 * g_, z - .1)], r * .9, .04, griffe, 7, 6, None, [1, .8, .04], 20), c_))
    else:
        for d in ("thumb", "index", "middle", "ring", "pinky"):
            a, b = A3(*j(d + "_02", 1)) * (c_, 1, 1), A3(*j(d + "_03", 1)) * (c_, 1, 1)
            e_ = unit(b - a)
            out.append(tag(pointe([b + e_ * 1.4, b + e_ * (1.4 + L * .45) + (0, 0, -.1), b + e_ * (1.4 + L) + (0, 0, -.8)], r, .04, griffe, 7, 6, None, [1, .78, .04], 20), t))
    return out


def oreille_(e, s, c, haut, avant, L, w, creux, coul_ext, coul_int, coul_bout, seed=1, ep=.7, bout=.72, larg=(.86, 1.0, .92, .62, .05), poils=5, courbe=.0):
    """Oreille en cornet : feuille creuse, ourlet, poils clairs dedans. c = base (repere des yeux), haut = direction, avant = ou regarde le creux."""
    c, h, a = np.asarray(e(*c), float), unit(haut), np.asarray(avant, float)
    a = unit(a - h * (a @ h))
    l = np.cross(h, a)
    n, m = 12, 11
    V, U = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
    W = np.interp(V, np.linspace(0, 1, len(larg)), larg) * w
    F_ = -creux * (1 - U ** 2) * np.interp(V, [0, .3, .8, 1], [1, 1, .55, .0]) + courbe * L * V ** 2
    G = c + h * (V * L)[..., None] + l * (U * W)[..., None] + a * F_[..., None]
    q = coque(G, "crin", None, tuple(c + a * 30 + h * L * .5), ep, .3, .1, .15, -.1, m + 1, n, False, (0, 0, 0, 0), True, angle=26)
    P = getV(q)
    v = np.clip((P - c) @ h / L, 0, 1)
    u = np.abs((P - c) @ l) / np.maximum(np.interp(v, np.linspace(0, 1, len(larg)), larg) * w, .2)
    ded = sstep(-.15, .15, getN(q) @ a)
    C = melange(np.tile(np.asarray(coul_ext, float), (len(P), 1)), np.asarray(coul_bout, float), sstep(bout - .08, bout + .10, v))
    I = melange(np.tile(np.asarray(coul_int, float), (len(P), 1)), np.asarray(coul_int, float) * .45, sstep(.75, .2, u) * sstep(.75, .2, v))
    C = melange(C, I, ded * sstep(1.0, .80, u))
    set_col(q, "peint", np.concatenate([np.clip(C, 0, 1), np.zeros((len(C), 1))], 1).astype(np.float32))
    out = [q]
    g = np.random.default_rng(seed)
    for i in range(poils):                                                       # touffe du creux
        x = -1 + 2 * (i + .5) / poils
        p = c + l * x * w * .55 + h * L * .04 + a * .1
        cc = np.asarray(coul_int, float)
        out.append(meche4([p, p + h * L * .28 + a * .9 - l * x * .3, p + h * L * g.uniform(.45, .68) + a * .5 - l * x * w * .25], w * .30, cc * .85, cc * 1.25, 5, (.6, 1, .7, .03), dehors=tuple(a), ep=.4))
    return out


def grandit(T, c, k):
    for q in T:
        setV(q, np.asarray(c, float) + (getV(q) - c) * k)
    return T


def plan2(res=512):
    """Coordonnees -1..1 (y vers le haut) et trait adouci."""
    y, x = np.meshgrid((np.arange(res) + .5) / res * 2 - 1, (np.arange(res) + .5) / res * 2 - 1, indexing="ij")
    aa = 3.0 / res
    return x, y, lambda d: np.clip(.5 - d / aa, 0, 1)


def seg2(x, y, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d + 1e-9), 0, 1)
    return np.hypot(x - a[0] - d[0] * t, y - a[1] - d[1] * t), t


def ligne2(x, y, P, w):
    return np.min([seg2(x, y, a, b)[0] - w for a, b in zip(P, P[1:])], 0)


def poly2(x, y, P):
    P = np.asarray(P, float)
    x, y = np.broadcast_arrays(x, y)
    d, ins = np.full(x.shape, 9.0), np.zeros(x.shape, bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        d = np.minimum(d, seg2(x, y, a, b)[0])
        with np.errstate(divide="ignore", invalid="ignore"):
            ins ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return np.where(ins, -d, d)


def centre_sur(nom, img, G, u, v, taille, couleur, **kw):
    """Embleme peint au point (u, v) de la grille d'une etoffe."""
    G = np.asarray(G, float)
    lu = float(np.median(np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1)))
    lv = float(np.median(np.linalg.norm(np.diff(G, axis=0), axis=2).sum(0)))
    embleme(nom, img, (u * lu, (1 - v) * lv), taille, couleur, **kw)


def croisee(D, v, zh, zb, sur, sous, mat, trim=None, doublure=None, off=1.6, evase=(8, 12), plis=8, amp=1.2, ourlet=None, n=42, m=112, ax=-1.0, taille=100.0, seed=1, bord=1.2, ep=.6, nu=84, nv=26, dessus=1.0, wave=.40, cotes=(0, 1, 1, 1), fil=None):
    """Veste croisee d'une seule piece : le pan gauche passe par-dessus le droit. sur(z), sous(z) : angles des deux bords (0 = devant, + = gauche du personnage)."""
    g = np.random.default_rng(seed).uniform(0, TAU, 4)
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(0, 1, m)[None]
    Z = zh + (zb - zh) * w
    a, b = np.vectorize(sur)(Z).astype(float), TAU + np.vectorize(sous)(Z).astype(float)
    TH = a + (b - a) * u
    Zc = np.maximum(Z, taille - 6)
    G = enroule(v, D, (0, ax, 70), (0, ax, 170), TH, (Zc - 70) / 100, off, 34, 1.6)
    C = np.stack([0 * TH, 0 * TH + ax, 0 * TH], 2)
    R = np.linalg.norm((G - C)[..., :2], axis=2)
    R = np.where(Z < taille, flou(R, 3.0, 1), R)
    k = np.clip((taille - Z) / (taille - zb), 0, 1)
    dos = .5 - .5 * np.cos(TH)
    q = pli(TH * plis + g[0] + .8 * np.sin(TH * 2 + g[1]) + 1.3 * k * np.sin(TH * 3 + g[2]))
    R = R + (evase[0] + (evase[1] - evase[0]) * dos) * k ** 1.05 + q * amp * (k ** .75 + .10 * sstep(taille + 26, taille, Z))
    rec = np.maximum(b - TAU - a, 0)                                             # largeur du recouvrement
    R = R + dessus * sstep(rec + .7, rec, TH - a)
    G = np.stack([np.sin(TH) * R, ax - np.cos(TH) * R, np.broadcast_to(Z + (ourlet(u) if ourlet else 0) * k ** 2, TH.shape)], 2)
    o = coque(G, mat, trim, (0, ax, (zh + zb) / 2), ep, bord, .24, .16, 0, nu, nv, False, cotes, True, doublure=doublure, angle=30, fil=fil)
    return etiquette(o, lambda P: (np.where(P[:, 2] > taille - 2, H.ID["auto"], H.ID["skirt"]), wave * np.clip((taille - P[:, 2]) / (taille - zb), 0, 1) ** 1.4)), G


def cristal_(p, d, L, r, mat, seg=6, seed=0, plat=.9):
    """Aiguille de verre a pans francs, pointe biseautee de travers."""
    g = np.random.default_rng(seed)
    d = unit(d)
    u = unit(np.cross(d, (.3, .5, .81)))
    w = np.cross(d, u)
    a = np.arange(seg) * TAU / seg + g.uniform(-.22, .22, seg) + g.uniform(0, TAU)
    rr = r * g.uniform(.82, 1.12, seg)
    R_ = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w * plat
    p = np.asarray(p, float)
    t = p + d * L + (u * g.uniform(-.5, .5) + w * g.uniform(-.5, .5)) * r
    V = [p + R_[i] * rr[i] * .80 for i in range(seg)] + [p + d * L * g.uniform(.60, .82) + R_[i] * rr[i] for i in range(seg)] + [t]
    F = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [(seg + i, seg + (i + 1) % seg, 2 * seg) for i in range(seg)] + [tuple(range(seg))[::-1]]
    o = mesh("cristal", np.array(V), F, M[mat])
    bpy_normales(o)
    return net(o, 8)


def poing_g(k, mat, teint=None, gonfle=0.0, ratio=.7):
    """Le poing ferme de la main droite, retourne pour la main gauche."""
    q = main_(k, -1, mat, teint, gonfle, ratio)
    setV(q, getV(q) * (-1, 1, 1))
    q.data.flip_normals()
    bpy_normales(q)
    return tag(net(q, 24), "hand_l")


def couture_sur(o, A, B_, a, t0=0.05, t1=.95, mat="fil", off=.12, n=24, **kw):
    """Points de couture poses sur le vrai relief d'un tuyau d'etoffe A-B, a l'angle a (0 = devant, + = dehors). Rend une piece sans etiquette."""
    A, B_ = np.asarray(A, float), np.asarray(B_, float)
    d, f, l = repere(A, B_)
    m = f * math.cos(a) + l * math.sin(a)
    e = arbre_(o)
    P = []
    for t in np.linspace(t0, t1, n):
        c = A + (B_ - A) * t
        P.append(c + m * (hauteur_(e, c, m, 30) + off))
    ax = unit(B_ - A)
    return tirets(np.array(P), lambda p: (p - A) - ax * ((p - A) @ ax), mat, **kw)


def pieces_jambe(k, o, L, A=None, B_=None, dedans=4.0, t="auto"):
    """Pieces cousues sur une jambe de pantalon (o, cote gauche). L = [(angle, z, demi-largeur, demi-hauteur, mat, trim, forme, tour, cotes)]."""
    A, B_ = k.p if A is None else np.asarray(A, float), k.h if B_ is None else np.asarray(B_, float)
    G = gaine_grille(k.vj, k.L, A, B_, dedans)
    for a, z, w, h, m_, tr, fo, tour_, c_ in L:
        ce = A + (B_ - A) * ((z - A[2]) / (B_[2] - A[2]))
        for q in cousu(G, (a + PI) / TAU, (B_[2] - z) / (B_[2] - A[2]), w, h, .4, m_, tr, fo, tour_, tuple(ce), points="fil", sur=o):
            k.membre(q, t, c_)


def leger(o, noms, ratio, mini=60):
    """Comme allege, mais aussi pour les petites pieces repetees (petales, clous, maillons)."""
    for q in o:
        if q.data.materials and q.data.materials[0].name.split(".")[0] in noms and len(q.data.polygons) > mini:
            apply_mod(q, "DECIMATE", ratio=ratio)


# ------------------------------------------------------------------ Recopie de lot65
def recule(d=1.0, dz=0.0):
    """Eloigne les vues en pied (ramures, cimiers, grands chapeaux)."""
    heros4.VUES = tuple((n, a, e, D * (d if D > 400 else 1), r, (c[0], c[1], c[2] + (dz if D > 400 else 0))) for n, a, e, D, r, c in VUES0)
    bd.VUES = heros4.VUES


def dessin(nom, L, res=1024, plein=()):
    """Image unique : L = [([(x, y)...], [largeurs], valeur)] en -1..1 (trait souple), plein = [(polygone, valeur)]."""
    x, y, tr = plan2(res)
    A = np.zeros_like(x)
    for P, v in plein:
        A = np.where(v > 0, np.maximum(A, tr(poly2(x, y, P)) * v), A * (1 - tr(poly2(x, y, P))))
    for P, W, v in L:
        Q = spline(np.array([(a, 0, b) for a, b in P], float), 34)[:, (0, 2)] if len(P) > 2 else np.linspace(P[0], P[1], 8)
        w = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(W)), W)
        d = np.full(x.shape, 9.0)
        for a, b, r0, r1 in zip(Q, Q[1:], w, w[1:]):
            e, t = seg2(x, y, a, b)
            d = np.minimum(d, e - (r0 + (r1 - r0) * t))
        A = np.where(v > 0, np.maximum(A, tr(d) * v), A * (1 - tr(d)))
    return motif(nom, A.astype(np.float32))


def bilan(o, n=22):
    """Les pieces les plus lourdes, pour tenir le budget."""
    from skin_tags import TAGS
    L = sorted(((len(q.data.loops) - 2 * len(q.data.polygons), q.name.split(".")[0], q.data.materials[0].name, TAGS[int(get_col(q, "skin")[0][0])] if "skin" in q.data.color_attributes else "?") for q in o), reverse=True)
    log("bilan", sum(q[0] for q in L), " ".join("%d:%s/%s/%s" % q for q in L[:n]))
    S = {}
    for q in L:
        S[q[1] + "/" + q[2]] = S.get(q[1] + "/" + q[2], 0) + q[0]
    log("familles", sorted(((b, a) for a, b in S.items()), reverse=True)[:n])


def oeil65(c, n, r=1.9, iris="iris", pup=.30, fente=1.0, paup=(20, -26, 9, (.05, .03, .02)), ri=.68):
    """Oeil de bete dont les paupieres couvrent vraiment l'iris : iris affleurant au globe, paupieres par-dessus."""
    c, n = np.asarray(c, float), unit(n)
    s = unit(np.cross((0, 0, 1), n))
    h0 = math.sqrt(1 - ri * ri)
    L = [net(H.blob(tuple(c), (r, r, r), "noir", sub=3), 0)]
    L += cabochon(c + n * r * (h0 - .02), r * ri, r * ri, iris, None, n, r * (1.02 - h0), 20)
    L += cabochon(c + n * r * .985, r * pup * fente, r * pup / max(fente, .3) ** .5 * 1.05, "noir", None, n, r * .05, 14)
    L += cabochon(c + n * r * 1.02 + (0, 0, r * .20) - s * r * .24, r * .13, r * .13, "eclat", None, n, r * .04, 8)
    hi, lo, pente, col = paup
    h, k = np.cross(n, s), 1 if c[0] > 0 else -1
    for z0, z1, p in ((82, hi, -pente), (-82, lo, pente * .25)):
        az, w = np.meshgrid(np.radians(np.linspace(-100, 100, 17)), np.linspace(0, 1, 7))
        el = np.radians(z0 + (z1 + p * np.sin(az) * k - z0) * w)
        G = c + ((n * np.cos(az)[..., None] + s * np.sin(az)[..., None]) * np.cos(el)[..., None] + h * np.sin(el)[..., None]) * r * (1.12 + .09 * (w[..., None] > .9))
        q = coque(G, "crin", None, tuple(c), r * .10, r * .10, .05, .05, 0, 16, 6, False, (0, 0, 0, 0), True, angle=30)
        set_col(q, "peint", np.tile((*col, 0), (len(q.data.vertices), 1)).astype(np.float32))
        L.append(q)
    return L


def clochette(c, r=2.0, mat="or_", d=(0, 0, -1)):
    """Petite cloche ouverte et son battant."""
    c, d = np.asarray(c, float), unit(d)
    q = lathe([(.18 * r, 1.05 * r), (.52 * r, .95 * r), (.72 * r, .35 * r), (.80 * r, -.35 * r), (1.12 * r, -.85 * r), (1.02 * r, -1.0 * r), (.60 * r, -.55 * r), (.05, -.2 * r)], 12, M[mat], "cloche")
    u = unit(np.cross(d, (.2, 1, .1)))
    R = np.stack([u, np.cross(-d, u), -d], 1)
    setV(q, getV(q) @ R.T + c)
    bpy_normales(q)
    return [net(q, 26), anneau_(c - d * r * 1.25, u, d, r * .30, r * .10, mat, 9, 4), net(H.blob(tuple(c + d * r * .95), (r * .30,) * 3, "noir", sub=1), 0)]


def poils_membre(v, D, a, b, T, par, rg, L, w, c, bout, seed=1, off=.1, couche=.35, garde=None, lisse=.6, tombe=(0, 0, -.25)):
    """Poil couche vers a, seme sur la surface vraie d'un membre ou du tronc."""
    g = np.random.default_rng(seed)
    a, b, c, bout = (np.asarray(q, float) for q in (a, b, c, bout))
    d = unit(b - a)
    TH = (np.arange(par)[None] + .5 * (np.arange(rg)[:, None] % 2) + g.uniform(-.3, .3, (rg, par))) * TAU / par
    t = np.linspace(T[0], T[1], rg)[:, None] + g.uniform(-.35, .35, (rg, par)) * (T[1] - T[0]) / max(1, rg - 1)
    P = enroule(v, D, a, b, TH, t, off, 30, 0)
    A = a + (b - a) * t[..., None]
    K = []
    for i in range(rg):
        for j_ in range(par):
            p = P[i, j_]
            if garde and not garde(p):
                continue
            n = unit(p - A[i, j_])
            l = L * g.uniform(.72, 1.28)
            e = unit(-d + np.asarray(tombe, float) + g.normal(0, .12, 3))
            cc = c * g.uniform(.72, 1.25)
            K.append(([p - e * l * .12 - n * .15, p + e * l * .30 + n * l * .16 * couche * 2, p + e * l * .68 + n * l * .20 * couche * 2, p + e * l + n * l * .10 * couche * 2], w * g.uniform(.75, 1.25), cc, cc + (bout - cc) * g.uniform(.35, 1), n))
    return poils(K)


# ------------------------------------------------------------------ Ajouts du lot
VUES0 = heros4.VUES


def fixe(q):
    """Piece dont la grille est deja au juste nombre de triangles : on n'y touche plus."""
    q["fixe"] = 1
    return q


def lance55(i, cuit, g=None):
    """Comme heros4.lance, mais les pieces fixe() gardent leur grille, et le bilan dit ou va le poids."""
    o, T = g["champion%d" % i]()
    n = {}
    for q in o:
        nt = len(q.data.loops) - 2 * len(q.data.polygons)
        if nt > 700 and not q.get("fixe"):
            apply_mod(q, "DECIMATE", ratio=max(.5, 700 / nt) if nt < 2500 else .55)
    for q in o + T:
        m = q.data.materials[0].name
        n[m] = n.get(m, 0) + len(q.data.loops) - 2 * len(q.data.polygons)
    log("lourd", sorted(((b, a) for a, b in n.items()), reverse=True)[:9])
    log("pieces", len(o) + len(T), "triangles", sum(n.values()))
    bilan(o + T, 14)
    if not cuit:
        croquis(str(i))
    else:
        bd.habille(bd.assemble4(o, i, RES, T))
        bd.montre(i)


heros4.lance = lance55


def muette(c, r=2.0, mat="or_", d=(0, 0, -1), bague_c=None):
    """Clochette sans battant : jupe ouverte, deux filets, anse ; on voit le vide dedans."""
    c, d = np.asarray(c, float), unit(d)
    q = lathe([(.16 * r, 1.05 * r), (.50 * r, .97 * r), (.70 * r, .45 * r), (.76 * r, .20 * r), (.84 * r, .12 * r), (.80 * r, -.02 * r), (.84 * r, -.50 * r), (1.16 * r, -.98 * r), (1.06 * r, -1.12 * r), (.66 * r, -.55 * r), (.05, -.1 * r)], 12, M[mat], "cloche")
    u = unit(np.cross(d, (.2, 1, .1)))
    R = np.stack([u, np.cross(-d, u), -d], 1)
    setV(q, getV(q) @ R.T + c)
    bpy_normales(q)
    return [net(q, 26), anneau_(c - d * r * 1.28, u, d, r * .30, r * .10, bague_c or mat, 9, 4)]


def pose_sur(v, D, x, z, off=0.0, cote=-1):
    """Point du tronc vu de face (cote -1) ou de dos (1), decolle de off."""
    return v.onto(D, [(x, 0, z)], (0, cote, 0), off)[0]


def colle(q, a, b, th, t, w, h, mat, trim, fil="fil", n=5, m=5, ep=.35):
    """Piece d'etoffe cousue qui epouse vraiment le tissu q (rayons lances vers l'axe a-b). th : 0 devant, pi derriere. Rend piece et points de couture."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    B = BVHTree.FromPolygons([tuple(p) for p in getV(q)], [tuple(p.vertices) for p in q.data.polygons])
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    f = unit(A3(0, -1, 0) - d * (d @ A3(0, -1, 0)))
    l = np.cross(f, d)
    l = l * (1 if l[0] > 0 else -1)

    def P(x, z, e):
        an = th + x / 13.0
        o = a + (b - a) * t + d * z
        r = f * math.cos(an) + l * math.sin(an)
        c = B.ray_cast(Vector(o + r * 40), Vector(-r))[0]
        return (np.array(c) if c is not None else o + r * 13) + r * e
    G = np.array([[P((u - .5) * w + .5 * math.sin(v * 5), (.5 - v) * h + .4 * math.sin(u * 6), .30) for u in np.linspace(0, 1, m + 2)] for v in np.linspace(0, 1, n + 2)])
    L = [coque(G, mat, trim, tuple(a + (b - a) * t), ep, .55, .2, .12, -.4, m, n, False, (1, 1, 1, 1), angle=30)]
    for k_ in range(18):                                                           # gros points faits a la main
        u = k_ / 18 * 4
        s, v = int(u), u % 1
        x, z = ((v - .5, .5), (.5, .5 - v), (.5 - v, -.5), (-.5, v - .5))[s]
        i_, o_ = P(x * w * .88, z * h * .88, .95), P(x * w * 1.13, z * h * 1.13, .30)
        L.append(net(tube([i_, (i_ + o_) / 2 + unit(i_ - a - d * ((i_ - a) @ d)) * .35, o_], .24, 4, M[fil]), 26))
    return L
