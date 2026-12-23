"""Icones peintes : 24 competences, 15 objets, 2 sorts, 3 emblemes (256 x 256, pleines, sans bord).

Le sujet est sculpte et rendu en 3D (Cycles, fond transparent), puis peint par-dessus en 2D :
fond brosse, contre-jour, flammes, arcs, foudre, fumee, etincelles, lueur, touches de pinceau.

Lancer : pool.ps1 'icones:kaldor' ... ou blender -b --factory-startup -P Art/icones.py -- kaldor | A03 | planche
Reperes : camera en -Y, X vers la droite, Z vers le haut ; a la distance de l'origine, le cadre va de -L a +L.
"""
import math
import os
import sys
import tempfile

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import bpy
import numpy as np
import champion as K
import champions as C5
import heroes as H
import vecu
from champion import *
from champions import B, cristal, croissant, filet, plaque
from heroes import cloth

PI = math.pi
S = 512                                      # toile de travail, reduite de moitie a la fin
_a = (np.arange(S, dtype=np.float32) + .5) / S * 2 - 1
X, Y = np.meshgrid(_a, _a)                   # ligne 0 = bas de l'image
FAITES = []
CLE, JOUR, PT, LIS = .62, .20, .075, .62     # reglages generaux : cle, contre-jours, lampes, lisere peint


# ================================================================== Outils d'image
def _boite(A, r, ax):
    A = np.moveaxis(A, ax, 0)
    P = np.concatenate([np.repeat(A[:1], r + 1, 0), A, np.repeat(A[-1:], r, 0)])
    c = np.cumsum(P, 0, dtype=np.float64)
    return np.moveaxis(((c[2 * r + 1:] - c[:-(2 * r + 1)]) / (2 * r + 1)).astype(np.float32), 0, ax)


def flou(A, s):
    r = max(1, int(round(s)))
    for _ in range(3):
        A = _boite(_boite(A, r, 0), r, 1)
    return A


def decale(A, dy, dx):
    n, m = A.shape[:2]
    return A[np.clip(np.arange(n) + dy, 0, n - 1)][:, np.clip(np.arange(m) + dx, 0, m - 1)]


def pinceau(A, r=3, q=7.0, fmt=1.0):
    """Kuwahara doux a 8 secteurs : aplats de peinture, contours nets."""
    r2 = max(1, r // 2 + 1)
    m = _boite(_boite(A, r2, 0), r2, 1)
    v = np.maximum(_boite(_boite(A * A, r2, 0), r2, 1) - m * m, 0).sum(2)
    N = W = 0
    for i in range(8):
        a = i * PI / 4 + .2
        dy, dx = int(round(math.sin(a) * r)), int(round(math.cos(a) * r))
        w = 1 / (1e-4 + np.sqrt(decale(v, dy, dx))) ** q
        w = np.minimum(w, 1e24)
        N, W = N + decale(m, dy, dx) * w[..., None], W + w
    return A + (N / W[..., None] - A) * fmt


def bruit(x, y, oct_=4, seed=0, ridged=False, z=0.0):
    x, y = np.broadcast_arrays(x, y)
    P = np.stack([x.ravel(), y.ravel(), np.broadcast_to(z, x.shape).ravel()], 1)
    return fbm(P + seed * 3.17, oct_, seed, ridged=ridged).reshape(x.shape)


def srgb(c):
    return np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055)


def rampe(i, L):
    t = [q[0] for q in L]
    return np.stack([np.interp(i, t, [q[1][k] for q in L]) for k in range(3)], -1).astype(np.float32)


FEU = [(0, (.04, .002, .002)), (.20, (.30, .012, .003)), (.45, (.95, .085, .006)), (.70, (1.7, .36, .022)), (.90, (2.4, .95, .10)), (1, (3.0, 1.75, .42))]


def teinte(c):
    """Rampe d'energie autour d'une couleur : bords profonds et satures, coeur clair."""
    c = np.asarray(c, float)
    c = c / c.max()
    return [(0, tuple(c ** 1.8 * .03)), (.25, tuple(c ** 1.7 * .30)), (.55, tuple(c ** 1.3 * .90)), (.82, tuple(c * 1.7 + .06)), (1, tuple(c * 2.2 + .50))]


# ================================================================== Prise de vue
CAM = {}


def base(**extra):
    reset()
    mats(**extra)
    vecu.matieres()


def vue(L=60, fov=32, el=0, az=0, vise=(0, 0, 0), roulis=0):
    s = bpy.context.scene
    for o in [o for o in s.objects if o.type in ("CAMERA", "LIGHT")]:
        bpy.data.objects.remove(o)
    from mathutils import Matrix
    e, a = math.radians(el), math.radians(az)
    d = np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    f = -d
    r = np.cross(f, (0, 0, 1))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    q = math.radians(roulis)
    r, u = r * math.cos(q) + u * math.sin(q), u * math.cos(q) - r * math.sin(q)
    p = np.asarray(vise, float) + d * L / math.tan(math.radians(fov) / 2)
    c = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
    s.collection.objects.link(c)
    c.matrix_world = Matrix([(*np.array((r[i], u[i], d[i])), p[i]) for i in range(3)] + [(0, 0, 0, 1)])
    c.data.angle, c.data.clip_start, c.data.clip_end = math.radians(fov), .5, 1e5
    s.camera = c
    CAM.update(p=p, r=r, u=u, d=d, t=math.tan(math.radians(fov) / 2), dist=L / math.tan(math.radians(fov) / 2), L=L)


def proj(P):
    """Points du monde -> toile (-1..1)."""
    P = np.atleast_2d(np.asarray(P, float)) - CAM["p"]
    z = -(P @ CAM["d"]) * CAM["t"]
    return np.stack([P @ CAM["r"] / z, P @ CAM["u"] / z], 1)


def lumiere(cle=(1, .90, .76), kc=2.6, g=(1, .4, .1), kg=5.0, d=(.3, .5, 1), kd=4.0, amb=(.10, .115, .17), ka=1.0, bas=None, dc=(-.45, -.62, .70)):
    """Boites a lumiere dans le decor (elles se refletent) et soleils francs. g / d : contre-jours gauche et droit."""
    s = bpy.context.scene
    kc, kg, kd = kc * CLE, kg * JOUR, kd * JOUR
    w = s.world
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    n = lambda k, **kw: _regle(t.nodes.new("ShaderNode" + k), kw)
    co = n("TexCoord").outputs["Generated"]
    out, tot = n("OutputWorld"), None
    B_ = [(dc, cle, kc * 1.5, .74, .94), ((-.85, .42, .25), g, kg * .8, .74, .95), ((.85, .42, .32), d, kd * .8, .74, .95), ((0, .15, 1), (.75, .85, 1), .35, .6, .95)]
    if bas:
        B_.append(((0, -.25, -1), bas[0], bas[1], .35, .95))
    for v, c, k, lo, hi in B_:
        v = np.asarray(v, float) / np.linalg.norm(v)
        x = n("VectorMath", operation="DOT_PRODUCT")
        t.links.new(co, x.inputs[0])
        x.inputs[1].default_value = tuple(v)
        m = n("MapRange", interpolation_type="SMOOTHSTEP")
        t.links.new(x.outputs["Value"], m.inputs[0])
        m.inputs[1].default_value, m.inputs[2].default_value = lo, hi
        e = n("Emission")
        e.inputs[0].default_value = (*c, 1)
        mu = n("Math", operation="MULTIPLY")
        t.links.new(m.outputs[0], mu.inputs[0])
        mu.inputs[1].default_value = k
        bg = n("Background")
        bg.inputs[0].default_value = (*c, 1)
        t.links.new(mu.outputs[0], bg.inputs[1])
        if tot is None:
            tot = bg.outputs[0]
        else:
            ad = n("AddShader")
            t.links.new(tot, ad.inputs[0])
            t.links.new(bg.outputs[0], ad.inputs[1])
            tot = ad.outputs[0]
    a = n("Background")
    a.inputs[0].default_value, a.inputs[1].default_value = (*amb, 1), ka
    ad = n("AddShader")
    t.links.new(tot, ad.inputs[0])
    t.links.new(a.outputs[0], ad.inputs[1])
    t.links.new(ad.outputs[0], out.inputs[0])
    from mathutils import Vector
    for v, c, k, an in ((dc, cle, kc, .12), ((-.9, .55, .30), g, kg, .3), ((.9, .55, .42), d, kd, .3)):
        li = bpy.data.lights.new("L", "SUN")
        li.energy, li.color, li.angle = k, c, an
        o = bpy.data.objects.new("L", li)
        o.rotation_euler = Vector(v).to_track_quat("Z", "Y").to_euler()
        s.collection.objects.link(o)


def _regle(x, kw):
    for k, v in kw.items():
        setattr(x, k, v)
    return x


def point(p, c, k, r=4.0):
    """Lampe ponctuelle : feu, rune, cristal qui eclaire ses voisins."""
    li = bpy.data.lights.new("P", "POINT")
    li.energy, li.color, li.shadow_soft_size = k * 1000 * PT, c, r
    o = bpy.data.objects.new("P", li)
    o.location = p
    bpy.context.scene.collection.objects.link(o)
    return o


class Img:
    pass


def _rendu(spp, bruite):
    s = bpy.context.scene
    s.render.film_transparent = True
    s.render.resolution_x = s.render.resolution_y = S
    s.cycles.samples, s.cycles.use_denoising = spp, bruite
    s.render.image_settings.file_format = "OPEN_EXR"
    s.render.image_settings.color_mode = "RGBA"
    s.render.image_settings.color_depth = "32"
    f = os.path.join(tempfile.gettempdir(), "icone_%d.exr" % os.getpid())
    s.render.filepath = f
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f, check_existing=False)
    A = pixels(im).copy()
    bpy.data.images.remove(im)
    os.remove(f)
    return A


def photo(obs=None, spp=56):
    """Rendu des objets (tous par defaut) : couleur, couverture, normales vues de la camera."""
    s = bpy.context.scene
    tous = [o for o in s.objects if o.type == "MESH"]
    cache = [o for o in tous if obs is not None and o not in obs and not o.hide_render]
    for o in cache:
        o.hide_render = True
    A = _rendu(spp, True)
    k = Nodes("normales")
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
    N = _rendu(8, False)
    vl.material_override = None
    for q in cache:
        q.hide_render = False
    im = Img()
    im.a = np.clip(N[..., 3], 0, 1)
    im.C = np.clip(A[..., :3] / np.maximum(A[..., 3:4], 1e-3), 0, 30)
    n = N[..., :3] / np.maximum(N[..., 3:4], 1e-3) * 2 - 1
    im.N = n / (np.linalg.norm(n, axis=2)[..., None] + 1e-5)
    log("photo", int((im.a > .5).mean() * 100), "% du cadre")
    return im


def cliche(nom, cx=.5, cy=.5, z=1.0, gain=1.0):
    """Une photo du studio (le champion tel qu'on le voit en jeu) prete a etre peinte. cx, cy : centre du cadre depuis le coin haut gauche, z : agrandissement."""
    I = bpy.data.images.load(os.path.join(OUT, "studio", nom + ".png"))
    w, h = I.size
    P = np.empty(w * h * 4, np.float32)
    I.pixels.foreach_get(P)
    P = P.reshape(h, w, 4)
    u, v = (cx + X / (2 * z)) * w, (1 - cy + Y / (2 * z)) * h
    dedans = (u >= 0) & (u < w) & (v >= 0) & (v < h)
    A = P[np.clip(v.astype(int), 0, h - 1), np.clip(u.astype(int), 0, w - 1)]
    im = Img()
    im.a = np.clip((flou(A[..., 3] * dedans, .8) - .25) / .6, 0, 1)
    im.C = np.power(np.clip(A[..., :3], 0, 1), 2.2) * gain
    b = flou(im.a, 15)
    n = np.stack([-np.gradient(b, axis=1) * 34, -np.gradient(b, axis=0) * 34, np.ones_like(b)], 2)
    im.N = n / np.linalg.norm(n, axis=2)[..., None]
    log("cliche", nom, int((im.a > .5).mean() * 100), "% du cadre")
    return im


# ================================================================== Toile et effets
class Toile:
    def __init__(s):
        s.C = np.zeros((S, S, 3), np.float32)

    def ajoute(s, I, c=None):
        s.C = s.C + (I if c is None else np.asarray(I)[..., None] * np.asarray(c, np.float32))

    def couvre(s, C, a):
        a = np.clip(np.asarray(a), 0, 1)[..., None]
        s.C = s.C * (1 - a) + np.asarray(C, np.float32) * a

    def assombrit(s, m):
        s.C = s.C * (1 - np.clip(m, 0, 1))[..., None]


def fond(T, bas, haut, accent, c=(0, 0), k=1.0, r=.85, seed=0, genre="spirale", tour=1.1, brosse=6):
    """Fond peint : grandes touches qui tournent autour du foyer, ou filent."""
    dx, dy = X - c[0], Y - c[1]
    q = np.hypot(dx, dy) + .02
    if genre == "spirale":
        a = np.arctan2(dy, dx) + np.log(q) * tour + .5 * bruit(X * 1.6, Y * 1.6, 2, seed + 4)
        v = bruit(np.cos(a) * 2.1, np.sin(a) * 2.1, 4, seed, z=np.log(q) * .9)
    elif genre == "rayons":
        a = np.arctan2(dy, dx) + .10 * bruit(X * 3, Y * 3, 2, seed + 4)
        v = bruit(np.cos(a) * 5, np.sin(a) * 5, 3, seed, z=q * .6)
    elif isinstance(genre, tuple):                          # touches filant dans une direction (degres)
        a = math.radians(genre[0])
        u, w = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
        v = bruit(u * .7, w * 3.6 + .5 * bruit(X * 1.5, Y * 1.5, 2, seed + 3), 4, seed)
    else:
        v = bruit(X * 1.5 + .7 * bruit(X, Y, 3, seed + 7), Y * 1.5 + .7 * bruit(X, Y, 3, seed + 8), 5, seed)
    v = np.clip(.5 + v * 1.35, 0, 1)
    C = np.asarray(bas) + (np.asarray(haut) - np.asarray(bas)) * sstep(.25, .85, v)[..., None]
    C = C * .62 + np.asarray(accent) * (k * .62 * np.exp(-(q / r) ** 1.7) * (.18 + 1.2 * v ** 1.5))[..., None]
    T.C = pinceau(C.astype(np.float32), brosse, 6) if brosse else C.astype(np.float32)


def _segments(pts, w, n):
    P = np.asarray(pts, float)
    if len(P) > 2:
        P = spline(np.c_[P, np.zeros(len(P))], n)[:, :2]
    else:
        P = P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    return P, np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)


def trait(pts, w, n=22, dx=0.0, dy=0.0):
    """Champ d'un trait effile : 1 sur l'axe, 0 au bord, < 0 dehors ; et position le long (0..1), et cote (-1..1)."""
    P, W = _segments(pts, w, n)
    m = max(np.max(np.abs(dx)), np.max(np.abs(dy))) + W.max() + .04
    lo, hi = P.min(0) - m, P.max(0) + m
    i = np.clip(((np.r_[lo[1], hi[1]] + 1) / 2 * S).astype(int), 0, S)
    j = np.clip(((np.r_[lo[0], hi[0]] + 1) / 2 * S).astype(int), 0, S)
    I, t_, c_ = np.full((S, S), -9., np.float32), np.zeros((S, S), np.float32), np.zeros((S, S), np.float32)
    if i[1] <= i[0] or j[1] <= j[0]:
        return I, t_, c_
    f = np.s_[i[0]:i[1], j[0]:j[1]]
    x, y = (X + dx)[f], (Y + dy)[f]
    best, tt, cc = I[f], t_[f], c_[f]
    for k in range(n - 1):
        v = P[k + 1] - P[k]
        L = float(v @ v) + 1e-9
        px, py = x - P[k][0], y - P[k][1]
        t = np.clip((px * v[0] + py * v[1]) / L, 0, 1)
        qx, qy = px - t * v[0], py - t * v[1]
        r = np.maximum(W[k] + (W[k + 1] - W[k]) * t, 1e-3)
        d = np.hypot(qx, qy)
        q = 1 - d / r
        g = q > best
        best[g], tt[g] = q[g], ((k + t) / (n - 1))[g]
        cc[g] = (np.sign(qy * v[0] - qx * v[1]) * d / r)[g]
    return I, t_, c_


def feu(T, langues, pal=FEU, seed=0, ond=.10, k=1.0, ech=2.4, queue=.62, halo_=.5, op=1.0):
    """Flammes peintes : langues effilees deformees par la turbulence, bords francs, coeur chaud."""
    wx, wy = bruit(X * ech, Y * ech, 3, seed + 1) * ond, bruit(X * ech, Y * ech, 3, seed + 2) * ond
    I = np.zeros((S, S), np.float32)
    A = np.zeros((S, S), np.float32)
    for pts, w in langues:
        q, t, _ = trait(pts, w, 18, wx, wy)
        h = np.clip(q, 0, 1) ** .75 * (1 - queue * t)
        I = np.maximum(I, h)
        A = np.maximum(A, sstep(0, .10, q) * (1 - .55 * sstep(.6, 1, t)))
    g = bruit(X * 5 + wx * 8, Y * 5 + wy * 8, 3, seed + 5)
    I = np.clip(I * (1 + .55 * g), 0, 1)
    if halo_:
        T.ajoute(flou(I, 26) * halo_, pal[2][1])
    T.couvre(rampe(I, pal) * k, A * op)
    return I


def langues(p, d, n, L, w, ouv=.35, seed=0, courbe=.25, etale=.0):
    """n langues parties de p dans la direction d (degres)."""
    r = np.random.default_rng(seed)
    out = []
    for i in range(n):
        a = math.radians(d + r.normal() * ouv * 57)
        l, s = L * r.uniform(.45, 1.1), r.choice((-1, 1)) * courbe * r.uniform(.4, 1.2)
        o = np.asarray(p) + r.normal(size=2) * etale
        u, v = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        q = w * r.uniform(.55, 1.15)
        out.append(([o, o + u * l * .35 + v * l * s * .35, o + u * l * .70 - v * l * s * .25, o + u * l + v * l * s * .45], [q * .7, q, q * .5, .004]))
    return out


def arc(T, c, R, a0, a1, w, coul, ecr=1.0, inc=0.0, seed=0, k=1.0, fil=1.0, op=.75, stries=1.0):
    """Taillade : croissant d'energie de a0 (queue) a a1 (tete), en degres, sur une ellipse inclinee."""
    q = math.radians(inc)
    x, y = X - c[0], Y - c[1]
    x, y = x * math.cos(q) + y * math.sin(q), (-x * math.sin(q) + y * math.cos(q)) / ecr
    r = np.hypot(x, y)
    s = 1 if a1 > a0 else -1
    t = ((np.degrees(np.arctan2(y, x)) - a0) * s % 360) / abs(a1 - a0)
    e = np.where(t <= 1, np.clip(t, 0, 1) ** .75 * sstep(1.0, .90, t), 0)
    W = np.maximum(w * e, 1e-4)
    u = (R - r) / W
    st = .5 + 1.0 * np.clip(.5 + bruit(r * 22, t * 1.6, 3, seed) * 1.3, 0, 1) * stries + .5 * (1 - stries)
    I = np.where((u >= 0) & (u < 1), np.clip(1 - u, 0, 1) ** 1.35, 0) * st * (.30 + .70 * np.clip(t, 0, 1)) * (t <= 1)
    F = np.exp(-(np.abs(R - r) / (.014 * fil)) ** 1.5) * e ** .5 * (t <= 1)
    H_ = np.clip(I + F * .9, 0, 1)
    P = teinte(coul) if not isinstance(coul, list) else coul
    T.ajoute(flou(H_, 14) * .45 * k, P[2][1])
    T.couvre(rampe(H_, P) * k + T.C * .25, sstep(.02, .45, H_) * op)
    return H_


def ligne_brisee(p0, p1, seed, amp=.16, prof=6):
    r = np.random.default_rng(seed)
    P = [np.asarray(p0, float), np.asarray(p1, float)]
    for _ in range(prof):
        Q = [P[0]]
        for a, b in zip(P, P[1:]):
            v = b - a
            Q += [(a + b) / 2 + np.array((-v[1], v[0])) * r.normal() * amp, b]
        P = Q
    return np.array(P)


def distance(P, marge=.16):
    D = np.full((S, S), 9., np.float32)
    for a, b in zip(P, P[1:]):
        lo, hi = np.minimum(a, b) - marge, np.maximum(a, b) + marge
        i = np.clip(((np.r_[lo[1], hi[1]] + 1) / 2 * S).astype(int), 0, S)
        j = np.clip(((np.r_[lo[0], hi[0]] + 1) / 2 * S).astype(int), 0, S)
        if i[1] <= i[0] or j[1] <= j[0]:
            continue
        f = np.s_[i[0]:i[1], j[0]:j[1]]
        v = b - a
        px, py = X[f] - a[0], Y[f] - a[1]
        t = np.clip((px * v[0] + py * v[1]) / (float(v @ v) + 1e-9), 0, 1)
        D[f] = np.minimum(D[f], np.hypot(px - t * v[0], py - t * v[1]))
    return D


def foudre(T, p0, p1, coul, w=.012, seed=0, branches=4, amp=.16, k=1.0, coeur=(1, 1, 1)):
    r = np.random.default_rng(seed)
    P = ligne_brisee(p0, p1, seed, amp)
    L = [(P, w)]
    for i in range(branches):
        a = P[int(r.uniform(.15, .85) * len(P))]
        v = np.asarray(p1, float) - p0
        g = r.choice((-1, 1)) * r.uniform(.35, .95)
        v = np.array((v[0] * math.cos(g) - v[1] * math.sin(g), v[0] * math.sin(g) + v[1] * math.cos(g))) * r.uniform(.18, .42)
        L.append((ligne_brisee(a, a + v, seed + 10 + i, amp, 5), w * .5))
    c = np.asarray(coul, float) / max(coul)
    for P, w in L:
        D = distance(P)
        T.ajoute(np.maximum(np.exp(-D / (w * 4)) - math.exp(-.16 / (w * 4)), 0) * .55 * k + np.exp(-(D / (w * 2.0)) ** 2) * 1.0 * k, c)
        T.ajoute(np.exp(-(D / (w * .8)) ** 2) * 2.2 * k, coeur)
    return L


def etincelles(T, n, c, R, coul, seed=0, d=None, ouv=.5, t=.0055, L=.05, k=2.5, r0=.1):
    """Etincelles filantes, rayonnant du centre ou suivant une direction (degres)."""
    r = np.random.default_rng(seed)
    P = teinte(coul) if not isinstance(coul, list) else coul
    for i in range(n):
        a = r.uniform(0, 2 * PI) if d is None else math.radians(d) + r.normal() * ouv
        q = R * (r0 + (1 - r0) * r.random() ** .7)
        u = np.array((math.cos(a), math.sin(a)))
        p = np.asarray(c) + u * q + (0 if d is None else r.normal(size=2) * .10)
        z = r.uniform(.35, 1.0) ** 1.6 * 1.7
        b = p + u * L * z * r.uniform(.2, 1.4) + r.normal(size=2) * .006
        m = t * z * 5
        lo, hi = np.minimum(p, b) - m, np.maximum(p, b) + m
        i0 = np.clip(((np.r_[lo[1], hi[1]] + 1) / 2 * S).astype(int), 0, S)
        j0 = np.clip(((np.r_[lo[0], hi[0]] + 1) / 2 * S).astype(int), 0, S)
        if i0[1] <= i0[0] or j0[1] <= j0[0]:
            continue
        f = np.s_[i0[0]:i0[1], j0[0]:j0[1]]
        v = b - p
        px, py = X[f] - p[0], Y[f] - p[1]
        h = np.clip((px * v[0] + py * v[1]) / (float(v @ v) + 1e-9), 0, 1)
        D = np.hypot(px - h * v[0], py - h * v[1])
        w = t * z * (.35 + .65 * (1 - h))
        T.C[f] += (np.exp(-(D / w) ** 2)[..., None] * np.asarray(P[4][1]) + np.exp(-D / (w * 1.8))[..., None] * np.asarray(P[2][1]) * .35) * k * .5


def halo(T, c, r, coul, k=1.0, p=1.6, ecr=1.0):
    T.ajoute(k * .62 * np.exp(-(np.hypot(X - c[0], (Y - c[1]) / ecr) / r) ** p), coul)


def rayons(T, c, coul, k=1.0, seed=0, f=7.0, r=1.2, r0=.05, dur=2.2):
    a = np.arctan2(Y - c[1], X - c[0])
    q = np.hypot(X - c[0], Y - c[1])
    v = np.clip(.5 + bruit(np.cos(a) * f, np.sin(a) * f, 3, seed) * 1.6, 0, 1) ** dur
    T.ajoute(v * sstep(0, r0 * 3, q) * np.exp(-(q / r) ** 2) * k * .34, coul)


def anneau(T, c, R, w, coul, ecr=1.0, k=1.0, seed=0, creux=.35, inc=0.0):
    q = math.radians(inc)
    x, y = X - c[0], Y - c[1]
    x, y = x * math.cos(q) + y * math.sin(q), (-x * math.sin(q) + y * math.cos(q)) / ecr
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    g = 1 + creux * bruit(np.cos(a) * 3, np.sin(a) * 3, 3, seed) * 2
    I = np.where(r < R, np.exp(-(R - r) / (w * 1.8)), np.exp(-((r - R) / (w * .45)) ** 2)) * g
    P = teinte(coul)
    T.ajoute(rampe(np.clip(I, 0, 1), P) * np.clip(I, 0, 1)[..., None] * k)


def fumee(T, m, sombre, clair, seed=0, ech=2.6, lum=(-.6, .8), op=1.0, contraste=1.0):
    """Volutes douces eclairees : m = densite voulue (S, S)."""
    e = ech * .55
    wx, wy = bruit(X * e, Y * e, 3, seed + 1) * 1.5, bruit(X * e, Y * e, 3, seed + 2) * 1.5
    f = bruit(X * e * 1.3 + wx, Y * e * 1.3 + wy, 5, seed)
    d = np.clip(m * 1.6 - .42 + f * .95 * (.35 + .65 * sstep(0, .8, m)), 0, 1) * sstep(0, .12, m)
    g = flou(f, 5)
    l = -(np.gradient(g, axis=1) * lum[0] + np.gradient(g, axis=0) * lum[1]) * S / 2
    l = np.clip(.34 + l * .40 * contraste + f * .55, 0, 1)
    T.couvre(np.asarray(sombre) + (np.asarray(clair) - np.asarray(sombre)) * (l ** 1.5)[..., None], sstep(.02, .60, d) * op)


def sujet(T, im, g=None, d=None, expo=1.0, ombre=.75, detail=1.0, kg=1.0, kd=1.0, o=1.0, sat=1.12, serre=(.62, .12)):
    """Pose le sujet : ombre de separation, creux et aretes accentues, lisere de contre-jour (g, d : couleurs)."""
    a = im.a
    nx, ny, nz = (im.N[..., i] for i in range(3))
    C = im.C * expo
    l = C.mean(2)[..., None]
    C = np.maximum(l + (C - l) * sat, 0)
    m = np.maximum(flou(a, 2), 1e-3)
    k = (np.gradient(flou(nx * a, 1), axis=1) + np.gradient(flou(ny * a, 1), axis=0)) * sstep(.75, 1, flou(a, 2))
    C = C * (1 + np.clip(k * 3.2 * detail, -.72, 1.3))[..., None]
    if ombre:
        T.assombrit(flou(a, 13) * ombre * (1 - a) + flou(a, 4) * ombre * .45 * (1 - a))
    v = .55 + .9 * np.clip(.5 + bruit(X * 9, Y * 9, 3, 3), 0, 1)
    fin = sstep(serre[0], serre[1], nz) * .22
    for c, kk, q, dx in ((g, kg, sstep(.05, .8, -nx * .86 + ny * .42), -5), (d, kd, sstep(.05, .8, nx * .86 + ny * .42), 5)):
        if c is not None:                                   # la silhouette d'abord, un soupcon sur les volumes
            bord = (np.clip(a - flou(decale(a, 3, dx), 1), 0, 1) * (.25 + 1.0 * q) + fin * q) * v
            q = 1
            C = C + (bord * q * kk * LIS)[..., None] * np.asarray(c, np.float32)
    T.couvre(C, a * o)


def fini(T, nom, expo=.95, lueur=.36, vig=.66, contraste=.70, sat=1.10, brosse=2, net=.55, seuil=1.2, fmt=.62):
    C = np.maximum(T.C * expo, 0)
    L = C.max(2)
    h = C * sstep(seuil, seuil * 2.6, L)[..., None]
    C = C + lueur * (flou(h, 4) * .30 + flou(h, 14) * .34 + flou(h, 40) * .36)
    C = C * (1 - vig * sstep(.62, 1.42, np.hypot(X, Y)))[..., None]
    D = srgb(1 - np.exp(-C * 1.12))
    D = pinceau(D, brosse, 6, fmt)
    g = bruit(X * 40 + bruit(X * 3, Y * 3, 2, 5) * 3, Y * 15, 2, 9)            # grain de la brosse
    D = D * (1 + .05 * g)[..., None]
    l = D.mean(2)[..., None]
    D = np.clip(l + (D - l) * sat, 0, 1)
    if nom in ("A30", "A31", "A32", "A33"):                                    # la magie de Gorn : l'or des fissures de son granit
        m = np.maximum(D.max(2), 1e-3)
        k = sstep(.10, .38, (np.minimum(D[..., 1], D[..., 2]) - D[..., 0]) / m)[..., None]
        D = D * (1 - k) + m[..., None] * np.array((1.0, .70, .24), np.float32) * k
    D = D + contraste * D * (1 - D) * (2 * D - 1) * 1.6
    E = D.reshape(S // 2, 2, S // 2, 2, 3).mean((1, 3)).astype(np.float32)
    E = np.clip(E + net * (E - flou(E, 1)) + net * .5 * (E - flou(E, 4)), 0, 1)
    save_png("T_UI_" + nom, np.concatenate([E, np.ones_like(E[..., :1])], 2))
    FAITES.append(nom)
    log("icone", nom, "clarte %.2f" % E.mean())


# ================================================================== Pieces
def tu(P, r, seg=10, mat=None, n=None, lisse=True):
    P = np.asarray(P, float)
    r = np.broadcast_to(np.asarray(r, float), len(P)) if np.isscalar(r) or len(np.atleast_1d(r)) == len(P) else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)
    if n:
        r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r)
        P = spline(P, n)
    o = tube(P, r, seg, M[mat] if isinstance(mat, str) else mat)
    if not lisse:
        o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    return o


def pose(obs, loc=(0, 0, 0), r=(0, 0, 0), s=1.0):
    for o in obs:
        place(o, loc, r, s)
    return obs


def lame(chemin, A, B_, E, mat, n=46, creux=True, dents=(), vagues=0.0, seed=0):
    """Lame effilee le long d'un chemin (y, z) : A et B largeurs des deux fils, E demi-epaisseur. dents : (t, cote, profondeur, largeur)."""
    P = spline(np.c_[np.zeros(len(chemin)), np.asarray(chemin, float)], n)[:, 1:]
    t = np.linspace(0, 1, n)
    a, b, e = (np.interp(t, np.linspace(0, 1, len(q)), q) for q in (A, B_, E))
    V_ = np.random.default_rng(seed)
    a = a * (1 + vagues * np.sin(t * 26 + seed))
    for (u, c, p, l) in dents:
        g = np.clip(1 - np.abs(t - u) / l, 0, 1) * p
        if c > 0:
            a = a * (1 - g)
        else:
            b = b * (1 - g)
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    N = np.stack([T_[:, 1], -T_[:, 0]], 1)
    R = [(.45 if creux else 1, .18), (1, .32), (.62, .72), (0, 1), (-.62, .72), (-1, .32), (-.45 if creux else -1, .18), (-.45 if creux else -1, -.18), (-1, -.32), (-.62, -.72), (0, -1), (.62, -.72), (1, -.32), (.45 if creux else 1, -.18)]
    m = len(R)
    V = np.zeros((n, m, 3))
    for k, (x, y) in enumerate(R):
        V[:, k, 0] = x * e
        V[:, k, 1:] = P + N * (y * (a if y > 0 else b))[:, None]
    F = [(i * m + k, i * m + (k + 1) % m, i * m + m + (k + 1) % m, i * m + m + k) for i in range(n - 1) for k in range(m)]
    F += [tuple(range(m))[::-1], tuple(range(n * m - m, n * m))]
    o = mesh("lame", V.reshape(-1, 3), F, M[mat], False)
    apply_mod(o, "SUBSURF", subdivision_type="SIMPLE", levels=1, render_levels=1)
    return o, P, N, a, b


def fil(P, N, a, r, mat, n0=.03, n1=.99):
    """Fil lumineux pose sur un tranchant."""
    i, j = int(n0 * len(P)), int(n1 * len(P))
    Q = P[i:j] + N[i:j] * a[i:j, None]
    return tu(np.c_[np.zeros(len(Q)), Q], np.linspace(r, r * .25, len(Q)), 6, mat)


def poly(v, pts):
    """Distance signee a un polygone du plan XZ (< 0 dedans), sur la grille de v."""
    x, z = v.X[:, 0, :] * np.ones_like(v.Z[:, 0, :]), v.Z[:, 0, :] * np.ones_like(v.X[:, 0, :])
    P = np.asarray(pts, float)
    d, ins = np.full(x.shape, 1e9), np.zeros(x.shape, bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a
        t = np.clip(((x - a[0]) * e[0] + (z - a[1]) * e[1]) / (e @ e + 1e-9), 0, 1)
        d = np.minimum(d, (x - a[0] - e[0] * t) ** 2 + (z - a[1] - e[1] * t) ** 2)
        c = (a[1] > z) != (b[1] > z)
        with np.errstate(divide="ignore", invalid="ignore"):
            ins ^= c & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return (np.sqrt(d) * np.where(ins, -1, 1)).astype(np.float32)[:, None, :]


def relief(pts, h, mat, pente=.8, pas=.7, rond=False, faces=9000, base_=.6, bosse=0.0):
    """Forme decoupee a pans biseautes (ou bombee)."""
    P = np.asarray(pts, float)
    v = Vol((P[:, 0].min() - 2, -h - 2, P[:, 1].min() - 2), (P[:, 0].max() + 2, h + 2, P[:, 1].max() + 2), pas)
    d = poly(v, P)
    q = np.maximum(-d, 0)
    e = h * np.sqrt(np.clip(1 - (1 - np.clip(q * pente / h, 0, 1)) ** 2, 0, 1)) if rond else np.minimum(h, q * pente)
    D = np.maximum(d, np.abs(v.Y) - base_ - e).astype(np.float32)
    if bosse:
        D = D + bosse * fbm(np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3) / 6, 3, 4).reshape(v.n).astype(np.float32)
    return v.mesh(D, M[mat] if isinstance(mat, str) else mat, faces)


def lave(nom, croute, chaud, ech=.05, larg=.07, k=7.0, rough=.8, metal=0.0, seed=0.0, bosse=.7, dilue=.5):
    """Croute sombre fendue de veines incandescentes."""
    n = Nodes(nom)
    c = n.n("TexCoord").outputs["Object"]
    mp = n.n("Mapping")
    n.l(c, mp.inputs[0])
    mp.inputs["Scale"].default_value = (ech,) * 3
    mp.inputs["Location"].default_value = (seed, seed * .7, seed * 1.3)
    no = n.n("TexNoise")
    n.l(mp.outputs[0], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.2, 4
    ad = n.n("VectorMath", operation="MULTIPLY_ADD")
    n.l(no.outputs["Color"], ad.inputs[0])
    ad.inputs[1].default_value = (dilue,) * 3
    n.l(mp.outputs[0], ad.inputs[2])
    vo = n.n("TexVoronoi", feature="DISTANCE_TO_EDGE")
    n.l(ad.outputs[0], vo.inputs["Vector"])
    vo.inputs["Scale"].default_value = 1.0
    vr = n.math("ADD", vo.outputs["Distance"], n.math("MULTIPLY", n.math("SUBTRACT", no.outputs[0], .5), larg * 1.2))
    f = n.ramp(vr, larg, 0.0)
    g = n.ramp(vr, larg * 3.2, 0.0)
    b = n.n("BsdfPrincipled")
    n.val(b.inputs["Base Color"], n.mix(n.ramp(no.outputs[0], .35, .65), tuple(q * .5 for q in croute), tuple(min(1, q * 1.7) for q in croute)))
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    ch = np.asarray(chaud, float)
    k = k * .30
    n.val(b.inputs["Emission Color"], n.mix(f, tuple(ch * (.8, .34, .4)), tuple(np.minimum(ch * 1.1 + (.0, .10, .01), 1))))
    n.val(b.inputs["Emission Strength"], n.math("ADD", n.math("MULTIPLY", f, k), n.math("MULTIPLY", n.math("POWER", g, 2.0), k * .16)))
    bp = n.n("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bosse, 1.5
    n.l(n.math("ADD", n.ramp(vr, 0, larg * 2.4), n.math("MULTIPLY", n.noise(ech * 9, 5, seed=2), .5)), bp.inputs["Height"])
    n.l(bp.outputs[0], b.inputs["Normal"])
    o = n.n("OutputMaterial")
    n.l(b.outputs[0], o.inputs[0])
    M[nom] = n.m
    return n.m


def gemme(nom, sombre, vif, clair, k=1.6, ech=.06, rough=.08, veines=.5):
    """Cristal : profond sur les bords, coeur qui luit, inclusions, reflets francs."""
    n = Nodes(nom)
    lw = n.n("LayerWeight")
    lw.inputs[0].default_value = .5
    f = n.math("SUBTRACT", 1.0, lw.outputs["Facing"])
    no = n.noise(ech, 5)
    v = n.ramp(n.math("ADD", n.math("MULTIPLY", f, .62), n.math("MULTIPLY", n.math("SUBTRACT", no, .5), 1.5 * veines)), .12, .95)
    c = n.mix(n.ramp(v, 0, .55), sombre, vif)
    c = n.mix(n.ramp(v, .55, 1.0), c, clair)
    b = n.n("BsdfPrincipled")
    n.val(b.inputs["Base Color"], n.mix(.5, c, sombre))
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = .03
    n.val(b.inputs["Emission Color"], c)
    n.val(b.inputs["Emission Strength"], n.math("MULTIPLY", n.math("ADD", n.math("POWER", v, 1.5), .05), k * .62))
    bp = n.n("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .22, 1.0
    n.l(n.noise(ech * 3.5, 4, (1, 1, .35), seed=4), bp.inputs["Height"])
    n.l(bp.outputs[0], b.inputs["Normal"])
    o = n.n("OutputMaterial")
    n.l(b.outputs[0], o.inputs[0])
    M[nom] = n.m
    return n.m


def verre(nom, t=(.9, .95, 1), k=1.0):
    """Verre mince : transparent de face, reflets sur les bords."""
    n = Nodes(nom)
    f = n.n("LayerWeight")
    f.inputs[0].default_value = .42
    a, b, m, o = n.n("BsdfTransparent"), n.n("BsdfGlossy"), n.n("MixShader"), n.n("OutputMaterial")
    a.inputs[0].default_value = (*t, 1)
    b.inputs[0].default_value = (.95, .97, 1, 1)
    b.inputs["Roughness"].default_value = .04
    n.val(m.inputs[0], n.math("MULTIPLY", n.math("ADD", f.outputs["Fresnel"], n.math("MULTIPLY", f.outputs["Facing"], .25)), k, clamp=True))
    n.l(a.outputs[0], m.inputs[1])
    n.l(b.outputs[0], m.inputs[2])
    n.l(m.outputs[0], o.inputs[0])
    M[nom] = n.m
    return n.m


def nacre(nom="nacre", k=1.0, rough=.42):
    """Couleur par sommet ("peint") ; l'alpha regle la lueur."""
    n = Nodes(nom)
    at = n.n("Attribute", attribute_name="peint")
    a = n.n("AmbientOcclusion", samples=12)
    a.inputs["Distance"].default_value = 9
    c = n.mix(n.ramp(a.outputs["AO"], .15, .9, .8, 0, False), at.outputs["Color"], n.mix(1.0, at.outputs["Color"], (.12, .22, .30), "MULTIPLY"))
    b, o = n.n("BsdfPrincipled"), n.n("OutputMaterial")
    n.val(b.inputs["Base Color"], c)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = .4
    n.val(b.inputs["Emission Color"], c)
    n.val(b.inputs["Emission Strength"], n.math("MULTIPLY", at.outputs["Alpha"], k))
    n.l(b.outputs[0], o.inputs[0])
    M[nom] = n.m
    return n.m


def cailloux(n, c, R, t, seed, mat="roc", z=(-.5, 1.0), ouv=360, d0=0, r0=.35):
    """Eclats de roche projetes."""
    r = np.random.default_rng(seed)
    o = []
    for i in range(n):
        a = math.radians(d0 + r.uniform(-ouv / 2, ouv / 2))
        q = R * r.uniform(r0, 1.0)
        s = t * r.uniform(.3, 1.0) ** 1.4 * 2
        k = rock(seed * 31 + i, (s * r.uniform(.7, 1.4), s, s * r.uniform(.5, 1)), 13, 3, .45, .9, .02, .05, M[mat])
        o.append(place(k, (c[0] + math.cos(a) * q, c[1] + r.uniform(-.5, .4) * R, c[2] + math.sin(a) * q), tuple(r.uniform(0, 360, 3))))
    return o


def sol(seed, mat="roc", R=(13, 31, 52, 78, 108), N=(5, 9, 13, 17, 22), h=16, leve=20, creux=8):
    """Sol eclate en dalles autour du point d'impact, relevees vers l'exterieur."""
    r = np.random.default_rng(seed)
    o = []
    for i, (q, n) in enumerate(zip(R, N)):
        e = 2 * PI * q / n
        for k in range(n):
            a = (k + .5 * (i % 2) + r.uniform(-.2, .2)) * 2 * PI / n
            s = (e * r.uniform(.95, 1.35), (R[i] - (R[i - 1] if i else 0)) * r.uniform(1.0, 1.35), h * r.uniform(.7, 1.3))
            g = rock(seed * 97 + i * 40 + k, s, 15, 4, .50, .92, .02, .035, M[mat])
            place(g, (0, 0, 0), (leve * r.uniform(.4, 1.3) / (1 + .45 * i) + r.normal() * 4, r.normal() * 6, 0))
            o.append(place(g, (math.cos(a) * q, math.sin(a) * q, -creux / (1 + i * .8) + r.normal() * 1.2), (0, 0, math.degrees(a) - 90)))
    return o


def chaine(P, r, e, mat, seed=0):
    """Maillons le long d'une courbe ; un sur deux tourne."""
    P = spline(np.asarray(P, float), 200)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    pas, o = r * 2.55, []
    for i in range(int(d[-1] / pas)):
        c = np.array([np.interp((i + .5) * pas, d, P[:, k]) for k in range(3)])
        u = np.array([np.interp((i + .5) * pas + 1, d, P[:, k]) for k in range(3)]) - c
        u /= np.linalg.norm(u)
        v = np.cross(u, (0, 1, 0) if i % 2 else np.cross(u, (0, 1, 0)))
        v /= np.linalg.norm(v)
        a = np.linspace(0, 2 * PI, 25)
        Q = c + np.outer(np.cos(a) * r * 1.75, u) + np.outer(np.sin(a) * r, v)
        t = tu(Q, e, 10, mat)
        Z = getV(t)
        setV(t, Z + getN(t) * (fbm(Z / (r * .5) + seed, 3, i) * e * .35)[:, None])
        o.append(t)
    return o


def arme_(i=None):
    """La vraie arme du champion, celle qu'on voit en jeu (sans numero : une lame de l'eventail de Vesper)."""
    import armes
    armes.tissus()
    if i is None:
        armes.matieres()
        armes.braise_("velours", (.66, .10, 1.0))
        armes.acier_("lame_v", (.080, .060, .135), rough=.24)
        return armes.lame_minuit(60)
    return armes.ARMES[i]()


def roche(nom="roc", c=(.105, .100, .112), mousse=0.0, **kw):
    c = np.array(c)
    M[nom] = paint("granit_" + nom, tuple(c * .35), tuple(c), tuple(c * 2.3), .045, .82, moss=mousse, edge=2.0, bump=.6, bump_scale=.28, tint=.4, cavity=.95, ao=14, **kw)


# ================================================================== Kaldor
OR = (1.0, .45, .12)


def a00():
    """Taillade : l'espadon fauche, un croissant de feu dans son sillage."""
    base(crim=((.125, .011, .014), dict(cloth=1)), ember=((1.0, .30, .03), dict(glow=1, hi=2.2)))
    o = arme_(0)
    pose(o, (0, 0, -66), (0, 0, -90), .92)
    pose(o, (4, 0, -2), (-26, 0, 0))
    pose(o, (0, 0, 0), (0, 47, 0))
    vue(59, 44)
    lumiere((1, .90, .78), 3.0, (1, .34, .06), 9, (1, .55, .20), 8, (.10, .09, .13))
    im = photo(o)
    T = Toile()
    fond(T, (.010, .005, .012), (.085, .018, .020), (.50, .085, .010), (.05, -.05), 1.0, .8, 3, "spirale", 1.5)
    arc(T, (-.12, -.10), 1.06, 215, 50, .74, FEU, .80, 18, 1, .95, 1.1, .95)
    sujet(T, im, (2.6, .75, .12), (3.0, 1.1, .25), 1.35)
    arc(T, (-.02, -.06), .98, -165, 34, .44, FEU, .62, 22, 4, 1.0, 1.4, .96)
    p = proj(place_pts(np.array([(0., 0, 166)]), ((0, 0, -66), (0, 0, -90), .92), ((4, 0, -2), (-26, 0, 0), 1), ((0, 0, 0), (0, 47, 0), 1)))[0]
    halo(T, p, .14, (2.8, 1.3, .25), 1.1, 1.2)
    etincelles(T, 70, (.35, .40), 1.1, FEU, 2, 215, .9, .006, .10, 2.2)
    fini(T, "A00")


def bouclier():
    v = Vol((-36, -13, -48), (36, 17, 44), .62)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    w = np.where(Zv > 6, 31 + 1.2 * np.sin((Zv - 6) / 38 * PI * .5) * 1.6, 31 * np.sqrt(np.clip(1 - ((6 - Zv) / 53.5) ** 2.1, 0, 1)))
    top = 38 + 3.2 * np.cos(Xv / 31 * PI) - .004 * Xv ** 2
    R = np.maximum((np.abs(Xv) - w) * .85, Zv - top)
    s = Xv ** 2 / 82 + Zv ** 2 / 330
    C = B(v, s - Yv)
    a = np.abs(Xv)
    o = [v.mesh(plate(C, -1.6, 1.0, B(v, R), .5).astype(np.float32), M["dsteel"], 9000)]
    # quatre quartiers d'acier bombes, separes par une croix d'or
    for sx in (1, -1):
        for sz in (1, -1):
            q = np.maximum(np.maximum(R + 5.2, 3.6 - sx * Xv), 3.2 - sz * (Zv - 4))
            G = C - np.clip(-q * .35, 0, 2.6)
            o.append(v.mesh(plate(G, -.5, 1.6, B(v, q), .8).astype(np.float32), M["steel"], 7000))
    o.append(v.mesh(plate(C - np.clip(3.2 - a, 0, 3) * .45, 0, 1.8, B(v, np.maximum(R + 4, np.minimum(a - 2.6, np.abs(Zv - 4) - 2.4))), .5).astype(np.float32), M["gold"], 7000))
    o.append(v.mesh(plate(C, -2.4, 3.0, B(v, np.maximum(R, -R - 4.6)), 1.4).astype(np.float32), M["gold"], 9000))
    o.append(v.mesh(bead(C - 3.0, B(v, R + 2.4), .8).astype(np.float32), M["gold"], 6000))
    for i in range(22):                                     # rivets
        t = i / 22 * 2 * PI
        x, z = 29.0 * math.sin(t), 0
        z = -44 + 80 * (i % 11) / 10
        x = (1 if i < 11 else -1) * (float(np.interp(z, [-44, -30, -10, 6, 36], [4, 18.6, 27.4, 28.9, 30])))
        y = x * x / 82 + z * z / 330
        o.append(H.blob((x, y - 3.0, z), 1.35, "steel", sub=2))
    o.append(place(lathe([(9.5, 0), (10.8, 1.4), (9.2, 3.2), (7.4, 3.4), (6.6, 2.0)], 40, M["gold"], cap=False), (0, -.6, 4), (90, 0, 0)))
    o.append(H.blob((0, -2.0, 4), (6.9, 4.2, 6.9), "coeur", sub=4))
    for q in range(8):
        a_ = q * PI / 4
        c, s_ = math.cos(a_), math.sin(a_)
        L = 21 if q % 2 == 0 else 15
        o.append(tu([(c * 9, -2.2, 4 + s_ * 9), (c * 13, -2.6, 4 + s_ * 13), (c * L, -1.6, 4 + s_ * L)], [1.7, 1.9, .1], 5, "gold", lisse=False))
    return o


def a01():
    """Rempart : le grand ecu dore se dresse dans un dome de lumiere."""
    base(coeur=((1.0, .42, .05), dict(glow=1, hi=2.0)))
    o = bouclier()
    pose(o, (0, 0, 2), (0, 0, 0), 1.10)
    pose(o, (2, 0, 1), (4, 6, -27))
    vue(56, 34)
    lumiere((1, .92, .78), 3.0, (1, .62, .18), 9, (1, .45, .10), 6, (.11, .11, .15))
    im = photo(o)
    T = Toile()
    fond(T, (.016, .010, .008), (.12, .060, .018), (.75, .33, .055), (.05, .05), 1.0, .8, 5, "rayons")
    rayons(T, (.05, .05), (1.5, .75, .16), .9, 2, 5, 1.1)
    anneau(T, (.02, 0), .90, .10, (1, .62, .16), 1.0, 1.1, 3)
    sujet(T, im, (3.0, 1.55, .35), (2.6, .95, .16), 1.12)
    H_ = proj([(0, -6, 6)])[0]
    halo(T, H_, .16, (1.6, .75, .14), .8)
    for i, (a, b, r, w) in enumerate(((200, 330, .97, .20), (20, 128, .99, .15))):     # le vent qui tourne autour
        arc(T, (.02, .0), r, a, b, w, (1, .66, .20), .96, 8, 6 + i, .95, .9, .65)
    etincelles(T, 46, (0, 0), 1.05, (1, .7, .25), 4, None, .5, .006, .05, 2.4, .6)
    fini(T, "A01")


def a03():
    """Jugement : l'espadon plante dans le sol qui explose."""
    base(crim=((.125, .011, .014), dict(cloth=1)), ember=((1.0, .26, .02), dict(glow=1, hi=2.4)))
    roche("roc", (.085, .070, .068))
    e = espadon_()
    pose(e, (0, 0, 0), (0, 0, -90))
    pose(e, (0, 0, 118), (180, 0, 0))
    pose(e, (0, 0, 0), (0, 0, 0), 1.12)
    pose(e, (2, 0, -6), (6, 9, -34))
    s = sol(4, h=18, leve=34, creux=10)
    c = cailloux(26, (0, -4, 34), 84, 6.5, 3, z=(0, 1), ouv=210, d0=90, r0=.42)
    vue(66, 48, 17, 0, (0, 0, 56))
    lumiere((1, .85, .70), 1.6, (1, .30, .05), 8, (1, .42, .10), 7, (.075, .065, .09))
    point((0, -6, 8), (1, .28, .04), 260, 6)
    point((0, 26, 14), (1, .34, .06), 320, 8)
    fnd = photo(s + c)
    im = photo(e)
    T = Toile()
    p = proj([(0, 0, 4)])[0]
    fond(T, (.014, .005, .007), (.12, .020, .012), (.95, .15, .012), p, 1.25, .95, 8, "rayons")
    rayons(T, p, (2.2, .55, .06), 1.0, 5, 4.5, 1.35)
    feu(T, langues(p + (0, .03), 90, 17, 1.25, .20, .72, 3, .2, .07), seed=3, ond=.14, k=.95)
    sujet(T, fnd, (1.6, .30, .03), (1.6, .34, .04), .52, .5, 1.2)
    halo(T, p, .40, (2.6, .60, .05), .8, 1.4, .40)
    sujet(T, im, (3.4, 1.3, .25), (3.6, 1.7, .45), 2.3, .95, 1.0, 1.4, 1.4)
    feu(T, langues(p + (-.20, -.06), 105, 5, .42, .075, .5, 9, .3, .05) + langues(p + (.22, -.06), 75, 5, .42, .075, .5, 12, .3, .05), seed=9, ond=.08, halo_=.35)
    etincelles(T, 90, p, 1.5, FEU, 5, 90, .75, .0065, .11, 2.6)
    fini(T, "A03")


# ================================================================== Sylve
VERT = (.45, 1.0, .35)


def carreau(L=100, r=1.7, fer="steel", plume="plumev", liga="leather", s=1.0, bois="wood", fs=1.0):
    """Grand trait : pointe a barbes, hampe ligaturee, empennage."""
    t = L / 2
    o = [tu([(0, 0, -t + 4), (0, 0, t - 18)], r, 12, bois, 12)]
    for g in (0, 90):                                       # fer a quatre ailes
        V = []
        E = [(0, 17, 17.0), (3.0, 9, 10.0), (6.4, -1, 3.5), (8.8, -11.5, -1.5), (4.6, -6.0, -4.5), (2.2, -8, -9)]
        for w, ze, zc in E:
            V += [(-w, 0, ze), (0, -max(.3, min(w * .3, 1.7)), zc), (w, 0, ze), (0, max(.3, min(w * .3, 1.7)), zc)]
        F = [(i * 4 + (k + 1) % 4, i * 4 + k, i * 4 + 4 + k, i * 4 + 4 + (k + 1) % 4) for i in range(len(E) - 1) for k in range(4)]
        q = mesh("fer", V, F, M[fer], False)
        k = place(q, (0, 0, t - 17), (0, 0, g), (fs, fs, fs) if g == 0 else (.72 * fs, fs, .9 * fs))
        o.append(k)
    o.append(lathe([(r * 1.05, t - 27), (r * 1.7, t - 25), (r * 1.55, t - 20), (r * 1.9, t - 18), (r * 1.2, t - 15)], 14, M["gold"]))
    for z in np.linspace(t - 34, t - 29, 5):
        a = np.linspace(0, 2 * PI, 13)
        o.append(tu(np.stack([np.cos(a) * r * 1.1, np.sin(a) * r * 1.1, 0 * a + z + a * .15], 1), .45, 5, liga))
    for k in range(3):                                      # plumes en barbes separees
        a = k * 2 * PI / 3 + .5
        u = np.array((math.cos(a), math.sin(a), 0))
        for i in range(9):
            z = -t + 5 + i * 2.6
            w = 8.5 * math.sin((i + 2.2) / 11.5 * PI) + 1.0
            v = u * w + (0, 0, -5.2)
            o.append(tu([u * r + (0, 0, z + 1.5), u * (r + w * .55) + (0, 0, z - .6), u * r + v + (0, 0, z)], [1.55, 1.35, .15], 4, plume, lisse=False))
    return pose(o, (0, 0, 0), (0, 0, 0), s)


def a10():
    """Trait percant : le carreau creve la cible et file vers nous."""
    base(leaf=((.300, .950, .220), dict(glow=1)), plumev=((.10, .34, .07), dict(rough=.7, lo=.4, hi=2.2)))
    roche("roc", (.110, .115, .100))
    o = carreau(118, 2.7, fs=1.65)
    pose(o, (0, 0, 0), (0, 0, 28))
    pose(o, (0, 0, 0), (38, 0, 0))                         # la pointe vient vers la camera
    pose(o, (-13, 0, 11), (0, 130, 0))
    c = cailloux(24, (-14, 6, 12), 58, 5.0, 8, r0=.35)
    vue(50, 40)
    lumiere((1, .97, .86), 3.0, (.35, 1, .25), 8, (.55, 1, .30), 6, (.08, .10, .10))
    fnd, im = photo(c), photo(o)
    T = Toile()
    q = np.array((-.36, .32))
    fond(T, (.003, .010, .014), (.012, .060, .050), (.12, .50, .07), q, 1.1, .8, 4, "rayons")
    rayons(T, q, (.42, 1.5, .22), .9, 7, 5, 1.1)
    for R, k in ((.60, .55), (.40, .8), (.22, .8)):         # anneaux de percee
        anneau(T, q, R, .05, (.42, 1, .24), .62, k, int(R * 20), .8, 45)
    halo(T, q, .22, (.8, 2.0, .5), .9)
    sujet(T, fnd, (.5, 1.6, .25), (.3, 1.1, .15), .9, .3)
    for i, (d, w) in enumerate(((.15, .030), (-.17, .026), (.30, .014), (-.32, .012))):    # filets d'air
        n = np.array((.64, .77)) * d
        I, t, _ = trait([q + n * .5, q + (.50, -.42) + n * 1.4, q + (1.25, -1.05) + n * 3.4], [.003, w, .004], 16)
        T.ajoute(np.clip(I, 0, 1) ** 1.4 * sstep(0, .3, t) * .9, (.45, 1.5, .28))
    sujet(T, im, (.75, 2.4, .40), (.9, 2.6, .5), 1.35, .85)
    etincelles(T, 60, q, 1.3, VERT, 3, -40, .8, .006, .10, 2.0)
    fini(T, "A10")


def a11():
    """Cadence : l'arbalete crache en rafale."""
    base(leaf=((1.0, .85, .25), dict(glow=1)), cream=((.55, .47, .33), dict(cloth=1)))
    o = arme_(1)
    pose(o, (0, -8, -2), (0, 0, 180), .92)                     # vue de dessus, l'arc vers le haut
    pose(o, (0, 0, 0), (62, 0, 0))
    pose(o, (0, 0, 0), (0, 0, -10))
    pose(o, (-2, 0, -2), (0, 40, 0), 1.08)
    vue(44, 40)
    lumiere((1, .95, .80), 3.2, (1, .80, .25), 8, (.45, 1, .30), 6, (.10, .115, .11))
    im = photo(o)
    T = Toile()
    q = np.array((.56, .60))
    fond(T, (.004, .010, .010), (.030, .050, .030), (.46, .36, .045), q, 1.1, .8, 6, "spirale", .8)
    rayons(T, q, (1.7, 1.3, .22), .9, 3, 5, 1.0)
    d = np.array((.62, .78))
    n = np.array((-.78, .62))
    for i, (e, l0, l1, w) in enumerate(((.24, -.9, .55, .060), (-.24, -.8, .60, .060), (.46, -.7, .4, .034), (-.46, -.6, .45, .034), (.0, -.2, .8, .075))):    # traits de la rafale
        I, t, _ = trait([q + d * l0 + n * e, q + d * (l0 + l1) / 2 + n * e, q + d * l1 + n * e * 1.05], [.004, w, .006], 14)
        T.ajoute(rampe(np.clip(I, 0, 1) * (.35 + .65 * t), teinte((1, .78, .16))) * sstep(0, .25, I)[..., None] * .8)
    sujet(T, im, (2.4, 1.8, .35), (1.4, 2.2, .45), 1.5, .85)
    halo(T, q, .17, (2.6, 2.0, .5), .9, 1.2)
    foudre(T, q - d * .02, q + d * .55 + n * .10, (1, .8, .2), .008, 4, 2, .12, .8, (1, 1, .8))
    foudre(T, q - d * .02, q + d * .50 - n * .16, (1, .8, .2), .008, 9, 2, .12, .8, (1, 1, .8))
    for i, (R, a, b) in enumerate(((.92, 165, 235), (.78, 172, 228), (.92, -78, -8), (.78, -70, -14))):
        arc(T, (0, 0), R, a, b, .07, (1, .78, .18), 1, 0, i, .75, .8, .6)
    etincelles(T, 54, q, .9, (1, .8, .25), 6, 52, .8, .006, .08, 2.0)
    fini(T, "A11")


def a12():
    """Pluie de carreaux : une volee s'abat."""
    base(leaf=((.300, .950, .220), dict(glow=1)), plumev=((.12, .42, .08), dict(rough=.7, lo=.4, hi=2.2)))
    roche("roc", (.075, .085, .066), .4)
    L = []
    for i, (x, y, z, s, a) in enumerate(((-6, -40, -2, 1.0, 22), (-44, 10, 14, .95, 21), (34, 12, 24, .95, 23), (-22, 60, 44, .9, 21), (16, 64, 58, .9, 22), (66, 40, -8, .9, 23), (-72, 60, 40, .8, 21), (54, 100, 74, .8, 22))):
        o = carreau(104, 2.0, s=s)
        pose(o, (0, 0, 0), (0, 0, 25 + i * 20))
        pose(o, (0, 0, 0), (-18, 0, 0))
        L.append(pose(o, (x, y, z), (0, 180 + a, 0)))
    s = sol(9, R=(18, 44, 76, 112), N=(6, 10, 14, 18), h=16, leve=16)
    pose(s, (-20, 20, -64))
    vue(62, 46, 8, 0, (0, 0, 0))
    lumiere((.95, 1, .84), 2.6, (.35, 1, .25), 8, (.6, 1, .35), 6, (.08, .11, .09))
    fs = photo(s)
    loin, pres = photo(sum(L[3:], [])), photo(sum(L[:3], []))
    T = Toile()
    fond(T, (.006, .014, .010), (.030, .095, .030), (.20, .60, .10), (-.1, .75), 1.1, .9, 11, (68,))
    sujet(T, fs, (.4, 1.3, .2), None, .50, .4)
    for x in (-.62, -.05, .55):
        halo(T, (x, -.70), .22, (.45, 1.5, .22), 1.0, 1.3, .4)
    r = np.random.default_rng(3)
    d = np.array((.36, -.93))
    for i in range(22):
        p = r.uniform(-1.1, 1.1, 2)
        I, t, _ = trait([p - d * .35, p, p + d * .35], [.002, .010 * r.uniform(.5, 1.3), .002], 8)
        T.ajoute(np.clip(I, 0, 1) * .8, (.4, 1.1, .25))
    sujet(T, loin, (.5, 1.6, .3), (.5, 1.6, .3), .8, .6)
    T.C = T.C * .92 + np.array((.010, .035, .012))
    for o in L[:3]:                                         # sillages
        P = np.concatenate([getV(q) for q in o])
        a, b = P[P[:, 2].argmin()], P[P[:, 2].argmax()]
        a, b = proj([a])[0], proj([b])[0]
        I, t, _ = trait([a, (a + b) / 2, b + (b - a) * .9], [.03, .075, .01], 14)
        T.ajoute(np.clip(I, 0, 1) ** 1.5 * (1 - t) * .9, (.35, 1.3, .20))
    sujet(T, pres, (.9, 2.6, .5), (.9, 2.6, .5), 1.3, .85)
    for o in L[:3]:
        P = np.concatenate([getV(q) for q in o])
        a = proj([P[P[:, 2].argmin()]])[0]
        halo(T, a, .10, (.9, 2.4, .5), 1.0, 1.3)
    etincelles(T, 60, (0, -.75), .9, VERT, 7, 90, .8, .006, .07, 2.2)
    fini(T, "A12")


def a13():
    """Fleche du couchant : un trait d'or geant devant le soleil qui se couche."""
    base(leaf=((1.0, .8, .25), dict(glow=1)), plumev=((.62, .16, .03), dict(rough=.6, lo=.4, hi=1.9, emis=.12)), hampe=((.32, .17, .06), dict(rough=.4, metal=.6, hi=2.0)))
    o = carreau(118, 2.9, "gold", "plumev", "leather", 1.0, "hampe", 1.75)
    for k in range(4):                                      # ailerons d'or derriere le fer
        a = k * PI / 2 + PI / 4
        c, d = math.cos(a), math.sin(a)
        o.append(horn([(c * 2, d * 2, 26), (c * 9, d * 9, 28), (c * 13, d * 13, 15)], 2.2, .15, "gold", 14, 8))
    pose(o, (0, 0, 0), (0, 0, 32))
    pose(o, (0, 0, 0), (26, 0, 0))
    pose(o, (-6, 0, -4), (0, 51, 0))
    vue(56, 40)
    lumiere((1, .90, .70), 2.8, (1, .45, .10), 9, (1, .70, .25), 9, (.13, .08, .10))
    im = photo(o)
    T = Toile()
    c = np.array((.16, .06))
    fond(T, (.030, .006, .026), (.20, .030, .045), (.95, .20, .030), c, 1.2, .95, 2, (4,))
    q = np.hypot(X - c[0], Y - c[1])
    b = bruit(X * 1.4, Y * 9, 4, 3)
    T.couvre(rampe(np.clip(.95 - q * .55 + b * .20 + (Y - c[1]) * .45, 0, 1), [(0, (.35, .025, .015)), (.5, (.95, .15, .015)), (.8, (1.7, .48, .045)), (1, (2.2, .95, .14))]), sstep(.615, .60, q))   # le soleil
    T.ajoute(np.exp(-np.maximum(q - .60, 0) / .14) * .5, (1.5, .36, .04))
    fumee(T, sstep(-.25, -.75, Y + .16 * bruit(X * 1.5, Y * 3, 3, 4)) * .95, (.020, .006, .022), (.36, .065, .035), 8, 1.5, (.2, 1), 1.0, .7)
    feu(T, langues((-.30, -.26), 218, 11, 1.0, .11, .20, 4, .16, .06), seed=6, ond=.09, k=1.0)
    sujet(T, im, (3.0, 1.2, .20), (3.4, 1.9, .5), 1.5, .85)
    p = proj([getV(o[1]).mean(0) * 0 + getV(o[1])[0]])[0]
    halo(T, p, .16, (2.8, 1.6, .4), .9, 1.2)
    etincelles(T, 70, (0, -.05), 1.2, FEU, 9, 215, .7, .006, .10, 2.4)
    fini(T, "A13")


# ================================================================== Ignara
def a20():
    """Boule de feu : coeur de lave, crins de flammes."""
    base()
    gemme("lave", (.42, .022, .001), (1.0, .23, .012), (1, .70, .14), 4.2, .050, .60, 1.1)
    o = rock(5, (62, 62, 60), 12, 6, .80, .97, .05, .10, M["lave"])
    pose([o], (14, 0, -12), (20, 30, 10))
    vue(56, 36)
    lumiere((1, .7, .4), .7, (1, .4, .06), 6, (1, .6, .15), 5, (.10, .035, .02))
    im = photo([o])
    T = Toile()
    c = proj([(14, 0, -12)])[0]
    fond(T, (.010, .003, .006), (.10, .014, .010), (.85, .13, .010), c, 1.2, .85, 5, "spirale", 1.4)
    feu(T, langues(c + (-.10, .12), 135, 16, 1.55, .30, .30, 2, .16, .12), seed=2, ond=.15, k=.95, queue=.55)
    feu(T, [(l, [q * 1.0 for q in w]) for l, w in langues(c, 135, 12, 1.05, .24, .75, 7, .28, .16)], seed=5, ond=.12, k=1.1)
    dx, dy = (X - c[0]) / .545, (Y - c[1]) / .545              # coeur : matiere en fusion qui tourne, filaments sombres, foyer decentre
    q = np.hypot(dx, dy)
    a = np.arctan2(dy, dx) + 1.9 * (1 - q) + .5 * bruit(X * 3, Y * 3, 3, 21)
    z = np.sqrt(np.clip(1 - q * q, 0, 1))
    n = bruit(np.cos(a) * q * 3.2, np.sin(a) * q * 3.2, 5, 22, z=z * 1.2)
    v = np.clip(1 - np.abs(bruit(np.cos(a) * q * 2.6, np.sin(a) * q * 2.6, 4, 23, z=z)) * 5.5, 0, 1)
    i = np.clip(.50 + .42 * np.exp(-((dx - .22) ** 2 + (dy + .24) ** 2) / .28) + .85 * n - .55 * v ** 2 + .30 * sstep(.80, 1.0, q), 0, 1)
    T.assombrit(np.exp(-np.maximum(q - 1, 0) / .10) * .55)
    T.couvre(rampe(i, FEU) * 1.05, sstep(1.0, .965, q))
    L = []                                                  # crins qui s'enroulent autour du coeur
    r = np.random.default_rng(4)
    for i in range(15):
        a = math.radians(-60 + i * 24 + r.normal() * 7)
        s = 1 if math.sin(a - math.radians(135)) < 0 else -1
        q = .50 + r.uniform(-.03, .05)
        P = [c + q * np.array((math.cos(a + s * u), math.sin(a + s * u))) * (1 + v) for u, v in ((0, 0), (.35, .03), (.7, .14), (1.0, .38))]
        L.append((P, [.03, .075, .055, .004]))
    feu(T, L, seed=8, ond=.06, k=1.15, halo_=.4)
    halo(T, c + (.12, -.13), .20, (2.4, 1.2, .22), .75)
    etincelles(T, 80, c, 1.5, FEU, 3, 135, .9, .007, .10, 2.6)
    fini(T, "A20")


def a21():
    """Pilier ardent : une tornade de feu jaillit du sol eclate."""
    base()
    roche("roc", (.095, .075, .075))
    s = sol(12, R=(26, 44, 66, 94), N=(9, 12, 16, 20), h=14, leve=30, creux=9)
    c = cailloux(18, (0, 0, 40), 66, 5, 5, ouv=170, d0=90, r0=.45)
    vue(64, 44, 20, 0, (0, 0, 46))
    lumiere((1, .85, .72), 1.4, (1, .35, .05), 6, (1, .45, .10), 6, (.07, .055, .09))
    point((0, 0, 14), (1, .35, .05), 700, 10)
    im = photo(s + c)
    T = Toile()
    p = proj([(0, 0, 0)])[0]
    fond(T, (.008, .003, .014), (.055, .010, .030), (.55, .070, .010), (0, -.1), 1.0, .55, 7, (88,))
    r = np.random.default_rng(8)
    larg = lambda z: .13 + .13 * z + .10 * max(0, .18 - z)   # la colonne s'evase
    L = [([p + (x, -.05), p + (x * 1.0 + .03, .6), p + (x * 1.5 - .03, 1.2), p + (x * 2.2, 1.9)], [w, w * .95, w * 1.15, w * 1.45]) for x, w in ((0, .155), (-.06, .11), (.06, .11))]
    for i in range(16):                                     # langues qui pelent des flancs
        z, k = i / 16 * 1.7, (-1, 1)[i % 2]
        q = p + (k * larg(z) * .8, z)
        l = r.uniform(.28, .50)
        L.append(([q - (k * .05, .12), q + (k * l * .30, l * .35), q + (k * l * .34, l * .75), q + (k * l * .62, l * 1.10)], [.09, .10, .055, .004]))
    feu(T, L, seed=3, ond=.12, k=.92, queue=.30, halo_=.7)
    sujet(T, im, (1.8, .40, .05), (1.8, .45, .06), 1.1, .3)
    L = []                                                  # trois grands rubans irreguliers
    for z, h, w in ((-.02, .30, .075), (.34, .42, .085), (.78, .46, .10), (1.28, .50, .11)):
        R = larg(z + h * .5) * 1.18
        L.append(([p + (-R * 1.05, z + .06), p + (-R * .62, z - .03), p + (R * .10, z + h * .16), p + (R * .82, z + h * .55), p + (R * 1.18, z + h), p + (R * .95, z + h * 1.35)], [.008, w * .75, w, w * .8, w * .45, .004]))
    feu(T, L, seed=6, ond=.10, k=1.15, queue=.12, halo_=.2, op=.95)
    feu(T, langues(p + (-.34, .02), 110, 7, .62, .09, .35, 4, .3, .06) + langues(p + (.34, .02), 70, 7, .62, .09, .35, 8, .3, .06), seed=11, ond=.08, halo_=.2)
    halo(T, p + (0, .06), .30, (2.8, 1.1, .14), .7, 1.4, .4)
    etincelles(T, 90, p, 1.8, FEU, 5, 90, .45, .0065, .11, 2.4)
    fini(T, "A21")


def a22():
    """Nova de braises : l'anneau de feu s'elargit."""
    base()
    roche("roc", (.060, .048, .050))
    s = sol(21, h=12, leve=10, creux=5)
    vue(80, 40, 42, 0, (0, 0, 6))
    lumiere((1, .75, .5), .9, (1, .3, .04), 5, (1, .42, .08), 5, (.05, .040, .06))
    for i in range(6):
        point((math.cos(i * PI / 3) * 50, math.sin(i * PI / 3) * 50, 16), (1, .30, .04), 120, 6)
    point((0, 0, 20), (1, .4, .08), 160, 5)
    im = photo(s)
    T = Toile()
    p = proj([(0, 0, 0)])[0]
    fond(T, (.010, .003, .006), (.08, .012, .010), (.4, .06, .01), p, 1.0, .9, 9, "rayons")
    sujet(T, im, None, None, 1.0, 0)
    e = .64
    halo(T, p, .30, (2.6, .9, .10), 1.2, 1.5, e)
    rayons(T, p, (1.6, .42, .05), 1.0, 4, 6, .75)
    anneau(T, p, .40, .05, (1, .36, .05), e, .9, 5, .8)
    r = np.random.default_rng(6)
    for dos in (1, 0):                                      # la couronne : le fond d'abord, puis le devant
        L = []
        for i in range(34):
            a = math.radians((i + r.uniform(-.3, .3)) * 180 / 17)
            if (math.sin(a) > 0) != bool(dos):
                continue
            q = p + np.array((math.cos(a) * .74, math.sin(a) * .74 * e))
            u = np.array((math.cos(a), math.sin(a) * e + .85)) * r.uniform(.22, .40) * (1.0 if dos else 1.15)
            v = np.array((-u[1], u[0])) * r.choice((-1, 1)) * .3
            L.append(([q - u * .12, q + u * .35 + v * .4, q + u * .7 - v * .2, q + u + v * .4], [.095, .105, .055, .004]))
        L.sort(key=lambda l: -l[0][0][1])
        feu(T, L, seed=7 + dos, ond=.07, k=1.0, halo_=.6)
    halo(T, p + (0, .02), .13, (3.4, 2.0, .5), 1.1, 1.6, .8)
    etincelles(T, 110, p, 1.1, FEU, 8, None, .5, .0065, .09, 2.6, .15)
    fini(T, "A22")


def a23():
    """Meteore : un roc en fusion tombe du ciel."""
    base()
    lave("lave", (.034, .018, .018), (1, .20, .015), .030, .085, 10, seed=5, dilue=.45, bosse=1.0)
    o = rock(17, (80, 76, 74), 20, 6, .62, .95, .03, .14, M["lave"])
    pose([o], (-10, 0, -12), (30, 12, 40))
    r = np.random.default_rng(2)
    c_ = []
    for i in range(12):
        q = rock(40 + i, tuple(r.uniform(5, 15, 3)), 12, 3, .5, .9, .02, .05, M["lave"])
        d = r.uniform(30, 100)
        c_.append(place(q, (-10 + d * .72 + r.normal() * 17, r.uniform(-15, 30), -12 + d * .72 + r.normal() * 17), tuple(r.uniform(0, 360, 3))))
    vue(56, 40)
    lumiere((1, .78, .6), 1.9, (1, .28, .04), 7, (1, .5, .1), 10, (.09, .055, .07))
    im, pt = photo([o]), photo(c_)
    T = Toile()
    c = proj([(-10, 0, -12)])[0]
    fond(T, (.008, .004, .012), (.075, .014, .022), (.62, .070, .010), c + (.25, .25), 1.1, .9, 13, (45,))
    feu(T, langues(c + (.16, .16), 45, 17, 1.9, .34, .22, 3, .10, .16), seed=4, ond=.14, k=.9, queue=.6)
    feu(T, langues(c + (.10, .10), 45, 12, 1.35, .20, .34, 8, .14, .20), seed=9, ond=.10, k=1.15, queue=.5, halo_=.3)
    sujet(T, pt, (2.4, .6, .06), (2.8, .9, .1), 1.1, .3)
    sujet(T, im, (1.6, .30, .03), (3.6, 1.4, .2), 1.15, .3)
    L = []                                                  # le front de rentree
    for s_ in (-1, 1):
        for i in range(8):
            a = math.radians(225 + s_ * (4 + i * 15))
            P = [c + np.array((math.cos(a + s_ * u), math.sin(a + s_ * u))) * (.68 + v) for u, v in ((0, 0), (.3, .02), (.62, .10), (.95, .30))]
            L.append((P, [.035, .075, .055, .004]))
    feu(T, L, seed=12, ond=.05, k=1.2, halo_=.5)
    etincelles(T, 90, c, 1.7, FEU, 7, 45, .8, .007, .12, 2.6)
    fini(T, "A23")


# ================================================================== Gorn
SARC = (.20, .85, .80)


def a30():
    """Grappin de pierre : le croc de granit au bout de sa chaine."""
    base(teal=((.050, .600, .560), dict(glow=1, lo=.45, hi=2.2)))
    roche("roc", (.180, .178, .184), .15)
    ax = spline(np.array([(2, 0, 44), (5, 0, 24), (12, 0, 4), (9, 0, -20), (-9, 0, -34), (-30, 0, -26), (-39, 0, 0), (-36, 0, 14)], float), 60)[:, (0, 2)]
    w = np.interp(np.linspace(0, 1, 60), [0, .12, .35, .55, .72, .88, 1], [7.5, 8, 12, 15.5, 13, 7.5, .2])
    n = np.gradient(ax, axis=0)
    n = np.stack([-n[:, 1], n[:, 0]], 1) / np.linalg.norm(n, axis=1)[:, None]
    H1 = np.r_[ax + n * w[:, None], (ax - n * w[:, None])[::-1]]
    barbe = [(-31, -14), (-20, -20), (-13, 0), (-24, -6)]    # contre-pointe
    dos = [[(16, 6), (34, 20), (30, 4), (20, -8)], [(17, -18), (37, -14), (28, -26), (12, -30)], [(3, -38), (13, -57), (-3, -52), (-12, -44)]]
    v = Vol((-50, -16, -60), (42, 16, 50), .62)
    d = np.minimum.reduce([poly(v, q) for q in [H1, barbe] + dos])
    e = np.minimum(11.5, np.maximum(-d, 0) * .82)
    D = np.maximum(d, np.abs(v.Y) - .8 - e)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    D = (D + (1.3 * np.abs(fbm(P / 11, 3, 4)) - .9 * fbm(P / 5, 3, 5) + 2.2 * np.clip(fbm(P / 14, 3, 8, ridged=True) - .72, 0, 1) * 4).reshape(v.n)).astype(np.float32)
    o = [v.mesh(D, M["roc"], 40000)]
    q = np.c_[ax[8:52, 0], np.zeros(44), ax[8:52, 1]]
    o.append(tu(v.onto(D, q, (0, -1, 0), -.1), [.4, 1.7, 2.2, 1.9, 1.3, .3], 8, "teal", 60))
    for i in (12, 20, 28, 36):                              # runes en travers de la veine
        a, m = q[i], np.array((n[i + 8][0], 0, n[i + 8][1]))
        S_ = v.onto(D, np.array([a - m * w[i + 8] * .55 + (0, 0, 2), a, a + m * w[i + 8] * .55 + (0, 0, 2)]), (0, -1, 0), .1)
        o.append(tu(S_, [.2, 1.0, .2], 6, "teal", 12))
    o.append(place(lathe([(8.0, -3.5), (11.5, -2), (11.8, 2), (8.0, 3.5)], 24, M["dsteel"], cap=False), (1.5, 0, 40)))
    a = np.linspace(0, 2 * PI, 30)
    o.append(tu(np.stack([2 + np.cos(a) * 7.5, 0 * a, 52 + np.sin(a) * 8.5], 1), 3.0, 10, "roc"))
    ch = chaine([(2, 0, 58), (6, 8, 78), (16, 24, 104), (30, 46, 136), (44, 70, 166)], 6.6, 2.7, "roc", 2)
    pose(o + ch, (3, 0, 2), (0, 0, 0), .92)
    pose(o + ch, (0, 0, 0), (-6, 0, 20))
    pose(o + ch, (0, -4, -3), (0, 26, 0))
    e_ = cailloux(16, (-10, 0, -14), 62, 4.5, 6, r0=.6)
    vue(56, 42)
    lumiere((1, .92, .82), 3.0, (.12, .9, .85), 8, (.25, .8, 1), 6, (.075, .10, .12))
    fe, im = photo(e_), photo(o + ch)
    T = Toile()
    fond(T, (.006, .009, .018), (.026, .046, .070), (.04, .36, .36), (-.10, -.05), 1.2, .85, 8, (50,))
    for i, (e_, w_) in enumerate(((.42, .045), (-.42, .05), (.70, .025), (-.68, .028))):
        n_ = np.array((-.70, .70)) * e_
        I, t, _ = trait([np.array((-.4, -.45)) + n_, np.array((.2, .15)) + n_, np.array((1.1, 1.05)) + n_], [.004, w_, w_ * .7], 14)
        T.ajoute(np.clip(I, 0, 1) ** 1.6 * (1 - .5 * t) * .6, (.10, .95, .85))
    halo(T, (-.18, .05), .34, (.15, 1.2, 1.1), .7, 1.6)
    sujet(T, fe, (.2, 1.5, 1.4), None, 1, .3, kg=.5)
    sujet(T, im, (.35, 2.3, 2.1), (.5, 1.7, 2.2), 1.45, .85, 1.2)
    p = proj([getV(o[0])[getV(o[0])[:, 0].argmin()]])[0]
    halo(T, p, .12, (.4, 2.2, 2.0), 1.0, 1.2)
    etincelles(T, 50, p, 1.0, SARC, 4, 40, .9, .006, .07, 2.0)
    fini(T, "A30")


def a32():
    """Secousse : le poing de granit s'abat, droit sur nous."""
    base(teal=((.050, .600, .560), dict(glow=1, lo=.45, hi=2.2)))
    roche("roc", (.190, .186, .190), .10)
    roche("terre", (.095, .084, .082))
    v = Vol((-50, -46, -34), (50, 128, 42), .95)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    g = v.new()
    for i in range(4):                                      # premieres phalanges de face, jointures saillantes, doigts replies dessous
        x, z = -25.5 + i * 17, (0, 2.5, 1.5, -2)[i]
        R = rot(0, 0, (i - 1.5) * 4)
        g.add(box((x, -17, 2 + z), (7.7, 10, 13.5), 3.4, R))
        g.add(box((x, -11, 16 + z), (7.2, 11, 6.5), 3.6, rot(-24, 0, (i - 1.5) * 4)))
        g.add(box((x, -12, -18 + z), (7.2, 11, 7), 3.2, R))
    g.add(box((-9, -27, -19), (21, 7.6, 7.4), 3.4, rot(0, -9, 8)))      # pouce par-dessus
    g.add(box((-33, -14, -11), (8.5, 15, 10), 3.6, rot(0, 0, 18)))
    g.add(box((0, 12, 3), (33.5, 20, 16.5), 5))
    g.add(box((0, 38, 5), (23, 9, 13), 3))                  # poignet, puis l'avant-bras en gros blocs
    g.add(box((0, 61, 6), (29, 14, 19), 4.5, rot(0, 5, 0)))
    g.add(box((1, 90, 7), (36, 15, 24), 4.5, rot(0, -5, 0)))
    g.add(box((0, 118, 8), (42, 14, 28), 4.5))
    D = g.D + (1.5 * np.abs(fbm(P / 15, 3, 4)) - .9 * fbm(P / 7, 3, 5) + 4 * np.clip(fbm(P / 20, 3, 8, ridged=True) - .78, 0, 1)).reshape(v.n) - .5
    r = np.random.default_rng(3)
    for i in range(16):                                     # quelques aretes ebrechees
        c = v.onto(D.astype(np.float32), [(r.uniform(-34, 34), 0, r.uniform(-20, 24))], (0, -1, 0), 0, 60)[0]
        D = np.maximum(D, -(np.linalg.norm((P - c - (0, -2.6, 0)) * (1, .8, 1.4), axis=1) - r.uniform(2.4, 4.2)).reshape(v.n))
    o = [v.mesh(D.astype(np.float32), M["roc"], 60000)]
    for i in range(3):
        o.append(H.blob((-17 + i * 17, -13, 2), (1.5, 9, 19), "teal", sub=3))
    for y, w, h in ((47.5, 23, 14), (76, 30, 20), (104, 37, 25)):
        o.append(H.blob((0, y, 6), (w, 2.6, h), "teal", sub=4))
    for i in range(4):                                      # cristaux sur les jointures et l'avant-bras
        x = -25.5 + i * 17
        o.append(cristal((x, -16, 19), 3.8, 15 + (i in (1, 2)) * 5, (38, (i - 1.5) * 12, 0), 5, "teal"))
    for c, l, a in (((-20, 62, 22), 23, (14, -30, 0)), ((20, 64, 22), 26, (10, 30, 0)), ((-26, 90, 28), 28, (6, -34, 0)), ((26, 92, 28), 30, (4, 34, 0))):
        o.append(cristal(c, l * .30, l, a, 5, "teal"))
    TR = (((0, 0, 0), (34, 0, 0), 1), ((0, 0, 0), (0, 0, -20), 1), ((-6, 0, 22), (0, 14, 0), .92))
    for l, q, s in TR:
        pose(o, l, q, s)
    s = sol(14, "terre", R=(44, 66, 94, 128), N=(13, 17, 22, 27), h=16, leve=40, creux=6)
    s = [q for q in s if not (getV(q).mean(0)[1] < -30 and abs(getV(q).mean(0)[0] + 6) < 38)]
    e = cailloux(26, (0, -6, 34), 88, 5.5, 9, "terre", ouv=200, d0=90, r0=.6)
    vue(63, 46, 10, 0, (0, 0, 36))
    lumiere((1, .92, .82), 3.2, (.12, .95, .88), 8, (.2, .8, 1), 8, (.070, .090, .110))
    point((-6, -40, -4), (.08, .9, .82), 90, 5)
    point((0, 60, 0), (.08, .9, .82), 300, 8)
    fs, im = photo(s + e), photo(o)
    T = Toile()
    p = proj([(-6, -22, 0)])[0]
    fond(T, (.006, .009, .018), (.030, .050, .072), (.05, .38, .38), p + (0, .2), 1.15, .9, 6, "rayons")
    rayons(T, p, (.22, 1.4, 1.25), 1.1, 4, 4.5, 1.3)
    fumee(T, np.exp(-((Y - p[1] - .20) / .30) ** 2) * sstep(.20, .7, np.abs(X)), (.020, .030, .042), (.22, .28, .30), 5, 2.4, (-.3, 1), .9)
    sujet(T, fs, (.2, 1.5, 1.35), (.2, 1.3, 1.4), 1.1, .45, kg=.6, kd=.6)
    for R, k in ((.98, .8), (.68, 1.0)):
        anneau(T, p, R, .05, SARC, .26, k, 5, .8)
    halo(T, p, .62, (.25, 1.8, 1.6), .9, 1.4, .30)
    sujet(T, im, (.4, 2.3, 2.1), (.5, 1.9, 2.4), 1.5, .85, 1.1)
    halo(T, p + (0, -.10), .46, (.35, 2.2, 1.9), .8, 1.6, .16)
    etincelles(T, 46, p, 1.2, SARC, 4, 90, .9, .006, .06, 1.9)
    fini(T, "A32")


def a33():
    """Seisme : la terre s'ouvre, les aiguilles de roche jaillissent."""
    base(teal=((.040, .720, .620), dict(glow=1, lo=.45, hi=2.0)))
    roche("roc", (.120, .125, .140), .35)
    gemme("eau", (.004, .10, .11), (.03, .75, .65), (.45, 1, .92), 2.2)
    r = np.random.default_rng(5)
    o, k_ = [], []
    for s in (-1, 1):                                       # aiguilles penchees vers l'exterieur, plus hautes au fond
        for i in range(7):
            y = -44 + i * 22
            h = 54 + i * 9 + r.uniform(-10, 14)
            q = rock(60 + i + (s > 0) * 20, (26 + r.uniform(-4, 7), 24, h * 1.7), 16, 5, .52, .92, .015, .03, M["roc"])
            P = getV(q)                                     # effile vers le haut
            t = np.clip((P[:, 2] + h * .85) / (h * 1.7), 0, 1)
            P[:, :2] *= (1 - .86 * t ** 1.25)[:, None]
            setV(q, P)
            o.append(place(q, (s * (25 + i * 1.8 + r.uniform(-3, 5)), y, h * .30), (r.normal() * 6, s * (20 + r.uniform(-5, 12)), r.uniform(0, 90))))
            if i % 2 == 0:
                k_.append(cristal((s * (15 + i * 1.2), y - 9, 0), 4.6, 27 + i * 3, (0, s * 24, 0), 6, "eau"))
    P = [(r.normal() * 4 * (abs(y) < 100), y, 1.5) for y in np.linspace(-90, 150, 16)]
    f = tu(P, [15, 13, 10, 7, 5], 8, "teal", 60)
    place(f, (0, 0, -1), (0, 0, 0), (1, 1, .12))
    s_ = sol(25, R=(30, 58, 90), N=(10, 14, 18), h=16, leve=10, creux=2)
    s_ = [q for q in s_ if abs(getV(q).mean(0)[0]) > 15]
    e = cailloux(18, (0, 0, 60), 70, 5.5, 13, ouv=180, d0=90, r0=.4)
    vue(68, 58, 15, 0, (0, 0, 38))
    lumiere((1, .92, .82), 2.0, (.10, 1, .85), 7, (.2, .85, 1), 7, (.07, .10, .115))
    for y, k in ((-50, 90), (-10, 190), (40, 300), (100, 420)):
        point((0, y, 8), (.08, .95, .80), k, 6)
    im = photo(o + k_ + [f] + s_ + e)
    T = Toile()
    p = proj([(0, 100, 0)])[0]
    fond(T, (.006, .013, .016), (.026, .080, .080), (.10, .72, .62), p, 1.3, .8, 7, "rayons")
    I, t, _ = trait([p + (0, -.1), p + (.02, .5), p + (-.02, 1.5)], [.13, .20, .30], 10, bruit(X * 3, Y * 1.0, 3, 4) * .10)
    T.ajoute(np.clip(I, 0, 1) ** 1.2 * (1 - .45 * t) * 1.7, (.28, 1.7, 1.45))
    rayons(T, p, (.30, 1.7, 1.45), 1.0, 3, 5, 1.0)
    sujet(T, im, (.35, 2.1, 1.8), (.35, 1.9, 1.9), 1.25, .5, 1.2)
    halo(T, p, .30, (.4, 2.4, 2.0), .8, 1.4)
    etincelles(T, 60, p + (0, -.2), 1.3, (.25, 1, .88), 4, 90, .6, .006, .08, 2.4)
    fini(T, "A33")


# ================================================================== Vesper
VIOLET = (.70, .25, 1.0)


def mats_vesper(**k):
    base(glow=((.620, .160, 1.0), dict(glow=1)), **k)
    mk("dleather", (.036, .028, .040), .56, lo=.34, hi=2.6, edge=1.7, scale=.07, ao=10, cavity=.9)
    mk("leather", (.070, .034, .060), .60, lo=.34, hi=2.2, edge=1.5, scale=.07, ao=10, cavity=.9)
    mk("silver", (.300, .310, .370), .32, 1.0, lo=.30, hi=2.2, edge=1.6, cool=.1, ao=8, scale=.10, cavity=.9)
    mk("steel", (.230, .235, .300), .30, .85, lo=.35, hi=2.0, edge=2.0, scale=.09, ao=8, bump=.15, bump_scale=.5, cavity=.9)


def a40():
    """Eventail de lames : trois dagues jetees ensemble."""
    mats_vesper()
    L = []
    for i, a in enumerate((-34, 4, 42)):
        o = arme_()
        pose(o, (0, 0, 0), (0, 0, 90 if i < 2 else 90), 1.22)
        pose(o, (0, -4 * i, 16), (-8, 0, 0))
        L.append(pose(o, (-20, 6 - i * 7, -36), (0, a + 8, 0), .94))
    vue(50, 34)
    lumiere((.95, .92, 1), 2.8, (.62, .18, 1), 9, (.9, .35, 1), 7, (.085, .075, .13))
    im = [photo(o) for o in L]
    T = Toile()
    c = np.array((-.40, -.68))
    fond(T, (.007, .004, .014), (.060, .020, .11), (.34, .07, .62), c + (.25, .5), 1.1, .9, 7, "rayons")
    rayons(T, c, (.80, .22, 1.5), .8, 3, 4.5, 1.6)
    for R, k in ((1.55, .9), (1.18, .8)):
        arc(T, c, R, 145, 20, .32, VIOLET, 1, 0, int(R * 9), k, .9, .6)
    for i, q in enumerate(im):
        P = np.concatenate([getV(x) for x in L[i]])
        t = proj([P[np.argmax((P - P.mean(0)) @ (P[np.argmax(P[:, 2])] - P.mean(0)))]])[0]
        I, u, _ = trait([c + (t - c) * -.4, c + (t - c) * .4, t], [.02, .15, .02], 12)
        T.ajoute(np.clip(I, 0, 1) ** 1.6 * .8, (.55, .14, 1.1))
        sujet(T, q, (1.7, .55, 2.8), (2.0, .8, 2.9), 1.3, .85)
        halo(T, t, .10, (1.5, .7, 2.4), 1.0, 1.2)
    etincelles(T, 60, c, 1.9, VIOLET, 3, 60, .7, .006, .09, 2.4)
    fini(T, "A40")


def a43():
    """Execution : la dague traverse le crane."""
    mats_vesper()
    mk("glow", (1.0, .07, .34), .3, emis=1, edge=.8, cavity=.15, ao=4, cool=0, lo=.7, hi=1.8)
    mk("bone", (.360, .285, .205), .60, lo=.20, hi=2.0, edge=1.8, cavity=1.0, ao=11, scale=.06, bump=.9, bump_scale=.45)
    c = crane_hd("bone", 2.95, .5)
    y = [H.blob((s * 9.2, -18.4, -2.0), (3.6, 3.0, 3.2), "glow", sub=3) for s in (1, -1)]
    for q in y:
        setV(q, getV(q) * .952)
    pose([c] + y, (-9, 0, -6), (6, -7, -24))
    d = arme_()
    pose(d, (0, 0, 0), (0, 0, 90), 1.30)
    pose(d, (0, 0, 66), (0, 180, 0))
    pose(d, (-2, -3, 1), (8, 26, 0))
    vue(57, 34, 2, 0, (0, 0, 3))
    lumiere((1, .93, .88), 2.8, (1, .06, .40), 9, (.65, .16, 1), 7, (.075, .055, .10))
    for q in y:
        point(tuple(getV(q).mean(0) + (0, -7, 0)), (1, .05, .30), 26, 2)
    im, id_ = photo([c] + y), photo(d)
    T = Toile()
    f = proj([(7, -4, 28)])[0]
    fond(T, (.010, .003, .014), (.060, .010, .055), (.60, .025, .20), f, 1.15, .85, 4, "rayons")
    rayons(T, f, (1.6, .10, .55), .9, 6, 5, 1.2)
    arc(T, (.05, .02), .98, 215, 62, .34, (1, .08, .40), .85, 20, 3, .7, 1, .75)
    sujet(T, id_, (2.4, .25, .95), (1.8, .5, 2.6), 1.6, .8)
    sujet(T, im, (2.6, .14, .80), (1.6, .35, 2.4), 1.35, .8, 1.3)
    for q in y:
        p = proj([getV(q).mean(0) + (0, -5, 0)])[0]
        halo(T, p, .09, (3.0, .25, .9), 1.1, 1.3)
    halo(T, f, .13, (2.6, .35, 1.0), 1.1, 1.2)
    for i in range(5):                                      # fissures de lumiere
        a = math.radians((200, 250, 300, 335, 170)[i])
        foudre(T, f, f + np.array((math.cos(a), math.sin(a))) * (.22, .32, .30, .26, .22)[i], (1, .12, .42), .0065, 20 + i, 1, .20, .45, (1, .6, .8))
    etincelles(T, 70, f, 1.2, (1, .12, .42), 5, None, .6, .006, .08, 2.0)
    fini(T, "A43")


# ================================================================== Elwen
LUNE = (.45, .75, 1.0)


def mats_elwen(**k):
    base(moon=((.300, .640, 1.0), dict(glow=1)), blue=((.035, .075, .200), dict(rough=.4, lo=.4, hi=2.4)), night=((.020, .035, .085), dict(cloth=1)), **k)
    mk("silver", (.420, .460, .560), .26, 1.0, lo=.35, hi=1.8, edge=1.6, cool=.1, ao=8, scale=.10, cavity=.9)


def a50():
    """Eclat lunaire : un croissant de cristal file comme une comete."""
    mats_elwen()
    gemme("lune", (.015, .06, .26), (.14, .42, 1.0), (.78, .93, 1), 1.9, .05)
    o = []
    A = np.linspace(-2.25, 2.25, 15)                        # croissant a pans, en huit facettes par troncon
    P = [(math.sin(a) * 27, 0, -math.cos(a) * 27) for a in A]
    q = tube(P, [max(.1, 12.5 * math.cos(a / 2.25 * PI / 2) ** .85) for a in A], 6, M["lune"])
    q.data.polygons.foreach_set("use_smooth", [False] * len(q.data.polygons))
    r = np.random.default_rng(3)
    V = getV(q)
    setV(q, V * (1, .72, 1) + (fbm(V / 11, 2, 5) * 1.6)[:, None])
    o.append(q)
    for i, a in enumerate((-1.5, -.9, -.35, .3, .85, 1.4)):
        p = np.array((math.sin(a) * 36, 0, -math.cos(a) * 36))
        o.append(cristal(tuple(p * .92), 3.8 - abs(a) * .6, 17 - abs(a) * 4, (0, math.degrees(math.atan2(p[0], p[2])), 0), 5, "lune"))
    for i in range(12):
        s = r.uniform(3, 8)
        a = r.uniform(0, 2 * PI)
        o.append(cristal((r.normal() * 20 - 8, r.uniform(-12, 10), 26 + r.uniform(0, 34)), s * .34, s * 1.9, tuple(r.uniform(-60, 60, 3)), s * .7, "lune"))
    pose(o, (12, 0, -14), (0, 0, 0), .98)
    c0 = np.array((12, 0, -14.))
    pose(o, (0, 0, 0), (14, 45, 0))
    pose(o, (13, 0, 2), (0, 0, 0))
    vue(56, 38)
    lumiere((.92, .96, 1), 2.6, (.30, .60, 1), 9, (.55, .85, 1), 8, (.07, .10, .19))
    im = photo(o)
    T = Toile()
    ys, xs = np.nonzero(im.a > .5)
    c = np.array((.22, -.20))
    fond(T, (.004, .008, .024), (.022, .060, .170), (.10, .34, .85), c, 1.0, .85, 6, (135,))
    PAL = teinte((.32, .66, 1))
    for i, (e, w, l) in enumerate(((0, .30, 1.7), (.22, .15, 1.4), (-.22, .15, 1.45), (.36, .06, 1.1), (-.36, .06, 1.2))):
        n = np.array((.7, .7)) * e
        I, t, s = trait([c + (-.20, .20) + n * .9, c + np.array((-.5, .5)) * l * .7 + n * .7, c + np.array((-.8, .8)) * l + n * .2], [w * .55, w, w * .15], 18, bruit(X * 3, Y * 3, 3, i) * .05)
        st = np.clip(.55 + bruit(s * 5, t * 3, 3, 10 + i) * 1.4, 0, 1)
        T.ajoute(rampe(np.clip(I, 0, 1) ** .8 * (1 - .7 * t) * st, PAL) * sstep(0, .35, I)[..., None] * .85)
    halo(T, c, .50, (.25, .7, 1.6), .45)
    sujet(T, im, (.7, 1.6, 3.0), (1.0, 2.0, 3.2), 1.15, .75, 1.3)
    halo(T, c + (.30, -.30), .30, (.8, 1.5, 2.2), .55, 1.3)
    etincelles(T, 80, c, 1.6, LUNE, 4, 135, .7, .006, .08, 2.4)
    fini(T, "A50")


def petale(L, w, creux, c0, c1, c2, n=16, m=11):
    V, C = [], []
    for i in range(n):
        u = i / (n - 1)
        q = w * (math.sin(PI * min(1, u * .78 + .10)) ** .8) * (1 - u ** 5) + .02
        for k in range(m):
            s = k / (m - 1) * 2 - 1
            nerv = .035 * math.cos(s * PI * 4) * math.sin(PI * u)
            V.append((s * q, -creux * L * (u ** 2) * .9 + (1 - s * s) * -w * .34 * math.sin(PI * min(1, u + .12)) * -1 + nerv * L * .3, L * (u - .10 * creux * u * u)))
            t = u ** 1.15
            c = np.array(c0) * (1 - t) + np.array(c1) * t if t < .75 else np.array(c1) + (np.array(c2) - c1) * (t - .75) * 4
            c = c * (1 - .28 * abs(math.sin(s * PI * 3)) * (1 - t)) * (1 - .30 * abs(s) ** 4)
            C.append((*np.clip(c, 0, 1), .10 + .75 * (1 - u) ** 2 + .18 * u ** 3))
    F = [(i * m + k, i * m + k + 1, i * m + m + k + 1, i * m + m + k) for i in range(n - 1) for k in range(m - 1)]
    o = mesh("petale", V, F, M["nacre"])
    set_col(o, "peint", np.array(C, np.float32))
    apply_mod(o, "SOLIDIFY", thickness=1.1, offset=0)
    apply_mod(o, "SUBSURF", levels=1, render_levels=1)
    return o


def a51():
    """Benediction : le lotus de lune s'ouvre et repand sa lumiere."""
    mats_elwen()
    nacre("nacre", .55)
    o = []
    r = np.random.default_rng(2)
    a, b, c_ = (.02, .42, .22), (.36, .82, .62), (.92, 1.0, .96)
    for n, L, w, inc, ph in ((9, 46, 14, 74, 0), (8, 42, 13, 52, .35), (7, 36, 11.5, 30, .1), (5, 28, 9, 12, .4)):
        for i in range(n):
            q = petale(L * r.uniform(.94, 1.06), w, .35 + r.uniform(-.08, .08), a, b, c_)
            place(q, (0, -3.5, 0), (inc + r.normal() * 4, 0, 0))
            o.append(place(q, (0, 0, 0), (0, r.normal() * 3, math.degrees(ph + i * 2 * PI / n))))
    M["pollen"] = None
    mk("pollen", (.75, 1.0, .55), .3, emis=1, lo=.8, hi=1.3, edge=.5, cavity=.2, ao=3)
    o.append(H.blob((0, 0, 6), (5.6, 5.6, 6.5), "pollen", sub=3))
    for i in range(16):
        u = i * 2.4
        o.append(tu([(math.cos(u) * 3, math.sin(u) * 3, 6), (math.cos(u) * 7, math.sin(u) * 7, 15), (math.cos(u) * 9, math.sin(u) * 9, 20)], [.45, .4, .9], 6, "pollen"))
    pose(o, (0, 0, -19), (0, 0, 12), 1.12)
    vue(52, 34, 24, 0, (0, 0, 2))
    lumiere((1, 1, .94), 2.0, (.30, 1, .62), 7, (.45, .85, 1), 7, (.07, .13, .13))
    point((0, 0, 8), (.45, 1, .55), 60, 5)
    im = photo(o)
    T = Toile()
    c = proj([(0, 0, -6)])[0]
    fond(T, (.004, .014, .020), (.018, .085, .085), (.09, .55, .34), c + (0, .15), 1.1, .85, 9, "spirale", .7)
    I, t, _ = trait([c, c + (0, .7), c + (0, 1.6)], [.18, .34, .62], 8)
    T.ajoute(np.clip(I, 0, 1) * (1 - .75 * t) * (.7 + .8 * np.clip(.5 + bruit(X * 7, Y * .6, 3, 4), 0, 1)) * .9, (.30, 1.3, .75))
    rayons(T, c + (0, .1), (.28, 1.2, .72), .7, 3, 5, 1.1)
    anneau(T, c + (0, -.08), .94, .05, (.35, 1, .65), .36, .9, 4, .5)
    sujet(T, im, (.6, 2.2, 1.4), (.7, 2.0, 2.0), 1.15, .7)
    halo(T, c + (0, .20), .20, (1.0, 2.4, 1.1), .8, 1.3)
    r = np.random.default_rng(8)
    for i in range(16):                                     # lucioles qui montent
        p = c + (r.normal() * .42, r.uniform(-.1, 1.4))
        halo(T, p, r.uniform(.010, .024), (1.2, 3.0, 1.7), 1.6, 1.6)
        halo(T, p, .07, (.3, 1.2, .6), .5, 1.2)
    etincelles(T, 40, c, 1.5, (.4, 1, .62), 5, 90, .5, .005, .05, 2.2)
    fini(T, "A51")


def racine(pts, r0, r1, seed, mat="silver", n=70, tors=3.0):
    """Racine noueuse : cotes torsadees, noeuds."""
    P = spline(np.asarray(pts, float), n)
    t = np.linspace(0, 1, n)
    R = (r0 + (r1 - r0) * t ** .85) * (1 + .16 * np.sin(t * 17 + seed) + .10 * np.sin(t * 41 + seed * 2))
    R[-1] = .05
    o = tube(P, R, 22, M[mat])
    V, N = getV(o), getN(o)
    m = 23
    k = np.arange(len(V))
    i, a = np.minimum(k // m, n - 1), (k % m) / 22 * 2 * PI
    f = np.where(k < n * m, .24 * np.sin(a * 5 + t[i] * tors * 2 * PI) + .12 * np.sin(a * 9 - t[i] * 11), 0)
    setV(o, V + N * (f * R[i])[:, None])
    return o


def a52():
    """Racines d'argent : une griffe de racines se referme."""
    mats_elwen()
    mk("silver", (.300, .330, .420), .34, .9, lo=.30, hi=2.1, edge=1.8, cool=.1, ao=12, scale=.05, cavity=.95, bump=.5, bump_scale=.5, streak=(1, 1, .3), genre=None)
    roche("roc", (.070, .078, .100))
    r = np.random.default_rng(12)
    o = []
    for i, (a, h, e) in enumerate(((196, 84, 1.0), (344, 88, 1.0), (152, 100, .95), (28, 104, .95), (112, 112, .8), (68, 114, .8), (232, 46, .62), (308, 44, .62))):      # le centre reste ouvert devant
        a = math.radians(a)
        R = 1.0 if i < 6 else .92
        q = lambda k, z, t: (math.cos(a + t) * k * 1.12 * R, math.sin(a + t) * k * .9 * R, z)
        s = 1 if math.cos(a) > 0 else -1
        p = [q(22, -14, 0), q(38, 5, 0), q(52, h * .34, 0), q(51, h * .64, s * .10), q(36, h * .90, s * .24), q(14, h, s * .30), q(5, h * .84, s * .2)] if i < 6 else [q(40, -12, 0), q(52, 4, 0), q(58, h * .5, 0), q(48, h * .95, 0), q(34, h * .92, 0), q(28, h * .7, 0)]
        o.append(racine(p, 11.5 * e, 1.0, i * 3, n=90, tors=2.2))
        for k in range(2 if i < 6 else 0):                  # epines
            u = (.40, .62)[k]
            w = spline(np.array(p, float), 50)[int(u * 49)]
            d = np.array((w[0], w[1], 0)) / (np.hypot(w[0], w[1]) + 1e-6) * r.uniform(12, 18)
            o.append(racine([w, w + d * .5 + (0, 0, 3), w + d + (0, 0, 11), w + d * 1.0 + (0, 0, 20)], 3.6, .2, i * 5 + k, n=34))
    s_ = sol(31, R=(30, 52, 78, 108), N=(10, 13, 17, 21), h=14, leve=34, creux=2)
    pose(s_, (0, 0, -4))
    vue(66, 44, 9, 0, (0, 0, 46))
    lumiere((1, .96, .90), 3.2, (.25, .55, 1), 9, (.55, .85, 1), 7, (.070, .090, .16))
    point((0, 0, 46), (.25, .60, 1), 260, 7)
    P = [getV(q).mean(0)[1] for q in o]
    arr, av = [q for q, y in zip(o, P) if y > 8], [q for q, y in zip(o, P) if y <= 8]
    ia, im, fs = photo(arr), photo(av), photo(s_)
    T = Toile()
    p, c = proj([(0, 0, 0)])[0], proj([(0, 0, 48)])[0]
    fond(T, (.004, .006, .022), (.026, .036, .120), (.10, .30, .80), c, 1.1, .8, 5, "spirale", .9)
    rayons(T, c, (.4, .9, 1.9), 1.0, 3, 5, 1.0)
    sujet(T, ia, (.3, .8, 1.8), (.3, .8, 1.8), .8, .5, 1.1)
    sujet(T, fs, (.3, .8, 1.8), (.3, .8, 1.6), 1.0, .3, kg=.6, kd=.6)
    halo(T, c, .38, (.35, .95, 2.0), 1.1, 1.5)              # la proie de lumiere au centre
    halo(T, c, .12, (1.8, 2.4, 3.0), 1.6, 1.6)
    anneau(T, p, .70, .04, LUNE, .24, .7, 5, .6)
    sujet(T, im, (.8, 1.7, 3.0), (1.1, 2.0, 3.0), 1.4, .85, 1.2)
    etincelles(T, 60, c, 1.2, LUNE, 3, None, .8, .0055, .05, 2.0, .3)
    fini(T, "A52")


def a53():
    """Clair de lune : l'astre plein dans son berceau d'argent, la clarte tombe en nappes."""
    mats_elwen()
    M["astre"] = paint("astre_pierre", (.12, .17, .30), (.36, .46, .64), (.78, .85, .98), .030, .85, edge=.7, cavity=.8, ao=10, bump=.6, bump_scale=.15, emis=.05, genre=None)
    o = ico(6, M["astre"])
    P = getV(o)
    r = np.random.default_rng(7)
    h = fbm(P * 2.2, 5, 3) * .035
    for i in range(70):
        c = r.normal(size=3)
        c /= np.linalg.norm(c)
        q = r.uniform(.05, .30) * (1 if i < 12 else .45)
        d = np.arccos(np.clip(P @ c, -1, 1)) / q
        h = h + q * .16 * (np.where(d < 1, (d * d - 1) * .8, 0) + .38 * np.exp(-((d - 1.05) / .16) ** 2))
    setV(o, P * (1 + h)[:, None] * 29)
    pose([o], (0, 0, 14), (10, 20, 0))
    an = [croissant((0, 0, 0), 40, 6.8, "silver", 1.6, 60), croissant((0, -3.0, .5), 38.5, 1.3, "gold", 1.6, 60)]
    for i in range(9):                                      # rayons d'argent sur le berceau
        a = -1.6 + i * .4
        p, d = np.array((math.sin(a) * 45, 0, -math.cos(a) * 45)), np.array((math.sin(a), 0, -math.cos(a)))
        an.append(tu([p, p + d * 4, p + d * (15 - 5 * abs(a))], [2.4, 2.0, .06], 5, "silver", lisse=False))
        an.append(H.blob(tuple(p - d * 5 + (0, -5.2, 0)), (1.7, 1.2, 1.7), "moon", sub=2))
    pose(an, (0, 0, 14), (0, -24, 0))
    vue(56, 32)
    lumiere((.96, .97, 1), 3.4, (.35, .65, 1), 6, (.45, .75, 1), 7, (.045, .070, .15), dc=(-.60, -.55, .60))
    im, ia = photo([o]), photo(an)
    T = Toile()
    c = proj([(0, 0, 14)])[0]
    fond(T, (.003, .004, .020), (.022, .032, .130), (.12, .30, .85), c, 1.2, .9, 8, "spirale", .9)
    r = np.random.default_rng(3)
    for i in range(50):
        halo(T, r.uniform(-1, 1, 2), r.uniform(.004, .010), (1.0, 1.5, 2.2), r.uniform(.4, 1.6), 1.5)
    rayons(T, c, (.55, 1.0, 1.9), .9, 5, 5, 1.2)
    q = np.hypot(X - c[0], Y - c[1])
    T.ajoute(np.exp(-np.maximum(q - .52, 0) / .10) * .75, (.45, .95, 2.0))
    for i in range(7):                                      # nappes de clarte
        x = -.72 + i * .24 + r.normal() * .03
        I, t, _ = trait([(c[0] + x * .5, c[1] - .30), (c[0] + x * .95, -.45), (c[0] + x * 1.4, -1.2)], [.03, .08, .13], 8)
        T.ajoute(np.clip(I, 0, 1) ** 1.2 * sstep(0, .3, t) * .5, (.35, .85, 1.9))
    sujet(T, im, (.9, 1.7, 3.0), (.6, 1.3, 2.6), 1.7, .2, .8)
    fumee(T, sstep(-.42, -.95, Y + .10 * bruit(X * 2, Y * 2, 3, 4)) * .9, (.010, .016, .065), (.20, .33, .75), 11, 2.0, (.0, 1), .95, .8)
    sujet(T, ia, (.8, 1.6, 2.8), (.9, 1.7, 2.8), 1.5, .85)
    etincelles(T, 50, c, 1.3, LUNE, 6, -90, .8, .0055, .05, 2.0, .5)
    fini(T, "A53")


# ================================================================== Bustes : les champions eux-memes
def _champion(i):
    vecu.prepare(i)
    if i == 0:
        o, T = K.champion0()
    else:
        o, T = getattr(C5, "champion%d" % i)()
    vecu.raconte(i, o, T)
    return o + T


def incline(obs, pivot, r):
    for o in obs:
        setV(o, (getV(o) - pivot) @ rot(*r).T + pivot)
    return obs


def a02():
    """Charge : Kaldor fonce, l'epaule en avant."""
    im = cliche("ic02", .60, .45, 1.55, 1.15)
    T = Toile()
    fond(T, (.012, .005, .008), (.12, .026, .014), (.80, .16, .014), (.25, .1), 1.1, .9, 5, (14,))
    f = (-.55, .05)
    L = []
    r = np.random.default_rng(4)
    for i in range(15):
        y = r.uniform(-.95, .95)
        L.append(([(.1, y * .8), (.5, y * .9 + r.normal() * .04), (.95, y + r.normal() * .06), (1.5, y * 1.1)], [.05, .15, .12, .02]))
    feu(T, L, seed=5, ond=.10, k=.8, queue=.3)
    for i in range(26):
        y = r.uniform(-1, 1)
        I, t, _ = trait([(-1.1, y * .7), (0, y * .85), (1.2, y)], [.002, .010 * r.uniform(.5, 1.6), .003], 6)
        T.ajoute(np.clip(I, 0, 1) * .8, (1.8, .75, .15))
    sujet(T, im, (2.8, .85, .12), (3.0, 1.1, .20), 1.25, .8, 1.1)
    arc(T, (.32, .02), 1.12, 118, 205, .22, FEU, 1, 0, 3, .9, 1.2, .75)
    arc(T, (.32, .02), 1.12, 262, 205, .22, FEU, 1, 0, 6, .9, 1.2, .75)
    etincelles(T, 70, (-.6, 0), 1.7, FEU, 5, 5, .6, .006, .12, 2.5)
    fini(T, "A02")


def a31():
    """Peau de granit : le visage de pierre de Gorn, veines de cristal ardentes."""
    im = cliche("ic31", .54, .42, 1.35, 1.1)
    T = Toile()
    c = np.array((0, .05))
    fond(T, (.012, .009, .010), (.070, .048, .026), (.52, .28, .05), c, 1.2, .95, 4, "rayons")
    rayons(T, c, (1.4, .85, .22), 1.0, 5, 4.5, 1.3)
    anneau(T, c, .97, .07, (1, .72, .25), 1, .8, 4, .7)
    sujet(T, im, (2.2, 1.4, .40), (2.2, 1.5, .55), 1.15, .85, 1.1)
    etincelles(T, 44, c, 1.2, (1, .75, .30), 4, None, .5, .0055, .05, 2.0, .6)
    fini(T, "A31")


def a41():
    """Voile d'ombre : deux yeux jaunes dans la fumee, le reste s'efface."""
    im = cliche("ic41", .48, .42, 1.45, .75)
    yeux = [np.array((-.217, .10)), np.array((.215, .10))]
    T = Toile()
    fond(T, (.005, .003, .014), (.040, .014, .090), (.34, .06, .72), (0, .25), 1.2, .95, 3, "spirale", 1.2)
    for i, (k, dx, dy) in enumerate(((1.16, -.24, .02), (1.16, .24, .02))):      # la forme se dedouble
        A = transforme(im, k, dx, dy)
        A.C = A.C * 0 + np.array((.035, .008, .080))
        sujet(T, A, (1.2, .28, 2.2), (1.2, .28, 2.2), 1, 0, 0, o=.5)
    sujet(T, im, (1.6, .40, 2.8), (1.8, .60, 2.9), 1.25, .8, 1.2)
    for q in yeux:                                          # le regard
        halo(T, q, .045, (3.0, 2.0, .5), 1.0, 1.5, .55)
        halo(T, q, .17, (1.1, .25, 1.7), .8, 1.2, .5)
        I, u_, _ = trait([q, q + (.16 * np.sign(q[0]), .055), q + (.34 * np.sign(q[0]), .16)], [.016, .012, .002], 8)
        T.ajoute(np.clip(I, 0, 1) * (1 - u_) * 1.2, (1.4, .7, 1.5))
    m = np.clip(sstep(-.25, -.95, Y + .12 * bruit(X * 1.5, Y * 1.5, 3, 2)) + sstep(.60, 1.05, np.abs(X)) * .85, 0, 1)
    fumee(T, m, (.010, .003, .026), (.36, .09, .75), 6, 2.4, (0, 1), .92)
    etincelles(T, 40, (0, -.5), 1.4, VIOLET, 4, 90, .8, .0055, .05, 1.8)
    fini(T, "A41")


def a42():
    """Pas de l'ombre : la silhouette fond sur nous, laissant ses echos."""
    im = cliche("ic42", .66, .50, 1.22, 1.05)
    T = Toile()
    f = np.array((-.75, .72))
    fond(T, (.005, .003, .014), (.040, .013, .090), (.42, .08, .90), f + (.4, -.3), 1.3, .9, 6, (-42,))
    rayons(T, f, (.9, .22, 1.7), 1.2, 5, 5, 1.6)
    for i, (k, u) in enumerate(((.58, .80), (.76, .42))):   # deux echos d'ombre pleine, sans trait
        A = transforme(im, k, f[0] * u, f[1] * u)
        A.a = flou(A.a, 3 - i)
        A.C = A.C * 0 + np.array((.115, .022, .27)) * (.8 - .35 * i)
        sujet(T, A, None, None, 1, .30, 0, o=.72)
    for i, (e, w) in enumerate(((.30, .030), (-.34, .034), (.62, .018), (-.62, .018))):
        n = np.array((.68, .73)) * e
        I, t, _ = trait([f + n * .5, n * 1.1, np.array((1.0, -.9)) + n * 1.6], [.003, w, w * 1.2], 12)
        T.ajoute(np.clip(I, 0, 1) ** 1.4 * sstep(0, .4, t) * .8, (.60, .14, 1.4))
    m = np.clip(sstep(.15, -.9, Y) * sstep(.1, -.9, X) + sstep(-.45, -1.0, Y), 0, 1)
    fumee(T, m, (.008, .003, .022), (.24, .055, .52), 9, 2.0, (-.4, 1), .85, .7)
    sujet(T, im, (2.4, .65, 3.6), (1.8, .5, 3.0), 1.7, .9, 1.2)
    for q in (np.array((-.046, .251)), np.array((.154, .281))):
        halo(T, q, .045, (2.8, 1.2, 3.4), 1.5, 1.4, .7)
        halo(T, q, .13, (1.0, .2, 1.9), .7, 1.2, .7)
    fumee(T, sstep(-.62, -1.05, Y + .10 * bruit(X * 1.5, Y * 1.5, 3, 2)), (.008, .003, .022), (.26, .06, .56), 12, 2.0, (-.4, 1), .9, .7)
    etincelles(T, 24, f, 1.2, VIOLET, 4, -44, .6, .006, .10, 1.8)
    fini(T, "A42")


# ================================================================== Objets
def fond_objet(T, c, seed=0, k=1.0, foyer=(0, .05), r=.75):
    """Fond sobre : la teinte de l'objet, tres assombrie, un foyer doux derriere, une ombre en bas."""
    c = np.asarray(c, float) / max(c)
    g = c.mean()
    m = g + (c - g) * .85
    fond(T, tuple(m * .010 + .003), tuple(m * .060 + .006), tuple(m * .26 * k), foyer, 1.0, r, seed, "vague", brosse=7)
    T.C *= (1 - .55 * sstep(.1, -1.1, Y))[..., None]


def i00():
    """Potion de vie."""
    base()
    gemme("sang", (.16, .000, .006), (.85, .012, .020), (1, .22, .10), 1.5, .045, .10, .5)
    verre("verre")
    o = []
    pr = [(.01, -33), (13, -32.5), (22, -28), (28.5, -18), (30.5, -7), (28.5, 4), (22, 13.5), (13, 19), (9.2, 24), (8.4, 34), (8.8, 39), (12.4, 41), (12.6, 44.5), (9.4, 46)]
    o.append(lathe(pr, 64, M["verre"], cap=False))
    li = [(.01, -31.5), (12.5, -31), (21, -26.8), (27, -17.5), (28.9, -7), (27.6, 1.5), (26.2, 4.2), (24.8, 4.9), (.01, 4.9)]
    l = lathe(li, 64, M["sang"])
    P = getV(l)
    P[:, 2] += np.where(P[:, 2] > 1, P[:, 0] * .10 + np.sin(P[:, 0] * .35) * .5, 0)
    setV(l, P)
    o.append(l)
    for i, (x, z, r) in enumerate(((-11, -12, 2.8), (6, -20, 1.9), (-3, -3, 2.2), (12, -8, 1.5), (-15, -2, 1.4), (3, -11, 1.2), (-6, -22, 1.3))):
        o.append(H.blob((x, -math.sqrt(max(4, 27.5 ** 2 - x * x - (z + 7) ** 2)) + 1.2, z), r, None, sub=3))
        o[-1].data.materials.append(gemme("bulle%d" % i, (.7, .04, .03), (1, .35, .22), (1, .8, .65), 1.6))
    o.append(lathe([(.01, 36), (8.0, 36), (8.4, 44), (9.6, 53), (8.6, 55.5), (.01, 56.5)], 26, M["wood"]))
    displace_(o[-1], .5, 3.5)
    for q in (0, 1.6, 3.2):                                 # cordelette et plaque
        a = np.linspace(0, 2 * PI, 40)
        o.append(tu(np.stack([np.cos(a) * 9.9, np.sin(a) * 9.9, 24.5 + q + np.sin(a * 2) * .3], 1), .95, 8, "leather"))
    o.append(tu([(3, -9.6, 25), (5, -13, 20), (4.4, -19, 14.5)], .6, 7, "leather", 12))
    o.append(tu([(-2, -9.8, 25), (-4, -12.5, 18), (-3, -20, 11)], [.7, .6, .3], 7, "leather", 12))
    o.append(place(lathe([(.01, -1), (4.6, -1), (5.2, 0), (4.4, 1), (3.2, .6), (.01, .9)], 22, M["gold"]), (4.4, -21.5, 10), (96, 0, 0)))
    o.append(H.blob((4.4, -23.2, 10), (1.7, 1.0, 1.7), "sang", sub=3))
    pose(o, (0, 0, -9), (0, 0, 0), .98)
    pose(o, (1, 0, 0), (8, 11, 0))
    vue(52, 28)
    lumiere((1, .95, .88), 3.0, (1, .22, .14), 6, (1, .55, .40), 6, (.09, .075, .09))
    im = photo(o, 96)
    T = Toile()
    fond_objet(T, (.9, .10, .10), 2, 1.3)
    halo(T, (.02, -.2), .62, (.9, .05, .03), .55)
    sujet(T, im, (1.9, .35, .22), (2.0, .7, .5), 1.25, .75, .7)
    fini(T, "I0")


def displace_(o, a, e, seed=0):
    P = getV(o)
    setV(o, P + getN(o) * (fbm(P / e, 3, seed) * a)[:, None])
    return o


def i01():
    """Epee longue : une bonne lame droite d'acier."""
    base()
    mk("lam", (.330, .350, .410), .24, .95, lo=.45, hi=1.7, edge=2.2, scale=.08, ao=6, bump=.18, bump_scale=.8, streak=(1, 1, .3))
    L, P, N, a, b = lame([(0, 14), (0, 60), (0, 108), (0, 132)], [6.4, 6.0, 5.6, 5.2, 4.6, .1], [6.4, 6.0, 5.6, 5.2, 4.6, .1], [1.5, 1.4, 1.2, .1], "lam", 60, True, ((.42, 1, .16, .02), (.61, -1, .14, .018), (.74, 1, .10, .02)))
    o = [L]
    v = Vol((-6, -26, -34), (6, 26, 22), .35)
    g = v.new()
    g.add(limb([(0, -22, 15.5), (0, -11, 12.4), (0, 0, 12.2), (0, 11, 12.4), (0, 22, 15.5)], [2.9, 1.9, 2.5, 1.9, 2.9], 26, ((1, 0, 0), .8)))
    g.add(ell((0, 0, 13), (3.4, 6.5, 4.4)), 1.2)
    o.append(v.mesh(g.D, M["steel"], 7000))
    p = v.new()
    p.add(ell((0, 0, -26), (3.2, 5.0, 5.0)))
    p.sub(ell((4.6, 0, -26), (2.4, 2.8, 2.8)), .3)
    p.sub(ell((-4.6, 0, -26), (2.4, 2.8, 2.8)), .3)
    o.append(p.mesh(p.D, M["gold"], 3000))
    zz = np.linspace(-21, 10, 90)
    o.append(tube(np.stack([0 * zz, 0 * zz, zz], 1), 2.1 + .32 * np.abs(np.sin(zz * 1.0)), 16, M["leather"]))
    for z in (-21, 9.2):
        o.append(place(lathe([(2.2, -1), (3.0, -.6), (3.0, .6), (2.2, 1)], 20, M["gold"], cap=False), (0, 0, z)))
    pose(o, (0, 0, -48), (0, 0, -90))
    pose(o, (0, 0, 0), (-14, 0, 0))
    pose(o, (0, 0, 0), (0, 0, 24))
    pose(o, (0, 0, 0), (0, 45, 0), .96)
    vue(60, 30)
    lumiere((1, .95, .88), 3.4, (.55, .72, 1), 6, (1, .70, .40), 6, (.12, .13, .17))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.55, .66, .95), 5, 1.3)
    sujet(T, im, (.9, 1.2, 1.9), (1.8, 1.2, .7), 1.35, .8)
    p = proj([(26, -8, 26)])[0]
    halo(T, p, .05, (2.2, 2.3, 2.6), .9, 1.1)
    fini(T, "I1")


def i02():
    """Grimoire use."""
    base(cuir=((.150, .040, .210), dict(rough=.55, lo=.30, hi=2.1, edge=1.6, bump=.5, bump_scale=.7, scale=.05)), papier2=((.50, .42, .27), dict(rough=.9, streak=(.05, .05, 3.0), scale=.5, lo=.45, hi=1.4)))
    gemme("amet", (.05, .005, .12), (.42, .08, .95), (.88, .60, 1), 2.0)
    o = []
    for y, s in ((-7.2, 2), (7.2, 3)):                      # plats
        q = block(46, 2.8, 62, s, M["cuir"], 14, .5)
        o.append(place(q, (0, y, -31)))
    q = block(43, 11.5, 57, 5, M["papier2"], 14, .35)       # tranche des pages
    P = getV(q)
    P[:, 0] = np.where(P[:, 0] > 15, P[:, 0] - 1.6 + 1.4 * np.cos(P[:, 1] / 6 * PI * .5) * -1 + .35 * np.sin(P[:, 1] * 5.0), P[:, 0])
    P[:, 2] += .3 * np.sin(P[:, 1] * 5.5) * (np.abs(P[:, 2] - 28) > 24)
    setV(q, P)
    o.append(place(q, (.5, 0, -28.5)))
    v = Vol((-31, -11, -33), (-16, 11, 33), .5)             # dos rond a nerfs
    D = v.full(limb([(-22, 0, -31), (-22, 0, 31)], [8.6, 8.6], None, ((1, 0, 0), .62)))
    D = D - 1.1 * np.exp(-((np.abs(np.abs(v.Z) - 14) - 7) / 1.6) ** 2)
    D = smax(D.astype(np.float32), B(v, np.maximum(v.X + 19, np.abs(v.Z) - 31)), .5)
    o.append(v.mesh(D.astype(np.float32), M["cuir"], 6000))
    for sx in (1, -1):                                      # coins de laiton
        for sz in (1, -1):
            c = np.array((sx * 23.6, sz * 31.6))
            T_ = [c, c + (-sx * 13, 0), c + (-sx * 9.5, -sz * 4.5), c + (-sx * 4.5, -sz * 9.5), c + (0, -sz * 13)]
            if sx * sz < 0:
                T_ = T_[::-1]
            k = relief(T_, 1.4, "gold", .8, .45, faces=1500, base_=.5)
            o.append(place(k, (0, -9.0, 0)))
            o.append(H.blob((c[0] - sx * 4.2, -10.6, c[1] - sz * 4.2), 1.1, "steel", sub=2))
    # medaillon : anneau grave, oeil de gemme, rayons
    o.append(place(lathe([(10.4, 0), (12.6, 1.2), (12.4, 2.6), (10.2, 3.0), (8.6, 1.6)], 44, M["gold"], cap=False), (1, -8.4, 1), (90, 0, 0)))
    o.append(H.blob((1, -9.2, 1), (7.0, 4.2, 7.0), "amet", sub=4))
    for i in range(8):
        a = i * PI / 4
        c, s = math.cos(a), math.sin(a)
        o.append(tu([(1 + c * 12, -9.4, 1 + s * 12), (1 + c * 14.5, -9.6, 1 + s * 14.5), (1 + c * (19 if i % 2 else 22), -9.0, 1 + s * (19 if i % 2 else 22))], [1.0, 1.3, .08], 5, "gold", lisse=False))
    for z in (-15, 17):                                     # sangles et fermoirs
        o.append(place(block(16, 1.2, 6, 9, M["leather"], 7, .4), (19, -9.4, z - 3)))
        o.append(place(block(1.4, 20, 6, 8, M["leather"], 7, .4), (25.2, 0, z - 3)))
        o.append(place(C5.boucle((0, 0, 0), 3.2, 3.4, "gold", 0, 0, .75), (17, -11.0, z)))
    for i in range(3):                                      # pages cornees qui depassent, marque-page
        o.append(place(block(8, .5, 9, 20 + i, M["papier2"], 5, .3), (20.5, -2 + i * 2.5, -22 + i * 15), (0, 12 - i * 9, 4)))
    o.append(tu([(-8, 1, 28), (-9, 0, 35), (-13, -8, 34), (-14, -11, 24), (-13, -12, 14)], [1.5, 1.6, 1.7, 1.7, .3], 4, "amet", 20))
    pose(o, (0, 0, 0), (0, 0, 0), 1.06)
    pose(o, (0, 0, 0), (0, 0, -32))
    pose(o, (0, 0, 1), (16, -10, 0))
    vue(51, 30)
    lumiere((1, .93, .84), 3.0, (.62, .25, 1), 7, (1, .62, .32), 5, (.10, .085, .15))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.5, .22, .95), 7, 1.4)
    sujet(T, im, (1.2, .45, 2.4), (1.5, .9, .6), 1.3, .8, 1.1)
    p = proj([getV(o[-1]).mean(0)])[0]
    fini(T, "I2")


def botte(miroir=1, seed=0):
    v = Vol((-13, -34, -1), (13, 17, 60), .5)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    g = v.new()
    g.add(limb([(0, 3, 58), (0, 3.4, 40), (0, 4.2, 22), (0, 4.0, 9)], [10.0, 9.2, 7.4, 7.0]))
    g.add(limb([(0, 5, 6), (0, -8, 7.2), (0, -20, 5.8), (0, -27, 4.6)], [7.0, 7.2, 6.8, 4.6], 20, ((1, 0, 0), .95)), 3.5)
    an = np.arctan2(Yv + 3, Xv)
    pli = 1.0 * np.abs(np.sin(Zv * .42 + 1.3 * np.sin(an + seed))) * np.exp(-((Zv - 20) / 11) ** 2) + .5 * np.abs(np.sin((Yv + Zv) * .55)) * np.exp(-((Yv + 12) / 7) ** 2)
    F = (g.D + pli - .0).astype(np.float32)
    o = [v.mesh(np.maximum(F, 1.6 - np.broadcast_to(Zv, v.n)).astype(np.float32), M["leather"], 14000)]
    s = (g.D - 1.5).astype(np.float32)                      # semelle debordante, talon
    o.append(v.mesh(smax(s, B(v, np.maximum(Zv - 3.0, .2 - Zv)), .4).astype(np.float32), M["dleather"], 4000))
    o.append(v.mesh(smax((g.D - 1.8).astype(np.float32), B(v, np.maximum(np.maximum(Zv - 6.0, .2 - Zv), -Yv + 3.5)), .4).astype(np.float32), M["dleather"], 2500))
    zc = 47 + 2.6 * np.cos(an * 1.0 + PI / 2) + 1.2 * np.sin(an * 4 + seed)
    G = (g.D - np.clip((58.0 - Zv) * .16, 0, 2.0)).astype(np.float32)
    o.append(plaque(v, G, .5, 2.2, np.maximum(Zv - 58.4, zc - Zv), "fourr", 5000))
    o.append(filet(v, G, 2.0, zc + .4 - Zv, .55, "cousu", 2500))
    o.append(filet(v, F, .3, Zv - 4.2, .45, "cousu", 2500))
    b = np.abs((Yv + 20.5) + (Zv - 9) * -.35)               # bout rapporte
    o.append(plaque(v, F, .1, 1.0, np.maximum((Yv + 19) - (Zv - 8) * .4 + .02 * Xv ** 2, 2.6 - Zv), "dleather", 3000))
    o.append(filet(v, F, 1.0, (Yv + 19) - (Zv - 8) * .4 + .02 * Xv ** 2 + .3, .40, "cousu", 1500, 3 - Zv))
    for z, t in ((14, .30), (25, .12), (36, 0)):           # sangles a boucle
        q = Zv - z - t * (Yv + 2)
        o.append(plaque(v, F, .2, 1.5, np.abs(q) - 1.9, "dleather", 2200, .4))
        P = v.onto(F, [(-14, -1.5, z - .4)], (1, 0, 0), 1.6)[0]
        o.append(place(C5.boucle((0, 0, 0), 2.5, 2.7, "gold", 0, 0, .62), tuple(P), (0, 0, -84)))
    return o


def i03():
    """Bottes de marche."""
    base(fourr=((.42, .34, .24), dict(rough=.95, lo=.4, hi=1.7, bump=1.0, bump_scale=1.6)), cousu=((.50, .38, .20), dict(rough=.7)))
    mk("leather", (.200, .095, .040), .55, lo=.32, hi=2.1, edge=1.6, scale=.05, bump=.4, bump_scale=.8, cavity=.95)
    mk("dleather", (.070, .040, .028), .55, lo=.35, hi=2.3, edge=1.6, cavity=.9)
    a, b = botte(1, 0), botte(1, 2)
    pose(b, (0, 0, 0), (0, 0, -52))
    pose(b, (15, 24, 0))
    pose(a, (0, 0, 0), (0, 0, -68))
    pose(a, (-5, -10, 0))
    o = pose(a + b, (3, 0, -33), (0, 0, 0), 1.22)
    pose(o, (0, 0, 0), (0, -4, 0))
    vue(51, 32, 12)
    lumiere((1, .93, .82), 3.2, (1, .62, .28), 6, (.50, .68, 1), 5, (.12, .11, .115))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.75, .52, .28), 3, 1.3)
    T.assombrit(np.exp(-((X - .05) / .75) ** 2 - ((Y + .80) / .13) ** 2) * .8)
    sujet(T, im, (1.7, 1.0, .5), (.8, 1.0, 1.6), 1.4, .8, 1.1)
    fini(T, "I3")


def i04():
    """Arc court : bois courbe, ligatures vertes."""
    base(vert=((.075, .200, .050), dict(cloth=1, lo=.35, hi=2.2)), corde=((.62, .56, .42), dict(cloth=1)), plumev=((.16, .42, .08), dict(rough=.7, lo=.4, hi=2.0)))
    mk("wood", (.230, .115, .045), .55, lo=.32, hi=2.0, edge=1.4, streak=(1, 1, .15), bump=.5, scale=.10, cavity=.9)
    o = []
    for s in (1, -1):
        o.append(H.limb([(0, 0, 0), (1.5, 0, s * 12), (-5, 0, s * 30), (-19, 0, s * 46), (-23, 0, s * 57), (-17, 0, s * 65)], [3.1, 3.3, 3.0, 2.3, 1.7, .9], "wood", 16, 70, .4))
        o.append(horn([(-18.5, 0, s * 63), (-14, 0, s * 68), (-8, 0, s * 69)], 1.9, .2, "bone", 14, 10))
        for z0, z1, m in ((14, 23, "vert"), (47, 52, "leather")):
            P = spline(np.array([(0, 0, 0), (1.5, 0, s * 12), (-5, 0, s * 30), (-19, 0, s * 46), (-23, 0, s * 57), (-17, 0, s * 65)], float), 200)
            k = [q for q in P if z0 < abs(q[2]) < z1]
            o.append(tu(k, [3.6 + .4 * math.sin(i * 1.6) for i in range(len(k))], 14, m))
        o.append(tu([(-17.5, 0, s * 64), (-18.6, 0, s * 30), (-19, 0, 0)], .55, 7, "corde", 12))
        k = np.array((-1.5, -2.5, s * 18.5))                # pans de ruban
    zz = np.linspace(-10, 10, 60)
    o.append(tube(np.stack([1.0 * np.cos(zz / 12), 0 * zz, zz], 1), 3.7 + .35 * np.abs(np.sin(zz * 1.1)), 16, M["leather"]))
    for q, a in enumerate((-10, 6)):
        G = np.array([[(x * (2.4 - i * .07) - 1 + math.sin(i * .7 + q) * 1.4 - i * .5, -4 - .5 * math.sin(i * .9 + q), -20 - i * 2.4 + (x * 1.4 if i == 8 else 0)) for x in (-1, 0, 1)] for i in range(9)], float)
        t = cloth(G, "vert", None, thick=.35)
        o.append(place(t, (a * .3, 0, 0), (0, a, 0)))
    f = carreau(84, 1.25, "steel", "plumev", "leather", .95)
    pose(f, (6, -4.2, 1), (0, 90, 0))
    o += f
    pose(o, (8, 0, 0), (0, 0, 0), .97)
    pose(o, (0, 0, 0), (0, 0, -24))
    pose(o, (2, 0, -2), (0, -42, 0))
    vue(56, 30)
    lumiere((1, .94, .80), 3.2, (.62, 1, .35), 5, (1, .72, .35), 6, (.11, .125, .10))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.50, .80, .28), 6, 1.2)
    sujet(T, im, (1.0, 1.7, .6), (1.8, 1.2, .55), 1.5, .8, 1.1)
    fini(T, "I4")


def torse_vide(v, bras=True):
    g = v.new()
    g.add(ell((0, 0, 20), (22, 13.5, 24)))
    g.add(ell((0, 0, -10), (19, 12.5, 26)), 7)
    g.add(ell((0, 0, -34), (23.5, 15.5, 14)), 9)
    g.add(mir(limb([(6, 1, 37), (17, 1, 34), (25, 1, 29)], [7.5, 8.0, 9.0])), 6)
    if bras:
        g.add(mir(limb([(24, 1, 29), (32, 1, 14), (37, 0, 1)], [9.2, 9.2, 9.4])), 5)
    return g


def i05():
    """Cotte de mailles : de vrais anneaux entrelaces."""
    base(anneau=((.230, .245, .280), dict(rough=.30, metal=.95, lo=.40, hi=2.1, edge=1.2, scale=.06)), noir=((.020, .021, .028), dict(rough=.9)))
    v = Vol((-52, -20, -52), (52, 20, 50), .9)
    g = torse_vide(v)
    D = g.D
    cou = v.full(ell((0, -5, 46), (11, 13, 14)))
    D = smax(D, -cou, 1.0)
    D = smax(D, B(v, -44 - v.Z + 3.0 * np.abs(np.sin(v.X * .17))), .6).astype(np.float32)
    u = np.array((13., -1, -28.))
    u /= np.linalg.norm(u)
    bout = (np.abs(v.X) - 37) * u[0] + (v.Z - 1) * u[2]
    D = smax(D, B(v, np.where(np.abs(v.X) > 25, bout, -9)), .5).astype(np.float32)
    o = [v.mesh(D + 1.0, M["noir"], 9000)]
    # anneaux : rangees autour du buste et des manches
    gr = np.gradient(D, v.h)
    c, n = [], []

    def seme(P, d):
        Q = v.onto(D, P, d, 0, 45)
        k = np.abs(v.at(D, Q)) < .6
        m = np.stack([v.at(q, Q) for q in gr], 1)
        m /= np.linalg.norm(m, axis=1)[:, None] + 1e-6
        k &= (m @ np.asarray(d)) > .25
        c.extend(Q[k])
        n.extend(m[k])
    for a in np.radians(np.arange(-100, 101, 7.2)):         # buste
        d = np.array((math.sin(a), -math.cos(a), 0))
        P = [(0 * a + 0, 0, z) for z in np.arange(-46, 44, 3.0)]
        P = np.array(P) + (0, 0, 1.5 * (round(math.degrees(a) / 7.2) % 2))
        Q0 = np.array([(math.sin(a) * 1e-3, 0, 0)])
        k = P[:, 2] < 38
        seme(P[k], d)
    c, n = np.array(c), np.array(n)
    k = (np.abs(c[:, 0]) < 23.5) | (c[:, 2] < 4)
    c, n = list(c[k]), list(n[k])
    ax0, ax1 = np.array((22., 1, 32.)), np.array((37., 0, 1.))
    w = (ax1 - ax0) / np.linalg.norm(ax1 - ax0)
    e1 = np.array((0, -1., 0))
    e2 = np.cross(w, e1)
    for s in (1, -1):
        for j_, a in enumerate(np.radians(np.arange(-110, 111, 17))):
            d = e1 * math.cos(a) + e2 * math.sin(a)
            P = np.array([ax0 + w * (t + 1.5 * (j_ % 2)) for t in np.arange(-3, 34, 3.0)])
            seme(P * (s, 1, 1), d * (s, 1, 1))
    c, n = np.array(c), np.array(n)
    log("anneaux", len(c))
    A, Bt = 14, 6
    al, be = np.meshgrid(np.arange(A) * 2 * PI / A, np.arange(Bt) * 2 * PI / Bt, indexing="ij")
    R, r_ = 2.15, .56
    tx, ty, tz = (R + r_ * np.cos(be)) * np.cos(al), (R + r_ * np.cos(be)) * np.sin(al), r_ * np.sin(be)
    tor = np.stack([tx, ty, tz], -1).reshape(-1, 3)
    up = np.array((0, 0, 1.))
    e = np.cross(up, n)
    e /= np.linalg.norm(e, axis=1)[:, None] + 1e-6
    f = np.cross(n, e)
    sg = np.where(np.round(c[:, 2] / 3.0).astype(int) % 2, 1, -1)[:, None] * .42
    n2 = n + f * sg
    n2 /= np.linalg.norm(n2, axis=1)[:, None]
    f2 = np.cross(n2, e)
    V = c[:, None] + n[:, None] * .5 + e[:, None] * tor[None, :, :1] + f2[:, None] * tor[None, :, 1:2] + n2[:, None] * tor[None, :, 2:]
    q = np.array([(i * Bt + j_, ((i + 1) % A) * Bt + j_, ((i + 1) % A) * Bt + (j_ + 1) % Bt, i * Bt + (j_ + 1) % Bt) for i in range(A) for j_ in range(Bt)])
    F = (q[None] + (np.arange(len(c)) * A * Bt)[:, None, None]).reshape(-1, 4)
    o.append(mesh("anneaux", V.reshape(-1, 3), F, M["anneau"]))
    # col, ourlets et ceinture de cuir
    o.append(v.mesh(bead(g.D - .6, cou, 1.7).astype(np.float32), M["leather"], 4000))
    W = np.abs(v.Z + 16 + .02 * v.X ** 2 * .4) - 3.2
    k = np.maximum(W, np.abs(v.X) - 26)
    o.append(plaque(v, g.D, .8, 3.0, k, "leather", 6000))
    P = v.onto(g.D, [(0, 0, -16)], (0, -1, 0), 3.4)[0]
    o.append(place(C5.boucle((0, 0, 0), 5.0, 5.0, "gold", 0, 0, 1.0), tuple(P)))
    for x in (-17, 17):
        P = v.onto(g.D, [(x, 0, -17.5)], (0, -1, 0), 3.2)[0]
        o.append(H.blob(tuple(P), 1.5, "gold", sub=2))
    pose(o, (0, 0, 1), (0, 0, 0), .97)
    pose(o, (1, 0, 0), (6, 0, -22))
    vue(52, 30, 4)
    lumiere((1, .95, .88), 3.6, (.55, .72, 1), 7, (1, .74, .48), 6, (.12, .13, .165))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.60, .70, .88), 9, 1.2)
    sujet(T, im, (.9, 1.2, 1.9), (1.7, 1.2, .8), 1.5, .8, .8)
    fini(T, "I5")


def i06():
    """Rubis brut dans sa gangue."""
    base()
    roche("roc", (.090, .072, .074))
    gemme("rubis", (.12, .000, .010), (.85, .010, .045), (1, .30, .30), 1.7, .05, .06, .75)
    o = []
    for i, (c, s, r, cu) in enumerate((((2, 0, 7), (52, 44, 66), (8, 14, 20), 15), ((-23, -7, -10), (25, 22, 38), (0, -34, 10), 12), ((25, -8, -13), (22, 20, 32), (6, 40, 0), 12), ((6, -20, -17), (17, 15, 24), (22, 8, 0), 11))):
        q = rock(70 + i * 3, s, cu, 4, .55, .86, .004, .0, M["rubis"])
        q.data.polygons.foreach_set("use_smooth", [False] * len(q.data.polygons))
        o.append(place(q, c, r))
    for i in range(15):
        a = i * 2 * PI / 15
        g = np.random.default_rng(i)
        s = g.uniform(15, 28)
        o.append(place(rock(100 + i, (s, s * .9, s * .8), 16, 4, .5, .92, .02, .05, M["roc"]), (math.cos(a) * g.uniform(14, 32), math.sin(a) * 16 - 4, -30 + g.normal() * 3), tuple(g.uniform(0, 360, 3))))
    pose(o, (0, 0, 2), (4, -8, 0), 1.10)
    vue(52, 30, 8)
    lumiere((1, .94, .90), 3.2, (1, .18, .22), 7, (1, .60, .55), 7, (.09, .07, .09))
    point((0, -34, 0), (1, .10, .10), 14, 6)
    im = photo(o, 80)
    T = Toile()
    fond_objet(T, (1, .14, .22), 4, 1.3)
    sujet(T, im, (2.0, .30, .40), (2.2, .8, .8), 1.25, .8, 1.0)
    p = proj([(-10, -22, 30)])[0]
    halo(T, p, .045, (3, 2.0, 2.0), 1.0, 1.1)
    fini(T, "I6")


def i07():
    """Lame du crepuscule : large fauchon noir au fil de braise."""
    base(braise=((1.0, .34, .03), dict(glow=1, hi=2.4)), ember=((1.0, .30, .03), dict(glow=1, hi=2.4)))
    mk("nuit", (.070, .058, .078), .26, .9, lo=.35, hi=2.8, edge=2.4, scale=.09, ao=7, bump=.25, bump_scale=.7, cavity=.9)
    ch = [(0, 12), (2, 40), (3, 72), (-3, 100), (-14, 126)]
    L, P, N, a, b = lame(ch, [9.5, 11.5, 14, 17.5, 19, 14, .1], [8.0, 7.0, 7.0, 7.5, 6.5, 4, .1], [2.8, 2.6, 2.3, 1.7, .1], "nuit", 70, True, ((.13, 1, .34, .05), (.40, -1, .40, .035), (.52, -1, .45, .035), (.64, -1, .45, .03)))
    o = [L, fil(P, N, a, 1.5, "braise", .17, .995)]
    for i in range(7):                                      # runes de braise forgees dans la gouttiere, des deux faces
        c = P[12 + i * 7]
        for x in (1, -1):
            for q in K.B_rune((0, 3, 1, 4, 2, 5, 3)[i], 2.7):
                V = getV(q)
                setV(q, np.stack([x * (2.0 - i * .12 + V[:, 2] * .5), c[0] + V[:, 0], c[1] + V[:, 1]], 1))
                q.data.materials[0] = M["braise"]
                o.append(q)
    v = Vol((-7, -30, -36), (7, 30, 32), .4)
    g = v.new()
    g.add(limb([(0, 2, 12), (0, 12, 9), (0, 21, 12), (0, 25, 22)], [4.4, 3.6, 2.6, .3], 24, ((1, 0, 0), .75)))
    g.add(limb([(0, -2, 12), (0, -12, 11), (0, -20, 5), (0, -24, -5)], [4.4, 3.6, 2.6, .3], 24, ((1, 0, 0), .75)), 1)
    g.add(ell((0, 0, 12), (4.4, 7, 6)), 1.5)
    g.add(limb([(0, 3, 14), (0, 9, 20), (0, 8.5, 27)], [2.6, 1.8, .2]), 1)
    o.append(v.mesh(g.D, M["gold"], 9000))
    p = v.new()
    p.add(limb([(0, 0, -25), (0, 0, -31), (0, 3, -35)], [4.2, 3.4, .5]))
    p.add(mir(limb([(2, 0, -26), (5, 0, -28)], [2, .4])), .6)
    o.append(p.mesh(p.D, M["gold"], 2500))
    for x in (1, -1):
        o.append(H.blob((x * 4.0, 0, 12), (1.8, 3.4, 3.4), "braise", sub=3))
    zz = np.linspace(-23, 8, 90)
    o.append(tube(np.stack([0 * zz, 0 * zz, zz], 1), 2.4 + .36 * np.abs(np.sin(zz * .9)), 16, M["dleather"]))
    TR = (((0, 0, -47), (0, 0, 90), 1), ((0, 0, 0), (-12, 0, -18), 1), ((10, 0, -4), (0, -42, 0), .85))
    for l, r, s in TR:
        pose(o, l, r, s)
    vue(57, 32)
    lumiere((1, .90, .80), 3.2, (1, .42, .10), 8, (.55, .45, 1), 7, (.11, .095, .13))
    im = photo(o)
    T = Toile()
    fond_objet(T, (1, .42, .12), 8, 1.5)
    q = proj(place_pts(np.c_[np.zeros(len(P)), P + N * a[:, None]], *TR))
    r = np.random.default_rng(3)
    L = []
    for i in range(12, 68, 4):                              # le fil fume et brule
        u = np.array((-.25, 1.0)) * r.uniform(.13, .28)
        L.append(([q[i], q[i] + u * .4 + (.02, 0), q[i] + u * .7 - (.02, 0), q[i] + u], [.040, .052, .028, .003]))
    feu(T, L, seed=4, ond=.05, k=.95, halo_=.7)
    sujet(T, im, (2.4, .9, .15), (1.0, .7, 1.9), 1.4, .75, 1.1)
    for i in range(16, 68, 6):
        halo(T, q[i], .09, (1.7, .45, .03), .45, 1.3)
    etincelles(T, 26, q[45], .7, FEU, 4, 95, .9, .005, .04, 2.0)
    fini(T, "I7")


def place_pts(P, *L):
    for loc, r, s in L:
        P = (P * s) @ rot(*r).T + np.asarray(loc)
    return P


def i08():
    """Arc-tempete : ailes d'acier bleu, corde de foudre."""
    base(cyan=((.05, .55, .95), dict(glow=1, hi=2.4)))
    mk("bleu", (.085, .165, .300), .28, .9, lo=.32, hi=2.6, edge=2.2, scale=.07, ao=8, bump=.2, bump_scale=.5, cavity=.9)
    gemme("tonn", (.01, .10, .30), (.05, .62, 1), (.70, 1, 1), 2.4)
    o = []
    for s in (1, -1):
        ch = [(0, 7), (7, 22), (4, 40), (-12, 58), (-30, 68)]
        L, P, N, a, b = lame([(y, z) for y, z in ch], [5, 8, 9, 7, 4.6, .1], [4.5, 6, 6, 5, 3.4, .1], [3.0, 2.6, 1.9, 1.1, .1], "bleu", 54)
        q = [L, fil(P, N, a, .8, "cyan", .05, .99)]
        for (u, l, e) in ((.26, 30, 1.25), (.44, 30, 1.15), (.62, 25, .95)):     # pennes d'acier
            i = int(u * 53)
            c = P[i] + N[i] * a[i] * .3
            d = N[i] * .60 + (P[i + 1] - P[i]) / np.linalg.norm(P[i + 1] - P[i]) * .80
            k, *_ = lame([tuple(c), tuple(c + d * l * .5 + (0, .8)), tuple(c + d * l)], [2.4 * e, 3.8 * e, 2.6 * e, .1], [2.4 * e, 3.0 * e, 1.8 * e, .1], [1.4, 1.0, .1], "bleu", 20)
            q.append(k)
        if s < 0:
            for k in q:
                setV(k, getV(k) * (1, 1, -1))
                k.data.flip_normals()
        o += q
    zz = np.linspace(-9, 9, 50)
    o.append(tube(np.stack([0 * zz, 0 * zz, zz], 1), 3.4 + .35 * np.abs(np.sin(zz * 1.2)), 14, M["dleather"]))
    for z in (-10, 10):
        o.append(H.blob((0, 0, z), (4.2, 5.4, 3.8), "silver", sub=3))
        o.append(H.blob((3.0, 0, z), (2.4, 3.0, 3.0), "tonn", sub=3))
        o.append(H.blob((-3.0, 0, z), (2.4, 3.0, 3.0), "tonn", sub=3))
    TR = (((0, 0, 0), (0, 0, 90), .80), ((0, 0, 0), (0, 0, -20), 1), ((-2, 0, 0), (0, 42, 0), 1))
    for l, r, s in TR:
        pose(o, l, r, s)
    vue(56, 32)
    lumiere((.96, .98, 1), 3.4, (.20, .75, 1), 9, (.45, .85, 1), 7, (.08, .115, .17))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.22, .75, 1), 5, 1.5)
    e0, e1, c, av = proj(place_pts(np.array([(0, -30., 68), (0, -30, -68), (0, -42, 0), (0, 58., 0)]), *TR))
    B1 = (.25, .80, 1)
    sujet(T, im, (.6, 1.9, 2.7), (.8, 1.9, 2.6), 1.6, .8, 1.1)
    foudre(T, e0, c, B1, .009, 5, 1, .07, .8, (.85, 1, 1))
    foudre(T, e1, c, B1, .009, 8, 1, .07, .8, (.85, 1, 1))
    foudre(T, c, av, B1, .015, 12, 2, .05, .9, (.85, 1, 1))
    halo(T, av, .12, (.8, 2.2, 2.8), .8, 1.2)
    etincelles(T, 34, c, 1.2, (.3, .85, 1), 4, None, .5, .005, .04, 1.8)
    fini(T, "I8")


def i09():
    """Coiffe de l'archimage : chapeau de velours, cercle d'or, gemme."""
    base(velours=((.105, .028, .210), dict(cloth=1, lo=.28, hi=2.4, bump=.35, bump_scale=1.2, scale=.06, edge=1.0)))
    gemme("amet", (.06, .005, .14), (.55, .10, 1.0), (.95, .70, 1), 2.4)
    v = Vol((-54, -46, -34), (56, 46, 62), .8)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    an, rr = np.arctan2(Yv, Xv), np.sqrt(Xv ** 2 + Yv ** 2)
    c = v.new()
    c.add(limb([(0, 0, -22), (0, 0, -6), (-1, 0, 12), (4, 0, 30), (18, -2, 44), (35, -6, 43), (44, -9, 32)], [25, 23.5, 18.5, 12.5, 8.0, 4.8, .8], 44))
    pl = 1.5 * np.abs(np.sin(Zv * .30 + 1.4 * np.sin(an * 2 + 1) + Xv * .06)) * sstep(-8, 6, Zv) + .9 * np.abs(np.sin(an * 5 + Zv * .12)) * sstep(20, -6, Zv)
    C_ = (c.D + pl).astype(np.float32)
    o = [v.mesh(smax(C_, B(v, -22 - Zv), .5).astype(np.float32), M["velours"], 22000)]
    zb = -21 + 5.0 * np.sin(an * 2 + .7) * sstep(20, 48, rr) + 1.8 * np.sin(an * 5) * sstep(28, 48, rr) - .0040 * rr ** 2 + .0
    bord = np.abs(Zv - zb) - 1.5 + .4 * np.sin(rr * .8)
    re = rr - 47 - 1.8 * np.sin(an * 7 + 1)
    o.append(v.mesh(smax(smax(B(v, bord), B(v, re), 1.2), B(v, 18 - rr), .5).astype(np.float32), M["velours"], 16000))
    o.append(v.mesh(bead(B(v, Zv - zb), B(v, re), 1.6).astype(np.float32), M["gold"], 9000))
    z0 = -13.5
    for dz, r in ((-4.4, 1.1), (4.4, 1.1)):
        o.append(v.mesh(bead(c.D - 1.2, B(v, Zv - z0 - dz), r).astype(np.float32), M["gold"], 6000))
    o.append(plaque(v, c.D, .3, 1.6, np.abs(Zv - z0) - 4.2, "dleather", 7000))
    for a in range(0, 360, 24):                             # clous et losanges de la bande
        q = math.radians(a)
        P = v.onto(c.D, [(0, 0, z0)], (-math.cos(q), -math.sin(q), 0), 1.6)[0]
        o.append(H.blob(tuple(P), (1.5, 1.5, 1.5), "gold", sub=2))
    P = v.onto(c.D, [(0, 0, z0 + 2)], (0, -1, 0), 1.6)[0]
    o.append(place(lathe([(6.6, 0), (8.6, 1.0), (8.2, 2.6), (6.2, 3.0), (5.2, 1.6)], 36, M["gold"], cap=False), tuple(P + (0, 1.2, 0)), (90, 0, 0)))
    o.append(H.blob(tuple(P), (5.6, 4.0, 5.6), "amet", sub=4))
    for s in (1, -1):
        o.append(tu([P + (s * 7, .5, 2), P + (s * 12, 1.4, 8), P + (s * 11, 2.0, 16), P + (s * 6, 2.5, 21)], [1.5, 1.4, 1.0, .1], 7, "gold", 18))
        o.append(tu([P + (s * 7, .5, -1), P + (s * 13, 2.0, 1), P + (s * 18, 4.2, 6)], [1.2, 1.0, .1], 7, "gold", 14))
    o.append(tu([P + (0, .2, 7), P + (0, .8, 14), P + (0, 1.2, 24)], [1.7, 1.5, .1], 5, "gold", 14, False))
    e = np.array((44.5, -9, 29.))                           # pendeloque au bout
    o.append(tu([e + (0, 0, 2), e + (.5, 0, -5)], .4, 6, "gold"))
    o.append(cristal(tuple(e + (.5, 0, -8)), 2.8, 9, (180, 0, 0), 4, "amet"))
    pose(o, (0, 0, 0), (0, 0, 0), 1.0)
    pose(o, (-1, 0, -6), (13, -7, -10))
    vue(53, 32)
    lumiere((1, .92, .86), 3.0, (.62, .22, 1), 9, (1, .45, .85), 6, (.10, .075, .16))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.62, .24, 1), 3, 1.6)
    r = np.random.default_rng(5)
    for i in range(12):
        halo(T, r.uniform(-.9, .9, 2), r.uniform(.008, .016), (1.6, .9, 2.4), 1.0, 1.4)
    sujet(T, im, (1.5, .5, 2.7), (2.2, .8, 1.8), 1.5, .8, 1.1)
    halo(T, proj([getV(o[-1]).mean(0)])[0], .10, (1.4, .5, 2.4), .8, 1.3)
    fini(T, "I9")


def i10():
    """Faux sanglante."""
    base(sangv=((1.0, .035, .045), dict(glow=1, hi=2.0)))
    mk("faux", (.105, .085, .100), .30, .9, lo=.35, hi=2.6, edge=2.2, scale=.08, ao=8, bump=.25, bump_scale=.6, cavity=.9)
    gemme("goutte", (.12, 0, .004), (.75, .006, .015), (1, .25, .22), 1.2)
    o = []
    ch = [(0, 0), (-16, 13), (-40, 17), (-64, 6), (-80, -20), (-84, -46)]
    L, P, N, a, b = lame(ch, [8, 7.5, 7, 6, 4, .1], [11, 19, 22, 19, 11.5, .1], [3.0, 2.6, 2.0, 1.3, .1], "faux", 76, True, ((.35, 1, .5, .03), (.50, 1, .5, .03), (.65, 1, .5, .025), (.44, -1, .16, .02), (.72, -1, .18, .02)))
    o += [L, fil(P, -N, b, 1.5, "sangv", .10, .995)]
    m = H.limb([(0, 2, 12), (0, 0, -20), (0, 4, -60), (0, -1, -100), (0, 3, -130)], [2.9, 2.8, 2.6, 2.7, 2.2], "wood", 14, 80, .5)
    o.append(m)
    for z in (-6, -34, -38, -90, -94):
        o.append(place(H.band(3.0, -1.4, 2.8, .9, "dsteel", seg=20), (0, 2 if z > -20 else 3, z)))
    v = Vol((-9, -14, -14), (9, 16, 20), .4)                # machoire d'os qui serre la lame
    g = v.new()
    g.add(ell((0, 1, 2), (5.4, 7.5, 8.5)))
    for s in (1, -1):
        g.add(limb([(s * 3, 0, 5), (s * 3.6, -7, 6), (s * 2.0, -12, 3)], [3, 2.2, .3]), 1)
        g.add(limb([(s * 3, 0, -2), (s * 3.6, -7, -4), (s * 2.0, -11, -8)], [3, 2.0, .3]), 1)
    g.add(limb([(0, 4, 8), (0, 10, 14), (0, 9, 19)], [4, 2.4, .2]), 1.5)
    o.append(v.mesh(g.D, M["bone"], 6000))
    for s in (1, -1):
        o.append(H.blob((s * 5.0, 1, 2), (1.6, 3, 3), "sangv", sub=3))
    r = np.random.default_rng(2)
    for i in range(9):                                      # gouttes au tranchant
        k = int(r.uniform(.25, .9) * 75)
        q = P[k] - N[k] * b[k]
        l = r.uniform(4, 11)
        o.append(tu([(0, q[0], q[1] + 1), (0, q[0], q[1] - l * .5), (0, q[0], q[1] - l), (0, q[0], q[1] - l - 1.6)], [.5, .55, 1.5, .1], 8, "goutte", 12))
    for i in range(3):                                      # lambeaux noues sur la hampe
        G = np.array([[(x * (3.0 - j_ * .15) + math.sin(j_ * .6 + i) * 2, 3 + math.sin(j_ * .8 + i) * 2, -36 - j_ * 3.2) for x in (-1, 0, 1)] for j_ in range(8)], float)
        o.append(place(cloth(G, "crimx", None, thick=.4), (0, 0, 0), (0, 0, 60 + i * 40))) if "crimx" in M else None
    pose(o, (0, 0, 0), (0, 0, -90))                         # le plan de la lame face a nous
    pose(o, (33, 0, 21), (0, 0, 0), .94)
    pose(o, (0, 0, 0), (0, 0, 14))
    pose(o, (0, 0, 2), (0, 14, 0))
    vue(57, 32)
    lumiere((1, .92, .88), 3.0, (1, .08, .10), 9, (1, .42, .35), 6, (.11, .08, .10))
    im = photo(o)
    T = Toile()
    fond_objet(T, (1, .08, .14), 7, 1.5, (-.1, .05))
    arc(T, (.18, -.22), .92, 215, 100, .16, (1, .06, .08), 1, 0, 3, .55, .5, .4)
    sujet(T, im, (2.2, .22, .22), (2.0, .7, .55), 1.5, .8, 1.1)
    fini(T, "I10")


def i11():
    """Plastron de granit."""
    base(teal=((.060, .700, .640), dict(glow=1, lo=.5, hi=2.0)))
    roche("pierre", (.155, .175, .180), .30)
    roche("pierre2", (.085, .098, .104), .0)
    v = Vol((-50, -24, -44), (50, 22, 50), .75)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    g = v.new()
    g.add(ell((0, 0, 14), (25, 16, 27)))
    g.add(ell((0, 0, -20), (19.5, 13, 24)), 8)
    g.add(mir(limb([(8, 1, 34), (20, 1, 31)], [8, 9])), 6)
    P = np.stack(np.broadcast_arrays(Xv, Yv, Zv), -1).reshape(-1, 3)
    n = (.9 * np.abs(fbm(P / 14, 3, 4)) - .7 * fbm(P / 5, 3, 5)).reshape(v.n).astype(np.float32)
    D = g.D + n
    a = np.abs(Xv)
    cou = np.sqrt(Xv ** 2 + (Zv - 47) ** 2) - 15
    emm = np.sqrt((a - 36) ** 2 + ((Zv - 13) * .8) ** 2) - 14.5
    R = np.maximum(np.maximum(-cou, -emm), np.maximum(-33 - Zv - .12 * a, Zv - 44))
    o = [plaque(v, D, -1.6, .6, R, "pierre2", 16000)]
    # pectoraux et abdominaux tailles, joints ouverts
    jo = 1.1
    for s in (1, -1):
        q = np.maximum(np.maximum(R + 2.4, jo - s * Xv), 6 + .10 * a - Zv + 2.5 * np.cos(a * .13))
        o.append(plaque(v, D - 2.0 * np.clip(-q / 7, 0, 1), .2, 2.8, q, "pierre", 9000, 1.6))
        for i in range(3):
            z1, z0 = 4.6 - i * 11.6 + .10 * 9, -5.6 - i * 11.6
            q = np.maximum(np.maximum(R + 2.0, jo - s * Xv), np.maximum(Zv - (z1 + .10 * a - 1.0), z0 + .10 * a - Zv))
            o.append(plaque(v, D - 1.5 * np.clip(-q / 5, 0, 1), .2, 2.2, q, "pierre", 5000, 1.4))
    o.append(v.mesh(bead(g.D - 1.6, B(v, cou), 2.0).astype(np.float32), M["dsteel"], 5000))
    o.append(filet(v, g.D, 1.4, -33 - Zv - .12 * a + 1.6, 1.7, "dsteel", 5000))
    # joyau et veines de lumiere dans les joints
    c = v.onto(g.D, [(0, 0, 16)], (0, -1, 0), 2.5)[0]
    gemme("eau", (.004, .10, .11), (.03, .75, .68), (.55, 1, .95), 2.6)
    k = lathe([(.01, -3), (7.2, 0), (4.6, 3.2), (.01, 4.2)], 6, M["eau"], smooth=False)
    o.append(place(k, tuple(c + (0, -.4, 0)), (90, 0, 0), (1.0, 1.3, 1)))
    o.append(place(lathe([(7.2, -1), (10.2, -.5), (9.8, 2.0), (7.4, 2.4)], 6, M["dsteel"], cap=False, smooth=False), tuple(c + (0, .6, 0)), (90, 0, 0), (1.0, 1.28, 1)))
    for pts in ([(0, 6), (0, -8), (0, -20), (0, -31)], [(3, 5), (10, 4), (17, 6.5), (24, 8)], [(-3, 5), (-10, 4), (-17, 6.5), (-24, 8)], [(4, 26), (9, 32), (12, 36)], [(-4, 26), (-9, 32), (-12, 36)]):
        S_ = v.onto(g.D, [(x, 0, z) for x, z in spline([(x, z, 0) for x, z in pts], 26)[:, :2]], (0, -1, 0), 1.0)
        o.append(tu(S_, [1.4, 1.3, .9, .3], 7, "teal"))
    for s in (1, -1):                                       # epaulieres : dalles qui se chevauchent
        for i in range(3):
            q = rock(30 + i + (s > 0) * 7, (34 - i * 3, 35 - i * 3, 17), 16, 5, .55, .93, .015, .03, M["pierre"])
            o.append(place(q, (s * (29 + i * 5.5), 0, 38 - i * 9.5), (4, s * (24 + i * 15), 0)))
        o.append(cristal((s * 30, -4, 44), 3.6, 17, (14, s * 26, 0), 5, "eau"))
        o.append(cristal((s * 38, -4, 38), 2.8, 13, (14, s * 48, 0), 5, "eau"))
    pose(o, (0, 0, -3), (0, 0, 0), 1.02)
    pose(o, (0, 0, 0), (5, 0, 21))
    vue(53, 32, 4)
    lumiere((1, .94, .86), 3.2, (.18, .90, .88), 7, (.40, .80, 1), 6, (.10, .12, .13))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.30, .85, .82), 6, 1.3)
    sujet(T, im, (.6, 1.9, 1.8), (.8, 1.6, 1.9), 1.4, .8, 1.1)
    fini(T, "I11")


def i12():
    """Voile des anciens : capuche spectrale vide, diademe d'argent."""
    base()
    mk("voile", (.070, .135, .330), .75, lo=.30, hi=2.4, streak=(1, 1, .22), edge=1.0, bump=.35, bump_scale=1.0, emis=.10, scale=.05)
    mk("doubl", (.010, .022, .075), .9, emis=.05, streak=(1, 1, .3))
    mk("silver", (.420, .460, .560), .26, 1.0, lo=.35, hi=1.8, edge=1.6, cool=.1, ao=8, scale=.10, cavity=.9)
    gemme("astr", (.02, .08, .35), (.20, .50, 1), (.85, .95, 1), 3.0)
    o = []
    C5.capuchon(o, "voile", "silver", "doubl", 1.5, (8.6, 10.5, 13.4), 166, 1.2, 1.05)
    for q in o[:1] + o[-1:]:
        V = getV(q)
        th = np.arctan2(V[:, 0], -(V[:, 1] - 2))
        f = fbm(np.stack([th * 4.2 + V[:, 2] * .03, V[:, 2] * .035, 0 * th], 1), 3, 6, ridged=True)
        setV(q, V + getN(q) * ((f - .5) * 1.7 * sstep(4, 12, np.abs(V[:, 0]) + np.maximum(V[:, 1] + 6, 0) + np.maximum(158 - V[:, 2], 0)))[:, None])
    a = np.linspace(-1.15, 1.15, 40)                        # diademe
    o.append(tu(np.stack([np.sin(a) * 10.6, -np.cos(a) * 10.8 + .5, 175.5 - np.cos(a * 1.35) * 2.6], 1), [.3, .75, .9, .75, .3], 8, "silver"))
    o.append(tu(np.stack([np.sin(a) * 10.6, -np.cos(a) * 10.8 + .4, 177.2 + np.cos(a * 1.35) * .6], 1), [.2, .5, .6, .5, .2], 8, "silver"))
    k = lathe([(.01, -1.2), (2.3, 0), (.01, 2.2)], 4, M["astr"], smooth=False)
    o.append(place(k, (0, -11.2, 175.6), (90, 0, 0), (1, 1, 1.0)))
    setV(o[-1], (getV(o[-1]) - (0, -11.2, 175.6)) * (1, 1, 1.7) + (0, -11.2, 175.6))
    for s in (1, -1):
        for q in (.42, .80):
            o.append(H.blob((math.sin(q * s) * 10.8, -math.cos(q) * 11.0 + .4, 174.6 + q * 1.4), (.95, .8, 1.3), "astr", sub=2))
        o.append(tu([(s * 9.6, -4.2, 175), (s * 9.9, -5.5, 168), (s * 9.2, -6.8, 162)], .28, 6, "silver", 10))
        o.append(cristal((s * 9.2, -6.8, 161.5), 1.0, 4.2, (180, 0, 0), 1.6, "astr"))
    agrafe = [H.blob((0, -14.4, 149.5), (2.6, 1.6, 2.6), "astr", sub=3), place(lathe([(2.7, 0), (4.0, .5), (3.6, 1.5), (2.5, 1.4)], 28, M["silver"], cap=False), (0, -13.6, 149.5), (90, 0, 0))]
    o += agrafe
    pose(o, (0, 0, -163), (0, 0, 0))
    pose(o, (0, 0, 0), (7, 0, -22), 1.95)
    pose(o, (0, 0, -1), (0, 0, 0))
    vue(50, 30)
    lumiere((.95, .97, 1), 2.6, (.35, .55, 1), 9, (.55, .80, 1), 8, (.075, .095, .19))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.32, .50, 1), 5, 1.6)
    fumee(T, sstep(.62, 1.05, np.hypot(X, Y - .05) + .2 * bruit(X * 2, Y * 2, 3, 4)) * .6, (.008, .014, .045), (.12, .24, .60), 3, 1.9, (0, 1), .8)
    sujet(T, im, (.9, 1.5, 3.0), (1.0, 1.7, 3.0), 1.25, .8, 1.5)
    r = np.random.default_rng(4)
    c = proj([place_pts(np.array([(0., -6, 3)]), ((0, 0, 0), (7, 0, -22), 1.95))[0]])[0]
    m = np.exp(-(((X - c[0]) / .15) ** 2 + ((Y - c[1]) / .24) ** 2) ** 1.5)
    st = np.zeros((S, S), np.float32)
    T.ajoute(m * (.25 + .5 * np.clip(.4 + bruit(X * 5, Y * 5, 4, 8), 0, 1)), (.14, .42, 1.3))        # la nuit etoilee dans la capuche
    for i in range(16):
        halo(T, c + r.normal(size=2) * (.075, .13), r.uniform(.005, .012), (1.4, 2.0, 2.8), r.uniform(.6, 1.4), 1.4)
    halo(T, proj([getV(o[6]).mean(0)])[0] if len(o) > 6 else c, .0001, (0, 0, 0), 0)
    fini(T, "I12")


def coeur_2d(k=1.0, n=60):
    t = np.linspace(0, 2 * PI, n, endpoint=False)
    x = 16 * np.sin(t) ** 3
    z = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    return np.c_[-x, z] * k                                 # tourne dans le sens direct vu de -Y


def i13():
    """Coeur de titan : pierre et fer autour d'une forge."""
    base(fer=((.110, .115, .135), dict(rough=.45, metal=.85, lo=.35, hi=2.2, edge=2.0)))
    lave("coeur_", (.120, .060, .058), (1, .10, .03), .045, .075, 10, .7, .1, 1.5, 1.0, .45)
    v = Vol((-42, -24, -46), (42, 24, 38), .75)
    d = poly(v, coeur_2d(2.12) + (0, 2))
    q = np.maximum(-d, 0)
    e = 19 * np.sqrt(np.clip(1 - (1 - np.clip(q / 19, 0, 1)) ** 2, 0, 1))
    D = np.maximum(d * .8, np.abs(v.Y) - e)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    D = (D + (1.8 * np.abs(fbm(P / 13, 3, 4)) - 1.1 * fbm(P / 5, 3, 5)).reshape(v.n)).astype(np.float32)
    D = np.where(np.isfinite(D), D, 9).astype(np.float32)
    # reinitialise grossierement la distance pour poser les cerclages
    o = [v.mesh(D, M["coeur_"], 30000)]
    G = v.new()
    G.D = D
    for u, c0, w in (((.55, 0, .83), 2.0, 3.6), ((-.62, 0, .78), -4.0, 3.6)):
        s = v.X * u[0] + v.Z * u[2] - c0
        o.append(plaque(v, D, .2, 2.8, np.abs(s) - w, "fer", 9000, .6))
        for x in np.arange(-34, 35, 9.0):
            z = (c0 - x * u[0]) / u[2]
            Q = v.onto(D, [(x, 0, z)], (0, -1, 0), 2.6, 30)[0]
            if abs(v.at(D, [Q])[0] - 2.6) < .8:
                o.append(H.blob(tuple(Q), 1.7, "gold", sub=2))
    for p, r in (([(-9, 2, 22), (-12, 2, 32), (-20, 2, 38)], 6.0), ([(6, 2, 20), (7, 2, 33), (13, 2, 41)], 6.8), ([(17, 2, 20), (23, 2, 29), (31, 2, 31)], 4.6)):    # arteres de fer
        o.append(tu(p, [r * 1.1, r, r * .95], 18, "fer", 20))
        a, b = np.array(p[-2], float), np.array(p[-1], float)
        u = (b - a) / np.linalg.norm(b - a)
        for k in (0, .5):
            c = b + (a - b) * k
            o.append(tu([c - u * 1.8, c - u, c + u, c + u * 1.8], [r * .95, r * 1.32, r * 1.32, r * .95], 18, "gold" if k == 0 else "fer"))
        o.append(tu([b + u * 1.0, b + u * 2.2], [r * .84, r * .84], 18, "braise_" if "braise_" in M else "coeur_"))
    pose(o, (0, 0, -1), (0, 0, 0), 1.10)
    pose(o, (0, 0, 0), (4, -5, -20))
    vue(52, 32)
    lumiere((1, .92, .86), 3.0, (1, .22, .14), 8, (1, .55, .35), 6, (.11, .085, .10))
    im = photo(o)
    T = Toile()
    fond_objet(T, (1, .20, .18), 9, 1.6)
    halo(T, (0, 0), .75, (1.0, .10, .04), .5)
    sujet(T, im, (2.2, .40, .22), (2.2, .9, .5), 1.35, .8, 1.1)
    etincelles(T, 22, (0, .4), .8, FEU, 3, 90, .7, .005, .03, 1.8)
    fini(T, "I13")


def i14():
    """Sceptre lunaire."""
    mats_elwen()
    gemme("perle", (.03, .12, .42), (.25, .62, 1.0), (.90, .98, 1), 2.6, .10, .05, .5)
    M["moon"] = M["perle"]
    o = C5.baton_lune()
    pose(o, (0, 0, -66), (0, 0, 64))
    pose(o, (0, 0, 0), (-10, 0, 0))
    pose(o, (3, 0, 3), (0, 30, 0), 1.62)
    vue(51, 32)
    lumiere((.96, .98, 1), 3.0, (.35, .65, 1), 8, (.60, .85, 1), 7, (.085, .11, .19))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.42, .75, 1), 4, 1.5)
    c = proj([place_pts(np.array([(0., 0, 75)]), ((0, 0, -66), (0, 0, 64), 1), ((0, 0, 0), (-10, 0, 0), 1), ((3, 0, 3), (0, 30, 0), 1.62))[0]])[0]
    rayons(T, c, (.4, .8, 1.5), .5, 4, 5, .8)
    sujet(T, im, (.8, 1.6, 2.8), (1.0, 1.8, 2.7), 1.4, .8, 1.1)
    halo(T, c, .30, (.5, 1.1, 2.0), .75, 1.5)
    etincelles(T, 22, c, .9, LUNE, 3, None, .5, .005, .03, 1.8, .4)
    fini(T, "I14")


# ================================================================== Sorts et benedictions
def s0():
    """Soin : croix de cristal vert dans sa monture, sève et feuilles."""
    base(feuille=((.080, .420, .075), dict(rough=.5, lo=.35, hi=2.2, edge=1.2, emis=.12)))
    gemme("seve", (.004, .14, .03), (.06, .85, .20), (.72, 1, .60), 2.1, .05, .06, .7)
    a, b = 11.5, 35
    C_ = [(-a, -b), (a, -b), (a + 1.5, -a - 1.5), (b, -a), (b, a), (a + 1.5, a + 1.5), (a, b), (-a, b), (-a - 1.5, a + 1.5), (-b, a), (-b, -a), (-a - 1.5, -a - 1.5)]
    o = [relief(C_, 9, "seve", .95, .6, base_=1.2, faces=30000)]
    o[0].data.polygons.foreach_set("use_smooth", [False] * len(o[0].data.polygons))
    c = np.array(C_ + [C_[0]], float)
    P = np.concatenate([np.linspace(p, q, 8, endpoint=False) for p, q in zip(c, c[1:])])
    P = np.r_[P, P[:1]]
    o.append(tu(np.c_[P[:, 0] * 1.05, np.zeros(len(P)), P[:, 1] * 1.05], 2.3, 9, "gold"))
    for s, t in ((1, 0), (-1, 0), (0, 1), (0, -1)):         # griffes au bout des bras
        q = np.array((s * 36.5, 0, t * 36.5))
        o.append(H.blob(tuple(q), (4.4, 5.4, 4.4), "gold", sub=3))
        o.append(tu([q, q + (s * 5, 0, t * 5), q + (s * 11, 0, t * 11)], [3.6, 3.0, .1], 6, "gold", 10, False))
        o.append(tu([q + (0, -3, 0), q * .82 + (0, -9, 0)], [2.4, .3], 7, "gold", 10))
    r = np.random.default_rng(3)
    for k in range(2):                                      # liane qui s'enroule
        a_ = np.linspace(0, 2 * PI * .80, 60) + k * PI + .5
        Q = np.stack([np.cos(a_) * 29, np.sin(a_ * 2 + k) * 7 - 4, np.sin(a_) * 29], 1)
        o.append(tu(Q, np.linspace(1.9, .4, 60), 8, "feuille"))
        for i in range(6, 58, 6):
            L = r.uniform(9, 14)
            G = []
            f = petale_simple(L, L * .30, "feuille")
            u = Q[i] / np.linalg.norm(Q[i])
            place(f, (0, 0, 0), (r.uniform(-30, 30), 0, 0))
            place(f, tuple(Q[i]), (0, math.degrees(math.atan2(u[0], u[2])) + r.choice((-50, 50)), 0))
            o.append(f)
    pose(o, (0, 0, 0), (6, 0, 20), 1.02)
    pose(o, (0, 0, 0), (0, -7, 0))
    vue(54, 34)
    lumiere((1, 1, .90), 2.8, (.25, 1, .35), 8, (.55, 1, .55), 7, (.075, .12, .09))
    im = photo(o)
    T = Toile()
    fond(T, (.004, .016, .008), (.018, .095, .035), (.10, .70, .17), (0, 0), 1.15, .85, 6, "spirale", 1.0)
    rayons(T, (0, 0), (.35, 1.6, .45), 1.0, 4, 5, 1.2)
    arc(T, (0, 0), .97, 210, 70, .16, (.30, 1, .42), .92, 20, 3, .9, .9, .7)
    arc(T, (0, 0), .97, 30, -110, .16, (.30, 1, .42), .92, 20, 5, .9, .9, .7)
    halo(T, (0, 0), .55, (.25, 1.4, .35), .6)
    sujet(T, im, (.8, 2.5, .9), (1.0, 2.6, 1.1), 1.25, .75, 1.0)
    halo(T, (0, .02), .26, (.7, 2.0, .7), .5, 1.6)
    etincelles(T, 60, (0, -.1), 1.2, (.35, 1, .45), 5, 90, .9, .006, .04, 2.3)
    fini(T, "S0")


def petale_simple(L, w, mat):
    n, V = 9, []
    for i in range(n):
        u = i / (n - 1)
        q = w * math.sin(PI * u ** .8) ** .9 + .02
        for s in (-1, -.5, 0, .5, 1):
            V.append((s * q, abs(s) * -q * .45 - .12 * L * u * u, L * u))
    F = [(i * 5 + k, i * 5 + k + 1, i * 5 + 6 + k, i * 5 + 5 + k) for i in range(n - 1) for k in range(4)]
    o = mesh("feuille", V, F, M[mat])
    apply_mod(o, "SOLIDIFY", thickness=.5, offset=0)
    return o


def s1():
    """Saut eclair : la foudre dechire l'espace."""
    base()
    gemme("foudre", (.34, .07, .003), (1.0, .50, .025), (1, .90, .42), 2.0, .05, .16, .6)
    E = [(3, 48), (-27, -4), (-7, -2), (-17, -50), (29, 15), (10, 13), (30, 48)]
    o = [relief(E, 9, "foudre", 1.0, .55, base_=1.6, faces=30000)]
    o[0].data.polygons.foreach_set("use_smooth", [False] * len(o[0].data.polygons))
    g = np.random.default_rng(3)
    c = []
    for i in range(18):                                     # eclats d'espace brise
        a = g.uniform(0, 2 * PI)
        q = g.uniform(30, 60)
        s = g.uniform(3, 9)
        c.append(place(rock(200 + i, (s, s * .4, s * 1.7), 9, 2, .45, .85, .003, 0, M["foudre"]), (math.cos(a) * q, g.uniform(-14, 18), math.sin(a) * q), (0, 90 - math.degrees(a) + g.normal() * 20, g.uniform(-30, 30))))
        c[-1].data.polygons.foreach_set("use_smooth", [False] * len(c[-1].data.polygons))
    pose(o, (-1, 0, 0), (0, 0, 0), 1.02)
    pose(o, (0, 0, 0), (4, 5, 26))
    vue(55, 36)
    lumiere((1, .96, .82), 2.6, (1, .72, .15), 8, (.55, .55, 1), 7, (.10, .09, .13))
    im, ic = photo(o), photo(c)
    T = Toile()
    fond(T, (.006, .006, .022), (.030, .024, .060), (.52, .24, .020), (0, 0), 1.05, .62, 6, "rayons")
    rayons(T, (0, 0), (2.2, 1.2, .14), .55, 4, 6, 1.0)
    for i in range(6):
        a = math.radians(25 + i * 60 + g.normal() * 10)
        foudre(T, (math.cos(a) * .12, math.sin(a) * .12), (math.cos(a) * 1.15, math.sin(a) * 1.15), (1, .62, .10), .007, 30 + i, 2, .17, .50, (1, .92, .55))
    sujet(T, ic, (2.6, 1.7, .4), (2.6, 1.7, .4), 1.1, .3)
    halo(T, (0, 0), .50, (1.6, .85, .08), .45)
    sujet(T, im, (2.6, 1.7, .35), (2.8, 1.8, .4), 1.05, .95, 1.4)
    etincelles(T, 60, (0, 0), 1.2, (1, .8, .28), 5, None, .5, .006, .07, 2.4)
    fini(T, "S1")


def medaillon(metal="dsteel", liseré="gold"):
    """Socle commun des emblemes : disque de fer noir, couronne gravee, cabochons."""
    o = [lathe([(.01, -4), (36, -4), (44, -5), (47.5, -2), (47.5, 2), (44, 5.4), (41, 5.8), (38.6, 3.6), (36.5, 3.2), (35.5, .4), (34, -.6), (.01, .4)], 96, M[metal])]
    displace_(o[0], .55, 5)
    for r, z in ((44.6, 5.0), (36.8, 3.4)):
        a = np.linspace(0, 2 * PI, 97)
        o.append(tu(np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + z], 1), 1.15, 8, liseré))
    for i in range(24):                                     # entailles gravees
        a = i * PI / 12 + PI / 24
        c, s = math.cos(a), math.sin(a)
        o.append(tu([(c * 38.8, s * 38.8, 4.4), (c * 42.6, s * 42.6, 6.0)], [.7, .9], 6, liseré))
    for i in range(4):
        a = i * PI / 2 + PI / 4
        c, s = math.cos(a), math.sin(a)
        o.append(tu([(c * 38, s * 38, 5), (c * 45, s * 45, 7), (c * 53, s * 53, 5)], [6.0, 7.0, .2], 6, metal, 12, False))
        o.append(H.blob((c * 43, s * 43, 11), (2.8, 2.8, 2.2), "ame", sub=3))
    return pose(o, (0, 0, 0), (90, 0, 0))


FLAMME = [(0, -28), (13, -24), (21, -13), (22, 0), (15, 12), (14, 2), (9, 8), (8, 22), (-1, 34), (0, 20), (-9, 10), (-13, 15), (-20, 3), (-21, -11), (-13, -23)]


def lissage(P, n=6):
    P = np.asarray(P, float)
    Q = spline(np.c_[np.r_[P[-2:], P, P[:3]], np.zeros(len(P) + 5)], (len(P) + 4) * n + 1)[:, :2]
    return Q[2 * n:(len(P) + 2) * n]


def b0():
    """Embleme de braise."""
    base()
    gemme("ame", (.40, .02, .002), (1.0, .22, .015), (1, .70, .16), 2.4, .035, .10, .5)
    mk("clair", (1.0, .66, .14), .3, emis=1, lo=.8, hi=1.25, edge=0, cavity=.1, ao=3)
    o = medaillon()
    v = Vol((-34, -16, -36), (34, 16, 44), .5)
    ax = ((0, 1, 0), .62)
    f, g = v.new(), v.new()
    f.add(limb([(0, 0, -18), (7, 0, -4), (4, 0, 10), (-5, 0, 22), (3, 0, 39)], [14, 14.5, 10.5, 6, .3], 34, ax))
    f.add(limb([(-9, 0, -18), (-18, 0, -5), (-14, 0, 8), (-21, 0, 22)], [9, 8.5, 5.5, .3], 28, ax), 1.6)
    f.add(limb([(9, 0, -18), (19, 0, -7), (16, 0, 5), (24, 0, 18)], [9, 8.5, 5.5, .3], 28, ax), 1.6)
    f.sub(limb([(-7, -10, -2), (-9, -10, 6), (-7, -10, 15)], [.4, 1.6, .3]), 1.2)          # sillons entre les langues
    f.sub(limb([(11, -10, -4), (12, -10, 3), (10, -10, 12)], [.4, 1.6, .3]), 1.2)
    g.add(limb([(1, 0, -20), (3, 0, -10), (0, 0, 0), (2, 0, 14)], [9, 9, 5.5, .3], 24, ax))
    q = [v.mesh(f.D, M["ame"], 40000), v.mesh(g.D, M["clair"], 12000)]
    place(q[0], (0, -5, 0), (0, 0, 0), .92)
    place(q[1], (0, -11.5, 0), (0, 0, 0), .92)
    o += q
    pose(o, (0, 0, 0), (0, 0, 0), .98)
    pose(o, (0, 0, 0), (7, 0, -20))
    vue(55, 34)
    lumiere((1, .92, .84), 3.0, (1, .34, .06), 8, (1, .55, .20), 7, (.10, .085, .11))
    point((0, -28, 0), (1, .32, .05), 26, 6)
    im = photo(o)
    T = Toile()
    fond(T, (.012, .004, .008), (.095, .018, .014), (.80, .14, .012), (0, 0), 1.1, .9, 6, "spirale", 1.3)
    r = np.random.default_rng(2)
    L = []
    for i in range(22):                                     # couronne de flammes derriere
        a = math.radians(i * 360 / 22 + r.normal() * 5)
        q = np.array((math.cos(a), math.sin(a))) * .74
        u = np.array((math.cos(a) * .55, math.sin(a) * .55 + .55)) * r.uniform(.32, .55)
        w = np.array((-u[1], u[0])) * r.choice((-1, 1)) * .25
        L.append(([q, q + u * .4 + w * .4, q + u * .72 - w * .3, q + u + w * .3], [.12, .13, .06, .004]))
    feu(T, L, seed=4, ond=.09, k=.95)
    sujet(T, im, (2.8, .85, .12), (3.0, 1.1, .22), 1.35, .7, 1.0)
    halo(T, proj([(0, -14, -4)])[0], .34, (1.7, .50, .05), .55, 1.6)
    etincelles(T, 50, (0, 0), 1.3, FEU, 5, 90, .8, .006, .06, 2.2)
    fini(T, "B0")


def b1():
    """Embleme de maree."""
    base()
    gemme("ame", (.004, .035, .20), (.04, .36, 1.0), (.66, .93, 1), 2.2, .05, .05, .8)
    o = medaillon("dsteel", "silver")
    for i in range(3):                                      # trois vagues qui s'enroulent
        a0 = i * 2 * PI / 3 + .5
        t = np.linspace(0, 1, 60)
        a = a0 + t * 3.5
        r = 32 * (1 - t) ** .9 + 3.5 * (1 - t) + 3
        P = np.stack([np.cos(a) * r, -6 - 7 * t, np.sin(a) * r], 1)
        w = 9.8 * np.interp(t, [0, .10, .35, .7, 1], [.05, .55, 1, .72, .25])
        q = tube(P, w, 16, M["ame"])
        Z = getV(q)
        c = np.repeat(P, 17, 0)
        k = min(len(Z), len(c))
        an = np.tile(np.arange(17) / 16 * 2 * PI, 60)
        N = getN(q)
        Z[:k] += N[:k] * (.13 * np.sin(an[:k] * 4 + np.repeat(t, 17)[:k] * 9) * np.repeat(w, 17)[:k])[:, None]
        setV(q, Z)
        o.append(q)
        for j_ in range(5):                                 # doigts d'ecume sur la crete
            u = .16 + j_ * .09
            p, n = P[int(u * 59)], np.array((math.cos(a[int(u * 59)]), 0, math.sin(a[int(u * 59)])))
            tg = np.array((-n[2], 0, n[0]))
            ww = w[int(u * 59)]
            o.append(tu([p + n * ww * .7, p + n * ww * 1.35 + tg * 2, p + n * ww * 1.45 + tg * 6.5], [2.4, 1.9, .2], 8, "ecume", 12)) if "ecume" in M else None
    o.append(H.blob((0, -15, 0), (5.2, 5.2, 5.2), "ame", sub=4))
    pose(o, (0, 0, 0), (7, 0, 20), .98)
    vue(55, 34)
    lumiere((.95, .98, 1), 2.8, (.15, .50, 1), 8, (.35, .80, 1), 7, (.075, .10, .16))
    point((0, -30, 0), (.10, .42, 1), 20, 6)
    im = photo(o)
    T = Toile()
    fond(T, (.004, .009, .020), (.018, .060, .130), (.08, .36, .90), (0, 0), 1.1, .9, 6, "spirale", 1.6)
    PAL = [(0, (.004, .03, .10)), (.3, (.02, .16, .55)), (.6, (.10, .60, 1.5)), (.85, (.55, 1.4, 2.2)), (1, (1.5, 2.3, 2.8))]
    r = np.random.default_rng(3)
    L = []
    for i in range(20):                                     # gerbes d'eau en couronne
        a = math.radians(i * 18 + r.normal() * 4)
        n, t_ = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        q = n * .74
        l = r.uniform(.20, .42)
        L.append(([q, q + n * l * .45 + t_ * l * .25, q + n * l * .75 + t_ * l * .75, q + n * l * .70 + t_ * l * 1.3], [.10, .11, .06, .006]))
    feu(T, L, PAL, 5, .05, .95, 3.0, .35, .5)
    sujet(T, im, (.5, 1.5, 3.0), (.7, 1.8, 3.0), 1.3, .7, 1.1)
    halo(T, (0, 0), .28, (.35, 1.1, 2.0), .5, 1.6)
    for i in range(36):                                     # gouttelettes
        a, q = r.uniform(0, 2 * PI), r.uniform(.72, 1.15)
        halo(T, (math.cos(a) * q, math.sin(a) * q), r.uniform(.008, .020), (.9, 2.0, 3.0), 1.1, 2.4)
    fini(T, "B1")


def b3():
    """Embleme des autels : un cristal de lune serre entre deux crocs."""
    base()
    gemme("ame", (.05, .015, .20), (.34, .17, 1.0), (.88, .78, 1), 2.4, .05, .05, .8)
    o = medaillon("dsteel", "silver")
    c = lathe([(.01, -25), (8.5, -6), (10.5, 3), (.01, 27)], 6, M["ame"], smooth=False)
    o.append(place(c, (0, -13, 0), (0, 0, 14), (1, .8, 1)))
    for s in (-1, 1):
        for k, (r, w, y) in enumerate(((27, 5.4, -10), (19, 2.6, -12))):
            t = np.linspace(0, 1, 40)
            a = math.radians(90) + s * np.radians(28 + 128 * t)
            q = np.stack([np.cos(a) * r * (1 - .10 * np.sin(t * PI)), np.full(40, float(y)) - 3 * np.sin(t * PI), np.sin(a) * r], 1)
            o.append(tube(q, w * np.sin(np.clip(t * .94 + .03, 0, 1) * PI) ** .75 + .12, 14, M["silver" if k == 0 else "ame"]))
    pose(o, (0, 0, 0), (7, 0, 12), .98)
    vue(55, 34)
    lumiere((.97, .95, 1), 2.8, (.42, .20, 1), 8, (.70, .55, 1), 7, (.10, .08, .17))
    point((0, -30, 0), (.42, .22, 1), 20, 6)
    im = photo(o)
    T = Toile()
    fond(T, (.010, .005, .022), (.050, .024, .130), (.34, .16, .90), (0, 0), 1.1, .9, 9, "spirale", 1.6)
    PAL = teinte((.55, .32, 1.0))
    r = np.random.default_rng(8)
    L = []
    for i in range(16):
        a = math.radians(i * 22.5 + r.normal() * 3)
        n = np.array((math.cos(a), math.sin(a)))
        l = r.uniform(.22, .48)
        L.append(([n * .74, n * (.74 + l * .4), n * (.74 + l * .8), n * (.74 + l)], [.055, .045, .022, .004]))
    feu(T, L, PAL, 7, .05, .95, 3.0, .35, .5)
    sujet(T, im, (1.3, .7, 3.0), (1.6, 1.0, 3.0), 1.3, .7, 1.1)
    halo(T, (0, 0), .28, (.9, .5, 2.0), .5, 1.6)
    for i in range(30):
        a, q = r.uniform(0, 2 * PI), r.uniform(.72, 1.15)
        halo(T, (math.cos(a) * q, math.sin(a) * q), r.uniform(.008, .018), (1.9, 1.4, 3.0), 1.1, 2.4)
    fini(T, "B3")


def b2():
    """Benediction de l'araignee."""
    base(ame=((.35, 1.0, .12), dict(glow=1, hi=1.8)), soie=((.40, .85, .28), dict(glow=1, lo=.6, hi=1.4)))
    mk("carap", (.030, .024, .038), .26, .1, lo=.4, hi=3.0, edge=2.2, scale=.05, ao=10, bump=.5, bump_scale=.4, cavity=.9)
    gemme("venin", (.02, .14, .004), (.32, .95, .06), (.88, 1, .55), 2.6)
    M["ame"] = M["venin"]
    o = medaillon()
    for i in range(12):                                     # toile
        a = i * PI / 6
        o.append(tu([(math.cos(a) * 3, -2.5, math.sin(a) * 3), (math.cos(a) * 36, -4.0, math.sin(a) * 36)], .48, 6, "soie"))
        for r in (9, 16, 23, 30):
            b = a + PI / 6
            p, q = np.array((math.cos(a) * r, -3, math.sin(a) * r)), np.array((math.cos(b) * r, -3, math.sin(b) * r))
            o.append(tu([p, (p + q) / 2 * .90, q], .40, 5, "soie", 8))
    z = []
    ab = H.blob((0, -13, -11), (13.0, 11.0, 15.5), "carap", sub=5)
    displace_(ab, 1.4, 6)
    z.append(ab)
    z.append(displace_(H.blob((0, -13, 8.5), (8.6, 7.5, 8.2), "carap", sub=4), .9, 4))
    z.append(displace_(H.blob((0, -14.5, 16.5), (6.0, 5.6, 5.0), "carap", sub=4), .6, 3))
    for x, zz, r in ((-2.4, 19.0, 1.5), (2.4, 19.0, 1.5), (-4.4, 17.0, 1.1), (4.4, 17.0, 1.1), (-1.2, 16.0, .9), (1.2, 16.0, .9)):
        z.append(H.blob((x, -19.0 + abs(x) * .28, zz), r, "venin", sub=2))
    for s in (1, -1):
        z.append(tu([(s * 2.4, -17, 20), (s * 4.4, -20, 25), (s * 1.6, -21, 29.5)], [2.0, 1.6, .15], 8, "carap", 14))
        for i, (a, l) in enumerate(((58, 41), (22, 37), (-18, 37), (-52, 43))):       # pattes coudees
            q = math.radians(a)
            c, d = math.cos(q) * s, math.sin(q)
            h = np.array((s * 6.5, -13, 9 - i * 2.2))
            k = h + np.array((c * l * .44, -10, d * l * .44 + 5))
            t = h + np.array((c * l * .80, -4, d * l * .86))
            f = h + np.array((c * l * 1.02, 6, d * l * 1.14 - 3))
            z.append(tu([h, (h + k) / 2 + (0, -2, 1.5), k, (k + t) / 2, t, f], [2.7, 2.9, 2.1, 1.9, 1.3, .15], 10, "carap", 34))
            z.append(H.blob(tuple(k), 2.6, "carap", sub=3))
    # marque de venin sur le dos : sablier
    sa = [(-5.5, 9), (5.5, 9), (1.2, 0), (5.5, -9), (-5.5, -9), (-1.2, 0)]
    m = relief([(x, zz) for x, zz in sa][::-1], 1.6, "venin", .8, .35, base_=1.0, faces=4000)
    P = getV(m)
    P[:, 1] = P[:, 1] - 13 - 11.2 * np.sqrt(np.clip(1 - (P[:, 0] / 13) ** 2 - (P[:, 2] / 15.5) ** 2, .1, 1))
    P[:, 2] -= 11
    setV(m, P)
    z.append(m)
    pose(o + z, (0, 0, 0), (7, 0, -18), .98)
    vue(55, 34)
    lumiere((1, 1, .90), 2.6, (.45, 1, .18), 9, (.65, 1, .35), 8, (.080, .11, .075))
    point((0, 4, 0), (.4, 1, .12), 10, 4)
    im, iz = photo(o), photo(z)
    T = Toile()
    fond(T, (.004, .009, .006), (.020, .055, .020), (.20, .66, .06), (0, 0), 1.2, .95, 6, "spirale", 1.2)
    rayons(T, (0, 0), (.6, 1.9, .2), 1.2, 4, 5, 1.2)
    fumee(T, sstep(.60, .85, np.hypot(X, Y) + .15 * bruit(X * 2, Y * 2, 3, 3)) * .9, (.004, .010, .003), (.045, .130, .018), 5, 1.8, (0, 1), .80, .6)
    sujet(T, im, (1.0, 2.4, .5), (1.1, 2.5, .6), 1.25, .6, 1.0)
    halo(T, (0, 0), .50, (.50, 1.7, .14), 1.05, 2.2)
    sujet(T, iz, (1.2, 3.0, .5), (1.2, 3.0, .5), .62, 1.0, 1.2, .8, .8)
    etincelles(T, 40, (0, 0), 1.2, (.55, 1, .30), 5, 90, .9, .006, .03, 2.2, .5)
    fini(T, "B2")


def crane_hd(mat="bone", s=3.5, ouvert=1.0):
    """Crane humain detaille : orbites, os malaires, dents, machoire, sutures."""
    v = Vol((-9.8 * s, -12.5 * s, -15.5 * s), (9.8 * s, 12.5 * s, 13 * s), .19 * s)
    E = lambda c, r, R=None: ell(np.array(c, float) * s, np.array(r if not np.isscalar(r) else (r, r, r), float) * s, R)
    Li = lambda p, r, n=None: limb([tuple(np.array(q, float) * s) for q in p], [q * s for q in r], n)
    v.add(E((0, 2, 4), (7.3, 9.2, 7.7)))
    v.add(E((0, -3.6, 4.4), (6.1, 4.6, 5.2)), 2.0 * s)
    v.add(E((0, -4.6, -3.6), (3.9, 3.6, 3.6)), 1.6 * s)
    v.add(mir(Li([(6.9, .5, -1.2), (6.1, -4.6, -2.0), (3.6, -7.4, -2.9)], [.6, 1.05, 1.15])), .9 * s)
    v.add(mir(Li([(6.2, -5.2, 1.7), (3.4, -8.3, 2.0), (.8, -8.3, .9)], [.8, 1.0, .75])), .9 * s)
    v.sub(mir(E((8.2, -2.6, 1.6), (1.7, 3.6, 3.0))), .8 * s)
    for q in (1, -1):
        v.sub(E((q * 3.05, -8.7, -.55), (2.35, 3.6, 1.95), rot(0, q * 14, q * 12)), .35 * s)
    v.sub(mir(E((.55, -8.8, -3.5), (.72, 2.4, 1.35))), .25 * s)
    v.sub(E((0, -8.9, -2.3), (.55, 2.0, .9)), .3 * s)
    v.sub(mir(E((3.9, -7.6, -5.6), (1.1, 1.5, 1.5))), .7 * s)
    v.add(E((0, -5.3, -6.1), (3.4, 2.9, 1.1)), .6 * s)
    m = v.new()
    b = -ouvert
    m.add(mir(Li([(5.7, .2, -2.6), (5.3, -1.6, -7.6 + b * .4), (3.6, -5.0, -10.9 + b), (1.2, -7.1, -11.6 + b)], [1.25, 1.65, 1.45, 1.35])))
    m.add(E((0, -7.2, -11.7 + b), (1.8, 1.25, 1.35)), .8 * s)
    v.D = smin(v.D, m.D, .8 * s).astype(np.float32)
    for i in range(8):                                      # dents
        x = -3.15 + i * .9
        k = .50 if 1 < i < 6 else .44
        y = -8.15 + x * x * .17
        v.add(Li([(x, y + .3, -6.5), (x, y, -7.9 - (.35 if i in (2, 5) else 0))], [k, k * .82]), .12 * s)
        v.add(Li([(x * .95, y + .75, -10.6 + b), (x * .95, y + .45, -9.3 + b)], [k * .95, k * .75]), .12 * s)
    r = np.random.default_rng(4)
    for p in ([(3, -2, 14), (2, -5, 14), (3.4, -7, 14), (2.8, -9.4, 9)], [(-4, 3, 14), (-5, -1, 14), (-4.0, -4, 14)], [(5.6, -3, 14), (4.6, -5, 14), (5.4, -7, 12)]):     # felures
        S_ = v.onto(v.D, [tuple(np.array(q, float) * s) for q in p], (0, 0, -1), 0, 60)
        v.sub(limb([tuple(q) for q in S_], [.10 * s, .26 * s, .22 * s, .06 * s]), .15 * s)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3) / s
    v.D = (v.D + s * (.16 * np.abs(fbm(P / 1.5, 3, 4)) - .16 * fbm(P / 3.0, 3, 7)).reshape(v.n)).astype(np.float32)
    return v.mesh(v.D, M[mat], 60000)


def transforme(im, k, dx, dy):
    """Copie d'une prise de vue, reduite de k et deplacee : echo de mouvement."""
    x, y = (X - dx) / k, (Y - dy) / k
    i, j_ = np.clip(((y + 1) / 2 * S).astype(int), 0, S - 1), np.clip(((x + 1) / 2 * S).astype(int), 0, S - 1)
    h = (np.abs(x) < 1) & (np.abs(y) < 1)
    A = Img()
    A.a, A.C, A.N = im.a[i, j_] * h, im.C[i, j_], im.N[i, j_]
    return A


# ================================================================== Planches et lancement
ICONES = {"A00": a00, "A01": a01, "A02": a02, "A03": a03, "A10": a10, "A11": a11, "A12": a12, "A13": a13, "A20": a20, "A21": a21, "A22": a22, "A23": a23,
          "A30": a30, "A31": a31, "A32": a32, "A33": a33, "A40": a40, "A41": a41, "A42": a42, "A43": a43, "A50": a50, "A51": a51, "A52": a52, "A53": a53,
          "I0": i00, "I1": i01, "I2": i02, "I3": i03, "I4": i04, "I5": i05, "I6": i06, "I7": i07, "I8": i08, "I9": i09, "I10": i10, "I11": i11, "I12": i12, "I13": i13, "I14": i14,
          "S0": s0, "S1": s1, "B0": b0, "B1": b1, "B2": b2, "B3": b3}
TRAVAUX = {"kaldor": "A00 A01 A03", "sylve": "A10 A11 A12 A13", "ignara": "A20 A21 A22 A23", "gorn": "A30 A32 A33", "vesper": "A40 A43", "elwen": "A50 A51 A52 A53",
           "bustes0": "A02 A31", "bustes1": "A41 A42", "objets0": "I0 I1 I2 I3 I4", "objets1": "I5 I6 I7 I8 I9", "objets2": "I10 I11 I12 I13 I14", "divers": "S0 S1 B0 B1 B2 B3"}


def charge(nom):
    f = os.path.join(OUT, "T_UI_%s.png" % nom)
    if not os.path.exists(f):
        return np.zeros((256, 256, 3), np.float32)
    im = bpy.data.images.load(f, check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    A = pixels(im)[..., :3].copy()
    bpy.data.images.remove(im)
    return A


def reduit(A, n):
    """Reduction par moyenne de surface (ce que fait l'interface avec ses mipmaps)."""
    m = A.shape[0]
    W = np.zeros((n, m), np.float32)
    for i in range(n):
        a, b = i * m / n, (i + 1) * m / n
        for j_ in range(int(a), min(m, int(math.ceil(b)))):
            W[i, j_] = min(b, j_ + 1) - max(a, j_)
    W /= W.sum(1)[:, None]
    return np.einsum("lk,ikc->ilc", W, np.einsum("ij,jkc->ikc", W, A))


def bande_(noms, sortie, cols=None, g=256):
    """Chaque icone en grand, puis a 66 et 40 pixels dessous."""
    cols = cols or len(noms)
    h = g + 76
    n = -(-len(noms) // cols)
    F = np.full((n * h, cols * (g + 6), 3), .045, np.float32)
    for k, nom in enumerate(noms):
        A = charge(nom)
        y, x = (n - 1 - k // cols) * h, (k % cols) * (g + 6)
        F[y + 74:y + 74 + g, x:x + g] = A if g == 256 else reduit(A, g)
        F[y + 5:y + 71, x + 20:x + 86] = reduit(A, 66)
        F[y + 18:y + 58, x + 106:x + 146] = reduit(A, 40)
    save_png("icones_" + sortie, F, folder=PREVIEW)


def planche():
    reset()
    N = list(ICONES)
    bande_(N, "planche", 8, 200)
    F = np.full((6 * 72 + 6, 8 * 72 + 6, 3), .045, np.float32)
    G = np.full((6 * 46 + 6, 8 * 46 + 6, 3), .045, np.float32)
    for k, n in enumerate(N):
        A = charge(n)
        i, j_ = 5 - k // 8, k % 8
        F[6 + i * 72:72 + i * 72, 6 + j_ * 72:72 + j_ * 72] = reduit(A, 66)
        G[6 + i * 46:46 + i * 46, 6 + j_ * 46:46 + j_ * 46] = reduit(A, 40)
    save_png("icones_66", F, folder=PREVIEW)
    save_png("icones_40", G, folder=PREVIEW)
    log("planche", len(N))


if __name__ == "__main__":
    for quoi in sys.argv[sys.argv.index("--") + 1:]:
        if quoi == "planche":
            planche()
            continue
        if quoi.startswith("groupe="):
            reset()
            bande_(quoi[7:].split(","), "groupe", 4)
            continue
        noms = TRAVAUX[quoi].split() if quoi in TRAVAUX else [quoi]
        for n in noms:
            try:
                ICONES[n]()
            except Exception:
                import traceback
                traceback.print_exc()
                log("Error", n)
        bande_(noms, quoi)
    log("FINI")
