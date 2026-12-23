"""Dessine l'interface : formes, logo, icones des sorts et des objets, curseurs. Tout sort de formules (champs de distance), rien n'est repris d'ailleurs.

Travaux : kit logo sorts0 sorts1 objets curseurs
"""
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "Scripts"))
from blib import OUT, PREVIEW, fbm, log, save_png, sstep          # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
sys.argv = [sys.argv[0], OUT]                                      # le module des icones lit son dossier de sortie ici
import make_textures_audio as MT                                   # noqa: E402


def srgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


REMPLACES = ("T_UI_A", "T_UI_I", "T_UI_S0", "T_UI_S1", "T_UI_B", "T_UI_Logo", "T_Minimap")      # desormais peints par icones.py, cadres.py et tableaux.py


def put(name, C, A, folder=None):
    """Couleur (H,W,3 ou 3 valeurs) et opacite (H,W), ligne 0 en haut, valeurs d'ecran."""
    if folder is None and name.startswith(REMPLACES):
        return print(name, ": ancienne image plate, ignoree")
    A = np.clip(A, 0, 1).astype(np.float32)
    C = np.broadcast_to(np.asarray(C, np.float32), A.shape + (3,))
    save_png(name, np.concatenate([np.clip(C, 0, 1), A[..., None]], 2)[::-1], False, folder)


def axes(n, m=None):
    m = m or n
    return np.meshgrid((np.arange(m) + .5) - m / 2, (np.arange(n) + .5) - n / 2)


def rrect(X, Y, hx, hy, r):
    qx, qy = np.abs(X) - hx + r, np.abs(Y) - hy + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


# ------------------------------------------------------------------ Formes de base (blanches, teintees par le jeu)
def kit():
    X, Y = axes(128)
    d = rrect(X, Y, 63, 63, 40)
    put("T_UI_Round", 1, .5 - d)                                              # rectangle arrondi, etire en 9 morceaux
    put("T_UI_Line", 1, np.minimum(.5 - d, d + 5.0))                          # son contour
    put("T_UI_Mask", 1, .5 - rrect(X, Y, 63.5, 63.5, 20))                     # gabarit des icones
    put("T_UI_MaskLine", 1, np.minimum(.5 - rrect(X, Y, 63.5, 63.5, 20), rrect(X, Y, 63.5, 63.5, 20) + 5))
    put("T_UI_Shadow", 1, np.clip(-rrect(X, Y, 62, 62, 60) / 60, 0, 1) ** 1.8)
    X, Y = axes(256)
    r = np.hypot(X, Y)
    put("T_UI_Disc", 1, 126.5 - r)
    put("T_UI_Ring", 1, np.minimum(126.5 - r, r - 113))                       # anneau de progression
    put("T_UI_RingThin", 1, np.minimum(126.5 - r, r - 119))
    put("T_UI_Glow", 1, np.clip(1 - r / 127, 0, 1) ** 2.2)
    x = np.linspace(-1, 1, 256)
    put("T_UI_Band", 1, np.tile((1 - np.abs(x) ** 2.0) ** 1.6, (8, 1)))       # bandeau qui s'efface aux deux bouts
    put("T_UI_FadeV", 1, np.tile((np.linspace(0, 1, 256) ** 1.7)[:, None], (1, 8)))      # transparent en haut, plein en bas
    put("T_UI_FadeH", 1, np.tile(((1 - np.linspace(0, 1, 256)) ** 1.6)[None], (8, 1)))   # plein a gauche
    put("T_UI_FadeS", 1, np.tile((1 - sstep(0, 1, np.linspace(0, 1, 256)))[None], (8, 1)))      # fondu sans arete visible
    X, Y = np.meshgrid(np.linspace(-1, 1, 256), np.linspace(-1, 1, 144))
    put("T_UI_Vignette", 1, np.clip((np.abs(X) ** 3.2 + np.abs(Y) ** 3.2), 0, 1) ** 1.5)
    # Piece d'or
    X, Y = axes(128)
    r = np.hypot(X, Y)
    lum = .62 + .30 * (-(X + Y) / 90) + .25 * (np.abs(r - 44) < 5) - .18 * (np.abs(r - 37) < 3)
    dia = np.abs(X) * 1.2 + np.abs(Y) - 22
    lum = np.where(dia < 0, lum + .30 - .16 * (X > 0), lum)
    put("T_UI_Coin", np.clip(srgb("F2B84B") * lum[..., None] * 1.25, 0, 1), 60 - r)
    # Petits pictogrammes blancs
    U, V = axes(128)
    U, V = U / 64, V / 64

    def sg(ax, ay, bx, by, w):
        dx, dy = bx - ax, by - ay
        t = np.clip(((U - ax) * dx + (V - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        return np.hypot(U - ax - t * dx, V - ay - t * dy) - w

    def g(name, d):
        put("T_UI_G" + name, 1, .5 - d * 64)
    sw = lambda s: np.minimum.reduce([sg(-.62 * s, -.68, .34 * s, .34, .085), sg(.12 * s, .52, .54 * s, .12, .07), sg(.38 * s, .36, .66 * s, .68, .09)])
    g("Swords", np.minimum(sw(1), sw(-1)))
    g("Minion", np.minimum(np.maximum(np.hypot(U, V + .30) - .34, V + .16), np.minimum(np.maximum(np.hypot(U, (V - .62) * .85) - .56, V - .56), np.minimum(sg(-.36, -.10, .36, -.10, .09), sg(0, -.1, 0, .1, .2)))))
    g("Lock", np.minimum(rrect(U, V - .28, .5, .4, .12), np.maximum(np.abs(np.hypot(U, V + .2) - .34) - .085, V + .12)))
    g("Plus", np.minimum(sg(-.5, 0, .5, 0, .13), sg(0, -.5, 0, .5, .13)))
    g("Close", np.minimum(sg(-.42, -.42, .42, .42, .10), sg(-.42, .42, .42, -.42, .10)))
    a = np.arctan2(V, U)
    q = np.hypot(U, V)
    g("Gear", np.maximum(q - (.60 + .16 * np.clip(np.cos(a * 8) * 3, -1, 1)), .27 - q) * .8)
    g("Tower", np.minimum.reduce([rrect(U, V - .15, .27, .55, .03), rrect(U, V + .45, .44, .17, .03), rrect(U, V - .68, .44, .12, .03)]))
    g("Skull", np.array([[MT.i_skull(u, v) for u, v in zip(p, w)] for p, w in zip(U, V)]))
    g("Check", np.minimum(sg(-.5, .05, -.14, .42, .12), sg(-.14, .42, .52, -.38, .12)))
    g("Undo", np.minimum(np.maximum(np.abs(q - .5) - .09, np.minimum(-U - .1, V + .02) * 1.0), poly_np(U, V, [(-.86, -.02), (-.14, -.02), (-.5, .46)])))
    log("formes")


def poly_np(U, V, pts):
    d, s = np.full(U.shape, 1e9), np.ones(U.shape)
    j = len(pts) - 1
    for i in range(len(pts)):
        (ax, ay), (bx, by) = pts[i], pts[j]
        ex, ey, wx, wy = bx - ax, by - ay, U - ax, V - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        c1, c2, c3 = V >= ay, V < by, ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | ~(c1 | c2 | c3), -s, s)
        j = i
    return s * np.sqrt(d)


# ------------------------------------------------------------------ Relief et lumiere sur un champ de distance
def relief(d, px, bevel, round_=1.0):
    """Hauteur bombee et eclairage venant du haut a gauche. d en unites, px = unites par pixel."""
    h = np.clip(-d / bevel, 0, 1)
    h = np.sqrt(np.clip(1 - (1 - h) ** 2, 0, 1)) * round_ + h * (1 - round_)
    gy, gx = np.gradient(h * bevel, px)
    n = np.stack([-gx, -gy, np.full(h.shape, .55)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    li = np.array([-.45, -.68, .58])
    li /= np.linalg.norm(li)
    dif = np.clip(n @ li, 0, 1)
    hv = li + np.array([0, 0, 1.0])
    hv /= np.linalg.norm(hv)
    return h, dif, np.clip(n @ hv, 0, 1) ** 28


def botte(x, y):
    """Botte haute : tige evasee, revers, semelle et bout arrondi."""
    P = lambda pts: MT.poly(x, y, pts)
    d = min(P([(-.40, -.62), (.16, -.62), (.12, -.05), (.24, .20), (.56, .32), (.74, .48), (.76, .60), (-.46, .60), (-.44, .30), (-.34, .05)]),
            P([(-.50, -.88), (.26, -.88), (.22, -.62), (-.46, -.62)]) - .02,
            P([(-.48, .68), (.80, .68), (.80, .80), (.02, .80), (-.02, .74), (-.18, .74), (-.18, .86), (-.48, .86)]))
    return max(d, -(MT.seg(x, y, -.34, .02, .14, .14, .025)))


def field(name, n=128):
    f = botte if name == "Boot" else MT.ICONS[name]
    a = (np.arange(n) + .5) / n * 2 - 1
    s = 1.24                                                                    # marge autour du motif
    return np.array([[f(x * s, y * s) for x in a] for y in a], np.float32) / s


def up2(A):
    """Agrandit deux fois, lisse."""
    n = A.shape[0]
    p = np.clip((np.arange(2 * n) + .5) / 2 - .5, 0, n - 1)
    i = np.minimum(p.astype(int), n - 2)
    f = (p - i)[:, None]
    B = A[i] * (1 - f) + A[i + 1] * f
    f = f.T
    return B[:, i] * (1 - f) + B[:, i + 1] * f


def icone(out, glyph, col, seed, objet=False, cache={}, teinte=.30):
    if glyph not in cache:
        cache[glyph] = up2(field(glyph))
    d, n = cache[glyph], 256
    u = (np.arange(n) + .5) / n * 2 - 1
    X, Y = np.meshgrid(u, u)
    col = np.clip(np.asarray(col, np.float32), 0, 1) ** (1 / 2.2)
    col = col / max(col.max(), .01)
    P = np.stack([X * 1.6 + seed * 7.1, Y * 1.6 + seed * 3.3, np.zeros_like(X)], -1).reshape(-1, 3)
    nz = fbm(P * 1.3, 5, seed).reshape(n, n)
    r = np.hypot(X, Y + .25)
    a = np.arctan2(Y - .1, X)
    if objet:                                                                   # objets : fond sobre, le metal ressort
        base = srgb("1A2130") * (1.25 - .55 * r)[..., None] + col * (.16 * np.clip(1 - r, 0, 1))[..., None]
        base *= (1 + .35 * nz)[..., None]
        body = .35 * col + .65 * (col * .55 + srgb("E8EDF5") * .45)
    else:                                                                       # sorts : energie de la couleur du champion
        rays = fbm(np.stack([np.cos(a) * 2.2, np.sin(a) * 2.2, r * .35 + seed], -1).reshape(-1, 3), 4, seed + 5, ridged=True).reshape(n, n)
        e = np.clip(1.12 - r * .85, 0, 1.2) * (.55 + .75 * nz + .55 * np.clip(rays - .45, 0, 1))
        dark = col * .10 + srgb("0B0E16") * .55
        base = dark + (col * .72 + .02) * np.clip(e, 0, 1.3)[..., None] ** 1.35
        body = teinte * col + (1 - teinte) * np.ones(3)
    glow = np.exp(-np.maximum(d, 0) * 7)[..., None]
    base = base + col * glow * (.20 if objet else .55)
    sh = np.exp(-np.maximum(np.roll(d, (9, 5), (0, 1)), 0) * 16)[..., None]    # ombre portee
    base = base * (1 - .72 * sh)
    h, dif, spec = relief(d, 2 / n, .15)
    lit = body * (.30 + .86 * dif)[..., None] * (1.06 - .22 * Y)[..., None] + spec[..., None] * .55
    lit = lit * (1 + .10 * nz)[..., None]
    k = np.clip(.5 - d * n / 2, 0, 1)[..., None]
    C = base * (1 - k) + lit * k
    e = rrect(X * 128, Y * 128, 127, 127, 40)                                   # bord : filet clair en haut, sombre en bas
    C = C * (1 - .55 * sstep(-34, 0, e))[..., None] + (.16 * np.clip(-Y, 0, 1) * np.clip(1 - np.abs(e + 5) / 4, 0, 1))[..., None]
    put(out, np.clip(C, 0, 1), .5 - e)


def heros():
    """Relit les sorts dans le code du jeu : une seule source de verite."""
    t = open(os.path.join(HERE, "..", "Source", "MobaArena", "MobaData.cpp"), encoding="utf-8-sig").read()
    H = []
    for b in re.split(r"FMobaHeroDef H;", t)[1:]:
        ac = [float(x) for x in re.search(r"H\.Accent = C\(([^)]*)\)", b).group(1).replace("f", "").split(",")]
        S = []
        for k in "QWER":
            ic = re.search(r"\b%s\.Icon = TEXT\(\"(\w+)\"\)" % k, b).group(1)
            c = re.search(r"\b%s\.Color = (H\.Accent|C\(([^)]*)\))" % k, b)
            S.append((ic, ac if c.group(2) is None else [float(x) for x in c.group(2).replace("f", "").split(",")]))
        H.append(S)
    O = [(m.group(1), [float(x) for x in m.group(2).replace("f", "").split(",")]) for m in re.finditer(r"Add\(TEXT\(\"[^\"]*\"\), TEXT\(\"[^\"]*\"\), TEXT\(\"(\w+)\"\), \d+, C\(([^)]*)\)", t)]
    return H, O


def sorts(part):
    H, _ = heros()
    for i in range(part * 3, part * 3 + 3):
        for k, (ic, c) in enumerate(H[i]):
            icone("T_UI_A%d%d" % (i, k), ic, c, i * 4 + k + 1)
    log("sorts", part)


def sorts0():
    sorts(0)


def sorts1():
    sorts(1)


def objets():
    for i, (ic, c) in enumerate(heros()[1]):
        icone("T_UI_I%d" % i, ic, c, 40 + i, True)
    for i, (ic, c) in enumerate((("Heart", (.25, 1, .4)), ("Dash", (1, .82, .25)))):
        icone("T_UI_S%d" % i, ic, c, 60 + i, teinte=.62)
    for i, (ic, c) in enumerate((("Flame", (1, .35, .1)), ("Star", (.25, .6, 1)), ("Skull", (.55, 1, .3)))):
        icone("T_UI_B%d" % i, ic, c, 70 + i)
    log("objets")


# ------------------------------------------------------------------ Logo : capitales gravees, dessinees trait par trait
def logo():
    S = 2
    W, H = 2048 * S // 2, 256 * S // 2
    N = 2                                                                       # calcul en double, reduit ensuite
    w, h = W * N, H * N
    x, y = np.meshgrid((np.arange(w) + .5) / h, (np.arange(h) + .5) / h)        # hauteur 1
    D = np.full(x.shape, 9., np.float32)
    top, bot = .20, .80
    thick, thin = .040, .017

    def stem(cx, a=top, b=bot, r=thick):
        """Fut vertical evase aux deux bouts."""
        nonlocal D
        t = np.clip((y - a) / (b - a), 0, 1) * 2 - 1
        rr = r * (.86 + .14 * np.abs(t) ** 2) + .034 * np.abs(t) ** 14
        D = np.minimum(D, np.maximum(np.abs(x - cx) - rr, np.maximum(a - y, y - b)))

    def diag(x0, y0, x1, y1, r0, r1=None):
        nonlocal D
        r1 = r1 or r0
        t = np.clip((y - y0) / (y1 - y0), 0, 1)
        c = x0 + (x1 - x0) * t
        k = abs(y1 - y0) / math.hypot(x1 - x0, y1 - y0)
        D = np.minimum(D, np.maximum((np.abs(x - c) * k - (r0 + (r1 - r0) * t)), np.maximum(min(y0, y1) - y, y - max(y0, y1))))

    def bar(cy, a, b, r=thin, tip=0):
        """Trait horizontal, empattement triangulaire au bout."""
        nonlocal D
        t = np.clip((x - a) / (b - a), 0, 1)
        rr = r + tip * t ** 7
        D = np.minimum(D, np.maximum(np.abs(y - cy) - rr, np.maximum(a - x, x - b)))

    def serif(cx, cy, hw=.075, r=.012):
        nonlocal D
        D = np.minimum(D, np.maximum(np.abs(y - cy) - r, np.abs(x - cx) - hw))

    def bol(cx, a, b, rx, sgn=1):
        """Panse : demi-ellipse pleine a gauche, creusee par une ellipse plus etroite."""
        nonlocal D
        cy, ry = (a + b) / 2, (b - a) / 2
        o = (np.hypot((x - cx) / rx, (y - cy) / ry) - 1) * min(rx, ry)
        i = (np.hypot((x - cx) / (rx - thick * 1.9), (y - cy) / (ry - thin * 2)) - 1) * min(rx, ry) * .8
        D = np.minimum(D, np.maximum(np.maximum(o, -i), cx - x))

    def M(c):
        stem(c + .08, r=.022)
        stem(c + .52, r=thick)
        diag(c + .07, top, c + .30, bot - .02, thick)
        diag(c + .53, top, c + .30, bot - .02, thin)
        for q in (c + .08, c + .52):
            serif(q, bot - .012)
        return .66

    def O(c):
        nonlocal D
        cx, cy, rx, ry = c + .32, .5, .30, .315
        a = -.22
        o = np.hypot((x - cx) / rx, (y - cy) / ry) - 1
        X, Y = x - cx, y - cy
        u, v = X * math.cos(a) - Y * math.sin(a), X * math.sin(a) + Y * math.cos(a)
        i = np.hypot(u / (rx - .070), v / (ry - .030)) - 1
        D = np.minimum(D, np.maximum(o * rx, -i * rx * .85))
        dia = np.abs(X) * 1.35 + np.abs(Y) - .075                              # losange au coeur : la marque du jeu
        D = np.minimum(D, dia * .7)
        return .66

    def B(c):
        stem(c + .09)
        bol(c + .10, top, .49, .20)
        bol(c + .10, .46, bot, .245)
        serif(c + .08, top + .012, .065)
        serif(c + .08, bot - .012, .065)
        return .41

    def A(c):
        diag(c + .29, top - .02, c + .06, bot, thin)
        diag(c + .27, top - .02, c + .52, bot, thick)
        bar(.61, c + .16, c + .44, .014)
        serif(c + .06, bot - .012, .06)
        serif(c + .52, bot - .012, .08)
        return .60

    def R(c):
        stem(c + .09)
        bol(c + .10, top, .52, .215)
        diag(c + .19, .50, c + .43, bot, thick * .95)
        serif(c + .08, top + .012, .065)
        serif(c + .08, bot - .012, .075)
        serif(c + .44, bot - .012, .065)
        return .52

    def E(c):
        stem(c + .09)
        bar(top + thin, c + .05, c + .36, thin, .045)
        bar(.49, c + .09, c + .31, thin * .9, .035)
        bar(bot - thin, c + .05, c + .39, thin, .050)
        return .45

    def Nn(c):
        stem(c + .08, r=.022)
        stem(c + .50, r=.022)
        diag(c + .06, top, c + .51, bot, thick)
        serif(c + .07, top + .012, .06)
        serif(c + .50, top + .012, .065)
        serif(c + .08, bot - .012, .065)
        return .60
    L = [M, O, B, A, None, A, R, E, Nn, A]
    c = .06
    for f in L:
        c += .30 if f is None else f(c)
    log("largeur du mot %.2f sur %.2f" % (c, w / h))
    he, dif, spec = relief(D, 1 / h, .030, .35)
    g = np.clip((y - top) / (bot - top), 0, 1)[..., None]
    body = srgb("FFF3D6") * (1 - g) + srgb("C98F3E") * g
    P = np.stack([x * 5, y * 5, x * 0], -1).reshape(-1, 3)
    C = body * (.42 + .72 * dif)[..., None] + spec[..., None] * .35
    k = np.clip(.5 - D * h, 0, 1)
    s = np.exp(-np.maximum(np.roll(D, (int(.018 * h), 0), (0, 1)), 0) * 26) * .75      # ombre douce
    al = k + (1 - k) * s
    C = C * (k / np.maximum(al, 1e-4))[..., None]
    rd = lambda A: A.reshape(H, N, W, N, -1).mean((1, 3))
    a1 = rd(al)
    put("T_UI_Logo", rd(C * al[..., None]) / np.maximum(a1, 1e-4), a1[..., 0])
    log("logo")


# ------------------------------------------------------------------ Curseurs
def curseurs():
    n = 48
    N = 8
    U, V = np.meshgrid((np.arange(n * N) + .5) / N, (np.arange(n * N) + .5) / N)
    dst = os.path.join(HERE, "..", "Content", "Moba", "Curseurs")
    os.makedirs(dst, exist_ok=True)
    rd = lambda A: A.reshape(n, N, n, N, -1).mean((1, 3))

    def out(name, C, A):
        a = rd(A)
        put(name, rd(C * A[..., None]) / np.maximum(a, 1e-4), a[..., 0], dst)
    arrow = poly_np(U, V, [(2, 2), (30, 15), (18.5, 18.5), (15, 30)])
    for name, hi, lo in (("Fleche", "FFF4DC", "C48A3A"), ("Attaque", "FFD9CF", "D8372A")):
        half = np.where((U - V) > 0, 1.0, .72)[..., None]
        C = (srgb(hi) * (1 - V / 34)[..., None] + srgb(lo) * (V / 34)[..., None]) * half
        k = np.clip(.5 - arrow * N, 0, 1)
        o = np.clip(.5 - (arrow - 2.0) * N, 0, 1)
        C = C * k[..., None] + srgb("0A0D14") * (1 - k)[..., None]
        out(name, C, o)
    r = np.hypot(U - 24, V - 24)
    d = np.minimum(np.abs(r - 13) - 1.2, np.maximum(np.minimum(np.abs(U - 24), np.abs(V - 24)) - 1.1, np.maximum(r - 20, 8 - r)))
    d = np.minimum(d, r - 1.6)
    k = np.clip(.5 - d * N, 0, 1)
    out("Visee", srgb("7FE3FF") * k[..., None] + srgb("0A0D14") * (1 - k)[..., None], np.clip(.5 - (d - 1.3) * N, 0, 1))
    log("curseurs")


def planche():
    """Apercu rapide des dessins, sur fond sombre."""
    import bpy
    names = ["T_UI_A%d%d" % (i, k) for i in range(6) for k in range(4)] + ["T_UI_I%d" % i for i in range(15)] + ["T_UI_S0", "T_UI_S1", "T_UI_B0", "T_UI_B1", "T_UI_B2"] + ["T_UI_Coin"] + ["T_UI_G" + g for g in ("Swords", "Minion", "Lock", "Plus", "Close", "Gear", "Tower", "Skull", "Check", "Undo")]
    c, cols = 132, 12
    rows = math.ceil(len(names) / cols)
    B = np.tile(srgb("232A38"), (rows * c + 150, cols * c, 1)).astype(np.float32)

    def paste(nm, x, y, s):
        im = bpy.data.images.load(os.path.join(OUT, nm + ".png"))
        im.colorspace_settings.name = "Non-Color"
        A = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[::-1]
        q = max(1, A.shape[0] // s)
        A = A[:A.shape[0] // q * q, :A.shape[1] // q * q].reshape(A.shape[0] // q, q, A.shape[1] // q, q, 4).mean((1, 3))
        a = A[..., 3:]
        R = B[y:y + A.shape[0], x:x + A.shape[1]]
        R[:] = R * (1 - a[:R.shape[0], :R.shape[1]]) + (A[..., :3] * a)[:R.shape[0], :R.shape[1]]
    for i, nm in enumerate(names):
        paste(nm, i % cols * c + 2, i // cols * c + 2, 128)
    paste("T_UI_Logo", 300, rows * c + 5, 128)
    save_png("ui", np.concatenate([B, np.ones(B.shape[:2] + (1,), np.float32)], 2)[::-1], False, PREVIEW)
    log("planche")


for w in ARGS:
    globals()[w]()
log("FINI")
