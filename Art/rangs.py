"""Ecrans de compte : emblemes du classement, medaillons d'honneur, cadre de connexion, petits signes blancs.

Meme maison que client.py (Toile, distances signees), avec un vrai relief en plus : chaque piece est une hauteur, eclairee comme du metal
poli, qui porte ombre sur les pieces du dessous et recoit la lueur des pierres. Dessin en 256 unites, sortie en 512.
Travaux : rang0 ... rang9 rangN hon0 ... hon5 porte signes planche tout
Lancer : python -B Art/rangs.py rang3 hon5        (tout : trois processus au plus, puis la planche)
"""
import math
import os
import subprocess
import sys
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
JOBS = sys.argv[1:]
for _m in ("bpy", "bmesh", "mathutils"):                                 # aucun Blender ici : blib n'a besoin que de leurs noms
    try:
        __import__(_m)
    except ImportError:
        sys.modules[_m] = types.ModuleType(_m)
sys.argv = ["rangs", "--"]
import numpy as np                                                       # noqa: E402
import client as cl                                                      # noqa: E402
from cadres import OUT, bruit, flou, log, put, rgb, seuil                # noqa: E402

TEMP = os.environ.get("RANGS_TEMP", os.path.join(os.environ.get("TEMP", HERE), "rangs"))
FOND = "070C14"

# ------------------------------------------------------------------ Metaux et pierres (clair 0 .. 1.2)
M = {
    "fer": [(0, "050505"), (.16, "14130F"), (.34, "2B2825"), (.52, "4A4642"), (.72, "77726B"), (.95, "B3AEA4"), (1.25, "E9E6DE")],
    "bronze": [(0, "0A0402"), (.15, "271006"), (.33, "57290F"), (.52, "8F4F22"), (.72, "C98045"), (.95, "F2BD84"), (1.25, "FFF0D8")],
    "argent": [(0, "05080D"), (.15, "141C28"), (.33, "33414F"), (.52, "667889"), (.72, "A3B4C2"), (.95, "DCE8F0"), (1.25, "FFFFFF")],
    "or": [(0, "0B0502"), (.14, "2A1706"), (.32, "644011"), (.50, "A06C26"), (.70, "D5A24A"), (.92, "F6DC98"), (1.25, "FFFBE8")],
    "vieil": [(0, "080502"), (.16, "20160A"), (.34, "493517"), (.52, "7C5C2A"), (.72, "B08D4C"), (.95, "E0C68C"), (1.25, "FFF6DC")],
    "platine": [(0, "02090B"), (.15, "0A2226"), (.33, "1F4A4F"), (.52, "4C7F82"), (.72, "8FBDBB"), (.95, "D3EEE8"), (1.25, "FFFFFF")],
    "feuille": [(0, "010804"), (.15, "05220F"), (.33, "0E4A22"), (.52, "237A3A"), (.72, "5DB25C"), (.95, "BCE8A0"), (1.25, "F8FFE4")],
    "bleui": [(0, "03050F"), (.15, "0E1734"), (.33, "26396B"), (.52, "4C67A2"), (.72, "8AA6D8"), (.95, "D3E1FA"), (1.25, "FFFFFF")],
    "pourpre": [(0, "070210"), (.15, "1E0A36"), (.33, "44206E"), (.52, "7038A8"), (.72, "A066D8"), (.95, "D2A8F6"), (1.25, "FFF0FF")],
    "noir": [(0, "030203"), (.16, "0F0C10"), (.34, "221C22"), (.52, "3D353C"), (.72, "6E636A"), (.95, "B9AAAE"), (1.25, "F8EAE8")],
    "eteint": [(0, "030406"), (.16, "0C1016"), (.34, "1C232C"), (.52, "343E4A"), (.72, "5C6876"), (.95, "94A0AE"), (1.25, "D8E0E8")],
    "sang": [(0, "0A0102"), (.15, "2C0407"), (.33, "650B10"), (.52, "A81C1C"), (.72, "DC3A28"), (.95, "FF7A56"), (1.25, "FFE0CC")],
    "azur": [(0, "010512"), (.15, "04163E"), (.33, "0B3A86"), (.52, "1B6CCB"), (.72, "4CA8F4"), (.95, "B0E2FF"), (1.25, "FFFFFF")],
    "sarcelle": [(0, "010809"), (.15, "03262A"), (.33, "085A5E"), (.52, "0C9490"), (.72, "36CDBE"), (.95, "B4F8EC"), (1.25, "FFFFFF")]}
G = {
    "morte": [(0, "060606"), (.25, "17171A"), (.5, "2C2C30"), (.75, "4B4B50"), (1.0, "77777B"), (1.3, "A8A8AA")],
    "braise": [(0, "1C0502"), (.2, "4E1004"), (.42, "9C2E08"), (.62, "DE6414"), (.82, "FFA844"), (1.02, "FFE6A8"), (1.25, "FFFFFF")],
    "glace": [(0, "0A1626"), (.2, "20405E"), (.42, "4A7FA6"), (.62, "86BCDC"), (.82, "C2E4F6"), (1.02, "F2FCFF"), (1.25, "FFFFFF")],
    "ambre": [(0, "240D00"), (.2, "6A3000"), (.42, "B96400"), (.62, "F2A010"), (.82, "FFD04A"), (1.02, "FFF2B4"), (1.25, "FFFFFF")],
    "lagon": [(0, "00171C"), (.2, "024750"), (.42, "048A8E"), (.62, "0FC9BC"), (.82, "66F2DE"), (1.02, "D8FFF6"), (1.25, "FFFFFF")],
    "emeraude": [(0, "001A0A"), (.2, "024A1E"), (.42, "068A34"), (.62, "1FCB56"), (.82, "7CF58E"), (1.02, "E0FFD8"), (1.25, "FFFFFF")],
    "diamant": [(0, "0A1438"), (.2, "24408C"), (.42, "4A80DC"), (.62, "82BCFA"), (.82, "BEE4FF"), (1.02, "F2FCFF"), (1.25, "FFFFFF")],
    "amethyste": [(0, "13002A"), (.2, "3E0A78"), (.42, "7A22CC"), (.62, "B052FA"), (.82, "DA9CFF"), (1.02, "F8E6FF"), (1.25, "FFFFFF")],
    "rubis": [(0, "240004"), (.2, "6A000C"), (.42, "BE0A18"), (.62, "FA2E2A"), (.82, "FF8064"), (1.02, "FFDCC4"), (1.25, "FFFFFF")],
    "saphir": [(0, "000E3C"), (.2, "0434A0"), (.42, "0C6CEC"), (.62, "2EA8FF"), (.82, "86D8FF"), (1.02, "E2F8FF"), (1.25, "FFFFFF")]}


def teinte(r, L):
    x = [a for a, _ in r]
    c = np.array([rgb(b) for _, b in r])
    return np.stack([np.interp(L, x, c[:, i]) for i in range(3)], -1).astype(np.float32)


# ------------------------------------------------------------------ Courbes
def lisse(P, n=10, ferme=False):
    """Courbe douce par les points ; un point (x, y, 1) reste un angle vif."""
    P = [tuple(p) + (0,) * (3 - len(p)) for p in P]
    k = len(P)
    Q = []
    for i in range(k if ferme else k - 1):
        p1, p2 = P[i], P[(i + 1) % k]
        p0 = P[(i - 1) % k] if ferme or i else p1
        p3 = P[(i + 2) % k] if ferme or i + 2 < k else p2
        a, b, c, d = [np.array(p[:2], float) for p in (p0, p1, p2, p3)]
        L = np.hypot(*(c - b))
        t1 = (c - b) if p1[2] else (c - a) * L / max(1e-6, np.hypot(*(b - a)) + L)
        t2 = (c - b) if p2[2] else (d - b) * L / max(1e-6, np.hypot(*(d - c)) + L)
        for t in np.linspace(0, 1, n, endpoint=False):
            Q.append(tuple((2 * t ** 3 - 3 * t * t + 1) * b + (t ** 3 - 2 * t * t + t) * t1 + (-2 * t ** 3 + 3 * t * t) * c + (t ** 3 - t * t) * t2))
    if not ferme:
        Q.append(P[-1][:2])
    return Q


def miroir(P, cx=128.):
    """Moitie droite, du haut vers le bas -> contour entier."""
    P = [tuple(p) for p in P]
    G_ = [(2 * cx - p[0],) + p[1:] for p in P[::-1] if abs(p[0] - cx) > 1e-3]
    return P + G_


def polaire(cx, cy, r, a):
    a = np.radians(a)
    return cx + r * np.cos(a), cy + r * np.sin(a)


# ------------------------------------------------------------------ La toile en relief
class Relief(cl.Toile):
    def __init__(s, w=256, h=256, seed=1, z=int(os.environ.get("RANGS_Z", 8)), sortie=2, ech=1.):
        super().__init__(w, h, seed, z)
        s.k_, s.z0 = sortie, z
        s.bord = np.minimum(np.minimum(s.X, w - s.X), np.minimum(s.Y, h - s.Y))
        if ech != 1:                                                     # dessine plus petit ou plus grand, autour du centre
            s.X, s.Y, s.z = w / 2 + (s.X - w / 2) / ech, h / 2 + (s.Y - h / 2) / ech, z * ech
        s.U = np.abs(s.X - w / 2)                                        # moitie droite, repliee
        s.feux = []                                                      # lueurs des pierres : x, y, hauteur, couleur, force, portee
        s.seed = seed

    # --- distances
    def pol(s, P, U=None, V=None, g=10.):
        """Polygone, calcule seulement autour de lui."""
        U, V = s.X if U is None else U, s.Y if V is None else V
        P = [p[:2] for p in P]
        a = np.asarray(P, float)
        S = np.full(U.shape, 1e3, np.float32)
        i = (U > a[:, 0].min() - g) & (U < a[:, 0].max() + g) & (V > a[:, 1].min() - g) & (V < a[:, 1].max() + g)
        S[i] = cl.poly(P, U[i], V[i])
        return S

    def plume(s, x, y, a, L, w, c=0., bout=3.2, pied=.42, U=None, V=None, large=.40):
        """Plume ou lame courbe : renvoie distance, position le long (0..1), travers (-1..1). c : fleche ; bout : grand = arrondi."""
        U, V = s.X if U is None else U, s.Y if V is None else V
        a = math.radians(a)
        g = w + abs(c) * L + 8
        x2, y2 = x + L * math.cos(a), y + L * math.sin(a)
        D, T_, K = (np.full(U.shape, v, np.float32) for v in (1e3, 0., 0.))
        i = (U > min(x, x2) - g) & (U < max(x, x2) + g) & (V > min(y, y2) - g) & (V < max(y, y2) + g)
        u, v = U[i] - x, V[i] - y
        A, B = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
        t = A / L
        tc = np.clip(t, 0, 1)
        B = B + 4 * c * L * tc * (1 - tc)
        f = lambda q: (pied + (1 - pied) * np.sin(np.pi / 2 * np.clip(q / large, 0, 1))) * np.maximum(1 - q ** bout, 1e-4) ** .62
        W = w / 2 * f(tc)
        dW = w / 2 * (f(np.clip(tc + .01, 0, 1)) - f(np.clip(tc - .01, 0, 1))) / (.02 * L)
        d = (np.abs(B) - W) / np.sqrt(1 + np.minimum(dW * dW, 9))
        d = np.maximum(d, np.maximum(-A, A - L))
        D[i], T_[i], K[i] = d, tc, B / np.maximum(W, .3)
        return D, T_, K

    def ruban(s, P, prof, w, U=None, V=None, dx=None):
        """Bande courbe le long de P ; prof : [(position, largeur relative)]. Renvoie distance, position (0..1), travers (-1..1). x depuis l'axe si U."""
        U_, V = s.X if U is None else U, s.Y if V is None else V
        P = np.asarray([p[:2] for p in P], float)
        if U is not None and P[:, 0].min() < 60 and dx is None:
            P = P.copy()
        ar = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        ar /= ar[-1]
        W = np.interp(ar, *zip(*prof)) * w / 2
        D, T_, K = (np.full(U_.shape, v, np.float32) for v in (1e3, 0., 0.))
        g = W.max() + 9
        i = (U_ > P[:, 0].min() - g) & (U_ < P[:, 0].max() + g) & (V > P[:, 1].min() - g) & (V < P[:, 1].max() + g)
        X, Y = U_[i], V[i]
        d, t_, k_ = np.full(X.shape, 1e3, np.float32), np.zeros(X.shape, np.float32), np.zeros(X.shape, np.float32)
        for a, b, r0, r1, t0, t1 in zip(P[:-1], P[1:], W[:-1], W[1:], ar[:-1], ar[1:]):
            e = b - a
            L = np.hypot(*e)
            wx, wy = X - a[0], Y - a[1]
            t = np.clip((wx * e[0] + wy * e[1]) / (L * L), 0, 1)
            r = r0 + (r1 - r0) * t
            n_ = np.hypot(wx - e[0] * t, wy - e[1] * t)
            k = n_ - r < d
            d[k], t_[k] = (n_ - r)[k], (t0 + (t1 - t0) * t)[k]
            k_[k] = (np.sign(wx * -e[1] + wy * e[0]) * n_ / np.maximum(r, .3))[k]
        if i.any():                                                      # efface les facettes de la ligne brisee, sans toucher au bord
            f = (int(i.any(1).sum()), -1)
            q = np.clip((-d - .5) / 1.4, 0, 1)
            d = d * (1 - q) + flou(np.maximum(d, -40).clip(-40, 12).reshape(f), 1.1 * s.z).ravel() * q
        D[i], T_[i], K[i] = d, t_, k_
        return D, T_, K

    # --- matiere
    def tex(s, N, w, a):
        """Relit un bruit tourne de l'angle a, pour suivre le sens de la piece."""
        n, m = N.shape
        a = math.radians(a)
        X, Y = s.X[w] * s.z, s.Y[w] * s.z
        return N[(-X * math.sin(a) + Y * math.cos(a)).astype(int) % n, (X * math.cos(a) + Y * math.sin(a)).astype(int) % m]

    def piece(s, d, m="or", profil=None, h=None, sens=0., ton=0., use=1., ombre=(5., .62, 2.2), contour=.85, rel=1., bosse=0., masque=None,
              doux=.22, brosse=1., teint=None, rouille=0., arete=1., degr=.16, poli=1.):
        """Coule une piece de metal. profil : [(profondeur, hauteur)] depuis le bord ; h : hauteur ajoutee (gravures, cotes)."""
        z = s.z
        r0 = ombre[0] if ombre else 0
        w = s.cadre(d, r0 + (ombre[2] if ombre else 0) + 1.5)
        if w is None:
            return
        D = d[w]
        q = 1. if masque is None else masque[w]
        if ombre:                                                        # ombre portee sur ce qui est deja pose
            k = int(ombre[2] * z)
            e = np.concatenate([np.repeat(D[:1], k, 0) + 9, D[:-k]], 0) if k else D
            o = np.clip(1 - np.maximum(np.minimum(e, D + .8), 0) / r0, 0, 1) ** 1.8 * ombre[1] * q
            s.P[w] = s.P[w] * (1 - o * (s.A[w] > .02))[..., None] + rgb("02040A") * (o * s.A[w])[..., None] * .6
        p = -D
        if profil is None:                                               # deux pans jusqu'a l'arete
            profil = [(0, 0), (1.2, 1.35), (4, 3.6), (30, 17)]
        x, y = zip(*profil)
        H = np.interp(p, x, y).astype(np.float32) + np.minimum(p, 0) * (y[1] - y[0]) / (x[1] - x[0])
        if h is not None:
            H = H + h[w]
        B, R_ = s.tex(s.B, w, sens), s.tex(s.R, w, sens + 8)
        R2 = s.tex(s.R, w, sens + 71)
        N1, N2, N3 = s.N1[w], s.N2[w], s.N3[w]
        H = H * rel + use * (.10 * bosse * N3 + .009 * N2 + .018 * brosse * B - .05 * R_ - .025 * R2 - .22 * np.clip(N3 - 2.1, 0, .6))
        H = flou(H, doux * z)
        gy, gx = np.gradient(H, 1 / z)
        nz = 1 / np.sqrt(1 + gx * gx + gy * gy)
        nx, ny = -gx * nz, -gy * nz
        ry, rx = 2 * nz * ny, 2 * nz * nx
        # ciel clair en haut a gauche, horizon sombre, rebond en bas
        c = -.95 * ry - .31 * rx
        L = np.interp(c, [-1, -.80, -.45, -.18, 0, .16, .42, .72, 1], [.36, .24, .10, .26, .46, .60, .86, 1.04, .86]).astype(np.float32)
        l = np.array([-.40, -.70, .59])
        b = l + [0, 0, 1]
        b /= np.linalg.norm(b)
        sp = np.clip(nx * b[0] + ny * b[1] + nz * b[2], 0, 1)
        L += poli * (.30 * sp ** 60 + .10 * sp ** 12)
        # aretes polies, creux encrasses
        k1, k2 = H - flou(H, .55 * z), H - flou(H, 2.2 * z)
        i0 = np.clip(p / .5, 0, 1)
        vif = np.clip(k1 * 2.4, 0, 1) * np.clip(.75 + .4 * N1 + .25 * N3, .1, 1.4)
        creux = np.clip(-k1 * 2.2, 0, 1) * .5 + np.clip(-k2 * .55, 0, 1) * .6
        L += arete * .52 * vif * i0
        L *= 1 - .75 * np.clip(creux, 0, 1)
        L *= 1 + use * (.070 * N1 + .024 * N2 + .038 * B * brosse)
        L += use * (.18 * R_ + .05 * R2) * np.clip(.7 + .5 * N1, 0, 1.2)
        L *= 1 + degr * (1 - 2 * s.Y[w] / s.h)
        L += ton
        C = teinte(M[m], L)
        if teint is not None:                                            # degrade d'une couleur a l'autre
            m2, k = teint
            k = k[w][..., None]
            C = C * (1 - k) + teinte(M[m2], L) * k
        sale = np.clip(creux * 1.3 + .14 * np.clip(N1 - .4, 0, 1.5), 0, 1) * use
        cr = {"or": "1C2A1C", "vieil": "12302A", "bronze": "14382E", "feuille": "2A2208"}.get(m, "0A0C12")
        C = C * (1 - .42 * sale)[..., None] + rgb(cr) * (.42 * sale)[..., None]
        if rouille:
            f = np.clip((N1 * .55 + N3 * .38 + creux * 1.6 - 1.05 + rouille) * 1.6, 0, 1)
            g = np.clip(.40 + .16 * N2 + .14 * N3 + .5 * (L - .5), .06, 1.0)
            ro = np.stack([np.interp(g, [0, .3, .6, 1], v) for v in ((.07, .27, .50, .74), (.03, .11, .23, .42), (.02, .05, .10, .22))], -1)
            C = C * (1 - .85 * f)[..., None] + ro * (.85 * f)[..., None]
        # contre-jour froid, venu d'en bas a droite
        cj = np.clip(nx * .62 + ny * .66, 0, 1) ** 2 * np.exp(-np.maximum(p, 0) / 1.6) * .34 * i0
        C = C + rgb("5C86B4") * cj[..., None]
        for fx, fy, fz, col, force, por in s.feux:                       # les pierres eclairent le metal
            X, Y = fx - s.X[w], fy - s.Y[w]
            r = np.sqrt(X * X + Y * Y + fz * fz)
            a = np.clip((nx * X + ny * Y + nz * fz) / r, 0, 1) ** 1.5 * np.exp(-(r / por) ** 2) * force
            C = C + cl.coul(col) * (a * (.35 + .9 * np.clip(L, 0, 1)))[..., None]
        if contour:
            s.dessus(np.clip(.5 - (D - contour) * z / 2, 0, 1) * .80 * q, "02040A", w)
        s.dessus(s.cov(D) * q, np.clip(C, 0, 1), w)

    def jonc(s, d, p, l, m="or", **k):
        """Filet bombe pose a la profondeur p le long du contour d."""
        k.setdefault("ombre", (2.4, .6, 1.))
        s.piece(np.abs(d + p + l / 2) - l / 2, m, profil=[(0, 0), (l * .18, l * .30), (l * .34, l * .43), (l * .5, l * .47)], **k)

    def email(s, d, haut, bas, motif=None, cm=None, lueur=None, y=None):
        """Fond d'email sombre : degrade, ombre du rebord, reflet de verre, motif grave."""
        w = s.cadre(d)
        D, Y = d[w], s.Y[w]
        i = D < 0
        y0, y1 = (Y[i].min(), Y[i].max()) if y is None else y
        v = np.clip((Y - y0) / (y1 - y0), 0, 1)[..., None]
        C = rgb(haut) * (1 - v) + rgb(bas) * v
        C = C * (1 + .16 * s.N1[w] + .05 * s.N2[w])[..., None]
        if motif is not None:
            C = C + cl.coul(cm) * motif[w][..., None] * (.8 + .25 * s.N1[w])[..., None]
        for fx, fy, fz, col, force, por in s.feux:
            r = np.hypot(s.X[w] - fx, s.Y[w] - fy)
            C = C + cl.coul(col) * (force * .55 * np.exp(-(r / por / .62) ** 2))[..., None]
        C *= (1 - .78 * np.exp(np.minimum(D, 0) / 3.2) * (1.15 - .5 * v[..., 0]))[..., None]
        C = C + rgb("BFE4FF") * (np.exp(-((D + 1.1) / .35) ** 2) * v[..., 0] ** 2 * .22)[..., None]
        s.dessus(s.cov(D), np.clip(C, 0, 1), w)

    # --- pierre taillee
    def joyau(s, P, r, table=.54, dec=(0, -.03), seed=1, eclat=1., coeur=.9, ferme=True, ret=1.):
        """Pierre a facettes : couronne d'etoiles et de losanges autour d'une table ; la lumiere ressort en bas."""
        P = np.asarray([p[:2] for p in P], float)
        n = len(P)
        c0 = P.mean(0)
        t = c0 + (P - c0) * table + np.array(dec) * np.ptp(P, 0)
        mi = (P + np.roll(P, -1, 0)) / 2
        q = c0 + (mi - c0) * (.5 + table * .52) + np.array(dec) * np.ptp(P, 0) * .5
        tout = s.pol(P)
        w = s.cadre(tout)
        X, Y, N1 = s.X[w], s.Y[w], s.N1[w]
        al = np.random.default_rng(seed)
        taille = np.ptp(P, 0).max() / 2
        F = []
        for i in range(n):
            j, h = (i + 1) % n, (i - 1) % n
            F += [((P[i], P[j], q[i]), 0., .72), ((t[i], q[i], t[j]), .62, 1.), ((P[i], q[i], t[i], q[h]), .32, .9)]
        L = np.full(X.shape, .3, np.float32)
        E = np.zeros(X.shape, np.float32)
        for k, (f, z0, z1) in enumerate(F):
            f = np.array(f)
            c = f.mean(0)
            u = (c - c0) / taille
            nrm = np.array([u[0] * .9, u[1] * .9, .62])
            nrm /= np.linalg.norm(nrm)
            dif = float(np.clip(nrm @ np.array([-.46, -.72, .52]), -1, 1))
            fond_ = float(np.clip(nrm @ np.array([.30, .86, .30]), 0, 1))  # lumiere qui traverse
            v = .21 + .52 * max(dif, 0) ** 1.3 + .56 * fond_ ** 1.4 * coeur - .12 * max(-dif, 0) * (1 - fond_) + al.uniform(-.12, .12) + (-.10, .16, -.04)[k % 3] + .11 * (-1) ** (k // 3) * (k % 3 != 1) - .12 * max(0., u[0])
            d = cl.poly([tuple(p) for p in f], X, Y)
            g = ((X - c[0]) * u[0] + (Y - c[1]) * u[1]) / taille
            m = d < .1
            L[m] = (v + (.50, -.75, -.55)[k % 3] * g + .035 * N1)[m]
            E = np.maximum(E, np.clip(1 - np.abs(d) / .42, 0, 1) * (.35 + .65 * max(0., -u[1] * .7 - u[0] * .4 + .35)))
        # table : on voit le fond de la pierre, en etoile
        dt = cl.poly([tuple(p) for p in t], X, Y)
        ct = t.mean(0)
        a, rr = np.arctan2(Y - ct[1], X - ct[0]), np.hypot(X - ct[0], Y - ct[1]) / (taille * table)
        k = np.floor((a / (2 * math.pi) % 1) * 2 * n + .5).astype(int) % (2 * n)
        st = al.uniform(-.15, .15, 2 * n) + .13 * (-1.) ** np.arange(2 * n)
        T_ = .46 + 1.15 * st[k] * np.clip(rr * 2, 0, 1) + .24 * (Y - ct[1]) / (taille * table) + .10 * (X - ct[0]) / (taille * table) + .40 * np.exp(-(np.hypot(X - ct[0], Y - ct[1] - .40 * taille * table) / (taille * table * .55)) ** 2) * coeur + .03 * N1
        L = np.where(dt < 0, T_, L)
        E = np.maximum(E, np.clip(1 - np.abs(dt) / .5, 0, 1) * np.clip(.85 - .55 * (Y - ct[1]) / (taille * table), .2, 1.2))
        C = teinte(G[r], L * ret)
        C = C + (1 - C) * (teinte(G[r], np.array(1.02)) * (E * .55 * eclat)[..., None])
        # reflet franc de fenetre : deux bandes obliques en haut a gauche
        o = ((X - c0[0]) * .62 + (Y - c0[1]) * .78) / taille
        fx = np.clip((.045 - np.abs(o + .50)) / .012, 0, 1) + .6 * np.clip((.014 - np.abs(o + .405)) / .010, 0, 1)
        C = C + (1 - C) * (fx * seuil(-1.2, -2.4, tout[w]) * np.clip(.9 + (X - c0[0]) / taille * -1.1, 0, 1) * .34 * eclat)[..., None]
        D = tout[w]
        C *= (1 - .62 * np.exp(np.minimum(D, 0) / 1.3))[..., None]
        s.dessus(s.cov(D), np.clip(C, 0, 1), w)
        return tout

    def serti(s, d, l=3., m="or", **k):
        """Chaton autour de la pierre : levre bombee puis gorge sombre."""
        s.piece(d - l, m, profil=[(0, 0), (l * .3, l * .55), (l * .55, l * .72), (l * .8, l * .55), (l, l * .05), (99, 0)], **k)
        w = s.cadre(d)
        s.dessus(s.cov(d[w] - .35), "020308", w)

    def braise(s, x, y, r, col, op):
        """Halo rond ajoute par-dessus tout."""
        d = np.hypot(s.X - x, s.Y - y)
        w = s.cadre(d, r)
        s.eclaire(np.clip(1 - d[w] / r, 0, 1) ** 2.4 * op, col, w)

    def etincelle(s, x, y, L, col="FFFFFF", op=1., lueur=None):
        """Eclat a quatre branches."""
        if lueur:
            s.braise(x, y, L * .9, lueur, .55 * op)
        a, b = np.abs(s.X - x), np.abs(s.Y - y)
        w = s.cadre(np.maximum(a, b) - L, 1)
        a, b = a[w], b[w]
        f = np.maximum(np.clip(1 - a / L, 0, 1) ** 2 * np.clip(1 - b / (.055 * L + .2), 0, 1), np.clip(1 - b / L, 0, 1) ** 2 * np.clip(1 - a / (.055 * L + .2), 0, 1))
        s.eclaire(np.clip(f * 1.5, 0, 1) * op, col, w)

    # --- sortie
    def fin(s, nom, nettete=.35):
        z, k = s.z0, s.k_
        b = np.clip(s.bord / 1.6, 0, 1)
        q = z // k
        P = (s.P * b[..., None]).reshape(s.h * k, q, s.w * k, q, 3).mean((1, 3))
        A = (s.A * b).reshape(s.h * k, q, s.w * k, q).mean((1, 3))
        if nettete:                                                      # un soupcon de nettete, a l'interieur seulement
            i = np.clip((flou(A, 1.5) - .97) / .03, 0, 1)[..., None]
            P = np.clip(P + nettete * (P - flou(P, 1.1)) * i, 0, 1)
        a = flou(A, 2.) + 1e-4
        C = np.where((A > .02)[..., None], P / np.maximum(A, 1e-4)[..., None], np.clip(flou(P, 2.), 0, 1) / np.maximum(a, 1e-3)[..., None])
        put(nom, C, A)
        log("ecrit", nom, s.w * k, s.h * k)


# ------------------------------------------------------------------ Profils communs
REBORD = [(0, 0), (.9, 1.5), (2.0, 2.5), (3.0, 2.8), (4.2, 2.5), (5.0, 1.5), (5.7, .6), (6.6, .5), (7.4, 1.1), (8.2, 1.3), (9.0, .9), (9.6, 0), (99, 0)]


def cannelures(T, t, v, pas, prof, biais=1.6):
    """Barbes gravees d'une plume : stries obliques de part et d'autre du rachis."""
    f = (t * pas - np.abs(v) * biais) % 1
    return -prof * np.exp(-((f - .5) / .16) ** 2) * np.clip(np.abs(v) * 3 - .35, 0, 1) * np.clip((1 - t) * 5, 0, 1)


def rayons(T, x, y, n, dec=0., fin_=.16):
    """Rayons graves autour d'un point (0..1)."""
    a = np.arctan2(T.Y - y, T.X - x) + math.radians(dec)
    f = np.abs((a / (2 * math.pi) * n) % 1 - .5) * 2 * math.pi / n * np.hypot(T.X - x, T.Y - y)
    return np.clip(1 - f / fin_ / 2, 0, 1)


def perle(T, x, y, r, m="or", U=None, **k):
    """Petite boule de metal."""
    d = np.hypot((T.X if U is None else U) - x, T.Y - y) - r
    T.piece(d, m, profil=[(0, 0), (r * .15, r * .52), (r * .4, r * .80), (r * .7, r * .95), (r, r)], brosse=.3, **k)


def petite(T, x, y, rx, ry, r, m="or", l=1.8, lueur=.5, U=None, n=6, seed=3):
    """Petite pierre sertie, des deux cotes si x n'est pas au milieu."""
    for sx in ((1,) if abs(x - T.w / 2) < .1 else (1, -1)):
        cx = T.w / 2 + sx * (x - T.w / 2)
        an = [-90 + i * 360 / n for i in range(n)]
        P = [(cx + rx * math.cos(math.radians(a)), y + ry * math.sin(math.radians(a))) for a in an]
        d = T.pol(P)
        if lueur:
            T.braise(cx, y, max(rx, ry) * 2.6, teinte(G[r], np.array(.72)), lueur * .6)
        T.serti(d, l, m, ombre=(3, .6, 1.2))
        T.joyau(P, r, seed=seed, table=.46)


def couronne(T, cy, m="or", r="ambre", e=1., dos="vieil", ton=.05):
    """Couronne vue de face : muraille a cinq pointes taillee d'une piece, perles, bandeau courbe a pierres. cy : bas du bandeau au milieu."""
    U, V = T.U / e, (T.Y - cy) / e
    F = [(0, -52), (13, -34), (13, -60, 1), (24, -34), (38, -34), (38, -56, 1), (44, -30), (44, 0), (0, 0)]      # pointes arriere
    T.piece(T.pol([(-p[0], p[1]) for p in lisse(F[1:7], 6)][::-1] + lisse(F[1:7], 6) + [(44, 0), (-44, 0)], U, V) * e, dos, ton=-.20)
    c = lisse([(0, -73, 1), (4.2, -52), (12, -31, 1), (19.5, -44), (27, -65, 1), (30.5, -46), (37.5, -30, 1), (47, -44), (60, -62, 1), (56, -36), (51, -10)], 7)
    d = T.pol([(-x, y) for x, y in c[::-1][:-1]] + c, U, V)
    T.piece(d * e, m, h=1.6 * np.exp(-(T.ruban([(0, -66), (0, -20)], [(0, 1), (1, 1)], 3, U, V)[0] / 1.4) ** 2) * 0, ton=ton, ombre=(4, .7, 1.5))
    for x, y, k in ((0, -76, 5.0), (27.4, -68, 3.9), (61.5, -64.5, 3.9)):
        d = np.hypot(U - x, V - y) - k
        T.piece(d * e, m, profil=[(0, 0), (.6, 1.5), (1.6, 2.6), (2.8, 3.3), (5, 3.7)], brosse=.3, ton=ton - .14)
    b = np.maximum(np.abs(V + 9 + U * U * .0032) - 9, U - 54 + V * .22)
    T.piece(b * e, m, profil=[(0, 0), (.9, 1.7), (1.9, 2.2), (3.0, 1.7), (3.6, .4), (4.2, .2), (99, .2)], ton=ton)
    for x, rx, ry in ((0, 6.0, 7.2), (26, 4.2, 5.2), (45, 3.2, 4.2)):
        petite(T, T.w / 2 + x * e, cy - (9 + x * x * .0032) * e, rx * e, ry * e, r, m, 1.7 * e, .5, seed=5 + x)


CORNE = [(0, 0), (.10, .42), (.34, .92), (.50, 1), (.72, .72), (.90, .30), (1, .02)]


def griffes(T, x, y, A, m="or", L=17, w=11, **k):
    """Griffes autour de la pierre. A : (angle, distance)."""
    for a, r in A:
        gx, gy = x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))
        T.piece(T.plume(gx, gy, a, L, w, 0, bout=1.6, pied=.9)[0], m, sens=a, **k)


def aile(T, de, a_, n, c=-.12, m="or", coeur=None, marge=2.4, barbes=8, prof=.5, bout=2.3, ton=0., dton=0., bosse_L=0., pied=.42, profil=None, **k):
    """Rangee de plumes, de la plus basse a la plus haute. de, a_ : (x depuis l'axe, y, angle, longueur, largeur)."""
    for i in range(n):
        f = i / max(1, n - 1)
        x, y, a, L, w = [p + (q - p) * f for p, q in zip(de, a_)]
        L += bosse_L * math.sin(math.pi * f)
        d, t, v = T.plume(x, y, a, L, w, c, bout=bout, pied=pied, U=T.U)
        h = (cannelures(T, t, v, barbes, prof) if barbes else 0) - .9 * np.exp(-(v / .07) ** 2) * (t < .93)
        T.piece(d, m, h=h, sens=a, ton=ton + dton * f, profil=profil or [(0, 0), (1.2, 1.6), (4, 3.4), (30, 10)], **k)
        if coeur:
            T.piece(d + marge, coeur, h=h, sens=a, ton=ton + dton * f, ombre=None, contour=.5, profil=[(0, 0), (.6, -.3), (1.4, .7), (5, 2.2), (30, 6)])


GOUGE = [(0, 0), (1.2, 1.7), (3, 2.7), (7, 4.4), (12, 7.6), (18, 12.5), (30, 23)]
PIQUE = [(0, .50), (.10, .62), (.30, 1), (.36, .98), (1, 0)]
EPEE = [(0, .74), (.10, .80), (.70, 1), (1, 0)]


def droit(T, x, y, a, L, w, prof=PIQUE, U=None):
    """Fer droit, contour exact et pointe nette : distance, position (0..1), travers (-1..1)."""
    e = math.radians(a)
    U = T.X if U is None else U
    A, B = (U - x) * math.cos(e) + (T.Y - y) * math.sin(e), -(U - x) * math.sin(e) + (T.Y - y) * math.cos(e)
    P = [(p * L, -q * w / 2) for p, q in prof] + [(p * L, q * w / 2) for p, q in prof[::-1] if q > 0]
    d, t = T.pol(P, A, B), np.clip(A / L, 0, 1)
    return d, t, B / np.maximum(np.interp(t, *zip(*prof)) * w / 2, .3)


def pique(T, y, L, w, m, h=None, **k):
    """Fer de lance dresse, dans l'axe."""
    d, t, v = droit(T, T.w / 2, y, -90, L, w)
    T.piece(d, m, sens=-90, h=h, profil=[(0, 0), (1.2, 1.5), (30, 24)], **k)
    return d, t, v

def lames(T, L_, m, prof=CORNE, gorge=.5, sens=-60, **k):
    """Lames courbes : (points depuis l'axe, largeur, ton)."""
    for P, w, to in L_:
        d, t, v = T.ruban(lisse(P, 18), prof, w, T.U)
        h = -1.1 * np.exp(-((np.abs(v) - gorge) / .07) ** 2) * np.clip((.84 - t) * 6, 0, 1) * np.clip(t * 6 - 1, 0, 1) if gorge else None
        T.piece(d, m, h=h, sens=sens, ton=to, brosse=.4, profil=GOUGE, **k)


def martele(T, pas, prof, seed=1):
    """Coups de marteau : cuvettes serrees, aretes vives entre elles."""
    al = np.random.default_rng(seed)
    nx, ny = int(T.w / pas) + 3, int(T.h / pas) + 3
    jx, jy = al.uniform(.12, .88, (ny, nx)).astype(np.float32), al.uniform(.12, .88, (ny, nx)).astype(np.float32)
    gx, gy = T.X / pas + 1, T.Y / pas + 1
    ix, iy = gx.astype(int), gy.astype(int)
    F = np.full(T.X.shape, 9., np.float32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            i, j = np.clip(ix + a, 0, nx - 1), np.clip(iy + b, 0, ny - 1)
            np.minimum(F, (gx - i - jx[j, i]) ** 2 + (gy - j - jy[j, i]) ** 2, out=F)
    return F * prof


def fente(T, P, w, fond=True):
    """Fissure : trait brise, sombre, une levre claire."""
    n = len(P)
    d = T.trait(P, [w] + [w * (1 - .75 * i / n) for i in range(1, n - 1)] + [.1])
    i = T.A > .5
    T.eclaire(T.cov(np.concatenate([d[:1].repeat(T.z0, 0), d[:-T.z0]], 0) - .1) * i * .28, "C8CCD0")
    T.dessus(T.cov(d) * i * .94, "050506")


def cristal(T, x, y, a, L, w, r="diamant", ton=0., seed=1):
    """Prisme de cristal pointu : trois pans en long, deux pans de pointe."""
    al = np.random.default_rng(seed)
    e = math.radians(a)
    A, B = (T.X - x) * math.cos(e) + (T.Y - y) * math.sin(e), -(T.X - x) * math.sin(e) + (T.Y - y) * math.cos(e)
    ep, k, b0, b1 = L * al.uniform(.70, .78), al.uniform(-.12, .12) * w, -.17 * w, .20 * w
    P = [(0, -.36 * w), (ep - .10 * L, -.5 * w), (L, k), (ep, .5 * w), (0, .38 * w)]
    d = T.pol(P, A, B)
    c = T.cadre(d, 7)
    o = np.clip(1 - np.maximum(d[c], 0) / 5.5, 0, 1) ** 1.8 * .55 * T.A[c]
    T.P[c] *= (1 - o)[..., None]
    T.dessus(np.clip(.5 - (d[c] - .9) * T.z / 2, 0, 1) * .85, "030818", c)
    nx, ny = -math.sin(e), math.cos(e)                                    # travers positif, a l'ecran
    lum = lambda s_: .5 - .5 * (nx * .5 + ny * .86) * s_                  # pan tourne vers la lumiere
    F = [([(0, -.36 * w), (ep - .10 * L, -.5 * w), (ep - .02 * L, b0), (0, b0)], .26 + .46 * lum(-1.)), ([(0, b0), (ep - .02 * L, b0), (ep + .04 * L, b1), (0, b1)], .52),
         ([(0, b1), (ep + .04 * L, b1), (ep, .5 * w), (0, .38 * w)], .20 + .46 * lum(1.)),
         ([(ep - .10 * L, -.5 * w), (L, k), (ep - .02 * L, b0)], .44 + .46 * lum(-1.)), ([(ep - .02 * L, b0), (L, k), (ep + .04 * L, b1)], .84), ([(ep + .04 * L, b1), (L, k), (ep, .5 * w)], .36 + .46 * lum(1.))]
    A_, B_, N1, N2, BR = A[c], B[c], T.N1[c], T.N2[c], T.tex(T.B, c, a)
    C, E = np.zeros(A_.shape + (3,), np.float32), np.zeros(A_.shape, np.float32)
    for q, v in F:
        dq = cl.poly(q, A_, B_)
        g = np.clip(A_ / L, 0, 1)
        Lm = .06 + (v - .06) * 1.12 + ton + .46 * (g - .62) + .022 * N1 + .012 * BR + .20 * np.exp(-((A_ - L * (.40 + .1 * math.sin(seed)) + B_ * .7) / 1.1) ** 2) + .10 * np.exp(-((A_ - L * .56 - B_ * .5) / 3.5) ** 2)
        i = dq < .1
        C[i] = teinte(G[r], Lm[i])
        E = np.maximum(E, np.clip(1 - np.abs(dq) / .5, 0, 1))
    C = C + (1 - C) * rgb("EAF6FF") * (E * np.clip(.45 + .30 * N1, .12, .9) * (.35 + .65 * np.clip(A_ / L, 0, 1)))[..., None]
    T.dessus(T.cov(d[c]), np.clip(C, 0, 1), c)


def ecu(T, P, m, haut, bas, foyer=None, trait_="C07A2C", m2=None, rayon=36, profil=REBORD, **k):
    """Ecu : rebord moulure, email, rayons graves vers la pierre, filet interieur."""
    d = T.pol(P)
    T.piece(d, m, profil=profil, **k)
    T.email(d + 10.2, haut, bas, rayons(T, *foyer, rayon) if foyer else None, trait_)
    if m2:
        T.jonc(d, 13.4, 1.8, m2)
    return d


# ------------------------------------------------------------------ Les dix paliers
def rang0():
    """Fer : plaque brute, ebrechee, rouillee, pierre morte."""
    T = Relief(seed=300)
    U = T.U
    ec = T.pol(miroir(lisse([(128, 48, 1), (160, 50), (200, 44, 1), (206, 92), (198, 146), (170, 194), (128, 226, 1)], 10)))
    for P in ([(206, 30), (176, 40), (184, 58), (194, 62), (214, 76)], [(40, 118), (62, 126), (58, 138), (68, 146), (50, 158), (40, 150)], [(188, 164), (176, 168), (180, 180), (166, 184), (190, 206), (204, 172)],
              [(108, 40), (114, 58), (122, 54), (126, 40)], [(76, 40), (82, 53), (88, 40)], [(118, 236), (124, 214), (134, 220), (140, 240)]):   # eclats perdus
        ec = np.maximum(ec, -T.pol(P))
    ma = martele(T, 15, 2.2, 3)
    T.piece(ec, "fer", profil=[(0, 0), (.8, 1.3), (1.8, 2.0), (3, 2.2), (99, 2.4)], h=ma * .6 - .10 * T.N3, rouille=.34, ton=-.06, bosse=1.)
    ce = np.maximum(ec + 5, -(ec + 17))                                 # cerclage rapporte
    T.piece(ce, "fer", profil=[(0, 0), (.9, 1.6), (2, 2.3), (99, 2.5)], h=ma * .8, rouille=.16, ton=.10, bosse=1.)
    for x, y in ((52, 66), (60, 122), (42, 172), (12, 200), (22, 62)):   # clous
        for sx in (1, -1):
            if (x, sx) in ((52, 1), (60, -1)):
                continue
            perle(T, 128 + sx * x, y, 4.6, "fer", rouille=.22, ton=.10, ombre=(4, .8, 1.4))
    P = [(128, 88), (152, 104), (155, 134), (128, 172), (101, 134), (104, 104)]
    g = T.pol(P)
    T.piece(g - 7, "fer", profil=[(0, 0), (1, 1.9), (3, 3.2), (5, 2.8), (7, .2), (99, 0)], h=ma * .5, rouille=.12, ton=.12, bosse=1.)
    T.dessus(T.cov(g - .5), "030304")
    T.joyau(P, "morte", seed=9, eclat=.25, coeur=.25)
    fente(T, [(119, 84), (124, 104), (117, 118), (131, 131), (126, 146), (138, 160), (136, 180), (148, 196)], 3.2)
    fente(T, [(131, 131), (143, 126), (150, 112)], 1.8)
    fente(T, [(74, 58), (84, 82), (78, 98), (90, 112)], 2.6)
    fente(T, [(84, 82), (96, 88), (99, 98)], 1.4)
    T.fin("T_UI_Rang0")


def rang1():
    """Bronze : ecu martele a epaules pointues, deux epieux courts, pierre de braise."""
    T = Relief(seed=301)
    U = T.U
    ma = martele(T, 12, 3.0, 5)
    T.feux = [(128, 130, 20, "FF6A1E", .75, 40)]
    lames(T, [([(30, 208), (56, 206), (80, 196), (100, 176)], 22, -.06), ([(40, 186), (66, 180), (90, 164), (112, 138)], 26, .0)], "bronze", gorge=0)
    pique(T, 84, 66, 32, "bronze", h=ma * .35)
    ec = T.pol(miroir(lisse([(128, 60, 1), (150, 64), (174, 56), (222, 30, 1), (206, 66), (198, 116), (174, 178), (128, 228, 1)], 10)))
    T.piece(ec, "bronze", profil=REBORD[:6] + [(6.5, .4), (99, .4)], h=ma * .28)
    T.piece(ec + 9.5, "bronze", profil=[(0, 0), (1.4, 1.4), (30, 7)], h=ma * 1.15, ton=-.13, ombre=None, contour=.7)
    for x, y in ((64, 66), (60, 128), (30, 186)):
        for sx in (1, -1):
            perle(T, 128 + sx * x, y, 4.4, "bronze", ton=.06, ombre=(4, .8, 1.4))
    P = [(128, 92), (156, 108), (156, 144), (128, 172), (100, 144), (100, 108)]
    g = T.pol(P)
    griffes(T, 128, 130, ((-90, 38), (90, 42), (0, 30), (180, 30)), "bronze", 19, 15)
    T.serti(g, 7, "bronze", h=ma * .4)
    T.joyau(P, "braise", seed=2, coeur=.8, ret=.92)
    T.braise(128, 138, 34, "FF7A20", .14)
    T.fin("T_UI_Rang1")


def rang2():
    """Argent : ecu elance, petites ailes, pierre de glace."""
    T = Relief(seed=302, ech=1.02)
    T.feux = [(128, 134, 20, "9AD4FF", .7, 42)]
    aile(T, (12, 202, 68, 44, 19), (22, 190, 48, 44, 20), 2, c=-.10, m="argent", barbes=6, ton=-.10)
    aile(T, (28, 174, 30, 46, 22), (32, 106, -46, 84, 30), 5, m="argent", barbes=8, ton=-.07, dton=.04, bosse_L=5)
    aile(T, (28, 154, 18, 38, 19), (34, 102, -44, 54, 24), 4, m="argent", barbes=6, ton=.04)
    pique(T, 80, 64, 26, "argent")
    lames(T, [([(6, 80), (16, 63), (30, 53), (48, 52)], 14, 0)], "argent", gorge=0)
    ecu(T, miroir(lisse([(128, 60, 1), (146, 74), (174, 76, 1), (177, 116), (166, 164), (128, 236, 1)], 12)), "argent", "1E3A54", "081420", (128, 134), "7FA8C4", "argent", 32)
    P = [(128, 96), (147, 112), (151, 136), (128, 188), (105, 136), (109, 112)]
    g = T.pol(P)
    griffes(T, 128, 136, ((20, 22), (160, 22), (90, 48)), "argent", 15, 10)
    T.serti(g, 4.2, "argent")
    T.joyau(P, "glace", seed=6)
    petite(T, 128, 66, 5, 6.4, "glace", "argent", 2.2)
    T.braise(128, 146, 34, "A8DCFF", .14)
    T.etincelle(116, 114, 10, lueur="D8F2FF")
    T.fin("T_UI_Rang2")

def rang3():
    """Or : ecu plein, grande couronne, deux paires de cornes d'or qui l'enserrent."""
    T = Relief(seed=303)
    U, V = T.U, T.Y
    T.feux = [(128, 150, 22, "FFA41E", 1.0, 44), (128, 72, 8, "FFB02A", .5, 16)]
    for P, w, m, to in (([(4, 236), (46, 236), (82, 220), (112, 188)], 20, "vieil", -.03), ([(8, 238), (58, 224), (96, 184), (107, 132), (119, 82)], 34, "or", -.02), ([(16, 226), (56, 196), (78, 152), (80, 116), (93, 84)], 24, "or", .03)):
        d, t, v = T.ruban(lisse(P, 18), CORNE, w, U)
        T.piece(d, m, h=-1.2 * np.exp(-((np.abs(v) - .62) / .06) ** 2) * np.clip((.84 - t) * 6, 0, 1) * np.clip(t * 6 - 1, 0, 1), sens=-60, ton=to, brosse=.3, profil=GOUGE)
    ecu = miroir(lisse([(128, 80, 1), (152, 88), (184, 80, 1), (191, 116), (184, 164), (162, 206), (128, 246, 1)], 12))
    d = T.pol(ecu)
    T.piece(d, "or", profil=REBORD)
    T.email(d + 10.2, "6A2C06", "220A02", rayons(T, 128, 150, 36), "C07A2C")
    T.jonc(d, 13.4, 1.8, "or")
    P = [(128, 107), (149, 120), (156, 147), (128, 206), (100, 147), (107, 120)]
    g = T.pol(P)
    griffes(T, 128, 152, ((90, 52), (18, 27), (162, 27), (-42, 33), (-138, 33)))
    T.serti(g, 4.4, "or")
    T.joyau(P, "ambre", seed=4)
    couronne(T, 90)
    T.braise(128, 158, 36, "FF9A1A", .16)
    T.etincelle(115, 125, 12, lueur="FFE0A0")
    T.fin("T_UI_Rang3")

LAME = [(0, .7), (.10, .80), (.66, 1), (.80, .84), (1, 0)]


def rang4():
    """Platine : losange d'acier pale et sarcelle, larges lames rayonnantes."""
    T = Relief(seed=304, ech=.97)
    T.feux = [(128, 134, 22, "18E0CC", .95, 48)]

    def epee(x, y, a, L, w, to, m="platine", feu=True):
        d, t, v = droit(T, x, y, a, L, w, EPEE, T.U)
        T.piece(d, m, h=-(2.6 if feu else 0) * np.exp(-(v / .16) ** 4) * np.clip((.66 - t) * 9, 0, 1), sens=a, ton=to, profil=[(0, 0), (1.2, 1.4), (30, 26)])
        if feu:
            T.eclaire(T.cov(np.maximum(np.abs(v) * w / 2 - 1.0, np.maximum(d + 2, (t - .64) * L))) * .85, "2CE8D4")
    for x, y, a, L, w, to in ((16, 188, 66, 62, 15, -.12), (28, 158, 25, 76, 16, -.10), (28, 116, -20, 92, 16, -.06), (16, 92, -66, 96, 16, -.04)):
        epee(x, y, a, L, w, to, "vieil", False)
    for x, y, a, L, w, to in ((20, 176, 47, 92, 27, -.05), (24, 138, 3, 104, 31, .0), (20, 100, -44, 126, 32, .05)):
        epee(x, y, a, L, w, to)
    pique(T, 84, 84, 34, "platine")
    ecu(T, miroir([(128, 42), (176, 92), (170, 150), (128, 248)]), "platine", "06464A", "02161A", (128, 134), "3FB8AC", "vieil", 32, ton=.03)
    P = [(128, 84), (152, 112), (150, 142), (128, 198), (106, 142), (104, 112)]
    g = T.pol(P)
    griffes(T, 128, 134, ((0, 25), (180, 25)), "platine", 16, 12)
    T.serti(g, 4.2, "platine", ton=.04)
    T.joyau(P, "lagon", seed=11)
    petite(T, 128, 62, 5.4, 8, "lagon", "vieil", 2.2, .7, n=4)
    T.braise(128, 146, 40, "20E8D0", .20)
    T.etincelle(114, 112, 12, lueur="B0FFF4")
    T.fin("T_UI_Rang4")


def feuille(T, x, y, a, L, w, c=-.08, nerv=5, m="feuille", bord="vieil", ton=0., U=None, **k):
    """Feuille de laurier : lisere d'or, limbe vert bombe, nervures fines."""
    d, t, v = T.plume(x, y, a, L, w, c, bout=2.0, pied=.14, U=U, large=.52)
    f = (t * nerv - v * v * .8) % 1
    T.piece(d, bord, sens=a, ton=ton + .02, profil=[(0, 0), (.9, 1.2), (30, 6)])
    h = -.40 * np.exp(-((f - .5) / .06) ** 2) * np.clip(np.abs(v) * 4 - .5, 0, 1) * (t < .86) + 1.2 * np.exp(-(v / .07) ** 2) * (1 - .8 * t)
    T.piece(d + 1.7, m, h=h, sens=a, ton=ton, ombre=None, contour=.5, profil=[(0, 0), (.6, -.2), (1.4, .6), (4.5, 3.0), (9, 5.0), (30, 8)], **k)

def vrille(T, x, y, a, L, k1, w=7., m="or", ton=0., tete=3.6, k0=.0, p=2.2):
    """Tige qui s'enroule en crosse, perle au bout. x depuis l'axe."""
    P = cl.ligne(x, y, a, L, k0, k1, p, 70)
    d, t, v = T.ruban(P, [(0, 1), (.6, .74), (1, .42)], w, T.U)
    T.piece(d, m, sens=a, ton=ton, profil=[(0, 0), (.8, 1.2), (2, 2.4), (5, 3.2)])
    perle(T, P[-1][0], P[-1][1], tete, m, U=T.U, ton=ton)


def rang5():
    """Emeraude : deux rameaux de laurier vert et or refermes autour d'une emeraude taillee a pans."""
    T = Relief(seed=305, ech=.96)
    U = T.U
    T.feux = [(128, 134, 22, "30F070", .85, 46)]
    R = np.array(lisse([(2, 242), (38, 236), (72, 212), (91, 172), (93, 124), (81, 78), (66, 50)], 14))
    ar = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(R, axis=0).T))])
    d, t, v = T.ruban(R, [(0, 1), (1, .5)], 8, U)
    T.piece(d, "vieil", sens=-60)

    def au(s_):
        p = [np.interp(s_ * ar[-1], ar, R[:, i]) for i in (0, 1)]
        q = [np.interp(min(1, s_ + .02) * ar[-1], ar, R[:, i]) - np.interp(max(0, s_ - .02) * ar[-1], ar, R[:, i]) for i in (0, 1)]
        return p[0], p[1], math.degrees(math.atan2(q[1], q[0]))
    x, y, a = au(.98)
    feuille(T, x, y, a - 4, 48, 27, -.04, ton=.08, U=U)
    for i, s_ in enumerate((.84, .67, .50, .33, .16)):                   # de la cime vers le pied
        x, y, a = au(s_)
        feuille(T, x, y, a - 40, 44, 26, .07, ton=-.05 - .02 * i, U=U)
        feuille(T, x, y, a + 34, 49, 30, -.09, ton=.05 - .025 * i, U=U)
        perle(T, x, y, 4.2, "or", U=U, ombre=(3, .7, 1.2))
    for a_ in (1, -1):
        P = [(128 + a_ * p[0], p[1]) for p in cl.ligne(6, 84, -58, 74, .0, .30, 2.0, 60)]
        d, t, v = T.ruban(P, [(0, 1), (.6, .72), (1, .42)], 8)
        T.piece(d, "or", profil=[(0, 0), (.8, 1.2), (2, 2.4), (5, 3.2)])
        perle(T, P[-1][0], P[-1][1], 4.4, "or")
    pique(T, 84, 64, 25, "or", ton=.03)
    ecu(T, miroir(lisse([(128, 68, 1), (150, 70), (175, 86), (185, 120), (173, 166), (128, 236, 1)], 12)), "or", "0C4A24", "03180C", (128, 134), "7FA84A", "vieil", 32)
    P = [(114, 94), (142, 94), (157, 110), (157, 154), (142, 172), (114, 172), (99, 154), (99, 110)]
    g = T.pol(P)
    griffes(T, 128, 133, ((-48, 41), (-132, 41), (48, 43), (132, 43)), "or", 14, 10)
    T.serti(g, 4.2, "or")
    T.joyau(P, "emeraude", seed=8, table=.60)
    petite(T, 128, 204, 5, 7.5, "emeraude", "or", 2, .6, n=4)
    petite(T, 128, 71, 6, 7.4, "emeraude", "or", 2.2, .6)
    T.braise(128, 142, 40, "40FF80", .16)
    T.etincelle(111, 107, 12, lueur="D0FFD8")
    T.fin("T_UI_Rang5")

def rang6():
    """Diamant : gerbe de cristaux derriere un ecu bleui a pans coupes."""
    T = Relief(seed=306, ech=.97)
    T.feux = [(128, 136, 22, "70B8FF", .95, 50)]
    al = np.random.default_rng(3)
    for x, y, a, L, w, to in ((26, 180, 34, 62, 22, -.16), (30, 160, 10, 84, 26, -.10), (30, 134, -14, 92, 30, -.05), (28, 108, -38, 100, 32, .0), (16, 92, -62, 100, 30, .04),
                              (22, 178, 56, 44, 16, -.06), (34, 146, -3, 60, 17, .06), (34, 118, -27, 62, 18, .10), (24, 96, -52, 62, 18, .12)):
        for sx in (1, -1):
            cristal(T, 128 + sx * x, y, a if sx > 0 else 180 - a, L, w * (1 if sx > 0 else .94), ton=to, seed=int(al.integers(99)))
    cristal(T, 128, 92, -90, 86, 34, ton=.08, seed=5)
    cristal(T, 117, 92, -101, 56, 18, ton=.12, seed=7)
    cristal(T, 140, 92, -80, 50, 16, ton=.10, seed=8)
    ecu(T, miroir([(128, 70), (158, 74), (184, 98), (180, 150), (156, 196), (128, 234)]), "bleui", "1C3A7C", "070F28", (128, 138), "7AA6F0", "argent", 32)
    P = [(116, 98), (140, 98), (158, 118), (158, 142), (128, 190), (98, 142), (98, 118)]
    g = T.pol(P)
    griffes(T, 128, 134, ((-90, 38), (24, 30), (156, 30)), "argent", 15, 11)
    T.serti(g, 4.2, "argent")
    T.joyau(P, "diamant", seed=14, table=.56, coeur=1.1)
    T.braise(128, 146, 44, "9CD0FF", .22)
    T.etincelle(113, 114, 15, lueur="F0FAFF")
    T.etincelle(196, 52, 8, lueur="CDE6FF")
    T.etincelle(38, 128, 7, lueur="CDE6FF")
    T.fin("T_UI_Rang6")


def rang7():
    """Maitre : grandes ailes violettes a deux rangs, ecu cornu, amethyste."""
    T = Relief(seed=307, ech=.90)
    T.feux = [(128, 132, 22, "B858FF", 1.0, 52), (128, 58, 10, "B858FF", .6, 22)]
    aile(T, (0, 200, 90, 62, 20), (30, 180, 42, 64, 21), 4, c=-.08, m="pourpre", ton=-.10)
    aile(T, (30, 168, 30, 74, 21), (36, 88, -58, 118, 26), 7, c=-.13, m="pourpre", barbes=11, ton=-.10, dton=.06, bosse_L=6)
    aile(T, (32, 152, 18, 52, 18), (38, 86, -56, 74, 21), 5, c=-.13, m="pourpre", barbes=8, ton=.03, dton=.06)
    aile(T, (30, 136, 6, 38, 16), (36, 84, -54, 46, 17), 4, c=-.12, m="argent", barbes=5, ton=-.08)
    lames(T, [([(4, 66), (18, 46), (24, 30), (18, 10)], 15, .0), ([(20, 80), (40, 62), (46, 44), (40, 24)], 14, -.02)], "argent", gorge=0)
    ecu(T, miroir(lisse([(128, 66, 1), (146, 78), (180, 66, 1), (182, 112), (170, 162), (128, 240, 1)], 12)), "argent", "3C1468", "12041F", (128, 134), "B07AE0", "pourpre", 36, ton=-.04)
    P = [(128, 88), (148, 108), (152, 134), (128, 194), (104, 134), (108, 108)]
    g = T.pol(P)
    griffes(T, 128, 134, ((-38, 28), (-142, 28), (24, 25), (156, 25), (90, 55)), "argent", 15, 10)
    T.serti(g, 4.2, "argent")
    T.joyau(P, "amethyste", seed=21)
    petite(T, 128, 60, 6.5, 9.5, "amethyste", "argent", 2.6, .8, n=4)
    T.braise(128, 146, 44, "C060FF", .22)
    T.etincelle(115, 110, 13, lueur="F0D0FF")
    T.fin("T_UI_Rang7")


def rang8():
    """Grand Maitre : ailes d'acier noir a crochets, tranchants de sang, cornes, rubis."""
    T = Relief(seed=308, ech=.89)
    U = T.U
    T.feux = [(128, 132, 22, "FF2A1E", 1.1, 54), (128, 206, 8, "FF2A1E", .5, 20)]

    def croc(x, y, a, L, w, ton=0., rouge=False):
        e = math.radians(a)
        A, B = (U - x) * math.cos(e) + (T.Y - y) * math.sin(e), -(U - x) * math.sin(e) + (T.Y - y) * math.cos(e)
        A = A - .0011 * B * np.abs(B) * 0
        P = lisse([(0, -.40 * w), (.55 * L, -.60 * w), (L, -.02 * w, 1), (.72 * L, .10 * w), (.70 * L, .62 * w, 1), (.55 * L, .20 * w), (.44 * L, .24 * w), (.38 * L, .66 * w, 1), (.24 * L, .34 * w), (0, .46 * w)], 7)
        d = T.pol(P, A, B)
        nerf = 1.6 * np.exp(-((B + .20 * w - A * .10) / 1.1) ** 2) * (A < .8 * L)
        T.piece(d, "sang", ton=ton + .04, sens=a, h=nerf if rouge else None, profil=[(0, 0), (1.2, 1.7), (4, 3.8), (30, 13)])
        if not rouge:
            T.piece(d + 2.8, "noir", ton=ton + .03, sens=a, h=nerf, ombre=None, contour=.7, profil=[(0, 0), (.5, -.4), (1.3, .9), (4, 2.9), (30, 12)])
    for i, (x, y, a, L, w) in enumerate(((8, 206, 66, 58, 26), (24, 186, 40, 88, 32), (32, 160, 14, 100, 36), (34, 134, -12, 104, 37), (32, 110, -36, 120, 38), (26, 96, -56, 112, 32))):
        croc(x, y, a, L, w, -.10 + .03 * i)
    for i, (x, y, a, L, w) in enumerate(((30, 172, 27, 56, 22), (36, 146, 1, 66, 24), (36, 120, -25, 72, 25), (30, 98, -49, 74, 24))):
        croc(x, y, a, L, w, .0 + .03 * i, True)
    for P, w, pr in (([(22, 92), (42, 74), (50, 50), (40, 18)], 27, [(0, 1), (.35, .86), (.75, .42), (1, .0)]),):   # cornes annelees
        d, t, v = T.ruban(lisse(P, 18), pr, w, U)
        an = -.9 * np.exp(-((((t * 11 + .25 * v * v) % 1) - .5) / .13) ** 2) * (t < .66) * (t > .12)
        T.piece(d, "noir", h=an, ton=.17, profil=[(0, 0), (1, 1.6), (4, 5), (9, 8), (30, 14)])
    pique(T, 92, 74, 30, "sang", ton=.02)
    d = T.pol(miroir([(128, 82), (152, 74), (188, 60), (181, 104), (190, 130), (166, 180), (128, 246)]))
    T.piece(d, "sang", profil=[(0, 0), (1.2, 1.6), (30, 20)], ton=.04)
    T.piece(d + 3, "noir", profil=REBORD, ombre=None, contour=.6, ton=.05)
    T.email(d + 13, "4A060A", "120104", rayons(T, 128, 134, 30), "C23020")
    P = [(128, 94), (150, 104), (158, 126), (128, 198), (98, 126), (106, 104)]
    g = T.pol(P)
    griffes(T, 128, 134, ((-90, 38), (12, 26), (168, 26), (-34, 33), (-146, 33), (90, 57)), "noir", 18, 12, ton=.10)
    T.serti(g, 4.6, "noir", ton=.12)
    T.joyau(P, "rubis", seed=33)
    petite(T, 128, 78, 6, 9.5, "rubis", "noir", 2.6, .9, n=4)
    petite(T, 183, 124, 4.4, 6.6, "rubis", "noir", 2, .7, n=4)
    T.braise(128, 142, 46, "FF3020", .24)
    T.etincelle(113, 110, 13, lueur="FFD0C0")
    T.fin("T_UI_Rang8")

def rang9():
    """Challenger : soleil d'or, trois rangs d'ailes, couronne, grand saphir."""
    T = Relief(seed=309, ech=.92)
    U = T.U
    T.feux = [(128, 142, 24, "2A9CFF", 1.0, 52), (128, 66, 8, "2A9CFF", .5, 18)]
    r = np.hypot(T.X - 128, T.Y - 128)
    T.halo(r - 92, 36, "2E8CFF", .55, p=1.5)
    for n, a0, L, w, r0, m, to in ((24, 7.5, 34, 10, 82, "vieil", -.05), (24, 0, 48, 13, 80, "or", .0)):     # rayons du soleil
        u, v = T.tourne(128, 128, n, a0)
        T.piece(T.lame(r0, 0, 0, L * 1.0, w, u, v), m, ton=to, ombre=None)
    T.piece(np.abs(r - 86) - 9, "or", profil=[(0, 0), (1, 1.8), (2.4, 2.6), (3.8, 1.6), (4.4, .3), (9, .3)])
    T.email(np.abs(r - 86) - 4.6, "0C3E96", "041640")
    u, v = T.tourne(128, 128, 48)
    T.dessus(T.cov(T.losange(86, 0, 1.4, 1.4, u, v)) * .9, "9CDCFF")
    aile(T, (12, 212, 66, 42, 17), (30, 188, 36, 58, 19), 2, m="or", coeur="azur", ton=-.06)
    aile(T, (30, 178, 28, 74, 21), (36, 98, -54, 120, 26), 7, c=-.13, m="or", coeur="azur", barbes=11, ton=-.05, dton=.06, bosse_L=5)
    aile(T, (32, 160, 16, 54, 18), (38, 96, -52, 78, 21), 5, c=-.13, m="or", barbes=8, ton=-.02, dton=.06)
    aile(T, (32, 144, 4, 38, 16), (38, 94, -50, 48, 17), 4, c=-.12, m="or", coeur="azur", barbes=5, ton=.06)
    ecu(T, miroir(lisse([(128, 80, 1), (150, 88), (182, 82, 1), (188, 120), (178, 168), (160, 204), (128, 246, 1)], 12)), "or", "0E3C98", "04102E", (128, 146), "5CA8F0", "or", 36, ton=.03)
    P = [(128, 102), (152, 116), (158, 144), (128, 204), (98, 144), (104, 116)]
    g = T.pol(P)
    griffes(T, 128, 148, ((90, 54), (18, 28), (162, 28), (-40, 34), (-140, 34)), "or", ton=.05)
    T.serti(g, 4.6, "or", ton=.05)
    T.joyau(P, "saphir", seed=41, coeur=1.1)
    couronne(T, 90, "or", "saphir", .92, ton=.08)
    T.braise(128, 154, 52, "3CA8FF", .28)
    T.etincelle(114, 122, 17, lueur="E0F6FF")
    T.etincelle(128, 22, 10, lueur="FFF0C0")
    T.etincelle(222, 66, 8, lueur="FFF0C0")
    T.etincelle(36, 80, 7, lueur="CFEFFF")
    T.fin("T_UI_Rang9")


def rangN():
    """Pas encore classe : l'ecu commun, eteint, chaton vide."""
    T = Relief(seed=320, ech=1.06)
    ecu(T, miroir(lisse([(128, 54, 1), (150, 64), (184, 58, 1), (190, 98), (180, 148), (158, 192), (128, 228, 1)], 12)), "eteint", "10161E", "06090E", (128, 128), "26313C", "eteint", 32, ton=.0)
    P = [(128, 90), (149, 104), (155, 130), (128, 182), (101, 130), (107, 104)]
    g = T.pol(P)
    griffes(T, 128, 130, ((90, 49), (18, 26), (162, 26), (-42, 32), (-138, 32)), "eteint", 15, 10, ton=-.04)
    T.serti(g, 4.4, "eteint", ton=.0)
    w = T.cadre(g)                                                       # logement vide : creux sombre, fond eclaire en bas
    D = g[w]
    C = rgb("0B1016") * (1 + .2 * T.N1[w])[..., None] + rgb("38485A") * (np.clip((T.Y[w] - 150) / 40, 0, 1) * np.exp(np.minimum(D, 0) / 5) * .5)[..., None]
    C *= (1 - .85 * np.exp(np.minimum(D, 0) / 5) * np.clip((165 - T.Y[w]) / 60, 0, 1))[..., None]
    T.dessus(T.cov(D), np.clip(C, 0, 1), w)
    T.fin("T_UI_RangN")

# ------------------------------------------------------------------ Honneur
def rameau(T, r, a0, a1, n, L, w, m="or", bord="vieil", tige="vieil", ton=0., cote=0, manque=(), graines=None):
    """Deux rameaux en arc autour du medaillon, du pied (a0) vers la cime (a1). cote : 1, un seul cote. manque : feuilles perdues."""
    for sx in ((1, -1) if not cote else (cote,)):
        U = 128 + sx * (T.X - 128)
        an = np.linspace(a0, a1, 40)
        P = np.stack(polaire(128, 128, r, an), 1)
        d, t, v = T.ruban(P, [(0, 1), (1, .5)], 6.5, U)
        T.piece(np.where(U > 127.5, d, 1e3), tige, sens=-60, ton=ton)
        for i in range(n - 1, -1, -1):
            q = a0 + (a1 - a0) * (i + .55) / n
            x, y = polaire(128, 128, r, q)
            if (sx, i) not in manque:
                feuille(T, x, y, q - 90 + 36, L * (1 - .10 * i / n), w, -.08, 4, m, bord, ton, U)
            if (sx, -i - 1) not in manque:
                feuille(T, x, y, q - 90 - 34, L * .80, w * .86, .07, 4, m, bord, ton - .06, U)
            if graines:
                perle(T, *polaire(128, 128, r, q), 4.4, graines, U=U, ombre=(3, .7, 1.2))
        x, y = polaire(128, 128, r, a1)
        if (sx, 99) not in manque:
            feuille(T, x, y, a1 - 94, L * .92, w * .86, -.03, 4, m, bord, ton + .03, U)


def honneur(n):
    T = Relief(seed=340 + n, sortie=1, ech=(1.24, 1.22, 1.06, 1.0, .96, .93)[n])
    m, m2, r = (("fer", "fer", "morte"), ("bronze", "vieil", "lagon"), ("vieil", "vieil", "lagon"), ("or", "vieil", "lagon"), ("or", "or", "lagon"), ("or", "or", "lagon"))[n]
    f = (0, .30, .55, .8, 1.0, 1.25)[n]                                   # ardeur de la pierre
    if f:
        T.feux = [(128, 128, 20, "14E0CC", f, 46)]
    rr = np.hypot(T.X - 128, T.Y - 128)
    d = rr - 66
    if n >= 4:                                                           # rayons
        k = 16
        if n == 5:
            T.halo(rr - 84, 50, "18D8C8", .72, p=1.5)
            u, v = T.tourne(128, 128, k, 180 / k)
            T.piece(T.lame(60, 0, 0, 66, 21, u, v), "sarcelle", ombre=None, ton=.08)
        u, v = T.tourne(128, 128, k)
        T.piece(T.lame(60, 0, 0, 60 if n == 5 else 50, 20 if n == 5 else 17, u, v), "or" if n == 5 else "vieil", ton=0 if n == 5 else -.10, ombre=None)
    if n == 0:
        rameau(T, 78, 91, 20, 3, 30, 17, "fer", "fer", "fer", -.06, manque=((1, 0), (1, 2), (1, -1), (1, 99), (-1, 1), (-1, -2), (-1, -3), (1, -3)))
        br = [(168, 40), (156, 66), (166, 74), (158, 88), (182, 84), (206, 60)]
        d = np.maximum(d, -T.pol(br))
    if n == 1:
        rameau(T, 77, 91, 40, 2, 34, 20, "bronze", "vieil", "bronze", ton=-.02)
    if n == 2:
        rameau(T, 77, 91, 8, 3, 38, 23, "vieil", "vieil", ton=.0)
    if n == 3:
        rameau(T, 79, 91, -38, 5, 38, 23, "or", "vieil", ton=.0)
    if n == 4:
        rameau(T, 79, 91, -46, 5, 42, 25, "or", "vieil", ton=.04, graines="sarcelle")
    if n == 5:
        rameau(T, 81, 91, -50, 5, 46, 27, "or", "or", "or", ton=.07, graines="sarcelle")
    ma = martele(T, 13, 2.4, 6) if n < 2 else None
    T.piece(d, m, profil=[(0, 0), (1.2, 2.2), (3, 3.8), (5, 4.2), (7.4, 3.7), (9, 2.0), (10, .8), (11.4, .6), (12.6, 1.6), (14, 1.9), (15.4, 1.2), (16.2, 0), (99, 0)],
            h=None if ma is None else ma * .32, rouille=.26 if n == 0 else 0., ton=-.04 if n == 0 else 0.)
    if n >= 3:                                                           # torsade sur l'anneau
        u, v = T.tourne(128, 128, 40)
        T.piece(np.maximum(np.abs(u - 60.6) - 2.4, np.abs(v + (u - 60.6) * .8) - 3.0), m2, ombre=None, contour=.5, ton=.06)
    e = d + 16.4
    T.email(e, *(("22242A", "0C0E12") if n == 0 else ("0A3A40", "03161C") if n < 4 else ("0A5A5E", "042228")), rayons(T, 128, 128, 32), "3A3C40" if n == 0 else "4FA8A0")
    R = 30 if n < 4 else 32
    P = [(128 + R * math.cos(math.radians(a)), 128 + R * 1.10 * math.sin(math.radians(a))) for a in range(-90, 270, 45)]
    g = T.pol(P)
    griffes(T, 128, 128, [(a, R + 5) for a in ((0, 90, 180, -90) if n < 5 else range(-90, 270, 45))], m if n else "fer", 14, 11, ton=.04)
    T.serti(g, 4.2, m if n else "fer", ton=.04)
    T.joyau(P, r, seed=5 + n, coeur=.6 + .5 * f, eclat=.3 + .7 * min(f, 1), ret=(.8, .74, .9, 1, 1.05, 1.12)[n])
    if n == 0:
        fente(T, [(166, 74), (150, 92), (154, 106), (136, 118), (140, 134), (122, 146), (118, 166), (100, 182)], 4.2)
        fente(T, [(136, 118), (120, 112), (108, 98)], 2.4)
        fente(T, [(122, 146), (106, 142), (92, 148)], 1.8)
    if n >= 4:                                                           # cimier
        pique(T, 72, 54 if n == 5 else 44, 26, "or", ton=.05)
        lames(T, [([(6, 68), (18, 50), (32, 40), (44, 42)], 13, .04)], "or", gorge=0)
        petite(T, 128, 62, 7, 9, "lagon", "or", 2.6, .8)
    elif n:
        petite(T, 128, 66, 5.4, 7, "lagon", m, 2.4, .5)
    if f:
        T.braise(128, 132, 36 + 6 * n, "20F0DC", .08 + .05 * n)
    if n >= 3:
        T.etincelle(114, 112, 9 + 2.4 * n, lueur="C8FFF6")
    if n == 5:
        T.etincelle(196, 60, 13, lueur="FFF0C0")
        T.etincelle(58, 78, 10, lueur="C8FFF6")
        T.etincelle(128, 16, 13, lueur="FFF0C0")
    T.fin("T_UI_Hon%d" % n)


for _n in range(6):
    globals()["hon%d" % _n] = lambda n=_n: honneur(n)


# ------------------------------------------------------------------ Cadre de connexion
def porte():
    """Panneau vertical : fronton ouvrage, montants fins, pied discret, interieur sombre et vide."""
    T = Relief(620, 980, 360, z=max(2, int(os.environ.get("RANGS_Z", 8)) // 2), sortie=1)
    U, V, cx = T.U, T.Y, 310
    T.feux = [(310, 106, 20, "0AC8B9", .8, 46)]
    demi = [(310, 112), (400, 112), (424, 136), (554, 136), (578, 160), (578, 900), (554, 924), (396, 924), (376, 944), (310, 944)]
    d = T.pol(miroir(demi, 310))
    T.ombre(d, 26, .55, 8)
    T.fond(d, "0B1A2C", "040A14", "0397AB", .16, 10, use=.55, op=.95, bas_=.4)
    T.eclaire(T.cov(d + 14) * np.exp(-(U / 210) ** 2 - ((V - 130) / 120) ** 2) * .10, "0E7C8C")
    # montants : gros filet d'or, gorge, filet de bronze
    T.dessus(T.cov(np.abs(d + 7) - 7) * .85, "02070E")
    T.jonc(d, 0, 5.4, "or", sens=90)
    T.jonc(d, 10.6, 2.2, "vieil", ombre=(3, .6, 1))
    # coins : equerres effilees et clous
    for y, g in ((V, 1), (1064 - V, -1)):
        lames_ = (((546, 136), 180, 118, 9), ((578, 168), 90, 150, 9))
        for (x, yy), a, L, w in lames_:
            if g < 0 and a == 180:
                L = 96
            T.piece(T.lame(x - 310, yy, a, L, w, U, y), "or", ombre=(4, .6, 2), ton=.02)
        for (x, yy), a, L, w, c in (((556, 158), 197, 74, 9, .10), ((556, 158), 73, 74, 9, -.10)):
            T.piece(T.lame(x - 310, yy, a, L, w, U, y, c=c), "vieil", ombre=(4, .6, 2))
        dd = T.losange(256, 148, 11, 13, U, y)
        T.piece(dd - 2, "or", ombre=(5, .7, 2))
    for sx in (1, -1):
        for y in (148, 916):
            Q = [(310 + sx * 256, y - 9), (310 + sx * 256 + 7, y), (310 + sx * 256, y + 9), (310 + sx * 256 - 7, y)]
            T.joyau(Q, "lagon", seed=3, table=.4)
            T.braise(310 + sx * 256, y, 20, "14E0CC", .30)
    for y in (530,):                                                     # clou a mi-hauteur
        T.piece(T.lame(265.5, y - 46, 90, 92, 8, U), "or", ombre=(4, .6, 1.5))
        T.piece(T.losange(265.5, y, 7.5, 11, U), "or", ombre=(4, .7, 1.5), ton=.05)
    # fronton : ailes couchees, plumes courtes, medaillon a la lune
    aile2 = [((24, 100), 6, 168, 20, .05, -.12), ((26, 90), -6, 150, 22, .06, -.07), ((26, 80), -19, 120, 22, .07, -.02), ((22, 70), -36, 88, 21, .07, .03)]
    for (x, y), a, L, w, c, to in aile2:
        dd, t, v = T.plume(x, y, a, L, w, -c, bout=2.0, pied=.5, U=U)
        T.piece(dd, "or", h=cannelures(T, t, v, 13, .5) - .9 * np.exp(-(v / .07) ** 2) * (t < .93), sens=a, ton=to, profil=[(0, 0), (1.2, 1.6), (4, 3.4), (30, 10)])
    for (x, y), a, L, w, c, to in (((24, 102), 1, 96, 17, .06, .0), ((26, 90), -13, 80, 17, .07, .05), ((24, 78), -31, 60, 16, .07, .08)):
        dd, t, v = T.plume(x, y, a, L, w, -c, bout=2.0, pied=.5, U=U)
        T.piece(dd, "vieil", h=cannelures(T, t, v, 8, .5) - .9 * np.exp(-(v / .07) ** 2) * (t < .93), sens=a, ton=to, profil=[(0, 0), (1.2, 1.6), (4, 3.4), (30, 10)])
    lames(T, [([(30, 122), (62, 128), (92, 142), (130, 148)], 13, .02)], "or", gorge=0)
    dd, t, v = droit(T, 310, 70, -90, 58, 26, PIQUE)
    T.piece(dd, "or", sens=-90, profil=[(0, 0), (1.2, 1.5), (30, 24)], ton=.05)
    dd, t, v = droit(T, 310, 134, 90, 48, 24, PIQUE)
    T.piece(dd, "or", sens=90, profil=[(0, 0), (1.2, 1.5), (30, 24)])
    c = np.hypot(T.X - 310, V - 104) - 43
    T.piece(c, "or", profil=[(0, 0), (1, 2), (2.6, 3.4), (4.4, 3.4), (6, 1.6), (7, .5), (8.4, .4), (9.4, 1.2), (10.6, 1.2), (11.4, 0), (99, 0)], ombre=(8, .7, 3), ton=.04)
    T.email(c + 11.6, "0C4250", "03141E", rayons(T, 310, 104, 28), "2E8C90")
    mo = cl.croissant(T, 310, 105.5, 19)
    T.halo(mo, 16, "0AC8B9", .6, True)
    T.piece(mo, "sarcelle", ombre=(3, .6, 1.5), ton=.20, profil=[(0, 0), (1, 1.2), (30, 22)])
    petite(T, 310, 62, 6, 8, "lagon", "or", 2.4, .6)
    # pied
    lames(T, [([(6, 944), (34, 946), (70, 934), (104, 932)], 11, .0), ([(4, 948), (20, 958), (40, 956), (58, 950)], 9, .02)], "or", gorge=0)
    dd, t, v = droit(T, 310, 940, 90, 28, 15, PIQUE)
    T.piece(dd, "or", sens=90)
    petite(T, 310, 943, 7, 9, "lagon", "or", 2.4, .5, n=4)
    T.fin("T_UI_CPorte")


# ------------------------------------------------------------------ Petits signes blancs
def signes():
    """Memes regles que client.signes : 96 px, masses pleines, fentes de .09, recentrage sur l'encombrement."""
    n, z = 96, 6
    c = (np.arange(n * z) + .5) / (n * z) * 2 - 1
    U, V = np.meshgrid(c.astype(np.float32), c.astype(np.float32))
    aU = np.abs(U)

    def tour(a, x=0., y=0.):
        a = math.radians(a)
        return (U - x) * math.cos(a) + (V - y) * math.sin(a), -(U - x) * math.sin(a) + (V - y) * math.cos(a)

    def bx(a, b, w, h, r=.0, A=U, B=V):
        X, Y = np.abs(A - a) - w + r, np.abs(B - b) - h + r
        return np.hypot(np.maximum(X, 0), np.maximum(Y, 0)) + np.minimum(np.maximum(X, Y), 0) - r

    def ro(a, b, r, A=U, B=V):
        return np.hypot(A - a, B - b) - r

    def lo(a, b, rx, ry, A=U, B=V):
        return (np.abs(A - a) / rx + np.abs(B - b) / ry - 1) * (rx * ry / math.hypot(rx, ry))

    def seg(P, w, A=U, B=V):
        d = np.full(A.shape, 9., np.float32)
        for (ax, ay), (bx_, by) in zip(P[:-1], P[1:]):
            ex, ey = bx_ - ax, by - ay
            t = np.clip(((A - ax) * ex + (B - ay) * ey) / (ex * ex + ey * ey), 0, 1)
            d = np.minimum(d, np.hypot(A - ax - t * ex, B - ay - t * ey))
        return d - w / 2

    def ve(A, B, L, w):
        r = (L * L + w * w) / (2 * w)
        return np.hypot(A, np.abs(B) + r - w) - r

    def pg(P, A=U, B=V):
        return cl.poly(P, A, B)

    def un(*d):
        return np.minimum.reduce(d)

    def ot(d, *e):
        return np.maximum.reduce([d] + [-x for x in e])

    profil = un(ro(-.16, -.42, .40), np.maximum(ro(-.16, .96, .80), V - .84))
    plus = un(bx(.62, .44, .33, .105), bx(.62, .44, .105, .33))
    ami = un(ot(profil, plus - .11), plus)
    dossier = un(pg([(-.92, -.70), (-.22, -.70), (-.04, -.50), (.92, -.50), (.92, -.28), (-.92, -.28)]), pg([(-.92, -.18), (.92, -.18), (.92, .62), (.80, .74), (-.80, .74), (-.92, .62)]))
    bulle = un(bx(0, -.16, .92, .62, .16), pg([(-.56, .30), (-.06, .30), (-.60, .92)]))
    bulle = ot(bulle, bx(0, -.36, .56, .06), bx(-.14, -.02, .42, .06))
    cour = un(pg([(-.60, .38), (-.84, -.44), (-.40, -.06), (0, -.74), (.40, -.06), (.84, -.44), (.60, .38)]), bx(0, .62, .60, .12), ro(0, -.80, .13), ro(-.82, -.50, .11), ro(.82, -.50, .11))
    cour = ot(cour, lo(0, .10, .13, .19))
    f = []
    for i, a in enumerate((78, 44, 10, -24)):                            # laurier : deux branches de quatre paires de feuilles
        x, y = .60 * math.cos(math.radians(a)), .02 + .66 * math.sin(math.radians(a))
        for s_, L in ((38, .25), (-42, .20)):
            b = a - 90 + s_
            f.append(ve(*[q - (L if k == 0 else 0) for k, q in enumerate(((aU - x) * math.cos(math.radians(b)) + (V - y) * math.sin(math.radians(b)), -(aU - x) * math.sin(math.radians(b)) + (V - y) * math.cos(math.radians(b))))], L, .105))
    x, y = .60 * math.cos(math.radians(-44)), .02 + .66 * math.sin(math.radians(-44))
    b = math.radians(-128)
    f.append(ve((aU - x) * math.cos(b) + (V - y) * math.sin(b) - .20, -(aU - x) * math.sin(b) + (V - y) * math.cos(b), .22, .10))
    tige = np.maximum(np.abs(np.hypot(U / .60, (V - .02) / .66) - 1) * .62 - .035, -(V + .46))
    laurier = un(tige, *f)
    ban = un(np.abs(ro(0, 0, .76)) - .115, np.maximum(seg([(-.55, -.55), (.55, .55)], .20), ro(0, 0, .80)))
    # echange : deux fleches qui se croisent
    f1 = un(seg([(-.80, .46), (-.36, .46), (.30, -.42), (.52, -.42)], .19), pg([(.44, -.80), (.94, -.42), (.44, -.04)]))
    f2 = un(seg([(-.80, -.46), (-.36, -.46), (.30, .42), (.52, .42)], .19), pg([(.44, .80), (.94, .42), (.44, .04)]))
    echange = un(f1, ot(f2, f1 - .10))
    mur = ot(bx(-.36, 0, .50, .88), bx(-.14, 0, .54, .70))
    batt = pg([(-.68, -.70), (-.20, -.50), (-.20, .94), (-.68, .72)])
    fl = un(bx(.36, .0, .36, .10), pg([(.52, -.38), (.96, 0), (.52, .38)]))
    sortie = un(ot(mur, fl - .10, batt - .06), ot(batt, ro(-.32, .16, .065)), fl)
    serveur = un(*[ot(bx(0, y, .86, .235, .05), ro(-.58, y, .085), bx(.34, y, .30, .045)) for y in (-.58, 0, .58)])
    points = un(*[ro(x, 0, .20) for x in (-.62, 0, .62)])
    envoi = un(pg([(-.92, -.80), (.96, 0), (-.92, .80), (-.66, .085), (.26, 0), (-.66, -.085)]))
    E = pg([(-.76, -.66), (0, -.90), (.76, -.66), (.70, .14), (.42, .60), (0, .94), (-.42, .60), (-.70, .14)])
    chev = lambda y: pg([(-.44, y + .13), (0, y - .19), (.44, y + .13), (.44, y + .32), (0, y), (-.44, y + .32)])
    classe = ot(E, chev(-.36), chev(-.02), np.maximum(chev(.32), E + .12))
    D = {"AmiPlus": ami, "Dossier": dossier, "Bulle": bulle, "Couronne": cour, "Laurier": laurier, "Ban": ban, "Echange": echange, "Sortie": sortie, "Serveur": serveur, "Points": points,
         "Envoi": envoi, "Classe": classe}
    for k, d in D.items():
        j, i = np.where((d < 0).any(1))[0], np.where((d < 0).any(0))[0]
        d = np.roll(d, ((n * z - 1 - j[0] - j[-1]) // 2, (n * z - 1 - i[0] - i[-1]) // 2), (0, 1))
        put("T_UI_G" + k, np.ones(3), np.clip(.5 - d * n * z / 2, 0, 1).reshape(n, z, n, z).mean((1, 3)))
    log("signes", len(D))


SIGNES = ("AmiPlus", "Dossier", "Bulle", "Couronne", "Laurier", "Ban", "Echange", "Sortie", "Serveur", "Points", "Envoi", "Classe")


def signes_vue():
    """Les nouveaux signes sous les anciens, a 96 et 28 px."""
    L1 = ("Profil", "Cadenas", "Loupe", "Corbeille", "Maison", "Livre", "Rouage", "Sac", "Crayon", "Trophee", "Coche", "Tank")
    F = np.tile(rgb(FOND), (330, 12 * 110 + 10, 1)).astype(np.float32)
    for y, L in ((10, L1), (170, SIGNES)):
        for i, k in enumerate(L):
            colle(F, lis("T_UI_G" + k), 10 + i * 110, y, 96, 96)
            colle(F, lis("T_UI_G" + k), 44 + i * 110, y + 108, 28, 28)
    ecris("vue_signes", F)

# ------------------------------------------------------------------ Planche
def lis(nom):
    import struct
    import zlib
    b = open(os.path.join(OUT, nom + ".png"), "rb").read()
    w, h = struct.unpack(">II", b[16:24])
    i, z = 8, b""
    while i < len(b):
        n, t = struct.unpack(">I4s", b[i:i + 8])
        if t == b"IDAT":
            z += b[i + 8:i + 8 + n]
        i += n + 12
    return np.frombuffer(zlib.decompress(z), np.uint8).reshape(h, 1 + w * 4)[:, 1:].reshape(h, w, 4).astype(np.float32) / 255


def reduit(A, w, h):
    def poids(m, n):
        W = np.zeros((n, m), np.float32)
        for i in range(n):
            a, b = i * m / n, (i + 1) * m / n
            for k in range(int(a), min(m, int(math.ceil(b - 1e-6)))):
                W[i, k] = min(b, k + 1) - max(a, k)
        return W / W.sum(1)[:, None]
    B = A.copy()
    B[..., :3] *= A[..., 3:]
    return np.einsum("lk,ikc->ilc", poids(A.shape[1], w), np.einsum("ij,jkc->ikc", poids(A.shape[0], h), B))


def colle(F, A, x, y, w, h):
    B = reduit(A, w, h)
    F[y:y + h, x:x + w] = F[y:y + h, x:x + w] * (1 - B[..., 3:]) + B[..., :3]


def ecris(nom, F):
    os.makedirs(TEMP, exist_ok=True)
    put(nom, F, np.ones(F.shape[:2]), TEMP)
    log("planche", os.path.join(TEMP, nom + ".png"))


def vue(nom):
    """Une image a 512, 128 et 48 px sur le fond du jeu, avec un agrandissement du 48."""
    A = lis(nom)
    F = np.tile(rgb(FOND), (560, 860, 1)).astype(np.float32)
    colle(F, A, 24, 24, 512, 512)
    colle(F, A, 560, 24, 128, 128)
    colle(F, A, 720, 64, 48, 48)
    P = np.tile(rgb(FOND), (48, 48, 1)).astype(np.float32)
    colle(P, A, 0, 0, 48, 48)
    F[180:180 + 288, 556:556 + 288] = np.repeat(np.repeat(P, 6, 0), 6, 1)
    ecris("vue_" + nom, F)


def nu(nom):
    """L'image seule, a sa taille, sur le fond du jeu."""
    A = lis(nom)
    ecris("nu_" + nom, rgb(FOND) * (1 - A[..., 3:]) + A[..., :3] * A[..., 3:])


def loupe(nom, x=.5, y=.55, c=.40):
    """Agrandit un morceau de l'image, trois fois."""
    A = lis(nom)
    n = A.shape[0]
    k = int(n * c)
    i, j = int(np.clip(y * n - k / 2, 0, n - k)), int(np.clip(x * A.shape[1] - k / 2, 0, A.shape[1] - k))
    A = A[i:i + k, j:j + k]
    F = rgb(FOND) * (1 - A[..., 3:]) + A[..., :3] * A[..., 3:]
    ecris("loupe_" + nom, np.repeat(np.repeat(F, 3, 0), 3, 1))


RANGS = ["Rang%d" % i for i in range(10)] + ["RangN"]
HONS = ["Hon%d" % i for i in range(6)]


def planche():
    """Tout, sur le fond du jeu : 256 px, 48 px dessous ; le cadre a moitie ; les signes a 96, 48 et 28."""
    F = np.tile(rgb(FOND), (1560, 1690, 1)).astype(np.float32)
    for i, k in enumerate(RANGS + [None] + HONS):
        if k:
            x, y = 20 + i % 6 * 278, 16 + i // 6 * 336
            A = lis("T_UI_" + k)
            colle(F, A, x, y, 256, 256)
            colle(F, A, x + 104, y + 264, 48, 48)
    colle(F, lis("T_UI_CPorte"), 30, 1040, 310, 490)
    for i, k in enumerate(SIGNES):
        A = lis("T_UI_G" + k)
        x, y = 420 + i % 6 * 200, 1060 + i // 6 * 230
        colle(F, A, x, y, 96, 96)
        colle(F, A, x + 8, y + 116, 48, 48)
        colle(F, A, x + 72, y + 126, 28, 28)
    ecris("planche_rangs", F)


def tout():
    """Refait tout, trois processus au plus, puis la planche."""
    L = ["rang9", "porte", "rang8", "rang3", "rang5", "rang7", "rang6", "rang4", "rang2", "rang1", "rang0", "rangN"] + ["hon%d" % i for i in range(5, -1, -1)] + ["signes"]
    run, rate = [], []
    while L or run:
        while L and len(run) < 3:
            j = L.pop(0)
            run.append((j, subprocess.Popen([sys.executable, "-B", os.path.abspath(__file__), j], stdout=subprocess.DEVNULL)))
        time.sleep(.3)
        for j, p in run[:]:
            if p.poll() is not None:
                run.remove((j, p))
                log(j, "fait" if not p.returncode else "ECHEC %d" % p.returncode)
                rate += [j] if p.returncode else []
    planche()
    if rate:
        sys.exit("ECHEC : " + " ".join(rate))


def main():
    outils = {"vue": vue, "nu": nu, "loupe": loupe}
    for j in JOBS:
        nom, *c = j.split(":")
        if c:
            outils[nom](c[0], *[float(v) for v in c[1:]])
        else:
            globals()[nom]()


if __name__ == "__main__":
    main()
