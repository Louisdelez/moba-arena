"""Mini-carte carree : le cadre, et l'image qui remplit le carre au-dessus et au-dessous de la carte (comme sur une carte 3v3).

T_UI_MiniFond 1024 x 1024 : la carte couvre y 224 a 800. En haut le Bois-sans-Aube et la Tisseuse, en bas les racines et l'arche engloutie.
T_UI_MiniC : cadre, meme recette que mini() dans hud.py, trou de 304 x 304 (marges 12, 12, 6, 6), sorti en double.
Travaux : cadre fond
Lancer : Art/pool.ps1 -Max 2 'mini_carree:cadre' 'mini_carree:fond'
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
JOBS = sys.argv[sys.argv.index("--") + 1:]
sys.argv = ["blender", "--"]
import numpy as np                                                                     # noqa: E402
from cadres import ACIER, BRONZE, OR, Forge, bruit, flou, log, put, rgb, seuil          # noqa: E402
from hud import equerre, panneau                                                       # noqa: E402
from tableaux import ecran, lisse, pinceau, poussiere                                  # noqa: E402

W, B = 1024, 224                                                       # largeur, hauteur d'une bande


def cadre():
    """Meme dessin que hud.mini(), en carre."""
    c = 304
    f = Forge(c + 18, c + 18, seed=102)
    d = f.boite(3, 3, c + 21, c + 21, coupe=12)
    panneau(f, d, m=OR)
    d = f.boite(10, 10, c + 14, c + 14, 1.5)
    f.pose(d, [(0, -.3), (.6, .8), (1.2, 1.0), (1.7, .3), (2, -.7), (400, -.7)], BRONZE)
    f.matiere(d, 1.8, 999, ACIER)
    f.perce(f.boite(12, 12, c + 12, c + 12, .8))
    equerre(f, 3, 3, 1, 1, 24)
    f.pierre(10, 10, 5, 5, "39B8FF", base=4, serti=1.5, lueur=.4)
    f.sort("T_UI_MiniC", ombre=.6, sig=4, use=.7)
    log("cadre")


def courbe(P, n=60):
    """Passe en douceur par tous les points (x, y, rayon)."""
    P = np.asarray(P, float)
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    o = []
    for t in np.linspace(0, len(P) - 1 - 1e-6, n):
        i, u = int(t), t - int(t)
        a, b, c, d = Q[i:i + 4]
        o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    o = np.array(o)
    o[:, 2] = np.maximum(o[:, 2], .25)
    return o


class Bande:
    """Une bande peinte ; coordonnees en pixels finaux, dessin en double."""

    def __init__(s, seed, astre, z=2):
        s.z, s.n, s.m, s.astre = z, B * z, W * z, astre
        s.Y, s.X = np.mgrid[0:s.n, 0:s.m].astype(np.float32)
        s.X, s.Y = (s.X + .5) / z, (s.Y + .5) / z
        s.C = np.zeros((s.n, s.m, 3), np.float32)
        s.N1, s.N2 = bruit(s.n, s.m, 420, seed, 1.9, etire=2.4), bruit(s.n, s.m, 120, seed + 1, 1.7, etire=1.8)
        s.N3 = bruit(s.n, s.m, 34, seed + 2, 2.3)                              # doux : les contours restent dessines, pas creneles
        s.g = np.random.default_rng(seed + 7)

    def voile(s, a, col, w=...):
        a = np.clip(a, 0, 1)[..., None]
        s.C[w] = s.C[w] * (1 - a) + (rgb(col) if isinstance(col, str) else col) * a

    def lueur(s, x, y, r, col, f, p=1.4, ey=1.):
        s.C = ecran(s.C, rgb(col) * (f * np.exp(-(np.hypot(s.X - x, (s.Y - y) / ey) / r) ** p))[..., None])

    def tige(s, P, cols, tors=.10, gorges=3., trait=1.0, bas=0.):
        """Bois ou patte : trois tons separes par des hachures qui suivent l'ecorce, contour d'encre."""
        P = np.asarray(P, np.float32)
        P, R = P[:, :2], P[:, 2]
        z, g = s.z, R.max() + 3
        x0, x1 = int(max(0, (P[:, 0].min() - g) * z)), int(min(s.m, (P[:, 0].max() + g) * z))
        y0, y1 = int(max(0, (P[:, 1].min() - g) * z)), int(min(s.n, (P[:, 1].max() + g) * z))
        if x1 - x0 < 2 or y1 - y0 < 2:
            return
        w = (slice(y0, y1), slice(x0, x1))
        X, Y = s.X[w], s.Y[w]
        D = np.full(X.shape, 99., np.float32)
        S, V, Rr, Ux, Uy = np.zeros_like(D), np.zeros_like(D), np.ones_like(D), np.zeros_like(D), np.zeros_like(D)
        arc = 0.
        for a, b, r0, r1 in zip(P[:-1], P[1:], R[:-1], R[1:]):
            e = b - a
            L = float(np.hypot(*e)) + 1e-6
            u = e / L
            q = max(r0, r1) + 3
            sx0, sx1 = np.searchsorted(X[0], (min(a[0], b[0]) - q, max(a[0], b[0]) + q))
            sy0, sy1 = np.searchsorted(Y[:, 0], (min(a[1], b[1]) - q, max(a[1], b[1]) + q))
            k = (slice(sy0, sy1), slice(sx0, sx1))
            wx, wy = X[k] - a[0], Y[k] - a[1]
            if wx.size:
                t = np.clip((wx * u[0] + wy * u[1]) / L, 0, 1)
                r = r0 + (r1 - r0) * t
                d = np.hypot(wx - u[0] * t * L, wy - u[1] * t * L) - r
                i = d < D[k]
                for A, val in ((D, d), (S, arc + t * L), (V, wx * u[1] - wy * u[0]), (Rr, r), (Ux, np.full_like(d, u[0])), (Uy, np.full_like(d, u[1]))):
                    A[k] = np.where(i, val, A[k])
            arc += L
        D += .55 * s.N3[w] * np.clip(Rr / 14, 0, 1)                        # contour noueux
        v = np.clip(V / Rr, -1, 1)
        lx, ly = s.astre[0] - X, s.astre[1] - Y
        l_ = np.hypot(lx, ly) + 1e-3
        lum = (Uy * v * lx - Ux * v * ly) / l_ * .62 + .30 * np.sqrt(1 - v * v)
        ph = np.arcsin(v) * gorges + S * tors + .55 * s.N3[w] + .4 * s.N2[w]
        st = 1 - np.abs(np.sin(ph)) ** .55                                  # 1 au fond d'une gorge
        T = lum - .42 * st * np.clip(Rr / 5, .15, 1) + .10 * s.N3[w]
        o, m, c = (rgb(q) for q in cols)
        C = o + (m - o) * seuil(.10, .24, T)[..., None] + (c - m) * seuil(.44, .60, T)[..., None]
        if bas:                                                          # le pied se perd dans l'ombre
            C = C * (1 - .7 * seuil(bas - 60, bas, Y))[..., None]
        s.C[w] = s.C[w] * (1 - np.clip(.5 - (D - trait) * z, 0, 1) * .85)[..., None] + rgb("02040A") * (np.clip(.5 - (D - trait) * z, 0, 1) * .85)[..., None]
        a = np.clip(.5 - D * z, 0, 1)[..., None]
        s.C[w] = s.C[w] * (1 - a) + C * a

    def arbre(s, x, y, h, r, cols, a=-90., prof=3, tord=.16, pied=1.5, trait=.6, sens=0):
        """Arbre tordu : le tronc cede, les branches cassent et repartent."""
        g, n = s.g, 26
        k = np.convolve(g.normal(0, 1, n + 8), np.ones(5) / 5, "same")[4:-4] * tord * 2.0
        an = np.radians(a) + np.cumsum(k) + (g.normal(0, .30, n) * (g.uniform(size=n) < .16)).cumsum()
        an = an - (an - math.radians(a)) * .25
        t = np.linspace(0, 1, n)
        P = np.stack([x + np.cumsum(np.cos(an)) * h / n, y + np.cumsum(np.sin(an)) * h / n, r * ((1 - t) ** .75 * .9 + .10) * (1 + pied * np.exp(-t * 9))], 1)
        if prof:
            for i in range(3 + (prof > 1) * 2):
                j = int(n * (.32 + .60 * i / (4 + (prof > 1)))) + g.integers(0, 2)
                j = min(j, n - 2)
                cote = (1 if i % 2 else -1) if not sens else sens
                s.arbre(P[j, 0], P[j, 1], h * g.uniform(.34, .56) * (1 - .35 * j / n), max(.35, P[j, 2] * .62), cols, math.degrees(an[j]) + cote * g.uniform(28, 68), prof - 1, tord * 1.35, 0, trait)
        s.tige(P, cols, trait=trait)

    def fin(s, bord):
        """Peinture : touches, contours nets, puis l'ombre qui gagne vers la carte. bord : lisiere (0 ou 224)."""
        C = pinceau(np.clip(s.C, 0, 1), 2, .45)
        C = lisse(C, 2, .0010)
        C = C.reshape(B, s.z, W, s.z, 3).mean((1, 3))
        C = C + (C - flou(C, 1.1)) * .75
        y = s.Y[::s.z, ::s.z]
        k = np.abs(y - bord)
        C *= (1 - .88 * np.exp(-(k / 30) ** 1.6))[..., None]
        u = np.abs(s.X[::s.z, ::s.z] / W - .5) * 2
        C *= (1 - .45 * u ** 4)[..., None]
        return np.clip(C + .006 * bruit(B, W, 2, 5, .5)[..., None], 0, 1)


def frise(C, haut):
    """Quatorze pixels d'or et de bronze contre la carte, losange au centre."""
    H = 48
    f = Forge(W, H, k=1, sup=4, seed=331 + haut)
    y0 = H - 14 if haut else 0
    s = 1 if haut else -1
    m = y0 + 7
    f.pose(f.boite(-40, y0, W + 40, y0 + 14), [(0, 0), (.8, .2), (30, .2)], ACIER)
    c = m + s * 4.6                                                      # gros jonc d'or cote carte, cheveu de bronze de l'autre
    f.pose(f.boite(-40, c - 2.2, W + 40, c + 2.2), [(0, .3), (.7, 1.9), (1.5, 2.5), (2.2, 2.6)], OR)
    c = m - s * 5.8
    f.pose(f.boite(-40, c - 1.1, W + 40, c + 1.1), [(0, .3), (.6, 1.2), (1.1, 1.4)], BRONZE)
    c = m - s * 1.2
    for i in range(-10, 11):                                             # lames et petits losanges entre les deux
        x = 512 + i * 52
        if abs(i) > 0:
            d = (np.abs(f.X - x) / 4.6 + np.abs(f.Y - c) / 3.0 - 1) * 2.5
            f.pose(d, [(0, .4), (1.2, 1.8), (2.4, 2.4)], OR)
        for a in (-1, 1):
            r = 60.
            d = np.hypot(f.X - x - a * 17, np.abs(f.Y - c) + r - 1.7) - r
            f.pose(d, [(0, .3), (.9, 1.3), (1.7, 1.7)], BRONZE)
    c = m - s * 3
    for a in (0, 180):
        f.feuille(512 + (8 if a == 0 else -8), c, a, 46, 3.6, 1.2, OR)
    f.pierre(512, c, 9, 9, "39B8FF", base=3, serti=2.4, lueur=.35)
    K, F = f.cuire(ombre=.75, dy=1 if not haut else 0, sig=4, use=.9)
    i = slice(B - H, B) if haut else slice(0, H)
    F = F * np.clip((np.arange(H) + 1) / 8 if haut else (H - np.arange(H)) / 8, 0, 1)[:, None]
    C[i] = C[i] * (1 - F[..., None]) + K * F[..., None]
    return C


def foret():
    """Le Bois-sans-Aube : trois plans d'arbres, une lune voilee, et la Tisseuse qui attend entre deux troncs."""
    lune = (236, 72)
    T = Bande(1201, lune)
    X, Y = T.X, T.Y
    v = np.clip(Y / 190, 0, 1)
    T.C[:] = rgb("0B1830") * (1 - v)[..., None] + rgb("35577A") * v[..., None]
    nu = np.clip(.5 + .28 * T.N1 + .13 * T.N2, 0, 1)
    T.voile(.55 * (1 - nu), "081024")
    d = np.hypot(X - lune[0], Y - lune[1])
    T.lueur(*lune, 150, "7FA6D0", .50, 1.2)
    k = seuil(39.5, 38, d) * (.76 + .035 * T.N3 - .07 * seuil(.2, 1.4, T.N2) - .10 * np.clip((X - lune[0]) / 40, -1, 1))
    T.voile(seuil(39.5, 38, d), rgb("DCE8F0") * np.clip(k, 0, 1)[..., None])
    b = np.exp(-((Y - 88 - 7 * T.N1) / 9) ** 2) + .8 * np.exp(-((Y - 58 - 6 * T.N2) / 4.5) ** 2)       # deux nuees passent devant
    T.voile(b * .62 * seuil(150, 20, d), "2A4568")
    T.lueur(512, 118, 150, "6A5CA8", .34, 1.6, .75)                         # clarte violette derriere l'araignee
    # plan lointain
    loin = ("2A4562", "325270", "3C5F7E")
    for x, h, r in ((40, 170, 7), (128, 150, 5), (196, 128, 4), (312, 176, 6), (352, 140, 4), (438, 132, 3.6), (590, 138, 3.6), (690, 150, 4.6), (752, 176, 6.5), (826, 150, 5), (884, 168, 6), (985, 150, 5)):
        T.arbre(x, 214, h, r, loin, prof=2, trait=.0)
    T.voile(np.clip((Y - 96) / 120 + .16 * T.N1 + .10 * T.N2, 0, .72), "3A5E80")
    # la Tisseuse
    ar = ("060816", "0F1128", "2C2A5C")
    for a in (-1, 1):
        for P in ([(34, 112, 8), (74, 54, 8.5), (112, 30, 6.5), (140, 96, 5), (152, 190, 2.4)], [(36, 118, 8), (92, 82, 8), (132, 74, 6), (176, 132, 4.6), (196, 205, 2)],
                  [(30, 124, 7.5), (66, 98, 7.5), (92, 104, 6), (112, 158, 4.4), (118, 212, 2)], [(24, 128, 7), (44, 122, 6.5), (60, 136, 5), (66, 176, 3.6), (58, 214, 1.8)]):
            T.tige(courbe([(512 + a * x, y, r) for x, y, r in P], 34), ar, tors=.5, gorges=2, trait=.8)
    n = 26
    t = np.linspace(-1, 1, n)
    T.tige(np.stack([512 + 0 * t, 74 + 36 * t, 62 * np.sqrt(np.clip(1 - (t * .93) ** 2, .02, 1))], 1), ar, tors=.0, gorges=7, trait=.8)
    e = np.hypot((X - 512) / 40, (Y - 134) / 30) - 1
    T.voile(np.clip(.5 - (e - .03) * 60, 0, 1), "03040C")
    T.voile(np.clip(.5 - e * 60, 0, 1), rgb("0B0A1E") + rgb("2E2A5E") * (np.clip(-(Y - 122) / 22, 0, 1) * .55 * seuil(-.35, .0, e))[..., None])
    for a in (-1, 1):                                                    # crochets
        T.tige(courbe([(512 + a * 13, 150, 6.5), (512 + a * 19, 166, 5), (512 + a * 11, 182, 1)], 16), ("080A18", "17163A", "443C84"), gorges=1, trait=.8)
    T.voile(np.clip((Y - 128) / 90 + .16 * T.N1 + .10 * T.N2, 0, .66), "2C4A6C")
    for x, y, r, f in ((11, 131, 5.2, 1), (26, 125, 3.9, .85), (15, 116, 2.9, .7), (34, 136, 2.8, .65)):
        for a in (-1, 1):
            q = np.hypot(X - 512 - a * x, (Y - y) * 1.15)
            T.C = ecran(T.C, rgb("8A48F0") * (.26 * f * np.exp(-(q / (r * 2.4)) ** 1.5))[..., None])
            T.voile(np.clip(.5 - (q - r) * 2, 0, 1) * .85, rgb("6E38CC") * f + rgb("C8A0F8") * (.42 * f * np.exp(-((q / r) ** 2) * 3))[..., None])
    # toiles tendues entre les deux troncs
    for x0, y0, x1, y1, fl in ((392, 30, 634, 22, 14), (386, 62, 470, 24, 5), (640, 66, 556, 24, 5), (400, 104, 446, 60, 4), (628, 108, 580, 62, 4)):
        u = np.clip((X - min(x0, x1)) / abs(x1 - x0), 0, 1)
        yy = (y0 + (y1 - y0) * (u if x1 > x0 else 1 - u)) + fl * 4 * u * (1 - u)
        T.C = ecran(T.C, rgb("9FB8DC") * (np.clip(1.1 - np.abs(Y - yy) * 1.4, 0, 1) * (u > 0) * (u < 1) * .34)[..., None])
    # plan moyen : les deux troncs qui encadrent
    moy = ("060C18", "14263A", "4F7896")
    for P in ([(352, 236, 34), (372, 190, 23), (362, 140, 19), (384, 92, 18), (366, 44, 17), (388, -16, 18)], [(676, 236, 36), (652, 188, 23), (664, 142, 19), (640, 96, 18), (660, 46, 17), (636, -16, 18)]):
        a = 1 if P[0][0] < 512 else -1
        x, y = P[3][0], P[3][1]
        T.tige(courbe([(x, y - 26, 9), (x + a * 34, y - 58, 6.5), (x + a * 66, y - 56, 4.4), (x + a * 92, y - 76, 2.4), (x + a * 112, y - 70, .6)], 30), moy)
        T.tige(courbe([(x + a * 50, y - 58, 4), (x + a * 62, y - 40, 2.6), (x + a * 80, y - 36, .6)], 16), moy)
        T.tige(courbe([(x, y + 8, 9), (x - a * 34, y - 16, 7), (x - a * 60, y - 8, 4.6), (x - a * 84, y - 36, 2.6), (x - a * 104, y - 38, .6)], 30), moy)
        T.tige(courbe([(x - a * 56, y - 8, 4), (x - a * 72, y + 12, 2.4), (x - a * 88, y + 12, .5)], 16), moy)
        T.tige(courbe(P, 60), moy, tors=.085, gorges=4)
        T.tige(courbe([(P[1][0] + a * 6, 184, 10), (P[1][0] + a * 34, 204, 8), (P[1][0] + a * 60, 232, 6)], 20), moy)
    for x, h, r, a in ((150, 190, 11, -84), (812, 196, 12, -98), (902, 180, 9, -86)):
        T.arbre(x, 226, h, r, ("081220", "1A2F46", "527894"), a, 3, .15, 1.6, .7)
    T.voile(np.clip((Y - 158) / 80 + .16 * T.N1 + .12 * T.N2, 0, .55), "2A4868")
    # premier plan : presque noir, au bord
    pres = ("02050C", "070F1C", "2C4A62")
    for P in ([(18, 240, 60), (52, 180, 36), (40, 120, 30), (74, 60, 27), (50, -16, 30)], [(1010, 240, 60), (972, 184, 37), (990, 124, 30), (954, 62, 28), (980, -16, 31)]):
        a = 1 if P[0][0] < 512 else -1
        x = P[3][0]
        T.tige(courbe([(x, 74, 14), (x + a * 46, 40, 10), (x + a * 78, 50, 7), (x + a * 112, 24, 4), (x + a * 140, 30, .8)], 34), pres)
        T.tige(courbe([(x + a * 70, 48, 6), (x + a * 92, 70, 4), (x + a * 118, 74, .6)], 18), pres)
        T.tige(courbe(P, 60), pres, tors=.07, gorges=5)
    for i in range(44):                                                  # ronces et herbes au ras de la frise
        x, h = T.g.uniform(0, W), T.g.uniform(10, 34)
        T.tige(courbe([(x, 226, 2.2), (x + T.g.normal(0, 6), 226 - h * .6, 1.5), (x + T.g.normal(0, 16), 226 - h, .3)], 10), ("02040A", "050B14", "0C1826"), trait=.2)
    P = poussiere(T.n, T.m, 46, 77, 1.2, 4, 1.2)
    T.C = ecran(T.C, rgb("A9C4F0") * np.clip(P * .5, 0, .6)[..., None])
    return T.fin(B)


def ruines():
    """Sous la carte : racines enormes, arche elfique brisee, marches et deux flammes au loin, a moitie noyees."""
    T = Bande(1301, (520, 40))
    X, Y = T.X, T.Y
    eau = 182.
    T.C[:] = rgb("0A1626")
    T.lueur(524, 108, 250, "5F93B4", .62, 1.7, .52)
    T.voile(.42 * np.clip(.5 - .32 * T.N1 - .14 * T.N2, 0, 1), "081322")
    loin = ("24425A", "2C4D66", "3A5F78")
    for x, r in ((300, 9), (352, 6), (410, 5), (648, 6), (704, 8), (764, 10)):
        P = [(x + T.g.normal(0, 5), y, r * (1 + .5 * ((y - 90) / 100) ** 2)) for y in (-10, 50, 110, 160, 200)]
        T.tige(courbe(P, 30), loin, trait=0)
    T.voile(np.clip((Y - 80) / 130 + .15 * T.N1 + .10 * T.N2, 0, .7), "3F6A86")

    def pierre(d, o, m, c, joints=None, bis=5.):
        """Bloc taille : biseau eclaire par le haut a gauche, joints graves, eclats."""
        d = d + .5 * np.clip(T.N3 - .6, 0, 2) + .25 * T.N3
        gy, gx = np.gradient(flou(d, 1.0), 1 / T.z)
        f = (-gy * .8 - gx * .45) * np.clip(1 + d / bis, 0, 1)
        L = .46 + .50 * f + .10 * T.N3 + .08 * T.N2
        if joints is not None:
            L = L - .55 * joints
        C = rgb(o) + (rgb(m) - rgb(o)) * seuil(.20, .40, L)[..., None] + (rgb(c) - rgb(m)) * seuil(.60, .78, L)[..., None]
        T.voile(np.clip(.5 - (d - 1.0) * T.z, 0, 1) * .85, "02050B")
        T.voile(np.clip(.5 - d * T.z, 0, 1), C)

    def colonne(x, y0, l, inc=0.):
        """Fut casse, sommet en biseau."""
        U = X - x - (Y - 150) * inc
        d = np.maximum(np.abs(U) - l * (1 + .10 * np.cos((Y - y0) / 26)), y0 + U * .5 + 1.6 * np.sin(U * .9) - Y)
        j = np.exp(-((np.abs(U / l) % .5 - .25) * l / .7) ** 2) * .6 + np.exp(-(((Y - y0) % 24 - 12) / .9) ** 2)
        pierre(np.maximum(d, Y - 196), "0E1C2A", "26435A", "5D8AA2", j, 3)
        s_ = np.maximum(np.abs(U) - l * 1.45, np.abs(Y - 172) - 5)
        pierre(s_, "0E1C2A", "26435A", "5D8AA2", None, 3)
    colonne(404, 96, 8, .02)
    colonne(640, 122, 8, -.04)
    colonne(338, 128, 9, -.05)
    colonne(716, 84, 10, .05)
    T.lueur(522, 116, 62, "A8D4E4", .42, 2.2, 1.1)
    # arche : deux arcs de cercle qui se croisent en pointe, l'epaule droite est tombee
    xm, larg, naiss, r = 522., 58., 122., 84.
    U, V = X - xm, Y - naiss
    ogive = lambda e: np.maximum(np.where(V < 0, np.hypot(np.abs(U) + r - larg, V) - r, np.abs(U) - larg) - e, -9e3)
    dehors, dedans = ogive(15), ogive(0)
    arc = np.maximum(np.maximum(dehors, -dedans), Y - 190)
    trou = np.minimum(np.hypot((X - 581) / 25, (Y - 90) / 24) - 1 + .13 * np.sin(X * .55) + .10 * np.sin(Y * .7 + 1), 9) * 20
    t = np.where(V < 0, np.arctan2(-V, np.abs(U) + r - larg) * r, -V)
    joints = np.exp(-(((t + 6) % 17 - 8.5) / .85) ** 2)
    pierre(np.maximum(arc, -trou), "0B1826", "2C4C64", "86B4C8", joints, 5)
    # fine nervure elfique dans l'arche, et sa pointe
    n = np.maximum(np.maximum(np.abs(ogive(-9)) - 1.8, Y - 186), -(trou - 9))
    pierre(n, "0E1D2C", "355A72", "8FBCCE", None, 2)
    ep = np.hypot(np.abs(X - xm) + 60 - 5.5, Y - 42) - 60
    pierre(ep, "0E1D2C", "355A72", "9CC8D8", None, 3)
    for sg in (-1, 1):                                                   # chapiteaux
        pierre(np.maximum(np.abs(X - xm - sg * (larg + 7.5)) - 12, np.abs(Y - 124) - 4), "0B1826", "31546C", "92C0D2", None, 3)
    # marches, de plus en plus larges vers l'eau
    for i, (l, y, h) in enumerate(((52, 168, 7), (72, 175, 8), (98, 183, 9), (130, 192, 11))):
        d = np.maximum(np.abs(X - xm) - l - (Y - y) * .5, np.maximum(y - Y, Y - y - h))
        T.voile(np.clip(.5 - (d - 1) * T.z, 0, 1), "03070E")
        q = np.clip((Y - y) / h, 0, 1)
        C = rgb("7CA6BA") * (1 - seuil(.30, .42, q))[..., None] + rgb("1A3246") * seuil(.30, .42, q)[..., None]
        C = C * (1 + .12 * T.N3 - .30 * np.exp(-(((X - xm + i * 13) % 34 - 17) / .9) ** 2))[..., None]
        T.voile(np.clip(.5 - d * T.z, 0, 1), np.clip(C, 0, 1))
    # blocs tombes
    for x, y, a, l, h in ((604, 178, 24, 12, 8), (632, 186, -14, 9, 6), (430, 186, 12, 10, 6)):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        A, D = (X - x) * c + (Y - y) * s_, -(X - x) * s_ + (Y - y) * c
        pierre(np.maximum(np.abs(A) - l, np.abs(D) - h), "0B1826", "2C4C64", "7CA8BC", None, 4)
    # flammes
    FL = ((404, 88, 1.), (640, 114, .85))
    for x, y, f in FL:
        T.lueur(x, y, 34, "FF7A20", .55 * f, 1.3)
        w = np.abs(X - x + 1.6 * np.sin((Y - y) * .35))
        fl = w - np.clip(6.0 * np.sqrt(np.clip((y + 9 - Y) / 4, 0, 1)) * np.clip((Y - y + 17) / 24, 0, 1) ** .9, 0, 9)
        fl = np.where((Y > y - 17) & (Y < y + 9), fl, 9)
        T.voile(np.clip(.5 - fl * 1.2, 0, 1), "FF8A2A")
        T.voile(np.clip(.5 - (fl + 2.0) * 1.2, 0, 1), "FFE2A0")
    # eau : reflet brise par les rides
    z = T.z
    i0 = int(eau * z)
    lig = np.arange(i0, T.n)
    ride = (2.4 * np.sin(np.arange(T.n - i0) * .9 + 3 * np.sin(np.arange(T.n - i0) * .17)) * np.linspace(.6, 2.4, T.n - i0)).astype(int)
    R = np.stack([np.roll(T.C[max(0, 2 * i0 - int((l - i0) * 1.7) - i0 - 1)], ride[l - i0], 0) for l in lig])
    m = seuil(eau, eau + 5, Y[i0:]) * np.clip(np.abs(X[i0:] - xm) - 128 - (Y[i0:] - 192) * .5, 0, 4) / 4
    m = np.maximum(m, seuil(202, 208, Y[i0:]))
    R = R * .55 + rgb("0C1C2C") * .45
    R += (np.clip(np.sin(Y[i0:] * 2.1 + 1.5 * T.N1[i0:]) - .72, 0, 1) * .30 * np.exp(-((X[i0:] - 524) / 230) ** 2))[..., None] * rgb("8FBAD0")
    T.C[i0:] = T.C[i0:] * (1 - m[..., None]) + R * m[..., None]
    T.voile(np.exp(-((Y - 178 - 4 * T.N1) / 9) ** 2) * (.38 + .12 * T.N2), "4A7690")
    # racines : deux grandes arches de bois, puis leurs soeurs
    moy, pres = ("060E1A", "18303F", "5C8898"), ("03060E", "0C1A28", "44697E")
    for a in (-1, 1):
        x = lambda u: 512 + a * u                                        # u : distance au centre
        d = 0 if a < 0 else 12
        T.tige(courbe([(x(300), -14, 12), (x(272 + d), 40, 9), (x(292), 92, 7), (x(262 + d), 140, 6), (x(276), 196, 4)], 44), moy)
        T.tige(courbe([(x(560), 70, 26), (x(440), 34 + d, 24), (x(340), 62, 20), (x(286 - d), 120, 16), (x(250), 176, 12), (x(206 + d), 214, 7)], 60), moy, tors=.09, gorges=4)
        T.tige(courbe([(x(352), 60, 9), (x(316), 100, 7), (x(322), 150, 5.5), (x(296), 204, 3)], 30), moy)
        T.tige(courbe([(x(560), 150, 34), (x(470), 104 + d, 31), (x(392), 128, 26), (x(344), 178, 21), (x(300), 236, 18)], 60), pres, tors=.07, gorges=5)
        T.tige(courbe([(x(420), 118, 14), (x(452), 160, 12), (x(436), 200, 11), (x(456), 240, 10)], 34), pres)
        T.tige(courbe([(x(540), 206, 24), (x(450), 190, 20), (x(380), 214, 15), (x(290), 210, 9), (x(210), 222, 3)], 50), pres, gorges=4)
        for u, h in ((236, 58), (356, 44), (404, 66), (180, 36)):        # radicelles qui pendent du haut
            T.tige(courbe([(x(u), -6, 3.2), (x(u + 7), h * .5, 2), (x(u - 4), h, .3)], 16), pres, trait=.4)
    T.voile(np.clip((Y - 196) / 50 + .10 * T.N1, 0, .5) * seuil(330, 120, np.abs(X - 512)), "1C3A50")
    for x, y, f in FL:                                                   # la braise passe un peu devant tout
        T.lueur(x, y, 60, "FF7A20", .16 * f, 1.3)
    P = poussiere(T.n, T.m, 40, 79, 1.2, 3.5, 1.2)
    T.C = ecran(T.C, rgb("FFB878") * np.clip(P * .42, 0, .5)[..., None] * np.exp(-((X - 520) / 210) ** 2)[..., None])
    return T.fin(0) * .86


def fond():
    I = np.ones((1024, W, 3), np.float32) * rgb("060A12")
    I[:B] = frise(foret(), 1)
    log("foret")
    I[-B:] = frise(ruines(), 0)
    put("T_UI_MiniFond", I, np.ones((1024, W)))
    L = I @ np.array([.2126, .7152, .0722])
    log("luminosite haut %.3f bas %.3f" % (L[:B].mean(), L[-B:].mean()))


for w in JOBS:
    globals()[w]()
log("FINI")
