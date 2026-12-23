"""Textures de sol raccordables, fabriquees en 3D : pierres, herbe et feuilles modelisees, vues de dessus.

Lancer : blender -b --factory-startup -P Art/tiles.py -- herbe terre paves sousbois roche
Sorties : T_<nom>_C (couleur + hauteur dans alpha) et T_<nom>_N (relief).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from blib import *

RES = 2048


def grid(n=RES):
    a = (np.arange(n) + .5) / n
    X, Y = np.meshgrid(a, a)
    return np.stack([X, Y, np.zeros_like(X)], -1).reshape(-1, 3)


UVW = grid()


def noise(freq, octv=4, seed=0, ridged=False, gain=.5):
    return fbm(UVW * freq, octv, seed, freq, gain, ridged).reshape(RES, RES)


def blur(A, px):
    """Flou gaussien periodique (FFT) : ne casse pas le raccord."""
    f = np.fft.fftfreq(A.shape[0])
    g = np.exp(-2 * (math.pi * px) ** 2 * f ** 2)
    if A.ndim == 3:
        return np.stack([blur(A[:, :, k], px) for k in range(A.shape[2])], 2)
    return np.fft.ifft2(np.fft.fft2(A) * g[None, :] * g[:, None]).real.astype(np.float32)


def lerp(a, b, t):
    t = np.asarray(t)[..., None] if np.ndim(b) == 1 or np.ndim(a) == 1 or np.asarray(a).ndim == 3 else t
    return a + (b - a) * t


def col(*c):
    return np.array(c, np.float32)


# ------------------------------------------------------------------ Rendu a plat des objets poses sur la tuile
def attr_mat(name, rough=.8):
    """Couleur donnee par sommet x teinte propre a l'objet."""
    k = Nodes(name)
    a = k.n("Attribute", attribute_name="col")
    oi = k.n("ObjectInfo")
    rn = k.n("SeparateColor")          # hasard commun a toutes les copies d'un meme objet
    k.l(oi.outputs["Color"], rn.inputs[0])
    v = k.ramp(rn.outputs[0], 0, 1, .72, 1.28, False)
    hs = k.n("HueSaturation")
    k.val(hs.inputs["Hue"], k.ramp(rn.outputs[1], 0, 1, .485, .515, False))
    k.val(hs.inputs["Value"], v)
    k.l(a.outputs["Color"], hs.inputs["Color"])
    em, out = k.n("Emission"), k.n("OutputMaterial")
    k.l(hs.outputs[0], em.inputs[0])
    k.l(em.outputs[0], out.inputs[0])
    PASS[k.m.name] = {"tree": k.t, "out": out, "bsdf": em.outputs[0], "em": em, "C": hs.outputs[0]}
    return k.m


def add_z():
    """Passe hauteur : z du point (cm) / 100 + 0.5."""
    for m in bpy.data.materials:
        p = PASS.get(m.name)
        if p and "Z" not in p:
            t = p["tree"]
            g = t.nodes.new("ShaderNodeNewGeometry")
            s = t.nodes.new("ShaderNodeSeparateXYZ")
            t.links.new(g.outputs["Position"], s.inputs[0])
            a = t.nodes.new("ShaderNodeMath")
            a.operation = "MULTIPLY_ADD"
            a.inputs[1].default_value, a.inputs[2].default_value = .01, .5
            t.links.new(s.outputs[2], a.inputs[0])
            p["Z"] = a.outputs[0]


def scatter(protos, places, size):
    """places : (proto, x, y, z, rx, ry, rz, echelle), recopies aux bords pour le raccord."""
    col_ = bpy.context.scene.collection
    rng = np.random.default_rng(77)
    for i, x, y, z, rx, ry, rz, s in places:
        hue = (*rng.random(3), 1)
        rad = max(protos[i].dimensions) * s * .75
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                X, Y = x + ox, y + oy
                if abs(X) < size / 2 + rad and abs(Y) < size / 2 + rad:
                    o = bpy.data.objects.new("i", protos[i].data)
                    o.location = (X, Y, z)
                    o.rotation_euler = (rx, ry, rz)
                    o.scale = (s, s, s)
                    o.color = hue
                    col_.objects.link(o)
    for p in protos:
        p.hide_render = True


def render(size, samples=8):
    s = bpy.context.scene
    add_z()
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    c.data.type, c.data.ortho_scale = "ORTHO", size
    c.location = (0, 0, 600)
    c.data.clip_end = 2000
    s.collection.objects.link(c)
    s.camera = c
    s.render.resolution_x = s.render.resolution_y = RES
    s.render.film_transparent = True
    s.render.filter_size = 1.0
    s.view_settings.view_transform = "Raw"
    s.cycles.samples = samples
    s.render.image_settings.file_format = "OPEN_EXR"
    s.render.image_settings.color_depth = "32"
    s.render.image_settings.color_mode = "RGBA"
    R = {}
    for which in ("C", "Z"):
        for m in bpy.data.materials:
            p = PASS.get(m.name)
            if p:
                p["tree"].links.new(p[which], p["em"].inputs[0])
                p["tree"].links.new(p["em"].outputs[0], p["out"].inputs[0])
        f = os.path.join(OUT, "_tile_%s_%s.exr" % (NAME, which))
        s.render.filepath = f
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(f)
        im.colorspace_settings.name = "Non-Color"
        R[which] = pixels(im).copy()
        bpy.data.images.remove(im)
        os.remove(f)
    a = np.clip(R["C"][:, :, 3], 0, 1)
    k = np.maximum(a, 1e-3)[..., None]
    return R["C"][:, :, :3] / k, (R["Z"][:, :, 0] / k[:, :, 0] - .5) * 100, a


def boite(A, r):
    """Moyenne glissante periodique, fenetre de cote r+1 ancree en haut a gauche."""
    for ax in (0, 1):
        S = np.cumsum(np.concatenate([A, np.take(A, range(r + 1), ax)], ax), ax, dtype=np.float64)
        S = np.concatenate([np.zeros_like(np.take(S, [0], ax)), S], ax)
        n = A.shape[ax]
        A = (np.take(S, range(r + 1, n + r + 1), ax) - np.take(S, range(n), ax)) / (r + 1)
    return A.astype(np.float32)


def aplats(C, H, r):
    """Filtre de Kuwahara : chaque point prend la moyenne du quart voisin le plus calme, comme un aplat de pinceau."""
    L = C @ np.array([.3, .59, .11], np.float32)
    h = (H - H.mean()) / (H.std() + 1e-6) * L.mean() * .35
    B = np.concatenate([C, H[..., None]], 2)
    m, v = boite(B, r), boite(L[..., None], r)[..., 0]
    s = boite((L * L)[..., None], r)[..., 0] - v ** 2 + boite((h * h)[..., None], r)[..., 0] - boite(h[..., None], r)[..., 0] ** 2
    best, out = None, None
    for dx, dy in ((0, 0), (r, 0), (0, r), (r, r)):
        q, w = np.roll(s, (dy, dx), (0, 1)), np.roll(m, (dy, dx), (0, 1))
        if best is None:
            best, out = q, w
        else:
            k = q < best
            best, out = np.where(k, q, best), np.where(k[..., None], w, out)
    return out[..., :3], out[..., 3]


def doux_(freq, octv, seed, q=8):
    """Bruit lent calcule en petit puis agrandi, periodique."""
    n = RES // q
    A = fbm(grid(n) * freq, octv, seed, freq).reshape(n, n)
    x = (np.arange(RES) + .5) / q - .5
    i, f = np.floor(x).astype(int), (x - np.floor(x)).astype(np.float32)
    A = A[i % n] * (1 - f)[:, None] + A[(i + 1) % n] * f[:, None]
    return (A[:, i % n] * (1 - f) + A[:, (i + 1) % n] * f).astype(np.float32)


def touches(size, pas, seed, allonge=2.0):
    """Coups de brosse periodiques : numero du coup, position en travers, distance au bord."""
    n = max(4, int(round(size / pas)))
    q = np.random.default_rng(seed)
    pts = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + q.uniform(.1, .9, (n * n, 2))) / n
    P = UVW[:, :2].reshape(RES, RES, 2)
    w = np.stack([doux_(9, 3, seed + 1), doux_(9, 3, seed + 2)], 2) * .25 / n
    an = doux_(3, 2, seed + 3) * 2.4 + .7
    ca, sa = np.cos(an), np.sin(an)
    Q = np.mod(P + w, 1)
    ci = np.floor(Q * n).astype(int)
    b1, b2 = np.full((RES, RES), 99., np.float32), np.full((RES, RES), 99., np.float32)
    I = np.zeros((RES, RES), int)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx, cy = ci[..., 0] + dx, ci[..., 1] + dy
            i = np.mod(cy, n) * n + np.mod(cx, n)
            d = (Q - pts[i] - np.stack([np.floor(cx / n), np.floor(cy / n)], 2)) * n
            m = np.sqrt((d[..., 0] * ca + d[..., 1] * sa) ** 2 / allonge + (d[..., 1] * ca - d[..., 0] * sa) ** 2 * allonge)
            k = m < b1
            b2 = np.where(k, b1, np.minimum(b2, m))
            b1, I = np.where(k, m, b1), np.where(k, i, I)
    return I, n * n, (b2 - b1).astype(np.float32)


def moyenne(A, I, n):
    c = np.maximum(np.bincount(I.ravel(), minlength=n), 1)
    return np.stack([(np.bincount(I.ravel(), A[..., k].ravel(), n) / c)[I] for k in range(A.shape[2])], 2).astype(np.float32)


def peint(C, H, size, pas, seed, force=1.0):
    """Repeint la tuile : aplats, coups de brosse larges puis fins, ombres violettes et lumieres chaudes."""
    px = size / RES
    K, HK = aplats(C, H, max(3, int(pas * .30 / px)))
    r = np.random.default_rng(seed)
    for p, a, b in ((pas * 2.2, .30, .15), (pas, .38, .12)):
        I, n, e = touches(size, p, seed + int(p * 10))
        T = moyenne(K, I, n)
        proche = np.exp(-(np.abs(T - K).sum(2) / (K.mean() * .9)) ** 2)      # ne bave pas par-dessus les joints
        K = K + (T - K) * (a * proche * force)[..., None]
        g = r.normal(size=n).astype(np.float32)[I]
        t = r.normal(size=n).astype(np.float32)[I]
        K = K * (1 + b * g * force)[..., None] * (1 + np.stack([t, t * .15, -t], 2) * .045 * force)
        K = K * (1 - .16 * force * np.clip(1 - e / .10, 0, 1) * (g < 0))[..., None]
    L = K @ np.array([.3, .59, .11], np.float32)
    m = float(np.median(L))
    u = np.clip((L / m - 1) * .9, -1, 1)[..., None]
    K = K * np.where(u < 0, 1 + u * (col(.10, .22, -.20) * force), 1 + u * (col(.16, .06, -.12) * force))
    return K + (C - K) * .46, H + (HK - H) * .22


def finish(name, C, H, size, strength=1.0, cav=.55, light=.35, hi=.22, pas=9.0, force=1.0, net=None, vif=None):
    """Peint l'ombre des creux et la lumiere des aretes, ecrit couleur+hauteur et relief."""
    px = size / RES
    d1, d2, d3 = H - blur(H, 2.5 / px), H - blur(H, 9 / px), H - blur(H, 30 / px)
    occ = np.clip(1 + cav * (np.clip(d1 / 1.6, -1, .0) * .55 + np.clip(d2 / 4.5, -1, 0) * .75 + np.clip(d3 / 12, -1, 0) * .5), .12, 1)
    edge = np.clip(d1 / 1.4, 0, 1) * hi
    gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px)
    gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * px)
    # Leger eclairage peint, venant du haut a gauche comme le soleil du niveau
    l = np.clip((gx * .55 - gy * .85) * .35, -1, 1) * light
    C = C * (occ * (1 + l) * (1 + edge))[..., None]
    C = lerp(C, C * col(.62, .66, 1.05), np.clip((1 - occ) * .8, 0, 1))
    H0 = H
    C, H = peint(C, H, size, pas, 300 + len(name) * 7, force)
    # Par-dessus la peinture, les blessures restent nettes : trait sombre (net), cassure fraiche et claire (vif)
    if vif is not None:
        C = C + (C * 1.55 + .018 - C) * vif[..., None]
        H = H + (H0 - H) * np.clip(vif, 0, 1)
    if net is not None:
        C = C * (1 - net[..., None] * col(.88, .87, .80))
        H = H + (H0 - H) * np.clip(net * 1.5, 0, 1)
    gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px)
    gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * px)
    n = np.stack([-gx * strength, -gy * strength, np.ones_like(H)], 2)
    n /= np.linalg.norm(n, axis=2)[..., None]
    n[:, :, 1] *= -1
    lo, hi_ = np.percentile(H, 1), np.percentile(H, 99)
    A = np.clip((H - lo) / (hi_ - lo + 1e-6), 0, 1)
    save_png("T_%s_C" % name, np.concatenate([np.clip(C, 0, 1), A[..., None]], 2), True)
    save_png("T_%s_N" % name, n * .5 + .5)
    # Apercu : tuile repetee 2x2 pour verifier le raccord
    q = np.clip(C, 0, 1)[::2, ::2]
    save_png("tile_%s" % name, np.tile(q, (2, 2, 1))[::2, ::2], True, PREVIEW)
    log("texture", name, "moyenne", C.mean((0, 1)).round(3))


def pebbles(mat, seeds, tint):
    out = []
    for s in seeds:
        o = rock(s, (100, 100, 62), 18, 3, .55, .95, .06, .05, mat)
        P = getV(o)
        n = fbm(P / 40 + s, 3, s)
        c = np.array(tint[s % len(tint)], np.float32)[None] * (1 + .35 * n)[:, None]
        set_col(o, "col", np.concatenate([np.clip(c, 0, 1), np.ones((len(c), 1), np.float32)], 1))
        out.append(o)
    return out


# ------------------------------------------------------------------ Tuiles
def teinte(o, c, var, pas, seed, haut=None):
    """Couleur par sommet, bruitee ; haut = (base, pente) assombrit le bas."""
    V = getV(o)
    k = fbm(V / pas + seed, 4, seed)
    K = np.array(c, np.float32)[None] * (1 + var * k)[:, None]
    if haut:
        K = K * np.clip(haut[0] + V[:, 2:3] * haut[1], .35, 1.5)
    set_col(o, "col", np.concatenate([np.clip(K, .01, 1), np.ones((len(V), 1), np.float32)], 1).astype(np.float32))
    return o


def racine(seed, m):
    """Racine qui plonge et ressort du sol, avec deux radicelles."""
    r = np.random.default_rng(seed)
    L = r.uniform(150, 270)
    P = np.array([(L * k - L / 2, r.normal() * 17 * (k > 0), 2.4 * math.sin(k * 9 + seed) + .6) for k in np.linspace(0, 1, 6)])
    T = [(spline(P, 60), np.linspace(r.uniform(4.6, 6.4), .9, 60) * (1 + .12 * np.sin(np.arange(60) * .8 + seed)))]
    for q in (14, 32):
        a = T[0][0][q]
        s = r.choice([-1, 1])
        B_ = spline(np.array([a, a + (16, s * 14, .8), a + (38, s * r.uniform(26, 44), -.5), a + (54, s * r.uniform(40, 66), -3.5)]), 24)
        T.append((B_, np.linspace(T[0][1][q] * .55, .5, 24)))
    o = []
    for P_, R_ in T:
        q = tube(P_, R_, 9, m, "racine")
        V = getV(q)
        setV(q, V + getN(q) * (fbm(V / np.array((26, 3.2, 3.2)) + seed, 4, seed) * .9)[:, None])
        o.append(teinte(q, (.118, .080, .054), 1.1, np.array((26, 3.2, 3.2)), seed, (.55, .10)))
    return join(o, "racine")


def os_(seed, m):
    """Os a demi enterre."""
    r = np.random.default_rng(seed)
    L = r.uniform(24, 40)
    R_ = np.interp(np.linspace(0, 1, 26), [0, .07, .2, .8, .93, 1], [2.4, 3.3, 1.5, 1.6, 3.1, 2.0])
    o = tube(spline(np.array([(-L / 2, 0, 0), (-L * .2, 1.6, .7), (L * .2, 1.2, .5), (L / 2, -.5, 0)]), 26), R_, 9, m, "os")
    return teinte(o, (.400, .335, .235), .7, 5, seed)


def terre():
    """Chemin de terre qui a vecu : croute de boue craquelee, strates, ornieres, pas, griffures, racines, os, eclats de dalle."""
    size = 600
    reset()
    m = attr_mat("galet")
    r = np.random.default_rng(4)
    pr = pebbles(m, range(8), [(.200, .176, .170), (.250, .210, .170), (.120, .108, .122), (.170, .150, .130)])
    pl = []
    nid = r.uniform(-size / 2, size / 2, (13, 2))

    def pose(i, xy, z, s, pen=0.0):
        x, y = (np.asarray(xy) + size / 2) % size - size / 2
        pl.append((int(i), float(x), float(y), z, r.normal() * pen, r.normal() * pen, r.uniform(0, 6.28), s))
    for i in range(980):                                     # gravier en nids, quelques gros cailloux enfonces
        s = .030 + .15 * r.random() ** 4.5
        pose(r.integers(8), nid[r.integers(13)] + r.normal(0, 34, 2) if i % 4 else r.uniform(-300, 300, 2), r.uniform(-1.5, 1.6) - s * 9, s, .2)
    n0 = len(pr)
    for i in range(6):                                       # eclats de dalles emportes
        o = rock(60 + i, (100, 74, 15), 14, 3, .5, .9, .02, .03, m)
        pr.append(teinte(o, [(.200, .205, .245), (.240, .225, .205), (.150, .158, .195)][i % 3], .6, 16, i))
    for c in nid[:4]:
        for _ in range(5):
            pose(n0 + r.integers(6), c + r.normal(0, 30, 2), r.uniform(-2.5, 1.5), .13 + .30 * r.random() ** 2, .16)
    n0 = len(pr)
    pr += [racine(i, m) for i in range(5)]
    for i in range(9):
        pose(n0 + i % 5, r.uniform(-300, 300, 2), r.uniform(-2.2, .6), r.uniform(.55, 1.05))
    n0 = len(pr)
    pr += [os_(i, m) for i in range(3)]
    for i in range(6):
        pose(n0 + i % 3, r.uniform(-300, 300, 2), r.uniform(-.6, 1.0), r.uniform(.7, 1.1), .1)
    n0 = len(pr)
    pr += [leaf(i, m, 10 + i % 3 * 2, 3.6 + i % 3, [(.150, .072, .028), (.105, .055, .030), (.180, .100, .038), (.080, .062, .036)]) for i in range(6)]
    pr += [blade_tuft(170 + i, m, 20, 13, 9, [(.040, .080, .030), (.060, .095, .030), (.110, .105, .045)], 1.5, 1.4) for i in range(4)]
    for i in range(190):
        pose(n0 + r.integers(6), nid[r.integers(13)] + r.normal(0, 62, 2), r.uniform(1, 4), r.uniform(.6, 1.2), .3)
    for i in range(150):
        pose(n0 + 6 + r.integers(4), nid[4 + r.integers(5)] + r.normal(0, 24, 2), -1.0, r.uniform(.5, 1.2))
    scatter(pr, pl, size)
    C, Z, A = render(size)
    n1, n2, n3, n4 = noise(3, 5, 1), noise(9, 5, 2), noise(30, 4, 3), noise(80, 3, 8)
    XY = UVW[:, :2].reshape(RES, RES, 2) * size
    X, Y = XY[..., 0], XY[..., 1]
    # Strates : la croute part par plaques, a bord net
    s = n1 * .85 + n2 * .55 + n3 * .16 + n4 * .05
    niv = [sstep(t - .018, t + .018, s) for t in (-.34, -.10, .13, .36)]
    g = n1 * 5 + n2 * 2.4 + n3 * 1.0 + n4 * .5 + sum(niv) * 1.7
    G = lerp(col(.050, .037, .033), col(.092, .064, .048), niv[0])
    G = lerp(G, col(.150, .104, .072), niv[1])
    G = lerp(G, col(.205, .146, .100), niv[2])
    G = lerp(G, col(.290, .215, .150), niv[3])
    G = G * (1 + n3 * .40 + n4 * .55)[..., None]
    # Boue sechee : plaques recourbees separees par de vraies fentes
    I, nb, e = touches(size, 27, 77, 1.15)
    e = e + n4 * .05 + n3 * .03
    mz = sstep(.0, .16, noise(4, 4, 31) + n3 * .10)
    fente = (1 - sstep(.045, .095, e)) * mz
    q = np.random.default_rng(6).normal(size=(nb, 2)).astype(np.float32)[I]
    g = g + mz * (1.5 * sstep(.04, .22, e) + 1.5 * np.exp(-((e - .15) / .06) ** 2) + q[..., 0] * .7) - fente * 2.5
    G = G * (1 + mz * (q[..., 1] * .13 + .10))[..., None]
    G = lerp(G, G * col(1.25, 1.18, 1.10) + .012, mz * np.exp(-((e - .14) / .055) ** 2) * .8)
    # Ornieres de chariot, avec la marque des planches
    creux = np.zeros_like(X)
    tour = 2 * math.pi / size
    ax = 300 + 46 * np.sin(X * tour) + 16 * np.sin(X * tour * 2 + 1.2) + n2 * 9
    fane = sstep(-.18, .10, noise(3, 3, 41))
    for d in (-46, 46):
        k = np.abs(Y - ax - d)
        creux += np.exp(-(k / 7.5) ** 4) * (2.6 + 1.0 * (np.sin(X * tour * 40) > .3)) * fane
        g = g + np.exp(-((k - 11) / 3.2) ** 2) * 1.3 * fane

    # Pas : bottes de sbires, pattes de loup, et trois coups de griffe geants
    def ell(x0, y0, an, a, b):
        dx, dy = (X - x0 + 300) % 600 - 300, (Y - y0 + 300) % 600 - 300
        return np.sqrt(((dx * math.cos(an) + dy * math.sin(an)) / a) ** 2 + ((dy * math.cos(an) - dx * math.sin(an)) / b) ** 2)

    def suite(x0, y0, an, n, pas, large):
        for i in range(n):
            sd = 1 if i % 2 else -1
            yield x0 + math.cos(an) * i * pas - math.sin(an) * sd * large, y0 + math.sin(an) * i * pas + math.cos(an) * sd * large, sd
    for x0, y0, an, n in ((60, 90, .35, 6), (420, 500, 2.5, 5), (330, 170, 1.2, 4)):
        for cx, cy, sd in suite(x0, y0, an, n, 40, 10):
            b = an + sd * .14
            c_, s_ = math.cos(b), math.sin(b)
            D = np.minimum(ell(cx + c_ * 6, cy + s_ * 6, b, 11, 5.6), ell(cx - c_ * 10, cy - s_ * 10, b, 5.2, 4.8))
            creux += (1 - sstep(.86, 1.04, D + n4 * .1)) * (2.2 + .8 * (np.sin((X * c_ + Y * s_) * 1.5) > 0))
            g = g + np.exp(-((D - 1.18) / .13) ** 2) * .9
    for x0, y0, an, n in ((180, 330, -.6, 6), (500, 300, .9, 4)):
        for cx, cy, sd in suite(x0, y0, an, n, 34, 9):
            D = ell(cx, cy, an, 6, 7)
            for f in (-.75, -.25, .25, .75):
                D = np.minimum(D, ell(cx + math.cos(an + f) * 11, cy + math.sin(an + f) * 11, an + f * .6, 4.6, 2.5))
            creux += (1 - sstep(.86, 1.05, D)) * 2.4
    for i in range(3):
        D = ell(140 + i * 17 + n2 * 6, 480 - i * 9, .9 + i * .05, 52 - i * 7, 3.1)
        creux += (1 - sstep(.55, 1.0, D)) * 4.2
        g = g + np.exp(-((D - 1.25) / .25) ** 2) * 1.1
    g = g - creux
    G = lerp(G, G * col(.46, .44, .50), np.clip(creux / 3.2, 0, 1))
    # Mousse et herbe rase dans les creux humides
    mo = sstep(.17, .30, noise(6, 5, 66) + n3 * .25 - mz * .10) * (1 - fente)
    G = lerp(G, lerp(col(.024, .044, .016), col(.085, .115, .036), sstep(-.35, .45, n4 + n3)), mo * .85)
    g = g + mo * (1.0 + n4 * 1.6)
    sel = A * sstep(-.9, .5, Z - g * .55 + .9)
    H = np.maximum(g * .55, np.where(A > .5, Z, -99))
    finish("Terre", G * (1 - sel[..., None]) + C * sel[..., None], H, size, 1.05, .70, .55, .50, 8.0, .75, np.clip(fente * .95, 0, 1) * (1 - sel), None)


def paves():
    """Vieille voie pavee, dalles irregulieres prises dans la terre."""
    size = 600
    reset()
    m = attr_mat("dalle")
    r = np.random.default_rng(9)
    tint = [(.215, .205, .215), (.265, .245, .235), (.175, .172, .200), (.240, .215, .190)]
    N, protos, pl = 8, [], []
    cell = size / N
    for row in range(N):                      # rangees decalees, largeurs inegales
        w = r.uniform(.75, 1.35, 7)
        w = w / w.sum() * size
        x = r.uniform(0, size)
        for k in range(7):
            o = block(w[k] - r.uniform(5, 9), cell - r.uniform(5, 9), 26, row * 50 + k, m, 16, 1.5)
            P = getV(o)
            q = fbm(P / 34 + row * 3.7 + k, 4, k)
            P[:, 2] += np.where(P[:, 2] > 12, q * 2.6 - 2.2 * np.clip(fbm(P / 30 + 5 + k, 3, 77, ridged=True) - .55, 0, 1) * 3, 0)
            setV(o, P)
            c = np.array(tint[r.integers(4)], np.float32)[None] * (1 + .30 * q + .22 * fbm(P / 7, 3, 5))[:, None]
            set_col(o, "col", np.concatenate([np.clip(c, 0, 1), np.ones((len(c), 1), np.float32)], 1))
            protos.append(o)
            pl.append((len(protos) - 1, x + w[k] / 2 - size / 2, (row + .5) * cell - size / 2 + r.uniform(-2.5, 2.5), -21 + r.uniform(-5.5, 2.2), r.normal() * .022, r.normal() * .022, r.normal() * .035, 1.0))
            x += w[k]
    pl = [(i, (x + size / 2) % size - size / 2, *t) for i, x, *t in pl]
    scatter(protos, pl, size)
    C, Z, A = render(size)
    n1, n2, n3 = noise(4, 5, 11), noise(12, 5, 12), noise(40, 3, 13)
    g = -3.2 + n1 * 6.5 + n2 * 2.2 + n3 * .8
    G = lerp(col(.085, .062, .046), col(.190, .138, .096), sstep(-.4, .45, n1 + n2 * .6 + n3 * .3))
    mo = sstep(.10, .42, noise(6, 4, 21) + n3 * .25)
    G = lerp(G, lerp(col(.035, .055, .018), col(.105, .150, .040), sstep(-.3, .4, n3)), mo * .85)
    sel = A * sstep(-.6, .7, Z - g)
    C = C * (1 - .30 * sstep(.0, .5, -n2))[..., None]
    lich = sstep(.32, .55, noise(10, 4, 31) + n3 * .2) * .5
    C = lerp(C, col(.130, .165, .070), lich)
    finish("Paves", G * (1 - sel[..., None]) + C * sel[..., None], np.maximum(g, np.where(A > .5, Z, -99)), size, .9, .75)


def blade_tuft(seed, mat, n, h, spread, pal, w=1.5, bend=1.0):
    """Touffe d'herbe : brins effiles et courbes, plus clairs vers la pointe."""
    r = np.random.default_rng(seed)
    V, F, C = [], [], []
    for _ in range(n):
        a = r.uniform(0, 6.283)
        d = r.random() ** .6 * spread
        x, y = math.cos(a) * d, math.sin(a) * d
        q = a + r.normal() * .7
        L_, lean = h * r.uniform(.6, 1.15), (.35 + .8 * d / spread) * bend * r.uniform(.6, 1.3)
        dx, dy = math.cos(q), math.sin(q)
        c0, c1 = np.array(pal[r.integers(len(pal))]) * r.uniform(.75, 1.25), None
        b = len(V)
        for i in range(5):
            t = i / 4
            ang = lean * t * 1.25
            px, pz = L_ * t * math.sin(ang), L_ * t * math.cos(ang)
            ww = w * (1 - t ** 1.6) * r.uniform(.9, 1.1) + .05
            for s in (-1, 1):
                V.append((x + dx * px - dy * ww * s, y + dy * px + dx * ww * s, pz))
                C.append((*(c0 * (.30 + .95 * t)), 1))
            if i:
                F.append((b + 2 * i - 2, b + 2 * i - 1, b + 2 * i + 1, b + 2 * i))
    o = mesh("touffe", V, F, mat)
    set_col(o, "col", np.clip(np.array(C, np.float32), 0, 1))
    return o


def herbe():
    size = 600
    reset()
    m = attr_mat("brin")
    r = np.random.default_rng(6)
    pal = [(.085, .150, .030), (.115, .185, .035), (.060, .125, .034), (.150, .195, .045), (.070, .140, .050)]
    pr = [blade_tuft(i, m, 26, 17 + 2 * (i % 3), 11, pal, 1.35, 1.1) for i in range(8)]
    pr += [blade_tuft(20 + i, m, 14, 9, 7, [(.165, .185, .055), (.130, .165, .060)], 2.0, 1.4) for i in range(3)]
    dens = noise(4, 4, 41)
    pl = []
    for _ in range(9500):
        x, y = r.uniform(-size / 2, size / 2, 2)
        d = dens[int((y / size + .5) * RES) % RES, int((x / size + .5) * RES) % RES]
        if r.random() < .55 + d * 1.1:
            i = int(r.integers(8)) if r.random() < .85 else 8 + int(r.integers(3))
            pl.append((i, x, y, -2 + d * 5, r.normal() * .1, r.normal() * .1, r.uniform(0, 6.28), r.uniform(.65, 1.15) * (1 + d * .5)))
    scatter(pr, pl, size)
    C, Z, A = render(size)
    n1, n2, n3 = noise(5, 5, 51), noise(14, 4, 52), noise(36, 3, 53)
    G = lerp(col(.030, .034, .014), col(.075, .070, .032), sstep(-.4, .5, n2 + n3 * .4))
    v = noise(3, 4, 55)
    C = C * (1 + .28 * v + .18 * n1)[..., None]
    C = lerp(C, C * col(1.35, 1.12, .75), sstep(.05, .55, noise(4, 3, 57)) * .55)
    H = np.where(A > .5, np.maximum(Z, 0), n2 * 2)
    H = blur(H, 1.2)
    finish("Herbe", G * (1 - A[..., None]) + C * A[..., None], H, size, .35, .85, .25, .30)


def leaf(seed, mat, L_=9, W=4.2, pal=((.20, .10, .035),)):
    r = np.random.default_rng(seed)
    V, F, C, n = [], [], [], 7
    c = np.array(pal[seed % len(pal)])
    curl = r.uniform(-.5, .9)
    for i in range(n + 1):
        t = i / n
        w = W * math.sin(math.pi * t ** .8) ** .8 * (1 + .12 * math.sin(i * 2.5))
        for j, s in enumerate((-1, 0, 1)):
            V.append((L_ * (t - .5), w * s, abs(s) * 1.1 + curl * 3.2 * (t - .5) ** 2 * 4 + .3))
            C.append((*(c * (.75 if s == 0 else 1.1) * r.uniform(.9, 1.1)), 1))
    for i in range(n):
        for j in range(2):
            a = i * 3 + j
            F.append((a, a + 1, a + 4, a + 3))
    o = mesh("feuille", V, F, mat)
    set_col(o, "col", np.clip(np.array(C, np.float32), 0, 1))
    return o


def sousbois():
    """Sol sombre de foret : feuilles mortes, brindilles, mousse."""
    size = 600
    reset()
    m = attr_mat("litiere")
    r = np.random.default_rng(12)
    pal = [(.150, .072, .028), (.105, .055, .030), (.180, .100, .038), (.080, .062, .036), (.120, .045, .030)]
    pr = [leaf(i, m, 10 + i % 4 * 2, 3.6 + i % 3, pal) for i in range(10)]
    tw = []
    for i in range(4):
        p = np.array([(0, 0, 0), (14, 2, 1), (27, -2, 1), (40, 3, .5)]) + r.normal(size=(4, 3)) * (0, 1.6, .3)
        o = tube(spline(p, 12), np.linspace(1.5, .5, 12), 6, m, "brindille")
        set_col(o, "col", np.tile(np.array([.090, .062, .044, 1], np.float32), (len(o.data.vertices), 1)))
        tw.append(o)
    pr += tw + [blade_tuft(70 + i, m, 16, 12, 8, [(.040, .085, .030), (.055, .100, .028)], 1.4, 1.3) for i in range(4)]
    pl = []
    for _ in range(3300):
        pl.append((int(r.integers(10)), *r.uniform(-300, 300, 2), r.uniform(-1, 3), r.normal() * .3, r.normal() * .3, r.uniform(0, 6.28), r.uniform(.6, 1.15)))
    for _ in range(90):
        pl.append((10 + int(r.integers(4)), *r.uniform(-300, 300, 2), 1.5, 0, 0, r.uniform(0, 6.28), r.uniform(.6, 1.3)))
    for _ in range(700):
        pl.append((14 + int(r.integers(4)), *r.uniform(-300, 300, 2), -1, 0, 0, r.uniform(0, 6.28), r.uniform(.6, 1.2)))
    scatter(pr, pl, size)
    C, Z, A = render(size)
    n1, n2, n3 = noise(4, 5, 61), noise(12, 5, 62), noise(44, 3, 63)
    g = n1 * 5 + n2 * 3 + n3 * .8
    G = lerp(col(.040, .032, .028), col(.095, .072, .050), sstep(-.4, .5, n2 + n3 * .4))
    mo = sstep(.0, .35, noise(5, 5, 66) + n3 * .2)
    G = lerp(G, lerp(col(.022, .045, .014), col(.075, .115, .030), sstep(-.35, .4, n3)), mo)
    sel = A * sstep(-1.5, .5, Z - g * .6 + 1.5 - mo * 3.5)
    finish("Sousbois", G * (1 - sel[..., None]) + C * sel[..., None], g * .6 + np.where(A > .5, np.clip(Z, 0, 9), 0) * sel, size, .7, .7)


def roche():
    """Paroi : grands plans tailles, fissures, strates."""
    size = 500
    U = UVW.copy()
    r = np.random.default_rng(3)
    # Plans inclines par cellule (Worley periodique) : donne des cassures nettes
    H = np.zeros((RES, RES), np.float32)
    E = np.ones((RES, RES), np.float32) * 9
    T = np.zeros((RES, RES), np.float32)
    P2 = U[:, :2].reshape(RES, RES, 2)
    warp = np.stack([noise(4, 3, 81), noise(4, 3, 82)], 2) * .035
    for n, amp, sy in ((5, 26, 1.0), (13, 9, 1.0), (34, 2.6, 1.0)):
        pts = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + r.uniform(.1, .9, (n * n, 2))) / n
        tilt, off = r.normal(size=(n * n, 2)) * 1.1, r.uniform(-1, 1, n * n)
        Q = np.mod(P2 + warp / math.sqrt(n / 5), 1)
        ci = np.floor(Q * n).astype(int)
        b1, b2 = np.full((RES, RES), 9., np.float32), np.full((RES, RES), 9., np.float32)
        h = np.zeros((RES, RES), np.float32)
        t = np.zeros((RES, RES), np.float32)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                cx, cy = ci[..., 0] + dx, ci[..., 1] + dy
                k = np.mod(cy, n) * n + np.mod(cx, n)
                p = pts[k] + np.stack([np.floor(cx / n), np.floor(cy / n)], 2)
                d = (Q - p) * n
                q = np.sqrt(d[..., 0] ** 2 + (d[..., 1] * 1.25) ** 2)
                m1 = q < b1
                b2 = np.where(m1, b1, np.minimum(b2, q))
                h = np.where(m1, (d * tilt[k]).sum(2) + off[k], h)
                t = np.where(m1, off[k], t)
                b1 = np.where(m1, q, b1)
        H += h * amp * .5
        cr = np.clip(1 - (b2 - b1) / .13, 0, 1)
        H -= cr ** 1.5 * amp * .28
        E = np.minimum(E, b2 - b1)
        T += t * (.6 if n == 5 else .3)
    n2, n3 = noise(16, 5, 91), noise(60, 3, 92)
    H = blur(H, 1.6) + n2 * 3 + n3 * .9
    v = sstep(-.9, .9, T + n2 * .8 + n3 * .3)
    C = lerp(col(.085, .082, .105), col(.205, .195, .205), v)
    C = lerp(C, col(.270, .245, .225), sstep(.15, .6, n2 + T * .4) * .5)
    C = lerp(C, col(.090, .115, .045), sstep(.30, .60, noise(7, 5, 95) + n3 * .25) * .55)
    finish("Roche", C, H, size, .75, .85, .55, .45)


def pave(size, seed, casse, manque):
    """Decoupe la tuile en dalles taillees (rangees, colonnes, coupes de biais) puis en eclats. Polygones convexes periodiques :
    liste de (demi-plans n.p <= c, centre, demi-taille, infos)."""
    q = np.random.default_rng(seed)
    hs = q.uniform(.7, 1.5, int(round(size / 128)))
    hs = hs / hs.sum() * size
    out, y = [], 0.0

    def rect(x0, x1, y0, y1):
        return [(np.array(n, float), c) for n, c in (((-1, 0), -x0), ((1, 0), x1), ((0, -1), -y0), ((0, 1), y1))]

    def sommets(pl):
        V = []
        for i in range(len(pl)):
            for j in range(i):
                A = np.stack([pl[i][0], pl[j][0]])
                if abs(np.linalg.det(A)) > .02:
                    p = np.linalg.solve(A, [pl[i][1], pl[j][1]])
                    if all(n @ p <= c + 1e-3 for n, c in pl):
                        V.append(p)
        return np.array(V) if len(V) > 2 else None

    def coupe(pl, a, dec=0.0):
        V = sommets(pl)
        c = V.mean(0) + q.uniform(-.5, .5, 2) * (V.max(0) - V.min(0)) * dec
        n = np.array([math.cos(a), math.sin(a)])
        return pl + [(n, float(n @ c))], pl + [(-n, float(-n @ c))]
    for h in hs:
        w = q.uniform(.55, 1.6, max(3, int(round(size / 135))))
        w = w / w.sum() * size
        x = q.uniform(0, size)
        for ww in w:
            todo = [rect(x, x + ww, y, y + h)]
            if ww > 1.45 * h or (ww > 90 and q.random() < .30):
                todo = list(coupe(todo[0], q.normal(0, .16), .35))
            elif h > 1.2 * ww or q.random() < .30:
                todo = list(coupe(todo[0], math.pi / 2 + q.normal(0, .16), .35))
            for pl in todo:
                V = sommets(pl)
                if V is None:
                    continue
                g = dict(o=q.normal(0, 1.5) - (q.uniform(3, 6.5) if q.random() < .15 else 0), t=q.normal(0, .020, 2), v=q.random(), k=int(q.integers(6)), m=q.random() < manque, c=V.mean(0), r=float((V.max(0) - V.min(0)).min() / 2), g=0, n=len(out))
                D = V.max(0) - V.min(0)
                if not g["m"] and D.min() > 62 and q.random() < .24:
                    g["g"] = int(q.integers(1, 5))                   # gravure
                sh = [pl]
                if g["m"]:                                              # il en reste parfois un coin
                    if q.random() < .6:
                        a = q.uniform(0, 6.28)
                        n = np.array([math.cos(a), math.sin(a)])
                        sh = [pl + [(n, float(n @ g["c"] - g["r"] * q.uniform(.15, .6)))]]
                        g["m"] = False
                        g["g"] = 0
                        g["reste"] = True
                    else:
                        sh = []
                elif q.random() < casse:
                    a = q.uniform(0, 3.14)
                    for z in range(int(q.integers(1, 4))):
                        a += q.uniform(.7, 1.5)
                        nv = []
                        for p in sh:
                            VV = sommets(p)
                            if VV is None or (VV.max(0) - VV.min(0)).min() < 26 or q.random() < .18 * z:
                                nv.append(p)
                            else:
                                nv += list(coupe(p, a + q.normal(0, .25), .5))
                        sh = nv
                for p in sh:
                    VV = sommets(p)
                    if VV is None or (VV.max(0) - VV.min(0)).min() < 6:
                        continue
                    for z in range(q.poisson(.55)):                      # coins sautes
                        s = VV[q.integers(len(VV))]
                        d = s - VV.mean(0)
                        L = np.linalg.norm(d)
                        if L > 18:
                            a = math.atan2(d[1], d[0]) + q.normal(0, .35)
                            n = np.array([math.cos(a), math.sin(a)])
                            p = p + [(n, float(n @ s - q.uniform(6, min(26, L * .5))))]
                    out.append((p, VV.min(0), VV.max(0), g, dict(o=q.normal(0, .9) if len(sh) > 1 else 0, t=q.normal(0, .022, 2) if len(sh) > 1 else np.zeros(2), v=q.normal(0, .14), n=len(sh), id=len(out), b=pl)))
            x += ww
        y += h
    return out, q


def motif(X, Y, r, k, q):
    """Gravures usees : profondeur 0-1 selon le trait. 1 soleil, 2 spirale triple, 3 noeud, 4 rune dans un cadre."""
    d = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    tr = lambda u, w: np.clip(1 - np.abs(u) / w, 0, 1)
    if k == 1:
        M = np.maximum(tr(d - r * .74, 2.6), tr(d - r * .30, 2.4))
        n = 12
        an = (a / (2 * math.pi) * n + 100) % 1 - .5
        ray = tr(an * 2 * math.pi / n * d, 2.6 - 1.2 * d / r) * ((d > r * .36) & (d < r * .68))
        return np.maximum(M, ray)
    if k == 2:
        M = tr(d - r * .80, 2.6)
        for i in range(3):
            c = i * 2.094 + .5
            x, y = X - math.cos(c) * r * .36, Y - math.sin(c) * r * .36
            dd, aa = np.hypot(x, y), np.arctan2(y, x)
            s = dd / (r * .33) * 2.2 - (aa + c * 2) / (2 * math.pi)
            M = np.maximum(M, tr(((s + .5) % 1 - .5) * r * .15, 2.0) * (dd < r * .33))
        return M
    if k == 3:
        M = np.zeros_like(X)
        for c in (.785, 2.356):
            x, y = X * math.cos(c) + Y * math.sin(c), -X * math.sin(c) + Y * math.cos(c)
            e = np.hypot(np.maximum(np.abs(x) - r * .42, 0), y)
            M = np.maximum(M, np.maximum(tr(e - r * .26, 2.4), tr(e - r * .13, 2.0)))
        return np.maximum(M, tr(d - r * .82, 2.4))
    M = tr(np.maximum(np.abs(X), np.abs(Y)) - r * .74, 2.8)
    P = q.uniform(-.5, .5, (5, 2)) * r
    P[:, 1] = np.linspace(-.55, .55, 5) * r
    for A, B in zip(P[:-1], P[1:]):
        u = np.clip(((X - A[0]) * (B - A)[0] + (Y - A[1]) * (B - A)[1]) / ((B - A) @ (B - A)), 0, 1)
        M = np.maximum(M, tr(np.hypot(X - A[0] - u * (B - A)[0], Y - A[1] - u * (B - A)[1]), 3.6))
    return M


def dalles(nom="Dalles", seed=23, casse=.42, manque=.09, mousse=0.0):
    """Dallage ancien taille a la main puis detruit : fentes, coins sautes, dalles enfoncees ou disparues, gravures usees,
    agrafes de fer, traces de griffes, gravats et herbes dans les joints."""
    size = 900
    px = size / RES
    reset()

    def noise(freq, octv=4, sd=0, ridged=False):              # demi-resolution puis agrandissement periodique
        A = fbm(UVW.reshape(RES, RES, 3)[::2, ::2].reshape(-1, 3) * freq, octv, sd + seed, freq, .5, ridged).reshape(RES // 2, RES // 2)
        B = np.repeat(np.repeat(A, 2, 0), 2, 1)
        B = (B + np.roll(B, 1, 0)) / 2
        return (B + np.roll(B, 1, 1)) / 2
    n1, n2, n3 = noise(6, 5, 191), noise(20, 5, 192), noise(70, 3, 193)
    wx = noise(4, 3, 181) * 26 + noise(17, 4, 183) * 7 + n3 * 1.6
    wy = noise(4, 3, 182) * 26 + noise(17, 4, 184) * 7 + n2 * 2.5
    pl, q = pave(size, seed, casse, manque)
    E, ED = np.full((RES, RES), -9., np.float32), np.full((RES, RES), -9., np.float32)
    HT, VA, KO = (np.zeros((RES, RES), np.float32) for _ in range(3))
    GR = np.zeros((RES, RES), np.float32)
    TI = np.zeros((RES, RES), int)
    cx = (np.arange(RES) + .5) * px
    mar = 34
    for p, lo, hi, g, s in pl:
        ix = np.arange(int((lo[0] - mar) / px), int((hi[0] + mar) / px) + 1)
        iy = np.arange(int((lo[1] - mar) / px), int((hi[1] + mar) / px) + 1)
        gx, gy = np.meshgrid(ix % RES, iy % RES)
        X = (ix + .5)[None, :] * px + wx[gy, gx]
        Y = (iy + .5)[:, None] * px + wy[gy, gx]
        nb = len(s["b"])
        eb = np.min([c - n[0] * X - n[1] * Y for n, c in s["b"]], 0)             # distance au joint d'origine
        ef = np.min([c - n[0] * X - n[1] * Y for n, c in p[nb:]], 0) if len(p) > nb else np.full_like(X, 99)      # distance a la cassure
        d = np.minimum(eb, ef)
        m = d > np.maximum(E[gy, gx], 0)
        if not m.any():
            continue
        yy, xx = gy[m], gx[m]
        E[yy, xx], ED[yy, xx] = d[m], ef[m]
        dx, dy = X[m] - g["c"][0], Y[m] - g["c"][1]
        ce = (lo + hi) / 2
        HT[yy, xx] = g["o"] + g["t"][0] * dx + g["t"][1] * dy + s["o"] + s["t"][0] * (X[m] - ce[0]) + s["t"][1] * (Y[m] - ce[1])
        VA[yy, xx], TI[yy, xx], KO[yy, xx] = g["v"] + s["v"], g["k"], s["id"] % 97
        if g["g"]:
            GR[yy, xx] = motif(dx, dy, g["r"], g["g"], np.random.default_rng(g["n"]))
    eb = np.where(ED < E + .01, 99, E)                                                   # joint maconne : large ; cassure : fine
    jo = np.clip(2.6 + 2.4 * n1 + 2.0 * n2, .8, 7)
    top = sstep(jo, jo + 4.5, eb) * sstep(.5 + .8 * np.clip(n2, 0, 1), 2.4 + 1.6 * np.clip(n2 + .3, 0, 1), np.where(ED < 90, ED, 99)) * (E > 0)
    chip = np.clip(noise(30, 4, 195, True) - .52, 0, 1) * np.clip(1 - np.minimum(E, 60) / 26, 0, 1)        # bords ebreches
    ecl = sstep(.05, .10, chip) * top
    fi = np.minimum(np.abs(noise(4, 5, 196)) / .010, np.abs(noise(9, 5, 206)) / .011)
    fis = np.clip(1.25 - fi, 0, 1) * sstep(-.05, .22, noise(5, 3, 197)) * top
    pl_ = sstep(.30, .33, noise(8, 5, 210) + n3 * .06) * top                              # surface delitee : une couche de pierre est partie
    pit = sstep(.60, .74, noise(60, 2, 211) * .5 + .5) * sstep(.0, .3, noise(7, 3, 212)) * top
    gra = GR * sstep(-.25, .12, noise(7, 4, 213) + n3 * .15) * (1 - pl_) * top              # gravure mangee par le temps
    # Griffes : quatre sillons paralleles, courbes, qui passent d'une dalle a l'autre
    gri = np.zeros((RES, RES), np.float32)
    P = UVW[:, :2].reshape(RES, RES, 2) * size
    for z in range(2 if casse < .6 else 3):
        c, a, L = q.uniform(0, size, 2), q.uniform(0, 6.28), q.uniform(95, 150)
        D = (P - c + size / 2) % size - size / 2
        u, v = D[..., 0] * math.cos(a) + D[..., 1] * math.sin(a), -D[..., 0] * math.sin(a) + D[..., 1] * math.cos(a)
        v = v + (u / L) ** 2 * 26 + wx * .12
        for j in range(4):
            w = 3.4 * np.clip(1 - ((u + (j - 1.5) ** 2 * 12) / L) ** 2, 0, 1) ** .6 + 1e-3
            gri = np.maximum(gri, np.clip(1 - np.abs(v - (j - 1.5) * 15) / w, 0, 1) * (w > .6))
    gri *= top * sstep(-.35, -.05, noise(24, 3, 215))
    H = top * (10 + HT + n2 * 1.3 + n3 * .55 - ecl * 3.2 - pl_ * 1.5 - pit * 1.3 - fis * 3.4 - gra * 2.2 - gri * 4.2) + (1 - top) * (n1 * 1.5 + n2 * 1.9 + n3 * 1.0)
    # Couleurs : chaque dalle vient d'une carriere differente
    pal = np.array([(.150, .165, .205), (.205, .205, .235), (.185, .170, .165), (.128, .150, .165), (.232, .218, .205), (.112, .116, .150)], np.float32)
    C = pal[TI] * (.62 + .76 * np.clip(VA, 0, 1))[..., None]
    C = C * (1 + .42 * n1 + .34 * n2 + .20 * n3)[..., None]
    C = lerp(C, C * col(.52, .54, .62), sstep(.10, .42, noise(5, 5, 220)) * .75)                    # grandes taches d'humidite
    C = lerp(C, col(.250, .185, .118) * (1 + .5 * n2)[..., None], sstep(.24, .50, noise(7, 5, 221) + n3 * .1) * .38)          # terre incrustee
    C = C * (1 - .30 * pl_)[..., None]
    C = C * (.72 + .28 * sstep(0, 26, E))[..., None]
    G = lerp(col(.060, .046, .040), col(.168, .124, .092), sstep(-.45, .5, n1 * .5 + n2 + n3 * .5))
    mo = sstep(.16 - mousse, .40 - mousse, noise(8, 5, 198) + n3 * .2)
    vert = lerp(col(.038, .062, .024), col(.120, .165, .052), sstep(-.35, .45, n3 + n2 * .5))
    G = lerp(G, vert, mo * .85)
    C = lerp(C, vert, mo * np.maximum(sstep(24, 3, E), sstep(.35, .55, noise(13, 4, 222)) * .8) * .85)
    li = sstep(.50, .56, noise(26, 3, 223) + n3 * .12) * sstep(.05, .30, noise(4, 3, 224)) * top       # lichens clairs
    C = lerp(C, col(.330, .335, .270), li * .7)
    C = lerp(G, C, top)
    # Agrafes de fer rouille : quelqu'un a essaye de reparer
    fr = np.zeros((RES, RES), np.float32)
    ys, xs = np.nonzero((ED < 1.2) & (E > 0) & (eb > 90))
    for z in q.permutation(len(ys))[:16 if casse < .6 else 9]:
        w = 30
        ii, jj = np.meshgrid(np.arange(-70, 71), np.arange(-70, 71))
        y_, x_ = (ys[z] + jj) % RES, (xs[z] + ii) % RES
        loc = (ED[y_, x_] < 1.4) & (E[y_, x_] > 0) & (np.hypot(ii, jj) < 40)
        if loc.sum() < 30:
            continue
        S = np.cov(np.stack([ii[loc], jj[loc]]).astype(float))
        n = np.linalg.eigh(S)[1][:, 0]
        u, v = (ii * n[0] + jj * n[1]) * px, (-ii * n[1] + jj * n[0]) * px
        b = np.maximum(np.maximum(np.abs(u) - 13, np.abs(v) - 2.6 - 2.8 * (np.abs(u) > 8.5)), -9)
        k = sstep(.6, -.6, b)
        fr[y_, x_] = np.maximum(fr[y_, x_], k)
        H[y_, x_] = np.where(k > .5, np.median(H[y_, x_]) + 3.6, H[y_, x_])
    # La rouille a coule autour des agrafes
    ha = np.clip(blur(fr, 9 / px) * 5, 0, 1) * (.4 + .6 * sstep(-.3, .3, n2))
    C = C * (1 - ha[..., None] * col(.12, .42, .62))
    C = lerp(C, lerp(col(.058, .030, .022), col(.215, .105, .052), sstep(-.3, .4, n3 + n2)), fr)
    # Gravats, eclats, brins d'herbe : de vrais objets, poses la ou la pierre manque
    m = attr_mat("gravat")
    pr = pebbles(m, range(20, 30), [(.120, .122, .145), (.092, .096, .120), (.140, .130, .118), (.078, .068, .064)])
    he = [blade_tuft(170 + i, m, 13, 9, 5, [(.060, .098, .036), (.100, .125, .045), (.045, .085, .045)], 1.3, 1.4) for i in range(4)]
    fe = [leaf(40 + i, m, 9 + i, 3.6, [(.165, .080, .032), (.110, .060, .034)]) for i in range(4)]
    pr, places = pr + he + fe, []
    vide_ = blur((top < .5).astype(np.float32), 5 / px)
    r = np.random.default_rng(seed + 2)
    for z in range(9000):
        x, y = r.uniform(0, size, 2)
        i, j = int(y / px) % RES, int(x / px) % RES
        f = vide_[i, j]
        k = r.random()
        at = (x - size / 2, y - size / 2)
        if k < .62 and r.random() < f ** 1.6 * .62 + .010:
            s = .03 + .11 * r.random() ** 3 + (.16 * r.random() ** 2 if f > .8 else 0)
            places.append((int(r.integers(10)), *at, H[i, j] + s * 14, *r.uniform(-.6, .6, 2), r.uniform(0, 6.28), s))
        elif .62 < k < .90 and r.random() < f * (.25 + 1.3 * mo[i, j]):
            places.append((10 + int(r.integers(4)), *at, H[i, j] - 1, 0, 0, r.uniform(0, 6.28), r.uniform(.6, 1.3)))
        elif k > .985:
            places.append((14 + int(r.integers(4)), *at, H[i, j] + 1.0, *r.uniform(-.3, .3, 2), r.uniform(0, 6.28), r.uniform(.7, 1.3)))
    log("dalles", nom, len(pl), "morceaux", len(places), "objets")
    scatter(pr, places, size)
    C2, Z, A = render(size, 4)
    C2, Z, A = (np.flipud(a) if False else a for a in (C2, Z, A))
    omb = np.clip(blur(A, 3.5 / px) * 1.3, 0, 1) * (1 - A)                                          # ombre de contact
    C = C * (1 - .55 * omb)[..., None]
    sel = A * sstep(-1.0, .6, Z - H)
    C = C * (1 - sel[..., None]) + C2 * sel[..., None]
    H = np.where(A > .5, np.maximum(H, Z), H)
    li = 1 - sel
    net = np.clip(fis * .95 + gra * .62 + gri * .70 + pit * .35 + (1 - sstep(.3, 1.8, np.where(ED < 90, ED, 99))) * (E > 0) * .55, 0, 1) * li * (1 - fr)
    vif = np.clip((ecl * .55 + np.clip(np.roll(gri + fis * .7, (3, 3), (0, 1)) - gri - fis, 0, 1) * .8) * li, 0, 1)
    finish(nom, C, H, size, .95, .62, .50, .55, 9.0, .85, net, vif)


def dallesb():
    dalles("DallesB", 57, .72, .30, .16)

for NAME in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["herbe", "terre", "paves", "sousbois", "roche"]):
    globals()[NAME]()
log("FINI")
