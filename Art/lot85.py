"""Outils communs aux champions 85 a 89 (Solveig, Nayeli, Absalon, Maelle, Tancrede). Ne contient aucun champion."""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import lot80
from lot80 import *
from h_hilda import tresse as natte
from h_basile import tronc

brancher(sys.modules[__name__])
_coque = bd._coque
CT = E0 + A3(0, 1.7, 2.6)                                                          # centre du crane


# ------------------------------------------------------------------ Cheveux peignes, meche par meche
def peigne(v, cap, n, flux, L, w, c0, c1, garde, seed=1, off=(.0, .40, .60, .15), ep=.55, jeu=.10, far=22.0, lueur=0.0, t="head", var=(.72, 1.30)):
    """Meches fines couchees sur le crane, qui suivent un courant : flux(P) = direction, garde(P) = ou il y a des cheveux (repere des yeux)."""
    g = np.random.default_rng(seed)
    i = np.arange(n) + .5
    z, a = 1 - 2 * i / n, i * 2.39996
    N = np.stack([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z], 1)
    P = CT + N * rayons(v, cap, CT, N, 0, far)[:, None]
    P = P[garde(P - E0)]
    l = np.broadcast_to(np.asarray(L(P - E0) if callable(L) else L, float), (len(P),)) * g.uniform(.75, 1.30, len(P))
    br = g.normal(0, jeu, (len(P), 3))
    Q, X = P.copy(), []
    for s in range(4):
        R = unit(Q - CT)
        q = CT + R * (rayons(v, cap, CT, R, 0, far) + off[s])[:, None]
        X.append(q)
        f = np.asarray(flux(q - E0), float) + br
        f = unit(f - R * (f * R).sum(1)[:, None])
        Q = q + f * (l / 3)[:, None]
    c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
    K = []
    for i in range(len(P)):
        k = g.uniform(*var)
        K.append(([X[s][i] for s in range(4)], w * g.uniform(.75, 1.30), c0 * k, c0 * k + (c1 * k - c0 * k) * g.uniform(.4, 1.0), X[1][i] - CT))
    return tag(poils(K, ep, lueur=lueur), t)


def longues(v, cap, trajets, w, c0, c1, n=10, ep=.42, off=(.25, .75, .70, .30), larg=(.85, 1.0, .9, .72, .42), seed=1, far=22.0, t="head", mat="crin"):
    """Meches longues peignees : trajets = [[directions depuis le centre du crane]]. Chaque meche suit le crane d'un bout a l'autre."""
    g = np.random.default_rng(seed)
    out = []
    for i, d in enumerate(trajets):
        U = unit(spline(np.asarray(d, float), n))
        r = rayons(v, cap, CT, U, 0, far)
        h = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(off)), off) * g.uniform(.75, 1.25)
        P = CT + U * (flou(r, .8, 0) + h)[:, None]
        k = g.uniform(.78, 1.16)
        out.append(tag(meche4(P, w * g.uniform(.85, 1.2), np.asarray(c0, float) * k, np.asarray(c1, float) * k, n, larg, dehors=tuple(U[n // 2]), ep=ep, mat=mat), t))
    return out


def lisiere(front=7.0, tempe=2.2, nuque=-6.5, pointe_=.6, marge=0.0):
    """Limite des cheveux : rend garde(P) pour peigne()."""
    def f(P):
        th = np.degrees(np.arctan2(np.abs(P[:, 0]), -(P[:, 1] + .5)))
        zl = np.interp(th, [0, 14, 34, 50, 66, 80, 94, 112, 142, 180], [front - pointe_, front, front + .2, front - 1.0, (front + tempe) / 2, tempe, tempe - 1.4, -1.0, (nuque - 1) / 2 - 1, nuque])
        return P[:, 2] > zl + marge
    return f


def bandeau_(v, z, h, tilt, mat, trim=None, off=.9, ep=.55, bord=.4, m=48, t="head", ph=0.0, n=6, y=1.7, nv=5):
    """Bande qui fait le tour de la tete ; tilt = plus haut devant."""
    TH = np.linspace(-PI, PI, m, endpoint=False)[None]
    k = np.linspace(1, -1, n)[:, None]
    Z = E0[2] + z + h * k + tilt * np.cos(TH + ph)
    G = enroule(v, v.nu, (0, E0[1] + y, E0[2] - 12), (0, E0[1] + y, E0[2] + 16), TH, (Z - E0[2] + 12) / 28, off, 20, 1.0, True)
    return tag(coque(G, mat, trim, (0, E0[1] + y, E0[2] + z), ep, bord, .16, .12, -.4, m, nv, True, (1, 1, 0, 0) if trim else (0, 0, 0, 0), angle=30), t), G


# ------------------------------------------------------------------ Feu et glace peints
def degrade(x, K):
    """Couleur le long d'une echelle : K = [(position, (r, g, b))]."""
    p = [q[0] for q in K]
    return np.stack([np.interp(x, p, [q[1][i] for q in K]) for i in range(3)], -1)


FEU_BLEU = ((0, (.012, .055, .42)), (.22, (.03, .22, .95)), (.48, (.16, .58, 1.0)), (.68, (.96, .52, .10)), (1, (1.0, .72, .24)))
FEU_OR = ((0, (.08, .30, .92)), (.14, (.95, .34, .03)), (.50, (1.0, .56, .08)), (1, (1.0, .80, .30)))


def langue(P, r, K, n=13, seg=6, prof=(.45, 1.05, .85, .45, .03), lum=1.0, plat=None, mat="crin_l"):
    """Une langue de feu : le long de P, couleurs K de la racine a la pointe."""
    P = np.asarray(P, float)
    o = pointe(P, r, .03, mat, n, seg, plat, list(prof), 16)
    V = getV(o)
    S = spline(P, 40)
    x = np.argmin(((V[:, None] - S[None]) ** 2).sum(-1), 1) / 39
    C = degrade(x, K)
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), np.full((len(V), 1), lum)], 1).astype(np.float32))
    return o


def brasier(c, L, R, axe=(0, 0, 1), n=9, seed=0, dehors=FEU_BLEU, dedans=FEU_OR, coeur=4, seg=6, pts=13, lum=.42):
    """Grande flamme en deux couches : langues bleues qui s'enroulent, coeur d'or qui depasse."""
    g = np.random.default_rng(seed)
    c, a = np.asarray(c, float), unit(axe)
    u = unit(np.cross(a, (.2, 1, .1)))
    w = np.cross(a, u)
    out = []
    for i in range(n + coeur):
        ins = i >= n
        b = TAU * (i - n * ins) / (coeur if ins else n) + g.uniform(-.2, .2) + .4 * ins
        e, f = u * math.cos(b) + w * math.sin(b), w * math.cos(b) - u * math.sin(b)
        l = L * (g.uniform(.92, 1.12) if ins else (.62, .86, .74)[i % 3] * g.uniform(.9, 1.1))
        r = R * (.34 if ins else 1.0)
        q = g.uniform(.7, 1.2)
        P = [c + e * r * .55, c + e * r * 1.05 + a * l * .20, c + e * r * .92 + f * R * .42 * q + a * l * .46, c + e * r * .42 + f * R * .30 * q + a * l * .72, c + e * r * .60 - f * R * .20 * q + a * l]
        out.append(langue(P, R * (.40 if ins else .44), dedans if ins else dehors, pts, seg, lum=lum * (1.15 if ins else .9)))
    return out


def etincelles(c, L, R, n=14, seed=1, axe=(0, 0, 1), r=.45, K=FEU_OR):
    """Flammeches detachees."""
    g = np.random.default_rng(seed)
    c, a = np.asarray(c, float), unit(axe)
    out = []
    for i in range(n):
        d = g.normal(size=3)
        p = c + a * L * g.uniform(.2, 1.1) + (d - a * (d @ a)) * R * .55
        s = r * g.uniform(.6, 1.4)
        out.append(langue([p, p + a * s * 2.0 + d * s * .3, p + a * s * 4.5], s, K, 5, 4, (.3, 1, .05)))
    return out


GLACE = ((0, (.018, .095, .26)), (.30, (.05, .26, .54)), (.72, (.20, .56, .84)), (1, (.62, .88, 1.0)))


def lanterne_glace(c, h=15.0, r=6.4, seed=1, seg=9, feu=True, corde_="corde", anse=9.0, glacons=5, eclats=5):
    """Lanterne taillee dans un bloc de glace : paroi a pans, bord casse, la flamme luit au travers ; cordes et stalactites."""
    g = np.random.default_rng(seed)
    c = np.asarray(c, float)
    hs, rs = [0, .06, .34, .66, .92, 1.0], [.66, .86, 1.04, 1.0, .92, .84]
    a0 = g.uniform(0, 6)
    V, X = [], []
    jr = g.uniform(.86, 1.12, (6, seg))
    top = g.uniform(-.10, .24, seg)
    for i, (z, q) in enumerate(zip(hs, rs)):
        for k in range(seg):
            a = a0 + k * TAU / seg + (.5 * TAU / seg if i % 2 else 0) + g.uniform(-.08, .08)
            zz = z + (top[k] if i >= 4 else 0) + g.uniform(-.02, .02) * (0 < i < 4)
            V.append(c + A3(math.cos(a) * r * q * jr[i, k], math.sin(a) * r * q * jr[i, k], zz * h))
            X.append((zz, 0))
    for z, q in ((.96, .66), (.52, .60)):                                            # paroi interieure
        for k in range(seg):
            a = a0 + k * TAU / seg
            V.append(c + A3(math.cos(a) * r * q, math.sin(a) * r * q, (z + (top[k] if z > .9 else 0)) * h))
            X.append((z, 1))
    V.append(c + A3(0, 0, .50 * h))
    X.append((.5, 1))
    m = seg
    F = [tuple(range(m))[::-1]]
    for i in range(7):
        F += [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for k in range(m)]
    F += [(7 * m + k, 7 * m + (k + 1) % m, 8 * m) for k in range(m)]
    o = mesh("glace", np.array(V), F, M["crin_l"])
    V, X = getV(o), np.array(X)
    C = degrade(np.clip(X[:, 0], 0, 1), GLACE)
    f = np.sin(V @ g.uniform(-.5, .5, 3) * 1.6 + seed) * .5 + .5
    k = np.exp(-((X[:, 0] - .50) / .26) ** 2) * (.45 + .55 * f)                      # la chaleur de la flamme dans la glace
    C = melange(C, A3(1.0, .46, .10), k * .85)
    C = melange(C, A3(1.0, .80, .40), X[:, 1])
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), (.05 + .26 * k + .22 * X[:, 1])[:, None]], 1).astype(np.float32))
    L = [net(o, 9)]
    if feu:
        L += brasier(c + (0, 0, h * .60), h * 1.05, r * .56, n=4, seed=seed + 3, coeur=2, seg=5, pts=8)
    for i in range(eclats):                                                         # aiguilles de glace prises dans la paroi
        a = a0 + i * TAU / eclats + g.uniform(-.3, .3)
        e = A3(math.cos(a), math.sin(a), 0)
        b, l = c + e * r * .86 + (0, 0, h * g.uniform(.0, .22)), h * g.uniform(.42, .85)
        d = unit(e * g.uniform(.10, .30) + (0, 0, 1))
        L.append(langue([b, b + d * l * .72, b + d * l], r * g.uniform(.20, .32), ((0, (.05, .22, .46)), (.5, (.22, .62, .90)), (1, (.80, .96, 1.0))), 4, 5, (.9, 1.05, .04), .08))
    for z in (.52,):                                                            # cordes
        q = np.linspace(0, TAU, seg * 2 + 1)
        R = r * float(np.interp(z, hs, rs)) * 1.07
        L.append(net(tube(np.stack([c[0] + np.cos(q) * R, c[1] + np.sin(q) * R, c[2] + z * h + .25 * np.sin(q * 3)], 1), .42, 5, M[corde_]), 30))
    s = c + A3(0, 0, h + anse)
    for i in range(3):
        a = a0 + i * TAU / 3 + .5
        e = A3(math.cos(a), math.sin(a), 0) * r
        L.append(net(tube([c + e * .70 + (0, 0, -.2), c + e * .98 + (0, 0, h * .2), c + e * 1.10 + (0, 0, h * .8), c + e * .70 + (0, 0, h + anse * .35), s], .34, 4, M[corde_]), 30))
    for i in range(glacons):
        a = a0 + i * 2.4
        q = r * g.uniform(.15, .75)
        p = c + A3(math.cos(a) * q, math.sin(a) * q, .4)
        L.append(glacon_(p, g.uniform(2.5, 6.0), g.uniform(.55, .95), seed + i))
    return L


def glacon_(p, l, r, seed=1, d=(0, 0, -1)):
    """Stalactite a cinq pans."""
    p, d = np.asarray(p, float), unit(d)
    return langue([p - d * .6, p + d * l * .45, p + d * l], r, ((0, (.20, .55, .82)), (.5, (.52, .86, 1.0)), (1, (.90, 1.0, 1.0))), 5, 5, (.9, .75, .03), .10)


# ------------------------------------------------------------------ Moufles
def moufle(k, c_, mat, poing_=False, faces=1500, r=1.0, taille=2.4):
    """Mitaine fermee : les doigts ne font qu'une masse, le pouce reste a part."""
    if poing_ is not False:
        v = Vol((-9, -9, -9), (15, 11, 9), .4)
        w = v.new()
        w.add(ell((4.4, 3.3, -.2), (6.6 * r, 3.1 * r, 4.9 * r)))
        for z in (3.1, 1.0, -1.1, -3.1):
            w.add(limb([(1.0, 4.4, z), (-4.0, 3.1, z), (-4.7, -1.2, z), (-1.4, -3.7, z)], [1.9 * r, 1.9 * r, 1.85 * r, 1.7 * r]), 1.3)
        w.add(limb([(7.6, .8, 2.6), (4.2, -2.6, 4.0), (.4, -4.3, 3.4), (-2.0, -4.6, 2.2)], [2.2 * r, 2.0 * r, 1.8 * r, 1.5 * r]), .8)
        q = tailler(v.mesh(w.D, M[mat], faces), taille, .55, 18, 3)
        q = to_hand(incline([q], poing_)[0] if not isinstance(poing_, bool) else q, c_)
    else:
        J = {d: [A3(*j("%s_0%d" % (d, i), 1)) for i in (1, 2, 3)] for d in ("thumb", "index", "middle", "ring", "pinky")}
        P = np.array([p for d in J for p in J[d]])
        v = Vol(P.min(0) - 8, np.maximum(P.max(0), k.c) + 7, .4)
        w = v.new()
        m = (J["index"][0] + J["pinky"][0]) / 2
        w.add(limb([k.c + (k.b - k.c) * .06, (k.c + m) / 2, m], [3.3 * r, 3.5 * r, 3.0 * r]))
        for d in ("index", "middle", "ring", "pinky"):
            a, b, c = J[d]
            w.add(limb([a, b, c, c + unit(c - b) * 2.4], [2.1 * r, 2.0 * r, 1.9 * r, 1.6 * r]), 1.5)
        a, b, c = J["thumb"]
        w.add(limb([a, b, c, c + unit(c - b) * 2.2], [2.2 * r, 1.9 * r, 1.8 * r, 1.5 * r]), .9)
        q = tailler(v.mesh(w.D, M[mat], faces), taille, .55, 18, 3)
        if c_ < 0:
            q = miroir_(q, "hand_r")
    return tag(net(repere_etoffe(q, tuple(getV(q).mean(0)[:2]), 5.0), 24), "hand_l" if c_ > 0 else "hand_r")


# ------------------------------------------------------------------ Etoffes
def laine(P, base, L, n, faces, c, bout_, seed=1, t="chest", larg=(.8, 1, 1.05, 1, .8), sale=None, ferme=False, h=.42):
    """Bourrelet de laine bouclee, sali vers le bas si l'on veut : sale = (z0, z1, couleur)."""
    P = np.asarray(P, float)
    if ferme:
        P = np.concatenate([P, P[:1]])
    q = net(mouton(P, base, L, n, faces, c, bout_, seed, t, h, larg), 75)
    if sale:
        V, C = getV(q), get_col(q, "peint")
        C[:, :3] = melange(C[:, :3], np.asarray(sale[2], float), sstep(sale[1], sale[0], V[:, 2] + 1.5 * np.sin(V[:, 0] * .5)) * .75)
        set_col(q, "peint", C.astype(np.float32))
    return fixe(q)


def surface(q, c0=(0, -1.0), aplat=1.0):
    """Rend sur(a, z, e) : point pose sur la piece q a l'angle a (0 devant, + gauche) et la hauteur z, decolle de e."""
    e_ = arbre_(q)

    def sur(a, z, e=.5):
        d = unit(A3(math.sin(a), -math.cos(a) * aplat, 0))
        c = A3(c0[0], c0[1], z)
        return c + d * (hauteur_(e_, c, d, 70) + e)
    return sur


def points_sur(sur, P, mat, off=.25, t="skirt", wave=0.0, centre=(0, -1), **kw):
    """Points de couture le long de [(angle, z)] sur une surface()."""
    Q = np.array([sur(a, z, off) for a, z in P])
    return tirets(Q, lambda p: A3(p[0] - centre[0], p[1] - centre[1], 0), mat, t=t, wave=wave, **kw)


def cordon_sur(sur, P, r, mat, off=.3, t="skirt", wave=0.0, seg=5, n=None):
    Q = np.array([sur(a, z, off) for a, z in P])
    q = net(tube(spline(Q, n) if n else Q, r, seg, M[mat]), 28)
    return tag(q, t, wave) if callable(wave) or wave else tag(q, t)


def grandir(L, c, s):
    for q in L:
        setV(q, np.asarray(c, float) + (getV(q) - np.asarray(c, float)) * s)
    return L


def bande_sur(G, v0, v1, off, mat, trim=None, u0=0.0, u1=1.0, m=90, n=4, dehors=(0, -1, 80), ep=.45, bord=.45, ferme=False, **kw):
    """Galon cousu tout le long d'une etoffe, entre deux hauteurs de sa grille (0 = premier rang)."""
    U, V = np.meshgrid(np.linspace(u0, u1, m), np.linspace(v0, v1, n))
    Q = bil(np.asarray(G, float), U, V)
    d = Q - A3(dehors[0], dehors[1], 0)
    d[..., 2] = 0
    return coque(Q + unit(d) * off, mat, trim, dehors, ep, bord, .22, .14, -.4, m - 1, n - 1, ferme, (1, 1, 0, 0) if trim else (0, 0, 0, 0), True, angle=26, **kw)


def tour_de_cou(k, z0, z1, off, bulge, mat, trim=None, plis=3, creux=.5, cotes_=(0, 0), av=2.5, m=44, n=11, seed=1, t="neck", y=1.0, tours=1.0):
    """Cache-cou souple : boudin de laine plisse autour du cou, plus bas devant (av)."""
    g = np.random.default_rng(seed).uniform(0, TAU, 3)
    TH, w = np.linspace(-PI, PI, m, endpoint=False)[None], np.linspace(1, 0, n)[:, None]
    Z = z0 + (z1 - z0) * w - av * np.cos(TH)
    o = off + bulge * np.sin(np.clip(w * 1.1, 0, 1) * PI) ** .7 + creux * pli(w * plis * PI + g[0] + .9 * np.sin(TH + g[1]) + .5 * np.sin(TH * 3 + g[2])) + (cotes_[1] * pli(TH * cotes_[0]) if cotes_[0] else 0)
    G = enroule(k.vt, k.T, (0, y, z0 - 12), (0, y, z1 + 12), TH, (Z - z0 + 12) / (z1 - z0 + 24), o, 26, .8, True)
    return tag(coque(G, mat, trim, (0, y, (z0 + z1) / 2), .6, .5, .2, .14, -.3, m, n - 1, True, (1, 1, 0, 0) if trim else (0, 0, 0, 0), True, angle=32), t), G


# ------------------------------------------------------------------ Feuilles, petales, fleurs qui mordent (matiere peinte)
def lame_peinte(G, ep, dessus, dessous=None, angle=30, mat="crin", lueur=0.0):
    """Lame mince fermee : une grille (n, m, 3), couleurs du dessus et du dessous (n, m, 3). Aretes communes au bord, donc peu de triangles."""
    G = np.asarray(G, float)
    n, m = G.shape[:2]
    a, b = np.gradient(G, axis=0), np.gradient(G, axis=1)
    N = unit(np.cross(b, a) + 1e-9)
    i, k = np.meshgrid(np.arange(n), np.arange(m), indexing="ij")
    dedans = (i > 0) & (i < n - 1) & (k > 0) & (k < m - 1)
    I = np.arange(n * m).reshape(n, m)
    J_ = I.copy()
    J_[dedans] = n * m + np.arange(dedans.sum())
    V = np.concatenate([(G + N * ep * .5 * dedans[..., None]).reshape(-1, 3), (G - N * ep * .5)[dedans]])
    F = []
    for x in range(n - 1):
        for y in range(m - 1):
            F.append((I[x, y], I[x + 1, y], I[x + 1, y + 1], I[x, y + 1]))
            F.append((J_[x, y], J_[x, y + 1], J_[x + 1, y + 1], J_[x + 1, y]))
    o = mesh("lame", V, [tuple(int(q) for q in f) for f in F], M[mat])
    h = (getN(o)[I[n // 2, m // 2]] * N[n // 2, m // 2]).sum()
    if h < 0:
        o.data.flip_normals()
    D = np.asarray(dessus, float)
    B_ = D * .62 if dessous is None else np.asarray(dessous, float)
    C = np.concatenate([D.reshape(-1, 3), B_[dedans]])
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), np.full((len(C), 1), lueur)], 1).astype(np.float32))
    return net(o, angle)


FORMES_F = dict(lance=(.10, .62, .98, 1.0, .86, .58, .28, .02), coeur=(.42, 1.0, 1.04, .92, .72, .46, .20, .02), large=(.22, .74, .96, 1.0, .98, .86, .55, .03), petale=(.24, .52, .82, 1.0, 1.02, .92, .62, .22), ruban=(.8, 1, 1, 1, .95, .85, .6, .05))


def feuille_(c, d, haut, l, w, c0, c1, nerv=None, forme="lance", courbe=.30, creux=.22, n=8, m=5, ep=.45, onde=.0, dents=0.0, vrille=0.0, seed=0, dessous=None, lueur=0.0, mat="crin"):
    """Feuille ou petale peint : part de c vers d, dessus tourne vers haut, retombe de courbe x l. c0 = milieu, c1 = bord, nerv = nervures."""
    g = np.random.default_rng(seed)
    c, d, h = np.asarray(c, float), unit(d), np.asarray(haut, float)
    h = unit(h - d * (h @ d))
    s = np.cross(d, h)
    t, x = np.linspace(0, 1, n), np.linspace(-1, 1, m)
    W = np.interp(t, np.linspace(0, 1, 8), FORMES_F[forme]) * w
    if dents:
        W[1:-1:2] *= 1 - dents
    k = vrille * t
    S = s * np.cos(k)[:, None] + h * np.sin(k)[:, None]
    H_ = h * np.cos(k)[:, None] - s * np.sin(k)[:, None]
    P = c + d * (l * (t - .22 * courbe * t ** 2.5))[:, None] - h * (l * courbe * t ** 2)[:, None]
    z = np.abs(x)[None] * creux * W[:, None] + onde * w * np.sin(t[:, None] * 9 + x[None] * 2 + g.uniform(0, 6)) * np.abs(x)[None]
    G = P[:, None] + S[:, None] * (W[:, None] * x)[..., None] + H_[:, None] * z[..., None]
    c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
    k = np.clip(np.abs(x)[None] ** 1.3 * .75 + .35 * t[:, None] ** 2, 0, 1)[..., None]
    C = c0 + (c1 - c0) * k
    C = C * (1 + .16 * np.where(np.arange(n) % 2, 1, -1))[:, None, None] * g.uniform(.85, 1.15)
    if nerv is not None:
        C[:, m // 2] = np.asarray(nerv, float)
    return lame_peinte(G, ep, C, None if dessous is None else np.broadcast_to(np.asarray(dessous, float), G.shape), 24, mat, lueur)


def fleur_(c, nrm, r, c0, c1, coeur=(1.0, .62, .08), n=6, rangs=1, ouv=.55, larg=.46, forme="petale", seed=1, courbe=.28, tour=0.0, lueur=0.0):
    """Fleur : n petales par rang, coeur d'etamines. ouv = 0 a plat .. 1 en bouton."""
    g = np.random.default_rng(seed)
    c, nrm = np.asarray(c, float), unit(nrm)
    u = unit(np.cross(nrm, (.31, .2, .93)))
    w = np.cross(nrm, u)
    L = []
    for k in range(rangs):
        for i in range(n):
            a = tour + (i + .5 * k) * TAU / n + g.uniform(-.08, .08)
            e = u * math.cos(a) + w * math.sin(a)
            q = ouv + .30 * k
            d = e * math.cos(q) + nrm * math.sin(q)
            L.append(feuille_(c + e * r * .10 + nrm * .25 * k, d, nrm * math.cos(q) - e * math.sin(q), r * (1 - .24 * k) * g.uniform(.92, 1.08), r * larg * (1 - .15 * k), c0, c1, None, forme, courbe, .20, 7 if r > 4.2 else 6, 5 if r > 4.2 else 3, r * .07, seed=seed * 9 + i, lueur=lueur))
    for i in range(6):
        a = i * TAU / 6 + .3
        e = u * math.cos(a) + w * math.sin(a)
        L.append(langue([c + e * r * .05, c + e * r * .12 + nrm * r * .30, c + e * r * .20 + nrm * r * .52], r * .055, ((0, coeur), (1, np.minimum(1, np.asarray(coeur, float) * 1.4))), 4, 4, (.7, .7, 1.25), 0.0, None, "crin"))
    return L


def epine_(p, d, l, r, c0, c1, courbe=None, mat="crin"):
    p, d = np.asarray(p, float), unit(d)
    f = np.zeros(3) if courbe is None else np.asarray(courbe, float)
    return langue([p - d * r * .4, p + d * l * .5 + f * l * .12, p + d * l + f * l * .45], r, ((0, c0), (1, c1)), 4, 4, (1, .72, .03), 0.0, None, mat)


VERTF, VERTC, FUCH, ROSE = A3(.030, .130, .040), A3(.200, .420, .075), A3(.560, .020, .220), A3(1.0, .300, .600)


def gobeuse(c, d, haut, r, ouv=.95, seed=1, dents=11, c0=None, c1=None, langue_=True, tige=None, v0=None, v1=None):
    """Fleur carnivore : deux valves bombees, vertes dehors, fuchsia dedans, bordees de longues dents. c = charniere, d = vers la proie."""
    c0, c1 = FUCH if c0 is None else c0, ROSE if c1 is None else c1
    v0, v1 = VERTF if v0 is None else v0, VERTC if v1 is None else v1
    c, d, h = np.asarray(c, float), unit(d), np.asarray(haut, float)
    h = unit(h - d * (h @ d))
    s = np.cross(d, h)
    n, m = 9, 11
    v, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    L = []
    g = np.random.default_rng(seed)
    for k in (1, -1):
        a = k * ouv * (.62 if k > 0 else .48)
        D_ = d * math.cos(a) + h * math.sin(a)
        E = (h * math.cos(a) - d * math.sin(a)) * k                                   # dehors de la valve
        W = np.interp(v, [0, .12, .35, .65, .88, 1], [.30, .62, .98, 1.04, .82, .52])
        G = c + s * (u * W * r)[..., None] + D_ * ((v ** .9 - .10 * u ** 2 * v) * r * 1.55)[..., None] + E * (r * .50 * np.sin(np.clip(v * 1.02, 0, 1) * PI * .93) * (1 - .72 * u ** 2) - .10 * r * v ** 3)[..., None]
        f = np.clip(1.25 - 1.0 * np.hypot(u, (v - .55) * 1.6), 0, 1)[..., None]
        ded = c0 + (c1 - c0) * (1 - f) ** 1.3 * .85
        ded = ded * (1 - .45 * (np.sin(v * 21 + u * 3) * np.sin(u * 13 + v * 4) > .35))[..., None]
        deh = v0 + (v1 - v0) * np.clip(.25 + .75 * v, 0, 1)[..., None] * (1 + .22 * np.sin(u * 14))[..., None]
        GG = G if k > 0 else G[:, ::-1]
        a_, b_ = deh, ded
        A_, B_ = (a_, b_) if True else (b_, a_)
        q = lame_peinte(GG, r * .14, np.broadcast_to(A_ if k > 0 else A_[:, ::-1], G.shape), np.broadcast_to(B_ if k > 0 else B_[:, ::-1], G.shape), 34)
        # quelle face regarde dehors ?
        i0 = n // 2 * m + m // 2
        if getN(q)[i0] @ E < 0:
            C = get_col(q, "peint")
            D2 = np.broadcast_to(B_ if k > 0 else B_[:, ::-1], G.shape).reshape(-1, 3)
            nm = n * m
            dedans = [(x, y) for x in range(1, n - 1) for y in range(1, m - 1)]
            C[:nm, :3] = D2
            for z, (x, y) in enumerate(dedans):
                C[nm + z, :3] = np.broadcast_to(A_ if k > 0 else A_[:, ::-1], G.shape)[x, y]
            set_col(q, "peint", np.clip(C, 0, 1).astype(np.float32))
        L.append(q)
        bord = np.concatenate([G[4:-1, 0], G[-1], G[4:-1, -1][::-1]])
        cen = G[5, m // 2]
        ls = np.linalg.norm(np.diff(bord, axis=0), axis=1)
        t = np.concatenate([[0], np.cumsum(ls)]) / ls.sum()
        for i in range(dents):
            q_ = (i + .5) / dents
            p = np.stack([np.interp(q_, t, bord[:, z]) for z in range(3)])
            o_ = unit(p - cen - E * ((p - cen) @ E))
            L.append(epine_(p, unit(o_ + E * -.25), r * g.uniform(.50, .68) * (1 - .25 * abs(q_ * 2 - 1)), r * .075, v1, A3(.95, .80, .62), -E))
    if langue_:
        L.append(langue([c + d * r * .1, c + d * r * .75 - h * r * .10, c + d * r * 1.35 + h * r * .02 + s * r * .15, c + d * r * 1.75 + h * r * .22 + s * r * .1], r * .17, ((0, c0 * .8), (1, A3(1.0, .45, .20))), 8, 5, (.8, 1, .9, .1), 0.0, None, "crin"))
    if tige is not None:
        L.append(tige_([c + d * r * .12] + [np.asarray(q, float) for q in tige], r * .22, VERTF, VERTC))
    return L


def tige_(P, r, c0=None, c1=None, n=None, seg=6, prof=(1.25, 1, .9, .95, 1.1), mat="crin"):
    """Tige, liane ou racine peinte."""
    c0, c1 = VERTF if c0 is None else c0, VERTC if c1 is None else c1
    P = np.asarray(P, float)
    n = n or max(6, 3 * len(P))
    o = tube(spline(P, n), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(prof)), prof) * r, seg, M[mat])
    V = getV(o)
    S = spline(P, 40)
    x = np.argmin(((V[:, None] - S[None]) ** 2).sum(-1), 1) / 39
    C = (np.asarray(c0, float) + (np.asarray(c1, float) - np.asarray(c0, float)) * x[:, None]) * (1 + .22 * np.sin(x * 31))[:, None]
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), np.zeros((len(V), 1))], 1).astype(np.float32))
    return net(o, 28)


def liane_(P, r, pas=5.0, l=4.6, w=1.7, seed=1, c0=None, c1=None, dehors=None, forme="coeur", t0=.04, t1=.98, fleurs=0, rf=2.2):
    """Liane feuillue le long de P ; dehors(p) = cote ou les feuilles se tournent."""
    g = np.random.default_rng(seed)
    c0, c1 = VERTF if c0 is None else c0, VERTC if c1 is None else c1
    S = spline(np.asarray(P, float), 80)
    T_ = unit(np.gradient(S, axis=0))
    lg = np.linalg.norm(np.diff(S, axis=0), axis=1).sum()
    L = [tige_(P, r, c0, c1, max(8, int(lg / 2.6)), 5)]
    nb = max(2, int(lg / pas))
    for i in range(nb):
        k = int(np.clip((t0 + (t1 - t0) * (i + .5) / nb) * 79, 0, 79))
        p, t = S[k], T_[k]
        e = unit(dehors(p)) if dehors else unit(np.cross(t, (.2, .3, 1)))
        s = np.cross(t, e)
        sg = 1 if i % 2 else -1
        d = unit(s * sg * g.uniform(.7, 1.0) + t * g.uniform(.2, .7) + e * g.uniform(.05, .55))
        if fleurs and i % fleurs == fleurs // 2:
            L += fleur_(p + e * r, unit(e + d * .3), rf * g.uniform(.85, 1.2), FUCH, ROSE, n=5, seed=seed * 5 + i)
        q = g.uniform(.75, 1.2)
        L.append(feuille_(p + e * r * .5, d, e, l * q, w * q, c0 * 1.6, c1, A3(.42, .62, .20), forme, g.uniform(.15, .5), .25, 7, 3, .3, seed=seed * 31 + i))
    return L


_ICO = None


def graines(P, r, K, n=None, seed=0, ecrase=.85, jeu=.06, t=None):
    """Collier de graines : vingt triangles chacune, couleurs K a tour de role."""
    global _ICO
    if _ICO is None:
        q = (1 + 5 ** .5) / 2
        V = unit(np.array([(-1, q, 0), (1, q, 0), (-1, -q, 0), (1, -q, 0), (0, -1, q), (0, 1, q), (0, -1, -q), (0, 1, -q), (q, 0, -1), (q, 0, 1), (-q, 0, -1), (-q, 0, 1)], float))
        F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
        _ICO = V, F
    g = np.random.default_rng(seed)
    S = spline(np.asarray(P, float), 160)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    n = n or max(2, int(s[-1] / (2 * r * ecrase)))
    V, F, C = [], [], []
    for i in range(n):
        x = (i + .5) / n * s[-1]
        p = np.array([np.interp(x, s, S[:, a]) for a in range(3)])
        t_ = unit(np.array([np.interp(x + .5, s, S[:, a]) for a in range(3)]) - np.array([np.interp(x - .5, s, S[:, a]) for a in range(3)]))
        q = r * g.uniform(1 - jeu * 2, 1 + jeu * 2)
        X = _ICO[0] * q
        X = X - np.outer(X @ t_, t_) * (1 - ecrase)
        b = len(V)
        V += list(p + X)
        F += [tuple(b + z for z in f) for f in _ICO[1]]
        c = np.asarray(K[i % len(K)], float) * g.uniform(.8, 1.2)
        C += list(c * (.72 + .45 * (X[:, 2:3] / q * .5 + .5)))
    o = mesh("graines", np.array(V), F, M["crin"])
    set_col(o, "peint", np.concatenate([np.clip(np.array(C), 0, 1), np.zeros((len(C), 1))], 1).astype(np.float32))
    o = fixe(net(o, 50))
    return tag(o, t) if t else o


def pan_sur(sur, a, z, off, mat, trim=None, n=16, m=9, ep=.5, bord=.5, t="skirt", wave=0.0, bas=None, cotes=(0, 1, 1, 1), lisse=1.0, nu=None, nv=None, **kw):
    """Pan d'etoffe couche sur une piece deja faite : a(v) = (angle gauche, angle droit), z = (haut, bas). bas(u) = ourlet."""
    G = np.zeros((n, m, 3))
    for i, v in enumerate(np.linspace(0, 1, n)):
        a0, a1 = a(v) if callable(a) else a
        for k, u in enumerate(np.linspace(0, 1, m)):
            zz = z[0] + (z[1] - z[0]) * v + (bas(u) * v ** 3 if bas else 0)
            G[i, k] = sur(a0 + (a1 - a0) * u, zz, off)
    if lisse:
        G = flou(flou(G, lisse, 0), lisse * .7, 1)
    q = coque(G, mat, trim, (0, -1, float(G[..., 2].mean())), ep, bord, .2, .14, -.3, nu or m + 2, nv or n, False, cotes, True, angle=28, **kw)
    return (tag(q, t, wave) if callable(wave) or wave else tag(q, t)), G


def vers_arme(axe, dw):
    """Direction du monde -> repere de l'arme avant incline(L, axe)."""
    a, z = unit(axe), A3(0, 0, 1)
    w = np.cross(z, a)
    c, K = float(z @ a), np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    R = np.eye(3) + K + K @ K / (1 + c)
    return R.T @ vers_main(np.asarray(dw, float))


def motif_fleurs(nom, res=512, n=6, tiges=True):
    """Broderie qui se repete : grande fleur au centre, petite aux coins, tiges et feuilles entre les deux."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    A, aa = np.zeros((res, res)), 2.5 / res
    cou = lambda d: np.clip(.5 - d / aa, 0, 1)

    def fleur(cx, cy, r, k, tour):
        nonlocal A
        X, Y = (x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5
        q, a = np.hypot(X, Y), np.arctan2(Y, X) + tour
        rr = r * (.62 + .38 * np.abs(np.cos(a * k / 2)) ** .7)
        A = np.maximum(A, cou(q - rr) * (1 - cou(q - r * .30)) * (1 - .8 * cou(np.abs(np.sin(a * k / 2)) * q - .008)))
        A = np.maximum(A, cou(q - r * .20))
    fleur(.5, .5, .27, n, .3)
    fleur(0, 0, .15, 5, .0)
    if tiges:
        for cx, cy, t in ((.5, .02, .6), (.02, .5, 2.2), (.27, .20, .9), (.76, .80, .8), (.24, .78, 2.4), (.78, .24, 2.3)):
            X, Y = (x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5
            u, w = X * math.cos(t) + Y * math.sin(t), -X * math.sin(t) + Y * math.cos(t)
            d = np.abs(w) - .045 * np.sqrt(np.clip(1 - (u / .13) ** 2, 0, 1)) + .02 * (np.abs(u) > .13)
            A = np.maximum(A, cou(d) * (np.abs(u) < .13) * (1 - .9 * cou(np.abs(w) - .006)))
    return motif(nom, A.astype(np.float32))


def natte_(P, r, c, bout, n=20, dehors=None, t="head", brins=2, plat=.85, seed=1, faces=(1,), m=7):
    """Natte qui tourne (couronne) : dehors(p) = cote visible ; chaque brin est fait de plusieurs meches fines."""
    g = np.random.default_rng(seed)
    A = spline(np.asarray(P, float), 120)
    T = unit(np.gradient(A, axis=0))
    R = np.interp(np.linspace(0, 1, 120), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r))
    O = np.array([dehors(p) for p in A], float)
    O = unit(O - T * (O * T).sum(1)[:, None])
    S = np.cross(T, O)
    c, bout = np.asarray(c, float), np.asarray(bout, float)
    core = tube(A[::4], R[::4] * .70, 7, M["crin"])
    set_col(core, "peint", np.tile((*c * .35, 0), (len(core.data.vertices), 1)).astype(np.float32))
    out = [tag(net(core, 34), t)]

    def p(q, x, y):
        i = float(np.clip(q, 0, 1)) * 119
        k = int(min(i, 118))
        h = i - k
        L = lambda Q: Q[k] * (1 - h) + Q[k + 1] * h
        return L(A) + L(S) * x * L(R) + L(O) * y * L(R)
    dt = 1.0 / (n + 1.4)
    for f in faces:
        for i in range(n):
            s, q = (1 if i % 2 else -1), i * dt
            w = float(np.interp(i / max(1, n - 1), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)))
            cc = c * g.uniform(.85, 1.25)
            for b in range(brins):
                e = ((b + .5) / brins - .5) * 1.0
                X = [p(q + (x + e * .85) * dt, s * y, f * z * plat) for x, y, z in ((-.3, .20, .40), (.35, .94, .60), (1.15, .76, 1.02), (1.9, .02, 1.03), (2.4, -.34, .55))]
                nm = p(q + dt, 0, f) - p(q + dt, 0, 0)
                k = cc * g.uniform(.8, 1.3)
                out.append(tag(meche4(X, w * .74 / brins ** .8, k, k + (bout - k) * g.uniform(.2, .8), m, (.35, .95, 1.05, .9, .25), dehors=nm, ep=.62), t))
    return out


# ------------------------------------------------------------------ Coquillages et boucles
def tourne(L, c, ex, ey, ez):
    """Pose des pieces dans le repere (ex, ey, ez) a l'origine c."""
    R = np.stack([unit(ex), unit(ey), unit(ez)], 1)
    for q in L:
        setV(q, getV(q) @ R.T + np.asarray(c, float))
        if np.linalg.det(R) < 0:
            q.data.flip_normals()
    return L


def repere_(axe, face):
    """Repere (ex, ey, ez) : z le long de axe, -y tourne vers face."""
    z = unit(axe)
    y = -unit(np.asarray(face, float) - z * (np.asarray(face, float) @ z))
    return np.cross(y, z), y, z


COQ_BRUN, COQ_CLAIR, COQ_ROSE, COQ_FOND = A3(.420, .170, .070), A3(.900, .760, .560), A3(1.0, .560, .420), A3(.720, .120, .100)


def conque(R=10.0, N=4.0, seg=20, piquants=8, c0=None, c1=None, d0=None, d1=None, pic=.26, lueur=0.0, etire=1.0, q=.56, mat="crin", mat_i=None):
    """Grande conque : spire en +Z, canal en -Z, ouverture tournee vers -Y, levre evasee vers -X. R = rayon du dernier tour. Tachetee dehors, rose dedans."""
    c0, c1 = COQ_BRUN if c0 is None else c0, COQ_CLAIR if c1 is None else c1
    d0, d1 = COQ_FOND if d0 is None else d0, COQ_ROSE if d1 is None else d1
    zA = 1.18
    PR = np.array([(.44, .62), (.70, .46), (.92, .26), (1.02, .06), (1.05, -.16), (1.02, -.40), (.94, -.65), (.82, -.90), (.66, -1.14), (.48, -1.36), (.32, -1.56), (.20, -1.74), (.06, -1.84)])
    LV = np.array([(.46, .70), (.86, .84), (1.20, .78), (1.44, .58), (1.60, .28), (1.60, -.04), (1.66, -.36), (1.52, -.70), (1.40, -1.04), (1.08, -1.34), (.72, -1.60), (.36, -1.78), (.06, -1.84)])   # la grande levre, ronde et ondulee
    n = int(seg * N) + 1
    th = np.linspace(PI - TAU * N, PI, n)
    g = q ** ((PI - th) / TAU)
    m = len(PR)
    P, C = np.zeros((n, m, 3)), np.zeros((n, m, 3))
    k_ = np.arange(m)
    for i, (a, s) in enumerate(zip(th, g)):
        e = np.clip((a - (PI - 1.0)) / 1.0, 0, 1)
        ro = PR[:, 0] + (LV[:, 0] - PR[:, 0]) * e ** 1.7
        ro = ro * (1 + pic * np.maximum(0, np.cos((a - PI) * piquants / 2)) ** 7 * np.interp(k_, [0, 1, 2, 3, 4, 5, 6], [0, .15, .75, 1, .45, .10, 0]))
        z = zA + s * (PR[:, 1] + (LV[:, 1] - PR[:, 1]) * e ** 1.7 - zA)
        P[i] = np.stack([np.cos(a) * ro * s, np.sin(a) * ro * s, z * etire], 1) * R
        t = .5 + .5 * np.sin(a * 5 + k_ * 1.5) * np.cos(k_ * 1.9 + a * 1.3)
        C[i] = c1 + (c0 - c1) * np.clip(t * 1.25 - .15 + .25 * (k_ >= 10), 0, 1)[:, None]
        C[i] = C[i] * (.80 + .20 * np.cos(k_ * PI))[:, None]                          # cotes en spirale
        if a > PI - TAU and a < PI - TAU + 1.7:                                     # bourrelet interieur de l'ouverture
            C[i, 3:] = d1 + (d0 - d1) * np.clip((a - (PI - TAU)) / 1.7, 0, 1)
    I = np.arange(n * m).reshape(n, m)
    F = [(I[i, k], I[i + 1, k], I[i + 1, k + 1], I[i, k + 1]) for i in range(n - 1) for k in range(m - 1) if k < 5 or th[i] > PI - TAU * 1.06]
    F = [tuple(int(x) for x in f) for f in F]
    o = mesh("conque", P.reshape(-1, 3), F, M[mat])
    i0 = (n - 1 - seg // 2) * m + 4
    if getN(o)[i0] @ (P.reshape(-1, 3)[i0] * (1, 1, 0)) < 0:
        o.data.flip_normals()
    set_col(o, "peint", np.concatenate([np.clip(C.reshape(-1, 3), 0, 1), np.full((n * m, 1), lueur)], 1).astype(np.float32))
    L = [net(o, 34)]
    w = 9                                                                           # l'interieur, qui s'enfonce
    B_, K = np.zeros((w, m, 3)), np.zeros((w, m, 3))
    lev = P[-1]
    for i, x in enumerate(np.linspace(0, 1, w)):
        a = PI - 1.55 * x
        f_ = float(np.interp(a, th, np.arange(n)))                                  # l'interieur suit la coquille, un doigt en dedans
        A_ = P[int(f_)] + (P[min(int(f_) + 1, n - 1)] - P[int(f_)]) * (f_ - int(f_))
        ro = np.hypot(A_[:, 0], A_[:, 1]) * (1 - .06 * min(1, x * 6) - .10 * x)
        B_[i] = np.stack([np.cos(a) * ro, np.sin(a) * ro, A_[:, 2] * (1 - .05 * min(1, x * 6)) + 0 * ro], 1)
        K[i] = d1 + (d0 - d1) * x ** .7
    K[0] = np.minimum(1, d1 * 1.25)
    I = np.arange(w * m).reshape(w, m)
    o = mesh("conque_i", B_.reshape(-1, 3), [tuple(int(x) for x in (I[i, k], I[i, k + 1], I[i + 1, k + 1], I[i + 1, k])) for i in range(w - 1) for k in range(m - 1)], M[mat_i or mat])
    i0 = 3 * m + 4
    if getN(o)[i0] @ (B_.reshape(-1, 3)[i0] * (1, 1, 0)) > 0:
        o.data.flip_normals()
    set_col(o, "peint", np.concatenate([np.clip(K.reshape(-1, 3), 0, 1), np.full((w * m, 1), lueur)], 1).astype(np.float32))
    L.append(net(o, 40))
    L.append(tige_(lev[:-1] + (0, -R * .02, 0), R * .055, np.minimum(1, d1 * 1.2), np.minimum(1, c1 * 1.1), 16, 6, (.8, 1.1, 1.2, 1, .7), mat))
    return L


def cerceau(L, z, off=.7, n=28, dz=2.6):
    """Cercle qui epouse une conque (avant pose) a la hauteur z : pour y nouer une corde."""
    V = np.concatenate([getV(q) for q in L[:2]])
    V = V[np.abs(V[:, 2] - z) < dz]
    A = np.arctan2(V[:, 1], V[:, 0])
    R_ = np.hypot(V[:, 0], V[:, 1])
    a = np.linspace(0, TAU, n, endpoint=False)
    r = np.array([max(R_[np.abs((A - x + PI) % TAU - PI) < .42].max(initial=0), R_.mean() * .7) for x in a])
    for _ in range(2):
        r = np.maximum(r, .25 * np.roll(r, 1) + .5 * r + .25 * np.roll(r, -1))
    P = np.stack([np.cos(a) * (r + off), np.sin(a) * (r + off), np.full(n, z)], 1)
    return np.concatenate([P, P[:1]])


def cauri(c, n, haut, r, c0=None, c1=None):
    """Petit cauri : galet bombe, fente dentelee."""
    c0, c1 = A3(.880, .760, .600) if c0 is None else c0, A3(.300, .110, .060) if c1 is None else c1
    q = H.blob((0, 0, 0), (.68, .46, 1.0), "crin", sub=2)
    V = getV(q)
    k = ((np.abs(V[:, 0]) < .16) & (V[:, 1] < 0))[:, None]
    C = np.where(k, c1, c0 * (.72 + .4 * (V[:, 2:3] * .5 + .5)))
    set_col(q, "peint", np.concatenate([np.clip(C, 0, 1), np.zeros((len(V), 1))], 1).astype(np.float32))
    x, y, z = repere_(haut, n)
    setV(q, np.asarray(c, float) + (V[:, :1] * x + V[:, 1:2] * y + V[:, 2:3] * z) * r)
    return net(q, 40)


def tire_bouchon(P, R, r, tours, c0, c1, seed=0, n=None, seg=5, t="head"):
    """Boucle anglaise : une meche qui s'enroule autour de P, de plus en plus serree."""
    g = np.random.default_rng(abs(int(seed)))
    n = n or int(9 * tours)
    S = spline(np.asarray(P, float), n)
    T_ = unit(np.gradient(S, axis=0))
    u = unit(np.cross(T_, (.2, .1, 1) if abs(T_[0] @ A3(0, 0, 1)) < .8 else (.3, 1, .1)))
    w = np.cross(T_, u)
    x = np.linspace(0, 1, n)
    a = x * tours * TAU + g.uniform(0, TAU)
    rr = R * np.interp(x, [0, .15, .75, 1], [.35, 1, .9, .45])
    X = S + (u * np.cos(a)[:, None] + w * np.sin(a)[:, None]) * rr[:, None]
    o = tube(X, r * np.interp(x, [0, .1, .8, 1], [.6, 1, .9, .15]), seg, M["crin"])
    V = getV(o)
    k = np.argmin(((V[:, None] - X[None]) ** 2).sum(-1), 1)
    e = ((V - S[k]) * (X[k] - S[k])).sum(1) / rr[k] ** 2
    c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
    C = (c0 + (c1 - c0) * (x[k] ** 1.3)[:, None]) * (.45 + .6 * np.clip(e, 0, 1.3))[:, None] * g.uniform(.85, 1.2)
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), np.zeros((len(V), 1))], 1).astype(np.float32))
    return tag(net(o, 40), t)


# ------------------------------------------------------------------ Etoffes et filets sur le corps
def echarpe(k, P, W, off, mat, trim=None, plis=4, amp=.7, seed=0, ep=.5, bord=.6, n=30, m=17, t="auto", dedans=(0, 0, 125), angle=30, wave=0.0, tours=3, doublure=None, cotes=(0, 1, 1, 1), nu=None, nv=None, garde=None, ourlet=None, lisser=0):
    """Etoffe drapee le long d'un chemin et repoussee hors du corps : elle ne le traverse jamais. W = demi-largeurs. Rend la piece et sa grille."""
    S = spline(np.asarray(P, float), n)
    T_ = unit(np.gradient(S, axis=0))
    N = unit(S - np.asarray(dedans, float))
    N = unit(N - T_ * (N * T_).sum(1)[:, None])
    U = np.cross(T_, N)
    w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(W)), W)[:, None]
    u, v = np.linspace(-1, 1, m)[None], np.linspace(0, 1, n)[:, None]
    q = amp * (pli(u * plis * .5 * PI + .5 * np.sin(v * 5 + seed) + seed) + 1) * sstep(1.02, .82, np.abs(u))
    G = S[:, None] + U[:, None] * (w * u)[..., None]
    if ourlet is not None:
        G = G + T_[:, None] * (ourlet((u + 1) / 2) * sstep(.8, 1, v))[..., None]
    o_ = off + q
    if garde is not None:                                                           # garde(v) : 1 = pousse hors du corps, 0 = pend librement
        o_ = np.where(garde(v) > .5, o_, -30)
    G = repousse(k, G, o_, tours, .7)
    for _ in range(lisser):                                                          # l'etoffe tendue passe au-dessus des creux
        G[1:-1, 1:-1] = .4 * G[1:-1, 1:-1] + .15 * (G[2:, 1:-1] + G[:-2, 1:-1] + G[1:-1, 2:] + G[1:-1, :-2])
    return tag(coque(G, mat, trim, tuple(dedans), ep, bord, .2, .14, -.2, nu or m + 2, nv or n, False, cotes, True, doublure=doublure, angle=angle), t, wave), G


def filet_sur(sur, a, z, na, nz, r, mat, off=.8, t="skirt", wave=0.0, bas=None):
    """Filet de peche noue sur une piece : deux familles de cordes en biais, un noeud a chaque croisement. Rend (pieces, points du bas)."""
    f = lambda i, j_: sur(a[0] + (a[1] - a[0]) * i / na, z[0] + (z[1] - z[0]) * j_ / nz - (bas(i / na) * j_ / nz if bas else 0), off)
    L, B_ = [], []
    P = {(i, j_): f(i, j_) for i in range(na + 1) for j_ in range(nz + 1)}
    for s in (1, -1):
        for i0 in range(-nz, na + nz + 1):
            Q = [P[(i0 + s * j_, j_)] for j_ in range(nz + 1) if (i0 + s * j_, j_) in P and (i0 + s * j_ + (0 if s > 0 else 0)) >= 0]
            if len(Q) > 1:
                L.append(net(tube(spline(np.array(Q), 2 * len(Q) - 1), r, 4, M[mat]), 30))
    for i in range(0, na + 1):
        B_.append(P[(i, nz)])
    L.append(net(tube(spline(np.array([P[(i, nz)] for i in range(na + 1)]), 2 * na + 1), r * 1.35, 5, M[mat]), 30))
    return [tag(q, t, wave) if callable(wave) or wave else tag(q, t) for q in L], B_


def corde_tour(P, r, c0, c1, n=None, seed=1, dehors=None, t="auto", brins=1):
    """Grosse corde tressee le long de P (natte_ d'une seule face, brins paille)."""
    L = np.linalg.norm(np.diff(spline(np.asarray(P, float), 60), axis=0), axis=1).sum()
    return natte_(P, r, c0, c1, n or int(L / r / 1.25), dehors, t, brins, .8, seed, (1,), 5)
