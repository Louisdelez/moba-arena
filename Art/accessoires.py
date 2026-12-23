"""Objets poses et projectiles des champions (SM_P_...).  Avant = +X, gauche = +Y ; objets poses a z=0, projectiles centres sur l'origine.

Croquis : blender -b --factory-startup -P Art/accessoires.py -- k_etoile  -> Saved/Art/preview/K_SM_P_Etoile.png
Complet : blender -b --factory-startup -P Art/accessoires.py -- etoile    -> SM_P_Etoile.mesh, T_P_Etoile_*.png, apercus
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from compagnons import *

VUES_P = (("jeu", -40, 48), ("face", -8, 12), ("cote", -90, 8), ("dessus", -90, 82))
VUES_O = (("jeu", -35, 42), ("face", 0, 8), ("cote", -90, 8), ("dos", 150, 34))


# ------------------------------------------------------------------ Petits outils
def tourne(L, loc=(0, 0, 0), r=(0, 0, 0), s=1.0):
    for q in L:
        place(q, loc, r, s)
    return L


def anneau(R, w, e, mat, seg=28, r=(0, 0, 0), c=(0, 0, 0), angle=30):
    """Cercle plat : rayon exterieur R, demi-hauteur w, epaisseur e ; axe z."""
    return tour([(R - e, -w), (R - e * .25, -w), (R, -w * .6), (R, w * .6), (R - e * .25, w), (R - e, w), (R - e, -w)], seg, mat, r, c, angle, cap=False)


def tx(P, seg, mat, c=(0, 0, 0), angle=30, cap=True):
    """Piece tournee autour de l'axe X : P = [(rayon, x)]."""
    return tour(P, seg, mat, (0, 90, 0), c, angle, cap=cap)


def cailloux(n, r0, r1, t, mat, seed=1, z=0.0, secteur=(0, 360)):
    """Eclats de pierre a pans, poses en couronne, dans un seul maillage."""
    g = np.random.default_rng(seed)
    q0 = grid_box(1)
    B = getV(q0).astype(float)
    F0 = [tuple(p.vertices) for p in q0.data.polygons]
    bpy.data.objects.remove(q0)
    V, F = [], []
    for i in range(n):
        a, r = math.radians(g.uniform(*secteur)), g.uniform(r0, r1)
        s = g.uniform(*t) * np.array([1.0, g.uniform(.6, 1), g.uniform(.45, .8)])
        X = (B * (1 + g.uniform(-.25, .25, B.shape))) * s
        c_, s_ = math.cos(g.uniform(0, TAU)), math.sin(g.uniform(0, TAU))
        X = X @ rot(g.uniform(-25, 25), g.uniform(-25, 25), g.uniform(0, 360)).T
        k = len(V)
        X = X + (math.cos(a) * r, math.sin(a) * r, z + s[2] * .28)
        X[:, 2] = np.maximum(X[:, 2], 0)
        V += list(X)
        F += [tuple(k + j_ for j_ in f) for f in F0]
    o = mesh("cailloux", V, F, M[mat])
    bpy_normales(o)
    return net(o, 10)


def maillons(P, r, e, mat, seg=8):
    """Chaine le long d'un trajet : maillons ovales, un sur deux tourne d'un quart."""
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(2, int(d[-1] / (r * 2.5)))
    L = []
    for i in range(n):
        s = (i + .5) / n * d[-1]
        c = np.array([np.interp(s, d, P[:, k]) for k in range(3)])
        t = unit(np.array([np.interp(min(s + 1, d[-1]), d, P[:, k]) - np.interp(max(s - 1, 0), d, P[:, k]) for k in range(3)]))
        u = unit(np.cross(t, (.12, .23, 1.0)))
        if i % 2:
            u = np.cross(t, u)
        a = np.linspace(0, TAU, seg + 1)
        L.append(net(tube(c + t * (np.cos(a) * r * 1.65)[:, None] + u * (np.sin(a) * r)[:, None], [e] * (seg + 1), 4, M[mat]), 24))
    return L


GLYPHES = [[(0, 0, 0, 1), (0, 1, .6, .72), (.6, .72, 0, .45)], [(0, 0, 0, 1), (0, .62, .6, 1), (0, .30, .6, .66)], [(.3, 0, .3, 1), (.3, 1, 0, .7), (.3, 1, .6, .7)], [(0, 0, 0, 1), (.6, 0, .6, 1), (0, .70, .6, .35)],
           [(0, 1, .6, .5), (.6, .5, 0, 0)], [(0, 0, .6, 1), (0, 1, .6, 0)], [(0, .5, .3, 1), (.3, 1, .6, .5), (.6, .5, .3, 0), (.3, 0, 0, .5)], [(0, 0, 0, 1), (0, 1, .55, .55), (.55, .55, .1, .5), (.1, .5, .6, 0)]]


def runes(L, h, mat, seed=1, e=.35, w=.10):
    """L = [(centre, droite, haut, normale)] : signes graves en relief lumineux, un seul maillage."""
    g = np.random.default_rng(seed)
    V, F = [], []
    for c, u, v, n in L:
        c, u, v, n = np.asarray(c, float), unit(u), unit(v), unit(n)
        for x0, y0, x1, y1 in GLYPHES[g.integers(len(GLYPHES))]:
            a, b = c + (u * (x0 - .3) + v * (y0 - .5)) * h, c + (u * (x1 - .3) + v * (y1 - .5)) * h
            t = unit(b - a)
            s = np.cross(n, t) * h * w
            a, b = a - t * h * w * .6, b + t * h * w * .6
            k = len(V)
            V += [a - s, a + s, b + s, b - s, a - s * .5 + n * e, a + s * .5 + n * e, b + s * .5 + n * e, b - s * .5 + n * e]
            F += [(k + 4, k + 5, k + 6, k + 7)] + [(k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i) for i in range(4)] + [(k + 3, k + 2, k + 1, k)]
    o = mesh("runes", V, F, M[mat])
    bpy_normales(o)
    return net(o, 0)


def helice(A, B, r, tours, rr, mat, sens=1, ph=0.0, n=None, seg=5):
    """Fil ou laniere enroulee autour d'un axe A-B."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    d = unit(B - A)
    u = unit(np.cross(d, (.13, .21, .97)))
    w = np.cross(d, u)
    n = n or int(9 * tours) + 1
    t = np.linspace(0, 1, n)
    a = ph + sens * TAU * tours * t
    R = np.interp(t, np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)) if np.ndim(r) else np.full(n, r)
    return net(tube(A + (B - A) * t[:, None] + u * (np.cos(a) * R)[:, None] + w * (np.sin(a) * R)[:, None], [rr] * n, seg, M[mat]), 40)


def plaque(P2, e, mat, r=(0, 0, 0), c=(0, 0, 0), b=.25):
    """Tole decoupee : contour plan (x, y), epaisseur e, chants abattus."""
    P2 = np.asarray(P2, float)
    n, m = len(P2), P2.mean(0)
    Q = m + (P2 - m) * (1 - b)
    V = [(*p, 0) for p in P2] + [(*p, e) for p in Q] + [(*p, -e) for p in Q]
    F = [tuple(range(n, 2 * n)), tuple(range(2 * n, 3 * n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [((i + 1) % n, i, 2 * n + i, 2 * n + (i + 1) % n) for i in range(n)]
    o = mesh("plaque", V, F, M[mat])
    bpy_normales(o)
    return net(place(o, c, r), 10)


def oursins(L, mat, seed=3):
    """Bernacles : petits cones creux. L = [(point, normale, rayon)]."""
    out = []
    for p, n, r in L:
        n = unit(n)
        q = tour([(r * 1.15, -r * .3), (r * .95, r * .5), (r * .55, r * 1.15), (r * .36, r * 1.1), (r * .25, r * .4), (.01, r * .3)], 6, mat, angle=20)
        R_ = np.stack([unit(np.cross((.3, .2, 1) if abs(n[2]) < .9 else (1, 0, 0), n)), np.cross(n, unit(np.cross((.3, .2, 1) if abs(n[2]) < .9 else (1, 0, 0), n))), n], 1)
        setV(q, getV(q) @ R_.T + np.asarray(p, float))
        out.append(q)
    return out


def rouille(P, N):
    n = fbm(P / 7, 4, 3)
    c = mel((.105, .060, .042), (.300, .105, .030), sstep(-.10, .22, n))
    c = mel(c, (.045, .046, .056), sstep(.0, .30, fbm(P / 11 + 5, 3, 8)) * .8)
    return mel(c, (.055, .200, .130), sstep(.14, .32, fbm(P / 9 + 9, 3, 12)) * .8)


# ------------------------------------------------------------------ 7 Nerys : etoile dans son astrolabe
def etoile():
    reset()
    commun()
    PS.GR["degats"] = .35
    lueur("astre", (.085, .060, 1.0), .95)
    lueur("astre2", (.30, .26, 1.0), .95)
    mk("saphir", (.030, .045, .300), .15, edge=1.2, lo=.6, hi=1.8, genre=None)
    o = [net(H.blob((0, 0, 0), (9.8, 9.8, 9.8), "astre2", sub=1), 0)]
    D = [np.array(d, float) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))] + [unit((x, y, z)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    for i, d in enumerate(D):
        l = 21.5 if i < 6 else 15.0
        o.append(net(pointe([d * 5, d * l * .6, d * l], 4.6 if i < 6 else 3.6, .05, "astre", 4, 4), 0))
    for j_, (R, w, r) in enumerate(((30.0, 2.1, (16, 10, 0)), (27.4, 1.7, (82, 0, 28)), (24.9, 1.5, (64, 0, -48)))):
        L = [anneau(R, w, 1.7, "laiton", 40)]
        for i in range(36 if j_ == 0 else 24):                  # graduations
            a = i * TAU / (36 if j_ == 0 else 24)
            if i % 3 == 0:
                q = plaque([(-1.1, -.45), (1.1, -.45), (1.1, .45), (-1.1, .45)], w * 1.28, "or_p")
                L.append(place(place(q, (0, 0, 0), (0, 0, math.degrees(a))), (math.cos(a) * (R - .7), math.sin(a) * (R - .7), 0)))
        if j_ == 0:
            for a, r_, m in ((40, 3.1, "saphir"), (205, 2.2, "laiton"), (290, 2.6, "or_p")):      # planetes
                L.append(net(H.blob((math.cos(math.radians(a)) * R, math.sin(math.radians(a)) * R, 0), (r_,) * 3, m, sub=2), 20))
            L.append(anneau(5.0, .4, .8, "or_p", 18, (20, 0, 0), (math.cos(math.radians(40)) * R, math.sin(math.radians(40)) * R, 0)))
        if j_ == 1:
            for s in (1, -1):                                  # poles aux couleurs de l'equipe
                L.append(tour([(3.2, -.6), (3.4, .6), (2.4, 2.0), (.01, 2.0)], 8, "or_p", (0, s * 90, 0), (s * (R - 1), 0, 0), 20))
                L.append(net(H.blob((s * (R + 1.4), 0, 0), (1.9, 2.0, 2.0), "equipe_l", sub=1), 0))
        if j_ == 2:
            for s in (1, -1):                                  # griffes qui tiennent l'etoile
                L.append(tuyau([(0, s * R, 0), (0, s * 19, 0)], [1.1, .8], "sombre", 6))
                for k in range(3):
                    a = k * TAU / 3
                    e = np.array((math.cos(a), 0, math.sin(a)))
                    L.append(tuyau([(0, s * 19.5, 0), (0, s * 17.5, 0) + e * 4.5, (0, s * 11, 0) + e * 6.4], [1.0, .9, .15], "or_p", 5, 6))
        o += tourne(L, r=r)
    q = [plaque([(0, 6.0), (1.1, 1.1), (6.0, 0), (1.1, -1.1), (0, -6.0), (-1.1, -1.1), (-6.0, 0), (-1.1, 1.1)], 1.0, "or_p", (0, 90, 0))]      # rose des vents
    o += tourne(tourne(q, (30.4, 0, 0)), r=(16, 10, 0))
    finir(o, "SM_P_Etoile", 6500, 1024, pied=None, vues=VUES_O)


# ------------------------------------------------------------------ 12 Brannoc : lanterne et ancre
def lanterne():
    reset()
    commun()
    PS.GR["degats"] = .8
    peinte("peint_fer", .60, .6, edge=1.6, ao=8, bump=.4, genre="metal")
    lueur("ame", (.14, 1.0, .30), 1.0)
    lueur("ame2", (.015, .40, .12), .65)
    mk("coquille", (.330, .340, .300), .6, lo=.45, hi=1.6, edge=1.2, ao=4, genre=None)
    mk("algue", (.030, .100, .040), .6, lo=.5, hi=2.0, edge=1.0, ao=5, genre=None)
    o = []
    H6 = lambda P, m="peint_fer": teint(tour(P, 6, m, angle=16), rouille)
    o.append(H6([(.01, 0), (12.6, 0), (14.0, 1.6), (14.0, 4.6), (11.0, 6.6), (10.0, 9.0), (12.2, 10.4), (12.2, 12.4), (.01, 13.2)]))
    o.append(H6([(9.5, 34.6), (13.2, 34.4), (14.6, 36.4), (13.4, 38.4), (9.4, 41.4), (6.4, 45.6), (6.8, 47.2), (4.6, 49.4), (2.4, 50.2), (.01, 50.2)]))
    o.append(net(lathe([(3.0, 12.6), (6.6, 14.5), (8.2, 20), (7.6, 27), (5.0, 32.0), (2.2, 35)], 9, M["ame2"], cap=False), 0))      # verre trouble
    g = np.random.default_rng(3)
    for i in range(5):                                         # ames prisonnieres
        a = i * TAU / 5 + .4
        P = [(math.cos(a + k * .55) * r, math.sin(a + k * .55) * r, z) for k, (r, z) in enumerate(((6.6, 14.6), (8.9, 19 + i % 2 * 2), (8.6, 24.5), (6.0, 30), (3.5, 33.5)))]
        o.append(net(tube(spline(P, 8), [.4, 1.1, 1.5, 1.7, 1.5, 1.1, .7, .1], 5, M["ame"]), 0))
    for i in range(6):
        a = i * TAU / 6
        e = np.array((math.cos(a), math.sin(a), 0))
        q = poutre([e * 11.6 + (0, 0, 11), e * 12.4 + (0, 0, 23), e * 12.0 + (0, 0, 36)], [1.0, .8, 1.0], [1.3, 1.0, 1.3], "peint_fer", tuple(e), 3, 6, 5, 24)
        o.append(teint(q, rouille))
        o.append(tour([(.01, -1), (1.5, -.7), (1.9, 0), (1.5, .7), (.01, 1)], 6, "laiton", c=tuple(e * 12.4 + (0, 0, 23)), angle=20))
        if i in (0, 2, 3, 5):                                  # croisillons
            f = np.array((math.cos(a + TAU / 6), math.sin(a + TAU / 6), 0))
            o.append(tuyau([e * 12.0 + (0, 0, 17), (e + f) * 5.6 + (0, 0, 20), f * 12.0 + (0, 0, 17 if i % 2 else 20)], .7, "sombre", 5, 5))
    a = np.linspace(0, TAU, 17)
    o.append(teint(net(tube(np.stack([0 * a, 5.0 * np.cos(a), 55.0 + 5.0 * np.sin(a)], 1), [1.25] * 17, 6, M["peint_fer"]), 26), rouille))
    o.append(helice((0, 4.6, 52.6), (0, 4.2, 58.4), 1.7, 4, .75, "corde"))
    # bernacles, algues, moule
    L = []
    for i in range(13):
        b, z = g.normal(2.3, .33), g.choice([3.2, 11.6, 37.5, 40.0], p=[.4, .2, .2, .2]) + g.normal() * .8
        r = {3: 13.0, 11: 11.4, 37: 13.2, 40: 11.0}.get(int(z), 12.0)
        n = np.array((math.cos(b), math.sin(b), .35 if z > 30 else .05))
        L.append((n * (r, r, 0) + (0, 0, z), n, g.uniform(1.0, 2.1)))
    o += oursins(L, "coquille")
    for b, z, l, sd in ((2.0, 37, 20, 1), (2.6, 36, 13, 2), (-.9, 37, 15, 3), (2.3, 12, 11, 4)):
        e = np.array((math.cos(b), math.sin(b), 0))
        q = haillon([e * 13.6 + (0, 0, z), e * 15.6 + (0, 0, z - l * .35), e * 14.4 + (0, 0, z - l * .7), e * 16 + (0, 0, z - l)], 1.7, "algue", sd, 9, (-e[1], e[0], 0), .2)
        o.append(q)
    for i, l in enumerate((17, 12)):                           # ruban d'equipe au crochet
        o.append(haillon([(0, -4.6, 54), (5, -8, 50), (9 + i * 2, -10, 44), (12 + i * 3, -11 - i * 3, 52 - l)], 2.4, "equipe", 30 + i, 10, (0, 1, .4), .55))
    o.append(net(tube([(math.cos(b) * 1.9, -4.5, 55 + math.sin(b) * 1.9) for b in np.linspace(0, TAU, 9)], [1.0] * 9, 5, M["equipe"]), 30))
    finir(o, "SM_P_Lanterne", 7000, 1024, vues=VUES_O)


def ancre():
    reset()
    commun()
    PS.GR["degats"] = 1.0
    peinte("peint_fer", .66, .55, edge=1.7, ao=8, bump=.5, genre="metal")
    mk("coquille", (.330, .340, .300), .6, lo=.45, hi=1.6, edge=1.2, ao=4, genre=None)
    mk("algue", (.030, .100, .040), .6, lo=.5, hi=2.0, edge=1.0, ao=5, genre=None)
    lueur("ame", (.14, 1.0, .30), 1.0)
    o = []
    R = lambda q: teint(q, rouille)
    o.append(R(poutre([(-37, 0, 0), (-20, 0, 0), (10, 0, 0), (40, 0, 0)], [2.6, 3.0, 3.6, 5.2], [2.6, 3.0, 3.6, 4.6], "peint_fer", (0, 0, 1), 3.2, 8, 9, 24)))
    o.append(R(net(pointe([(36, 0, 0), (43, 0, 0), (50, 0, 0)], 6.4, .3, "peint_fer", 6, 4), 20)))
    for s in (1, -1):
        A = spline([(40, 0, 0), (37, s * 13, 0), (26, s * 25, 0), (8, s * 32, 0)], 10)
        o.append(R(poutre(A, [5.0, 4.6, 4.0, 3.0], [4.4, 4.2, 3.6, 2.6], "peint_fer", (0, 0, 1), 3.2, 8, 10, 24)))
        t = unit(A[-1] - A[-4])
        n = np.cross(t, (0, 0, 1))
        C = [A[-4] - t * 1, A[-1] - t * 1, A[-1] + t * 12]
        w = [(0, 1.5), (.22, 8.6 - 1.2 * (s < 0)), (.55, 6.6), (1, 0)]
        for q in tranche_(C, w, w, [(0, 2.4), (.5, 2.0), (1, .4)], [(-1, 0, "acier"), (-.62, .9, "peint_fer"), (.62, .9, "acier"), (1, 0, None)], 9, tuple(n)):
            o.append(R(q) if any(m.name.startswith("peint") for m in q.data.materials) else q)
    # jas de travers, organeau, cordage et chaine enroulee
    c = rot(24, 0, 0)
    J = [np.array((-29, 0, 0)) + c @ np.array(p, float) for p in ((0, -21, 0), (0, 0, 0), (1.5, 21, 0))]
    o.append(R(net(tube(spline(J, 7), [2.0, 2.3, 2.6, 3.4, 2.6, 2.3, 2.0], 8, M["peint_fer"]), 26)))
    for p in (J[0], J[2]):
        o.append(R(net(H.blob(tuple(p), (3.5, 3.5, 3.5), "peint_fer", sub=1), 16)))
    a = np.linspace(0, TAU, 15)
    o.append(R(net(tube(np.stack([-39 + 6.0 * np.cos(a), 6.0 * np.sin(a), .8 * np.sin(a)], 1), [1.5] * 15, 6, M["peint_fer"]), 26)))
    o.append(helice((-21, 0, 0), (-7, 0, 0), 4.4, 4.5, 1.15, "corde"))
    P = [(12 + 13 * t, 5.6 * math.cos(9 * t), 5.6 * math.sin(9 * t)) for t in np.linspace(0, 1, 40)]
    o += maillons(P, 1.9, .75, "fer", 7)
    o.append(net(H.blob((37, 0, 4.6), (3.4, 3.4, 1.8), "ame", sub=1), 0))
    o.append(anneau(4.6, .9, 1.4, "laiton", 14, c=(37, 0, 4.6)))
    g = np.random.default_rng(5)
    L = [((g.uniform(-4, 9), g.normal() * 1.5, 3.2), (0, g.normal() * .4, 1), g.uniform(1.0, 1.8)) for _ in range(6)] + [((31 - 5 * k, 20 + 3.0 * k, 3.6), (0, .2, 1), 1.9 - .3 * k) for k in range(3)]
    o += oursins(L, "coquille")
    for i, (p, l) in enumerate((((26, -24, 2), 17), ((4, 2, -3), 15), ((-29, 14, 5), 12))):
        p = np.array(p, float)
        o.append(haillon([p, p + (-l * .4, 1.5, 1), p + (-l * .7, -1, -1), p + (-l, 1, .5)], 1.7, "algue", 4 + i, 9, (0, 1, .3), .2))
    o.append(haillon([(-40, 4, 1), (-30, 10, 3), (-21, 9, 1), (-12, 12, 2)], 2.4, "equipe", 9, 10, (0, 1, 0), .5))
    finir(o, "SM_P_Ancre", 5000, 1024, pied=None, vues=VUES_P)


# ------------------------------------------------------------------ 13 Ysra : collet et javelot
def lune_(R, w, e, mat, ouv=150, seg=6, n=17):
    """Croissant dans le plan YZ, cornes vers le haut."""
    a = np.radians(np.linspace(-ouv, ouv, n))
    r = w * np.cos(a / math.radians(ouv) * PI / 2) ** .8 + .08
    q = tube(np.stack([0 * a, R * np.sin(a), -R * np.cos(a)], 1), r, seg, M[mat])
    V = getV(q)
    V[:, 0] *= e
    setV(q, V)
    return net(q, 26)


def collet():
    reset()
    commun()
    PS.GR["degats"] = .5
    lueur("lune", (.16, .55, 1.0), .9)
    mk("argent_l", (.330, .440, .620), .35, .7, lo=.6, hi=1.8, edge=2.0, ao=5, genre=None)
    mk("bois_b", (.420, .365, .290), .78, lo=.40, hi=1.4, streak=(1, .3, 1), edge=1.2, bump=.5, ao=8)
    peinte("peint_feuille", .7, edge=1.0, ao=5, bump=.15, genre=None)
    o = []
    g = np.random.default_rng(3)
    for b, l, R in ((0, 205, 45.5), (190, 190, 44.0)):            # deux branches ployees
        a = np.radians(np.linspace(b, b + l, 17))
        r = R + 1.8 * np.sin(a * 5 + b)
        o.append(net(tube(np.stack([r * np.cos(a), r * np.sin(a), 3.4 + 1.6 * np.sin(a * 3 + b)], 1), np.interp(np.linspace(0, 1, 17), [0, .1, .6, 1], [2.0, 3.6, 3.0, 1.4]), 7, M["bois_b"]), 24))
        for k in (4, 9, 13):
            p = np.array((r[k] * math.cos(a[k]), r[k] * math.sin(a[k]), 4))
            o.append(net(pointe([p, p * 1.07 + (0, 0, 3), p * 1.13 + (0, 0, 8)], 1.5, .3, "bois_b", 5, 5), 20))
    for i in range(9):                                         # crocs de lune
        b = i * TAU / 9 + .2 + g.normal() * .04
        e, t = np.array((math.cos(b), math.sin(b), 0)), np.array((-math.sin(b), math.cos(b), 0))
        k = g.uniform(.86, 1.12)
        P = [e * 45 + (0, 0, 2), e * 52.0 + (0, 0, 11 * k), e * 50.5 + (0, 0, 22 * k), e * 41 + (0, 0, 32 * k)]
        for q in tranche_(P, [(0, 2.4), (.4, 3.6), (1, 0)], [(0, 2.4), (.4, 2.4), (1, 0)], [(0, 2.2), (.5, 1.7), (1, .15)], [(-1, 0, "argent_l"), (-.25, 1.0, "argent_l"), (.45, .8, "lune"), (1, 0, None)], 8, tuple(t)):
            o.append(q)
        o.append(net(tube([e * 45 + t * 0 + (e * math.cos(x) + np.array((0, 0, 1)) * math.sin(x)) * 4.4 + (0, 0, 3.6) + t * (x * .5 - 4) for x in np.linspace(0, TAU * 2.4, 22)], [.95] * 22, 5, M["corde"]), 40))
    a = np.linspace(0, TAU, 60)
    o += corde(np.stack([24 * np.cos(a), 24 * np.sin(a), 2.0 + .8 * np.sin(a * 4)], 1), 1.5, "corde", tours=26, n=78, seg=5)      # noeud coulant
    for i in range(5):
        b = i * TAU / 5 + .5
        e = np.array((math.cos(b), math.sin(b), 0))
        o.append(tuyau([e * 24 + (0, 0, 2.2), e * 34 + (0, 0, 5.0), e * 43 + (0, 0, 5.5)], .85, "corde", 5, 6))
    o.append(place(lune_(9.0, 3.4, .5, "lune", 145), (1.5, 0, 1.6), (0, 90, 0)))
    o.append(net(H.blob((0, 0, 1.6), (2.4, 2.4, 1.0), "lune", sub=1), 0))
    for i in range(6):
        b = i * TAU / 6 + .2
        o.append(net(H.blob((math.cos(b) * 16, math.sin(b) * 16, 1.0), (1.2, 1.2, .8), "lune" if i % 2 else "argent_l", sub=1), 0))
    # piquet, ruban d'equipe, feuilles
    P = [(-43, 4, -1), (-45, 5, 15), (-48, 6, 30), (-47, 6.5, 39)]
    o.append(net(tube(spline(P, 8), [3.6, 3.5, 3.2, 3.0, 2.8, 2.8, 2.6, 1.0], 7, M["bois_b"]), 22))
    o.append(helice((-45, 5, 13), (-46.4, 5.4, 21), 3.8, 4, .95, "corde"))
    o.append(tuyau([(-45, 5, 18), (-34, 4, 9), (-24, 1, 2.4)], 1.1, "corde", 5, 9))
    o.append(place(lune_(4.6, 1.5, .8, "argent_l", 140, 5, 11), (-43.4, 6, 29), (0, 8, 0)))
    for i, l in enumerate((24, 17)):
        o.append(haillon([(-47.5, 8, 34), (-51, 13, 31), (-50, 17, 34 - l * .7), (-53, 21, 34 - l)], 2.8, "equipe", 20 + i, 11, (1, 0, .2), .5))
    o.append(net(tube([(-47.3 + 3.6 * math.cos(x), 6.2 + 3.6 * math.sin(x), 34) for x in np.linspace(0, TAU, 11)], [1.2] * 11, 5, M["equipe"]), 30))
    for i in range(9):
        b, r = g.uniform(0, TAU), g.uniform(30, 47)
        o.append(feuille_((r * math.cos(b), r * math.sin(b), 1.0 + (r > 41) * 5), (math.cos(b * 3), math.sin(b * 3), .25), (0, 0, 1), g.uniform(8, 12), 2.8, (.045, .110, .085), (.110, .220, .160), i, lobes=2, courbe=.3))
    finir(o, "SM_P_Collet", 8000, 1024, vues=VUES_O)


def javelot():
    reset()
    commun()
    PS.GR["degats"] = .4
    lueur("lune", (.16, .55, 1.0), .9)
    mk("argent_l", (.330, .440, .620), .35, .7, lo=.6, hi=1.8, edge=2.0, ao=5, genre=None)
    mk("bois_b", (.480, .430, .360), .7, lo=.42, hi=1.35, streak=(.12, 1, 1), edge=1.2, bump=.5, ao=8)
    peinte("peint_plume", .72, edge=1.1, ao=6, bump=.12, streak=(.3, 1, 1), genre=None)
    o = []
    o.append(net(tube(spline([(-68, 0, 0), (-40, .8, .3), (-5, -.5, 0), (30, .5, -.2), (54, 0, 0)], 13), [1.2, 1.7, 2.0, 2.1, 2.3, 2.3, 2.2, 2.2, 2.1, 2.1, 2.1, 2.3, 2.6], 8, M["bois_b"]), 24))
    o.append(net(pointe([(-66, 0, 0), (-71, 0, 0), (-75, 0, 0)], 2.0, .1, "argent_l", 5, 6), 24))
    for q in tranche_([(50, 0, 0), (62, 0, 0), (75, 0, 0)], [(0, 1.4), (.30, 4.0), (.55, 3.0), (1, 0)], [(0, 1.4), (.30, 4.0), (.55, 3.0), (1, 0)], [(0, 1.8), (.4, 1.5), (1, .1)], [(-1, 0, "argent_l"), (-.22, 1.0, "lune"), (.22, 1.0, "argent_l"), (1, 0, None)], 12, (0, 0, 1)):
        o.append(q)
    o.append(place(lune_(10.5, 3.0, .55, "argent_l", 128, 6, 21), (55.5, 0, 0), (0, 90, 0)))      # croissant en garde, cornes vers l'avant
    o.append(net(H.blob((46.5, 0, 0), (3.4, 3.4, 3.4), "lune", sub=1), 0))
    for x, w in ((42.6, 1.0), (50.6, .9)):
        o.append(tx([(1.8, x - w), (3.2, x - w * .6), (3.2, x + w * .6), (1.8, x + w)], 10, "argent_l", cap=False))
    o.append(helice((-9, 0, 0), (12, 0, 0), 2.5, 9, 1.0, "cuir"))
    o.append(helice((30, 0, 0), (41, 0, 0), 2.6, 6, .8, "corde"))
    for i, (x, a) in enumerate(((22, 0), (25, 1.2), (28, 2.4))):      # marques de lune peintes
        o.append(tx([(2.24, x - .55), (2.5, x), (2.24, x + .55)], 9, "lune", cap=False))
    for i, (d, l) in enumerate((((-1, .42, .20), 23), ((-1, -.38, .30), 19), ((-1, .10, -.45), 15))):
        o.append(plume_((-42 - i * 2, 0, 0), d, (0, -d[2], 1), l, 3.4, [(0, (.42, .46, .52), 0), (.60, (.42, .46, .52), 0), (.68, (.035, .055, .11), 0), (.85, (.035, .055, .11), 0), (1, (.08, .30, .55), 0)], i, courbe=.12, pointu=.5))
    o.append(helice((-45, 0, 0), (-39, 0, 0), 2.3, 4, .8, "corde"))
    for i, l in enumerate((25, 18)):
        o.append(haillon([(40, 2, 0), (32, 5 - i * 9, 2), (40 - l * .75, 4 - i * 9, -1), (40 - l, 7 - i * 13, 1)], 2.2, "equipe", 40 + i, 11, (0, 1, 0), .5))
    finir(o, "SM_P_Javelot", 3000, 1024, pied=None, vues=(("jeu", -40, 48), ("face", -30, 20, .32, (55, 0, 0)), ("cote", -90, 8), ("dessus", -90, 82)))


# ------------------------------------------------------------------ 18 Marla : machoire et boulet
def dent_(p, haut, dehors, h, w, e, mat="acier"):
    """Dent de requin : lame triangulaire a dos bombe."""
    p, z, n = np.asarray(p, float), unit(haut), np.asarray(dehors, float)
    n = unit(n - z * (n @ z))
    u = np.cross(z, n)
    V = [p - u * w, p + u * w, p + z * h - n * e * .2, p + n * e + z * h * .18, p - n * e * .5 + z * h * .12, p - u * w * .78 + z * h * .30, p + u * w * .78 + z * h * .30]
    F = [(0, 3, 5), (5, 3, 2), (1, 6, 3), (6, 2, 3), (0, 5, 4), (5, 2, 4), (1, 4, 6), (6, 4, 2), (0, 4, 1, 3)]
    o = mesh("dent", V, F, M[mat])
    bpy_normales(o)
    return net(o, 8)


def machoire():
    reset()
    commun()
    PS.GR["degats"] = 1.0
    peinte("peint_email", .38, .35, edge=2.0, ao=8, bump=.2, genre="metal")
    lueur("rose", (1.0, .045, .16), .9)
    mk("dents", (.480, .500, .530), .35, .6, lo=.55, hi=1.5, edge=2.0, ao=4, genre=None)

    def email(P, N):
        c = mel((.390, .022, .040), (.050, .050, .064), sstep(.08, .16, fbm(P / 6, 4, 5)))
        return mel(c, (.180, .075, .035), sstep(.10, .20, fbm(P / 5 + 4, 3, 9)) * .6)
    o = []
    R = 43.0
    for av, ouv in ((1, 40), (0, 56)):
        L = []
        a = np.radians(np.linspace(-84, 84, 17))
        # gencive de fer et capot emaille en museau
        L.append(poutre(np.stack([R * np.cos(a), R * np.sin(a), 0 * a], 1), [2.4] * 17, [2.2] * 17, "fer", (0, 0, 1), 3, 6, 17, 24))
        nez = 8.0 if not av else 3.0
        G = grille(lambda u, v: ((R + 1.5 + (5.0 + nez * np.exp(-((u - .5) * 5) ** 2)) * np.sin(v * PI * .62)) * np.cos(np.radians(-76 + 152 * u)), (R + 1.5 + 4.0 * np.sin(v * PI * .62)) * np.sin(np.radians(-76 + 152 * u)), 4.5 - 15.5 * v + 0 * u), 10, 26)
        L.append(teint(coque(G, "peint_email", "laiton", (0, 0, 0), 1.4, 1.2, .2, .1, 0, 22, 6, False, (1, 1, 1, 1), False, angle=26), email))
        for k in range(11):
            b = math.radians(-75 + 15 * k)
            e = np.array((math.cos(b), math.sin(b), 0))
            h = 15.5 - 6.0 * abs(k - 5) / 5 - (5.5 if (av, k) == (1, 7) else 0)
            L.append(dent_(e * R + (0, 0, 1.0), np.array((0, 0, 1)) - e * .42, e, h, 5.0 - .16 * abs(k - 5), 2.0, "dents"))
            if k < 10:
                b += math.radians(7.5)
                e = np.array((math.cos(b), math.sin(b), 0))
                L.append(dent_(e * (R - 3.0) + (0, 0, .5), np.array((0, 0, 1)) - e * .75, e, 7.5, 3.0, 1.4, "dents"))
        for s in (1, -1):
            if not av:                                         # yeux et ouies sur la machoire du haut
                b = math.radians(s * 33)
                e = np.array((math.cos(b), math.sin(b), 0))
                L += [net(q, 24) for q in cabochon(tuple(e * (R + 6.2) + (0, 0, -3.0)), 3.6, 3.0, "rose", "laiton", tuple(e + (0, 0, .15)), 1.6, 12, 1.1)]
                L.append(net(H.blob(tuple(e * (R + 8.4) + (0, 0, -2.8)), (1.0, 1.0, 2.0), "noir", sub=1), 0))
            for k in range(3):
                b = math.radians(s * (52 + 7 * k))
                e = np.array((math.cos(b), math.sin(b), 0))
                L.append(net(tube([e * (R + 5.0) + (0, 0, .5), e * (R + 6.6) + (0, 0, -3.5), e * (R + 5.8) + (0, 0, -8)], [.2, .9, .2], 4, M["noir"]), 0))
        tourne(L, (0, 0, 0), (0, -ouv, 0))
        tourne(L, (4.0 if av else -4.0, 0, 9.5), (0, 0, 0 if av else 180))
        o += L
    # socle, plateau, ressorts, chaine
    o.append(tour([(.01, 0), (24, 0), (25, 1.4), (23, 3.2), (16, 3.6), (.01, 3.6)], 10, "fer", angle=18))
    o.append(tour([(13.0, 3.4), (14.2, 5.6), (13.2, 6.8), (.01, 7.4)], 8, "sombre", (0, 0, 22), angle=18))
    o.append(anneau(10.5, .7, 2.0, "rose", 24, c=(0, 0, 7.0)))
    o.append(net(H.blob((0, 0, 7.4), (3.6, 3.6, 1.5), "rose", sub=1), 0))
    for s in (1, -1):
        o.append(poutre([(0, s * 18, 2.0), (0, s * 34, 2.4), (0, s * 46, 4.5), (0, s * 47.5, 9.5)], [7.0, 6.0, 5.4, 4.4], [1.6, 1.6, 1.8, 2.0], "fer", (0, 0, 1), 4, 8, 9, 22))
        o.append(tour([(.01, -5.8), (3.2, -5.6), (4.0, -4), (4.0, 4), (3.2, 5.6), (.01, 5.8)], 10, "laiton", (0, 90, 0), (0, s * 43.5, 9.5)))
        o.append(poutre([(-15, s * 9, 1.6), (0, s * 11, 2.2), (17, s * 9, 1.6)], [3, 3, 3], [1.4, 1.4, 1.4], "sombre", (0, 0, 1), 4, 6, 6, 22))
    a = np.linspace(0, 1, 30)
    o += maillons(np.stack([-22 - 24 * a, 16 + 20 * a + 5 * np.sin(a * 6), 2.4 + 0 * a], 1), 2.3, .85, "sombre", 7)
    for i, l in enumerate((25, 17)):
        o.append(haillon([(2, -47, 13), (8, -51, 12), (14 + i * 3, -50 + i * 4, 6), (l + 6, -52 + i * 8, 1.4)], 3.0, "equipe", 10 + i, 11, (0, 1, .3), .5))
    o.append(net(tube([(4.6 * math.cos(x), -45.5, 9.5 + 4.6 * math.sin(x)) for x in np.linspace(0, TAU, 11)], [1.5] * 11, 5, M["equipe"]), 30))
    finir(o, "SM_P_Machoire", 8000, 1024, e=.93, vues=VUES_O)


def boulet():
    reset()
    commun()
    PS.GR["degats"] = .9
    peinte("peint_fonte", .42, .5, edge=1.7, ao=10, bump=.25, genre="metal")
    lueur("braise", (1.0, .11, .035), .95)
    lueur("rose", (1.0, .045, .16), .9)
    mk("dents", (.480, .500, .530), .35, .6, lo=.55, hi=1.5, edge=2.0, ao=4, genre=None)
    o = []
    L = [(ell((-2, 0, 0), (32, 32, 31)), 0), (ell((20, 0, 9), (17, 15, 9)), 7), (miy(limb([(29, 5, 17.5), (22, 14, 20.5), (12, 21, 19)], [1.8, 3.2, 1.6])), 2.5), ("-", ell((25, 0, -8), (22, 23.5, 9.5)), 1.5), ("-", miy(ell((24.5, 14.0, 13.5), (5.0, 4.6, 3.6))), 1.2),
         ("-", miy(ell((34.5, 4.4, 12.5), (2.4, 1.2, 1.0))), .5)]
    v = fonds(L, 1.15)
    corps = fige(tailler(v.mesh(v.D, M["peint_fonte"], 1020, 1), 9, .55, 18, 2))

    def fonte(P, N):
        z = P[:, 2] + 3.5 * fbm(P / 14, 3, 2) + .10 * P[:, 0]
        c = mel((.400, .028, .050), (.040, .042, .058), sstep(-5.5, -4.0, z))
        c = mel(c, (.055, .050, .062), sstep(.12, .2, fbm(P / 6, 4, 5)))
        return mel(c, (.12, .012, .02), gs(P, (22, 0, -8), (13, 20, 8)))
    o.append(teint(corps, fonte))
    o.append(net(H.blob((8, 0, -8), (12, 15, 7.5), "braise", sub=2), 0))
    for up in (1, 0):
        for k in range(-4, 5):
            b = math.radians(k * 14.5 + (0 if up else 7))
            if abs(b) > 1.05:
                continue
            z = -8 + (8.6 if up else -8.6) * math.cos(b * 1.25)
            r = math.sqrt(max(33.0 ** 2 - z * z, 1)) - 2.6 + (3.0 * math.cos(b) if up else 0)
            e = np.array((math.cos(b), math.sin(b), 0))
            o.append(dent_(e * (r - 1) + (-2, 0, z + (.8 if up else -.8)), (-.18 * e[0], -.18 * e[1], -1 if up else 1), e, (10.5 if up else 8.5) * (.62 + .38 * math.cos(b * 1.3)), 3.9, 1.7, "dents"))
    for s in (1, -1):
        o += [net(q, 24) for q in cabochon((23.4, s * 14.4, 13.4), 3.9, 3.1, "rose", None, (.76, s * .60, .12), 2.0, 10)]
        o.append(net(H.blob((25.4, s * 15.8, 13.7), (1.1, .9, 2.0), "noir", sub=1), 0))
        for q in tranche_([(-8, s * 28, -4), (-16, s * 36, -6), (-27, s * 41, -7)], [(0, 9), (.6, 4), (1, 0)], [(0, 6), (.6, 4), (1, 0)], [(0, 2.4), (1, .3)], [(-1, 0, "fer"), (-.3, 1, "fer"), (.6, .7, "acier"), (1, 0, None)], 7, (.1, -.25 * s, 1)):
            o.append(q)
        for k in range(3):
            o.append(net(tube([(-4 - k * 4.4, s * (31.4 - .6 * k), 6), (-6 - k * 4.4, s * (32.2 - 1.0 * k), -2), (-5 - k * 4.4, s * (30.6 - .8 * k), -10)], [.2, 1.1, .2], 4, M["noir"]), 0))
    for q in tranche_([(4, 0, 27), (-8, 0, 37), (-21, 0, 42)], [(0, 7), (.55, 5), (1, 0)], [(0, 9), (.55, 6), (1, 0)], [(0, 3.0), (1, .3)], [(-1, 0, "acier"), (-.6, .7, "fer"), (.3, 1, "fer"), (1, 0, None)], 8, (0, 1, 0)):
        o.append(q)
    o.append(anneau(33.4, 2.6, 2.4, "laiton", 24, (0, 90, 0), (-10.5, 0, 0)))
    a = np.arange(12) * TAU / 12
    o.append(rivets_(np.stack([-10.5 + 0 * a, 33.2 * np.cos(a), 33.2 * np.sin(a)], 1), np.stack([0 * a, np.cos(a), np.sin(a)], 1), 1.4, "sombre"))
    o.append(tx([(9, -28), (9.4, -31), (7.6, -34), (4.4, -35), (.01, -35)], 10, "laiton"))
    o.append(tuyau([(-34, 0, 0), (-38, 1, 3), (-41, -1, 5)], 1.5, "corde", 6, 6))
    o.append(net(H.blob((-41.5, -1, 5.4), (3.0, 2.6, 2.6), "braise", sub=1), 0))
    for i, (y, l) in enumerate(((9, 13), (-8, 11))):
        o.append(haillon([(-27, y * 1.5, 12), (-32, y * 1.8, 14), (-36, y * 1.6, 11), (-32 - l, y * 2.0, 13)], 3.2, "equipe", 6 + i, 9, (0, 1, 0), .5))
    finir(o, "SM_P_Boulet", 2980, 1024, pied=None, vues=VUES_P, e=.9)


# ------------------------------------------------------------------ 16 Regnault : tour
class Mur:
    """Blocs de pierre courbes, chanfreines, chacun de sa couleur, dans un seul maillage."""

    def __init__(s):
        s.V, s.F, s.C = [], [], []

    def bloc(s, r0, r1, a0, a1, z0, z1, col, b=1.3, seg=1, dz=0.0, faces="hbd"):
        """faces visibles en plus du parement : h dessus, b dessous, d dos."""
        A = [a0, a0 + b / r1] + [a0 + (a1 - a0) * (k + 1) / (seg + 1) for k in range(seg)] + [a1 - b / r1, a1]
        Z = [z0, z0 + b, z1 - b, z1]
        n, k0 = len(A), len(s.V)
        for i, z in enumerate(Z):
            for j_, a in enumerate(A):
                r = r1 - b * ((i in (0, 3)) or (j_ in (0, n - 1)))
                s.V.append((math.cos(a) * r, math.sin(a) * r, z + dz * (a - a0) / (a1 - a0)))
        for i in range(3):
            for j_ in range(n - 1):
                s.F.append((k0 + i * n + j_, k0 + i * n + j_ + 1, k0 + (i + 1) * n + j_ + 1, k0 + (i + 1) * n + j_))
        k1 = len(s.V)
        s.V += [(math.cos(a) * r0, math.sin(a) * r0, z + dz * (a - a0) / (a1 - a0)) for z in (z0, z1) for a in A]
        for j_ in range(n - 1):
            if "b" in faces:
                s.F.append((k1 + j_, k1 + j_ + 1, k0 + j_ + 1, k0 + j_))
            if "h" in faces:
                s.F.append((k0 + 3 * n + j_, k0 + 3 * n + j_ + 1, k1 + n + j_ + 1, k1 + n + j_))
            if "d" in faces:
                s.F.append((k1 + j_ + 1, k1 + j_, k1 + n + j_, k1 + n + j_ + 1))
        s.F.append((k1, k0, k0 + n, k0 + 2 * n, k0 + 3 * n, k1 + n))
        s.F.append((k1 + n - 1, k1 + 2 * n - 1, k0 + 4 * n - 1, k0 + 3 * n - 1, k0 + 2 * n - 1, k0 + n - 1))
        s.C += [col] * (len(s.V) - k0)

    def fin(s, mat):
        o = mesh("mur", s.V, s.F, M[mat])
        bpy_normales(o)
        P = getV(o)
        c = np.array(s.C) * (1 + .22 * fbm(P / 16, 3, 5))[:, None]
        set_col(o, "peint", np.concatenate([np.clip(c, 0, 1), np.zeros((len(c), 1))], 1).astype(np.float32))
        return fige(net(o, 24))


def tourroque():
    reset()
    commun()
    PS.GR["degats"] = 1.2
    peinte("peint_pierre", .62, edge=1.3, ao=16, bump=.45, genre=None)
    lueur("astre", (1.0, .50, .08), .95)
    iv, eb = np.array((.500, .440, .340)), np.array((.050, .042, .054))
    g = np.random.default_rng(8)
    o, m = [], Mur()
    # socle d'ebene en trois degres
    for r1, z0, z1, n in ((60, 0, 11, 11), (55, 11, 20, 10), (49.5, 20, 29, 9)):
        for i in range(n):
            a = i * TAU / n + z0
            m.bloc(30, r1 + g.uniform(-.8, .4), a, a + TAU / n * .985, z0, z1, eb * g.uniform(.8, 1.5), 1.6, 1, 0, "h")
    # fut d'ivoire, assises decalees, deux rangs d'ebene
    N, z, h = 8, 29.0, 19.35
    for j_ in range(8):
        r = 44.5 - 6.8 * math.sin(min(j_ / 7, 1) * PI / 2)
        for i in range(N):
            a = (i + .5 * (j_ % 2)) * TAU / N
            if (j_, i) in ((5, 5), (2, 7)):                       # pierres tombees
                m.bloc(26, r - 6, a, a + TAU / N * .98, z, z + h * .98, iv * .35, 1.0, 0, 0, "")
                continue
            e = eb * g.uniform(.9, 1.5) if (j_ in (1, 6) and i % 2) else iv * g.uniform(.80, 1.12) * (1, 1, g.uniform(.92, 1.05))
            m.bloc(28, r + g.uniform(-.9, .7), a, a + TAU / N * .985, z, z + h * .985, e, 1.4, 1, 0, {1: "h", 3: "b", 4: "h", 6: "b"}.get(j_, ""))
        z += h
    # couronne : corniche, plancher, creneaux en damier dont un casse
    for r1, z0, z1, n, c in ((45.5, 183.8, 193, 9, eb), (52.5, 193, 203, 10, iv), (57.0, 203, 215, 12, eb)):
        for i in range(n):
            a = i * TAU / n + z0
            m.bloc(30, r1 + g.uniform(-.6, .4), a, a + TAU / n * .985, z0, z1, c * g.uniform(.85, 1.3 if c is eb else 1.1), 1.5, 1, 0, "h" if z1 > 210 else "")
    for i in range(6):
        a = (i + .20) * TAU / 6
        w = TAU / 6 * .60
        if i == 4:
            m.bloc(43, 57, a, a + w * .55, 215, 229, iv * .8, 1.6, 1, 9)
            continue
        for k in range(2):
            for q in range(2):
                c = iv * g.uniform(.85, 1.1) if (k + q + i) % 2 else eb * g.uniform(.9, 1.5)
                m.bloc(43, 57 + g.uniform(-.5, .4), a + w / 2 * q, a + w / 2 * (q + .985), 215 + 17 * k, 215 + 17 * (k + .985), c, 1.5, 0)
        m.bloc(41.5, 59, a - .03, a + w + .03, 249, 256.5, eb * 1.2, 1.8, 1)
    o.append(m.fin("peint_pierre"))
    o.append(tour([(44, 214), (.01, 216)], 20, "sombre", cap=False))
    o.append(teint(tour([(30, 184), (30, 29)], 14, "peint_pierre", cap=False), eb))
    # filets d'or
    for r, z_ in ((55.8, 20.0), (50.4, 29.0), (46.6, 193.0), (53.6, 203.0)):
        o.append(tour([(r - .5, z_ - 1), (r, z_), (r - .5, z_ + 1), (r - 5, z_ + 1)], 22, "or_p", cap=False))
    a = np.arange(12) * TAU / 12 + .13
    o.append(rivets_(np.stack([57 * np.cos(a), 57 * np.sin(a), 209 + 0 * a], 1), np.stack([np.cos(a), np.sin(a), 0 * a], 1), 2.4, "or_p", 4))
    # brasero au sommet, meurtrieres eclairees
    o.append(tour([(4, 215), (6, 222), (15, 228), (16.5, 233), (13, 232), (.01, 230)], 8, "or_p", angle=18))
    for i in range(7):
        b = i * TAU / 6
        r = 0 if i == 6 else 7.5
        c = np.array((r * math.cos(b), r * math.sin(b), 230))
        hh = 25 if i == 6 else 14 + 4 * (i % 2)
        o.append(net(tube([c, c + (0, 0, hh * .3), c * (.8, .8, 1) + (1, 0, hh * .65), c * (.6, .6, 1) + (-1, 1, hh)], [3.0, 5.0 if i == 6 else 3.8, 2.6, .1], 5, M["astre"]), 0))
    for b, z_, hh in ((0, 118, 17), (76, 146, 14), (-84, 84, 14), (165, 130, 15)):
        e, t = np.array((math.cos(math.radians(b)), math.sin(math.radians(b)), 0)), np.array((-math.sin(math.radians(b)), math.cos(math.radians(b)), 0))
        r = 38.6 + (118 - z_) * .02
        Rb = np.stack([t, np.array((0, 0, 1.0)), e], 1)
        for P2, ep, mt, d in (([(-6.4, -hh - 3), (6.4, -hh - 3), (6.4, hh - 3), (0, hh + 5), (-6.4, hh - 3)], 2.6, "or_p", 0.0), ([(-4.4, -hh), (4.4, -hh), (4.4, hh - 4), (0, hh + 1.5), (-4.4, hh - 4)], 1.2, "noir", 2.2), ([(-1.5, -hh + 2), (1.5, -hh + 2), (1.5, hh - 5), (0, hh - 2.5), (-1.5, hh - 5)], .8, "astre", 3.3), ([(-3.8, -1.4), (3.8, -1.4), (3.8, 1.4), (-3.8, 1.4)], .8, "astre", 3.3)):
            q = plaque(P2, ep, mt, b=.12)
            setV(q, getV(q) @ Rb.T + e * (r + d) + (0, 0, z_))
            o.append(q)
    # porte
    for P2, ep, mt, x in (([(-15, 0), (15, 0), (15, 26), (9, 37), (0, 42), (-9, 37), (-15, 26)], 3.0, "or_p", 44.8), ([(-11.5, 0), (11.5, 0), (11.5, 25), (7, 33.5), (0, 37.5), (-7, 33.5), (-11.5, 25)], 1.4, "noir", 47.6)):
        q = plaque(P2, ep, mt, b=.10)
        setV(q, getV(q)[:, [2, 0, 1]] + (x, 0, 29))
        o.append(q)
    for y in (-7, 0, 7):
        o.append(tuyau([(48.8, y, 30), (48.8, y, 60 if y else 64)], .9, "or_p", 5))
    for z_ in (38, 48, 57):
        o.append(tuyau([(49.2, -10.5, z_), (49.2, 10.5, z_)], .9, "or_p", 5))
    # banniere d'equipe pendue a la corniche
    e = math.radians(-38)
    G = grille(lambda u, v: ((59.5 + 1.6 * np.sin(v * 5) - 12 * v) * np.cos(e + (u - .5) * .44) + 0, (59.5 + 1.6 * np.sin(v * 5) - 12 * v) * np.sin(e + (u - .5) * .44), 207 - 70 * v - 11 * (1 - np.abs(u - .5) * 2) * v ** 6), 16, 10)
    q = coque(G, "equipe", "or_p", (0, 0, 170), .9, 1.6, .2, .12, 0, 8, 12, False, (1, 1, 1, 1), True, angle=30)
    o.append(piece(q, 4, np.clip((205 - getV(q)[:, 2]) / 80, 0, 1) * .5))
    o.append(tuyau([(61.5 * math.cos(e + x), 61.5 * math.sin(e + x), 207.5) for x in np.linspace(-.27, .27, 6)], 1.5, "or_p", 6))
    q = cailloux(6, 53, 57, (6, 11), "peint_pierre", 4)
    o.append(teint(q, iv * .8))
    finir(o, "SM_P_TourRoque", 8000, 1024, vues=VUES_O, garde=("mur",))


# ------------------------------------------------------------------ 24 Ossian : pierre tombale
def dalle_(t, w, h, z0=-20, c=(0, 0), r=1.0):
    """Stele a sommet en ogive : demi-epaisseur t, demi-largeur w, hauteur h."""
    zc = h - w * 1.25

    def f(x, y, z):
        x, y = x - c[0], y - c[1]
        d2 = np.where(z < zc, np.abs(y) - w, np.hypot(y, (z - zc) / 1.25) - w)
        return np.maximum(np.maximum(np.abs(x) - t, d2), z0 - z)
    return f, np.array([c[0] - t, c[1] - w, z0]), np.array([c[0] + t, c[1] + w, h])


def tombe():
    reset()
    commun()
    PS.GR["degats"] = 1.1
    peinte("peint_pierre", .85, edge=1.2, ao=16, bump=.6, genre=None)
    peinte("peint_terre", .95, edge=.5, ao=12, bump=.8, genre=None)
    lueur("ame", (.10, .60, 1.0), .95)
    lueur("ame2", (.03, .28, .62), .6)
    mk("cire", (.330, .330, .360), .5, lo=.5, hi=1.4, edge=.6, ao=6, genre=None)
    mk("vieil_or", (.330, .200, .066), .45, .8, lo=.35, hi=1.9, edge=1.7, ao=8)
    pi, pf, ms = np.array((.150, .165, .200)), np.array((.060, .068, .095)), np.array((.060, .115, .050))

    def penche(L):
        return tourne(L, (-6, 0, 0), (5, -7, 0))
    L = [(dalle_(11, 38, 176), 0), (box((0, 0, 9), (16, 45, 11), 1.5), 1.5), ("-", dalle_(5, 30.5, 168.5, 26, (14.0, 0)), 1.0), ("-", dalle_(5, 30.5, 168.5, 26, (-14.0, 0)), 1.0), ("-", dalle_(40, 18, 155, 104), 1.2),
         ("-", box((0, -42, 158), (40, 15, 9), 1, rot(38, 0, 0)), 1.0), ("-", limb([(10, 38, 96), (9, 24, 88), (9, 17, 76), (9, 5, 70), (9, 0, 58), (9, -8, 52)], [2.6, 1.6, 1.8, 1.2, 1.0, .2]), .6), ("-", limb([(-9, 38, 98), (-9, 22, 86), (-9, 12, 62), (-9, 14, 44)], [2.2, 1.6, 1.2, .2]), .6),
         ("-", ell((13, 44, 28), (9, 10, 12)), 1.5)]
    v = fonds(L, 1.5)
    st = fige(tailler(v.mesh(v.D, M["peint_pierre"], 2000, 1), 13, .55, 18, 4))

    def pierre(P, N):
        c = mel(pi, pf, sstep(.05, -.3, fbm(P / 14, 4, 3)) * .8 + sstep(40, 0, P[:, 2]) * .4)
        c = mel(c, pi * 1.7, gs(P * (1, 1, 0), (12, 0, 0), (3, 60, 1)) * .25)
        return mel(c, ms, sstep(.02, .22, fbm(P / 11 + 6, 4, 9) + .30 * np.clip(N[:, 2], 0, 1) + .10 * (P[:, 1] < -10) - .06))
    D = [teint(st, pierre)]
    D.append(teint(net(place(H.blob((0, 0, 0), (7, 7, 7), "peint_pierre", sub=1), (0, 0, 180)), 16), pierre))
    # la cloche dans la baie, son ame allumee
    D.append(tuyau([(0, -19, 146), (0, 19, 146)], 1.9, "sombre", 7))
    D += tourne(cloche_glas(14.0, "vieil_or"), (0, 0, 146), (8, 6, 40))
    # epitaphe : signes lumineux, quelques-uns effaces
    g = np.random.default_rng(5)
    R_, E_ = [], []
    for j_, z in enumerate((92, 78, 64, 50, 38)):
        for i in range(5):
            y = 20 - i * 10
            if g.random() < .16 or (y > 8 and z in (92, 78)) and g.random() < .5:
                continue
            (R_ if g.random() < .72 else E_).append(((9.0, y, z), (0, -1, 0), (0, 0, 1), (1, 0, 0)))
    D.append(runes(R_, 8.2, "ame", 3, .9))
    D.append(runes(E_, 8.2, "sombre", 4, .7))
    # chaine en travers
    P = [(12, 40, 120), (13.5, 22, 106), (14, 0, 99), (13.5, -20, 101), (12, -40, 110)]
    D += maillons(spline(P, 50), 3.4, 1.2, "fer", 6)
    for s, z in ((1, 121), (-1, 111)):
        D.append(tour([(4.2, -2), (4.6, 0), (2.4, 2.4), (.01, 2.4)], 6, "fer", (0, 90, 0), (11.5, s * 34.5, z - 3), 16))
    for i, l in enumerate((58, 42)):                           # etoffe d'equipe jetee sur l'epaule de la stele
        D.append(haillon([(-6, 26 + i * 6, 152 - i * 7), (13, 27 + i * 6, 151 - i * 8), (15, 29 + i * 5, 150 - l * .6), (17, 30 + i * 6, 150 - l)], 7.0 - i, "equipe", 12 + i, 14, (0, 1, -.3), .5))
    o = penche(D)
    P = getV(st)
    P[:, 2] = np.maximum(P[:, 2], .2)
    setV(st, P)
    # tertre, mottes, main qui sort de terre, cierges
    v = fonds([(ell((4, 0, -4), (44, 53, 16)), 0), (ell((24, -16, 0), (19, 22, 11)), 6), (ell((-14, 26, 0), (20, 24, 13)), 6), ("-", box((0, 0, -30), (90, 90, 30)), .5)], 1.9)
    te = fige(tailler(v.mesh(v.D, M["peint_terre"], 850, 1), 9, .8, 18, 6))
    terre = lambda P, N: mel(mel((.052, .038, .040), (.105, .075, .062), sstep(-.2, .3, fbm(P / 9, 4, 4))), ms * .8, sstep(.12, .3, fbm(P / 12 + 3, 3, 6)))
    o.append(teint(te, terre))
    o.append(teint(cailloux(16, 34, 50, (5, 11), "peint_terre", 7, 1.0), terre))
    o.append(teint(cailloux(6, 38, 48, (7, 12), "peint_pierre", 9, 1.0, (-100, -30)), pierre))
    W = np.array((31, 20, 15.0))
    o.append(net(tube([W - (4, 0, 13), W - (2, 0, 5), W], [2.4, 1.9, 2.2], 6, M["os"]), 24))
    o += griffes_(W, (.22, -.12, 1), (-.55, -.2, .2), 1, 20, 1.6, "os", .75, .22, 5, 2)
    for x, y, hh, r in ((36, -22, 21, 3.6), (30, -31, 13, 3.0), (40, -12, 9, 3.2)):
        o.append(net(tube([(x, y, 2), (x + .4, y, 6 + hh * .5), (x, y + .4, 6 + hh)], [r * 1.15, r, r * .82], 8, M["cire"]), 24))
        o.append(net(tube([(x + r * .8, y + r * .5, 5.6 + hh), (x + r * .98, y + r * .6, hh), (x + r, y + r * .6, hh - 4)], [.7, 1.1, .4], 5, M["cire"]), 0))
        o.append(net(tube([(x, y, 6 + hh), (x, y, 8.6 + hh), (x - .8, y, 12 + hh), (x - 2, y, 16.5 + hh)], [.7, 2.2, 1.5, .05], 6, M["ame"]), 0))
    finir(o, "SM_P_Tombe", 9500, 1024, vues=VUES_O)


# ------------------------------------------------------------------ 27 Arlo : dague plantee
def daguesol():
    reset()
    commun()
    PS.GR["degats"] = .45
    lueur("sang", (1.0, .030, .020), .95)
    mk("ecarlate", (.420, .012, .016), .5, lo=.5, hi=1.6, edge=1.0, ao=5, genre=None)
    mk("creme", (.500, .420, .310), .6, lo=.5, hi=1.4, edge=1.0, ao=5, genre=None)
    peinte("peint_pierre", .85, edge=1.2, ao=8, bump=.5, genre=None)
    L = []
    w = [(0, 3.0), (.16, 5.6), (.45, 4.4), (1, 1.6)]
    for q in tranche_([(0, 0, 29), (0, 0, 14), (0, 0, -5)], w, w, [(0, 1.7), (.5, 1.4), (1, .8)], [(-1, 0, "acier"), (-.46, .95, "sombre"), (-.16, .8, "sang"), (.16, .8, "sombre"), (.46, .95, "acier"), (1, 0, None)], 12, (1, 0, 0)):
        L.append(q)
    for s in (1, -1):                                          # garde en cornes de bouffon
        L.append(net(tube(spline([(0, 0, 30.4), (0, s * 6, 31.5), (0, s * 11.5, 29), (0, s * 14, 23.5)], 9), [2.6, 2.4, 2.1, 1.9, 1.7, 1.5, 1.2, .9, .6], 7, M["or_p"]), 26))
        L += [net(H.blob((0, s * 14.3, 21.6), (2.4, 2.4, 2.4), "or_p", sub=2), 20), net(H.blob((0, s * 14.3, 20.0), (2.5, .5, .5), "noir", sub=1), 0)]
    L.append(tour([(.01, 27.6), (3.4, 28), (4.2, 30.4), (3.4, 32.8), (2.4, 33.6), (.01, 33.6)], 10, "or_p", angle=22))
    for s in (1, -1):
        L.append(plaque([(0, 3.0), (2.2, 0), (0, -3.0), (-2.2, 0)], .9, "sang", (90, 0, 90), (s * 4.2, 0, 30.6), .3))
    L.append(net(tube([(0, 0, 33), (0, 0, 37), (0, 0, 42), (0, 0, 46.5)], [2.3, 2.9, 2.6, 2.2], 9, M["ecarlate"]), 26))
    for s in (1, -1):
        for p in (0, PI):
            L.append(helice((0, 0, 33.4), (0, 0, 46.2), [2.5, 3.05, 2.85, 2.35], 1.25, .62, "noir" if s > 0 else "creme", s, p, 15, 4))
    L.append(tour([(.01, 45.8), (3.0, 46), (3.4, 47.4), (2.2, 48.6), (.01, 48.6)], 10, "or_p", angle=22))
    L += [net(H.blob((0, 0, 51.4), (3.7, 3.7, 3.7), "or_p", sub=2), 20), tour([(3.5, 50.9), (4.1, 51.4), (3.5, 51.9)], 14, "sombre", cap=False)]
    for i, (m, l, y) in enumerate((("equipe", 27, 4), ("ecarlate", 20, -6), ("creme", 15, 1))):
        L.append(haillon([(-1.5, y * .3, 48), (-8, y, 50 - i), (-13 - i, y * 1.8, 44), (-l * .9, y * 2.4, 46 - l * .55)], 2.2, m, 15 + i, 11, (0, 1, .2), .5))
    o = tourne(L, (0, 0, 0), (9, -13, 0))
    o.append(teint(cailloux(9, 5.5, 10.5, (4, 8), "peint_pierre", 3), lambda P, N: mel((.13, .115, .125), (.06, .05, .065), sstep(.1, -.2, fbm(P / 4, 3, 2)))))
    g = np.random.default_rng(2)
    for i in range(7):                                         # sol fendu
        a = i * TAU / 7 + g.normal() * .2
        r = g.uniform(13, 19)
        e, t = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        o.append(net(tube([e * 4 + (0, 0, .4), e * r * .5 + t * g.normal() * 1.5 + (0, 0, .35), e * r * .8 + t * g.normal() * 2 + (0, 0, .3), e * r + (0, 0, .2)], [1.2, .8, .5, .05], 4, M["noir" if i % 3 else "sang"]), 0))
    finir(o, "SM_P_DagueSol", 4500, 1024, vues=VUES_O)


# ------------------------------------------------------------------ Balises de vision
def oeil_verre(c, R, iris, mat="verre_f", n=(1, 0, 0), fente=True):
    """Globe de verre avec un iris lumineux tourne vers n."""
    c, n = np.asarray(c, float), unit(n)
    B = np.stack([unit(np.cross((0, 0, 1), n)), np.cross(n, unit(np.cross((0, 0, 1), n))), n], 1)
    L = [net(H.blob(tuple(c), (R, R, R), mat, sub=2), 0)]
    P = lambda r: math.sqrt(max(R * R - r * r, 0)) * 1.02
    q = [tour([(R * .78, P(R * .78) - .1), (R * .70, P(R * .70) + .25), (R * .45, P(R * .45) + .35), (.01, R * 1.05)], 16, iris, angle=0)]
    if fente:
        q.append(place(H.blob((0, 0, 0), (R * .15, R * .50, R * .10), "noir", sub=1), (0, 0, R * .99)))
    for x in q:
        setV(x, getV(x) @ B.T + c)
        L.append(net(x, 0))
    return L


def fanion(p, l, h, seed=1, sens=(-1, 0, 0), poids=.8):
    """Petit fanion fendu aux couleurs de l'equipe."""
    p, d = np.asarray(p, float), unit(sens)
    s = np.cross((0, 0, 1), d)
    G = grille(lambda u, v: [p[k] + d[k] * l * u * (1 - .28 * (1 - np.abs(v - .5) * 2) * u ** 3) + s[k] * 1.8 * np.sin(u * 5 + seed) * u - (k == 2) * (h * v * (1 - .25 * u) + .12 * h * u) for k in range(3)], 12, 14)
    q = coque(G, "equipe", None, tuple(p + s * 60), .7, .5, nu=10, nv=6, dos=True)
    return piece(q, 4, np.clip(((getV(q) - p) @ d) / l, 0, 1) * poids)


def balisev():
    reset()
    commun()
    PS.GR["degats"] = .5
    lueur("iris", (.10, 1.0, .20), .95)
    mk("verre_f", (.012, .110, .050), .08, lo=.6, hi=1.8, edge=.6, ao=4, genre=None)
    peinte("peint_plume", .72, edge=1.1, ao=6, bump=.12, streak=(1, 1, .3), genre=None)
    peinte("peint_pierre", .85, edge=1.2, ao=8, bump=.5, genre=None)
    o = [net(tube(spline([(0, 0, -1), (2.0, -.6, 22), (-1.4, .8, 46), (.4, 0, 68), (0, 0, 74)], 14), [4.4, 4.0, 3.5, 3.3, 3.2, 3.0, 2.9, 3.0, 2.9, 2.8, 2.9, 3.2, 4.2, 5.4], 7, M["bois"]), 20)]
    for i, (z, a, l) in enumerate(((30, 2.4, 9), (52, -1.2, 7))):      # moignons de branche
        e = np.array((math.cos(a), math.sin(a), .8))
        o.append(net(pointe([(0, 0, z), e * (l * .6, l * .6, 5) + (0, 0, z), e * (l, l, 11) + (0, 0, z)], 1.9, .7, "bois", 5, 5), 20))
    o += tourne(oeil_verre((0, 0, 0), 9.4, "iris"), (0, 0, 83))
    for i, a in enumerate((52, 128, 205, 308)):                 # griffes de bois autour du globe
        e = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        k = (1.0, .82, 1.08, .92)[i]
        o.append(net(pointe([e * 3 + (0, 0, 71), e * 9.5 + (0, 0, 75), e * 11.6 + (0, 0, 84), e * 7.5 + (0, 0, 84 + 11.5 * k)], 2.5, .2, "bois", 9, 5), 20))
    o.append(helice((0, 0, 62), (0, 0, 71), 3.5, 5, 1.0, "corde"))
    o.append(helice((1.2, 0, 14), (1.8, 0, 19), 4.2, 3, .9, "corde"))
    for i, (d, l) in enumerate((((-.35, .75, -.75), 19), ((-.6, .45, -.85), 15))):
        o.append(plume_((-1, 3.0, 65), d, (-.3, 1, .5), l, 3.0, [(0, (.10, .24, .10), 0), (.6, (.10, .24, .10), 0), (.7, (.035, .06, .035), 0), (1, (.035, .06, .035), 0)], i, courbe=.1))
    o.append(fanion((-3.0, -1.0, 60), 19, 11, 2, (-1, -.35, 0)))
    for k, s in enumerate((1, -1)):
        o.append(net(H.blob((3.0, s * 3.4 - 1, 57 - k * 4), (1.4, 1.4, 1.6), "os", sub=1), 18))
    o.append(teint(cailloux(8, 5, 9.5, (5, 9), "peint_pierre", 5), lambda P, N: mel((.12, .125, .125), (.05, .085, .04), sstep(0, .3, N[:, 2] + fbm(P / 5, 3, 2)))))
    finir(o, "SM_P_BaliseV", 4500, 1024, vues=VUES_O)


def balisec():
    reset()
    commun()
    PS.GR["degats"] = .9
    lueur("cri", (1.0, .035, .14), .95)
    lueur("cri2", (.60, .012, .075), .6)
    peinte("peint_pierre", .62, edge=1.5, ao=12, bump=.4, genre=None)
    o = []
    base = lambda P, N: mel((.075, .050, .068), (.028, .020, .034), sstep(.1, -.25, fbm(P / 9, 4, 3)))
    # borne trapue a six pans, taillee
    v = fonds([(limb([(0, 0, 10), (0, 0, 46)], [19, 15.5]), 0), ("-", box((0, 0, -40), (60, 60, 46)), .8), ("-", box((0, 0, 98), (60, 60, 46)), .8)], 1.0)
    X, Y, Z = v.X, v.Y, v.Z
    r = 20.5 - 4.2 * np.clip((Z - 6) / 46, 0, 1)
    D = np.maximum(6 - Z, Z - 52)
    for a in np.arange(6) * TAU / 6:
        D = np.maximum(D, X * math.cos(a) + Y * math.sin(a) - r * .90)
    q = v.mesh(np.array(np.broadcast_to(D, v.n), np.float32), M["peint_pierre"], 900, 1)
    o.append(teint(fige(tailler(q, 6, .75, 18, 3)), base))
    R_ = []
    for i in range(6):
        a = i * TAU / 6
        e = np.array((math.cos(a), math.sin(a), 0))
        t = np.array((-math.sin(a), math.cos(a), 0))
        for z in (18.5, 32.5):
            rr = (20.5 - 4.2 * (z - 6) / 46) * .90
            R_.append((e * (rr + .1) + (0, 0, z), t, unit(np.array((0, 0, 1)) - e * .09), e))
        # contreforts de fer aux aretes, griffes de couronne
        b = a + TAU / 12
        f = np.array((math.cos(b), math.sin(b), 0))
        o.append(poutre([f * 26 + (0, 0, 0), f * 22.6 + (0, 0, 9), f * 19.8 + (0, 0, 30), f * 18.0 + (0, 0, 51)], [3.8, 2.6, 2.2, 2.6], [3.4, 2.4, 1.9, 2.4], "fer", tuple(f), 4, 8, 8, 22))
        if i % 2 == 0:
            o.append(net(pointe([f * 17 + (0, 0, 51), f * 22 + (0, 0, 60), f * 20 + (0, 0, 71), f * 12.5 + (0, 0, 79)], 3.0, .15, "fer", 9, 5), 20))
        else:
            o.append(net(pointe([f * 17 + (0, 0, 51), f * 20 + (0, 0, 56), f * 20.5 + (0, 0, 62)], 2.6, .15, "fer", 5, 5), 20))
    o.append(runes(R_, 11.0, "cri", 6, .8, .11))
    for z, rr in ((7.5, 23.0), (52, 19.2)):
        o.append(anneau(rr, 2.0, 4.5, "sombre", 6, (0, 0, 30), (0, 0, z), 16))
    o.append(anneau(18.6, 1.0, 3, "cuivre", 6, (0, 0, 30), (0, 0, 54.6), 16))
    # cristal
    g = np.random.default_rng(4)
    for (x, y, hh, rr, tx_, ty_) in ((0, 0, 41, 8.6, 2, 1), (6.5, 3.5, 25, 5.2, 14, 14), (-6, 4.5, 28, 5.4, -14, 13), (-1.5, -7.5, 22, 5.0, -3, -20), (7.0, -4.5, 17, 4.0, 20, -14)):
        P = [(.01, 0), (rr * .8, 0), (rr, hh * .30), (rr * .86, hh * .66), (.01, hh)]
        q = tour(P, 5, "cri" if hh > 30 else "cri2", angle=0)
        V = getV(q)
        V[:, 2] += (V[:, 0] * .35 + V[:, 1] * .2) * (V[:, 2] > hh * .5) * (V[:, 2] < hh * .9)
        setV(q, V)
        o.append(place(q, (x, y, 53.5), (-ty_, tx_, g.uniform(0, 90))))
    o.append(tour([(17, 52), (14, 55.5), (.01, 56)], 6, "sombre", (0, 0, 30), cap=False))
    o.append(haillon([(20, 6, 47), (23.5, 7, 40), (23, 8, 32), (25.5, 9, 25)], 4.0, "equipe", 3, 10, (0, 1, 0), .5))
    o.append(haillon([(19, -9, 47), (22, -11, 41), (22, -11, 35), (24, -13, 31)], 3.4, "equipe", 5, 9, (.4, 1, 0), .5))
    a = np.linspace(0, TAU, 7) + TAU / 12
    o.append(net(tube(np.stack([18.9 * np.cos(a), 18.9 * np.sin(a), 47.5 + 0 * a], 1), [1.6] * 7, 5, M["equipe"]), 20))
    finir(o, "SM_P_BaliseC", 5500, 1024, vues=VUES_O)


def baliseb():
    reset()
    commun()
    PS.GR["degats"] = .6
    lueur("azur", (.030, .36, 1.0), .95)
    mk("laque", (.018, .070, .230), .32, lo=.5, hi=1.9, edge=1.6, ao=7, genre=None)
    o = []
    S = np.array((0, 0, 62.0))
    for i, a in enumerate((40, 165, 285)):
        e = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        K_, F_ = S * .52 + e * 13.5, e * 27
        for s in (1, -1):
            t = np.array((-e[1], e[0], 0)) * s * 1.9
            o.append(poutre([S + e * 3 + t, K_ + t * .8], [1.1, 1.0], [1.5, 1.3], "bois", tuple(e), 3.4, 6, 4, 22))
        o.append(poutre([K_ + (e * -1.4 + (0, 0, 3)), F_ + (0, 0, 1.5)], [1.5, 1.1], [1.7, 1.2], "bois", tuple(e), 3.4, 6, 4, 22))
        o.append(tour([(.01, -3.2), (2.2, -3), (2.8, -1.6), (2.8, 1.6), (2.2, 3), (.01, 3.2)], 9, "laiton", (90, 0, a), tuple(K_), 24))
        o.append(net(pointe([F_ + (0, 0, 5), F_ + (0, 0, 2), F_ + e * .8], 1.9, .2, "laiton", 4, 6), 22))
    o.append(anneau(12.0, .6, 1.4, "laiton", 18, c=(0, 0, 33)))
    o.append(tour([(.01, 57), (4.4, 57.5), (5.4, 60), (5.4, 63), (3.4, 65), (2.2, 68), (2.2, 71), (.01, 71)], 12, "laiton", angle=24))
    # longue-vue levee vers l'avant
    L = [tx([(.01, -31), (3.6, -31), (4.6, -29.5), (4.6, -27.5), (3.4, -26), (3.2, -12)], 12, "sombre"), tx([(4.6, -14), (4.8, -13), (4.8, 6)], 12, "laque", cap=False), tx([(6.4, 4), (6.6, 5), (6.9, 27), (8.6, 30), (9.6, 34), (9.6, 37), (8.0, 37.4), (7.6, 35)], 14, "laque", cap=False)]
    for x, r, w in ((-13.6, 5.3, 1.3), (-4, 5.2, .7), (5, 7.3, 1.5), (16, 7.1, .7), (27.5, 7.9, 1.2), (35.6, 10.2, 1.4)):
        L.append(tx([(r - 1.4, x - w), (r, x - w * .6), (r, x + w * .6), (r - 1.4, x + w)], 14, "laiton", cap=False))
    L += [tx([(8.4, 34.6), (6, 36.6), (.01, 37.8)], 14, "azur", angle=0, cap=False), tx([(2.8, -31.2), (.01, -31.8)], 9, "azur", angle=0)]
    a = np.linspace(-.7, PI + .7, 13)
    L.append(net(tube([(16 + 4.0 * math.cos(x), 0, 11.6 + 4.0 * math.sin(x)) for x in np.linspace(0, TAU, 13)], [.75] * 13, 5, M["laiton"]), 26))      # mire
    L.append(net(H.blob((16, 0, 11.6), (1.5, 1.5, 1.5), "azur", sub=1), 0))
    L.append(tuyau([(16, 0, 7), (16, 0, 8.2)], 1.3, "laiton", 6))
    for i in range(3):                                         # molette graduee
        L.append(tour([(.01, 5.2), (3.6 - i * .9, 5.2 + i * 1.0), (3.6 - i * .9, 6.2 + i * 1.0), (.01, 6.2 + i * 1.0)], 10, "laiton" if i % 2 == 0 else "sombre", (90, 0, 0), (0, 0, 0), 22))
    o += tourne(L, (0, 0, 74), (0, -22, 0))
    o.append(anneau(7.6, 1.6, 1.6, "laiton", 14, (90, 0, 0), (0, 0, 74)))
    o.append(tuyau([(-20, 1, 62), (-14, 3, 52), (-3, 2, 58)], .5, "corde", 4, 8))
    # girouette d'equipe
    o.append(tuyau([(-10, 0, 76), (-11, 0, 95)], [.9, .6], "laiton", 5))
    o.append(fanion((-11, 0, 94.5), 20, 10, 3, (-1, .2, 0)))
    for p, r in (((9, -4, 27), 2.6),):                          # plomb suspendu
        o.append(tuyau([(1, -1, 57), (1, -1, 26)], .45, "corde", 4))
        o.append(tour([(.01, 26), (2.0, 24.5), (2.6, 21), (.01, 14)], 7, "laiton", c=(1, -1, 0), angle=20))
    finir(o, "SM_P_BaliseB", 5000, 1024, vues=VUES_O)


# ------------------------------------------------------------------ Projectiles
def disque():
    reset()
    commun()
    PS.GR["degats"] = .6
    lueur("turq", (.020, .85, .70), .9)
    mk("bleui", (.055, .090, .190), .30, .8, lo=.5, hi=2.2, edge=2.0, ao=5, genre=None)
    o = []
    for i in range(4):
        L = []
        C = spline([(12, -8, 0), (27, -12, .6), (41, -5, .6), (46.3, 14, 0)], 10)
        for q in tranche_(C, [(0, 5), (.35, 7.6), (.7, 5.4), (1, 0)], [(0, 5), (.35, 6.6), (.7, 4.4), (1, 0)], [(0, 2.3), (.5, 1.8), (1, .2)], [(-1, 0, "acier"), (-.52, .75, "or_p"), (-.38, 1.0, "bleui"), (.42, 1.0, "or_p"), (.56, .75, "acier"), (1, 0, None)], 10, (0, 0, 1)):
            L.append(q)
        L.append(net(pointe([(30, -17, 0), (36, -20.5, 0), (43, -20, 0)], 2.2, .1, "or_p", 6, 4), 16))
        L += [net(q, 20) for q in cabochon((20.5, -11, 2.0), 2.8, 3.8, "turq", "or_p", (0, 0, 1), 1.2, 9, .8)]
        L.append(net(H.blob((20.5, -11, -2.0), (2.8, 3.8, 1.2), "turq", sub=1), 0))
        o += tourne(L, r=(0, 0, 90 * i))
    o.append(anneau(17.5, 2.6, 4.2, "or_p", 22))
    o.append(anneau(15.6, 3.1, 1.3, "bleui", 22))
    a = np.arange(12) * TAU / 12
    for z in (1,):
        o.append(rivets_(np.stack([15.8 * np.cos(a), 15.8 * np.sin(a), 0 * a + z * 2.6], 1), np.tile((0, 0, z), (12, 1)), .9, "laiton", 5))
    o.append(net(tube([(0, -14, 0), (0, 0, 0), (0, 14, 0)], [2.4, 2.7, 2.4], 8, M["cuir"]), 26))
    o.append(helice((0, -11, 0), (0, 11, 0), 2.9, 4, .85, "equipe", n=19, seg=3))
    for i, (p, d) in enumerate((((-16, 6), (-1, .7)), ((-13, 12), (-.6, 1)))):
        d = unit((*d, 0))
        p = np.array((*p, 0), float)
        o.append(haillon([p, p + d * 8 + (0, 0, 2), p + d * 15 + (0, 0, -1), p + d * 24], 2.6, "equipe", 3 + i, 9, (-d[1], d[0], 0), .4))
    finir(o, "SM_P_Disque", 2960, 1024, pied=None, vues=VUES_P)


def carreau():
    reset()
    commun()
    PS.GR["degats"] = .4
    lueur("lune", (.30, .55, 1.0), .9)
    mk("ebene", (.040, .030, .042), .4, lo=.5, hi=2.4, edge=1.7, ao=6, genre=None)
    o = [net(tube([(-27, 0, 0), (-10, 0, 0), (14, 0, 0)], [1.5, 1.7, 1.8], 8, M["ebene"]), 26)]
    for n in ((0, 0, 1), (0, 1, 0)):                            # fer en croix
        w = [(0, 1.8), (.10, 5.4), (.28, 3.6), (.70, 2.6), (1, 0)]
        for q in tranche_([(10, 0, 0), (20, 0, 0), (30, 0, 0)], w, w, [(0, 1.9), (.6, 1.4), (1, .1)], [(-1, 0, "argent"), (-.3, 1.0, "lune"), (.3, 1.0, "argent"), (1, 0, None)], 12, n):
            o.append(q)
    o.append(tx([(2.0, 6), (3.0, 7), (3.2, 9), (2.3, 11)], 9, "argent"))
    o.append(tx([(1.9, -2.5), (2.9, -1), (3.0, 3), (1.9, 4.5)], 9, "lune", angle=0))          # ampoule d'eau benite
    for x in (-3, 5):
        o.append(tx([(1.7, x - .9), (3.2, x - .5), (3.2, x + .5), (1.7, x + .9)], 9, "argent", cap=False))
    for i in range(3):
        a = 90 + i * 120
        P2 = [(-28, 1.2), (-30, 7.6), (-24, 7.0), (-13, 1.4)]
        o.append(place(plaque(P2, .55, "argent", (90, 0, 0), b=.10), (0, 0, 0), (a - 90, 0, 0)))
    o.append(tx([(1.5, -30), (2.3, -29), (2.3, -27), (1.6, -26)], 8, "argent"))
    o.append(helice((-12, 0, 0), (-5, 0, 0), 1.8, 5, .65, "equipe"))
    finir(o, "SM_P_Carreau", 2000, 512, pied=None, vues=VUES_P)


def epingle():
    reset()
    commun()
    PS.GR["degats"] = .3
    peinte("peint_fil", .45, lueur_=True, edge=.8, ao=3, genre=None)
    o = [net(tube([(-17, 0, 0), (-8, 0, 0), (6, 0, 0), (20, 0, 0), (30, 0, 0), (35, 0, 0)], [2.1, 2.2, 1.9, 1.4, .8, .05], 8, M["argent"]), 26)]
    a = np.linspace(0, TAU, 19)
    q = net(tube(np.stack([-24 + 8.4 * np.cos(a), 3.0 * np.sin(a) * (1 - .15 * np.cos(a)), 0 * a], 1), [1.35] * 19, 6, M["argent"]), 26)      # chas
    o.append(q)
    for x in (-15.6, -13.4, -11.2):                             # filets graves
        o.append(tx([(2.0, x - .7), (2.7, x), (2.0, x + .7)], 9, "laiton", cap=False))
    fil = [(9, 1.9, 0), (4, 0, 2.3), (0, -2.4, 0), (-4, 0, -2.5), (-8, 2.6, 0), (-13, 1.5, 3.2), (-21, 0, 3.4), (-24.5, 0, 0), (-25, .5, -3.2), (-28, 4, -2.5), (-33, 7.0, 1.0), (-37, 3.0, 3.0), (-36, -3, 1.5), (-31, -6.5, 0), (-27, -8.5, -1.5)]
    q = net(tube(spline(fil, 58), np.interp(np.linspace(0, 1, 58), [0, .04, .85, 1], [.5, 1.05, 1.0, .12]), 6, M["peint_fil"]), 40)
    o.append(teint(q, (.55, .012, .012), .45))
    q = net(tube(spline([(-25, 0, 1.5), (-30, -2.5, 2.5), (-35, -8, .5), (-31, -13, -1)], 14), np.linspace(.95, .12, 14), 5, M["peint_fil"]), 40)
    o.append(teint(q, (.45, .010, .012), .35))
    o.append(net(H.blob((9.4, 1.4, .6), (1.8, 1.6, 1.6), "filrouge", sub=1), 18))
    o.append(haillon([(-18, 2.0, .5), (-24, 6, 2), (-29, 10, .5), (-34, 10.5, 1.5)], 1.8, "equipe", 3, 8, (0, 1, .3), .4))
    finir(o, "SM_P_Epingle", 2200, 512, pied=None, vues=VUES_P)


def boulon():
    reset()
    commun()
    PS.GR["degats"] = .8
    peinte("peint_cuivre", .42, .8, edge=1.7, ao=5, bump=.2, genre="metal")
    lueur("verdi", (.06, 1.0, .50), .95)
    cu = lambda P, N: mel(mel((.480, .165, .062), (.200, .066, .034), sstep(.05, -.3, fbm(P / 5, 3, 3))), (.070, .320, .250), sstep(.16, .26, fbm(P / 4 + 3, 3, 7)))
    o = [teint(tx([(5.4, -9), (5.9, -8), (6.0, 6), (5.7, 9), (4.6, 14), (2.8, 18.5), (1.6, 20.5)], 10, "peint_cuivre", angle=24, cap=False), cu)]
    o.append(tx([(2.6, 17.5), (2.8, 18.6), (1.6, 21), (.01, 23)], 8, "acier"))
    o.append(tx([(5.0, 1.6), (8.6, 1.8), (9.2, 2.8), (9.2, 6.2), (8.6, 7.2), (5.0, 7.4)], 6, "laiton", angle=16))      # ecrou
    pas = [(5.4, -9)] + [(5.6 + 1.0 * (k % 2), -8.6 + k * 1.05) for k in range(9)] + [(5.6, 1.4)]
    o.append(tx(pas, 12, "sombre", angle=16, cap=False))
    o.append(tx([(6.0, -9.2), (6.8, -10), (5.0, -12), (6.4, -15.4), (5.4, -15.6), (3.6, -12), (.01, -11.6)], 10, "sombre", angle=24))
    for i in range(4):
        P2 = [(-3, 5.2), (-10, 5.6), (-18, 12.4), (-12.5, 12.8)]
        q = plaque(P2, .7, "peint_cuivre", (90, 0, 0), b=.12)
        o.append(place(teint(q, cu), (0, 0, 0), (45 + 90 * i, 0, 0)))
    o.append(net(tube([(-11.5, 0, 0), (-15.5, 0, 0), (-19, .4, .3), (-22.5, -.2, 0)], [3.2, 3.8, 2.2, .05], 6, M["verdi"]), 0))
    a = np.arange(8) * TAU / 8
    o.append(rivets_(np.stack([10.5 + 0 * a, 5.6 * np.cos(a), 5.6 * np.sin(a)], 1), np.stack([.2 + 0 * a, np.cos(a), np.sin(a)], 1), .8, "laiton", 5))
    for s in (1, -1):
        o.append(net(H.blob((8.6, s * 4.2, 4.2), (1.3, 1.0, 1.0), "verdi", sub=1), 0))
    o.append(anneau(6.5, 1.0, 1.2, "equipe_m", 12, (0, 90, 0), (12.6, 0, 0)) if False else tx([(5.0, 12.2), (5.6, 12.4), (5.0, 14.6), (4.4, 14.8)], 10, "equipe_m", cap=False))
    finir(o, "SM_P_Boulon", 1800, 512, pied=None, vues=VUES_P)


def plumelame():
    reset()
    commun()
    PS.GR["degats"] = .4
    lueur("cire_r", (1.0, .018, .045), .9)
    mk("encre", (.020, .016, .028), .28, .5, lo=.5, hi=3.2, edge=2.2, ao=5, genre=None)
    mk("encre2", (.060, .055, .085), .30, .7, lo=.5, hi=2.4, edge=2.0, ao=5, genre=None)
    mk("papier", (.480, .400, .280), .85, lo=.5, hi=1.4, edge=1.0, ao=5, genre=None)
    o = []
    wa = [(0, .8), (.10, 4.6), (.24, 7.0), (.36, 8.2), (.375, 4.6), (.47, 7.8), (.62, 7.8), (.635, 4.2), (.75, 5.8), (1, 0)]
    wb = [(0, .8), (.10, 3.6), (.30, 5.6), (.31, 3.0), (.42, 5.8), (.56, 5.8), (.57, 2.8), (.72, 4.6), (1, 0)]
    for q in tranche_(spline([(-15, 0, 0), (0, 1.2, .3), (18, 1.2, .3), (33, -2.0, 0)], 30), wa, wb, [(0, 1.4), (.5, 1.1), (1, .1)], [(-1, 0, "acier"), (-.72, .5, "encre"), (-.12, 1.1, "cire_r"), (.12, 1.1, "encre"), (.72, .5, "acier"), (1, 0, None)], 44, (0, 0, 1)):
        o.append(q)
    o.append(net(tube(spline([(-32, .5, 0), (-24, -.4, 0), (-13, 0, 0), (0, 1.2, .3), (16, 1.2, .3)], 10), [.25, 1.4, 1.7, 1.8, 1.6, 1.4, 1.2, .9, .6, .2], 7, M["os"]), 26))
    o.append(net(pointe([(-27, 0, 0), (-30, .3, 0), (-33.5, .6, 0)], 1.7, .1, "cire_r", 4, 5), 0))
    for i, x in enumerate(np.linspace(-9, 23, 10)):              # barbes en relief
        for s, w in ((1, wa), (-1, wb)):
            k = (x + 6 + 15) / 48
            l = np.interp(k, [q[0] for q in w], [q[1] for q in w]) * .80
            y0 = 1.1 - 3.0 * max(0, (x - 16) / 17) ** 1.5
            o.append(net(tube([(x, y0 + s * .5, 1.25), (x + 3.4, y0 + s * l * .55, 1.0), (x + 7.0, y0 - .5 * max(0, (x - 12) / 12) + s * l, .55)], [.25, .55, .06], 4, M["encre2"]), 0))
    for i, (s, l) in enumerate(((1, 9), (-1, 8), (1, 7), (-1, 6))):      # duvet de lames a la base
        x = -14 + i * 1.2
        for q in tranche_([(x, 0, 0), (x - l * .5, s * 2.6, .4), (x - l, s * 3.4, 0)], [(0, 1.2), (.4, 1.7), (1, 0)], [(0, 1.2), (.4, 1.7), (1, 0)], [(0, .7), (1, .1)], [(-1, 0, "encre2"), (0, 1, "encre"), (1, 0, None)], 5, (0, 0, 1)):
            o.append(q)
    o.append(tour([(3.6, -1.2), (4.0, -.2), (3.4, .9), (2.6, 1.2), (.01, 1.0)], 11, "cire_r", (0, 0, 0), (-11.5, 0, 1.6), 20))
    o.append(tour([(.01, 1.4), (1.9, 1.3), (2.1, .6)], 5, "encre", (0, 0, 0), (-11.5, 0, 1.7), 16, cap=False))
    o.append(haillon([(-12, 1, 1), (-18, 5, 2.5), (-24, 6, .5), (-31, 9, 1.5)], 2.3, "papier", 4, 10, (0, 1, .2), .8))
    o.append(haillon([(-12, -1, 1), (-17, -5, 2), (-22, -5, .5), (-28, -8, 1.0)], 1.9, "equipe", 6, 9, (0, 1, -.2), .5))
    finir(o, "SM_P_PlumeLame", 2600, 512, pied=None, vues=VUES_P)


def lunejouet():
    reset()
    commun()
    PS.GR["degats"] = .25
    peinte("peint_lune", .45, .12, lueur_=True, edge=1.4, ao=6, bump=.12, lo=.6, hi=1.3, genre=None)
    lueur("etoile_", (1.0, .62, .16), .95)
    lueur("lavande", (.42, .20, 1.0), .85)
    v = fonds([(ell((0, 0, 0), (19.5, 19.5, 7.6)), 0), ("-", ell((-10.5, 0, 0), (17.0, 14.4, 40)), 1.6), ("-", ell((3.0, 14.0, 5.6), (2.6, 2.6, 1.7)), .6), ("-", ell((12.5, -9.5, 5.2), (1.7, 1.7, 1.3)), .5), ("-", ell((5.0, -14.0, 5.0), (2.4, 2.4, 1.6)), .5)], .55)
    q = fige(tailler(v.mesh(v.D, M["peint_lune"], 850, 1), 5.0, .7, 20, 3))
    o = [teint(q, lambda P, N: mel((.700, .610, .400), (.420, .320, .190), sstep(.1, -.3, fbm(P / 6, 3, 3)) * .8 + gs(P, (3.0, 14.0, 5.0), (3, 3, 2)) * .7), .22)]
    a = np.radians(np.linspace(-126, 126, 25))                  # jonc serti sur la tranche
    o.append(net(tube(np.stack([19.6 * np.cos(a), 19.6 * np.sin(a), 0 * a], 1), .25 + 1.0 * np.cos(a / math.radians(126) * PI / 2) ** .6, 5, M["laiton"]), 30))
    zs = lambda x, y: 7.6 * math.sqrt(max(1 - (x * x + y * y) / 380.0, .05)) + .15
    pose = lambda L: [(x, y, zs(x, y)) for x, y in L]
    o.append(net(tube(spline(pose([(13.6, -3.6), (11.2, -1.0), (11.0, 2.4), (13.2, 5.4)]), 9), [.12, .5, .75, .85, .9, .85, .75, .5, .12], 5, M["lavande"]), 0))      # paupiere close
    for a, b in (((11.8, -2.0), (9.4, -3.8)), ((10.9, .6), (8.0, .4)), ((11.7, 3.6), (9.4, 5.4))):
        o.append(net(tube(pose([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b]), [.65, .45, .06], 4, M["lavande"]), 0))
    o.append(net(tube(spline(pose([(15.2, -4.6), (16.4, .6), (15.6, 5.8)]), 6), [.1, .45, .55, .55, .4, .1], 4, M["laiton"]), 20))      # sourcil grave
    for z in (1, -1):
        for k, (x, y, r) in enumerate(((4.5, 15.2, 1.3), (-2.0, 17.4, 1.0), (14.8, -9.6, 1.1))):
            o.append(net(H.blob((x, y, z * (4.6 - k * .6)), (r, r, .8), "lavande", sub=1), 0))
    # etoile pendue dans le creux
    o.append(tuyau([(6.4, 0, 0), (1.6, 0, 0)], .5, "laiton", 5))
    P2 = [(math.cos(k * PI / 5) * (6.2 if k % 2 == 0 else 2.8), math.sin(k * PI / 5) * (6.2 if k % 2 == 0 else 2.8)) for k in range(10)]
    V = [(*p, 0) for p in P2] + [(0, 0, 2.2), (0, 0, -2.2)]
    q = mesh("etoile", V, [(i, (i + 1) % 10, 10) for i in range(10)] + [((i + 1) % 10, i, 11) for i in range(10)], M["etoile_"])
    bpy_normales(q)
    o.append(place(net(q, 0), (-4.6, 0, 0)))
    for s, l in ((1, 13), (-1, 10)):
        p = np.array((-11.0, s * 15.6, 0))
        o.append(net(H.blob(tuple(p), (1.8, 1.8, 1.8), "laiton", sub=1), 18))
        o.append(haillon([p, p + (-4, s * 1.5, 1.5), p + (-l * .7, -s * .5, -.5), p + (-l, s * 1.0, .8)], 1.8, "equipe", 8 + s, 8, (0, 1, .2), .5))
    tourne(o, r=(-32, 0, 0))
    finir(o, "SM_P_LuneJouet", 2600, 512, pied=None, vues=VUES_P)


# ------------------------------------------------------------------ Sort d'invocateur « Ralliement » : etendard plante
def etendard():
    reset()
    commun()
    PS.GR["degats"] = .8
    ivoire, brique, brique2 = np.array((.470, .390, .270)), np.array((.300, .046, .026)), np.array((.120, .020, .018))
    peinte("peint_toile", .92, marque=((tuple(ivoire), 0.0), (tuple(brique2), 0.0)), edge=.8, ao=10, bump=.35, streak=(1, 1, .3), genre="tissu")
    peinte("peint_terre", .95, edge=.5, ao=10, bump=.8, genre=None)
    peinte("peint_pierre", .85, edge=1.2, ao=9, bump=.5, genre=None)
    mk("bois_n", (.058, .032, .022), .74, lo=.4, hi=2.0, streak=(1, 1, .12), edge=1.3, bump=.6, ao=8)
    mk("bronze", (.330, .170, .058), .40, .85, lo=.36, hi=1.8, edge=1.6, ao=7)
    Z0, LT, LG, CY = 226.0, 114.0, 78.0, 11.0                    # toile decalee : la hampe ne cache pas le soleil
    t = np.linspace(0, 1, 80)
    th = np.radians(7 + 42 * sstep(.08, .70, t) - 16 * t)       # le vent couche la toile vers l'arriere : elle se lit d'en haut
    xs, zs = np.r_[0, np.cumsum(np.sin(th[1:]) * LT / 79)], np.r_[0, np.cumsum(np.cos(th[1:]) * LT / 79)]
    lb = lambeaux(20, (0, 13), 14, 4, 20)

    def toile(u, v):
        bord_ = 1 - .16 * np.exp(-((v - .62) / .035) ** 2) * (u > .5) - .11 * np.exp(-((v - .36) / .03) ** 2) * (u < .5) - .07 * v
        x = -6.5 - np.interp(v, t, xs) + 3.4 * np.sin(v * 7 + u * 5) * v + 2.4 * np.cos(u * 11 + v * 2) * (.25 + v)
        z = Z0 - 2.2 - np.interp(v, t, zs) - 2.0 * np.sin(u * PI * 6) ** 2 * (1 - v) ** 8 - lb(u) * v ** 9
        return x, CY + (u - .5) * LG * bord_, z

    def plan_(P):
        return P[:, 1] - CY, np.interp(Z0 - 2.2 - P[:, 2], zs, t) * LT

    def f_ivoire(P):
        y, s = plan_(P)
        bas = s - 84 - .42 * np.abs(y) + 1.0 * np.sin(y * .8)      # pointe ivoire au bas, galon en haut
        return np.maximum(bas, 10 - s)

    def f_sombre(P):
        return 5.0 * (fbm(P / 9 + 4, 3, 6) - .30)

    def teinte(base):
        return lambda P, N: np.asarray(base) * (1 + .45 * fbm(P / 13, 3, 5))[:, None] * (1 - .35 * sstep(75, 118, plan_(P)[1]))[:, None]
    H_ = []                                                     # tout ce qui penche avec la hampe
    q = coque(grille(toile, 44, 50), "peint_toile", None, (-260, 0, 60), .8, .5, .2, .12, 0, 18, 26, False, (0, 1, 1, 1), True, angle=30)
    fl = lambda q: piece(q, 4, np.clip(plan_(getV(q))[1] / LT, 0, 1) ** 1.3 * .75)
    H_.append(fl(fige(champ(teint(q, teinte(brique)), f_ivoire, f_sombre))))

    def sur_toile(u, v, h):
        p = np.array(toile(u, v)).T.reshape(-1, 3)
        a, b = np.array(toile(u + .01, v)).T.reshape(-1, 3) - p, np.array(toile(u, v + .01)).T.reshape(-1, 3) - p
        n = unit(np.cross(a, b))
        n *= np.sign(n @ np.array((1, 0, .6)))[:, None]
        return p + n * h, n
    for (u0, u1, v0, v1, bi), c in (((.05, .25, .13, .28, .03), ivoire), ((.70, .92, .67, .80, -.03), ivoire * .72), ((.20, .40, .80, .92, .02), brique)):      # pieces rapportees
        def pz(u, v):
            U_, V_ = np.broadcast_arrays(u, v)
            s_ = U_.shape
            p, _ = sur_toile((u0 + (u1 - u0) * U_ + bi * V_).ravel(), (v0 + (v1 - v0) * V_ + bi * .8 * U_).ravel(), .85)
            return tuple(p[:, k].reshape(s_) for k in range(3))
        q = coque(grille(pz, 8, 8), "peint_toile", None, (-260, 0, 60), .55, .4, .2, .1, 0, 4, 4, False, (1, 1, 1, 1), False, angle=30)
        H_.append(fl(champ(teint(q, teinte(c)))))
        w = np.array([.14, .38, .62, .86])
        o1, z1 = np.ones(4), np.zeros(4)
        A = np.concatenate([np.stack(x, 1) for x in ((w, z1), (w, o1), (z1, w), (o1, w))])
        d = np.concatenate([np.tile(x, (4, 1)) for x in ((0, 1), (0, 1), (1, 0), (1, 0))]).astype(float)
        uv = lambda B: (u0 + (u1 - u0) * B[:, 0] + bi * B[:, 1], v0 + (v1 - v0) * B[:, 1] + bi * .8 * B[:, 0])
        C, n = sur_toile(*uv(A), 1.2)
        D2, _ = sur_toile(*uv(A + d * .05), 1.2)
        H_.append(fl(poignees(C, D2 - C, n, 2.1, .52, "corde", seg=3)))
    # embleme : soleil brise en appliques cousues sur les deux faces ; disque fendu en biais, les moities ont glisse, deux rayons perdus

    def applique(Q, k):
        Q = np.asarray(Q, float)
        n_, m = len(Q), Q.mean(0)
        r_ = np.linalg.norm(Q - m, axis=1)[:, None]
        B = np.concatenate([Q, m + (Q - m) * (1 - .55 / r_), m[None]])
        h = np.repeat((.45, 1.45, 1.55) if k > 0 else (.35, -.65, -.75), (n_, n_, 1))[:, None]
        P, N = sur_toile(.5 + B[:, 0] / LG, B[:, 1] / LT, h)
        F = [(i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i) for i in range(n_)] + [(n_ + i, n_ + (i + 1) % n_, 2 * n_) for i in range(n_)]
        if np.cross(P[n_ + 1] - P[n_], P[2 * n_] - P[n_]) @ N[2 * n_] * k < 0:
            F = [f[::-1] for f in F]
        H_.append(fl(champ(teint(net(mesh("applique", P, F, M["peint_toile"]), 24), teinte(ivoire * 1.05)))))
    nb, tb, O_ = np.array((.62, .78)), np.array((-.78, .62)), np.array((6.0, 49.0))
    a0 = math.atan2(nb[1], nb[0])
    for k in (1, -1):
        for s in (1, -1):
            gl = O_ + s * (nb * 1.5 + tb * 1.9)
            b = a0 + (0 if s > 0 else PI) + np.linspace(-PI / 2, PI / 2, 8)
            zig = [-tb * s * x + nb * z for x, z in ((-5.5, 1.5), (-1.0, -1.4), (4.5, 1.2))]
            applique([gl + 11.5 * np.array((math.cos(x), math.sin(x))) for x in b] + [gl + x for x in zig], k)
        for i in range(10):
            if i in (3, 8):
                continue
            d = np.array((math.cos(i * TAU / 10), math.sin(i * TAU / 10)))
            e = np.array((-d[1], d[0]))
            gl = O_ + (1 if d @ nb > 0 else -1) * (nb * 1.5 + tb * 1.9)
            l = 26.5 if i % 2 == 0 else 21.5
            applique([gl + d * 14.2 - e * 3.3, gl + d * 18 - e * 2.7, gl + d * l + e * (1.6 if i % 4 == 0 else -1.2), gl + d * 18 + e * 2.7, gl + d * 14.2 + e * 3.3], k)
    # hampe, ferrures, pointe de bronze
    Hp = spline([(0, 0, -1), (1.8, 1.0, 70), (-1.2, -1.4, 150), (.4, 0, 243)], 12)
    H_.append(net(tube(Hp, np.linspace(2.9, 2.1, 12), 8, M["bois_n"]), 24))
    axe = lambda z: np.array([np.interp(z, Hp[:, 2], Hp[:, k]) for k in (0, 1)] + [z])
    for z, h, m in ((9, 5.5, "fer"), (62, 2.2, "fer"), (131, 2.2, "fer"), (213, 1.8, "fer"), (238, 2.6, "bronze")):
        H_.append(tour([(2.0, -h), (3.5, -h), (3.8, -h * .7), (3.8, h * .7), (3.5, h), (2.0, h)], 10, m, c=tuple(axe(z)), angle=24, cap=False))
    for z in (62, 131):
        b = np.arange(4) * TAU / 4 + z
        H_.append(rivets_(np.stack([np.cos(b) * 3.7, np.sin(b) * 3.7, 0 * b], 1) + axe(z), np.stack([np.cos(b), np.sin(b), 0 * b], 1), .75, "bronze", 5))
    H_.append(helice(axe(90), axe(108), 2.9, 8, .85, "corde"))
    w = [(0, 1.8), (.22, 5.4), (.5, 3.9), (1, 0)]
    H_ += list(tranche_([(.4, 0, 240), (.4, 0, 250), (.4, 0, 261)], w, w, [(0, 1.9), (.4, 1.6), (1, .15)], [(-1, 0, "bronze"), (-.2, 1.0, "or_p"), (.2, 1.0, "bronze"), (1, 0, None)], 9, (1, 0, 0)))
    # traverse, anneaux de corde, cordelettes et glands
    T0, T1 = np.array((-4.6, CY - 44, Z0 - 1.0)), np.array((-4.6, CY + 44, Z0 + 1.6))
    H_.append(net(tube([T0, (T0 + T1) / 2 + (0, 0, .8), T1], [1.7, 2.0, 1.7], 7, M["bois_n"]), 24))
    for p in (T0, T1):
        H_.append(net(H.blob(tuple(p), (2.9, 3.3, 2.9), "bronze", sub=1), 18))
    a = np.linspace(0, TAU, 7)
    for k in range(7):
        y = (k / 6 - .5) * (LG - 5)
        c = T0 + (T1 - T0) * ((y + 44) / 88)
        H_.append(net(tube(np.stack([c[0] - .8 + 3.0 * np.cos(a), c[1] + .8 * np.sin(a), c[2] - 1.0 + 3.3 * np.sin(a)], 1), [.75] * 7, 4, M["corde"]), 40))
    H_.append(helice((-1.5, -3.4, Z0 - 3), (-1.5, 3.4, Z0 + 4), 3.4, 3, .9, "corde"))
    haut = axe(236)
    for s, p in ((-1, T0), (1, T1)):
        H_.append(tuyau([haut, (haut + p) / 2 + (0, 0, -3.5), p + (0, -s * 5, 1.5)], .75, "corde", 5, 8))
        e = p + (0, -s * 1.5, -1)
        l = 34 if s > 0 else 25
        g = [tuyau([e, e + (1.0, s * 1.0, -l * .5), e + (-1.5, s * .5, -l)], .7, "corde", 5, 6), tour([(.01, 3), (1.7, 2.4), (2.1, 1.0), (1.3, 0), (2.9, -9.5), (.01, -9.0)], 7, "corde", c=tuple(e + (-1.5, s * .5, -l)), angle=20)]
        for q in g:
            H_.append(piece(q, 4, np.clip((e[2] - getV(q)[:, 2]) / 45, 0, 1) * .6))
    # rubans aux couleurs de l'equipe, noues sous la pointe
    for i, (y, l) in enumerate(((12, 46), (-10, 35))):
        H_.append(haillon([(-2, y * .15, 234), (-13, y * .7, 238), (-l * .62, y, 231), (-l, y * 1.5, 226 - 5 * i)], 3.7, "equipe", 70 + i, 9, (0, 1, .2), .5))
    H_.append(net(tube([axe(234) + (3.3 * math.cos(x), 3.3 * math.sin(x), 0) for x in np.linspace(0, TAU, 9)], [1.5] * 9, 5, M["equipe"]), 30))
    o = tourne(H_, (0, 0, 0), (2.6, -3.0, 0))
    # pied : terre remuee et pierres calees
    v = fonds([(ell((0, 0, -3), (25, 23, 13)), 0), (ell((-9, 8, -1), (14, 13, 9)), 5), ("-", box((0, 0, -30), (90, 90, 30)), .4)], 1.4)
    o.append(teint(fige(tailler(v.mesh(v.D, M["peint_terre"], 360, 1), 7, .8, 18, 6)), lambda P, N: mel((.050, .036, .030), (.120, .082, .055), sstep(-.2, .3, fbm(P / 8, 4, 4)))))
    roche = lambda P, N: mel((.165, .155, .150), (.070, .066, .075), sstep(.1, -.25, fbm(P / 8, 3, 2)))
    o.append(teint(cailloux(6, 6, 11, (10, 15), "peint_pierre", 11, 6.0), roche))
    o.append(teint(cailloux(8, 16, 25, (7, 12), "peint_pierre", 12, 0.5), roche))
    finir(o, "SM_P_Etendard", 7800, 1024, vues=VUES_O)


# ------------------------------------------------------------------ Lancement
if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        CUIT[0] = not what.startswith("k_")
        try:
            globals()[what[2:] if what.startswith("k_") else what]()
        except Exception:                                      # un croquis rate n'arrete pas les suivants
            import traceback
            print("RATE", what, traceback.format_exc()[-900:])
            if CUIT[0]:
                raise
    log("FINI")
