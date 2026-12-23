"""Accessoires de sorts des champions 30 a 89 (SM_P_...).  Avant = +X, gauche = +Y ; objets poses a z=0, objets lances ou flottants centres sur l'origine.

Croquis : pool.ps1 -Max 1 'accessoires60:k_bombe'   -> apercu a plat (quelques secondes)
Complet : pool.ps1 -Max 1 'accessoires60:bombe'     -> SM_P_Bombe.mesh, T_P_Bombe_*.png, apercus
Tout sort dans un dossier d'essai (MOBA_TMP) ; la livraison dans Saved/Art se fait a part, piece par piece, une fois l'image controlee : 'accessoires60:livre'.
"""
import os
import shutil
import sys
import tempfile

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import accessoires as AC
import blib
import compagnons as CO
from accessoires import *

ART = blib.OUT                                                  # Saved/Art
TMP = os.environ.get("MOBA_TMP") or os.path.join(tempfile.gettempdir(), "accessoires60")
ESSAI = os.path.join(TMP, "sortie")
os.makedirs(os.path.join(ESSAI, "preview"), exist_ok=True)
blib.OUT = ESSAI
blib.PREVIEW = CO.PREVIEW = os.path.join(ESSAI, "preview")
A3 = lambda *a: np.array(a, float)
VUES_L = (("trois quarts", -38, 26), ("jeu", -62, 56), ("cote", -90, 6), ("jeu dos", 140, 56))         # objet lance
VUES_S = (("trois quarts", -38, 26), ("jeu", -62, 56), ("face", 0, 8), ("jeu dos", 140, 56))           # objet pose


# ------------------------------------------------------------------ Outils
def calme(C, k=1.5):
    """Les teintes claires sortaient brulees une fois cuites : on les abaisse en gardant leur couleur, les sombres ne bougent pas."""
    C = np.asarray(C, float)
    return C / (1 + k * (C[..., :3] @ np.array((.30, .59, .11))))[..., None]


_mk, _lueur = mk, lueur


def mk(nom, c, rough=.7, metal=0.0, **kw):
    if metal > .5:                                               # un acier trop poli prenait la couleur du decor et disparaissait
        rough, metal = max(rough, .38), min(metal, .80)
    return _mk(nom, tuple(float(x) for x in calme(c, .30 if metal > .5 else 1.1)), rough, metal, **kw)


def lueur(nom, c, force=1.0, **kw):
    return _lueur(nom, tuple(float(x) for x in calme(c, .45)), force * .75, **kw)

def _sens(P):
    """Volume signe d'un profil tourne : negatif quand il est decrit du haut vers le bas (faces retournees)."""
    P = np.asarray(P, float)
    r, z = np.r_[0, P[:, 0], 0], np.r_[P[0, 1], P[:, 1], P[-1, 1]]
    return float(((r[1:] ** 2 + r[1:] * r[:-1] + r[:-1] ** 2) * np.diff(z)).sum())


_lathe, _tour = lathe, tour


def tour(P, seg, mat, r=(0, 0, 0), c=(0, 0, 0), angle=30, s=1.0, cap=True, dedans=False):
    """Piece tournee, faces toujours dehors ; dedans : on la regarde de l'interieur."""
    if (_sens(P) < 0) != dedans:
        P = list(P)[::-1]
    return _tour(P, seg, mat, r, c, angle, s, cap)


AC.tour = tour


def cercl(R, w, e, mat, seg=16, c=(0, 0, 0), r=(0, 0, 0)):
    """Cercle de metal economique : trois bandes, rien au dos."""
    return tour([(R - e, -w), (R, -w * .62), (R, w * .62), (R - e, w)], seg, mat, r, c, 24, cap=False)


def losange(C, W, E, mat, u=(0, 1, 0), col=None, angle=12, creux=0.0):
    """Lame a section en losange le long de C : demi-largeurs W dans le sens u, demi-epaisseurs E. col(t, bord) -> couleur (et lueur)."""
    C = np.asarray(C, float)
    n = len(C)
    t = np.linspace(0, 1, n)
    W, E = (np.interp(t, np.linspace(0, 1, len(np.atleast_1d(q))), np.atleast_1d(q)) for q in (W, E))
    T = unit(np.gradient(C, axis=0))
    U = np.broadcast_to(np.asarray(u, float), (n, 3))
    U = unit(U - T * (U * T).sum(1)[:, None])
    N = np.cross(T, U)
    V, K = [], []
    for i in range(n):
        w, e = max(W[i], .04), max(E[i], .04)
        V += [C[i] - U[i] * w - N[i] * w * creux, C[i] + N[i] * e, C[i] + U[i] * w - N[i] * w * creux, C[i] - N[i] * e]
        K += [(t[i], 1), (t[i], 0), (t[i], 1), (t[i], 0)]
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(n - 1) for k in range(4)] + [(3, 2, 1, 0), tuple(4 * n - 4 + k for k in range(4))]
    o = mesh("losange", V, F, M[mat])
    bpy_normales(o)
    if col is not None:
        c = np.array([np.r_[col(*k), 0.0][:4] if callable(col) else np.r_[col, 0.0][:4] for k in K], np.float32)
        set_col(o, "peint", np.clip(c, 0, 1))
    return net(o, angle)


def drap(G, ep, mat, f=None, alpha=0.0, angle=20):
    """Nappe a deux faces : grille (n, m, 3) et epaisseur."""
    G = np.asarray(G, float)
    n, m = G.shape[:2]
    N = unit(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)))
    e = np.broadcast_to(np.asarray(ep, float), (n, m))[..., None]
    V = np.concatenate([(G + N * e / 2).reshape(-1, 3), (G - N * e / 2).reshape(-1, 3)])
    q, k = n * m, lambda i, j_: i * m + j_
    F = [(k(i, j_), k(i, j_ + 1), k(i + 1, j_ + 1), k(i + 1, j_)) for i in range(n - 1) for j_ in range(m - 1)]
    F += [tuple(x + q for x in f_[::-1]) for f_ in F]
    B = [k(0, j_) for j_ in range(m)] + [k(i, m - 1) for i in range(1, n)] + [k(n - 1, j_) for j_ in range(m - 2, -1, -1)] + [k(i, 0) for i in range(n - 2, 0, -1)]
    F += [(B[(i + 1) % len(B)], B[i], B[i] + q, B[(i + 1) % len(B)] + q) for i in range(len(B))]
    o = mesh("drap", V, F, M[mat])
    bpy_normales(o)
    if f is not None:
        teint(o, f, alpha)
    return net(o, angle)


def touche_(o, p, d):
    """Rayon depuis p vers d : point touche sur la piece et sa normale (sinon le sommet le plus proche)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    B = BVHTree.FromPolygons([tuple(v) for v in getV(o)], [tuple(q.vertices) for q in o.data.polygons])
    h = B.ray_cast(Vector([float(x) for x in p]), Vector([float(x) for x in unit(d)]))
    if h[0] is None:
        return dessus(o, p)
    n = np.array(h[1])
    return np.array(h[0]), n if n @ unit(d) < 0 else -n


def fin60(o, nom, cible, vues=VUES_L, sol=False, res=1024, **kw):
    for q in o:
        if q.data.materials[0].name.startswith("peint") and "peint" in q.data.color_attributes:
            C = get_col(q, "peint").astype(float)
            n = q.data.materials[0].name
            set_col(q, "peint", np.concatenate([calme(C[:, :3], .6 if "neige" in n else .8 if "esprit" in n else 1.5), C[:, 3:] * (.9 if "esprit" in n else .5)], 1).astype(np.float32))
    P = np.concatenate([getV(q) for q in o])
    print("RAYON", nom, round(float(np.linalg.norm(P.max(0) - P.min(0)) / 2), 1), "L l h", *[round(float(x)) for x in P.max(0) - P.min(0)], flush=True)
    if tris(o) > cible:
        print("BUDGET", nom, tris(o), ">", cible, flush=True)
    bpy.context.scene.display.shading.show_backface_culling = True        # une face retournee se voit tout de suite
    finir(o, "SM_P_" + nom, cible, res, pied=True if sol else None, vues=vues, **kw)

def debut(degats=.6):
    reset()
    commun()
    PS.GR["degats"] = degats


def vers(o, n, c=(0, 0, 0), spin=0.0):
    """Piece batie sur l'axe z : z part vers n, pose en c."""
    n = unit(n)
    u = unit(np.cross((0, 0, 1.0) if abs(n[2]) < .95 else (1.0, 0, 0), n))
    B = np.stack([u, np.cross(n, u), n], 1)
    L = o if isinstance(o, (list, tuple)) else [o]
    for q in L:
        V = getV(q)
        if spin:
            V = V @ rot(0, 0, spin).T
        setV(q, V @ B.T + np.asarray(c, float))
    return o


def boule(c, r, mat, sub=2, angle=0):
    return net(H.blob(tuple(float(x) for x in c), (r,) * 3 if np.isscalar(r) else tuple(r), mat, sub=sub), angle)


def cercle(a):
    return np.stack([np.cos(a), np.sin(a), 0 * a], 1)


def polaire(a, r=1.0, z=0.0):
    return A3(math.cos(a) * r, math.sin(a) * r, z)


class Tas:
    """Beaucoup de petits volumes a facettes dans un seul maillage, chacun de sa couleur."""

    def __init__(s):
        s.V, s.F, s.C, s.n = [], [], [], 0

    def ajoute(s, V, F, C, a=0.0):
        V = np.asarray(V, float)
        C = np.broadcast_to(np.asarray(C, float), (len(V), 3))
        a = np.broadcast_to(np.asarray(a, float), (len(V),))
        s.V.append(V)
        s.F += [tuple(int(i) + s.n for i in f) for f in F]
        s.C.append(np.concatenate([C, a[:, None]], 1))
        s.n += len(V)
        return s

    def pave(s, c, d, col, b=1.4, seed=0, r=(0, 0, 0), jeu=.0, a=0.0, coins=0.0):
        """Bloc aux aretes abattues : centre c, demi-cotes d ; coins : part des angles casses."""
        g = np.random.default_rng(seed)
        d = np.asarray(d, float)
        V, K = [], {}
        for i, q in enumerate([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]):
            q = np.array(q, float)
            e = b * g.uniform(.7, 1.3) * (g.uniform(2.2, 4.2) if g.random() < coins else 1)
            j_ = g.normal(size=3) * jeu
            for ax in range(3):
                K[i, ax] = len(V)
                p = q * d - q * e * (np.arange(3) != ax)
                V.append(p + j_)
        F = []
        I = lambda x, y, z: (x > 0) * 4 + (y > 0) * 2 + (z > 0)
        for ax in range(3):
            u, w = (ax + 1) % 3, (ax + 2) % 3
            for sg in (-1, 1):
                f = []
                for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    t = [0, 0, 0]
                    t[ax], t[u], t[w] = sg, p, q
                    f.append(K[I(*t), ax])
                F.append(f if sg > 0 else f[::-1])
        for ax in range(3):                                      # chants le long de l'axe ax
            u, w = (ax + 1) % 3, (ax + 2) % 3
            for p in (-1, 1):
                for q in (-1, 1):
                    t0, t1 = [0, 0, 0], [0, 0, 0]
                    t0[ax], t1[ax] = -1, 1
                    for t in (t0, t1):
                        t[u], t[w] = p, q
                    f = [K[I(*t0), u], K[I(*t1), u], K[I(*t1), w], K[I(*t0), w]]
                    F.append(f if p * q < 0 else f[::-1])
        for i, q in enumerate([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]):
            f = [K[i, 0], K[i, 1], K[i, 2]]
            F.append(f if q[0] * q[1] * q[2] > 0 else f[::-1])
        V = np.asarray(V) @ rot(*r).T + np.asarray(c, float)
        return s.ajoute(V, F, col, a)

    def cristal(s, c, h, r, col, seed=0, r_=(0, 0, 0), n=6, bout="pointe", plat=1.0, a=0.0, pied=.8):
        """Cristal taille : fut a pans irreguliers, pointe ou biseau. col(k, z) -> couleur, k = hauteur 0..1."""
        g = np.random.default_rng(seed)
        A = np.arange(n) * TAU / n + g.uniform(-.22, .22, n)
        q = g.uniform(.82, 1.14, n)
        dz = (np.cos(A + g.uniform(0, TAU)) * r * (1.1 if bout == "biseau" else .55))
        niv = [(0, pied, 0), (.42, 1.0, .15), (.74 if bout == "pointe" else .82, .90, 1.0)]
        V = []
        for z, k, e in niv:
            V += [(math.cos(A[i]) * r * q[i] * k, math.sin(A[i]) * r * q[i] * k * plat, z * h + e * dz[i]) for i in range(n)]
        if bout == "pointe":
            V.append((g.normal() * r * .15, g.normal() * r * .15 * plat, h))
            F = [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
        else:
            V += [(math.cos(A[i]) * r * q[i] * .58, math.sin(A[i]) * r * q[i] * .58 * plat, .90 * h + dz[i] * .75) for i in range(n)]
            F = [(2 * n + i, 2 * n + (i + 1) % n, 3 * n + (i + 1) % n, 3 * n + i) for i in range(n)] + [tuple(range(3 * n, 4 * n))]
        for j_ in range(2):
            F += [(j_ * n + i, j_ * n + (i + 1) % n, (j_ + 1) * n + (i + 1) % n, (j_ + 1) * n + i) for i in range(n)]
        V = np.asarray(V, float)
        k = np.clip(V[:, 2] / h, 0, 1)
        C = np.stack([np.asarray(col(x), float) for x in k]) * g.uniform(.86, 1.12)
        return s.ajoute(V @ rot(*r_).T + np.asarray(c, float), F, np.clip(C, 0, 1), a(k) if callable(a) else a)

    def fin(s, mat, angle=10, nom="tas"):
        o = mesh(nom, np.concatenate(s.V), s.F, M[mat])
        bpy_normales(o)
        set_col(o, "peint", np.concatenate(s.C).astype(np.float32))
        return fige(net(o, angle))


def roue(R, n, e, mat, c=(0, 0, 0), axe=(0, 0, 1), dent=.16, moyeu="laiton", spin=0.0):
    """Roue dentee pleine avec son moyeu."""
    P = []
    for i in range(n):
        a = i * TAU / n
        for q, k in ((-.32, 1 - dent), (-.20, 1.0), (.20, 1.0), (.32, 1 - dent)):
            b = a + q * TAU / n
            P.append((math.cos(b) * R * k, math.sin(b) * R * k))
    L = [plaque(P, e, mat, b=.04)]
    L.append(tour([(R * .62, -e * 1.3), (R * .62, e * 1.3), (R * .50, e * 1.3), (R * .44, e * .6), (.01, e * .6)], 10, "sombre", angle=20))
    L.append(tour([(R * .24, -e * 1.8), (R * .24, e * 1.8), (R * .14, e * 2.3), (.01, e * 2.3)], 8, moyeu, angle=20))
    for i in range(4):
        q = plaque([(-R * .07, 0), (R * .07, 0), (R * .05, R * .56), (-R * .05, R * .56)], e * 1.05, mat, b=.1)
        L.append(place(q, r=(0, 0, 90 * i + 20)))
    return vers(L, axe, c, spin)


def flamme(c, h, r, mat="feu", mat2="feu2", d=(0, 0, 1), seed=1, n=5):
    """Flamme taillee : langues torses autour d'un coeur clair."""
    g = np.random.default_rng(seed)
    d = unit(d)
    u = unit(np.cross(d, (.31, .22, .92) if abs(d[2]) < .9 else (1, .2, 0)))
    w = np.cross(d, u)
    c = np.asarray(c, float)
    L = [net(tube(spline([c - d * r * .4, c + d * h * .25, c + d * h * .55 + u * r * .2, c + d * h * .86], 6), [r * .45, r * .62, r * .46, r * .30, r * .16, .04], 5, M[mat2]), 0)]
    for i in range(n):
        a = i * TAU / n + g.uniform(-.3, .3)
        e = u * math.cos(a) + w * math.sin(a)
        t = -u * math.sin(a) + w * math.cos(a)
        k = g.uniform(.62, 1.05)
        L.append(net(tube(spline([c + e * r * .35 - d * r * .3, c + e * r * .95 + d * h * .20, c + e * r * .75 + t * r * .5 + d * h * .5 * k, c + e * r * .25 + t * r * .7 + d * h * k], 6), [r * .28, r * .40, r * .34, r * .24, r * .12, .04], 4, M[mat]), 0))
    return L


def ruban60(pts, w, mat, seed=1, cote=(0, 1, 0), n=10, bout=.35):
    return haillon(pts, w, mat, seed, n, cote, bout)


def feux():
    lueur("feu", (1.0, .30, .035), .95)
    lueur("feu2", (1.0, .74, .26), 1.0)


# ================================================================== 30 Tibalt : bombe a retardement
def bombe():
    debut(.7)
    lueur("cadran", (.90, .26, .42), .30, lo=.80, hi=1.25)
    mk("prune", (.130, .018, .072), .45, .1, lo=.45, hi=2.0, edge=1.8, ao=6, genre="cuir")
    mk("aiguille", (.040, .022, .040), .35, .5, lo=.6, hi=2.2, edge=1.6, ao=3, genre=None)
    o = [tour([(.01, -21), (8, -20), (14.8, -15.5), (19.0, -8.5), (20.4, -2), (20.4, 4), (19.0, 9.5), (16.0, 13)], 12, "laiton", angle=14, cap=False)]
    o.append(tour([(20, -4.2), (22.9, -2.6), (22.9, 2.6), (20, 4.2)], 16, "prune", cap=False))
    for z in (-4.6, 4.6):
        o.append(cercl(23.0, 1.0, 2.8, "or_p", 16, (0, 0, z)))
    a = np.arange(8) * TAU / 8 + .13
    o.append(rivets_(cercle(a) * 22.7, cercle(a), 1.5, "or_p", 4))
    o.append(tour([(17.6, 11.5), (19.4, 13.6), (17.6, 15.8), (15.4, 15.6), (15.2, 13.6)], 18, "or_p", angle=24, cap=False))
    o.append(tour([(16, 13.4), (.01, 14.2)], 18, "cadran", cap=False))
    for i in range(12):
        b = i * TAU / 12
        g_ = i % 3 == 0
        q = plaque([(-.6 - .6 * g_, -2.0 - g_), (.6 + .6 * g_, -2.0 - g_), (.8 + .5 * g_, 1.7), (-.8 - .5 * g_, 1.7)], .5, "aiguille")
        o.append(place(q, polaire(b, 12.4 - .5 * g_, 14.4), (0, 0, math.degrees(b) - 90)))
    for ang, l, w in ((28, 25.5, 1.1), (-88, 11.5, 1.4)):
        q = plaque([(-w * 1.3, -4.5), (w * 1.3, -4.5), (w * .8, l * .55), (w * 3.1, l * .66), (0, l), (-w * 3.1, l * .66), (-w * .8, l * .55)], .65, "aiguille" if l < 20 else "acier")
        o.append(place(q, (0, 0, 15.6 + (l < 20) * .8), (0, 0, ang)))
    o.append(tour([(2.2, 15), (2.2, 17.4), (1.0, 18.6), (.01, 18.6)], 7, "or_p", angle=20))
    for s in (1, -1):                                            # deux timbres et leur marteau
        n = unit((-.62, s * .62, .62))
        c = A3(-12.5, s * 13.2, 17.5)
        o += vers([tour([(8.2, 0), (8.6, .7), (7.6, 3.6), (4.8, 6.2), (.01, 7.2)], 10, "or_p", angle=16, cap=False), tour([(8.2, .1), (.01, 2.0)], 10, "sombre", cap=False, dedans=True), boule((0, 0, 7.8), 1.6, "prune", 1, 20)], n, c)
        o.append(tuyau([A3(-10, s * 10.5, 11.5), c + n * 1.5], 1.2, "sombre", 5))
    o.append(tuyau([(-11, 0, 11), (-15.5, 0, 19), (-14.5, 0, 24.5)], [.9, .8, .8], "acier", 4, 4))
    o.append(tx([(.01, -17.4), (2.7, -17), (3.1, -14.5), (2.7, -12), (.01, -11.6)], 7, "prune", c=(0, 0, 25), angle=20))
    o.append(tx([(4.2, -18), (4.8, -21.5), (2.0, -22.5), (1.7, -29)], 7, "laiton", angle=20))      # remontoir en ailes de papillon
    for s in (1, -1):
        o.append(place(plaque([(0, 0), (2.5, 4.5), (1.2, 9.8), (-3.6, 11.6), (-7.2, 8.0), (-5.6, 3.0), (-2.6, 0)], 1.0, "or_p", b=.2), (-27.5, 0, 0), (90 if s > 0 else -90, 0, 0)))
    o.append(boule((-28.5, 0, 0), 2.4, "equipe_l", 1))
    for s in (1, -1):                                            # rouages a nu
        n = (.50, s * .80, -.42)
        o.append(vers(tour([(9.0, -.5), (9.2, 1.2), (7.6, 1.4), (7.4, -.2), (.01, -.2)], 10, "sombre", angle=20, cap=False), n, A3(9.2, s * 14.6, -8.0)))
        P = [polaire(i * TAU / 16 + .1, 6.8 if i % 4 < 2 else 5.2)[:2] for i in range(16)]
        o += vers([plaque(P, .9, "cuivre", b=.04), tour([(2.6, 0), (2.4, 1.7), (.01, 2.3)], 6, "laiton", angle=20, cap=False)], n, A3(9.9, s * 15.6, -8.5))
    o.append(tuyau([(20, 4, -10), (24, 2, -4), (22.5, 0, 6), (17.5, 1, 14)], 1.0, "filrouge", 4, 6))
    o.append(tuyau([(19, -5, -12), (25.5, -4, -5), (23, -3.5, 6), (17.3, -3, 14)], 1.0, "cuivre", 4, 6))
    for i in range(4):                                           # quatre griffes qui s'accrochent a la victime
        e = polaire(i * TAU / 4 + TAU / 8)
        o.append(net(pointe([e * 20.5 + (0, 0, -5), e * 25.5 + (0, 0, -13), e * 22.5 + (0, 0, -23), e * 12.5 + (0, 0, -31)], 2.8, .12, "acier", 6, 4), 20))
        o.append(boule(e * 22.0 + (0, 0, -6.0), 3.2, "laiton", 1, 18))
    tourne(o, r=(0, 20, 0))
    fin60(o, "Bombe", 2500)


# ================================================================== 35 Perle : bulle d'eau, perle dans sa conque
CORAIL, CORAIL2, TURQ, TURQ2, ECUME = A3(.80, .13, .15), A3(.95, .46, .42), A3(.010, .260, .300), A3(.060, .560, .560), A3(.72, .92, .88)


def vague_(P, r, seed=1, n=9, plat=.45, bout=ECUME, c0=TURQ, c1=TURQ2, centre=(0, 0, 0), seg=6, lu=.0):
    """Langue d'eau : tube aplati contre une sphere, bleu profond a la racine, ecume au bout."""
    P = spline(np.asarray(P, float), n)
    t = np.linspace(0, 1, n)
    R = np.interp(t, [0, .18, .5, .8, 1], [.35, .95, 1.0, .62, .04]) * r
    q = tube(P, R, seg, M["peint_eau"])
    V = getV(q).astype(float)
    k = ((V[:, None] - P[None]) ** 2).sum(2).argmin(1)
    N = unit(P[k] - np.asarray(centre, float))
    d = V - P[k]
    V = V - N * ((d * N).sum(1) * (1 - plat))[:, None]
    setV(q, V)
    x = t[k]
    C = mel(mel(c0, c1, sstep(0, .55, x)), bout, sstep(.62, .92, x) + .35 * sstep(.2, .8, (d * N).sum(1) / r))
    set_col(q, "peint", np.concatenate([C, np.full((len(V), 1), lu)], 1).astype(np.float32))
    return net(q, 34)


def bulleeau():
    debut(.0)
    peinte("peint_eau", .16, lueur_=True, edge=1.5, ao=6, bump=.08, lo=.65, hi=1.3, genre=None)
    peinte("peint_coeur", .10, lueur_=True, edge=.6, ao=6, bump=.05, lo=.7, hi=1.25, genre=None)
    lueur("reflet", (1.0, .92, .86), .85)
    R = 18.5
    q = H.blob((0, 0, 0), (R, R, R), "peint_coeur", sub=3)
    L_ = unit((.40, -.42, .82))
    tors = lambda N: np.sin(2 * np.arctan2(N[:, 1], N[:, 2]) + 4.2 * N[:, 0] + 1.8 * fbm(N * 1.4, 3, 4))      # deux courants enroules autour de l'axe du vol
    V = getV(q).astype(float)
    setV(q, V * (1 + .050 * tors(unit(V)))[:, None])

    def nacre(P, N, r=R):
        s = tors(unit(P - P.mean(0)))
        h = N @ L_
        c = mel(A3(.30, .016, .050), CORAIL, sstep(-.75, .15, h))                # coeur sombre, bords allumes : une bulle, pas une balle
        c = mel(c, CORAIL2, sstep(.15, .75, h + .22 * s))
        c = mel(c, A3(.020, .30, .36), sstep(-.15, -.55, s) * .95)
        c = mel(c, A3(.10, .70, .72), sstep(-.70, -.95, s) * .9)
        c = mel(c, A3(1.0, .74, .52), sstep(.72, .98, s) * .75 * sstep(-.5, .4, h))
        c = mel(c, A3(1.0, .72, .62), sstep(-.60, -.86, h) * .85)
        return mel(c, A3(1.0, .90, .82), sstep(.80, .97, h))
    o = [fige(tailler(teint(q, nacre, lambda P, N: .20 + .34 * sstep(.2, 1, N @ L_) + .25 * sstep(-.55, -.9, N @ L_)), 6.0, .45, 26, 3))]
    for r0, a0, a1, w, d in ((R + .2, 108, 172, 1.5, unit((.30, -.25, .92))), (R + .2, 186, 206, 1.1, unit((.30, -.25, .92)))):      # deux reflets courts en haut
        a = np.radians(np.linspace(a0, a1, 11))
        u = unit(np.cross(d, (0, 0, 1)))
        w_ = np.cross(d, u)
        P = d * r0 * .52 + (u * np.sin(a)[:, None] + w_ * np.cos(a)[:, None]) * r0 * .855
        o.append(net(tube(P, w * np.sin(np.linspace(.06, PI - .06, 11)) ** .7 + .05, 5, M["reflet"]), 0))
    for i in range(5):                                           # traits de courant a bord net, pris sous la peau de la bulle
        P = []
        for x in np.linspace(0, 1, 6):
            th, b = math.radians(118 - 92 * x), i * TAU / 5 + .95 + 1.25 * (.36 + .7 * x)
            P.append((math.cos(th) * (R + .5), math.sin(th) * math.cos(b) * (R + .5), math.sin(th) * math.sin(b) * (R + .5)))
        o.append(vague_(P, (2.3, 1.5, 1.9)[i % 3], 40 + i, 9, .30, *((A3(.98, .80, .66), CORAIL2, A3(1.0, .74, .55)) if i % 2 else (TURQ2, A3(.006, .12, .17), A3(.010, .20, .25))), seg=4, lu=.06))
    g = np.random.default_rng(5)
    for i in range(5):                                           # cinq vagues partent de l'arriere et se referment en griffes d'ecume
        a = i * TAU / 5 + .3
        P = []
        for t in np.linspace(0, 1, 6):
            th = math.radians(166 - 132 * t * (1.0 if i % 2 else .86))
            b = a + 1.25 * t
            k = R + 3.2 + 6.8 * max(0, t - .62) ** 1.0 * 2.2
            P.append((math.cos(th) * k, math.sin(th) * math.cos(b) * k, math.sin(th) * math.sin(b) * k))
        o.append(vague_(P, 7.0 - .8 * (i % 2), i, 10, .42, lu=.10))
        e = unit(P[-1])
        o.append(boule(A3(*P[-1]) + e * 4.5 + (3, 0, 0), g.uniform(1.0, 1.9), "reflet", 1))
        o.append(vague_([A3(*P[3]) * 1.04, A3(*P[4]) * 1.20 + (2, 0, 0), A3(*P[4]) * 1.42 + (6, 0, 0)], 2.6, i + 9, 6, .6, lu=.15))
    for i, (p, l) in enumerate((((-20, 3, 5), 21), ((-19, -6, -3), 17), ((-19, 3, -7), 13))):      # sillage
        p = A3(*p)
        o.append(vague_([p, p + (-l * .4, 2, 1.5), p + (-l * .75, -1, 0), p + (-l, 2.5, 2)], 4.4 - i * .6, 9 + i, 7, .8, lu=.10))
    for p, r in (((-27, -12, 9), 4.6), ((-34, 6, -6), 3.2), ((5, 25, 15), 3.6), ((14, -22, -13), 3.0), ((-8, 14, 26), 2.6)):
        o.append(net(teint(H.blob(p, (r, r, r), "peint_coeur", sub=1), nacre, .3), 0))
        o.append(boule(A3(*p) + unit((.4, -.4, .8)) * r * .82, r * .30, "reflet", 1))
    fin60(o, "BulleEau", 2500)


def perle():
    debut(.25)
    peinte("peint_nacre", .20, .15, lueur_=True, edge=1.0, ao=7, bump=.05, lo=.7, hi=1.2, genre=None)
    peinte("peint_coq", .52, edge=1.7, ao=9, bump=.35, lo=.6, hi=1.25, genre="pierre")
    peinte("peint_eau", .16, lueur_=True, edge=1.5, ao=6, bump=.08, lo=.65, hi=1.3, genre=None)
    nb = 11

    def valve(u, v):                                             # eventail a cotes, charniere en arriere
        a = np.radians(-82 + 164 * u)
        r = (.06 + .94 * v) * (41 - 5.0 * np.abs(u - .5) ** 2 * 4 + 1.9 * np.cos((u * nb) * TAU) * v)
        z = -14 - 6.5 * np.sin(np.clip(v * 1.05, 0, 1) * PI) + 17 * v ** 2.4 + (1.9 * np.cos(u * nb * TAU)) * np.interp(v, [0, .2, 1], [.1, .8, 1.15])
        return r * np.cos(a) - 21, r * np.sin(a) * 1.02, z

    def tein(P, N):
        d = np.hypot(P[:, 0] + 21, P[:, 1])
        s = np.sin(d * .62 + 1.5 * fbm(P / 9, 2, 3))
        c = mel(A3(.92, .66, .50), CORAIL, sstep(4, 25, d))
        c = mel(c, A3(.36, .035, .070), sstep(.3, .9, s) * .55)
        c = mel(c, TURQ2, sstep(33, 39, d) * .85)
        return mel(c, A3(.94, .82, .74), sstep(.15, .7, N[:, 2]) * sstep(30, 8, d) * .55)
    o = [drap(grille(valve, 7, nb * 2 + 1), 1.8, "peint_coq", tein, angle=16)]
    o.append(teint(tx([(.01, -25.5), (4.5, -25), (6.4, -22.5), (5.0, -18), (.01, -16)], 8, "peint_coq", c=(0, 0, -14.5), angle=18), A3(.80, .55, .44)))
    for s in (1, -1):
        o.append(teint(net(pointe([(-22, 0, -14.5), (-21, s * 8, -14.8), (-23, s * 13.5, -13)], 4.4, 1.2, "peint_coq", 6, 6), 20), A3(.72, .20, .20)))
    q = H.blob((0, 0, 0), (14.6, 14.6, 13.6), "peint_nacre", sub=3)      # perle baroque : sillon en spirale, plans doux
    V = getV(q).astype(float)
    ph = np.arctan2(V[:, 1], V[:, 2]) + V[:, 0] * .20
    V *= (1 + .055 * np.cos(ph * 2 + .8) ** 3 + .05 * fbm(V / 11, 2, 6))[:, None]
    setV(q, V)

    def nacre(P, N):
        s = np.sin(ph * 2 + .8 + 1.4 * fbm(P / 10, 2, 3))
        c = mel(A3(.94, .66, .58), A3(.86, .24, .30), sstep(-.1, .9, s) * .85)
        c = mel(c, A3(.16, .70, .70), sstep(.2, 1.0, -s) * sstep(.6, -.6, N[:, 2]))
        c = mel(c, A3(.42, .06, .13), sstep(-.25, -.9, N[:, 2]) * .6)
        return mel(c, A3(1.0, .95, .86), sstep(.62, .95, N @ unit((.3, -.35, .85))))
    q = tailler(teint(q, nacre, lambda P, N: .26 + .28 * sstep(-.2, 1, N[:, 2])), 6.0, .45, 30, 3)
    o.append(fige(place(net(q, 0), (-1.5, 0, 1.5))))
    for i, (P, r) in enumerate((([(-17, 9, -14), (-15, 15, -3), (-8, 14, 9), (-1, 8.5, 15.5)], 2.6), ([(-17, -8, -14), (-17, -13, -2), (-11, -11.5, 9)], 2.3), ([(-19, 1, -13), (-19.5, 2, 1), (-14, 1, 12), (-7, -2, 16.5)], 2.5))):
        o.append(teint(net(pointe(P, r, .7, "peint_coq", 7, 5), 24), lambda A, N: mel(A3(.52, .030, .070), A3(.95, .42, .36), sstep(-10, 14, A[:, 2]))))
        for k, d in ((1, (-4, 5 - i * 5, 5)), (2, (-3, 4 - i * 3, 6))):
            if k < len(P) - 1 or i == 1:
                p = A3(*P[min(k, len(P) - 1)])
                o.append(teint(net(pointe([p, p + A3(*d) * .6, p + A3(*d) * 1.15 + (0, 0, 1)], r * .62, .5, "peint_coq", 4, 4), 24), A3(.90, .33, .30)))
    for i, (p, l) in enumerate((((-24, 8, -10), 17), ((-25, -7, -13), 22), ((-26, 0, -6), 13))):      # gouttes et langues d'eau
        p = A3(*p)
        o.append(vague_([p, p + (-l * .4, 1.5, 3), p + (-l * .75, -1.5, 2), p + (-l, 1, 5)], 3.8 - i * .3, 20 + i, 6, .7, lu=.10))
    for p, r in (((12, 26, 4), 2.4), ((20, -20, 5), 2.0), ((-39, 9, 2), 2.2), ((-45, -5, -4), 1.6)):
        o.append(teint(boule(p, r, "peint_eau", 1, 0), TURQ2, .2))
    fin60(o, "Perle", 2500)


# ================================================================== 36 Grimald : champignon piege
def chapeau_(c, R, h, pench, seed, clair=1.0, lames=12, verrues=12, seg=12):
    """Chapeau de champignon : dessus fendu de braise, verrues d'ivoire, lamelles lumineuses dessous."""
    g = np.random.default_rng(seed)
    q = lathe([(R * .88, -h * .20), (R * .99, -h * .12), (R * 1.0, h * .06), (R * .86, h * .46), (R * .58, h * .80), (R * .28, h * .97), (.01, h)], seg, M["peint_chapeau"], cap=False)
    V = getV(q).astype(float)
    b = np.arctan2(V[:, 1], V[:, 0])
    k = np.clip(np.hypot(V[:, 0], V[:, 1]) / R, 0, 1)
    V[:, :2] *= (1 + (.06 * np.sin(b * 3 + seed) + .05 * np.sin(b * 5 + seed * 2)) * k)[:, None]
    V[:, 2] += R * .08 * np.sin(b * 2 + seed * 1.7) * k ** 2 + fbm(V / (R * .5), 2, seed) * R * .10
    setV(q, V)

    def tein(P, N):
        k = np.clip(np.hypot(P[:, 0], P[:, 1]) / R, 0, 1.05)
        c = mel(A3(1.0, .42, .050), A3(.58, .100, .012), sstep(.20, .90, k))
        c = mel(c, A3(.20, .028, .015), sstep(.02, .26, fbm(P / (R * .34), 3, seed + 2)) * .60 + sstep(.88, 1.0, k) * .55)
        return c * clair
    L = [teint(net(q, 17), tein)]
    for i in range(3 if R < 20 else 6):                          # fentes ou couve la lumiere des lamelles
        b_ = i * TAU / (3 if R < 20 else 6) + g.uniform(-.25, .25) + .35
        P, N_ = [], []
        for x in np.linspace(.99, g.uniform(.42, .62), 4):
            p, n = touche_(q, polaire(b_ + g.normal() * .045, R * x, h * 3), (0, 0, -1))
            P.append(p + n * .15)
            N_.append(n)
        L.append(losange(P, np.array([.055, .070, .045, .0]) * R, .35, "lamelle", np.cross(unit(P[-1] - P[0]), N_[1])))
    r = np.where(np.arange(lames * 2) % 2, 1.0, 0.0)
    a = np.arange(lames * 2) * TAU / (lames * 2)
    m = len(a)
    X = np.concatenate([np.stack([np.cos(a) * R * .90, np.sin(a) * R * .90, -h * .17 - r * R * .02], 1), np.stack([np.cos(a) * R * .55, np.sin(a) * R * .55, h * .06 - r * R * .13], 1), np.stack([np.cos(a) * R * .22, np.sin(a) * R * .22, h * .10 - r * R * .10], 1)])
    X[:, 2] += R * .07 * np.sin(np.tile(a, 3) * 2 + seed * 1.7) * np.repeat((.8, .3, .05), m)
    L.append(net(mesh("lamelles", X, [(j_ * m + i, (j_ + 1) * m + i, (j_ + 1) * m + (i + 1) % m, j_ * m + (i + 1) % m) for j_ in range(2) for i in range(m)], M["lamelle"]), 12))
    for i in range(verrues):
        k_ = math.sqrt((i + .6) / verrues) * .88
        b_ = i * 2.4 + g.uniform(-.3, .3)
        p, n = touche_(q, polaire(b_, R * k_, h * 3), (0, 0, -1))
        s = max(1.5, R * g.uniform(.065, .13))
        L.append(vers(tour([(s * 1.05, -s * .3), (s * .72, s * .55), (.01, s * .75)], 5, "verrue", angle=16, cap=False), n + A3(0, 0, .3), p, i * 40))
    return tourne(L, c, pench)


def champipiege():
    debut(.35)
    peinte("peint_chapeau", .50, edge=1.6, ao=12, bump=.4, lo=.60, hi=1.25, genre="pierre")
    peinte("peint_pied", .80, edge=1.2, ao=10, bump=.55, streak=(1, 1, .22), genre="bois")
    peinte("peint_terre", .95, edge=.7, ao=12, bump=.8, genre=None)
    lueur("lamelle", (1.0, .56, .080), .85, edge=.9, cavity=.4)
    lueur("spore", (1.0, .72, .22), .95)
    mk("verrue", (.720, .560, .330), .75, lo=.55, hi=1.25, edge=1.2, ao=4, genre=None)
    pied = lambda P, N: mel(mel((.56, .41, .23), (.24, .135, .065), sstep(.0, .28, fbm(P * (1, 1, .3) / 6, 3, 4))), (.060, .085, .025), sstep(16, 2, P[:, 2]) * .9)
    o = []
    for (x, y), (tx_, ty_), z, r, R, hh, pe, sd, v in (((-4, 2), (4, -2), 54, 8.6, 34, 21, (8, 16, 0), 1, 12), ((17, 24), (31, 35), 33, 5.2, 18, 12, (-26, 20, 0), 2, 7), ((14, -25), (22, -38), 40, 4.8, 16, 12, (28, 14, 0), 3, 6), ((-28, -14), (-38, -19), 25, 4.0, 13, 9, (14, -26, 0), 4, 4), ((-20, 30), (-27, 39), 17, 3.2, 9.5, 8, (-22, -18, 0), 5, 3)):
        P = spline([(x, y, 0), (x + (tx_ - x) * .15, y + (ty_ - y) * .2, z * .4), (tx_, ty_, z)], 5)
        o.append(teint(net(tube(P, np.array([1.65, 1.0, .82, .84, 1.0]) * r, 7, M["peint_pied"]), 20), pied))
        if sd < 4:                                               # collerette dechiree
            c, t = P[3], unit(P[4] - P[2])
            q = tour([(r * .8, -.8), (r * 1.85, -4.4), (r * 2.0, -4.0), (r * 1.5, -.4), (r * .8, 1.2)], 9, "verrue", angle=16, cap=False)
            V = getV(q)
            V[:, 2] -= (np.arange(len(V)) % 9 % 3 == 1) * (np.hypot(V[:, 0], V[:, 1]) > r * 1.7) * r * .5
            setV(q, V)
            o.append(vers(q, t, c))
        o += chapeau_((tx_, ty_, z), R, hh, pe, sd, 1.0 if sd != 3 else .88, 11 if R > 30 else 6, v, 14 if R > 30 else 8)
    v = fonds([(ell((0, 0, -5), (44, 42, 17)), 0), (ell((18, 24, -3), (18, 17, 11)), 7), (ell((14, -26, -3), (19, 17, 11)), 7), (ell((-29, -14, -3), (16, 15, 10)), 7), ("-", box((0, 0, -30), (90, 90, 30)), .4)], 2.0)
    q = fige(tailler(v.mesh(v.D, M["peint_terre"], 460, 1), 9, .8, 18, 4))      # motte moussue
    o.append(teint(q, lambda P, N: mel(mel((.050, .034, .022), (.110, .070, .040), sstep(-.2, .3, fbm(P / 9, 3, 4))), (.105, .150, .026), sstep(-.05, .22, fbm(P / 13 + 3, 3, 6) + .10 * N[:, 2]))))
    g = np.random.default_rng(11)
    for i in range(11):                                          # mycelium qui rampe : la toile du piege
        a = i * TAU / 11 + g.uniform(-.18, .18)
        e, t = polaire(a), polaire(a + PI / 2)
        l = g.uniform(56, 70)
        P = [e * 30 + (0, 0, 8), e * 42 + t * g.normal() * 5 + (0, 0, 3.2), e * (l - 8) + t * g.normal() * 7 + (0, 0, 2.2), e * l + t * g.normal() * 9 + (0, 0, 5.5)]
        o.append(teint(net(tube(spline(P, 6), [3.4, 2.8, 2.4, 1.9, 1.2, .15], 3, M["peint_pied"]), 24), lambda P, N: mel((.44, .30, .15), (.17, .095, .045), sstep(0, .3, fbm(P / 5, 2, 3)))))
        if i % 2 == 0:
            o.append(boule(A3(*P[2]) + (0, 0, 3), g.uniform(2.1, 3.1), "spore", 1))
    for i in range(7):                                           # feuilles mortes de la cape de Grimald
        a = g.uniform(0, TAU)
        c, d = polaire(a, g.uniform(38, 50), 5.0), polaire(a + g.uniform(-1, 1), 1, .25)
        l = g.uniform(13, 18)
        o.append(losange([c, c + d * l * .35 + (0, 0, 1.4), c + d * l * .7 + (0, 0, 1), c + d * l - (0, 0, 1)], [.6, 4.4, 3.4, 0], .5, "peint_terre", (-d[1], d[0], .1), lambda t, s: mel(A3(.40, .13, .025), A3(.16, .045, .015), s), creux=.3))
    o.append(haillon([(-9, -9, 30), (-15, -13, 27), (-17, -14, 19), (-21, -16, 13)], 3.2, "equipe", 5, 6, (0, 1, 0), .5))
    o.append(net(tube([(-1 + 9.0 * math.cos(x), 1 + 9.0 * math.sin(x), 31) for x in np.linspace(0, TAU, 9)], [1.7] * 9, 4, M["equipe"]), 30))
    for p, r in (((30, 6, 50), 1.9), ((38, -10, 62), 1.5), ((-30, 18, 56), 1.8), ((-12, -38, 66), 1.6), ((8, 40, 62), 1.4)):
        o.append(boule(p, r, "spore", 1))
    fin60(o, "ChampiPiege", 4000, VUES_S, True)


# ================================================================== 37 Vauquelin : bombe de fete et petards
def couleurs37():
    for n, c in (("cerise", (.380, .012, .026)), ("creme", (.760, .620, .400)), ("turq", (.016, .330, .370)), ("jaune", (.880, .420, .030))):
        mk(n, c, .62, lo=.50, hi=1.45, edge=1.7, ao=6, bump=.3, genre="tissu")
    mk("bronze_l", (.420, .190, .062), .36, .9, lo=.38, hi=1.9, edge=2.0, ao=7, genre=None)
    feux()


def etincelle(c, r, mat="feu2", seed=1, n=9):
    """Gerbe d'etincelles : aiguilles de lumiere en etoile."""
    g = np.random.default_rng(seed)
    L = [boule(c, r * .34, mat, 1)]
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.4
        d = A3(math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z)
        l = r * g.uniform(.7, 1.15)
        L.append(net(tube([A3(*c) + d * r * .15, A3(*c) + d * l * .5, A3(*c) + d * l], [r * .13, r * .11, .03], 4, M["feu" if i % 3 == 0 else mat]), 0))
    return L


def fuseaux(R, n, mats_, haut=.92, bombe=.07, m=7):
    """Sphere de papier en quartiers cousus : chaque quartier gonfle entre ses coutures."""
    L = []
    for i in range(n):
        th = np.linspace(-PI / 2 * .97, PI / 2 * .97, m)
        V = []
        for t in th:
            for q in np.linspace(0, 1, 3):
                a = (i + q) * TAU / n
                r = R * math.cos(t) * (1 + bombe * math.sin(q * PI) - .015)
                V.append((r * math.cos(a), r * math.sin(a), R * haut * math.sin(t) * (1 + .3 * bombe * math.sin(q * PI))))
        F = [(k * 3 + q, k * 3 + q + 1, k * 3 + 4 + q, k * 3 + 3 + q) for k in range(m - 1) for q in range(2)]
        L.append(net(mesh("quartier", V, F, M[mats_[i % len(mats_)]]), 24))
        a = i * TAU / n
        th = np.linspace(-1.05, 1.05, 5)
        L.append(net(tube([(R * 1.0 * math.cos(t) * math.cos(a), R * 1.0 * math.cos(t) * math.sin(a), R * haut * math.sin(t)) for t in th], [.8] * 5, 3, M["bronze_l"]), 30))
    return L


def etoile5(R, e, mat, k=.42, n=5):
    return plaque([(math.cos(i * PI / n + PI / 2) * (R if i % 2 == 0 else R * k), math.sin(i * PI / n + PI / 2) * (R if i % 2 == 0 else R * k)) for i in range(2 * n)], e, mat, b=.35)


def bombeartif():
    debut(.55)
    couleurs37()
    R = 18.0
    o = fuseaux(R, 8, ("cerise", "creme"))
    o.append(tour([(R * .98, -3.2), (R + 1.9, -2.0), (R + 1.9, 2.0), (R * .98, 3.2)], 16, "bronze_l", angle=20, cap=False))      # ceinture a butoirs : elle rebondit dessus
    for i in range(8):
        a = i * TAU / 8 + TAU / 16
        e = polaire(a)
        o.append(vers(tour([(3.6, -.5), (3.8, 1.4), (2.4, 3.4), (.01, 3.8)], 5, "bronze_l", angle=20, cap=False), e, e * (R + 1.4)))
        if i % 2 == 0:
            n = unit(e + (0, 0, .62))
            o.append(vers(etoile5(5.0, .8, "jaune"), n, n * (R + .8), 90))
    o.append(tour([(8.2, 14.2), (8.6, 16.0), (6.6, 17.2), (5.2, 19.6), (6.4, 21.4), (5.6, 22.6), (.01, 22.0)], 8, "bronze_l", angle=20, cap=False))
    o.append(helice((0, 0, 21), (-5, 1.5, 30), .8, 3, 1.0, "corde", 1, 0, 14, 4))
    o.append(tuyau([(0, 0, 21), (-1.5, .5, 25.5), (-5, 1.5, 30), (-10, 0, 31.5)], 1.3, "corde", 5, 6))
    o += etincelle((-11.5, 0, 32), 11.0, seed=3, n=6)
    o.append(tour([(.01, -20.8), (4.0, -20.4), (7.0, -18), (6.4, -16.4)], 8, "bronze_l", angle=20, cap=False))
    for i in range(3):                                           # trois fusees sanglees au ventre : elles la relancent
        a = i * TAU / 3 + .5
        e = polaire(a)
        c, d = e * (R * .92) + (0, 0, -15.5), unit(e * .25 + (0, 0, 1))
        m = ("turq", "jaune", "turq")[i]
        L = [tour([(2.4, -5.5), (3.6, -5.0), (3.6, 5.0)], 7, m, angle=20), tour([(4.4, 4.4), (4.4, 5.4), (.01, 12.4)], 7, "cerise", angle=20), tour([(3.4, -1.2), (4.2, -.6), (4.2, .6), (3.4, 1.2)], 7, "bronze_l", cap=False)]
        o += vers(L, d, c)
        o += vers(flamme((0, 0, 0), 13, 3.6, n=2, seed=i), (-d[0], -d[1], -d[2]), c - d * 5.0)
    for i, (y, l) in enumerate(((5, 23), (-6, 17))):
        o.append(ruban60([(-5, y * .4, 17), (-13, y, 21), (-19, y * 1.6, 15), (-13 - l * .6, y * 2.2, 16 - i * 3)], 3.0, ("equipe", "turq")[i], 3 + i, n=6))
    fin60(o, "BombeArtif", 2500)


def petard():
    debut(.6)
    couleurs37()
    o = [tour([(.01, 0), (17.5, 0), (18.5, 1.4), (17.4, 3.4), (12.5, 4.4), (.01, 4.4)], 10, "bronze_l", angle=18, cap=False)]
    for b in np.arange(5) * TAU / 5 + .3:                        # pattes griffues
        e = polaire(b)
        o.append(net(pointe([e * 13 + (0, 0, 3.6), e * 20.5 + (0, 0, 5.4), e * 24.5 + (0, 0, .4)], 2.8, .3, "bronze_l", 5, 4), 20))
    g = np.random.default_rng(4)
    M_ = (("cerise", "creme"), ("creme", "turq"), ("jaune", "cerise"), ("turq", "jaune"), ("cerise", "jaune"), ("creme", "cerise"))
    H_ = (38, 27, 32, 24, 30, 30)
    bouts = []
    for i in range(6):
        c = polaire(i * TAU / 5, 8.6 if i < 5 else 0, 4.0)
        d = unit(polaire(i * TAU / 5, .16 if i < 5 else .02, 1) + g.normal(size=3) * .02)
        h, r = H_[i] + (14 if i == 5 else 0), 5.0 if i < 5 else 6.0
        m1, m2 = M_[i]
        L = [tour([(r, 0), (r, h - 1), (r * .82, h), (r * .60, h - 1.4), (.01, h - 1.4)], 8, m1, angle=20, cap=False)]
        for k in range(3):                                       # bandes de papier en biais
            z = h * (.30 + .24 * k)
            q = tour([(r, z - 2.2), (r * 1.10, z - 1.7), (r * 1.10, z + 1.7), (r, z + 2.2)], 8, m2, cap=False, angle=24)
            V = getV(q)
            V[:, 2] += V[:, 0] * .45
            setV(q, V)
            L.append(q)
        if i == 5:                                               # la grande fusee du milieu
            L += [tour([(r * .9, h - 2), (r * 1.34, h - .8), (r * .80, h + 8), (.01, h + 15)], 8, "cerise", angle=18, cap=False)]
            L += [losange([(0, 0, h - 1) + e * r, (0, 0, h + 3) + e * r * 1.35, (0, 0, h + 13) + e * r * .4], [.1, 1.0, .1], .7, "jaune", (-e[1], e[0], 0)) for e in (polaire(x) for x in np.arange(4) * PI / 2 + .4)]
        o += vers(L, d, c)
        if i < 5:
            bouts.append(c + d * (h - 1))
    b = np.linspace(0, TAU, 16)                                  # corde de chanvre, meches reunies
    for z, r in ((15.0, 15.6), (18.4, 15.9)):
        o.append(net(tube(cercle(b) * (r + .5 * np.sin(b * 5))[:, None] + (0, 0, z), [1.45] * 16, 4, M["corde"]), 30))
    o.append(tuyau([(15.5, -3, 17), (21, -5, 16), (22.5, -5, 9), (24.5, -7, 5.4)], [1.4, 1.3, 1.2, .9], "corde", 4, 6))
    N_ = A3(17, 10, 42)
    for i, p in enumerate(bouts):
        o.append(tuyau([p - (0, 0, 1), p + (0, 0, 6), (p + N_) / 2 + (0, 0, 7), N_], .85, "corde", 3, 6))
    o += etincelle(N_ + (1.5, 1, 2), 10.5, seed=6, n=10)
    o.append(haillon([(-14, -7, 17), (-20, -11, 19), (-25, -14, 13), (-30, -16, 5)], 3.6, "equipe", 5, 7, (0, 1, .2), .5))
    o.append(haillon([(-14, -7, 17), (-19, -5, 17), (-24, -4, 10), (-25, -3, 3)], 3.2, "equipe", 6, 6, (0, 1, .2), .5))
    fin60(o, "Petard", 2500, VUES_S, True)


# ================================================================== 38 Anouk : pan de banquise
def murglace():
    debut(.75)
    peinte("peint_glace", .16, lueur_=True, edge=2.4, ao=18, bump=.2, lo=.62, hi=1.35, genre="pierre")
    peinte("peint_neige", .85, edge=.7, ao=12, bump=.4, lo=.8, hi=1.15, genre=None)
    mk("laine_r", (.430, .022, .030), .85, lo=.5, hi=1.5, edge=1.0, ao=5, genre=None)
    F0, F1, F2, F3 = A3(.004, .034, .100), A3(.012, .140, .280), A3(.160, .640, .800), A3(.830, .970, .985)
    col = lambda k: mel(mel(F0, F1, sstep(0, .30, k)), mel(F2, F3, sstep(.72, .92, k)), sstep(.30, .72, k)).ravel()
    lu = lambda k: .30 * np.exp(-((k - .28) / .26) ** 2)
    g = np.random.default_rng(8)
    T = Tas()
    Y = np.linspace(-54, 54, 7)                                  # sept lames serrees : le passage est vraiment bouche
    H_ = (150, 178, 142, 196, 168, 186, 146)
    for i, (y, h) in enumerate(zip(Y, H_)):
        T.cristal((g.uniform(-6, 4), y, -14), h + 14, 15.5, col, i, (g.uniform(-5, 5), g.uniform(-7, 4), g.uniform(0, 60)), 6, "biseau" if i % 2 else "pointe", 1.0, lu)
    for s, L in ((1, ((-46, 84, 11, 20), (-24, 118, 12, 17), (2, 70, 12, 24), (24, 104, 11.5, 18), (47, 76, 11, 22))), (-1, ((-38, 96, 12, 20), (-8, 74, 12, 24), (18, 112, 12, 18), (45, 86, 11, 20)))):
        for i, (y, h, r, x) in enumerate(L):
            T.cristal((s * x, y, -12), h + 12, r, col, 20 + i + 10 * s, (g.uniform(-9, 9), s * g.uniform(8, 17), g.uniform(0, 60)), 5 + i % 2, "pointe" if i % 2 else "biseau", 1.0, lu)
        for i in range(6):                                       # epines basses
            y = -52 + 21 * i + g.uniform(-5, 5)
            T.cristal((s * g.uniform(28, 35), y, -8), g.uniform(34, 58), g.uniform(5.0, 7.5), col, 50 + i + 10 * s, (g.uniform(-16, 16), s * g.uniform(22, 42), 0), 5, "pointe", 1.0, lu)
    for i, y in enumerate((-38, -17, 0, 19, 40)):                # fines aiguilles entre les grandes lames : la crete n'est jamais plate
        T.cristal((g.uniform(-9, 9), y, 60), g.uniform(74, 112), 6.0, col, 80 + i, (g.uniform(-8, 8), g.uniform(-10, 10), 0), 5, "pointe", 1.0, lu)
    o = [T.fin("peint_glace", 9, "glace")]
    A, B = A3(30, 30, 34), A3(56, -34, 152)                      # defense de narval prise dans la glace, laine rouge nouee
    o.append(net(pointe([A, (A + B) / 2 + (2, 0, 0), B], 5.4, .3, "os", 9, 6), 22))
    for ph in (0, PI):
        o.append(helice(A, A + (B - A) * .93, [5.2, 4.2, 3.0, 1.4], 5, 1.2, "os", 1, ph, 26, 4))
    o.append(helice(A + (B - A) * .22, A + (B - A) * .36, [5.8, 5.4], 3, 1.9, "laine_r", 1, 0, 18, 4))
    c = A + (B - A) * .27
    for i, l in enumerate((30, 22)):
        o.append(haillon([c + (3, 2 - 4 * i, 0), c + (8, 4 - 7 * i, -l * .35), c + (6, 3 - 6 * i, -l * .7), c + (8, 5 - 9 * i, -l)], 3.6, "laine_r" if i else "equipe", 6 + i, 6, (0, 1, 0), .5))
    v = fonds([(limb([(30, -58, -4), (34, -20, -1), (30, 20, -5), (33, 58, -3)], [11, 15, 11, 13]), 0), (limb([(-31, -58, -4), (-33, -10, -5), (-30, 25, 0), (-32, 58, -4)], [12, 11, 15, 11]), 0), ("-", box((0, 0, -30), (90, 90, 30)), .3)], 2.6)
    neige = lambda P, N: mel(A3(.34, .58, .78), A3(.88, .95, .98), sstep(-.1, .7, N[:, 2]))
    o.append(teint(fige(tailler(v.mesh(v.D, M["peint_neige"], 620, 1), 11, .75, 18, 3)), neige))
    fin60(o, "MurGlace", 4000, VUES_S, True, garde=("glace",))


# ================================================================== 40 Nefret : pan de la muraille du delta
def mursable():
    debut(1.0)
    peinte("peint_brique", .88, edge=1.5, ao=14, bump=.6, genre="pierre")
    peinte("peint_sable", .95, lueur_=True, edge=1.1, ao=16, bump=.8, streak=(1, .16, 1), genre="bois")      # le grain couche fait les rides de vent
    peinte("peint_glace", .30, .1, lueur_=True, edge=1.8, ao=6, bump=.15, genre=None)
    lueur("signe", (.045, .92, .82), .85)
    g = np.random.default_rng(6)
    ocre, ombre = A3(.420, .235, .100), A3(.210, .105, .050)
    T = Tas()
    z = -8.0
    for j_ in range(6):                                          # mur a fruit, assises decalees ; quelques briques manquent
        h = (24, 23, 22, 22, 20, 14)[j_]
        ep = 27 - j_ * 2.4
        n = 4 if j_ % 2 else 3
        w = 148 / n
        for i in range(n):
            if (j_, i) in ((4, 2), (5, 0)):
                continue
            c = mel(ocre, ombre, g.uniform(0, .55)) * g.uniform(.88, 1.15)
            T.pave((g.uniform(-1.5, 1.5), -74 + w * (i + .5), z + h / 2), (ep + g.uniform(-1.5, 1.2), w / 2 - .7, h / 2 - .4), c, 2.2, j_ * 7 + i, (g.normal() * .6, g.normal() * .8, g.normal() * 1.0), .5, coins=.28)
        z += h
    for i, (p, d, r) in enumerate((((40, 44, 8), (11, 14, 8), (12, 8, 25)), ((14, 22, 98), (13, 12, 9), (14, 18, 20)))):
        T.pave(p, d, ocre * .95, 2.4, 60 + i, r, .7, coins=.5)
    o = [T.fin("peint_brique", 12, "briques")]
    # lame de sable : elle monte dans le dos du mur, passe la crete et deferle en griffes inegales vers le joueur
    PR = np.array([(-68, -8), (-54, 5), (-46, 28), (-41, 60), (-35, 92), (-25, 120), (-9, 142), (10, 153), (27, 152), (39, 142), (44, 127), (41, 113)], float)
    ny, m = 27, len(PR)
    y = np.linspace(-79, 79, ny)
    CR = ((-70, .55, 11), (-34, 1.0, 15), (4, .50, 9), (33, .92, 14), (68, .62, 11))      # centre, force, largeur de chaque griffe
    lg = np.max([f * np.exp(-((y - c) / w) ** 2) for c, f, w in CR], 0)
    ce = np.array([CR[int(np.argmin([abs(q - c[0]) for c in CR]))][0] for q in y])
    G = np.zeros((m, ny, 3))
    for k in range(m):
        t = k / (m - 1)
        e = sstep(.45, 1.0, t)
        G[k, :, 0] = PR[k, 0] - (1 - lg) * e * 40 * t + 3.0 * np.sin(y * .055 + 1) * (1 - e)
        G[k, :, 1] = y - (y - ce) * .72 * sstep(.72, 1.0, t)
        G[k, :, 2] = PR[k, 1] + (lg - .7) * sstep(.3, .75, t) * 34 + (1 - lg) * sstep(.75, 1.0, t) * 22

    def sable(P, N):
        s = np.sin(P[:, 1] * .30 + 4 * fbm(P * (.4, 1, .4) / 34, 3, 3))      # coulees peintes dans le sens de la vague
        c = mel(A3(.56, .34, .140), A3(.25, .120, .050), sstep(.1, .95, s) * .75)
        c = mel(c, A3(.98, .74, .40), sstep(.2, .95, -s) * .55 + sstep(110, 160, P[:, 2]) * .45)
        return mel(c, A3(1.0, .90, .66), sstep(18, 40, P[:, 0]) * sstep(95, 115, P[:, 2]) * .85)
    o.append(drap(G, np.interp(np.arange(m), [0, 3, 8, m - 1], [16, 13, 10, 1.0])[:, None] * np.interp(lg, [0, .5], [.45, 1])[None], "peint_sable", sable, .04, 26))
    for i, (x, yy, zz) in enumerate(((52, -30, 122), (60, -38, 108), (48, 32, 124), (57, 28, 112), (40, 2, 134), (58, -24, 96), (50, 40, 104))):      # embruns de sable
        q = boule((x, yy, zz), g.uniform(1.8, 3.6), "peint_sable", 1, 12)
        o.append(teint(q, A3(.95, .76, .44)))
    X = np.array([(20, 30), (30, 27), (40, 18), (52, 9), (64, 3), (72, -3)], float)      # dune au pied, cote joueur, rides de vent
    y = np.linspace(-78, 78, 23)
    G = np.zeros((len(X), len(y), 3))
    for k in range(len(X)):
        h = 1 + .55 * np.sin(y / 156 * TAU * 1.0 + 2.2) + .25 * np.sin(y * .13)
        G[k, :, 0] = X[k, 0] - 6 + 5 * np.sin(y * .10 + k) * (k > 0)
        G[k, :, 1], G[k, :, 2] = y, X[k, 1] * h + (2.2 * (-1) ** k if 0 < k < 5 else 0) - 2

    def dune(P, N):
        s = np.sin((P[:, 0] + 4 * fbm(P / 22, 2, 3)) * .62)
        return mel(mel(A3(.60, .37, .155), A3(.30, .150, .062), sstep(.0, .9, s) * .7), A3(.95, .72, .40), sstep(.75, .98, N[:, 2]) * .6)
    o.append(drap(G, 3.0, "peint_sable", dune, .0, 26))
    for x, y_, zc, h, w, sd in ((1, 16, 62, 36, 13, 1), (1, 52, 56, 28, 11, 2), (1, -54, 70, 30, 11.5, 3), (-1, 42, 74, 28, 11, 4), (-1, -36, 80, 32, 12, 5)):      # cartouches turquoise des deux cotes
        t = 3.4
        e = 26.5 - (zc / 105) * 9 if x > 0 else float(np.interp(zc, PR[:6, 1], -PR[:6, 0])) + 5.0
        K = Tas()
        K.pave((0, 0, 0), (t, w, h / 2 + 3), A3(.040, .420, .400), 1.8, sd, (0, 0, 0), .2, .0, .3)
        K.pave((x * (t * .55), 0, 0), (t * .72, w - 2.8, h / 2), A3(.010, .085, .110), .8, sd + 9, (0, 0, 0))
        S_ = [K.fin("peint_glace", 12)]
        S_.append(runes([((x * (t * 1.34), 0, zz), (0, x, 0), (0, 0, 1), (x, 0, 0)) for zz in np.linspace(h / 2 - 8, -h / 2 + 8, 2 if h < 34 else 3)], 11, "signe", sd, .8, .14))
        o += tourne(S_, (x * (e + 1.5), y_, zc), (g.normal() * 5, -x * 5.0, 0))
    p = A3(19, 40, 92)
    o.append(haillon([p, p + (10, 1, -4), p + (11, -1, -20), p + (15, 2, -36)], 6.5, "equipe", 4, 7, (0, 1, 0), .5))
    fin60(o, "MurSable", 4000, VUES_S, True, garde=("briques",))


def haillon(pts, w, mat, seed=1, n=7, cote=(0, 1, 0), bout=.35, poids=None):
    """Bande dechiree economique : trois colonnes, bords irreguliers, bout fendu. Flotte au vent."""
    g = np.random.default_rng(seed)
    n = max(4, n)
    P = spline(np.asarray(pts, float), n)
    t = np.linspace(0, 1, n)
    T_ = unit(np.gradient(P, axis=0))
    S = np.tile(np.asarray(cote, float), (n, 1))
    S = unit(S - T_ * (S * T_).sum(1)[:, None])
    O = np.cross(T_, S)
    a = g.uniform(-.6, .6) * t
    S, O = S * np.cos(a)[:, None] + O * np.sin(a)[:, None], O * np.cos(a)[:, None] - S * np.sin(a)[:, None]
    W = w * np.interp(t, [0, .3, .6, .85, 1], [.80, 1, .86, .72, bout])
    G = np.zeros((n, 4, 3))
    for j_, x in enumerate((-1, -.3, .35, 1)):
        k = W * x * (1 + g.uniform(-.16, .16, n) * (abs(x) == 1))
        G[:, j_] = P + S * k[:, None] + O * (w * (.16 if abs(x) < 1 else -.06) * (1 if j_ % 2 else -.6))
    G[-1, 0] += T_[-1] * w * .5
    G[-1, 2] += T_[-1] * w * 1.0
    G[-1, 1] -= T_[-1] * w * .7
    q = drap(G, .55 + .02 * w, mat, angle=26)
    V = getV(q).astype(float)
    A, B = P[0], P[-1]
    k = np.clip(((V - A) @ (B - A)) / ((B - A) @ (B - A)), 0, 1)
    return piece(q, 4, k ** 1.2 * .9 if poids is None else k * poids)


# ================================================================== 31 Morwenna : corbeau au crane d'os
def corbeau():
    debut(.15)
    peinte("peint_plume", .55, .10, lueur_=True, edge=1.7, ao=7, bump=.15, streak=(1, .3, 1), lo=.6, hi=1.45, genre=None)
    peinte("peint_os", .60, edge=1.5, ao=6, bump=.4, lo=.55, hi=1.2, genre="pierre")
    lueur("oeil", (.03, 1.0, .36), 1.0)
    N0, N1, VE = A3(.010, .020, .022), A3(.030, .085, .075), A3(.020, .360, .190)
    o = []
    v = fonds([(ell((0, 0, 0), (24, 10.5, 11)), 0), (ell((13, 0, 1), (13, 10.5, 11)), 5), (limb([(18, 0, 3), (32, 0, 8)], [9, 6.8]), 5), (limb([(-14, 0, 1), (-32, 0, 3)], [8.5, 3.4]), 6), (miy(limb([(8, 8, 5), (10, 15, 9)], [7, 5])), 5)], 1.0)
    q = fige(tailler(v.mesh(v.D, M["peint_plume"], 440, 1), 7, .9, 20, 3))
    o.append(teint(q, lambda P, N: mel(mel(N0, N1, sstep(-.2, .8, N[:, 2])), VE, sstep(.2, .6, fbm(P * (.5, 1, 1) / 6, 2, 3)) * .5)))
    g = np.random.default_rng(3)
    for i in range(14):                                          # collerette de plumes herissees
        a = i * TAU / 14
        e = A3(0, math.cos(a), math.sin(a))
        c = A3(20 - 5 * (i % 2), 0, 4) + e * (7.6 + (i % 2))
        l = g.uniform(11, 17)
        o.append(losange([c, c + A3(-l * .5, 0, 0) + e * l * .26, c + A3(-l, 0, 1) + e * l * .36], [2.2, 2.6, 0], [.5, .8, 0], "peint_plume", np.cross((1, 0, 0), e), lambda t, s: mel(N1 * 1.2, VE if s else N0, .55 * t)))
    # crane d'oiseau en guise de tete
    v = fonds([(ell((35, 0, 10.5), (7.6, 6.0, 6.2)), 0), (limb([(39, 0, 10), (47, 0, 8.4), (56, 0, 5.0), (60, 0, 1.0)], [4.6, 3.3, 2.0, .5]), 2.4), (miy(limb([(34, 5.0, 8.0), (41, 3.6, 7.2)], [1.4, 1.0])), .8), ("-", miy(ell((38.2, 5.0, 11.4), (3.0, 2.4, 2.7))), .7), ("-", miy(limb([(45, 2.6, 9.6), (49, 1.9, 8.6)], [.8, .6])), .4)], .62)
    q = fige(tailler(v.mesh(v.D, M["peint_os"], 420, 1), 3.4, .7, 20, 4))
    o.append(teint(q, lambda P, N: mel(mel(A3(.78, .70, .52), A3(.36, .30, .22), sstep(0, .35, fbm(P / 4, 3, 5))), A3(.10, .12, .10), sstep(50, 60, P[:, 0]))))
    o.append(teint(losange([(35, 0, 4.4), (44, 0, 3.8), (52, 0, 1.0)], [3.6, 2.4, .1], [1.2, 1.0, .1], "peint_os"), A3(.48, .41, .29)))
    for s in (1, -1):
        o.append(boule((38.6, s * 4.0, 11.4), 2.0, "oeil", 1))
        o += [losange([(38, s * 4.4, 12.5), (33, s * 6.6, 14.5), (26, s * 8.6, 18)], [1.0, .9, 0], .35, "oeil", (0, .3, 1))]
    # ailes en pleine poussee : bras leve, remiges ecartees comme des doigts
    for s in (1, -1):
        E, C_, W = A3(9, s * 13, 8), A3(17, s * 34, 23), A3(9, s * 54, 27)
        o.append(teint(net(tube(spline([E, C_, W], 6), [6.4, 5.2, 4.0, 3.6, 3.0, 1.8], 6, M["peint_plume"]), 24), lambda P, N: mel(N0, N1 * 1.4, sstep(-.2, .8, N[:, 2]))))
        for i in range(7):                                       # primaires
            u = i / 6
            c = C_ + (W - C_) * (.45 + .55 * u)
            d = unit(A3(-1.05 + 1.10 * u, s * (.42 + .75 * u), .16 + .20 * u))
            l = 40 + 15 * math.sin(u * PI * .85)
            m = c + d * l * .55 + (0, 0, 1.0)
            o.append(losange([c - d * 4, c + d * l * .25, m, c + d * l + A3(0, 0, 4.0 + 3 * u)], [2.4, 4.8, 4.2, 0], [.8, .9, .6, 0], "peint_plume", unit(np.cross((0, 0, 1), d)), lambda t, b_: np.r_[mel(N1 * (1.6 if not b_ else .7), VE * 1.25, sstep(.55, 1.0, t)), .10 * t], creux=.12))
        for i in range(6):                                       # secondaires
            u = i / 5
            c = E + (C_ - E) * u + (0, 0, -.6)
            l = 33 - 5 * u
            d = unit(A3(-1, s * (.05 + .18 * u), .02 + .10 * u))
            o.append(losange([c, c + d * l * .5 + (0, 0, .6), c + d * l], [3.6, 4.6, .3], [.8, .8, .1], "peint_plume", (0, 1, .15 * s), lambda t, b_: mel(N1 * (1.4 if not b_ else .6), VE * .9, sstep(.6, 1.0, t)), creux=.10))
        for i in range(8):                                       # couvertures
            u = i / 7
            c = (E + (C_ - E) * u * 2 if u < .5 else C_ + (W - C_) * (u * 2 - 1)) + A3(1, 0, 3.0 - u)
            d = unit(A3(-1, s * (.10 + .75 * u), .0))
            o.append(losange([c, c + d * 9 + (0, 0, 1.0), c + d * 18], [2.6, 3.9, .2], [.9, .9, .1], "peint_plume", unit(np.cross((0, 0, 1), d)), lambda t, b_: mel(N1 * (1.9 if not b_ else 1.0), VE, .35 * t), creux=.12))
    for i in range(5):                                           # queue en eventail
        a = (i - 2) * .26
        d = unit(A3(-math.cos(a), math.sin(a), .05))
        c = A3(-26, a * 6, 3 + .6 * (2 - abs(i - 2)))
        l = 36 - 3 * abs(i - 2)
        o.append(losange([c, c + d * l * .6, c + d * l], [2.4, 5.0, 1.2], [.7, .8, .1], "peint_plume", unit(np.cross((0, 0, 1), d)), lambda t, b_: np.r_[mel(N1 * (1.6 if not b_ else .7), VE * 1.2, sstep(.6, 1.0, t)), .08 * t], creux=.1))
    for s in (1, -1):                                            # serres repliees sur une chaine d'os
        o.append(teint(tuyau([(-6, s * 5, -8), (-14, s * 5.5, -13), (-22, s * 5, -13)], [2.0, 1.4, 1.2], "peint_os", 5, 4), A3(.30, .25, .17)))
        for k in (-1, 0, 1):
            o.append(teint(net(pointe([(-22, s * 5, -13), (-28, s * 5 + k * 3, -13.5), (-31, s * 5 + k * 3.6, -18)], 1.2, .1, "peint_os", 4, 4), 20), A3(.55, .47, .33)))
    for i, (y, l) in enumerate(((6, 26), (-7, 34), (1, 20))):    # lambeaux d'ombre
        o.append(teint(haillon([(-30, y * .6, -2), (-40, y, 0), (-44 - l * .5, y * 1.6, -5), (-46 - l, y * 1.4, -2)], 3.4, "peint_plume", 3 + i, 6, (0, 1, .4), .1), lambda P, N: mel(N1, VE * 1.3, sstep(-40, -78, P[:, 0])), lambda P, N: .30 * sstep(-40, -78, P[:, 0])))
    fin60(o, "Corbeau", 4000, e=.86)


# ================================================================== 81 Celestine : abeille de cuivre et de miel
def abeille():
    debut(.35)
    peinte("peint_poil", .85, edge=1.2, ao=3, bump=.5, streak=(1, 1, .3), lo=.6, hi=1.3, genre=None)
    peinte("peint_aile", .22, .15, lueur_=True, edge=1.4, ao=3, bump=.1, genre=None)
    lueur("miel", (1.0, .47, .045), .70, lo=.75, hi=1.25)
    mk("cuivre_m", (.480, .185, .060), .30, .9, lo=.40, hi=2.0, edge=2.0, ao=4, genre=None)
    mk("noir_a", (.040, .024, .022), .36, .35, lo=.5, hi=3.0, edge=1.7, ao=4, genre=None)
    mk("ambre", (.800, .330, .030), .30, .2, lo=.5, hi=1.6, edge=1.4, ao=4, genre=None)
    o = []
    # abdomen : anneaux emboites, alveoles de miel entre les plaques
    ax = lambda x: A3(-7 - x * .96, 0, -1.0 - .010 * x * x)
    seg_ = [(0, 4.6, 6.8, "noir_a"), (4.2, 7.0, 8.2, "ambre"), (8.6, 8.4, 8.8, "noir_a"), (13.2, 8.6, 8.2, "ambre"), (17.8, 7.6, 6.2, "noir_a"), (22.0, 5.4, 2.6, "cuivre_m")]
    for x, r0, r1, m in seg_:
        c, d = ax(x), unit(ax(x + 2) - ax(x - 2))
        q = tour([(r0 * .90, -.4), (r0 * 1.02, .4), ((r0 + r1) / 2 * 1.05, 2.6), (r1 * 1.04, 4.6), (r1 * .84, 5.2)], 12, m, angle=20)
        V = getV(q)
        V[:, 2] += .9 * np.cos(np.arctan2(V[:, 1], V[:, 0]) * 2) * (V[:, 2] > 4)
        setV(q, V)
        o.append(vers(q, d, c, 15))
    for x, r in ((4.3, 7.0), (13.0, 8.3)):
        c, d = ax(x), unit(ax(x + 2) - ax(x - 2))
        o.append(vers(tour([(r, -.9), (r * 1.06, -.3), (r * 1.06, .5), (r, .9)], 12, "miel", cap=False), d, c, 15))
    for i, x in enumerate((6.8, 15.6)):                          # cellules hexagonales pleines de miel sur le dos
        for k in (-1, 0, 1):
            a = k * .66
            p = ax(x) + A3(-k * k * .8, math.sin(a) * 8.6, math.cos(a) * 8.6)
            n = A3(0, math.sin(a), math.cos(a))
            o += vers([tour([(1.95, -.5), (2.1, .55), (1.5, .75), (1.4, .35)], 6, "cuivre_m", angle=16, cap=False), tour([(1.5, .4), (.01, .75)], 6, "miel", angle=16, cap=False)], n, p, 30)
    o.append(net(pointe([ax(26), ax(31), ax(36.5) - (0, 0, 1.2)], 1.8, .05, "acier", 5, 5), 20))
    o.append(vers(cercl(2.6, 1.0, .8, "cuivre_m", 8), unit(ax(28) - ax(26)), ax(27)))
    # thorax : plastron de cuivre sous une fourrure en meches
    o.append(net(H.blob((0, 0, 0), (8.0, 7.4, 7.0), "noir_a", sub=2), 20))
    g = np.random.default_rng(5)
    T = Tas()
    for i in range(84):
        z = 1 - 1.55 * (i + .5) / 84
        a = i * 2.39996
        n = A3(math.cos(a) * math.sqrt(max(0, 1 - z * z)), math.sin(a) * math.sqrt(max(0, 1 - z * z)), z)
        c = n * (7.4, 6.8, 6.4)
        d = unit(n + A3(-.75, 0, -.05) + g.normal(size=3) * .10)
        u = unit(np.cross(d, n + (.01, .02, 0)))
        w_ = np.cross(d, u)
        l, r = g.uniform(4.2, 6.2), g.uniform(1.5, 2.1)
        co = mel(A3(.86, .50, .13), A3(.40, .17, .04), g.random()) if (n[0] > -.15 or i % 3) else A3(.09, .05, .03)
        V = [c + u * r * math.cos(b) + w_ * r * .75 * math.sin(b) for b in (0, TAU / 3, 2 * TAU / 3)] + [c + d * l]
        T.ajoute(V, [(0, 1, 3), (1, 2, 3), (2, 0, 3)], np.array([co * .55, co * .55, co * .55, co * 1.35]))
    o.append(T.fin("peint_poil", 12, "poils"))
    # tete : masque de cuivre, yeux a facettes
    o.append(net(H.blob((11.5, 0, -1.2), (5.4, 6.4, 5.6), "noir_a", sub=2), 20))
    o.append(vers(plaque([(-2.6, -4.4), (2.6, -4.4), (3.6, 0), (2.0, 4.2), (-2.0, 4.2), (-3.6, 0)], 1.0, "cuivre_m", b=.25), (1, 0, .25), (16.4, 0, -1.0), 90))
    for s in (1, -1):
        q = H.blob((0, 0, 0), (3.6, 2.6, 4.6), "miel", sub=1)
        o.append(net(tourne([q], (13.0, s * 5.0, .4), (0, 0, s * 24))[0], 8))
        o.append(net(pointe([(16, s * 1.6, 3.4), (20.5, s * 3.4, 8.5), (26, s * 6.6, 8.0)], .75, .3, "cuivre_m", 6, 4), 20))
        o.append(boule((26, s * 6.6, 8.0), 1.0, "cuivre_m", 1))
        o.append(net(pointe([(15.6, s * 2.6, -5.0), (18.6, s * 2.2, -6.6), (18.2, s * .4, -8.0)], 1.0, .1, "acier", 4, 4), 20))
        for i, (x, dx, l) in enumerate(((4.5, 3.5, 12), (0, -4.5, 14), (-4, -11, 18))):      # pattes ramenees dans l'elan
            P = [(x, s * 5.2, -4.5), (x + dx * .5, s * (10 + i), -8.5), (x + dx, s * (9.5 + i), -14 - i), (x + dx - l * .42, s * (8.5 + i), -17.5 - i)]
            o.append(net(tube(spline(P, 6), [1.3, 1.1, 1.5, 1.0, .8, .15], 4, M["noir_a"]), 24))
            if i == 2:
                o.append(boule(P[2], (2.4, 1.7, 2.8), "miel", 1, 10))
    # ailes de membrane, nervures de cuivre
    for s in (1, -1):
        for k, (r, d, l, w) in enumerate((((2.5, s * 3.4, 6.2), (-.20, s * .86, .48), 34, 9.2), ((-3.5, s * 3.6, 5.6), (-.66, s * .66, .22), 23, 6.6))):
            r, d = A3(*r), unit(d)
            f = unit(np.cross(d, (0, 0, 1)) * -s)                # vers l'avant
            f = f if f[0] > 0 else -f
            n = np.cross(d, f)
            n = n if n[2] > 0 else -n
            t = np.array([0, .16, .36, .60, .82, .95, 1.0])
            hi_ = np.array([.10, .34, .46, .50, .46, .28, .04]) * w
            lo_ = np.array([-.10, -.42, -.86, -1.05, -.95, -.55, -.04]) * w
            G = np.array([[r + d * l * t[i] + f * (lo_[i] + (hi_[i] - lo_[i]) * q) + n * (1.2 * math.sin(q * PI) - .10 * l * t[i] ** 2 * (k == 0) + .5 * (-1) ** i) for q in np.linspace(0, 1, 5)] for i in range(7)])

            def memb(P, N, r=r, d=d, f=f, l=l, w=w):
                x, y_ = (P - r) @ d / l, (P - r) @ f / w
                c = mel(A3(.95, .62, .24), A3(.94, .88, .74), sstep(.1, .75, x))
                return mel(c, A3(.42, .16, .035), sstep(.75, 1.0, np.abs(np.sin(x * 9 + y_ * 3))) * .55)
            o.append(drap(G, .45, "peint_aile", memb, .22, 14))
            B = [r + d * l * t[i] + f * hi_[i] + n * (.3 - .10 * l * t[i] ** 2 * (k == 0)) for i in range(7)]
            o.append(net(tube(B, [1.0, .95, .85, .7, .55, .4, .1], 4, M["cuivre_m"]), 24))
            for y0, y1, t1 in ((-.15, -.55, .80), (.10, -.95, .52)):
                A, B_ = r + f * y0 * w * .3, r + d * l * t1 + f * y1 * w + n * (.6 - .10 * l * t1 ** 2 * (k == 0))
                o.append(net(tube([A + n * .4, (A + B_) / 2 + n * 1.3, B_], [.6, .5, .2], 3, M["cuivre_m"]), 24))
    o.append(net(tube([(4.5 + 1.2 * math.cos(a), 7.6 * math.sin(a), 7.2 * math.cos(a)) for a in np.linspace(0, TAU, 11)], [.9] * 11, 4, M["equipe_l"]), 30))
    fin60(o, "Abeille", 4000)


# ================================================================== 42 Ferreol : voie piegee
def piegerail():
    debut(1.0)
    peinte("peint_boisr", .85, edge=1.3, ao=8, bump=.6, streak=(.16, 1, 1), genre="bois")
    lueur("phare", (1.0, .76, .24), .95)
    mk("fer_l", (.060, .062, .072), .46, .75, lo=.35, hi=2.6, edge=2.2, ao=8, genre="metal")
    mk("rail", (.170, .160, .165), .34, .9, lo=.35, hi=2.2, edge=2.2, ao=7, genre="metal")
    mk("ballast", (.150, .140, .150), .95, lo=.45, hi=1.8, edge=1.3, ao=6, genre="pierre")
    mk("jaune_f", (.640, .330, .024), .55, lo=.4, hi=1.5, edge=1.7, ao=6, genre="metal")
    g = np.random.default_rng(3)
    T = Tas()
    for i, x in enumerate((-38, -13, 13, 38)):                   # traverses fendues, une cassee
        c = mel(A3(.20, .105, .055), A3(.085, .050, .036), g.random())
        if i == 2:
            T.pave((x, 26, 5), (7.5, 21, 5), c, 1.8, i, (3, 0, 5), .8, coins=.5).pave((x + 3, -25, 4.5), (7.2, 22, 5), c, 1.8, i + 9, (-4, 0, -8), .8, coins=.5)
        else:
            T.pave((x, g.normal() * 2, 5), (7.5, 47 + g.uniform(-3, 3), 5), c, 1.8, i, (g.normal(), 0, g.normal() * 2.4), .7, coins=.4)
    o = [T.fin("peint_boisr", 12, "traverses")]
    o.append(cailloux(15, 30, 58, (7, 12), "ballast", 4))
    # deux rails rompus : leurs quatre bouts se redressent et se referment en griffes sur la lanterne
    sec = [(-5.2, 0), (-5.2, 1.6), (-1.3, 2.9), (-1.1, 7.0), (-3.0, 8.0), (-3.0, 10.8), (3.0, 10.8), (3.0, 8.0), (1.1, 7.0), (1.3, 2.9), (5.2, 1.6), (5.2, 0)]
    for s in (1, -1):
        for d in (1, -1):
            P = spline([(-4 * d, s * 27, 10), (26 * d, s * 27, 10), (46 * d, s * 27, 12), (60 * d, s * 25, 26), (54 * d, s * 20, 45), (38 * d, s * 13, 53)], 10)
            Tn = unit(np.gradient(P, axis=0))
            V = []
            for i in range(len(P)):
                h = unit(A3(0, 0, 1) - Tn[i] * Tn[i][2]) if abs(Tn[i][2]) < .97 else unit(A3(-d, 0, 0))
                if i > 4:
                    h = unit(np.cross(Tn[i], (0, -d, 0)))
                    h = h if h @ A3(-d, 0, 1) > 0 else -h
                y = np.cross(Tn[i], h)
                k = np.interp(i, [0, 6, 8, 9], [1, .95, .72, .20])
                V += [P[i] + y * a * k + h * (b - 5) * k for a, b in sec]
            m = len(sec)
            F = [(i * m + j_, i * m + (j_ + 1) % m, (i + 1) * m + (j_ + 1) % m, (i + 1) * m + j_) for i in range(len(P) - 1) for j_ in range(m)] + [tuple(range(m)), tuple(range((len(P) - 1) * m, len(P) * m))[::-1]]
            q = mesh("rail", V, F, M["rail"])
            bpy_normales(q)
            o.append(fige(net(q, 18)))
            for x in (13, 38):                                   # tirefonds
                o.append(tour([(3.4, 0), (3.4, 2.4), (1.6, 4.0), (.01, 4.0)], 6, "fer_l", c=(x * d, s * 34, 10), angle=20, cap=False))
    # au milieu : le phare de sa locomotive, monte sur ressort, sert de plateau
    o.append(tour([(21, 8), (21, 12), (17, 14), (15, 14)], 14, "fer_l", angle=18))
    o.append(helice((0, 0, 13), (0, 0, 20), [13, 12], 2.0, 1.5, "acier", 1, 0, 20, 4))
    o.append(tour([(8, 17), (14, 19), (17.5, 24), (17.5, 30), (19.6, 31), (19.6, 34.6), (16.0, 35.6), (14.6, 32)], 14, "laiton", angle=18, cap=False))
    o.append(tour([(15.4, 31), (13.5, 33.5), (8, 36.6), (.01, 37.6)], 14, "phare", angle=0, cap=False))
    for a in (40, 130):
        o.append(place(net(tube([(-17.5, 0, 34), (-10, 0, 38), (0, 0, 40), (10, 0, 38), (17.5, 0, 34)], [1.3] * 5, 4, M["fer_l"]), 24), r=(0, 0, a)))
    a = np.arange(8) * TAU / 8 + .2
    o.append(rivets_(cercle(a) * 19.4 + (0, 0, 32.8), cercle(a), 1.5, "or_p", 5))
    # chasse-pierres : deux machoires dentees jaunes qui barrent la voie
    for d in (1, -1):
        for k in range(5):
            y = (k - 2) * 9.4
            o.append(losange([(20 * d, y * .8, 12), (30 * d, y, 21), (27 * d, y * .92, 34 + 3 * (k % 2))], [3.4, 3.2, .1], [1.8, 1.4, .1], "jaune_f" if k % 2 else "acier", (0, 1, 0)))
        o.append(tuyau([(21 * d, -22, 12), (25 * d, 0, 12.5), (21 * d, 22, 12)], 2.8, "fer_l", 5, 5))
    # levier d'aiguillage, plaque numerotee, chaine
    o.append(tuyau([(-13, 40, 9), (-15, 47, 24), (-17, 52, 40)], [1.8, 1.5, 1.4], "fer_l", 5, 4))
    o.append(boule((-17.3, 52.8, 43), 3.8, "equipe_l", 1))
    o.append(vers(tour([(7, 0), (7.4, 1.4), (5.6, 1.8), (5.2, 1.0), (.01, 1.2)], 8, "laiton", angle=20, cap=False), (.2, .9, .5), (-13, 41, 12)))
    o += maillons([(17, 14, 18), (30, 38, 14), (44, 46, 4), (60, 44, 2.2)], 2.6, .9, "fer_l", 6)
    fin60(o, "PiegeRail", 4000, VUES_S, True)


# ================================================================== 43 Calixte : fleche et oiseau de verre
V0, V1, V2, V3 = A3(.010, .070, .200), A3(.030, .300, .560), A3(.220, .700, .900), A3(.840, .970, 1.0)


def verres():
    peinte("peint_verre", .08, .0, lueur_=True, edge=2.6, ao=5, bump=.05, lo=.70, hi=1.40, genre=None)
    mk("plomb", (.110, .125, .165), .34, .9, lo=.4, hi=2.6, edge=2.2, ao=4, genre=None)


def eclat(C, W, E, u=(0, 1, 0), k=0.0, a=.22, b=V1):
    """Eclat de verre : coeur bleu profond, bords et pointe presque blancs."""
    return losange(C, W, E, "peint_verre", u, lambda t, s: np.r_[mel(mel(V0, b, .35 + .5 * t), V3 if s else V2, (.75 if s else .15) + .25 * t * (1 - k)), a * (.4 + .6 * t)], 9)


def flecheverre():
    debut(.15)
    verres()
    o = []
    # fer taille en quatre lames, garde en eclats
    o.append(eclat([(24, 0, 0), (31, 0, 0), (40, 0, 0), (62, 0, 0)], [2.2, 9.5, 7.4, 0], [2.2, 4.4, 3.4, 0]))
    o.append(eclat([(25, 0, 0), (32, 0, 0), (42, 0, 0), (56, 0, 0)], [2.0, 6.4, 4.6, 0], [1.4, 2.2, 1.6, 0], (0, 0, 1)))
    for s in (1, -1):
        o.append(eclat([(31, s * 5, 0), (25, s * 11, .5), (15, s * 14.5, 1)], [2.6, 2.8, 0], [1.3, 1.2, 0], (1, 0, 0)))
        o.append(eclat([(30, 0, s * 3), (25, 0, s * 7), (18, 0, s * 9)], [1.8, 1.8, 0], [1.0, .9, 0], (1, 0, 0)))
    # hampe : baguette de verre a pans, deux filets d'acier torsades
    n = 9
    P = np.stack([np.linspace(26, -40, n), 0 * np.arange(n), 0 * np.arange(n)], 1)
    q = net(tube(P, [2.5, 1.9, 2.2, 1.8, 2.1, 1.8, 2.1, 1.9, 2.4], 5, M["peint_verre"]), 10)
    o.append(teint(q, lambda P, N: mel(V1, V3, sstep(-.1, .8, N[:, 2])), .18))
    for ph in (0, PI):
        o.append(helice((23, 0, 0), (-38, 0, 0), 2.4, 3.2, .62, "plomb", 1, ph, 24, 3))
    for x, r in ((25, 3.8), (-14, 3.2), (-37, 3.4)):
        o.append(tx([(r * .8, x - 2.2), (r, x - 1.3), (r, x + 1.3), (r * .8, x + 2.2)], 7, "plomb", angle=20))
    # empennage : trois rangs d'eclats
    for j_, a in enumerate((90, 210, 330)):
        e = A3(0, math.cos(math.radians(a - 90)), math.sin(math.radians(a - 90)))
        for i in range(3):
            c = A3(-16 - 8.0 * i, 0, 0) + e * 1.6
            l = 19 - 1.5 * i
            o.append(eclat([c, c + A3(-l * .45, 0, 0) + e * 7.5, c + A3(-l, 0, 0) + e * 12.5], [2.4, 3.4, 0], [.8, .8, 0], e, .3))
    for p, r in (((-46, 5, 3), 2.0), ((-53, -3, -2), 1.5), ((-60, 2, 2), 1.1)):      # poussiere de verre dans le sillage
        p = A3(*p)
        o.append(eclat([p + (r * 1.8, 0, 0), p, p - (r * 2.6, 0, 0)], [0, r, 0], [0, r * .8, 0]))
    fin60(o, "FlecheVerre", 2500)


def oiseauverre():
    debut(.15)
    verres()
    LIL, CY = A3(.300, .240, .640), A3(.040, .460, .600)
    o = []
    # corps : trois gemmes serties bout a bout
    o.append(eclat([(-18, 0, 0), (-4, 0, 0), (9, 0, 1), (19, 0, 4)], [1.0, 7.8, 7.0, 2.4], [1.0, 7.0, 6.4, 2.4]))
    o.append(eclat([(16, 0, 3), (22, 0, 6.4), (29, 0, 7.4), (43, 0, 5.4)], [2.4, 4.8, 3.6, 0], [2.4, 4.6, 3.0, 0]))
    for s in (1, -1):
        o.append(boule((25.6, s * 3.6, 8.0), 1.3, "plomb", 1))
    for x, z, r in ((17, 3.6, 3.6), (-14, 0, 3.6)):
        o.append(tx([(r * .8, x - 1.6), (r, x - .8), (r, x + .8), (r * .8, x + 1.6)], 7, "plomb", c=(0, 0, z), angle=20))
    o.append(eclat([(21, 0, 9), (14, 0, 15), (5, 0, 18)], [1.6, 1.8, 0], [.9, .8, 0], (1, 0, .3)))
    # ailes de vitrail : bras de plomb, grandes lames de verre entre deux filets
    for s in (1, -1):
        E, C_, W = A3(9, s * 5, 4), A3(17, s * 24, 15), A3(9, s * 43, 19)
        o.append(net(tube(spline([E, C_, W], 6), [2.6, 2.4, 2.4, 2.0, 1.7, .6], 5, M["plomb"]), 24))
        for i in range(8):
            u = i / 7
            c = E + (C_ - E) * u * 2 if u < .5 else C_ + (W - C_) * (u * 2 - 1)
            d = unit(A3(-1.0 + .72 * u ** 1.6, s * (.10 + .86 * u ** 1.4), .04 + .20 * u))
            l = (24, 26, 27, 27, 28, 31, 33, 31)[i]
            w = unit(np.cross((0, 0, 1), d))
            o.append(eclat([c, c + d * l * .30 + (0, 0, .8), c + d * l * .68 + (0, 0, 1.0), c + d * l + (0, 0, 2.5)], [1.2, 3.7, 3.2, 0], [.9, 1.5, 1.1, 0], w, .1, .24, (V1, CY, LIL, V1, CY, V1, LIL, V1)[i]))
            if i % 2:
                a, b = c + d * 1 + w * 3.4, c + d * l * .74 + w * 3.4 + (0, 0, 1.2)
                o.append(net(tube([a, (a + b) / 2 + (0, 0, .8), b], [.75, .65, .2], 3, M["plomb"]), 24))
        o.append(eclat([E + (4, 0, 2), (C_ + E) / 2 + (6, 0, 4), C_ + (3, 0, 2)], [.6, 2.6, .2], [.6, 1.2, .2], (1, 0, 0), .2))
    for i in range(5):                                           # queue
        a = (i - 2) * .25
        d = unit(A3(-math.cos(a), math.sin(a), .06))
        c = A3(-14, a * 3, 0)
        l = 33 - 5 * abs(i - 2)
        o.append(eclat([c, c + d * l * .55, c + d * l], [1.0, 3.2, 0], [.8, 1.2, 0], unit(np.cross((0, 0, 1), d)), .1, .22, (LIL, V1, CY, V1, LIL)[i]))
    fin60(o, "OiseauVerre", 2500, sol=False)


def damier(L, mat, relief=.0):
    """Cases de couleur a bord net : L = [(quatre coins dans le sens direct vus de dehors, couleur)]."""
    V, F, C = [], [], []
    for q, c in L:
        q = [np.asarray(p, float) for p in q]
        n = unit(np.cross(q[1] - q[0], q[2] - q[0]))
        k = len(V)
        V += [p + n * relief * (i % 2) for i, p in enumerate(q)]
        F.append(tuple(range(k, k + len(q))))
        C += [(*c, 0)] * len(q)
    o = mesh("damier", V, F, M[mat])
    set_col(o, "peint", np.array(C, np.float32))
    return net(o, 10)


def eclair_(A, B, r, mat, seed=1, n=6, amp=.16):
    """Trait de foudre brise."""
    g = np.random.default_rng(seed)
    A, B = np.asarray(A, float), np.asarray(B, float)
    d = B - A
    l = np.linalg.norm(d)
    u = unit(np.cross(d, (.2, .3, .9)))
    w = np.cross(unit(d), u)
    P = [A + d * i / (n - 1) + (u * g.uniform(-1, 1) + w * g.uniform(-1, 1)) * l * amp * (0 < i < n - 1) * (1 if i % 2 else -.6) for i in range(n)]
    return net(tube(P, r * np.interp(np.linspace(0, 1, n), [0, .3, 1], [.7, 1, .05]), 3, M[mat]), 0)


# ================================================================== 44 Rhodia : pince a ours de forge
def pinceours():
    debut(1.1)
    peinte("peint_tole", .50, .35, lueur_=True, edge=2.0, ao=8, bump=.3, genre="metal")
    peinte("peint_dent", .34, .8, lueur_=True, edge=2.0, ao=5, bump=.2, genre=None)
    mk("fer_n", (.052, .050, .058), .46, .75, lo=.35, hi=2.8, edge=2.2, ao=8, genre="metal")
    lueur("braise", (1.0, .24, .020), .85)
    RG, RG2 = A3(.480, .040, .018), A3(.170, .016, .014)
    R, el = 44.0, math.radians(38)
    o = []
    for s in (1, -1):
        U = A3(s * math.cos(el), 0, math.sin(el))                # direction de l'arc, au plus loin de la charniere
        N = A3(-s * math.sin(el), 0, math.cos(el))
        P = lambda b, k=1.0, h=0.0: A3(0, 0, 10) + U * math.cos(b) * R * k * 1.05 + A3(0, 1, 0) * math.sin(b) * R * k + N * h
        B = np.linspace(-PI / 2, PI / 2, 13)
        V = []
        for b in B:                                              # machoire en fer plat, bord superieur epais
            for k, h in ((1.0, -4.5), (1.065, -4.0), (1.075, 4.4), (1.0, 5.4), (.955, 4.2), (.955, -4.0)):
                V.append(P(b, k, h))
        F = [(i * 6 + j_, i * 6 + (j_ + 1) % 6, i * 6 + 6 + (j_ + 1) % 6, i * 6 + 6 + j_) for i in range(12) for j_ in range(6)] + [tuple(range(6)), tuple(range(72, 78))[::-1]]
        q = mesh("machoire", V, F, M["fer_n"])
        bpy_normales(q)
        o.append(net(q, 20))
        for i, b in enumerate(np.linspace(-1.20, 1.20, 7)):      # crocs chauffes a blanc
            e = (P(b, 1, 0) - A3(0, 0, 10)) / R
            l = 21 if i % 2 == (s > 0) else 14
            t = unit(A3(0, math.cos(b), 0) - U * math.sin(b))
            d = unit(N - e * .30)
            c = P(b, 1.0, 2.5)
            o.append(losange([c - N * 2, c + d * l * .30, c + d * l * .66 - e * 1.0, c + d * l - e * 3.5], [4.6, 4.4, 2.6, 0], [2.6, 2.4, 1.5, 0], "peint_dent", t, lambda x, bo: np.r_[mel(mel(A3(.16, .15, .17), A3(.42, .40, .42), bo), A3(1.0, .30, .03), sstep(.45, .95, x)), .75 * sstep(.5, 1.0, x)]))
        for b0, b1 in ((-1.22, -.46), (-.36, .36), (.46, 1.22)):      # toles rouges rivetees sur l'exterieur
            G = np.array([[P(b, 1.085 + .03 * math.sin(math.pi * (h + 7) / 12), h) for b in np.linspace(b0, b1, 5)] for h in (-9.5, -4, 1.5, 5.2)])
            G[0, 1::2] += -N * 2.6
            o.append(drap(G, 1.5, "peint_tole", lambda Q, W: mel(mel(RG, RG2, sstep(-.05, .30, fbm(Q / 9, 3, 3))), A3(.30, .27, .27), sstep(.24, .34, fbm(Q / 5 + 7, 3, 8)) * .9), 0, 18))
            Q = [P(b, 1.115, 2.6) for b in np.linspace(b0 + .08, b1 - .08, 3)]
            o.append(rivets_(Q, [(q_ - A3(0, 0, 10)) * (1, 1, .6) for q_ in Q], 1.7, "cuivre", 5))
    # bati, charnieres, ressorts a lames
    o.append(net(poutre([(0, -56, 5), (0, 0, 4), (0, 56, 5)], [6.5, 8, 6.5], [3.4, 3.4, 3.4], "fer_n", (0, 0, 1), 5, 4, 4, 30), 20))
    o.append(net(poutre([(-34, 0, 3), (0, 0, 3.6), (34, 0, 3)], [5, 6, 5], [2.6, 3, 2.6], "fer_n", (0, 0, 1), 5, 4, 4, 30), 20))
    for s in (1, -1):
        o.append(tour([(5.2, 0), (5.6, 2), (4.4, 15), (5.4, 17), (3.2, 20), (.01, 20.4)], 8, "cuivre", c=(0, s * 45, 3), angle=20, cap=False))
        for z0, z1, e in ((4.5, 3.5, 0), (15.5, 19.5, 4)):
            G = np.array([[(x * (1 - .35 * abs(t - .55)), s * (46 + 30 * t), z0 + (z1 - z0) * math.sin(t * PI * .5) + e * math.sin(t * PI)) for x in (-8.5, 0, 8.5)] for t in np.linspace(0, 1, 5)])
            o.append(drap(G, 2.0, "acier" if e else "fer_n", angle=20))
        o.append(tx([(4.2, -9.5), (4.8, -8), (4.8, 8), (4.2, 9.5)], 7, "fer_n", c=(0, s * 77, 11.5), angle=20))
        o.append(helice((-7, s * 77, 11.5), (7, s * 77, 11.5), 6.6, 3, 1.5, "acier", 1, 0, 19, 4))
    # plateau : tole rouge frappee d'une patte, braise dessous
    o.append(tour([(17.5, 5), (18.5, 7), (17.8, 9), (15, 9.4)], 12, "braise", angle=0, cap=False))
    o.append(tour([(16.5, 9.2), (19.5, 11), (19.5, 13.2), (17.4, 14.2), (.01, 14.8)], 12, "fer_n", angle=18, cap=False))
    q = tour([(16.4, 13.6), (15.8, 15.6), (.01, 16.4)], 12, "peint_tole", angle=18, cap=False)
    o.append(teint(q, lambda Q, W: mel(RG * 1.15, RG2, sstep(-.05, .30, fbm(Q / 7, 3, 5)))))
    pa = [plaque([(-5.4, -4.6), (0, -6.4), (5.4, -4.6), (5.0, .4), (0, 2.6), (-5.0, .4)], .9, "cuivre", b=.18)]
    for k in range(4):
        a = (k - 1.5) * .42
        c = A3(math.sin(a) * 9.4, math.cos(a) * 9.4 - 3.0, 0)
        pa.append(place(plaque([(-1.7, -2.2), (1.7, -2.2), (1.3, 1.0), (0, 4.6), (-1.3, 1.0)], .9, "cuivre", b=.18), c, (0, 0, -math.degrees(a))))
    o += tourne(pa, (-1.5, 0, 17.0), (0, 0, -90))
    # piquet et chaine
    o += maillons([(18, 6, 6), (36, 18, 3), (52, 16, 2.6), (62, 30, 2.6)], 3.0, 1.0, "fer_n", 6)
    o.append(tour([(.4, -2), (2.8, 8), (3.4, 17), (5.0, 18), (5.0, 21), (.01, 22)], 6, "acier", r=(8, 14, 0), c=(62, 30, 0), angle=20, cap=False))
    o.append(haillon([(0, 46, 20), (4, 52, 24), (9, 56, 17), (12, 59, 8)], 3.6, "equipe", 5, 6, (1, 0, 0), .5))
    fin60(o, "PinceOurs", 4000, VUES_S, True, garde=("machoire",))


# ================================================================== 45 Tomoe : eventail de lames
def eventaillame():
    debut(.45)
    peinte("peint_soie", .80, edge=1.0, ao=4, bump=.2, streak=(1, 1, .4), genre="tissu")
    mk("laque", (.022, .016, .020), .24, .1, lo=.5, hi=4.0, edge=2.0, ao=4, genre=None)
    mk("lame_e", (.420, .440, .500), .24, .95, lo=.38, hi=1.7, edge=2.4, ao=4, genre="metal")
    n, av = 11, math.radians(210)
    A = np.linspace(-av / 2, av / 2, n)
    X0 = A3(-19, 0, 3.2)
    o = []
    for i, a in enumerate(A):
        d = polaire(a)
        t = polaire(a + PI / 2)
        k = 1.0 - .10 * abs(i - 5) / 5
        o.append(losange([X0 + d * 9, X0 + d * 27, X0 + d * 44 * k, X0 + d * 51 * k, X0 + d * 65 * k], [1.5, 2.6, 5.2, 5.8, 0], [1.2, 1.7, 1.8, 1.5, 0], "lame_e", t))
        o.append(losange([X0 + d * 30 + (0, 0, 1.4), X0 + d * 38 * k + (0, 0, 1.6), X0 + d * 53 * k + (0, 0, 1.0)], [1.7, 2.1, 0], [.7, .7, 0], "or_p", t))
    # soie plissee entre les brins : cinabre, soleil noir, filet d'or
    m = 2 * n - 1
    B = np.linspace(A[0], A[-1], m)
    G = np.array([[X0 + polaire(b, r * (1 - .06 * abs(b) / 1.8), (2.3 if j_ % 2 else -.7) * (r / 40)) for j_, b in enumerate(B)] for r in (12, 24, 33, 37, 41.5)])

    def soie(P, N):
        r, a = np.hypot(P[:, 0] - X0[0], P[:, 1]), np.arctan2(P[:, 1], P[:, 0] - X0[0])
        c = mel(A3(.62, .050, .018), A3(.80, .120, .030), sstep(16, 34, r))
        c = mel(c, A3(.050, .018, .030), sstep(22.5, 21.0, r))
        return mel(c, A3(.80, .46, .10), sstep(39.5, 41, r))
    o.append(drap(G, .9, "peint_soie", soie, 0, 10))
    b = np.linspace(A[0], A[-1], 17)
    o.append(net(tube(X0 + np.array([polaire(x, 25.5, 2.2) for x in b]), [.9] * 17, 4, M["or_p"]), 30))
    for i in (0, n - 1):                                         # panaches laques : ils ferment l'eventail
        d, t = polaire(A[i]), polaire(A[i] + PI / 2)
        o.append(losange([X0 + d * 2 + (0, 0, .4), X0 + d * 20 + (0, 0, .6), X0 + d * 40 + (0, 0, .4), X0 + d * 46], [3.0, 3.8, 3.0, .4], [2.6, 2.8, 2.2, .3], "laque", t))
        for r in (12, 24, 36):
            o += vers([tour([(1.5, 0), (1.3, .9), (.01, 1.3)], 6, "or_p", angle=20, cap=False)], (0, 0, 1), X0 + d * r + (0, 0, 2.6))
    o.append(tour([(5.8, -2.6), (6.6, -1.6), (6.6, 2.8), (5.2, 4.0), (3.4, 4.2)], 12, "or_p", c=X0, angle=20))
    o.append(tour([(3.6, 3.8), (2.8, 5.4), (.01, 6.2)], 8, "equipe_l", c=X0, angle=16, cap=False))
    # poignee et gland
    o.append(net(tube([X0 - (4, 0, 0), X0 - (12, 0, 0), X0 - (20, 0, 0)], [2.6, 3.0, 2.4], 6, M["laque"]), 24))
    for x in (7.5, 12.5, 17.5):
        o.append(tx([(2.8, -.9), (3.7, -.5), (3.7, .5), (2.8, .9)], 7, "filrouge", c=X0 - (x, 0, 0), angle=20, cap=False))
    o.append(tx([(.01, -2.4), (3.6, -1.6), (3.6, 1.2), (2.4, 2.2)], 7, "or_p", c=X0 - (21, 0, 0), angle=20, cap=False))
    for k, (y, l) in enumerate(((7, 13), (-4, 16))):
        o.append(haillon([X0 - (22, 0, 0), X0 - (27, y * .4, .6), X0 - (24 + l * .5, y, 1.0), X0 - (22 + l, y * 1.5, .2)], 2.2, "filrouge", 4 + k, 6, (0, 1, 0), .4, 0.0))
    z = min(float(getV(q)[:, 2].min()) for q in o)
    tourne(o, (0, 0, .2 - z))
    fin60(o, "EventailLame", 2500)


# ================================================================== 46 Basile : piquant de herisson
def piquant():
    debut(.6)
    peinte("peint_corne", .55, lueur_=True, edge=1.4, ao=5, bump=.5, streak=(.15, 1, 1), lo=.62, hi=1.25, genre="bois")
    feux()
    CR, BR, NO = A3(.80, .64, .40), A3(.230, .095, .036), A3(.045, .024, .020)

    def bandes(L, x0):
        def f(P, N):
            x = (P[:, 0] - x0) / L + .030 * np.sin(np.arctan2(P[:, 1], P[:, 2]) * 3 + x0) + .02 * fbm(P / 3, 2, 3)
            c = mel(BR, CR, sstep(.18, .22, x) * sstep(.42, .38, x))
            c = mel(c, CR, sstep(.55, .59, x) * sstep(.74, .70, x))
            return mel(c, NO, sstep(.84, .90, x))
        return f
    o = []
    for (A, B, r, sd) in (((-26, 0, 0), (52, 0, 0), 4.6, 1), ((-24, 4.4, -2.4), (32, 8.5, -4.0), 3.0, 2), ((-24, -4.2, -2.6), (26, -9.0, -3.4), 2.8, 3), ((-24, .4, 4.4), (22, 2.0, 9.0), 2.6, 4)):
        A, B = A3(*A), A3(*B)
        L = B[0] - A[0]
        n = 13 if sd == 1 else 9
        t = np.linspace(0, 1, n)
        P = A + (B - A) * t[:, None] + A3(0, 0, 1) * (np.sin(t * PI) * L * .02 * (1 if sd == 1 else 2))[:, None]
        R = r * np.interp(t, [0, .10, .35, .62, .84, .95, 1], [.55, .92, 1.0, .82, .50, .22, .02]) * (1 + .05 * (np.arange(n) % 2))
        o.append(teint(net(tube(P, R, 7 if sd == 1 else 5, M["peint_corne"]), 20), bandes(L, A[0])))
        if sd == 1:                                              # barbillons couches vers l'arriere
            for i in range(9):
                a = i * 2.4
                x = 47 - i * 3.0
                rr = float(np.interp((x - A[0]) / L, t, R))
                e = A3(0, math.cos(a), math.sin(a))
                o.append(losange([A3(x + 2, 0, .4) + e * rr * .6, A3(x - 3, 0, .4) + e * (rr + 1.6), A3(x - 7.5, 0, .4) + e * (rr + 4.0)], [1.2, 1.1, 0], [.8, .7, 0], "peint_corne", np.cross((1, 0, 0), e), lambda k, b: mel(NO, CR, k)))
    # bague de laiton du tromblon, laniere, poils rudes
    o.append(tx([(7.4, -24.5), (8.6, -23), (8.6, -18), (7.6, -16.6), (6.0, -16.4)], 9, "laiton", angle=20, cap=False))
    a = np.arange(5) * TAU / 5 + .3
    o.append(rivets_(np.stack([0 * a - 20.5, np.cos(a) * 8.5, np.sin(a) * 8.5], 1), np.stack([0 * a, np.cos(a), np.sin(a)], 1), 1.4, "or_p", 5))
    o.append(helice((-14, 0, 0), (-7, 0, 0), [7.0, 6.6], 2.2, 1.2, "cuir", 1, 0, 16, 4))
    for i in range(11):
        a = i * 2.4
        e = A3(0, math.cos(a), math.sin(a))
        l = 12 + 7 * ((i * 7) % 5) / 5
        o.append(losange([A3(-23, 0, 0) + e * 4.6, A3(-23 - l * .5, 0, 0) + e * (6.2 + i % 3), A3(-23 - l, 0, 0) + e * (7.5 + 1.4 * (i % 3))], [1.7, 1.5, 0], [1.0, .8, 0], "peint_corne", np.cross((1, 0, 0), e), lambda k, b: mel(BR * .8, CR, sstep(.3, 1, k))))
    o += flamme((-27, 0, 0), 20, 4.6, d=(-1, 0, 0), n=4, seed=4)
    tourne(o, (-7, 0, 0))
    fin60(o, "Piquant", 2500)


# ================================================================== 48 Kwame : javelot de fer tors
def javelotfer():
    debut(.9)
    mk("fer_f", (.105, .100, .118), .42, .85, lo=.36, hi=2.6, edge=2.4, ao=6, genre="metal")
    mk("fer_b", (.165, .165, .200), .36, .85, lo=.36, hi=2.3, edge=2.4, ao=5, genre="metal")
    mk("indigo", (.030, .036, .230), .85, lo=.45, hi=2.0, edge=1.2, ao=5, genre="tissu")
    lueur("foudre", (.70, .84, 1.0), .95)
    o = []
    # fer de lance martele : feuille a gorge, deux barbes rabattues, oeil ouvert
    o.append(losange([(30, 0, 0), (37, 0, 0), (45, 0, 0), (58, 0, 0), (80, 0, 0)], [2.4, 9.6, 10.4, 6.4, 0], [2.6, 3.2, 3.0, 2.2, 0], "fer_b"))
    for s in (1, -1):
        o.append(losange([(40, s * 7, 0), (32, s * 13.5, 0), (20, s * 16.5, 0)], [3.2, 2.6, 0], [1.8, 1.6, 0], "fer_b", (1, 0, 0)))
        o.append(net(pointe([(30, s * 1.5, 0), (24, s * 7, 0), (17, s * 6, 0), (18, s * 2.2, 0)], 1.8, .8, "fer_f", 7, 4), 20))
        o.append(losange([(44, s * 1.2, 2.3), (54, s * 1.0, 1.9), (66, 0, 1.3)], [1.0, .9, 0], [.7, .6, 0], "foudre"))
    # hampe : deux barres carrees tordues a chaud
    for ph in (0, PI):
        o.append(helice((30, 0, 0), (-58, 0, 0), [2.1, 2.0, 1.8], 5.0, 2.0, "fer_f", 1, ph, 32, 4))
    for x, r in ((29, 4.6), (6, 4.2), (-20, 4.0), (-56, 4.2)):
        o.append(tx([(r * .8, x - 2.4), (r, x - 1.4), (r, x + 1.4), (r * .8, x + 2.4)], 6, "fer_b", angle=20))
    for i in range(6):                                           # poignee d'etoffe indigo croisee
        x = 2.4 - i * 3.9
        q = tx([(3.4, -2.1), (4.3, -1.0), (4.3, 1.0), (3.4, 2.1)], 7, "indigo", angle=24, cap=False)
        V = getV(q)
        V[:, 0] += V[:, 1] * (.45 if i % 2 else -.45)
        setV(q, V)
        o.append(place(q, (x, 0, 0)))
    for i, (y, z, l, m) in enumerate(((5, 3, 34, "indigo"), (-6, 1, 27, "equipe"), (2, -5, 21, "indigo"))):
        o.append(haillon([(-20, y * .4, z * .4), (-27, y, z), (-22 - l * .55, y * 1.7, z * .6), (-22 - l, y * 1.4, z * 1.5)], 3.6, m, 3 + i, 6, (0, 1, .2), .4))
    o.append(tx([(2.6, -58), (5.4, -61), (6.2, -65), (4.4, -69), (1.6, -74), (.01, -79)], 6, "fer_f", angle=16, cap=False))
    o.append(net(tube([(-65 + 6.0 * math.cos(a) * .4, 7.6 * math.cos(a), 7.6 * math.sin(a)) for a in np.linspace(0, TAU, 9)], [1.1] * 9, 4, M["fer_b"]), 24))
    # etincelles blanches qui courent du fer a la hampe
    for i, (A, B) in enumerate((((60, 5, 1), (28, 15, 6)), ((52, -8, 2), (18, -19, 3)), ((36, 4, 6), (8, 8, 9)), ((-34, 3, 3), (-62, 11, 7)), ((44, 0, -4), (20, -6, -11)))):
        o.append(eclair_(A, B, 1.25, "foudre", i + 2, 6, .17))
    fin60(o, "JavelotFer", 2500)


# ================================================================== 49 Lazare : cercueil lance comme un traineau
def cercueil():
    debut(.9)
    peinte("peint_boisb", .55, lueur_=False, edge=1.8, ao=14, bump=.5, streak=(.10, 1, 1), genre="bois")
    mk("ferron", (.052, .050, .060), .42, .8, lo=.36, hi=2.8, edge=2.3, ao=8, genre="metal")
    mk("laiton_l", (.440, .250, .075), .34, .9, lo=.36, hi=1.9, edge=2.2, ao=7, genre="metal")
    lueur("sang", (1.0, .045, .035), .80)
    mk("velours", (.260, .010, .022), .95, lo=.4, hi=1.8, edge=1.0, ao=6, genre=None)
    # contour : tete etroite vers l'avant, epaules, pieds
    C_ = np.array([(104, 0), (104, 22), (52, 41), (-104, 25), (-104, 0)], float)
    H6 = np.array([(104, 22), (52, 41), (-104, 25), (-104, -25), (52, -41), (104, -22)], float)

    def anneaux(L, mat, planches=0, ton=A3(.200, .022, .026)):
        """Solide a six pans : L = [(z, retrait lateral)] ; chaque pan est redecoupe en planches."""
        T = Tas()
        g = np.random.default_rng(3)

        def pt(i, j_, u):
            z, k = L[j_]
            p, q = H6[i], H6[(i + 1) % 6]
            m = H6 * (1 - k / np.array([104, 41]))
            return A3(*(m[i] + (m[(i + 1) % 6] - m[i]) * u), z)
        for i in range(6):
            nb = max(1, int(np.linalg.norm(H6[(i + 1) % 6] - H6[i]) / 42)) if planches else 1
            for b in range(nb):
                for j_ in range(len(L) - 1):
                    c = ton * g.uniform(.72, 1.35) * (1, g.uniform(.8, 1.5), 1)
                    q = [pt(i, j_, (b + (.03 if nb > 1 else 0)) / nb), pt(i, j_, (b + (.97 if nb > 1 else 1)) / nb), pt(i, j_ + 1, (b + (.97 if nb > 1 else 1)) / nb), pt(i, j_ + 1, (b + (.03 if nb > 1 else 0)) / nb)]
                    T.ajoute(q, [(0, 1, 2, 3)], c)
        o = mesh("pans", np.concatenate(T.V), T.F, M[mat])
        set_col(o, "peint", np.concatenate(T.C).astype(np.float32))
        N, P = getN(o), getV(o)
        if (N[:, :2] * P[:, :2]).sum() < 0:
            o.data.flip_normals()
        return net(o, 14)

    def socle(z, k, mat, haut=True):
        m = H6 * (1 - k / np.array([104, 41]))
        q = mesh("fond", [(*p, z) for p in m], [tuple(range(6))], M[mat])
        if (getN(q)[0][2] > 0) != haut:
            q.data.flip_normals()
        return net(q, 0)

    def cadre(z0, z1, k0, k1, mat):
        V, n = [], 6
        for z, k in ((z0, k1), (z0, k0), (z1, k0), (z1, k1)):
            V += [(*p, z) for p in H6 * (1 - k / np.array([104, 41]))]
        q = mesh("cadre", V, [(j_ * 6 + i, j_ * 6 + (i + 1) % 6, ((j_ + 1) % 4) * 6 + (i + 1) % 6, ((j_ + 1) % 4) * 6 + i) for j_ in range(4) for i in range(6)], M[mat])
        bpy_normales(q)
        return net(q, 10)
    o = [anneaux([(9, 7), (22, 3.5), (36, 0)], "peint_boisb", 1), socle(9, 7, "ferron", False)]
    o.append(cadre(7, 12, 5, 12, "ferron"))
    o.append(cadre(33, 38, -2.2, 4, "ferron"))
    o.append(anneaux([(37.5, 2.6), (41.5, 2.6)], "sang"))        # la lumiere rouge filtre sous le couvercle
    o.append(cadre(41, 46, -3.2, 5, "laiton_l"))
    o.append(anneaux([(45, 0), (50, 3)], "peint_boisb", 1, A3(.150, .016, .022)))
    # couvercle a deux pentes : planches longues
    T = Tas()
    g = np.random.default_rng(8)
    k3 = H6 * (1 - 3 / np.array([104, 41]))
    for s in (1, -1):
        b = [k3[0], k3[1], k3[2]] if s > 0 else [k3[5], k3[4], k3[3]]
        X = [98, 50, -100]
        for i in range(2):
            for r0, r1 in ((0, .50), (.52, 1.0)):
                A, B = A3(*b[i], 50), A3(*b[i + 1], 50)
                a_, b_ = A3(X[i], 0, 61), A3(X[i + 1], 0, 61 - 3 * i)
                q = [A + (a_ - A) * r0, B + (b_ - B) * r0, B + (b_ - B) * r1, A + (a_ - A) * r1]
                for u0, u1 in (((0, .49), (.5, 1.0)) if i else ((0, 1.0),)):
                    f = lambda u, w: (q[0] + (q[1] - q[0]) * u) * (1 - w) + (q[3] + (q[2] - q[3]) * u) * w
                    T.ajoute([f(u0, 0), f(u1, 0), f(u1, 1), f(u0, 1)], [(0, 1, 2, 3)], A3(.215, .024, .028) * g.uniform(.72, 1.30))
    for x, s_ in ((98, 1), (-100, -1)):
        i = 0 if s_ > 0 else 2
        T.ajoute([A3(*k3[i], 50), A3(*(k3[i] * (1, -1)), 50), A3(x, 0, 61 if s_ > 0 else 58)], [(0, 1, 2)], A3(.14, .016, .02))
    q = mesh("pans", np.concatenate(T.V), T.F, M["peint_boisb"])
    set_col(q, "peint", np.concatenate(T.C).astype(np.float32))
    N = getN(q)
    for f in q.data.polygons:
        if f.normal.z < -.05 or (abs(f.normal.z) < .05 and f.normal.x * f.center.x < 0):
            f.flip()
    o.append(net(q, 8))
    # ferrures en travers, arete de fer, clous
    for x in (72, 22, -34, -84):
        w = float(np.interp(x, [-104, 52, 104], [25, 41, 22]))
        for s in (1, -1):
            zt = float(np.interp(x, [-100, 50, 98], [58, 61, 61]))
            P = [(x, s * (w + 3.4), 12), (x, s * (w + 3.8), 40), (x, s * (w + .5), 51.5), (x, 0, zt + 1.4)]
            G = np.array([[(q_[0] + dx, q_[1], q_[2]) for dx in (-4.2, 4.2)] for q_ in P])
            o.append(drap(G, 1.8, "ferron", angle=12))
            o.append(rivets_([(x, s * (w + 4.6), 18), (x, s * (w + 5.0), 31), (x, s * w * .62, 56.6), (x, s * w * .28, 59.8)], [(0, s, 0), (0, s, 0), (0, s * .3, 1), (0, s * .3, 1)], 2.1, "laiton_l", 5))
    o.append(net(poutre([(100, 0, 61.5), (50, 0, 61.8), (-101, 0, 58.6)], [3.2, 3.4, 3.0], [1.8, 1.8, 1.8], "ferron", (0, 0, 1), 5, 4, 5, 30), 20))
    # fiole de sang sertie sur les epaules, tubes qui courent jusqu'aux orgues
    o += vers([tour([(12.5, 0), (13.5, 2), (12.0, 4.6), (9.4, 5.2)], 10, "laiton_l", angle=20, cap=False), tour([(10.0, 3), (8.6, 7.0), (5, 9.6), (.01, 10.6)], 10, "sang", angle=0, cap=False)], (0, 0, 1), (50, 0, 59))
    for i in range(4):
        e = polaire(i * PI / 2 + PI / 4)
        o.append(net(pointe([A3(50, 0, 60) + e * 13, A3(50, 0, 67) + e * 13.5, A3(50, 0, 72) + e * 6], 2.2, .3, "laiton_l", 5, 4), 20))
    for s in (1, -1):
        o.append(tuyau([(38, s * 6, 63), (16, s * 17, 60), (-20, s * 15, 58), (-56, s * 12, 57), (-80, s * 13, 60)], 2.0, "sang", 5, 9))
        for x in (6, -48):
            o.append(boule((x, s * 15.6, 58.5), 3.0, "laiton_l", 1, 18))
        for x in (30, -20, -66):                                 # poignees
            w = float(np.interp(x, [-104, 52, 104], [25, 41, 22])) * .94
            o.append(tuyau([(x - 9, s * (w + 1), 27), (x - 7, s * (w + 7), 22), (x + 7, s * (w + 7), 22), (x + 9, s * (w + 1), 27)], 1.6, "laiton_l", 5, 6))
        # patins releves devant
        o.append(net(tube(spline([(-100, s * 21, 3), (0, s * 24, 2.6), (74, s * 21, 3), (104, s * 16, 12), (108, s * 13, 25)], 9), [2.6] * 8 + [1.6], 5, M["ferron"]), 22))
    # orgues de laiton a l'arriere : elles crachent la vapeur de sang
    for i, (y, z, l, r) in enumerate(((0, 60, 34, 5.4), (11, 55, 27, 4.4), (-11, 55, 27, 4.4), (20, 46, 20, 3.6), (-20, 46, 20, 3.6))):
        d = unit(A3(-.80, y * .012, .60))
        c = A3(-84, y, z - 6)
        o += vers([tour([(r * .7, 0), (r * .8, l * .1), (r * .8, l * .82), (r * 1.25, l), (r * .95, l), (r * .7, l * .80)], 8, "laiton_l", angle=20, cap=False), tour([(r * .74, l * .84), (.01, l * .84)], 8, "sang", cap=False)], d, c)
    o.append(haillon([(-100, 0, 30), (-112, 3, 26), (-122, -2, 16), (-134, 2, 14)], 9, "equipe", 3, 7, (0, 1, 0), .5))
    fin60(o, "Cercueil", 4000, VUES_S, True)


# ================================================================== 50 Pepin : bille de verre
def bille():
    debut(.25)
    peinte("peint_verre", .06, lueur_=True, edge=1.0, ao=5, bump=.03, lo=.75, hi=1.25, genre=None)
    mk("cuivre_c", (.480, .180, .062), .32, .9, lo=.38, hi=2.0, edge=2.2, ao=4, genre="metal")
    mk("gomme", (.420, .030, .026), .70, lo=.45, hi=1.7, edge=1.2, ao=4, genre=None)
    lueur("reflet", (.90, .97, 1.0), .85)
    R = 10.6
    ax = unit((.35, .25, .90))
    u = unit(np.cross(ax, (1, 0, 0)))
    w = np.cross(ax, u)
    BL, BC, BP, OR = A3(.006, .040, .230), A3(.020, .230, .700), A3(.92, .95, .92), A3(.95, .36, .035)
    o = []
    ns = 12
    for i in range(ns):                                          # voiles torses : chaque fuseau a sa couleur, le bord reste net
        co = (BL, BC, BL, BP, BL, BC, OR, BL, BC, BP, BC, OR)[i]
        V = []
        for x in np.sin(np.linspace(-PI / 2, PI / 2, 9)):
            for k in (0, .5, 1):
                a = (i + k) * TAU / ns - x * 1.7
                V.append((ax * x + (u * math.cos(a) + w * math.sin(a)) * math.sqrt(max(0, 1 - x * x))) * R)
        q = mesh("voile", V, [(j_ * 3 + k, j_ * 3 + k + 1, j_ * 3 + k + 4, j_ * 3 + k + 3) for j_ in range(8) for k in (0, 1)], M["peint_verre"])
        if (getN(q) * getV(q)).sum() < 0:
            q.data.flip_normals()
        L_ = unit((.35, -.35, .85))
        o.append(net(teint(q, lambda P, N, co=co: mel(mel(co * .45, co, sstep(-.7, .3, unit(P) @ L_)), A3(1, 1, 1), .25 * sstep(.6, 1, unit(P) @ L_)), lambda P, N: .10 + .22 * sstep(.2, 1, unit(P)[:, 2]) + .28 * sstep(-.5, -.95, unit(P)[:, 2])), 0))
    for i in range(3):                                           # rubans de verre en relief
        a = (i * 4 + 3.5) * TAU / ns
        P = [(ax * x + (u * math.cos(a - x * 1.7) + w * math.sin(a - x * 1.7)) * math.sqrt(1 - x * x)) * (R + .35) for x in np.linspace(-.86, .86, 9)]
        o.append(teint(net(tube(P, np.array([.1, .8, 1.15, 1.3, 1.35, 1.3, 1.15, .8, .1]) * 1.1, 4, M["peint_verre"]), 20), A3(.95, .97, .92), .25))
    d = unit((.5, -.42, .75))
    o.append(vers(net(place(H.blob((0, 0, 0), (3.4, 2.0, .6), "reflet", sub=1)), 0), d, d * (R + .1), 30))
    for i in range(4):                                           # griffe de cuivre et caoutchouc rouge du lance-pierre
        a = i * TAU / 4 + .4
        e = A3(0, math.cos(a), math.sin(a))
        o.append(net(pointe([A3(-12.5, 0, 0) + e * 3, A3(-9.5, 0, 0) + e * 8.5, A3(-1, 0, 0) + e * 12.0, A3(6.5, 0, 0) + e * 10.4], 2.3, .5, "cuivre_c", 7, 4), 20))
        o.append(boule(A3(6.5, 0, 0) + e * 10.4, 1.6, "cuivre_c", 1, 18))
    o.append(tx([(3.4, -15.4), (4.8, -14.4), (4.8, -12.0), (3.4, -10.6)], 8, "cuivre_c", angle=20))
    o.append(tx([(.01, -18), (2.0, -17.6), (2.4, -15)], 7, "equipe_l", angle=20, cap=False))
    for i, (y, z, l) in enumerate(((4, 3, 17), (-5, 0, 21), (1, -5, 13))):
        P = [(-13, y * .5, z * .5), (-18, y * 1.1, z * 1.1), (-14 - l * .7, y * 1.0, z * 1.6), (-14 - l, y * 1.8, z * 1.2)]
        o.append(haillon(P, 2.0, "gomme", i + 2, 6, (0, 1, .3), .5))
    fin60(o, "Bille", 2500)


# ================================================================== Dague lancee : Noor, Ruadh et Dorian
def dague():
    debut(.8)
    mk("lame_n", (.150, .150, .185), .26, .95, lo=.35, hi=2.4, edge=2.6, ao=4, genre="metal")
    mk("lame_c", (.480, .490, .540), .22, .95, lo=.42, hi=1.6, edge=2.0, ao=3, genre="metal")
    mk("cuir_r", (.120, .034, .030), .80, lo=.45, hi=1.9, edge=1.2, ao=4, genre="cuir")
    o = []
    # lame flamboyante courte : ame noire, tranchants clairs, gouttiere doree
    X = [2, 7, 12, 18, 24, 30, 45]
    o.append(losange([(x, 0, 0) for x in X], [4.6, 6.6, 5.4, 6.6, 5.0, 4.8, 0], [1.1, 1.1, 1.0, .95, .85, .75, 0], "lame_c"))
    o.append(losange([(x, 0, 0) for x in X[:-1]] + [(40, 0, 0)], [3.2, 4.2, 3.2, 4.2, 3.0, 2.6, 0], [1.9, 2.0, 1.9, 1.8, 1.5, 1.2, 0], "lame_n"))
    for s in (1, -1):
        o.append(losange([(4, 0, s * 1.7), (15, 0, s * 1.8), (27, 0, s * 1.4)], [.9, .8, 0], [.6, .6, 0], "or_p"))
        # garde en deux griffes tournees vers la pointe
        o.append(net(pointe([(-1, s * 2, 0), (-1.5, s * 8, 0), (2.5, s * 13.5, 0), (9.5, s * 13.0, 0)], 2.6, .2, "or_p", 7, 5, ((0, 0, 1), .75)), 20))
        o.append(boule((-.8, s * 7.6, 0), 2.7, "or_p", 1, 18))
        o.append(losange([(1, s * 4.4, 0), (6, s * 7.4, 0), (12, s * 8.0, 0)], [1.6, 1.3, 0], [1.3, 1.0, 0], "lame_n", (1, 0, 0)))
    o += vers([tour([(4.0, 0), (4.4, 1.6), (3.4, 2.8), (2.6, 3.0)], 8, "or_p", angle=20, cap=False), tour([(2.9, 2.4), (2.3, 4.0), (.01, 4.7)], 7, "equipe_l", angle=16, cap=False)], (0, 0, 1), (-.5, 0, .4))
    o += vers([tour([(4.0, 0), (4.4, 1.6), (.01, 2.8)], 8, "or_p", angle=20, cap=False)], (0, 0, -1), (-.5, 0, -.4))
    # fusee gainee, pommeau a trois pans
    o.append(net(tube([(-2, 0, 0), (-9, 0, 0), (-16, 0, 0), (-21, 0, 0)], [2.3, 2.8, 2.5, 2.1], 7, M["cuir_r"]), 26))
    o.append(helice((-3.5, 0, 0), (-20, 0, 0), [2.7, 3.1, 2.4], 5, .70, "laiton", 1, 0, 32, 3))
    o.append(tx([(1.8, -20), (3.8, -21.5), (4.5, -24), (3.0, -27), (.01, -30.5)], 5, "or_p", angle=12, cap=False))
    o.append(tx([(3.4, -20.6), (3.8, -20), (3.4, -19.2)], 7, "lame_n", angle=20, cap=False))
    for i, (y, l) in enumerate(((3, 15), (-3, 11))):
        o.append(haillon([(-27, y * .3, 0), (-32, y, 1), (-30 - l * .5, y * 1.8, .5), (-29 - l, y * 1.4, 1.5)], 1.9, "equipe", 6 + i, 5, (0, 1, 0), .5))
    tourne(o, (-3, 0, 0), s=1.12)
    fin60(o, "Dague", 2500)


# ================================================================== 52 Cassien : etoile de cuivre
def etoilecuivre():
    debut(1.1)
    peinte("peint_cuivre", .34, .88, edge=2.4, ao=4, bump=.45, bump_scale=.9, genre="metal")
    mk("fil_a", (.560, .570, .610), .20, .95, lo=.42, hi=1.5, edge=2.2, ao=3, genre=None)
    o = []

    def cu(P, N):
        c = mel(A3(.62, .225, .070), A3(.30, .085, .034), sstep(-.1, .3, fbm(P / 6, 3, 3)))
        return mel(c, A3(.055, .290, .220), sstep(.12, .34, fbm(P / 8 + 4, 3, 9)) * .85)
    for i in range(4):                                           # quatre crocs forges, tous dans le meme sens
        a = i * 90
        L = [teint(losange([(3, 0, 0), (9, 2.0, 0), (16, 1.0, 0), (22, -5.0, 0), (24.5, -14, 0)], [5.6, 6.4, 5.4, 3.8, 0], [2.6, 2.8, 2.3, 1.6, 0], "peint_cuivre"), cu)]
        L.append(losange([(8, 7.2, 0), (15, 6.6, 0), (22.4, 1.2, 0), (26.6, -6.0, 0), (25.4, -16, 0)], [1.5, 1.9, 2.0, 1.6, 0], [.8, 1.0, 1.0, .8, 0], "fil_a"))
        L.append(losange([(9, -3.4, 0), (15.5, -5.6, 0), (19.5, -12, 0)], [2.0, 1.7, 0], [1.4, 1.2, 0], "fil_a"))
        L += vers([tour([(1.9, 0), (1.7, 1.0), (.01, 1.5)], 6, "or_p", angle=20, cap=False)], (0, 0, 1), (13, 1.4, 2.2))
        L += vers([tour([(1.9, 0), (1.7, 1.0), (.01, 1.5)], 6, "or_p", angle=20, cap=False)], (0, 0, -1), (13, 1.4, -2.2))
        o += tourne(L, r=(0, 0, a))
    # moyeu : anneau d'acier, poignee en croix ajouree, pierre
    o.append(tour([(6.0, -2.4), (9.6, -2.6), (10.4, 0), (9.6, 2.6), (6.0, 2.4), (6.0, -2.4)], 16, "fil_a", angle=20, cap=False))
    o.append(helice((0, 0, -.01), (0, 0, .01), 11.2, 1, 1.3, "cuir", 1, 0, 17, 4))
    for s in (1, -1):
        o += vers([teint(tour([(6.4, 1.6), (5.6, 3.0), (3.4, 3.4)], 10, "peint_cuivre", angle=20, cap=False), cu), tour([(3.6, 2.6), (3.0, 4.2), (.01, 5.0)], 8, "equipe_l", angle=16, cap=False)], (0, 0, s), (0, 0, 0))
    fin60(o, "EtoileCuivre", 2500)


# ================================================================== 53 Mireille : aiguille de nacre
def aiguille():
    debut(.35)
    peinte("peint_nacre", .34, .10, lueur_=True, edge=2.2, ao=7, bump=.25, lo=.55, hi=1.35, genre="pierre")
    mk("soie_m", (.330, .070, .340), .70, lo=.5, hi=1.7, edge=1.2, ao=4, genre=None)
    mk("argent_a", (.230, .220, .280), .34, .85, lo=.38, hi=1.8, edge=2.4, ao=4, genre=None)
    lueur("mauve", (.86, .42, 1.0), .75)
    na = lambda P, N: mel(mel(A3(.42, .34, .46), A3(.86, .80, .74), sstep(-.1, .9, N[:, 2])), A3(.24, .070, .32), sstep(.10, .8, np.sin(P[:, 0] * .16 + 2 * np.arctan2(N[:, 1], N[:, 2]))) * .75)
    o = []
    # fut torse a cinq pans, pointe a barbe, chas ouvert derriere
    x = np.linspace(-34, 58, 13)
    q = net(tube(np.stack([x, 0 * x, 0 * x], 1), np.interp(x, [-34, -20, 10, 34, 50, 58], [2.8, 3.2, 3.0, 2.3, 1.1, .03]), 5, M["peint_nacre"]), 10)
    V = getV(q).astype(float)
    for i in range(len(V)):
        V[i] = V[i] @ rot(V[i][0] * 1.6, 0, 0).T
    setV(q, V)
    o.append(teint(q, na, .03))
    for s in (1, -1):
        o.append(teint(losange([(40, s * 1.2, 0), (34, s * 4.6, 0), (25, s * 7.4, 0)], [2.4, 1.9, 0], [1.3, 1.1, 0], "peint_nacre", (1, 0, 0)), A3(.80, .74, .70), .03))
        o.append(teint(net(tube(spline([(-33, s * .6, 0), (-39, s * 4.6, 0), (-48, s * 5.0, 0), (-56, s * 2.2, 0), (-61, 0, 0)], 8), [2.6, 2.4, 2.2, 2.1, 2.1, 2.2, 2.0, .6], 5, M["peint_nacre"]), 16), na, .03))
    o.append(helice((44, 0, 0), (-30, 0, 0), [1.7, 3.0, 3.6, 3.4], 3.2, .55, "argent_a", 1, 0, 26, 3))
    # l'araignee d'argent qui tient la hampe : garde a huit pattes
    o.append(net(H.blob((-14, 0, 3.4), (5.6, 4.0, 3.0), "argent_a", sub=1), 14))
    o += vers([tour([(2.6, 0), (2.3, 1.4), (.01, 2.2)], 7, "mauve", angle=16, cap=False)], (0, 0, 1), (-15.5, 0, 5.4))
    o.append(net(H.blob((-6.6, 0, 3.4), (2.8, 2.5, 2.0), "argent_a", sub=1), 14))
    for s in (1, -1):
        o.append(boule((-4.2, s * 1.3, 4.0), .8, "mauve", 1))
        for i, dx in enumerate((11, 5, -4, -12)):
            b = A3(-9 - i * 2.0, s * 2.2, 3.4)
            P = [b, b + A3(dx * .30, s * 6.0, 4.0), b + A3(dx * .75, s * 10.5, .5), b + A3(dx * 1.15, s * 12.0, -7.0)]
            o.append(net(tube(P, [1.0, 1.0, .8, .08], 4, M["argent_a"]), 20))
    # fil de soie : il passe dans le chas et flotte en boucles
    for y0, z0, l, sd, m in ((1.5, 0, 50, 1, "soie_m"), (-1.5, .5, 38, 2, "soie_m"), (0, -.6, 30, 3, "equipe")):
        t = np.linspace(0, 1, 13)
        P = np.stack([-47 - l * t, y0 + 9 * np.sin(t * 7.5 + sd * 1.9) * t, z0 + 6 * np.sin(t * 5.5 + sd) * t], 1)
        o.append(net(tube(P, np.interp(t, [0, .8, 1], [1.05, .85, .15]), 4, M[m]), 30))
    for k in range(3):
        o.append(tx([(3.0, -1.0), (3.9, 0), (3.0, 1.0)], 7, "soie_m", c=(-27.5 - 2.1 * k, 0, 0), angle=30, cap=False))
    tourne(o, (6, 0, 0))
    for q in o:                                                  # assez epaisse pour se lire de haut
        setV(q, getV(q).astype(float) * (.94, 1.45, 1.45))
    fin60(o, "Aiguille", 2500)


# ================================================================== 54 Ruadh : boite a surprise
def boitesurprise():
    debut(.9)
    peinte("peint_boisc", .62, edge=1.7, ao=9, bump=.4, streak=(1, 1, .25), genre="bois")
    peinte("peint_bois2", .60, edge=1.5, ao=8, bump=.4, genre="bois")
    mk("laiton_b", (.440, .245, .070), .34, .9, lo=.36, hi=1.9, edge=2.2, ao=6, genre="metal")
    mk("gueule", (.090, .010, .018), .90, lo=.5, hi=1.4, edge=.6, ao=8, genre=None)
    mk("carmin", (.420, .026, .030), .80, lo=.45, hi=1.6, edge=1.2, ao=6, genre="tissu")
    lueur("oeil", (.62, 1.0, .10), 1.0)
    MO, VP, IV = A3(.620, .350, .040), A3(.190, .360, .035), A3(.78, .68, .48)
    a, h = 25.0, 46.0
    g = np.random.default_rng(4)
    o, L = [], []
    # caisse en losanges moutarde et vert pomme, un peu evasee
    for f in range(4):
        R_ = rot(0, 0, 90 * f)
        for i in range(4):
            for j_ in range(4):
                pt = lambda u, v: R_ @ A3((a - 2 + 3 * v), (-1 + 2 * u) * (a - 2 + 3 * v), 4 + (h - 8) * v)
                u, v = i / 4, j_ / 4
                L.append(([pt(u, v), pt(u + .25, v), pt(u + .25, v + .25), pt(u, v + .25)], (MO if (i + j_) % 2 else VP) * g.uniform(.75, 1.2)))
    o.append(damier(L, "peint_boisc"))
    T = Tas()
    BO = A3(.105, .050, .030)
    for z, k, e in ((3, a - 1, 3.2), (h - 3, a + 1.6, 3.2)):     # cadres de bois sombre
        for f in range(4):
            c = rot(0, 0, 90 * f) @ A3(k, 0, z)
            T.pave(c, (2.6, k + 2.4, e), BO * g.uniform(.8, 1.3), 1.0, f, (0, 0, 90 * f), .2, coins=.2)
    o.append(T.fin("peint_boisc", 12, "cadres"))
    for f in range(4):                                           # coins de laiton, pieds en griffe
        e = rot(0, 0, 90 * f + 45) @ A3(1, 0, 0)
        for z, k in ((4, a * 1.38), (h - 4, a * 1.52)):
            o.append(boule(e * k + (0, 0, z), 4.6, "laiton_b", 1, 16))
        o.append(net(pointe([e * a * 1.30 + (0, 0, 6), e * a * 1.50 + (0, 0, 5), e * a * 1.62 + (0, 0, .4)], 3.2, .4, "laiton_b", 5, 4), 20))
    for s in (1, -1):                                            # yeux peints en fente sur la face : elle regarde avant de s'ouvrir
        o.append(losange([(a + 1.2, s * 5, 25), (a + 1.6, s * 11, 29), (a + 1.9, s * 18, 33)], [.5, 3.4, .2], [.6, 1.4, .2], "oeil", (0, -s * .5, 1)))
    o.append(losange([(a + .6, -15, 17), (a + .8, 0, 12.5), (a + .6, 15, 17)], [.4, 2.6, .4], [.5, 1.0, .5], "gueule", (0, 0, 1)))
    # manivelle
    o.append(vers(tour([(4.4, 0), (4.8, 2), (3.0, 3), (2.0, 8), (.01, 8)], 8, "laiton_b", angle=20, cap=False), (0, -1, 0), (4, -a - .5, 24)))
    o.append(tuyau([(4, -a - 7.5, 24), (6, -a - 9, 32), (7, -a - 9, 38), (7, -a - 15, 39)], 1.6, "laiton_b", 5, 6))
    o.append(boule((7, -a - 16.5, 39), 3.2, "equipe_l", 1, 0))
    # couvercle rejete en arriere, herisse de dents
    K = Tas()
    K.pave((0, 0, 0), (2.4, a + 3, a + 3), MO, 1.2, 3, (0, 0, 0), .4, coins=.4)
    K.pave((1.6, 0, 0), (2.0, a - 3, a - 3), VP * .7, 1.0, 5)
    q = K.fin("peint_boisc", 12)
    D = [q]
    for i in range(5):
        y = (i - 2) * 11
        D.append(teint(losange([(2, y, a + 1), (3.5, y, a + 6), (6, y, a + 12)], [4.0, 3.0, 0], [2, 1.6, 0], "peint_bois2"), IV))
    o += tourne(D, (-a - 14, 0, h + 14), (0, -36, 0))
    for i in range(6):                                           # dents du bord avant et des cotes
        y = (i - 2.5) * 8.6
        o.append(teint(losange([(a + 1.5, y, h - 1), (a + 2.5, y, h + 5), (a - .5, y, h + 11 - i % 2 * 3)], [3.8, 3.0, 0], [2, 1.6, 0], "peint_bois2"), IV))
    o.append(net(mesh("fond", [(-a, -a, h - 3), (a, -a, h - 3), (a, a, h - 3), (-a, a, h - 3)], [(0, 1, 2, 3)], M["gueule"]), 0))
    # ressort et collerette
    t = np.linspace(0, 1, 34)
    A, B = A3(-3, 0, h - 3), A3(3, 0, 80)
    P = A + (B - A) * t[:, None] + np.stack([np.cos(t * TAU * 4) * np.interp(t, [0, 1], [13, 8]), np.sin(t * TAU * 4) * np.interp(t, [0, 1], [13, 8]), 0 * t], 1)
    o.append(net(tube(P, [1.7] * 34, 4, M["acier"]), 30))
    m = 18
    b = np.arange(m + 1) * TAU / m
    G = np.array([[(3 + math.cos(x) * r, math.sin(x) * r, z + (3.0 if i % 2 else -3.0) * (r / 17)) for i, x in enumerate(b)] for r, z in ((6, 82), (12, 80), (18, 76))])
    o.append(drap(G, 1.0, "carmin", angle=12))
    # tete de pantin : machoire de bois articulee, bonnet a deux cornes
    v = fonds([(ell((3, 0, 95), (12, 11.5, 12)), 0), (limb([(13, 0, 95), (19, 0, 93.5)], [4.0, 2.2]), 1.5), (miy(ell((10, 6, 89), (5, 5, 4))), 2), ("-", miy(ell((13.4, 5.0, 97.5), (4.2, 3.4, 3.2))), .8), ("-", box((14, 0, 82), (9, 8.5, 3.4)), .6)], .95)
    q = fige(tailler(v.mesh(v.D, M["peint_bois2"], 460, 1), 5, .8, 20, 3))
    o.append(teint(q, lambda P, N: mel(mel(IV, A3(.44, .30, .16), sstep(.0, .32, fbm(P / 6, 3, 4))), A3(.56, .06, .04), np.maximum(sstep(17, 19, P[:, 0]), .8 * sstep(4.5, 2.5, np.linalg.norm(P * (1, 1, 1) - (13.5, np.sign(P[:, 1]).mean() * 0 + 0, 89), axis=1) * 0 + np.abs(np.abs(P[:, 1]) - 8.0) + np.abs(P[:, 2] - 89) * .8) * (P[:, 0] > 8)))))
    for s in (1, -1):
        o.append(boule((12.6, s * 5.0, 97.6), 2.3, "oeil", 1))
    v = fonds([(limb([(-1, -8.5, 85), (9, -7.5, 78), (16, 0, 76), (9, 7.5, 78), (-1, 8.5, 85)], [2.6, 3.4, 4.2, 3.4, 2.6]), 0), (ell((8, 0, 77), (8, 7, 3)), 2)], 1.0)
    q = fige(tailler(v.mesh(v.D, M["peint_bois2"], 220, 1), 5, .8, 20, 5))
    o.append(teint(q, lambda P, N: mel(IV * .9, A3(.40, .27, .15), sstep(-.05, .3, fbm(P / 5, 3, 7)))))
    for i in range(5):
        y = (i - 2) * 3.7
        x = 15.5 - y * y * .06
        o.append(teint(losange([(x, y, 79), (x + 1, y, 82.5), (x + .2, y, 86)], [1.8, 1.6, 0], [1.2, 1.0, 0], "peint_bois2"), IV * 1.15))
        o.append(teint(losange([(x - .5, y, 91.5), (x + .3, y, 88.6), (x - .4, y, 85.6 + i % 2)], [1.8, 1.6, 0], [1.2, 1.0, 0], "peint_bois2"), IV * 1.15))
    for s, c in ((1, "peint_bois2"), (-1, "peint_bois2")):
        q = net(tube(spline([(1, s * 3, 101), (-1, s * 9, 109), (-3, s * 18, 111), (-3, s * 25, 103)], 8), [9.0, 8.4, 7.2, 6.0, 4.8, 3.6, 2.2, .8], 6, M[c]), 22)
        o.append(teint(q, (VP if s > 0 else MO) * 1.05))
        o.append(boule((-3, s * 26, 100.5), 3.4, "laiton_b", 1, 0))
    b = np.linspace(0, TAU, 13)
    o.append(net(tube([(1 + 12.2 * math.cos(x), 11.8 * math.sin(x), 102.5 + 1.6 * math.sin(x * 4)) for x in b], [2.3] * 13, 4, M["carmin"]), 30))
    fin60(o, "BoiteSurprise", 4000, VUES_S, True)


# ================================================================== 56 Octave : grappin a oeil jaune
def grappin():
    debut(1.0)
    mk("fer_g", (.075, .075, .092), .40, .85, lo=.36, hi=2.8, edge=2.4, ao=6, genre="metal")
    mk("fer_h", (.300, .305, .340), .28, .95, lo=.38, hi=1.8, edge=2.4, ao=5, genre="metal")
    mk("laiton_g", (.460, .270, .070), .32, .9, lo=.36, hi=1.9, edge=2.2, ao=5, genre="metal")
    lueur("oeil", (1.0, .74, .06), .95)
    mk("fente", (.010, .008, .012), .3, lo=.9, hi=1.2, edge=.3, genre=None)
    o = []
    for i in range(3):                                           # trois crochets : tige, coude, barbe ; l'oeil reste degage au-dessus
        a = i * TAU / 3 - PI / 2
        e = A3(0, math.cos(a), math.sin(a))
        t = np.cross((1, 0, 0), e)
        P = spline([A3(4, 0, 0) + e * 5, A3(17, 0, 0) + e * 9, A3(30, 0, 0) + e * 18, A3(29, 0, 0) + e * 30, A3(16, 0, 0) + e * 36.5, A3(2, 0, 0) + e * 36], 10)
        o.append(losange(P, [3.6, 4.0, 4.2, 4.4, 4.2, 3.6, 0], [3.2, 3.4, 3.4, 3.0, 2.4, 1.6, 0], "fer_h", t))
        o.append(losange([A3(24, 0, 0) + e * 32, A3(16, 0, 0) + e * 28.5, A3(7, 0, 0) + e * 28.5], [2.4, 1.9, 0], [1.6, 1.3, 0], "fer_h", t))
        o.append(net(tube([A3(12, 0, 0) + e * 4.6, A3(18, 0, 0) + e * 9.4, A3(23.5, 0, 0) + e * 13.5], [4.4, 4.9, 4.4], 6, M["fer_g"]), 22))
        n = unit(e + A3(.4, 0, 0))
        o.append(rivets_([A3(15, 0, 0) + e * 12.0, A3(21, 0, 0) + e * 17.0], [e, n], 1.7, "laiton_g", 5))
    # oeil de chat dans sa cage de laiton
    o.append(net(H.blob((5, 0, 0), (11, 10.4, 10.4), "oeil", sub=2), 0))
    for e in (A3(0, 0, 1), A3(0, 0, -1), A3(1, 0, 0)):
        u = A3(0, 1, 0) if e[0] < .5 else A3(0, 0, 1)
        q = losange([A3(5, 0, 0) + (e * math.cos(b) + u * math.sin(b)) * 10.7 for b in np.linspace(-.85, .85, 7)], [0, 1.5, 2.3, 2.7, 2.3, 1.5, 0], .5, "fente", np.cross(e, u))
        o.append(q)
    for i in range(3):
        a = i * TAU / 3 - PI / 2
        e = A3(0, math.cos(a), math.sin(a))
        o.append(net(tube(spline([A3(-7, 0, 0) + e * 6, A3(3, 0, 0) + e * 12, A3(14, 0, 0) + e * 8.4, A3(19, 0, 0) + e * 1], 6), [2.0, 2.1, 1.9, 1.7, 1.5, 1.2], 4, M["laiton_g"]), 22))
    o.append(tx([(9.2, -10), (11.0, -8), (11.0, -4), (9.6, -2)], 10, "laiton_g", angle=20))
    # moyeu, anneau, corde nouee qui file derriere
    o.append(tx([(3.6, -26), (5.0, -24), (4.2, -20), (6.4, -16), (6.8, -11), (5.0, -8)], 8, "fer_g", angle=20))
    o.append(net(tube([(-30 + 6.4 * math.cos(b), 0, 6.4 * math.sin(b)) for b in np.linspace(0, TAU, 11)], [1.9] * 11, 5, M["fer_h"]), 24))
    o += corde([(-32, 0, -4), (-44, 3, 0), (-58, -5, 3), (-74, 5, 0), (-92, -3, 2)], 2.5, "corde", 5, 22, 2, 4)
    o.append(net(H.blob((-37, 0, -1.6), (4.8, 4.2, 4.2), "corde", sub=1), 12))
    for i, (y, l) in enumerate(((5, 15), (-4, 19))):
        o.append(haillon([(-39, 0, 0), (-45, y, 2), (-43 - l * .6, y * 1.8, 0), (-43 - l, y * 1.5, 2)], 2.8, "equipe", 3 + i, 6, (0, 1, .2), .5))
    tourne(o, (14, 0, 0))
    fin60(o, "Grappin", 2500)


# ================================================================== 57 Viperine : fiole au serpent
def fiole():
    debut(.55)
    peinte("peint_verre", .10, lueur_=True, edge=1.7, ao=6, bump=.05, lo=.72, hi=1.3, genre=None)
    peinte("peint_ecaille", .32, .85, edge=2.2, ao=4, bump=.45, bump_scale=1.1, genre="metal")
    lueur("venin", (.36, 1.0, .06), .85)
    lueur("reflet", (.90, 1.0, .78), .80)
    mk("liege", (.330, .190, .090), .90, lo=.5, hi=1.6, edge=1.1, ao=4, genre="bois")
    o = []
    # panse a cotes, venin qui bout au tiers, col etroit
    q = tour([(.01, -23), (7, -22.4), (13.2, -17.5), (16.2, -9.5), (15.4, -1), (11.0, 6), (5.6, 11), (4.6, 17), (6.6, 19), (6.2, 21)], 12, "peint_verre", angle=16, cap=False)
    V = getV(q).astype(float)
    a = np.arctan2(V[:, 1], V[:, 0])
    V[:, :2] *= (1 + .055 * np.cos(a * 6) * sstep(-23, -14, V[:, 2]) * sstep(10, 0, V[:, 2]))[:, None]
    setV(q, V)

    def tein(P, N):
        z = P[:, 2] + 1.3 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 3)
        c = mel(A3(.030, .300, .020), A3(.380, .960, .060), sstep(-23, -4, z))
        c = mel(c, A3(.045, .180, .110), sstep(-2.0, .5, z))
        return mel(c, A3(.55, .85, .60), sstep(8, 18, z))
    o.append(teint(q, tein, lambda P, N: .55 * sstep(1, -5, P[:, 2]) + .05))
    for p, r in (((9, -11, -3), 2.4), ((13.5, 4, -6), 1.9), ((-4, 14, -4), 2.2), ((2, -15.5, -10), 1.7), ((-13.4, -6, -6), 2.0)):
        o.append(boule(p, r, "venin", 1))
    o.append(losange([(11.0, -9.0, 5.5), (14.2, -9.6, -3), (13.4, -9.0, -13)], [.4, 1.9, .3], [.4, .8, .3], "reflet", (.55, .83, 0)))
    o.append(tour([(5.0, 18), (5.8, 20), (5.2, 24.5), (.01, 25)], 8, "liege", angle=20, cap=False))
    # vipere de laiton enroulee, la tete coiffe le bouchon, crocs dehors
    t = np.linspace(0, 1, 30)
    an = 1.2 + t * TAU * 2.35
    z = np.interp(t, [0, .25, .55, .80, .92, 1], [-20, -13, -2, 11, 21, 29])
    r = np.interp(t, [0, .25, .55, .80, .92, 1], [13, 17.6, 16.0, 8.6, 7.6, 3.0])
    P = np.stack([np.cos(an) * r, np.sin(an) * r, z], 1)
    eca = lambda A, N: mel(mel(A3(.50, .30, .070), A3(.18, .085, .025), sstep(.2, .9, np.sin(np.arctan2(A[:, 1], A[:, 0]) * 9 + A[:, 2]))), A3(.060, .300, .140), sstep(.05, .30, fbm(A / 7, 2, 5)) * .8)
    o.append(teint(net(tube(P, np.interp(t, [0, .12, .5, .9, 1], [.15, 1.8, 2.9, 2.5, 2.9]), 6, M["peint_ecaille"]), 20), eca))
    c, d = P[-1], unit(A3(math.cos(an[-1] + 1.3), math.sin(an[-1] + 1.3), .10))
    s = np.cross((0, 0, 1), d)
    n = np.cross(d, s)
    o.append(teint(losange([c - d * 3, c + d * 2 + n * 1.0, c + d * 8 + n * .6, c + d * 14.5 - n * .6], [2.6, 5.8, 4.8, 1.8], [2.2, 3.4, 2.6, .9], "peint_ecaille", s), eca))
    o.append(teint(losange([c - d * 1 - n * 2, c + d * 5 - n * 5.0, c + d * 11 - n * 7.4], [2.6, 3.8, 1.3], [1.0, 1.2, .5], "peint_ecaille", s), A3(.30, .16, .045)))
    for k in (1, -1):
        o.append(boule(c + d * 7 + s * k * 3.6 + n * 1.9, 1.4, "venin", 1))
        o.append(losange([c + d * 11.5 + s * k * 2.4 - n * .6, c + d * 12 + s * k * 2.4 - n * 3.6, c + d * 10.6 + s * k * 2.2 - n * 6.6], [.9, .7, 0], [.7, .5, 0], "os", d))
    for p, l in (((-3, -17, 12), 4.4), ((15, 9, 14), 3.6), ((-15, 7, 13), 3.0), ((7, 15, -20), 3.2)):      # gouttes de venin
        p = A3(*p)
        o.append(net(tube([p - (0, 0, l * .8), p - (0, 0, l * .4), p, p + (0, 0, l * 1.3)], [l * .22, l * .46, l * .36, .03], 5, M["venin"]), 0))
    o.append(haillon([(4, 3, 15), (9, 7, 13), (12, 9, 6), (16, 13, 2)], 2.2, "equipe", 5, 6, (0, 1, .4), .5))
    tourne(o, r=(0, 16, 0))
    fin60(o, "Fiole", 2500)


# ================================================================== 59 Sixtine : des et carte
def de():
    debut(.45)
    peinte("peint_ivoire", .42, edge=1.6, ao=5, bump=.18, lo=.7, hi=1.2, genre="pierre")
    for n, c in (("p_bleu", (.06, .34, 1.0)), ("p_rouge", (1.0, .05, .06)), ("p_or", (1.0, .60, .08))):
        lueur(n, c, .85)
    mk("violet", (.180, .040, .330), .45, .2, lo=.45, hi=2.2, edge=1.8, ao=4, genre=None)
    U = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)], 5: [(-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
    FA = [((1, 0, 0), 3), ((-1, 0, 0), 4), ((0, 1, 0), 2), ((0, -1, 0), 5), ((0, 0, 1), 6), ((0, 0, -1), 1)]
    o = []
    h = 11.5
    for i, (mat, c, r) in enumerate((("p_bleu", (21, 4, 3), (24, 18, 15)), ("p_rouge", (-14, 19, -3), (-20, 26, 50)), ("p_or", (-11, -21, 6), (30, -22, -20)))):
        T = Tas()
        T.pave((0, 0, 0), (h, h, h), A3(.80, .70, .52) * (1 - .07 * i), 2.3, i + 3, (0, 0, 0), .0, coins=.0)
        L = [T.fin("peint_ivoire", 14, "de")]
        for n, k in FA:
            n = A3(*n)
            u = A3(0, 1, 0) if abs(n[0]) + abs(n[2]) > .5 else A3(1, 0, 0)
            w = np.cross(n, u)
            m = {1: 6, 2: 4, 5: 2, 6: 3, 3: 5, 4: 1}[k] if i == 1 else k
            for a, b in U[m]:                                    # points creuses, bague doree, coeur lumineux
                p = n * (h + .1) + (u * a + w * b) * h * .50
                s = 3.6 if m == 1 else 2.3
                L += vers([tour([(s * 1.30, -.2), (s * .88, .65)], 6, "or_p", angle=20, cap=False), tour([(s * .92, .62), (.01, .85)], 6, mat, cap=False)], n, p)
        o += tourne(L, c, r)
    # ruban d'orbite : la mise tourne
    b = np.linspace(.2, TAU * .80, 15)
    for s, (rr, z, m, w) in enumerate(((36, 1, "violet", 2.6), (33, -5, "or_p", 1.2))):
        P = np.stack([np.cos(b + s * 1.1) * rr, np.sin(b + s * 1.1) * rr, z + 5 * np.sin(b * 1.5 + s)], 1)
        o.append(losange(P, [0, w * .7, w, w, w * .7, 0], [0, .8, 1, 1, .8, 0], m, (0, 0, 1)))
    P = tour([(2.8, -1.0), (3.4, 0), (2.8, 1.0), (.01, 1.4)], 8, "equipe_l", angle=16)
    o.append(place(P, (3, 0, -10)))
    fin60(o, "De", 2500)


def pique_(e, mat, k=1.0):
    """As de pique : coeur renverse et sa tige."""
    P = [(0, 11), (3.6, 6.4), (8.4, 1.8), (9.0, -2.6), (6.2, -5.4), (2.8, -4.8), (1.4, -3.4), (3.4, -9.6), (-3.4, -9.6), (-1.4, -3.4), (-2.8, -4.8), (-6.2, -5.4), (-9.0, -2.6), (-8.4, 1.8), (-3.6, 6.4)]
    return plaque(np.array(P) * k, e, mat, b=.10)


def cartejeu():
    debut(.45)
    peinte("peint_carte", .50, lueur_=True, edge=1.2, ao=4, bump=.12, lo=.7, hi=1.2, genre=None)
    mk("acier_c", (.500, .500, .560), .22, .95, lo=.40, hi=1.7, edge=2.6, ao=3, genre="metal")
    lueur("mauve", (.74, .28, 1.0), .75)
    L, l = 27.0, 18.5
    ct = [(L, l - 5), (L - 5, l), (4, l), (0, l + 2.6), (-4, l), (-L + 5, l), (-L, l - 5), (-L, -l + 5), (-L + 5, -l), (-4, -l), (0, -l - 2.6), (4, -l), (L - 5, -l), (L, -l + 5)]
    C_ = np.array(ct, float)
    m = len(C_)
    pli = lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 0], 2.6 * (P[:, 0] / L) ** 2 - 1.4 * (P[:, 1] / l) ** 2 * (P[:, 0] > 0)], 1)
    o = []

    def contour(k0, k1, z0, z1, mat, e=0):
        """Cadre entre deux contours homothetiques, dessus et dessous."""
        A, B = C_ * k0, C_ * k1
        V = [(*p, z0) for p in A] + [(*p, z1) for p in B] + [(*p, -z0) for p in A] + [(*p, -z1) for p in B]
        F = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [(2 * m + (i + 1) % m, 2 * m + i, 3 * m + i, 3 * m + (i + 1) % m) for i in range(m)]
        q = mesh("cadre", V, F, M[mat])
        N = getN(q)
        if N[:2 * m, 2].sum() < 0:
            q.data.flip_normals()
        return net(q, 10)
    # tranchant d'acier, liseré d'or, champ violet
    dent = C_ * (1.10 + .035 * (np.arange(m) % 2))[:, None]
    V = [(*p, 0) for p in dent] + [(*p, 1.0) for p in C_ * .97] + [(*p, -1.0) for p in C_ * .97]
    q = mesh("fil", V, [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [((i + 1) % m, i, 2 * m + i, 2 * m + (i + 1) % m) for i in range(m)], M["acier_c"])
    bpy_normales(q)
    if (getN(q)[:m, :2] * dent).sum() < 0:
        q.data.flip_normals()
    o.append(net(q, 10))
    o.append(contour(.985, .955, .8, 1.9, "or_p"))
    o.append(contour(.955, .885, 1.9, 1.5, "or_p"))
    V = [(*p, 1.45) for p in C_ * .89] + [(0, 0, 1.45)] + [(*p, -1.45) for p in C_ * .89] + [(0, 0, -1.45)]
    q = mesh("champ", V, [(i, (i + 1) % m, m) for i in range(m)] + [(m + 1 + (i + 1) % m, m + 1 + i, 2 * m + 1) for i in range(m)], M["peint_carte"])
    if getN(q)[m][2] < 0:
        q.data.flip_normals()
    o.append(net(teint(q, lambda P, N: mel(A3(.300, .070, .520), A3(.060, .014, .130), sstep(4, 26, np.hypot(P[:, 0], P[:, 1] * 1.3))), .10), 10))
    for s in (1, -1):                                            # pique d'or, oeil mauve, volutes et coins
        K = [place(pique_(1.0, "or_p", 1.12), (0, 0, 2.0), (0, 0, -90))]
        K.append(place(plaque([(-3.4, 0), (0, 2.0), (3.4, 0), (0, -2.0)], .8, "mauve", b=.3), (1.0, 0, 3.0)))
        for a in (1, -1):
            for b in (1, -1):
                K.append(net(tube(spline([(a * 5, b * 13.6, 1.8), (a * 14, b * 13.4, 2.0), (a * 21, b * 9.6, 2.0), (a * 20, b * 4.0, 2.0), (a * 15.6, b * 5.0, 1.8)], 7), [.25, .7, .85, .85, .75, .6, .15], 4, M["or_p"]), 22))
        K.append(place(pique_(.7, "acier_c", .30), (20.6, -12.4, 1.9), (0, 0, -90)))
        K.append(place(pique_(.7, "acier_c", .30), (-20.6, 12.4, 1.9), (0, 0, 90)))
        o += tourne(K, r=(0 if s > 0 else 180, 0, 0))
    for q in o:
        setV(q, pli(getV(q).astype(float)))
    for i, (y, l_) in enumerate(((11, 17), (0, 24), (-11, 14))):      # trainee de magie
        o.append(losange([(-28, y, -.5), (-31 - l_ * .3, y * 1.05, 1.5), (-30 - l_, y * .85, .5)], [2.8, 2.0, 0], [.6, .6, 0], "mauve"))
    o.append(vers(tour([(2.2, 0), (1.9, 1.1), (.01, 1.7)], 7, "equipe_l", angle=16, cap=False), (0, 0, 1), (23.0, 12.2, 2.6)))
    tourne(o, r=(14, -8, 0))
    fin60(o, "CarteJeu", 2500)


# ================================================================== 65 Gwenael : cerf de brume et de feuilles
def cerffantome():
    debut(.1)
    peinte("peint_esprit", .60, lueur_=True, edge=1.9, ao=16, bump=.45, streak=(.14, 1, 1), lo=.62, hi=1.30, genre="bois")
    peinte("peint_ramure", .50, .2, lueur_=True, edge=1.7, ao=7, bump=.3, lo=.6, hi=1.3, genre=None)
    lueur("oeil", (1.0, .86, .30), 1.0)
    BL, V1_, V2_, OR = A3(.76, .92, .66), A3(.250, .620, .230), A3(.035, .200, .095), A3(1.0, .70, .20)
    v = fonds([(ell((26, 0, 2), (30, 15, 22)), 0), (limb([(-42, 0, 5), (-6, 0, 1), (24, 0, 2)], [15, 14, 18]), 9), (ell((-44, 0, 6), (24, 15, 19)), 8),
               (limb([(38, 0, 12), (54, 0, 36), (66, 0, 58)], [15, 9.6, 7.2]), 9), (limb([(66, 0, 62), (80, 0, 57), (95, 0, 48)], [8.0, 6.0, 3.6]), 4), (miy(limb([(64, 5, 66), (57, 14, 72)], [3.2, 1.2])), 1.5),
               (limb([(34, 10, -8), (60, 11, -24), (84, 10, -30), (102, 9, -46)], [10, 5.6, 3.8, 3.2]), 6), (limb([(32, -10, -8), (58, -11, -30), (72, -11, -54), (60, -10, -72)], [10, 5.6, 3.8, 3.0]), 6),
               (limb([(-46, 9, 0), (-42, 11, -28), (-76, 10, -46), (-104, 9, -78)], [15, 8.0, 4.0, 3.0]), 7), (limb([(-46, -9, 0), (-30, -11, -30), (-58, -10, -56), (-80, -9, -86)], [15, 8.0, 4.0, 3.0]), 7)], 2.2)
    q = v.mesh(v.D, M["peint_esprit"], 1500, 1)
    q = fige(tailler(q, 11, .75, 20, 4))

    def esprit(P, N):
        c = mel(V1_, BL, sstep(-.35, .75, N[:, 2]))
        c = mel(c, V2_, sstep(0, .30, fbm(P * (.5, 1, 1) / 13, 3, 3)) * .55 * sstep(.8, 0, N[:, 2]))
        c = mel(c, V2_ * .8, sstep(-34, -88, P[:, 2]) * .85)      # les pattes se perdent dans la brume
        return mel(c, OR, sstep(.30, .52, fbm(P / 9 + 7, 2, 9)) * .6)
    o = [teint(q, esprit, lambda P, N: .12 + .16 * sstep(-20, 60, P[:, 2]))]
    for s in (1, -1):
        o.append(boule((75, s * 5.8, 61.5), 2.2, "oeil", 1))
        # ramure de bois vivant, feuilles d'or
        B = spline([(65, s * 4, 66), (56, s * 13, 82), (50, s * 24, 100), (58, s * 34, 118), (74, s * 36, 130)], 9)
        ram = lambda P, N: mel(A3(.34, .22, .08), OR, sstep(76, 122, P[:, 2]))
        o.append(teint(net(tube(B, np.interp(np.linspace(0, 1, 9), [0, .5, 1], [3.6, 2.8, .2]), 5, M["peint_ramure"]), 20), ram, lambda P, N: .30 * sstep(84, 126, P[:, 2])))
        for k, d in ((1, (17, s * 1, 9)), (3, (20, s * 4, 14)), (5, (-15, s * 9, 15)), (6, (18, s * 13, 11))):
            p = B[k]
            o.append(teint(net(pointe([p, p + A3(*d) * .6 + (0, 0, 1), p + A3(*d) * 1.1 + (0, 0, 7)], 2.4, .1, "peint_ramure", 5, 4), 20), ram, lambda P, N: .30 * sstep(84, 126, P[:, 2])))
        for k, d in ((4, (-9, s * 6, 5)), (6, (-10, s * 2, 8)), (7, (2, s * 11, 4)), (8, (9, s * 3, 6))):
            p, d = B[k], A3(*d)
            o.append(losange([p, p + d * .55, p + d * 1.25], [.6, 3.8, 0], [.3, .7, 0], "peint_ramure", np.cross(unit(d), (.3, .1, 1)), lambda t, b: np.r_[mel(A3(.62, .80, .16), OR, t if b else .3), .22]))
    # criniere, echine et sabots qui s'effilochent
    g = np.random.default_rng(4)
    LG = [((48, 0, 40), (-30, 0, 12), 7), ((38, 0, 27), (-34, 0, 14), 8), ((24, 0, 22), (-36, 0, 14), 8), ((4, 0, 17), (-34, 0, 13), 7), ((-18, 0, 18), (-36, 0, 12), 8), ((-40, 0, 22), (-38, 0, 12), 9), ((-60, 3, 14), (-44, 4, 6), 9), ((-60, -4, 8), (-40, -6, -4), 8), ((-54, 9, -2), (-36, 10, -8), 7), ((58, 0, 40), (-10, 0, -26), 6), ((44, 0, 4), (-16, 0, -28), 8),
          ((84, 10, -34), (-26, 3, -6), 5), ((66, -11, -48), (-26, -3, -10), 5), ((60, -10, -72), (-24, 0, -10), 4.5), ((-80, 10, -50), (-26, 3, 2), 5.5), ((-60, -10, -58), (-28, -2, 4), 5.5), ((-102, 9, -78), (-26, 1, 4), 4.5), ((-80, -9, -86), (-26, -1, 3), 4.5)]
    for i, (p, d, w) in enumerate(LG):
        p, d = A3(*p), A3(*d)
        n = A3(0, g.uniform(-4, 4), g.uniform(3, 8))
        C = spline([p, p + d * .35 + n * .5, p + d * .75 - n * .2, p + d * 1.35 + n * .8], 7)
        o.append(losange(C, [w * .9, w, w * .8, w * .55, 0], [w * .55, w * .45, w * .3, w * .15, 0], "peint_esprit", (0, 1, .35 * (-1) ** i), lambda t, b: np.r_[mel(mel(V1_, BL, .25 + .45 * t), V1_ * .8 if i % 3 else OR, sstep(.55, 1.0, t) * .7), .14 + .20 * t], 16))
    for i in range(9):                                           # feuilles emportees
        p = A3(-60 - i * 9, g.uniform(-26, 26), g.uniform(-60, 40))
        d = unit(A3(-1, g.normal() * .5, g.normal() * .5))
        o.append(losange([p, p + d * 5, p + d * 12], [0, 3.4, 0], [0, .6, 0], "peint_ramure", (0, .8, .5), lambda t, b: np.r_[mel(A3(.45, .75, .18), OR, b * .6), .25]))
    fin60(o, "CerfFantome", 4000, e=.90, dz=-10, vues=(("trois quarts", -38, 22), ("jeu", -62, 56), ("cote", -90, 4), ("jeu dos", 140, 56)))


# ================================================================== 70 Naima : lame d'obsidienne
def lameobsidienne():
    debut(.35)
    peinte("peint_obs", .10, .25, lueur_=False, edge=2.8, ao=10, bump=.06, lo=.50, hi=2.2, genre=None)
    lueur("corail", (1.0, .150, .085), .90)
    mk("creme", (.700, .560, .370), .85, lo=.45, hi=1.5, edge=1.1, ao=5, genre="tissu")
    N0, N1, N2 = A3(.016, .014, .026), A3(.070, .060, .105), A3(.250, .235, .340)
    g = np.random.default_rng(7)
    o = []

    def lame(z0, z1, w, e, seed, n=11):
        """Feuille taillee par eclats : dos en facettes, tranchant dentele."""
        g = np.random.default_rng(seed)
        t = np.linspace(0, 1, n)
        W = np.interp(t, [0, .10, .30, .55, .80, 1], [.34, .52, 1.0, .92, .56, .0]) * w
        V, K = [], []
        for i in range(n):
            z = z0 + (z1 - z0) * t[i]
            j_ = g.uniform(.86, 1.10, 2) if 0 < i < n - 1 else (1, 1)
            x = e * np.interp(t[i], [0, .3, .75, 1], [.8, 1, .62, 0])
            of = g.uniform(-.14, .14) * W[i]
            V += [(0, -W[i] * j_[0], z), (x * g.uniform(.72, 1.05), -W[i] * .48 + of, z + 2 * g.normal()), (x * .9, W[i] * .40 + of, z + 2 * g.normal()), (0, W[i] * j_[1], z), (-x * .9, W[i] * .44 - of, z + 2 * g.normal()), (-x * g.uniform(.72, 1.05), -W[i] * .42 - of, z + 2 * g.normal())]
            K += [1, 0, 0, 1, 0, 0]
        F = []
        for i in range(n - 1):
            for k in range(6):
                a, b, c, d = i * 6 + k, i * 6 + (k + 1) % 6, i * 6 + 6 + (k + 1) % 6, i * 6 + 6 + k
                F += [(a, b, c), (a, c, d)] if (i + k) % 2 else [(a, b, d), (b, c, d)]
        F += [tuple(range(6))[::-1], tuple(range(6 * n - 6, 6 * n))]
        q = mesh("lame", V, F, M["peint_obs"])
        bpy_normales(q)
        K = np.array(K, float)
        c = mel(mel(N0, N1, g.random(len(K))), N2, K * .85)
        set_col(q, "peint", np.concatenate([np.clip(c, 0, 1), 0 * K[:, None]], 1).astype(np.float32))
        return net(q, 6)
    o.append(lame(-32, 122, 23, 9.5, 3))
    # veines de corail : tronc central et rameaux, des deux cotes
    for s in (1, -1):
        def vf(y, z, d=.0):
            p, n = touche_(o[0], (s * 60, y, z), (-s, 0, 0))
            return p + n * d
        for T_, w in ((((0, 8), (-3, 30), (3, 52), (-1, 76), (1, 98)), 1.9), (((-3, 30), (-10, 42), (-13, 56)), 1.3), (((3, 52), (9, 62), (12, 74)), 1.3), (((1, 40), (9, 46), (15, 44)), 1.1), (((-1, 76), (-6, 86), (-7, 95)), 1.0)):
            P = [vf(y, z, .1) for y, z in T_]
            o.append(losange(P, np.interp(np.linspace(0, 1, len(P)), [0, .6, 1], [1, .8, 0]) * w, .8, "corail", np.cross(unit(P[-1] - P[0]), (s, 0, 0))))
    # eclats au pied, comme une fleur de verre noir
    for i in range(8):
        a = i * TAU / 8 + g.uniform(-.2, .2)
        l = g.uniform(30, 54) * (1.15 if i in (1, 5) else 1)
        q = lame(-14, l, 6.6, 4.0, 20 + i, 5)
        o += tourne([q], polaire(a, 13 + 3 * (i % 2), 0), (0, g.uniform(24, 40), math.degrees(a)))
    for i in range(3):
        a = i * TAU / 3 + .9
        d = unit(polaire(a, .8, 1))
        o.append(losange([polaire(a, 10, 0), polaire(a, 12, 0) + d * 12, polaire(a, 12, 0) + d * 30], [3.4, 2.6, 0], [2, 1.6, 0], "corail", polaire(a + PI / 2)))
    # corde creme nouee, plume et perle
    for k in range(4):
        z = 9 + k * 3.6
        w = float(np.interp((z + 32) / 154, [.10, .30], [12, 23]))
        b = np.linspace(0, TAU, 13)
        o.append(net(tube(np.stack([np.cos(b) * 9.6, np.sin(b) * (w + 1.6), z + 1.8 * np.sin(b * 2 + k)], 1), [2.0] * 13, 4, M["creme"]), 26))
    o.append(boule((10.5, -5, 13), 3.6, "equipe_l", 1, 10))
    for i, (y, l) in enumerate(((-7, 20), (-3, 26))):
        o.append(haillon([(10.5, y, 12), (14, y - 2, 8), (13, y - 1, 12 - l * .7), (15, y - 4, 12 - l * .95)], 2.6, "creme" if i else "equipe", 3 + i, 6, (0, 1, 0), .5))
    tourne(o, r=(0, 14, 0))
    fin60(o, "LameObsidienne", 2500, VUES_S, True)


# ================================================================== 71 Theodule : harpon a treuil
def harpontreuil():
    debut(1.0)
    peinte("peint_vdg", .55, .55, edge=1.9, ao=6, bump=.45, genre="metal")
    mk("acier_h", (.330, .345, .390), .26, .95, lo=.36, hi=1.9, edge=2.5, ao=6, genre="metal")
    mk("laiton_h", (.460, .270, .080), .32, .9, lo=.36, hi=1.9, edge=2.2, ao=5, genre="metal")
    mk("fer_c", (.080, .082, .095), .42, .85, lo=.36, hi=2.7, edge=2.2, ao=5, genre="metal")
    lueur("hublot", (1.0, .78, .22), .90)

    def vdg(P, N):
        c = mel(A3(.44, .170, .062), A3(.18, .070, .032), sstep(-.1, .3, fbm(P / 6, 3, 3)))
        return mel(c, A3(.090, .390, .300), sstep(-.02, .20, fbm(P / 9 + 5, 3, 8)) * .9)
    o = []
    # fer : pointe forte et deux ailerons barbeles
    o.append(losange([(30, 0, 0), (40, 0, 0), (52, 0, 0), (84, 0, 0)], [3.4, 11.5, 9.6, 0], [3.4, 5.0, 4.0, 0], "acier_h"))
    o.append(losange([(32, 0, 0), (42, 0, 0), (70, 0, 0)], [2.6, 6.8, 0], [1.6, 2.4, 0], "acier_h", (0, 0, 1)))
    for s in (1, -1):
        o.append(losange([(30, s * 6, 0), (38, s * 17, 0), (46, s * 23, 0), (62, s * 23.5, 0)], [2.8, 3.4, 3.0, 0], [2.2, 2.2, 1.7, 0], "acier_h", (1, 0, 0)))
        o.append(losange([(47, s * 22, 0), (36, s * 27, 0), (22, s * 29, 0)], [3.0, 2.5, 0], [1.7, 1.4, 0], "acier_h", (1, 0, 0)))
        o.append(losange([(42, s * 9.5, 0), (32, s * 15, 0), (20, s * 16.5, 0)], [3.0, 2.4, 0], [1.7, 1.4, 0], "acier_h", (1, 0, 0)))
    # hampe de cuivre verdi, colliers, hublot
    o.append(teint(tx([(4.4, -44), (4.8, -30), (4.2, -28), (4.2, 4), (5.0, 6), (6.6, 22), (7.4, 26), (7.4, 32), (4.4, 36)], 8, "peint_vdg", angle=18), vdg))
    for x, r in ((-29, 6.2), (5, 6.4), (24, 9.2), (-43, 6.4)):
        o.append(tx([(r * .82, x - 2.6), (r, x - 1.6), (r, x + 1.6), (r * .82, x + 2.6)], 8, "laiton_h", angle=20))
    o += vers([tour([(6.2, 0), (6.8, 2.2), (5.2, 3.4), (4.2, 2.8)], 9, "laiton_h", angle=20, cap=False), tour([(4.6, 2.0), (2.6, 3.8), (.01, 4.3)], 9, "hublot", angle=0, cap=False)], (0, 0, 1), (14, 0, 4.2))
    o.append(helice((0, 0, 0), (-24, 0, 0), [5.2, 5.2], 6, 1.05, "corde", 1, 0, 37, 4))
    # poulie du treuil dans sa chape
    for s in (1, -1):
        o.append(tour([(12.0, 0), (12.6, 1.0), (10.6, 1.8), (7.6, 1.2), (.01, 1.2)], 12, "laiton_h", (90 if s < 0 else -90, 0, 0), (-55, s * 3.0, 0), 20, cap=False))
        o.append(net(poutre([(-42, s * 5.4, 0), (-55, s * 6.6, 0), (-68, s * 5.6, 0)], [3.6, 4.6, 3.4], [2.0, 2.2, 2.0], "fer_c", (0, 1, 0), 5, 4, 4, 30), 20))
        o += vers([tour([(3.4, 0), (3.0, 2.2), (.01, 2.8)], 6, "equipe_l", angle=20, cap=False)], (0, s, 0), (-55, s * 7.4, 0))
    o.append(tour([(9.4, -3), (8.0, 0), (9.4, 3)], 12, "corde", (90, 0, 0), (-55, 0, 0), 20, cap=False))
    o.append(tx([(5.4, -71), (6.4, -69), (5.0, -66)], 7, "fer_c", angle=20))
    o += maillons([(-70, 0, 0), (-82, 2, 3), (-98, -5, 1), (-118, 3, -2), (-134, -2, 0)], 4.0, 1.35, "fer_c", 7)
    tourne(o, (22, 0, 0))
    fin60(o, "HarponTreuil", 2500)


# ================================================================== 73 Boniface : fut qui roule (axe en Y)
def fut():
    debut(1.0)
    peinte("peint_douve", .62, edge=1.7, ao=9, bump=.55, streak=(1, .10, 1), genre="bois")
    mk("cercle_f", (.090, .086, .096), .40, .85, lo=.36, hi=2.7, edge=2.3, ao=7, genre="metal")
    mk("cuivre_f", (.460, .180, .062), .34, .9, lo=.36, hi=2.0, edge=2.2, ao=6, genre="metal")
    peinte("peint_mousse", .60, edge=.7, ao=7, bump=.2, lo=.8, hi=1.15, genre=None)
    lueur("ambre", (1.0, .50, .055), .85)
    g = np.random.default_rng(2)
    R = lambda t: 45 - 9.0 * t * t                               # t de -1 a 1 le long de l'axe
    n, W = 14, 50.0
    T = Tas()
    for i in range(n):                                           # douves : chacune sa teinte, son retrait, ses bouts inegaux
        a0, a1 = (i + .05) * TAU / n, (i + .95) * TAU / n
        c = A3(.36, .185, .075) * g.uniform(.62, 1.28) * (1, g.uniform(.88, 1.06), g.uniform(.8, 1.1))
        dr, y1 = g.uniform(-.9, .7), W + g.uniform(-1.8, 1.8)
        V = []
        for t in np.linspace(-1, 1, 6):
            for a, k in ((a0, -1.6), ((a0 * .82 + a1 * .18), .0), ((a0 * .18 + a1 * .82), .0), (a1, -1.6)):
                V.append((math.cos(a) * (R(t) + dr + k), t * y1, math.sin(a) * (R(t) + dr + k)))
        F = [(j_ * 4 + k, j_ * 4 + 4 + k, j_ * 4 + 5 + k, j_ * 4 + 1 + k) for j_ in range(5) for k in range(3)]
        T.ajoute(V, F, np.repeat(c[None], 24, 0) * np.tile([.62, 1, 1, .62], 6)[:, None])
    q = mesh("douves", np.concatenate(T.V), T.F, M["peint_douve"])
    set_col(q, "peint", np.concatenate(T.C).astype(np.float32))
    if (getN(q) * getV(q)).sum() < 0:
        q.data.flip_normals()
    o = [net(q, 14), tour([(R(1) - 4, -48), (R(.5) - 3, -25), (42, 0), (R(.5) - 3, 25), (R(1) - 4, 48)], 14, "noir", (-90, 0, 0), cap=False)]
    ry = lambda s: (-90 * s, 0, 0)
    for s in (1, -1):
        L = [tour([(36.5, -6.5), (36.0, 1.5), (32.6, 1.8), (31.6, -4.5)], 14, "cercle_f", angle=20, cap=False)]      # jable
        L.append(tour([(34, -6.6), (.01, -6.4)], 14, "noir", cap=False))
        P = Tas()                                                # fond en planches
        for k in range(5):
            y = (k - 2) * 12.7
            h = math.sqrt(max(4, 32.4 ** 2 - (abs(y) + 5) ** 2))
            P.pave((y, 0, -5.4), (6.0, h, 1.6), A3(.30, .150, .060) * g.uniform(.65, 1.25), .8, k + 9 * (s > 0), (0, 0, 0), .3)
        L.append(P.fin("peint_douve", 12, "fond"))
        L.append(place(net(poutre([(0, -31, -3), (0, 0, -2.6), (0, 31, -3)], [6, 7, 6], [2, 2.2, 2], "cercle_f", (0, 0, 1), 5, 4, 4, 30), 20), r=(0, 0, 90)))
        # chope frappee, bonde d'ambre
        L.append(tour([(12.5, -3), (13.5, -1), (11.4, .8), (9.6, .6)], 12, "cuivre_f", angle=20, cap=False))
        L.append(tour([(10.0, -.6), (5.6, 1.4), (.01, 2.0)], 12, "ambre", angle=0, cap=False))
        for k in range(3):
            L.append(place(net(tube([(-11, 0, 1.2), (0, 0, 3.4), (11, 0, 1.2)], [1.3] * 3, 4, M["cercle_f"]), 24), r=(0, 0, 60 * k)))
        o += tourne(L, (0, s * W, 0), ry(s))
    # cercles de fer a clous, larges et bosses
    for t, m, w in ((-.80, "cercle_f", 4.6), (-.36, "cercle_f", 4.0), (.36, "cercle_f", 4.0), (.80, "cercle_f", 4.6)):
        r = R(t) + 1.7
        o.append(tour([(r - 2, -w), (r + .3, -w * .8), (r + .5, w * .8), (r - 2, w)], 20, m, (-90, 0, 0), (0, t * W, 0), 20, cap=False))
        if abs(t) > .5:
            for k in range(7):                                   # pointes : le fut mord ce qu'il roule
                a = k * TAU / 7 + (t > 0) * .45
                e = A3(math.cos(a), 0, math.sin(a))
                o.append(vers(tour([(4.4, -.6), (3.8, 1.8), (.01, 9.5)], 5, "cercle_f", angle=16, cap=False), e, e * r + (0, t * W, 0)))
        else:
            a = np.arange(7) * TAU / 7 + .2
            o.append(rivets_(np.stack([np.cos(a) * (r + .2), 0 * a + t * W, np.sin(a) * (r + .2)], 1), np.stack([np.cos(a), 0 * a, np.sin(a)], 1), 2.0, "cuivre_f", 5))
    # fenetres d'ambre au ventre : on voit la biere fermenter
    for k in range(4):
        a = k * TAU / 4 + .35
        e = A3(math.cos(a), 0, math.sin(a))
        L = [plaque([(-9.5, 0), (-4.5, 8.8), (4.5, 8.8), (9.5, 0), (4.5, -8.8), (-4.5, -8.8)], 1.6, "cuivre_f", b=.12), plaque([(-7.2, 0), (-3.4, 6.6), (3.4, 6.6), (7.2, 0), (3.4, -6.6), (-3.4, -6.6)], 2.6, "ambre", b=.25)]
        o += vers(L, e, e * 45.0, 0)
        d = e * 45.6
        o.append(teint(net(tube([d + A3(-e[2], 0, e[0]) * 9 + (0, 5, 0), d + A3(-e[2], 0, e[0]) * 13 * 1.0 + (0, 6, 0) - e * 1.4, d + A3(-e[2], 0, e[0]) * 20 + (0, 5, 0) - e * 4.4], [2.6, 2.2, .3], 5, M["peint_mousse"]), 20), A3(.95, .86, .62)))      # mousse qui coule
        for u, w, r in ((8, 7, 3.0), (10, 3, 2.2), (3, 10, 2.4)):
            o.append(teint(boule(d + A3(-e[2], 0, e[0]) * u + (0, w, 0), r, "peint_mousse", 1, 10), A3(1.0, .93, .74)))
    o.append(tour([(45.6, -2.2), (46.4, -1.4), (46.4, 1.4), (45.6, 2.2)], 20, "equipe", (-90, 0, 0), (0, -8.8, 0), 24, cap=False))
    fin60(o, "Fut", 4000, (("trois quarts", -48, 26), ("jeu", -62, 56), ("cote", -90, 8), ("jeu dos", 140, 56)))


# ================================================================== 74 Ferrante : main d'armure fantome
def mainfantome():
    debut(.2)
    peinte("peint_gant", .44, .30, lueur_=True, edge=2.2, ao=16, bump=.3, lo=.60, hi=1.4, genre="metal")
    lueur("ame", (.66, .36, 1.0), .60)
    CL, VI, NU = A3(.80, .72, .96), A3(.340, .190, .640), A3(.060, .026, .140)
    ton = lambda P, N: mel(mel(mel(VI, CL, sstep(-.3, .7, N[:, 2] * .7 + N[:, 0] * .5)), VI * .55, sstep(.02, .26, fbm(P / 14, 3, 5)) * .75), NU, sstep(34, 0, P[:, 2]) * .9)
    lu = lambda P, N: .10 + .14 * sstep(40, 110, P[:, 2])
    o = []

    def piece_(P, R, seg=7, plat=.82, u=(0, 1, 0)):
        q = net(tube(P, R, seg, M["peint_gant"]), 18)
        A, B = np.asarray(P[0], float), np.asarray(P[-1], float)

        def joint(X, N):                                         # les bouts de chaque phalange plongent dans l'ombre
            t = (X - A) @ (B - A) / float((B - A) @ (B - A))
            return mel(ton(X, N), NU * 1.6, np.maximum(sstep(.24, .02, t), sstep(.78, .98, t)) * .80)
        o.append(teint(q, joint, lu))
        return q
    # avant-bras qui sort de terre derriere, canon d'armure evase, paume dressee face au joueur
    piece_(spline([(-62, 0, -10), (-54, 0, 18), (-42, 0, 40), (-30, 0, 56)], 7), [27, 25, 22, 24, 28, 25, 21], 9)
    q = tour([(24, -9), (31, -4), (36, 4), (33, 6), (25, 0)], 11, "peint_gant", angle=16, cap=False)
    o.append(teint(vers(q, (.50, 0, .87), (-40, 0, 44)), ton, lu))
    v = fonds([(limb([(-26, -26, 66), (-24, 26, 66)], [17, 17]), 0), (limb([(-18, -36, 92), (-16, 0, 98), (-18, 34, 93)], [15, 17, 14]), 12), (limb([(-26, 0, 54), (-20, 0, 86)], [18, 20]), 10), ("-", ell((12, 0, 80), (20, 26, 24)), 6)], 2.4)
    q = fige(tailler(v.mesh(v.D, M["peint_gant"], 520, 1), 10, .8, 20, 4))
    o.append(teint(q, ton, lu))
    for i in range(3):                                           # lames articulees sur le dos de la main
        z = 64 + i * 13
        G = np.array([[(-34 + 3.5 * i - 7 * k + 12 * (abs(y) / 38) ** 2.2, y, z + 11 * k + 3 * math.cos(y / 38 * 1.4)) for y in np.linspace(-37, 37, 9)] for k in (0, .55, 1.12)])
        o.append(drap(G, 2.6, "peint_gant", ton, lu, 16))
    # quatre doigts en crochets : phalanges emboitees, griffes vers le joueur
    for k in range(4):
        y = (-36, -12, 12, 34)[k]
        l = (.92, 1.08, 1.0, .82)[k]
        ec = (-.22, -.07, .08, .24)[k]
        B = A3(-14, y, 100)
        J = [B, B + A3(20 * l, 30 * ec, 34 * l), B + A3(56 * l, 74 * ec, 30 * l), B + A3(78 * l, 100 * ec, -10 * l), B + A3(74 * l, 104 * ec, -48 * l)]
        for m in range(3):
            A, C = J[m], J[m + 1]
            r = (12.5, 11.0, 9.4)[m] * (.92 + .08 * l)
            d = C - A
            piece_([A - d * .06, A + d * .16, A + d * .60, A + d * .92, C + d * .04], np.array([.70, 1.02, .84, 1.12, .72]) * r)
            n = unit(np.cross(d, (0, 1, 0))) * -1
            n = n if n[2] > 0 else -n
            c = C - d * .04 + n * r * .82                        # cloutage des jointures
            o.append(teint(losange([c - unit(d) * 5 - n * 3, c + n * 5.5, c + unit(d) * 9 - n * 2], [5.0, 4.0, .4], [2.6, 2.4, .3], "peint_gant", (0, 1, 0)), lambda P, N: CL, .22))
        A, C = J[3], J[4]
        o.append(teint(losange([A + (0, 0, 5), A + (C - A) * .3 + (3, 0, 0), A + (C - A) * .7 + (2, 0, 0), C - (4, 0, 0)], [8.0, 7.4, 4.6, 0], [7.4, 6.4, 3.8, 0], "peint_gant", (0, 1, 0)), lambda P, N: mel(CL, VI, sstep(80, 100, P[:, 2]) * .8), .22))
    J = [A3(-22, 38, 74), A3(-2, 66, 82), A3(26, 74, 70), A3(46, 62, 46)]      # pouce
    for m in range(2):
        d = J[m + 1] - J[m]
        r = (13, 10.6)[m]
        piece_([J[m] - d * .1, J[m] + d * .2, J[m] + d * .65, J[m] + d * .95, J[m + 1] + d * .05], np.array([.75, 1.02, .85, 1.12, .7]) * r)
    d = J[3] - J[2]
    o.append(teint(losange([J[2] - d * .1, J[2] + d * .3, J[2] + d * .7, J[3] + d * .15], [8.6, 7.4, 4.4, 0], [7, 6, 3.4, 0], "peint_gant", (.6, .5, .6)), lambda P, N: CL, .22))
    # rune eteinte dans la paume, lambeaux de brume qui trainent derriere et au sol
    o.append(vers(tour([(12, 0), (13.5, 1.5), (11.5, 2.4), (9.5, 1.2)], 10, "ame", angle=20, cap=False), (1, 0, .15), (-9.5, 0, 80)))
    o.append(runes([((-8.0, 0, 80), (0, 1, 0), (0, 0, 1), (1, 0, .1))], 14, "ame", 3, 1.0, .13))
    g = np.random.default_rng(8)
    for i in range(15):
        a = PI + (i - 7) * .30
        c = A3(-52, 0, 0) + polaire(a, 20) + (0, 0, 10 + 18 * g.random())
        l = g.uniform(38, 66) * (1 - .35 * abs(i - 7) / 7)
        d = polaire(a * .5 + PI * .5 + g.normal() * .12)
        P = spline([c + (10, 0, 0), c + d * l * .35 + (0, 0, g.uniform(4, 20)), c + d * l * .75 + (0, 0, g.uniform(-2, 10)), c + d * l * 1.2 + (0, 0, g.uniform(6, 26))], 7)
        o.append(losange(P, np.array([8, 9.5, 7.5, 4, 0]) * g.uniform(.7, 1.1), np.array([4, 3.4, 2.4, 1, 0]), "peint_gant", (0, 1, .5 * (-1) ** i), lambda t, b: np.r_[mel(VI * .8, CL, .25 + .6 * t), .08 + .22 * t], 16))
    for i, (p, d) in enumerate((((-34, -30, 60), (-30, -12, 12)), ((-36, 30, 62), (-32, 12, 10)), ((-24, -34, 100), (-34, -8, 18)), ((-20, 10, 112), (-36, 4, 22)), ((-26, 34, 98), (-30, 10, 20)))):
        p, d = A3(*p), A3(*d)
        P = spline([p + (8, 0, 0), p + d * .4 + (0, 0, 5), p + d * .9 - (0, 0, 3), p + d * 1.6 + (0, 0, 6)], 6)
        o.append(losange(P, [7, 7, 4.6, 0], [3.6, 2.6, 1.6, 0], "peint_gant", (0, 1, .4), lambda t, b: np.r_[mel(VI, CL, .3 + .6 * t), .08 + .24 * t], 16))
    o.append(tour([(28.5, -2.4), (30.4, -1.4), (30.4, 1.4), (28.5, 2.4)], 12, "equipe", angle=20, cap=False))
    vers(o[-1], (.46, 0, .88), (-49, 0, 28))
    fin60(o, "MainFantome", 4000, VUES_S, True, e=.86)


# ================================================================== 75 Kahiko : galet de lave
def ecorce(n, R, gap, haut, mat, col, seed=1, r2=1.0):
    """Sphere en plaques : cellules de Voronoi separees par des fentes. R et haut : fonctions de la direction ou constantes."""
    import bmesh
    g = np.random.default_rng(seed)
    S = np.array([(math.sqrt(1 - z * z) * math.cos(i * 2.39996), math.sqrt(1 - z * z) * math.sin(i * 2.39996), z) for i, z in enumerate(np.linspace(1 - 1 / n, -1 + 1 / n, n))])
    S = unit(S + g.normal(size=S.shape) * .16)
    b = bmesh.new()
    vs = [b.verts.new(tuple(p)) for p in S]
    bmesh.ops.convex_hull(b, input=vs)
    b.verts.index_update()
    ix = {v: i for i, v in enumerate(vs)}
    C = [[] for _ in range(n)]
    for f in b.faces:
        k = [ix[v] for v in f.verts]
        c = unit(np.cross(S[k[1]] - S[k[0]], S[k[2]] - S[k[0]]))
        c = c if c @ S[k[0]] > 0 else -c
        for i in k:
            C[i].append(c)
    b.free()
    T = Tas()
    ecorce.centres = []
    for i in range(n):
        if len(C[i]) < 3:
            continue
        P = np.array(C[i])
        u = unit(np.cross(S[i], (.2, .3, .9)))
        w = np.cross(S[i], u)
        P = P[np.argsort(np.arctan2(P @ w, P @ u))]
        m = unit(P.mean(0))
        ecorce.centres.append(unit(m * (1, 1, r2)))
        h = haut * g.uniform(.65, 1.35)
        Q = []
        for k, r in ((1 - gap, R - 2.5), (1 - gap * 1.4, R + h * .62), (1 - gap * 3.0, R + h)):
            Q += [unit(m + (p - m) * k * g.uniform(.96, 1.03)) * r for p in P]
        Q.append(m * (R + h * g.uniform(1.0, 1.35)))
        q = len(P)
        F = [(j_ * q + a, j_ * q + (a + 1) % q, (j_ + 1) * q + (a + 1) % q, (j_ + 1) * q + a) for j_ in range(2) for a in range(q)] + [(2 * q + a, 2 * q + (a + 1) % q, 3 * q) for a in range(q)]
        T.ajoute(np.array(Q) * (1, 1, r2), F, np.asarray(col(g, m)))
    return T.fin(mat, 10, "ecorce")


def galetlave():
    debut(.9)
    peinte("peint_basalte", .70, edge=2.0, ao=8, bump=.6, genre="pierre")
    lueur("lave", (1.0, .20, .012), .95, lo=.75, hi=1.5)
    feux()
    o = [net(place(H.blob((0, 0, 0), (30, 29, 27), "lave", sub=2)), 0)]
    q = ecorce(19, 30.0, .105, 5.4, "peint_basalte", lambda g, m: mel(A3(.085, .080, .100), A3(.030, .026, .036), g.random()) * (1.35 if m[2] > .4 else 1), 5, .92)
    o.append(q)
    # signes de tatouage : dents de scie qui rougeoient sur deux plaques
    for d in ((.35, -.60, .72), (-.25, .62, .74), (.75, .55, .35)):
        d = max(ecorce.centres, key=lambda m: float(m @ unit(d)))      # au milieu d'une plaque
        u = unit(np.cross((0, 0, 1), d))
        w = np.cross(d, u)
        P = []
        for i in range(7):
            p, n = touche_(q, d * 80 + u * (i - 3) * 2.9 + w * (3.6 if i % 2 else -3.2), -d)
            s = u * (i - 3) * 2.9 + w * (3.6 if i % 2 else -3.2)
            r = float(np.linalg.norm(p))                         # un rayon tombe dans une fente ressort de l'autre cote : on reste sur la croute
            P.append(p + d * .3 if p @ d > 0 and r > 33.5 else d * math.sqrt(34.9 ** 2 - s @ s) + s)
        o.append(net(tube(P, [1.0] * 7, 4, M["lave"]), 20))
    # langues de feu et cendres arrachees vers l'arriere
    g = np.random.default_rng(4)
    for i in range(9):
        a = i * TAU / 9 + g.uniform(-.2, .2)
        e = A3(0, math.cos(a), math.sin(a))
        r = g.uniform(17, 27)
        l = g.uniform(26, 50)
        c = A3(-16 - (27 - r) * .5, 0, 0) + e * r
        P = spline([c + (10, 0, 0), c + A3(-l * .35, 0, 2) + e * 3.5, c + A3(-l * .7, 0, 1) - e * 2.5, c + A3(-l, 0, 6) - e * 1], 6)
        o.append(losange(P, np.array([6, 6.6, 4.6, 2.2, 0]) * g.uniform(.7, 1.0), [4, 3.6, 2.4, 1.2, 0], "feu" if i % 3 else "feu2", np.cross((1, 0, 0), e), None, 0))
    for i in range(7):
        p = A3(-g.uniform(36, 68), g.uniform(-22, 22), g.uniform(-14, 22))
        r = g.uniform(2.2, 4.4)
        if i % 2:
            o.append(teint(boule(p, (r * 1.2, r, r * .8), "peint_basalte", 1, 8), A3(.05, .045, .06)))
        o.append(boule(p + (-r * 1.3, 0, .6), r * .55, "feu2", 1))
    a = np.linspace(-.9, 2.2, 9)                                 # lien de l'equipe : fibre tressee autour de la pierre
    P = [unit(A3(math.sin(x), .25 + .1 * math.sin(3 * x), math.cos(x))) * (35.7, 35.7, 33.4) for x in a]
    o.append(net(tube(P, [.3, 2.0, 2.2, 2.2, 2.2, 2.2, 2.2, 2.0, .3], 4, M["equipe"]), 26))
    tourne(o, (4, 0, 0))
    fin60(o, "GaletLave", 2500)


# ================================================================== 76 Gudrun : bloc de muraille et porte dressee
def gudrun76():
    peinte("peint_pierre", .86, edge=1.7, ao=12, bump=.6, genre="pierre")
    peinte("peint_porte", .70, edge=1.6, ao=10, bump=.55, streak=(1, 1, .10), genre="bois")
    mk("fer_p", (.080, .084, .100), .42, .85, lo=.36, hi=2.7, edge=2.3, ao=8, genre="metal")
    mk("fer_q", (.260, .275, .320), .32, .9, lo=.38, hi=1.9, edge=2.2, ao=6, genre="metal")
    lueur("rune", (.22, .74, 1.0), .90)


def penture(pts, e=1.3, mat="fer_p"):
    """Ferrure decoupee a plat dans (y, z), tournee vers +X."""
    q = plaque(pts, e, mat, b=.10)
    V = getV(q)
    setV(q, np.stack([V[:, 2], V[:, 0], V[:, 1]], 1))
    return q


def blocmur():
    debut(1.1)
    gudrun76()
    AR, GR_ = A3(.135, .180, .255), A3(.250, .285, .335)
    g = np.random.default_rng(12)
    T = Tas()
    B = [((0, -38, -26), (30, 26, 18)), ((1, 22, -27), (29, 33, 17)), ((-1, -46, 9), (28, 18, 16)), ((0, 46, 10), (28, 19, 18)), ((0, -36, 42), (27, 28, 16)), ((-1, 26, 44), (27, 34, 15)), ((0, -45, 68), (25, 17, 12)), ((0, 41, 67), (25, 19, 10))]
    for i, (c, d) in enumerate(B):
        T.pave(c, d, mel(AR, GR_, g.random()) * g.uniform(.85, 1.15), 3.2, i, (g.normal() * 1.2, g.normal() * 1.2, g.normal() * 1.6), .9, coins=.34)
    T.pave((0, 0, 8), (33.5, 27, 23), GR_ * 1.15, 4.0, 30, (0, 0, 0), .5, coins=.12)      # pierre maitresse gravee
    o = [T.fin("peint_pierre", 12, "blocs")]
    for i, (p, r) in enumerate((((-6, 4, 63), 7), ((10, -8, 62), 5.5), ((12, 12, 61), 4.5), ((24, 30, 61), 4.0))):      # gravats restes sur le dessus
        q = tailler(H.blob((0, 0, 0), (r * 1.2, r, r * .8), "peint_pierre", sub=1), 4, .9, 12, i)
        o.append(teint(place(q, p, (g.uniform(0, 90), 0, g.uniform(0, 90))), AR * 1.2))
    for s in (1, -1):
        # grande rune et deux signes, creuses dans un cadre de fer
        L = [penture([(-21, -17), (21, -17), (24, -12), (24, 12), (21, 17), (-21, 17), (-24, 12), (-24, -12)], 1.0, "fer_p")]
        L.append(penture([(-18.5, -14), (18.5, -14), (20.5, -10), (20.5, 10), (18.5, 14), (-18.5, 14), (-20.5, 10), (-20.5, -10)], 1.6, "fer_q"))
        L[1].data.materials[0] = M["peint_pierre"]
        teint(L[1], A3(.030, .048, .085))
        o_ = tourne(L, (33.0, 0, 8))
        o_.append(runes([((34.8, 0, 8), (0, 1, 0), (0, 0, 1), (1, 0, 0))], 23, "rune", 6 if s > 0 else 9, 1.3, .13))
        o_.append(runes([((29.6, -54, 43), (0, 1, 0), (0, 0, 1), (1, 0, 0)), ((29.4, 30, 45), (0, 1, 0), (0, 0, 1), (1, 0, 0)), ((31.6, 26, -27), (0, 1, 0), (0, 0, 1), (1, 0, 0))], 15, "rune", 3 + s, 1.1, .13))
        a = [(29, y, z) for y, z in ((-21, -9), (21, -9), (-21, 25), (21, 25))]
        o_.append(rivets_(np.array(a) + (5.0, 0, 0), [(1, 0, 0)] * 4, 2.4, "fer_q", 5))
        # agrafes qui tiennent les pierres
        for y, z, r in ((-37, 26, 12), (40, 28, -8), (-6, -24, 90), (-8, 46, 90)):
            q = penture([(-2.6, -12), (2.6, -12), (4.6, -16), (0, -20), (-4.6, -16)][::-1] + [(-2.6, 12), (-4.6, 16), (0, 20), (4.6, 16), (2.6, 12)][::1], 1.2, "fer_p") if False else penture([(-4.8, -16), (0, -20), (4.8, -16), (2.6, -11), (2.6, 11), (4.8, 16), (0, 20), (-4.8, 16), (-2.6, 11), (-2.6, -11)], 1.6, "fer_p")
            o_.append(place(q, (30.4, y, z), (r, 0, 0)))
        o += tourne(o_, r=(0, 0, 0 if s > 0 else 180))
    # eclats de porte bleue encore pris dans les gonds
    for i, (y, h, k) in enumerate(((-11, 30, 1.0), (1, 38, .8), (13, 24, 1.15))):
        P = Tas()
        P.pave((0, 0, 0), (4.0, 5.6, h / 2), A3(.040, .130, .300) * k, 1.0, i, (g.normal() * 4, g.normal() * 3, 0), .3, coins=.5)
        o.append(place(P.fin("peint_porte", 12), (-4 + 5 * i, y, 60 + h / 2 - 6)))
    o.append(haillon([(4, 13, 82), (10, 18, 84), (17, 23, 77), (24, 27, 80)], 5, "equipe", 3, 6, (0, 1, .5), .5))
    fin60(o, "BlocMur", 4000, (("trois quarts", -38, 26), ("jeu", -62, 56), ("face", 0, 8), ("jeu dos", 140, 56)))


def portemur():
    debut(1.0)
    gudrun76()
    AR, GR_, BL = A3(.150, .185, .250), A3(.285, .315, .360), A3(.034, .125, .310)
    g = np.random.default_rng(5)
    T = Tas()
    for s in (1, -1):                                            # piedroits
        z = -8
        for i, h in enumerate((36, 30, 34, 28, 30)):
            w = 9.0 + 3.0 * (i % 2)
            T.pave((g.uniform(-1, 1), s * (62.5 - w), z + h / 2), (18 + g.uniform(-1.5, 1.5) - (i > 3) * 2, w, h / 2 - .3), mel(AR, GR_, g.random()) * g.uniform(.85, 1.15), 2.6, i + 9 * (s > 0), (g.normal(), g.normal(), g.normal() * 1.2), .6, coins=.26)
            z += h
    for i, (y, z, w, h, r) in enumerate(((-38, 157, 25, 12, -14), (0, 166, 17, 15, 0), (38, 157, 25, 12, 14), (-49, 177, 13, 9, 0), (0, 187, 15, 8, 0), (48, 176, 14, 9, 0))):      # linteau en arc et trois creneaux
        T.pave((g.uniform(-1, 1), y, z), (17.5 - 2 * (i > 2) + 2.5 * (i == 1), w, h), mel(AR, GR_, g.random()) * (1.15 if i == 1 else g.uniform(.9, 1.1)), 2.8, 40 + i, (r, 0, g.normal() * 1.2), .6, coins=.24)
    T.pave((0, 0, -2), (22, 61, 7), AR * .9, 2.4, 70, (0, 0, 0), .5, coins=.3)
    o = [T.fin("peint_pierre", 12, "pierres")]
    P = Tas()
    for i in range(7):                                           # planches bleues, ecaillees, une fendue
        y = (i - 3) * 13.8
        h = 152 - abs(i - 3) * 2
        c = BL * g.uniform(.65, 1.35) * (1, g.uniform(.9, 1.15), 1)
        P.pave((g.uniform(-.8, .8), y, h / 2 + 2), (6.0 + g.uniform(-.8, .8), 6.7, h / 2), c, 1.1, 90 + i, (g.normal() * .3, g.normal() * .4, 0), .3, coins=.2)
    o.append(P.fin("peint_porte", 12, "planches"))
    for s in (1, -1):
        L = []
        for k, z in enumerate((26, 122)):                        # pentures en fer de lance
            for d in (1, -1):
                L.append(place(penture([(d * 50, -6), (d * 50, 6), (d * 18, 4.6), (d * 14, 10.5), (d * 2, 0), (d * 14, -10.5), (d * 18, -4.6)][::d], 1.8, "fer_p"), (7.6, 0, z)))
                L.append(rivets_([(9.2, d * y, z) for y in (44, 34, 24)], [(1, 0, 0)] * 3, 2.4, "fer_q", 5))
        L.append(place(penture([(-48, -5), (48, -5), (48, 5), (-48, 5)], 1.6, "fer_p"), (7.2, 0, 54)))
        L.append(runes([((9.2, y, 54), (0, 1, 0), (0, 0, 1), (1, 0, 0)) for y in (-38, -25, -12, 12, 25, 38)], 8.6, "rune", 5 + s, .9, .16))
        L.append(runes([((21.0, 0, 167), (0, 1, 0), (0, 0, 1), (1, 0, 0))], 19, "rune", 2 + s, 1.2, .14))
        for d in (1, -1):
            L.append(runes([((19.6, d * 52, 42), (0, 1, 0), (0, 0, 1), (1, 0, 0)), ((19.6, d * 52, 104), (0, 1, 0), (0, 0, 1), (1, 0, 0))], 12, "rune", 8 + d, 1.0, .15))
        o += tourne(L, r=(0, 0, 0 if s > 0 else 180))
        # heurtoir : visage de fer renfrogne, anneau dans les dents
        v = fonds([(ell((0, 0, 0), (7, 15, 18)), 0), (limb([(5, -13, 7), (9, 0, 5), (5, 13, 7)], [3.0, 3.6, 3.0]), 1.6), (limb([(8, 0, 4), (13.5, 0, -4)], [2.4, 3.8]), 1.4), (miy(ell((6, 8, -5), (4.4, 5, 4.4))), 2), (limb([(5, -9, -12), (8, 0, -10), (5, 9, -12)], [2.2, 2.6, 2.2]), 1.2), (limb([(4, 0, -16), (5, 0, -24)], [6.0, 1.6]), 3), ("-", miy(ell((8.8, 6.0, 1.0), (3.4, 3.6, 2.2))), .8), ("-", limb([(9, -7, -14.6), (10.4, 0, -14.0), (9, 7, -14.6)], [1.5, 1.9, 1.5]), .6)], 1.05)
        q = fige(tailler(v.mesh(v.D, M["fer_q"], 340, 1), 5, .8, 20, 3))
        K = [q]
        for d in (1, -1):
            K.append(boule((6.6, d * 6.0, .8), 2.3, "rune", 1))
            K.append(net(pointe([(1, d * 11, 12), (4, d * 18, 19), (3, d * 17, 27)], 3.2, .3, "fer_p", 6, 5), 20))
        b = np.linspace(0, TAU, 12)
        K.append(net(tube(np.stack([11.5 + 1.6 * np.cos(b), 11.5 * np.sin(b), -24 + 11.5 * np.cos(b)], 1), [2.0] * 12, 5, M["fer_p"]), 24))
        o += tourne(K, (s * 7.0, 0, 92), (0, 0, 0 if s > 0 else 180))
    o.append(haillon([(20, -34, 172), (28, -35, 168), (27, -33, 148), (31, -36, 130)], 7.5, "equipe", 3, 7, (0, 1, 0), .5))
    fin60(o, "PorteMur", 4000, VUES_S, True)


# ================================================================== 77 Sigebert : boulet royal
def bouletroi():
    debut(1.2)
    peinte("peint_fonte", .50, .75, edge=2.3, ao=10, bump=.6, genre="metal")
    mk("acier_r", (.330, .340, .380), .28, .95, lo=.38, hi=1.9, edge=2.5, ao=6, genre="metal")
    mk("or_r", (.620, .350, .070), .28, .95, lo=.36, hi=1.7, edge=2.3, ao=6, genre="metal")
    mk("fer_c", (.080, .080, .092), .42, .85, lo=.36, hi=2.7, edge=2.2, ao=5, genre="metal")
    lueur("rubis", (1.0, .05, .07), .65)
    R = 33.0
    q = tailler(H.blob((0, 0, 0), (R,) * 3, "peint_fonte", sub=3), 13, .85, 14, 5)
    fo = lambda P, N: mel(mel(A3(.115, .110, .130), A3(.050, .046, .058), sstep(-.1, .3, fbm(P / 9, 3, 3))), A3(.260, .095, .035), sstep(.12, .32, fbm(P / 11 + 4, 3, 7)) * .75)
    o = [fige(teint(q, fo))]
    for r in ((0, 0, 0), (90, 0, 0), (90, 0, 90)):               # trois cercles d'or qui se croisent, comme un globe royal
        L = [tour([(R - 1, -5.0), (R + 2.4, -4.2), (R + 2.4, 4.2), (R - 1, 5.0)], 20, "or_r", angle=20, cap=False), cercl(R + 3.8, 1.5, 2.0, "acier_r", 20)]
        o += tourne(L, r=r)
    for d in ((1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1), (-1, 1, 1), (-1, 1, -1), (-1, -1, 1), (-1, -1, -1)):
        d = unit(d)
        o += vers([tour([(8.6, -3), (8.8, 1.0), (6.6, 3.0)], 7, "or_r", angle=18, cap=False), tour([(6.4, 1), (4.8, 8), (.01, 23)], 5, "acier_r", angle=14, cap=False)], d, d * R)
    for d in ((1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1)):
        d = A3(*d)
        o += vers([tour([(9.0, 0), (9.4, 3.4), (7.0, 5.2), (5.2, 4.6)], 8, "or_r", angle=18, cap=False), tour([(5.8, 3.4), (3.6, 7.2), (.01, 8.0)], 8, "rubis" if d[2] == 0 else "acier_r", angle=16, cap=False)], d, d * (R + .8))
    # couronne rivee au sommet
    n = 5
    V = []
    for i in range(n * 4):
        a = i * TAU / (n * 4)
        h = (15.5, 7.5, 5.0, 7.5)[i % 4]
        k = (1.24, 1.08, 1.04, 1.08)[i % 4]
        for z, r in ((0, 14.5), (h, 14.5 * k), (h, 14.5 * k - 2.6), (0, 11.6)):
            V.append((math.cos(a) * r, math.sin(a) * r, z))
    m = n * 4
    q = mesh("couronne", V, [(i * 4 + j_, ((i + 1) % m) * 4 + j_, ((i + 1) % m) * 4 + (j_ + 1) % 4, i * 4 + (j_ + 1) % 4) for i in range(m) for j_ in range(4)], M["or_r"])
    bpy_normales(q)
    if (getN(q)[::4, :2] * getV(q)[::4, :2]).sum() < 0:
        q.data.flip_normals()
    K = [net(q, 18), cercl(15.8, 1.7, 2.2, "acier_r", 16, (0, 0, 1.6))]
    for i in range(n):
        e = polaire(i * TAU / n)
        K.append(boule(e * 18.0 + (0, 0, 16.5), 2.3, "or_r", 1, 18))
    K.append(tour([(11.8, 1), (9.5, 7), (5, 10.4), (.01, 11.4)], 10, "equipe", angle=24, cap=False))
    o += tourne(K, (0, 0, R - .6))
    # attache et bout de chaine arrachee
    o.append(net(tube([(-R - 5 + 6.4 * math.cos(b), 0, 6.4 * math.sin(b)) for b in np.linspace(0, TAU, 11)], [2.3] * 11, 5, M["fer_c"]), 24))
    o += maillons([(-R - 9, 0, 0), (-R - 24, 4, 1), (-R - 42, -4, -3)], 5.0, 1.8, "fer_c", 7)
    tourne(o, (8, 0, -6), (0, 9, 0))
    fin60(o, "BouletRoi", 2500)


# ================================================================== 82 Bram : assiette de campagne
def assiette():
    debut(.55)
    peinte("peint_mets", .62, edge=1.2, ao=6, bump=.35, lo=.65, hi=1.2, genre=None)
    peinte("peint_croute", .78, edge=1.6, ao=8, bump=.7, lo=.55, hi=1.3, genre="pierre")
    peinte("peint_nappe", .92, edge=.9, ao=8, bump=.25, streak=(1, 1, .5), genre="tissu")
    mk("etain", (.250, .245, .260), .38, .9, lo=.38, hi=2.2, edge=2.0, ao=8, genre="metal")
    mk("bois_a", (.250, .130, .060), .75, lo=.5, hi=1.8, edge=1.4, ao=6, streak=(1, .1, 1), genre="bois")
    lueur("sauce", (.95, .085, .020), .35, lo=.6, hi=1.4)
    CROUTE, MIE, PIM, FRO, SAU = A3(.62, .290, .080), A3(.90, .66, .36), A3(.72, .035, .020), A3(.92, .60, .13), A3(.42, .105, .050)
    g = np.random.default_rng(3)
    o = []
    # torchon a carreaux, froisse, coins retournes
    L = []
    n = 8
    F_ = lambda u, v: A3((u - .5) * 78, (v - .5) * 78, 1.0 + 2.2 * abs(math.sin(u * 7 + v * 3)) * (1 if max(abs(u - .5), abs(v - .5)) > .36 else .2) + 5 * max(0, max(abs(u - .5), abs(v - .5)) - .42) * 6 * (1 if (u > .5) == (v > .5) else .2))
    for i in range(n):
        for j_ in range(n):
            if 1 < i < 6 and 1 < j_ < 6:
                continue
            u, v = i / n, j_ / n
            c = PIM * 1.0 if (i + j_) % 2 else A3(.86, .72, .50)
            L.append(([F_(u, v), F_(u + 1 / n, v), F_(u + 1 / n, v + 1 / n), F_(u, v + 1 / n)], c * g.uniform(.82, 1.12)))
    o += tourne([damier(L, "peint_nappe")], r=(0, 0, 20))
    # plat d'etain martele, planche dessous
    o.append(tour([(28, .4), (31, 1.2), (37.5, 5.6), (39.5, 8.4), (38.2, 9.4), (31, 6.4), (27, 5.2), (.01, 5.0)], 20, "etain", angle=18, cap=False))
    a = np.arange(10) * TAU / 10
    o.append(rivets_(cercle(a) * 35.4 + (0, 0, 8.0), [(0, 0, 1)] * 10, 1.7, "or_p", 5))
    # miche entaillee, une tranche posee devant
    v = fonds([(limb([(-13, -14, 13), (-10, 0, 15), (-13, 14, 13)], [11, 13.5, 11]), 0)] + [("-", limb([(-26, y - 4, 27.5), (-2, y + 4, 27.5)], [2.0, 2.0]), .8) for y in (-13, -3, 7, 17)], 1.6)
    q = fige(tailler(v.mesh(v.D, M["peint_croute"], 440, 1), 6, .85, 14, 3))
    o.append(teint(q, lambda P, N: mel(mel(A3(.34, .120, .034), CROUTE, sstep(8, 22, P[:, 2] + 4 * fbm(P / 6, 2, 3))), A3(.150, .050, .018), sstep(.06, .30, fbm(P / 7 + 4, 3, 8)) * .75)))
    for y in (-17, -7.5, 10, 18.5):                              # grignes : la mie eclate entre deux levres brulees
        X = [touche_(q, (x, y + (x + 12) * .42, 60), (0, 0, -1)) for x in (-22, -16, -9, -3)]
        for dy, w, e, c, up in ((0, 2.7, .7, MIE, .25), (2.5, 1.1, 1.5, A3(.130, .042, .014), .5), (-2.5, .9, 1.1, A3(.210, .070, .020), .3)):
            o.append(losange([p + n * up + (0, dy, 0) for p, n in X], [0, w, w, 0], [.1, e, e, .1], "peint_croute", (0, 1, 0), lambda t, b, c=c: c))
    S_ = [teint(tour([(8.8, -1.8), (10.2, -1.2), (10.2, 1.2), (8.8, 1.8)], 10, "peint_mets", angle=20, cap=False), CROUTE), teint(tour([(.01, 0), (9.0, 0)], 10, "peint_mets", cap=False, dedans=True), MIE), teint(tour([(9.0, 1.75), (.01, 1.9)], 10, "peint_mets", cap=False), MIE)]
    o += tourne(S_, (6, 13.5, 11.5), (0, 62, 12))
    # quartier de fromage a trous
    V, h = [], 12.5
    P2 = [(0, 0), (22, -7.5), (23.6, 0), (22, 7.5)]
    q = mesh("fromage", [(x, y, z) for z in (0, h) for x, y in P2], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], M["peint_mets"])
    apply_mod(q, "BEVEL", width=.9, segments=1)
    F = [net(teint(q, lambda P, N: mel(FRO, A3(.82, .44, .07), sstep(21, 23, P[:, 0]))), 14)]
    for p, n_, r in (((8, -.5, h), (0, 0, 1), 2.0), ((16, 2.6, h), (0, 0, 1), 2.7), ((17, -3.8, h), (0, 0, 1), 1.5), ((12, -4.1, 6), (-.32, -.95, 0), 2.3), ((18, -6.2, 8.5), (-.32, -.95, 0), 1.6), ((14, 4.8, 5), (-.32, .95, 0), 2.4)):
        F.append(vers(teint(tour([(r, .06), (.01, .10)], 7, "peint_mets", cap=False), A3(.42, .200, .024)), n_, p))
    o += tourne(F, (3, -8, 6), (0, 0, -52))
    # saucisses grillees, nouees
    for i, (P, r) in enumerate((([(6, 22, 11), (17, 21, 10), (27, 13, 10), (31, 3, 10)], 4.3), ([(8, 12, 9.5), (17, 11, 9.5), (24, 4, 9.5), (25, -5, 9.5)], 4.1))):
        n = 9
        t = np.linspace(0, 1, n)
        q = net(tube(spline(P, n), r * np.array([.30, .86, 1.0, 1.03, 1.0, 1.03, 1.0, .86, .30]), 7, M["peint_mets"]), 28)
        o.append(teint(q, lambda A, N: mel(mel(SAU, A3(.70, .240, .090), sstep(.2, .9, N[:, 2])), A3(.100, .030, .020), sstep(.55, .85, np.sin((A[:, 0] - A[:, 1]) * .85)) * sstep(.1, .6, N[:, 2]) * .9)))
        for p, d in ((A3(*P[0]), unit(A3(*P[0]) - A3(*P[1]))), (A3(*P[-1]), unit(A3(*P[-1]) - A3(*P[-2])))):
            o.append(teint(losange([p - d * .6, p + d * 1.4, p + d * 3.8], [1.2, .7, 1.9], [1.0, .6, .5], "peint_mets"), SAU * 1.3))
    # piments, godet de sauce
    for i, (x, y, a, l) in enumerate(((-4, -26, 25, 17), (4, -30, 5, 15), (-16, -27, 60, 14), (-29, 6, 100, 13))):
        d, e = polaire(math.radians(a)), polaire(math.radians(a + 90))
        c = A3(x, y, 10.5)
        o.append(teint(net(tube(spline([c - d * l * .45, c - d * l * .1 + e * 1.6, c + d * l * .3 + e * 1.0, c + d * l * .62 - e * 1.6], 6), [1.4, 2.7, 2.5, 1.9, 1.1, .08], 6, M["peint_mets"]), 26), lambda P, N: mel(PIM, A3(.95, .16, .06), sstep(.4, .9, N[:, 2]))))
        o.append(teint(net(pointe([c - d * l * .42, c - d * l * .62 + (0, 0, 1), c - d * l * .74 + e * 1.4 + (0, 0, 3)], 1.3, .4, "peint_mets", 4, 4), 20), A3(.10, .25, .03)))
    o.append(tour([(4.4, 0), (6.8, 2.2), (7.6, 7.2), (6.4, 7.6), (5.6, 5.2)], 11, "bois_a", c=(25, -17, 6.4), angle=20, cap=False))
    o.append(tour([(6.2, 5.6), (3.0, 6.0), (.01, 6.8)], 11, "sauce", c=(25, -17, 6.4), angle=0, cap=False))
    o.append(net(tube([(26, -18, 12), (30, -23, 18), (35, -30, 25)], [1.1, .9, 1.4], 4, M["bois_a"]), 20))
    # couteau plante dans la miche, faveur de l'equipe
    o.append(losange([(-14, 4, 24), (-15, 8, 33), (-15.4, 9.6, 37)], [2.4, 2.8, 2.0], [.5, .6, .5], "etain", (1, 0, 0)))
    o.append(net(tube([(-15.4, 9.6, 37), (-16.2, 13, 45), (-16.6, 14.6, 49)], [2.1, 2.4, 1.6], 6, M["bois_a"]), 22))
    o.append(haillon([(-15.6, 10.4, 39), (-20, 14, 40), (-25, 15, 34), (-29, 19, 31)], 2.4, "equipe", 2, 6, (0, 1, .5), .5))
    fin60(o, "Assiette", 4000, VUES_S, True)


# ================================================================== 86 Nayeli : graine qui germe
def graine():
    debut(.35)
    peinte("peint_cosse", .62, edge=1.8, ao=8, bump=.45, genre="bois")
    peinte("peint_feuil", .55, lueur_=True, edge=1.5, ao=6, bump=.2, genre=None)
    peinte("peint_terre", .95, edge=.8, ao=9, bump=.8, genre=None)
    lueur("pulpe", (1.0, .10, .46), .85)
    lueur("pollen", (1.0, .72, .18), .95)
    FU, FU2, VE, VE2 = A3(.86, .035, .34), A3(1.0, .36, .62), A3(.040, .230, .060), A3(.340, .640, .090)
    g = np.random.default_rng(3)
    o = []
    v = fonds([(ell((0, 0, -3), (30, 27, 10)), 0), (ell((-14, 12, -2), (13, 12, 8)), 4), (ell((16, -10, -2), (13, 11, 7)), 4), ("-", box((0, 0, -20), (60, 60, 20)), .4)], 1.7)
    q = fige(tailler(v.mesh(v.D, M["peint_terre"], 260, 1), 7, .8, 18, 4))
    o.append(teint(q, lambda P, N: mel(A3(.060, .038, .026), A3(.150, .092, .050), sstep(-.2, .3, fbm(P / 6, 3, 4)))))
    # cosse fendue : deux coquilles nervurees, pulpe fuchsia entre les deux
    o.append(net(H.blob((0, 0, 14), (11.5, 10.0, 13.5), "pulpe", sub=2), 0))
    for s in (1, -1):
        G = np.zeros((8, 8, 3))
        for i, t in enumerate(np.linspace(0, 1, 8)):             # du pied a la pointe
            for j_, u in enumerate(np.linspace(-1, 1, 8)):
                a = u * 1.42
                r = 17.5 * math.sin(min(PI * .96, .30 + t * 2.62)) ** .75 * (1 + .05 * math.cos(u * 9))
                G[i, j_] = (math.sin(a) * r * .95, s * (math.cos(a) * r * .86 + 1.5 + 9.0 * t ** 1.5), 2 + 33 * t - 5 * t * t * abs(u))
        co = lambda P, N: mel(mel(A3(.300, .125, .060), A3(.130, .050, .036), sstep(.2, .9, np.sin(np.arctan2(P[:, 0], np.abs(P[:, 1]) + 4) * 11))), FU * .75, sstep(24, 36, P[:, 2]) * .8)
        o.append(drap(G, np.interp(np.arange(8), [0, 3, 7], [2.6, 3.0, 1.2])[:, None] * np.ones((1, 8)), "peint_cosse", co, 0, 16))
    # crosse qui se deroule, cotyledons, trois feuilles en eventail
    t = np.linspace(0, 1, 18)
    P = [(0, 0, 18), (3, 1, 30), (5, 0, 42), (1, -1, 52)]
    C = list(spline(P, 9))
    c0 = A3(-7.5, -1, 52)
    for k in range(1, 12):
        a = k * .62
        r = 8.6 * (1 - k / 14)
        C.append(c0 + A3(math.cos(a) * r, .12 * k, math.sin(a) * r))
    C = np.array(C)
    q = net(tube(C, np.interp(np.linspace(0, 1, len(C)), [0, .4, .8, 1], [4.0, 3.0, 2.1, .9]), 6, M["peint_feuil"]), 24)
    o.append(teint(q, lambda P, N: mel(mel(VE, VE2, sstep(16, 46, P[:, 2])), FU2, sstep(50, 60, P[:, 2]) * .6), .10))
    o.append(boule(C[-1], 2.6, "pollen", 1))
    for i, (a, l, w, z, d) in enumerate(((20, 30, 8.4, 25, .50), (145, 28, 8.0, 27, .55), (262, 31, 8.6, 24, .42), (80, 20, 6.0, 38, .85), (215, 19, 5.6, 40, .9))):
        e = polaire(math.radians(a))
        c = A3(1.5, 0, z)
        X = [c, c + e * l * .30 + (0, 0, l * d * .5), c + e * l * .65 + (0, 0, l * d * .62), c + e * l + (0, 0, l * d * .25)]
        co1, co0 = (VE2, VE) if i < 3 else (FU2, FU)
        o.append(losange(spline(X, 6), np.array([.10, .62, 1.0, .82, .42, 0]) * w, 1.1, "peint_feuil", (-e[1], e[0], 0), lambda k, b, co0=co0, co1=co1: np.r_[mel(co0, co1, .25 + .5 * b + .25 * k), .10], 14, .38))
    # racines qui cherchent, petales tombes, pollen
    for i in range(8):
        a = i * TAU / 8 + g.uniform(-.2, .2)
        e, n = polaire(a), polaire(a + PI / 2)
        l = g.uniform(32, 44)
        X = spline([e * 9 + (0, 0, 9), e * 20 + n * g.normal() * 3 + (0, 0, 8.5), e * (l - 8) + n * g.normal() * 5 + (0, 0, 2.0), e * l + n * g.normal() * 6 + (0, 0, 1.0)], 6)
        o.append(teint(net(tube(X, [3.4, 3.0, 2.4, 1.8, 1.1, .1], 4, M["peint_cosse"]), 22), lambda P, N: mel(A3(.52, .30, .150), FU * .7, sstep(16, 6, np.hypot(P[:, 0], P[:, 1])) * .7)))
    for i in range(5):
        a = g.uniform(0, TAU)
        c, d = polaire(a, g.uniform(22, 34), 4.6), polaire(a + g.uniform(-1, 1), 1, .2)
        o.append(losange([c, c + d * 4 + (0, 0, 1), c + d * 10], [.6, 3.2, .3], .5, "peint_feuil", (-d[1], d[0], .2), lambda k, b: mel(FU, FU2, b * .7), creux=.35))
    for p, r in (((14, 12, 46), 1.7), ((-18, 8, 40), 1.5), ((8, -18, 52), 1.6), ((-10, -14, 62), 1.3), ((20, -6, 34), 1.4)):
        o.append(boule(p, r, "pollen", 1))
    o.append(net(tube([(3.6 + 4.6 * math.cos(x), .5 + 4.6 * math.sin(x), 33 + .8 * math.sin(2 * x)) for x in np.linspace(0, TAU, 9)], [1.5] * 9, 4, M["equipe"]), 28))
    o.append(haillon([(7, -3, 33), (12, -6, 34), (16, -8, 28), (20, -11, 25)], 2.6, "equipe", 3, 6, (0, 1, .4), .5))
    fin60(o, "Graine", 4000, VUES_S, True)


# ================================================================== 87 Absalon : menottes de l'outre-tombe
def menottes():
    debut(1.0)
    peinte("peint_fer", .48, .75, lueur_=True, edge=2.2, ao=7, bump=.5, genre="metal")
    peinte("peint_brume", .50, lueur_=True, edge=1.4, ao=8, bump=.1, lo=.7, hi=1.2, genre=None)
    mk("acier_m", (.330, .345, .380), .28, .95, lo=.38, hi=1.9, edge=2.4, ao=5, genre="metal")
    mk("fer_c", (.080, .082, .095), .42, .85, lo=.36, hi=2.7, edge=2.2, ao=5, genre="metal")
    lueur("ame", (.10, .95, .80), .85)
    TU, TC = A3(.020, .330, .310), A3(.62, .96, .88)
    fe = lambda P, N: mel(mel(A3(.125, .125, .145), A3(.050, .050, .062), sstep(-.1, .3, fbm(P / 7, 3, 3))), A3(.085, .310, .260), sstep(.06, .28, fbm(P / 8 + 6, 3, 9)) * .85)
    o = []
    for s in (1, -1):
        L = []
        # bracelet en deux machoires, a demi ouvertes ; pointes tournees vers le poignet
        for k in (1, -1):
            b = np.linspace(.10, PI - .05, 9)
            R = 20.0
            ou = .20
            P = []
            for x in b:
                p = A3(math.cos(x) * R, k * math.sin(x) * R, 0) - A3(-R, 0, 0)
                p = rot(0, 0, k * math.degrees(ou) * .9) @ p + A3(-R, 0, 0)
                P.append(p)
            q = net(tube(P, [5.2, 5.0, 5.4, 5.0, 5.4, 5.0, 5.4, 5.0, 5.2], 6, M["peint_fer"]), 20)
            V = getV(q).astype(float)
            V[:, 2] *= 1.35
            setV(q, V)
            L.append(teint(q, fe))
            for i in (1, 3, 5, 7):
                e = unit(P[i] - A3(-1, k * 3, 0))
                L.append(losange([P[i] - e * 4, P[i] - e * 8, P[i] - e * 12.5], [2.6, 2.0, 0], [2.4, 1.8, 0], "acier_m", (0, 0, 1)))
                L.append(rivets_([P[i] + e * 4.6], [e], 2.4, "acier_m", 5))
        L.append(tour([(5.2, -8.5), (6.4, -7), (6.4, 7), (5.2, 8.5)], 8, "acier_m", c=(-22, 0, 0), angle=20))
        # serrure a tete de mort simplifiee : boite, trou de clef qui luit
        K = Tas()
        K.pave((25, 0, 0), (6.5, 9.5, 8.5), A3(.17, .17, .20), 1.8, 3, (0, 0, 0), .3, coins=.2)
        L.append(K.fin("peint_fer", 12))
        for z in (1, -1):
            L += vers([tour([(2.8, 0), (2.5, .9), (.01, 1.1)], 8, "ame", angle=0, cap=False)], (0, 0, z), (25.5, 0, z * 8.4))
            L.append(losange([(24.5, 0, z * 8.8), (20.5, 0, z * 9.0)], [.8, 2.2], [.5, .6], "ame", (0, 1, 0)))
        o += tourne(L, (4, s * 36, 0), (s * 20, 6, s * 62))
    # chaine : elle part des charnieres et se tend vers l'arriere, un maillon rompu
    o += maillons([(-7, 17, 2), (-15, 11, 3), (-22, 0, 1), (-15, -11, 3), (-7, -17, 2)], 5.2, 1.8, "fer_c", 7)
    o += maillons([(-26, 0, 1), (-42, 3, -1), (-58, -3, 2)], 4.8, 1.7, "fer_c", 7)
    # ames turquoises qui tirent les fers : langues pales, trois bulles
    for i, (p, d, w) in enumerate((((-2, 44, 4), (-46, 6, 8), 8), ((-4, -44, 3), (-48, -5, 6), 8), ((-6, 22, 4), (-50, 6, 14), 7), ((-6, -24, 3), (-44, -9, 12), 7), ((14, 56, -2), (-44, 10, -2), 5.5), ((12, -57, -2), (-42, -9, 0), 5.5), ((-30, 0, 5), (-46, 2, 16), 6.5))):
        p, d = A3(*p), A3(*d)
        n = A3(0, 5 * (-1) ** i, 6)
        C = spline([p, p + d * .35 + n * .7, p + d * .7 - n * .5, p + d * 1.12 + n * .6], 7)
        o.append(losange(C, np.array([.5, 1, .95, .7, .4, 0]) * w, np.array([.4, .55, .45, .3, .15, 0]) * w, "peint_brume", (0, 1, .4 * (-1) ** i), lambda t, b: np.r_[mel(mel(TU, A3(.10, .62, .56), .5 * t + .3 * b), TC, sstep(.45, 1.0, t) * .85), .10 + .24 * t], 18))
    for p, r in (((-36, 22, 12), 3.6), ((-48, -20, 14), 2.8), ((26, 6, 12), 2.6), ((-62, 10, 8), 2.0)):
        o.append(teint(boule(p, r, "peint_brume", 1, 0), lambda P, N: mel(A3(.10, .62, .56), TC, sstep(-.2, .8, N[:, 2])), .30))
    o.append(haillon([(-4, 18, -2), (-12, 22, -5), (-18, 20, -13), (-28, 24, -15)], 3.4, "equipe", 5, 6, (0, 1, .3), .5))
    tourne(o, (6, 0, 0))
    fin60(o, "Menottes", 2500)


# ================================================================== Lancement
PIECES = [("Bombe", bombe), ("BulleEau", bulleeau), ("Perle", perle), ("ChampiPiege", champipiege), ("BombeArtif", bombeartif), ("Petard", petard), ("MurGlace", murglace), ("MurSable", mursable), ("Corbeau", corbeau), ("Abeille", abeille), ("PiegeRail", piegerail), ("FlecheVerre", flecheverre), ("OiseauVerre", oiseauverre), ("PinceOurs", pinceours), ("EventailLame", eventaillame), ("Piquant", piquant), ("JavelotFer", javelotfer), ("Cercueil", cercueil), ("Bille", bille), ("Dague", dague), ("EtoileCuivre", etoilecuivre), ("Aiguille", aiguille), ("BoiteSurprise", boitesurprise), ("Grappin", grappin), ("Fiole", fiole), ("De", de), ("CarteJeu", cartejeu), ("CerfFantome", cerffantome), ("LameObsidienne", lameobsidienne), ("HarponTreuil", harpontreuil), ("Fut", fut), ("MainFantome", mainfantome), ("GaletLave", galetlave), ("BlocMur", blocmur), ("PorteMur", portemur), ("BouletRoi", bouletroi), ("Assiette", assiette), ("Graine", graine), ("Menottes", menottes)]


def livre(noms=None):
    """Copie les pieces controlees dans Saved/Art. N'ecrase jamais rien : un nom deja pris est laisse a son auteur."""
    for nom, _ in PIECES:
        if noms and nom.lower() not in noms:
            continue
        L = ["SM_P_%s.mesh" % nom] + ["T_P_%s_%s.png" % (nom, k) for k in "CNM"]
        if not all(os.path.exists(os.path.join(ESSAI, f)) for f in L):
            log("MANQUE", nom)
            continue
        if any(os.path.exists(os.path.join(ART, f)) for f in L):
            log("DEJA LA, laisse tel quel", nom)
            continue
        for f in L:
            with open(os.path.join(ESSAI, f), "rb") as a, open(os.path.join(ART, f), "xb") as b:      # x : echoue si le fichier existe
                shutil.copyfileobj(a, b)
        log("livre", nom)


if __name__ == "__main__":
    T_ = {f.__name__: f for _, f in PIECES}
    A_ = sys.argv[sys.argv.index("--") + 1:]
    if A_[0] == "livre":
        livre([a.lower() for a in A_[1:]] or None)
        A_ = []
    for what in A_:
        CO.CUIT[0] = not what.startswith("k_")
        try:
            T_[what[2:] if what.startswith("k_") else what]()
        except Exception:                                        # un croquis rate n'arrete pas les suivants
            import traceback
            print("RATE", what, traceback.format_exc()[-1100:], flush=True)
    log("FINI")
