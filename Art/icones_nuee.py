"""Icones peintes de l'Epreuve « La Nuee » : 84 icones (T_UI_E_<cle>.png) et huit pictogrammes (T_UI_GE*.png).

Meme chaine que icones_objets.py : sujet sculpte et rendu en 3D (Cycles, fond transparent), puis peint par-dessus en 2D (256 x 256, plein cadre, sans bord).
Lancer : pool.ps1 -Max 1 -Timeout 900 'icones_nuee:a_couteaux,a_onde'      (l'affiche et les vignettes de terrain sont dans icones_nuee2.py)
Sans Blender : python Art/icones_nuee.py planche | signes | a_couteaux,a_onde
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
FAMILLES = {"a": "Armes de la Nuee", "e": "Evoluees", "s": "Armes de classe", "v": "Classe evoluees", "p": "Passifs", "k": "Pactes", "u": "Atelier", "b": "Faveurs"}


def cles():
    t = open(os.path.join(ICI, "EPREUVES_ICONES.md"), encoding="utf-8").read()
    return [k for k in re.findall(r"^\s*[-*|]+\s*`(\w+)`", t, re.M) if re.match(r"[aesvpkub]_", k)]


# ================================================================== Planche (numpy seul)
def lis_png(f, alpha=False):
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
    assert not A[:, 0].any(), "filtre png"
    A = A[:, 1:].reshape(h, w, n_).astype(np.float32) / 255
    return A if alpha else A[..., :3]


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


def planche(noms, sortie, cols=5, g=256, petits=True):
    """Chaque icone en grand, puis a 66 et 40 pixels dessous. Un nom qui commence par « = » designe une icone deja en jeu (=I25)."""
    H_ = g + (78 if petits else 6)
    F = np.full((-(-len(noms) // cols) * H_ + 6, cols * (g + 6) + 6, 3), .045, np.float32)
    for k, n in enumerate(noms):
        f = os.path.join(SORTIE, "T_UI_%s.png" % (n[1:] if n[0] == "=" else "E_" + n))
        A = lis_png(f) if os.path.exists(f) else np.full((256, 256, 3), .12, np.float32)
        y, x = 6 + k // cols * H_, 6 + k % cols * (g + 6)
        F[y:y + g, x:x + g] = A if g == A.shape[0] else petit(A, g)
        if petits:
            F[y + g + 4:y + g + 70, x + 20:x + 86] = petit(A, 66)
            F[y + g + 17:y + g + 57, x + 106:x + 146] = petit(A, 40)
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


def courbe2(P, n=60):
    """Contour ferme lisse (Catmull-Rom)."""
    P = np.asarray(P, float)
    m = len(P)
    o = []
    for i in range(m):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for t in np.linspace(0, 1, max(2, n // m), endpoint=False):
            o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(q) for q in o]


def signes_n():
    """Huit pictogrammes de la Nuee, blancs sur transparent, 96 x 96, meme facture que ceux des Terres (U vers la droite, V vers le bas)."""
    n, z = 96, 6
    c = (np.arange(n * z) + .5) / (n * z) * 2 - 1
    U, V = np.meshgrid(c.astype(np.float32), c.astype(np.float32))
    R = np.hypot(U, V)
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

    def el(a, b, rx, ry, A=U, B=V):
        return (np.hypot((A - a) / rx, (B - b) / ry) - 1) * min(rx, ry)

    def lo(a, b, rx, ry, A=U, B=V):
        return (np.abs(A - a) / rx + np.abs(B - b) / ry - 1) * (rx * ry / math.hypot(rx, ry))

    def seg(P, w, A=U, B=V):
        d = np.full(A.shape, 9., np.float32)
        for (ax, ay), (bx_, by) in zip(P[:-1], P[1:]):
            ex, ey = bx_ - ax, by - ay
            t = np.clip(((A - ax) * ex + (B - ay) * ey) / (ex * ex + ey * ey), 0, 1)
            d = np.minimum(d, np.hypot(A - ax - t * ex, B - ay - t * ey))
        return d - w / 2
    # fil : bobine, tours de fil en biais, un brin qui s'echappe
    joue = lambda s: un(pg([(-.62, s * .90), (.62, s * .90), (.62, s * .72), (.44, s * .56), (-.44, s * .56), (-.62, s * .72)]))
    corps = pg([(-.46, -.47), (.46, -.47), (.56, 0), (.46, .47), (-.46, .47), (-.56, 0)])
    tours_ = [seg([(-.8, y + .10), (.8, y - .10)], .075) for y in (-.28, -.02, .24)]
    a_ = np.linspace(0, 1, 24)
    brin = seg([(.42 + .50 * q ** .8, .36 - .80 * q ** 1.6 + .07 * math.sin(q * 5)) for q in a_], .10)
    fil = un(joue(-1), joue(1), ot(corps, *tours_), ot(brin, corps - .06))

    # duo : deux heaumes a fente, l'un devant l'autre
    def heaume(x, y, k):
        A, B = (U - x) / k, (V - y) / k
        c_ = un(np.maximum(ro(0, -.10, .56, A, B), B + .10), pg([(-.56, -.12), (.56, -.12), (.50, .46), (.24, .74), (-.24, .74), (-.50, .46)], A, B))
        fente = un(pg([(-.40, -.10), (.40, -.10), (.30, .08), (.075, .10), (.06, .60), (-.06, .60), (-.075, .10), (-.30, .08)], A, B))
        cret = pg([(-.09, -.60), (0, -.96), (.09, -.60)], A, B)
        return un(c_, cret) * k, fente * k
    (a, fa), (b, fb) = heaume(.40, -.14, .80), heaume(-.30, .12, 1.0)
    duo = un(ot(b, fb), ot(ot(a, fa), b - .085))
    # crane
    boite = un(el(0, -.22, .80, .68), bx(0, .30, .50, .40, .12))
    dents = [bx(x, .66, .032, .18) for x in (-.24, 0., .24)]
    crane = ot(boite, el(-.33, -.08, .215, .24, *tour(-8, 0, 0)), el(.33, -.08, .215, .24, *tour(8, 0, 0)), pg([(0, .14), (.10, .36), (-.10, .36)]), *dents)
    # temps : sablier
    cadre = un(bx(0, -.86, .62, .10, .04), bx(0, .86, .62, .10, .04))
    verre = pg([(-.48, -.78), (.48, -.78), (.44, -.42), (.09, 0), (.44, .42), (.48, .78), (-.48, .78), (-.44, .42), (-.09, 0), (-.44, -.42)])
    dedans = verre + .095
    haut = np.maximum(dedans + .045, -(V + .42))
    bas = np.maximum(dedans + .045, .36 + np.abs(U) * .55 - V)
    temps = un(cadre, ot(verre, dedans), np.maximum(haut, V + .06), bas, bx(0, .16, .030, .26))
    # piece trouee
    piece = ot(R - .90, np.abs(R - .68) - .042, bx(0, 0, .265, .265, .03, *tour(45)))
    # cible : viseur
    cible = un(np.abs(R - .60) - .085, ro(0, 0, .135), *[bx(.80, 0, .17, .07, .0, *tour(a_)) for a_ in (0, 90, 180, 270)])
    cible = un(cible, *[bx(.40, 0, .12, .035, 0, *tour(a_)) for a_ in (0, 90, 180, 270)])
    # de : une face penchee, cinq points
    A, B = tour(-14)
    de = ot(bx(0, 0, .74, .74, .17, A, B), *[ro(x, y, .145, A, B) for x, y in ((-.38, -.38), (.38, .38), (-.38, .38), (.38, -.38), (0, 0))])
    # flamme : grande langue, coeur evide
    ext = courbe2([(.04, -.96), (.20, -.56), (.52, -.22), (.66, .22), (.56, .64), (.22, .92), (-.22, .92), (-.56, .66), (-.66, .24), (-.56, -.12), (-.38, -.36), (-.30, -.02), (-.16, -.10), (-.10, -.52)], 220)
    int_ = courbe2([(.06, .02), (.24, .32), (.29, .58), (.14, .82), (-.12, .82), (-.28, .60), (-.20, .38), (-.08, .48), (-.02, .26)], 160)
    flamme = ot(pg(ext), pg(int_))
    D = {"Fil": fil, "Duo": duo, "Crane": crane, "Temps": temps, "Piece": piece, "Cible": cible, "De": de, "Flamme": flamme}
    F = []
    for k, d in D.items():
        j, i = np.where((d < 0).any(1))[0], np.where((d < 0).any(0))[0]
        d = np.roll(d, ((n * z - 1 - j[0] - j[-1]) // 2, (n * z - 1 - i[0] - i[-1]) // 2), (0, 1))
        a = np.clip(.5 - d * n * z / 2, 0, 1).reshape(n, z, n, z).mean((1, 3))
        ecris_png(os.path.join(SORTIE, "T_UI_GE%s.png" % k), np.concatenate([np.ones((n, n, 3)), a[..., None]], 2))
        F.append(a)
        print("signe", k, "%.2f" % a.mean(), i[-1] - i[0], j[-1] - j[0])
    F.append(lis_png(os.path.join(SORTIE, "T_UI_GTFaim.png"), True)[..., 3])       # temoin
    G = np.full((2 * 260 + 10, 5 * 280 + 10, 3), (.05, .06, .09), np.float32)
    for q, a in enumerate(F):
        y, x = 10 + q // 5 * 260, 10 + q % 5 * 280
        for w, dx, dy in ((192, 0, 0), (48, 205, 10), (24, 217, 80)):
            b = np.kron(a, np.ones((2, 2)))[..., None] if w == 192 else petit(a[..., None], w)
            G[y + dy:y + dy + w, x + dx:x + dx + w] += b * (np.array((.92, .84, .66)) - G[y + dy:y + dy + w, x + dx:x + dx + w])
    ecris_png(os.path.join(SORTIE, "preview", "nuee_signes.png"), G)


if __name__ == "__main__" and "--" not in sys.argv:
    for q in sys.argv[1:]:
        if q == "signes":
            signes_n()
            continue
        if q == "cles":
            print(len(cles()), " ".join(cles()))
        elif q == "manque":
            print([k for k in cles() if not os.path.exists(os.path.join(SORTIE, "T_UI_E_%s.png" % k))])
        elif q == "planche":
            planche(cles(), "planche_icones_nuee", 11, 170, False)
        else:
            planche(q.split(","), "nuee_vue", 5)
    sys.exit()

import icones_lotA as LA                                                                # noqa: E402
import icones_lotB as LB                                                                # noqa: E402
import icones_lotC as LC                                                                # noqa: E402
import icones_lotD as LD                                                                # noqa: E402
import icones_terres as TT                                                              # noqa: E402
from icones_lotA import *                                                               # noqa: E402,F403
from icones_lotD import argente, bague_plate, dore, etoffe_, ferre, grav, lumi, matiere, pierre_, vers      # noqa: E402
from icones_terres import au_sol, corde, enchaine, modele, peint_, repere, tours        # noqa: E402
from sdf import bead, box, ell, limb, mir, plate, smax, smin                            # noqa: E402
from units import hairs, horn                                                           # noqa: E402

cuir_ = getattr(LD, "cuir\u00e9")
rg = np.random.default_rng
DESSINS = {}
VIOLET, OR_J = (.46, .20, .95), (1.0, .66, .20)


def cle(*noms):
    """Range une fonction de dessin sous sa cle."""
    def f(g):
        for n in noms:
            DESSINS[n] = g if len(noms) == 1 else (lambda n=n: g(n))
        return g
    return f


# ================================================================== Bibliotheque
def P_(nom, o, c, seed=0, **k):
    """Eclaire, photographie, peint et signe une icone de la Nuee."""
    return LA.peindre("E_" + nom, o, c, seed, **k)


def riches():
    """Matieres des armes evoluees : or chaud, or sombre, acier violet, gemme violette, lumieres."""
    dore("or_")
    dore("or_s", (.300, .140, .040), .36, lo=.45, hi=1.8)
    acier("acier_v", (.180, .130, .330), .26, lo=.30, hi=2.3, edge=2.2)
    acier("nuit", (.045, .034, .085), .34, .30, 3.0, edge=2.4)
    gemme("vio", (.050, .004, .220), (.40, .070, 1.0), (.90, .66, 1), 2.4, .07, .05, .5)
    lumi("vif", (.70, .34, 1.0), 6.0)
    lumi("vif_or", (1.0, .62, .16), 6.0)


def EV_(nom, o, seed=0, c=VIOLET, ray=1.0, foyer=(0, .05), av=None, ap=None, braises=36, disque_=.95, **k):
    """Arme evoluee : nuit violette, soleil d'or derriere l'arme, lisere or a gauche et violet a droite."""
    def av_(T):
        halo(T, foyer, disque_, (.95, .50, .10), .62, 1.7)
        halo(T, foyer, disque_ * .45, (1.5, .95, .28), .50, 1.5)
        if ray:
            rayons(T, foyer, (1.8, 1.05, .26), ray, seed + 5, 5, 1.35)
        if av:
            av(T)

    def ap_(T):
        if ap:
            ap(T)
        if braises:
            etincelles(T, braises, foyer, 1.5, OR_J, seed + 2, None, .5, .0052, .05, 2.2, .45)
    k = {**dict(cle=(1, .93, .80), kc=3.5, g=(1, .66, .22), kg=9, d=(.62, .30, 1), kd=10, amb=(.12, .085, .19), k=1.9, expo=1.38, sat=1.18), **k}
    return P_(nom, o, c, seed, foyer=foyer, av=av_, ap=ap_, **k)


def smooth(o):
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    return o


def masque(obs, spp=8):
    """Couverture et normales seulement (sans la couleur)."""
    s = bpy.context.scene
    cache = [q for q in s.objects if q.type == "MESH" and q not in obs and not q.hide_render]
    for q in cache:
        q.hide_render = True
    k = Nodes("normales_m")
    g, v = k.n("NewGeometry"), k.n("VectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="CAMERA")
    k.l(g.outputs["Normal"], v.inputs[0])
    m = k.n("VectorMath", operation="MULTIPLY_ADD")
    k.l(v.outputs[0], m.inputs[0])
    m.inputs[1].default_value = m.inputs[2].default_value = (.5, .5, .5)
    e, o = k.n("Emission"), k.n("OutputMaterial")
    k.l(m.outputs[0], e.inputs[0])
    k.l(e.outputs[0], o.inputs[0])
    vl = bpy.context.view_layer
    vl.material_override = k.m
    N = OB.IC._rendu(spp, False)
    vl.material_override = None
    for q in cache:
        q.hide_render = False
    im = Img()
    im.a = np.clip(N[..., 3], 0, 1)
    n = N[..., :3] / np.maximum(N[..., 3:4], 1e-3) * 2 - 1
    im.N = n / (np.linalg.norm(n, axis=2)[..., None] + 1e-5)
    return im


def table_(z=0.0, seed=0, a=0.0, c=(.062, .034, .022), l=26.0, n=13, y0=-110.0, loc=(0, 0, 0)):
    """Dessus d'etabli : madriers sombres, uses, griffes."""
    matiere("etabli", c, .58, lo=.40, hi=2.0, trame=(.07, 1.2, 1.2), ech=.12, relief=1.0, ech_r=.8, creux=.96, ao=7, clair=tuple(np.asarray(c) * 4.2 + .02), sombre=(.006, .004, .004), vernis=.12, tint=.6, ar=1.3)
    g = rg(seed + 40)
    o = []
    for i in range(n):
        k = block(330, l - .9, 9, 300 + seed * 17 + i, M["etabli"], 30, .8)
        P = getV(k)
        P[:, 2] += .5 * np.sin(P[:, 0] * .03 + i * 1.7) + g.normal() * .5 - 9
        P[:, 0] += g.uniform(-60, 60)
        P[:, 1] += y0 + i * l
        setV(k, P)
        o.append(k)
    return tr(o, ((0, 0, z), (0, 0, a), 1.0), (loc, (0, 0, 0), 1.0))


def ETABLI_(nom, o, seed=0, a=24.0, z=0.0, coul=(1.0, .62, .30), foyer=(0, 0), av=None, ap=None, r=.95, fondk=1.25, lg=(1.3, 1.0, .62), ld=(.55, .80, 1.25), expo=1.45, detail=1.1, spp=72, planches=None, vrai=False,
            cle=(1, .90, .74), kc=3.6, g=(1, .62, .30), kg=5, d=(.45, .66, 1), kd=6, amb=(.105, .105, .13), sat=1.14, ombre=.35, ch=None, **kf):
    """Passif : objet d'etabli pose sur du bois sombre ; la lampe eclaire le milieu de la table."""
    t = planches if planches is not None else table_(z, seed, a)
    lumiere(cle, kc, g, kg, d, kd, amb)
    it = photo(o + t, spp)
    if vrai:
        im = photo_v(o, spp)
        im.C = np.where(im.a[..., None] > .97, it.C, im.C)
    else:
        im = masque(o)
        im.C = it.C
    T = Toile()
    q = np.hypot(X - foyer[0], (Y - foyer[1]) * 1.05)
    B_ = it.C * it.a[..., None]
    l = B_.mean(2)[..., None]
    B_ = (l + (B_ - l) * 1.25) * fondk
    B_ = B_ * (np.asarray(coul) * 1.35 * np.exp(-(q / r) ** 2.2)[..., None] + np.array((.13, .16, .24)))
    T.C = pinceau(B_.astype(np.float32), 4, 6, .8)
    if av:
        av(T)
    sujet(T, im, lg, ld, expo, ombre, detail, .85, .85, 1.0, sat)
    if ap:
        ap(T)
    fini(T, "E_" + nom, **kf)
    return im


def TOILE_(T, seed=0, c=(.10, .34, .36), fil=(1.0, .62, .22), ang=62.0, dec=.0, foyer=(0, .05), k=1.0, points=True, r=1.0):
    """Fond de couturiere : etoffe sombre aux plis larges, une couture a gros points de fil."""
    c = np.asarray(c, float) / max(c)
    a = math.radians(ang)
    u, w = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
    n = bruit(u * .9, w * 2.2, 4, seed)
    pl = .5 + .5 * np.sin(w * 6.0 + 2.2 * n + .8 * np.sin(u * 2 + seed))
    tr_ = 1 + .10 * np.sin((X + Y) * 150) * np.sin((X - Y) * 150)
    q = np.exp(-(np.hypot(X - foyer[0], Y - foyer[1]) / r) ** 1.8)
    v = (.10 + .55 * pl ** 1.6 + .30 * np.clip(n, -.5, .5)) * (.10 + 1.0 * q)
    T.C = pinceau(((c * .33 * k + .012) * (v * tr_)[..., None] + np.array((.004, .005, .010))).astype(np.float32), 3, 6, .7)
    if points:
        e = w - dec - .05 * np.sin(u * 3 + seed)
        T.assombrit(.75 * np.exp(-(e / .012) ** 2) + .35 * np.exp(-(e / .05) ** 2))
        for i in range(-9, 10):
            m = np.array((math.cos(a), math.sin(a))) * (i * .17 + .03) + np.array((-math.sin(a), math.cos(a))) * (dec + .05 * math.sin((i * .17 + .03) * 3 + seed))
            d = np.array((math.cos(a + 1.15), math.sin(a + 1.15))) * .068
            I, _, _ = trait([m - d, m + d], [.013, .013], 4)
            f = float(.35 + .8 * np.exp(-(np.hypot(*(m - foyer)) / r) ** 2))
            T.assombrit(np.exp(-(np.clip(1 - I, 0, 9) / 1.1) ** 2) * .5)
            T.couvre(np.asarray(fil) * (.55 * f * (.35 + .75 * np.clip(I, 0, 1) ** .6))[..., None], sstep(0, .25, I))


def COUSU_(nom, o, seed=0, c=(.10, .34, .36), fil=(1.0, .62, .22), ang=62.0, dec=.35, foyer=(0, .05), av=None, ap=None, k=1.0, lg=(1.5, 1.05, .55), ld=(.7, 1.1, 1.6), expo=1.45, ombre=.95, detail=1.1, spp=64, vrai=False,
           cle=(1, .95, .86), kc=3.5, g=(1, .70, .40), kg=7, d=(.55, .80, 1), kd=7, amb=(.115, .12, .14), sat=1.14, points=True, dc=(-.45, -.62, .70), **kf):
    """Atelier : objet de couturiere sur une etoffe sombre cousue a gros points."""
    lumiere(cle, kc, g, kg, d, kd, amb, dc=dc)
    im = (photo_v if vrai else photo)(o, spp)
    T = Toile()
    TOILE_(T, seed, c, fil, ang, dec, foyer, k, points)
    if av:
        av(T)
    sujet(T, im, lg, ld, expo, ombre, detail, 1, 1, 1.0, sat)
    if ap:
        ap(T)
    fini(T, "E_" + nom, **kf)
    return im


def PACTE_(nom, o, seed=0, foyer=(0, .05), av=None, ap=None, k=1.25, genre="spirale", **kw):
    """Pacte : rouge et noir."""
    def av_(T):
        fond(T, (.006, .002, .004), (.036, .003, .006), (.36, .012, .011), foyer, k, .80, seed, genre, brosse=6)
        T.C *= (1 - .50 * sstep(.0, -1.1, Y))[..., None]
        if av:
            av(T)
    kw = {**dict(cle=(1, .88, .82), kc=3.4, g=(1, .10, .06), kg=11, d=(1, .22, .14), kd=9, amb=(.085, .055, .065), lg=(2.6, .30, .16), ld=(2.2, .42, .26), expo=1.45), **kw}
    return P_(nom, o, (1.0, .06, .05), seed, foyer=foyer, av=av_, ap=ap, **kw)


# ------------------------------------------------------------------ mains
DOIGTS = (((-9.6, 10.0), (9.5, 6.4, 5.4), 3.4), ((-3.4, 12.6), (12.4, 8.2, 6.4), 3.9), ((3.0, 13.0), (13.4, 9.0, 6.6), 4.05), ((9.2, 11.6), (11.8, 7.8, 6.2), 3.95))


def main_(v, flex=((8, 12, 10),) * 4, ecart=(-15, -5, 4, 13), pouce=((8, -2, -6), (15.5, -5, 0), (21, -8, 7.5), (24, -10, 15)), avant=((0, 0, -8), (1, 1.5, -30), (2, 3, -62)), ra=(8.4, 7.8, 11.4), g=1.0, l=1.0, k=1.7, plis=.40):
    """Main droite en volume, paume vers -Y (vers nous), doigts vers +Z, pouce vers +X. flex : pliure de chaque phalange, de l'auriculaire a l'index. Rend les articulations."""
    v.add(box((0, 0, 2), (11.6, 4.8, 11.8), 4.4))
    v.add(limb(list(avant), ra, 18, ((0, 1, 0), .82)), 5)
    v.add(ell((8.0, -2.8, -4), (5.9, 5.0, 8.8), rot(0, 18, 0)), 3.5)
    v.add(ell((-7.8, -2.4, -3), (4.8, 4.3, 8.6)), 3.5)
    J = []
    for i, ((x, z), L_, r) in enumerate(DOIGTS):
        a, r = math.radians(ecart[i]), r * g
        u, p, f = np.array((math.sin(a), 0, math.cos(a))), np.array((x, 0., z)), 0.0
        q = [p]
        for s in range(3):
            f += math.radians(flex[i][s])
            p = p + (u * math.cos(f) + np.array((0, -1., 0)) * math.sin(f)) * L_[s] * l
            q.append(p)
        v.add(ell(q[0] + (0, 1.4, 0), (r * 1.02, r * .95, r * .98)), 2.6)
        for s in range(3):
            v.add(limb([q[s], q[s + 1]], [r * (1, .95, .87)[s], r * (.92, .85, .64)[s]], 2), k if s == 0 else .9)
            if s:
                v.add(ell(q[s], (r * (1.0, .99, .90)[s],) * 3), 1.0)
        J.append(np.array(q))
    if pouce is not None:
        q = np.asarray(pouce, float)
        for s in range(3):
            v.add(limb([q[s], q[s + 1]], [(5.2, 4.6, 4.2)[s] * g, (4.4, 4.0, 2.5)[s] * g], 2), 3.0 if s == 0 else 1.0)
        J.append(q)
    if plis:                                                # plis aux articulations
        for q in J:
            for s in (1, 2):
                t = q[s + 1] - q[s - 1]
                t = t / (np.linalg.norm(t) + 1e-6)
                sl = v._sl((None, q[s] - 7, q[s] + 7), 0)
                x, y, z = v.X[sl[0]] - q[s][0], v.Y[:, sl[1]] - q[s][1], v.Z[:, :, sl[2]] - q[s][2]
                w = x * t[0] + y * t[1] + z * t[2]
                v.D[sl] += (plis * np.exp(-((x * x + y * y + z * z) / 36) ** 2) * np.cos(np.clip(w / .95, -7.8, 7.8)) * np.exp(-(w / 3.0) ** 2)).astype(np.float32)
    return J


POING = dict(flex=((84, 96, 62), (86, 98, 62), (86, 98, 62), (84, 96, 60)), ecart=(-3, -1, 1, 3), pouce=((8, -3, -7), (15, -8, 0), (10, -15.5, 5.5), (-1, -17.5, 4.5)))


def vmain(lo=(-34, -34, -70), hi=(36, 20, 52), pas=.6):
    return Vol(lo, hi, pas)


def grain_(v, e, a, seed=0, o=3):
    return bruit_v(v, e, a, seed, o)


def eclair(T, pts, coul, w=.010, seed=0, amp=.10, k=1.0, branches=3, coeur=(1, 1, 1)):
    """Eclair qui suit une ligne de points."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        foudre(T, a, b, coul, w, seed + i * 7, branches, amp, k, coeur)


def clone(o, *poses):
    """Copie d'un groupe d'objets, puis poses."""
    return tr([copy(q) for q in o], *poses)


def traine(T, p, q, w, coul, k=1.0, n=3, seed=0, ouv=.05):
    """Sillage de vitesse : filets effiles de p (queue) a q (tete)."""
    g = rg(seed)
    p, q = np.asarray(p, float), np.asarray(q, float)
    u = (q - p) / np.linalg.norm(q - p)
    m = np.array((-u[1], u[0]))
    I, t, _ = trait([p, (p + q) / 2, q], [.002, w * .7, w], 12)
    T.ajoute(np.clip(I, 0, 1) ** 1.4 * t ** 1.4 * .55 * k, coul)
    for i in range(n):
        d = m * g.normal() * ouv
        a = p + (q - p) * g.uniform(0, .45) + d
        I, t, _ = trait([a, q + d * .6], [.001, w * g.uniform(.10, .30)], 8)
        T.ajoute(np.clip(I, 0, 1) * t * .9 * k, np.asarray(coul) * 1.25)

# ================================================================== Armes de la Nuee
def couteau_(lam="acier_c", gaine="cuir_n", met="fer_", gem=None):
    """Couteau de lancer, pointe vers +Z : feuille d'acier, soie gainee, anneau."""
    L, P, N, a, b = LA.lamx([(0, 4), (0, 26), (0, 50), (0, 70)], [4.6, 7.4, 8.0, 5.2, .1], [4.6, 7.4, 8.0, 5.2, .1], [2.0, 1.9, 1.4, .1], lam, 60, True, ((.33, 1, .10, .02), (.58, -1, .12, .02)))
    o = [L, manche(-24, 4, 2.9, gaine, 90, 1.0, .20, 1.25), bague(4, 4.4, 1.8, met), bague(-24, 3.8, 1.4, met)]
    o.append(rond(5.4, 1.7, met, (0, 0, -31), n=40, seg=10))
    if gem:
        o.append(boule((0, -1.6, 12), (2.4, 1.6, 4.0), gem, 3))
    return o


@cle("a_couteaux")
def a_couteaux():
    """Trois couteaux de lancer partent en eventail."""
    base()
    acier("acier_c", (.330, .350, .390), .26, .34, 1.9, edge=2.4)
    ferre("fer_")
    cuir_("cuir_n", (.120, .020, .016))
    o, B_ = [], []
    for i, (a, d, y) in enumerate(((8, 14, 6), (43, 22, -8), (78, 12, 3))):
        s = .80 if i == 1 else .74
        u = np.array((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
        T1 = ((0, 0, 0), (0, 0, (24, -18, 20)[i]), s)
        T2 = (tuple(np.array((-33, y, -33)) + u * (24 + d)), (0, a, 0), 1.0)
        o += tr(couteau_(), T1, T2)
        B_.append((place_pts(np.array([(0., 0, -36)]), T1, T2)[0], place_pts(np.array([(0., 0, 70)]), T1, T2)[0]))
    vue(52, 30)
    Q = [proj(np.array(q)) for q in B_]
    p0 = np.array((-1.02, -1.02))
    turq = (.10, 1.25, 1.15)

    def av(T):
        halo(T, (-.55, -.55), .75, (.05, .60, .58), .7, 1.5)
        for i, (a, b) in enumerate(Q):
            traine(T, p0 + (a - p0) * .1, a + (b - a) * .45, .17, turq, 1.1, 6, 3 + i, .07)

    def ap(T):
        for i, (a, b) in enumerate(Q):
            LB.eclat(T, b - (b - a) * .02, .045, (1.8, 2.8, 2.8), .9, .17, 30 * i)
        etincelles(T, 26, p0, 2.2, (.2, 1, .95), 5, 45, .35, .0055, .10, 2.4, .3)
    P_("a_couteaux", o, (.10, .72, .72), 11, g=(.25, .95, 1), kg=8, d=(1, .80, .55), kd=6, k=1.5, foyer=(-.25, -.25), av=av, ap=ap)


def cloche_(R, h, mat, battant="fer_", seed=0, frise=True, joug=True):
    """Cloche, bouche en bas a z = 0 ; rend les pieces (corps d'abord)."""
    pr = [(R * 1.02, 0), (R * 1.06, h * .02), (R * 1.00, h * .07), (R * .86, h * .20), (R * .74, h * .40), (R * .67, h * .62), (R * .60, h * .80), (R * .42, h * .93), (R * .16, h * .985), (.01, h)]
    q = spline([(a, b, 0) for a, b in pr], 60)[:, :2]
    ext = [(max(.01, a), b) for a, b in q]
    inn = [(max(.01, a * .90 - .3), max(b * .94, .4)) for a, b in q[:-6]][::-1]
    c = lathe(inn + ext, 110, M[mat], cap=False)
    P = getV(c)
    an, r = np.arctan2(P[:, 1], P[:, 0]), np.hypot(P[:, 0], P[:, 1])
    e = .012 * R * fbm(P / (R * .22) + seed, 4, seed)
    if frise:                                               # rinceaux et filets en relief
        for z0, w, n in ((.24, .055, 26), (.70, .05, 18)):
            t = np.abs(P[:, 2] / h - z0) / w
            e = e + (t < 1) * R * .028 * (np.abs(np.sin(an * n / 2 + 2.2 * np.sin(t * 3))) ** 3)
        for z0 in (.17, .31, .64, .76):
            e = e + R * .035 * np.exp(-((P[:, 2] / h - z0) / .010) ** 2)
    setV(c, P * np.stack([1 + e / np.maximum(r, 1), 1 + e / np.maximum(r, 1), np.ones(len(P))], 1))
    o = [c]
    if joug:
        for a in (0, 60, 120):
            t = rond(R * .20, R * .055, mat, (0, 0, h + R * .10), (90, 0, a), n=40, seg=10, ecr=1.25)
            o.append(t)
    if battant:
        o += [tu([(0, 0, h * .80), (0, 0, h * .10)], [R * .045, R * .07], 10, battant, 10), boule((0, 0, -h * .02), (R * .17, R * .17, R * .20), battant, 4)]
    return o


@cle("a_onde")
def a_onde():
    """La cloche de bronze sonne ; l'onde se voit."""
    base()
    matiere("bronze", (.330, .170, .066), .36, 1.0, lo=.38, hi=1.8, clair=(1.0, .72, .34), sombre=(.020, .012, .006), patine=(.050, .190, .150), seuil=.56, creux=.95, ao=8, relief=.35, rayures=.3, ech=.05)
    ferre("fer_")
    o = cloche_(27, 50, "bronze", seed=3)
    tr(o[-2:], ((0, 0, -44), (0, 0, 0), 1), ((0, 0, 44), (0, -13, 0), 1))
    TR = (((0, 0, -30), (0, 0, 20), 1.0), ((0, 0, 0), (-9, 0, 0), 1), ((5, 0, 8), (0, 27, 0), .98))
    tr(o, *TR)
    vue(52, 32)
    point((-10, -8, -26), (.10, .95, .85), 16, 6)
    m, h = pt((0, 0, 0), *TR), pt((0, 0, 50), *TR)
    u = (m - h) / np.linalg.norm(m - h)
    inc = math.degrees(math.atan2(u[1], u[0])) + 90
    t = (.06, 1, .84)

    def onde(T, L):
        for d, R, k in L:
            c = m + u * d
            q = math.radians(inc)
            x, y = X - c[0], Y - c[1]
            x, y = x * math.cos(q) + y * math.sin(q), (-x * math.sin(q) + y * math.cos(q)) / .30
            r = np.hypot(x, y) * (1 + .018 * bruit(X * 5, Y * 5, 3, int(d * 90)))
            I = np.exp(-(np.abs(r - R) / .020) ** 1.3) + .55 * np.exp(-np.maximum(R - r, 0) / .13) * (r < R)
            T.ajoute(rampe(np.clip(I, 0, 1), teinte(t)) * (np.clip(I, 0, 1) * k)[..., None])

    def av(T):
        halo(T, m, .62, (.04, .62, .52), .9, 1.5)
        for R, k in ((.72, .55), (1.00, .42), (1.30, .30)):  # l'air tremble autour du bronze
            q = np.hypot(X - (m + h)[0] / 2, Y - (m + h)[1] / 2)
            T.ajoute(np.exp(-(np.abs(q - R) / .016) ** 1.4) * k * (.5 + .8 * np.clip(bruit(X * 3, Y * 3, 3, 8) + .4, 0, 1)), (.10, 1.1, .95))

    def ap(T):
        onde(T, ((.12, .50, .95), (.36, .80, .80), (.66, 1.15, .60)))
        LB.eclat(T, h + (m - h) * .30 + np.array((-.17, .06)), .05, (2.8, 2.2, 1.4), .6, .14)
        etincelles(T, 26, m, 1.1, (.2, 1, .85), 5, math.degrees(math.atan2(u[1], u[0])), .6, .005, .05, 2.2)
    P_("a_onde", o, (.08, .62, .54), 23, cle=(1, .94, .82), kc=3.9, g=(1, .72, .36), kg=8, d=(.20, .95, .85), kd=11, k=1.5, foyer=tuple(m * .6), av=av, ap=ap, expo=1.55)


@cle("p_hate")
def p_hate():
    """Metronome de bois en marche sur l'etabli."""
    base()
    mk("acajou", (.210, .082, .034), .42, lo=.30, hi=2.2, edge=1.6, streak=(1, 1, .12), bump=.5, scale=.08, cavity=.95, ao=8)
    mk("panneau", (.075, .034, .020), .5, lo=.35, hi=2.2, edge=1.3, streak=(1, 1, .12), bump=.5, scale=.08, cavity=.95, ao=8)
    laiton()
    v = Vol((-28, -24, -2), (28, 24, 76), .5)
    w = np.interp(v.Z, [0, 6, 7, 11, 68, 70], [23, 23, 20.5, 19.0, 8.6, 5.5])
    D = np.maximum(smax(np.abs(v.X) - w, np.abs(v.Y) - w * .84, 1.2), np.maximum(-v.Z, v.Z - 70))
    f = np.maximum(np.maximum(np.abs(v.X) - w + 4.6, 13 - v.Z), np.maximum(v.Z - 63, v.Y + w * .84 - 3.4))      # la fenetre
    D = np.maximum(D, -f) + bruit_v(v, 9, .35, 3)
    o = [v.mesh(D.astype(np.float32), M["acajou"], 60000)]
    o.append(place(relief([(-14.6, 13), (14.6, 13), (5.6, 62.5), (-5.6, 62.5)], .5, "panneau", .8, .5, faces=3000), (0, -7.6, 0), (12.2, 0, 0)))
    y = lambda z: -(np.interp(z, [11, 68], [19.0, 8.6]) * .84 - 2.8)
    for i in range(12):                                     # echelle de laiton
        z = 21 + i * 3.4
        l = 4.2 if i % 3 == 0 else 2.6
        o.append(tu([(-l, y(z) - .5, z), (l, y(z) - .5, z)], [.42, .42], 6, "laiton"))
    for x in (-19, 19):
        for q in (-15, 15):
            o.append(boule((x, q, .5), (3.4, 3.4, 2.6), "laiton", 3))
    o.append(boule((0, 0, 71), (3.6, 3.6, 3.0), "laiton", 3))
    k = [tu([(0, 0, -3), (0, 0, 60)], [.95, .75], 8, "laiton", 8), place(relief([(-5.6, 0), (5.6, 0), (3.6, 9), (-3.6, 9)], 2.0, "laiton", 1.2, .4, base_=1.2, faces=3000), (0, 0, 33)), place(lathe([(2.6, 0), (2.4, 1.6), (.01, 2.2)], 18, M["laiton"]), (0, -1.6, 0), (90, 0, 0))]
    PV = ((0, 0, 0), (-9, 0, 0), 1), ((0, -18.5, 15), (0, 0, 0), 1)
    A_ = 27
    tr(k, ((0, 0, 0), (0, A_, 0), 1), *PV)
    o += k
    TR = (((0, 0, 0), (0, 0, -24), .94), ((0, 0, -34), (0, 0, 0), 1))
    tr(o, *TR)
    t = table_(0, 2, 20, loc=(0, 0, -35.5))
    vue(50, 30, 15)
    p0 = pt((0, 0, 0), *PV, *TR)
    bouts = [pt((0, 0, 60), ((0, 0, 0), (0, a, 0), 1), *PV, *TR) for a in np.linspace(-34, 27, 7)]

    def av(T):
        halo(T, (.0, .25), .75, (.75, .36, .10), .55, 1.6)

    def ap(T):
        for i, b in enumerate(bouts[:-1]):                  # battements passes
            I, q, _ = trait([p0 + (b - p0) * .12, b], [.008, .013], 6)
            T.ajoute(np.clip(I, 0, 1) * (.10 + .10 * i), (2.2, 1.35, .45))
        a0, a1 = [math.degrees(math.atan2(*(b - p0)[::-1])) for b in (bouts[0], bouts[-1])]
        arc(T, p0, float(np.linalg.norm(bouts[-1] - p0)) * 1.01, a0, a1, .16, (1, .62, .18), 1.0, 0, 4, 1.0, 1.0, .75, .7)
        LB.eclat(T, bouts[-1], .035, (2.8, 2.2, 1.2), .8, .12)
    ETABLI_("p_hate", o, 2, planches=t, foyer=(0, -.05), av=av, ap=ap, r=1.05, coul=(1.0, .70, .42))


def coeur_3d(R, h, mat, pas=.5, bosse=.0, seed=3, faces=40000):
    """Coeur bombe, face a nous, large d'environ 2R."""
    P = np.array([(16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) for t in np.linspace(0, 2 * PI, 90, endpoint=False)]) / 16 * R
    v = Vol((-R - 2, -h - 2, -R * 1.12 - 2), (R + 2, h + 2, R * .86 + 2), pas)
    d = poly(v, P)
    q = np.maximum(-d, 0)
    s = h * np.sqrt(np.clip(1 - (1 - np.clip(q / (R * .62), 0, 1)) ** 2.2, 0, 1))
    s = s * (1 - .30 * np.exp(-(v.X / (R * .13)) ** 2) * sstep(-R * .1, R * .7, v.Z))      # le creux entre les lobes
    D = np.maximum(d, np.abs(v.Y) - s) * .8
    if bosse:
        D = D + bruit_v(v, R * .3, bosse, seed)
    return v, D.astype(np.float32), v.mesh(D.astype(np.float32), M[mat], faces)


@cle("k_verre")
def k_verre():
    """Un coeur de verre serre dans un gant noir : il se fend."""
    base()
    mk("gant", (.022, .018, .024), .40, lo=.35, hi=4.2, edge=2.1, scale=.07, bump=.5, bump_scale=.7, ao=8, cavity=.95)
    gemme("coeurv", (.20, .000, .006), (1.0, .020, .028), (1, .42, .34), 2.2, .045, .05, .45)
    lumi("fente", (1.0, .50, .38), 4)
    acier("rivet", (.200, .180, .190), .32)
    v = vmain((-34, -40, -72), (38, 20, 52), .62)
    J = main_(v, flex=((14, 74, 62), (10, 74, 66), (10, 72, 66), (12, 72, 60)), ecart=(-20, -7, 6, 19), pouce=((9, -3, -7), (22, -10, -7), (24, -24, -2), (13, -29, 4)), avant=((0, 0, -8), (-1, 2, -30), (-3, 4, -72)), ra=(9.4, 9.2, 13), g=1.16, l=1.62, k=1.8, plis=.75)
    D = (v.D + grain_(v, 5, .45, 3)).astype(np.float32)
    m = [v.mesh(D, M["gant"], 90000)]
    c0 = np.array((0.5, -13.5, 16.0))
    vc, Dc, cq = coeur_3d(20, 9.0, "coeurv", .5, .5)
    co = [cq]
    r = rg(5)
    pts2 = []
    for a0, l in ((62, 23), (108, 20), (150, 19), (28, 21), (-60, 24), (235, 19), (-15, 15)):       # felures depuis le point de rupture
        P = ligne_brisee((2, 2), (2 + math.cos(math.radians(a0)) * l, 2 + math.sin(math.radians(a0)) * l), int(a0) + 200, .16, 4)
        P = P[(np.abs(P[:, 0]) < 20) & (P[:, 1] > -20) & (P[:, 1] < 17)]
        if len(P) > 4:
            co.append(tu(vc.onto(Dc, [(x, 0, z) for x, z in P], (0, -1, 0), .05, 30), np.linspace(.62, .12, len(P)), 6, "fente"))
    TC = (((0, 0, 0), (0, -6, 0), 1.0), (tuple(c0), (0, 0, 0), 1.0))
    tr(co, *TC)
    ec = LC.eclats(13, (4, -26, 20), 40, 3.6, 7, "coeurv", None, .6, .5)
    TR = (((0, 0, -10), (0, 0, 0), 1.0), ((2, 0, 2), (4, 13, 0), .99))
    tr(m + co + ec, *TR)
    vue(52, 32)
    b = pt((2, -26, 23), *TR)
    point(tuple(place_pts(np.array([c0 + (0, 6, 0)]), *TR)[0]), (1, .06, .05), 26, 6)
    im2 = {}

    def av(T):
        rayons(T, b, (2.0, .12, .09), .55, 5, 6, 1.1)
        halo(T, b, .55, (1.2, .04, .03), .6, 1.5)

    def ap(T):
        halo(T, b, .30, (1.6, .12, .09), .25, 1.5)
        LB.eclat(T, b, .035, (3.0, 1.7, 1.4), .8, .17, 32)
        etincelles(T, 40, b, 1.2, (1, .22, .16), 6, None, .5, .006, .06, 2.4, .35)
    PACTE_("k_verre", m + co + ec, 31, foyer=(0, .12), av=av, ap=ap, genre="rayons")


def meule_(R=24, h=6.5, seed=0, pierre="meule", fer="fer_", rais=8):
    """Meule de pierre, face vers nous : rainures tournantes, oeil carre ferre, cercle de fer."""
    v = Vol((-R - 2, -h - 2, -R - 2), (R + 2, h + 2, R + 2), max(.5, R / 52))
    r, a = np.hypot(v.X, v.Z), np.arctan2(v.Z, v.X)
    D = smax((r - R + bruit_v(v, 9, 1.0, seed + 3)).astype(np.float32), B(v, np.abs(v.Y) - h), 1.8)
    s = (((a + r * .014) * rais / (2 * PI)) % 1 - .5) * 2 * PI / rais * r
    g = np.minimum(np.minimum(np.abs(s), np.abs(s - R * .19)), np.abs(s + R * .19)) - R * .030
    D = np.maximum(D, -np.maximum(np.maximum(g, h - 1.5 - np.abs(v.Y)), np.maximum(R * .30 - r, r - R * .90)))
    D = np.maximum(D, R * .17 - r) + bruit_v(v, 3.2, .55, seed + 7)
    o = [v.mesh(D.astype(np.float32), M[pierre], 50000)]
    c = tr([bague_plate(R + .4, 1.1, h * .52, fer), bague_plate(R * .22, R * .055, h * 1.16, fer)], ((0, 0, 0), (90, 0, 0), 1))
    for i in range(10):
        q = i * PI / 5
        c.append(boule((math.cos(q) * (R + 1.4), 0, math.sin(q) * (R + 1.4)), (1.3, 1.3, 1.3), fer, 2))
    return o + c


@cle("a_meules")
def a_meules():
    """Deux meules enchainees tournoient."""
    base()
    pierre_("meule", (.190, .165, .140), hi=1.9, patine=(.09, .11, .05), seuil=.60)
    ferre("fer_", (.085, .088, .105))
    T1 = ((0, 0, 0), (12, 0, 26), 1.0), ((-19, 4, 19), (0, 0, 0), 1.0)
    T2 = ((0, 0, 0), (-10, 0, -30), .92), ((21, -8, -19), (0, 0, 0), 1.0)
    o = tr(meule_(25, 6.5, 2), *T1) + tr(meule_(25, 6.5, 5), *T2)
    a, b = place_pts(np.array([(0., -8, 0)]), *T1)[0], place_pts(np.array([(0., -8, 0)]), *T2)[0]
    o += chaine([a + (0, 4, 0), a + (4, -7, -1), (4, -22, 16), (12, -26, 4), (4, -26, -8), (10, -26, -18), b + (-3, -7, 2), b + (0, 4, 0)], 3.1, 1.25, "fer_", 3)
    vue(51, 32)
    ca, cb = proj([a])[0], proj([b])[0]
    amb = [(0, (.03, .004, .002)), (.25, (.30, .05, .008)), (.55, (1.0, .26, .03)), (.82, (2.0, .80, .12)), (1, (2.8, 1.8, .60))]

    def av(T):
        arc(T, ca, .60, 150, -120, .22, amb, 1.0, 0, 3, 1.1, 1.3, .9)
        arc(T, cb, .57, -40, -310, .22, amb, 1.0, 0, 7, 1.1, 1.3, .9)

    def ap(T):
        arc(T, ca, .57, 250, 60, .09, amb, 1.0, 0, 5, .8, 1.0, .8)
        arc(T, cb, .54, 70, -120, .09, amb, 1.0, 0, 9, .8, 1.0, .8)
        etincelles(T, 34, cb, 1.2, amb, 4, -60, .6, .006, .10, 2.6, .35)
        etincelles(T, 26, ca, 1.1, amb, 8, 130, .6, .006, .10, 2.6, .35)
    P_("a_meules", o, (.72, .34, .12), 12, g=(1, .60, .25), kg=9, d=(.50, .72, 1), kd=9, k=1.35, av=av, ap=ap, expo=1.6)


def aiguille_(l=118, r=4.6, mat="cuivre_", pas=.42):
    """Aiguille a coudre, pointe vers +Z, chas en bas."""
    v = Vol((-r - 3, -r - 3, -l / 2 - 2), (r + 3, r + 3, l / 2 + 2), pas)
    v.add(limb([(0, 0, -l / 2 + r), (0, 0, -l * .30), (0, 0, l * .05), (0, 0, l / 2)], [r * .72, r, r * .78, .15], 40, ((0, 1, 0), .82)))
    v.sub(limb([(0, 0, -l * .40), (0, 0, -l * .27)], [r * .34, r * .34], 6, ((0, 1, 0), 3.0)), .4)
    D = v.D - .45 * np.exp(-((np.abs(v.Z + l * .335) - l * .095) / 1.2) ** 2)
    return v.mesh((D + bruit_v(v, 5, .18, 3)).astype(np.float32), M[mat], 30000)


@cle("a_eclair")
def a_eclair():
    """L'aiguille de cuivre appelle la foudre."""
    base()
    matiere("cuivre_", (.520, .180, .080), .26, 1.0, lo=.45, hi=1.6, clair=(1.0, .62, .38), sombre=(.030, .008, .006), patine=(.06, .26, .22), seuil=.62, creux=.95, ao=6, relief=.25, rayures=.4, ech=.06)
    roche("roc", (.018, .021, .034))
    o = [aiguille_(118, 6.2)]
    t = np.linspace(0, 1, 260)
    a = t * 2 * PI * 7
    R = np.interp(t, [0, 1], [7.2, 5.9])
    o.append(tu(np.stack([np.cos(a) * R, np.sin(a) * R, -22 + 34 * t], 1), 1.15, 7, "cuivre_"))        # fil de cuivre enroule
    o.append(tu([(6.8, -2, -22), (14, -8, -28), (18, -6, -40), (10, -10, -52)], [.95, .95, .9, .5], 7, "cuivre_", 40))
    TR = (((0, 0, -3), (0, 13, 0), 1.0), ((-2, 0, -7), (0, 0, 0), .90))
    tr(o, *TR)
    s_ = sol(17, "roc", R=(9, 20, 33, 48, 66, 86), N=(5, 9, 14, 19, 24, 28), h=9, leve=9, creux=5)
    pose(s_, (-12, 0, -55))
    vue(54, 34, 8)
    p, b = pt((0, 0, 59), *TR), pt((0, 0, -59), *TR)
    point(tuple(place_pts(np.array([(0., -10, 40)]), *TR)[0]), (.30, .62, 1), 26, 5)
    point((-12, -14, -44), (.30, .62, 1), 18, 6)
    bl = (.25, .60, 1.0)

    def av(T):
        T.ajoute(sstep(-.2, 1.1, Y)[..., None] * np.array((.020, .060, .16)) * (.6 + bruit(X * 2, Y * 3, 4, 5))[..., None])
        halo(T, p, .85, (.10, .38, 1.4), .95, 1.4)
        foudre(T, (-.62, 1.08), p, bl, .017, 5, 5, .13, 1.0, (1, 1, 1))
        for i, q in enumerate(((.95, .72), (.98, .10), (-.96, .22))):
            foudre(T, p, q, bl, .0075, 20 + i, 2, .16, .7)

    def ap(T):
        eclair(T, [p, p + (b - p) * .35 + (.05, 0), p + (b - p) * .66 - (.06, 0), b], bl, .0055, 41, .13, .42, 1)
        LB.eclat(T, p, .060, (1.8, 2.4, 3.0), 1.1, .30, 20)
        halo(T, b, .30, (.25, .75, 2.2), .8, 1.5, .5)
        etincelles(T, 44, p, 1.1, (.45, .75, 1), 5, None, .5, .0055, .07, 2.4, .2)
    P_("a_eclair", o + s_, (.14, .34, .95), 14, g=(.30, .60, 1), kg=9, d=(1, .62, .40), kd=8, k=1.1, foyer=tuple(p * .8), av=av, ap=ap, expo=1.45)


SEMELLE = ([(-13, 5), (-15.5, 20), (-13, 34), (-5, 43), (5, 43), (12, 35), (14, 22), (11.5, 8), (8, 0), (-9, 0)], [(-8, -11), (-10.5, -24), (-9, -36), (0, -41), (9, -36), (10.5, -24), (8, -11), (0, -9)])


def empreinte_(e=1.0, seed=0, a=0.0, c=(0, 0), R=78.0, n=420, mat="sol_b", chaud=None, sup=None):
    """Sol de cendre ou s'enfonce une empreinte de botte ; le fond de l'empreinte braisoie (matiere nacre)."""
    s = np.linspace(-R, R, n)
    U, V = np.meshgrid(s, s)
    q = math.radians(a)
    u, w = ((U - c[0]) * math.cos(q) + (V - c[1]) * math.sin(q)) / e, (-(U - c[0]) * math.sin(q) + (V - c[1]) * math.cos(q)) / e
    d = np.minimum(poly2(courbe2(SEMELLE[0], 90), u.astype(np.float32), w.astype(np.float32)), poly2(courbe2(SEMELLE[1], 80), u.astype(np.float32), w.astype(np.float32))) * e
    d = d + 1.0 * bruit(U / 7, V / 7, 4, seed)
    n1, n2 = bruit(U / 26, V / 26, 5, seed + 1), bruit(U / 7, V / 7, 4, seed + 2)
    cr = np.abs(bruit(U / 9 + .4 * n1, V / 9, 4, seed + 5))
    crampon = sstep(.18, .42, np.abs(((w + .22 * np.abs(u)) / 7.4) % 1 - .5))          # crans de la semelle
    ins = sstep(.8, -1.6, d)
    Z = 4.5 * n1 + .55 * n2 + 3.4 * np.exp(-((d - 2.8) / 2.2) ** 2) - ins * (6.0 + 2.2 * crampon) + ins * 1.2 * sstep(.05, .2, cr)
    g = np.array((.022, .019, .023)) * (1 + 1.1 * n1 + .5 * n2)[..., None]
    g = g * (1 - .6 * np.exp(-((d - 1.0) / 2.0) ** 2))[..., None]
    ch = np.clip(ins * (.30 + .75 * crampon * (.55 + .8 * np.clip(n2 + .4, 0, 1)) - .55 * sstep(.10, .30, cr) + .35 * np.exp(-((d + 2.4) / 1.4) ** 2)), 0, 1)
    ch = np.maximum(ch, np.exp(-(cr / .030) ** 2) * sstep(24, 3, d) * (d > 0) * .75)     # la cendre se fend autour
    if sup is not None:
        ch, Z = sup(U, V, ch, Z)
    F = rampe(ch, chaud or [(0, (.02, .004, .002)), (.25, (.30, .018, .004)), (.55, (.92, .14, .010)), (.80, (1.0, .42, .045)), (1, (1.0, .74, .26))])
    m = sstep(.04, .22, ch)[..., None]
    o = mesh("sol", np.stack([U, V, Z], -1).reshape(-1, 3), [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)], M[mat])
    set_col(o, "peint", np.concatenate([np.clip(g * (1 - m) + F * m, 0, 1), (m * ch[..., None] ** 1.3 * 2.6)], 2).reshape(-1, 4).astype(np.float32))
    return o


@cle("a_braises")
def a_braises():
    """L'empreinte brulante d'une botte dans la cendre."""
    base()
    nacre("sol_b", 1.0, .9)
    o = [empreinte_(1.17, 3, -28, (1, 1))]
    roche("roc", (.050, .044, .050))
    o += cailloux(16, (0, 0, 0), 60, 3.4, 4, "roc")
    for q in o[1:]:
        P = getV(q)
        setV(q, P * (1, 1, 0) + np.stack([0 * P[:, 0], P[:, 2] * 1.0 + 0, P[:, 2] * 0 + (P[:, 2] - P[:, 2].mean()) + 1.0], 1))
    vue(50, 34, 56)
    c = proj([(0, 0, 0)])[0]
    L = [proj([(x, y, -2)])[0] for x, y in ((16, 34), (8, 18), (-4, 8), (22, 24), (-10, -16), (-16, -28), (2, 30), (-8, -30))]

    def av(T):
        T.C[:] = 0

    def ap(T):
        for i, q in enumerate(L):
            feu(T, langues(tuple(q), 90, 2, .27 if i < 4 else .20, .034, .22, 11 + i, .3), FEU, 5 + i, .06, .70, 2.6, .5, .25, .62)
        halo(T, (.05, .05), .75, (1.2, .26, .03), .22, 1.5)
        etincelles(T, 60, (0, -.1), 1.3, FEU, 6, 90, .8, .0055, .05, 2.4, .2)
    P_("a_braises", o, (.70, .25, .10), 15, cle=(.80, .84, 1), kc=1.5, g=(1, .40, .12), kg=2, d=(.5, .65, 1), kd=3, amb=(.05, .05, .07), av=av, ap=ap, ombre=0, expo=1.5)


def croissant_(R=36.0, off=17.0, r2=30.0, h=5.0, mat="lune_", fil_="fil_l", larg=5.0, seed=0, crateres=9, pas=.5):
    """Croissant de lune affute comme un boomerang, ouvert vers +X : corps crible de crateres, tranchant poli."""
    v = Vol((-R - 2, -h - 2, -R - 2), (R * .75, h + 2, R + 2), pas)
    d = np.maximum(np.hypot(v.X, v.Z) - R, r2 - np.hypot(v.X - off, v.Z))
    d = d + .35 * bruit_v(v, 6, 1.0, seed + 1) * (np.abs(v.Y) < 9)
    e = .25 + np.minimum(h, np.maximum(-d, 0) * .50)
    D = np.maximum(d, np.abs(v.Y) - e)
    g = rg(seed + 2)
    for i in range(crateres):
        a = math.radians(g.uniform(115, 245))
        q = (R + off - r2) / 2 + r2 - off
        q = q * g.uniform(.90, 1.06)
        r = g.uniform(1.3, 3.8)
        x, z = math.cos(a) * q, math.sin(a) * q
        for s in (1, -1):
            f = np.sqrt((v.X - x) ** 2 + (v.Y + s * (h + r * .45)) ** 2 + (v.Z - z) ** 2)
            D = smax(D, -(f - r), .5)
    D = (D + bruit_v(v, 4, .30, seed + 5)).astype(np.float32)
    lim = larg + .8 * np.sin(v.Z * .30 + seed)
    return [v.mesh(np.maximum(D, d + lim).astype(np.float32), M[mat], 40000), v.mesh(np.maximum(D + .10, -d - lim).astype(np.float32), M[fil_], 30000)]


@cle("a_lune")
def a_lune():
    """Un croissant de lune affute, lance comme un boomerang."""
    base()
    pierre_("lune_", (.360, .370, .430), hi=1.6, relief=.5)
    acier("fil_l", (.420, .500, .660), .18, .5, 1.6, edge=1.6)
    cuir_("cuir_n", (.050, .026, .034))
    o = croissant_(38, 18, 31, 5.0, seed=4)
    for i in range(9):                                      # prise de cuir au milieu du dos
        a = math.radians(180 - 16 + i * 4)
        c, u = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a)))
        q = np.linspace(0, 2 * PI, 25)
        o.append(tu(c * 25.6 + np.outer(np.cos(q) * 13.2, c) + np.outer(np.sin(q) * 5.4, (0, 1., 0)) + np.outer(np.sin(q * 2) * .4, u), 1.25, 7, "cuir_n"))
    TR = (((9, 0, 0), (0, 0, 0), 1.0), ((0, 0, 0), (16, 0, -24), 1), ((0, 0, 0), (0, -38, 0), 1.06), ((-2, 0, -2), (0, 0, 0), 1))
    tr(o, *TR)
    vue(50, 32)
    c = pt((6, 0, 0), *TR)
    pal = [(0, (.004, .010, .06)), (.28, (.02, .10, .42)), (.58, (.14, .48, 1.4)), (.85, (.70, 1.4, 2.4)), (1, (1.8, 2.4, 3.0))]

    def av(T):
        arc(T, c, .92, -160, 85, .30, pal, .92, 0, 5, .95, 1.2, .9)
        arc(T, c, 1.12, -110, 40, .10, pal, .92, 0, 8, .7, .8, .8)

    def ap(T):
        arc(T, c, .88, 150, 300, .07, pal, .92, 0, 4, .7, 1.0, .75)
        for q in ((-1, 1), (-1, -1)):
            LB.eclat(T, pt((13, 0, q[1] * 35.6), *TR), .05, (2.0, 2.5, 3.0), 1.0, .20, 15)
        LD.poussiere(T, 26, (1.4, 1.9, 2.6), 5)
    P_("a_lune", o, (.18, .34, .85), 16, cle=(.96, .98, 1), kc=3.9, g=(.40, .66, 1), kg=9, d=(.65, .85, 1), kd=9, k=1.3, av=av, ap=ap, expo=1.5)


def ronce_(P, r0, r1, n=26, seed=0, mat="ronce", mate="epine_r", l=(6, 11), k=1.0, tors=3.0):
    """Tige de ronce noueuse et ses epines."""
    P = spline(np.asarray(P, float), 120)
    o = [racine(P[::6], r0, r1, seed, mat, 110, tors)]
    g = rg(seed)
    T_, N, B_ = repere(P)
    for i in range(n):
        j = int((i + .6) / n * 112) + 3
        r = r0 + (r1 - r0) * (j / 119) ** .85
        a = i * 2.4 + g.normal() * .3
        d = N[j] * math.cos(a) + B_[j] * math.sin(a) + (0, -.25, 0)
        e = g.uniform(*l) * (.55 + .45 * r / r0) * k
        o.append(epine(P[j] + d * r * .7, d + T_[j] * .35, e, e * .23, mate, tuple(T_[j] * .25)))
    return o


@cle("a_ronces")
def a_ronces():
    """Ronces noires aux epines rouges : elles fouettent."""
    base()
    matiere("ronce", (.011, .009, .014), .42, lo=.4, hi=3.0, trame=(1, 1, .3), relief=.8, ech_r=.8, creux=.95, ao=6, clair=(.13, .13, .19), vernis=.3, ar=1.4)
    gemme("epine_r", (.35, .002, .004), (1.0, .030, .020), (1, .46, .28), 2.4, .12, .12, .3)
    o = ronce_([(-62, 6, -44), (-30, 0, -40), (4, -6, -22), (24, -12, 6), (14, -14, 34), (-12, -10, 36), (-20, -8, 16), (-6, -14, 4)], 6.6, 1.2, 40, 3, k=1.15)
    o += ronce_([(-50, 14, -66), (-34, 12, -30), (-38, 8, 6), (-24, 6, 34), (6, 8, 50), (34, 4, 44)], 4.8, .6, 30, 8)
    o += ronce_([(10, 12, -66), (22, 6, -38), (42, 2, -20), (46, -2, 8), (34, -6, 24), (24, -10, 18)], 4.6, .6, 28, 12)
    o += ronce_([(-10, -10, -66), (-14, -20, -44), (6, -24, -34), (28, -22, -42), (44, -18, -34)], 3.4, .5, 20, 17, k=.9)
    vue(52, 32)
    c = proj([(2, 0, 14)])[0]

    def av(T):
        halo(T, c, .70, (.75, .03, .03), .55, 1.6)

    def ap(T):
        etincelles(T, 22, c, 1.1, (1, .10, .06), 5, None, .5, .005, .03, 2.0, .3)
        halo(T, c, .45, (1.0, .05, .04), .16, 1.5)
    P_("a_ronces", o, (.20, .34, .36), 17, cle=(.92, .96, 1), kc=3.6, g=(1, .22, .16), kg=8, d=(.55, .85, 1), kd=11, k=1.4, av=av, ap=ap, foyer=(0, .1), expo=1.6)


AILE_H = [(1, 2), (8, 17), (19, 29), (33, 34), (38, 27), (34, 14), (20, 4), (7, 0)]
AILE_B = [(1, -1), (10, 0), (23, -3), (30, -12), (27, -24), (19, -31), (12, -20), (5, -9)]


def papillon_(ouvert=(18, 18), fil_="fil_o", membrane=((.05, .30, .30), (.10, .75, .70)), lu=(.10, .55), corps="fil_o", r=.85, tours_=3, seed=0, leger=False, mat="membrane"):
    """Papillon plie dans du fil : contours et nervures de fil, membrane lumineuse, corps en bobine. Ailes dans le plan XZ, repliees de « ouvert » degres."""
    g = rg(seed)
    o = []
    for s in (1, -1):
        L = []
        for A_ in (AILE_H, AILE_B):
            C = np.array(courbe2(A_, 56))
            n = len(C)
            V = np.array([(0, 0, 0)] + [(x, 0, z) for x, z in C] + [(x * .55, -.6, z * .55) for x, z in C])
            F = [(0, 1 + n + i, 1 + n + (i + 1) % n) for i in range(n)] + [(1 + n + i, 1 + i, 1 + (i + 1) % n, 1 + n + (i + 1) % n) for i in range(n)]
            m = mesh("aile", V, F, M[mat])
            t = np.clip(np.linalg.norm(V, axis=1) / 40, 0, 1)
            c = np.asarray(membrane[0]) + (np.asarray(membrane[1]) - membrane[0]) * t[:, None]
            set_col(m, "peint", np.c_[c, lu[0] + (lu[1] - lu[0]) * t].astype(np.float32))
            L.append(m)
            for k in range(1 if leger else tours_):         # le fil fait plusieurs fois le tour
                Q = C * (1 + .035 * k * g.normal()) + g.normal(size=2) * .7 * k
                Q = np.r_[Q, Q[:1]]
                L.append(tu(np.c_[Q[:, 0], g.normal(size=len(Q)) * .18 * k - .4 * k, Q[:, 1]], r * (1 if k == 0 else .62), 5 if leger else 7, fil_))
            for j in range(0, n, 11 if leger else 7):       # nervures
                if np.linalg.norm(C[j]) > 12:
                    L.append(tu([(0, -.3, 0), (C[j][0] * .5 + g.normal(), -.8, C[j][1] * .5 + g.normal()), (C[j][0], 0, C[j][1])], [r * .7, r * .55, r * .6], 5, fil_, 8))
        if s < 0:
            for q in L:
                setV(q, getV(q) * (-1, 1, 1))
                q.data.flip_normals()
        o += tr(L, ((s * 1.6, 0, 0), (0, 0, 0), 1), ((0, 0, 0), (0, 0, -s * ouvert[0 if s > 0 else 1]), 1))
    if leger:
        o.append(tu([(0, 0, -17), (0, -1, -6), (0, -1, 6), (0, 0, 12)], [.6, 2.4, 2.8, 1.2], 7, corps, 12))
    else:
        o.append(LC.bobine(2.0, 26, 13, 1.15, corps, 3.0))
        place(o[-1], (0, -1.0, -17))
        o += [boule((0, -1.2, 11.5), (3.0, 3.0, 3.2), corps, 3), tu([(0, 0, -17), (0, 0, 10)], [1.6, 2.6], 8, corps, 6)]
    for s in (1, -1):
        o.append(tu([(s * .8, -1.5, 13), (s * 4, -3, 21), (s * 9, -3, 25), (s * 11, -3, 23)], [.55, .45, .4, .7], 5, corps, 14))
    return o


@cle("a_essaim")
def a_essaim():
    """Des papillons plies dans du fil dore quittent leur bobine."""
    base()
    dore("fil_o", (.78, .44, .10), .24, hi=1.3, rayures=0, relief=.1)
    nacre("membrane", 1.2, .5)
    o = []
    for (x, y, z), a, inc, s, ou, sd in (((7, -14, 5), 30, -18, .98, (34, 14), 1), ((-30, 8, 28), -24, 20, .50, (8, 50), 2), ((-29, 0, -28), 14, 10, .56, (52, 16), 3)):
        o += tr(papillon_(ou, seed=sd), ((0, 0, 0), (inc, 0, 0), s), ((x, y, z), (0, a, 0), 1))
    o.append(tu([(-2, -10, -12), (-14, -14, -30), (10, -10, -46), (40, -4, -40), (62, 0, -52)], [.6, .7, .8, .8, .8], 6, "fil_o", 90))
    o.append(tu([(-34, 0, -34), (-46, 0, -46), (-62, 0, -40)], [.5, .6, .6], 6, "fil_o", 40))
    o.append(tu([(-32, 8, 20), (-46, 8, 10), (-64, 8, 18)], [.5, .6, .6], 6, "fil_o", 40))
    vue(52, 32)
    c = proj([(7, -14, 5)])[0]

    def av(T):
        halo(T, c, .80, (.05, .60, .52), .6, 1.6)

    def ap(T):
        LD.poussiere(T, 34, (2.4, 1.6, .5), 7)
        LB.eclat(T, c + (.30, .52), .04, (2.8, 2.2, 1.1), .9, .16)
    P_("a_essaim", o, (.06, .46, .44), 18, cle=(1, .95, .84), kc=4.0, g=(1, .78, .40), kg=9, d=(.40, 1, .90), kd=9, k=1.5, av=av, ap=ap, expo=1.5)


def flocon_(T, c, R, a=0., k=1.0, coul=(1.2, 1.7, 2.6), w=.014):
    """Cristal de neige peint."""
    c = np.asarray(c, float)
    F = np.zeros((S, S), np.float32)
    for i in range(6):
        q = math.radians(a + i * 60)
        u, n = np.array((math.cos(q), math.sin(q))), np.array((-math.sin(q), math.cos(q)))
        L = [((c, c + u * R), (w, w * .5))]
        for t, l in ((.45, .34), (.72, .22)):
            L += [((c + u * R * t, c + u * R * (t + l * .75) + n * s * R * l * .75), (w * .7, w * .3)) for s in (1, -1)]
        for p, ww in L:
            F = np.maximum(F, np.clip(trait(p, ww, 2)[0], 0, 1) ** .6)
    T.ajoute(flou(F, 4) * .6 * k, coul)
    T.ajoute(F * k, np.asarray(coul) * 1.1)


def lance_glace(l=150, w=9.0, seed=0, mat="glace", eclats_=True):
    """Lance de glace, pointe vers +Z (z = 0 : le milieu)."""
    g = rg(seed)
    t = l / 2
    F, *_ = LA.lamx([(0, t - l * .36), (0, t - l * .24), (0, t - l * .10), (0, t)], [1.6, w, w * .74, .1], [1.6, w, w * .70, .1], [2.0, 3.6, 2.4, .1], mat, 40, False, ((.34, 1, .20, .03), (.52, -1, .16, .03)))
    z = np.linspace(-t, t - l * .30, 12)
    h = tu(np.stack([g.normal(size=12) * .5, g.normal(size=12) * .5, z], 1), np.r_[.2, 1.6, g.uniform(2.0, 3.1, 10)], 6, mat, None, False)
    o = [F, h]
    if eclats_:
        for i in range(9):                                  # collerette d'eclats
            a, b = i * 2 * PI / 9 + g.normal() * .2, g.uniform(16, 34)
            k = taille(g.uniform(9, 15), g.uniform(1.3, 2.0), seed * 9 + i, mat, 4)
            o.append(place(place(k, (0, 0, 8)), (0, 0, t - l * .39 + g.uniform(-4, 1)), (0, b + 95, math.degrees(a))))
        for i in range(7):
            a = g.uniform(0, 2 * PI)
            k = taille(g.uniform(6, 11), g.uniform(1.0, 1.7), seed * 9 + 40 + i, mat, 4)
            o.append(place(place(k, (0, 0, 4)), (0, 0, g.uniform(-t * .8, t * .2)), (0, g.uniform(110, 150), math.degrees(a))))
    return o


@cle("a_lance")
def a_lance():
    """Une lance de glace fine plonge."""
    base()
    gemme("glace", (.020, .10, .28), (.22, .62, 1.0), (.92, .99, 1), 1.7, .06, .05, .45)
    o = lance_glace(134, 13.5, 3)
    TR = (((0, 0, 0), (0, 0, 20), .92), ((0, -4, 0), (0, 138, 0), 1.0), ((-5, 0, 7), (0, 0, 0), 1))
    tr(o, *TR)
    vue(50, 32)
    p, q = pt((0, 0, 70), *TR), pt((0, 0, -70), *TR)

    def av(T):
        d = p - q
        m = np.abs((X - q[0]) * d[1] - (Y - q[1]) * d[0]) / np.linalg.norm(d)
        s = ((X - q[0]) * d[0] + (Y - q[1]) * d[1]) / (d @ d)
        fumee(T, sstep(.55, .0, m) * sstep(1.05, .5, s) * .8, (.010, .035, .080), (.22, .52, .80), 5, 2.0, (-.4, .9), .75, .7)
        traine(T, q * 1.1, p, .24, (.20, .75, 1.6), .9, 9, 4, .10)
        for c, r, a in (((-.62, -.50), .24, 10), ((.66, .55), .20, 25), ((.72, -.05), .10, 0), ((-.22, -.80), .09, 15)):
            flocon_(T, c, r, a, .42, (.55, 1.1, 1.8), .013)

    def ap(T):
        LB.eclat(T, p, .035, (2.2, 2.8, 3.0), .9, .20, 45)
        LD.flocons(T, 46, 6, .8)
        etincelles(T, 20, p, .7, (.6, .9, 1), 4, 135, .5, .0055, .08, 2.2, .1)
    P_("a_lance", o, (.12, .48, .92), 19, cle=(.94, .98, 1), kc=3.2, g=(.45, .80, 1), kg=9, d=(.70, .90, 1), kd=9, amb=(.10, .13, .19), k=1.25, av=av, ap=ap)


@cle("a_bombe")
def a_bombe():
    """Pot de terre cuite, sa meche brule."""
    base()
    matiere("terre", (.330, .125, .055), .72, lo=.45, hi=1.7, clair=(.78, .42, .24), sombre=(.030, .010, .006), patine=(.030, .020, .018), seuil=.52, creux=.94, ao=9, relief=.7, ech=.05, ar=1.4)
    matiere("chanvre", (.330, .230, .120), .85, relief=.6, ech=.05, ao=4, clair=(.80, .62, .36))
    matiere("cire", (.055, .030, .030), .35, vernis=.4, hi=2.4, ao=6, clair=(.45, .30, .26))
    p = lathe([(q[0], q[1]) for q in spline([(.01, -31, 0), (13, -31, 0), (25, -23, 0), (31.5, -6, 0), (29, 10, 0), (18, 21, 0), (12.5, 25, 0), (12.0, 30, 0), (15.5, 33.5, 0), (15.0, 36.5, 0), (10.5, 37, 0)], 60)[:, :2]], 110, M["terre"])
    P = getV(p)
    P[:, :2] *= (1 + .012 * np.sin(P[:, 2] * 1.7 + .4 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 3)))[:, None]      # traces du tour
    setV(p, P)
    o = [bosse_(p, 1.1, 11, 3)]
    v = Vol((-19, -19, 28), (19, 19, 48), .45)              # bouchon de cire
    v.add(ell((0, 0, 37), (15.6, 15.6, 6.4)))
    r = rg(4)
    for i in range(9):
        a = i * 2 * PI / 9 + r.normal() * .2
        v.add(limb([(math.cos(a) * 13, math.sin(a) * 13, 37), (math.cos(a) * 16, math.sin(a) * 16, 33 - r.uniform(0, 5))], [3.2, 2.0], 6), 2.5)
    o.append(v.mesh((v.D + bruit_v(v, 4, .4, 2)).astype(np.float32), M["cire"], 20000))
    Rz = lambda z: float(np.interp(z, [-31, -23, -6, 10, 21, 25], [14, 25, 31.6, 29.2, 18.2, 12.6]))
    for z in (-11, 9):                                      # filet de corde
        o += corde([(math.cos(a) * (Rz(z) + 1.2), math.sin(a) * (Rz(z) + 1.2), z + .8 * math.sin(a * 3)) for a in np.linspace(0, 2 * PI, 60)], 1.7, "chanvre", lisse=False)
    for i in range(8):
        a = i * PI / 4 + .25
        o += corde([(math.cos(a + .10 * math.sin(z * .2)) * (Rz(z) + 1.3), math.sin(a + .10 * math.sin(z * .2)) * (Rz(z) + 1.3), z) for z in np.linspace(-27, 24, 26)], 1.35, "chanvre", lisse=False)
    o.append(tours(12.6, 4, 1.4, "chanvre"))
    place(o[-1], (0, 0, 23.5))
    m = [(0, 0, 40), (2, -2, 48), (9, -5, 54), (17, -6, 53), (23, -7, 58)]
    o += corde(m, 1.9, "chanvre")
    TR = (((0, 0, -10), (0, 0, 10), .96), ((-3, 0, -2), (10, 16, 0), 1))
    tr(o, *TR)
    vue(52, 32, 6)
    e = pt((24, -7, 59), *TR)
    point(tuple(place_pts(np.array([(26., -14, 60)]), *TR)[0]), (1, .60, .18), 34, 3)

    def av(T):
        halo(T, e, .70, (1.3, .48, .08), .75, 1.4)
        w = sstep(.32, 0, np.abs(X - e[0] - .25 * np.sin(Y * 4) * (Y - e[1]))) * sstep(e[1] - .05, e[1] + .3, Y)
        fumee(T, w * .8, (.030, .018, .016), (.42, .26, .16), 7, 2.6, (-.5, .6), .6)

    def ap(T):
        halo(T, e, .22, (2.4, 1.3, .35), 1.0, 1.3)
        LB.eclat(T, e, .10, (3.0, 2.5, 1.5), 1.4, .42, 28)
        etincelles(T, 70, e, .62, FEU, 5, None, .5, .0070, .13, 2.8, .12)
    P_("a_bombe", o, (.12, .38, .44), 20, cle=(1, .92, .80), kc=3.3, g=(.50, .80, 1), kg=6, d=(1, .60, .22), kd=11, k=1.5, foyer=tuple(e * .5), av=av, ap=ap, expo=1.5)


def automate_(cuiv="laiton_", som="nuit_", oeil="oeil_v", canon=(.70, -.42, .62), seed=0, simple=False):
    """Automate de garde : corps de laiton rivete sur trois pattes, un oeil, un canon leve."""
    v = Vol((-20, -20, -18), (20, 20, 22), .5)
    v.add(ell((0, 0, 1), (16.5, 15.5, 14)))
    v.add(limb([(0, 0, 8), (0, 0, 17)], [8.0, 6.4], 6), 2.5)
    C = v.D.copy()
    D = np.where(np.abs(v.Z + 1) < 2.4, v.D - 1.5, v.D)
    for i in range(6):                                      # joints des plaques
        a = i * PI / 3 + .35
        D = np.maximum(D, .7 - np.abs(v.X * math.sin(a) - v.Y * math.cos(a)) + 9 * (C < -1.6) + 9 * (np.abs(v.Z + 1) < 3))
    o = [v.mesh((D + bruit_v(v, 5, .3, seed)).astype(np.float32), M[cuiv], 40000), boule((0, 0, 1), (15.2, 14.2, 12.8), som, 4)]
    for i in range(18):
        a = i * PI / 9
        o.append(boule((math.cos(a) * 18.0, math.sin(a) * 17.0, -1), 1.05, som, 2))
    o.append(tu([(0, 0, 16), (0, 0, 21)], [3.4, 2.6], 14, som, 5))
    e = [lathe([(4.6, -2), (7.8, -.6), (8.2, 1.6), (6.6, 3.0), (5.2, 2.2)], 40, M[cuiv], cap=False), place(boule((0, 0, 1.0), (5.4, 5.4, 3.2), oeil, 4), (0, 0, 0))]
    o += [vers(q, (-6.5, -14.2, 4.0), (-.34, -.90, .16)) for q in e]
    d = np.asarray(canon, float) / np.linalg.norm(canon)
    k = [lathe([(.01, -8), (6.4, -7), (8.6, -3), (8.6, 5), (6.8, 7.5), (6.2, 24), (6.0, 27), (8.0, 28.5), (8.6, 33), (8.2, 37), (6.0, 37.4), (5.0, 35), (4.6, 24), (.01, 23)], 44, M[cuiv]), bague_plate(7.8, 1.1, 1.8, som), bague_plate(7.0, .9, 1.4, som)]
    place(k[1], (0, 0, 9.5))
    place(k[2], (0, 0, 20))
    q0 = d * 13 + np.array((0, -2, 5.))
    o += [vers(q, q0, d) for q in k]
    r = rg(seed + 3)
    for i, a in enumerate((205, 335, 95)):
        a = math.radians(a)
        u = np.array((math.cos(a), math.sin(a) * .95, 0))
        h, g, f = u * 13 + (0, 0, -6), u * 29 + (0, 0, 5 + r.uniform(-2, 2)), u * 37 + (0, 0, -37)
        for a_, b_, r0, r1, m in ((h, g, 3.0, 2.4, som), (g, g + (f - g) * .55, 3.4, 2.7, cuiv), (g + (f - g) * .45, f, 1.9, 1.5, som)):
            o.append(tu(np.linspace(a_, b_, 6), [r0, r1], 12, m))
        for p, s in ((h, 4.3), (g, 4.4)):
            o.append(boule(p, s, cuiv, 3))
            o.append(vers(lathe([(2.0, 0), (1.9, 1.2), (.01, 1.6)], 6, M[som], smooth=False), p + np.array((0, -s * .88, 0)), (0, -1, 0)))
        for b_ in (-.7, .0, .7):                            # griffes du pied
            w = np.array((math.cos(a + b_), math.sin(a + b_), 0))
            o.append(tu([f + (0, 0, 2), f + w * 5 + (0, 0, 1.6), f + w * 10 + (0, 0, -3.4)], [2.2, 1.9, .3], 8, som, 10))
    if not simple:
        gr = LB.roue(8.6, 12, 1.8, cuiv, .26, 4)
        o.append(place(gr, (15.0, -9, -3), (0, 0, 52)))
        o.append(tu([(8, 8, 12), (10, 9, 22), (10, 9, 28)], [2.0, 1.9, 2.4], 12, som, 14))
    return o, q0 + d * 38


@cle("a_tourelle")
def a_tourelle():
    """Automate de laiton sur trois pattes, canon leve."""
    base()
    dore("laiton_", (.420, .225, .070), .32, patine=(.050, .070, .045), seuil=.60, rayures=.5)
    ferre("nuit_", (.060, .064, .080))
    gemme("oeil_v", (.02, .20, .01), (.35, 1.0, .06), (.92, 1, .60), 3.2, .08, .05, .3)
    o, b = automate_()
    TR = (((-4, 0, 5), (0, 0, -8), .98), ((-5, 0, 2), (0, 0, 0), 1))
    tr(o, *TR)
    vue(53, 32, 12)
    p, e = pt(b, *TR), pt((-7, -19, 5), *TR)
    ve = (.55, 1.5, .10)

    def av(T):
        au_sol(-.68, .80, .13, .85)(T)
        halo(T, p, .62, (.35, 1.0, .06), .85, 1.4)
        rayons(T, p, ve, .9, 4, 6, .9)

    def ap(T):
        halo(T, e, .22, ve, .75, 1.4)
        LB.eclat(T, p, .11, (2.2, 2.9, 1.2), 1.2, .36, 40)
        etincelles(T, 34, p, .75, (.60, 1, .14), 5, 42, .5, .006, .09, 2.6, .1)
    P_("a_tourelle", o, (.18, .36, .40), 21, cle=(1, .93, .80), kc=3.9, g=(1, .74, .40), kg=8, d=(.62, 1, .40), kd=9, k=1.35, av=av, ap=ap, expo=1.55)


def faux_(lam="lame_u", fil_="fil_u", bois_m="frene", met="fer_", l=1.0, usee=True, seed=0):
    """Grande faux : manche le long de Z, lame vers +X, tranchant dessous."""
    d = ((.16, 1, .16, .018), (.27, 1, .30, .022), (.41, 1, .14, .016), (.52, 1, .24, .020), (.66, 1, .15, .02), (.78, 1, .22, .02)) if usee else ()
    ch = [(-6, 46), (14, 52), (38, 50), (60, 37), (74, 14)]
    L, P, N, a, b = LA.lamx(ch, [5, 15, 18.5, 15.5, 9, .1], [3.6, 4.6, 4.4, 3.8, 2.4, .1], [1.8, 1.7, 1.3, .9, .1], lam, 110, True, d)
    F, *_ = LA.lamx(ch, [3, 10, 12, 9.4, 4.6, .1], [4.0, 5.1, 4.9, 4.2, 2.7, .1], [2.4, 2.3, 1.9, 1.3, .1], fil_, 60, True)
    o = [L, F]
    z = np.linspace(-70, 52, 40)
    x = -4 + 4.5 * np.sin((z + 70) / 122 * 2 * PI) * .9
    m = tu(np.stack([x, 0 * z, z], 1), 2.9 + .35 * np.sin(z * .4), 14, bois_m)
    o.append(bosse_(m, .5, 5, seed))
    o += [place(bague(0, 4.0, 2.2, met), (-4, 0, z_)) for z_ in (40, 49)]
    o.append(place(relief([(-8, 40), (3, 40), (10, 47), (8, 55), (-8, 56)], 2.4, met, 1.0, .4, faces=5000, base_=1.6), (0, 0, 0)))
    for z0, s in ((-14, 1), (-44, 1)):                      # poignees
        xx = float(np.interp(z0, z, x))
        o.append(tu([(xx, 0, z0), (xx + 9 * s, -4, z0 + 1), (xx + 14 * s, -7, z0 + 3)], [2.0, 2.0, 2.5], 10, bois_m, 14))
        o.append(tours(3.3, 5, 1.0, "lien"))
        place(o[-1], (xx, 0, z0 - 4))
    return o, P, N, a


@cle("a_faux")
def a_faux():
    """La grande faux a la lame usee."""
    base()
    matiere("lame_u", (.560, .580, .620), .30, 1.0, lo=.45, hi=1.6, clair=(.90, .95, 1.0), sombre=(.022, .018, .020), creux=.9, ao=6, rayures=.8, relief=.35, ech=.10)
    matiere("fil_u", (.240, .200, .195), .55, .85, lo=.40, hi=1.9, patine=(.300, .095, .025), seuil=.46, clair=(.55, .42, .34), creux=.95, ao=6, rayures=.6, relief=.7, ech=.08)
    bois("frene", (.260, .165, .085), hi=1.9)
    ferre("fer_", (.070, .070, .082))
    cuir_("lien", (.200, .020, .016))
    o, P, N, a = faux_()
    TR = (((-20, 0, 6), (0, 0, 8), 1.0), ((0, 0, 0), (0, -24, 0), .93), ((2, 0, -9), (0, 0, 0), 1))
    tr(o, *TR)
    vue(52, 32)
    Q = proj(place_pts(np.array([(x, 0, z) for x, z in P + N * a[:, None]]), *TR))
    c = pt((14, 0, 0), *TR)
    pal = [(0, (.03, .001, .002)), (.28, (.34, .008, .010)), (.58, (1.2, .05, .035)), (.85, (2.2, .42, .24)), (1, (2.8, 1.4, .9))]
    R0 = float(np.linalg.norm(Q[-1] - c))

    def av(T):
        a1 = math.degrees(math.atan2(*(Q[-1] - c)[::-1]))
        arc(T, c, R0 * 1.05, a1 + 250, a1 - 4, .34, pal, 1.0, 0, 5, .90, 1.1, .85)

    def ap(T):
        for i in (30, 58, 84):
            LB.eclat(T, Q[i], .022, (2.6, 2.6, 2.8), .8, .10, 20)
        LB.eclat(T, Q[-2], .05, (2.8, 1.8, 1.6), 1.0, .20, 60)
        etincelles(T, 26, Q[-1], .9, (1, .20, .12), 6, None, .5, .005, .05, 2.2, .1)
    P_("a_faux", o, (.40, .16, .20), 22, cle=(.98, .97, 1), kc=4.2, g=(.70, .82, 1), kg=9, d=(1, .32, .24), kd=9, k=1.35, av=av, ap=ap, expo=1.6)


def encrier_(verre_="verre_n", met="or_", encre="encre", seed=0):
    """Encrier carre de verre epais, col de laiton, le long de Z."""
    v = Vol((-20, -20, -2), (20, 20, 34), .45)
    v.add(box((0, 0, 12), (16, 16, 12), 4.0))
    v.add(limb([(0, 0, 22), (0, 0, 30)], [9.0, 8.4], 6), 3)
    v.sub(limb([(0, 0, 24), (0, 0, 40)], [6.4, 6.4], 6), .4)
    D = v.D
    for i in range(4):                                      # facettes gravees
        a = i * PI / 2
        x, y = v.X * math.cos(a) + v.Y * math.sin(a), -v.X * math.sin(a) + v.Y * math.cos(a)
        D = np.maximum(D, -(np.maximum(np.maximum(np.abs(x) + np.abs(v.Z - 12) * .8 - 10, -(y + 16) - .9), y + 14.6)))
    o = [v.mesh(D.astype(np.float32), M[verre_], 30000)]
    o.append(lathe([(8.2, 27), (10.4, 27.6), (10.8, 30), (9.4, 32.6), (7.0, 32.8), (6.2, 31), (6.2, 27)], 40, M[met], cap=False))
    o.append(lathe([(.01, 25), (6.4, 25), (6.4, 31.6), (.01, 31.8)], 30, M[encre]))
    return o


def flaque(L, mat, h=2.4, R=75, n=300, seed=0, k=9.0):
    """Nappe de liquide : boules (x, y, r) fondues, bord epais ; dans le plan z = 0."""
    s = np.linspace(-R, R, n)
    U, V = np.meshgrid(s, s)
    d = np.full(U.shape, 99.)
    wx, wy = 2.2 * bruit(U / 12, V / 12, 3, seed), 2.2 * bruit(U / 12, V / 12, 3, seed + 3)
    for x, y, r in L:
        d = smin(d, np.hypot(U + wx - x, V + wy - y) - r, k)
    q = np.clip(-d, 0, 7) / 7
    Z = np.where(d < 0, h * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) * (1 + .0 * U), -.4 - .25 * np.minimum(d, 8))
    m = d < 1.2
    idx = np.arange(n * n).reshape(n, n)
    F = [(idx[i, j], idx[i, j + 1], idx[i + 1, j + 1], idx[i + 1, j]) for i in range(n - 1) for j in range(n - 1) if m[i, j] or m[i + 1, j + 1]]
    return mesh("flaque", np.stack([U, V, Z], -1).reshape(-1, 3), F, M[mat]), d, (U, V)


@cle("a_encre")
def a_encre():
    """L'encrier renverse : l'encre avale la lumiere du parchemin."""
    base()
    metaux_()
    mk("encre", (.004, .004, .012), .045, lo=.6, hi=2.0, edge=.6, bump=.03, cavity=.3, ao=4)
    mk("verre_n", (.020, .026, .050), .06, lo=.4, hi=3.4, edge=2.4, bump=.06, cavity=.6, ao=6)
    matiere("parch", (.640, .440, .205), .9, lo=.55, hi=1.25, ech=.03, relief=.8, ech_r=.35, clair=(.86, .66, .38), sombre=(.20, .10, .035), creux=.5, patine=(.33, .18, .07), seuil=.56, ar=1.4)
    s = np.linspace(-110, 110, 160)
    U, V = np.meshgrid(s, s)
    Z = 1.2 * bruit(U / 40, V / 40, 4, 3) - .5
    pa = mesh("parch", np.stack([U, V, Z], -1).reshape(-1, 3), [(i * 160 + j, i * 160 + j + 1, (i + 1) * 160 + j + 1, (i + 1) * 160 + j) for i in range(159) for j in range(159)], M["parch"])
    L = [(-9, 21, 8), (-3, 12, 10), (6, -2, 17), (14, -16, 20), (30, -8, 12), (-6, -20, 13), (-24, -27, 6), (-33, -33, 3.6), (42, -28, 5.5), (50, -36, 3), (28, -40, 6), (31, -51, 3.2), (44, 6, 4.4), (4, -42, 4.6), (-20, -10, 5), (-31, -8, 3)]
    fl, d, _ = flaque(L, "encre", 2.8, 78, 320, 5)
    g = rg(4)
    for i in range(9):
        x, y = g.uniform(-52, 58), g.uniform(-50, 30)
        L.append((x, y, g.uniform(.8, 2.0)))
    fl2, *_ = flaque(L[-9:], "encre", 1.6, 78, 260, 8, 1.0)
    e = encrier_()
    tr(e, ((0, 0, 0), (0, 0, 22), 1.12), ((0, 0, 0), (76, 0, 0), 1), ((0, 0, 0), (0, 0, 26), 1), ((-26, 44, 17), (0, 0, 0), 1))
    vue(52, 34, 52)
    c = proj([(12, -10, 0)])[0]

    def av(T):
        T.C[:] = 0

    def ap(T):
        q = np.hypot((X - c[0]) / 1.15, (Y - c[1]) / .85)
        T.C *= (1 - .80 * np.exp(-(q / .62) ** 2.4) * sstep(-.02, .10, T.C.mean(2)))[..., None]       # la lumiere manque autour de la tache
        a_ = np.arctan2(Y - c[1], X - c[0])
        f = np.clip(.5 + bruit(np.cos(a_ + q * 1.3) * 7, np.sin(a_ + q * 1.3) * 7, 3, 6, z=q * .8) * 2.2, 0, 1) ** 4
        T.ajoute(f * sstep(.42, .62, q) * sstep(1.25, .75, q) * .55, (2.2, 1.35, .45))               # filets d'or aspires
        T.ajoute(np.exp(-((q - .50) / .045) ** 2) * (.35 + .6 * f) * .30, (.45, .55, 2.6))
        LD.poussiere(T, 24, (2.6, 1.7, .7), 5)
    P_("a_encre", [pa, fl, fl2] + e, (.8, .5, .2), 24, cle=(1, .90, .72), kc=3.4, g=(1, .80, .55), kg=3, d=(.40, .50, 1), kd=10, amb=(.14, .13, .14), av=av, ap=ap, ombre=0, expo=1.5, dc=(-.55, -.25, .8))


def metaux_():
    """Or, laiton, fer et acier courants."""
    dore("or_")
    laiton()
    ferre("fer_")
    acier("acier_c", (.330, .350, .390), .26, .34, 1.9, edge=2.4)


@cle("a_garde")
def a_garde():
    """Un voile sombre brode d'epines lumineuses se dresse comme un bouclier."""
    base(voile_n=((.020, .014, .034), dict(cloth=1, lo=.30, hi=4.2, edge=1.5, ao=10)))
    lumi("epl", (.10, 1.0, .42), 3.4)
    argente("argent")

    def f(u, t):
        s = 1 - .10 * math.sin(t * PI) + .10 * t
        a = u * 13 + 1.6 * math.sin(t * 2.2 + u * 2)
        pli = (1.1 + 3.6 * t) * math.cos(a) + 2.0 * math.cos(a * .5 + 1) * t
        x = u * 41 * s + (.7 + 1.6 * t) * math.sin(a) + 5 * math.sin(t * 3.2)
        y = -9 * math.cos(u * PI / 2) * (1 - .3 * t) + pli
        z = 43 - 9.5 * (1 - u * u) * (1 - t) ** 1.5 - 80 * t - max(0, t - .74) * 30 * abs(math.sin(u * 7.3 + .6)) ** 1.5 + 5 * u * t
        return np.array((x, y, z))
    G = [[f(u, t) for u in np.linspace(-1, 1, 121)] for t in np.linspace(0, 1, 60)]
    o = [cloth(G, "voile_n", None, (0, 0, 0), False, 1.0)]
    n = lambda u, t: (lambda a, b: np.cross(a, b) / (np.linalg.norm(np.cross(a, b)) + 1e-9))(f(u + .01, t) - f(u - .01, t), f(u, t + .01) - f(u, t - .01))

    def brode(P, r=1.0, ne=8, le=6.0, pts=60):
        Q = spline(np.array([(u, t, 0) for u, t in P], float), pts)[:, :2]
        q = np.array([f(u, t) for u, t in Q])
        m = np.array([n(u, t) for u, t in Q])
        m = m * np.sign((m @ np.array((0, -1., 0))) + 1e-6)[:, None]
        q = q + m * 1.3
        o.append(tu(q, r, 7, "epl", pts))
        T_ = np.gradient(q, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        for i in range(ne):
            j = int((i + .7) / ne * (pts - 2))
            s = np.cross(m[j], T_[j]) * (1 if i % 2 else -1)
            o.append(epine(q[j], s + T_[j] * .7, le, le * .20, "epl", tuple(T_[j] * .2)))
    c = np.linspace(0, 2 * PI, 25)
    for k, e in ((1.0, 0), (.90, .5)):                      # la couronne brodee : deux ronces tressees
        brode([((.50 + .045 * math.cos(a * 6 + e * 2 * PI)) * math.cos(a), .46 + (.27 + .024 * math.cos(a * 6 + e * 2 * PI)) * math.sin(a)) for a in c], 1.15 if k == 1 else .8, 15 if k == 1 else 9, 8 if k == 1 else 5, 130)
    for s in (1, -1):                                       # la lisiere
        brode([(s * .93, .05), (s * .92, .30), (s * .93, .55), (s * .90, .80)], .8, 8, 5)
    for s in (1, -1):
        o += [place(rond(4.2, 1.2, "argent", (0, 0, 0), n=30, seg=8), (s * 41, 0, 45)), boule((s * 41, -1, 41.5), (3.4, 3.4, 4.6), "voile_n", 3)]
    k = LC.serti((0, 0, 0), 5.4, "epl", "argent", facettes=8, griffes=4)
    p = f(0, .46)
    o += tr(k, (tuple(p + (0, -5, 0)), (0, 0, 0), 1))
    tr(o, ((-3, 0, 2), (0, 0, 9), .97))
    vue(52, 34)
    ve = (.10, 1.35, .55)

    def av(T):
        rayons(T, (0, .05), ve, .40, 5, 5, 1.15)
        halo(T, (0, 0), .85, (.04, .50, .22), .55, 1.6)

    def ap(T):
        halo(T, (0, .06), .50, (.03, .42, .17), .18, 1.4)
        etincelles(T, 30, (0, 0), 1.2, (.20, 1, .5), 5, None, .5, .005, .035, 2.2, .5)
    P_("a_garde", o, (.06, .50, .30), 25, cle=(.92, .95, 1), kc=4.2, g=(.55, .75, 1), kg=9, d=(.80, .80, 1), kd=10, k=1.2, av=av, ap=ap, expo=1.5)

def faisceau(T, p, q, w0, w1, coul, k=1.0, seed=0, doux=.35, fin=1.0):
    """Rai de lumiere de p (demi-largeur w0) a q (demi-largeur w1)."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    v = q - p
    L = float(np.hypot(*v))
    u = v / L
    t = ((X - p[0]) * u[0] + (Y - p[1]) * u[1]) / L
    c = -(X - p[0]) * u[1] + (Y - p[1]) * u[0]
    w = w0 + (w1 - w0) * np.clip(t, 0, 1)
    s = .75 + .55 * bruit(c / w * 2.0, t * .6, 3, seed)
    T.ajoute(sstep(1.0, doux, np.abs(c / w)) * sstep(-.01, .02, t) * sstep(1.02, .80, t * fin) * np.clip(s, 0, 1.4) * k, coul)


def prisme_(cote=60.0, ep=24.0, mat="prisme", arete="arete", seed=0):
    """Prisme triangulaire, un triangle face a nous."""
    h = cote * math.sqrt(3) / 2
    T_ = [(-cote / 2, -h / 3), (cote / 2, -h / 3), (0, h * 2 / 3)]
    o = [relief([(x, z) for x, z in T_], ep / 2, mat, 6.0, .5, base_=0, faces=12000)]
    for s in (1, -1):
        for i in range(3):
            a, b = T_[i], T_[(i + 1) % 3]
            o.append(tu([(a[0], s * ep / 2, a[1]), (b[0], s * ep / 2, b[1])], [.75, .75], 6, arete))
    for x, z in T_:
        o.append(tu([(x, -ep / 2, z), (x, ep / 2, z)], [.8, .8], 6, arete))
    return o


@cle("a_rayon")
def a_rayon():
    """Un prisme de verre decoupe un rai d'aube."""
    base()
    verre("prisme", (.62, .70, .95), 1.6)
    lumi("arete", (.80, .86, 1.0), 1.2)
    o = prisme_(62, 26)
    TR = (((0, 0, 0), (0, 0, 24), 1.0), ((0, 0, 0), (8, 0, 0), 1), ((-3, 0, -2), (0, -7, 0), 1.0))
    tr(o, *TR)
    vue(50, 32)
    e, s = pt((-15, -13, 6), *TR), pt((17, -13, 2), *TR)
    AUBE = ((2.0, .30, .55), (2.4, .55, .22), (2.5, 1.05, .22), (2.4, 1.8, .55), (.95, .70, 2.0))

    def av(T):
        fond(T, (.010, .010, .030), (.040, .030, .085), (.34, .13, .20), (-.5, .5), 1.0, 1.1, 5, "vague")
        faisceau(T, (-1.25, .82), e, .050, .040, (2.8, 2.3, 1.7), 1.5, 3, .5)
        halo(T, e, .30, (1.8, 1.1, .7), .6, 1.4)
        for i, c in enumerate(AUBE):
            a = math.radians(8 - i * 11.5)
            faisceau(T, s, s + np.array((math.cos(a), math.sin(a))) * 1.7, .018, .185, c, 1.05, 11 + i, .55)

    def ap(T):
        faisceau(T, e, s, .032, .055, (2.6, 1.9, 1.4), .75, 5, .3)
        LB.eclat(T, e, .06, (3.0, 2.6, 2.1), 1.1, .24, 30)
        LB.eclat(T, s, .035, (3.0, 2.4, 2.0), .8, .13, 10)
        LD.poussiere(T, 34, (2.4, 1.5, .9), 5)
    P_("a_rayon", o, (.5, .25, .5), 26, cle=(1, .92, .84), kc=3.0, g=(1, .60, .50), kg=9, d=(.62, .60, 1), kd=10, vrai=True, av=av, ap=ap, expo=1.35, ombre=.5)


def corbeau_(oeil="oeil_c", c0=(.012, .014, .026), c1=(.070, .090, .170), seed=0, bec="bec", ouvert=30, lu=(.02, .06)):
    """Corbeau en pique vu de dessus : tete vers -Z, ailes a demi repliees dans le plan XZ, bec ouvert."""
    A_ = LD.aile([(2, -4), (15, -9), (30, -4), (46, 9)], [96, 84, 72, 56, 44], [24, 30, 40, 48, 46], 4.6, c0, c1, (12, 11, 10), seed, (1.0, .58, .34), lu, 1.4, -.05, os_c=tuple(np.asarray(c1) * .8), r=3.2)
    o = A_ + LD.miroir(A_)
    for i in range(7):                                      # queue
        p = LD.plume(30 - abs(i - 3) * 2.2, 4.4, c0, c1, lu, .0, seed + 60 + i)
        o.append(place(p, (0, 1.0 + .4 * abs(i - 3), 18), (6, (i - 3) * 9, 0)))
    v = Vol((-14, -22, -46), (14, 14, 32), .5)
    v.add(limb([(0, 0, 26), (0, 0, 8), (0, -1, -8), (0, -4, -20)], [3.5, 9.6, 10.4, 7.2], 22, ((0, 1, 0), .86)))
    v.add(ell((0, -8, -27), (7.4, 7.6, 8.4)), 4)
    a = (np.arctan2(v.X, -v.Y) * 6)
    D = v.D - .75 * np.abs(np.sin(v.Z * .55 + np.abs(np.sin(a)) * 1.5)) * sstep(-40, -24, v.Z)
    b = v.mesh((D + bruit_v(v, 3, .5, seed)).astype(np.float32), M["nacre"], 26000)
    peint_(b, (np.asarray(c0) * .7 + np.asarray(c1) * .5) * (1 + .6 * np.clip(fbm(getV(b) / 3, 3, 4), -1, 1))[:, None], .03)
    o.append(b)
    h = np.array((0, -10, -32.))
    q = math.radians(ouvert / 2)
    d0 = np.array((0, -.55, -.83))
    n0 = np.array((0, -.83, .55))
    for s, l, r in ((1, 21, 4.0), (-1, 17, 3.0)):
        d = d0 * math.cos(q) + n0 * s * math.sin(q)
        o.append(tu([h - d * 3, h + d * l * .45 + n0 * s * .8, h + d * l * .85, h + d * l - n0 * s * (2.4 if s > 0 else -.5)], [r, r * .82, r * .42, .15], 12, bec, 22))
    o.append(tu([h, h + d0 * 9], [2.4, .4], 8, "langue", 8))
    for s in (1, -1):
        o.append(boule(h + (s * 5.6, -1.2, 4.6), 1.9, oeil, 3))
    return o


@cle("a_corbeaux")
def a_corbeaux():
    """Le corbeau plonge, bec ouvert."""
    base()
    nacre("nacre", 1.0, .30)
    mk("bec", (.050, .046, .056), .22, lo=.4, hi=3.4, edge=2.0, ao=5)
    mk("langue", (.42, .03, .03), .35)
    gemme("oeil_c", (.5, .16, .0), (1, .55, .04), (1, .95, .6), 4.5, .1, .05, .2)
    o = corbeau_(c0=(.005, .006, .011), c1=(.026, .034, .070))
    TR = (((0, 0, 4), (-26, 0, 0), .84), ((0, 0, 0), (0, 0, 14), 1), ((0, 0, 0), (0, 38, 0), 1.0), ((2, 0, -1), (0, 0, 0), 1))
    tr(o, *TR)
    vue(52, 36)
    h, q = pt((0, -20, -46), *TR), pt((0, 0, 48), *TR)

    def av(T):
        fond(T, (.008, .012, .026), (.060, .085, .150), (.36, .50, .74), (.38, .42), 1.0, .80, 8, (52,), brosse=7)
        lu = np.hypot(X - .06, Y - .10)
        halo(T, (.06, .10), 1.0, (.35, .55, 1.0), .6, 2.0)
        T.couvre((np.array((1.15, 1.35, 1.62)) * (1 + .30 * bruit(X * 2.4, Y * 2.4, 5, 12))[..., None]).astype(np.float32), sstep(.73, .715, lu))
        for i, d in enumerate((-.42, -.18, .16, .44)):
            m = np.array((q - h)[::-1] * (-1, 1)) / np.linalg.norm(q - h) * d
            traine(T, q * 1.35 + m, h + (q - h) * .4 + m, .045, (.50, .75, 1.2), .6, 2, i, .03)

    def ap(T):
        e = pt((5.6, -12, -28), *TR)
        halo(T, e, .055, (2.4, 1.1, .2), .7, 1.4)
        g = rg(4)
        for i in range(9):                                  # plumes arrachees
            p = q * g.uniform(.4, 1.2) + g.normal(size=2) * .36
            a = g.uniform(0, 6.3)
            u = np.array((math.cos(a), math.sin(a))) * g.uniform(.05, .10)
            I, _, _ = trait([p - u, p + (-u[1] * .2, u[0] * .2), p + u], [.004, .018, .001], 8)
            T.couvre(np.array((.02, .024, .05)) + np.clip(I, 0, 1)[..., None] * np.array((.05, .07, .14)), sstep(0, .2, I))
    P_("a_corbeaux", o, (.30, .45, .80), 27, cle=(.90, .95, 1), kc=1.3, g=(.55, .75, 1), kg=2.6, d=(.80, .92, 1), kd=3.0, amb=(.05, .06, .09), av=av, ap=ap, expo=1.15, lg=(.7, 1.0, 1.6), ld=(.9, 1.2, 1.8))


# ================================================================== Armes de classe
def epee_(lam="acier_c", garde="or_", gaine="cuir_n", gem=None, l=88, w=6.6, dents=(), garde_l=20):
    """Epee droite, pointe vers +Z, garde a z = 0."""
    L, P, N, a, b = LA.lamx([(0, 2), (0, l * .35), (0, l * .72), (0, l)], [w, w * .92, w * .84, w * .70, .1], [w, w * .92, w * .84, w * .70, .1], [2.0, 1.8, 1.4, .1], lam, 70, True, dents)
    v = Vol((-garde_l - 5, -6, -8), (garde_l + 5, 6, 12), .4)
    v.add(limb([(-garde_l, 0, 5), (-garde_l * .5, 0, .6), (0, 0, 0), (garde_l * .5, 0, .6), (garde_l, 0, 5)], [3.0, 1.9, 2.8, 1.9, 3.0], 26, ((0, 1, 0), .8)))
    v.add(ell((0, 0, .5), (7.2, 4.0, 4.6)), 1.2)
    o = [L, v.mesh((v.D + bruit_v(v, 3, .25, 2)).astype(np.float32), M[garde], 8000), manche(-23, -1, 2.5, gaine, 80, 1.0, .18), bague(-23, 3.4, 1.4, garde), boule((0, 0, -28), (4.6, 3.6, 4.6), garde, 4)]
    if gem:
        o.append(boule((0, -3.4, .5), (3.0, 1.8, 3.0), gem, 3))
    return o


@cle("s_combattant")
def s_combattant():
    """L'epee taille en arc large."""
    base()
    metaux_()
    cuir_("cuir_n", (.120, .020, .016))
    gemme("rubis", (.30, .002, .004), (1, .05, .03), (1, .5, .35), 2.0)
    o = epee_(gem="rubis", dents=((.30, 1, .12, .02), (.62, -1, .14, .02)), l=96, w=8.4)
    TR = (((0, 0, -4), (0, 0, 24), .92), ((0, 0, 0), (-12, 0, 0), 1), ((-14, -4, -28), (0, 47, 0), 1.0))
    tr(o, *TR)
    vue(52, 34)
    c = np.array((-.30, -.36))
    p = pt((0, 0, 96), *TR)
    R = float(np.linalg.norm(p - c))
    a1 = math.degrees(math.atan2(*(p - c)[::-1]))
    V_ = [(0, (.05, .004, .001)), (.24, (.42, .020, .006)), (.52, (1.6, .15, .025)), (.80, (2.6, .70, .14)), (1, (3.0, 2.0, 1.0))]

    def av(T):
        arc(T, c, R * 1.03, a1 + 168, a1 + 4, .62, V_, 1.0, 0, 5, 1.0, 1.3, .95)
        arc(T, c, R * 1.22, a1 + 120, a1 + 20, .10, V_, 1.0, 0, 8, .8, .9, .8)

    def ap(T):
        arc(T, c, R * 1.00, a1 + 60, a1 - 5, .16, V_, 1.0, 0, 9, .8, 1.2, .75)
        LB.eclat(T, p, .055, (3.0, 2.4, 1.6), 1.1, .24, 20)
        etincelles(T, 44, p, 1.3, V_, 5, a1 + 95, .8, .006, .09, 2.5, .1)
    P_("s_combattant", o, (.62, .16, .12), 41, kc=3.8, g=(1, .42, .16), kg=10, d=(1, .72, .46), kd=8, k=1.2, av=av, ap=ap, expo=1.5)


@cle("s_tireur")
def s_tireur():
    """Trois traits de lumiere paralleles."""
    base()
    lumi("tl", (.62, 1.0, .40), 4.0)
    lumi("tl2", (.10, .85, .26), 2.6)
    dore("gold", (.60, .40, .10), .3)
    mk("liga", (.05, .16, .06), .6)
    o, Q = [], []
    for i, (dx, dz, dy, s) in enumerate(((-15, 13, 8, .70), (3, -1, -12, .92), (17, -17, 6, .70))):
        k = carreau(118, 2.3, "tl", "tl2", "liga", 1.0, "tl2", 1.25)
        T_ = (((0, 0, 0), (0, 0, 20), s), ((dx - 3 + (6 if i == 1 else 0), dy, dz - 2 + (6 if i == 1 else 0)), (0, 47, 0), 1))
        o += tr(k, *T_)
    vue(52, 32)
    for i, (dx, dz, dy, s) in enumerate(((-15, 13, 8, .70), (3, -1, -12, .92), (17, -17, 6, .70))):
        T_ = (((0, 0, 0), (0, 0, 20), s), ((dx - 3 + (6 if i == 1 else 0), dy, dz - 2 + (6 if i == 1 else 0)), (0, 47, 0), 1))
        Q.append((pt((0, 0, -62), *T_), pt((0, 0, 58), *T_), s))
    ve = (.16, 1.4, .36)

    def av(T):
        for i, (a, b, s) in enumerate(Q):
            u = (b - a) / np.linalg.norm(b - a)
            traine(T, a - u * 1.0, a + u * .9, .13 * s, ve, 1.2, 5, 3 + i, .035)
            halo(T, b, .30 * s, ve, .6, 1.4)

    def ap(T):
        for i, (a, b, s) in enumerate(Q):
            LB.eclat(T, b, .045 * s, (2.2, 3.0, 2.0), 1.1, .20 * s, 45)
            I, t, _ = trait([a, b], [.012 * s, .020 * s], 6)
            T.ajoute(np.clip(I, 0, 1) ** 1.2 * .9, (.7, 1.8, .7))
        etincelles(T, 40, (-.3, -.3), 1.7, (.3, 1, .4), 5, 45, .7, .0055, .10, 2.2, .1)
    P_("s_tireur", o, (.10, .50, .24), 42, cle=(1, 1, .92), kc=2.6, g=(.5, 1, .6), kg=7, d=(.9, 1, .6), kd=7, k=1.4, av=av, ap=ap, expo=1.15)


def manche_h(L, mat, trim=None, plis=9, amp=.10, seed=0, squash=.85):
    """Manche d'etoffe : L = (z, rayon) du poignet vers le coude."""
    m, n = 110, 26
    zz = np.linspace(0, 1, n)
    q = np.array(L, float)
    t = np.linspace(0, 1, len(q))
    G = np.zeros((n, m, 3))
    a = np.linspace(0, 2 * PI, m)
    for i, u in enumerate(zz):
        z, r = np.interp(u, t, q[:, 0]), np.interp(u, t, q[:, 1])
        R = r * (1 + amp * (.4 + .6 * u) * (np.cos(a * plis + 1.6 * np.sin(u * 4 + seed)) + .5 * np.cos(a * (plis * 2 - 1) + seed)))
        R[-1] = R[0]
        G[i] = np.stack([np.cos(a) * R, np.sin(a) * R * squash, z + .6 * np.cos(a * 3 + seed)], 1)
    return cloth(G, mat, trim, (1, 0, 0) if trim else (0, 0, 0), True, .9)


@cle("s_mage")
def s_mage():
    """Un trait de magie nait dans la main ouverte."""
    base(robe_=((.016, .030, .110), dict(cloth=1, lo=.35, hi=2.4)))
    mk("peau_m", (.300, .165, .115), .50, lo=.40, hi=1.7, edge=.7, scale=.08, ao=8, bump=.35, bump_scale=.9, cavity=.95, cav_col=(.06, .02, .03))
    dore("or_")
    gemme("mana", (.02, .10, .60), (.16, .50, 1.0), (.88, .97, 1), 5.0, .06, .04, .4)
    v = vmain((-34, -30, -60), (36, 18, 54), .55)
    main_(v, flex=((26, 26, 20), (18, 24, 18), (16, 24, 18), (18, 26, 18)), ecart=(-22, -8, 5, 18), pouce=((8, -3, -6), (17, -8, 0), (24, -13, 7), (27, -18, 15)))
    m = [v.mesh((v.D + grain_(v, 6, .35, 2)).astype(np.float32), M["peau_m"], 90000)]
    m.append(manche_h([(-17, 11.5), (-30, 14), (-48, 20), (-66, 25)], "robe_", "or_", 9, .08, 3))
    b = [place(facettes_(lathe([(.01, -34), (1.4, -28), (2.6, -12), (5.4, 4), (6.6, 12), (4.4, 20), (.01, 31)], 6, M["mana"], smooth=False)), (0, 0, 0), (0, 0, 15))]
    tr(b, ((0, 0, 0), (0, 58, 0), 1.15), ((3, -25, 17), (0, 0, 0), 1))
    TR = (((0, 0, -10), (0, 0, 0), 1.0), ((-3, 0, 0), (-8, -9, 0), 1.0))
    tr(m + b, *TR)
    vue(52, 32)
    P0 = place_pts(np.array([(3., -25, 17)]), *TR)[0]
    point(tuple(P0 + (0, 2, 0)), (.20, .50, 1), 42, 4)
    c, h = proj([P0])[0], pt((33, -25, 37), *TR)
    q = 2 * c - h
    bl = (.22, .70, 2.2)

    def av(T):
        rayons(T, c, bl, .7, 5, 6, 1.1)
        halo(T, c, .70, (.10, .38, 1.4), .75, 1.5)

    def ap(T):
        traine(T, q - (h - q) * .55, c, .13, bl, 1.3, 7, 4, .05)
        halo(T, c, .30, bl, .55, 1.4)
        LB.eclat(T, h, .055, (1.8, 2.5, 3.0), 1.2, .26, 40)
        for i, a in enumerate((70, 150, 215, 320)):
            a = math.radians(a)
            u = np.array((math.cos(a), math.sin(a)))
            foudre(T, c + u * .07, c + u * .40, (.25, .60, 1), .0055, 50 + i, 1, .2, .7)
        etincelles(T, 40, c, 1.0, (.35, .7, 1), 6, None, .5, .0055, .05, 2.4, .2)
    P_("s_mage", m + b, (.14, .30, .92), 43, cle=(.95, .95, 1), kc=2.4, g=(.35, .60, 1), kg=9, d=(1, .70, .45), kd=7, amb=(.08, .09, .15), k=1.2, foyer=tuple(c), av=av, ap=ap, expo=1.5)


def facettes_(o):
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    return o


def dague_(lam="acier_c", garde="or_", gaine="cuir_n", fil_=None, l=62, w=6.4, gem=None):
    """Dague fine, pointe vers +Z."""
    ch = [(0, 3), (0, l * .4), (0, l * .75), (0, l)]
    A_, E = [w * .75, w, w * .62, .1], [2.4, 2.1, 1.4, .1]
    o = [LA.lamx(ch, A_, A_, E, lam, 50, True)[0]]
    if fil_:
        o.append(LA.lamx([(0, 6), (0, l * .4), (0, l * .75), (0, l * 1.01)], [q * 1.10 for q in A_], [q * 1.10 for q in A_], [.5, .5, .4, .1], fil_, 50, False)[0])
    o += [tu([(-10, 0, 7), (-5, 0, 1), (0, 0, 0), (5, 0, 1), (10, 0, 7)], [.6, 2.0, 2.8, 2.0, .6], 10, garde, 26), manche(-18, 0, 2.2, gaine, 70, 1.1, .18), lathe([(.01, -26), (1.6, -24), (3.4, -20.5), (2.2, -18)], 8, M[garde], smooth=False)]
    if gem:
        o.append(boule((0, -2.4, 0), (2.2, 1.4, 2.2), gem, 3))
    return o


@cle("s_assassin")
def s_assassin():
    """Cinq dagues noires en eventail."""
    base()
    metaux_()
    acier("noirci", (.030, .026, .034), .26, .4, 4.0, edge=2.6)
    lumi("fil_s", (1.0, .06, .22), 4.0)
    cuir_("cuir_n", (.060, .012, .020))
    ferre("garde_", (.160, .130, .140))
    o, Q = [], []
    for i in range(5):
        a = (i - 2) * 33
        T_ = (((0, 0, 24), (0, 0, 0), 1.0), ((0, -abs(i - 2) * -3.0 - 4, -26), (0, a, 0), .98))
        o += tr(dague_("noirci", "garde_", "cuir_n", "fil_s", 58, 7.4), *T_)
        Q.append(T_)
    vue(52, 32)
    Q = [pt((0, 0, 58), *q) for q in Q]
    b = proj([(0, 0, -26)])[0]
    ro = (1.8, .08, .30)

    def av(T):
        rayons(T, b, ro, .8, 5, 6, 1.4)
        halo(T, b + (0, .45), .75, (.80, .03, .12), .6, 1.6)
        arc(T, b, float(np.linalg.norm(Q[2] - b)) * 1.02, 172, 8, .28, (1, .07, .24), 1.0, 0, 4, .75, .8, .75)

    def ap(T):
        for q in Q:
            LB.eclat(T, q, .030, (2.8, 1.5, 1.8), .9, .12, 25)
        fumee(T, sstep(-.30, -1.0, Y + .12 * bruit(X * 2, Y * 2, 3, 8)) * .9, (.010, .004, .010), (.22, .05, .10), 6, 2.0, (-.3, 1), .75, .7)
        etincelles(T, 30, b, 1.8, (1, .12, .3), 6, 90, .7, .005, .05, 2.2, .3)
    P_("s_assassin", o, (.60, .06, .18), 44, cle=(1, .95, .97), kc=3.8, g=(1, .30, .45), kg=9, d=(.70, .55, 1), kd=9, k=1.1, foyer=(0, 0), av=av, ap=ap, expo=1.5)


def soleret_(plaque_="acier_c", bord="or_", dessous="nuit_", pas=.5):
    """Pied d'acier : soleret a lames, greve, genouillere a pointe. Pointe vers -Y, semelle a z = 0."""
    v, g = OB.chausse(52, [12.5, 11.0, 8.4, 8.0], [(0, -7, 7.6), (0, -19, 6.0), (0, -30, 4.2)], [8.0, 8.0, 7.2, 3.0], -40, 1.05, pas, 0.0, 18.0)
    Y_, Z_ = v.Y, v.Z
    s = ((-(Y_ - 6) * .92 + (Z_ - 8) * .42) / 6.2)
    pied = sstep(18, 12, Z_ + .35 * Y_)
    D = g.D - (1.2 + 1.5 * (1 - s % 1)) * pied - (1 - pied) * (1.9 - .035 * np.abs(v.X) ** 1.4 * (Y_ < 0))
    D = D + (1 - pied) * 1.1 * np.exp(-((np.abs(Z_ - 21) - 1.6) / .7) ** 2)
    cr = np.exp(-(v.X / 1.5) ** 2) * (Y_ < 4)               # arete du devant
    D = D - 1.5 * cr
    o = [v.mesh(smax((D + bruit_v(v, 4, .3, 3)).astype(np.float32), B(v, np.maximum(1.0 - Z_, Z_ - 53)), .5).astype(np.float32), M[plaque_], 60000)]
    o += OB.semelle(v, (g.D - 1.6).astype(np.float32), dessous, 2.6, 5.0, 1.8)
    for z, r in ((53, 13.4), (24.5, 10.6)):
        o.append(v.mesh(bead(B(v, D), B(v, Z_ - z + .4 + (.10 * Y_ if z > 40 else .05 * Y_)), .95).astype(np.float32), M[bord], 5000))
    o.append(LC.cone((0, -9, 48), (0, -1, .35), 13, 4.4, bord, (0, 0, .25)))
    for i in range(4):
        for x in (-1, 1):
            P = v.onto(D.astype(np.float32), [(x * 30, -4 - i * 6.2, 8.5 - i * 1.0)], (x, 0, 0), .2, 32)[0]
            o.append(boule(P, 1.25, bord, 2))
    return o


@cle("s_tank")
def s_tank():
    """Un pied d'acier fend le sol."""
    base()
    metaux_()
    ferre("nuit_", (.035, .036, .048))
    roche("terre_", (.016, .012, .012))
    o = soleret_()
    o.append(lathe([(10.5, 48), (13.2, 53), (14.6, 60), (15.4, 72), (16.5, 100)], 60, M["nuit_"], cap=False))
    o += [place(bague_plate(14.9 + i * .5, 1.0, 1.6, "acier_c"), (0, 0, 61 + i * 7)) for i in range(4)]
    TR = (((0, 8, 0), (0, 0, -58), 1.34), ((-1, -6, -36), (0, 7, 0), 1.0))
    tr(o, *TR)
    s_ = sol(23, "terre_", R=(16, 32, 52, 78, 108), N=(6, 11, 17, 22, 26), h=16, leve=26, creux=9)
    pose(s_, (0, -4, -47))
    s_ += LC.eclats(12, (0, -20, -10), 54, 6.5, 5, "terre_")
    vue(53, 36, 13)
    point((4, -8, -44), (1, .42, .08), 120, 6)
    point((0, -46, -34), (1, .42, .08), 22, 6)
    b = proj([(0, -14, -38)])[0]
    am = [(0, (.05, .010, .001)), (.25, (.45, .09, .010)), (.55, (1.6, .52, .05)), (.82, (2.5, 1.25, .25)), (1, (3.0, 2.2, 1.0))]
    kw = {}

    def av(T):
        rayons(T, b, (2.0, .80, .16), .9, 5, 6, 1.3)
        halo(T, b, .85, (1.1, .42, .06), .7, 1.5)
        fumee(T, sstep(.10, -.55, Y + .25 * bruit(X * 2, Y * 2, 3, 5)) * .8, (.040, .024, .016), (.46, .28, .16), 6, 2.0, (-.4, .9), .7)

    def ap(T):
        for i, a in enumerate((8, 48, 128, 170, 205, 250, 292, 335)):
            a = math.radians(a)
            u = np.array((math.cos(a), math.sin(a) * .42))
            P = ligne_brisee(b + u * .16, b + u * 1.05, 70 + i, .14, 5)
            q = distance(P)
            m = sstep(b[1] + .16, b[1] - .02, Y)
            T.ajoute((np.exp(-(q / .009) ** 2) * 1.5 + np.exp(-q / .030) * .35) * m, (2.6, 1.0, .18))
        halo(T, b, .30, (2.2, .95, .22), .55, 1.4, .5)
        etincelles(T, 60, b, 1.3, am, 6, 90, .9, .0065, .07, 2.5, .15)
    P_("s_tank", o + s_, (.55, .34, .16), 45, cle=(1, .95, .86), kc=3.8, g=(.62, .80, 1), kg=8, d=(1, .62, .28), kd=9, k=1.2, foyer=(0, -.15), av=av, ap=ap, expo=1.5)


@cle("s_soutien")
def s_soutien():
    """Des lucioles dans un bocal ouvert."""
    base()
    verre("verre_b", (.80, .95, .80), 1.0)
    bois("liege", (.150, .080, .036), hi=1.7)
    laiton()
    corde_m = "chanvre"
    matiere(corde_m, (.330, .230, .120), .85, relief=.6, ech=.05, ao=4, clair=(.80, .62, .36))
    matiere("mousse_", (.045, .110, .022), .95, relief=1.0, ech=.06, ao=4, clair=(.30, .46, .10), ar=1.2)
    pr = [(.01, -34), (19, -34), (24, -31.5), (25.5, -26), (25.5, 10), (23.5, 17), (17, 22), (15.6, 25), (15.6, 31), (18.0, 32.5), (18.0, 35), (16.4, 35.6)]
    q = spline([(a, b, 0) for a, b in pr], 70)[:, :2]
    ja = lathe([(max(.01, a), b) for a, b in q], 90, M["verre_b"], cap=False)
    o = [ja, tours(16.2, 3, 1.5, corde_m)]
    place(o[-1], (0, 0, 24.5))
    o += [tu([(12, -12, 26), (17, -17, 20), (20, -19, 10), (18, -20, 2)], [1.4, 1.3, 1.2, .8], 7, corde_m, 24), tu([(12, -12, 26), (20, -14, 23), (24, -14, 14)], [1.4, 1.2, .8], 7, corde_m, 20)]
    m = lathe([(.01, -33), (18, -33), (23.5, -30.5), (24.6, -26), (20, -22), (10, -19.5), (.01, -19)], 60, M["mousse_"])
    P = getV(m)
    setV(m, P + (0, 0, 1) * (1.8 * fbm(P / 5, 4, 3) * (P[:, 2] > -29))[:, None])
    o.append(m)
    g = rg(7)
    for i in range(16):                                     # brins d'herbe
        a, r = g.uniform(0, 6.3), g.uniform(3, 18)
        x, y = math.cos(a) * r, math.sin(a) * r
        o.append(tu([(x, y, -22), (x * 1.05, y, -14 + g.uniform(0, 5)), (x * 1.2 + g.normal() * 3, y, -8 + g.uniform(0, 14))], [.8, .7, .1], 5, "mousse_", 10))
    li = tr([bosse_(lathe([(.01, -6), (13.6, -6), (15.0, -4), (16.0, 4), (15.2, 6), (.01, 6.4)], 50, M["liege"]), .6, 4)], ((0, 0, 0), (62, 0, -28), 1), ((29, -14, -30), (0, 0, 0), .84))
    TR = (((-4, 0, -6), (0, 0, 0), .98),)
    tr(o, *TR)
    vue(53, 32, 9)
    L = [(-8, -4, 4), (9, -8, -6), (2, 0, 14), (-13, -6, -12), (13, -4, 8), (-2, -10, -4), (4, -6, 26), (-6, 0, 36), (8, -4, 47), (-20, -6, 48), (24, -10, 38), (-34, -8, 30), (38, -6, 14), (-2, -6, 58)]
    for p in L[:7]:
        point(tuple(np.array(p) + (-4, 0, -6)), (.75, 1, .25), 7, 2)
    Q = [pt(p, *TR) for p in L]
    ja_ = (1.25, 1.35, .22)

    def av(T):
        au_sol(-.72, .8, .12, .7)(T)
        halo(T, (-.05, .05), .85, (.30, .55, .06), .75, 1.6)
        for p in Q[:7]:
            halo(T, p, .16, ja_, .5, 1.3)

    def ap(T):
        for i, p in enumerate(Q):
            s = 1.0 if i < 7 else .85
            halo(T, p, .15 * s, ja_, .75, 1.3)
            halo(T, p, .035 * s, (3.0, 3.0, 1.6), 1.6, 1.8)
            for w in (1, -1):                               # deux ailes de lumiere
                u = np.array((math.cos(.6 + i), math.sin(.6 + i))) * .045 * s
                n = np.array((-u[1], u[0])) * w
                I, _, _ = trait([p, p + n * .8 + u * .4, p + n * 1.3 + u * 1.0], [.004, .016 * s, .002], 8)
                T.ajoute(np.clip(I, 0, 1) * .8, (1.6, 1.8, .9))
        for i in (6, 7, 8, 9, 10):
            a = Q[i]
            I, t, _ = trait([(Q[6] if i > 6 else Q[2]) * .8 + a * .2, (Q[6] + a) / 2 + (.05, .02), a], [.001, .006, .010], 14)
            T.ajoute(np.clip(I, 0, 1) * t * .5, ja_)
    P_("s_soutien", o + li, (.14, .36, .20), 46, cle=(.85, .95, 1), kc=2.6, g=(.55, .85, 1), kg=9, d=(.75, 1, .45), kd=8, amb=(.07, .09, .11), vrai=True, k=.95, av=av, ap=ap, expo=1.25, spp=110)


# ================================================================== Armes evoluees
@cle("e_couteaux")
def e_couteaux():
    """Une tempete de couteaux d'or."""
    base()
    riches()
    mk("lame_o", (.86, .50, .13), .20, 1.0, lo=.35, hi=1.6, edge=1.4, cavity=.9, ao=5)
    cuir_("cuir_v", (.090, .024, .200))
    o, B_ = [], []
    for n, R, s, y, f in ((7, 33, .56, -12, 10), (6, 21, .40, 6, 38), (5, 11, .27, 18, 70)):
        for i in range(n):                                  # trois rondes de couteaux qui s'ouvrent en tournoyant
            a = math.radians(f + i * 360 / n)
            c = np.array((math.cos(a) * R, y + 3 * math.sin(i * 2.3), math.sin(a) * R))
            d = a - .72
            k = couteau_("lame_o", "cuir_v", "or_s", "vio")
            for w in k[:1] + k[5:]:
                P = getV(w)
                P[:, 0] *= 1.45
                setV(w, P)
            T1 = ((0, 0, -16), (0, 0, 24 - i * 11), s)
            T2 = (tuple(c), (0, 90 - math.degrees(d), 0), 1)
            o += tr(k, T1, T2)
            B_.append((T1, T2, s))
    vue(52, 32)
    Q = [(pt((0, 0, -36), a, b), pt((0, 0, 70), a, b), s) for a, b, s in B_]
    vi = (1.0, .42, 2.4)

    def av(T):
        for R, a, w in ((1.05, 40, .34), (.82, 210, .30), (.55, 330, .22), (1.18, 160, .22)):
            arc(T, (0, 0), R, a + 200, a, w, (.55, .16, 1.0), .96, 10, int(a), .85, 1.2, .8)

    def ap(T):
        for i, (a, b, s) in enumerate(Q):
            if i < 7:
                LB.eclat(T, b, .035 * s / .5, (3.0, 2.3, 1.2), .9, .13, 25 * i)
        halo(T, (0, 0), .30, (2.0, 1.2, .5), .55, 1.4)
        arc(T, (0, 0), 1.0, 250, 110, .07, (.62, .20, 1.0), .96, 10, 4, .8, 1.0, .75)
    EV_("e_couteaux", o, 61, ray=.7, foyer=(0, 0), av=av, ap=ap)


@cle("e_meules")
def e_meules():
    """Une roue de moulin geante faite de meules."""
    base()
    riches()
    pierre_("meule", (.170, .140, .175), hi=2.0, patine=(.12, .07, .20), seuil=.60)
    o = []
    for i in range(8):
        a = i * PI / 4 + .2
        k = meule_(13.2, 5.0, 20 + i, "meule", "or_", 6)
        k.append(boule((0, -5.5, 0), (3.6, 2.6, 3.6), "vio", 3))
        o += tr(k, ((math.cos(a) * 34, 0, math.sin(a) * 34), (0, i * 40, 0), 1))
        o.append(tu([(math.cos(a) * 9, 0, math.sin(a) * 9), (math.cos(a) * 21, 0, math.sin(a) * 21)], [3.4, 2.2], 10, "or_", 8))
        b = a + PI / 8
        o.append(boule((math.cos(b) * 47.5, 0, math.sin(b) * 47.5), (3.2, 3.2, 3.2), "or_s", 3))
    o += tr([bague_plate(48.5, 1.8, 6.0, "or_"), bague_plate(20.0, 1.5, 5.0, "or_s")], ((0, 0, 0), (90, 0, 0), 1))
    o += tr(meule_(10.5, 7.5, 9, "or_s", "or_", 6), ((0, -2, 0), (0, 0, 0), 1))
    o += LC.serti((0, -11, 0), 5.0, "vio", "or_", facettes=8)
    TR = (((0, 0, 0), (0, 0, 30), .93), ((0, 0, 0), (-10, 0, 0), 1), ((-2, 0, 1), (0, 0, 0), 1))
    tr(o, *TR)
    vue(52, 32)
    c = pt((0, 0, 0), *TR)

    def av(T):
        arc(T, c, 1.02, 200, -40, .30, (.55, .16, 1.0), .88, 0, 3, .9, 1.2, .8)
        arc(T, c, 1.05, 20, -200, .24, (.55, .16, 1.0), .88, 0, 6, .8, 1.2, .8)

    def ap(T):
        for i in range(8):
            a = i * PI / 4 + .2
            halo(T, pt((math.cos(a) * 34, -7, math.sin(a) * 34), *TR), .10, (1.0, .35, 2.4), .55, 1.4)
        LB.eclat(T, pt((0, -14, 0), *TR), .05, (2.2, 1.4, 3.0), 1.0, .22, 20)
    EV_("e_meules", o, 62, foyer=tuple(c), av=av, ap=ap)


def arbre_(T, p, a, l, w, n, seed, coul, sous=.70, ouv=.48, L=None):
    """Arbre de foudre : segments brises qui se divisent."""
    top = L is None
    L = [] if top else L
    g = rg(seed)
    q = p + np.array((math.cos(a), math.sin(a))) * l
    L.append((ligne_brisee(p, q, seed, .14, 4), w))
    if n:
        for i, s in enumerate((-1, 1) if n > 1 or g.random() > .3 else (-1, 0, 1)):
            arbre_(T, q, a + s * ouv * g.uniform(.65, 1.25) + g.normal() * .08, l * sous * g.uniform(.85, 1.15), w * .66, n - 1, seed * 3 + i + 1, coul, sous, ouv, L)
        if n > 2:
            m = p + (q - p) * g.uniform(.4, .7)
            arbre_(T, m, a + g.choice((-1, 1)) * ouv * 1.6, l * sous * .7, w * .45, n - 2, seed * 5 + 9, coul, sous, ouv, L)
    if top:
        F, H = np.zeros((S, S), np.float32), np.zeros((S, S), np.float32)
        for P, w_ in L:
            d = distance(P)
            F = np.maximum(F, np.exp(-(d / w_) ** 2.2))
            H = np.maximum(H, np.exp(-d / (w_ * 3.2)) * min(1, w_ / .008))
        T.ajoute(H * .75, coul)
        T.ajoute(F, (1.8, 1.7, 2.2))
    return L


@cle("e_eclair")
def e_eclair():
    """L'arbre de foudre renverse."""
    base()
    riches()
    matiere("cuivre_", (.800, .400, .110), .22, 1.0, lo=.45, hi=1.5, clair=(1.0, .78, .42), sombre=(.050, .014, .010), creux=.95, ao=6, relief=.25, rayures=.4, ech=.06)
    o = [aiguille_(74, 5.6)]
    t = np.linspace(0, 1, 200)
    a = t * 2 * PI * 6
    o.append(tu(np.stack([np.cos(a) * 6.6, np.sin(a) * 6.6, -12 + 24 * t], 1), 1.1, 7, "vif"))
    o.append(bague(16, 6.0, 2.4, "or_"))
    o.append(bague(-15, 6.8, 2.4, "or_"))
    o += tr([place(rond(27, 1.7, "or_", (0, 0, 0), n=90, seg=10), (0, 0, 0), (90, 0, 0))], ((0, 0, 3), (14, 0, 0), 1))
    for i in range(8):
        b = i * PI / 4
        o += tr([boule((0, 0, 0), (2.6, 2.6, 2.6), "vio", 3)], ((math.cos(b) * 27, math.sin(b) * 27, 0), (0, 0, 0), 1), ((0, 0, 3), (14, 0, 0), 1))
    TR = (((0, 0, 0), (0, 180, 0), 1.0), ((0, 0, 33), (0, 0, 0), .92))
    tr(o, *TR)
    vue(54, 32, 6)
    p = pt((0, 0, 37), *TR)
    point(tuple(place_pts(np.array([(0., -8, 30)]), *TR)[0]), (.65, .35, 1), 34, 4)
    vi = (.85, .34, 2.3)

    def av(T):
        halo(T, p - (0, .35), .90, (.45, .16, 1.3), .7, 1.6)
        fumee(T, sstep(.25, 1.0, Y + .20 * bruit(X * 2.4, Y * 2.4, 4, 3)), (.030, .016, .070), (.55, .30, .85), 5, 1.9, (-.3, -.9), .8, .9)

    def ap(T):
        arbre_(T, p + (0, .02), -PI / 2, .40, .024, 5, 4, vi, .76, .50)
        LB.eclat(T, p, .075, (2.6, 2.2, 3.0), 1.2, .32, 45)
    EV_("e_eclair", o, 63, ray=.35, foyer=(0, .30), av=av, ap=ap, braises=30, disque_=.7)


@cle("e_braises")
def e_braises():
    """Une route de lave fendue s'en va vers l'horizon."""
    base()
    riches()
    nacre("sol_b", 1.0, .75)
    n, m = 420, 460
    u = np.linspace(-1, 1, n)
    t = np.linspace(0, 1, m) ** 1.5
    U, V = np.meshgrid(u, t)
    A_, B2 = U * (60 + 150 * V), -62 + 330 * V
    ctr = 9 * np.sin(B2 / 42) + 13 * V                       # la route serpente
    e = A_ - ctr
    n1, n2 = bruit(A_ / 24, B2 / 24, 5, 3), bruit(A_ / 7, B2 / 7, 4, 5)
    larg = 21 + 5 * n1
    pave = np.minimum(np.abs(((e + 3 * n2) / 13 + .5 * (np.floor(B2 / 15) % 2)) % 1 - .5) * 13, np.abs((B2 + 3 * n1) / 15 % 1 - .5) * 15)
    joint = np.exp(-((6.6 - np.minimum(pave, 6.6)) / 1.0) ** 2) * 0 + sstep(1.3, .3, np.minimum(np.abs(((e + 3 * n2) / 13 + .5 * (np.floor((B2 + 3 * n1) / 15) % 2)) % 1 - .0) * 13, 13 - ((e + 3 * n2) / 13 + .5 * (np.floor((B2 + 3 * n1) / 15) % 2)) % 1 * 13))
    joint = np.maximum(joint, sstep(1.4, .4, np.minimum(((B2 + 3 * n1) / 15 % 1) * 15, 15 - ((B2 + 3 * n1) / 15 % 1) * 15)))
    route = sstep(larg + 1.5, larg - 1.0, np.abs(e))
    fente = np.abs(e - 5 * bruit(B2 / 14, B2 * 0 + 3, 4, 9) * 2.0 - 2 * n2) - (3.2 + 2.6 * np.clip(bruit(B2 / 20, B2 * 0 + 7, 3, 2) + .4, 0, 2))
    fe = sstep(1.2, -.8, fente)
    cr = np.abs(bruit(A_ / 13 + .4 * n1, B2 / 13, 4, 15))
    ch = np.maximum(route * joint * (.62 + .3 * n1), fe * (.80 + .35 * n2))
    ch = np.maximum(ch, np.exp(-(cr / .028) ** 2) * sstep(60, 18, np.abs(e)) * (1 - route) * .75)
    ch = np.clip(np.maximum(ch, .45 * np.exp(-np.maximum(fente, 0) / 2.4)), 0, 1)
    Z = 2.0 * n1 * route + (1 - route) * (1.5 + 7 * np.clip(n1 + .2, 0, 2) + 2.4 * n2 + 5 * sstep(larg, larg + 14, np.abs(e))) - 5 * fe - 1.2 * joint * route + route * n2 * .7
    g = np.array((.030, .020, .046)) * (1 + .9 * n1 + .7 * n2)[..., None] * (1 - .35 * route)[..., None] + route[..., None] * np.array((.020, .010, .006))
    F = rampe(ch, [(0, (.02, .004, .004)), (.25, (.36, .026, .010)), (.55, (.96, .20, .014)), (.80, (1.0, .52, .07)), (1, (1.0, .84, .40))])
    k = sstep(.05, .25, ch)[..., None]
    o = mesh("sol", np.stack([A_, B2, Z], -1).reshape(-1, 3), [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)], M["sol_b"])
    set_col(o, "peint", np.concatenate([np.clip(g * (1 - k) + F * k, 0, 1), k * ch[..., None] ** 1.3 * 2.4], 2).reshape(-1, 4).astype(np.float32))
    o = [o]
    gr = rg(3)
    roche("roc", (.050, .032, .080))
    for i in range(14):                                     # eperons de roche de chaque cote
        s = 1 if i % 2 else -1
        y = -34 + i * 15
        q = taille(gr.uniform(20, 34) * (1 + i * .05), gr.uniform(5, 9), i, "roc", 5)
        o.append(place(q, (s * (38 + i * 3.0 + gr.uniform(0, 9)), y, 5), (gr.uniform(-14, 14), s * gr.uniform(4, 24), gr.uniform(0, 90))))
    tr(o, ((0, 14, -14), (0, 0, 0), 1))
    vue(52, 44, 24)
    P = [proj(np.array([(9 * math.sin(y / 42) + 13 * (y + 62) / 330 + x, y + 14, -12)]))[0] for x, y in ((16, -40), (-17, -34), (19, -8), (-14, 2), (17, 28), (-10, 40))]
    h = proj(np.array([(0, 285, -8)]))[0][1]

    def av(T):
        s = (0.12, h + .10)
        halo(T, s, .55, (2.2, 1.15, .28), 1.0, 1.4)
        fumee(T, sstep(h - .1, h + .5, Y) * .8, (.020, .010, .050), (.55, .22, .60), 5, 1.7, (.1, -1), .8, .75)
        halo(T, s, .30, (2.6, 1.7, .6), .8, 1.6)

    def ap(T):
        halo(T, (.12, h + .02), .55, (1.6, .75, .20), .45, 1.5, .45)
        for i, q in enumerate(P):
            s = 1.0 - i * .13
            feu(T, langues(tuple(q), 90, 2, .30 * s, .036 * s, .20, 21 + i, .3), FEU, 5 + i, .06, .75, 2.6, .5, .25, .7)
        etincelles(T, 46, (0, -.2), 1.3, FEU, 6, 90, .7, .0055, .05, 2.4, .2)
    EV_("e_braises", o, 64, ray=.8, foyer=(.10, .45), av=av, ap=ap, kg=3, kd=5, kc=1.8, cle=(.75, .65, 1), ombre=.3, braises=24, detail=1.2)


def lune_(R, mat, seed=3, sub=6, n=26):
    """Lune pleine criblee de crateres."""
    o = ico(sub, M[mat])
    P = getV(o)
    g = rg(seed)
    e = .030 * fbm(P * 1.6 + 5, 5, seed)
    for i in range(n):
        d = g.normal(size=3)
        d[1] = -abs(d[1]) - .2
        d /= np.linalg.norm(d)
        r = .06 + .26 * g.random() ** 2.6
        q = np.arccos(np.clip(P @ d, -1, 1)) / r
        e = e + r * (-.17 * np.clip(1 - q ** 2, 0, 1) + .060 * np.exp(-((q - 1.04) / .16) ** 2))
    setV(o, P * (1 + e)[:, None] * R)
    smooth(o)
    return o


@cle("e_lune")
def e_lune():
    """Six croissants en ronde autour de la lune pleine."""
    base()
    riches()
    pierre_("lune_", (.700, .610, .640), hi=1.35, relief=.4)
    mk("lune_or", (.80, .43, .11), .26, 1.0, lo=.35, hi=1.7, edge=1.3, cavity=.92, ao=6)
    acier("fil_l", (.480, .300, .900), .16, .5, 1.6, edge=1.8)
    o = [lune_(20, "lune_")]
    TT_ = []
    for i in range(6):
        a = i * 60 + 12
        k = croissant_(16.5, 7.4, 13.2, 3.4, "lune_or", "fil_l", 2.7, i, 4, .36)
        T1 = ((0, 0, 0), (12, 0, -12), 1.0)
        T2 = ((math.cos(math.radians(a)) * 37, -4, math.sin(math.radians(a)) * 37), (0, -a + 205, 0), 1)
        o += tr(k, T1, T2)
        TT_.append((T1, T2))
    tr(o, ((0, 0, 0), (-6, 0, 0), .97))
    vue(53, 32)
    Q = [pt((5.5, 0, 15.6), *t) for t in TT_]

    def av(T):
        halo(T, (0, 0), .55, (1.3, .75, 2.2), .75, 1.5)
        for i in range(6):
            a = i * 60 + 12
            arc(T, (0, 0), .74, a - 66, a + 14, .34, (.55, .17, 1.0), 1.0, 0, i, .75, 1.1, .75)

    def ap(T):
        halo(T, (0, 0), .50, (1.3, .9, 1.8), .28, 1.8)
        for i, q in enumerate(Q):
            LB.eclat(T, q, .028, (3.0, 2.3, 1.3), .9, .11, 25 * i)
    EV_("e_lune", o, 65, ray=.8, foyer=(0, 0), av=av, ap=ap)


@cle("e_ronces")
def e_ronces():
    """La gueule de ronces et de fleurs."""
    base()
    riches()
    matiere("ronce", (.034, .018, .052), .45, lo=.4, hi=3.0, trame=(1, 1, .3), relief=.8, ech_r=.8, creux=.95, ao=6, clair=(.34, .22, .48), vernis=.3, ar=1.6)
    nacre("nacre", 1.0, .5)
    mk("coeur_f", (.55, .24, .03), .5, emis=.15)
    g = rg(5)
    o = []
    X_ = lambda a, R, r: (math.cos(a) * R, 0, math.sin(a) * r)
    for i in range(7):                                      # levres : ronces tressees en gueule beante
        a = np.linspace(0, 2 * PI, 27)
        f = i * 2 * PI / 7
        P = [np.array(X_(q, 35 + 5.0 * math.cos(3 * q + f), 29 + 5.0 * math.cos(3 * q + f))) + (0, -4 + 8 * math.sin(3 * q + f), 3 * abs(math.cos(q)) ** 2) for q in a]
        o += ronce_(P, 4.4, 4.0, 16, 11 + i, "ronce", "or_s", (5, 9), 1.0, 3)
    for s in (1, -1):                                       # crocs d'or
        for j in range(8):
            q = math.radians(90 + (j - 3.5) * 19) * s
            p = np.array(X_(q, 32, 27))
            l = (36 if j in (2, 5) else 22 if j in (1, 3, 4, 6) else 14) * (1 if s > 0 else .86)
            d = np.array((-p[0] * .012 + g.normal() * .06, -.30, -s))
            o.append(epine(p + (0, -8, 0), d, l, l * .17, "or_", (0, .18, 0)))
            o.append(rond(l * .17, .9, "ronce", tuple(p + (0, -9, -s * 1.0)), (90, 0, 0), n=20, seg=6))
    for i, (x, z, r) in enumerate(((-37, 30, 15), (40, 24, 12), (-42, -20, 11), (35, -31, 16), (4, 43, 11), (-8, -41, 10))):
        o += TT.fleur((x, -17, z), r, (x * .010, -1, z * .010), ((.16, .015, .42), (.66, .24, .95)), "coeur_f", i, 6)
    tr(o, ((0, 0, 0), (0, 0, 10), 1.0), ((0, 0, 0), (0, -6, 0), 1))
    vue(53, 32)
    point((0, 6, 0), (.60, .22, 1), 60, 8)

    def av(T):
        q = np.hypot(X / .62, Y / .52)
        T.assombrit(.85 * sstep(1.15, .75, q))
        halo(T, (0, 0), .52, (.95, .26, 2.3), 1.1, 1.3, .85)
        halo(T, (0, 0), .20, (2.4, 1.4, 3.0), .9, 1.5, .85)

    def ap(T):
        LD.poussiere(T, 26, (2.4, 1.2, 2.8), 6)
    EV_("e_ronces", o, 66, ray=.7, foyer=(0, 0), av=av, ap=ap, kc=3.8)


@cle("e_essaim")
def e_essaim():
    """Un nuage de papillons blancs lumineux."""
    base()
    riches()
    dore("fil_o", (.90, .52, .14), .24, hi=1.3, rayures=0, relief=.1)
    nacre("membrane", 1.6, .5)
    g = rg(8)
    o = []
    L = [((4, -22, -2), 14, -16, .74, (38, 22), 0)]
    for i in range(13):
        q = i / 12
        a, R = i * 2.4 + .6, 27 + 24 * q ** .8
        L.append(((math.cos(a) * R * 1.02, g.uniform(-14, 22), math.sin(a) * R + 2), math.degrees(-a) + 90 + g.uniform(-50, 50), g.uniform(-40, 25), g.uniform(.26, .46), (g.uniform(5, 58), g.uniform(5, 40)), i + 1))
    for c, a, inc, s, ou, sd in L:
        o += tr(papillon_(ou, "fil_o", ((.50, .36, .80), (.92, .88, .96)), (.10, .42), "or_", 1.0 if sd == 0 else 1.5, 2, sd, leger=sd > 0), ((0, 0, 0), (inc, 0, 0), s), (c, (0, a, 0), 1))
    vue(52, 32)
    c = proj([(4, -22, -2)])[0]

    def av(T):
        halo(T, c, .70, (.34, .12, 1.2), .40, 1.6)
        fumee(T, np.exp(-(np.hypot(X, Y) / .75) ** 3) * .5, (.03, .012, .09), (.36, .16, .85), 5, 2.0, (-.5, .8), .8, .7)

    def ap(T):
        halo(T, c, .40, (1.2, .95, 1.6), .05, 1.5)
        LD.poussiere(T, 50, (2.8, 2.3, 1.6), 7)
    EV_("e_essaim", o, 67, c=(.24, .07, .70), ray=.28, disque_=.45, foyer=(0, 0), av=av, ap=ap, kc=2.6, expo=1.05, k=1.0)


@cle("e_onde")
def e_onde():
    """La cloche enorme, felee : la lumiere s'en echappe."""
    base()
    riches()
    matiere("bronze", (.420, .200, .050), .30, 1.0, lo=.38, hi=1.7, clair=(1.0, .78, .40), sombre=(.050, .018, .010), patine=(.170, .060, .240), seuil=.62, creux=.95, ao=8, relief=.35, rayures=.3, ech=.05)
    R, h = 42, 74
    o = cloche_(R, h, "bronze", "or_s", 3)
    pr = [(R * 1.02, 0), (R * 1.06, h * .02), (R * 1.00, h * .07), (R * .86, h * .20), (R * .74, h * .40), (R * .67, h * .62), (R * .60, h * .80), (R * .42, h * .93)]
    q = spline([(a, b, 0) for a, b in pr], 80)[:, :2]
    ry = lambda z: float(np.interp(z, q[:, 1], q[:, 0]))
    S_ = lambda x, z, e=.6: (x, -math.sqrt(max(1, (ry(z) + e) ** 2 - x * x)), z)
    F = [(-3, 0), (2, 8), (-4, 16), (5, 25), (-1, 34), (8, 43), (4, 52), (10, 61)]
    P = np.array(F, float)
    Pf = np.concatenate([np.linspace(a, b, 9)[:-1] for a, b in zip(P, P[1:])] + [P[-1:]])
    Pf[:, 0] += .7 * np.sin(np.arange(len(Pf)) * 2.1)
    o.append(tu([S_(x, z, .9) for x, z in Pf], np.linspace(3.4, .5, len(Pf)), 8, "vif", None, False))
    o.append(tu([S_(x, z, .2) for x, z in Pf], np.linspace(4.6, 1.0, len(Pf)), 8, "nuit", None, False))
    for i, l in ((14, ((2, 8), (12, 12), (17, 19), (25, 22))), (3, ((5, 25), (-8, 30), (-14, 40), (-22, 42))), (5, ((8, 43), (17, 47), (21, 55)))):
        o.append(tu([S_(x, z, .8) for x, z in np.array([np.array(a) + (np.array(b) - a) * t for a, b in zip(l, l[1:]) for t in np.linspace(0, 1, 6)])], np.linspace(1.6, .3, (len(l) - 1) * 6), 7, "vif", None, False))
    for i in range(14):                                     # gemmes sur le bord
        a = i * 2 * PI / 14 + .22
        o += LC.serti((math.cos(a) * R * .845, math.sin(a) * R * .845, h * .235), 3.4, "vio", "or_", (90, 0, math.degrees(a) + 90))
    TR = (((0, 0, -38), (0, 0, 0), 1.0), ((0, 0, 0), (-7, 0, 0), 1), ((0, 0, -3), (0, 5, 0), .98))
    tr(o, *TR)
    vue(53, 34)
    L = [pt(S_(x, z), *TR) for x, z in P]
    point(tuple(place_pts(np.array([(0., -52, 18)]), *TR)[0]), (.70, .36, 1), 9, 5)
    vi = (1.5, .70, 3.0)

    def ap(T):
        for i, p in enumerate(L[:-1]):
            for j, a in enumerate((-160, -128, -96, -62, -28)):
                a = math.radians(a + i * 5 + 6 * math.sin(i * 7 + j))
                l = (.95 - .08 * i)
                faisceau(T, p, p + np.array((math.cos(a), math.sin(a))) * l, .012, .085, vi, .085, i * 5 + j, .2)
            halo(T, p, .15, vi, .16, 1.4)
        T.ajoute(np.exp(-(distance(np.array(L)) / .014) ** 2) * .7, (2.4, 1.9, 3.0))
    EV_("e_onde", o, 68, foyer=(0, .15), ap=ap, ray=1.0, kc=2.6, kg=6, kd=8, expo=1.1)


@cle("e_lance")
def e_lance():
    """Une foret de lances de glace."""
    base()
    riches()
    gemme("glace", (.050, .040, .34), (.36, .50, 1.0), (.95, .97, 1), 1.9, .06, .05, .45)
    roche("roc", (.024, .018, .050))
    o = []
    g = rg(4)
    BT = []
    for i, (x, y, a, l, w) in enumerate(((0, -16, 3, 104, 11), (-17, -8, -15, 88, 9), (19, -6, 20, 92, 9.5), (-30, 2, -31, 78, 8), (34, 4, 36, 76, 8), (-10, 12, -9, 108, 8), (11, 14, 11, 112, 8), (-24, 18, -23, 98, 7), (27, 18, 26, 98, 7), (-40, 8, -48, 60, 6.5), (43, 8, 52, 58, 6.5), (2, 24, -2, 122, 7))):
        k = lance_glace(l, w, 10 + i, eclats_=i < 5)
        if i < 5:
            k += [bague(l * .11, 3.6, 2.2, "or_"), boule((0, -3.4, l * .11), (1.8, 1.4, 2.0), "vio", 3)]
        T_ = (((0, 0, l / 2), (0, 0, g.uniform(0, 60)), 1), ((x * .62, y, -50), (0, a, 0), 1))
        o += tr(k, *T_)
        BT.append((T_, l))
    for i in range(20):                                     # givre et rocs au pied
        a = g.uniform(-1, 1)
        k = taille(g.uniform(12, 24), g.uniform(3, 6), 60 + i, "glace" if i % 2 else "roc", 5)
        o.append(place(k, (a * 50, -22 + g.uniform(-4, 14), -46), (g.uniform(-20, 10), a * 60, g.uniform(0, 90))))
    TR = (((0, 0, -3), (0, 0, 0), .90),)
    tr(o, *TR)
    vue(53, 34, 3)
    Q = [pt((0, 0, l / 2), *t, *TR) for t, l in BT]

    def av(T):
        fumee(T, sstep(.1, -.9, Y + .2 * bruit(X * 2, Y * 2, 3, 5)) * .9, (.03, .02, .09), (.45, .40, 1.0), 5, 2.0, (-.4, .9), .8, .7)

    def ap(T):
        for i in (0, 1, 2, 3, 4, 11):
            LB.eclat(T, Q[i], .032, (2.6, 2.6, 3.0), .9, .13, 20 * i)
        fumee(T, sstep(-.62, -1.05, Y + .1 * bruit(X * 3, Y * 3, 3, 9)) * .8, (.10, .08, .22), (.75, .75, 1.3), 7, 2.4, (-.4, .9), .85, .6)
        LD.flocons(T, 34, 6, .7)
    EV_("e_lance", o, 71, foyer=(0, .10), av=av, ap=ap, kc=2.4, expo=1.0)


@cle("e_bombe")
def e_bombe():
    """Une comete tenue par une chaine."""
    base()
    riches()
    lave("astre", (.075, .030, .050), (1.0, .42, .05), .055, .085, 9.0, seed=3.0)
    c = np.array((10, -4, -10.))
    k = ico(6, M["astre"])
    P = getV(k)
    e = .10 * fbm(P * 1.3 + 2, 4, 3) + .05 * fbm(P * 4 + 2, 4, 5)
    g = rg(6)
    for i in range(9):
        d = g.normal(size=3)
        d /= np.linalg.norm(d)
        q = np.arccos(np.clip(P @ d, -1, 1)) / g.uniform(.22, .42)
        e = e - .07 * np.clip(1 - q ** 2, 0, 1) + .03 * np.exp(-((q - 1.05) / .2) ** 2)
    setV(k, P * (1 + e)[:, None] * 25 + c)
    smooth(k)
    o = [k]
    for tilt, tour in ((24, 0), (-52, 40)):                 # deux tours de chaine autour de l'astre
        L = [np.array((math.cos(a) * 28.4, math.sin(a) * 28.4, 0)) @ rot(tilt, tour, 0).T + c for a in np.linspace(0, 2 * PI, 40)]
        o += chaine(L, 3.4, 1.35, "or_", tour)
    o += chaine([c + (-13, -27, -9), (-16, -26, -26), (-34, -22, -36), (-62, -18, -40)], 4.6, 1.8, "or_", 7)
    o += [place(rond(6.0, 2.2, "or_", (0, 0, 0), n=40, seg=12), tuple(c + (-12, -28, -7)), (0, 0, 20))]
    vue(52, 32)
    p = proj([c])[0]
    u = np.array((-.52, .85))

    def av(T):
        for a, L_, w, co in ((0, 1.7, .40, (.55, .16, 1.35)), (.0, 1.25, .30, (1.9, .60, .10)), (.0, .85, .20, (2.8, 1.7, .5))):
            I, t, q = trait([p + np.array((.45, .40)) * (L_ + .3), p + np.array((.12, .14)), p], [.01, w * .85, w], 14)
            T.ajoute(np.clip(I, 0, 1) ** 1.1 * (.35 + .65 * t) * (.75 + .5 * bruit((X - Y) * 7, (X + Y) * 1.2, 4, 3)), co)
        feu(T, langues(tuple(p + (.10, .12)), 44, 9, 1.05, .11, .42, 7, .2, .25), FEU, 3, .10, .8, 2.2, .55, .4, .8)
        halo(T, p, .50, (1.4, .46, .08), .50, 1.5)

    def ap(T):
        halo(T, p, .40, (1.3, .5, .1), .16, 1.5)
        etincelles(T, 60, p, 1.4, FEU, 5, 46, .8, .0065, .10, 2.4, .15)
    EV_("e_bombe", o, 72, ray=0, disque_=.12, foyer=tuple(p * .6), av=av, ap=ap, braises=20, kc=2.4, kg=7, kd=11, expo=1.15)


@cle("e_tourelle")
def e_tourelle():
    """Quatre automates en rang, canons leves."""
    base()
    riches()
    dore("laiton_", (.720, .400, .110), .26, rayures=.3)
    o, B_ = [], []
    for i in range(4):
        k, b = automate_("laiton_", "nuit", "vio", (.55, -.42, .78), i, True)
        T_ = (((0, 0, 0), (0, 0, -12), .74 - .045 * i), ((-27 + i * 21, -32 + i * 26, -12 + i * 1.2), (0, 0, 0), 1))
        o += tr(k, *T_)
        B_.append((T_, b))
    tr(o, ((-3, 0, 0), (0, 0, 0), 1.04))
    vue(52, 40, 10)
    Q = [pt(b, *t, ((-3, 0, 0), (0, 0, 0), 1.04)) for t, b in B_]
    E = [pt((-7, -19, 5), *t, ((-3, 0, 0), (0, 0, 0), 1.04)) for t, b in B_]
    vi = (1.3, .50, 2.8)

    def av(T):
        T.assombrit(.55 * sstep(-.35, -.62, Y))
        for q in Q:
            faisceau(T, q, q + np.array((.42, 1.0)) * 1.3, .030, .10, vi, .65, 3, .2)
            halo(T, q, .24, vi, .6, 1.4)

    def ap(T):
        for i, (q, e) in enumerate(zip(Q, E)):
            LB.eclat(T, q, .060 - .008 * i, (2.7, 2.2, 3.0), 1.1, .20 - .02 * i, 40)
            halo(T, e, .10, vi, .6, 1.4)
    EV_("e_tourelle", o, 73, ray=.8, foyer=(.05, .0), av=av, ap=ap)


@cle("e_faux")
def e_faux():
    """La faux d'or trace un cercle rouge."""
    base()
    riches()
    matiere("lame_u", (.640, .360, .100), .26, 1.0, lo=.36, hi=1.6, clair=(1.0, .82, .46), sombre=(.050, .016, .012), creux=.92, ao=6, rayures=.4, relief=.35, ech=.10)
    acier("fil_u", (.420, .260, .800), .16, .5, 1.7, edge=2.0)
    mk("frene", (.060, .024, .085), .40, lo=.35, hi=3.4, edge=1.6, streak=(1, 1, .1), bump=.5, scale=.08, cavity=.95, ao=6)
    cuir_("lien", (.40, .22, .06))
    o, P, N, a = faux_("lame_u", "fil_u", "frene", "or_", usee=False)
    o += LC.serti((-3, -4.5, 47), 5.0, "vio", "or_", facettes=8)
    o += LC.serti((30, -4.0, 51), 2.6, "vio", "or_", facettes=8)
    TR = (((-20, 0, 6), (0, 0, 8), 1.0), ((0, 0, 0), (0, -24, 0), .93), ((2, 0, -9), (0, 0, 0), 1))
    tr(o, *TR)
    vue(52, 32)
    Q = proj(place_pts(np.array([(x, 0, z) for x, z in P + N * a[:, None]]), *TR))
    c = np.array((.04, .02))
    R0 = .86
    pal = [(0, (.04, .001, .002)), (.28, (.48, .010, .012)), (.58, (1.7, .06, .04)), (.85, (2.6, .50, .26)), (1, (3.0, 1.6, .9))]
    a1 = math.degrees(math.atan2(*(Q[-1] - c)[::-1]))

    def av(T):
        arc(T, c, R0, a1 + 352, a1, .24, pal, 1.0, 0, 5, 1.15, 1.2, .95)
        arc(T, c, R0, a1 + 352, a1 + 90, .13, pal, 1.0, 0, 9, .8, 1.0, .85)
        for i in range(28):                                 # gouttes arrachees au cercle
            q = math.radians(i * 13 + 5 * math.sin(i * 3))
            p = c + np.array((math.cos(q), math.sin(q))) * (R0 + .06 + .05 * math.sin(i * 5))
            d = np.array((math.cos(q + .9), math.sin(q + .9))) * .06
            I, _, _ = trait([p, p + d], [.012, .001], 5)
            T.ajoute(np.clip(I, 0, 1), (1.6, .07, .05))

    def ap(T):
        arc(T, c, R0, a1 + 150, a1 - 2, .10, pal, 1.0, 0, 7, .75, 1.0, .7)
        LB.eclat(T, Q[-2], .055, (3.0, 2.0, 1.4), 1.1, .22, 60)
        LB.eclat(T, Q[50], .030, (3.0, 2.4, 1.6), .8, .12, 20)
    EV_("e_faux", o, 74, ray=.45, foyer=(.04, .02), av=av, ap=ap, disque_=.75)


@cle("e_encre")
def e_encre():
    """Un tourbillon d'encre efface la page d'un livre."""
    base()
    riches()
    nacre("page_n", .5, .22)
    n = 440
    s = np.linspace(-62, 62, n)
    U, V = np.meshgrid(s, s)
    x, y = U - 2, V + 2
    r, a = np.hypot(x, y), np.arctan2(y, x)
    n1, n2 = bruit(U / 20, V / 20, 5, 3), bruit(U / 5, V / 5, 4, 5)
    lr = np.log(np.maximum(r, 1.5) / 40)
    br_ = np.cos(3 * (a + 2.3 * lr) + .5 * n1)              # trois bras d'encre
    enc = sstep(-.10, .22, br_ - 1.5 * (r / 46) ** 1.5 + .62 + .5 * n2 + 2.2 * np.exp(-(r / 13) ** 2)) * sstep(60, 50, r)
    papier = np.array((.72, .52, .27)) * (1 + .35 * n1 + .16 * n2)[..., None]
    bord = np.maximum(np.abs(U) / 56, np.abs(V) / 58)
    papier = papier * (1 - .60 * sstep(.80, 1.02, bord + .06 * n1))[..., None]
    lig = np.abs((V / 6.2) % 1 - .5)
    mot = np.clip(bruit(U / 2.6, np.floor(V / 6.2) * 7.7, 3, 11) * 3 + .35, 0, 1) * (np.abs(U) < 47) * (np.abs(V) < 50) * (bruit(U / 9, np.floor(V / 6.2) * 3.1, 2, 14) > -.18)
    ecrit = sstep(.26 + .10 * n2, .16, lig) * mot * sstep(.1, .5, np.abs(np.sin(U * 2.3 + 3 * n2 + V))) * sstep(14, 36, r)
    papier = papier * (1 - .80 * ecrit)[..., None]
    grav_ = np.clip(1 - (r / 36), 0, 1)
    Z = -26 * np.exp(-(r / 14) ** 1.3) - 9 * grav_ + enc * (1.4 + 1.5 * np.clip(br_, 0, 1)) + .5 * n1 + 5 * sstep(.86, 1.06, bord + .10 * n1) * (np.sin(a * 5 + 1) + .6)
    coul = np.where(enc[..., None] > .5, np.array((.006, .004, .016)) + np.array((.05, .016, .12)) * np.clip(br_ - .55, 0, 1)[..., None], papier)
    # les lettres arrachees tournent dans l'encre : filets d'or
    fil = np.exp(-((np.abs(((a + 2.3 * lr) * 3 / (2 * PI) + .13 + .02 * n2) % 1 - .5) * 2 - .06) / .035) ** 2) * sstep(5, 12, r) * sstep(50, 24, r) * np.clip(.2 + bruit(a * 3 + 5 * lr, r / 7, 3, 21) * 2.4, 0, 1)
    coul = coul + fil[..., None] * np.array((1.0, .55, .12)) * enc[..., None]
    lu = np.clip(fil * enc * 1.6, 0, 1)
    ok = bord + .05 * bruit(U / 4, V / 4, 4, 8) < 1.0
    F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1) if ok[i, j]]
    o = mesh("page", np.stack([U, V, Z], -1).reshape(-1, 3), F, M["page_n"])
    set_col(o, "peint", np.concatenate([np.clip(coul, 0, 1), lu[..., None]], 2).reshape(-1, 4).astype(np.float32))
    o = [o]
    for x_ in (-1, 1):                                      # coins de reliure en or
        for y_ in (-1, 1):
            k = relief([(0, 0), (-17, 0), (-13, -5), (-7, -7), (-5, -13), (0, -17)], 1.6, "or_", 1.0, .4, faces=5000)
            P = getV(k)
            setV(k, np.stack([P[:, 0] * x_ + 57 * x_, P[:, 2] * y_ + 58 * y_, P[:, 1] + 6], 1))
            o.append(k)
            o.append(boule((x_ * 52, y_ * 53, 8), (2.4, 2.4, 1.8), "vio", 3))
    g = rg(9)
    for i in range(16):                                     # lambeaux aspires
        q, R = g.uniform(0, 6.3), g.uniform(16, 44)
        w = g.uniform(2.0, 4.6)
        k = mesh("lam", [(-w, -w * .7, 0), (w, -w * .5, 1), (w * .8, w * .8, 0), (-w * .7, w * .6, 1.4)], [(0, 1, 2, 3)], M["page_n"])
        set_col(k, "peint", np.tile((.80, .60, .34, .05), (4, 1)).astype(np.float32))
        o.append(place(k, (math.cos(q) * R + 2, math.sin(q) * R - 2, g.uniform(8, 26)), (g.uniform(-60, 60), g.uniform(-60, 60), g.uniform(0, 360))))
    tr(o, ((0, 0, 0), (0, 0, -14), .93))
    vue(52, 32, 62)
    c = proj([(2, -2, -14)])[0]
    vi = (.85, .30, 2.4)

    def ap(T):
        halo(T, c, .26, vi, .50, 1.3)
        LB.eclat(T, c, .030, (2.4, 1.7, 3.0), .8, .12, 20)
        arc(T, c, .62, 200, 20, .06, (.60, .20, 1.0), .85, 0, 3, .6, .9, .6)
        arc(T, c, .80, 20, -150, .05, (.60, .20, 1.0), .85, 0, 6, .5, .9, .6)
    EV_("e_encre", o, 75, ray=.8, foyer=(0, 0), ap=ap, kc=3.0, kg=5, kd=7, dc=(-.5, -.3, .8), expo=1.25)


@cle("e_garde")
def e_garde():
    """La couronne d'epines traversee d'eclairs."""
    base()
    riches()
    matiere("ronce_o", (.560, .300, .080), .32, 1.0, lo=.36, hi=1.7, clair=(1.0, .80, .42), sombre=(.040, .014, .012), trame=(1, 1, .3), relief=.6, ech_r=.8, creux=.95, ao=6, ar=1.6)
    o = []
    for i in range(3):
        a = np.linspace(0, 2 * PI, 33)
        f = i * 2 * PI / 3
        P = [((34 + 3.6 * math.cos(5 * q + f)) * math.cos(q), (34 + 3.6 * math.cos(5 * q + f)) * math.sin(q), 5.2 * math.sin(5 * q + f)) for q in a]
        o += ronce_(P, 3.0, 2.9, 20, 31 + i, "ronce_o" if i < 2 else "nuit", "or_" if i < 2 else "vio", (8, 13), 1.0, 3)
    g = rg(3)
    for i in range(11):                                     # grandes epines dressees
        a = i * 2 * PI / 11 + .2
        d = np.array((math.cos(a) * .32, math.sin(a) * .32, 1))
        l = 30 if i % 2 == 0 else 21
        o.append(epine((math.cos(a) * 34, math.sin(a) * 34, 2), d, l, 2.9, "or_", (math.cos(a) * .16, math.sin(a) * .16, 0)))
        if i % 2 == 0:
            o += LC.serti((math.cos(a) * 38.5, math.sin(a) * 38.5, 1), 3.0, "vio", "or_", (90, 0, math.degrees(a) + 90))
    TR = (((0, 0, 0), (0, 0, 9), .98), ((0, 0, 0), (0, 7, 0), 1), ((0, 0, -10), (0, 0, 0), 1))
    tr(o, *TR)
    vue(53, 34, 24)
    point((0, 0, 4), (.60, .30, 1), 50, 8)
    vi = (.95, .40, 2.6)
    q = lambda a, z=0: pt((math.cos(math.radians(a)) * 36, math.sin(math.radians(a)) * 36, z), *TR)

    def av(T):
        halo(T, (0, -.05), .62, (.70, .22, 1.9), .75, 1.5)
        eclair(T, [(-.50, 1.05), (-.12, .42), q(70, 2)], (.75, .32, 1), .012, 5, .14, .9, 3)

    def ap(T):
        eclair(T, [(.62, 1.08), (.30, .40), (.05, .02), q(-95, 2), (-.22, -.98)], (.70, .30, 1), .0125, 11, .14, 1.0, 2)
        eclair(T, [q(195, 4), (-.30, .12), (.12, -.10), q(-22, 4)], (.70, .30, 1), .0080, 31, .16, .85, 1)
        for p in (q(-95, 2), (.05, .02), q(195, 4), q(-22, 4)):
            LB.eclat(T, p, .035, (2.5, 2.1, 3.0), .9, .14, 30)
    EV_("e_garde", o, 76, foyer=(0, 0), av=av, ap=ap, ray=.8)


@cle("e_rayon")
def e_rayon():
    """Le soleil se leve derriere un prisme d'or."""
    base()
    riches()
    verre("prisme", (.86, .70, 1.0), 1.0)
    o = prisme_(74, 20, "prisme", "or_")
    h = 74 * math.sqrt(3) / 2
    T3 = [(-37, -h / 3), (37, -h / 3), (0, h * 2 / 3)]
    for s in (1, -1):                                       # cadre d'or
        for i in range(3):
            a, b = np.array(T3[i]), np.array(T3[(i + 1) % 3])
            o.append(tu([(a[0], s * 10, a[1]), (b[0], s * 10, b[1])], [2.2, 2.2], 8, "or_"))
    for x, z in T3:
        u = np.array((x, z)) / np.hypot(x, z)
        o.append(tu([(x, -12, z), (x, 12, z)], [3.4, 3.4], 10, "or_"))
        o += LC.serti((x, -13.5, z), 4.2, "vio", "or_", facettes=8)
        for k in (-26, 0, 26):
            q = math.atan2(u[1], u[0]) + math.radians(k)
            o.append(epine((x, -2, z), (math.cos(q), 0, math.sin(q)), 13 if k == 0 else 8, 1.8, "or_", (0, 0, 0)))
    TR = (((0, 0, 0), (0, 0, -16), .92), ((0, 0, -3), (0, 0, 0), 1))
    tr(o, *TR)
    vue(53, 32, 3)
    s = np.array((0, -.10))
    hz = -.36

    def av(T):
        T.C[:] = pinceau((np.array((.012, .008, .040)) + np.array((.09, .030, .16)) * sstep(1.2, -.4, Y)[..., None] + np.array((.95, .30, .10)) * (np.exp(-((Y - hz) / .30) ** 2) * np.exp(-(X / 1.1) ** 2))[..., None] * .55).astype(np.float32), 5, 6, .9)
        rayons(T, s, (2.2, 1.15, .30), 1.5, 9, 6, 1.6)
        halo(T, s, .85, (1.5, .60, .16), .8, 1.6)
        d = np.hypot(X - s[0], Y - s[1])
        T.couvre(np.stack([2.6 + 0 * X, 1.75 - .55 * sstep(.2, -.4, Y - s[1]), .75 - .45 * sstep(.2, -.4, Y - s[1])], -1).astype(np.float32), sstep(.425, .405, d))
        T.ajoute(np.exp(-np.maximum(d - .41, 0) / .06) * (d > .41) * 1.2, (2.2, .95, .25))
        for i in range(7):                                  # nuages de l'aube, couches minces
            y = hz + .03 + i * .075
            m = np.clip(bruit(X * 1.6 + i * 3, (Y - y) * 14, 4, 5 + i) + .10, 0, 1) * np.exp(-((Y - y) / .022) ** 2) * sstep(.1, .5, np.abs(X))
            T.couvre(np.array((.20, .055, .20)) * 1.0 + 0 * X[..., None], np.clip(m * 2.0, 0, .85))
        m = sstep(hz + .004, hz - .004, Y + .012 * bruit(X * 4, Y * 0, 4, 3))      # la mer sombre et son chemin d'or
        w = .10 + (hz - Y) * .55
        re = np.exp(-(X / np.maximum(w, .05)) ** 2) * np.clip(.5 + 1.6 * bruit(X * 3, Y * 26, 3, 8), 0, 1.4)
        T.couvre((np.array((.030, .014, .070)) + re[..., None] * np.array((2.2, 1.0, .28))).astype(np.float32), m)

    def ap(T):
        p = pt((0, -10, h * 2 / 3), *TR)
        for x, k in ((0, 1.0), (1, .7), (2, .7)):
            q = pt((T3[(2, 0, 1)[x]][0], -14, T3[(2, 0, 1)[x]][1]), *TR)
            LB.eclat(T, q, .040, (2.6, 2.0, 3.0), .9 * k, .17, 45)
        halo(T, s, .42, (1.6, .85, .28), .38, 1.5)
        for i, c in enumerate(((2.0, .35, .5), (2.4, 1.0, .2), (2.3, 1.9, .6), (.8, .9, 2.4), (1.4, .35, 2.4))):      # la lumiere se separe
            for sg in (1, -1):
                a = math.radians(-90 + sg * (52 + i * 6))
                b = s + np.array((math.cos(a), math.sin(a))) * .34
                faisceau(T, b, b + np.array((math.cos(a), math.sin(a))) * 1.1, .012, .058, c, .42, 11 + i, .4)
    EV_("e_rayon", o, 77, ray=0, foyer=tuple(s), av=av, ap=ap, vrai=True, kc=2.6, braises=20, expo=1.3, ombre=.5)


def oiseau_(v=0, mat="plumes"):
    """Corbeau minuscule : corps, tete, bec, queue, deux ailes digitees ; vole vers +X, dos vers +Z."""
    f = (.55, -.25, .15, .8)[v % 4]                          # battement
    V = [(9, 0, .4), (6, 1.4, 1.2), (6, -1.4, 1.2), (6, 0, -.8), (0, 2.0, 1.4), (0, -2.0, 1.4), (0, 0, -1.6), (-6, 1.0, .8), (-6, -1.0, .8), (-12, 2.8, .4), (-12, -2.8, .4), (-13, 0, .2), (12.4, 0, -.4)]
    F = [(12, 1, 2), (12, 3, 1), (12, 2, 3), (1, 4, 5, 2), (3, 6, 4, 1), (2, 5, 6, 3), (4, 7, 8, 5), (6, 7, 4), (5, 8, 6), (6, 8, 7), (7, 9, 11), (7, 11, 8), (8, 11, 10)]
    for s in (1, -1):
        b = len(V)
        z = lambda y: 1.0 + y * f - .018 * y * y * (1 + f)
        for x, y in ((4.0, 1.6), (6.0, 9), (3.4, 16), (-1.0, 23), (-3.4, 19), (-4.6, 21), (-5.6, 15.5), (-7.2, 17), (-6.6, 11.5), (-8.0, 12), (-5.6, 6), (-4.6, 1.6), (0, 9)):
            V.append((x, s * y, z(y)))
        F += [(b + 12, b + i, b + i + 1) if s > 0 else (b + 12, b + i + 1, b + i) for i in range(11)] + [((b + 12, b + 11, b) if s > 0 else (b + 12, b, b + 11))]
    return np.array(V, float), F


@cle("e_corbeaux")
def e_corbeaux():
    """La nuee de corbeaux dessine un visage."""
    base()
    riches()
    mk("plumes", (.018, .013, .034), .50, lo=.4, hi=3.0, edge=1.8, ao=0, cavity=0)
    g = rg(12)
    v = Vol((-34, -40, -52), (34, 34, 48), 1.0)              # le visage que les oiseaux epousent
    v.add(ell((0, 4, 8), (27, 30, 33)))
    v.add(ell((0, -4, -18), (20, 22, 22)), 8)
    v.add(ell((0, -14, -34), (9, 8, 8)), 7)
    v.add(limb([(0, -25, 12), (0, -31, 2), (0, -34, -7)], [2.6, 3.6, 5.0], 8), 4)
    v.add(limb([(-22, -17, 13), (-10, -26, 17), (0, -25, 14), (10, -26, 17), (22, -17, 13)], [3, 4, 3, 4, 3], 16), 4)
    v.add(ell((0, -23, -20), (11, 6, 3.0)), 4)
    v.add(ell((0, -22, -27), (9, 6, 3.4)), 4)
    for s in (1, -1):
        v.sub(ell((s * 11, -27, 6), (7.6, 9, 5.6)), 3)
        v.add(ell((s * 17, -17, -6), (7, 7, 6)), 6)
    v.sub(ell((0, -28, -23.4), (9.5, 7, 2.2)), 1.5)
    D = v.D.astype(np.float32)
    P, Q = [], []
    for i in range(900):
        x, z = g.uniform(-30, 30), g.uniform(-46, 42)
        try:
            p, n_ = v.onto(D, [(x, 0, z)], (0, -1, 0), 0.0, 60)[0], None
        except Exception:
            continue
        p = np.asarray(p, float)
        if not np.isfinite(p).all() or abs(p[1]) > 40:
            continue
        i0 = np.clip(((p - (-34, -40, -52)) / 1.0).astype(int), 1, np.array(D.shape) - 2)
        gr = np.array([D[tuple(i0 + e)] - D[tuple(i0 - e)] for e in np.eye(3, dtype=int)])
        gr = gr / (np.linalg.norm(gr) + 1e-6)
        if abs(D[tuple(i0)]) > 2.5 or gr[1] > .1:
            continue
        if any(((p[0] - s * 11) / 7.0) ** 2 + ((p[2] - 6) / 4.4) ** 2 < 1 for s in (1, -1)) or (p[0] / 9) ** 2 + ((p[2] + 23.4) / 2.0) ** 2 < 1:
            continue
        if Q and min(np.linalg.norm(p - q) for q in Q) < 2.7:
            continue
        Q.append(p)
        P.append((p, gr, 0))
    VV, FF, nb = [], [], 0

    def pond(p, n_, s, d=None, bat=None):
        nonlocal nb
        d = np.array((g.normal() * .5 + .4 * np.sign(p[0] + .01), 0, 1 + g.normal() * .3)) if d is None else np.asarray(d, float)
        d = d - n_ * (d @ n_)
        d /= np.linalg.norm(d)
        V, F = oiseau_(g.integers(4) if bat is None else bat)
        y = np.cross(n_, d)
        W = p + (V[:, :1] * d + V[:, 1:2] * y + V[:, 2:] * n_) * s
        VV.append(W)
        FF.extend([tuple(i + nb for i in f) for f in F])
        nb += len(V)
    for p, n_, _ in P:
        pond(p + n_ * g.uniform(0, 1.2), n_, g.uniform(.26, .36))
    for i in range(70):                                     # ceux qui rejoignent le visage
        a, r = g.uniform(0, 2 * PI), g.uniform(1.02, 1.75)
        p = np.array((math.cos(a) * 31 * r, g.uniform(-20, 20), math.sin(a) * 44 * r))
        pond(p, np.array((g.normal() * .3, -1, g.normal() * .4)) / 1.1, g.uniform(.20, .42) * (1 + .4 * (r > 1.4)), (-math.sin(a) - .5 * math.cos(a), 0, math.cos(a) - .5 * math.sin(a)))
    for p, s, d, b in (((-41, -30, 36), .85, (.8, 0, -.5), 0), ((42, -30, -34), .95, (-.7, 0, .7), 3), ((43, -26, 30), .62, (-.9, 0, -.4), 1), ((-42, -28, -36), .66, (.6, 0, .9), 2)):
        pond(np.array(p, float), np.array((.1, -.9, .42)), s, d, b)
    o = mesh("nuee", np.concatenate(VV), FF, M["plumes"])
    fond_ = v.mesh((D + 3.2).astype(np.float32), M["nuit"], 20000)
    tr([o, fond_], ((0, 0, 3), (0, 0, 14), .96), ((0, 0, 0), (-3, -5, 0), 1))
    TR = (((0, 0, 3), (0, 0, 14), .96), ((0, 0, 0), (-3, -5, 0), 1))
    vue(52, 34)
    E = [pt((s * 11, -20, 6), *TR) for s in (1, -1)]
    b = pt((0, -24, -23.4), *TR)
    orr = (2.8, 1.3, .22)

    def av(T):
        halo(T, (0, .05), .95, (1.1, .50, .30), .9, 2.0)
        halo(T, (0, .05), .70, (1.1, .60, 1.5), .6, 2.0)

    def ap(T):
        for e in E:
            q = np.hypot((X - e[0]) / 1.5, Y - e[1])
            T.assombrit(.8 * np.exp(-(q / .085) ** 3))
            halo(T, e, .17, orr, .70, 1.3)
            T.ajoute(np.exp(-(np.hypot((X - e[0]) / 1.8, Y - e[1]) / .032) ** 2) * 1.6, (3.0, 2.3, 1.1))
        q = np.hypot((X - b[0]) / 3.2, Y - b[1])
        T.assombrit(.7 * np.exp(-(q / .050) ** 3))
        T.ajoute(np.exp(-(q / .040) ** 2) * .55, (2.2, .75, .12))
    EV_("e_corbeaux", [o, fond_], 78, c=(.50, .24, .95), ray=1.2, foyer=(0, .05), av=av, ap=ap, kc=4.6, kg=14, kd=16, expo=1.5, braises=20)


# ================================================================== Armes de classe evoluees
@cle("v_combattant")
def v_combattant():
    """Un tourbillon d'epees, dresse comme une trombe."""
    base()
    riches()
    mk("lame_o", (.86, .50, .13), .20, 1.0, lo=.35, hi=1.6, edge=1.4, cavity=.9, ao=5)
    cuir_("cuir_v", (.090, .024, .200))
    o, Q = [], []
    n = 10
    for i in range(n):
        q = i / (n - 1)
        a = i * 2.25 + 1.3
        R = 9 + 27 * q ** 1.2
        z = -40 + 80 * q
        c = np.array((math.cos(a) * R, math.sin(a) * R, z))
        tan = np.array((-math.sin(a), math.cos(a), .08 + .20 * math.sin(i * 2.7)))
        k = epee_("lame_o", "or_s", "cuir_v", "vio" if q > .4 else None, 78, 7.4, garde_l=15)
        s = .42 + .42 * q
        for w in k:
            place(w, (0, 0, -28))
            place(w, (0, 0, 0), (0, 0, 70 * math.sin(i * 1.7)), s)
            vers(w, tuple(c), tuple(tan))
        o += k
        Q.append((c + tan * 50 * s, s, c[1]))
    TR = (((0, 0, 0), (0, 7, 0), 1.0),)
    tr(o, *TR)
    vue(54, 36, 12)
    B_ = [(pt(tuple(p), *TR), s, y) for p, s, y in Q]
    C_ = [(pt((0, 0, -40 + 80 * q), *TR), (9 + 27 * q ** 1.2) / 54) for q in np.linspace(0, 1, 8)]
    vi = (.55, .16, 1.05)

    def bande(T, a0, a1, w, k, sd):
        for i, (c, R) in enumerate(C_):
            arc(T, c, R * 1.18, a0 + i * 30, a1 + i * 30, w * R, vi, .30, 6, sd + i, k, 1.1, .8)

    def av(T):
        fumee(T, np.clip(sstep(.16 + .34 * (Y + .8), .02 + .20 * (Y + .8), np.abs(X - .10 * Y)), 0, 1) * sstep(-1.0, -.7, Y) * .8, (.03, .014, .07), (.45, .20, .85), 5, 2.2, (.2, .9), .8, .8)
        bande(T, 190, -20, .42, 1.1, 3)

    def ap(T):
        bande(T, 350, 190, .24, 1.0, 23)
        for i, (p, s, y) in enumerate(B_):
            if y < 0:
                LB.eclat(T, p, .055 * s, (3.0, 2.3, 1.2), .9, .24 * s, 25 * i)
        fumee(T, sstep(-.70, -1.02, Y + .1 * bruit(X * 3, Y * 3, 3, 9)) * .7, (.05, .02, .10), (.55, .28, .85), 7, 2.4, (-.4, .9), .85, .6)
    EV_("v_combattant", o, 81, foyer=(0, .15), av=av, ap=ap, ray=.8)


@cle("v_tireur")
def v_tireur():
    """Une pluie de traits lumineux."""
    base()
    riches()
    lumi("tl", (1.0, .60, .14), 1.5)
    lumi("tl2", (.50, .16, 1.0), 1.1)
    g = rg(6)
    o, Q = [], []
    vue(54, 32)
    L = [(-34, 34, 14, .52), (-8, 40, 20, .46), (18, 30, 8, .58), (42, 40, 18, .46), (-42, 2, 6, .62), (-16, 8, -8, .80), (12, 0, -18, .95), (38, 6, -4, .74), (-28, -26, -6, .66), (2, -30, 2, .56), (30, -28, -14, .70), (52, -16, 8, .5), (-52, 28, 20, .42), (-50, -34, 8, .5)]
    for i, (x, z, y, s) in enumerate(L):
        k = carreau(96, 2.0, "tl", "tl2", "or_", 1.15, "tl", 1.2)
        T_ = (((0, 0, 0), (0, 0, g.uniform(-30, 30)), s), ((x, y, z), (0, 197 + g.normal() * 1.2, 0), 1))
        o += tr(k, *T_)
        Q.append((pt((0, 0, -50), *T_), pt((0, 0, 50), *T_), s))
    vi = (.75, .26, 2.0)

    def av(T):
        fumee(T, sstep(.55, 1.05, Y + .2 * bruit(X * 2, Y * 2, 3, 5)) * .9, (.03, .016, .07), (.50, .26, .85), 5, 1.8, (.2, -1), .85, .8)
        for i, (a, b, s) in enumerate(Q):
            traine(T, a - (b - a) * .9, a + (b - a) * .3, .085 * s, vi, 1.0, 3, 3 + i, .02)

    def ap(T):
        for i, (a, b, s) in enumerate(Q):
            I, _, _ = trait([a, b], [.008 * s, .016 * s], 6)
            T.ajoute(np.clip(I, 0, 1) ** 1.2 * .25, (2.2, 1.4, .6))
            LB.eclat(T, b, .055 * s, (3.0, 2.4, 1.4), 1.0, .20 * s, 45)
            halo(T, b, .20 * s, (1.8, .9, .3), .30, 1.4)
    EV_("v_tireur", o, 82, foyer=(.1, .95), av=av, ap=ap, ray=.7, kc=1.6, kg=4, kd=5, expo=.85, braises=26, k=1.4)


@cle("v_mage")
def v_mage():
    """Une etoile de six traits de magie."""
    base()
    riches()
    gemme("mana", (.10, .02, .55), (.52, .20, 1.0), (.96, .88, 1), 3.4, .06, .04, .45)
    o, Q = [], []
    vue(54, 32)
    for i in range(6):
        a = i * 60 + 30
        k = [facettes_(lathe([(.01, -20), (2.2, -15), (3.4, -4), (6.8, 12), (7.4, 17), (4.6, 26), (.01, 39)], 6, M["mana"], smooth=False))]
        k += [place(facettes_(lathe([(4.6, -2.0), (6.6, -1.2), (6.8, 1.2), (4.6, 2.0)], 6, M["or_"], cap=False, smooth=False)), (0, 0, 0)), place(facettes_(lathe([(3.0, -1.4), (4.6, -.8), (4.6, .8), (3.0, 1.4)], 6, M["or_"], cap=False, smooth=False)), (0, 0, -9))]
        for s in (1, -1):
            k.append(epine((s * 5.6, 0, 1), (s * .55, 0, 1), 15, 1.7, "or_", (-s * .5, 0, 0)))
        l = 1.12 if i % 3 == 0 else .92
        T_ = (((0, 0, 23), (0, 0, 14), l), ((0, 0, 0), (0, a, 0), 1))
        o += tr(k, *T_)
        Q.append(pt((0, 0, 39), *T_))
    k = LC.serti((0, -4, 0), 7.5, "mana", "or_", facettes=8)
    o += k
    vi = (.85, .32, 2.4)

    def av(T):
        rayons(T, (0, 0), vi, .8, 8, 5, 1.3)
        for R, k_ in ((.60, .8), (.80, .5)):
            anneau(T, (0, 0), R, .016, vi, 1.0, k_, 3)
        for i in range(12):                                 # signes du cercle, sans ecriture : petits traits
            a = math.radians(i * 30 + 15)
            u = np.array((math.cos(a), math.sin(a)))
            I, _, _ = trait([u * .63, u * (.77 if i % 2 else .71)], [.010, .010], 4)
            T.ajoute(np.clip(I, 0, 1) * .6, vi)

    def ap(T):
        LB.eclat(T, (0, 0), .085, (2.6, 2.0, 3.0), 1.2, .34, 0)
        halo(T, (0, 0), .34, (1.5, .75, 2.8), .6, 1.4)
        for i, q in enumerate(Q):
            LB.eclat(T, q, .035, (2.6, 2.1, 3.0), 1.0, .15, 45)
            j = Q[(i + 1) % 6]
            eclair(T, [q * .62, (q + j) * .36, j * .62], (.65, .30, 1), .0045, 40 + i, .16, .6, 0)
    EV_("v_mage", o, 83, foyer=(0, 0), av=av, ap=ap, ray=.6, kc=2.6, expo=1.25)


def capuche_(mat="ombre", oeil=None, seed=0):
    """Ombre encapuchonnee, en buste, face a nous."""
    v = Vol((-32, -26, -44), (32, 26, 40), .7)
    v.add(ell((0, 2, 12), (13.5, 15, 18)))
    v.add(limb([(0, 6, 26), (0, 10, 34)], [6, 1.5], 8), 6)
    v.add(limb([(-25, 4, -20), (-12, 3, -7), (0, 2, -4), (12, 3, -7), (25, 4, -20)], [8, 9, 10, 9, 8], 24), 5)
    v.add(limb([(0, 4, -4), (0, 6, -44)], [19, 25], 10, ((0, 1, 0), .7)), 6)
    v.sub(ell((0, -15, 9), (8.8, 13, 12.5)), 1.6)
    a = np.arctan2(v.X, -v.Y + 4)
    D = v.D + 1.0 * np.sin(a * 13 + 1.5 * np.sin(v.Z * .10)) * sstep(4, -20, v.Z) + .5 * np.sin(v.Z * .8 + 3 * np.abs(a)) * sstep(-4, 10, v.Z)
    o = [v.mesh((D + bruit_v(v, 7, .6, seed)).astype(np.float32), M[mat], 50000)]
    if oeil:
        for s in (1, -1):
            o.append(tu([(s * 2.0, -9.5, 9.6), (s * 4.2, -10, 10.8), (s * 6.8, -9.0, 12.4)], [.2, 1.25, .15], 8, oeil, 12))
    return o


@cle("v_assassin")
def v_assassin():
    """Un cercle de dagues autour d'une ombre."""
    base()
    riches()
    mk("lame_o", (.86, .50, .13), .20, 1.0, lo=.35, hi=1.6, edge=1.4, cavity=.9, ao=5)
    cuir_("cuir_v", (.090, .024, .200))
    mk("ombre", (.0035, .0025, .007), .80, lo=.4, hi=2.2, edge=1.2, ao=10)
    lumi("oeil_v", (.80, .40, 1.0), 9)
    o, Q = [], []
    vue(53, 32)
    for i in range(10):
        a = i * 36 + 18
        T_ = (((0, 0, -16), (0, 0, 24), .60), ((0, 0, 39.5), (0, 180, 0), 1), ((0, -5, 0), (0, a, 0), 1))
        o += tr(dague_("lame_o", "or_s", "cuir_v", "vif", 56, 8.2, "vio"), *T_)
        Q.append((pt((0, 0, 56), *T_), pt((0, 0, -26), *T_)))
    b = capuche_("ombre", "oeil_v")
    tr(b, ((0, 14, -3), (0, 0, 0), .72))
    vi = (.75, .26, 2.0)

    def av(T):
        halo(T, (0, .05), .55, (.62, .22, 1.7), .95, 1.7)
        arc(T, (0, 0), .97, 200, -30, .20, (.55, .16, 1.0), 1.0, 0, 3, .9, 1.1, .8)
        arc(T, (0, 0), .97, 20, -210, .20, (.55, .16, 1.0), 1.0, 0, 6, .9, 1.1, .8)

    def ap(T):
        m = sstep(.10, -.45, Y + .10 * bruit(X * 3, Y * 3, 3, 6)) * np.exp(-(X / .34) ** 4) * sstep(-.60, -.40, Y)
        fumee(T, m * .7, (.012, .006, .025), (.30, .14, .55), 5, 2.6, (.2, .9), .8, .7)
        for i, (p, q) in enumerate(Q):
            LB.eclat(T, p, .026, (2.6, 2.0, 3.0), .9, .10, 20 * i)
        for s in (1, -1):
            halo(T, pt((s * 4.4 * .72, 6, 10.8 * .72 - 3)), .045, (1.6, .8, 3.0), .7, 1.4)
    EV_("v_assassin", o + b, 84, foyer=(0, 0), av=av, ap=ap, ray=.7)


def poing_fer(plaque_="or_", joint="nuit", pas=.55, avant=70, seed=0):
    """Poing gante de plaques, paume vers -Y, phalanges en haut (+Z), avant-bras vers -Z."""
    v = Vol((-34, -34, -avant), (36, 22, 34), pas)
    J = main_(v, **POING, avant=((0, 0, -8), (0, 1, -30), (0, 2, -avant - 4)), ra=(9.2, 9.6, 14), g=1.14, l=1.0, k=1.2, plis=0)
    D = v.D
    o = [v.mesh((D + .9 + bruit_v(v, 3, .25, seed)).astype(np.float32), M[joint], 40000)]
    P = np.full(D.shape, 99., np.float32)
    for q in J[:4]:                                         # une plaque par phalange, un cone par articulation
        for s in range(3):
            a, b = np.array(q[s]), np.array(q[s + 1])
            sl = v._sl((None, np.minimum(a, b) - 8, np.maximum(a, b) + 8), 0)
            u = (b - a) / np.linalg.norm(b - a)
            t = ((v.X[sl[0]] - a[0]) * u[0] + (v.Y[:, sl[1]] - a[1]) * u[1] + (v.Z[:, :, sl[2]] - a[2]) * u[2])
            l = np.linalg.norm(b - a)
            f = np.maximum(D[sl] - .5, np.maximum(1.0 - t, t - l + .8))
            P[sl] = np.minimum(P[sl], f)
    Yd = np.maximum(D - .8, np.maximum(-(v.Y - .5), np.maximum(v.Z - 9.5, -14 - v.Z)))        # dos de la main
    P = np.minimum(P, Yd)
    z = v.Z
    for z0, z1, e in ((-24, -15, 1.2), (-33, -22.5, 1.8), (-avant, -31, 2.6)):
        P = np.minimum(P, np.maximum(D - e, np.maximum(z0 - z, z - z1 - .08 * np.abs(v.X))))
    o.append(v.mesh((P + bruit_v(v, 4, .3, seed + 2)).astype(np.float32), M[plaque_], 80000))
    for q in J[:4]:
        d = q[0] - np.array((0, -3.0, 6.0))
        o.append(epine(q[0] + (0, .5, 2.2), (0, .35, 1), 7.5, 2.7, plaque_, (0, 0, 0)))
    return o, J


@cle("v_tank")
def v_tank():
    """Un poing de fer s'abat : le sol se fend en etoile."""
    base()
    riches()
    dore("plaq", (.640, .350, .095), .28, rayures=.6)
    nacre("sol_b", 1.0, .75)
    o, J = poing_fer("plaq", "nuit", .6, 104)
    TR = (((0, 0, -20), (0, 0, 198), 1.0), ((0, 0, 0), (0, 180, 0), 1.25), ((0, 0, 0), (-8, 17, 0), 1), ((-3, -6, -36), (0, 0, 0), 1))
    tr(o, *TR)
    n = 420                                                  # le sol : une etoile de failles
    s = np.linspace(-1, 1, n)
    U, V = np.meshgrid(s * 86, s * 86)
    r, a = np.hypot(U, V) + 1e-3, np.arctan2(V, U)
    n1, n2 = bruit(U / 22, V / 22, 5, 3), bruit(U / 6, V / 6, 4, 5)
    aw = a + .22 * bruit(r / 16, a * 0 + 2, 3, 8) + .05 * n2
    f = np.full(U.shape, 9.)
    for i in range(8):
        b = i * PI / 4 + .25 + .12 * math.sin(i * 5)
        l = (74, 52)[i % 2]
        d = np.abs((aw - b + PI) % (2 * PI) - PI) * r
        f = np.minimum(f, d / np.maximum(.35, (4.6 if i % 2 == 0 else 2.8) * (1 - r / l)) + 9 * (r > l))
    fe = sstep(1.05, .55, f)
    cr = np.exp(-(np.abs(bruit(U / 15, V / 15, 4, 15)) / .024) ** 2) * sstep(76, 24, r)
    rg_ = np.exp(-((r - 26 - 3 * n1) / 1.1) ** 2) * (np.sin(a * 9 + 2 * n1) > -.3)
    ch = np.clip(np.maximum(fe * (.72 + .35 * n2 + .35 * sstep(50, 5, r)), .62 * np.maximum(cr, rg_)), 0, 1)
    dal = np.floor((aw - .25) / (PI / 4))
    Z = 2.4 * n1 + 1.1 * n2 + (3.5 + 2.8 * np.sin(dal * 2.3)) * sstep(6, 34, r) * sstep(84, 46, r) - 10 * np.exp(-(r / 13) ** 2) - 6 * fe - 1.5 * np.maximum(cr, rg_)
    g = np.array((.040, .028, .062)) * (1 + .9 * n1 + .8 * n2)[..., None]
    F = rampe(ch, [(0, (.02, .006, .03)), (.25, (.20, .030, .40)), (.55, (.62, .20, .95)), (.80, (1.0, .66, .55)), (1, (1.0, .93, .70))])
    k = sstep(.05, .25, ch)[..., None]
    so = mesh("sol", np.stack([U, V, Z], -1).reshape(-1, 3), [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)], M["sol_b"])
    set_col(so, "peint", np.concatenate([np.clip(g * (1 - k) + F * k, 0, 1), k * ch[..., None] ** 1.2 * 2.0], 2).reshape(-1, 4).astype(np.float32))
    place(so, (0, -4, -38))
    roche("roc", (.040, .028, .064))
    ec = LC.eclats(16, (0, -10, -14), 58, 5.0, 5, "roc")
    vue(55, 36, 24)
    point((0, -40, -30), (.75, .40, 1), 16, 8)
    c = proj(np.array([(0, -4, -36)]))[0]

    def ap(T):
        halo(T, c + (0, -.06), .55, (1.0, .42, 2.0), .20, 1.4, .5)
        for i in range(8):
            q = i * PI / 4 + .25 + .12 * math.sin(i * 5)
            p = proj(np.array([(math.cos(q) * 50, -4 + math.sin(q) * 50, -36)]))[0]
            I, t, _ = trait([c, p], [.05, .004], 8)
            T.ajoute(np.clip(I, 0, 1) * .05 * (Y < c[1] + .1), (1.3, .6, 2.6))
        etincelles(T, 50, c, 1.2, OR_J, 6, None, .9, .0065, .08, 2.5, .2)
    EV_("v_tank", o + [so] + ec, 85, foyer=tuple(c), ap=ap, kc=3.2, expo=1.3)


@cle("v_soutien")
def v_soutien():
    """Un ruban d'etoiles s'enroule autour d'une main."""
    base(robe_v=((.070, .022, .170), dict(cloth=1, lo=.35, hi=2.4)))
    riches()
    mk("peau_c", (.230, .105, .085), .48, lo=.40, hi=1.6, edge=.7, scale=.08, ao=8, bump=.35, bump_scale=.9, cavity=.95, cav_col=(.05, .01, .04))
    lumi("astre", (1.0, .66, .16), 1.6)
    v = vmain((-34, -26, -60), (36, 18, 54), .55)
    main_(v, flex=((10, 14, 12), (5, 10, 8), (2, 6, 6), (6, 12, 10)), ecart=(-13, -4, 3, 13), pouce=((8, -2, -6), (17, -4, 0), (24, -6, 8), (28, -8, 17)), l=1.06)
    m = [v.mesh((v.D + grain_(v, 6, .35, 2)).astype(np.float32), M["peau_c"], 90000)]
    m.append(manche_h([(-18, 11.5), (-30, 14), (-48, 19), (-66, 24)], "robe_v", "or_", 9, .08, 3))
    H = lambda t: np.array((math.cos(t * 2 * PI * 1.75 + 2.3) * (17 + 17 * t), math.sin(t * 2 * PI * 1.75 + 2.3) * (15 + 13 * t) - 2, -29 + 72 * t))
    etl = lambda r: [(math.sin(i * PI / 5) * (r if i % 2 == 0 else r * .44), math.cos(i * PI / 5) * (r if i % 2 == 0 else r * .44)) for i in range(10)]
    e, Q = [], []
    g = rg(4)
    for i in range(19):
        t = (i + .5) / 19
        r = 2.6 + 3.4 * abs(math.sin(i * 2.4)) ** 1.5 + 1.4 * t
        k = relief(etl(r), r * .26, "astre" if i % 3 else "or_", 1.1, max(.2, r / 14), faces=1500)
        p = H(t) + g.normal(size=3) * .8
        e.append(place(k, tuple(p), (0, g.uniform(-30, 30), g.uniform(-30, 30))))
        Q.append((p, r))
    TR = (((0, 0, -7), (0, 0, 0), 1.02), ((-1, 0, 0), (-5, -8, 0), 1.0))
    tr(m + e, *TR)
    t = np.linspace(0, 1, 90)                                # le ruban : deux nappes, derriere puis devant la main
    C_ = np.array([H(q) for q in t])
    vue(52, 32)
    W = proj(place_pts(C_, *TR))
    P_e = [(proj(place_pts(np.array([p]), *TR))[0], r) for p, r in Q]
    dev = C_[:, 1] < 0

    def nappe(T, devant):
        for i in range(0, 88, 2):
            if dev[i] == devant:
                w = .050 + .035 * t[i]
                I, _, _ = trait([W[i], W[min(i + 3, 89)]], [w, w], 4)
                T.ajoute(np.clip(I, 0, 1) ** 1.5 * .10, (.55, .16, 1.9))
        d = np.full((S, S), 9., np.float32)
        for i in range(0, 88):
            if dev[i] == devant:
                d = np.minimum(d, distance(W[i:i + 2]))
        T.ajoute(np.exp(-(d / .008) ** 2) * .6 + np.exp(-d / .03) * .12, (1.2, .60, 2.4))

    def av(T):
        halo(T, (0, .1), .72, (.40, .12, 1.3), .45, 1.6)
        nappe(T, False)

    def ap(T):
        nappe(T, True)
        for i, (p, r) in enumerate(P_e):
            halo(T, p, .022 * r, (1.6, .80, .20), .22, 1.4)
            if i % 4 == 1:
                LB.eclat(T, p, .008 * r, (3.0, 2.2, 1.1), .6, .030 * r, 20)
        LD.poussiere(T, 26, (2.6, 1.9, 1.0), 8)
    EV_("v_soutien", m + e, 86, foyer=(0, .10), av=av, ap=ap, ray=.55, disque_=.62, kc=2.0, kg=6, kd=7, expo=.95)


# ================================================================== Passifs : objets d'etabli
@cle("p_attaque")
def p_attaque():
    """Pierre a aiguiser usee, creusee par les lames."""
    base()
    metaux_()
    pierre_("gres", (.330, .200, .105), hi=1.7, relief=.5)
    pierre_("ardoise", (.105, .125, .150), hi=2.2, relief=.35)
    bois("sabot", (.120, .062, .032), hi=2.2)
    cuir_("cuir_n", (.150, .030, .020))
    v = Vol((-46, -19, -6), (46, 19, 26), .5)
    v.add(box((0, 0, 9), (42, 13.5, 11.5), 1.6))
    top = 19.0 - 7.0 * np.clip(1 - (v.X / 37) ** 2, 0, 1) ** 1.2 - 1.0 * np.sin(v.Y * .10 + .6) + .16 * np.sin((v.X * .5 + v.Y) * 1.9)
    D = smax(v.D + bruit_v(v, 6, .7, 3), (v.Z - top).astype(np.float32), .8)
    for c, r in (((41, -12, 18), 5.5), ((-43, -13, 10), 4.5), ((-20, -15, 19), 3.0), ((43, 10, 7), 5)):
        D = smax(D, -(np.sqrt((v.X - c[0]) ** 2 + (v.Y - c[1]) ** 2 + (v.Z - c[2]) ** 2) - r + bruit_v(v, 3, 1.0, 5)).astype(np.float32), .3)
    j = 6.4 + .8 * np.sin(v.X * .11)
    o = [v.mesh(np.maximum(D, v.Z - j).astype(np.float32), M["gres"], 40000), v.mesh(np.maximum(D, j - v.Z).astype(np.float32), M["ardoise"], 50000)]
    v = Vol((-54, -24, -10), (54, 24, 8), .6)
    v.add(box((0, 0, -4), (50, 20, 5), 1.8))
    v.sub(box((0, 0, 4), (43, 14.4, 6.4), .6))
    o.append(v.mesh((v.D + bruit_v(v, 8, .5, 7)).astype(np.float32), M["sabot"], 30000))
    for x in (-47, 47):
        for y in (-15, 15):
            o.append(boule((x, y, 1.2), (1.8, 1.8, 1.0), "fer_", 2))
    k = couteau_("acier_c", "cuir_n", "fer_")
    tr(k, ((0, 0, 0), (90, 0, 0), .80), ((0, 0, 0), (0, 0, -52), 1), ((0, 0, 0), (0, -14, 0), 1), ((-6, 0, 21), (0, 0, 0), 1))
    TR = (((0, 0, 9), (0, 0, 0), 1), ((0, 0, -12), (0, 0, 26), .92))
    tr(o + k, *TR)
    vue(50, 30, 34)
    L = [pt((x, y, 18), *TR) for x, y in ((-8, -6), (14, 2))]

    def av(T):
        halo(T, (0, .1), .8, (.60, .34, .14), .4, 1.6)

    def ap(T):
        etincelles(T, 34, L[1], .9, FEU, 5, 30, .5, .0060, .09, 2.6, .05)
        LB.eclat(T, L[1], .045, (3.0, 2.2, 1.2), .9, .15, 20)
    ETABLI_("p_attaque", o + k, 3, planches=table_(0, 4, -14, loc=(0, 0, -14)), av=av, ap=ap)


@cle("p_degats")
def p_degats():
    """Une lentille cerclee de laiton concentre la lumiere : le bois brule."""
    base()
    laiton()
    ferre("fer_")
    verre("verre_l", (.75, .92, 1.0), 1.3)
    R = 25
    o = [bague_plate(R, 2.6, 3.4, "laiton"), bague_plate(R + 2.2, 1.0, 1.4, "laiton")]
    z = np.linspace(0, 1, 12)
    o.append(lathe([(R * .93 * math.sin(q * PI / 2) + .01, -4.6 * math.cos(q * PI / 2)) for q in z] + [(R * .93 * math.cos(q * PI / 2) + .01, 4.6 * math.sin(q * PI / 2)) for q in z[1:]], 70, M["verre_l"]))
    for i in range(24):                                     # molette
        a = i * PI / 12
        o.append(boule((math.cos(a) * (R + 3), math.sin(a) * (R + 3), 0), (1.0, 1.0, 2.6), "laiton", 2))
    tr(o, ((0, 0, 0), (0, 52, 0), 1), ((0, 0, 40), (0, 0, 0), 1))
    f = [tu([(0, -R - 5, 40), (0, -R - 5.5, 26), (0, -R + 3, 14), (0, 0, 10), (0, R - 3, 14), (0, R + 5.5, 26), (0, R + 5, 40)], 1.9, 12, "laiton", 60), lathe([(.01, 0), (15, 0), (15, 2), (12, 3.4), (4, 5), (2.6, 9), (3.4, 11), (.01, 12)], 60, M["laiton"])]
    for s in (1, -1):
        f += [tu([(0, s * (R + 2), 40), (0, s * (R + 9), 40)], 1.5, 10, "laiton", 6), boule((0, s * (R + 9.5), 40), (3.2, 2.2, 3.2), "laiton", 3)]
    TR = (((0, 0, 0), (0, 0, 62), 1.0), ((2, 14, -36), (0, 0, 0), .96))
    tr(o + f, *TR)
    vue(52, 30, 20)
    c = pt((0, 0, 40), *TR)
    n = rot(0, 0, 62) @ (rot(0, 52, 0) @ np.array((0, 0, 1.)))
    C0 = place_pts(np.array([(0., 0, 40)]), *TR)[0]
    t = (-34.5 - C0[2]) / n[2]
    F = C0 + n * t
    foy = proj([F])[0]
    src = c + (c - foy) / np.linalg.norm(c - foy) * 1.6
    point(tuple(F + (0, 0, 5)), (1, .50, .12), 26, 3)
    r_ = R * .92 * .96 / 52

    def av(T):
        faisceau(T, src, c, r_ * 1.0, r_ * .95, (2.2, 1.7, .95), .55, 3, .7)

    def ap(T):
        T.assombrit(.75 * np.exp(-(np.hypot((X - foy[0]) / 1.7, (Y - foy[1]) / .8) / .11) ** 2))
        faisceau(T, c, foy, r_ * .85, .010, (2.8, 2.0, 1.0), .62, 5, .6)
        halo(T, foy, .20, (2.4, 1.0, .20), .9, 1.4)
        LB.eclat(T, foy, .055, (3.0, 2.6, 1.8), 1.3, .20, 20)
        feu(T, langues(tuple(foy), 90, 3, .24, .030, .30, 5, .3), FEU, 3, .05, .9, 2.6, .5, .3, .85)
        TT.vapeur(T, tuple(foy + (.02, .18)), .75, 4, .35, 2, (.75, .70, .66), .05)
        etincelles(T, 26, foy, .55, FEU, 5, 90, .7, .0055, .05, 2.2, .1)
    ETABLI_("p_degats", o + f, 5, planches=table_(0, 6, 34, loc=(0, 0, -36)), av=av, ap=ap, vrai=True, foyer=(0, 0))


def branche_compas(a, b, mat, r=3.0, plat=.62):
    """Jambe de compas : laiton, plus large au milieu, bagues tournees."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    v = tu([a, a + (b - a) * .15, a + (b - a) * .5, b], [r * .9, r * 1.1, r * .95, r * .62], 6, mat, 20, False)
    o = [v]
    for t in (.52, .60, .97):
        o.append(vers(lathe([(r * .5, -1.6), (r * 1.15, -1.2), (r * 1.25, 0), (r * 1.15, 1.2), (r * .5, 1.6)], 24, M[mat], cap=False), a + (b - a) * t, b - a))
    return o


@cle("p_zone")
def p_zone():
    """Un compas ouvert trace un cercle a la craie."""
    base()
    laiton()
    ferre("fer_")
    acier("acier_c", (.330, .350, .390), .26, .34, 1.9, edge=2.4)
    lumi("craie", (1.0, .72, .34), 2.6)
    bois("crayon", (.42, .09, .05), hi=1.6)
    h = np.array((2., 4, 66))
    A_, B_ = np.array((0., 0, 0)), np.array((36., -14, 0))
    o = branche_compas(h, h + (A_ - h) * .80, "laiton", 3.4) + branche_compas(h, h + (B_ - h) * .70, "laiton", 3.4)
    o.append(tu([h + (A_ - h) * .78, h + (A_ - h) * .9, A_], [1.5, 1.2, .1], 10, "acier_c", 12))
    u = (B_ - h) / np.linalg.norm(B_ - h)
    o += [tu([h + (B_ - h) * .60, h + (B_ - h) * .93], 2.3, 6, "crayon", 6, False), tu([h + (B_ - h) * .93, B_], [2.3, .3], 8, "sabl" if "sabl" in M else "acier_c", 6)]
    o.append(vers(tu([(-1.5, 0, 0), (4.5, 0, 0)], [2.2, 2.0], 12, "laiton", 6), h + (B_ - h) * .69 + (0, -2.4, 0), (0, -1, .1)))
    o.append(vers(lathe([(.01, -4.2), (6.6, -4.2), (7.4, -3), (7.4, 3), (6.6, 4.2), (3.2, 4.4), (3.0, 5.6), (.01, 6)], 40, M["laiton"]), h, (-.2, -1, 0)))
    o.append(vers(lathe([(2.4, 0), (2.0, 4), (3.2, 6), (3.0, 14), (3.6, 15), (.01, 16.6)], 24, M["laiton"]), h + (0, 0, 5), (-.05, .02, 1)))
    a0 = math.atan2(B_[1], B_[0])
    R = np.linalg.norm(B_)
    q = np.linspace(a0, a0 - math.radians(300), 200)
    o2 = [tu(np.stack([np.cos(q) * R, np.sin(q) * R, .3 + 0 * q], 1), .75, 6, "craie", None, True)]
    TR = (((-2, 6, -30), (0, 0, 0), .98),)
    tr(o + o2, *TR)
    vue(52, 30, 30)
    b = pt(B_, *TR)
    W = np.array([pt((math.cos(i) * R, math.sin(i) * R, .5), *TR) for i in np.linspace(a0, a0 - math.radians(300), 60)])

    def av(T):
        halo(T, pt((0, 0, 0), *TR), .75, (.75, .36, .10), .5, 1.6)

    def ap(T):
        d = distance(W)
        T.ajoute(np.exp(-d / .05) * .45, (1.4, .62, .15))
        LB.eclat(T, b, .045, (3.0, 2.2, 1.0), 1.0, .16, 20)
        etincelles(T, 20, b, .45, OR_J, 5, None, .5, .005, .04, 2.2, .1)
    ETABLI_("p_zone", o + o2, 7, planches=table_(0, 8, 12, loc=(0, 0, -30.5)), av=av, ap=ap, foyer=(0, -.1), r=1.05)


def bobine_(H=44, R=21, r0=9, fil_="fil_o", bois_m="noyer", rf=.85, seed=0, couches=4, ventre=5.5):
    """Bobine de bois garnie de fil, axe Z, posee sur z = 0."""
    f = [(.01, 0), (R - 1, 0), (R, .8), (R, 4.2), (R - 1.4, 5.4), (r0 + 2, 7.0), (r0, 8.2), (r0, H - 8.2), (r0 + 2, H - 7), (R - 1.4, H - 5.4), (R, H - 4.2), (R, H - .8), (R - 1, H), (5.0, H), (3.4, H - 1.4), (3.4, H - 5), (.01, H - 5)]
    o = [bosse_(lathe(f, 80, M[bois_m]), .35, 4, seed)]
    g = lambda z: r0 + (ventre + 2.0) * np.sin(np.clip((np.asarray(z) - 7.4) / (H - 14.8), 0, 1) * PI) ** .55
    k = TT.bobinage(g, 8.0, H - 8.0, rf, fil_, couches, seed)
    return o + (k if isinstance(k, list) else [k]), g


@cle("p_duree")
def p_duree():
    """Grosse bobine de fil dore."""
    base()
    bois("noyer", (.150, .070, .034), hi=2.2)
    dore("fil_o", (.90, .50, .10), .30, hi=1.4, rayures=0, relief=.2)
    acier("acier_c", (.330, .350, .390), .26, .34, 1.9, edge=2.4)
    o, g = bobine_(58, 27, 11, "fil_o", "noyer", 1.05, 3, 4, 8.5)
    tr(o, ((0, 0, 0), (0, 0, 20), 1), ((-6, 8, 0), (0, 0, 0), 1))
    L = [(8, -10, 20), (16, -16, 8), (26, -22, 1), (40, -16, 1), (42, 0, 1), (30, -6, 1), (18, -30, 1), (-6, -34, 1), (-30, -26, 1), (-46, -30, 1), (-60, -40, 1)]
    o.append(tu(L, 1.0, 8, "fil_o", 160))
    a = [tu([(0, 0, -20), (0, 0, 10), (0, 0, 22)], [1.25, 1.0, .1], 10, "acier_c", 14)]
    a.append(place(rond(1.7, .55, "acier_c", (0, 0, -22), n=24, seg=8, ecr=1.0), (0, 0, 0)))
    o += tr(a, ((0, 0, 0), (0, 90, 0), 1.1), ((18, -38, 1.6), (0, 0, 24), 1))
    TR = (((0, 0, -30), (0, 0, 0), .98),)
    tr(o, *TR)
    vue(52, 30, 24)

    def av(T):
        halo(T, (-.08, .1), .75, (.80, .42, .10), .55, 1.6)

    def ap(T):
        LB.eclat(T, pt((-14, -14, 34), *TR), .045, (3.0, 2.4, 1.2), .9, .16, 20)
        LB.eclat(T, pt((38, -30, 2), *TR), .025, (2.8, 2.6, 2.4), .8, .09, 20)
        LD.poussiere(T, 16, (2.4, 1.5, .6), 3)
    ETABLI_("p_duree", o, 9, planches=table_(0, 10, -20, loc=(0, 0, -30)), av=av, ap=ap, foyer=(-.05, 0))


@cle("p_nombre")
def p_nombre():
    """Un eventail deplie : la main en vaut dix."""
    base()
    mk("laque", (.032, .016, .016), .35, lo=.30, hi=3.4, edge=1.5, streak=(1, 1, .15), bump=.6, scale=.10, cavity=.95)
    dore("or_")
    nacre("plisse", 1.0, .75)
    n, m = 23, 15
    A0, A1 = math.radians(172), math.radians(8)
    V, C = [], []
    g = rg(3)
    for i in range(n * 2 - 1):
        q = i / (n * 2 - 2)
        a = A0 + (A1 - A0) * q
        y = (1.7 if i % 2 else -1.7) - 6 * math.sin(q * PI)
        for j in range(m):
            t = j / (m - 1)
            r = 25 + 33 * t + (.7 if j == m - 1 else 0) * math.sin(i * 1.9)
            V.append((math.cos(a) * r, y * (.45 + .55 * t), math.sin(a) * r))
            c = np.array((.50, .028, .022)) * (1 + .16 * g.normal())
            if t > .90 or t < .07:
                c = np.array((.80, .46, .11))
            elif abs(t - .80) < .035:
                c = np.array((.62, .32, .07))
            else:                                           # trois lunes et des traits d'onde peints a l'or
                for ac, rc in ((.24, .46), (.50, .52), (.76, .46)):
                    e = np.hypot((q - ac) * 2.9 * (25 + 33 * t) / 33, t - rc)
                    e2 = np.hypot((q - ac - .030) * 2.9 * (25 + 33 * t) / 33, t - rc - .05)
                    if e < .20 and e2 > .165:
                        c = np.array((.95, .66, .24))
                if .10 < t < .24 and math.sin(q * 60) > 0:
                    c = c * .45
            C.append((*np.clip(c, 0, 1), .06))
    F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n * 2 - 2) for j in range(m - 1)]
    p = mesh("plis", V, F, M["plisse"])
    set_col(p, "peint", np.array(C, np.float32))
    o = [p]
    for i in range(n):
        q = i / (n - 1)
        a = A0 + (A1 - A0) * q
        y = -1.9 - 6 * math.sin(q * PI) * .5
        e = 1.0 if i not in (0, n - 1) else 2.0
        R = 27 if i not in (0, n - 1) else 60
        k = relief([(-e * 1.1, -5), (e * 1.1, -5), (e * 1.4, 14), (e * 1.0, R), (-e * 1.0, R), (-e * 1.4, 14)], .55 if R < 40 else 1.3, "laque", 1.0, .4, faces=1200)
        o.append(place(k, (0, y * .4 - (.0 if R < 40 else 1), 0), (0, 90 - math.degrees(a), 0)))
    o += [place(boule((0, 0, 0), (2.6, 5.5, 2.6), "or_", 3), (0, -2, 0))]
    o += [tu([(0, -5, -3), (5, -8, -9), (12, -12, -12), (17, -16, -12)], .7, 7, "or_", 30)]
    o += [tu([(17, -16, -12), (24 + g.normal() * 2, -20 + g.normal() * 2, -12.4), (33 + g.normal() * 2, -24 + g.normal() * 5, -13)], [.9, .6, .3], 5, "gland", 8) for _ in range(16)] if "gland" in M else []
    TR = (((0, 0, 0), (-24, 0, 0), 1.0), ((0, 0, 0), (0, 0, 10), .84), ((-2, -4, -22), (0, 0, 0), 1))
    tr(o, *TR)
    vue(51, 30, 14)
    P_e = [pt((math.cos(a) * 59, -4, math.sin(a) * 59), *TR) for a in np.linspace(A0, A1, 9)]

    def av(T):
        halo(T, (0, 0), .85, (.70, .30, .10), .5, 1.6)

    def ap(T):
        for i in (1, 4, 7):
            LB.eclat(T, P_e[i], .032, (3.0, 2.3, 1.2), .8, .11, 20 * i)
        LD.poussiere(T, 16, (2.4, 1.5, .7), 3)
    ETABLI_("p_nombre", o, 11, planches=table_(0, 12, 8, loc=(0, 0, -34)), av=av, ap=ap)


def oeil_verre(R=15.0, iris=((.02, .10, .16), (.10, .62, .70), (.95, .80, .36)), seed=0, mat="oeil_n", regard=(0, -1, 0), rp=.135):
    """Globe de verre peint : blanc veine, iris raye, pupille."""
    o = ico(6, M[mat])
    P = getV(o)
    d = np.asarray(regard, float) / np.linalg.norm(regard)
    q = np.arccos(np.clip(P @ d, -1, 1))
    ux = np.cross(d, (0, 0, 1.))
    ux /= np.linalg.norm(ux)
    a = np.arctan2(P @ np.cross(ux, d), P @ ux)
    ve = np.abs(fbm(P * 4.5 + seed, 5, 3))
    c = np.array((.86, .80, .70)) * (1 - .12 * np.clip(fbm(P * 2 + 3, 4, 5), 0, 1))[:, None]
    v_ = np.exp(-(ve / .035) ** 2) * sstep(.62, 1.5, q)
    c = c * (1 - v_[:, None] * np.array((.25, .85, .85)))
    f = .5 + .5 * np.sin(a * 46 + 4 * fbm(np.stack([np.cos(a) * 3, np.sin(a) * 3, q * 3], 1), 3, 6))
    t = np.clip((q - rp) / (.44 - rp), 0, 1)
    ir = np.asarray(iris[1]) * (.45 + .8 * f)[:, None] * (1 - t[:, None] ** 3 * .85) + np.asarray(iris[2]) * (np.exp(-(t / .30) ** 2) * (.5 + .6 * f))[:, None]
    ir = ir * (1 - np.exp(-((t - 1) / .16) ** 2) * .9)[:, None] + np.asarray(iris[0]) * .4
    m = sstep(.455, .43, q)[:, None]
    c = c * (1 - m) + ir * m
    c = c * sstep(rp - .012, rp + .012, q)[:, None] + .004
    set_col(o, "peint", np.c_[np.clip(c, 0, 1), .10 * m[:, 0] * (q > rp)].astype(np.float32))
    setV(o, P * (1 + .045 * np.clip(1 - (q / .50) ** 2, 0, 1))[:, None] * R)
    smooth(o)
    return o


@cle("p_critique")
def p_critique():
    """Un oeil de verre dans son ecrin."""
    base(velours=((.095, .010, .075), dict(cloth=1, lo=.35, hi=2.8)))
    laiton()
    cuir_("etui", (.050, .026, .034))
    nacre("oeil_n", 1.0, .06)
    v = Vol((-38, -30, -2), (38, 30, 24), .6)
    v.add(box((0, 0, 10), (34, 26, 10), 3.0))
    ext = v.D.copy()
    v.sub(box((0, 0, 18), (30, 22, 14), 2.0))
    o = [v.mesh((v.D + bruit_v(v, 4, .25, 2)).astype(np.float32), M["etui"], 40000)]
    o.append(v.mesh(bead(ext, B(v, v.Z - 18.6), .9).astype(np.float32), M["laiton"], 6000))
    v = Vol((-32, -24, 0), (32, 24, 30), .6)                # coussin plisse
    v.add(box((0, 0, 9), (29.5, 21.5, 7.5), 5.0))
    r, a = np.hypot(v.X, v.Y * 1.1), np.arctan2(v.Y, v.X)
    D = v.D - 2.2 + .9 * np.sin(a * 15 + .6 * np.sin(r * .3)) * sstep(12, 20, r) + bruit_v(v, 6, .8, 3)
    D = smax(D, -(np.sqrt(v.X ** 2 + v.Y ** 2 + (v.Z - 26) ** 2) - 17.0), 1.6)
    o.append(v.mesh(D.astype(np.float32), M["velours"], 50000))
    c = Vol((-38, -9, -2), (38, 12, 54), .6)                # couvercle ouvert
    c.add(box((0, 0, 26), (34, 5, 26), 3.0))
    e2 = c.D.copy()
    c.sub(box((0, -6, 26), (30, 7.5, 22), 2.0))
    cv = [c.mesh((c.D + bruit_v(c, 4, .25, 5)).astype(np.float32), M["etui"], 40000), c.mesh(bead(e2, B(c, c.Y + 2.6), .9).astype(np.float32), M["laiton"], 6000)]
    s = Vol((-32, -4, 2), (32, 6, 50), .6)
    s.add(box((0, 2.5, 26), (29.5, 2.6, 21.5), 2.0))
    k = s.D - .7 * np.cos(s.X * .42) * np.cos((s.Z - 26) * .42)
    cv.append(s.mesh(k.astype(np.float32), M["velours"], 30000))
    for x in range(-2, 3):
        for z in range(-1, 2):
            cv.append(boule((x * 11.2, -.6, 26 + z * 14), (1.1, .8, 1.1), "laiton", 2))
    o += tr(cv, ((0, 0, 0), (-17, 0, 0), 1), ((0, 28, 19), (0, 0, 0), 1))
    for x in (-16, 16):
        o.append(tu([(x - 5, 27, 19.5), (x + 5, 27, 19.5)], 1.8, 12, "laiton", 6))
    o.append(place(relief([(-4, -5), (4, -5), (5, 3), (0, 6), (-5, 3)], 1.0, "laiton", 1.0, .3, faces=2000), (0, -27, 14)))
    o.append(place(oeil_verre(14.6, regard=(-.10, -1, .34), seed=2), (0, -2, 26)))
    TR = (((0, 0, -26), (0, 0, -20), .90), ((1, -4, -7), (0, 0, 0), 1))
    tr(o, *TR)
    vue(52, 30, 30)
    e = pt((-2, -16, 32), *TR)

    def av(T):
        halo(T, (0, .0), .8, (.55, .22, .14), .45, 1.6)

    def ap(T):
        halo(T, e, .20, (.12, .60, .70), .35, 1.4)
        LB.eclat(T, e + (-.055, .085), .035, (2.8, 2.9, 3.0), 1.1, .10, 20)
    ETABLI_("p_critique", o, 13, planches=table_(0, 14, 26, loc=(0, 0, -31)), av=av, ap=ap)


@cle("p_vitesse")
def p_vitesse():
    """Une paire de lacets qui flottent."""
    base()
    laiton()
    matiere("lacet", (.300, .010, .008), .8, relief=.8, ech=.05, ao=4, clair=(.55, .060, .035), sombre=(.02, .002, .002))
    o = []
    TR = (((0, 0, 2), (0, 0, 0), 1),)
    Q = []
    for L in ([(-46, 4, -26), (-34, 0, -8), (-16, -6, -12), (-4, -10, 8), (14, -10, 22), (24, -8, 8), (12, -6, 0), (4, -4, 14), (22, 0, 32), (44, 4, 34)], [(-40, -14, -32), (-22, -18, -26), (-8, -18, -30), (8, -16, -14), (22, -14, -20), (34, -12, -8), (46, -8, 4), (36, -6, 14), (30, -6, 4), (52, -4, 12)]):
        P = spline(np.array(L, float), 200)
        T_, N, B_ = repere(P)
        for k in range(4):                                  # quatre brins tresses a plat
            f = np.linspace(0, 200 * .55, 200) + k * PI / 2
            o.append(tu(P + N * (np.sin(f) * 2.5)[:, None] + B_ * (np.sin(2 * f) * .95)[:, None], 1.65, 7, "lacet", None, True))
        for i, s in ((0, -1), (-1, 1)):                     # ferrets
            d = T_[i] * s
            o.append(tu([P[i] - d * 1.5, P[i], P[i] + d * 8, P[i] + d * 9], [2.3, 2.2, 1.7, 1.2], 14, "laiton", 14))
            Q.append(P[i] + d * 8)
    tr(o, *TR)
    vue(52, 30, 16)
    E = [pt(tuple(p), *TR) for p in Q]

    def av(T):
        for i, (y0, x0, l, c) in enumerate(((.42, -1.1, 1.7, .10), (.10, -1.1, 1.3, -.08), (-.22, -1.1, 2.0, .10), (.66, -.9, 1.6, .06), (-.02, -.4, 1.5, .12))):
            P = [(x0 + l * t, y0 + c * math.sin(t * 5 + i) + .10 * t) for t in np.linspace(0, 1, 12)]
            I, t, _ = trait(P, [.001, .020, .001], 20)
            T.ajoute(np.clip(I, 0, 1) ** 1.3 * .55, (.95, .85, .70))

    def ap(T):
        for i in (1, 3):
            LB.eclat(T, E[i], .035, (3.0, 2.4, 1.4), .9, .12, 20)
        for i, (p, r) in enumerate((((.40, .52), .16), ((.62, -.02), .12))):
            arc(T, p, r * 2.0, 200, 20, .05, (1.0, .80, .55), 1, 0, i, .55, .6, .6)
        LD.poussiere(T, 18, (2.2, 1.6, .9), 3)
    ETABLI_("p_vitesse", o, 15, planches=table_(0, 16, 14, loc=(0, 0, -48)), av=av, ap=ap, kc=2.8, expo=1.2)


@cle("p_pv")
def p_pv():
    """Une doublure de laine epaisse, roulee."""
    base(drap=((.070, .030, .026), dict(cloth=1, lo=.35, hi=2.6)))
    matiere("laine", (.560, .440, .290), .95, relief=1.0, ech=.10, ao=8, clair=(1.0, .90, .70), sombre=(.10, .055, .030), creux=.96)
    cuir_("sangle", (.120, .050, .022))
    laiton()
    t = np.linspace(0, 1, 220)
    a = -PI / 2 + t * 2 * PI * 2.35
    r = 5 + 20.5 * t
    S1 = np.stack([np.cos(a) * r, np.sin(a) * r], 1)
    fin = S1[-1]
    d = S1[-1] - S1[-2]
    # le rouleau finit en bas : la nappe file vers la droite sur la table
    k0 = int(np.argmin(np.abs(a - (a[-1] - ((a[-1] + PI / 2) % (2 * PI))))))
    S1 = S1[:k0 + 1]
    z0 = S1[-1][1]
    S1 = np.r_[S1, np.stack([np.linspace(4, 52, 24), z0 + .6 * np.sin(np.linspace(0, 5, 24))], 1)]
    x, z = np.arange(-32, 56, .6), np.arange(z0 - 8, 32, .6)
    XX, ZZ = np.meshgrid(x, z, indexing="ij")
    D2, sg = np.full(XX.shape, 99.), np.zeros(XX.shape)
    for p, q in zip(S1, S1[1:]):
        e = q - p
        h = np.clip(((XX - p[0]) * e[0] + (ZZ - p[1]) * e[1]) / (e @ e + 1e-9), 0, 1)
        dx, dz = XX - p[0] - e[0] * h, ZZ - p[1] - e[1] * h
        dd = np.hypot(dx, dz)
        m = dd < D2
        D2 = np.where(m, dd, D2)
        sg = np.where(m, np.sign(e[0] * dz - e[1] * dx), sg)
    s2 = D2 * sg                                             # positif : cote interieur (laine)
    v = Vol((-32, -36, z0 - 8), (-32 + .6 * (len(x) - 1), 36, z0 - 8 + .6 * (len(z) - 1)), .6)
    n = np.array(v.D.shape)
    s3 = np.broadcast_to(s2[:n[0], None, :n[2]], tuple(n)).astype(np.float32)
    boucle = bruit_v(v, 3.6, 2.4, 3, 2) + bruit_v(v, 1.7, .9, 5, 2)
    lim = np.abs(v.Y + 1.2 * np.sin(v.X * .2)) - 31
    laine = np.maximum(np.maximum(.2 - s3, s3 - 7.0 + boucle), lim - 1.5 + boucle)
    drap = np.maximum(np.maximum(-s3 - 1.5, s3 - .5), lim) + bruit_v(v, 6, .4, 8)
    o = [v.mesh(laine.astype(np.float32), M["laine"], 140000), v.mesh(drap.astype(np.float32), M["drap"], 60000)]
    hairs(o[0], 11000, 5.0, .34, "laine", 3, (0, -.6, .2), .9)
    for y in (-14, 14):                                     # sangles
        q = np.linspace(-60, 215, 50)
        o.append(ruban_plat([(math.cos(math.radians(w)) * 28.0, y, math.sin(math.radians(w)) * 28.0) for w in q], (0, 1, 0), 3.0, "sangle", 1.2))
        o.append(place(rond(4.2, 1.1, "laiton", (0, 0, 0), n=30, seg=8), (-20, y, 20.5), (0, 0, 90)))
    TR = (((-6, 0, -z0), (0, 0, 0), 1.0), ((0, 4, -33), (0, 0, -58), .92))
    tr(o, *TR)
    vue(52, 30, 26)

    def av(T):
        halo(T, (0, .05), .8, (.70, .42, .20), .45, 1.6)
    ETABLI_("p_pv", o, 17, planches=table_(0, 18, -30, loc=(0, 0, -34)), av=av, foyer=(0, 0), expo=1.3)


def ruban_plat(P, U, w, mat, ep=1.0, n=90):
    """Lame de cuir : section rectangulaire, demi-largeur w suivant U."""
    Q = spline(np.asarray(P, float), n)
    U = np.asarray(U, float) / np.linalg.norm(U)
    T_ = np.gradient(Q, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    N = np.cross(T_, U)
    N /= np.linalg.norm(N, axis=1)[:, None]
    c = [(-w, -ep * .3), (-w * .9, -ep * .5), (w * .9, -ep * .5), (w, -ep * .3), (w, ep * .3), (w * .9, ep * .5), (-w * .9, ep * .5), (-w, ep * .3)]
    V = np.concatenate([Q + U * a + N * b for a, b in c]).reshape(8, n, 3).transpose(1, 0, 2).reshape(-1, 3)
    F = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(n - 1) for j in range(8)] + [tuple(range(7, -1, -1)), tuple((n - 1) * 8 + j for j in range(8))]
    return mesh("lame", V, F, M[mat])


def feuillage(L, mat="feuille", c0=(.02, .10, .02), c1=(.18, .52, .10), lueur=.05):
    """Feuilles : (base 3D, direction 3D, longueur, largeur). Rubans nervures."""
    o = []
    for i, (p, d, l, w) in enumerate(L):
        p, d = np.asarray(p, float), np.asarray(d, float)
        d = d / np.linalg.norm(d)
        h = np.array((0, 0, 1.)) - d * d[2]
        ax = np.cross(d, (0, 0, 1.))
        ax = ax / (np.linalg.norm(ax) + 1e-6)
        k = .8 + .4 * ((i * 37) % 10) / 10
        o.append(LD.ruban([tuple(p), tuple(p + d * l * .5 + h * l * .14), tuple(p + d * l - h * l * .10)], [w * .15, w * .85, w, w * .6, .05], mat, (tuple(np.asarray(c0) * k), tuple(np.asarray(c1) * k)), .22, .06, 14, 7, .35, i, (lueur, lueur), .4, ax=tuple(ax)))
    return o


@cle("p_regen")
def p_regen():
    """Tasse fumante aux herbes."""
    base()
    matiere("gres_e", (.150, .230, .250), .28, lo=.45, hi=1.8, clair=(.55, .72, .72), sombre=(.030, .040, .045), patine=(.30, .16, .07), seuil=.60, creux=.9, ao=8, relief=.35, ech=.05, vernis=.6)
    nacre("feuille", 1.0, .5)
    mk("tisane", (.13, .20, .03), .05, lo=.6, hi=1.6)
    matiere("chanvre", (.330, .230, .120), .85, relief=.6, ech=.05, ao=4, clair=(.80, .62, .36))
    pr = [(.01, 0), (13, 0), (14, 1.2), (13.4, 3), (17, 6), (22.5, 14), (24.6, 24), (24.4, 34), (25.2, 38), (24.6, 39.4), (23.2, 38.6), (22.4, 34), (22.6, 24), (20.4, 15), (15, 8), (.01, 6.6)]
    t = lathe([(max(.01, a), b) for a, b in np.array(spline([(a, b, 0) for a, b in pr], 90))[:, :2]], 90, M["gres_e"])
    P = getV(t)
    P[:, :2] *= (1 + .010 * np.sin(P[:, 2] * 1.5))[:, None]
    setV(t, P)
    o = [bosse_(t, .5, 9, 2), lathe([(.01, 33.4), (22.2, 33.4)], 60, M["tisane"], cap=False)]
    o.append(tu([(22, 0, 33), (33, 0, 34), (38, 0, 24), (34, 0, 13), (22, 0, 11)], [3.4, 2.8, 2.8, 2.8, 3.2], 14, "gres_e", 50))
    so = [bosse_(lathe([(.01, -2.4), (16, -2.4), (18, -1.4), (34, 2.8), (36, 4.2), (34.6, 4.6), (18, .8), (.01, .4)], 90, M["gres_e"]), .4, 9, 5)]
    L = [((-6, -4, 33.6), (-1, -.4, .25), 13, 4.0), ((2, 6, 33.6), (.8, .8, .2), 12, 3.6), ((4, -8, 33.8), (.9, -.7, .3), 12, 3.8), ((-2, -10, 33.7), (-.3, -1, .2), 10, 3.4)]
    br_ = [(4, 6, 33), (8, 10, 44), (6, 12, 56), (12, 12, 68)]  # un brin de menthe dresse
    S_ = spline(np.array(br_, float), 30)
    o.append(tu(S_, [1.1, .9, .4], 7, "tige" if "tige" in M else "feuille", None, True))
    set_col(o[-1], "peint", np.tile((.10, .24, .05, .03), (len(o[-1].data.vertices), 1)).astype(np.float32))
    for i in range(7):
        q = S_[9 + i * 3]
        for s in (1, -1):
            a = i * 1.4 + (0 if s > 0 else PI)
            L.append((q, (math.cos(a), math.sin(a) * .8 - .2, .45), 14 - i * 1.3, 4.6 - i * .4))
    L.append((S_[-1], (.2, -.1, 1), 8, 2.6))
    for x, y, a in ((40, -20, .3), (33, -30, -.4), (-38, -24, 2.6)):      # feuilles tombees sur la table
        L.append(((x, y, -2), (math.cos(a), math.sin(a), .1), 13, 4.4))
    o += feuillage(L)
    TR = (((0, 0, 0), (0, 0, -24), 1.0), ((-4, 0, -28), (0, 0, 0), .94))
    tr(o + so, *TR)
    vue(52, 30, 26)
    c = pt((0, 0, 40), *TR)

    def av(T):
        halo(T, (0, .2), .8, (.45, .50, .22), .45, 1.6)

    def ap(T):
        TT.vapeur(T, tuple(c + (-.12, .06)), 1.0, 3, .85, 4, (.95, .98, .90), .085)
        TT.vapeur(T, tuple(c + (.05, .02)), .9, 8, .55, 3, (.80, .98, .75), .06)
    ETABLI_("p_regen", o + so, 19, planches=table_(0, 20, 18, loc=(0, 0, -31)), av=av, ap=ap, coul=(1.0, .72, .42))


@cle("p_armure")
def p_armure():
    """Boucles de ceinture en fer."""
    base()
    ferre("fer_", (.150, .150, .165))
    ferre("fer2", (.070, .068, .078))
    cuir_("sangle", (.130, .052, .022))
    laiton()

    def boucle_(w, h, r, mat="fer_", ard=True, rond_=.5):
        a = np.linspace(0, 2 * PI, 80, endpoint=False)
        e = 2 / (1 + 2.6 * (1 - rond_))
        P = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e * w, 0 * a, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e * h], 1)
        v = Vol((-w - r - 2, -r - 2, -h - r - 2), (w + r + 2, r + 2, h + r + 2), .42)
        v.add(limb([tuple(p) for p in P] + [tuple(P[0])], [r] * 81, 160, ((0, 1, 0), .72)))
        D = v.D
        for q in range(0, 80, 5):                           # encoches limees
            D = np.maximum(D, -(np.sqrt((v.X - P[q, 0] * 1.08) ** 2 + (v.Y + r * .9) ** 2 + (v.Z - P[q, 2] * 1.08) ** 2) - r * .34))
        o = [v.mesh((D + bruit_v(v, 4, .45, int(w))).astype(np.float32), M[mat], 30000)]
        o.append(tu([(0, 0, -h), (0, 0, h)], r * .62, 12, mat, 8))
        if ard:
            o += [tu([(-1, 1, 0), (w * .3, -r * .9, 0), (w * .75, -r * 1.2, 0), (w + r * 1.1, -r * .9, 0)], [r * .62, r * .60, r * .55, r * .40], 12, mat, 24), place(bague(0, r * .62, r * 1.0, mat), (0, 0, 0))]
        return o
    A_ = boucle_(22, 19, 5.0)
    o = tr(A_, ((0, 0, 0), (0, -8, 0), 1), ((0, 0, 0), (-28, 0, 12), 1), ((-6, 6, 22), (0, 0, 0), 1))
    ce = ruban_plat([(-60, 18, 14), (-34, 14, 18), (-12, 11, 22), (0, 9, 24), (14, 2, 23), (34, -4, 14), (50, -8, 2), (66, -14, 1)], (0, .42, .91), 12.5, "sangle", 2.6)
    o.append(ce)
    for x, y, z in ((32, -7.5, 15.5), (42, -9.2, 8.2)):
        o.append(vers(rond(2.2, .8, "laiton", (0, 0, 0), (90, 0, 0), n=26, seg=8), (x, y, z), (.45, -.7, .45)))
    B_ = boucle_(14, 13, 3.8, "fer2", True, .95)
    o += tr(B_, ((0, 0, 0), (0, 30, 0), 1), ((0, 0, 0), (-72, 0, -20), 1), ((-28, -30, 4.5), (0, 0, 0), 1))
    C_ = boucle_(12, 15, 3.6, "fer_", True, .15)
    o += tr(C_, ((0, 0, 0), (0, -24, 0), 1), ((0, 0, 0), (-76, 0, 24), 1), ((18, -36, 4), (0, 0, 0), 1))
    TR = (((2, 6, -24), (0, 0, 0), .98),)
    tr(o, *TR)
    vue(52, 30, 32)

    def av(T):
        halo(T, (-.05, .1), .8, (.55, .42, .30), .4, 1.6)

    def ap(T):
        for p, r in (((-24, -4, 38), .04), ((-36, -30, 8), .030), ((28, -38, 8), .030)):
            LB.eclat(T, pt(p, *TR), r, (2.6, 2.7, 3.0), .9, r * 3.4, 20)
    ETABLI_("p_armure", o, 21, planches=table_(0, 22, -12, loc=(0, 0, -24.5)), av=av, ap=ap, coul=(.95, .72, .50), kc=4.2)


def aimant_(R=20, w=7.2, L=26, corps="rouge_", bout="acier_c", seed=0, h=5.2):
    """Aimant en fer a cheval, dans le plan XZ, poles vers -Z."""
    v = Vol((-R - w - 3, -h - 3, -L - 12), (R + w + 3, h + 3, R + w + 3), .5)
    d = np.where(v.Z > 0, np.abs(np.hypot(v.X, v.Z) - R), np.abs(np.abs(v.X) - R)) - w
    D = smax(smax(d, np.abs(v.Y) - h, 2.2), -L - 9 - v.Z, .9)
    D = (D + bruit_v(v, 5, .5, seed) + .5 * np.clip(bruit_v(v, 9, 2.2, seed + 3) - 1.0, 0, 1)).astype(np.float32)
    j = -L + 1.5 + .8 * np.sin(v.X * 1.1)
    return [v.mesh(np.maximum(D, j - v.Z).astype(np.float32), M[corps], 50000), v.mesh(np.maximum(D + .5, v.Z - j).astype(np.float32), M[bout], 20000)]


@cle("p_portee")
def p_portee():
    """Aimant de fer a cheval et sa limaille."""
    base()
    matiere("rouge_", (.480, .022, .018), .34, lo=.40, hi=1.7, clair=(1.0, .36, .26), sombre=(.045, .004, .004), patine=(.075, .062, .060), seuil=.60, creux=.94, ao=7, relief=.4, ech=.06, rayures=.7, vernis=.4)
    metaux_()
    ferre("lim", (.090, .090, .105))
    A_ = 34
    o = tr(aimant_(18, 6.6, 20), ((0, 0, 0), (90, 0, 0), 1), ((0, 12, 5.4), (0, 0, 0), 1))       # a plat, poles vers nous
    g = rg(5)
    V, F = [], []
    p1, p2 = np.array((-18., -18.)), np.array((18., -18.))

    def champ(q):
        a, b = q - p1, q - p2
        return a / (a @ a + 4) ** 1.5 - b / (b @ b + 4) ** 1.5
    for i in range(2600):
        s = p1 if i % 2 else p2
        q = s + g.normal(size=2) * np.array((13, 13)) + (0, -7)
        if i % 5 == 0:
            q = np.array((g.uniform(-24, 24), g.uniform(-40, -18)))
        if q[1] > -16 + 2 * g.random() and abs(abs(q[0]) - 18) < 8:
            continue
        if (q[1] > -8 and abs(abs(q[0]) - 18) < 9) or q[1] > 8:
            continue
        f = champ(q)
        m = np.linalg.norm(f) + 1e-9
        u = f / m
        l = g.uniform(1.3, 2.6)
        up = min(1.0, m * 60) * g.uniform(.1, 1.0)
        d3 = np.array((u[0], u[1], up * .9))
        d3 /= np.linalg.norm(d3)
        c = np.array((q[0], q[1], .5 + up * 1.2))
        n_ = np.array((-u[1], u[0], 0)) * .34
        b = len(V)
        for k in (-l, l):
            V += [c + d3 * k - n_, c + d3 * k + n_, c + d3 * k + (0, 0, .5)]
        F += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4), (b + 2, b, b + 3, b + 5), (b, b + 2, b + 1), (b + 3, b + 4, b + 5)]
    o.append(mesh("lim", V, F, M["lim"]))
    for x, y, a in ((-18, -23, 80), (15, -25, 105), (22, -22, 70)):      # deux ou trois clous pris
        k = [tu([(0, 0, -6), (0, 0, 6), (0, 0, 9)], [.9, .8, .1], 8, "acier_c", 8, False), place(ico(2, M["acier_c"]), (0, 0, -6), (0, 0, 0), (1.9, 1.9, .6))]
        o += tr(k, ((0, 0, 0), (0, 84, 0), 1), ((0, 0, 0), (0, 0, -a), 1), ((x, y - 5, 2.6), (0, 0, 0), 1))
    TR = (((0, 4, -6), (0, 0, 24), 1.10),)
    tr(o, *TR)
    vue(51, 30, 48)
    a, b = pt((-18, -20, 3), *TR), pt((18, -20, 3), *TR)

    def ap(T):
        for i, (h_, k) in enumerate(((.16, .9), (.30, .65), (.46, .42))):       # lignes de force
            m = (a + b) / 2
            u = (b - a) / np.linalg.norm(b - a)
            n = np.array((u[1], -u[0]))
            t = np.linspace(0, 1, 30)
            P = a + np.outer(t, b - a) + np.outer(np.sin(t * PI) ** .8 * h_, n) + np.outer((t - .5) * h_ * .8 * np.sin(t * PI), u)
            d = distance(P)
            T.ajoute((np.exp(-(d / .006) ** 2) * .8 + np.exp(-d / .03) * .28) * k, (.45, 1.0, 1.9))
        for p in (a, b):
            halo(T, p, .16, (.35, .8, 1.7), .5, 1.4)
    ETABLI_("p_portee", o, 23, planches=table_(0, 24, -18, loc=(0, 0, -6.6)), ap=ap, coul=(.95, .70, .46), foyer=(0, .05), spp=90)


def page_ecrite(U, V, w, h, seed, c=(.74, .56, .31), encre=(.055, .028, .020), croquis=True):
    """Couleur d'une page de notes : lignes d'une ecriture illisible, un croquis, des taches."""
    n1, n2 = bruit(U / 16 + seed, V / 16, 5, seed), bruit(U / 3 + seed, V / 3, 4, seed + 2)
    p = np.asarray(c) * (1 + .28 * n1 + .12 * n2)[..., None]
    b = np.maximum(np.abs(U) / w, np.abs(V) / h)
    p = p * (1 - .55 * sstep(.78, 1.0, b + .05 * n1))[..., None]
    pas = 3.6
    lg = np.floor(V / pas)
    f = np.abs((V / pas) % 1 - .5 + .16 * bruit(U / 2.2, lg * 3.3, 2, seed + 7))
    mot = (bruit(U / 5, lg * 5.1, 2, seed + 4) > -.22) * (np.abs(U) < w * .80) * (np.abs(V) < h * .84) * (U < w * (.4 + .5 * np.sin(lg * 7.7) ** 2))
    e = sstep(.24, .13, f) * mot * sstep(-.2, .3, np.sin(U * 3.4 + 4 * n2))
    if croquis:
        q = np.hypot(U - croquis[0], V - croquis[1])
        z = q < croquis[2] * 1.45
        e = e * (1 - z)
        r = croquis[2]
        a = np.arctan2(V - croquis[1], U - croquis[0])
        for t in (np.abs(q - r), np.abs(q - r * .55), np.abs(((a * 8 / (2 * PI)) % 1 - .5) * 2 * PI / 8 * q) + 9 * ((q > r * 1.35) | (q < r * .55))):
            e = np.maximum(e, sstep(.55, .25, t))
    return p * (1 - e[..., None]) + np.asarray(encre) * e[..., None]


@cle("p_savoir")
def p_savoir():
    """Carnet corne, plein de notes."""
    base()
    cuir_("couv", (.085, .034, .020))
    nacre("papier", 1.0, .85)
    laiton()
    bois("crayon", (.46, .20, .05), hi=1.6)
    mk("mine", (.03, .03, .035), .3)
    o = []
    n, m = 150, 190
    w, h = 30, 40
    for s in (1, -1):
        for k in range(5):                                  # feuillets en eventail, coins cornes
            u, v_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing="ij")
            U = u * w * (1 - .015 * k * (k % 2))
            V = v_ * h * (1 - .008 * k)
            Z = 6.0 * np.sin(np.clip(u, 0, 1) * PI * .62) * (1 - .10 * k) - 1.3 * k + 1.4 * np.sin(v_ * 2 + k) * u ** 2 * .6 + (2.0 * u ** 5 * (4 - k) * .35)
            # coin corne
            cx, cy = (w, h * (1 if (k + (s > 0)) % 2 else -1))
            t = (np.abs(U - cx) + np.abs(V - cy))
            co = 13 - 2 * k if k < 3 else 6
            pl = np.clip(co - t, 0, None)
            X_ = U - pl * .92
            Y_ = V - np.sign(cy) * pl * .92
            Z = Z + np.minimum(pl, 2.0) * .9
            c = page_ecrite(U - w * .52, V, w * .47, h, 5 + k * 3 + (s > 0) * 7, croquis=((1, 14, 7.0) if s > 0 else (0, -16, 6.0)) if k == 0 else None) if k == 0 else np.array((.66, .50, .28)) * (1 + .2 * bruit(U / 9, V / 9, 3, k))[..., None]
            c = np.where((pl > 0)[..., None], np.array((.60, .44, .24)) * (1 - .5 * np.exp(-(pl / 1.2) ** 2))[..., None], c)
            c = c * (1 - .65 * np.exp(-(u / .10) ** 1.5))[..., None]
            P = np.stack([s * (X_ + .6), Y_, Z + 4], -1).reshape(-1, 3)
            F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) if s > 0 else (i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
            q = mesh("page", P, F, M["papier"])
            set_col(q, "peint", np.concatenate([np.clip(c, 0, 1), 0 * u[..., None] + .02], -1).reshape(-1, 4).astype(np.float32))
            smooth(q)
            o.append(q)
        o.append(place(block(w + 4, h * 2 + 6, 1.8, 5 + (s > 0), M["couv"], 20, .5), (s * (w / 2 + 2), 0, -2)))
    o.append(tu([(0, -h - 2, -1), (0, 0, -1), (0, h + 2, -1)], 2.2, 10, "couv", 12))
    o.append(ruban_plat([(1, h, 9), (3, h * .3, 11), (5, -h * .5, 10.4), (8, -h - 4, 6), (12, -h - 16, -2)], (1, 0, .1), 1.7, "marque" if "marque" in M else "couv", .5))
    for x, y, a, sd in ((38, 30, 24, 3), (-40, -32, -18, 9)):      # billets glisses
        u, v_ = np.meshgrid(np.linspace(-1, 1, 60), np.linspace(-1, 1, 70), indexing="ij")
        c = page_ecrite(u * 11, v_ * 14, 11, 14, sd, (.80, .66, .42), croquis=(0, 3, 4.5))
        k = mesh("billet", np.stack([u * 11, v_ * 14, 1.2 * u * v_ + 1.5 * v_ ** 2], -1).reshape(-1, 3), [(i * 70 + j, (i + 1) * 70 + j, (i + 1) * 70 + j + 1, i * 70 + j + 1) for i in range(59) for j in range(69)], M["papier"])
        set_col(k, "peint", np.concatenate([np.clip(c, 0, 1), 0 * u[..., None] + .02], -1).reshape(-1, 4).astype(np.float32))
        o.append(place(k, (x, y, 1.5), (0, 0, a)))
    cr = [tu([(0, 0, -20), (0, 0, 15)], 1.9, 6, "crayon", 6, False), tu([(0, 0, 15), (0, 0, 20)], [1.9, .5], 6, "crayon", 5, False), tu([(0, 0, 20), (0, 0, 22)], [.5, .1], 6, "mine", 4), bague(-19, 2.1, 1.4, "laiton")]
    o += tr(cr, ((0, 0, 0), (0, 90, 0), 1), ((12, -16, 11.6), (0, 3, 52), 1.15))
    TR = (((0, 0, 3), (0, 0, -16), .96), ((0, 2, -8), (0, 0, 0), 1))
    tr(o, *TR)
    vue(53, 30, 48)

    def av(T):
        halo(T, (0, .1), .8, (.70, .44, .18), .4, 1.6)

    def ap(T):
        LD.poussiere(T, 18, (2.4, 1.6, .7), 3)
        halo(T, (.05, .1), .75, (.9, .6, .25), .10, 1.4)
    ETABLI_("p_savoir", o, 25, planches=table_(0, 26, 14, loc=(0, 0, -8.6)), av=av, ap=ap, coul=(1.0, .72, .44))


# ================================================================== Atelier : objets de couturiere et d'artisan
@cle("u_degats")
def u_degats():
    """Un fil tendu coupe une pomme."""
    base()
    nacre("peau", 1.0, .22)
    nacre("chair", 1.0, .55)
    dore("fil_o", (.95, .60, .18), .22, hi=1.3, rayures=0, relief=.1)
    bois("noyer", (.150, .070, .034), hi=2.2)
    v = Vol((-28, -28, -26), (28, 28, 26), .5)
    r = np.hypot(v.X, v.Y)
    an = np.arctan2(v.Y, v.X)
    D = np.sqrt((v.X / 25) ** 2 + (v.Y / 25) ** 2 + ((v.Z - .06 * r) / 22.5) ** 2)
    D = (D - 1 - .025 * np.cos(an * 5) * sstep(0, -20, v.Z)) * 22
    D = smax(D, -(np.sqrt(v.X ** 2 + v.Y ** 2 + ((v.Z - 27) * .9) ** 2) - 8.5), 5)
    D = smax(D, -(np.sqrt(v.X ** 2 + v.Y ** 2 + ((v.Z + 26) * .9) ** 2) - 6.5), 4).astype(np.float32)
    bas = v.mesh(np.maximum(D, v.Z - 1.0).astype(np.float32), M["peau"], 60000)
    haut = v.mesh(np.maximum(D, 1.0 - v.Z).astype(np.float32), M["peau"], 60000)
    for k in (bas, haut):
        P = getV(k)
        a, q = np.arctan2(P[:, 1], P[:, 0]), np.hypot(P[:, 0], P[:, 1])
        n1, n2 = fbm(P / 9, 4, 3), fbm(np.stack([np.cos(a) * 14, np.sin(a) * 14, P[:, 2] / 14], 1), 4, 5)
        c = np.array((.46, .014, .012)) * (1 + .5 * n1)[:, None]
        c = c + np.clip(n2 * 1.8 - .25, 0, 1)[:, None] * np.array((.55, .30, .05))
        t = np.exp(-(q / 9) ** 2)[:, None]
        c = c * (1 - t) + np.array((.30, .26, .05)) * t
        c = c * (1 - .5 * (fbm(P / 1.1, 2, 9) > .42))[:, None] + (fbm(P / 1.1, 2, 9) > .42)[:, None] * np.array((.25, .16, .06))
        ch = np.array((.86, .72, .42)) * (1 + .10 * fbm(P / 5, 4, 7))[:, None]
        co = 7.2 * (1 + .32 * np.cos(a * 5))
        ch = ch * (1 - .34 * np.exp(-((q - co) / .6) ** 2) - .20 * (q < co))[:, None]
        for i in range(5):                                  # pepins
            b = i * 2 * PI / 5
            d = np.hypot((P[:, 0] - math.cos(b) * 5.2) * math.cos(b) + (P[:, 1] - math.sin(b) * 5.2) * math.sin(b), 1.9 * (-(P[:, 0] - math.cos(b) * 5.2) * math.sin(b) + (P[:, 1] - math.sin(b) * 5.2) * math.cos(b)))
            m = sstep(2.7, 2.2, d)[:, None]
            ch = ch * (1 - m) + np.array((.11, .035, .012)) * m
        m = (np.abs(P[:, 2] - 1.0) < .30) & (q < 25)
        c = np.where(m[:, None], ch, c)
        set_col(k, "peint", np.c_[np.clip(c, 0, 1), 0 * q + .01].astype(np.float32))
    q = [tu([(0, 0, 14), (1, 0, 22), (4, 1, 31)], [1.5, 1.2, 1.7], 9, "noyer", 14)]
    nacre("feuille", 1.0, .5)
    q += feuillage([((2, 0, 25), (.9, -.35, .35), 19, 6.0)])
    T1 = (((0, 0, 0), (0, -17, 0), 1), ((9, 0, 17), (0, 0, 0), 1))
    tr([haut] + q, *T1)
    f = [tu([(-90, -7, 13), (0, -7, 6), (90, -7, -1)], .62, 8, "fil_o", 30), tu([(-90, -7, 13), (0, -7, 6), (90, -7, -1)], .3, 6, "fil_o", 30)]
    TR = (((0, 0, 0), (0, 0, 0), 1.10), ((-2, 0, -13), (0, 0, 0), 1))
    tr([bas, haut] + q + f, *TR)
    vue(52, 30, 24)
    a, b, m = pt((-60, -7, 10.6), *TR), pt((60, -7, 1.4), *TR), pt((26, -7, 4), *TR)

    def ap(T):
        d = distance(np.array([a, b]))
        T.ajoute(np.exp(-(d / .006) ** 2) * .8 + np.exp(-d / .025) * .25, (2.4, 1.5, .5))
        LB.eclat(T, m, .055, (3.0, 2.5, 1.5), 1.1, .22, 10)
        g = rg(4)
        for i in range(16):                                 # jus
            p = m + np.array((g.uniform(-.75, .25), g.uniform(-.05, .10)))
            w = g.uniform(.006, .015)
            I, _, _ = trait([p, p + np.array((g.normal() * .02, g.uniform(.02, .06)))], [w, w * .3], 5)
            T.ajoute(np.clip(I, 0, 1) * .8, (1.8, 1.3, .6))
    COUSU_("u_degats", [bas, haut] + q + f, 1, (.08, .30, .33), ap=ap, ang=70, dec=-.62, kc=3.2)


@cle("u_pv")
def u_pv():
    """Un manteau a deux epaisseurs."""
    base(drap_b=((.030, .052, .110), dict(cloth=1, lo=.35, hi=2.8)), ouate=((.420, .060, .030), dict(cloth=1, lo=.35, hi=1.9)))
    laiton()
    bois("noyer", (.190, .090, .044), hi=2.2)
    matiere("laine", (.560, .440, .290), .95, relief=1.0, ech=.10, ao=6, clair=(1.0, .90, .70), sombre=(.10, .055, .030), creux=.96)
    v = Vol((-46, -24, -50), (46, 22, 42), .62)
    v.add(limb([(-17, 0, 24), (0, 0, 28), (17, 0, 24)], [9, 9.5, 9], 16, ((0, 1, 0), .9)))
    v.add(limb([(0, 0, 22), (0, 0, 0), (0, 0, -24), (0, 0, -50)], [18, 19, 24, 29], 30, ((0, 1, 0), .62)), 6)
    corps = v.D.copy()
    for s in (1, -1):
        v.add(limb([(s * 19, 1, 23), (s * 27, 0, 8), (s * 32, -2, -8), (s * 35, -5, -22)], [8.6, 8.6, 8.6, 9.6], 26, ((0, 1, 0), .85)), 2.2)
    a = np.arctan2(v.X, -v.Y - 0)
    plis = 1.3 * np.sin(v.X * .42 + 1.5 * np.sin(v.Z * .07)) * sstep(0, -40, v.Z) + .8 * np.sin(v.Z * .55 + v.X * .3) * np.exp(-((np.abs(v.X) - 28) / 6) ** 2)
    D = v.D + plis + bruit_v(v, 7, .7, 3)
    w = np.interp(v.Z, [-50, -30, -5, 12, 24, 34], [21, 15.5, 8.5, 6.5, 8.5, 12])       # l'ouverture
    x0 = np.abs(v.X - .8)
    ouv = np.maximum(w - x0, v.Y + 1)                        # < 0 : hors de l'ouverture
    ouv = np.where(v.Y < 1, w - x0, -9.)
    ext = smax(D, ouv.astype(np.float32), .5)
    ext = smax(ext, -(corps + 5.2), .6)
    ext = np.maximum(ext, -50 + 2 + 1.4 * np.sin(v.X * .4) - v.Z)
    o = [v.mesh(ext.astype(np.float32), M["drap_b"], 80000)]
    # la seconde epaisseur : matelassee en losanges
    q = np.abs(np.sin((v.X + v.Z) * .36)) * np.abs(np.sin((v.X - v.Z) * .36))
    ins = corps + 3.4 - 2.0 * q ** .5
    ins = np.maximum(ins, np.maximum(-46 - v.Z, v.Z - 24))
    ins = np.maximum(ins, 1.0 - np.abs(v.X - .8) + 4 * (v.Z > 2) * 0)
    o.append(v.mesh(ins.astype(np.float32), M["ouate"], 80000))
    bd = np.maximum(np.abs(np.maximum(D, -99) + .2) - 1.7 + bruit_v(v, 2.6, 1.0, 5, 2), np.abs(x0 - w - 1.6) - 2.0)      # bord de laine
    bd = np.maximum(bd, np.maximum(v.Y - 1, np.maximum(-49 - v.Z, v.Z - 20)))
    o.append(v.mesh(bd.astype(np.float32), M["laine"], 50000))
    for s in (1, -1):                                       # poignets de laine
        m = np.maximum(np.abs(((v.X - s * 34.5) * s * .20 + (v.Z + 20) * -.98)) - 2.8, np.hypot(np.hypot(v.X - s * 34.5, (v.Y + 4.5) * 1.15), 0) - 10.4)
        o.append(v.mesh((m + bruit_v(v, 2.6, 1.4, 7, 2)).astype(np.float32), M["laine"], 20000))
    c = Vol((-24, -20, 18), (24, 18, 46), .55)               # grand col
    r, an = np.hypot(c.X, c.Y * 1.15 + .8), np.arctan2(c.X, -c.Y)
    h = 32 + 7 * (1 - np.cos(an)) * .5
    cl = np.maximum(np.abs(r - 10.5 - (c.Z - 26) * .30) - 2.6, np.maximum(24 - c.Z, c.Z - h - 1.5))
    cl = np.maximum(cl, (.42 - np.abs(an)) * 12) + bruit_v(c, 2.6, 1.3, 9, 2)
    o.append(c.mesh(cl.astype(np.float32), M["laine"], 30000))
    for i in range(4):
        z = 8 - i * 10
        o.append(vers(lathe([(.01, .5), (1.2, .5), (1.7, 1.1), (2.3, .8), (2.4, 0), (.01, -.4)], 20, M["laiton"]), (float(np.interp(z, [-50, -30, -5, 12], [21, 15.5, 8.5, 6.5])) + 6.4, -17.5 + abs(z + 5) * .02, z), (.25, -1, 0)))
    o += [tu([(-23, 0, 33), (-12, 0, 40), (0, 0, 42.5), (12, 0, 40), (23, 0, 33)], [1.8, 2.4, 2.6, 2.4, 1.8], 10, "noyer", 30), tu([(0, 0, 42), (0, 0, 49), (4, 0, 53), (7, 0, 49), (5, 0, 46)], .8, 8, "laiton", 24)]
    TR = (((0, 0, 0), (0, 0, 16), 1.0), ((0, 0, -2), (0, 0, 0), .97))
    tr(o, *TR)
    vue(52, 30, 5)
    COUSU_("u_pv", o, 2, (.36, .20, .07), (1.0, .72, .30), ang=-58, dec=.72, kc=3.8)


@cle("u_armure")
def u_armure():
    """Une cotte de mailles fine."""
    base(dessous=((.020, .018, .024), dict(cloth=1)))
    acier("maille", (.330, .360, .410), .28, .30, 1.8, edge=1.6)
    cuir_("sangle", (.150, .060, .024))
    laiton()
    v = Vol((-48, -24, -44), (48, 20, 40), .7)
    v.add(limb([(-18, 0, 25), (0, 0, 29), (18, 0, 25)], [8.5, 9, 8.5], 16, ((0, 1, 0), .9)))
    v.add(limb([(0, 0, 22), (0, 0, 2), (0, 0, -18), (0, 0, -42)], [20, 20, 21, 24], 30, ((0, 1, 0), .66)), 6)
    for s in (1, -1):
        v.add(limb([(s * 20, 0, 23), (s * 31, -1, 10), (s * 38, -2, -2)], [8.8, 9.4, 10.2], 20, ((0, 1, 0), .9)), 3)
    D = v.D + 1.2 * np.sin(v.X * .30 + .8 * np.sin(v.Z * .1)) * sstep(8, -36, v.Z) + bruit_v(v, 9, .8, 3)
    D = smax(D, -(np.sqrt(v.X ** 2 + (v.Y + 5) ** 2 + (v.Z - 39) ** 2) - 13.0).astype(np.float32), 1.0).astype(np.float32)
    g = np.stack(np.gradient(D, v.h), -1)
    o = [v.mesh(np.maximum(D + 1.6, -43 - v.Z).astype(np.float32), M["dessous"], 30000)]
    pas = 2.75
    a = np.linspace(0, 2 * PI, 15)[:-1]
    b = np.linspace(0, 2 * PI, 6)[:-1]
    R, r = 1.95, .46
    A_, B_ = np.meshgrid(a, b, indexing="ij")
    tore = np.stack([np.cos(A_) * (R + r * np.cos(B_)), np.sin(A_) * (R + r * np.cos(B_)), np.sin(B_) * r], -1).reshape(-1, 3)
    n, m = len(a), len(b)
    Ft = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]
    G = []
    zs = np.arange(-41, 37, pas * .78)
    for i, z in enumerate(zs):
        for x in np.arange(-47, 47, pas):
            G.append((x + (pas / 2 if i % 2 else 0), 0, z, i))
    Gq = np.array(G)
    P = v.onto(D, Gq[:, :3], (0, -1, 0), .5, 22)
    ij = np.clip(((P - v.lo if hasattr(v, "lo") else P - np.array((-48, -24, -44))) / v.h).astype(int), 1, np.array(D.shape) - 2)
    val = D[ij[:, 0], ij[:, 1], ij[:, 2]]
    N = g[ij[:, 0], ij[:, 1], ij[:, 2]]
    N = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-6)
    ok = (np.abs(val - .5) < 1.2) & (N[:, 1] < .15)
    VV, FF = [], []
    k = 0
    for p, nn, i in zip(P[ok], N[ok], Gq[ok, 3].astype(int)):
        t = math.radians(38 if i % 2 else -38)               # les rangs se couchent en sens contraire
        u = np.cross((0, 0, 1.), nn)
        u /= np.linalg.norm(u) + 1e-6
        w = np.cross(nn, u)
        n2 = nn * math.cos(t) + w * math.sin(t)
        w2 = np.cross(n2, u)
        VV.append(p + tore[:, :1] * u + tore[:, 1:2] * w2 + tore[:, 2:] * n2)
        FF += [tuple(q + k for q in f) for f in Ft]
        k += len(tore)
    c = mesh("mailles", np.concatenate(VV), FF, M["maille"])
    smooth(c)
    o.append(c)
    q = np.linspace(-1, 1, 40)                               # encolure de cuir
    e = [tuple(p) for p in v.onto(D, [(x * 13.5, 0, 27.5 + 9.5 * x * x) for x in q], (0, -1, 0), .9, 22)]
    o.append(tu(e, 1.6, 8, "sangle", 60))
    TR = (((0, 0, 0), (0, 0, 20), 1.0), ((0, 0, 2), (0, 0, 0), 1.10))
    tr(o, *TR)
    vue(52, 30, 6)

    def ap(T):
        for p, r_ in (((-14, -18, 18), .045), ((8, -20, -10), .032), ((30, -10, 14), .028)):
            LB.eclat(T, pt(p, *TR), r_, (2.6, 2.8, 3.0), .9, r_ * 3.4, 20)
    COUSU_("u_armure", o, 3, (.30, .09, .10), (1.0, .66, .26), ang=55, dec=-.74, ap=ap, kc=4.6, kg=9, kd=10, expo=1.6, foyer=(0, 0))


@cle("u_regen")
def u_regen():
    """Un bouquet d'herbes suspendu."""
    base()
    nacre("feuille", 1.0, .55)
    matiere("chanvre", (.400, .280, .140), .85, relief=.6, ech=.05, ao=4, clair=(.85, .66, .38))
    ferre("fer_")
    g = rg(8)
    o, L = [], []
    for i in range(30):                                     # tiges, tete en bas
        a, q = g.uniform(0, 2 * PI), g.random() ** .5
        x, y = math.cos(a) * q, math.sin(a) * q
        e = np.array((x * 33, y * 20 - 2, -34 - g.uniform(-10, 12) + 12 * q))
        P = spline(np.array([(x * 7, y * 6, 38 + g.uniform(-3, 5)), (x * 3.6, y * 3.6, 22), (x * 8, y * 7, 6), tuple(e * .62 + (0, 0, -4)), tuple(e)]), 40)
        o.append(tu(P, [1.0, .9, .5], 6, "feuille", None, True))
        set_col(o[-1], "peint", np.tile((.20, .26, .09, .02), (len(o[-1].data.vertices), 1)).astype(np.float32))
        if i % 3:
            for j in range(13, 39, 4):
                b = g.uniform(0, 2 * PI)
                L.append((P[j], (math.cos(b), math.sin(b) * .8 - .3, -.55), g.uniform(9, 14), g.uniform(2.6, 4.0)))
        else:                                               # epis de lavande
            for j in range(20, 40, 1):
                b = j * 2.4
                k = ico(1, M["feuille"])
                place(k, P[j] + np.array((math.cos(b) * 1.8, math.sin(b) * 1.8, 0)), (0, 0, 0), (1.5, 1.5, 2.0))
                set_col(k, "peint", np.tile((*(np.array((.30, .16, .62)) * g.uniform(.7, 1.5)), .05), (len(k.data.vertices), 1)).astype(np.float32))
                o.append(k)
    o += feuillage(L, c0=(.03, .10, .035), c1=(.24, .50, .14))
    o.append(tours(5.6, 6, 1.35, "chanvre"))
    place(o[-1], (0, 0, 15))
    o += corde([(0, 0, 24), (3, -3, 36), (0, -2, 47), (0, -2, 70)], 1.2, "chanvre") + corde([(4, -5, 20), (13, -10, 14), (17, -12, 2), (15, -12, -8)], 1.0, "chanvre") + corde([(4, -5, 20), (15, -8, 22), (22, -10, 14), (24, -10, 6)], 1.0, "chanvre")
    TR = (((0, 0, 1), (0, 8, 0), .98),)
    tr(o, *TR)
    vue(52, 30, 0)
    COUSU_("u_regen", o, 4, (.36, .24, .10), (.80, .95, .40), ang=80, dec=-.70, kc=3.4)


@cle("u_vitesse")
def u_vitesse():
    """Une semelle cloutee."""
    base()
    cuir_("cuir_s", (.230, .105, .045))
    cuir_("talon", (.090, .038, .020))
    metaux_()
    matiere("chanvre", (.560, .420, .230), .85, relief=.6, ech=.05, ao=4, clair=(.95, .80, .52))
    out = [(-9.5, -42), (-12, -30), (-10.5, -16), (-9.6, -4), (-13.4, 8), (-16.4, 22), (-14.6, 35), (-6, 45), (4, 46), (12.4, 37), (15.6, 23), (13.4, 8), (9.4, -4), (10.4, -18), (12, -30), (9.5, -42), (0, -46)]
    C_ = courbe2(out, 160)
    o = [relief([tuple(p) for p in C_], 2.4, "cuir_s", 1.2, .45, faces=20000), place(relief([tuple(np.asarray(p) * 1.03) for p in C_], 1.6, "talon", 1.0, .5, faces=12000), (0, 3.6, 0))]
    ht = [p for p in C_ if p[1] < -14]
    o.append(place(relief([tuple(p) for p in ht], 3.6, "talon", 1.0, .45, faces=9000), (0, -4.8, 0)))
    fer = [(-10.6, -20), (-11.4, -31), (-8, -41), (0, -44), (8, -41), (11.4, -31), (10.4, -20)]
    P = spline(np.array([(x, 0, z) for x, z in fer]), 60)
    o.append(tu(P * (1, 1, 1) + (0, -8.6, 0), 2.1, 8, "fer_"))
    for i in range(7):
        p = P[4 + i * 8]
        o.append(place(boule((0, 0, 0), (1.4, 1.0, 1.4), "acier_c", 3), (p[0], -10.8, p[2])))
    ctr = np.array(C_) * np.array((.80, .895)) + (0, .5)      # couture du bord
    n = len(ctr)
    for i in range(0, n, 3):
        if ctr[i][1] > -12:
            a, b = ctr[i], ctr[(i + 2) % n]
            o.append(tu([(a[0], -2.6, a[1]), ((a[0] + b[0]) / 2, -3.3, (a[1] + b[1]) / 2), (b[0], -2.6, b[1])], [.5, .7, .5], 6, "chanvre", 6))
    g = rg(3)
    cl = []
    for z in np.arange(4, 40, 6.2):
        w = float(np.interp(z, [2, 10, 22, 34, 41], [7, 9.6, 11.4, 9.4, 4.5]))
        k = 4 if w > 8 else 3
        for i in range(k):
            cl.append((-w + 2 * w * i / (k - 1), z + (1.6 if i % 2 else 0)))
    cl += [(-4, -23), (4, -23), (-4.6, -31), (4.6, -31), (0, -27), (0, -36)]
    for i, (x, z) in enumerate(cl):                         # clous a tete taillee, un manque
        if i == 9:
            o.append(place(boule((0, 0, 0), (1.2, .5, 1.2), "talon", 2), (x, -2.6, z)))
            continue
        y = -2.4 if z > -12 else -8.4
        h = facettes_(lathe([(2.7, 0), (2.5, .9), (1.2, 2.6), (.01, 3.0)], 6, M["acier_c"], smooth=False))
        o.append(vers(place(h, (0, 0, 0), (0, 0, g.uniform(0, 60))), (x, y, z), (g.normal() * .05, -1, g.normal() * .05)))
    TR = (((0, 0, 0), (0, 0, 16), 1.0), ((0, 0, 0), (-10, 0, 0), 1), ((0, 0, 0), (0, 33, 0), 1.10))
    tr(o, *TR)
    vue(53, 30)

    def av(T):
        for i in range(6):
            d = -.62 + i * .24
            p = np.array((-1.05 + .1 * i, -.72 - .25 * (i % 2))) + np.array((-.62, .78)) * d * .0
            u = np.array((math.sin(math.radians(33)), math.cos(math.radians(33))))
            m = np.array((u[1], -u[0])) * d
            I, t, _ = trait([m - u * 1.4, m - u * .3], [.001, .018], 8)
            T.ajoute(np.clip(I, 0, 1) * t * .6, (1.3, .80, .35))

    def ap(T):
        for x, z, r in ((-3.8, 10, .04), (3.5, 28, .034), (0, -27, .034)):
            LB.eclat(T, pt((x, -8, z), *TR), r, (2.8, 2.8, 2.9), .9, r * 3.4, 20)
    COUSU_("u_vitesse", o, 5, (.07, .26, .16), (1.0, .70, .28), ang=33, dec=.80, av=av, ap=ap, kc=4.0)


@cle("u_hate")
def u_hate():
    """Un ressort neuf, bien huile."""
    base()
    acier("ressort", (.420, .450, .500), .14, .35, 1.8, edge=1.4)
    laiton()
    gemme("huile", (.30, .10, .0), (1.0, .52, .04), (1, .90, .50), 1.0, .05, .03, .2)
    n, T_ = 700, 8.2
    t = np.linspace(0, 1, n)
    a = t * T_ * 2 * PI
    z = -38 + 76 * np.interp(t, [0, 1 / T_, 1 - 1 / T_, 1], [0, .055, .945, 1])
    R = 18.0
    H = np.stack([np.cos(a) * R, np.sin(a) * R, z], 1)
    o = [tu(H, 3.3, 16, "ressort", None, True)]
    o += [place(lathe([(.01, 0), (24, 0), (25, 1), (25, 4), (23.5, 5.4), (12, 5.8), (11, 9), (.01, 9.6)], 70, M["laiton"]), (0, 0, -47)), place(lathe([(.01, 0), (11, .6), (12, 3.8), (23.5, 4.2), (25, 5.6), (25, 8.6), (24, 9.6), (.01, 9.6)], 70, M["laiton"]), (0, 0, 37.5))]
    g = rg(5)
    for i in range(26):                                     # gouttes d'huile
        k = int(g.uniform(.08, .95) * n)
        p = H[k]
        if p[1] > 4:
            continue
        r = g.uniform(1.2, 2.6)
        o.append(boule(p + np.array((0, -2.2, -3.2)), (r * .9, r * .9, r * 1.35), "huile", 3))
    for x, z0, r in ((-10, -31, 2.6), (12, 4, 2.2), (6, -20, 2.4)):
        o.append(tu([(x, -19, z0 + r * 3.4), (x, -19, z0 + r), (x, -19, z0), (x, -19, z0 - r * .9)], [.1, r * .55, r, r * .3], 14, "huile", 16))
    TR = (((0, 0, 0), (0, 0, 20), 1.0), ((0, 0, 0), (0, 24, 0), .98))
    tr(o, *TR)
    vue(53, 32, 8)
    e, b = pt((0, 0, 47), *TR), pt((0, 0, -47), *TR)
    u = (e - b) / np.linalg.norm(e - b)
    m = np.array((u[1], -u[0]))

    def av(T):
        for i, d in enumerate((-.62, -.48, .50, .64)):      # detente : traits de part et d'autre
            for s in (1, -1):
                p = (e + b) / 2 + m * d + u * s * .18
                I, t_, _ = trait([p, p + u * s * (.62 - .1 * (i % 2))], [.020, .001], 8)
                T.ajoute(np.clip(I, 0, 1) * (1 - t_) * .75, (1.5, .95, .35))

    def ap(T):
        for p, r in (((-14, -14, 20), .05), ((10, -17, -8), .036), ((-20, -16, 44), .036)):
            LB.eclat(T, pt(p, *TR), r, (2.8, 2.8, 2.9), 1.0, r * 3.4, 20)
    COUSU_("u_hate", o, 6, (.07, .15, .36), (1.0, .66, .24), ang=-24 + 90, dec=-.86, av=av, ap=ap, kc=3.6)


@cle("u_zone")
def u_zone():
    """Un tres grand compas : il embrasse toute la table."""
    base()
    ferre("bati", (.075, .080, .100))
    laiton()
    acier("acier_c", (.330, .350, .390), .26, .34, 1.9, edge=2.4)
    nacre("craie_", 1.0, .9)
    h = np.array((0., 0, 44))
    P1, P2 = np.array((-40., 0, -44)), np.array((40., 0, -44))
    o = []
    for p in (P1, P2):
        d = (p - h) / np.linalg.norm(p - h)
        L = np.linalg.norm(p - h)
        n = np.array((d[2], 0, -d[0]))
        f = [(0, 3.2), (.10, 4.4), (.30, 5.2), (.62, 4.4), (.80, 3.0), (.86, 2.4)]
        k = relief([tuple((h + d * L * t + n * w)[[0, 2]]) for t, w in f] + [tuple((h + d * L * t - n * w)[[0, 2]]) for t, w in f[::-1]], 2.6, "bati", 1.0, .45, faces=9000)
        o.append(k)
        o.append(relief([tuple((h + d * L * t + n * w * .42)[[0, 2]]) for t, w in f[1:5]] + [tuple((h + d * L * t - n * w * .42)[[0, 2]]) for t, w in f[1:5][::-1]], 3.3, "laiton", 1.0, .4, faces=5000))
        o.append(tu([h + d * L * .84, h + d * L * .92, p], [2.3, 1.8, .15], 12, "acier_c", 14))
        for t in (.66, .84):
            o.append(vers(lathe([(1.6, -1.8), (3.8, -1.4), (4.2, 0), (3.8, 1.4), (1.6, 1.8)], 24, M["laiton"], cap=False), h + d * L * t, d))
        o.append(place(boule((0, 0, 0), (1.8, 1.3, 1.8), "laiton", 3), tuple(h + d * L * .75 + (0, -2.6, 0))))
    a = np.linspace(math.radians(180 + 28), math.radians(360 - 28), 80)      # secteur gradue
    R = 47
    o.append(tu(np.stack([np.cos(a) * R, 0 * a + 1.5, h[2] + np.sin(a) * R], 1), 1.0, 4, "laiton", None, False))
    o.append(relief([(math.cos(q) * (R + 3.4), h[2] + math.sin(q) * (R + 3.4)) for q in a] + [(math.cos(q) * (R - 3.4), h[2] + math.sin(q) * (R - 3.4)) for q in a[::-1]], 1.0, "laiton", 1.0, .45, faces=12000))
    for i, q in enumerate(np.linspace(math.radians(214), math.radians(326), 29)):
        l = 2.6 if i % 4 == 0 else 1.4
        c, s = math.cos(q), math.sin(q)
        o.append(tu([(c * (R + 2.8), -1.2, h[2] + s * (R + 2.8)), (c * (R + 2.8 - l * 1.5), -1.2, h[2] + s * (R + 2.8 - l * 1.5))], .38, 5, "bati", 3))
    o.append(vers(facettes_(lathe([(.01, -4), (9.5, -4), (10.5, -2.8), (10.5, 2.8), (9.5, 4), (5, 4.2), (4.6, 6.2), (.01, 6.6)], 40, M["laiton"], smooth=True)), tuple(h), (0, -1, 0)))
    o.append(vers(lathe([(2.0, 0), (1.9, 1.0), (.01, 1.2)], 6, M["bati"], smooth=False), tuple(h + (0, -6.4, 0)), (0, -1, 0)))
    TR = (((0, 0, 0), (0, 0, 12), 1.0), ((0, 0, 0), (0, -6, 0), 1.04), ((0, 0, -1), (0, 0, 0), 1))
    tr(o, *TR)
    vue(52, 30)
    a_, b_, c_ = pt(P1, *TR), pt(P2, *TR), pt(h, *TR)
    R0 = float(np.linalg.norm(b_ - a_))

    def av(T):
        for R_, k in ((R0, 1.0), (R0 * .70, .55), (R0 * .40, .40), (R0 * 1.32, .45)):          # arcs a la craie
            d = np.abs(np.hypot(X - a_[0], Y - a_[1]) - R_)
            g = np.clip(.75 + bruit(X * 26, Y * 26, 3, 5) * 1.3, 0, 1.3)
            T.ajoute(np.exp(-(d / .010) ** 2) * g * .62 * k, (.95, .92, .85))

    def ap(T):
        LB.eclat(T, b_, .045, (3.0, 2.6, 1.8), 1.0, .16, 20)
        LB.eclat(T, c_ + (-.03, .04), .036, (3.0, 2.5, 1.6), .8, .12, 20)
        halo(T, a_, .10, (1.4, 1.0, .5), .5, 1.4)
    COUSU_("u_zone", o, 7, (.08, .12, .32), (1.0, .82, .50), ang=8, dec=-.88, av=av, ap=ap, kc=4.0)


@cle("u_duree")
def u_duree():
    """Une bobine enorme, a cote d'un de et d'une aiguille."""
    base()
    bois("chene", (.230, .125, .058), hi=2.0)
    matiere("fil_r", (.290, .008, .018), .62, relief=.4, ech=.05, ao=4, clair=(.52, .040, .045), sombre=(.03, .001, .003))
    metaux_()
    argente("argent")
    o, g = bobine_(84, 38, 17, "fil_r", "chene", 1.35, 5, 5, 12)
    for z in (2.5, 81.5):                                   # cercles de fer sur les joues
        o.append(place(bague_plate(38.4, .9, 1.7, "fer_"), (0, 0, z)))
    for i in range(10):
        a = i * PI / 5
        o.append(boule((math.cos(a) * 28, math.sin(a) * 28, 84.2), (1.7, 1.7, 1.0), "fer_", 2))
    o.append(tu([(25, -14, 40), (33, -18, 34), (36, -24, 12), (34, -36, 1), (16, -46, 1), (-10, -44, 1), (-34, -50, 1), (-70, -44, 1)], 1.3, 8, "fil_r", 120))
    de = lathe([(8.0, 0), (8.6, .6), (8.4, 1.6), (7.4, 9), (6.0, 14), (3.4, 16.6), (.01, 17.2)], 60, M["argent"])
    P = getV(de)
    a = np.arctan2(P[:, 1], P[:, 0])
    P[:, :2] *= (1 - .045 * (np.sin(a * 16) * np.sin(P[:, 2] * 1.9) > .35) * (P[:, 2] > 3))[:, None]
    setV(de, P)
    o.append(place(de, (-34, -34, 0), (0, 0, 0), 1.0))
    ai = [tu([(0, 0, -16), (0, 0, 8), (0, 0, 19)], [1.0, .85, .1], 10, "acier_c", 14), rond(1.4, .45, "acier_c", (0, 0, -17.5), n=24, seg=8)]
    o += tr(ai, ((0, 0, 0), (0, 90, 0), 1), ((10, -52, 1.4), (0, 0, 14), 1))
    TR = (((4, 6, -44), (0, 0, 0), 1.0),)
    tr(o, *TR)
    vue(54, 34, 18)

    def av(T):
        T.assombrit(.6 * np.exp(-(((X - .05) / .85) ** 2 + ((Y + .72) / .22) ** 2)))

    def ap(T):
        LB.eclat(T, pt((-36, -42, 13), *TR), .035, (2.8, 2.8, 3.0), .9, .12, 20)
    COUSU_("u_duree", o, 8, (.11, .30, .27), (1.0, .80, .40), ang=84, dec=.80, av=av, ap=ap, kc=2.6)


@cle("u_critique")
def u_critique():
    """Un oeil qui vise, pris dans une mire d'aiguilles."""
    base()
    metaux_()
    nacre("oeil_n", 1.0, .06)
    mk("peau_o", (.300, .170, .125), .50, lo=.40, hi=1.6, edge=.7, scale=.08, ao=8, bump=.35, bump_scale=.9, cavity=.95, cav_col=(.07, .02, .02))
    mk("cil", (.012, .008, .008), .5)
    v = Vol((-40, -22, -30), (40, 22, 30), .5)
    v.add(ell((0, 14, 0), (46, 22, 40)))
    b = np.sqrt(v.X ** 2 + (v.Y - 5) ** 2 + v.Z ** 2)
    v.D = smin(v.D, (b - 19.6).astype(np.float32), 5)         # les paupieres epousent le globe
    x = v.X / 24
    hb, bs = 11.5 * np.clip(1 - x ** 2, 0, 1) ** .72 + 1.5 * x, -7.2 * np.clip(1 - x ** 2, 0, 1) ** .8 + 1.0 * x
    f = np.maximum(np.maximum(v.Z - hb, bs - v.Z), np.abs(v.X) - 24)
    D = smax(v.D, -np.maximum(f, v.Y - 4).astype(np.float32), 1.2)
    D = D - 1.0 * np.exp(-((v.Z - hb - 1.6) / 1.2) ** 2) * (np.abs(x) < 1.05) - .7 * np.exp(-((v.Z - bs + 1.4) / 1.1) ** 2) * (np.abs(x) < 1.05)
    D = D + 1.3 * np.exp(-((v.Z - hb - 5.6 + 1.2 * x) / .9) ** 2) * (np.abs(x) < 1.15) + .55 * np.exp(-((v.Z - bs + 5.0 + 2 * x * x) / .9) ** 2) * (np.abs(x) < .95)
    D = np.maximum(D, np.sqrt((v.X / 38) ** 2 + (v.Z / 27) ** 2) * 27 - 27)
    o = [v.mesh((D + bruit_v(v, 4, .35, 3)).astype(np.float32), M["peau_o"], 90000)]
    o.append(place(oeil_verre(17.6, ((.02, .10, .04), (.20, .72, .22), (.95, .85, .30)), 5, regard=(0, -1, 0), rp=.10), (0, 5, 1.5)))
    for i in range(23):                                     # cils
        x_ = -.92 + 1.84 * i / 22
        z = 11.5 * (1 - x_ ** 2) ** .72 + 1.5 * x_
        y = -math.sqrt(max(1, 19 ** 2 - (x_ * 24) ** 2 * .7)) + 4
        o.append(tu([(x_ * 24, y, z), (x_ * 27, y - 4, z + 2.6), (x_ * 31, y - 5.5, z + 6.5)], [.6, .45, .08], 5, "cil", 8))
    TR0 = (((0, 6, 0), (0, 0, 0), .92),)
    tr(o, *TR0)
    m = [place(bague_plate(37, 1.7, 2.0, "laiton"), (0, 0, 0), (90, 0, 0)), place(bague_plate(41.5, .8, 1.2, "fer_"), (0, 0, 0), (90, 0, 0))]
    for i in range(48):
        a = i * PI / 24
        l = 3.2 if i % 4 == 0 else 1.7
        m.append(tu([(math.cos(a) * 35.4, -1.5, math.sin(a) * 35.4), (math.cos(a) * (35.4 - l), -1.5, math.sin(a) * (35.4 - l))], .42, 5, "laiton", 3))
    for i in range(4):                                      # quatre aiguilles pour croisee
        a = 90 * i
        k = [tu([(0, 0, 10.5), (0, 0, 24), (0, 0, 49)], [.1, .95, 1.25], 10, "acier_c", 14), rond(1.7, .55, "acier_c", (0, 0, 51), n=24, seg=8)]
        m += tr(k, ((0, 0, 0), (0, a, 0), 1))
    tr(m, ((0, -21, 0), (0, 0, 0), 1))
    TR = (((0, 0, 0), (0, 0, 7), 1.0), ((0, 0, 0), (0, -6, 0), .98))
    tr(o + m, *TR)
    vue(52, 30)
    c = pt((0, -14, 1), *TR0, *TR)

    def ap(T):
        halo(T, c, .26, (.30, 1.1, .25), .30, 1.4)
        LB.eclat(T, c + (-.07, .09), .034, (2.8, 2.9, 2.9), 1.1, .10, 20)
        for i in range(4):
            a = math.radians(90 * i + 6)
            halo(T, c + np.array((math.cos(a), math.sin(a))) * .20, .05, (1.8, 2.2, 1.2), .7, 1.4)
    COUSU_("u_critique", o + m, 9, (.12, .30, .14), (1.0, .80, .34), ang=20, dec=.90, ap=ap, kc=3.2, foyer=(0, 0))


@cle("u_aimant")
def u_aimant():
    """Un aimant attire des clous."""
    base()
    matiere("bleu_", (.020, .080, .330), .32, lo=.40, hi=1.9, clair=(.30, .60, 1.0), sombre=(.004, .008, .035), patine=(.085, .062, .050), seuil=.60, creux=.94, ao=7, relief=.4, ech=.06, rayures=.7, vernis=.4)
    metaux_()
    o = tr(aimant_(18, 7.4, 16, "bleu_", "acier_c", 4, 6.0), ((0, 0, 0), (0, 0, 14), 1), ((0, 0, 16), (0, 0, 0), 1.04))
    g = rg(7)
    n_ = 0

    def clou(p, d, l, s=1.0):
        k = [tu([(0, 0, 0), (0, 0, l * .82), (0, 0, l)], [1.25, 1.1, .08], 6, "acier_c", 10, False), lathe([(.01, -1.1), (2.7, -.9), (2.9, -.2), (1.3, .6), (.01, .7)], 14, M["acier_c"])]
        for q in k:
            place(q, (0, 0, 0), (0, 0, 0), s)
            vers(q, tuple(p), tuple(d))
        return k
    for s in (1, -1):                                       # grappes collees aux poles
        for i in range(11):
            a = g.uniform(0, 2 * PI)
            r = 6.0 * g.random() ** .5
            p = np.array((s * 18.5 + math.cos(a) * r, math.sin(a) * r * .7 - 2, -10.5))
            d = np.array((math.cos(a) * .55 - s * .12, math.sin(a) * .4 - .15, -1))
            if i % 3 == 0:
                o += clou(p + d * 17, -d, 17)
            else:
                o += clou(p, d, g.uniform(14, 19))
    V_ = [((-8, -4, -36), 62), ((8, -10, -30), -48), ((-33, 0, -40), 24), ((36, -4, -38), -30), ((1, -6, -47), 8), ((24, -10, -46), -14), ((-20, -12, -48), 30), ((-42, -6, -20), 58), ((44, -8, -16), -62)]
    Q = []
    for i, (p, a) in enumerate(V_):                         # ceux qui volent
        pole = np.array((18.5 if p[0] > 0 else -18.5, 0, -8.))
        d = pole - p
        d = d / np.linalg.norm(d) + g.normal(size=3) * .12
        o += clou(p, d, g.uniform(15, 18))
        Q.append((np.array(p, float), pole))
    TR = (((0, 0, 0), (0, 0, 0), 1.0), ((0, 0, 3), (0, 6, 0), .98))
    tr(o, *TR)
    vue(53, 32)

    def av(T):
        for (p, pole) in Q:
            a, b = pt(tuple(p - (pole - p) * .35), *TR), pt(tuple(p), *TR)
            I, t, _ = trait([a, b], [.001, .014], 8)
            T.ajoute(np.clip(I, 0, 1) * t * .8, (.45, .90, 1.8))
        for s in (1, -1):
            halo(T, pt((s * 18.5, 0, -10), *TR), .34, (.18, .50, 1.3), .7, 1.5)

    def ap(T):
        for s in (1, -1):
            halo(T, pt((s * 18.5, -6, -10), *TR), .17, (.35, .8, 1.7), .5, 1.4)
        LB.eclat(T, pt((-19, -8, 25), *TR), .036, (2.6, 2.8, 3.0), .9, .13, 20)
    COUSU_("u_aimant", o, 10, (.36, .23, .10), (.98, .86, .60), ang=-70, dec=-.90, av=av, ap=ap, kc=3.8)


@cle("u_savoir")
def u_savoir():
    """Un vieux carnet relie."""
    base()
    cuir_("couv", (.050, .100, .058))
    cuir_("dos", (.120, .046, .022))
    metaux_()
    nacre("papier", 1.0, .9)
    W, H_, E = 27, 37, 8.5
    v = Vol((-W - 4, -E - 5, -H_ - 4), (W + 6, E + 5, H_ + 4), .5)
    o = []
    us = bruit_v(v, 5, .8, 3)
    for s in (1, -1):
        d = box((1, s * E, 0), (W, 1.5, H_), .9)
        v2 = v.new()
        v2.add(d)
        k = v2.D + us * .5
        if s < 0:                                           # cadre estampe et losange
            r = np.maximum(np.abs(v.X - 1) - W, np.abs(v.Z) - H_)
            for t in (-4.0, -5.8):
                k = k + .8 * np.exp(-((r - t) / .40) ** 2) * (v.Y < -E)
            q = np.abs(v.X - 1) / 13 + np.abs(v.Z) / 18
            for t in (1.0, .86):
                k = k + .8 * np.exp(-((q - t) / .035) ** 2) * (v.Y < -E)
            k = k + .6 * np.clip(bruit_v(v, 6, 2, 9) - .6, 0, 1) * (v.Y < -E)
        o.append(v2.mesh(k.astype(np.float32), M["couv"], 50000))
    v3 = v.new()
    v3.add(limb([(-W + 1, 0, -H_), (-W + 1, 0, H_)], [E + 1.4, E + 1.4], 20, ((1, 0, 0), .55)))
    k = np.maximum(v3.D, np.abs(v.Z) - H_)
    for z in (-24, -8, 8, 24):                              # nerfs du dos
        k = k - 1.5 * np.exp(-((v.Z - z) / 1.5) ** 2) * (v.X < -W + 6)
    k = np.maximum(k, v.X + W - 6.5)
    o.append(v3.mesh((k + us * .5).astype(np.float32), M["dos"], 40000))
    n = 40                                                   # tranche de papier : feuillets inegaux
    g = rg(6)
    for i in range(n):
        y = -E + 1.8 + (2 * E - 3.6) * i / (n - 1)
        w = W - 1.6 + g.normal() * .5
        q = mesh("f", [(-W + 3, y, -H_ + 2.2), (w, y + g.normal() * .2, -H_ + 2.2 + abs(g.normal()) * .4), (w, y + g.normal() * .2, H_ - 2.2 - abs(g.normal()) * .4), (-W + 3, y, H_ - 2.2)], [(0, 1, 2, 3)], M["papier"])
        c = np.array((.62, .46, .25)) * g.uniform(.55, 1.15)
        set_col(q, "peint", np.tile((*c, .01), (len(q.data.vertices), 1)).astype(np.float32))
        apply_mod(q, "SOLIDIFY", thickness=.30, offset=0)
        o.append(q)
    for x, z, a in ((W + 1, H_, 0), (W + 1, -H_, 90)):       # coins de laiton
        k = relief([(0, 0), (-10, 0), (-7.5, -3), (-3, -7.5), (0, -10)], 1.0, "laiton", 1.0, .35, faces=3000)
        o.append(place(place(k, (0, 0, 0), (0, a, 0)), (x + .3, -E - .9, z * 1.008)))
        o.append(boule((x - 3.2, -E - 2.2, z - math.copysign(3.2, z)), (1.1, .8, 1.1), "laiton", 2))
    st = [(W - 18, -E - 2, 0), (W - 4, -E - 2.2, 0), (W + 3.6, -E, 0), (W + 4.6, 0, 0), (W + 3.4, E, 0)]
    for z in (-19, 19):                                     # fermoirs
        o.append(ruban_plat([(x, y, z) for x, y, _ in st], (0, 0, 1), 3.4, "dos", 1.3))
        o.append(place(relief([(-4, -4.4), (4, -4.4), (5.4, 0), (4, 4.4), (-4, 4.4), (-5.4, 0)], 1.2, "laiton", .9, .3, faces=2500), (W - 17, -E - 2.4, z)))
        o.append(boule((W - 17, -E - 4, z), (1.5, 1.1, 1.5), "fer_", 3))
    o.append(ruban_plat([(6, 0, -H_ + 4), (6, -1, -H_ - 6), (3, -3, -H_ - 15), (8, -4, -H_ - 24)], (1, .1, 0), 2.2, "marque" if "marque" in M else "dos", .5))
    k = LC.serti((1, -E - 1.6, 0), 4.6, "acier_c", "laiton", facettes=8)
    o += k
    TR = (((0, 0, 0), (0, 0, -34), 1.0), ((0, 0, 0), (-10, 0, 0), 1), ((0, 0, 0), (0, 11, 0), 1.06), ((1, 0, 3), (0, 0, 0), 1))
    tr(o, *TR)
    vue(52, 30, 6)

    def ap(T):
        LB.eclat(T, pt((W - 17, -E - 4, 19), *TR), .034, (3.0, 2.5, 1.6), .9, .12, 20)
        LD.poussiere(T, 18, (2.2, 1.6, .8), 4)
    COUSU_("u_savoir", o, 11, (.34, .13, .10), (1.0, .76, .36), ang=60, dec=-.80, ap=ap, kc=4.0)


@cle("u_or")
def u_or():
    """Une bourse d'ou fuient des pieces."""
    base()
    cuir_("peau_b", (.200, .085, .036))
    cuir_("piece_c", (.110, .040, .055))
    dore("or_", (.86, .52, .13), .24)
    matiere("chanvre", (.400, .280, .140), .85, relief=.6, ech=.05, ao=4, clair=(.85, .66, .38))
    v = Vol((-36, -32, -32), (36, 32, 48), .6)
    v.add(ell((0, 0, -6), (29, 25, 23)))
    v.add(limb([(0, 0, 4), (0, 0, 20), (0, 0, 27)], [21, 9, 7.2], 14), 7)
    v.add(limb([(0, 0, 27), (0, 0, 33), (0, 0, 41)], [7.4, 9.5, 16], 12), 1.5)
    a = np.arctan2(v.Y, v.X)
    pl = (.6 + 2.0 * np.exp(-((v.Z - 27) / 13) ** 2)) * np.cos(a * 13 + 1.6 * np.sin(v.Z * .12)) * sstep(-20, 14, v.Z)
    D = v.D + pl + bruit_v(v, 10, 1.6, 3)
    D = np.maximum(D, v.Z - 39.5 - 1.6 * np.sin(a * 5 + 1))
    D = np.maximum(D, -(np.sqrt(v.X ** 2 + v.Y ** 2) - 11 - (v.Z - 38) * .5 + 9 * (v.Z < 30)))
    tr_ = np.sqrt(((v.X - 15) / 9.0) ** 2 + ((v.Z + 14 + (v.X - 15) * .35) / 4.6) ** 2)    # la dechirure
    D = smax(D, np.where(v.Y < 0, -((tr_ - 1) * 5 + bruit_v(v, 3, 1.2, 8)), -9).astype(np.float32), .6)
    D = np.where((v.Y < 0) & (v.D > -5), D, D).astype(np.float32)
    o = [v.mesh(D, M["peau_b"], 90000)]
    o.append(boule((2, 2, -7), (26, 21, 20), "piece_c", 4))
    o.append(tours(8.6, 3, 1.5, "chanvre"))
    place(o[-1], (0, 0, 24.5))
    o += corde([(6, -8, 26), (15, -16, 22), (20, -20, 12), (17, -22, 2)], 1.2, "chanvre") + corde([(6, -8, 26), (18, -12, 27), (26, -14, 18), (28, -16, 8)], 1.2, "chanvre")
    g = rg(5)
    P = [((15, -21, -13), (30, 20, 0)), ((20, -23, -17), (60, -20, 0)), ((12, -23, -17), (70, 30, 10)), ((23, -26, -26), (40, 40, 0)), ((14, -29, -29), (20, -30, 0)), ((29, -29, -38), (75, 0, 0)), ((18, -33, -41), (68, 14, 0)), ((6, -34, -45), (80, 0, 20)), ((33, -34, -47), (78, 10, 0)), ((22, -40, -48), (74, -8, 0)), ((-8, -36, -48), (80, 4, 0)), ((44, -30, -48), (80, 10, 0)), ((12, -44, -50), (76, 0, 0)), ((-24, -34, -49), (78, 0, 0))]
    for i, (p, r_) in enumerate(P):
        k = LB.piece_or(6.4, 1.1, i, "or_")
        k = k if isinstance(k, list) else [k]
        o += tr(k, ((0, 0, 0), r_, 1), (p, (0, 0, 0), 1))
    Pt = [(-17, -21.5, 0), (-9, -24, 4), (-8, -24.6, -9), (-18, -21, -11)]      # une piece rapportee
    o.append(place(relief([(-6.5, -6), (6, -6.5), (6.5, 6), (-6, 6.5)], 1.2, "piece_c", 1, .4, faces=3000), (-13, -20.8, -3), (-6, 0, 28)))
    for i in range(12):
        q = i * PI / 6
        x, z = 6.4 * np.clip(1.3 * math.cos(q), -1, 1), 6.4 * np.clip(1.3 * math.sin(q), -1, 1)
        k = tu([(x * .78, -1.6, z * .78), (x * 1.0, -2.0, z * 1.0), (x * 1.2, -.6, z * 1.2)], .5, 5, "chanvre", 6)
        o.append(place(k, (-13, -20.8, -3), (-6, 0, 28)))
    TR = (((-6, 0, 5), (0, 0, 0), 1.0), ((0, 0, 1), (0, -5, 0), .98))
    tr(o, *TR)
    vue(53, 32, 8)
    e = pt((18, -26, -20), *TR)

    def av(T):
        halo(T, pt((15, 0, -30), *TR), .60, (1.1, .62, .14), .5, 1.5)

    def ap(T):
        halo(T, e, .34, (1.6, .95, .25), .35, 1.4)
        for p, r in (((23, -28, -24), .045), ((33, -36, -45), .036), ((-22, -38, -46), .030)):
            LB.eclat(T, pt(p, *TR), r, (3.0, 2.4, 1.2), 1.0, r * 3.4, 20)
    COUSU_("u_or", o, 12, (.17, .10, .30), (1.0, .74, .30), ang=66, dec=-.86, av=av, ap=ap, kc=3.8)


@cle("u_nombre")
def u_nombre():
    """Une main mecanique en plus : elle coud."""
    base()
    metaux_()
    dore("laiton_", (.480, .260, .080), .30, patine=(.050, .080, .055), seuil=.62, rayures=.5)
    ferre("noir", (.050, .052, .064))
    mk("cuir_b", (.090, .036, .020), .6)
    matiere("fil_r", (.560, .020, .030), .62, relief=.4, ech=.05, ao=4, clair=(1.0, .22, .20), sombre=(.05, .002, .006))
    o, b = LC.main_fer("laiton_", "noir", "acier_c", ((16, 24, 20), (10, 18, 14), (6, 12, 10), (20, 34, 26)), (-15, -5, 5, 17), ((-52, 0), (18, 16)), 15.5, 4.3, -1, False, True)
    for x, z, R, n, y, s in ((-4.6, 1, 7.6, 14, -11.5, 1), (6.4, -5.2, 5.2, 10, -11.8, -1)):      # rouages sur le dos
        o += tr([LB.roue(R, n, 1.3, "acier_c" if s > 0 else "laiton_", .24, 4), place(boule((0, 0, 0), (1.5, 1.1, 1.5), "noir", 3), (0, -1.6, 0))], ((x, y, z), (0, 0, 0), 1))
    for x in (-6, 0, 6):                                    # tringles de l'avant-bras
        o.append(tu([(x, -9.5, -12), (x * 1.15, -11.5, -24), (x * 1.5, -15.5, -46)], [1.0, 1.1, 1.1], 10, "acier_c", 14))
    q = np.asarray(b[3])                                    # l'index tient l'aiguille enfilee
    ai = [tu([(0, 0, -17), (0, 0, 9), (0, 0, 21)], [1.1, .95, .1], 10, "acier_c", 14), rond(1.7, .5, "acier_c", (0, 0, -18.8), n=24, seg=8)]
    TA = (((0, 0, 0), (0, 118, 0), 1.0), (tuple(q + (2, -4, 1)), (0, 0, 0), 1))
    tr(ai, *TA)
    ch = place_pts(np.array([(0., 0, -18.8)]), *TA)[0]
    fl = [tu([tuple(ch), tuple(ch + (-6, -2, 10)), tuple(ch + (-22, -2, 12)), (-14, -10, 48), (-34, -12, 38), (-40, -14, 14), (-32, -16, -8), (-48, -16, -30), (-70, -16, -34)], .85, 7, "fil_r", 140)]
    TR = (((0, 0, 0), (0, 0, 14), 1.0), ((1, 0, 3), (0, 6, 0), .90))
    tr(o + ai + fl, *TR)
    vue(54, 32)

    def ap(T):
        LB.eclat(T, pt(tuple(place_pts(np.array([(0., 0, 20)]), *TA)[0]), *TR), .040, (2.8, 2.8, 3.0), 1.0, .15, 20)
        LB.eclat(T, pt((-4.6, -14, 5), *TR), .034, (3.0, 2.5, 1.6), .9, .12, 20)
    COUSU_("u_nombre", o + ai + fl, 13, (.09, .28, .24), (1.0, .34, .26), ang=72, dec=.82, ap=ap, kc=3.8)


@cle("u_vies")
def u_vies():
    """Un fil noue autour d'un poignet."""
    base()
    mk("peau_p", (.360, .205, .145), .50, lo=.40, hi=1.6, edge=.7, scale=.08, ao=8, bump=.35, bump_scale=.9, cavity=.95, cav_col=(.09, .025, .025))
    lumi("fil_l", (1.0, .16, .10), 3.0)
    matiere("fil_r", (.560, .020, .030), .62, relief=.4, ech=.05, ao=4, clair=(1.0, .22, .20), sombre=(.05, .002, .006))
    v = vmain((-34, -30, -74), (36, 20, 52), .55)
    main_(v, flex=((30, 34, 22), (24, 30, 20), (18, 24, 16), (12, 16, 12)), ecart=(-12, -4, 3, 11), pouce=((8, -3, -6), (17, -7, 0), (23, -12, 7), (25, -16, 16)), avant=((0, 0, -8), (0, .6, -24), (0, 2, -50), (0, 3, -80)), ra=(8.4, 7.2, 9.6, 12.5))
    D = v.D
    for x in (-2.4, 1.6):                                   # tendons et veines du poignet
        D = D - .8 * np.exp(-((v.X - x) / .9) ** 2) * sstep(-10, -16, v.Z) * sstep(-46, -30, v.Z) * (v.Y < 0)
    o = [v.mesh((D + grain_(v, 6, .35, 2)).astype(np.float32), M["peau_p"], 100000)]
    f = []
    g = rg(3)
    for i in range(5):                                      # cinq tours, un noeud, deux boucles
        a = np.linspace(0, 2 * PI, 60)
        z = -21.5 - i * 2.1
        ry = float(np.interp(z, [-50, -24, -8], [9.6, 7.2, 8.4]))
        w = 1.3 * np.sin(a * 1 + i * 1.7)
        f.append(tu(np.stack([np.cos(a) * (ry + 1.0), np.sin(a) * (ry * .82 + 1.0) + .5, z + w], 1), 1.0, 7, "fil_l" if i % 2 else "fil_r", 90))
    c = np.array((0, -8.6, -25.5))
    f.append(boule(c, (2.6, 2.0, 2.4), "fil_r", 3))
    f.append(tu([c, c + (-6, -3, 6), c + (-15, -4, 7), c + (-16, -4, 0), c + (-7, -3, -1), c], 1.0, 7, "fil_r", 60))
    f.append(tu([c, c + (6, -3, 6), c + (15, -4, 6), c + (15, -4, -1), c + (7, -3, -1), c], 1.0, 7, "fil_r", 60))
    f.append(tu([c, c + (-3, -4, -8), c + (-10, -5, -14), c + (-8, -5, -24), c + (-18, -5, -32), c + (-16, -5, -46)], [1.0, 1.0, .9, .8, .7, .6], 7, "fil_l", 80))
    f.append(tu([c, c + (4, -4, -9), c + (12, -5, -13), c + (13, -5, -24), c + (24, -5, -28), c + (30, -5, -42)], [1.0, 1.0, .9, .8, .7, .6], 7, "fil_l", 80))
    TR = (((0, 0, 14), (0, 0, -10), 1.0), ((0, 0, 0), (0, 58, 0), 1.06), ((-2, 0, 2), (0, 0, 0), 1))
    tr(o + f, *TR)
    vue(52, 30)
    e = pt(tuple(c), *TR)
    point(tuple(place_pts(np.array([c + (0, -14, 0)]), *TR)[0]), (1, .20, .12), 14, 4)

    def av(T):
        halo(T, e, .55, (1.2, .12, .08), .6, 1.5)

    def ap(T):
        halo(T, e, .30, (1.6, .28, .16), .35, 1.4)
        LB.eclat(T, e, .040, (3.0, 2.0, 1.6), 1.0, .17, 20)
        etincelles(T, 22, e, .7, (1, .3, .18), 5, None, .5, .005, .035, 2.2, .3)
    COUSU_("u_vies", o + f, 14, (.10, .24, .36), (1.0, .26, .20), ang=-32, dec=.72, av=av, ap=ap, kc=3.0)


@cle("u_relances")
def u_relances():
    """Un de dont toutes les faces brillent."""
    base()
    matiere("ivoire", (.640, .500, .310), .30, lo=.45, hi=1.4, clair=(1.0, .92, .74), sombre=(.14, .070, .035), patine=(.42, .24, .10), seuil=.60, creux=.9, ao=8, relief=.3, vernis=.4)
    lumi("point_or", (1.0, .66, .16), 5.5)
    dore("or_")
    a = 21.0
    v = Vol((-a - 3,) * 3, (a + 3,) * 3, .5)
    v.add(box((0, 0, 0), (a, a, a), 4.6))
    D = v.D + bruit_v(v, 5, .45, 3) + bruit_v(v, 16, .8, 5)
    for c, r in (((a, -a, a), 5.0), ((-a, -a, -4), 3.4), ((6, -a, a), 2.8)):      # coins mordus
        D = smax(D, -(np.sqrt((v.X - c[0]) ** 2 + (v.Y - c[1]) ** 2 + (v.Z - c[2]) ** 2) - r + bruit_v(v, 2.6, 1.2, 9)).astype(np.float32), .3)
    G = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
    o, Q = [], []
    for ax, s, n in ((1, -1, 5), (0, 1, 3), (2, 1, 6)):
        for p, q in G[n]:
            c = np.zeros(3)
            u, w = [i for i in range(3) if i != ax]
            c[ax], c[u], c[w] = s * a, p * 10.0, q * 10.0
            D = smax(D, -(np.sqrt((v.X - c[0]) ** 2 + (v.Y - c[1]) ** 2 + (v.Z - c[2]) ** 2) - 4.3).astype(np.float32), .4)
            r = np.array((3.5, 3.5, 3.5))
            r[ax] = 1.5
            o.append(boule(c - np.eye(3)[ax] * s * 1.6, tuple(r), "point_or", 3))
            k = lathe([(4.0, -.5), (4.9, -.2), (4.9, .5), (4.0, .8)], 26, M["or_"], cap=False)
            o.append(vers(k, tuple(c), tuple(np.eye(3)[ax] * s)))
            Q.append(c)
    o.append(v.mesh(D.astype(np.float32), M["ivoire"], 60000))
    TR = (((0, 0, 0), (0, 0, -36), 1.18), ((0, 0, 0), (30, 0, 0), 1), ((0, 0, 0), (0, 14, 0), 1), ((0, 0, 0), (0, 0, 0), 1))
    tr(o, *TR)
    vue(53, 34)
    P = [pt(tuple(c), *TR) for c in Q]
    orr = (2.0, 1.15, .28)

    def av(T):
        rayons(T, (0, 0), orr, .9, 5, 6, 1.4)
        halo(T, (0, 0), .85, (1.1, .60, .14), .6, 1.6)

    def ap(T):
        for i, p in enumerate(P):
            halo(T, p, .13, orr, .6, 1.4)
        for i in (4, 6, 9):
            LB.eclat(T, P[i], .036, (3.0, 2.5, 1.5), 1.0, .15, 20)
        for i in range(9):                                  # un trait de lumiere sort de chaque face
            p = P[i * 3 % len(P)]
            u = p / (np.linalg.norm(p) + 1e-3)
            I, t, _ = trait([p, p + u * .55], [.012, .001], 8)
            T.ajoute(np.clip(I, 0, 1) * (1 - t) * .5, orr)
        etincelles(T, 30, (0, 0), 1.3, OR_J, 5, None, .5, .0055, .05, 2.2, .5)
    COUSU_("u_relances", o, 15, (.36, .10, .08), (1.0, .76, .36), ang=40, dec=-.95, av=av, ap=ap, kc=3.4, foyer=(0, 0))


# ================================================================== Pactes : rouge et noir
@cle("k_enclume")
def k_enclume():
    """Une enclume enchainee a une cheville."""
    base()
    ferre("fonte_", (.085, .082, .092))
    ferre("fer_", (.170, .155, .160))
    cuir_("botte_", (.110, .040, .026))
    v = Vol((-46, -18, -2), (42, 18, 38), .6)                # l'enclume : table, corne, taille etranglee, pied
    v.add(box((4, 0, 28), (21, 9.6, 6.6), 1.2))
    v.add(limb([(-14, 0, 28), (-26, 0, 29), (-42, 0, 31.5)], [7.0, 5.6, .9], 20, ((0, 1, 0), 1.25)), 2)
    v.add(box((3, 0, 14), (10.5, 6.6, 12), 2), 5)
    v.add(box((3, 0, 3.4), (21, 12.5, 4.4), 2), 5)
    D = v.D
    D = np.maximum(D, -(np.maximum(np.abs(v.X - 18), np.abs(v.Y)) - 2.2 + 9 * (v.Z < 26)))
    D = D + bruit_v(v, 6, .8, 3) + .5 * np.clip(bruit_v(v, 3, 2, 8) - .9, 0, 1)
    e = [v.mesh(D.astype(np.float32), M["fonte_"], 60000)]
    e.append(place(rond(5.4, 1.7, "fer_", (0, 0, 0), n=40, seg=10), (4, 0, 38), (0, 0, 60)))
    TE = (((0, 0, 0), (0, 0, 157), 1.12), ((6, -4, -53), (0, 7, 0), 1))
    tr(e, *TE)
    v, g = OB.chausse(58, [13.0, 11.6, 9.0, 8.4], [(0, -7, 7.8), (0, -19, 6.4), (0, -31, 4.6)], [8.2, 8.4, 7.8, 3.4], -42, 1.05, .55, 0.0, 18.0)
    D = g.D - 1.0 + 1.1 * np.sin(v.Z * .75 + 1.2 * np.sin(v.X * .4)) * np.exp(-((v.Z - 22) / 9) ** 2) + bruit_v(v, 6, .9, 3)
    b = [v.mesh(np.maximum(D, np.maximum(1 - v.Z, v.Z - 57)).astype(np.float32), M["botte_"], 60000)]
    b += OB.semelle(v, (g.D - .6).astype(np.float32), "fonte_", 2.6, 5.4, 2.0)
    b += [place(bague_plate(11.6, 2.1, 3.6, "fer_"), (0, 2.2, 27)), place(bague_plate(11.9, 1.2, 1.2, "fonte_"), (0, 2.2, 30.6)), place(bague_plate(11.9, 1.2, 1.2, "fonte_"), (0, 2.2, 23.4))]
    b.append(place(rond(4.6, 1.6, "fer_", (0, 0, 0), n=36, seg=10), (11, 10, 26), (0, 0, 130)))
    b += [place(boule((0, 0, 0), (1.7, 1.7, 1.7), "fonte_", 3), (math.cos(q) * 13.4, 2.2 + math.sin(q) * 13.4, 27)) for q in (-2.4, -1.6, -.2, .5)]
    TB = (((0, 0, -27), (0, 0, -78), 1.0), ((-13, 2, 31), (0, -17, 0), 1.12))
    tr(b, *TB)                                               # la jambe coule, tiree par le poids
    p, q = place_pts(np.array([(13., 13, 25)]), *TB)[0], place_pts(np.array([(4., 0, 42)]), *TE)[0]
    c = chaine([p, p + (9, -4, -4), (17, -8, 14), (17, -8, 0), q + (2, -3, 6), q], 4.4, 1.75, "fer_", 3)
    vue(53, 32, 6)

    def av(T):
        halo(T, (.10, .15), .70, (1.1, .05, .04), .55, 1.6)
        for i, (x, l, w) in enumerate(((-.75, 1.5, .05), (-.25, 1.2, .03), (.45, 1.7, .06), (.80, 1.3, .035), (.12, 1.0, .02))):
            I, t, _ = trait([(x, -1.0 + .2 * i), (x + .03, -.2), (x, -1.0 + l)], [.001, w, .001], 10)
            T.ajoute(np.clip(I, 0, 1) ** 1.4 * .30, (1.5, .14, .10))

    def ap(T):
        for i in range(16):                                  # des bulles remontent
            g_ = rg(i)
            u, r = np.array((g_.uniform(-.9, .9), g_.uniform(-.5, .95))), g_.uniform(.008, .028)
            d = np.hypot(X - u[0], Y - u[1]) / r
            T.ajoute(np.exp(-((d - 1) / .22) ** 2) * .5 + np.exp(-(np.hypot(X - u[0] + r * .35, Y - u[1] - r * .4) / (r * .28)) ** 2), (1.8, .42, .34))
        LB.eclat(T, pt((-10, -8, 34.6), *TE), .032, (3.0, 2.2, 2.0), .9, .12, 20)
    PACTE_("k_enclume", e + b + c, 32, foyer=(.05, .15), av=av, ap=ap, cle=(1, .95, .92), kc=3.6, g=(1, .30, .22), kg=6, d=(1, .50, .42), kd=9, expo=1.35)


@cle("k_nuee")
def k_nuee():
    """Une foule d'yeux rouges, une etoile."""
    base()
    mk("masse", (.0045, .0035, .0055), .75, lo=.4, hi=3.0, edge=1.4, ao=8)
    lumi("oeil_r", (1.0, .035, .015), 9)
    g = rg(14)
    vue(52, 34, 6)
    o, E = [], []
    for r, (n, y, z, s) in enumerate(((5, -34, -45, 1.30), (7, -10, -27, 1.05), (9, 20, -13, .86), (11, 52, -2, .74), (13, 90, 8, .66))):
        for i in range(n):
            x = (i - (n - 1) / 2) * (116 + r * 14) / n + g.normal() * 2.0
            zz = z + g.uniform(-4, 5) + 5 * math.cos(x / 34 + r)
            v = Vol((-17, -14, -34), (17, 14, 22), 1.0)      # une ombre voutee, sans deux pareilles
            v.add(ell((0, -2, 4), (9 + g.normal(), 9, 10 + g.normal())))
            v.add(limb([(-13, 2, -13), (0, 2, -6), (13, 2, -13)], [7, 9, 7], 12), 4)
            v.add(limb([(0, 2, -8), (0, 3, -34)], [11, 14], 4), 5)
            t = int(g.integers(4))
            for q in (1, -1):
                if t == 0:
                    v.add(limb([(q * 6, 0, 11), (q * 10, 1, 18), (q * 8, 0, 22)], [2.6, 1.8, .3], 10), 1.0)
                elif t == 1:
                    v.add(limb([(q * 7, 0, 9), (q * 15, 2, 14)], [3.0, .4], 6), 1.0)
            if t == 2:
                v.add(limb([(0, 1, 12), (g.normal() * 2, 3, 21)], [5, .4], 6), 2.0)
            k = v.mesh((v.D + bruit_v(v, 4, 1.3, r * 20 + i)).astype(np.float32), M["masse"], 5000)
            a, b = g.uniform(-9, 9), g.uniform(-14, 14)
            T_ = (((0, 0, 0), (0, a, b), s), ((x, y, zz), (0, 0, 0), 1))
            tr([k], *T_)
            o.append(k)
            e = g.uniform(3.0, 3.8)
            inc = g.uniform(.4, 1.6)
            m = [boule((q * e, -10.4, 4.4 + g.normal() * .2), (1.9, 1.1, g.uniform(.8, 1.35)), "oeil_r", 2) for q in (1, -1)]
            for w, q in zip(m, (1, -1)):
                P = getV(w)
                P[:, 2] += (P[:, 0] - q * e) * q * .18 * inc
                setV(w, P)
            tr(m, *T_)
            o += m
            E += [(pt((q * e, -11, 4.4), *T_), s, y) for q in (1, -1)]
    st = np.array((.0, .58))

    def av(T):
        T.C *= .55
        halo(T, st, .75, (1.0, .10, .06), .55, 1.5)
        fumee(T, sstep(.75, -.1, Y + .2 * bruit(X * 2, Y * 2, 3, 5)) * .55, (.012, .003, .004), (.34, .03, .03), 5, 1.8, (0, 1), .7, .8)

    def ap(T):
        for p, s, y in E:
            halo(T, p, .075 * s, (2.0, .10, .04), .85, 1.4)
            T.ajoute(np.exp(-(np.hypot((X - p[0]) / 1.5, Y - p[1]) / (.013 * s)) ** 2) * 1.4, (3.0, 1.0, .55))
        halo(T, st, .42, (2.0, 1.0, .75), .75, 1.4)
        LB.eclat(T, st, .125, (3.0, 2.6, 2.2), 1.5, .62, 45)
        LB.eclat(T, st, .085, (3.0, 2.4, 2.0), 1.2, .30, 0)
    PACTE_("k_nuee", o, 33, foyer=tuple(st), av=av, ap=ap, kc=1.6, kg=5, kd=5, expo=1.3)


@cle("k_vite")
def k_vite():
    """Une montre dont le verre eclate."""
    base()
    dore("or_", (.420, .240, .090), .28)
    ferre("fer_", (.060, .055, .062))
    verre("eclat_v", (1.0, .90, .88), 1.4)
    nacre("cadran", 1.0, .35)
    mk("aig", (.030, .005, .006), .3, lo=.5, hi=3)
    R = 27
    o = [lathe([(.01, -6), (R - 2, -6), (R + 2.4, -4), (R + 4, 0), (R + 3.4, 3.4), (R + 1.4, 4.8), (R - .6, 4.2), (R - 1.2, 1.4), (.01, 1.2)], 110, M["or_"])]
    n, m = 160, 60
    a, r = np.meshgrid(np.linspace(0, 2 * PI, n), np.linspace(0, 1, m), indexing="ij")
    q = r * (R - 1)
    x, y = np.sin(a) * q, np.cos(a) * q
    n1 = bruit(x / 9, y / 9, 5, 4)
    c = np.array((.17, .115, .080)) * (1 + .25 * n1)[..., None] * (1 - .45 * r ** 6)[..., None]
    mi = np.abs((a * 60 / (2 * PI) + .5) % 1 - .5) * 2 * PI / 60 * q
    hr = np.abs((a * 12 / (2 * PI) + .5) % 1 - .5) * 2 * PI / 12 * q
    ink = np.maximum((mi < .20) & (q > R * .90) & (q < R * .945), (hr < .95 - .05 * q * 0) & (q > R * .70) & (q < R * .87))
    ink = np.maximum(ink, (np.abs(q - R * .90) < .22) | (np.abs(q - R * .66) < .16))
    ink = np.maximum(ink, np.exp(-(np.abs(bruit(x / 12, y / 12, 3, 9)) / .016) ** 2) > .4)     # email craquele
    c = np.where(ink[..., None] > 0, np.array((.030, .012, .012)), c)
    c = np.where((np.hypot(x, y + R * .36) < R * .20)[..., None] & (np.hypot(x, y + R * .36) > R * .17)[..., None], np.array((.35, .02, .02)), c)
    d = mesh("cadran", np.stack([x, y, 1.6 + 0 * x], -1).reshape(-1, 3), [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)], M["cadran"])
    d.data.flip_normals()
    set_col(d, "peint", np.concatenate([np.clip(c, 0, 1), 0 * x[..., None] + .02], -1).reshape(-1, 4).astype(np.float32))
    o.append(d)
    for ang, l, w in ((52, 15.5, 1.5), (-58, 21.5, 1.15)):      # aiguilles
        k = relief([(-w * .5, -4), (w * .5, -4), (w * .7, l * .5), (w * 1.6, l * .68), (0, l), (-w * 1.6, l * .68), (-w * .7, l * .5)], .5, "aig", 1, .25, faces=2000)
        P = getV(k)
        k_ = np.stack([P[:, 0], P[:, 2], P[:, 1] + 2.8 + (l > 20) * .8], 1)
        q_ = math.radians(ang)
        setV(k, np.stack([k_[:, 0] * math.cos(q_) + k_[:, 1] * math.sin(q_), -k_[:, 0] * math.sin(q_) + k_[:, 1] * math.cos(q_), k_[:, 2]], 1))
        o.append(k)
    o.append(boule((0, 0, 4.2), (2.0, 2.0, 1.4), "or_", 3))
    o += [vers(lathe([(2.6, 0), (2.6, 2), (4.2, 3), (4.4, 8), (3.4, 9.6), (.01, 10)], 24, M["or_"]), (0, R + 2.5, 0), (0, 1, 0)), place(rond(6.2, 1.3, "or_", (0, 0, 0), (90, 0, 0), n=50, seg=10), (0, R + 16, 0))]
    o += chaine([(0, R + 22, 0), (5, R + 32, -3), (20, R + 38, -6), (40, R + 34, -9), (60, R + 40, -10)], 2.6, 1.0, "or_", 4)
    g = rg(9)
    ec = []
    for i in range(30):                                     # le verre part en eclats
        b, ry = g.uniform(0, 2 * PI), R * (.25 + 1.15 * g.random() ** .8)
        w = g.uniform(3.0, 9.5) * (1.1 if i < 12 else .7)
        P = []
        s0 = g.uniform(0, 2 * PI)
        for j in range(int(g.integers(3, 5))):
            z_ = s0 + j * 2 * PI / 3.6 + g.normal() * .25
            P.append((math.cos(z_) * w * g.uniform(.5, 1), math.sin(z_) * w * g.uniform(.5, 1)))
        k = mesh("ec", [(x_, y_, h) for h in (0, .7) for x_, y_ in P], [tuple(range(len(P)))[::-1], tuple(range(len(P), 2 * len(P)))] + [(j, (j + 1) % len(P), len(P) + (j + 1) % len(P), len(P) + j) for j in range(len(P))], M["eclat_v"])
        h = 6 + 34 * g.random() ** 1.1
        ec.append(place(k, (math.cos(b) * ry * (1 + h / 60), math.sin(b) * ry * (1 + h / 60), h), (g.uniform(-60, 60), g.uniform(-60, 60), g.uniform(0, 360))))
    TR = (((0, -3, 0), (0, 0, 0), 1.0), ((0, 0, 0), (68, 0, 0), 1.0), ((0, 0, 0), (0, 14, -22), 1.04))
    tr(o + ec, *TR)
    vue(52, 30)
    e = pt((6, 4, 8), *TR)
    C2 = [proj(np.array([getV(k).mean(0)]))[0] for k in ec]

    def av(T):
        rayons(T, e, (2.0, .12, .08), .9, 5, 6, 1.4)

    def ap(T):
        for i, a_ in enumerate((20, 75, 120, 170, 215, 262, 310)):      # felures etoilees
            a_ = math.radians(a_)
            d = distance(ligne_brisee(e, e + np.array((math.cos(a_), math.sin(a_) * .9)) * .46, 60 + i, .12, 4))
            T.ajoute(np.exp(-(d / .006) ** 2) * .8 + np.exp(-d / .02) * .15, (2.6, 1.2, 1.0))
        for i, p in enumerate(C2):
            u = (p - e) / (np.linalg.norm(p - e) + 1e-3)
            I, t, _ = trait([e + (p - e) * .5, p], [.001, .007], 6)
            T.ajoute(np.clip(I, 0, 1) * t * .5, (2.2, .5, .4))
            if i % 6 == 0:
                LB.eclat(T, p, .030, (3.0, 2.2, 2.0), .9, .10, 20 * i)
        LB.eclat(T, e, .040, (3.0, 2.2, 1.9), 1.0, .18, 20)
        halo(T, e, .26, (1.8, .20, .12), .22, 1.4)
    PACTE_("k_vite", o + ec, 34, foyer=(0, 0), av=av, ap=ap, vrai=True, genre="rayons", kc=2.0, kg=6, kd=6, expo=1.05)


@cle("k_geant")
def k_geant():
    """Une main de geant descend sur une ville."""
    base()
    mk("geant", (.055, .026, .026), .60, lo=.35, hi=2.4, edge=1.1, scale=.05, ao=12, bump=.7, bump_scale=.5, cavity=.97, cav_col=(.010, .002, .002))
    mk("mur_v", (.060, .034, .032), .8, lo=.4, hi=2.0)
    mk("toit", (.016, .010, .014), .7, lo=.4, hi=3.0)
    roche("roc", (.016, .010, .012))
    lumi("fen", (1.0, .34, .08), 7)
    v = vmain((-34, -34, -80), (38, 20, 52), .55)
    main_(v, flex=((14, 24, 20), (10, 20, 18), (8, 20, 18), (12, 24, 20)), ecart=(-24, -9, 6, 21), pouce=((9, -3, -6), (21, -7, 0), (29, -13, 8), (32, -20, 17)), avant=((0, 0, -8), (0, 1, -30), (-2, 4, -84)), ra=(8.8, 9.4, 14), g=1.06, k=1.4, plis=.9)
    D = v.D + grain_(v, 6, .8, 2, 4) + .5 * np.abs(bruit_v(v, 3.5, 1.2, 5))
    m = [v.mesh(D.astype(np.float32), M["geant"], 110000)]
    TM = (((0, 0, 0), (0, 0, 180), 1.0), ((0, 0, 0), (0, 180, 0), 1.28), ((0, 0, 0), (28, 0, 0), 1), ((0, 8, 20), (0, -8, 0), 1))
    tr(m, *TM)
    g = rg(21)
    t, L = [], []
    for i in range(120):                                    # la ville, minuscule
        x, y = g.uniform(-60, 60), g.uniform(-34, 70)
        z = -46 + 5 * math.exp(-((x / 34) ** 2 + ((y - 10) / 40) ** 2)) + y * .08
        if any(abs(x - a) < (w + 3.4) and abs(y - b) < 6 for a, b, w in L):
            continue
        w, d, h = g.uniform(2.2, 3.8), g.uniform(2.4, 3.8), g.uniform(3.5, 8.0)
        L.append((x, y, w))
        q = g.uniform(-14, 14)
        k = [block(w * 2, d * 2, h * 2, i, M["mur_v"], 1, .2)]
        r = h * .55 + w * .9
        k.append(mesh("t", [(-w * 1.15, -d * 1.15, h), (w * 1.15, -d * 1.15, h), (w * 1.15, d * 1.15, h), (-w * 1.15, d * 1.15, h), (0, -d * 1.15, h + r), (0, d * 1.15, h + r)], [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5), (0, 3, 2, 1)], M["toit"]))
        for j in range(int(g.integers(1, 4))):
            wx, wz = g.uniform(-w * .6, w * .6), g.uniform(-h * .2, h * .7)
            k.append(mesh("f", [(wx - .45, -d - .12, wz - .7), (wx + .45, -d - .12, wz - .7), (wx + .45, -d - .12, wz + .7), (wx - .45, -d - .12, wz + .7)], [(0, 1, 2, 3)], M["fen"]))
        t += tr(k, ((0, 0, 0), (0, 0, q), 1), ((x, y, z + h * .5), (0, 0, 0), 1))
    for x, y, h in ((-6, 14, 21), (-34, 24, 14), (30, 30, 15)):      # tours et clocher
        t += tr([lathe([(3.4, 0), (3.0, 1), (2.8, h), (3.6, h + .6), (3.6, h + 2), (.01, h + 11)], 8, M["mur_v"], smooth=False), lathe([(3.9, h + 1.8), (.01, h + 12)], 8, M["toit"], smooth=False), mesh("f", [(-.6, -3.1, h - 4), (.6, -3.1, h - 4), (.6, -3.1, h - 1), (-.6, -3.1, h - 1)], [(0, 1, 2, 3)], M["fen"])], ((x, y, -43), (0, 0, 0), 1))
    n = 60
    s = np.linspace(-1, 1, n)
    U, V_ = np.meshgrid(s * 100, s * 70 + 28)
    Z = -47 + 5 * np.exp(-((U / 34) ** 2 + ((V_ - 10) / 40) ** 2)) + V_ * .08 + 1.2 * bruit(U / 9, V_ / 9, 3, 4)
    t.append(mesh("sol", np.stack([U, V_, Z], -1).reshape(-1, 3), [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)], M["roc"]))
    vue(53, 38, 15)
    point((0, -18, -32), (1, .22, .06), 60, 12)
    c = proj(np.array([(0, 0, -34)]))[0]

    def av(T):
        halo(T, (0, -.15), .95, (1.5, .11, .06), .9, 1.7)
        fumee(T, sstep(.25, 1.0, Y + .25 * bruit(X * 2, Y * 2, 3, 5)) * .9, (.010, .003, .004), (.36, .035, .035), 5, 1.7, (0, -1), .8, .8)

    def ap(T):
        fumee(T, np.exp(-((Y - c[1] + .28 + .1 * bruit(X * 2, Y * 2, 3, 9)) / .10) ** 2) * .30, (.02, .004, .004), (.55, .10, .07), 7, 2.4, (0, 1), .8, .6)
        etincelles(T, 30, c, 1.2, (1, .30, .10), 6, 90, .9, .0045, .03, 2.2, .3)
    PACTE_("k_geant", m + t, 35, foyer=(0, -.15), av=av, ap=ap, kc=2.6, cle=(1, .70, .62), kg=12, kd=12, expo=1.5)


@cle("k_or")
def k_or():
    """Une main doree qui ne se referme plus."""
    base()
    dore("or_", (.800, .440, .095), .24, hi=1.6)
    mk("peau_k", (.180, .085, .065), .52, lo=.40, hi=1.7, edge=.7, scale=.08, ao=8, bump=.4, bump_scale=.9, cavity=.95, cav_col=(.05, .010, .012))
    v = vmain((-40, -44, -70), (42, 20, 56), .6)
    J = main_(v, flex=((36, 44, 30), (22, 48, 34), (14, 46, 36), (30, 40, 28)), ecart=(-30, -11, 8, 27), pouce=((9, -3, -7), (22, -8, -3), (31, -15, 4), (33, -26, 8)), avant=((0, 0, -8), (0, 1, -30), (0, 3, -74)), ra=(9.0, 9.0, 12.5), g=1.12, l=1.22, k=1.5, plis=.9)
    D = v.D + grain_(v, 5, .5, 2)
    j = -20 + 5.5 * np.sin(np.arctan2(v.X, -v.Y) * 3 + 1) + 5 * bruit_v(v, 7, 1.0, 5)          # l'or gagne vers le coude
    o = [v.mesh(np.maximum(D, j - v.Z).astype(np.float32), M["or_"], 100000), v.mesh(np.maximum(D + .7, v.Z - j).astype(np.float32), M["peau_k"], 40000)]
    for q in J[:4]:                                         # ongles
        d = q[3] - q[2]
        d = d / np.linalg.norm(d)
        o.append(epine(q[3] - d * 1.5, d + np.array((0, .15, 0)), 6.5, 2.0, "or_", (0, -.15, 0)))
    g = rg(5)
    pi = []
    for i, (p, r_) in enumerate((((0, -14, 9), (30, 0, 0)), ((-9, -15, 4), (50, -20, 0)), ((8, -17, 6), (20, 24, 0)), ((3, -20, 0), (64, 10, 0)), ((-22, -26, -4), (30, 50, 0)), ((22, -24, -14), (60, -34, 0)), ((-13, -28, -20), (10, 70, 0)), ((12, -26, -30), (80, 24, 0)), ((-27, -20, -34), (40, -60, 0)), ((29, -20, -40), (24, 40, 0)), ((-3, -30, -46), (70, 14, 0)))):
        k = LB.piece_or(7.4, 1.2, i, "or_")
        pi += tr(k if isinstance(k, list) else [k], ((0, 0, 0), r_, 1), (p, (0, 0, 0), 1))
    TR = (((0, 0, -6), (0, 0, 10), 1.0), ((0, 0, 0), (-6, 7, 0), .98))
    tr(o + pi, *TR)
    vue(54, 32)
    c = pt((0, -16, 6), *TR)
    Q = [pt(tuple(q[3]), *TR) for q in J]

    def av(T):
        halo(T, c, .70, (1.4, .22, .05), .7, 1.6)

    def ap(T):
        for i, q in enumerate(Q[:4]):
            LB.eclat(T, q, .034, (3.0, 2.3, 1.2), .9, .13, 20 * i)
        halo(T, c, .40, (1.5, .75, .2), .22, 1.4)
        etincelles(T, 26, c, 1.1, OR_J, 5, -90, .6, .0055, .05, 2.2, .2)
    PACTE_("k_or", o + pi, 36, foyer=tuple(c), av=av, ap=ap, genre="rayons", kc=3.6, kg=8, kd=9)


@cle("k_seul")
def k_seul():
    """Une seule chaise dans une grande salle."""
    base()
    mk("bois_n", (.020, .008, .007), .42, lo=.35, hi=2.6, edge=1.7, streak=(1, 1, .12), bump=.6, scale=.08, cavity=.95, ao=6)
    mk("velours_r", (.260, .010, .012), .8, lo=.4, hi=2.2)
    mk("dalle", (.045, .034, .040), .22, lo=.45, hi=1.8, scale=.05, bump=.35, cavity=.8, ao=6)
    mk("pierre_n", (.040, .028, .032), .75, lo=.4, hi=2.2, scale=.04, bump=.6, ao=10)
    dore("or_", (.420, .240, .090), .3)
    c = []                                                   # la chaise : pieds tournes, dossier haut
    for x in (-9.5, 9.5):
        c.append(lathe([(.01, 0), (1.5, 0), (1.2, 3), (1.9, 5), (1.3, 7), (1.7, 15), (2.1, 19), (2.0, 22)], 14, M["bois_n"]))
        place(c[-1], (x, -9.5, 0))
        c.append(tu([(x, 10.5, 0), (x, 9.5, 21), (x * .98, 11.5, 40), (x * .95, 14.5, 58)], [1.6, 1.9, 1.7, 1.5], 10, "bois_n", 30))
        c.append(place(lathe([(.01, 0), (2.4, .6), (1.6, 2.4), (2.2, 4.2), (.01, 7)], 14, M["or_"]), (x * .95, 14.6, 58)))
        c.append(tu([(x, -9.5, 9), (x, 10, 9)], 1.1, 8, "bois_n", 6))
    c += [tu([(-9.5, -9.5, 12), (9.5, -9.5, 12)], 1.1, 8, "bois_n", 6), place(block(23, 23, 3.0, 3, M["bois_n"], 12, .4), (0, 0, 20.5))]
    v = Vol((-12, -12, 20), (12, 12, 30), .5)
    v.add(box((0, 0, 23.5), (10.4, 10.4, 2.4), 2.0))
    c.append(v.mesh((v.D + bruit_v(v, 5, .5, 3)).astype(np.float32), M["velours_r"], 12000))
    c.append(place(relief([(-9, 0), (9, 0), (9, 18), (6, 22), (0, 25), (-6, 22), (-9, 18)], 1.0, "bois_n", 1.0, .4, faces=6000), (0, 12.2, 33), (-10, 0, 0)))
    c.append(place(relief([(-6.4, 3), (6.4, 3), (6.4, 16), (0, 20), (-6.4, 16)], 1.7, "velours_r", 1.2, .4, faces=5000), (0, 12.0, 33), (-10, 0, 0)))
    TC = (((0, 0, 0), (0, 0, 28), 1.30), ((-2, -10, -46), (0, 0, 0), 1))
    tr(c, *TC)
    o = list(c)
    for i in range(-7, 8):                                  # dalles
        for j in range(12):
            q = block(23.4, 23.4, 3, (i + 7) * 20 + j, M["dalle"], 3, .25)
            o.append(place(q, (i * 24 + 12 * (j % 2), -44 + j * 24, -48 + .25 * math.sin(i * 5 + j * 3))))
    for s in (1, -1):                                       # deux files de colonnes
        for j in range(5):
            y = 6 + j * 46
            f = lathe([(.01, 0), (13, 0), (13, 5), (10.4, 7), (11, 9.5), (8.8, 12), (8.4, 100), (8.2, 160)], 28, M["pierre_n"])
            P = getV(f)
            a = np.arctan2(P[:, 1], P[:, 0])
            k = np.where(P[:, 2] > 12.5, 1 - .07 * np.abs(np.cos(a * 7)), 1)
            setV(f, P * np.stack([k, k, np.ones(len(k))], 1))
            o.append(place(f, (s * 58, y, -47)))
    mu = Vol((-90, -4, -50), (90, 6, 150), 1.6)              # mur du fond et sa haute fenetre
    mu.add(box((0, 2, 50), (92, 3, 104), .5))
    fe = np.maximum(np.abs(mu.X) - 20, np.maximum(-12 - mu.Z, np.where(mu.Z > 62, np.hypot(mu.X, (mu.Z - 62) * .72) - 20, -9)))
    fe = np.maximum(fe, np.maximum(1.5 - np.abs(mu.X), 1.5 - np.abs((mu.Z + 12) % 25 - 12.5)))
    o.append(place(mu.mesh(np.maximum(mu.D, -fe).astype(np.float32), M["pierre_n"], 40000), (0, 236, 0)))
    vue(53, 40, 9)
    b = bpy.data.lights.new("soleil", "SPOT")
    b.energy, b.color, b.spot_size, b.shadow_soft_size = 2.0e7, (1.0, .10, .05), math.radians(34), 5.0
    ob = bpy.data.objects.new("soleil", b)
    bpy.context.collection.objects.link(ob)
    ob.location = (0, 420, 175)
    d = bpy.data.objects["soleil"]
    import mathutils
    d.rotation_euler = (mathutils.Vector((0, 40, -46)) - mathutils.Vector((0, 420, 175))).to_track_quat("-Z", "Y").to_euler()
    w0, w1 = proj(np.array([(0, 236, -12)]))[0], proj(np.array([(0, 236, 90)]))[0]
    lw = float(proj(np.array([(20, 236, 20)]))[0][0])
    pied = proj(np.array([(-2, -14, -46)]))[0]
    ma = masque(c).a.astype(np.float32)

    def av(T):
        T.C[:] = (.010, .002, .003)
        m = np.exp(-(X / (lw * 1.05)) ** 8) * sstep(w0[1] - .02, w0[1] + .02, Y)
        T.ajoute(m * (.75 + .3 * bruit(X * 5, Y * 5, 3, 4)), (3.0, .62, .30))
        halo(T, (0, (w0[1] + w1[1]) / 2), .6, (1.4, .10, .06), .8, 1.5)

    def ap(T):
        c_ = np.array((0, (w0[1] + w1[1]) / 2))
        T.ajoute(np.exp(-(((X - pied[0]) / .62) ** 2 + ((Y - pied[1] - .10) / .20) ** 2) ** 1.4) * .55 * (.7 + .6 * bruit(X * 6, Y * 14, 3, 7)), (2.0, .34, .16))
        for i, x in enumerate((-.55, -.15, .28, .62)):       # la lumiere tombe en nappes
            faisceau(T, c_ + (x * lw, .05), np.array((x * .75, -1.0)), lw * .22, .16, (1.5, .16, .09), .20, 5 + i, .3)
        halo(T, c_, .42, (1.6, .22, .12), .20, 1.5)
        li = np.clip(ma - np.roll(ma, -2, 0), 0, 1) + .5 * np.clip(ma - np.roll(ma, 2, 1), 0, 1)
        T.C = T.C * (1 - .92 * ma)[..., None] + np.array((2.2, .50, .22)) * (np.clip(flou(li, .7), 0, 1) * .55)[..., None]      # la chaise se decoupe en noir
        LD.poussiere(T, 26, (2.2, .7, .5), 5)
    PACTE_("k_seul", o, 37, foyer=(0, .2), av=av, ap=ap, kc=.30, kg=1.3, kd=1.6, expo=1.5, amb=(.022, .012, .016), ombre=.2)


@cle("k_sang")
def k_sang():
    """Une signature a l'encre rouge."""
    base()
    matiere("parch", (.330, .190, .095), .9, lo=.50, hi=1.35, ech=.03, relief=.8, ech_r=.35, clair=(.60, .40, .22), sombre=(.06, .022, .012), creux=.7, patine=(.12, .05, .025), seuil=.54, ar=1.4)
    mk("encre_r", (.420, .002, .006), .06, lo=.5, hi=2.0, edge=.8, bump=.02, cavity=.3, ao=3)
    mk("bois_n", (.022, .012, .012), .45, lo=.4, hi=3.0, edge=1.4, streak=(.12, 1, 1), bump=.8, scale=.05, cavity=.95, ao=8)
    nacre("nacre", 1.0, .5)
    acier("acier_c", (.330, .300, .310), .26, .34, 1.9, edge=2.4)
    n = 200
    s = np.linspace(-1, 1, n)
    U, V = np.meshgrid(s * 60, s * 46)
    b = np.maximum(np.abs(U) / 56, np.abs(V) / 42) + .05 * bruit(U / 6, V / 6, 4, 8)
    Z = 1.0 * bruit(U / 20, V / 20, 4, 3) + 8 * sstep(.80, 1.02, b) ** 2 * (np.sin(np.arctan2(V, U) * 3 + 1) * .5 + .5)
    pa = mesh("parch", np.stack([U, V, Z], -1).reshape(-1, 3), [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1) if b[i, j] < 1.0], M["parch"])
    apply_mod(pa, "SOLIDIFY", thickness=.7, offset=0)
    # le paraphe : boucles et un long trait, aucune lettre
    L = [(-44, -4), (-36, 14), (-26, 22), (-24, 8), (-32, -12), (-36, -20), (-24, -14), (-14, 6), (-8, 14), (-10, 0), (-6, -7), (2, 5), (6, 11), (5, -2), (10, -7), (16, 5), (20, 17), (25, 22), (23, 6), (17, -10), (24, -9), (32, 1), (40, 8), (46, 4), (30, -18), (4, -25), (-24, -28), (-40, -24), (-22, -21), (8, -22), (38, -13), (50, -3)]
    P = spline(np.array([(x, y, 0) for x, y in L], float), 520)
    d = np.gradient(P, axis=0)
    q = np.arctan2(d[:, 1], d[:, 0])
    w = .8 + 1.25 * np.abs(np.sin(q - .75)) ** 1.6
    w *= np.interp(np.linspace(0, 1, 520), [0, .03, .72, .97, 1], [.4, 1, 1.15, .9, .2])
    zz = np.array([float(bruit(np.array([[x / 20]]), np.array([[y / 20]]), 4, 3)[0, 0]) for x, y in P[:, :2]])
    P[:, 2] = zz + .2
    si = tu(P, w, 9, "encre_r", None, True)
    k = getV(si)
    c_ = np.repeat(P[:, 2], 9)[:len(k)] if len(k) >= 520 * 9 else None
    if c_ is not None and len(c_) == len(k):
        k[:, 2] = c_ + (k[:, 2] - c_) * .42
        setV(si, k)
    g = rg(4)
    o = [pa, si]
    for i in range(17):                                     # gouttes
        x, y, r = g.uniform(-46, 50), g.uniform(-34, 30), g.uniform(.6, 1.9)
        o.append(boule((x, y, 1.0), (r, r * g.uniform(.8, 1.1), .6), "encre_r", 2))
    o.append(boule((50, -2.6, 1.4), (3.6, 3.2, 1.3), "encre_r", 3))
    pl = [LD.plume(74, 9.5, (.012, .008, .010), (.30, .016, .016), (.02, .05), .10, 5)]
    pl += [tu([(0, 0, -16), (0, 0, 2), (0, 0, 14)], [1.0, 1.5, 1.2], 10, "bois_n", 12), tu([(0, 0, -26), (0, 0, -21), (0, 0, -15)], [.15, 1.0, 1.3], 8, "acier_c", 10), tu([(0, 0, -26.5), (0, 0, -21)], [.35, .9], 8, "encre_r", 6)]
    tr(pl, ((0, 0, 26), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, -40), 1), ((0, 0, 0), (30, 26, 0), 1), ((50, -2.4, 1.8), (0, 0, 0), 1))
    ta = [place(block(300, 25, 6, 70 + i, M["bois_n"], 30, .7), (0, -100 + i * 26, -5.5)) for i in range(9)]
    TR = (((-4, 2, 0), (0, 0, 12), 1.02),)
    tr(o + pl + ta, *TR)
    vue(53, 32, 52)
    e = pt((50, -2.4, 2), *TR)

    def av(T):
        T.C[:] = 0

    def ap(T):
        T.C *= (.30 + .85 * np.exp(-(np.hypot(X * .95, Y + .02) / .82) ** 3.2))[..., None]
        halo(T, e, .30, (1.6, .06, .04), .45, 1.4)
        LB.eclat(T, e + (-.02, .02), .030, (3.0, 1.8, 1.6), .9, .10, 20)
        T.C[:] = T.C * np.array((1.12, .90, .86))
    PACTE_("k_sang", o + pl + ta, 38, foyer=(0, 0), av=av, ap=ap, kc=3.0, cle=(1, .86, .74), g=(1, .24, .16), kg=5, d=(1, .20, .12), kd=6, ombre=0, dc=(-.55, .30, .75), lg=(.5, .1, .08), ld=(.5, .1, .08))


# ================================================================== Faveurs : forces de la nature
@cle("b_fureur")
def b_fureur():
    """Un poing en feu."""
    base()
    lave("braise", (.060, .020, .014), (1.0, .38, .04), .075, .062, 8.0, seed=5.0)
    v = vmain((-32, -34, -76), (34, 20, 32), .55)
    main_(v, **POING, avant=((0, 0, -8), (0, 1, -30), (0, 3, -80)), ra=(8.8, 9.6, 14.5), g=1.14, k=1.3, plis=.5)
    o = [v.mesh((v.D + grain_(v, 6, .7, 2)).astype(np.float32), M["braise"], 110000)]
    TR = (((0, 0, 8), (0, 0, 24), 1.36), ((-4, 0, -4), (0, 9, 0), 1.0))
    tr(o, *TR)
    vue(54, 32, 4)
    c = pt((0, 0, 6), *TR)
    b = pt((0, 0, -44), *TR)

    def av(T):
        halo(T, c, .95, (1.6, .42, .05), .8, 1.6)
        feu(T, langues(tuple(c + (0, -.10)), 90, 9, 1.15, .16, .75, 5, .3, .34), FEU, 3, .11, 1.0, 2.1, .55, .5, .95)
        feu(T, langues(tuple(b), 96, 5, .95, .12, .7, 9, .3, .30), FEU, 6, .11, .9, 2.1, .55, .4, .9)

    def ap(T):
        for i, (p, L_) in enumerate((((-13, -8, 14), .50), ((13, -10, 12), .42), ((-3, -14, 20), .50), ((-16, -6, -24), .34), ((14, -6, -34), .34), ((3, -18, -6), .22))):
            feu(T, langues(tuple(pt(p, *TR)), 92, 2, L_, .045, .22, 21 + i, .3), FEU, 5 + i, .07, .72, 2.5, .5, .28, .70)
        etincelles(T, 80, c, 1.5, FEU, 6, 90, .9, .0065, .07, 2.5, .2)
    P_("b_fureur", o, (.95, .34, .06), 91, cle=(1, .86, .70), kc=2.6, g=(1, .50, .15), kg=9, d=(1, .40, .10), kd=9, amb=(.08, .05, .05), k=1.5, foyer=tuple(c), av=av, ap=ap, expo=1.35, lg=(2.6, 1.0, .25), ld=(2.4, .9, .22))


@cle("b_vent")
def b_vent():
    """Une silhouette de dos, la cape gonflee par le vent."""
    base(cape_v=((.022, .260, .245), dict(cloth=1, lo=.25, hi=2.6)), habit=((.040, .022, .020), dict(cloth=1, lo=.35, hi=2.4)))
    argente("argent")
    mk("meche", (.150, .046, .018), .42, lo=.35, hi=2.8, edge=1.2, streak=(1, 1, .1))
    mk("peau_v", (.330, .170, .130), .5, lo=.5, hi=1.5)

    def f(u, t):                                            # u : d'une epaule a l'autre, t : vers la traine
        a = np.array((-7 - 33 * u, -7 - 2.5 * math.sin(u * PI), 16.5 + 2.0 * math.sin(u * PI) - 1.5 * u))
        m = np.array((4 - 34 * u ** 1.3, -17, 20 - 46 * u))
        b = np.array((53 - 9 * u + 2.5 * math.sin(u * 13), -4, 43 - 82 * u))
        p = a * (1 - t) ** 2 + 2 * m * t * (1 - t) + b * t * t
        p[2] += (2 + 9 * t) * math.sin(t * 5.6 - 1.2 + 1.1 * u) * t ** .8 + 2.4 * t * math.sin(u * 17 + 2 * t)
        p[1] += (.6 + 7.5 * t ** .8) * math.sin(u * 17 + 2.2 * t + .8 * math.sin(t * 5)) - 7 * math.sin(t * 4.6 + .5 * u) * t
        return tuple(p)
    ui, ti = np.linspace(0, 1, 130), np.linspace(0, 1, 120)
    o = [cloth([[f(u, t) for t in ti] for u in ui], "cape_v", None, (0, 0, 0), False, 1.1)]
    o.append(tu([np.array(f(u, 1.0)) for u in ui], 1.1, 8, "argent", None, True))                        # galon
    v = Vol((-58, -16, -62), (12, 18, 26), .7)
    v.add(limb([(-40, 0, 12), (-32, 0, 15), (-24, 0, 16), (-16, 0, 15), (-8, 0, 12)], [6, 7.5, 7.5, 7.5, 6], 24))
    v.add(limb([(-24, 0, 10), (-24, 1, -14), (-24, 0, -30), (-24, 0, -64)], [15.5, 11.5, 14.5, 17], 30, ((0, 1, 0), .62)), 4)
    v.add(limb([(-41, 1, 11), (-47, 3, -8), (-45, -1, -24)], [6.4, 5.4, 4.2], 24), 2.5)
    k = v.D + 1.0 * np.sin(v.Z * .62 + .05 * v.X * np.sin(v.Z * .2)) * sstep(-10, 6, np.abs(v.X + 24) - 6) * .5 + 1.3 * np.sin(np.arctan2(v.X + 24, v.Y) * 12) * sstep(-22, -40, v.Z)
    o.append(v.mesh((k + bruit_v(v, 5, .6, 3)).astype(np.float32), M["habit"], 60000))
    o.append(tu([(-24 + 12.4 * math.cos(a), 1 + 8.6 * math.sin(a), -14 + .8 * math.cos(a)) for a in np.linspace(0, 2 * PI, 40)], 1.9, 10, "argent", 80))       # ceinture
    v = Vol((-40, -14, 12), (-8, 16, 48), .6)
    v.add(ell((-24, 0, 33), (7.8, 8.8, 9.8)))
    v.add(limb([(-24, 1, 14), (-24, 1, 26)], [5.4, 4.8], 8), 2)
    o.append(v.mesh(v.D.astype(np.float32), M["peau_v"], 9000))
    o.append(tu([(-24 + 8.2 * math.cos(a), -1 + 8.0 * math.sin(a), 19 + 1.6 * math.sin(a)) for a in np.linspace(0, 2 * PI, 40)], 3.0, 12, "cape_v", 80))       # col
    g = rg(12)
    for i in range(190):                                    # cheveux emportes
        d = g.normal(size=3)
        d /= np.linalg.norm(d)
        if d[2] < -.45:
            d[2] *= -1
        p = np.array((-24, 0, 33.4)) + d * (8.2, 9.2, 10.2)
        l = g.uniform(13, 27)
        w = g.uniform(-3, 3)
        q1 = p + d * 1.6 + np.array((l * .28, 0, .8))
        q2 = p + d * .8 + np.array((l * .65, g.normal() * 1.2, 2.2 + w))
        q3 = p * (.6, 1, .7) + np.array((-24 * .4, 0, 35 * .3)) + np.array((l * 1.05, g.normal() * 2, 3.5 + w * 1.9))
        o.append(tu([p - d * .6, q1, q2, q3], [1.15, 1.25, .8, .1], 6, "meche", 18))
    vue(52, 32, 4)
    ve = [(0, (.004, .030, .034)), (.3, (.05, .34, .36)), (.6, (.40, 1.2, 1.15)), (.85, (1.3, 2.2, 2.1)), (1, (2.4, 2.8, 2.7))]

    def vol(T, L, sd):
        for i, (P, w, k) in enumerate(L):
            P = spline(np.array([(x, y, 0) for x, y in P], float), 40)[:, :2]
            I, t, _ = trait(P, [.002, w, w * .8, .002], 40)
            q = np.clip(I, 0, 1) * (.7 + .8 * bruit(X * 3 + sd, Y * 12, 3, sd + i))
            T.ajoute(rampe(np.clip(q, 0, 1), ve) * np.clip(q * 1.4, 0, 1)[..., None] * k)

    def av(T):
        halo(T, (.1, .05), .95, (.12, .62, .60), .65, 1.7)
        vol(T, [([(-1.1, .62), (-.4, .80), (.3, .62), (1.1, .78)], .060, .9), ([(-1.1, -.10), (-.5, -.02), (.2, -.30), (.75, -.62), (1.15, -.55)], .055, .8), ([(-1.1, -.62), (-.3, -.55), (.35, -.82), (1.1, -.86)], .045, .7), ([(-1.05, .30), (-.6, .44), (0, .56), (.7, .92)], .035, .8)], 3)

    def ap(T):
        vol(T, [([(-1.1, -.42), (-.55, -.50), (.05, -.66), (.55, -.60), (1.15, -.78)], .030, .75), ([(-1.0, .78), (-.45, .86), (.10, .80), (.42, .96)], .024, .8)], 9)
        g = rg(4)
        for i in range(9):                                  # feuilles emportees
            p = np.array((g.uniform(-.9, .95), g.uniform(-.9, .9)))
            a = g.uniform(-.6, .9)
            u = np.array((math.cos(a), math.sin(a))) * g.uniform(.035, .06)
            I, _, e = trait([p - u, p + (-u[1] * .2, u[0] * .2), p + u], [.001, .017, .001], 8)
            T.couvre((np.array((.10, .42, .22)) + np.clip(e, 0, 1)[..., None] * np.array((.30, .60, .30))).astype(np.float32), sstep(0, .25, I))
    P_("b_vent", o, (.06, .42, .44), 92, cle=(.95, 1, 1), kc=3.8, g=(.6, 1, .98), kg=8, d=(.75, 1, 1), kd=10, k=1.3, av=av, ap=ap, expo=1.6, foyer=(.1, .1))


@cle("b_pierre")
def b_pierre():
    """Un avant-bras de pierre."""
    base()
    roche("pierre_b", (.150, .125, .090), mousse=.55)
    lumi("seve", (.62, 1.0, .16), 3.5)
    nacre("feuille", 1.0, .55)
    v = vmain((-34, -34, -96), (36, 22, 34), .62)
    main_(v, **POING, avant=((0, 0, -8), (0, 0, -26), (0, 1, -48), (0, 2, -100)), ra=(9.6, 10.4, 15.5, 17.5), g=1.20, k=1.2, plis=0)
    g = rg(11)
    C_ = np.stack([g.uniform(-24, 24, 90), g.uniform(-22, 16, 90), g.uniform(-98, 26, 90)], 1)     # blocs : cellules de Voronoi
    d1, d2 = np.full(v.D.shape, 1e9, np.float32), np.full(v.D.shape, 1e9, np.float32)
    ident = np.zeros(v.D.shape, np.float32)
    w1, w2 = bruit_v(v, 9, 2.0, 3), bruit_v(v, 9, 2.0, 6)
    for i, c in enumerate(C_):
        d = np.sqrt((v.X + w1 - c[0]) ** 2 + (v.Y + w2 - c[1]) ** 2 + ((v.Z - c[2]) * .85) ** 2)
        m = d < d1
        d2 = np.where(m, d1, np.minimum(d2, d))
        ident = np.where(m, (i * .618) % 1, ident)
        d1 = np.where(m, d, d1)
    fe = d2 - d1
    D = v.D - 1.2 + 2.2 * (ident - .5) + 2.6 * np.exp(-(fe / 1.5) ** 2) + bruit_v(v, 7, 1.2, 8) + .5 * np.abs(bruit_v(v, 2.6, 1.0, 9))
    o = [v.mesh(D.astype(np.float32), M["pierre_b"], 140000)]
    o.append(v.mesh((v.D + 1.7).astype(np.float32), M["seve"], 30000))      # la seve luit au fond des fentes
    L = []
    P = v.onto(D.astype(np.float32), [(-6, 0, -44), (5, 0, -52), (-10, 0, -60), (9, 0, -36), (0, 0, -70), (-3, 0, -30)], (0, -1, 0), .3, 34)
    for i, p in enumerate(P):
        for j in range(3):
            a = g.uniform(0, 2 * PI)
            L.append((p, (math.cos(a), -.5, math.sin(a)), g.uniform(6, 10), g.uniform(2.4, 3.6)))
    o += feuillage(L, c0=(.03, .12, .02), c1=(.24, .60, .10), lueur=.08)
    TR = (((0, 0, 18), (0, 0, -30), 1.16), ((0, 0, 0), (0, 40, 0), 1), ((3, 0, 2), (0, 0, 0), 1))
    tr(o, *TR)
    ec = LC.eclats(14, (16, -10, 22), 52, 4.2, 5, "pierre_b")
    vue(54, 32, 4)
    c = pt((0, 0, 0), *TR)

    def av(T):
        halo(T, c, .85, (.42, .55, .10), .55, 1.6)
        fumee(T, sstep(.2, -.9, Y + .2 * bruit(X * 2, Y * 2, 3, 5)) * .7, (.020, .020, .010), (.34, .32, .16), 5, 1.9, (.3, .9), .75, .7)

    def ap(T):
        etincelles(T, 26, c, 1.3, (.65, 1, .2), 6, None, .5, .005, .03, 2.0, .3)
    P_("b_pierre", o + ec, (.42, .48, .14), 93, cle=(1, .97, .86), kc=4.0, g=(.80, 1, .55), kg=8, d=(1, .82, .50), kd=9, k=1.25, foyer=tuple(c * .6), av=av, ap=ap, expo=1.6)


@cle("b_aimant")
def b_aimant():
    """Des perles aspirees vers une main."""
    base()
    mk("peau_b", (.330, .170, .150), .48, lo=.40, hi=1.6, edge=.7, scale=.08, ao=8, bump=.35, bump_scale=.9, cavity=.95, cav_col=(.09, .02, .05))
    gemme("perle_", (.42, .02, .18), (1.0, .18, .48), (1, .86, .92), 1.5, .05, .07, .15)
    v = vmain((-34, -34, -70), (38, 20, 54), .55)
    main_(v, flex=((22, 26, 18), (16, 24, 18), (14, 24, 18), (18, 26, 18)), ecart=(-21, -8, 5, 19), pouce=((8, -3, -6), (18, -7, 0), (26, -12, 7), (29, -18, 15)), l=1.05)
    m = [v.mesh((v.D + grain_(v, 6, .35, 2)).astype(np.float32), M["peau_b"], 100000)]
    TM = (((0, 0, 2), (0, 0, 0), .96), ((0, 0, 0), (-8, 40, 0), 1), ((-20, 6, -20), (0, 0, 0), 1))
    tr(m, *TM)
    c3 = place_pts(np.array([(1., -17, 7)]), *TM)[0]
    g = rg(6)
    p_, Q = [], []
    for b in range(3):                                      # trois bras de perles en spirale
        for i in range(15):
            t = i / 14
            R = 7 + 66 * t ** 1.15
            a = b * 2 * PI / 3 + .3 + 2.5 * t ** .75
            c = c3 + np.array((math.cos(a) * R, -6 - 12 * t + 9 * math.sin(a * 2 + b), math.sin(a) * R * .92)) + g.normal(size=3) * 1.2 * t
            r = (1.5 + 3.6 * t ** .8) * g.uniform(.75, 1.25)
            p_.append(boule(c, (r, r, r), "perle_", 3))
            Q.append((c, r, a))
    vue(53, 32)
    c = proj([c3])[0]
    P = [(proj([q])[0], r) for q, r, a in Q]
    ro = (2.2, .32, 1.0)

    def av(T):
        halo(T, c, .95, (1.0, .10, .42), .7, 1.6)
        for b in range(3):
            W = np.array([c + np.array((math.cos(a), math.sin(a) * .92)) * (7 + 66 * t ** 1.15) / 53 for t in np.linspace(0, 1, 40) for a in [b * 2 * PI / 3 + .3 + 2.5 * t ** .75]])
            I, t, _ = trait(W, np.linspace(.012, .12, 40), 40)
            T.ajoute(np.clip(I, 0, 1) ** 1.5 * .55 * (.6 + .8 * np.clip(bruit(X * 5, Y * 5, 3, b) + .4, 0, 1)), (1.4, .16, .62))

    def ap(T):
        for i, (p, r) in enumerate(P):
            T.ajoute(np.exp(-(np.hypot(X - p[0] + r * .0065, Y - p[1] - r * .0075) / (r * .0045)) ** 2) * 1.2, (2.8, 2.4, 2.6))
            u = (c - p) / (np.linalg.norm(c - p) + 1e-3)
            I, t, _ = trait([p - u * r * .055, p], [.001, r * .008], 6)
            T.ajoute(np.clip(I, 0, 1) * t * .45, ro)
        halo(T, c, .24, (2.4, .8, 1.5), .75, 1.4)
        LB.eclat(T, c, .055, (3.0, 2.0, 2.6), 1.1, .22, 20)
    P_("b_aimant", m + p_, (.90, .16, .48), 94, cle=(1, .95, .95), kc=3.0, g=(1, .40, .70), kg=9, d=(1, .60, .80), kd=9, k=1.2, foyer=tuple(c), av=av, ap=ap, expo=1.4)


# @@SUITE

# ================================================================== Lancement
def lance(args):
    for quoi in args:
        for n in quoi.split(","):
            f = DESSINS.get(n)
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


if __name__ == "__main__":
    lance(sys.argv[sys.argv.index("--") + 1:])