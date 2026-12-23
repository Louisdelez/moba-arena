"""Icones des runes : 15 majeures, 45 mineures, 5 blasons de voie, 7 eclats, 5 fonds de voie. Tout est dessine ici, en numpy.

Chaque embleme est une suite de pieces posees l'une sur l'autre : une forme (distance signee, repere -1..1, y vers le haut),
une matiere (metal de la voie, metal pale, acier, roche, lumiere), un biseau, des gravures. Eclairage commun, en haut a gauche.

Lancer : python Art/runes_icones.py tout            (python de Blender : numpy suffit)
         python Art/runes_icones.py R0 R3.7 RV RF RB2 planches
         ou pool.ps1 'runes_icones:R0' ...
"""
import math
import os
import struct
import subprocess
import sys
import zlib

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(ICI), "Saved", "Art")
APERCU = os.path.join(OUT, "preview")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
VOIES = ["E0B25A", "C8443C", "6F7BEF", "58A86B", "49C2B8"]
SEUL = .715                                        # taille d'un embleme dans son medaillon


# ================================================================== Images
def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32) if isinstance(h, str) else np.asarray(h, np.float32)


def mele(a, b, t):
    return rgb(a) * (1 - t) + rgb(b) * t


def seuil(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _boite(A, r, ax):
    A = np.moveaxis(A, ax, 0)
    Z = np.zeros((r + 1,) + A.shape[1:], np.float32)
    c = np.cumsum(np.concatenate([Z, A, Z[:r]]), 0, dtype=np.float64)
    return np.moveaxis(((c[2 * r + 1:] - c[:-(2 * r + 1)]) / (2 * r + 1)).astype(np.float32), 0, ax)


def flou(A, s):
    r = int(round(s))
    if r < 1:
        return A
    for _ in range(3):
        A = _boite(_boite(A, r, 0), r, 1)
    return A


_B = {}


def bruit(n, m, lam, seed, beta=1.6, etire=1.0):
    """Bruit continu d'ecart-type 1 ; lam : plus grande longueur en pixels."""
    q = (n, m, lam, seed, beta, etire)
    if q not in _B:
        r = np.random.default_rng(seed)
        fy, fx = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(m)[None] * etire
        f = np.sqrt(fx * fx + fy * fy)
        W = np.where(f * lam < 1, (f * lam) ** 2, 1) / np.maximum(f * lam, 1e-3) ** beta
        B = np.fft.irfft2(np.fft.rfft2(r.standard_normal((n, m))) * W, (n, m))
        _B[q] = (B / B.std()).astype(np.float32)
    return _B[q]


def reduit(A, z):
    n, m = A.shape[0] // z, A.shape[1] // z
    return A[:n * z, :m * z].reshape((n, z, m, z) + A.shape[2:]).mean((1, 3))


def taille(A, n):
    """Reduction par moyenne de surface, a une taille quelconque."""
    m = A.shape[0]
    W = np.zeros((n, m), np.float32)
    for i in range(n):
        a, b = i * m / n, (i + 1) * m / n
        for j in range(int(a), min(m, int(math.ceil(b)))):
            W[i, j] = min(b, j + 1) - max(a, j)
    W /= W.sum(1)[:, None]
    return np.einsum("lk,ikc->ilc", W, np.einsum("ij,jkc->ikc", W, A))


def png(nom, A, dossier=OUT):
    """A (h, l, 3|4) entre 0 et 1, ligne 0 en haut, alpha droit."""
    B = (np.clip(A, 0, 1) * 255 + .5).astype(np.uint8)
    h, l, c = B.shape
    brut = np.concatenate([np.zeros((h, 1), np.uint8), B.reshape(h, -1)], 1).tobytes()

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(os.path.join(dossier, nom + ".png"), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", l, h, 8, 6 if c == 4 else 2, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 7)) + bloc(b"IEND", b""))


def lire(nom, dossier=OUT):
    """Relit un PNG ecrit par png() (sans filtre) ; None s'il manque."""
    f = os.path.join(dossier, nom + ".png")
    if not os.path.exists(f):
        return None
    D = open(f, "rb").read()
    l, h, _, t = struct.unpack(">IIBB", D[16:26])
    c, i, z = 4 if t == 6 else 3, 8, b""
    while i < len(D):
        n = struct.unpack(">I", D[i:i + 4])[0]
        if D[i + 4:i + 8] == b"IDAT":
            z += D[i + 8:i + 8 + n]
        i += 12 + n
    A = np.frombuffer(zlib.decompress(z), np.uint8).reshape(h, 1 + l * c)
    assert not A[:, 0].any(), "PNG filtre : " + nom
    return A[:, 1:].reshape(h, l, c).astype(np.float32) / 255


# ================================================================== Formes
def lisse(P, n):
    P = np.asarray(P, float)
    if len(P) < 3:
        return P
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for u in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - 3 * c + d - a) * u ** 3))
    return np.array(out + [P[-2]])


def contour(P, n=6):
    """Contour ferme et lisse ; un point (x, y, 1) est un angle vif."""
    k = [i for i, p in enumerate(P) if len(p) > 2]
    Q = [p[:2] for p in P]
    if not k:
        Q = Q[-2:] + Q + Q[:2]
        return lisse(Q, n)[2 * n:-2 * n - 1]
    Q, k = Q[k[0]:] + Q[:k[0]], [i - k[0] for i in k] + [len(P)]
    Q.append(Q[0])
    return np.concatenate([lisse(Q[a:b + 1], n)[:-1] for a, b in zip(k, k[1:])])


def ou(*D):
    return np.minimum.reduce(D)


def et(*D):
    return np.maximum.reduce(D)


def sauf(a, *b):
    return np.maximum(a, -np.minimum.reduce(b))


def fond_(a, b, k):
    """Union fondue."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


class Rep:
    """Repere local : les formes y sont decrites en -1..1, les distances rendues dans l'unite de la toile."""
    def __init__(s, x, y, k=1.0):
        s.x, s.y, s.k = x, y, k

    def __call__(s, x=0., y=0., a=0., k=1., m=1):
        q = math.radians(a)
        u, v = (s.x - x) / k, (s.y - y) / k
        return Rep((u * math.cos(q) + v * math.sin(q)) * m, -u * math.sin(q) + v * math.cos(q), s.k * k)

    def cotes(s):
        return s, s(m=-1)

    def plie(s, b):
        """Repere courbe : l'axe y s'incurve vers +x, de b a la distance 1."""
        return Rep(s.x - b * s.y * s.y, s.y, s.k)

    def _cadre(s, P, m):
        """Fenetre de la toile qui contient les points P, avec une marge m."""
        P = np.asarray(P, float)
        lo, hi = P.min(0) - m, P.max(0) + m
        i = (s.x > lo[0]) & (s.x < hi[0]) & (s.y > lo[1]) & (s.y < hi[1])
        a, b = np.flatnonzero(i.any(1)), np.flatnonzero(i.any(0))
        return (slice(a[0], a[-1] + 1), slice(b[0], b[-1] + 1)) if len(a) else (slice(0, 1), slice(0, 1))

    def poly(s, P, r=0.):
        P = [tuple(float(c) for c in p[:2]) for p in P]
        z = s._cadre(P, .20 / s.k + abs(r))
        F = np.full(s.x.shape, 9., np.float32)
        F[z] = s._poly(P, r, s.x[z], s.y[z])
        return F

    def _poly(s, P, r, U, V):
        d, g = np.full(U.shape, 1e9, np.float32), np.zeros(U.shape, bool)
        for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
            ex, ey = bx - ax, by - ay
            if ex * ex + ey * ey < 1e-12:
                continue
            wx, wy = U - ax, V - ay
            t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
            d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
            if ay != by:
                g ^= ((ay > V) != (by > V)) & (U < ex * (V - ay) / ey + ax)
        return (np.sqrt(d) * np.where(g, -1, 1) - r).astype(np.float32) * s.k

    def forme(s, P, n=6, r=0.):
        return s.poly(contour(P, n), r)

    def trait_(s, P, w, n=6, vif=False):
        """Trait a rayon variable : distance, position le long (0..1), cote (-1..1)."""
        Q = np.asarray(P, float) if vif else lisse(P, n)
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
        L /= L[-1]
        w = np.atleast_1d(np.asarray(w, float))
        W = np.interp(L, np.linspace(0, 1, len(w)), w)
        FD, FT, FC = np.full(s.x.shape, 99., np.float32), np.zeros(s.x.shape, np.float32), np.zeros(s.x.shape, np.float32)
        z = s._cadre(Q, W.max() + .20 / s.k)
        X, Y, D, T, C = s.x[z], s.y[z], FD[z], FT[z], FC[z]
        for i in range(len(Q) - 1):
            e = Q[i + 1] - Q[i]
            wx, wy = X - Q[i, 0], Y - Q[i, 1]
            t = np.clip((wx * e[0] + wy * e[1]) / (float(e @ e) + 1e-12), 0, 1)
            qx, qy = wx - e[0] * t, wy - e[1] * t
            r = W[i] + (W[i + 1] - W[i]) * t
            h = np.hypot(qx, qy)
            d = h - r
            j = d < D
            D[j], T[j] = d[j], (L[i] + (L[i + 1] - L[i]) * t)[j]
            C[j] = (np.sign(e[0] * wy - e[1] * wx) * h / np.maximum(r, 1e-4))[j]
        return FD * s.k, FT, FC

    def trait(s, P, w, n=6, vif=False):
        return s.trait_(P, w, n, vif)[0]

    def rond(s, x, y, r):
        return (np.hypot(s.x - x, s.y - y) - r) * s.k

    def ovale(s, x, y, a, b, t=0.):
        g = s(x, y, t)
        u, v = g.x / a, g.y / b
        p = np.sqrt(u * u + v * v) + 1e-6
        return (p * (p - 1) / (np.sqrt((u / a) ** 2 + (v / b) ** 2) + 1e-6)).astype(np.float32) * s.k

    def boite(s, x, y, a, b, r=0.):
        u, v = np.abs(s.x - x) - a + r, np.abs(s.y - y) - b + r
        return (np.hypot(np.maximum(u, 0), np.maximum(v, 0)) + np.minimum(np.maximum(u, v), 0) - r) * s.k

    def anneau(s, x, y, r, w):
        return (np.abs(np.hypot(s.x - x, s.y - y) - r) - w) * s.k

    def arc(s, x, y, r, a0, a1, w, n=26, e=1.):
        a = np.radians(np.linspace(a0, a1, n))
        return s.trait(np.c_[x + np.cos(a) * r, y + np.sin(a) * r * e], w, vif=True)

    def etoile(s, x, y, n, R, r, a=90.):
        return s.poly([(x + math.cos(math.radians(a + i * 180 / n)) * (r if i % 2 else R), y + math.sin(math.radians(a + i * 180 / n)) * (r if i % 2 else R)) for i in range(2 * n)])

    def goutte(s, x, y, r, a=0.):
        """Goutte de rayon r centree sur son ventre, pointe vers le haut."""
        g = s(x, y, a, r)
        return g.forme([(0, 2.15, 1), (.42, 1.05), (.93, .28), (.80, -.62), (0, -1.0), (-.80, -.62), (-.93, .28), (-.42, 1.05)])

    def coeur(s, x, y, k, a=0.):
        g = s(x, y, a, k)
        return g.forme([(0, .52, 1), (.26, .84), (.68, .84), (.95, .46), (.80, -.02), (.42, -.48), (0, -.92, 1), (-.42, -.48), (-.80, -.02), (-.95, .46), (-.68, .84), (-.26, .84)])

    def spirale(s, x, y, r0, r1, a0, tours, w, n=60, p=1.):
        t = np.linspace(0, 1, n)
        a, r = np.radians(a0) + t * tours * 2 * math.pi, r0 + (r1 - r0) * t ** p
        return s.trait(np.c_[x + np.cos(a) * r, y + np.sin(a) * r], w, vif=True)


# ================================================================== Matieres et eclairage
def rampes(c):
    """Rampes sombre -> eclat, toutes derivees de la couleur de la voie."""
    c = rgb(c)
    g = float(c.mean())
    B = np.ones(3, np.float32)
    f = c ** 1.35 * .92                                                    # version profonde
    return {"M": [(0, f * .06 + .008), (.18, f * .24), (.40, f * .62), (.58, c * .92), (.80, mele(c, B, .30)), (1.10, mele(c, B, .84))],
            "P": [(0, c * .07 + .01), (.18, mele(c, B * g, .4) * .30), (.40, mele(c, B * .72, .55) * .72), (.60, mele(c, B * .92, .54)), (.84, mele(c, B, .80)), (1.05, B * 1.0)],
            "A": [(0, c * .03 + .008), (.20, mele(c, B * .22, .72) * .26), (.42, mele(c, B * .32, .72) * .62), (.64, mele(c, B * .50, .70) * .86), (.90, mele(c, B * .80, .70)), (1.2, mele(c, B, .85))],
            "R": [(0, c * .04 + .012), (.20, mele(c, rgb("2A2F2C"), .72) * .62), (.42, mele(c, rgb("5A625C"), .74) * .84), (.64, mele(c, rgb("8E978E"), .76)), (.90, mele(c, rgb("D3DACF"), .80)), (1.2, mele(c, B, .92))],
            "N": [(0, c * .015 + .004), (.30, c * .07 + .008), (.60, c * .17 + .010), (.90, c * .42), (1.2, c * .9)]}


def rampe(L, R):
    x = [a for a, _ in R]
    K = np.array([b for _, b in R], np.float32)
    return np.stack([np.interp(L, x, K[:, i]) for i in range(3)], -1).astype(np.float32)


class Emb:
    """Toile d'un embleme : couleur premultipliee, couverture, lumiere."""
    def __init__(s, n, sup, c, seed=0, lum=1.0, m=None, ton=0.):
        s.n, s.sup, s.c, s.seed, s.ton = n, sup, rgb(c), seed, ton
        N, s.px, W = n * sup, 2 / (n * sup), (m or n) * sup
        s.X, s.Y = np.meshgrid(((np.arange(W, dtype=np.float32) + .5) / N * 2 - W / N), -((np.arange(N, dtype=np.float32) + .5) / N * 2 - 1))
        s.C, s.A, s.G = np.zeros((N, W, 3), np.float32), np.zeros((N, W), np.float32), np.zeros((N, W, 3), np.float32)
        s.N1, s.N2, s.N3 = bruit(N, W, N * .22, 11 + seed % 3), bruit(N, W, N * .045, 21 + seed % 3, 1.3), bruit(N, W, N * .05, 31, 1.2, 6.)
        s.N4 = bruit(N, W, N * .15, 41, 2.7)
        s.R, s.g, s.clip, s.lum = rampes(c), Rep(s.X, s.Y), None, lum
        s.M, s.bord = np.zeros((N, W), np.float32), 1 - seuil(.74, .985, np.maximum(np.hypot(s.X, s.Y) * .93, np.maximum(np.abs(s.X), np.abs(s.Y))))

    def _zone(s, d, m):
        j = np.flatnonzero((d < m).any(1))
        i = np.flatnonzero((d < m).any(0))
        return None if not len(j) else (slice(j[0], j[-1] + 1), slice(i[0], i[-1] + 1))

    def pose(s, d, mat="M", b=.05, pente=1.0, rond=False, creux=(), rel=None, ton=0., ombre=.62, trait=.016, rugueux=0., o=1.):
        """Coule une piece. b : largeur du biseau ; creux : [(distance, demi-largeur, force)] ; rel : hauteur ajoutee ; trait : liseré sombre autour."""
        z = s._zone(d, .16)
        if z is None:
            return d
        px, D = s.px, d[z]
        a = np.clip(.5 - D / px, 0, 1) * o
        q = np.clip(-D / b, 0, 1)
        H = b * pente * (np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) if rond else 1 - (1 - q) ** 1.35)
        ao = np.ones_like(D)
        for e, w, f in creux:
            f = f[z] if np.ndim(f) else f
            v = np.exp(-(e[z] / w) ** 2)
            H = H - f * w * v
            ao = ao * (1 - .62 * np.minimum(f, 1.1) * v)
        if rel is not None:
            H = H + rel[z]
        if rugueux:
            H = H + rugueux * (.0085 * s.N4[z] + .0007 * s.N2[z])
        H = flou(np.where(D < px, H, 0), max(1, .0045 / px))
        gy, gx = np.gradient(H, px)
        gy = -gy
        nz = 1 / np.sqrt(1 + 1.7 * (gx * gx + gy * gy))
        nx, ny = -gx * 1.3 * nz, -gy * 1.3 * nz
        u = 2 * nz * (-.52 * nx + .85 * ny)
        L = np.interp(u, [-1, -.70, -.38, -.12, 0, .14, .42, .75, 1], [.20, .10, .17, .38, .54, .70, .98, 1.12, .92]).astype(np.float32)
        ar = np.exp(-((-D - b) / (.010 + px)) ** 2) * (.5 + .5 * np.clip(u * 3 + .6, -1, 1))              # arete du biseau, accrochee par la lumiere
        h, l = D.shape
        v = np.linspace(1, -1, h, dtype=np.float32)[:, None] * .75 - np.linspace(-1, 1, l, dtype=np.float32)[None] * .45      # chaque piece va du clair au sombre
        L = L * ao + .16 * ar + ton + s.ton + .06 * s.Y[z] + .10 * v + .085 * np.exp(-((v - .38 + .05 * s.N1[z]) / .16) ** 2)
        L = L * (1 + .035 * s.N1[z] + .022 * s.N2[z] + .022 * s.N3[z])
        C = rampe(L, s.R[mat]) if isinstance(mat, str) else rampe(L, mat)
        C += s.c * (np.clip(-ny * .85 + nx * .45 - .12, 0, 1) * .55 * (mat != "N"))[..., None]                                # la lueur de la voie remonte par dessous
        if ombre:
            k = flou(np.roll(a, int(.020 / px), 0), .024 / px) * ombre
            s.C[z] *= (1 - k)[..., None]
            s.G[z] *= (1 - k)[..., None]
            s.A[z] += (1 - s.A[z]) * k * .55
        if trait:
            k = np.clip(.5 - (D - trait) / px, 0, 1) * .80 * o
            s.C[z] *= (1 - k)[..., None]
            s.A[z] += (1 - s.A[z]) * k
        s.C[z] = s.C[z] * (1 - a)[..., None] + C * a[..., None]
        s.G[z] *= (1 - a)[..., None]
        s.A[z] += (1 - s.A[z]) * a
        s.M[z] = np.maximum(s.M[z], a)
        return d

    def m(s, d, **k):
        return s.pose(d, "M", **k)

    def p(s, d, **k):
        return s.pose(d, "P", **k)

    def a(s, d, **k):
        return s.pose(d, "A", **k)

    def r(s, d, **k):
        k = {"rugueux": 1., "b": .040, **k}
        s.nr = getattr(s, "nr", 0) + 1                                      # chaque bloc a sa pente
        a = s.nr * 2.4
        k.setdefault("rel", .11 * (math.cos(a) * s.X + math.sin(a) * s.Y))
        return s.pose(d + (.007 * s.N4 + .0025 * s.N2) * (d < 1), "R", **k)

    def noir(s, d, o=.88):
        """Creux grave : fond sombre, levre basse eclairee."""
        z = s._zone(d, .05)
        if z is None:
            return
        D = d[z]
        a = np.clip(.5 - D / s.px, 0, 1) * o
        l = np.exp(-(D / .012) ** 2) * (D > 0)
        l = np.clip(l - np.roll(l, -max(1, int(.012 / s.px)), 0), 0, 1) * 0 + l * np.clip(-np.gradient(flou(D, 1), axis=0) / s.px * -1, 0, 1)
        s.C[z] = s.C[z] * (1 - a)[..., None] + (s.c * .035 + .006) * a[..., None] + s.C[z] * (l * .5)[..., None]
        s.G[z] *= (1 - a)[..., None]
        s.A[z] += (1 - s.A[z]) * a

    def e(s, d, prof=.07, k=1.0, c=None, o=1., mod=None, doux=0., coeur=1., trait=0.):
        """Lumiere : bord sature, coeur blanc, et une lueur autour."""
        z = s._zone(d, max(.02, doux + .01))
        if z is None:
            return d
        c = s.c if c is None else rgb(c)
        D = d[z]
        if trait:
            q = np.clip(.5 - (D - trait) / s.px, 0, 1) * .8
            s.C[z] *= (1 - q)[..., None]
            s.A[z] += (1 - s.A[z]) * q
        t = np.clip(-D / prof, 0, 1)
        a = (np.clip(.5 - D / s.px, 0, 1) if not doux else seuil(doux, -doux, D)) * o
        if mod is not None:
            t, a = t * np.clip(mod[z], 0, 1), a * np.clip(mod[z] * 1.4, 0, 1)
        V = c / c.max()
        K = rampe(t * coeur, [(0, V ** 1.3 * .80), (.35, mele(V, np.ones(3), .16)), (.70, mele(V, np.ones(3), .60)), (1, mele(V, np.ones(3), .94))])
        s.C[z] = s.C[z] * (1 - a)[..., None] + K * a[..., None]
        s.A[z] += (1 - s.A[z]) * a
        s.G[z] = s.G[z] * (1 - a)[..., None] + V * (a * k * (.45 + .55 * t))[..., None]
        return d

    def halo(s, x, y, r, k=.6, c=None, p=1.7, e=1.):
        """Clarte diffuse, posee derriere ce qui suit."""
        c = s.c if c is None else rgb(c)
        v = k * np.exp(-(np.hypot(s.X - x, (s.Y - y) / e) / r) ** p) * s.bord
        if s.clip is not None:
            v = v * s.clip
        s.C = s.C + (c / c.max() * v[..., None] * (1 - .3 * s.C)).astype(np.float32)
        s.A = np.maximum(s.A, np.clip(v * .95, 0, 1))

    def souffle(s, g, P, w, k=1., c=None, stries=7., seed=0, queue=1.2, tete=.06, n=8, coeur=.8, doux=1.4):
        """Trainee d'energie striee dans le sens du trait ; elle s'eteint vers le debut."""
        D, T, V = g.trait_(P, w, n)
        c = s.c if c is None else rgb(c)
        c = c / c.max()
        r = np.random.default_rng(seed)
        S = np.zeros_like(D)
        for i in range(5):                                                  # stries : ondes longues en travers du trait
            S += np.sin(V * stries * (1 + i * .63) + r.uniform(0, 7) + 2.2 * np.sin(T * r.uniform(2, 6) + r.uniform(0, 7))) / (1 + i * .5)
        S = np.clip(.52 + S * .26, 0, 1)
        I = np.clip(1 - np.abs(V), 0, 1) ** (1 / doux) * (D < 0) * np.maximum(T, 1e-4) ** queue * seuil(1.0, 1 - tete, T) * (.25 + .95 * S)
        I = np.clip(I * k, 0, 1.15)
        K = rampe(I * coeur, [(0, c ** 1.4 * .5), (.4, c), (.75, mele(c, np.ones(3), .45)), (1, mele(c, np.ones(3), .9))])
        a = np.clip(I * 1.25, 0, 1)
        s.C = s.C * (1 - a)[..., None] + K * a[..., None]
        s.G = s.G * (1 - a * .6)[..., None] + c * (a * .35)[..., None]
        s.A += (1 - s.A) * a

    def eclairs(s, g, p0, p1, seed=0, w=.018, amp=.17, prof=5, k=1., branches=2):
        r = np.random.default_rng(seed)

        def ligne(a, b, m):
            P = [np.asarray(a, float), np.asarray(b, float)]
            for _ in range(m):
                Q = [P[0]]
                for u, v in zip(P, P[1:]):
                    e = v - u
                    Q += [(u + v) / 2 + np.array((-e[1], e[0])) * r.normal() * amp, v]
                P = Q
            return np.array(P)
        A = ligne(p0, p1, prof - 1)
        L = [g.trait(A, [w, w * .8, w * .35], vif=True)]
        for _ in range(branches):
            q = A[int(r.uniform(.2, .8) * len(A))]
            t = math.radians(r.choice((-1, 1)) * r.uniform(22, 55))
            v = (np.asarray(p1, float) - p0) * r.uniform(.2, .4)
            L.append(g.trait(ligne(q, q + (v[0] * math.cos(t) - v[1] * math.sin(t), v[0] * math.sin(t) + v[1] * math.cos(t)), 2), [w * .6, w * .15], vif=True))
        s.e(ou(*L), w * .8, k)

    def grains(s, n, x, y, R, seed=0, t=.016, d=None, ouv=35, r0=.3, k=1.):
        """Eclats de lumiere en losange, projetes du centre ou dans une direction."""
        r = np.random.default_rng(seed)
        for _ in range(n):
            a = r.uniform(0, 360) if d is None else d + r.normal() * ouv
            q, z = R * (r0 + (1 - r0) * r.random() ** .7), t * r.uniform(.45, 1.5)
            u, v = x + math.cos(math.radians(a)) * q, y + math.sin(math.radians(a)) * q
            if max(abs(u), abs(v)) > .92:
                continue
            g = s.g(u, v, a)
            s.e((np.abs(g.x) / 2.6 + np.abs(g.y) - z) * .9, z * .8, k)

    def cuire(s, lueur=1.0, net=.35):
        z = s.sup
        P, A, G = reduit(s.C, z), reduit(s.A, z), reduit(s.G, z)
        n = s.n
        G = (flou(G, n * .010) * .30 + flou(G, n * .028) * .42 + flou(G, n * .060) * .46) * lueur * s.lum
        if s.clip is not None:
            M = reduit(s.M, z)                                              # la lueur de la voie cerne l'embleme
            G = G + s.c * (flou(M, n * .045) * .42 * (1 - M))[..., None]
            G = G * reduit(s.clip, z)[..., None]
        else:
            G = G * reduit(s.bord, z)[..., None]
        P = P + G * (1 - .45 * np.clip(P, 0, 1))
        F = np.maximum(A, np.clip(G.max(2) * 1.05, 0, 1))
        P = P + net * (P - flou(P, 1)) * (A > .98)[..., None]
        P = np.clip(P, 0, None)
        vide = flou(P, n * .03) / np.maximum(flou(F, n * .03), 1e-3)[..., None]                               # couleur prolongee sous la transparence
        C = np.where(F[..., None] > .004, P / np.maximum(F, 1e-4)[..., None], np.where(vide.max(2, keepdims=True) > 0, vide, s.c))
        return np.concatenate([np.clip(C, 0, 1), np.clip(F, 0, 1)[..., None]], 2)


# ================================================================== Pieces communes
def epee(E, g, L=1.3, w=.10, mat="P", manche="M", gd=.30, mn=.34, b=.026, ton=0., gorge=True):
    """Epee pointe vers +y, origine a la garde."""
    k = g.k
    E.pose(g.boite(0, -mn / 2, w * .42, mn / 2), "A", b=w * .4 * k, rond=True, creux=[(np.abs(((g.y + 9) % .09) - .045) * k, .012 * k, .7)])
    E.pose(g.poly([(-w, -.02), (-w * .92, L - w * 2.6), (0, L), (w * .92, L - w * 2.6), (w, -.02)]), mat, b=b * k, rel=-np.abs(g.x) * k * .62, ton=ton,
           creux=[(np.abs(g.x) * k, w * .22 * k, .95 * seuil(L * .80, L * .25, g.y) * (g.y > -.05))] if gorge else ())
    E.pose(g.forme([(-gd, .10, 1), (-gd * .5, .05), (0, .09), (gd * .5, .05), (gd, .10, 1), (gd * .92, -.02), (gd * .4, -.09), (0, -.10), (-gd * .4, -.09), (-gd * .92, -.02)]), manche, b=.035 * k)
    E.pose(g.rond(0, -mn - .03, w * .72), manche, b=w * .6 * k, rond=True)


def dague(E, g, L=.95, w=.12, mat="M", garde="A", ton=0., coeur=False):
    """Dague en feuille, pointe vers -y, origine a la garde."""
    k = g.k
    E.pose(g.boite(0, .19, w * .34, .17), garde, b=w * .3 * k, rond=True, creux=[(np.abs(((g.y + 9) % .085) - .04) * k, .012 * k, .7)])
    E.pose(g.rond(0, .39, w * .52), garde, b=w * .4 * k, rond=True)
    d = g.forme([(-w * .72, 0, 1), (-w, -.28 * L), (-w * .72, -.62 * L), (0, -L, 1), (w * .72, -.62 * L), (w, -.28 * L), (w * .72, 0, 1)])
    E.pose(d, mat, b=.024 * k, rel=-np.abs(g.x) * k * .7, ton=ton)
    if coeur:
        E.e(g.poly([(-w * .16, -.10 * L), (0, -.72 * L), (w * .16, -.10 * L)]), .02 * k, .9)
    E.pose(g.forme([(-w * 2.1, .11, 1), (-w * .9, .015), (0, .055), (w * .9, .015), (w * 2.1, .11, 1), (w * 1.3, -.07), (0, -.09), (-w * 1.3, -.07)]), garde, b=.03 * k, ton=.08)


def feuille(E, g, x, y, a, L, w, mat="M", ton=0., b=.035, nerv=True, trait=.016, ombre=.62):
    h = g(x, y, a)
    d = h.forme([(0, 0, 1), (.28 * L, w * .92), (.62 * L, w * .74), (L, 0, 1), (.62 * L, -w * .74), (.28 * L, -w * .92)], 5)
    E.pose(d, mat, b=b * h.k, rel=-np.abs(h.y) * h.k * .55, ton=ton, creux=[(np.abs(h.y) * h.k, .020, .9 * seuil(L * .92, L * .40, h.x))] if nerv else (), trait=trait, ombre=ombre)


def aile(E, g, L=1., n=6, a0=82, a1=-8, mat="P", w=.105, ton=0., dos=True):
    """Aile a droite de l'origine : longues plumes en eventail, petites plumes par-dessus, bord d'attaque."""
    for rang, (q, f, m) in enumerate(((1., 1., n), (.60, .92, n - 1))):
        for i in range(m):
            t = i / max(1, m - 1)
            a, l = a1 + (a0 - a1) * t, L * q * (.50 + .50 * t ** .8)
            o = (.04 + .15 * L * t * (1 - .5 * rang), .02 + .16 * L * t * (1 - .4 * rang))
            h = g(o[0], o[1], a)
            W = w * f * L
            d = h.forme([(0, -W * .5, 1), (l * .45, -W), (l * .84, -W * .74), (l, W * .30, 1), (l * .72, W * .86), (l * .3, W * .7), (0, W * .5, 1)], 5)
            E.pose(d, mat, b=.028 * h.k, ton=ton + (.05 if rang else -.05) + .02 * i, rel=-np.abs(h.y) * h.k * .28, creux=[(np.abs(h.y) * h.k, .012, .8 * seuil(l * .95, l * .35, h.x) * seuil(0, l * .15, h.x))], ombre=.7)
    if dos:
        E.pose(g.trait([(-.02, -.05), (.12 * L, .14 * L), (.24 * L, .34 * L)], [.075 * L, .072 * L, .03 * L]), "M", b=.05 * g.k, rond=True)


def botte(E, g, mat="M", semelle="A", revers="P", garde=True):
    """Botte de profil, pointe a droite ; tige cintree, talon, revers en pointe, plaque de tibia."""
    k = g.k
    E.pose(g.forme([(-.54, -.58, 1), (.40, -.58), (.98, -.54, 1), (.94, -.72, 1), (.50, -.76), (.10, -.70), (-.14, -.68, 1), (-.18, -.92, 1), (-.52, -.92, 1)]), semelle, b=.03 * k)
    f = [(-.42, .84, 1), (.16, .84, 1), (.08, .44), (.08, .12), (.26, -.12), (.60, -.24), (.90, -.38), (.99, -.58, 1), (.50, -.62), (-.10, -.60), (-.54, -.62, 1), (-.55, -.36), (-.43, -.08), (-.36, .36)]
    E.pose(g.forme(f), mat, b=.07 * k, creux=[(g.trait([(-.46, -.10), (-.18, -.20), (.10, -.06), (.20, .02)], .001), .024 * k, .9), (g.trait([(-.52, -.32), (-.10, -.42), (.30, -.34), (.42, -.18)], .001), .024 * k, .8)])
    if garde:
        E.pose(g.forme([(.14, .56, 1), (.20, .20), (.36, -.02), (.70, -.18, 1), (.40, -.24), (.12, -.10), (-.02, .16), (-.06, .56, 1)]), "P", b=.04 * k, trait=.012)
    if revers:
        E.pose(g.forme([(-.52, .94, 1), (-.14, .88), (.26, .96, 1), (.24, .66, 1), (-.10, .42, 1), (-.44, .64, 1)]), revers, b=.045 * k)


def crane(E, g, mat="M", dents=True):
    k = g.k
    h = [(0, .84), (.42, .75), (.68, .36), (.62, -.04), (.40, -.24), (.38, -.62), (.20, -.76)]
    E.pose(g.forme(h + [(-x, y) for x, y in h[:0:-1]]), mat, b=.10 * k, rond=True,
           creux=[(ou(*[g.boite(x, -.62, .001, .13) for x in (-.24, -.08, .08, .24)]), .022 * k, .9)] if dents else ())
    for q in g.cotes():
        E.noir(q.forme([(.10, .02), (.20, .22), (.42, .24), (.50, .06), (.36, -.10), (.18, -.10)]))
    E.noir(g.forme([(0, -.10, 1), (.10, -.32), (-.10, -.32)]))


def flamme(E, g, mat=None, k=1.0):
    """Flamme a trois langues, bas arrondi ; dehors saturee, dedans claire."""
    P = [(0, -.86), (.42, -.74), (.62, -.34), (.56, .04), (.68, .36, 1), (.36, .18), (.30, .44), (.06, .96, 1), (-.06, .52), (-.30, .26), (-.44, .46, 1), (-.62, .04), (-.62, -.40), (-.40, -.76)]
    d = g.forme(P)
    if mat:
        E.pose(d, mat, b=.09 * g.k, rond=True)
    else:
        E.e(d, .30 * g.k, .9 * k, coeur=.55)
    E.e(g(.0, -.30, 0, .52).forme(P), .20 * g.k, k, trait=.0)


def medaillon(E, rim="A"):
    """Disque sombre, rebord fin ; la lumiere de la voie dort au centre."""
    g, c = E.g, E.c
    d = g.rond(0, 0, .955)
    r = np.hypot(E.X, E.Y)
    E.pose(d, "A", b=.036, ton=-.16, ombre=.0, trait=.022)
    E.pose(g.anneau(0, 0, .905, .014), "M", b=.013, ombre=0, trait=0, ton=-.12)
    i = g.rond(0, 0, .865)
    a = np.clip(.5 - i / E.px, 0, 1)
    F = (c ** 1.5 * .10 + rgb("0A0C10") * .75) * (1 + .20 * E.N1 + .10 * E.N2)[..., None] * (1.12 + .25 * E.Y[..., None])
    F = F + c ** 1.3 * (.20 * np.exp(-(r / .52) ** 2))[..., None]
    F = F * (1 - .62 * np.exp(i / .055) * (1 + .5 * E.Y))[..., None]                                             # le bord porte son ombre
    F = F + c * (.13 * np.exp(-((r - .795) / .009) ** 2) * (.55 - .45 * E.Y))[..., None]
    E.C = E.C * (1 - a)[..., None] + np.clip(F, 0, 1) * a[..., None]
    E.clip, E.M[:] = np.clip(.5 - g.rond(0, 0, .875) / E.px, 0, 1), 0
    return g(0, 0, 0, SEUL)


# ================================================================== ACIER
def r0_0(E, g):
    """Trois coups : trois lames qui se croisent, un eclat au croisement."""
    E.halo(0, -.10, .75, .34)
    for i, (a0, a1, R) in enumerate(((200, 60, .82), (-30, 112, .90))):
        a = np.radians(np.linspace(a0, a1, 9))
        E.souffle(g, np.c_[np.cos(a) * R, np.sin(a) * R * .92 - .02], [.01, .07, .13, .10, .01], .85, seed=i + 3, stries=5)
    for a, L in ((42, 1.42), (-42, 1.42), (0, 1.46)):
        q = math.radians(a)
        c = (math.sin(q) * .46, -.26 - math.cos(q) * .30)
        epee(E, g(c[0], c[1], a), L, .115 if a else .13, "P" if a == 0 else "M", "M", .27, .26, ton=.03)
    E.e(g.etoile(0, .03, 4, .30, .045), .05, 1.1)
    E.e(g.etoile(0, .03, 4, .17, .04, 45), .05, 1.)
    E.grains(16, 0, .03, .8, 4, .014)


def r0_1(E, g):
    """Souffle de bataille : cor de guerre dont le souffle est une flamme."""
    E.halo(.25, .35, .70, .36)
    E.souffle(g, [(.50, .30), (.56, .66), (.34, .98), (-.10, .90)], [.10, .20, .12, .01], .8, seed=2, queue=-.2, tete=.9, stries=5)
    fl = [(.26, .18, 1), (.10, .52), (.24, .74), (.12, 1.0, 1), (.46, .84), (.52, .66), (.60, .92, 1), (.80, .62), (.78, .40), (.98, .46, 1), (.92, .12), (.66, -.06, 1)]
    E.e(g.forme(fl), .30, .9, coeur=.62)
    E.e(g.forme([(.36, .22, 1), (.30, .46), (.44, .74, 1), (.54, .50), (.70, .58, 1), (.72, .32), (.62, .10, 1)]), .16, 1.0)
    P = [(-.92, .22), (-.86, -.16), (-.60, -.48), (-.22, -.56), (.14, -.36), (.40, -.02), (.52, .20)]
    d, t, v = g.trait_(P, [.045, .075, .115, .155, .20, .26, .33], 8)
    d = np.maximum(d, (g(.47, .13, -34).y - .06) * g.k)
    E.m(d, b=.13, rond=True, creux=[(np.abs(v * .2 - .035 * k), .010, .5) for k in (-2, 1)])
    for t0, w in ((.20, .030), (.47, .038), (.76, .040)):                    # frettes
        E.pose(np.maximum(d - .022, (np.abs(t - t0) - w) * 1.9), "P", b=.024, ton=.03)
        E.pose(np.maximum(d - .010, (np.abs(t - t0) - w * .30) * 1.9), "A", b=.014, ombre=0, trait=0)
    h = g(.475, .135, -34)
    E.pose(h.ovale(0, .02, .37, .135), "P", b=.035)
    E.noir(h.ovale(0, .03, .29, .085))
    E.e(h.ovale(0, .035, .22, .055), .05, .8, doux=.03)
    E.p(g.trait([(-.94, .36), (-.92, .20)], [.075, .050]), b=.03)
    for x, y, s in ((-.72, -.62, 1),):                                      # sangle
        E.a(g.trait([(-.66, -.42), (-.60, -.80), (-.16, -.94), (.10, -.72), (.17, -.38)], [.030, .034, .034, .030]), b=.02, rond=True)
    E.grains(14, .5, .5, .55, 5, .014, 80, 55)


def r0_2(E, g):
    """Pas du bretteur : botte ailee, epee derriere."""
    E.halo(0, 0, .75, .30)
    for i in range(3):
        E.souffle(g, [(-.98 + .08 * i, -.88 + .17 * i), (-.60, -.86 + .17 * i), (-.30, -.84 + .17 * i)], [.004, .030, .012], 1., seed=i, queue=.5)
    epee(E, g(-.30, -.66, -40), 1.84, .115, "P", "M", .25, .22)
    aile(E, g(-.12, -.10, 0)(m=-1), .98, 6, 72, -8, "P")
    h = g(.12, -.12, 0, .84)
    botte(E, h, revers="M")
    E.m(h.trait([(-.44, -.02), (-.14, -.12), (.12, .04)], .062), b=.03)
    E.e(h(-.15, -.09, 45).boite(0, 0, .085, .085), .05, .9, trait=.02)


def r0_3(E, g):
    for h in g.cotes():
        for i in range(5):
            a = -66 + i * 32
            q = math.radians(a)
            feuille(E, h, math.cos(q) * .78, math.sin(q) * .84, a + 74, .52, .18, "P", ton=-.10)
        E.m(h.trait([(.32, .52), (.58, .50), (.54, .14), (.22, .02)], .058), b=.03)
    E.m(ou(g.forme([(-.42, .72, 1), (.42, .72, 1), (.38, .24), (.10, -.12), (.08, -.34, 1), (-.08, -.34, 1), (-.10, -.12), (-.38, .24)]),
           g.forme([(-.11, -.30, 1), (.11, -.30, 1), (.34, -.62, 1), (-.34, -.62, 1)])), b=.055, ton=.08, creux=[(g.boite(0, .53, .40, .001), .03, .9)])


def r0_4(E, g):
    E.m(g.goutte(0, -.26, .66), b=.09, rond=True, creux=[(np.abs(g.goutte(0, -.26, .54)), .022, .7)])
    E.p(g.poly([(0, .42), (.36, -.02), (.145, -.02), (.145, -.60), (-.145, -.60), (-.145, -.02), (-.36, -.02)]), b=.035, trait=.034, ton=.06)


def r0_5(E, g):
    for h in g.cotes():                                                     # deux crocs sertis de part et d'autre de la lame
        E.p(h.forme([(.30, .62, 1), (.78, .62, 1), (.84, .24), (.72, -.22), (.40, -.66, 1), (.44, -.24), (.36, .16)]), b=.10, rond=True, ton=.03)
        E.m(h.forme([(.26, .84, 1), (.80, .80, 1), (.86, .56), (.80, .44, 1), (.54, .50), (.28, .42, 1), (.24, .60)]), b=.045, ton=-.06)
    E.m(g.poly([(-.155, .56), (-.165, -.62), (0, -1.0), (.165, -.62), (.155, .56)]), b=.026, rel=-np.abs(g.x) * .6, trait=.03, ton=.02)
    E.m(g.poly([(-.25, .52), (.25, .52), (.25, .64), (-.25, .64)], .03), b=.03, trait=.03)
    E.a(g.boite(0, .82, .070, .15), b=.04, rond=True)
    E.e(g.goutte(0, -.16, .135), .07, 1., trait=.035)


def r0_6(E, g):
    for i, (x, h, w) in enumerate(((-.62, .58, .15), (-.10, .76, .18), (.48, .94, .21))):
        E.pose(g.poly([(x - w * .9 - .10, h), (x + .36, 0), (x - w * .9 - .10, -h), (x - w * .1 - .02 + .0, -h * .10), (x - .03, 0), (x - w * .1 - .02, h * .10)]) if False else
               g.poly([(x - .34, h), (x + .40, 0), (x - .34, -h), (x + .40 - 2.2 * w, 0)]), "P" if i == 2 else "M", b=.035, ton=(-.12, 0., .02)[i])


def r0_7(E, g):
    E.m(g.poly([(-.80, -.62), (-.92, .44), (-.46, .02), (0, .80), (.46, .02), (.92, .44), (.80, -.62)], .03), b=.05, creux=[(g.boite(0, -.40, .84, .001), .026, .9)])
    for x, y in ((-.92, .50), (0, .88), (.92, .50)):
        E.p(g.rond(x, y, .11), b=.06, rond=True)
    E.e(g.goutte(0, -.16, .24), .12, .9, trait=.05)
    for x in (-.52, .52):
        E.p(g(x, -.56, 45).boite(0, 0, .075, .075), b=.025)


def r0_8(E, g):
    E.a(g.poly([(-.36, -.40), (.40, -.40), (.54, -.92), (-.50, -.92)], .02), b=.05, creux=[(g.boite(.02, -.70, .6, .001), .026, .9)])
    E.m(g.poly([(-.60, .10), (.62, .10), (.56, -.44), (-.46, -.44)], .05), b=.05)
    for i in range(4):
        x = -.50 + i * .335
        E.pose(g.boite(x, .36 + (.06 if i in (1, 2) else 0), .150, .40, .09), "M", b=.05, creux=[(g.boite(x, .30, .2, .001), .026, .8)])
    E.p(g.trait([(-.60, -.10), (-.30, -.14), (.16, -.12)], [.17, .165, .145]), b=.06, creux=[(g.boite(-.16, -.12, .001, .2), .024, .7)])


def r0_9(E, g):
    h = g(-.14, -.24, 6, .88)
    crane(E, h)
    E.noir(g.poly([(-.02, .42), (.05, .14), (-.04, .02), (.06, -.22), (.0, -.06), (-.12, .05), (-.05, .18), (-.14, .42)]))
    k = g(.06, .56, 30)
    E.a(k.boite(.42, .0, .60, .058, .03), b=.035, rond=True)
    E.p(k.forme([(-.16, .15, 1), (.16, .15, 1), (.15, -.10), (.46, -.36, 1), (.24, -.50), (0, -.54), (-.24, -.50), (-.46, -.36, 1), (-.15, -.10)]), b=.05, trait=.036)


def r0_10(E, g):
    q = g(0, .10, 0, .98)
    E.a(q.forme([(0, .92), (.46, .80), (.72, .36), (.74, -.16), (.58, -.60, 1), (.26, -.80, 1), (.10, -.30), (-.10, -.30), (-.26, -.80, 1), (-.58, -.60, 1), (-.74, -.16), (-.72, .36), (-.46, .80)]), b=.08, ton=.10)
    E.m(q.forme([(0, 1.02), (.13, .92), (.12, .40), (.09, .10, 1), (-.09, .10, 1), (-.12, .40), (-.13, .92)]), b=.05, rond=True)
    for h in q.cotes():
        E.m(h.forme([(.60, .40, 1), (.92, .40), (1.0, .92, 1), (.76, .70), (.52, .70, 1)]), b=.05)
        E.noir(h.poly([(.14, .10), (.60, .26), (.58, .06), (.14, -.08)]), .96)
        E.e(h.poly([(.22, .078), (.54, .185), (.53, .105), (.22, .00)]), .03, 1.)
    s = g(0, -.70)
    E.p(s.poly([(-.12, 0), (-.12, .72), (0, 1.0), (.12, .72), (.12, 0)]), b=.028, trait=.05, rel=-np.abs(s.x) * .6, ton=.08)
    E.p(s.boite(0, -.02, .27, .055, .03), b=.03, trait=.03)
    E.p(s.boite(0, -.17, .050, .12, .03), b=.03, trait=.03)


def r0_11(E, g):
    P = [(-.72, .74, 1), (-.30, .78), (0, .92, 1), (.30, .78), (.72, .74, 1), (.72, .10), (.46, -.48), (0, -.86, 1), (-.46, -.48), (-.72, .10)]
    d = g.forme(P)
    f = [(.30, 1.2), (.12, .66), (.30, .42), (.02, .16), (.18, -.10), (-.10, -.34), (.02, -.60), (-.06, -1.2)]
    fente = g.trait(f, .050, vif=True)
    trou = g.poly([(.34, 1.1), (.30, .50), (.52, .62), (.60, .36), (.80, .44), (1.1, 1.1)])
    E.m(sauf(d, fente, trou), b=.055, creux=[(np.abs(d + .13), .024, .8)])
    E.p(g(.70, .72, 24).poly([(-.18, -.16), (.16, -.20), (.18, .12), (-.06, .20)]), b=.04)
    for h in g.cotes():
        E.a(h.poly([(.10, -.98), (.86, -.98), (.60, -.78), (.40, -.86), (.26, -.74)]), b=.03)


# ================================================================== TRAQUE
def r1_0(E, g):
    """Decharge : une serre d'acier dont chaque doigt est un eclair recourbe."""
    E.halo(0, -.10, .80, .40)
    for i, (p, q) in enumerate((((-.90, -.40), (-.40, -.90)), ((-.40, -.90), (.40, -.92)), ((.40, -.90), (.92, -.38)), ((-.62, -.05), (-.10, -.34)), ((.10, -.34), (.66, -.06)))):
        E.eclairs(g, p, q, 5 + i, .012, .20, 5, 1., 2)
    F = [(-60, .28, .44, 1.14, .150, .66), (60, .28, .44, 1.14, .150, .66), (-21, .15, .32, 1.28, .175, .16), (21, .15, .32, 1.28, .175, .16)]
    for an, dx, y0, L, w, b in F:                                           # les doigts exterieurs s'ouvrent puis se referment
        s = 1 if an > 0 else -1
        h = g(s * dx, y0, an, 1., s).plie(-b / 1.3)
        P = [(-w * .8, .10), (w * .95, .10), (w * .60, -L * .30), (w * 1.35, -L * .33), (w * .60, -L * .62), (w * 1.05, -L * .645), (-w * .15, -L), (-w * .15, -L * .70), (-w * .72, -L * .66), (-w * .34, -L * .40), (-w * 1.15, -L * .36)]
        E.m(h.poly(P), b=.045, ton=.0)
        E.e(h.poly([(-w * .34, -.02), (w * .30, -.02), (w * .18, -L * .33), (w * .72, -L * .37), (w * .16, -L * .66), (w * .34, -L * .69), (-w * .08, -L * .93), (-w * .04, -L * .68), (-w * .30, -L * .62), (w * .0, -L * .38), (-w * .52, -L * .34)]), .035, 1.0)
    d = g(0, .10, 0, .86).forme([(-.30, .98, 1), (0, .86), (.30, .98, 1), (.52, .66), (.62, .36, 1), (.36, .32), (.26, .06, 1), (.10, .18), (0, .0, 1), (-.10, .18), (-.26, .06, 1), (-.36, .32), (-.62, .36, 1), (-.52, .66)])
    E.a(d, b=.06, ton=.02, creux=[(np.abs(d + .10), .018, .6)])
    E.m(g(0, .53, 45).boite(0, 0, .145, .145), b=.035)
    E.e(g(0, .53, 45).boite(0, 0, .092, .092), .07, 1.1)
    E.grains(18, 0, -.5, .8, 6, .013)


def r1_1(E, g):
    """Moisson noire : la faux et l'ame qu'elle prend."""
    E.halo(.25, -.25, .65, .42)
    a = np.radians(np.linspace(28, 186, 9))
    E.souffle(g, np.c_[-.02 + np.cos(a) * .82, -.02 + np.sin(a) * .80], [.01, .09, .16, .14, .02], .8, seed=4, stries=6)
    P = [(-.62, -.98), (-.36, -.52), (-.16, .06), (.10, .56), (.36, .92)]
    d, t, v = g.trait_(P, [.050, .055, .050, .055, .050])
    E.a(d, b=.045, rond=True, ton=.05, creux=[(np.abs(((t * 14) % 1) - .5) * .12 + 9 * (t > .52), .010, .8)])
    E.m(g.forme([(.52, .72, 1), (.30, .98), (-.16, .98), (-.62, .72), (-.96, .16, 1), (-.62, .42), (-.22, .54), (.12, .48), (.38, .40, 1)]), b=.050, ton=.02,
        creux=[(g.trait([(-.70, .56), (-.30, .76), (.14, .80), (.38, .72)], .001), .022, .8)])
    E.e(g.trait([(-.93, .17), (-.62, .400), (-.22, .515), (.10, .46), (.30, .40)], [.003, .014, .016, .012, .003]), .012, .9)
    E.p(g(.25, .62, -32).boite(0, 0, .13, .155, .03), b=.035)
    E.e(g(.25, .62, -32 + 45).boite(0, 0, .055, .055), .03, .8, trait=.016)
    q = g(.38, -.34, 0, 1.)                                                 # l'ame
    E.e(q.forme([(.02, -.52, 1), (.17, -.36), (.33, -.22), (.33, .04), (.18, .22), (.13, .40), (.30, .62, 1), (.02, .58), (-.14, .38), (-.17, .22), (-.33, .10, 1), (-.29, -.06), (-.34, -.22), (-.15, -.38)]), .28, 1.0, coeur=.58)
    E.e(q.forme([(.01, -.40, 1), (.20, -.20), (.20, .02), (.05, .20), (.04, .40, 1), (-.06, .22), (-.20, .02), (-.20, -.20)]), .20, .8, doux=.05, coeur=.8)
    for h in q.cotes():                                                     # un crane se devine dans la flamme
        E.noir(h.forme([(.045, -.09), (.07, .03), (.17, .05), (.225, -.02), (.19, -.12), (.10, -.15)]), .93)
        E.noir(h.trait([(.045, -.33), (.045, -.41)], .009), .75)
        E.noir(h.trait([(.115, -.30), (.105, -.37)], .008), .6)
    E.noir(q.forme([(0, -.15, 1), (.045, -.245), (0, -.225), (-.045, -.245)]), .9)
    E.souffle(g, [(.95, -.60), (.80, -.86), (.42, -.92), (.12, -.78)], [.01, .05, .07, .01], .8, seed=7, queue=.6)
    E.grains(12, .38, -.3, .55, 3, .013, 90, 50)


def r1_2(E, g):
    """Pluie de lames : cinq dagues tombent."""
    E.halo(0, -.10, .80, .34)
    L = [(-.44, .66, .62, -8, "A", -.05), (.50, .74, .60, -8, "A", -.05), (-.60, .22, .84, -10, "M", 0.), (.62, .26, .84, -10, "M", 0.), (.03, .34, 1.12, -9, "P", .02)]
    for i, (x, y, k, a, m, t) in enumerate(L):
        q = math.radians(a)
        for dx in (-.10, .10):
            p = np.array((x + dx * k, y + .20 * k))
            u = np.array((-math.sin(q), math.cos(q)))
            E.souffle(g, [p + u * .62 * k, p + u * .3 * k, p - u * .30 * k], [.003, .026, .030], .9, seed=i, queue=1.0, stries=3)
    for x, y, k, a, m, t in L:
        dague(E, g(x, y, a, k), 1.12, .165, m, "A" if m != "A" else "N", t, m != "A")
    E.grains(14, 0, -.6, .75, 8, .013, 90, 70)


def r1_3(E, g):
    E.m(g.forme([(-.96, -.86, 1), (-.92, -.46), (-.60, -.14), (-.34, .0), (-.30, .16, 1), (.10, .16, 1), (.14, .0), (.40, -.14), (.72, -.46), (.76, -.86, 1)]), b=.08, creux=[(g.trait([(-.10, -.02), (-.10, -.9)], .001), .028, .7), (g.trait([(-.62, -.28), (-.40, -.42), (-.34, -.7)], .001), .024, .6)])
    E.m(g.forme([(-.10, .82), (.14, .74), (.20, .46), (.12, .20), (-.10, .10), (-.32, .20), (-.40, .46), (-.34, .74)]), b=.12, rond=True)
    E.noir(g(.06, -.40, -50).ovale(0, .02, .24, .065))
    E.e(g(.06, -.40, -50).ovale(0, .02, .18, .032), .02, 1.)
    dague(E, g(.44, -.04, -50, 1.12), .52, .165, "P", "P", .04)
    E.e(g.goutte(-.02, -.70, .095), .05, 1., trait=.03)


def r1_4(E, g):
    d = g.forme([(-.98, .12, 1), (-.56, .62), (-.20, .74), (0, .62), (.20, .74), (.56, .62), (.98, .12, 1), (.52, -.44), (0, -.66), (-.52, -.44)])
    E.m(d, b=.07, rond=True)
    i = g.forme([(-.76, .13, 1), (-.40, .36), (0, .36), (.40, .36), (.76, .13, 1), (.40, -.24), (0, -.36), (-.40, -.24)])
    E.noir(i, .96)
    for h in g.cotes():
        E.p(h.forme([(.20, .40, 1), (.50, .37, 1), (.42, .02), (.30, -.32, 1), (.23, .02)]), b=.035, ton=.08)
        E.p(h.forme([(.02, .40, 1), (.17, .40, 1), (.10, .12, 1)]), b=.025)
        E.p(h.forme([(.12, -.36, 1), (.30, -.30, 1), (.20, -.06, 1)]), b=.025)
    E.e(g.goutte(.31, -.66, .14), .07, 1., trait=.04)


def r1_5(E, g):
    for i, (dx, w, l) in enumerate(((-.22, .10, .95), (.02, .17, 1.22), (.24, .10, .92))):
        q = g(-.10, -.18, -42)
        E.e(q.trait([(dx, 0), (dx * 1.1, l * .5), (dx * 1.05, l)], [w, w * .72, .004]), .12, .75, coeur=.75)
    r = np.random.default_rng(5)
    P = [(math.cos(a) * q, math.sin(a) * q) for a, q in zip(np.linspace(0, 2 * math.pi, 10)[:-1] + .2, .36 * r.uniform(.88, 1.12, 9))]
    h = g(-.16, -.22)
    E.m(h.poly(P, .02), b=.12, trait=.03, creux=[(h.trait([(-.24, .16), (-.04, .02), (-.10, -.24)], .001, vif=True), .026, 1.), (h.trait([(-.04, .02), (.24, .06)], .001, vif=True), .026, 1.)])
    for h in (g(-.18, -.62), g(-.18, -.62)(m=-1)):
        E.p(h.poly([(.16, -.16), (.36, -.08), (.62, .26), (.56, -.10), (.94, .02), (.70, -.28), (.10, -.30)]), b=.03)


def r1_6(E, g):
    E.m(g.forme([(-.98, -.06, 1), (-.50, .34), (0, .46), (.50, .34), (.98, -.06, 1), (.50, -.46), (0, -.56), (-.50, -.46)]), b=.05)
    i = g.forme([(-.80, -.07, 1), (-.42, .06), (0, .08), (.42, .06), (.80, -.07, 1), (.42, -.36), (0, -.43), (-.42, -.36)])
    E.noir(i, .97)
    E.e(et(g.rond(0, -.08, .33), i + .012), .16, .9, coeur=.72)
    E.noir(et(g.forme([(0, .30, 1), (.075, -.08), (0, -.46, 1), (-.075, -.08)]), i + .01), .96)
    E.m(g.forme([(-.98, -.04, 1), (-.52, .40), (0, .56), (.52, .40), (.98, -.04, 1), (.46, .05), (0, .03), (-.46, .05)]), b=.05, creux=[(g.trait([(-.70, .16), (-.36, .30), (0, .35), (.36, .30), (.70, .16)], .001), .026, .8)])
    for x, y, a in ((-.52, -.60, -25), (0, -.72, 0), (.52, -.60, 25)):
        E.p(g(x, y, a).poly([(-.055, .06), (.055, .06), (0, -.22)]), b=.02)
    E.p(g.trait([(-.72, .56), (-.36, .74), (0, .80), (.36, .74), (.72, .56)], [.012, .05, .058, .05, .012]), b=.025)


def r1_7(E, g):
    h = g(.18, .26, 138, 1.)
    E.p(ou(h.boite(0, .56, .150, .24), h.boite(0, .80, .225, .075, .03)), b=.035)
    d = fond_(h.rond(0, -.06, .54), h.boite(0, .36, .17, .22), .12)
    E.m(d, b=.05)
    E.noir(d + .080, .92)
    l = et(d + .105, (g.y - .36 + .03 * np.sin(g.x * 9)) * g.k)
    E.e(l, .26, .8, coeur=.70)
    for x, y, r in ((.34, .10, .070), (.10, .02, .050), (.42, -.10, .045), (.20, .22, .035)):
        E.noir(g.anneau(x, y, r, .014), .75)
    E.e(g.trait([(-.40, -.40), (-.47, -.56), (-.48, -.70)], [.085, .060, .035]), .06, 1., trait=.02)
    E.e(g.goutte(-.48, -.86, .115), .07, 1., trait=.03)


def oeil(E, g, fente=True):
    P = [(-1, 0, 1), (-.50, .46), (0, .62), (.50, .46), (1, 0, 1), (.50, -.46), (0, -.62), (-.50, -.46)]
    d = g.forme(P)
    k = g.k
    E.m(d, b=.11 * k)
    E.noir(d + .17 * k, .95)
    E.e(et(g.rond(0, 0, .40), d + .20 * k), .24 * k, .8, coeur=.8)
    E.noir(g.forme([(0, .36, 1), (.10, 0), (0, -.36, 1), (-.10, 0)]) if fente else g.rond(0, 0, .16), .95)


def r1_8(E, g):
    for x, y, a in ((0, .48, 0), (-.50, -.40, 14), (.50, -.40, -14)):
        oeil(E, g(x, y, a, .56))


def r1_9(E, g):
    q = g(-.02, .0, 0, 1.0)
    d = q.forme([(-.92, -.72, 1), (-.80, -.10), (-.72, .30), (-.60, .56), (-.70, 1.0, 1), (-.34, .72), (-.06, .64), (.18, .46), (.56, .42), (.90, .34, 1), (.96, .20), (.84, .06, 1), (.50, .04), (.14, -.02), (-.18, -.20, 1), (.10, -.44), (.52, -.60, 1), (.56, -.74), (.30, -.84), (-.10, -.80), (-.40, -.84), (-.62, -.98, 1)])
    E.m(d, b=.06, creux=[(q.trait([(-.56, .62), (-.44, .30), (-.52, .02), (-.36, -.34), (-.48, -.66)], .001), .026, .6)])
    for x, y, w, l in ((.70, .08, .085, -.38), (.46, .06, .07, -.20), (.26, .03, .07, -.18), (.07, -.03, .065, -.15)):
        E.p(q.poly([(x - w, y), (x + w, y), (x - .02, y + l)]), b=.022, trait=.02)
    for x, y, w, l in ((.42, -.56, .08, .32), (.20, -.48, .07, .18), (.02, -.38, .06, .14)):
        E.p(q.poly([(x - w, y), (x + w, y - .03), (x + .02, y + l)]), b=.022, trait=.02)
    E.noir(q.forme([(-.12, .34, 1), (.08, .42), (.18, .28, 1), (.02, .28)]))
    E.e(q.forme([(-.06, .335, 1), (.06, .38), (.13, .30, 1), (.02, .30)]), .03, 1.)


def r1_10(E, g):
    q = g(0, .02, 6)
    for P, w in (([(-.42, .0), (-.24, -.30), (-.44, -.50), (-.40, -.74)], [.12, .075, .05, .03]), ([(.30, .0), (.56, -.10), (.78, -.02), (.98, -.14)], [.12, .075, .05, .03])):
        E.pose(q.trait(P, w), "M", b=.04, ton=-.24, rond=True)
    d = q.forme([(1.04, .30, 1), (.84, .46), (.72, .54), (.70, .90, 1), (.54, .70), (.44, .84, 1), (.34, .56), (.10, .44), (-.20, .32), (-.46, .34), (-.64, .34), (-.86, .30), (-1.10, .02, 1), (-.92, .02), (-.70, .06), (-.66, -.10), (-.86, -.32), (-1.02, -.60, 1), (-.84, -.66, 1), (-.64, -.40), (-.38, -.22), (-.08, -.12), (.10, -.24),
                 (.30, -.50), (.54, -.74, 1), (.70, -.62, 1), (.54, -.40), (.46, -.14), (.56, .00, 1), (.66, .12), (.86, .06, 1), (.80, .19, 1), (1.02, .22, 1)])
    E.m(d, b=.055, rond=True, ton=.04, creux=[(q.trait([(-.52, .08), (-.36, -.08), (-.44, -.24)], .001), .022, .6), (q.trait([(.34, .30), (.22, .06), (.30, -.18)], .001), .022, .6)])
    E.noir(q.forme([(.70, .37, 1), (.78, .43), (.86, .37, 1), (.78, .33)]))
    for y, x0, x1 in ((.52, -.62, -.20), (-.86, -.55, .10), (.70, -.30, .14)):
        E.p(g.trait([(x0, y), (x1, y)], [.004, .030]), b=.015)


def r1_11(E, g):
    h = [(0, .34), (.18, .46), (.44, .74), (.74, .98, 1), (.80, .48), (.72, .16), (.90, -.10, 1), (.52, -.30), (.24, -.70), (0, -.94)]
    E.m(g.forme(h + [(-x, y, *r) for x, y, *r in h[-2:0:-1]]), b=.06, creux=[(g.boite(0, -.25, .001, .45), .024, .6)])
    for q in g.cotes():
        E.p(q.forme([(.88, -.10, 1), (.48, -.04), (.16, -.30), (.03, -.70), (.10, -.80, 1), (.26, -.66), (.52, -.30)]), b=.03, ton=-.02, trait=.01)
        E.noir(q.forme([(.34, .44, 1), (.62, .76, 1), (.66, .42), (.58, .28, 1)]))
        E.noir(q.forme([(.10, -.08, 1), (.30, .16), (.62, .20, 1), (.46, -.02), (.26, -.12)]))
        E.e(q.forme([(.22, -.03, 1), (.34, .09), (.50, .12, 1), (.40, .0), (.30, -.05)]), .03, .9)
    E.noir(g.forme([(-.13, -.70), (.13, -.70), (.06, -.90), (-.06, -.90)]))
    E.e(g.forme([(0, .30, 1), (.075, .12), (0, -.06, 1), (-.075, .12)]), .04, .7, trait=.02)


# ================================================================== ARCANE
def r2_0(E, g):
    """Esprit gardien : petit etre de lumiere aile."""
    E.halo(0, .10, .85, .42)
    for h in g.cotes():
        aile(E, h(.08, .02, 0), .96, 6, 66, -2, "P", .115, dos=False)
        q = h(.05, -.12, 0)
        for i, (a, l) in enumerate(((-64, .56), (-42, .60), (-22, .58))):
            feuille(E, q, .04, -.02, a, l, .085, "M", ton=.02, nerv=True)
    E.souffle(g, [(.10, -.98), (-.10, -.78), (.06, -.50), (0, -.10)], [.004, .06, .12, .16], 1.0, seed=2, queue=.4, tete=.02)
    E.e(g.forme([(0, .30), (.17, .16), (.19, -.10), (.10, -.42), (.02, -.72), (.08, -.96, 1), (-.10, -.74), (-.12, -.42), (-.19, -.10), (-.17, .16)]), .17, 1.0, coeur=.82, trait=.012)
    E.e(g.forme([(0, .20), (.215, .30), (.21, .52), (.10, .64), (.05, .86, 1), (-.02, .68), (-.16, .62), (-.23, .46), (-.20, .28)]), .22, 1.1, coeur=.84, trait=.02)   # tete en flamme
    for h in g.cotes():
        E.noir(h.ovale(.095, .385, .036, .062, -12), .95)
        E.e(h.rond(.088, .405, .014), .012, .5)
    E.p(g.poly([(0, .10), (.075, -.02), (0, -.16), (-.075, -.02)]), b=.03)
    E.m(g.arc(0, .47, .43, 128, 52, [.004, .030, .036, .030, .004]), b=.02)
    E.grains(16, 0, 0, .95, 9, .014, None, 35, .5)


def r2_1(E, g):
    """Comete : noyau de glace, longue chevelure."""
    q = g(-.36, -.38, -45)
    E.halo(-.30, -.32, .62, .60)
    for i, (dx, w, l) in enumerate(((-.30, .12, 1.20), (.30, .13, 1.24), (-.15, .19, 1.66), (.15, .18, 1.58), (0, .30, 1.84))):
        E.souffle(q, [(dx * .50, l), (dx * 1.05, l * .55), (dx, .04)], [.004, w * .85, w], 1.35, seed=i + 1, queue=.55, tete=.02, stries=4, coeur=.72 + .06 * i)
    E.e(sauf(q.forme([(0, -.58), (.40, -.42), (.53, 0), (.50, .50, 1), (.33, .06), (-.33, .06), (-.50, .50, 1), (-.53, 0), (-.40, -.42)]), q.rond(0, 0, .385)), .06, .9)
    P = np.array([(-.06, -.46), (.24, -.38), (.38, -.08), (.27, .24), (.05, .50), (-.20, .33), (-.39, .05), (-.33, -.27)])       # noyau taille en amande, dans l'axe
    n = len(P)
    I = P * .46 + np.array((.02, -.05))
    for i in range(n):                                                      # une piece par facette
        a, b = i, (i + 1) % n
        m = (P[a] + P[b]) / 2
        m = np.array((m[0] * .707 + m[1] * .707, -m[0] * .707 + m[1] * .707))     # normale dans le repere de la toile
        t = float(np.dot(m / np.hypot(*m), (-.5, .86)))
        E.pose(q.poly([P[a], P[b], I[b], I[a]]), "P" if t > -.2 else "M", b=.012, ton=.20 * t - .10, trait=.010, ombre=.0)
    E.pose(q.poly(I), "P", b=.02, ton=.05, trait=.006, ombre=0)
    for i in range(n):
        E.e(q.trait([P[i], I[i]], [.004, .010], vif=True), .01, .5)
    E.e(q.poly(I * .62), .10, 1.1, doux=.05)
    for x, y, s, a in ((.28, -.10, .095, 20), (.0, .30, .08, 50), (.62, .20, .07, 10), (.24, .60, .06, 70), (.72, .70, .05, 40)):
        E.p(g(x, y, a).poly([(-s, 0), (0, s * .7), (s, 0), (0, -s * .7)]), b=.02)
    E.grains(20, .2, .2, .9, 5, .013, 45, 30)


def r2_2(E, g):
    """Ruee : trois ailettes qui tournent et jaillissent."""
    g = g(0, 0, 0, .90)
    E.halo(0, 0, .75, .42)
    for i in range(3):
        h = g(0, 0, i * 120 + 12)
        t = np.linspace(0, 1, 12)
        a = np.radians(-150 + 176 * t)
        r = .98 - .16 * t
        E.souffle(h, np.c_[np.cos(a) * r, np.sin(a) * r], [.004, .05, .10, .12, .02], .85, seed=i, stries=5, queue=1.1)
    for i in range(3):
        h = g(0, 0, i * 120 + 12)
        E.m(h.forme([(.05, .12, 1), (.32, .34), (.68, .30), (1.02, -.22, 1), (1.02, .30), (.74, .70), (.30, .90), (-.06, .86, 1), (.28, .70), (.40, .56), (.10, .42, 1)]), b=.05,
            creux=[(h.trait([(.24, .34), (.60, .46), (.88, .22)], .001), .024, .9)])
        E.e(h.trait([(.22, .32), (.58, .45), (.88, .20)], [.004, .018, .003]), .014, .9)
    E.e(g.rond(0, 0, .16), .12, 1.0, trait=.03)
    E.p(sauf(g.rond(0, 0, .225), g.rond(0, 0, .155)), b=.025)
    E.grains(18, 0, 0, 1.0, 4, .013, None, 0, .55)


def r2_3(E, g):
    h = g(0, 0, -24)
    e = sauf(h.ovale(0, 0, 1.04, .36), h.ovale(0, 0, .80, .185))
    E.p(e, b=.035)
    d = g.rond(0, 0, .58)
    E.m(d, b=.10, rond=True, trait=.03)
    E.noir(d + .11, .96)
    E.e(sauf(g.rond(0, 0, .40), g.rond(.09, .09, .37)), .07, 1.)
    E.p(np.maximum(e, h.y * h.k), b=.035, trait=.034)


def r2_4(E, g):
    d = g.goutte(0, -.28, .68)
    E.m(d, b=.09, rond=True)
    a = np.linspace(0, 1, 40)
    q = np.radians(100 - 560 * a)
    r = .50 * (1 - a) ** .8 + .03
    E.noir(g.trait(np.c_[np.cos(q) * r, -.32 + np.sin(q) * r], [.02, .085, .085, .06], vif=True), .9)
    E.e(g.trait(np.c_[np.cos(q) * r, -.32 + np.sin(q) * r], [.004, .045, .05, .035], vif=True), .035, .9)


def r2_5(E, g):
    d = g.forme([(-.40, .34, 1), (.40, .34, 1), (.52, -.10), (.86, -.70), (.92, -.90, 1), (.60, -.78), (.36, -.94, 1), (.12, -.80), (-.10, -.96, 1), (-.34, -.80), (-.62, -.92, 1), (-.78, -.80), (-.96, -.84, 1), (-.62, -.20)])
    pl = [(g.trait([(x0, .30), (x0 * 1.3, -.2), (x1, -.80)], .001), .035, 1.) for x0, x1 in ((-.26, -.56), (-.06, -.12), (.14, .30), (.30, .62))]
    E.m(d, b=.045, creux=pl)
    n = ou(g.rond(-.52, .40, .26), g.rond(-.20, .58, .31), g.rond(.22, .56, .29), g.rond(.54, .40, .25), g.rond(0, .34, .28))
    E.p(n, b=.11, rond=True, creux=[(g.arc(-.22, .52, .20, 200, 330, .001), .026, .7), (g.arc(.24, .50, .19, 210, 340, .001), .026, .7)])
    E.e(g(0, .24, 45).boite(0, 0, .11, .11), .06, .9, trait=.03)


def r2_6(E, g):
    for h in g.cotes():
        E.a(h.forme([(0, -.62, 1), (.50, -.52), (1.0, -.58, 1), (1.0, .12, 1), (.90, .12, 1), (0, -.10, 1)]), b=.03)
        E.p(h.forme([(.02, -.50, 1), (.26, -.38), (.56, -.36), (.92, -.44, 1), (.92, .22, 1), (.56, .30), (.24, .26), (.02, .10, 1)]), b=.035,
            creux=[(h.trait([(.20, .10 - i * .17), (.50, .15 - i * .17), (.78, .09 - i * .17)], .001), .024, .8) for i in range(3)])
    E.e(g.etoile(0, .60, 4, .40, .10), .09, 1.0, trait=.02)
    E.e(g.etoile(0, .60, 4, .20, .09, 45), .09, .8)
    for h in g.cotes():
        E.m(h(.42, .62, 45).boite(0, 0, .065, .065), b=.025)


def r2_7(E, g):
    def boucle(y, x0, x1, r, s, w):
        a = np.radians(np.linspace(-90, 175, 16)) * s
        P = [(x0, y), ((x0 + x1) / 2, y + .03 * s)]
        q = r * np.linspace(1, .62, 16)
        P += [(x1 + math.cos(b) * u, y + r * s + math.sin(b) * u) for b, u in zip(a, q)]
        return g.trait(P, [.008, w, w * 1.05, w, w * .7], 5)
    E.m(boucle(-.22, -.86, .16, .27, -1, .100), b=.05, rond=True)
    E.m(boucle(.42, -.62, .10, .24, 1, .095), b=.05, rond=True)
    E.p(boucle(.10, -1.0, .60, .30, 1, .115), b=.055, rond=True)


def r2_8(E, g):
    E.m(g.anneau(0, 0, .70, .095), b=.045)
    for i in range(4):
        h = g(0, 0, i * 90)
        E.p(h.poly([(-.115, 1.0), (.115, 1.0), (0, .38)]), b=.030, trait=.026)
    E.m(g.anneau(0, 0, .27, .05), b=.03)
    E.e(g(0, 0, 45).boite(0, 0, .105, .105), .06, 1.0)


def r2_9(E, g):
    flamme(E, g(0, .0, 0, 1.0), "M")


def r2_10(E, g):
    E.p(sauf(g.rond(-.14, .10, .84), g.rond(.20, .30, .74)), b=.06)
    h = g(-.30, -.84, 47)
    L, w = 1.52, .40
    d = h.forme([(0, 0, 1), (.34, .30), (.74, w), (1.14, .27), (L, 0, 1), (1.14, -.27), (.74, -w), (.34, -.30)])
    nv = [(h.boite(L * .42, 0, L * .42, .001), .034, 1.)] + [(h.trait([(x, 0), (x + .24, s * .25)], .001), .024, .8) for x in (.34, .64, .94) for s in (1, -1)]
    E.m(d, b=.05, rel=-np.abs(h.y) * h.k * .35, creux=nv, trait=.036, ton=.04)


def nuage(g, x=0., y=0., k=1.):
    h = g(x, y, 0, k)
    return ou(h.rond(-.52, -.04, .34), h.rond(-.14, .24, .44), h.rond(.34, .12, .38), h.rond(.66, -.10, .28), h.boite(.04, -.18, .72, .20, .19))


def r2_11(E, g):
    E.p(g.poly([(.12, .02), (-.36, -.46), (-.06, -.44), (-.26, -1.0), (.40, -.32), (.08, -.32), (.36, .02)]), b=.035, ton=.08)
    E.e(g.poly([(.12, -.02), (-.18, -.38), (.04, -.37), (-.10, -.72), (.22, -.38), (.0, -.38), (.24, -.02)]), .05, .6, o=.8)
    E.m(nuage(g, -.02, .36, 1.06), b=.13, rond=True, creux=[(g.arc(-.16, .56, .30, 190, 320, .001), .030, .8), (g.arc(.38, .44, .22, 200, 330, .001), .028, .7)])


# ================================================================== GRANIT
def bloc(E, g, p, q, w0, w1, r=.03, **k):
    """Bloc de pierre entre deux points."""
    p, q = np.array(p, float), np.array(q, float)
    u = q - p
    n = np.array((-u[1], u[0])) / np.hypot(*u)
    E.r(g.poly([p + n * (w0 - r), q + n * (w1 - r), q - n * (w1 - r), p - n * (w0 - r)], r), **k)


def r3_0(E, g):
    """Poigne des anciens : une main de pierre sort du sol, la seve luit entre les blocs."""
    E.halo(0, .05, .85, .40)
    D = [[(-.30, .10), (-.44, .42), (-.42, .66), (-.24, .84)], [(-.09, .16), (-.14, .56), (-.08, .82), (.08, .96)], [(.13, .15), (.20, .52), (.26, .76), (.18, .94)], [(.33, .05), (.52, .34), (.60, .56), (.52, .74)]]
    P = [(.42, -.42), (.74, -.14), (.72, .10), (.60, .20)]
    for F in D + [P]:                                                       # la lumiere d'abord, dans les joints
        E.e(g.trait(F[:3] + [tuple(np.array(F[2]) * .45 + np.array(F[3]) * .55)], [.10, .095, .080, .035], 4), .06, 1.3)
    E.e(g.forme([(-.40, -.50), (.42, -.50), (.42, .10), (-.36, .14)]), .1, .9)
    W = [.125, .118, .100, .055]
    for F in D:
        for i in range(3):
            a, b = np.array(F[i]), np.array(F[i + 1])
            u = (b - a) / np.hypot(*(b - a))
            bloc(E, g, a + u * .026, b - u * .020, W[i] * .99, W[i + 1] * 1.04, ton=.05 * i)
    bloc(E, g, (.40, -.44), (.70, -.18), .15, .13)
    bloc(E, g, (.735, -.13), (.725, .07), .125, .10, ton=.05)
    bloc(E, g, (.71, .10), (.58, .25), .095, .05, ton=.1)
    E.r(g.poly([(-.42, .10), (-.20, .16), (-.02, .13), (-.06, -.18), (-.40, -.20)], .015), b=.05)
    E.r(g.poly([(.03, .14), (.22, .14), (.40, .06), (.40, -.20), (.0, -.19)], .015), b=.05, ton=-.03)
    E.r(g.poly([(-.40, -.25), (.12, -.24), (.08, -.56), (-.30, -.58)], .015), b=.05, ton=-.03)
    E.r(g.poly([(.17, -.25), (.38, -.25), (.42, -.42), (.30, -.58), (.13, -.56)], .015), b=.045, ton=-.06)
    for i, (x, w, h, a) in enumerate(((-.62, .20, .24, 14), (-.28, .22, .20, 6), (.10, .24, .22, -4), (.46, .22, .22, -10), (.76, .16, .16, -18))):   # le sol souleve
        E.r(g(x, -.80, a).poly([(-w, -.16), (-w * .8, h * .6), (-w * .1, h), (w * .8, h * .5), (w, -.16)], .01), b=.045, ton=-.12)
    E.e(ou(g.anneau(-.21, -.02, .070, .011), g(-.21, -.02, 45).boite(0, 0, .024, .024)), .01, 1.)
    E.e(ou(g.trait([(.02, -.20), (.10, -.36), (.06, -.50)], [.010, .014, .004], vif=True)), .01, .7)
    E.grains(18, 0, -.2, .95, 6, .014, 90, 55)


def r3_1(E, g):
    """Contrecoup : le sol se leve en vague et se fend."""
    E.halo(.05, -.25, .80, .42)
    E.souffle(g, [(-1.0, -.60), (-.78, -.02), (-.28, .66), (.36, .92), (.86, .66)], [.01, .10, .16, .13, .01], .80, seed=3, stries=6, queue=.8)
    S = [(-.82, .36, .115, 10, -.2), (-.56, .68, .150, 8, .02), (-.22, 1.06, .185, 10, .20), (.18, 1.50, .215, 14, .34)]
    base = -.62
    for i, (x, h, w, a, b) in enumerate(S):                                 # dalles, de la plus petite a la crete
        q = g(x, base, a).plie(b)
        E.e(q.poly([(-w * 1.05, -.10), (-w * .5, h * .5), (w * .3, h * .5), (w * 1.05, -.10)]), .08, 1.0, doux=.04)
        P = [(-w, -.12), (-w * 1.02, h * .30), (-w * .92, h * .52), (-w * .60, h * .74), (w * .35, h), (w * .62, h * .72), (w * .86, h * .5), (w * .95, h * .3), (w * 1.05, -.12)]
        E.r(q.poly(P, .01), b=.045, ton=.02, creux=[(q.trait([(-w * .1, -.1), (w * .16, h * .30), (-w * .10, h * .52), (w * .35, h * .84)], .001, vif=True), .020, 1.)])
        E.e(q.trait([(-w * .1, -.1), (w * .16, h * .30), (-w * .10, h * .52), (w * .12, h * .68)], [.022, .014, .010, .003], vif=True), .012, 1.0)
    E.r(g(.80, .16, 24).poly([(-.13, -.09), (-.04, .13), (.12, .08), (.11, -.08), (.0, -.14)]), b=.045)
    E.r(g(.86, -.22, -10).poly([(-.10, -.07), (-.03, .10), (.10, .05), (.07, -.09)]), b=.035)
    E.r(g(.60, -.04, 40).poly([(-.07, -.06), (.0, .08), (.08, .0)]), b=.03)
    T = [((-.98, -.60), (-.60, -.96)), ((-.55, -.62), (-.24, -.97)), ((-.18, -.64), (.24, -.97)), ((.30, -.60), (.68, -.92)), ((.72, -.62), (.98, -.80))]
    E.e(g.poly([(-.98, -.60), (.98, -.60), (.80, -.90), (-.70, -.94)]), .1, .8)
    for i, ((x0, y0), (x1, y1)) in enumerate(T):                           # sol casse au premier plan
        E.r(g.poly([(x0, y0 - .02), (x0 + .36, y0 + (.04 if i % 2 else 0)), (min(1., x1 + .06), y1 + .10), (x1 - .02, y1), (x0 + .06, y1 + .10)], .01), b=.04, ton=-.10)
    E.grains(16, 0, -.4, .95, 7, .014, 80, 45)


def protege(E, h, lance=True):
    """Petite silhouette encapuchonnee, tenant sa lance."""
    if lance:
        E.a(h.trait([(.31, -.52), (.31, .52)], .022, vif=True), b=.015, rond=True, ton=.1)
        E.p(h.poly([(.31, .74), (.375, .56), (.31, .46), (.245, .56)]), b=.02)
    E.m(h.forme([(-.34, -.54, 1), (-.27, -.10), (-.12, .10), (.12, .10), (.27, -.10), (.34, -.54, 1), (.10, -.50), (0, -.56, 1), (-.10, -.50)]), b=.06, creux=[(h.trait([(0, .02), (0, -.6)], .001), .022, .9), (h.trait([(-.13, -.1), (-.19, -.6)], .001), .016, .6), (h.trait([(.13, -.1), (.19, -.6)], .001), .016, .6)])
    E.m(h.forme([(0, .52, 1), (.16, .34), (.19, .14), (.10, .0), (-.10, .0), (-.19, .14), (-.16, .34)]), b=.06, rond=True, ton=.05)
    E.noir(h.forme([(0, .34, 1), (.10, .22), (.09, .09), (0, .04), (-.09, .09), (-.10, .22)]), .96)
    E.e(ou(h.rond(-.040, .18, .020), h.rond(.040, .18, .020)), .012, 1.2)


def r3_2(E, g):
    """Gardien : un pavois, deux petites silhouettes a l'abri."""
    E.halo(0, .05, .85, .42)
    a = np.radians(np.linspace(205, -25, 14))
    E.souffle(g, np.c_[np.cos(a) * .88, .02 + np.sin(a) * .92], [.004, .05, .075, .05, .004], 1.1, seed=2, queue=.0, tete=.01, stries=3)
    P = [(-.54, .76, 1), (-.24, .80), (0, .96, 1), (.24, .80), (.54, .76, 1), (.58, .10), (.46, -.46), (0, -.92, 1), (-.46, -.46), (-.58, .10)]
    d = g.forme(P)
    E.p(d, b=.05)
    E.m(d + .085, b=.045, ton=-.10, creux=[(g.boite(0, 0, .001, .9), .022, .8)])
    E.e(np.abs(d + .085) - .006, .006, .5)
    q = g(0, .28, 0, .96)
    E.p(q.forme([(0, .40, 1), (.13, .13), (.36, 0, 1), (.13, -.13), (0, -.44, 1), (-.13, -.13), (-.36, 0, 1), (-.13, .13)]), b=.05, rel=-np.minimum(np.abs(q.x), np.abs(q.y)) * .7, ton=.04)
    E.e(q(0, 0, 45).boite(0, 0, .075, .075), .05, 1., trait=.018)
    for h in g.cotes():
        E.halo(.56 if h is not g else -.56, -.30, .30, .40)
    for h in g.cotes():
        protege(E, h(.54, -.36, 0, .92))
    E.r(g.forme([(-.98, -.88, 1), (-.80, -.78), (-.3, -.84), (0, -.78), (.3, -.84), (.80, -.78), (.98, -.88, 1), (.6, -.97), (-.6, -.97)]), b=.03, ton=-.08)
    E.grains(12, 0, .2, .95, 5, .014, 90, 70, .6)


def r3_3(E, g):
    t = ou(g.poly([(-.86, -.92), (-.76, .02), (-.92, .10), (-.92, .44), (-.72, .44), (-.72, .28), (-.56, .28), (-.56, .44), (-.36, .44), (-.36, .28), (-.20, .28), (-.20, .16), (.02, -.02), (-.10, -.20), (.10, -.42), (.02, -.92)]))
    E.r(t, b=.045, rugueux=.4, ton=.02, creux=[(g.boite(-.42, y, .5, .001), .020, .7) for y in (-.02, -.32, -.62)])
    E.noir(g.forme([(-.56, -.92, 1), (-.56, -.62), (-.44, -.48), (-.32, -.62), (-.32, -.92, 1)]))
    E.e(g.trait([(-.06, .10), (-.22, -.10), (-.10, -.26), (-.24, -.46)], [.06, .036, .03, .004], vif=True), .03, 1.)
    h = g(.32, .36, 38)
    E.a(h.boite(.0, -.52, .065, .62, .03), b=.04, rond=True)
    E.m(h.poly([(-.44, -.20), (-.44, .28), (-.30, .34), (.30, .34), (.44, .28), (.44, -.20), (.30, -.26), (-.30, -.26)]), b=.06, trait=.034, creux=[(np.abs(np.abs(h.x) - .24) * h.k, .022, .8)])
    for x, y, s in ((.20, -.16, .09), (.30, -.62, .075), (.10, .16, .06)):
        E.r(g(x, y, 30 * x * 10).boite(0, 0, s, s * .8), b=.03)


def r3_4(E, g):
    for h in g.cotes():                                                     # deux jets retombent
        E.p(h.trait([(.06, -.42), (.16, .02), (.44, .16), (.68, -.04), (.72, -.36)], [.055, .065, .065, .055, .03]), b=.035, rond=True)
    h = g(0, -.32, 90)
    d = h.forme([(0, 0, 1), (.34, .26), (.72, .38), (1.06, .22), (1.30, 0, 1), (1.06, -.22), (.72, -.38), (.34, -.26)])
    E.m(d, b=.05, rel=-np.abs(h.y) * h.k * .4, trait=.030, ton=.04, creux=[(h.boite(.52, 0, .52, .001), .032, 1.)] + [(h.trait([(x, 0), (x + .20, s * .22)], .001), .022, .8) for x in (.40, .70) for s in (1, -1)])
    for rx, ry, w in ((.94, .30, .055), (.52, .15, .05)):
        E.pose(sauf(g.ovale(0, -.62, rx, ry), g.ovale(0, -.62, rx - w * 2.0, ry - w * 1.5)), "M", b=.025, ton=.02)
    E.e(g.ovale(0, -.62, .22, .055), .04, .9)


def r3_5(E, g):
    for y, x0, l in ((.46, -1.0, .52), (0, -1.02, .40), (-.46, -1.0, .52)):
        E.m(g.trait([(x0, y), (x0 + l, y)], [.006, .060]), b=.03, ton=-.05)
    E.e(g.etoile(.60, 0, 9, .54, .20, 0), .16, .75, coeur=.8)
    h = g(.02, 0, 0)
    P = [(.10, .92, 1), (.38, .52), (.46, 0), (.38, -.52), (.10, -.92, 1), (-.22, -.72), (-.40, -.36), (-.46, 0), (-.40, .36), (-.22, .72)]
    d = h.forme(P)
    E.m(d, b=.06, trait=.036, creux=[(np.abs(d + .115), .022, .8)])
    E.p(h.ovale(.03, 0, .19, .26), b=.10, rond=True)
    for y in (.56, -.56):
        E.p(h.rond(.06, y, .070), b=.04, rond=True, trait=.012)


def r3_6(E, g):
    for i, (y, w, t) in enumerate(((-.62, .56, -.10), (-.18, .72, -.04), (.30, .90, .02))):
        h = g(0, y, 0, w)
        d = h.forme([(-1, .24, 1), (-.52, .56), (0, .68), (.52, .56), (1, .24, 1), (.92, -.12, 1), (.48, -.12), (0, -.42, 1), (-.48, -.12), (-.92, -.12, 1)])
        E.pose(d, "M", b=.055, ton=t, trait=.034, creux=[(np.abs(d + .085), .018, .5)])
        for q in h.cotes():
            E.p(q.rond(.70, .14, .075), b=.03, rond=True, trait=.012)
    E.p(g(0, .62, 45).boite(0, 0, .12, .12), b=.045)


def r3_7(E, g):
    E.m(g.coeur(-.06, .02, .84), b=.10, rond=True)
    a = np.radians(np.linspace(-90, 200, 16))
    q = .27 * np.linspace(1, .55, 16)
    P = [(-1.0, -.46), (-.55, -.36), (-.05, -.42)] + [(.42 + math.cos(b) * u, -.12 + math.sin(b) * u) for b, u in zip(a, q)]
    E.p(g.trait(P, [.010, .085, .10, .095, .06], 5), b=.05, rond=True, trait=.045, ton=.06)
    E.p(g.trait([(.30, -.74), (.62, -.70), (.94, -.52)], [.008, .055, .008]), b=.03, trait=.03)


def os_(E, g, mat="R"):
    d = ou(g.trait([(0, -.62), (0, .62)], [.155, .125, .155]), g.rond(-.15, .74, .20), g.rond(.15, .74, .20), g.rond(-.15, -.74, .20), g.rond(.15, -.74, .20))
    E.pose(d, mat, b=.075, trait=.032, ton=.08, creux=[(g.trait([(-.13, .30), (.02, .20), (-.04, .06), (.10, -.04)], .001, vif=True), .020, 1.), (g.trait([(.12, -.34), (.0, -.44), (.04, -.58)], .001, vif=True), .020, 1.)])


def r3_8(E, g):
    os_(E, g(0, 0, 45), "M")
    os_(E, g(0, 0, -45), "P")


def r3_9(E, g):
    for h in g.cotes():
        for P, w in (([(.02, -.10), (.24, -.34), (.56, -.42), (.92, -.70)], [.13, .110, .085, .014]), ([(.02, -.16), (.16, -.52), (.40, -.68), (.46, -.98)], [.12, .095, .075, .014])):
            E.m(h.trait(P, w), b=.04, rond=True, ton=-.04)
    E.m(g.trait([(0, .30), (.03, 0), (0, -.36), (.0, -.98)], [.085, .13, .11, .014]), b=.05, rond=True)
    for a, L, w, m in ((146, .86, .25, "P"), (34, .86, .25, "P"), (90, .80, .19, "P")):
        feuille(E, g, 0, .14, a, L, w, m, trait=.03, ton=.0)


def r3_10(E, g):
    for i in range(4):
        h = g(0, 0, i * 90)
        d = h.forme([(.0, -.22, 1), (.26, -.27), (.68, -.27), (1.0, 0, 1), (.68, .27), (.26, .27), (.0, .22, 1)])
        E.pose(d, "M", b=.05, trait=.030, rel=-np.abs(h.y) * h.k * .4, creux=[(h.boite(.45, 0, .36, .001), .032, 1.)] + [(h.trait([(x, 0), (x + .15, s * .17)], .001), .020, .7) for x in (.34, .56) for s in (1, -1)])
    E.p(g.rond(0, 0, .17), b=.08, rond=True, trait=.03)


def r3_11(E, g):
    q = g(0, .06, 0, 1.04)
    E.m(q.poly([(-1.0, -.70), (-.56, .16), (-.36, -.04), (-.10, -.70)]), b=.035, ton=-.14)
    E.m(q.poly([(.10, -.70), (.42, .0), (.62, .28), (1.0, -.70)]), b=.035, ton=-.14)
    a = .09 * np.sin(q.y * 11)
    E.m(q.poly([(-.70, -.72), (0, .92), (.72, -.72)]), b=.04, trait=.034, rel=-np.maximum(q.x + a, 0) * .85 + np.minimum(q.x + a, 0) * -.15, ton=.02)
    E.p(q.poly([(0, .92), (-.33, .15), (-.20, .28), (-.10, .02), (.03, .24), (.14, .06), (.22, .24), (.335, .15)]), b=.03, trait=.012, rel=-np.maximum(q.x + a, 0) * .7, ton=.08)
    E.a(g.boite(0, -.78, .94, .085, .03), b=.035, ton=.05)


# ================================================================== ASTUCE
def flocon(E, g, R, mat="P", w=.07, bras=6, saut=()):
    for i in range(bras):
        if i in saut:
            continue
        h = g(0, 0, i * 360 / bras)
        E.pose(ou(h.poly([(-w * .55, 0), (-w * .8, R * .72), (0, R), (w * .8, R * .72), (w * .55, 0)]),
                  *[q.poly([(0, R * a), (R * l, R * (a + l * .80)), (R * l * .96, R * (a + l * .80 - .13)), (0, R * (a - .17))]) for q in h.cotes() for a, l in ((.42, .30), (.70, .20))]), mat, b=.022, rel=-np.abs(h.x) * h.k * .5)


def r4_0(E, g):
    """Givre : la garde est un flocon, la lame un long cristal."""
    E.halo(0, .20, .80, .28)
    for i, (x, y, a) in enumerate(((-.42, -.62, 20), (.42, -.62, -20))):
        E.souffle(g, [(x * 1.3, -.98), (x * 1.0, -.6), (x * .5, -.1)], [.004, .05, .01], .6, seed=i, queue=.4)
    h = g(0, .30)
    flocon(E, h, .68, "M", .085)
    d = g.poly([(-.10, .34), (-.175, .02), (-.150, -.52), (0, -1.0), (.150, -.52), (.175, .02), (.10, .34)])
    E.p(d, b=.022, rel=-np.abs(g.x) * .75, trait=.024)
    E.e(g.poly([(-.022, .10), (0, -.86), (.022, .10)]), .02, .9)
    E.p(h.poly([(math.cos(math.radians(30 + 60 * i)) * .20, math.sin(math.radians(30 + 60 * i)) * .20) for i in range(6)]), b=.05, trait=.022)
    E.e(h.poly([(math.cos(math.radians(30 + 60 * i)) * .115, math.sin(math.radians(30 + 60 * i)) * .115) for i in range(6)]), .08, 1., trait=.012)
    for x, y, s, a in ((-.34, -.36, .075, 20), (.36, -.30, .085, -25), (-.30, -.76, .055, 40), (.28, -.70, .05, 10)):
        E.p(g(x, y, a).poly([(-s * .5, 0), (0, s * 1.5), (s * .5, 0), (0, -s * 1.5)]), b=.02)
    E.grains(20, 0, .1, .95, 6, .014, None, 0, .4)


def r4_1(E, g):
    """Grimoire ouvert, deux signes flottent au-dessus."""
    E.halo(0, .12, .80, .32)
    q = g(0, -.46)
    for i in range(7):                                                      # la clarte monte des pages
        a = (i - 3) * 11
        E.souffle(q(0, .10, -a), [(0, 1.02), (0, .5), (0, .0)], [.004, .05, .055], .55, seed=i, queue=1.0, stries=3, tete=.02)
    for h in q.cotes():
        E.a(h.forme([(0, -.44, 1), (.30, -.30), (.98, -.38, 1), (1.0, .26, 1), (.92, .32, 1), (0, .04, 1)]), b=.035, ton=.02)
        E.m(h.poly([(.84, -.36), (.985, -.375), (.995, -.21)]), b=.02, trait=.01)
        E.m(h.poly([(.90, .30), (1.0, .26), (.995, .10)]), b=.02, trait=.01)
        for j in range(3):
            dy = -.075 + j * .035
            E.pose(h.forme([(.0, -.27 + dy, 1), (.26, -.14 + dy), (.56, -.13 + dy), (.90, -.21 + dy, 1), (.90, .32 + dy, 1), (.56, .43 + dy), (.24, .38 + dy), (.0, .20 + dy, 1)]), "P", b=.016, ton=-.20 + .10 * j, trait=.008, ombre=.3)
        E.p(h.forme([(.012, -.27, 1), (.26, -.14), (.56, -.13), (.88, -.20, 1), (.88, .35, 1), (.56, .44), (.24, .39), (.012, .20, 1)]), b=.028, trait=.008, ombre=.3, rel=-np.exp(-np.abs(h.x) / .10) * .05)
        for j in range(4):
            y = .24 - j * .125
            E.e(h.trait([(.16, y - .02), (.30, y + .04), (.56, y + .07), (.76 - .16 * (j % 2), y + .035)], [.016, .017, .012]), .012, .45, coeur=.35)
    E.a(q.boite(0, -.12, .035, .34), b=.02, rond=True)
    s1, s2 = g(-.42, .56, 10), g(.42, .60, -8)                               # signes : deux dessins abstraits
    E.e(ou(s1.anneau(0, 0, .29, .022), *[s1(0, 0, a).trait([(-.17, -.11), (.17, -.11)], .018) for a in (0, 120, 240)]), .020, 1., trait=.03)
    E.e(s1.rond(0, 0, .06), .04, 1.)
    for a in (0, 120, 240):
        E.e(s1(0, 0, a).poly([(-.05, .33), (.05, .33), (0, .42)]), .02, .9)
    E.e(ou(np.abs(s2(0, 0, 45).boite(0, 0, .23, .23)) - .022, np.abs(s2(0, 0, 45).boite(0, 0, .105, .105)) - .016), .020, 1., trait=.03)
    E.e(ou(*[s2(0, 0, a).trait([(0, .17), (0, .29)], .016) for a in (0, 90, 180, 270)]), .016, 1.)
    E.e(s2.rond(0, 0, .04), .03, 1.)
    E.grains(20, 0, .3, .8, 5, .013, 90, 60)


def piece(E, g, mat="M", motif=True):
    k = g.k
    d = g.rond(0, 0, 1)
    E.pose(d, mat, b=.07 * k, ton=.02, trait=.022)
    E.pose(d + .15 * k, mat, b=.02 * k, ton=-.14, ombre=0, trait=.0, creux=[(np.abs(d + .17 * k), .03 * k, 1.)])
    a = np.arctan2(g.y, g.x)
    r = np.hypot(g.x, g.y)
    E.noir(np.maximum(np.abs(r - .905) - .028, (np.abs(((a / (2 * math.pi) * 36) % 1) - .5) - .22) * .16) * k, .5)
    if motif:
        E.pose(g.etoile(0, 0, 4, .66, .20), "P", b=.05 * k, trait=.01)
        E.pose(g.anneau(0, 0, .40, .040), mat, b=.03 * k, trait=.01)
        E.noir(g.rond(0, 0, .11))


def r4_2(E, g):
    """Premiere frappe : la lame frappe la piece."""
    E.halo(-.10, -.10, .85, .28)
    g = g(-.02, -.03, 0, .93)
    h = g(-.22, -.24, 14, .70)
    piece(E, h)
    c = np.array((.02, .02))
    f = [g.trait(np.array(P) + 0., [.035, .022, .004], vif=True) for P in ([c, (-.16, -.12), (-.14, -.30), (-.32, -.46), (-.36, -.72)], [c, (-.20, .10), (-.36, .06), (-.62, .18)], [c, (.12, -.16), (.10, -.32), (.24, -.50)])]
    E.noir(ou(*f) - .012, .85)
    E.e(ou(*f), .016, 1.1)
    for i, a in enumerate((205, 160, 118, 250, 292, 335, -22)):
        q = g(c[0], c[1], a - 90)
        E.e(q.poly([(-.030, .12), (0, .46 + .14 * (i % 2)), (.030, .12)]), .03, .9)
    s = g(c[0], c[1], -45)
    w = .155
    E.p(s.poly([(0, 0), (-w, .36), (-w * .94, 1.02), (w * .94, 1.02), (w, .36)]), b=.026, rel=-np.abs(s.x) * .62, trait=.03, creux=[(s.boite(0, .72, .001, .28), .034, .8)])
    E.m(s.forme([(-.34, 1.10, 1), (-.16, .98), (0, .94), (.16, .98), (.34, 1.10, 1), (.30, 1.18), (0, 1.10), (-.30, 1.18)]), b=.03)
    E.a(s.boite(0, 1.24, .055, .14), b=.04, rond=True)
    E.e(g.etoile(c[0], c[1], 4, .34, .06, 45), .06, 1.1)
    E.e(g.etoile(c[0], c[1], 4, .24, .05), .06, 1.)
    E.grains(24, c[0], c[1], .85, 7, .015, 180, 70)


def r4_3(E, g):
    h = g(.04, .20, -16, 1.04)
    E.p(h.forme([(.02, .78), (.26, .68), (.34, .38), (.26, .06), (.19, -.16, 1), (-.17, -.16, 1), (-.25, .06), (-.31, .38), (-.21, .68)]), b=.05, creux=[(h.boite(0, y, .20, .001), .030, 1.1) for y in (.08, .28, .48)])
    E.p(h.forme([(-.17, -.30, 1), (.19, -.30, 1), (.23, -.52), (.13, -.72), (-.11, -.72), (-.21, -.52)]), b=.05)
    for P, w in (([(1.0, -.46), (.62, -.38), (.30, -.58), (-.12, -.58), (-.48, -.40), (-.70, -.52), (-.56, -.68)], .080), ([(-.92, -.80), (-.40, -.76), (.10, -.88), (.60, -.74)], .070)):
        E.m(g.trait(P, [.010, w, w, w, w * .6]), b=.04, rond=True, trait=.036)
    for x0, y, l in ((-.98, .26, .36), (-.90, -.04, .26), (.62, .42, .30)):
        E.m(g.trait([(x0, y), (x0 + l, y + .02)], [.008, .042]), b=.02, ton=-.06)


def r4_4(E, g):
    g = g(0, .07, 0, .90)
    botte(E, g(-.04, -.12, 0, 1.0), "M", "A", None, False)
    h = g(-.18, .52, 0, 1.12)
    E.p(h.boite(.01, 0, .31, .10, .02), b=.035)
    for q in h.cotes():
        E.p(q.poly([(.0, -.02), (.16, -.02), (.42, -.50), (.26, -.45), (.17, -.56)]), b=.03, trait=.024)
        E.p(q.forme([(.04, .0, 1), (.20, .34), (.50, .44), (.64, .22), (.44, .0)]), b=.045, trait=.026)
        E.noir(q.forme([(.18, .11), (.28, .26), (.45, .30), (.49, .19), (.36, .09)]), .8)
    E.p(h.boite(0, .02, .115, .135, .04), b=.05, trait=.026, ton=.05)


def jeton(E, g, x, y, rx, ry, h, mat="M", ton=0.):
    k = g.k
    c = ou(g.ovale(x, y, rx, ry), g.ovale(x, y - h, rx, ry), g.boite(x, y - h / 2, rx, h / 2))
    E.pose(c, mat, b=.03, ton=ton - .14, trait=.028, creux=[(et(np.abs(((g.x - x + 9 * rx) % (rx * .30)) - rx * .15) * k, (g.y - y) * k + .02), .016, .7)])
    E.pose(g.ovale(x, y, rx, ry), mat, b=.035, ton=ton + .06, ombre=0, trait=.008)


def r4_5(E, g):
    for i in range(4):
        jeton(E, g, (.0, .07, -.05, .03)[i] - .16, -.62 + i * .285, .62, .215, .20, "M", .02 * i)
    E.pose(g.ovale(-.13, .235, .34, .105), "P", b=.03, trait=.008, ombre=.2)
    h = g(.62, -.42, -14, .46)
    piece(E, h, "P", False)
    E.m(h.etoile(0, 0, 4, .62, .22), b=.03, trait=.014)
    E.e(g.etoile(.44, .66, 4, .32, .06), .06, 1.)


def fiole(E, g, large=True, mat="M", niveau=0., lum=True):
    """Fiole debout ; ventre rond ou droit."""
    d = fond_(g.rond(0, -.30, .50), g.boite(0, .24, .15, .30), .12 * g.k) if large else fond_(g.boite(0, -.26, .27, .54, .14), g.boite(0, .36, .12, .22), .10 * g.k)
    E.pose(d, mat, b=.05 * g.k, trait=.030)
    E.noir(d + .080 * g.k, .92)
    E.e(et(d + .105 * g.k, (g.y - niveau) * g.k), .18 * g.k, .75, coeur=.8)
    E.pose(g.boite(0, .56, .215 if large else .18, .065, .03), mat, b=.03 * g.k, trait=.016)
    E.pose(g.boite(0, .73, .115 if large else .095, .13, .03), "P", b=.04 * g.k, trait=.016)


def r4_6(E, g):
    fiole(E, g(-.58, -.02, 13, .84), False, "M", -.05)
    fiole(E, g(.58, -.02, -13, .84), False, "M", -.25)
    fiole(E, g(0, -.12, 0, 1.06), True, "P", -.18)


def r4_7(E, g):
    q = g(-.14, -.14, 0, .80)
    c, s = .866, .5
    f = lambda P: q.poly(P, -.028)
    E.m(f([(0, 0), (-c, s), (-c, -s), (0, -1)]), b=.035, ton=.0, trait=.012)
    E.pose(sauf(f([(0, 0), (c, s), (c, -s), (0, -1)]), *[q(x, y, 0).poly([(-w * c, -w * s), (w * c, w * s), (w * c, w * s + 2 * w), (-w * c, -w * s + 2 * w)]) for x, y, w in ((.76, .24, .13), (.52, .34, .12), (.80, -.06, .10))]), "M", b=.035, ton=-.22, trait=.012)
    E.p(sauf(f([(0, 0), (c, s), (0, 1), (-c, s)]), *[q(x, y).poly([(-w * c, 0), (0, -w * s), (w * c, 0), (0, w * s)]) for x, y, w in ((.70, .50, .30), (.40, .74, .22))]), b=.035, trait=.012)
    for i, (x, y, w) in enumerate(((.60, .42, .115), (.36, .72, .10), (.86, .16, .085), (.76, .74, .085), (.98, .52, .06), (.56, .96, .06), (.92, .92, .045))):
        h = g(x, y)
        E.p(h.poly([(0, 0), (w, w * .5), (0, w), (-w, w * .5)]), b=.012, trait=.014)
        E.m(h.poly([(0, 0), (-w, w * .5), (-w, -w * .5), (0, -w)]), b=.012, trait=.008, ombre=0)
        E.m(h.poly([(0, 0), (w, w * .5), (w, -w * .5), (0, -w)]), b=.012, trait=.008, ombre=0, ton=-.2)


def r4_8(E, g):
    r = np.random.default_rng(4)
    a = np.arctan2(g.y, g.x)
    d = g.rond(0, 0, .86) + .022 * np.abs(np.sin(a * 11)) * g.k * 1.5
    d = sauf(d, g.rond(.72, .66, .30), g.rond(.98, .28, .26), g.rond(.34, .98, .24))
    E.m(d, b=.09, rond=True, creux=[(np.abs(d + .16), .022, .7)])
    for x, y, s in ((-.40, .34, .13), (.04, .30, .11), (-.14, -.10, .14), (.36, -.12, .12), (-.50, -.24, .11), (.08, -.50, .13), (-.22, .62, .08)):
        t = r.uniform(0, 90)
        E.noir(g(x, y - .02, t).boite(0, 0, s, s * .8, s * .4), .7)
        E.p(g(x, y, t).boite(0, 0, s * .82, s * .64, s * .35), b=.03, trait=0, ombre=.2)
    for x, y, s in ((.74, .58, .09), (.92, .30, .065), (.52, .86, .06)):
        E.m(g(x, y, 30).poly([(-s, -s * .6), (s * .2, -s), (s, s * .3), (-s * .2, s)]), b=.025)


def r4_9(E, g):
    h = g(0, -.02, 20)
    an = sauf(h.ovale(0, 0, 1.04, .30), h.ovale(0, 0, .78, .155))
    E.p(an, b=.025, creux=[(np.abs(h.ovale(0, 0, .91, .225)), .016, .9)])
    E.m(g.rond(0, -.02, .56), b=.28, rond=True, trait=.03, ton=-.04, creux=[(np.abs(h.y - .26 + .10 * h.x ** 2) * h.k, .030, .7), (np.abs(h.y + .30 + .10 * h.x ** 2) * h.k, .026, .6)])
    E.p(np.maximum(an, h.y * h.k), b=.025, trait=.030, creux=[(np.abs(h.ovale(0, 0, .91, .225)), .016, .9)])
    for x, y, s in ((.66, .72, .22), (-.72, .56, .13), (-.52, -.78, .16)):
        E.e(g.etoile(x, y, 4, s, s * .2), .04, .9)


def r4_10(E, g):
    h = g(.10, 0, 0)
    an = sauf(h.ovale(0, 0, .44, .90), h.ovale(0, 0, .25, .69))
    E.m(an, b=.05)
    E.p(g.poly([(-1.0, .105), (.36, .105), (.36, .34), (1.0, 0), (.36, -.34), (.36, -.105), (-1.0, -.105), (-.84, 0)]), b=.04, trait=.036, rel=-np.abs(g.y) * .35, ton=.03)
    E.m(np.maximum(an, (h.x - .02) * h.k), b=.05, trait=.034)
    for y in (.46, -.46):
        E.p(g.trait([(-.98, y), (-.52, y)], [.006, .045]), b=.02)


def r4_11(E, g):
    E.m(g.anneau(0, 0, .97, .055), b=.03)
    for i in range(2):
        E.m(g(0, 0, i * 90 + 45).boite(0, 0, .95, .032), b=.02, ton=-.08)
    q = g(0, .54, 0, 1.18)                                                  # lame
    E.p(ou(q.poly([(-.095, -.10), (-.095, .12), (0, .30), (.095, .12), (.095, -.10)]), q.boite(0, -.12, .23, .050), q.boite(0, -.23, .050, .08)), b=.025)
    E.p(g(.58, 0, 0, 1.22).forme([(-.20, .19, 1), (0, .25), (.20, .19, 1), (.18, -.06), (0, -.27, 1), (-.18, -.06)]), b=.045)   # ecu
    E.p(g.goutte(0, -.64, .215), b=.06, rond=True)                          # goutte
    E.p(g.etoile(-.58, 0, 4, .36, .13), b=.03)                              # etoile
    E.p(g.rond(0, 0, .155), b=.06, rond=True, trait=.03)
    E.e(g(0, 0, 45).boite(0, 0, .055, .055), .04, 1.)


# ================================================================== Blasons des voies
def v0(E, g):
    """ACIER : deux epees croisees, un fer de lance entre elles."""
    for a in (38, -38):
        epee(E, g(math.copysign(.56, a), -.68, a), 1.80, .125, "M", "M", .27, .17, ton=.04)
    E.p(g.forme([(0, 1.02, 1), (.16, .60), (.0, .26, 1), (-.16, .60)]), b=.03, rel=-np.abs(g.x) * .6, trait=.03)
    E.p(g(0, .03, 45).boite(0, 0, .15, .15), b=.05, trait=.03)
    E.e(g(0, .03, 45).boite(0, 0, .065, .065), .05, .9)


def v1(E, g):
    """TRAQUE : trois serres autour d'une pupille."""
    for i in range(3):
        h = g(0, -.06, i * 120)
        E.m(h.forme([(-.10, .16, 1), (-.34, .44), (-.30, .78), (.04, 1.02), (.52, .92, 1), (.22, .74), (.12, .50), (.20, .24, 1)]), b=.06, creux=[(h.trait([(-.06, .26), (-.16, .54), (.04, .84), (.36, .90)], .001), .026, .8)])
    E.p(g(0, -.06).forme([(0, .30, 1), (.17, 0), (0, -.30, 1), (-.17, 0)]), b=.05, trait=.03)


def v2(E, g):
    """ARCANE : une etoile portee par un croissant."""
    E.m(sauf(g.rond(0, -.06, .92), g.rond(0, .26, .80)), b=.06, creux=[(g.arc(0, -.06, .80, 205, 335, .001), .024, .8)])
    E.p(g.etoile(0, .20, 4, .80, .17), b=.03, rel=-np.minimum(np.abs(g.x), np.abs(g.y - .20)) * .9, trait=.03)
    E.e(g(0, .20, 45).boite(0, 0, .085, .085), .05, .9)
    for h in g.cotes():
        E.p(h(.62, .62, 45).boite(0, 0, .075, .075), b=.03)


def v3(E, g):
    """GRANIT : un ecu qui porte une montagne."""
    d = g.forme([(-.80, .74, 1), (-.36, .78), (0, .96, 1), (.36, .78), (.80, .74, 1), (.80, .06), (.50, -.52), (0, -.96, 1), (-.50, -.52), (-.80, .06)])
    E.m(d, b=.06)
    E.noir(d + .13, .92)
    i = d + .16
    E.p(et(g.poly([(-.95, -.52), (-.30, .28), (-.20, .16), (.06, .62), (.34, .14), (.44, .26), (.95, -.52)]), i), b=.03, trait=0, rel=-np.maximum(g.x - .06 + .08 * np.sin(g.y * 12), 0) * .6)
    E.m(et(g.poly([(-.9, -.20), (-.3, -.12), (0, -.28), (.3, -.12), (.9, -.20), (.9, -1), (-.9, -1)]), i), b=.03)


def v4(E, g):
    """ASTUCE : un sablier, un oeil au milieu du sable."""
    for s in (1, -1):
        E.m(g.forme([(-.62, s * .96, 1), (.62, s * .96, 1), (.66, s * .84), (.58, s * .74, 1), (-.58, s * .74, 1), (-.66, s * .84)]), b=.05)
    v = [(-.46, .74, 1), (.46, .74, 1), (.44, .44), (.10, .06), (.10, -.06), (.44, -.44), (.46, -.74, 1), (-.46, -.74, 1), (-.44, -.44), (-.10, -.06), (-.10, .06), (-.44, .44)]
    d = g.forme(v)
    E.p(d, b=.045)
    E.noir(d + .085, .92)
    E.e(et(d + .105, (g.y - .40) * 1., -(g.y - .02)), .12, .8, coeur=.8)
    E.e(et(d + .105, (g.y + .44 + np.abs(g.x) * .5)), .12, .8, coeur=.8)
    E.e(g.boite(0, -.20, .018, .24), .01, .7)
    for h in g.cotes():
        E.m(h.trait([(.56, .80), (.80, .34), (.62, 0), (.80, -.34), (.56, -.80)], [.05, .062, .05, .062, .05]), b=.035, rond=True)


# ================================================================== Eclats
def f0(E, g):
    """Force adaptative : deux moities, l'une chaude, l'autre froide."""
    E.pose(g.poly([(-.07, 1.04), (-.07, -.76), (-.78, .14)]), rampes("F0A54A")["M"], b=.07, ton=.10)
    E.pose(g.poly([(.07, .76), (.07, -1.04), (.78, -.14)]), rampes("8E8BFF")["M"], b=.07, ton=.08)


def f1(E, g):
    for i, (x, y) in enumerate(((-.46, -.16), (0, .0), (.46, .16))):
        E.pose(g(x, y, -24).poly([(-.13, -.74), (.13, -.74), (.15, .42), (0, .80), (-.15, .42)]), "P" if i == 2 else "M", b=.05, ton=.04)


def f2(E, g):
    E.m(g.arc(0, 0, .72, 62, -248, .135, 40), b=.05)
    E.m(g(.40, .62, 0).poly([(-.10, .36), (.44, .04), (-.12, -.34)]), b=.04, trait=.03)
    E.p(ou(g.trait([(0, 0), (0, .42)], .095), g.trait([(0, 0), (.30, -.12)], .095)), b=.04)


def f3(E, g):
    botte(E, g(.14, .0, 0, .96), "M", "A", "P")
    for y, l in ((.26, .34), (-.10, .26)):
        E.p(g.trait([(-.98, y), (-.98 + l, y)], [.03, .085]), b=.03)


def f4(E, g):
    E.m(g.coeur(0, -.04, .98), b=.10, rond=True)
    E.p(g.poly([(0, .52), (.42, .06), (.16, .06), (.16, -.46), (-.16, -.46), (-.16, .06), (-.42, .06)]), b=.04, trait=.05, ton=.08)


def f5(E, g):
    E.m(g.coeur(0, -.04, .98), b=.12, rond=True)
    E.p(g(-.42, .34, 38).ovale(0, 0, .20, .10), b=.05, rond=True, trait=0, ombre=0)


def f6(E, g):
    r0_8(E, g(0, .02, 0, 1.0))


# ================================================================== Fonds de voie
def pinceau(A, r=3, q=7.0, fmt=1.0):
    """Kuwahara doux a 8 secteurs : aplats de peinture, contours nets."""
    r2 = max(1, r // 2 + 1)

    def dec(B, dy, dx):
        n, m = B.shape[:2]
        return B[np.clip(np.arange(n) + dy, 0, n - 1)][:, np.clip(np.arange(m) + dx, 0, m - 1)]
    B = np.pad(A, ((r2, r2), (r2, r2), (0, 0)), "edge")
    z = np.s_[r2:-r2, r2:-r2]
    m = _boite(_boite(B, r2, 0), r2, 1)[z]
    v = np.maximum(_boite(_boite(B * B, r2, 0), r2, 1)[z] - m * m, 0).sum(2)
    N = W = 0
    for i in range(8):
        a = i * math.pi / 4 + .2
        dy, dx = int(round(math.sin(a) * r)), int(round(math.cos(a) * r))
        w = np.minimum(1 / (1e-4 + np.sqrt(dec(v, dy, dx))) ** q, 1e24)
        N, W = N + dec(m, dy, dx) * w[..., None], W + w
    return (A + (N / W[..., None] - A) * fmt).astype(np.float32)


def tordu(A, dx, dy):
    """Deplace chaque point : bords casses comme par une brosse seche."""
    n, m = A.shape[:2]
    I, J = np.meshgrid(np.arange(n), np.arange(m), indexing="ij")
    return A[np.clip((I + dy).round().astype(int), 0, n - 1), np.clip((J + dx).round().astype(int), 0, m - 1)]


def brosse(A, th, l, pas=1.5):
    """Etire l'image le long d'un champ de direction : des touches longues et souples."""
    n, m = A.shape[:2]
    I, J = np.meshgrid(np.arange(n), np.arange(m), indexing="ij")
    ux, uy = np.cos(th), np.sin(th)
    S = A.astype(np.float32).copy()
    w = 1.
    for s in (1, -1):
        x, y = J.astype(np.float32), I.astype(np.float32)
        for k in range(1, l + 1):
            i, j = np.clip(y + .5, 0, n - 1).astype(int), np.clip(x + .5, 0, m - 1).astype(int)
            x, y = x + s * pas * ux[i, j], y + s * pas * uy[i, j]
            i, j = np.clip(y + .5, 0, n - 1).astype(int), np.clip(x + .5, 0, m - 1).astype(int)
            f = 1 - k / (l + 1)
            S += A[i, j] * f
            w += f / 1.
    return S / w


FONDS = [("r0_0", .775, .50, .98, 0), ("r1_9", .775, .50, .94, 0), ("r2_1", .815, .47, 1.12, 0), ("r3_0", .775, .50, .98, 0), ("r4_1", .775, .50, .92, 0)]


def fond_voie(p):
    """Peinture sombre 1280 x 720 : a droite le motif de la voie, fantome dans la brume ; a gauche le calme."""
    L, H = 1280, 720
    c = rgb(VOIES[p])
    X, Y = np.meshgrid((np.arange(L, dtype=np.float32) + .5) / H, (np.arange(H, dtype=np.float32) + .5) / H)       # Y vers le bas
    nom, mx, my, k, a = FONDS[p]
    cx, cy = mx * L / H, my
    s = 40 + p * 7
    n1, n2, n3 = bruit(H, L, 620, s, 1.9), bruit(H, L, 260, s + 1, 1.7), bruit(H, L, 90, s + 2, 1.5)
    q = np.hypot((X - cx) / 1.05, Y - cy)
    t = np.arctan2(Y - cy, X - cx) + 1.2 * np.log(q + .15)                                                      # touches qui tournent autour du motif
    tour = tordu(bruit(H, L, 300, s + 3, 1.7, 1.), np.cos(t) * 150, np.sin(t) * 150)
    brume = np.clip(.46 + .22 * n1 + .15 * n2 + .13 * tour, 0, 1.2)
    droite = seuil(.55, 1.45, X)                                                                                 # 0 a gauche, 1 a droite
    C = rgb("04070B") * .9 + c ** 1.6 * .035
    C = C + (c ** 1.35 * .17) * (brume ** 1.7 * (.13 + .75 * droite))[..., None]
    C = C + (c ** 1.15 * .40) * (np.exp(-(q / .46) ** 1.7) * (.35 + .65 * brume))[..., None]                     # clarte derriere le motif
    r = np.arctan2(X - cx - .22, Y + .55)                                                                        # rais de lumiere tombant d'en haut a droite
    rais = np.clip(np.interp(r, np.linspace(-1.3, 1.3, 90), np.random.default_rng(s).standard_normal(90)) * .5 + .25, 0, 1)
    C = C + c * (flou(rais.astype(np.float32), 9) * .085 * droite * np.exp(-Y * 1.1))[..., None]
    # le motif, rendu par la meme forge puis reduit a une ombre lumineuse
    n = int(H * k)
    E = Emb(n, 2, VOIES[p], 5 + p, 1.)
    globals()[nom](E, E.g(0, 0, a, .92 if nom[3] in "012" and nom[-2] == "_" else .86))
    M = E.cuire(.8, 0)
    F = np.zeros((H, L, 4), np.float32)
    x0, y0 = int(cx * H - n / 2), int(cy * H - n / 2)
    ya, yb, xa, xb = max(0, y0), min(H, y0 + n), max(0, x0), min(L, x0 + n)
    F[ya:yb, xa:xb] = M[ya - y0:yb - y0, xa - x0:xb - x0]
    F[..., :3] *= F[..., 3:4]
    th = np.arctan2(Y - cy, X - cx) + 1.25 + .9 * n2                                                             # les touches tournent autour du motif
    F = tordu(F, 2.2 * n3, 2.2 * bruit(H, L, 90, s + 5, 1.5))
    F = pinceau(F, 3, 4, .8)
    F = .55 * F + .45 * brosse(F, th, 9)
    lum = F[..., :3].max(2)
    use = np.clip(.80 + .24 * n2 + .14 * n3 - .45 * seuil(.26, .56, np.abs(Y - cy)) - .40 * seuil(.26, .54, cx - X), 0, 1)      # il se perd dans la brume par endroits
    if p == 1:
        use = use * (1 - .85 * seuil(-.10, .42, (cx - X) * .8 + (Y - cy) * .55 + .05 * n3))
    o = np.clip(F[..., 3], 0, 1) * use * .66
    G = rampe(np.clip(lum, 0, 1), [(0, c * .012 + .003), (.35, c ** 1.4 * .13), (.70, c ** 1.15 * .36), (1, mele(c, np.ones(3), .22) * .66)])
    C = brosse(C.astype(np.float32), th, 16)
    C = C * (1 - o)[..., None] + G * o[..., None]
    C = C + c * (flou((lum * o).astype(np.float32), 34) * .26)[..., None]
    voile = np.clip(.26 * n1 + .30 * bruit(H, L, 330, s + 8, 1.9, 2.4) - .02, 0, 1) * droite * seuil(.30, 1.05, Y)                 # nappes de brume devant
    C = C * (1 - .50 * voile)[..., None] + (c ** 1.25 * .17 + .010) * (.50 * voile)[..., None]
    # poussieres
    g = np.random.default_rng(s + 9)
    P = np.zeros((H, L), np.float32)
    for i in range(230):
        x, y = L * (1 - g.random() ** 1.7 * .98), g.uniform(0, H)
        w = g.uniform(.6, 1.7) if i % 9 else g.uniform(2.5, 6)
        f = (.55 if i % 9 else .10) * g.uniform(.2, 1) * (.18 + .82 * float(seuil(.70, 1.38, x / H)))
        z = int(w * 3) + 1
        u, v = np.arange(max(0, int(x) - z), min(L, int(x) + z)), np.arange(max(0, int(y) - z), min(H, int(y) + z))
        if len(u) and len(v):
            P[v[0]:v[-1] + 1, u[0]:u[-1] + 1] += f * np.exp(-(np.hypot(u[None] - x, v[:, None] - y) / w) ** 2)
    C = C + mele(c, np.ones(3), .35) * P[..., None] * .8
    poil = brosse(bruit(H, L, 5, s + 11, .6), th, 14)                                                            # sillons des poils
    poil = poil / poil.std()
    C = C * (1 + .042 * poil * (.35 + .65 * droite) + .02 * bruit(H, L, 3, s + 12, .4))[..., None]
    C = C * (1 - .55 * seuil(.45, 1.05, np.hypot((X / (L / H) - .5) * 1.25, Y - .5)))[..., None]
    C = C * (.62 + .38 * seuil(.35, 1.30, X))[..., None]
    C = C + (g.random((H, L, 1)) - .5) / 255 * 1.6
    png("T_UI_RB%d" % p, np.clip(C, 0, 1))
    print("fond", p, "clarte gauche %.3f droite %.3f" % (C[:, :850].mean(), C[:, 850:].mean()), flush=True)


# ================================================================== Fabrication
ECLATS = [(f0, "D8C9A2"), (f1, "F2B04C"), (f2, "8FB8F0"), (f3, "5CCBC2"), (f4, "62C46E"), (f5, "4FB45E"), (f6, "C9A0E8")]


def rune(p, k):
    f = globals()["r%d_%d" % (p, k)]
    if k < 3:
        E = Emb(256, 4, VOIES[p], p * 12 + k)
        f(E, E.g(0, 0, 0, .90))
        A = E.cuire(.85)
    else:
        E = Emb(128, 4, VOIES[p], p * 12 + k, .75, ton=.05)
        f(E, medaillon(E))
        A = E.cuire(.8, .55)
    png("T_UI_R%d%d" % (p, k), A)
    print("rune", p, k, flush=True)


def blason(p):
    E = Emb(128, 4, VOIES[p], p, .8, ton=.04)
    globals()["v%d" % p](E, E.g(0, 0, 0, .90))
    png("T_UI_RV%d" % p, E.cuire(.8, .5))


def eclat(i):
    f, c = ECLATS[i]
    E = Emb(64, 8, c, i, .6, ton=.08)
    g = medaillon(E)
    f(E, E.g(0, 0, 0, .66))
    png("T_UI_RF%d" % i, E.cuire(.7, .6))


def travail(j):
    if j.startswith("RB"):
        fond_voie(int(j[2:]))
    elif j.startswith("RV"):
        for p in range(5) if j == "RV" else [int(j[2:])]:
            blason(p)
    elif j.startswith("RF"):
        for i in range(7) if j == "RF" else [int(j[2:])]:
            eclat(i)
    elif j == "planches":
        planches()
    else:
        p, _, k = j[1:].partition(".")
        for k in range(12) if not k else [int(q) for q in k.split(",")]:
            rune(int(p), k)


# ================================================================== Planches de controle
def sur(F, A, y, x):
    h, l = A.shape[:2]
    a = A[..., 3:4] if A.shape[2] == 4 else 1.
    F[y:y + h, x:x + l] = F[y:y + h, x:x + l] * (1 - a) + A[..., :3] * a


def petit(A, n):
    """Reduction en couleur premultipliee."""
    P = taille(np.concatenate([A[..., :3] * A[..., 3:4], A[..., 3:4]], 2), n)
    return np.concatenate([P[..., :3] / np.maximum(P[..., 3:4], 1e-4), P[..., 3:4]], 2)


def planches():
    fond = rgb("0B1116")
    for p in range(5):
        F = np.ones((256 + 128 + 40 + 40, 9 * 134 + 6, 3), np.float32) * fond
        for k in range(12):
            A = lire("T_UI_R%d%d" % (p, k))
            if A is None:
                continue
            if k < 3:
                sur(F, A, 6, 6 + k * 264)
                sur(F, petit(A, 64), 6 + k * 68, 6 + 3 * 264 + 10)
            else:
                sur(F, A, 270, 6 + (k - 3) * 134)
            sur(F, petit(A, 40), 408, 6 + k * 50)
        A = lire("T_UI_RV%d" % p)
        if A is not None:
            sur(F, A, 40, 6 + 3 * 264 + 100)
            sur(F, petit(A, 40), 200, 6 + 3 * 264 + 144)
        png("runes_voie%d" % p, F, APERCU)
    for p in range(5):                                                      # majeures, deux fois plus grandes
        F = np.ones((524, 3 * 518 + 6, 3), np.float32) * fond
        for k in range(3):
            A = lire("T_UI_R%d%d" % (p, k))
            if A is not None:
                sur(F, np.repeat(np.repeat(A, 2, 0), 2, 1), 6, 6 + k * 518)
        png("runes_loupe%d" % p, F, APERCU)
    F = np.ones((150 + 80, 7 * 134 + 6, 3), np.float32) * fond
    for i in range(7):
        A = lire("T_UI_RF%d" % i)
        if A is not None:
            sur(F, np.repeat(np.repeat(A, 2, 0), 2, 1), 6, 6 + i * 134)
            sur(F, A, 140, 6 + i * 134)
            sur(F, petit(A, 32), 156, 80 + i * 134)
    png("runes_eclats", F, APERCU)
    F = np.ones((2 * 366 + 6, 3 * 646 + 6, 3), np.float32) * fond
    for p in range(5):
        A = lire("T_UI_RB%d" % p)
        if A is not None:
            sur(F, reduit(A[..., :3], 2), 6 + p // 3 * 366, 6 + p % 3 * 646)
    png("runes_fonds", F, APERCU)


if __name__ == "__main__":
    if ARGS == ["tout"]:
        L = ["R%d.%d" % (p, k) for p in range(5) for k in range(3)] + ["R%d.%s" % (p, q) for p in range(5) for q in ("3,4,5,6", "7,8,9", "10,11")] + ["RV", "RF"] + ["RB%d" % p for p in range(5)]
        run = []
        while L or run:
            while L and len(run) < 6:
                j = L.pop(0)
                run.append((j, subprocess.Popen([sys.executable, os.path.abspath(__file__), j])))
            for x in [x for x in run if x[1].poll() is not None]:
                run.remove(x)
                if x[1].returncode:
                    print("ECHEC", x[0])
            if run:
                try:
                    run[0][1].wait(.3)
                except subprocess.TimeoutExpired:
                    pass
        ARGS = ["planches"]
    for j in ARGS:
        travail(j)
    print("FINI", *ARGS)
