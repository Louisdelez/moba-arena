"""Forge l'interface : cadres, boutons, medaillons et barres sculptes en or et acier, avec relief, reflets, usure et pierres.

Chaque piece est une carte de hauteur (en unites d'ecran) eclairee comme du metal. Motif du jeu : la branche tordue qui s'enroule.
Travaux : console carte score cadre petits boutons cartes barres rubans logo victoire defaite victory defeat fonds pictos planche
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ARGS = sys.argv[sys.argv.index("--") + 1:]
from blib import OUT, PREVIEW, log, save_png          # noqa: E402
import police                                          # noqa: E402

OR, ACIER, BRONZE, LIBRE = 1, 2, 3, 4
RAMPE = {
    OR: [(0, "0C0603"), (.14, "2C1907"), (.32, "684117"), (.50, "A27030"), (.70, "D3A655"), (.90, "F3D793"), (1.2, "FFF8E2")],
    ACIER: [(0, "030509"), (.20, "0B1019"), (.42, "192231"), (.66, "33425A"), (.92, "7E93B0"), (1.25, "E4EEFC")],
    BRONZE: [(0, "060302"), (.18, "1A100A"), (.40, "3D2816"), (.64, "76532F"), (.90, "BE945C"), (1.2, "FBE4B4")]}


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def rampe(m, L):
    p = RAMPE[m]
    x = [a for a, _ in p]
    c = np.array([rgb(b) for _, b in p])
    return np.stack([np.interp(L, x, c[:, i]) for i in range(3)], -1).astype(np.float32)


def flou(A, s):
    """Flou gaussien (s en pixels), par la transformee de Fourier."""
    if s < .2:
        return A
    n, m = A.shape[:2]
    fy, fx = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(m)[None]
    G = np.exp(-2 * (math.pi * s) ** 2 * (fx * fx + fy * fy)).astype(np.float32)
    if A.ndim == 3:
        return np.stack([flou(A[..., i], s) for i in range(A.shape[2])], -1)
    return np.fft.irfft2(np.fft.rfft2(A) * G, (n, m)).astype(np.float32)


def bruit(n, m, lam, seed, beta=1.6, etire=1.0):
    """Bruit continu d'ecart-type 1, raccordable ; lam : plus grande longueur en pixels."""
    r = np.random.default_rng(seed)
    fy, fx = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(m)[None] * etire
    f = np.sqrt(fx * fx + fy * fy)
    W = np.where(f * lam < 1, (f * lam) ** 2, 1) / np.maximum(f * lam, 1e-3) ** beta
    B = np.fft.irfft2(np.fft.rfft2(r.standard_normal((n, m))) * W, (n, m))
    return (B / B.std()).astype(np.float32)


def seuil(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def put(name, C, A, folder=None):
    A = np.clip(A, 0, 1).astype(np.float32)
    C = np.broadcast_to(np.asarray(C, np.float32), A.shape + (3,))
    save_png(name, np.concatenate([np.clip(C, 0, 1), A[..., None]], 2)[::-1], False, folder)


def ligne(x, y, a, L, k0, k1, p=2.0, n=56):
    """Branche dont la courbure augmente : elle finit en crosse. a en degres, y vers le bas."""
    t = np.linspace(0, 1, n)
    k = k0 + (k1 - k0) * t ** p
    ds = L / (n - 1)
    an = math.radians(a) + np.concatenate([[0], np.cumsum((k[1:] + k[:-1]) / 2 * ds)])
    c = np.concatenate([[0], np.cumsum((np.cos(an[1:]) + np.cos(an[:-1])) / 2 * ds)])
    s = np.concatenate([[0], np.cumsum((np.sin(an[1:]) + np.sin(an[:-1])) / 2 * ds)])
    return np.stack([x + c, y + s], 1)


class Forge:
    def __init__(s, w, h, k=2, sup=2, seed=1):
        s.w, s.h, s.k, s.sup, s.q, s.seed = w, h, k, sup, k * sup, seed
        n, m = int(round(h * s.q)), int(round(w * s.q))
        s.X, s.Y = np.meshgrid((np.arange(m, dtype=np.float32) + .5) / s.q, (np.arange(n, dtype=np.float32) + .5) / s.q)
        s.H = np.zeros((n, m), np.float32)
        s.M = np.zeros((n, m), np.int8)
        s.A = np.zeros((n, m), np.float32)
        s.T = np.zeros((n, m), np.float32)
        s.K = np.zeros((n, m, 3), np.float32)      # couleur propre (pierres, emaux)
        s.E = np.zeros((n, m, 3), np.float32)      # lumiere ajoutee

    # --- distances
    def boite(s, x0, y0, x1, y1, r=0., coupe=0.):
        X, Y = np.abs(s.X - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(s.Y - (y0 + y1) / 2) - (y1 - y0) / 2
        if coupe:
            return np.maximum(np.maximum(X, Y), (X + Y + coupe) * .70711)
        X, Y = X + r, Y + r
        return np.hypot(np.maximum(X, 0), np.maximum(Y, 0)) + np.minimum(np.maximum(X, Y), 0) - r

    def rond(s, x, y, r):
        return np.hypot(s.X - x, s.Y - y) - r

    def poly(s, pts):
        U, V = s.X, s.Y
        d, g = np.full(U.shape, 1e9, np.float32), np.ones(U.shape, np.float32)
        j = len(pts) - 1
        for i in range(len(pts)):
            (ax, ay), (bx, by) = pts[i], pts[j]
            ex, ey, wx, wy = bx - ax, by - ay, U - ax, V - ay
            t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
            d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
            a, b, c = V >= ay, V < by, ex * wy > ey * wx
            g = np.where((a & b & c) | ~(a | b | c), -g, g)
            j = i
        return g * np.sqrt(d)

    # --- pose de matiere
    def pose(s, d, prof, m, base=0.):
        """Coule une piece : prof = [(profondeur depuis le bord, hauteur)...]."""
        x, y = zip(*prof)
        i = d < 0
        s.H[i] = base + np.interp(-d[i], x, y).astype(np.float32)
        if m:
            s.M[i] = m
        s.A = np.maximum(s.A, np.clip(.5 - d * s.q, 0, 1))
        return d

    def matiere(s, d, a, b, m):
        """Change la matiere entre deux profondeurs."""
        s.M[(-d > a) & (-d < b)] = m

    def grave(s, d, prof, large):
        """Creuse un sillon le long de d = 0."""
        s.H -= prof * np.exp(-(d / large) ** 2) * (s.A > .5)

    def perce(s, d):
        s.T = np.maximum(s.T, np.clip(.5 - d * s.q, 0, 1))

    def branche(s, P, r0, r1=None, base=0., m=OR, tors=0., pas=7., haut=1., plis=0.):
        """Tige pleine le long de P ; r0 : rayon ou liste de rayons ; tors : force des torsades."""
        P = np.asarray(P, np.float32)
        n = len(P)
        R = np.asarray(r0, np.float32) if np.ndim(r0) else np.linspace(r0, r0 if r1 is None else r1, n).astype(np.float32)
        g = R.max() + 1.5
        q = s.q
        x0, x1 = int(max(0, (P[:, 0].min() - g) * q)), int(min(s.X.shape[1], (P[:, 0].max() + g) * q))
        y0, y1 = int(max(0, (P[:, 1].min() - g) * q)), int(min(s.X.shape[0], (P[:, 1].max() + g) * q))
        if x1 <= x0 or y1 <= y0:
            return
        X, Y = s.X[y0:y1, x0:x1], s.Y[y0:y1, x0:x1]
        D = np.full(X.shape, 99., np.float32)
        S, V, W = np.zeros_like(D), np.zeros_like(D), np.ones_like(D)
        arc = 0.
        for i in range(n - 1):
            e = P[i + 1] - P[i]
            L = float(np.hypot(*e)) + 1e-6
            u = e / L
            wx, wy = X - P[i, 0], Y - P[i, 1]
            t = np.clip((wx * u[0] + wy * u[1]) / L, 0, 1)
            r = R[i] + (R[i + 1] - R[i]) * t
            d = np.hypot(wx - u[0] * t * L, wy - u[1] * t * L) - r
            k = d < D
            D = np.where(k, d, D)
            S, V, W = np.where(k, arc + t * L, S), np.where(k, wx * u[1] - wy * u[0], V), np.where(k, r, W)
            arc += L
        f = np.clip(-D / np.maximum(W, .05), 0, 1)
        h = W * np.sqrt(np.clip(1 - (1 - f) ** 2, 0, 1)) * haut
        if tors:
            h -= tors * W * (1 - np.abs(np.sin(math.pi * (S / pas + V / np.maximum(W, .2) * .42))) ** .6) * np.clip(f * 3, 0, 1)
        if plis:                                                     # nervure de feuille
            h -= plis * W * np.exp(-(V / (W * .22 + .05)) ** 2)
        sl = (slice(y0, y1), slice(x0, x1))
        i = D < 0
        H = s.H[sl]
        H[i] = np.maximum(H[i] * .0 + base + h[i], np.where(s.A[sl][i] > .5, H[i] * .55, -9))
        s.M[sl][i] = m
        s.A[sl] = np.maximum(s.A[sl], np.clip(.5 - D * q, 0, 1))
        s.T[sl] = np.minimum(s.T[sl], np.clip(.5 + D * q, 0, 1))

    def feuille(s, x, y, a, L, r, base=0., m=OR, k=.0):
        P = ligne(x, y, a, L, k, k * 2.5, n=22)
        t = np.linspace(0, 1, 22)
        s.branche(P, r * np.sin(math.pi * np.clip(t * .94 + .06, 0, 1) ** .72) + .12, base=base, m=m, plis=.45)

    def epine(s, x, y, a, L, r, base=0., m=OR):
        s.branche(ligne(x, y, a, L, 0, .02, n=9), r, .10, base=base, m=m)

    def crosse(s, x, y, a, L, r0, r1, sens=1, base=1., m=OR, serre=.30, tors=.30, feuilles=2, epines=0, pas=7., p=2.2):
        """Volute du jeu : branche tordue qui s'enroule, feuilles et epines sur son dos."""
        P = ligne(x, y, a, L, .004 * sens, serre * sens, p, 64)
        for i in range(epines):
            j = int(10 + i * 34 / max(1, epines))
            d = P[j + 1] - P[j]
            b = math.degrees(math.atan2(d[1], d[0])) - 62 * sens
            s.epine(*P[j], b, r0 * 2.6, r0 * .62, base, m)
        for i in range(feuilles):
            j = int(14 + i * 26 / max(1, feuilles))
            d = P[j + 1] - P[j]
            b = math.degrees(math.atan2(d[1], d[0])) - 34 * sens
            s.feuille(*P[j], b, r0 * (6.5 - i), r0 * 1.15, base, m, .02 * sens)
        s.branche(P, r0, r1, base, m, tors, pas)
        s.branche(np.array([P[-1], P[-1] + [.01, 0]]), r1 * 1.7, None, base + .3, m)

    def rivet(s, x, y, r, base=0., m=OR):
        d = s.rond(x, y, r)
        f = np.clip(-d / r, 0, 1)
        i = d < 0
        s.H[i] = base + (r * .8 * np.sqrt(1 - (1 - f) ** 2))[i]
        s.M[i] = m
        s.A = np.maximum(s.A, np.clip(.5 - d * s.q, 0, 1))

    def pierre(s, x, y, rx, ry, col, forme="losange", serti=2.0, base=2., lueur=.5):
        """Gemme a facettes dans son serti."""
        U, V = (s.X - x) / rx, (s.Y - y) / ry
        e = min(rx, ry)
        if forme == "losange":
            d = (np.abs(U) + np.abs(V) - 1) * e * .8
            tb = .42 - np.maximum(np.abs(U) * .55 + np.abs(V), np.abs(U) + np.abs(V) * .55)
        else:
            r = np.hypot(U, V)
            d = (r - 1) * e
            a = np.arctan2(V, U)
            tb = .52 - r * (np.cos((a % (math.pi / 4)) - math.pi / 8) / math.cos(math.pi / 8))
        s.pose(d - serti, [(0, 0), (serti * .45, serti * .9), (serti * .8, serti), (serti, serti * .4)], OR, base)
        i = d < 0
        h = np.clip(-d / e, 0, 1)
        gy, gx = np.gradient(np.minimum(h, .42), 1 / s.q)
        li = np.clip(.42 + (gx * -.55 + gy * -.85) * -e * .55, 0, 1.4)
        c = rgb(col)
        fond = np.clip(.5 + .5 * (U * .5 + V * .9), 0, 1)             # lumiere qui ressort en bas, a l'oppose
        C = c * (.16 + .55 * li + .75 * fond ** 2.2 * (tb > 0) + .22 * (tb > 0))[..., None]
        C += np.clip(li - .75, 0, 1)[..., None] * .6 * (.4 + c)
        ec = np.exp(-(((U + .22) / .16) ** 2 + ((V + .26) / .11) ** 2))
        C += ec[..., None] * .95
        s.M[i] = LIBRE
        s.K[i] = np.clip(C, 0, 1.1)[i]
        s.H[i] = base + serti * .6
        if lueur:
            s.E += c * (lueur * np.exp(-np.maximum(d, 0) / (e * .55)) * (d > 0))[..., None]

    def email(s, d, haut, bas, base=1., bombe=1.):
        """Emaux colores, brillants, au fond d'un cadre."""
        i = d < 0
        t = np.clip((s.Y - s.Y[i].min()) / max(1e-3, float(np.ptp(s.Y[i]))), 0, 1)[..., None]
        C = rgb(haut) * (1 - t) + rgb(bas) * t
        n = bruit(*d.shape, 26 * s.q, s.seed + 50)
        C = C * (1 + .16 * n)[..., None]
        bord = np.exp(d / 5.)
        C *= (1 - .72 * bord)[..., None]
        C += (np.clip(1 - np.abs(-d - 2.2) / .8, 0, 1) * np.clip(.62 - t[..., 0] * 1.6, 0, 1) * .55)[..., None] * (rgb(haut) + .25)
        s.M[i] = LIBRE
        s.K[i] = np.clip(C, 0, 1)[i]
        s.H[i] = base
        s.A = np.maximum(s.A, np.clip(.5 - d * s.q, 0, 1))

    # --- lumiere
    def cuire(s, ombre=.6, dy=2.5, sig=3.5, martele=.055, creux=.85, use=1.0, clair=1.0):
        q, (n, m) = s.q, s.H.shape
        N1, N2, N3 = bruit(n, m, 8 * q, s.seed, 2.1), bruit(n, m, 34 * q, s.seed + 1), bruit(n, m, 1.3 * q, s.seed + 2, .8)
        H = s.H + (s.M == ACIER) * martele * N1 + (s.M == OR) * .045 * N1 + (s.M == BRONZE) * .09 * N1
        H = flou(H, .22 * q)
        gy, gx = np.gradient(H, 1 / q)
        k = 1.15
        nz = 1 / np.sqrt(1 + k * k * (gx * gx + gy * gy))
        nx, ny = -gx * k * nz, -gy * k * nz
        rx, ry = 2 * nz * nx, 2 * nz * ny
        L = np.interp(-ry, [-1, -.72, -.38, -.13, 0, .13, .42, .72, 1], [.26, .13, .07, .22, .40, .55, .92, 1.12, .84]).astype(np.float32)
        L *= 1 - .30 * rx
        li = np.array([-.42, -.72, .55])
        hv = li / np.linalg.norm(li) + [0, 0, 1]
        hv /= np.linalg.norm(hv)
        sp = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1) ** 46
        c1, c2 = flou(H, 1.7 * q) - H, flou(H, 6 * q) - H
        ao = np.exp(-np.clip(c1, 0, None) * .60 - np.clip(c2, 0, None) * .16)
        ar = np.clip(H - flou(H, .8 * q), 0, None)
        L = (L * ao + ar * .55 * use + sp * .42 * ao) * (1.10 - .22 * s.Y / s.h) * clair
        L *= 1 + .10 * N2 + .05 * N3
        # rayures fines sur les parties exposees
        ry_ = np.clip(bruit(n, m, 9 * q, s.seed + 4, 1.0, etire=.10) - 2.1, 0, 1) + np.clip(bruit(m, n, 9 * q, s.seed + 5, 1.0, etire=.10).T - 2.2, 0, 1)
        L += ry_ * .16 * use * ao
        C = np.zeros((n, m, 3), np.float32)
        for a in (OR, ACIER, BRONZE):
            i = s.M == a
            if i.any():
                c = rampe(a, L[i])
                if a == OR:                                          # crasse sombre et vert-de-gris au fond des creux
                    z = np.clip(1 - ao[i], 0, 1)[..., None]
                    c = c * (1 - .55 * z) + rgb("16281F") * (.30 * z * np.clip(N2[i] * .5 + .4, 0, 1)[..., None])
                C[i] = c
        i = s.M == LIBRE
        C[i] = s.K[i] * (.55 + .45 * ao[i])[..., None]
        A = s.A * (1 - s.T)
        # ombre au fond des trous, plus forte en haut
        iS = 0.
        if s.T.max() > 0:
            P = np.roll(1 - s.T, int(2.2 * q), 0)
            iS = np.clip(flou(P, 2.6 * q) * 1.5, 0, 1) ** 1.3 * creux * s.T
        F = A + iS * (1 - A)
        if ombre:
            o = np.clip(flou(np.roll(np.clip(s.A + 0, 0, 1), int(dy * q), 0), sig * q) * 1.15, 0, 1) * ombre * (1 - s.T)
            F = F + (1 - F) * o * (1 - np.clip(s.A, 0, 1))
        P = C * A[..., None]                                         # couleur premultipliee
        e = s.E
        if e.any():
            P = P + e * .8
            F = np.maximum(F, np.clip(e.max(-1) * .9, 0, 1) * (1 - s.T * .5))
        z = s.sup
        P = P.reshape(n // z, z, m // z, z, 3).mean((1, 3))
        F = F.reshape(n // z, z, m // z, z).mean((1, 3))
        return P / np.maximum(F, 1e-4)[..., None], F

    def sort(s, nom, **k):
        C, F = s.cuire(**k)
        put(nom, C, F)


# ------------------------------------------------------------------ Moulures communes (profondeur, hauteur)
LEVRE = [(0, 0), (.7, 1.9), (1.6, 2.5), (2.6, 2.3), (3.4, .9), (4.2, .5)]                                  # filet d'or simple
MOULURE = [(0, 0), (.8, 2.4), (2.0, 3.2), (3.0, 2.9), (3.8, 1.0), (4.6, .7), (5.2, 1.5), (6.0, 1.9), (6.8, 1.4), (7.4, .4), (8, .3)]


def case(f, x, y, z, b=3.2, m=OR, base=0., r=2.5):
    """Logement carre : filet d'or, talus sombre, trou."""
    f.pose(f.boite(x - b - 2.6, y - b - 2.6, x + z + b + 2.6, y + z + b + 2.6, r + 3), [(0, 0), (1.4, -1.1), (2.6, -1.4)], ACIER, base)
    d = f.boite(x - b, y - b, x + z + b, y + z + b, r + 1.2)
    f.pose(d, [(0, 0), (.6, 1.7), (1.4, 2.2), (2.1, 1.8), (2.5, .5), (3.2, -.6)], m, base)
    f.matiere(d, 2.45, 99, ACIER)
    f.perce(f.boite(x, y, x + z, y + z, r * .5))


def gravures(f, d, pas=1., prof=.7):
    """Entrelacs graves dans l'acier, dans la zone d < -3."""
    s = f
    G = np.full(s.X.shape, 9., np.float32)
    r = np.random.default_rng(s.seed + 9)
    for i in range(int(s.w * s.h / 1500 * pas)):
        x, y = r.uniform(0, s.w), r.uniform(0, s.h)
        P = ligne(x, y, r.uniform(0, 360), r.uniform(26, 60), 0, r.choice([-1, 1]) * r.uniform(.18, .36), 1.8, 30)
        for a, b in zip(P[:-1], P[1:]):
            x0, x1 = int(max(0, (min(a[0], b[0]) - 2) * s.q)), int((max(a[0], b[0]) + 2) * s.q)
            y0, y1 = int(max(0, (min(a[1], b[1]) - 2) * s.q)), int((max(a[1], b[1]) + 2) * s.q)
            X, Y = s.X[y0:y1, x0:x1], s.Y[y0:y1, x0:x1]
            if not X.size:
                continue
            e = b - a
            t = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / (e @ e), 0, 1)
            G[y0:y1, x0:x1] = np.minimum(G[y0:y1, x0:x1], np.hypot(X - a[0] - t * e[0], Y - a[1] - t * e[1]))
    z = (s.M == ACIER) & (d < -3)
    s.H -= prof * np.exp(-(G / .55) ** 2) * z


# ------------------------------------------------------------------ Barre principale
def console():
    f = Forge(980, 214, seed=3)
    # Corps : deux epaules, plus haut au-dessus des sorts, coupe en bas par le bord de l'ecran
    d = f.poly([(128, 60), (160, 60), (178, 38), (702, 38), (716, 52), (890, 52), (912, 74), (912, 240), (112, 240), (112, 76)])
    f.pose(d, MOULURE + [(200, .3)], ACIER)
    f.matiere(d, 0, 6.9, OR)
    gravures(f, d + 8, 1.1)
    # cannelure doree interieure
    e = np.abs(d + 12.5) - .7
    f.pose(np.where(f.Y < 240, e, 9), [(0, .3), (.4, 1.0), (.7, 1.1)], BRONZE)
    # Sorts, aides, objets, barres
    for i in range(4):
        case(f, 206 + i * 78, 58, 68, 4.2)
    for i in range(3):
        case(f, 530 + i * 56, 76, 50, 3.0, BRONZE)
    for i in range(6):
        case(f, 726 + i % 3 * 53, 66 + i // 3 * 53, 48, 2.8, BRONZE)
    for y0, y1, b in ((146, 170, 3.4), (177, 190, 2.8)):
        q = f.boite(206 - b, y0 - b, 692 + b, y1 + b, 5)
        f.pose(q, [(0, 0), (.6, 1.6), (1.5, 2.1), (2.2, 1.5), (b, -.8)], OR)
        f.matiere(q, 2.3, 99, ACIER)
        f.perce(f.boite(206, y0, 692, y1, 3.5))
    q = f.boite(723, 175, 883, 204, 6)                               # logement de l'or
    f.pose(q, [(0, 0), (.6, 1.5), (1.5, 1.9), (2.2, 1.3), (3, -.8), (9, -.9)], BRONZE)
    f.matiere(q, 2.4, 99, ACIER)
    # Crans de rang sous les sorts
    for i in range(4):
        n = 3 if i == 3 else 5
        for j in range(n):
            x = 206 + i * 78 + 34 + (j - (n - 1) / 2) * 11.5
            c = (np.abs(f.X - x) + np.abs(f.Y - 135.5)) * .72 - 3.0
            f.pose(c, [(0, 0), (.7, -1.0), (2, -1.3)], ACIER)
    # Pilastres de separation
    for x, y0 in ((512.5, 48), (709, 58)):
        q = f.boite(x - 4, y0, x + 4, 240, 2)
        if x < 600:
            q = f.boite(x - 3, y0 + 8, x + 3, 134, 2)
        f.pose(q, [(0, 0), (1, 2.2), (2, 2.8), (3, 2.2), (4, 2.0)], OR, .4)
    f.pierre(709, 60, 8, 11, "39B8FF", base=3, lueur=.55)
    # Medaillon du portrait
    cx, cy = 104, 116
    for a, L, sg in ((-152, 62, 1), (152, 56, -1)):                    # cornes du bord gauche
        x, y = cx + 80 * math.cos(math.radians(a)), cy + 80 * math.sin(math.radians(a))
        f.crosse(x, y, a - 62 * sg, L, 4.6, 1.3, -sg, 1.2, serre=.30, feuilles=1, epines=2)
    f.crosse(cx - 26, cy - 80, -28, 74, 4.6, 1.3, -1, 1.2, serre=.26, feuilles=1, epines=2)
    f.crosse(cx + 26, cy - 80, -152, 60, 3.8, 1.2, 1, 1.0, serre=.30, feuilles=1, epines=1)
    d = f.rond(cx, cy, 88)
    f.pose(d, [(0, 0), (1.0, 3.6), (2.4, 4.6), (4.0, 4.2), (5.2, 1.6), (6.2, 1.2), (8, 3.0), (10, 4.0), (12, 3.0), (13.6, .8), (14.4, 1.4), (15.4, 2.0), (16.4, 1.2), (17, -.6), (90, -.6)], OR, 1.4)
    a = np.arctan2(f.Y - cy, f.X - cx)                                 # torsade sur le jonc central
    r = np.hypot(f.X - cx, f.Y - cy)
    t = (r > 74.6) & (r < 82)
    f.H -= t * 1.5 * (1 - np.abs(np.sin(a * 26 + (r - 78) * .35)) ** .6)
    f.matiere(d, 16.6, 99, ACIER)
    f.perce(f.rond(cx, cy, 71))                                        # anneau d'experience puis portrait
    e = np.abs(r - 63.2) - 1.7
    f.T *= np.clip(.5 + (e - .0) * f.q, 0, 1)
    f.pose(e, [(0, 0), (.7, 1.5), (1.7, 1.9)], OR, 1.4)
    for g in (-90, 0, 90, 180):                                        # agrafes qui tiennent l'anneau
        x, y = cx + 79 * math.cos(math.radians(g)), cy + 79 * math.sin(math.radians(g))
        if g != 90:
            f.pierre(x, y, 6.5, 6.5, "FF8A2A" if g == -90 else "39B8FF", base=5, serti=1.6, lueur=.45)
    d = f.rond(cx - 58, cy + 60, 23)                                   # niveau
    f.pose(d, [(0, 0), (.9, 3), (2.2, 3.8), (3.6, 3.2), (4.6, .8), (5.6, .2), (30, .6)], OR, 4)
    f.matiere(d, 4.5, 99, ACIER)
    # Extremite droite
    f.crosse(908, 78, -78, 70, 4.6, 1.3, 1, 1.2, serre=.26, feuilles=1, epines=2)
    f.crosse(910, 150, -40, 66, 4.0, 1.2, 1, 1.0, serre=.30, feuilles=1, epines=2)
    f.crosse(700, 42, 190, 40, 2.6, .9, 1, 1.4, serre=.42, feuilles=1)
    f.crosse(718, 52, -10, 46, 2.6, .9, -1, 1.4, serre=.36, feuilles=1)
    # Fronton au milieu des sorts
    f.crosse(350, 41, 184, 74, 3.3, 1.0, 1, 1.4, serre=.32, feuilles=2)
    f.crosse(358, 41, -4, 74, 3.3, 1.0, -1, 1.4, serre=.32, feuilles=2)
    f.pierre(354, 36, 9, 13, "FF8A2A", base=4, lueur=.6)
    f.sort("T_UI_Console", ombre=.75, sig=6, dy=-2)
    log("console")


def carte():
    """Cadre de la mini-carte : trou de 340 x 215, 40 de marge a gauche et en haut, 14 a droite et en bas."""
    W, H = 340, 215
    f = Forge(W + 60, H + 60, seed=8)
    x0, y0 = 40, 40
    d = f.boite(x0 - 15, y0 - 15, x0 + W + 15, y0 + H + 15, coupe=16)
    f.pose(d, [(0, 0), (.9, 2.8), (2.2, 3.6), (3.4, 3.0), (4.4, .9), (5.2, .6), (9.8, .6), (10.6, 1.0), (11.4, 2.2), (12.6, 2.7), (13.6, 1.6), (15, -.8), (300, -.8)], OR)
    f.matiere(d, 4.5, 10.3, ACIER)
    f.matiere(d, 13.9, 999, ACIER)
    g = (-d > 4.6) & (-d < 10.2)                                       # jonc torsade dans la gorge
    lat = -d - 7.4
    s_ = np.where(np.abs((f.Y - y0 - H / 2) / H) > np.abs((f.X - x0 - W / 2) / W), f.X, f.Y)
    f.H[g] = (.6 + 2.0 * np.sqrt(np.clip(1 - (lat / 2.7) ** 2, 0, 1)) - 1.0 * (1 - np.abs(np.sin(math.pi * (s_ / 7.5 + lat * .16))) ** .6))[g]
    f.M[g] = BRONZE
    f.perce(f.boite(x0, y0, x0 + W, y0 + H, 1))
    for (x, y, a, b) in ((x0 - 10, y0 - 10, 1, 1), (x0 + W + 10, y0 - 10, -1, 1), (x0 - 10, y0 + H + 10, 1, -1), (x0 + W + 10, y0 + H + 10, -1, -1)):
        gd = 1.0 if (a, b) == (1, 1) else .62
        an = 0 if a > 0 else 180
        f.crosse(x + 4 * a, y - 2 * b, an - 6 * a * b, 74 * gd, 3.8 * gd, 1.1 * gd, -a * b, 2, serre=.30 / gd, feuilles=2)
        f.crosse(x - 2 * a, y + 4 * b, (90 if b > 0 else -90) + 6 * a * b, 74 * gd, 3.8 * gd, 1.1 * gd, a * b, 2, serre=.30 / gd, feuilles=2)
        if gd == 1:
            f.epine(x - 4, y - 4, -135, 24, 4.6, 2)
            f.epine(x + 6, y - 6, -112, 17, 3.2, 2)
            f.epine(x - 6, y + 6, 202, 17, 3.2, 2)
        f.pierre(x, y, 10 * gd + 1, 10 * gd + 1, "39B8FF" if gd == 1 else "FF8A2A", base=5, serti=2.2 * gd + .4, lueur=.5)
    f.sort("T_UI_CarteCadre", ombre=.7, sig=5)
    log("carte")


def score():
    """Fronton du haut : 460 x 92, colle au bord de l'ecran."""
    f = Forge(460, 92, seed=12)
    d = np.minimum(f.poly([(58, -20), (402, -20), (402, 26), (380, 50), (80, 50), (58, 26)]), f.poly([(160, -20), (300, -20), (300, 44), (272, 68), (188, 68), (160, 44)]))
    f.pose(d, MOULURE + [(200, .3)], ACIER)
    f.matiere(d, 0, 6.9, OR)
    gravures(f, d + 8, 1.6)
    for x0, x1, h, b in ((74, 154, "2F7FE0", "0A2352"), (306, 386, "D8402F", "45100C")):
        e = f.boite(x0, -20, x1, 39, coupe=12)
        f.pose(e - 2.6, [(0, 0), (.6, 1.4), (1.5, 1.9), (2.4, .8), (2.6, .3)], OR)
        f.email(e, h, b, .2)
    e = f.boite(170, -20, 290, 55, coupe=18)
    f.pose(e, [(0, 0), (.6, 1.6), (1.5, 2.2), (2.4, 1.2), (3.2, -.5), (60, -.5)], OR)
    f.matiere(e, 2.5, 99, ACIER)
    for a in (1, -1):
        x = 230 - a * 172
        f.crosse(x, 24, 90 + 28 * a, 62, 4, 1.1, a, 1.5, serre=.32, feuilles=1, epines=2)
        f.crosse(230 - a * 66, 48, 90 + 72 * a, 56, 3, 1, a, 1.5, serre=.36, feuilles=2)
        f.crosse(230 - a * 10, 69, 90 + 76 * a, 44, 2.7, .9, a, 1.5, serre=.42, feuilles=1)
    f.pierre(230, 70, 9, 13, "FF8A2A", base=4, lueur=.6)
    f.sort("T_UI_Score", ombre=.75, sig=5)
    log("score")


# ------------------------------------------------------------------ Cadre des panneaux : coins ornes, cotes repetes
def cadre():
    N, B = 272, 26                                                     # coin 104, cote repete 64, marge 26
    f = Forge(N, N, seed=21)
    d = f.boite(B, B, N - B, N - B, coupe=15)
    f.pose(d, [(0, 0), (.9, 2.6), (2.0, 3.3), (3.2, 2.8), (4.0, .9), (4.8, .5), (10.0, .5), (10.8, .9), (11.5, 1.9), (12.6, 2.3), (13.6, 1.4), (14.6, 0)], OR)
    f.matiere(d, 4.1, 10.5, ACIER)
    f.T = np.clip(.5 + (-d - 14.6) * f.q, 0, 1)
    c = N / 2
    hz = np.abs(f.Y - c) > np.abs(f.X - c)
    s_ = np.where(hz, f.X, f.Y)
    g = (-d > 4.8) & (-d < 10.2)
    lat = -d - 7.5
    f.H[g] = (.5 + 1.9 * np.sqrt(np.clip(1 - (lat / 2.6) ** 2, 0, 1)) - .95 * (1 - np.abs(np.sin(math.pi * (s_ / 8 + lat * .16))) ** .6))[g]
    f.M[g] = BRONZE
    for a in (1, -1):
        for b in (1, -1):
            x, y = c - a * (c - B - 4.5), c - b * (c - B - 4.5)
            an = 0 if a > 0 else 180
            f.crosse(x + 3 * a, y - 1 * b, an - 8 * a * b, 82, 4.0, 1.1, -a * b, 2, serre=.27, feuilles=2)
            f.crosse(x - 1 * a, y + 3 * b, (90 if b > 0 else -90) + 8 * a * b, 82, 4.0, 1.1, a * b, 2, serre=.27, feuilles=2)
            f.crosse(x + 12 * a, y + 5 * b, an + 14 * a * b, 44, 2.6, .9, a * b, 1.6, serre=.44, feuilles=1)
            f.crosse(x + 5 * a, y + 12 * b, (90 if b > 0 else -90) - 14 * a * b, 44, 2.6, .9, -a * b, 1.6, serre=.44, feuilles=1)
            f.epine(x - 2 * a, y - 2 * b, math.degrees(math.atan2(-b, -a)), 25, 5.2, 2)
            f.pierre(x + 3 * a, y + 3 * b, 11, 11, "39B8FF", base=5, serti=2.6, lueur=.5)
    # les cotes repetes doivent se raccorder : meme tranche partout
    C, F = f.cuire(ombre=.0, creux=.8)
    k, a0, a1 = f.k, 104 * f.k, 168 * f.k
    put("T_UI_Cadre", C, F)
    log("cadre", a0, a1, k)


def cimier():
    """Ornement pose au milieu du bord haut d'un panneau : 260 x 74."""
    f = Forge(260, 74, seed=23)
    for a in (1, -1):
        f.crosse(130 + a * 8, 50, 90 - 98 * a, 108, 5.0, 1.3, -a, 1.5, serre=.24, feuilles=3, epines=0)
        f.crosse(130 + a * 6, 46, 90 - 128 * a, 58, 3.8, 1.1, a, 1.5, serre=.32, feuilles=1, epines=2)
        f.epine(130 + a * 9, 44, 90 - 158 * a, 26, 3.6, 2)
    f.epine(130, 42, -90, 34, 5.0, 2)
    f.pierre(130, 48, 13, 18, "FF8A2A", base=5, serti=3, lueur=.6)
    f.sort("T_UI_Cimier", ombre=.6)
    log("cimier")


def petits():
    """Plaque fine (bulles, lignes, messages), logements d'icones, medaillons."""
    f = Forge(96, 96, seed=31)                                         # plaque : 9 morceaux, coin 24
    d = f.boite(6, 6, 90, 90, coupe=9)
    f.pose(d, LEVRE + [(60, .5)], OR)
    f.matiere(d, 3.3, 99, LIBRE)
    i = d < -3.3
    f.K[i] = (rgb("0B111C") * (1 - f.Y / 96)[..., None] + rgb("060910") * (f.Y / 96)[..., None])[i]
    C, F = f.cuire(ombre=.65, use=.6)
    put("T_UI_Plaque", C, F)
    f = Forge(96, 96, seed=32)
    d = f.boite(6, 6, 90, 90, coupe=9)
    f.pose(d, [(0, 0), (.6, 1.2), (1.4, 1.6), (2.2, .9), (3, .3), (60, .3)], BRONZE)
    f.matiere(d, 2.3, 99, LIBRE)
    i = d < -2.3
    f.K[i] = (rgb("141C2A") * (1 - f.Y / 96)[..., None] + rgb("0B101A") * (f.Y / 96)[..., None])[i]
    C, F = f.cuire(ombre=.35, use=.6)
    put("T_UI_Rang", C, F)
    # Logements : l'icone occupe 64 au centre de 88
    for nom, m, lu in (("T_UI_Case", BRONZE, 0), ("T_UI_CaseOr", OR, 1)):
        f = Forge(88, 88, seed=33 + lu)
        b = 4.6 if lu else 3.6
        d = f.boite(12 - b, 12 - b, 76 + b, 76 + b, 4.5)
        f.pose(d, [(0, 0), (.7, 2.0), (1.6, 2.7), (2.5, 2.1), (3.1, .7), (b, -.7)], m)
        f.matiere(d, 3.0, 99, ACIER)
        f.perce(f.boite(12, 12, 76, 76, 1.8))
        if lu:
            f.E += rgb("FFB648") * (.75 * np.exp(-np.maximum(d, 0) / 3.4) * (d > 0))[..., None]
            for a, c in ((9, 9), (79, 9), (9, 79), (79, 79)):
                f.pierre(a, c, 5, 5, "FFC45A", base=3, serti=1.4, lueur=.3)
        f.sort(nom, ombre=.6, creux=.7)
    f = Forge(88, 88, seed=35)                                         # logement vide
    d = f.boite(8.4, 8.4, 79.6, 79.6, 4.5)
    f.pose(d, [(0, 0), (.7, 1.8), (1.6, 2.3), (2.5, 1.7), (3.1, .4), (3.6, -1.4), (5, -2.2), (40, -2.2)], BRONZE)
    f.matiere(d, 3.0, 99, ACIER)
    f.sort("T_UI_CaseVide", ombre=.5)
    # Medaillon de portrait : portrait de rayon 40 au centre de 128
    for nom, m in (("T_UI_Cercle", OR), ("T_UI_CercleB", ACIER)):
        f = Forge(128, 128, seed=36)
        d = f.rond(64, 64, 53)
        f.pose(d, [(0, 0), (.9, 3.0), (2.2, 3.9), (3.6, 3.2), (4.6, 1.0), (5.4, .8), (7.2, 2.4), (8.8, 2.4), (10.2, .8), (11.2, 1.6), (12.2, 1.4), (13, -.6)], m)
        a, r = np.arctan2(f.Y - 64, f.X - 64), np.hypot(f.X - 64, f.Y - 64)
        t = (r > 43) & (r < 48.2)
        f.H -= t * 1.2 * (1 - np.abs(np.sin(a * 16 + (r - 45.6) * .4)) ** .6)
        f.perce(f.rond(64, 64, 40))
        if m == OR:
            for g in (-90, 0, 180):
                f.pierre(64 + 47.5 * math.cos(math.radians(g)), 64 + 47.5 * math.sin(math.radians(g)), 6, 6, "39B8FF", base=4, serti=1.6, lueur=.4)
            for g in (-125, -55):
                f.epine(64 + 49 * math.cos(math.radians(g)), 64 + 49 * math.sin(math.radians(g)), g, 13, 3.4, 2)
        f.sort(nom, ombre=.7)
    f = Forge(64, 64, seed=38)                                         # pastille de niveau
    d = f.rond(32, 32, 26)
    f.pose(d, [(0, 0), (.9, 2.8), (2.2, 3.6), (3.6, 3.0), (4.6, .6), (5.6, 0), (30, .4)], OR)
    f.matiere(d, 4.5, 99, ACIER)
    f.sort("T_UI_Pastille", ombre=.7)
    f = Forge(64, 64, seed=39)                                         # bouton rond (fermer, plus)
    for nom, c in (("T_UI_Bouton", None), ("T_UI_BoutonP", ("FFC860", "9A5410"))):
        f = Forge(64, 64, seed=39)
        d = f.rond(32, 32, 26)
        f.pose(d, [(0, 0), (.9, 2.8), (2.2, 3.6), (3.6, 3.0), (4.6, .8), (5.4, .5), (30, .5)], OR)
        f.matiere(d, 4.5, 99, ACIER)
        if c:
            f.email(d + 4.8, *c, .5)
            f.E += rgb("FFB648") * (.6 * np.exp(-np.maximum(d, 0) / 2.6) * (d > 0))[..., None]
        f.sort(nom, ombre=.7)
    for nom, c in (("T_UI_Cran", "FFB030"), ("T_UI_CranB", "39B8FF")):       # petite pierre : rang de sort, ultime pret
        f = Forge(24, 24, k=3, seed=41)
        f.pierre(12, 12, 6.5, 6.5, c, base=2, serti=1.5, lueur=.6)
        f.sort(nom, ombre=.6, dy=1, sig=1.5)
    f = Forge(64, 64, seed=40)                                         # piece d'or
    d = f.rond(32, 32, 27)
    f.pose(d, [(0, 0), (1.2, 3), (3, 3.8), (4.8, 3.2), (5.8, 1.4), (30, 1.4)], OR)
    for a in (0, 1):
        f.crosse(32, 47, -90 + (16 if a else -16), 44, 2.9, 1.2, 1 if a else -1, 1.2, serre=.40, feuilles=0, tors=.2)
    f.sort("T_UI_Coin", ombre=.5, clair=1.15)
    log("petits")


def boutons():
    """Boutons a pointes : 360 x 72, extremites de 64 fixes, milieu etire."""
    W, H = 360, 72
    for nom, m, (h, b), lu, cl in (("T_UI_BtnA", OR, ("1E6E8E", "07202F"), 0, 1.0), ("T_UI_BtnA1", OR, ("35B4DC", "0D4058"), 1, 1.15), ("T_UI_BtnB", BRONZE, ("1B2536", "090D15"), 0, 1.0), ("T_UI_BtnB1", OR, ("2C3C56", "101827"), 1, 1.0), ("T_UI_BtnC", ACIER, ("151A22", "0A0D12"), 0, .9)):
        f = Forge(W, H, seed=44)
        P = lambda e: [(28 + e * 1.35, 10 + e), (W - 28 - e * 1.35, 10 + e), (W - 8 - e * 1.6, H / 2), (W - 28 - e * 1.35, H - 10 - e), (28 + e * 1.35, H - 10 - e), (8 + e * 1.6, H / 2)]
        d = f.poly(P(0))
        f.pose(d, [(0, 0), (.8, 2.6), (1.9, 3.3), (3.0, 2.8), (3.8, .8), (4.6, .4), (5.4, 1.2), (6.2, 1.4), (7, .4), (80, .4)], m)
        f.matiere(d, 3.9, 5.0, ACIER)
        f.email(d + 7, h, b, .3)
        if lu:
            f.E += rgb("6FE0FF" if "A" in nom[-2:] else "FFB648") * (.75 * np.exp(-np.maximum(d, 0) / 3.6) * (d > 0))[..., None]
        if nom[-1] != "C":
            for a in (1, -1):
                x = 180 - a * 172
                f.crosse(x + a * 3, 33, 90 - 128 * a, 34, 2.9, .9, a, 2, serre=.42, feuilles=1)
                f.crosse(x + a * 3, 39, 90 - 52 * a, 34, 2.9, .9, -a, 2, serre=.42, feuilles=1)
                f.pierre(x + a * 4, 36, 6.4, 9, "FF8A2A" if "A" in nom else "39B8FF", base=4, serti=1.8, lueur=.45)
        f.sort(nom, ombre=.7, clair=cl)
    log("boutons")


def cartes():
    """Cadre des cartes de champion : 264 x 432, image de 216 x 352 en (24, 34), plaque du nom en bas."""
    for nom, sel in (("T_UI_CarteH", 0), ("T_UI_CarteHS", 1)):
        W, H = 264, 432
        f = Forge(W, H, seed=52)
        m = OR if sel else BRONZE
        d = f.poly([(14, 40), (40, 18), (224, 18), (250, 40), (250, 392), (226, 414), (38, 414), (14, 392)])
        f.pose(d, [(0, 0), (.9, 2.8), (2.2, 3.6), (3.4, 3.0), (4.4, .9), (5.2, .6), (7.4, 1.5), (8.6, 1.8), (9.6, .8), (10.4, -.8), (300, -.8)], m)
        f.matiere(d, 4.5, 6.4, ACIER)
        f.matiere(d, 9.9, 999, ACIER)
        t = f.poly([(24.4, 44), (44, 28.4), (220, 28.4), (239.6, 44), (239.6, 366), (24.4, 366)])
        f.perce(t)
        e = f.poly([(20, 372), (34, 352), (230, 352), (244, 372), (230, 404), (34, 404)])       # plaque du nom
        f.pose(e, [(0, 0), (.8, 2.4), (1.9, 3.0), (3.0, 2.4), (3.8, .6), (4.6, .2), (80, .2)], m, 1)
        f.T *= np.clip(.5 + e * f.q, 0, 1)
        f.email(e + 4.4, "1A2A40" if not sel else "1F5F7E", "080C14" if not sel else "081E2C", 1.2)
        for a in (1, -1):
            x = 132 - a * 112
            f.crosse(132 - a * 8, 20, 90 + 96 * a, 92, 3.8, 1.1, a, 1.6, m, serre=.27, feuilles=3)
            f.crosse(x, 46, 90 - 8 * a, 60, 3.2, 1.0, -a, 1.6, m, serre=.32, feuilles=2)
            f.crosse(x + a * 2, 352, -90 + 8 * a, 60, 3.2, 1.0, a, 1.6, m, serre=.32, feuilles=2)
            f.epine(x + a * 6, 32, 90 + 135 * a, 20, 4.2, 2, m)
            f.pierre(x + a * 1, 372, 7, 10, "39B8FF", base=4, serti=2, lueur=.4 + .3 * sel)
        f.pierre(132, 21, 11, 15, "FF8A2A" if sel else "39B8FF", base=5, serti=2.8, lueur=.6)
        f.pierre(132, 408, 7, 7, "FF8A2A" if sel else "39B8FF", base=4, serti=2, lueur=.4)
        if sel:
            f.E += rgb("FFB648") * (.62 * np.exp(-np.maximum(d, 0) / 4.2) * (d > 0))[..., None]
        f.sort(nom, ombre=.7, creux=.9)
    log("cartes")


def barres():
    """Liquides, reflets de verre, barres au-dessus des unites."""
    n, m = 64, 512                                                     # liquide teinte par le jeu
    x, y = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n))
    b = bruit(n, m, 90, 3, 1.8, etire=.45)
    c = np.abs(bruit(n, m, 60, 4, 1.5, etire=.5))
    L = np.interp(y, [0, .10, .22, .45, .60, .86, 1], [.55, 1.05, 1.0, .74, .62, .80, .50]) * (1 + .10 * b) + .20 * np.exp(-(c / .16) ** 2) * (1 - np.abs(y - .55) * 1.4)
    put("T_UI_Liquide", np.repeat(np.clip(L, 0, 1)[..., None], 3, 2), np.ones((n, m)))
    v = np.interp(y, [0, .08, .16, .42, .46, .88, .95, 1], [0, .10, .42, .16, .0, .0, .16, .0])       # verre
    put("T_UI_Verre", 1, v)
    f = Forge(150, 40, k=3, seed=61)                                   # barre de heros : jauge 112 x 11 en (32, 12), mana en (32, 25)
    d = f.boite(28, 8, 148, 33, coupe=4)
    f.pose(d, [(0, 0), (.6, 1.3), (1.3, 1.6), (2.0, 1.2), (2.6, .1), (30, .1)], ACIER)
    e = f.boite(4, 4, 32, 36, coupe=7)
    f.pose(e, [(0, 0), (.7, 2.0), (1.6, 2.6), (2.6, 2.0), (3.2, .3), (30, .3)], OR, .6)
    f.matiere(e, 3.1, 99, ACIER)
    f.perce(f.boite(32, 11, 145, 22.5, .6))
    f.perce(f.boite(32, 25, 145, 29.5, .4))
    f.sort("T_UI_VieHeros", ombre=.6, dy=1, sig=1.6, creux=.55)
    f = Forge(48, 24, k=3, seed=62)                                    # barre simple, 9 morceaux, coin 8
    d = f.boite(3, 3, 45, 21, coupe=3.5)
    f.pose(d, [(0, 0), (.6, 1.4), (1.3, 1.8), (2.1, 1.2), (3, -.2), (20, -.2)], BRONZE)
    f.perce(f.boite(6, 6, 42, 18, .5))
    f.sort("T_UI_VieCadre", ombre=.6, dy=1, sig=1.4, creux=.5)
    f = Forge(260, 34, seed=63)                                        # jauge longue (rappel a la base, volume), 9 morceaux, coin 17
    d = f.boite(3, 3, 257, 31, coupe=9)
    f.pose(d, LEVRE + [(4.8, -.6), (60, -.6)], OR)
    f.matiere(d, 3.3, 99, ACIER)
    f.perce(f.boite(8, 8, 252, 26, coupe=5))
    f.sort("T_UI_Jauge", ombre=.6)
    log("barres")


def rubans():
    """Bandeau d'annonce (900 x 120), filet de separation (420 x 26), bandeau de titre."""
    f = Forge(420, 26, seed=71)
    for a in (1, -1):
        f.branche(np.array([[210 + a * 16, 13], [210 + a * 204, 13]]), 1.5, .15)
        f.crosse(210 + a * 9, 14, 90 - 82 * a, 46, 2.1, .8, a, .8, serre=.50, feuilles=1)
    f.pierre(210, 13, 6, 8, "39B8FF", base=2, serti=1.8, lueur=.4)
    f.sort("T_UI_Filet", ombre=.5)
    f = Forge(900, 120, seed=72)
    y = 64
    for a in (1, -1):
        for b in (-1, 1):
            f.branche(np.array([[450 + a * 66, y + b * 31], [450 + a * 400, y + b * 31]]), 2.1, .15)
        f.crosse(450 + a * 22, y - 34, 90 - 88 * a, 92, 3.8, 1.1, -a, 1.4, serre=.26, feuilles=3)
        f.crosse(450 + a * 16, y + 33, 90 - 92 * a, 64, 3.0, 1.0, a, 1.4, serre=.34, feuilles=2)
        f.crosse(450 + a * 12, y - 36, 90 - 140 * a, 44, 3.2, 1.0, a, 1.4, serre=.36, feuilles=0, epines=2)
    f.epine(450, y - 38, -90, 22, 4.2, 2)
    f.pierre(450, y - 34, 11, 14, "FF8A2A", base=4, serti=2.6, lueur=.6)
    C, F = f.cuire(ombre=.5)
    n, m = F.shape                                                     # fond sombre qui s'efface aux deux bouts
    X, Y = np.meshgrid(np.linspace(-1, 1, m), np.arange(n) / f.k)
    K = np.clip(1.25 * (1 - np.abs(X) ** 2.2), 0, 1) * .86 * seuil(31.5, 30, np.abs(Y - y))
    P = C * F[..., None] + rgb("070B13") * (K * (1 - F))[..., None]
    A = F + K * (1 - F)
    put("T_UI_Ruban", P / np.maximum(A, 1e-4)[..., None], A)
    log("rubans")


def grave_mot(f, texte, cx, cy, haut, m, suivi=.07, base=0., rel=1.0, gras=0.):
    """Pose un mot sculpte ; cy : milieu des capitales. Renvoie son champ de distance (unites)."""
    D, W, Ht = police.mot(texte, haut * f.q, suivi=suivi, w=1.18)
    D = D * haut - gras
    n, k = D.shape
    x0 = int(round((cx - W * haut / 2) * f.q))
    y0 = int(round((cy - (.25 + .30 + .5) * haut) * f.q))
    G = np.full(f.X.shape, 99., np.float32)
    a0, b0 = max(0, y0), max(0, x0)
    a1, b1 = min(G.shape[0], y0 + n), min(G.shape[1], x0 + k)
    G[a0:a1, b0:b1] = D[a0 - y0:a1 - y0, b0 - x0:b1 - x0]
    r = haut * .045
    f.pose(G - r * .55, [(0, 0), (r * .5, r * .9), (r * .8, r)], BRONZE if m == OR else ACIER, base)      # assise sombre
    f.pose(G, [(0, 0), (r * .5, r * 1.1 * rel), (r * 1.1, r * 1.9 * rel), (r * 1.7, r * 2.3 * rel), (r * 9, r * 2.6 * rel)], m, base + r * .9)
    return G


def logo():
    """Logo, taille dans l'or."""
    f = Forge(1100, 370, seed=81)
    for a in (1, -1):
        f.crosse(550 + a * 14, 112, 90 - 82 * a, 270, 6.6, 1.6, -a, .5, serre=.125, feuilles=3, epines=3, pas=11)
        f.crosse(550 + a * 14, 100, 90 - 132 * a, 96, 5.2, 1.4, a, .5, serre=.22, feuilles=1, epines=3, pas=9)
        f.crosse(550 + a * 10, 300, 90 - 95 * a, 200, 5.2, 1.4, a, .5, serre=.15, feuilles=3, epines=0, pas=10)
        f.branche(np.array([[550 + a * 215, 296], [550 + a * 510, 296]]), 2.4, .2, .5)
    grave_mot(f, "MOBA ARENA", 550, 198, 122, OR, .05, 3)
    f.epine(550, 98, -90, 50, 8, 2)
    f.pierre(550, 104, 20, 27, "FF8A2A", base=6, serti=4.4, lueur=.7)
    f.pierre(550, 300, 12, 16, "39B8FF", base=4, serti=3, lueur=.6)
    f.sort("T_UI_Logo", ombre=.85, dy=6, sig=8, clair=1.08)
    log("logo")


def fin(nom, mot, m, p):
    f = Forge(1100, 400, seed=83)
    for a in (1, -1):
        f.crosse(550 + a * 16, 122, 90 - 83 * a, 290, 7, 1.7, -a, .5, m, serre=.115, feuilles=3, epines=3, pas=12)
        f.crosse(550 + a * 14, 112, 90 - 128 * a, 110, 5.6, 1.5, a, .5, m, serre=.20, feuilles=1, epines=4, pas=9)
        f.crosse(550 + a * 9, 330, 90 - 95 * a, 200, 5, 1.4, a, .5, m, serre=.15, feuilles=3, pas=10)
    grave_mot(f, mot, 550, 222, 134, m, .08, 3)
    f.epine(550, 108, -90, 58, 9, 2, m)
    f.pierre(550, 116, 23, 31, p, base=6, serti=5, lueur=.8)
    f.pierre(550, 330, 11, 15, p, base=4, serti=3, lueur=.6)
    f.sort(nom, ombre=.85, dy=6, sig=9, clair=1.1 if m == OR else 1.35)
    log(nom)


def victoire():
    fin("T_UI_Victoire", "VICTOIRE", OR, "39B8FF")


def defaite():
    fin("T_UI_Defaite", "D\u00c9FAITE", ACIER, "E0301E")


def victory():
    fin("T_UI_VictoireEn", "VICTORY", OR, "39B8FF")


def defeat():
    fin("T_UI_DefaiteEn", "DEFEAT", ACIER, "E0301E")


def fonds():
    """Matiere des panneaux : cuir nuit frappe d'entrelacs, use sur les bords."""
    n = 1024
    f = Forge(n, n, k=1, sup=1, seed=91)
    f.A[:] = 1
    f.M[:] = ACIER
    G = np.full(f.X.shape, 99., np.float32)
    for j in range(9):                                                 # semis regulier de crosses opposees
        for i in range(9):
            x, y = i * 128 + (64 if j % 2 else 0), j * 128
            for a, sg in ((-90, 1), (-90, -1), (90, 1), (90, -1)):
                P = ligne(x, y, a + 14 * sg, 92, .002 * sg, .17 * sg, 2.0, 26)
                x0, x1, y0, y1 = [int(v) for v in (max(0, P[:, 0].min() - 5), P[:, 0].max() + 6, max(0, P[:, 1].min() - 5), P[:, 1].max() + 6)]
                X, Y = f.X[y0:y1, x0:x1], f.Y[y0:y1, x0:x1]
                if not X.size:
                    continue
                for p, q in zip(P[:-1], P[1:]):
                    e = q - p
                    t = np.clip(((X - p[0]) * e[0] + (Y - p[1]) * e[1]) / (e @ e), 0, 1)
                    G[y0:y1, x0:x1] = np.minimum(G[y0:y1, x0:x1], np.hypot(X - p[0] - t * e[0], Y - p[1] - t * e[1]))
    r = 2.4
    L = .5 + .05 * bruit(n, n, 300, 92) + .035 * bruit(n, n, 7, 93, .7)
    h = np.clip(1 - (G / r) ** 2, 0, 1) ** .5
    gy, gx = np.gradient(flou(h, .8))
    L += np.clip(-(gx * .5 + gy) * .30, -.12, .16) + .030 * (G < r)
    C = rampe(ACIER, np.clip(L * .62, 0, 1))
    C = C * np.array([.92, .98, 1.08], np.float32) * .92
    put("T_UI_Fond", C, np.ones((n, n)))
    log("fonds")


def pictos():
    """Les petits signes blancs, mis en relief pour prendre la teinte du metal."""
    import bpy
    for g in ("Swords", "Minion", "Lock", "Plus", "Close", "Gear", "Tower", "Skull", "Check", "Undo"):
        p = os.path.join(OUT, "T_UI_G%s_plat.png" % g)
        q = os.path.join(OUT, "T_UI_G%s.png" % g)
        if not os.path.exists(p):
            with open(q, "rb") as a, open(p, "wb") as b:
                b.write(a.read())
        im = bpy.data.images.load(p)
        im.colorspace_settings.name = "Non-Color"
        A = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[::-1][..., 3]
        h = flou(A, 2.2) * 5 + flou(A, 5) * 5
        gy, gx = np.gradient(h)
        L = np.clip(.72 - gy * .62 - gx * .30, .30, 1.0) * (1.06 - .22 * np.linspace(0, 1, A.shape[0]))[:, None]
        o = np.clip(flou(np.roll(A, 3, 0), 3) * 1.1, 0, 1) * .75
        F = A + o * (1 - A)
        put("T_UI_G" + g, (L * A / np.maximum(F, 1e-4))[..., None] * np.ones(3), F)
    log("pictos")


def planche():
    """Toutes les pieces cote a cote, a leur taille d'ecran."""
    import bpy
    B = np.tile(rgb("2C3546"), (1500, 1500, 1)).astype(np.float32)
    B *= (1 + .25 * bruit(1500, 1500, 300, 5))[..., None]

    def colle(nm, x, y, z=.5):
        im = bpy.data.images.load(os.path.join(OUT, nm + ".png"))
        im.colorspace_settings.name = "Non-Color"
        A = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[::-1]
        q = int(round(1 / z))
        A = A[:A.shape[0] // q * q, :A.shape[1] // q * q]
        P = np.concatenate([A[..., :3] * A[..., 3:], A[..., 3:]], 2).reshape(A.shape[0] // q, q, A.shape[1] // q, q, 4).mean((1, 3))
        R = B[y:y + P.shape[0], x:x + P.shape[1]]
        P = P[:R.shape[0], :R.shape[1]]
        R[:] = R * (1 - P[..., 3:]) + P[..., :3]
    for t in (("T_UI_Console", 10, 10), ("T_UI_CarteCadre", 1010, 10), ("T_UI_Score", 1010, 300), ("T_UI_Cadre", 10, 240), ("T_UI_Cimier", 10, 520), ("T_UI_Ruban", 300, 240), ("T_UI_Filet", 300, 370),
              ("T_UI_BtnA", 300, 410), ("T_UI_BtnA1", 670, 410), ("T_UI_BtnB", 300, 490), ("T_UI_BtnB1", 670, 490), ("T_UI_BtnC", 300, 570), ("T_UI_CarteH", 1040, 410), ("T_UI_CarteHS", 1230, 410),
              ("T_UI_Plaque", 10, 610), ("T_UI_Rang", 110, 610), ("T_UI_Case", 670, 570), ("T_UI_CaseOr", 760, 570), ("T_UI_CaseVide", 850, 570), ("T_UI_Cercle", 10, 720), ("T_UI_CercleB", 140, 720), ("T_UI_Pastille", 940, 570),
              ("T_UI_Bouton", 270, 720), ("T_UI_BoutonP", 340, 720), ("T_UI_Coin", 410, 720), ("T_UI_Jauge", 480, 720), ("T_UI_Logo", 10, 860), ("T_UI_Victoire", 10, 1165)):
        if os.path.exists(os.path.join(OUT, t[0] + ".png")):
            colle(*t)
    for t in (("T_UI_VieHeros", 760, 720, 1 / 3), ("T_UI_VieCadre", 920, 720, 1 / 3), ("T_UI_Defaite", 1110, 1165, .25), ("T_UI_Logo", 1110, 1340, .25)):
        if os.path.exists(os.path.join(OUT, t[0] + ".png")):
            colle(*t)
    save_png("cadres", np.concatenate([np.clip(B, 0, 1), np.ones(B.shape[:2] + (1,), np.float32)], 2)[::-1], False, PREVIEW)
    log("planche")


for w in ARGS:
    globals()[w]()
log("FINI")
