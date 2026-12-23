"""Icones peintes des Terres Decousues : 166 objets (T_UI_TR_<cle>.png), affiche du mode (T_UI_Carte5.png), huit pictogrammes (T_UI_GT*.png).

Meme chaine que icones_objets.py : sujet sculpte et rendu en 3D (Cycles, fond transparent), puis peint par-dessus en 2D (256 x 256, plein cadre, sans bord).
Lancer : pool.ps1 -Max 1 -Timeout 1800 'icones_terres:lot0' ... ou 'icones_terres:bois,pierre' ; 'icones_terres:affiche' ; 'icones_terres:signes'
Planche (sans Blender) : python Art/icones_terres.py planche | lot0 | bois,pierre
Reperes : camera en -Y, X vers la droite, Z vers le haut ; a la distance de l'origine, le cadre va de -L a +L.
"""
import math
import os
import re
import struct
import sys
import zlib

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI]
SORTIE = os.path.join(os.path.dirname(ICI), "Saved", "Art")
CLES = re.findall(r"^- `(\w+)`", open(os.path.join(ICI, "TERRES_ICONES.md"), encoding="utf-8").read(), re.M)
LOTS = {"lot%d" % i: CLES[i * 8:i * 8 + 8] for i in range(-(-len(CLES) // 8))}


# ================================================================== Planche (numpy seul)
GLYPHES = {"a": "25755", "b": "65656", "c": "34443", "d": "65556", "e": "74647", "f": "74644", "g": "34553", "h": "55755", "i": "72227", "j": "11152", "k": "55655", "l": "44447", "m": "57755", "n": "65555", "o": "25552",
           "p": "65644", "q": "25563", "r": "65655", "s": "34216", "t": "72222", "u": "55557", "v": "55552", "w": "55775", "x": "55255", "y": "55222", "z": "71247", "_": "00007"}


def lis_png(f):
    b = open(f, "rb").read()
    w, h = struct.unpack(">II", b[16:24])
    n_ = {2: 3, 6: 4}[b[25]]
    i, z = 8, b""
    while i < len(b):
        n, t = struct.unpack(">I4s", b[i:i + 8])
        if t == b"IDAT":
            z += b[i + 8:i + 8 + n]
        i += n + 12
    A = np.frombuffer(zlib.decompress(z), np.uint8).reshape(h, 1 + w * n_)
    return A[:, 1:].reshape(h, w, n_)[..., :3].astype(np.float32) / 255


def ecris_png(f, A):
    h, w = A.shape[:2]
    B_ = (np.clip(A, 0, 1) * 255 + .5).astype(np.uint8)
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(f, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if A.shape[2] == 4 else 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(np.concatenate([np.zeros((h, 1), np.uint8), B_.reshape(h, -1)], 1).tobytes(), 6)) + ch(b"IEND", b""))


def petit(A, n):
    m = A.shape[0]
    W = np.zeros((n, m), np.float32)
    for i in range(n):
        a, b = i * m / n, (i + 1) * m / n
        for k in range(int(a), min(m, int(math.ceil(b)))):
            W[i, k] = min(b, k + 1) - max(a, k)
    W /= W.sum(1)[:, None]
    return np.einsum("lk,ikc->ilc", W, np.einsum("ij,jkc->ikc", W, A))


def mot(F, y, x, s, k=3):
    for c in s:
        for i, q in enumerate(GLYPHES.get(c, "00000")):
            for j in range(3):
                if int(q) >> (2 - j) & 1:
                    F[y + i * k:y + i * k + k, x + j * k:x + j * k + k] = (.95, .80, .45)
        x += 4 * k


def planche(noms, sortie, cols=8, g=256):
    """Chaque icone en grand, puis a 66 et 38 pixels dessous, avec sa cle."""
    H_ = g + 92
    F = np.full((-(-len(noms) // cols) * H_ + 6, cols * (g + 6) + 6, 3), .045, np.float32)
    for k, n in enumerate(noms):
        f = os.path.join(SORTIE, "T_UI_TR_%s.png" % n)
        A = lis_png(f) if os.path.exists(f) else np.full((256, 256, 3), .12, np.float32)
        y, x = 6 + k // cols * H_, 6 + k % cols * (g + 6)
        F[y:y + g, x:x + g] = A if g == A.shape[0] else petit(A, g)
        q = min(66, g // 3)
        F[y + g + 4:y + g + 4 + q, x + 10:x + 10 + q] = petit(A, q)
        F[y + g + 18:y + g + 56, x + q + 26:x + q + 64] = petit(A, 38)
        mot(F, y + g + 74, x + 4, n)
    p = os.path.join(SORTIE, "preview", sortie + ".png")
    ecris_png(p, F)
    print("planche", p, F.shape)


# ================================================================== Pictogrammes (numpy seul)
def poly2(pts, U, V):
    """Distance signee a un polygone (< 0 dedans)."""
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


def signes_t():
    """Huit pictogrammes d'interface, blancs sur transparent, 96 x 96 : meme facture que signes() de client.py (U vers la droite, V vers le bas)."""
    n, z = 96, 6
    c = (np.arange(n * z) + .5) / (n * z) * 2 - 1
    U, V = np.meshgrid(c.astype(np.float32), c.astype(np.float32))
    un, pg = lambda *d: np.minimum.reduce(d), lambda P, A=U, B=V: poly2(P, A, B)
    ot = lambda d, *e: np.maximum.reduce([d] + [-x for x in e])

    def tour(a, x=0., y=0.):
        a = math.radians(a)
        return (U - x) * math.cos(a) + (V - y) * math.sin(a), -(U - x) * math.sin(a) + (V - y) * math.cos(a)

    def bx(a, b, w, h, r=.0, A=U, B=V):
        x, y = np.abs(A - a) - w + r, np.abs(B - b) - h + r
        return np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - r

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
        """Feuille pointue aux deux bouts, le long de A."""
        r = (L * L + w * w) / (2 * w)
        return np.hypot(A, np.abs(B) + r - w) - r

    def smin2(a, b, k):
        h = np.maximum(k - np.abs(a - b), 0) / k
        return np.minimum(a, b) - h * h * k * .25
    # faim : un gigot mordu
    A, B = tour(-45)                                        # A vers le haut a droite
    chair = smin2(ro(.30, 0, .60, A, B), ro(-.22, 0, .27, A, B), .55)
    chair = ot(chair, ro(.92, -.34, .24, A, B), ro(1.02, .02, .22, A, B), ro(.86, .36, .20, A, B))
    reflet = np.maximum(np.abs(ro(.30, 0, .40, A, B)) - .055, np.maximum(A - .30, B + .10))
    faim = un(ot(chair, reflet), ot(un(bx(-.74, 0, .34, .095, 0, A, B), ro(-1.04, -.15, .165, A, B), ro(-1.04, .15, .165, A, B)), chair - .075))
    # sac : sac a dos, couverture roulee, rabat boucle
    corps = pg([(-.52, -.44), (.52, -.44), (.64, -.10), (.64, .74), (.50, .92), (-.50, .92), (-.64, .74), (-.64, -.10)])
    rabat = pg([(-.52, -.44), (.52, -.44), (.64, -.10), (.60, .16), (0, .34), (-.60, .16), (-.64, -.10)])
    boucle = bx(0, .36, .15, .17, .03)
    sac = un(ot(corps, np.abs(rabat) - .045, ot(boucle - .07, boucle), bx(0, .36, .05, .07)), ot(bx(0, -.70, .72, .17, .12), bx(-.36, -.70, .04, .3), bx(.36, -.70, .04, .3)),
             ot(bx(-.80, .46, .085, .30, .05), corps - .07), ot(bx(.80, .46, .085, .30, .05), corps - .07))
    # marteau : table carree d'un cote, panne effilee de l'autre
    tete = un(pg([(.36, -.78), (.80, -.78), (.80, -.36), (.74, -.30), (.74, .06), (.42, .06), (.42, -.30), (.36, -.36)], A, B), pg([(.42, .02), (.74, .02), (.70, .34), (.52, .84), (.40, .84), (.44, .34)], A, B))
    marteau = un(tete, ot(bx(-.24, 0, .92, .105, .04, A, B), tete - .075), ot(ro(-1.06, 0, .17, A, B), bx(-1.06, 0, .05, .05, 0, A, B)))
    # lune : croissant et etoile
    A5, B5 = tour(-28)
    etoile4 = ((np.abs(U - .46) ** .62 + np.abs(V + .26) ** .62) ** (1 / .62) - .56) * .5
    lune = un(ot(ro(0, 0, .92, A5, B5), ro(.40, 0, .76, A5, B5)), etoile4)
    # soleil : disque cerne, huit rayons longs et courts
    rais = []
    for i in range(8):
        a = i * math.pi / 4
        X, Y = U * math.cos(a) + V * math.sin(a), -U * math.sin(a) + V * math.cos(a)
        rais.append(pg([(.60, -.17), (1.0 if i % 2 == 0 else .86, 0), (.60, .17)], X, Y))
    soleil = un(ot(ro(0, 0, .47), np.maximum(np.abs(ro(0, 0, .30)) - .045, np.maximum(U + .02, V + .02))), *rais)
    # graine : elle s'ouvre, deux feuilles sortent
    graine = (np.hypot(U / (.44 - .10 * np.clip(.5 - V, 0, 1)), (V - .49) / .44) - 1) * .42
    f1, f2 = tour(-34, .44, -.56), tour(214, -.42, -.40)
    pousse = un(ot(graine, np.maximum(seg([(.0, .02), (-.05, .28), (.06, .46), (.0, .62)], .10), V - .66)),
                seg([(0, .02), (.02, -.12), (0, -.30)], .13),
                ot(ve(f1[0], f1[1], .52, .24), np.maximum(np.abs(f1[1]) - .028, np.abs(f1[0]) - .30)), ot(ve(f2[0], f2[1], .45, .21), np.maximum(np.abs(f2[1]) - .028, np.abs(f2[0]) - .26)))
    # coeur : recousu
    t = np.linspace(0, 2 * math.pi, 90, endpoint=False)
    cx, cy = 16 * np.sin(t) ** 3, -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    coeur = pg([(float(a) * .057, float(b) * .058 + .06) for a, b in zip(cx, cy)])
    L = [(.10, -1.0), (.24, -.50), (.20, -.20), (.10, .16), (.04, .50), (-.04, 1.1)]
    points = []
    for (x, y), a in (((.205, -.22), -14), ((.12, .10), -14), ((.05, .42), -14)):
        a = math.radians(a)
        points.append(seg([(x - .23 * math.cos(a), y - .23 * math.sin(a)), (x + .23 * math.cos(a), y + .23 * math.sin(a))], .10))
    coeur = un(ot(coeur, seg(L, .095), *[q - .055 for q in points]), *points)
    # porte : arche de pierre, battant de planches, anneau
    arche = lambda w, h: un(np.maximum(ro(0, -.24, w), V + .24), bx(0, (-.24 + h) / 2, w, (h + .24) / 2))
    batt = arche(.42, .90)
    claveaux = [bx(0, y, 1.2, .035) for y in (-.24, .34)] + [bx(.8, 0, .4, .035, 0, *tour(a, 0, -.24)) for a in (-45, -90, -135)]
    porte = un(ot(arche(.80, .92), arche(.53, 1.2), *claveaux), ot(batt, bx(-.135, .2, .03, 1.2), ot(ro(.17, .28, .155), ro(.17, .28, .07))))
    D = {"Faim": faim, "Sac": sac, "Marteau": marteau, "Lune": lune, "Soleil": soleil, "Graine": pousse, "Coeur": coeur, "Porte": porte}
    F = []
    for k, d in D.items():
        j, i = np.where((d < 0).any(1))[0], np.where((d < 0).any(0))[0]
        d = np.roll(d, ((n * z - 1 - j[0] - j[-1]) // 2, (n * z - 1 - i[0] - i[-1]) // 2), (0, 1))
        a = np.clip(.5 - d * n * z / 2, 0, 1).reshape(n, z, n, z).mean((1, 3))
        ecris_png(os.path.join(SORTIE, "T_UI_GT%s.png" % k), np.concatenate([np.ones((n, n, 3)), a[..., None]], 2))
        F.append(a)
        print("signe", k, "%.2f" % a.mean(), i[-1] - i[0], j[-1] - j[0])
    G = np.full((2 * 260 + 10, 4 * 300 + 10, 3), (.05, .06, .09), np.float32)      # planche de controle : 192, 48 et 24 pixels
    for q, a in enumerate(F):
        y, x = 10 + q // 4 * 260, 10 + q % 4 * 300
        for w, dx, dy in ((192, 0, 0), (48, 210, 10), (24, 222, 80)):
            b = np.kron(a, np.ones((2, 2)))[..., None] if w == 192 else petit(a[..., None], w)
            G[y + dy:y + dy + w, x + dx:x + dx + w] += b * (np.array((.92, .84, .66)) - G[y + dy:y + dy + w, x + dx:x + dx + w])
    ecris_png(os.path.join(SORTIE, "preview", "terres_signes.png"), G)


if __name__ == "__main__" and "--" not in sys.argv:
    for q in sys.argv[1:]:
        if q == "planche":
            planche(CLES, "planche_icones_terres", 14, 200)
        elif q == "signes":
            signes_t()
        elif q in LOTS:
            planche(LOTS[q], "terres_" + q, 4)
        else:
            planche(q.split(","), "terres_vue", 4)
    sys.exit()

import icones_lotA as LA                                                                # noqa: E402
import icones_lotD as LD                                                                # noqa: E402
from icones_lotA import *                                                               # noqa: E402,F403
from icones_lotD import argente, boulon, bague_plate, dore, etoffe_, feuille_v, ferre, gouttes, grav, lumi, matiere, miroir, normales, ombrage, pierre_, pique, poussiere, ruban, vers       # noqa: E402
from sdf import bead, box, ell, limb, mir, plate, smax, smin                            # noqa: E402
from units import hairs, horn                                                           # noqa: E402

LOTS = {"lot%d" % i: CLES[i * 8:i * 8 + 8] for i in range(-(-len(CLES) // 8))}
cuir_ = getattr(LD, "cuir\u00e9")
PENNE = LD.plume                                            # plume dressee vers +Z, base a l'origine
TERRES = {}


def cle(*noms):
    """Range une fonction de dessin sous sa cle ; avec plusieurs cles, la fonction recoit la sienne."""
    def f(g):
        for n in noms:
            TERRES[n] = g if len(noms) == 1 else (lambda n=n: g(n))
        return g
    return f


# ================================================================== Bibliotheque
rg = np.random.default_rng


def P_(nom, o, c, seed=0, **k):
    """Eclaire, photographie, peint et signe l'icone d'un objet des Terres."""
    return LA.peindre("TR_" + nom, o, c, seed, **k)


def au_sol(y=-.70, l=.75, h=.13, k=.8, x=0.0):
    """Ombre portee sous un objet pose."""
    return lambda T: T.assombrit(np.exp(-((X - x) / l) ** 2 - ((Y - y) / h) ** 2) * k)


def enchaine(*F):
    F = [f for f in F if f]

    def g(T):
        for f in F:
            f(T)
    return g


def repere(P):
    """Reperes sans torsion le long d'une courbe : tangentes, normales, binormales."""
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9
    r = np.array((0, 0, 1.)) if abs(T_[0][2]) < .9 else np.array((1., 0, 0))
    n = np.cross(T_[0], r)
    N, B_ = np.zeros_like(P), np.zeros_like(P)
    for i in range(len(P)):
        n = n - T_[i] * (n @ T_[i])
        n = n / (np.linalg.norm(n) + 1e-9)
        N[i], B_[i] = n, np.cross(T_[i], n)
    return T_, N, B_


def corde(pts, r, mat="chanvre", brins_=3, pas=5.0, lisse=True, seg=8):
    """Corde torsadee le long d'une courbe."""
    P = np.asarray(pts, float)
    d = np.linalg.norm(np.diff(P, axis=0), axis=1).sum() * 1.1
    n = max(12, int(d / (r * .55)))
    P = spline(P, n) if lisse else P
    n = len(P)
    _, N, B_ = repere(P)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    o = []
    for k in range(brins_):
        f = (s / (r * pas) * 2 * PI + k * 2 * PI / brins_)[:, None]
        o.append(tu(P + (N * np.cos(f) + B_ * np.sin(f)) * r * .52, np.full(n, r * .56), seg, mat))
    return o


def tours(R, n, r, mat, ecr=1.0, pas=None, seg=7, fin=0.0, seed=0, monte=None):
    """Ligature : n tours d'une cordelette autour de Z, de z = 0 vers le haut. R : rayon ou fonction de z."""
    pas = pas or r * 1.9
    t = np.linspace(0, n, int(n * 34))
    z = t * pas
    q = np.array([R(k) for k in z]) if callable(R) else R
    a = t * 2 * PI + seed
    w = 1 + .02 * np.sin(t * 9 + seed)
    return tu(np.stack([np.cos(a) * (q + r * .5) * w, np.sin(a) * (q + r * .5) * ecr * w, z + .12 * r * np.sin(t * 7)], 1), np.full(len(t), r), seg, mat)


def peint_(o, C, lu=.0):
    """Couleur par sommet pour la matiere « nacre »."""
    n = len(o.data.vertices)
    C = np.broadcast_to(np.asarray(C, float), (n, 3))
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), np.broadcast_to(np.asarray(lu, float).reshape(-1, 1), (n, 1))], 1).astype(np.float32))
    return o


def brins(L, mat="nacre", m=3, n=14, creux=.35, bruit_=.12, seed=0, lu=0.0):
    """Beaucoup de brins plats en un seul maillage. L : (points 3D, largeur, couleur du pied, couleur de la pointe)."""
    g = rg(seed)
    V, F, C, b = [], [], [], 0
    for pts, w, c0, c1 in L:
        P = spline(np.asarray(pts, float), n) if len(pts) > 2 else np.linspace(pts[0], pts[1], n)
        T_, N, B_ = repere(P)
        vue_ = np.array((0, -1., 0))                        # la face large regarde la camera
        S_ = np.cross(T_, vue_ + g.normal(size=3) * .35)
        S_ /= np.linalg.norm(S_, axis=1)[:, None] + 1e-6
        U = np.cross(S_, T_)
        t = np.linspace(0, 1, n)
        W = w * np.clip(np.minimum(1, t * 6 + .45) * (1 - t ** 3) + .03, 0, 1)
        k = 1 + g.normal() * bruit_
        for j in range(m):
            s = j / (m - 1) * 2 - 1
            V.append(P + S_ * (W * s)[:, None] + U * (W * creux * (abs(s) - .5))[:, None])
            c = (np.asarray(c0) + (np.asarray(c1) - np.asarray(c0)) * t[:, None]) * k * (1 - .35 * (abs(s) < .1)) * (1 + .10 * np.sin(t * 31 + g.uniform(0, 6)))[:, None]
            C.append(c)
        for j in range(m - 1):
            F += [(b + j * n + i, b + j * n + i + 1, b + (j + 1) * n + i + 1, b + (j + 1) * n + i) for i in range(n - 1)]
        b += m * n
    o = mesh("brins", np.concatenate(V), F, M[mat])
    return peint_(o, np.concatenate(C), lu)


def ecorce(nom="ecorce", c=(.105, .062, .038), rough=.88, metal=0.0, **kw):
    return matiere(nom, c, rough, metal, **{**dict(lo=.32, hi=2.0, trame=(1, 1, .22), relief=.9, ech_r=.5, creux=.95, ao=5, clair=tuple(np.asarray(c) * 2.9 + .03), ar=1.2), **kw})


def coupe(R, seed, clair, sombre, pas=2.6, n=46, m=120, coeur=None, lu=0.0, mat="bois_c", fentes=4):
    """Bout de tronc scie, face vers +Z : cernes, fentes, aubier. R : rayon par angle."""
    g = rg(seed)
    a = np.arange(m) / m * 2 * PI
    R = np.broadcast_to(np.asarray(R, float), m)
    t = np.linspace(0, 1, n)
    A, Q = np.meshgrid(a, t)
    q = Q * R[None]
    w = bruit(np.cos(A) * Q * 2.2, np.sin(A) * Q * 2.2, 3, seed)
    cerne = .5 + .5 * np.cos((q / pas + w * .55) * 2 * PI)
    cerne = cerne ** .8 * (.75 + .5 * bruit(np.cos(A) * 9, np.sin(A) * 9, 2, seed + 3, z=Q * 3))
    c = np.asarray(sombre) + (np.asarray(clair) - np.asarray(sombre)) * np.clip(.18 + .82 * cerne, 0, 1)[..., None]
    if coeur is not None:
        c = c + (np.asarray(coeur) * (.55 + .6 * cerne[..., None]) - c) * (sstep(.62, .30, Q + .12 * w))[..., None]
    h = .45 * cerne
    for i in range(fentes):
        f, l = g.uniform(0, 2 * PI), g.uniform(.45, .95)
        d = np.abs((A - f - .25 * w + PI) % (2 * PI) - PI) * np.maximum(q, .5)
        k = np.exp(-(d / (.34 + .5 * Q)) ** 2) * sstep(l, l * .6, Q)
        c, h = c * (1 - .85 * k)[..., None], h - 1.4 * k
    c = c * (1 - .72 * sstep(.90, .96, Q))[..., None]
    V = np.stack([np.cos(A) * q, np.sin(A) * q, h], -1).reshape(-1, 3)
    F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)]
    return peint_(mesh("coupe", V, F, M[mat]), c.reshape(-1, 3), lu)


def rondin(L, r, seed, clair=(.80, .55, .30), sombre=(.40, .22, .10), mat="ecorce", coeur=None, relief_=1.0, fin=1.0, lu=0.0, n=100, m=120, courbe=0.0, bouts=(1, 1)):
    """Buche centree sur l'origine, le long de Z : ecorce crevassee, deux coupes franches."""
    a = np.arange(m) / m * 2 * PI
    z = np.linspace(-L / 2, L / 2, n)
    A, Z = np.meshgrid(a, z)
    R = r * (1 + (fin - 1) * (Z / L + .5)) * (1 + .07 * bruit(np.cos(A) * 1.1, np.sin(A) * 1.1, 2, seed, z=Z / 60))
    k = bruit(np.cos(A) * r / 5.5, np.sin(A) * r / 5.5, 4, seed + 5, ridged=True, z=Z / 19)
    R = R + relief_ * (4.2 * (.60 - np.clip(k, 0, 1)) + .7 * bruit(np.cos(A) * r / 2, np.sin(A) * r / 2, 3, seed + 8, z=Z / 4))
    dx = courbe * (Z / L * 2) ** 2
    V = np.stack([np.cos(A) * R + dx, np.sin(A) * R, Z], -1).reshape(-1, 3)
    F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)]
    o = [mesh("rondin", V, F, M[mat])]
    for s, i in ((1, n - 1), (-1, 0)):
        if bouts[0 if s > 0 else 1]:
            c = coupe(R[i] * .985 if s > 0 else (R[i] * .985)[::-1][np.r_[m - 1, 0:m - 1]], seed + s + 3, clair, sombre, coeur=coeur, lu=lu, m=m)
            place(c, (0, 0, 0), (0 if s > 0 else 180, 0, 0))
            if s < 0:
                pass
            o.append(place(c, (courbe, 0, s * (L / 2 - .4))))
        else:
            o.append(place(ico(3, M[mat]), (courbe, 0, s * (L / 2 - 1)), (0, 0, 0), (r * .96, r * .96, 1.5)))
    return o


def grandit(v, e, a, seed=4, o=3):
    return bruit_v(v, e, a, seed, o).astype(np.float32)


def grille(v):
    return np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)


def sur_roche(o, d):
    """Point de la surface d'un objet convexe dans la direction d, et sa normale."""
    P, N = getV(o), getN(o)
    d = np.asarray(d, float) / np.linalg.norm(d)
    c = P.mean(0)
    q = (P - c) / (np.linalg.norm(P - c, axis=1)[:, None] + 1e-6)
    i = int((q @ d).argmax())
    return P[i].copy(), N[i].copy()


def tas(R, H_, seed, mat, e=.55, onde=1.2, n=90, m=180, ecr=.8):
    """Petit tas de matiere en poudre, pose sur z = 0."""
    t, a = np.linspace(0, 1, n), np.arange(m) / m * 2 * PI
    Q, A = np.meshgrid(t, a, indexing="ij")
    b = 1 + .16 * bruit(np.cos(A) * 1.3, np.sin(A) * 1.3, 3, seed)
    x, y = np.cos(A) * Q * R * b, np.sin(A) * Q * R * b * ecr
    z = H_ * (1 - Q ** (1.15 + e)) ** 1.05 + onde * bruit(x / 9, y / 9, 4, seed + 2) * sstep(1, .7, Q) + .5 * onde * np.sin(Q * 24 + 3 * bruit(x / 20, y / 20, 2, seed + 4)) * sstep(.05, .4, Q) * sstep(1, .8, Q)
    V = np.stack([x, y, z], -1).reshape(-1, 3)
    F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)]
    o = mesh("tas", V, F, M[mat])
    o.data.flip_normals()
    return o


# ================================================================== Matieres premieres
@cle("bois")
def bois_t():
    """Trois buches liees, coupes claires."""
    base()
    ecorce("ecorce", (.120, .062, .032), lo=.22, hi=2.4)
    nacre("bois_c", 1.0, .75)
    matiere("chanvre", (.46, .34, .17), .85, relief=.5, ech=.3, ao=3)
    o = []
    for i, (x, z, r) in enumerate(((-15, -13, 15.5), (16, -13, 14.5), (0, 13.5, 15.5))):
        k = rondin(74, r, 11 + i * 7, (.86, .60, .31), (.42, .21, .085), courbe=1.5 - i)
        pose(k, (0, 0, 0), (90, 0, i * 3 - 3))
        o += pose(k, (x, [0, 3, -4][i], z))
    for y in (-10, 14):
        P = np.array([(-31, y, -14), (-21, y, 8), (-9, y, 28), (8, y, 28.5), (21, y, 8), (31, y, -14), (20, y, -28.5), (0, y, -27.5), (-20, y, -29), (-31, y, -14)], float)
        o += corde(P, 1.9, "chanvre")
    o += corde([(9, -11.5, 28), (16, -16, 33), (24, -15, 26), (30, -18, 18)], 1.5, "chanvre")
    tr(o, ((0, 2, 0), (0, 0, -33), 1.0), ((0, 0, 1), (14, 0, 0), 1.0), ((0, 0, 0), (0, -9, 0), .94))
    vue(52, 32)
    P_("bois", o, (.42, .62, .30), 3, d=(.70, .80, .95), amb=(.12, .125, .11), k=1.7, expo=1.35, av=au_sol(-.72))


@cle("boisfer")
def boisfer():
    """Une seule grosse bille noire, le coeur rougeoie comme une forge, une entaille de hache."""
    base()
    ecorce("ecorce", (.060, .072, .098), .46, .6, lo=.35, hi=2.4, clair=(.55, .66, .82))
    nacre("bois_c", 1.4, .34)
    k = rondin(92, 25, 31, (.60, .64, .72), (.13, .145, .19), coeur=(1.0, .33, .07), relief_=1.25, lu=.05)
    b = rondin(26, 9, 47, (.60, .64, .72), (.13, .145, .19), coeur=(1.0, .33, .07), bouts=(1, 0))
    pose(b, (25, -5, -8), (0, 66, -12))
    o = k + b
    tr(o, ((0, 0, 0), (68, 0, 0), 1.0), ((0, 0, 0), (0, 0, 36), 1), ((-2, 0, -1), (0, 33, 0), .98))
    vue(52, 32)
    c = pt((0, 0, 46), ((0, 0, 0), (68, 0, 0), 1.0), ((0, 0, 0), (0, 0, 36), 1), ((-2, 0, -1), (0, 33, 0), .98))

    def ap(T):
        halo(T, c, .24, (1.3, .30, .05), .45, 1.5)
        etincelles(T, 16, c, .55, FEU, 4, 100, .9, .005, .03, 1.8)
    P_("boisfer", o, (.30, .46, .62), 5, g=(.55, .75, 1), kg=8, d=(1, .60, .35), kd=6, amb=(.10, .12, .16), expo=1.5, ap=ap)


@cle("resine")
def resine():
    """Larme d'ambre qui coule le long d'une ecorce fendue."""
    base()
    ecorce("ecorce", (.105, .058, .036))
    nacre("bois_c", 1.0, .75)
    gemme("ambre", (.36, .060, .0), (1.0, .36, .015), (1, .84, .36), 1.25, .05, .05, .55)
    o = rondin(120, 27, 71, relief_=1.5)
    v = Vol((-26, -48, -52), (26, -8, 46), .6)
    g = v.new()
    g.add(limb([(-13, -18, 40), (-10, -22, 26), (-5, -25, 12), (-2, -27, -4)], [2.2, 3.6, 5.0, 8.0], 30))       # deux rigoles qui se rejoignent
    g.add(limb([(12, -18, 34), (10, -22, 22), (5, -26, 8), (1, -27, -4)], [2.0, 3.0, 4.6, 7.0], 30), 4)
    g.add(ell((-1, -30, -17), (13.5, 12, 15.5)), 8)
    g.add(limb([(-1, -33, -28), (-1, -35, -40)], [5.0, 1.6], 10), 6)
    g.add(ell((-1, -35.5, -45), (4.6, 4.4, 5.6)), 2.5)
    o.append(v.mesh((g.D + grandit(v, 12, .7)).astype(np.float32), M["ambre"], 40000))
    TR = (((0, 22, 0), (0, 0, 0), 1), ((-5, 0, 4), (0, 22, 0), 1.08))
    tr(o, *TR)
    vue(50, 32)
    c = pt((-1, -34, -15), *TR)

    def ap(T):
        halo(T, c, .42, (1.3, .52, .05), .42, 1.6)
        halo(T, c + (-.09, .12), .045, (3, 2.4, 1.4), .9, 1.2)
        poussiere(T, 14, (2.0, 1.1, .3), 4, (-.9, .9, -.9, .9))
    P_("resine", o, (.30, .52, .42), 8, cle=(1, .95, .84), g=(1, .62, .2), d=(.45, .85, .75), expo=1.35, ap=ap, sat=1.2)


@cle("fibre")
def fibre():
    """Gerbe d'herbes longues, nouee en son milieu."""
    base()
    nacre("nacre", 1.0, .6)
    matiere("chanvre", (.46, .33, .16), .85, relief=.5, ech=.3, ao=3)
    g = rg(7)
    L = []
    for i in range(210):
        a, q = g.uniform(0, 2 * PI), g.random() ** .5
        x, y = math.cos(a) * q, math.sin(a) * q
        ev, l = g.uniform(.6, 1.15), g.uniform(48, 64)
        bas = (x * 16 * ev, y * 12 - 1, -g.uniform(32, 44))
        L.append(([bas, (x * 9, y * 8, -16), (x * 6.6, y * 6.6, 0), (x * 13, y * 10, 20), (x * 30 * ev + g.normal() * 4, y * 20 - 3, l - 8 * q)], g.uniform(1.0, 1.9),
                  np.array((.30, .36, .10)) * g.uniform(.6, 1.1), np.array((.62, .72, .22) if i % 4 else (.80, .70, .34)) * g.uniform(.7, 1.15)))
    o = [brins(L, seed=3)]
    o.append(pose([tours(7.4, 4.3, 1.5, "chanvre")], (0, 0, -6.5))[0])
    o += corde([(5, -7.4, -2), (10, -12, -7), (9, -13, -17), (14, -14, -26)], 1.15, "chanvre")
    o += corde([(3, -8, -2), (1, -13, -8), (-4, -14, -18)], 1.15, "chanvre")
    tr(o, ((0, 0, -4), (0, 0, 0), 1.0), ((0, 0, 0), (0, 36, 0), .98))
    vue(52, 32)
    P_("fibre", o, (.20, .42, .50), 9, cle=(1, .96, .80), g=(.75, 1, .35), d=(.5, .85, .9), expo=1.45)


@cle("pierre")
def pierre_t():
    """Un beau bloc brut et deux eclats."""
    base()
    pierre_("roc", (.190, .186, .196), hi=1.5, patine=(.10, .13, .035), seuil=.52)
    o = [place(rock(23, (74, 62, 62), 19, 6, .52, .88, .012, .045, M["roc"]), (-3, 4, 6), (10, 20, 15))]
    o.append(place(rock(41, (36, 32, 30), 15, 5, .52, .88, .012, .05, M["roc"]), (27, -20, -24), (20, 0, 40)))
    o.append(place(rock(57, (24, 22, 19), 14, 5, .52, .88, .012, .05, M["roc"]), (-31, -20, -28), (0, 30, 10)))
    tr(o, ((0, 0, 1), (0, 0, 0), 1.14))
    vue(52, 32, 9)
    P_("pierre", o, (.62, .44, .28), 11, cle=(1, .95, .86), kc=3.8, g=(1, .82, .55), d=(.55, .75, 1), k=1.6, expo=1.25, av=au_sol(-.66, .85))


@cle("silex")
def silex():
    """Grande lame de silex noir, retouchee sur ses bords, talon de craie ; deux eclats."""
    base()
    matiere("noir", (.022, .027, .040), .13, .0, lo=.45, hi=2.0, vernis=.9, clair=(.34, .44, .60), relief=.08, ar=.7, creux=.5, ao=5)
    matiere("craie", (.460, .400, .300), .9, relief=.8, ech_r=.7, creux=.9, ao=6)

    def une(P, h, seed, talon=None, n=13):
        P = lisse2(P, 90, True)
        v = Vol((P[:, 0].min() - 3, -h - 4, P[:, 1].min() - 3), (P[:, 0].max() + 3, h + 4, P[:, 1].max() + 3), .5)
        d = poly(v, P)
        g = rg(seed)
        a = v.Z - .06 * v.X - .5 + 1.0 * np.sin(v.X * .13 + seed)                             # l'arete mediane, un peu tordue
        e = np.minimum(h - .30 * h / 6 * np.abs(a) * (1 + .25 * (a > 0)), .15 - .62 * d)
        D = np.maximum(d, np.abs(v.Y) - e).astype(np.float32)
        k = v.new()
        k.D = D
        for i in range(n):                                  # retouches : petites coquilles le long du tranchant
            q = P[int(i / n * 90 + g.integers(4)) % 90]
            r = g.uniform(3.6, 6.8)
            k.sub(ell((q[0] * .985, -r * .62 - 1.2, q[1] * .92), (r, r * .8, r)), .05)
        o = []
        D = k.D
        if talon is not None:
            t = v.X - talon + 2.2 * np.sin(v.Z * .5) + grandit(v, 5, 2.6, 5)
            o.append(v.mesh(np.maximum(D - .9, t).astype(np.float32), M["craie"], 24000))
            D = np.maximum(D, -t - .2)
        m = v.mesh(D.astype(np.float32), M["noir"], 50000)
        m.data.set_sharp_from_angle(angle=math.radians(17))
        return o + [m]
    o = tr(une([(-52, -2), (-46, -15), (-24, -19), (6, -16), (34, -8), (54, 2), (32, 10), (4, 16), (-26, 18), (-46, 12)], 8.5, 3, -36), ((0, 0, 0), (-16, 0, 0), 1), ((-1, 0, 6), (0, -43, 0), 1.03))
    o += tr(une([(-15, -3), (-4, -9), (13, -4), (17, 4), (2, 8), (-12, 6)], 4.0, 7, None, 6), ((0, 0, 0), (-28, 0, 0), 1), ((27, -8, -31), (0, 22, 0), 1.05))
    o += tr(une([(-10, -3), (0, -6), (10, 0), (3, 6), (-8, 4)], 3.2, 12, None, 5), ((0, 0, 0), (24, 0, 0), 1), ((-30, -4, 24), (0, -70, 0), 1.1))
    vue(52, 32)

    def ap(T):
        etoile(T, pt((37, -2, 41)), .12, (2.2, 2.2, 2.1), .8, 20)
    P_("silex", o, (.86, .56, .28), 13, cle=(1, .97, .92), kc=4.4, g=(1, .75, .45), kg=9, d=(.65, .82, 1), kd=10, k=2.0, expo=1.5, ap=ap)


@cle("argile")
def argile():
    """Motte d'argile humide entamee par une mirette : fil de metal, manche de buis."""
    base()
    matiere("glaise", (.290, .118, .072), .36, vernis=.6, lo=.55, hi=1.5, relief=.35, ech_r=.35, creux=.9, ao=9, clair=(.64, .37, .25), sombre=(.05, .015, .012), arete=.5)
    bois("wood", (.330, .170, .060))
    acier("fer", (.30, .31, .34), .25)
    v = Vol((-50, -40, -36), (50, 40, 44), .7)
    g = v.new()
    g.add(ell((0, 6, -6), (43, 29, 26)))
    g.add(ell((-13, 8, 15), (27, 23, 21)), 10)
    for x, z, a in ((-30, 30, -34), (-19, 34, -18), (-7, 34, -3)):                           # trois doigts
        p, u = np.array((x, -5, z)), np.array((math.sin(math.radians(a)), 0, -math.cos(math.radians(a))))
        g.sub(limb([tuple(p), tuple(p + u * 13 + (0, -9, 0)), tuple(p + u * 27 + (0, -13, 0))], [4.6, 5.0, 3.6], 14), 2.0)
    s = limb([(-14, -28, -19), (8, -27, -9), (32, -14, 4)], [8.5, 8.8, 9.5], 20)                # la saignee de la mirette
    g.sub(s, 1.0)
    D = np.maximum(g.D + grandit(v, 13, 2.0) + grandit(v, 4, .6, 9), -28 - v.Z)
    o = [v.mesh(D.astype(np.float32), M["glaise"], 80000)]
    a = np.linspace(0, 2 * PI * 1.6, 70)                                                     # le copeau roule
    q = 3.0 + a * .95
    c = ruban([(-22 - math.cos(t) * r, -31, -20 + math.sin(t) * r) for t, r in zip(a, q)], np.full(8, 7.0), "glaise", None, .1, .04, 70, 7, 2.4, 3, ax=(0, 1, 0))
    o.append(c)
    m = [H.limb([(0, 0, 0), (0, 0, 14), (0, 0, 34), (0, 0, 50)], [2.2, 3.4, 3.0, 2.0], "wood", 14, 30, .25), place(bague(-2, 2.5, 3.0, "fer"), (0, 0, 0))]
    b = [(math.sin(t) * 8.6, 0, -11 - math.cos(t) * 9.5) for t in np.linspace(.35, 2 * PI - .35, 22)]
    m.append(tu([(1.4, 0, -2)] + b[::-1][:1] + b[::-1] + [(-1.4, 0, -2)], np.full(25, .85), 8, "fer", 70))
    o += pose(m, (17, -32, 4), (18, 52, 0), 1.05)
    tr(o, ((0, 0, -3), (0, 0, 0), 1.02))
    vue(52, 32, 10)
    P_("argile", o, (.26, .52, .50), 15, cle=(1, .96, .90), kc=3.3, g=(1, .70, .5), d=(.55, .9, 1), kd=8, k=1.6, expo=1.15, av=au_sol(-.62, .85))


@cle("sable")
def sable():
    """Tas de sable blond et sa pelle de bois."""
    base()
    mk("grain", (.560, .350, .135), .95, lo=.62, hi=1.35, edge=.3, bump=.9, bump_scale=2.2, ao=12, cavity=.7)
    bois("wood", (.200, .100, .045))
    acier("fer", (.150, .155, .175), .42)
    o = [tas(52, 42, 4, "grain", .15, 2.2)]
    g = rg(4)
    a, q = g.uniform(0, 2 * PI, 900), 50 * (1 + g.exponential(.10, 900))
    o.append(grains(np.stack([np.cos(a) * q, np.sin(a) * q * .8, 0 * a + .6], 1), g.uniform(.5, 1.3, 900), "grain", 5))
    v = Vol((-14, -12, -26), (14, 14, 26), .5)              # pelle : gouttiere de bois
    r = np.hypot(v.X, v.Y - 2)
    D = np.maximum(np.maximum(r - 12, 9.6 - r), np.maximum(-v.Y - 1 - .02 * v.X ** 2 * (v.Z < 0), np.abs(v.Z) - 21))
    D = np.minimum(D, np.maximum(r - 12, np.maximum(-v.Y - 1, np.abs(v.Z - 19.5) - 2.2)))
    s = [v.mesh((D + grandit(v, 6, .5)).astype(np.float32), M["wood"], 14000), H.limb([(0, 5, 20), (0, 5, 34), (0, 3, 50)], [2.8, 2.6, 3.4], "wood", 14, 24, .3), place(bague(22, 3.6, 1.6, "fer"), (0, 5, 0))]
    w = np.maximum(np.maximum(r - 9.7, np.abs(v.Z + 1.5) - 19 + .4 * np.abs(v.X)), -v.Y - 3.2 + .035 * v.X ** 2 + .010 * v.Z ** 2 + grandit(v, 7, 1.0, 8))
    s.append(v.mesh(w.astype(np.float32), M["grain"], 14000))
    pose(s, (0, 0, 0), (0, 0, 24))
    o += pose(s, (13, -26, 32), (-38, 42, 0), 1.05)
    tr(o, ((-3, 0, -29), (0, 0, 0), .98))
    vue(52, 32, 14)
    P_("sable", o, (.24, .40, .66), 17, cle=(1, .96, .84), kc=3.2, g=(1, .80, .45), d=(.55, .75, 1), k=1.6, expo=1.1, av=au_sol(-.60, .9))


@cle("charbon")
def charbon():
    """Morceaux de houille luisants ; dans un seul, la braise a pris."""
    base()
    matiere("houille", (.0075, .0080, .0105), .24, 0, lo=.4, hi=2.2, vernis=.8, clair=(.12, .15, .20), relief=.35, ech_r=.5, creux=.8, ao=8, ar=.8)
    lave("prise", (.020, .016, .017), (1, .24, .02), .075, .070, 8, .4, 0, 2.0, 1.0, .55)
    o = []
    for i, (c, s, r, m) in enumerate((((-2, 6, 13), (62, 52, 50), (10, 40, 0), "houille"), ((-26, -12, -18), (46, 40, 38), (0, 20, 60), "houille"), ((23, -15, -16), (46, 40, 40), (30, 0, 20), "prise"), ((-2, -32, -30), (24, 22, 19), (0, 0, 40), "houille"))):
        k = rock(83 + i * 5, s, 30, 6, .50, .86, .004, .02, M[m])
        k.data.set_sharp_from_angle(angle=math.radians(24))
        o.append(place(k, c, r))
    tr(o, ((0, 0, 1), (0, 0, 0), 1.04))
    vue(52, 32, 10)
    c = pt((23, -30, -17))

    def ap(T):
        halo(T, c, .30, (1.3, .32, .04), .5, 1.5)
        etincelles(T, 26, c, .8, FEU, 4, 95, .7, .0055, .035, 2.2)
    P_("charbon", o, (.72, .34, .20), 19, cle=(1, .96, .92), kc=3.6, g=(1, .55, .25), kg=9, d=(.60, .80, 1), kd=10, k=2.6, expo=1.15, av=au_sol(-.68, .85), ap=ap)


# ------------------------------------------------------------------ metaux
def metaux():
    """Les matieres des cinq rangs, sous le meme nom partout : cuivre, fer, lune, etoile (et leurs tranchants)."""
    matiere("cuivre", (.500, .118, .046), .32, 1.0, lo=.45, hi=1.5, clair=(1, .50, .28), sombre=(.040, .010, .007), creux=.92, ao=5, rayures=.35, relief=.28, ech=.09, patine=(.045, .260, .205), seuil=.34)
    matiere("cuivre_f", (.840, .330, .170), .24, 1.0, lo=.6, hi=1.4, clair=(1, .72, .52), creux=.6, ao=3, rayures=.4, relief=.2)
    ferre("fer", (.120, .140, .180), .34, lo=.45, hi=1.9, clair=(.66, .74, .86), patine=(.170, .065, .026), seuil=.22, ao=6)
    ferre("fer_f", (.400, .440, .520), .24, lo=.6, hi=1.5, clair=(.92, .96, 1.0), ao=3)
    argente("lune", (.360, .480, .740), .20, lo=.50, hi=1.6, clair=(.86, .95, 1.0), sombre=(.014, .030, .090), ao=5)
    argente("lune_f", (.660, .800, 1.00), .14, lo=.7, hi=1.4, clair=(1, 1, 1), ao=3)
    lumi("lueur_l", (.32, .66, 1.0), 2.0)
    dore("etoile", (.860, .700, .400), .22, lo=.60, hi=1.35, clair=(1, .97, .84), sombre=(.16, .065, .012), ao=5, emis=.10)
    dore("etoile_f", (1.00, .930, .740), .16, lo=.8, hi=1.2, clair=(1, 1, .95), ao=3, emis=.34)
    lumi("lueur_e", (1.0, .74, .26), 2.6)
    dore("or", (.62, .32, .075), .28)


def seme(o, D_, f):
    """Pose f(point, normale, i) aux endroits de la roche qui regardent les directions D_."""
    out = []
    for i, d in enumerate(D_):
        p, n = sur_roche(o, d)
        out += f(p, n, i)
    return out


def gangue(seed, s=(84, 66, 72), mat="roc", cuts=18):
    return place(rock(seed, s, cuts, 6, .54, .90, .015, .05, M[mat]), (0, 0, 0), (12, 0, 24))


DIRS = [(-.15, -1, .15), (.55, -.9, .35), (-.62, -.75, .40), (.18, -.8, .75), (.40, -1, -.35), (-.45, -.9, -.32), (-.30, -.45, .95), (.90, -.4, .10), (.62, -.35, .85), (-.95, -.25, .05), (.02, -.9, -.70)]


@cle("m_cuivre")
def m_cuivre():
    """Pepites de cuivre natif soudees a la roche, vert-de-gris dans les creux."""
    base()
    metaux()
    pierre_("roc", (.120, .112, .122), patine=(.040, .230, .185), seuil=.46)
    matiere("natif", (.560, .130, .045), .30, 1.0, lo=.5, hi=1.5, clair=(1, .54, .30), sombre=(.012, .110, .085), creux=1.0, ao=8, relief=.5, ech_r=.5, patine=(.045, .300, .235), seuil=.30, ar=1.0)
    r = gangue(105)
    v = Vol((-52, -46, -46), (52, 30, 50), .75)
    g, n = v.new(), rg(6)
    for i, d in enumerate(DIRS[:7]):
        p, u = sur_roche(r, d)
        for j in range(6 if i < 4 else 4):
            q = n.normal(size=3) * (7.5 if i < 4 else 4.5)
            q -= u * (q @ u) * .8
            s = n.uniform(4.0, 9.5) * (1.1 if i < 4 else .8)
            g.add(ell(tuple(p + q + u * n.uniform(-1, 3)), (s, s * .85, s * n.uniform(.7, 1.2))), 2.2 if j else 0)
    D = g.D + grandit(v, 5, 1.6, 3) + 1.4 * np.maximum(0, grandit(v, 2.6, 1.4, 7))
    o = [r, v.mesh(D.astype(np.float32), M["natif"], 90000)]
    tr(o, ((0, 0, 0), (0, 0, 0), 1.05))
    vue(52, 32, 6)
    P_("m_cuivre", o, (.16, .52, .48), 21, cle=(1, .94, .88), kc=3.2, g=(1, .62, .40), d=(.40, 1, .85), kd=7, k=1.5, expo=1.15)


@cle("m_fer")
def m_fer():
    """Roche rouillee ou poussent des cubes gris-bleu."""
    base()
    metaux()
    pierre_("roc", (.150, .085, .062), patine=(.330, .105, .028), seuil=.55)
    ferre("cube", (.230, .260, .320), .26, lo=.5, hi=1.7, clair=(.80, .88, 1.0), patine=(.30, .095, .028), seuil=.30, ao=6)
    r = gangue(131, (80, 64, 66), cuts=22)
    g = rg(3)

    def cubes(p, n, i):
        k = []
        for j in range(3 if i < 6 else 2):
            s = g.uniform(11, 20) * (1 if j == 0 else .62)
            q = g.normal(size=3) * 7 * (j > 0)
            b = block(s, s, s, int(g.integers(999)), M["cube"], 7, .35)
            place(b, (0, 0, -s / 2), (0, 0, 0))
            k.append(place(b, tuple(p + q - n * (q @ n) + n * s * .12), tuple(g.uniform(0, 90, 3))))
        return k
    o = [r] + seme(r, DIRS[:9], cubes)
    tr(o, ((0, 0, 0), (0, 0, 0), 1.02))
    vue(52, 32, 8)
    P_("m_fer", o, (.36, .46, .66), 23, cle=(1, .95, .88), kc=3.8, g=(1, .55, .28), d=(.55, .76, 1), kd=8, k=1.5, expo=1.5)


@cle("m_lune")
def m_lune():
    """Roche bleu nuit herissee de griffes d'argent pale, courbes comme des quartiers de lune."""
    base()
    metaux()
    lave("roc", (.040, .048, .075), (.38, .68, 1.0), .034, .030, 4, .7, 0, 4.0, 1.2, .6)
    r = gangue(158, (80, 60, 54), cuts=20)
    pose([r], (0, 0, -14))
    g = rg(8)
    o = [r]
    for i, (x, z, l, a) in enumerate(((-2, 0, 58, -6), (-15, -4, 48, -36), (14, -2, 50, 30), (22, -14, 36, 62), (-23, -16, 34, -68), (5, -12, 33, 12), (-9, -18, 28, -28), (15, -22, 27, 46))):
        t = np.linspace(0, 1, 40)
        s = 1 if a >= 0 else -1
        b = np.radians(a - s * 26 + s * 62 * t)             # la pointe se recourbe vers l'exterieur
        P = np.cumsum(np.stack([np.sin(b), 0 * t, np.cos(b)], 1), 0) * l / 40
        w = l * .135 * np.clip(1 - t, 0, 1) ** .62 + .05
        k = tu(P, w, 4, "lune_f" if i % 3 == 0 else "lune", lisse=False)
        V_ = getV(k)
        V_[:, 1] *= .62
        setV(k, V_)
        k.data.set_sharp_from_angle(angle=math.radians(30))
        o.append(place(k, (x, -12 - 11 * (i > 4), z - 8), (g.uniform(4, 14), 0, 0)))
    tr(o, ((0, 0, -3), (0, 0, 0), 1.03))
    vue(52, 32, 6)

    def ap(T):
        halo(T, (-.02, -.05), .55, (.10, .28, .75), .35, 1.6)
        etoile(T, (-.12, .80), .10, (1.3, 1.9, 2.6), .8, 10)
        etoile(T, (.62, .42), .07, (1.3, 1.9, 2.6), .8, 10)
    P_("m_lune", o, (.20, .34, .86), 25, cle=(.95, .98, 1), kc=3.2, g=(.45, .70, 1), kg=6, d=(.70, .85, 1), kd=6, amb=(.085, .11, .19), k=1.35, expo=1.15, ap=ap, kgl=.6, kdl=.6)


@cle("m_etoile")
def m_etoile():
    """Eclat tombe du ciel : croute noire, coeur d'or blanc en aiguilles."""
    base()
    metaux()
    lave("roc", (.028, .022, .028), (1, .66, .20), .040, .045, 9, .55, .2, 7.0, 1.3, .6)
    gemme("astre", (.62, .28, .02), (1.0, .72, .24), (1, 1, .86), 2.6, .06, .05, .35)
    r = gangue(177, (74, 60, 62), cuts=16)
    g = rg(5)

    def aigs(p, n, i):
        k = []
        for j in range(5 if i < 5 else 3):
            u = n + g.normal(size=3) * .42
            l = g.uniform(16, 34) * (1.05 if i < 5 else .75) * (1.15 if j == 0 else .75)
            k.append(vers(cristal((0, 0, 0), l * .16, l, (0, 0, g.uniform(0, 60)), 5, "astre"), tuple(p - n * 4), u))
        return k
    o = [r] + seme(r, DIRS[:8], aigs)
    tr(o, ((0, 0, -1), (0, 0, 0), .92))
    vue(52, 32, 6)

    def av(T):
        rayons(T, (0, .05), (1.5, .95, .34), .8, 6, 5, 1.0)

    def ap(T):
        halo(T, (.0, .06), .42, (1.4, .85, .25), .32, 1.6)
        etoile(T, (-.20, .30), .15, (2.6, 2.2, 1.4), .8, 14)
        etoile(T, (.36, .10), .09, (2.6, 2.2, 1.4), .8, 14)
    P_("m_etoile", o, (.44, .30, .86), 27, cle=(1, .97, .90), kc=3.4, g=(1, .76, .34), kg=8, d=(.72, .62, 1), kd=8, k=1.4, expo=1.3, av=av, ap=ap)


@cle("gemme")
def gemme_t():
    """Un gros cristal rose violet, jamais taille, encore pris dans sa pierre."""
    base()
    pierre_("roc", (.130, .115, .135))
    gemme("rose", (.075, .000, .085), (.62, .012, .34), (1, .50, .86), 1.05, .05, .05, .75)
    o = [place(taille(82, 21, 5, "rose"), (1, 0, 13), (8, 16, 10)), place(taille(50, 13, 9, "rose"), (-22, -4, -6), (6, -30, 40)), place(taille(40, 11, 14, "rose"), (24, -9, -12), (12, 44, 20)), place(taille(26, 7.5, 21, "rose"), (-5, -22, -17), (28, -8, 0))]
    g = rg(4)
    for i in range(13):
        a = i * 2 * PI / 13
        s = g.uniform(17, 30)
        o.append(place(rock(200 + i, (s, s * .9, s * .8), 15, 4, .5, .90, .02, .05, M["roc"]), (math.cos(a) * g.uniform(20, 35), math.sin(a) * 15 - 5, -33 + g.normal() * 3), tuple(g.uniform(0, 360, 3))))
    tr(o, ((0, 0, -1), (0, 0, 0), 1.0))
    vue(52, 32, 6)
    point((0, -34, -6), (1, .15, .65), 10, 6)
    c = pt((2, -10, 18))

    def ap(T):
        halo(T, c, .36, (1.0, .06, .55), .22, 1.6)
        etoile(T, pt((-9, -20, 34)), .12, (2.6, 1.9, 2.5), .8, 12)
    P_("gemme", o, (.20, .42, .72), 29, cle=(1, .96, .98), kc=3.2, g=(1, .30, .72), kg=6, d=(.55, .75, 1), kd=6, k=1.5, expo=1.0, spp=80, ap=ap)


# ------------------------------------------------------------------ lingots
def lingot(mat, seed=0, L=58, W=25, H_=16, signe=None, lu=None):
    """Lingot coule : flancs en biais, cuvette, poincon."""
    v = Vol((-L / 2 - 3, -W / 2 - 3, -3), (L / 2 + 3, W / 2 + 3, H_ + 3), .5)
    dx, dy = np.abs(v.X) - (L / 2 - v.Z * .34), np.abs(v.Y) - (W / 2 - v.Z * .34)
    D = smax(smax(B(v, dx), B(v, dy), 5), B(v, np.maximum(v.Z - H_, -v.Z)), 3.2) * .94
    cu = np.maximum(np.maximum(dx + 4.2, dy + 4.2), H_ - 1.7 - v.Z)
    D = smax(D, -B(v, cu), .8)
    D = D + grandit(v, 9, .9, seed + 2) + grandit(v, 3, .22, seed + 5)
    o = []
    if signe is not None:
        s = signe(v.X, v.Y)
        D = np.maximum(D, -np.maximum(B(v, s), B(v, H_ - 4.0 - v.Z)))
        if lu:
            o.append(v.mesh(np.maximum(B(v, s + .3), np.abs(B(v, v.Z) - (H_ - 4.2)) - .8).astype(np.float32), M[lu], 3000))
    return [v.mesh(D.astype(np.float32), M[mat], 24000)] + o


def s_lune(x, y):
    return np.maximum(np.hypot(x, y) - 6.6, 5.4 - np.hypot(x - 3.4, y))


def s_etoile(x, y, r=7.6, n=8):
    a = np.arctan2(y, x)
    k = np.abs(((a / (2 * PI) * n) % 1) - .5) * 2                # 1 sur les pointes
    pair = np.floor(a / (2 * PI) * n + .5) % 2
    return np.hypot(x, y) - r * (.30 + (.70 - .30 * pair) * k ** 2.6)


@cle("cuivre", "fer", "lune", "etoile")
def lingots(n):
    """Lingots : deux barres rouges, une pile de trois grises, un gros au croissant, un gros a l'etoile."""
    base()
    metaux()
    if n == "cuivre":                                       # deux barres croisees
        a, b = lingot("cuivre", 1, 66, 29, 19), lingot("cuivre", 7, 66, 29, 19)
        tr(a, ((0, 4, -22), (0, 0, 24), 1))
        tr(b, ((2, -3, -3), (2, -3, -36), 1))
        o = tr(a + b, ((0, 0, 5), (0, 0, 0), 1.22))
        vue(50, 32, 32)
        P_(n, o, (.16, .46, .50), 31, cle=(1, .94, .88), kc=3.4, g=(1, .66, .42), d=(.45, .95, .95), k=1.7, expo=1.3, av=au_sol(-.62, .8))
    elif n == "fer":                                        # pile de trois
        o = []
        for i, (x, y, z, r) in enumerate(((-15, 4, -22, 3), (15, 2, -22, -4), (1, -1, -5, 9))):
            o += tr(lingot("fer", 3 + i * 5, 62, 27, 16.5), ((0, 0, 0), (0, 0, 90 + r), 1), ((x, y, z), (0, 0, 0), 1))
        tr(o, ((0, 0, 4), (0, 0, -34), 1.18))
        vue(50, 32, 30)
        P_(n, o, (.62, .36, .22), 33, cle=(1, .97, .93), kc=4.0, g=(1, .62, .36), d=(.60, .80, 1), kd=9, k=1.8, expo=1.45, av=au_sol(-.62, .8))
    else:                                                   # un seul, debout face a nous : le poincon luit
        l = n == "lune"
        o = lingot(n, 11 if l else 17, 72, 40, 19, s_lune if l else s_etoile, "lueur_l" if l else "lueur_e")
        TR = (((0, 0, -10), (0, 0, 0), 1), ((0, 0, 0), (0, 0, -14 if l else 14), 1), ((0, 0, 0), (54 if l else 60, 0, 0), 1), ((0, 0, 0), (0, -30 if l else 30, 0), 1.14))
        tr(o, *TR)
        vue(50, 32, 4)
        c = pt((0, 0, 17), *TR)
        col = (.35, .75, 1.9) if l else (1.9, 1.15, .32)

        def av(T):
            if not l:
                rayons(T, (0, 0), (1.5, 1.0, .36), .8, 7, 5, 1.0)
            halo(T, (0, 0), .80, tuple(np.asarray(col) * .6), .5, 1.6)

        def ap(T):
            halo(T, c, .26, col, .30 if l else .50, 1.5)
            etoile(T, (-.60, .56) if l else (.62, .56), .12, (1.7, 2.2, 2.8) if l else (2.8, 2.4, 1.6), .9, 12)
            poussiere(T, 14, col, 5)
        P_(n, o, (.16, .30, .95) if l else (.46, .28, .80), 35 if l else 37, cle=(.97, .99, 1) if l else (1, .97, .90), kc=1.15 if l else 2.8, g=(.45, .70, 1) if l else (1, .78, .36), kg=6, d=(.72, .88, 1) if l else (.90, .72, 1), kd=6,
           amb=(.09, .12, .19) if l else (.14, .12, .13), k=1.4, expo=1.10 if l else .95, av=av, ap=ap, dc=(.55, -.62, .45) if l else (-.45, -.62, .70))


# ------------------------------------------------------------------ materiaux de construction
@cle("planche")
def planche_t():
    """Trois planches blondes, veinees, clouees."""
    base()
    matiere("bois_x", (.420, .225, .088), .62, lo=.42, hi=1.65, trame=(.12, 1.3, 1.3), ech=.11, relief=.9, ech_r=.9, creux=.95, ao=6, clair=(.86, .62, .34), tint=.8, ar=1.1)
    nacre("bois_c", 1.0, .75)
    acier("fer", (.10, .10, .115), .45)
    o = []
    for i, (l, y, z, r, dx) in enumerate(((96, 13, -13, 7, 0), (92, 0, -4.5, -8, 3), (88, -12, 4, 4, -4))):
        k = block(l, 25, 7.4, 61 + i * 4, M["bois_x"], 20, .7)
        P = getV(k)
        P[:, 2] += .9 * np.sin(P[:, 0] * .05 + i * 2) - .002 * P[:, 1] ** 2 * (1 if i % 2 else -1)
        for q in range(2):                                  # noeuds du bois
            c = rg(i * 9 + q).uniform((-30, -7), (30, 7))
            d = np.hypot((P[:, 0] - c[0]) * .6, P[:, 1] - c[1])
            P[:, 2] -= .9 * np.exp(-(d / 2.4) ** 2) * np.sign(P[:, 2] - 3.7)
        setV(k, P)
        g = [k]
        for x in (-l / 2 + 8, l / 2 - 8):
            for w in (-6, 6):
                g.append(place(lathe([(2.1, 0), (2.0, .8), (1.0, 1.4), (.01, 1.5)], 14, M["fer"]), (x, w, 7.3)))
        o += tr(g, ((dx, y, z), (0, 0, r), 1))
    tr(o, ((0, 0, 0), (0, 0, 33), 1.0))
    vue(50, 32, 48)
    P_("planche", o, (.20, .50, .46), 39, cle=(1, .95, .84), kc=3.3, g=(1, .76, .42), d=(.55, .85, 1), k=1.7, expo=1.3)


@cle("bloc")
def bloc_t():
    """Deux pierres equarries, bord ciselé, coeur a la broche."""
    base()
    pierre_("taille", (.215, .215, .215), hi=1.45, relief=.45, ech_r=.5)
    o = []

    def une(a, b, c, seed):
        v = Vol((-a - 3, -b - 3, -c - 3), (a + 3, b + 3, c + 3), .55)
        D = v.full(box((0, 0, 0), (a, b, c), 1.0))
        q = np.sort(np.stack(np.broadcast_arrays(np.abs(v.X) - a, np.abs(v.Y) - b, np.abs(v.Z) - c)), 0)      # la deuxieme distance : le bord de la face
        k = sstep(-4.4, -5.4, q[1])
        s = (v.X + v.Y) * .55 + v.Z * .85                   # sillons obliques de la broche
        r = np.abs(((s / 4.2 + .25 * grandit(v, 9, 1, seed)) % 1) - .5) * 2
        D = D - k * (.7 - 1.5 * (r > .72) * (r - .72) / .28 + grandit(v, 5, .9, seed + 1)) + grandit(v, 18, 1.0, seed + 3)
        g = v.new()
        g.D = D.astype(np.float32)
        n = rg(seed)
        for _ in range(4):                                  # coins ebreches
            p = np.sign(n.normal(size=3)) * (a, b, c) * np.where(np.arange(3) == n.integers(3), n.uniform(-.7, .7, 3), 1)
            g.sub(ell(tuple(p), tuple(n.uniform(3, 6.5, 3))), 1)
        return [v.mesh(g.D, M["taille"], 60000)]
    o += tr(une(30, 21, 17, 4), ((0, 0, -15), (0, 0, 6), 1))
    o += tr(une(19, 16, 12.5, 9), ((-6, 1, 15.5), (0, 0, -14), 1))
    tr(o, ((0, 0, 2.5), (0, 0, -34), 1.04))
    vue(50, 32, 24)
    P_("bloc", o, (.30, .42, .66), 41, cle=(1, .95, .85), kc=3.8, g=(1, .78, .48), d=(.55, .74, 1), k=1.5, expo=1.2, av=au_sol(-.62, .8))


@cle("brique")
def brique():
    """Briques empilees, une de travers."""
    base()
    matiere("cuite", (.400, .090, .035), .82, lo=.45, hi=1.55, relief=1.0, ech_r=.7, creux=.92, ao=7, clair=(.86, .36, .17), tint=1.2, ar=1.1)
    o = []
    g = rg(3)
    for i, (x, y, z, r) in enumerate(((-19, 0, -26, 0), (19.5, 1, -26, 2), (-19, 0, -10.5, -3), (20, 0, -10.5, 3), (0, -1, 5, -14))):
        k = block(36, 22, 14, 100 + i * 7, M["cuite"], 12, .8)
        set_col(k, "tint", np.full(len(k.data.vertices), g.uniform(.1, .9), np.float32))
        P = getV(k)
        P[:, 2] -= 2.6 * sstep(0, 2.5, 12.5 - np.abs(P[:, 0])) * sstep(0, 2, 6 - np.abs(P[:, 1])) * (P[:, 2] > 9)
        setV(k, P)
        o.append(place(k, (x, y, z), (0, 0, r)))
    tr(o, ((0, 0, 4), (0, 0, 27), 1.14))
    vue(50, 32, 27)
    P_("brique", o, (.18, .46, .50), 43, cle=(1, .95, .86), kc=3.8, g=(1, .62, .36), d=(.5, .85, 1), k=1.6, expo=1.45, av=au_sol(-.66, .85))


@cle("verre")
def verre_t():
    """Carreau de verre ebreche, verdatre sur la tranche."""
    base()
    verre("vitre", (.70, .95, .90), 1.5)
    gemme("tranche", (.02, .30, .26), (.12, .85, .70), (.80, 1, .95), 1.4, .1, .05, .3)
    acier("fer", (.10, .105, .12), .4)
    bois("wood", (.130, .068, .034))
    A_ = [(-30, -38), (30, -38), (30, 14), (22, 17), (19, 27), (9, 26), (4, 38), (-30, 38)]
    o = [relief(A_, .7, "vitre", 1.5, .6, faces=2500, base_=.9)]
    P = [np.array((x, 0, z), float) for x, z in A_ + [A_[0]]]
    for a, b in zip(P, P[1:]):
        o.append(tu([a, a * .5 + b * .5, b], [.95, 1.0, .95], 6, "tranche"))
    e = [relief(q, 1.0, "vitre", 1.2, .5, faces=900, base_=.9) for q in ([(12, 33), (24, 25), (30, 40)], [(27, 21), (39, 22), (33, 33)])]
    for q, k in zip(([(12, 33), (24, 25), (30, 40)], [(27, 21), (39, 22), (33, 33)]), e):
        R = [np.array((x, 0, z), float) for x, z in q + q[:1]]
        o.append(k)
        o += [tu([a, a * .5 + b * .5, b], [.8, .9, .8], 6, "tranche") for a, b in zip(R, R[1:])]
    TR = (((0, 0, -1), (0, 0, 0), .98), ((0, 0, 0), (6, 0, -26), 1), ((0, 0, 0), (0, 13, 0), 1.05))
    tr(o, *TR)
    vue(50, 32)
    lumiere((1, 1, 1), 3.2, (.35, 1, .80), 8, (.6, .85, 1), 8, (.10, .16, .16))
    im = photo_v(o, 72)
    T = Toile()
    fond_objet(T, (.18, .52, .60), 45, 2.0)
    m = im.plein
    T.C = T.C * (1 + .9 * m[..., None]) + m[..., None] * np.array((.010, .085, .075))
    d = X * .82 + Y * .57                                   # reflets en biais, pris dans la vitre
    for x0, w, k in ((-.34, .085, .55), (-.12, .035, .40), (.30, .13, .28)):
        r = sstep(w, w * .75, np.abs(d - x0 + .02 * bruit(X * 2, Y * 2, 2, 5)))
        T.ajoute(r * m * k * (.6 + .5 * np.clip(.5 + bruit(X * 3, Y * 3, 3, 8), 0, 1)), (.75, 1.25, 1.2))
    sujet(T, im, (.6, 2.0, 1.6), (1.1, 1.8, 2.2), 1.2, .5, 1.0)
    etoile(T, pt((4, -1, 38), *TR), .12, (1.9, 2.6, 2.5), .9, 14)
    etoile(T, pt((30, -1, 14), *TR), .08, (1.9, 2.6, 2.5), .9, 14)
    fini(T, "TR_verre")


@cle("corde")
def corde_t():
    """Rouleau de corde, un bout qui pend."""
    base()
    matiere("chanvre", (.430, .285, .125), .85, lo=.42, hi=1.6, relief=.8, ech=.25, ech_r=1.4, trame=(1, 1, .5), ao=4, creux=.95, clair=(.86, .68, .40))
    o = []
    g = rg(4)
    for i in range(5):
        a = np.linspace(0, 2 * PI, 60) + i
        R = 30 + g.normal() * 1.8 + (i % 2) * 2.2
        o += corde(np.stack([np.cos(a) * R + g.normal(), np.sin(a) * R * .96, -16 + i * 7.2 + 1.6 * np.sin(a * 2 + i)], 1), 4.6, "chanvre", lisse=False, pas=5.5)
    o += corde([(22, -23, 14), (30, -30, 4), (34, -34, -14), (26, -42, -26), (8, -48, -27), (-8, -46, -24)], 4.6, "chanvre", pas=5.5)
    for s, r in ((-1, -20), (1, 22)):                       # deux ligatures
        a = np.linspace(0, 2 * PI * 3, 80)
        x, y = math.cos(math.radians(r + 180 if s < 0 else r)) * 31, -abs(math.sin(math.radians(60))) * 0
        o.append(place(tu(np.stack([np.cos(a) * 9.5, np.linspace(-5, 5, 80), np.sin(a) * 21], 1), np.full(80, 1.5), 7, "chanvre"), (s * 31.5, -3, -1.5), (0, 0, 0)))
    tr(o, ((1, 6, 5), (0, 0, 14), .98))
    vue(50, 32, 40)
    P_("corde", o, (.24, .46, .40), 47, cle=(1, .95, .84), kc=3.4, g=(1, .80, .5), d=(.6, .85, 1), k=1.6, expo=1.25, av=au_sol(-.62, .8))


def fleur(c, r, d, coul, coeur, seed=0, n=5, mat="nacre"):
    """Fleur simple : n petales larges, coeur bombe. d : vers ou elle regarde."""
    o = []
    for i in range(n):
        a = i * 360 / n + seed * 13
        k = ruban([(0, 0, 0), (0, -r * .10, r * .45), (0, r * .10, r)], [r * .10, r * .42, r * .52, r * .34, .05], mat, coul, .18, .06, 12, 7, .35, seed + i, (.05, .10), .12)
        o.append(place(k, (0, 0, 0), (0, a, 0)))
    o.append(place(ico(2, M[coeur]), (0, -r * .12, 0), (0, 0, 0), r * .17))
    for k in o:                                             # la face, tournee vers -Y, prend la direction d
        P = getV(k)
        setV(k, np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1))
        vers(k, c, d)
    return o


@cle("lin")
def lin():
    """Botte de lin fleuri, bleu ciel, nouee d'un brin."""
    base()
    nacre("nacre", 1.0, .6)
    matiere("chanvre", (.55, .42, .22), .85, relief=.5, ech=.3, ao=3)
    mk("jaune", (.95, .62, .10), .6, emis=.1)
    g = rg(11)
    L, o = [], []
    for i in range(46):
        a, q = g.uniform(0, 2 * PI), g.random() ** .5
        x, y = math.cos(a) * q, math.sin(a) * q
        t = np.array((x * 36, y * 20 - 5, 32 + g.uniform(-12, 14) - 9 * q))
        P = [(x * 11, y * 8, -50 + g.uniform(0, 5)), (x * 5, y * 5, -22), (x * 6, y * 6, -8), (x * 18, y * 12 - 1, 12), tuple(t)]
        L.append((P, .95, (.36, .40, .13), (.44, .60, .20)))
        for z in g.uniform(.45, .95, 3):                    # petites feuilles
            p = spline(np.array(P, float), 20)[int(z * 19)]
            s = g.choice((-1, 1))
            L.append(([tuple(p), tuple(p + (s * 3, -1, 4)), tuple(p + (s * 6, -1, 9))], 1.1, (.24, .40, .12), (.50, .68, .26)))
        if i % 2 == 0:
            d = np.array((x * .8, -1.2, .75 - .3 * q)) + g.normal(size=3) * .18
            o += fleur(tuple(t), g.uniform(8.5, 11.5), d, [(.55, .72, 1.0), (.16, .34, .98), (.10, .20, .80)], "jaune", i)
        else:
            o.append(H.blob(tuple(t), (2.1, 2.1, 2.8), "jaune" if i % 6 == 1 else "chanvre", sub=2))
    o.append(brins(L, seed=2, n=12))
    o.append(pose([tours(6.0, 3.4, 1.4, "chanvre")], (0, 0, -19))[0])
    o += corde([(4, -6, -17), (10, -10, -24), (12, -11, -36)], 1.1, "chanvre")
    tr(o, ((0, 0, 3), (0, 0, 0), .98), ((0, 0, 0), (0, 17, 0), 1.0))
    vue(52, 32)
    P_("lin", o, (.62, .46, .22), 49, cle=(1, .96, .88), kc=3.4, g=(.75, .85, 1), d=(.6, .8, 1), k=1.6, expo=1.3)


# ------------------------------------------------------------------ fibres, peaux et restes de betes
def drap(chemin, L, plis, coul, mat="nacre", n=220, m=170, seed=0, lu=0.0, ep=1.2):
    """Etoffe tissee : profil (y, z) etire sur X ; plis(t, s) -> (dx, dn) ; coul(t, s) -> rgb."""
    P = spline(np.c_[np.zeros(len(chemin)), np.asarray(chemin, float)], n)[:, 1:]
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9
    N = np.stack([-T_[:, 1], T_[:, 0]], 1)
    t, s = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
    dx, dn = plis(t, s)
    w = .22 * np.sin(s * m * 1.05) * np.sin(t * n * 1.05)   # la trame
    V = np.stack([s * L / 2 + dx, P[:, :1] + N[:, :1] * (dn + w), P[:, 1:] + N[:, 1:] * (dn + w)], -1)
    c = coul(t, s) * (.86 + .20 * np.sin(s * m * 1.05) * np.sin(t * n * 1.05) + .22 * bruit(s * 40, t * 6, 3, seed) + .16 * bruit(s * 5, t * 50, 3, seed + 3))[..., None]
    F = [(i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j) for i in range(n - 1) for j in range(m - 1)]
    o = peint_(mesh("drap", V.reshape(-1, 3), F, M[mat]), c.reshape(-1, 3), lu)
    apply_mod(o, "SOLIDIFY", thickness=ep, offset=0)
    return o


@cle("tissu")
def tissu():
    """Rouleau d'etoffe rouge a lisiere claire, un pan deroule qui fait des plis."""
    base()
    nacre("nacre", 1.0, .85)
    a = np.linspace(0, 2 * PI * 3.25, 70)
    q = 4.5 + a * .66
    C = [(-math.cos(k) * r, 15 + math.sin(k) * r) for k, r in zip(a, q)]                      # la spirale finit devant, en haut
    y, z = C[-1]
    C += [(y - 2.0, z - 6), (y - 3.5, z - 13), (y - 5, z - 21), (y - 7, z - 29), (y - 10, z - 37), (y - 14, z - 45), (y - 20, z - 51), (y - 28, z - 54)]

    def plis(t, s):
        k = sstep(.895, 1, t)
        return 5.0 * k * np.sin(s * 4 + 1) + .9 * bruit(t * 40, s * .5, 2, 3), k * (5.2 * np.sin(s * 10 + 1.5 * t + .8) + 2.2 * np.sin(s * 21 + 2)) + .8 * bruit(t * 14, s * 4, 2, 5)

    def coul(t, s):
        c = np.zeros(t.shape + (3,)) + (.420, .024, .034)
        c = np.where((np.abs(np.abs(s) - .82) < .040)[..., None], (.80, .56, .26), c)
        c = np.where((np.abs(np.abs(s) - .92) < .016)[..., None], (.80, .56, .26), c)
        d, e = np.abs(((t * 62) % 1) - .5) * 2, np.abs(((s * 6) % 1) - .5) * 2               # petits losanges tisses
        return np.where(((np.abs(d + e - 1) < .16) & (np.abs(s) < .74))[..., None], c * .5 + np.array((.22, .11, .04)), c)
    o = [drap(C, 78, plis, coul, n=520, m=230)]
    tr(o, ((0, 0, 1), (0, 0, 28), 1.0), ((0, 0, 3), (0, -8, 0), 1.05))
    vue(52, 32, 20)
    P_("tissu", o, (.24, .40, .62), 51, cle=(1, .95, .88), kc=3.4, g=(1, .60, .50), d=(.6, .80, 1), k=1.5, expo=1.25, av=au_sol(-.72, .8))


@cle("peau")
def peau():
    """Peau brute etalee, poil fauve, l'envers rose au coin retourne."""
    base()
    mk("cuirot", (.440, .220, .170), .7, lo=.6, hi=1.5, edge=.8, bump=.5, ao=6)
    mk("poil", (.300, .125, .042), .7, lo=.35, hi=2.3, edge=1.2, ao=7, scale=.05)
    mk("poil2", (.520, .330, .160), .7, lo=.5, hi=1.7, edge=1.0, ao=6)
    demi = [(0, 44), (7, 41), (11, 33), (18, 33), (32, 41), (39, 34), (33, 24), (25, 16), (24, 2), (27, -14), (38, -26), (35, -36), (25, -34), (15, -26), (6, -30), (3, -46)]
    P = lisse2(demi + [(-x, z) for x, z in demi[::-1]][1:], 160, True)
    v = Vol((-44, -12, -50), (44, 14, 48), .8)
    d = poly(v, P)
    y = 3.0 * np.sin(v.X * .13 + 1) * np.cos(v.Z * .09) + .004 * v.X ** 2
    b = v.mesh(np.maximum(d, np.abs(v.Y - y) - 1.2).astype(np.float32), M["cuirot"], 12000)
    o = [b, hairs(b, 9000, 9.5, .55, "poil", 4, (0, -.25, -1.0), .40, mask=lambda p: (p[:, 1] < 40) * 1.0), hairs(b, 2600, 8.0, .5, "poil2", 9, (0, -.25, -1.0), .45, mask=lambda p: np.exp(-(p[:, 0] / 7.5) ** 2) + .12)]
    tr(o, ((0, 0, 1), (0, 0, 0), 1.0), ((0, 0, 0), (0, 14, 0), 1.0))
    vue(52, 32)
    P_("peau", o, (.24, .48, .44), 53, cle=(1, .95, .85), kc=3.8, g=(1, .72, .4), d=(.55, .85, 1), k=1.6, expo=1.5)


@cle("cuir")
def cuir_t():
    """Pile de cuir tanne plie, sanglee d'une courroie a boucle."""
    base()
    cuir_("tan", (.300, .110, .034), .46, vernis=.35, relief=.55)
    cuir_("tan2", (.210, .070, .024), .46, vernis=.35, relief=.55)
    cuir_("sangle", (.050, .026, .018), .5, vernis=.3)
    laiton("laiton")
    matiere("fil", (.72, .56, .34), .7, ao=2)
    o = []
    for i in range(4):
        L, W, e = 68 - i * 3 + (i % 2) * 5, 46, 3.4
        z = -23 + i * 10.6
        P = [(-W / 2 + 2, z + .3), (-W / 2 + 14, z), (W / 2 - 10, z), (W / 2 - 1, z + 1.4), (W / 2 + 1.2, z + 4.6), (W / 2 - 1.5, z + 7.6), (W / 2 - 11, z + 8.2), (-W / 2 + 15, z + 8.0), (-W / 2 - 1 + 2.5 * (i % 2), z + 7.4)]
        C = spline(np.array([(0, y, k) for y, k in P], float), 70)
        n, m = 70, 60
        T_ = np.gradient(C, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        s = np.linspace(-1, 1, m)
        V = np.array([(q * L / 2 + 1.6 * bruit(j / 9, q * 2 + i * 9, 2, 5), -C[j, 1] * 1.0, C[j, 2] + .9 * bruit(j / 14, q * 3 + i * 7, 2, 8)) for j in range(n) for q in s])
        F = [(j * m + k, j * m + k + 1, j * m + m + k + 1, j * m + m + k) for j in range(n - 1) for k in range(m - 1)]
        b = mesh("pli", V, F, M["tan" if i % 2 else "tan2"])
        apply_mod(b, "SOLIDIFY", thickness=e, offset=0)
        apply_mod(b, "BEVEL", width=.7, segments=2, limit_method="ANGLE")
        o.append(b)
        for sg in (-1, 1):                                  # piqure le long du bord, sur le dessus
            if i == 3:
                q = V.reshape(n, m, 3)[40:, 4 if sg < 0 else m - 5]
                o.append(tu(q + (0, 0, e / 2 + .1), .35, 6, "sangle"))
                o += [tu([q[k] + (0, 0, e / 2), q[k + 1] + (0, 0, e / 2 + 1.0), q[k + 2] + (0, 0, e / 2)], [.6, .75, .6], 7, "fil") for k in range(0, len(q) - 3, 4)]
    P = [(-26, -27), (-27, 0), (-25, 18), (-12, 21.5), (12, 21.5), (25, 18), (27, 0), (26, -27)]
    for x in (-17, 19):
        C = spline(np.array([(x, y, z) for y, z in P], float), 60)
        o.append(ruban([tuple(q) for q in C[::4]], np.full(6, 4.6), "sangle", None, .05, .02, 60, 7, 2.2, 1, ax=(1, 0, 0)))
        r = [(x - 6.4, -29, 3), (x + 6.4, -29, 3), (x + 6.4, -29, -11), (x - 6.4, -29, -11), (x - 6.4, -29, 3)]
        o += [tu([r[k], r[k + 1]], [1.4, 1.4], 8, "laiton", 6) for k in range(4)] + [boule(q, 1.5, "laiton", 2) for q in r[:4]]
        o.append(tu([(x, -29.5, 3), (x, -31.5, -4), (x, -30, -11.5)], [.9, .9, .7], 8, "laiton", 12))
    tr(o, ((0, 0, 0), (0, 0, 30), 1.02))
    vue(52, 32, 27)
    P_("cuir", o, (.42, .52, .30), 55, cle=(1, .95, .86), kc=3.8, g=(1, .74, .45), d=(.6, .8, 1), k=1.6, expo=1.35, av=au_sol(-.66, .8))


@cle("laine")
def laine():
    """Toison fraichement tondue : meches qui frisent, encore un brin d'herbe pris dedans."""
    base()
    nacre("nacre", 1.0, .9)
    mk("fond_l", (.420, .330, .250), .95, ao=8)
    g = rg(4)
    o, L = [], []
    B_ = [((0, 3, -6), 26), ((-20, 1, -14), 17), ((21, 0, -12), 18), ((2, 0, 14), 18), ((-15, 2, 7), 16), ((18, 2, 7), 14)]
    for c, r in B_:
        o.append(H.blob(c, r * .88, "fond_l", sub=4))
    P, N = [], []
    for c, r in B_:
        d = g.normal(size=(400, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        p = np.asarray(c) + d * r * .86
        ok = d[:, 1] < .5
        for c2, r2 in B_:
            if c2 is not c:
                ok &= np.linalg.norm(p - np.asarray(c2), axis=1) > r2 * .86
        P.append(p[ok]), N.append(d[ok])
    P, N = np.concatenate(P), np.concatenate(N)
    pris = []
    for i in g.permutation(len(P)):
        if all(np.linalg.norm(P[i] - P[j]) > 7.0 for j in pris):
            pris.append(i)
    for i in pris:                                          # une meche : un faisceau de brins qui suit la meme helice
        n = N[i] + np.array((0, 0, -.35)) + g.normal(size=3) * .22
        n /= np.linalg.norm(n)
        u = np.cross(n, (0.3, 1, .2))
        u /= np.linalg.norm(u)
        w = np.cross(n, u)
        t = np.linspace(0, 1, 13)
        ph, s, R, h = g.uniform(0, 6), g.choice((-1, 1)), g.uniform(4.0, 5.8), g.uniform(7, 12)
        to = g.uniform(1.0, 1.5)
        a = ph + s * t * 2 * PI * to
        q = R * (1 - .55 * t)
        ax = P[i] - n * 2 + n * (h * t)[:, None]
        for j in range(16):
            f, e = g.uniform(0, 2 * PI), g.random() ** .5 * 1.9
            pts = ax + u * (np.cos(a) * (q + e * math.cos(f)))[:, None] + w * (np.sin(a) * (q + e * math.cos(f)))[:, None] + n * (e * math.sin(f))
            k = g.uniform(.80, 1.12)
            L.append((pts, g.uniform(.42, .62), np.array((.40, .32, .24)) * k, np.array((.80, .72, .60)) * k))
    o.append(brins(L, seed=3, n=26, bruit_=.06))
    o.append(brins([([(-8, -32, 8), (-4, -36, 16), (4, -34, 25)], .9, (.30, .42, .10), (.56, .66, .20)), ([(13, -32, -12), (17, -35, -5), (15, -33, 3)], .8, (.50, .40, .14), (.70, .58, .24))], n=16))
    tr(o, ((0, 0, 1), (0, 0, 0), 1.0))
    vue(52, 32, 8)
    P_("laine", o, (.26, .36, .72), 57, cle=(1, .96, .88), kc=3.6, g=(1, .82, .62), kg=6, d=(.60, .78, 1), kd=7, k=1.6, expo=1.35, av=au_sol(-.66, .8), kgl=.6, kdl=.7)


@cle("plume")
def plume_t():
    """Deux pennes de caquet croisees : rousse barree de noir, noire a reflet vert."""
    base()
    nacre("nacre", 1.0, .5)
    a = penne(104, 17, (.86, .74, .56), (.74, .27, .05), (.56, .13, .025), 3, .10, .85)
    b = penne(94, 15, (.50, .50, .48), (.030, .045, .055), (.015, .19, .14), 8, -.12, 0)
    d = penne(36, 11, (.85, .74, .58), (.86, .66, .40), (.80, .44, .16), 5, .12, 0, .3)
    tr(b, ((0, 8, -50), (0, 0, 0), 1), ((0, 0, 0), (0, -36, 0), 1))
    tr(a, ((0, 0, -53), (0, 0, 0), 1), ((0, 0, 0), (0, 36, 0), 1))
    tr(d, ((0, -8, 0), (0, 0, 0), 1), ((12, 0, -40), (0, 66, 0), 1))
    o = tr(a + b + d, ((0, 0, 2), (0, 0, 0), 1.0))
    vue(52, 32)
    P_("plume", o, (.76, .62, .34), 59, cle=(1, .97, .90), kc=4.0, g=(1, .80, .5), d=(.55, .95, .85), k=1.7, expo=1.55)


@cle("os")
def os_t():
    """Os croises, ebreches, encore cousus d'un fil rouge."""
    base()
    matiere("osseux", (.560, .455, .300), .52, lo=.50, hi=1.3, trame=(1, 1, .3), relief=.5, ech_r=.8, creux=.95, ao=6, clair=(.92, .84, .66), sombre=(.070, .035, .018), vernis=.15)
    matiere("rouge", (.42, .020, .022), .6, relief=.3, ao=3)
    mk("moelle", (.10, .030, .022), .8, bump=.6)

    def un(L, r, seed, casse=0):
        v = Vol((-19, -12, -L / 2 - 12), (19, 12, L / 2 + 12), .55)
        g = v.new()
        g.add(limb([(0, 0, -L / 2), (1.5, 0, -L / 4), (0, 0, 0), (-1.2, 0, L / 4), (0, 0, L / 2)], [r * 1.35, r * .92, r * .82, r * .92, r * 1.35], 30))
        for z in (-1, 1):
            if z * casse > 0:
                continue
            g.add(ell((-r * 1.05, 0, z * (L / 2 + r * .5)), (r * 1.25, r * 1.2, r * 1.35)), 3)
            g.add(ell((r * 1.05, 0, z * (L / 2 + r * .3)), (r * 1.15, r * 1.15, r * 1.25)), 3)
        D = g.D + grandit(v, 9, .9, seed) + .35 * np.maximum(0, np.sin(v.X * 2.6 + 3 * grandit(v, 14, 1, seed + 3)) - .4) * (np.abs(v.Z) < L * .4)
        out = []
        if casse:
            c = casse * v.Z - (L / 2 - 6 + 3.6 * np.sin(v.X * 1.1 + 1) + 2.0 * np.sin(v.Y * 1.7))
            D = np.maximum(np.maximum(D, c), -np.maximum(np.hypot(v.X, v.Y) - r * .62, -(casse * v.Z - L / 2 + 20)))
            out = [place(H.blob((0, 0, 0), 1, "moelle", sub=3), (0, 0, casse * (L / 2 - 15)), (0, 0, 0), (r * .8, r * .8, 5))]
        return [v.mesh(D.astype(np.float32), M["osseux"], 40000)] + out
    a, b = un(74, 6.6, 3), un(70, 5.6, 9, 1)
    tr(b, ((0, 11, 0), (0, 0, 0), 1), ((0, 0, 0), (0, 48, 0), 1))
    tr(a, ((0, 0, 0), (0, 0, 0), 1), ((0, 0, 0), (0, -42, 0), 1))
    o = a + b
    g = rg(2)
    for i in range(5):                                      # le fil passe en croix
        k = (i - 2) * 1.9
        o.append(tu([(-8 + k, 6, 7 + k), (-7 + k, -6.5, 5 + k), (6 + k, -7.5 - g.random(), -8 + k), (8 + k, 8, -9 + k)], [.8] * 4, 7, "rouge", 30))
        if i % 2:
            o.append(tu([(8 + k, 5, 8 - k), (6 + k, -7, 6 - k), (-6 + k, -8.5, -6 - k), (-8 + k, 6, -8 - k)], [.8] * 4, 7, "rouge", 30))
    o += [tu([(6, -8, -7), (11, -12, -16), (6, -13, -26), (13, -12, -37)], [.8, .8, .8, .7], 7, "rouge", 50)]
    tr(o, ((0, 0, 0), (0, 0, 0), 1.08))
    vue(52, 32)
    P_("os", o, (.40, .30, .62), 61, cle=(1, .96, .88), kc=3.4, g=(1, .72, .45), d=(.62, .72, 1), k=1.7, expo=1.25, kgl=.7, kdl=.8)


@cle("soie")
def soie():
    """Echeveau de soie de tisserelle, tordu, d'un blanc de lune, avec ses fils echappes."""
    base()
    mk("soie", (.640, .640, .760), .30, lo=.62, hi=1.35, edge=.8, ao=5, bump=.1, cavity=.9, cav_col=(.08, .06, .16))
    g = rg(5)
    o = []
    t = np.linspace(0, 1, 80)
    for k in (0, 1):                                        # deux torons qui s'enroulent, boucles aux bouts
        a = t * 2 * PI * 1.5 + k * PI
        e = np.sin(PI * t) ** .5
        c = np.stack([np.cos(a) * 9.5 * (.55 + .6 * e), np.sin(a) * 9.5 * (.55 + .6 * e), -48 + 96 * t], 1)
        T_, N, B_ = repere(c)
        for i in range(60):
            f, q = g.uniform(0, 2 * PI), g.random() ** .5 * 8.8
            f = f + t * 5.5
            w = q * (.55 + .5 * np.sin(PI * np.clip(t, .02, .98)) ** .6) * (1 + .05 * np.sin(t * 20 + i))
            o.append(tu(c + N * (np.cos(f) * w)[:, None] + B_ * (np.sin(f) * w)[:, None], .82, 6, "soie"))
    for i in range(9):
        a = g.uniform(0, 6)
        p = np.array((math.cos(a) * 14, -abs(math.sin(a)) * 12 - 4, g.uniform(-40, 36)))
        d = np.array((math.cos(a), 0, g.uniform(-.6, .2)))
        o.append(tu([p * (.7, .8, 1), p + d * 7 + (0, -3, 3), p + d * 15 + (0, -2, -5), p + d * 20 + (g.normal() * 5, 0, -16)], [.45, .4, .4, .3], 5, "soie", 40))
    for z in (-34, 28):
        o.append(place(tours(9.2, 4, 1.0, "soie", seed=1), (0, 0, z)))
    tr(o, ((0, 0, 0), (0, 0, 0), .98), ((0, 0, 0), (0, 40, 0), 1.0))
    vue(52, 32)

    def av(T):                                              # la toile, derriere
        c, w, k = (-.62, .62), (.42, .40, .62), [.007, .007]
        for i in range(9):
            a = math.radians(-95 + i * 17)
            filet_(T, [c, (c[0] + 1.7 * math.cos(a), c[1] + 1.7 * math.sin(a))], k, w, .6, 1.0)
        for r in (.28, .50, .74, 1.0, 1.28):
            filet_(T, [(c[0] + r * math.cos(math.radians(q)) * (1 - .03 * (j % 2)), c[1] + r * math.sin(math.radians(q)) * (1 - .03 * (j % 2))) for j, q in enumerate(np.linspace(-95, 42, 17))], k, w, .5, 1.0, 60)

    def ap(T):
        etoile(T, (.34, .50), .09, (2.0, 2.0, 2.6), .8, 10)
    P_("soie", o, (.42, .30, .72), 63, cle=(.98, .97, 1), kc=3.0, g=(.72, .62, 1), kg=6, d=(.60, .80, 1), kd=6, amb=(.12, .11, .17), k=1.6, expo=1.12, av=av, ap=ap, kgl=.6, kdl=.6)


@cle("venin")
def venin():
    """Glande violette gonflee de venin vert, un crochet, une goutte qui tombe."""
    base()
    gemme("poison", (.020, .12, .004), (.26, .82, .025), (.86, 1, .40), 1.35, .06, .06, .6)
    matiere("chair_v", (.150, .030, .115), .30, vernis=.7, lo=.5, hi=1.8, relief=.35, creux=.9, ao=5, clair=(.50, .20, .42), sombre=(.03, .0, .03))
    matiere("croc", (.090, .055, .060), .30, vernis=.6, lo=.5, hi=2.0, clair=(.62, .48, .40), ao=4)
    v = Vol((-32, -28, -34), (32, 28, 50), .55)
    s = v.new()
    s.add(ell((0, 0, -4), (24, 21, 23)))
    s.add(ell((-6, 0, 14), (15, 14, 14)), 9)
    P = s.D + grandit(v, 12, 1.4)
    m, n = v.new(), rg(3)                                   # la peau : un filet de chair tendu sur la poche
    for i in range(11):
        a = i * 2 * PI / 11 + n.uniform(-.15, .15)
        k = np.linspace(0, 1, 9)
        m.add(limb([(-6 * (1 - u) + math.cos(a + .5 * math.sin(u * 4 + i)) * 26 * math.sin(.35 + u * 2.3), math.sin(a + .5 * math.sin(u * 4 + i)) * 23 * math.sin(.35 + u * 2.3), 27 - u * 50) for u in k], [3.6 - 2.3 * u for u in k], 26), 2.5)
    o = [v.mesh(P.astype(np.float32), M["poison"], 40000)]
    C = np.maximum(smin(np.maximum(m.D, 0) + np.abs(P - .2) - 1.5, np.maximum(np.abs(P) - 1.6, 13 - v.Z + 4 * np.sin(np.arctan2(v.Y, v.X) * 5)), 2.0), -40 - v.Z)
    o.append(v.mesh(C.astype(np.float32), M["chair_v"], 60000))
    o.append(H.limb([(-6, 0, 24), (-8, 0, 31), (-4, 0, 38), (6, 0, 41)], [7.5, 4.6, 3.6, 4.4], "chair_v", 20, 40, .5))
    for s_, h in ((-1, 1.0), (1, .74)):                     # deux crochets
        o.append(tu([(s_ * 12, -13, -18), (s_ * 15, -19, -28), (s_ * 11, -23, -37 * h - 3), (s_ * 3, -24, -44 * h - 3)], [5.0, 3.8, 2.4, .1], 14, "croc", 40))
        o.append(H.blob((s_ * 11.5, -12, -16), (7.0, 6.3, 5.6), "chair_v", sub=4))
    g = Vol((-6, -6, -8), (6, 6, 11), .3)
    g.add(ell((0, 0, -2), (4.2, 4.2, 4.6)))
    g.add(limb([(0, 0, 0), (0, 0, 9)], [3.0, .3], 8), 2)
    o.append(place(g.mesh(g.D, M["poison"], 6000), (1, -24, -58)))
    TR = (((2, 0, 9), (0, 0, 0), .94), ((0, 0, 0), (0, 10, 0), 1))
    tr(o, *TR)
    vue(52, 32)
    c = pt((4, -20, -6), *TR)

    def ap(T):
        halo(T, c, .40, (.45, 1.2, .08), .32, 1.6)
        halo(T, c + (-.16, .17), .045, (2.0, 2.6, 1.2), .9, 1.2)
        poussiere(T, 12, (.7, 1.8, .2), 7, (-.7, .8, -.9, .5))
    P_("venin", o, (.44, .22, .70), 65, cle=(1, .97, .94), kc=3.4, g=(.80, .40, 1), kg=8, d=(.62, 1, .40), kd=7, k=1.6, expo=1.2, ap=ap)


@cle("gelee")
def gelee():
    """Reste de suintant : une masse bleu-vert qui tremble, bulles et arete de poisson prises dedans."""
    base()
    gemme("gel", (.000, .075, .100), (.010, .46, .46), (.55, 1, .92), 1.0, .05, .04, .55)
    gemme("bulle", (.05, .30, .34), (.30, .90, .86), (1, 1, 1), 1.5, .05, .04, .3)
    mk("arete", (.62, .56, .42), .6, bump=.2)
    v = Vol((-50, -36, -32), (50, 36, 44), .65)
    g = v.new()
    g.add(ell((-2, 2, -6), (33, 25, 22)))
    g.add(ell((5, 0, 14), (22, 19, 20)), 12)
    g.add(ell((13, -2, 27), (10, 10, 11)), 9)
    r = rg(3)
    for i in range(9):                                      # coulures au pied
        a = r.uniform(0, 2 * PI)
        l = r.uniform(30, 46)
        g.add(limb([(math.cos(a) * 20, math.sin(a) * 15, -20), (math.cos(a) * l, math.sin(a) * l * .72, -27)], [8, r.uniform(3.5, 6)], 10), 7)
    D = np.maximum(g.D + grandit(v, 14, 2.2) + .5 * np.sin(np.hypot(v.X, v.Y) * .5 + v.Z * .4), -29 - v.Z)
    o = [v.mesh(D.astype(np.float32), M["gel"], 60000)]
    for i in range(26):
        d = np.array((r.normal() * .9, -1.0, r.normal() * .8 + .3))
        p = v.onto(D, [tuple(np.array((r.uniform(-26, 24), 0, r.uniform(-20, 30))))], (0, -1, 0), -.6, 60)[0]
        s = r.uniform(1.0, 3.2)
        o.append(boule(p, s, "bulle", 3))
    P = v.onto(D, [(x, 0, 1 + .5 * x) for x in np.linspace(-17, 13, 12)], (0, -1, 0), .1, 60)      # l'arete affleure
    o.append(tu(P, [.7, 1.2, 1.2, 1.0, .5], 8, "arete", 24))
    for i in range(1, 11):
        for s in (-1, 1):
            q = v.onto(D, [(P[i][0] - 2.5, 0, P[i][2] + s * (7.5 - .35 * abs(i - 5)))], (0, -1, 0), .1, 60)[0]
            o.append(tu([P[i], (P[i] + q) / 2 + (0, -.5, 0), q], [.7, .55, .15], 6, "arete", 10))
    tr(o, ((0, 0, -3), (0, 0, 0), 1.08))
    vue(52, 32, 12)

    def ap(T):
        halo(T, (.02, -.10), .60, (.02, .55, .55), .30, 1.8)
        for p in ((.10, .56), (-.34, .10)):
            halo(T, p, .05, (2.0, 2.6, 2.6), .9, 1.2)
    P_("gelee", o, (.72, .36, .46), 67, cle=(1, .98, .94), kc=3.6, g=(1, .60, .62), kg=6, d=(.50, 1, .95), kd=8, k=1.4, expo=1.15, av=au_sol(-.62, .9), ap=ap)


@cle("essence")
def essence():
    """Lumiere de feu follet prise dans une cage de ronces."""
    base()
    ecorce("ronce", (.070, .050, .045), hi=2.4)
    matiere("epine_", (.20, .10, .07), .5, ao=3)
    lumi("noyau", (.62, .78, 1.0), 5.0)
    g = rg(6)
    o = []
    for i in range(7):                                      # les ronces montent en s'enroulant
        a0 = i * 2 * PI / 7
        t = np.linspace(0, 1, 60)
        a = a0 + 2.0 * t * (1 if i % 2 else -1)
        q = 30 * np.sin(PI * np.clip(.08 + t * .86, 0, 1)) ** .75
        P = np.stack([np.cos(a) * q, np.sin(a) * q * .9, -44 + 84 * t], 1) + bruit(t * 6, t * 0 + i, 2, 4)[:, None] * 2
        o.append(displace_(tu(P, [3.4, 2.6, 2.1, 1.7, 1.3], 12, "ronce"), .6, 3, i))
        T_, N, B_ = repere(P)
        for k in range(4, 58, 6):
            f = g.uniform(0, 2 * PI)
            d = N[k] * math.cos(f) + B_[k] * math.sin(f)
            o.append(tu([P[k], P[k] + d * 3.0, P[k] + d * 6.2 + T_[k] * 1.8], [1.3, .8, .05], 6, "epine_", 8))
    o.append(place(tours(5.5, 3, 1.4, "ronce"), (0, 0, 38)))
    TR = (((0, 0, 2), (0, 0, 0), 1.03), ((0, 0, 0), (0, 14, 0), 1))
    tr(o, *TR)
    vue(52, 32, 4)
    point((0, 0, 0), (.40, .62, 1.0), 90, 9)
    c = pt((0, 0, -4), *TR)
    BL = [(0, (.01, .01, .05)), (.3, (.10, .10, .55)), (.6, (.35, .55, 1.6)), (.85, (1.1, 1.6, 2.4)), (1, (2.6, 2.8, 3.0))]

    def av(T):
        halo(T, c, .75, (.25, .35, 1.2), .9, 1.5)
        feu(T, langues((c[0], c[1] - .30), 96, 7, .85, .16, .22, 5, .3), BL, 3, .10, 1.2)
        halo(T, c, .20, (2.2, 2.4, 3.0), 1.2, 1.4)

    def ap(T):
        halo(T, c, .30, (.7, .9, 2.0), .55, 1.5)
        for s in (-1, 1):                                   # deux yeux de follet
            T.couvre(np.array((.04, .05, .20)), sstep(1.1, .8, np.hypot((X - c[0] - s * .055) / .026, (Y - c[1] - .02) / .045)) * .8)
        etincelles(T, 18, c, .85, teinte((.5, .7, 1.6)), 6, 90, .8, .006, .03, 2.0)
    P_("essence", o, (.16, .52, .40), 69, cle=(.8, .9, 1), kc=1.6, g=(.45, .60, 1), kg=5, d=(.50, 1, .80), kd=5, amb=(.06, .08, .11), k=1.3, expo=1.3, av=av, ap=ap)


@cle("ecaille")
def ecaille():
    """Grande ecaille de Vouivre : bouclier strie, bleu d'orage au bord de braise, et deux plus petites."""
    base()
    nacre("nacre", 1.0, .16)
    P0 = lisse2([(0, 50), (17, 45), (30, 28), (32, 6), (22, -20), (0, -50), (-22, -20), (-32, 6), (-30, 28), (-17, 45)], 120, True)

    def une(s, seed, bord):
        v = Vol((-36, -18, -54), (36, 14, 54), .6)
        d = poly(v, P0)
        e = np.clip(-d, 0, 30)
        y = .012 * v.X ** 2 + .0016 * v.Z ** 2 - 4.2 * np.exp(-(np.abs(v.X) / 3.0) ** 1.5) * sstep(-46, -20, v.Z)
        ry = np.arctan2(v.X, v.Z + 62)                      # cotes en eventail depuis la racine
        st = .55 * np.abs(np.sin(ry * 21)) + .35 * np.sin(e * .9 + 1.2 * grandit(v, 9, 1, seed)) * sstep(20, 4, e)
        D = np.maximum(d, np.abs(v.Y - y) - 2.6 - .9 * st * (v.Y < y) - .5 * grandit(v, 7, 1, seed + 2))
        n = rg(seed)
        for i in range(5):
            q = P0[n.integers(120)]
            D = np.maximum(D, n.uniform(2, 5) - np.hypot(v.X - q[0] * 1.02, v.Z - q[1] * 1.02))
        o = v.mesh(D.astype(np.float32), M["nacre"], 60000)
        V = getV(o)
        q = np.min(np.hypot(V[:, :1] - P0[None, :, 0], V[:, 2:] - P0[None, :, 1]), axis=1)
        b = bruit(V[:, 0] / 12, V[:, 2] / 12, 3, seed)
        r = np.arctan2(V[:, 0], V[:, 2] + 62)
        c = melange((.012, .040, .115), (.030, .260, .420), sstep(.05, .85, .5 + b + .25 * np.sin(r * 5 + 1)))
        c = melange(c, (.26, .10, .42), .55 * sstep(.15, .55, bruit(V[:, 0] / 18 + 5, V[:, 2] / 18, 3, seed + 7)))     # reflet violet
        c = c * (.55 + .75 * np.abs(np.sin(r * 21)) ** .7)[:, None]
        k = np.exp(-(q / (4.0 + 3.0 * b)) ** 1.3)
        c = c + (np.asarray(bord) - c) * k[:, None]
        peint_(o, c, .04 + .50 * k ** 2)
        return pose([o], (0, 0, 0), (0, 0, 0), s)
    a = une(.98, 4, (1.0, .36, .05))
    b, c = une(.56, 9, (.95, .30, .05)), une(.46, 15, (.95, .30, .05))
    tr(a, ((0, 0, 0), (12, 0, -18), 1), ((-3, 6, 3), (0, 32, 0), 1))
    tr(b, ((0, 0, 0), (0, 0, 26), 1), ((26, -10, -26), (0, -28, 0), 1))
    tr(c, ((0, 0, 0), (0, 0, 10), 1), ((-30, -8, 22), (0, 74, 0), 1))
    o = a + b + c
    vue(52, 32)

    def ap(T):
        etincelles(T, 14, (.2, -.3), .8, FEU, 4, 80, .9, .005, .03, 1.8)
        etoile(T, pt((26, -6, 42)), .10, (2.4, 1.8, 1.2), .8, 12)
    P_("ecaille", o, (.62, .30, .22), 71, cle=(.96, .98, 1), kc=4.2, g=(1, .60, .30), kg=8, d=(.40, .85, 1), kd=10, k=1.6, expo=1.5, ap=ap)


@cle("perle")
def perle():
    """Perle du Silure dans une coquille noire, froide : elle givre ce qui l'entoure."""
    base()
    nacre("coq", 1.0, .30)
    nacre("orient", 1.0, .08)
    v = Vol((-50, -30, -46), (50, 30, 44), .7)
    r = np.hypot(v.X / 1.10, v.Z)
    a = np.arctan2(v.X, v.Z + 40)
    w = 39 * (1 + .035 * np.cos(a * 22)) + 1.5 * grandit(v, 9, 1, 3)
    y = 12 * (1 - np.clip((v.X / 44) ** 2 + (v.Z / 40) ** 2, 0, 1.3)) + 1.3 * np.cos(a * 22) * sstep(0, 30, np.hypot(v.X, v.Z + 40)) + .8 * np.sin(np.hypot(v.X, v.Z + 40) * .55)
    D = np.maximum(r - w, np.abs(v.Y - y) - 2.6)
    s = v.mesh(D.astype(np.float32), M["coq"], 60000)
    V, N = getV(s), getN(s)
    q = np.hypot(V[:, 0] / 1.1, V[:, 2]) / 39
    b = bruit(V[:, 0] / 9, V[:, 2] / 9, 3, 5)
    d = .5 + .5 * np.cos(q * 9 + b * 3)
    c = melange((.20, .23, .33), (.40, .26, .44), d)
    c = np.where(((N[:, 1] > .1) | (q > .90 + .05 * b))[:, None], np.array((.045, .050, .070)) * (1 + b)[:, None], c * (.55 + .5 * sstep(.95, .2, q))[:, None])
    peint_(s, c, .02)
    o = [s]
    p = H.blob((0, 0, 0), 19, "orient", sub=6)
    P = getV(p) / 19
    b = bruit(P[:, 0] * 1.6 + 2, P[:, 2] * 1.6, 3, 8, z=P[:, 1] * 1.6)
    n = -P[:, 1]
    c = melange((.10, .22, .52), (.52, .66, .80), sstep(-.1, .95, n + .35 * b))
    c = melange(c, (.52, .30, .60), .6 * sstep(.05, .5, -b) * sstep(.95, .3, n))
    peint_(p, c, .05)
    o.append(place(p, (3, -12, -4)))
    gemme("givre", (.10, .35, .70), (.45, .82, 1.0), (.95, 1.0, 1), 1.0, .08, .05, .4)
    g = rg(9)
    for i in range(22):                                     # givre au bord, par touffes
        a = i * 2 * PI / 22 + g.normal() * .14
        l = g.uniform(5, 15)
        o.append(vers(cristal((0, 0, 0), l * .16, l, (0, 0, 0), 3, "givre"), (math.sin(a) * 38, -3, math.cos(a) * 34), (math.sin(a) + g.normal() * .25, -.7, math.cos(a) * .9 + .1 + g.normal() * .25)))
    TR = (((0, 0, 0), (12, 0, 0), 1.08), ((0, 0, 0), (0, 12, 0), 1))
    tr(o, *TR)
    vue(52, 32)
    c = pt((3, -24, -4), *TR)

    def ap(T):
        halo(T, c, .55, (.22, .50, 1.2), .28, 1.6)
        halo(T, c + (-.13, .16), .055, (2.8, 2.9, 3.0), 1.1, 1.2)
        for i, (x, k) in enumerate(((-.45, .7), (.05, .9), (.50, .6))):
            filet_(T, [(x, -.75), (x + .10, -.35), (x - .06, .10), (x + .10, .60 * k)], [.03, .07, .06, .01], (.40, .62, .90), .20, 1.2, 40, .06)
        poussiere(T, 26, (1.2, 1.7, 2.4), 5)
    P_("perle", o, (.12, .34, .62), 73, cle=(.96, .98, 1), kc=3.0, g=(.50, .75, 1), kg=7, d=(.75, .85, 1), kd=7, amb=(.10, .13, .19), k=1.5, expo=1.1, ap=ap)


def sac(prof, mat, plis=13, amp=(.02, .10), seed=0, n=240, m=420, tasse=.0, gros=1.0, c0=(.30, .18, .075), c1=(.62, .44, .22), mou=.10):
    """Sac de grosse toile : prof = [(rayon, z)] du fond au bord ; trame visible, plis serres vers le col, affaisse."""
    q = spline(np.array([(r, z, 0) for r, z in prof], float), n)
    t, a = np.linspace(0, 1, n), np.arange(m) / m * 2 * PI
    T_, A = np.meshgrid(t, a, indexing="ij")
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))])[:, None]   # longueur le long du profil
    f = np.cos(A * plis + .9 * np.sin(A * 3 + seed) + 1.5 * T_) + .5 * np.cos(A * (plis * 2 - 3) + seed)
    b = bruit(np.cos(A) * 1.2, np.sin(A) * 1.2, 3, seed + 2, z=T_ * 2.2)
    R = q[:, :1] * (1 + (amp[0] + (amp[1] - amp[0]) * T_ ** 2) * f + mou * b)
    e, g = np.sin(A * m * .25), np.sin(s * 2.6)                                              # les fils : chaine et trame
    h = np.maximum(np.abs(e) * (g > 0), np.abs(g) * (g <= 0))
    R = R + .55 * gros * h
    Z = q[:, 1:2] + 2.6 * bruit(np.cos(A) * 1.5, np.sin(A) * 1.5, 2, seed + 5, z=T_ * 2) * sstep(.02, .3, T_) - tasse * np.abs(np.sin(A * 1.5)) * T_
    V = np.stack([np.cos(A) * R, np.sin(A) * R * .92, Z], -1).reshape(-1, 3)
    F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)]
    o = mesh("sac", V, F, M[mat])
    c = melange(c0, c1, .20 + .75 * h + .9 * b + .25 * bruit(np.cos(A) * 9, np.sin(A) * 9, 2, seed + 9, z=T_ * 30)) * (1 - .45 * sstep(.4, -1.2, f) * sstep(.3, .9, T_))[..., None]
    peint_(o, c.reshape(-1, 3))
    apply_mod(o, "SOLIDIFY", thickness=1.3, offset=0)
    return o


def rameau(P, r, n, l, w, c, seed=0, tige=(.16, .22, .05), bout=True, mat="tige"):
    """Tige feuillue : feuilles alternes le long d'une courbe."""
    g = rg(seed)
    P = spline(np.asarray(P, float), 60)
    T_, N, B_ = repere(P)
    o = [tu(P, [r, r * .8, r * .4], 9, mat)]
    for i in range(n):
        k = int(8 + (50 - 8) * i / max(1, n - 1))
        s = 1 if i % 2 else -1
        d = T_[k] * .75 + np.cross(T_[k], (0, 1, 0)) * s + np.array((0, -.35, 0)) + g.normal(size=3) * .12
        f = feuille_v(l * g.uniform(.8, 1.1) * (1 - .3 * i / n), w * g.uniform(.85, 1.1) * (1 - .3 * i / n), np.asarray(c) * g.uniform(.8, 1.2), seed * 9 + i)
        o.append(vers(f, tuple(P[k]), d))
    if bout:
        o.append(vers(feuille_v(l * .9, w * .85, c, seed * 9 + 77), tuple(P[-1]), T_[-1]))
    return o


@cle("engrais")
def engrais():
    """Sac de toile plein de terre noire et grasse ; une pousse y est deja sortie."""
    base()
    nacre("toile", 1.0, .85)
    mk("terreau", (.030, .016, .010), .95, lo=.35, hi=2.2, bump=1.6, bump_scale=1.6, ao=8)
    nacre("nacre", 1.0, .45)
    mk("tige", (.26, .42, .08), .5)
    mk("coquille", (.62, .54, .42), .6)
    mk("ver", (.50, .16, .13), .35, bump=.2)
    matiere("chanvre", (.46, .34, .17), .85, relief=.5, ech=.3, ao=3)
    o = [sac([(2, -40), (30, -40), (40, -33), (41, -18), (33, -4), (29, 3), (33, 9), (39, 6), (40, -1), (37, -5)], "toile", 9, (.012, .055), 4, c0=(.15, .080, .040), c1=(.38, .235, .115), mou=.20)]
    k = tas(33, 17, 6, "terreau", .6, 3.4)
    o.append(place(displace_(k, 1.8, 3, 5), (0, 0, 1)))
    g = rg(3)
    for i in range(70):                                     # mottes
        a, q = g.uniform(0, 2 * PI), 30 * g.random() ** .5
        s = g.uniform(1.4, 4.4)
        o.append(place(rock(i, (s * 2, s * 1.8, s * 1.5), 12, 3, .5, .9, .03, .1, M["terreau"]), (math.cos(a) * q, math.sin(a) * q * .85, 18 - 16 * (q / 33) ** 2), tuple(g.uniform(0, 360, 3))))
    for i in range(24):                                     # terre tombee
        o.append(place(rock(90 + i, (4, 3.6, 3), 12, 3, .5, .9, .03, .1, M["terreau"]), (g.uniform(-44, 44), g.uniform(-40, -26), -39), tuple(g.uniform(0, 360, 3)), g.uniform(.5, 1.5)))
    for x, y, z in ((15, -21, 9), (-19, -18, 9)):
        o.append(place(lathe([(.01, 0), (3.0, .5), (4.6, 2.6), (4.8, 4)], 16, M["coquille"], cap=False), (x, y, z), (g.uniform(-60, 60), g.uniform(-60, 60), 0)))
    o.append(tu([(-10, -25, 9), (-6, -29, 12), (0, -29, 10), (6, -31, 13)], [.6, 1.5, 1.5, .8], 9, "ver", 30))
    a = np.linspace(0, 2 * PI, 60)
    o += corde(np.stack([np.cos(a) * 32.5, np.sin(a) * 30.5, 1 + 1.6 * np.sin(a * 3)], 1), 1.5, "chanvre", lisse=False)
    o += corde([(8, -30, 1), (12, -36, -5), (10, -39, -16), (15, -40, -25)], 1.4, "chanvre")
    o += rameau([(0, -3, 16), (-1, -4, 24), (2, -4, 31)], 1.7, 2, 21, 7.0, (.17, .50, .06), 5)
    tr(o, ((0, 0, 2.5), (0, 0, 0), .95))
    vue(52, 32, 16)
    P_("engrais", o, (.30, .46, .66), 75, cle=(1, .96, .86), kc=3.8, g=(1, .78, .45), d=(.6, .85, 1), k=1.5, expo=1.4, av=au_sol(-.74, .8))


# ================================================================== Nourriture
def teins(o, f):
    """Peint un maillage « nacre » d'apres la position et la normale de ses sommets."""
    r = f(getV(o), getN(o))
    return peint_(o, *r) if isinstance(r, tuple) else peint_(o, r)


def melange(a, b, k):
    k = np.clip(np.asarray(k, float), 0, 1)[..., None]
    return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


def voile_(A, B_, c0, c1, rais=14, n=12, m=90, amp=.45, dents=.10, ep=.5, lu=0.0, mat="nacre"):
    """Membrane striee entre deux courbes : nageoire, collerette."""
    A, B_ = spline(np.asarray(A, float), m), spline(np.asarray(B_, float), m)
    s = np.linspace(0, 1, m)
    f = np.abs(np.sin(s * rais * PI))
    V, C = [], []
    for t in np.linspace(0, 1, n):
        q = t * (1 - dents * (1 - f) * t ** 2)
        P = A + (B_ - A) * q[:, None]
        P[:, 1] -= amp * f * (.4 + t)
        V.append(P)
        C.append(melange(c0, c1, t * np.ones(m)) * (.62 + .55 * f)[:, None])
    F = [(i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j) for i in range(n - 1) for j in range(m - 1)]
    o = peint_(mesh("voile", np.concatenate(V), F, M[mat]), np.concatenate(C), lu)
    apply_mod(o, "SOLIDIFY", thickness=ep, offset=0)
    return o


def vapeur(T, c, h=.8, seed=0, k=.5, n=3, coul=(1.0, 1.0, 1.08), w=.05):
    """Fumet qui monte."""
    g = rg(seed)
    for i in range(n):
        x = c[0] + (i - (n - 1) / 2) * .20 + g.normal() * .03
        s = g.choice((-1, 1))
        filet_(T, [(x, c[1]), (x + s * .08, c[1] + h * .3), (x - s * .07, c[1] + h * .62), (x + s * .06, c[1] + h * g.uniform(.85, 1.05))], [w * .3, w, w * 1.3, w * .2], coul, k, 1.3, 44, .05)


def disque(R, z, f, mat, n=70, m=180, ecr=1.0, seed=0):
    """Surface de liquide : f(x, y) -> (hauteur, couleur)."""
    t, a = np.linspace(.001, 1, n), np.arange(m) / m * 2 * PI
    Q, A = np.meshgrid(t, a, indexing="ij")
    x, y = np.cos(A) * Q * R, np.sin(A) * Q * R * ecr
    h, c = f(x, y)
    V = np.stack([x, y, z + h], -1).reshape(-1, 3)
    F = [(i * m + j, i * m + m + j, i * m + m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)]
    o = peint_(mesh("disque", V, F, M[mat]), np.asarray(c).reshape(-1, 3), .0)
    if getN(o)[:, 2].mean() < 0:
        o.data.flip_normals()
    return o


def bol(R, H_, mat, ep=2.4, pied=.45, seg=110, bosses=.5, seed=0):
    p = [(.01, 0), (R * pied, 0), (R * pied * 1.05, H_ * .08), (R * pied * .95, H_ * .13), (R * .80, H_ * .42), (R * .97, H_ * .80), (R, H_ * .97), (R - ep * .4, H_ + .8), (R - ep, H_ * .97), (R * .97 - ep, H_ * .78), (R * .78 - ep, H_ * .42), (.01, H_ * .22)]
    return bosse_(lathe(p, seg, M[mat]), bosses, 9, seed)


@cle("baies")
def baies():
    """Grappe de baies rouges, luisantes, encore a leur rameau."""
    base()
    nacre("nacre", 1.0, .40)
    gemme("pulpe", (.14, .000, .012), (.80, .018, .035), (1, .55, .40), .85, .09, .09, .35)
    mk("tige", (.20, .13, .05), .6)
    mk("sepale", (.10, .055, .025), .7)
    o = rameau([(-34, 6, 40), (-14, 4, 34), (8, 2, 38), (32, 0, 44)], 1.7, 4, 34, 11.5, (.10, .34, .045), 3)
    g = rg(5)
    C_ = [(-15, -4, 12, 12.5), (10, -7, 15, 13.0), (-2, -13, -6, 13.5), (-24, -5, -12, 11.5), (22, -4, -9, 12.5), (5, -8, -29, 12.0), (-17, -10, -31, 10.5), (28, -2, 10, 9.5)]
    for x, y, z, r in C_:
        b = H.blob((0, 0, 0), r, "pulpe", sub=5)
        P = getV(b)
        q = np.hypot(P[:, 0], P[:, 1])
        P[:, 2] += 2.4 * np.exp(-(q / (r * .28)) ** 2) * np.sign(P[:, 2] + .01) * -1           # deux creux
        setV(b, P)
        k = [b]
        for i in range(5):                                  # la couronne seche du bout
            a = i * 72 + g.uniform(-9, 9)
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            k.append(tu([(c * r * .10, s * r * .10, -r * .92), (c * r * .24, s * r * .24, -r * 1.00), (c * r * .36, s * r * .36, -r * 1.12)], [r * .10, r * .07, .05], 6, "sepale", 8))
        vers(k[0], (0, 0, 0), (0, 0, 1))
        d = np.array((g.normal() * .35, .62 + g.normal() * .15, .75))
        for q_ in k:
            vers(q_, (x, y, z), d)
        o += k
        o.append(tu([(x + d[0] * r * .7, y + d[1] * r * .6, z + r * .6), (x * .55, 2, z + r + 10), (x * .3, 3, 35)], [.8, .8, 1.0], 7, "tige", 22))
    tr(o, ((0, 0, 1), (0, 0, 0), 1.02))
    vue(52, 32)

    def ap(T):
        for x, y, z, r in C_[:6]:
            halo(T, pt((x - r * .34, y - r * .8, z + r * .42)), .030, (2.2, 2.0, 1.9), .9, 1.2)
    P_("baies", o, (.20, .44, .66), 101, cle=(1, .96, .92), kc=3.8, g=(1, .55, .50), d=(.6, .85, 1), k=1.5, expo=1.2, ap=ap)


@cle("champignon")
def champignon_t():
    """Deux cepes, dont un renverse, dans la mousse."""
    base()
    nacre("nacre", 1.0, .42)
    mk("mousse", (.105, .200, .030), .9, lo=.35, hi=2.2, bump=1.2, ao=6)
    g = rg(2)

    def un(h, r, seed):
        n, m = 120, 150
        p = spline(np.array([(.01, -2, 0), (r * .42, -1, 0), (r * .50, h * .18, 0), (r * .36, h * .55, 0), (r * .30, h * .92, 0), (r * .55, h * .98, 0), (r * .92, h * .90, 0), (r * 1.02, h * .97, 0), (r * .99, h + r * .22, 0), (r * .78, h + r * .52, 0), (r * .42, h + r * .72, 0), (.01, h + r * .78, 0)], float), n)
        a = np.arange(m) / m * 2 * PI
        V, C = [], []
        for i in range(n):
            b = bruit(np.cos(a) * 1.4, np.sin(a) * 1.4, 3, seed, z=np.full(m, p[i, 1] / 16))
            R = p[i, 0] * (1 + .10 * b)
            V.append(np.stack([np.cos(a) * R, np.sin(a) * R, p[i, 1] + 1.4 * b], 1))
            t = i / (n - 1)
            f = bruit(np.cos(a) * 14, np.sin(a) * 14, 3, seed + 4, z=np.full(m, p[i, 1] / 14))
            if p[i, 0] > r * .9 and p[i, 1] >= h * .95 or t > .62:        # le chapeau
                q = p[i, 0] / r
                c = melange((.150, .046, .012), (.330, .140, .042), sstep(.55, 1.02, q) * np.ones(m) + .3 * f)
            elif t > .45:                                                  # les tubes, dessous
                c = np.array((.62, .52, .26)) * (.75 + .5 * f)[:, None]
            else:                                                          # le pied, a reseau brun
                c = melange((.72, .60, .42), (.42, .26, .13), np.clip(.20 + 1.6 * f, 0, 1) * (1 - t))
            C.append(c)
        F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)]
        return peint_(mesh("cepe", np.concatenate(V), F, M["nacre"]), np.concatenate(C))
    o = [place(un(36, 25, 3), (-9, 2, -30), (6, -9, 0)), place(un(24, 16, 9), (24, -14, -34), (18, 24, 0))]
    b = place(H.blob((0, 0, 0), 1, "mousse", sub=5), (2, 0, -40), (0, 0, 0), (45, 25, 12))
    o += [displace_(b, 3.0, 9, 4), hairs(b, 3500, 4.5, .4, "mousse", 3, (0, 0, .6), .8)]
    o.append(brins([([(x, -22, -34), (x + g.normal() * 3, -26, -24), (x + g.normal() * 9, -29, -12 + g.uniform(-4, 6))], .8, (.12, .26, .04), (.34, .52, .10)) for x in g.uniform(-38, 38, 26)], n=12, seed=2))
    o += [tr([feuille_v(24, 8, (.42, .15, .03), 4)], ((-8, -24, -34), (28, 52, 0), 1))[0]]
    tr(o, ((0, 0, 3), (0, 0, 0), 1.05))
    vue(52, 32, 4)
    P_("champignon", o, (.26, .46, .60), 103, cle=(1, .95, .85), kc=4.0, g=(1, .76, .42), d=(.6, .85, 1), k=1.6, expo=1.45)


def carotte_(L, r, seed):
    n, m = 150, 90
    t, a = np.linspace(0, 1, n), np.arange(m) / m * 2 * PI
    T_, A = np.meshgrid(t, a, indexing="ij")
    g = rg(seed)
    R = r * (np.clip(1 - T_, 0, 1) ** .62) * (1 - .55 * np.exp(-(T_ / .035) ** 1.5)) + .05
    f = np.zeros_like(R)
    for i in range(24):                                     # rides en travers
        z, k, l = g.uniform(.03, .85), g.uniform(0, 2 * PI), g.uniform(.5, 1.4)
        f += np.exp(-((T_ - z) / .006) ** 2) * sstep(l, l * .5, np.abs((A - k + PI) % (2 * PI) - PI))
    f = np.clip(f, 0, 1)
    R = R * (1 - .07 * f + .05 * bruit(np.cos(A) * 1.5, np.sin(A) * 1.5, 3, seed, z=T_ * 7))
    dx = 5.0 * np.sin(T_ * 3.0 + seed) * T_
    V = np.stack([np.cos(A) * R + dx, np.sin(A) * R, -L * T_], -1).reshape(-1, 3)
    c = melange((.62, .115, .008), (.80, .210, .024), .5 + 1.2 * bruit(np.cos(A) * 3, np.sin(A) * 3, 3, seed + 3, z=T_ * 22))
    c = melange(c, (.22, .060, .015), f * .85 + .35 * sstep(.05, 0, T_) + .30 * sstep(.2, .5, bruit(np.cos(A) * 2, np.sin(A) * 2, 4, seed + 7, z=T_ * 6)))
    F = [(i * m + j, i * m + m + j, i * m + m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)]
    o = [peint_(mesh("carotte", V, F, M["nacre"]), c.reshape(-1, 3))]
    B_ = []
    for i in range(9):                                      # fanes
        q = g.uniform(0, 2 * PI)
        e = np.array((math.cos(q) * g.uniform(4, 17), math.sin(q) * 8 - 2, g.uniform(30, 42)))
        P = [(math.cos(q) * 1.5, math.sin(q) * 1.5, -2), tuple(e * (.25, .3, .4)), tuple(e * (.55, .6, .75)), tuple(e)]
        B_.append((P, .95, (.30, .42, .10), (.20, .44, .07)))
        S_ = spline(np.array(P, float), 20)
        for k in range(6, 20):
            for s in (-1, 1):
                l = 8.5 * (1 - .5 * (k - 6) / 14)
                d = np.array((s * .8, -.2, .6)) + g.normal(size=3) * .25
                B_.append(([tuple(S_[k]), tuple(S_[k] + d * l * .5), tuple(S_[k] + d * l)], 1.15, (.12, .34, .045), (.30, .58, .10)))
    return o + [brins(B_, seed=seed, n=9)]


@cle("carotte")
def carotte():
    """Deux carottes terreuses, fanes vertes."""
    base()
    nacre("nacre", 1.0, .45)
    a, b = carotte_(72, 11.5, 3), carotte_(58, 9.5, 8)
    tr(b, ((0, 9, 14), (0, 0, 0), 1), ((9, 0, 4), (0, 18, 0), 1))
    tr(a, ((0, 0, 16), (0, 0, 0), 1), ((-4, 0, 0), (0, 47, 0), 1))
    o = tr(a + b, ((1, 0, -3), (0, 0, 0), 1.0))
    vue(52, 32)
    P_("carotte", o, (.22, .42, .74), 105, cle=(1, .96, .88), kc=3.7, g=(1, .72, .35), d=(.6, .85, 1), k=1.5, expo=1.3)


@cle("courge")
def courge():
    """Grosse courge a cotes, verte du cote de la terre, sa vrille et sa feuille."""
    base()
    nacre("nacre", 1.0, .32)
    mk("tige", (.24, .25, .08), .7, bump=.8, streak=(1, 1, .15))
    n, m = 150, 260
    q, a = np.linspace(.0, PI, n), np.arange(m) / m * 2 * PI
    Q, A = np.meshgrid(q, a, indexing="ij")
    k = np.abs(np.sin(A * 5 + .15 * np.sin(A * 3)))
    R = 1 - .20 * (1 - k) ** 2.2 * np.sin(Q) ** .5 + .05 * bruit(np.cos(A) * 1.5, np.sin(A) * 1.5, 3, 4, z=np.cos(Q) * 1.5)
    z = np.cos(Q) * 29 * R - 11 * np.exp(-(Q / .42) ** 2) + 7 * np.exp(-((PI - Q) / .4) ** 2)
    r = np.sin(Q) * 40 * R
    f = bruit(np.cos(A) * 6, np.sin(A) * 6, 4, 9, z=np.cos(Q) * 6)
    V = np.stack([np.cos(A) * r, np.sin(A) * r * .95, z + .4 * f], -1).reshape(-1, 3)
    c = melange((.56, .115, .008), (.78, .215, .024), .45 + 1.2 * f)
    c = melange(c, (.20, .032, .004), .80 * (1 - k) ** 1.6)
    c = melange(c, (.10, .16, .025), sstep(.25, .75, bruit(np.cos(A) * 1.2 + 4, np.sin(A) * 1.2, 3, 21, z=np.cos(Q)) + .75 * sstep(.3, -.9, np.cos(Q)) + .5 * np.exp(-(Q / .35) ** 2)))
    c = melange(c, (.70, .46, .22), .8 * sstep(.42, .55, bruit(np.cos(A) * 11, np.sin(A) * 11, 2, 33, z=np.cos(Q) * 11)))
    F = [(i * m + j, i * m + m + j, i * m + m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)]
    o = [peint_(mesh("courge", V, F, M["nacre"]), c.reshape(-1, 3))]
    t = np.linspace(0, 1, 60)
    s = tu(np.stack([8 * t ** 2, -3 * t, 14 + 24 * t], 1), [8.5, 5.0, 4.0, 4.2, 5.2], 30, "tige", 60)
    P = getV(s)
    b = np.arctan2(P[:, 1], P[:, 0] - 8 * np.clip((P[:, 2] - 14) / 24, 0, 1) ** 2)
    setV(s, P + getN(s) * (.8 * np.cos(b * 5 + P[:, 2] * .10))[:, None])
    o.append(s)
    a = np.linspace(0, 5 * PI, 90)
    o.append(tu(np.stack([10 + a * 1.6 + np.cos(a) * 4, -14 - np.sin(a) * 4, 24 - a * .5 + 3 * np.sin(a * .4)], 1), np.linspace(1.1, .4, 90), 7, "tige"))
    for i, (x, r_) in enumerate(((-20, -58), (-7, -88))):
        o.append(tr([feuille_v(33, 15, (.12, .34, .05), 6 + i)], ((x * .4, -10, 22 - i * 2), (22, r_, 0), 1))[0])
    tr(o, ((0, 0, -4), (0, 0, 14), 1.10))
    vue(52, 32, 14)
    P_("courge", o, (.26, .34, .72), 107, cle=(1, .95, .85), kc=3.6, g=(1, .70, .35), d=(.6, .8, 1), k=1.5, expo=1.2, av=au_sol(-.58, .8))


@cle("ble")
def ble():
    """Trois gros epis murs, barbes au vent."""
    base()
    mk("grainb", (.620, .360, .085), .55, lo=.45, hi=1.7, edge=1.4, ao=4, bump=.3)
    mk("tige", (.520, .380, .120), .65, lo=.5, hi=1.5)
    nacre("nacre", 1.0, .5)
    g = rg(3)

    def un(P, L, k, seed):
        P = spline(np.asarray(P, float), 80)
        T_, N, B_ = repere(P)
        o = [tu(P, [1.5, 1.3, 1.0, .6], 9, "tige")]
        n = 11
        for i in range(n):
            j = int(79 - (79 * L) * (1 - i / n))
            t = T_[j]
            v = np.cross(t, (0, 1, 0))
            for s in (1, -1, 0):
                u = t + v * s * .52 + np.array((0, -.55 if s == 0 else 0, 0)) + g.normal(size=3) * .04
                u /= np.linalg.norm(u)
                c = P[j] + v * s * 3.4 * k + np.array((0, -3.2 * k if s == 0 else 0, 0)) + t * (1.6 if s == 0 else 0)
                q = place(H.blob((0, 0, 0), 1, "grainb", sub=3), (0, 0, 0), (0, 0, 0), (2.7 * k, 2.4 * k, 5.4 * k))
                o.append(vers(q, tuple(c), u))
                o.append(tu([c + u * 4 * k, c + u * 13 * k + t * 2, c + u * (20 + g.uniform(0, 7)) * k + t * 5], [.5, .34, .05], 5, "tige", 10))
        return o
    o = un([(-14, 0, -52), (-9, 0, -20), (4, -3, 14), (26, -6, 40)], .56, 1.15, 1)
    o += un([(-20, 6, -52), (-21, 6, -18), (-18, 5, 12), (-6, 3, 40)], .50, 1.02, 2)
    o += un([(-8, 8, -52), (2, 6, -26), (20, 4, -4), (42, 0, 8)], .50, .98, 3)
    for P, w in (([(-15, -2, -40), (-26, -8, -18), (-40, -10, -4), (-46, -6, -18)], 3.4), ([(-9, 0, -44), (6, -10, -34), (24, -12, -34), (36, -8, -46)], 3.2)):
        o.append(ruban(P, [.6, w, w, .1], "nacre", ((.50, .36, .10), (.66, .50, .17), (.72, .58, .26)), .3, .05, 26, 7, .5, 3))
    tr(o, ((3, 0, 2), (0, 0, 0), 1.0))
    vue(52, 32)
    P_("ble", o, (.18, .46, .72), 109, cle=(1, .95, .82), kc=4.0, g=(1, .75, .35), d=(.6, .85, 1), k=1.5, expo=1.45)


@cle("lait")
def lait():
    """Cruche de gres bleu, le lait deborde et coule."""
    base()
    nacre("gres", 1.0, .26)
    mk("creme", (.80, .76, .68), .22, lo=.80, hi=1.15, edge=.2, ao=8, cavity=.6, cav_col=(.36, .32, .36))
    n, m = 170, 170
    p = spline(np.array([(.01, -38, 0), (19, -38, 0), (22, -34, 0), (28, -18, 0), (28, -2, 0), (20, 14, 0), (15.5, 23, 0), (17, 32, 0), (20, 37, 0), (18.4, 38.4, 0), (16, 34, 0), (13.4, 23, 0), (.01, 22, 0)], float), n)
    a = np.arange(m) / m * 2 * PI
    T_, A = np.meshgrid(np.arange(n) / n, a, indexing="ij")
    R, Z = p[:, :1] * np.ones((1, m)), p[:, 1:2] * np.ones((1, m))
    b = np.exp(-(((A - PI + PI) % (2 * PI) - PI) / .42) ** 2) * sstep(24, 37, Z)              # le bec, a gauche (-X)
    R = R * (1 + .55 * b) + .25 * np.sin(Z * 1.4)
    V = np.stack([np.cos(A) * R, np.sin(A) * R, Z + 3 * b], -1).reshape(-1, 3)
    f = bruit(np.cos(A) * 5, np.sin(A) * 5, 4, 3, z=Z / 9)
    c = melange((.050, .110, .230), (.110, .230, .400), .5 + 1.4 * f)
    c = melange(c, (.46, .33, .21), sstep(-19, -21.5, Z + 3.5 * np.sin(A * 4 + 1) + 2 * f))    # la terre nue sous l'email
    c = melange(c, (.70, .72, .70), .85 * (np.exp(-((Z - 8) / .9) ** 2) + np.exp(-((Z - 4.8) / .6) ** 2)))
    F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)]
    o = [peint_(mesh("cruche", V, F, M["gres"]), c.reshape(-1, 3))]
    h = tu([(17, 0, 30), (30, 0, 33), (40, 0, 20), (38, 0, 2), (26, 0, -8)], [3.6, 3.6, 3.8, 3.5, 4.0], 16, "gres", 50)
    o.append(teins(h, lambda P, N: melange((.050, .110, .230), (.110, .230, .400), .5 + 1.4 * bruit(P[:, 0] / 7, P[:, 2] / 7, 3, 5))))
    v = Vol((-42, -26, -42), (24, 24, 44), .6)              # le lait : surface, bec, coulure, flaque
    g = v.new()
    g.add(ell((-2, 0, 34), (17, 16.5, 2.6)))
    g.add(limb([(-12, 0, 35), (-24, 0, 38), (-29, -1, 33)], [6, 4.4, 4.0], 14), 4)
    g.add(limb([(-28, -1, 34), (-27, -4, 22), (-24, -6, 12), (-29, -8, 0), (-30, -9, -12)], [4.4, 3.4, 3.6, 3.2, 3.8], 26), 3)
    g.add(ell((-30, -9, -15), (4.4, 4.2, 5.4)), 3)
    g.add(limb([(-12, -16, 36), (-13, -19, 28), (-14, -20, 20)], [3.4, 2.6, 3.2], 14), 4)
    o.append(v.mesh(g.D, M["creme"], 30000))
    k = [H.blob((-33, -10, -32), 2.6, "creme", sub=3)]
    o += k
    tr(o, ((-1, 0, 0), (0, 0, 22), 1.14))
    vue(52, 32, 20)
    P_("lait", o, (.62, .44, .26), 111, cle=(1, .96, .90), kc=3.2, g=(1, .80, .6), kg=6, d=(.6, .82, 1), k=1.6, expo=1.1, av=au_sol(-.76, .7), kgl=.8)


def oeuf_(H_, R, clair, tache, seed, n=120, m=160, dens=.30):
    q, a = np.linspace(0, PI, n), np.arange(m) / m * 2 * PI
    Q, A = np.meshgrid(q, a, indexing="ij")
    Z = -np.cos(Q) * H_
    r = LA.profil_oeuf(Z, H_, R)
    x, y = np.cos(A) * r, np.sin(A) * r
    f = bruit(x / 3.2, y / 3.2, 3, seed, z=Z / 3.2) + .22 * bruit(x / 14, y / 14, 2, seed + 3, z=Z / 14)
    c = np.asarray(clair) * (.90 + .35 * bruit(x / 9, y / 9, 3, seed + 6, z=Z / 9))[..., None]
    c = melange(c, tache, .9 * sstep(dens, dens + .10, f) + .35 * sstep(.15, .5, bruit(x / 7, y / 7, 3, seed + 9, z=Z / 7)))
    F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)]
    return peint_(mesh("oeuf", np.stack([x, y, Z], -1).reshape(-1, 3), F, M["nacre"]), c.reshape(-1, 3))


@cle("oeuf")
def oeuf_t():
    """Trois oeufs de caquet, tachetes, sur un peu de paille."""
    base()
    nacre("nacre", 1.0, .40)
    g = rg(5)
    o = [place(oeuf_(28, 21, (.74, .54, .36), (.26, .085, .030), 3), (-10, 0, 8), (0, -18, 0)),
         place(oeuf_(25, 18.5, (.42, .58, .60), (.080, .090, .100), 8), (23, -3, -3), (8, 38, 0)),
         place(oeuf_(23, 17, (.80, .72, .58), (.30, .17, .08), 14, dens=.38), (-4, -23, -17), (60, 66, 0))]
    L = []
    for i in range(210):
        a = g.uniform(0, 2 * PI)
        c = np.array((math.cos(a) * g.uniform(4, 36), math.sin(a) * g.uniform(4, 27) - 2, -28 + g.uniform(-7, 5)))
        d = np.array((-math.sin(a), math.cos(a) * .8, 0)) + g.normal(size=3) * (.5, .5, .22)
        l = g.uniform(11, 23)
        k = g.uniform(.6, 1.15)
        L.append(([tuple(c - d * l), tuple(c + (0, 0, g.uniform(-2, 3))), tuple(c + d * l)], g.uniform(.6, 1.1), np.array((.50, .34, .10)) * k, np.array((.78, .60, .24)) * k))
    o.append(brins(L, seed=2, n=10))
    o.append(tr([PENNE(28, 6.5, (.80, .50, .22), (.40, .12, .03), (.02, .05), .1, 3)], ((30, -24, -34), (40, -46, 0), 1))[0])
    tr(o, ((0, 0, 4), (0, 0, 0), 1.10))
    vue(52, 32, 13)
    P_("oeuf", o, (.24, .48, .44), 113, cle=(1, .96, .88), kc=2.3, g=(1, .78, .5), d=(.6, .85, 1), k=1.6, expo=1.22, av=au_sol(-.62, .85))


@cle("viande")
def viande():
    """Cote de viande crue : chair marbree, gras, os scie."""
    base()
    nacre("nacre", 1.0, .24)
    P = lisse2([(-36, 6), (-30, 25), (-10, 34), (12, 31), (28, 18), (34, -2), (27, -22), (8, -33), (-12, -30), (-24, -18), (-30, -8)], 110, True)
    v = Vol((-40, -13, -38), (40, 13, 38), .55)
    d = poly(v, P)
    D = smax(d, np.abs(v.Y) - 9 + .6 * grandit(v, 9, 1, 3) + .010 * (v.X ** 2 + v.Z ** 2) * .3, 5) + .5 * grandit(v, 6, 1, 8)
    c = v.new()
    c.add(ell((-13, -11, 2), (8.6, 4.5, 7.6)))
    k = v.mesh(D.astype(np.float32), M["nacre"], 60000)

    def f(V, N):
        x, z = V[:, 0], V[:, 2]
        q = np.min(np.hypot(x[:, None] - P[None, :, 0], z[:, None] - P[None, :, 1]), 1)
        b = bruit(x / 11, z / 11, 4, 3)
        w = bruit(x / 9 + 1.5 * b, z / 22 + b, 4, 11, ridged=True)
        c = melange((.36, .012, .018), (.64, .060, .055), .5 + 1.3 * b)
        c = melange(c, (.90, .62, .52), .85 * sstep(.70, .86, w) * sstep(4, 11, q))
        g_ = 5.6 + 3.5 * b + 4 * sstep(-10, 30, x * .5 + z)
        c = melange(c, (.90, .74, .56), sstep(g_, g_ - 1.6, q))
        c = melange(c, (.50, .05, .05), .8 * np.exp(-((q - g_ - .4) / .9) ** 2))
        r = np.hypot((x + 13) / 1.05, z - 2 + .15 * x)
        c = melange(c, (.90, .80, .62), sstep(9.8, 8.8, r))
        return melange(c, (.46, .10, .06), sstep(5.6, 4.8, r + .8 * b)) * (.85 + .3 * bruit(x / 2.4, z / 2.4, 2, 5))[:, None]
    o = [teins(k, f)]
    TR = (((0, 0, 0), (0, 0, 0), 1), ((0, 0, 0), (-16, 0, 26), 1), ((0, 0, 0), (0, -24, 0), 1.18))
    tr(o, *TR)
    vue(52, 32, 6)

    def ap(T):
        for p in ((8, -9, 20), (20, -9, 4), (-2, -9, -17)):
            halo(T, pt(p, *TR), .028, (2.0, 1.7, 1.6), .7, 1.2)
    P_("viande", o, (.20, .46, .48), 115, cle=(1, .97, .94), kc=3.6, g=(1, .66, .6), d=(.6, .9, 1), k=1.6, expo=1.2, ap=ap)


@cle("viande_cuite")
def viande_cuite():
    """Gigot grille sur l'os : croute brune, marques du gril, jus qui brille."""
    base()
    nacre("roti", 1.0, .20)
    nacre("nacre", 1.0, .5)
    v = Vol((-34, -26, -50), (34, 26, 46), .6)
    g = v.new()
    g.add(ell((0, 0, -12), (25, 20, 26)))
    g.add(ell((5, -3, -26), (19, 17, 17)), 8)
    g.add(limb([(0, 0, 0), (0, 0, 18), (0, 0, 27)], [17, 8.5, 6.2], 14), 9)
    D = g.D + grandit(v, 11, 2.0, 5) + .5 * np.abs(grandit(v, 4.5, 1.4, 9))
    b = v.new()
    b.add(limb([(0, 0, 10), (0, 0, 32), (0, 0, 42)], [3.8, 3.2, 3.6], 12))
    b.add(ell((-4.0, 0, 45), (5.4, 5, 5)), 2)
    b.add(ell((4.4, 0, 44), (5.0, 5, 4.8)), 2)
    v2 = v.mesh(D.astype(np.float32), M["roti"], 60000)

    def f(P, N):
        x, z = P[:, 0], P[:, 2]
        b_ = bruit(x / 9, z / 9, 4, 4, z=P[:, 1] / 9)
        c = melange((.34, .095, .020), (.66, .260, .060), .5 + 1.3 * b_)
        s = np.abs((((z + .55 * x + 1.5 * b_) / 10.5) % 1) - .5) * 2
        c = melange(c, (.030, .012, .006), .92 * sstep(.70, .88, s) * (N[:, 1] < -.15) * sstep(20, 8, z))
        c = melange(c, (.10, .026, .008), sstep(12, 24, z))
        return melange(c, (.86, .50, .16), .55 * sstep(.25, .5, bruit(x / 3, z / 3, 3, 14, z=P[:, 1] / 3)) * (s < .7))
    o = [teins(v2, f), teins(b_ := v.mesh((b.D + grandit(v, 6, .4)).astype(np.float32), M["nacre"], 14000), lambda P, N: melange((.86, .74, .52), (.40, .20, .08), sstep(34, 26, P[:, 2]) + .5 * bruit(P[:, 0] / 4, P[:, 2] / 4, 3, 2)))]
    TR = (((0, 0, 3), (0, 0, 0), 1.0), ((0, 0, -2), (0, 40, 0), 1.12))
    tr(o, *TR)
    vue(52, 32, 6)

    def ap(T):
        vapeur(T, (-.30, .22), .75, 4, .50, 3, (1.1, 1.0, .92))
        halo(T, pt((-9, -20, -3), *TR), .045, (2.4, 1.9, 1.2), .7, 1.2)
    P_("viande_cuite", o, (.70, .40, .18), 117, cle=(1, .95, .84), kc=4.0, g=(1, .62, .28), d=(.6, .8, 1), k=1.6, expo=1.4, ap=ap)


def poisson_(dos, flanc, ventre, nageoire_, cuit=False, seed=3):
    """Poisson entier, tete vers +X : corps ecaille, ouies, oeil, nageoires."""
    n, m = 230, 200
    u, a = np.linspace(0, 1, n), np.arange(m) / m * 2 * PI
    U, A = np.meshgrid(u, a, indexing="ij")
    h = np.interp(u, [0, .06, .22, .45, .66, .82, .93, .985, 1], [5.0, 4.4, 7.5, 14.5, 17.0, 15.2, 10.0, 4.0, .4])[:, None]
    w = np.interp(u, [0, .06, .30, .66, .84, .95, 1], [1.2, 1.8, 5.0, 9.6, 9.0, 5.0, .4])[:, None]
    x = -40 + 82 * U
    s = np.sin(A)
    e, ident = LA.ecailles(A / (2 * PI) + .25, x, 26, 3.6)
    corps_ = sstep(.80, .77, U + .035 * np.cos(A * 1.0) ** 2) * sstep(.03, .10, U)
    f = bruit(x / 10, s * 1.5, 4, seed)
    r = 1 + (.055 * e * corps_ + .02 * f)
    y, z = -np.cos(A) * w * r, s * h * r
    ou = np.exp(-((x - (24.5 - .020 * (z - 1) ** 2)) / .75) ** 2) * sstep(14, 9, np.abs(z))       # l'ouie
    bo = np.exp(-((z + 2.2 - .10 * (x - 42)) / .7) ** 2) * sstep(33, 36, x)                       # la bouche
    y = y * (1 - .12 * ou - .30 * bo)
    z = z + .004 * (x - 5) ** 2 * (x < 5) + .5
    c = melange(ventre, flanc, sstep(-.85, -.15, s + .25 * f))
    c = melange(c, dos, sstep(.10, .75, s + .35 * f))
    c = c * (1 - corps_[..., None] * (1 - (.55 + .75 * e))[..., None]) * (1 + .22 * (ident - .5) * corps_)[..., None]
    c = melange(c, np.asarray(dos) * .35, .85 * np.maximum(ou, bo))
    if cuit:
        q = np.abs((((x + .5 * z) / 11) % 1) - .5) * 2
        c = melange(c, (.025, .012, .008), .9 * sstep(.68, .86, q + .12 * f) * sstep(-32, -26, x))
        c = melange(c, (.04, .018, .010), .75 * sstep(.15, .45, f))
    F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)]
    o = [peint_(mesh("poisson", np.stack([x, y, z], -1).reshape(-1, 3), F, M["ecaille"]), c.reshape(-1, 3))]
    Q = getV(o[0])
    if (getN(o[0]) * (Q - (0, 0, 0))).sum(1).mean() < 0:
        o[0].data.flip_normals()
    n0, n1 = np.asarray(nageoire_) * .55, np.asarray(nageoire_) * 1.35
    o.append(voile_([(-39, 0, 4), (-41, 0, 7.4), (-39, 0, 11)], [(-60, -1, -13), (-49, 0, 9.5), (-61, 1, 30)], n0, n1, 17, amp=.7, dents=.16))
    o.append(voile_([(-14, 0, 14), (2, 0, 17), (18, 0, 16.5)], [(-27, 1, 19), (-12, 0, 32), (12, 0, 29)], n0, n1, 13, amp=.6, dents=.2))
    o.append(voile_([(-20, 0, -9), (-13, 0, -11), (-6, 0, -14)], [(-33, 0, -16), (-24, 0, -22), (-13, 0, -24)], n0, n1, 8, amp=.5, dents=.2))
    o.append(voile_([(19, -9, -2), (20, -9, -5), (20, -9, -8)], [(2, -14, 2), (0, -15, -7), (6, -14, -15)], n0, n1 * 1.1, 8, amp=.6, dents=.2))
    o.append(place(H.blob((0, 0, 0), 1, "oeil", sub=4), (31.6, -7.2, 4.2), (0, 0, 0), (3.3, 1.6, 3.3)))
    o.append(place(H.blob((0, 0, 0), 1, "pup", sub=3), (31.9, -8.5, 4.2), (0, 0, 0), (1.7, .7, 1.7)))
    return o


@cle("poisson")
def poisson():
    """Poisson frais, argent et vert, qui se tord."""
    base()
    nacre("ecaille", 1.05, .20)
    nacre("nacre", 1.0, .35)
    mk("oeil", (.90, .66, .16), .10, edge=0)
    mk("pup", (.004, .004, .008), .05, edge=0)
    o = poisson_((.030, .130, .150), (.42, .56, .58), (.80, .78, .70), (.60, .24, .12))
    TR = (((4, 0, 0), (0, 0, -14), 1), ((0, 0, 0), (0, -30, 0), 1.0))
    tr(o, *TR)
    vue(52, 32, 6)

    def av(T):
        for i, (r, k) in enumerate(((.95, .5), (.72, .7))):
            anneau(T, (0, -.42), r, .035, (.12, .42, .60), .34, k, 3 + i)

    def ap(T):
        gouttes(T, [((.35, .30), .30), ((-.45, .35), .25), ((-.2, -.45), .28)], 5, 34, (.007, .026))
        halo(T, pt((30.6, -10, 5.6), *TR), .018, (3, 3, 3), 1, 1.3)
    P_("poisson", o, (.16, .44, .72), 119, cle=(1, .98, .94), kc=3.6, g=(.8, .95, 1), kg=7, d=(.55, .85, 1), kd=8, k=1.5, expo=1.3, av=av, ap=ap)


@cle("poisson_cuit")
def poisson_cuit():
    """Poisson grille embroche sur une branche, herbes et fumet."""
    base()
    nacre("ecaille", 1.0, .30)
    nacre("nacre", 1.0, .5)
    mk("oeil", (.86, .80, .66), .4, edge=0)
    mk("pup", (.30, .26, .20), .5, edge=0)
    ecorce("ecorce", (.150, .085, .045))
    o = poisson_((.200, .070, .018), (.62, .270, .060), (.80, .48, .16), (.30, .11, .03), True, 8)
    b = [tu([(-66, 1, 2), (-44, 1, 3.5), (-30, -1, 5)], [2.5, 2.4, 2.2], 14, "ecorce", 30), tu([(36, 0, 1), (48, 0, 0), (66, 0, 1.5)], [2.3, 2.2, .3], 14, "ecorce", 30)]
    o += [displace_(k, .5, 4, 3) for k in b]
    mk("tige", (.16, .26, .06), .6)
    TR = (((0, 0, 0), (0, 0, 10), 1), ((0, 0, -3), (0, 42, 0), .92))
    tr(o, *TR)
    vue(52, 32, 4)

    def ap(T):
        vapeur(T, (.02, .15), .78, 6, .50, 3, (1.1, 1.0, .90))
    P_("poisson_cuit", o, (.62, .26, .16), 121, cle=(1, .95, .84), kc=4.0, g=(1, .60, .28), d=(1, .72, .5), kd=6, k=1.7, expo=1.4, ap=ap)


@cle("pain")
def pain():
    """Miche fendue de trois coups de lame, une tranche devant."""
    base()
    nacre("nacre", 1.0, .55)
    v = Vol((-46, -34, -26), (46, 34, 34), .6)
    r = np.sqrt((v.X / 42) ** 2 + (v.Y / 30) ** 2 + (np.maximum(v.Z + 8, (v.Z + 8) * 1.7) / 35) ** 2)
    D = (r - 1) * 26 + grandit(v, 14, 1.6, 3)
    ligne = lambda x, y, i: np.abs(x - i * 21 + .62 * y + 1.2 * np.sin(y * .3 + i)) + .016 * y ** 2
    ent = np.minimum(np.minimum(ligne(v.X, v.Y, -1), ligne(v.X, v.Y, 0)), ligne(v.X, v.Y, 1)) + 0 * v.Z
    h = sstep(0, 12, v.Z)
    D = D + 7.0 * np.exp(-(ent / 4.4) ** 2) * h - 2.6 * np.exp(-((ent - 7.0) / 2.0) ** 2) * h
    b = v.mesh(D.astype(np.float32), M["nacre"], 70000)

    def f(P, N):
        x, y, z = P.T
        n = bruit(x / 8, y / 8, 4, 4, z=z / 8)
        c = melange((.150, .040, .008), (.400, .145, .030), .55 + 1.2 * n)
        q = np.minimum(np.minimum(ligne(x, y, -1), ligne(x, y, 0)), ligne(x, y, 1))
        c = melange(c, (.070, .016, .004), .9 * np.exp(-((q - 7.4) / 1.6) ** 2) * sstep(0, 8, z))
        c = melange(c, (.70, .44, .19), sstep(5.6, 3.6, q) * sstep(0, 8, z))
        return melange(c, (.74, .62, .46), .60 * sstep(.12, .42, bruit(x / 3, y / 3, 4, 9, z=z / 3) + .5 * bruit(x / 22, y / 22, 2, 2)) * sstep(.1, .7, N[:, 2]) * (q > 5))
    o = [teins(b, f)]
    P = lisse2([(-19, -14), (-20, 2), (-13, 13), (0, 17), (13, 13), (20, 2), (19, -14), (0, -17)], 80, True)
    v = Vol((-23, -6, -20), (23, 6, 20), .45)               # la tranche
    d = poly(v, P)
    t = bruit_v(v, 3.4, 1, 21, 3)
    T_ = np.maximum(smax(d, np.abs(v.Y) - 3.8, 1.2), -np.maximum(-(d + 3), .30 - t) * 2.5) + .3 * grandit(v, 5, 1, 4)
    k = v.mesh(T_.astype(np.float32), M["nacre"], 40000)

    def f2(V, N):
        q = np.min(np.hypot(V[:, :1] - P[None, :, 0], V[:, 2:] - P[None, :, 1]), 1)
        return melange(np.array((.60, .38, .17)) * (.80 + .8 * bruit(V[:, 0] / 3, V[:, 2] / 3, 3, 7))[:, None], (.17, .050, .012), sstep(2.9, 1.3, q))
    o += tr([teins(k, f2)], ((0, 0, 0), (-24, 0, 14), .95), ((-20, -36, -17), (0, 0, 0), 1))
    tr(o, ((2, 4, 0), (0, 0, 0), 1.08))
    vue(52, 32, 24)
    P_("pain", o, (.22, .40, .66), 123, cle=(1, .95, .84), kc=3.8, g=(1, .72, .4), d=(.6, .82, 1), k=1.6, expo=1.30, av=au_sol(-.60, .9))


def penne(L, w, tige, bas_, haut, seed=0, courbe=.08, barres=0.0, duvet=.16):
    """Vraie plume : tuyau, barbes une a une, breches, duvet au pied. Base a l'origine, vers +Z."""
    g = rg(seed)
    t = np.linspace(0, 1, 60)
    P = np.stack([courbe * L * t ** 2, -.05 * L * np.sin(PI * t), L * t], 1)
    o = [teins(tu(P, np.linspace(1.35, .25, 60) * L / 96, 8, "nacre"), lambda V, N: melange(tige, haut, V[:, 2] / L * .8))]
    B_ = []
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    for s in (-1, 1):
        tr_ = [(g.uniform(.35, .9), g.uniform(.010, .022)) for _ in range(3)]                # breches
        for i in range(150):
            u = .17 + .815 * i / 149
            if u < .17 + duvet * .4 and g.random() < .3:
                continue
            j = min(59, int(u * 59))
            v = np.array((T_[j][2], 0, -T_[j][0])) * s
            l = w * (.80 if s < 0 else 1.0) * (math.sin(PI * min(1, (u - .15) * 1.02 + .10)) ** .55) * (1 - .80 * max(0, u - .82) / .18)
            m = sum(math.exp(-((u - c) / q) ** 2) * (1 if u > c else -1) for c, q in tr_)
            a = math.radians(52 - 26 * u) + .16 * m + g.normal() * .02
            if u < .17 + duvet:                             # duvet ebouriffe
                a, l = a + g.normal() * .35, l * g.uniform(.5, .95)
            d = v * math.sin(a) + T_[j] * math.cos(a)
            k = P[j] + (T_[j] * (u * 59 - j) * L / 59)
            c = np.asarray(bas_) + (np.asarray(haut) - np.asarray(bas_)) * sstep(.25, .95, u)
            if barres:
                c = c * (1 - barres * float(sstep(.10, .55, math.sin(u * 46))))
            if u < .17 + duvet:
                c = np.array((.62, .54, .46)) * .8
            B_.append(([tuple(k), tuple(k + d * l * .5 + (0, -l * .10, 0)), tuple(k + d * l + T_[j] * l * .16 + (0, l * .02, 0))], L * .0088, c * .85, np.minimum(c * 1.25, 1)))
    return o + [brins(B_, seed=seed, n=8, creux=.15, bruit_=.10)]


# ------------------------------------------------------------------ plats
def lamelle(r, c0=(.80, .68, .50), c1=(.36, .19, .09), e=1.6):
    """Tranche de champignon : silhouette, peau brune, lamelles."""
    P = lisse2([(-r, r * .05), (-r * .75, r * .62), (0, r * .92), (r * .75, r * .62), (r, r * .05), (r * .42, -r * .02), (r * .30, -r * .85), (-r * .30, -r * .85), (-r * .42, -r * .02)], 60, True)
    k = relief(P, e, "nacre", 1.2, max(.3, r * .05), True, 3500, .9)

    def f(V, N):
        q = np.min(np.hypot(V[:, :1] - P[None, :, 0], V[:, 2:] - P[None, :, 1]), 1)
        c = melange(c0, c1, sstep(r * .16, r * .05, q) * (V[:, 2] > r * .02))
        return melange(c, c1, .7 * np.exp(-((V[:, 2] - r * .16) / (r * .09)) ** 2) * (np.abs(V[:, 0]) < r * .8))
    return teins(k, f)


@cle("omelette")
def omelette():
    """Omelette pliee, doree, qui deborde de champignons, sur une planche ronde."""
    base()
    nacre("nacre", 1.0, .34)
    bois("wood", (.150, .078, .036))
    v = Vol((-46, -34, -6), (46, 30, 26), .55)
    x, y = v.X, v.Y + 4
    r = np.sqrt((x / 40) ** 2 + (np.minimum(y - 14, 0) / 38) ** 2)                           # demi-lune : le pli derriere
    D = np.maximum(np.maximum((r - 1) * 30, y - 16 + .004 * x ** 2), 0) + 0
    e = 6.0 + 3.5 * np.sin(np.clip(1.2 - r, 0, 1.2) * 1.4) + 1.6 * grandit(v, 10, 1, 4)
    h = np.abs(v.Z - 7 - 1.2 * grandit(v, 14, 1, 9)) - e
    D = smax(np.maximum((r - 1) * 30, y - 16 + .004 * x ** 2) + 1.2 * grandit(v, 8, 1, 2), h, 6)
    fe = np.abs(v.Z - 6.2 - .7 * np.sin(x * .3)) - .7                                          # la fente entre les deux feuilles
    D = np.maximum(D, -np.maximum(fe, y + 8 - 0 * x))
    k = v.mesh((D + .35 * grandit(v, 3, 1, 6)).astype(np.float32), M["nacre"], 70000)

    def f(P, N):
        b = bruit(P[:, 0] / 7, P[:, 1] / 7, 4, 5, z=P[:, 2] / 7)
        c = melange((.88, .520, .070), (1.0, .720, .200), .5 + 1.2 * b)
        return melange(c, (.46, .170, .025), .85 * sstep(.10, .45, b + .25 * bruit(P[:, 0] / 2.5, P[:, 1] / 2.5, 2, 8)) * sstep(8, 14, P[:, 2]))
    o = [teins(k, f)]
    g = rg(4)
    for i in range(9):                                      # ce qui deborde devant
        a = -90 + (i - 4) * 15 + g.normal() * 3
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        o += tr([lamelle(g.uniform(7, 9.5))], ((0, 0, 0), (g.uniform(-70, -20), g.uniform(-30, 30), 0), 1), ((c * 37, s * 27 + 6, 7 + g.uniform(-1, 2)), (0, 0, a + 90), 1))
    for x_, y_, z_, r_ in ((-14, -8, 18.5, 10), (6, -13, 18.5, 9), (17, 0, 18, 8.5)):
        o += tr([lamelle(r_)], ((0, 0, 0), (-68, 0, g.uniform(-50, 50)), 1), ((x_, y_, z_), (0, 0, 0), 1))
    for i in range(46):                                     # ciboulette
        p = (g.uniform(-28, 28), g.uniform(-22, 8), 18.6 - g.random())
        d = g.normal(size=3) * (1, 1, .15)
        d = d / np.linalg.norm(d) * 1.9
        o.append(teins(tu([np.asarray(p) - d, np.asarray(p) + d], [.62, .62], 6, "nacre", 4), lambda P, N: np.tile((.12, .42, .05), (len(P), 1))))
    o.append(place(bosse_(lathe([(.01, -5), (45, -5), (47.5, -3.4), (48, -1), (46.4, .6), (43, .2), (40, -1.2), (.01, -1.2)], 120, M["wood"]), .5, 8), (0, -2, 0), (0, 0, 0), (1, .92, 1)))
    o.append(H.limb([(40, 10, -2.4), (56, 20, -2.4), (66, 26, -2.4)], [6, 4.4, 5.4], "wood", 14, 30, .4))
    tr(o, ((-2, 0, -5), (0, 0, 0), 1.02))
    vue(52, 32, 38)

    def ap(T):
        vapeur(T, (-.05, .20), .70, 6, .42, 3, (1.1, 1.0, .9))
    P_("omelette", o, (.24, .44, .50), 125, cle=(1, .96, .88), kc=3.4, g=(1, .75, .4), d=(.6, .85, 1), k=1.6, expo=1.2, av=au_sol(-.48, .95, .2), ap=ap)


@cle("soupe")
def soupe():
    """Ecuelle de bois, soupe de courge orange, creme en spirale, cuillere."""
    base()
    bois("wood", (.180, .088, .036))
    nacre("bouillon", 1.0, .16)
    nacre("nacre", 1.0, .4)
    o = [bol(43, 35, "wood", 3.0, .5, 120, .7, 3)]
    for z in (6, 10, 28):                                   # filets tournes
        o.append(place(bague_plate(np.interp(z, [0, 15, 28, 34], [21, 34.5, 41.2, 42.6]), .8, .5, "wood"), (0, 0, z)))

    def f(x, y):
        r, a = np.hypot(x, y), np.arctan2(y, x)
        b = bruit(x / 9, y / 9, 4, 3)
        c = melange((.54, .090, .004), (.80, .195, .010), .5 + 1.2 * b)
        s = np.abs(((r / 9.5 - a / (2 * PI) + .15 * b) % 1) - .5) * 2
        k = sstep(.62, .82, s) * sstep(27, 21, r) * sstep(2.0, 5.0, r)
        return .5 * k + .5 * b, melange(c, (1.0, .86, .62), k)
    o.append(disque(39.6, 27.5, f, "bouillon"))
    g = rg(5)
    for i in range(9):                                      # graines grillees
        a, q = g.uniform(0, 2 * PI), g.uniform(6, 26)
        k = place(H.blob((0, 0, 0), 1, "nacre", sub=3), (0, 0, 0), (0, 0, 0), (3.6, 2.2, 1.0))
        o.append(place(teins(k, lambda P, N: np.tile((.30, .36, .09), (len(P), 1))), (math.cos(a) * q, math.sin(a) * q, 28.8), (0, 0, g.uniform(0, 180))))
    for i in range(3):
        o.append(tr([feuille_v(11, 4, (.10, .42, .05), i)], ((0, 0, 0), (72, 0, 0), 1), ((-4 + i * 2, -2, 29.5), (0, 0, i * 110), 1))[0])
    c = Vol((-14, -10, -6), (14, 12, 6), .45)                # la cuillere, dedans
    q = np.sqrt((c.X / 8.5) ** 2 + ((c.Y) / 6.5) ** 2 + (c.Z / 4.2) ** 2)
    k = [c.mesh(np.maximum(np.abs((q - 1) * 5) - .7, c.Z - .5).astype(np.float32), M["wood"], 6000), H.limb([(7, 0, 0), (20, 0, 4), (38, 0, 9), (52, 0, 12)], [1.6, 1.7, 1.9, 2.8], "wood", 12, 40, .25)]
    o += tr(k, ((0, 0, 0), (0, -26, 32), 1), ((14, 8, 27.5), (0, 0, 0), 1))
    tr(o, ((0, 0, -18), (0, 0, 0), 1.06))
    vue(52, 32, 33)

    def ap(T):
        vapeur(T, (-.10, .20), .72, 3, .50, 3)
    P_("soupe", o, (.18, .36, .66), 127, cle=(1, .96, .88), kc=3.6, g=(1, .68, .32), d=(.55, .8, 1), k=1.5, expo=1.25, av=au_sol(-.70, .75), ap=ap)


@cle("ragout")
def ragout():
    """Terrine de gres vert sombre : morceaux de viande, carottes, sauce brune."""
    base()
    matiere("email", (.030, .085, .070), .20, vernis=.9, lo=.4, hi=2.2, relief=.35, clair=(.42, .26, .12), creux=.9, ao=8, patine=(.20, .10, .045), seuil=.40)
    nacre("sauce", 1.0, .12)
    nacre("nacre", 1.0, .24)
    o = [bol(42, 34, "email", 4.0, .62, 120, .9, 8)]
    for s in (-1, 1):                                       # deux oreilles
        o.append(tu([(s * 38, -8, 25), (s * 50, -7, 28), (s * 52, 0, 28), (s * 50, 7, 28), (s * 38, 8, 25)], [3.6, 3.4, 3.2, 3.4, 3.6], 12, "email", 40))

    def f(x, y):
        b = bruit(x / 8, y / 8, 4, 3)
        return 1.0 * b, melange((.120, .030, .008), (.360, .120, .026), .5 + 1.2 * b)
    o.append(disque(38.5, 26, f, "sauce"))
    g = rg(12)

    def bout(P, N, c0=(.20, .060, .020), c1=(.50, .190, .070)):
        b = bruit(P[:, 0] / 3.5, P[:, 1] / 9, 4, 4, z=P[:, 2] / 3.5)
        return melange(c0, c1, .5 + 1.3 * b)
    for i, (x, y, z, s) in enumerate(((-16, -8, 31, 19), (7, -17, 31, 17), (12, 5, 33, 20), (-6, 14, 32, 17), (-24, 10, 29, 13), (27, -6, 29, 12))):
        k = rock(300 + i, (s * 1.25, s, s * .95), 16, 5, .62, .92, .06, .09, M["nacre"])
        o.append(place(teins(k, bout), (x, y, z), tuple(g.uniform(0, 360, 3))))
    for i, (x, y, z) in enumerate(((-4, -26, 30), (-29, -8, 30), (23, -17, 30), (-1, -3, 35), (24, 14, 31), (-14, 24, 30))):      # rondelles de carotte
        k = lathe([(.01, -2.2), (5.6, -2.2), (6.6, -1.2), (6.6, 1.2), (5.6, 2.2), (.01, 2.2)], 30, M["nacre"])
        teins(k, lambda P, N: melange((.62, .110, .006), (.82, .230, .022), sstep(3.2, 2.2, np.hypot(P[:, 0], P[:, 1]))) * (.85 + .3 * bruit(P[:, 0] / 2, P[:, 1] / 2, 2, i))[:, None])
        o.append(place(k, (x, y, z), (g.uniform(-45, 25), g.uniform(-30, 30), 0)))
    for i in range(16):                                     # pois
        a, q = g.uniform(0, 2 * PI), 33 * g.random() ** .5
        o.append(teins(H.blob((math.cos(a) * q, math.sin(a) * q, 28.6), 2.5, "nacre", sub=3), lambda P, N: np.tile((.22, .46, .07), (len(P), 1))))
    for i in range(5):
        o.append(tr([feuille_v(13, 4.5, (.08, .30, .05), i + 3)], ((0, 0, 0), (62, 0, 0), 1), ((2, -5, 41), (0, 0, i * 72), 1))[0])
    tr(o, ((0, 0, -18), (0, 0, 8), .95))
    vue(52, 32, 33)

    def ap(T):
        vapeur(T, (.05, .30), .62, 9, .50, 3, (1.1, 1.0, .9))
    P_("ragout", o, (.70, .34, .20), 129, cle=(1, .95, .86), kc=4.2, g=(1, .62, .3), d=(.55, .85, 1), kd=8, k=1.6, expo=1.45, av=au_sol(-.68, .8), ap=ap)


@cle("tarte")
def tarte():
    """Tarte aux baies : bord pince, croisillons dores, une part deja partie."""
    base()
    nacre("nacre", 1.0, .42)
    gemme("pulpe", (.10, .000, .022), (.62, .012, .070), (1, .42, .36), .80, .10, .10, .35)
    nacre("jus", 1.0, .10)

    def pate(P, N):
        b = bruit(P[:, 0] / 6, P[:, 1] / 6, 4, 4, z=P[:, 2] / 6)
        c = melange((.38, .115, .016), (.66, .270, .055), .5 + 1.1 * b)
        return melange(c, (.17, .038, .007), .8 * sstep(.05, .5, b + .3 * N[:, 2] - .15))
    v = Vol((-50, -50, -2), (50, 50, 18), .62)
    r, a = np.hypot(v.X, v.Y), np.arctan2(v.Y, v.X)
    fo = np.maximum(r - 39 - v.Z * .55, np.abs(v.Z - 6.5) - 6.5)
    fo = np.maximum(fo, -np.maximum(r - 36.5 - v.Z * .5, 2.6 - v.Z))                          # la caisse
    bo = np.hypot(r - 44.5 - 1.0 * np.cos(a * 26), (v.Z - 13.4) * 1.0) - 4.0 - .9 * np.cos(a * 26)     # l'ourlet pince
    ang = np.abs(np.arctan2(v.X - 2, -(v.Y + 2)))
    cou = (.42 - ang) * np.maximum(np.hypot(v.X - 2, v.Y + 2), 2)                              # > 0 : la part partie
    D = np.maximum(smin(fo, bo, 1.2) + .35 * grandit(v, 5, 1, 3), cou)
    o = [teins(v.mesh(D.astype(np.float32), M["nacre"], 70000), pate)]
    ga = np.maximum(np.maximum(r - 36, np.abs(v.Z - 6) - 4.6 + .8 * grandit(v, 4, 1, 8)), cou + .3)
    o.append(teins(v.mesh(ga.astype(np.float32), M["jus"], 30000), lambda P, N: melange((.16, .002, .012), (.42, .010, .040), .5 + 1.4 * bruit(P[:, 0] / 4, P[:, 1] / 4, 3, 5, z=P[:, 2] / 4))))
    g, pris = rg(3), []
    for i in range(900):
        q, b = 34.5 * g.random() ** .5, g.uniform(0, 2 * PI)
        p = np.array((math.cos(b) * q, math.sin(b) * q))
        if abs(math.atan2(p[0] - 2, -(p[1] + 2))) * math.hypot(p[0] - 2, p[1] + 2) < .42 * math.hypot(p[0] - 2, p[1] + 2) + 2.2 or any(np.hypot(*(p - k)) < 5.4 for k in pris):
            continue
        pris.append(p)
        o.append(boule((p[0], p[1], 10.6 + g.uniform(-.8, .8)), g.uniform(2.9, 3.6), "pulpe", 3))
    for s in (0, 1):                                        # croisillons
        for i in range(-2, 3):
            e = i * 14.5 + 3
            l = math.sqrt(max(0, 41 ** 2 - e * e))
            t = np.linspace(-l, l, 90)
            P = np.stack([t, 0 * t + e, 14.2 + 1.5 * np.sin((t + (7.2 if s else 0)) / 14.5 * PI + i * PI) * (1 if s else -1)], 1)
            k = ruban([tuple(q) for q in P[::6]], np.full(6, 3.4), "nacre", ((.8, .5, .2),) * 3, .15, .03, 80, 7, 2.2, i, ax=(0, 1, 0))
            place(k, (0, 0, 0), (0, 0, 40 + 90 * s))
            V = getV(k)
            ok = np.abs(np.arctan2(V[:, 0] - 2, -(V[:, 1] + 2))) > .42
            F = [tuple(f.vertices) for f in k.data.polygons if all(ok[j] for j in f.vertices)]
            n_ = mesh("bande", V, F, M["nacre"])
            bpy.data.objects.remove(k)
            o.append(teins(n_, pate))
    o.append(boule((4, -30, 2.4), 3.4, "pulpe", 3)), o.append(boule((-3, -40, 2.4), 3.1, "pulpe", 3))
    tr(o, ((0, 0, 0), (0, 0, 22), 1.0), ((0, 1, -8), (0, 0, 0), 1.0))
    vue(52, 32, 47)

    def ap(T):
        vapeur(T, (-.15, .10), .75, 12, .32, 3, (1.1, 1.0, .92))
    P_("tarte", o, (.20, .44, .46), 131, cle=(1, .95, .86), kc=3.6, g=(1, .70, .36), d=(.6, .85, 1), k=1.6, expo=1.3, av=au_sol(-.50, .95, .25), ap=ap)


@cle("fromage")
def fromage():
    """Meule entamee : croute brune, pate jaune a trous ; la part a cote."""
    base()
    nacre("nacre", 1.0, .40)

    def coupe_(R, h, ang, garde, seed):
        """garde : +1 la meule sans la part, -1 la part seule."""
        v = Vol((-R - 2, -R - 2, -2), (R + 2, R + 2, h + 2), .6)
        r = np.hypot(v.X, v.Y)
        D = smax(r - R + 1.2 * ((v.Z - h / 2) / (h / 2)) ** 2, np.abs(v.Z - h / 2) - h / 2, 2.5) + .4 * grandit(v, 8, 1, seed)
        c = (ang - np.abs(np.arctan2(v.X, -v.Y))) * np.maximum(r, 1)
        K = np.maximum(D, c * garde + .2)
        n, k = rg(seed), v.new()
        for i in range(26):
            s = n.choice((-1, 1))
            q, b = n.uniform(5, R - 6), s * ang
            e = n.uniform(1.6, 5.0)
            k.add(ell((math.sin(b) * q, -math.cos(b) * q, n.uniform(5, h - 5)), (e, e, e * .85)))
        K = np.maximum(K, -k.D)
        o = v.mesh(K.astype(np.float32), M["nacre"], 70000)

        def f(P, N):
            r_ = np.hypot(P[:, 0], P[:, 1])
            b = bruit(P[:, 0] / 9, P[:, 1] / 9, 4, 4, z=P[:, 2] / 9)
            q = np.minimum(np.minimum(R - r_, P[:, 2]), h - P[:, 2])
            c_ = melange((.94, .580, .110), (1.0, .740, .260), .5 + b)
            c_ = melange(c_, (.80, .40, .06), sstep(5.0, 2.6, q))
            j = melange((.40, .130, .030), (.66, .270, .070), .5 + 1.3 * b)
            j = melange(j, (.72, .62, .46), .6 * sstep(.25, .5, bruit(P[:, 0] / 4, P[:, 1] / 4, 3, 9, z=P[:, 2] / 4)))
            return melange(c_, j, sstep(2.2, 1.4, q))
        return teins(o, f)
    a = coupe_(42, 27, .46, 1, 3)
    b = coupe_(42, 27, .30, -1, 7)
    o = [place(a, (-4, 6, 0), (0, 0, 24))]
    o += tr([b], ((0, 30, 0), (0, 0, 0), 1), ((0, 0, 0), (0, 0, -62), .98), ((34, -24, 0), (0, 0, 0), 1))
    tr(o, ((-7.5, 0, -12.4), (0, 0, 0), .90))
    vue(52, 32, 30)
    P_("fromage", o, (.40, .34, .66), 133, cle=(1, .96, .88), kc=3.4, g=(1, .74, .36), d=(.6, .8, 1), k=1.5, expo=1.15, av=au_sol(-.52, .95, .2))


@cle("festin")
def festin():
    """Festin de l'aube : volaille rotie sur un plat d'or, raisins, pommes, et le jour derriere."""
    base()
    nacre("roti", 1.0, .20)
    nacre("nacre", 1.0, .4)
    dore("plat", (.62, .33, .080), .24)
    gemme("grain_r", (.045, .004, .070), (.28, .035, .36), (.95, .62, 1), .8, .10, .08, .3)
    mk("tige", (.20, .13, .05), .6)
    mk("os_", (.80, .70, .52), .5)
    v = Vol((-40, -30, -4), (40, 30, 44), .6)
    g = v.new()
    g.add(ell((0, 0, 15), (25, 18, 14.5)))
    g.add(ell((7, 0, 20), (17, 15, 13)), 8)                  # le brechet
    for s in (-1, 1):
        g.add(ell((-13, s * 13, 17), (12, 7.5, 9.5)), 4)      # cuisses
        g.add(limb([(-18, s * 14, 20), (-28, s * 11, 27), (-34, s * 9, 31)], [6.5, 3.8, 2.8], 14), 3.5)
        g.add(limb([(15, s * 15, 15), (3, s * 19, 13), (13, s * 20, 10)], [4.4, 3.8, 2.6], 16), 3)
    D = g.D + grandit(v, 9, 1.4, 5) + .35 * np.abs(grandit(v, 3.5, 1.4, 9))

    def cuit(P, N):
        b = bruit(P[:, 0] / 8, P[:, 1] / 8, 4, 4, z=P[:, 2] / 8)
        c = melange((.32, .078, .010), (.60, .205, .032), .5 + 1.2 * b)
        return melange(c, (.115, .024, .005), .85 * sstep(.05, .45, b + .35 * sstep(18, 34, P[:, 2])))
    o = [teins(v.mesh(D.astype(np.float32), M["roti"], 70000), cuit)]
    for s in (-1, 1):
        o.append(H.limb([(-32, s * 9.5, 30), (-39, s * 8, 34)], [1.9, 2.3], "os_", 10, 16, .2))
        o.append(H.blob((-40, s * 8, 35), (3.0, 3.2, 2.6), "os_", sub=3))
    r = rg(6)
    for (cx, cy, cz), n in (((26, -20, 14), 24), ((-33, -17, 8), 15)):      # raisins
        for i in range(n):
            p = np.array((cx, cy, cz)) + r.normal(size=3) * (6.0, 4.0, 5.0)
            o.append(boule(tuple(p), r.uniform(3.4, 4.3), "grain_r", 3))
    for x, y, c in ((2, -27, (.62, .030, .018)), (-14, -28, (.52, .56, .07))):                # pommes
        k = H.blob((0, 0, 0), 9, "roti", sub=5)
        P = getV(k)
        q = np.hypot(P[:, 0], P[:, 1])
        P[:, 2] += -3.4 * np.exp(-(q / 3) ** 2) * np.sign(P[:, 2] + 1e-3)
        setV(k, P)
        teins(k, lambda P, N, c=c: melange(np.asarray(c), (.82, .52, .10), sstep(.05, .5, bruit(np.arctan2(P[:, 1], P[:, 0]) * 3, P[:, 2] / 14, 3, 7))))
        o.append(place(k, (x, y, 8), (12, 8, 0)))
        o.append(tu([(x, y - 1, 13), (x + 1, y - 1.5, 18), (x + 3, y - 2, 21)], [.8, .6, .8], 7, "tige", 12))
    for i in range(12):                                     # feuillage sous la bete
        a = i * 30 + r.uniform(-9, 9)
        k = feuille_v(18, 6.5, (.09, .32, .045), i)
        o.append(tr([k], ((0, 0, 0), (-68, 0, 0), 1), ((0, 0, 3), (0, 0, 0), 1), ((math.sin(math.radians(a)) * -24, math.cos(math.radians(a)) * 20, 0), (0, 0, a), 1))[0])
    o.append(place(lathe([(.01, -5), (22, -5), (24, -3), (30, -1), (44, 1), (49, 3.6), (50.5, 5.4), (49.5, 6.2), (46, 4.4), (42, 3), (.01, 2)], 140, M["plat"]), (0, -4, 0), (0, 0, 0), (1, .80, 1)))
    a = np.linspace(0, 2 * PI, 61)[:-1]
    o += [boule((math.cos(t) * 48.6, math.sin(t) * 48.6 * .80 - 4, 5.8), 1.25, "plat", 2) for t in a]
    tr(o, ((0, 0, -13), (0, 0, 0), 1.02))
    vue(52, 32, 24)

    def av(T):
        rayons(T, (0, .10), (2.0, 1.15, .40), 1.1, 5, 5, 1.2)
        halo(T, (0, .20), .75, (1.4, .72, .22), .8, 1.7)

    def ap(T):
        etoile(T, (.66, -.30), .11, (2.8, 2.2, 1.3), .9, 14)
        poussiere(T, 22, (2.2, 1.4, .5), 3)
        vapeur(T, (-.05, .42), .50, 12, .35, 3, (1.2, 1.0, .75))
    P_("festin", o, (.86, .44, .36), 135, cle=(1, .95, .84), kc=3.8, g=(1, .68, .3), kg=8, d=(1, .72, .46), kd=8, k=1.5, expo=1.35, av=av, ap=ap)


# ------------------------------------------------------------------ potions
def fiole(prof, liq, niveau, vitre="vitre", ep=1.5, forme=None, onde=.6, penche=.10, n=90, seg=96):
    """Fiole : profil (r, z) lisse du fond au goulot, liquide jusqu'au niveau. forme : deforme les sommets."""
    q = spline(np.array([(r, z, 0) for r, z in prof], float), n)[:, :2]
    v = lathe([(max(.01, r), z) for r, z in q], seg, M[vitre], cap=False)
    z0 = q[0, 1] + ep
    d = [(max(.01, r - ep), max(z, z0)) for r, z in q if z < niveau]
    r = max(.01, float(np.interp(niveau, q[:, 1], q[:, 0])) - ep)
    l = lathe([(.01, z0)] + d + [(r, niveau), (r * .8, niveau - .3), (r * .4, niveau - .3), (.01, niveau - .3)], seg, M[liq])
    P = getV(l)
    P[:, 2] += (P[:, 2] > niveau - 1.2) * (P[:, 0] * penche + onde * np.sin(P[:, 0] * .4 + P[:, 1] * .2))
    setV(l, P)
    o = [v, l]
    if forme:
        for k in o:
            setV(k, forme(getV(k)))
    return o


def bouchon(z, r, h, mat="liege", seed=0):
    return displace_(lathe([(.01, z), (r * .92, z), (r, z + h * .35), (r * 1.22, z + h * .45), (r * 1.26, z + h * .86), (r * 1.1, z + h * .98), (.01, z + h)], 30, M[mat]), .5, 3, seed)


def bulles(n, R, z0, z1, mat, seed=0, forme=None, r=(.7, 2.3)):
    """Bulles collees a l'interieur du verre, cote camera. R : rayon selon z."""
    g = rg(seed)
    o = []
    for i in range(n):
        z, a = g.uniform(z0, z1), g.uniform(-1.1, 1.1)
        q = R(z) - 1.4
        p = np.array([[math.sin(a) * q, -math.cos(a) * q, z]])
        o.append(boule(tuple((forme(p) if forme else p)[0]), g.uniform(*r), mat, 3))
    return o


def fond_potion(T, c, coul, k=.8):
    halo(T, c, .70, coul, k, 1.6)


@cle("p_vie")
def p_vie():
    """Potion de vie : panse ronde, sang clair, coeur de laiton pendu au col."""
    base()
    gemme("sang", (.13, .000, .006), (.80, .010, .022), (1, .24, .14), 1.35, .045, .08, .55)
    gemme("bulle", (.60, .04, .04), (1, .36, .26), (1, .82, .70), 1.4)
    verre("vitre", (1, .93, .92), 1.1)
    mk("liege", (.360, .210, .100), .85, bump=1.0, lo=.4, hi=1.6)
    laiton("laiton")
    matiere("chanvre", (.42, .28, .13), .85, relief=.5, ech=.3, ao=3)
    pr = [(.5, -36), (14, -35.5), (25, -30), (32, -18), (33, -5), (28, 8), (18, 17), (10.5, 24), (9.0, 33), (9.2, 39), (12.5, 41), (12.6, 45), (9.6, 46.5)]
    R = lambda z: float(np.interp(z, [q[1] for q in pr], [q[0] for q in pr]))
    o = fiole(pr, "sang", 8) + bulles(16, R, -28, 6, "bulle", 4) + [bouchon(37, 8.2, 19)]
    o.append(place(tours(9.4, 3.2, 1.05, "chanvre"), (0, 0, 24)))
    o.append(tu([(3, -9.6, 25), (6, -14, 21), (7, -20, 17), (6, -25, 13)], .75, 7, "chanvre", 16))
    P = lisse2([(0, -9.5), (-7, -2), (-9.2, 4), (-6, 8.6), (0, 5.4), (6, 8.6), (9.2, 4), (7, -2)], 60, True)
    P[np.argmin(P[:, 1])] = (0, -10.2)
    h = relief(P * 1.05, 2.2, "laiton", .9, .4, True, 6000, .9)
    o += [tr([h], ((6, -31, 3), (8, 6, 0), 1))[0]]
    TR = (((0, 0, -4), (0, 0, 0), 1.0), ((1, 0, 0), (8, 13, 0), 1))
    tr(o, *TR)
    vue(52, 30)

    def ap(T):
        c = pt((0, -20, -10), *TR)
        halo(T, c, .44, (1.2, .10, .06), .30, 1.6)
        halo(T, pt((-15, -28, 4), *TR), .035, (3, 2.6, 2.4), .9, 1.2)
        etincelles(T, 10, c, .8, teinte((1.6, .3, .2)), 4, 90, .8, .005, .02, 1.6)
    P_("p_vie", o, (.80, .16, .14), 141, cle=(1, .95, .90), kc=3.0, g=(1, .30, .22), kg=6, d=(1, .62, .5), kd=6, k=1.3, expo=1.2, spp=96, vrai=True, av=lambda T: fond_potion(T, (0, -.1), (.9, .06, .04)), ap=ap)


@cle("p_mana")
def p_mana():
    """Potion d'esprit : longue larme de verre, bleu profond ou tournent des etoiles, cristal pour bouchon."""
    base()
    gemme("esprit", (.002, .010, .12), (.020, .14, .90), (.45, .85, 1), 1.3, .040, .06, .8)
    gemme("astre_", (.4, .7, 1), (.9, 1, 1), (1, 1, 1), 2.6)
    gemme("cristal_", (.02, .10, .42), (.12, .50, 1.0), (.85, 1, 1), 1.6, .05, .05, .4)
    verre("vitre", (.92, .95, 1), 1.1)
    argente("argent_")
    pr = [(.4, -46), (6, -44), (15, -36), (21, -24), (22, -13), (18, -1), (11.5, 10), (7.4, 20), (6.2, 30), (6.6, 34), (9.0, 35.5), (9.0, 38), (6.8, 39)]
    R = lambda z: float(np.interp(z, [q[1] for q in pr], [q[0] for q in pr]))
    o = fiole(pr, "esprit", 15) + bulles(18, R, -38, 10, "astre_", 6, r=(.35, 1.1))
    for i in range(5):                                      # griffes d'argent qui montent du pied
        a = i * 2 * PI / 5 - PI / 2 + .3
        z = np.linspace(-46, 2, 30)
        w = .9 * np.sin(np.linspace(0, 2.6, 30))
        q = np.array([R(k) + .9 for k in z])
        o.append(tu(np.stack([np.cos(a + w) * q, np.sin(a + w) * q, z], 1), [2.6, 2.0, 1.5, 1.0, .2], 9, "argent_"))
        o.append(boule((math.cos(a + w[-1]) * q[-1], math.sin(a + w[-1]) * q[-1], 3), 1.8, "argent_", 3))
    o.append(place(lathe([(.01, -5), (3, -5), (4.6, -2), (3, 1), (5, 3), (.01, 4)], 24, M["argent_"]), (0, 0, -46)))
    o += [place(bague_plate(7.0, .9, 2.2, "argent_"), (0, 0, 24)), place(bague_plate(7.0, .7, .7, "argent_"), (0, 0, 29))]
    o.append(place(taille(21, 6.6, 4, "cristal_"), (0, 0, 47), (0, 0, 12)))
    TR = (((0, 0, -2), (0, 0, 0), .93), ((0, 0, 0), (6, -20, 0), 1))
    tr(o, *TR)
    vue(52, 30)

    def ap(T):
        c = pt((0, -20, -16), *TR)
        halo(T, c, .42, (.08, .35, 1.4), .32, 1.6)
        halo(T, pt((-10, -18, -6), *TR), .030, (2.4, 2.8, 3), .9, 1.2)
        etoile(T, pt((0, -4, 55), *TR), .12, (1.4, 2.0, 2.8), .9, 8)
        etoile(T, pt((6, -20, -22), *TR), .06, (1.6, 2.2, 2.8), .8, 8)
    P_("p_mana", o, (.16, .32, .95), 143, cle=(.96, .98, 1), kc=3.2, g=(.35, .60, 1), kg=6, d=(.62, .50, 1), kd=7, k=1.3, expo=1.25, spp=96, vrai=True, av=lambda T: fond_potion(T, (0, -.1), (.04, .20, 1.0)), ap=ap)


@cle("p_vitesse")
def p_vitesse():
    """Potion de vent : verre vrille, liqueur blanche et menthe qui tourne, plume au col."""
    base()
    gemme("vent", (.02, .22, .17), (.28, .86, .66), (1, 1, .96), 1.25, .030, .06, 1.1)
    verre("vitre", (.90, 1, .96), 1.2)
    nacre("nacre", 1.0, .5)
    mk("liege", (.360, .210, .100), .85, bump=1.0, lo=.4, hi=1.6)
    matiere("chanvre", (.62, .56, .42), .85, relief=.5, ech=.3, ao=3)

    def vrille(P):
        a = np.arctan2(P[:, 1], P[:, 0])
        r = np.hypot(P[:, 0], P[:, 1])
        k = sstep(-46, -36, P[:, 2]) * sstep(27, 12, P[:, 2])
        r = r * (1 + .15 * k * np.cos(4 * a - P[:, 2] * .15))
        return np.stack([np.cos(a) * r + 3 * np.sin(P[:, 2] * .055), np.sin(a) * r, P[:, 2]], 1)
    pr = [(.4, -46), (13, -45.5), (16.5, -42), (17, -34), (15.5, -20), (14, -5), (12, 8), (8.5, 18), (7.4, 27), (7.6, 33), (10.4, 35), (10.4, 38.5), (7.8, 40)]
    o = fiole(pr, "vent", 12, forme=vrille, n=130, seg=120)
    b = bouchon(31, 6.8, 18)
    o.append(place(b, (3, 0, 0)))
    o.append(place(tours(8.2, 3.2, 1.0, "chanvre"), (3, 0, 19)))
    p = penne(50, 10, (.80, .78, .70), (.80, .84, .80), (.34, .66, .58), 6, .22, 0)
    o += tr(p, ((0, 0, 0), (10, 0, 0), 1), ((0, 0, 0), (0, 142, 0), 1), ((9, -12, 21), (0, 0, 0), 1))
    o.append(tu([(5, -9, 20), (9, -12, 22), (12, -12, 18)], [.9, .9, .9], 7, "chanvre", 12))
    TR = (((-2, 0, 0), (0, 0, 0), .97), ((0, 0, 0), (6, 17, 0), 1))
    tr(o, *TR)
    vue(52, 30)

    def av(T):
        fond_potion(T, (0, 0), (.10, .60, .44), .7)
        for i, (y, l, w) in enumerate(((.46, 1.0, .05), (.10, .85, .035), (-.32, 1.0, .06), (-.62, .8, .03))):
            filet_(T, [(-1.05, y - .16), (-.45, y + .05), (.15, y - .06), (l, y + .12)], [.002, w, w * .8, .002], (.45, 1.1, .90), .55, 1.3, 40, .02)

    def ap(T):
        for i, (y, r) in enumerate(((.52, .30), (-.28, .42))):
            t = np.linspace(-.3, 1.5 * PI, 12)
            s = 1 if i else -1
            filet_(T, [(s * -.35 + math.cos(k) * r * (1 - k / 9), y + math.sin(k) * r * .55 * (1 - k / 9)) for k in t], [.002, .030, .026, .002], (.8, 1.5, 1.3), .55, 1.3, 50)
        halo(T, pt((-9, -14, -14), *TR), .030, (2.6, 3, 2.9), .9, 1.2)
    P_("p_vitesse", o, (.18, .62, .50), 145, cle=(.97, 1, .97), kc=3.0, g=(.45, 1, .82), kg=6, d=(.70, .9, 1), kd=6, k=1.3, expo=1.15, spp=96, vrai=True, av=av, ap=ap)


@cle("p_nuit")
def p_nuit():
    """Potion de chat : flacon plat et rond, une pupille fendue flotte dans l'ambre."""
    base()
    gemme("iris", (.16, .055, .0), (.86, .52, .015), (1, .96, .42), 1.55, .035, .06, 1.0)
    mk("pup", (.004, .003, .008), .10, edge=0)
    verre("vitre", (.98, .95, .85), 1.1)
    matiere("bronze", (.090, .062, .100), .32, 1.0, lo=.5, hi=2.0, clair=(.66, .50, .62), ao=6, creux=.9)
    mk("liege", (.120, .070, .060), .85, bump=1.0, lo=.4, hi=1.8)
    plat = lambda P: P * (1, .50, 1)
    a = np.linspace(-PI / 2, PI / 2 - .30, 20)
    pr = [(max(.4, 33 * math.cos(q)), -9 + 33 * math.sin(q)) for q in a] + [(8.4, 28), (8.2, 33), (11, 35), (11, 38), (8.6, 39)]
    o = fiole(pr, "iris", 14, forme=plat, onde=.3, penche=.04)
    P = lisse2([(0, 23), (6.2, 8), (7.4, 0), (6.2, -8), (0, -23), (-6.2, -8), (-7.4, 0), (-6.2, 8)], 80, True)
    P[np.argmax(P[:, 1])], P[np.argmin(P[:, 1])] = (0, 25), (0, -25)
    o.append(place(relief(P, 1.6, "pup", .9, .45, True, 6000, .8), (0, -15.6, -10)))
    r = place(rond(34.2, 2.6, "bronze", (0, 0, -9), (90, 0, 0), 112, 428, 120, 12), (0, 0, 0))
    o.append(r)
    for s in (-1, 1):                                       # deux pointes d'oreilles sur le cercle
        q = [(s * 22, 0, 17), (s * 26, 0, 32), (s * 13.5, 0, 24)]
        v = Vol((min(s * 8, s * 36), -5, 10), (max(s * 8, s * 36), 5, 38), .4)
        d = poly(v, [(s * 28, 11), (s * 27, 34), (s * 11, 22)])
        o.append(v.mesh(smax(np.maximum(d, np.abs(v.Y) - 2.6), -(np.maximum(d + 3.0, -v.Y - 3.4 + 1.6)), .4).astype(np.float32), M["bronze"], 8000))
    o.append(place(bague_plate(9.4, 1.0, 2.4, "bronze"), (0, 0, 29), (0, 0, 0), (1, .7, 1)))
    o.append(place(bouchon(35, 7.6, 14), (0, 0, 0), (0, 0, 0), (1, .75, 1)))
    TR = (((0, 0, 0), (0, 0, 0), .98), ((0, 0, 0), (4, -9, 0), 1))
    tr(o, *TR)
    vue(52, 30)
    c = pt((0, -16, -10), *TR)

    def ap(T):
        halo(T, c, .50, (1.3, .75, .08), .30, 1.6)
        halo(T, c + (-.24, .24), .045, (3, 2.8, 2.2), .9, 1.2)
        poussiere(T, 26, (1.6, 1.4, 1.9), 8)
    P_("p_nuit", o, (.36, .22, .80), 147, cle=(1, .96, .90), kc=2.8, g=(.72, .50, 1), kg=7, d=(.60, .60, 1), kd=7, k=1.4, expo=1.2, spp=96, vrai=True, av=lambda T: fond_potion(T, (0, -.15), (.75, .40, .03), .7), ap=ap)


@cle("p_force")
def p_force():
    """Potion de colere : flacon a pans dans une cage de fer, la liqueur bout comme une forge."""
    base()
    lave("rage", (.30, .020, .002), (1, .40, .03), .075, .16, 7, .3, 0, 3.0, .4, .8)
    gemme("bulle", (1, .30, .03), (1, .72, .20), (1, 1, .75), 2.4)
    verre("vitre", (1, .92, .85), 1.1)
    metaux()
    ferre("noirci", (.050, .048, .056), .40, ao=6, clair=(.50, .44, .42))
    mk("liege", (.090, .055, .040), .85, bump=1.0, lo=.4, hi=1.8)

    def pans(P):
        a, r = np.arctan2(P[:, 1], P[:, 0]), np.hypot(P[:, 0], P[:, 1])
        k = sstep(17, 9, P[:, 2])
        q = (a + PI / 6) % (PI / 3) - PI / 6
        r = r * (1 + k * (.93 / np.cos(q) - 1))
        return np.stack([np.cos(a) * r, np.sin(a) * r, P[:, 2]], 1)
    pr = [(.4, -38), (19, -38), (21, -36), (30, -8), (29, -2), (14, 15), (10, 20), (9.6, 27), (12.4, 29), (12.4, 33), (9.8, 34)]
    pr = [(.4, -38), (12, -38), (19, -37.6), (21.5, -34), (25, -22), (29.5, -8), (28.5, -2), (20, 9), (12, 17), (10, 22), (9.8, 27), (12.6, 29), (12.6, 33), (10, 34.5)]
    R = lambda z: float(np.interp(z, [q[1] for q in pr], [q[0] for q in pr]))
    o = fiole(pr, "rage", 3, forme=pans, onde=1.2) + bulles(20, R, -20, 3, "bulle", 4, pans, (.9, 2.8))
    for i in range(6):                                      # montants sur les aretes
        a = i * PI / 3 + PI / 6
        z = np.linspace(-38, 19, 30)
        q = np.array([R(k) * (1.07 if k < 10 else 1.04) + .9 for k in z])
        o.append(tu(np.stack([np.cos(a) * q, np.sin(a) * q, z], 1), 1.7, 4, "noirci", lisse=False))
    for z, r in ((-7, 32.6), (-36, 22.4), (19, 11.6)):
        a = np.arange(7) * PI / 3 + PI / 6
        P = np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + z], 1)
        for i in range(6):
            o.append(tu(np.linspace(P[i], P[i + 1], 6), 2.3, 4, "noirci", lisse=False))
            if z == -7:
                o.append(pique(P[i], P[i] * (1, 1, 0) + (0, 0, 6), 11, 2.8, "noirci"))
    o.append(bouchon(27, 9, 13))
    for i in range(3):
        a = i * 2 * PI / 3 + .5
        o.append(tu([(math.cos(a) * 12, math.sin(a) * 12, 20), (math.cos(a) * 13.5, math.sin(a) * 13.5, 34), (math.cos(a) * 6, math.sin(a) * 6, 42), (0, 0, 42)], 1.4, 6, "noirci", 24))
    TR = (((0, 0, 2), (0, 0, 14), 1.03), ((0, 0, 0), (12, -13, 0), 1))
    tr(o, *TR)
    vue(52, 30)
    c = pt((0, -20, -14), *TR)

    def av(T):
        fond_potion(T, (0, -.15), (1.2, .30, .02), 1.0)
        feu(T, langues((0, -.10), 90, 9, 1.05, .16, .5, 4, .3), FEU, 5, .10, .55)

    def ap(T):
        halo(T, c, .46, (1.5, .45, .05), .40, 1.6)
        etincelles(T, 26, c, .95, FEU, 4, 90, .8, .006, .035, 2.2)
    P_("p_force", o, (.90, .34, .12), 149, cle=(1, .94, .86), kc=3.0, g=(1, .45, .15), kg=7, d=(1, .60, .30), kd=7, k=1.3, expo=1.25, spp=96, vrai=True, av=av, ap=ap)


@cle("p_garde")
def p_garde():
    """Potion d'ecorce : flacon trapu gaine d'ecorce fendue, seve verte qui luit par les fentes."""
    base()
    gemme("seve", (.015, .10, .004), (.16, .62, .030), (.86, 1, .40), 1.35, .05, .08, .7)
    gemme("bulle", (.30, .8, .1), (.7, 1, .3), (1, 1, .8), 1.6)
    verre("vitre", (.94, 1, .90), 1.1)
    ecorce("ecorce", (.120, .066, .036), lo=.25, hi=2.4)
    mk("liege", (.300, .170, .080), .85, bump=1.0, lo=.4, hi=1.6)
    mk("mousse", (.120, .240, .030), .9, lo=.35, hi=2.2, bump=1.2, ao=6)
    nacre("nacre", 1.0, .5)
    mk("tige", (.18, .24, .06), .6)
    pr = [(.4, -38), (22, -38), (28, -35), (30, -26), (30, -6), (27, 4), (18, 11), (11.5, 16), (10.4, 24), (13.4, 26), (13.4, 30.5), (10.8, 32)]
    R = lambda z: float(np.interp(z, [q[1] for q in pr], [q[0] for q in pr]))
    o = fiole(pr, "seve", 7) + bulles(14, R, -30, 5, "bulle", 4)
    n, m = 90, 300                                          # la gaine d'ecorce : fendue en lanieres
    z, a = np.linspace(-41, 9, n), np.linspace(0, 2 * PI, m, endpoint=False)
    A, Z = np.meshgrid(a, z)
    r = np.interp(Z, [q[1] for q in pr], [q[0] for q in pr])
    r = np.where(Z < -36, 29, r)
    k = bruit(np.cos(A) * 6, np.sin(A) * 6, 4, 5, ridged=True, z=Z / 26)
    r = r + 1.2 + 3.4 * (.75 - np.clip(k, 0, 1)) + .6 * bruit(np.cos(A) * 18, np.sin(A) * 18, 2, 8, z=Z / 5)
    V = np.stack([np.cos(A) * r, np.sin(A) * r, Z], -1).reshape(-1, 3)
    haut = 3 + 5.5 * bruit(np.cos(a) * 3, np.sin(a) * 3, 3, 12)
    fe = bruit(np.cos(A + .012 * Z) * 2.6, np.sin(A + .012 * Z) * 2.6, 3, 17, z=Z / 60)
    ok = ((np.abs(fe) > .055 + .05 * sstep(-30, 0, Z)) | (Z < -34)) & (Z < haut[None])
    F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m) if ok[i, j] and ok[i + 1, j] and ok[i, (j + 1) % m] and ok[i + 1, (j + 1) % m]]
    e = mesh("gaine", V, F, M["ecorce"])
    apply_mod(e, "SOLIDIFY", thickness=2.4, offset=1)
    o.append(e)
    for x, y_, s in ((-20, -34, 8), (17, -37, 9), (26, -20, 6)):
        b = displace_(place(H.blob((0, 0, 0), 1, "mousse", sub=4), (x, -math.sqrt(max(4, 31 ** 2 - x * x)) + 1, y_), (0, 0, 0), (s, s * .5, s * .6)), 1.6, 4, 3)
        o += [b, hairs(b, 700, 2.6, .3, "mousse", 3, (0, 0, .3), 1.0)]
    o.append(bouchon(24, 9.6, 17))
    o += rameau([(8, -9, 15), (18, -14, 20), (28, -15, 30)], 1.2, 3, 14, 5, (.13, .42, .05), 5)
    o.append(place(tours(11, 3, 1.3, "tige"), (0, 0, 14)))
    TR = (((0, 0, 2), (0, 0, 20), 1.05), ((0, 0, 0), (9, 10, 0), 1))
    tr(o, *TR)
    vue(52, 30)
    c = pt((0, -26, -14), *TR)

    def ap(T):
        halo(T, c, .50, (.35, 1.1, .08), .30, 1.6)
        poussiere(T, 18, (.8, 1.8, .4), 7)
    P_("p_garde", o, (.40, .60, .20), 151, cle=(1, .97, .88), kc=3.6, g=(.80, 1, .40), kg=7, d=(.6, .85, 1), kd=7, k=1.4, expo=1.35, spp=96, vrai=True, av=lambda T: fond_potion(T, (0, -.1), (.20, .60, .05), .7), ap=ap)


# ------------------------------------------------------------------ graines
def multitude(o0, poses, k=None):
    """Beaucoup de copies d'un petit objet peint, en un seul maillage. poses : (position, rotation, echelle)."""
    V0, n = getV(o0), len(o0.data.vertices)
    F0 = [tuple(p.vertices) for p in o0.data.polygons]
    C0 = np.empty(n * 4, np.float32)
    o0.data.color_attributes["peint"].data.foreach_get("color", C0)
    C0 = C0.reshape(-1, 4)
    V, F, C = [], [], []
    for i, (l, r, s) in enumerate(poses):
        V.append((V0 * s) @ rot(*r).T + np.asarray(l, float))
        F += [tuple(j + i * n for j in f) for f in F0]
        c = C0.copy()
        c[:, :3] *= k[i] if k is not None else 1
        C.append(c)
    o = mesh("multitude", np.concatenate(V), F, o0.data.materials[0])
    set_col(o, "peint", np.concatenate(C).astype(np.float32))
    bpy.data.objects.remove(o0)
    return o


def grain_ble():
    o = place(H.blob((0, 0, 0), 1, "nacre", sub=3), (0, 0, 0), (0, 0, 0), (1.9, 1.7, 3.7))
    P = getV(o)
    P[:, 1] += .75 * np.exp(-(P[:, 0] / .5) ** 2) * (P[:, 1] < 0)
    setV(o, P)
    return teins(o, lambda P, N: melange(melange((.52, .240, .050), (.76, .440, .130), .5 + .22 * P[:, 2]), (.16, .055, .012), np.exp(-(P[:, 0] / .45) ** 2) * (P[:, 1] < 0) * .85))


@cle("g_ble")
def g_ble():
    """Bourse de toile renversee, le grain dore coule."""
    base()
    nacre("nacre", 1.0, .45)
    nacre("toile", 1.0, .85)
    matiere("chanvre", (.46, .30, .15), .85, relief=.5, ech=.3, ao=3)
    s = sac([(2, -24), (17, -24), (24, -17), (25, -4), (20, 9), (13, 17), (12, 20), (16, 27), (19, 33)], "toile", 9, (.01, .13), 5, n=170, m=330, c0=(.16, .105, .080), c1=(.40, .290, .220), mou=.14)
    a = np.linspace(0, 2 * PI, 60)
    b = [s] + corde(np.stack([np.cos(a) * 13.4, np.sin(a) * 12.4, 18.5 + .8 * np.sin(a * 2)], 1), 1.3, "chanvre", lisse=False)
    tr(b, ((0, 0, 0), (0, 0, 40), 1.02), ((-15, 8, 4), (0, 64, 0), 1), ((0, 0, 0), (0, 0, -14), 1))
    g = rg(5)
    L = []
    for i in range(620):                                    # la coulee : un tas en langue
        t = g.random()
        w = 3 + 23 * t ** .7
        x, y = 12 + 34 * t + g.normal() * 2, -8 - 20 * t ** 1.3 + g.normal() * w * .45
        h = max(0, 13 * (1 - t) ** .8 + 5 * math.exp(-((t - .55) / .3) ** 2) - abs(g.normal()) * 2)
        L.append(((x, y, -22 + h * g.random() ** .4), tuple(g.uniform(0, 360, 3)), g.uniform(.80, 1.12)))
    for i in range(26):
        L.append(((g.uniform(-40, 46), g.uniform(-44, -30), -23), (90, 0, g.uniform(0, 360)), 1.0))
    o = b + [multitude(grain_ble(), L, g.uniform(.65, 1.15, len(L)))]
    tr(o, ((-3, 6, 3), (0, 0, 0), 1.06))
    vue(52, 32, 26)
    P_("g_ble", o, (.20, .42, .64), 153, cle=(1, .95, .84), kc=3.8, g=(1, .75, .4), d=(.6, .85, 1), k=1.6, expo=1.35, av=au_sol(-.55, .9, .2))


@cle("g_courge")
def g_courge():
    """Quartier de courge creuse, ses grosses graines plates en eventail."""
    base()
    nacre("nacre", 1.0, .30)
    P = lisse2([(0, 13), (4.5, 8), (7.2, 0), (6.6, -7), (3, -11), (0, -11.8), (-3, -11), (-6.6, -7), (-7.2, 0), (-4.5, 8)], 70, True)
    k = relief(P, 2.4, "nacre", .75, .42, True, 5000, .6)

    def f(V, N):
        q = np.min(np.hypot(V[:, :1] - P[None, :, 0], V[:, 2:] - P[None, :, 1]), 1)
        c = melange((.66, .52, .30), (.88, .78, .56), .5 + bruit(V[:, 0] / 3, V[:, 2] / 6, 3, 4))
        c = melange(c, (.42, .26, .10), .85 * np.exp(-((q - 1.7) / .5) ** 2))
        return melange(c, (.96, .88, .68), sstep(1.2, .5, q))
    teins(k, f)
    L = []
    for i, a in enumerate((-64, -40, -14, 14, 40, 64)):     # l'eventail
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        L.append(((s * 27, -6 - 2.6 * (i % 2) - i * .5, -12 + c * 27), (-10, a, 0), 1.45))
    g = rg(4)
    for x, y, z, a in ((-26, -24, -34, 100), (4, -30, -35, 74), (30, -22, -33, 128), (-6, -22, -30, 40)):
        L.append(((x, y, z), (-62 + g.normal() * 8, a, g.normal() * 10), 1.35))
    o = [multitude(k, L, g.uniform(.88, 1.05, len(L)))]
    v = Vol((-46, -8, -42), (46, 32, 6), .7)                 # le quartier de courge, derriere
    r = np.sqrt((v.X / 40) ** 2 + ((v.Y - 10) / 19) ** 2 + ((v.Z - 2) / 38) ** 2)
    a = np.arctan2(v.X, -(v.Z - 6))
    D = (r - 1) * 22 - 1.6 * np.abs(np.cos(a * 4.5)) ** .6 + 1.6
    D = np.maximum(np.maximum(D, -(D + 8.5) + .6 * grandit(v, 4, 1, 3)), v.Z - 2 - .8 * np.sin(v.X * .3))
    q = v.mesh(D.astype(np.float32), M["nacre"], 50000)

    def f2(V, N):
        r = (np.sqrt((V[:, 0] / 40) ** 2 + ((V[:, 1] - 10) / 19) ** 2 + ((V[:, 2] - 2) / 38) ** 2) - 1) * 22
        b = bruit(V[:, 0] / 6, V[:, 2] / 6, 4, 3, z=V[:, 1] / 6)
        c = melange((.80, .200, .012), (.94, .360, .040), .5 + b)
        return melange(c, melange((.52, .100, .006), (.72, .210, .020), .5 + 1.2 * b), sstep(-2.2, -1.2, r + 1.2))
    o.append(teins(q, f2))
    tr(o, ((0, 0, 6), (0, 0, 0), 1.06))
    vue(52, 32, 8)
    P_("g_courge", o, (.28, .36, .74), 155, cle=(1, .96, .88), kc=3.2, g=(1, .72, .4), d=(.6, .82, 1), k=1.6, expo=1.15)


@cle("g_lin")
def g_lin():
    """Cuillere de buis comble de graines de lin brunes et luisantes, une fleur bleue."""
    base()
    nacre("nacre", 1.0, .5)
    nacre("vernis_", 1.0, .10)
    bois("wood", (.360, .190, .075))
    mk("jaune", (.95, .62, .10), .6, emis=.1)
    v = Vol((-26, -26, -16), (60, 26, 16), .6)
    q = np.sqrt((v.X / 24) ** 2 + (v.Y / 20) ** 2 + (v.Z / 13) ** 2)
    c = np.maximum(np.abs((q - .93) * 15) - 1.3, v.Z - .8 + .8 * np.sin(v.X * .2))
    g = v.new()
    g.D = np.maximum(c, -40).astype(np.float32)
    g.add(limb([(21, 0, -1), (34, 0, 2), (50, 0, 6), (58, 0, 8)], [3.6, 3.2, 3.4, 4.2], 26), 3)
    b = [v.mesh((g.D + grandit(v, 7, .5)).astype(np.float32), M["wood"], 24000)]
    k = place(H.blob((0, 0, 0), 1, "vernis_", sub=3), (0, 0, 0), (0, 0, 0), (1.9, .85, 3.0))
    P = getV(k)
    P[:, 0] *= 1 - .30 * np.clip(P[:, 2] / 3, -1, 1)
    setV(k, P)
    teins(k, lambda P, N: melange((.115, .030, .008), (.330, .120, .034), .45 + .16 * P[:, 2] - .3 * np.abs(P[:, 0]) / 2))
    r = rg(6)
    L = []
    for i in range(420):
        a, u = r.uniform(0, 2 * PI), r.random() ** .5
        x, y = math.cos(a) * u * 20, math.sin(a) * u * 16.5
        L.append(((x, y, 9.5 * (1 - u ** 2) + r.uniform(-2, .6)), (r.uniform(50, 120), r.uniform(0, 360), r.uniform(0, 360)), r.uniform(.95, 1.25)))
    b.append(multitude(k, L, r.uniform(.6, 1.5, len(L))))
    TR0 = (((0, 0, 0), (0, 0, 0), 1.18), ((0, 0, 0), (0, 0, 38), 1), ((-12, 2, -2), (0, -4, 0), 1))
    o = tr(b, *TR0)
    k = place(H.blob((0, 0, 0), 1, "vernis_", sub=3), (0, 0, 0), (0, 0, 0), (1.9, .85, 3.0))
    teins(k, lambda P, N: melange((.115, .030, .008), (.330, .120, .034), .45 + .16 * P[:, 2]))
    o.append(multitude(k, [((r.uniform(-40, 40), r.uniform(-46, -26), -16), (90, 0, r.uniform(0, 360)), r.uniform(1.1, 1.4)) for i in range(34)], r.uniform(.7, 1.5, 34)))
    o += fleur((27, -26, -4), 15, (-.2, -1, .75), [(.55, .72, 1.0), (.16, .34, .98), (.10, .20, .80)], "jaune", 4)
    o.append(brins([([(27, -25, -5), (36, -22, -12), (48, -20, -15)], .9, (.24, .40, .12), (.40, .56, .20))], n=14))
    tr(o, ((0, 6, 3), (0, 0, 0), 1.0))
    vue(52, 32, 34)
    P_("g_lin", o, (.24, .54, .44), 157, cle=(1, .96, .90), kc=3.8, g=(1, .78, .5), d=(.62, .85, 1), kd=8, k=1.6, expo=1.35, av=au_sol(-.42, .85, .2))


@cle("pousse")
def pousse():
    """Jeune arbre, sa motte de terre et ses racines a nu."""
    base()
    nacre("nacre", 1.0, .40)
    ecorce("tige", (.150, .090, .050), hi=2.0)
    mk("terreau", (.075, .038, .020), .95, lo=.35, hi=2.2, bump=1.6, bump_scale=1.6, ao=8)
    mk("racine", (.360, .220, .110), .7, bump=.5)
    b = place(ico(6, M["terreau"]), (0, 0, -27), (0, 0, 0), (20, 18, 15))
    o = [displace_(displace_(b, 3.4, 9, 4), 1.2, 3, 8)]
    g = rg(7)
    for i in range(26):                                     # racines
        a, e = g.uniform(0, 2 * PI), g.uniform(-1.2, .5)
        d = np.array((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        p = np.array((0, 0, -27)) + d * (17, 15, 13)
        q = p + d * (8, 6, 5) + (0, 0, -5)
        o.append(tu([p - d * 3, p + d * 2, q, q + (g.normal() * 5, g.normal() * 3, -g.uniform(3, 11))], [1.5, 1.2, .8, .15], 7, "racine", 22))
    o += rameau([(0, 0, -20), (-3, -1, 0), (2, -2, 22), (0, -2, 40)], 2.6, 5, 25, 9.5, (.17, .52, .05), 3)
    o += rameau([(-2, -1, 4), (-14, -3, 14), (-26, -4, 28)], 1.6, 4, 19, 7.5, (.20, .56, .06), 8)
    o += rameau([(1, -2, 14), (13, -4, 20), (27, -5, 30)], 1.5, 4, 18, 7.2, (.24, .58, .07), 13)
    tr(o, ((0, 0, -2), (0, 0, 0), 1.0), ((0, 0, 0), (0, 9, 0), 1))
    vue(52, 32, 4)

    def ap(T):
        halo(T, (.1, .55), .35, (.35, .60, .06), .22, 1.6)
        poussiere(T, 12, (1.3, 1.8, .5), 7, (-.9, .9, -.2, .9))
    P_("pousse", o, (.62, .52, .22), 159, cle=(1, .97, .84), kc=4.0, g=(.90, 1, .45), d=(.6, .85, 1), k=1.5, expo=1.35, ap=ap)


# ================================================================== Outils, armes, armures : cinq rangs
RANGS = ("pierre", "cuivre", "fer", "lune", "etoile")


FONDS = {"pierre": (.50, .52, .30), "cuivre": (.14, .50, .46), "fer": (.62, .30, .20), "lune": (.10, .20, .62), "etoile": (.50, .26, .85), "cuir": (.34, .50, .34)}


def rang(n):
    """Matieres d'un rang : corps m, fil f, bois b, lien l, ferrure v."""
    metaux()
    if n == "pierre":
        pierre_("roche", (.205, .200, .205), hi=1.5, patine=(.10, .12, .04), seuil=.56)
        pierre_("roche_f", (.400, .395, .400), hi=1.35, relief=.35)
        ecorce("bois_o", (.150, .085, .045), hi=2.0)
        matiere("lien", (.440, .310, .150), .85, relief=.6, ech=.3, ao=3)
        return dict(m="roche", f="roche_f", b="bois_o", l="lien", v="lien")
    if n == "cuivre":
        bois("bois_o", (.200, .100, .042))
        cuir_("lien", (.130, .050, .022), .5)
        return dict(m="cuivre", f="cuivre_f", b="bois_o", l="lien", v="cuivre")
    if n == "fer":
        bois("bois_o", (.100, .052, .028))
        cuir_("lien", (.060, .030, .020), .5)
        ferre("fer_n", (.055, .058, .070), .42, ao=6)
        return dict(m="fer", f="fer_f", b="bois_o", l="lien", v="fer_n")
    if n == "lune":
        bois("bois_o", (.030, .038, .070))
        cuir_("lien", (.030, .045, .110), .5)
        return dict(m="lune", f="lune_f", b="bois_o", l="lien", v="lune")
    bois("bois_o", (.500, .400, .280))
    cuir_("lien", (.240, .060, .220), .5)
    return dict(m="etoile", f="etoile_f", b="bois_o", l="lien", v="or")


def peins_rang(nom, n, o, seed, foyer=(0, .05), av=None, ap=None, eclat=None, **k):
    """Lumiere, fond et lueur communs a un rang."""
    a = dict(pierre=dict(cle=(1, .96, .88), kc=4.0, g=(1, .80, .5), d=(.6, .80, 1), expo=1.35),
             cuivre=dict(cle=(1, .94, .88), kc=3.3, g=(1, .64, .42), d=(.45, .95, .92), expo=1.25),
             fer=dict(cle=(1, .97, .93), kc=4.2, g=(1, .62, .36), d=(.60, .80, 1), kd=9, expo=1.5),
             lune=dict(cle=(.95, .98, 1), kc=2.6, g=(.45, .70, 1), kg=7, d=(.72, .88, 1), kd=8, amb=(.09, .12, .19), expo=1.15),
             etoile=dict(cle=(1, .97, .90), kc=2.7, g=(1, .78, .36), kg=7, d=(.90, .72, 1), kd=8, amb=(.14, .12, .13), expo=1.0),
             cuir=dict(cle=(1, .95, .86), kc=4.2, g=(1, .74, .45), d=(.6, .82, 1), expo=1.5))[n]
    e = (0, .3) if eclat is None else eclat

    def av2(T):
        if n == "etoile":
            rayons(T, e, (1.5, 1.0, .36), .75, seed, 5, 1.0)
            halo(T, e, .60, (1.1, .66, .20), .5, 1.6)
        elif n == "lune":
            halo(T, e, .62, (.16, .38, 1.1), .6, 1.6)
        if av:
            av(T)

    def ap2(T):
        if n == "etoile":
            halo(T, e, .34, (1.5, .95, .28), .24, 1.6)
            etoile(T, e, .13, (2.8, 2.4, 1.6), .8, 12)
            poussiere(T, 16, (1.9, 1.3, .5), seed)
        elif n == "lune":
            halo(T, e, .34, (.30, .65, 1.7), .20, 1.6)
            etoile(T, e, .11, (1.7, 2.2, 2.8), .8, 12)
            poussiere(T, 14, (.8, 1.3, 2.4), seed)
        if ap:
            ap(T)
    a.update(k)
    P_(nom, o, FONDS[n], seed, k=a.pop("k", 1.5), foyer=foyer, av=av2, ap=ap2, **a)


def outil_manche(n, R, z0=-54, z1=44, r=3.1, prise=(-46, -22)):
    """Manche d'outil : galbe, prise, bouts."""
    o = [H.limb([(0, 0, z0), (-1.2, 0, z0 * .55), (1.0, 0, 0), (0, 0, z1)], [r * 1.22, r * 1.05, r * .92, r], R["b"], 18, 70, .30 if n != "pierre" else .8)]
    if n == "pierre":
        o += [place(tours(r * 1.05, 6, 1.1, R["l"], seed=2), (-1.0, 0, -44)), place(tours(r * 1.02, 4, 1.0, R["l"], seed=1), (-1.0, 0, -28))]
    elif n == "cuivre":
        o += [place(tours(r * 1.05, 9, 1.35, R["l"]), (-1.0, 0, -46)), place(bague(z0 + 1, r * 1.35, 2.2, R["v"]), (0, 0, 0))]
    else:
        o.append(place(manche(prise[0], prise[1], r * 1.18, R["l"], 100, 1.15, .14), (-.9, 0, 0)))
        o += [place(bague(prise[1] + 1, r * 1.42, 1.5, R["v"]), (-.7, 0, 0)), place(bague(prise[0] - 1, r * 1.45, 1.6, R["v"]), (-.9, 0, 0))]
        o.append(place(lathe([(.01, -4.5), (r * .9, -4), (r * 1.5, -1.5), (r * 1.5, .5), (r * 1.1, 2.5)], 24, M[R["v"]]), (0, 0, z0)))
        if n == "etoile":
            for q in np.linspace(-12, 18, 3):
                o.append(place(bague(q, r * 1.15, .8, R["v"]), (.5, 0, 0)))
    return o


def ligature(R, z, h, r=4.6, w=1.15):
    """Corde en croix qui tient la tete."""
    o = [place(tours(r, int(h / w / 1.9), w, R["l"], seed=1), (0, 0, z))]
    for s in (-1, 1):
        for q in (0, 2.4):
            o.append(tu([(-s * (r + 1), -3, z - 3 + q), (-s * 2, -r - 2.4, z + h * .3 + q), (s * 2, -r - 2.4, z + h * .7 + q), (s * (r + 1), -3, z + h + 1 + q)], [w] * 4, 7, R["l"], 24))
    return o


def oeil_(R, z0, z1, r=5.4):
    return lathe([(r * .7, z0), (r * .95, z0), (r * 1.08, z0 + 1.6), (r, (z0 + z1) / 2), (r * 1.08, z1 - 1.6), (r * .95, z1), (r * .7, z1)], 26, M[R["m"]], cap=False)


@cle("hache_pierre", "hache_cuivre", "hache_fer", "hache_lune", "hache_etoile")
def haches(nom):
    n = nom.split("_")[1]
    base()
    R = rang(n)
    o = outil_manche(n, R)
    e = (-18, 32)
    if n == "pierre":                                       # un biface emmanche dans une fourche
        k = rock(61, (52, 14, 32), 26, 6, .58, .92, .008, .05, M[R["m"]])
        P = getV(k)
        P[:, 1] *= sstep(-27, -8, P[:, 0]) * .85 + .15      # aminci vers le tranchant
        P[:, 2] *= 1.0 + .22 * sstep(4, -24, P[:, 0])
        setV(k, P)
        k.data.set_sharp_from_angle(angle=math.radians(26))
        o.append(place(k, (-9, 0, 33), (0, 6, 0)))
        o.append(tu([(0, 3, 14), (3.5, 6.5, 24), (4, 6.5, 40), (0, 4, 50)], [2.4, 2.8, 2.6, 1.8], 12, R["b"], 30))
        o += ligature(R, 22, 9, 6.6, 1.2) + ligature(R, 39, 6, 6.2, 1.2)
    else:
        if n == "cuivre":
            pts = [(3, 25), (3, 43), (-8, 42), (-20, 47), (-29, 53), (-35, 43), (-37, 33), (-35, 23), (-29, 13), (-20, 19), (-8, 25)]
            fil_ = [(-29, 53), (-35, 43), (-37, 33), (-35, 23), (-29, 13)]
            h = 4.4
        elif n == "fer":
            pts = [(12, 29), (12, 41), (3, 42), (-10, 43), (-22, 49), (-29, 52), (-35, 40), (-37, 26), (-35, 10), (-30, 0), (-24, 6), (-17, 17), (-10, 25), (3, 27)]
            fil_ = [(-29, 52), (-35, 40), (-37, 26), (-35, 10), (-30, 0)]
            h = 4.8
        elif n == "lune":
            pts = [(3, 28), (3, 40), (-8, 41), (-15, 47), (-15, 57), (-8, 68), (-22, 64), (-34, 52), (-39, 35), (-35, 17), (-24, 4), (-9, 0), (-15, 11), (-15, 21), (-8, 27)]
            fil_ = [(-8, 68), (-22, 64), (-34, 52), (-39, 35), (-35, 17), (-24, 4), (-9, 0)]
            h = 4.2
        else:
            pts = [(3, 27), (3, 41), (-7, 42), (-14, 52), (-21, 66), (-26, 50), (-37, 48), (-33, 38), (-42, 32), (-33, 26), (-38, 14), (-26, 15), (-22, -2), (-13, 14), (-7, 26)]
            fil_ = [(-21, 66), (-26, 50), (-37, 48), (-33, 38), (-42, 32), (-33, 26), (-38, 14), (-26, 15), (-22, -2)]
            h = 4.6

        def plus(v, D):
            if n == "lune":                                 # ajour en croissant
                D = np.maximum(D, -np.maximum(np.hypot(v.X + 20, v.Z - 34) - 7.0, 6.0 - np.hypot(v.X + 16.5, v.Z - 34)))
            elif n == "etoile":
                D = np.maximum(D, -np.maximum(s_etoile(v.X + 20, v.Z - 32, 8.6), np.abs(v.Y) - 0 - 20))
            elif n == "fer":
                D = np.maximum(D, -(np.hypot(v.X + 17, v.Z - 33) - 2.4))
            return D
        o += tranche(pts, fil_, h, R["m"], R["f"], {"cuivre": 6, "fer": 8, "lune": 7, "etoile": 6}[n], .26, .7, 3, .45, 30000, plus)
        o.append(oeil_(R, 25, 43))
        if n == "cuivre":
            o += [place(tours(3.6, 3, 1.35, R["l"]), (0, 0, 18)), place(tours(3.6, 2, 1.35, R["l"]), (0, 0, 44))]
        elif n == "fer":
            for z in (15, 22):
                o.append(boulon((0, -3.6, z), 1.3, R["f"]))
            o.append(place(block(4.2, 1.6, 20, 5, M[R["v"]], 5, .4), (0, -3.0, 9)))
            o.append(place(ico(3, M[R["v"]]), (0, 0, 45), (0, 0, 0), (3.6, 3.6, 2)))
        else:
            o += [place(bague(23.5, 5.4, 2, R["v"]), (0, 0, 0)), place(bague(44.5, 5.4, 2, R["v"]), (0, 0, 0))]
            q = pique((4, 0, 34), (1, 0, .1), 15, 4.0, R["f"], (0, 0, -.12))
            o += [q, place(lathe([(.01, 0), (3.4, 0), (4.4, 3), (2.2, 6), (.01, 12)], 6, M[R["v"]], smooth=False), (0, 0, 46))]
            if n == "etoile":
                k = relief([(7.6 * (.30 + (.70 - .30 * (i // 2 % 2)) * (i % 2)) * 1.0 * math.sin(i * PI / 8), 7.6 * (.30 + (.70 - .30 * (i // 2 % 2)) * (i % 2)) * math.cos(i * PI / 8)) for i in range(16)], 1.6, "lueur_e", .8, .3, False, 3000, .5)
                o.append(place(k, (-20, 0, 32)))
    TR = (((4, 0, -6), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, 16), 1), ((0, 0, 0), (0, 36, 0), .83 if n == "lune" else .90 if n == "etoile" else .95))
    tr(o, *TR)
    vue(52, 32)
    e = pt({"pierre": (-22, -6, 36), "cuivre": (-26, -4, 44), "fer": (-26, -4, 44), "lune": (-26, -4, 52), "etoile": (-20, -4, 32)}[n], *TR)
    peins_rang(nom, n, o, 201 + RANGS.index(n) * 7, eclat=e, kc={"pierre": 4.0, "cuivre": 5.0, "fer": 5.6, "lune": 5.4, "etoile": 2.9}[n], amb=PLAT[n])


@cle("pioche_pierre", "pioche_cuivre", "pioche_fer", "pioche_lune", "pioche_etoile")
def pioches(nom):
    n = nom.split("_")[1]
    base()
    R = rang(n)
    o = outil_manche(n, R)
    z = 34

    def bras(P, w, ep, fin=.30, pans=4):
        """Une pointe : pan d'acier effile, bout meule."""
        P = spline(np.array([(x, 0, k) for x, k in P], float), 60)
        r = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(w)), w)
        out = []
        c = int(60 * (1 - fin))
        for a, b, m in ((0, c + 1, R["m"]), (c, 60, R["f"])):
            k = tu(P[a:b], r[a:b] * (1 if m == R["m"] else 1.0), pans, m, lisse=False)
            V = getV(k)
            V[:, 1] *= ep
            setV(k, V)
            out.append(displace_(k, .25, 4, 3))
        return out
    if n == "pierre":
        for s in (-1, 1):
            k = rock(70 + s, (44, 13, 14), 24, 6, .60, .92, .008, .05, M[R["m"]])
            P = getV(k)
            t = np.clip((P[:, 0] + 22) / 44, 0, 1)          # 0 au manche, 1 a la pointe
            P[:, 1:] *= ((1 - t ** 2.2) * 1.05 + .06)[:, None]
            P[:, 2] -= 9 * t ** 2
            P[:, 0] *= s
            setV(k, P)
            if s < 0:
                k.data.flip_normals()
            k.data.set_sharp_from_angle(angle=math.radians(26))
            o.append(place(k, (s * 20, 0, z + 2)))
        o.append(tu([(0, 3, 14), (3.0, 6.0, 24), (3, 6.0, 40), (0, 4, 48)], [2.4, 2.8, 2.6, 1.8], 12, R["b"], 30))
        o += ligature(R, z - 7, 14, 6.6, 1.25)
    elif n == "cuivre":
        o += bras([(2, z), (-16, z + 1), (-30, z - 4), (-42, z - 13)], [6.0, 5.6, 4.2, .4], .95)
        o += bras([(-2, z), (16, z + 1), (30, z - 4), (42, z - 13)], [6.0, 5.6, 4.2, .4], .95)
        o += [oeil_(R, z - 8, z + 8, 6.2), place(tours(3.6, 3, 1.35, R["l"]), (0, 0, z - 15))]
    elif n == "fer":
        o += bras([(2, z), (-16, z + 2), (-32, z - 4), (-47, z - 16)], [6.0, 5.0, 3.6, .3], .95)
        o += tranche([(0, z - 5), (0, z + 6), (16, z + 7), (30, z + 3), (43, z - 6), (38, z - 15), (28, z - 7), (15, z - 3)], [(43, z - 6), (38, z - 15)], 5, R["m"], R["f"], 9, .30, .7, 5)      # panne plate
        o += [oeil_(R, z - 9, z + 9, 6.4), place(block(4.2, 1.6, 16, 5, M[R["v"]], 5, .4), (0, -3.0, z - 26)), boulon((0, -3.6, z - 13), 1.2, R["f"]), boulon((0, -3.6, z - 21), 1.2, R["f"])]
    elif n == "lune":                                       # un seul grand croissant
        o += bras([(2, z + 5), (-15, z + 5), (-32, z - 4), (-45, z - 23)], [7.0, 5.4, 3.8, .2], .62, .36)
        o += bras([(-2, z + 5), (15, z + 5), (32, z - 4), (45, z - 23)], [7.0, 5.4, 3.8, .2], .62, .36)
        for s in (-1, 1):
            o.append(tu([(s * 4, 0, z - 4), (s * 12, 0, z - 4), (s * 20, 0, z + 1)], [2.0, 1.6, .2], 8, R["v"], 24))
        o += [oeil_(R, z - 8, z + 10, 6.2), place(croissant((0, 0, 0), 5.0, 2.4, "lune_f", 1.6), (0, -7.4, z + 1), (0, -90, 0))]
    else:
        o += bras([(2, z), (-14, z + 4), (-30, z + 1), (-46, z - 14)], [7.0, 5.6, 4.6, .2], .75, .42)
        o += bras([(-2, z), (14, z + 4), (30, z + 1), (46, z - 14)], [7.0, 5.6, 4.6, .2], .75, .42)
        for s in (-1, 1):
            o += [pique((s * 16, 0, z + 6), (s * .75, 0, 1), 11, 2.4, R["f"]), pique((s * 27, 0, z + 5), (s * .9, 0, .8), 8, 2.0, R["f"])]
        o += [oeil_(R, z - 9, z + 10, 6.6), pique((0, 0, z + 9), (0, 0, 1), 17, 4.0, R["f"])]
        k = relief([(9.4 * (.30 + (.70 - .30 * (i // 2 % 2)) * (i % 2)) * math.sin(i * PI / 8), 9.4 * (.30 + (.70 - .30 * (i // 2 % 2)) * (i % 2)) * math.cos(i * PI / 8)) for i in range(16)], 1.6, "lueur_e", .8, .3, False, 3000, .5)
        o += [place(k, (0, -7.6, z)), place(bague_plate(9.6, 1.1, 1.3, R["v"]), (0, -7.0, z), (90, 0, 0))]
    TR = (((0, 0, -2), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, -14), 1), ((3, 0, -3), (0, -33, 0), .98))
    tr(o, *TR)
    vue(52, 32)
    e = pt({"pierre": (-38, -4, 26), "cuivre": (-30, -4, 32), "fer": (-24, -5, 38), "lune": (-32, -5, 30), "etoile": (0, -9, 34)}[n], *TR)
    peins_rang(nom, n, o, 203 + RANGS.index(n) * 7, eclat=e)


@cle("houe_pierre", "houe_cuivre", "houe_fer", "houe_lune", "houe_etoile")
def houes(nom):
    n = nom.split("_")[1]
    base()
    R = rang(n)
    o = outil_manche(n, R, -54, 46)
    # la lame pend au bout d'un col de cygne, tournee vers nous
    pts = {"pierre": [(-9, 12), (9, 12), (14, 0), (17, -16), (6, -22), (-7, -21), (-17, -14), (-13, 1)],
           "cuivre": [(-6, 13), (6, 13), (10, 4), (17, -20), (0, -23), (-17, -20), (-10, 4)],
           "fer": [(-7, 14), (7, 14), (15, 9), (19, -20), (0, -21), (-19, -20), (-15, 9)],
           "lune": [(-5, 15), (5, 15), (9, 6), (22, 2), (25, -18), (14, -10), (0, -23), (-14, -10), (-25, -18), (-22, 2), (-9, 6)],
           "etoile": [(-5, 15), (5, 15), (12, 9), (24, 12), (20, -4), (27, -20), (10, -15), (0, -28), (-10, -15), (-27, -20), (-20, -4), (-24, 12), (-12, 9)]}[n]
    fil_ = {"pierre": [(17, -16), (6, -22), (-7, -21), (-17, -14)], "cuivre": [(17, -20), (0, -23), (-17, -20)], "fer": [(19, -20), (0, -21), (-19, -20)],
            "lune": [(25, -18), (14, -10), (0, -23), (-14, -10), (-25, -18)], "etoile": [(27, -20), (10, -15), (0, -28), (-10, -15), (-27, -20)]}[n]

    def plus(v, D):
        if n == "fer":
            for x in (-9, 0, 9):                            # trois fentes : trois cases a la fois
                D = np.maximum(D, -np.maximum(np.abs(v.X - x) - 1.3, np.abs(v.Z + 3) - 5))
        elif n == "lune":
            D = np.maximum(D, -np.maximum(np.hypot(v.X, v.Z - 1) - 6.4, 5.4 - np.hypot(v.X, v.Z - 4.4)))
        elif n == "etoile":
            D = np.maximum(D, -s_etoile(v.X, v.Z - 0, 9))
        elif n == "cuivre":
            D = np.maximum(D, -(np.hypot(v.X, v.Z - 3) - 2.6))
        return D
    if n == "pierre":
        k = rock(88, (40, 12, 42), 26, 6, .60, .92, .008, .05, M[R["m"]])
        P = getV(k)
        P[:, 1] *= .25 + .75 * sstep(-20, 4, P[:, 2])
        P[:, 0] *= .80 + .35 * sstep(12, -16, P[:, 2])
        setV(k, P)
        k.data.set_sharp_from_angle(angle=math.radians(26))
        L = [k]
    else:
        L = tranche(pts, fil_, 3.4, R["m"], R["f"], 5.5, .24, .7, 4, .42, 30000, plus)
        if n == "etoile":
            k = relief([(8.2 * (.30 + (.70 - .30 * (i // 2 % 2)) * (i % 2)) * math.sin(i * PI / 8), 8.2 * (.30 + (.70 - .30 * (i // 2 % 2)) * (i % 2)) * math.cos(i * PI / 8)) for i in range(16)], 1.4, "lueur_e", .8, .3, False, 3000, .5)
            L.append(k)
    s = 1.12
    LT = (((0, 0, 0), (-14, 0, -26), s), ((-23, -9, 22), (0, 0, 0), 1))
    tr(L, *LT)
    o += L
    h = np.array((-23, -9, 22)) + np.array((0, -2, 13)) * s
    col = tu([(0, 0, 40), (-8, -3, 47), (-18, -7, 45), tuple(h), tuple(h + (0, .5, -8))], [4.6, 4.0, 3.6, 3.6, 3.0], 14, R["b"] if n == "pierre" else R["m"], 40)
    o.append(col)
    if n == "pierre":
        o += tr(ligature(R, -4, 9, 5.4, 1.2), ((0, 0, 0), (0, 0, -20), 1), (tuple(h + (0, 0, -4)), (0, 0, 0), 1))
        o += [place(tours(4.0, 4, 1.2, R["l"]), (0, 0, 32))]
    else:
        o.append(place(lathe([(3.0, 28), (4.6, 28), (4.9, 30), (4.4, 38), (4.9, 45), (3.6, 48), (.01, 49)], 24, M[R["m"]]), (0, 0, 0)))
        o.append(place(bague(28, 4.6, 1.6, R["v"]), (0, 0, 0)))
        o.append(boulon((0, -4.4, 36), 1.3, R["f"]))
    TR = (((9, 0, -2), (0, 0, 0), 1.0), ((0, 0, 0), (0, 31, 0), .96))
    tr(o, *TR)
    vue(52, 32)
    e = pt({"pierre": (-24, -14, 20), "cuivre": (-34, -12, 4), "fer": (-38, -12, 30), "lune": (-23, -13, 22), "etoile": (-23, -13, 22)}[n], *TR)
    peins_rang(nom, n, o, 205 + RANGS.index(n) * 7, eclat=e, kc={"pierre": 3.2, "cuivre": 1.25, "fer": 1.6, "lune": .75, "etoile": .8}[n])


@cle("ciseaux")
def ciseaux():
    """Forces a tondre : une seule bande de fer repliee en ressort, deux lames, un flocon de laine."""
    base()
    metaux()
    cuir_("lien", (.300, .085, .030), .5)
    nacre("nacre", 1.0, .85)
    o = []
    for s in (-1, 1):
        L = lamx([(s * 11, -10), (s * 9.5, 8), (s * 4, 30), (s * -2.5, 54)], [7.5, 8.0, 6.0, .1] if s > 0 else [3.0, 3.0, 2.0, .1], [3.0, 3.0, 2.0, .1] if s > 0 else [7.5, 8.0, 6.0, .1], [2.0, 1.8, 1.3, .1], "fer_f" if s > 0 else "fer", 70, True)
        o.append(pose([L[0]], (0, -1.6 if s > 0 else 1.6, 0))[0])
        P = [(s * 11, 0, -8), (s * 13, 0, -22), (s * 17, 0, -36), (s * 15, 0, -48), (0, 0, -56)]
        k = tu(P, [4.2, 3.0, 2.8, 3.2, 3.4], 4, "fer", 60, lisse=False)
        V = getV(k)
        V[:, 1] *= 1.7
        o.append(setV(k, V) or k)
        o.append(place(tours(4.0, 8, 1.25, "lien", 1.35), (s * 13.6, 0, -30), (0, s * 10, 0)))
    o += [boulon((11, -3.6, -4), 1.6, "fer"), boulon((-11, -3.6, -4), 1.6, "fer")]
    TR = (((0, 0, 1), (0, 0, 14), .94), ((0, 0, 0), (0, 38, 0), 1))
    tr(o, *TR)
    g = rg(4)                                               # la touffe coupee : un nuage de laine et quelques frisons
    v = Vol((-46, -26, 2), (-2, 12, 44), .55)
    for x, z, q in ((-24, 22, 11), (-34, 24, 8), (-14, 25, 8.5), (-28, 32, 8), (-19, 33, 7.5), (-31, 14, 8), (-18, 13, 8), (-24, 10, 6.5), (-38, 17, 5.5), (-10, 18, 6)):
        v.add(ell((x, -8 + g.uniform(-2, 2), z), (q, q * .8, q)), 1.2)
    k = v.mesh((v.D + 1.5 * grandit(v, 3.6, 1, 3) + .8 * grandit(v, 1.6, 1, 5)).astype(np.float32), M["nacre"], 60000)
    teins(k, lambda P, N: melange((.36, .27, .20), (.82, .75, .64), sstep(-.9, .5, N[:, 2] - .5 * N[:, 0] + .8 * bruit(P[:, 0] / 3, P[:, 2] / 3, 3, 4))))
    o.append(k)
    L = []
    q0 = getV(k)
    for i in range(260):
        c = q0[g.integers(len(q0))]
        a = np.linspace(0, g.uniform(3, 6), 10) + g.uniform(0, 6)
        q = g.uniform(1.4, 3.2) * np.linspace(1, .4, 10)
        L.append((np.stack([c[0] + np.cos(a) * q, c[1] - .6 - np.linspace(0, 1.5, 10), c[2] + np.sin(a) * q], 1), .55, (.60, .50, .40), (.92, .86, .76)))
    o.append(brins(L, n=16, seed=2))
    vue(52, 32)

    def ap(T):
        etoile(T, pt((-3, -3, 52), *TR), .11, (2.4, 2.3, 2.2), .8, 14)
    P_("ciseaux", o, (.24, .48, .40), 241, cle=(1, .97, .92), kc=4.2, g=(1, .66, .4), d=(.60, .82, 1), kd=9, k=1.6, expo=1.5, ap=ap)


@cle("seau")
def seau():
    """Seau de bois cercle de fer, plein d'eau, anse levee."""
    base()
    bois("wood", (.190, .095, .042))
    ferre("cercle", (.100, .110, .135), .40, patine=(.17, .065, .026), seuil=.30, ao=6)
    nacre("eau", 1.0, .06)
    o = []
    n = 13
    for i in range(n):                                      # douves
        a = i * 2 * PI / n
        k = block(14.4, 3.6, 58, 400 + i, M["wood"], 8, .6)
        P = getV(k)
        t = P[:, 2] / 58
        P[:, 0] *= .80 + .20 * t
        q = 25.5 + 6.5 * t + P[:, 1]
        b = a + P[:, 0] / 30
        P = np.stack([np.sin(b) * q, -np.cos(b) * q, P[:, 2] - 32 + rg(i).uniform(-1.2, 1.2) * (t > .9)], 1)
        setV(k, P)
        o.append(k)
    for z, r in ((-23, 28.6), (12, 32.8)):
        o.append(displace_(place(bague_plate(r, 1.1, 3.4, "cercle"), (0, 0, z)), .4, 5, 3))
        for a in (-.5, .7, 2.2):
            o.append(boulon((math.sin(a) * (r + 1), -math.cos(a) * (r + 1), z), 1.4, "cercle", (math.sin(a), -math.cos(a), 0)))
    o.append(place(lathe([(.01, -30), (26, -30), (26, -27), (.01, -27)], 40, M["wood"]), (0, 0, 0)))

    def f(x, y):
        r = np.hypot(x - 5, y + 4)
        b = bruit(x / 9, y / 9, 3, 3)
        w = np.sin(r * .75 + b) * np.exp(-r / 16)
        return 1.0 * w, melange((.010, .085, .160), (.120, .420, .560), .35 + .6 * w + .9 * b)
    o.append(disque(29.8, 18.5, f, "eau"))
    a = np.linspace(-PI / 2, PI / 2, 40)
    o.append(tu(np.stack([np.sin(a) * 33, -9 * np.cos(a), 24 + np.cos(a) * 25], 1), 1.5, 9, "cercle"))
    o.append(tu([(-9, -9, 48.2), (0, -9.4, 49.4), (9, -9, 48.2)], [3.0, 3.4, 3.0], 14, "wood", 20))
    for s in (-1, 1):
        o.append(place(block(8, 3.6, 13, 6 + s, M["cercle"], 6, .4), (s * 32.5, 0, 15), (0, 0, 90)))
        o.append(boulon((s * 35, 0, 23.5), 2.2, "cercle", (s, 0, 0)))
    tr(o, ((0, 0, -3), (0, 0, 16), .98), ((0, 0, 0), (0, -5, 0), 1))
    vue(52, 32, 24)

    def ap(T):
        halo(T, (-.12, .30), .05, (2.0, 2.6, 2.8), .8, 1.3)
        gouttes(T, [((-.55, -.10), .10), ((.60, .30), .10)], 4, 9, (.010, .026))
    P_("seau", o, (.62, .44, .22), 243, cle=(1, .96, .88), kc=3.8, g=(1, .74, .4), d=(.5, .85, 1), kd=8, k=1.5, expo=1.4, av=au_sol(-.74, .7), ap=ap)


@cle("canne")
def canne():
    """Canne de noisetier : la ligne part, l'hamecon et le bouchon rouge pendent devant."""
    base()
    ecorce("ecorce", (.180, .090, .036), hi=2.0)
    metaux()
    matiere("lien", (.440, .310, .150), .85, relief=.6, ech=.3, ao=3)
    nacre("nacre", 1.0, .25)
    mk("ligne", (.80, .80, .78), .4, emis=.25)
    bois("wood", (.220, .110, .045))
    P = np.array([(-48, 0, -50), (-24, 0, -22), (4, 0, 14), (26, -2, 38), (46, -5, 46)], float)
    o = [displace_(tu(P, [3.4, 3.0, 2.4, 1.8, 1.0], 14, "ecorce", 90), .45, 4, 3)]
    Q = spline(P, 90)
    for k in (22, 40, 57, 72, 87):                          # anneaux
        o.append(place(rond(2.4, .55, "fer_f", (0, 0, 0), (90, 0, 0)), tuple(Q[k] + (1.6, -1, -3.0))))
    T_ = Q[14] - Q[4]
    for z in (0, 12):
        o.append(vers(tours(3.6, 6, 1.1, "lien", seed=z), tuple(Q[4 + z]), T_))
    mo = [lathe([(.01, -5), (8.6, -5), (8.6, -3.6), (3.6, -3.4), (3.6, 3.4), (8.6, 3.6), (8.6, 5), (.01, 5)], 34, M["wood"]), place(tours(4.6, 5, .75, "ligne"), (0, 0, -3.2)), tu([(0, 0, 5), (5.5, 0, 7), (6.2, 0, 11)], [1.0, .9, 1.4], 8, "fer_f", 14)]
    o += tr(mo, ((0, 0, 0), (90, 0, 0), 1.2), (tuple(Q[24] + (4, -7, -7)), (0, 0, 0), 1))
    o.append(tu([Q[24] + (4, -7, -1), Q[40] + (1.6, -1, -3), Q[57] + (1.6, -1, -3), Q[72] + (1.6, -1, -3), Q[89] + (0, 0, -2)], .42, 6, "ligne", 60))
    o.append(tu([Q[89] + (0, 0, -1), (45, -8, 28), (37, -10, 6), (31, -11, -4)], .45, 6, "ligne", 40))
    q = spline(np.array([(.9, -9, 0), (2.6, -6.4, 0), (6.4, -1.6, 0), (7.6, 2.5, 0), (5.6, 7, 0), (1.5, 9, 0), (1.1, 12, 0), (1.0, 15, 0)], float), 40)
    b = lathe([(.01, -9.2)] + [(x, z) for x, z, _ in q] + [(.01, 15.4)], 60, M["nacre"])
    teins(b, lambda P, N: np.where((P[:, 2] > 1.4)[:, None], (.66, .020, .015), np.where((P[:, 2] > -.4)[:, None], (.02, .02, .02), (.74, .68, .56))))
    o += tr([b], ((0, 0, 0), (0, 24, 0), 1.25), ((27, -12, -14), (0, 0, 0), 1))
    o.append(tu([(23, -12, -24), (20, -12, -32), (19, -12, -37)], .42, 6, "ligne", 12))
    h = [(0, 0, 9), (0, 0, 0), (1.2, 0, -7), (6.5, 0, -10.5), (11.5, 0, -6), (11.8, 0, 1)]
    k = [tu(h, [1.0, 1.15, 1.25, 1.25, 1.0, .1], 9, "fer_f", 50), pique((11.7, 0, -.6), (-.75, 0, -1), 5, .9, "fer_f"), rond(1.7, .65, "fer_f", (0, 0, 10.4), (90, 0, 0))]
    o += tr(k, ((19, -12, -47), (0, 0, 0), 1.0))
    tr(o, ((1, 0, 8), (0, 0, 0), .84))
    vue(52, 32)

    def av(T):
        for i, r in enumerate((.26, .42, .60)):
            anneau(T, (.42, -.50), r, .022, (.10, .42, .62), .30, .7 - .15 * i, 3 + i)
    P_("canne", o, (.14, .42, .60), 245, cle=(1, .97, .90), kc=4.2, g=(1, .76, .45), d=(.55, .85, 1), kd=8, k=1.5, expo=1.5, av=av)


@cle("arme_pierre", "arme_cuivre", "arme_fer", "arme_lune", "arme_etoile")
def tranchants(nom):
    """Fil de lame a fixer : une lame sans manche, son dos porte des colliers vides."""
    n = nom.split("_")[1]
    base()
    R = rang(n)
    o = []
    cx = 17
    if n == "pierre":                                       # eclats de silex pris dans une latte
        matiere("eclat_", (.060, .070, .090), .16, vernis=.8, clair=(.55, .66, .82), relief=.10, ar=.8, ao=4)
        matiere("poix", (.045, .022, .012), .25, vernis=.6, ao=4)
        g = rg(3)
        o.append(place(block(11, 8, 98, 12, M[R["b"]], 18, .9), (3, 0, -49)))
        for i in range(7):
            z = -41 + i * 13.6
            k = rock(140 + i, (25 + g.uniform(-3, 3), 6.0, 15), 22, 6, .56, .90, .006, .04, M["eclat_"])
            P = getV(k)
            P[:, 1] *= .16 + .84 * sstep(-12, 4, P[:, 0])
            P[:, 2] *= .55 + .55 * sstep(-13, 0, P[:, 0])
            setV(k, P)
            k.data.set_sharp_from_angle(angle=math.radians(22))
            o.append(place(k, (-9, 0, z), (0, g.uniform(-9, 9), 0)))
            o.append(displace_(place(H.blob((0, 0, 0), 1, "poix", sub=4), (-1.5, 0, z), (0, 0, 0), (3.6, 5.2, 7.2)), .8, 3, i))
        for z in (-31, 2, 33):
            o += [place(tours(7.8, 4, 1.25, R["l"], .72, seed=1), (3, 0, z))]
            o.append(tu([(9, 3, z + 5), (19, 5, z + 9), (24, 0, z + 4), (19, -5, z - 1), (9, -5, z + 2)], [1.25] * 5, 7, R["l"], 30))
    else:
        if n == "cuivre":
            pts = [(9, -46), (9, 34), (5, 46), (-3, 55), (-13, 42), (-20, 20), (-21, -6), (-15, -30), (-4, -47)]
            fil_, lim, h = pts[3:], 6.5, 4.0
        elif n == "fer":
            z = np.linspace(50, -46, 57)                     # dents de scie, larges
            x = -10 - 9 * np.sin(np.linspace(.25, 2.8, 57)) + np.tile([0, -3.6, -6.0, -1.5], 15)[:57] * -1
            dents = [(float(a), float(b)) for a, b in zip(x, z)]
            pts = [(9, -46), (9, 38), (3, 58)] + dents
            fil_, lim, h = [(3, 58)] + dents, 6.5, 4.4
        elif n == "lune":
            a = np.radians(np.linspace(62, 298, 26))
            ext = [(18 + 50 * math.cos(q) * .92, 52 * math.sin(q) * 1.12) for q in a]
            a = np.radians(np.linspace(296, 64, 22))
            pts = ext + [(26 + 40 * math.cos(q) * .74, 48 * math.sin(q) * 1.10) for q in a]
            fil_, lim, h = ext, 6.0, 3.8
        else:
            pts = [(9, -46), (9, 30), (15, 60), (-4, 47), (-15, 32), (-9, 27), (-25, 9), (-13, 4), (-26, -14), (-11, -17), (-15, -36), (-1, -52)]
            fil_, lim, h = pts[2:], 5.5, 4.4

        def plus(v, D):
            if n == "cuivre":
                for z in (-24, 4, 30):
                    D = np.maximum(D, -(np.hypot(v.X - 1, v.Z - z) - 2.6))
            elif n == "lune":
                for z, r in ((0, 5.0), (19, 3.4), (-19, 3.4)):
                    D = np.maximum(D, -(np.hypot(v.X + 14 - .012 * z * z, v.Z - z) - r))
            elif n == "etoile":
                D = np.maximum(D, -np.maximum(np.abs(v.X + 1.5 + 1.6 * np.sin(v.Z * .16)) - 1.7, np.abs(v.Z) - 32))
            return D
        o += tranche(pts, fil_, h, R["m"], R["f"], lim, .26, .7, 3, .45, 34000, plus)
        if n == "etoile":                                   # veine de lumiere
            z = np.linspace(-31, 31, 40)
            o.append(tu(np.stack([-1.5 - 1.6 * np.sin(z * .16), 0 * z, z], 1), 1.5, 8, "lueur_e"))
        zs = (-26, 0, 26) if n in ("cuivre", "fer") else (-17, 17)
        if n == "lune":
            cx = 20
            o.append(tu([(-1, 0, -30), (3, 0, -15), (4, 0, 0), (3, 0, 15), (-1, 0, 30)], [1.6, 3.0, 3.4, 3.0, 1.6], 12, R["v"], 40))
        for z in zs:
            if n == "cuivre":                               # laniere passee dans le trou
                for q in (0, 2.7):
                    a = np.linspace(0, 2 * PI, 40)
                    o.append(tu(np.stack([11 + np.cos(a) * 11.5, np.sin(a) * 9, z + q + 1.2 * np.sin(a)], 1), 1.45, 8, R["l"]))
                o.append(H.blob((14, -9.6, z + 1.4), (3.0, 2.2, 3.0), R["l"], sub=3))
            else:
                o.append(place(bague_plate(9.6, 1.5, 3.2 if n == "fer" else 2.4, R["v"]), (cx, 0, z), (0, 0, 0)))
                if n == "fer":
                    o += [place(block(9, 5, 6.4, 4 + abs(int(z)), M[R["v"]], 5, .4), (cx - 11, 0, z - 3.2)), boulon((cx - 11, -2.6, z), 1.7, R["f"])]
                    o += [place(block(5.5, 5, 6.4, 9 + abs(int(z)), M[R["v"]], 5, .4), (cx + 12, 0, z - 3.2)), boulon((cx + 12.4, -2.6, z), 1.6, R["f"])]
                elif n == "lune":
                    o += [tu([(3, 0, z * .8), (8, 0, z), (cx - 9, 0, z)], [2.4, 2.0, 2.4], 9, R["v"], 14), boule((cx + 10.6, 0, z), 2.3, "lueur_l", 3)]
                else:
                    o += [place(block(8, 5, 5, 4 + abs(int(z)), M[R["v"]], 5, .4), (cx - 10, 0, z - 2.5)), pique((cx + 10, 0, z), (1, 0, .3), 9, 2.4, R["v"]), boule((cx - 9.5, -3, z), 2.1, "lueur_e", 3)]
    TR = (((-2, 0, 0), (0, 0, 0), .98 if n != "lune" else .90), ((0, 0, 0), (0, 0, 18), 1), ((0, 0, 0), (0, 33, 0), 1))
    tr(o, *TR)
    vue(52, 32)
    e = pt({"pierre": (-20, -3, 26), "cuivre": (-6, -3, 50), "fer": (2, -3, 55), "lune": (-31, -3, 6), "etoile": (12, -3, 54)}[n], *TR)
    peins_rang(nom, n, o, 261 + RANGS.index(n) * 7, eclat=e, kc={"pierre": 4.8, "cuivre": 5.6, "fer": 6.6, "lune": 5.4, "etoile": 3.4}[n], amb=PLAT[n])


@cle("arme_colosse")
def arme_colosse():
    """Meule fendue : la pierre eclatee, cerclee de fer, recousue d'un gros fil d'ambre."""
    base()
    metaux()
    pierre_("meule", (.120, .112, .112), hi=1.6, relief=.6, patine=(.10, .12, .04), seuil=.54)
    ferre("cercle", (.075, .078, .092), .40, patine=(.20, .070, .024), seuil=.34, ao=6)
    bois("wood", (.110, .058, .030))
    gemme("ambre", (.45, .11, .0), (1.0, .46, .03), (1, .90, .46), 2.2, .07, .06, .4)
    cuir_("lien", (.090, .040, .022), .5)
    v = Vol((-46, -13, -46), (46, 13, 46), .62)
    r, a = np.hypot(v.X, v.Z), np.arctan2(v.Z, v.X)
    D = smax(r - 41 + 1.2 * grandit(v, 9, 1, 3), np.abs(v.Y) - 10, 2.0)
    sec = (a * 8 / (2 * PI)) % 1                            # rayons obliques de la meule
    x, z = r * np.cos((sec - .5) * 2 * PI / 8), r * np.sin((sec - .5) * 2 * PI / 8)
    for q in (-9, -3, 3, 9):
        D = np.maximum(D, -np.maximum(np.abs(z - q) - .8, np.maximum(12 - r, 8.6 - np.abs(v.Y))))
    D = np.maximum(D, -(np.maximum(np.abs(v.X), np.abs(v.Z)) - 7.5))
    D = D + .5 * grandit(v, 3.4, 1, 9)
    li = v.X * .92 + v.Z * .40 + 3.2 * np.sin(v.Z * .22 + 1) + 1.8 * np.sin(v.Z * .61) + 1.2 * grandit(v, 7, 1, 12)
    g = [v.mesh(np.maximum(D, li + 3.0).astype(np.float32), M["meule"], 60000), v.mesh(np.maximum(D, 3.0 - li).astype(np.float32), M["meule"], 60000)]
    pose([g[0]], (-2.0, 0, -1.5), (0, -2, 0))
    pose([g[1]], (2.4, 0, 1.8), (0, 3, 0))
    o = g
    o.append(v.mesh(np.maximum(np.maximum(r - 38, np.abs(v.Y) - 6), np.abs(li) - 4.4).astype(np.float32), M["ambre"], 14000))      # la lueur dans la fente
    for z in (-30, -19, 14, 25, 34):                       # points de couture
        c = -(z * .40 + 3.2 * math.sin(z * .22 + 1) + 1.8 * math.sin(z * .61)) / .92
        if abs(c) > 34:
            continue
        s = .5
        o.append(tu([(c - 9, -9, z - 4.4 * s), (c - 6.5, -12.4, z - 3 * s), (c + 1, -13.4, z), (c + 7, -12.4, z + 3 * s), (c + 10, -9, z + 4.4 * s)], [1.9, 2.3, 2.3, 2.3, 1.9], 10, "ambre", 26))
    h = [H.limb([(0, 0, -100), (0, 0, -20), (0, 0, 50)], [5.0, 4.6, 4.6], "wood", 16, 70, .5), place(manche(-96, -70, 5.4, "lien", 90, 1.0, .14), (0, 0, 0)), place(bague(-46, 6.6, 3.2, "cercle"), (0, 0, 0)), place(bague(-99, 6.4, 3.0, "cercle"), (0, 0, 0)), place(bague(-68, 6.0, 2.0, "cercle"), (0, 0, 0)), pique((0, 0, 44), (0, 0, 1), 15, 5.0, "cercle")]
    h += [place(block(17, 27, 17, 4, M["cercle"], 7, .5), (0, 0, -8.5)), boulon((0, -14, 0), 4.2, "cercle")]
    o += pose(h, (0, 0, 0), (0, 0, 0))
    TR = (((0, 0, 18), (0, 0, -30), .74), ((0, 0, 0), (0, 36, 0), 1))
    tr(o, *TR)
    vue(52, 32, 6)

    def ap(T):
        halo(T, (.25, .32), .55, (1.3, .55, .06), .26, 1.6)
        etincelles(T, 16, (0, 0), .85, FEU, 4, 80, .9, .006, .03, 2.0)
    P_("arme_colosse", o, (.74, .46, .20), 291, cle=(1, .96, .88), kc=3.7, g=(1, .66, .3), d=(.6, .80, 1), kd=8, k=1.5, expo=1.4, ap=ap)


@cle("arme_filandiere")
def arme_filandiere():
    """Croc de la Filandiere : chelicere noire et violette, poignee bandee de soie, venin vert."""
    base()
    matiere("croc", (.040, .018, .050), .18, vernis=.9, lo=.5, hi=2.2, clair=(.52, .30, .62), relief=.25, creux=.9, ao=5, ar=1.0)
    gemme("poison", (.020, .12, .004), (.26, .82, .025), (.86, 1, .40), 1.7, .06, .06, .6)
    mk("soie", (.600, .600, .700), .35, lo=.62, hi=1.35, edge=.8, ao=5, cavity=.9, cav_col=(.08, .06, .16))
    mk("poil", (.10, .045, .12), .5, lo=.4, hi=2.4, edge=1.2)
    P = spline(np.array([(12, 0, -10), (-3, 0, 6), (-9, 0, 26), (-2, 0, 45), (17, 0, 58)], float), 90)
    t = np.linspace(0, 1, 90)
    k = tu(P, 9.5 * (1 - t) ** .60 + .05, 26, "croc")
    V = getV(k)
    q = np.array([np.argmin(np.linalg.norm(P - p, axis=1)) for p in V]) / 89
    V[:, 1] *= .72
    setV(k, V + getN(k) * (.45 * np.sin(q * 95) * sstep(.6, .1, q))[:, None])
    o = [k]
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    for i, u in enumerate((.10, .20, .30, .40, .50, .60)):   # dents au creux du croc
        j = int(u * 89)
        n = np.array((T_[j][2], 0, -T_[j][0]))
        o.append(pique(P[j] + n * 7.5 * (1 - u) ** .6, n + T_[j] * .5, 8.5 * (1 - u * .8), 2.0, "croc"))
    j = np.arange(6, 86)                                    # rigole de venin, sur le devant
    r = (9.5 * (1 - t) ** .60)[j]
    o.append(tu(P[j] + np.stack([0 * r, -r * .70, 0 * r], 1), np.interp(t[j], [0, .5, 1], [1.7, 1.2, .5]), 8, "poison"))
    b = H.blob((15, 0, -14), (13, 10.5, 12), "croc", sub=5)
    displace_(b, 1.4, 6, 3)
    o += [b, hairs(b, 420, 7, .35, "poil", 4, (.3, -.2, .1), .9)]
    o.append(H.limb([(17, 0, -17), (26, 0, -31), (36, 0, -50)], [5.4, 4.6, 5.6], "croc", 16, 40, .3))
    g = rg(4)
    for i in range(30):                                     # bandage de soie
        u = i / 29
        c = np.array((19.5, 0, -21)) + np.array((14.5, 0, -24.5)) * u
        d = np.array((14.5, 0, -24.5)) + g.normal(size=3) * 6
        o.append(vers(rond(5.7 + .5 * g.random(), .95, "soie", (0, 0, 0), (0, 0, 0), 0, 360, 40, 6), tuple(c), d))
    for i in range(4):
        o.append(tu([(34, -3, -45), (36 + i * 2, -6, -52), (30 + i * 5, -8, -58 - i * 2)], [.6, .5, .2], 6, "soie", 20))
    d = Vol((-6, -6, -8), (6, 6, 11), .3)
    d.add(ell((0, 0, -2), (3.6, 3.6, 4.2)))
    d.add(limb([(0, 0, 0), (0, 0, 9)], [2.6, .3], 8), 2)
    TR = (((-5, 0, -2), (0, 0, 0), .92), ((0, 0, 0), (0, 5, 0), 1))
    tr(o, *TR)
    p = place_pts(np.array([P[-1]]), *TR)[0]
    o += [place(d.mesh(d.D, M["poison"], 5000), tuple(p + (1.5, 0, -11))), place(boule((0, 0, 0), 1.5, "poison", 3), tuple(p + (2.5, 0, -22)))]
    vue(52, 32)

    def av(T):
        c, w, k = (.86, .90), (.36, .30, .56), [.007, .007]
        for i in range(8):
            a = math.radians(168 + i * 17)
            filet_(T, [c, (c[0] + 1.9 * math.cos(a), c[1] + 1.9 * math.sin(a))], k, w, .55, 1.0)
        for r in (.35, .62, .92, 1.25):
            filet_(T, [(c[0] + r * math.cos(math.radians(q)) * (1 - .04 * (j % 2)), c[1] + r * math.sin(math.radians(q)) * (1 - .04 * (j % 2))) for j, q in enumerate(np.linspace(168, 287, 15))], k, w, .5, 1.0, 60)

    def ap(T):
        c = proj(p[None])[0]
        halo(T, c + (0, -.16), .26, (.45, 1.3, .08), .5, 1.5)
        halo(T, (-.18, .10), .45, (.30, .85, .06), .22, 1.7)
        poussiere(T, 14, (.7, 1.8, .2), 7)
    P_("arme_filandiere", o, (.46, .22, .72), 293, cle=(1, .96, 1), kc=4.4, g=(.72, .42, 1), kg=9, d=(.60, 1, .40), kd=8, k=1.5, expo=1.5, av=av, ap=ap)


@cle("arme_silure")
def arme_silure():
    """Harpon noye : fer barbele ronge, algues, balanes, corde, il ruisselle."""
    base()
    ferre("noye", (.085, .105, .115), .38, patine=(.060, .220, .175), seuil=.36, ao=6, clair=(.60, .74, .78))
    metaux()
    ecorce("bois_o", (.075, .062, .050), rough=.6, hi=2.2)
    matiere("corde_", (.250, .235, .165), .7, relief=.6, ech=.3, ao=3)
    nacre("algue", 1.0, .25)
    matiere("balane", (.560, .530, .440), .7, relief=.6, ao=4)
    pts = [(0, 58), (6, 40), (9, 28), (17, 12), (7, 17), (5.5, 8), (13, -7), (4.5, -3), (3, -14), (-3, -14), (-4.5, -3), (-13, -7), (-5.5, 8), (-7, 17), (-17, 12), (-9, 28), (-6, 40)]
    fil_ = [(-17, 12), (-9, 28), (-6, 40), (0, 58), (6, 40), (9, 28), (17, 12)]
    o = tranche(pts, fil_, 3.8, "noye", "fer_f", 3.6, .34, .9, 5, .42, 30000)
    o.append(H.limb([(0, 0, -10), (0, 0, -22)], [3.6, 5.0], "noye", 16, 20, .3))
    o += [place(bague(-15, 5.0, 1.8, "noye"), (0, 0, 0)), place(bague(-24, 5.8, 2.0, "noye"), (0, 0, 0))]
    o.append(H.limb([(0, 0, -22), (.8, 0, -40), (0, 0, -70)], [4.4, 4.0, 4.2], "bois_o", 16, 50, .7))
    o.append(place(tours(4.6, 7, 1.35, "corde_"), (0, 0, -42)))
    o += corde([(4, -4, -31), (15, -10, -38), (24, -10, -30), (31, -8, -44), (22, -9, -58), (34, -8, -66)], 1.6, "corde_")
    g = rg(7)
    for i in range(7):                                      # algues qui pendent
        z = g.uniform(-34, -8)
        s = g.choice((-1, 1))
        l = g.uniform(24, 40)
        c = np.array((.050, .190, .070)) * g.uniform(.6, 1.4)
        o.append(ruban([(s * 3, -4, z), (s * (9 + g.uniform(0, 6)), -7, z - l * .25), (s * (7 + g.uniform(0, 9)), -8, z - l * .6), (s * (12 + g.uniform(0, 9)), -7, z - l)], [1.2, 3.0, 3.6, 2.6, .1], "algue", (c * .5, c, c * 1.8), .25, .22, 34, 7, .5, i, (.02, .05), .3, ax=(1, .3, 0)))
    for x, y, z, s in ((2, -4.4, -16, 2.6), (-3, -4.0, -11, 2.0), (4, -3.4, -8, 1.7), (-2, -3.6, 4, 1.8), (3, -5, -26, 2.2), (-4.4, -3.4, -21, 1.6)):
        k = lathe([(s * 1.3, -.5), (s * 1.1, s * .7), (s * .62, s * 1.35), (s * .45, s * 1.25), (s * .35, s * .4), (.01, s * .3)], 14, M["balane"])
        o.append(vers(displace_(k, .25, 1.5, int(z) % 7), (x, y, z), (x * .12, -1, .1)))
    TR = (((2, 0, 1), (0, 0, 0), .96), ((0, 0, 0), (0, -40, 0), 1))
    tr(o, *TR)
    vue(52, 32)

    def av(T):
        for i in range(5):                                  # rais de lumiere sous l'eau
            x = -.9 + i * .42
            filet_(T, [(x, 1.1), (x + .35, -.6)], [.05, .14], (.10, .42, .50), .35, 1.2, 20)

    def ap(T):
        for i in range(26):                                 # bulles
            p, r = g.uniform(-1, 1, 2), g.uniform(.012, .040)
            d = np.hypot(X - p[0], Y - p[1]) / r
            T.ajoute(.55 * np.exp(-((d - 1) / .16) ** 2) + .6 * np.exp(-(np.hypot(X - p[0] + r * .4, Y - p[1] - r * .4) / (r * .25)) ** 2), (.6, 1.3, 1.5))
        etoile(T, pt((0, -2, 55), *TR), .11, (1.6, 2.4, 2.5), .8, 12)
    P_("arme_silure", o, (.08, .44, .52), 295, cle=(.92, 1, .97), kc=3.9, g=(.45, .95, .9), kg=8, d=(.50, .75, 1), kd=8, amb=(.09, .13, .15), k=1.6, expo=1.45, av=av, ap=ap)


@cle("arme_vouivre")
def arme_vouivre():
    """Dent de Vouivre : ivoire fendu de braise, garde de griffes, poignee d'ecailles bleues."""
    base()
    metaux()
    matiere("ivoire", (.560, .430, .270), .30, vernis=.5, lo=.45, hi=1.4, trame=(1, 1, .3), relief=.4, clair=(.95, .86, .66), sombre=(.16, .045, .012), creux=.95, ao=6)
    lumi("feu_", (1.0, .30, .03), 4.0)
    nacre("ecaille", 1.0, .22)
    ferre("noirci", (.050, .045, .055), .40, ao=6, clair=(.55, .46, .44))
    v = Vol((-22, -12, -12), (30, 12, 62), .5)
    t = np.linspace(0, 1, 24)
    P = spline(np.array([(0, 0, -10), (-6, 0, 10), (-4, 0, 32), (8, 0, 49), (25, 0, 58)], float), 24)
    g = v.new()
    g.add(limb([tuple(p) for p in P], list(12.0 * (1 - t) ** .72 + .15), 60))
    D = g.D + (np.abs(v.Y) / 12) ** 2 * 3 + .4 * np.sin(v.Z * 1.1 + v.X * .5) * sstep(20, 0, v.Z) + grandit(v, 11, .8)
    f = np.abs(bruit_v(v, 13, 1, 31, 3) + .10 * np.sin(v.Z * .4))                                # fentes
    fe = np.maximum(f * 14 - 1.0, v.Z - 40)
    o = [v.mesh(np.maximum(D, -np.maximum(fe, -(D + 2.4))).astype(np.float32), M["ivoire"], 60000), v.mesh((D + 1.7).astype(np.float32), M["feu_"], 14000)]
    for i in range(5):                                      # griffes de la garde
        a = i * 2 * PI / 5 + .3
        c, s = math.cos(a), math.sin(a)
        o.append(tu([(c * 8, s * 7, -14), (c * 14, s * 11, -9), (c * 14.5, s * 11.5, 1), (c * 10.5, s * 9, 10)], [3.4, 3.0, 2.2, .1], 9, "noirci", 26))
    o += [displace_(place(H.blob((0, 0, 0), 1, "noirci", sub=4), (0, 0, -15), (0, 0, 0), (10.5, 9, 5)), .6, 4, 2)]
    n, m = 150, 120                                         # poignee ecaillee
    z, a = np.linspace(-52, -17, n), np.linspace(0, 1, m, endpoint=False)
    A, Z = np.meshgrid(a, z)
    e, k = LA.ecailles(A, -Z, 9, 4.2)
    r = 5.2 + .7 * np.sin((Z + 52) / 35 * PI) + .9 * e
    c = melange((.010, .040, .105), (.050, .330, .520), e) * (.7 + .6 * k)[..., None]
    F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)]
    o.append(peint_(mesh("poignee", np.stack([np.cos(A * 2 * PI) * r, np.sin(A * 2 * PI) * r, Z], -1).reshape(-1, 3), F, M["ecaille"]), c.reshape(-1, 3)))
    o += [place(bague(-53, 6.4, 2.4, "noirci"), (0, 0, 0)), pique((0, 0, -54), (0, 0, -1), 11, 4.6, "noirci")]
    TR = (((-3, 0, -1), (0, 0, 0), .93), ((0, 0, 0), (0, 25, 0), 1))
    tr(o, *TR)
    vue(52, 32)
    Q = np.array([pt(tuple(P[i]), *TR) for i in (3, 9, 14, 19)])

    def av(T):
        halo(T, (.10, .20), .70, (1.2, .32, .04), .7, 1.6)
        L = []
        for i, (q, l) in enumerate(zip(Q, (.55, .75, .70, .45))):
            L += langues(tuple(q), 118 - i * 8, 4, l, .13, .35, 5 + i, .35)
        feu(T, L, FEU, 5, .11, 1.0)

    def ap(T):
        L = []
        for i, (q, l) in enumerate(zip(Q, (.22, .26, .26, .20))):
            L += langues(tuple(q + (-.05, 0)), 125 - i * 9, 2, l, .05, .4, 15 + i, .35)
        feu(T, L, FEU, 9, .07, .75, op=.8)
        etincelles(T, 28, (.10, .30), .95, FEU, 4, 110, .7, .006, .035, 2.2)
    P_("arme_vouivre", o, (.84, .28, .14), 297, cle=(1, .95, .88), kc=3.3, g=(1, .50, .2), kg=8, d=(.45, .75, 1), kd=7, k=1.4, expo=1.3, av=av, ap=ap)


# ------------------------------------------------------------------ talismans
def cordon(z, mat="lien", w=1.3, ecart=30, perles=None, haut=62):
    """Lacet de cou : deux brins qui montent hors du cadre."""
    o = []
    for s in (-1, 1):
        P = [(s * 1.0, -1, z), (s * ecart * .30, -1, z + (haut - z) * .42), (s * ecart, 4, haut)]
        o += corde(P, w, mat)
        if perles:
            Q = spline(np.array(P, float), 40)
            for i, q in enumerate((12, 17, 22)):
                o.append(boule(tuple(Q[q]), w * (2.0 - .25 * i), perles, 3))
    o.append(H.blob((0, -1, z), (w * 2.4, w * 2.0, w * 2.0), mat, sub=3))
    return o


@cle("tal_racine")
def tal_racine():
    """Racines nouees en coeur, une seve verte bat au milieu."""
    base()
    ecorce("racine", (.170, .092, .046), hi=2.2)
    gemme("seve", (.015, .11, .008), (.10, .68, .06), (.80, 1, .50), 1.7, .06, .07, .6)
    nacre("nacre", 1.0, .45)
    mk("tige", (.18, .24, .06), .6)
    cuir_("lien", (.110, .050, .026), .5)
    g = rg(6)
    o = [H.blob((0, 1, -6), (13, 9, 14), "seve", sub=5)]
    for s in (-1, 1):
        for i in range(4):
            e = 1 + i * .13
            P = [(s * -2, -2 + i, 22 - i), (s * 13 * e, -4 + 2 * i, 25 + i * 1.5), (s * 24 * e, -2 + i, 10), (s * 17 * e, -5 + i, -12), (s * 5, -7 + 3 * i, -29), (s * -7 - i * s * 3, -5 + 2 * i, -40 - i * 3)]
            k = tu(P, [2.4, 4.2 - .5 * i, 4.4 - .5 * i, 3.8 - .4 * i, 2.6, .4], 12, "racine", 80)
            o.append(displace_(k, 1.1, 5, i * 3 + s))
        o.append(displace_(tu([(s * 20, -6, 2), (s * 6, -12, 4), (s * -8, -11, -10), (s * -17, -6, -18)], [2.4, 2.8, 2.4, 1.2], 11, "racine", 50), .8, 4, s + 3))
        for i in range(5):                                  # radicelles
            p = np.array((s * g.uniform(4, 22), -4, g.uniform(-34, -14)))
            o.append(tu([p, p + (s * 6, -2, -4), p + (s * 9, -2, -13)], [1.2, .8, .1], 7, "racine", 14))
    o += rameau([(8, -6, 24), (18, -8, 31), (30, -8, 30)], 1.3, 3, 14, 5.4, (.16, .50, .06), 5)
    o += cordon(29, "lien", 1.4)
    tr(o, ((0, 0, -2), (0, 0, 0), 1.0))
    vue(52, 32)
    c = pt((0, -8, -6))

    def ap(T):
        halo(T, c, .42, (.22, 1.1, .10), .40, 1.6)
        poussiere(T, 18, (.6, 1.8, .4), 7)
    P_("tal_racine", o, (.26, .58, .24), 301, cle=(1, .96, .86), kc=4.2, g=(1, .78, .45), d=(.55, 1, .6), kd=7, k=1.4, expo=1.45, ap=ap)


@cle("tal_braise")
def tal_braise():
    """Une braise qui ne s'eteint pas, tenue par quatre griffes de fer noirci."""
    base()
    lave("braise", (.030, .018, .016), (1, .30, .02), .085, .115, 10, .5, 0, 5.0, 1.0, .7)
    ferre("noirci", (.055, .050, .058), .40, ao=6, clair=(.62, .50, .46))
    laiton("laiton")
    cuir_("lien", (.060, .032, .026), .5)
    k = rock(37, (42, 36, 46), 20, 6, .56, .90, .012, .05, M["braise"])
    k.data.set_sharp_from_angle(angle=math.radians(28))
    o = [place(k, (0, 0, -8), (0, 8, 10))]
    for i in range(6):
        a = i * PI / 3 + .52
        c, s = math.cos(a), math.sin(a)
        o.append(tu([(c * 5, s * 5, 26), (c * 21, s * 19, 20), (c * 29, s * 25, -2), (c * 22, s * 19, -24), (c * 13, s * 12, -29)], [3.0, 3.4, 3.2, 2.6, .2], 5, "noirci", 50, lisse=False))
        o.append(boulon((c * 27.6, s * 24.4, 6), 1.8, "laiton", (c, s, .2)))
    o.append(place(lathe([(.01, 22), (8, 22), (10.5, 25), (8.5, 29), (4, 31), (3.4, 34), (.01, 35)], 26, M["noirci"]), (0, 0, 0)))
    o.append(rond(4.6, 1.3, "noirci", (0, 0, 38), (90, 0, 0)))
    o += cordon(43, "lien", 1.4, 26)
    tr(o, ((0, 0, -3), (0, 0, 0), 1.03))
    vue(52, 32)
    c = pt((0, -18, -10))

    def av(T):
        feu(T, langues((0, -.20), 90, 8, .85, .15, .55, 4, .3), FEU, 5, .10, .75)

    def ap(T):
        halo(T, c, .50, (1.5, .42, .04), .42, 1.6)
        etincelles(T, 28, c, .95, FEU, 4, 90, .8, .006, .035, 2.2)
    P_("tal_braise", o, (.86, .28, .12), 303, cle=(1, .95, .90), kc=3.8, g=(1, .55, .25), kg=8, d=(.70, .75, 1), kd=7, k=1.3, expo=1.3, av=av, ap=ap)


@cle("tal_plume")
def tal_plume():
    """Trois plumes blanches et bleues serrees dans un anneau d'argent."""
    base()
    nacre("nacre", 1.0, .5)
    argente("argent_")
    gemme("azur", (.01, .10, .34), (.08, .50, .92), (.85, 1, 1), 1.5, .05, .05, .4)
    cuir_("lien", (.120, .140, .190), .5)
    o = []
    for x, a, L, w, c0, c1, s in ((-3, 197, 66, 15, (.62, .66, .70), (.80, .84, .86), 3), (3, 163, 66, 15, (.62, .66, .70), (.80, .84, .86), 8), (0, 180, 78, 17, (.10, .32, .70), (.46, .74, .92), 12)):
        p = penne(L, w, (.80, .80, .76), c0, c1, s, .05 if a > 180 else -.05, .55 if a == 180 else 0)
        o += tr(p, ((0, 0, 0), (0, a, 0), 1), ((x, -3 if a == 180 else 2, 18), (0, 0, 0), 1))
    o.append(place(lathe([(5.4, 8), (7.4, 9), (7.0, 13), (7.6, 17), (6.4, 22), (4.0, 25), (3.0, 28), (.01, 28.5)], 30, M["argent_"], cap=False), (0, 0, 0)))
    o += [place(bague_plate(7.4, .8, 1.0, "argent_"), (0, 0, 9)), place(bague_plate(7.8, .8, .8, "argent_"), (0, 0, 17))]
    o.append(place(taille(11, 4.0, 5, "azur"), (0, -7.6, 13), (90, 0, 0)))
    o.append(rond(4.2, 1.2, "argent_", (0, 0, 32), (90, 0, 0)))
    o += cordon(36, "lien", 1.3, 26, "argent_")
    tr(o, ((0, 0, 4), (0, 0, 0), .95), ((0, 0, 0), (0, 6, 0), 1))
    vue(52, 32)

    def av(T):
        for i, (y, w) in enumerate(((.30, .05), (-.10, .035), (-.52, .055))):
            s = 1 if i % 2 else -1
            filet_(T, [(-1.05 * s, y - .18), (-.4 * s, y + .06), (.25 * s, y - .06), (1.05 * s, y + .16)], [.002, w, w * .8, .002], (.40, .85, 1.2), .5, 1.3, 40, .02)

    def ap(T):
        poussiere(T, 16, (1.1, 1.6, 2.0), 7)
        etoile(T, pt((0, -12, 14)), .08, (1.6, 2.2, 2.6), .8, 10)
    P_("tal_plume", o, (.28, .56, .80), 305, cle=(.97, .99, 1), kc=3.3, g=(.75, .92, 1), kg=6, d=(1, .82, .66), kd=5, k=1.4, expo=1.2, av=av, ap=ap)


@cle("tal_roc")
def tal_roc():
    """Pierre grise percee, un signe grave luit dans le creux, grosse chaine."""
    base()
    pierre_("roc", (.175, .175, .190), hi=1.5, patine=(.10, .13, .035), seuil=.50)
    metaux()
    ferre("noirci", (.070, .074, .088), .40, ao=6, clair=(.55, .60, .70))
    lumi("signe", (.95, .62, .16), 2.6)
    k = rock(143, (58, 26, 66), 22, 6, .62, .92, .010, .04, M["roc"])
    P = getV(k)
    P[:, 1] = np.maximum(P[:, 1], -11.5 + .5 * bruit(P[:, 0] / 6, P[:, 2] / 6, 3, 5))        # la face dressee
    setV(k, P)
    k.data.set_sharp_from_angle(angle=math.radians(28))
    o = [place(k, (0, 0, -9))]
    for L in ([(0, 14), (0, -32)], [(0, 14), (-13, 2), (0, -9), (13, 2), (0, 14)], [(-14, -16), (0, -26), (14, -16)]):
        for a, b in zip(L, L[1:]):
            a, b = np.array((a[0], -11.6, a[1]), float), np.array((b[0], -11.6, b[1]), float)
            o.append(tu(np.linspace(a, b, 8), [1.3, 1.7, 1.7, 1.3], 6, "signe"))
            o += [tu(np.linspace(a, b, 8) + (0, .5, 0), [2.4, 2.9, 2.9, 2.4], 6, "noirci")]
    o.append(place(block(14, 30, 9, 4, M["noirci"], 7, .5), (0, 0, 19)))
    o.append(rond(6.0, 2.1, "noirci", (0, 0, 32), (90, 0, 0)))
    for s in (-1, 1):
        o += chaine([(s * 3, 0, 36), (s * 12, 0, 46), (s * 27, 2, 62)], 4.4, 1.5, "noirci")
    tr(o, ((0, 0, -1), (0, 0, 0), 1.06), ((0, 0, 0), (0, -5, 0), 1))
    vue(52, 32, 4)
    c = pt((0, -14, -8))

    def ap(T):
        halo(T, c, .45, (1.2, .68, .12), .30, 1.6)
        poussiere(T, 14, (1.6, 1.1, .5), 7)
    P_("tal_roc", o, (.52, .46, .44), 307, cle=(1, .96, .90), kc=4.0, g=(1, .74, .4), d=(.55, .75, 1), kd=9, k=1.7, expo=1.35, ap=ap)


@cle("tal_ventre")
def tal_ventre():
    """Petite corne d'abondance en pendentif : ble, baies, champignon."""
    base()
    matiere("corne", (.300, .150, .058), .28, vernis=.6, lo=.4, hi=2.2, trame=(1, 1, .3), relief=.5, clair=(.86, .62, .32), creux=.9, ao=5)
    dore("or_")
    gemme("pulpe", (.14, .000, .012), (.80, .018, .035), (1, .55, .40), .85, .09, .09, .35)
    gemme("raisin", (.045, .004, .070), (.28, .035, .36), (.95, .62, 1), .8, .10, .08, .3)
    mk("grainb", (.560, .300, .065), .55, lo=.45, hi=1.7, edge=1.4, ao=4)
    mk("chair", (.70, .55, .36), .6)
    mk("chap", (.260, .085, .025), .4, lo=.4, hi=2.0)
    nacre("nacre", 1.0, .5)
    cuir_("lien", (.110, .050, .026), .5)
    P = spline(np.array([(15, -6, -14), (-2, -2, -18), (-19, 0, -12), (-27, 0, 3), (-20, 0, 17), (-7, 0, 21)], float), 110)
    t = np.linspace(0, 1, 110)
    k = tu(P, 15.5 * (1 - t) ** .85 + 1.3, 40, "corne")
    n = np.array([np.argmin(np.linalg.norm(P - p, axis=1)) for p in getV(k)[::1]]) / 109
    setV(k, getV(k) + getN(k) * (.55 * np.sin(n * 120))[:, None])
    o = [k]
    T_ = P[0] - P[4]
    o += [vers(bague_plate(15.8, 1.6, 2.4, "or_"), tuple(P[1]), T_), vers(bague_plate(11.0, .9, 1.5, "or_"), tuple(P[34]), P[33] - P[36]), boule(tuple(P[-1]), 3.0, "or_", 3)]
    g = rg(5)
    c0, d = P[0], T_ / np.linalg.norm(T_)
    u = np.cross(d, (0, 1, 0))
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    for i in range(24):                                     # fruits
        a, q = g.uniform(0, 2 * PI), 12.5 * g.random() ** .5
        p = c0 + u * math.cos(a) * q + w * math.sin(a) * q + d * g.uniform(1, 11 - q * .4)
        o.append(boule(tuple(p), g.uniform(3.3, 4.8), "pulpe" if i % 2 else "raisin", 3))
    o += LA.champignon(tuple(c0 + d * 9 + (0, -7, 6)), tuple(d + (0, -.6, .6)), 7, 8, "chap", "chair", "chap")
    for q, e, l in ((-.45, 1, 31), (-.1, 0, 34), (.25, 2, 30)):                              # epis
        v_ = d + np.array((0, -.1, q))
        o += LA.epi((c0[0] + 3, c0[2] + 2), (v_[0], v_[2] + .35), l, "grainb", "grainb", e, c0[1] + 3, 7, 18)
    for a in (-30, 15):
        o.append(tr([feuille_v(19, 6, (.12, .38, .05), a + 40)], ((0, 0, 0), (30, 75 + a, 0), 1), (tuple(c0 + (4, -9, -6)), (0, 0, 0), 1))[0])
    o.append(rond(3.6, 1.1, "or_", (-14, 0, 24), (90, 0, 0)))
    c = cordon(29, "lien", 1.3, 26)
    o += pose(c, (-14, 0, 0))
    tr(o, ((-1, 0, 1), (0, 0, 0), 1.0))
    vue(52, 32)
    P_("tal_ventre", o, (.30, .50, .34), 309, cle=(1, .96, .86), kc=4.0, g=(1, .74, .38), d=(.6, .85, 1), k=1.5, expo=1.4)


@cle("tal_mineur")
def tal_mineur():
    """Medaille de cuivre : pic et marteau croises sur une roue, une gemme de fond de mine."""
    base()
    metaux()
    gemme("verte", (.005, .10, .08), (.03, .72, .50), (.80, 1, .92), 1.5, .05, .05, .5)
    ferre("noirci", (.055, .055, .066), .40, ao=6, clair=(.60, .62, .70))
    bois("wood", (.130, .066, .032))
    cuir_("lien", (.090, .042, .024), .5)
    ro = LD.engrenage(33, 12, 3.4, "cuivre", 0, .16)
    o = [place(ro, (0, 2, -8), (90, 0, 0)), place(bague_plate(24.5, 1.5, 1.6, "cuivre_f"), (0, -2.2, -8), (90, 0, 0))]
    o.append(place(displace_(lathe([(.01, 0), (23, 0), (23, 1.0), (.01, 1.0)], 60, M["noirci"]), .5, 5, 3), (0, -1.2, -8), (90, 0, 0)))
    for s in (-1, 1):
        k = [H.limb([(0, 0, -30), (0, 0, 22)], [2.4, 2.1], "wood", 12, 30, .3)]
        if s < 0:                                           # le pic
            k.append(tu([(-19, 0, 10), (-9, 0, 18), (0, 0, 20), (9, 0, 18), (19, 0, 10)], [.2, 2.8, 3.4, 2.8, .2], 5, "fer_f", 50, lisse=False))
        else:
            k += [place(block(20, 8, 9, 5, M["fer_f"], 9, .6), (0, 0, 14)), place(block(4, 9, 10, 6, M["noirci"], 5, .4), (-7.6, 0, 13.5)), place(block(4, 9, 10, 7, M["noirci"], 5, .4), (7.6, 0, 13.5))]
        o += tr(k, ((0, -7 - 2.4 * (s > 0), 0), (0, 0, 0), .98), ((0, 0, -9), (0, s * -42, 0), 1))
    o.append(place(taille(15, 5.4, 5, "verte"), (0, -14, -9), (90, 0, 0)))
    for i in range(6):
        a = i * PI / 3
        o.append(boulon((math.cos(a) * 28.5, -2.0, math.sin(a) * 28.5 - 8), 1.6, "cuivre_f"))
    o += [rond(4.6, 1.5, "cuivre", (0, 0, 29), (90, 0, 0))] + cordon(34, "lien", 1.4, 26)
    tr(o, ((0, 0, 0), (0, 0, 0), 1.08), ((0, 0, 0), (0, 0, -8), 1))
    vue(52, 32)

    def ap(T):
        c = pt((0, -20, -9))
        halo(T, c, .22, (.12, 1.2, .8), .45, 1.5)
        etoile(T, c + (-.05, .08), .10, (1.8, 2.6, 2.3), .8, 12)
    P_("tal_mineur", o, (.22, .36, .62), 311, cle=(1, .95, .88), kc=3.9, g=(1, .62, .36), d=(.55, .82, 1), kd=8, k=1.5, expo=1.35, ap=ap)


@cle("tal_bourse")
def tal_bourse():
    """Bourse de cuir rouge ventrue, fendue d'or : les pieces sortent."""
    base()
    dore("or_", (.70, .38, .090), .22)
    cuir_("bourse", (.300, .045, .036), .42, vernis=.3)
    cuir_("lien", (.070, .034, .022), .5)
    n, m = 150, 260
    q = spline(np.array([(.5, -40, 0), (17, -39, 0), (29, -28, 0), (31, -13, 0), (22, 5, 0), (11, 15, 0), (8.6, 19, 0), (12, 26, 0), (18, 33, 0)], float), n)
    a = np.arange(m) / m * 2 * PI
    T_, A = np.meshgrid(np.linspace(0, 1, n), a, indexing="ij")
    f = np.cos(A * 11 + .8 * np.sin(A * 3))
    r = q[:, :1] * (1 + .15 * sstep(.45, .85, T_) * f + .05 * bruit(np.cos(A) * 1.4, np.sin(A) * 1.4, 3, 5, z=T_ * 3))
    V = np.stack([np.cos(A) * r, np.sin(A) * r * .82, q[:, 1:2] + 1.6 * f * sstep(.9, 1, T_)], -1).reshape(-1, 3)
    F = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(n - 1) for j in range(m)]
    s = mesh("bourse", V, F, M["bourse"])
    apply_mod(s, "SOLIDIFY", thickness=1.4, offset=0)
    o = [s]
    a = np.linspace(0, 2 * PI, 50)
    for z in (17.2, 20):
        o += corde(np.stack([np.cos(a) * 9.8, np.sin(a) * 8.4, z + 0 * a], 1), 1.2, "lien", lisse=False)
    for sg in (-1, 1):
        o += corde([(sg * 2, -9, 18), (sg * 8, -17, 10), (sg * 11, -24, -2)], 1.1, "lien")
        o.append(boule((sg * 11, -25, -4), 2.6, "or_", 3))

    def piece(R=7.6):
        k = lathe([(.01, -.9), (R - .8, -.9), (R, -.5), (R, .5), (R - .8, .9), (R - 1.4, .55), (.01, .55)], 40, M["or_"])
        return displace_(k, .16, 2, 3)
    g = rg(7)
    e = relief([(4.6 * (.42 + .58 * (i % 2)) * math.sin(i * PI / 5), 4.6 * (.42 + .58 * (i % 2)) * math.cos(i * PI / 5)) for i in range(10)], .8, "or_", .6, .3, False, 900, .4)
    for x, y, z, rx, ry, u in ((27, -26, -33, 72, 24, 1.25), (-25, -27, -34, 66, -26, 1.2), (4, -36, -37, 40, 10, 1.15), (39, -14, -34, 30, 30, 1.1), (4, -4, 35, 78, 14, 1.0), (-7, 0, 36, 82, -22, 1.0), (-38, -12, -36, 34, 20, 1.1)):
        k = [piece(), place(copy(e), (0, 0, 1.0), (90, 0, 0))]
        o += pose(k, (x, y, z), (rx, 0, ry), u)
    bpy.data.objects.remove(e)
    o.append(place(relief([(0, 9), (7.5, 0), (0, -9), (-7.5, 0)], 2.0, "or_", .8, .4, False, 2500, .7), (0, -26, -16), (8, 0, 0)))
    c = cordon(24, "lien", 1.3, 30)
    o += pose(c, (0, 5, 0))
    tr(o, ((0, 0, 2), (0, 0, 0), 1.06))
    vue(52, 32, 8)

    def ap(T):
        etoile(T, pt((27, -30, -30)), .12, (2.8, 2.3, 1.3), .9, 12)
        etoile(T, pt((0, -30, -14)), .08, (2.8, 2.3, 1.3), .8, 12)
        poussiere(T, 12, (2.0, 1.4, .5), 7)
    P_("tal_bourse", o, (.20, .46, .40), 313, cle=(1, .95, .86), kc=3.8, g=(1, .72, .35), d=(.6, .85, 1), kd=7, k=1.5, expo=1.35, av=au_sol(-.70, .8), ap=ap)


@cle("tal_aube")
def tal_aube():
    """Soleil d'or a demi leve sur un horizon d'email rose et nuit."""
    base()
    dore("or_", (.78, .44, .120), .22)
    nacre("email", 1.0, .10)
    gemme("jour", (.75, .22, .03), (1.0, .66, .18), (1, 1, .80), 2.6, .06, .05, .3)
    cuir_("lien", (.110, .060, .110), .5)
    o = [place(bague_plate(27, 2.2, 3.4, "or_"), (0, 0, -6), (90, 0, 0))]

    def f(x, y):
        z = y
        b = bruit(x / 9, y / 4, 3, 5)
        c = melange((.90, .34, .16), (.26, .055, .30), sstep(-6, 22, z + 5 * b))
        c = melange(c, (.040, .030, .16), sstep(12, 26, z + 4 * b))
        w = z + 6 - 1.4 * np.sin(x * .35)
        c = melange(c, np.where((np.abs((w * .9) % 3 - 1.5) < .5)[..., None], (.10, .30, .46), (.015, .070, .170)), sstep(.3, -.3, w))
        return .3 * b, c
    d = disque(26, 0, f, "email")
    o.append(place(d, (0, -1.0, -6), (90, 0, 0)))
    v = Vol((-14, -6, -8), (14, 6, 14), .4)                  # le demi-soleil
    D = np.maximum(np.sqrt((v.X / 11.5) ** 2 + (v.Y / 5) ** 2 + ((v.Z + 6) / 11.5) ** 2) * 11.5 - 11.5, -5.6 - v.Z)
    o.append(place(v.mesh(D.astype(np.float32), M["jour"], 9000), (0, -2, -6)))
    for i in range(9):                                      # rayons de metal, qui depassent du cercle
        a = math.radians(-2 + i * 23)
        c, s = math.cos(a), math.sin(a)
        l = 40 if i % 2 == 0 else 31
        o.append(tu([(c * 13.5, -3.4, s * 13.5 - 12), (c * (l * .6), -4.2, s * l * .6 - 12), (c * l, -2, s * l - 12)], [.6, 2.4 if i % 2 == 0 else 1.7, .1], 4, "or_", 20, lisse=False))
    o.append(tu([(-27, -3, -12), (0, -4.4, -11.4), (27, -3, -12)], [1.5, 1.7, 1.5], 9, "or_", 30))
    for i in range(3):                                      # pampilles
        x = (i - 1) * 13
        z = -32.6 + .07 * x * x * .5
        o += [rond(1.8, .6, "or_", (x, 0, z - 1.6), (90, 0, 0)), place(taille(12 - abs(i - 1) * 2, 3.0, 5 + i, "jour"), (x, 0, z - 10), (180, 0, 0))]
    o += [rond(4.4, 1.4, "or_", (0, 0, 33), (90, 0, 0))] + cordon(38, "lien", 1.3, 26, "or_")
    tr(o, ((0, 0, 0), (0, 0, 0), 1.08), ((0, 0, 0), (0, -6, 0), 1))
    vue(52, 32)
    c = pt((0, -8, -8))

    def av(T):
        rayons(T, c, (2.0, .95, .45), .9, 5, 5, 1.2)
        halo(T, c, .80, (1.2, .48, .30), .7, 1.7)

    def ap(T):
        halo(T, c, .30, (1.9, 1.1, .35), .55, 1.5)
        etoile(T, c + (0, .02), .20, (2.8, 2.2, 1.3), .7, 0)
    P_("tal_aube", o, (.86, .38, .44), 315, cle=(1, .95, .86), kc=3.6, g=(1, .60, .45), kg=7, d=(.80, .62, 1), kd=7, k=1.4, expo=1.25, av=av, ap=ap)


# ------------------------------------------------------------------ les cinq fils
def bobinage(R, z0, z1, r, mat, couches=3, seed=0, pas=1.0):
    """Fil croise autour d'un noyau : R(z) rayon du noyau."""
    o = []
    g = rg(seed)
    for c in range(couches):
        h = z1 - z0
        nt = h / (r * (2.0 if c < couches - 1 else 3.6) * pas)
        t = np.linspace(0, 1, int(nt * 44))
        z = z0 + h * t
        q = np.array([R(k) for k in z]) + r * (1 + 1.5 * c) + .25 * r * np.sin(t * 60 + c)
        a = t * 2 * PI * nt * (1 if c % 2 else -1) + g.uniform(0, 6)
        if c == couches - 1:
            z = z + r * 2.4 * np.sin(a * .5)
        o.append(tu(np.stack([np.cos(a) * q, np.sin(a) * q, z], 1), np.full(len(t), r), 7, mat))
    return o


@cle("fil_meule", "fil_soie", "fil_eau", "fil_ciel", "fil_aube")
def fils(n):
    """Les fils des boss : chacun sa bobine, sa couleur, sa magie."""
    base()
    metaux()
    libre = [(14, -16, -10), (30, -20, -22), (38, -14, -4), (26, -12, 14), (42, -10, 30), (58, -8, 26)]
    kw, av, ap, TR = {}, None, None, None
    if n == "fil_meule":                                    # deux petites meules, un fil d'ambre rouille
        pierre_("roc", (.170, .160, .155), hi=1.5, relief=.7, patine=(.10, .12, .04), seuil=.52)
        gemme("fil", (.40, .09, .0), (1.0, .40, .025), (1, .86, .40), 1.5, .10, .16, .4)
        bois("wood", (.110, .058, .030))
        o = []
        for z in (-29, 29):
            v = Vol((-31, -31, -7), (31, 31, 7), .6)
            r, a = np.hypot(v.X, v.Y), np.arctan2(v.Y, v.X)
            D = smax(r - 27 + 1.0 * grandit(v, 8, 1, 3 + z), np.abs(v.Z) - 5.4, 1.6)
            s = ((a * 8 / (2 * PI)) % 1 - .5) * 2 * PI / 8 * r
            D = np.maximum(D, -np.maximum(np.minimum(np.abs(s - 3), np.abs(s + 3)) - .8, np.maximum(4.2 - np.abs(v.Z), 8 - r)))
            o.append(place(v.mesh((D + .5 * grandit(v, 3, 1, 7)).astype(np.float32), M["roc"], 24000), (0, 0, z)))
        o.append(H.limb([(0, 0, -44), (0, 0, 44)], [5, 5], "wood", 16, 40, .4))
        o += bobinage(lambda z: 9 + 6.5 * math.cos(z / 24 * 1.4), -23, 23, 1.5, "fil", 3, 2)
        o.append(tu([(16, -9, -4), (26, -18, -16), (38, -20, -10), (40, -18, 8), (52, -14, 14), (66, -10, 6)], [1.5] * 6, 8, "fil", 80))
        TR = (((-4, 0, 0), (0, 0, 0), .92), ((0, 0, 0), (0, 30, 0), 1))
        coul, fond_, kw = (1.3, .55, .06), (.72, .44, .20), dict(cle=(1, .95, .86), kc=3.8, g=(1, .62, .28), d=(.6, .8, 1), expo=1.35)
    elif n == "fil_soie":                                   # fuseau fait d'une patte de tisserelle
        mk("fil", (.470, .430, .660), .30, lo=.5, hi=1.35, edge=.5, emis=.03, ao=5, cavity=.95, cav_col=(.05, .03, .16))
        matiere("patte", (.045, .020, .058), .20, vernis=.8, lo=.5, hi=2.4, clair=(.56, .34, .66), ao=5)
        mk("poil", (.12, .06, .15), .5, hi=2.2)
        k = [H.limb([(0, 0, -30), (1, 0, -52)], [4.6, 2.6], "patte", 14, 26, .3), H.limb([(0, 0, 30), (0, 0, 44)], [4.2, 5.2], "patte", 14, 20, .3), pique((1, 0, -51), (.25, 0, -1), 17, 2.8, "patte"), pique((0, 0, 44), (.5, 0, 1), 17, 3.6, "patte"), pique((0, 0, 44), (-.6, 0, .8), 11, 2.8, "patte")]
        o = k + [hairs(q, 160, 4.5, .28, "poil", 5, (0, 0, .2), 1.0) for q in k[:2]]
        o.append(H.limb([(0, 0, -34), (0, 0, 34)], [4, 4], "patte", 12, 10, 0))
        o += bobinage(lambda z: 3 + 16 * max(0, math.cos(z / 33 * PI / 2)) ** .8, -32, 32, .95, "fil", 4, 3)
        g = rg(4)
        for i in range(5):
            o.append(tu([(14, -10, -6 + i * 3), (24 + i, -16, -16 + i * 5), (36 + i * 2, -15, -8 + i * 6), (62, -10, -20 + i * 13)], [.55] * 4, 6, "fil", 60))
        TR = (((-4, 0, 1), (0, 0, 0), .90), ((0, 0, 0), (0, 30, 0), 1))
        coul, fond_, kw = (.62, .50, 1.3), (.42, .24, .74), dict(cle=(.98, .96, 1), kc=2.5, g=(.70, .50, 1), kg=7, d=(.6, .8, 1), expo=1.2)

        def av(T):
            c, w, k = (.92, -.10), (.40, .34, .62), [.006, .006]
            for i in range(9):
                a = math.radians(100 + i * 20)
                filet_(T, [c, (c[0] + 2.0 * math.cos(a), c[1] + 2.0 * math.sin(a))], k, w, .55, 1.0)
            for r in (.30, .55, .85, 1.18, 1.5):
                filet_(T, [(c[0] + r * math.cos(math.radians(q)) * (1 - .04 * (j % 2)), c[1] + r * math.sin(math.radians(q)) * (1 - .04 * (j % 2))) for j, q in enumerate(np.linspace(100, 260, 17))], k, w, .5, 1.0, 60)
    elif n == "fil_eau":                                    # enroule sur une arete de poisson
        gemme("fil", (.004, .10, .22), (.03, .56, .78), (.75, 1, 1), 1.4, .10, .06, .5)
        matiere("arete", (.560, .500, .380), .45, relief=.4, clair=(.92, .88, .74), ao=5, vernis=.2)
        nacre("algue", 1.0, .25)
        o = [tu([(0, 0, -52), (0, 0, 0), (0, 0, 46)], [2.0, 3.4, 2.6], 12, "arete", 40)]
        for i, z in enumerate((-40, -33, 30, 37)):
            for s in (-1, 1):
                o.append(tu([(0, 0, z), (s * 10, 0, z + 3 * np.sign(z)), (s * 20, 0, z + 11 * np.sign(z) * (1 if z > 0 else .6))], [2.4, 1.8, .2], 9, "arete", 22))
        for s in (-1, 1):
            o.append(tu([(0, 0, -50), (s * 7, 0, -58), (s * 17, 0, -64)], [2.0, 1.6, .2], 8, "arete", 16))
        h = Vol((-13, -9, 40), (13, 9, 66), .5)              # la tete
        D = np.sqrt((h.X / 10) ** 2 + (h.Y / 5.5) ** 2 + ((h.Z - 52) / 11) ** 2) * 9 - 9
        D = np.maximum(D, -(np.sqrt((h.X - 4) ** 2 + ((h.Y + 4) / 1.6) ** 2 + (h.Z - 54) ** 2) - 3.4))
        o.append(h.mesh(D.astype(np.float32), M["arete"], 9000))
        o += bobinage(lambda z: 5 + 12.5 * max(0, math.cos(z / 27 * PI / 2)) ** .7, -25, 25, 1.35, "fil", 3, 5)
        o.append(tu([(15, -10, -4), (27, -18, -18), (40, -17, -10), (38, -14, 10), (54, -11, 16), (68, -9, 4)], [1.35] * 6, 8, "fil", 80))
        for i in range(3):
            c = np.array((.050, .190, .070))
            o.append(ruban([(-6 + 5 * i, -6, 26), (-12 + 9 * i, -10, 14), (-16 + 12 * i, -17, 2), (-12 + 10 * i, -16, -16)], [1.4, 3.0, 2.6, .1], "algue", (c * .5, c, c * 1.8), .25, .22, 30, 7, .5, i, (.02, .05), .3))
        TR = (((-3, 0, -2), (0, 0, 0), .84), ((0, 0, 0), (0, 32, 0), 1))
        coul, fond_, kw = (.10, .75, 1.2), (.07, .42, .56), dict(cle=(.94, 1, 1), kc=3.6, g=(.45, .95, .95), kg=7, d=(.5, .75, 1), expo=1.25)

        def av(T):
            for i, r in enumerate((.95, .70, .46)):
                anneau(T, (-.05, -.66), r, .030, (.10, .46, .66), .30, .8, 3 + i)

        def ap(T):
            gouttes(T, [((.40, -.30), .22), ((-.40, -.55), .22), ((-.5, .3), .25)], 4, 26, (.008, .028))
    elif n == "fil_ciel":                                   # tenu dans une serre, il crepite
        gemme("fil", (.03, .12, .42), (.32, .68, 1.0), (1, 1, 1), 2.0, .10, .06, .5)
        matiere("serre", (.050, .110, .190), .30, vernis=.4, lo=.45, hi=2.2, clair=(.45, .75, .95), relief=.5, creux=.92, ao=6)
        matiere("griffe", (.045, .035, .045), .22, vernis=.7, clair=(.70, .56, .48), ao=4)
        o = []
        for i in range(5):                                  # cinq doigts referment la pelote
            a = math.radians((-150, -75, 0, 75, 150)[i] - 90)
            c, s = math.cos(a), math.sin(a)
            P = np.array([(c * 7, s * 7, -34), (c * 25, s * 23, -24), (c * 30, s * 28, -2), (c * 25, s * 23, 15)], float)
            k = tu(P, [6.4, 5.4, 4.6, 3.6], 14, "serre", 60)
            q = np.array([np.argmin(np.linalg.norm(spline(P, 60) - p, axis=1)) for p in getV(k)]) / 59
            setV(k, getV(k) + getN(k) * (.8 * np.abs(np.sin(q * 26)))[:, None])
            o += [k, tu([tuple(P[-1] - (c, s, 2)), (c * 22, s * 20, 24), (c * 12, s * 11, 31)], [3.6, 2.8, .1], 10, "griffe", 24)]
        o.append(displace_(H.limb([(0, 0, -34), (0, 0, -46), (0, 0, -64)], [10, 8, 9], "serre", 20, 40, .6), .8, 4, 3))
        o.append(boule((0, 0, 0), 18, "fil", 4))
        g = rg(3)
        for i in range(44):                                 # la pelote
            b = rond(19.4 + g.uniform(0, 1.6), 1.25, "fil", (0, 0, 0), (0, 0, 0), 0, 360, 50, 6)
            o.append(place(b, (0, 0, 0), tuple(g.uniform(0, 360, 3))))
        o.append(tu([(10, -18, 8), (18, -20, 24), (4, -18, 36), (16, -14, 48), (34, -10, 60)], [1.25] * 5, 8, "fil", 70))
        TR = (((0, 0, 0), (0, 0, 0), .98), ((0, 0, 0), (0, -8, 0), 1))
        coul, fond_, kw = (.35, .80, 1.6), (.22, .46, .86), dict(cle=(.95, .98, 1), kc=3.3, g=(.55, .80, 1), kg=7, d=(.80, .70, 1), expo=1.2)

        def av(T):
            for s, p in ((3, (-.95, .75)), (8, (.98, .30)), (12, (-.80, -.70))):
                foudre(T, (0, .02), p, (.55, 1.0, 1.8), .030, s, 4, .16, 1.0)

        def ap(T):
            foudre(T, (-.30, .30), (.34, -.25), (.8, 1.3, 2.0), .014, 21, 2, .20, .9)
            foudre(T, (.34, .28), (.80, .84), (.8, 1.3, 2.0), .014, 25, 2, .16, .9)
    else:                                                   # la derniere : bobine d'or, aiguille, l'aube
        dore("or_", (.78, .44, .120), .20)
        gemme("fil", (.50, .055, .060), (1.0, .36, .13), (1, .86, .48), 1.35, .10, .10, .5)
        o = []
        for s in (-1, 1):
            o.append(lathe([(.01, s * 26), (12, s * 26), (21, s * 27.5), (23.5, s * 30), (21, s * 32.5), (12, s * 34), (8, s * 37), (.01, s * 37.6)][::s], 90, M["or_"]))
            for i in range(16):
                a = i * PI / 8
                o.append(pique((math.cos(a) * 22, math.sin(a) * 22, s * 30), (math.cos(a), math.sin(a), 0), 8 if i % 2 else 5, 1.9, "or_"))
        o.append(H.limb([(0, 0, -30), (0, 0, 30)], [6, 6], "or_", 14, 10, 0))
        o += bobinage(lambda z: 8 + 7 * math.cos(z / 27 * 1.3), -25, 25, 1.4, "fil", 3, 4)
        e = [tu([(0, 0, -52), (0, 0, 0), (0, 0, 34), (0, 0, 41)], [.1, 1.9, 2.3, 2.2], 12, "or_", 60), rond(3.6, 1.35, "or_", (0, 0, 46), (90, 0, 0), ecr=1.7)]
        for q in e[1:]:
            V = getV(q)
            setV(q, V)
        o += tr(e, ((0, 0, 0), (0, 70, 0), 1.0), ((4, -25, -2), (0, 0, 0), 1))
        o.append(tu([(12, -13, 6), (22, -22, 18), (36, -26, 22), (49, -25, 14), (56, -24, 24), (40, -22, 38), (52, -18, 56)], [1.4] * 7, 8, "fil", 110))
        TR = (((-3, 0, 0), (0, 0, 0), .93), ((0, 0, 0), (0, 14, 0), 1))
        coul, fond_, kw = (1.5, .68, .36), (.66, .22, .44), dict(cle=(1, .96, .88), kc=2.3, g=(1, .62, .45), kg=7, d=(.85, .65, 1), expo=1.15)

        def av(T):
            rayons(T, (-.05, 0), (1.8, .75, .50), .75, 5, 5, 1.25)
            halo(T, (-.05, 0), .75, (1.2, .42, .36), .5, 1.7)

        def ap(T):
            etoile(T, (-.05, .04), .26, (2.6, 1.8, 1.0), .35, 0)
            poussiere(T, 26, (2.4, 1.5, .8), 5)
    tr(o, *TR)
    vue(52, 32, 5)
    c = pt((0, -14, 0), *TR)

    def av2(T):
        halo(T, c, .70, tuple(np.asarray(coul) * .6), .6, 1.6)
        if av:
            av(T)

    def ap2(T):
        halo(T, c, .42, coul, .28, 1.6)
        if ap:
            ap(T)
        etoile(T, c + (-.12, .16), .09, tuple(np.asarray(coul) * .8 + 1.2), .8, 12)
    P_(n, o, fond_, 321 + len(n), k=1.4, av=av2, ap=ap2, **{**dict(kd=7), **kw})


@cle("lanterne")
def lanterne():
    """Lanterne de ceinture : cage de laiton cabossee, flamme, sangle de cuir."""
    base()
    laiton("laiton", (.420, .235, .070), .34)
    ferre("noirci", (.060, .058, .068), .40, ao=6, clair=(.60, .54, .50))
    verre("vitre", (1, .90, .70), 1.1)
    mk("cire", (.82, .66, .42), .5, emis=.4)
    lumi("flamme", (1.0, .55, .12), 7.0)
    cuir_("lien", (.200, .080, .030), .5)
    o = []
    o.append(displace_(lathe([(.01, -40), (22, -40), (24, -38), (24, -34), (21, -31), (19, -30), (.01, -30)], 60, M["laiton"]), .4, 6, 3))
    o.append(displace_(lathe([(.01, 34), (4, 33), (6, 30), (8, 24), (15, 18), (23, 12), (24.5, 9), (23, 7), (.01, 7)], 60, M["laiton"]), .5, 6, 5))
    for i in range(8):                                      # ouies du chapeau
        a = i * PI / 4
        o.append(boule((math.cos(a) * 14.4, math.sin(a) * 14.4, 19.4), 1.9, "noirci", 3))
    o.append(lathe([(16.5, -30), (18.5, -22), (18.5, -2), (16.5, 7)], 50, M["vitre"], cap=False))
    for i in range(6):
        a = i * PI / 3 + PI / 6 + .1
        c, s = math.cos(a), math.sin(a)
        o.append(tu([(c * 21, s * 21, -32), (c * 22, s * 22, -12), (c * 21, s * 21, 9)], [1.7, 1.5, 1.7], 8, "noirci", 20))
    for z in (-21, -3):
        o.append(rond(21.6, 1.0, "noirci", (0, 0, z), (0, 0, 0)))
    o += [lathe([(.01, -30), (6.5, -30), (6.8, -20), (5.5, -18.5), (.01, -19)], 30, M["cire"])]
    v = Vol((-7, -7, -20), (7, 7, 8), .35)
    v.add(ell((0, 0, -12), (4.6, 4.6, 6.0)))
    v.add(limb([(0, 0, -10), (.6, 0, -3), (-.4, 0, 6)], [4.0, 2.4, .2], 14), 3)
    o.append(v.mesh(v.D, M["flamme"], 5000))
    o.append(rond(7.0, 1.7, "laiton", (0, 0, 40), (90, 0, 0)))
    P = [(-9, 6, 62), (-4, 2, 50), (0, 0, 45.5), (5, 3, 52), (10, 8, 62)]
    o.append(ruban(P, np.full(5, 5.0), "lien", None, .06, .02, 40, 7, 2.2, 2, ax=(0, 1, 0)))
    o.append(ruban([(-28, 9, 57), (0, 7, 53), (28, 9, 57)], np.full(5, 7.0), "lien", None, .06, .02, 40, 9, 3.0, 2, ax=(0, .2, 1)))
    TR = (((0, 0, -2), (0, 0, 0), 1.0), ((0, 0, 0), (0, -9, 0), 1))
    tr(o, *TR)
    vue(52, 32, 5)
    point((0, 0, -8), (1, .55, .18), 60, 5)
    point((0, -40, -10), (1, .60, .25), 8, 8)
    c = pt((0, 0, -8), *TR)

    def av(T):
        halo(T, c, .62, (1.1, .46, .08), .55, 1.7)

    def ap(T):
        halo(T, c, .40, (1.7, .80, .20), .42, 1.6)
        halo(T, c, .16, (3.0, 2.4, 1.4), .9, 1.3)
        etincelles(T, 12, c, .9, FEU, 4, 90, .8, .005, .025, 1.8)
    P_("lanterne", o, (.20, .34, .62), 341, cle=(.92, .96, 1), kc=2.8, g=(1, .60, .3), kg=6, d=(.55, .75, 1), kd=7, k=1.0, expo=1.35, spp=80, vrai=True, av=av, ap=ap)


@cle("selle")
def selle():
    """Selle de cuir : siege creux, pommeau, quartiers, etrier de fer, tapis a rayures."""
    base()
    cuir_("siege", (.260, .095, .034), .40, vernis=.4)
    cuir_("quart", (.150, .056, .024), .45, vernis=.35)
    laiton("laiton")
    metaux()
    nacre("nacre", 1.0, .85)
    matiere("fil", (.72, .56, .34), .7, ao=2)
    v = Vol((-42, -26, -8), (42, 26, 38), .6)
    x, y, z = v.X, v.Y, v.Z                                  # x : de la croupe (-) au pommeau (+)
    prof = 9 + .012 * (x + 4) ** 2 * (1 + .25 * (x < 0)) + 8.5 * np.exp(-((x - 32) / 7) ** 2)
    larg = 20.0 - .22 * np.abs(x + 12) * (x > -12) - .010 * (np.maximum(-x - 22, 0)) ** 2 * 6
    d = np.abs(y) / larg
    haut = prof + 3 - 9.5 * d ** 2.2
    D = np.maximum(np.maximum(z - haut, haut - 6.5 - z), (d - 1) * 14)
    D = np.maximum(D, np.abs(x + 1) - 37)
    g = v.new()
    g.D = smax(D, D, 1.0).astype(np.float32)
    g.add(limb([(31, 0, 22), (35, 0, 30), (37, 0, 34)], [5.0, 3.6, 4.6], 12), 3)
    s = v.mesh((g.D + .35 * grandit(v, 6, 1, 4)).astype(np.float32), M["siege"], 70000)
    o = [s]
    for sg in (-1, 1):                                      # quartiers et etriers
        P = lisse2([(-16, 10), (18, 12), (24, 0), (20, -22), (8, -32), (-10, -30), (-20, -14)], 70, True)
        k = relief(P, 1.7, "quart", 1.0, .6, True, 9000, .9)
        q = getV(k)
        q = np.stack([q[:, 0], q[:, 1] - .010 * (q[:, 2] - 10) ** 2 * .35 - .0, q[:, 2]], 1)
        setV(k, q)
        L = [k]
        c = P * .88 + (P.mean(0) * .12)
        L += LA.couture(np.stack([c[:, 0], 0 * c[:, 0] - 2.0 - .0035 * (c[:, 1] - 10) ** 2, c[:, 1]], 1), .7, "fil", .45, 2, .5, 0)
        L.append(ruban([(2, -3.4, 8), (2, -5.5, -14), (2, -7, -38)], np.full(4, 3.0), "siege", None, .05, .02, 30, 7, 1.6, 2))
        e = [(-9, -7, -58), (-9.6, -7, -50), (-5, -7, -41), (2, -7, -38), (9, -7, -41), (13.6, -7, -50), (13, -7, -58)]
        L += [tu(e, 1.7, 9, "fer_f", 50), place(block(25, 9, 3, 5, M["fer_f"], 8, .4), (2, -7, -61)), rond(4.0, 1.0, "laiton", (2, -6, -14), (90, 0, 0))]
        tr(L, ((0, 0, 0), (0, 0, 0), .86), ((-2, -19, 6), (0, 0, 0), 1))
        if sg > 0:
            for q in L:
                V = getV(q)
                setV(q, V * (1, -1, 1))
                q.data.flip_normals()
        o += L
    C = [(-30, -36), (-26, -14), (-20, 2), (-10, 8), (0, 9.5), (10, 8), (20, 2), (26, -14), (30, -36)]       # tapis de selle

    def coul(t, s):
        c = np.zeros(t.shape + (3,)) + (.045, .105, .190)
        b = np.abs((s * 5.5) % 2 - 1)
        c = np.where((b < .22)[..., None], (.62, .42, .20), c)
        c = np.where((np.abs(b - .45) < .10)[..., None], (.42, .045, .035), c)
        return c
    t = drap(C, 78, lambda t, s: (0 * t, .9 * np.sin(s * 9 + 3 * t) * np.abs(t - .5) * 2), coul, n=200, m=230)
    o.append(t)
    g = rg(3)
    f = []
    for i in range(110):                                    # franges
        x0 = -38 + 76 * i / 109
        f.append(([(x0, -36 if 1 else 36, 0), (x0 + g.normal() * .6, -37.5, -3.5), (x0 + g.normal() * 1.4, -37, -8)], .5, (.50, .36, .20), (.74, .58, .36)))
    fr = brins(f, n=8)
    V = getV(fr)
    setV(fr, V * (1, 1, 1) + (0, 6, -36))
    o.append(fr)
    tr(o, ((0, 0, 10), (0, 0, 0), .98), ((0, 0, 0), (0, 0, -30), 1.0))
    vue(52, 32, 22)
    P_("selle", o, (.34, .52, .32), 343, cle=(1, .95, .86), kc=4.2, g=(1, .74, .42), d=(.6, .82, 1), kd=8, k=1.6, expo=1.5, av=au_sol(-.72, .8))


@cle("carte")
def carte_t():
    """Fil d'Ariane : une pelote rouge et or dont le brin suit un labyrinthe trace sur parchemin."""
    base()
    nacre("nacre", 1.0, .8)
    gemme("fil", (.26, .004, .010), (.95, .06, .04), (1, .72, .36), 1.35, .10, .10, .4)
    N_ = 11                                                  # labyrinthe par creusement
    g = rg(12)
    G = np.ones((2 * N_ + 1, 2 * N_ + 1), bool)
    pile, vu, par = [(0, 0)], {(0, 0)}, {}
    G[1, 1] = False
    while pile:
        x, y = pile[-1]
        v_ = [(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + a < N_ and 0 <= y + b < N_ and (x + a, y + b) not in vu]
        if not v_:
            pile.pop()
            continue
        q = v_[int(g.integers(len(v_)))]
        G[x + q[0] + 1, y + q[1] + 1] = False
        G[2 * q[0] + 1, 2 * q[1] + 1] = False
        par[q] = (x, y)
        vu.add(q)
        pile.append(q)
    ch = [(N_ - 1, N_ // 2)]
    while ch[-1] in par and ch[-1] != (0, 0):
        ch.append(par[ch[-1]])
    W, H_ = 76.0, 66.0

    def coul(t, s):
        n = 2 * N_ + 1
        i, j = (np.clip((s * .5 / .86 + .5), 0, .9999) * n), (np.clip(((.5 - t) / .86 + .5), 0, .9999) * n)
        d = np.abs(s) < .86
        e = np.abs(t - .5) < .43
        m = G[i.astype(int), j.astype(int)] & d & e
        b = bruit(s * 3, t * 3, 4, 5)
        c = melange((.40, .235, .095), (.68, .47, .24), .55 + 1.1 * b)
        c = melange(c, (.16, .070, .025), .8 * sstep(.86, 1.0, np.maximum(np.abs(s), np.abs(t - .5) * 2) + .12 * b))
        return melange(c, (.065, .026, .012), m * .9)
    p = drap([(-H_ / 2, 3), (-H_ / 4, -.8), (0, -1), (H_ / 4, 0), (H_ / 2, 5)], W, lambda t, s: (0 * t, 1.4 * np.sin(s * 3 + 1) + 5.0 * np.abs(s) ** 6 + .8 * np.sin(t * 7)), coul, n=330, m=360)
    V = getV(p)
    y = np.linspace(-H_ / 2, H_ / 2, 40)
    o = [p]

    def sur_(x, y):                                          # hauteur du parchemin
        i = np.argmin((V[:, 0] - x) ** 2 + (V[:, 1] - y) ** 2 - V[:, 2] * .02)
        return V[i, 2]
    n = 2 * N_ + 1
    Q = [((2 * a + 1.5) / n - .5, (2 * b + 1.5) / n - .5) for a, b in ch]
    Q = [(x * W * .86, y * H_ * .86) for x, y in Q]
    P = [(x, y, sur_(x, y) + 1.6) for x, y in Q]
    k = []
    for a, b in zip(P, P[1:]):
        k += list(np.linspace(a, b, 5)[:-1])
    k.append(P[-1])
    o.append(tu(k, np.full(len(k), .95), 7, "fil"))
    TR = (((0, 0, 0), (0, 0, 8), 1.0), ((0, 0, 0), (52, 0, 0), 1), ((-3, 6, -1), (0, -9, 0), 1.12))
    tr(o, *TR)
    fin = place_pts(np.array([P[0]], float), *TR)[0]
    c = np.array((27, -24, -24.0))
    b = [boule((0, 0, 0), 14.5, "fil", 4)]
    for i in range(60):
        b.append(place(rond(15.4 + g.uniform(0, 1.3), .95, "fil", (0, 0, 0), (0, 0, 0), 0, 360, 50, 6), (0, 0, 0), tuple(g.uniform(0, 360, 3))))
    o += pose(b, tuple(c))
    o.append(tu([fin, fin + (6, -4, -1), c + (12, -8, 12), c + (14, -8, 4)], [.95] * 4, 7, "fil", 30))
    vue(52, 32)

    def ap(T):
        q = proj(c[None])[0]
        halo(T, q, .42, (1.3, .28, .10), .35, 1.6)
        e = pt(P[-1], *TR)
        halo(T, e, .16, (2.0, 1.1, .35), .7, 1.4)
        etoile(T, e, .12, (2.8, 2.1, 1.1), .9, 10)
    P_("carte", o, (.20, .36, .56), 345, cle=(1, .95, .86), kc=3.4, g=(1, .62, .4), d=(.6, .82, 1), kd=7, k=1.5, expo=1.25, ap=ap)


# ------------------------------------------------------------------ armures
def rang_a(n):
    """Matieres d'armure : celles du rang, plus doublure d et bordure t."""
    if n == "cuir":
        metaux()
        cuir_("cuir_m", (.300, .118, .042), .45, vernis=.2)
        cuir_("cuir_s", (.115, .046, .022), .5)
        laiton("laiton")
        matiere("filc", (.74, .58, .36), .7, ao=2)
        mk("poil", (.400, .290, .190), .8, lo=.4, hi=1.9, ao=4)
        return dict(m="cuir_m", f="cuir_s", t="cuir_s", d="cuir_s", v="laiton", l="cuir_s")
    R = rang(n)
    cuir_("doubl", {"cuivre": (.105, .040, .022), "fer": (.050, .032, .026), "lune": (.022, .042, .130), "etoile": (.200, .050, .185)}[n], .5)
    R.update(d="doubl", t={"cuivre": "cuivre_f", "fer": "fer_n", "lune": "lune_f", "etoile": "or"}[n])
    return R


def etoile8(R, h, mat, faces=3000):
    """Etoile a huit branches, quatre longues et quatre courtes, dans le plan (x, z)."""
    q = [R * (.30 + (.70 - .30 * (i // 2 % 2)) * (i % 2)) for i in range(16)]
    return relief([(q[i] * math.sin(i * PI / 8), q[i] * math.cos(i * PI / 8)) for i in range(16)], h, mat, .8, .3, False, faces, .5)


@cle("tete_cuir", "tete_cuivre", "tete_fer", "tete_lune", "tete_etoile")
def tetes(nom):
    n = nom.split("_")[1]
    base()
    R = rang_a(n)
    z0, h, p = {"cuir": (6, 24, 2.0), "cuivre": (4, 34, 1.45), "fer": (10, 19, 3.2), "lune": (6, 27, 1.8), "etoile": (6, 25, 2.0)}[n]
    v = Vol((-31, -36, -38), (31, 33, 44), .6)
    an = np.arctan2(v.X, -v.Y)
    aa = np.abs(an)
    zz = np.maximum(v.Z - z0, 0) / h
    ev = 1 + .10 * np.clip(-v.Z / 30, 0, 1) ** 2
    r = np.sqrt((v.X / 21) ** 2 + (v.Y / 25) ** 2) / ev
    C = (((np.maximum(r, 1e-3) ** p + zz ** p) ** (1 / p) - 1) * 21).astype(np.float32)
    C = (C + bruit_v(v, 8, .5 if n in ("lune", "etoile") else 1.0, 3)).astype(np.float32)

    def S(a, z, off=0.0):
        """Point de la surface a l'angle a (0 devant) et a la hauteur z."""
        k = (1 - min(max(z - z0, 0) / h, .999) ** p) ** (1 / p) * (1 + .10 * min(max(-z / 30, 0), 1) ** 2)
        q = np.array((21 * math.sin(a) * k, -25 * math.cos(a) * k, z))
        m = np.array((math.sin(a) * k, -math.cos(a) * k, max(z - z0, 0) / h))
        return q + m / np.linalg.norm(m) * off
    o = []
    e = (0, -26, 14)
    if n == "cuir":                                         # calotte cousue, oreillettes, bord de fourrure
        bas = np.interp(aa, [0, .80, 1.00, 1.45, 1.95, PI], [7, 7, -20, -29, -13, -14])
        reg = (bas - v.Z) * .75
        o += [plaque(v, C, -1.3, 1.0, reg, "cuir_m", 26000), plaque(v, C, -3.0, -1.3, reg + .8, "cuir_s", 9000), filet(v, C, .2, reg - .4, 1.5, "cuir_s", 6000)]
        for a0 in (0, .95, -.95, 2.0, -2.0):
            P = np.array([S(a0, z, 1.1) for z in np.linspace(19 if abs(a0) < .5 else 13 if abs(a0) < 1.5 else 0, 28.6, 26)])
            o.append(tu(P, [.55] * 26, 6, "cuir_s"))
            o += LA.couture(P, 1.6, "filc", .42, 2, .6, 0, (math.sin(a0), -math.cos(a0), .4))
        b = plaque(v, C, .2, 3.0, np.maximum(np.abs(v.Z - 11.5 - 1.5 * np.cos(an)) - 4.4, aa - 1.9), "cuir_s", 9000)
        o += [b, hairs(b, 3600, 6.5, .34, "poil", 3, (0, 0, .30), .85)]
        o += [vers(lathe([(3.0, 0), (2.6, 1.6), (.01, 2.2)], 16, M["laiton"]), tuple(S(0, 29, 1.2)), (0, 0, 1))]
        for s in (-1, 1):                                   # jugulaires et boucles
            P = [S(s * 1.42, -20, 2), S(s * 1.36, -28, 2), S(s * 1.1, -36, 1) + (0, 0, -2), S(s * .7, -38, -1) + (0, -2, -9)]
            o.append(ruban(P, np.full(4, 2.6), "cuir_s", None, .05, .02, 30, 7, 1.4, 2, ax=(0, 1, 0)))
            o.append(boulon(tuple(S(s * 1.42, -21, 2.6)), 2.0, "laiton", (s, -.2, 0)))
            q = np.array([S(s * (1.45 + .34 * math.cos(t)), -14 + 9.5 * math.sin(t), 1.2) for t in np.linspace(0, 2 * PI, 40)])
            o += LA.couture(q, 1.0, "filc", .40, 2, .5, 0, (s, -.1, 0))
        e = (0, -26, 20)
    elif n == "cuivre":                                     # casque conique, nasal, joues, crete en pointe
        bas = np.interp(aa, [0, .78, .90, 1.7, PI], [5, 5, 3, 1, -4])
        reg = (bas - v.Z) * .8
        o += [plaque(v, C, -1.3, .9, reg, "cuivre", 24000), plaque(v, C, -2.6, -1.3, reg + .6, "doubl", 7000)]
        q = np.minimum(np.abs(v.X), np.abs(v.Y))            # bandes croisees, bourrelet du bord
        o.append(plaque(v, C, .4, 2.3, np.maximum(q - 2.5, 12 - v.Z), "cuivre_f", 9000))
        o.append(plaque(v, C, .4, 2.6, np.maximum(np.abs(v.Z - bas - 4.2) - 3.6, -9 + 0 * v.Z), "cuivre_f", 14000))
        for i in range(18):
            a = -PI + (i + .5) * 2 * PI / 18
            o.append(boule(tuple(S(a, float(np.interp(abs(a), [0, .78, .90, 1.7, PI], [5, 5, 3, 1, -4])) + 4.2, 2.6)), 1.25, "cuivre", 3))
        o.append(plaque(v, C - .8 * np.clip(3 - np.abs(v.X), 0, 3), -.4, 2.0, np.maximum(np.maximum(np.abs(v.X) - np.interp(v.Z, [-17, -9, 6], [4.4, 3.2, 2.6]), np.abs(v.Z + 5) - 13), v.Y), "cuivre_f", 4000))
        ref = np.maximum(np.maximum(np.maximum((aa - 1.62) * 21, (np.interp(v.Z, [-31, -20, -8, 3], [1.18, .80, .92, .80]) - aa) * 21), v.Z - 1.5), -31 - v.Z)
        o += [plaque(v, C, -.8, 1.1, ref, "cuivre", 11000), filet(v, C, 1.1, ref + .9, .85, "cuivre_f", 5000)]
        nq = np.maximum(np.maximum((1.9 - aa) * 21, -21 - v.Z), v.Z + 1)
        o.append(plaque(v, C - .8 * np.abs(np.sin(v.Z * .7)), -.6, .8, nq, "doubl", 8000))
        o.append(place(lathe([(4.6, 0), (5.0, 1.5), (3.0, 3.4), (2.0, 5), (3.2, 7.4), (3.0, 9.5), (1.4, 13), (.01, 20)], 30, M["cuivre_f"]), (0, 0, 35)))
        for s in (-1, 1):
            o.append(boulon(tuple(S(s * 1.2, -3, 1.4)), 1.7, "cuivre_f", (s, -.4, 0)))
        e = S(-.5, 20, 2)
    elif n == "fer":                                        # grand heaume : fente, croix de renfort, trous d'air
        fente = np.maximum(np.abs(v.Z - 1.5) - 1.7, (aa - 1.02) * 21)
        trous = np.full(v.n, 9., np.float32)
        for i in range(3):
            for j_ in range(4):
                a0, z = .36 + i * .20 + .10 * (j_ % 2), -9 - j_ * 4.4
                trous = np.minimum(trous, np.sqrt(((aa - a0) * 21) ** 2 + (v.Z - z) ** 2) - 1.05)
        bas = -29 - 5 * np.exp(-(an / .5) ** 2)
        reg = np.maximum(bas - v.Z, np.maximum(-fente, -trous))
        G = C - .9 * np.clip(6 - np.abs(v.X), 0, 6) * .32 * (v.Y < 0)
        o += [plaque(v, G, -1.4, .9, reg, "fer", 42000), plaque(v, C, -6, -4.5, -28 - v.Z, "doubl", 5000)]
        bar = np.minimum(np.maximum(np.abs(v.X) - 2.7, v.Y), np.maximum(np.minimum(np.abs(v.Z - 6.2), np.abs(v.Z + 3.2)) - 1.5, (aa - 1.35) * 21))
        o.append(plaque(v, G, .5, 2.4, np.maximum(np.maximum(bar, bas + .5 - v.Z), np.maximum(-fente, v.Z - 17)), "fer_n", 16000))
        o.append(plaque(v, C, .4, 2.3, np.abs(v.Z - 17.4) - 2.2, "fer_n", 10000))
        o.append(plaque(v, C, .4, 2.0, np.abs(v.Z - bas - 2.0) - 1.9, "fer_n", 9000))
        for i in range(14):
            a = i * 2 * PI / 14
            o.append(boulon(tuple(S(a, 17.4, 2.2)), 1.15, "fer_f", (math.sin(a), -math.cos(a), .1)))
        for z in (12, -8, -15, -22, -29):
            o.append(boulon(tuple(S(0, z, 4.2)), 1.25, "fer_f", (0, -1, 0)))
        for s in (-1, 1):
            for z in (6.2, -3.2):
                o.append(boulon(tuple(S(s * 1.24, z, 2.2)), 1.2, "fer_f", (s, -.3, 0)))
        o.append(plaque(v, C, .6, 5.2, np.maximum(np.abs(v.X) - 1.4, 12 - v.Z), "fer", 7000))         # cimier
        e = S(-.6, 12, 2)
    elif n == "lune":                                       # casque lisse, visiere en T, grand croissant au front
        T_ = np.minimum(np.maximum(np.abs(v.Z - 1.0 - .16 * np.abs(v.X)) - 2.5, (aa - .92) * 21), np.maximum(np.abs(v.X) - np.interp(v.Z, [-34, -8, 0], [5.0, 1.7, 1.7]), v.Z - 1))
        T_ = np.maximum(T_, v.Y)
        bas = np.interp(aa, [0, .5, 1.2, 2.2, PI], [-33, -31, -24, -18, -24])
        reg = np.maximum(bas - v.Z, -T_)
        G = C - 1.1 * np.clip(1 - np.abs(v.X) / 5, 0, 1) * (v.Z > 4)
        o += [plaque(v, G, -1.3, .9, reg, "lune", 36000), plaque(v, C, -6, -4.6, -24 - v.Z, "doubl", 4000)]
        o += [filet(v, C, .9, T_ - 1.0, .95, "lune_f", 9000, np.maximum(v.Y, bas - v.Z)), filet(v, C, .8, bas - v.Z + .8, 1.1, "lune_f", 7000)]
        o.append(plaque(v, C, -4.4, -3.6, np.maximum(T_ - 3, np.abs(v.Z - 1.5) - 4), "lueur_l", 3000))
        for s in (-1, 1):                                   # nervures qui filent vers l'arriere
            for i in range(3):
                P = [S(s * a, z + i * 6, 1.0) for a, z in ((.55 + .16 * i, 9), (1.1, 11), (1.8, 7), (2.5, 0))]
                o.append(tu(P, [.2, 1.0, .9, .2], 8, "lune_f", 40))
            o.append(vers(lathe([(5.2, 0), (5.0, 1.2), (3.4, 2.4), (.01, 2.8)], 34, M["lune_f"]), tuple(S(s * 1.52, -2, .8)), (s, -.05, 0)))
            o.append(boule(tuple(S(s * 1.52, -2, 3.4)), 2.0, "lueur_l", 3))
        k = croissant((0, 0, 0), 20, 4.6, "lune_f", 1.7)
        o += tr([k], ((0, 0, 0), (-12, 0, 0), 1), ((0, -26.5, 31), (0, 0, 0), 1))
        o += [place(boule((0, 0, 0), 3.2, "lueur_l", 4), (0, -27.5, 15)), rond(4.0, 1.0, "lune_f", (0, -27.0, 15), (90, 0, 0))]
        e = np.array((-14, -28, 42))
    else:                                                   # couronne de rayons, visage d'or, etoile au front
        T_ = np.minimum(np.maximum(np.abs(v.Z - 0 + .10 * np.abs(v.X)) - 2.3, (aa - .85) * 21), np.maximum(np.abs(v.X) - np.interp(v.Z, [-34, -12, -2], [6.5, 1.0, .8]), v.Z))
        T_ = np.maximum(T_, v.Y)
        bas = np.interp(aa, [0, .55, 1.2, PI], [-30, -34, -24, -26])
        reg = np.maximum(bas - v.Z, -T_)
        o += [plaque(v, C, -1.3, .9, reg, "etoile", 30000), plaque(v, C, -6, -4.6, -24 - v.Z, "doubl", 4000)]
        o += [filet(v, C, .9, T_ - 1.0, 1.0, "or", 9000, np.maximum(v.Y, bas - v.Z)), filet(v, C, .8, bas - v.Z + .8, 1.2, "or", 7000)]
        o.append(plaque(v, C, -4.0, -3.2, np.maximum(T_ - 3, np.abs(v.Z + .5) - 4), "lueur_e", 3000))
        o.append(plaque(v, C, .3, 2.9, np.abs(v.Z - 12.5) - 3.0, "or", 12000))                       # bandeau et ses rayons
        for i in range(15):
            a = (i - 7) * .40
            l = 30 if i == 7 else 24 if i % 2 else 16
            q = S(a, 13, 2)
            d = np.array((math.sin(a) * .42, -math.cos(a) * .42, 1.0))
            k = tu([q - d * 2, q + d * l * .30, q + d * l], [2.3, 2.9 if i % 2 else 2.2, .1], 4, "etoile_f" if i % 2 else "or", 24, lisse=False)
            o.append(k)
        o += [tr([etoile8(9.0, 1.8, "lueur_e")], ((0, 0, 0), (0, 0, 0), 1), ((0, -29.6, 12.5), (0, 0, 0), 1))[0], place(bague_plate(6.6, 1.0, 1.2, "or"), (0, -28, 12.5), (90, 0, 0))]
        for s in (-1, 1):
            o.append(vers(lathe([(6, 0), (5.8, 1.2), (3.6, 2.6), (.01, 3.0)], 34, M["or"]), tuple(S(s * 1.5, -3, .8)), (s, -.05, 0)))
            o += [tu([S(s * 1.5, -3, 3), S(s * 1.62, 2, 5), S(s * 1.95, 13, 9) + (s * 3, 0, 0)], [2.4, 2.2, .1], 4, "etoile_f", 20, lisse=False)]
        e = np.array((0, -31, 14))
    dz, s, rz = {"cuir": (4, 1.18, -27), "cuivre": (-7, 1.04, -27), "fer": (3, 1.20, -30), "lune": (-6, 1.03, -24), "etoile": (-5, 1.04, -24)}[n]
    TR = (((0, 0, dz), (0, 0, 0), s), ((0, 0, 0), (0, 0, rz), 1))
    tr(o, *TR)
    vue(52, 32, 6)
    peins_rang(nom, n, o, 361 + len(n) * 3, eclat=pt(tuple(e), *TR))


def epauliere(s, m, t, lames=3, bout=0.0, clous=None):
    """Epauliere a lames ; s = cote, bout = remontee de la lame du haut."""
    w = Vol((s * 40 - 24, -20, 8), (s * 40 + 24, 20, 60), .65)
    E = (w.full(ell((s * 32, 1, 27), (17, 15.5, 16))) + bruit_v(w, 7, .4, 5)).astype(np.float32)
    o = []
    for i in range(lames):
        z1 = 46 - i * 8.5 - (w.X * s - 32) * .30
        Q = (E - 1.0 - (lames - 1 - i) * 1.1 - np.clip((z1 - w.Z) / 10, 0, 1) * 1.6).astype(np.float32)
        h = 11.0 if i < lames - 1 or lames > 2 else 15
        reg = np.maximum(np.maximum(w.Z - z1 - (3 if i == 0 else 0), z1 - h - w.Z), 16 - w.X * s)
        o += [plaque(w, Q, -.8, 1.1, reg, m, 6000, .9), filet(w, Q, 1.2, z1 - h + .2 - w.Z, .85, t, 2500, 16.5 - w.X * s)]
        if clous:
            for y in (-9, 2):
                P = w.onto(Q, [(s * 60, y, 46 - i * 8.5 - h * .55 - 2)], (s, -.25, .2), 1.2)[0]
                o.append(boulon(tuple(P), 1.35, clous, (s, -.3, .3)))
    return o


@cle("corps_cuir", "corps_cuivre", "corps_fer", "corps_lune", "corps_etoile")
def corps(nom):
    n = nom.split("_")[1]
    base()
    R = rang_a(n)
    v = Vol((-46, -27, -52), (46, 25, 50), .66)
    D = (buste(v).D + bruit_v(v, 8, .5 if n in ("lune", "etoile") else .8, 3)).astype(np.float32)
    G, cou, emm = bords_buste(v, -38)
    a = np.abs(v.X)
    an = np.arctan2(v.X, -v.Y)
    o = [plaque(v, D, -2.6, -.8, G + .4, R["d"], 9000)]
    e = (0, -26, 14)

    def sur(x, z, off):
        return v.onto(D, [(x, 0, z)], (0, -1, 0), off)[0]

    def bords(mat, r=1.6):
        for F_ in (cou, emm):
            o.append(v.mesh(smax(bead(D - .8, B(v, F_ - .9), r), B(v, -38 - v.Z), .3).astype(np.float32), M[mat], 9000))

    def ceinture(mat, boucle_, z=-19, h=4.2):
        o.append(plaque(v, D, 1.2, 3.6, np.abs(v.Z - z) - h, mat, 9000))
        for f in (-1, 1):
            o.append(filet(v, D, 3.4, v.Z - z - f * (h - 1.1), .4, R["t"] if n != "cuir" else "filc", 3000))
        P = sur(0, z, 4.2)
        o.append(tu([P + (x * 6.4, 0, k * 5.8) for x, k in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 0))], [1.25] * 6, 6, boucle_, 60, lisse=False))
        o.append(tu([P + (-6, -.8, 0), P + (7, -1.2, 0)], [1.0, .7], 7, boucle_, 6))
    if n == "cuir":                                         # gilet lace, col de fourrure, basques cloutees
        fe = np.interp(v.Z, [-14, 34], [1.4, 6.0])
        o.append(plaque(v, D, -.8, 1.4, np.maximum(np.maximum(G + .6, fe - a), -15 - v.Z), "cuir_m", 30000, .8))
        o.append(filet(v, D, 1.4, fe - a + .5, 1.1, "cuir_s", 6000, np.maximum(G + 1, -15 - v.Z)))
        o.append(plaque(v, D, 1.2, 2.6, np.maximum(np.maximum(G + 1.5, np.abs(a - 19.5 - .10 * v.Z) - 5.4), -15 - v.Z), "cuir_s", 12000, .8))
        for s in (-1, 1):
            for dx in (-4.1, 4.1):
                P = np.array([sur(s * (19.5 + .10 * z + dx), z, 2.7) for z in np.linspace(-13, 31, 34)])
                o += LA.couture(P, .9, "filc", .42, 1, .5, .6)
        Z = np.linspace(-11, 27, 7)                         # lacet croise
        for i, z in enumerate(Z):
            w = float(np.interp(z, [-14, 34], [1.4, 6.0])) + 2.6
            A, B_ = sur(-w, z, 1.9), sur(w, z, 1.9)
            o += [boulon(tuple(A), 1.3, "laiton"), boulon(tuple(B_), 1.3, "laiton")]
            if i < 6:
                w2 = float(np.interp(Z[i + 1], [-14, 34], [1.4, 6.0])) + 2.6
                for s in (-1, 1):
                    A, B_ = sur(-s * w, z, 2.4), sur(s * w2, Z[i + 1], 2.4)
                    o.append(tu([A, (A + B_) / 2 + (0, -1.6 - .8 * (s > 0), 0), B_], [.85] * 3, 7, "filc", 16))
        ba = np.abs((v.X + 47.25) % 13.5 - 6.75) - 6.0      # basques
        o.append(plaque(v, D - .10 * np.clip(-22 - v.Z, 0, 20), .6, 2.8, np.maximum(np.maximum(ba, v.Z + 21), -46 - v.Z), "cuir_m", 14000, .8))
        for x in (-27, -13.5, 0, 13.5, 27):
            for z in (-29, -37):
                P = sur(x * .82, z, 3.2)
                o.append(boulon(tuple(P), 1.6, "laiton", (x * .02, -1, 0)))
        ceinture("cuir_s", "laiton")
        t = np.linspace(-2.6, 2.6, 60)                      # col de fourrure
        c = tu([(math.sin(q) * 17.5, -math.cos(q) * 13 + 2, 37 - 5.5 * math.cos(q) * (1 if abs(q) < 1.6 else .3)) for q in t], np.full(60, 4.2), 12, "cuir_s")
        o += [c, hairs(c, 5200, 8.5, .36, "poil", 3, (0, 0, -.25), .9)]
        for s in (-1, 1):
            o += epauliere(s, "cuir_m", "cuir_s", 2, 0, "laiton")
        e = (0, -26, 10)
    elif n == "cuivre":                                     # brigandine d'ecailles, plastron rond, une seule grande lame d'epaule
        E, _ = LA.ecailles(np.broadcast_to(an / (2 * PI) + .5, v.n), np.broadcast_to(-v.Z + 60, v.n), 22, 6.4)
        zh = 9 + .012 * v.X ** 2
        o.append(plaque(v, (D - 2.0 * E).astype(np.float32), -.9, .9, np.maximum(G + 1, v.Z - zh - 1), "cuivre", 90000, .3))
        o.append(plaque(v, D - 1.0 * np.clip((a - 2) / 9, 0, 1), .8, 3.4, np.maximum(G + 1.4, zh - v.Z), "cuivre", 22000, 1.2))
        o.append(filet(v, D, 3.4, zh - v.Z + .8, 1.2, "cuivre_f", 6000, G + 2))
        bords("cuivre_f", 1.7)
        P = sur(0, 21, 3.0)
        o += [place(lathe([(.01, 5.2), (2.6, 4.8), (3.4, 3.2), (6, 3.0), (7.6, 2.2), (8.4, 0)], 46, M["cuivre_f"]), tuple(P + (0, 1.5, 0)), (90, 0, 0))]
        for i in range(10):
            q = i * PI / 5
            o.append(boule((P[0] + math.cos(q) * 6.0, P[1] - 1.6, P[2] + math.sin(q) * 6.0), 1.0, "cuivre", 3))
        for s in (-1, 1):
            for z in (15.5, 27):
                o.append(boulon(tuple(sur(s * 17, z, 3.6)), 1.5, "cuivre_f"))
        ceinture("doubl", "cuivre_f", -20)
        for s in (-1, 1):
            o += epauliere(s, "cuivre", "cuivre_f", 2, 0, "cuivre_f")
        e = sur(-9, 26, 4)
    elif n == "fer":                                        # plate lourde : pectoraux, quatre lames, gorgerin
        zp = 7.0 - .20 * a
        o.append(plaque(v, D - 1.2 * np.clip((a - 1) / 9, 0, 1) - .9 * np.clip(3 - a, 0, 3), -.5, 2.2, np.maximum(G + 1.6, zp - v.Z), "fer", 26000, 1.2))
        o.append(filet(v, D, 2.6, zp - v.Z + .8, 1.1, "fer_n", 6000, G + 2))
        for i in range(4):
            z1 = 8.0 - i * 10.8 - .18 * a
            Q = (D - .8 - np.clip((z1 - v.Z) / 11, 0, 1) * 2.4).astype(np.float32)
            o += [plaque(v, Q, -.4, 1.4, np.maximum(np.maximum(G + 1.4, v.Z - z1), z1 - 12.2 - v.Z), "fer" if i % 2 else "fer", 9000, .9), filet(v, Q, 1.5, z1 - 12.0 - v.Z, .85, "fer_n", 4000, G + 1.8)]
            for s in (-1, 1):
                P = v.onto(Q, [(s * 15, 0, 8 - i * 10.8 - 2.7 - 6)], (0, -1, 0), 1.5)[0]
                o.append(boulon(tuple(P), 1.5, "fer_f"))
        for s in (-1, 1):                                   # sangles rivees sur la poitrine
            o.append(plaque(v, D - 1.2 * np.clip((a - 1) / 9, 0, 1), 1.8, 3.6, np.maximum(np.maximum(np.abs(v.X * s - 13.5) - 2.6, G + 2), 14 - v.Z), "doubl", 4000))
            for z in (17, 24, 31):
                o.append(boulon(tuple(sur(s * 13.5, z, 5.0)), 1.35, "fer_f"))
            o += epauliere(s, "fer", "fer_n", 3, 0, "fer_f")
        bords("fer_n", 1.9)
        e = sur(-8, 20, 3)
    elif n == "lune":                                       # cuirasse lisse en pointe, croissant de lumiere
        zp = -10 - 16 * np.clip(1 - a / 20, 0, 1)
        o.append(plaque(v, D - 1.3 * np.clip(1 - a / 6, 0, 1), -.5, 2.2, np.maximum(G + 1.4, zp - v.Z), "lune", 30000, 1.0))
        o.append(filet(v, D, 2.5, zp - v.Z + .8, 1.2, "lune_f", 6000, G + 2))
        for i in range(2):
            z1 = -9 - i * 11 - 16 * np.clip(1 - a / 20, 0, 1)
            Q = (D + .4 - np.clip((z1 - v.Z) / 11, 0, 1) * 1.8).astype(np.float32)
            o += [plaque(v, Q, -.4, 1.4, np.maximum(np.maximum(G + 1, v.Z - z1), z1 - 13 - v.Z), "lune", 9000), filet(v, Q, 1.5, z1 - 12.8 - v.Z, .8, "lune_f", 4000, G + 1.6)]
        pl = 1.8 * np.sin(an * 16 + .6 * np.sin(v.Z * .2))   # jupe de drap bleu
        o.append(plaque(v, D - pl - .12 * np.clip(-34 - v.Z, 0, 20), -2.0, .2, np.maximum(v.Z + 30, -49 - v.Z), "doubl", 16000))
        bords("lune_f", 1.6)
        P = sur(0, 14, 3.4)
        k = croissant((0, 0, 0), 10.5, 4.0, "lueur_l", 1.4)
        o += tr([k], ((0, 0, 0), (0, 90 - 125, 0), 1), (tuple(P), (0, 0, 0), 1))
        o += [place(bague_plate(14.8, .9, 1.4, "lune_f"), tuple(P + (0, 1.6, 0)), (90, 0, 0))]
        for s in (-1, 1):
            o += epauliere(s, "lune", "lune_f", 2)
            k = croissant((0, 0, 0), 15, 4.2, "lune_f", 1.8)   # croissants dresses sur l'epaule
            o += tr([k], ((0, 0, 0), (0, s * 28, 0), 1), ((s * 39, -5, 52), (0, 0, 0), 1))
            o.append(boule((s * 38, -13, 38), 2.4, "lueur_l", 3))
        e = P + (-6, -2, 6)
    else:                                                   # blanc et or, etoile rayonnante
        P = sur(0, 13, 3.2)
        q = np.arctan2(v.X, v.Z - 13)
        rr = np.hypot(v.X, v.Z - 13)
        ray = .9 * np.abs(((q * 8 / PI) % 1) - .5) * 2 * sstep(9, 16, rr)
        o.append(plaque(v, (D - ray).astype(np.float32), -.5, 1.9, np.maximum(G + 1.4, -19 - v.Z), "etoile", 46000, .9))
        for i in range(2):
            z1 = -16.5 - i * 9.4 - .10 * a
            Q = (D - .4 - np.clip((z1 - v.Z) / 11, 0, 1) * 2.4).astype(np.float32)
            o += [plaque(v, Q, -.4, 1.4, np.maximum(np.maximum(G + 1, v.Z - z1), z1 - 10.4 - v.Z), "etoile", 9000), filet(v, Q, 1.5, z1 - 9.8 - v.Z, 1.0, "or", 4000, G + 1.6)]
        ba = np.abs((v.X + 48) % 12 - 6) - 5.2
        o.append(plaque(v, D - .10 * np.clip(-34 - v.Z, 0, 20), .2, 2.2, np.maximum(np.maximum(ba, v.Z + 35), -50 + .35 * a - v.Z), "doubl", 9000))
        bords("or", 1.8)
        o += [tr([etoile8(17.5, 2.4, "or")], ((0, 0, 0), (0, 0, 0), 1), (tuple(P + (0, 1.0, 0)), (0, 0, 0), 1))[0], tr([etoile8(12.5, 2.6, "lueur_e")], ((0, 0, 0), (0, 0, 0), 1), (tuple(P + (0, -1.4, 0)), (0, 0, 0), 1))[0]]
        for s in (-1, 1):
            o += epauliere(s, "etoile", "or", 3)
            for d, l, w in (((.25, 0, 1), 27, 3.6), ((.8, 0, .75), 24, 3.4), ((1.1, 0, .22), 19, 3.0)):
                c = np.array((s * 36, -2, 36)) + np.array((s * d[0], 0, d[2])) * 8
                u = np.array((s * d[0], -.1, d[2]))
                o.append(tu([c, c + u * l * .4, c + u * l], [w * .8, w, .1], 4, "etoile_f", 20, lisse=False))
        e = P
    TR = (((0, 0, {"cuir": 3, "lune": -2, "etoile": -1}.get(n, 1)), (0, 0, 0), {"lune": .86, "etoile": .84}.get(n, .92)), ((0, 0, 0), (3, 0, -19), 1), ((0, 0, 0), (0, -3, 0), 1))
    tr(o, *TR)
    vue(54, 32, 3)
    peins_rang(nom, n, o, 371 + len(n) * 3, eclat=pt(tuple(e), *TR))


@cle("bottes_cuir", "bottes_cuivre", "bottes_fer", "bottes_lune", "bottes_etoile")
def bottes(nom):
    n = nom.split("_")[1]
    base()
    R = rang_a(n)
    cuir_("semel", (.050, .026, .016), .6)
    bout = [(0, -8, 7.8), (0, -19, 6.4), (0, -30, 5.2)]
    rb = [7.6, 8.2, 7.8, 4.8]
    if n == "lune":
        bout, rb = [(0, -8, 7.6), (0, -20, 5.8), (0, -32, 4.4), (0, -43, 9.0)], [7.4, 7.6, 6.2, 3.6, .5]
    elif n == "etoile":
        bout, rb = [(0, -8, 7.8), (0, -20, 6.2), (0, -32, 4.2), (0, -40, 3.4)], [7.4, 7.9, 6.8, 4.0, .8]

    def une(m, seed):
        v, g = chausse(38, [11.4, 9.8, 8.2, 7.8], bout, rb, -48, pas=.58, lx=21)
        x, y, z = v.X * m, v.Y, v.Z
        an = np.arctan2(x, -(y - 3.6))
        pli = 1.0 * np.abs(np.sin(z * .42 + 1.3 * np.sin(an + seed))) * np.exp(-((z - 17) / 8) ** 2) + .5 * np.abs(np.sin((y + z) * .55)) * np.exp(-((y + 11) / 6) ** 2)
        D = (g.D + (pli if n in ("cuir", "cuivre") else 0) + bruit_v(v, 6, .5, seed)).astype(np.float32)
        peau_ = {"cuir": "cuir_m"}.get(n, R["d"])
        ht = 39 if n != "cuir" else 35
        o = [v.mesh(smax((D + .3).astype(np.float32), B(v, np.maximum(1.4 - z, z - ht)), .5).astype(np.float32), M[peau_], 14000)]
        o += semelle(v, g.D, "semel" if n not in ("lune", "etoile") else R["t"], 2.8, 5.4, 1.7)

        def pt_(a, k, off=1.0, S_=None):
            d = (math.sin(a) * m, -math.cos(a), 0)
            return v.onto(D if S_ is None else S_, [(0, 3.6, k)], d, off)[0]
        if n == "cuir":                                     # souples, lacees, revers de fourrure
            q = plaque(v, D, .2, 3.2, np.maximum(z - 37.5, 31.5 - z), "cuir_s", 7000)
            o += [q, hairs(q, 2600, 4.6, .32, "poil", seed, (0, 0, -.7), .55)]
            o.append(plaque(v, D, .0, 1.5, np.maximum(np.maximum(y + 18 - (z - 8) * .3, 2.4 - z), z - 17), "cuir_s", 4000))
            o.append(plaque(v, D, .0, 1.4, np.maximum(np.maximum(-y + 4.5, 2.4 - z), z - 15 - .3 * y), "cuir_s", 4000))
            o.append(plaque(v, D, .2, 1.8, np.maximum(np.abs(z - 13.5 - .35 * (y + 2)) - 2.0, y - 18), "cuir_s", 5000))
            P = pt_(1.0, 14.5, 2.4)
            o.append(tr([rond(2.7, .8, "laiton", (0, 0, 0), (90, 0, 0), ecr=1.2)], ((0, 0, 0), (0, 0, 57 * m), 1), (tuple(P), (0, 0, 0), 1))[0])
            L = [[pt_(s * .42, k, 1.0) for k in (17, 20, 23, 26)] for s in (-1, 1)]
            for i in range(4):
                o += [boulon(tuple(L[0][i]), .9, "laiton"), boulon(tuple(L[1][i]), .9, "laiton")]
                if i < 3:
                    for a_, b_ in ((L[0][i], L[1][i + 1]), (L[1][i], L[0][i + 1])):
                        o.append(tu([a_ + (0, -.6, 0), (a_ + b_) / 2 + (0, -2.0, 0), b_ + (0, -.6, 0)], [.7] * 3, 7, "filc", 12))
            P = np.array([pt_(a, 9 + 0 * a, .9) for a in np.linspace(1.2, 2.6, 20)])
            o += LA.couture(P, .8, "filc", .36, 1, .4, .5, (m, 0, 0))
        elif n == "cuivre":                                 # cuir brun, coque, plaque de tibia et talon de cuivre
            q = y + 13 - (z - 8) * .5 + .02 * x ** 2
            o += [plaque(v, D, -.2, 1.7, np.maximum(q, 2.6 - z), "cuivre", 9000), filet(v, D, 1.6, q + .8, 1.0, "cuivre_f", 3000, 3 - z)]
            zt = 40 + 3 * np.exp(-(an / .6) ** 2)
            Q = (D - np.clip(z - 28, 0, 20) * .14 - 1.6 * np.clip(1 - np.abs(an) / .35, 0, 1)).astype(np.float32)
            s_ = np.maximum(np.maximum((np.abs(an) - 1.25) * 9.5, z - zt), 17 + 3 * np.abs(an) - z)
            o += [plaque(v, Q, -.2, 1.8, s_, "cuivre", 12000), filet(v, Q, 1.7, s_ + 1.0, .95, "cuivre_f", 6000)]
            for a0, k in ((.95, 22), (-.95, 22), (1.0, 36), (-1.0, 36), (0, 23)):
                o.append(boulon(tuple(pt_(a0, k, 2.1, Q)), 1.4, "cuivre_f", (math.sin(a0) * m, -math.cos(a0), 0)))
            for k in (25, 33):                              # sangles qui passent derriere
                o.append(plaque(v, D, .2, 1.8, np.maximum(np.abs(z - k) - 1.7, (1.25 - np.abs(an)) * 9.5), "semel", 3500))
            o.append(plaque(v, D, .0, 1.6, np.maximum(np.maximum(5 - y, 2.6 - z), z - 13), "cuivre", 4000))
        elif n == "fer":                                    # soleret a lames, greve boulonnee, genouillere
            for i in range(5):
                y1 = 1.0 - i * 7.0
                q = y - y1 - (z - 8) * .40 + .030 * x ** 2
                Q = (D - .5 - .32 * np.clip(-q, 0, 9)).astype(np.float32)
                o.append(v.mesh(plate(Q, -.6, .9, B(v, np.maximum(np.maximum(q, -q - (9.8 if i < 4 else 30)), 2.4 - z)), .5).astype(np.float32), M["fer" if i < 4 else "fer"], 7000))
                if i < 4:
                    o.append(filet(v, Q, .9, -q - 9.0, .75, "fer_n", 2500, 3 - z))
            Q = (D - 1.2 - np.clip(z - 26, 0, 20) * .22 - 1.2 * np.clip(1 - np.abs(an) / .3, 0, 1)).astype(np.float32)
            o += [plaque(v, Q, -.6, .9, np.maximum(z - 38, 11 + 2 * np.cos(an * 2) - z), "fer", 14000)]
            for k in (14.5, 25, 36.5):
                o.append(plaque(v, Q, .5, 2.0, np.abs(z - k - (1.5 * np.cos(an * 2) if k < 20 else 0)) - 1.7, "fer_n", 6000))
                for a0 in (-1.2, -.5, .5, 1.2, 2.2, -2.2):
                    o.append(boulon(tuple(pt_(a0, k + (1.5 * math.cos(a0 * 2) if k < 20 else 0), 2.1, Q)), 1.1, "fer_f", (math.sin(a0) * m, -math.cos(a0), 0)))
            G_ = (D - 3.4 - 2.6 * np.clip(1 - np.abs(an) / .5, 0, 1)).astype(np.float32)       # genouillere en ecu
            zh = 46 - 5 * (np.abs(an) / .95) ** 2
            q = np.maximum(np.maximum(z - zh, 29 + 5 * (np.abs(an) / .95) ** 2 - z), (np.abs(an) - .95) * 10)
            o += [plaque(v, G_, -.8, 1.0, q, "fer", 7000), filet(v, G_, 1.0, q + 1.0, .9, "fer_n", 4000), boulon(tuple(pt_(0, 38, 1.4, G_)), 2.6, "fer_f")]
        elif n == "lune":                                   # poulaines pointues, croissant au genou
            for i in range(3):
                y1 = -1.0 - i * 11.0
                q = y - y1 - (z - 8) * .55 + .045 * x ** 2
                Q = (D - .3 - .20 * np.clip(-q, 0, 12)).astype(np.float32)
                o += [plaque(v, Q, -.6, .9, np.maximum(np.maximum(q, -q - (15 if i < 2 else 60)), 2.4 - z), "lune", 9000), filet(v, Q, .9, q + .6, .8, "lune_f", 3000, 3 - z)]
            zt = 34 + 13 * np.exp(-(an / .55) ** 2) - 3 * np.cos(an * 2)
            Q = (D - .8 - np.clip(z - 28, 0, 20) * .20 - 1.4 * np.clip(1 - np.abs(an) / .28, 0, 1)).astype(np.float32)
            zb = 10 + 6 * np.cos(an * 1.0)
            o += [plaque(v, Q, -.6, 1.0, np.maximum(z - zt, zb - z), "lune", 16000), filet(v, Q, 1.0, z - zt + .6, 1.0, "lune_f", 4500), filet(v, Q, 1.0, zb - z + .6, .9, "lune_f", 4000)]
            P = pt_(0, 31, 3.4, Q)
            o += tr([croissant((0, 0, 0), 6.4, 2.6, "lueur_l", 1.4)], ((0, 0, 0), (0, -35, 0), 1), (tuple(P), (0, 0, 0), 1))
            for s in (-1, 1):                               # ailettes de cheville
                c = pt_(s * 1.9, 13, .5, Q)
                for i in range(2):
                    d = np.array((s * m * .35, .75, .55 + .55 * i))
                    o.append(tu([c, c + d * 9 + (0, 0, 1), c + d * (20 - 5 * i) + (0, 0, 7)], [2.0, 2.4, .1], 4, "lune_f", 20, lisse=False))
        else:                                               # blanc et or, etoile au tibia, rayons au talon
            q = y + 10 - (z - 8) * .5 + .035 * x ** 2
            o += [plaque(v, D, -.4, 1.4, np.maximum(q, 2.6 - z), "etoile", 9000), filet(v, D, 1.4, q + .8, 1.1, "or", 3000, 3 - z)]
            for i in range(2):
                q2 = np.abs(y + 1.5 - i * 0 - (z - 8) * .5 + .03 * x ** 2 + 0) - 5.0
            o.append(plaque(v, D, -.2, 1.0, np.maximum(q2, 2.6 - z), "etoile", 5000))
            zt = 38 + 9 * np.exp(-(an / .5) ** 2) + 2.5 * np.cos(an * 6)
            Q = (D - .8 - np.clip(z - 28, 0, 20) * .20 - 1.2 * np.clip(1 - np.abs(an) / .28, 0, 1)).astype(np.float32)
            zb = 13 + 2.5 * np.cos(an * 4)
            o += [plaque(v, Q, -.6, 1.0, np.maximum(z - zt, zb - z), "etoile", 16000), filet(v, Q, 1.0, z - zt + .6, 1.15, "or", 4500), filet(v, Q, 1.0, zb - z + .6, 1.0, "or", 4000)]
            P = pt_(0, 30, 2.0, Q)
            o += [place(etoile8(9.0, 1.6, "or"), tuple(P + (0, .4, 0))), place(etoile8(6.2, 1.8, "lueur_e"), tuple(P + (0, -1.0, 0)))]
            for s in (-1, 1):
                c = pt_(s * 1.9, 15, .5, Q)
                o.append(boule(tuple(c), 3.0, "or", 3))
                for i in range(3):
                    d = np.array((s * m * .42, .9 - .3 * i, .15 + .45 * i))
                    o.append(tu([c, c + d * 8, c + d * (22 - 3 * abs(i - 1))], [1.8, 2.3, .1], 4, "etoile_f", 20, lisse=False))
        o = [q for q in o if q]
        for q in o:                                         # tige plus haute
            P = getV(q)
            P[:, 2] += .36 * np.maximum(P[:, 2] - 15, 0)
            setV(q, P)
        return o
    A, Z = une(1, 3), une(-1, 8)
    TA, TB = ((4, -14, -24), (0, 0, 62), 1.0), ((-9, 19, -20), (0, 0, 50), 1.0)
    tr(A, TA)
    tr(Z, TB)
    F = ((-5 if n != "lune" else -8, 0, -4), (0, 0, 0), {"lune": .97, "etoile": .98, "cuir": 1.06}.get(n, 1.02))
    o = tr(A + Z, F)
    vue(53, 34, 13, 0)
    e = pt({"etoile": (0, -10, 30), "lune": (0, -10, 32)}.get(n, (0, -9, 34)), TA, F)
    peins_rang(nom, n, o, 381 + len(n) * 3, eclat=e, kc={"cuir": 4.6, "cuivre": 4.4, "fer": 5.8, "lune": 2.8, "etoile": 2.7}[n], ap=lambda T: T.assombrit(np.exp(-((X + .02) / .9) ** 2 - ((Y + .80) / .10) ** 2) * .35))


# ================================================================== Objets a poser : les vrais modeles du jeu
def existe(nom):
    return os.path.exists(os.path.join(OUT, "SM_%s.mesh" % nom))


def modele(nom, loc=(0, 0, 0), rz=0.0, s=1.0, lueur=1.6, teinte=None, fonce=None, garde={}):
    """Relit SM_<nom>.mesh et ses textures ; sans textures, les couleurs de sommet. Face vers +X, pivot au sol."""
    q = garde.get(nom)
    try:
        vivant = q is not None and q.name in bpy.data.objects
    except ReferenceError:
        vivant = False
    if not vivant:
        b = open(os.path.join(OUT, "SM_%s.mesh" % nom), "rb").read()
        n, nt = struct.unpack_from("<II", b)
        A = np.frombuffer(b, "<f4", n * 12, 8)
        V, N, T_, C = A[:3 * n].reshape(-1, 3) * (1, -1, 1), A[3 * n:6 * n].reshape(-1, 3) * (1, -1, 1), A[6 * n:8 * n].reshape(-1, 2) * (1, -1) + (0, 1), A[8 * n:].reshape(-1, 4)
        F = np.frombuffer(b, "<i4", nt * 3, 8 + n * 48).reshape(-1, 3)
        q = mesh(nom, V, F, None, True, T_)
        q.data.normals_split_custom_set_from_vertices([tuple(x) for x in N])
        k = Nodes("jeu_" + nom)
        bs, out = k.n("BsdfPrincipled"), k.n("OutputMaterial")
        k.l(bs.outputs[0], out.inputs[0])
        p = os.path.join(OUT, "T_%s_" % nom)
        if os.path.exists(p + "C.png"):
            I = {}
            for c in "CMN":
                i = bpy.data.images.load(p + c + ".png")
                i.colorspace_settings.name = "sRGB" if c == "C" else "Non-Color"
                i.alpha_mode = "CHANNEL_PACKED"
                I[c] = k.n("TexImage", image=i)
            sm, sn, cn, nm = k.n("SeparateColor"), k.n("SeparateColor"), k.n("CombineColor"), k.n("NormalMap")
            coul = I["C"].outputs[0]
            ao = k.n("SeparateColor")
            k.l(I["M"].outputs[0], sm.inputs[0])
            k.l(I["N"].outputs[0], sn.inputs[0])
            k.l(sn.outputs[0], cn.inputs[0])
            k.l(k.math("SUBTRACT", 1.0, sn.outputs[1]), cn.inputs[1])
            k.l(sn.outputs[2], cn.inputs[2])
            k.l(cn.outputs[0], nm.inputs["Color"])
            k.l(nm.outputs[0], bs.inputs["Normal"])
            k.l(sm.outputs[1], bs.inputs["Roughness"])
            k.l(sm.outputs[2], bs.inputs["Metallic"])
            k.l(coul, bs.inputs["Emission Color"])
            k.l(k.math("MULTIPLY", I["M"].outputs["Alpha"], lueur), bs.inputs["Emission Strength"])
        else:
            a = k.n("Attribute", attribute_name="col")
            coul = a.outputs["Color"]
            set_col(q, "col", C)
            bs.inputs["Roughness"].default_value = .75
        if fonce:                                           # (saturation, clarte, gamma) : couleurs plus denses pour une icone
            hs, ga = k.n("HueSaturation"), k.n("Gamma")
            k.l(coul, hs.inputs["Color"])
            hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = fonce[0], fonce[1]
            k.l(hs.outputs[0], ga.inputs[0])
            ga.inputs[1].default_value = fonce[2]
            coul = ga.outputs[0]
        if teinte:
            coul = k.mix(1.0, coul, teinte, "MULTIPLY")
        k.l(coul, bs.inputs["Base Color"])
        q.data.materials.append(k.m)
        garde[nom] = q
        q.hide_render = True
    o = bpy.data.objects.new(nom, q.data)
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = _pose(loc, rz, s)
    return o


def _pose(loc, rz, s=1.0):
    from mathutils import Matrix
    a, s = math.radians(rz), np.broadcast_to(np.asarray(s, float), 3)
    c, n = math.cos(a), math.sin(a)
    return Matrix([(c * s[0], -n * s[1], 0, loc[0]), (n * s[0], c * s[1], 0, loc[1]), (0, 0, s[2], loc[2]), (0, 0, 0, 1)])


def fige(o):
    """Recopie la matrice d'un objet dans ses sommets (chaque copie a alors ses propres points)."""
    m = np.array(o.matrix_world)
    o.data = o.data.copy()
    from mathutils import Matrix
    o.data.transform(Matrix(m.tolist()))
    o.matrix_world = Matrix.Identity(4)
    return o


def cadre(o, tour=-122, rempli=.86, dx=0.0, dy=0.0, haut=0.0):
    """Tourne l'objet, puis l'ajuste au cadre ; a appeler apres vue(). haut : place gardee au-dessus (flammes). Rend les poses."""
    P = np.concatenate([getV(q)[:: max(1, len(q.data.vertices) // 4000)] for q in o])
    P = place_pts(P, ((0, 0, 0), (0, 0, tour), 1.0))
    c = (P.min(0) + P.max(0)) / 2
    s = 40.0 / np.abs(P - c).max()
    t = -c * s
    for _ in range(6):
        q = proj(P * s + t)
        lo, hi = q.min(0), q.max(0) + (0, haut)
        k = 2 * rempli / (hi - lo).max()
        m = (lo + hi) / 2
        t = (t - (CAM["r"] * (m[0] - dx) + CAM["u"] * (m[1] - dy)) * CAM["L"]) * k
        s *= k
    TR = (((0, 0, 0), (0, 0, tour), 1.0), (tuple(t), (0, 0, 0), float(s)))
    tr(o, *TR)
    return TR


def mur_(n, L=((0, -50), (0, 50))):
    """Pan de mur : un poteau par case, un bras vers chaque voisine et vers les bords."""
    o = []
    for x, y in L:
        o += [("S_%s_P" % n, x, y, 0), ("S_%s_B" % n, x, y, 90), ("S_%s_B" % n, x, y, -90)]
    return o


def dalles(a, b):
    return [("S_" + (a if (i + j_) % 2 else b), i * 100 - 50, j_ * 100 - 50, 90 * ((i * 2 + j_) % 4)) for i in range(2) for j_ in range(2)]


BOIS_F = (.16, .42, .50)


ROC_F = (.66, .42, .20)


NUIT_F = (.44, .24, .82)


FEU_F = (.70, .28, .16)


POSE = {
    "mur_bois": dict(m=mur_("MurBois"), f=BOIS_F, el=18, tour=-128),
    "mur_pierre": dict(m=mur_("MurPierre"), f=ROC_F, el=18, tour=-128),
    "mur_fort": dict(m=mur_("MurFort"), f=NUIT_F, el=18, tour=-128, lueur=6.0, halo=((0, 0, 130), (.8, .6, 1.4), .8, .16)),
    "cloture": dict(m=mur_("Cloture"), f=(.26, .54, .22), el=16, tour=-130),
    "porte_bois": dict(m=[("S_PorteBois_C", 0, 0, 0), ("S_PorteBois_V", 0, 45, 38)], f=(.20, .36, .62), el=14, tour=-118),
    "porte_pierre": dict(m=[("S_PortePierre_C", 0, 0, 0), ("S_PortePierre_V", 0, 45, 38)], f=(.60, .34, .20), el=14, tour=-118),
    "portillon": dict(m=[("S_Portillon_C", 0, 0, 0), ("S_Portillon_V", 0, 45, 45)], f=(.34, .58, .24), el=20, tour=-118),
    "sol_bois": dict(m=dalles("SolBois0", "SolBois1"), f=(.18, .34, .58), el=38, tour=-128, rempli=.92),
    "sol_pierre": dict(m=dalles("SolPierre0", "SolPierre1"), f=(.64, .40, .22), el=38, tour=-128, rempli=.92),
    "chemin": dict(m=dalles("Chemin0", "Chemin1"), f=(.26, .50, .24), el=38, tour=-128, rempli=.92),
    "passerelle": dict(m=[("S_Passerelle", 0, y, 0) for y in (-100, 0, 100)], f=(.08, .44, .58), el=26, tour=-40, eau=1),
    "tapis": dict(m=[("S_Tapis", 0, 0, 0)], f=(.52, .34, .22), el=40, tour=-128, rempli=.92),
    "feu": dict(m=[("S_Feu", 0, 0, 0)], f=(.62, .24, .12), el=20, tour=-110, haut=.62, flammes=[((0, 0, 22), 9, 1.05, .15, .60)], lampe=((0, 0, 45), 60)),
    "etabli": dict(m=[("S_Etabli", 0, 0, 0)], f=(.18, .44, .46), el=26, tour=-122),
    "four": dict(m=[("S_Four", 0, 0, 0)], f=FEU_F, el=16, tour=-116, foyer_=((46, 0, 40), .30), lampe=((75, 0, 45), 26)),
    "enclume": dict(m=[("S_Enclume", 0, 0, 0)], f=(.70, .34, .16), el=20, tour=-124),
    "marmite": dict(m=[("S_Marmite", 0, 0, 0)], f=(.30, .46, .22), el=24, tour=-116),
    "alambic": dict(m=[("S_Alambic", 0, 0, 0)], f=(.36, .24, .68), el=18, tour=-116),
    "metier": dict(m=[("S_Metier", 0, 0, 0)], f=(.18, .40, .56), el=18, tour=-122),
    "coffre": dict(m=[("S_Coffre", 0, 0, 0)], f=(.16, .36, .58), el=22, tour=-124),
    "grand_coffre": dict(m=[("S_GrandCoffre", 0, 0, 0)], f=(.56, .20, .24), el=24, tour=-122),
    "lit": dict(m=[("S_Lit", 0, 0, 0)], f=(.30, .28, .60), el=30, tour=-136),
    "torche": dict(m=[("S_Torche", 0, 0, 0)], f=(.52, .24, .14), el=8, tour=-110, haut=.74, penche=-14, rempli=1.36, dy=-.46, flammes=[((0, 0, 138), 8, .84, .15, .16)], lampe=((0, -30, 150), 16)),
    "lampadaire": dict(m=[("S_Lampadaire", 0, 0, 0)], f=(.16, .28, .60), el=4, tour=-60, rempli=1.75, dy=-.86, halo=((14, 0, 188), (1.6, .85, .26), .50, .34)),
    "brasero": dict(m=[("S_Brasero", 0, 0, 0)], f=(.58, .20, .14), el=12, tour=-116, haut=.80, flammes=[((0, 0, 92), 9, .92, .14, .42)], lampe=((0, 0, 125), 40)),
    "mangeoire": dict(m=[("S_Mangeoire", 0, 0, 0)], f=(.40, .52, .20), el=28, tour=-122),
    "nid": dict(m=[("S_Nid", 0, 0, 0)], f=(.24, .46, .40), el=36, tour=-110),
    "puits": dict(m=[("S_Puits", 0, 0, 0)], f=(.10, .42, .60), el=20, tour=-118),
    "epouvantail": dict(m=[("S_Epouvantail", 0, 0, 0)], f=(.72, .46, .16), el=8, tour=-108),
    "pics": dict(m=[("S_Pics", 0, 0, 0)], f=(.62, .16, .16), el=26, tour=-120),
    "tour_bois": dict(m=[("S_TourBois", 0, 0, 0)], f=(.20, .44, .52), el=12, tour=-122, rempli=.93),
    "tour_pierre": dict(m=[("S_TourPierre", 0, 0, 0)], f=(.66, .38, .18), el=12, tour=-122, rempli=.93),
    "tour_etoile": dict(m=[("S_TourEtoile", 0, 0, 0)], f=(.50, .22, .74), el=8, tour=-104, rempli=1.34, dy=-.44, lueur=2.6, fonce=(1.5, .62, 1.30), halo=((0, 0, 400), (.75, .45, 1.6), .60, .13)),
    "foyer": dict(m=[("S_Foyer", 0, 0, 0)], f=(.74, .26, .16), el=20, tour=-98, rempli=.92, lueur=1.5, fonce=(1.55, .60, 1.30), halo=((20, 0, 95), (1.7, .70, .20), .42, .15)),
    "balise": dict(m=[("S_Balise", 0, 0, 0)], f=(.14, .40, .58), el=14, tour=-108, rempli=.92, lueur=1.8, fonce=(1.55, .62, 1.30), halo=((0, 0, 150), (.35, .75, 1.7), .5, .15)),
    "autel_fils": dict(m=[("S_AutelFils", 0, 0, 0)], f=(.62, .20, .46), el=22, tour=-114, rempli=.93, lueur=2.4, fonce=(1.5, .72, 1.2)),
    "table": dict(m=[("S_Table", 0, 0, 0)], f=(.22, .48, .36), el=26, tour=-128),
    "chaise": dict(m=[("S_Chaise", 0, 0, 0)], f=(.30, .36, .60), el=24, tour=-122),
    "tonneau": dict(m=[("S_Tonneau", 0, 0, 0)], f=(.14, .42, .56), el=20, tour=-110),
    "etagere": dict(m=[("S_Etagere", 0, 0, 0)], f=(.46, .24, .40), el=12, tour=-120, rempli=.92),
    "statue": dict(m=[("S_Statue", 0, 0, 0)], f=(.36, .40, .66), el=6, tour=-112, rempli=.92),
    "pot": dict(m=[("S_Pot", 0, 0, 0)], f=(.24, .48, .56), el=26, tour=-110, fonce=(1.9, 1.10, .72), lum=dict(kc=3.0, amb=(.30, .30, .32))),
    "banniere": dict(m=[("S_Banniere", 0, 0, 0)], f=(.24, .34, .56), el=6, tour=-118, rempli=.93)}


@cle(*POSE)
def poser(nom):
    """Vue de trois quarts du modele du jeu, eclairee et peinte comme les autres icones."""
    p = POSE[nom]
    manque = [q[0] for q in p["m"] if not existe(q[0])]
    if manque:
        log("modele absent", nom, manque)
        return SIMPLE[nom]() if nom in SIMPLE else None
    base()
    o = [fige(modele(q[0], (q[1], q[2], 0), q[3], lueur=p.get("lueur", 1.6), teinte=p.get("teinte"), fonce=p.get("fonce", (1.35, .78, 1.12)))) for q in p["m"]]
    for q in [q for q in bpy.context.scene.objects if q.hide_render]:
        bpy.data.objects.remove(q)
    vue(52, 30, p["el"])
    TR = cadre(o, p["tour"], p.get("rempli", .86), 0, p.get("dy", 0), p.get("haut", 0))
    if p.get("penche"):
        TR = TR + (((0, 0, 0), (0, p["penche"], 0), 1.0),)
        tr(o, TR[-1])
    lo = proj(np.concatenate([getV(q)[::7] for q in o])).min(0)
    if p.get("lampe"):
        c, w = p["lampe"]
        point(tuple(place_pts(np.array([c], float), *TR)[0]), (1, .50, .16), w, 5)
    if p.get("halo"):
        c, coul, _, w = p["halo"]
        point(tuple(place_pts(np.array([c], float), *TR)[0] + (-6, -22, 0)), tuple(np.asarray(coul) / max(coul)), 14 * w, 6)

    def av(T):
        au_sol(lo[1] + .05, .85, .13, .85)(T)
        if p.get("eau"):
            for i, r in enumerate((.35, .62, .95)):
                anneau(T, (0, -.45), r, .025, (.10, .46, .66), .32, .7 - .12 * i, 3 + i)
        if p.get("halo"):
            c, coul, r, k = p["halo"]
            halo(T, pt(c, *TR), r * 1.3, coul, k, 1.6)
        for c, n, l, w, e in p.get("flammes", ()):
            q = pt(c, *TR)
            halo(T, q + (0, l * .4), .75, (1.4, .48, .08), .9, 1.6)
            feu(T, langues(tuple(q), 90, n, l, w, e, 4, .22), FEU, 5, .09, 1.0)

    def ap(T):
        for c, n, l, w, e in p.get("flammes", ()):
            q = pt(c, *TR)
            feu(T, langues(tuple(q), 90, n - 2, l * .72, w * .85, e * .8, 14, .22), FEU, 9, .08, .9, op=.9)
            halo(T, q + (0, l * .25), .34, (1.8, .95, .25), .5, 1.5)
            etincelles(T, 24, q + (0, l * .5), .9, FEU, 4, 90, .8, .006, .035, 2.2)
        if p.get("halo"):
            c, coul, r, k = p["halo"]
            halo(T, pt(c, *TR), r, coul, k, 1.5)
            poussiere(T, 16, tuple(np.asarray(coul) * 1.2), 7)
        if p.get("foyer_"):
            c, r = p["foyer_"]
            q = pt(c, *TR)
            halo(T, q, r, (1.9, .70, .10), .8, 1.5)
            etincelles(T, 16, q, .7, FEU, 4, 90, .8, .006, .03, 2.0)
        if p.get("vapeur"):
            c, h = p["vapeur"]
            vapeur(T, pt(c, *TR), h, 5, .4)
    a = dict(cle=(1, .96, .88), kc=3.8, g=(1, .70, .42), kg=7, d=(.6, .82, 1), kd=9, amb=(.13, .14, .17), k=1.6, expo=1.55)
    a.update(p.get("lum", {}))
    P_(nom, o, p["f"], 401 + list(POSE).index(nom) * 3, av=av, ap=ap, **a)


SIMPLE = {}


# ================================================================== Affiche du mode : la lisiere d'un monde recousu
def _photo_affiche(w, h, spp):
    """Couleur, couverture et distance, en w x h (ligne 0 en bas)."""
    s = bpy.context.scene

    def rend(n, bruite):
        s.render.film_transparent = True
        s.render.resolution_x, s.render.resolution_y = w, h
        s.cycles.samples, s.cycles.use_denoising = n, bruite
        s.render.image_settings.file_format, s.render.image_settings.color_mode, s.render.image_settings.color_depth = "OPEN_EXR", "RGBA", "32"
        import tempfile
        f = os.path.join(tempfile.gettempdir(), "affiche_%d.exr" % os.getpid())
        s.render.filepath = f
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(f, check_existing=False)
        A = pixels(im).copy()
        bpy.data.images.remove(im)
        os.remove(f)
        return A
    A = rend(spp, True)
    k = Nodes("distance")
    c, e, o = k.n("CameraData"), k.n("Emission"), k.n("OutputMaterial")
    k.l(c.outputs["View Distance"], e.inputs[1])
    k.l(e.outputs[0], o.inputs[0])
    bpy.context.view_layer.material_override = k.m
    Z = rend(4, False)
    bpy.context.view_layer.material_override = None
    a = np.clip(A[..., 3], 0, 1)
    return A[..., :3], a, Z[..., 0] / np.maximum(Z[..., 3], 1e-3)


def pinceau_(C, q=2, force=.8):
    """Coups de pinceau : chaque point prend la couleur du voisinage le plus calme."""
    b = 4 * q
    P = np.pad(C, ((b, b), (b, b), (0, 0)), mode="reflect")

    def moy(A):
        k = 2 * q + 1
        B_ = np.pad(A, ((q + 1, q), (q + 1, q)) + ((0, 0),) * (A.ndim - 2), mode="edge").cumsum(0, dtype=np.float64).cumsum(1, dtype=np.float64)
        return ((B_[k:, k:] - B_[:-k, k:] - B_[k:, :-k] + B_[:-k, :-k]) / (k * k)).astype(np.float32)
    L = P.mean(-1)
    M_, V_ = moy(P), moy(L * L) - moy(L) ** 2
    best, out = np.full(L.shape, 9., np.float32), np.zeros_like(P)
    for d in ((-q, -q), (-q, q), (q, -q), (q, q), (0, -q - 1), (0, q + 1), (-q - 1, 0), (q + 1, 0)):
        v = np.roll(V_, d, (0, 1))
        k = v < best
        best = np.where(k, v, best)
        out[k] = np.roll(M_, d, (0, 1))[k]
    o = P * (1 - force) + out * force
    o = o + (o - flou(o, 1.6)) * .55
    return o[b:-b, b:-b]


@cle("affiche")
def affiche(spp=110):
    """Des morceaux de pays cousus a gros points, un bord qui s'effiloche, un feu, une cabane, une grotte, un ciel violet."""
    base()
    metaux()
    g = rg(11)
    W, H_ = 800, 1024
    # --- sol : des pieces de terre (cellules), cousues entre elles
    n, m = 520, 560
    xs, ys = np.linspace(-1500, 1500, m), np.linspace(-1150, 1750, n)
    U, V_ = np.meshgrid(xs, ys)
    bz = lambda e, s, o=4: bruit(U / e, V_ / e, o, s)
    Wx, Wy = U + 150 * bz(420, 3), V_ + 150 * bz(420, 8)
    C0 = np.array([(-120, -620), (-760, -300), (560, -420), (60, 60), (-620, 420), (700, 330), (40, 620), (-1200, 250), (1250, -150), (-430, 1050), (430, 1080), (1150, 900), (-1150, 1000), (-900, -950), (900, -1000), (100, -1300)], float)
    TE = np.array([(.085, .100, .032), (.150, .085, .032), (.060, .095, .045), (.120, .110, .036), (.055, .085, .050), (.105, .085, .110), (.170, .105, .040), (.120, .055, .045), (.050, .090, .060), (.150, .160, .190), (.095, .060, .110), (.120, .080, .110),
                   (.070, .060, .090), (.070, .085, .035), (.095, .070, .035), (.080, .080, .035)])
    d = np.stack([np.hypot(Wx - a, Wy - b) for a, b in C0], -1)
    o_ = np.argsort(d, -1)
    d1, d2 = np.take_along_axis(d, o_[..., :1], -1)[..., 0], np.take_along_axis(d, o_[..., 1:2], -1)[..., 0]
    cou = (d2 - d1) / 2                                     # distance a la couture
    lvl = np.array([0, 14, -10, 6, 20, 26, 10, 30, 24, 4, 22, 30, 26, -8, -6, -20.])[o_[..., 0]]
    lvl2 = np.array([0, 14, -10, 6, 20, 26, 10, 30, 24, 4, 22, 30, 26, -8, -6, -20.])[o_[..., 1]]
    q = .5 + .5 * sstep(0, 45, cou)
    Zs = lvl * q + lvl2 * (1 - q) + 16 * bz(260, 5) + 5 * bz(60, 6) - 34 * np.exp(-(cou / 18) ** 2)
    bf = 1150 + 60 * np.sin(xs / 210 + 1) + 130 * bruit(xs / 300, 0 * xs + 3, 3, 21) + 70 * bruit(xs / 70, 0 * xs + 5, 3, 22) - .00012 * xs ** 2      # la lisiere
    bord = np.broadcast_to(bf, (n, m))
    chute = sstep(-30, 60, V_ - bord)
    Zs = Zs - 900 * chute ** 1.5
    c = TE[o_[..., 0]] * (1 + .55 * bz(70, 31) + .45 * bz(24, 32))[..., None]
    c = melange(c, np.array((.130, .100, .060)), .8 * sstep(.05, .30, bz(150, 41)))                 # terre battue
    c = melange(c, np.array((.030, .022, .020)), .97 * np.exp(-(cou / 24) ** 2))
    pr = np.hypot((U - 40) / 1.25, V_ + 20)                                                   # sol use autour du feu
    c = melange(c, np.array((.150, .100, .060)), .85 * sstep(330, 120, pr + 60 * bz(80, 51)))
    c = melange(c, np.array((.060, .035, .070)), sstep(.05, .6, chute))
    k = Nodes("sol")
    bs, out, at, bu = k.n("BsdfPrincipled"), k.n("OutputMaterial"), k.n("Attribute", attribute_name="peint"), k.n("Bump")
    k.l(k.mix(1.0, at.outputs[0], k.mix(k.ramp(k.noise(.05, 6), .3, .7), (.55, .55, .55), (1.5, 1.5, 1.5)), "MULTIPLY"), bs.inputs["Base Color"])
    k.l(k.math("ADD", k.noise(.06, 6), k.math("MULTIPLY", k.noise(.35, 4), .4)), bu.inputs["Height"])
    bu.inputs["Distance"].default_value, bu.inputs["Strength"].default_value = 12, .8
    k.l(bu.outputs[0], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = .9
    k.l(bs.outputs[0], out.inputs[0])
    M["sol"] = k.m
    F = [(i * m + j_, i * m + j_ + 1, (i + 1) * m + j_ + 1, (i + 1) * m + j_) for i in range(n - 1) for j_ in range(m - 1)]
    so = mesh("sol", np.stack([U, V_, Zs], -1).reshape(-1, 3), F, M["sol"])
    set_col(so, "peint", np.concatenate([np.clip(c, 0, 1).reshape(-1, 3), np.ones((n * m, 1))], 1).astype(np.float32))

    def z_(x, y):
        i, j_ = int(np.clip((y + 1150) / 2900 * (n - 1), 0, n - 1)), int(np.clip((x + 1500) / 3000 * (m - 1), 0, m - 1))
        return float(Zs[i, j_])

    def co(x, y):
        i, j_ = int(np.clip((y + 1150) / 2900 * (n - 1), 0, n - 1)), int(np.clip((x + 1500) / 3000 * (m - 1), 0, m - 1))
        return float(cou[i, j_]), float(chute[i, j_])
    # --- points de couture geants
    lumi("fil_o", (1.0, .62, .22), 3.2)
    lumi("fil_c", (.95, .46, .13), .34)
    lumi("fil_v", (.62, .40, 1.0), 2.4)
    matiere("corde_g", (.420, .300, .150), .8, relief=.5, ech=.02, ao=6)
    gy, gx = np.gradient(cou, ys, xs)
    pris = []
    I = np.argwhere((cou < 7) & (V_ < 1080) & (V_ > -780) & (np.abs(U) < 1250))
    g.shuffle(I)
    for i, j_ in I:
        x, y = xs[j_], ys[i]
        if any((x - a) ** 2 + (y - b) ** 2 < 60 ** 2 for a, b in pris) or math.hypot(x - 40, y + 20) < 130:
            continue
        pris.append((x, y))
        a = np.argsort(d[i, j_])[:2]
        u = C0[a[1]] - C0[a[0]]
        u = u / np.linalg.norm(u)
        a = math.atan2(u[1], u[0]) + .35
        u = np.array((math.cos(a), math.sin(a)))
        P = [(x + u[0] * t, y + u[1] * t, z_(x + u[0] * t, y + u[1] * t) + h) for t, h in ((-58, -12), (-50, 9), (-22, 17), (22, 17), (50, 9), (58, -12))]
        tu(P, [3.2, 4.0, 4.4, 4.4, 4.0, 3.2], 8, "fil_c", 24)
    # --- lisiere : fils qui pendent et fils qui repartent vers le ciel
    for i in range(120):
        x = g.uniform(-1400, 1400)
        y = float(np.interp(x, xs, bf)) + g.uniform(-35, 25)
        z, l = z_(x, y - 40), g.uniform(60, 240)
        tu([(x, y - 50, z + 2), (x + g.normal() * 14, y + 26, z + 3), (x + g.normal() * 30, y + 70, z - l * .5), (x + g.normal() * 40, y + 80, z - l)], [2.6, 2.4, 1.8, .6], 6, "corde_g" if i % 3 else "fil_v", 26)
    for i in range(15):
        x = -1150 + i * 165 + g.normal() * 40
        y = float(np.interp(x, xs, bf))
        z = z_(x, y - 40)
        tu([(x, y - 60, z), (x + g.normal() * 60, y + 200, z + 160 + 60 * g.random()), (x * 1.05 + g.normal() * 160, y + 900, z + 520), (x * 1.1 + 140, y + 2300, z + 1500 + 300 * g.random())], [3.4, 3.2, 3.6, 5], 6, "fil_v" if i % 3 else "fil_o", 60)
    # --- morceaux de pays qui flottent au loin
    for x, y, z, s, r in ((-900, 2700, 640, .62, 20), (-330, 3300, 420, .55, 80), (330, 3700, 1010, .50, 140), (820, 3000, 1130, .72, 200), (-1500, 4300, 1420, .95, 10), (-700, 5600, 1000, .75, 100), (-2100, 5400, 800, 1.0, 30)):
        modele("K_RocFlottant%d" % (int(abs(x)) // 100 % 2), (x, y, z), r, s)
        for i in range(4):
            tu([(x + g.normal() * 90 * s, y, z + 20), (x + g.normal() * 90 * s, y, z - 160 * s), (x + g.normal() * 160 * s, y, z - (520 + 300 * g.random()) * s)], [5, 4, 1], 5, "fil_v", 20)
    # --- cabane de rondins : murs du jeu, toit de planches
    CX, CY, CR = -400, 560, -62
    lieu_ = lambda x, y, z=0.0: (CX + x * math.cos(math.radians(CR)) - y * math.sin(math.radians(CR)), CY + x * math.sin(math.radians(CR)) + y * math.cos(math.radians(CR)), ZC + z)
    ZC = z_(CX, CY) + 14
    nx, ny = 3, 4                                           # profondeur (x, vers nous) et largeur (y)
    cases = {(i, j_) for i in range(nx + 1) for j_ in range(ny + 1) if i in (0, nx) or j_ in (0, ny)}
    por = (nx, 2)
    for i, j_ in sorted(cases):
        x, y = i * 100 - nx * 50, j_ * 100 - ny * 50
        if (i, j_) == por:
            modele("S_PorteBois_C", lieu_(x, y), CR)
            modele("S_PorteBois_V", lieu_(x, y + 45), CR + 60)
            continue
        modele("S_MurBois_P", lieu_(x, y), CR)
        for a, b, r in ((1, 0, 0), (-1, 0, 180), (0, 1, 90), (0, -1, -90)):
            if (i + a, j_ + b) in cases:
                modele("S_MurBois_B", lieu_(x, y), CR + r)
    bois("toit", (.120, .072, .046))
    bois("wood", (.150, .090, .050))
    nacre("chaume", 1.0, .9)
    tl = []
    pente = math.radians(40)
    for s in (-1, 1):                                       # deux pans de bardeaux ; le faite suit y
        for r in range(8):
            for q in range(17):
                l = 62
                k_ = block(29, 5, l, int(1000 + r * 40 + q + (s > 0) * 500), M["toit"], 3, .8)
                t = 238 - r * 28
                x, zt = s * t * math.cos(pente) * .92, 232 + (238 - t) * math.sin(pente) * .96
                P = getV(k_)
                P = np.stack([P[:, 1], P[:, 0], P[:, 2]], 1)          # epaisseur selon x, largeur selon y, longueur z
                a = -s * (PI / 2 - pente) + g.normal() * .04
                P = np.stack([P[:, 0] * math.cos(a) + P[:, 2] * math.sin(a), P[:, 1], -P[:, 0] * math.sin(a) + P[:, 2] * math.cos(a)], 1)
                P = P + (x, -238 + q * 29.8 + g.normal() * 2, zt)
                setV(k_, P)
                k_.data.flip_normals()
                tl.append(k_)
    for s in (-1, 1):                                       # pignons
        for q in range(9):
            y0 = s * 206
            x0 = -140 + q * 35
            hh = (1 - abs(x0) / 178) * 138
            if hh > 12:
                tl.append(place(block(33, 9, hh, 700 + q + 20 * s + 40, M["wood"], 3, 1.0), (x0, y0, 226)))
    tl.append(place(H.limb([(0, -262, 0), (0, 262, 0)], [9, 9], "wood", 12, 30, 1.0), (0, 0, 386)))
    ch = [displace_(place(block(62, 62, 190, 77, M["wood"], 3, 1), (-70, 120, 250)), 2, 20, 3)]
    pierre_("roc_c", (.150, .140, .145), hi=1.5)
    ch[0].data.materials[0] = M["roc_c"]
    for q in tl + ch:
        V = getV(q)
        setV(q, np.array([lieu_(*p) for p in V]))
    lumi("vitre_", (1.0, .55, .16), 9.0)
    for y in (-120, 120):                                   # fenetres eclairees de la facade
        w = [place(block(4, 44, 50, 5, M["vitre_"], 2, .3), (nx * 50 + 17, y, 105)), place(block(8, 5, 56, 6, M["wood"], 3, .4), (nx * 50 + 20, y, 102)), place(block(8, 50, 5, 7, M["wood"], 3, .4), (nx * 50 + 20, y, 127))]
        w += [place(block(9, 6, 62, 8 + s, M["wood"], 3, .4), (nx * 50 + 20, y + s * 25, 99)) for s in (-1, 1)] + [place(block(9, 62, 6, 11 + s, M["wood"], 3, .4), (nx * 50 + 20, y, 127 + s * 28)) for s in (-1, 1)]
        for q in w:
            setV(q, np.array([lieu_(*p) for p in getV(q)]))
    li = [lieu_(60, 0, 140), lieu_(nx * 50 + 80, 0, 120)]
    # --- la grotte
    GX, GY = 500, 750
    ZG = z_(GX, GY)
    if existe("S_EntreeGrotte"):
        modele("S_EntreeGrotte", (GX, GY, ZG), -112, 1.35)
    else:
        for x, y, s, r, e in ((-230, 30, 2.0, 10, 1.2), (240, 20, 2.1, 120, 1.3), (0, 190, 2.8, 60, 1.0), (-150, 200, 2.4, 200, 1.2), (190, 210, 2.6, 300, 1.3), (-300, -60, 1.1, 40, 1.0), (330, -70, 1.2, 250, 1.0)):
            modele("K_RocheG%d" % (r // 20 % 2), (GX + x, GY + y, ZG - 20), r, (s, s, s * e))
        modele("K_RocheG0", (GX, GY + 20, ZG + 250), 30, (2.6, 1.5, 1.2))
        mk("trou", (.004, .003, .010), 1, edge=0)
        v = Vol((-150, -30, -10), (150, 60, 270), 5)
        place(v.mesh(np.maximum(np.maximum(np.abs(v.X) - 105 + .0009 * v.Z ** 2, v.Z - 235 + .006 * v.X ** 2), np.abs(v.Y) - 14).astype(np.float32), M["trou"], 4000), (GX, GY - 40, ZG))
    # --- le feu et le camp
    FX, FY = 40, -20
    ZF = z_(FX, FY)
    modele("S_Feu", (FX, FY, ZF + 3), 30, 1.25)
    lumi("fl0", (1.0, .16, .015), 9.0)
    lumi("fl1", (1.0, .42, .05), 15.0)
    lumi("fl2", (1.0, .80, .32), 26.0)
    for nm, k_, R, h, e in (("fl0", 13, 27, 150, 3), ("fl1", 10, 19, 112, 5), ("fl2", 7, 11, 70, 7)):
        for i in range(k_):
            a, r = g.uniform(0, 2 * PI), R * g.random() ** .6
            l = h * g.uniform(.55, 1.0) * (1.1 - r / R * .5)
            x, y, f = math.cos(a) * r, math.sin(a) * r, g.normal() * .10
            tu([(FX + x, FY + y, ZF + 18), (FX + x * 1.1 + 6 * f * 10, FY + y, ZF + 18 + l * .35), (FX + x * .6 - 10 * f * 10, FY + y * .6, ZF + 18 + l * .7), (FX + x * .3 + 16 * f * 10, FY + y * .3, ZF + 18 + l)], [6.5, 11 * (R / 27) ** .5 + 2, 6, .2], 10, nm, 26)
    ecorce("ecorce", (.110, .070, .045), hi=2.0)
    for x, y, r in ((-150, 110, 25), (130, 150, -35), (190, -70, 80)):                          # rondins pour s'asseoir
        a = math.radians(r)
        k_ = tu([(FX + x - 62 * math.cos(a), FY + y - 62 * math.sin(a), 0), (FX + x + 62 * math.cos(a), FY + y + 62 * math.sin(a), 0)], 19, 22, "ecorce", 60)
        displace_(place(k_, (0, 0, z_(FX + x, FY + y) + 14)), 3, 22, int(x + 200))
    for nm, x, y, r, e in (("S_Coffre", -200, 110, -60, 1.05), ("S_Etabli", -395, 200, -70, 1.0), ("S_Four", 250, 330, -115, 1.0), ("S_Tonneau", -215, 330, 0, 1.0), ("S_Epouvantail", 640, 230, -105, 1.1), ("S_Banniere", -60, 620, -80, 1.0), ("S_SouchePetite", 300, -230, 40, 1.2),
                           ("S_Cailloux", -220, -230, 10, 1.2), ("S_Champignons", 345, -290, 60, 1.4), ("S_GCuivre0", 690, 470, -120, 1.3), ("S_GPierre0", 190, 640, -60, 1.1)):
        if existe(nm):
            modele(nm, (x, y, z_(x, y)), r, e)
    for i in range(6):                                      # cloture d'un champ
        x, y = 285 + i * 100, 140 + i * 9
        if existe("S_Cloture_P"):
            modele("S_Cloture_P", (x, y, z_(x, y)), 0)
            if i < 5:
                modele("S_Cloture_B", (x, y, z_(x, y)), 5)
                modele("S_Cloture_B", (x + 100, y + 9, z_(x + 100, y + 9)), 185)
    if existe("C_Figurant"):                                # quelqu'un devant le feu, il donne l'echelle
        modele("C_Figurant", (FX - 128, FY - 50, z_(FX - 128, FY - 50)), 24, 1.15)
    # --- arbres et herbes
    for nm, x, y, r, e in (("K_Sapin2", -760, 830, 0, 1.0), ("K_Sapin1", -590, 960, 90, 1.0), ("K_Sapin0", -860, 640, 200, 1.1), ("K_Sapin1", 860, 900, 30, 1.0), ("K_Sapin2", 960, 700, 150, .9), ("TreeT1", 860, 560, 0, 1.0), ("K_Sapin0", -130, 960, 40, .8),
                           ("K_Sapin1", 150, 1010, 210, .62), ("TreeT0", -790, 330, 80, 1.0), ("K_Sapin0", 40, 1040, 10, .55), ("K_Souche", 470, -330, 40, .7), ("K_RocheG1", -450, -380, 100, .7), ("K_RocheG0", -640, 120, 30, .7)):
        modele(nm, (x, y, z_(x, y) - 6), r, e)
    for i in range(2300):
        x, y = g.uniform(-1000, 1000), g.uniform(-720, 1080)
        a, b = co(x, y)
        if a < 46 or b > .02 or math.hypot((x - FX) / 1.25, y - FY) < 190 + 70 * g.random() or bruit(np.array([x / 150]), np.array([y / 150]), 4, 41)[0] > .12:
            continue
        modele("Tuft%d" % (i % 3) if i % 7 else "Grass%d" % (i % 3), (x, y, z_(x, y) - 2), g.uniform(0, 360), g.uniform(.7, 1.5) * (1 if i % 7 else .5))
    for q in [q for q in bpy.context.scene.objects if q.type == "MESH" and q.hide_render]:
        q.location.z = -1e5
    # --- camera, lumieres
    from mathutils import Matrix, Vector
    vue(60, 48)
    ca = bpy.context.scene.camera
    pos, cib = Vector((30, -1330, 560)), Vector((20, 300, 154))
    ca.matrix_world = Matrix.Translation(pos) @ (cib - pos).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    ca.data.sensor_fit = "VERTICAL"
    ca.data.angle, ca.data.clip_end = math.radians(50), 1e5
    bpy.context.view_layer.update()
    lumiere((.62, .56, 1.0), 2.4, (.95, .40, .85), 9, (.50, .55, 1.0), 9, (.090, .070, .160), dc=(.55, .75, .60))
    for p, e, r in (((FX, FY - 10, ZF + 110), 4300, 20), (li[0], 1700, 20), (li[1], 500, 20), ((GX + 10, GY + 70, ZG + 40), 90, 30)):
        point(p, (1, .50, .17) if r < 30 else (.45, .50, 1.0), e, r)
    A, a, Z = _photo_affiche(W, H_, spp)
    np.savez_compressed(os.path.join(os.environ.get("TEMP", "."), "affiche_terres.npz"), A=A, a=a, Z=Z)

    def ecran_(P):
        """Point du monde -> pixel (x, y depuis le bas)."""
        q = ca.matrix_world.inverted() @ Vector(P)
        t = math.tan(math.radians(25))
        return (q.x / -q.z / t * H_ / 2 + W / 2, q.y / -q.z / t * H_ / 2 + H_ / 2)
    peins_affiche(A, a, Z, dict(feu=ecran_((FX, FY, ZF + 60)), porte=ecran_(li[1]), grotte=ecran_((GX, GY - 60, ZG + 110)), cheminee=ecran_(lieu_(-70, 120, 445))))


def peins_affiche(A, a, Z, R):
    """Ciel violet, lune recousue, brume, lueurs, braises et coups de pinceau ; ligne 0 en bas."""
    H_, W = a.shape
    y, x = np.mgrid[0:H_, 0:W].astype(np.float32)
    u, v = x / W, y / H_                                    # v : 0 en bas
    g = rg(5)
    b = lambda e, s, o=4, et=1.0: bruit(x / e / et, y / e, o, s)
    N1, N2 = b(190, 3, 5, 2.4), b(60, 9, 4, 2.0)
    t = np.clip((v - .50) / .50, 0, 1)
    S_ = melange((.62, .20, .46), (.20, .075, .38), sstep(0, .45, t))
    S_ = melange(S_, (.030, .018, .110), sstep(.35, 1.0, t))
    L = np.array((.520, .800)) * (W, H_)                    # la lune
    dl = np.hypot(x - L[0], y - L[1])
    S_ = S_ + np.array((.95, .55, .95)) * (.55 * np.exp(-(dl / 190) ** 1.2))[..., None]
    nu = sstep(-.10, .42, N1 + .45 * N2)
    S_ = S_ * (1 - .50 * nu * sstep(.02, .5, t))[..., None] + np.array((.55, .22, .60)) * (.34 * nu * np.exp(-(dl / 330) ** 1.4))[..., None]
    li = np.clip((flou(nu, 2) - np.roll(np.roll(flou(nu, 2), -5, 0), -3 * np.sign(1), 1)) * 2.4, 0, 1)
    S_ = S_ + np.array((1.2, .75, 1.1)) * (li * np.exp(-(dl / 420) ** 1.5) * .55)[..., None]
    et_ = np.zeros((H_, W), np.float32)                     # etoiles
    for i in range(170):
        px, py, r = g.uniform(0, W), H_ * g.uniform(.60, 1), g.uniform(.5, 1.5)
        i0, j0 = int(py), int(px)
        s_ = np.s_[max(0, i0 - 7):i0 + 8, max(0, j0 - 7):j0 + 8]
        et_[s_] += np.exp(-((x[s_] - px) ** 2 + (y[s_] - py) ** 2) / r ** 2) * g.uniform(.3, 1)
    S_ = S_ + (et_ * (1 - nu) * sstep(.2, .6, t))[..., None] * np.array((1.1, .95, 1.3))
    RL = 66.0
    dq = np.clip((RL - dl) / 1.6, 0, 1)
    cr = np.clip(.82 + .30 * b(26, 14, 4) - .22 * sstep(.4, 1, dl / RL), .4, 1.1)
    lu = np.array((1.25, 1.06, .98)) * cr[..., None]
    cx = L[0] - 8 + 9 * np.sin((y - L[1]) / 15.0) + 5 * np.sin((y - L[1]) / 6.3)              # la lune est fendue, et recousue
    fe = np.exp(-((x - cx) / 3.0) ** 2)
    lu = lu * (1 - .88 * fe)[..., None]
    for k in range(-3, 4):
        yy, xx = L[1] + k * 19, float(np.interp(L[1] + k * 19, y[:, 0], cx[:, 0]))
        p, q = np.array((-13., -4.)), np.array((13., 4.))
        w = np.clip(((x - xx - p[0]) * (q - p)[0] + (y - yy - p[1]) * (q - p)[1]) / ((q - p) @ (q - p)), 0, 1)
        dd = np.hypot(x - xx - p[0] - w * (q - p)[0], y - yy - p[1] - w * (q - p)[1])
        lu = melange(lu, np.array((.95, .50, .16)), np.clip(2.6 - dd, 0, 1) * .95)
        lu = lu * (1 - .5 * np.exp(-((dd - 3.4) / 1.4) ** 2))[..., None]
    S_ = melange(S_, lu, dq)
    # --- la scene
    C = A * 1.0
    br = np.clip(sstep(1500, 6200, Z), 0, 1) * .52 + .10 * sstep(900, 2400, Z) * (1 + .8 * N1)                 # brume violette
    hor = melange((.46, .17, .46), (.30, .11, .42), sstep(.45, .75, v))
    C = melange(C, hor, np.clip(br, 0, .92))
    C = S_ * (1 - a)[..., None] + C * a[..., None]
    f = np.clip(flou(a, 26) * (1 - a) * sstep(.42, .60, v), 0, 1)
    C = C + np.array((.80, .30, .70)) * (f * .20)[..., None]
    # lueurs
    for (px, py), r, c_, k in ((R["feu"], 200, (1.0, .36, .07), .17), (R["feu"], 60, (1.4, .70, .20), .24), (R["porte"], 70, (1.0, .46, .10), .20), (R["grotte"], 46, (.34, .34, 1.2), .07)):
        C = C + np.array(c_) * (k * np.exp(-(np.hypot(x - px, y - py) / r) ** 1.5))[..., None]
    ec = np.clip(C.max(-1) - 1.0, 0, 6)[..., None] * C / np.maximum(C.max(-1, keepdims=True), 1e-3)       # debordement des feux
    C = C + flou(ec, 6) * .40 + flou(ec, 30) * .13
    px, py = R["cheminee"]                                  # fumee
    for i in range(26):
        q = i / 25
        X0, Y0, r = px + 46 * q ** 1.4 * 2 + 14 * math.sin(q * 7), py + 260 * q, 7 + 46 * q
        d = np.hypot(x - X0, (y - Y0) * 1.1) / r
        C = melange(C, np.array((.42, .26, .50)), np.exp(-d ** 2.4) * .20 * (1 - q) ** .7 * (1 + .9 * N2))
    C = C * (1.22, 1.18, 1.22)
    C = C / (1 + .42 * np.maximum(C, 0))                    # hautes lumieres tenues
    C = np.clip(C * 1.30, 0, 1) ** (1 / 2.05)
    C = pinceau_(C, 2, .80)
    P = np.zeros((H_, W), np.float32)                       # braises et poussieres
    Pf = np.zeros((H_, W), np.float32)
    for i in range(170):
        if i < 105:
            h = g.random() ** 1.3
            qx, qy, r = R["feu"][0] + g.normal() * (26 + 210 * h) + 60 * h, R["feu"][1] + 20 + 560 * h, .8 + 2.2 * g.random() ** 3
        else:
            qx, qy, r = g.uniform(0, W), g.uniform(0, H_ * .75), .7 + 3.0 * g.random() ** 4
        i0, j0, k = int(qy), int(qx), int(r * 5 + 3)
        if not (0 <= i0 < H_ and 0 <= j0 < W):
            continue
        s_ = np.s_[max(0, i0 - k):i0 + k + 1, max(0, j0 - k):j0 + k + 1]
        (Pf if i < 105 else P)[s_] += np.exp(-(((x[s_] - qx) - .35 * (y[s_] - qy)) ** 2 + ((y[s_] - qy) / 1.5) ** 2) / r ** 2) * g.uniform(.4, 1)
    C = 1 - (1 - C) * (1 - np.clip((Pf + flou(Pf, 5) * 1.8)[..., None] * np.array((1.0, .55, .16)), 0, 1)) * (1 - np.clip((P + flou(P, 5) * 1.5)[..., None] * np.array((.85, .62, 1.0)), 0, 1) * .8)
    m = C.mean(-1, keepdims=True)
    C = np.clip(m + (C - m) * 1.18, 0, 1)
    C = C + (C - flou(C, 1.3)) * .45
    C = C + (C - .42) * .16 * (1 - np.abs(2 * C - 1))
    vi = np.clip(np.abs(u - .5) * 2, 0, 1) ** 2.6 * .42
    bas = sstep(.30, .0, v) * .72                           # le bas s'eteint sous le texte
    C = C * (1 - vi)[..., None]
    C = C * (1 - bas)[..., None] + np.array((.030, .022, .060)) * bas[..., None]
    C += .008 * b(2, 9, 2)[..., None]
    save_png("T_UI_Carte5", np.concatenate([np.clip(C, 0, 1), np.ones((H_, W, 1))], 2).astype(np.float32), folder=OUT)
    log("affiche", C.shape, "clarte %.2f" % C.mean())


# ------------------------------------------------------------------ armures
buste = LD.buste


bords_buste = LD.bords_buste


PLAT = {"cuivre": (.34, .27, .24), "fer": (.36, .39, .46), "lune": (.36, .46, .66), "etoile": (.50, .47, .46), "pierre": (.16, .16, .18)}      # ambiance des lames vues de face


# @@SUITE

# ================================================================== Lancement
if __name__ == "__main__":
    for quoi in sys.argv[sys.argv.index("--") + 1:]:
        for n in (LOTS[quoi] if quoi in LOTS else quoi.split(",")):
            f = TERRES.get(n)
            if not f:
                log("sans dessin", n)
                continue
            try:
                f()
            except Exception:
                import traceback
                traceback.print_exc()
                log("Error", n)
    log("FINI")
