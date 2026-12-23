"""Ysra, la Peau-de-Lune (forme humaine) : chasseuse des Canopees d'Ilune, javelot de bois blanc (voir CHAMPIONS.md, fiche 13).

Lancer : pool.ps1 'h_ysra:croquis13' | 'h_ysra:champion13' | 'h_ysra:arme13'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot10 import *

brancher(sys.modules[__name__])

SQUELETTE = "Quinn"
TEINT = (.330, .180, .112)
NEIGE, OMBRE_N = A3(.780, .800, .860), A3(.330, .360, .470)
POIL, POIL_B, TACHE = A3(.300, .245, .185), A3(.740, .690, .610), A3(.060, .042, .036)
BAS = -A3(.74, .60, .32)                                                        # le bas du monde vu depuis la main
mele = lambda a, b, k: np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


# ------------------------------------------------------------------ Motifs
def motif_taches(res=512, seed=7):
    """Pelage de lynx des lunes : ocelles rompues et mouchetures ; se repete sans couture."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    g = np.random.default_rng(seed)
    A = np.zeros((res, res))
    pts = []
    for _ in range(900):
        p = g.uniform(0, 1, 2)
        r = g.uniform(.030, .062)
        if any(np.hypot(*(np.abs((p - q + .5) % 1 - .5))) < (r + s) * 1.12 for q, s in pts):
            continue
        pts.append((p, r))
    for p, r in pts:
        dx, dy = (x - p[0] + .5) % 1 - .5, (y - p[1] + .5) % 1 - .5
        a = np.arctan2(dy, dx)
        f = g.uniform(0, TAU, 3)
        d = np.hypot(dx * g.uniform(.85, 1.2), dy) / r * (1 + .16 * np.sin(a * 3 + f[0]) + .10 * np.sin(a * 5 + f[1]))
        if r > .043:                                                            # ocelle ouverte
            m = np.clip((.26 - np.abs(d - .72)) * r * res / 2.2 + .5, 0, 1) * (np.sin(a * 2 + f[2]) > -.72)
        else:
            m = np.clip((.62 - d) * r * res / 2.2 + .5, 0, 1)
        A = np.maximum(A, m)
    motif("taches", A)


def motif_ecorce(res=256, seed=3):
    """Ecorce de bouleau : tirets sombres en travers."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    g = np.random.default_rng(seed)
    A = np.zeros((res, res))
    for _ in range(26):
        p, l, e = g.uniform(0, 1, 2), g.uniform(.05, .20), g.uniform(.008, .020)
        dx, dy = (x - p[0] + .5) % 1 - .5, (y - p[1] + .5) % 1 - .5
        A = np.maximum(A, np.clip((1 - (dx / l) ** 2 - np.abs(dy / e)) * 2, 0, 1) * g.uniform(.5, 1))
    motif("ecorce", A)


# ------------------------------------------------------------------ Fourrure
def touffes(P, dehors, L=4.0, n=16, w=1.7, c=POIL, bout=POIL_B, seed=1, t="chest", rangs_=2, chute=.75, tache=.18, ferme=False, onde=None, pts=6):
    """Rangs de grosses touffes en pointe le long d'une courbe, sombres a la racine."""
    g = np.random.default_rng(seed)
    S = spline(np.asarray(P, float), 80)
    T = unit(np.gradient(S, axis=0))
    out = []
    for r in range(rangs_):
        for i in range(n):
            f = ((i + .5 * (r % 2) + g.uniform(-.25, .25)) / n) % 1 if ferme else np.clip((i + .5 * (r % 2) + g.uniform(-.25, .25)) / max(1, n - 1), 0, 1)
            k = int(f * 79)
            d = unit(np.asarray(dehors(S[k]), float))
            l = L * g.uniform(.75, 1.2) * (1 - .12 * r)
            a = T[k] * g.uniform(-.35, .35)
            q = np.linspace(0, 1, pts)[:, None]
            b = (.9 + .5 * r)
            X = S[k] + d * (np.sin(q * PI * .55) * b * 1.2 + .2) + (A3(0, 0, -1) * chute + d * (1 - chute) * 1.1 + a) * l * q ** 1.1 + (0, 0, .9 * r)
            cc = (TACHE * 1.4 if g.random() < tache else c * g.uniform(.8, 1.3))
            o = meche4(X, w * g.uniform(.8, 1.25), cc, mele(cc, bout, g.uniform(.5, .95)), pts, (.8, 1.05, .9, .55, .03), dehors=tuple(d + (0, 0, .4)), ep=.38, vrille=g.uniform(-.4, .4))
            out.append(tag(o, t, onde) if onde else tag(o, t))
    return out


def tresse(P, r, e, tours, c, bout, t="hair", n=54, fin=.45, seg=8, plat=.75, axe=None):
    """Grosse natte a trois brins."""
    P = spline(np.asarray(P, float), n)
    s = np.linspace(0, 1, n)
    T = unit(np.gradient(P, axis=0))
    u = unit(np.cross(T, (.25, 1, .1) if axe is None else axe))
    w = np.cross(T, u)
    k = np.interp(s, [0, .08, .6, 1], [.75, 1, .92, fin])
    out = []
    for d in range(3):
        a = s * tours * TAU / 2 + d * TAU / 3
        X = P + u * (np.cos(a) * r * k)[:, None] + w * (np.sin(a * 2) * r * .5 * k)[:, None]
        b = meche3(X, e, c * (.86 + .16 * d), bout, n, tuple(np.interp(np.linspace(0, 1, 7), s, k)), plat, axe=tuple(P.mean(0) - w.mean(0) * 40), seg=seg)
        out.append(tag(net(b, 40), t))
    return out


# ------------------------------------------------------------------ L'arme
def matieres_():
    matieres()
    braise_("lune", (.120, .460, 1.0), .75)
    braise_("lune2", (.420, .740, 1.0), .75)
    acier_("argent", (.480, .540, .640), rough=.24)
    mk("bouleau", (.600, .575, .540), .62, .0, lo=.45, hi=1.35, edge=1.5, scale=.08, ao=5, bump=.2, cavity=.95, genre=None)
    mk("os", (.560, .500, .390), .58, .0, lo=.40, hi=1.5, edge=1.6, scale=.09, ao=6, bump=.2, cavity=.95, genre=None)
    M["lune"].diffuse_color, M["lune2"].diffuse_color = (.35, .7, 1, 1), (.8, .95, 1, 1)


def javelot():
    """Hampe de bouleau noueux, un croissant de lune d'argent tient une longue lame claire."""
    g = np.random.default_rng(5)
    L = [poutre([(0, .4, -92), (.4, -.4, -56), (0, 0, -16), (0, 0, 16), (-.3, .4, 42), (0, 0, 66)], [.95, 1.35, 1.35, 1.4, 1.55, 1.9], [.95, 1.35, 1.35, 1.4, 1.55, 1.9], "bouleau", (1, 0, 0), 2.3, 8, 18, 18)]
    poignee(L, -14, 15, 1.5, "cuirb" if "cuirb" in M else "cuir", "argent")
    bagues(L, [(-88, 1.2, 1.8), (-52, .9, 2.1), (-16.5, 1.2, 2.3), (17.5, 1.2, 2.3), (44, 1.1, 2.4)], "argent")
    for z, a in ((-34, .4), (30, 2.4), (-66, 3.6)):                              # noeuds du bois
        L.append(net(pointe([(math.cos(a) * .6, math.sin(a) * .6, z - 2), (math.cos(a) * 2.0, math.sin(a) * 2.0, z), (math.cos(a) * 3.3, math.sin(a) * 3.3, z + 2.6)], 1.2, .25, "bouleau", 6, 6), 18))
    # Croissant : cornes vers le haut
    R, zc = 18.5, 88.0
    a = np.radians(np.linspace(152, 388, 11))
    C = [(0, math.cos(t) * R, zc + math.sin(t) * R) for t in a]
    L += tranche(C, [(0, 0), (.5, 4.6), (1, 0)], [(0, 0), (.5, 6.2), (1, 0)], [(0, .15), (.5, 2.1), (1, .15)],
                 [(-1, .05, "tranchant"), (-.60, .72, "argent"), (-.40, .92, "lune"), (-.22, .95, "argent"), (-.02, 1.1, "corps"), (.40, .92, "argent"), (.58, .75, "tranchant"), (1, .05, None)], 58, angle=18)
    W = [(0, 1.7), (.12, 2.9), (.22, 2.3), (.46, 5.4), (.72, 3.7), (1, 0)]
    L += tranche([(0, 0, 66), (0, 0, 134)], W, W, [(0, 2.0), (.45, 1.9), (1, .12)], [(-1, .05, "tranchant"), (-.58, .70, "argent"), (-.40, .92, "corps"), (-.24, 1.0, "lune"), (0, 1.35, "lune2"), (.24, 1.0, "corps"), (.40, .92, "argent"), (.58, .70, "tranchant"), (1, .05, None)], 44, angle=18)
    for s in (1, -1):
        L += [net(q, 22) for q in cabochon((s * 1.7, 0, 73.0), 2.7, 2.7, "lune2", "argent", (s, 0, 0), 1.3, 11, .7)]
        for y, z, r in ((9.5, 74.6, .95), (-9.5, 74.6, .95), (15.2, 81.5, .75), (-15.2, 81.5, .75)):              # phases de la lune
            L.append(net(H.blob((s * 1.9, y, z), (.6, r, r), "lune2", sub=2), 24))
        L += tranche([(0, s * .8, 50), (0, s * 5.2, 58), (0, s * 9.5, 69)], [(0, 1.3), (1, .3)], [(0, 1.3), (1, .3)], [(0, 1.2), (1, .4)], [(-1, .2, "bouleau"), (0, 1, "bouleau"), (1, .2, None)], 12, angle=16)      # racines qui portent le croissant
        for z in (22, 25.5, 29, 32.5, 36):                                        # entailles qui luisent
            L.append(net(pointe([(s * 1.35, -1.3, z - .9), (s * 1.62, 0, z + .5), (s * 1.35, 1.3, z - .9)], .28, .05, "lune", 6, 4), 20))
    L += touffes([(math.cos(q) * 1.6, math.sin(q) * 1.6, 60) for q in np.linspace(0, TAU, 9)], lambda p: (p[0], p[1], 0), 6.2, 10, 1.5, seed=6, t="hand_r", chute=.86, ferme=True, tache=.1)
    for i, (l, w) in enumerate(((17, 1.9), (13.5, 1.7), (20, 1.9))):              # plumes de chouette
        d = unit(BAS + g.normal(0, .16, 3))
        q = np.linspace(0, 1, 8)
        k = unit(np.cross(d, (.2, .4, 1)))
        X = A3(0, 0, 46 - i * 1.5) + np.outer(1 + q * l, d) + np.outer(np.sin(q * 2.4) * (1.6 - i), k)
        L.append(tag(meche4(X, w, NEIGE * .85, (.075, .105, .190), 8, (.25, .9, 1.1, 1.05, .8, .05), dehors=tuple(np.cross(d, k)), ep=.14), "hand_r"))
        L.append(net(H.blob(tuple(X[0] + d * .4), (.75, .75, .75), "lune", sub=1), 20))
    L += tranche([(0, 0, -90), (0, 0, -98), (0, 0, -113)], [(0, 1.4), (.3, 2.6), (1, 0)], [(0, 1.4), (.3, 2.6), (1, 0)], [(0, 1.3), (1, .1)], [(-1, .05, "argent"), (0, 1.1, "argent"), (1, .05, None)], 14, angle=14)
    a = np.radians(np.linspace(-20, 200, 7))
    L += tranche([(0, math.cos(t) * 5.6, -91 + math.sin(t) * -5.6) for t in a], [(0, 0), (.5, 1.7), (1, 0)], [(0, 0), (.5, 1.7), (1, 0)], [(0, .1), (.5, 1.0), (1, .1)], [(-1, .05, "tranchant"), (0, 1, "argent"), (1, .05, None)], 22, angle=16)
    return L


arme_seule = javelot


# ------------------------------------------------------------------ Le crane de lynx
def crane_lynx(c, r, s=1.0):
    """Crane de lynx, regard vers -Y : arcades, pommettes, crocs, oreilles sechees a pinceaux noirs."""
    v = Vol((-10, -16, -8), (10, 12, 10), .34)
    v.add(ell((0, 2.4, 1.6), (6.4, 7.2, 5.6)), .1)
    v.add(ell((0, -7.0, -1.2), (3.7, 5.4, 3.3)), 2.0)
    for x in (1, -1):
        v.add(limb([(x * 3.2, -8.0, -2.2), (x * 6.6, -4.6, -2.0), (x * 7.7, -.6, -1.4), (x * 6.2, 3.6, -1.0)], [1.4, 1.35, 1.15, .9], 18), .7)
        v.add(limb([(x * 1.5, -8.2, 2.0), (x * 4.4, -6.2, 3.2), (x * 6.6, -3.2, 2.5)], [1.2, 1.35, .8], 12), .9)
        v.add(limb([(x * 1.9, -9.8, -3.0), (x * 2.0, -11.0, -3.4)], [1.5, 1.3], 6), .8)
    v.add(limb([(0, -4, 6.0), (0, 4, 7.2), (0, 9.0, 4.4)], [.6, 1.0, .7], 12), 1.0)
    for x in (1, -1):
        v.sub(ell((x * 3.7, -7.6, .4), (2.35, 3.2, 2.05), rot(0, x * -18, 0)), .5)
        v.sub(ell((x * 7.6, 1.6, 1.0), (1.8, 4.0, 2.8)), .8)
        v.sub(limb([(x * .8, -13.0, -.2), (x * 1.1, -10.5, .4)], [.95, .8], 6), .3)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    D = (v.D + .16 * fbm(P * .35, 3, 4).reshape(v.n) + .55 * np.clip(fbm(P * .16, 3, 9, ridged=True).reshape(v.n) - .80, 0, 1)).astype(np.float32)
    L = [net(v.mesh(D, M["os"], 5200), 26)]
    for x in (1, -1):
        L.append(net(pointe([(x * 2.1, -11.2, -3.2), (x * 2.35, -12.0, -5.8), (x * 2.1, -11.2, -8.6)], 1.05, .05, "os", 8, 7), 26))
        for y, l in ((-8.6, 1.9), (-7.0, 2.4), (-5.4, 1.9)):
            L.append(net(pointe([(x * 3.0, y, -3.4), (x * 3.2, y - .1, -3.6 - l)], .8, .06, "os", 4, 5), 20))
        for q in (-.55, .55):
            L.append(net(pointe([(x * .6 + q * .6, -12.3, -3.6), (x * .6 + q * .6, -12.6, -5.0)], .42, .08, "os", 3, 5), 20))
        L.append(net(H.blob((x * 3.6, -6.6, .4), (1.05, .8, 1.05), "lune", sub=2), 24))
        for i, (l, w, cc) in enumerate(((8.6, 3.2, POIL), (7.2, 2.0, POIL_B * .8))):      # oreille, puis son pinceau
            p = A3(x * (4.6 + .2 * i), 2.0 - .5 * i, 5.0)
            L.append(meche4([p, p + (x * 1.4, .2, l * .42), p + (x * 2.6, .4, l)], w, cc * (.8 if i == 0 else 1), mele(cc, TACHE, .8), 6, (1, 1.05, .8, .45, .06), dehors=(x * .4, -1 if i else 1, .1), ep=.40))
        p = A3(x * 7.1, 2.4, 13.0)
        for q in (-.35, .1, .5):
            L.append(meche4([p, p + (x * .7 + q, .2, 2.6), p + (x * .9 + q * 2.4, .5, 5.8)], .75, TACHE, TACHE * .8, 5, (.9, 1, .6, .04), dehors=(0, -1, 0), ep=.5))
    L.append(net(tube(spline([(-5.6, -5.0, 5.0), (0, -6.4, 5.2), (5.6, -5.0, 5.0)], 12), .42, 5, M["cuirb"]), 24))
    L += [net(q, 22) for q in cabochon((0, -6.6, 5.0), 1.3, 1.3, "lune2", "argent", (0, -1, .6), .7, 9, .4)]
    for q in L:
        place(q, tuple(c), r, s)
    return tags(L, "pad_l")


# ------------------------------------------------------------------ Le champion
def manteline(u, w):
    """Peau de lynx jetee sur l'epaule gauche et le dos."""
    th = .20 + 3.42 * u
    K = [0, .2, .42, .64, .84, 1]
    s = np.abs(np.sin(th)) ** 1.7
    dos = .5 - .5 * np.cos(th)
    rx = np.interp(w, K, [7.8, 12.6, 18.2, 25.0, 31.0, 35.0])
    ry = np.interp(w, K, [8.2, 10.6, 12.6, 14.6, 15.9, 16.8]) + .8 * dos * np.clip(w * 2, 0, 1) + 1.7 * (1 - dos) * np.exp(-((w - .62) / .30) ** 2)
    z = np.interp(w, K, [152.6, 148.4, 142.5, 135.0, 127.5, 120.0]) * (1 - s) + np.interp(w, K, [154.0, 151.8, 150.0, 145.0, 137.0, 127.0]) * s
    q = pli(th * 5 + .6) * (.12 + .75 * np.clip(w, 0, 1) ** 1.3)
    return np.sin(th) * (rx + q), 1.0 - np.cos(th) * (ry + q), z


def coiffure(v):
    T = [tag(tailler(crane_cheveux(v, NEIGE * .62, 7.4, 1.4, -7.6, .9, .0, 7.0, gonfle=.8), 2.2, .85), "head")]
    cap = v.nu - 1.0
    for i, x in enumerate((-.62, -.30, .02, .34, .66)):                          # nattes plaquees du front a la nuque
        dirs = [(x * .95, -.98, .62), (x * 1.08, -.60, 1.0), (x * 1.12, .05, 1.15), (x * 1.0, .62, .85), (x * .75, .98, .30)]
        P = sur_crane(v, cap, dirs, 1.0, 1.0, n=20)
        T += tresse(P, .82, .95, 9, NEIGE * .70, NEIGE, "head", 26, 1.0, 6, .8)
    for s in (1, -1):                                                           # tempes tirees vers l'arriere
        for i in range(3):
            X = sur_crane(v, cap, [(s * .92, -.72 + .1 * i, .42 - .30 * i), (s * 1.05, -.05, .42 - .22 * i), (s * .80, .62, .30 - .12 * i), (s * .35, .98, .10)], .2, 1.0, n=9)
            T.append(tag(meche4(X, 1.7, OMBRE_N * 1.3, NEIGE * .9, 9, (.4, 1, 1, .9, .3)), "head"))
    nq = E0 + A3(0, 12.0, .5)
    # Trois grosses nattes : une devant l'epaule droite, deux dans le dos
    B_ = [([nq + (-2, 0, 0), nq + (-7.0, -2.0, -7), nq + (-10.4, -9.0, -14.5), (-10.8, -13.6, 144), (-10.6, -16.8, 131), (-10.4, -16.6, 116), (-10.8, -16.6, 103)], 2.1, 2.5, 13),
          ([nq + (-1, .5, 0), nq + (-3.5, 3.0, -8), (-6.5, 16.5, 143), (-9.5, 18.5, 122), (-11.5, 20.5, 98), (-12.5, 23, 78)], 2.2, 2.6, 15),
          ([nq + (1, .5, 1), nq + (2.5, 4.4, -8), (4.5, 18.6, 143), (6.0, 21.0, 122), (6.5, 23.5, 101), (8.5, 26, 86)], 2.2, 2.6, 13)]
    for X, r, e, tr in B_:
        T += tresse(X, r, e, tr, NEIGE * .72, NEIGE, "hair", 50, .55, 8)
        P = spline(np.asarray(X, float), 60)
        for f, m_ in ((.30, "argent"), (.62, "argent"), (.97, "cuirb")):         # bagues d'argent, lien de cuir
            i = int(f * 59)
            d = unit(P[min(i + 1, 59)] - P[i - 1])
            k = r * 1.9 * (1 if f < .5 else .92 if f < .9 else .62)
            T.append(tag(net(tube([P[i] - d * 1.3, P[i] - d * .9, P[i] + d * .9, P[i] + d * 1.3], [k * .9, k, k, k * .9], 10, M[m_]), 22), "hair"))
        d = unit(P[-1] - P[-4])
        for i in range(5):                                                      # pinceau du bout
            a = i * TAU / 5
            q = A3(math.cos(a), math.sin(a), 0) * .7
            T.append(tag(meche4([P[-1] + q * .6, P[-1] + q * 2.0 + d * 3.0, P[-1] + q * 1.2 + d * 7.5], 1.5, NEIGE * .85, NEIGE, 6, (.7, 1, .8, .03), dehors=tuple(q), ep=.6), "hair"))
    r_ = np.random.default_rng(8)
    for s, x0, x1, l, w in ((1, 4.6, 8.2, 9.5, .9), (-1, 5.0, 8.4, 12.5, .95), (1, 5.6, 8.9, 5.5, .65), (-1, 3.6, 7.4, 5.0, .6)):         # meches echappees
        X = [E0 + (s * x0, -6.4, 7.0), E0 + (s * x1, -5.8, 3.4), E0 + (s * (x1 + .6), -5.4, -l * .4), E0 + (s * (x1 - .6), -6.4, -l)]
        T.append(tag(meche4(X, w, NEIGE * .8, NEIGE, 10, (.4, 1, 1, .7, .03), vrille=s * .4), "head"))
    # Diademe : fil d'argent et croissant au front
    P = sur_crane(v, cap, [(-1.0, -.35, .52), (-.62, -.92, .60), (0, -1.05, .66), (.62, -.92, .60), (1.0, -.35, .52)], 1.5, 1.5, n=26)
    T.append(tag(net(tube(P, .36, 5, M["argent"]), 24), "head"))
    p = P[13] + A3(0, -.6, .3)
    a = np.radians(np.linspace(150, 390, 9))
    T += tags(tranche([p + (math.cos(t) * 1.9, -.1, 1.2 + math.sin(t) * 1.9) for t in a], [(0, 0), (.5, .75), (1, 0)], [(0, 0), (.5, .65), (1, 0)], [(0, .1), (.5, .55), (1, .1)], [(-1, .1, "argent"), (0, 1, "argent"), (1, .1, None)], 20, nrm=(0, 1, .15), angle=16), "head")
    T.append(tag(net(H.blob(tuple(p + (0, -.2, 1.5)), (.85, .6, .85), "lune2", sub=2), 24), "head"))
    return T


def champion13():
    reset()
    rig("Quinn")
    motif_taches()
    motif_ecorce()
    mats3(cuirb=CUIR_((.120, .058, .034)), cuirn=CUIR_((.072, .046, .052)), daim=CUIR_((.255, .150, .085)), fourr=S_((.420, .365, .290)), hide=S_((.066, .078, .118)), bande=S_((.440, .400, .330)), peinture=((.170, .450, .850), dict(rough=.5, emis=.16, edge=.9, cavity=.5, ao=4, lo=.7, hi=1.35)), laine=S_((.055, .115, .260)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("fourr", "taches", 24.0, tuple(TACHE), None, .0, .95)
    brode("bouleau", "ecorce", 11.0, (.090, .080, .085), None, .0, .8)
    brode("laine", "vagues", 7.0, (.420, .600, .820), (52.0, 66.0), .1, .9, 4.0)
    M["crin"].diffuse_color = (.75, .78, .85, 1)
    M["peinture"].diffuse_color = (.45, .75, 1, 1)
    bd.PLANS.clear()
    bd.PLANS.update(cuirb=5.0, daim=5.5, hide=6.0, fourr=6.5, cuirn=5.0)
    o = []
    k = Chair(o, "femme", {"chest": .97, "neck": .98, "spine": .96, "upper": 1.04, "fore": 1.04, "mi": 1.0, "thigh": 1.02, "shin": 1.0})
    BL = (.250, .560, .920)
    v, T = tete4(k, TEINT, dict(menton=(0, .25, .95), menton2=(-.85, .25, .95), angle=(-.95, .05, .90), arcade=(0, .60, .30), racine=(0, .20, 0), nez=(0, .45, .55), base_nez=(0, .25, .45), aile=(-.05, .10, .30), pommette=(.30, -.45, .35), joue=(-.10, .05, .15), bouche=(-.05, -.05, .55), levre=(0, -.55, .45), coin_ext=(.25, 0, .42)), 14500, 1.03, pointu=14, oreilles=(.95, .42, .10),
                 iris=(.300, .640, .920), sourcil=(.300, .310, .360), levres=(.300, .115, .095), fard=(.090, .110, .190), cils=True, fronce=.26, epais=.80, brillant=0, regard=(.03, 0),
                 marques=[([(-1.55, 6.6), (-1.05, 5.35), (0, 4.75), (1.05, 5.35), (1.55, 6.6)], [.03, .24, .36, .24, .03], BL, .95, False, .16), ([(1.8, -2.5), (3.6, -3.15), (5.3, -2.6), (6.7, -1.1)], [.04, .26, .22, .03], BL, .92, True, .12),
                          ([(2.7, -4.2), (4.2, -4.4), (5.6, -3.6)], [.03, .16, .03], BL, .90, True, .10), ([(0, -9.1), (0, -10.8)], [.22, .10], BL, .9, False, .10), ([(0, 3.4), (0, 1.2)], [.10, .03], BL, .8, False, .08)])
    T += coiffure(v)
    log("tete")
    tv, D = k.vt, k.T
    o.append(chair_(k, TRONC, lambda p: (p[:, 2] > 132) & (p[:, 2] < 151), TEINT, "gorge", .7))
    # Corsage de cuir lace, haut de fourrure
    corsage(k, D, lambda a: 139.5 - 2.0 * np.exp(-(a / .40) ** 2) + 3.0 * sstep(1.2, 1.9, np.abs(a)), lambda a: 99.0 + 0 * a, "cuirn", "argent", .9, .9, 0, .1, (.55, .28), .45, lisse=.9)
    for s in (1, -1):                                                            # baleines de cuir roux, cousues sur le corsage sombre
        for x0, x1 in ((6.2, 5.6), (10.6, 10.0)):
            P = tv.onto(D, [(s * (x0 + (x1 - x0) * t), 0, 101.5 + 34.5 * t) for t in np.linspace(0, 1, 9)], (0, -1, 0), 1.75)
            o.append(ruban([tuple(q) for q in P], 1.9, "cuirb", "argent", (1, 0, 0), "auto", 0, .5, .16, 26, dehors=(0, 0, 118)))
    X = [(-15, .5, 139.0), *tv.onto(D, [(-10.5, 0, 140.0), (-5.0, 0, 139.0), (0, 0, 137.6), (5.0, 0, 139.0), (10.5, 0, 140.0)], (0, -1, 0), 1.6), (15, .5, 139.0)]
    o += touffes(X, lambda p: (p[0] * .3, -1, 0), 4.2, 20, 1.7, seed=4, t="chest", chute=.85, rangs_=2)
    for i, z in enumerate((104, 109, 114, 119, 124)):                           # lacage croise
        for s in (1, -1):
            P = tv.onto(D, [(s * 2.3, 0, z), (0, 0, z + 2.3), (-s * 2.3, 0, z + 4.6)], (0, -1, 0), 1.5 + .2 * (s > 0))
            o.append(tag(net(tube(P, .32, 5, M["bande"]), 22), "auto"))
        for s in (1, -1):
            p = tv.onto(D, [(s * 2.5, 0, z)], (0, -1, 0), 1.5)[0]
            o.append(tag(net(H.blob(tuple(p), (.55, .4, .55), "argent", sub=1), 20), "auto"))
    o.append(bague(tv, D, 121.5, 1.0, .5, .6, "cuirn", "argent", 1.3, .6, t="chest", bord=.3))
    # Collier de griffes et pectoral de lune
    X = np.concatenate([[(-6.6, 3.0, 151)], tv.onto(D, [(-6.8, 0, 144), (-4.2, 0, 138.5), (0, 0, 135.0), (4.2, 0, 138.5), (6.8, 0, 144)], (0, -1, 0), 2.6), [(6.6, 3.0, 151)]])
    X = spline(X, 44)
    o.append(tag(net(tube(X, .34, 5, M["cuirn"]), 24), "chest"))
    for i in (9, 12, 15, 18, 26, 29, 32, 35):
        p = X[i]
        q = unit(A3(X[i][0] * .05, -.25, -1))
        o.append(tag(net(pointe([p, p + q * 1.7 + (0, -.4, 0), p + q * 4.0 + (0, .1, 0)], .72, .04, "os", 7, 6), 24), "chest"))
        o.append(tag(net(H.blob(tuple(p), (.62, .62, .62), "argent", sub=1), 20), "chest"))
    p = X[22] + (0, -.9, -2.6)
    a = np.radians(np.linspace(150, 390, 11))
    o += tags(tranche([p + (math.cos(t) * 3.3, 0, math.sin(t) * 3.3) for t in a], [(0, 0), (.5, 1.2), (1, 0)], [(0, 0), (.5, 1.1), (1, 0)], [(0, .1), (.5, .7), (1, .1)], [(-1, .1, "argent"), (-.3, .9, "argent"), (.3, .9, "argent"), (1, .1, None)], 26, nrm=(0, 1, 0), angle=16), "chest")
    o += tags([net(q, 22) for q in cabochon(tuple(p + (0, -.2, .3)), 1.5, 1.5, "lune2", "argent", (0, -1, 0), .9, 10, .35)], "chest")
    # Peau de lynx sur l'epaule gauche et le dos, crane en epauliere
    dm = dechire(20, 5, (0, 5.0), 3)

    def fm(u, w):
        x, y, z = manteline(u, w)
        return x, y, z + dm(u) * np.clip(w, 0, 1) ** 6
    o.append(tag(coque(grille(fm, 18, 52), "fourr", None, (0, 1, 118), .9, .5, .2, .2, 0, 44, 15, False, (0, 0, 0, 0), True, doublure="cuirn", angle=26), "poncho"))
    f_ = lambda u, w: np.array([float(q) for q in fm(np.array(u), np.array(w))])
    o += touffes([f_(u, .985) for u in np.linspace(.02, .98, 24)], lambda p: (p[0], p[1] * 1.6, 0), 5.4, 34, 2.0, seed=11, t="poncho", rangs_=2, chute=.84)
    o += touffes([f_(u, .05) + (0, 0, .6) for u in np.linspace(.0, 1, 24)], lambda p: (p[0], p[1] * 1.2, .2), 4.6, 20, 1.9, seed=12, t="chest", rangs_=2, chute=.45)

    o += touffes([f_(.012, w) for w in np.linspace(.10, .97, 20)], lambda p: (-1, -.35, 0), 4.6, 13, 1.9, seed=27, t="poncho", rangs_=2, chute=.70)
    P = [f_(.03, .20) + (0, -1.0, 0), (-1.0, -12.6, 139.5), (-6.5, -11.6, 143.5), (-10.5, -6.0, 149.0), (-10.0, 3.0, 150.0), (-4.0, 11.5, 144.0), (2.0, 14.0, 138.0)]      # la courroie qui tient la peau
    o.append(ruban(P, 1.3, "cuirn", "argent", (.3, 0, 1), "auto", 0, .55, .3, 34, dehors=(0, 0, 128)))
    o += tags([net(q, 22) for q in cabochon(tuple(f_(.03, .20) + (0, -1.9, 0)), 2.1, 2.1, "lune", "argent", (0, -1, .1), .9, 10, .6)], "chest")

    def peau_(u, w):                                                              # la depouille descend dans le dos, pattes comprises
        W = np.interp(w, [0, .18, .42, .62, .80, .92, 1], [15.5, 16.5, 12.0, 12.5, 16.5, 15.0, 9.0])
        x2 = u * 2 - 1
        z = 146 - 84 * w + 12 * (1 - np.abs(x2) ** 1.5) * np.clip((w - .78) / .22, 0, 1) ** 1.5
        return 1.5 + x2 * W, 13.8 + 1.8 * np.sin(np.clip(w * 3, 0, 1) * PI / 2) + 11.0 * w ** 1.3 - 3.0 * x2 ** 2 + 1.0 * pli(x2 * 5 + 1.2 + w * 2) * np.clip(w * 2, .1, 1), z
    onde = lambda P: .62 * np.clip((146 - np.atleast_2d(P)[:, 2]) / 84, 0, 1) ** 1.4
    o.append(pan(peau_, "fourr", None, 30, 25, .9, .5, (0, -40, 110), "cape", onde, (0, 0, 0, 0), "cuirn", None, 18, 24))
    f2 = lambda u, w: np.array([float(q) for q in peau_(np.array(u), np.array(w))])
    for s, u_ in ((-1, .015), (1, .985)):
        o += touffes([f2(u_, w) for w in np.linspace(.12, .97, 22)], lambda p, s=s: (s, .3, 0), 4.6, 17, 1.8, seed=14 + s, t="cape", rangs_=1, chute=.72, onde=onde)
    o += touffes([f2(u, .985) for u in np.linspace(.03, .97, 22)], lambda p: (0, .6, -.2), 6.0, 18, 2.0, seed=17, t="cape", rangs_=2, chute=.9, onde=onde)
    o += crane_lynx((22.5, -1.5, 153.0), (14, 16, 24), 1.18)
    for i, l in enumerate((7.5, 10.5, 6.5)):                                     # osselets et plume sous le crane
        p = A3(28.5 - 2.6 * i, -10.6 - .6 * i, 145.5)
        o.append(tag(net(tube([p, p + (.3, -.4, -l)], .22, 4, M["cuirn"]), 22), "pad_l"))
        o.append(tag(net(H.blob(tuple(p + (.3, -.4, -l)), (.9, .9, 1.4), ("os", "lune", "argent")[i], sub=2), 24), "pad_l"))
    # Bras : peintures de lune a droite, long gant de cuir a gauche
    o.append(chair_(k, BRAS, None, TEINT, "bras", .55))
    o.append(chair_(k, AVANT, lambda p: p[:, 0] < 0, TEINT, "avant", .6))
    o.append(main_(k, -1, "chair", TEINT))
    o.append(main_(k, 1, "chair", TEINT, 0, .8, lambda p: np.linalg.norm(p - k.c, axis=1) > 8.6))
    q = main_(k, 1, "cuirn", None, .24, .4, lambda p: np.linalg.norm(p - k.c, axis=1) < 11.0)
    o.append(q)
    for t0, t1, n, l in ((.40, .52, 2, .75), (.60, .66, 1, 1.3), (.74, .80, 1, .6)):
        for q in bandage(k.vb, k.A, k.a, k.b, t0, t1, n, l, "peinture", .05, 3, ep=.10):
            k.membre(q, "upperarm_l", "r")
    for t0, t1, n, l in ((.10, .30, 3, .6), (.62, .70, 1, 1.2)):
        for q in bandage(k.vb, k.A, k.b, k.c, t0, t1, n, l, "peinture", .05, 5, ep=.10):
            k.membre(q, "lowerarm_l", "r")
    k.membre(fourreau(k.c, k.b, (.02, .34), ([.02, .16, .34], [4.0, 4.5, 5.3]), "cuirb", "argent", 0, 0, 12, 34, .6, .4, (1, 1), dos=True, seed=4, nv=8), "lowerarm_l", "r")
    for t in (.10, .24):
        r_ = 4.9 if t < .2 else 5.4
        k.membre(fourreau(k.c, k.b, (t - .022, t + .022), ([0, 1], [r_, r_]), "cuirn", None, 0, 0, 3, 28, .4, .2, (0, 0), nv=3), "lowerarm_l", "r")
    for q in bandage(k.vb, k.A, k.a, k.b, .40, .92, 5, 1.7, "bande", .4, 3):
        k.membre(q, "upperarm_l", "l")
    k.membre(fourreau(k.c, k.b, (-.02, .92), ([-.02, .12, .45, .75, .92], [4.1, 4.4, 5.6, 6.1, 6.0]), "cuirb", "argent", 3, .3, 22, 40, .7, .4, (1, 1), dos=True, fronce=((.80, .08, 40, .5),), seed=8, nv=16), "lowerarm_l", "l")
    d_, fr_, l_ = repere(k.c, k.b)
    for i in range(3):                                                          # trois griffes d'os sur l'avant-bras gauche
        t = .22 + .17 * i
        p = k.c + (k.b - k.c) * t + unit(A3(.62, .62, .48)) * (4.9 + 1.0 * i * .6)
        k.membre(net(pointe([p, p + A3(.55, .55, .45) * 2.4 + unit(k.b - k.c) * 1.0, p + A3(.55, .55, .45) * 4.2 + unit(k.b - k.c) * 5.4], 1.35, .05, "os", 9, 7), 24), "lowerarm_l", "l")
    a = np.linspace(0, TAU, 14)
    P0 = k.c + (k.b - k.c) * .90
    for q in touffes([P0 + (fr_ * math.cos(b) + l_ * math.sin(b)) * 5.6 for b in a], lambda p: p - P0, 4.0, 13, 1.6, seed=21, t="lowerarm_l", chute=.5, ferme=True):
        o.append(q)
    # Ceintures, boucle de lune, collets enroules, sacoche
    o.append(bague(tv, D, 101.0, 2.6, .8, .9, "cuirn", "argent", 1.7, .8, t="pelvis", bord=.4))
    o.append(bague(tv, D, 95.5, 1.8, 4.2, 1.0, "daim", "argent", 2.8, .8, t="pelvis", bord=.32))
    p = tv.onto(D, [(0, 0, 100.6)], (0, -1, 0), 3.0)[0]
    a = np.radians(np.linspace(140, 400, 13))
    o += tags(tranche([p + (math.cos(t) * 3.6, 0, math.sin(t) * 3.6) for t in a], [(0, 0), (.5, 1.3), (1, 0)], [(0, 0), (.5, 1.2), (1, 0)], [(0, .1), (.5, .8), (1, .1)], [(-1, .1, "argent"), (0, 1, "argent"), (1, .1, None)], 28, nrm=(0, 1, 0), angle=16), "pelvis")
    o += tags([net(q, 22) for q in cabochon(tuple(p + (0, -.2, .4)), 1.7, 1.7, "lune", "argent", (0, -1, 0), .9, 10, .4)], "pelvis")
    for i in range(4):
        b = np.linspace(0, TAU, 21)
        c = A3(-18.0 - .5 * (i % 2), -2.5 + .7 * i, 86.5 - .7 * i)
        o.append(tag(net(tube(c + np.stack([.35 * np.sin(b * 3 + i) + (i - 1.5) * .7, np.cos(b) * (5.4 + .3 * (i % 3)), np.sin(b) * (7.4 - .3 * i)], 1), .52, 5, M["bande" if i % 2 else "argent"]), 26), "pelvis"))
    for q in (poutre([(0, 0, -4.2), (0, 0, 4.0)], [3.6, 4.0], [2.3, 2.5], "daim", (0, 1, 0), 3.2, 12, 4, 20), poutre([(0, -.3, -.4), (0, -.3, 4.4)], [4.2], [2.8], "cuirb", (0, 1, 0), 3.2, 12, 3, 20), net(H.blob((0, -3.0, 0), (.8, .5, .8), "os", sub=2), 24)):
        o.append(tag(place(tailler(q, 2.6, .5), (12.6, -10.4, 90.0), (0, 0, 50)), "pelvis"))
    # Pagne de laine bleu nuit, basques de fourrure
    ch = dechire(14, 9, (0, 3.0), 2)
    f = lambda u, w: ((u * 2 - 1) * (6.6 + 2.4 * w), -13.2 - 2.6 * np.clip(w * 5, 0, 1) - 4.6 * w + 2.0 * np.abs(u * 2 - 1) ** 2 + .7 * pli(u * TAU * 1.7 + 1) * w, 99.0 - 45 * w - 5.0 * (1 - np.abs(u * 2 - 1)) * w ** 2 + ch(u) * w ** 4)
    o.append(pan(f, "laine", "cuirb", 24, 17, .6, .8, (0, 40, 80), "skirt", .30, (0, 1, 1, 1), "cuirn", (.7, .3), 12, 18))
    o.append(jupe([(12.4, 101), (16.6, 93), (19.6, 80)], 6, 1.1, "fourr", None, 1.35, .0, .84, -1.4, 5, .9, .5, 12, 70, "cuirn", None, None, .14, nv=9, nu=52))
    q = np.linspace(.75, TAU - .75, 40)
    o += touffes(np.stack([np.sin(q) * 19.6, -1.4 - np.cos(q) * 19.6 * .84, 0 * q + 80.4], 1), lambda p: (p[0], p[1], 0), 5.4, 34, 2.0, seed=19, t="skirt", rangs_=2, chute=.88, onde=lambda P: np.full(len(np.atleast_2d(P)), .13))
    # Chausses de peau, mollets et pieds bandes
    k.membre(fourreau(k.g + (0, 0, -9), k.h + (.4, 0, 0), (0, 1), ([0, .12, .30, .62, 1], [5.4, 6.1, 6.9, 8.6, 9.4]), "hide", None, 3, .35, 24, 44, fronce=((.16, .08, 46, .6), (.84, .1, 30, .5)), seed=3, nv=20))
    for t in (.36, .50, .64):                                                    # lacet le long de la cuisse
        P_ = k.g + (k.h - k.g) * t
        r_ = float(np.interp(t, [.30, .62, 1], [7.2, 8.9, 9.7]))
        for s in (1, -1):
            X = [P_ + (math.sin(b) * r_, -math.cos(b) * r_, z) for b, z in ((1.05, -2.2 * s), (1.32, 0), (1.60, 2.2 * s))]
            k.membre(net(tube(X, .32, 5, M["bande"]), 22), "thigh_l")
    k.membre(fourreau(k.g, k.h, (.66, .74), ([0, 1], [9.6, 9.9]), "cuirn", "argent", 0, 0, 4, 34, .6, .3, (1, 1), nv=3), "thigh_l", "r")
    q = k.peau(PIED, None, teint=TEINT, nom="pieds")
    apply_mod(q, "DECIMATE", ratio=.6)
    o.append(tag(net(q, 26), "auto"))
    for q in bandage(k.vj, k.L, k.p + (0, 0, 1), k.g, .0, .80, 9, 2.0, "bande", .45, 7):
        k.membre(q, "calf_l")
    for q in bandage(k.vj, k.L, k.p + (0, -1.5, -1), k.e + (0, 1.0, 2.2), .12, .74, 3, 1.8, "bande", .35, 9):
        V = getV(q)
        V[:, 2] = np.maximum(V[:, 2], .12)
        setV(q, V)
        k.membre(q, "foot_l")
    P0 = k.p + (k.g - k.p) * .84
    b = np.linspace(0, TAU, 14)
    k.membre(fourreau(k.p, k.g, (.78, .98), ([0, 1], [6.6, 6.6]), "cuirb", "argent", 0, 0, 8, 36, .6, .4, (1, 1), nv=5), "calf_l")
    for s in (1, -1):
        c = P0 * (s, 1, 1)
        o += touffes([c + (math.cos(x) * 6.4, math.sin(x) * 6.4, 0) for x in b], lambda p, c=c: p - c, 5.0, 13, 1.8, seed=23 + s, t="calf_l" if s > 0 else "calf_r", chute=.82, ferme=True)
    o += [to_hand(q, -1) for q in javelot()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
