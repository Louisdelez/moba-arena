"""Police gravee du jeu, dessinee trait par trait avec une plume large inclinee : capitales, petites capitales, chiffres, accents.

mot(texte, px) donne aussi le champ de distance d'un mot, pour les titres sculptes.
Travaux : police
"""
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

TH = math.radians(27)           # angle de la plume
GROS, FIN = .0660, .0230        # demi-largeurs de la plume, hauteur de capitale = 1
MARGE = .055


class Lettre:
    """Accumule des traits dans un champ (negatif = encre)."""

    def __init__(s, X, Y, w=1.0):
        s.X, s.Y, s.D, s.w = X, Y, np.full(X.shape, 9., np.float32), w

    def _u(s, d):
        s.D = np.minimum(s.D, d)

    def trait(s, pts, k=1.0, fin=None):
        """Trace la plume le long d'une ligne. k : graisse ; fin : (debut, bout) amincis."""
        P = np.asarray(pts, np.float64)
        a, b = GROS * k * s.w, FIN * (k ** .5) * s.w
        c, q = math.cos(TH), math.sin(TH)
        T = lambda x, y: ((x * c + y * q) / a, (-x * q + y * c) / b)
        X, Y = T(s.X, s.Y)
        U, V = T(P[:, 0], P[:, 1])
        n = len(P)
        r = np.ones(n)
        if fin:
            t = np.linspace(0, 1, n)
            r = np.minimum(fin[0] + (1 - fin[0]) * np.clip(t / .35, 0, 1), fin[1] + (1 - fin[1]) * np.clip((1 - t) / .35, 0, 1))
        d = np.full(X.shape, 99., np.float32)
        for i in range(n - 1):
            ex, ey = U[i + 1] - U[i], V[i + 1] - V[i]
            t = np.clip(((X - U[i]) * ex + (Y - V[i]) * ey) / (ex * ex + ey * ey + 1e-12), 0, 1)
            d = np.minimum(d, np.hypot(X - U[i] - t * ex, Y - V[i] - t * ey) - (r[i] + (r[i + 1] - r[i]) * t))
        s._u(d * b)

    def fut(s, x0, y0, x1, y1, k=1.0, pied=1.0, tete=1.0):
        """Jambage droit ou oblique de bas en haut, coupe a plat, empattements evases."""
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L                        # normale
        f = math.atan2(ny, nx) - TH
        h = math.hypot(GROS * math.cos(f), FIN * math.sin(f)) * k * s.w
        t = (s.Y - y0) / dy
        c = x0 + dx * t
        g = L / abs(dy)                                 # largeur mesuree a l'horizontale
        lo, hi = min(y0, y1), max(y0, y1)
        e = lambda d: .062 * np.exp(-np.maximum(d, 0) / .026) + .020 * np.exp(-np.maximum(d, 0) / .10)
        r = h * g * (1 - .10 * np.sin(np.clip(t, 0, 1) * math.pi)) + pied * e(s.Y - lo) + tete * e(hi - s.Y)
        s._u(np.maximum(np.abs(s.X - c) - r, np.maximum(lo - s.Y, s.Y - hi)) * .8)

    def barre(s, x0, x1, y, bec0=0.0, bec1=0.0, k=1.0, vers=0):
        """Traverse horizontale ; bec : empattement triangulaire au bout ; vers : 1 monte, -1 descend, 0 les deux."""
        h = .036 * (k * s.w)
        t = np.clip((s.X - x0) / (x1 - x0), 0, 1)
        b = bec0 * np.clip(1 - t / .30, 0, 1) ** 2.2 + bec1 * np.clip(1 - (1 - t) / .30, 0, 1) ** 2.2
        up, dn = h + b * (vers >= 0), h + b * (vers <= 0)
        s._u(np.maximum(np.maximum(s.Y - y - up, y - dn - s.Y), np.maximum(x0 - s.X, s.X - x1)))

    def tri(s, *p):
        """Petit polygone convexe (sens quelconque)."""
        P = np.asarray(p, float)
        c = P.mean(0)
        d = np.full(s.X.shape, -9., np.float32)
        for a, b in zip(P, np.roll(P, -1, 0)):
            n = np.array([b[1] - a[1], a[0] - b[0]])
            n /= np.hypot(*n)
            if n @ (c - a) > 0:
                n = -n
            d = np.maximum(d, (s.X - a[0]) * n[0] + (s.Y - a[1]) * n[1])
        s._u(d)

    def rond(s, x, y, r):
        s._u(np.hypot(s.X - x, s.Y - y) - r)


def arc(cx, cy, rx, ry, a0, a1, n=44):
    t = np.radians(np.linspace(a0, a1, n))
    return np.stack([cx + np.cos(t) * rx, cy + np.sin(t) * ry], 1)


def courbe(*pts, n=60):
    P = np.asarray(pts, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    o = []
    for t in np.linspace(0, len(P) - 3 - 1e-6, n):
        i = int(t)
        u = t - i
        a, b, c, d = P[i:i + 4]
        o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o)


def panse(g, x, y0, y1, xb, rx, k=1.0):
    """Panse de B, D, P, R entre deux hauteurs."""
    cy, ry = (y0 + y1) / 2, (y1 - y0) / 2
    g.trait(np.vstack([[(x, y1)], arc(xb, cy, rx, ry, 90, -90), [(x, y0)]]), k)


H_, B_ = .966, .034                                     # axe des traits horizontaux en haut et en bas


def G_A(g):
    g.fut(.055, 0, .375, 1.0, .74, 1, 0)
    g.fut(.700, 0, .350, 1.0, 1.0, 1, 0)
    g.tri((.30, 1.0), (.42, 1.0), (.40, 1.035), (.355, 1.035))
    g.barre(.16, .56, .345, k=.85)
    return .755


def G_B(g):
    g.fut(.13, 0, .13, 1)
    panse(g, .13, .525, H_, .275, .165, .95)
    panse(g, .13, B_, .525, .305, .215)
    return .585


def _C(g):
    g.trait(arc(.455, .5, .390, .482, 47, 313, 60), 1.0, (.8, .55))
    g.tri((.690, .872), (.772, .955), (.772, .700))


def G_C(g):
    _C(g)
    return .805


def G_D(g):
    g.fut(.13, 0, .13, 1)
    panse(g, .13, B_, H_, .315, .405)
    return .785


def G_E(g):
    g.fut(.13, 0, .13, 1)
    g.barre(.10, .505, H_, 0, .105, vers=-1)
    g.barre(.13, .425, .515, 0, .060, .9)
    g.barre(.10, .540, B_, 0, .120, vers=1)
    return .585


def G_F(g):
    g.fut(.13, 0, .13, 1)
    g.barre(.10, .505, H_, 0, .105, vers=-1)
    g.barre(.13, .425, .505, 0, .060, .9)
    return .540


def G_G(g):
    _C(g)
    g.fut(.735, .06, .735, .43, 1.0, 0, 1)
    return .845


def G_H(g):
    g.fut(.13, 0, .13, 1)
    g.fut(.655, 0, .655, 1)
    g.barre(.13, .655, .515, k=.95)
    return .785


def G_I(g):
    g.fut(.13, 0, .13, 1)
    return .260


def G_J(g):
    g.fut(.185, .12, .185, 1, 1, 0, 1)
    g.trait(courbe((.185, .16), (.175, .03), (.115, -.075), (.010, -.120)), 1.0, (1, .4))
    return .315


def G_K(g):
    g.fut(.13, 0, .13, 1)
    g.fut(.155, .43, .555, 1.0, .78, 0, 1)
    g.fut(.660, 0, .270, .60, 1.0, 1, 0)
    return .685


def G_L(g):
    g.fut(.13, 0, .13, 1)
    g.barre(.10, .520, B_, 0, .130, vers=1)
    return .555


def G_M(g):
    g.fut(.095, 0, .155, 1.0, .72, 1, .6)
    g.fut(.455, .0, .145, 1.0, 1.0, 0, 0)
    g.fut(.450, .0, .765, 1.0, .72, 0, 0)
    g.fut(.835, 0, .765, 1.0, 1.0, 1, .6)
    return .930


def G_N(g):
    g.fut(.115, 0, .115, 1, .70, 1, .6)
    g.fut(.670, 0, .110, 1, 1.05, 0, 0)
    g.fut(.670, 0, .670, 1, .70, 0, 1)
    return .785


def G_O(g):
    g.trait(arc(.445, .5, .385, .482, 0, 360, 90))
    return .890


def G_P(g):
    g.fut(.13, 0, .13, 1)
    panse(g, .13, .455, H_, .275, .205)
    return .535


def G_Q(g):
    G_O(g)
    g.trait(courbe((.470, .035), (.600, -.045), (.780, -.135), (.930, -.130)), .95, (.8, .3))
    return .900


def G_R(g):
    g.fut(.13, 0, .13, 1)
    panse(g, .13, .480, H_, .275, .195)
    g.fut(.655, 0, .290, .500, 1.0, 1, 0)
    return .665


def G_S(g):
    g.trait(courbe((.470, .800), (.400, .935), (.265, .972), (.125, .905), (.085, .755), (.165, .625), (.300, .535), (.435, .420), (.480, .260), (.415, .095), (.265, .028), (.115, .075), (.055, .200), n=90), .98, (.6, .6))
    g.tri((.420, .880), (.492, .950), (.492, .730))
    g.tri((.110, .130), (.042, .050), (.042, .275))
    return .550


def G_T(g):
    g.barre(.020, .640, H_, .105, .105, vers=-1)
    g.fut(.330, 0, .330, 1, 1, 1, 0)
    return .660


def G_U(g):
    g.trait(courbe((.125, .80), (.125, .55), (.135, .27), (.220, .085), (.390, .025), (.550, .085), (.625, .27), (.635, .55), (.635, .80)), .92)
    g.fut(.125, .50, .125, 1, 1, 0, 1)
    g.fut(.637, .50, .637, 1, .74, 0, 1)
    return .765


def G_V(g):
    g.fut(.375, .0, .050, 1, 1, 0, 1)
    g.fut(.350, .0, .675, 1, .74, 0, 1)
    return .730


def G_W(g):
    g.fut(.310, .0, .050, 1, 1, 0, 1)
    g.fut(.290, .0, .530, 1, .72, 0, .5)
    g.fut(.760, .0, .505, 1, 1, 0, .5)
    g.fut(.740, .0, .985, 1, .72, 0, 1)
    return 1.040


def G_X(g):
    g.fut(.665, 0, .065, 1, 1, 1, 1)
    g.fut(.065, 0, .635, 1, .74, 1, 1)
    return .730


def G_Y(g):
    g.fut(.350, .42, .045, 1, 1, 0, 1)
    g.fut(.320, .42, .620, 1, .74, 0, 1)
    g.fut(.335, 0, .335, .50, 1, 1, 0)
    return .665


def G_Z(g):
    g.barre(.055, .590, H_, .105, 0, vers=-1)
    g.fut(.055, .02, .570, .98, 1.25, 0, 0)
    g.barre(.035, .615, B_, 0, .115, vers=1)
    return .650


def G_OE(g):
    g.trait(arc(.420, .5, .360, .482, 60, 300, 60))
    g.trait([(.60, H_), (.70, H_)])
    g.trait([(.60, B_), (.70, B_)])
    g.fut(.700, 0, .700, 1, 1, 0, 0)
    g.barre(.68, 1.060, H_, 0, .105, vers=-1)
    g.barre(.70, .985, .515, 0, .060, .9)
    g.barre(.68, 1.095, B_, 0, .120, vers=1)
    return 1.140


def G_0(g):
    g.trait(arc(.295, .5, .235, .482, 0, 360, 80))


def G_1(g):
    g.fut(.315, 0, .315, 1, 1, 1, 0)
    g.tri((.300, 1.0), (.300, .900), (.130, .800), (.125, .835))


def G_2(g):
    g.trait(courbe((.085, .745), (.135, .905), (.285, .972), (.440, .895), (.480, .725), (.405, .520), (.240, .290), (.085, .060), n=70), .95, (.7, 1))
    g.barre(.055, .535, B_, 0, .130, 1.1, vers=1)


def G_3(g):
    g.trait(courbe((.090, .830), (.180, .950), (.320, .965), (.440, .880), (.450, .710), (.350, .575), (.215, .530)), .92, (.6, .8))
    g.trait(courbe((.215, .535), (.375, .515), (.495, .400), (.500, .215), (.385, .065), (.215, .025), (.070, .105)), .98, (.8, .5))


def G_4(g):
    g.fut(.040, .290, .405, 1.0, .72, 0, 0)
    g.barre(.045, .560, .280, 0, .06, vers=1)
    g.fut(.400, 0, .400, 1.0, 1, 1, 0)


def G_5(g):
    g.barre(.125, .480, H_, 0, .095, 1.1, vers=1)
    g.fut(.120, .52, .140, .98, .62, 0, 0)
    g.trait(courbe((.110, .545), (.250, .605), (.400, .560), (.500, .400), (.480, .190), (.345, .050), (.195, .025), (.070, .095), n=70), .98, (.6, .5))


def G_6(g):
    g.trait(courbe((.465, .955), (.290, .850), (.140, .640), (.075, .400), (.085, .240)), .95, (.4, 1))
    g.trait(arc(.295, .305, .215, .280, 0, 360, 70), .96)


def G_7(g):
    g.barre(.055, .525, H_, .120, 0, 1.1, vers=-1)
    g.fut(.200, 0, .505, .98, 1.12, .5, 0)


def G_8(g):
    g.trait(arc(.295, .745, .175, .222, 0, 360, 60), .90)
    g.trait(arc(.295, .275, .220, .245, 0, 360, 70), .96)


def G_9(g):
    g.trait(courbe((.125, .045), (.300, .150), (.450, .360), (.515, .600), (.505, .760)), .95, (.4, 1))
    g.trait(arc(.295, .695, .215, .280, 0, 360, 70), .96)


def _pt(g, x, y, r=.062):
    g._u((np.abs(g.X - x) + np.abs(g.Y - y)) * .72 - r)          # points en losange, comme taille au ciseau


PONCT = {
    ".": (.230, lambda g: _pt(g, .115, .075)),
    ",": (.230, lambda g: (_pt(g, .115, .075), g.tri((.150, .075), (.105, .010), (.060, -.120), (.080, -.125)))),
    ":": (.250, lambda g: (_pt(g, .125, .130), _pt(g, .125, .620))),
    ";": (.250, lambda g: (_pt(g, .125, .620), _pt(g, .125, .110), g.tri((.160, .11), (.115, .04), (.070, -.09), (.090, -.095)))),
    "'": (.200, lambda g: g.tri((.055, 1.0), (.155, 1.0), (.110, .690), (.095, .690))),
    "!": (.270, lambda g: (g.tri((.075, 1.0), (.195, 1.0), (.145, .280), (.125, .280)), _pt(g, .135, .080))),
    "?": (.500, lambda g: (g.trait(courbe((.070, .800), (.150, .945), (.290, .965), (.410, .870), (.415, .710), (.310, .560), (.235, .440), (.225, .290)), .95, (.6, .6)), _pt(g, .230, .080))),
    "-": (.380, lambda g: g.barre(.050, .330, .430, .02, .02, 1.05)),
    "\u2013": (.600, lambda g: g.barre(.050, .550, .430, .02, .02, 1.0)),
    "+": (.600, lambda g: (g.barre(.070, .530, .450, .02, .02, 1.05), g._u(np.maximum(np.abs(g.X - .3) - .040, np.abs(g.Y - .45) - .235)))),
    "/": (.460, lambda g: g.fut(.060, -.06, .400, 1.06, 1.0, 0, 0)),
    "%": (.900, lambda g: (g.trait(arc(.200, .740, .125, .215, 0, 360, 50), .7), g.trait(arc(.700, .250, .125, .215, 0, 360, 50), .7), g.fut(.200, -.02, .700, 1.02, .8, 0, 0))),
    "(": (.330, lambda g: g.trait(arc(.420, .450, .310, .640, 120, 240), .9, (.4, .4))),
    ")": (.330, lambda g: g.trait(arc(-.090, .450, .310, .640, 60, -60), .9, (.4, .4))),
    "\u00b7": (.260, lambda g: _pt(g, .130, .450)),
    "\u2026": (.700, lambda g: (_pt(g, .115, .075), _pt(g, .350, .075), _pt(g, .585, .075))),
    "&": (.800, lambda g: g.trait(courbe((.720, .420), (.600, .180), (.420, .035), (.220, .035), (.095, .180), (.120, .360), (.280, .510), (.430, .680), (.410, .870), (.290, .960), (.170, .860), (.190, .690), (.340, .470), (.530, .220), (.740, .030), n=110), .92, (.7, .7))),
}
LETTRES = {c: globals()["G_" + c] for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
LETTRES["\u0152"] = G_OE
CHIFFRES = {str(i): globals()["G_%d" % i] for i in range(10)}
ACC = {"\u0301": "aigu", "\u0300": "grave", "\u0302": "circ", "\u0308": "trema", "\u0327": "ced"}


def accent(g, nom, c):
    if nom == "aigu":
        g.tri((c - .045, 1.095), (c + .010, 1.095), (c + .150, 1.300), (c + .040, 1.300))
    elif nom == "grave":
        g.tri((c + .045, 1.095), (c - .010, 1.095), (c - .150, 1.300), (c - .040, 1.300))
    elif nom == "circ":
        g.tri((c - .165, 1.095), (c - .115, 1.095), (c + .035, 1.300), (c - .035, 1.300))
        g.tri((c + .165, 1.095), (c + .115, 1.095), (c - .035, 1.300), (c + .035, 1.300))
    elif nom == "trema":
        _pt(g, c - .125, 1.190, .055)
        _pt(g, c + .125, 1.190, .055)
    elif nom == "ced":
        g.trait(courbe((c + .02, .02), (c + .01, -.07), (c + .09, -.12), (c + .07, -.21), (c - .06, -.23)), .8, (.8, .4))


def glyphe(ch, X, Y, w=1.0):
    """Champ et chasse d'un caractere majuscule, chiffre ou signe."""
    import unicodedata
    g = Lettre(X, Y, w)
    if ch in PONCT:
        a, f = PONCT[ch]
        f(g)
        return g.D, a
    if ch in CHIFFRES:
        CHIFFRES[ch](g)
        return g.D, .590
    b = ch if ch in LETTRES else unicodedata.normalize("NFD", ch)[0]
    a = LETTRES[b](g)
    if b not in "AJKMNQRVWXYZ/" and b not in "GO":
        pass
    if ch != b:
        t = ACC[unicodedata.normalize("NFD", ch)[1]]
        mil = {"E": .30, "A": .365, "I": .13, "O": .445, "U": .385, "C": .455}.get(b, a / 2)
        accent(g, t, mil)
    return g.D, a


# Approches laterales (gauche, droite) et rapprochements de paires
APPR = {"A": (-.030, -.030), "C": (.005, -.015), "G": (.005, .0), "J": (-.010, .015), "O": (.0, .0), "Q": (.0, -.03), "T": (-.015, -.015), "V": (-.030, -.030), "W": (-.030, -.030), "X": (-.01, -.01), "Y": (-.030, -.030), "\u0152": (0, -.01)}
PAIRES = {"AV": -.13, "VA": -.13, "AW": -.10, "WA": -.10, "AT": -.10, "TA": -.10, "AY": -.12, "YA": -.12, "LT": -.11, "LV": -.12, "LY": -.12, "FA": -.10, "PA": -.12, "RV": -.05, "RT": -.04, "RY": -.05, "TO": -.04, "OT": -.03, "OV": -.04, "VO": -.04, "DA": -.05, "OA": -.05, "AO": -.04, "AC": -.04, "AG": -.04, "KO": -.05, "LO": -.03, "TR": -.01, "VE": -.02, "RA": -.01, "CA": -.03}


def approche(ch):
    import unicodedata
    b = unicodedata.normalize("NFD", ch)[0]
    return APPR.get(b, (.030, .030) if ch.isalpha() else (.0, .0))


def base(ch):
    import unicodedata
    return unicodedata.normalize("NFD", ch)[0]


def mot(texte, px, suivi=.06, bord=.30, w=1.0):
    """Champ de distance signe (en hauteur de capitale) d'un mot. Ligne 0 en haut. Renvoie (D, largeur, hauteur)."""
    x, pos = bord, []
    for i, c in enumerate(texte):
        if c == " ":
            x += .36
            continue
        lo, hi = approche(c)
        if pos and texte[i - 1] != " ":
            x += PAIRES.get(base(texte[i - 1]) + base(c), 0)
        x += lo
        D, a = glyphe(c, np.zeros((1, 1)), np.zeros((1, 1)), w)
        pos.append((c, x))
        x += a + hi + suivi
    W = x - suivi + bord
    n, m = int(round((1 + 2 * bord + .25) * px)), int(round(W * px))
    X, Y = np.meshgrid((np.arange(m) + .5) / px, 1 + bord + .25 - (np.arange(n) + .5) / px)
    D = np.full(X.shape, 9., np.float32)
    for c, x in pos:
        i0, i1 = max(0, int((x - .4) * px)), min(m, int((x + 1.5) * px))
        d, _ = glyphe(c, (X[:, i0:i1] - x).astype(np.float32), Y[:, i0:i1].astype(np.float32), w)
        D[:, i0:i1] = np.minimum(D[:, i0:i1], d)
    return D, W, 1 + 2 * bord + .25


# ------------------------------------------------------------------ Contours et fichier TrueType
def contours(D, x0, y0, pas):
    """Marche des carres : boucles orientees, encre a droite."""
    from collections import defaultdict
    I = D < 0
    seg = {}
    n, m = D.shape

    def H(i, j):                                        # croisement sur l'arete horizontale (i,j)-(i,j+1)
        a, b = D[i, j], D[i, j + 1]
        return (j + a / (a - b), i)

    def V(i, j):
        a, b = D[i, j], D[i + 1, j]
        return (j, i + a / (a - b))
    k = I[:-1, :-1] * 1 + I[:-1, 1:] * 2 + I[1:, 1:] * 4 + I[1:, :-1] * 8
    suite = defaultdict(list)
    P = {}
    T = {1: [("H", "V")], 2: [("W", "H")], 3: [("W", "V")], 4: [("B", "W")], 5: [("H", "V"), ("B", "W")], 6: [("B", "H")], 7: [("B", "V")], 8: [("V", "B")], 9: [("H", "B")], 10: [("W", "H"), ("V", "B")], 11: [("W", "B")], 12: [("V", "W")], 13: [("H", "W")], 14: [("V", "H")]}
    for i, j in zip(*np.nonzero((k > 0) & (k < 15))):
        cle = {"H": ("h", i, j), "B": ("h", i + 1, j), "V": ("v", i, j), "W": ("v", i, j + 1)}
        for a, b in T[k[i, j]]:
            for q in (a, b):
                c = cle[q]
                if c not in P:
                    P[c] = H(c[1], c[2]) if c[0] == "h" else V(c[1], c[2])
            suite[cle[a]].append(cle[b])
    out = []
    while suite:
        d = next(iter(suite))
        L, c = [], d
        while c in suite:
            L.append(P[c])
            s = suite[c]
            c2 = s.pop()
            if not s:
                del suite[c]
            c = c2
        if len(L) > 5:
            A = np.array(L)
            out.append(np.stack([x0 + A[:, 0] * pas, y0 + A[:, 1] * pas], 1))
    return out


def simplifie(P, tol):
    """Douglas-Peucker sur une boucle fermee."""
    n = len(P)
    a, b = 0, int(np.argmax(np.hypot(*(P - P[0]).T)))
    garde = np.zeros(n + 1, bool)
    Q = np.vstack([P, P[:1]])
    pile = [(a, b), (b, n)]
    garde[[a, b, n]] = True
    while pile:
        i, j = pile.pop()
        if j - i < 2:
            continue
        e = Q[j] - Q[i]
        L = np.hypot(*e) + 1e-9
        d = np.abs((Q[i + 1:j, 0] - Q[i, 0]) * e[1] - (Q[i + 1:j, 1] - Q[i, 1]) * e[0]) / L
        k = int(np.argmax(d))
        if d[k] > tol:
            m = i + 1 + k
            garde[m] = True
            pile += [(i, m), (m, j)]
    return P[garde[:n]]


CAP = 700
PC = .80                                                # petites capitales


def fabrique(chemin):
    pas = 1 / 150
    X, Y = np.meshgrid(np.arange(-.20, 1.35, pas, dtype=np.float32), np.arange(-.34, 1.40, pas, dtype=np.float32))
    G, cm, noms = [([], 500)], {}, [".notdef"]

    def ajoute(code, ch, ech, w):
        D, a = glyphe(ch, X, Y, w)
        # le cadre doit rester vide pour que les boucles se ferment
        D = np.maximum(D, .0 * D)if False else D
        D[0], D[-1], D[:, 0], D[:, -1] = 1, 1, 1, 1
        lo, hi = approche(ch)
        C = []
        for q in contours(D, float(X[0, 0]) + lo, float(Y[0, 0]), pas):
            q = simplifie(q, .0011)
            q = np.round(q * CAP * ech).astype(int)
            q = q[np.any(q != np.roll(q, 1, 0), 1)]
            if len(q) > 2:
                C.append(q)
        cm[code] = len(G)
        noms.append(ch)
        G.append((C, int(round((a + lo + hi + .035) * CAP * ech))))
    MAJ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u0152\u00c9\u00c8\u00ca\u00cb\u00c0\u00c2\u00ce\u00cf\u00d4\u00db\u00d9\u00c7"
    for c in MAJ:
        ajoute(ord(c), c, 1.0, 1.0)
        ajoute(ord(c.lower()), c, PC, 1.10)
    for c in "0123456789":
        ajoute(ord(c), c, 1.0, 1.0)
    for c in PONCT:
        ajoute(ord(c), c, 1.0, 1.0)
    cm[0x2019] = cm[ord("'")]
    cm[0x2014] = cm[0x2013]
    G.append(([], int(.34 * CAP)))
    cm[32] = cm[0xa0] = cm[0x202f] = len(G) - 1
    # Rapprochements : majuscules et petites capitales
    K = {}
    for p, v in PAIRES.items():
        for a, b, e in ((p[0], p[1], 1), (p[0], p[1].lower(), .8), (p[0].lower(), p[1].lower(), PC)):
            K[cm[ord(a)], cm[ord(b)]] = int(round(v * CAP * e))
    glyf, loca, hm = b"", [0], []
    mp, mc, box = 0, 0, [9999, 9999, -9999, -9999]
    for C, adv in G:
        if C:
            A = np.vstack(C)
            lo, hi = A.min(0), A.max(0)
            box = [min(box[0], lo[0]), min(box[1], lo[1]), max(box[2], hi[0]), max(box[3], hi[1])]
            b = struct.pack(">hhhhh", len(C), lo[0], lo[1], hi[0], hi[1])
            b += b"".join(struct.pack(">H", e - 1) for e in np.cumsum([len(q) for q in C])) + struct.pack(">H", 0)
            b += b"\x01" * len(A)
            d = np.diff(np.vstack([[[0, 0]], A]), axis=0)
            b += b"".join(struct.pack(">h", v) for v in d[:, 0]) + b"".join(struct.pack(">h", v) for v in d[:, 1])
            b += b"\0" * (-len(b) % 4)
            mp, mc = max(mp, len(A)), max(mc, len(C))
            hm.append((adv, lo[0]))
            glyf += b
        else:
            hm.append((adv, 0))
        loca.append(len(glyf))
    n = len(G)
    codes = sorted(cm)
    segs = []
    for c in codes:
        if segs and c == segs[-1][1] + 1 and cm[c] - c == segs[-1][2]:
            segs[-1][1] = c
        else:
            segs.append([c, c, cm[c] - c])
    segs.append([0xffff, 0xffff, 1])
    q = len(segs)
    e = int(math.log2(q))
    f4 = struct.pack(">HHHH", q * 2, 2 * 2 ** e, e, 2 * q - 2 * 2 ** e) + b"".join(struct.pack(">H", s[1]) for s in segs) + b"\0\0" + b"".join(struct.pack(">H", s[0]) for s in segs) + b"".join(struct.pack(">H", s[2] & 0xffff) for s in segs) + b"\0\0" * q
    cmap = struct.pack(">HHHHIHHI", 0, 2, 0, 3, 20, 3, 1, 20) + struct.pack(">HHH", 4, len(f4) + 6, 0) + f4
    asc, desc = 950, -250                               # le milieu de la ligne tombe au milieu des capitales
    nom = "Bois Tordu"
    rec, txt = b"", b""
    L = {1: nom, 2: "Regular", 3: "MobaArena:BoisTordu", 4: nom, 5: "Version 1.0", 6: "BoisTordu"}
    for i, v in L.items():
        u = v.encode("utf-16-be")
        rec += struct.pack(">HHHHHH", 3, 1, 0x409, i, len(u), len(txt))
        txt += u
    name = struct.pack(">HHH", 0, len(L), 6 + len(rec)) + rec + txt
    ks = sorted(K.items())
    ek = int(math.log2(len(ks)))
    kern = struct.pack(">HHHHHHHHH", 0, 1, 0, 14 + 6 * len(ks), 1, len(ks), 6 * 2 ** ek, ek, 6 * len(ks) - 6 * 2 ** ek) + b"".join(struct.pack(">HHh", a, b, v) for (a, b), v in ks)
    T = {
        b"OS/2": struct.pack(">HhHHHhhhhhhhhhhh10sIIII4sHHHhhhHHIIhhHHH", 4, 560, 500, 5, 0, 650, 700, 0, 140, 650, 700, 0, 480, 50, 260, 0, b"\0" * 10, 1, 0, 0, 0, b"MOBA", 0x40, 32, 0x2026, asc, desc, 0, asc, -desc, 1, 0, int(CAP * PC), CAP, 0, 32, 2),
        b"cmap": cmap, b"glyf": glyf,
        b"head": struct.pack(">IIIIHHQQhhhhHHhhh", 0x10000, 0x10000, 0, 0x5F0F3CF5, 3, 1000, 0, 0, *[int(v) for v in box], 0, 8, 2, 1, 0),
        b"hhea": struct.pack(">IhhhHhhhhhhhhhhhH", 0x10000, asc, desc, 0, max(a for a, _ in hm), 0, 0, int(box[2]), 1, 0, 0, 0, 0, 0, 0, 0, n),
        b"hmtx": b"".join(struct.pack(">Hh", a, int(b)) for a, b in hm),
        b"kern": kern, b"loca": b"".join(struct.pack(">I", v) for v in loca),
        b"maxp": struct.pack(">IHHHHHHHHHHHHHH", 0x10000, n, mp, mc, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0),
        b"name": name, b"post": struct.pack(">IIhhIIIII", 0x30000, 0, -80, 40, 0, 0, 0, 0, 0)}

    def somme(b):
        b += b"\0" * (-len(b) % 4)
        return int(np.frombuffer(b, ">u4").sum(dtype=np.uint64) & 0xffffffff)
    k = len(T)
    e = int(math.log2(k))
    tete = struct.pack(">IHHHH", 0x10000, k, 16 * 2 ** e, e, 16 * k - 16 * 2 ** e)
    pos, D, R = 12 + 16 * k, b"", b""
    for t in sorted(T):
        b = T[t]
        R += struct.pack(">4sIII", t, somme(b), pos + len(D), len(b))
        D += b + b"\0" * (-len(b) % 4)
    F = bytearray(tete + R + D)
    adj = (0xB1B0AFBA - somme(bytes(F))) & 0xffffffff
    h = F.index(struct.pack(">I", 0x5F0F3CF5), 12 + 16 * k) - 4
    F[h:h + 4] = struct.pack(">I", adj)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "wb") as f:
        f.write(F)
    return n, len(F)


def police():
    from blib import log
    log("police", *fabrique(os.path.join(HERE, "..", "Content", "Moba", "Polices", "BoisTordu.ttf")))


if __name__ == "__main__":
    for w in sys.argv[sys.argv.index("--") + 1:]:
        globals()[w]()
