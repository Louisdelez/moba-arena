"""Bodil, la Briseuse de Boucliers : guerriere de Skarn, grand bouclier rond fendu, epee courte, trophees de planches brisees (CHAMPIONS_60.md, 61).

Lancer : pool.ps1 'h_bodil:croquis61' | 'h_bodil:champion61' | 'h_bodil:arme61'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from h_hagen import *

brancher(sys.modules[__name__])

SQUELETTE = "Quinn"
TEINT = (.660, .425, .330)
CUIVRE, CUIVREC = A3(.215, .046, .018), A3(.520, .150, .052)
LOUP, LOUPC = A3(.060, .050, .052), A3(.330, .275, .225)
RB = 36.0                                                                       # rayon du bouclier


def image_guede(res=1024):
    """Peinture du bouclier : huit bras qui tournent, cernes, usee par les coups ; rend (bleu, blanc)."""
    y, x = np.meshgrid((np.arange(res) + .5) / res * 2 - 1, (np.arange(res) + .5) / res * 2 - 1, indexing="ij")
    r, a = np.hypot(x, y), np.arctan2(y, x)
    g = np.random.default_rng(3)
    n = sum(np.sin(x * p + y * q + c) / (1 + .02 * math.hypot(p, q)) for p, q, c in g.uniform(-46, 46, (22, 3)))
    n = n / n.std()
    f = np.sin(4 * a + 7.5 * r ** .8)
    aa = 6 / res
    f = f + .42                                                                 # le bleu domine, le bois nu dessine les bras
    bras = np.clip(f / aa / 14 + .5, 0, 1) * (r < .84) * (r > .20)
    bord = np.clip((.030 - np.abs(np.abs(f) * r * .12 - .0)) / aa / 1.2 + .3, 0, 1) * (r < .84) * (r > .22)
    ring = np.clip((.018 - np.abs(r - .865)) / aa + .5, 0, 1)
    dents = ((a * 24 / TAU + 40) % 1 - .5)
    tri = np.clip((.5 - np.abs(dents) * 2 - (r - .885) / .075 * .5) / .08, 0, 1) * (r > .885)
    griffes = np.ones_like(x)
    for _ in range(26):                                                          # rayures de lames
        px, py, t, l = *g.uniform(-.8, .8, 2), g.uniform(0, PI), g.uniform(.12, .45)
        u, w = (x - px) * math.cos(t) + (y - py) * math.sin(t), -(x - px) * math.sin(t) + (y - py) * math.cos(t)
        griffes = np.minimum(griffes, np.clip((np.abs(w) - .008 * np.clip(1 - np.abs(u) / l, 0, 1)) / aa * 1.5, 0, 1))
    use = sstep(2.0, 1.55, n) * griffes
    image_motif("guede_b", np.clip(bras + tri, 0, 1) * use * .96)
    image_motif("guede_c", np.clip(bord + ring, 0, 1) * sstep(1.1, .7, n) * griffes)


def matieres_():
    matieres()
    acier_("fer_h", (.072, .078, .096), rough=.38, lo=.50, hi=2.1, edge=2.3, bump=.10, scale=.06)
    acier_("fer_c", (.270, .290, .345), rough=.30, lo=.60, hi=1.7)
    braise_("guede_l", (.060, .420, 1.0))
    braise_("guede_l2", (.50, .85, 1.0))
    mk("planche", (.235, .135, .072), .62, lo=.45, hi=1.8, streak=(1, 1, .08), edge=1.7, scale=.10, ao=5, bump=.12, cavity=.95, genre=None)
    mk("pl_rouge", (.260, .058, .040), .62, lo=.45, hi=1.8, streak=(1, 1, .08), edge=1.9, scale=.10, ao=5, bump=.12, cavity=.95, genre=None)
    mk("pl_ocre", (.360, .235, .085), .62, lo=.45, hi=1.8, streak=(1, 1, .08), edge=1.9, scale=.10, ao=5, bump=.12, cavity=.95, genre=None)
    for n, c in (("guede_l", (.10, .48, 1, 1)), ("guede_l2", (.55, .85, 1, 1)), ("planche", (.14, .30, .52, 1)), ("pl_rouge", (.40, .10, .07, 1)), ("pl_ocre", (.50, .33, .13, 1))):
        M[n].diffuse_color = c
    image_guede()
    embleme("planche", "guede_b", (0, 0), RB * 2, (.022, .175, .520))
    embleme("planche", "guede_c", (0, 0), RB * 2, (.560, .520, .420))


def planches(xs, haut, bas, mat, R, ep=1.6, bombe=3.2, jeu=.22, n=9, seed=1):
    """Planches verticales d'un bouclier : haut(x), bas(x) limites ; bombe : creux du disque. Repere : face vers -Y."""
    L, g = [], np.random.default_rng(seed)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        u = np.linspace(a + jeu, b - jeu, 6)[None]
        w = np.linspace(0, 1, n)[:, None]
        t, d = np.vectorize(haut)(u), np.vectorize(bas)(u)
        if (t - d).max() < 1.0:
            continue
        Z = np.maximum(t, d + .3) + (d - np.maximum(t, d + .3)) * w
        X = np.broadcast_to(u, Z.shape)
        Y = -bombe * (1 - (X ** 2 + Z ** 2) / R ** 2) + g.uniform(-.25, .25)
        o = coque(np.stack([X, Y, Z], 2), mat, None, (0, 60, 0), ep, .3, .1, .22, -.6, 5, n - 1, False, (0, 0, 0, 0), True, angle=24)
        P = getV(o)
        o.data.attributes["uvm"].data.foreach_set("vector", np.stack([P[:, 0], P[:, 2], P[:, 2]], 1).astype(np.float32).ravel())
        L.append(o)
    return L


def cercle_fer(R, a0, a1, bombe=0.0, n=None, r=1.5, mat="fer_h"):
    """Jante de fer d'un bout de bouclier (degres), crampons poses dessus."""
    n = n or max(6, int(abs(a1 - a0) / 7))
    a = np.radians(np.linspace(a0, a1, n))
    P = np.stack([np.cos(a) * R, 0 * a - .4, np.sin(a) * R], 1)
    o = tube(P, [r] * n, 6, M[mat])
    V = getV(o)
    V[:, 1] = (V[:, 1] + .4) * 1.25 - .4
    setV(o, V)
    L = [net(o, 24)]
    for t in np.radians(np.arange(min(a0, a1) + 12, max(a0, a1) - 4, 30)):
        e = A3(math.cos(t), 0, math.sin(t))
        s = A3(-math.sin(t), 0, math.cos(t))
        L.append(poutre([e * (R + 1.2) + (0, -.6, 0), e * (R - 4.2) + (0, -2.4, 0)], [1.5, .9], [.55, .35], "fer_c", (0, -1, 0), 4, 8, 4, 20))
        L.append(net(H.blob(tuple(e * (R - 2.6) + (0, -2.7, 0)), (.75, .6, .75), "fer_c", sub=1), 20))
        P = getV(L[-2])
        setV(L[-2], P + s * 0)
    return L


def tourne_(L, deg, pivot=(0, 0, 0), axe="y"):
    """Tourne des pieces autour d'un pivot, dans le plan du bouclier."""
    a, p = math.radians(deg), A3(*pivot)
    for q in L:
        P = getV(q) - p
        c, s = math.cos(a), math.sin(a)
        if axe == "y":
            P = np.stack([P[:, 0] * c - P[:, 2] * s, P[:, 1], P[:, 0] * s + P[:, 2] * c], 1)
        setV(q, P + p)
    return L


def bouclier_fendu():
    """Le grand bouclier de Bodil : fendu du bord au coeur, la fente luit, cinq agrafes de fer la tiennent."""
    r = np.random.default_rng(12)
    rond = lambda x: math.sqrt(max(0, (RB - .6) ** 2 - x * x))
    xs = [-RB + 1, -25.5, -16.5, -8.0, 1.0]
    dent = lambda x: 0
    G = planches(xs, lambda x: rond(x), lambda x: -rond(x), "planche", RB, seed=3)
    xs = [1.0, 9.5, 18.5, 27.0, RB - 1]
    casse = lambda x: rond(x) - (13.0 + 4.0 * math.sin(x * 1.9) if 14 < x < 40 else 0) * float(sstep(13, 20, x))      # morceau emporte
    D = planches(xs, casse, lambda x: -rond(x), "planche", RB, seed=5)
    G += cercle_fer(RB, 92, 266)
    D += cercle_fer(RB, -88, 26) + cercle_fer(RB, 62, 88, r=1.4)
    for i, (x, z) in enumerate(((21.0, 13.5), (24.5, 14.8), (17.0, 18.5), (29.5, 9.8))):          # esquilles
        D.append(net(pointe([(x, -1.6, z), (x + .3, -2.0, z + 3.0), (x - .4, -1.4, z + 6.0 + i)], 1.1, .05, "planche", 5, 4, None, [1, .7, .03]), 12))
    tourne_(D, -5.5, (1.0, 0, -RB))                                               # les deux moities s'ecartent vers le haut
    L = G + D
    # Lumiere dans la fente : eclats de guede
    K = [(.6, 1.2, -24), (1.2, .6, -8), (1.0, .4, 8), (2.4, .6, 20), (3.0, 1.0, 33.0)]
    fe = tranche(K, [(0, .3), (.5, 1.5), (1, 3.4)], [(0, .3), (.5, 1.5), (1, 3.4)], [(0, .6), (1, 1.2)], [(-1, .3, "guede_l"), (-.3, 1, "guede_l2"), (.3, 1, "guede_l"), (1, .3, None)], 24, nrm=(0, 1, 0), angle=14)
    L += fe
    for i in range(9):
        z = -2 + i * 4.1
        s = (-1) ** i
        l = 1.6 + .55 * i
        L.append(net(pointe([(1.6 + .02 * z, -2.6, z), (1.6 + s * l * .5, -3.4, z + 1.2), (1.6 + s * l * 1.4, -2.9 + .02 * l, z + 2.6 + r.uniform(-1, 1.5))], .55 + .05 * i, .04, "guede_l2" if i % 2 else "guede_l", 6, 5, None, [1, .8, .03]), 10))
    for z, w in ((12.5, 5.2), (21.0, 5.8), (28.6, 6.2)):                           # agrafes
        x = 1.6 + .02 * z + (z + RB) * .045
        L.append(poutre([(x - w, -1.6, z - .4), (x - w, -5.2, z - .2), (x, -5.7, z), (x + w, -5.0, z + .3), (x + w, -1.4, z + .4)], [1.15], [.62], "fer_c", (0, 0, 1), 4, 8, 14, 22))
        for s in (1, -1):
            L.append(net(H.blob((x + s * w, -4.9, z + s * .3), (1.5, 1.0, 1.5), "fer_h", sub=1), 18))
    # Umbo : dome de fer, couronne de griffes, oeil de guede
    pr = [(10.4, 2.4), (10.8, 3.6), (9.2, 4.6), (7.8, 5.0), (7.2, 6.6), (5.6, 9.4), (3.0, 11.2), (.05, 11.8)]
    q = tour([(a, -b) for a, b in pr], "fer_h", "y", (0, 0, 0), 16, angle=20)
    bpy_normales(q)
    L.append(q)
    for i in range(8):
        a = i * TAU / 8 + .2
        e = A3(math.cos(a), 0, math.sin(a))
        L.append(net(H.blob(tuple(e * 9.2 + (0, -4.7, 0)), (1.0, .8, 1.0), "fer_c", sub=1), 18))
        L += tranche([e * 7.4 + (0, -5.6, 0), e * 5.6 + (0, -9.2, 0), e * 2.6 + (0, -11.6, 0)], [(0, 1.1), (1, .5)], [(0, 1.1), (1, .5)], .45, [(-1, .2, "fer_c"), (0, 1, "fer_c"), (1, .2, None)], 8, nrm=unit(e + A3(0, -1, 0)), angle=16)
    L += [net(q, 20) for q in cabochon((0, -11.6, 0), 2.6, 2.6, "guede_l2", "fer_c", (0, -1, 0), 1.6, 12, .8)]
    # Une fleche cassee et une lame de hache restees dans le bois
    d = unit(A3(-.35, -1, .30))
    p = A3(-20, -2.0, 15)
    L.append(net(tube([p - d * 2, p + d * 9.5], [.55, .55], 6, M["bois"]), 20))
    L.append(net(pointe([p + d * 9.4, p + d * 11.0, p + d * 12.4 + (.4, 0, .3)], .6, .05, "bois", 4, 4), 10))
    L += tranche([(-14.5, -6.2, -17), (-19.0, -4.4, -20.5), (-23.5, -2.2, -23.0)], [(0, 3.2), (.5, 4.8), (1, 6.6)], [(0, 2.6), (1, 3.0)], [(0, 1.0), (1, .3)], [(-1, .5, "fer_h"), (0, 1, "fer_h"), (.75, .8, "tranchant"), (1, .1, None)], 10, nrm=(.35, -.75, .55), angle=16)
    # Dos : traverse, poignee, courroies
    L.append(poutre([(-30, 1.4, -2), (0, -.6, 0), (30, 1.4, -1)], [2.2], [.8], "bois", (0, 1, 0), 4, 8, 10, 22))
    return L


def pose_bouclier(L, k):
    """Du repere du bouclier vers l'avant-bras gauche."""
    d = unit(k.c - k.b)
    n = A3(.72, -.52, .46)
    n = unit(n - d * (n @ d))
    u = -np.cross(n, d)                                                          # haut du bouclier : vers l'avant du corps
    o_ = k.b + (k.c - k.b) * .80 + n * 8.6
    v_ = unit(d * -.62 + u * .78)                                                # planches en biais : la fente monte vers l'epaule
    w = np.cross(v_, n)
    for q in L:
        P = getV(q)
        setV(q, o_ + np.outer(P[:, 0], w) + np.outer(-P[:, 1], n) + np.outer(P[:, 2], v_))
        if np.linalg.det(np.stack([w, -n, v_])) < 0:
            q.data.flip_normals()
        tag(q, "lowerarm_l")
    return L


def trophee(R, a, dz, mat, xs, seed, fer=(20, 160)):
    """Moitie de bouclier vaincu, bord casse en dents."""
    r = np.random.default_rng(seed)
    p = r.uniform(0, 6, 2)
    rond = lambda x: math.sqrt(max(0, (R - .3) ** 2 - x * x))
    c = lambda x: dz + 1.4 * math.sin(x * 1.7 + p[0]) + 1.0 * math.sin(x * 3.1 + p[1])
    L = planches(xs, rond, c, mat, R, 1.1, 1.6, .16, 6, seed)
    a_ = np.radians(np.linspace(fer[0], fer[1], 14))
    q = tube(np.stack([np.cos(a_) * R, 0 * a_ - .3, np.sin(a_) * R], 1), [.85] * 14, 6, M["fer_h"])
    L.append(net(q, 24))
    for t in np.radians(np.linspace(fer[0] + 14, fer[1] - 14, 4)):
        L.append(net(H.blob((math.cos(t) * (R - 1.8), -1.5, math.sin(t) * (R - 1.8)), (.7, .6, .7), "fer_c", sub=1), 18))
    return tourne_(L, a)


def epee_courte():
    """Glaive de Skarn : lame large en feuille, gouttiere de guede, garde courte, pommeau a cinq lobes."""
    L = []
    W = [(0, 5.0), (.10, 4.7), (.38, 5.4), (.62, 6.6), (.78, 6.0), (.92, 2.9), (1, 0)]
    co = lambda q: [(t, q * v) for t, v in ((0, 1.0), (.58, 1.0), (.78, .6), (.86, 0), (1, 0))]
    L += tranche([(0, 0, 9), (0, 0, 78)], W, W, [(0, 1.7), (.6, 1.5), (1, .1)], [(-1, 0, "tranchant"), (-.64, .80, "fer_c"), (-.56, 1.0, "fer_h"), (co(-.24), 1.05, "fer_c"), (co(-.17), .55, "guede_l"), (0, .40, "guede_l"), (co(.17), .55, "fer_c"), (co(.24), 1.05, "fer_h"), (.56, 1.0, "fer_c"), (.64, .80, "tranchant"), (1, 0, None)], 60)
    for s in (1, -1):                                                             # runes frappees dans la gouttiere
        for i in range(7):
            z = 16 + i * 6.0
            x = s * 1.45
            L.append(net(tube([(x, -.5, z - 1.7), (x, -.5, z + 1.7)], .26, 4, M["guede_l2"]), 0))
            q = (1.2, -.6, .4, 1.5, -1.1, .1, .9)[i]
            L.append(net(tube([(x, -.5, z + q), (x, .75, z + q + (.9 if i % 2 else -.9))], .22, 4, M["guede_l2"]), 0))
    L.append(poutre([(0, -7.6, 7.4), (0, 0, 7.0), (0, 7.6, 7.4)], [2.1, 2.5, 2.1], [1.4, 1.9, 1.4], "fer_h", (0, 0, 1), 4, 12, 12, 20))
    for s in (1, -1):
        L.append(tailler(H.blob((0, s * 8.0, 7.7), (2.3, 1.9, 2.2), "fer_c", sub=2), 1.6, .8))
        L.append(net(tube([(s * 2.3, -6.4, 7.4), (s * 2.6, 0, 7.0), (s * 2.3, 6.4, 7.4)], [.05, .42, .05], 5, M["guede_l"]), 0))
    poignee(L, -7.5, 5.6, 1.75, "guede" if "guede" in M else "cuir", "fer_c", 1.6, .95)
    L.append(poutre([(0, -5.2, -8.6), (0, 0, -8.3), (0, 5.2, -8.6)], [1.9, 2.2, 1.9], [1.0, 1.3, 1.0], "fer_h", (0, 0, 1), 4, 12, 8, 20))
    for y, z, r_ in ((-3.6, -10.6, 1.7), (0, -11.8, 2.4), (3.6, -10.6, 1.7)):
        L.append(tailler(H.blob((0, y, z), (1.7, r_, r_), "fer_c", sub=2), 1.6, .8))
    L += [net(q, 20) for s in (1, -1) for q in cabochon((s * 1.7, 0, -11.8), 1.0, 1.0, "guede_l2", None, (s, 0, 0), .5, 8)]
    ruban_(L, (0, -.6, -9.5), 22, 1.4, "guede" if "guede" in M else "cuir", None, 2, (.25, -.35, -.9))
    return L


def arme_seule():
    B = bouclier_fendu()
    bouge(B, (0, 0, 0))
    for q in B:                                                                    # montre debout, a cote de l'epee, face a +X
        P = getV(q)
        setV(q, np.stack([-P[:, 1], P[:, 0] + 50, P[:, 2] + 30], 1))
    return epee_courte() + B


def vues_arme(c, h):
    return [("a", 0, 0, 330, (1100, 800), (0, 32, 32)), ("b", -45, 15, 330, (1100, 800), (0, 32, 32)), ("c", 0, 0, 190, (900, 900), (0, 50, 34))]


def natte(A, O, r, c, bout, n, t="head", plat=.85, seed=1):
    """Natte vue de l'exterieur : A trajet, O direction du dehors en chaque point (pour une couronne)."""
    g = np.random.default_rng(seed)
    A = spline(np.asarray(A, float), 120)
    T = unit(np.gradient(A, axis=0))
    O = spline(np.asarray(O, float), 120)
    O = unit(O - T * (O * T).sum(1)[:, None])
    S = np.cross(T, O)
    c, bout = np.asarray(c, float), np.asarray(bout, float)
    core = tube(A[::4], [r * .70] * 30, 8, M["crin"])
    set_col(core, "peint", np.tile((*c * .35, 0), (len(core.data.vertices), 1)).astype(np.float32))
    out = [tag(net(core, 30), t)]

    def p(q, x, y):
        i = min(int(np.clip(q, 0, 1) * 119), 119)
        return A[i] + S[i] * x * r + O[i] * y * r
    dt = 1.0 / n
    for i in range(n + 1):
        s = 1 if i % 2 else -1
        q = i * dt
        X = [p(q - .4 * dt, s * .30, .30 * plat), p(q + .3 * dt, s * .98, .58 * plat), p(q + 1.05 * dt, s * .80, 1.0 * plat), p(q + 1.8 * dt, s * .05, 1.05 * plat), p(q + 2.35 * dt, -s * .38, .55 * plat)]
        cc = c * g.uniform(.80, 1.25)
        out.append(tag(meche4(X, r * .66, cc, bout * g.uniform(.75, 1.05), 8, (.35, .98, 1.08, .9, .25), dehors=O[min(int(np.clip(q + dt, 0, 1) * 119), 119)], ep=.62), t))
    return out


def couronne(v, cap):
    """Deux nattes epaisses posees en couronne, cheveux tires, meches folles."""
    T = [tag(tailler(crane_cheveux(v, CUIVRE * .85, 6.8, 2.0, -7.6, .8, 0, 5.0, gonfle=.35), 2.4, .85), "head")]
    r = np.random.default_rng(61)
    for i in range(11):                                                            # du front vers la couronne
        x = -.92 + 1.84 * i / 10
        y0, z0 = -.92 + .45 * x * x, .56 - .24 * abs(x) ** 1.5
        D_ = [(x, y0, z0), (x * .98, y0 + .35, z0 + .30), (x * .86, y0 + .95, z0 + .42), (x * .6, y0 + 1.5, z0 + .10)]
        T.append(tag(meche4(sur_crane(v, cap, D_, .1, 1.5, n=7), 2.0 * r.uniform(.85, 1.15), CUIVRE * r.uniform(.9, 1.6), CUIVREC * r.uniform(.7, 1.0), 9, (.30, 1, 1.05, .95, .5), ep=.50), "head"))
    for i in range(9):                                                             # de la nuque vers la couronne
        a = -.80 + 1.60 * i / 8
        x = math.sin(a)
        D_ = [(x * .85, math.cos(a), -.95), (x * .95, math.cos(a), -.35), (x * .92, math.cos(a) * .95, .20)]
        T.append(tag(meche4(sur_crane(v, cap, D_, .1, 1.3, n=6), 2.1, CUIVRE * r.uniform(.7, 1.2), CUIVREC * .75, 8, (.35, 1, 1, .6), ep=.45), "head"))
    c0 = E0 + A3(0, 1.7, 2.6)
    e_ = lambda x, dz: .50 + .16 * math.cos(x) + dz                                 # posee sur le front, plus basse sur la nuque
    pt = lambda x, dz, h: sur_crane(v, cap, [(math.sin(x) * math.cos(e_(x, dz)), -math.cos(x) * math.cos(e_(x, dz)), math.sin(e_(x, dz)))] * 2, h, h, n=2)[0]
    for dz, ph, w, sd, n in ((0, .3, 1.85, 4, 22), (.40, 1.2, 1.5, 9, 17)):          # la grande natte, une plus petite au-dessus
        a = np.linspace(0, TAU, 25) + ph
        P = np.array([pt(x, dz, w * .55) for x in a])
        T += natte(P, P - c0 + (0, 0, 1.0), w, CUIVRE * 1.3, CUIVREC * .95, n, seed=sd)
    for x, m_ in ((.72, "guede_l"), (-1.9, "fer_c"), (2.9, "fer_c")):               # anneaux enfiles sur la natte
        p, q = pt(x - .05, 0, 1.2), pt(x + .05, 0, 1.2)
        d = unit(q - p)
        T.append(tag(net(tube([p - d * .6, p - d * .1, q + d * .1, q + d * .6], [2.0, 2.45, 2.45, 2.0], 8, M[m_]), 22), "head"))
    for s, x, l, w in ((1, 5.6, 9.5, .62), (-1, 5.8, 12.0, .70), (1, 6.8, 13.5, .55), (-1, 3.4, 5.0, .5)):
        T.append(tag(meche4([E0 + (s * x * .8, -6.0, 6.6), E0 + (s * x * 1.05, -7.4, 5.4), E0 + (s * (x + 1.6), -6.6, 4.4 - l * .5), E0 + (s * (x + 1.0), -6.6, 5.4 - l)], w, CUIVRE * 1.6, CUIVREC, 8, (.5, 1, .8, .5, .03)), "head"))
    P = [E0 + (6.4, 2.5, .5), E0 + (8.6, 1.5, -5.0), E0 + (8.9, -1.0, -12.0), E0 + (8.6, -3.5, -18.0)]      # une seule petite natte, a gauche
    T += tresse(P, [.9, .95, .6], CUIVRE * 1.4, CUIVREC, 8, "head", (1,), .8, 7, axe=(.8, -.6, 0))
    T.append(tag(net(tube([P[-1] + (0, 0, 1.0), P[-1] - (0, 0, 1.0)], [1.1, 1.1], 7, M["guede_l"]), 22), "head"))
    return T


def champion61():
    reset()
    rig("Quinn")
    mats3(guede=S_((.022, .120, .330)), cuirh=CUIR_((.115, .058, .034)), cuirn=CUIR_((.052, .032, .028)), laineg=S_((.120, .112, .112)), bande=S_((.420, .365, .280)), ecru=S_((.480, .425, .330)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    mk("maille", (.052, .056, .072), .45, .60, lo=.6, hi=1.7, edge=.8, scale=.05, ao=7, bump=.05, cavity=.9, genre=None)
    mailles()
    taches()
    brode("maille", "mailles", 1.35, (.215, .225, .270), None, .75, .95, rug=.36)
    brode("maille", "taches", 26.0, (.62, .50, .42), None, .0, .6, ton=True)
    brode("guede", "taches", 24.0, (.45, .50, .62), None, .0, .8, ton=True)
    brode("guede", "vagues", 7.0, (.330, .400, .470), (1.5, 7.5), .0, .85, .6)
    brode("cuirh", "taches", 20.0, (.50, .44, .44), None, .0, .8, ton=True)
    brode("laineg", "asanoha", 4.0, (.060, .056, .060), None, .0, .6)
    M["maille"].diffuse_color, M["crin"].diffuse_color = (.20, .21, .26, 1), (.12, .10, .10, 1)
    bd.PLANS.clear()
    bd.PLANS.update(guede=5.5, cuirh=5.0, laineg=5.0, fer_h=5.0)
    o = []
    k = Chair(o, "femme", {"pelvis": 1.13, "spine": 1.13, "chest": 1.13, "clav": 1.18, "neck": 1.18, "upper": 1.42, "fore": 1.36, "mi": 1.28, "hand": 1.13, "thigh": 1.16, "shin": 1.14, "foot": 1.10, "toes": 1.08})
    bleu, bleuc = (.030, .190, .520), (.110, .440, .900)
    v, T = tete4(k, TEINT, dict(menton=(0, -.15, .25), menton2=(.10, -.10, .20), angle=(.25, 0, .15), arcade=(.05, .10, -.10), racine=(.05, .15, 0), nez=(0, .25, .35), base_nez=(.05, .15, .30), aile=(.12, .05, .20), pommette=(.45, -.30, .10), joue=(.40, -.20, .25), bouche=(.10, 0, .35), levre=(0, -.12, .35)), 12800, 1.04,
                 iris=(.200, .400, .300), sourcil=CUIVRE * .95, levres=(.440, .180, .150), cils=True, fronce=.22, epais=1.10, taches=260, regard=(.04, 0),
                 marques=[([(1.35, -1.55), (3.0, -1.45), (4.6, -1.35), (6.6, -.75)], [.42, .56, .55, .30], bleu, .93, True), ([(-1.6, -1.60), (0, -1.75), (1.6, -1.60)], [.40, .34, .40], bleu, .85, False), ([(2.4, -1.7), (2.55, -3.3), (2.45, -4.6)], [.34, .24, .03], bleu, .9, True), ([(3.5, -1.7), (3.75, -3.9), (3.7, -5.6)], [.34, .26, .03], bleu, .9, True), ([(4.6, -1.5), (4.95, -3.1), (4.9, -4.3)], [.30, .22, .03], bleu, .9, True),
                          ([(1.7, -1.30), (3.2, -1.18), (5.0, -1.02)], [.02, .09, .02], bleuc, .75, True), ([(3.9, 4.3), (3.6, 3.0), (3.5, 1.9)], [.02, .12, .06], (.84, .56, .47), .95, False), ([(-.9, -5.8), (-.7, -7.4), (-1.1, -8.7)], [.03, .11, .02], (.84, .56, .47), .9, False)])
    T += couronne(v, v.nu - 1.1)
    log("tete")
    tv, D = k.vt, k.T
    av = lambda P, e=1.6: tv.onto(D, P, (0, -1, 0), e)
    dos = lambda P, e=1.6: tv.onto(D, P, (0, 1, 0), e)
    # Peau, cotte de mailles jusqu'aux coudes, jupon de mailles
    o.append(chairm_(k, TRONC, lambda p: p[:, 2] > 145.5, TEINT, "auto", .7, nom="gorge"))
    o.append(repere_etoffe(chairm_(k, TRONC, lambda p: (p[:, 2] < 150) & (p[:, 2] > 90) & (np.hypot(p[:, 0], p[:, 1] - 1) > 6.6), TEINT, "auto", .42, "maille", "haubert", 1.0)))
    for s in (1, -1):
        q = chairm_(k, BRAS, lambda p, s=s: p[:, 0] * s > 0, TEINT, "auto", .5, "maille", "manche", 1.2)
        o.append(repere_membre(q, k.a * (s, 1, 1), k.b * (s, 1, 1)))
    k.membre(coque(enroule(k.vb, k.A, k.a, k.b, np.linspace(-PI, PI, 36, endpoint=False)[None], np.linspace(.86, .99, 4)[:, None], 1.7, 18, 1.0, True), "cuirn", "fer_c", tuple(k.b), .6, .5, .16, .12, -.4, 34, 3, True, (0, 1, 0, 0), angle=26), "auto", "lr")
    o.append(chairm_(k, AVANT, lambda p: p[:, 0] < 0, TEINT, "auto", .7, nom="avant"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        o.append(chairm_(k, MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, TEINT, t, .6, nom="main"))
    o.append(tag(col_montant(145.0, 150.5, 11.6, 10.2, "maille", "fer_c", 1.2, 0, h=lambda u: -1.6 * np.cos(PI * u) ** 8), "neck"))

    def cotte(u, w):
        a = TAU * u
        r = np.interp(w, [0, .3, 1], [16.6, 18.4, 21.6]) + .9 * pli(a * 9 + .6 * np.sin(2 * a)) * w
        return np.sin(a) * r, -1.2 - np.cos(a) * r * .85, 100 - (31 + 1.4 * np.cos(a * 12)) * w
    ond = lambda P: .26 * np.clip((100 - P[:, 2]) / 45, 0, 1) ** 1.4
    o.append(tag(coque(grille(cotte, 12, 81)[:, :-1], "maille", "fer_c", (0, -1, 80), .5, .5, .16, .12, 0, 76, 9, True, (0, 1, 0, 0), True, angle=30), "skirt", ond))
    # Corselet de cuir lace, grand tablier de guede devant et derriere
    q, G = cuir_plat(k, D, 128.0, 101.0, lambda w: np.interp(w, [0, .25, 1], [1.05, 1.45, 1.55]), 0, "cuirh", "fer_c", 1.9, 12, 32, .8, .9, (.7, .3), haut=lambda u, w: (-3.2 * np.exp(-(u / .22) ** 2) + 1.6 * np.exp(-((np.abs(u) - .42) / .2) ** 2)) * (1 - w) ** 2, t="belly")
    o.append(q)
    q, _ = cuir_plat(k, D, 123.0, 101.0, .92, 1.46, "cuirh", "fer_c", 1.9, 10, 26, .8, .9, (.7, .3), t="belly", centre=PI)
    o.append(q)
    for i in range(5):                                                              # lacage de guede
        z = 121.5 - 4.2 * i
        a, b, c = av([(-2.4, 0, z), (0, 0, z - 1.6), (2.4, 0, z - 3.2)], 3.1)
        o.append(tag(net(tube([a, b, c], .34, 5, M["guede_l"]), 0), "belly"))
        a, b, c = av([(2.4, 0, z), (0, 0, z - 1.6), (-2.4, 0, z - 3.2)], 3.3)
        o.append(tag(net(tube([a, b + (0, -.4, 0), c], .34, 5, M["ecru"]), 0), "belly"))
        for x in (-2.7, 2.7):
            o.append(tag(net(H.blob(tuple(av([(x, 0, z)], 3.0)[0]), (.6, .45, .6), "fer_c", sub=1), 20), "belly"))
    for sg, y0 in ((-1, -16.2), (1, 14.0)):
        dc = dechire(12, 14 + sg, (0, 3.0), 1)
        L_ = 52 if sg < 0 else 44
        f = lambda u, w, sg=sg, y0=y0, dc=dc, L_=L_: ((u * 2 - 1) * (6.6 + 2.6 * w), y0 + sg * (7.0 * w + .2) - sg * 1.0 * np.abs(u * 2 - 1) ** 2 + .9 * pli(u * 8 + 1) * w, 100 - (L_ - dc(u)) * w)
        o.append(pan(f, "guede", "ecru", 22, 20, .55, 1.0, (0, -1, 75), "skirt", ond, (0, 1, 1, 1), None, (.9, .4), 14, 18))
    # Lanieres de cuir cloutees, une sur deux plus longue
    for i in range(14):
        a = .44 + (TAU - .88) * i / 13
        if abs(a - PI) < .42:
            continue
        d = A3(math.sin(a), -math.cos(a) * .86, 0)
        l = 27.0 if i % 2 else 33.0
        c = A3(0, -1.2, 0)
        P = [c + d * 18.0 + (0, 0, 99), c + d * 20.8 + (0, 0, 99 - l * .35), c + d * 23.0 + (0, 0, 99 - l * .7), c + d * 24.8 + (0, 0, 99 - l)]
        s_ = unit(np.cross(d, (0, 0, 1)))
        q = ruban(P, 2.75, "cuirh" if i % 2 else "cuirn", "fer_h", tuple(s_), "skirt", .26, .75, .5, 7, [1, 1, 1.05, 1.0], dehors=(0, -1, 80))
        o.append(tag(q, "skirt", ond))
        S_p = spline(np.array(P), 30)
        for t in (.42, .62, .82, .95):
            p = S_p[int(t * 29)] + unit(d) * 1.5
            o.append(tag(net(H.blob(tuple(p), (.85, .85, .85), "fer_c", sub=1), 20), "skirt", ond))
    # Baudrier croise, ceinture, boucle a tete de belier stylisee, corne de guerre
    P = np.concatenate([[(-13.5, 2, 151.0)], av([(-11.5, 0, 144), (-4, 0, 134), (5, 0, 124), (13, 0, 112)], 2.2), [(17.5, -1.0, 104)]])
    o.append(ruban(P, 2.0, "cuirn", "fer_c", (1, 0, .3), "auto", 0, .8, .4, 50, dehors=(0, 0, 128)))
    o += tags(boucle4(av([(-3.0, 0, 132.8)], 3.2)[0], (.1, -1, .1), unit(A3(.66, 0, -.75)), 2.5, 2.4, "fer_c", .42), "chest")
    o.append(bague(tv, D, 100.5, 3.4, .3, .8, "cuirn", "fer_c", 2.8, 1.0, t="pelvis", bord=.5))
    p = av([(0, 0, 100.5)], 4.4)[0]
    o += tags([net(q, 20) for q in cabochon(tuple(p), 3.6, 3.6, "fer_h", "fer_c", (0, -1, 0), 1.6, 12, .8)] + [net(q, 20) for q in cabochon(tuple(p + (0, -1.4, 0)), 1.5, 1.5, "guede_l", None, (0, -1, 0), .7, 10)], "pelvis")
    for s in (1, -1):
        a = np.linspace(0, 1, 12)
        X = p + np.stack([s * (3.4 + 3.2 * np.sin(a * 3.6)), -.5 - 1.0 * a, 1.6 - 4.6 * a + 2.4 * np.sin(a * 5)], 1)
        o.append(tag(net(tube(X, np.interp(a, [0, .6, 1], [1.1, .8, .05]), 6, M["fer_c"]), 20), "pelvis"))
    C = [A3(-17.0, -6.0, 98), A3(-20.5, -8.5, 92), A3(-22.0, -7.0, 84), A3(-20.5, -1.5, 77.5), A3(-19.5, 5.0, 75.5)]
    o.append(tag(tailler(net(tube(spline(np.array(C), 14), np.linspace(3.5, .9, 14), 9, M["nacre"]), 20), 2.6, .5), "pelvis"))
    S_p = spline(np.array(C), 30)
    for t, r_ in ((0, 3.9), (.14, 3.6), (.55, 2.7), (.96, 1.4)):
        i = int(t * 28)
        d = unit(S_p[i + 1] - S_p[i])
        o.append(tag(net(tube([S_p[i] - d * .9, S_p[i] + d * .9], [r_, r_], 9, M["fer_c"]), 22), "pelvis"))
    # Epaules de loup noir ; planche rouge d'un vaincu en guise de spaliere a droite
    haut = lambda p: A3(p[0], p[1] - .5, 0) + A3(0, 0, 2.0)
    o += fourrure([(-9.5, -11.5, 140.5), (-14.0, -8.5, 146.0), (-14.5, 0, 150.0), (-10.0, 8.5, 151.5), (0, 11.5, 152.0), (10.0, 8.5, 151.5), (14.5, 0, 150.0), (14.0, -8.5, 146.0), (9.5, -11.5, 140.5)], haut, 8.4, 4, 26, 2.2, tuple(LOUP), tuple(LOUPC), seed=3, base=3.3)
    for s, t in ((1, "pad_l"), (-1, "pad_r")):
        o += fourrure([(s * 17.5, -9.0, 141.5), (s * 22.5, -5.0, 143.5), (s * 24.0, 1.5, 144.0), (s * 21.5, 8.0, 143.5), (s * 16.0, 11.0, 143.0)], lambda p: A3(p[0] * 1.2, p[1] * .6, 0), 11.5 if s > 0 else 9.0, 4, 13, 2.35, tuple(LOUP), tuple(LOUPC), seed=5 + s, t=t, base=3.9)
    b = lambda e1, e2, c: (unit(A3(*e1)), unit(A3(*e2)), A3(*c))

    def monte(L, vx, vz, c, t, w=0.0):
        """Pose un trophee : x -> vx, z -> vz, la face vers l'exterieur."""
        x = unit(A3(*vx))
        z = unit(A3(*vz) - x * (A3(*vz) @ x))
        n = np.cross(x, z)
        for q in L:
            P = getV(q)
            setV(q, A3(*c) + np.outer(P[:, 0], x) + np.outer(P[:, 1], n) * -1 * -1 + np.outer(P[:, 2], z))
            if np.linalg.det(np.stack([x, n, z])) < 0:
                q.data.flip_normals()
            tag(q, t, w) if w else tag(q, t)
        return L
    # face du trophee = -Y local ; y local -> n, donc n doit pointer vers le corps
    o += monte(trophee(14.5, 0, -2.5, "pl_rouge", [-14, -8.6, -3.0, 2.6, 8.2, 14], 4), (0, -1, 0), (-.70, 0, -.71), (-23.5, 1.0, 152.5), "pad_r")
    o += monte(trophee(14.0, 8, -1.0, "pl_ocre", [-13.5, -8, -2.4, 3.2, 8.6, 13.5], 7), (-1, .30, 0), (.10, .22, -1), (10.5, 17.2, 98.0), "skirt", ond)
    o += monte(trophee(12.5, -12, 1.0, "pl_rouge", [-12, -6.6, -1.2, 4.2, 9.4, 12], 9), (-1, -.25, 0), (-.08, .25, -1), (-9.0, 18.0, 96.5), "skirt", ond)
    # Bras : a droite canon de cuir et trois lames, a gauche bandes et courroies du bouclier
    a, b, c = k.a, k.b, k.c
    TH_ = np.linspace(-PI, PI, 36, endpoint=False)[None]
    k.membre(coque(enroule(k.vb, k.A, c, b, TH_, np.linspace(.84, .08, 9)[:, None] + .02 * np.cos(TH_), .5, 18, 1.0, True), "cuirh", "fer_c", tuple((b + c) / 2), .6, .6, .2, .14, -.2, 36, 9, True, (1, 1, 0, 0), True, angle=26), "lowerarm_l", "r")
    n0 = len(o)
    lames_bras(k, "fer_h", "fer_c", .16, .82, 3, 1.4, 1.30, (.62, .62, .48), 2.2, .6, fil=(.5, .3))
    for i in (4, 2, 0):
        bpy.data.objects.remove(o.pop(n0 + i))                                     # a gauche, le bouclier suffit
    o.append(chairm_(k, AVANT, lambda p: p[:, 0] > 0, TEINT, "auto", .6, nom="avant"))
    for q in bandage(k.vb, k.A, c, b, .04, .94, 8, 1.9, "bande", .5, 4):
        k.membre(q, "lowerarm_l", "l")
    for t0 in (.22, .62):
        k.membre(coque(enroule(k.vb, k.A, c, b, TH_, t0 + .055 * np.linspace(1, -1, 4)[:, None], 1.5, 18, 1.0, True), "cuirn", "fer_c", tuple((b + c) / 2), .6, .35, .16, .12, -.4, 34, 3, True, (1, 1, 0, 0), angle=26), "lowerarm_l", "l")
    for q in bandage(k.vb, k.A, c, c + (c - b) * .28, -.05, .75, 3, 1.6, "bande", .4, 6):
        k.membre(q, "hand_l", "r")
    # Jambes : laine, bandes croisees, bottes basses bordees de loup, genouilleres
    k.membre(fourreau(k.g + (0, 0, -8), k.h + (.4, 0, 0), (0, 1), ([0, .10, .30, .62, 1], [7.0, 7.8, 8.8, 10.2, 10.6]), "laineg", None, 5, .7, 28, 52, fronce=((.12, .10, 40, 1.0), (.80, .12, 34, .8)), seed=3, nv=24))
    F = chausse(k, "cuirh", "sombre", 40, 0, 1.08)
    vj = k.vj
    for q in bandage(vj, F, k.p, k.g, .38, .86, 6, 1.6, "bande", .5, 4):
        k.membre(q, "calf_l")
    for i in range(3):                                                             # laniere de guede qui croise les bandes
        t = np.linspace(-PI, PI, 24, endpoint=False)[None]
        G = enroule(vj, F, k.p, k.g, t, .46 + .13 * i + .05 * np.sin(t) * (-1) ** i + .017 * np.linspace(1, -1, 3)[:, None], 1.2, 16, .5, True)
        k.membre(coque(G, "guede", None, tuple((k.p + k.g) / 2), .35, .3, .1, .1, -.2, 24, 2, True, (0, 0, 0, 0), angle=26), "calf_l")
    k.membre(tailler(plaque(vj, F, .1, 1.3, np.maximum(vj.Z - 2.3, .02 - vj.Z), "sombre", 1400, .3), 3.0, .6), "foot_l")
    k.membre(tailler(plaque(vj, F, .2, 1.1, np.maximum(vj.Y + 12.0 + .3 * vj.Z, 1.6 - vj.Z), "fer_h", 1100, .3), 3.0, .8), "foot_l")
    for q in cabochon(tuple(k.g + (.4, -7.6, 1.0)), 5.0, 6.0, "fer_h", "fer_c", (0, -1, .10), 2.6, 12, 1.0) + cabochon(tuple(k.g + (.4, -10.2, 1.2)), 1.5, 1.5, "guede_l", "fer_c", (0, -1, .1), .7, 10, .5):
        k.membre(net(q, 22), "calf_l")
    for s in (1, -1):
        an = np.linspace(0, TAU, 13)
        c0 = k.p + (k.g - k.p) * .36
        o += fourrure(np.stack([s * (c0[0] + np.cos(an) * 5.6), c0[1] + np.sin(an) * 5.8, c0[2] + 0 * an], 1), lambda p, s=s: p - A3(s * c0[0], c0[1], p[2]), 6.2, 3, 11, 2.0, tuple(LOUP), tuple(LOUPC), seed=11 + s, t="calf_l" if s > 0 else "calf_r", base=1.9)
    o += [to_hand(q, -1) for q in epee_courte()]
    o += pose_bouclier(bouclier_fendu(), k)
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
