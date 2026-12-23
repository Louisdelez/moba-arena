"""Ecrans d'accueil et de selection : boutons, ornements, bannieres, montures, monnaie et signes blancs.

Bleu nuit presque noir, filets d'or vieilli fins et anguleux, accents bleu-vert. Tout est dessine ici : chaque forme est une
distance signee, taillee en biseaux nets (pas de relief mou), eclairee d'en haut, puis usee. Dessin en 4x, reduit a la fin.
Travaux : jouer verrou bouton entete socle banniere charge niveau accepte montures monnaie maitrise signes
Lancer : Art/pool.ps1 -Max 3 -Timeout 300 'client:jouer' 'client:verrou' ...
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
JOBS = sys.argv[sys.argv.index("--") + 1:]
sys.argv = ["blender", "--"]
import numpy as np                                                                     # noqa: E402
from cadres import bruit, flou, ligne, log, put, rgb, seuil                            # noqa: E402

OR, GRIS, LUNE, ACIER, BRONZE, VIF, VIOLET = range(7)
RAMPES = {
    OR: [(0, "120C05"), (.16, "2E220D"), (.32, "463714"), (.50, "7F5E26"), (.70, "C8A660"), (.92, "F0E2C2"), (1.2, "FFFDF6")],
    BRONZE: [(0, "0B0805"), (.20, "231A0C"), (.45, "463714"), (.75, "785A28"), (1.0, "B0925A"), (1.25, "D8C498")],
    VIF: [(0, "2A1C08"), (.18, "5A4016"), (.36, "9A7632"), (.56, "D8B468"), (.76, "F4E2B4"), (1.0, "FFFBEA"), (1.2, "FFFFFF")],
    GRIS: [(0, "0B0D10"), (.25, "23262B"), (.50, "3E4146"), (.75, "63666B"), (1.0, "8C8F94"), (1.25, "B4B6BA")],
    LUNE: [(0, "01141C"), (.22, "0A323C"), (.42, "005A82"), (.58, "0397AB"), (.78, "0AC8B9"), (1.0, "CDFAFA"), (1.2, "FFFFFF")],
    ACIER: [(0, "01050B"), (.30, "0A1428"), (.60, "16303F"), (.85, "3E6474"), (1.15, "9CC6CC")],
    VIOLET: [(0, "0C0630"), (.20, "24157A"), (.42, "4038D2"), (.62, "6E78FF"), (.82, "B4BCFF"), (1.05, "F4F2FF"), (1.2, "FFFFFF")]}
NUIT0, NUIT1, NUIT2 = "010A13", "0A1428", "0A323C"


def rampe(m, L):
    x = [a for a, _ in RAMPES[m]]
    c = np.array([rgb(b) for _, b in RAMPES[m]])
    return np.stack([np.interp(L, x, c[:, i]) for i in range(3)], -1).astype(np.float32)


def coul(c):
    return rgb(c) if isinstance(c, str) else c


def decale(P, e):
    """Ligne brisee parallele, a la distance e (positif : a gauche du sens de marche, y vers le bas)."""
    P = np.asarray(P, float)
    D = np.diff(P, axis=0)
    N = np.stack([D[:, 1], -D[:, 0]], 1) / np.hypot(D[:, 0], D[:, 1])[:, None]
    Q = [P[0] + e * N[0]]
    for a, b, p in zip(N[:-1], N[1:], P[1:-1]):
        m = a + b
        Q.append(p + m * (2 * e / (m @ m)))
    return np.array(Q + [P[-1] + e * N[-1]])


class Toile:
    def __init__(s, w, h, seed=1, z=4):
        s.w, s.h, s.z = w, h, z
        n, m = h * z, w * z
        s.X, s.Y = np.meshgrid((np.arange(m, dtype=np.float32) + .5) / z, (np.arange(n, dtype=np.float32) + .5) / z)
        s.P, s.A = np.zeros((n, m, 3), np.float32), np.zeros((n, m), np.float32)
        s.N1 = bruit(n, m, 46 * z, seed)                                 # patine, larges nuances
        s.N2 = bruit(n, m, 2.6 * z, seed + 1, .8)                        # grain
        s.N3 = bruit(n, m, 7 * z, seed + 2, 1.4)                         # piqures
        s.R = np.clip(bruit(n, m, 9 * z, seed + 4, 1.0, etire=.07) - 1.9, 0, 1.3)          # rayures fines
        s.B = bruit(n, m, 5 * z, seed + 5, .9, etire=.03)                # metal brosse, dans la longueur

    # --- distances
    def boite(s, x0, y0, x1, y1, U=None, V=None):
        U, V = s.X if U is None else U, s.Y if V is None else V
        X, Y = np.abs(U - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(V - (y0 + y1) / 2) - (y1 - y0) / 2
        return np.hypot(np.maximum(X, 0), np.maximum(Y, 0)) + np.minimum(np.maximum(X, Y), 0)

    def rond(s, x, y, r, U=None, V=None):
        return np.hypot((s.X if U is None else U) - x, (s.Y if V is None else V) - y) - r

    def losange(s, x, y, rx, ry, U=None, V=None):
        U, V = s.X if U is None else U, s.Y if V is None else V
        return (np.abs(U - x) / rx + np.abs(V - y) / ry - 1) * (rx * ry / math.hypot(rx, ry))

    def poly(s, pts, U=None, V=None):
        return poly(pts, s.X if U is None else U, s.Y if V is None else V)

    def trait(s, P, w, U=None, V=None):
        """Ligne brisee ; w : epaisseur, ou une epaisseur par point."""
        U, V = s.X if U is None else U, s.Y if V is None else V
        P = np.asarray(P, np.float32)
        W = np.broadcast_to(np.asarray(w, np.float32), (len(P),)) / 2
        S = np.full(U.shape, 1e3, np.float32)
        g = W.max() + 9
        i = (U > P[:, 0].min() - g) & (U < P[:, 0].max() + g) & (V > P[:, 1].min() - g) & (V < P[:, 1].max() + g)
        U, V = U[i], V[i]
        D = np.full(U.shape, 1e3, np.float32)
        for a, b, r0, r1 in zip(P[:-1], P[1:], W[:-1], W[1:]):
            e = b - a
            t = np.clip(((U - a[0]) * e[0] + (V - a[1]) * e[1]) / max(1e-9, float(e @ e)), 0, 1)
            np.minimum(D, np.hypot(U - a[0] - t * e[0], V - a[1] - t * e[1]) - (r0 + (r1 - r0) * t), out=D)
        S[i] = D
        return S

    def lame(s, x, y, a, L, w, U=None, V=None, c=.0):
        """Feuille effilee, arete au milieu : part de (x, y), direction a (degres, y vers le bas) ; c : cambrure."""
        U, V = s.X if U is None else U, s.Y if V is None else V
        a = math.radians(a)
        S = np.full(U.shape, 1e3, np.float32)
        g, x2, y2 = w + abs(c) * L + 9, x + L * math.cos(a), y + L * math.sin(a)
        i = (U > min(x, x2) - g) & (U < max(x, x2) + g) & (V > min(y, y2) - g) & (V < max(y, y2) + g)
        U, V = U[i], V[i]
        A, B = (U - x) * math.cos(a) + (V - y) * math.sin(a) - L / 2, -(U - x) * math.sin(a) + (V - y) * math.cos(a)
        B = B + c * (1 - (2 * A / L) ** 2) * L
        r = (L * L / 4 + w * w / 4) / w                                  # deux arcs de cercle
        S[i] = np.hypot(A, np.abs(B) + r - w / 2) - r
        return S

    def tourne(s, cx, cy, n, dec=0.):
        """Coordonnees repliees : n copies en rond ; u vers l'exterieur, v en travers."""
        x, y = s.X - cx, s.Y - cy
        r, p = np.hypot(x, y), 2 * math.pi / n
        a = (np.arctan2(y, x) - math.radians(dec) + p / 2) % p - p / 2
        return r * np.cos(a), r * np.sin(a)

    # --- melange
    def cov(s, d):
        return np.clip(.5 - d * s.z, 0, 1)

    def dessus(s, a, C, w=...):
        a = np.asarray(a, np.float32)
        s.P[w] = s.P[w] * (1 - a)[..., None] + coul(C) * a[..., None]
        s.A[w] = s.A[w] * (1 - a) + a

    def dessous(s, a, C):
        a = a * (1 - s.A)
        s.P += coul(C) * a[..., None]
        s.A += a

    def eclaire(s, a, C, w=...):
        """Lumiere ajoutee par-dessus (sans jamais bruler)."""
        a = np.clip(a, 0, 1)
        s.P[w] += coul(C) * a[..., None] * (1 - s.P[w])
        s.A[w] += a * (1 - s.A[w])

    def halo(s, d, r, C, op, sur=False, p=2.2):
        """Lueur bornee : tout a fait nulle a la distance r."""
        w = s.cadre(d, r) if sur else ...
        a = np.clip(1 - np.maximum(d[w], 0) / r, 0, 1) ** p * op
        s.eclaire(a, C, w) if sur else s.dessous(a, C)

    def ombre(s, d, r=4., op=.55, dy=1.5):
        k = int(dy * s.z)
        e = np.concatenate([np.repeat(d[:1], k, 0) + 9, d[:-k]], 0) if k else d
        s.dessous(np.clip(1 - np.maximum(e, 0) / r, 0, 1) ** 2 * op, "00040A")

    def perce(s, d):
        k = 1 - s.cov(d)
        s.P *= k[..., None]
        s.A *= k

    # --- matiere
    def cadre(s, d, g=1.5):
        i = d < g
        a, b = np.where(i.any(1))[0], np.where(i.any(0))[0]
        if not len(a):
            return None
        return slice(max(0, a[0] - 1), a[-1] + 2), slice(max(0, b[0] - 1), b[-1] + 2)

    def metal(s, d, large=99., ton=0., m=OR, masque=None, rel=1., contour=.8, use=1., mod=None, degr=.22, y=None):
        """Piece taillee : biseau de largeur « large » (99 : deux pans jusqu'a l'arete), puis plat."""
        w = s.cadre(d)
        if w is None:
            return
        D, Y = d[w], s.Y[w]
        gy, gx = np.gradient(D, 1 / s.z)
        g = np.maximum(np.hypot(gx, gy), 1e-3)
        pl = np.clip((-D - large) / .3 + .5, 0, 1)
        f = -(.92 * gy + .39 * gx) / g * np.clip(g, 0, 1)
        L = .59 + rel * (1 - pl) * (.25 * np.maximum(f, 0) - .29 * np.maximum(-f, 0) + .11 * np.maximum(f, 0) ** 8)
        if y is None:
            i = D < 0
            y = (Y[i].min(), Y[i].max()) if i.any() else (0, 1)
        L += degr * (.5 - np.clip((Y - y[0]) / max(4., y[1] - y[0]), 0, 1))
        L += (1 - pl) * (.15 * (np.clip(-D / 3.2, 0, 1) - .45) + .17 * np.clip(f, 0, 1) * np.exp(-((D + .55) / .42) ** 2))        # poli : clair a l'arete, lisere
        L *= 1 + use * (.055 * s.N1[w] + .03 * s.N2[w] + .03 * s.B[w])
        L += use * (.26 * s.R[w] - .10 * np.clip(s.N3[w] - 1.5, 0, 1) + .14 * np.clip(s.N1[w] - 1.1, 0, 1)) + ton
        if mod is not None:
            L += mod[w]
        C = rampe(m, L)
        if m in (OR, BRONZE):                                            # vert-de-gris dans les creux
            k = np.clip(.55 - L, 0, 1) * np.clip(s.N1[w] * .6 + .3, 0, 1) * use
            C = C * (1 - .6 * k)[..., None] + rgb("12342F") * (.6 * k)[..., None]
        q = 1. if masque is None else masque[w]
        if contour:
            s.dessus(np.clip(.5 - (D - contour) * s.z / 2, 0, 1) * .72 * q, "01060C", w)
        s.dessus(s.cov(D) * q, C, w)

    def filet(s, d, p, l, **k):
        """Filet de largeur l pose le long du contour d, a la profondeur p."""
        s.metal(np.abs(d + p + l / 2) - l / 2, **k)

    def fond(s, d, haut=NUIT1, bas=NUIT0, bord=None, lueur=.5, prof=6., use=1., op=1., y=None, bas_=.7):
        """Plaque de nuit : degrade, metal brosse, rayures, lumiere rasante au pied du filet."""
        i = d < 0
        y = (s.Y[i].min(), s.Y[i].max()) if y is None else y
        v = np.clip((s.Y - y[0]) / (y[1] - y[0]), 0, 1)
        C = rgb(haut) * (1 - v)[..., None] + rgb(bas) * v[..., None]
        C = C * (1 + use * (.055 * s.N1 + .035 * s.N2 + .075 * s.B))[..., None]
        C += use * .10 * (s.R * np.clip(s.N1 * .5 + .7, 0, 1))[..., None] * rgb("6FA4B0")
        if bord:
            C += rgb(bord) * (lueur * np.exp(np.minimum(d, 0) / prof) * (1 - bas_ + bas_ * v))[..., None]
        C *= (1 - .5 * np.exp(np.minimum(d + 1.5, 0) / 1.3))[..., None]
        s.dessus(s.cov(d) * op, np.clip(C, 0, 1))

    def gemme(s, x, y, rx, ry, m=LUNE, serti=1.3, lueur=.5, r=9., ton=0., U=None, V=None, monture=OR, masque=None):
        """Petit losange taille : quatre pans et une table."""
        U, V = s.X if U is None else U, s.Y if V is None else V
        d = s.losange(x, y, rx, ry, U, V)
        if lueur:
            g = np.maximum(d, np.hypot(U - x, V - y) - max(rx, ry))
            w = s.cadre(g, r)
            a = np.clip(1 - np.maximum(g[w], 0) / r, 0, 1) ** 2.4 * lueur
            s.eclaire(a if masque is None else a * masque[w], rampe(m, np.array(.78)), w)
        if serti:
            s.metal(d - serti, m=monture, masque=masque)
        w = s.cadre(d)
        A, B, D = (U[w] - x) / rx, (V[w] - y) / ry, d[w]
        L = .50 - .26 * np.tanh(B * 9) - .10 * np.tanh(A * 9)
        L = np.where(np.abs(A) + np.abs(B) < .46, .92 - .22 * B - .1 * A, L) + ton
        s.dessus(s.cov(D) * (1. if masque is None else masque[w]), rampe(m, L), w)

    # --- sortie
    def fin(s, nom, coupe=False):
        """Reduit et ecrit ; coupe : la piece touche volontairement le bord de l'image."""
        z = s.z
        if not coupe:                                                    # rien ne doit etre tranche net au bord
            b = np.clip(np.minimum(np.minimum(s.X, s.w - s.X), np.minimum(s.Y, s.h - s.Y)) / 1.6, 0, 1)
            s.P *= b[..., None]
            s.A *= b
        P = s.P.reshape(s.h, z, s.w, z, 3).mean((1, 3))
        A = s.A.reshape(s.h, z, s.w, z).mean((1, 3))
        a = flou(A, 2.) + 1e-4                                           # couleur prolongee sous les bords transparents
        C = np.where((A > .02)[..., None], P / np.maximum(A, 1e-4)[..., None], np.clip(flou(P, 2.), 0, 1) / np.maximum(a, 1e-3)[..., None])
        put(nom, C, A)
        log("ecrit", nom, s.w, s.h)


def poly(pts, U, V):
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


def croissant(T, cx, cy, R, a=-38, U=None, V=None, e=.36, k=.86):
    """Lune ; a : direction de l'ouverture."""
    a = math.radians(a)
    return np.maximum(T.rond(cx, cy, R, U, V), -T.rond(cx + R * e * math.cos(a), cy + R * e * math.sin(a), R * k, U, V))


def embleme(T, cx, cy, R, s=0, m=OR, ml=LUNE, ton=0., lueur=.5):
    """Notre signe : un croissant de lune tenu par deux branches a epines."""
    U = np.abs(T.X - cx)
    V = T.Y - cy
    d = croissant(T, cx, cy - .07 * R, .53 * R)
    if lueur:
        T.halo(d, .42 * R, "0AC8B9", lueur, True)
    # branches : elles se croisent en bas, montent de chaque cote et se referment en pointe au-dessus de la lune
    an = np.radians(np.linspace(100, -48, 40))
    r = R * (.78 + .05 * np.sin(np.linspace(0, math.pi * 3, 40)) - .10 * np.linspace(0, 1, 40) ** 4)
    P = np.stack([r * np.cos(an), r * np.sin(an) + .03 * R], 1)
    for i, (dehors, L, l) in enumerate(((1, .30, .13), (-1, .27, .11), (1, .37, .15), (-1, .30, .12), (1, .38, .14), (-1, .22, .09))):
        j = 5 + i * 6
        t = P[j + 1] - P[j]
        b = math.degrees(math.atan2(t[1], t[0])) + (30 if dehors > 0 else -34)
        T.metal(T.lame(P[j][0], P[j][1], b, L * R, l * R, U, V, c=.10 * dehors), m=m, contour=.6, ton=ton)
    T.metal(T.trait(P, np.linspace(.115, .030, 40) * R, U, V), m=m, contour=.6, ton=ton)
    T.metal(T.losange(0, .82 * R, .10 * R, .15 * R, U, V), m=m, contour=.6, ton=ton)
    T.metal(d, m=ml, ton=.26 + .06 * s + ton, contour=1.1, degr=.30, rel=.9)


# ------------------------------------------------------------------ 1. JOUER
def jouer():
    for nom, s in (("T_UI_CJouer", 0), ("T_UI_CJouerS", 1)):
        T = Toile(460, 128, 11)
        cx, cy = 62, 64
        d = T.poly([(40, 27), (427, 27), (450, 64), (427, 101), (40, 101)])
        c = T.rond(cx, cy, 56)
        # plaque
        T.fond(d, "071C2A" if not s else "0A3644", "052C38" if not s else "084E5C", "0AC8B9", .66 + .24 * s, 5.5 + 2 * s, bas_=.5)
        x = np.clip((T.X - 120) / 320, 0, 1) ** 2                         # la lumiere court vers la pointe
        T.eclaire(T.cov(d + 2) * x * (.13 + .16 * s) * np.exp(-((T.Y - 64) / 34) ** 2), "0AC8B9")
        T.filet(d, 0, 3.2, m=VIF if s else OR)
        T.filet(d, 5.0, 1.0, m=BRONZE if not s else OR, contour=0, ton=.05)
        v = seuil(418, 432, T.X)                                         # second fer, detache de la pointe
        T.metal(np.abs(d - 4.2) - .65, masque=v, m=OR, contour=.4)
        T.halo(T.trait([(429, 53), (437, 64), (429, 75)], 1.7), 7, "0AC8B9", .5 + .3 * s, True)
        T.metal(T.trait([(429, 53), (437, 64), (429, 75)], [.9, 2.2, .9]), m=LUNE, ton=.28, contour=0)
        # deux lames sortent du medaillon et serrent la plaque
        W = 64 - np.abs(T.Y - 64)
        T.metal(T.lame(92, 24.5, 1.6, 104, 7.0, T.X, W, c=.010), m=VIF if s else OR)
        T.metal(T.lame(102, 31.2, 7, 27, 4.2, T.X, W, c=-.04), m=OR)
        T.ombre(np.minimum(d, c), 6, .6, 2)
        if s:
            T.halo(np.minimum(d, c), 9, "0AC8B9", .75)
        # medaillon
        T.dessus(np.clip(1 - np.maximum(c, 0) / 5, 0, 1) ** 2 * .6 * (T.A > .5), "00040A")
        T.fond(c, "0B2C3A", NUIT0, "0397AB", .5 + .3 * s, 11, bas_=.4)
        r = np.hypot(T.X - cx, T.Y - cy)
        T.eclaire(np.clip(1 - r / 44, 0, 1) ** 1.4 * (.34 + .26 * s), "005A82")
        T.filet(c, 0, 5.2, m=VIF if s else OR, y=(8, 120), degr=.34)
        T.filet(c, 5.2, 2.2, m=ACIER, contour=0)
        T.halo(np.abs(r - 47.2) - .5, 5, "0AC8B9", .45 + .35 * s, True)
        T.dessus(T.cov(np.abs(r - 47.2) - .55), "0AC8B9" if not s else "9CF4EE")
        for k in range(24):                                              # crans fins sur l'anneau
            if k % 6:
                a = math.radians(k * 15)
                T.dessus(T.cov(T.trait([(cx + 51.6 * math.cos(a), cy + 51.6 * math.sin(a)), (cx + 55 * math.cos(a), cy + 55 * math.sin(a))], .55)) * .55, "2A1D0A")
        embleme(T, cx, cy, 47, s, m=VIF if s else OR, lueur=.42 + .3 * s)
        for y in (10.5, 117.5):
            T.metal(T.losange(cx, y, 13, 3.4), m=OR)
            T.gemme(cx, y, 4.2, 5.8, serti=1.4, lueur=.35 + .25 * s, r=8, ton=.08 * s)
        T.fin(nom)


# ------------------------------------------------------------------ 2. Verrouiller
def verrou():
    for nom, s in (("T_UI_CVerrou", 0), ("T_UI_CVerrouS", 1), ("T_UI_CVerrouD", -1)):
        T = Toile(460, 120, 21)
        U = np.abs(T.X - 230)
        d = T.poly([(-230, 9), (206, 9), (220, 23), (220, 31), (173, 94), (157, 110), (-230, 110)], U)
        mo, m2 = (GRIS, GRIS) if s < 0 else (VIF, OR) if s else (OR, BRONZE)
        h, b, l = {0: ("081E2C", "06323E", .62), 1: ("0A3A48", "085866", .92), -1: ("12161B", "1A1E24", .0)}[s]
        T.fond(d, h, b, "0AC8B9" if s >= 0 else None, l, 7 + 2 * max(0, s), bas_=.45)
        if s >= 0:                                                       # nappe de lumiere qui monte du bas, au centre
            T.eclaire(T.cov(d + 2) * np.exp(-(U / 120) ** 2 - ((T.Y - 112) / 34) ** 2) * (.26 + .22 * s), "0AC8B9")
        T.filet(d, 0, 3.0, m=mo, y=(9, 110), degr=.30)
        T.filet(d, 6.6, 1.1, m=m2, contour=0, ton=.06, y=(9, 110))
        # griffes sur les flancs, dans l'axe de la pente
        for x, y, a, L, w, c in ((221, 15, 127, 60, 7., -.05), (197, 50, 127, 48, 5.2, .06)):
            T.metal(T.lame(x, y, a, L, w, U, c=c), m=mo)
        T.metal(T.lame(196, 9.4, 180, 74, 5.0, U, c=.0), m=mo)
        T.metal(T.lame(0, 110, 0, 62, 5.0, U), m=mo)
        for x, y, rx, ry in ((0, 109.6, 8, 6), (0, 9.4, 6.5, 5)):
            T.gemme(x, y, rx, ry, m=LUNE if s >= 0 else GRIS, monture=mo, lueur=(.4 + .25 * s) if s >= 0 else 0, r=5, ton=.08 * s, U=U)
        T.ombre(d, 6, .6, 2)
        if s > 0:
            T.halo(d, 9, "0AC8B9", .8)
        T.fin(nom)


# ------------------------------------------------------------------ 3. Bouton courant, etire par son milieu
def bouton():
    for nom, s in (("T_UI_CBouton", 0), ("T_UI_CBoutonS", 1), ("T_UI_CBoutonD", -1)):
        T = Toile(360, 72, 31)
        q = np.clip((np.abs(T.X - 180) - 142) / 14, 0, 1)                 # aucune usure dans la partie etiree
        for n in ("N1", "N2", "N3", "R", "B"):
            setattr(T, n, getattr(T, n) * q)
        U, V = np.abs(T.X - 180), np.abs(T.Y - 36)
        e = 7
        d = T.poly([(-180, -36), (175.5 - e, -36), (175.5 - e, 31.5 - 0), (175.5 - e, 31.5 - e), (175.5, 31.5 - e), (175.5, -36)], U, V)
        d = np.maximum(T.boite(4.5, 4.5, 355.5, 67.5), 0)
        d = T.poly([(4.5 + e, 4.5), (355.5 - e, 4.5), (355.5 - e, 4.5 + e), (355.5, 4.5 + e), (355.5, 67.5 - e), (355.5 - e, 67.5 - e), (355.5 - e, 67.5),
                    (4.5 + e, 67.5), (4.5 + e, 67.5 - e), (4.5, 67.5 - e), (4.5, 4.5 + e), (4.5 + e, 4.5 + e)])
        mo = {0: OR, 1: VIF, -1: GRIS}[s]
        h, b, l = {0: ("0D1B2E", "050D18", .16), 1: ("0C2C3E", "0A3E4A", .62), -1: ("12161B", "0D1014", .0)}[s]
        T.fond(d, h, b, "0397AB" if s == 0 else "0AC8B9" if s else None, l, 6 + 2 * max(s, 0), bas_=.6)
        T.filet(d, 0, 2.0, m=mo, y=(4.5, 67.5), degr=.30, ton=-.12 * (s < 0))
        T.dessus(T.cov(np.abs(d + 5.5) - .4) * (.42 if s >= 0 else .3), "463714" if s == 0 else "0397AB" if s else "2A2D32")
        T.metal(T.losange(172.3, 28.3, 4.3, 4.3, U, V), m=mo, ton=-.12 * (s < 0))     # clou dans chaque entaille
        T.ombre(d, 4, .5, 1)
        if s > 0:
            T.halo(d, 4.4, "0AC8B9", .6)
        T.fin(nom)


# ------------------------------------------------------------------ 4 et 5. Ornements de la selection
def coude(T, P, U, V, q, l0=3.0, e=11., fond=.80):
    """Un rail : filet d'or epais, bande de nuit, filet de bronze parallele. q : fondu."""
    Q = decale(P, e)
    n = len(P)
    bande = T.poly([tuple(p) for p in P] + [tuple(p) for p in Q[::-1]], U, V)
    v = np.clip(.75 + .25 * T.N1 * .5 + .10 * T.B, 0, 1.3)
    T.dessus(T.cov(bande) * q * fond, rgb("0A1C2C") * v[..., None])
    T.metal(T.trait(Q, 1.2, U, V), m=BRONZE, masque=q, ton=.12, contour=.5)
    T.metal(T.trait(P, l0 if np.ndim(l0) else [l0] * n, U, V), masque=q, contour=.9, ton=.04)
    return Q


def entete():
    """Vide central : x 340 a 860, y 0 a 150."""
    T = Toile(1200, 220, 41)
    U, V = np.abs(T.X - 600), T.Y
    q = np.clip((585 - U) / 190, 0, 1) ** 1.3
    P = [(600, 19), (378, 19), (279, 118), (279, 148), (258, 169), (60, 169), (33, 196), (0, 196)]
    coude(T, P, U, V, q, [3, 3, 3.4, 3.4, 3.2, 2.0, 2.0, 2.0], -10)
    # filet interieur, qui tombe du bord haut
    c = [(386, 0), (268.5, 117.5), (268.5, 146)]
    T.metal(T.trait(c, [1.4, 1.2, .5], U, V), m=BRONZE, ton=.14, contour=.5, masque=q)
    # lames le long des filets
    for x, y, a, L, w, k in ((372, 25, 135, 88, 7.4, .0), (386, 19, 0, 96, 5.6, .0), (250, 169, 180, 120, 5.4, .0),
                             (279, 122, 90, 24, 5.6, 0), (281, 126, -34, 50, 5.4, .12), (281, 134, -8, 36, 4.4, .12)):
        T.metal(T.lame(x, y, a, L, w, U, V, c=k), masque=q, ton=.05)
    # centre : la lune, tenue par deux lames
    T.metal(T.lame(12, 197, -14, 62, 6.4, U, V, c=-.05), ton=.05)
    T.metal(T.lame(10, 201, 14, 40, 4.6, U, V, c=.07), ton=0)
    r = T.rond(600, 194, 18)
    T.ombre(r, 5, .6, 1)
    T.fond(r, "0A2A38", NUIT0, "0397AB", .5, 5)
    T.filet(r, 0, 2.6, y=(176, 212), degr=.34)
    d = croissant(T, 600, 194.5, 11, -90, e=.42, k=.84)
    T.halo(d, 9, "0AC8B9", .5, True)
    T.metal(d, m=LUNE, ton=.20)
    T.gemme(0, 189, 2.8, 4.4, serti=0, lueur=.3, r=5, U=U, ton=.1)
    for x, y, a in ((378, 19, 7.5), (279, 118, 6.5), (279, 148, 4.2), (258, 169, 6.5), (60, 169, 4.2)):
        T.gemme(x, y, a, a * 1.15, serti=1.5, lueur=.62, r=11.5, U=U, V=V, ton=.08)
    T.fin("T_UI_CEntete", True)


def socle():
    """Vide central : 520 de large (x 440 a 960), sur toute la hauteur."""
    T = Toile(1400, 200, 51)
    U, V = np.abs(T.X - 700), T.Y
    q = np.clip((685 - U) / 230, 0, 1) ** 1.3 * np.clip((199 - V) / 34, 0, 1)
    P = [(700, 156), (420, 156), (346, 82), (302, 82), (277, 107), (277, 200)]
    coude(T, P, U, V, q, [3, 3, 3.4, 3.4, 3.4, 2.6], -11)
    c = [(700, 143), (425.4, 143), (351.4, 69), (320, 69)]                # filet exterieur, au-dessus
    T.metal(T.trait(c, [1.3, 1.3, 1.2, .4], U, V), m=BRONZE, ton=.14, contour=.5, masque=q)
    for x, y, a, L, w, k in ((414, 150, -135, 88, 7.4, 0), (428, 156, 0, 120, 5.6, 0), (277, 114, 90, 74, 5.6, 0),
                             (324, 80, -90, 46, 6.6, 0), (331, 79, -68, 36, 4.8, .07), (317, 79, -112, 36, 4.8, -.07),
                             (339, 79, -44, 28, 3.8, .09), (309, 79, -136, 28, 3.8, -.09)):
        T.metal(T.lame(x, y, a, L, w, U, V, c=k), masque=q, ton=.05)
    for x, y, a in ((420, 156, 7), (346, 82, 5), (324, 82, 7.5), (302, 82, 5), (277, 107, 6.5)):
        T.gemme(x, y, a, a * 1.15, serti=1.5, lueur=.62, r=9.5, U=U, V=V, ton=.08, masque=q)
    T.fin("T_UI_CSocle", True)


# ------------------------------------------------------------------ 6. Banniere du salon
def banniere():
    for nom, s in (("T_UI_CBanniere", 0), ("T_UI_CBanniereS", 1)):
        T = Toile(360, 760, 61)
        X, Y = T.X, T.Y
        U = np.abs(X - 180)
        mo = VIF if s else OR
        d = T.poly([(-180, 18), (152, 18), (152, 598), (136, 614), (136, 632), (0, 742), (-180, 742)], U)
        # etoffe : plis qui partent de la tringle, plus larges en bas ; la trame suit les plis
        o = X + 9 * np.sin(Y / 210 + 1.1) + 5 * T.N1 * .5
        p1, p2 = 2 * math.pi * o / 84 + .5 * np.sin(Y / 160), 2 * math.pi * o / 47 + 1.3 + .7 * np.sin(Y / 120 + 2)
        haut = np.exp(-(Y - 18) / 60)
        pli = .62 * np.cos(p1) + .30 * np.cos(p2) + haut * .55 * np.cos(2 * math.pi * X / 25.5)
        creux = np.clip(.62 * np.sin(p1) + .38 * np.sin(p2), -1, 1)
        v = np.clip((Y - 18) / 720, 0, 1)[..., None]
        a, b, c = ("0F2C40", "0A1A2E", "040C18") if not s else ("125062", "0C3448", "071E30")
        C = np.where(v < .5, rgb(a) * (1 - 2 * v) + rgb(b) * 2 * v, rgb(b) * (2 - 2 * v) + rgb(c) * (2 * v - 1))
        z2 = X + pli * 1.2                                               # trame sergee
        trame = np.sin(2 * math.pi * (z2 + Y) / 3.2) * .5 + np.sin(2 * math.pi * (z2 - Y) / 6.4) * .25
        # brocart ton sur ton : treillis de losanges, petite lune dans chaque maille
        gx, gy = (z2 - 180 + 26) % 52 - 26, (Y - 250 + 39) % 78 - 39
        ix, iy = (z2 - 180) % 52 - 26, (Y - 250) % 78 - 39
        tr = np.abs(np.abs(gx) / 26 + np.abs(gy) / 39 - 1) * 21.6 - .55
        bro = np.zeros_like(X)
        for mx, my in ((gx, gy), (ix, iy)):
            m = np.maximum(np.hypot(mx, my) - 7, -(np.hypot(mx - 2.4, my + 2.2) - 5.8))
            bro = np.maximum(bro, T.cov(m))
        bro = np.maximum(bro, T.cov(tr) * .8) * (T.cov(d + 24))
        L = 1 + .20 * pli + .17 * creux + .085 * trame + .04 * T.N2 + .055 * T.N1
        L *= 1 - .38 * np.exp(-(Y - 18) / 16)                            # ombre de la tringle
        L *= 1 - .30 * np.exp(np.minimum(d, 0) / 16)
        use = np.clip(T.N1 - 1.1, 0, 1) * .08                             # etoffe passee par endroits
        C = C * L[..., None] + use[..., None] * rgb("3E6474") * .5
        C = C + rgb("2E6C80" if not s else "4FB4BC") * (bro * (.15 + .05 * s) * L)[..., None]
        T.dessus(T.cov(d), np.clip(C, 0, 1))
        # galon : filet au bord, puis ruban tisse
        cote = .26 * np.sin(2 * math.pi * (Y + U) / 4.6)
        T.filet(d, 0, 2.4, m=mo, y=(18, 742), degr=.26)
        T.filet(d, 7, 3.4, m=OR if s else BRONZE, mod=cote, contour=.5, ton=.05, y=(18, 742))
        T.dessus(T.cov(np.abs(d + 14.5) - .45) * .55, "785A28" if not s else "C8AA6E")
        # signe brode dans la pointe
        embleme(T, 180, 664, 27, s, m=mo, lueur=.25 + .25 * s)
        # portrait
        r = np.hypot(X - 180, Y - 250)
        T.dessus(T.cov(d) * np.clip(1 - np.abs(np.hypot(X - 180, Y - 254) - 104) / 16, 0, 1) ** 1.6 * .75, "00040A")
        if s:
            T.halo(np.abs(r - 102) - 7, 20, "0AC8B9", .55, True)
        for x, y, a, L, w, k in ((22, 354, -14, 92, 9, -.17), (14, 361, 8, 58, 7, -.10), (20, 146, 14, 74, 7.4, .15), (10, 141, -10, 40, 5.4, .10)):
            T.metal(T.lame(x, y, a, L, w, U, c=k), m=mo)
        T.metal(np.abs(r - 105.6) - 1.5, m=OR if s else BRONZE, y=(142, 358), ton=.05)
        T.dessus(T.cov(np.abs(r - 102.4) - 2.2), "020912")
        T.metal(np.abs(r - 98) - 3, m=mo, y=(150, 350), degr=.34)
        u, w_ = T.tourne(180, 250, 60)
        T.dessus(T.cov(T.boite(101.4, -.35, 103.4, .35, u, w_)) * .8, "785A28" if not s else "CDFAFA")
        for y, ry in ((146, 9.5), (355, 11)):
            T.gemme(180, y, 7, ry, serti=1.7, lueur=.4 + .3 * s, r=11, ton=.08 * s)
        T.perce(T.rond(180, 250, 95))
        # tringle
        T.metal(T.boite(17, 11, 343, 20), large=3.2, m=mo, y=(11, 20), degr=.34)
        for x in (84, 126):                                              # anneaux d'attache
            T.metal(T.boite(x + 0, 8.5, x + 9, 25, U), large=2., m=OR)
        T.metal(T.lame(158, 15.5, 0, 19.4, 10, U), m=mo)
        T.metal(T.losange(163, 15.5, 4.5, 9, U), m=OR)
        T.metal(T.lame(0, 15.5, 0, 72, 12, U), m=mo)
        T.gemme(180, 15.5, 8.5, 9.8, serti=1.7, lueur=.35 + .25 * s, r=8, ton=.06 * s)
        T.ombre(np.maximum(d, -np.where(r < 100, 9., -99.)), 7, .55, 3)
        if s:
            T.halo(np.where(r < 100, 99, d), 13, "0AC8B9", .42)
        T.perce(T.rond(180, 250, 95))
        T.fin(nom)


# ------------------------------------------------------------------ 7. Carte de l'ecran de chargement
def charge():
    for nom, s in (("T_UI_CCharge", 0), ("T_UI_CChargeS", 1)):
        T = Toile(340, 600, 71)
        U = np.abs(T.X - 170)
        mo = VIF if s else OR
        e = 9
        x1, y0, y1 = 165.2, 4.8, 595.2
        d = T.poly([(-170, y0), (x1 - e, y0), (x1, y0 + e), (x1, y1 - e), (x1 - e, y1), (-170, y1)], U)
        T.fond(d, "0C1D30", "020A14", "0AC8B9" if s else "005A82", .34 if s else .12, 5)
        b = T.boite(14, 500, 326, 586)                                   # bandeau du nom
        T.fond(b, "0C2136" if not s else "0E3C4C", "030B16" if not s else "06222E", "0397AB" if not s else "0AC8B9", .16 + .22 * s, 7, y=(500, 586))
        T.eclaire(T.cov(b) * np.exp(-(U / 120) ** 2) * np.clip(1 - (T.Y - 500) / 60, 0, 1) ** 2 * (.13 + .15 * s), "0AC8B9")
        T.filet(d, 0, 2.2 + .5 * s, m=mo, degr=.24)
        f = np.maximum(T.boite(12.6, 12.6, 327.4, 587.4), -T.boite(14, 14, 326, 586))
        T.metal(np.abs(T.boite(13.3, 13.3, 326.7, 586.7)) - .7, m=OR if s else BRONZE, contour=.3, ton=.08)
        del f
        T.metal(T.boite(14, 500, 326, 502), m=mo, contour=0)               # filet du bandeau, sous la fenetre
        T.dessus(T.cov(np.abs(T.Y - 505.2) - .4) * T.cov(T.boite(20, 495, 320, 580)) * .6, "785A28" if not s else "0AC8B9")
        # coins : petites griffes tenues dans la marge
        for y, g in ((T.Y, 1), (600 - T.Y, 1)):
            T.metal(T.lame(x1 - 9.6, 9.2, 180, 40, 5.0, U, y), m=mo)
            T.metal(T.lame(160.6, 14.4, 90, 40, 5.0, U, y), m=mo)
            T.metal(T.losange(158.8, 11.2, 5.0, 5.0, U, y), m=mo)
        # fleurons
        for y in (T.Y, 600 - T.Y):
            T.metal(T.lame(4, 7.4, 0, 62, 6.4, U, y), m=mo)
            T.metal(T.lame(4, 10.4, -4, 32, 4.0, U, y, c=.06), m=OR)
            T.gemme(0, 7.4, 6.4, 4.6, serti=1.1, lueur=.35 + .3 * s, r=6, U=U, V=y, ton=.08 * s)
        T.gemme(170, 507.5, 7, 4.2, serti=1.1, lueur=.35 + .3 * s, r=8, ton=.08 * s)
        T.ombre(d, 4, .5, 1)
        if s:
            T.halo(d, 4.8, "F0D890", .75)
        T.perce(T.boite(14, 14, 326, 500))
        T.fin(nom)


# ------------------------------------------------------------------ 8. Icone de profil
def niveau():
    T = Toile(160, 160, 81)
    r = np.hypot(T.X - 80, T.Y - 80)
    U = np.abs(T.X - 80)
    T.dessus(T.cov(r - 71), "020912")
    T.fond(r - 71, "0B2432", NUIT0, "0397AB", .35, 4)
    T.metal(np.abs(r - 69.6) - 1.4, m=BRONZE, y=(9, 151), ton=.08)
    u, v = T.tourne(80, 80, 72)
    T.dessus(T.cov(T.boite(64.9, -.32, 67.1, .32, u, v)) * .9, "8C6E3A")
    T.metal(np.abs(r - 61) - 3, m=OR, y=(19, 141), degr=.36)
    # deux branches montent le long de l'anneau
    for a, L, w, k in ((38, 38, 7.0, -.15), (4, 34, 6.0, -.12), (-26, 28, 5.0, -.10)):
        x, y = 69.5 * math.cos(math.radians(a)), 80 + 69.5 * math.sin(math.radians(a))
        T.metal(T.lame(x, y, a - 90, L, w, U, c=-k * .8), m=OR)
    T.metal(T.lame(4, 11.5, 13, 32, 6, U, c=.10), m=OR)
    T.gemme(80, 11.5, 5.4, 6.8, serti=1.5, lueur=.5, r=8)
    # cartouche
    d = T.poly([(-40, 139), (20, 139), (27, 148.2), (20, 157.4), (-40, 157.4)], U)
    T.metal(T.lame(24, 148.4, -20, 25, 6, U, c=.10), m=OR)
    T.fond(d, "0A2230", NUIT0, "0AC8B9", .30, 3)
    T.filet(d, 0, 1.9, m=OR, degr=.3)
    T.ombre(np.minimum(r - 71, d), 3.4, .5, 1)
    T.perce(r - 58)
    T.fin("T_UI_CNiveau")


# ------------------------------------------------------------------ 9. Partie trouvee
def accepte():
    T = Toile(640, 640, 91)
    x, y = T.X - 320, T.Y - 320
    r = np.hypot(x, y)
    U = np.abs(x)
    yy = (30, 610)
    # interieur de nuit translucide
    k = np.clip(r / 262, 0, 1)[..., None]
    C = rgb("0A2234") * (1 - k ** 1.6) + rgb("020B16") * k ** 1.6
    C = C * (1 + .13 * T.N1 + .04 * T.N2)[..., None] + rgb("0397AB") * (.42 * np.exp(-np.maximum(256 - r, 0) / 15))[..., None]
    T.dessus(T.cov(r - 262) * .92, np.clip(C, 0, 1))
    u, v = T.tourne(320, 320, 12)                                        # rayons de lune, presque rien
    T.eclaire(T.cov(r - 250) * np.clip(1 - np.abs(v) / (u * .10 + 1), 0, 1) * np.clip((r - 150) / 100, 0, 1) ** 2 * .07, "0AC8B9")
    # couronne exterieure : bande graduee
    c = np.abs(r - 281) - 13
    T.dessus(T.cov(np.abs(r - 276) - 20), "020A14")
    v0 = (1 + .14 * T.N1 + .05 * T.N2)[..., None]
    T.dessus(T.cov(c), np.clip(rgb("0A2232") * v0 * (1.25 - .5 * T.Y / 640)[..., None], 0, 1))
    for n, a, b, l, col, op in ((180, 284, 290, .5, "785A28", .95), (60, 280, 290, .7, "C8AA6E", .95), (12, 274, 290, 1.0, "F0E6D2", 1.)):
        u, v = T.tourne(320, 320, n)
        T.dessus(T.cov(T.boite(a, -l, b, l, u, v)) * op, col)
    u, v = T.tourne(320, 320, 60, 3)                                     # points lumineux entre les graduations
    T.dessus(T.cov(T.losange(273.5, 0, 1.6, 1.6, u, v)) * .9, "0AC8B9")
    T.metal(np.abs(r - 295.2) - 1.9, m=OR, y=yy, degr=.36)
    T.metal(np.abs(r - 267.5) - 1.0, m=BRONZE, y=yy, ton=.12)
    # anneau de lumiere puis gros filet d'or
    T.metal(np.abs(r - 259.5) - 4.6, m=OR, y=yy, degr=.42)
    T.halo(np.abs(r - 251) - 1, 15, "0AC8B9", .75, True)
    T.dessus(T.cov(np.abs(r - 251) - 1.5), "7DF2EA")
    T.metal(np.abs(r - 243.5) - .6, m=BRONZE, y=yy, ton=.1, contour=.4)
    # quatre fers aux points cardinaux, huit petits entre eux
    u, v = T.tourne(320, 320, 12)
    q = T.tourne(320, 320, 4)
    aux = np.clip((np.abs(q[1]) - 60) / 4, 0, 1)
    T.metal(T.losange(267, 0, 17, 5.5, u, v), m=OR, masque=aux)
    for sg in (1, -1):
        w = q[1] * sg
        T.metal(T.lame(276, 6, 97, 104, 11, q[0], w, c=.105), m=OR)
        T.metal(T.lame(291, 5, 91, 62, 8, q[0], w, c=.055), m=OR)
        T.metal(T.lame(255, 5, 98, 66, 8, q[0], w, c=.045), m=OR)
    T.metal(T.losange(272, 0, 42, 15, *q), m=OR, large=3.4)
    T.gemme(272, 0, 30, 9, serti=1.2, lueur=.55, r=14, U=q[0], V=q[1], ton=.05)
    # halo doux
    T.dessous(np.clip(1 - np.maximum(r - 296, 0) / 23, 0, 1) ** 2 * .50 * (r > 285), "0AC8B9")
    T.fin("T_UI_CAccepte")


# ------------------------------------------------------------------ 10, 11, 12. Montures
def montures():
    for nom, s in (("T_UI_CRune", 0), ("T_UI_CRuneS", 1)):              # trou de 104
        T = Toile(128, 128, 101)
        r = np.hypot(T.X - 64, T.Y - 64)
        if s:
            T.metal(np.abs(r - 54.3) - 2.3, m=VIF, y=(8, 120), degr=.34)
            T.dessus(T.cov(np.abs(r - 57.4) - .5), "7DF2EA")
        else:
            T.metal(np.abs(r - 53.6) - 1.6, m=ACIER, y=(9, 119), ton=.16, degr=.3)
            T.metal(np.abs(r - 56.2) - .7, m=BRONZE, y=(8, 120), ton=.08, contour=.5)
        q = T.tourne(64, 64, 4, 45)
        T.metal(T.losange(56, 0, 4.4, 7.5, *q), m=VIF if s else BRONZE, ton=0 if s else .10)
        q = T.tourne(64, 64, 4)
        T.metal(T.losange(56, 0, 3.6, 3.6, *q), m=VIF if s else BRONZE, ton=0 if s else .1)
        T.ombre(np.abs(r - 55) - 2.4, 4, .5, 1)
        if s:
            T.halo(np.abs(r - 57) - 1, 6.2, "0AC8B9", .85, p=1.6)
        T.perce(r - 52)
        T.fin(nom)
    for nom, s in (("T_UI_CRond", 0), ("T_UI_CRondS", 1)):              # trou de 108
        T = Toile(128, 128, 111)
        r = np.hypot(T.X - 64, T.Y - 64)
        T.metal(np.abs(r - 55.9) - 1.9, m=VIF if s else OR, y=(7, 121), degr=.40)
        T.metal(np.abs(r - 59.0) - .55, m=OR if s else BRONZE, y=(5, 123), contour=.4, ton=.1)
        T.ombre(np.abs(r - 57) - 2.4, 4, .5, 1)
        if s:
            T.halo(np.abs(r - 57.5) - 2, 4.4, "FFD98A", .80, p=1.5)
        T.perce(r - 54)
        T.fin(nom)
    for nom, s in (("T_UI_CCarre", 0), ("T_UI_CCarreS", 1)):            # trou de 116
        T = Toile(128, 128, 121)
        U, V = np.abs(T.X - 64), np.abs(T.Y - 64)
        d = T.boite(3.6, 3.6, 124.4, 124.4) if not s else T.boite(2.8, 2.8, 125.2, 125.2)
        T.metal(np.abs(d + (1.2 if not s else 1.6)) - (1.2 if not s else 1.6), m=VIF if s else OR, y=(3, 125), degr=.34, ton=-.06 * (1 - s))
        if s:                                                            # coins : equerres effilees, tenues hors du trou
            T.metal(np.minimum(T.poly([(62.7, 30), (62.7, 62.7), (58.2, 58), (58.2, 38)], U, V), T.poly([(30, 62.7), (62.7, 62.7), (58, 58.2), (38, 58.2)], U, V)), m=VIF, large=1.4)
            T.metal(T.losange(59.9, 59.9, 3.0, 3.0, U, V), m=VIF, ton=.1)
        T.ombre(d, 3, .5, .75)
        if s:
            T.halo(d, 2.8, "FFD98A", .7, p=1.4)
        T.perce(T.boite(6, 6, 122, 122))
        T.fin(nom)


# ------------------------------------------------------------------ 13. Monnaie, blason
def monnaie():
    """Un eclat de lune taille : croissant a facettes, arete au milieu."""
    T = Toile(96, 96, 131)
    a0 = math.radians(-40)
    ca, sa = math.cos(a0), math.sin(a0)
    x, y = (T.X - 45.5) * 1.1, (T.Y - 50.5) * 1.1
    U, V = x * ca + y * sa, -x * sa + y * ca                             # ouverture vers +U
    an = [58, 88, 118, 150, 183, 214, 246, 276, 302]
    ex = [(38 * math.cos(math.radians(a)), 38 * math.sin(math.radians(a))) for a in an]
    p0, p1 = ex[0], ex[-1]
    # corde interieure : arc passant par les deux cornes, creuse a u = -9
    xc = (p0[0] ** 2 + p0[1] ** 2 - 81) / (2 * (p0[0] + 9))
    ri = xc + 9
    b0 = math.atan2(p0[1], p0[0] - xc) % (2 * math.pi)
    b1 = math.atan2(p1[1], p1[0] - xc) % (2 * math.pi)
    it = [(xc + ri * math.cos(b), ri * math.sin(b)) for b in np.linspace(b0, b1, 7)]
    ar = [p0] + [tuple(np.array(ex[i]) * (1 - k) + np.array(it[j]) * k) for i, j, k in ((1, 1, .50), (2, 1, .62), (3, 2, .50), (4, 3, .56), (5, 4, .44), (6, 5, .60), (7, 5, .52))] + [p1]
    tout = poly(ex + it[::-1][1:-1], U, V)
    T.halo(tout, 11.5, "5A5CFF", .85)
    T.halo(tout, 5, "9FB4FF", .55)
    T.dessus(T.cov(tout - 1.1), "0B0730")
    ton = [.44, .30, .52, .38, .62, .80, .66, .92]                       # pans exterieurs, du bas vers le haut
    F = [([ex[i], ex[i + 1], ar[i + 1], ar[i]], ton[i]) for i in range(8)]
    F = [([p for j, p in enumerate(P) if p != P[j - 1]], t) for P, t in F]
    lien = [(0, 1), (1, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 5), (5, 6)]
    ton2 = [.74, .60, .84, .96, .70, .52, .40, .58]                      # pans interieurs : la lumiere ressort
    for i, (a, b) in enumerate(lien):
        P = [ar[i], ar[i + 1], it[b], it[a]]
        F.append(([p for j, p in enumerate(P) if math.dist(p, P[j - 1]) > .1], ton2[i]))
    for P, t in F:
        if len(P) < 3:
            continue
        c = np.mean(P, 0)
        g = ((U - c[0]) * .012 - (V - c[1]) * .016)
        T.dessus(T.cov(np.maximum(poly(P, U, V) - .3, tout)), rampe(VIOLET, t + g + .035 * T.N1 + .02 * T.B))
    for i in range(8):                                                   # aretes vives
        T.eclaire(T.cov(np.maximum(T.trait([ar[i], ar[i + 1]], 1.0, U, V), tout)) * .75, "E8ECFF")
        if 0 < i:
            T.eclaire(T.cov(np.maximum(T.trait([ex[i], ar[i]], .6, U, V), tout)) * .45, "C8D0FF")
    T.eclaire(T.cov(np.abs(tout + .7) - .55) * np.clip((52 - T.Y) / 44, .10, 1) * .8, "DCE4FF")
    T.eclaire(np.exp(-(T.rond(26, 47, 0) / 8) ** 2) * .55 * T.cov(tout), "7FF0FF")
    for (gx, gy, L) in ((32, 32, 10), (62, 67, 5.5)):                    # eclats
        st = np.minimum(T.losange(gx, gy, 1.2, L), T.losange(gx, gy, L * .8, 1.1))
        T.halo(np.maximum(st, T.rond(gx, gy, L)), 4, "CDD8FF", .5, True)
        T.dessus(T.cov(st), "FFFFFF")
    for gx, gy, a, b in ((66, 40, 4.2, 6.6), (55, 54, 2.8, 4.4), (74, 55, 2.2, 3.4)):    # poussiere de lune dans le creux
        T.gemme(gx, gy, a, b, m=VIOLET, serti=0, lueur=.55, r=6, ton=.10)
    T.fin("T_UI_CEssence")


def maitrise():
    """Blason aile : plumes qui montent, serrees les unes contre les autres, ecu de nuit et lune."""
    T = Toile(160, 160, 141)
    U, V = np.abs(T.X - 80), T.Y
    tout = np.full(U.shape, 99., np.float32)
    PL = [(17, 104, 30, 34, 12, -.12), (18, 99, 13, 46, 13.5, -.13), (19, 93, -4, 54.5, 14.5, -.13), (19, 86, -20, 60, 15, -.12), (18, 78, -36, 67, 14.5, -.10), (16, 70, -52, 60, 12.5, -.08)]
    CO = [(16, 102, 22, 19, 9, -.10), (16, 96, 4, 26, 10.5, -.12), (17, 89, -14, 30, 11.5, -.12), (17, 81, -32, 32, 11.5, -.10), (15, 72, -50, 29, 10, -.08)]
    for k, L_ in enumerate((PL, CO)):
        for x, y, a, L, w, c in L_:
            d = T.lame(x, y, a, L, w, U, V, c=c)
            tout = np.minimum(tout, d)
            T.dessus(np.clip(1 - np.maximum(d, 0) / 3.2, 0, 1) ** 2 * .5 * (T.A > .4), "0A0602")
            T.metal(d, contour=1.0, degr=.20, y=(16, 122), rel=1.05, ton=-.08 if k else -.03)
            T.dessus(T.cov(np.abs(d + 1.9) - .32) * .62, "1C1306")         # gorge gravee le long du bord
    for x, y, a, L, w, c in ((8, 113, 64, 33, 8, -.12), (0, 116, 90, 40, 10, 0)):     # queue
        d = T.lame(x, y, a, L, w, U, V, c=c)
        tout = np.minimum(tout, d)
        T.metal(d, contour=1.1, y=(110, 156))
    d = T.poly([(0, 36), (11, 47), (25, 49), (24, 91), (0, 127), (-24, 91), (-25, 49), (-11, 47)], T.X - 80, V)
    tout = np.minimum(tout, d)
    T.dessus(np.clip(1 - np.maximum(d, 0) / 6, 0, 1) ** 2 * .7 * (T.A > .3), "00040A")
    T.fond(d, "0A3040", NUIT0, "0AC8B9", .5, 5, bas_=.3)
    T.filet(d, 0, 4.6, degr=.42, y=(36, 127))
    T.filet(d, 6, 1.0, m=BRONZE, contour=0, ton=.12)
    c = croissant(T, 80, 76, 14.5)
    T.halo(c, 13, "0AC8B9", .55, True)
    T.metal(c, m=LUNE, ton=.20, degr=.3)
    T.gemme(80, 104, 3.6, 5.6, serti=1.1, lueur=.4, r=7)
    for x, y, a, L, w, k in ((4, 45, -52, 25, 7, -.08), (0, 42, -90, 35, 10, 0)):     # cimier
        e = T.lame(x, y, a, L, w, U, V, c=k)
        tout = np.minimum(tout, e)
        T.metal(e, contour=1., y=(6, 48))
    T.gemme(80, 41, 5.6, 7.6, serti=1.6, lueur=.45, r=8)
    T.ombre(tout, 5, .55, 2)
    T.fin("T_UI_CMaitrise")


# ------------------------------------------------------------------ 14. Signes blancs
def signes():
    n, z = 96, 6
    c = (np.arange(n * z) + .5) / (n * z) * 2 - 1
    U, V = np.meshgrid(c.astype(np.float32), c.astype(np.float32))
    R, AN, aU = np.hypot(U, V), np.arctan2(V, U), np.abs(U)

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
        """Lame effilee centree, le long de A ; L, w : demi-longueur, demi-largeur."""
        r = (L * L + w * w) / (2 * w)
        return np.hypot(A, np.abs(B) + r - w) - r

    def pg(P, A=U, B=V):
        return poly(P, A, B)

    def un(*d):
        return np.minimum.reduce(d)

    def ot(d, *e):
        return np.maximum.reduce([d] + [-x for x in e])

    # --- classes
    A, B = tour(-45)                                                     # A vers le haut a droite
    epee = un(pg([(-.36, -.125), (.80, -.125), (1.12, 0), (.80, .125), (-.36, .125)], A, B), pg([(-.50, -.34), (-.34, -.40), (-.34, .40), (-.50, .34)], A, B),
              bx(-.72, 0, .24, .08, 0, A, B), lo(-1.02, 0, .15, .15, A, B))
    A2, B2 = tour(-135)                                                  # A2 vers le haut a gauche, B2 vers le haut a droite
    hache = un(bx(-.09, 0, 1.0, .085, .03, A2, B2), lo(-1.12, 0, .13, .13, A2, B2),            # deux fers en croissant
               ot(ro(.56, 0, .53, A2, B2), ro(1.13, 0, .42, A2, B2), ro(-.01, 0, .42, A2, B2)))
    y_ = math.sqrt(1.0 - .52 ** 2)
    tireur = un(np.maximum(np.abs(np.hypot(A + .42, B) - 1.0) - .09, -(A - .10)), seg([(.10, -y_), (-.34, 0), (.10, y_)], .075, A, B), bx(-.05, 0, .78, .06, 0, A, B),
                pg([(.66, -.24), (1.14, 0), (.66, .24), (.76, 0)], A, B), pg([(-.62, 0), (-.80, -.20), (-1.06, -.20), (-.92, 0), (-1.06, .20), (-.80, .20)], A, B))

    def dague(A, B):                                                     # pointe vers +A
        return un(pg([(-.22, -.15), (.56, -.17), (1.14, 0), (.56, .17), (-.22, .15)], A, B), pg([(-.44, -.36), (-.20, -.26), (-.20, .26), (-.44, .36), (-.36, 0)], A, B),
                  bx(-.62, 0, .24, .09, 0, A, B), ro(-.90, 0, .135, A, B))
    g1, g2 = tour(52, -.12, .0), tour(128, .12, .0)
    D1, D2 = dague(*g1), dague(*g2)
    ex, ey = U - .28, V + .30
    e4 = ((np.abs(ex) ** .60 + np.abs(ey) ** .60) ** (1 / .60) - .66) * .5
    mage = un(e4, bx(-.64, 0, .50, .09, 0, A, B), lo(-1.12, 0, .14, .14, A, B), ot(np.maximum(np.abs(ro(.28, -.30, .60)) - .08, .30 - (ey - ex) * .7071), e4 - .08),
              lo(-.58, -.62, .14, .21), lo(.78, .56, .12, .18))
    ecu = pg([(-.76, -.66), (0, -.90), (.76, -.66), (.70, .14), (.42, .60), (0, .94), (-.42, .60), (-.70, .14)])
    tank = ot(ecu, np.abs(ecu + .20) - .045, np.maximum(ecu + .24, U))
    coupe = un(np.maximum(ro(0, .02, .56), .06 - V), bx(0, .66, .085, .20), pg([(-.40, .92), (-.26, .76), (.26, .76), (.40, .92)]), lo(0, .66, .17, .10))
    pt = lambda a, r: tour(a, r * math.cos(math.radians(a)), .02 + r * math.sin(math.radians(a)))
    soutien = un(coupe, lo(0, -.18, .17, .17), *[ve(*pt(a, .64), .27, .095) for a in (-90, -52, -128)], *[ve(*pt(a, .78), .16, .085) for a in (-16, -164)])
    toutes = un(*[lo(.64 * math.sin(i * math.pi / 3), -.64 * math.cos(i * math.pi / 3), .235, .29) for i in range(6)])
    # --- postes
    carre = bx(0, 0, .84, .84)
    phaut = un(ot(np.maximum(carre, np.maximum(U, V) - .62), bx(.40, .40, .84, .84)), np.maximum(ot(carre, bx(-.13, -.13, .84, .84)), -np.minimum(U + .26, V + .26)), lo(.19, .19, .22, .22))
    # griffe : une lame droite entre deux lames courbes
    tx, ty, bx0, by0 = .62, -.90, .10, .92
    L = math.hypot(bx0 - tx, by0 - ty)
    ca, sa = (bx0 - tx) / L, (by0 - ty) / L
    a_, b_ = (aU - (tx + bx0) / 2) * ca + (V - (ty + by0) / 2) * sa, (aU - (tx + bx0) / 2) * sa - (V - (ty + by0) / 2) * ca
    arc = lambda s_: np.hypot(a_, b_ + (L * L / 4 + s_ * s_) / (2 * s_) - s_) - (L * L / 4 + s_ * s_) / (2 * s_)
    pjungle = un(ot(arc(.46), arc(.13)), ve(V + .14, U, .78, .19))
    coin = ot(bx(-.32, -.32, .52, .52), bx(-.05, -.05, .52, .52))
    pmilieu = un(np.maximum(np.abs(U + V) / 1.414 - .17, carre), coin, coin[::-1, ::-1])
    psoutien = un(ot(ecu, ecu + .17), lo(0, -.08, .25, .40))
    # --- outils
    corps = pg([(-.34, -.34), (.34, -.34), (.64, .06), (.76, .46), (.64, .78), (.38, .92), (-.38, .92), (-.64, .78), (-.76, .46), (-.64, .06)])
    sac = un(ot(corps, lo(0, .36, .23, .30)), bx(0, -.475, .38, .075, .04), pg([(-.30, -.61), (-.50, -.92), (-.18, -.80), (0, -.94), (.18, -.80), (.50, -.92), (.30, -.61)]))

    def el(x, y, rx, ry):
        return (np.hypot((U - x) / rx, (V - y) / ry) - 1) * ry
    pile = np.full(U.shape, 9., np.float32)
    for x, y in ((-.28, .46), (-.22, .14), (-.30, -.18), (-.24, -.50)):   # tranche et dessus de chaque piece
        j = un(np.maximum(np.maximum(np.abs(U - x) - .54, y - V), V - y - .16), el(x, y, .54, .21), el(x, y + .16, .54, .21))
        pile = un(ot(pile, j - .055), j)
    pile = ot(pile, np.abs(el(-.24, -.50, .37, .12)) - .028)
    pieces = un(ot(pile, ro(.44, .36, .55)), ot(ro(.44, .36, .47), lo(.44, .36, .18, .26)))
    profil = un(ro(0, -.42, .42), np.maximum(ro(0, .98, .84), V - .86))
    dents = np.maximum(np.abs(R * np.sin((AN + math.pi / 8) % (math.pi / 4) - math.pi / 8)) - (.20 - .10 * np.clip((R - .66) / .28, 0, 1)), R - .94)
    rouage = ot(un(R - .70, dents), R - .30)
    A3, B3 = tour(45, -.20, -.20)
    loupe = un(np.abs(np.hypot(A3, B3) - .50) - .11, bx(.98, 0, .34, .13, .04, A3, B3))
    cadenas = un(ot(bx(0, .38, .68, .52, .05), ro(0, .28, .14), pg([(-.065, .30), (.065, .30), (.11, .66), (-.11, .66)])),
                 np.maximum(np.abs(ro(0, -.42, .36)) - .10, V + .42), bx(-.36, -.28, .10, .16), bx(.36, -.28, .10, .16))
    A4, B4 = tour(135)                                                   # vers le bas a gauche
    crayon = ot(pg([(-1.06, -.22), (.56, -.22), (1.12, 0), (.56, .22), (-1.06, .22)], A4, B4), bx(-.68, 0, .045, .4, 0, A4, B4), bx(-.06, -.02, .50, .032, 0, A4, B4))
    corbeille = un(ot(pg([(-.60, -.36), (.60, -.36), (.50, .90), (-.50, .90)]), seg([(0, -.12), (0, .66)], .11), seg([(-.28, -.12), (-.24, .66)], .11), seg([(.28, -.12), (.24, .66)], .11)),
                   bx(0, -.56, .76, .095, .02), ot(bx(0, -.72, .27, .18), bx(0, -.62, .155, .15)))
    h = .92                                                              # de : cube vu d'un coin, points en creux
    kx = h * math.cos(math.radians(30))
    cube = un(pg([(0, -h), (kx, -h / 2), (0, 0), (-kx, -h / 2)]), pg([(-kx, -h / 2), (0, 0), (0, h), (-kx, h / 2)]), pg([(kx, -h / 2), (kx, h / 2), (0, h), (0, 0)])) + .045

    def point(face, a, b, r=.13):                                        # a, b dans -1..1 sur la face
        p, e1, e2 = (((0, -h / 2), (kx / 2, h / 4), (-kx / 2, h / 4)), ((-kx / 2, h / 4), (kx / 2, h / 4), (0, h / 2)), ((kx / 2, h / 4), (kx / 2, -h / 4), (0, h / 2)))[face]
        X, Y, D = U - p[0], V - p[1], e1[0] * e2[1] - e1[1] * e2[0]
        return (np.hypot((X * e2[1] - Y * e2[0]) / D - a, (e1[0] * Y - e1[1] * X) / D - b) - r / .46) * .46
    de = ot(cube, point(0, 0, 0, .15), point(1, -.42, -.42), point(1, .42, .42), point(2, -.45, .45, .12), point(2, 0, 0, .12), point(2, .45, -.45, .12))
    chevron = pg([(-.86, -.40), (-.60, -.58), (0, .06), (.60, -.58), (.86, -.40), (0, .64)])
    coche = pg([(-.90, .06), (-.66, -.20), (-.26, .24), (.66, -.74), (.92, -.50), (-.26, .78)])
    maison = un(ot(pg([(0, -.44), (.62, .10), (.62, .84), (-.62, .84), (-.62, .10)]), pg([(-.19, .90), (-.19, .36), (0, .18), (.19, .36), (.19, .90)])),
                pg([(0, -.92), (.98, -.02), (.80, .16), (0, -.58), (-.80, .16), (-.98, -.02)]), bx(.52, -.66, .11, .20))
    page = pg([(.05, -.56), (.40, -.74), (.92, -.74), (.92, .50), (.42, .50), (.05, .68)], aU, V)
    livre = un(ot(page, np.abs(lo(.49, -.12, .24, .34, aU, V)) - .05), np.maximum(seg([(1.2, .67), (.44, .67), (0, .86)], .11, aU, V), aU - .92))
    corps = pg([(0, -.96), (.20, -.58), (.46, -.18), (.56, .10), (.58, .34), (-.58, .34), (-.56, .10), (-.46, -.18), (-.20, -.58)])
    goutte = ot(un(corps, ro(0, .34, .58)), np.maximum(np.abs(ro(0, .34, .355)) - .06, np.maximum(U + .04, .30 - V)))
    vase = pg([(-.52, -.84), (.52, -.84), (.50, -.38), (.34, .02), (.10, .22), (-.10, .22), (-.34, .02), (-.50, -.38)])
    trophee = un(ot(vase, lo(0, -.42, .17, .25)), np.maximum(np.abs(np.hypot(aU - .50, V + .46) - .31) - .075, .46 - aU), bx(0, .38, .09, .20), pg([(-.42, .90), (-.42, .70), (-.22, .54), (.22, .54), (.42, .70), (.42, .90)]))
    etoile = pg([(r_ * math.sin(i * math.pi / 5), -r_ * math.cos(i * math.pi / 5) + .06) for i, r_ in enumerate([.98, .43] * 5)])

    D = {"Combattant": un(epee, ot(hache, epee - .085)), "Tireur": tireur, "Assassin": un(D1, ot(D2, D1 - .085)), "Mage": mage, "Tank": tank, "Soutien": soutien, "Toutes": toutes,
         "PHaut": phaut, "PBas": phaut[::-1, ::-1], "PJungle": pjungle, "PMilieu": pmilieu, "PSoutien": psoutien, "Sac": sac, "Pieces": pieces, "Profil": profil, "Rouage": rouage, "Loupe": loupe,
         "Cadenas": cadenas, "Crayon": crayon, "Corbeille": corbeille, "De": de, "Chevron": chevron, "Coche": coche, "Maison": maison, "Livre": livre,
         "Goutte": goutte, "Trophee": trophee, "Etoile": etoile}
    for k, d in D.items():
        j, i = np.where((d < 0).any(1))[0], np.where((d < 0).any(0))[0]        # recentre sur l'encombrement
        d = np.roll(d, ((n * z - 1 - j[0] - j[-1]) // 2, (n * z - 1 - i[0] - i[-1]) // 2), (0, 1))
        put("T_UI_G" + k, np.ones(3), np.clip(.5 - d * n * z / 2, 0, 1).reshape(n, z, n, z).mean((1, 3)))
    log("signes", len(D))


for w in JOBS:
    globals()[w]()
log("FINI")
