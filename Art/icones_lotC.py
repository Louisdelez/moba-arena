"""Icones peintes des objets majeurs 127 a 170 : letalite, combattants, mages (256 x 256, pleines, sans bord).

Meme chaine que icones.py et icones_objets.py : sujet sculpte et rendu en 3D (Cycles, fond transparent), puis peint par-dessus en 2D.
Lancer : pool.ps1 -Max 1 'icones_lotC:lot0' ... ou 'icones_lotC:127,131' ou 'icones_lotC:planche'
Reperes : camera en -Y, X vers la droite, Z vers le haut ; a la distance de l'origine, le cadre va de -L a +L.
Les armes sont construites dans le plan de face (X, Z), le manche le long de Z, puis penchees.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import icones as IC
import icones_objets as IO
from icones_objets import *


# ================================================================== Matieres
def base_(**extra):
    """Les metaux et cuirs du lot : plus sombres et plus contrastes que ceux des objets de base."""
    base(**extra)
    acier("acier", (.170, .185, .225), .27, .26, 2.5, bump=.4, ao=8)
    acier("clair", (.340, .360, .410), .22, .34, 1.8, bump=.25)
    acier("noir", (.034, .034, .046), .32, .30, 3.6, edge=2.8, ao=9, bump=.4)
    acier("fer", (.085, .088, .105), .42, .28, 2.7, bump=.5, ao=9)
    mk("or_", (.500, .262, .062), .29, 1.0, lo=.20, hi=2.0, edge=1.7, cool=.1, ao=8, scale=.10, cavity=.94, bump=.22)
    mk("bronze", (.300, .145, .050), .36, 1.0, lo=.24, hi=2.2, edge=1.7, cool=.1, ao=8, scale=.10, cavity=.94, bump=.3)
    mk("argent", (.400, .420, .480), .25, 1.0, lo=.26, hi=1.9, edge=1.7, cool=.1, ao=7, scale=.10, cavity=.92, bump=.2)
    mk("ivoire", (.560, .460, .320), .36, lo=.30, hi=1.55, edge=1.3, streak=(1, 1, .3), scale=.07, bump=.35, bump_scale=.7, cavity=.95, ao=9)
    cuir("cuir_n", (.040, .030, .034), hi=3.0)
    cuir("cuir_b", (.100, .047, .024))
    mk("bois_", (.085, .048, .030), .6, lo=.28, hi=2.4, edge=1.6, streak=(1, 1, .15), bump=.6, scale=.10, cavity=.95)


def lueur_(nom, c, hi=1.8, lo=.7, **kw):
    """Matiere qui eclaire : runes, fils, yeux."""
    mk(nom, c, .3, emis=1, edge=.8, cavity=.15, ao=4, cool=0, lo=lo, hi=hi, **kw)


def ecaille_(nom, c, rough=.36, metal=.35, hi=2.8, **kw):
    mk(nom, c, rough, metal, lo=.24, hi=hi, edge=2.2, **{**dict(scale=.07, ao=8, bump=.4, bump_scale=.8, cavity=.95), **kw})


# ================================================================== Formes
def br(pts, r, y=0.0, plat=.75, n=None):
    """Branche dans le plan de face ; points (x, z) ou (x, y, z)."""
    P = [(q[0], y, q[1]) if len(q) == 2 else tuple(q) for q in pts]
    return limb(P, r, n or max(8, 7 * len(P)), ((0, 1, 0), plat) if plat else None)


def my(p):
    """Forme et son reflet d'avant en arriere (Y)."""
    f, a, b = p
    m = max(abs(a[1]), abs(b[1]))
    return (lambda x, y, z: f(x, np.abs(y), z)), np.array([a[0], -m, a[2]]), np.array([b[0], m, b[2]])


def fonte(parts, mat, pas=.5, faces=14000, k=1.5, moins=(), rug=.4, ech=5, seed=4, apres=None, vol=False):
    """Coule d'une seule piece : volumes fondus, creux, surface un peu rugueuse. parts : forme ou (forme, fondu)."""
    f = lambda L, k_: [(q, k_) if callable(q[0]) else q for q in L]
    parts, moins = f(parts, k), f(moins, .5)
    lo, hi = np.min([p[1] for p, _ in parts], 0) - 2.5, np.max([p[2] for p, _ in parts], 0) + 2.5
    pas = max(pas, float((np.prod(hi - lo) / 3.2e6) ** (1 / 3)))
    v = Vol(lo, hi, pas)
    for p, q in parts:
        v.add(p, q)
    for p, q in moins:
        v.sub(p, q)
    D = v.D
    if rug:
        D = D + bruit_v(v, ech, rug, seed)
    if apres:
        D = apres(v, D)
    D = D.astype(np.float32)
    o = v.mesh(D, M[mat], faces)
    return (o, v, D) if vol else o


def lamx(ch, A, B_, E, mat, n=64, creux=True, dents=(), y=0.0, **kw):
    """Lame dans le plan de face (x, z) : A la largeur a droite du chemin (vers +X quand il monte), B_ a gauche."""
    o, P, N, a, b = lame(ch, A, B_, E, mat, n, creux, dents, **kw)
    place(o, (0, y, 0), (0, 0, -90))
    return o, P, N, a, b


def filx(P, N, a, r, mat, n0=.03, n1=.99, y=0.0):
    i, j_ = int(n0 * len(P)), int(n1 * len(P))
    Q = P[i:j_] + N[i:j_] * np.broadcast_to(a, len(P))[i:j_, None]
    return tu(np.c_[Q[:, 0], np.full(len(Q), float(y)), Q[:, 1]], np.linspace(r, r * .3, len(Q)), 7, mat)


def trx(pts, r, mat, y=0.0, n=24, seg=8):
    """Trait en relief dans le plan de face, devant (y < 0)."""
    P = np.array([(q[0], y, q[1]) if len(q) == 2 else q for q in pts], float)
    return tu(P, r, seg, mat, n)


def cone(p, d, l, r, mat, courbe=(0, 0, 0), seg=8, n=12):
    """Pointe lisse : dent, griffe, corne courte."""
    p, d = np.asarray(p, float), np.asarray(d, float)
    d = d / np.linalg.norm(d)
    t = np.linspace(0, 1, n)[:, None]
    P = p + d * l * t + np.asarray(courbe, float) * l * t ** 2
    return tu(P, r * (1 - np.linspace(0, 1, n) ** 1.5) + .05, seg, mat)


def tresse(z0, z1, r, mat, tours=5, e=.8, plat=1.0):
    """Ruban croise autour d'une poignee."""
    t = np.linspace(0, 1, 40 + tours * 14)
    o = []
    for s in (1, -1):
        a = s * t * tours * PI
        o.append(tu(np.stack([np.cos(a) * r * plat, np.sin(a) * r, z0 + (z1 - z0) * t], 1), e, 7, mat))
    return o


def serti(p, r, pierre, metal, d=(90, 0, 0), griffes=0, facettes=0, k=1.0):
    """Pierre et sa monture, tournee vers la camera."""
    o = [place(lathe([(r * .95, -r * .2), (r * 1.32, 0), (r * 1.28, r * .34), (r * 1.02, r * .42), (r * .86, r * .2)], 40, M[metal], cap=False), p, d)]
    if facettes:
        o.append(place(lathe([(.01, -r * .1), (r * .98, 0), (r * .92, r * .30), (r * .56, r * .62 * k), (.01, r * .70 * k)], facettes, M[pierre], smooth=False), p, d))
    else:
        o.append(place(place(H.blob((0, 0, 0), (r * .97, r * .97, r * .62 * k), pierre, sub=4), (0, 0, 0), d), p))
    for i in range(griffes):
        a = i * 2 * PI / griffes + PI / 4
        c, s = math.cos(a), math.sin(a)
        q = tu([(c * r * 1.25, s * r * 1.25, -r * .1), (c * r * 1.2, s * r * 1.2, r * .5), (c * r * .82, s * r * .82, r * .72)], [r * .20, r * .18, r * .08], 8, metal, 10)
        o.append(place(q, p, d))
    return o


def bete(ouvert=34, mat="ecaille", dent="ivoire", oeil="oeil_", chair="chair", cou=((0, 0, 0), (-12, 0, -2)), rc=(9, 9), cornes=((-2, 6, 12), (-14, 9, 19), (-28, 9, 18)), rcorne=3.2,
         crocs=8.0, crete=0, langue_=True, pas=.62, faces=26000, seed=0, bec=0.0, corne=None, ec=1.0, front=1.0, museau=1.0):
    """Tete de bete de profil, la gueule vers +X, attache du cou a l'origine ; museau long d'environ 38."""
    q = math.radians(ouvert)
    R = lambda p: (p[0] * math.cos(q) + (p[-1] + 3) * math.sin(q), p[1] if len(p) == 3 else 0.0, -p[0] * math.sin(q) + (p[-1] + 3) * math.cos(q) - 3)
    m = museau
    U = [ell((3, 0, 5), (13, 9.5, 10)), (br([(8, 6), (20 * m, 6), (32 * m, 2.5)], [9, 6.8, 4.4], plat=.95), 3), (ell((34 * m, 0, 2.2), (4.4, 4.6, 4.0)), 2.5),
         (my(limb([(26 * m, 4.0, 8.0), (14, 7.4, 12.0), (-4, 9, 15.5)], [1.0, 2.9 * front, 1.3], 14)), 1.6), (my(ell((1, 6.6, -1), (8, 4.4, 7.5))), 3),
         (my(limb([(9, 7.6, 1.5), (20 * m, 6.2, 1.2), (31 * m, 3.8, -.6)], [1.6, 1.5, 1.1], 12)), 1.4)]
    if bec:
        U.append((limb([(33 * m, 0, 3), (39 * m, 0, 0), (39.5 * m, 0, -6 * bec)], [3.6, 2.4, .3], 12), 1.5))
    U.append((br([R((0, -5)), R((14, -8.5)), R((29 * m, -7))], [6.4, 4.6, 2.9], plat=1.0), 3))
    U.append((ell(R((29 * m, 0, -7.6)), (3.8, 3.6, 3.2)), 2))
    U.append((my(limb([R((6, 5.4, -5)), R((16, 5.0, -6)), R((28 * m, 2.6, -5))], [1.7, 1.6, 1.2], 12)), 1.4))
    if cou is not None:
        U.append((limb([tuple(p) for p in cou], rc, 10 * len(cou)), 5))
    C = np.asarray(cou if cou is not None else [(0, 0, 0)], float)

    def ecailles(v, D):
        a, b = (v.X * .75 + v.Z * .65) * .62 / ec, (v.X * .65 - v.Z * .75) * .62 / ec
        p = np.abs(np.sin(a + v.Y * .22)) * np.abs(np.sin(b + v.Y * .22))
        k = sstep(12, 0, v.X) * .85 + .15
        return D - 1.15 * ec * np.sqrt(p) * k + .30 * np.abs(np.sin((v.X - v.Z * .4) * .75)) * sstep(8, 16, v.X) * (v.Z > 2)
    o = [fonte(U, mat, pas, faces, 2, [(my(ell((15.5, 8.8, 7.0), (4.4, 3.4, 2.6), rot(0, 14, 0))), 1.0), (my(ell((35 * m, 3.6, 4.6), (1.9, 1.7, 1.2))), .6)], .45, 5, 4 + seed, ecailles)]
    # chair de la gueule
    o.append(fonte([br([(0, -1), (12, 1.0), (21 * m, 1.2), (31 * m, -1.0)], [6, 6.4, 5.0, 2.8], plat=.95), (br([R((0, -4)), R((13, -5.2)), R((27 * m, -4.8))], [6, 4.6, 2.6], plat=1.0), 1), (ell((2, 0, -4), (6, 6.4, 7)), 2)], chair, .8, 5000, 1, rug=.7, ech=3))
    r = np.random.default_rng(seed + 3)
    for s in (1, -1):
        for i, x in enumerate(np.linspace(12, 33, 7)):      # dents du haut, puis du bas
            y = s * np.interp(x, [12, 22, 33], [6.6, 5.6, 2.9])
            l = crocs * (1.0 if i in (4, 5) else .52) * r.uniform(.85, 1.15)
            o.append(cone((x * m, y, np.interp(x, [12, 33], [-.6, -1.6])), (-.10, 0, -1), l, l * .20, dent, (-.22, 0, 0)))
        for i, x in enumerate(np.linspace(11, 28, 6)):
            y = s * np.interp(x, [11, 28], [5.2, 2.3])
            l = crocs * (.95 if i == 5 else .45) * r.uniform(.85, 1.15)
            a, b = np.array(R((x * m, y, -4.4))), np.array(R((x * m - 1.0, y, 0)))
            o.append(cone(a, b - a, l, l * .20, dent, (-.15, 0, 0)))
        o.append(H.blob((15.0, s * 7.2, 7.2), (3.1, 2.0, 2.3), oeil, sub=3))
        if cornes is not None:
            o.append(horn([(x, s * y, z) for x, y, z in cornes], rcorne, .25, corne or dent, 30, 12))
            o.append(horn([(-4, s * 9.0, 3), (-12, s * 13, 4), (-19, s * 14, 9)], rcorne * .62, .2, corne or dent, 18, 10))
    if langue_:
        L_ = [R((3, 0, -2)), R((14, 0, 0)), R((26 * m, 0, 1.0)), R((37 * m, 0, -4.0))]
        t = tu(L_, [3.4, 3.4, 2.4, .4], 12, chair, 26)
        o.append(t)
    if crete and cou is not None:
        P = spline(C, 40) if len(C) > 2 else np.linspace(C[0], C[1], 40)
        T_ = np.gradient(P, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        for i in np.linspace(1, 38, crete).astype(int):
            n_ = np.array((T_[i][2], 0, -T_[i][0]))
            n_ = n_ if n_[2] + n_[0] * -.6 > 0 else -n_
            rr = np.interp(i / 39, np.linspace(0, 1, len(rc)), rc)
            o.append(cone(P[i] + n_ * rr * .75, n_ + T_[i] * .55, rr * .95, rr * .26, corne or dent, tuple(T_[i] * .3), 6))
    return o


def segment(l, r, mat, bout=False):
    """Lame de doigt d'armure le long de Z, evasee aux deux bouts ; bout : griffe."""
    if bout:
        return lathe([(r * .80, -.6), (r * 1.10, 0), (r * 1.02, l * .25), (r * .86, l * .55), (r * .45, l * .90), (.05, l * 1.25)], 22, M[mat])
    return lathe([(r * .80, -.8), (r * 1.16, -.2), (r * 1.10, l * .16), (r * .94, l * .45), (r * .98, l * .78), (r * 1.22, l * 1.02), (r * 1.10, l * 1.10), (r * .80, l * 1.04)], 22, M[mat], cap=False)


def main_fer(mat="acier", joint="noir", bord="or_", flex=((22, 34, 30),) * 4, ecart=(-13, -4, 5, 15), pouce=((-46, 0), (24, 20)), L=15.0, r=4.3, paume=1, griffe=True, manchette=True):
    """Main gantee, doigts vers +Z. paume = 1 : la paume regarde la camera (-Y) et les doigts se plient vers elle ; -1 : on voit le dos."""
    o, bouts = [], []

    def doigt(p, rz, rx0, F, l0, r0, n=3):
        """Chaine de segments : rz ecarte dans le plan de face, F plie vers la paume."""
        c, a = np.asarray(p, float), rx0
        for i in range(n):
            a += F[i]
            l = l0 * (1.0, .78, .82)[i]
            q = r0 * (1.0, .92, .82)[i]
            s = segment(l, q, mat, griffe and i == n - 1)
            o.append(place(s, tuple(c), (a * paume, rz, 0)))
            o.append(H.blob(tuple(c), q * 1.02, joint, sub=3))
            d = np.array((0, 0, 1.)) @ rot(a * paume, rz, 0).T
            dos = np.array((0, 1.0, 0)) @ rot(a * paume, rz, 0).T * paume
            o.append(place(H.blob((0, 0, 0), (q * .62, q * .5, q * .8), bord, sub=2), tuple(c + dos * q * .92), (a * paume, rz, 0)))
            c = c + d * l * 1.02
        bouts.append(c + d * l * .2)
    for i in range(4):
        x = (-11.4, -3.9, 3.9, 11.2)[i]
        doigt((x, 0, (11.5, 13.5, 13, 10)[i]), ecart[i], 0, flex[i], L * (.92, 1.06, 1.0, .82)[i], r * (1, 1.05, 1, .9)[i])
    doigt((-14.5, -2 * paume, -4), pouce[0][0], pouce[0][1], (*pouce[1], 10), L * .95, r * 1.12)
    o.append(fonte([box((0, 0, 1), (14.5, 5.4, 11.5), 4.5), (box((0, 0, -9), (11.5, 5.2, 6), 4), 4), (limb([(-9, -2 * paume, -8), (-14.5, -2.5 * paume, -4)], [6, 5], 8), 4)], joint, .6, 9000))
    if paume < 0:                                            # dos de la main : trois lames qui se chevauchent
        for i, (z0, z1, w) in enumerate(((-13, -2, 12.8), (-5, 6, 14.6), (3, 15, 15.6))):
            k = fonte([box((0, -2.4 - i * .5, (z0 + z1) / 2), (w, 4.8, (z1 - z0) / 2), 3.6)], mat, .55, 5000, rug=.5)
            o.append(k)
            o.append(tu([(-w * .92, -4.6 - i * .5, z1 - 1.5), (-w * .5, -7.4 - i * .5, z1 - .4), (0, -7.9 - i * .5, z1 + .2), (w * .5, -7.4 - i * .5, z1 - .4), (w * .92, -4.6 - i * .5, z1 - 1.5)], .85, 8, bord, 24))
    else:                                                   # paume : coussinets de cuir
        for x, z, a, b in ((-8, -4, 6.5, 7), (6.5, -5, 7.5, 6), (0, 6.5, 13, 3.6)):
            o.append(H.blob((x, -4.4, z), (a, 2.6, b), "cuir_b", sub=3, rough=.12, seed=int(x)))
    if manchette:
        c = lathe([(11.0, -13), (12.4, -14), (11.6, -18), (12.6, -26), (16.5, -36), (21, -45), (22.4, -46.5), (21.6, -48), (18, -45)], 56, M[mat], squash=.72, cap=False)
        o.append(bosse_(c, .5, 6, 3))
        for z, q in ((-14, 12.6), (-28, 13.6), (-46.5, 22.3)):
            a = np.linspace(0, 2 * PI, 61)
            o.append(tu(np.stack([np.cos(a) * q, np.sin(a) * q * .72, 0 * a + z], 1), 1.15, 8, bord))
        for i in range(-2, 3):
            a = -PI / 2 + i * .52
            o.append(H.blob((math.cos(a) * 19.8, math.sin(a) * 19.8 * .72, -41.5), 1.35, bord, sub=2))
        o.append(tu([(0, 0, -13), (0, 0, -47)], [9, 14], 20, joint, 10))
    return o, np.array(bouts)


def retourne(o, ax=0):
    """Reflet sur un axe (0 : gauche-droite, 2 : haut-bas), en place."""
    s = np.ones(3)
    s[ax] = -1
    for q in o:
        setV(q, getV(q) * s)
        q.data.flip_normals()
    return o


def etoffe(path, W, mat, plis=3.0, amp=2.5, n=56, m=71, dech=0.0, ep=.6, seed=0, ax=(0, 1, 0), trim=None, ourlet=(0, 0, 0)):
    """Voile qui suit une courbe ; W demi-largeurs, plis creuses le long de ax."""
    P = spline(np.asarray(path, float), n)
    t = np.linspace(0, 1, n)
    w = np.interp(t, np.linspace(0, 1, len(W)), W)
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    ax = np.asarray(ax, float)
    u = np.linspace(-1, 1, m)
    G = np.zeros((n, m, 3))
    for i in range(n):
        s = np.cross(T_[i], ax)
        s /= np.linalg.norm(s) + 1e-6
        f = np.sin(u * plis * PI + t[i] * 3.2 + seed) + .45 * np.sin(u * plis * 2.1 * PI - t[i] * 5 + seed * 2)
        e = u + .10 * np.sin(u * plis * 2 * PI + seed)
        G[i] = P[i] + np.outer(e * w[i], s) + np.outer(f * amp * (.35 + .65 * t[i]), ax) + np.outer(np.sin(u * 5 + seed) * 1.6 * t[i] ** 2, T_[i])
    H.DECHIRE = dech
    try:
        return cloth(G, mat, trim, ourlet, thick=ep)
    finally:
        H.DECHIRE = 0


def balaye(P, N, prof, mat, k=1.0, lisse=True):
    """Profil (u le long de la normale, y) pousse le long d'un chemin du plan de face ; k : echelle le long du chemin."""
    P, N, prof = (np.asarray(q, float) for q in (P, N, prof))
    n, m = len(P), len(prof)
    k = np.broadcast_to(k, n)
    V_ = np.zeros((n, m, 3))
    for j_, (u, y) in enumerate(prof):
        q = P + N * (u * k)[:, None]
        V_[:, j_] = np.c_[q[:, 0], y * np.minimum(k * 1.0, 1.2), q[:, 1]]
    F = [(i * m + j_, i * m + (j_ + 1) % m, i * m + m + (j_ + 1) % m, i * m + m + j_) for i in range(n - 1) for j_ in range(m)]
    F += [tuple(range(m))[::-1], tuple(range(n * m - m, n * m))]
    o = mesh("balaye", V_.reshape(-1, 3), F, M[mat], lisse)
    bpy.context.view_layer.objects.active = o
    only(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.data.set_sharp_from_angle(angle=math.radians(32))
    return o


def cercle(R, a0, a1, n=90, c=(0, 0)):
    """Arc du plan de face et ses normales sortantes (degres, 0 = droite, 90 = haut)."""
    a = np.radians(np.linspace(a0, a1, n))
    N = np.stack([np.cos(a), np.sin(a)], 1)
    return np.asarray(c) + N * R, N


def tete_pierre(clos=True, cou=True, cheveux=True, moins=(), rug=.7, mat="marbre", pas=.72, apres=None, faces=60000, severe=0.0):
    """Tete sculptee, face vers -Y : front, nez droit, levres, paupieres closes, meches gravees."""
    U = [ell((0, 6, 10), (25, 28, 29)), (ell((0, 0, -14), (18.5, 20, 24)), 8), (ell((0, -13.5, -32), (7.4, 7, 6.6)), 6),
         (mir(limb([(3.6, -21.5, 9 - severe * 3), (12, -21.2, 12.0), (22, -12, 10)], [2.6, 3.0, 2.0])), 3.0), (limb([(0, -21, 11), (0, -25.6, 1), (0, -29.6, -8)], [2.3, 2.5, 3.3]), 3.2),
         (mir(ell((3.2, -25, -9), (2.3, 3.2, 2.1))), 1.6), (mir(limb([(20, -9, -1), (14, -17.0, -6), (9.5, -18.0, -13)], [3.4, 4.0, 2.4])), 4),
         (limb([(-8.5, -17.5, -19.8), (0, -22.4, -18.2), (8.5, -17.5, -19.8)], [1.2, 2.3, 1.2], 15), 1.6), (limb([(-7, -17.0, -25.4), (0, -21.6, -26.0), (7, -17.0, -25.4)], [1.2, 2.5, 1.2], 15), 1.6)]
    if clos:
        U.append((mir(ell((10.8, -17.6, 3.2), (6.0, 4.6, 3.7))), 1.0))
    if cou:
        U.append((limb([(0, 6, -22), (0, 10, -50)], [13.5, 14.5], 10), 5))
    L_ = [(limb([(-8, -21.6, -22.4), (0, -25.6, -22.0), (8, -21.6, -22.4)], [.5, .8, .5], 15), .6)]
    if clos:
        L_ += [(mir(limb([(5.2, -22.6, 1.6), (10.8, -23.6, .1), (16.6, -19.8, 1.8)], [.5, .75, .5], 14)), .5), (mir(limb([(5.0, -22.6, 6.0), (10.8, -23.0, 7.6), (17.0, -18.6, 6.0)], [.4, .7, .4], 14)), .7)]
    else:
        L_.append((mir(ell((10.8, -21.8, 3.4), (6.0, 5.4, 3.0), rot(0, 8, 0))), .8))
    L_ += list(moins)

    def meches(v, D):
        if cheveux:
            a = np.arctan2(np.abs(v.X), -(v.Y - 4))
            z0 = 21 - 26 * sstep(.75, 1.5, a)
            h = sstep(-2, 3, v.Z - z0 - 3 * np.cos(a * 3))
            w = np.abs(np.sin(a * 7 + v.Z * .16 + 1.3 * np.sin(v.Z * .13 + a * 2)))
            D = D - h * (3.0 + 1.9 * w ** .7) * (v.Z > -40) * (np.maximum(v.Z, -14) > -14 + 0 * a)
        return apres(v, D) if apres else D
    return fonte(U, mat, pas, faces, 2, L_, rug, 7, 5, meches)


def plat(pts, h, mat, trous=(), pente=.6, pas=.5, faces=20000, base_=.5, bosse=.5, y=0.0, lis=4, grain=5, seed=4, fil=None):
    """Forme decoupee du plan de face, en biseau, trouee au besoin ; fil : (largeur, matiere) d'un tranchant affute."""
    P = lissage(pts, lis) if lis else np.asarray(pts, float)
    pas = max(pas, float((np.prod(np.ptp(P, axis=0) + 4) * (2 * h + 6) / 3.2e6) ** (1 / 3)))
    v = Vol((P[:, 0].min() - 2, -h - 3, P[:, 1].min() - 2), (P[:, 0].max() + 2, h + 3, P[:, 1].max() + 2), pas)
    R = poly(v, P)
    for q in trous:
        R = np.maximum(R, -poly(v, lissage(q, lis) if lis else q))
    e = base_ + np.minimum(h, np.maximum(-R, 0) * pente)
    D = np.maximum(R, np.abs(v.Y) - e)
    if bosse:
        D = D + bruit_v(v, grain, bosse, seed)
    D = D.astype(np.float32)
    if fil:
        o = [v.mesh(np.maximum(D, R + fil[0]).astype(np.float32), M[mat], faces), v.mesh(np.maximum(D + .10, -R - fil[0]).astype(np.float32), M[fil[1]], faces // 2)]
        return [place(q, (0, y, 0)) for q in o]
    return place(v.mesh(D, M[mat], faces), (0, y, 0))


def lame3(P, W, A, B_, E, mat, creux=True):
    """Lame libre dans l'espace : chemin P (n, 3), direction de largeur W (n, 3)."""
    P, W = np.asarray(P, float), np.asarray(W, float)
    n = len(P)
    t = np.linspace(0, 1, n)
    a, b, e = (np.interp(t, np.linspace(0, 1, len(q)), q) for q in (A, B_, E))
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    W = W - T_ * (W * T_).sum(1)[:, None]
    W /= np.linalg.norm(W, axis=1)[:, None]
    K_ = np.cross(T_, W)
    c = .45 if creux else 1
    R = [(c, .18), (1, .32), (.62, .72), (0, 1), (-.62, .72), (-1, .32), (-c, .18), (-c, -.18), (-1, -.32), (-.62, -.72), (0, -1), (.62, -.72), (1, -.32), (c, -.18)]
    m = len(R)
    V_ = np.stack([P + K_ * (x * e)[:, None] + W * (y * (a if y > 0 else b))[:, None] for x, y in R], 1)
    F = [(i * m + k, i * m + (k + 1) % m, i * m + m + (k + 1) % m, i * m + m + k) for i in range(n - 1) for k in range(m)]
    F += [tuple(range(m))[::-1], tuple(range(n * m - m, n * m))]
    o = mesh("lame3", V_.reshape(-1, 3), F, M[mat], False)
    only(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    apply_mod(o, "SUBSURF", subdivision_type="SIMPLE", levels=1, render_levels=1)
    return o, P + W * a[:, None], P - W * b[:, None]


def poignee(z0, z1, r, cuir_="cuir_n", metal="or_", pommeau="pointe", pierre=None):
    """Poignee complete le long de Z : gaine, bagues, pommeau en bas."""
    o = [manche(z0, z1, r, cuir_, int(3 * (z1 - z0)), .85, .16), bague(z0, r * 1.32, 1.8, metal), bague(z1, r * 1.32, 1.8, metal)]
    if pommeau == "pointe":
        o.append(lathe([(.01, z0 - r * 3.4), (r * .5, z0 - r * 2.8), (r * 1.6, z0 - r * 1.3), (r * 1.1, z0)], 8, M[metal], smooth=False))
    else:
        o.append(H.blob((0, 0, z0 - r * 1.5), (r * 1.6, r * 1.4, r * 1.6), metal, sub=4))
    if pierre:
        o += serti((0, -r * 1.35, z0 - r * 1.5), r * .85, pierre, metal)
    return o


def _ngone(n, r=1.0, a0=90, c=(0, 0)):
    return [(c[0] + math.cos(math.radians(a0 + i * 360 / n)) * r, c[1] + math.sin(math.radians(a0 + i * 360 / n)) * r) for i in range(n + 1)]


GEO = [[_ngone(20, 1.0), _ngone(3, .92)],
       [_ngone(6, 1.05), _ngone(12, .34)],
       [_ngone(4, 1.15), _ngone(4, .50)],
       [_ngone(3, .62, 90, (0, .72)), _ngone(3, .62, 270, (0, -.72))],
       [[(math.cos(a) * a * .17, math.sin(a) * a * .17) for a in np.linspace(.6, 6.6, 34)]],
       [_ngone(20, .74, 90, (-.42, 0)), _ngone(20, .74, 90, (.42, 0))],
       [_ngone(5, 1.05), _ngone(5, .42, 270)],
       [_ngone(20, 1.0), _ngone(4, 1.0, 45)]]


def signe(k, c, u, s, r, mat, y=0.0):
    """Signe de geometrie invente, pose dans le plan de face en c, son haut tourne vers u."""
    c, u = np.asarray(c, float), np.asarray(u, float) / np.linalg.norm(u)
    w = np.array((u[1], -u[0]))
    o = []
    for L_ in GEO[k % len(GEO)]:
        P = np.array([c + (w * x + u * z) * s for x, z in L_])
        o.append(tu(np.c_[P[:, 0], np.full(len(P), float(y)), P[:, 1]], r, 6, mat))
    return o


def eclats(n, c, R, s, seed, mat, d=None, ouv=.6, plat_=.6, cuts=11):
    """Morceaux projetes autour de c (ou dans la direction d, degres du plan de face)."""
    g = np.random.default_rng(seed)
    o = []
    for i in range(n):
        a = g.uniform(0, 2 * PI) if d is None else math.radians(d) + g.normal() * ouv
        q = R * g.uniform(.45, 1.0)
        z = s * g.uniform(.35, 1.0) ** 1.4
        k = rock(seed * 31 + i, (z * g.uniform(.8, 1.4), z * plat_, z), cuts, 3, .48, .86, .015, .03, M[mat])
        o.append(place(k, (c[0] + math.cos(a) * q, c[1] + g.normal() * R * .22, c[2] + math.sin(a) * q), tuple(g.uniform(0, 360, 3))))
    return o


def oriente(o, d, p=(0, 0, 0), haut=(0, -1, 0)):
    """Tourne des pieces baties le long de Z vers la direction d, puis les pose en p ; haut : ou va leur face avant (-Y)."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    f = np.asarray(haut, float)
    f = f - d * (f @ d)
    f /= np.linalg.norm(f)
    R = np.stack([np.cross(-f, d), -f, d], 1)                # base directe : x, y = -f, z = d
    for q in o:
        setV(q, getV(q) @ R.T + np.asarray(p, float))
    return o


def corps(P, r, mat, seg=20, ec=1.0, crete=None, ncrete=0, ventre=None):
    """Corps de serpent ou de dragon : tube ecaille le long de P, crete d'epines."""
    P = np.asarray(P, float)
    n = len(P)
    R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r)
    o = tube(P, R, seg, M[mat])
    V_, N_ = getV(o), getN(o)
    m = seg + 1
    k = np.arange(len(V_))
    i, a = np.minimum(k // m, n - 1), (k % m) / seg * 2 * PI
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u, w = l[i] / (R.max() * .42 * ec), a * round(seg / 4)
    e = np.abs(np.sin((u + w) / 2)) * np.abs(np.sin((u - w) / 2))
    setV(o, V_ + N_ * ((np.sqrt(e) - .5) * .17 * R[i] * (k < n * m))[:, None])
    L_ = [o]
    if crete:
        T_ = np.gradient(P, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        c = P.mean(0)
        for j_ in np.linspace(2, n - 4, ncrete).astype(int):
            q = P[j_] - c
            q = q - T_[j_] * (q @ T_[j_])
            q /= np.linalg.norm(q) + 1e-6
            L_.append(cone(P[j_] + q * R[j_] * .8, q + T_[j_] * .8, R[j_] * 1.0, R[j_] * .30, crete, tuple(T_[j_] * .3), 6))
    return L_


def bobine(r0, l, n, rf, mat, r1=None):
    """Fil enroule le long de Z, de 0 a l."""
    t = np.linspace(0, 1, n * 18)
    a = t * n * 2 * PI
    R = r0 + ((r1 if r1 is not None else r0) - r0) * t
    return tu(np.stack([np.cos(a) * R, np.sin(a) * R, t * l], 1), rf, 8, mat)


def tore(R, r, mat, p=(0, 0, 0), d=(90, 0, 0), ecr=1.0, seg=60):
    a = np.linspace(0, 2 * PI, seg + 1)
    return place(tu(np.stack([np.cos(a) * R, np.sin(a) * R * ecr, 0 * a], 1), r, 10, mat), p, d)


def mailles(v, D, semis, mat, R=2.15, r_=.56, pas=3.0):
    """Vrais anneaux entrelaces poses sur la surface D ; semis : listes (points, direction)."""
    gr = np.gradient(D, v.h)
    c, n = [], []
    for P, d in semis:
        Q = v.onto(D, P, d, 0, 45)
        k = np.abs(v.at(D, Q)) < .6
        m = np.stack([v.at(q, Q) for q in gr], 1)
        m /= np.linalg.norm(m, axis=1)[:, None] + 1e-6
        k &= (m @ np.asarray(d)) > .25
        c.extend(Q[k])
        n.extend(m[k])
    c, n = np.array(c), np.array(n)
    log("anneaux", len(c))
    A, Bt = 14, 6
    al, be = np.meshgrid(np.arange(A) * 2 * PI / A, np.arange(Bt) * 2 * PI / Bt, indexing="ij")
    tor = np.stack([(R + r_ * np.cos(be)) * np.cos(al), (R + r_ * np.cos(be)) * np.sin(al), r_ * np.sin(be)], -1).reshape(-1, 3)
    e = np.cross(np.array((0, 0, 1.)), n)
    e /= np.linalg.norm(e, axis=1)[:, None] + 1e-6
    f = np.cross(n, e)
    n2 = n + f * np.where(np.round(c[:, 2] / pas).astype(int) % 2, 1, -1)[:, None] * .42
    n2 /= np.linalg.norm(n2, axis=1)[:, None]
    f2 = np.cross(n2, e)
    V_ = c[:, None] + n[:, None] * .5 + e[:, None] * tor[None, :, :1] + f2[:, None] * tor[None, :, 1:2] + n2[:, None] * tor[None, :, 2:]
    q = np.array([(i * Bt + j_, ((i + 1) % A) * Bt + j_, ((i + 1) % A) * Bt + (j_ + 1) % Bt, i * Bt + (j_ + 1) % Bt) for i in range(A) for j_ in range(Bt)])
    return mesh("anneaux", V_.reshape(-1, 3), (q[None] + (np.arange(len(c)) * A * Bt)[:, None, None]).reshape(-1, 4), M[mat])


def pique(o, p, d):
    """Tourne une piece batie le long de Z vers d et la pose en p."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    return oriente([o], d, p, (0, -1, 0) if abs(d[1]) < .95 else (0, 0, 1))[0]


def nuage(T, L, pal, seed=0, lum=(-.55, .70), op=1.0, dur=.12, grain=.42):
    """Nuage bourgeonnant : boules bosselees posees du fond vers l'avant, chacune eclairee ; L : (x, y, rayon)."""
    n1, n2 = bruit(X * 3.4, Y * 3.4, 5, seed), bruit(X * 8.5, Y * 8.5, 4, seed + 1)
    for i, (x, y, r) in enumerate(L):
        u, v = (X - x) / r, (Y - y) / r
        w = n1 * grain * (1 if i % 2 else -1) * 1.5 + n2 * grain * .55
        q = np.hypot(u, v) + w
        h = np.sqrt(np.clip(1 - np.clip(q, 0, 1) ** 2, 0, 1))
        l = np.clip(.18 + .42 * (u * lum[0] + v * lum[1]) + .40 * h - w * .42, 0, 1)
        T.couvre(rampe(l, pal), sstep(1.0, 1.0 - dur, q) * op)


def bourgeons(L, seed=0, n=9, a0=-25, a1=205, lo=.26, hi=.50):
    """Ajoute de petites boules sur le dessus des grosses : le contour devient celui d'un cumulus."""
    g = np.random.default_rng(seed)
    out = list(L)
    for x, y, r in L:
        for _ in range(n):
            a, q = math.radians(g.uniform(a0, a1)), r * g.uniform(lo, hi)
            out.append((x + math.cos(a) * r * .86, y + math.sin(a) * r * .86, q))
    return out


def cumulus(T, L, pal, seed=0, lum=(-.50, .72), op=1.0, k=30.0, doux=.07, relief_=1.0, plus=None, fin_=.014):
    """Nuage d'un seul tenant : les boules fondent en un relief, eclaire et creuse ; L : (x, y, rayon) ; plus : eclairage ajoute."""
    A = np.zeros((S, S), np.float32)
    for x, y, r in L:
        A += np.exp(k * np.maximum(r * (1 - ((X - x) ** 2 + (Y - y) ** 2) / r ** 2), -.45)).astype(np.float32)
    n = bruit(X * 3.0, Y * 3.0, 3, seed) * .11 + bruit(X * 8, Y * 8, 3, seed + 1) * fin_
    H_ = np.log(A + 1e-9) / k + n
    G = flou(H_.astype(np.float32), 4)
    gx, gy = np.gradient(G, axis=1) * S / 2, np.gradient(G, axis=0) * S / 2
    nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
    ao = np.clip((G - flou(G, 16)) / .09, -1, 1)
    l = np.clip(.40 + .46 * relief_ * (-gx * lum[0] - gy * lum[1]) * -nz * -1 + .20 * ao, 0, 1)
    if plus is not None:
        l = np.clip(l * (1 + plus), 0, 1)
    T.couvre(rampe(l, pal), sstep(0, doux, H_) * op)
    return H_


def nuee(T, L, pal, seed=0, lum=(-.45, .85), op=1.0, prof=.16, bord=.02, bas=.35, plus=0.0):
    """Banc de nuages peint : le contour bourgeonne, la lumiere se pose sur les tetes puis tombe vite dans l'ombre ; L : (x, y, rayon) du fond vers l'avant."""
    g = np.random.default_rng(seed)
    lx, ly = np.asarray(lum) / np.hypot(*lum)
    wx = bruit(X * 4.5, Y * 4.5, 4, seed + 1) * .075 + bruit(X * 12, Y * 12, 3, seed + 3) * .022
    wy = bruit(X * 4.5, Y * 4.5, 4, seed + 2) * .075 + bruit(X * 12, Y * 12, 3, seed + 4) * .022
    for j, (cx, cy, r) in enumerate(L):
        P = [(cx, cy, r)]
        for _ in range(16):                                 # tetes sur le dessus, de plus en plus petites
            a = math.radians(g.uniform(-15, 195))
            q = r * g.uniform(.16, .46)
            P.append((cx + math.cos(a) * (r - q * .35), cy + math.sin(a) * (r - q * .35), q))
        D = np.full((S, S), -9., np.float32)                # distance a l'interieur du contour, et lumiere de la boule dominante
        l = np.zeros((S, S), np.float32)
        for x, y, q in P:
            dx, dy = X + wx - x, Y + wy - y
            e = q - np.hypot(dx, dy)
            m = (dx * lx + dy * ly) / q                     # -1 dans l'ombre, 1 face au jour
            f = (.40 + .60 * sstep(-.80, .90, m)) * (.72 + .28 * q / r)
            k = sstep(-.05, .05, e - D)
            l = l * (1 - k) + f * k
            D = np.maximum(D, e)
        v = (Y - cy) / r
        l = l * (.30 + .70 * sstep(-.80, .70, v)) * 1.12 + .30 * np.exp(-np.maximum(D, 0) / (prof * .22)) * sstep(-.2, .8, v) + plus
        l = flou(l.astype(np.float32), 3) + bruit(X * 7, Y * 7, 3, seed + 9 + j) * .07
        T.couvre(rampe(np.clip(l, 0, 1), pal), sstep(0, bord, D) * sstep(-1.0, -1.0 + bas * 2, v) * op)


def trait_brise(P, w):
    """Trait anguleux le long d'une ligne brisee, effile vers la fin : > 0 dedans, position le long."""
    q, u = np.full((S, S), -9., np.float32), np.zeros((S, S), np.float32)
    n = len(P) - 1
    for i in range(n):
        v = P[i + 1] - P[i]
        s = np.clip(((X - P[i][0]) * v[0] + (Y - P[i][1]) * v[1]) / (v @ v + 1e-9), 0, 1)
        a = (i + s) / n
        e = 1 - np.hypot(X - P[i][0] - s * v[0], Y - P[i][1] - s * v[1]) / (w * (1.15 - .95 * a))
        u = np.where(e > q, a, u)
        q = np.maximum(q, e)
    return q, u, None


def eclat_plan(T, p, r, seed, C, op=1.0, bord=None):
    """Petit eclat anguleux peint a plat, une facette claire."""
    g = np.random.default_rng(seed)
    a = np.sort(g.uniform(0, 2 * PI, 4)) + g.uniform(0, 2)
    P = np.asarray(p) + np.stack([np.cos(a), np.sin(a)], 1) * (r * g.uniform(.45, 1.15, 4))[:, None]
    d = np.full((S, S), -9., np.float32)
    s = 1 if sum(P[i][0] * P[(i + 1) % 4][1] - P[(i + 1) % 4][0] * P[i][1] for i in range(4)) > 0 else -1
    for i in range(4):
        b, e = P[i], P[(i + 1) % 4]
        v = (e - b) / (np.linalg.norm(e - b) + 1e-6)
        d = np.maximum(d, s * ((X - b[0]) * v[1] - (Y - b[1]) * v[0]))
    m = sstep(.004, -.004, d)
    f = .5 + .5 * np.sign((X - p[0]) * math.cos(a[0]) + (Y - p[1]) * math.sin(a[0]))
    T.couvre(np.asarray(C) * (.55 + .9 * f)[..., None], m * op)
    if bord is not None:
        T.ajoute(np.exp(-(np.abs(d) / .006) ** 1.5) * op, bord)


# ================================================================== Peinture
def decor(T, c, seed=0, k=1.2, foyer=(0, .05), r=.78, genre="vague", tour=1.1, ombre=None, bas=.55, vif=.32):
    """Fond profond : une couleur sombre et froide, un foyer de la couleur de l'objet, la matiere change avec le genre."""
    c = np.asarray(c, float) / max(c)
    d = np.asarray(ombre if ombre is not None else c, float)
    d = d / d.max()
    m, d = c.mean() + (c - c.mean()) * .92, d.mean() + (d - d.mean()) * .80
    fond(T, tuple(d * .009 + .0025), tuple(d * .060 + .005), tuple(np.maximum(m, 0) * vif * k), foyer, 1.0, r, seed, genre, tour, brosse=7)
    if bas:
        T.C *= (1 - bas * sstep(.1, -1.1, Y))[..., None]


def feu_noir(T, L, c, seed=0, ond=.10, k=1.0, op=1.0, halo_=.6, gros=1.28, ech=2.4, queue=.5):
    """Flammes noires : le coeur avale la lumiere, seul le bord brule."""
    c = np.asarray(c, float) / max(c)
    clair = [(0, tuple(c ** 1.4 * .12)), (.18, tuple(c ** 1.3 * .75)), (.45, tuple(c * 1.35 + .04)), (.8, tuple(c * 1.7 + .22)), (1, tuple(c * 1.8 + .5))]
    feu(T, [(p, [w * gros for w in W]) for p, W in L], clair, seed, ond, k, ech, queue, halo_, op)
    noir = [(0, tuple(c * .30)), (.12, tuple(c * .07)), (.32, tuple(c * .016)), (1, (.0015, .001, .003))]
    return feu(T, L, noir, seed, ond, 1.0, ech, queue, 0, op)


def reflet(T, p, r=.045, c=(2.2, 2.4, 2.8), k=.9):
    """Eclat franc : un point et une croix fine."""
    halo(T, p, r, c, k, 1.1)
    for a in (.5, .5 + PI / 2):
        u = np.array((math.cos(a), math.sin(a))) * r * 2.6
        q, _, _ = trait([np.asarray(p) - u, p, np.asarray(p) + u], [.001, r * .12, .001], 8)
        T.ajoute(np.clip(q, 0, 1) * k * .8, c)


def ligne2(P, Tr):
    """Points du plan de face -> toile, apres les poses."""
    P = np.asarray(P, float)
    if P.shape[1] == 2:
        P = np.c_[P[:, 0], np.zeros(len(P)), P[:, 1]]
    return proj(place_pts(P, *Tr))


def dist_ligne(Q, marge=.6):
    return distance(np.asarray(Q)[::max(1, len(Q) // 24)], marge)


# ================================================================== 127 a 136 : letalite
def i127():
    """Spectre de Youmou : katana spectral dans un fourreau de brume."""
    base_()
    acier("lame_s", (.150, .330, .350), .18, .30, 2.4, edge=2.6, streak=(1, 1, .3))
    lueur_("teal_", (.25, 1.0, .90))
    mk("ruban", (.260, .380, .390), .8, lo=.35, hi=2.0, edge=1.2)
    L, P, N, a, b = lamx([(0, 10), (3.6, 40), (1.6, 72), (-11, 106)], [5.6, 6.0, 5.8, 5.6, .1], [5.6, 5.8, 5.4, 4.4, .1], [2.1, 1.9, 1.5, .1], "lame_s", 80, False)
    o = [L, filx(P, N, a, 1.05, "teal_", .02, .995)]
    t = np.linspace(0, 1, 80)
    H_ = P + N * (a * (.38 + .16 * np.sin(t * 40)))[:, None]
    for y in (-1.7, 1.7):                                   # la ligne de trempe, ondee
        o.append(tu(np.c_[H_[2:74, 0], np.full(72, y) * np.linspace(1, .8, 72), H_[2:74, 1]], .42, 6, "teal_"))
    g = lathe([(2.5, -1.7), (12.5, -1.9), (14.6, 0), (12.5, 1.9), (2.5, 1.7)], 48, M["or_"])
    V_ = getV(g)
    an = np.arctan2(V_[:, 1], V_[:, 0])
    V_[:, :2] *= (1 - .16 * np.abs(np.cos(an * 2)) ** 6)[:, None]
    setV(g, V_)
    o.append(place(g, (0, 0, 8)))
    for z, r in ((5.2, 5.6), (11.2, 6.2), (-34, 5.4)):
        o.append(bague(z, r, 1.7, "or_"))
    o.append(tu([(0, 0, -35), (0, 0, 5)], [4.3, 4.4], 18, "cuir_n", 20))
    o += tresse(-33, 4, 4.6, "ruban", 5, 1.25)
    o.append(lathe([(.01, -42), (3.6, -41), (5.4, -38), (5.2, -34)], 22, M["or_"]))
    TR = (((0, 0, -32), (0, 0, 12), 1), ((0, 0, 0), (-12, 0, 0), 1), ((1, 0, 0), (0, 43, 0), .90))
    tr(o, *TR)
    vue(54, 30)
    lumiere((.94, 1, 1), 3.4, (.15, .95, .85), 9, (.55, .90, 1), 8, (.06, .10, .115))
    im = photo(o, 64)
    T = Toile()
    decor(T, (.12, .58, .62), 127, .85, (.15, .1), .75, "vague", ombre=(.16, .30, .55))
    q = ligne2(P, TR)
    d = (q[60] - q[10]) / np.linalg.norm(q[60] - q[10])
    n_ = np.array((-d[1], d[0]))
    u = np.clip(((X - q[0][0]) * d[0] + (Y - q[0][1]) * d[1]) / np.linalg.norm(q[-1] - q[0]), 0, 1.4)
    D = dist_ligne(np.r_[q, [q[-1] + d * .5]])
    halo(T, q[60], .62, (.04, .50, .48), .75, 1.5)
    fumee(T, np.exp(-(D / (.16 + .20 * u)) ** 2) * sstep(.25, .60, u) * 1.1, (.003, .030, .042), (.12, .60, .60), 9, 2.4, (-.5, .8), .95)
    for k, (dx, dy, op) in enumerate(((-.17, .15, .16), (-.09, .08, .30))):          # les lames d'avant, encore visibles
        e = transforme(im, 1.0, dx, dy)
        T.couvre(np.asarray((.04, .42, .42)) * (.4 + 1.2 * e.C.mean(2)[..., None]), e.a * op * sstep(.0, .3, u))
    sujet(T, im, (.4, 1.9, 1.7), (.8, 2.0, 2.1), 1.65, .90, 1.2)
    # le fourreau : une gaine de brume tiree sur la moitie de la lame, bords clairs, dechiree a l'entree
    f, t_, c_ = trait([q[34] - d * .02, q[48], q[62], q[74], q[79] + d * .16], [.105, .112, .110, .098, .070], 30, bruit(X * 4, Y * 4, 3, 5) * .03, bruit(X * 4, Y * 4, 3, 6) * .03)
    m = sstep(0, .16, f) * sstep(.02, .30, t_ + .26 * bruit(X * 5, Y * 5, 3, 9)) * (1 - .8 * sstep(.90, 1.0, t_))
    st = np.clip(.5 + bruit((X * d[0] + Y * d[1]) * 1.6, (X * n_[0] + Y * n_[1]) * 11, 4, 12) * 1.3, 0, 1)
    T.couvre(np.array((.02, .20, .22)) + np.array((.30, 1.05, 1.0)) * (np.abs(c_) ** 3 * .9 + st ** 2 * .55)[..., None], m * (.34 + .42 * np.abs(c_) ** 2 + .22 * st))
    for s_, w in ((.20, .010), (.52, .010), (.80, .010)):   # trois anneaux tiennent la brume
        T.ajoute(np.exp(-((t_ - s_ - .02 * (1 - c_ ** 2)) / w) ** 2) * (f > 0) * 1.0, (.6, 1.9, 1.75))
    fumee(T, np.exp(-(D / .16) ** 2) * sstep(.78, 1.05, u) * .95, (.01, .10, .11), (.30, 1.05, 1.0), 14, 3.0, (-.5, .8), .75)
    reflet(T, q[22], .035, (1.6, 2.6, 2.5), .8)
    etincelles(T, 30, q[55], .8, (.35, 1, .9), 7, 60, .9, .005, .03, 1.8)
    fini(T, "I127")


def i128():
    """Orgueil : une couronne de lames autour d'une statue brisee."""
    base_()
    mk("marbre", (.420, .400, .410), .42, lo=.34, hi=1.8, edge=1.6, scale=.045, bump=.4, bump_scale=.5, cavity=.98, ao=12)
    gemme("rubis", (.14, .000, .010), (.95, .02, .05), (1, .46, .40), 2.0, .06, .05, .5)
    lueur_("or_vif", (1.0, .55, .14), 1.8)

    def casse(v, D):
        c = (v.X * .78 - v.Z * .30 - v.Y * .10) - 9.5 + bruit_v(v, 10, 9.0, 13, 4)
        d = (-v.X * .35 - v.Z * .92) - 37 + bruit_v(v, 8, 6.0, 21, 4)
        for A, B_ in (((-14, 24), (-4, 9)), ((-4, 9), (-13, -2)), ((-13, -2), (-9, -20)), ((-4, 9), (6, 3))):      # la statue est fendue
            x_, z_ = v.X + 1.6 * bruit_v(v, 4, 1.0, 7), v.Z
            vx, vz = B_[0] - A[0], B_[1] - A[1]
            s = np.clip(((x_ - A[0]) * vx + (z_ - A[1]) * vz) / (vx * vx + vz * vz), 0, 1)
            D = D + 1.5 * np.exp(-(np.hypot(x_ - A[0] - s * vx, z_ - A[1] - s * vz) / .62) ** 2) * (v.Y < 0)
        return np.maximum(np.maximum(D, c - 4 * np.abs(np.sin(v.Z * .1))), d)
    o = [tete_pierre(True, True, True, apres=casse)]
    f = fonte([ell((0, 5, 10), (24, 27, 28))], "marbre", 1.0, 2000)
    bpy.data.objects.remove(f)
    for i in range(12):                                     # la couronne : douze epees dressees
        a = i * 30 + 8
        l = 47 if i % 2 else 36
        k = [lamx([(0, 0), (0, l * .5), (0, l)], [4.4, 5.0, 3.6, .1], [4.4, 5.0, 3.6, .1], [2.0, 1.7, 1.2, .1], "clair", 30, True)[0]]
        k.append(fonte([br([(-7.4, 2.4), (0, 0), (7.4, 2.4)], [.7, 2.1, .7], plat=.9)], "or_", .45, 1500, rug=0))
        k.append(cone((0, 0, -1), (0, 0, -1), 8, 2.0, "or_"))
        o += pose(pose(k, (0, 0, 0), (13, 0, 0)), (0, 0, 0), (0, 0, a))
        q = math.radians(a)
        pose(k, (math.sin(q) * 28.5, 5 - math.cos(q) * 31.0, 25), (0, 0, 0))
    ov = np.linspace(0, 2 * PI, 91)
    for z, r, e in ((16.5, 1.0, 1.7), (24.5, 1.0, 1.7)):
        o.append(tu(np.stack([np.sin(ov) * 27.6 * r, 5 - np.cos(ov) * 30.0 * r, 0 * ov + z], 1), e, 9, "or_"))
    bd = lathe([(26.6, 0), (27.6, 1), (27.6, 7), (26.6, 8)], 90, M["bronze"], cap=False)
    setV(bd, getV(bd) * (1, 1.09, 1) + (0, 5, 16.5))
    o.append(bd)
    for i in range(12):
        q = math.radians(i * 30 + 23)
        o.append(H.blob((math.sin(q) * 28.2, 5 - math.cos(q) * 30.6, 20.5), (2.5, 2.5, 2.9), "rubis", sub=3))
    g = np.random.default_rng(4)
    for i in range(11):                                     # morceaux de la statue qui se detachent
        s = g.uniform(2.5, 8)
        o.append(place(rock(60 + i, (s, s * .8, s * .9), 11, 3, .5, .85, .02, .05, M["marbre"]), (22 + g.uniform(0, 26), -14 + g.normal() * 6, -8 - g.uniform(0, 34)), tuple(g.uniform(0, 360, 3))))
    TR = (((0, -4, -14), (0, 0, 0), 1), ((0, 0, 0), (-7, 0, 27), 1), ((-2, 0, -7), (0, 7, 0), .80))
    tr(o, *TR)
    vue(54, 32, 6)
    lumiere((1, .95, .86), 3.6, (1, .58, .20), 8, (.55, .62, 1), 8, (.095, .09, .135))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.92, .46, .16), 128, 1.0, (0, .35), .72, "rayons", ombre=(.42, .26, .60))
    rayons(T, (0, .22), (1.5, .72, .20), .75, 5, 6, 1.1)
    sujet(T, im, (2.4, 1.3, .45), (1.0, 1.1, 2.2), 1.40, .85, 1.3)
    for i in (1, 3, 11):
        a = math.radians(i * 30 + 8)
        p = np.array([(0., 0, 47)]) @ rot(13, 0, 0).T @ rot(0, 0, i * 30 + 8).T + (math.sin(a) * 28.5, 5 - math.cos(a) * 31.0, 25)
        reflet(T, pt(p[0], *TR), .03, (2.6, 2.3, 1.8), .8)
    etincelles(T, 26, (.35, -.3), .7, (1, .62, .22), 5, -40, .8, .005, .03, 1.8)
    fini(T, "I128")


def i129():
    """Bord de la nuit : epee noire lisere de lune, voile sombre."""
    base_()
    acier("noir", (.016, .017, .028), .36, .30, 4.0, edge=2.4, ao=9, bump=.4)
    mk("voile", (.022, .026, .100), .8, lo=.24, hi=2.8, edge=1.0, bump=.3, bump_scale=1.0, streak=(1, 1, .25), cavity=.95, ao=12)
    lueur_("lune_", (.66, .82, 1.0), 1.5)
    gemme("perle", (.03, .10, .40), (.30, .60, 1.0), (.92, .98, 1), 2.6)
    L, P, N, a, b = lamx([(0, 8), (0, 44), (0, 78), (0, 106)], [9.6, 8.2, 9.8, 8.6, .1], [9.6, 8.2, 9.8, 8.6, .1], [3.0, 2.8, 2.2, .1], "noir", 80, True)
    o = [L]
    for s, w in ((1, a), (-1, b)):
        o.append(filx(P, N * s, w, 1.25, "lune_", .05, .995))
    for i, z in enumerate((26, 41, 56, 71)):                # phases de lune incrustees
        k = C5.croissant((0, 0, 0), 3.1, (1.0, 1.4, 1.4, 1.0)[i], "lune_", 1.0, 26)
        o.append(place(k, (0, -2.6, z), (0, (70, 110, -110, -70)[i], 0)))
    o.append(C5.croissant((0, -.6, 22), 19, 4.6, "argent", 1.9, 70))      # garde en croissant
    o.append(fonte([ell((0, 0, 4), (6.4, 5.0, 5.2)), (br([(0, 6), (0, 16)], [4.6, .5]), 2)], "argent", .45, 5000))
    o += serti((0, -4.4, 4.2), 3.5, "perle", "argent")
    o += poignee(-34, 0, 3.9, "cuir_n", "argent")[:3]
    o.append(C5.croissant((0, 0, -42), 6.4, 2.2, "argent", 1.7, 34))
    o.append(H.blob((0, 0, -41), 2.8, "perle", sub=3))
    v = etoffe([(2, 6, 4), (17, 11, 8), (30, 13, 26), (24, 14, 50), (33, 15, 74), (28, 16, 98)], [2.0, 8, 15, 17, 13, 5], "voile", 2.4, 3.6, 70, 81, 0, .5, 3)
    w = etoffe([(-3, 6, 0), (-14, 9, -10), (-22, 9, -26), (-14, 8, -46)], [2.0, 6, 8, 3], "voile", 2.0, 2.4, 44, 51, 0, .5, 5)
    TR = (((0, 0, -31), (0, 0, 0), 1), ((0, 0, 0), (-6, 0, 10), 1), ((1, 0, -1), (0, -38, 0), .86))
    tr(o + [v, w], *TR)
    vue(55, 30)
    lumiere((.94, .97, 1), 2.7, (.40, .56, 1), 8, (.72, .84, 1), 7, (.050, .062, .130))
    im, iv = photo(o, 72), photo([v, w], 56)
    T = Toile()
    decor(T, (.26, .36, .95), 129, .85, (.2, .25), .7, "vague", ombre=(.24, .24, .72))
    r = np.random.default_rng(6)
    for i in range(46):
        halo(T, r.uniform(-1, 1, 2), r.uniform(.004, .010), (1.2, 1.6, 2.6), r.uniform(.3, 1.2), 1.5)
    c = np.array((.38, .42))                                # le croissant de lune derriere le voile
    q, q2 = np.hypot(X - c[0], Y - c[1]), np.hypot(X - c[0] + .20, Y - c[1] - .10)
    m = sstep(.475, .460, q) * sstep(.455, .475, q2)
    halo(T, c, .70, (.20, .36, 1.0), .55, 1.6)
    T.ajoute(np.exp(-np.maximum(q - .47, 0) / .09) * sstep(.40, .55, q2) * .22, (.5, .75, 1.6))
    T.couvre(np.array((.50, .66, 1.05)) * (.65 + .8 * np.clip(.5 + bruit(X * 6, Y * 6, 4, 3), 0, 1))[..., None], m * .92)
    sujet(T, iv, (.4, .6, 1.8), (.7, 1.0, 2.2), 1.15, .75, 1.4, .8, .8)
    sujet(T, im, (.6, .9, 2.0), (.8, 1.1, 2.0), 1.35, 1.0, 1.0, .7, .7)
    reflet(T, pt((0, 0, 103), *TR), .042, (2.0, 2.4, 3.0), .95)
    reflet(T, pt((-19, -2, 24), *TR), .028, (2.0, 2.4, 3.0), .7)
    fini(T, "I129")


def i130():
    """Occasion : stylet courbe et masque de velours."""
    base_()
    mk("velours", (.170, .012, .058), .55, lo=.20, hi=2.7, edge=.9, bump=.4, bump_scale=1.6, scale=.06, cavity=.95, ao=11)
    mk("ruban", (.230, .020, .075), .5, lo=.28, hi=2.4, edge=.8, streak=(1, 1, .25), cavity=.95)
    gemme("grenat", (.12, .000, .025), (.90, .02, .18), (1, .50, .60), 2.0, .06, .05, .5)
    demi = [(0, 9), (7, 15), (19, 20), (33, 25), (47, 35), (45, 20), (42, 5), (36, -8), (24, -15), (12, -12), (5, -3), (0, -4)]
    pts = np.array(demi + [(-x, z) for x, z in demi[-2:0:-1]], float)
    C_ = lissage(pts, 5)
    v = Vol((-52, -16, -20), (52, 26, 40), .55)
    R = poly(v, C_)
    s = v.X ** 2 / 100 - 5.0 * np.exp(-(v.X / 5.5) ** 2 - ((v.Z - 1) / 13) ** 2) + .010 * (v.Z - 6) ** 2
    ax = np.abs(v.X)
    oe = (np.sqrt(((ax - 19.5) / 9.6) ** 2 + ((v.Z - 5.5 - (ax - 19.5) * .30 + .010 * (ax - 19.5) ** 2) / 4.7) ** 2) - 1) * 4.7
    arc_ = np.exp(-((v.Z - 14 - (ax - 18) * .42) / 3.0) ** 2) * sstep(4, 12, ax) * sstep(44, 32, ax)
    D = (B(v, s - v.Y) - 2.4 * arc_ + bruit_v(v, 6, .4, 3)).astype(np.float32)
    G = np.maximum(R, -oe)
    o = [plaque(v, D, -1.4, 1.2, G, "velours", 26000, .8)]
    o.append(v.mesh(bead(D - .6, B(v, R + .6), 1.35).astype(np.float32), M["or_"], 12000))
    o.append(v.mesh(bead(D - .8, B(v, oe - 1.0), 1.05).astype(np.float32), M["or_"], 8000))
    for sg in (1, -1):                                      # broderies d'or
        for L_, r in (([(6, 13), (15, 17.5), (28, 20), (40, 27)], [.3, .9, .9, .2]), ([(30, -1), (37, 2), (41, 10), (39, 17)], [.2, .9, .8, .2]), ([(9, -7), (17, -10.5), (26, -10), (33, -4)], [.2, .8, .8, .2]), ([(33, 12), (37, 10), (36, 15), (32, 17)], [.7, .6, .5, .2])):
            P = v.onto(D, [(sg * x, 0, z) for x, z in spline([(x, z, 0) for x, z in L_], 26)[:, :2]], (0, -1, 0), 1.3)
            o.append(tu(P, r, 7, "or_"))
    p = v.onto(D, [(0, 0, 11)], (0, -1, 0), 1.6)[0]
    o += serti(tuple(p), 4.0, "grenat", "or_", griffes=4)
    for i, (dx, l) in enumerate(((-2.5, 12), (0, 17), (2.5, 12))):
        o.append(cone(p + (dx, .5, 4), (dx * .13, 0, 1), l, 1.3, "or_"))
    o.append(etoffe([(44, 12, 24), (54, 8, 14), (47, 4, -4), (57, 0, -24), (46, -2, -44)], [1.6, 3.6, 4.0, 4.4, 4.6], "ruban", 1.0, 1.4, 50, 21, 0, .5, 2))
    o.append(etoffe([(-44, 12, 24), (-55, 8, 16), (-50, 5, 0), (-58, 2, -16)], [1.6, 3.4, 4.0, 4.2], "ruban", 1.0, 1.4, 40, 21, 0, .5, 4))
    tr(o, ((0, 2, 6), (0, 0, 0), 1), ((0, 0, 0), (5, 0, -14), 1), ((-3, 0, 1), (0, 14, 0), .92))
    L, P, N, a, b = lamx([(0, 8), (4.5, 34), (2.5, 62), (-9, 92)], [3.6, 4.0, 3.2, 1.9, .1], [3.6, 3.8, 3.0, 1.6, .1], [2.7, 2.3, 1.5, .1], "clair", 70, False)
    d = [L]
    d.append(fonte([ell((0, 0, 5), (4.6, 4.4, 4.6)), (br([(2, 5), (9, 7), (14, 3), (12, -3)], [2.8, 2.2, 1.7, .4], plat=.9), 1), (br([(-2, 5), (-9, 4), (-14, 8), (-11, 14)], [2.8, 2.2, 1.7, .4], plat=.9), 1)], "or_", .4, 7000, rug=.15))
    d += serti((0, -4.0, 5), 2.7, "grenat", "or_")
    d += [manche(-22, 1, 3.0, "cuir_n", 90, 1.0, .16), bague(-22, 3.9, 1.4, "or_"), lathe([(.01, -33), (1.4, -31), (3.6, -27), (2.6, -23)], 8, M["or_"], smooth=False)]
    TD = (((0, 0, -30), (0, 0, 0), 1), ((0, -24, 0), (-6, 0, 0), 1), ((3, 0, -4), (0, 47, 0), 1.02))
    tr(d, *TD)
    vue(55, 30)
    lumiere((1, .94, .90), 3.6, (1, .16, .38), 8, (1, .62, .55), 8, (.115, .085, .115))
    im, ig = photo(o, 64), photo(d, 64)
    T = Toile()
    decor(T, (.90, .10, .34), 130, 1.05, (0, .1), .8, "spirale", .8, ombre=(.46, .20, .46))
    sujet(T, im, (2.0, .40, .75), (2.1, .95, .9), 1.55, .80, 1.2)
    c = proj([getV(o[0]).mean(0)])[0]
    sujet(T, ig, (1.8, 1.1, 1.2), (1.8, 1.6, 1.9), 1.55, 1.0, 1.1)
    reflet(T, pt((-8, 0, 89), *TD), .042, (2.8, 2.4, 2.5), .95)
    fini(T, "I130")


def i131():
    """Lame profanee : hache-hydre noire, trois gueules ouvertes dans le tranchant."""
    base_()
    ecaille_("ecaille", (.046, .042, .058), .27, .75, 3.6, bump=.5)
    lueur_("oeil_", (1.0, .50, .05), 2.2)
    lave("gorge", (.10, .012, .004), (1, .22, .02), .12, .12, 9, .7, 0, 2.0, .8, .6)
    v = Vol((-62, -9, -40), (22, 9, 72), .55)
    x, z = v.X[:, 0, :] * np.ones_like(v.Z[:, 0, :]), v.Z[:, 0, :] * np.ones_like(v.X[:, 0, :])
    c = np.array((-2., 16.))
    q, an = np.hypot(x - c[0], z - c[1]), np.degrees(np.arctan2(z - c[1], -(x - c[0])))       # 0 : plein gauche
    n1 = bruit(x / 5, z / 5, 3, 5)
    d = np.maximum(q - (55 - .0010 * an ** 2 + n1 * 1.5), np.abs(an) * .55 - 47.5 - (q - 55) * .35)
    for s in (1, -1):                                       # cornes du croissant, creusees dessus et dessous
        d = np.maximum(d, 26 - np.hypot(x - 6, z - c[1] - s * 45))
    A0 = (-50, 0, 50)
    gu = np.full_like(d, 99)                                # gueules : coins ouverts dans le tranchant
    for a0 in A0:
        da = np.radians(an - a0)
        t = np.clip((q - 22) / 33, 0, 1.3)
        w = 1.0 + 8.4 * t ** .75 - 3.0 * sstep(.75, 1.05, t)  # le bec se referme un peu au bout
        k = np.abs(np.sin(da)) * q - w
        gu = np.minimum(gu, np.where(np.cos(da) > 0, np.maximum(k, 21 - q), 99))
    R = np.maximum(d, -gu)
    e = np.minimum(5.6, .5 + np.maximum(-R, 0) * .62)
    p_ = np.abs(np.sin((x * .8 + z * .6) * .55)) * np.abs(np.sin((x * .6 - z * .8) * .55))
    e = e - 1.2 * np.sqrt(p_) * sstep(48, 30, q) * sstep(1, 4, -R)
    D = np.maximum(R[:, None, :], np.abs(v.Y) - e[:, None, :]) + bruit_v(v, 5, .45, 7)
    o = [v.mesh(D.astype(np.float32), M["ecaille"], 60000)]
    G = np.maximum(np.maximum(np.maximum(q - 41, 14 - q), gu - 1.5)[:, None, :], np.abs(v.Y) - 1.2)
    o.append(v.mesh(G.astype(np.float32), M["gorge"], 9000))
    g = np.random.default_rng(5)
    for a0 in A0:
        ra = math.radians(a0)
        for s in (1, -1):
            for i, t in enumerate(np.linspace(.24, .98, 6)):  # crocs
                w = 1.0 + 8.4 * t ** .75 - 3.0 * sstep(.75, 1.05, t)
                r = 22 + 33 * t
                b = ra + s * math.asin(w / r)
                p = np.array((c[0] - math.cos(b) * r, 0, c[1] + math.sin(b) * r))
                nn = np.array((-math.sin(ra), 0, -math.cos(ra))) * s
                l = (3.0 + 7.5 * t) * g.uniform(.8, 1.1)
                o.append(cone(p - nn * 1.4, nn + np.array((math.cos(ra), 0, -math.sin(ra))) * .25, l, l * .24 + .4, "ivoire"))
        b = math.radians(a0 + 19)
        e_ = np.array((c[0] - math.cos(b) * 31, -4.8, c[1] + math.sin(b) * 31))
        o.append(H.blob(tuple(e_), (3.5, 1.9, 2.4), "oeil_", (0, a0 + 14, 0), 3))
        br_ = [e_ + np.array((-math.cos(b + f) * u, -1.2, math.sin(b + f) * u)) for f, u in ((1.9, 5.6), (1.45, 4.8), (.5, 6.2))]
        o.append(tu(br_, [1.6, 2.4, .6], 8, "ecaille", 14))
    o.append(fonte([box((3, 0, 16), (7.5, 6.6, 17), 2.5), (br([(4, 30), (6, 44), (2, 57)], [6.4, 3.8, .3]), 3), (br([(7, 24), (18, 28), (27, 38)], [6.4, 4, .3]), 3), (br([(7, 14), (20, 14), (31, 18)], [6.4, 4.2, .3]), 3), (br([(7, 4), (17, 0), (25, -8)], [6, 3.6, .3]), 3)], "ecaille", .6, 14000, rug=.8, ech=4))
    o.append(H.limb([(4, 0, 6), (3, 0, -30), (5, 0, -84)], [5.0, 4.4, 4.6], "bois_", 16, 60, .5))
    o.append(place(manche(-76, -28, 5.0, "cuir_n", 130, .75, .15), (4.0, 0, 0)))
    for z_ in (-8, -26, -78):
        o.append(place(bague(z_, 6.2, 2.1, "fer"), (3.8, 0, 0)))
    o.append(place(lathe([(.01, -98), (3, -92), (6.8, -84), (4.8, -79)], 8, M["fer"], smooth=False), (5, 0, 0)))
    TR = (((13, 0, 12), (0, 0, 0), 1), ((0, 0, 0), (4, 0, -14), 1), ((-4, 0, -12), (0, 32, 0), .87))
    tr(o, *TR)
    vue(55, 30)
    lumiere((1, .94, .88), 3.5, (1, .36, .08), 6, (.62, .60, 1), 9, (.10, .09, .145))
    im = photo(o, 64)
    T = Toile()
    m_ = pt((-22, 0, 16), *TR)
    decor(T, (.95, .36, .10), 131, .95, tuple(m_), .75, "vague", ombre=(.40, .28, .55))
    halo(T, m_, .62, (.95, .22, .02), .70, 1.8)
    sujet(T, im, (1.9, .70, .20), (1.0, 1.1, 2.2), 1.50, .95, 1.3)
    for a0 in A0:
        b = math.radians(a0)
        halo(T, pt((c[0] - math.cos(b) * 33, 0, c[1] + math.sin(b) * 33), *TR), .11, (1.5, .34, .03), .45, 1.5)
        b = math.radians(a0 + 19)
        halo(T, pt((c[0] - math.cos(b) * 31, -5, c[1] + math.sin(b) * 31), *TR), .036, (2.8, 1.5, .4), .9, 1.3)
    etincelles(T, 40, m_, .9, FEU, 3, 130, 1.0, .005, .04, 2.0)
    fini(T, "I131")


def i132():
    """Croc du serpent : une lame en croc de vipere, le venin perle."""
    base_()
    ecaille_("serpent", (.040, .110, .040), .30, .25, 3.2)
    mk("chair", (.230, .040, .060), .4, lo=.30, hi=1.8, edge=.8)
    lueur_("oeil_", (1.0, .80, .08), 1.8)
    lueur_("venin_", (.32, 1.0, .10), 1.7)
    gemme("goutte", (.02, .16, .004), (.30, .95, .06), (.88, 1, .55), 2.2)
    mk("croc", (.560, .540, .380), .24, .15, lo=.30, hi=1.6, edge=1.6, streak=(1, 1, .3), scale=.07, bump=.25, cavity=.92, ao=8)
    o = bete(64, "serpent", "ivoire", cou=((0, 0, 0), (-14, 0, -3), (-30, 0, 2), (-48, 0, 1), (-64, 0, -5)), rc=(10, 9.5, 6.6, 5.4, 5.0), cornes=None, crocs=12, langue_=False, faces=34000, seed=2, front=1.25, ec=1.0)
    L, P, N, a, b = lamx([(-2, -6), (22, -14), (48, -17), (76, -8), (98, 16)], [6, 8.5, 9.6, 8.0, 4.6, .1], [6, 9.5, 11.0, 9.4, 5.2, .1], [5.6, 5.0, 3.8, 2.2, .1], "croc", 80, False)
    o += [L, filx(P, -N, b, 1.05, "venin_", .28, .995)]
    for y in (-1, 1):                                       # sillon a venin
        o.append(tu(np.c_[P[16:70, 0], np.linspace(4.6, 1.6, 54) * y, P[16:70, 1]], np.interp(np.linspace(0, 1, 54), [0, .15, .8, 1], [.3, 1.0, .7, .1]), 7, "venin_"))
    g = np.random.default_rng(3)
    for u, l in ((.45, 8), (.60, 13), (.74, 7), (.86, 10)):
        k = int(u * 79)
        q = P[k] - N[k] * b[k]
        o.append(tu([(q[0], 0, q[1] + 1), (q[0], 0, q[1] - l * .5), (q[0], 0, q[1] - l), (q[0], 0, q[1] - l - 2.2)], [.8, .7, 2.1, .1], 10, "goutte", 16))
    m = manche(28, 60, 5.6, "cuir_n", 110, .8, .16)
    o.append(place(m, (0, 0, 1.4), (0, -90, 0)))
    for x, r in ((-27, 7.4), (-60, 6.4)):
        o.append(place(place(bague(0, r, 2.0, "or_"), (0, 0, 0), (0, 90, 0)), (x, 0, 1.6 if x > -40 else -3)))
    a_ = np.linspace(0, 1, 60)                               # la queue s'enroule
    r_ = 9.5 * (1 - .72 * a_)
    o.append(tu(np.stack([-70 + np.sin(a_ * 8.2) * r_, 0 * a_ - a_ * 3, -14 + np.cos(a_ * 8.2) * r_], 1), 4.6 * (1 - a_) ** .7 + .2, 12, "serpent"))
    retourne(o)
    TR = (((14, 0, 2), (0, 0, 14), 1), ((0, 0, 0), (0, 0, 0), 1), ((0, 0, 2), (0, 36, 0), .72))
    tr(o, *TR)
    vue(55, 30)
    lumiere((1, .98, .88), 3.7, (.40, 1, .16), 8, (.85, 1, .55), 8, (.095, .12, .085))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.36, .85, .14), 132, 1.0, (-.15, .15), .8, "vague", ombre=(.18, .52, .42))
    fumee(T, sstep(-.10, -.85, Y + .2 * bruit(X * 2, Y * 2, 3, 4)) * .85, (.004, .016, .006), (.10, .34, .05), 4, 2.0, (-.2, 1), .85)
    sujet(T, im, (.9, 2.1, .5), (1.4, 2.0, .9), 1.55, .85, 1.2)
    e = proj(place_pts(np.array([(-15., -7.5, 7.2)]), *TR))[0]
    halo(T, e, .055, (2.4, 1.7, .2), .9, 1.3)
    reflet(T, pt((-96, 0, 15), *TR), .042, (2.0, 2.8, 1.4), .95)
    r = np.random.default_rng(5)
    for i in range(14):                                     # bulles de venin
        q = np.array((r.uniform(-.8, .3), r.uniform(-.9, -.3)))
        halo(T, q, r.uniform(.008, .018), (.9, 2.4, .35), .9, 2.4)
    fini(T, "I132")


def i133():
    """Rancune de Seril : hache prise dans la glace, serree dans ses chaines."""
    base_()
    gemme("glace", (.006, .070, .20), (.08, .42, .85), (.72, .95, 1), 1.0, .040, .06, .55)
    lueur_("bleu_", (.45, .82, 1.0), 1.6)
    o = []
    lam_ = [(4, 34), (-10, 34), (-24, 44), (-36, 60), (-52, 46), (-61, 26), (-62, 4), (-56, -16), (-42, -36), (-32, -18), (-20, -4), (-8, 3), (4, 4)]
    o.append(plat(lam_, 6.4, "glace", (), .50, .6, 26000, .5, .9, grain=8))
    coeur = [(5, 30), (-10, 29), (-24, 37), (-37, 45), (-46, 26), (-47, 4), (-39, -18), (-26, 0), (-10, 8), (5, 8)]
    o.append(plat(coeur, 4.6, "acier", [[(-20, 26), (-34, 30), (-37, 14), (-34, 2), (-20, 12)]], .9, .55, 14000, 3.4, .5, -.8))
    for p, d, l, r in (((-46, 0, 52), (-.5, 0, .85), 15, 4.4), ((6, 0, 34), (.35, 0, .95), 27, 5.4), ((8, 0, 24), (.95, -.2, .45), 23, 5.0), ((8, -2, 12), (1, -.3, -.2), 18, 4.2), ((2, -4, 36), (-.35, -.2, .9), 17, 3.8)):
        d = np.asarray(d, float) / np.linalg.norm(d)
        q = cristal((0, 0, 0), r, l, (0, 0, 0), 6, "glace")
        o.append(place(q, p, (math.degrees(math.asin(-d[1])), math.degrees(math.atan2(d[0], d[2])), 0)))
    o.append(fonte([box((3, 0, 19), (7.4, 7.0, 17), 2.0)], "fer", .5, 7000, rug=.8))
    o.append(H.limb([(3, 0, 34), (2, 0, 0), (4, 0, -40), (3, 0, -88)], [4.6, 4.6, 4.2, 4.6], "bois_", 16, 60, .5))
    o.append(place(manche(-84, -46, 5.0, "cuir_n", 110, .8, .15), (3.2, 0, 0)))
    for z in (-44, -86):
        o.append(place(bague(z, 6.2, 2.0, "fer"), (3.4, 0, 0)))
    o.append(place(taille(17, 5.8, 6, "glace", 4), (3, 0, -94), (180, 0, 0)))
    t = np.linspace(0, 1, 46)                                # la chaine : autour de la hampe, puis en travers de la lame
    a = t * 2 * PI * 2.0
    C_ = np.stack([3 + np.sin(a) * 9.6, -np.cos(a) * 9.6, -40 + 40 * t], 1)
    C2 = np.array([(-10, -10.5, 5), (-26, -10, 15), (-44, -8, 27), (-60, -1, 36), (-52, 9, 38), (-30, 11, 30), (4, 11, 26), (13, 2, 24), (6, -11, 20), (-14, -11.5, 12), (-34, -10.5, -2), (-54, -5, -14), (-60, 2, -18)], float)
    o += chaine(np.r_[C_, C2], 4.3, 1.6, "fer", 3)
    o += chaine([(3, -10, -40), (12, -12, -46), (20, -9, -58), (21, -8, -74)], 4.3, 1.6, "fer", 5)
    g = np.random.default_rng(3)
    for i in range(6):                                      # stalactites sous la lame
        xx = -38 + i * 6.0
        z = float(np.interp(xx, [-44, -33, -20, -8], [-33, -20, -5, 3]))
        o.append(cone((xx, g.uniform(-2, 2), z + 3), (g.normal() * .05, 0, -1), g.uniform(8, 17), g.uniform(1.5, 2.4), "glace"))
    TR = (((17, 0, 12), (0, 0, 0), 1), ((0, 0, 0), (5, 0, -12), 1), ((0, 0, -3), (0, 34, 0), .75))
    tr(o, *TR)
    vue(55, 30)
    lumiere((.95, .98, 1), 3.4, (.22, .60, 1), 9, (.62, .88, 1), 9, (.060, .085, .145))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.22, .56, .95), 133, .95, (-.2, .2), .8, (60,), ombre=(.22, .34, .66))
    fumee(T, sstep(-.05, -.85, Y + .25 * bruit(X * 2, Y * 2, 3, 4)) * .8, (.008, .020, .045), (.22, .42, .62), 5, 1.9, (-.2, 1), .8)
    sujet(T, im, (.7, 1.5, 2.7), (1.1, 1.8, 2.7), 1.25, .85, 1.2)
    r = np.random.default_rng(7)
    for i in range(42):
        halo(T, r.uniform(-1, 1, 2), r.uniform(.004, .012), (1.5, 2.1, 2.7), r.uniform(.4, 1.1), 1.8)
    reflet(T, pt((-52, 0, 48), *TR), .045, (2.0, 2.5, 3.0), .9)
    reflet(T, pt((-60, -1, 6), *TR), .032, (2.0, 2.5, 3.0), .8)
    fini(T, "I133")


def i134():
    """Epee-cyclone : large epee ajouree, la foudre rouge court dans la fente, le vent tourne autour."""
    base_()
    lueur_("eclair", (1.0, .10, .06), 2.0)
    gemme("rubis", (.14, .000, .010), (.95, .02, .03), (1, .50, .40), 2.2, .06, .05, .5)
    out = [(-9, 9), (-15, 20), (-13, 32), (-17.5, 46), (-13.5, 58), (-18, 74), (-13, 92), (4, 116), (13, 94), (17, 76), (13.5, 62), (17.5, 48), (13, 34), (15, 20), (9, 9)]
    fente = [(-3.4, 24), (-5.6, 46), (-4.0, 66), (0, 90), (4.0, 68), (5.6, 46), (3.4, 24)]
    o = plat(out, 4.0, "acier", [fente], .50, .5, 34000, .35, .5, lis=0, fil=(4.4, "clair"))
    o.append(tu([(0, 0, 14), (1.2, 0, 34), (-1.4, 0, 52), (1.0, 0, 70), (0, 0, 88)], [1.4, 1.7, 1.5, 1.3, .3], 8, "eclair", 40))
    for s in (1, -1):                                       # gardes en tourbillon
        t = np.linspace(0, 1, 60)
        a = t * 2 * PI * 1.35
        r = 13.0 * (1 - t) ** .8 + 1.2
        P = np.c_[s * (17 - np.cos(a) * r), 0 * a - 3 * t, 6 + np.sin(a) * r * -1.0]
        P = np.r_[[(s * 1, 0, 7)], P]
        o.append(tu(P, np.r_[4.6, np.interp(t, [0, .3, 1], [4.4, 3.4, .5])], 12, "acier"))
        o.append(tu(P[4:] + (0, -3.0, 0), np.interp(t[3:], [0, .3, 1], [1.0, .9, .3]), 7, "eclair"))
    o.append(fonte([ell((0, 0, 6), (8, 6.6, 7)), (br([(0, 8), (0, 22)], [6, .6]), 2)], "acier", .5, 7000))
    o += serti((0, -5.6, 6), 5.0, "rubis", "clair", griffes=4)
    o += poignee(-36, -1, 4.6, "cuir_n", "acier")
    TR = (((0, 0, -33), (0, 0, 0), 1), ((0, 0, 0), (-7, 0, 14), 1), ((-1, 0, -1), (0, 40, 0), .82))
    tr(o, *TR)
    vue(55, 30)
    lumiere((1, .96, .93), 3.7, (1, .14, .10), 9, (.70, .82, 1), 9, (.10, .10, .13))
    im = photo(o, 64)
    T = Toile()
    decor(T, (.62, .16, .16), 134, 1.0, (.1, .1), .8, "spirale", 2.0, ombre=(.40, .42, .56))
    ax = proj(place_pts(np.array([(0., 0, 60)]), *TR))[0]
    V1 = [(0, (.01, .012, .018)), (.3, (.07, .08, .11)), (.6, (.26, .29, .38)), (.85, (.62, .68, .82)), (1, (1.0, 1.08, 1.25))]
    arc(T, ax, .80, 210, 20, .30, V1, .42, -38, 3, .75, .7, .75)
    arc(T, ax + (-.28, -.28), .62, 215, 30, .24, V1, .42, -38, 5, .65, .7, .70)
    sujet(T, im, (2.0, .60, .55), (1.1, 1.3, 1.9), 1.55, .90, 1.2)
    arc(T, ax, .80, 30, -150, .20, V1, .42, -38, 7, .85, .9, .70)            # le vent repasse devant
    arc(T, ax + (-.30, -.30), .60, 25, -150, .16, V1, .42, -38, 9, .75, .9, .60)
    p0, p1 = pt((0, 0, 14), *TR), pt((2, 0, 112), *TR)
    foudre(T, p0, p1, (1, .08, .05), .013, 5, 5, .13, .85, (1, .72, .62))
    foudre(T, p1, p1 + (.05, .30), (1, .08, .05), .009, 9, 2, .2, .8, (1, .72, .62))
    for i, e in enumerate((200, 330)):
        a = math.radians(e)
        foudre(T, p0 + (p1 - p0) * (.3 + .4 * i), p0 + (p1 - p0) * (.3 + .4 * i) + .62 * np.array((math.cos(a), math.sin(a))), (1, .08, .05), .007, 21 + i, 3, .2, .7, (1, .72, .62))
    etincelles(T, 36, ax, .95, (1, .22, .12), 6, None, .7, .005, .04, 2.0, .3)
    fini(T, "I134")


def i135():
    """Arc d'axiome : un arc parfait, trace au compas, grave de formules dorees."""
    base_()
    mk("email", (.010, .100, .135), .24, .3, lo=.30, hi=2.8, edge=1.6, bump=.2, scale=.05, cavity=.95)
    lueur_("or_vif", (1.0, .62, .16), 1.7)
    gemme("soleil", (.35, .08, .0), (1, .50, .05), (1, .92, .55), 2.4)
    R, o = 54.0, []
    P, N = cercle(R, -72, 72, 110)
    k = np.interp(np.linspace(0, 1, 110), [0, .10, .5, .90, 1], [.40, .86, 1.12, .86, .40])
    o.append(balaye(P, N, [(-6.4, -2.0), (0, -3.0), (6.4, -2.0), (7.2, 0), (6.4, 2.0), (0, 3.0), (-6.4, 2.0), (-7.2, 0)], "email", k))
    for u in (-6.6, 6.6):
        Q = P + N * (u * k)[:, None]
        o.append(tu(np.c_[Q[:, 0], 0 * k, Q[:, 1]], 1.55 * k + .3, 9, "or_"))
    for i in range(15):                                     # formules gravees
        a = -61 + i * 8.7
        if abs(a) < 8:
            continue
        n_ = np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))
        o += signe(i * 3 % 8, n_ * R, n_, 3.4 * (1.06 - .22 * abs(a) / 61), .62, "or_vif", -3.0)
    for i in range(49):                                     # graduations du rapporteur
        a = math.radians(-60 + i * 2.5)
        n_ = np.array((math.cos(a), math.sin(a)))
        q = np.interp(abs(math.degrees(a)), [0, 60], [7.7, 6.2])
        l = 5.0 if i % 6 == 0 else 2.4
        o.append(trx([n_ * (R + q), n_ * (R + q + l)], [.75, .55] if i % 6 == 0 else [.5, .4], "or_", 0, 2, 6))
    for s in (1, -1):                                       # pointes de compas
        a = math.radians(72 * s)
        n_, t_ = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a))) * s
        c = n_ * R
        o.append(cone((c[0], 0, c[1]), (t_[0], 0, t_[1]), 22, 3.0, "or_", (n_[0] * .25, 0, n_[1] * .25)))
        o.append(H.blob((c[0], 0, c[1]), 4.2, "or_", sub=3))
        o.append(H.blob((c[0], -3.4, c[1]), 2.0, "soleil", sub=2))
    o.append(place(manche(-9, 9, 5.4, "cuir_n", 60, .95, .14), (R - .6, 0, 0), (0, 0, 0), 1))
    for z in (-10, 10):
        o.append(place(bague(z, 8.0, 2.0, "or_"), (R - 1.0, 0, 0)))
    o += serti((R - .8, -6.4, 0), 4.6, "soleil", "or_", griffes=4)
    TR = (((-27, 0, 0), (0, 0, 0), 1), ((0, 0, 0), (0, 0, -20), 1), ((4, 0, 2), (0, -40, 0), .92))
    tr(o, *TR)
    vue(55, 30)
    lumiere((1, .95, .84), 3.6, (1, .66, .22), 8, (.35, .85, 1), 8, (.09, .12, .14))
    im = photo(o, 64)
    T = Toile()
    decor(T, (.06, .52, .60), 135, 1.25, (-.05, -.05), .8, "vague", ombre=(.10, .36, .55))
    c = pt((0, 0, 0), *TR)
    e0, e1 = (pt((math.cos(math.radians(q)) * R, 0, math.sin(math.radians(q)) * R), *TR) for q in (-72, 72))
    g_, tete = pt((R, 0, 0), *TR), pt((R + 38, 0, 0), *TR)
    ench = pt((-6, 0, 0), *TR)
    rr = float(np.linalg.norm(e0 - c))
    q = np.hypot(X - c[0], Y - c[1])                         # l'epure derriere : cercles, rayons, tangentes
    for r_, kk, w in ((rr * .55, .5, .004), (rr * 1.32, .45, .004), (rr * .80, .3, .003)):
        T.ajoute(np.exp(-((q - r_) / w) ** 2) * kk, (1.3, .85, .28))
    for a in range(0, 360, 30):
        b = math.radians(a + 20)
        D = distance(np.array([c + rr * .20 * np.array((math.cos(b), math.sin(b))), c + rr * 1.32 * np.array((math.cos(b), math.sin(b)))]), .05)
        T.ajoute(np.exp(-(D / .0032) ** 2) * .28, (1.2, .8, .28))
    halo(T, ench, .34, (.80, .46, .10), .45, 1.5)
    sujet(T, im, (2.2, 1.4, .5), (.8, 1.7, 1.9), 1.45, .85, 1.1)
    for a, b in ((e0, ench), (ench, e1)):                    # corde de lumiere
        D = distance(np.array([a, b]), .3)
        T.ajoute(np.exp(-D / .045) * .45, (1.2, .60, .12))
        T.ajoute(np.exp(-(D / .011) ** 2) * 2.0, (1.6, 1.15, .45))
    D = distance(np.array([ench, tete]), .3)                 # le trait
    T.ajoute(np.exp(-D / .050) * .55, (1.2, .60, .12))
    T.ajoute(np.exp(-(D / .015) ** 2) * 2.2, (1.7, 1.25, .55))
    d = (tete - ench) / np.linalg.norm(tete - ench)
    n_ = np.array((-d[1], d[0]))
    for s in (1, -1):
        f, _, _ = trait([tete + d * .10, tete + n_ * s * .035 - d * .02, tete + n_ * s * .075 - d * .10], [.004, .022, .003], 14)
        T.ajoute(np.clip(f * 2, 0, 1) * 1.6, (1.7, 1.25, .5))
        for i in range(3):
            f, _, _ = trait([ench + d * (.03 + i * .05), ench + d * (-.03 + i * .05) + n_ * s * .06], [.010, .002], 8)
            T.ajoute(np.clip(f * 2, 0, 1) * 1.2, (1.6, 1.0, .35))
    reflet(T, tete + d * .06, .045, (2.8, 2.3, 1.4), 1.0)
    halo(T, g_, .16, (1.6, .95, .25), .6, 1.4)
    fini(T, "I135")


def i136():
    """Glaive d'ombre : deux pointes violettes, un oeil ferme au milieu."""
    base_()
    acier("ombre_", (.062, .034, .110), .26, .28, 3.4, bump=.4, edge=2.6)
    acier("fil_v", (.250, .200, .360), .22, .32, 2.2, bump=.3)
    lueur_("violet", (.62, .16, 1.0), 2.0)
    mk("paup", (.070, .032, .110), .40, lo=.30, hi=2.6, edge=1.2, bump=.6, scale=.06, cavity=.98, ao=9)
    o = []
    for s in (1, -1):
        out = [(-8, 19), (-14, 30), (-25, 25), (-20, 42), (-25, 60), (-15, 82), (8, 108), (4, 86), (13, 70), (18, 50), (26, 38), (15, 34), (9, 19)]
        k = plat(out, 4.4, "ombre_", (), .46, .5, 26000, .3, .5, lis=0, fil=(5.0, "fil_v"))
        k.append(trx([(0, 30), (-4, 48), (-5, 66), (1, 90)], [.6, 2.3, 1.9, .3], "violet", -4.6, 40))
        for x, z in ((-3.4, 44), (-5.2, 58), (-4.2, 72)):
            k.append(trx([(x - 7.0, z + 5.6), (x, z), (x + 7.0, z + 5.6)], [.3, 1.4, .3], "violet", -4.6, 14))
        if s < 0:
            for q in k:
                place(q, (0, 0, 0), (0, 180, 0))
        o += k
    oe = []                                                 # l'oeil ferme : grand, droit, cils tombants
    am = lambda r, h: [(-r, 0)] + [(x, h * math.cos(x / r * PI / 2) ** .8) for x in np.linspace(-r * .85, r * .85, 9)] + [(r, 0)] + [(x, -h * math.cos(x / r * PI / 2) ** .8) for x in np.linspace(r * .85, -r * .85, 9)]
    oe.append(plat(am(35, 24.5), 7.0, "argent", (), .8, .6, 12000, 1.4, .3, lis=3))
    oe.append(fonte([ell((0, -4.0, 0), (26.5, 13.0, 17.6))], "paup", .6, 18000, rug=.4, ech=3, moins=[
        (limb([(-20, -12.4, 7.6), (0, -16.4, 11.2), (20, -12.4, 7.6)], [.4, 1.1, .4], 20), .7), (limb([(-15, -11.4, 12.0), (0, -13.6, 14.8), (15, -11.4, 12.0)], [.3, .8, .3], 20), .6)]))
    lid = np.array([(-25.0, -9.2, 1.0), (-18, -13.2, -3.6), (-9, -16.0, -6.8), (0, -17.0, -8.0), (9, -16.0, -6.8), (18, -13.2, -3.6), (25.0, -9.2, 1.0)])
    oe.append(tu(lid, [.5, 1.5, 1.9, 2.0, 1.9, 1.5, .5], 9, "violet", 50))
    for i in range(9):
        x = -20 + i * 5
        z, y = np.interp(x, lid[:, 0], lid[:, 2]), np.interp(x, lid[:, 0], lid[:, 1])
        oe.append(cone((x, y - .6, z - .4), (x * .050, -.45, -1), 13.5 - .20 * abs(x), 1.55, "violet" if i % 2 == 0 else "argent", (x * .014, -.1, .30), 8))
    for s in (1, -1):
        oe.append(cone((s * 32, 0, 0), (s, 0, .12), 14, 4.2, "argent", (0, 0, .3)))
    pose(oe, (0, -4, 0), (0, -33, 0), 1.0)
    o += oe
    TR = (((0, 0, 0), (0, 0, 0), 1), ((0, 0, 0), (-5, 0, -8), 1), ((0, 0, 0), (0, 45, 0), .655))
    tr(o, *TR)
    vue(55, 30)
    lumiere((1, .95, .94), 3.6, (.60, .18, 1), 8, (.85, .65, 1), 7, (.085, .070, .130))
    im = photo(o, 64)
    T = Toile()
    decor(T, (.52, .16, .95), 136, .85, (0, 0), .7, (45,), ombre=(.26, .22, .60))
    halo(T, (0, 0), .60, (.42, .08, .90), .60, 1.5)
    L_ = []
    g = np.random.default_rng(8)
    q = ligne2(np.array([(0, z) for z in np.linspace(-96, 96, 24)], float), TR)
    for i in range(2, 22):
        for s in (1, -1):
            n_ = np.array((-.7071, .7071)) * s
            l = g.uniform(.18, .36)
            L_.append(([q[i] + n_ * .03, q[i] + n_ * l * .5 + (.02, .03), q[i] + n_ * l * .75 + (-.02, .10), q[i] + n_ * l * .9 + (.02, .2)], [.06, .06, .030, .003]))
    feu_noir(T, L_, (.62, .16, 1.0), 6, .08, .55, .85, .3, 1.22)
    sujet(T, im, (1.0, .4, 2.0), (1.3, 1.0, 2.2), 1.45, .95, 1.3)
    e = pt((0, -20, -8), *TR)
    halo(T, e, .20, (.75, .18, 1.6), .40, 1.6)
    reflet(T, pt((8, 0, 105), *TR), .040, (2.3, 1.8, 3.0), .9)
    reflet(T, pt((-8, 0, -105), *TR), .040, (2.3, 1.8, 3.0), .9)
    fini(T, "I136")


def i137():
    """Brise-bastion : belier a tete de taureau, les pierres du rempart volent."""
    base_()
    mk("airain", (.190, .098, .042), .32, 1.0, lo=.22, hi=2.7, edge=2.4, cool=.15, ao=11, scale=.08, cavity=.97, bump=.4)
    lueur_("braise_", (1.0, .34, .04), 2.2)
    roche("rempart", (.185, .165, .145))
    U = [limb([(0, 14, 14), (0, -2, 10), (0, -12, 1)], [21, 20, 16], 20), (limb([(0, -12, 0), (0, -25, -14), (0, -31, -22)], [15, 12.0, 11.6], 20), 4), (ell((0, -33, -25), (15.0, 10.5, 9.5)), 3),
         (mir(limb([(2, -18.5, 13), (12, -18.0, 12), (22, -8, 11.5)], [4.4, 5.6, 3.4])), 2), (mir(ell((13.5, -8, -7), (7.0, 11, 10))), 3), (limb([(0, -22, 16), (0, -29, -8)], [5.0, 4.4], 8), 2.5),
         (mir(limb([(18, 4, 18), (25, 3, 19)], [9.4, 8.6], 6)), 3), (ell((0, -26, -37), (10.5, 8.5, 5.5)), 2.5)]
    o = [fonte(U, "airain", .72, 50000, 2, [(mir(ell((14.0, -19.5, 4.8), (5.6, 4.8, 3.1), rot(0, 20, 0))), .7), (mir(ell((7.6, -42, -23.0), (3.6, 4.2, 2.6), rot(0, -28, 0))), .7), (limb([(-14, -33, -32.6), (0, -41, -32.0), (14, -33, -32.6)], [.8, 1.5, .8], 14), .5),
                                            (mir(limb([(6, -30, -4), (9.5, -31, -12), (12, -34, -17)], [.5, 1.0, .5], 12)), .5)], .35, 5)]
    for s in (1, -1):
        o.append(H.blob((s * 13.8, -16.6, 4.8), (3.6, 2.6, 2.3), "braise_", (0, s * 20, 0), 3))
        o.append(fonte([limb([(s * 20, 5, 7), (s * 31, 1, 4), (s * 42, -2, -3)], [3.6, 5.2, .5], 16, ((0, .35, 1), .45))], "airain", .55, 4000, rug=.3))      # oreilles
        o.append(horn([(s * 24, 3, 19), (s * 38, 1, 19), (s * 50, -8, 27), (s * 50, -20, 41), (s * 43, -28, 51)], 8.6, .4, "ivoire", 40, 16))
        o.append(tu([(s * 46.6, -24.2, 46.0), (s * 43.8, -27.2, 50.0), (s * 39, -31, 58)], [3.1, 2.3, .1], 10, "clair", 12))
        for (x, y, z), r in (((s * 26, 3, 19), 9.6), ((s * 34, 1.6, 18.8), 8.9)):
            o.append(place(lathe([(r * .92, -2), (r * 1.1, -1), (r * 1.1, 1), (r * .92, 2)], 28, M["fer"], cap=False), (x, y, z), (0, 90, 0)))
    o.append(place(tore(8.6, 2.0, "fer", (0, 0, 0), (76, 0, 0)), (0, -41.5, -36)))
    k = [(0, 25), (9, 15), (6.0, 2), (0, -10), (-6.0, 2), (-9, 15)]       # plaque du front
    f = plat(k, 2.4, "fer", (), .8, .5, 5000, 1.8, .4, lis=0)
    o.append(place(f, (0, -25.5, 6), (-18, 0, 0)))
    o.append(H.blob((0, -29.5, 16), 3.0, "braise_", sub=3))
    o.append(place(H.limb([(0, 0, 8), (0, 0, 60), (0, 0, 120)], [19, 19.5, 19], "bois_", 28, 40, .8), (0, 0, 12), (-90, 0, 0)))
    for y in (18, 34, 58, 84):
        o.append(place(bague(0, 21.5, 3.8, "fer", 44), (0, y, 12), (90, 0, 0)))
        for i in range(9):
            q = i * 2 * PI / 9
            o.append(H.blob((math.cos(q) * 23, y, 12 + math.sin(q) * 23), 1.9, "airain", sub=2))
    TR = (((0, 14, -4), (0, 0, 0), 1), ((0, 0, 0), (12, 0, -24), 1), ((-3, 0, -5), (0, -7, 0), .84))
    tr(o, *TR)
    g = eclats(26, (-4, 6, 0), 74, 15, 7, "rempart", None, plat_=.8)
    vue(56, 40)
    lumiere((1, .93, .82), 3.7, (1, .46, .16), 6, (.70, .80, 1), 9, (.10, .09, .10))
    im, ig = photo(o, 64), photo(g, 48)
    T = Toile()
    decor(T, (.95, .48, .18), 137, .95, (-.1, 0), .85, "rayons", ombre=(.46, .34, .34))
    rayons(T, (0, -.05), (1.2, .55, .18), .5, 6, 5, 1.2)
    fumee(T, np.exp(-((np.hypot(X, Y) - .85) / .30) ** 2) * .80, (.022, .013, .010), (.13, .078, .050), 5, 1.4, (-.5, .8), .60)
    sujet(T, ig, (1.8, 1.0, .5), (1.2, 1.0, .9), 1.10, .5, 1.2)
    sujet(T, im, (1.9, .9, .3), (1.2, 1.5, 2.2), 1.40, 1.0, 1.3)
    for s in (1, -1):
        halo(T, pt((s * 14.0, -19, 4.8), *TR), .042, (2.4, .75, .08), .75, 1.3)
    etincelles(T, 44, (-.1, -.05), 1.15, FEU, 6, None, .7, .0055, .06, 2.0, .45)
    fini(T, "I137")


def i138():
    """Trinite : trois lames courbes tressees, or, azur et pourpre."""
    base_()
    acier("bleu_", (.030, .110, .330), .22, .28, 3.0, bump=.3, edge=2.4)
    acier("rouge_", (.300, .022, .020), .22, .28, 2.8, bump=.3, edge=2.4)
    mk("dore", (.560, .300, .060), .22, 1.0, lo=.26, hi=1.9, edge=2.0, cool=.1, ao=7, scale=.08, cavity=.92, bump=.25)
    lueur_("lueur_o", (1.0, .62, .12), 1.6)
    lueur_("lueur_b", (.15, .58, 1.0), 1.8)
    lueur_("lueur_r", (1.0, .14, .08), 1.8)
    gemme("coeur_t", (.16, .14, .18), (.80, .74, .80), (1, 1, 1), 2.4, .06, .05, .5)
    o, bouts = [], []
    for i, (m, l) in enumerate((("dore", "lueur_o"), ("bleu_", "lueur_b"), ("rouge_", "lueur_r"))):
        L, P, N, a, b = lamx([(-40, -15), (-14, -20.5), (14, -20), (40, -7), (57, 18)], [5.4, 6.6, 7.4, 7.0, 4.8, .1], [5.4, 6.8, 8.4, 9.0, 6.0, .1], [2.6, 2.4, 1.8, .1], m, 76, True, ((.56, 1, .18, .018), (.70, 1, .16, .016)))
        k = [L, trx([tuple(q) for q in P[8:66]], [.3, 1.0, .9, .2], l, -2.3, 50), trx([tuple(q) for q in P[8:66]], [.3, 1.0, .9, .2], l, 2.3, 50)]
        k.append(fonte([br([(-41, -26), (-43, -15), (-38, -3)], [.8, 3.8, .8], plat=.95), (br([(-43, -15), (-58, -8)], [3.2, 2.8], plat=1.0), 1), (ell((-61, 0, -6.4), (4.4, 4.4, 4.4)), 1)], "argent" if m != "dore" else "or_", .45, 7000, rug=.2))
        k.append(H.blob((-61, -3.4, -6.4), 2.3, l, sub=3))
        for q in k:                                         # une moitie devant, l'autre derriere : la tresse
            V_ = getV(q)
            V_[:, 1] += -np.clip(V_[:, 0] / 40, -1.3, 1.3) * 7.5
            setV(q, V_)
        t = ((0, 0, 0), (0, i * 120, 0), 1)
        tr(k, t)
        bouts.append(place_pts(np.array([(57., -9, 18)]), t)[0])
        o += k
    gemme("coeur_t", (.10, .02, .22), (.45, .16, .85), (.90, .70, 1), 1.1, .06, .05, .5)      # la ou les trois couleurs se melent
    o.append(place(lathe([(.01, -5), (7.6, -1.6), (8.4, 0), (7.6, 1.8), (4.6, 4.4), (.01, 5.0)], 9, M["coeur_t"], smooth=False), (0, 0, 0), (90, 0, 0)))
    for i in range(3):
        a = math.radians(i * 120 + 34)
        o.append(tu([(math.cos(a) * 11.5, 1, math.sin(a) * 11.5), (math.cos(a) * 9.4, -2.6, math.sin(a) * 9.4), (math.cos(a) * 5.4, -4.4, math.sin(a) * 5.4)], [1.9, 1.7, .3], 9, "argent", 14))
    TR = (((0, 0, 0), (0, -14, 0), 1), ((0, 0, 0), (10, 0, -14), .80))
    tr(o, *TR)
    vue(55, 32)
    lumiere((1, .96, .90), 3.7, (1, .60, .22), 7, (.45, .66, 1), 8, (.105, .105, .13))
    im = photo(o, 64)
    T = Toile()
    decor(T, (.55, .50, .70), 138, .8, (0, 0), .7, "spirale", 1.8, ombre=(.30, .30, .60))
    Q = proj(place_pts(np.array(bouts), *TR))
    for q, c in zip(Q, ((1.0, .52, .08), (.08, .38, 1.0), (1.0, .08, .05))):
        halo(T, q * .72, .55, c, .55, 1.6)
    for i, c in enumerate(((1, .62, .14), (.18, .55, 1), (1, .16, .10))):
        e = math.degrees(math.atan2(Q[i][1], Q[i][0]))
        arc(T, (0, 0), .93, e - 118, e - 4, .13, c, 1, 0, 3 + i, .75, .8, .6)
    sujet(T, im, (1.8, 1.3, .8), (1.0, 1.3, 2.1), 1.55, .95, 1.1)
    halo(T, (0, 0), .20, (.55, .30, 1.0), .50, 1.7)
    reflet(T, (-.03, .03), .022, (2.4, 2.2, 2.8), .7)
    for q, c in zip(Q, ((2.8, 2.2, 1.0), (1.2, 2.0, 3.0), (3.0, 1.2, 1.0))):
        reflet(T, q, .040, c, .95)
    fini(T, "I138")


def i139():
    """Gage de Sterak : un poing de fer geant dresse, sang et bouclier rouge derriere."""
    base_()
    lueur_("rouge", (1.0, .045, .030), 2.0)
    acier("plaq", (.105, .112, .138), .27, .26, 3.2, bump=.5, edge=2.6, ao=10)
    o = []
    for i in range(4):                                      # doigts replies : phalange du haut, phalange de face, bout rentre dans la paume
        x = -22.8 + i * 15.2
        h = (0, 2.4, 1.6, -2.0)[i]
        a = (i - 1.5) * 3.5
        k = [fonte([(limb([(0, -3, 24), (0, -13, 23)], [8.4, 8.0], 8)), (ell((0, -13.5, 22), (8.4, 8.0, 8.2)), 2)], "plaq", .6, 5000, rug=.6, seed=i + 5)]
        k.append(fonte([limb([(0, -17.5, 15.5), (0, -19, 0)], [7.6, 6.9], 10, ((0, 1, 0), .8))], "plaq", .55, 5000, rug=.6, seed=i, moins=[limb([(0, -25.6, 13), (0, -26, 2)], [.9, .9], 6)]))
        k.append(fonte([limb([(0, -16, -2), (0, -12, -11)], [6.7, 6.0], 8)], "noir", .55, 3500, rug=.5, seed=i + 9))
        k.append(place(lathe([(7.0, -1.2), (8.6, 0), (7.4, 1.4)], 28, M["or_"], cap=False), (0, -16.4, 15.4), (6, 0, 0), (1, .92, 1)))
        k.append(cone((0, -14, 28), (0, -.42, .9), 14, 4.6, "clair", (0, -.10, -.10), 10))
        k.append(place(lathe([(4.2, -1.4), (6.0, 0), (4.8, 1.6)], 24, M["or_"], cap=False), (0, -13.6, 28.4), (25, 0, 0)))
        o += pose(k, (x, 0, h), (0, a, 0))
    # le pouce barre les doigts
    o.append(fonte([limb([(-33, -10, -16), (-25, -22, -10)], [9.4, 8.6], 8)], "plaq", .6, 5000, rug=.6, seed=21))
    o.append(fonte([limb([(-21, -26, -8), (-4, -29, -3.5)], [8.2, 7.2], 10)], "plaq", .6, 6000, rug=.6, seed=22))
    o.append(fonte([limb([(-1, -29, -2.8), (8, -27.5, -1.5)], [6.8, 5.6], 8)], "noir", .6, 3500, rug=.5, seed=23))
    for p, d in (((-23, -24.2, -9), (62, 0, 66)), ((-2.6, -29.2, -3.2), (80, 0, 80))):
        o.append(place(lathe([(7.4, -1.3), (9.2, 0), (7.6, 1.5)], 28, M["or_"], cap=False), p, d))
    o.append(fonte([box((0, 2, 2), (30, 15, 24), 8), (limb([(0, 2, -20), (0, 3, -34)], [22, 17], 8, ((0, 1, 0), .75)), 6)], "noir", .8, 7000))
    for i, (z, w) in enumerate(((-27, 20.5), (-36, 23.5), (-46, 27.5))):      # manchette a trois etages
        c = lathe([(w * .82, 6), (w * .98, 5), (w, 0), (w * 1.12, -6.5), (w * 1.16, -8), (w * 1.06, -8.4), (w * .9, -5)], 56, M["plaq"], squash=.80, cap=False)
        o.append(place(bosse_(c, .6, 6, i), (0, 2, z)))
        a = np.linspace(0, 2 * PI, 61)
        o.append(tu(np.stack([np.cos(a) * w * 1.15, 2 + np.sin(a) * w * 1.15 * .80, 0 * a + z - 7.6], 1), 1.35, 8, "or_"))
        for j_ in range(-3, 4):
            q = -PI / 2 + j_ * .36
            o.append(H.blob((math.cos(q) * w * 1.03, 2 + math.sin(q) * w * 1.03 * .80, z - 2), 1.5, "or_", sub=2))
    TR = (((0, 8, 8), (0, 0, 0), 1), ((0, 0, 0), (5, 0, 20), 1), ((0, 0, -2), (0, 9, 0), .90))
    tr(o, *TR)
    vue(53, 36, 4)
    lumiere((1, .94, .88), 3.8, (1, .10, .08), 10, (1, .42, .30), 8, (.12, .095, .11))
    im = photo(o, 64)
    T = Toile()
    decor(T, (.95, .06, .06), 139, .9, (0, .05), .9, "rayons", ombre=(.45, .16, .22))
    q = np.hypot(X, Y - .02)                                 # le bouclier : octogone de sang, facettes, bord vif
    a = np.arctan2(Y - .02, X) + .20
    f = np.cos((a % (PI / 4)) - PI / 8) * q / .90
    v = np.clip(.5 + bruit(X * 3 + 2, Y * 3, 4, 7) * 1.3, 0, 1)
    T.couvre(rampe(np.clip(.10 + .50 * f ** 3 + .26 * (v - .5), 0, 1), [(0, (.04, .002, .004)), (.35, (.15, .006, .008)), (.7, (.50, .025, .016)), (1, (1.4, .22, .10))]), sstep(1.0, .97, f) * .85)
    for R, k in ((.90, .85), (.70, .28)):
        T.ajoute(np.exp(-(np.abs(f - R) / .014) ** 1.4) * k, (1.8, .24, .12))
    T.ajoute(np.exp(-(np.abs(((a / (PI / 4)) % 1) - 0) * q / .012)) * sstep(.95, .5, f) * .25, (1.3, .12, .06))
    sujet(T, im, (2.2, .32, .22), (2.2, .85, .60), 1.55, 1.0, 1.2)
    g = np.random.default_rng(6)
    S_ = [(0, (.05, .000, .002)), (.4, (.32, .004, .008)), (.75, (.85, .030, .025)), (1, (1.6, .30, .20))]
    L_ = []
    for i in range(13):                                     # eclaboussures
        e = g.uniform(-.4, PI + .4)
        u, w = np.array((math.cos(e), math.sin(e))), np.array((-math.sin(e), math.cos(e)))
        l = g.uniform(.12, .28)
        p = u * g.uniform(.62, .80)
        L_.append(([p, p + u * l * .5 + w * l * .10, p + u * l], [.010, g.uniform(.012, .026), .004]))
        halo(T, p + u * l * 1.14, g.uniform(.012, .024), (1.0, .05, .04), 1.2, 3)
    feu(T, L_, S_, 8, .03, 1.0, 4, .2, .1)
    reflet(T, pt((-8, -20, 40), *TR), .035, (2.8, 2.0, 1.8), .8)
    fini(T, "I139")


def i140():
    """Danse de la mort : une lame rouge danse autour d'un crane."""
    base_()
    mk("os_", (.330, .275, .195), .5, lo=.20, hi=2.0, edge=1.6, scale=.045, bump=.9, bump_scale=.55, cavity=.99, ao=15)
    acier("sang_", (.340, .014, .018), .20, .26, 2.8, bump=.25, edge=2.4)
    lueur_("rouge", (1.0, .10, .05), 2.0)
    c = place(bosse_(crane_hd("os_", 2.55, 1.0), .45, 4, 3), (0, 0, 4), (-7, 0, 20))
    t = np.linspace(0, 1, 150)
    a = np.radians(28 - 372 * t)
    R = 46 - 3 * np.sin(t * PI) + 9 * sstep(.86, 1, t)
    P = np.stack([np.cos(a) * R, np.sin(a) * R * .95, 0 * t], 1)
    W = np.stack([np.cos(a) * .55, np.sin(a) * .55, 0 * t + .83], 1)
    Q = rot(34, 0, 0)
    P, W = P @ Q.T, W @ Q.T
    P = P + np.stack([0 * t, 0 * t, -13 + 25 * t], 1)
    L, A_, B2 = lame3(P, W, [6.0, 9.4, 11.4, 11.6, 8.4, .1], [4.4, 6.4, 7.4, 7.2, 5.0, .1], [2.2, 2.1, 1.7, .1], "sang_")
    ac = [lame3(P + W * (np.interp(t, np.linspace(0, 1, 6), [6.0, 9.4, 11.4, 11.6, 8.4, .1]) * .80)[:, None], W, [2.0, 2.9, 3.4, 3.4, 2.4, .1], [1.0, 1.5, 1.8, 1.8, 1.2, .05], [1.25, 1.2, .9, .1], "clair")[0]]      # le tranchant affute
    o = [L, tu(A_[3:148] + W[3:148] * .9, np.linspace(.8, .3, 145), 7, "rouge")] + ac
    h = [fonte([br([(-9, -3), (0, 2), (9, -3)], [.8, 3.0, .8], plat=.9), (ell((0, 0, 1), (4, 4, 4)), 1)], "noir", .4, 4000, rug=.2)] + poignee(-26, -2, 3.5, "cuir_n", "noir") + [H.blob((0, -4, 1), 2.4, "rouge", sub=3)]
    oriente(h, P[1] - P[0], P[0])
    o += h
    TR = (((0, 0, 0), (0, 0, 0), 1), ((-3, 0, -3), (0, 16, 0), .90))
    tr(o + [c], *TR)
    vue(55, 34)
    lumiere((1, .95, .88), 3.5, (1, .14, .10), 7, (.42, .66, 1), 9, (.060, .070, .105))
    im = photo(o + [c], 72)
    T = Toile()
    decor(T, (.20, .42, .60), 140, 1.0, (0, .1), .8, "spirale", 1.6, ombre=(.26, .34, .56))
    q = proj(place_pts(P, *TR))
    for k, (dq, op) in enumerate((((.0, .0), .9),)):        # sillage de la danse
        L_ = []
        for i in range(8, 146, 9):
            j_ = min(i + 26, 149)
            d = (q[j_] - q[i])
            n_ = q[i] / (np.linalg.norm(q[i]) + .2)
            L_.append(([q[i] + n_ * .02, q[(i + j_) // 2] + n_ * .13, q[j_] + n_ * .20], [.012, .030, .003]))
        feu(T, L_, [(0, (.04, .002, .003)), (.4, (.32, .008, .010)), (.75, (1.0, .06, .04)), (1, (1.8, .40, .25))], 4, .05, .8, 3, .5, .6, .8)
    halo(T, (0, 0), .60, (.55, .05, .05), .45, 1.6)
    sujet(T, im, (1.5, .35, .30), (.8, 1.3, 2.1), 1.35, .95, 1.5)
    for s_ in (1, -1):                                      # une lueur au fond des orbites
        e = proj(place_pts(np.array([(s_ * 3.05 * 2.55, -7.0 * 2.55, -.55 * 2.55)]), ((0, 0, 4), (-7, 0, 20), 1), *TR))[0]
        halo(T, e, .050, (1.9, .16, .08), .95, 1.4)
        halo(T, e, .018, (2.8, 1.0, .6), .9, 1.4)
    reflet(T, q[147], .042, (2.9, 2.0, 1.8), .95)
    etincelles(T, 30, (0, 0), 1.0, (1, .12, .08), 5, None, .7, .005, .05, 2.0, .5)
    fini(T, "I140")


def i141():
    """Gueule de Malmor : epee dont la garde est une gueule de demon violette."""
    base_()
    ecaille_("demon", (.060, .016, .095), .33, .28, 3.6, bump=.6)
    acier("fil_m", (.120, .105, .150), .24, .28, 3.0, bump=.4, edge=2.6)
    lueur_("mauve", (.86, .22, 1.0), 2.0)
    mk("chair", (.330, .020, .130), .4, lo=.25, hi=1.8, edge=.8)
    out = [(-7, -4), (-11, -20), (-9, -30), (-14.5, -38), (-11.5, -52), (-16, -62), (-12, -80), (0, -110), (12, -84), (16.5, -66), (11.5, -56), (15, -42), (9, -33), (11.5, -22), (7, -4)]
    o = plat(out, 4.0, "fil_m", (), .48, .5, 30000, .4, .5, lis=0, fil=(4.2, "clair"))
    o.append(tu([(0, -4.4, -12), (.8, -4.6, -30), (-.8, -4.5, -50), (.6, -4.2, -70), (0, -3.0, -92)], [2.4, 2.0, 1.7, 1.2, .2], 8, "mauve", 40))
    for i in range(5):
        z = -26 - i * 13
        for s in (1, -1):
            o.append(trx([(0, z), (s * 4.5, z + 4.2), (s * 8.0, z + 2.0)], [1.0, .8, .1], "mauve", -4.0, 12))
    U = [ell((0, 0, 6), (17, 12, 13)), (mir(limb([(2.5, -11.5, 6), (10, -11.5, 11), (19, -4, 17)], [3.2, 4.2, 2.0])), 2.0), (ell((0, -11, 0), (5.2, 5.4, 4.6)), 3), (mir(ell((3.2, -14, -1), (2.6, 2.6, 2.2))), 1.5),
         (mir(limb([(10, -8, 1), (13, -9, -5), (8, -12, -7), (0, -14, -5.5)], [4.0, 3.6, 2.8, 2.6])), 2), (mir(limb([(16, -3, 2), (19, -5, -10), (17, -9, -22), (10, -11, -31)], [5.6, 4.6, 3.8, 2.6])), 3), (limb([(0, 3, 14), (0, 3, 24)], [10, 6], 6), 4)]
    o.append(fonte(U, "demon", .55, 40000, 2, [(mir(ell((9.0, -12.0, 5.2), (5.0, 4.0, 2.5), rot(0, -26, 0))), .8), (mir(ell((2.6, -16.4, -.6), (1.2, 1.8, 1.5))), .4), (ell((0, -9, -14), (10.5, 9, 9.5)), 1.5)], .8, 4))
    o.append(H.blob((0, -1.5, -13), (11, 7, 9), "chair", sub=4, rough=.2))
    for s in (1, -1):
        o.append(H.blob((s * 9.0, -10.2, 5.2), (4.0, 2.4, 2.1), "mauve", (0, -s * 26, 0), 3))
        for x, y, l in ((2.4, -15.2, 7), (6.0, -14.6, 13), (9.6, -12.6, 7.5), (12.6, -10.4, 6)):
            o.append(cone((s * x, y, -6.0), (s * .05, -.05, -1), l, l * .19 + .4, "ivoire", (0, .15, 0)))
        for x, y, z, l in ((16.0, -11.5, -20, 8), (13.0, -12.6, -26.5, 11), (17.6, -9.0, -13, 5)):
            o.append(cone((s * x, y, z), (-s * .75, -.10, .65), l, l * .18 + .4, "ivoire"))
        o.append(horn([(s * 13, 1, 13), (s * 27, 1, 21), (s * 40, -2, 15), (s * 45, -5, 0), (s * 40, -7, -13)], 5.4, .3, "noir", 40, 14))
        o.append(horn([(s * 9, 2, 17), (s * 16, 3, 27), (s * 15, 1, 37)], 3.2, .2, "noir", 24, 10))
    o += [place(q, (0, 0, 0), (180, 0, 0)) for q in poignee(-52, -22, 4.4, "cuir_n", "fer")]
    TR = (((0, 0, 30), (0, 0, 0), 1), ((0, 0, 0), (-8, 0, -12), 1), ((0, 0, 1), (0, 38, 0), .72))
    tr(o, *TR)
    vue(55, 32)
    lumiere((1, .95, .93), 3.6, (.72, .20, 1), 7, (1, .55, .85), 7, (.075, .058, .11))
    im = photo(o, 72)
    T = Toile()
    f = pt((0, -10, 0), *TR)
    decor(T, (.72, .16, .88), 141, 1.0, tuple(f * .5), .8, "vague", ombre=(.36, .20, .60))
    halo(T, f, .60, (.55, .08, .85), .55, 1.6)
    fumee(T, np.exp(-((np.hypot(X - f[0], Y - f[1]) - .60) / .28) ** 2) * .85, (.010, .003, .016), (.24, .08, .32), 5, 2.2, (-.5, .8), .85)
    sujet(T, im, (1.2, .45, 2.0), (1.8, .8, 1.7), 1.45, .95, 1.5)
    for s in (1, -1):
        e = pt((s * 9, -12, 5.2), *TR)
        halo(T, e, .055, (1.4, .22, 2.2), .85, 1.4)
        halo(T, e, .022, (2.8, 1.9, 3.0), .9, 1.4)
    reflet(T, pt((0, 0, -107), *TR), .040, (2.6, 2.0, 3.0), .95)
    etincelles(T, 34, f, .9, (.85, .30, 1), 6, 60, 1.2, .005, .04, 2.0, .3)
    fini(T, "I141")


def i142():
    """Hydre vorace : hache double, trois tetes d'hydre rouge devant ses tranchants."""
    base_()
    ecaille_("hydre", (.300, .022, .018), .30, .30, 2.8, bump=.5)
    mk("chair", (.300, .035, .040), .4, lo=.25, hi=1.9, edge=.8)
    lueur_("oeil_", (1.0, .72, .12), 2.0)
    lueur_("rouge", (1.0, .12, .05), 2.0)
    o = []
    for s in (1, -1):                                       # le double tranchant
        out = [(8, 34), (20, 42), (34, 62), (48, 46), (57, 24), (58, 2), (50, -20), (36, -38), (22, -16), (8, -6)]
        k = plat(out, 3.6, "acier", (), .34, .6, 24000, .4, .5, y=5, fil=(5.0, "clair"))
        k.append(trx([(16, 34), (32, 40), (44, 22), (44, 4), (32, -16), (16, -6)], [.3, 1.0, 1.1, 1.1, 1.0, .3], "rouge", 1.2, 50))
        o += k if s > 0 else retourne(k)
    CORNE = ((-3, 6, 12), (-13, 10, 20), (-24, 10, 30))
    for s, a, x, z, e in ((1, 16, 13, 12, .98), (-1, 16, -13, 12, .98)):
        k = bete(40, "hydre", cou=((0, 0, 0), (-10, 0, -3), (-18, 1, -12)), rc=(9.5, 9.5, 9), crocs=9, faces=22000, pas=.72, crete=4, cornes=CORNE, seed=3 + s, front=1.2)
        tr(k, ((0, 0, 0), (0, 0, -20), e))
        if s < 0:
            retourne(k)
        o += tr(k, ((0, 0, 0), (0, -a * s, 0), 1), ((x, -9, z), (0, 0, 0), 1))
    k = bete(36, "hydre", cou=((0, 0, 0), (-10, 0, -2), (-26, 0, 2), (-40, 0, 4)), rc=(9.5, 10, 9.5, 9), crocs=9, faces=26000, pas=.72, crete=7, cornes=CORNE, seed=8, front=1.2)
    o += tr(k, ((0, 0, 0), (0, 0, -14), 1.0), ((0, 0, 0), (0, -58, 0), 1), ((1, -7, 47), (0, 0, 0), 1))
    o.append(fonte([box((0, 0, 14), (9, 8, 20), 3)], "fer", .6, 6000, rug=.7))
    o.append(H.limb([(0, 0, 0), (0, 0, -40), (0, 0, -92)], [5.4, 4.8, 5.0], "bois_", 16, 60, .5))
    o.append(manche(-88, -40, 5.5, "cuir_n", 130, .72, .15))
    for z in (-10, -38, -90):
        o.append(bague(z, 7.0, 2.2, "or_"))
    o.append(lathe([(.01, -108), (3, -102), (7.0, -96), (5.0, -90)], 8, M["or_"], smooth=False))
    TR = (((0, 0, -2), (0, 0, 0), 1), ((0, 0, 0), (6, 0, 8), 1), ((3, 0, -5), (0, 24, 0), .66))
    tr(o, *TR)
    vue(55, 32)
    lumiere((1, .94, .88), 3.8, (1, .14, .08), 9, (1, .70, .45), 8, (.125, .095, .105))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.95, .12, .06), 142, 1.0, (0, .15), .8, "spirale", 1.2, ombre=(.46, .16, .22))
    halo(T, (.05, .2), .70, (.85, .07, .04), .50, 1.6)
    sujet(T, im, (2.1, .50, .30), (2.1, 1.2, .75), 1.60, .95, 1.3)
    etincelles(T, 36, (.05, .1), 1.0, (1, .30, .10), 6, 90, 1.0, .005, .04, 2.0, .3)
    reflet(T, pt((57, 5, 20), *TR), .035, (2.8, 2.3, 2.0), .85)
    reflet(T, pt((-57, 5, 20), *TR), .035, (2.8, 2.3, 2.0), .85)
    fini(T, "I142")


def i143():
    """Hydre titanesque : un colosse de pierre verte, trois gueules, du lierre et des braises vertes."""
    base_()
    roche("pierre", (.062, .078, .062), .50)
    roche("pierre_c", (.250, .250, .190), .10)
    lueur_("oeil_", (.55, 1.0, .20), 2.0)
    lave("chair", (.020, .040, .018), (.35, 1.0, .10), .09, .10, 8, .8, 0, 1.0, .9, .5)
    G = []
    for s, (rz, ry), p, e, cou, sd in ((1, (-46, -4), (4, -26, 6), 1.30, ((0, 0, 0), (-12, 0, 0), (-22, 0, -14), (-24, 0, -34), (-20, 0, -58)), 1),
                                       (-1, (-24, -16), (-20, 8, 28), .92, ((0, 0, 0), (-12, 0, -2), (-22, 0, -16), (-18, 0, -40), (-6, 0, -70)), 2),
                                       (1, (-20, -20), (28, 10, 34), .86, ((0, 0, 0), (-12, 0, -2), (-22, 0, -16), (-20, 0, -40), (-10, 0, -78)), 3)):
        k = bete(38 if sd == 1 else 46, "pierre", "pierre_c", cou=cou, rc=(10, 11, 13, 15, 18), crocs=9, faces=36000, pas=.80, crete=9, corne="pierre_c", cornes=((-2, 6, 12), (-14, 10, 20), (-27, 10, 17)), langue_=False, seed=sd * 5, front=1.4, ec=1.35)
        tr(k, ((0, 0, 0), (0, 0, rz), e))
        if s < 0:
            retourne(k)
        tr(k, ((0, 0, 0), (0, s * ry, 0), 1), (p, (0, 0, 0), 1))
        G.append(k)
    b = [place(rock(70 + i, (40, 34, 30), 16, 4, .55, .92, .02, .05, M["pierre"]), (x, y, z), (0, 0, i * 50)) for i, (x, y, z) in enumerate(((-34, 0, -58), (0, -18, -62), (34, 0, -60), (-12, 14, -50), (18, 16, -50)))]
    TR = (((0, 0, 2), (0, 0, 0), .86),)
    tr(sum(G, []) + b, *TR)
    vue(56, 38, -5, 0, (0, 0, 0))
    lumiere((1, .96, .86), 3.8, (.35, 1, .28), 6, (.70, 1, .75), 8, (.055, .075, .062))
    ar, av = photo(G[1] + G[2], 56), photo(G[0] + b, 72)
    T = Toile()
    decor(T, (.38, .80, .28), 143, 1.0, (.05, .3), .8, "vague", ombre=(.20, .44, .42))
    rayons(T, (.0, .9), (.45, .95, .38), .55, 4, 5, 1.5)
    sujet(T, ar, (.6, 1.3, .4), (.9, 1.6, .9), 1.20, .7, 1.5)
    fumee(T, sstep(.15, -.75, Y + .15 * bruit(X * 2, Y * 2, 3, 8)) * .62, (.010, .026, .014), (.16, .32, .14), 7, 1.9, (-.2, 1), .60)
    sujet(T, av, (.7, 1.5, .45), (1.2, 1.8, 1.0), 1.55, .95, 1.7)
    fumee(T, sstep(-.50, -1.0, Y + .12 * bruit(X * 2, Y * 2, 3, 4)) * .95, (.008, .022, .012), (.20, .42, .18), 5, 2.2, (-.2, 1), .85)
    for k, kk in ((G[0], 1.0), (G[1], .8), (G[2], .8)):
        for q in k:
            if q.data.materials and q.data.materials[0] == M["oeil_"]:
                c = getV(q).mean(0)
                if c[1] < getV(k[0]).mean(0)[1] - 0 or k is not G[0]:
                    halo(T, proj([c])[0], .06 * kk, (.9, 2.4, .35), .8 * kk, 1.4)
    etincelles(T, 30, (0, 0), 1.1, (.5, 1, .25), 5, 90, .9, .005, .03, 1.8)
    fini(T, "I143")


def i144():
    """Brise-pas : hallebarde, un rotor de lames tourne sous le fer."""
    base_()
    acier("bleui", (.075, .150, .200), .24, .28, 2.9, bump=.4, edge=2.5)
    lueur_("turq", (.16, .95, .90), 1.8)
    gemme("aigue", (.01, .16, .18), (.08, .85, .80), (.80, 1, .98), 2.2, .06, .05, .5)
    fer = [(-5, 30), (-12, 40), (-8, 52), (-11, 62), (0, 100), (11, 62), (8, 52), (12, 40), (5, 30)]
    o = plat(fer, 4.2, "bleui", (), .55, .5, 16000, .4, .4, lis=0, fil=(3.6, "clair"))
    o.append(trx([(0, 38), (0, 60), (0, 82)], [.4, 1.3, .2], "turq", -4.2, 20))
    k = []
    for i in range(5):                                      # le rotor : cinq faux
        L, P, N, a, b = lamx([(9, 2), (24, 7), (40, 4), (53, -11)], [3.8, 5.0, 5.4, 4.0, .1], [4.4, 6.4, 7.4, 5.4, .1], [2.2, 2.0, 1.4, .1], "clair", 44, True, ((.55, -1, .20, .03),))
        q = [L, filx(P, N, a, .8, "turq", .10, .98)]
        k += pose(q, (0, 0, 0), (0, i * 72, 0))
        k.append(place(H.blob((0, 0, 0), (2.4, 3.0, 2.4), "or_", sub=3), (math.cos(i * 1.2566 + .6) * 11, -3.4, math.sin(i * 1.2566 + .6) * 11)))
    k.append(place(lathe([(5, -4.6), (13, -4.2), (15.4, -2), (15.4, 2), (13, 4.2), (5, 4.6)], 48, M["bleui"], cap=False), (0, 0, 0), (90, 0, 0)))
    a = np.linspace(0, 2 * PI, 60)
    k.append(tu(np.stack([np.cos(a) * 14.6, 0 * a - 3.6, np.sin(a) * 14.6], 1), 1.1, 8, "or_"))
    k += serti((0, -5.4, 0), 6.4, "aigue", "or_", griffes=5)
    tr(k, ((0, 0, 0), (0, 0, -16), 1), ((0, -7, 8), (0, 22, 0), 1.0))
    o.append(fonte([br([(0, 34), (0, 10)], [6.0, 6.6], plat=.95), (br([(-1, 26), (-11, 31), (-19, 26)], [3.2, 2.4, .3]), 2), (br([(1, 26), (11, 31), (19, 26)], [3.2, 2.4, .3]), 2)], "bleui", .5, 8000))
    o.append(H.limb([(0, 0, 10), (0, 0, -40), (0, 0, -104)], [4.8, 4.5, 4.4], "bois_", 16, 60, .4))
    for z in (-20, -26, -66, -98):
        o.append(bague(z, 6.0, 2.0, "or_" if z in (-20, -66) else "bleui"))
    o.append(manche(-62, -30, 5.0, "cuir_n", 90, .8, .15))
    o.append(cone((0, 0, -104), (0, 0, -1), 14, 4.0, "bleui"))
    o += k
    TR = (((0, 0, -8), (0, 0, 0), 1), ((0, 0, 0), (-5, 0, 0), 1), ((3, 0, 3), (0, 42, 0), .74))
    tr(o, *TR)
    vue(55, 30)
    lumiere((1, .96, .92), 3.7, (.16, .90, .88), 9, (.70, .90, 1), 8, (.085, .115, .13))
    im = photo(o, 64)
    T = Toile()
    decor(T, (.16, .70, .72), 144, .95, (.05, .05), .8, "spirale", 2.2, ombre=(.20, .34, .52))
    c = pt((0, -7, 8), *TR)
    halo(T, c, .62, (.06, .55, .55), .55, 1.6)
    for i in range(5):                                      # le vol des lames
        e = i * 72 - 40
        arc(T, c, .74, e + 62, e, .15, (.25, 1, .92), .96, 0, 3 + i, .62, .7, .55)
    sujet(T, im, (.7, 1.8, 1.8), (1.2, 1.7, 2.1), 1.55, .95, 1.1)
    halo(T, c, .14, (.5, 1.9, 1.8), .5, 1.5)
    reflet(T, pt((0, 0, 97), *TR), .042, (2.0, 2.8, 2.9), .95)
    etincelles(T, 34, c, .95, (.3, 1, .9), 7, None, .7, .005, .05, 1.9, .5)
    fini(T, "I144")


def i145():
    """Ciel fendu : l'epee tombe droit et ouvre un nuage d'or en deux."""
    base_()
    acier("ciel_", (.420, .450, .520), .18, .36, 1.8, bump=.2, edge=2.0)
    lueur_("lumiere", (1.0, .80, .38), 1.6)
    gemme("azur_", (.01, .06, .34), (.12, .45, 1), (.80, .95, 1), 2.2, .06, .05, .5)
    L, P, N, a, b = lamx([(0, 6), (0, -34), (0, -70), (0, -102)], [8.4, 7.4, 7.8, 6.4, .1], [8.4, 7.4, 7.8, 6.4, .1], [2.8, 2.5, 1.9, .1], "ciel_", 80, True)
    o = [L]
    o.append(trx([(0, -4), (0, -40), (0, -86)], [1.4, 1.2, .2], "lumiere", -2.2, 40))
    for s in (1, -1):                                       # garde en ailes
        for i in range(4):
            e = math.radians(62 - i * 20)
            d = np.array((s * math.sin(e), math.cos(e) * .9))
            l = 32 - i * 5.0
            p = np.array((s * (4 + i * .8), 7 - i * 1.6))
            q = lamx([tuple(p), tuple(p + d * l * .5 + (0, -1.5)), tuple(p + d * l)], [1.6, 3.0, 2.6, .1], [1.6, 2.6, 2.0, .1], [1.3, 1.0, .1], "or_", 26, False)[0]
            o.append(place(q, (0, -i * 1.1, 0)))
    o.append(fonte([ell((0, 0, 6), (6.6, 5.4, 6.8)), (br([(0, 3), (0, -11)], [5, .5]), 2)], "or_", .45, 6000, rug=.2))
    o += serti((0, -5.0, 6), 4.3, "azur_", "or_", griffes=4)
    o += [place(q, (0, 0, 0), (0, 180, 0)) for q in poignee(-40, -13, 3.7, "cuir_b", "or_", "pointe")]
    TR = (((0, 0, 28), (0, 0, 0), 1), ((0, 0, 0), (-9, 0, -14), 1), ((-3, 0, 5), (0, 27, 0), .80))
    tr(o, *TR)
    vue(55, 30)
    lumiere((1, .96, .88), 3.7, (1, .72, .30), 8, (.55, .78, 1), 8, (.115, .125, .155))
    im = photo(o, 64)
    T = Toile()
    fond(T, (.012, .030, .075), (.040, .110, .240), (.25, .40, .62), (0, .55), 1.1, 1.0, 145, (20,), 1, brosse=7)
    p0, p1 = pt((0, 0, 20), *TR), pt((0, 0, -100), *TR)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    n_ = np.array((-d[1], d[0]))
    u, w = (X - p1[0]) * d[0] + (Y - p1[1]) * d[1], (X - p1[0]) * n_[0] + (Y - p1[1]) * n_[1]
    rayons(T, p1, (1.7, 1.0, .32), 1.3, 5, 6, 1.4)
    halo(T, p1, .60, (1.5, .85, .24), .9, 1.5)
    OR_ = [(0, (.050, .034, .11)), (.22, (.12, .066, .16)), (.44, (.38, .16, .15)), (.66, (.95, .46, .17)), (.86, (1.6, 1.02, .42)), (1, (2.3, 1.95, 1.25))]
    g = np.random.default_rng(6)
    for k, (yy, rr) in enumerate(((.02, .24), (-.28, .30), (-.62, .34), (-.95, .36))):
        L_ = []
        for i in range(6):
            x = -1.15 + i * .47 + (k % 2) * .22
            c = np.array((x, yy + .22 * abs(x) ** 1.5 + g.normal() * .05))
            q = rr * g.uniform(.75, 1.15)
            e_, f_ = (c - p1) @ d, (c - p1) @ n_
            m_ = q * 1.05 + .05 + .22 * np.clip(-e_ * .9 + .10, 0, 1.2)         # la breche s'evase vers le haut
            if abs(f_) < m_:
                c = c + n_ * ((m_ if f_ >= 0 else -m_) - f_)
            L_.append((c[0], c[1], q))
        g.shuffle(L_)
        nuee(T, L_, OR_, 6 + k, (-.35, .85), plus=-.10 - .05 * (3 - k) + .30 * np.exp(-(np.abs(w) / .24)))
    T.ajoute(np.exp(-(w / (.055 + .15 * np.clip(-u, 0, 1))) ** 2) * sstep(.55, -.1, u) * .75, (1.7, 1.1, .45))
    sujet(T, im, (2.0, 1.5, .8), (1.2, 1.6, 2.2), 1.45, .75, 1.1)
    halo(T, p1, .16, (2.6, 1.9, .9), 1.0, 1.4)
    reflet(T, p1, .06, (2.8, 2.4, 1.6), 1.0)
    nuee(T, [(p1[0] - .30, p1[1] - .36, .26), (p1[0] + .36, p1[1] - .40, .28), (p1[0] + .03, p1[1] - .43, .27)], OR_, 9, (-.1, 1), plus=.02)
    etincelles(T, 40, p1, 1.0, (1, .75, .30), 6, 90, 1.1, .005, .05, 2.2)
    fini(T, "I145")


def i146():
    """Eclipse : deux lames en croissant enserrent un soleil noir."""
    base_()
    acier("blanc_", (.480, .400, .280), .20, .34, 1.8, bump=.25, edge=2.0)
    acier("nuit_", (.028, .024, .044), .26, .28, 4.0, bump=.4, edge=2.8)
    lueur_("couronne", (1.0, .50, .10), 2.0)
    o = []
    for i, (m, y) in enumerate((("blanc_", -7), ("nuit_", -4))):
        A = np.radians(np.linspace(-108, 96, 9))
        R = np.array([44, 45, 46, 47, 48, 50, 53, 58, 66])
        ch = [(math.cos(q) * r - 5, math.sin(q) * r) for q, r in zip(A, R)]
        L, P, N, a, b = lamx(ch, [3.4, 7.0, 10.0, 11.0, 9.0, .1], [2.6, 4.0, 5.0, 5.0, 4.0, .1], [3.0, 2.7, 2.0, .1], m, 90, False, ((.52, 1, .18, .02), (.62, 1, .22, .02), (.72, 1, .18, .018)))
        k = [L, filx(P, N, a, 1.0, "couronne", .06, .99)]
        c, d = np.array((P[0][0], P[0][1])), P[0] - P[3]
        h = [fonte([br([(-9, 3), (0, -1), (9, 3)], [.6, 2.8, .6], plat=.9)], "or_", .45, 3000, rug=.15)] + poignee(-24, -1, 3.2, "cuir_n", "or_")
        g = math.degrees(math.atan2(-d[0], -d[1]))
        k += pose(h, (c[0], 0, c[1]), (0, g, 0))
        o += pose(k, (0, y, 0), (0, i * 180, 0))
    TR = (((0, 0, 0), (0, -28, 0), 1), ((0, 0, 0), (0, 0, 0), .75))
    tr(o, *TR)
    vue(55, 30)
    lumiere((1, .92, .78), 3.7, (1, .52, .16), 9, (.62, .60, 1), 9, (.10, .09, .13))
    im = photo(o, 64)
    T = Toile()
    decor(T, (.95, .42, .10), 146, .8, (0, 0), .8, "rayons", ombre=(.34, .26, .60))
    q, an = np.hypot(X, Y), np.arctan2(Y, X)
    n1 = bruit(np.cos(an) * 3.2, np.sin(an) * 3.2, 4, 5, z=q * .8)
    n2 = bruit(np.cos(an) * 9, np.sin(an) * 9, 4, 8, z=q * .5)
    co = np.exp(-np.maximum(q - .43, 0) / (.10 + .12 * np.clip(n1 + .15, 0, 1)))
    T.ajoute(rampe(np.clip(co * (.72 + .8 * n2 + .3 * n1), 0, 1), [(0, (0, 0, 0)), (.25, (.16, .030, .006)), (.55, (.80, .20, .02)), (.8, (1.9, .85, .16)), (1, (2.8, 2.0, 1.0))]) * sstep(.41, .45, q)[..., None])
    L_ = []
    g = np.random.default_rng(4)
    for i in range(22):                                     # protuberances
        a = i * 2 * PI / 22 + g.normal() * .08
        u, w = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        l = g.uniform(.16, .40)
        L_.append(([u * .41, u * (.43 + l * .4) + w * l * .12, u * (.43 + l * .75) + w * l * .4, u * (.43 + l) + w * l * .75], [.05, .045, .022, .003]))
    feu(T, L_, FEU, 6, .05, .9, 3, .5, .2, .85)
    T.couvre(np.array((.004, .003, .006)) + np.array((.05, .025, .02)) * np.clip(.5 + bruit(X * 4, Y * 4, 4, 3) * 1.4, 0, 1)[..., None] * (q / .43)[..., None] ** 3, sstep(.440, .425, q))
    T.ajoute(np.exp(-((q - .435) / .010) ** 2) * 1.6, (2.0, 1.2, .45))
    sujet(T, im, (2.3, 1.1, .35), (1.2, 1.1, 2.1), 1.55, .95, 1.1)
    e = np.array((math.cos(.75), math.sin(.75))) * .435     # l'anneau de diamant
    halo(T, e, .075, (2.8, 2.1, 1.1), .8, 1.8)
    reflet(T, e, .042, (3, 2.7, 2.0), .9)
    etincelles(T, 34, (0, 0), 1.1, FEU, 3, None, .7, .005, .04, 2.0, .5)
    fini(T, "I146")


def i147():
    """Lance de Chojin : un dragon bleu s'enroule sous un fer d'or."""
    base_()
    ecaille_("dragon", (.020, .105, .330), .26, .45, 3.2, bump=.4)
    mk("chair", (.300, .050, .050), .4, lo=.25, hi=1.9, edge=.8)
    lueur_("oeil_", (1.0, .78, .20), 2.0)
    lueur_("azur_v", (.20, .62, 1.0), 1.8)
    fer = [(-5, 26), (-9, 34), (-21, 36), (-15, 46), (-14, 60), (0, 104), (14, 60), (15, 46), (21, 36), (9, 34), (5, 26)]
    o = [plat(fer, 4.6, "or_", [[(-3, 48), (-4, 58), (0, 70), (4, 58), (3, 48)]], .52, .5, 20000, .5, .35, lis=0)]
    o.append(H.blob((0, 0, 57), (3.4, 2.2, 8.5), "azur_v", sub=3))
    o.append(H.limb([(0, 0, 30), (0, 0, -40), (0, 0, -120)], [4.0, 4.0, 4.0], "bois_", 16, 60, .3))
    for z in (24, 18, -92):
        o.append(bague(z, 6.0, 2.2, "or_"))
    t = np.linspace(0, 1, 220)
    a = 2.45 + t * 2 * PI * 2.6
    R = np.interp(t, [0, .06, .2, 1], [15.5, 13.5, 11.8, 6.0])
    P = np.stack([np.cos(a) * R, np.sin(a) * R, 8 - 104 * t ** .95], 1)
    o += corps(P, [8.0, 7.6, 7.2, 6.4, 5.0, 3.2, .4], "dragon", 24, 1.0, "or_", 24)
    k = bete(34, "dragon", cou=((0, 0, 0), (-9, 0, -4), (-14, 2, -13)), rc=(9.5, 9.6, 9.4), crocs=7, faces=26000, pas=.6, cornes=((-2, 5, 12), (-14, 7, 20), (-30, 9, 22)), rcorne=2.8, corne="or_", seed=4, front=1.2, museau=1.05)
    for s in (1, -1):                                       # moustaches et criniere
        k.append(tu([(33, s * 4, 3), (40, s * 9, 6), (48, s * 11, 2), (54, s * 9, 7)], [1.1, .9, .7, .1], 7, "or_", 24))
        for i in range(4):
            k.append(cone((-3 - i * 3, s * (8.4 - i * .4), 6 - i * 4.0), (-1, s * .45, .15 - i * .18), 15 - i, 2.0, "azur_v" if i % 2 else "or_", (0, 0, .25)))
    tr(k, ((0, 0, 0), (0, 0, -16), .92), ((0, 0, 0), (0, -26, 0), 1), ((-3, -13, 14), (0, 0, 0), 1))
    o += k
    TR = (((0, 0, 4), (0, 0, 0), 1), ((0, 0, 0), (-4, 0, 0), 1), ((-6, 0, -8), (0, 36, 0), .84))
    tr(o, *TR)
    vue(55, 30)
    lumiere((1, .95, .86), 3.8, (.22, .56, 1), 9, (1, .76, .36), 8, (.085, .10, .155))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.16, .42, .98), 147, .95, (.1, .15), .8, (50,), ombre=(.20, .28, .66))
    c = pt((0, 0, 62), *TR)
    halo(T, c, .50, (.85, .50, .12), .45, 1.5)
    rayons(T, c, (1.0, .65, .20), .45, 4, 5, .9)
    fumee(T, sstep(.55, 1.05, np.hypot(X, Y) + .2 * bruit(X * 2, Y * 2, 3, 4)) * .75, (.006, .010, .030), (.045, .095, .24), 6, 1.6, (-.4, .8), .65)
    sujet(T, im, (.8, 1.4, 2.6), (2.1, 1.6, .9), 1.60, .95, 1.2)
    e = proj(place_pts(np.array([(15., -8, 7.2)]), ((0, 0, 0), (0, 0, -16), .92), ((0, 0, 0), (0, -26, 0), 1), ((-3, -13, 14), (0, 0, 0), 1), *TR))[0]
    halo(T, e, .045, (2.6, 1.8, .5), .95, 1.3)
    reflet(T, pt((0, 0, 101), *TR), .045, (2.9, 2.5, 1.6), 1.0)
    etincelles(T, 26, c, .9, (1, .75, .3), 6, None, .7, .005, .04, 1.8, .3)
    fini(T, "I147")


def i148():
    """Plaque experimentale : plastron de cuivre, bobines rouges sous tension."""
    base_()
    mk("cuivre", (.420, .165, .070), .30, 1.0, lo=.20, hi=2.1, edge=1.9, cool=.15, ao=9, scale=.07, cavity=.96, bump=.45)
    mk("patine", (.090, .130, .115), .5, .6, lo=.28, hi=2.2, edge=1.8, ao=9, cavity=.95, bump=.5)
    lueur_("fil_r", (1.0, .035, .015), 1.05)
    gemme("noyau", (.30, .01, .0), (1, .10, .03), (1, .72, .45), 2.6, .06, .05, .5)
    v = Vol((-50, -26, -46), (50, 24, 50), .72)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    g = v.new()
    g.add(ell((0, 0, 14), (25, 16, 27)))
    g.add(ell((0, 0, -20), (19.5, 13, 24)), 8)
    g.add(mir(limb([(8, 1, 34), (20, 1, 31)], [8, 9])), 6)
    D = (g.D + bruit_v(v, 7, .5, 4)).astype(np.float32)
    a = np.abs(Xv)
    cou = np.sqrt(Xv ** 2 + (Zv - 47) ** 2) - 15
    emm = np.sqrt((a - 36) ** 2 + ((Zv - 13) * .8) ** 2) - 14.5
    R = np.maximum(np.maximum(-cou, -emm), np.maximum(-34 - Zv - .12 * a, Zv - 44))
    o = [plaque(v, D, -1.6, .6, R, "patine", 14000)]
    for s in (1, -1):                                       # pectoraux et cotes de cuivre boulonnees
        q = np.maximum(np.maximum(R + 2.6, 1.3 - s * Xv), 1 + .22 * a - Zv)
        o.append(plaque(v, D - 1.6 * np.clip(-q / 7, 0, 1), .2, 2.8, q, "cuivre", 9000, 1.2))
        for i in range(3):
            z1 = -2 - i * 10.4
            q = np.maximum(np.maximum(R + 2.0, 6.0 - s * Xv), np.maximum(Zv - (z1 + .22 * a - 1.0), z1 - 9.2 + .22 * a - Zv))
            o.append(plaque(v, D - 1.0 * np.clip(-q / 5, 0, 1), .2, 2.0, q, "cuivre", 4000, 1.0))
        for x, z in ((8, 31), (17, 26), (22.5, 18), (20.5, 7.5), (11, 4.6), (20, -4), (17.5, -14), (15.5, -24)):
            P = v.onto(D, [(s * x, 0, z)], (0, -1, 0), 3.2)[0]
            o.append(H.blob(tuple(P), (1.6, 1.2, 1.6), "fer", sub=2))
    o.append(v.mesh(bead(g.D - 1.8, B(v, cou), 2.3).astype(np.float32), M["fer"], 5000))
    o.append(filet(v, g.D, 1.4, -34 - Zv - .12 * a + 1.8, 1.8, "fer", 5000))
    # le reacteur : anneau bobine, coeur rouge
    c = v.onto(g.D, [(0, 0, 15)], (0, -1, 0), 2.0)[0]
    k = [lathe([(.01, -3), (15, -2), (15.6, 1), (14, 3.4), (8.6, 3.8), (8.2, 1.0), (.01, .6)], 56, M["fer"])]
    for i in range(16):
        q = i * 2 * PI / 16
        t = np.linspace(0, 2 * PI, 17)
        r = 11.4 + np.cos(t) * 3.4
        k.append(tu(np.stack([np.cos(q) * r, np.sin(q) * r, 3.0 + np.sin(t) * 3.0], 1), 1.0, 7, "fil_r" if i % 2 else "cuivre"))
    k.append(lathe([(.01, 0), (7.2, .5), (6.6, 4.0), (3.8, 6.6), (.01, 7.4)], 8, M["noyau"], smooth=False))
    k.append(tore(7.6, 1.2, "or_", (0, 0, 4.0), (0, 0, 0)))
    o += pose(k, tuple(c), (84, 0, 0))
    for s in (1, -1):                                       # tuyaux et bobines d'epaule
        P = v.onto(g.D, [(s * x, 0, z) for x, z in ((14, 8), (19, -2), (18.5, -14), (14, -26))], (0, -1, 0), 4.6)
        o.append(tu(P, 1.9, 10, "cuivre", 40))
        o.append(tu(P, [2.7, 1.9, 1.9, 1.9, 1.9, 1.9, 2.7], 10, "fer", 9))
        d = (s * .55, -.12, .85)
        p = np.array((s * 25, 0, 33))
        b = [lathe([(.01, -4), (10, -3), (11, 0), (9.4, 2.6), (5.0, 3.0), (4.4, 18), (6.6, 19.5), (6.6, 21.5), (3, 23), (.01, 23)], 36, M["fer"]), bobine(6.0, 14, 6, 1.35, "fil_r"), bobine(6.0, 14, 6, 1.1, "cuivre")]
        place(b[2], (0, 0, 1.25))
        pose(b[1:], (0, 0, 3.6))
        b.append(H.blob((0, 0, 26), 5.4, "cuivre", sub=4))
        b.append(tore(5.5, 1.0, "fil_r", (0, 0, 26), (0, 0, 0)))
        o += oriente(b, d, p)
    TR = (((0, 0, -11), (0, 0, 0), .84), ((0, 0, 0), (5, 0, -22), 1), ((0, 0, 0), (0, -4, 0), 1))
    tr(o, *TR)
    vue(54, 32, 4)
    lumiere((1, .94, .86), 3.6, (1, .16, .08), 8, (1, .66, .42), 8, (.115, .10, .11))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.95, .22, .10), 148, 1.0, (0, .1), .8, "vague", ombre=(.20, .36, .38))
    e = [pt(tuple(np.array((s * 25, 0, 33)) + 28 * np.array((s * .55, -.12, .85)) / np.linalg.norm((.55, .12, .85))), *TR) for s in (1, -1)]
    f = pt(tuple(c + (0, -6, 0)), *TR)
    for q in e:
        halo(T, q, .30, (1.0, .08, .04), .55, 1.5)
    sujet(T, im, (1.8, .40, .22), (1.5, 1.2, 1.2), 1.40, .95, 1.4)
    CR = (1, .16, .08)
    foudre(T, e[0], e[1], CR, .012, 5, 4, .13, .85, (1, .82, .70))
    foudre(T, e[0], e[1] + (.02, .02), CR, .007, 8, 2, .22, .7, (1, .82, .70))
    foudre(T, e[0], e[0] + (.26, .06), CR, .007, 11, 2, .2, .7, (1, .82, .70))
    foudre(T, e[1], e[1] + (-.26, .02), CR, .007, 14, 2, .2, .7, (1, .82, .70))
    halo(T, f, .17, (1.8, .16, .05), .60, 1.5)
    halo(T, f, .06, (2.8, 1.5, .9), .8, 1.3)
    etincelles(T, 30, (0, .55), .8, (1, .30, .12), 6, None, .7, .005, .05, 2.0)
    fini(T, "I148")


def i149():
    """Brise-coque : une ancre de fer creve la coque, la mer s'engouffre."""
    base_()
    acier("rouille", (.115, .098, .092), .42, .26, 2.8, bump=.8, edge=2.4, ao=10)
    mk("planche", (.190, .088, .040), .6, lo=.24, hi=2.2, edge=1.8, streak=(.12, 1, 1), bump=.9, scale=.10, cavity=.98, ao=12)
    mk("coeur_b", (.420, .240, .110), .7, lo=.4, hi=1.7, edge=1.4, streak=(.12, 1, 1), bump=.9, scale=.12)
    g = np.random.default_rng(5)
    pl = []
    for i in range(8):                                      # la coque : bordes crevees
        z0 = -72 + i * 18.4
        zc = z0 + 9
        tr_ = 44 * math.sqrt(max(0, 1 - (zc / 62) ** 2))
        for s in (1, -1):
            x0 = tr_ + g.uniform(-3, 6)
            j_ = [x0 + g.uniform(-13, 5) * (k_ % 2) for k_ in range(6)]
            pts = [(s * 96, z0 + .5), (s * 96, z0 + 17.6)] + [(s * j_[k_], z0 + 17.6 - k_ * 3.4) for k_ in range(6)]
            k = plat(pts, 2.6, "planche", (), 1.2, .9, 7000, 1.4, .8, lis=0, seed=i)
            V_ = getV(k)
            V_[:, 1] += -np.exp(-np.maximum(np.abs(V_[:, 0]) - tr_, 0) / 16) * g.uniform(3, 12) + .0012 * V_[:, 0] ** 2
            setV(k, V_)
            pl.append(k)
            for x in (70, 84):
                pl.append(H.blob((s * x, -4.0 + .0012 * x * x, zc), 1.9, "rouille", sub=2))
    pose(pl, (0, 26, 0), (0, 14, 0))
    o = [H.limb([(0, 0, 40), (0, 0, 0), (0, 0, -40)], [4.6, 5.4, 7.0], "rouille", 8, 30, .7)]
    arm = fonte([br([(0, -47), (18, -44), (33, -31), (42, -13)], [8.6, 7.0, 5.4, 3.6], plat=.85, n=34), (br([(0, -47), (-18, -44), (-33, -31), (-42, -13)], [8.6, 7.0, 5.4, 3.6], plat=.85, n=34), 2), (br([(0, -44), (0, -58)], [7.6, .8], plat=.8), 3)], "rouille", .7, 16000, rug=1.1, ech=4)
    o.append(arm)
    for s in (1, -1):                                       # pattes de l'ancre
        k = plat([(26, -22), (45, -34), (55, -14), (50, 10), (40, -6), (26, -10)], 3.6, "acier", (), .6, .5, 7000, 1.0, .9, lis=0, fil=(3.0, "clair"))
        pose(k, (0, -2, 0))
        o += k if s > 0 else retourne(k)
    o.append(place(H.limb([(0, 0, -31), (0, 0, 0), (0, 0, 31)], [3.4, 5.6, 3.4], "bois_", 14, 24, .5), (0, 0, 30), (0, 90, 0)))
    for x in (-31, -8, 8, 31):
        o.append(place(place(bague(0, 6.0 if abs(x) < 10 else 4.8, 2.4, "rouille"), (0, 0, 0), (0, 90, 0)), (x, 0, 30)))
    o.append(tore(9.5, 2.5, "rouille", (0, 0, 51)))
    o += chaine([(1, -4, 58), (10, -8, 66), (24, -4, 70), (40, 4, 78), (60, 10, 94)], 5.2, 2.0, "rouille", 3)
    TR = (((0, 0, -4), (0, 0, 0), 1), ((0, 0, 0), (0, 0, -16), 1), ((-2, -10, 3), (0, 27, 0), .84))
    tr(o, *TR)
    ec = []
    for i in range(26):                                     # echardes
        a = g.uniform(0, 2 * PI)
        q = g.uniform(30, 58)
        d = np.array((math.cos(a), -.5, math.sin(a))) + g.normal(size=3) * .25
        l = g.uniform(8, 20)
        ec.append(tu([d * q, d * q + d * l * .5, d * q + d * l], [.2, g.uniform(.9, 2.0), .1], 5, "coeur_b", 7, False))
    vue(56, 36)
    lumiere((1, .95, .86), 3.8, (.20, .80, .90), 8, (1, .74, .46), 6, (.10, .12, .135))
    ip, im = photo(pl, 48), photo(o + ec, 64)
    T = Toile()
    decor(T, (.10, .70, .78), 149, 1.6, (0, 0), .75, "vague", ombre=(.10, .40, .55), bas=.2)
    EAU = [(0, (.003, .05, .07)), (.3, (.02, .22, .28)), (.6, (.12, .70, .80)), (.85, (.60, 1.4, 1.5)), (1, (1.5, 2.2, 2.3))]
    halo(T, (0, 0), .62, (.12, .85, .95), .9, 1.8)
    L_ = []
    for i in range(20):
        a = math.radians(i * 18 + g.normal() * 5)
        n_, t_ = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        l = g.uniform(.35, .65)
        L_.append(([n_ * .15, n_ * (.2 + l * .5) + t_ * .06, n_ * (.2 + l) + t_ * .16], [.09, .085, .006]))
    feu(T, L_, EAU, 5, .08, .8, 3, .3, .5, .85)
    sujet(T, ip, (.4, 1.5, 1.7), (1.3, .9, .5), 1.15, .9, 1.5)
    L_ = [([l[0][0] * 1.9, l[0][1] * 1.35, l[0][2] * 1.32], [.03, .045, .004]) for l in L_[::2]]
    feu(T, L_, EAU, 9, .06, .95, 4, .3, .2, .75)
    sujet(T, im, (.6, 1.7, 1.9), (2.0, 1.4, .8), 1.60, 1.0, 1.3)
    for i in range(46):
        a, q = g.uniform(0, 2 * PI), g.uniform(.45, 1.05)
        halo(T, (math.cos(a) * q, math.sin(a) * q), g.uniform(.006, .018), (1.0, 2.1, 2.3), .95, 2.4)
    fini(T, "I149")


def i150():
    """Lame-scie de Cindrefer : une tronconneuse a vapeur, des dents partout, un souffle vert."""
    base_()
    acier("fonte_", (.075, .082, .080), .40, .26, 2.9, bump=.6, edge=2.4, ao=10)
    mk("cuivre", (.360, .150, .062), .32, 1.0, lo=.20, hi=2.2, edge=1.9, cool=.15, ao=9, scale=.07, cavity=.96, bump=.45)
    lueur_("vert_", (.35, 1.0, .12), 1.9)
    gemme("cuve", (.02, .16, .01), (.30, 1.0, .08), (.85, 1, .55), 2.4, .06, .05, .6)
    bar = [(-9.5, 12), (-10.5, 50), (-10.5, 92)] + [(math.cos(a) * 11, 98 + math.sin(a) * 13) for a in np.linspace(PI, 0, 9)] + [(10.5, 92), (10.5, 50), (9.5, 12)]
    fentes = [[(-2.4, z), (-2.4, z + 15), (2.4, z + 18), (2.4, z + 3)] for z in (28, 52, 76)]
    o = [plat(bar, 2.4, "acier", fentes, .9, .5, 16000, .8, .5, lis=0)]
    o.append(plat([(-3.4, 24), (-3.4, 98), (3.4, 98), (3.4, 24)], .5, "vert_", (), 1, .7, 2000, .3, 0, lis=0))
    C_ = np.array([(-11.6, 8), (-12.6, 50), (-12.6, 94)] + [(math.cos(a) * 13, 98 + math.sin(a) * 15) for a in np.linspace(PI, 0, 13)[1:-1]] + [(12.6, 94), (12.6, 50), (11.6, 8)], float)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]
    for i, s in enumerate(np.arange(2, l[-1] - 2, 6.6)):     # la chaine et ses dents
        p = np.array([np.interp(s, l, C_[:, k]) for k in (0, 1)])
        q = np.array([np.interp(s + .5, l, C_[:, k]) for k in (0, 1)]) - p
        q /= np.linalg.norm(q)
        n_ = np.array((-q[1], q[0]))
        an = math.degrees(math.atan2(q[0], q[1]))
        o.append(place(fonte_dent(), (p[0], 0, p[1]), (0, an, 0)))
        o.append(H.blob((p[0] - q[0] * 3.3, -2.6, p[1] - q[1] * 3.3), (1.3, .9, 1.3), "cuivre", sub=2))
    m = fonte([box((0, 0, -4), (17, 11, 15), 3.5), (box((3, 0, 13), (13, 9, 6), 2.5), 1.5), (box((-14, 0, -6), (8, 8, 9), 2.5), 1.5)], "fonte_", .55, 16000, rug=.8, moins=[box((0, -11.5, z), (12, 1.6, .9), .3) for z in (6, 3)])
    o.append(m)
    o += serti((1, -11.0, -8), 7.4, "cuve", "cuivre", k=.8)
    for i in range(6):
        a = i * PI / 3 + .3
        o.append(H.blob((1 + math.cos(a) * 12.0, -11.4, -8 + math.sin(a) * 10.6), 1.5, "cuivre", sub=2))
    for x, h in ((-19, 24), (-12.5, 17)):                    # pots d'echappement
        o.append(tu([(x, 1, -4), (x, 1, 6), (x - 2, 1, h * .7), (x - 5, 1, h)], [3.2, 3.0, 3.0, 3.9], 14, "cuivre", 24))
    o.append(tu([(16, -6, -8), (24, -8, -2), (24, -8, 12), (15, -6, 17)], 1.9, 10, "cuivre", 30))
    o.append(tu([(14, -9, -14), (21, -11, -20), (14, -12, -26), (4, -10, -20)], 1.3, 9, "vert_", 30))
    o.append(tu([(-15, 0, -16), (-24, 0, -26), (-15, 0, -44), (2, 0, -46), (9, 0, -34), (8, 0, -18)], [3.6, 3.8, 3.8, 3.8, 3.8, 3.6], 14, "cuir_n", 50))
    o.append(tu([(-12, -10, 12), (-27, -14, 16), (-30, -15, 2), (-20, -12, -6)], [2.0, 2.6, 2.6, 2.0], 12, "fonte_", 36))
    TR = (((0, 0, -32), (0, 0, 0), 1), ((0, 0, 0), (6, 0, 18), 1), ((0, 0, -1), (0, 41, 0), .84))
    tr(o, *TR)
    vue(56, 32)
    lumiere((1, .97, .88), 3.7, (.38, 1, .16), 8, (1, .78, .48), 7, (.10, .12, .10))
    im = photo(o, 64)
    T = Toile()
    decor(T, (.38, .85, .14), 150, .95, (-.2, .2), .8, "vague", ombre=(.24, .42, .34))
    p = pt((-24, 1, 26), *TR)
    VAP = [(0, (.006, .026, .006)), (.3, (.030, .12, .020)), (.58, (.14, .42, .065)), (.82, (.50, 1.05, .26)), (1, (1.1, 1.7, .70))]
    halo(T, p + (-.10, .45), .55, (.25, .80, .10), .55, 1.6)
    cumulus(T, [(p[0] + x, p[1] + y, q) for x, y, q in ((-.44, .86, .26), (.14, .88, .27), (-.14, .92, .28), (-.50, .58, .20), (.22, .60, .20), (-.26, .62, .24), (.00, .64, .24), (-.30, .38, .16), (.04, .40, .17), (-.12, .42, .18))], VAP, 6, (-.45, .80), .80, 24, .34, .55, -.10)
    sujet(T, im, (.9, 1.8, .5), (1.9, 1.4, .8), 1.55, .95, 1.2)
    f = np.exp(-(((X - p[0] + .03) / .20) ** 2 + ((Y - p[1] - .16) / .22) ** 2))
    cumulus(T, [(p[0] + x, p[1] + y, q) for x, y, q in ((-.10, .27, .12), (.02, .24, .11), (-.05, .15, .085), (-.01, .06, .060), (.09, .02, .045))], VAP, 12, (-.45, .80), .85, 34, .20, .65, .15)
    halo(T, pt((1, -16, -8), *TR), .17, (.55, 1.9, .16), .65, 1.5)
    t0 = pt((0, 0, 113), *TR)
    etincelles(T, 70, t0, .9, FEU, 5, 215, .5, .0065, .12, 2.6, .0)
    halo(T, t0, .12, (2.6, 1.4, .3), .8, 1.3)
    fini(T, "I150")


def fonte_dent():
    """Une dent de scie : maillon et crochet."""
    return relief([(-2.6, -2.8), (2.4, -2.8), (2.2, .2), (-2.0, 3.0), (-9.0, 5.2), (-5.4, .4), (-2.8, 0)], 1.4, "clair", 1.0, .55, faces=700, base_=.9)


def i151():
    """Cotte du suzerain : mailles rouge sang, epaulieres de cornes."""
    base_()
    mk("anneau", (.200, .010, .014), .17, 1.0, lo=.14, hi=3.4, edge=1.6, scale=.06, ao=5, cavity=.98)
    mk("sombre_", (.006, .002, .003), .9)
    acier("plaq", (.090, .070, .080), .30, .26, 3.2, bump=.5, edge=2.5, ao=10)
    mk("corne", (.130, .090, .070), .42, lo=.24, hi=3.2, edge=1.5, streak=(1, 1, .3), scale=.08, bump=.7, cavity=.95, ao=9)
    gemme("rubis", (.16, .000, .010), (.95, .02, .03), (1, .46, .36), 2.2, .06, .05, .5)
    v = Vol((-40, -22, -54), (40, 20, 48), .8)
    g = torse_vide(v, False)
    D = g.D
    cou = v.full(ell((0, -4, 47), (12, 14, 14)))
    D = smax(D, -cou, 1.0)
    D = smax(D, B(v, -47 - v.Z + 5.0 * np.abs(np.sin(v.X * .13 + 1.57))), .6).astype(np.float32)
    o = [v.mesh(D + 1.0, M["sombre_"], 9000)]
    S_ = []
    for a in np.radians(np.arange(-99, 100, 9.0)):
        d = np.array((math.sin(a), -math.cos(a), 0))
        P = np.array([(0, 0, z) for z in np.arange(-49, 38, 4.0)]) + (0, 0, 2.0 * (round(math.degrees(a) / 9.0) % 2))
        S_.append((P, d))
    o.append(mailles(v, D, S_, "anneau", 2.75, .50, 2.0))
    W = np.abs(v.Z + 15 + .008 * v.X ** 2) - 4.0
    o.append(plaque(v, g.D, .8, 3.4, W, "cuir_n", 7000))
    for s in (1, -1):
        o.append(filet(v, g.D, 3.0, W + .8, .7, "or_", 6000, s * (v.Z + 15)))
    P = v.onto(g.D, [(0, 0, -15)], (0, -1, 0), 3.4)[0]
    o += serti(tuple(P), 6.0, "rubis", "or_", griffes=4, facettes=8)
    # plaque de poitrine en ecu et sa couronne
    k = plat([(-13, 16), (-8, 19), (-4, 16), (0, 21), (4, 16), (8, 19), (13, 16), (11, 4), (0, -9), (-11, 4)], 2.6, "plaq", (), .9, .5, 7000, 1.0, .4, lis=0)
    q = v.onto(g.D, [(0, 0, 12)], (0, -1, 0), 2.2)[0]
    o.append(place(k, (0, q[1], 7), (-6, 0, 0)))
    o += serti((0, q[1] - 3.4, 11), 4.2, "rubis", "or_")
    o.append(v.mesh(bead(g.D - 1.0, cou, 2.6).astype(np.float32), M["plaq"], 5000))
    for i in range(7):                                      # col a pointes
        a = math.radians(-66 + i * 22)
        p = np.array((math.sin(a) * 12.5, -4 - math.cos(a) * 12.0, 38 + 5 * abs(math.sin(a)) ** 2))
        o.append(cone(p, (math.sin(a) * .6, -math.cos(a) * .6, .5), 7.5, 1.8, "or_"))
    for s in (1, -1):                                       # epaulieres
        for i in range(3):
            c = lathe([(.01, 13 - i * 1.0), (8, 11.4 - i), (13.5, 6.5), (16.4 + i * .8, -.5), (17.0 + i * .8, -2.4), (15.4, -2.0)], 44, M["plaq"], squash=.86, cap=False)
            bosse_(c, .7, 5, i)
            place(c, (s * (27 + i * 5.6), 0, 32 - i * 8.4), (0, s * (16 + i * 17), 0))
            o.append(c)
            a = np.linspace(0, 2 * PI, 50)
            t = tu(np.stack([np.cos(a) * (17.0 + i * .8), np.sin(a) * (17.0 + i * .8) * .86, 0 * a - 2.3], 1), 1.15, 8, "or_")
            o.append(place(t, (s * (27 + i * 5.6), 0, 32 - i * 8.4), (0, s * (16 + i * 17), 0)))
        o.append(horn([(s * 24, -3, 40), (s * 34, -5, 52), (s * 50, -8, 56), (s * 59, -11, 46)][::1], 5.6, .3, "corne", 40, 16))
        o.append(horn([(s * 34, -7, 34), (s * 47, -11, 38), (s * 59, -14, 32), (s * 62, -16, 21)], 4.4, .25, "corne", 34, 14))
        o.append(horn([(s * 40, -7, 20), (s * 50, -11, 18), (s * 56, -13, 8)], 3.4, .2, "corne", 26, 12))
        for p, r, d in (((s * 25.5, -3.2, 41.8), 6.0, (.62, -.12, .75)), ((s * 36, -7.4, 34.8), 4.8, (.95, -.3, .25)), ((s * 41, -7.4, 20), 3.8, (.95, -.35, -.10))):
            o.append(pique(lathe([(r * .9, -1.8), (r * 1.15, -1), (r * 1.15, 1), (r * .9, 1.8)], 28, M["or_"], cap=False), p, (s * d[0], d[1], d[2])))
    TR = (((0, 0, 0), (0, 0, 0), .83), ((0, 0, 0), (5, 0, 20), 1), ((0, 0, -1), (0, 4, 0), 1))
    tr(o, *TR)
    vue(54, 32, 4)
    lumiere((1, .94, .88), 3.9, (1, .16, .12), 9, (1, .72, .50), 8, (.125, .10, .11))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.85, .07, .07), 151, 1.0, (0, .15), .85, "rayons", ombre=(.44, .18, .22))
    sujet(T, im, (2.0, .50, .38), (2.1, 1.2, .8), 1.60, .95, 1.0)
    halo(T, proj([place_pts(np.array([(0., q[1] - 4, 11)]), *TR)[0]])[0], .10, (1.8, .14, .10), .7, 1.4)
    etincelles(T, 24, (0, -.2), 1.1, (1, .25, .10), 6, 90, .9, .005, .03, 1.8)
    fini(T, "I151")


def i152():
    """Faim sans fin : une gueule de loup en acier, la langue rouge pend."""
    base_()
    acier("loup", (.150, .165, .205), .25, .24, 2.8, bump=.45, edge=2.6, ao=10)
    mk("langue", (.480, .016, .022), .26, lo=.30, hi=1.8, edge=.7, bump=.5, bump_scale=1.4, cavity=.9, ao=9)
    mk("gorge_", (.060, .006, .010), .5, lo=.3, hi=2)
    lueur_("oeil_", (1.0, .30, .08), 2.0)
    q = math.radians(46)
    J_ = lambda p: (p[0] * math.cos(q) + (p[2] + 4) * math.sin(q) - 1, p[1], -p[0] * math.sin(q) + (p[2] + 4) * math.cos(q) - 4)
    U = [ell((-3, 0, 8), (15, 11.5, 12.5)), (limb([(6, 0, 8), (22, 0, 6.5), (38, 0, 3.6)], [10, 7.0, 5.2], 22), 3), (ell((41, 0, 5.4), (4.0, 4.0, 3.2)), 1.5), (my(limb([(18, 5.4, 10.5), (9, 8.6, 14.0), (-4, 10.4, 14)], [1.2, 3.2, 1.6], 14)), 1.6),
         (my(ell((-4, 8.4, -2), (10, 5.4, 10))), 4), (my(limb([(8, 8.0, 1.0), (24, 6.0, .4), (38, 4.0, -.6)], [2.0, 1.7, 1.4], 14)), 1.4),
         (my(limb([(-7, 6.4, 16), (-10, 8.4, 27), (-15, 10.0, 39)], [6.4, 5.0, .4], 16, ((0, 1, 0), .62))), 1.5)]
    S_ = [(my(ell((13.5, 9.0, 8.6), (5.0, 3.0, 2.2), rot(0, 20, 0))), .8), (my(ell((44, 3.0, 6.0), (1.8, 1.8, 1.2))), .5), (my(limb([(-5.5, 5.2, 19), (-9.4, 6.0, 30)], [3.0, .8], 8)), .8),
          (my(limb([(2, 12, 16), (4, 13, 6), (2, 14, -6)], [.7, .8, .6], 14)), .3), (my(limb([(20, 9.5, 12), (21, 9.5, 4), (20, 8.5, -2)], [.7, .8, .6], 14)), .3)]
    o = [fonte(U, "loup", .6, 40000, 2, S_, .6, 5)]
    W = [limb([J_((-2, 0, -5)), J_((14, 0, -9.0)), J_((33, 0, -7.6))], [7.4, 5.2, 3.6], 22), (my(limb([J_((3, 6.6, -5)), J_((17, 5.6, -6.4)), J_((33, 3.0, -5.6))], [2.2, 1.9, 1.5], 16)), 1.6), (my(limb([(-3, 9.4, -1), J_((4, 7.0, -6))], [5.0, 3.0], 8)), 3), (ell(J_((34, 0, -8.6)), (4.2, 3.8, 3.8)), 2)]
    o.append(fonte(W, "loup", .6, 18000, 2, (), .6, 5, 9))
    o.append(fonte([limb([(-2, 0, -2), (14, 0, .8), (34, 0, -1.0)], [6.2, 5.4, 3.2], 16), (limb([(-2, 0, -4), J_((14, 0, -5.6)), J_((30, 0, -5.0))], [6.2, 4.6, 2.8], 16), 1)], "gorge_", .8, 5000, rug=.5))
    for s in (1, -1):
        o.append(H.blob((13.4, s * 7.2, 8.8), (3.6, 2.2, 1.9), "oeil_", (0, 20, 0), 3))
        for x, l in ((11, 5), (16, 6.5), (21, 7), (26, 6.5), (31, 8), (36.5, 16)):
            y = s * np.interp(x, [8, 24, 38], [8.0, 6.0, 3.8])
            o.append(cone((x, y, -.6), (-.06, 0, -1), l, l * .17 + .45, "clair", (-.16, 0, 0)))
        for x, l in ((10, 5), (15, 6), (20, 6), (25, 6.5), (31.5, 14)):
            y = s * np.interp(x, [6, 20, 34], [6.6, 5.4, 2.9])
            a, b = np.array(J_((x, y, -5.4))), np.array(J_((x - .6, y, 0)))
            o.append(cone(a, b - a, l, l * .17 + .45, "clair", (-.12, 0, 0)))
        o.append(place(lathe([(.01, 0), (5.2, 0), (5.6, 1.4), (4.0, 2.6), (.01, 3.0)], 6, M["or_"], smooth=False), (-3, s * 12.4, -3), (-90 * s, 0, 0)))      # la charniere
        for x, z in ((26, 9.6), (31, 8.6), (36, 7.2)):
            o.append(H.blob((x, s * 5.0, z), (1.0, .9, 1.0), "or_", sub=2))
        g = np.random.default_rng(3)
        for i in range(17):                                 # criniere de lames
            a = math.radians(-58 + i * 11.5)
            p = np.array((-10 - .5 * (i % 3), s * (5 + 6.5 * math.cos(a)), 4 + 13.5 * math.sin(a)))
            d = np.array((-1.0, s * (.28 + .35 * math.cos(a)), .75 * math.sin(a)))
            l = g.uniform(17, 29)
            o.append(cone(p, d, l, 3.0, "loup" if i % 3 else "noir", (0, 0, -.10), 5, 8))
    L_ = [(2, 0, -5), J_((14, 0, -2.4)), J_((26, 0, -1.4)), J_((37, 0, -4)), J_((44, -1, -13)), J_((45, -3, -25)), J_((49, -5, -34))]
    P = spline(np.array(L_, float), 60)
    t = tu(P, np.interp(np.linspace(0, 1, 60), [0, .3, .65, .9, 1], [4.4, 4.8, 5.4, 4.0, .4]), 18, "langue")
    V_, k = getV(t), np.minimum(np.arange(len(getV(t))) // 19, 59)
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    n_ = np.stack([-T_[:, 2], 0 * T_[:, 0], T_[:, 0]], 1)[k]
    d = V_ - P[k]
    u = (d * n_).sum(1)
    setV(t, V_ - n_ * (u * .55)[:, None] - n_ * (1.5 * np.exp(-(d[:, 1] / 1.1) ** 2) * (u > 0))[:, None])
    o.append(t)
    TR = (((-6, 0, 2), (0, 0, 0), 1), ((0, 0, 0), (0, 0, -30), 1.0), ((0, 0, 0), (0, -14, 0), 1), ((-1, 0, 3), (0, 0, 0), 1.10))
    tr(o, *TR)
    vue(53, 34)
    lumiere((.98, .97, 1), 3.8, (.50, .66, 1), 8, (1, .50, .40), 7, (.095, .105, .135))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.42, .52, .78), 152, .95, (0, .1), .8, "vague", ombre=(.30, .30, .46))
    halo(T, (.2, -.1), .55, (.70, .05, .06), .45, 1.6)
    sujet(T, im, (1.0, 1.4, 2.2), (2.0, 1.0, .9), 1.60, .95, 1.3)
    halo(T, proj(place_pts(np.array([(13.8, -8.8, 8.8)]), *TR))[0], .055, (2.6, .8, .15), .95, 1.4)
    fumee(T, np.exp(-(((X - .62) / .34) ** 2 + ((Y - .02) / .26) ** 2)) * .75, (.05, .05, .07), (.50, .52, .62), 7, 2.6, (-.5, .8), .42)      # le souffle
    fini(T, "I152")


def i153():
    """Harnais de survie : sangles, boucles, fioles vertes pretes a servir."""
    base_()
    cuir("cuir_h", (.130, .062, .030), lo=.26, hi=2.4, bump=.7)
    mk("fil", (.560, .430, .240), .8)
    gemme("seve", (.004, .070, .014), (.03, .62, .09), (.55, 1, .40), 1.35, .06, .05, .8)
    mk("liege", (.300, .180, .090), .85, lo=.4, hi=1.7, bump=1.0, bump_scale=1.5)
    v = Vol((-46, -30, -48), (46, 26, 48), .72)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    g = torse_vide(v, False)
    D = (g.D + bruit_v(v, 8, .5, 4)).astype(np.float32)
    o = []

    def bande(q, l, mat="cuir_h", h=2.6, ou=-9, f=9000, lo=.4):
        o.append(plaque(v, D, lo, lo + h, np.maximum(np.abs(q) - l, ou), mat, f, .8))
        for s in (1, -1):
            o.append(filet(v, D, lo + h, q - s * (l - 1.5), .42, "fil", 5000, np.maximum(ou, .25 - np.abs(np.sin((Zv + Xv * .7 + Yv * .5) * .95)))))
    an = np.arctan2(Xv, -Yv)
    haut = np.where(Zv > 34 - 0 * Xv, 0 * Xv, 0 * Xv)
    for s in (1, -1):                                       # bretelles croisees sur la poitrine
        q = (s * Xv - 3.0 - (Zv - 8) * .62) * .85
        bande(np.where(Yv < 4, q, (np.abs(Xv) - 17) * .9 + 0 * Zv), 4.6, ou=np.maximum(np.maximum(-28 - Zv, Zv - 60), -(s * Xv + 24)), f=9000, lo=.4 + (s > 0) * 1.4)
    bande(Zv + 33 + 2.0 * np.cos(an), 6.6, "cuir_h", 3.2, f=12000, lo=1.6)
    bande(Zv - 6 + 1.0 * np.cos(an), 3.4, "cuir_n", 2.2, ou=9 - np.abs(Xv), f=8000, lo=.4)
    fd = []

    def fiole(p, d, r, l):
        """Fiole trapue : verre, liquide, bouchon, colliers."""
        k = [lathe([(.01, 0), (r * .7, .2), (r, l * .10), (r, l * .72), (r * .55, l * .86), (r * .55, l)], 30, M["seve"]), lathe([(r * .50, l * .98), (r * .72, l), (r * .78, l * 1.16), (.01, l * 1.2)], 20, M["liege"])]
        for z in (l * .22, l * .62):
            k.append(place(lathe([(r * .98, -1.2), (r * 1.2, -.8), (r * 1.2, .8), (r * .98, 1.2)], 28, M["or_"], cap=False), (0, 0, z)))
        fd.append(np.asarray(p, float) + np.asarray(d, float) * l * .5)
        return oriente(k, d, p)
    for i in range(5):                                      # cartouchiere
        a = math.radians(-58 + i * 29)
        d = np.array((math.sin(a), -math.cos(a), 0))
        z = -33 - 2.0 * math.cos(a)
        P = v.onto(D, [(0, 0, z)], tuple(d), 8.0, 45)[0]
        o += fiole(P + (0, 0, -9.5), (d[0] * .06, 0, 1), 4.5, 18)
    for s, u, sd in ((1, -13, 0), (-1, -13, 1)):             # fioles des bretelles
        zc = 24
        P = v.onto(D, [(s * (3.0 + (zc - 8) * .62), 0, zc)], (0, -1, 0), 7.0)[0]
        w = np.array((s * .53, .20, .85))
        o += fiole(P - w * 9, w, 4.6, 18)
    c = v.onto(D, [(0, 0, 5)], (0, -1, 0), 4.0)[0]           # au centre : la grosse fiole ronde dans son anneau
    o += pose([lathe([(9.6, -2), (13.4, -1.4), (14.0, 1.6), (11.6, 3.4), (9.8, 2.4)], 48, M["bronze"], cap=False), H.blob((0, 0, 1.6), (9.8, 9.8, 6.2), "seve", sub=4)], tuple(c), (90, 0, 0))
    fd.append(c)
    for i in range(6):
        a = i * PI / 3 + PI / 6
        o.append(tu([c + (math.cos(a) * 13, -1.0, math.sin(a) * 13), c + (math.cos(a) * 10.5, -5.6, math.sin(a) * 10.5), c + (math.cos(a) * 6.0, -7.4, math.sin(a) * 6.0)], [2.0, 1.6, .5], 8, "bronze", 12))
    for s in (1, -1):                                       # boucles
        for z, x in ((37, 21.0),):
            P = v.onto(D, [(s * x, 0, z - 4)], (0, -1, 0), 4.0)[0]
            o.append(place(place(C5.boucle((0, 0, 0), 5.6, 4.6, "or_", 0, 0, 1.0), (0, 0, 0), (-30, s * 30, 0)), tuple(P)))
    P = v.onto(D, [(0, 0, -35)], (0, -1, 0), 5.2)[0]
    TR = (((0, 0, 2), (0, 0, 0), .96), ((0, 0, 0), (6, 0, -20), 1), ((0, 0, 1), (0, 7, 0), 1))
    tr(o, *TR)
    vue(50, 32, 4)
    lumiere((1, .95, .84), 3.8, (.35, 1, .40), 7, (1, .78, .48), 8, (.12, .125, .105))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.26, .72, .24), 153, 1.0, (0, .05), .85, "spirale", 1.0, ombre=(.34, .44, .26))
    halo(T, (0, 0), .60, (.12, .60, .16), .45, 1.6)
    sujet(T, im, (.8, 1.5, .6), (1.8, 1.3, .7), 1.45, .95, 1.4)
    for i, p in enumerate(fd):
        halo(T, pt(tuple(p), *TR), .13 if i == len(fd) - 1 else .07, (.20, 1.5, .26), .22, 1.5)
    fini(T, "I153")


def i154():
    """Aube et soir : deux dagues tete-beche, l'une de soleil, l'autre de lune."""
    base_()
    mk("aube", (.620, .330, .070), .22, 1.0, lo=.28, hi=1.8, edge=2.0, cool=.1, ao=7, scale=.08, cavity=.92, bump=.25)
    acier("soir", (.150, .190, .330), .20, .30, 2.6, bump=.25, edge=2.3)
    lueur_("or_vif", (1.0, .66, .18), 1.7)
    lueur_("lune_", (.45, .72, 1.0), 1.7)
    gemme("soleil", (.35, .08, .0), (1, .50, .05), (1, .92, .55), 2.4, .06, .05, .5)
    gemme("perle", (.03, .10, .40), (.30, .60, 1.0), (.92, .98, 1), 2.4, .06, .05, .5)
    # l'aube : lame droite a langues de flamme, garde en soleil
    fl = [(-6, 10), (-9.5, 24), (-6.5, 34), (-11, 48), (-6.5, 58), (-8.5, 70), (0, 100), (6, 74), (10.5, 62), (6, 50), (10, 36), (6.5, 25), (9, 14), (6, 10)]
    A_ = plat(fl, 3.4, "aube", (), .60, .45, 16000, .35, .3, lis=4)
    A_ = [A_, trx([(0, 14), (0, 50), (0, 86)], [1.3, 1.1, .2], "or_vif", -3.6, 30)]
    for i in range(12):
        a = i * PI / 6 + PI / 12
        A_.append(cone((math.cos(a) * 9, 0, 4 + math.sin(a) * 9), (math.cos(a), 0, math.sin(a)), 9 if i % 2 else 13, 2.2, "or_", seg=5))
    A_ += [lathe([(.01, -3), (10.5, -2.6), (11.5, 0), (10.5, 2.6), (.01, 3)], 40, M["or_"])]
    place(A_[-1], (0, 0, 4), (90, 0, 0))
    A_ += serti((0, -3.4, 4), 6.0, "soleil", "or_")
    A_ += poignee(-28, -7, 3.6, "cuir_b", "or_", "pointe")
    # le soir : lame courbe bleue, garde en croissant
    L, P, N, a, b = lamx([(0, 10), (6, 36), (5, 66), (-8, 98)], [6.4, 8.0, 7.4, 5.0, .1], [6.0, 6.8, 6.4, 4.4, .1], [3.0, 2.7, 1.9, .1], "soir", 70, True, ((.30, -1, .20, .022), (.42, -1, .20, .022)))
    B2 = [L, filx(P, N, a, 1.0, "lune_", .05, .99), C5.croissant((0, 0, 17), 16, 4.2, "argent", 1.9, 60)]
    for i in range(3):
        q = P[16 + i * 13]
        B2.append(place(C5.croissant((0, 0, 0), 2.6, .9, "lune_", 1.0, 24), (q[0], -2.6, q[1]), (0, 90, 0)))
    B2 += [fonte([ell((0, 0, 3), (6, 5, 5.4))], "argent", .45, 3000, rug=.2)] + serti((0, -4.0, 3), 4.0, "perle", "argent") + poignee(-28, -2, 3.6, "cuir_n", "argent", "boule")
    TA = (((0, 0, -30), (0, 0, 0), 1), ((0, 0, 0), (-6, 0, 12), 1), ((-15, 0, 15), (0, 45, 0), .80))
    TB = (((0, 0, -30), (0, 0, 0), 1), ((0, 0, 0), (-6, 0, 12), 1), ((15, 0, -15), (0, 225, 0), .80))
    tr(A_, *TA)
    tr(B2, *TB)
    vue(55, 30)
    lumiere((1, .95, .88), 3.7, (1, .64, .22), 8, (.42, .66, 1), 9, (.10, .11, .15))
    im = photo(A_ + B2, 64)
    T = Toile()
    decor(T, (1.0, .55, .14), 154, 1.1, (-.45, .45), .9, "rayons", ombre=(.60, .30, .16), bas=0)
    C1 = T.C.copy()
    decor(T, (.20, .42, 1.0), 155, 1.1, (.45, -.45), .9, "vague", ombre=(.16, .22, .62), bas=0)
    r = np.random.default_rng(5)
    for i in range(30):
        halo(T, r.uniform(-1, 1, 2), r.uniform(.004, .010), (1.2, 1.7, 2.6), r.uniform(.4, 1.2), 1.5)
    k = (Y - X) + .16 * bruit(X * 2.5, Y * 2.5, 3, 6)        # la frontiere du jour et de la nuit
    T.couvre(C1, sstep(-.06, .06, k))
    T.ajoute(np.exp(-(k / .05) ** 2) * .35, (1.2, .95, 1.1))
    rayons(T, pt((0, 0, 4), *TA), (1.4, .80, .22), .7, 5, 6, .8)
    halo(T, pt((0, 0, 4), *TA), .40, (1.1, .60, .12), .5, 1.5)
    halo(T, pt((0, 0, 4), *TB), .40, (.12, .32, 1.0), .6, 1.5)
    sujet(T, im, (2.1, 1.4, .6), (.9, 1.4, 2.4), 1.50, .95, 1.1)
    reflet(T, pt((0, 0, 97), *TA), .045, (2.9, 2.4, 1.4), 1.0)
    reflet(T, pt((-8, 0, 95), *TB), .045, (1.6, 2.2, 3.0), 1.0)
    halo(T, pt((0, -6, 4), *TA), .10, (1.9, 1.1, .3), .6, 1.4)
    halo(T, pt((0, -6, 3), *TB), .10, (.4, 1.0, 2.2), .6, 1.4)
    fini(T, "I154")


def i155():
    """Gantelet de givre : gantelet d'acier pris dans la glace."""
    base_()
    acier("plaq", (.110, .135, .190), .25, .28, 3.0, bump=.45, edge=2.5, ao=9)
    gemme("glace", (.010, .10, .26), (.16, .56, .92), (.86, .98, 1), 1.25, .06, .06, .7)
    lueur_("bleu_", (.35, .78, 1.0), 1.8)
    o, b = main_fer("plaq", "noir", "argent", ((14, 20, 26), (6, 14, 22), (10, 18, 24), (20, 26, 28)), (-17, -5, 7, 20), ((-52, 0), (12, 16)), paume=-1)
    g = np.random.default_rng(5)
    for i, (p, d, l, r) in enumerate((((-9, -7, 12), (-.25, -.8, .9), 17, 4.6), ((0, -8, 14), (.05, -.8, 1), 21, 5.2), ((9, -7, 11), (.4, -.8, .8), 15, 4.4), ((-12, -6, 2), (-.8, -.6, .4), 14, 4.0), ((12, -6, 0), (.9, -.6, .3), 15, 4.2),
                                     ((-15, -6, -34), (-.8, -.5, .6), 22, 5.4), ((-19, -3, -42), (-1, -.3, .1), 17, 4.6), ((17, -5, -36), (.9, -.4, .6), 24, 5.6), ((20, -2, -43), (1, -.3, 0), 17, 4.6), ((5, -13, -38), (.2, -1, .5), 15, 4.6), ((-6, -13, -40), (-.2, -1, .4), 13, 4.2))):
        o.append(pique(cristal((0, 0, 0), r, l, (0, 0, 0), 6, "glace"), p, d))
    for p in b[:4]:                                         # griffes de glace au bout des doigts
        o.append(cone(p - (0, 0, 3), (p[0] * .02, -.25, 1), 13, 2.2, "glace"))
    for i in range(11):                                     # stalactites au bord de la manchette
        a = -PI + i * PI / 10
        o.append(cone((math.cos(a) * 21.5, math.sin(a) * 21.5 * .72, -45), (math.cos(a) * .1, 0, -1), g.uniform(8, 19), g.uniform(1.6, 2.8), "glace"))
    o.append(tu([(-8, -9.6, -3), (0, -11.4, -6), (8, -9.6, -3)], [.3, 1.1, .3], 8, "bleu_", 18))
    o += serti((0, -9.6, 1.5), 4.6, "glace", "argent", griffes=4)
    TR = (((0, 0, 6), (0, 0, 0), 1), ((0, 0, 0), (8, 0, 22), 1), ((1, 0, -4), (0, 22, 0), .84))
    tr(o, *TR)
    vue(56, 30)
    lumiere((.95, .98, 1), 3.7, (.24, .62, 1), 9, (.65, .90, 1), 9, (.075, .10, .155))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.20, .55, .92), 157, 1.0, (0, .1), .85, (-38,), ombre=(.26, .32, .62))
    fumee(T, sstep(.45, 1.0, np.hypot(X, Y - .1) + .25 * bruit(X * 2, Y * 2, 3, 4)) * .8, (.008, .020, .044), (.045, .11, .21), 5, 1.4, (-.4, .8), .55)
    halo(T, (0, .1), .55, (.12, .48, .95), .45, 1.6)
    sujet(T, im, (.8, 1.6, 2.7), (1.2, 1.9, 2.7), 1.40, .90, 1.2)
    r = np.random.default_rng(7)
    for i in range(50):
        halo(T, r.uniform(-1, 1, 2), r.uniform(.004, .013), (1.5, 2.1, 2.7), r.uniform(.4, 1.1), 1.8)
    reflet(T, pt(tuple(b[1] + (0, -2, 9)), *TR), .045, (2.0, 2.5, 3.0), 1.0)
    halo(T, pt((0, -13, 1.5), *TR), .12, (.45, 1.2, 2.2), .6, 1.5)
    fumee(T, np.exp(-(((X + .05) / .8) ** 2 + ((Y + .88) / .20) ** 2)) * .9, (.03, .06, .11), (.50, .78, 1.0), 9, 2.2, (-.4, .8), .7)
    fini(T, "I155")


def i156():
    """Echo de Ludene : un diapason de cristal bleu, l'air vibre autour."""
    base_()
    gemme("bleu_c", (.006, .040, .30), (.06, .36, 1), (.70, .92, 1), 1.5, .045, .06, .55)
    lueur_("bleu_", (.35, .74, 1.0), 2.0)
    out = [(-5.5, -8), (-7.5, 2), (-17, 11), (-23, 24), (-22, 60), (-24, 94), (-15, 110), (-10, 94), (-10.5, 60), (-10, 30), (-5, 21), (0, 19), (5, 21), (10, 30), (10.5, 60), (10, 94), (15, 110), (24, 94), (22, 60), (23, 24), (17, 11), (7.5, 2), (5.5, -8)]
    o = [plat(out, 6.4, "bleu_c", (), .95, .6, 26000, .6, .20, lis=0)]
    for s in (1, -1):                                       # filets d'argent, noeuds et gravures de lumiere
        o.append(trx([(s * 16.4, 26), (s * 16, 58), (s * 17, 92)], [.3, 1.2, .3], "bleu_", -6.4, 40))
        for z in (34, 74):
            o.append(place(fonte([box((0, 0, 0), (7.6, 7.0, 2.3), 1.2)], "argent", .4, 2500, rug=.2), (s * 16.4, 0, z)))
            o.append(H.blob((s * 16.4, -7.2, z), 2.2, "bleu_", sub=3))
        P = [(s * 5, -1, -8), (s * 15, -3, -4), (s * 23, -3, 5), (s * 20, -3, 14), (s * 13, -4, 12), (s * 14, -4, 6)]
        o.append(tu(P, [3.0, 2.8, 2.2, 1.7, 1.3, .8], 12, "argent", 40))
    o.append(fonte([ell((0, 0, -10), (8.4, 7.6, 7)), (br([(0, -6), (0, 9)], [6.4, .6]), 2)], "argent", .45, 6000, rug=.2))
    o += serti((0, -6.6, -10), 5.0, "bleu_c", "argent", griffes=4, facettes=8)
    o += poignee(-48, -17, 4.2, "cuir_n", "argent", "pointe")
    for i in range(5):                                      # cristaux nes au creux de la fourche
        a = -40 + i * 20
        d = np.array((math.sin(math.radians(a)), -.35, math.cos(math.radians(a))))
        o.append(pique(cristal((0, 0, 0), 2.3, (9, 13, 19, 14, 9)[i], (0, 0, 0), 6, "bleu_c"), (a * .10, -2, 17), d))
    TR = (((0, 0, -30), (0, 0, 0), 1), ((0, 0, 0), (-4, 0, -16), 1), ((-2, 0, -2), (0, 33, 0), .80))
    tr(o, *TR)
    vue(56, 30)
    lumiere((.96, .98, 1), 3.6, (.22, .50, 1), 9, (.60, .86, 1), 9, (.075, .095, .16))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.10, .36, .98), 156, 1.0, (.1, .15), .8, "vague", ombre=(.18, .24, .66))
    c = pt((0, 0, 70), *TR)
    ax = pt((0, 0, 100), *TR) - pt((0, 0, 30), *TR)
    ax /= np.linalg.norm(ax)
    q, an = np.hypot(X - c[0], Y - c[1]), np.arctan2(Y - c[1], X - c[0]) - math.atan2(ax[1], ax[0])
    lat = np.abs(np.sin(an))
    halo(T, c, .55, (.08, .36, 1.0), .70, 1.6)
    for i, r_ in enumerate((.40, .53, .67, .82, .98, 1.15)):  # le son : des ondes de part et d'autre
        f = sstep(.45, .92, lat) * (1.15 - .15 * i) * (1 + .5 * bruit(an * 3, q * 0 + i, 3, i))
        d = q - r_ - .012 * np.sin(an * 26 + i)
        T.ajoute(np.exp(-(d / .010) ** 2) * f * 1.1, (.75, 1.5, 2.4))
        T.ajoute(np.where(d < 0, np.exp(d / .055), 0) * f * .42, (.10, .45, 1.5))
    for s, op in ((.050, .34), (-.050, .34), (.10, .18), (-.10, .18)):      # les branches vibrent
        A = transforme(im, 1, ax[1] * s, -ax[0] * s)
        A.C = A.C * .35 + np.array((.05, .22, .70))
        A.a = A.a * sstep(-.25, .25, (X - c[0]) * ax[0] + (Y - c[1]) * ax[1] + .25)
        sujet(T, A, (.5, 1.2, 2.4), (.5, 1.2, 2.4), 1.0, 0, 0, o=op)
    sujet(T, im, (.7, 1.4, 2.7), (1.1, 1.8, 2.7), 1.45, .75, 1.1)
    for s in (1, -1):
        reflet(T, pt((s * 15, 0, 107), *TR), .042, (2.0, 2.5, 3.0), .95)
    halo(T, pt((0, -4, 24), *TR), .14, (.6, 1.3, 2.4), .7, 1.5)
    etincelles(T, 30, c, .9, (.4, .75, 1), 5, None, .7, .005, .04, 2.0, .4)
    fini(T, "I156")


def i157():
    """Malveillance : sceptre au cobra violet, plante dans un sol qui fume."""
    base_()
    ecaille_("serpent", (.066, .014, .125), .26, .50, 3.8, bump=.5)
    ecaille_("ecaille", (.066, .014, .125), .26, .50, 3.8, bump=.5)
    mk("ventre", (.190, .110, .200), .34, lo=.24, hi=2.6, edge=1.4, bump=.4, cavity=.97, ao=8)
    lueur_("mauve", (.82, .22, 1.0), 2.1)
    lueur_("oeil_", (1.0, .62, .95), 2.4)
    mk("chair", (.330, .020, .130), .4, lo=.25, hi=1.8, edge=.8)

    def ecailles(v, D):
        u, w = (v.X + v.Z) * .34, (v.X - v.Z) * .34
        c = sstep(-9, 4, v.Y) * 0 + 1
        return D - .85 * np.sqrt(np.abs(np.sin(u)) * np.abs(np.sin(w))) * c + .5 * np.exp(-(np.abs(np.sin(v.X * .13 * PI / 2)) / .25) ** 2) * 0
    U = [ell((0, 5, 32), (31, 5.4, 33)), (limb([(0, 2, -2), (0, 1, 26), (0, -1, 54)], [9.5, 10, 10], 16), 5), (mir(limb([(27, 4, 12), (31, 1.5, 32), (24, 3, 54)], [1.6, 2.4, 1.6], 14)), 3)]
    o = [fonte(U, "serpent", .72, 44000, 2, (), .25, 4, 5, ecailles)]
    for i in range(12):                                     # plaques du ventre, luisantes
        z = 1 + i * 4.4
        w = 8.8 - .0045 * (z - 26) ** 2
        o.append(place(H.blob((0, 0, 0), (w, 3.6, 3.0), "ventre", sub=4), (0, -7.6, z), (-16, 0, 0)))
    for s in (1, -1):                                       # marques du capuchon : deux faux de lumiere
        o.append(tu([(s * 12.5, -2.6, 14), (s * 22, -1.6, 27), (s * 22.5, -1.6, 41), (s * 13.5, -2.4, 53)], [.2, 1.9, 1.9, .2], 9, "mauve", 40))
        o.append(H.blob((s * 16.4, -2.0, 34), (1.7, 1.2, 5.6), "mauve", (0, s * 8, 0), 3))
    k = bete(38, "serpent", cou=((0, 0, 0), (-9, 0, -3), (-15, 5, -10)), rc=(10, 10, 9.5), cornes=None, crocs=14, crete=0, langue_=False, faces=32000, pas=.6, seed=6, front=1.25, ec=.9)
    L_ = [(10, 0, -5), (26, 0, -8), (38, 0, -12), (46, 0, -9)]
    k.append(tu(L_, [1.8, 1.6, 1.3, .9], 9, "chair", 26))
    for s in (1, -1):
        k.append(tu([(45, 0, -9.4), (50, s * 2.6, -6.5), (55, s * 5.5, -8.5)], [.95, .7, .1], 7, "chair", 12))
        k.append(cone((6, s * 6.5, 11), (-.8, s * .45, .55), 13, 2.6, "noir", (0, 0, .2)))      # sourcils de corne
        k.append(cone((0, s * 8.0, 8), (-1, s * .5, .25), 11, 2.2, "noir", (0, 0, .2)))
    tr(k, ((0, 0, 0), (0, 0, -20), 1.12), ((0, 0, 0), (0, 0, -34), 1))
    retourne(k)
    pose(k, (5, -8, 63))
    o += k
    t = np.linspace(0, 1, 170)
    a = PI / 2 + t * 2 * PI * 2.6
    R = np.interp(t, [0, .10, 1], [3, 11.0, 9.0])
    P = np.stack([np.cos(a) * R, np.sin(a) * R, 2 - 66 * t ** .95], 1)
    o += corps(P, [10, 9.4, 8.4, 7.4, 6.0, 4.0, 1.0], "serpent", 26, .9)
    o.append(H.limb([(0, 0, 0), (0, 0, -40), (0, 0, -90)], [4.8, 4.8, 4.4], "fer", 8, 60, .5))
    TR = (((0, 0, 0), (0, 0, 0), 1), ((0, 0, 0), (5, 0, -8), 1), ((3, 0, -20), (0, 5, 0), .79))
    tr(o, *TR)
    vue(56, 32)
    lumiere((1, .95, .94), 3.8, (.66, .18, 1), 8, (1, .50, .85), 8, (.070, .055, .11))
    im = photo(o, 72)
    T = Toile()
    f = pt((0, 0, 40), *TR)
    decor(T, (.56, .14, .90), 157, .95, tuple(f), .8, "spirale", 1.2, ombre=(.28, .20, .58))
    halo(T, (0, -.92), .85, (.62, .10, .98), 1.15, 1.6, .30)
    g = np.random.default_rng(6)
    L_ = []
    for i in range(12):
        x = -1.0 + i * .18
        L_.append(([(x, -1.02), (x + g.normal() * .05, -.84), (x + g.normal() * .08, -.66), (x + g.normal() * .1, -.42 + g.normal() * .10)], [.08, .07, .035, .004]))
    feu_noir(T, L_, (.72, .18, 1.0), 6, .10, .75, .9, .3, 1.2)
    fumee(T, np.exp(-((Y + .62) / .26) ** 2) * .85, (.010, .003, .018), (.26, .08, .40), 5, 2.0, (-.4, .8), .80)
    sujet(T, im, (1.2, .40, 2.1), (1.7, .8, 1.9), 1.60, .95, 1.4)
    fumee(T, sstep(-.50, -1.0, Y + .18 * bruit(X * 2, Y * 2, 3, 4)), (.012, .004, .022), (.34, .11, .52), 9, 2.2, (-.4, .8), .92)
    for q in k:
        if q.data.materials and q.data.materials[0] == M["oeil_"] and getV(q)[:, 1].mean() < getV(k[0])[:, 1].mean():
            e = proj([getV(q).mean(0)])[0]
            halo(T, e, .060, (1.9, .45, 2.2), 1.0, 1.4)
            halo(T, e, .018, (3.0, 2.4, 2.9), .9, 1.4)
    for s in (1, -1):
        halo(T, pt((s * 18, -2, 34), *TR), .12, (.75, .10, 1.4), .45, 1.5)
    etincelles(T, 34, (0, -.4), 1.1, (.85, .30, 1), 6, 90, .9, .005, .035, 2.0)
    fini(T, "I157")


def i158():
    """Torche de feu noir : fer forge, flamme noire bordee de mauve."""
    base_()
    lueur_("mauve", (.70, .22, 1.0), 2.0)
    o = [H.limb([(0, 0, 20), (.8, 0, -20), (-.6, 0, -64)], [5.0, 4.4, 4.0], "fer", 10, 60, .5)]
    o.append(manche(-54, -20, 5.0, "cuir_n", 120, .72, .16))
    for z, r in ((-18, 6.4), (-55, 6.0), (6, 6.2)):
        o.append(bague(z, r, 2.2, "or_" if z == 6 else "fer"))
    o.append(lathe([(.01, -76), (2.4, -70), (6.4, -64), (4.4, -58)], 6, M["noir"], smooth=False))
    t = np.linspace(0, 1, 70)                                # une lame de fer torsadee autour de la hampe
    a = t * 2 * PI * 2.2
    o.append(tu(np.stack([np.cos(a) * 5.8, np.sin(a) * 5.8, -16 + 34 * t], 1), 1.5, 7, "acier"))
    o.append(bosse_(lathe([(4, 14), (8, 17), (14.5, 24), (17, 31), (18.4, 32.5), (17, 35.0), (13.5, 33), (.01, 30)], 40, M["fer"]), .7, 5, 2))
    for i in range(7):                                      # couronne de crocs de fer
        q = i * 2 * PI / 7 + .25
        c, s = math.cos(q), math.sin(q)
        o.append(tu([(c * 9, s * 9, 17), (c * 20, s * 20, 26), (c * 26, s * 26, 38), (c * 23, s * 23, 54)], [2.4, 3.6, 2.8, .1], 8, "acier" if i % 2 else "noir", 26))
        o.append(H.blob((c * 18.0, s * 18.0, 29.5), 2.1, "mauve", sub=2))
    o.append(H.blob((0, 0, 33), (13, 13, 4), "mauve", sub=3, rough=.25))
    TR = (((0, 0, 4), (0, 0, 0), 1), ((0, 0, 0), (14, 0, 0), 1), ((-14, 0, -27), (0, 27, 0), .80))
    tr(o, *TR)
    point(place_pts(np.array([(0., -4, 50)]), *TR)[0], (.62, .20, 1), 40, 6)
    vue(56, 32)
    lumiere((1, .95, .92), 3.6, (.62, .20, 1), 9, (.80, .62, 1), 8, (.105, .09, .15))
    im = photo(o, 64)
    T = Toile()
    c = pt((0, 0, 36), *TR)
    decor(T, (.60, .22, .95), 158, 1.05, tuple(c + (.05, .40)), .7, "spirale", 1.4, ombre=(.36, .26, .62))
    f = c + (.10, .42)
    halo(T, f, .62, (.62, .16, 1.05), 1.15, 2.2)
    halo(T, f, .34, (1.0, .45, 1.4), .75, 1.8)
    M_ = (.78, .26, 1.0)
    g = np.random.default_rng(4)
    L_ = [([c + (x * .55, -.05), c + (x * 1.25 - .02, .22), c + (x * .95 + .05, h * .62), c + (x * .55 + .14 + dx, h)], [w * .75, w, w * .55, .004]) for x, h, w, dx in ((-.20, .72, .13, -.12), (-.10, .98, .17, -.03), (.02, 1.20, .20, .02), (.13, .94, .17, .06), (.24, .66, .13, .14))]
    feu_noir(T, L_, M_, 5, .13, 1.15, 1, .5, 1.24)
    sujet(T, im, (1.3, .5, 2.5), (1.6, 1.2, 2.5), 1.55, .8, 1.2)
    L_ = [([c + (x * .8, -.04), c + (x * 1.5, .12), c + (x * 1.1 + .02, h * .6), c + (x * .9 + dx, h)], [w * .8, w, w * .5, .004]) for x, h, w, dx in ((-.16, .40, .075, -.08), (-.03, .52, .085, .03), (.11, .42, .075, .09))]
    feu_noir(T, L_, M_, 9, .08, 1.15, .97, .15, 1.4)
    etincelles(T, 46, f, 1.0, (.75, .28, 1), 6, 84, .7, .0055, .05, 2.2)
    fini(T, "I158")


def i159():
    """Flamme d'ombre : une main de fer serre une flamme noire au coeur blanc."""
    base_()
    acier("plaq", (.085, .080, .105), .28, .26, 3.4, bump=.55, edge=2.6, ao=10)
    o, b = main_fer("plaq", "noir", "bronze", ((-20, 38, 42), (-14, 32, 40), (-14, 32, 40), (-20, 38, 42)), (-40, -14, 14, 40), ((-70, -10), (24, 40)), L=19.5, r=4.9, paume=1)
    TR = (((0, 0, 8), (0, 0, 0), 1), ((0, 0, 0), (-14, 0, 8), 1), ((1, 0, -25), (0, 6, 0), .74))
    tr(o, *TR)
    doigts, reste = o[:45], o[45:]
    c3 = place_pts(np.array([(0., -10, 14)]), *TR)[0]
    point(c3 + (0, -2, 0), (1, .36, .62), 55, 6)
    vue(56, 32)
    lumiere((.96, .95, 1), 3.6, (1, .12, .42), 7, (.80, .55, 1), 8, (.080, .070, .110))
    im, ia = photo(reste, 56), photo(doigts, 64)
    pl = proj([c3])[0]
    T = Toile()
    decor(T, (.70, .08, .34), 159, .85, tuple(pl + (0, .3)), .75, "spirale", 1.5, ombre=(.32, .18, .52))
    halo(T, pl + (0, .22), .72, (.85, .06, .32), .70, 1.8)
    sujet(T, im, (2.0, .35, .90), (1.4, 1.0, 2.3), 1.55, .90, 1.3)
    M_ = (1.0, .10, .42)
    F_ = [([pl + (x * .4, -.16), pl + (x * 1.25, .06), pl + (x * 1.2 + dx * .3, h * .55), pl + (x * .8 + dx, h)], [w * .7, w, w * .6, .004]) for x, h, w, dx in ((-.36, .84, .17, -.26), (-.20, 1.16, .21, -.12), (.0, 1.40, .24, .06), (.20, 1.12, .21, .16), (.36, .80, .17, .28))]
    halo(T, pl + (0, .50), .60, (1.1, .07, .44), .72, 2.2)
    feu_noir(T, F_, M_, 5, .13, 1.35, 1, .6, 1.24)
    BLANC = [(0, (.02, .001, .008)), (.14, (.50, .02, .16)), (.34, (2.0, .38, .90)), (.58, (2.9, 1.8, 2.3)), (1, (3.4, 3.2, 3.3))]
    halo(T, pl + (0, .06), .34, (1.6, .28, .72), .9, 1.7)
    feu(T, [([pl + (x, -.15), pl + (x * 1.5, .02), pl + (x * 1.1 + dx * .4, h * .55), pl + (x * .6 + dx, h)], [w * .8, w, w * .5, .003]) for x, h, w, dx in ((-.10, .42, .11, -.07), (.0, .74, .145, .02), (.11, .48, .11, .09))], BLANC, 8, .07, 1.0, 3, .24, .5)
    sujet(T, ia, (2.6, .55, 1.15), (2.4, .8, 1.5), 1.25, .50, 1.4)
    etincelles(T, 44, pl + (0, .3), .95, (1, .16, .50), 6, 88, .7, .0055, .05, 2.2)
    fini(T, "I159")


def i160():
    """Tempete montante : un nuage d'orage deborde de son flacon."""
    base_()
    verre("verre", (.88, .95, 1), 1.0)
    mk("mer", (.006, .030, .075), .12, lo=.4, hi=2.2, edge=1.0, bump=.6, bump_scale=.8)
    gemme("aigue", (.01, .10, .26), (.10, .55, .95), (.80, .96, 1), 2.0, .06, .05, .5)
    pr = [(.01, -36), (16, -35.4), (26, -31), (32, -22), (34, -11), (31.5, 1), (24, 11), (15, 18), (11, 24), (10.4, 34), (11, 38), (15, 40.5), (15.4, 43), (12.4, 44.5)]
    v_ = [lathe(pr, 72, M["verre"], cap=False)]
    li = [(.01, -34.2), (15.6, -33.8), (24.6, -29.6), (30.0, -22), (24, -22), (18, -22), (12, -22), (6, -22), (.01, -22)]
    l = lathe(li, 72, M["mer"])                              # la houle au fond
    P = getV(l)
    P[:, 2] += np.where(P[:, 2] > -22.5, P[:, 0] * .10 + 1.3 * np.sin(P[:, 0] * .30 + P[:, 1] * .22) + .6 * np.sin(P[:, 0] * .62 - P[:, 1] * .4), 0)
    setV(l, P)
    dedans = lathe([(.01, -34.5)] + [(r - 1.6, z) for r, z in pr[1:12]] + [(.01, 40)], 72, M["mer"])
    m = [place(lathe([(9.8, 0), (13.4, .8), (13.8, 3.0), (12.6, 5.0), (10.2, 5.4)], 48, M["argent"], cap=False), (0, 0, 18.5)), bague(38.4, 14.4, 2.6, "argent", 48)]
    for i in range(2):                                      # griffes d'argent sur les flancs : la panse reste degagee
        a = -.34 if i else PI + .34
        c, s = math.cos(a), math.sin(a)
        m.append(tu([(c * 13, s * 13, 20), (c * 24, s * 24, 14), (c * 34, s * 34, 0), (c * 36, s * 36, -14), (c * 31, s * 31, -29), (c * 34, s * 34, -41), (c * 41, s * 41, -44)], [2.0, 2.4, 2.8, 2.8, 3.0, 3.4, .8], 12, "argent", 50))
        m.append(H.blob((c * 37.6, s * 37.6, -8), (3.6, 3.6, 4.6), "aigue", sub=3))
    m.append(tore(31, 2.4, "argent", (0, 0, -34), (0, 0, 0)))
    m += serti((0, -14.4, 21), 4.2, "aigue", "argent", griffes=4)
    TR = (((0, 0, 10), (0, 0, 0), 1), ((0, 0, 0), (8, 0, 0), 1), ((-3, 0, -15), (0, 11, 0), 1.07))
    tr(v_ + [l, dedans] + m, *TR)
    vue(56, 32, 4)
    lumiere((.95, .97, 1), 3.4, (.30, .52, 1), 9, (1, .86, .50), 7, (.075, .09, .135))
    dd = photo([dedans], 16).a
    il, iv = photo([l], 48), photo_v(v_, 72)
    im = photo(m, 64)
    T = Toile()
    decor(T, (.20, .36, .72), 160, 1.0, (0, .3), .85, "spirale", 1.6, ombre=(.22, .28, .50))
    N_ = [(0, (.008, .010, .035)), (.25, (.026, .040, .12)), (.50, (.085, .135, .32)), (.74, (.30, .45, .82)), (1, (1.25, 1.5, 2.1))]
    CR = (1, .84, .34)
    ch, pa, me = pt((0, 0, 44), *TR), pt((0, 0, -8), *TR), pt((0, 0, -22), *TR)
    halo(T, pa, .95, (.16, .36, .95), .75, 1.8)
    nuee(T, [(ch[0] - .22, ch[1] + .10, .15), (ch[0] + .24, ch[1] + .09, .16), (ch[0] + .02, ch[1] + .14, .19), (ch[0] - .05, ch[1] + .03, .13)], N_, 41, (-.45, .85), .95)
    # l'orage enferme : ciel, nuee eclairee de l'interieur, eclairs jusqu'a l'eau
    D0 = T.C.copy()
    y = (Y - me[1]) - .19 * (X - me[0])
    T.C = rampe(np.clip(y / .85, 0, 1), [(0, (.07, .36, .70)), (.25, (.030, .13, .36)), (.6, (.010, .030, .11)), (1, (.006, .012, .045))]) * (1 + .6 * bruit(X * 2.2, y * 7, 3, 21))[..., None]
    halo(T, me, .50, (.12, .45, .85), .4, 1.6, .4)
    nuee(T, [(pa[0] - .36, pa[1] + .30, .22), (pa[0] + .40, pa[1] + .30, .22), (pa[0] + .04, pa[1] + .42, .26), (pa[0] + .07, pa[1] + .66, .17)], N_, 31, (-.45, .85))
    halo(T, pa + (.02, .22), .24, (1.5, .9, .30), .55, 1.7)
    nuee(T, [(pa[0] - .46, pa[1] + .13, .18), (pa[0] + .47, pa[1] + .16, .18), (pa[0] - .17, pa[1] + .18, .21), (pa[0] + .20, pa[1] + .19, .20)], N_, 35, (-.45, .85), plus=.34 * np.exp(-(np.hypot(X - pa[0] - .02, Y - pa[1] - .06) / .20) ** 2))
    sujet(T, il, (.5, 1.0, 2.0), (.6, 1.1, 2.0), 1.7, 0, 1.2)
    halo(T, me + (-.07, -.04), .16, (2.0, 1.5, .5), .6, 1.4, .30)
    T.C = D0 * (1 - dd[..., None]) + T.C * dd[..., None]
    iv.N = iv.N * np.where(iv.N[..., 2:3] < 0, -1, 1)       # la surface de revolution a ses normales vers l'interieur
    iv.C = np.minimum(iv.C, 1.2)
    sujet(T, iv, (2.6, 3.8, 6.5), (3.2, 3.6, 5.2), .8, .30, .9, 1.4, 1.4, .06)
    fr = np.clip(1 - iv.N[..., 2], 0, 1) ** 2.2 * flou(iv.plein, 1)                      # le verre : un lisere clair, epais au bord
    T.ajoute(fr * (.55 + .45 * (iv.N[..., 1] * .6 - iv.N[..., 0] * .6)), (1.1, 1.5, 2.2))
    for a_, b_, w_, g_ in ((pa + (-.02, .34), me + (-.06, -.17), .017, 23), (pa + (.27, .24), me + (.36, .0), .010, 8), (pa + (-.28, .22), me + (-.40, -.05), .010, 14)):
        P_ = ligne_brisee(a_, b_, g_, .13, 4)                # de vrais traits d'eclair : francs, epais en haut, effiles vers l'eau
        q, u_, _ = trait_brise(P_, w_ * 2.1)
        T.ajoute(np.exp(-np.maximum(-q, 0) * 1.0) * (q > -8) * .10 + flou(sstep(0, .3, q), 9) * 1.1, (1.0, .62, .18))
        T.couvre(rampe(np.clip(q * 1.3, 0, 1), [(0, (1.5, .75, .12)), (.4, (2.6, 1.9, .6)), (1, (3.2, 3.1, 2.5))]), sstep(0, .22, q))
    sujet(T, im, (.8, 1.2, 2.4), (2.1, 1.7, .9), 1.50, .85, 1.2)
    e = pa + (-.45, .13)                                     # reflet franc du verre
    q, _, _ = trait([e + (-.05, -.20), e + (-.02, .04), e + (.13, .22)], [.004, .028, .004], 14)
    T.ajoute(np.clip(q * 1.6, 0, 1) * .8, (1.5, 1.8, 2.1))
    etincelles(T, 26, pa, 1.1, (1, .85, .4), 6, None, .7, .005, .035, 2.0, .4)
    fini(T, "I160")


def i161():
    """Fleau de liche : trois cranes en feu bleu au bout d'un manche d'os."""
    base_()
    mk("os_", (.400, .370, .300), .5, lo=.26, hi=1.9, edge=1.5, scale=.05, bump=.5, bump_scale=.6, cavity=.98, ao=12)
    lueur_("froid", (.20, .72, 1.0), 2.2)
    P0 = np.array((22., 0, 13.))
    o = []
    d = np.array((37., 0, -98.)) / np.hypot(37, 98)
    k = [fonte([limb([(0, 0, 4), (0, 0, -30), (0, 0, -66)], [5.2, 4.2, 5.0], 12), (mir(ell((5.2, 0, 7), (5.6, 5.4, 6.4))), 3), (mir(ell((4.4, 0, -70), (5.0, 5.0, 5.6))), 3)], "os_", .55, 16000, rug=.9, ech=3)]
    k.append(manche(-54, -24, 5.2, "cuir_n", 100, .8, .17))
    for z in (-20, -58):
        k.append(bague(z, 6.6, 2.4, "fer"))
    k.append(lathe([(.01, 22), (3, 20), (4.4, 15), (8.6, 12.4), (9.4, 9), (7.4, 5.6), (6.4, 3)], 24, M["fer"]))
    for i in range(6):
        a = i * PI / 3
        k.append(cone((math.cos(a) * 8.4, math.sin(a) * 8.4, 9), (math.cos(a), math.sin(a), .35), 8, 1.9, "acier"))
    k.append(tore(4.6, 1.5, "fer", (0, 0, 25)))
    o += oriente(k, -d, P0)
    an = P0 - d * 27
    CR = [((-31, -10, 21), 1.24, (-4, 0, 26), -14), ((-24, -18, -27), 1.36, (-6, 0, 16), 14), ((10, -16, -22), 1.06, (-4, 0, -20), -10)]
    cr = []
    for i, (p, s, r, rl) in enumerate(CR):
        q = [crane_hd("os_", s, .9)]
        q.append(place(lathe([(4.2, -2), (5.4, -1.2), (4.8, 1.4), (2.4, 3.0), (.01, 3.4)], 20, M["fer"]), (0, 2 * s, 11.6 * s)))
        for sg in (1, -1):                                  # regard
            q.append(H.blob((sg * 3.05 * s, -6.3 * s, -.55 * s), (1.5 * s, 1.0 * s, 1.25 * s), "froid", sub=2))
        for j_ in range(5):                                 # pointes de fer dans l'os
            a = math.radians(-70 + j_ * 35)
            q.append(cone((math.sin(a) * 6.8 * s, 3.5 * s, (4 + math.cos(a) * 7.0) * s), (math.sin(a), .15, math.cos(a)), 6.5 * s, 1.3 * s, "acier") if j_ != 2 else H.blob((0, 2 * s, 11.6 * s), 1, "fer", sub=1))
        pose(q, (0, 0, 0), r)
        pose(q, (0, 0, 0), (0, rl, 0))
        pose(q, p)
        cr.append(q)
        h = place_pts(np.array([(0., 2 * s, 14.5 * s)]), ((0, 0, 0), r, 1), ((0, 0, 0), (0, rl, 0), 1), (p, (0, 0, 0), 1))[0]
        m_ = (an + h) / 2 + ((-4, 0, 9), (-9, -3, -3), (6, -4, -2))[i]
        o += chaine([an, m_, h], 2.9, 1.15, "fer", 3 + i)
    TR = (((0, 0, 0), (0, 0, 0), 1.0), ((3, 0, 3), (0, 4, 0), 1))
    tr(o + sum(cr, []), *TR)
    vue(56, 32)
    lumiere((1, .96, .90), 3.6, (.18, .55, 1), 9, (.55, .82, 1), 8, (.085, .10, .14))
    tout = o + sum(cr, [])
    im = photo(tout, 72)
    T = Toile()
    decor(T, (.10, .46, .92), 161, 1.0, (-.2, .1), .8, "vague", ombre=(.18, .34, .54))
    SPE = [(0, (.002, .012, .03)), (.25, (.01, .09, .28)), (.55, (.05, .42, 1.1)), (.82, (.45, 1.35, 2.1)), (1, (1.5, 2.3, 2.6))]
    L_ = []
    g = np.random.default_rng(5)
    for (p, s, r, rl), sens in zip(CR, (118, 168, 60)):
        c = pt(p, *TR)
        halo(T, c, .42, (.05, .38, .95), .70, 1.7)
        for i in range(7):
            a = math.radians(sens + (i - 3) * 27)
            u, w = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
            l = s * g.uniform(.34, .50) * (1.15 - .10 * abs(i - 3))
            L_.append(([c + u * .10 * s, c + u * .22 * s + w * .02, c + u * l * .8 + w * .05 + (0, .04), c + u * l + (0, .12)], [.11 * s, .10 * s, .045 * s, .004]))
    feu(T, L_, SPE, 6, .10, .95, 2.8, .5, .5, .92)
    sujet(T, im, (.5, 1.3, 2.4), (1.0, 1.7, 2.4), 1.45, .85, 1.3)
    for (p, s, r, rl) in CR:
        for sg in (1, -1):
            e = pt((sg * 3.05 * s, -7.4 * s, -.55 * s), ((0, 0, 0), r, 1), ((0, 0, 0), (0, rl, 0), 1), (p, (0, 0, 0), 1), *TR)
            halo(T, e, .045 * s, (.25, 1.3, 2.4), 1.0, 1.4)
            halo(T, e, .015 * s, (1.8, 2.6, 3.0), .8, 1.4)
        c = pt(p, *TR)                                      # petites langues devant la machoire
        feu(T, [([c + (x, -.12 * s), c + (x * 1.3, -.03 * s), c + (x * 1.5, .10 * s)], [.020, .030 * s, .003]) for x in (-.17 * s, .17 * s)], SPE, 11, .05, .9, 4, .1, .4, .8)
    etincelles(T, 36, (-.2, .1), 1.0, (.3, .75, 1), 6, 95, .8, .005, .04, 2.1)
    fini(T, "I161")


def i162():
    """Dent de Nachor : la grande dent d'un ver, sculptee, ses runes roses veillent."""
    base_()
    mk("dent", (.360, .285, .180), .36, lo=.20, hi=1.7, edge=1.5, scale=.045, streak=(1, 1, .2), bump=.6, bump_scale=.7, cavity=.98, ao=13)
    mk("racine_", (.110, .050, .050), .5, lo=.26, hi=2.4, edge=1.3, bump=1.0, scale=.09, cavity=.98, ao=9)
    lueur_("rose", (1.0, .07, .38), 2.3)
    gemme("rubellite", (.20, .002, .05), (1, .08, .40), (1, .72, .86), 2.2, .06, .05, .5)
    S_ = spline(np.array([(-33, 0, -47), (-29, 0, -24), (-16, 0, 4), (8, 0, 28), (44, 0, 45)], float), 80)
    r_ = np.interp(np.linspace(0, 1, 80), [0, .25, .5, .75, .92, 1], [21, 21.5, 18, 11.5, 4.6, .5])
    v = Vol((-60, -26, -60), (50, 26, 52), .72)
    g = v.new()
    g.add(limb([tuple(p) for p in S_[::4]] + [tuple(S_[-1])], list(r_[::4]) + [.5], 60, ((0, 1, 0), .92)))
    T_ = np.gradient(S_, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    N_ = np.stack([-T_[:, 2], 0 * T_[:, 0], T_[:, 0]], 1)     # vers le dos de la dent (haut-gauche)
    # abscisse le long de la dent, pour graver des anneaux
    Q = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3).astype(np.float32)
    i_ = np.empty(len(Q), np.int32)
    Sx = S_[:, (0, 2)].astype(np.float32)
    for a in range(0, len(Q), 100000):
        i_[a:a + 100000] = np.argmin(((Q[a:a + 100000, None, ::2] - Sx[None]) ** 2).sum(-1), 1)
    t = (i_ / 79).reshape(v.n).astype(np.float32)
    an = np.arctan2(v.Y, ((Q - S_[i_]) * N_[i_]).sum(1).reshape(v.n))
    D = g.D + bruit_v(v, 9, 1.0, 5)
    for c, w, p in ((.235, .010, 1.7), (.275, .006, 1.0), (.655, .008, 1.2), (.690, .005, .8)):
        D = D + p * np.exp(-((t - c) / w) ** 2)
    D = D + .8 * np.exp(-((np.abs(np.sin(t * 60 + np.sin(an * 5) * .9))) / .28) ** 2) * sstep(.70, .74, t) * sstep(.95, .88, t)      # chevrons sculptes
    D = D - .9 * np.abs(np.sin(an * 4 + t * 7)) * sstep(.24, .16, t)
    D = D.astype(np.float32)
    o = [v.mesh(D, M["dent"], 70000)]
    for k_, tt in enumerate((.36, .47, .575)):               # runes
        i = int(tt * 79)
        s = float(r_[i] * .40)
        c, u, w = S_[i] + N_[i] * .5, T_[i], -N_[i]
        for L_ in SIGNES[(0, 2, 0)[k_]]:
            q = np.array(L_, float)
            q = np.concatenate([a + (b - a) * np.linspace(0, 1, 8)[:-1, None] for a, b in zip(q, q[1:])] + [q[-1:]])
            P = v.onto(D, np.array([c + (w * z + u * x * 1.25) * s for x, z in q]), (0, -1, 0), .1, 45)
            o.append(tu(P, np.r_[.6, np.full(len(P) - 2, 1.15), .6], 7, "rose", len(P)))
    for sg, tt in ((1, .315), (-1, .61)):                    # deux lignes de lumiere qui ceignent la dent
        i = int(tt * 79)
        a = np.linspace(-1, 1, 30)
        P = v.onto(D, np.array([S_[i] + N_[i] * (q * r_[i] * .96) + T_[i] * (3.0 * sg * (1 - q * q)) for q in a]), (0, -1, 0), .1, 45)
        o.append(tu(P, .8, 7, "rose", 30))
    # le collet : gencive petrifiee, cercle de bronze, cordons et breloques
    f = fonte([limb([tuple(S_[0] - T_[0] * 12), tuple(S_[6])], [19, 22.6], 8, ((0, 1, 0), .92)), (ell(tuple(S_[0] - T_[0] * 14 + (5, 0, 0)), (17, 15, 9)), 5)], "racine_", .8, 16000, rug=3.2, ech=6, moins=[(ell(tuple(S_[0] - T_[0] * 22 + (-6, -8, 0)), (8, 9, 6)), 3)])
    o.append(f)
    for tt, rr, m in ((.115, 23.4, "bronze"), (.175, 22.8, "bronze")):
        i = int(tt * 79)
        a = np.linspace(0, 2 * PI, 70)
        P = S_[i] + np.outer(np.cos(a) * rr, N_[i]) + np.outer(np.sin(a) * rr * .95, (0, 1, 0))
        o.append(tu(P, 2.0, 10, m))
    for j_ in range(7):
        a = -PI + j_ * PI / 6
        i = int(.145 * 79)
        o.append(H.blob(tuple(S_[i] + N_[i] * math.cos(a) * 23.6 + np.array((0, 1, 0)) * math.sin(a) * 22.4), 2.5, "rubellite" if j_ % 2 else "bronze", sub=3))
    for j_, (x, l) in enumerate(((-6, 19), (1, 27), (8, 16))):   # petites dents pendues
        p = S_[11] + -N_[11] * 20 + (x * .8, -8 + abs(x) * .3, -x * .3)
        o.append(tu([p, p + (0, -1, -l * .6)], .7, 6, "cuir_n", 8))
        o.append(cone(p + (0, -1, -l * .55), (.1, 0, -1), 12, 2.6, "dent", (.2, 0, 0)))
        o.append(H.blob(tuple(p + (0, -1, -l * .55)), 2.0, "bronze", sub=2))
    h = np.random.default_rng(3)
    for tt in np.linspace(.30, .90, 13):                     # dentelure du tranchant interieur
        i = int(tt * 79)
        o.append(cone(S_[i] - N_[i] * r_[i] * .92, -N_[i] + T_[i] * .7, (2.2 + r_[i] * .34) * h.uniform(.8, 1.2), 1.0 + r_[i] * .085, "dent"))
    TR = (((0, 0, 1), (0, 0, 0), .98), ((0, 0, 0), (0, 0, 8), 1))
    tr(o, *TR)
    vue(56, 32)
    lumiere((1, .95, .86), 3.6, (1, .18, .52), 8, (.62, .62, 1), 8, (.10, .085, .12))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.85, .16, .46), 162, .95, (.05, -.05), .85, "spirale", 1.4, ombre=(.42, .20, .46))
    for R, n, l, op in ((1.16, 26, .30, .75), (.88, 20, .22, .55), (.64, 15, .16, .38)):     # au fond : la gueule du ver, cercles de dents
        m = np.zeros((S, S), np.float32)
        for i in range(n):
            a = i * 2 * PI / n + R * 3
            u = np.array((math.cos(a), math.sin(a)))
            q, _, _ = trait([u * R, u * (R - l)], [.062 * R, .004], 8)
            m = np.maximum(m, np.clip(q, 0, 1))
        T.couvre(np.array((.10, .024, .060)) + np.array((.34, .13, .20)) * (m ** 1.2)[..., None], sstep(0, .18, m) * op)
    T.assombrit(sstep(.55, .05, np.hypot(X, Y)) * .55)
    halo(T, (.0, .0), .50, (.75, .06, .32), .55, 1.6)
    sujet(T, im, (2.0, .45, 1.1), (1.3, 1.2, 2.3), 1.45, .95, 1.3)
    for tt in (.36, .47, .575):
        halo(T, pt(tuple(S_[int(tt * 79)] + (0, -14, 0)), *TR), .13, (1.5, .16, .72), .60, 1.5)
    reflet(T, pt((43, 0, 44.5), *TR), .04, (3.0, 2.3, 2.6), .9)
    etincelles(T, 30, (0, 0), 1.0, (1, .28, .60), 6, 80, 1.0, .005, .035, 2.0, .3)
    fini(T, "I162")


def i163():
    """Sceptre de Raila : une fleur de cristal eclot au bout d'un sceptre de glace."""
    base_()
    gemme("glace", (.010, .13, .30), (.20, .68, .96), (.90, 1, 1), 1.2, .050, .07, .6)
    gemme("lilas", (.09, .020, .30), (.52, .28, 1.0), (.95, .86, 1), 1.9, .06, .06, .6)
    lueur_("pollen", (.92, .78, 1.0), 2.2)
    mk("blanc", (.560, .620, .720), .20, 1.0, lo=.34, hi=1.7, edge=1.8, cool=.1, ao=7, scale=.08, cavity=.9, bump=.2)
    fl = []

    def petale_(L, w, mat, ouv, creux, h=2.0):
        """Petale taille en facettes, une arete au milieu, qui s'ouvre de ouv degres."""
        p = [(-.9, 0), (-w * .55, L * .24), (-w, L * .54), (-w * .70, L * .80), (0, L), (w * .70, L * .80), (w, L * .54), (w * .55, L * .24), (.9, 0)]
        k = plat(p, h, mat, (), .30, .5, 5000, .35, .25, lis=0)
        V_ = getV(k)
        V_[:, 1] += creux * (V_[:, 2] / L) ** 2 * L - np.abs(V_[:, 0]) * .30
        setV(k, V_)
        return place(k, (0, 0, 0), (ouv, 0, 0))
    for n, L, w, m, ouv, cr, a0 in ((6, 43, 12.5, "glace", 74, .16, 0), (6, 33, 10.0, "glace", 54, .10, 30), (6, 21, 7.2, "lilas", 34, .02, 8)):
        for i in range(n):
            fl.append(place(petale_(L, w, m, ouv, -cr), (0, 0, 0), (0, 0, a0 + i * 360 / n)))
    fl.append(place(taille(17, 5.0, 4, "lilas", 5), (0, 0, 9)))
    for i in range(9):                                      # etamines
        a = i * 2 * PI / 9
        u = np.array((math.cos(a), math.sin(a), 0))
        fl.append(tu([u * 2, u * 6 + (0, 0, 11), u * 11 + (0, 0, 17)], [.6, .5, .4], 6, "blanc", 12))
        fl.append(H.blob(tuple(u * 11.4 + (0, 0, 17.6)), 1.5, "pollen", sub=2))
    fl.append(lathe([(4.0, -14), (6.0, -10), (9.0, -4), (10.5, 0), (7, 1.6), (.01, 1)], 12, M["blanc"], smooth=False))
    ax = np.array((-.16, -.76, .62))
    oriente(fl, ax, (0, -6, 38), (1, 0, 0))
    o = fl
    o.append(H.limb([(0, -2, 30), (0, 1, 12), (0, 0, -40), (0, 0, -92)], [5.0, 4.0, 4.0, 3.4], "glace", 8, 60, .5))
    t = np.linspace(0, 1, 160)                               # deux rameaux d'argent s'enroulent
    for f in (0, PI):
        a = f + t * 2 * PI * 3.0
        R = np.interp(t, [0, .1, .9, 1], [6.5, 5.4, 4.8, 4.0])
        o.append(tu(np.stack([np.cos(a) * R, np.sin(a) * R, 26 - 112 * t], 1), np.interp(t, [0, .5, 1], [1.9, 1.5, .9]), 10, "blanc"))
    for s, z, l in ((1, 16, 25), (-1, 4, 23), (1, -12, 17)):   # feuilles de glace
        k = plat([(-.6, 0), (-4.4, l * .4), (-3.4, l * .72), (0, l), (3.4, l * .72), (4.4, l * .4), (.6, 0)], 1.8, "glace", (), .4, .45, 3500, .35, .2, lis=0)
        o.append(place(k, (s * 4, -2, z), (12, s * 58, 0)))
    for z in (-30, -60):
        o.append(bague(z, 6.4, 2.4, "blanc"))
    o.append(place(taille(20, 5.4, 6, "lilas", 5), (0, 0, -100), (180, 0, 0)))
    TR = (((0, 0, 0), (0, 0, 0), 1), ((7, 0, -7), (0, -26, 0), .87))
    tr(o, *TR)
    vue(56, 32)
    lumiere((.97, .98, 1), 3.4, (.45, .60, 1), 8, (.75, .92, 1), 9, (.085, .11, .16))
    im = photo(o, 84)
    T = Toile()
    c = pt((0, -8, 44), *TR)
    decor(T, (.36, .52, .98), 163, 1.0, tuple(c), .8, "rayons", ombre=(.30, .30, .70))
    halo(T, c, .70, (.30, .42, 1.0), .65, 1.6)
    for i in range(6):                                      # givre : une etoile de neige derriere la fleur
        a = math.radians(i * 60 + 16)
        u, w = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        for P in ([c + u * .1, c + u * .98], [c + u * .66, c + u * .84 + w * .13], [c + u * .66, c + u * .84 - w * .13], [c + u * .80, c + u * .93 + w * .08], [c + u * .80, c + u * .93 - w * .08]):
            q, _, _ = trait(P, [.012, .003], 8)
            T.ajoute(np.clip(q * 1.5, 0, 1) * .55, (.8, 1.2, 2.0))
    sujet(T, im, (1.0, 1.1, 2.4), (1.0, 1.7, 2.4), 1.15, .90, 1.4)
    p = pt(tuple(np.array((0, -6, 38)) + ax / np.linalg.norm(ax) * 16), *TR)
    halo(T, p, .17, (1.5, 1.0, 2.6), .75, 1.5)
    reflet(T, p, .045, (2.6, 2.3, 3.0), .8)
    r = np.random.default_rng(7)
    for i in range(40):
        halo(T, r.uniform(-1, 1, 2), r.uniform(.004, .012), (1.6, 1.9, 2.7), r.uniform(.4, 1.1), 1.8)
    fini(T, "I163")


def i164():
    """Cree-failles : la dague ouvre le ciel comme une etoffe."""
    base_()
    acier("nuit_", (.050, .030, .085), .24, .28, 3.6, bump=.4, edge=2.7)
    acier("fil_v", (.300, .220, .400), .20, .34, 2.1, bump=.25)
    lueur_("magenta", (1.0, .20, .80), 2.1)
    out = [(-7, 8), (-15, 14), (-11, 26), (-14, 40), (-8.5, 52), (-10.5, 66), (0, 100), (6.5, 72), (4.5, 60), (9.5, 50), (6.0, 38), (11, 26), (8.5, 16), (7, 8)]
    trou = [(math.cos(a) * 4.4 - 1, 25 + math.sin(a) * 6.8) for a in np.linspace(0, 2 * PI, 19)[:-1]]
    o = plat(out, 3.6, "nuit_", [trou], .50, .45, 26000, .35, .45, lis=0, fil=(3.6, "fil_v"))
    a = np.linspace(0, 2 * PI, 50)
    o.append(tu(np.stack([np.cos(a) * 4.6 - 1, 0 * a - 2.2, 25 + np.sin(a) * 7.0], 1), 1.0, 8, "magenta"))
    o.append(trx([(-1, 34), (-2.4, 48), (-1.2, 62), (0, 88)], [.4, 1.5, 1.2, .2], "magenta", -3.8, 40))
    for s in (1, -1):                                       # garde : deux ailerons brises
        k = plat([(1, -2), (3, 7), (12, 10), (21, 19), (20, 8), (30, 8), (21, 0), (24, -9), (13, -4)], 3.0, "nuit_", (), .6, .45, 6000, .6, .4, lis=0, fil=(2.2, "fil_v"))
        o += k if s > 0 else retourne(k)
        o.append(trx([(s * 5, 2), (s * 14, 4), (s * 22, 5)], [.3, 1.1, .2], "magenta", -3.4, 14))
    o.append(fonte([ell((0, 0, 1), (6.4, 5.4, 6.4))], "fil_v", .45, 3000, rug=.25))
    gemme("amethyste", (.10, .004, .16), (.80, .12, .95), (1, .75, 1), 2.4, .06, .05, .5)
    o += serti((0, -4.8, 1), 4.6, "amethyste", "fil_v", griffes=4)
    o += poignee(-34, -5, 4.0, "cuir_n", "fil_v", "pointe")
    TR = (((0, 0, -30), (0, 0, 0), 1), ((0, 0, 0), (-8, 0, -14), 1), ((11, 0, -9), (0, -44, 0), .84))
    tr(o, *TR)
    vue(56, 32)
    lumiere((1, .95, .95), 3.7, (1, .20, .85), 10, (.60, .50, 1), 8, (.10, .075, .15))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.36, .14, .72), 164, 1.0, (-.2, .2), .8, "vague", ombre=(.24, .20, .58))
    p = pt((0, 0, 92), *TR)                                 # la pointe
    P_ = [(-.90, -.98), (-.66, -.40), tuple(p + (-.03, .02)), (-.02, .74), (.52, 1.04)]
    W_ = [.05, .23, .30, .20, .03]
    jx = .085 * bruit(X * 5.5, Y * 5.5, 3, 5, True) + .03 * bruit(X * 14, Y * 14, 2, 6)
    jy = .085 * bruit(X * 5.5, Y * 5.5, 3, 8, True) + .03 * bruit(X * 14, Y * 14, 2, 9)
    q, t, _ = trait(P_, W_, 40, jx, jy)
    q2, _, _ = trait(P_, [w * 1.35 + .03 for w in W_], 40, jx * .5, jy * .5)
    T.ajoute(flou(np.clip(q, 0, 1), 30) * .9, (1.0, .16, .85))
    T.couvre(np.array((.030, .008, .055)) * np.ones((S, S, 1)), sstep(0, .10, q2) * .85)      # levres sombres de la dechirure
    n1, n2 = bruit(X * 2.2, Y * 2.2, 5, 21), bruit(X * 4.2 + 3, Y * 4.2, 5, 25)             # l'autre cote : une nebuleuse
    neb = rampe(np.clip(.36 + n1 * 1.0 + n2 * .5, 0, 1), [(0, (.010, .002, .030)), (.35, (.10, .012, .22)), (.6, (.62, .05, .60)), (.8, (1.5, .30, .95)), (1, (2.4, 1.3, 1.6))])
    r = np.random.default_rng(6)
    et = np.zeros((S, S), np.float32)
    for i in range(130):
        c = r.uniform(-1, 1, 2)
        et = np.maximum(et, np.exp(-(np.hypot(X - c[0], Y - c[1]) / r.uniform(.003, .010)) ** 2))
    m = sstep(-.01, .03, q)
    T.couvre(neb + et[..., None] * np.array((2.4, 2.0, 2.8)), m)
    T.ajoute(np.exp(-(np.abs(q) / .055) ** 1.4) * (q > -.5) * 1.5, (2.0, .55, 1.7))
    T.ajoute(np.exp(-(np.abs(q) / .018) ** 2) * (q > -.5) * 1.3, (2.6, 1.9, 2.6))
    g = np.random.default_rng(9)
    for i in range(20):                                     # morceaux du monde qui se detachent
        k = g.uniform(.08, .92)
        c = np.array([np.interp(k, np.linspace(0, 1, 5), [q_[j_] for q_ in P_]) for j_ in (0, 1)])
        s = g.choice((-1, 1))
        c = c + np.array((.72, -.52)) * s * (np.interp(k, np.linspace(0, 1, 5), W_) + g.uniform(.03, .20))
        eclat_plan(T, c, g.uniform(.022, .062), 40 + i, (.13, .055, .22), 1.0, (1.1, .25, .95))
    sujet(T, im, (2.2, .55, 1.9), (1.2, 1.0, 2.4), 1.50, .90, 1.2)
    halo(T, p, .20, (2.2, .70, 1.9), 1.0, 1.4)
    reflet(T, p, .055, (3.0, 2.3, 3.0), 1.0)
    for i, a in enumerate((70, 160, 235)):
        a = math.radians(a)
        foudre(T, p, p + .42 * np.array((math.cos(a), math.sin(a))), (1, .25, .85), .006, 13 + i, 2, .2, .7, (1, .8, 1))
    etincelles(T, 34, p, .9, (1, .30, .85), 6, None, .7, .005, .05, 2.0, .3)
    fini(T, "I164")


def i165():
    """Foyer d'horizon : une longue-vue bleue et or braquee sur l'horizon."""
    base_()
    mk("email", (.010, .045, .200), .20, .35, lo=.32, hi=2.8, edge=1.6, bump=.2, scale=.05, cavity=.95)
    lueur_("etoile_", (1.0, .80, .38), 1.8)
    gemme("lentille", (.01, .07, .22), (.12, .55, 1), (1, .92, .70), 1.8, .035, .04, .2)
    o = []
    # trois fuseaux qui coulissent, du plus fin (oeilleton) au plus large (objectif)
    o.append(lathe([(8.2, -58), (8.2, -26)], 48, M["email"], cap=False))
    o.append(lathe([(11.4, -30), (11.4, 6)], 48, M["email"], cap=False))
    o.append(lathe([(14.8, 0), (14.8, 34), (17.5, 44), (19.5, 52)], 56, M["email"], cap=False))
    for z, r, h in ((-27, 10.6, 3.2), (-32.5, 8.8, 1.2), (2, 14.0, 3.4), (-4, 12.0, 1.2), (7.5, 15.2, 1.2), (33, 15.6, 1.6), (37, 16.4, 1.0)):
        o.append(bague(z, r, h, "or_", 56))
    o.append(lathe([(17.6, 50), (21.6, 50.6), (22.6, 53.5), (22.0, 57.5), (19.0, 58.4), (17.6, 56.5), (17.2, 52)], 64, M["or_"], cap=False))
    o.append(place(H.blob((0, 0, 0), (18.2, 18.2, 5.0), "lentille", sub=5), (0, 0, 53)))
    for i in range(16):                                     # couronne de l'objectif
        a = i * PI / 8
        o.append(cone((math.cos(a) * 21.4, math.sin(a) * 21.4, 54), (math.cos(a), math.sin(a), .25), 7.0 if i % 2 else 4.0, 1.7, "or_"))
    o.append(lathe([(.01, -63.5), (5.0, -64), (7.0, -66.5), (11.4, -65.5), (12.4, -62), (10.8, -57), (8.2, -56)], 48, M["or_"], cap=False))
    # constellations incrustees : points et filets d'or
    g = np.random.default_rng(5)

    def cy(a, z):
        r = np.interp(z, [-58, -30.1, -30, 0, .1, 34, 44, 52], [8.2, 8.2, 11.4, 11.4, 14.8, 14.8, 17.5, 19.5]) + .15
        a = math.radians(a)
        return np.array((math.sin(a) * r, -math.cos(a) * r, z))
    for L_ in ([(-60, 12), (-28, 20), (-10, 13), (18, 22), (40, 29)], [(-28, 20), (-34, 30)], [(18, 22), (30, 12)], [(-50, -22), (-20, -12), (14, -19), (44, -9)], [(-20, -12), (-8, -24)], [(-40, -50), (0, -42), (36, -52)]):
        for (a0, z0), (a1, z1) in zip(L_, L_[1:]):
            o.append(tu([cy(a0 + (a1 - a0) * t, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 8)], .42, 6, "or_", 8))
        for a0, z0 in L_:
            o.append(H.blob(tuple(cy(a0, z0)), g.uniform(1.2, 2.0), "etoile_", sub=2))
    # viseur secondaire et molette
    k = [lathe([(.01, -14), (3.4, -14), (4.4, -11), (3.2, -9), (3.2, 10), (4.8, 13), (4.4, 16), (.01, 15.4)], 28, M["or_"])]
    k.append(H.blob((0, 0, 15.6), (3.4, 3.4, 1.2), "lentille", sub=3))
    o += pose(k, (-15.5, -9.5, -4))
    for z in (-10, 3):
        o.append(tu([(-8, -6, z), (-15.5, -9.5, z)], 1.8, 8, "or_", 6))
    o.append(place(lathe([(.01, -2), (6.0, -2), (6.6, -1), (6.6, 1), (6.0, 2), (.01, 2.4)], 14, M["or_"], smooth=False), (15.5, -5, -18), (0, 72, 20)))
    d = np.array((.70, -.40, .47))
    oriente(o, d, (0, 0, 0), (-.3, -1, .35))
    TR = (((-4, 0, -2), (0, 0, 0), .86),)
    tr(o, *TR)
    vue(56, 34)
    lumiere((1, .95, .86), 3.7, (.30, .55, 1), 8, (1, .58, .22), 10, (.095, .11, .16))
    im = photo(o, 72)
    T = Toile()
    lx = place_pts((d / np.linalg.norm(d) * 58)[None], *TR)[0]
    l_ = proj([lx])[0]
    so = np.array((.78, -.06))                               # le soleil au ras du monde
    hz = -.12 - .10 * (X - .1) ** 2 - Y                      # > 0 sous l'horizon (courbe de la terre)
    n1 = bruit(X * 1.5 + bruit(X * 2, Y * 2, 3, 4), Y * 5.5, 5, 3)
    h_ = np.clip(-hz, 0, 2)
    ciel = rampe(np.clip(h_ * .95 + n1 * .16, 0, 1), [(0, (1.35, .52, .13)), (.10, (.85, .25, .12)), (.26, (.26, .10, .19)), (.5, (.040, .055, .19)), (1, (.010, .018, .070))])
    T.C = (ciel * (.55 + .75 * np.exp(-(np.hypot((X - so[0]) / 1.5, (Y - so[1])) / .75) ** 1.5))[..., None]).astype(np.float32)
    n2 = bruit(X * 2.5, Y * 26 / (1 + 3 * np.clip(hz, 0, 1)), 4, 8)
    mer = np.array((.008, .022, .060)) + np.array((.05, .085, .15)) * np.clip(n2 + .2, 0, 1)[..., None] + np.array((1.5, .60, .15)) * (np.exp(-((X - so[0]) / (.12 + .6 * np.clip(hz, 0, 1))) ** 2) * np.clip(.35 + n2 * 1.8, 0, 1))[..., None]
    T.couvre(mer, sstep(-.004, .006, hz))
    T.C = pinceau(T.C.astype(np.float32), 5, 6)
    T.ajoute(np.exp(-(hz / .012) ** 2) * (.35 + 1.4 * np.exp(-((X - so[0]) / .7) ** 2)), (1.8, .95, .35))
    halo(T, so, .10, (3.2, 2.3, 1.2), 1.4, 2.0)
    halo(T, so, .42, (1.5, .62, .15), .9, 1.4)
    r = np.random.default_rng(3)
    for i in range(60):
        c = r.uniform((-1, .12), (1, 1))
        halo(T, c, r.uniform(.003, .009), (1.5, 1.7, 2.4), r.uniform(.3, 1.3), 1.6)
    sujet(T, im, (.7, 1.1, 2.4), (2.6, 1.4, .5), 1.45, .85, 1.1)
    u = (so - l_) / (np.linalg.norm(so - l_) + 1e-6)
    halo(T, l_, .22, (1.5, .95, .40), .7, 1.5)
    reflet(T, l_ + (-.05, .06), .050, (3.0, 2.6, 2.0), 1.0)
    reflet(T, so, .055, (3.0, 2.4, 1.5), .9)
    fini(T, "I165")


def i166():
    """Impulsion cosmique : une galaxie prise dans une sphere, un anneau d'or autour."""
    base_()
    nacre("cosmos", 1.0, .5)
    lueur_("etoile_", (1.0, .80, .42), 2.0)
    R0 = 33.0
    q = ico(7, M["cosmos"])
    P = getV(q)
    N0 = P / np.linalg.norm(P, axis=1)[:, None]
    # la galaxie, vue de trois quarts, comme au fond d'une loupe
    x, z = N0[:, 0], N0[:, 2]
    c, s = math.cos(.42), math.sin(.42)
    a_, b_ = (x * c + z * s), (-x * s + z * c) / .60
    rr = np.hypot(a_, b_) + 1e-3
    th = np.arctan2(b_, a_)
    n1 = fbm(np.stack([a_ * 3.2, b_ * 3.2, 0 * x], 1), 5, 3)
    n2 = fbm(np.stack([a_ * 9, b_ * 9, 0 * x + 4], 1), 4, 7)
    n1, n2 = (n - n.mean() for n in (n1, n2))
    n1, n2 = n1 / (np.abs(n1).max() + 1e-6), n2 / (np.abs(n2).max() + 1e-6)
    ph = th * 2 + 5.4 * np.log(rr) + n1 * 1.4
    br_ = np.clip(.5 + .5 * np.cos(ph), 0, 1) ** 1.7 * np.exp(-(rr / .80) ** 2.4) * (1 + .9 * n2)
    pou = np.clip(.5 + .5 * np.cos(ph + 1.1), 0, 1) ** 5 * np.exp(-(rr / .8) ** 2)
    co = np.exp(-(rr / .17) ** 1.5)
    C = np.array((.004, .006, .030)) + np.outer(np.clip(.5 + n1, 0, 1) ** 2 * (1 - .6 * rr.clip(0, 1)), (.030, .016, .110))
    t_ = np.clip(rr / .85, 0, 1)[:, None]
    bras = (np.array((1.0, .34, .62)) * (1 - t_) + np.array((.16, .42, 1.0)) * t_)
    C = C + bras * (np.clip(br_, 0, 1.4) * 1.05)[:, None]
    C = C * (1 - .55 * np.clip(pou, 0, 1))[:, None] + np.outer(co, (1.0, .82, .58)) * 1.2
    g = np.random.default_rng(4)
    et = np.zeros(len(P))
    D_ = g.normal(size=(230, 3))
    D_[:, 1] = -np.abs(D_[:, 1])
    D_ /= np.linalg.norm(D_, axis=1)[:, None]
    for d in D_:
        k = np.maximum(1 - N0 @ d, 0)
        et = np.maximum(et, np.exp(-k / g.uniform(.00004, .00030)))
    C = C + np.outer(et, (1.0, .95, 1.0))
    bord = (1 - np.clip(-N0[:, 1], 0, 1)) ** 3
    C = C + np.outer(bord, (.10, .20, .62)) * .8
    lum = np.clip(C.max(1), 0, 3)
    C = np.clip(C, 0, 1)
    set_col(q, "peint", np.c_[C, .10 + 1.35 * lum].astype(np.float32))
    setV(q, N0 * R0)
    o = [q]
    # l'anneau : large bandeau grave, douze heures d'etoiles
    k = [lathe([(41.0, -3.0), (44.2, -4.2), (50.5, -4.2), (53.5, -3.0), (53.5, 3.0), (50.5, 4.2), (44.2, 4.2), (41.0, 3.0), (41.0, -3.0)], 120, M["or_"], cap=False)]
    k.append(tore(47.3, .9, "bronze", (0, 0, 4.0), (0, 0, 0), 1, 90))
    k[0].data.set_sharp_from_angle(angle=math.radians(30))
    for i in range(12):
        a = i * PI / 6
        u, w = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        k.append(H.blob(tuple(u * 47.3 + (0, 0, 4.4)), 2.6 if i % 3 == 0 else 1.6, "etoile_", sub=2))
        if i % 3 == 0:                                      # quatre pointes qui tiennent la sphere
            k.append(cone(u * 42, -u, 8.5, 2.6, "or_"))
            k.append(cone(u * 53, u, 13, 3.6, "or_"))
        else:
            k.append(cone(u * 53, u, 5, 2.0, "or_"))
        for f in (.33, .67):
            b = a + f * PI / 6
            v_ = np.array((math.cos(b), math.sin(b), 0))
            k.append(tu([v_ * 44.8 + (0, 0, 4.3), v_ * 49.8 + (0, 0, 4.3)], .55, 6, "bronze", 4))
    pose(k, (0, 0, 0), (0, 0, 22))
    oriente(k, (.36, -.66, .66), (0, 0, 0), (1, 0, 0))
    o += k
    h = [tore(40.0, 1.5, "or_", (0, 0, 0), (0, 0, 0), 1, 90)]   # second cercle, plus fin, croise
    for i in range(2):
        h.append(H.blob((math.cos(i * PI + .4) * 40, math.sin(i * PI + .4) * 40, 0), 3.4, "etoile_", sub=3))
    oriente(h, (-.72, -.46, .52), (0, 0, 0), (0, 0, 1))
    o += h
    TR = (((0, 0, 0), (0, 0, 0), .84),)
    tr(o, *TR)
    vue(55, 32)
    lumiere((1, .95, .86), 3.5, (.62, .34, 1), 8, (.38, .66, 1), 8, (.095, .095, .15))
    im = photo(o, 84)
    T = Toile()
    decor(T, (.40, .20, .88), 166, 1.0, (0, 0), .9, "spirale", 1.7, ombre=(.20, .24, .62))
    halo(T, (0, 0), .78, (.50, .18, .95), .60, 1.7)
    r = np.random.default_rng(3)
    for i in range(70):
        halo(T, r.uniform(-1, 1, 2), r.uniform(.003, .009), (1.7, 1.6, 2.4), r.uniform(.3, 1.3), 1.6)
    for R, kk in ((.76, .55), (.92, .40), (1.10, .28)):      # l'impulsion : ondes qui partent de la sphere
        anneau(T, (0, 0), R, .035, (.72, .40, 1), 1, kk, 5, .5)
    sujet(T, im, (1.6, .9, 2.4), (1.0, 1.5, 2.4), 1.30, .85, 1.0)
    halo(T, (0, 0), .13, (2.0, 1.4, 1.2), .55, 1.4)
    e = np.array((-.24, .27))
    halo(T, e, .10, (1.0, 1.1, 1.6), .40, 1.8, .7)           # reflet du verre
    b = proj(place_pts(np.array([getV(x_).mean(0) for x_ in h[1:]]), ))
    for p in b:
        reflet(T, p, .032, (2.9, 2.3, 1.4), .8)
    etincelles(T, 24, (0, 0), 1.0, (1, .78, .45), 6, None, .7, .005, .04, 1.8, .6)
    fini(T, "I166")


def i167():
    """Voile de la banshee : un voile fantome vert pale glisse sur un visage de pierre."""
    base_()
    roche("pierre_", (.300, .285, .265), .06)
    lueur_("larme", (.45, 1.0, .70), 2.2)
    spectre("voile", (.006, .060, .042), (.42, .95, .68), .62, -26, -62, .20)
    te = tete_pierre(False, True, True, (), .8, "pierre_", severe=.0)
    o = [te]
    for s in (1, -1):                                       # le regard qui luit, une larme qui coule
        o.append(H.blob((s * 10.8, -18.2, 3.2), (4.6, 2.4, 2.4), "larme", (0, 0, s * 18), 3))
    v = Vol((-40, -42, -58), (40, 40, 52), .85)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    F = v.new()                                             # le voile : une forme plus large que la tete, qui retombe
    F.add(ell((0, 6, 12), (29, 31, 32)))
    F.add(ell((0, 1, -12), (24.5, 24.5, 28)), 9)
    F.add(limb([(0, -22, 10), (0, -27.5, 0), (0, -31.5, -9)], [4.5, 4.4, 4.2]), 7)
    F.add(limb([(0, 3, -20), (0, 6, -58)], [25, 34]), 12)
    th = np.arctan2(Xv, -(Yv - 4))
    pl = 1.9 * np.abs(np.sin(th * 5.5 + .8 * np.sin(Zv * .06))) ** .8 * sstep(8, -30, Zv) + 1.1 * np.abs(np.sin(Zv * .22 + 2.6 * np.cos(th * 1.3) + Xv * .06)) * sstep(.25, .9, np.abs(th)) + .5 * np.sin(th * 13 + Zv * .1) * sstep(-10, -40, Zv)
    D = (F.D + pl).astype(np.float32)
    fente = (Xv + 1 - .16 * (Zv - 26) + 3.0 * np.sin(Zv * .13)) * .9          # le voile s'ouvre sur un cote du visage
    bas = -54 + 7 * np.sin(th * 3.1) - Zv
    R = np.maximum(np.where(Yv < 6, fente - 30 * sstep(24, 34, Zv), -9), bas)
    vo = [plaque(v, D, .2, 1.1, R, "voile", 40000, .5)]
    vo.append(etoffe([(12, 10, 34), (36, 8, 29), (52, 8, 12), (67, 8, -2), (90, 8, -4)], [10, 18, 21, 19, 10], "voile", 2.0, 1.5, 76, 101, .5, .5, 6))
    vo.append(etoffe([(-10, 12, 30), (-34, 10, 22), (-46, 8, -2), (-56, 8, -20), (-78, 8, -28)], [10, 18, 20, 18, 9], "voile", 2.0, 1.8, 70, 91, .5, .5, 9))
    kr = []                                                 # diademe d'argent terni qui tient le voile
    a = np.radians(np.linspace(-100, 100, 60))
    Pk = np.array([v.onto(D, [(0, 0, 25 - 3 * math.cos(q))], (math.sin(q), -math.cos(q), 0), 1.6, 55)[0] for q in a])
    kr.append(tu(Pk, 1.7, 9, "argent", 90))
    for i in (12, 21, 30, 39, 48):
        d = Pk[i] - (0, 6, Pk[i][2] - 3)
        d /= np.linalg.norm(d)
        kr.append(cone(Pk[i], d * .30 + np.array((0, 0, 1)), 15 if i == 30 else 9, 2.4, "argent"))
    gemme("perle", (.02, .18, .10), (.20, .95, .55), (.90, 1, .92), 2.2, .06, .05, .5)
    kr += serti(tuple(Pk[30] + (0, -1.0, 0)), 4.0, "perle", "argent")
    TR = (((0, 4, 7), (0, 0, 0), .92), ((0, 0, 0), (4, 0, 24), 1), ((0, 0, 0), (0, 5, 0), 1))
    tr(o + vo + kr, *TR)
    vue(56, 32)
    lumiere((1, .97, .92), 3.9, (.30, 1, .66), 8, (.60, 1, .84), 7, (.055, .075, .07))
    im = photo(o, 64)
    T = Toile()
    decor(T, (.08, .34, .26), 167, .62, (0, .1), .85, "vague", ombre=(.07, .18, .24))
    halo(T, (0, 0), .74, (.05, .40, .26), .34, 1.7)
    VERT = [(0, (.002, .02, .014)), (.25, (.01, .13, .085)), (.55, (.07, .48, .30)), (.85, (.42, 1.1, .75)), (1, (.95, 1.6, 1.3))]
    g = np.random.default_rng(3)
    for i in range(3):                                      # visages qui hurlent dans la brume, a peine
        cx, cy, r_ = ((-.70, .52, .24), (.74, .60, .21), (-.74, -.42, .20))[i]
        q = np.hypot((X - cx) / .74, Y - cy) / r_
        w = bruit(X * 5, Y * 5, 3, 30 + i)
        m = sstep(1.05, .55, q + w * .5) * .20
        for ex, ey, a_, b_ in ((-.30, .22, .20, .16), (.30, .22, .20, .16), (0, -.42, .17, .34)):
            m = m * (1 - np.exp(-(((X - cx) / r_ - ex) / a_) ** 2 - (((Y - cy) / r_ - ey) / b_) ** 2))
        T.ajoute(m, (.35, 1.05, .72))
    sujet(T, im, (.4, 1.4, .9), (.7, 1.7, 1.3), 1.45, .95, 1.6)
    for s in (1, -1):
        e = pt((s * 10.8, -21, 3.2), *TR)
        halo(T, e, .085, (.35, 2.0, 1.1), .95, 1.4)
        halo(T, e, .026, (1.8, 2.8, 2.2), .8, 1.4)
    iv = photo_v(vo, 96)
    for q in o:                                             # le voile derriere la tete reste derriere
        pass
    sujet(T, iv, (.6, 1.9, 1.3), (.9, 2.0, 1.6), 1.20, .20, 1.5, .9, .9, .74, 1.12)
    ik = photo(kr, 56)
    sujet(T, ik, (.7, 1.6, 1.2), (1.0, 1.8, 1.6), 1.45, .55, 1.1)
    for s in (1, -1):
        e = pt((s * 10.8, -24, 3.2), *TR)
        halo(T, e, .050, (.5, 2.0, 1.2), .55, 1.4)
    fumee(T, sstep(-.50, -1.0, Y + .14 * bruit(X * 2, Y * 2, 3, 4)), (.006, .035, .026), (.22, .62, .46), 7, 2.1, (-.4, .8), .85)
    etincelles(T, 26, (0, 0), 1.0, (.45, 1, .72), 7, 85, .9, .005, .035, 1.9, .3)
    fini(T, "I167")


def i168():
    """Sablier de Zhon : grand sablier d'or, le sable suspendu en plein vol."""
    base_()
    mk("sable_", (.900, .560, .160), .8, lo=.6, hi=1.4, edge=.3, bump=.8, bump_scale=2.6, ao=8, cavity=.6, emis=.22)
    lueur_("lumiere", (1.0, .70, .22), 1.7)
    gemme("ambre", (.30, .06, .0), (1, .42, .04), (1, .88, .45), 2.0)
    verre("verre", (.98, .95, .86), 1.0)
    p = spline([(1.9, 0, 0), (3.0, 3.0, 0), (9.0, 8.0, 0), (17.0, 15.5, 0), (20.0, 24, 0), (18.4, 32, 0), (15.0, 37, 0)], 34)[:, :2]
    o = [lathe([tuple(q) for q in np.r_[p[::-1] * (1, -1), p[1:]]], 72, M["verre"], cap=False)]
    ri = lambda z: np.interp(abs(z), p[:, 1], p[:, 0]) - 1.1
    o.append(bosse_(lathe([(.01, -36)] + [(ri(z), z) for z in np.linspace(-36, -29, 6)] + [(12, -25.5), (5, -22.5), (.01, -21.6)], 56, M["sable_"]), .7, 3))
    g = np.random.default_rng(3)
    for i in range(170):                                    # le sable fige : une vrille de grains de haut en bas
        t = g.random()
        z = 31 - 52 * t
        R = max(.4, ri(z) * (.72 if abs(z) > 5 else .3))
        a = t * 15 + (i % 2) * PI + g.normal() * .32
        q = R * g.uniform(.55, 1.0)
        o.append(H.blob((math.cos(a) * q, math.sin(a) * q, z), g.uniform(.45, 1.30), "lumiere" if i % 3 == 0 else "sable_", sub=1))
    for s in (1, -1):                                       # plateaux a gradins, couronnes de pointes
        k = [bosse_(lathe([(.01, 0), (19, 0), (25, 1.6), (26.5, 4.0), (23.5, 5.6), (23.2, 7.4), (28.0, 9.2), (28.4, 12), (22, 14), (14, 15.4), (10, 19), (5.0, 21), (.01, 21.6)], 64, M["or_"]), .3, 5, 2 + s)]
        k.append(lathe([(15.0, -4.4), (18.6, -3.6), (19.6, 0), (17.0, .8)], 48, M["or_"], cap=False))
        for i in range(12):
            a = i * PI / 6 + .13
            k.append(cone((math.cos(a) * 25.5, math.sin(a) * 25.5, 10.6), (math.cos(a), math.sin(a), .55), 7.5, 1.9, "or_"))
            k.append(H.blob((math.cos(a + .26) * 24.4, math.sin(a + .26) * 24.4, 6.5), 1.25, "ambre", sub=2))
        k += serti((0, -23.4, 5.0), 4.2, "ambre", "or_")
        k.append(cristal((0, 0, 19), 4.0, 11, (0, 0, 0), 4, "ambre"))
        o += pose(k, (0, 0, s * 36), (0 if s > 0 else 180, 0, 0)) if s > 0 else [setV(q, getV(q) * (1, 1, -1)) or q.data.flip_normals() or place(q, (0, 0, -36)) for q in k]
    for i in range(3):                                      # colonnes en serpent
        a0 = i * 2 * PI / 3 + PI / 2
        z = np.linspace(-36, 36, 60)
        a = a0 + .42 * np.sin(z / 36 * PI)
        R = 25.0 + 1.8 * np.cos(z / 36 * PI * 1.0)
        o.append(tu(np.stack([np.cos(a) * R, np.sin(a) * R, z], 1), 2.1 + 1.1 * np.cos(z / 36 * PI / 2) ** 2, 14, "or_", 60))
        o.append(H.blob((math.cos(a0) * 26.8, math.sin(a0) * 26.8, 0), (3.6, 3.6, 4.4), "ambre", sub=3))
    TR = (((0, 0, 0), (0, 0, 20), .86), ((0, 0, 0), (13, -17, 0), 1))
    tr(o, *TR)
    vue(56, 30)
    lumiere((1, .95, .84), 3.3, (1, .62, .18), 5, (.50, .60, 1), 8, (.065, .062, .085))
    im = photo_v(o, 110)
    T = Toile()
    decor(T, (.30, .30, .72), 168, 1.0, (0, 0), .85, "rayons", ombre=(.22, .24, .52))
    rayons(T, (0, 0), (1.3, .75, .22), .45, 3, 6, 1.0)
    anneau(T, (0, 0), .86, .030, (1, .68, .22), 1.0, .60, 5, .3)
    for i in range(24):                                     # le cadran arrete derriere
        a = i * PI / 12
        u = np.array((math.sin(a), math.cos(a)))
        q, _, _ = trait([u * .87, u * (.95 if i % 6 else 1.02)], [.006 if i % 6 else .012, .003], 6)
        T.ajoute(np.clip(q, 0, 1) * .9, (1.6, 1.0, .35))
    halo(T, (0, 0), .42, (1.0, .52, .12), .40, 1.6)
    sujet(T, im, (1.6, 1.0, .35), (1.0, 1.1, 2.0), 1.15, .95, 1.4)
    halo(T, (0, 0), .13, (1.8, 1.1, .35), .45, 1.4)
    r = np.random.default_rng(8)
    for i in range(34):
        q = r.normal(size=2) * (.40, .40)
        halo(T, q, r.uniform(.006, .014), (2.2, 1.45, .5), 1.0, 1.7)
    reflet(T, pt((-15, -14, 27), *TR), .04, (2.8, 2.5, 1.9), .9)
    fini(T, "I168")


def i169():
    """Morello, livre noir : le grimoire s'ouvre comme une machoire, la langue sert de marque-page."""
    base_()
    mk("cuir_l", (.013, .011, .016), .36, lo=.26, hi=4.2, edge=1.9, scale=.05, bump=1.0, bump_scale=.7, cavity=.97, ao=10)
    mk("page_", (.400, .300, .180), .9, streak=(.05, 6.0, .05), scale=.6, lo=.36, hi=1.5, bump=.4)
    mk("langue", (.480, .010, .040), .24, lo=.30, hi=1.8, edge=.7, bump=.6, bump_scale=1.4, cavity=.9, ao=9)
    mk("gencive", (.240, .010, .030), .28, lo=.28, hi=2.0, edge=.8, bump=.8, bump_scale=1.2, cavity=.95, ao=7)
    lueur_("rune_r", (1.0, .60, .30), 1.8)
    lave("gorge_", (.10, .004, .006), (1, .10, .03), .10, .10, 8, .7, 0, 2.0, .8, .6)
    gemme("oeil_r", (.22, .01, .0), (1, .16, .03), (1, .78, .35), 2.2, .06, .05, .5)
    W, H_ = 46, 64
    g = np.random.default_rng(5)

    def plat_(s):
        """Un plat de cuir noir, ses pages, sa gencive et ses crocs ; charniere en x = 0 ; s = 1 : les dents vont vers +Y."""
        o = [place(bosse_(block(W, 4.4, H_, 6 + s, M["cuir_l"], 18, .5), .6, 4, 3), (W / 2, 0, -H_ / 2))]
        q = block(W - 9, 8, H_ - 6, 9 + s, M["page_"], 18, .4)
        V_ = getV(q)
        V_[:, 0] += .6 * np.sin(V_[:, 1] * 3.4) * (V_[:, 0] > 12)
        V_[:, 2] += .5 * np.sin(V_[:, 1] * 3.4) * (V_[:, 2] > 40)
        setV(q, V_)
        o.append(place(q, (W / 2 - 2, s * 5.6, -H_ / 2 + 3)))
        zz = np.linspace(-H_ / 2 + 4, H_ / 2 - 4, 40)
        o.append(tu(np.stack([W - 4.6 + .7 * np.sin(zz * .9), 0 * zz + s * 5.4, zz], 1), 3.4 + .5 * np.sin(zz * 1.3), 12, "gencive", 60))
        o.append(tu([(W - 5, s * 5.4, H_ / 2 - 4), (W * .6, s * 5.0, H_ / 2 - 3), (W * .3, s * 4.0, H_ / 2 - 3)], [3.0, 2.4, 1.0], 10, "gencive", 24))
        n = 8
        for i in range(n):
            z = -H_ / 2 + 6 + i * (H_ - 12) / (n - 1) + (3.6 if s > 0 else 0)
            if z > H_ / 2 - 4:
                continue
            l = (19 if i in (1, 6) else 12 + 2.5 * (i % 2)) * g.uniform(.92, 1.1)
            o.append(cone((W - 4.2, s * 6.4, z), (.34, s, g.normal() * .06), l, 1.5 + l * .13, "ivoire", (-.12, 0, 0)))
        for i in range(4):
            o.append(cone((W - 11 - i * 6.5, s * 6.0, H_ / 2 - 3), (0, s, .45), 9.5 - i * 1.6, 1.9, "ivoire", (0, 0, -.1)))
        return o
    ar, av = plat_(-1), plat_(1)
    # le plat de devant : ferrures, nerfs, et un oeil dans une paupiere de fer
    f = []
    for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        c = np.array((W / 2 + sx * (W / 2 + 1), sz * (H_ / 2 + 1)))
        k = plat([c, c + (-sx * 16, 0), c + (-sx * 11, -sz * 5), c + (-sx * 5, -sz * 11), c + (0, -sz * 16)], 2.2, "fer", (), .7, .45, 2500, 1.4, .3, lis=0)
        f += [place(k, (0, -1.8, 0)), H.blob((c[0] - sx * 5, -5.4, c[1] - sz * 5), 1.6, "or_", sub=2)]
    am = lambda r, h: [(W / 2 + x, 2 + z) for x, z in [(-r, 0)] + [(x, h * math.cos(x / r * PI / 2) ** .8) for x in np.linspace(-r * .85, r * .85, 9)] + [(r, 0)] + [(x, -h * math.cos(x / r * PI / 2) ** .8) for x in np.linspace(r * .85, -r * .85, 9)]]
    f.append(place(plat(am(20, 14.5), 3.2, "fer", [am(13.6, 8.4)], .8, .5, 9000, 1.2, .4, lis=3), (0, -3.2, 0)))
    f.append(H.blob((W / 2, -3.0, 2), (12, 5.0, 9.5), "oeil_r", sub=4))
    f.append(H.blob((W / 2, -7.4, 2), (1.6, 1.5, 7.0), "noir", sub=3))
    for i in range(8):
        a = i * PI / 4 + PI / 8
        u = np.array((math.cos(a) * 1.25, 0, math.sin(a)))
        f.append(cone(np.array((W / 2, -3.6, 2)) + u * 14.5, u, 9 if i % 2 else 13, 2.3, "fer"))
    av += f
    pose(av, (0, 0, 0), (0, 0, -37))
    pose(av, (0, -9.5, 0))
    pose(ar, (0, 9.0, 0))
    o = ar + av
    o.append(H.blob((17, -7, 0), (17, 6.5, 27), "gorge_", (0, 0, -18), 4))
    dos = v_ = Vol((-14, -16, -36), (8, 16, 36), .6)
    D = v_.full(limb([(0, 0, -H_ / 2), (0, 0, H_ / 2)], [13.5, 13.5], None, ((1, 0, 0), .72)))
    D = D - 1.6 * np.exp(-((np.abs(np.abs(v_.Z) - 15) - 8) / 1.8) ** 2) + bruit_v(v_, 4, .8, 3)
    D = smax(D.astype(np.float32), B(v_, np.maximum(v_.X - 3, np.abs(v_.Z) - H_ / 2)), .6)
    o.append(dos.mesh(D.astype(np.float32), M["cuir_l"], 9000))
    # la langue : elle sort des pages, retombe, sa pointe brodee pend comme un ruban
    P = spline(np.array([(14, -9, 4), (32, -14, 9), (47, -19, 9), (58, -22, 0), (61, -24, -15), (56, -25, -30), (60, -26, -44)], float), 80)
    t = tu(P, np.interp(np.linspace(0, 1, 80), [0, .3, .6, .9, 1], [5.4, 7.0, 7.8, 5.0, .4]), 20, "langue")
    V_, k = getV(t), np.minimum(np.arange(len(getV(t))) // 21, 79)
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    n_ = np.array((0, -1.0, 0)) - T_ * (T_ @ np.array((0, -1.0, 0)))[:, None]
    n_ /= np.linalg.norm(n_, axis=1)[:, None]
    l_ = np.cross(T_, n_)
    d = V_ - P[k]
    u, w = (d * n_[k]).sum(1), (d * l_[k]).sum(1)
    setV(t, V_ - n_[k] * (u * .60)[:, None] - n_[k] * (1.7 * np.exp(-(w / 1.2) ** 2) * (u > 0))[:, None])
    o.append(t)
    for i, k_ in enumerate((46, 56, 66)):
        for Q in SIGNES[2]:
            o.append(tu([P[k_] + n_[k_] * 3.5 + l_[k_] * x * 2.7 - T_[k_] * z * 2.7 for x, z in Q], .62, 6, "rune_r", 24))
    for z in (20, -16):                                     # chaines brisees qui tenaient le livre ferme
        o += chaine([(2, -11, z), (-8, -13, z - 2), (-15, -12, z - 12), (-14, -12, z - 25)], 3.0, 1.2, "fer", 4)
    TR = (((-24, 0, 0), (0, 0, 0), 1), ((0, 0, 0), (0, 0, -13), 1), ((0, 0, 0), (13, 0, 0), 1), ((-2, 0, 2), (0, -9, 0), 1.12))
    tr(o, *TR)
    point(place_pts(np.array([(31., 0, 0)]), *TR)[0], (1, .10, .05), 16, 3)
    vue(56, 34)
    lumiere((.96, .95, 1), 3.9, (1, .14, .16), 4, (.62, .58, 1), 10, (.075, .070, .11))
    im = photo(o, 72)
    T = Toile()
    decor(T, (.85, .07, .16), 169, 1.1, (.1, 0), .85, "vague", ombre=(.36, .16, .46))
    halo(T, (.15, .05), .80, (.80, .05, .09), .75, 1.7)
    L_ = []
    for i in range(13):
        x = -.84 + i * .14
        L_.append(([(x, .15), (x + g.normal() * .05, .48), (x + g.normal() * .08, .72), (x + g.normal() * .1, .98 + g.normal() * .06)], [.10, .09, .045, .004]))
    feu_noir(T, L_, (1.0, .10, .20), 6, .10, .70, .85, .3, 1.22)
    sujet(T, im, (1.0, .30, .45), (1.1, 1.0, 2.2), 1.45, 1.0, 1.4)
    halo(T, pt((46, -10, 4), *TR), .16, (1.3, .10, .04), .45, 1.8)
    e = proj([getV([q for q in f if q.data.materials and q.data.materials[0] == M["oeil_r"]][0]).mean(0)])[0]
    halo(T, e, .12, (1.8, .40, .08), .45, 1.7)
    etincelles(T, 34, (0, .2), 1.0, (1, .25, .15), 6, 90, .9, .005, .04, 2.0, .3)
    fini(T, "I169")


def i170():
    """Baton du vide : la hampe est creuse, et sa pointe avale la lumiere."""
    base_()
    acier("vide_", (.075, .055, .110), .28, .26, 3.4, bump=.55, edge=2.7, ao=10)
    lueur_("violet", (.58, .18, 1.0), 2.1)
    o = []
    n = 200                                                 # quatre brins torsades : on voit le vide entre eux
    t = np.linspace(0, 1, n)
    for i in range(4):
        a = i * PI / 2 + t * 2 * PI * 2.2
        R = 6.6 + 1.6 * np.sin(t * PI * 5) ** 2
        o.append(tu(np.stack([np.cos(a) * R, np.sin(a) * R, -100 + 112 * t], 1), 2.5, 9, "vide_"))
    o.append(tu([(0, 0, -100), (0, 0, 10)], 2.6, 12, "violet", 60))
    for z, r in ((-94, 10.6), (-60, 10.6), (-26, 10.8), (8, 11.6)):
        o.append(bague(z, r, 3.2, "vide_", 40))
        o.append(bague(z, r + .8, 1.0, "argent", 40))
    zc = 48.0
    gr = []
    for a0, tw in ((-14, .5), (42, .5), (90, .4), (138, -.5), (194, -.5)):      # des griffes tout autour, le devant reste ouvert
        s = np.linspace(0, 1, 40)
        a = math.radians(a0) + tw * s ** 1.4
        R = np.interp(s, [0, .12, .42, .72, 1], [9, 20, 36, 33, 17])
        z = np.interp(s, [0, .12, .42, .72, 1], [9, 14, 34, 62, 82])
        Q = np.stack([np.cos(a) * R, np.sin(a) * R, z], 1)
        Q = spline(Q[::6], 40)
        gr.append(tu(Q, np.interp(s, [0, .3, .8, 1], [4.4, 5.4, 3.0, .1]), 9, "vide_"))
        for f_ in (.26, .46, .64):
            j_ = int(f_ * 39)
            u = Q[j_] - (0, 0, zc)
            gr.append(cone(Q[j_], u / np.linalg.norm(u) + (0, 0, .25), 10 if f_ < .5 else 7, 2.1, "vide_"))
        gr.append(H.blob(tuple(Q[9] * (1.12, 1.12, 1)), 2.2, "violet", sub=2))
    o += gr
    TR = (((0, 0, -8), (0, 0, 0), 1), ((0, 0, 0), (9, 0, 0), 1), ((-13, 0, -13), (0, 30, 0), .84))
    tr(o, *TR)
    c3 = place_pts(np.array([(0., 0, zc)]), *TR)[0]
    point(c3 + (0, -4, 0), (.72, .40, 1), 34, 7)
    vue(56, 32)
    lumiere((1, .96, .95), 3.7, (.56, .22, 1), 9, (1, .74, .42), 8, (.085, .075, .145))
    im = photo(o, 72)
    T = Toile()
    c = proj([c3])[0]
    decor(T, (.30, .13, .74), 170, .85, tuple(c), .85, "spirale", 2.2, ombre=(.16, .15, .50))
    q, an = np.hypot(X - c[0], Y - c[1]) + 1e-4, np.arctan2(Y - c[1], X - c[0])
    ph = an + 1.35 * np.log(q)                              # la lumiere du monde tourne et tombe dedans
    f1 = np.clip(.5 + bruit(np.cos(ph) * 3.2, np.sin(ph) * 3.2, 4, 3, z=q * .35) * 1.7, 0, 1)
    f2 = np.clip(.5 + bruit(np.cos(ph) * 8, np.sin(ph) * 8, 3, 8, z=q * .3) * 1.9, 0, 1)
    fil = (f1 ** 6 * .9 + f2 ** 9 * .8) * sstep(.20, .34, q) * np.exp(-((q - .20) / .62) ** 2)
    k = sstep(.30, .95, q)[..., None]
    T.ajoute(fil[..., None] * (np.array((1.5, .80, 2.4)) * (1 - k) + np.array((1.7, 1.15, .55)) * k) * .80)
    halo(T, c, .55, (.55, .16, 1.2), .70, 1.7)
    sujet(T, im, (1.4, .55, 2.6), (2.2, 1.5, .8), 1.55, .95, 1.3)
    r0 = .215
    T.C *= (1 - .85 * np.exp(-(q / .33) ** 4))[..., None]    # la nuit au milieu des griffes
    x_, y_ = (X - c[0]) * math.cos(.42) + (Y - c[1]) * math.sin(.42), (-(X - c[0]) * math.sin(.42) + (Y - c[1]) * math.cos(.42)) / .30
    e = np.hypot(x_, y_)
    dk = np.clip(.5 + bruit(e * 11, np.arctan2(y_, x_) * 1.2, 3, 6) * 1.2, 0, 1)
    disque = np.exp(-((e - .37) / .085) ** 2) * (.45 + dk) * (1 + .45 * np.cos(np.arctan2(y_, x_) - 2.6))
    pal = [(0, (0, 0, 0)), (.3, (.30, .05, .75)), (.6, (1.3, .45, 1.8)), (.85, (2.4, 1.6, 1.5)), (1, (3.0, 2.7, 2.2))]
    dd = rampe(np.clip(disque, 0, 1), pal)
    arr = sstep(-.05, .05, y_)
    T.ajoute(dd * arr[..., None])
    T.couvre(np.array((.001, .0005, .002)) * np.ones((S, S, 1)), sstep(r0 - .004, r0 - .016, q))
    T.ajoute(np.exp(-((q - r0) / .011) ** 2) * 1.7, (1.9, 1.2, 2.6))
    T.ajoute(np.exp(-np.maximum(q - r0, 0) / .035) * (q > r0 - .005) * .55, (.8, .30, 1.8))
    T.ajoute(dd * (1 - arr)[..., None])
    etincelles(T, 40, c, .95, (1, .80, .50), 6, None, .7, .0045, .05, 1.8, .4)
    fini(T, "I170")


# ================================================================== Planches et lancement
ICONES = {int(k[1:]): f for k, f in list(globals().items()) if k[0] == "i" and k[1:].isdigit() and int(k[1:]) >= 127 and callable(f)}
CHIFFRES = ["757575", "262227", "717471", "717171", "557111", "747171", "747571", "711222", "757571", "757171"]
POLICE = {"0": (7, 5, 5, 5, 7), "1": (2, 6, 2, 2, 7), "2": (7, 1, 7, 4, 7), "3": (7, 1, 7, 1, 7), "4": (5, 5, 7, 1, 1), "5": (7, 4, 7, 1, 7), "6": (7, 4, 7, 5, 7), "7": (7, 1, 1, 2, 2), "8": (7, 5, 7, 5, 7), "9": (7, 5, 7, 1, 7)}


def numero(F, n, y, x, e=3):
    """Ecrit un numero (chiffres de 3 x 5 points) ; y, x : coin bas gauche."""
    for k, c in enumerate(str(n)):
        for i, l in enumerate(POLICE[c]):
            for j_ in range(3):
                if l >> (2 - j_) & 1:
                    F[y + (4 - i) * e:y + (5 - i) * e, x + (k * 4 + j_) * e:x + (k * 4 + j_ + 1) * e] = (.95, .85, .55)


def planche_c(N, sortie, cols=6, g=256):
    """Chaque icone en grand, son numero, puis a 66 et 38 pixels dessous."""
    reset()
    h, n = g + 76, -(-len(N) // cols)
    F = np.full((n * h, cols * (g + 6), 3), .045, np.float32)
    for k, i in enumerate(N):
        A = charge("I%d" % i)
        y, x = (n - 1 - k // cols) * h, (k % cols) * (g + 6)
        F[y + 74:y + 74 + g, x:x + g] = A if g == 256 else reduit(A, g)
        F[y + 5:y + 71, x + 60:x + 126] = reduit(A, 66)
        F[y + 18:y + 56, x + 146:x + 184] = reduit(A, 38)
        numero(F, i, y + 28, x + 6)
    save_png(sortie, F, folder=PREVIEW)
    log("planche", sortie)


if __name__ == "__main__":
    LOTS = {"lot%d" % i: [n for n in range(127 + i * 6, min(133 + i * 6, 171))] for i in range(8)}
    for quoi in sys.argv[sys.argv.index("--") + 1:]:
        if quoi == "planche":
            planche_c(range(127, 171), "planche_icones_lotC", 8, 200)
            continue
        N = LOTS[quoi] if quoi in LOTS else [int(q) for q in quoi.split(",")]
        for n in N:
            try:
                ICONES[n]()
            except Exception:
                import traceback
                traceback.print_exc()
                log("Error", n)
        planche_c(N, "lotC_essai" if quoi not in LOTS else "lotC_" + quoi, 4)
    log("FINI")
