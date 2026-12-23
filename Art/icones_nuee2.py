"""Affiche de « La Nuee » (T_UI_Carte7.png, 800 x 1024) et vignettes des quatre champs de bataille (T_UI_NT0..3.png, 512 x 288).

Chaque scene est montee avec les modeles du jeu, rendue dans Blender sur fond transparent, puis repeinte en 2D (ciel, brume, yeux, foudre, coups de pinceau).
Lancer : pool.ps1 -Max 1 -Timeout 1500 'icones_nuee2:affiche7,nt0'      (p_affiche7 : repeint seulement, sans refaire le rendu)
Images : ligne 0 en bas. Unites : centimetres. Les modeles regardent vers +X.
"""
import os
import pickle
import shutil
import struct
import sys
import tempfile

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]

import icones_nuee as NU                                                               # noqa: E402
from icones_nuee import *                                                              # noqa: E402,F403
from icones_terres import existe, melange                                              # noqa: E402

rg = NU.rg
TMP = os.environ.get("TEMP", tempfile.gettempdir())
SCENES, PEINT = {}, {}


def scene_(nom, W, H, spp):
    """La fonction monte la scene et rend un dictionnaire de reperes ; la photo est gardee pour pouvoir repeindre."""
    def f(g):
        def tout():
            base()
            metaux_()
            cuir_("cuir_n", (.060, .024, .020))
            R = g()
            for q in [q for q in bpy.context.scene.objects if q.type == "MESH" and q.hide_render]:
                q.location.z = -1e5
            A, a, Z = TT._photo_affiche(W, H, spp)
            with open(os.path.join(TMP, "nuee_%s.pkl" % nom), "wb") as h:
                pickle.dump((A.astype(np.float32), a.astype(np.float32), Z.astype(np.float32), R), h)
            log("photo", nom, A.shape)
            PEINT[nom](Peinture(A, a, Z), R)

        def peint():
            with open(os.path.join(TMP, "nuee_%s.pkl" % nom), "rb") as h:
                A, a, Z, R = pickle.load(h)
            PEINT[nom](Peinture(A, a, Z), R)
        SCENES[nom], SCENES["p_" + nom] = tout, peint
        return g
    return f


def peint_nom(nom):
    def f(g):
        PEINT[nom] = g
        return g
    return f


# ================================================================== Monter une scene
def sol_(xs, ys, Z, C, rug=.92, ech=.05, bosse=12, mo=.475):
    """Terrain en grille : Z et C (couleurs) de forme (ys, xs). Rend la fonction hauteur."""
    n, m = len(ys), len(xs)
    k = Nodes("sol")
    bs, out, at, bu = k.n("BsdfPrincipled"), k.n("OutputMaterial"), k.n("Attribute", attribute_name="peint"), k.n("Bump")
    k.l(k.mix(1.0, at.outputs[0], k.mix(k.ramp(k.noise(ech, 6), .3, .7), (1.025 - mo,) * 3, (1.025 + mo,) * 3), "MULTIPLY"), bs.inputs["Base Color"])
    k.l(k.math("ADD", k.noise(ech * 1.2, 6), k.math("MULTIPLY", k.noise(ech * 7, 4), .4)), bu.inputs["Height"])
    bu.inputs["Distance"].default_value, bu.inputs["Strength"].default_value = bosse, .8
    k.l(bu.outputs[0], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = rug
    k.l(bs.outputs[0], out.inputs[0])
    M["sol"] = k.m
    U, V_ = np.meshgrid(xs, ys)
    F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
    so = mesh("sol", np.stack([U, V_, Z], -1).reshape(-1, 3), F, M["sol"])
    smooth(so)
    set_col(so, "peint", np.concatenate([np.clip(C, 0, 1).reshape(-1, 3), np.ones((n * m, 1))], 1).astype(np.float32))

    def z_(x, y):
        i, j = int(np.argmin(np.abs(ys - y))), int(np.argmin(np.abs(xs - x)))
        return float(Z[i, j])
    return z_


def camera_(pos, cib, fov, W, H):
    """Pose la camera (angle vertical) ; rend la fonction monde -> (x, y, distance) en pixels depuis le bas."""
    from mathutils import Matrix, Vector
    vue(60, 48)
    ca = bpy.context.scene.camera
    pos, cib = Vector(pos), Vector(cib)
    ca.matrix_world = Matrix.Translation(pos) @ (cib - pos).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    ca.data.sensor_fit = "VERTICAL"
    ca.data.angle, ca.data.clip_end = math.radians(fov), 1e5
    bpy.context.view_layer.update()
    I = np.array(ca.matrix_world.inverted())
    t = math.tan(math.radians(fov / 2))

    def ecran(P):
        P = np.atleast_2d(np.asarray(P, float))
        q = P @ I[:3, :3].T + I[:3, 3]
        z = np.maximum(-q[:, 2], 1e-3)
        r = np.stack([q[:, 0] / z / t * H / 2 + W / 2, q[:, 1] / z / t * H / 2 + H / 2, np.linalg.norm(q, axis=1) * np.where(q[:, 2] < 0, 1, -1)], 1)
        return r
    ecran.f = H / 2 / t
    ecran.pos = np.array(pos)
    return ecran


TETE = {}


def yeux_de(nom):
    """Place des deux yeux d'un modele (face +X) : au front de la tete."""
    if nom not in TETE:
        b = open(os.path.join(OUT, "SM_%s.mesh" % nom), "rb").read()
        n = struct.unpack_from("<I", b)[0]
        V = np.frombuffer(b, "<f4", n * 3, 8).reshape(-1, 3) * (1, -1, 1)
        h = V[:, 2].max()
        z = (.62 if h < 80 else .905) * h
        k = (np.abs(V[:, 2] - z) < .05 * h) & (np.abs(V[:, 1]) < .13 * h)
        x = np.percentile(V[k, 0], 97) if k.any() else V[:, 0].max()
        TETE[nom] = (x + 1.0, max(3.6, .034 * h), z, max(1.9, .0165 * h))
    return TETE[nom]


def monstre_(nom, x, y, z, rz, s, sombre=(.55, .38, 1.15)):
    """Un monstre dans le noir ; rend ses deux yeux (point, rayon, direction du regard)."""
    modele(nom, (x, y, z), rz, s, .0, None, sombre)
    ex, ey, ez, r = yeux_de(nom)
    a = math.radians(rz)
    c, n = math.cos(a), math.sin(a)
    return [((x + (ex * c - q * ey * n) * s, y + (ex * n + q * ey * c) * s, z + ez * s), r * s, (c, n), q) for q in (-1, 1)]


def regards_(E, ecran):
    """Yeux projetes : x, y, distance, rayon en pixels, cote ; seulement ceux qui nous regardent."""
    o = []
    for p, r, (c, n), q in E:
        d = ecran.pos - np.array(p)
        f = (d[0] * c + d[1] * n) / math.hypot(d[0], d[1])
        x, y, z = ecran([p])[0]
        if f > .15 and z > 50:
            o.append((x, y, z, max(.0, ecran.f * r / z), q, f))
    return o


def perso_(i, loc, rz, s):
    """Un champion du jeu, relu depuis SK_H<i>.mesh et ses textures."""
    d = os.path.join(TMP, "nuee_perso")
    os.makedirs(d, exist_ok=True)
    shutil.copy2(os.path.join(OUT, "SK_H%d.mesh" % i), os.path.join(d, "SM_H%d.mesh" % i))
    for c in "CMN":
        shutil.copy2(os.path.join(OUT, "T_H%d_%s.png" % (i, c)), d)
    garde, TT.OUT = TT.OUT, d
    try:
        return modele("H%d" % i, loc, rz, s, 2.2)
    finally:
        TT.OUT = garde


def braque(obs, p, u, s=1.0):
    """Copies liees d'une arme (pointe +Z) posees en p, pointe vers u, plat de la lame vers la camera."""
    from mathutils import Matrix
    u = np.asarray(u, float) / np.linalg.norm(u)
    y = np.array((0, 1., 0)) - u * u[1]
    if np.linalg.norm(y) < .35:
        y = np.array((0, 0, 1.)) - u * u[2]
    y /= np.linalg.norm(y)
    x = np.cross(y, u)
    m = Matrix([(x[i] * s, y[i] * s, u[i] * s, p[i]) for i in range(3)] + [(0, 0, 0, 1)])
    for o in obs:
        k = bpy.data.objects.new("arme", o.data)
        bpy.context.scene.collection.objects.link(k)
        k.matrix_world = m


def sources_(obs):
    """Range l'original d'un objet qu'on ne montre que par ses copies."""
    for o in obs:
        o.hide_render = True
    return obs


# ================================================================== Peindre une scene
class Peinture:
    """Toile W x H, ligne 0 en bas : ciel, brume, lumieres, finition."""
    def __init__(s, A, a, Z):
        s.H, s.W = a.shape
        s.A, s.a = A, a
        s.Z = np.where(a > .4, Z, 1e9)
        s.y, s.x = np.mgrid[0:s.H, 0:s.W].astype(np.float32)
        s.u, s.v = s.x / s.W, s.y / s.H
        s.e = s.W / 800.0
        s.C = None
        s.apres = []

    def b(s, e, seed, o=4, et=1.0):
        return bruit(s.x / e / et / s.e, s.y / e / s.e, o, seed)

    def fen(s, x, y, k):
        i, j, k = int(y), int(x), int(k)
        return np.s_[max(0, i - k):max(0, i + k + 1), max(0, j - k):max(0, j + k + 1)]

    def ciel(s, h0, stops, lune=None, nuages=None, etoiles=0, seed=0):
        """stops : (hauteur 0..1 au-dessus de h0, couleur). lune : (u, v, rayon px, couleur, halo, force). nuages : (seuil, ombre 0..1, couleur des bords, taille)."""
        t = np.clip((s.v - h0) / (1 - h0), 0, 1)
        S_ = rampe(t, stops)
        g = rg(seed)
        dl = None
        if lune:
            lx, ly, R, cl, ch, kh = lune
            L = (lx * s.W, ly * s.H)
            R = R * s.e
            dl = np.hypot(s.x - L[0], s.y - L[1])
            S_ = S_ + np.array(ch) * (kh * np.exp(-(dl / (R * 2.9)) ** 1.2))[..., None]
        nu = np.zeros_like(t)
        if nuages:
            seuil, om, cb, ta = nuages
            nu = sstep(seuil, seuil + .5, s.b(ta, seed + 3, 5, 2.6) + .45 * s.b(ta * .32, seed + 9, 4, 2.2))
            S_ = S_ * (1 - om * nu)[..., None]
            f = flou(nu, 2 * s.e)
            sx = 0 if dl is None else 1
            li = np.clip((f - np.roll(f, -int(5 * s.e), 0)) * 2.4, 0, 1)
            li[-int(5 * s.e) - 1:] = 0
            S_ = S_ + np.array(cb) * (li * (np.exp(-(dl / (430 * s.e)) ** 1.4) if sx else np.exp(-(t / .5) ** 1.5)) * .6)[..., None]
        if etoiles:
            et = np.zeros_like(t)
            for _ in range(etoiles):
                px, py, r = g.uniform(0, s.W), s.H * g.uniform(h0 + .1, 1), g.uniform(.5, 1.5) * s.e
                w = s.fen(px, py, 7 * s.e)
                et[w] += np.exp(-((s.x[w] - px) ** 2 + (s.y[w] - py) ** 2) / r ** 2) * g.uniform(.3, 1)
            S_ = S_ + (et * (1 - nu) * sstep(.12, .5, t))[..., None] * np.array((1.0, 1.05, 1.3))
        if lune:
            dq = np.clip((R - dl) / (1.6 * s.e), 0, 1)
            cr = np.clip(.80 + .34 * s.b(R / s.e * .55, seed + 14, 5) - .22 * sstep(.4, 1, dl / R), .25, 1.15)
            for i in range(9):                              # crateres
                a, q = g.uniform(0, 2 * PI), g.random() ** .5 * .8
                c_, rr = (L[0] + math.cos(a) * q * R, L[1] + math.sin(a) * q * R), R * g.uniform(.05, .16)
                d = np.hypot(s.x - c_[0], s.y - c_[1]) / rr
                cr = cr * (1 - .13 * sstep(1.0, .6, d) * (1 + .8 * s.b(12, 17, 3))) + .05 * np.exp(-((d - 1.08) / .16) ** 2)
            S_ = melange(S_, np.array(cl) * cr[..., None], dq * (1 - .55 * nu * sstep(.0, -.9, (s.y - L[1]) / R)))
        s.S_, s.nu = S_, nu
        return S_

    def scene(s, brume, hor, liseret=None, C=None):
        """brume : liste (z0, z1, force). hor : couleur de la brume (H, W, 3) ou simple."""
        C = s.A * 1.0 if C is None else C
        N = s.b(170, 21, 4, 2.2)
        br = np.zeros_like(s.a)
        for z0, z1, k in brume:
            br = br + k * sstep(z0, z1, np.minimum(s.Z, 1e6)) * (1 + .5 * N)
        C = melange(C, np.broadcast_to(np.asarray(hor, np.float32), C.shape), np.clip(br, 0, .96))
        s.C = s.S_ * (1 - s.a)[..., None] + C * s.a[..., None]
        if liseret is not None:                             # le ciel mord sur les silhouettes
            f = np.clip(flou(s.a, 22 * s.e) * (1 - s.a), 0, 1)
            g_ = np.clip(flou(1 - s.a, 9 * s.e) * s.a, 0, 1)
            s.C = s.C + np.array(liseret) * (f * .18 + g_ * .30)[..., None]

    def lueur(s, p, r, c, k, prof=None):
        d = np.hypot(s.x - p[0], s.y - p[1]) / (r * s.e)
        m = k * np.exp(-d ** 1.5)
        if prof is not None:
            m = m * (.35 + .65 * (s.Z > prof))
        s.C = s.C + np.array(c) * m[..., None]

    def nappe(s, c, k, v0, v1, seed=0, z=None):
        """Brume basse, en echarpes."""
        m = sstep(v0, (v0 + v1) / 2, s.v) * sstep(v1, (v0 + v1) / 2, s.v) * np.clip(.5 + .9 * s.b(120, seed, 5, 3.2), 0, 1.3) * k
        if z:
            m = m * sstep(z[0], z[1], np.minimum(s.Z, 1e6))
        s.C = melange(s.C, np.broadcast_to(np.array(c, np.float32), s.C.shape), np.clip(m, 0, 1))

    def yeux(s, R, coul=(1.0, .27, .12), halo=(.95, .055, .030), mini=1.0, k=1.0, loin=9000, taille=.56):
        """Yeux en amande qui tombent vers le nez ; caches s'ils sont derriere quelque chose."""
        K, H_ = np.zeros_like(s.a), np.zeros_like(s.a)
        n = 0
        for x, y, z, r, q, f in R:
            if not (2 <= x < s.W - 2 and 2 <= y < s.H - 2):
                continue
            if s.Z[int(y), int(x)] < z - 34 or s.a[int(y), int(x)] < .3:
                continue
            n += 1
            r = max(r * taille, mini * s.e)
            w = s.fen(x, y, r * 11 + 3)
            X_, Y_ = s.x[w] - x, s.y[w] - y
            t = q * .42
            a, b = X_ * math.cos(t) + Y_ * math.sin(t), -X_ * math.sin(t) + Y_ * math.cos(t)
            m = math.exp(-z / loin) * (.55 + .45 * f) * k
            K[w] = np.maximum(K[w], np.exp(-((a / (r * 1.35)) ** 2 + (b / (r * .80)) ** 2) ** 1.5) * min(1, m * 1.25))
            H_[w] += np.exp(-(np.hypot(X_, Y_) / (r * 2.6)) ** 1.2) * .50 * m
        s.apres.append((K, np.minimum(H_, .85), coul, halo))
        log("yeux", n)

    def _dist(s, D, P, marge):
        for a, b in zip(P[:-1], P[1:]):
            i0, i1 = int(min(a[1], b[1]) - marge), int(max(a[1], b[1]) + marge)
            j0, j1 = int(min(a[0], b[0]) - marge), int(max(a[0], b[0]) + marge)
            w = np.s_[max(0, i0):max(0, i1), max(0, j0):max(0, j1)]
            if D[w].size == 0:
                continue
            e = b - a
            t = np.clip(((s.x[w] - a[0]) * e[0] + (s.y[w] - a[1]) * e[1]) / (e @ e + 1e-6), 0, 1)
            D[w] = np.minimum(D[w], np.hypot(s.x[w] - a[0] - t * e[0], s.y[w] - a[1] - t * e[1]))

    def foudre(s, p, q, w=1.6, seed=0, branches=5, amp=.20, c=(.55, .80, 2.0), prof=None, k=1.0, halo=1.0):
        """Eclair de p a q (pixels) ; prof : distance du point d'impact, pour passer derriere ce qui est plus pres."""
        g = rg(seed)

        def zig(p, q, n):
            P = [np.asarray(p, float), np.asarray(q, float)]
            for _ in range(n):
                o = [P[0]]
                for a, b in zip(P, P[1:]):
                    e = b - a
                    o += [(a + b) / 2 + np.array((-e[1], e[0])) * g.uniform(-1, 1) * amp, b]
                P = o
            return P
        P = zig(p, q, 6)
        D1, D2 = np.full_like(s.a, 1e6), np.full_like(s.a, 1e6)
        s._dist(D1, P, 150 * s.e)
        d = np.asarray(q, float) - np.asarray(p, float)
        for i in range(branches):
            j = int(g.uniform(.12, .85) * len(P))
            a = math.atan2(d[1], d[0]) + g.choice((-1, 1)) * g.uniform(.45, 1.0)
            l = np.linalg.norm(d) * g.uniform(.12, .34)
            s._dist(D2, zig(P[j], P[j] + np.array((math.cos(a), math.sin(a))) * l, 5), 60 * s.e)
        w = w * s.e
        I = np.exp(-(D1 / w) ** 2) * 1.6 + np.exp(-(D2 / (w * .62)) ** 2) * .9
        G = np.exp(-D1 / (w * 4)) * .55 + np.exp(-D1 / (w * 20)) * .20 * halo + np.exp(-D2 / (w * 3)) * .30
        m = 1.0 if prof is None else (s.Z > prof - 20).astype(np.float32)
        s.C = s.C + (I * m * k)[..., None] * np.array((1.9, 2.2, 2.9)) + (G * (m * .8 + .2) * k)[..., None] * np.array(c)

    def sillage(s, P, w, c, k=1.0, t0=0.0, t1=1.0):
        """Trainee qui s'allume de P[0] a P[-1] (x, y, distance) ; passe derriere le decor plus proche."""
        n = len(P) - 1
        I = np.zeros_like(s.a)
        for i in range(n):
            t = t0 + (t1 - t0) * (i + 1) / n
            D = np.full_like(s.a, 1e6)
            s._dist(D, [P[i][:2], P[i + 1][:2]], w * 5 * s.e + 2)
            ww = w * (.25 + .75 * t) * s.e
            v = (np.exp(-(D / ww) ** 2) + .30 * np.exp(-D / (ww * 2.4))) * t ** 1.6 * (s.Z > min(P[i][2], P[i + 1][2]) - 4)
            I = np.maximum(I, v)
        s.C = s.C + np.array(c) * (I * k)[..., None]

    def finit(s, nom, expo=1.2, q=2, force=.80, braises=(), sat=1.16, coins=.42, bas=None, teinte=(1, 1, 1), reduit=1, seed=0, contraste=.16):
        """Debordement, courbe, pinceau, braises, coins, enregistrement. braises : (nombre, u0, u1, v0, v1, couleur, taille, etirement, penche)."""
        g = rg(seed + 77)
        C = s.C
        mx = C.max(-1)
        ec = np.clip(mx - 1.0, 0, 6)[..., None] * C / np.maximum(mx, 1e-3)[..., None]
        C = C + flou(ec, 5 * s.e) * .34 + flou(ec, 26 * s.e) * .12
        C = C * np.array(teinte) * expo
        C = C / (1 + .42 * np.maximum(C, 0))
        C = np.clip(C * 1.30, 0, 1) ** (1 / 2.05)
        C = TT.pinceau_(C.astype(np.float32), q, force)
        for K, H_, cy, ch in s.apres:                       # les yeux restent nets : poses apres le pinceau
            C = 1 - (1 - C) * (1 - np.clip(H_[..., None] * np.array(ch), 0, 1))
            C = melange(C, np.broadcast_to(np.array(cy, np.float32), C.shape), np.clip(K, 0, 1))
            C = melange(C, np.broadcast_to(np.array((1.0, .82, .55), np.float32), C.shape), np.clip(K, 0, 1) ** 5 * .75)
        for n, u0, u1, v0, v1, c, r0, et, pe in braises:
            P = np.zeros_like(s.a)
            for _ in range(n):
                x, y, r = s.W * g.uniform(u0, u1), s.H * (v0 + (v1 - v0) * g.random() ** 1.3), r0 * s.e * (.35 + 1.3 * g.random() ** 3)
                w = s.fen(x, y, r * et * 3 + 3)
                if P[w].size:
                    P[w] += np.exp(-(((s.x[w] - x) - pe * (s.y[w] - y)) ** 2 + ((s.y[w] - y) / et) ** 2) / r ** 2) * g.uniform(.35, 1)
            C = 1 - (1 - C) * (1 - np.clip((P + flou(P, 5 * s.e) * 1.6)[..., None] * np.array(c), 0, 1))
        m = C.mean(-1, keepdims=True)
        C = np.clip(m + (C - m) * sat, 0, 1)
        C = C + (C - flou(C, 1.3)) * .45
        C = C + (C - .42) * contraste * (1 - np.abs(2 * C - 1))
        C = C * (1 - np.clip(np.abs(s.u - .5) * 2, 0, 1) ** 2.6 * coins)[..., None]
        if bas:
            k, c = bas
            f = sstep(k, .0, s.v) * .74
            C = C * (1 - f)[..., None] + np.array(c) * f[..., None]
        C = C + .008 * s.b(2, 9, 2)[..., None]
        C = np.clip(C, 0, 1)
        if reduit > 1:
            C = C[:s.H // reduit * reduit, :s.W // reduit * reduit].reshape(s.H // reduit, reduit, s.W // reduit, reduit, 3).mean((1, 3))
            C = np.clip(C + (C - flou(C, .8)) * .35, 0, 1)
        save_png(nom, np.concatenate([C, np.ones((*C.shape[:2], 1))], 2).astype(np.float32), folder=OUT)
        log("image", nom, C.shape, "clarte %.2f" % C.mean())


# ================================================================== Affiche : seul au milieu de la nuee
@scene_("affiche7", 800, 1024, 120)
def affiche7():
    """Un champion de dos sur un tertre, la nuee tout autour, sept yeux sur dix tournes vers lui, la lune au ras des tetes."""
    g = rg(7)
    xs, ys = np.linspace(-2600, 2600, 420), np.linspace(-760, 4300, 420)
    U, V_ = np.meshgrid(xs, ys)
    bz = lambda e, s, o=4: bruit(U / e, V_ / e, o, s)
    Zs = 360 * sstep(260, 1700, np.abs(U) - .06 * V_ + 160 * bz(700, 2)) * sstep(150, 2100, V_) + 22 * bz(330, 5) * sstep(260, 700, np.hypot(U, V_)) + 6 * bz(60, 6)
    R0 = np.hypot(U, V_)
    Zs = Zs + 44 * np.exp(-(R0 / 150) ** 4) * (1 + .10 * bz(40, 8))
    c = np.array((.052, .050, .058)) * (1 + .6 * bz(70, 31) + .4 * bz(22, 32))[..., None]
    c = melange(c, np.array((.020, .020, .028)), sstep(.0, .35, bz(120, 41)))
    c = melange(c, np.array((.130, .120, .110)), .65 * np.exp(-((R0 - 235) / 40) ** 2) * (1 + .6 * bz(30, 44)))      # cendre poussee en cercle
    z_ = sol_(xs, ys, Zs, c)
    # --- le champion
    perso_(58, (0, 0, z_(0, 0) - 3), 160, 1.27)
    # --- lames qui tournent autour de lui
    mk("lame_c", (.40, .45, .55), .36, .30, lo=.35, hi=1.8, edge=2.2, streak=(1, 1, .12), bump=.4, scale=.10, cavity=.9, ao=4)
    arme = sources_(epee_("lame_c", "or_", "cuir_n", None, 92, 7.4, ((.30, 1, .10, .02), (.62, -1, .12, .02)), 17))
    lumi("rune_l", (.08, .30, 1.0), 2.2)
    arme_l = sources_([place(block(1.0, 4.6, 7.5, 4 + i, M["rune_l"], 2, .2), (0, 0, 16 + i * 11.5)) for i in range(5)])      # cinq runes qui luisent dans la gorge
    zc, RL = z_(0, 0) + 118, 188.0
    orb = lambda a: np.array((math.cos(a) * RL, math.sin(a) * RL * .92, zc + 16 * math.sin(a * 2 + .8)))
    L = []
    for i in range(9):                                      # dressees en couronne, un vide devant pour voir la cape
        a = math.radians(-50 + i * 35)
        p = orb(a)
        u = np.array((math.cos(a) * .42 - math.sin(a) * .16, math.sin(a) * .25 + math.cos(a) * .10, 1.0))
        for q in (arme, arme_l):
            braque(q, p, u, 1.22 if i % 2 else 1.08)
        L.append(a)
    # --- gravats, ossements, lames plantees
    for nm, x, y, r, s in (("S_Ossements", -92, -66, 30, .8), ("S_Ossements", 118, 40, 160, .8), ("K_Galet0", 70, -92, 0, .30), ("K_Galet1", -130, 20, 60, .34), ("K_Galet2", 150, -60, 200, .30), ("S_RocNoir0", -210, 90, 40, .22), ("S_RocNoir1", 215, 110, 10, .25)):
        if existe(nm):
            modele(nm, (x, y, z_(x, y) - 3), r, s)
    for x, y, a, b, s in ((-118, -70, .25, -.2, .95), (104, -88, -.30, -.1, .9), (166, 60, -.15, .2, .95), (-176, 74, .32, .1, 1.0)):
        braque(arme, (x, y, z_(x, y) + 62), (a, b, -1), s)
    # --- la nuee
    E = []
    PETITS = ["C_Pantin", "C_Revenant", "C_Decousu", "C_Rampant", "C_Suintant", "C_Pantin", "C_Revenant"]
    GROS = ["C_Roncier", "C_Dame", "C_Brumeloup"]
    y = -470.0
    while y < 4000:
        pas = 92 + max(0, y) * .020
        demi = (y + 760) * .40 + 170
        n = int(2 * demi / pas) + 1
        for i in range(n):
            x_, y_ = -demi + (i + g.uniform(.15, .85)) * pas, y + g.uniform(-.35, .35) * pas
            d = math.hypot(x_, y_)
            if d < 268 + 40 * g.random() or (y_ < 0 and abs(x_) < 150 + (y_ + 470) * .1):
                continue
            gros = g.random() < (.05 if d > 700 else 0)
            nm = (GROS if gros else PETITS)[g.integers(len(GROS if gros else PETITS))]
            if y_ < -120 and nm in ("C_Rampant", "C_Suintant"):
                nm = "C_Pantin"
            vise = math.degrees(math.atan2(-y_, -x_)) + g.normal() * 13
            E += monstre_(nm, x_, y_, z_(x_, y_) - 3, vise, g.uniform(.86, 1.22) * (1 if y_ > -120 else .95))
        y += pas * .86
    for x, y, s in ((-1050, 2500, 1.0), (900, 2050, .85), (-620, 3600, 1.05)):          # trois geants dans la foule
        E += monstre_("C_Ravaudeur", x, y, z_(x, y) - 10, math.degrees(math.atan2(-y, -x)), s)
    # --- camera, lumieres
    ecran = camera_((-20, -735, 318), (4, 300, 176), 50, 800, 1024)
    lumiere((.70, .84, 1.0), 2.0, (.45, .62, 1.0), 6, (.60, .70, 1.0), 6, (.026, .034, .055), dc=(.10, .95, .34))
    coups = [(-330, 560), (430, 820), (-60, 1900)]
    for (x, y), k in zip(coups, (2600, 3200, 5200)):
        point((x, y, z_(x, y) + 150), (.55, .72, 1.0), k, 26)
    point((-230, -330, 330), (.80, .86, 1.0), 2100, 60)       # assez de jour pour lire la cape
    point((250, -260, 250), (1.0, .58, .34), 900, 50)
    point((30, 170, 420), (.70, .84, 1.0), 1500, 40)         # contre-jour : il se detache de la foule
    tours_ = [ecran(np.array([orb(a - .60 + .58 * t) + (0, 0, 30) for t in np.linspace(0, 1, 9)])) for a in L[1:]]
    return dict(yeux=regards_(E, ecran), coups=[ecran([(x, y, z_(x, y) + 60)])[0] for x, y in coups], tours=tours_, pied=ecran([(0, 0, z_(0, 0))])[0], tete=ecran([(0, 0, z_(0, 0) + 235)])[0], sol=ecran([(0, 420, 20)])[0])


@peint_nom("affiche7")
def peint_affiche7(T, R):
    h0 = .60
    T.ciel(h0, [(0, (.105, .190, .235)), (.18, (.040, .085, .130)), (.45, (.013, .028, .060)), (1, (.003, .005, .016))],
           (.500, .730, 128, (.90, .83, .66), (.30, .48, .60), .42), (-.08, .66, (.40, .58, .74), 200), 130, 15)
    T.scene([(560, 1500, .20), (1300, 4200, .62)], (.034, .064, .092), (.26, .38, .50))
    T.nappe((.070, .125, .165), .34, .36, .66, 5, (760, 1300))
    for p, k in zip(R["coups"], (1.0, 1.0, .8)):
        T.lueur(p[:2], 110, (.40, .66, 1.4), .26 * k, p[2] - 200)
    # foudre : trois coups du ciel, puis qui saute de l'un a l'autre
    c0, c1, c2 = R["coups"]
    H, W = T.H, T.W
    T.foudre((W * .13, H * 1.03), c0[:2], 1.15, 11, 7, .16, prof=c0[2], k=.85)
    T.foudre((W * .93, H * 1.03), c1[:2], 1.15, 23, 7, .17, prof=c1[2], k=.85)
    T.foudre((W * .30, H * 1.03), (c2[0] - 90, c2[1]), .75, 41, 5, .18, prof=c2[2], k=.7)
    T.yeux(R["yeux"])
    T.foudre(c0[:2], (c0[0] - 150, c0[1] - 26), .7, 5, 2, .24, prof=c0[2] - 60, k=.7)
    T.foudre(c1[:2], (c1[0] + 160, c1[1] - 44), .7, 6, 2, .24, prof=c1[2] - 60, k=.7)
    for P in R["tours"]:
        T.sillage(P, 2.0, (.40, .85, 2.2), .42)
    xc, y0, y1 = R["pied"][0], R["pied"][1], R["tete"][1]
    ici = ((T.Z > 630) & (T.Z < 800) & (np.abs(T.x - xc) < 116) & (T.y > y0 - 4) & (T.y < y1 + 40) & ((T.y > y0 + 26) | (np.abs(T.x - xc - 6) < 46))).astype(np.float32)          # le champion
    T.C = T.C + np.array((.30, .52, .85)) * (.27 * np.exp(-((np.hypot((T.x - xc) / 190, (T.y - (y0 + y1) / 2 - 10) / 230)) ** 2.4)) * (T.Z > 830) * (1 - .55 * sstep(2500, 4500, np.minimum(T.Z, 1e6))))[..., None]
    T.C = T.C * (1 + .70 * ici)[..., None]
    li = np.clip(ici - np.roll(ici, -2, 0), 0, 1) + .55 * np.clip(ici - np.roll(ici, 2, 1), 0, 1) + .35 * np.clip(ici - np.roll(ici, -2, 1), 0, 1)
    T.C = T.C + np.array((1.15, 1.35, 1.45)) * (np.clip(flou(np.minimum(li, 1), .8), 0, 1) * ici * .38 * sstep(y0 + 10, y0 + 120, T.y))[..., None]
    T.finit("T_UI_Carte7", 1.32, 2, .78, [(46, .0, 1.0, .25, .75, (.45, .75, 1.0), 1.5, 1.5, .3), (40, .0, 1.0, .10, .60, (1.0, .22, .10), 1.6, 1.6, -.3)], 1.24, .30, (.24, (.014, .018, .040)), seed=3)


# ================================================================== Vignettes de terrain
def foule_(z_, zone, n, g, vers_, sortes=("C_Pantin", "C_Revenant", "C_Rampant", "C_Decousu"), s=(.9, 1.2), libre=None):
    """Quelques monstres au loin, qui viennent."""
    E = []
    for _ in range(n):
        x, y = g.uniform(zone[0], zone[1]), g.uniform(zone[2], zone[3])
        if libre and not libre(x, y):
            continue
        E += monstre_(sortes[g.integers(len(sortes))], x, y, z_(x, y) - 3, math.degrees(math.atan2(vers_[1] - y, vers_[0] - x)) + g.normal() * 14, g.uniform(*s))
    return E


VW, VH = 1024, 576


@scene_("nt0", VW, VH, 90)
def nt0():
    """Moisson noire : bles charbonneux, chemin de terre, moulin mort, epouvantails, un couchant rouge."""
    g = rg(3)
    xs, ys = np.linspace(-3000, 3000, 380), np.linspace(-520, 5200, 380)
    U, V_ = np.meshgrid(xs, ys)
    bz = lambda e, s, o=4: bruit(U / e, V_ / e, o, s)
    ch = lambda y: 40 + 230 * np.sin(y / 620 + .4) * sstep(-200, 900, y)              # le chemin serpente
    dc = np.abs(U - ch(V_))
    Zs = 90 * bz(1500, 2) * sstep(300, 1500, V_) + 230 * sstep(900, 2600, U - .1 * V_) * sstep(900, 2600, V_) - 16 * np.exp(-(dc / 90) ** 4) + 5 * bz(70, 5)
    c = np.array((.060, .036, .030)) * (1 + .5 * bz(60, 31))[..., None]
    c = melange(c, np.array((.170, .105, .075)), np.exp(-(dc / 80) ** 4) * (.8 + .4 * bz(45, 6)))
    z_ = sol_(xs, ys, Zs, c)
    teinte = (.26, .15, .15)
    y = -330.0
    while y < 3600:
        pas = 74 + max(0, y) * .022
        demi = (y + 640) * .92 + 160
        for i in range(int(2 * demi / pas) + 1):
            x_, y_ = -demi + (i + g.uniform(.2, .8)) * pas, y + g.uniform(-.3, .3) * pas
            if abs(x_ - ch(y_)) < 118 + 14 * g.random() or (math.hypot(x_ - 330, y_ - 640) < 130):
                continue
            modele("S_Ble3" if g.random() < .7 else "S_Ble2", (x_, y_, z_(x_, y_) - 4), g.uniform(0, 360), (g.uniform(.95, 1.25), g.uniform(.95, 1.25), g.uniform(1.0, 1.5)), 0, teinte)
        y += pas * .85
    modele("K_Moulin", (1010, 2650, z_(1010, 2650) - 10), -128, 1.5, .8, None, (.6, .35, 1.1))
    modele("K_Grange", (-1500, 2900, z_(-1500, 2900) - 10), -60, 1.1, .8, None, (.6, .35, 1.1))
    for x, y, r, s in ((330, 640, -108, 1.55), (-560, 1250, -80, 1.5), (-90, 2150, -90, 1.5), (760, 1700, -120, 1.5)):
        modele("S_Epouvantail", (x, y, z_(x, y) - 4), r, s, .4, None, (.8, .55, 1.1))
    modele("K_Charrette", (-360, 560, z_(-360, 560) - 6), 38, 1.0, .5, None, (.8, .55, 1.1))
    modele("TreeDead", (-900, 1500, z_(-900, 1500) - 10), 20, 1.4, .5, None, (.6, .4, 1.1))
    for i in range(16):
        x, y = g.uniform(-900, 1100), g.uniform(700, 2600)
        modele("P_Corbeau", (x, y, 330 + g.uniform(0, 420) + z_(x, y)), g.uniform(120, 260), g.uniform(.7, 1.1), 0, (.05, .04, .05))
    E = foule_(z_, (-420, 520, 950, 2700), 90, g, (0, -500), ("C_Pantin", "C_Revenant", "C_Decousu"), (.95, 1.25), lambda x, y: abs(x - ch(y)) < 130)
    ecran = camera_((-30, -640, 268), (60, 900, 172), 40, VW, VH)
    lumiere((1.0, .42, .22), 2.6, (1.0, .30, .14), 7, (.55, .22, .30), 5, (.050, .026, .034), dc=(-.35, .92, .22))
    point((-200, -420, 420), (1.0, .62, .48), 900, 90)
    return dict(yeux=regards_(E, ecran), sol=ecran([(-1500, 5200, 200)])[0])


@peint_nom("nt0")
def peint_nt0(T, R):
    T.ciel(.55, [(0, (1.05, .22, .055)), (.16, (.62, .085, .045)), (.45, (.180, .026, .040)), (1, (.030, .010, .024))], (.300, .640, 62, (2.1, .95, .42), (1.5, .32, .08), .75), (-.10, .66, (1.5, .42, .14), 170), 0, 6)
    T.scene([(900, 2600, .30), (2000, 5200, .60)], (.34, .060, .040), (.95, .28, .12))
    T.nappe((.42, .085, .055), .40, .46, .66, 5, (1100, 2600))
    T.yeux(R["yeux"], mini=.85, halo=(.62, .04, .02))
    T.finit("T_UI_NT0", 1.20, 2, .76, [(70, 0, 1, .15, .95, (1.0, .32, .08), 1.7, 1.6, .8)], 1.14, .40, reduit=2, seed=1)


@scene_("nt1", VW, VH, 90)
def nt1():
    """Dunes : cretes tranchantes, pyramide enlisee, murs de brique crue, palmiers, une carcasse geante."""
    g = rg(5)
    xs, ys = np.linspace(-3600, 3600, 520), np.linspace(-560, 7000, 520)
    U, V_ = np.meshgrid(xs, ys)
    bz = lambda e, s, o=4: bruit(U / e, V_ / e, o, s)
    ph = (V_ * .92 + U * .38 + 330 * bz(1100, 3)) / 900
    q = ph - np.floor(ph)
    cre = np.where(q < .74, (q / .74) ** 1.5, ((1 - q) / .26) ** 1.1)                   # pente douce puis face raide
    am = sstep(330, 1500, V_ + .25 * np.abs(U)) * (.7 + .5 * bz(1700, 8))
    Zs = 260 * cre * am + 60 * bz(900, 2) * am + 1.3 * np.sin((V_ + U * .5 + 40 * bz(160, 4)) / 11) * sstep(1600, 300, V_)
    c = np.array((.50, .265, .105)) * (1 + .22 * bz(200, 31) + .14 * bz(40, 32))[..., None]
    c = melange(c, np.array((.66, .40, .17)), np.clip(cre ** 3, 0, 1) * .5)
    z_ = sol_(xs, ys, Zs, c, .95, .016, 4, .10)
    modele("K_Pyramide", (1350, 4700, -40), 24, 1.75, .8, None, (.9, .7, 1.05))
    modele("K_MurSable0", (-560, 900, z_(-560, 900) - 78), 100, 1.15)
    modele("K_MurSable1", (-960, 760, z_(-960, 760) - 110), 78, 1.1)
    modele("K_MurSable1", (820, 1500, z_(820, 1500) - 70), 60, 1.1)
    modele("K_PierreLevee", (560, 1150, z_(560, 1150) - 75), 30, .9, 1.0, (1.1, .85, .6))
    for nm, x, y, r, s in (("K_Palmier0", -760, 1250, 30, 1.0), ("K_Palmier1", -1050, 1500, 200, 1.05), ("K_Palmier1", 1100, 2100, 120, 1.0), ("K_Palmier0", 700, 700, 160, .95)):
        modele(nm, (x, y, z_(x, y) - 6), r, s)
    modele("Carcasse", (170, 430, z_(170, 430) - 26), 205, .95, .5, (1.0, .88, .72))
    modele("S_Ossements", (-250, 180, z_(-250, 180) - 4), 50, 1.1)
    E = foule_(z_, (-900, 900, 1500, 3400), 46, g, (0, -500), ("C_Pantin", "C_Revenant", "C_Decousu", "C_Rampant"), (1.0, 1.3))
    ecran = camera_((-60, -640, 262), (40, 900, 190), 42, VW, VH)
    lumiere((1.0, .72, .42), 3.6, (1.0, .56, .26), 6, (.30, .55, .80), 7, (.070, .085, .115), dc=(.62, .72, .36))
    return dict(yeux=regards_(E, ecran), soleil=ecran([(2400, 7000, 900)])[0])


@peint_nom("nt1")
def peint_nt1(T, R):
    T.ciel(.52, [(0, (1.10, .46, .13)), (.22, (.46, .235, .125)), (.50, (.070, .130, .150)), (1, (.010, .040, .072))], (.735, .790, 46, (2.3, 1.5, .75), (1.4, .60, .18), .55), (-.02, .55, (1.1, .60, .28), 190), 0, 12)
    T.scene([(800, 2600, .14), (1900, 7000, .58)], (.52, .235, .090), (.70, .36, .13))
    n = np.clip(T.b(60, 8, 4, 7.0) * 1.4 + .15, 0, 1)                                     # sable qui file au ras des cretes
    k = n * sstep(.30, .42, T.v) * sstep(.66, .52, T.v) * .42 * sstep(900, 2200, np.minimum(T.Z, 1e6))
    T.C = melange(T.C, np.broadcast_to(np.array((.80, .40, .16), np.float32), T.C.shape), k)
    T.yeux(R["yeux"], mini=.85, halo=(.62, .04, .02))
    T.finit("T_UI_NT1", .86, 2, .72, [(60, 0, 1, .10, .70, (1.0, .72, .36), 1.6, .8, 2.2)], 1.26, .42, reduit=2, seed=2, contraste=.34)


@scene_("nt2", VW, VH, 110)
def nt2():
    """Marais aux lanternes : eau noire, ponton creve, lanternes sur pieux, arbres noyes, brume verte."""
    g = rg(9)
    xs, ys = np.linspace(-3200, 3200, 420), np.linspace(-520, 5600, 420)
    U, V_ = np.meshgrid(xs, ys)
    bz = lambda e, s, o=4: bruit(U / e, V_ / e, o, s)
    ile = np.maximum.reduce([np.exp(-(np.hypot((U - x) / a, (V_ - y) / b) * (1 + .3 * bz(130, 7))) ** 4) for x, y, a, b in ((-620, 520, 360, 300), (760, 760, 420, 260), (-300, 1900, 700, 330), (1300, 2300, 800, 400), (-1700, 2600, 900, 500), (480, 3500, 1000, 400), (420, -150, 210, 130))])
    Zs = -46 + 78 * ile * (1 + .3 * bz(90, 3)) + 5 * bz(40, 5)
    c = np.array((.036, .050, .022)) * (1 + .6 * bz(50, 31))[..., None]
    c = melange(c, np.array((.060, .046, .030)), sstep(.0, .4, bz(80, 41)))
    z_ = sol_(xs, ys, Zs, c, .85)
    k = Nodes("eau")
    bs, out, bu = k.n("BsdfPrincipled"), k.n("OutputMaterial"), k.n("Bump")
    bs.inputs["Base Color"].default_value = (.006, .020, .015, 1)
    bs.inputs["Roughness"].default_value = .10
    k.l(k.math("ADD", k.noise(.012, 3), k.math("MULTIPLY", k.noise(.06, 3), .25)), bu.inputs["Height"])
    bu.inputs["Distance"].default_value, bu.inputs["Strength"].default_value = 8, .28
    k.l(bu.outputs[0], bs.inputs["Normal"])
    k.l(bs.outputs[0], out.inputs[0])
    M["eau"] = k.m
    mesh("eau", [(-6000, -700, 0), (6000, -700, 0), (6000, 9000, 0), (-6000, 9000, 0)], [(0, 1, 2, 3)], M["eau"])
    # ponton qui s'enfonce
    for i, (y, x, r, dz) in enumerate(((-260, -60, 92, 4), (130, -40, 88, 6), (520, 0, 84, 2), (900, 60, 80, -14))):
        modele("K_Ponton", (x, y, 34 + dz), r, (1.0, .95, 1.0) if i < 3 else (1.0, .8, 1.0), 1.0, None, (.8, .6, 1.1))
    LA_ = []
    for x, y, r, s in ((-210, 250, 20, 1.0), (200, 620, 160, 1.05), (-420, 1080, 70, 1.05), (560, 1350, 200, 1.1), (-60, 1750, 90, 1.1), (-1150, 1700, 10, 1.1), (1250, 1900, 60, 1.1), (380, 2700, 0, 1.2), (-700, 2900, 120, 1.2)):
        modele("K_Lanternes", (x, y, max(z_(x, y), -20)), r, s, 2.2)
        LA_ += [(x, y, 215 * s)]
    for i in range(70):
        x, y = g.uniform(-1300, 1300), g.uniform(-330, 2300)
        if abs(x) < 130 and y < 1150:
            continue
        zz = z_(x, y)
        if zz > 2:
            modele("K_Roseau%d" % (i % 2), (x, y, zz), g.uniform(0, 360), g.uniform(.8, 1.3), .6, None, (.8, .55, 1.1))
        else:
            modele("K_Nenuphar%d" % (i % 2), (x, y, 1), g.uniform(0, 360), g.uniform(.6, 1.1), .8, None, (.9, .6, 1.1))
    for i in range(46):                                     # joncs au pied des iles
        a = g.uniform(0, 2 * PI)
        x0, y0, ra, rb = ((-620, 520, 330, 270), (760, 760, 390, 235), (420, -150, 190, 120))[i % 3]
        x, y = x0 + math.cos(a) * ra, y0 + math.sin(a) * rb
        modele("K_Roseau%d" % (i % 2), (x, y, z_(x, y)), g.uniform(0, 360), g.uniform(.9, 1.4), .6, None, (.8, .55, 1.1))
    for x, y, r, s in ((-820, 640, 30, 1.7), (930, 860, 200, 1.9), (-380, 2050, 100, 2.0), (1500, 2500, 10, 2.4), (-1800, 2700, 160, 2.4)):
        modele("TreeDead", (x, y, z_(x, y) - 14), r, s, .5, None, (.7, .42, 1.1))
    modele("K_Barque", (330, 200, -4), 148, 1.15, .6, None, (.8, .6, 1.1))
    modele("K_Pilotis", (-1050, 2250, -10), 30, 1.3, 1.5, None, (.8, .5, 1.1))
    E = foule_(z_, (-1200, 1300, 700, 2500), 60, g, (0, -500), ("C_Suintant", "C_Rampant", "C_Revenant", "C_Vasard" if existe("C_Vasard") else "C_Pantin"), (1.0, 1.4), lambda x, y: abs(x) > 150)
    ecran = camera_((-20, -620, 262), (40, 900, 150), 42, VW, VH)
    lumiere((.45, .85, .70), 1.1, (.30, .90, .60), 4, (.50, .70, .60), 4, (.022, .044, .036), dc=(.15, .95, .30))
    for i, (x, y, z) in enumerate(LA_):
        point((x, y, z), (1.0, .52, .13), 230 if i < 5 else 420, 16)
    point((-250, -420, 380), (.55, .85, .70), 420, 80)
    return dict(yeux=regards_(E, ecran), lamp=ecran(LA_))


@peint_nom("nt2")
def peint_nt2(T, R):
    T.ciel(.56, [(0, (.120, .230, .135)), (.25, (.045, .105, .070)), (.6, (.013, .038, .034)), (1, (.004, .012, .016))], (.660, .815, 40, (.80, .98, .66), (.24, .50, .27), .42), (-.10, .60, (.26, .48, .30), 170), 60, 21)
    T.scene([(800, 2400, .26), (1700, 5200, .62)], (.050, .115, .068), (.16, .32, .18))
    T.nappe((.100, .200, .120), .50, .40, .62, 5, (900, 2000))
    T.nappe((.070, .150, .095), .24, .12, .50, 8, (620, 1500))
    T.yeux(R["yeux"], mini=.85, halo=(.62, .04, .02))
    for x, y, z in R["lamp"]:
        f = 1100 / max(z, 500)
        T.lueur((x, y), 46 * min(f, 1.6), (1.5, .62, .10), .34, z - 60)
        T.lueur((x, y), 150 * min(f, 1.5), (1.0, .45, .08), .055)
    T.finit("T_UI_NT2", 1.25, 2, .76, [(60, 0, 1, .20, .85, (.95, .85, .30), 1.9, 1.0, .0)], 1.18, .44, reduit=2, seed=3)


@scene_("nt3", VW, VH, 90)
def nt3():
    """Front des cendres : trous d'obus, barbeles, murs creves, canons muets, un horizon qui brule."""
    g = rg(12)
    xs, ys = np.linspace(-3200, 3200, 480), np.linspace(-560, 6000, 480)
    U, V_ = np.meshgrid(xs, ys)
    bz = lambda e, s, o=4: bruit(U / e, V_ / e, o, s)
    Zs = 46 * bz(420, 3) + 10 * bz(80, 5) + 120 * sstep(1800, 4200, V_) * (1 + .6 * bz(900, 6))
    eau = np.zeros_like(Zs)
    for i in range(110):                                    # trous d'obus
        x, y, r = g.uniform(-2600, 2600), g.uniform(-250, 4800), g.uniform(70, 260)
        d = np.hypot(U - x, V_ - y) * (1 + .18 * bz(70, 9)) / r
        Zs = Zs - r * .34 * np.exp(-(d * 1.15) ** 3) + r * .11 * np.exp(-((d - 1.05) / .22) ** 2)
        eau = np.maximum(eau, sstep(.5, .2, d))
    c = np.array((.105, .096, .092)) * (1 + .6 * bz(90, 31) + .4 * bz(26, 32))[..., None]
    c = melange(c, np.array((.270, .250, .235)), .7 * sstep(.05, .40, bz(170, 41)))            # cendre claire
    c = melange(c, np.array((.030, .026, .026)), .8 * eau)
    z_ = sol_(xs, ys, Zs, c)
    ferre("rouille", (.110, .050, .030))
    for y0, x0, x1, dz in ((330, -760, -130, 0), (420, 260, 980, 0), (1000, -300, 700, 0), (1500, -1300, -300, 0)):          # rouleaux de barbeles
        n = int((x1 - x0) / 3)
        q = np.arange(n)
        x = x0 + q * 3.0
        y = y0 + 46 * np.sin(x / 190)
        P = np.stack([x, y + 34 * np.cos(q * .22), np.array([z_(a, b) for a, b in zip(x, y)]) + 36 + 34 * np.sin(q * .22)], 1)
        o = tu(P, 1.9, 5, "rouille", None, True)
        V = [P[i] for i in range(0, n, 5)]
        for p in V[::1]:
            d = g.normal(size=3)
            d = d / np.linalg.norm(d) * 5.5
            tu([p - d * 1.3, p + d * 1.3], [1.2, 1.2], 4, "rouille", 3)
        for x_ in np.arange(x0, x1, 170):
            y_ = y0 + 46 * math.sin(x_ / 190)
            zz = z_(x_, y_)
            for s in (-1, 1):
                tu([(x_ + s * 34, y_, zz - 8), (x_ - s * 26, y_ + 6, zz + 96)], [4.6, 4.0], 7, "rouille", 6)
    for nm, x, y, r, s in (("S_RuineA", -820, 1150, 70, 1.5), ("S_RuineB", 900, 1050, 115, 1.5), ("S_RuineB", -260, 2200, 95, 1.7), ("Ruin", 330, 2050, 30, 1.6), ("K_ParapetCasse", 1300, 2100, 100, 1.2), ("Chariot", 480, 560, 215, 1.0), ("K_Tour", -1500, 2900, 0, 1.7), ("K_HautFourneau", 1650, 3600, 200, 1.3)):
        if existe(nm):
            modele(nm, (x, y, z_(x, y) - 14), r, s, .8, None, (.45, .50, 1.08))
    for x, y, r, s in ((-1050, 700, 10, 1.6), (1080, 640, 120, 1.7), (70, 1650, 200, 1.6), (-1350, 1900, 80, 1.8), (620, 2700, 10, 1.7)):
        modele("TreeDead", (x, y, z_(x, y) - 10), r, s, .4, None, (.35, .32, 1.1))
    ferre("fonte_c", (.050, .046, .048))
    for x, y, a, ha, s in ((-150, 640, 150, 24, 1.25), (640, 900, 35, 32, 1.35), (-560, 1700, 60, 40, 1.5), (120, 2300, 130, 30, 1.6)):
        o = [lathe([(.01, -52), (9, -50), (17, -44), (19, -30), (16, 10), (13, 12), (15, 16), (12, 20), (10.5, 118), (14, 124), (13.5, 134), (8, 136), (7, 100)], 28, M["fonte_c"])]
        tr(o, ((0, 0, 0), (0, 90 - ha, 0), 1.0), ((0, 0, 52), (0, 0, 0), 1.0))
        o += [tu([(-6, q * 13, 48), (-70, q * 16, 22), (-138, q * 7, 4)], [7, 7.5, 6], 8, "rouille", 10) for q in (-1, 1)]      # affut
        for q in (-1, 1):                                   # roues
            o.append(place(rond(46, 5.0, "rouille", (0, 0, 0), (90, 0, 0), n=60, seg=10), (0, q * 30, 48)))
            o += [tu([(0, q * 30, 48), (45 * math.cos(b), q * 30, 48 + 45 * math.sin(b))], [4.2, 3.0], 7, "rouille", 4) for b in np.linspace(0, 2 * PI, 9)[:-1]]
            o.append(boule((0, q * 31, 48), (9, 9, 9), "fonte_c", 3))
        tr(o, ((0, 0, 0), (0, 0, a), s), ((x, y, z_(x, y) - 6), (0, 0, 0), 1.0))
    for i in range(26):
        x, y = g.uniform(-1100, 1100), g.uniform(-230, 1500)
        modele(("S_Pics", "S_Ossements", "S_RocNoir0", "K_Galet0")[i % 4], (x, y, z_(x, y) - 4), g.uniform(0, 360), (.95, .9, .25, .35)[i % 4], .5, None, (.5, .55, 1.05))
    for x, y in ((-330, 250), (420, 330), (700, 1500), (-900, 1500)):                      # braises dans les trous
        lumi("braise_s", (1.0, .26, .04), 7.0)
        for _ in range(16):
            p = np.array((x, y, 0)) + g.normal(size=3) * (26, 26, 0)
            place(ico(1, M["braise_s"]), (p[0], p[1], z_(p[0], p[1]) + 1), (0, 0, 0), g.uniform(1.5, 4.5))
    E = foule_(z_, (-1000, 1000, 1200, 3300), 60, g, (0, -500), ("C_Pantin", "C_Revenant", "C_Decousu", "C_Rampant"), (1.0, 1.3))
    ecran = camera_((-20, -640, 250), (30, 900, 190), 42, VW, VH)
    lumiere((1.0, .50, .24), 2.4, (1.0, .40, .16), 6, (.45, .52, .66), 6, (.055, .056, .064), dc=(-.15, .94, .22))
    for x, y in ((-330, 250), (420, 330), (700, 1500), (-900, 1500)):
        point((x, y, z_(x, y) + 40), (1.0, .36, .08), 520, 20)
    point((-260, -440, 420), (.85, .84, .90), 760, 90)
    return dict(yeux=regards_(E, ecran), feux=ecran([(x, y, z_(x, y) + 20) for x, y in ((-330, 250), (420, 330), (700, 1500), (-900, 1500))]),
                fumees=ecran([(-1300, 4300, 150), (500, 4800, 150), (1900, 4000, 150), (-300, 3500, 150)]))


@peint_nom("nt3")
def peint_nt3(T, R):
    T.ciel(.54, [(0, (1.45, .46, .09)), (.13, (.56, .180, .075)), (.36, (.135, .090, .085)), (1, (.026, .026, .034))], None, (-.16, .62, (1.2, .48, .16), 180), 0, 31)
    for i, p in enumerate(R["fumees"]):                     # colonnes de fumee
        g, nf = rg(i), T.b(30, 4 + i, 4)
        for j in range(34):
            q = j / 33
            x0, y0, r = p[0] + (120 * q ** 1.5 + 26 * math.sin(q * 6 + i)) * T.e, p[1] + 330 * q * T.e, (12 + 60 * q ** .8) * T.e
            d = np.hypot(T.x - x0 - g.normal() * 9, T.y - y0) / r
            T.S_ = melange(T.S_, np.broadcast_to(np.array((.075, .062, .062) if q > .16 else (.60, .20, .06), np.float32), T.S_.shape), np.exp(-d ** 2.4) * .30 * (1 - q) ** .5 * np.clip(1 + .9 * nf, 0, 1.6))
    T.scene([(900, 2600, .16), (1900, 6000, .60)], (.215, .092, .050), (.80, .30, .09))
    T.nappe((.23, .125, .085), .26, .42, .62, 5, (1100, 2400))
    T.yeux(R["yeux"], mini=.85, halo=(.62, .04, .02))
    for x, y, z in R["feux"]:
        T.lueur((x, y), 46 * min(1100 / z, 1.6), (1.6, .50, .10), .45, z - 80)
    T.finit("T_UI_NT3", 1.12, 2, .76, [(110, 0, 1, .02, 1.0, (.55, .52, .52), 1.9, .9, .9), (60, 0, 1, .1, .8, (1.0, .42, .12), 1.6, 1.5, .8)], 1.22, .42, reduit=2, seed=4, contraste=.30)


if __name__ == "__main__":
    for q in sys.argv[sys.argv.index("--") + 1:]:
        for n in q.split(","):
            try:
                SCENES[n]()
            except Exception:
                import traceback
                traceback.print_exc()
                log("Error", n)
    log("FINI")
