"""Peint les illustrations de l'interface : fonds de champion, cartes, portraits, accueil, mini-carte.

Part des photos du studio (mes modeles et ma carte), puis peint ciel, brume, lumiere, etincelles et coups de pinceau.
Travaux : fond0..29 carte0..29 portrait (tous) ou portrait0..29 accueil minicarte planche
Champions 6 a 29 : la photo "carteN" les montre en pied, "busteN" est cadree sur la tete ; le cadrage est calcule. LIEU donne la photo du decor (retournee si negative).
"""
import math
import os
import re
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
JOBS = sys.argv[sys.argv.index("--") + 1:]
sys.argv = [sys.argv[0], "--"]
from cadres import Forge, bruit, flou, log, put, rgb, seuil          # noqa: E402
from blib import OUT, PREVIEW, save_png                         # noqa: E402

ST = os.path.join(OUT, "studio")
# Pour chaque champion : ombres, brume, lumiere, accent, place de l'astre (0-1), magie
TH = [
    dict(nom="Kaldor", o="0B0E1C", b="37507A", l="FFB870", a="FF7A2A", astre=(.70, .30), braise="FFA040"),
    dict(nom="Sylve", o="07120F", b="2F6A55", l="C4FFD8", a="4AF0A8", astre=(.72, .26), braise="9CFFD0"),
    dict(nom="Ignara", o="16080A", b="7A2C22", l="FFC060", a="FF5A1E", astre=(.64, .34), braise="FFB03A"),
    dict(nom="Gorn", o="061317", b="3E6270", l="FFE0A8", a="FFB030", astre=(.68, .28), braise="FFC860"),
    dict(nom="Vesper", o="0D0718", b="4A2C78", l="D8A8FF", a="B050FF", astre=(.68, .30), braise="C880FF"),
    dict(nom="Elwen", o="080D1E", b="3A5C9C", l="DCEBFF", a="7AB4FF", astre=(.66, .24), braise="CFE4FF"),
    dict(nom="Odile", o="150A0C", b="5E2F2C", l="FFD9A0", a="FF3A30", astre=(.70, .28), braise="FF6A50", lieu=10),
    dict(nom="Nerys", o="070818", b="2B3378", l="FFE9B0", a="6E78FF", astre=(.68, .24), braise="FFE9A8", lieu=11),
    dict(nom="Tobrek", o="120C08", b="5A4430", l="FFC27A", a="3CFFC0", astre=(.72, .34), braise="FFB04A", lieu=12),
    dict(nom="Xhal", o="0A0612", b="3A2452", l="D8FF7A", a="96FF24", astre=(.66, .30), braise="B8FF50", lieu=13),
    dict(nom="Lior", o="0A0F18", b="4A5A78", l="FFDFA0", a="38A0FF", astre=(.70, .32), braise="FFD060", lieu=14),
    dict(nom="Isaure", o="14100C", b="6E5A44", l="FFF2CC", a="FFD86A", astre=(.66, .24), braise="FFE8B0", lieu=15),
    dict(nom="Brannoc", o="050D0B", b="24483E", l="B8FFD0", a="46FF90", astre=(.70, .28), braise="80FFB0", lieu=16),
    dict(nom="Ysra", o="081016", b="3A586A", l="E4F4FF", a="8CD8FF", astre=(.64, .24), braise="CFECFF", lieu=17),
    dict(nom="Ravane", o="08070A", b="3E343A", l="F4E4D0", a="F01A2A", astre=(.68, .28), braise="FF5048", lieu=18),
    dict(nom="Corvan", o="090C18", b="35456E", l="DCE8FF", a="6CB0FF", astre=(.68, .26), braise="FF7060", lieu=19),
    dict(nom="Regnault", o="100E0C", b="5E564A", l="FFF0CC", a="FFC85A", astre=(.70, .30), braise="FFDC90", lieu=20),
    dict(nom="Aldrun", o="07100F", b="2C5A58", l="C8FFE8", a="4CFFC0", astre=(.68, .22), braise="A0FFE0", lieu=21),
    dict(nom="Marla", o="16080C", b="743038", l="FFC890", a="FF4058", astre=(.72, .34), braise="FF9A50", lieu=-10),
    dict(nom="Silas", o="080A10", b="3A4458", l="E8F0FF", a="B4D0FF", astre=(.66, .24), braise="DCE8FF", lieu=-11),
    dict(nom="Zaia", o="160E08", b="7A5430", l="FFDC9A", a="FFB024", astre=(.70, .34), braise="FFCC70", lieu=-12),
    dict(nom="Oubok", o="0A1006", b="44562A", l="FFE68A", a="FF9A14", astre=(.68, .32), braise="FFC040", lieu=-16),
    dict(nom="Hilda", o="080D12", b="3C566A", l="E0F6FF", a="78E4FF", astre=(.68, .26), braise="D0F4FF", lieu=-14),
    dict(nom="Itzel", o="06120D", b="24604A", l="FFE8A8", a="20F090", astre=(.70, .30), braise="8CFFC0", lieu=-15),
    dict(nom="Ossian", o="0A0912", b="383A60", l="C8DCFF", a="5CB8FF", astre=(.66, .26), braise="90C8FF", lieu=-13),
    dict(nom="Ormond", o="051012", b="245A60", l="C8FFF4", a="30E0DC", astre=(.68, .26), braise="90FFF0", lieu=-17),
    dict(nom="Cheneval", o="100A06", b="5C4028", l="FFD08A", a="FF8A24", astre=(.68, .30), braise="FFB050", lieu=-18),
    dict(nom="Arlo", o="14080A", b="5E2A34", l="FFDCB0", a="FF2C20", astre=(.70, .30), braise="FFC070", lieu=-19),
    dict(nom="Phalène", o="0D0A16", b="4C4070", l="F4E0FF", a="D8A0FF", astre=(.66, .24), braise="ECC8FF", lieu=-21),
    dict(nom="Oriel", o="0A0E18", b="44587C", l="FFEFC0", a="FFD848", astre=(.70, .26), braise="FFE890", lieu=-20)]
# Champions 30 a 89 : palette tiree de leur accent, decor de leur region (photos 22 a 42 : le Val, le Pont, le Cratere, l'Ile)
DECOR = {30: 34, 44: -34, 50: 42, 66: -42, 31: 22, 68: -22, 73: 40, 80: 36, 81: -40, 32: 30, 45: -30, 62: 11, 83: 26, 33: 29, 48: -29, 78: 31, 34: 36, 39: -36, 49: -31, 52: 18, 58: 13, 87: -41,
         35: 39, 71: -39, 79: 14, 36: 41, 57: -41, 37: 24, 41: -33, 43: 33, 56: 12, 60: -24, 74: 21, 89: -12, 38: 26, 47: -26, 61: 27, 72: -27, 85: 28, 40: 37, 51: -37, 67: 17, 69: 35, 42: 15, 59: -42, 84: -15,
         46: 40, 54: 16, 65: -40, 77: -16, 53: -29, 55: 28, 63: -28, 64: 35, 86: -35, 70: 39, 75: -14, 88: -39, 76: 27, 82: -27}


def palettes():
    """Ombre, brume, lumiere et accent d'un champion, a partir de sa seule couleur."""
    import colorsys
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "Scripts"))
    from champions_60 import SUITE
    hx = lambda c: "".join("%02X" % int(255 * min(1, max(0, v)) + .5) for v in c)
    mel = lambda p, q, k: [u * (1 - k) + v * k for u, v in zip(p, q)]
    for d in sorted(SUITE, key=lambda d: d["id"]):
        h, s, v = colorsys.rgb_to_hsv(*d["accent"])
        chaud = h < .17 or h > .90
        froid = colorsys.hsv_to_rgb((.61 + .10 * ((d["id"] * 7) % 5 - 2) / 2) % 1, .50, .42)      # derriere un accent chaud, une brume froide, et l'inverse
        doux = colorsys.hsv_to_rgb((h + .06) % 1, min(.62, s * .7), .44)
        b = mel(doux, froid, .55 if chaud and d["id"] % 3 else .18)
        TH.append(dict(nom=d["nom"], o=hx([c * .22 + .012 for c in mel(b, froid, .3)]), b=hx(b), l=hx(mel(d["accent"], (1, .90, .72) if chaud or d["id"] % 2 else (.84, .94, 1), .72)), a=hx(d["accent"]),
                       astre=(.64 + .02 * (d["id"] % 5), .24 + .025 * (d["id"] % 4)), braise=hx(mel(d["accent"], (1, .95, .85), .38)), lieu=DECOR[d["id"]]))


palettes()
# Reglages a la main : (agrandissement, decalage x, decalage y) ; sinon le cadrage calcule suffit
AF, AK, AP = {11: (1.12, .0, -40)}, {11: (1.22, .0, -170)}, {}
# Une arme ou une coiffe haute compte dans la silhouette : on rapproche, la tete reste au meme endroit
AF.update({68: (1.35, 0, -476), 79: (1.3, 0, -376), 34: (1.2, 0, -326), 32: (1.15, 0, -276), 65: (1.1, 0, -266), 33: (1.12, 0, -236), 38: (1.1, 0, -226)})
AF.update({85: (1.3, 0, -400), 88: (1.2, 0, -320), 87: (1.1, 0, -190), 86: (1.1, 0, -170)})
AK.update({85: (1.35, 0, -620), 88: (1.22, 0, -430), 86: (1.12, 0, -260), 87: (1.15, 0, -300), 89: (1.08, 0, -160)})
AK.update({68: (1.5, .32, -780), 79: (1.4, 0, -610), 34: (1.3, 0, -500), 32: (1.2, 0, -380), 65: (1.15, 0, -430), 33: (1.2, 0, -320), 73: (1.15, 0, -250), 38: (1.2, 0, -310)})


def lis(nom, dossier=ST):
    im = bpy.data.images.load(os.path.join(dossier, nom + ".png"))
    im.colorspace_settings.name = "Non-Color"
    return np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[::-1].copy()


def taille(A, n, m):
    """Redimensionne (moyenne par paliers puis interpolation)."""
    while A.shape[0] >= 2 * n and A.shape[1] >= 2 * m:
        A = A[:A.shape[0] // 2 * 2, :A.shape[1] // 2 * 2]
        A = (A[::2, ::2] + A[1::2, ::2] + A[::2, 1::2] + A[1::2, 1::2]) / 4

    def ax(k, K):
        p = np.clip((np.arange(k) + .5) * K / k - .5, 0, K - 1.001)
        i = p.astype(int)
        return i, (p - i).astype(np.float32)
    i, f = ax(n, A.shape[0])
    j, g = ax(m, A.shape[1])
    f, g = f[:, None, None], g[None, :, None]
    B = A[i] * (1 - f) + A[i + 1] * f
    return B[:, j] * (1 - g) + B[:, j + 1] * g


def premul(A):
    A = A.copy()
    A[..., :3] *= A[..., 3:]
    return A


def somme(A, r):
    """Moyenne glissante carree."""
    P = np.pad(A, ((r + 1, r), (r + 1, r)) + ((0, 0),) * (A.ndim - 2), mode="edge")
    S = P.cumsum(0, dtype=np.float64).cumsum(1, dtype=np.float64)
    k = 2 * r + 1
    return ((S[k:, k:] - S[:-k, k:] - S[k:, :-k] + S[:-k, :-k]) / (k * k)).astype(np.float32)


def pinceau(C, q=2, force=.8):
    """Coups de pinceau : chaque point prend la couleur du voisinage le plus calme (filtre de Kuwahara)."""
    b = 4 * q
    C = np.pad(C, ((b, b), (b, b), (0, 0)), mode="reflect")
    L = C.mean(-1)
    M, V = somme(C, q), somme(L * L, q) - somme(L, q) ** 2
    best, out = np.full(L.shape, 9., np.float32), np.zeros_like(C)
    for dy, dx in ((-q, -q), (-q, q), (q, -q), (q, q), (0, -q - 1), (0, q + 1), (-q - 1, 0), (q + 1, 0)):
        v = np.roll(V, (dy, dx), (0, 1))
        k = v < best
        best = np.where(k, v, best)
        out[k] = np.roll(M, (dy, dx), (0, 1))[k]
    o = C * (1 - force) + out * force
    o = o + (o - flou(o, 1.6)) * .55
    return o[b:-b, b:-b]                             # touches nettes


def lisse(C, r=3, eps=.003):
    """Fond les petites taches en gardant les contours (filtre guide) : rendu de peinture, sans mosaique."""
    L = C.mean(-1)
    mL, mC = somme(L, r), somme(C, r)
    a = (somme(C * L[..., None], r) - mC * mL[..., None]) / (somme(L * L, r) - mL * mL + eps)[..., None]
    return somme(a, r) * L[..., None] + somme(mC - a * mL[..., None], r)


def ecran(B, C):
    """Lumiere ajoutee sans bruler."""
    return 1 - (1 - np.clip(B, 0, 1)) * (1 - np.clip(C, 0, 1))


def rayons(M, cx, cy, n=36, L=.55):
    """Traine lumineuse depuis un point."""
    h, w = M.shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    S = np.zeros_like(M)
    for i in range(n):
        t = 1 - L * i / n
        S += M[np.clip(cy + (y - cy) * t, 0, h - 1).astype(int), np.clip(cx + (x - cx) * t, 0, w - 1).astype(int)] * (1 - i / n)
    return S / n * 2


def poussiere(h, w, n, seed, r0=1.0, r1=5.0, etire=1.0, zone=None):
    """Etincelles, avec quelques taches floues proches de l'oeil."""
    g = np.random.default_rng(seed)
    P = np.zeros((h, w), np.float32)
    for i in range(n):
        x, y = g.uniform(0, w), h * g.uniform(0, 1) ** .75
        if zone is not None and g.uniform() > zone(x / w, y / h):
            continue
        r = r0 + (r1 - r0) * g.uniform() ** 5
        k = int(r * 3 + 3)
        x0, x1, y0, y1 = int(max(0, x - k)), int(min(w, x + k)), int(max(0, y - k * etire)), int(min(h, y + k * etire))
        if x1 <= x0 or y1 <= y0:
            continue
        Y, X = np.mgrid[y0:y1, x0:x1]
        d = np.hypot(X - x - (Y - y) * .25, (Y - y) / etire)
        P[y0:y1, x0:x1] += np.exp(-(d / r) ** 2) * g.uniform(.35, 1) / max(1, r * .55)
    return P


def decor(h, n, m, flouter=2.0):
    """Peint un fond (n x m) a partir de la photo du lieu et de sa profondeur."""
    t = TH[h] if isinstance(h, int) else h
    k = t.get("lieu", h)
    s, k = (-1 if k < 0 else 1), abs(k)
    A = taille(lis("fond%d" % k), n, m)[:, ::s, :3]
    Z = taille(lis("fond%d_z" % k)[..., :1], n, m)[:, ::s, 0]
    k += 40 * (s < 0)
    ciel = seuil(.93, .985, Z)
    O, B, L, Ac = rgb(t["o"]), rgb(t["b"]), rgb(t["l"]), rgb(t["a"])
    y, x = np.mgrid[0:n, 0:m].astype(np.float32)
    u, v = x / m, y / n
    cx, cy = t["astre"]
    asp = m / n
    d = np.hypot((u - cx) * asp, v - cy)
    # Ciel : nuees etirees, halo de l'astre
    N1, N2 = bruit(n, m, n * .5, 11 + k, 1.9, etire=2.6), bruit(n, m, n * .16, 21 + k, 1.7, etire=2.2)
    nu = np.clip(.5 + .30 * N1 + .14 * N2, 0, 1)
    hor = np.clip(1 - np.abs(v - .62) / .62, 0, 1) ** 1.6
    S = O + (B - O) * np.clip(.15 + .55 * hor + .55 * (nu - .35), 0, 1.2)[..., None]
    halo = np.exp(-(d / .42) ** 1.3)
    S = S + L * (halo * (.55 + .55 * nu))[..., None] * .75
    bord = np.clip(np.gradient(flou(nu, 3), axis=0) * -55, 0, 1) * np.exp(-(d / .8) ** 1.5)
    S = S + L * bord[..., None] * .22
    lune = seuil(.105 * t.get("lune", 1), .098 * t.get("lune", 1), d)
    cr = np.clip(.88 + .10 * bruit(n, m, n * .05, 31 + k), .6, 1)
    S = S * (1 - lune[..., None] * .9) + (L * .55 + .45) * (lune * cr)[..., None] * .95
    # Sol et objets : contraste adouci, teinte du lieu, brume selon la profondeur
    A = flou(A, flouter * 1.9 * n / 1080)
    lum = A.mean(-1, keepdims=True)
    feu = np.clip((A.max(-1, keepdims=True) - A.min(-1, keepdims=True)) / np.maximum(A.max(-1, keepdims=True), .05) * 2.2 - .5, 0, 1)
    A = A / (1 + 1.5 * np.clip(lum - .18, 0, 1) * (1 - feu))               # les pierres claires restent derriere le champion
    lum = A.mean(-1, keepdims=True)
    G = np.clip(A * .60 + lum * .40, 0, 1)
    G = O * 1.1 + G ** 1.12 * (.30 + .95 * (B * .75 + L * .45))
    G += A * np.clip(lum - .32, 0, 1) * 1.6 * feu                           # les feux gardent leur couleur
    br = np.clip(seuil(.34, .86, Z) * .85 + .10 * N1 + .10 * N2 + .42 * seuil(.45, .9, v) * seuil(.3, .6, Z), 0, .94)
    br = br * t.get("voile", 1)
    G = G * (1 - t.get("franc", 0)) + np.clip(A * 1.05, 0, 1) * (.72 + .5 * B) * t.get("franc", 0)      # affiches : les vraies couleurs du lieu
    F = B * .95 + L * (halo * .55)[..., None]
    G = G * (1 - br[..., None]) + F * br[..., None]
    C = G * (1 - ciel[..., None]) + S * ciel[..., None]
    ray = rayons(np.clip(halo * 1.2, 0, 1) * (ciel * .85 + .15) * (.4 + .6 * nu), cx * m, cy * n)
    C = ecran(C, L * (ray * .42)[..., None])
    C = pinceau(np.clip(C, 0, 1), max(2, int(round(2.6 * n / 1080))), .8)
    return np.clip(lisse(C, max(2, int(5 * n / 1080)), .0035), 0, 1), dict(O=O, B=B, L=L, A=Ac, u=u, v=v, d=d, N1=N1, N2=N2, Z=Z, asp=asp)


def decoupe(nom, hpx, coupe=None):
    """Champion detoure a la bonne hauteur, bords lisses."""
    A = premul(lis(nom))
    ys, xs = np.nonzero(A[..., 3] > .5)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    A = A[y0:y1, x0:x1]
    A = np.pad(A, ((6, 0), (6, 6), (0, 0)))
    s = hpx / A.shape[0]
    B = taille(A, hpx, max(2, int(A.shape[1] * s)))
    a = flou(B[..., 3], .7)
    k = np.clip((a - .28) / .60, 0, 1)                                # rogne le liseré noir
    c = np.clip(B[..., :3] / np.maximum(B[..., 3:], 1e-3), 0, 1)
    c = lisse(lisse(c, 2, .0045), 2, .0012)                           # la matiere devient des touches fondues
    return c, k


def etalonne(c, e, haut):
    """Lumiere de la photo ramenee a une peinture : ombres teintees, hautes lumieres douces."""
    c = np.clip(c, 0, 1)
    l = c.mean(-1, keepdims=True)
    c = l + (c - l) * 1.16
    c = np.clip(c, 0, 1) ** 1.05
    c = c / (1 + .34 * c) * 1.20
    c = c + e["B"] * .20 * (1 - l) ** 2                               # le ciel eclaire les ombres
    y = np.linspace(0, 1, c.shape[0])[:, None, None]
    c = c * (1.06 - .60 * seuil(haut, 1.15, y)) + e["O"] * .5 * seuil(haut, 1.1, y)
    return np.clip(c, 0, 1)


def place(C, c, a, x, y, e, lueur=.9):
    """Pose le champion avec halo de contre-jour, liseré de lumiere et ombre de contact."""
    n, m = C.shape[:2]
    K, M = np.zeros_like(C), np.zeros((n, m), np.float32)
    h, w = a.shape
    y0, x0 = max(0, y), max(0, x)
    y1, x1 = min(n, y + h), min(m, x + w)
    K[y0:y1, x0:x1] = c[y0 - y:y1 - y, x0 - x:x1 - x]
    M[y0:y1, x0:x1] = a[y0 - y:y1 - y, x0 - x:x1 - x]
    g = n / 1080
    ha = flou(M, 46 * g) * .75 + flou(M, 16 * g) * .45
    C = C * (1 - .42 * flou(M, 60 * g)[..., None])                    # le fond se calme derriere
    C = ecran(C, (e["A"] * .55 + e["L"] * .35) * (np.clip(ha, 0, 1) * lueur * (1 - M))[..., None] * .75)
    gy, gx = np.gradient(flou(M, 3.2 * g))
    ri = np.clip((gx * .75 * np.sign(.5) - gy * .35) * -7 * g, 0, 1) * M + np.clip(gx * 6 * g, 0, 1) * M * .55
    K = ecran(K, (e["A"] * .5 + e["L"] * .5) * np.clip(ri, 0, 1)[..., None] * .60)
    return C * (1 - M[..., None]) + K * M[..., None], M


def magie(C, e, cx, cy, R, seed, force=1.0, n_arcs=5):
    """Volutes d'energie qui tournent autour du champion."""
    n, m = C.shape[:2]
    y, x = np.mgrid[0:n, 0:m].astype(np.float32)
    g = np.random.default_rng(seed)
    T = np.zeros((n, m), np.float32)
    w = bruit(n, m, n * .25, seed + 3, 2.0)
    for i in range(n_arcs):
        a = g.uniform(-.35, .35)
        U, V = (x - cx) * math.cos(a) + (y - cy) * math.sin(a), -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
        r = np.hypot(U, V * g.uniform(1.8, 3.4)) / (R * g.uniform(.7, 1.35)) + .035 * w
        an = np.arctan2(V, U)
        p = np.clip(np.cos(an - g.uniform(0, 6.28)) * .5 + .5, 0, 1) ** 2.6
        T += p * (np.exp(-((r - 1) / .012) ** 2) + .34 * np.exp(-((r - 1) / .060) ** 2))
    return ecran(C, (e["A"] * .7 + e["L"] * .3) * (np.clip(T, 0, 1.2) * force)[..., None])


def finir(C, e, seed, braises=150, vign=.75, col=None):
    n, m = C.shape[:2]
    g = n / 1080
    P = poussiere(n, m, braises, seed, 1.1 * g, 7 * g, 1.4)
    br = rgb(col) if isinstance(col, str) else e["L"]
    C = ecran(C, br * np.clip(P + flou(P, 5 * g) * 1.6, 0, 1)[..., None])
    fu = np.clip(.42 * seuil(.62, 1.05, e["v"]) * (1.0 + .55 * e["N1"] + .3 * e["N2"]), 0, .8)      # brume au ras du sol
    C = C * (1 - fu[..., None]) + (e["O"] * .6 + e["B"] * .4) * fu[..., None]
    C = lisse(C, 2, .0010)
    C = C + (C - flou(C, 1.3)) * .55
    V = np.clip(np.abs(e["u"] - .5) * 2, 0, 1) ** 2.6 * .55 + np.clip(np.abs(e["v"] - .48) * 2, 0, 1) ** 2.8 * .55
    C = C * (1 - vign * V)[..., None] + e["O"] * (vign * V * .35)[..., None]
    C = np.clip(C, 0, 1)
    C = C + (C - .42) * .16 * (1 - np.abs(2 * C - 1))                 # contraste final
    C += .008 * bruit(n, m, 2, seed + 9, .5)[..., None]
    return np.clip(C, 0, 1)


def fond(h):
    """Grande peinture du champion, 1920 x 1080 : lui a droite du centre, la gauche libre pour les textes."""
    n, m = 1080, 1920
    C, e = decor(h, n, m, 2.6)
    if h < 6:
        H, cx, y = [(1240, .655, 60), (1350, .635, 50), (980, .672, 80), (1190, .655, 45), (1300, .645, 30), (1290, .625, 45)][h]
    else:                                                             # en pied : coupe a mi-cuisse
        q, dx, dy = AF.get(h, (1, 0, 0))
        H, cx, y = int(1560 * q), .650 + dx, 46 + dy
    c, a = decoupe("carte%d" % h, H)
    c = etalonne(expose(c, a, h, .6), e, .52)
    X = int(cx * m - (a.shape[1] / 2 if h < 6 else axe(a)))
    if h > 5:
        H = 1240                                                       # la magie tourne autour du buste
    C = magie(C, e, cx * m, y + H * .40, 520, 60 + h, .55, 4)
    C, M = place(C, c, a, X, y, e)
    C = magie(C, e, cx * m, y + H * .56, 560, 70 + h, .40, 3)
    put("T_UI_F%d" % h, finir(C, e, 80 + h, 190, .85, TH[h]["braise"]), np.ones((n, m)))
    log("fond", h)


def expose(c, a, h, haut=1.0):
    """Champions 6 a 29 : meme clarte pour tous, qu'ils soient vetus de noir ou de blanc ; un visage pale garde son modele."""
    if h < 6:
        return c
    k = int(a.shape[0] * haut)
    l = c[:k].mean(-1)[a[:k] > .6]
    g = float(np.clip(.80 / max(.05, np.percentile(l, 96)), .75, 1.9))
    c = c * g
    return np.clip(np.where(c > .72, .72 + .28 * np.tanh((c - .72) / .28), c), 0, 1)


def axe(a):
    """Milieu du corps, sans compter l'arme tendue ni la cape : la bande des hanches aux epaules, ponderee par la hauteur de matiere."""
    b = a[int(a.shape[0] * .18):int(a.shape[0] * .55)].sum(0) ** 3
    return (b * np.arange(len(b))).sum() / max(1e-6, b.sum())


def carte(h):
    """Carte de champion, 432 x 704 : buste cadre serre."""
    n, m = 1056, 648
    t = dict(TH[h], lieu=h, astre=(.62, .22))
    C, e = decor(h, n, 1877, 5)
    D = 1877
    k = int((TH[h]["astre"][0] - .5) * D + D / 2 - m / 2)
    k = max(0, min(D - m, k))
    C = C[:, k:k + m]
    y, x = np.mgrid[0:n, 0:m].astype(np.float32)
    e = dict(e, u=x / m, v=y / n, N1=e["N1"][:, k:k + m], N2=e["N2"][:, k:k + m])
    if h < 6:
        H, dx, y0 = [(1330, -.06, 50), (1520, .0, 45), (1480, .0, 45), (1450, .0, 50), (1460, .0, 25), (1620, .0, 40)][h]
    else:
        q, dx, dy = AK.get(h, (1, 0, 0))
        H, y0 = int(1880 * q), 50 + dy
    c, a = decoupe("carte%d" % h, H)
    c = etalonne(expose(c, a, h, .5), e, .62)
    # centre sur la tete : la partie haute du corps
    w = a[int(H * .10):int(H * .34)].sum(0)
    c0 = int((w * np.arange(len(w))).sum() / max(1, w.sum())) if h < 6 else int(axe(a))
    C = magie(C, e, m / 2, n * .48, 330, 90 + h, .5, 3)
    C, M = place(C, c, a, int(m * (.5 + dx) - c0), y0, e, 1.0)
    C = finir(C, e, 100 + h, 60, .75, TH[h]["braise"])
    put("T_UI_K%d" % h, taille(C, 704, 432), np.ones((704, 432)))
    log("carte", h)


def portrait(un=None):
    """Portraits 256 x 256, visage bien lisible meme tout petit."""
    for h in range(len(TH)) if un is None else [un]:
        n = 768
        y, x = np.mgrid[0:n, 0:n].astype(np.float32)
        u, v = x / n, y / n
        t = TH[h]
        O, B, L, Ac = rgb(t["o"]), rgb(t["b"]), rgb(t["l"]), rgb(t["a"])
        N1, N2 = bruit(n, n, 380, 200 + h, 1.9), bruit(n, n, 120, 210 + h, 1.7)
        e = dict(O=O, B=B, L=L, A=Ac, u=u, v=v, N1=N1, N2=N2)
        d = np.hypot(u - .60, v - .38)
        C = O + (B - O) * np.clip(1.15 - d * 1.3 + .22 * N1 + .10 * N2, 0, 1.3)[..., None] + (Ac * .5 + L * .5) * (np.exp(-(d / .34) ** 1.6) * .75)[..., None]
        A = lis("buste%d" % h)
        P = premul(A)
        z, ox, oy = [(1.14, -.02, -.03), (1.50, -.12, -.20), (1.45, -.08, -.09), (1.40, -.01, .0), (1.35, -.07, -.05), (1.50, -.08, -.20)][h] if h < 6 else AP.get(h, (1.0, .0, .0))
        k = int(n * z)
        P = taille(P, k, k)
        a = np.clip((flou(P[..., 3], .7) - .28) / .6, 0, 1)
        c = etalonne(expose(np.clip(P[..., :3] / np.maximum(P[..., 3:], 1e-3), 0, 1), a, h), e, .72)
        c = np.clip(c * 1.10, 0, 1)
        C, M = place(np.clip(C, 0, 1), c, a, int((n - k) / 2 + ox * n), int((n - k) / 2 + oy * n + (z - 1) * n * .5), e, 1.0)
        C = finir(C, e, 220 + h, 16, .45, t["braise"])
        put("T_UI_P%d" % h, taille(C, 256, 256), np.ones((256, 256)))
    log("portraits", un)


def accueil():
    """Ecran d'accueil : l'araignee derriere, les champions devant, la gauche dans l'ombre pour le menu."""
    n, m = 1080, 1920
    t = dict(o="080B18", b="3A3468", l="B8A0FF", a="7A4CFF", astre=(.66, .27), braise="FFB060", lieu=6)
    C, e = decor(t, n, m, 1.2)
    # yeux et corps de l'araignee : plus presents que la brume
    A = taille(lis("fond6"), n, m)[..., :3]
    b = seuil(.60, .50, e["Z"]) * seuil(.25, .34, e["Z"])
    l = A.mean(-1, keepdims=True)
    S = np.clip(e["O"] * .9 + (A * .75 + l * .25) ** 1.15 * (.45 + .7 * (e["B"] * .6 + e["L"] * .5)), 0, 1)
    jaune = np.clip((A[..., 0] + A[..., 1]) / 2 - A[..., 2] - .18, 0, 1) * 3
    S = S + rgb("FFB028") * np.clip(jaune, 0, 1)[..., None] * .8
    z = 1.36                                                           # l'araignee est agrandie au-dessus de l'equipe
    yy, xx = np.mgrid[0:n, 0:m]
    sy, sx = np.clip((yy - 150) / z + 500, 0, n - 1).astype(int), np.clip((xx - 1060) / z + 1250, 0, m - 1).astype(int)
    b2, S2, j2 = b[sy, sx] * seuil(1.0, .70, yy / n), S[sy, sx], np.clip(jaune, 0, 1)[sy, sx] * b[sy, sx]
    C = C * (1 - b2[..., None] * .94) + S2 * b2[..., None] * .94
    C = ecran(C, rgb("FF9A20") * np.clip(flou(j2, 12) * 1.7, 0, 1)[..., None])
    fv = np.clip(.62 * seuil(.55, 1.0, e["v"]) + .10 * e["N1"], 0, .8)[..., None]
    C = C * (1 - fv) + (e["B"] * .75 + e["O"] * .4) * fv
    put("T_UI_Accueil", finir(C, e, 300, 120, .9, "C8B0FF"), np.ones((n, m)))
    # Equipe, sur une couche a part : elle glisse devant le decor
    K, F = np.zeros((n, m, 3), np.float32), np.zeros((n, m), np.float32)
    for h, H, cx, y in ((3, 800, 1340, 40), (4, 800, 1730, 50), (1, 840, 1010, 240), (5, 760, 1600, 470), (2, 720, 930, 500), (0, 860, 1370, 400)):
        th = TH[h]
        q = dict(e, A=rgb(th["a"]), L=rgb(th["l"]), B=rgb("3A3468"), O=rgb("080B18"))
        c, a = decoupe("carte%d" % h, H)
        c = etalonne(c, q, .40)
        L, G = K.copy(), F
        x = cx - a.shape[1] // 2
        L, M = place(L, c, a, x, y, q, .0)
        ombre = flou(M, 26) * .85                                      # chacun se detache de celui de derriere
        F = np.maximum(F * 1.0, M)
        K = L * M[..., None] + K * (1 - np.clip(ombre, 0, .8) * .85)[..., None] * (1 - M[..., None])
        lis_ = flou(M, 20) * (1 - M) * G
        K = ecran(K, q["A"] * (lis_ * .55)[..., None])
    K = K + (K - flou(K, 1.3)) * .5
    bas = seuil(1.02, .80, e["v"])
    K = K * (.35 + .65 * bas)[..., None] + rgb("080B18") * (.4 * (1 - bas))[..., None]
    P = poussiere(n, m, 130, 330, 1.2, 8, 1.5, lambda a, b: .25 + .75 * a)
    P = np.clip(P + flou(P, 5) * 1.6, 0, 1)
    al = np.clip(F + P * (1 - F), 0, 1)
    K = (K * F[..., None] * (1 - P[..., None]) + rgb("FFB860") * P[..., None]) / np.maximum(al, 1e-3)[..., None]
    put("T_UI_Equipe", np.clip(K, 0, 1), al)
    log("accueil")


def minicarte():
    """Mini-carte peinte depuis le relief reel de la carte : sols clairs, massifs sombres, aretes eclairees."""
    A, h = lis("carte")[..., :3], lis("relief")[..., 0]
    n, m = h.shape
    y, x = np.mgrid[0:n, 0:m].astype(np.float32)
    u, v = x / m, y / n
    # contour de l'arene, releve sur la vue du ciel
    Q = [(190, 108), (260, 108), (330, 122), (400, 150), (460, 178), (505, 187), (530, 180), (525, 150), (530, 110), (560, 80), (608, 68), (650, 80), (685, 110), (690, 150), (688, 180), (715, 187), (760, 178), (820, 150), (890, 122), (960, 108), (1030, 108), (1090, 140), (1150, 200), (1185, 265), (1197, 340), (1195, 430), (1180, 500), (1140, 570), (1080, 625), (1020, 655), (960, 664), (890, 665), (800, 652), (720, 632), (660, 620), (608, 617), (550, 620), (480, 632), (400, 652), (320, 665), (240, 663), (170, 640), (110, 590), (60, 520), (28, 440), (20, 360), (28, 280), (60, 210), (110, 150), (150, 122)]
    F = Forge(m, n, k=1, sup=1)
    ar = seuil(5, -5, flou(F.poly([(2 * a, 2 * b) for a, b in Q]), 6))
    sombre = flou((np.clip(A.mean(-1), 0, 1) < .17).astype(np.float32), 9)
    sol = (1 - seuil(.24, .44, sombre)) * ar                           # praticable
    N1, N2 = bruit(n, m, 260, 401, 1.9), bruit(n, m, 34, 402, 1.5)
    H = flou(h, 2.2)
    k = np.clip(flou(h, 7), 0, .5)
    P = [(0, "14201D"), (.07, "2A352B"), (.13, "3E4438"), (.20, "6A6656"), (.30, "726E60"), (.38, "7E7C74"), (.5, "908E86")]
    q = [a for a, _ in P]
    c = np.array([rgb(b) for _, b in P])
    S = np.stack([np.interp(k, q, c[:, i]) for i in range(3)], -1)
    S *= (1 + .07 * N1 + .05 * N2)[..., None]
    bois = (rgb("0C1A18") + (rgb("1F4238") - rgb("0C1A18")) * np.clip(.30 + 1.2 * (h - flou(h, 20)) + .2 * N2, 0, 1.2)[..., None])
    C = S * sol[..., None] + bois * (1 - sol)[..., None]
    gy, gx = np.gradient(H)
    C *= np.clip(1 + (gx + gy * 1.3) * 26 * (.35 + .65 * ar), .35, 1.75)[..., None]
    bord = np.clip(np.hypot(*np.gradient(flou(sol, 2.4))) * 9, 0, 1) * ar       # lisere clair autour des chemins
    C = C * (1 - .35 * flou(1 - sol, 5) * sol)[..., None]
    C = ecran(C, rgb("D9BE84") * (bord * .62)[..., None])
    C = C * (.30 + .70 * ar)[..., None]
    chaud = np.clip(A[..., 0] - A[..., 2] - .12, 0, 1)
    C = ecran(C, rgb("FF8A2A") * np.clip(flou(chaud, 7) * 1.0, 0, .7)[..., None])
    C = ecran(C, rgb("2F7FE0") * (.50 * np.exp(-((u - .10) / .16) ** 2 - ((v - .5) / .34) ** 2) * ar)[..., None])
    C = ecran(C, rgb("E03A28") * (.50 * np.exp(-((u - .90) / .16) ** 2 - ((v - .5) / .34) ** 2) * ar)[..., None])
    C = ecran(C, rgb("9A40FF") * (.70 * np.exp(-((u - .5) / .065) ** 2 - ((v - .16) / .095) ** 2))[..., None])
    C = pinceau(np.clip(C, 0, 1), 2, .9)
    r = np.maximum(np.abs(u - .5) * 2, np.abs(v - .5) * 2)
    C = C * (1 - .5 * seuil(.86, 1.02, r))[..., None]
    put("T_Minimap", np.clip(taille(np.clip(C, 0, 1), 860, 1360), 0, 1), np.ones((860, 1360)))
    log("minicarte")

def planches():
    """Tous les champions 6 a 29 sur une feuille : fonds, cartes, portraits."""
    B = np.tile(rgb("2C3546"), (6 * 190, 4 * 470, 1)).astype(np.float32)
    for i, h in enumerate(range(6, len(TH))):
        y, x = i // 4 * 190, i % 4 * 470
        for nm, w, hh, dx in (("T_UI_F%d" % h, 320, 180, 0), ("T_UI_K%d" % h, 80, 130, 324), ("T_UI_P%d" % h, 60, 60, 406)):
            if os.path.exists(os.path.join(OUT, nm + ".png")):
                B[y:y + hh, x + dx:x + dx + w] = taille(lis(nm, OUT), hh, w)[..., :3]
    save_png("tableaux2", np.concatenate([np.clip(B, 0, 1), np.ones(B.shape[:2] + (1,), np.float32)], 2)[::-1], False, PREVIEW)
    log("planches")


CT = [dict(o="080B18", b="3A3468", l="B8A0FF", a="7A4CFF", astre=(.74, .15), braise="FFB060", lieu=50), dict(o="06100E", b="2C5A58", l="FFE2B0", a="46F0B0", astre=(.26, .17), braise="B8FFD8", lieu=51),
      dict(o="070C18", b="33527E", l="DDEBFF", a="6FB8FF", astre=(.72, .13), braise="E8F4FF", lieu=52), dict(o="0D0816", b="4A3570", l="FFD9B0", a="8A5CFF", astre=(.30, .16), braise="C8A0FF", lieu=53),
      dict(o="100B12", b="5A3F5C", l="FFD7A0", a="FF9A4C", astre=(.70, .11), braise="FFD8A0", lieu=54)]


def lieu(k):
    """Affiche de la carte k dans le choix du mode, 800 x 1024 : le lieu en haut, le bas s'eteint sous le texte."""
    C, e = decor(dict(CT[k], voile=.42, franc=.72, lune=.62), 1024, 800, .35)
    C = np.clip(C * 1.14, 0, 1)
    C = finir(C, e, 400 + k, 70, .55, CT[k]["braise"])
    m = C.mean(-1, keepdims=True)
    C = np.clip(m + (C - m) * 1.55, 0, 1)                             # couleurs franches, ombres tenues
    C = np.clip((C * 1.32) ** 1.12, 0, None)
    put("T_UI_Carte%d" % k, np.where(C > .8, .8 + .2 * np.tanh((C - .8) / .2), C), np.ones((1024, 800)))
    log("affiche de carte", k)


def planche():
    P = []
    L = [("T_UI_F%d" % i, 640, 360) for i in range(6)] + [("T_UI_Accueil", 640, 360), ("T_UI_Equipe", 640, 360), ("T_Minimap", 569, 360)]
    B = np.tile(rgb("2C3546"), (360 * 3 + 440 + 256, 1920, 1)).astype(np.float32)
    for i, (nm, w, h) in enumerate(L):
        if os.path.exists(os.path.join(OUT, nm + ".png")):
            A = taille(premul(lis(nm, OUT)), h, w)
            y, x = i // 3 * 360, i % 3 * 640
            R = B[y:y + h, x:x + w]
            R[:] = R * (1 - A[..., 3:]) + A[..., :3]
    for i in range(6):
        for nm, w, h, x, y in (("T_UI_K%d" % i, 270, 440, i * 290, 1080), ("T_UI_P%d" % i, 256, 256, i * 290, 1520)):
            if os.path.exists(os.path.join(OUT, nm + ".png")):
                B[y:y + h, x:x + w] = taille(lis(nm, OUT), h, w)[..., :3]
    save_png("tableaux", np.concatenate([np.clip(B, 0, 1), np.ones(B.shape[:2] + (1,), np.float32)], 2)[::-1], False, PREVIEW)
    log("planche")


for w in JOBS:
    k = re.match(r"([a-z]+)(\d*)$", w)
    if k.group(1) in ("fond", "carte", "portrait", "accueil") and "ancien" not in JOBS:            # fonds, cartes, portraits et accueil viennent maintenant de Scripts/affiches.ps1 (imagegen) ; "ancien" force l'ancienne peinture
        log("saute", w, ": voir Scripts/affiches.ps1")
        continue
    if w == "ancien":
        continue
    globals()[k.group(1)](*([int(k.group(2))] if k.group(2) else []))
log("FINI")
