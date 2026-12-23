"""Icones peintes des objets 39 a 82 : consommables, balises, objets de depart, bottes, objets de base, premiers objets avances.

Meme chaine que icones_objets.py : sujet sculpte et rendu en 3D (Cycles, fond transparent), puis peint par-dessus en 2D.
Lancer : pool.ps1 -Max 1 'icones_lotA:lot0' ...   ou blender -b --factory-startup -P Art/icones_lotA.py -- I39 | lot0
Planche (sans Blender) : python Art/icones_lotA.py planche | p0 | p1 | 39,40,41
Reperes : camera en -Y, X vers la droite, Z vers le haut ; a la distance de l'origine, le cadre va de -L a +L.
"""
import math
import os
import struct
import sys
import zlib

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI]
SORTIE = os.path.join(os.path.dirname(ICI), "Saved", "Art")
NUMEROS = range(39, 83)
LOTS = {"lot%d" % i: range(39 + i * 7, min(83, 46 + i * 7)) for i in range(7)}


# ================================================================== Planche numerotee (numpy seul)
CHIFFRES = ["01110100011001110101110011000101110", "00100011000010000100001000010001110", "01110100010000100110010001000011111", "11110000010000101110000010000111110", "00010001100101010010111110001000010",
            "11111100001111000001000011000101110", "00110010001000011110100011000101110", "11111000010001000100010000100001000", "01110100011000101110100011000101110", "01110100011000101111000010001001100"]


def lis_png(f):
    b = open(f, "rb").read()
    w, h = struct.unpack(">II", b[16:24])
    i, z = 8, b""
    while i < len(b):
        n, t = struct.unpack(">I4s", b[i:i + 8])
        if t == b"IDAT":
            z += b[i + 8:i + 8 + n]
        i += n + 12
    A = np.frombuffer(zlib.decompress(z), np.uint8).reshape(h, 1 + w * 4)
    assert not A[:, 0].any(), "filtre png"
    return A[:, 1:].reshape(h, w, 4)[..., :3].astype(np.float32) / 255


def ecris_png(f, A):
    h, w = A.shape[:2]
    B = (np.clip(A, 0, 1) * 255 + .5).astype(np.uint8)
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(f, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(np.concatenate([np.zeros((h, 1), np.uint8), B.reshape(h, -1)], 1).tobytes(), 6)) + ch(b"IEND", b""))


def petit(A, n):
    m = A.shape[0]
    W = np.zeros((n, m), np.float32)
    for i in range(n):
        a, b = i * m / n, (i + 1) * m / n
        for k in range(int(a), min(m, int(math.ceil(b)))):
            W[i, k] = min(b, k + 1) - max(a, k)
    W /= W.sum(1)[:, None]
    return np.einsum("lk,ikc->ilc", W, np.einsum("ij,jkc->ikc", W, A))


def planche_num(nums, sortie, cols=8, g=256):
    """Chaque icone en grand, son numero, puis 66 et 38 pixels dessous."""
    nums = list(nums)
    H_ = g + 78
    F = np.full((-(-len(nums) // cols) * H_ + 6, cols * (g + 6) + 6, 3), .045, np.float32)
    for k, n in enumerate(nums):
        f = os.path.join(SORTIE, "T_UI_I%d.png" % n)
        A = lis_png(f) if os.path.exists(f) else np.full((256, 256, 3), .12, np.float32)
        y, x = 6 + k // cols * H_, 6 + k % cols * (g + 6)
        F[y:y + g, x:x + g] = A if g == A.shape[0] else petit(A, g)
        F[y + g + 4:y + g + 70, x + 70:x + 136] = petit(A, 66)
        F[y + g + 18:y + g + 56, x + 156:x + 194] = petit(A, 38)
        for i, c in enumerate(str(n)):
            m = np.array([int(q) for q in CHIFFRES[int(c)]], np.float32).reshape(7, 5).repeat(4, 0).repeat(4, 1)
            F[y + g + 22:y + g + 50, x + 8 + i * 25:x + 28 + i * 25] = np.maximum(F[y + g + 22:y + g + 50, x + 8 + i * 25:x + 28 + i * 25], m[..., None] * (.95, .80, .45))
    p = os.path.join(SORTIE, "preview", sortie + ".png")
    ecris_png(p, F)
    print("planche", p, F.shape)


if __name__ == "__main__" and "--" not in sys.argv:
    for q in sys.argv[1:]:
        if q == "planche":
            planche_num(NUMEROS, "planche_icones_lotA")
        elif q in LOTS:
            planche_num(LOTS[q], "lotA_" + q, 4)
        else:
            planche_num([int(i) for i in q.split(",")], "lotA_essai", 4)
    sys.exit()

import icones_objets as OB
from icones_objets import *

LOTS = {"lot%d" % i: range(39 + i * 7, min(83, 46 + i * 7)) for i in range(7)}
AXE = np.array


# ================================================================== Petite bibliotheque
def peindre(nom, o, c, seed=0, cle=(1, .95, .88), kc=3.4, g=(1, .70, .40), kg=7, d=(.60, .76, 1), kd=6, amb=(.115, .115, .135), lg=None, ld=None, k=1.35, foyer=(0, .05), expo=1.42, ombre=.8, detail=1.1,
            spp=64, vrai=False, av=None, ap=None, dc=(-.45, -.62, .70), sat=1.12, kgl=1.0, kdl=1.0, fin=None):
    """Eclaire, photographie, peint le fond, pose le sujet et signe. av / ap : peinture avant et apres le sujet."""
    lumiere(cle, kc, g, kg, d, kd, amb, dc=dc)
    im = (photo_v if vrai else photo)(o, spp)
    T = Toile()
    fond_objet(T, c, seed, k, foyer)
    if av:
        av(T)
    lg = lg or tuple(np.asarray(g) * 1.75 + .25)
    ld = ld or tuple(np.asarray(d) * 1.75 + .25)
    sujet(T, im, lg, ld, expo, ombre, detail, kgl, kdl, 1.0, sat)
    if ap:
        ap(T)
    fini(T, nom, **(fin or {}))
    return im


def boule(c, r, mat, sub=4):
    return H.blob(tuple(c), r, mat, sub=sub)


def rond(R, r, mat, c=(0, 0, 0), rot_=(90, 0, 0), a0=0, a1=360, n=72, seg=12, ecr=1.0):
    """Anneau ou arc : cercle du plan XY tourne puis pose. (90, 0, 0) : face a la camera."""
    a = np.radians(np.linspace(a0, a1, n))
    t = tu(np.stack([np.cos(a) * R, np.sin(a) * R * ecr, 0 * a], 1), r, seg, mat)
    return place(t, c, rot_)


def lamx(chemin, A, B_, E, mat, n=60, creux=True, dents=(), **k):
    """Lame dans le plan de l'image : chemin en (x, z). a : cote droit quand on monte."""
    L, P, N, a, b = lame(chemin, A, B_, E, mat, n, creux, dents, **k)
    pose([L], (0, 0, 0), (0, 0, -90))
    return L, P, N, a, b


def plan(pts, y=0.0):
    return [(x, y, z) for x, z in pts]


def sur(v, D, pts, n=30, off=.6, d=(0, -1, 0), far=45):
    """Courbe (x, z) lissee puis plaquee sur le devant d'un volume."""
    P = spline([(x, z, 0) for x, z in pts], n)[:, :2] if len(pts) > 2 else np.asarray(pts[0], float) + (np.asarray(pts[1], float) - pts[0]) * np.linspace(0, 1, n)[:, None]
    return v.onto(D, [(x, 0, z) for x, z in P], d, off, far)


def couture(P, w, mat, r=.5, pas=2, h=.6, biais=.0, d=(0, -1, 0)):
    """Points de fil en travers d'une ligne posee sur une surface."""
    T_ = np.gradient(P, axis=0)
    o = []
    for i in range(1, len(P) - 1, pas):
        t = T_[i] / (np.linalg.norm(T_[i]) + 1e-9)
        s = np.cross(t, d)
        s /= np.linalg.norm(s) + 1e-9
        e = np.asarray(d, float) * h
        o.append(tu([P[i] - s * w - t * biais * w, P[i] - s * w * .5 + e, P[i] + s * w * .5 + e, P[i] + s * w + t * biais * w], [r * .7, r, r, r * .7], 6, mat, 8))
    return o


def dist2(v, L):
    """Distance, dans le plan XZ, a une ligne brisee (x, z)."""
    x, z = v.X[:, 0, :] * np.ones_like(v.Z[:, 0, :]), v.Z[:, 0, :] * np.ones_like(v.X[:, 0, :])
    d = np.full(x.shape, 1e9)
    for a, b in zip(np.asarray(L, float), np.asarray(L, float)[1:]):
        e = b - a
        t = np.clip(((x - a[0]) * e[0] + (z - a[1]) * e[1]) / (e @ e + 1e-9), 0, 1)
        d = np.minimum(d, (x - a[0] - e[0] * t) ** 2 + (z - a[1] - e[1] * t) ** 2)
    return np.sqrt(d).astype(np.float32)[:, None, :]


def tranche(pts, fil_, h, mat, matf, lim=9.0, pente=.24, bosse=.7, seed=3, pas=.45, faces=26000, plus=None):
    """Fer de hache : epais au talon, aminci vers le tranchant fil_ ; la bande affutee a sa propre matiere."""
    P = np.asarray(pts, float)
    v = Vol((P[:, 0].min() - 2, -h - 2, P[:, 1].min() - 2), (P[:, 0].max() + 2, h + 2, P[:, 1].max() + 2), pas)
    d, q = poly(v, P), dist2(v, fil_)
    e = np.minimum(np.minimum(h, np.maximum(-d, 0) * .9 + .5), .25 + q * pente)
    D = np.maximum(d, np.abs(v.Y) - e + .25 * bruit_v(v, 7, bosse, seed, 4)).astype(np.float32)
    if plus:
        D = plus(v, D)
    l = lim + 1.0 * np.sin(v.Z * .35) + .7 * np.sin(v.X * .5)
    return [v.mesh(np.maximum(D, l - q).astype(np.float32), M[mat], faces), v.mesh(np.maximum(D + .12, q - l).astype(np.float32), M[matf], faces)]


def lisse2(pts, n=60, ferme=False):
    """Contour (x, z) adouci."""
    P = [(x, z, 0) for x, z in pts]
    return spline(P + [P[0]] if ferme else P, n)[:-1 if ferme else None, :2]


def plume(a, d, l, w, c0, c1, lu=(.05, .30), mat="plume", courbe=.06, ep=.6, n=40):
    """Plume dans le plan (x, z) : racine c0, pointe c1, tige et barbes marquees."""
    a, d = np.asarray(a, float), np.asarray(d, float) / np.linalg.norm(d)
    m = np.array((-d[1], d[0]))
    f, *_ = lame([tuple(a), tuple(a + d * l * .35 - m * l * courbe * .8), tuple(a + d * l * .72 - m * l * courbe * .6), tuple(a + d * l + m * l * courbe)], [w * .3, w * .9, w, w * .8, .1], [w * .3, w * .8, w * .9, w * .6, .1], [ep, ep, ep * .6, .1], mat, n, False)
    V = getV(f)[:, 1:] - a
    t, u = np.clip(V @ d / l, 0, 1), V @ m / w
    c = np.asarray(c0) + (np.asarray(c1) - np.asarray(c0)) * sstep(.02, .80, t)[:, None]
    c = c * (1 - .40 * np.exp(-(u / .13) ** 2) - .26 * (np.sin((t * l - np.abs(u) * w * 1.1) * 2.1) > .55) - .30 * sstep(.55, .95, np.abs(u)))[:, None]
    set_col(f, "peint", np.concatenate([np.clip(c, 0, 1), (lu[0] + (lu[1] - lu[0]) * t)[:, None]], 1).astype(np.float32))
    return pose([f], (0, 0, 0), (0, 0, -90))[0]


def grains(P, r, mat, seed=0):
    """Beaucoup de petits grains facettes en un seul maillage."""
    g = np.random.default_rng(seed)
    P = np.asarray(P, float)
    r = np.broadcast_to(r, len(P))
    V0 = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
    F0 = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    V, F = [], []
    for i, (p, q) in enumerate(zip(P, r)):
        R = rot(*g.uniform(0, 360, 3))
        V.append(p + (V0 * g.uniform(.6, 1.3, (6, 1)) * q) @ R.T)
        F += [tuple(k + i * 6 for k in f) for f in F0]
    return mesh("grains", np.concatenate(V), F, M[mat], False)


def ecailles(u, v, nu, pas, relief_=1.0):
    """Ecailles de poisson : u en tours (0..1), v en longueur ; nu ecailles par rang. Rend hauteur et numero de l'ecaille."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    j0 = np.floor(v / pas)
    h, ident, pris = np.zeros_like(u), np.zeros_like(u), np.zeros(u.shape, bool)
    for dj in (2, 1, 0, -1):                                # l'ecaille du dessus recouvre celle du dessous
        j = j0 + dj
        c = u * nu + .5 * (j % 2)
        k = np.floor(c)
        x = (c - k - .5) * 2
        y = (v - j * pas) / pas                             # 0 au centre du rang ; la pointe pend vers le bas
        q = np.abs(x) ** 2.2 + np.where(y < 0, np.abs(y / 1.25) ** 1.7, 0)
        ici = (q < 1) & (y < 2.2) & ~pris
        h = np.where(ici, (.35 + .65 * np.clip((.9 - y) / 2.1, 0, 1)) * (1 - .55 * q ** 3) + .22 * np.exp(-(x / .16) ** 2), h)
        ident = np.where(ici, j * 57 + (k % nu) * 13, ident)
        pris |= ici
    return h * relief_, (np.sin(ident * 12.9898) * 43758.5453) % 1


def profil_oeuf(z, H_=34.0, R=26.0, k=.17):
    q = np.clip(z / H_, -1, 1)
    return R * np.sqrt(np.maximum(1 - q * q, 0)) * (1 - k * q)


def oeuf(rel, bord=None, H_=34.0, R=26.0, k=.17, n=230, m=330, mat="coque", dedans=None, ep=1.6):
    """Coquille maillee : rel(angle, z) -> (relief, teinte) ; bord(angle) : hauteur ou elle est cassee (angle 0 : devant)."""
    t = np.linspace(0, 1, n)
    a = np.linspace(-PI, PI, m, endpoint=False)
    zb = np.full(m, H_) if bord is None else np.minimum(bord(a), H_)
    f = np.arccos(np.clip(-zb / H_, -1, 1)) if bord is not None else np.full(m, PI)
    q = t[:, None] * f[None]
    Z = -np.cos(q) * H_
    r = profil_oeuf(Z, H_, R, k)
    A_ = np.broadcast_to(a, Z.shape)
    h, c = rel(A_, Z)
    fr = 1 + h / np.maximum(np.hypot(r, Z * .7), 6)
    V = np.stack([np.sin(A_) * r * fr, -np.cos(A_) * r * fr, Z * fr], -1).reshape(-1, 3)
    F = [(i * m + j_, i * m + (j_ + 1) % m, i * m + m + (j_ + 1) % m, i * m + m + j_) for i in range(n - 1) for j_ in range(m)]
    o = mesh("oeuf", V, F, M[mat])
    set_col(o, "tint", np.asarray(np.broadcast_to(c, Z.shape), np.float32).ravel())
    if dedans:
        o.data.materials.append(M[dedans])
        apply_mod(o, "SOLIDIFY", thickness=ep, offset=-1, material_offset=1, material_offset_rim=1)
    return o


def sablier(h, r, metal="gold", sable="sablon", vitre="verre", niveau=.45):
    """Petit sablier le long de Z, centre sur l'origine : h demi-hauteur."""
    p = [(r * .13, 0), (r * .20, h * .10), (r * .58, h * .28), (r * .82, h * .52), (r * .80, h * .80)]
    prof = [(a, -z) for a, z in p[::-1]] + p[1:]
    o = [lathe(prof, 28, M[vitre], cap=False)]
    o.append(lathe([(.01, -h * .80), (r * .70, -h * .80), (r * .70, -h * .55), (r * .40, -h * .34), (.01, -h * .20)], 24, M[sable]))
    o.append(lathe([(.01, h * .08), (r * .22, h * .16), (r * .56, h * .34), (r * .62, h * (.34 + .3 * niveau)), (.01, h * (.30 + .3 * niveau))], 24, M[sable]))
    for s in (1, -1):
        o.append(place(lathe([(.01, 0), (r * .92, 0), (r * 1.12, h * .06), (r * 1.12, h * .16), (r * .80, h * .24), (.01, h * .26)], 28, M[metal]), (0, 0, s * h * .78), (0 if s > 0 else 180, 0, 0)))
    for i in range(3):
        a = i * 2 * PI / 3 + .5
        o.append(tu([(math.cos(a) * r * .96, math.sin(a) * r * .96, -h * .82), (math.cos(a) * r * .84, math.sin(a) * r * .84, 0), (math.cos(a) * r * .96, math.sin(a) * r * .96, h * .82)], [r * .13, r * .10, r * .13], 8, metal, 12))
    return o


def etoile(T, p, r, coul, k=1.0, a=0.0, fin=.10):
    """Eclat a quatre branches."""
    q = math.radians(a)
    x, y = X - p[0], Y - p[1]
    x, y = np.abs(x * math.cos(q) + y * math.sin(q)) / r, np.abs(-x * math.sin(q) + y * math.cos(q)) / r
    T.ajoute(k * (np.exp(-(x / .55) ** 1.3 - (y / fin) ** 1.2) + np.exp(-(y / .55) ** 1.3 - (x / fin) ** 1.2)), coul)
    halo(T, p, r * .35, coul, k * .9, 1.4)


def filet_(T, pts, w, coul, k=1.0, p=1.4, n=26, doux=0.0):
    """Trait de lumiere doux, effile."""
    q, t, _ = trait(pts, w, n, bruit(X * 3, Y * 3, 3, 7) * doux if doux else 0.0, bruit(X * 3, Y * 3, 3, 8) * doux if doux else 0.0)
    T.ajoute(np.clip(q, 0, 1) ** p * k, coul)


def laiton(nom="laiton", c=(.500, .290, .085), rough=.32, **kw):
    mk(nom, c, rough, 1.0, **{**dict(lo=.24, hi=1.9, edge=1.6, cool=.1, ao=8, scale=.10, bump=.2, cavity=.92), **kw})


def argent(nom="silver", c=(.420, .440, .500), rough=.26, **kw):
    mk(nom, c, rough, 1.0, **{**dict(lo=.30, hi=1.8, edge=1.6, cool=.1, ao=8, scale=.10, bump=.16, cavity=.92), **kw})


def bois(nom="wood", c=(.120, .066, .034), **kw):
    mk(nom, c, .6, **{**dict(lo=.30, hi=2.2, edge=1.5, streak=(1, 1, .15), bump=.6, scale=.10, cavity=.95), **kw})


def viti(o, k=1.0):
    """Arrondit un objet mal ferme."""
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    return o


# ================================================================== 39 a 45 : consommables
def i39():
    """Gourde de voyage : cuir rapiece, bouchon de laiton, le rouge luit a la couture."""
    base(fil=((.520, .390, .210), dict(rough=.85)))
    cuir("peau_c", (.098, .034, .011), bump=.9, lo=.26, hi=2.3, tint=.0)
    cuir("piece", (.046, .020, .013), hi=2.6)
    cuir("piece2", (.200, .098, .036), hi=1.9)
    laiton()
    gemme("sang", (.40, .004, .004), (1, .045, .020), (1, .50, .26), 4.2, .08, .15, .4)
    v = Vol((-46, -24, -48), (34, 24, 40), .55)
    v.add(limb([(-10, 0, -18), (-6, 0, -4), (6, 0, 12), (15, 0, 28)], [25.5, 22.5, 12.0, 7.6], 30, ((0, 1, 0), .70)))
    v.add(ell((-12, 0, -22), (25, 17, 21)), 6)
    an = np.arctan2(v.Z + 16, v.X + 8)
    pli = 1.5 * np.abs(np.sin(an * 7 + v.Z * .05)) * sstep(-2, 20, v.Z) * sstep(30, 16, v.Z) + 1.1 * bruit_v(v, 13, 1.0, 3)
    li = [(17, 24), (9, 10), (-3, -1), (-9, -16), (-8, -32), (-4, -41)]
    g = v.new()
    g.D = (v.D + pli).astype(np.float32)
    P = sur(v, g.D, li, 60, 0)
    g.sub(limb([tuple(q) for q in P[::4]], [1.0, 2.6, 2.6, 2.4, 1.0], 30), 1.6)     # la fente
    D = g.D
    o = [v.mesh(D, M["peau_c"], 40000)]
    o.append(v.mesh(bead(D - .5, B(v, v.Y), 1.7).astype(np.float32), M["piece"], 9000))      # bourrelet du pourtour
    S_ = sur(v, v.D + pli, li, 60, -.7)
    o.append(tu(S_, np.interp(np.linspace(0, 1, 60), [0, .1, .5, .9, 1], [.2, 1.5, 1.9, 1.5, .2]), 10, "sang"))
    o += couture(sur(v, v.D + pli, li, 40, .5), 4.0, "fil", .75, 3, .7, .25)
    for (cx, cz, w, h, r, mat, sd) in ((-25, -13, 8.5, 7.5, 18, "piece2", 1), (10, -20, 7.0, 9.0, -14, "piece", 2)):       # pieces recousues
        a = math.radians(r)
        x, z = (v.X - cx) * math.cos(a) + (v.Z - cz) * math.sin(a), -(v.X - cx) * math.sin(a) + (v.Z - cz) * math.cos(a)
        R = np.maximum(np.abs(x) - w, np.abs(z) - h) + .5 * np.sin(x * .9 + z * .6)
        o.append(plaque(v, D, .1, 1.5, np.maximum(R, v.Y + 1), mat, 5000, .6))
        q = []
        for s in np.linspace(0, 1, 5)[:-1]:
            q += [(-w + 2 * w * s, h), (w, h - 2 * h * s), (w - 2 * w * s, -h), (-w, -h + 2 * h * s)]
        for x0, z0 in q:
            u = AXE((x0 / w, z0 / h))
            u = u * (np.abs(u) > .98)
            u = u / (np.linalg.norm(u) + 1e-9)
            L_ = [(cx + (x0 + u[0] * e) * math.cos(a) - (z0 + u[1] * e) * math.sin(a), cz + (x0 + u[0] * e) * math.sin(a) + (z0 + u[1] * e) * math.cos(a)) for e in (-2.4, 1.6)]
            o.append(tu(sur(v, D, L_, 7, 1.0), [.4, .75, .75, .4], 6, "fil", 9))
    k = [bosse_(lathe([(7.0, -4), (9.6, -3), (10.0, 0), (8.8, 2.0), (8.2, 3.0), (8.2, 6.5), (10.2, 7.6), (10.6, 11), (9.4, 13.2), (5.0, 15.2), (.01, 15.8)], 40, M["laiton"]), .25, 4)]
    for i in range(18):                                     # molette du bouchon
        a = i * PI / 9
        k.append(tu([(math.cos(a) * 10.4, math.sin(a) * 10.4, 7.8), (math.cos(a) * 10.7, math.sin(a) * 10.7, 11)], [.8, .8], 6, "laiton"))
    k.append(rond(4.6, 1.2, "laiton", (0, 0, 19.5), (90, 0, 30), n=40, seg=9))
    pose(k, (15.6, 0, 29.5), (0, 32, 0))
    o += k
    for q in (0, 2.0, 4.0):                                 # liens au col
        o.append(place(rond(8.6, 1.05, "piece", (0, 0, q), (0, 0, 0), n=40, seg=8), (12.8, 0, 22.0), (0, 32, 0)))
    B_ = tu([(19, 2, 24), (32, 5, 20), (39, 6, 2), (36, 8, -20), (20, 10, -38), (0, 8, -44)], [2.6, 2.6, 2.6, 2.6, 2.6], 10, "piece2", 50)      # sangle
    o.append(B_)
    o.append(boule((-3.5, -14, -49), (2.3, 2.3, 3.3), "sang", 3))
    TR = (((2, 0, 1), (4, 0, -8), .92), ((0, 0, 0), (0, -4, 0), 1))
    tr(o, *TR)
    for i in (10, 24, 38, 50):
        q = place_pts(S_[i:i + 1] + (0, -9, 0), *TR)[0]
        point(q, (1, .10, .04), 7, 3)
    vue(52, 30)
    Q = proj(place_pts(S_, *TR))

    def ap(T):
        for i in range(6, 58, 4):
            halo(T, Q[i], .13, (1.7, .12, .04), .30, 1.4)
        halo(T, Q[30], .40, (1.3, .06, .02), .30, 1.6)
        etincelles(T, 16, Q[56], .5, (1, .20, .08), 5, -80, .5, .005, .03, 1.8)
    peindre("I39", o, (.85, .36, .14), 51, (1, .94, .84), 3.6, (1, .42, .18), 7, (.70, .80, 1), 6, (.12, .11, .12), k=1.45, expo=1.34, ap=ap, sat=1.2)


def liquide_(nom="mele", k=1.0, rough=.12):
    nacre(nom, k, rough)


def i40():
    """Fiole trouble : trois panses de verre noir, violet et vert qui refusent de se meler."""
    base()
    liquide_("mele", 1.5, .10)
    verre("vnoir", (.62, .60, .72), 1.5)
    mk("obsid", (.022, .020, .032), .10, .2, lo=.5, hi=3.0, edge=2.4, bump=.10, cavity=.8, scale=.05)
    argent("etain", (.200, .200, .235), .34)
    v = Vol((-40, -22, -40), (40, 22, 52), .55)
    k = 7
    v.add(ell((-16, 0, -15), (18.5, 17, 18.5)))
    v.add(ell((16, 0, -15), (18.5, 17, 18.5)), k)
    v.add(ell((0, 0, 11), (16.5, 15.5, 15.5)), k)
    v.add(limb([(0, 0, 20), (0, 0, 31), (0, 0, 40)], [8.0, 6.2, 6.2]), 4)
    v.add(limb([(0, 0, 40), (0, 0, 43)], [7.4, 9.0]), 1)
    creux = v.new()
    creux.add(limb([(0, 0, 38), (0, 0, 50)], [4.0, 7.0]))
    C_ = np.maximum(v.D, -creux.D)
    o = [v.mesh(C_.astype(np.float32), M["vnoir"], 40000)]
    niv = 16 + .10 * v.X + .6 * np.sin(v.X * .5)
    l = v.mesh(smax((v.D + 1.5).astype(np.float32), B(v, v.Z - niv), .8).astype(np.float32), M["mele"], 60000)
    P = getV(l)
    w = fbm(P / 17 + 3, 3, 5)[:, None] * 15
    n = fbm((P + w * (1, .6, -1)) / 15 + 1, 4, 11)
    q = n * 2.6 - P[:, 0] * .035 + .10 * np.sin(P[:, 2] * .3)
    s = sstep(-.05, .05, q)[:, None]
    f = np.exp(-(q / .16) ** 2)[:, None]                    # la frontiere : un lisere sombre, puis un fil clair
    t = np.clip(.55 + 1.6 * fbm(P / 7 + w * .1, 4, 23), 0, 1)[:, None]
    vio, ver = AXE((.12, .010, .30)) + (AXE((.72, .16, 1.0)) - (.12, .010, .30)) * t, AXE((.010, .11, .015)) + (AXE((.40, 1.0, .12)) - (.010, .11, .015)) * t
    c = vio * (1 - s) + ver * s
    c = c * (1 - .85 * f) + AXE((1.0, 1.0, .82)) * np.exp(-((q[:, None] - .13) / .045) ** 2) * .55
    set_col(l, "peint", np.concatenate([np.clip(c, 0, 1), (.10 + .75 * t[:, 0] ** 2 * (1 - f[:, 0]))[:, None]], 1).astype(np.float32))
    o.append(l)
    r = np.random.default_rng(6)
    for i in range(16):                                     # bulles
        x, z, e = r.uniform(-28, 28), r.uniform(-28, 12), r.uniform(.8, 2.4)
        p = v.onto(v.D, [(x, 0, z)], (0, -1, 0), -1.2)[0]
        if abs(p[1]) > 2:
            c_ = "b%d" % (i % 2)
            if c_ not in M:
                gemme(c_, (.3, .1, .5) if i % 2 else (.15, .4, .05), (.85, .4, 1) if i % 2 else (.6, 1, .25), (1, .95, 1), 2.0)
            o.append(boule(p, e, c_, 3))
    o.append(lathe([(6.4, 27), (8.6, 28), (9.0, 30), (7.6, 31.6), (8.6, 33), (8.4, 35), (6.4, 36)], 40, M["etain"], cap=False))
    for i in range(3):                                      # griffes d'obsidienne qui tiennent les panses
        x = (-16, 16, 0)[i]
        z = (-15, -15, 11)[i]
        for s in (1, -1) if i < 2 else ():
            o.append(horn([(x + s * 3, -2, -35), (x + s * 13, -15, -31), (x + s * 14, -18, -20), (x + s * 9, -18.6, -10)], 3.2, .2, "obsid", 24, 10))
    o.append(tu([(-30, -4, -33), (-16, -8, -36.5), (0, -8, -33), (16, -8, -36.5), (30, -4, -33)], [1.0, 3.4, 2.6, 3.4, 1.0], 12, "obsid", 40))
    for s in (1, -1):
        o.append(horn([(s * 7, -3, 31), (s * 15, -3, 30), (s * 21, -3, 36), (s * 20, -3, 44)], 2.4, .2, "obsid", 22, 9))
    c_ = v.onto(v.D, [(0, 0, -8)], (0, -1, 0), .6)[0]
    o.append(place(lathe([(.01, 2.5), (4.4, 1.6), (6.0, 0), (5.0, -1.5)], 6, M["etain"], smooth=False), tuple(c_), (90, 0, 0)))
    TR = (((0, 0, -3), (0, 0, -14), 1.0), ((1, 0, -5), (6, 12, 0), .92))
    tr(o, *TR)
    vue(53, 29)
    p = pt((0, 0, 44), *TR)

    def av(T):
        halo(T, (-.35, -.25), .55, (.40, .05, .95), .6)
        halo(T, (.42, -.25), .55, (.10, .75, .05), .5)
        VI = teinte((.62, .20, 1.0))
        VE = teinte((.38, 1.0, .20))
        feu(T, [([p + (-.01, -.02), p + (-.07, .12), p + (.06, .24), p + (-.10, .42)], [.045, .060, .055, .006])], VI, 4, .07, .85, 2.4, .5, .35, .9)
        feu(T, [([p + (.02, -.02), p + (.09, .10), p + (-.02, .22), p + (.16, .40)], [.040, .050, .045, .006])], VE, 7, .07, .85, 2.4, .5, .35, .9)

    def ap(T):
        etincelles(T, 14, p + (0, .1), .5, (.65, .3, 1), 5, 90, .5, .005, .02, 1.6)
        etincelles(T, 14, p + (.05, .1), .5, (.4, 1, .25), 8, 80, .5, .005, .02, 1.6)
    peindre("I40", o, (.42, .30, .62), 52, (1, .97, .95), 3.2, (.62, .22, 1), 8, (.40, 1, .30), 8, (.085, .085, .11), k=1.2, expo=1.35, spp=96, vrai=True, av=av, ap=ap, detail=.8)


def i41():
    """Balise de controle : pierre trapue gravee, oeil de verre rubis cercle de laiton."""
    base(rose=((1.0, .10, .26), dict(glow=1, hi=1.9)))
    roche("pierre", (.088, .062, .076))
    roche("pierre2", (.052, .036, .048))
    laiton()
    gemme("rubis", (.20, .000, .020), (1.0, .020, .10), (1, .55, .55), 2.6, .06, .04, .5)
    v = Vol((-42, -36, -46), (42, 34, 46), .65)
    X_, Y_, Z_ = v.X, v.Y, v.Z
    f = 1 + .0085 * Z_ + .00016 * Z_ ** 2                   # taille marquee
    ax, ay = np.abs(X_ * f), np.abs(Y_ * f)
    corps = np.maximum(np.maximum(np.maximum(ax, ay) - 25, (ax + ay) * .7071 - 28.5), np.abs(Z_ + 6) - 31)
    n = bruit_v(v, 11, 2.0, 4, 4) + .9 * bruit_v(v, 3.6, 1.0, 9)
    g = v.new()
    g.D = (np.broadcast_to(corps, v.n) + n).astype(np.float32)
    g.add(box((0, 0, -38), (31, 27, 6.0), 2.5), 1.5)
    for s in (1, -1):                                       # deux cornes courtes et deux oreilles de pierre
        g.add(limb([(s * 15, 2, 20), (s * 25, 2, 30), (s * 27, 0, 43)], [9.5, 7.0, .8], 16), 3)
        g.add(limb([(s * 24, 0, -10), (s * 33, -2, -6), (s * 38, -4, 4)], [7.0, 5.0, .6], 14), 3)
    g.add(limb([(0, -8, 22), (0, -14, 31), (0, -10, 41)], [8, 5.5, .6], 14), 3)
    g.sub(ell((0, -28, -3), (18.5, 14, 17.0)), 1.5)
    for z in (-27, 21):
        g.D = np.maximum(g.D, 1.3 - np.sqrt(np.clip(np.abs(g.D) - .0, 0, 9) ** 2 + (Z_ - z) ** 2) - (np.abs(X_) > 90)).astype(np.float32)
    D = (g.D + .5 * bruit_v(v, 5, 1.0, 13)).astype(np.float32)
    o = [v.mesh(D, M["pierre"], 60000)]
    o.append(place(lathe([(15.0, -3), (18.4, -1.6), (19.6, 1.2), (18.2, 3.6), (15.6, 4.2), (13.8, 2.0)], 56, M["laiton"], cap=False), (0, -21.5, -3), (90, 0, 0)))
    for i in range(8):
        a = i * PI / 4 + PI / 8
        o.append(boule((math.cos(a) * 17.2, -25.6, -3 + math.sin(a) * 17.2), (1.7, 1.4, 1.7), "laiton", 2))
    e = boule((0, -18.5, -3), (14.8, 11.0, 14.8), "rubis", 5)
    o.append(e)
    mk("pup", (.02, .0, .004), .08, edge=0)
    o.append(boule((0, -28.6, -3), (2.5, 1.8, 9.0), "pup", 3))
    for s in (1, -1):                                       # paupieres de pierre : le regard est severe
        q = Vol((-22, -38, -8), (22, -14, 20), .5)
        o.append(None)
    o = [q for q in o if q]
    for pts, r in ([[(-22, 24), (-12, 19), (0, 22), (12, 19), (22, 24)], 1.0], [[(-20, -29), (-13, -24), (-6, -29), (0, -24), (6, -29), (13, -24), (20, -29)], 1.1]):
        o.append(tu(sur(v, D, pts, 60, .25), [.4, r, r, r, .4], 7, "rose"))
    for s in (1, -1):                                       # signes sur les flancs
        for z, l in ((8, 5), (-3, 6), (-14, 5)):
            o.append(tu(sur(v, D, [(s * 21, z + l * .5), (s * 26, z), (s * 21, z - l * .5)], 12, .25, (s * .62, -.78, 0)), [.4, 1.0, .4], 6, "rose"))
    o.append(tu(sur(v, D, [(0, 26), (0, 36)], 10, .3), [.4, 1.2, .3], 6, "rose"))
    r = np.random.default_rng(3)
    for i in range(9):                                      # eclats au pied
        a = PI + (i + .5) / 9 * PI
        s = r.uniform(6, 13)
        o.append(place(rock(60 + i, (s, s, s * .7), 13, 3, .5, .9, .02, .04, M["pierre2"]), (math.cos(a) * r.uniform(30, 40), math.sin(a) * 22, -41), tuple(r.uniform(0, 360, 3))))
    TR = (((0, 0, 3), (0, 0, 20), 1.0), ((0, 0, 0), (5, 7, 0), .93))
    tr(o, *TR)
    point(place_pts(AXE([(0., -46, -2)]), *TR)[0], (1, .10, .22), 20, 6)
    vue(51, 32, 6)
    c = pt((0, -28, -3), *TR)

    def av(T):
        rayons(T, c, (1.4, .12, .35), .55, 4, 5, 1.0)

    def ap(T):
        halo(T, c, .36, (1.6, .08, .26), .55, 1.5)
        halo(T, c + (-.07, .09), .035, (3, 2.2, 2.3), .9, 1.1)
    peindre("I41", o, (1, .22, .42), 53, (1, .93, .90), 3.6, (1, .16, .34), 8, (1, .60, .62), 6, (.12, .095, .115), k=1.35, expo=1.5, av=av, ap=ap, dc=(-.5, -.55, .72))


def i42():
    """Elixir de fer : flacon carre d'acier, liquide orange, un ecrou pour bouchon."""
    base()
    acier("cadre", (.215, .230, .270), .32, .28, 2.2, bump=.35, ao=8)
    acier("sombre", (.080, .086, .108), .38, .30, 2.6)
    gemme("orange", (.55, .050, .0), (1.0, .26, .010), (1, .74, .22), 3.0, .055, .08, .75)
    verre("vitre", (.98, .95, .90), 1.1)
    hx, hy, hz, zc = 21.0, 16.0, 24.0, -12.0
    v = Vol((-27, -22, -42), (27, 22, 24), .5)
    n = bruit_v(v, 6, .6, 4)
    P_ = box((0, 0, zc), (hx, hy, hz), 4.0)
    F = v.full(P_) + n
    ax, ay, z = np.abs(v.X), np.abs(v.Y), v.Z - zc
    fen = np.minimum(np.maximum(ax - 13.5, np.abs(z + 0) - 16.5), np.maximum(ay - 9.5, np.abs(z) - 16.5))      # fenetres en facade et sur les flancs
    coin = np.minimum(np.maximum(13.5 + 16.5 - 5.0 - ax - np.abs(z), -99), 99)
    fen = np.maximum(fen, -np.minimum(coin, 9 + 0 * coin) * 0 - 99) if False else fen
    D = np.maximum(F, -np.minimum(fen, 99))
    D = np.maximum(D, -(v.full(box((0, 0, zc), (hx - 3.0, hy - 3.0, hz - 3.0), 2.0)))).astype(np.float32)
    o = [v.mesh(D, M["cadre"], 42000)]
    li = v.full(box((0, 0, zc), (hx - 2.6, hy - 2.6, hz - 2.4), 2.0))
    niv = 4.0 + .16 * v.X + .7 * np.sin(v.X * .6)
    o.append(v.mesh(smax(li, B(v, v.Z - niv), .8).astype(np.float32), M["orange"], 16000))
    o.append(v.mesh((li - .8).astype(np.float32), M["vitre"], 6000))
    for s in (1, -1):                                       # rivets des angles, plaque du bas
        for zz in (zc + 20.2, zc - 20.2):
            for x in (-17.2, 0, 17.2):
                o.append(boule((x, s * (hy + .4), zz), (2.0, 1.5, 2.0), "sombre", 3))
            for y in (-12.4, 12.4):
                o.append(boule((s * (hx + .4), y, zz), (1.5, 2.0, 2.0), "sombre", 3))
    for x0 in (-6.6, 6.6):                                  # deux barreaux
        o.append(tu([(x0, -hy + .2, zc - 18), (x0, -hy + .2, zc + 18)], [1.5, 1.5], 10, "sombre"))
    o.append(bosse_(lathe([(13, 11), (14.5, 12.5), (13.5, 14.5), (9.6, 16), (8.4, 18), (8.4, 22), (9.8, 23)], 40, M["cadre"], cap=False), .2, 4))
    e = lathe([(6.4, 22.5), (13.0, 22.5), (15.6, 24.0), (15.6, 32.4), (13.0, 34.0), (6.4, 34.0)], 6, M["cadre"], smooth=False)
    apply_mod(e, "BEVEL", width=.8, segments=2, limit_method="ANGLE")
    o.append(bosse_(e, .2, 5))
    z = np.linspace(33, 42, 120)                            # le bout filete
    a = (z - 33) * 2.3
    o.append(lathe([(6.6, 33), (6.6, 41), (5.2, 43.4), (.01, 44)], 32, M["sombre"]))
    o.append(tu(np.stack([np.cos(a) * 6.7, np.sin(a) * 6.7, z - .8], 1), .85, 7, "cadre"))
    g = AXE((14.5, -hy - 1.4, zc - 24))                     # coulure
    o.append(tu([(16, -hy - 1.2, zc - 13), (16.4, -hy - 1.8, zc - 19), (16, -hy - 1.8, zc - 25)], [.8, 1.1, 2.0], 10, "orange", 14))
    TR = (((0, 0, 0), (0, 0, -29), 1.0), ((-1, 0, 1), (10, -14, 0), 1.0))
    tr(o, *TR)
    for x, y in ((-6, -30), (6, -30), (34, 0)):
        point(place_pts(AXE([(x, y, zc - 4.)]), *TR)[0], (1, .32, .04), 6, 4)
    vue(51, 30)
    c = pt((0, -14, zc - 2), *TR)

    def av(T):
        halo(T, c, .75, (1.0, .24, .02), .55, 1.5)

    def ap(T):
        halo(T, c, .40, (1.5, .42, .04), .38, 1.5)
        etincelles(T, 20, c, .9, FEU, 6, 90, .9, .005, .03, 1.9, .5)
    peindre("I42", o, (.60, .56, .56), 54, (1, .96, .90), 3.7, (1, .50, .16), 7, (.62, .80, 1), 7, (.115, .12, .14), k=1.25, expo=1.42, spp=80, av=av, ap=ap)


def i43():
    """Elixir de sorcellerie : boule bleu nuit, azur etoile, col d'argent."""
    base()
    argent("silver", (.440, .465, .540))
    liquide_("nebul", 1.4, .10)
    verre("vitre", (.80, .90, 1.0), 1.2)
    gemme("astre", (.02, .10, .50), (.20, .62, 1.0), (.92, .98, 1), 3.0)
    c0 = AXE((0, 0, -13.))
    v = Vol((-32, -32, -45), (32, 32, 22), .55)
    b = v.full(ell(tuple(c0), 27.0))
    niv = 2.0 + .10 * v.X + .5 * np.sin(v.X * .5)
    l = v.mesh(smax(b, B(v, v.Z - niv), .8).astype(np.float32), M["nebul"], 70000)
    P = getV(l) - c0
    w = fbm(P / 16 + 5, 3, 6)[:, None] * 13
    a = np.arctan2(P[:, 2], P[:, 0]) + .055 * np.hypot(P[:, 0], P[:, 2])
    n = np.clip(.5 + 1.7 * fbm((P + w) / 13, 5, 3), 0, 1)
    sp = .5 + .5 * np.sin(a * 2 + n * 3.5)                  # deux bras de lumiere
    q = np.clip(n * .72 + .40 * sp * n - .05, 0, 1)
    c = rampe(q, [(0, (.004, .010, .070)), (.35, (.010, .050, .32)), (.62, (.03, .30, .90)), (.85, (.32, .80, 1.0)), (1, (.92, 1.0, 1.0))])
    set_col(l, "peint", np.concatenate([np.clip(c, 0, 1), (.10 + .9 * q ** 2)[:, None]], 1).astype(np.float32))
    o = [l, lathe([(.01, -43), (12, -41.6), (22, -34), (28.4, -20), (28.9, -11), (26, 0), (18, 9), (10.5, 14), (8.0, 18)], 72, M["vitre"], cap=False)]
    o.append(bosse_(lathe([(10.6, 11), (12.6, 12), (12.8, 14), (9.4, 16.5), (8.4, 20), (8.0, 27), (8.8, 29), (12.6, 31), (13.2, 33.4), (11.0, 35), (7.0, 34.4)], 56, M["silver"], cap=False), .15, 4))
    for z, r in ((21.5, 9.2), (25.5, 9.0)):
        o.append(rond(r, .75, "silver", (0, 0, z), (0, 0, 0), seg=8))
    for i in range(6):                                      # rinceaux d'argent qui coiffent la panse
        a = i * PI / 3 + .20
        f = np.linspace(.42, 1.22, 14)
        L_ = [(math.cos(a + .30 * math.sin((k - .42) * 4)) * math.sin(k) * 29.4, math.sin(a + .30 * math.sin((k - .42) * 4)) * math.sin(k) * 29.4, c0[2] + math.cos(k) * 29.4) for k in f]
        o.append(tu(L_, [1.9, 1.7, 1.3, .9, .25], 9, "silver", 40))
        e = AXE(L_[-1])
        o.append(boule(e, 1.7, "astre", 3))
    o.append(bosse_(lathe([(8, -43.6), (15, -43), (17.5, -40.6), (16.4, -37.8), (13.6, -38.4)], 48, M["silver"], cap=False), .15, 4))
    k = C5.croissant((0, 0, 0), 7.6, 2.9, "silver", 2.6, 44)  # bouchon : un croissant qui porte une etoile
    pose([k], (0, 0, 44.5), (0, 38, 0))
    o.append(k)
    o.append(lathe([(.01, 33), (7.0, 33.4), (6.2, 36), (2.4, 37.6), (.01, 38)], 30, M["silver"]))
    o.append(place(lathe([(.01, -2.6), (2.7, 0), (.01, 3.4)], 6, M["astre"], smooth=False), (1.4, 0, 45.6)))
    TR = (((0, 0, -1), (0, 0, 0), .94), ((0, 0, -1), (9, 13, 0), 1.0))
    tr(o, *TR)
    vue(52, 28)
    c = pt(tuple(c0), *TR)
    r = np.random.default_rng(14)
    E_ = []
    while len(E_) < 17:
        p = r.uniform(-1, 1, 2)
        if np.hypot(*p) < .86 and p[1] < .42 and all(np.hypot(*(p - q)) > .22 for q in E_):
            E_.append(p)

    def av(T):
        halo(T, c, .78, (.04, .30, 1.0), .60, 1.5)

    def ap(T):
        for i, p in enumerate(E_):
            q = c + p * .50
            etoile(T, q, r.uniform(.025, .055) * (1.7 if i < 4 else 1), (1.5, 2.1, 2.8), .8, 0, .12)
        halo(T, c + (-.21, .22), .055, (2.2, 2.6, 3.0), .55, 1.4)
        halo(T, c + (.05, -.08), .30, (.10, .50, 1.6), .30, 1.6)
    peindre("I43", o, (.16, .38, 1.0), 55, (.98, .98, 1), 3.4, (.20, .45, 1), 8, (.55, .82, 1), 8, (.080, .10, .17), k=1.3, expo=1.38, spp=96, av=av, ap=ap, detail=.9)


def i44():
    """Elixir de colere : un flacon en griffe, rouge sang, herisse de cuivre."""
    base()
    laiton("cuivre", (.460, .165, .070), .32, hi=2.1)
    gemme("sang", (.16, .000, .004), (.95, .010, .012), (1, .36, .22), 2.6, .055, .06, .7)
    verre("vitre", (1.0, .86, .84), 1.2)
    acier("noir", (.070, .058, .066), .34, .32, 2.8)
    ch = [(-23, 0, 27), (-25, 0, 10), (-16, 0, -12), (6, 0, -21), (27, 0, -10), (37, 0, 11)]
    R = [8.6, 13.0, 17.0, 14.0, 8.4, .5]
    v = Vol((-46, -20, -42), (44, 20, 42), .55)
    v.add(limb(ch, R, 50, ((0, 1, 0), .88)))
    v.add(limb([(-22.5, 0, 24), (-21, 0, 38)], [8.4, 7.6], 6), 2)
    o = [v.mesh(v.D, M["vitre"], 30000)]
    niv = 17 - .10 * v.X + .7 * np.sin(v.X * .6)
    o.append(v.mesh(smax((v.D + 1.6).astype(np.float32), B(v, v.Z - niv), .8).astype(np.float32), M["sang"], 40000))
    S_ = spline(AXE(ch, float), 60)
    W_ = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 6), R)
    T_ = np.gradient(S_, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    N_ = np.stack([T_[:, 2], 0 * T_[:, 0], -T_[:, 0]], 1)   # vers l'exterieur du crochet
    for i in (17, 27, 37, 45):                              # colliers et pointes de cuivre au dos de la griffe
        c, u, w = S_[i], T_[i], W_[i]
        q = rond(w * 1.03, 1.9, "cuivre", (0, 0, 0), (0, 0, 0), n=56, seg=9)
        P = getV(q)
        e1 = N_[i]
        setV(q, c + P[:, :1] * e1 + P[:, 1:2] * AXE((0, .90, 0)) + P[:, 2:] * u * 1.7)
        o.append(q)
        s = -1 if N_[i] @ (c - (4, 0, 14)) < 0 else 1
        d = N_[i] * s
        o.append(horn([c + d * w * .90, c + d * (w + 5.0) + u * 1.0, c + d * (w + 11.5) + u * 5.5], 4.0, .15, "cuivre", 18, 10))
    t = Vol((22, -12, -14), (46, 12, 22), .45)              # la pointe ferree
    t.add(limb(ch, [r + .9 for r in R], 50, ((0, 1, 0), .88)))
    o.append(t.mesh(smax(t.D, B(t, 5 - (t.X - 27) * .75 - (t.Z + 10) * .65), .6).astype(np.float32), M["cuivre"], 7000))
    k = [bosse_(lathe([(8.6, -5), (11.2, -4), (11.8, -1.5), (9.6, .5), (8.8, 3), (10.4, 5), (12.4, 6.6), (12.0, 9), (9.0, 10)], 44, M["cuivre"], cap=False), .2, 4)]
    k.append(lathe([(.01, 7), (8.2, 8), (7.4, 12), (4.0, 14.5), (5.4, 17.5), (3.4, 21.0), (.01, 26)], 7, M["noir"], smooth=False))
    for i in range(6):
        a = i * PI / 3 + .3
        k.append(horn([(math.cos(a) * 10.6, math.sin(a) * 10.6, 7), (math.cos(a) * 15.5, math.sin(a) * 15.5, 9), (math.cos(a) * 16.5, math.sin(a) * 16.5, 16)], 2.4, .15, "cuivre", 14, 8))
    pose(k, (-21.4, 0, 31), (0, 5, 0))
    o += k
    r = np.random.default_rng(4)
    for i in range(9):
        j_ = r.integers(12, 40)
        p = S_[j_] + N_[j_] * r.uniform(-.6, .6) * W_[j_]
        if p[2] < 14:
            q = v.onto(v.D, [tuple(p)], (0, -1, 0), -1.0)[0]
            if "bul" not in M:
                gemme("bul", (.7, .05, .03), (1, .30, .18), (1, .8, .6), 1.8)
            o.append(boule(q, r.uniform(.8, 2.0), "bul", 3))
    TR = (((1, 0, -2), (0, 0, 8), .94), ((1, 0, -2), (4, -4, 0), .97))
    tr(o, *TR)
    vue(52, 30)
    c = pt((-10, 0, -14), *TR)

    def av(T):
        halo(T, c, .80, (1.0, .04, .02), .5, 1.5)

    def ap(T):
        halo(T, c, .34, (1.5, .10, .04), .25, 1.6)
        for p, r_ in (((-19, -14, 4), .035), ((-2, -15, -14), .03)):
            halo(T, pt(p, *TR), r_, (2.8, 1.9, 1.6), .7, 1.2)
        etincelles(T, 18, c, .9, FEU, 5, 80, .9, .005, .03, 1.8, .5)
    peindre("I44", o, (1, .13, .08), 56, (1, .94, .88), 3.6, (1, .20, .12), 7, (1, .62, .36), 7, (.12, .095, .10), k=1.25, expo=1.42, spp=96, vrai=True, av=av, ap=ap, detail=.9)


def i45():
    """Biscuit de route : dore, casse en deux, une lune imprimee."""
    base()
    mk("biscuit", (.560, .300, .085), .78, lo=.42, hi=1.75, edge=1.2, bump=1.6, bump_scale=.9, scale=.09, ao=7, cavity=.95, cav_col=(.10, .035, .010))
    mk("mie", (.780, .560, .270), .92, lo=.50, hi=1.3, edge=.8, bump=2.2, bump_scale=1.6, scale=.25, ao=5, cavity=.95, cav_col=(.25, .11, .035))
    v = Vol((-44, -10, -44), (44, 10, 44), .5)
    X_, Y_, Z_ = v.X, v.Y, v.Z
    r, a = np.hypot(X_, Z_), np.arctan2(Z_, X_)
    R = 38.5 + 2.0 * np.abs(np.sin(a * 11)) - 1.0
    e = 5.4 * np.sqrt(np.clip(1 - (np.clip(r - (R - 7), 0, 7) / 7) ** 2, 0, 1)) + .6 - .9 * np.exp(-((r - 30.5) / 1.1) ** 2)
    L1, L2 = np.hypot(X_ + 1, Z_), np.hypot(X_ - 8, Z_ - 3)
    lune = np.maximum(L1 - 20, 17.0 - L2)                   # l'empreinte
    e = e - 2.4 * sstep(.8, -1.4, lune) + .9 * np.exp(-((lune - 1.6) / 1.3) ** 2)
    for i in range(16):                                     # piqures sur le pourtour, trois etoiles au creux de la lune
        q = i * PI / 8 + .2
        e = e - 2.6 * np.exp(-(((X_ - math.cos(q) * 25.4) ** 2 + (Z_ - math.sin(q) * 25.4) ** 2) / 1.5) ** 1.5)
    for x, z, w in ((9, 6, 2.2), (14, -5, 1.6), (5, -5, 1.4)):
        q = np.abs(X_ - x) ** .75 + np.abs(Z_ - z) ** .75
        e = e - 2.2 * sstep(w * 1.55, w * 1.0, q)
    n = bruit_v(v, 9, 1.3, 4, 4) + .9 * np.abs(bruit_v(v, 2.6, 1.0, 8, 3))
    D = np.maximum(r - R + .4 * n, np.abs(Y_ + .4 * n) - e + .7 * n)
    f = (X_ * .90 + Z_ * .44) + 1.0 + 3.2 * np.sin(Z_ * .21 + .6) + 2.0 * np.sin(Z_ * .55 + 1) + bruit_v(v, 6, 3.6, 21, 4)      # la cassure
    L = []
    for s in (1, -1):
        g = s * f + .3
        q = [v.mesh(np.maximum(D, g).astype(np.float32), M["biscuit"], 42000), v.mesh(np.maximum(np.maximum(D + .9, g - .5), -g - 1.6).astype(np.float32), M["mie"], 12000)]
        L.append(q)
    A, Z = L
    tr(A, ((-6.5, 0, -2.0), (0, -9, 0), 1.0))
    tr(Z, ((7.0, -4, 2.0), (0, 10, 0), 1.0), ((0, 0, 0), (0, 0, 9), 1.0))
    o = A + Z
    g = np.random.default_rng(12)
    for i in range(24):                                     # miettes dans la cassure et dessous
        t = g.uniform(-1, 1)
        s = 5.4 * g.uniform(.25, 1.0) ** 1.6
        p = (t * -18 + g.normal() * 5 + 2, g.uniform(-14, 4), t * 38 + g.normal() * 3) if i < 14 else (g.uniform(-30, 34), g.uniform(-10, 4), -40 + g.normal() * 4)
        o.append(place(rock(200 + i, (s, s * .8, s * .9), 11, 3, .5, .9, .05, .08, M["mie" if i % 3 else "biscuit"]), p, tuple(g.uniform(0, 360, 3))))
    tr(o, ((0, 0, 0), (9, 0, -13), .98), ((0, 0, 1), (0, -6, 0), 1))
    vue(51, 30)

    def av(T):
        halo(T, (0, .02), .80, (.10, .20, .70), .40, 1.6)
    peindre("I45", o, (.24, .36, .85), 57, (1, .93, .80), 3.9, (.42, .58, 1), 7, (1, .72, .36), 6, (.115, .11, .13), k=1.25, expo=1.40, av=av, detail=1.25, dc=(-.62, -.50, .66))


# ================================================================== 46 a 52
def i46():
    """Montre arretee : boitier fendu, aiguilles figees, le sable d'or reste suspendu."""
    base(or_=((1.0, .62, .16), dict(rough=.35, metal=.6, emis=.30, lo=.55, hi=1.5, ao=3)))
    laiton("gold", (.500, .285, .080), .28)
    mk("ivoire", (.560, .520, .420), .45, lo=.55, hi=1.35, edge=.8, bump=.3, bump_scale=.8, ao=8, cavity=.95, cav_col=(.10, .06, .04))
    acier("noir", (.030, .034, .052), .30, .4, 3.0)
    mk("vide", (.020, .014, .012), .9, edge=.1)
    v = Vol((-37, -10, -37), (37, 9, 37), .5)
    r = np.hypot(v.X, v.Z)
    n = bruit_v(v, 7, .5, 3)
    f = v.X * .94 - v.Z * .34 - 7.5 + 2.6 * np.sin(v.Z * .27 + .4) + 1.6 * np.sin(v.Z * .73) + bruit_v(v, 5, 2.0, 9)      # la fente
    e = np.interp(r, [0, 25, 26, 28, 30, 33, 35, 36], [0, 0, 1.0, 4.0, 5.2, 4.6, 2.0, -4])
    B_ = np.maximum(np.maximum(r - 35 - .3 * np.cos(np.arctan2(v.Z, v.X) * 60), 25.6 - r), np.abs(v.Y) - e - 1.2) + .4 * n
    C_ = np.maximum(r - 27, np.abs(v.Y + .6) - 1.3) + .12 * n
    A, Z = [], []
    for s, L in ((1, A), (-1, Z)):
        L.append(v.mesh(np.maximum(B_, s * f + .5).astype(np.float32), M["gold"], 26000))
        L.append(v.mesh(np.maximum(C_, s * f + .5).astype(np.float32), M["ivoire"], 14000))
    def cote(q):                                            # chaque piece du cadran suit sa moitie
        c = getV(q).mean(0)
        (Z if c[0] * .94 - c[2] * .34 - 7.5 + 2.6 * math.sin(c[2] * .27 + .4) + 1.6 * math.sin(c[2] * .73) > 0 else A).append(q)
    for i in range(60):
        a = i * PI / 30
        l, w = (4.6, 1.05) if i % 15 == 0 else (3.0, .75) if i % 5 == 0 else (1.2, .28)
        if i % 5 == 0:
            q = relief([(-w, -l * .5), (w * 1.0, -l * .5), (w * .35, l * .5), (-w * .35, l * .5)], .5, "noir", 1.0, .25, faces=300, base_=.3)
            place(q, (0, 0, 0), (0, 0, 0), (1, 1, -1 if i % 15 else 1))
            q.data.flip_normals() if i % 15 else None
            place(q, (0, 0, 21.4), (0, 0, 0))
        else:
            q = tu([(0, 0, 22.4), (0, 0, 22.4 + l)], w, 5, "noir")
        cote(place(q, (0, -2.1, 0), (0, math.degrees(a), 0)))
    for a0 in range(0, 360, 12):
        cote(rond(25.0, .28, "noir", (0, -2.0, 0), a0=a0, a1=a0 + 12.5, n=5, seg=5))
    H_ = []
    for a, l, w in ((-52, 13.5, 2.0), (38, 20.5, 1.45)):    # les deux aiguilles, a jour
        q = relief([(-.6, -4), (.6, -4), (.7, l * .42), (w, l * .58), (.5, l * .72), (0, l), (-.5, l * .72), (-w, l * .58), (-.7, l * .42)], .7, "noir", 1.0, .25, faces=1500, base_=.5)
        H_.append(place(q, (0, -3.0 - (a > 0) * .8, 0), (0, a, 0)))
    H_.append(tu([(5, -4.6, 7), (0, -4.6, 0), (-13, -4.6, -18)], [.3, .4, .25], 6, "gold"))
    H_.append(place(lathe([(2.4, 0), (2.2, 2.6), (.01, 3.2)], 20, M["gold"]), (0, -2.4, 0), (90, 0, 0)))
    A += H_
    fd = place(lathe([(.01, 0), (34, 0), (34, 1), (.01, 1)], 48, M["vide"]), (0, 4.4, 0), (90, 0, 0))
    k = [bosse_(lathe([(4.0, 34), (5.6, 36), (4.4, 38), (6.8, 39.4), (6.8, 44.6), (5.0, 46.4), (.01, 47)], 32, M["gold"]), .15, 4)]
    for i in range(20):
        a = i * PI / 10
        k.append(tu([(math.cos(a) * 6.8, math.sin(a) * 6.8, 39.8), (math.cos(a) * 6.8, math.sin(a) * 6.8, 44.2)], .62, 6, "gold"))
    k.append(rond(8.0, 1.5, "gold", (0, 0, 49.5), n=50, seg=10))
    A += k
    A += chaine([(0, 0, 57), (-14, 3, 60), (-30, 6, 52), (-42, 8, 34), (-50, 10, 10)], 2.7, 1.05, "gold", 3)
    tr(Z, ((3.2, -1.2, -1.6), (3, 7, 6), 1.0))
    g = np.random.default_rng(5)
    S_ = spline(AXE([(9, 0, 4), (12, -9, -12), (27, -16, -33), (44, -14, -30), (52, -8, -4), (45, -4, 26), (30, -2, 44)], float), 300)
    q = g.random(620) ** .85
    P = S_[(q * 299).astype(int)] + g.normal(size=(620, 3)) * (1.1 + 3.6 * q[:, None])
    gr = grains(P, .30 + .85 * g.random(620) ** 4 + .12, "or_", 4)
    TR = (((-4, 0, -6), (0, 0, 0), .86), ((0, 0, -1), (8, 13, 14), 1.0))
    o = A + Z + [fd, gr]
    tr(o, *TR)
    point(place_pts(AXE([(9., 2, 0)]), *TR)[0], (1, .55, .12), 10, 3)
    vue(52, 30)
    Q = proj(place_pts(S_, *TR))

    def ap(T):
        c = pt((10, -3, 0), *TR)
        halo(T, c, .30, (1.4, .72, .16), .45, 1.5)
        for i in range(10, 300, 24):
            halo(T, Q[i], .11, (1.1, .55, .10), .30, 1.4)
        for i, j_ in enumerate((70, 128, 190, 250)):
            etoile(T, Q[j_] + g.normal(size=2) * .02, .05, (2.4, 1.7, .7), .8, 0, .12)
    peindre("I46", o, (.10, .62, .66), 58, (1, .95, .85), 3.7, (.20, .85, .90), 7, (1, .72, .34), 6, (.10, .12, .13), k=1.25, expo=1.42, ap=ap, foyer=(.1, 0))


def feuille(a, d, l, w, mat, y=0.0, plie=.2):
    """Feuille simple, pliee sur sa nervure."""
    a, d = np.asarray(a, float), np.asarray(d, float) / np.linalg.norm(d)
    m = AXE((-d[1], d[0]))
    n, V = 14, []
    for i in range(n):
        t = i / (n - 1)
        q = w * math.sin(PI * min(1, t * .92 + .06)) ** .8 * (1 - t ** 4) + .02
        c = a + d * l * t + m * l * .12 * math.sin(t * PI)
        for s in (-1, -.5, 0, .5, 1):
            p = c + m * q * s
            V.append((p[0], y - abs(s) * q * plie * 2 - .5 * math.sin(t * 9) * abs(s), p[1]))
    F = [(i * 5 + k, i * 5 + k + 1, i * 5 + k + 6, i * 5 + k + 5) for i in range(n - 1) for k in range(4)]
    o = mesh("feuille", V, F, M[mat])
    apply_mod(o, "SOLIDIFY", thickness=.6, offset=0)
    apply_mod(o, "SUBSURF", levels=1, render_levels=1)
    return o


def i47():
    """OEillet de guet : un piquet de bois vert, un oeil de verre emeraude."""
    base(rune=((.22, 1.0, .30), dict(glow=1, hi=1.8)), feuil=((.070, .230, .045), dict(rough=.6, lo=.35, hi=2.4, edge=1.4)), corde=((.340, .270, .130), dict(rough=.9)))
    mk("ecorce", (.070, .044, .018), .8, lo=.26, hi=2.3, edge=1.5, streak=(1, 1, .16), bump=1.1, bump_scale=.6, scale=.10, cavity=.98, ao=9)
    gemme("emer", (.002, .16, .030), (.030, .85, .16), (.72, 1, .62), 2.5, .07, .04, .55)
    mk("pup", (.002, .012, .004), .08, edge=0)
    zc = 20.0
    o = [racine([(0, 0, 8), (1.5, 0, -10), (-1.5, 0, -30), (1, 0, -56)], 9.6, .6, 3, "ecorce", 90, 1.4)]
    r = np.random.default_rng(5)
    for i in range(5):                                      # les doigts de bois qui serrent l'oeil : la face reste libre
        a = math.radians((-28, 24, 90, 156, 208)[i])
        c, s = math.cos(a), math.sin(a)
        h = (13, 18, 20, 16, 15)[i]
        o.append(racine([(c * 4, s * 4, -6), (c * 15, s * 15, 4), (c * 20.5, s * 20.5, zc - 1), (c * 15, s * 15, zc + h * .85), (c * 8 + r.normal() * 2, s * 8, zc + h + 6)], 5.0, .3, 7 + i * 3, "ecorce", 60, 1.6))
    e = boule((0, -1.5, zc), 18.0, "emer", 5)
    o.append(e)
    o.append(boule((0, -16.6, zc), (3.4, 3.4, 11.0), "pup", 4))
    o.append(rond(10.5, .8, "rune", (0, -16.0, zc), n=60, seg=8))
    for q in range(5):                                      # corde
        o.append(rond(9.0 - q * .12, 1.25, "corde", (0, 0, 1.0 - q * 2.3), (4 * math.sin(q * 2), 0, 0), n=44, seg=8))
    o.append(tu([(7, -6, -4), (12, -9, -12), (10, -9, -22), (13, -9, -28)], [1.1, 1.1, 1.0, .5], 8, "corde", 26))
    for z, l in ((-18, 4.2), (-28, 3.6)):                   # signes tailles dans le bois
        o.append(tu([(-l, -7.4, z + 3), (0, -8.8, z - 1), (l, -7.2, z + 3)], [.4, 1.15, .4], 6, "rune", 14))
    for p, d, l, w, y in (((-7, -2), (-1, .10), 21, 6.0, -8), ((-6, -7), (-.9, -.55), 17, 5.2, -9), ((8, -3), (1, .30), 20, 5.8, -8), ((6, 2), (.75, -.75), 15, 4.6, -10)):
        o.append(feuille(p, d, l, w, "feuil", y))
    TR = (((0, 0, 3), (0, 0, 6), 1.06), ((-2, 0, -2), (3, 17, 0), .95))
    tr(o, *TR)
    point(place_pts(AXE([(0., -34, zc)]), *TR)[0], (.20, 1, .30), 12, 5)
    vue(53, 30)
    c = pt((0, -10, zc), *TR)

    def av(T):
        rayons(T, c, (.25, 1.3, .30), .55, 5, 5, .9)
        halo(T, c, .60, (.06, .70, .12), .5, 1.5)

    def ap(T):
        halo(T, c, .30, (.20, 1.4, .30), .42, 1.5)
        halo(T, c + (-.09, .10), .04, (2.2, 3.0, 2.2), .9, 1.2)
        for i in range(12):
            p = c + r.normal(size=2) * (.45, .40)
            halo(T, p, r.uniform(.008, .016), (1.0, 2.6, .9), 1.2, 1.5)
    peindre("I47", o, (.24, .85, .30), 59, (1, .97, .86), 3.6, (.28, 1, .40), 7, (.75, 1, .55), 6, (.105, .13, .105), k=1.25, expo=1.45, av=av, ap=ap)


def i48():
    """Lentille de verite : verre rouge cercle de laiton, son rayon balaie."""
    base()
    laiton()
    acier("noir", (.060, .052, .058), .36, .32, 2.8)
    gemme("lent", (.26, .000, .004), (1.0, .040, .018), (1, .62, .34), 2.4, .035, .04, .45)
    o = [place(lathe([(22.5, -5), (26.5, -5.6), (28.6, -3.4), (28.2, 0), (29.4, 2.4), (27.6, 5.0), (24.2, 5.6), (22.2, 3.6)], 90, M["laiton"], cap=False), (0, 0, 0), (90, 0, 0))]
    bosse_(o[0], .25, 5)
    for i in range(24):                                     # couronne crantee
        a = i * PI / 12
        q = block(3.4, 6.0, 4.2, 5 + i % 4, M["laiton"], 5, .4)
        o.append(place(place(q, (0, 0, 27.6)), (0, 0, 0), (0, math.degrees(a), 0)))
    for i in range(8):
        a = i * PI / 4 + .2
        o.append(boule((math.cos(a) * 25.6, -5.4, math.sin(a) * 25.6), (1.6, 1.3, 1.6), "noir", 2))
    o.append(boule((0, 0, 0), (23.2, 7.0, 23.2), "lent", 5))
    for R, y in ((17.5, -4.8), (9.0, -6.6)):                # cercles graves dans le verre
        o.append(rond(R, .42, "lent", (0, y, 0), n=80, seg=6))
    for i in range(4):                                      # mire de laiton
        a = i * PI / 2 + PI / 4
        o.append(tu([(math.cos(a) * 24, -4.5, math.sin(a) * 24), (math.cos(a) * 19, -6.0, math.sin(a) * 19), (math.cos(a) * 14, -6.6, math.sin(a) * 14)], [1.7, 1.2, .15], 7, "laiton", 12))
    k = [bosse_(lathe([(5.4, 27), (7.6, 28.6), (5.0, 31), (4.4, 34), (6.6, 36), (6.6, 39.4), (4.0, 41), (.01, 41.4)], 30, M["laiton"]), .2, 4), rond(7.4, 1.7, "laiton", (0, 0, 47.5), (90, 0, 40), n=50, seg=10)]
    o += k
    o += chaine([(0, 0, 55), (-8, 2, 60), (-20, 4, 62), (-34, 6, 60)], 2.6, 1.0, "laiton", 4)
    TR = (((0, 0, 0), (0, 0, 30), 1.0), ((-11, 0, 4), (12, -30, 0), .84))
    tr(o, *TR)
    point(place_pts(AXE([(0., 16, 0)]), *TR)[0], (1, .12, .05), 22, 5)
    point(place_pts(AXE([(0., -26, 0)]), *TR)[0], (1, .14, .06), 8, 5)
    vue(52, 32)
    c = pt((0, -4, 0), *TR)
    d0 = -34

    def rayon(T, d, ouv, l, k_, coul, seed):
        a = np.degrees(np.arctan2(Y - c[1], X - c[0]))
        q = np.hypot(X - c[0], Y - c[1])
        t = (a - d + 180) % 360 - 180
        w = ouv * (1 + .10 * bruit(X * 3, Y * 3, 3, seed))
        m = sstep(w, w * .80, np.abs(t)) * (.62 + .60 * np.exp(-((np.abs(t) - w * .88) / 1.3) ** 2)) * np.exp(-(q / l) ** 1.7) * sstep(.05, .30, q)
        T.ajoute(m * (.70 + .7 * np.clip(.5 + bruit(t * .13, q * 1.2, 4, seed) * 1.5, 0, 1)) * k_, coul)

    def av(T):
        rayon(T, d0 + 50, 11, 1.1, .22, (1.2, .07, .03), 4)
        rayon(T, d0 + 25, 12, 1.2, .40, (1.3, .09, .04), 5)
        rayon(T, d0, 14, 1.5, 1.0, (1.8, .20, .07), 6)
        arc(T, c, .86, d0 + 62, d0 - 12, .05, (1, .22, .08), 1, 0, 3, .7, .7, .6)

    def ap(T):
        rayon(T, d0, 13, 1.5, .28, (1.8, .24, .08), 6)
        halo(T, c, .30, (1.6, .16, .05), .40, 1.5)
        halo(T, c + (-.10, .13), .045, (3, 2.2, 1.9), .8, 1.2)
        etincelles(T, 30, c, 1.2, (1, .30, .10), 5, d0, .22, .0055, .03, 2.0, .35)
    peindre("I48", o, (1, .20, .12), 60, (1, .95, .86), 3.6, (1, .56, .24), 7, (1, .30, .20), 7, (.115, .095, .10), k=1.15, expo=1.42, av=av, ap=ap, foyer=(.2, -.15))


def i49():
    """Longue-vue bleue deployee, une lueur froide au bout."""
    base()
    laiton("laiton", (.500, .320, .115), .30)
    cuir("bleu", (.030, .105, .290), hi=2.4, bump=.5)
    acier("noir", (.050, .058, .082), .34, .32, 2.8)
    gemme("glace", (.02, .20, .50), (.18, .72, 1.0), (.94, 1.0, 1), 3.4, .06, .04, .5)
    pr = lambda L, m: bosse_(lathe(L, 64, M[m], cap=False), .18, 5)
    o = [pr([(7.6, -52), (9.6, -51), (9.8, -48.6), (7.2, -46.4), (6.4, -44), (6.4, -40), (8.0, -39)], "noir")]
    o.append(boule((0, 0, -51), (6.6, 6.6, 1.6), "noir", 3))
    for z0, z1, r in ((-40, -17, 6.4), (-17, 9, 9.4), (9, 40, 12.8)):
        o.append(lathe([(r * .9, z0), (r, z0 + .6), (r, z1 - .6), (r * .9, z1)], 64, M["bleu"], cap=False))
        for z, h in ((z0 + 1.6, 1.5), (z1 - 2.2, 2.4)):
            o.append(pr([(r * .98, z - h), (r * 1.11, z - h * .8), (r * 1.13, z - h * .2), (r * 1.05, z), (r * 1.13, z + h * .2), (r * 1.11, z + h * .8), (r * .98, z + h)], "laiton"))
        a = np.linspace(0, 2 * PI, 3)[:2] + .9              # la couture du cuir
        for q in np.arange(z0 + 5, z1 - 5.5, 2.2):
            o.append(tu([(math.cos(-1.9) * (r + .1), math.sin(-1.9) * (r + .1), q), (math.cos(-1.9) * (r + .1), math.sin(-1.9) * (r + .1), q + 1.3)], .42, 5, "laiton"))
    o.append(pr([(12.0, 38), (15.6, 39.4), (16.6, 42), (15.4, 44), (16.8, 46), (17.6, 50.5), (16.2, 53), (13.8, 53.4), (13.0, 50), (12.8, 44)], "laiton"))
    for i in range(8):                                      # perles au pavillon
        a = i * PI / 4 + .2
        o.append(boule((math.cos(a) * 16.4, math.sin(a) * 16.4, 48), 1.7, "glace" if i % 2 == 0 else "laiton", 3))
    o.append(boule((0, 0, 47.5), (13.2, 13.2, 4.2), "glace", 5))
    o.append(rond(14.2, 1.1, "laiton", (0, 0, -6), (0, 0, 0), n=60, seg=9)) if False else None
    b = [tu([(-9.6, -4, -4), (-17, -8, -10), (-19, -9, -22), (-13, -7, -34), (-6.6, -3, -38)], [1.2] * 5, 8, "noir", 40)]      # dragonne
    o = [q for q in o + b if q]
    TR = (((0, 0, -2), (0, 0, 20), .95), ((0, 0, 0), (27, 0, 0), 1.0), ((0, 0, 0), (0, 46, 0), 1.0))
    tr(o, *TR)
    vue(52, 34)
    c = pt((0, 0, 52), *TR)
    u = AXE((math.sin(math.radians(47)), math.cos(math.radians(47))))

    def av(T):
        halo(T, c, .45, (.10, .60, 1.3), .55, 1.5)

    def ap(T):
        halo(T, c, .16, (.35, 1.2, 1.9), .45, 1.5)
        etoile(T, c + (-.03, .06), .22, (1.0, 1.9, 2.6), .9, 20, .06)
        r = np.random.default_rng(3)
        for i in range(14):                                 # la nuit qu'elle regarde
            halo(T, (r.uniform(-.95, .95), r.uniform(-.2, .95)), r.uniform(.006, .013), (1.2, 1.9, 2.7), r.uniform(.4, 1.1), 1.4)
    peindre("I49", o, (.20, .52, 1), 61, (1, .96, .88), 3.5, (.30, .60, 1), 7, (.50, .88, 1), 8, (.095, .115, .155), k=1.3, expo=1.42, av=av, ap=ap, foyer=(.2, .25))


def signe(k, s, r, mat):
    """Signes inventes, en traits anguleux (plan XY)."""
    F = ([[(0, -1), (0, 1)], [(-.62, .55), (0, .0), (.62, .55)], [(-.34, -.62), (.34, -.62)]],
         [[(-.45, 1), (.40, .30), (-.40, -.25), (.45, -1)], [(-.62, .1), (-.25, -.75)]],
         [[(-.60, -.95), (0, .15), (.60, -.95)], [(0, .15), (0, 1)], [(-.45, .72), (.45, .72)]],
         [[(-.55, .95), (-.55, -.35), (0, -1), (.55, -.35), (.55, .25)], [(0, .75), (0, -.25)]])[k % 4]
    o = []
    for L in F:
        P = AXE([(x * s, y * s, 0) for x, y in L], float)
        for a, b in zip(P, P[1:]):
            o.append(tu([a, (a + b) / 2, b], [r * .9, r, r * .9], 7, mat))
        o += [boule(p, r * .95, mat, 2) for p in P[1:-1]]
    return o


def i50():
    """Sceau sombre : lourde bague noire, pierre violette, runes qui s'allument."""
    base(rune=((.80, .20, 1.0), dict(glow=1, hi=1.8)))
    acier("noir", (.018, .015, .025), .30, .34, 3.6, edge=2.8, bump=.35, ao=9)
    acier("noir2", (.036, .031, .048), .30, .34, 3.0, edge=2.6)
    gemme("viol", (.055, .002, .13), (.52, .050, 1.0), (.98, .66, 1), 2.5, .06, .04, .55)
    R = 27.0
    a = lathe([(R - 4.6, -8.4), (R - 1, -9.8), (R + .6, -8.6), (R, -7.0), (R, 7.0), (R + .6, 8.6), (R - 1, 9.8), (R - 4.6, 8.4), (R - 5.2, 0), (R - 4.6, -8.4)], 180, M["noir"], cap=False)
    P = getV(a)
    t = np.arctan2(P[:, 0], -P[:, 1])                       # 0 : devant, sous le chaton
    e = np.exp(-(t / .60) ** 2)
    P[:, 2] *= .86 + .62 * e
    P[:, :2] *= (1 + (np.hypot(P[:, 0], P[:, 1]) > R - 2) * .13 * e)[:, None]
    setV(a, P)
    o = [bosse_(a, .5, 7, 3)]
    for i, q in enumerate((-2.62, -2.12, -1.62, -1.14, .92, 1.27, 1.62, 1.97)):       # runes sur le tour
        for k in signe((0, 1, 2, 3, 0, 1, 2, 3)[i], 3.6, .62, "rune"):
            V_ = getV(k)
            r = R * (1 + .13 * math.exp(-(q / .60) ** 2)) + .25 + V_[:, 2] * .6
            w = q + V_[:, 0] / R
            setV(k, np.stack([np.sin(w) * r, -np.cos(w) * r, V_[:, 1]], 1))
            o.append(k)
    c = [lathe([(11, -7), (15.5, -3.5), (17.4, .5), (17.0, 3.0), (13.8, 4.0), (12.6, 1.0)], 6, M["noir2"], cap=False, smooth=False)]
    apply_mod(c[0], "BEVEL", width=.9, segments=2, limit_method="ANGLE")
    g = lathe([(.01, -2), (13.6, 1.5), (14.0, 3.6), (9.0, 8.4), (.01, 9.2)], 6, M["viol"], smooth=False)
    c.append(g)
    for i in range(6):                                      # crocs qui tiennent la pierre
        q = i * PI / 3
        x, y = math.cos(q), math.sin(q)
        c.append(horn([(x * 16.0, y * 16.0, -4), (x * 19.4, y * 19.4, 2.5), (x * 16.8, y * 16.8, 8.0), (x * 11.0, y * 11.0, 10.0)], 3.0, .2, "noir", 20, 9))
    for i in range(3):
        q = i * 2 * PI / 3 + PI / 2
        c.append(horn([(math.cos(q) * 14, math.sin(q) * 14, 0), (math.cos(q) * 24, math.sin(q) * 24, -1), (math.cos(q) * 29, math.sin(q) * 29, -5)], 2.8, .2, "noir2", 18, 8)) if i > 5 else None
    c = [q for q in c if q]
    pose(c, (0, -R - 3.2, 0), (90, 0, 0), 1.0)
    o += c
    TR = (((0, 6, 0), (0, 0, -42), 1.20), ((3, 0, 0), (0, 12, 0), 1.0))
    tr(o, *TR)
    p = place_pts(AXE([(0., -R - 24, 6)]), *TR)[0]
    point(p, (.60, .12, 1), 16, 5)
    point(place_pts(AXE([(0., 0, 0)]), *TR)[0], (.60, .14, 1), 26, 6)
    vue(51, 34, 27)
    G = pt((0, -R - 10, 0), *TR)

    def av(T):
        halo(T, (0, .1), .75, (.32, .05, .90), .5, 1.6)

    def ap(T):
        halo(T, G, .30, (1.0, .22, 1.9), .50, 1.5)
        halo(T, G + (-.06, .07), .04, (2.6, 2.0, 3.0), .9, 1.2)
        for q in (.92, 1.27, 1.62):
            halo(T, pt((math.sin(q) * R, -math.cos(q) * R, 0), *TR), .13, (1.0, .22, 1.7), .50, 1.4)
        etincelles(T, 22, (0, 0), .95, (.75, .30, 1), 6, 90, .8, .005, .03, 1.9, .4)
    peindre("I50", o, (.55, .18, .95), 62, (1, .95, .95), 3.9, (.62, .22, 1), 9, (.62, .66, 1), 8, (.11, .10, .145), k=1.3, expo=1.55, av=av, ap=ap)


def larme(H_, R, n=60, m=1.6):
    """Profil d'une larme, pointe en haut."""
    f = np.linspace(PI, 0, n)
    return [(max(.01, R * 1.42 * math.sin(q) * math.sin(q / 2) ** m), H_ * math.cos(q)) for q in f]


def i51():
    """Larme de la deesse : une grande larme bleue sertie d'or, qui goutte."""
    base()
    laiton("gold", (.560, .330, .090), .26)
    gemme("eau", (.002, .035, .26), (.020, .30, 1.0), (.72, .96, 1), 2.3, .040, .04, .60)
    L_ = larme(33, 22.5)
    la = lathe(L_, 80, M["eau"])
    o = [bosse_(la, .5, 14, 3)]
    rr = lambda z: float(np.interp(z, [q[1] for q in L_], [q[0] for q in L_]))
    for i in range(6):                                      # feuilles d'or qui descendent de la pointe
        a = i * PI / 3 - PI / 2
        z = np.linspace(31, 2 if i % 2 == 0 else 10, 22)
        w = .55 * np.sin(np.linspace(0, 2.4, 22))
        P = np.stack([np.cos(a + w) * AXE([rr(q) + .9 for q in z]), np.sin(a + w) * AXE([rr(q) + .9 for q in z]), z], 1)
        o.append(tu(P, [2.6, 2.4, 2.1, 1.5, .2], 9, "gold"))
        o.append(boule(P[-1], 1.4, "gold", 2))
    b = []
    for s in (1, -1):                                       # berceau : deux ailes qui embrassent la larme
        P = [(s * 3.5, -12, -30), (s * 15, -13.0, -28), (s * 27, -8, -16), (s * 31.5, -3, 1), (s * 27, 0, 17), (s * 20, 0, 22)]
        b.append(tu(P, [1.8, 3.6, 4.2, 3.4, 2.2, .3], 12, "gold", 60))
        for t, l, e in ((.42, 13, -10), (.56, 13, 12), (.70, 11, 32)):
            c = spline(AXE(P, float), 60)[int(t * 59)]
            d = AXE((s * math.cos(math.radians(e)), 0, math.sin(math.radians(e))))
            b.append(horn([c, c + d * l * .55 + (0, 0, 1.0), c + d * l + (0, 0, 5)], 2.6, .15, "gold", 16, 9))
        b.append(boule((s * 28.0, -10.0, -13), 2.6, "eau", 3))
        b.append(tu([(s * 24, -9, 8), (s * 17, -16, 3), (s * 14, -18, -5), (s * 18, -17.5, -11)], [1.8, 1.6, 1.2, .2], 8, "gold", 24))
    o += b
    o.append(boule((0, -13.6, -30.5), (3.4, 3.0, 3.4), "gold", 3))
    k = [bosse_(lathe([(.01, 26), (5.0, 27), (5.6, 30), (3.6, 33), (4.6, 35.5), (3.0, 38), (.01, 38.6)], 24, M["gold"]), .1, 4), rond(4.8, 1.3, "gold", (0, 0, 42.4), n=40, seg=9)]
    o += k
    for s in (1, -1):
        o += chaine([(s * 1, 0, 47), (s * 12, 3, 53), (s * 26, 6, 54), (s * 44, 8, 50)], 2.2, .85, "gold", 4)
    g = lathe(larme(6.4, 3.9), 26, M["eau"])
    o.append(place(g, (0, -6, -45.5)))
    TR = (((0, 0, 1), (0, 0, 12), 1.0), ((0, 0, 0), (5, 11, 0), .97))
    tr(o, *TR)
    point(place_pts(AXE([(0., -40, -6)]), *TR)[0], (.12, .45, 1), 10, 6)
    vue(53, 30)
    c, d, e = pt((0, -8, -10), *TR), pt((0, -6, -45), *TR), pt((0, -6, -34), *TR)

    def av(T):
        halo(T, c + (0, .1), .80, (.05, .34, 1.1), .60, 1.5)
        rayons(T, c, (.25, .75, 1.6), .5, 8, 5, 1.0)

    def ap(T):
        halo(T, c + (.03, -.02), .26, (.16, .75, 1.9), .42, 1.6)
        halo(T, c + (-.13, .13), .05, (2.4, 2.8, 3.0), .75, 1.3)
        filet_(T, [e, (e + d) / 2, d], [.012, .006, .012], (.8, 1.8, 2.6), .9)
        halo(T, d, .12, (.3, 1.0, 1.9), .75, 1.4)
        r = np.random.default_rng(5)
        for i in range(12):
            halo(T, r.uniform(-.9, .9, 2), r.uniform(.006, .013), (1.0, 1.9, 2.7), r.uniform(.5, 1.1), 1.4)
    peindre("I51", o, (.12, .46, 1), 63, (1, .97, .92), 3.5, (.20, .52, 1), 8, (.50, .85, 1), 8, (.085, .11, .17), k=1.3, expo=1.38, av=av, ap=ap, spp=80)


def epi(base_, d, l, mat, tige, seed=0, y=0.0, n=9, L=26):
    """Epi de ble : tige, grains en chevron, barbes."""
    g = np.random.default_rng(seed)
    b, d = np.asarray(base_, float), np.asarray(d, float) / np.linalg.norm(d)
    m = AXE((-d[1], d[0]))
    q = lambda t, s=0.0: (lambda p: (p[0], y, p[1]))(b + d * t + m * (l * .10 * math.sin(t / l * 2.2) + s))
    o = [tu([q(0), q(l * .4), q(l * .75), q(l)], [1.15, 1.0, .85, .6], 8, tige, 30)]
    for i in range(n):
        t = l - L * .30 + L * i / n
        for s in (1, -1, 0):
            c = AXE(q(t + (0 if s else 1.4), s * 2.3)) + (0, -2.4 if s == 0 else 0, 0)
            a = math.degrees(math.atan2(d[0], d[1])) - s * 24
            k = boule((0, 0, 0), (1.75, 1.6, 3.5), mat, 3)
            o.append(place(k, tuple(c), (0, a, 0)))
            u = AXE((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
            if s or i == n - 1:
                o.append(tu([c + u * 2.4, c + u * 7, c + u * (11 + g.uniform(0, 5)) + (g.normal(), g.normal(), 0)], [.34, .24, .05], 5, mat, 8))
    return o


def i52():
    """Faucille du glaneur : petit fer courbe, manche entoure de paille, epis coupes."""
    base(ble=((.640, .400, .095), dict(rough=.65, lo=.45, hi=1.7, edge=1.3)), paille=((.560, .400, .140), dict(rough=.8, lo=.45, hi=1.6)), tige=((.240, .200, .055), dict(rough=.8, hi=1.5)))
    acier("lam", (.235, .245, .275), .32, .30, 2.1, edge=2.4, bump=.45, streak=(1, 1, .4))
    acier("fer", (.095, .092, .100), .44, .30, 2.6)
    bois("wood", (.120, .066, .032))
    ch = [(0, 6), (-13, 17), (-19, 35), (-8, 53), (14, 58), (34, 48), (46, 28)]
    L, P, N, a, b = lamx(ch, [2.6, 4.4, 6.0, 7.2, 7.0, 5.0, .1], [2.6, 3.0, 3.6, 4.0, 3.6, 2.4, .1], [2.5, 2.2, 1.8, 1.2, .1], "lam", 90, True, ((.34, 1, .16, .012), (.47, 1, .24, .014), (.60, 1, .14, .010), (.72, 1, .20, .012)))
    o = [L]
    o.append(H.limb([(0, 0, 9), (.5, 0, -10), (-.5, 0, -26), (1, 0, -40)], [3.4, 3.6, 3.9, 4.4], "wood", 16, 50, .4))
    o.append(bosse_(lathe([(3.4, 3), (5.0, 4), (5.0, 9), (3.6, 11.5), (2.6, 13)], 24, M["fer"], cap=False), .2, 4))
    o.append(bosse_(lathe([(.01, -45), (4.8, -43.5), (6.0, -40), (4.6, -37)], 24, M["wood"]), .3, 4))
    g = np.random.default_rng(3)
    zz = np.linspace(-33, 1, 160)
    o.append(tube(np.stack([0 * zz, 0 * zz, zz], 1), 4.7 + .5 * np.abs(np.sin(zz * 1.35)), 18, M["paille"]))
    for i in range(34):                                     # brins qui s'enroulent, et bouts qui depassent
        z0, a0, l = g.uniform(-33, -2), g.uniform(0, 2 * PI), g.uniform(3, 9)
        t = np.linspace(0, 1, 16)
        r = 5.15 + g.uniform(0, .5)
        o.append(tu(np.stack([np.cos(a0 + t * l * .5) * r, np.sin(a0 + t * l * .5) * r, z0 + t * l * .32], 1), [.25, .48, .48, .25], 5, "paille"))
    for i in range(20):
        a0, s = g.uniform(0, 2 * PI), (1 if i % 2 else -1)
        z0 = 1 if s > 0 else -33
        c = AXE((math.cos(a0), math.sin(a0), 0))
        o.append(tu([c * 4.6 + (0, 0, z0 - s * 3), c * 6.4 + (0, 0, z0 + s * 2), c * g.uniform(8, 13) + (0, 0, z0 + s * g.uniform(4, 9))], [.5, .45, .12], 5, "paille", 9))
    E = []
    for i, (x, z, dx, l, y) in enumerate(((16, -46, -.10, 78, 13), (18, -47, .06, 74, 9), (20, -48, .22, 76, 12), (22, -47, .40, 70, 8), (24, -46, .58, 62, 11))):
        E += epi((x, z), (dx, 1), l, "ble", "tige", i, y, 9, 25)
    for i, z in enumerate((-34, -32, -30)):                 # lien de la gerbe
        E.append(rond(6.6, 1.15, "paille", (21, 10, z), (0, 8, 0), n=40, seg=7, ecr=.8))
    pose(E, (-4, 0, -2), (0, 0, 0), .92)
    o += E
    TR = (((-11, 0, -7), (0, 0, 0), .93), ((1, 0, 0), (-5, 9, 0), 1.0))
    tr(o, *TR)
    vue(53, 30)

    def ap(T):
        i = 44
        etoile(T, pt((P[i][0] + N[i][0] * a[i], -1, P[i][1] + N[i][1] * a[i]), *TR), .07, (2.2, 2.2, 2.0), .9, 15, .10)
    peindre("I52", o, (.72, .58, .20), 64, (1, .94, .80), 3.9, (1, .76, .34), 7, (.66, .80, 1), 7, (.13, .125, .12), k=1.35, expo=1.48, ap=ap)

# ================================================================== 53 a 59
def i53():
    """Dague de passe-muraille : fine lame noire, pommeau en crochet, une cape qui file derriere."""
    base(etoffe_=((.010, .130, .135), dict(cloth=1, lo=.18, hi=2.8, bump=.35, bump_scale=1.2, scale=.05, edge=1.0, ao=14)), rune=((.18, 1.0, .85), dict(glow=1, hi=1.8)))
    acier("noir", (.010, .012, .018), .34, .34, 3.6, edge=2.2, streak=(1, 1, .3))
    acier("fil", (.330, .370, .400), .22, .36, 1.9)
    argent("vieil", (.075, .080, .095), .34)
    cuir("leather", (.022, .013, .013), hi=3.0)
    n, m = 54, 100
    G = np.zeros((n, m, 3))
    for i in range(n):                                      # la cape : serree en haut, elle s'ouvre et claque
        t = i / (n - 1)
        u = np.linspace(-1, 1, m)
        w = 6 + 40 * t ** .72
        cx, cz = -24 + 34 * t + 12 * math.sin(t * 3.0), 46 - 88 * t + 6 * math.sin(t * 4)
        f = np.cos(u * 9.0 + t * 2.6) + .5 * np.cos(u * 17 + 1.3 - t * 2)
        G[i] = np.stack([cx + u * w * (.96 + .06 * f), 19 + 7.0 * f * (.25 + .75 * t) + 5 * u * u, cz + 12 * u * t + 5.0 * np.sin(u * 5 + 1) * t ** 2 + 8 * u * u * (1 - t)], 1)
    H.DECHIRE = .9
    try:
        c = cloth(G, "etoffe_", None, thick=.8)
    finally:
        H.DECHIRE = 0
    ag = [place(lathe([(4.2, 0), (6.4, 1.2), (6.0, 3.0), (4.0, 3.2)], 32, M["vieil"], cap=False), (-23, 8, 44), (90, 0, 0)), boule((-23, 5.4, 44), (4.2, 2.6, 4.2), "rune", 3)]
    L, P, N, a, b = lame([(0, 9), (0, 30), (0, 52), (0, 74)], [5.8, 5.0, 4.8, 4.3, 3.4, .1], [5.8, 5.0, 4.8, 4.3, 3.4, .1], [2.6, 2.4, 1.8, .1], "noir", 80, True)
    o = [L, fil(P, N, a, .75, "fil", .02, .995), fil(P, -N, b, .75, "fil", .02, .995)]
    for x in (1, -1):
        for z, l in ((20, 3.0), (28, 2.6), (36, 2.2)):
            o.append(tu([(x * 2.0, -l * .6, z), (x * 2.2, 0, z + l), (x * 2.0, l * .6, z)], [.3, .75, .3], 6, "rune", 10))
    v = Vol((-7, -26, -46), (7, 26, 24), .4)
    v.add(limb([(0, -4, 6), (0, -12, 7), (0, -17, 12), (0, -16, 19)], [3.8, 2.8, 1.9, .2], 22, ((1, 0, 0), .85)))
    v.add(limb([(0, 4, 6), (0, 12, 5), (0, 17, -1), (0, 15, -8)], [3.8, 2.8, 1.9, .2], 22, ((1, 0, 0), .85)), 1)
    v.add(ell((0, 0, 6), (4.2, 6.0, 5.4)), 1.4)
    v.add(limb([(0, 0, -21), (0, 0, -28), (0, 6, -36), (0, 15, -35), (0, 18, -26), (0, 13, -20)], [4.0, 3.4, 3.2, 2.9, 2.0, .2], 40, ((1, 0, 0), .85)), 1)
    v.add(limb([(0, 2, -34), (0, -4, -40), (0, -5, -45)], [2.6, 1.4, .2], 10), 1.2)
    o.append(v.mesh(v.D, M["vieil"], 16000))
    o.append(manche(-20, 2, 3.4, "leather", 90, .95, .18, .9))
    for z in (-20.5, 1.5):
        o.append(bague(z, 4.2, 1.3, "vieil"))
    for x in (1, -1):
        o.append(boule((x * 3.9, 0, 6), (1.6, 2.6, 2.6), "rune", 3))
    TR = (((0, 0, -16), (0, 0, -90), 1), ((0, 0, 0), (0, 0, 24), 1), ((2, -12, 0), (0, -140, 0), .93))
    tr(o, *TR)
    cs = [c] + ag
    tr(cs, ((2, 0, 0), (0, 0, 0), .98))
    vue(52, 30)
    lumiere((1, .97, .90), 3.6, (.16, .85, .85), 8, (1, .78, .50), 6, (.095, .125, .13))
    fnd, im = photo(cs), photo(o)
    T = Toile()
    fond_objet(T, (.12, .55, .58), 65, 1.3)
    halo(T, (.1, 0), .8, (.02, .35, .36), .45)
    sujet(T, fnd, (.35, 1.6, 1.6), (.35, 1.3, 1.3), 1.55, .7, 1.4)
    T.assombrit(flou(im.a, 10) * .60)
    for i, (k, w) in enumerate(((.16, .012), (-.14, .010), (.27, .006))):       # le vent de la course
        n_ = AXE((.77, -.64)) * k
        filet_(T, [AXE((.62, .74)) + n_, AXE((.1, .12)) + n_ * 1.1, AXE((-.7, -.80)) + n_], [.001, w, .001], (.5, 1.3, 1.3), .5)
    sujet(T, im, (.45, 1.2, 1.2), (1.1, 1.05, .9), 1.35, .9, 1.2)
    halo(T, pt((0, -2, 6), *TR), .13, (.25, 1.6, 1.4), .5, 1.4)
    etoile(T, pt((0, 0, 72), *TR), .10, (1.3, 2.2, 2.2), .9, 10, .09)
    fini(T, "I53")


def carte(w, h, seed, n=70):
    """Feuille de parchemin : cotes a l'encre, route en pointille rouge. Plan XZ, centre en bas."""
    x, z = np.meshgrid(np.linspace(-w / 2, w / 2, n), np.linspace(0, h, n), indexing="ij")
    P = np.stack([x.ravel() / 13 + seed, z.ravel() / 13, 0 * x.ravel() + seed], 1)
    f = fbm(P, 4, seed).reshape(x.shape)
    c = AXE((.70, .545, .325)) * (1 + .5 * fbm(P * 1.7 + 4, 4, seed + 1).reshape(x.shape))[..., None]
    bd = np.minimum(np.minimum(x + w / 2, w / 2 - x), np.minimum(h - z, 99))
    c = c * (.45 + .55 * sstep(0, 3.0, bd + 1.2 * f))[..., None]
    c = np.where((f > .02)[..., None], c * (1.10, 1.02, .85), c * (.80, .90, .95))
    c = c * (1 - .80 * np.exp(-((f - .02) / .016) ** 2))[..., None]
    c = c * (1 - .35 * np.exp(-((f + .06) / .010) ** 2))[..., None]
    g = np.abs(z - h * .52 - 3.5 * np.sin(x * .32 + seed)) < .75
    g &= np.sin(x * 2.0) > -.2
    c = np.where(g[..., None], AXE((.62, .035, .02)), c)
    y = .9 * np.sin(x * .16 + seed) + .7 * np.sin(z * .22 + seed * 2)
    o = mesh("carte", np.stack([x, y, z + .8 * np.sin(x * .7 + seed) * (z > h * .9)], -1).reshape(-1, 3), [(i * n + k, (i + 1) * n + k, (i + 1) * n + k + 1, i * n + k + 1) for i in range(n - 1) for k in range(n - 1)], M["papier_p"])
    set_col(o, "peint", np.concatenate([np.clip(c, 0, 1).reshape(-1, 3), np.full((n * n, 1), .03)], 1).astype(np.float32))
    return apply_mod(o, "SOLIDIFY", thickness=.35, offset=0)


def i54():
    """Carnet des routes : cuir fauve, boussole incrustee, cartes qui depassent."""
    base(papier2=((.56, .46, .29), dict(rough=.9, streak=(.05, .05, 3.0), scale=.5, lo=.42, hi=1.4)), fil=((.60, .45, .24), dict(rough=.85)), rouge=((.75, .030, .020), dict(rough=.35, metal=.3, hi=1.5)))
    cuir("cuir", (.215, .092, .034), lo=.30, hi=2.0, bump=.7)
    cuir("sangle", (.070, .034, .024), hi=2.6)
    laiton()
    acier("bleui", (.090, .110, .170), .28, .34, 2.8)
    mk("ivoire", (.600, .550, .440), .4, lo=.6, hi=1.3, edge=.6, bump=.2, ao=6, cav_col=(.10, .06, .04))
    nacre("papier_p", 1.0, .8)
    o = []
    for y, s in ((-8.0, 2), (8.0, 3)):
        o.append(place(block(48, 3.0, 64, s, M["cuir"], 16, .55), (0, y, -32)))
    q = block(45, 13.0, 59, 5, M["papier2"], 14, .35)
    P = getV(q)
    P[:, 2] += .35 * np.sin(P[:, 1] * 5.0) * (np.abs(P[:, 2] - 29) > 25)
    P[:, 0] += .35 * np.sin(P[:, 1] * 5.0) * (np.abs(P[:, 0]) > 19)
    setV(q, P)
    o.append(place(q, (.5, 0, -29.5)))
    v = Vol((14, -13, -34), (34, 13, 34), .5)               # dos rond a droite
    D = v.full(limb([(23, 0, -32), (23, 0, 32)], [9.4, 9.4], None, ((1, 0, 0), .62)))
    D = D - 1.2 * np.exp(-((np.abs(np.abs(v.Z) - 14) - 7) / 1.6) ** 2)
    o.append(v.mesh(smax(D.astype(np.float32), B(v, np.maximum(20 - v.X, np.abs(v.Z) - 32)), .5).astype(np.float32), M["cuir"], 6000))
    for k in range(26):                                     # points de couture du pourtour
        t = k / 26
        for a, b in (((-21.5 + 41 * t, 28.8), (-21.5 + 41 * t + 1.0, 28.8)), ((-21.5 + 41 * t, -28.8), (-21.5 + 41 * t + 1.0, -28.8)), ((-21.6, -28 + 56 * t), (-21.6, -28 + 56 * t + 1.4))):
            o.append(tu([(a[0], -9.7, a[1]), (b[0], -9.7, b[1])], .42, 5, "fil"))
    for (w, h, s, x, y, z, r) in ((25, 30, 3, -4, -1.0, 14, 9), (24, 26, 5, 8, 2.6, 16, -11), (22, 24, 8, -12, 4.4, 15, -4)):       # cartes
        o.append(place(place(carte(w, h, s), (0, 0, 0), (0, r, 0)), (x, y, z)))
    o.append(place(place(carte(24, 19, 11), (0, 0, 0), (0, -84, 0)), (-14, 1.0, -14)))
    c = AXE((-1.5, -9.4, 5.0))                              # la boussole
    k = [lathe([(11.4, -1), (15.4, -.6), (16.4, 1.4), (15.0, 3.6), (12.4, 4.0), (11.2, 2.0)], 64, M["laiton"], cap=False), lathe([(.01, 1.0), (12.2, 1.0)], 48, M["ivoire"])]
    for i in range(16):
        a, l = i * PI / 8, 2.6 if i % 4 == 0 else 1.6
        k.append(tu([(math.cos(a) * 11.0, math.sin(a) * 11.0, 1.3), (math.cos(a) * (11.0 - l), math.sin(a) * (11.0 - l), 1.3)], .42 if i % 4 else .62, 5, "bleui"))
    pose(k, (0, 0, 0), (90, 0, 0))
    for i in range(4):                                      # rose
        a = 45 * i
        k.append(place(relief([(-1.3, 0), (0, -7.6), (1.3, 0), (0, 7.6)], .35, "laiton", .5, .25, faces=300, base_=.2), (0, -1.5, 0), (0, a, 0), (1, 1, 1 if i % 2 == 0 else .62)))
    for z, m in ((1, "rouge"), (-1, "bleui")):
        k.append(place(relief([(-2.3, 0), (2.3, 0), (0, 10.2)] if z > 0 else [(-2.3, 0), (0, -10.2), (2.3, 0)], .8, m, .7, .25, faces=700, base_=.4), (0, -3.0, 0), (0, -38, 0)))
    k.append(place(lathe([(1.8, 0), (1.6, 1.6), (.01, 2.2)], 18, M["laiton"]), (0, -3.4, 0), (90, 0, 0)))
    k.append(tu([(7.8, -5.0, 7.0), (4, -5.4, 9.4), (0, -5.4, 10.2)], [.1, .5, .1], 6, "ivoire", 12))
    for i in range(4):
        a = i * PI / 2 + PI / 4
        k.append(boule((math.cos(a) * 14.0, -3.6, math.sin(a) * 14.0), (1.2, 1.0, 1.2), "bleui", 2))
    o += pose(k, tuple(c))
    o.append(place(block(26, 1.6, 8.5, 9, M["sangle"], 9, .4), (-13, -10.2, -23)))       # sangle et fermoir
    o.append(place(block(1.8, 21, 8.5, 8, M["sangle"], 9, .4), (-25.8, 0, -23)))
    f = [bosse_(place(block(9.5, 2.6, 12.5, 14, M["laiton"], 9, .4), (0, 0, -6.2)), .15, 3), place(lathe([(1.4, 0), (3.0, .4), (2.8, 1.4), (1.2, 1.6)], 24, M["bleui"], cap=False), (0, -1.4, 1.2), (90, 0, 0)), boule((0, -1.8, -2.4), (.8, .8, 2.0), "sangle", 2)]
    o += pose(f, (-3.5, -11.6, -18.6))
    TR = (((0, 0, -4), (0, 0, 27), 1.10), ((2, 0, -1), (14, 13, 0), 1.0))
    tr(o, *TR)
    vue(53, 30)

    def ap(T):
        etoile(T, pt(tuple(c + (10, -4, 10)), *TR), .07, (2.4, 2.0, 1.2), .8, 0, .10)
    peindre("I54", o, (.22, .52, .50), 66, (1, .94, .83), 3.6, (1, .70, .36), 7, (.55, .85, .95), 7, (.115, .12, .12), k=1.25, expo=1.42, ap=ap)


def i55():
    """OEuf de braisille : ecailles rouges, un petit museau de feu qui en sort."""
    base(ember=((1.0, .30, .02), dict(glow=1, hi=2.2)))
    mk("coque", (.420, .040, .022), .34, .15, lo=.22, hi=2.4, edge=1.8, tint=1.1, bump=.35, bump_scale=.9, ao=5, cavity=.98, cav_col=(.03, .004, .006))
    lave("dedans", (.12, .02, .01), (1, .30, .03), .09, .30, 9, .7)
    mk("peau_s", (.560, .070, .010), .38, lo=.34, hi=2.0, edge=1.1, bump=.5, bump_scale=1.4, scale=.10, ao=6, cavity=.95, cav_col=(.16, .010, .004))
    mk("ventre", (.90, .44, .09), .45, lo=.6, hi=1.3, edge=.8, bump=.4, bump_scale=1.4, ao=5, cav_col=(.3, .05, .01))
    mk("griffe", (.10, .055, .045), .3, edge=2.0, hi=3.0)
    gemme("oeil_", (.55, .14, .0), (1.0, .62, .05), (1, .98, .55), 2.4, .10, .04, .3)
    mk("pup", (.006, .002, .002), .06, edge=0)
    mk("blanc", (1, 1, .95), .2, emis=1.2, edge=0)

    def rel(a, z):
        h, c = ecailles(a / (2 * PI) + .5, z + 40, 13, 6.4)
        k = sstep(-34, -27, z)
        return h * 2.7 * k, .1 + .8 * c
    dent = lambda a: 9.0 + 4.6 * np.abs(((a * 5.3 + .4 * np.sin(a * 2)) / PI) % 2 - 1) + 2.2 * np.sin(a * 3 + 1) + 6.0 * (1 - np.cos(a)) * .5
    o = [oeuf(rel, dent, mat="coque", dedans="dedans", ep=2.0)]
    for pts in ([(4, 9), (7, 2), (3, -4), (8, -12)], [(7, 2), (13, 0), (16, -5)], [(-10, 9), (-13, 3), (-10, -3), (-14, -8)]):      # fentes qui rougeoient
        Q = []
        for x, z in spline([(x, z, 0) for x, z in pts], 24)[:, :2] + np.random.default_rng(len(pts)).normal(size=(24, 2)) * .4:
            r = float(profil_oeuf(z)) + 2.3
            Q.append((x, -math.sqrt(max(4, r * r - x * x)), z))
        o.append(tu(Q, [.3, 1.2, .9, .1], 7, "ember"))
    g = np.random.default_rng(8)
    for i, (x, z, s) in enumerate(((-25, 27, 11), (25, 30, 9), (-31, 14, 6), (31, 17, 6))):       # eclats de coquille
        q = oeuf(rel, None, n=60, m=90, mat="coque")
        bpy.data.objects.remove(q)
        o.append(place(rock(80 + i, (s, s * .32, s * .9), 12, 4, .5, .88, .02, .03, M["coque"]), (x, -4, z), tuple(g.uniform(-50, 50, 3))))
    v = Vol((-24, -36, 0), (24, 16, 52), .45)               # la petite tete
    v.add(limb([(0, 4, 2), (0, 2, 14), (0, 0, 22)], [12, 10.5, 10], 10))
    v.add(ell((0, -1, 26), (12.8, 12.0, 10.6)), 4)
    v.add(limb([(0, -8, 23.5), (0, -17, 21.0), (0, -22, 20.4)], [10.0, 7.8, 5.6], 14, ((0, 0, 1), .78)), 4)
    v.add(mir(ell((8.2, -8.0, 30.0), (5.8, 5.6, 5.6))), 2.5)
    v.add(mir(limb([(3.0, -22, 23.6), (3.6, -25.0, 23.4)], [2.6, 2.0], 5)), 2)
    v.add(mir(limb([(8, 3, 32), (13.5, 7, 39), (13, 10, 47)], [4.2, 2.8, .3], 14)), 2.5)
    v.add(mir(limb([(11.5, 0, 25), (18.5, 4, 27), (22.5, 7, 32)], [3.6, 2.2, .3], 14)), 2)
    v.add(limb([(0, -3, 36), (0, 2, 41), (0, 6, 46)], [3.6, 2.4, .3], 12), 2.5)
    for s in (1, -1):                                       # la bouche sourit
        v.sub(limb([(0, -27.0, 18.4), (s * 5.4, -23.0, 18.6), (s * 9.0, -15.0, 20.4), (s * 11.0, -9, 23.6)], [.8, .9, .9, .3], 20), .5)
    v.sub(mir(ell((2.7, -26.6, 24.0), (1.1, 1.4, 1.0))), .4)
    D = (v.D + bruit_v(v, 4, .35, 3)).astype(np.float32)
    ve = np.maximum(v.Z - 18.6 - .02 * v.X ** 2, v.Y + 1)
    tete = [v.mesh(np.maximum(D, -ve).astype(np.float32), M["peau_s"], 40000), v.mesh(np.maximum(D + .05, ve).astype(np.float32), M["ventre"], 14000)]
    for s in (1, -1):
        e = AXE((s * 9.0, -11.0, 30.4))
        tete.append(boule(e, 4.9, "oeil_", 4))
        d = AXE((s * .30, -.92, .08))
        tete.append(boule(e + d * 3.4, (1.5, 1.9, 3.0), "pup", 3))
        tete.append(boule(e + d * 4.6 + (-.9, 0, 1.7), .95, "blanc", 2))
        c = AXE((s * 15.5, -21.0, 9.5))                     # une patte sur le bord
        w = Vol(c - 12, c + 12, .45)
        w.add(limb([tuple(c + (-s * 3, 9, -1)), tuple(c + (0, 2, 3.5)), tuple(c + (0, -2, 1.5))], [4.4, 4.0, 3.2], 10))
        for q in (-1, 0, 1):
            w.add(limb([tuple(c + (0, -1, 2)), tuple(c + (q * 3.2, -4.0, 1.0)), tuple(c + (q * 4.0, -5.0, -4.0))], [2.0, 1.7, 1.2], 10), 1)
            tete.append(horn([c + (q * 4.0, -5.0, -3.4), c + (q * 4.2, -6.4, -6.0), c + (q * 4.2, -5.6, -8.6)], 1.2, .1, "griffe", 10, 7))
        tete.append(w.mesh(w.D, M["peau_s"], 7000))
    for x in (-3, 0, 3):
        tete.append(boule((x * 1.6, -10 + abs(x) * .3, 36.4 - abs(x) * .3), (1.1, 2.0, 1.0), "ember", 2))
    pose(tete, (0, 0, -24)), pose(tete, (0, 0, 24), (-4, -5, -13))
    o += tete
    TR = (((0, 0, -6), (0, 0, 0), .98), ((1, 0, 0), (5, 6, 0), 1.0))
    tr(o, *TR)
    point(place_pts(AXE([(0., 4, 14)]), *TR)[0], (1, .26, .03), 9, 6)
    vue(51, 31, 6)
    c = pt((0, 6, 26), *TR)

    def av(T):
        halo(T, c, .80, (1.0, .20, .02), .5, 1.5)
        feu(T, langues(c + (0, -.10), 90, 15, .80, .15, .50, 4, .22, .16), seed=5, ond=.09, k=.95, halo_=.5)

    def ap(T):
        q = pt((-6, -27, 24), *TR)
        feu(T, langues(q + (-.01, .0), 165, 4, .22, .030, .35, 6, .3, .01), seed=8, ond=.04, k=1.0, halo_=.3)
        for s in (1, -1):
            halo(T, pt((s * 9 - 4, -12, 30.4), *TR), .08, (1.6, .8, .10), .18, 1.4)
        etincelles(T, 34, c, .95, FEU, 5, 90, .7, .0055, .04, 2.2)
    peindre("I55", o, (1, .24, .08), 67, (1, .93, .84), 3.5, (1, .36, .08), 8, (1, .62, .30), 7, (.12, .085, .09), k=1.25, expo=1.40, av=av, ap=ap)


def aile(s, c, L, n=7, a0=68, a1=-14, w=4.2, c0=(.05, .22, .60), c1=(.86, .97, 1.0), y=0.0, mat="plume", lu=(.05, .22)):
    """Petite aile : remiges en eventail et deux rangs de couvertures. s : cote."""
    o = []
    c = AXE(c, float)
    for r, (k, l0, ww, dy) in enumerate(((n, L, w, 0), (n - 1, L * .62, w * .95, -1.4), (n - 2, L * .36, w * .85, -2.8))):
        for i in range(k):
            t = i / (k - 1)
            e = math.radians(a0 + (a1 - a0) * t)
            l = l0 * (1 - .42 * t ** 1.3) * (1 - .10 * (i == 0))
            p = c + AXE((s * (2 + 6 * (1 - t)), -4.5 * t + 3))
            q = plume(p, (s * math.cos(e), math.sin(e)), l, ww, c0, c1, lu, mat, .07 * s)
            o.append(pose([q], (0, y + dy - i * .35, 0))[0])
    return o


def i56():
    """OEuf de rafalin : bleu givre, plumes, petites ailes de vent."""
    base()
    mk("coque", (.235, .430, .700), .36, lo=.34, hi=1.9, edge=1.5, tint=1.0, bump=.4, bump_scale=1.2, ao=6, cavity=.95, cav_col=(.02, .06, .20))
    nacre("plume", 1.0, .5)
    gemme("givre", (.10, .35, .70), (.45, .82, 1.0), (.95, 1.0, 1), 1.7, .08, .05, .4)
    H_, R = 35.0, 26.5

    def rel(a, z):
        h, c = ecailles(a / (2 * PI) + .5, z + 44, 9, 9.0)
        k = sstep(16, 2, z + 5 * np.sin(a * 3 + 1) + 3 * np.sin(a * 7)) * sstep(-35, -29, z)
        x = (a * 9 / (2 * PI) * 2) % 1
        st = .16 * np.sin((a * 40 + z * 1.6)) * k           # barbes
        g = fbm(np.stack([np.sin(a) * 3, np.cos(a) * 3, z / 9], -1).reshape(-1, 3), 4, 6).reshape(a.shape)
        return h * 2.9 * k + st + (1 - k) * (.9 * g + .5), .30 + .45 * c * k + .55 * (1 - k) * (.5 + g)
    o = [oeuf(rel, None, H_, R, mat="coque")]
    r = np.random.default_rng(7)
    for i in range(11):                                     # aigrette de givre
        a, e = r.uniform(0, 2 * PI), r.uniform(.05, .55)
        z = H_ * math.cos(e)
        q = float(profil_oeuf(z, H_, R)) * .98
        o.append(cristal((math.sin(a) * q, -math.cos(a) * q, z - 1), r.uniform(1.2, 2.3), r.uniform(6, 12), (math.degrees(e) * math.cos(a) * 1.5, math.degrees(e) * math.sin(a) * 1.5, r.uniform(0, 60)), 3, "givre"))
    o += aile(1, (19, 6), 33, 7, 62, -22, 4.6, y=-6)
    o += aile(-1, (-19, 6), 33, 7, 62, -22, 4.6, y=-6)
    for s in (1, -1):
        o.append(boule((s * 20.5, -9.5, 7.5), (4.6, 3.6, 5.6), "givre", 3))
    TR = (((0, 0, -1), (0, 0, 0), .93), ((0, 0, 3), (4, 8, 0), 1.0))
    tr(o, *TR)
    vue(53, 31, 4)
    VENT = [(0, (.004, .03, .08)), (.3, (.03, .20, .45)), (.6, (.20, .75, 1.25)), (.85, (.8, 1.6, 2.1)), (1, (1.8, 2.5, 2.8))]

    def av(T):
        halo(T, (0, 0), .85, (.08, .40, .95), .5, 1.6)
        arc(T, (.0, -.10), .92, 20, 200, .11, VENT, .55, 14, 3, .8, .8, .7)
        arc(T, (.0, -.02), .80, 190, 370, .08, VENT, .80, -18, 5, .7, .8, .6)

    def ap(T):
        arc(T, (.0, -.52), .78, 200, 345, .12, VENT, .30, 6, 7, .85, .9, .75)
        arc(T, (.02, -.66), .60, 185, 350, .09, VENT, .26, 4, 9, .75, .9, .7)
        for i in range(16):
            p = AXE((r.uniform(-.95, .95), r.uniform(-.9, .95)))
            halo(T, p, r.uniform(.007, .015), (1.3, 2.2, 2.8), r.uniform(.5, 1.1), 1.4)
    peindre("I56", o, (.26, .60, 1), 68, (1, .98, .94), 3.4, (.35, .66, 1), 8, (.70, .92, 1), 8, (.105, .13, .17), k=1.35, expo=1.34, av=av, ap=ap)


def champignon(p, d, h, r, mat, pied="chair", points="chair"):
    """Champignon : pied galbe, chapeau bombe a pois, lamelles."""
    o = [tu([(0, 0, -2), (.6, 0, h * .4), (0, 0, h)], [r * .36, r * .24, r * .22], 12, pied, 16)]
    o.append(lathe([(.01, h + r * .72), (r * .34, h + r * .68), (r * .70, h + r * .48), (r * .95, h + r * .16), (r, h - r * .06), (r * .93, h - r * .16), (r * .5, h - r * .02), (.01, h + r * .05)], 34, M[mat]))
    g = np.random.default_rng(int(abs(p[0] * 5 + h * 7)))
    for i in range(6):
        a, e = i * 2 * PI / 6 + g.uniform(-.3, .3), g.uniform(.35, .85) if i else 0
        q = r * math.sin(e * 1.35)
        o.append(boule((math.cos(a) * q, math.sin(a) * q, h + r * (.70 - .62 * e ** 2.4)), r * g.uniform(.10, .19), points, 2))
    d = np.asarray(d, float) / np.linalg.norm(d)
    pose(o, (0, 0, 0), (math.degrees(math.asin(-d[1])), 0, 0))
    return pose(o, tuple(p), (0, math.degrees(math.atan2(d[0], d[2])), 0))


def i57():
    """OEuf de moussard : mousse et champignons, deux yeux doux dans la fente."""
    base(mousse=((.150, .270, .035), dict(rough=.9, lo=.35, hi=2.2, edge=.4, scale=.12, grain=.5)), mousse2=((.270, .400, .060), dict(rough=.9, lo=.45, hi=1.8, edge=.4, scale=.12)), chair=((.760, .640, .440), dict(rough=.7, lo=.6, hi=1.3)), chapeau_o=((.820, .185, .040), dict(rough=.35, lo=.42, hi=1.6, edge=1.1, bump=.2)), feuil=((.130, .420, .060), dict(rough=.5, lo=.4, hi=2.0, edge=1.3)))
    mk("coque", (.260, .285, .185), .7, lo=.35, hi=1.9, edge=1.4, tint=.8, bump=1.0, bump_scale=.9, ao=8, cavity=.95, cav_col=(.02, .03, .01))
    gemme("yeux", (.45, .30, .02), (1.0, .86, .25), (1, 1, .82), 2.6, .06, .05, .25)
    mk("pup", (.006, .012, .004), .06, edge=0)
    mk("blanc", (1, 1, .95), .2, emis=1.6, edge=0)
    H_, R = 35.0, 28.0
    zc = 1.0
    fente = lambda a, z: np.abs(z - zc + 3.0 * a ** 2) / 8.8 + (np.abs(a) / .92) ** 2.4

    def rel(a, z):
        P = np.stack([np.sin(a) * 26, np.cos(a) * 26, z], -1).reshape(-1, 3)
        g, h = fbm(P / 13, 4, 3).reshape(a.shape), np.abs(fbm(P / 7, 3, 8)).reshape(a.shape)
        f = fente(a, z)
        return 1.6 * g - 2.4 * np.clip(.10 - h, 0, 1) * 6 + 1.9 * np.exp(-((f - 1.12) / .16) ** 2) - 9.5 * sstep(1.02, .86, f), .45 + 1.1 * g
    c = oeuf(rel, None, H_, R, n=250, m=360, mat="coque")
    o = [c]
    o.append(boule((0, -14.5, zc), (22.5, 7.0, 7.5), "void", 5))

    def zone(P):
        a = np.arctan2(P[:, 0], -P[:, 1])
        m = fbm(P / 15 + 3, 3, 12) + .022 * (P[:, 2] - 2) + .16 * (np.abs(a) > 1.1)
        return sstep(-.02, .22, m) * (fente(a, P[:, 2]) > 1.14)
    o.append(hairs(c, 26000, 2.7, .42, "mousse", 3, (0, 0, -.35), 1.0, zone))
    o.append(hairs(c, 11000, 3.4, .36, "mousse2", 5, (0, 0, .05), 1.2, lambda P: zone(P) * sstep(-10, 16, P[:, 2])))
    for s in (1, -1):
        e = AXE((s * 9.6, -19.4, zc - .8))
        o.append(boule(e, (6.6, 5.6, 6.6), "yeux", 4))
        o.append(boule(e + (s * -.8, -4.6, -.2), (4.1, 1.9, 4.9), "pup", 4))
        o.append(boule(e + (-1.9, -6.0, 2.0), (1.25, .8, 1.25), "blanc", 2))
        o.append(boule(e + (1.4, -6.0, -1.9), (.6, .5, .6), "blanc", 2))
    for p, d, h, r in (((-9, -6, 31), (-.35, -.25, 1), 12, 10.0), ((4, -4, 34), (.10, -.15, 1), 9, 7.0), ((14, -9, 27), (.6, -.35, 1), 8, 6.2), ((-24, -11, 8), (-1, -.5, .55), 6, 6.0), ((-23, -13, -4), (-1, -.55, .25), 4, 4.4), ((22, -17, -12), (1, -.8, .35), 6, 6.4), ((17, -22, -20), (.7, -1, .15), 4, 4.4)):
        o += champignon(p, d, h, r, "chapeau_o")
    for p, d, l, w, y in (((9, 33), (.35, 1), 17, 4.6, -3), ((9, 33), (1, .55), 15, 4.4, -4), ((24, 7), (1, .5), 14, 4.4, -12), ((-14, 28), (-1, .5), 14, 4.0, -2)):
        o.append(feuille(p, d, l, w, "feuil", y))
    g = np.random.default_rng(3)
    for i in range(9):                                      # touffes et pierres au pied
        x = -30 + i * 7.5
        o.append(place(rock(70 + i, (13, 12, 8), 12, 4, .55, .92, .03, .05, M["coque"]), (x, -4 + g.normal() * 4, -37), tuple(g.uniform(0, 360, 3))))
        o.append(hairs(o[-1], 500, 4.5, .4, "mousse2", i, (0, 0, .8), .7))
    TR = (((0, 0, -4), (0, 0, 0), .97), ((0, 0, -1), (6, -7, 0), 1.0))
    tr(o, *TR)
    vue(52, 31, 5)

    def ap(T):
        for s in (1, -1):
            halo(T, pt((s * 9.6, -24, zc), *TR), .13, (1.2, .95, .22), .12, 1.5)
        for i in range(16):
            halo(T, (g.uniform(-.95, .95), g.uniform(-.8, .95)), g.uniform(.007, .014), (1.3, 1.9, .5), g.uniform(.5, 1.2), 1.4)
    peindre("I57", o, (.42, .70, .20), 69, (1, .97, .82), 3.8, (.70, 1, .35), 7, (.90, 1, .60), 6, (.12, .14, .10), k=1.3, expo=1.45, ap=ap, detail=.9)

# ================================================================== 58 a 65 : bottes
ANCRES = [((0, -17, 2), (0, -.22, .97)), ((0, -12, 3), (0, -.40, .92)), ((0, -6, 6), (0, -.66, .75)), ((0, 0, 14), (0, -.94, .34)), ((0, 3, 21), (0, -1, .06)), ((0, 3, 27), (0, -1, 0)), ((0, 3, 33), (0, -1, 0)), ((0, 3, 39), (0, -1, 0))]


def lacets(v, F, w, mat, oeillet, n=8, r=.85, off=1.0):
    """Lacage croise sur le devant d'une botte, oeillets et noeud."""
    G, D_ = [], []
    for (p, d) in ANCRES[:n]:
        d = AXE(d, float) / np.linalg.norm(d)
        a, b = (v.onto(F, [(s * w, p[1], p[2])], tuple(d), off, 34)[0] for s in (-1, 1))
        G.append(a), D_.append((b, d))
    o = []
    for i, (a, (b, d)) in enumerate(zip(G, D_)):
        for q in (a, b):
            o.append(boule(q, 1.45, oeillet, 2))
        if i + 1 < len(G):
            for p, q in ((a, D_[i + 1][0]), (b, G[i + 1])):
                o.append(tu([p, (p + q) / 2 + d * 1.5, q], [r, r, r], 8, mat, 14))
    a, (b, d) = G[-1], D_[-1]
    c = (a + b) / 2 + d * 2.0
    o += [tu([a, c, b], [r, r * 1.2, r], 8, mat, 12), boule(c, 1.7, mat, 2)]
    for s in (1, -1):
        o.append(tu([c, c + (s * 5, -2, 2.2), c + (s * 9, -1.5, -1.0), c + (s * 5, -1.5, -3.5), c], [r * .8, r, r, r, r * .8], 7, mat, 26))
        o.append(tu([c, c + (s * 3, -1.5, -5), c + (s * 4.5, -.5, -11)], [r * .8, r * .8, r * .9], 7, mat, 14))
    return o


def botte_sage(m=1, seed=0, sab=True, cuir_="prune", revers="prune2"):
    """Botte lacee du sage : tige haute, revers borde d'or, sablier au talon."""
    v, g = chausse(48, [11.8, 9.8, 8.2, 7.8], [(0, -8, 7.4), (0, -19, 6.0), (0, -28, 4.8)], [7.4, 7.6, 7.0, 4.4], -38, pas=.5, lx=17)
    X_, Y_, Z_ = v.X, v.Y, v.Z
    fr = np.abs(np.arctan2(X_, -(Y_ - 3)))
    an = np.arctan2(Y_ - 3, X_)
    pli = 1.1 * np.abs(np.sin(Z_ * .42 + 1.4 * np.sin(an + seed))) * np.exp(-((Z_ - 19) / 8) ** 2) * sstep(.3, .9, fr) + bruit_v(v, 8, .5, seed + 2)
    F = (g.D + pli).astype(np.float32)
    zt = 48 + 2.6 * np.cos(fr * 2) - 5.5 * np.exp(-(fr / .30) ** 2)
    o = [v.mesh(smax(F, B(v, np.maximum(1.4 - Z_, Z_ - zt)), .6).astype(np.float32), M[cuir_], 18000)]
    o += semelle(v, g.D, "sombre", 3.0, 6.0, 1.6)
    L = np.maximum(np.maximum(.22 - fr, fr - .62) * 9, np.maximum(12 - Z_, Z_ - 41))      # les deux pattes du lacage
    o.append(plaque(v, F, .2, 1.3, L, revers, 6000, .5))
    zb = zt - 10 + 2.6 * np.cos(fr * 5)
    G = (F - np.clip((Z_ - 38) * .18, 0, 2.0)).astype(np.float32)
    o.append(plaque(v, G, .3, 1.9, np.maximum(np.maximum(Z_ - zt - .3, zb - Z_), (.36 - fr) * 9), revers, 7000))
    o.append(filet(v, G, 1.8, zb + .3 - Z_, .80, "gold", 4000, (.36 - fr) * 9))
    o.append(filet(v, G, 1.6, zt - Z_, 1.0, "gold", 4000))
    b = (Y_ + 18.5) - (Z_ - 8) * .4 + .022 * X_ ** 2
    o.append(plaque(v, F, .2, 1.4, np.maximum(b, 2.8 - Z_), revers, 4000))
    o.append(filet(v, F, 1.3, b + .3, .70, "gold", 2000, 3 - Z_))
    o.append(filet(v, F, .6, Z_ - 3.8, .60, "gold", 3500))
    q = np.abs(Z_ - 12.5 - .10 * (Y_ - 3)) - 1.9
    o.append(plaque(v, F, .4, 1.8, np.maximum(q, (.9 - fr) * 9), revers, 3000, .4))
    o += lacets(v, F, 3.6, "lacet", "gold", 8, .95, 1.2)
    if sab:
        s_ = sablier(12.5, 6.6)
        c = AXE((0, 18.6, 20.0))
        pose(s_, tuple(c), (-6, 0, 0))
        o += s_
        for z in (10.0, 31.0):
            for s in (1, -1):
                o.append(tu([(s * 6.5, 7.5, z + (2 if z < 20 else -1)), (s * 8.4, 13, z), (s * 4.5, 18, z - (z < 20) * 1.5)], [1.7, 1.6, 1.4], 9, "gold", 16))
    return o


def mats_sage():
    base(lacet=((.95, .56, .13), dict(rough=.38, metal=.55, lo=.42, hi=1.5, ao=4, edge=1.0)), sablon=((1.0, .66, .20), dict(rough=.7, emis=.45, lo=.7, hi=1.2, edge=0, ao=3)))
    cuir("prune", (.115, .020, .150), hi=2.5, bump=.6)
    cuir("prune2", (.210, .050, .270), hi=2.1)
    cuir("sombre", (.050, .024, .050), hi=2.6)
    laiton("gold", (.540, .305, .080), .28)
    verre("verre", (.96, .97, 1.0), 1.0)


def i58():
    """Bottes du sage : violettes, lacets d'or, un petit sablier a chaque talon."""
    mats_sage()
    A, Z = botte_sage(1, 0), botte_sage(1, 2)
    tr(A, ((-1, -13, -25), (0, 0, -58), 1.0))
    tr(Z, ((15, 18, -17), (0, 0, -44), 1.0))
    TR = (((-4, 0, -2), (0, -5, 0), 1.10),)
    o = tr(A + Z, *TR)
    vue(52, 32, 11)

    def ap(T):
        for M_ in (((-1, -13, -25), (0, 0, -58), 1.0), ((15, 18, -17), (0, 0, -44), 1.0)):
            halo(T, pt((0, 18.6, 20), M_, *TR), .15, (1.4, .85, .25), .38, 1.5)
        T.C *= 1
    peindre("I58", o, (.80, .54, .24), 70, (1, .95, .90), 3.7, (1, .72, .36), 7, (.78, .52, 1), 8, (.125, .105, .145), k=1.4, expo=1.50, ap=ap, foyer=(0, 0),
            av=lambda T: T.assombrit(np.exp(-((X + .02) / .85) ** 2 - ((Y + .70) / .13) ** 2) * .7))


def i59():
    """Bottes liees : deux bottes de voyage, un lien de lumiere verte entre les chevilles."""
    base(lien=((.16, 1.0, .34), dict(glow=1, hi=1.9)), laine=((.52, .47, .37), dict(rough=.95, lo=.42, hi=1.6, bump=1.2, bump_scale=1.5)), fil=((.60, .46, .24), dict(rough=.8)))
    cuir("brun", (.150, .078, .036), hi=2.2, bump=.7)
    cuir("sombre", (.060, .036, .026), hi=2.6)
    mk("bronze", (.250, .230, .105), .36, 1.0, lo=.26, hi=2.1, edge=1.7, cool=.1, ao=8, scale=.10, cavity=.92)
    gemme("emer", (.0, .16, .05), (.03, .90, .26), (.75, 1, .72), 2.8, .08, .05, .4)

    def une(m, seed):
        v, g = chausse(50, [12.4, 10.6, 8.6, 8.0], [(0, -8, 7.4), (0, -19, 6.2), (0, -28, 5.0)], [7.6, 7.8, 7.2, 4.8], -38, pas=.5, lx=18)
        X_, Y_, Z_ = v.X * m, v.Y, v.Z
        an = np.arctan2(Y_ - 3, X_)
        fr = np.abs(np.arctan2(X_, -(Y_ - 3)))
        pli = 1.3 * np.abs(np.sin(Z_ * .42 + 1.4 * np.sin(an + seed))) * np.exp(-((Z_ - 24) / 8) ** 2) + .6 * np.abs(np.sin((Y_ + Z_) * .5)) * np.exp(-((Y_ + 12) / 6) ** 2) + bruit_v(v, 7, .5, seed)
        F = (g.D + pli).astype(np.float32)
        zt = 50 + 1.5 * np.sin(an * 3)
        o = [v.mesh(smax(F, B(v, np.maximum(1.4 - Z_, Z_ - zt)), .6).astype(np.float32), M["brun"], 18000)]
        o += semelle(v, g.D, "sombre", 3.2, 6.2, 1.8)
        o.append(v.mesh(plate((g.D + bruit_v(v, 3.4, 1.7, 5)).astype(np.float32), -1, 3.0, B(v, np.maximum(Z_ - zt - 1.5, 41.5 + 1.4 * np.sin(an * 5) - Z_)), 1.6).astype(np.float32), M["laine"], 12000))
        b = (Y_ + 18) - (Z_ - 8) * .4 + .022 * X_ ** 2
        o.append(plaque(v, F, .2, 1.5, np.maximum(b, 3.0 - Z_), "sombre", 4000))
        o.append(filet(v, F, 1.3, b + .5, .6, "fil", 2000, 3 - Z_))
        for z0 in (27, 35):
            o.append(plaque(v, F, .4, 1.9, np.abs(Z_ - z0 - .10 * X_) - 1.9, "sombre", 3000, .4))
            P = v.onto(F, [(0, 1, z0)], (-m * .45, -.9, 0), 2.0)[0]
            o.append(place(C5.boucle((0, 0, 0), 5.6, 5.6, "bronze", 0, 0, .8) if False else bague(0, 2.4, .7, "bronze"), tuple(P), (90, 0, -m * 27)))
        q = np.abs(Z_ - 15 - .22 * (Y_ - 3))                # bracelet de bronze a la cheville, une ligne de lumiere dedans
        dv = -8.5 - Y_                                      # le bracelet s'arrete au cou-de-pied
        q = np.maximum(q, dv + 4.0)
        o.append(plaque(v, F, .4, 2.9, q - 4.0, "bronze", 6000, .7))
        for s in (1, -1):
            o.append(filet(v, F, 2.9, Z_ - 15 - .22 * (Y_ - 3) - s * 3.4, .80, "bronze", 3000, dv))
        o.append(filet(v, F, 3.0, Z_ - 15 - .22 * (Y_ - 3), .85, "lien", 3000, dv))
        P = v.onto(F, [(0, 1, 14.5)], (-m * .92, -.38, 0), 3.0)[0]
        o.append(boule(P, (3.7, 3.7, 3.7), "emer", 4))
        d = AXE((-m * .92, -.38, 0))
        a = math.degrees(math.atan2(d[1], d[0]))
        o.append(place(lathe([(3.4, -1), (5.4, 0), (5.0, 1.8), (3.4, 2.2)], 30, M["bronze"], cap=False), tuple(P - d * .8), (0, 90, a)))
        return o, P
    A, pa = une(-1, 0)
    Z, pz = une(1, 2)
    TA, TZ = ((-20.5, 3, -27), (0, 0, -27), 1.0), ((20.5, -3, -27), (0, 0, 24), 1.0)
    tr(A, TA), tr(Z, TZ)
    pa, pz = place_pts(AXE([pa]), TA)[0], place_pts(AXE([pz]), TZ)[0]
    c = (pa + pz) / 2 + (0, -14, 0)
    L = []
    for f in (0, PI):                                       # deux brins qui s'enroulent
        t = np.linspace(0, 1, 60)[:, None]
        q = (1 - t) ** 2 * pa + 2 * t * (1 - t) * (c + (0, -4, 17)) + t ** 2 * pz
        w = np.sin(t * PI) ** .6 * 3.6
        q = q + np.concatenate([0 * t, np.cos(t * 16 + f) * w, np.sin(t * 16 + f) * w], 1)
        L.append(q)
    k = [tu(q, [.7, 1.15, 1.15, .7], 8, "lien") for q in L]
    TR = (((0, 0, 1), (0, 5, 0), 1.07),)
    o = tr(A + Z + k, *TR)
    point(place_pts(AXE([c + (0, -4, 6)]), *TR)[0], (.12, 1, .30), 8, 5)
    vue(51, 34, 16, 0, (0, 0, 0))
    Q = [proj(place_pts(q, *TR)) for q in L]
    m = pt(tuple(c + (0, -2, 8)), *TR)

    def av(T):
        T.assombrit(np.exp(-((X + .02) / .95) ** 2 - ((Y + .66) / .14) ** 2) * .7)
        halo(T, m, .55, (.05, .60, .15), .40, 1.6)

    def ap(T):
        D = np.minimum(distance(Q[0][::3]), distance(Q[1][::3]))
        T.ajoute(np.exp(-D / .055) * .75, (.12, 1.3, .32))
        T.ajoute(np.exp(-(D / .016) ** 2) * .7, (1.2, 2.6, 1.4))
        halo(T, m, .10, (1.2, 2.6, 1.4), .35, 1.5)
        etincelles(T, 26, m, .7, (.35, 1, .45), 5, 90, .9, .005, .03, 2.0)
    peindre("I59", o, (.44, .46, .30), 71, (1, .96, .86), 3.6, (.55, 1, .55), 5, (1, .84, .55), 6, (.12, .13, .11), k=1.2, expo=1.45, av=av, ap=ap)


def i60():
    """Galop de celerite : bottes bondissantes aux grandes ailes d'or, trainee de vent."""
    base(azur=((.030, .150, .330), dict(cloth=1, lo=.30, hi=2.3)))
    cuir("creme", (.470, .385, .260), lo=.36, hi=1.6)
    cuir("sombre", (.105, .064, .040), hi=2.2)
    laiton("gold", (.600, .340, .080), .26, hi=1.8, lo=.20)
    gemme("ciel", (.01, .16, .45), (.12, .62, 1.0), (.88, .98, 1), 2.4)

    def une(seed, aile_=True):
        v, g = chausse(31, [10.8, 9.2, 7.7, 7.3], [(0, -7, 7.2), (0, -18, 5.6), (0, -28, 4.6)], [7.1, 7.3, 6.5, 3.4], -38)
        X_, Y_, Z_ = v.X, v.Y, v.Z
        an = np.arctan2(Y_ - 3, X_)
        pli = .9 * np.abs(np.sin(Z_ * .5 + 1.4 * np.sin(an + seed))) * np.exp(-((Z_ - 16) / 7) ** 2) + bruit_v(v, 8, .4, seed)
        F = (g.D + pli).astype(np.float32)
        zt = 31 + 5.0 * np.sin(an)
        o = [v.mesh(smax(F, B(v, np.maximum(1.6 - Z_, Z_ - zt)), .6).astype(np.float32), M["creme"], 14000)]
        o += semelle(v, g.D, "sombre", 2.8, 5.4)
        zb = zt - 8.5 + 2.4 * np.cos(an * 3)
        o.append(plaque(v, F, .3, 1.9, np.maximum(Z_ - zt - .4, zb - Z_), "azur", 5000))
        o.append(filet(v, F, 1.8, zb + .3 - Z_, .80, "gold", 3000))
        o.append(filet(v, F, 1.5, zt - Z_, 1.05, "gold", 3000))
        b = (Y_ + 15) - (Z_ - 8) * .5 + .02 * X_ ** 2       # bout ferre d'or
        for i in range(3):
            q = b - i * -5.0
            o.append(plaque(v, (F - i * .35).astype(np.float32), .2, 1.6, np.maximum(np.maximum(q, -q - (6.4 if i < 2 else 30)), 3.0 - Z_), "gold", 3500, .5))
        o.append(plaque(v, F, .3, 1.6, np.maximum(np.abs((Z_ - 12) - .32 * (Y_ + 2)) - 2.0, Y_ - 16), "azur", 3500, .4))
        if aile_:
            c = v.onto(F, [(0, 6, 15)], (-1, 0, 0), 1.2)[0]
            for i, (nb, L, w) in enumerate(((7, 47, 5.6), (6, 29, 5.2), (4, 16, 4.6))):
                for k in range(nb):
                    e = math.radians(6 + k * (74 / (nb - 1)) + i * 5)
                    l = L * (1 - .055 * k) * (1 - .12 * (k == 0))
                    d, n_ = AXE((math.cos(e), math.sin(e))), AXE((-math.sin(e), math.cos(e)))
                    a = AXE((7.5, 15.5)) + n_ * (k - 3) * .8
                    f, P, N, *_ = lame([tuple(a), tuple(a + d * l * .35 - n_ * l * .06), tuple(a + d * l * .72 - n_ * l * .03), tuple(a + d * l + n_ * l * .10)], [w * .3, w * .85, w, w * .8, .1], [w * .3, w * .8, w * .9, w * .6, .1], [1.1, 1.1, .7, .1], "gold", 40, False)
                    V_ = getV(f)
                    t_, u_ = (V_[:, 1:] - a) @ d, (V_[:, 1:] - a) @ n_
                    V_[:, 0] *= 1 + .10 * np.sin((t_ - np.abs(u_) * 1.1) * 3.2) * (np.abs(u_) > .6) + .55 * np.exp(-(u_ / .5) ** 2)      # barbes fines, nervure franche
                    setV(f, V_)
                    o.append(pose([f], (c[0] - (1.4 + i * 2.0 + k * .30), 0, 0))[0])
            o.append(place(lathe([(.01, 0), (6.0, 0), (6.4, 1.6), (4.6, 3.6), (4.0, 3.2)], 32, M["gold"]), (c[0] - 4.6, 8.0, 15.5), (0, -90, 0)))
            o.append(boule((c[0] - 8.0, 8.0, 15.5), (2.6, 3.8, 3.8), "ciel", 4))
        return o
    A, Z = une(0), une(2)
    TA = (((0, 4, -14), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, 78), 1.0), ((13, -14, -8), (0, -19, 0), 1.02))
    TB = (((0, 4, -14), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, 70), 1.0), ((24, 24, 20), (0, -34, 0), .80))
    tr(A, *TA), tr(Z, *TB)
    vue(52, 32, 5)
    VENT = [(0, (.004, .03, .08)), (.3, (.03, .18, .42)), (.6, (.18, .66, 1.15)), (.85, (.8, 1.5, 2.0)), (1, (1.8, 2.4, 2.7))]
    ca = pt((-10, 20, 28), *TA)

    def av(T):
        halo(T, ca, .60, (1.0, .62, .20), .40, 1.5)
        L = [([(.30, y), (-.15, y - .10 + k), (-.62, y - .06 - k), (-1.05, y - .24)], [w, w * 1.3, w * .8, .004]) for y, w, k in ((-.42, .085, .03), (-.62, .060, -.03), (.10, .050, .02), (-.22, .055, .03))]
        feu(T, L, VENT, 4, .05, .70, 2.4, .5, .4, .85)

    def ap(T):
        for y, x0, l, w in ((-.80, -.95, .9, .010), (-.52, -.98, .5, .008), (.86, -.2, .7, .007), (-.90, -.1, .8, .008)):
            filet_(T, [(x0, y), (x0 + l * .5, y + .07), (x0 + l, y + .16)], [.001, w, .003], (1.0, 1.7, 2.2), .9)
        etincelles(T, 26, ca, .8, (1, .80, .36), 6, 170, .6, .005, .05, 2.0)
        etoile(T, pt((-14, 8, 15.5), *TA), .10, (1.6, 2.2, 2.6), .7, 0, .10)
    peindre("I60", A + Z, (.20, .50, .95), 72, (1, .95, .84), 3.5, (1, .78, .36), 7, (.55, .82, 1), 8, (.11, .13, .165), k=1.4, expo=1.34, av=av, ap=ap, detail=1.2)


def lame_yz(pts, fil_, h, mat, matf, x=0.0, **k):
    """Fer dessine en (y, z) sur l'axe d'une botte."""
    return pose(tranche(pts, fil_, h, mat, matf, **k), (x, 0, 0), (0, 0, 90))


def i61():
    """Pas du boucher : bottes de bourreau a lames, eperons rouges."""
    base(sangv=((1.0, .035, .025), dict(glow=1, hi=1.9)), pourpre=((.260, .010, .014), dict(cloth=1, lo=.30, hi=2.4)))
    cuir("noir", (.042, .032, .034), hi=3.0)
    cuir("sombre", (.026, .020, .022), hi=3.0)
    acier("fer", (.170, .175, .205), .32, .28, 2.3, edge=2.4, ao=9, bump=.4)
    acier("fil", (.560, .570, .610), .20, .40, 1.5, bump=.3, streak=(.3, 1, 1))

    def une(seed):
        v, g = chausse(48, [11.4, 10.2, 8.4, 8.0], [(0, -8, 7.8), (0, -19, 6.2), (0, -28, 5.0)], [7.6, 8.0, 7.8, 5.0], -40, pas=.55, lx=18)
        X_, Y_, Z_ = v.X, v.Y, v.Z
        an, fr = np.arctan2(Y_ - 3, X_), np.abs(np.arctan2(X_, -(Y_ - 3)))
        pli = 1.0 * np.abs(np.sin(Z_ * .40 + 1.4 * np.sin(an + seed))) * np.exp(-((Z_ - 20) / 9) ** 2) + bruit_v(v, 8, .5, seed)
        F = (g.D + pli).astype(np.float32)
        zt = 48 + 4.5 * np.cos(fr) + .6 * np.sin(an * 9)
        o = [v.mesh(smax(F, B(v, np.maximum(1.6 - Z_, Z_ - zt)), .6).astype(np.float32), M["noir"], 16000)]
        o += semelle(v, g.D, "sombre", 3.6, 7.0, 2.0)
        o.append(plaque(v, F, .3, 2.0, np.maximum(Z_ - zt - .3, zt - 8.5 + 2.0 * np.sin(an * 7) - Z_), "pourpre", 6000))
        for i, z0 in enumerate((14, 26)):                   # deux plaques de tibia
            Q = (F - .5 - i * .5 - np.clip(Z_ - z0 - 6, 0, 9) * .08).astype(np.float32)
            R = np.maximum(np.maximum(Z_ - z0 - 14 + fr * 3.5, z0 - Z_ + fr * 2), (fr - 1.75) * 9)
            o.append(plaque(v, Q, .3, 2.0, R, "fer", 7000, .7))
            for s in (1, -1):
                for zz in (4, 9):
                    P = v.onto(Q, [(0, 3, z0 + zz - 2)], (s * .93, -.36, 0), 1.8)[0]
                    o.append(boule(P, 1.35, "fil", 2))
        for i in range(3):                                  # lames du pied
            q = Y_ + 26 - i * 8.0 - (Z_ - 8) * .35 + .025 * X_ ** 2
            Q = (F - .5 - (2 - i) * .4).astype(np.float32)
            o.append(plaque(v, Q, .2, 1.9, np.maximum(np.maximum(-q if i else -9 + 0 * q, q - 9.0), 3.2 - Z_), "fer", 4500, .5))
        for z in (12.0, 40.0):                              # sangles rouges
            o.append(plaque(v, F, .8, 2.6, np.abs(Z_ - z - .18 * (Y_ - 3)) - 1.9, "pourpre", 3500, .4))
        o += lame_yz([(-5, 13), (-13, 17), (-20, 26), (-22.5, 38), (-19, 50), (-15.5, 56), (-13, 47), (-6, 44)], [(-13, 17), (-20, 26), (-22.5, 38), (-19, 50), (-15.5, 56)], 1.9, "fer", "fil", lim=6.4, pente=.26, faces=16000)       # couperet du tibia
        o += lame_yz([(-22, 6), (-30, 2.6), (-41, 5), (-51, 15), (-39, 14), (-28, 17)], [(-22, 3), (-30, 2.6), (-41, 5), (-51, 15)], 2.0, "fer", "fil", lim=4.0, pente=.30, faces=12000)       # eperon de pointe
        o += lame_yz([(8, 26), (15, 29), (24, 38), (27, 50), (18, 43), (8, 40)], [(15, 29), (24, 38), (27, 50)], 1.7, "fer", "fil", lim=3.6, pente=.30, faces=10000)      # lame du mollet
        o.append(tu([(0, 10.5, 12), (0, 17, 13), (0, 22.5, 12.4)], [2.6, 2.0, 1.7], 10, "fer", 12))      # molette rouge
        for i in range(8):
            a = i * PI / 4 + .2
            o.append(epine_((0, 25.0, 12.4), (0, math.cos(a), math.sin(a)), 10.0, 2.0, "sangv"))
        o.append(boule((0, 25, 12.4), (2.4, 3.0, 3.0), "fer", 3))
        return o
    A, Z = une(0), une(2)
    TA, TZ = ((-2, -12, -25), (0, 0, -66), 1.0), ((15, 18, -18), (0, 0, -52), .98)
    tr(A, TA), tr(Z, TZ)
    TR = (((4, 0, -3), (0, 4, 0), 1.0),)
    o = tr(A + Z, *TR)
    vue(52, 34, 10)
    r_ = [pt((0, 25, 12.4), q, *TR) for q in (TA, TZ)]

    def av(T):
        T.assombrit(np.exp(-((X + .02) / .95) ** 2 - ((Y + .64) / .13) ** 2) * .7)
        for q in r_:
            halo(T, q, .34, (1.3, .05, .03), .32, 1.5)

    def ap(T):
        for q in r_:
            halo(T, q, .15, (1.7, .10, .06), .40, 1.4)
        etincelles(T, 20, r_[0], .5, FEU, 5, 30, .8, .005, .04, 2.0)
    peindre("I61", o, (.44, .36, .40), 73, (1, .95, .92), 4.4, (1, .26, .20), 6, (.80, .84, 1), 8, (.135, .12, .135), k=1.3, expo=1.52, av=av, ap=ap)


def epine_(p, d, l, r, mat):
    return OB.epine(p, d, l, r, mat, (0, 0, 0))


def i62():
    """Pas de l'archimage : bottes de sorcier, runes violettes ardentes."""
    base(nuit=((.026, .016, .070), dict(cloth=1, lo=.26, hi=3.2, bump=.35, bump_scale=1.2, scale=.07, edge=1.2)), revers=((.085, .030, .200), dict(cloth=1, lo=.30, hi=2.4)), ember=((.86, .16, 1.0), dict(glow=1, hi=1.8)))
    argent("silver", (.330, .325, .400), .28)
    cuir("sombre", (.030, .022, .044), hi=3.0)
    gemme("amet", (.06, .005, .14), (.62, .10, 1.0), (1, .74, 1), 2.8)

    def une(seed):
        v, g = chausse(54, [12.6, 9.8, 7.8, 7.2], [(0, -8, 7.0), (0, -20, 5.4), (0, -32, 4.6), (0, -42, 8.0), (0, -47, 14)], [7.0, 7.2, 6.4, 4.8, 3.2, .4], -52, lx=20)
        X_, Y_, Z_ = v.X, v.Y, v.Z
        an, fr = np.arctan2(Y_ - 3, X_), np.abs(np.arctan2(X_, -(Y_ - 3)))
        pied = sstep(-14, -22, Y_)
        pli = 1.8 * np.abs(np.sin(Z_ * .30 + 1.3 * np.sin(an + seed))) * np.exp(-((Z_ - 20) / 10) ** 2) * (1 - pied) + .6 * np.abs(np.sin((Y_ + Z_ * .6) * .45)) * sstep(-4, -12, Y_)
        F = (g.D + pli).astype(np.float32)
        zt = 50 + 8.0 * np.abs(np.cos(an * 2.5 + .8)) ** 1.5
        G = (F - np.clip((Z_ - 38) * .26, 0, 4.6)).astype(np.float32)
        o = [v.mesh(smax(G, B(v, np.maximum(.8 - Z_, Z_ - zt)), .5).astype(np.float32), M["nuit"], 24000)]
        o.append(v.mesh(smax((g.D - 1.4).astype(np.float32), B(v, np.maximum(np.maximum(Z_ - 2.8, .2 - Z_), -33 - Y_)), .4).astype(np.float32), M["sombre"], 4000))
        o.append(v.mesh(smax((g.D - 1.6).astype(np.float32), B(v, np.maximum(np.maximum(Z_ - 6.5, .2 - Z_), 4 - Y_)), .4).astype(np.float32), M["sombre"], 2500))
        zb = zt - 9.0
        o.append(plaque(v, G, .4, 1.8, np.maximum(Z_ - zt - .3, zb - Z_), "revers", 8000))
        o.append(filet(v, G, 1.7, zb + .4 - Z_, .80, "silver", 5000))
        o.append(filet(v, G, 1.5, zt - Z_, 1.05, "silver", 5000))
        o.append(filet(v, F, .6, Z_ - 4.4, .60, "silver", 4000, -32 - Y_))
        o.append(plaque(v, F, .4, 1.8, np.abs(Z_ - 12.5 - .25 * (Y_ - 3)) - 1.9, "revers", 3500, .4))
        for s in (1, -1):                                   # pointe et talon ferres d'argent
            o.append(v.mesh(smax((g.D - 1.0).astype(np.float32), B(v, Y_ + 38 + .3 * Z_), .4).astype(np.float32), M["silver"], 3000)) if s > 0 else None
        for i, (y, z, t) in enumerate(((3.2, 30.0, 7.0), (4.4, 17.5, 3.2), (-9.0, 10.0, 3.0), (-20.5, 7.0, 2.5))):       # runes, plus grandes que celles du sorcier
            for s in (1, -1):
                for k in signe((0, 2, 1, 3)[i], t, .145 * t, "ember"):
                    P = getV(k)
                    W = v.onto(g.D if i else F, np.stack([0 * P[:, 0], y + s * P[:, 0], z + P[:, 1]], 1), (s, 0, 0), .8, 34)
                    W[:, 0] += s * P[:, 2] * .8
                    setV(k, W)
                    o.append(k)
        P = v.onto(F, [(0, -5.5, 10.4)], (-.75, -.66, 0), 2.4)[0]
        o.append(boule(P, 3.0, "amet", 3))
        return [q for q in o if q]
    A, Z = une(0), une(2)
    TA, TZ = ((-3, -13, -26), (0, 0, 70), 1.0), ((-20, 20, -17), (0, 0, 54), 1.0)
    tr(A, TA), tr(Z, TZ)
    TR = (((2, 0, -4), (0, 3, 0), 1.06),)
    o = tr(A + Z, *TR)
    vue(53, 32, 9)
    VIO = teinte((.80, .16, 1.0))
    R_ = [[pt((-10, y, z), q, *TR) for y, z in ((3.2, 31), (4.4, 19), (-9, 10), (-20.5, 7))] for q in (TA, TZ)]
    H_ = [pt((0, 3, 53), q, *TR) for q in (TA, TZ)]

    def av(T):
        T.assombrit(np.exp(-((X + .02) / .95) ** 2 - ((Y + .68) / .13) ** 2) * .7)
        for q in H_[::-1]:                                  # le feu violet sort de la tige
            feu(T, langues(q + (0, -.08), 92, 9, .46, .085, .34, int(abs(q[0]) * 100), .25, .09), VIO, 5, .07, .95, 2.4, .55, .5, .95)

    def ap(T):
        for k_, L in zip((1.0, .7), R_):
            for i, q in enumerate(L):
                halo(T, q, (.20, .11, .10, .08)[i], (1.2, .20, 1.7), .22 * k_, 1.4)
        for i, l in ((0, .22), (3, .12)):         # les runes brulent
            q = R_[0][i]
            feu(T, langues(q + (0, l * .3), 95, 4, l, l * .15, .35, 7 + i, .3, l * .25), VIO, 9 + i, .04, .75, 3.0, .6, .12, .70)
        etincelles(T, 34, (-.1, -.1), 1.0, (.85, .30, 1), 5, 90, .7, .005, .035, 2.1)
    peindre("I62", o, (.50, .16, .85), 74, (1, .94, .95), 4.4, (.62, .30, 1), 4.5, (.60, .70, 1), 7, (.110, .105, .16), k=1.2, expo=1.62, av=av, ap=ap)


def i63():
    """Marche de citadelle : solerets de pierre et de fer, une tourelle a la cheville."""
    base(feu_=((1.0, .50, .10), dict(glow=1, hi=1.8)))
    roche("pierre", (.225, .195, .150), mousse=.25)
    roche("pierre2", (.110, .105, .102), mousse=.10)
    acier("fer", (.120, .128, .155), .36, .28, 2.5, edge=2.4, bump=.4, ao=9)
    laiton("bronze", (.360, .215, .078), .36)
    cuir("sombre", (.060, .038, .028), hi=2.6)

    def une(m, seed, tour):
        v, g = chausse(42, [11.4, 10.6, 9.4, 9.0], [(0, -8, 8.6), (0, -20, 7.2), (0, -30, 5.8)], [8.6, 9.4, 9.2, 6.4], -42, pas=.55, lx=22)
        X_, Y_, Z_ = v.X * m, v.Y, v.Z
        an, fr = np.arctan2(Y_ - 3, X_), np.arctan2(X_, -(Y_ - 3))
        n = bruit_v(v, 9, 1.3, seed, 4) + .7 * bruit_v(v, 3.2, 1.0, seed + 5)
        o = [v.mesh(smax((g.D + .8).astype(np.float32), B(v, np.maximum(1.2 - Z_, Z_ - 40)), .5).astype(np.float32), M["sombre"], 9000)]
        o += semelle(v, g.D, "fer", 3.4, 6.0, 2.6)
        # assises de pierre autour de la tige, joints alternes, creneaux en haut
        for i, (z0, z1) in enumerate(((9.5, 19), (19.8, 29), (29.8, 38.5))):
            k = 5
            j_ = np.abs(((fr / (2 * PI) * k + .5 * (i % 2)) % 1) - .5) * 2 * PI / k * 10      # 0 au joint... milieu a l'oppose
            j_ = (PI / k) * 10 - j_
            Q = (g.D + n - .9 - i * .5).astype(np.float32)
            R = np.maximum(np.maximum(Z_ - z1, z0 - Z_), .95 - j_)
            o.append(v.mesh(plate((Q - 1.3 * np.clip(-R / 3.0, 0, 1)).astype(np.float32), -.6, 1.6, B(v, R), 1.1).astype(np.float32), M["pierre"], 14000))
        cr = np.cos(fr * 5 + .6) > -.05
        Q = (g.D + n - 2.4).astype(np.float32)
        o.append(v.mesh(plate(Q, -1.6, 1.8, B(v, np.maximum(Z_ - np.where(cr, 47.5, 42.5), 39.2 - Z_)), .9).astype(np.float32), M["pierre"], 9000))
        for z in (19.4, 39.0):                              # cerclages rivetes
            o.append(plaque(v, g.D, 1.6, 4.2, np.abs(Z_ - z) - 1.7, "fer", 5000, .5))
            for q in np.radians([-130, -85, -40, 0, 40, 85, 130]):
                P = v.onto(g.D, [(0, 3, z)], (math.sin(q), -math.cos(q), 0), 4.2)[0]
                o.append(boule(P, 1.25, "bronze", 2))
        for i in range(6):                                  # le pied : lames de fer qui se chevauchent
            y1 = 2.0 - i * 5.6
            q = Y_ - y1 - (Z_ - 8) * .38 + .026 * X_ ** 2
            Q = (g.D + n * .3 - 1.0 + .22 * np.clip(-q, 0, 7)).astype(np.float32)
            R = np.maximum(np.maximum(q, -q - (7.4 if i < 5 else 34)), 3.6 - Z_)
            o.append(v.mesh(plate(Q, -.8, 1.5, B(v, R), .6).astype(np.float32), M["fer"], 9000))
            if i < 5:
                for s in (1, -1):
                    P = v.onto(Q, [(0, y1 - 1.6, 6.6)], (s, 0, .1), 1.6, 34)[0]
                    o.append(boule(P, 1.35, "bronze", 2))
        if tour:                                            # la tourelle
            c, r = AXE((-m * 17.5, 5.0, 0)), 10.0
            t = [bosse_(lathe([(.01, 7), (3, 7.5), (r * .92, 13), (r, 16), (r, 33.5), (r * 1.22, 36), (r * 1.22, 39.5), (r * .95, 39.5), (r * .95, 37), (.01, 37)], 60, M["pierre"]), .7, 4, seed)]
            for i in range(7):
                a = i * 2 * PI / 7 + .2
                b = block(5.8, 4.0, 6.4, 40 + i, M["pierre"], 7, .6)
                t.append(place(place(b, (0, -r * 1.06, 38.6)), (0, 0, 0), (0, 0, math.degrees(a))))
            for z in (17, 23, 29):                          # joints des pierres
                t.append(rond(r + .1, .32, "sombre", (0, 0, z), (0, 0, 0), n=50, seg=6))
            t.append(rond(r + .5, 1.2, "fer", (0, 0, 14.4), (0, 0, 0), n=50, seg=9))
            for a in (-62, 0, 62):                          # meurtrieres eclairees
                q = relief([(-1.4, 19), (1.4, 19), (1.4, 26), (0, 28.6), (-1.4, 26)], .5, "feu_", 1.0, .3, faces=600, base_=.6)
                t.append(place(place(q, (0, -r + .2, 0)), (0, 0, 0), (0, 0, a - m * 42)))
                e = relief([(-2.6, 17.6), (2.6, 17.6), (2.6, 26.6), (0, 30.8), (-2.6, 26.6)], .5, "pierre2", 1.0, .35, faces=900, base_=.6)
                t.append(place(place(e, (0, -r + .75, 0)), (0, 0, 0), (0, 0, a - m * 42)))
            t.append(tu([(0, 0, 37), (0, 0, 60)], [1.0, .6], 7, "fer"))
            G = AXE([[(-.4 - i * 1.9, .8 * math.sin(i * .8) * i * .18, 58 - k * 3.3 - (i * .30 if k == 0 else -i * .20)) for k in range(4)] for i in range(10)], float)
            t.append(cloth(G, "fanion", None, thick=.35))
            o += pose(t, tuple(c))
        return o
    M["fanion"] = None
    mk("fanion", (.420, .040, .020), .85, edge=.7, lo=.4, hi=1.8)
    A, Z = une(1, 3, True), une(1, 8, False)
    TA, TZ = ((-3, -13, -25), (0, 0, 60), 1.0), ((-2, 24, -19), (0, 0, 50), .96)
    tr(A, TA), tr(Z, TZ)
    TR = (((2, 0, -4), (0, -3, 0), 1.12),)
    o = tr(A + Z, *TR)
    vue(53, 34, 13)
    c = pt((-20, 2, 23), TA, *TR)

    def ap(T):
        halo(T, c, .20, (1.6, .66, .12), .55, 1.4)
        etincelles(T, 14, c, .6, FEU, 5, 90, .8, .005, .03, 1.8)
    peindre("I63", o, (.46, .52, .60), 75, (1, .95, .86), 3.8, (1, .74, .48), 6, (.52, .74, 1), 8, (.115, .12, .145), k=1.4, expo=1.48, ap=ap, dc=(-.35, -.50, .85),
            av=lambda T: T.assombrit(np.exp(-((X + .02) / .95) ** 2 - ((Y + .68) / .13) ** 2) * .75))


def i64():
    """Marche de l'eclipse : bottes d'argent, un disque de lune noire couronne de lumiere."""
    base(nuit=((.012, .016, .045), dict(cloth=1, lo=.28, hi=3.2)), perle_=((.62, .82, 1.0), dict(glow=1, hi=1.5)))
    argent("silver", (.330, .355, .430), .26, lo=.28, hi=2.0, edge=2.0)
    cuir("sombre", (.018, .020, .040), hi=3.4)
    gemme("lune", (.02, .06, .22), (.26, .52, 1.0), (.95, .98, 1), 2.4)

    def une(seed):
        v, g = chausse(58, [10.8, 9.6, 7.2, 6.6], [(0, -7, 8.6), (0, -17, 6.2), (0, -27, 4.2), (0, -37, 4.4)], [6.6, 6.8, 5.8, 3.8, .5], -44, .95, .5, 3.6, 17)
        X_, Y_, Z_ = v.X, v.Y, v.Z
        an, fr = np.arctan2(Y_ - 3.4, X_), np.abs(np.arctan2(X_, -(Y_ - 3.4)))
        F = (g.D + .8 * np.abs(np.sin(Z_ * .50 + 1.4 * np.sin(an + seed))) * np.exp(-((Z_ - 18) / 6) ** 2) + bruit_v(v, 7, .4, seed)).astype(np.float32)
        zt = 50 + 10.0 * np.exp(-(fr / .8) ** 2)
        G = (F - np.clip((Z_ - 44) * .18, 0, 3.0)).astype(np.float32)
        o = [v.mesh(smax(G, B(v, np.maximum(1.2 + 3.0 * sstep(-20, -6, Y_) - Z_, Z_ - zt)), .5).astype(np.float32), M["sombre"], 18000)]
        o.append(v.mesh(smax((g.D - 1.2).astype(np.float32), B(v, np.maximum(np.maximum(Z_ - 3.0 - 3.2 * sstep(-20, -4, Y_), .2 + 2.6 * sstep(-20, -4, Y_) - Z_), Y_ - 12)), .4).astype(np.float32), M["silver"], 4000))
        o.append(tu([(0, 7.2, 6.5), (0, 7.6, 3), (0, 7.6, .2)], [4.6, 3.4, 2.8], 18, "silver", 12))
        for i in range(4):                                  # greves en croissants superposes
            z0 = 14 + i * 10.0
            c = z0 + 7.5 * (1 - fr / 1.2)
            Q = (F - .5 - i * .45).astype(np.float32)
            R = np.maximum(np.maximum(Z_ - c - 9.5 + fr * 1.5, c - Z_ - 1.0), (fr - 1.65) * 9)
            o.append(plaque(v, Q, .3, 1.9, np.maximum(R, Z_ - zt), "silver", 7000, .7))
        for i in range(3):
            q = Y_ + 29 - i * 8.0 - (Z_ - 8) * .4 + .03 * X_ ** 2
            o.append(plaque(v, (F - .4 - (2 - i) * .35).astype(np.float32), .2, 1.6, np.maximum(np.maximum(-q if i else -9 + 0 * q, q - 9), 3.4 - Z_), "silver", 4500, .5))
        o.append(filet(v, G, 1.8, zt - Z_, 1.15, "silver", 4500))
        P = v.onto(F, [(0, 1.0, 43)], (.80, -.60, 0), 2.6)[0]
        for k, (z, t) in enumerate(((43, 2.9), (33.5, 2.2), (25.5, 1.7))):       # phases de lune sur le tibia
            P = v.onto(F, [(0, 1.0, z)], (.80, -.60, 0), 2.8)[0]
            o.append(boule(P, t, "lune", 3))
        for z in (17.0,):
            o.append(plaque(v, F, .5, 2.0, np.abs(Z_ - z + 3 - .25 * (Y_ - 3)) - 1.6, "nuit", 3000, .3))
        return o
    A, Z = une(2), une(6)
    TA, TZ = ((-3, -12, -28), (0, 0, -66), 1.0), ((15, 14, -24), (0, 0, -56), .98)
    tr(A, TA), tr(Z, TZ)
    TR = (((-2, 0, -3), (0, 4, 0), .90),)
    o = tr(A + Z, *TR)
    vue(51, 32, 6)
    im_c = AXE((.02, .08))
    R0 = .70

    def av(T):
        q = np.hypot(X - im_c[0], Y - im_c[1])
        a = np.arctan2(Y - im_c[1], X - im_c[0])
        co = np.clip(.55 + 1.3 * bruit(np.cos(a) * 3.2, np.sin(a) * 3.2, 4, 5, z=q * .8), 0, 1.4)
        T.ajoute(np.exp(-np.maximum(q - R0, 0) / (.055 + .13 * co)) * (.35 + .9 * co) * 1.1, (.45, .78, 1.6))
        T.ajoute(np.exp(-np.maximum(q - R0, 0) / .030) * 1.1, (1.3, 1.7, 2.3))
        n = np.clip(.5 + 1.2 * bruit(X * 3.4, Y * 3.4, 5, 11), 0, 1)
        d = AXE((.004, .005, .012)) + AXE((.020, .026, .052)) * n[..., None] ** 2 + AXE((.05, .09, .20)) * (sstep(R0 - .20, R0, q) ** 3)[..., None]
        T.couvre(d.astype(np.float32), sstep(R0 + .006, R0 - .008, q))
        etoile(T, im_c + R0 * AXE((math.cos(.85), math.sin(.85))), .30, (1.9, 2.3, 2.9), 1.1, 0, .07)      # l'anneau de diamant
        T.assombrit(np.exp(-((X + .02) / .85) ** 2 - ((Y + .74) / .10) ** 2) * .6)

    def ap(T):
        for z in (43, 33.5, 25.5):
            halo(T, pt((8, -6, z), TA, *TR), .07, (.7, 1.2, 2.2), .5, 1.4)
        r = np.random.default_rng(4)
        for i in range(16):
            p = r.uniform(-.96, .96, 2)
            if np.hypot(*(p - im_c)) > .86:
                halo(T, p, r.uniform(.006, .013), (1.4, 1.8, 2.6), r.uniform(.5, 1.1), 1.4)
    peindre("I64", o, (.30, .40, .85), 76, (.97, .98, 1), 3.9, (.42, .62, 1), 8, (.80, .90, 1), 9, (.095, .115, .175), k=1.1, expo=1.50, av=av, ap=ap)


def i65():
    """Pas de l'oracle : les bottes du sage flottent, cernees d'anneaux de sabliers."""
    mats_sage()
    cuir("prune", (.200, .165, .300), hi=2.0, bump=.6)
    cuir("prune2", (.115, .020, .165), hi=2.3)
    A, Z = botte_sage(1, 0, False), botte_sage(1, 2, False)
    tr(A, ((0, 3, -26), (12, 0, 0), 1.0), ((0, 0, 0), (0, 0, 40), 1.0), ((-11, -8, 3), (0, 0, 0), 1.06))
    tr(Z, ((0, 3, -26), (-10, 0, 0), 1.0), ((0, 0, 0), (0, 0, 52), 1.0), ((15, 11, 12), (0, 0, 0), 1.0))
    o = A + Z
    for R, w, c, r, n, h, p in ((43, 1.7, (1, 0, -10), (9, 10, 0), 5, 9.4, .33),):       # un seul anneau : les bottes restent lisibles
        k = [rond(R, w, "gold", (0, 0, 0), (0, 0, 0), n=110, seg=10), rond(R - 3.4, w * .5, "gold", (0, 0, 0), (0, 0, 0), n=110, seg=7)]
        for i in range(48):
            a = i * PI / 24
            k.append(tu([(math.cos(a) * (R - 3.4), math.sin(a) * (R - 3.4), 0), (math.cos(a) * R, math.sin(a) * R, 0)], w * .40, 5, "gold"))
        for i in range(n):
            a = i * 2 * PI / n + p - PI / 2
            k += pose(sablier(h, h * .56), (math.cos(a) * R, math.sin(a) * R, 0), (0, 0, math.degrees(a)))
        o += tr(k, (c, r, 1.0))
    TR = (((0, 0, 0), (0, 9, 0), 1.0),)
    tr(o, *TR)
    vue(52, 32, 12)

    def av(T):
        halo(T, (0, -.55), .70, (1.1, .62, .20), .55, 1.6, .5)
        rayons(T, (0, -.75), (1.3, .80, .30), .55, 5, 4, 1.2)
        anneau(T, (0, -.80), .55, .05, (1, .72, .30), .22, .6, 4, .3)

    def ap(T):
        etincelles(T, 30, (0, -.6), 1.3, (1, .76, .34), 5, 90, .55, .005, .035, 1.9)
    peindre("I65", o, (.62, .46, .95), 77, (1, .96, .90), 3.6, (1, .74, .36), 7, (.80, .70, 1), 8, (.12, .11, .155), k=1.15, expo=1.45, av=av, ap=ap, foyer=(0, -.2))

# ================================================================== 66 a 73
def i66():
    """Perle de jouvence : perle rose nacree dans une serre d'argent."""
    base()
    argent("silver", (.300, .325, .390), .24, lo=.24, hi=2.1, edge=2.0)
    acier("noir", (.070, .078, .105), .30, .34, 2.8)
    nacre("perle", 1.0, .10)
    zc, R = 10.0, 21.0
    e = boule((0, 0, zc), R, "perle", 6)
    N = (getV(e) - (0, 0, zc)) / R
    w = fbm(N * 1.6 + 3, 4, 5)
    t = N[:, 2] * 1.3 + N[:, 0] * .8 + w * 1.6
    c = AXE((.66, .085, .200))[None] * (1 + .25 * np.sin(t * 5))[:, None]
    for k, col, d in ((2.2, (.20, .42, .70), .4), (3.1, (.95, .52, .34), 2.2), (1.7, (.56, .16, .66), 4.0)):       # reflets de nacre
        m = np.clip(np.sin(t * k + d + w * 3), 0, 1) ** 3 * .55
        c = c * (1 - m)[:, None] + AXE(col) * m[:, None]
    fr = np.clip(1 + N[:, 1] * .92, 0, 1)                    # le bord de la bille rosit et s'assombrit
    c = c * (1 - .62 * fr ** 2.2)[:, None] + AXE((.50, .04, .20)) * (.35 * fr ** 2.2)[:, None]
    set_col(e, "peint", np.concatenate([np.clip(c, 0, 1), (.16 + .16 * (1 - fr))[:, None]], 1).astype(np.float32))
    o = [e]
    for a, h, k in ((-152, 38, 1.0), (-34, 30, 1.0), (30, 52, .95), (150, 56, .95), (90, 46, .9)):       # les doigts de la serre
        q = math.radians(a)
        f = np.radians(np.linspace(-84, h, 40))
        r = R + 2.8 - 1.2 * np.linspace(0, 1, 40)
        P = np.stack([np.cos(q) * np.cos(f) * r, np.sin(q) * np.cos(f) * r, zc + np.sin(f) * r], 1)
        s = np.linspace(0, 1, 40)
        o.append(tu(P, (4.6 - 1.7 * s + .85 * np.abs(np.sin(s * PI * 3.2 + .4)) ** 3 + .12 * np.sin(s * 70)) * k, 14, "silver"))
        T_ = (P[-1] - P[-4]) / np.linalg.norm(P[-1] - P[-4])
        n = (P[-1] - (0, 0, zc)) / np.linalg.norm(P[-1] - (0, 0, zc))
        o.append(horn([P[-3], P[-1] + T_ * 5 + n * 2.4, P[-1] + T_ * 11 + n * 1.0, P[-1] + T_ * 15 - n * 4.0], 3.5 * k, .12, "noir", 24, 12))
        o.append(boule(P[-2], 3.7 * k, "silver", 3))
    pr = [(4.0, -13), (6.4, -14.6), (6.0, -18), (4.2, -21), (4.0, -30), (5.4, -34), (7.6, -36), (7.6, -39.5), (5.0, -41.5), (3.4, -43)]
    o.append(bosse_(lathe(pr, 40, M["silver"], cap=False), .25, 4))
    for i in range(5):                                      # ecailles de la patte
        o.append(rond(4.6, .9, "silver", (0, 0, -21.6 - i * 2.4), (7, 0, 0), n=36, seg=8))
    o.append(rond(5.0, 1.4, "silver", (0, 0, -47.6), n=40, seg=9))
    TR = (((0, 0, 1), (0, 0, 9), 1.0), ((0, 0, -1), (7, 17, 0), .98))
    tr(o, *TR)
    vue(52, 30)
    c = pt((0, 0, zc), *TR)

    def av(T):
        halo(T, c, .55, (.9, .16, .40), .28, 1.6)

    def ap(T):
        halo(T, c + (-.14, .15), .07, (2.8, 2.3, 2.5), .75, 1.3)
        halo(T, c + (.12, -.14), .20, (1.3, .32, .55), .22, 1.6)
        etoile(T, c + (-.14, .15), .13, (2.4, 2.0, 2.2), .7, 10, .08)
        r = np.random.default_rng(6)
        for i in range(20):
            p = c + r.normal(size=2) * (.55, .5)
            halo(T, p, r.uniform(.007, .015), (2.6, 1.4, 1.9), r.uniform(.5, 1.2), 1.4)
    peindre("I66", o, (.16, .50, .50), 78, (1, .97, .95), 3.5, (1, .42, .62), 5, (.45, .90, .95), 7, (.115, .125, .14), k=1.45, expo=1.32, av=av, ap=ap, spp=80)


def i67():
    """Charme de fee : une petite fee de verre bleu, suspendue a sa chaine."""
    base(coeur_=((.75, .95, 1.0), dict(glow=1, hi=1.6)))
    argent("silver", (.420, .450, .520), .24)
    gemme("bleu", (.010, .16, .50), (.16, .66, 1.0), (.90, 1.0, 1), 1.8, .05, .05, .30)
    gemme("bleu2", (.002, .020, .14), (.020, .18, .72), (.60, .85, 1), 1.8, .05, .05, .35)
    nacre("aile_", 1.0, .12)
    o = []
    HAUT = [(2.5, 7), (8, 24), (19, 41), (33, 50), (43, 46), (44, 32), (35, 17), (20, 7), (8, 2)]
    BAS = [(2.5, 1), (14, 3), (27, -4), (34, -16), (31, -29), (22, -33), (14, -24), (8, -12), (3, -5)]
    for s in (1, -1):
        for pts, y, vv in ((HAUT, 5.0, [[(4, 6), (16, 22), (30, 43)], [(4, 6), (20, 19), (40, 38)], [(4, 5), (20, 11), (36, 22)], [(12, 17), (17, 28), (22, 40)]]), (BAS, 3.0, [[(4, -1), (16, -8), (29, -20)], [(4, -1), (14, -14), (24, -29)], [(6, 0), (18, -1), (28, -8)]])):
            L = lisse2(pts, 90, True)
            if s < 0:
                L = L[::-1] * (-1, 1)
            q = relief([tuple(p) for p in L], 1.1, "aile_", .5, .45, faces=9000, base_=.35)
            V = getV(q)
            r = np.hypot(V[:, 0], V[:, 2]) / 52
            d = np.sqrt(((V[:, None, ::2] - L[None, ::2]) ** 2).sum(-1).min(1))
            n = fbm(V / 9 + 5, 4, 7)
            b = np.exp(-(d / 3.2) ** 1.4)
            c = AXE((.004, .022, .16)) + (AXE((.015, .20, .62)) - AXE((.004, .022, .16))) * np.clip(r * 1.15 + n * .9, 0, 1)[:, None]
            c = c + (AXE((.30, .74, 1.0)) - c) * np.clip(b * .75 + .30 * np.clip(n * 2 - .2, 0, 1), 0, 1)[:, None]
            c = np.where((np.sin(V[:, 0] * .8 + 1) * np.sin(V[:, 2] * .8) > .93)[:, None], AXE((.9, .98, 1)), c)
            set_col(q, "peint", np.concatenate([np.clip(c, 0, 1), (.06 + .22 * b + .08 * r)[:, None]], 1).astype(np.float32))
            k = [q, tu([(x, -.4, z) for x, z in np.r_[L, L[:1]]], .72, 7, "silver")]
            for v_ in vv:
                k.append(tu([(s * x, -1.3, z) for x, z in v_], [.75, .5, .15], 6, "silver", 16))
            pose(k, (0, 0, 0), (0, 0, s * 15))
            o += pose(k, (0, y, 0))
    v = Vol((-14, -14, -40), (14, 12, 34), .36)
    v.add(ell((0, -1, 20.5), (6.0, 5.8, 6.8)))
    v.add(limb([(0, 0, 15), (0, 0, 11)], [2.1, 2.2], 6), 1)
    v.add(limb([(0, 0, 10.5), (0, -.4, 5.5), (0, 0, 0), (0, 0, -3)], [4.2, 4.0, 2.9, 3.6], 20, ((0, 1, 0), .78)), 1.4)
    v.add(mir(ell((1.9, -2.6, 7.6), (1.9, 1.8, 1.9))), .8)
    v.add(mir(limb([(2.0, 0, -4), (2.4, -1.4, -15), (1.6, -.4, -26), (1.0, -1.8, -35)], [3.2, 2.6, 1.8, .5], 24)), 1)
    v.add(mir(limb([(4.4, 0, 9.6), (7.4, -2.0, 4.6), (5.6, -7.0, 1.4), (2.6, -9.0, 2.6)], [1.6, 1.4, 1.2, 1.1], 20)), .8)
    D = v.D
    o.append(v.mesh(D, M["bleu"], 26000))
    w = Vol((-14, -12, 8), (14, 14, 40), .36)               # chevelure et chignon
    h = w.full(ell((0, .6, 22.0), (7.2, 6.8, 7.6))) + .35 * np.sin(np.arctan2(w.X, w.Y) * 16 + w.Z * .4)
    face = w.full(ell((0, -7.4, 18.6), (5.4, 5.0, 6.6)))
    w.D = smax(h.astype(np.float32), (-face).astype(np.float32), .5).astype(np.float32)
    w.add(ell((0, 1.5, 31.5), (4.0, 4.0, 3.7)), .8)
    w.add(mir(limb([(6.2, -1.5, 20), (7.8, -2, 14), (6.8, -2.4, 9.5)], [1.6, 1.2, .15], 14)), .8)
    o.append(w.mesh(w.D, M["bleu2"], 14000))
    for s in (1, -1):                                       # yeux clos, sourire
        P = v.onto(D, [(s * (1.2 + 3.0 * t), 0, 20.6 - 1.3 * math.sin(t * PI)) for t in np.linspace(0, 1, 9)], (0, -1, 0), .05)
        o.append(tu(P, [.10, .40, .12], 6, "bleu2"))
        o.append(horn([(s * 5.6, 0, 20.5), (s * 8.2, .4, 23.0), (s * 11.0, 1.0, 26.5)], 1.6, .1, "bleu", 14, 9))
    for i in range(9):                                      # jupe de petales
        a = i * 2 * PI / 9 + .35
        l = 15.5 + 2.2 * (i % 2)
        q, *_ = lame([(0, 0), (4.6, -l * .35), (7.0, -l * .70), (8.6, -l)], [2.4, 4.2, 3.6, .1], [2.4, 4.2, 3.6, .1], [.7, .7, .5, .1], "bleu2" if i % 2 else "bleu", 24, False)
        pose([q], (0, 0, 0), (0, 0, -90))                   # x : rayon ; la largeur doit passer en tangent
        P = getV(q)
        x0 = np.interp(-P[:, 2], [0, l * .35, l * .7, l], [0, 4.6, 7.0, 8.6])
        P = np.stack([x0 + 2.4 + P[:, 1], P[:, 0] - x0, P[:, 2] - 1.6], 1)
        setV(q, P)
        o.append(pose([q], (0, 0, 0), (0, 0, math.degrees(a)))[0])
    o.append(rond(3.9, .85, "silver", (0, 0, -1.4), (0, 0, 0), n=40, seg=8, ecr=.9))
    o.append(boule((0, -10.4, 3.2), 2.9, "coeur_", 3))
    k = [bosse_(lathe([(.01, 33.6), (2.6, 34.4), (3.4, 36), (2.2, 38), (.01, 38.4)], 24, M["silver"]), .1, 3), rond(3.7, 1.05, "silver", (0, 1.5, 41.6), n=36, seg=8)]
    o += k + chaine([(0, 1.5, 45.6), (6, 4, 52), (15, 6, 57), (28, 8, 60)], 2.0, .75, "silver", 3) + chaine([(0, 1.5, 45.6), (-7, 4, 51), (-17, 6, 55), (-30, 8, 57)], 2.0, .75, "silver", 5)
    TR = (((0, 0, -3), (0, 0, 0), .95), ((0, 0, -1), (0, 11, 0), 1.0))
    tr(o, *TR)
    point(place_pts(AXE([(0., -16, 3)]), *TR)[0], (.45, .85, 1), 4, 4)
    vue(52, 30)
    c = pt((0, -10, 3.2), *TR)

    def av(T):
        halo(T, c + (0, .12), .85, (.10, .28, 1.0), .50, 1.6)

    def ap(T):
        halo(T, c, .15, (.8, 1.7, 2.5), .28, 1.4)
        halo(T, c, .05, (2.4, 2.8, 3.0), .6, 1.3)
        r = np.random.default_rng(9)
        t = np.linspace(0, 1, 46)
        for i, q in enumerate(t):                           # poussiere de fee
            p = AXE((-.62 + 1.25 * q, -.66 - .20 * math.sin(q * PI) + .20 * q)) + r.normal(size=2) * .035
            halo(T, p, r.uniform(.006, .014), (1.5, 2.3, 2.8), r.uniform(.4, 1.2), 1.4)
        etoile(T, pt((30, 0, 44), *TR), .11, (1.6, 2.2, 2.8), .8, 12, .08)
    peindre("I67", o, (.36, .28, .80), 79, (1, .98, .96), 3.2, (.35, .60, 1), 5, (.70, .85, 1), 7, (.105, .115, .17), k=1.2, expo=1.28, av=av, ap=ap, detail=1.2)


def i68():
    """Gant d'adresse : cuir rouge, oeillets d'or, doigts prets a tout."""
    base(fil=((.92, .60, .22), dict(rough=.5, lo=.5, hi=1.4)), trou=((.012, .008, .010), dict(rough=.9)))
    cuir("rouge", (.330, .018, .016), lo=.26, hi=2.3, bump=.75, bump_scale=.7)
    cuir("rouge2", (.150, .010, .014), hi=2.5, bump=.6)
    laiton("gold", (.600, .340, .080), .26)
    v = Vol((-28, -13, -26), (36, 13, 54), .45)
    v.add(box((0, 0, 0), (12.0, 4.6, 11.5), 4.5))
    v.add(ell((1, -1.5, 4), (13.5, 6.6, 11)), 3)
    DO = [[(9, 0, 10), (13.5, -2.6, 23), (17, -2.0, 33), (19.5, .5, 41.5)], [(2.6, 0, 12), (4.6, -2.8, 27), (6.0, -2.2, 39), (6.6, .4, 48.5)], [(-4.0, 0, 11), (-6.6, -2.6, 25), (-9.0, -2.0, 36), (-10.8, .4, 44.5)], [(-9.6, 0, 7), (-15.0, -2.4, 18), (-19.4, -1.8, 26.5), (-22.8, .4, 33.5)]]
    RA = [[5.0, 4.7, 4.3, 3.5], [5.1, 4.8, 4.4, 3.6], [4.9, 4.6, 4.2, 3.4], [4.4, 4.1, 3.7, 3.0]]
    for p, r in zip(DO, RA):
        v.add(limb(p, r, 26), 1.6)
    PO = [(7, -1, -8), (17, -4, -4), (25, -5, 4.5), (30.5, -3.6, 14)]
    v.add(limb(PO, [6.6, 5.6, 4.9, 3.8], 26), 3)
    v.add(limb([(0, 0, -8), (0, 0, -24)], [10.6, 9.2], 10, ((0, 1, 0), .74)), 4)
    D = v.D + bruit_v(v, 6, .45, 3)
    for p in DO + [PO]:                                     # plis aux jointures
        S_ = spline(AXE(p, float), 60)
        for i, a in ((21, .42), (40, .36)):
            t = (S_[i + 1] - S_[i]) / np.linalg.norm(S_[i + 1] - S_[i])
            u = (v.X - S_[i][0]) * t[0] + (v.Y - S_[i][1]) * t[1] + (v.Z - S_[i][2]) * t[2]
            q = np.sqrt((v.X - S_[i][0]) ** 2 + (v.Y - S_[i][1]) ** 2 + (v.Z - S_[i][2]) ** 2)
            D = D + a * np.exp(-(q / 7.0) ** 4) * np.cos(np.clip(u / 1.25, -7.8, 7.8)) * np.exp(-(u / 3.4) ** 2)
    D = D.astype(np.float32)
    o = [v.mesh(np.maximum(D, -24 - v.Z).astype(np.float32), M["rouge"], 52000)]
    dv = (0, -1, 0)
    for p in DO + [PO]:                                     # une couture le long de chaque doigt
        S_ = spline(AXE(p, float), 60)
        for s in (1, -1):
            n = np.array((S_[-1] - S_[0])[[2, 1, 0]]) * (1, 0, -1)
            n /= np.linalg.norm(n)
            Q = v.onto(D, [tuple(q + n * s * 2.0 * (1 - .25 * i / 60)) for i, q in enumerate(S_[16:57])], dv, .15, 45)
            for i in range(0, 38, 4):
                o.append(tu([Q[i], (Q[i] + Q[i + 2]) / 2 + (0, -.25, 0), Q[i + 2]], [.22, .42, .22], 5, "fil", 5))
    for i, (x, z) in enumerate(((10.4, 13.5), (3.2, 15.5), (-4.6, 14.4), (-11.0, 10.4))):       # oeillets des phalanges
        c = v.onto(D, [(x, 0, z)], dv, .3, 45)[0]
        o += [place(lathe([(1.5, -.8), (3.1, -.3), (3.0, .8), (2.1, 1.3), (1.4, .7)], 26, M["gold"], cap=False), tuple(c), (90, 0, 0)), place(lathe([(.01, 0), (1.7, 0)], 16, M["trou"]), tuple(c + (0, -.1, 0)), (90, 0, 0))]
    # piece de cuir sombre sur le dos de la main, lacee
    R = np.maximum(np.abs(v.X - .2) - 7.4 - .10 * (v.Z + 6), np.maximum(v.Z - 8.5 + .05 * v.X ** 2, -23.5 - v.Z))
    o.append(plaque(v, D, .1, 1.3, np.maximum(np.maximum(R, 1.3 - np.abs(v.X - .2)), v.Y), "rouge2", 9000, .4))
    w = Vol((-23, -17, -52), (23, 17, -16), .5)             # manchette evasee
    r = np.interp(w.Z, [-50, -44, -34, -24, -17], [18.6, 17.4, 14.0, 11.2, 10.6]) + .5 * np.sin(np.arctan2(w.Y, w.X) * 7) * sstep(-26, -46, w.Z)
    q = np.hypot(w.X, w.Y / .74)
    C_ = ((q - r) * .86 + bruit_v(w, 6, .5, 8)).astype(np.float32)
    zb = -48 + .035 * w.X ** 2 * 0 - 2.0 * np.cos(np.arctan2(w.X, -w.Y) * 2)
    o.append(w.mesh(np.maximum(np.maximum(np.abs(C_) - 1.1, np.maximum(zb - w.Z, w.Z + 19)), np.where(w.Y < 0, 1.8 - np.abs(w.X - .2), -9)).astype(np.float32), M["rouge"], 18000))
    o.append(w.mesh(np.maximum(np.abs(C_ + 2.4) - .8, np.maximum(zb + 2 - w.Z, w.Z + 20)).astype(np.float32), M["trou"], 6000))
    ou = np.where(w.Y < 0, 1.8 - np.abs(w.X - .2), -9)
    o.append(plaque(w, C_, .6, 2.2, np.maximum(np.maximum(np.abs(w.Z - zb - 2.6) - 2.6, ou), -90), "rouge2", 8000, .4))
    for z_ in (0.4, 5.2):
        o.append(filet(w, C_, 2.2, w.Z - zb - z_, .62, "gold", 5000, ou))
    o.append(plaque(w, C_, .6, 2.4, np.maximum(np.abs(w.Z + 23.0) - 2.0, ou), "rouge2", 5000, .4))
    L_, R_ = [], []
    for z in (-43, -36.5, -30, -23.5):
        for s, K_ in ((1, R_), (-1, L_)):
            c = w.onto(C_, [(s * 5.4 + .2, 0, z)], dv, 1.5, 45)[0]
            K_.append(c)
            o += [place(lathe([(1.0, -.6), (2.3, -.2), (2.2, .7), (1.5, 1.0), (.9, .5)], 22, M["gold"], cap=False), tuple(c), (90, 0, 0)), place(lathe([(.01, 0), (1.2, 0)], 12, M["trou"]), tuple(c + (0, -.1, 0)), (90, 0, 0))]
    for z in (-15.5, -8.0, -.5):
        for s, K_ in ((1, R_), (-1, L_)):
            c = v.onto(D, [(s * 4.6 + .2, 0, z)], dv, 1.7, 45)[0]
            K_.append(c)
            o += [place(lathe([(1.0, -.6), (2.2, -.2), (2.1, .7), (1.4, 1.0), (.9, .5)], 22, M["gold"], cap=False), tuple(c), (90, 0, 0)), place(lathe([(.01, 0), (1.2, 0)], 12, M["trou"]), tuple(c + (0, -.1, 0)), (90, 0, 0))]
    for i in range(6):
        for a, b in ((L_[i], R_[i + 1]), (R_[i], L_[i + 1])):
            o.append(tu([a, (a + b) / 2 + (0, -1.5, 0), b], [.8, .95, .8], 7, "fil", 12))
    o.append(tu([L_[0], (L_[0] + R_[0]) / 2 + (0, -1.2, 0), R_[0]], .85, 7, "fil", 12))
    for s, K_ in ((1, R_), (-1, L_)):
        c = K_[-1]
        o.append(tu([c, c + (-s * 3, -2, 3), c + (s * 3, -2.4, 6), c + (s * 7, -1.6, 2)], [.8, .9, .8, .4], 7, "fil", 20))
    TR = (((-3, 0, 1), (0, 0, -10), 1.0), ((1, 0, -1), (4, -20, 0), .96))
    tr(o, *TR)
    vue(52, 30)

    def ap(T):
        etoile(T, pt((3.2, -12, 15.5), *TR), .10, (2.6, 2.0, 1.0), .8, 0, .09)
        for i, (p, a) in enumerate(((DO[1][-1], 0), (DO[0][-1], 0), (PO[-1], 0))):       # frisson des doigts
            q = pt(tuple(AXE(p) + (0, 0, 5)), *TR)
            u = q - pt((0, 0, 5), *TR)
            u /= np.linalg.norm(u)
            n = AXE((-u[1], u[0]))
            for s, k in ((1, .9), (-1, .6)):
                filet_(T, [q + u * .03 + n * s * .07, q + u * .075 + n * s * .035, q + u * .085], [.001, .006, .002], (2.0, 1.5, .8), k)
    peindre("I68", o, (.28, .38, .66), 80, (1, .95, .86), 3.7, (1, .60, .30), 6, (.55, .72, 1), 8, (.115, .115, .14), k=1.3, expo=1.42, ap=ap, detail=1.2)


def i69():
    """Grande epee : tres large lame d'acier brut, garde toute simple."""
    base()
    acier("brut", (.165, .175, .200), .44, .26, 2.5, edge=2.4, bump=.9, bump_scale=.45, scale=.06, streak=(1, 1, .30))
    acier("fil", (.430, .450, .490), .20, .34, 1.7, bump=.35, streak=(.3, .3, 1))
    acier("fer", (.085, .088, .102), .42, .28, 2.7, edge=2.4, bump=.6)
    cuir("leather", (.165, .080, .038), hi=2.2, bump=.7)
    cuir("lien", (.060, .034, .026), hi=2.6)
    droit = [(12.6, 5), (13.0, 14), (12.0, 17.2), (13.4, 20.4), (14.2, 38), (13.4, 40.4), (14.4, 43), (14.0, 58), (11.0, 68), (0, 82)]
    gauche = [(-11.4, 68), (-14.2, 57), (-14.4, 33), (-13.0, 30.6), (-14.0, 27.6), (-13.0, 14), (-12.6, 5)]
    pts = droit + gauche
    def plus(v, D):                                         # gouttiere large, coups de marteau
        q = np.maximum(np.abs(v.X) - 4.4 + .02 * np.maximum(v.Z - 40, 0), np.maximum(v.Z - 57, 8 - v.Z))
        return np.maximum(D, -(np.maximum(q, 2.3 - np.abs(v.Y) + .3 * bruit_v(v, 5, 1, 9)))).astype(np.float32)
    o = tranche(pts, droit, 3.3, "brut", "fil", lim=4.6, pente=.42, bosse=1.1, seed=5, pas=.42, faces=36000, plus=plus)
    bpy.data.objects.remove(o.pop())                        # le fil court des deux cotes : on refait le partage
    bpy.data.objects.remove(o.pop())
    P = np.asarray(pts, float)
    v = Vol((-17, -6, 3), (17, 6, 84), .42)
    d, q = poly(v, P), np.minimum(dist2(v, droit), dist2(v, [droit[-1]] + gauche))
    e = np.minimum(np.minimum(3.3, np.maximum(-d, 0) * .9 + .5), .25 + q * .42)
    D = plus(v, np.maximum(d, np.abs(v.Y) - e + .25 * bruit_v(v, 7, 1.1, 5, 4)).astype(np.float32))
    l = 4.4 + .8 * np.sin(v.Z * .33) + .5 * np.sin(v.X * .5)
    o = [v.mesh(np.maximum(D, l - q).astype(np.float32), M["brut"], 36000), v.mesh(np.maximum(D + .12, q - l).astype(np.float32), M["fil"], 30000)]
    g = block(44, 8.5, 7.6, 12, M["fer"], 18, .7)           # la garde : un barreau de fer
    o.append(place(g, (0, 0, -1.6)))
    for s in (1, -1):
        o.append(place(block(6.6, 10.4, 10.0, 21 + s, M["fer"], 9, .8), (s * 20.4, 0, -2.8)))
    o.append(place(block(15, 10.6, 11.5, 5, M["fer"], 10, .7), (0, 0, -2.4)))
    for x in (-3.8, 3.8):
        o.append(boule((x, -5.6, 3.2), (1.5, 1.1, 1.5), "fil", 2))
    o.append(manche(-36, -2, 3.9, "leather", 120, .95, .17, 1.0))
    for i, z in enumerate((-35.5, -21, -19.2, -3.5)):
        o.append(bague(z, 4.9, 1.2, "fer" if i in (0, 3) else "lien"))
    o.append(bosse_(lathe([(.01, -49.5), (4.6, -48.6), (7.4, -45), (7.6, -41.5), (5.0, -38), (3.6, -36)], 10, M["fer"], smooth=False), .3, 5))
    o.append(tu([(4.6, -2, -20), (8.4, -4, -25), (9.4, -4, -33), (7.6, -4, -40)], [.9, 1.0, .9, .3], 7, "lien", 20))
    o.append(tu([(4.6, -2, -20), (6.6, -5, -26), (12.4, -5, -31), (13, -5, -36)], [.9, 1.0, .9, .3], 7, "lien", 20))
    TR = (((0, 0, -16.5), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, 16), 1.0), ((1, 0, -1), (5, -34, 0), .89))
    tr(o, *TR)
    vue(53, 30)
    c = pt((14, 0, 48), *TR)

    def ap(T):
        etoile(T, c, .13, (2.6, 2.4, 2.0), .9, 12, .08)
        etincelles(T, 22, pt((13, 0, 19), *TR), .55, FEU, 5, 0, .9, .005, .05, 2.0)
    peindre("I69", o, (.42, .50, .62), 81, (1, .95, .88), 4.2, (1, .56, .22), 9, (.62, .78, 1), 8, (.125, .125, .145), k=1.4, expo=1.48, ap=ap)


def i70():
    """Baton demesure : un tronc noueux, couronne de racines, un gros cristal violet."""
    base(rune=((.72, .26, 1.0), dict(glow=1, hi=1.7)), mousse=((.120, .220, .040), dict(rough=.9, lo=.35, hi=2.2)))
    mk("ecorce", (.115, .066, .034), .75, lo=.24, hi=2.5, edge=1.7, streak=(1, 1, .16), bump=1.3, bump_scale=.55, scale=.10, cavity=.98, ao=10)
    gemme("viol", (.045, .003, .15), (.34, .05, .92), (.90, .66, 1), 1.7, .05, .05, .55)
    r = np.random.default_rng(4)
    o = [racine([(0, 0, 10), (2.5, 0, -8), (-2.5, 1, -28), (2, 0, -50), (-1, 0, -80)], 11.5, 8.0, 5, "ecorce", 130, 1.7)]
    for i in range(3):                                      # racines jumelles qui s'enroulent sur le tronc
        a = i * 2 * PI / 3
        t = np.linspace(0, 1, 14)
        R = 11.0 - 2.5 * t
        P = np.stack([np.cos(a + t * 4.6) * R, np.sin(a + t * 4.6) * R, 8 - 84 * t], 1)
        o.append(racine([tuple(p) for p in P], 3.8, 2.4, 20 + i, "ecorce", 100, 2.4))
    zc = 38.0
    for i in range(6):                                      # la couronne
        a = math.radians((-142, -88, -34, 28, 92, 152)[i])
        c, s = math.cos(a), math.sin(a)
        h = (30, 15, 27, 33, 30, 35)[i]
        w = r.normal() * 3
        o.append(racine([(c * 6, s * 6, -2), (c * 17, s * 17, 10), (c * 21.5, s * 20, 23), (c * 17, s * 17, 13 + h * .85), (c * 20 + w, s * 18, 22 + h)], 6.0, .4, 40 + i, "ecorce", 60, 1.8))
        if i % 2 == 0:
            o.append(racine([(c * 20, s * 20, 20), (c * 29, s * 27, 25), (c * 31, s * 28, 35)], 2.8, .2, 60 + i, "ecorce", 34, 1.4))
    k = taille(56, 13.5, 11, "viol")
    o.append(place(k, (0, 0, zc), (4, -4, 20)))
    for p, l, q, a in (((9, -5, 21), 22, 4.6, (18, 30, 0)), ((-9, -6, 20), 19, 4.2, (22, -32, 10)), ((3, -9, 17), 14, 3.6, (38, 6, 0))):
        o.append(place(taille(l, q, int(l), "viol"), p, a))
    for i, z in enumerate((-10, -22, -34)):                 # signes qui luisent dans l'ecorce
        for q in signe((1, 0, 3)[i], 4.6, .80, "rune"):
            V_ = getV(q)
            setV(q, np.stack([V_[:, 0] + 1.0, -12.6 + .035 * V_[:, 0] ** 2 - V_[:, 2] * .6 + i * .8, z + V_[:, 1]], 1))
            o.append(q)
    for p, d, l in (((-13, -4), (-1, .35), 13), ((-12, -6), (-1, -.6), 11), ((13, -30), (1, .2), 12)):
        o.append(feuille(p, d, l, 4.0, "mousse", -6))
    TR = (((0, 0, -14), (0, 0, 0), .80), ((7, 0, 5), (12, 37, 0), 1.0))
    tr(o, *TR)
    point(place_pts(AXE([(0., -20, zc - 8)]), *TR)[0], (.60, .18, 1), 5, 5)
    vue(52, 32)
    c = pt((0, -8, zc), *TR)

    def av(T):
        halo(T, c, .55, (.45, .12, 1.2), .38, 1.6)

    def ap(T):
        halo(T, c, .28, (.9, .28, 1.9), .18, 1.5)
        halo(T, c + (-.05, .12), .045, (2.7, 2.2, 3.0), .9, 1.2)
        for z in (-10, -22, -34):
            halo(T, pt((1, -13, z), *TR), .10, (.95, .30, 1.7), .5, 1.4)
        etincelles(T, 26, c, .8, (.80, .42, 1), 5, 60, .9, .005, .035, 2.0)
    peindre("I70", o, (.20, .46, .34), 82, (1, .95, .88), 3.7, (.66, .42, 1), 5, (.70, 1, .80), 7, (.115, .12, .125), k=1.25, expo=1.44, av=av, ap=ap)


def i71():
    """Arc recourbe : composite, a pointes de corne, corde bleue."""
    base(nerf=((.560, .470, .300), dict(rough=.75, lo=.45, hi=1.6)))
    mk("wood", (.105, .040, .020), .38, lo=.28, hi=2.7, edge=1.7, streak=(1, 1, .15), bump=.4, scale=.10, cavity=.92)
    mk("corne", (.560, .440, .270), .30, lo=.34, hi=1.6, edge=1.2, streak=(1, 1, .2), bump=.5, scale=.12, ao=7, cavity=.95, cav_col=(.10, .04, .02))
    mk("corne2", (.052, .040, .038), .24, lo=.34, hi=3.2, edge=2.2, streak=(1, 1, .2), bump=.4)
    cuir("bleu", (.020, .090, .270), hi=2.6)
    laiton("bronze", (.420, .250, .085), .32)
    o = []
    ch = [(5, 7), (8.5, 17), (4.5, 33), (-9, 48), (-17.5, 57), (-13, 68), (-1, 70)]      # le ventre a droite, la corde a gauche
    corde = []
    for s in (1, -1):
        L, P, N, a, b = lamx(ch, [4.0, 5.0, 5.0, 4.2, 3.4, 2.8, 2.0], [4.0, 5.0, 5.0, 4.2, 3.4, 2.8, 2.0], [4.6, 4.6, 4.0, 3.2, 2.6, 2.2, 1.4], "wood", 90, False)
        q = [L]
        T_ = np.gradient(P, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        P3 = lambda i, n, y: AXE((P[i][0] + N[i][0] * n, y, P[i][1] + N[i][1] * n))
        for c_, m_, r_ in ((.98, "corne", 2.0), (-.98, "corne2", 1.7)):       # corne au ventre, nerf noir au dos
            q.append(tu([P3(i, c_ * a[i], 0) for i in range(2, 66)], np.interp(np.arange(64), [0, 40, 63], [r_, r_ * .85, r_ * .35]), 10, m_))
        for u, w in ((.09, 6.4), (.29, 6.2), (.33, 6.1), (.50, 5.6), (.54, 5.4), (.67, 4.8)):       # ligatures
            i = int(u * 89)
            t = np.array((T_[i][0], 0, T_[i][1]))
            n = np.array((N[i][0], 0, N[i][1]))
            for h in np.arange(-2.4, 2.5, 1.2):
                f = np.linspace(0, 2 * PI, 30)
                q.append(tu(P3(i, 0, 0) + t * h + np.outer(np.cos(f), n) * w * 1.03 + np.outer(np.sin(f), (0, 1, 0)) * w * .92, .78, 7, "nerf" if u > .1 else "bronze"))
        q.append(horn([P3(60, 0, 0), P3(70, 0, 0), P3(80, 0, 0), P3(89, 0, 0), tuple(P3(89, 0, 0) + (9, 0, -4.0))], 4.2, .15, "corne", 40, 14))      # la pointe de corne se retourne
        i = 58
        c = P3(i, -(a[i] + .4) if False else (a[i] * .2), 0)
        q.append(boule(P3(58, 0, 0), (4.6, 4.0, 4.6), "bronze", 3))
        corde.append(AXE((-20.5, -1.0, s * 56.0)))
        q.append(tu([(-14, -4, 60), (-20.5, -3.0, 56), (-15, 3, 54), (-12, 2, 60), (-14, -4, 60)], .9, 7, "bleu", 26))
        for x in (1, -1):                                   # filet grave sur les flancs
            q.append(tu([P3(i, 1.6 * math.sin(i * .33), x * 4.2) for i in range(12, 50)], np.interp(np.arange(38), [0, 19, 37], [.2, .55, .2]), 6, "bronze"))
        if s < 0:
            for k in q:
                setV(k, getV(k) * (1, 1, -1))
                k.data.flip_normals()
        o += q
    o.append(place(manche(-10, 10, 4.8, "bleu", 70, 1.0, .13), (4.4, 0, 0)))
    for z in (-10, 10):
        o.append(place(bague(z, 6.2, 1.7, "bronze"), (4.8, 0, 0)))
    o.append(place(relief([(-3.4, 0), (0, -5.4), (3.4, 0), (0, 5.4)], 1.4, "bronze", .8, .3, faces=900, base_=.5), (4.4, -5.0, 0)))
    TR = (((4, 0, 0), (0, 0, -14), 1.0), ((-3, 0, -3), (0, -43, 0), .86))
    tr(o, *TR)
    vue(53, 30)
    a, b = (proj(place_pts(AXE([c]), *TR))[0] for c in corde)

    def ap(T):
        D = distance(np.array([a, b]), .30)
        T.ajoute(np.exp(-D / .05) * .50, (.06, .45, 1.3))
        T.ajoute(np.exp(-(D / .016) ** 2) * 1.3, (.12, .75, 1.7))
        T.ajoute(np.exp(-(D / .007) ** 2) * 1.6, (.8, 1.4, 1.8))
        for q in (a, b):
            halo(T, q, .10, (.3, 1.1, 2.0), .7, 1.4)
        etincelles(T, 18, (a + b) / 2, .7, (.35, .78, 1), 5, 45, 1.2, .005, .035, 1.8)
    peindre("I71", o, (.60, .40, .22), 83, (1, .94, .84), 3.9, (.30, .60, 1), 8, (1, .74, .42), 7, (.125, .115, .12), k=1.4, expo=1.46, ap=ap)


def i72():
    """Fleau de patrouille : tete ronde cloutee, manche bleu."""
    base(bleut=((.040, .150, .420), dict(cloth=1, lo=.32, hi=2.2)))
    acier("fer", (.105, .110, .128), .36, .26, 2.6, edge=2.5, bump=.7, bump_scale=.5)
    acier("clair", (.380, .395, .430), .24, .32, 1.8, edge=1.8)
    laiton("bronze", (.480, .280, .085), .30)
    cuir("bleu", (.018, .085, .290), hi=2.6, bump=.6)
    zc, R = 34.0, 17.5
    e = boule((0, 0, zc), R, "fer", 6)
    o = [bosse_(e, .9, 5, 3)]
    n = 34                                                  # clous : repartis sans alignement
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.399963 + .4
        d = AXE((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
        if d[2] < -.82 or abs(d[2]) < .20 or d[2] > .93:
            continue
        k = [lathe([(3.7, -1.0), (3.7, .5), (2.8, 1.1), (2.5, 1.2)], 20, M["bronze"], cap=False), lathe([(2.7, .4), (2.2, 2.8), (.9, 5.8), (.01, 7.2)], 6, M["clair"], smooth=False)]
        b, c = math.degrees(math.acos(d[2])), math.degrees(math.atan2(d[1], d[0]))
        pose(k, (0, 0, 0), (0, b, 0))
        o += pose(k, tuple(AXE((0, 0, zc)) + d * (R - .2)), (0, 0, c))
    o.append(bosse_(place(lathe([(R - .6, -4.0), (R + 1.4, -3.4), (R + 1.7, 0), (R + 1.4, 3.4), (R - .6, 4.0)], 90, M["bronze"], cap=False), (0, 0, zc)), .25, 5))       # ceinture
    for i in range(14):
        a = i * 2 * PI / 14
        k = lathe([(2.5, -.6), (2.1, 2.4), (.8, 5.0), (.01, 6.0)], 6, M["clair"], smooth=False)
        o.append(place(place(k, (0, 0, 0), (0, 90, 0)), (math.cos(a) * (R + 1.5), math.sin(a) * (R + 1.5), zc), (0, 0, math.degrees(a))))
    o.append(place(lathe([(6.2, 0), (6.4, 2.0), (4.6, 3.2), (4.2, 6), (.01, 17)], 6, M["clair"], smooth=False), (0, 0, zc + R - 1.2)))
    o.append(bosse_(lathe([(4.0, 2), (7.4, 4.0), (7.8, 7.5), (5.8, 10), (6.2, 13), (10.2, 17), (10.6, 19.5)], 40, M["bronze"], cap=False), .3, 5))
    o.append(manche(-44, 4, 4.6, "bleu", 140, .78, .13, 1.0))
    for i in range(2):                                      # croisillons de laiton sur le manche
        t = np.linspace(0, 1, 90)
        for s in (1, -1):
            a = t * 9.0 * s + i * PI
            o.append(tu(np.stack([np.cos(a) * 5.4, np.sin(a) * 5.4, -42 + 44 * t], 1), .48, 6, "bronze"))
    for z in (-44, -14, 2):
        o.append(bague(z, 5.7, 1.7, "bronze"))
    o.append(bosse_(lathe([(.01, -56), (3.0, -55.4), (6.4, -52), (6.6, -49), (4.6, -45.5)], 24, M["fer"], cap=False), .3, 4))
    G = np.zeros((34, 7, 3))                                # flamme de tissu nouee au manche
    for i in range(34):
        t = i / 33
        for j_ in range(7):
            G[i, j_] = (5 + 30 * t, -3 + 3.2 * math.sin(t * 7), -12 - 16 * t + 5 * math.sin(t * 5) + (j_ - 3) * (1.0 + 1.0 * t))
    H.DECHIRE = .5
    try:
        o.append(cloth(G, "bleut", None, thick=.6))
    finally:
        H.DECHIRE = 0
    o.append(rond(5.8, 1.3, "bleut", (0, 0, -11.5), (8, 0, 0), n=40, seg=8))
    TR = (((0, 0, -4), (0, 0, 0), 1.0), ((2, 0, -1), (13, -41, 0), .90))
    tr(o, *TR)
    vue(52, 32)

    def av(T):
        c = pt((0, 0, zc), *TR)
        arc(T, c + (.50, -.60), .98, 84, 168, .16, [(0, (.02, .01, .004)), (.4, (.30, .16, .05)), (.8, (1.1, .72, .30)), (1, (1.8, 1.4, .8))], 1.0, 0, 6, .55, .15, .7)

    def ap(T):
        etoile(T, pt((-8, -14, zc + 8), *TR), .11, (2.4, 2.3, 2.1), .8, 0, .09)
    peindre("I72", o, (.74, .46, .20), 84, (1, .95, .88), 3.9, (1, .66, .30), 7, (.42, .66, 1), 8, (.12, .12, .14), k=1.25, expo=1.46, av=av, ap=ap)


def i73():
    """Dirk crante : dos en dents de scie, garde en griffes."""
    base(cire=((.42, .90, .16), dict(glow=1, hi=1.6)))
    acier("noir", (.060, .064, .070), .32, .30, 3.0, edge=2.6, bump=.5, streak=(1, 1, .3))
    acier("fil", (.420, .435, .450), .20, .34, 1.7, bump=.3)
    mk("os", (.540, .455, .320), .45, lo=.34, hi=1.6, edge=1.3, streak=(1, 1, .2), bump=.5, ao=7, cavity=.95, cav_col=(.08, .04, .02))
    cuir("leather", (.055, .070, .030), hi=2.8)
    acier("fer", (.105, .108, .115), .36, .30, 2.5)
    droit = [(6.4, 4), (7.6, 20), (8.4, 38), (7.4, 54), (4.0, 68), (-2.6, 82)]      # tranchant galbe
    scie = []
    zs = np.linspace(66, 12, 8)
    for i in range(7):                                      # dents crochues vers la garde
        w = np.interp(zs[i], [12, 40, 66], [6.4, 7.0, 4.6])
        scie += [(-w - 3.4, zs[i] - 5.4), (-w + 1.4, zs[i] - 5.0)]
    pts = droit + [(-4.0, 70)] + scie + [(-6.4, 4)]
    L_ = lisse2(droit, 40)
    v = Vol((-14, -5, 2), (12, 5, 84), .36)
    d = poly(v, np.asarray(pts, float))
    q = np.minimum(dist2(v, L_), dist2(v, [(-2.6, 82), (-4.0, 70)] + scie) + .4)
    e = np.minimum(np.minimum(2.7, np.maximum(-d, 0) * 1.2 + .3), .2 + q * .50)
    D = np.maximum(d, np.abs(v.Y) - e + .2 * bruit_v(v, 6, .8, 5, 3))
    t = np.maximum(np.abs(v.X - .8 + .02 * (v.Z - 40)) - 1.1, np.abs(v.Z - 34) - 25)      # rainure
    D = np.maximum(D, -np.maximum(t, 1.5 - np.abs(v.Y))).astype(np.float32)
    l = 3.0 + .5 * np.sin(v.Z * .4)
    o = [v.mesh(np.maximum(D, l - q).astype(np.float32), M["noir"], 26000), v.mesh(np.maximum(D + .10, q - l).astype(np.float32), M["fil"], 30000)]
    o.append(tu([(.8, -1.7, 10), (.6, -1.7, 34), (.2, -1.7, 58)], [.5, .7, .1], 7, "cire", 30))
    g = Vol((-10, -9, -8), (10, 9, 9), .4)
    g.add(ell((0, 0, 0), (8.0, 6.4, 5.4)))
    o.append(g.mesh((g.D + bruit_v(g, 4, .6, 3)).astype(np.float32), M["fer"], 6000))
    for s in (1, -1):                                       # griffes de la garde
        for y, k, h in ((-3.0, 1.0, 1.0), (2.8, .84, .72)):
            P = [(s * 4, y, 0), (s * 14, y * 1.5, -3.5 * h), (s * 21 * k, y * 1.7, 3 * h), (s * 21 * k, y * 1.6, 13 * h), (s * 16.5 * k, y * 1.4, 21 * h)]
            o.append(horn(P, 4.6 * k, .12, "os", 40, 14))
            for i_, a_ in ((8, 4.5), (14, 4.1)):
                c = spline(AXE(P, float), 40)
                n = c[i_ + 1] - c[i_]
                f = np.linspace(0, 2 * PI, 24)
                n /= np.linalg.norm(n)
                u = np.cross(n, (0, 1, 0))
                u /= np.linalg.norm(u)
                w = np.cross(n, u)
                rr = 4.6 * k * (1 - i_ / 40 * .9) + .5
                o.append(tu(c[i_] + np.outer(np.cos(f), u) * rr + np.outer(np.sin(f), w) * rr, .8, 7, "fer"))
    o.append(boule((0, -6.0, .4), (3.2, 2.2, 3.2), "cire", 3))
    o.append(rond(3.6, .9, "fer", (0, -6.2, .4), n=36, seg=8))
    o.append(manche(-31, -3, 4.0, "leather", 110, 1.0, .17, 1.0))
    for z in (-31, -4.5):
        o.append(bague(z, 5.0, 1.5, "fer"))
    o.append(horn([(0, 0, -30), (0, 0, -37), (3, 0, -43), (9.5, 0, -46)], 5.0, .15, "os", 30, 14))      # pommeau en griffe
    o.append(horn([(0, 0, -31), (-3, 0, -36), (-7.5, 0, -39)], 3.4, .15, "os", 20, 12))
    TR = (((0, 0, -18), (0, 0, 0), 1.0), ((0, 0, 0), (0, 0, -14), 1.0), ((0, 0, 0), (0, 140, 0), .97))
    tr(o, *TR)
    vue(52, 30)
    c = pt((0, -7, .4), *TR)

    def av(T):                                              # une entaille dans l'air, derriere la lame
        for k, w, s in ((0, .030, .9), (.13, .018, .6), (-.12, .014, .5)):
            n = AXE((.70, .70)) * k
            filet_(T, [AXE((-.92, .42)) + n, AXE((-.1, -.18)) + n * 1.2, AXE((.95, -.95)) + n], [.001, w, .001], (.75, 1.1, .28), s, doux=.02)

    def ap(T):
        halo(T, c, .16, (.8, 1.7, .30), .55, 1.4)
        etoile(T, pt((-2.6, 0, 80), *TR), .13, (2.2, 2.4, 1.8), .9, 10, .08)
    peindre("I73", o, (.52, .58, .18), 85, (1, .96, .88), 4.1, (.80, .90, .30), 7, (.72, .84, 1), 8, (.12, .125, .115), k=1.3, expo=1.50, av=av, ap=ap)

# ================================================================== 74 a 82
def i74():
    """Dernier souffle : arc noir brise en deux, corde rompue, un souffle blanc s'en va."""
    base(corde=((.78, .84, .88), dict(rough=.6, lo=.6, hi=1.3)))
    mk("noir", (.012, .012, .017), .34, lo=.30, hi=3.6, edge=2.2, streak=(1, 1, .15), bump=.7, scale=.10, cavity=.92)
    mk("coeur_b", (.430, .300, .170), .7, lo=.40, hi=1.7, edge=1.2, streak=(1, 1, .12), bump=1.0, scale=.12)
    argent("silver", (.330, .350, .400), .28)
    cuir("leather", (.120, .040, .034), hi=2.3)
    g = np.random.default_rng(6)

    def moitie(seed):
        ch = [(2, 0), (14, 2.0), (29, -.5), (42, -9), (51, -21), (59, -30), (70, -30)]
        L, P, N, a, b = lamx(ch, [4.8, 5.2, 5.0, 4.4, 3.6, 2.6, .2], [4.8, 5.2, 5.0, 4.4, 3.6, 2.6, .2], [4.4, 4.4, 3.8, 3.0, 2.2, 1.6, .2], "noir", 90, False)
        q = [bosse_(L, .3, 5, seed)]
        T_ = np.gradient(P, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        for i in range(13):                                 # le bois eclate
            z, y = g.uniform(-3.6, 3.6), g.uniform(-3, 3)
            l = g.uniform(6, 15)
            q.append(horn([(7, y * .8, z * .8 + .8), (2, y, z), (2 - l, y * 1.3 + g.normal(), z * 1.35 + g.normal() * 1.4)], g.uniform(1.3, 2.4), .1, "coeur_b" if i % 3 else "noir", 12, 6))
        for u, w in ((.30, 6.0), (.57, 5.2), (.72, 4.2)):   # viroles d'argent
            i = int(u * 89)
            t, n = np.array((T_[i][0], 0, T_[i][1])), np.array((N[i][0], 0, N[i][1]))
            f = np.linspace(0, 2 * PI, 30)
            for h in (-1.5, 0, 1.5):
                q.append(tu(np.array((P[i][0], 0, P[i][1])) + t * h + np.outer(np.cos(f), n) * w + np.outer(np.sin(f), (0, 1, 0)) * w * .86, 1.0 if h == 0 else .8, 8, "silver"))
        for u, l in ((.44, 9),):      # une epine au dos
            i = int(u * 89)
            c, n, t = P[i], N[i] * -1, T_[i]
            q.append(horn([(c[0] + n[0] * 3, 0, c[1] + n[1] * 3), (c[0] + n[0] * (4 + l * .6) + t[0] * 2, 0, c[1] + n[1] * (4 + l * .6) + t[1] * 2), (c[0] + n[0] * (3 + l) + t[0] * 7, 0, c[1] + n[1] * (3 + l) + t[1] * 7)], 2.8, .1, "noir", 18, 8))
        for k in range(8):                                  # gainage qui se defait pres de la cassure
            i = 9 + k * 2
            f = np.linspace(0, 2 * PI, 26)
            n = np.array((N[i][0], 0, N[i][1]))
            q.append(tu(np.array((P[i][0], 0, P[i][1])) + np.outer(np.cos(f), n) * 5.7 + np.outer(np.sin(f), (0, 1, 0)) * 5.1 + np.outer(f, (T_[i][0], 0, T_[i][1])) * .22, 1.0, 7, "leather"))
        return q
    A, Z = moitie(1), moitie(5)
    for k in Z:
        setV(k, getV(k) * (-1, 1, 1))
        k.data.flip_normals()
    A.append(tu([(59, -2, -31), (52, -4, -35), (42, -6, -31), (36, -7, -37), (39, -7, -44), (30, -7, -46), (22, -7, -38), (17, -7, -40)], [.9, .9, .9, .85, .8, .7, .5, .1], 7, "corde", 80))
    Z.append(tu([(-59, -2, -31), (-50, -4, -31), (-43, -6, -38), (-34, -7, -35), (-32, -7, -27), (-24, -7, -27), (-22, -7, -34)], [.9, .9, .9, .85, .7, .5, .1], 7, "corde", 80))
    TA, TZ = ((9.5, 0, 9), (0, 14, 0), .88), ((-9, -1, 13), (0, -10, 0), .88)
    tr(A, TA), tr(Z, TZ)
    TR = (((0, 0, 4), (0, 0, 9), .87), ((4, 0, -4), (4, 42, 0), 1.0))
    o = tr(A + Z, *TR)
    vue(54, 30)
    c = pt((0, 0, 12), *TR)
    SOUFFLE = [(0, (.006, .010, .016)), (.25, (.05, .075, .10)), (.5, (.26, .36, .44)), (.75, (.85, 1.0, 1.12)), (1, (1.9, 2.1, 2.2))]

    def av(T):
        halo(T, c + (0, .15), .70, (.35, .50, .65), .55, 1.5)
        L = [([c + (-.10, -.12), c + (.02, .06), c + (.20, .22), c + (.22, .48), c + (.46, .62), c + (.52, .95)], [.04, .12, .17, .16, .12, .01]), ([c + (-.04, -.02), c + (-.04, .22), c + (.06, .42), c + (-.06, .62), c + (.08, .86)], [.04, .09, .10, .08, .01]), ([c + (.02, -.02), c + (.30, .10), c + (.52, .14), c + (.66, .34), c + (.84, .38)], [.04, .09, .10, .08, .01])]
        feu(T, L, SOUFFLE, 5, .06, .85, 2.0, .45, .4, .9)

    def ap(T):
        for k, (w, d) in enumerate(((.012, .05), (.008, -.05))):       # filets d'air
            z = np.linspace(.02, .80, 9)
            filet_(T, [c + (d * math.sin(q * 6 + k) + (.42 - k * .22) * q, q) for q in z], np.sin(np.linspace(.05, PI, 9)) * w + .001, (1.5, 1.8, 2.0), .7)
        halo(T, c, .14, (1.1, 1.4, 1.6), .45, 1.4)
        r = np.random.default_rng(3)
        for i in range(18):
            halo(T, c + (r.normal() * .28, r.uniform(-.1, .9)), r.uniform(.005, .012), (1.8, 2.1, 2.3), r.uniform(.4, 1.1), 1.4)
    peindre("I74", o, (.38, .48, .56), 86, (1, .97, .94), 3.8, (.70, .85, 1), 4, (.85, .95, 1), 5, (.115, .12, .14), k=1.6, expo=1.40, av=av, ap=ap)


def i75():
    """Appel de la meute : hachette rouge au talon en tete de loup, griffures derriere."""
    base(oeil_=((1.0, .62, .06), dict(glow=1, hi=1.8)), rougec=((.330, .016, .014), dict(cloth=1, lo=.30, hi=2.3)))
    mk("rouge", (.360, .016, .014), .30, .45, lo=.24, hi=2.3, edge=2.0, bump=.5, bump_scale=.6, ao=7, cavity=.95, cav_col=(.03, .002, .004))
    acier("fil", (.450, .465, .500), .20, .34, 1.7, bump=.3)
    acier("fer", (.125, .130, .150), .36, .26, 2.8, edge=2.4, bump=.6, streak=(.25, 1, 1))
    mk("os", (.620, .540, .400), .4, edge=1.2, hi=1.5)
    bois("wood", (.095, .048, .024))
    cuir("leather", (.055, .026, .024), hi=2.8)
    fil_ = lisse2([(22, 25), (31, 14), (34.5, 0), (32, -15), (23, -30)], 40)
    pts = [(3, 9), (10, 11), (17, 17)] + [tuple(p) for p in fil_] + [(18, -20), (13, -11), (3, -8)]
    def plus(v, D):                                         # gravure : une griffe creusee dans la joue
        for k in (-4.5, 0, 4.5):
            q = np.maximum(np.abs(v.X - 16.5 - .18 * v.Z - k * .92) - .85 + .05 * np.abs(v.Z + 2), np.abs(v.Z + 1.5) - 11)
            D = np.maximum(D, -np.maximum(q, 2.2 - np.abs(v.Y) - .02 * v.X))
        return D.astype(np.float32)
    o = tranche(pts, fil_, 4.6, "rouge", "fil", lim=5.2, pente=.30, bosse=.8, seed=7, pas=.42, faces=34000, plus=plus)
    v = Vol((-36, -14, -24), (12, 14, 34), .45)             # le loup, tourne vers la gauche
    v.add(limb([(5, 0, 0), (-4, 0, 1)], [9.0, 9.4], 8, ((0, 1, 0), .86)))
    v.add(ell((-10, 0, 4.0), (9.6, 8.4, 9.4)), 4)
    v.add(limb([(-14, 0, 1.0), (-20.5, 0, -2.2), (-26.5, 0, -3.2)], [6.2, 4.8, 3.7], 16, ((0, 1, 0), .92)), 2.2)
    v.add(ell((-28.6, 0, -1.4), (2.5, 2.5, 2.0)), .8)
    v.add(mir(limb([(-8, 6.2, 8.0), (-17.5, 5.2, 4.6)], [2.6, 1.6], 8)), 1.6)
    v.add(mir(limb([(-7, 4.8, 10), (-6.0, 6.6, 19), (-2.5, 7.4, 30)], [5.6, 4.0, .3], 14, ((0, 1, 0), .55))), 1.2)
    v.sub(mir(limb([(-9.4, 9.0, 13), (-7.4, 9.4, 20), (-4.4, 9.0, 26)], [2.6, 2.0, .3], 12, ((0, 1, 0), .8))), .5)
    v.sub(limb([(-31, 0, -8.6), (-21, 0, -7.6), (-12, 0, -4.8)], [2.3, 2.1, .7], 14, ((0, 1, 0), 3.2)), .4)
    v.add(limb([(-7, 0, -8), (-15.5, 0, -12.0), (-23.0, 0, -12.6)], [5.0, 3.0, 2.1], 14, ((0, 1, 0), 1.0)), 1.4)
    v.add(mir(limb([(-9, 7, -3), (-6, 9.5, -10), (-3, 8.5, -19)], [4.0, 2.6, .2], 14, ((0, 1, 0), .7))), 1.0)
    v.sub(mir(ell((-15.8, 6.4, 2.6), (2.7, 1.8, 1.5))), .5)
    for i, (x, z, l, a) in enumerate(((-6, 9, 12, 24), (-5, 4, 14, 8), (-6, -2, 13, -8), (-7, -7, 12, -26))):       # criniere
        for s in (1, -1):
            v.add(limb([(x, s * 6.5, z), (x + l * .6, s * 8.6, z + math.sin(math.radians(a)) * l * .5), (x + l * 1.1, s * 8.0, z + math.sin(math.radians(a)) * l * 1.1)], [2.8, 1.9, .2], 14), .7)
    D = (v.D + .30 * np.sin(v.Z * 1.7 + v.X * .6 + bruit_v(v, 7, 3, 4)) * sstep(-16, -8, v.X) + bruit_v(v, 5, .4, 3)).astype(np.float32)
    o.append(v.mesh(D, M["fer"], 52000))
    for s in (1, -1):
        o.append(boule((-16.0, s * 6.0, 2.6), (2.1, 1.5, 1.2), "oeil_", 3))
        for x, z0, l in ((-27.0, -6.0, 5.4), (-21.5, -6.0, 2.4), (-18.4, -5.4, 2.4)):
            o.append(horn([(x, s * 2.5, z0 + 1.4), (x - .2, s * 2.7, z0 - l * .5), (x + .6, s * 2.5, z0 - l)], 1.15, .08, "os", 10, 7))
        for x, z0, l in ((-23.4, -11.4, 4.6), (-18.6, -10.8, 2.2)):
            o.append(horn([(x, s * 1.8, z0 - .8), (x, s * 2.0, z0 + l * .5), (x + .5, s * 1.9, z0 + l)], 1.0, .08, "os", 10, 7))
    o.append(H.limb([(0, 0, 14), (.6, 0, -8), (-.8, 0, -30), (1.6, 0, -54), (5, 0, -66)], [3.6, 3.7, 3.7, 4.2, 5.0], "wood", 18, 70, .5))
    o.append(boule((0, 0, 13.4), (4.0, 4.0, 2.6), "fer", 3))
    q = manche(-52, -30, 4.3, "rougec", 90, 1.1, .16)
    o.append(q)
    for z in (-53, -29.5, -13):
        o.append(bague(z, 5.0, 1.5, "fer"))
    for i, (x, l) in enumerate(((-1.5, 17), (1.8, 22), (4.6, 15))):      # lanieres et crocs suspendus
        o.append(tu([(x * .6, -4.6, -14), (x * 1.4 + 1, -6.8, -14 - l * .5), (x * 2 + 1, -6.4, -14 - l)], [.8, .7, .6], 7, "leather", 16))
        o.append(horn([(x * 2 + 1, -6.4, -13.4 - l), (x * 2 + .4, -7, -18 - l), (x * 2 + 2.4, -7, -23 - l)], 1.7, .1, "os", 16, 8))
    TR = (((0, 0, 12), (0, 0, 0), 1.0), ((-2, 0, 0), (0, 0, 16), 1.0), ((2, 0, 3), (6, 20, 0), .98))
    tr(o, *TR)
    vue(53, 31)

    def av(T):                                              # les coups de griffes dans la nuit
        for k, w, s in ((-.42, .040, .8), (-.14, .060, 1.0), (.14, .056, 1.0), (.42, .036, .75)):
            n = AXE((.80, .60)) * k
            a, b, c_ = AXE((-.62, .88)) + n, AXE((-.02, -.02)) + n * 1.15 + (-.05, -.03), AXE((.62, -.96)) + n
            q, t, d = trait([a, b, c_], [.002, w * s, .002], 26, bruit(X * 6, Y * 6, 3, 7) * .012, bruit(X * 6, Y * 6, 3, 8) * .012)
            T.assombrit(np.clip(q, 0, 1) ** .5 * .75)
            filet_(T, [a, b, c_], [.002, w * 1.5 * s, .002], (.85, .05, .03), .55, 1.0, doux=.012)
            filet_(T, [a, b, c_], [.001, w * .55 * s, .001], (1.8, .36, .16), 1.0, 1.4, doux=.012)

    def ap(T):
        halo(T, pt((-16.0, -7, 2.6), *TR), .07, (2.0, 1.1, .15), .45, 1.4)
        etoile(T, pt((fil_[8][0], 0, fil_[8][1]), *TR), .11, (2.4, 2.3, 2.2), .85, 14, .08)
    peindre("I75", o, (.18, .32, .38), 87, (1, .95, .90), 4.0, (1, .40, .30), 7, (.62, .80, 1), 9, (.12, .125, .145), k=1.35, expo=1.48, av=av, ap=ap)


def i76():
    """Croissant de bucheron : hache en croissant de lune, les copeaux volent."""
    base(copeau=((.400, .215, .085), dict(rough=.8, lo=.40, hi=1.7, streak=(1, .15, 1), bump=.8)), ecorce_=((.110, .066, .036), dict(rough=.9, lo=.3, hi=2.2, bump=1.2)))
    acier("fil", (.500, .520, .550), .18, .36, 1.6, bump=.25)
    mk("vert", (.030, .150, .070), .34, .55, lo=.24, hi=2.4, edge=2.0, bump=.5, bump_scale=.7, ao=7, cavity=.95, cav_col=(.004, .018, .010))
    laiton("bronze", (.480, .280, .085), .30)
    bois("wood", (.250, .135, .062), hi=1.9)
    cuir("leather", (.060, .070, .034), hi=2.6)
    f = np.radians(np.linspace(122, -122, 70))
    fil_ = np.stack([np.cos(f) * 33, np.sin(f) * 33], 1)
    h = np.radians(np.linspace(-118, 118, 60))
    ded = np.stack([-17 + np.cos(h) * 29.0, np.sin(h) * 29.0], 1)
    ded = ded[np.hypot(ded[:, 0], ded[:, 1]) < 32]
    pts = [tuple(p) for p in fil_] + [tuple(p) for p in ded]
    def plus(v, D):                                         # filet grave en suivant la lune
        r = np.hypot(v.X, v.Z)
        q = np.maximum(np.abs(r - 23.0) - .60, 9 - np.hypot(v.X + 17, v.Z) + 22.5)
        return np.maximum(D, -np.maximum(q, 1.9 - np.abs(v.Y))).astype(np.float32)
    o = tranche(pts, fil_, 3.4, "vert", "fil", lim=5.4, pente=.36, bosse=.7, seed=4, pas=.45, faces=40000, plus=plus)
    o.append(tu([(-17 + math.cos(a) * 28.6, 0, math.sin(a) * 28.6) for a in np.radians(np.linspace(-66, 66, 50))], [1.0] + [2.3] * 8 + [1.0], 10, "bronze", 80))
    o.append(tu([(-20, 0, 0), (-8, 0, 0), (13, 0, 0)], [7.5, 5.0, 6.4], 18, "bronze", 24))      # un bras epais tient la lune
    for s in (1, -1):
        o.append(horn([(-12, 0, 0), (-3, -1, s * 6), (4, -2, s * 14), (3, -2, s * 20)], 3.6, .2, "bronze", 24, 10))
    o.append(boule((-3, -5.0, 0), (2.6, 2.0, 2.6), "vert", 3))
    v = Vol((-32, -9, -14), (-9, 9, 15), .45)               # douille
    v.add(limb([(-20.5, 0, -12), (-20.5, 0, 13)], [6.6, 6.4], 6, ((1, 0, 0), 1.0)))
    v.D = np.maximum(v.D, np.abs(v.Z) - 11.5).astype(np.float32)
    v.add(limb([(-24, 0, 0), (-29, 0, 0)], [5.0, 3.6], 6), 2)
    o.append(v.mesh((v.D + bruit_v(v, 4, .5, 2)).astype(np.float32), M["bronze"], 9000))
    for z in (-7.5, 0, 7.5):
        o.append(boule((-20.5, -6.3, z), (1.6, 1.2, 1.6), "fil", 2))
    o.append(H.limb([(-20.5, 0, 16), (-20, 0, -8), (-21.5, 0, -30), (-19.5, 0, -52), (-15, 0, -64)], [4.0, 4.0, 4.1, 4.4, 5.4], "wood", 18, 80, .6))
    m = manche(-56, -34, 4.9, "leather", 90, 1.1, .15)
    P = getV(m)
    P[:, 0] += np.interp(P[:, 2], [-64, -52, -30], [-15, -19.5, -21.5])
    setV(m, P)
    o.append(m)
    g = np.random.default_rng(12)
    C_ = []
    for i, (x, z, s) in enumerate(((36, 28, 1.25), (44, 10, .8), (41, -14, 1.3), (30, -34, 1.05), (12, -42, .8), (46, -34, .7), (22, 40, .85), (4, 45, .6), (47, 36, .55), (-2, -34, .55), (34, 46, .5), (22, -48, .5))):       # copeaux
        k = relief([(-5.5, -2.0), (-2, -3.4), (4.8, -2.4), (6.6, .4), (2.5, 2.8), (-3.6, 2.4)], 1.0, "copeau", .9, .35, faces=900, base_=.6)
        V = getV(k)
        V[:, 1] += .05 * V[:, 0] ** 2 + .3 * np.sin(V[:, 0] * 2.0)
        setV(k, V)
        e = place(relief([(-5.0, -1.8), (4.4, -2.2), (6.0, .3), (-3.4, 2.1)], .8, "ecorce_", .9, .4, faces=500, base_=.4), (0, 1.0, 0))
        C_ += pose([k, e] if i % 3 == 0 else [k], (x, -8 + g.uniform(-6, 4), z), tuple(g.uniform(0, 360, 3)), s * 1.15)
        if i % 3:
            bpy.data.objects.remove(e)
    TR = (((4, 0, 5), (0, 0, -10), 1.0), ((-3, 0, 0), (4, 17, 0), .88))
    tr(o, *TR)
    pose(C_, (-1, 0, 0), (0, 0, 0), .96)
    vue(53, 30)

    def av(T):
        c = pt((0, 0, 0), *TR)
        halo(T, c + (.1, 0), .75, (.55, .80, .40), .35, 1.6)
        for k, w in ((0, .022), (.09, .013), (-.10, .010)):       # la course de la lame
            arc(T, c + (-.25, -.65), 1.18 + k, 28, 112, w * 2.2, [(0, (.02, .03, .01)), (.5, (.35, .45, .20)), (1, (1.4, 1.5, 1.0))], 1.0, 0, 6, .6, .8, .6)

    def ap(T):
        etoile(T, pt((fil_[24][0], 0, fil_[24][1]), *TR), .13, (2.5, 2.5, 2.2), .9, 8, .08)
        r = np.random.default_rng(4)
        for i in range(40):                                 # sciure
            a = r.uniform(-1.1, 1.1)
            p = AXE((.10, .02)) + AXE((math.cos(a), math.sin(a))) * r.uniform(.6, 1.05)
            halo(T, p, r.uniform(.004, .010), (1.2, .85, .42), r.uniform(.5, 1.2), 1.2)
    peindre("I76", [*o, *C_], (.36, .46, .20), 88, (1, .95, .84), 3.8, (1, .74, .40), 6, (.62, .92, .85), 8, (.115, .125, .115), k=1.3, expo=1.45, av=av, ap=ap)


def i77():
    """Sceau de faille : disque bleu et or, fendu, l'energie bout dans la fissure."""
    base(energie=((.50, .92, 1.0), dict(glow=1, hi=2.0)))
    laiton("gold", (.560, .325, .085), .28)
    mk("email", (.016, .075, .330), .20, .1, lo=.28, hi=2.3, edge=1.5, bump=.4, bump_scale=.6, ao=7, cavity=.95, cav_col=(.002, .008, .05))
    acier("noir", (.040, .044, .062), .34, .32, 3.0)
    gemme("ciel", (.01, .10, .45), (.10, .58, 1.0), (.88, .98, 1), 2.6)
    v = Vol((-42, -9, -42), (42, 10, 42), .55)
    r, a = np.hypot(v.X, v.Z), np.arctan2(v.Z, v.X)
    n = bruit_v(v, 7, .5, 3)
    zig = lambda z: 2.0 + 5.5 * (2 * np.abs(((z + 7) / 21) % 1 - .5) - .5) * 2 + 2.4 * np.sin(z * .55 + 1) + 1.0 * np.sin(z * 1.37)
    f = v.X - zig(v.Z) + bruit_v(v, 4, 1.6, 9)
    e = np.interp(r, [0, 26, 27, 29, 31.5, 32.5, 36, 38.5, 40], [2.6, 2.6, 4.2, 5.0, 4.2, 5.4, 6.6, 5.6, 1.5])
    dents = 39 + 1.3 * np.sign(np.cos(a * 16)) * 1.0
    corps = np.maximum(r - dents, np.abs(v.Y) - e) + .4 * n
    or_ = np.maximum(corps, 26.4 - r)
    ch = np.maximum(np.maximum(r - 27.0, np.abs(v.Y) - 2.8), 0 * r - 9) + .2 * n
    ray = np.minimum(np.abs(((a / (2 * PI) * 8 + .5) % 1) - .5) * 2 * PI / 8 * np.maximum(r, 1), 99)       # soleil a huit branches
    etl = np.maximum(ray - np.interp(r, [8, 12, 24, 25], [3.8, 3.0, .5, .1]), np.maximum(8 - r, r - 25))
    an2 = np.abs(r - 18.0) - .8
    deco = np.maximum(np.minimum(etl, np.minimum(an2, np.maximum(r - 12, 7.6 - r))), np.abs(v.Y) - 4.2) + .2 * n
    A, Z = [], []
    for s, L in ((1, A), (-1, Z)):
        c_ = s * f + 2.1
        for D, m, k in ((or_, "gold", 26000), (ch, "email", 12000), (deco, "gold", 16000)):
            L.append(v.mesh(np.maximum(D, c_).astype(np.float32), M[m], k))
    for i in range(16):                                     # signes frappes dans l'anneau
        t = i * PI / 8 + PI / 16
        for q in signe(i, 2.0, .36, "noir"):
            place(q, (0, 0, 0), (90, 0, 0))
            place(q, (0, 0, 29.6), (0, 0, 0))
            place(q, (0, -4.9, 0), (0, math.degrees(t), 0))
            c = getV(q).mean(0)
            (Z if c[0] > zig(c[2]) else A).append(q)
    for s, L in ((1, A), (-1, Z)):                          # le joyau du centre, casse lui aussi
        w = Vol((-9, -11, -9), (9, 3, 9), .3)
        q = np.maximum(w.full(ell((0, -2, 0), (7.6, 6.6, 7.6))), s * (w.X - zig(w.Z)) + 1.2)
        L.append(w.mesh(q.astype(np.float32), M["ciel"], 5000))
    g = np.random.default_rng(8)
    E = []
    for i in range(11):                                     # eclats qui flottent dans la fissure
        z = g.uniform(-36, 38)
        s = g.uniform(1.6, 3.6)
        E.append(place(rock(60 + i, (s * 2, s * 1.3, s * 1.8), 12, 3, .5, .9, .02, .02, M["gold" if i % 3 else "email"]), (float(zig(z)) + g.normal() * 1.6, -8 - g.uniform(0, 8), z), tuple(g.uniform(0, 360, 3))))
    zz = np.linspace(-39, 39, 70)
    E.append(tu([(float(zig(z)), 1.5, z) for z in zz], 1.5 + .7 * np.sin(zz * .8) ** 2, 8, "energie"))
    tr(A, ((-3.4, 0, .8), (0, 0, 9), 1.0))
    tr(Z, ((3.6, 1.0, -2.6), (0, 4, -10), 1.0))
    TR = (((0, 0, 0), (0, 0, -27), 1.0), ((0, 0, 0), (12, 14, 0), 1.06))
    o = tr(A + Z + E, *TR)
    for z in (-24, 0, 24):
        point(place_pts(AXE([(float(zig(z)), -5, z)]), *TR)[0], (.25, .70, 1), 3, 5)
    vue(52, 34)
    Q = proj(place_pts(AXE([(float(zig(z)), 0, z) for z in np.linspace(-41, 41, 40)]), *TR))
    c = Q.mean(0)

    def av(T):
        halo(T, c, .60, (.10, .55, 1.3), .22, 1.6)
        D = distance(Q[::2], 1.6)
        T.ajoute(np.exp(-D / .11) * .55, (.10, .60, 1.4))

    def ap(T):
        D = distance(Q[::2], 1.6)
        T.ajoute(np.exp(-D / .055) * .38, (.12, .75, 1.6))
        T.ajoute(np.exp(-(D / .013) ** 2) * .6, (1.0, 1.9, 2.4))
        for i, (p, d) in enumerate(((4, (-.40, -.10)), (12, (.42, .05)), (20, (-.44, .16)), (28, (.40, .20)), (36, (-.34, .20)))):
            foudre(T, Q[p], Q[p] + d, (.25, .80, 1.7), .0055, i + 3, 1, .22, .55, (1, 1.3, 1.5))
        etincelles(T, 26, c, .8, (.45, .85, 1), 6, 90, 2.0, .005, .035, 2.0)
    peindre("I77", o, (.58, .42, .18), 89, (1, .95, .88), 3.7, (1, .72, .36), 7, (.40, .70, 1), 8, (.11, .12, .14), k=1.2, expo=1.42, av=av, ap=ap)


def i78():
    """Carquois de midi : carquois d'or plein de fleches de soleil."""
    base(soleil_=((1.0, .66, .12), dict(glow=1, hi=1.9)))
    laiton("gold", (.600, .345, .080), .26, lo=.22, hi=1.9)
    cuir("cuir", (.190, .040, .022), lo=.28, hi=2.3, bump=.6)
    cuir("sombre", (.050, .022, .018), hi=2.6)
    nacre("plume", .9, .5)
    gemme("ambre", (.50, .14, .0), (1.0, .58, .04), (1, .96, .60), 2.8, .06, .05, .4)
    mk("fut", (.560, .360, .130), .4, .3, lo=.4, hi=1.6)
    v = Vol((-19, -15, -52), (19, 15, 20), .5)
    r = np.interp(v.Z, [-50, -44, -10, 10, 16], [8.6, 9.8, 13.0, 14.6, 15.4])
    D = ((np.hypot(v.X, v.Y / .80) - r) * .88).astype(np.float32)
    n = bruit_v(v, 7, .5, 3)
    lev = 14 + 3.4 * np.cos(np.arctan2(v.X, -v.Y))          # levre haute devant
    o = [v.mesh(np.maximum(np.maximum(D + n, -(D + 2.0)), np.maximum(-50 - v.Z, v.Z - lev)).astype(np.float32), M["cuir"], 16000)]
    o.append(v.mesh(np.maximum(D + 1.8, np.maximum(-50 - v.Z, v.Z - 4)).astype(np.float32), M["sombre"], 3000))
    fr = np.arctan2(v.X, -v.Y)
    def couche(R, lo=.2, hi=2.0, m="gold", k=9000, kk=.6):
        o.append(plaque(v, (D + .5 * n).astype(np.float32), lo, hi, R.astype(np.float32), m, k, kk))
    couche(np.maximum(v.Z - lev - .3, lev - 7 + 1.8 * np.cos(fr * 6) - v.Z), .2, 2.4)
    for q in (.4, 6.6):
        o.append(filet(v, D, 2.6, v.Z - lev + q - (q > 1) * 1.8 * np.cos(fr * 6) * 0, 1.0, "gold", 6000))
    couche(np.maximum(v.Z + 38 + 3.0 * np.cos(fr * 4), -50.4 - v.Z), .2, 2.4)
    o.append(filet(v, D, 2.4, v.Z + 38 + 3.0 * np.cos(fr * 4), 1.0, "gold", 5000))
    couche(np.abs(v.Z + 22) - 2.6, .4, 2.6)
    o.append(boule((0, 0, -50), (9.4, 7.8, 4.0), "gold", 4))
    o.append(boule((0, 0, -54.5), (3.0, 3.0, 3.0), "ambre", 3))
    c = AXE((0, -12.4, -4.0))                               # le soleil
    k = [lathe([(.01, 0), (6.8, 0), (7.6, 1.2), (6.6, 2.6), (5.4, 2.4)], 44, M["gold"]), boule((0, 0, 2.2), (5.4, 5.4, 2.6), "ambre", 4)]
    pose(k, (0, 0, 0), (90, 0, 0))
    for i in range(16):
        a = i * 22.5
        l = 9.2 if i % 2 == 0 else 5.4
        q = relief([(-2.0, 7.2), (2.0, 7.2), (1.2 + (i % 2 == 0) * .4, 7.2 + l * .5), (0, 7.2 + l), (-1.3, 7.2 + l * .45)], 1.1, "gold", .9, .3, faces=500, base_=.6)
        k.append(place(q, (0, 0, 0), (0, a, 0)))
    pose(k, (0, 0, 0), (-7, 0, 0))
    for q in k[2:]:                                         # les rayons epousent le cuir
        V = getV(q)
        V[:, 1] += .030 * V[:, 0] ** 2
        setV(q, V)
    o += pose(k, tuple(c))
    B_ = []
    g = np.random.default_rng(3)
    bouts = []
    for i, (x, y, a, b, h) in enumerate(((-7.5, 2, -15, 4, 40), (-3, 5, -6, -5, 46), (2.6, 5, 5, -4, 48), (7.5, 2, 14, 3, 41), (-4.4, -4, -8, 9, 33), (4.6, -4, 8, 9, 35))):       # les fleches, empennage en l'air
        q = [tu([(0, 0, -14), (0, 0, h)], 1.05, 8, "fut", 6), boule((0, 0, h + 1), (1.6, 1.6, 2.2), "gold", 2), place(bague(h - 21, 1.6, 1.2, "gold"), (0, 0, 0))]
        for j_ in range(3):
            for s in range(1):
                f = plume((.4, h - 20.5), (.18, 1), 21, 5.0, (.62, .035, .008), (1.0, .50, .06), (.10, .42), "plume", .05, .5)
                V = getV(f)
                V[:, 0] = np.where(V[:, 0] < 0, V[:, 0] * .15, V[:, 0])
                setV(f, V)
                q.append(place(f, (0, 0, 0), (0, 0, j_ * 120 + 20 + i * 25)))
        pose(q, (0, 0, 0), (-b, a, 0))
        o += pose(q, (x, y, 8))
        bouts.append((x, y, a, b, h))
    s_ = tu([(12, 6, 10), (22, 8, 4), (26, 8, -14), (20, 7, -32), (10, 5, -38)], [1.8, 2.0, 2.0, 2.0, 1.8], 9, "cuir", 40)       # bretelle
    V = getV(s_)
    o.append(s_)
    o += [boucle_ for boucle_ in [boule((12.5, 5, 10.4), 3.0, "gold", 3), boule((10.5, 4, -38), 2.8, "gold", 3)]]
    TR = (((0, 0, -3), (0, 0, -12), .88), ((2, 0, -2), (8, 24, 0), 1.0))
    tr(o, *TR)
    point(place_pts(AXE([(0., -6, 30)]), *TR)[0], (1, .60, .14), 4, 6)
    vue(53, 31)
    c2 = pt((0, 0, 40), *TR)

    def av(T):
        halo(T, c2, .55, (1.1, .62, .14), .50, 1.6)
        rayons(T, c2, (1.6, 1.0, .32), .42, 5, 7, .9)

    def ap(T):
        halo(T, c2, .42, (1.5, .60, .10), .12, 1.6)
        halo(T, pt(tuple(c + (0, -6, 0)), *TR), .14, (1.8, .95, .20), .55, 1.4)
        etoile(T, pt(tuple(c + (-1, -6, 2)), *TR), .10, (2.6, 2.0, .9), .8, 0, .09)
        etincelles(T, 30, c2, .8, (1, .78, .30), 5, 60, 1.2, .005, .035, 2.0)
    peindre("I78", o, (.20, .46, .86), 90, (1, .95, .84), 3.6, (1, .70, .30), 7, (.70, .86, 1), 7, (.115, .12, .14), k=1.3, expo=1.36, av=av, ap=ap)


def i79():
    """Buveuse de sorts : epee courte et sombre, son coeur violet boit des filaments."""
    base(sang_v=((.70, .16, 1.0), dict(glow=1, hi=1.8)))
    acier("noir", (.036, .034, .050), .28, .30, 3.6, edge=3.0, bump=.5, streak=(1, 1, .3))
    acier("fil", (.330, .330, .400), .20, .34, 1.9, bump=.3)
    acier("fer", (.080, .078, .105), .32, .30, 3.0, edge=2.6)
    cuir("leather", (.060, .022, .070), hi=2.8)
    gemme("viol", (.060, .002, .14), (.60, .05, 1.0), (1, .74, 1), 2.8, .06, .05, .5)
    droit = [(8.6, 2), (12.6, 12), (9.6, 24), (10.6, 42), (9.0, 56), (0, 72)]
    pts = [tuple(p) for p in lisse2(droit[:-1], 30)] + [(0, 72)] + [(-x, z) for x, z in lisse2(droit[:-1], 30)[::-1]]
    v = Vol((-16, -7, 0), (16, 7, 74), .40)
    d = poly(v, np.asarray(pts, float))
    L_ = [p for p in pts if p[1] > 3]
    q = dist2(v, L_)
    e = np.minimum(np.minimum(3.4, np.maximum(-d, 0) * 1.1 + .3), .2 + q * .46)
    D = np.maximum(d, np.abs(v.Y) - e + .25 * bruit_v(v, 6, .9, 5, 3))
    tr_ = np.maximum(np.hypot(v.X, (v.Z - 16) * .78) - 7.0, -99)       # la lame est percee autour du coeur
    D = np.maximum(D, -tr_)
    rn = np.maximum(np.abs(v.X) - 1.3 + .018 * np.maximum(v.Z - 30, 0), np.abs(v.Z - 43) - 17)
    D = np.maximum(D, -np.maximum(rn, 1.6 - np.abs(v.Y))).astype(np.float32)
    l = 3.2 + .5 * np.sin(v.Z * .4)
    o = [v.mesh(np.maximum(D, l - q).astype(np.float32), M["noir"], 28000), v.mesh(np.maximum(D + .10, q - l).astype(np.float32), M["fil"], 24000)]
    o.append(tu([(0, -1.6, 27), (.3, -1.7, 44), (0, -1.6, 59)], [.7, .8, .1], 7, "sang_v", 30))
    cz = 15.0
    k = Vol((-9, -7, 4), (9, 7, 26), .32)                   # un coeur de pierre
    k.add(ell((-2.6, 0, cz + 2.4), (3.9, 3.6, 4.4))), k.add(ell((2.8, 0, cz + 1.8), (3.7, 3.4, 4.0)), .5)
    k.add(limb([(0, 0, cz + 1), (.4, 0, cz - 6.4)], [4.6, .6], 10), 1.6)
    k.add(limb([(1.2, 0, cz + 5), (1.6, 0, cz + 9.4)], [1.7, 1.2], 6), .8), k.add(limb([(-1.6, 0, cz + 5), (-3.4, 0, cz + 8.6)], [1.5, 1.0], 6), .8)
    o.append(k.mesh((k.D + bruit_v(k, 3, .4, 3)).astype(np.float32), M["viol"], 7000))
    for i in range(6):                                      # veines de fer qui le tiennent
        a = i * PI / 3 + .3
        o.append(horn([(math.cos(a) * 9.0, -1.0, cz + 1 + math.sin(a) * 10.5), (math.cos(a) * 6.0, -4.2, cz + 1 + math.sin(a) * 7.0), (math.cos(a + .4) * 2.6, -4.6, cz + 1 + math.sin(a + .4) * 3.2)], 1.6, .12, "fer", 16, 8))
    for s in (1, -1):                                       # garde : deux ailes de fer qui remontent
        o.append(horn([(0, 0, 0), (s * 10, 0, -2.0), (s * 19, 0, 1.5), (s * 25, 0, 10), (s * 24, 0, 19)], 4.8, .15, "fer", 40, 14))
        o.append(horn([(s * 9, 0, -1.5), (s * 16, 0, -6), (s * 23, 0, -7)], 3.0, .12, "fer", 20, 10))
        o.append(boule((s * 11, -3.4, -1.0), (1.8, 1.4, 1.8), "viol", 3))
    o.append(boule((0, 0, -.6), (7.0, 5.0, 4.6), "fer", 4))
    o.append(manche(-28, -3, 3.7, "leather", 110, 1.05, .17, .95))
    for z in (-28, -15.5, -4.5):
        o.append(bague(z, 4.6, 1.3, "fer"))
    o.append(bosse_(lathe([(3.4, -28), (5.4, -30), (6.0, -33.5), (4.0, -37), (1.8, -40), (.01, -45)], 8, M["fer"], cap=False, smooth=False), .15, 4))
    TR = (((0, 0, -14), (0, 0, 0), 1.10), ((0, 0, 0), (0, 0, 15), 1.0), ((0, 0, -1), (5, 36, 0), .98))
    tr(o, *TR)
    point(place_pts(AXE([(0., -14, cz)]), *TR)[0], (.62, .12, 1), 10, 5)
    vue(52, 30)
    c = pt((0, -4, cz), *TR)

    def spire(a0, r0, tour, n=9):                           # filament happe par le coeur
        t = np.linspace(0, 1, n)
        r = r0 * (1 - t) ** 1.15 + .02
        a = a0 + tour * t ** 1.5
        return np.stack([c[0] + np.cos(a) * r, c[1] + np.sin(a) * r], 1)

    def av(T):
        halo(T, c, .70, (.45, .06, 1.0), .55, 1.5)
        for i in range(9):
            P = spire(i * 2 * PI / 9 + .2, 1.45, 2.1 + .5 * math.sin(i * 2.3))
            w = np.array([.004, .012, .017, .019, .018, .015, .011, .007, .004]) * (1.3 if i % 2 else .8)
            filet_(T, P, w * 2.6, (.45, .05, .95), .60, 1.0, doux=.03)
            filet_(T, P, w * .75, (1.5, .75, 2.2), 1.0, 1.4, doux=.03)

    def ap(T):
        for i in (1, 4, 6):                                 # quelques-uns passent devant la lame
            P = spire(i * 2 * PI / 9 + .55, .75, 2.3)
            filet_(T, P, np.array([.002, .010, .014, .015, .014, .012, .009, .006, .003]) * 1.6, (.55, .08, 1.1), .45, 1.0, doux=.02)
            filet_(T, P, np.array([.001, .004, .006, .007, .007, .006, .005, .004, .002]), (1.9, 1.1, 2.5), 1.0, 1.3, doux=.02)
        halo(T, c, .22, (1.2, .20, 2.0), .60, 1.5)
        halo(T, c + (-.02, .03), .05, (2.8, 2.0, 3.0), .85, 1.2)
        etincelles(T, 26, c, .9, (.80, .36, 1), 6, 90, 3.0, .005, .03, 2.0)
    peindre("I79", o, (.24, .34, .62), 91, (1, .96, .94), 4.2, (.70, .28, 1), 8, (.60, .72, 1), 9, (.12, .115, .15), k=1.2, expo=1.52, av=av, ap=ap)


def ruban(P, W, mat, ep=.9):
    """Bande : axe P, demi-largeur vectorielle W ; section bombee."""
    P, W = np.asarray(P, float), np.asarray(W, float)
    m = 11
    u = np.linspace(-1, 1, m)
    n = np.cross(np.gradient(P, axis=0), W)
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
    G = P[:, None] + W[:, None] * u[None, :, None] + n[:, None] * (.30 * (1 - u ** 2) * np.linalg.norm(W, axis=1)[:, None] * .5)[..., None]
    k = len(P)
    o = mesh("ruban", G.reshape(-1, 3), [(i * m + j_, i * m + j_ + 1, (i + 1) * m + j_ + 1, (i + 1) * m + j_) for i in range(k - 1) for j_ in range(m - 1)], M[mat])
    apply_mod(o, "SOLIDIFY", thickness=ep, offset=0)
    apply_mod(o, "SUBSURF", levels=1, render_levels=1)
    return o


def i80():
    """Ruban de vif-argent : mercure noue autour d'un anneau de bronze noir."""
    base(boite1=((.34, .33, .32), dict(glow=1, hi=1.0)), boite2=((.08, .15, .30), dict(glow=1, hi=1.0)))
    mk("merc", (.42, .45, .50), .07, 1.0, lo=.70, hi=1.15, edge=.35, ao=6, bump=0, cavity=.85, doux=.01)
    mk("bronze", (.150, .085, .036), .34, 1.0, lo=.24, hi=2.4, edge=2.2, cool=.1, ao=8, scale=.10, bump=.4, cavity=.95)
    laiton("gold", (.560, .325, .085), .28)
    R = 27.0
    an = rond(R, 4.2, "bronze", n=160, seg=22)
    o = [bosse_(an, .35, 5)]
    for i in range(30):                                     # anneau perle
        a = i * 2 * PI / 30
        o.append(boule((math.cos(a) * R, -4.2, math.sin(a) * R), 1.15, "gold", 2))
    for d in (-3.4, 3.4):
        o.append(rond(R + d, .55, "gold", (0, -3.2, 0), n=140, seg=6))
    t = np.linspace(0, 1, 260)                              # le ruban tourne autour de l'anneau
    th = np.radians(-168 + 150 * t)
    ph = 2 * PI * 5.0 * t + 1.0
    rr = 6.6 + .5 * np.sin(t * 40)
    er, et = np.stack([np.cos(th), 0 * t, np.sin(th)], 1), np.stack([-np.sin(th), 0 * t, np.cos(th)], 1)
    P = er * (R + rr * np.cos(ph))[:, None] + np.outer(np.sin(ph) * rr, (0, -1, 0))
    o.append(ruban(P, et * 4.6 + er * .8, "merc", 1.4))
    N_ = AXE((19.0, -9.5, -19.0))                           # le noeud, en bas a droite
    def bande(pts, larg, tw0, tw1, n=120):
        S_ = spline(AXE(pts, float), n)
        T_ = np.gradient(S_, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        b = np.cross(T_, (0, -1, 0))
        b /= np.linalg.norm(b, axis=1)[:, None] + 1e-9
        c = np.cross(T_, b)
        w = np.radians(np.linspace(tw0, tw1, n))
        return ruban(S_, (b * np.cos(w)[:, None] + c * np.sin(w)[:, None]) * np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(larg)), larg)[:, None], "merc", 1.4)
    o.append(bande([N_ + (0, 0, 0), N_ + (14, -5, 10), N_ + (24, -4, 21), N_ + (17, 1, 27), N_ + (7, 3, 17), N_ + (-1, 0, 2)], [2.6, 5.0, 6.0, 6.0, 5.0, 2.6], 20, 60))       # boucles
    o.append(bande([N_ + (0, 0, 0), N_ + (-14, -6, -1), N_ + (-27, -7, 4), N_ + (-26, -2, 13), N_ + (-13, 0, 10), N_ + (1, 0, 1)], [2.6, 5.0, 6.0, 5.6, 4.6, 2.6], -20, -60))
    o.append(bande([N_ + (0, 0, 0), N_ + (8, -5, -10), N_ + (3, -7, -21), N_ + (14, -6, -29), N_ + (24, -5, -26)], [2.8, 5.0, 5.4, 4.2, .4], 10, 70))       # les pans
    o.append(bande([N_ + (0, 0, 0), N_ + (-9, -6, -9), N_ + (-22, -8, -9), N_ + (-32, -6, -20), N_ + (-46, -5, -20)], [2.8, 5.0, 5.2, 4.0, .4], -10, -80))
    k = Vol(N_ - 9, N_ + 9, .4)
    k.add(ell(tuple(N_ + (0, -1.5, 0)), (6.0, 5.0, 5.4)))
    X_, Z_ = k.X - N_[0], k.Z - N_[2]
    o.append(k.mesh((k.D + .8 * np.cos((X_ + Z_ * .5) * 1.3)).astype(np.float32), M["merc"], 6000))
    g = np.random.default_rng(7)
    for p, s in (((46, -14, -41), 3.4), ((51, -14, -34), 1.8), ((41, -14, -50), 1.7), ((-31, -15, -34), 2.8), ((-37, -15, -45), 3.8), ((-29, -15, -47), 1.7), ((-45, -14, -36), 1.6), ((22, -16, -50), 2.6), ((10, -14, -44), 1.7), ((46, -10, 14), 1.7), ((-10, -14, -46), 1.4)):       # gouttes de mercure
        o.append(boule(p, (s, s, s * g.uniform(1.0, 1.25)), "merc", 4))
    TR = (((-1, 0, 6), (0, 0, 0), .90), ((0, 0, 0), (12, 0, 0), 1.0), ((0, 0, 0), (0, 0, -22), 1.0))
    tr(o, *TR)
    BL = [((-150, -120, 90), (55, 90)), ((130, -150, 20), (22, 120)), ((0, -190, -120), (120, 16)), ((40, -120, 190), (90, 14)), ((-120, -160, -60), (12, 60))]       # boites a lumiere, hors cadre : le mercure les reflete
    for i, (p, (w, h)) in enumerate(BL):
        q = mesh("boite", [(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], [(0, 1, 2, 3)], M["boite1" if i % 2 == 0 else "boite2"], False)
        d = -AXE(p, float) / np.linalg.norm(p)
        place(q, p, (math.degrees(math.asin(-d[2])) * -1, 0, math.degrees(math.atan2(-d[0], d[1]))))
        o.append(q)
    vue(52, 30)

    def av(T):
        halo(T, (.05, 0), .80, (.80, .24, .42), .40, 1.6)

    def ap(T):
        for p, r_ in ((N_ + (-1, -8, 3), .13), (N_ + (21, -6, 24), .09), (AXE((-22, -8, 14)), .08)):
            etoile(T, pt(tuple(p), *TR), r_, (2.3, 2.5, 2.8), .85, 12, .08)
    peindre("I80", o, (.62, .16, .30), 92, (1, .97, .94), 2.6, (1, .50, .62), 5, (.62, .82, 1), 5, (.07, .07, .09), k=1.35, expo=1.25, av=av, ap=ap, detail=1.2, spp=80)


def i81():
    """Eclat d'orage : une pointe de lance en cristal jaune, la foudre court dessus."""
    base(eclair=((1.0, .92, .40), dict(glow=1, hi=2.0)))
    gemme("jaune", (.20, .055, .0), (.86, .43, .012), (1, .92, .45), 1.25, .045, .05, .60)
    acier("noir", (.052, .058, .080), .34, .32, 3.0)
    cuir("leather", (.060, .040, .036), hi=2.6)
    g = np.random.default_rng(5)

    def pointe(l, w, ep, seed):                             # silex de cristal : grandes facettes franches
        r = np.random.default_rng(seed)
        o = ico(6, M["jaune"])
        P = getV(o) * l
        F = []
        for s in (1, -1):
            for y in (1, -1):
                for h, k in ((.62, .50), (.20, .92), (-.30, .98), (-.72, .72)):
                    e = math.atan2(.55 if h > 0 else -.60, 1) * abs(h)
                    n = AXE((s * .62 + r.normal() * .05, y * .78, math.sin(e) * .85 + r.normal() * .05))
                    n /= np.linalg.norm(n)
                    c = AXE((s * w * k * .52, y * ep * k * .52, h * l * .5))
                    F.append((n, float(n @ c)))
            n = AXE((s * .93, 0, .36))
            n /= np.linalg.norm(n)
            F.append((n, float(n @ AXE((0, 0, l * .5)))))
            n = AXE((s * .80, 0, -.60))
            n /= np.linalg.norm(n)
            F.append((n, float(n @ AXE((s * w * .55, 0, -l * .30)))))
        F.append((AXE((0, 0, -1.)), l * .44)), F.append((AXE((0, 0, 1.)), l * .5))
        for _ in range(6):
            for n, d in F:
                P = cut(P, n, d, .15)
        setV(o, P)
        o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
        return o
    o = [place(pointe(88, 27, 15, 4), (0, 0, 12))]
    for (x, y, z, l, w, a, b) in ((13, -3, -16, 34, 11, 32, 8), (-13, -2, -18, 30, 10, -36, 6), (6, -8, -22, 24, 9, 14, 26), (-5, 7, -20, 30, 10, -12, -22)):       # eclats au pied
        o.append(place(pointe(l, w, w * .7, int(l + a) + 60), (x, y, z), (b, a, 0)))
    v = Vol((-15, -13, -44), (15, 13, -16), .45)            # monture brisee
    v.add(limb([(0, 0, -20), (0, 0, -30), (0, 0, -42)], [10.5, 7.4, 5.0], 14, ((0, 1, 0), .86)))
    D = (v.D + 1.5 * np.sin(np.arctan2(v.X, v.Y) * 3 + v.Z * .32) + bruit_v(v, 5, .8, 3)).astype(np.float32)
    o.append(v.mesh(np.maximum(D, v.Z + 21 + 3 * np.sin(np.arctan2(v.X, v.Y) * 4)).astype(np.float32), M["noir"], 10000))
    for i in range(5):
        a = i * 2 * PI / 5 + .3
        o.append(horn([(math.cos(a) * 8, math.sin(a) * 7, -27), (math.cos(a) * 14, math.sin(a) * 12, -19), (math.cos(a) * 13, math.sin(a) * 10.5, -8), (math.cos(a) * 9.5, math.sin(a) * 7.4, 2)], 3.2, .12, "noir", 24, 9))
    for q in range(5):
        o.append(rond(5.8, 1.1, "leather", (0, 0, -34 - q * 2.1), (6, 0, 0), n=36, seg=8))
    E = [(-2, -15), (3, -4), (-3, 6), (4, 17), (0, 27), (3, 38), (0, 50)]
    TR = (((0, 0, -4), (0, 0, 24), .95), ((1, 0, -3), (6, -23, 0), .90))
    tr(o, *TR)
    point(place_pts(AXE([(0., -30, 14)]), *TR)[0], (1, .78, .20), 2, 6)
    vue(53, 30)
    c, b_ = pt((0, 0, 10), *TR), pt((0, 0, 55), *TR)

    def av(T):
        n = np.clip(.5 + 1.3 * bruit(X * 1.7 + 3, Y * 2.5, 5, 21), 0, 1)      # nuages d'orage
        T.C *= (.55 + .9 * n)[..., None]
        T.ajoute(sstep(.55, .95, n) * .35, (.16, .26, .55))
        halo(T, b_, .60, (.70, .56, .16), .32, 1.6)
        foudre(T, (.96, .98), b_, (1.1, .85, .20), .010, 4, 3, .20, .85, (1.6, 1.5, 1.0))
        foudre(T, (-.99, .30), pt((-12, 0, 6), *TR), (1.0, .75, .18), .009, 9, 3, .20, .9, (1.4, 1.3, .8))
        foudre(T, (.99, -.55), pt((12, 0, -12), *TR), (1.0, .75, .18), .009, 14, 3, .20, .9, (1.4, 1.3, .8))

    def ap(T):
        Q = [pt((x, -9, z), *TR) for x, z in E]
        for i in range(len(Q) - 1):
            foudre(T, Q[i], Q[i + 1], (1.5, 1.05, .25), .0048, 20 + i, 1, .22, .60, (1.8, 1.8, 1.4))
        halo(T, b_, .13, (2.0, 1.6, .55), .45, 1.4)
        etoile(T, b_, .17, (2.4, 2.2, 1.3), .8, 14, .06)
        etincelles(T, 28, c, .85, (1, .88, .36), 6, 90, 3.0, .005, .035, 2.1)
    peindre("I81", o, (.16, .24, .46), 93, (1, .97, .88), 3.0, (1, .62, .20), 4, (.52, .70, 1), 4.5, (.085, .09, .12), k=1.2, expo=1.24, av=av, ap=ap)


def i82():
    """Hache du foyer : petite hache barbue, tranchant porte au rouge, manche brule."""
    base(braise=((1.0, .34, .03), dict(glow=1, hi=2.2)))
    acier("fer", (.062, .060, .068), .46, .26, 3.0, edge=2.6, bump=.9, bump_scale=.5)
    acier("fer2", (.120, .116, .125), .36, .30, 2.5, edge=2.3, bump=.6)
    nacre("chaud", 2.6, .5)
    lave("charbon", (.026, .018, .016), (1, .30, .03), .10, .055, 9, .85)
    mk("wood", (.105, .056, .030), .65, lo=.24, hi=2.5, edge=1.7, streak=(1, 1, .15), bump=.8, scale=.10, cavity=.95)
    cuir("leather", (.085, .044, .028), hi=2.4)
    fil_ = lisse2([(-27, 23), (-32, 12), (-34, -2), (-33, -17), (-28, -33)], 44)      # tranchant a gauche
    pts = [(4, 9), (-6, 10), (-16, 15)] + [tuple(p) for p in fil_] + [(-21, -26), (-15, -15), (-10, -9), (4, -8)]
    def plus(v, D):                                         # encoches du fil
        for z, r_ in ((14, 1.7), (-7, 2.3), (-21, 1.5)):
            x = np.interp(z, fil_[::-1, 1], fil_[::-1, 0]) - .4
            D = np.maximum(D, r_ - np.hypot(v.X - x, (v.Z - z) * 1.3))
        return D.astype(np.float32)
    o = tranche(pts, fil_, 5.0, "fer", "chaud", lim=15.0, pente=.30, bosse=1.3, seed=9, pas=.42, faces=46000, plus=plus)
    V = getV(o[1])
    q = np.sqrt(((V[:, None, ::2] - fil_[None]) ** 2).sum(-1).min(1)) + 2.6 * fbm(V / 7, 4, 3)
    t = np.clip(1 - q / 14.0, 0, 1)
    C_ = np.asarray([[np.interp(x, [0, .22, .45, .68, .86, 1.0], ch) for ch in ((.040, .12, .62, 1.0, 1.0, 1.0), (.036, .020, .045, .20, .56, .90), (.040, .014, .006, .010, .08, .42))] for x in np.linspace(0, 1, 256)])[(t * 255).astype(int)]
    set_col(o[1], "peint", np.concatenate([C_, np.interp(t, [0, .2, .5, 1], [0, .05, .55, 1.0])[:, None]], 1).astype(np.float32))
    v = Vol((-9, -11, -13), (14, 11, 13), .45)              # oeil et talon carre
    v.add(limb([(0, 0, -11), (0, 0, 11)], [7.6, 7.4], 6, ((0, 1, 0), .92)))
    v.D = np.maximum(v.D, np.abs(v.Z) - 10).astype(np.float32)
    v.add(box((8, 0, 0), (5.0, 5.4, 6.6), 1.4), 1.6)
    o.append(v.mesh((v.D + bruit_v(v, 4.5, 1.0, 5)).astype(np.float32), M["fer"], 12000))
    for z in (-5.5, 5.5):
        o.append(boule((0, -7.0, z), (1.7, 1.2, 1.7), "fer2", 2))
    for x, z in ((-8, 0), (-11, 4.5)):                      # une flamme frappee dans le fer
        pass
    o.append(H.limb([(0, 0, 15), (.4, 0, 4), (-.5, 0, -12), (.6, 0, -26)], [3.6, 4.3, 4.4, 4.3], "charbon", 22, 70, 1.0))
    o.append(H.limb([(.6, 0, -25), (-.8, 0, -40), (1.4, 0, -55), (-3, 0, -66)], [4.3, 4.3, 4.6, 5.6], "wood", 18, 60, .5))
    r = np.random.default_rng(6)
    for i in range(16):                                     # la ou le feu mange le bois
        a, z = r.uniform(PI, 2 * PI), r.uniform(-27, -11)
        o.append(place(rock(30 + i, (3.0, 2.0, 4.0), 10, 3, .5, .9, .03, .04, M["charbon" if i % 3 else "braise"]), (math.cos(a) * 4.0, math.sin(a) * 4.0, z), tuple(r.uniform(0, 360, 3))))
    m = manche(-56, -40, 4.9, "leather", 70, 1.15, .16)
    o.append(m)
    for z in (-57, -39):
        o.append(bague(z, 5.4, 1.4, "fer2"))
    TR = (((4, 0, 13), (0, 0, 0), 1.0), ((2, 0, 0), (0, 0, -13), 1.0), ((2, 0, 1), (6, -28, 0), .93))
    tr(o, *TR)
    point(place_pts(AXE([(-36., -8, -4)]), *TR)[0], (1, .32, .05), 12, 5)
    vue(53, 31)
    F_ = [pt((x, -1, z), *TR) for x, z in fil_[::6]]
    b_ = pt((0, -5, -20), *TR)

    def av(T):
        n = np.clip(.5 + 1.2 * bruit(X * 1.8, Y * 1.8, 5, 14), 0, 1)
        T.ajoute(sstep(.45, 1.0, n) * .10, (.9, .8, .9))
        for q in F_[::2]:
            halo(T, q, .36, (1.2, .26, .03), .32, 1.5)
        L = []
        for i, q in enumerate(F_):
            L += langues(q + (.02, -.02), 105 - i * 3, 2, .34 + .10 * math.sin(i * 2), .050, .35, 20 + i, .3, .02)
        feu(T, L, seed=5, ond=.06, k=.95, halo_=.45)

    def ap(T):
        D = distance(np.array(F_), .3)
        T.ajoute(np.exp(-D / .05) * .55, (1.5, .46, .06))
        halo(T, b_, .15, (1.4, .36, .04), .50, 1.4)
        feu(T, langues(b_ + (.03, .02), 92, 4, .20, .028, .4, 7, .3, .03), seed=9, ond=.04, k=.9, halo_=.3)
        etincelles(T, 40, F_[3], 1.0, FEU, 5, 80, .8, .0055, .045, 2.2)
    peindre("I82", o, (.40, .32, .46), 94, (1, .94, .88), 4.0, (1, .46, .14), 8, (.66, .76, 1), 8, (.12, .115, .135), k=1.2, expo=1.46, av=av, ap=ap)

# ================================================================== Lancement
ICONES = {k.upper(): f for k, f in list(globals().items()) if len(k) == 3 and k[0] == "i" and k[1:].isdigit() and int(k[1:]) in NUMEROS and callable(f)}

if __name__ == "__main__":
    for quoi in sys.argv[sys.argv.index("--") + 1:]:
        for n in (["I%d" % i for i in LOTS[quoi]] if quoi in LOTS else quoi.split("+")):
            try:
                ICONES[n]()
            except Exception:
                import traceback
                traceback.print_exc()
                log("Error", n)
    log("FINI")
