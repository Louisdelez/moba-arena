"""Interface de jeu, dans la disposition et les tailles de League of Legends : petite, sombre, filets fins.

Meme forge que cadres.py (metal eclaire, usure, gravure), avec tres peu d'ornements : l'interface passe apres le jeu.
Travaux : barre mini bandeau cible panneaux pieces vie annonce signes
Lancer : Art/pool.ps1 'hud:barre' 'hud:mini' ...
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
JOBS = sys.argv[sys.argv.index("--") + 1:]
sys.argv = ["blender", "--"]
import numpy as np                                                                     # noqa: E402
from cadres import ACIER, BRONZE, LIBRE, OR, Forge, bruit, flou, log, put, rgb        # noqa: E402

FIL = [(0, 0), (.5, 1.3), (1.1, 1.7), (1.8, 1.2), (2.3, .2), (3.0, -.3), (400, -.3)]   # filet de deux pixels, puis le fond
HAUT, BAS = "101B20", "05090D"                                                         # bleu petrole presque noir


def fond(f, d, haut=HAUT, bas=BAS, prof=2.3, y0=None, y1=None):
    """Plaque sombre a l'interieur d'un contour : degrade, grain de cuir, lisere interieur a peine visible."""
    i = d < -prof
    y0 = f.Y[i].min() if y0 is None else y0
    y1 = f.Y[i].max() if y1 is None else y1
    t = np.clip((f.Y - y0) / max(1., y1 - y0), 0, 1)[..., None]
    C = rgb(haut) * (1 - t) + rgb(bas) * t
    n = bruit(*d.shape, 5 * f.q, f.seed + 60, 1.2)
    g = bruit(*d.shape, 60 * f.q, f.seed + 61)
    C = C * (1 + .05 * n + .13 * g)[..., None]
    C += rgb("5B4A2A") * (.55 * np.exp(-((d + 5.0) / .42) ** 2))[..., None]              # second filet, sourd
    C *= (1 - .55 * np.exp((d + prof) / 1.6))[..., None]                                # ombre au pied du filet
    f.M[i] = LIBRE
    f.K[i] = np.clip(C, 0, 1)[i]
    f.H[i] = -.3


def panneau(f, d, m=BRONZE, **k):
    f.pose(d, FIL, m)
    fond(f, d, **k)
    return d


def equerre(f, x, y, a, b, L=15., m=OR):
    """Petite equerre d'or posee sur un coin coupe ; a, b : sens vers l'interieur."""
    P = [(x, y + b * (L + 3)), (x, y + b * 6), (x + a * 6, y), (x + a * (L + 3), y), (x + a * (L - 2), y + b * 3.2), (x + a * 7.4, y + b * 3.2), (x + a * 3.2, y + b * 7.4), (x + a * 3.2, y + b * (L - 2))]
    if a * b < 0:
        P = P[::-1]
    f.pose(f.poly(P), [(0, .8), (.5, 2.0), (1.2, 2.5), (3, 2.7)], m)


def noir(f, d, prof, col="070B0E"):
    """Fond uni, presque noir, dans une petite piece."""
    i = d < -prof
    f.M[i] = LIBRE
    f.K[i] = rgb(col)
    f.H[i] = -.6


def sort(f, nom, bords="", **k):
    """Enregistre ; bords : cotes ou l'ombre ne doit pas revenir par l'autre bout de l'image."""
    C, F = f.cuire(**k)
    n, m = F.shape
    y, x = np.meshgrid(np.arange(n) / f.k, np.arange(m) / f.k, indexing="ij")
    for b, v in (("h", y), ("b", n / f.k - y), ("g", x), ("d", m / f.k - x)):
        if b in bords:
            F = F * np.clip((v - 1) / 9, 0, 1)
    put(nom, C, F)


def loge(f, x, y, w, h=None, b=2., m=BRONZE, r=1.):
    """Trou borde d'un filet : icone, jauge."""
    h = w if h is None else h
    f.pose(f.boite(x - b - 1.4, y - b - 1.4, x + w + b + 1.4, y + h + b + 1.4, r + 1.6), [(0, -.3), (.8, -1.1), (3, -1.2)], ACIER)
    d = f.boite(x - b, y - b, x + w + b, y + h + b, r + .8)
    f.pose(d, [(0, -.2), (.5, 1.0), (1.1, 1.3), (1.6, .6), (b, -.6)], m)
    f.matiere(d, 1.75, 99, ACIER)
    f.perce(f.boite(x, y, x + w, y + h, r * .5))


def bague(f, cx, cy, R, r, m=OR, base=1.):
    """Anneau rond : filet dehors, gorge sombre dedans."""
    d = f.rond(cx, cy, R)
    f.pose(d, [(0, 0), (.6, 2.0), (1.6, 2.6), (2.7, 2.0), (3.4, .4), (4.2, .1), (400, .1)], m, base)
    f.matiere(d, 3.3, 999, ACIER)
    f.perce(f.rond(cx, cy, r))
    return d


# ------------------------------------------------------------------ Barre du bas : 900 x 150, collee au bord de l'ecran
def barre():
    f = Forge(900, 150, seed=101)
    # statistiques a gauche, sorts au milieu, objets a droite ; les trois tiennent ensemble derriere le portrait
    d = f.poly([(30, 38), (206, 38), (206, 170), (20, 170), (20, 48)])
    panneau(f, d, haut="0C1519", y0=38, y1=150)
    equerre(f, 20, 38, 1, 1, 13)
    d = f.poly([(252, 40), (264, 26), (680, 26), (690, 36), (690, 170), (252, 170)])
    panneau(f, d, m=OR, y0=26, y1=150)
    d = f.poly([(694, 26), (866, 26), (878, 38), (878, 170), (694, 170)])
    panneau(f, d, haut="0D171B", y0=26, y1=150)
    equerre(f, 878, 26, -1, 1, 14)
    loge(f, 294, 54, 36)                                                # capacite passive
    for i in range(4):
        loge(f, 340 + i * 58, 40, 52, b=2.2, m=OR)
        n = 3 if i == 3 else 5                                          # crans de rang
        for j in range(n):
            x = 366 + i * 58 + (j - (n - 1) / 2) * 9.5
            f.pose(f.boite(x - 3.2, 96.2, x + 3.2, 99.6, .8), [(0, -.3), (.6, -1.1), (2, -1.2)], ACIER)
    for i in range(2):
        loge(f, 582 + i * 46, 46, 40)
    loge(f, 284, 105, 392, 16, b=1.8)
    loge(f, 284, 125, 392, 13, b=1.8)
    for i in range(6):
        loge(f, 706 + i % 3 * 42, 37 + i // 3 * 42, 38, b=1.8)
    for j in range(2):
        loge(f, 836, 37 + j * 42, 32, 38 if j == 0 else 38, b=1.8)
    d = f.boite(704, 121.5, 870, 145, 3)                                # or
    f.pose(d, [(0, -.3), (.5, .7), (1.1, .9), (1.7, .1), (2.4, -1), (90, -1)], BRONZE)
    noir(f, d, 1.8)
    # Portrait
    cx, cy = 230, 90
    f.pose(f.rond(cx, cy, 61), [(0, 0), (1, -.4), (60, -.6)], ACIER, 1)
    bague(f, cx, cy, 58.5, 53)
    r = np.hypot(f.X - cx, f.Y - cy)
    e = np.abs(r - 45.4) - 1.25                                         # filet entre l'experience et le portrait
    f.T *= np.clip(.5 + e * f.q, 0, 1)
    f.pose(e, [(0, 0), (.6, 1.2), (1.25, 1.5)], BRONZE, 1)
    for a in (-1, 1):                                                   # deux griffes tiennent l'anneau, dans l'esprit des tours
        x, y = cx + 58 * math.cos(math.radians(-90 + 40 * a)), cy + 58 * math.sin(math.radians(-90 + 40 * a))
        f.crosse(x, y, -90 + 8 * a, 20, 2.4, .7, a, 1.6, serre=.42, feuilles=0, tors=.2)
    f.pierre(cx, cy - 57.5, 4.6, 6.4, "39B8FF", base=3.5, serti=1.5, lueur=.35)
    d = f.rond(cx + 20, cy + 44, 13)                                    # niveau
    f.T *= np.clip(.5 + d * f.q, 0, 1)
    f.pose(d, [(0, 0), (.6, 2.0), (1.4, 2.5), (2.3, 1.8), (2.9, .2), (30, .2)], OR, 3)
    noir(f, d, 2.7)
    sort(f, "T_UI_Barre", "hgd", ombre=.55, sig=4, dy=0, use=.7)
    log("barre")


def mini():
    """Mini-carte : trou de 312 x 176, 12 de marge a gauche et en haut, 6 a droite et en bas."""
    W, H = 312, 176
    f = Forge(W + 18, H + 18, seed=102)
    d = f.boite(3, 3, W + 21, H + 21, coupe=12)
    panneau(f, d, m=OR)
    d = f.boite(10, 10, W + 14, H + 14, 1.5)
    f.pose(d, [(0, -.3), (.6, .8), (1.2, 1.0), (1.7, .3), (2, -.7), (400, -.7)], BRONZE)
    f.matiere(d, 1.8, 999, ACIER)
    f.perce(f.boite(12, 12, W + 12, H + 12, .8))
    equerre(f, 3, 3, 1, 1, 24)
    f.pierre(10, 10, 5, 5, "39B8FF", base=4, serti=1.5, lueur=.4)
    f.sort("T_UI_Mini", ombre=.6, sig=4, use=.7)
    log("mini")


def bandeau():
    """Petite ligne de score, en haut a droite : 400 x 36."""
    f = Forge(400, 36, seed=103)
    d = f.poly([(16, -20), (420, -20), (420, 32), (28, 32), (16, 20)])
    panneau(f, d, haut="0E181D", bas="070C11", y0=0, y1=32)
    sort(f, "T_UI_Bandeau", "g", ombre=.5, sig=3, use=.7)
    log("bandeau")


def cible():
    """Cible choisie, en haut a gauche : 330 x 112."""
    f = Forge(330, 112, seed=104)
    d = f.poly([(-20, -20), (318, -20), (318, 88), (302, 104), (-20, 104)])
    panneau(f, d, haut="0D171B", y0=0, y1=104)
    cx, cy = 172, 42
    f.pose(f.rond(cx, cy, 33), [(0, 0), (1, -.4), (60, -.6)], ACIER, .5)
    bague(f, cx, cy, 31, 27, BRONZE)
    loge(f, 212, 22, 96, 13, b=1.6)
    loge(f, 212, 41, 96, 9, b=1.6)
    for i in range(6):
        loge(f, 148 + i * 27, 76, 22, b=1.4)
    f.pose(np.maximum(np.abs(f.X - 134) - .8, np.abs(f.Y - 50) - 42), [(0, 0), (.5, .7)], BRONZE)
    sort(f, "T_UI_Cible", "d", ombre=.55, sig=4, use=.7)
    log("cible")


def panneaux():
    """Panneaux en neuf morceaux (coin 32 sur 96) : bulle, ligne, grande fenetre."""
    for nom, m, h, b, co in (("T_UI_Pan", BRONZE, "0F1A1F", "060A0F", 0), ("T_UI_PanO", OR, "111E24", "070C11", 1), ("T_UI_PanL", None, "131E24", "0C1418", 0)):
        f = Forge(96, 96, seed=105)
        d = f.boite(5, 5, 91, 91, coupe=8 if co else 5)
        if m:
            panneau(f, d, m=m, haut=h, bas=b)
            if co:
                for a, c in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                    equerre(f, 5 if a > 0 else 91, 5 if c > 0 else 91, a, c, 16)
        else:                                                           # ligne : pas de metal, un simple lisere
            f.pose(d, [(0, 0), (90, 0)], ACIER)
            fond(f, d, h, b, prof=.8)
            f.K[(d < 0) & (d > -1.2)] = rgb("2C3336")
            f.M[d < 0] = LIBRE
        C, F = f.cuire(ombre=.0 if not m else .5, sig=3, use=.6)
        put(nom, C, F * (1 if m else .92))
    log("panneaux")


def pieces():
    """Cadres d'icones, bague de portrait, niveau, bouton de rang, point d'ultime."""
    for nom, m, b in (("T_UI_Loge", BRONZE, 2.), ("T_UI_LogeO", OR, 2.6)):           # icone de 64 au centre de 80
        f = Forge(80, 80, k=3, seed=106)
        loge(f, 8, 8, 64, b=b, m=m)
        if m == OR:
            f.E += rgb("FFC45A") * (.55 * np.exp(-np.maximum(f.boite(5.4, 5.4, 74.6, 74.6, 2), 0) / 2.2) * (f.boite(5.4, 5.4, 74.6, 74.6, 2) > 0))[..., None]
        f.sort(nom, ombre=.45, sig=2, dy=1)
    f = Forge(80, 80, k=3, seed=107)                                    # logement vide
    d = f.boite(6, 6, 74, 74, 1.6)
    f.pose(d, [(0, -.2), (.5, .9), (1.1, 1.1), (1.7, .3), (2.3, -1), (90, -1.2)], BRONZE)
    noir(f, d, 1.8)
    f.sort("T_UI_LogeV", ombre=.35, sig=2, dy=1)
    for nom, m in (("T_UI_Bague", BRONZE), ("T_UI_BagueO", OR)):                      # portrait de rayon 40 au centre de 96
        f = Forge(96, 96, k=3, seed=108)
        bague(f, 48, 48, 45, 40, m)
        f.sort(nom, ombre=.5, sig=2.4, dy=1)
    f = Forge(40, 40, k=3, seed=109)
    d = f.rond(20, 20, 16)
    f.pose(d, [(0, 0), (.6, 1.8), (1.4, 2.2), (2.2, 1.6), (2.8, .1), (30, .1)], BRONZE)
    noir(f, d, 2.6)
    f.sort("T_UI_Niv", ombre=.5, sig=1.6, dy=1)
    f = Forge(44, 44, k=3, seed=110)                                    # bouton de rang : or plein, croix gravee
    d = f.boite(6, 6, 38, 38, coupe=5)
    f.pose(d, [(0, 0), (.6, 1.8), (1.5, 2.4), (2.4, 1.7), (3.0, .4), (30, .4)], OR)
    f.email(d + 3.2, "F0BE55", "8A5212", .4)
    x = np.minimum(f.boite(20, 12, 24, 32, .8), f.boite(12, 20, 32, 24, .8))
    f.pose(x, [(0, .5), (.7, 1.6), (2, 1.9)], LIBRE)
    f.K[x < 0] = rgb("FFF6DA")
    f.E += rgb("FFB648") * (.5 * np.exp(-np.maximum(d, 0) / 2.2) * (d > 0))[..., None]
    f.sort("T_UI_Plus", ombre=.5, sig=1.8, dy=1)
    log("pieces")


def vie():
    """Barre de vie d'un champion : 136 x 28, niveau a gauche ; vie en (26, 5) 104 x 11, mana en (26, 18) 104 x 4."""
    f = Forge(136, 28, k=4, seed=111)
    d = f.boite(23, 2.2, 133, 24.8, .8)
    f.pose(d, [(0, 0), (.5, .7), (1.0, .8), (1.6, .3), (2, .1), (30, .1)], LIBRE)
    f.K[d < 0] = rgb("33332F")
    f.K[d < -1.2] = rgb("0A0C0E")
    e = f.boite(3, 2.2, 25, 24.8, .8)
    f.pose(e, [(0, 0), (.5, 1.2), (1.1, 1.5), (1.7, .9), (2.1, .1), (30, .1)], BRONZE, .3)
    noir(f, e, 1.9)
    f.perce(f.boite(26, 5, 130, 16, .3))
    f.perce(f.boite(26, 18, 130, 22, .3))
    f.sort("T_UI_VieC", ombre=.55, dy=.8, sig=1.2, creux=.45)
    log("vie")


def annonce():
    """Annonce : une bande sombre qui s'efface aux deux bouts, entre deux cheveux d'or. 760 x 72."""
    f = Forge(760, 72, seed=112)
    for a in (1, -1):
        for b in (-1, 1):
            f.branche(np.array([[380 + a * 11, 36 + b * 25], [380 + a * 330, 36 + b * 25]]), 1.0, .1, haut=.9)
    for b in (-1, 1):
        f.pierre(380, 36 + b * 25, 5, 4, "39B8FF" if b < 0 else "C58A33", base=2, serti=1.2, lueur=.25)
    C, F = f.cuire(ombre=.3, sig=2)
    n, m = F.shape
    X, Y = np.meshgrid(np.linspace(-1, 1, m), np.arange(n) / f.k)
    K = np.clip(1.35 * (1 - np.abs(X) ** 1.7), 0, 1) * .80 * np.clip(25.5 - np.abs(Y - 36), 0, 1)
    P = C * F[..., None] + rgb("050A0E") * (K * (1 - F))[..., None]
    A = F + K * (1 - F)
    put("T_UI_Annonce", P / np.maximum(A, 1e-4)[..., None], A)
    log("annonce")


# ------------------------------------------------------------------ Petits signes : statistiques, rappel, horloge
def signes():
    n = 128
    V, U = np.meshgrid((np.arange(n) + .5) / n * 2 - 1, (np.arange(n) + .5) / n * 2 - 1, indexing="ij")
    c45 = math.sqrt(.5)

    def tour(a):
        a = math.radians(a)
        return U * math.cos(a) + V * math.sin(a), -U * math.sin(a) + V * math.cos(a)

    def bx(A, B, a, b, w, h, r=.03):
        X, Y = np.abs(A - a) - w + r, np.abs(B - b) - h + r
        return np.hypot(np.maximum(X, 0), np.maximum(Y, 0)) + np.minimum(np.maximum(X, Y), 0) - r

    def pg(P, A=None, B=None):
        A, B = U if A is None else A, V if B is None else B
        d, s = np.full(A.shape, 9.), np.ones(A.shape)
        j = len(P) - 1
        for i in range(len(P)):
            (ax, ay), (bx_, by) = P[i], P[j]
            ex, ey, wx, wy = bx_ - ax, by - ay, A - ax, B - ay
            t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
            d = np.minimum(d, np.hypot(wx - ex * t, wy - ey * t))
            a, b, c = B >= ay, B < by, ex * wy > ey * wx
            s = np.where((a & b & c) | ~(a | b | c), -s, s)
            j = i
        return d * s
    A, B = tour(-45)                                                    # A : vers le haut a droite
    lame = lambda A, B: np.minimum.reduce([pg([(-.30, -.13), (.72, -.13), (.98, 0), (.72, .13), (-.30, .13)], A, B), bx(A, B, -.38, 0, .07, .36), bx(A, B, -.64, 0, .22, .07), np.hypot(A + .90, B) - .11])
    R = np.hypot(U, V)
    ecu = pg([(-.70, -.66), (-.30, -.70), (0, -.88), (.30, -.70), (.70, -.66), (.66, .10), (.40, .56), (0, .92), (-.40, .56), (-.66, .10)])
    etoile = (np.abs(U) ** .62 + np.abs(V) ** .62) ** (1 / .62) - .92
    goutte = np.minimum(np.hypot(U, V - .28) - .56, pg([(0, -.94), (.44, -.02), (.53, .22), (-.53, .22), (-.44, -.02)]))
    A2, B2 = tour(-45)
    D = {
        "sAD": lame(A, B),
        "sAP": np.minimum(etoile * .55, np.abs(R - .74) - .07) if False else np.minimum(etoile * .55, np.hypot(np.abs(U) - .62, np.abs(V) - .62) - .11),
        "sAR": np.maximum(ecu, -bx(U, V, 0, .02, .045, .62)),
        "sMR": np.maximum(ecu, -((np.abs(U) * 1.35 + np.abs(V) - .44) * .7)),
        "sAS": np.minimum.reduce([lame(A * 1.12 - .06, B * 1.12 - .30) / 1.12, bx(A, B, -.05, .40, .50, .055), bx(A, B, -.30, .66, .30, .055)]),
        "sCD": np.minimum.reduce([np.abs(R - .74) - .12, bx(U, V, 0, -.22, .075, .30), bx(U, V, .17, .02, .23, .075)]),
        "sLS": np.maximum(goutte, -(np.maximum(np.hypot(U + .10, V - .30) - .36, .30 - np.hypot(U - .02, V - .24)))),
        "sMS": np.minimum(pg([(-.44, -.86), (.12, -.86), (.10, -.20), (.30, .06), (.80, .24), (.88, .52), (-.50, .52)]), bx(U, V, .18, .72, .70, .11)),
        "sCR": np.minimum.reduce([np.maximum(np.abs(R - .56) - .085, -np.minimum(np.abs(U), np.abs(V)) + .13), bx(U, V, 0, -.72, .07, .24), bx(U, V, 0, .72, .07, .24), bx(U, V, -.72, 0, .24, .07), bx(U, V, .72, 0, .24, .07), R - .17]),
        "sLT": np.minimum.reduce([pg([(-.20, -.30), (.30, -.24), (.98, 0), (.30, .24), (-.20, .30), (-.02, 0)], A, B), bx(A, B, -.50, 0, .36, .065), bx(A, B, -.80, .19, .16, .055), bx(A, B, -.80, -.19, .16, .055)]),
        "sPM": np.minimum.reduce([np.maximum(np.maximum(ecu, -(np.abs(A + .02 * np.sin(B * 14)) - .10)), -9), np.hypot(U - .62, V + .66) - .13, np.hypot(U + .60, V - .72) - .10]),
        "sSO": np.maximum(np.minimum.reduce([np.hypot(U + .37, V + .26) - .42, np.hypot(U - .37, V + .26) - .42, pg([(-.74, -.06), (.74, -.06), (0, .84)])]), -np.minimum(bx(U, V, 0, .02, .085, .30), bx(U, V, 0, .02, .30, .085))),
        "GHome": np.maximum(np.minimum(pg([(0, -.90), (.92, -.06), (.66, -.06), (.66, .80), (-.66, .80), (-.66, -.06), (-.92, -.06)]), 9), -np.minimum(bx(U, V, 0, .52, .20, .34), np.hypot(U, V - .20) - .20)),
        "GClock": np.minimum.reduce([np.abs(R - .74) - .12, bx(U, V, 0, -.22, .075, .30), bx(U, V, .17, .02, .23, .075)]),
    }
    for k, d in D.items():
        a = np.clip(.5 - d * n / 2, 0, 1).astype(np.float32)
        h = flou(a, 2.0) * 5 + flou(a, 5) * 4
        gy, gx = np.gradient(h)
        L = np.clip(.80 - gy * .55 - gx * .26, .36, 1.0) * (1.06 - .20 * np.linspace(0, 1, n))[:, None]
        o = np.clip(flou(np.roll(a, 3, 0), 3) * 1.1, 0, 1) * .80
        F = a + o * (1 - a)
        put("T_UI_" + k, (L * a / np.maximum(F, 1e-4))[..., None] * np.ones(3), F)
    log("signes")


for w in JOBS:
    globals()[w]()
log("FINI")