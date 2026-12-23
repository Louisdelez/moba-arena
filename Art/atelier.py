"""Atelier des champions, troisieme version : coques nettes a lisere regulier, etoffes a grands plis, meches sculptees, motifs brodes.

Principe : une piece = une grille de points posee sur le corps. Le bord suit la grille, donc le lisere garde la meme largeur
partout et les aretes sont franches. Rien n'est decime ensuite : la grille est deja economique.
Repere : avant = -Y, gauche du personnage = +X.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import champions as C5
from champions import *

TAU = 2 * math.pi
E0 = EYE.astype(float)


# ------------------------------------------------------------------ Petits outils
def net(o, angle=36):
    """Aretes franches au-dela de l'angle ; la piece ne sera pas decimee."""
    if angle:
        o.data.set_sharp_from_angle(angle=math.radians(angle))
    o["net"] = 1
    return o


def unit(a):
    a = np.asarray(a, float)
    return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)


def bil(G, u, v):
    """Lecture bilineaire d'une grille : u le long des colonnes, v le long des rangs, dans 0..1."""
    n, m = G.shape[:2]
    a, b = np.clip(v, 0, 1) * (n - 1), np.clip(u, 0, 1) * (m - 1)
    i, k = np.minimum(a.astype(int), n - 2), np.minimum(b.astype(int), m - 2)
    f, g = (a - i)[..., None], (b - k)[..., None]
    return G[i, k] * (1 - f) * (1 - g) + G[i + 1, k] * f * (1 - g) + G[i, k + 1] * (1 - f) * g + G[i + 1, k + 1] * f * g


def flou(A, s, axe, boucle=False):
    """Lissage gaussien d'une grille le long d'un axe."""
    if s <= 0:
        return A
    r = max(1, int(3 * s))
    k = np.exp(-(np.arange(-r, r + 1) / s) ** 2 / 2)
    k /= k.sum()
    A = np.asarray(A, float)
    P = np.pad(A, [(r, r) if i == axe else (0, 0) for i in range(A.ndim)], mode="wrap" if boucle else "reflect", **({} if boucle else {"reflect_type": "odd"}))
    return sum(np.take(P, range(i, i + A.shape[axe]), axe) * q for i, q in enumerate(k))


def repere(a, b):
    """Axe d'un membre : direction, avant, cote (angle 0 = devant, positif vers la gauche du personnage si l'axe monte)."""
    d = unit(np.asarray(b, float) - np.asarray(a, float))
    f = np.array((0, -1.0, 0))
    f = unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def enroule(v, D, a, b, TH, T, off=0.0, far=30.0, lisse=1.0, boucle=False):
    """Pose une grille d'angles TH (radians) et de positions T (0 = a, 1 = b) sur la surface D = off, autour de l'axe a-b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    TH, T = np.broadcast_arrays(np.asarray(TH, float), np.asarray(T, float))
    d, f, l = repere(a, b)
    C = a + (b - a) * T[..., None]
    R = f * np.cos(TH)[..., None] + l * np.sin(TH)[..., None]
    K = np.arange(far, 0, -.3)
    q = (C[..., None, :] + R[..., None, :] * K[:, None]).reshape(-1, 3)
    W = v.at(D, q).reshape(*TH.shape, len(K)) - np.broadcast_to(np.asarray(off, float), TH.shape)[..., None]
    i = np.maximum(np.argmax(W < 0, -1), 1)
    A, B_ = np.take_along_axis(W, (i - 1)[..., None], -1)[..., 0], np.take_along_axis(W, i[..., None], -1)[..., 0]
    r = K[i - 1] - .3 * np.clip(A / (A - B_ + 1e-6), 0, 1)
    if lisse:
        r = flou(flou(r, lisse, 0), lisse, 1, boucle)
    return C + R * r[..., None]


# ------------------------------------------------------------------ Coques
def lignes(L, I, n, g, d):
    """Positions 0..1 des lignes de grille pour des longueurs L : anneaux de bord a distance fixe puis pas reguliers.
    Renvoie (len(L), lignes) et le numero d'anneau de chaque ligne et de chaque intervalle."""
    I = np.asarray(I, float)
    q = len(I)
    s = np.minimum(1, .40 * L / max(I[-1], 1e-6))[:, None]
    J = I[None] * s / np.maximum(L, 1e-6)[:, None]
    a = J if g else np.zeros((len(L), 1))
    b = 1 - J[:, ::-1] if d else np.ones((len(L), 1))
    t = np.linspace(0, 1, n + 1)[None, 1:-1]
    m = a[:, -1:] + (b[:, :1] - a[:, -1:]) * t
    U = np.concatenate([a, m, b], 1)
    k = np.concatenate([np.arange(q) if g else [99], np.full(n - 1, 99), np.arange(q)[::-1] if d else [99]]).astype(int)
    e = np.concatenate([np.arange(q - 1) if g else [], np.full(n, 99), np.arange(q - 1)[::-1] if d else []]).astype(int)
    return U, k, e


def coque(G, mat, trim=None, dehors=(0, 0, 0), ep=.9, bord=1.2, rel=.34, arr=.20, bas=-.5, nu=18, nv=12, ferme=False, cotes=(1, 1, 1, 1),
          dos=False, relief=None, fil=None, angle=36, doublure=None, gonfle=0.0, simple=False):
    """Plaque ou etoffe epaisse a partir d'une grille G (rangs, colonnes, 3).
    cotes : lisere sur (rang 0, dernier rang, colonne 0, derniere colonne). fil = (retrait, largeur) : second filet.
    dehors : point dont la surface s'eloigne. relief(u, v) : hauteur en plus au centre. dos : surface arriere (etoffes)."""
    G = np.asarray(G, float)
    if ferme:
        G = np.concatenate([G, G[:, :1]], 1)
    if trim and simple:                                               # petits elements : lisere d'une seule rangee
        I, Hh, Mt = [0, bord], [ep + rel, ep], [1]
    elif trim:
        I, Hh, Mt = [0, arr, bord - arr, bord], [ep + rel - arr, ep + rel, ep + rel, ep], [1, 1, 1]
        if fil:
            g, w = fil
            I += [bord + g, bord + g + .12, bord + g + w - .12, bord + g + w]
            Hh += [ep, ep + .24, ep + .24, ep]
            Mt += [0, 1, 1, 1]
    else:
        I, Hh, Mt = [0, arr], [ep - arr, ep], [0]
    seg_ = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1)          # longueur de chaque rang
    sgv = np.linalg.norm(np.diff(G, axis=0), axis=2).sum(0)
    c0, c1 = (0, 0) if ferme else (cotes[2], cotes[3])
    V0, kr, er = lignes(np.array([sgv.mean()]), I, nv, cotes[0], cotes[1])
    U, kc, ec = lignes(np.interp(V0[0], np.linspace(0, 1, len(seg_)), seg_), I, nu, c0, c1)
    n, m = len(kr), len(kc)
    V = np.zeros((n, m))
    for i_ in range(3):                                               # largeur du lisere mesuree a l'endroit exact
        Lv = np.stack([np.interp(U[i], np.linspace(0, 1, len(sgv)), sgv) for i in range(n)])
        for k in range(m):
            V[:, k] = np.take_along_axis(lignes(Lv[:, k], I, nv, cotes[0], cotes[1])[0], np.arange(n)[:, None], 1)[:, 0]
        break
    P = bil(G, U, V)
    X = P[:, :-1] if ferme else P
    if ferme:
        m -= 1
        kc, U, V = kc[:-1], U[:, :-1], V[:, :-1]
        W = np.concatenate([X[:, -2:], X, X[:, :2]], 1)
        N = np.cross(np.gradient(W, axis=1), np.gradient(W, axis=0))[:, 2:-2]
    else:
        N = np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))
    P = X
    N = unit(N)
    for _ in range(2):                                                # normales calmes : epaisseur reguliere
        M_ = N.copy()
        M_[1:-1] += N[:-2] + N[2:]
        M_[:, 1:-1] += N[:, :-2] + N[:, 2:]
        N = unit(M_)
    D = np.asarray(dehors, float)
    s = np.sign((N * (P - D)).sum()) or 1
    N = N * s
    r = np.minimum(kr[:, None], kc[None])
    h = np.where(r < len(Hh), np.array(Hh + [ep])[np.minimum(r, len(Hh))], ep)
    if relief is not None or gonfle:
        b = np.clip(np.minimum(np.minimum(U, 1 - U) if not ferme else 1, np.minimum(V, 1 - V)) * 2, 0, 1)
        h = h + (r >= len(Hh)) * ((relief(U, V) if relief else 0) + gonfle * np.sin(b * PI / 2))
    haut, dessous = P + N * h[..., None], P + N * bas
    S = [haut.reshape(-1, 3)]
    F, Q = [], []
    J = m if ferme else m - 1
    tour = s > 0
    for i in range(n - 1):
        for k in range(J):
            k1 = (k + 1) % m
            a, b, c, d = i * m + k, i * m + k1, (i + 1) * m + k1, (i + 1) * m + k
            F.append((a, b, c, d) if tour else (d, c, b, a))
            e = min(er[i], ec[k])
            Q.append(Mt[e] if e < len(Mt) else 0)
    o0 = n * m
    if dos:
        S.append(dessous.reshape(-1, 3))
        for i in range(n - 1):
            for k in range(J):
                k1 = (k + 1) % m
                a, b, c, d = [o0 + q for q in (i * m + k, i * m + k1, (i + 1) * m + k1, (i + 1) * m + k)]
                F.append((d, c, b, a) if tour else (a, b, c, d))
                e = min(er[i], ec[k])
                Q.append(1 if e < 3 and trim else (2 if doublure else 0))
        idx = lambda i, k: o0 + i * m + k % m
    else:
        bordure = {}
        L = []

        def idx(i, k):
            k = k % m
            if (i, k) not in bordure:
                bordure[(i, k)] = o0 + len(L)
                L.append(dessous[i, k])
            return bordure[(i, k)]
    cote = []
    for k in range(J):
        cote += [((0, k + 1), (0, k)), ((n - 1, k), (n - 1, k + 1))]
    if not ferme:
        for i in range(n - 1):
            cote += [((i, 0), (i + 1, 0)), ((i + 1, m - 1), (i, m - 1))]
    for (i0, k0), (i1, k1) in cote:
        a, b = i0 * m + k0 % m, i1 * m + k1 % m
        f = (a, b, idx(i1, k1), idx(i0, k0))
        F.append(f if tour else f[::-1])
        Q.append(1 if trim else 0)
    if not dos:
        S.append(np.array(L).reshape(-1, 3))
    S = np.concatenate(S)
    o = mesh("coque", S, F, M[mat])
    o.data.materials.append(M[trim or mat])
    o.data.materials.append(M[doublure or mat])
    o.data.polygons.foreach_set("material_index", Q)
    # Repere de l'etoffe en cm, pour les motifs : le long du bord, distance au dernier rang, distance au rang 0
    lu, lv = float(np.median(seg_)), float(np.median(sgv))
    A = np.stack([U * lu, (1 - V) * lv, V * lv], 2).reshape(-1, 3)
    A = np.concatenate([A, A]) if dos else np.concatenate([A, np.zeros((len(S) - len(A), 3))])
    at = o.data.attributes.new("uvm", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", A.astype(np.float32).ravel())
    return net(o, angle)


def grille(f, n=24, m=40):
    """Grille a partir de f(u, v) -> (x, y, z), u et v tableaux 0..1."""
    v, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
    return np.stack(np.broadcast_arrays(*f(u, v)), 2).astype(float)


def pli(a, p=.72):
    """Profil d'un drape : dos ronds, creux serres. Valeurs -1..1."""
    return np.abs(np.cos(np.asarray(a) / 2)) ** p * 2 - 1


def jupe(prof, plis, prof_pli, mat, trim=None, ouvert=0.0, centre=0.0, squash=.82, y=-1.5, seed=0, ep=.55, bord=1.6, n=18, m=90, doublure=None, fil=None, ourlet=None, wave=.35, tagn="skirt", haut=False, tourne=0.0, nv=14, nu=None):
    """Jupe, robe ou basques : prof = [(rayon, z)], ouvert = largeur de la fente (radians en bas), centre = son angle (0 = devant)."""
    g = np.random.default_rng(seed)
    ph, am = g.uniform(0, TAU, 4), g.uniform(.6, 1, 4)
    R = spline([(q[0], 0, q[1]) for q in prof], n * 2)

    def f(u, v):
        a0 = ouvert / 2 * (.35 + .65 * v) if ouvert else 0
        a = centre + (a0 + (TAU - 2 * a0) * u if ouvert else TAU * u)
        t = np.linspace(0, 1, len(R))
        r, z = np.interp(v, t, R[:, 0]), np.interp(v, t, R[:, 2])
        w = a * plis + .55 * np.sin(a * 2 + ph[0]) * am[0] + .40 * np.sin(a * 3 + ph[1]) * am[1] + tourne * v
        q = pli(w) * (.75 + .25 * np.sin(a * 2.0 + ph[2]))
        k = prof_pli * v ** 1.15
        r = r + q * k
        z = z + (ourlet(a) if ourlet else 0) * v ** 3
        return np.sin(a) * r, y - np.cos(a) * r * squash, z
    G = grille(f, n, m)
    if not ouvert:
        G = G[:, :-1]
    o = coque(G, mat, trim, (0, y, 60), ep, bord, .20, .16, 0, nu or m, nv, not ouvert, (int(haut), 1, int(bool(ouvert)), int(bool(ouvert))), True, fil=fil, doublure=doublure, angle=40)
    zt, zb = prof[0][1], prof[-1][1]
    return tag(o, tagn, lambda P: wave * np.clip((zt - P[:, 2]) / (zt - zb), 0, 1) ** 1.4)


def pan(f, mat, trim=None, n=22, m=13, ep=.45, bord=1.0, dehors=(0, 40, 90), t="skirt", wave=.35, cotes=(0, 1, 1, 1), doublure=None, fil=None, nu=12, nv=18, z=None):
    """Pan de tissu libre defini par f(u, v)."""
    G = grille(f, n, m)
    o = coque(G, mat, trim, dehors, ep, bord, .18, .14, 0, nu, nv, False, cotes, True, doublure=doublure, fil=fil, angle=40)
    if callable(wave):
        return tag(o, t, wave)
    zt, zb = z or (G[..., 2].max(), G[..., 2].min())
    return tag(o, t, lambda P: wave * np.clip((zt - P[:, 2]) / (zt - zb), 0, 1) ** 1.4)


def ruban(pts, w, mat, trim=None, cote=(1, 0, 0), t="cape", wave=.5, ep=.35, bord=.5, n=40, larg=None, vrille=0.0, m=7, dehors=None):
    """Ruban de soie le long d'une courbe ; larg = profil de largeur ; vrille en radians."""
    P = spline(np.asarray(pts, float), n)
    T = unit(np.gradient(P, axis=0))
    S = np.tile(np.asarray(cote, float), (n, 1))
    S = unit(S - T * (S * T).sum(1)[:, None])
    O = np.cross(T, S)
    k = np.linspace(0, 1, n)
    a = vrille * k if np.isscalar(vrille) else np.interp(k, np.linspace(0, 1, len(vrille)), vrille)
    S, O = S * np.cos(a)[:, None] + O * np.sin(a)[:, None], O * np.cos(a)[:, None] - S * np.sin(a)[:, None]
    W = w * (np.interp(k, np.linspace(0, 1, len(larg)), larg) if larg is not None else 1)
    u = np.linspace(-1, 1, m)
    G = P[:, None] + S[:, None] * (np.broadcast_to(W, (n,))[:, None] * u)[..., None] + O[:, None] * (np.broadcast_to(W, (n,))[:, None] * .16 * (1 - u ** 2))[..., None]
    o = coque(G, mat, trim, P.mean(0) - O.mean(0) * 40 if dehors is None else dehors, ep, bord, .12, .10, 0, 6, n - 6, False, (0, 1, 1, 1), True, angle=40)
    z = P[:, 2]
    if callable(wave):
        return tag(o, t, wave)
    return tag(o, t, lambda Q: wave * np.clip((z.max() - Q[:, 2]) / (z.max() - z.min() + 1e-6), 0, 1) ** 1.3)


# ------------------------------------------------------------------ Lames, pointes et fleurs
def lame(prof, mat, ep=1.4, biseau=.45, plat=.35, courbe=None, n=None, axe="z"):
    """Lame a biseaux : prof = [(z, bord avant, bord arriere)] ; epaisseur ep, aretes vives. courbe(z) decale en Y."""
    prof = np.asarray(prof, float)
    if n:
        prof = np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(prof)), prof[:, k]) for k in range(3)], 1) if len(prof) > n else spline(prof, n)
    V, F = [], []
    for z, a, b in prof:
        w = a - b
        c = courbe(z) if courbe else 0
        e = ep * min(1, w / (ep * 2.2))
        q = [(0, a), (e * plat * 1.0, a - w * biseau * .55), (e, a - w * biseau), (e, b + w * biseau * .6), (0, b), (-e, b + w * biseau * .6), (-e, a - w * biseau), (-e * plat * 1.0, a - w * biseau * .55)]
        V += [(x, y + c, z) for x, y in q]
    m = 8
    for i in range(len(prof) - 1):
        F += [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for k in range(m)]
    F += [tuple(range(m))[::-1], tuple(range(len(V) - m, len(V)))]
    o = mesh("lame", V, F, M[mat])
    bpy_normales(o)
    return net(o, 14)


def bpy_normales(o):
    """Oriente les faces vers l'exterieur."""
    import bmesh
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()


def pointe(pts, r0, r1=.05, mat="gold", n=18, seg=8, plat=None, prof=None, angle=50):
    """Corne, griffe, ramure : section ronde ou aplatie (plat = (axe, facteur)), profil de rayon au choix."""
    P = spline(np.asarray(pts, float), n) if len(pts) > 2 else np.linspace(pts[0], pts[1], n)
    k = np.linspace(0, 1, n)
    R = np.interp(k, np.linspace(0, 1, len(prof)), prof) * r0 if prof is not None else r1 + (r0 - r1) * (1 - k) ** .8
    o = tube(P, np.maximum(R, .03), seg, M[mat])
    if plat:
        ax = unit(plat[0])
        Q = getV(o).astype(float)
        c = np.repeat(P, seg, 0) if len(Q) >= len(P) * seg else None
        if c is not None:
            d = Q[:len(c)] - c
            Q[:len(c)] = c + d - ax * ((d @ ax) * (1 - plat[1]))[:, None]
            setV(o, Q)
    return net(o, angle)


def petale(c, d, haut, L, w, mat, trim=None, courbe=.35, ep=.28, creux=.25, n=12, m=9, bord=.35, t=None, pointu=1.0):
    """Petale, ecaille ou feuille : part de c vers d, se recourbe vers haut."""
    c, d, h = np.asarray(c, float), unit(d), np.asarray(haut, float)
    h = unit(h - d * (h @ d))
    s = np.cross(d, h)

    def f(u, v):
        x = (u * 2 - 1)
        W = w * np.interp(v, [0, .15, .45, .75, .93, 1], [.35, .62, 1, .80, .36, .03 if pointu else .25])
        p = c + d * (L * v)[..., None] + h * (L * courbe * v ** 2 - creux * W * (1 - x ** 2) + creux * w * .5)[..., None] + s * (x * W)[..., None]
        return p[..., 0], p[..., 1], p[..., 2]
    G = grille(f, n, m)
    o = coque(G, mat, trim, c - h * 30, ep, bord, .12, .08, 0, 4, 7, False, (0, 1, 1, 1), True, angle=40, simple=True)
    return tag(o, t) if t else o


def cabochon(c, w, h, mat, serti="gold", normale=(0, -1, 0), d=1.0, n=28, seg=.42):
    """Pierre lisse bombee dans une monture nette."""
    N = unit(normale)
    f = np.array((0, 0, 1.0)) if abs(N[2]) < .9 else np.array((0, -1.0, 0))
    H_ = unit(f - N * (f @ N))
    S = np.cross(H_, N)
    c = np.asarray(c, float)
    V, F = [], []
    m = 7
    for i in range(m):
        q = i / (m - 1) * PI / 2
        for k in range(n):
            a = TAU * k / n
            V.append(c + S * (math.cos(a) * w * math.cos(q)) + H_ * (math.sin(a) * h * math.cos(q)) + N * (d * math.sin(q)))
    F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)]
    o = [net(mesh("cabochon", V, F, M[mat]), 0)]
    bpy_normales(o[0])
    if serti:
        V, F = [], []
        pr = [(1.0, -.3), (1.0 + seg / w, .05), (1.0 + seg / w, .42), (1.0 + seg * .45 / w, .55), (.96, .36)]
        for k in range(n):
            a = TAU * k / n
            for q, z in pr:
                e = (q - 1) * w
                V.append(c + S * (math.cos(a) * (w + e)) + H_ * (math.sin(a) * (h + e)) + N * z)
        p = len(pr)
        F = [(k * p + i, ((k + 1) % n) * p + i, ((k + 1) % n) * p + i + 1, k * p + i + 1) for k in range(n) for i in range(p - 1)]
        s = mesh("serti", V, F, M[serti])
        bpy_normales(s)
        Q = getN(s)
        if (Q * (getV(s) - c)).sum() < 0:
            s.data.flip_normals()
        o.append(net(s, 40))
    return o


def corde(pts, r, mat, tours=None, n=60, brins=2, seg=6, k=.62):
    """Corde torsadee a deux ou trois brins."""
    P = spline(np.asarray(pts, float), n)
    L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    tours = tours or L / (r * 5.5)
    T = unit(np.gradient(P, axis=0))
    u = np.cross(T, (0.13, .31, .94))
    u = unit(u)
    w = np.cross(T, u)
    q = np.linspace(0, tours * TAU, n)
    o = []
    for b in range(brins):
        a = q + b * TAU / brins
        o.append(net(tube(P + u * (np.cos(a) * r * .55)[:, None] + w * (np.sin(a) * r * .55)[:, None], r * k, seg, M[mat]), 0))
    return o


def gland(c, L, mat, perle="gold", r=1.0, d=(0, 0, -1)):
    """Gland de soie : perle, noeud, franges en un seul volume strie."""
    c, d = np.asarray(c, float), unit(d)
    u = unit(np.cross(d, (0.1, 1, 0.2)))
    w = np.cross(d, u)
    n, m = 7, 14
    V = []
    for i, (z, q) in enumerate(((0, .25), (.10, .75), (.16, .55), (.30, .80), (.65, 1.0), (.97, 1.18), (1.0, .9))):
        for k in range(m):
            a = TAU * k / m
            e = q * r * (1 + (.12 if k % 2 else -.10) * (i > 2))
            V.append(c + d * z * L + u * math.cos(a) * e + w * math.sin(a) * e)
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n - 1) for k in range(m)]
    F.append(tuple(range(len(V) - m, len(V))))
    o = mesh("gland", V, F, M[mat])
    bpy_normales(o)
    return [net(o, 45), H.blob(tuple(c - d * r * .7), (r * .85,) * 3, perle, sub=2)]


# ------------------------------------------------------------------ Meches sculptees
def meche3(pts, w, c, bout=None, n=24, larg=(.35, .85, 1.0, .98, .80, .46, .04), ep=.46, axe=None, dehors=None, lueur=0.0, mat="crin", seg=12, ridge=.22, reflet=.55, racine=.55, vrille=0.0):
    """Grosse meche taillee : dos rond, une arete vive decalee, pointe effilee, degrade racine -> pointe, reflet en bande."""
    P = spline(np.asarray(pts, float), n)
    t = np.linspace(0, 1, n)
    T = unit(np.gradient(P, axis=0))
    if dehors is not None:
        O = np.tile(np.asarray(dehors, float), (n, 1))
    else:
        a0 = np.asarray(axe if axe is not None else (0, -1, 168), float)
        O = P - np.stack([np.full(n, a0[0]), np.full(n, a0[1]), np.minimum(P[:, 2], a0[2])], 1)
    O = unit(O - T * (O * T).sum(1)[:, None])
    O = unit(flou(O, 1.5, 0))
    S = np.cross(T, O)
    if vrille:
        a = vrille * t
        S, O = S * np.cos(a)[:, None] + O * np.sin(a)[:, None], O * np.cos(a)[:, None] - S * np.sin(a)[:, None]
    W = np.interp(t, np.linspace(0, 1, len(larg)), larg)
    W = flou(W, 1.0, 0) * w
    W[-1] = .03
    x = np.array([-1, -.80, -.45, -.10, .22, .30, .62, .88, 1, .45, 0, -.45])
    y = np.array([0, .42, .78, .90, 1.0 + ridge, .80, .66, .36, 0, -.35, -.42, -.35])
    m = len(x)
    V = (P[:, None] + S[:, None] * (W[:, None] * x[None])[..., None] + O[:, None] * (W[:, None] * ep * y[None])[..., None]).reshape(-1, 3)
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n - 1) for k in range(m)]
    F.append(tuple(range(m))[::-1])
    o = mesh("meche3", V, F, M[mat])
    a, b, d = V[F[2 * m + 3][0]], V[F[2 * m + 3][1]], V[F[2 * m + 3][3]]
    if np.dot(np.cross(b - a, d - a), O[2]) < 0:
        o.data.flip_normals()
    c = np.asarray(c, float)
    col = np.tile(c, (n, 1))
    if bout is not None:
        col = col + (np.asarray(bout, float) - col) * sstep(.35, 1.0, t)[:, None]
    g = racine + (1 - racine) * sstep(0, .28, t)
    val = np.array([.62, .82, .98, 1.12, 1.30, .74, .90, .82, .62, .45, .42, .45])
    C = col[:, None] * g[:, None, None] * val[None, :, None]
    b = reflet * np.exp(-((t - .30) / .11) ** 2)[:, None] * np.array([0, .3, .8, 1, 1, .3, .6, .4, 0, 0, 0, 0])[None]
    C = C + (c.max() * .9 + .06) * b[..., None] * (.55 + .45 * c / (c.max() + 1e-6))
    A = np.repeat((lueur * sstep(.30, .95, t))[:, None], m, 1)
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), A[..., None]], 2).reshape(-1, 4).astype(np.float32))
    return net(o, 46)


def crane_cheveux(v, c, front=6.6, tempe=1.8, nuque=-7.0, ep=.9, raie=0.0, freq=5.0, mat="crin", faces=7000, gonfle=.8, pointe_=1.2, lueur=0.0):
    """Masse des cheveux : epouse le crane, larges stries, naissance nette avec une pointe au front."""
    X, Y, Z = v.X - EYE[0], v.Y - EYE[1], v.Z - EYE[2]
    th = np.degrees(np.arctan2(np.abs(X), -(Y + .5)))
    zl = np.interp(th, [0, 14, 34, 50, 66, 80, 94, 112, 142, 180], [front - pointe_, front, front + .2, front - 1.0, (front + tempe) / 2, tempe, tempe - 1.4, -1.0, (nuque - 1) / 2 - 1, nuque])
    ph = np.arctan2(X - raie, Z + 6)
    s = np.abs(np.sin(ph * freq + .35 * np.sin(Y * .4))) ** .5
    D = smax(getattr(v, "nu", v.D) - (ep + gonfle * sstep(-6, 4, Y) + .55 * s * sstep(0, 2.5, Z - zl)), np.broadcast_to((zl - Z) * .8, v.n).astype(np.float32), .35).astype(np.float32)
    o = v.mesh(D, M[mat], faces, 0, "calotte")
    P = getV(o) - EYE
    s = np.abs(np.sin(np.arctan2(P[:, 0] - raie, P[:, 2] + 6) * freq + .35 * np.sin(P[:, 1] * .4)))
    C = np.asarray(c, float)[None] * (.50 + .75 * s ** .8)[:, None]
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), np.full((len(P), 1), lueur)], 1).astype(np.float32))
    return o


def sur_crane(v, champ, dirs, l0=.2, l1=.8, centre=(0, 1.7, 2.6), n=7):
    """Trajet plaque sur le crane : directions successives depuis le centre de la tete, puis decollement l0 -> l1."""
    c = EYE + np.asarray(centre)
    D = unit(spline(np.asarray(dirs, float), n))
    t_ = np.linspace(20, 2, 120)
    out = []
    for i, d in enumerate(D):
        val = v.at(champ, c + d * t_[:, None])
        k = int(np.argmax(val < 0)) if (val < 0).any() else 119
        out.append(c + d * (t_[k] + l0 + (l1 - l0) * i / (n - 1)))
    return np.array(out)


# ------------------------------------------------------------------ Motifs brodes
def carreau(nom, res=512):
    """Motif repetable, 0..1, trace a la main : vagues, nuages, ecailles, feuilles, losanges."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    A = np.zeros((res, res), np.float32)
    aa = 1.6 / res

    def anneau(cx, cy, r, w, m=None):
        d = np.abs(np.hypot(x - cx, y - cy) - r) - w
        q = np.clip(.5 - d / aa, 0, 1)
        return q if m is None else q * m
    if nom == "vagues":                                                # seigaiha : arcs imbriques
        for j, (cy, dx) in enumerate(((1.0, 0), (.75, .25), (.5, 0), (.25, .25), (0, 0), (-.25, .25))):
            for cx in np.arange(-.5, 1.6, .5) + dx:
                d = np.hypot(x - cx, y - cy)
                dedans = (d < .25) & (y >= cy)
                q = np.zeros_like(A)
                for r in (.235, .165, .095):
                    q = np.maximum(q, anneau(cx, cy, r, .013))
                q = np.maximum(q, np.clip(.5 - (d - .035) / aa, 0, 1))
                A = np.where(dedans, q, A)
    elif nom == "ecailles":
        for cy, dx in ((1.0, 0), (.75, .125), (.5, 0), (.25, .125), (0, 0), (-.25, .125)):
            for cx in np.arange(-.25, 1.3, .25) + dx:
                dedans = (np.abs(x - cx) / .125) ** 2.2 + (np.clip(y - cy, 0, 9) / .30) ** 2.2 < 1
                b = (np.abs(x - cx) / .125) ** 2.2 + (np.clip(y - cy, 0, 9) / .30) ** 2.2
                A = np.where(dedans & (y >= cy), np.clip((b - .74) / .10, 0, 1), A)
    elif nom == "nuages":                                              # volutes de nuages
        for cx, cy, s in ((.25, .30, 1), (.75, .80, -1)):
            for kx in (-1, 0, 1):
                for ky in (-1, 0, 1):
                    X, Y = (x - cx - kx) * s, y - cy - ky
                    for ox, oy, r in ((-.10, 0, .085), (.06, .035, .11), (.19, -.01, .07)):
                        a = np.arctan2(Y - oy, X - ox)
                        d = np.hypot(X - ox, Y - oy)
                        k = r * (1 - .13 * ((a - PI / 2) % TAU))
                        for q in (0, 1):
                            e = np.abs(d - np.maximum(k * (1 - .78 * q * .9), .004)) - .010
                            A = np.maximum(A, np.clip(.5 - e / aa, 0, 1) * (d < r * 1.1))
                    d = np.maximum(np.abs(Y + .085) - .009, np.abs(X - .04) - .26)
                    A = np.maximum(A, np.clip(.5 - d / aa, 0, 1))
    elif nom == "asanoha":                                             # etoile de chanvre
        L = []
        for (a, b) in (((0, 0), (1, 0)), ((0, .5), (1, .5)), ((0, 1), (1, 1)), ((0, 0), (.5, .5)), ((.5, .5), (1, 0)), ((0, 1), (.5, .5)), ((.5, .5), (1, 1)), ((.5, 0), (.5, 1)), ((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, .5), (.5, 1)), ((0, .5), (.5, 0)), ((1, .5), (.5, 1)), ((1, .5), (.5, 0))):
            L.append((a, b))
        for a, b in L:
            a, b = np.array(a), np.array(b)
            t = np.clip(((x - a[0]) * (b - a)[0] + (y - a[1]) * (b - a)[1]) / ((b - a) @ (b - a)), 0, 1)
            d = np.hypot(x - a[0] - t * (b - a)[0], y - a[1] - t * (b - a)[1]) - .012
            A = np.maximum(A, np.clip(.5 - d / aa, 0, 1))
    elif nom == "feuilles":
        for cx, cy, r in ((.25, .25, .6), (.75, .75, -.6), (.75, .25, 2.4), (.25, .75, -2.4)):
            X, Y = (x - cx) * math.cos(r) + (y - cy) * math.sin(r), -(x - cx) * math.sin(r) + (y - cy) * math.cos(r)
            w = .075 * np.clip(1 - (Y / .19) ** 2, 0, 1)
            q = np.clip(.5 - (np.abs(X) - w) / aa, 0, 1) * (np.abs(Y) < .19)
            q = q * (1 - np.clip(.5 - (np.abs(X) - .006) / aa, 0, 1))
            q = q * (1 - .8 * (np.abs(np.sin((Y - np.abs(X)) * 60)) > .93))
            A = np.maximum(A, q)
    img = bpy.data.images.new("motif_" + nom, res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.stack([A, A, A, np.ones_like(A)], 2).astype(np.float32).ravel())
    img.update()
    return img


MOTIFS = {}


def brode(nom, motif, taille, couleur, zone=None, metal=.6, force=.9, fondu=2.0, rug=.42, ton=False):
    """Ajoute a une matiere deja faite un motif dans le repere de l'etoffe. zone = (de, a) en cm depuis le dernier rang ; None = partout."""
    p = PASS[M[nom].name]
    k = object.__new__(Nodes)
    k.m, k.t = M[nom], p["tree"]
    if motif not in MOTIFS:
        MOTIFS[motif] = carreau(motif)
    at = k.n("Attribute", attribute_name="uvm")
    mp = k.n("Mapping")
    k.l(at.outputs["Vector"], mp.inputs[0])
    mp.inputs["Scale"].default_value = (1 / taille, 1 / taille, 0)
    im = k.n("TexImage", image=MOTIFS[motif])
    k.l(mp.outputs[0], im.inputs[0])
    sp = k.n("SeparateXYZ")
    k.l(at.outputs["Vector"], sp.inputs[0])
    m = k.math("MULTIPLY", im.outputs[0], force)
    m = k.math("MULTIPLY", m, k.ramp(sp.outputs[0], .001, .01))                       # rien hors des coques
    if zone:
        m = k.math("MULTIPLY", m, k.math("MULTIPLY", k.ramp(sp.outputs[1], zone[0], zone[0] + .2), k.ramp(sp.outputs[1], zone[1], zone[1] - fondu)))
    p["C"] = k.mix(m, p["C"], k.mix(1.0, p["C"], couleur, "MULTIPLY") if ton else couleur)
    s = k.n("SeparateColor")
    k.l(p["M"], s.inputs[0])
    c = k.n("CombineColor")
    k.l(s.outputs[0], c.inputs[0])
    k.val(c.inputs[1], k.math("ADD", s.outputs[1], k.math("MULTIPLY", m, k.math("SUBTRACT", rug, s.outputs[1]))))
    k.val(c.inputs[2], k.math("MAXIMUM", s.outputs[2], k.math("MULTIPLY", m, metal)))
    p["M"] = c.outputs[0]


# ------------------------------------------------------------------ Matieres communes
def mats3(**extra):
    """Matieres propres : la forme et les motifs portent le detail, pas l'usure."""
    mats()
    N = dict(genre=None)
    mk("gold", (.480, .270, .075), .30, 1.0, lo=.42, hi=1.75, edge=1.9, cool=.15, ao=5, scale=.05, bump=.05, bump_scale=.5, cavity=.85, **N)
    mk("dgold", (.210, .110, .040), .38, 1.0, lo=.40, hi=1.9, edge=1.7, cool=.15, ao=5, scale=.05, bump=.05, cavity=.9, **N)
    mk("silver", (.430, .465, .560), .26, 1.0, lo=.45, hi=1.7, edge=1.9, cool=.1, ao=5, scale=.05, bump=.05, cavity=.85, **N)
    mk("acier", (.235, .255, .315), .28, .95, lo=.45, hi=1.9, edge=2.1, scale=.04, ao=5, bump=.05, cavity=.85, **N)
    mk("noir", (.022, .022, .032), .34, .35, lo=.5, hi=2.4, edge=2.0, scale=.05, ao=6, bump=.04, cavity=.9, **N)
    mk("cuir", (.060, .036, .030), .56, lo=.5, hi=2.0, edge=1.5, scale=.07, ao=6, bump=.12, bump_scale=1.2, cavity=.9, **N)
    mk("sombre", (.016, .015, .022), .75, lo=.6, hi=2.0, edge=1.0, scale=.06, ao=7, bump=.06, cavity=.9, **N)
    mk("bois", (.085, .040, .026), .42, lo=.5, hi=2.0, streak=(1, 1, .12), edge=1.5, scale=.12, ao=5, bump=.08, cavity=.9, **N)
    mk("corde", (.420, .330, .200), .85, lo=.6, hi=1.4, edge=1.0, scale=.2, ao=3, bump=.1, cavity=1.0, **N)
    mk("nacre", (.620, .600, .560), .32, .1, lo=.72, hi=1.25, edge=1.0, scale=.08, ao=5, bump=.03, cavity=.75, **N)
    M["crin"] = crin()
    M["crin_l"] = crin("crin_l", True)
    for k, (c, kw) in extra.items():
        kw = dict(kw)
        if kw.pop("soie", 0):                                          # etoffe : degrade calme, aucun accroc
            kw = {"rough": .62, "streak": (1, 1, .3), "edge": .9, "bump": .04, "lo": .52, "hi": 1.65, "scale": .05, "ao": 8, "cavity": .9, "doux": .35, "genre": None, **kw}
        if kw.pop("laque", 0):                                         # laque : sombre, brillante, aretes claires
            kw = {"rough": .24, "metal": .30, "edge": 2.0, "bump": .03, "lo": .55, "hi": 1.8, "scale": .04, "ao": 5, "cavity": .9, "genre": None, **kw}
        if kw.pop("glow", 0):
            kw = {"rough": .3, "emis": 1, "edge": .5, "cavity": .10, "ao": 3, "cool": 0, "lo": .85, "hi": 1.35, "genre": None, **kw}
        kw.setdefault("genre", None)
        mk(k, c, **kw)


# ------------------------------------------------------------------ Assemblage
def assemble3(o, i, res, tete, leger=.6, cible=230000):
    """Fusion, depliage (tete agrandie), cuisson, export. Les coques gardent leur grille."""
    for q in o + tete:
        if "skin" not in q.data.color_attributes:
            tag(q, "auto")
        for k in [a.name for a in q.data.color_attributes if a.name not in ("skin", "tint", "peint")]:
            q.data.color_attributes.remove(q.data.color_attributes[k])
    for q in o + tete:
        if len(q.data.polygons) > 500 and not q.get("net"):
            apply_mod(q, "DECIMATE", ratio=.75 if q in tete else leger)
    n = sum(len(p.vertices) - 2 for q in o + tete for p in q.data.polygons)
    log("triangles", n)
    n0 = sum(len(q.data.vertices) for q in tete)
    b = join(tete + [q for q in o if q not in tete], "SK_H%d" % i)
    P = getV(b).copy()
    big = P.copy()
    big[:n0] = EYE + (P[:n0] - EYE) * 2.3
    setV(b, big)
    unwrap(b, 66, .0015)
    setV(b, P)
    log("depliage", len(P))
    peintre.GR.update(degats=.0, vif=.95)
    bake(b, "H%d" % i, res, 16, 1.7, (0, -1, 0), (0, 125, .62))
    export(b, "SK_H%d" % i, get_col(b, "skin"))
    return b
