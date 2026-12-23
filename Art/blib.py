"""Atelier commun aux scripts Blender de Moba Arena.

Conventions : 1 unite Blender = 1 cm Unreal, Z vers le haut, avant = +X.
Blender est main droite, Unreal main gauche : l'export inverse Y (gauche/droite).
"""
import math
import os
import struct
import sys
import time

import bmesh
import bpy
import numpy as np

import peintre

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "Saved", "Art")
PREVIEW = os.path.join(OUT, "preview")
os.makedirs(PREVIEW, exist_ok=True)
T0 = time.time()


def log(*a):
    print("[ART %5.1fs]" % (time.time() - T0), *a, flush=True)


# ------------------------------------------------------------------ Scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            p.compute_device_type = kind
            p.get_devices()
            on = False
            for d in p.devices:
                d.use = d.type == kind
                on |= d.use
            if on:
                s.cycles.device = "GPU"
                break
        except Exception as e:
            log("carte graphique", kind, e)
    s.cycles.samples = 32
    s.cycles.use_denoising = False
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("W")
    s.world = w
    return s


# ------------------------------------------------------------------ Bruits (numpy, periodiques si besoin)
_G = np.array([(1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0), (1, 0, 1), (-1, 0, 1), (1, 0, -1), (-1, 0, -1),
               (0, 1, 1), (0, -1, 1), (0, 1, -1), (0, -1, -1), (1, 1, 0), (-1, 1, 0), (0, -1, 1), (0, -1, -1)], np.float32)


def _h(x, y, z, seed):
    with np.errstate(over="ignore"):
        h = x.astype(np.uint32) * np.uint32(374761393) + y.astype(np.uint32) * np.uint32(668265263) + z.astype(np.uint32) * np.uint32(2246822519) + np.uint32((seed * 3266489917) & 0xffffffff)
        h = (h ^ (h >> np.uint32(13))) * np.uint32(1274126177)
        return h ^ (h >> np.uint32(16))


def perlin(P, seed=0, period=None):
    """P (N,3) -> bruit de gradient dans [-1, 1] environ."""
    P = np.asarray(P, np.float32)
    i = np.floor(P).astype(np.int64)
    f = P - i
    u = f * f * f * (f * (f * 6 - 15) + 10)
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                c = i + (dx, dy, dz)
                if period:
                    c = np.mod(c, period)
                g = _G[_h(c[:, 0], c[:, 1], c[:, 2], seed) & np.uint32(15)]
                d = (g * (f - (dx, dy, dz))).sum(1)
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                r = r + d * w
    return r


def fbm(P, octaves=4, seed=0, period=None, gain=.5, ridged=False):
    s, a, t, P = 0, 1.0, 0.0, np.asarray(P, np.float32)
    for o in range(octaves):
        n = perlin(P * 2 ** o, seed + o * 17, period * 2 ** o if period else None)
        s = s + (1 - 2 * np.abs(n) if ridged else n) * a
        t += a
        a *= gain
    return s / t


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def peins_sommets(V, N, C, pas=11.0, seed=0, etire=(1, 1, .42), force=1.0):
    """Coups de pinceau sur une couleur par sommet : plans francs, ombres froides, lumieres chaudes."""
    from mathutils.kdtree import KDTree
    r = np.random.default_rng(seed)
    P = np.asarray(V, float) * etire
    P = P + r.normal(size=P.shape) * pas * .05
    N = np.asarray(N, float)
    # centres espaces : une grille grossiere garde un sommet par case
    k = np.unique(np.floor(P / pas).astype(np.int64), axis=0, return_index=True)[1]
    K = KDTree(len(k))
    for i, q in enumerate(P[k]):
        K.insert(q, i)
    K.balance()
    I = np.fromiter((K.find(q)[1] for q in P), int, len(P))
    n = len(k)
    c = np.maximum(np.bincount(I, minlength=n), 1)
    M_ = np.stack([np.bincount(I, N[:, a], n) / c for a in range(3)], 1)
    M_ /= np.linalg.norm(M_, axis=1)[:, None] + 1e-6
    T = np.stack([np.bincount(I, C[:, a], n) / c for a in range(3)], 1)[I]
    l = M_[I] @ (np.array((-.42, .40, .81)))
    l = l + r.normal(size=n)[I] * .05
    h, s = sstep(.25, .85, l)[:, None], sstep(.10, -.65, l)[:, None]
    Q = C + (T - C) * .30 * force
    Q = Q * (1 + h * np.array((.75, .58, .36)) * force) * (1 - s * np.array((.52, .48, .28)) * force)
    return Q * (1 + r.normal(size=n)[I] * .045 * force)[:, None]


# ------------------------------------------------------------------ Maillages
def mesh(name, V, F, mat=None, smooth=True, uv=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F])
    if uv is not None:
        lay = me.uv_layers.new(name="UV")
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", idx)
        lay.data.foreach_set("uv", np.asarray(uv, np.float32)[idx].ravel())
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if mat:
        me.materials.append(mat)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    return o


def getV(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def setV(o, P):
    o.data.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    o.data.update()


def getN(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("normal", a)
    return a.reshape(-1, 3)


def only(*obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]


def apply_mod(o, kind, **kw):
    m = o.modifiers.new("m", kind)
    for k, v in kw.items():
        setattr(m, k, v)
    only(o)
    bpy.ops.object.modifier_apply(modifier=m.name)
    return o


def join(obs, name):
    obs = [o for o in obs if o]
    # Les reliefs par sommet doivent exister partout avant la fusion
    keys = {a.name for o in obs for a in o.data.color_attributes}
    for o in obs:
        for k in keys:
            if k not in o.data.color_attributes:
                set_col(o, k, np.ones((len(o.data.vertices), 4), np.float32) * .5)
        if not o.data.uv_layers:
            o.data.uv_layers.new(name="UV")
    only(*obs)
    if len(obs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def set_col(o, name, C):
    a = o.data.color_attributes.get(name) or o.data.color_attributes.new(name=name, type="FLOAT_COLOR", domain="POINT")
    C = np.asarray(C, np.float32)
    if C.ndim == 1:
        C = np.stack([C, C, C, np.ones_like(C)], 1)
    a.data.foreach_set("color", C.ravel())


def get_col(o, name):
    a = o.data.color_attributes[name]
    C = np.empty(len(a.data) * 4, np.float32)
    a.data.foreach_get("color", C)
    return C.reshape(-1, 4)


def rot(rx=0, ry=0, rz=0):
    """Matrice 3x3, degres, ordre X puis Y puis Z."""
    a, b, c = (math.radians(q) for q in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def place(o, loc=(0, 0, 0), r=(0, 0, 0), s=1.0):
    P = getV(o) * np.asarray(s, np.float32)
    setV(o, P @ rot(*r).T + np.asarray(loc))
    return o


def copy(o):
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.collection.objects.link(c)
    return c


def grid_box(n):
    """Cube unite [-.5,.5] soude et subdivise n fois par arete."""
    m, V, F, seen = n + 1, [], [], {}
    for ax in range(3):
        for s in (0, m):
            idx = {}
            for i in range(m + 1):
                for j in range(m + 1):
                    k = [0, 0, 0]
                    k[ax], k[(ax + 1) % 3], k[(ax + 2) % 3] = s, i, j
                    k = tuple(k)
                    if k not in seen:
                        seen[k] = len(V)
                        V.append(tuple(q / m - .5 for q in k))
                    idx[i, j] = seen[k]
            for i in range(m):
                for j in range(m):
                    q = (idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1])
                    F.append(q if s else q[::-1])
    return mesh("bloc", V, F)


def cut(P, n, d, soft=.03):
    """Taille a plat : ramene derriere le plan n.x = d tout ce qui depasse (arete adoucie)."""
    n = np.asarray(n, np.float32)
    n = n / np.linalg.norm(n)
    q = P @ n - d
    e = np.where(q > soft, q, np.where(q < -soft, 0, (q + soft) ** 2 / (4 * soft)))
    return P - n * e[:, None]


def chiseled(P, r, k, lo, hi, soft, up=.0):
    for _ in range(k):
        n = r.normal(size=3)
        n[2] *= 1 - up
        P = cut(P, n, r.uniform(lo, hi), soft)
    return P


def tube(path, radii, seg=12, mat=None, name="tube", vscale=1.0, cap=True, wob=0.0, seed=0):
    """Tube lisse a rayon variable, UV deroulees (u autour, v le long)."""
    P = np.asarray(path, np.float32)
    R = np.asarray(radii, np.float32)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    ref = np.array([0, 0, 1.0]) if abs(T[0][2]) < .9 else np.array([1.0, 0, 0])
    N = np.cross(T[0], ref)
    N /= np.linalg.norm(N)
    V, UV, F = [], [], []
    dist = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    circ = 2 * math.pi * max(R.max(), 1e-3)
    for i in range(len(P)):
        N = N - T[i] * np.dot(N, T[i])
        N /= np.linalg.norm(N) + 1e-9
        B = np.cross(T[i], N)
        for k in range(seg + 1):
            a = 2 * math.pi * k / seg
            V.append(P[i] + (N * math.cos(a) + B * math.sin(a)) * R[i])
            UV.append((k / seg * max(1, round(circ / 100 * vscale)), dist[i] / 100 * vscale))
    s = seg + 1
    for i in range(len(P) - 1):
        for k in range(seg):
            F.append((i * s + k, i * s + k + 1, (i + 1) * s + k + 1, (i + 1) * s + k))
    if cap:
        for i, rev in ((0, True), (len(P) - 1, False)):
            c = len(V)
            V.append(P[i] + T[i] * (-R[i] if rev else R[i]) * .35)
            UV.append((.5, dist[i] / 100 * vscale))
            for k in range(seg):
                a, b = i * s + k, i * s + k + 1
                F.append((b, a, c) if rev else (a, b, c))
    o = mesh(name, V, F, mat, uv=UV)
    if wob:
        Q = getV(o)
        setV(o, Q + getN(o) * (fbm(Q / (R.max() * 1.6), 3, seed) * wob)[:, None])
    return o


def spline(pts, n):
    """Courbe lisse passant par les points."""
    P = np.asarray(pts, np.float64)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    m = len(P) - 3
    for t in np.linspace(0, m - 1e-6, n):
        i = int(t)
        u = t - i
        a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append(.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3))
    return np.array(out)


def lathe(profile, seg=48, mat=None, name="lathe", squash=1.0, smooth=True, cap=True):
    """Revolution autour de Z ; profile = [(rayon, z)]."""
    V, F = [], []
    n = len(profile)
    for r, z in profile:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            V.append((math.cos(a) * r, math.sin(a) * r * squash, z))
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F.append((a, b, b + seg, a + seg))
    if cap and profile[0][0] > 1e-3:
        F.append(tuple(range(seg))[::-1])
    if cap and profile[-1][0] > 1e-3:
        F.append(tuple(range((n - 1) * seg, n * seg)))
    return mesh(name, V, F, mat, smooth)


def ico(sub=5, mat=None, name="ico"):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1)
    o = bpy.context.object
    o.name = name
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    if mat:
        o.data.materials.append(mat)
    return o


def rock(seed, size=(100, 100, 80), cuts=26, sub=5, lo=.50, hi=.92, soft=.035, rough=.035, mat=None):
    """Rocher taille en facettes nettes puis erode."""
    r = np.random.default_rng(seed)
    o = ico(sub, mat, "rock")
    P = getV(o)
    P = P * (1 + .16 * fbm(P * 1.3 + seed * 3.1, 2, seed))[:, None]
    P = chiseled(P, r, cuts, lo, hi, soft)
    P /= np.abs(P).max(0)
    n = P / (np.linalg.norm(P, axis=1)[:, None] + 1e-6)
    P = P + n * (fbm(P * 3.2 + seed, 4, seed + 5) * rough - np.clip(fbm(P * 2.1 + 9, 3, seed + 9, ridged=True) - .62, 0, 1) * rough * 3.2)[:, None]
    setV(o, P * np.asarray(size) * .5)
    return o


def block(w, d, h, seed, mat=None, n=9, wear=1.0):
    """Bloc de pierre taillee puis abimee : aretes emoussees, coins arraches, morsures creuses, faces gauchies. Pose sur z=0."""
    r = np.random.default_rng(seed)
    vieux = wear >= .75 and min(w, d, h) > 5
    if vieux:
        n = int(n * 1.6) + 2
    o = grid_box(n)
    S = np.array([w, d, h], np.float32)
    P = getV(o) * S
    m = min(w, d, h)
    b = m * .07 * wear
    for ax in range(3):
        for bx in range(ax + 1, 3):
            for sa in (-1, 1):
                for sb in (-1, 1):
                    q = np.zeros(3)
                    q[ax], q[bx] = sa, sb
                    P = cut(P, q, ((S[ax] + S[bx]) / 2 - b * r.uniform(.8, 1.9)) / math.sqrt(2), b * .35)
    if vieux:                                               # jamais d'equerre : le bloc a bouge et s'est tasse
        P = P * (1 + (P[:, [1, 2, 0]] / S[[1, 2, 0]]) * r.normal(0, .022, 3) * wear)
    for _ in range(int(7 * wear) if vieux else int(5 * wear)):
        q = np.sign(r.normal(size=3)) * r.uniform(.5, 1.0, 3)
        q /= np.linalg.norm(q)
        P = cut(P, q, float(np.abs(q) @ S) / 2 - m * r.uniform(.10, .26) * wear, b * .3)
    if vieux:                                               # morsures : la pierre a eclate vers l'interieur
        L = np.sort(S)[1]
        for _ in range(r.poisson(1.5 * wear)):
            q = np.sign(r.normal(size=3)) * (1, 1, 1 if r.random() < .8 else -1)
            k = int(r.integers(3))
            q[k] *= r.uniform(-1, 1) if r.random() < .6 else 1       # sur une arete ou sur un coin
            R = float(np.clip(m * r.uniform(.26, .62), 0, L * .42))
            c = q * S / 2 + np.sign(q) * R * r.uniform(.30, .62) * (np.arange(3) != k)
            v = P - c
            l = np.linalg.norm(v, axis=1) + 1e-6
            Rl = R * (1 + .30 * fbm(v / l[:, None] * 2.1 + seed, 3, seed + 3))
            P = np.where((l < Rl)[:, None], c + v / l[:, None] * Rl[:, None], P)
            P = np.clip(P, -S * .53, S * .53)
    P = P + getN(o) * (fbm(P / m * 2.2 + seed, 4, seed) * m * (.040 if vieux else .028) * wear)[:, None]
    P[:, 2] += h / 2
    setV(o, P)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    if mat:
        o.data.materials.append(mat)
    set_col(o, "tint", np.full(len(P), r.uniform(.15, .85), np.float32))
    return o


def vecu(o, seed, dz=1.6, pente=.014, tasse=.18, morsures=2, R=(7, 20)):
    """Pierre qui a vecu : tassee, de travers, bord du dessus mordu par endroits."""
    g = np.random.default_rng(seed * 7919 + 13)
    P = getV(o)
    c = (P.min(0) + P.max(0)) / 2
    haut = P[:, 2] > P[:, 2].max() - 3
    d = np.hypot(*(P - c)[:, :2].T)
    cand = np.nonzero(haut & (d > np.quantile(d[haut], .72)))[0]
    for _ in range(g.poisson(morsures)):
        q = P[g.choice(cand)]
        r = g.uniform(*R)
        u = (q - c) * (1, 1, 0)
        u = u / (np.linalg.norm(u) + 1e-6)
        k = q + u * r * g.uniform(.25, .60) + np.array((0, 0, r * g.uniform(.25, .55)))
        v = P - k
        l = np.linalg.norm(v, axis=1) + 1e-6
        rl = r * (1 + .34 * fbm(v / l[:, None] * 2.3 + seed % 97, 3, seed + 3))
        m = np.where((l < rl)[:, None], k + v / l[:, None] * rl[:, None] - P, 0)
        m = m - u * np.maximum(m @ u, 0)[:, None]             # la morsure creuse, elle ne pousse jamais la pierre dehors
        m[:, 2] = np.minimum(m[:, 2], 0)
        P = P + m
    P[:, 2] += (P[:, 0] - c[0]) * g.normal(0, pente) + (P[:, 1] - c[1]) * g.normal(0, pente) + g.normal(0, dz * .6) - (g.uniform(1.5, 4.5) * dz / 1.6 if g.random() < tasse else 0)
    setV(o, P)
    return o


def fendre(fab, seed, jour=1.0):
    """Meme pierre fabriquee deux fois, chacune gardant un cote d'une cassure rugueuse."""
    g = np.random.default_rng(seed * 6007 + 5)
    ab = [fab(), fab()]
    if ab[0] is None:
        return []
    P = getV(ab[0])
    c, S = (P.min(0) + P.max(0)) / 2, np.ptp(P, axis=0)
    a = (0 if S[0] > S[1] else math.pi / 2) + g.normal() * .45      # en travers du grand cote
    n = np.array((math.cos(a), math.sin(a), g.normal() * .08))
    n /= np.linalg.norm(n)
    d = float(n @ c) + g.uniform(-.20, .20) * float(np.abs(n[:2]) @ S[:2])
    for i, (o, s) in enumerate(zip(ab, (1, -1))):
        P = getV(o)
        onde = lambda Q: n * (fbm(Q / 26 + seed % 91, 3, seed) * 9)[:, None]
        setV(o, P + onde(P))                                 # la cassure serpente
        m = bmesh.new()                                      # tranche nette, sans rien rabattre hors de la pierre
        m.from_mesh(o.data)
        c_ = bmesh.ops.bisect_plane(m, geom=m.verts[:] + m.edges[:] + m.faces[:], dist=1e-4, plane_co=(n * (d - s * jour)).tolist(), plane_no=(n * s).tolist(), clear_outer=True)
        f = bmesh.ops.contextual_create(m, geom=[q for q in c_["geom_cut"] if isinstance(q, bmesh.types.BMEdge)])
        bmesh.ops.triangulate(m, faces=f["faces"])
        m.to_mesh(o.data)
        m.free()
        P = getV(o)
        setV(o, P - onde(P))
        o.data.set_sharp_from_angle(angle=math.radians(27))
        vecu(o, seed * 2 + i, 2.0, .020, .25, 1.2)
    return ab


def curvature(o):
    """Courbure par sommet : > 0 sur les aretes, < 0 dans les creux (normalisee)."""
    P, N = getV(o), getN(o)
    E = np.empty(len(o.data.edges) * 2, np.int32)
    o.data.edges.foreach_get("vertices", E)
    E = E.reshape(-1, 2)
    D = P[E[:, 1]] - P[E[:, 0]]
    L = np.linalg.norm(D, axis=1) + 1e-6
    D = D / L[:, None]
    c = np.zeros(len(P), np.float32)
    k = np.zeros(len(P), np.float32)
    np.add.at(c, E[:, 0], -(D * N[E[:, 0]]).sum(1))
    np.add.at(c, E[:, 1], (D * N[E[:, 1]]).sum(1))
    np.add.at(k, E.ravel(), 1)
    return c / np.maximum(k, 1)


def vertex_ao(o, dist=60, samples=48, name="AO"):
    """Occlusion ambiante cuite dans les sommets (avec tout ce qui est visible autour)."""
    s = bpy.context.scene
    if name not in o.data.color_attributes:
        o.data.color_attributes.new(name=name, type="FLOAT_COLOR", domain="POINT")
    o.data.color_attributes.active_color = o.data.color_attributes[name]
    if not o.data.materials:
        o.data.materials.append(bpy.data.materials.new("tmp"))
    if s.world.light_settings:
        s.world.light_settings.distance = dist
    s.cycles.samples = samples
    only(o)
    bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
    return get_col(o, name)[:, 0]


# ------------------------------------------------------------------ Matieres peintes (Cycles)
class Nodes:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()

    def n(self, kind, **kw):
        x = self.t.nodes.new("ShaderNode" + kind)
        for k, v in kw.items():
            setattr(x, k, v)
        return x

    def l(self, a, b):
        self.t.links.new(a, b)

    def val(self, sock, v):
        """Relie une sortie ou pose une constante."""
        if isinstance(v, bpy.types.NodeSocket):
            self.l(v, sock)
        elif isinstance(v, (tuple, list)) and sock.type == "RGBA" and len(v) == 3:
            sock.default_value = (*v, 1)
        else:
            sock.default_value = v

    def math(self, op, a, b=0.0, c=0.0, clamp=False):
        x = self.n("Math", operation=op, use_clamp=clamp)
        for s, v in zip(x.inputs, (a, b, c)):
            self.val(s, v)
        return x.outputs[0]

    def mix(self, f, a, b, mode="MIX"):
        x = self.n("Mix", data_type="RGBA", blend_type=mode, clamp_factor=True)
        self.val(x.inputs[0], f)
        self.val(x.inputs[6], a)
        self.val(x.inputs[7], b)
        return x.outputs[2]

    def ramp(self, f, lo, hi, a=0.0, b=1.0, smooth=True):
        x = self.n("MapRange", interpolation_type="SMOOTHSTEP" if smooth else "LINEAR", clamp=True) if smooth else self.n("MapRange", clamp=True)
        for s, v in zip(x.inputs, (f, lo, hi, a, b)):
            self.val(s, v)
        return x.outputs[0]

    def noise(self, scale, detail=4, stretch=None, rough=.55, seed=0.0):
        c = self.n("TexCoord").outputs["Object"]
        mp = self.n("Mapping")
        self.l(c, mp.inputs[0])
        mp.inputs["Location"].default_value = (seed * 7.3, seed * 3.1, seed * 5.7)
        mp.inputs["Scale"].default_value = tuple(scale * q for q in (stretch or (1, 1, 1)))
        x = self.n("TexNoise")
        self.l(mp.outputs[0], x.inputs["Vector"])
        x.inputs["Scale"].default_value = 1
        x.inputs["Detail"].default_value = detail
        x.inputs["Roughness"].default_value = rough
        return x.outputs[0]


def paint(name, dark, mid, light, scale=.05, rough=.8, metal=0.0, edge=1.0, cavity=.75, ao=14.0, bump=.35, moss=0.0, team=0.0,
          emis=0.0, grain=.35, streak=None, tint=.0, cool=.35, height=None, edge_col=None, bump_scale=None, edge_r=1.6, cav_col=(.030, .026, .050), doux=0.0, touche=None, genre="auto"):
    """Matiere facon peinture a la main : tons selon un bruit, aretes claires, creux sombres et froids,
    dessus rechauffe, mousse eventuelle. Sorties branchees plus tard par bake()."""
    k = Nodes(name)
    n1 = k.noise(scale, 5, streak)
    n2 = k.noise(scale * 4.3, 4, streak, seed=2)
    v = k.math("ADD", k.math("MULTIPLY", n1, 1 - grain), k.math("MULTIPLY", n2, grain))
    if tint:
        at = k.n("Attribute", attribute_name="tint")
        v = k.math("ADD", v, k.math("MULTIPLY", k.math("SUBTRACT", at.outputs["Fac"], .5), tint))
    v = k.math("ADD", .53, k.math("MULTIPLY", k.math("SUBTRACT", v, .53), .48))      # tons proches : la forme porte le contraste, pas le bruit
    c = k.mix(k.ramp(v, .30, .52), dark, mid)
    c = k.mix(k.ramp(v, .52, .74), c, light)
    geo = k.n("NewGeometry")
    # Aretes : ecart entre normale arrondie et normale reelle
    bv = k.n("Bevel", samples=6)
    bv.inputs["Radius"].default_value = edge_r * peintre.GR.get("arete", 1.0)
    dt = k.n("VectorMath", operation="DOT_PRODUCT")
    k.l(bv.outputs[0], dt.inputs[0])
    k.l(geo.outputs["Normal"], dt.inputs[1])
    pt = k.ramp(geo.outputs["Pointiness"], .515, .60)
    e = k.math("MAXIMUM", k.math("MULTIPLY", k.ramp(k.math("SUBTRACT", 1.0, dt.outputs["Value"]), .010, .13), k.ramp(geo.outputs["Pointiness"], .485, .505)), pt)
    e = k.math("MULTIPLY", e, k.ramp(n2, .25, .50, .70, 1.0))
    # Creux
    a = k.n("AmbientOcclusion", samples=12)
    a.inputs["Distance"].default_value = ao
    occ = k.ramp(a.outputs["AO"], .10, .95, 0, 1, False)
    # Trait sombre des jointures : occlusion tres courte. La lumiere, elle, est posee par le peintre.
    a2 = k.n("AmbientOcclusion", samples=12)
    a2.inputs["Distance"].default_value = max(.6, ao * .13)
    sp = k.n("SeparateXYZ")
    k.l(geo.outputs["Normal"], sp.inputs[0])
    up = sp.outputs[2]
    if height:
        co = k.n("SeparateXYZ")
        k.l(k.n("TexCoord").outputs["Object"], co.inputs[0])
        c = k.mix(k.ramp(co.outputs[2], height[0], height[1], .55, 0), c, k.mix(1.0, c, (.38, .36, .46), "MULTIPLY"))
    if moss:
        mk = k.math("MULTIPLY", k.ramp(up, .25, .85), k.ramp(k.noise(.045, 4, seed=5), .62 - moss * .35, .80 - moss * .30))
        mc = k.mix(k.ramp(n2, .35, .65), (.028, .050, .012), (.115, .165, .035))
        c = k.mix(k.math("MULTIPLY", mk, .92), c, mc)
        e = k.math("MULTIPLY", e, k.math("SUBTRACT", 1.0, mk))
    # Usure : fissures, eclats, rouille, pieces recousues... selon la matiere
    if genre == "auto":
        nom = name.lower()
        genre = None if emis or doux or any(q in nom for q in ("ombre", "coeur", "oeil", "soie", "chapeau", "fourrure", "fur", "hair", "skin", "lash", "iris", "white", "lip")) else "metal" if metal > .35 else "bois" if any(q in nom for q in ("bois", "racine", "ecorce", "wood", "pied", "corne", "horn", "bone", "os")) else "cuir" if any(q in nom for q in ("cuir", "leather")) else "tissu" if streak or any(q in nom for q in ("tissu", "robe", "cloth", "cape")) else "pierre"
    us, rx, mx = None, 0.0, metal
    if genre:
        us, tac = peintre.usure(k, genre, geo.outputs["Normal"], e, occ)
        if tac:
            tm = k.math("MULTIPLY", tac[0], .32 if genre != "tissu" else .22)
            tc = tac[1] or k.mix(1.0, c, k.mix(tac[4], (.42, .46, .62), (1.75, 1.45, 1.05)) if not team else k.mix(tac[4], (.50,) * 3, (1.5,) * 3), "MULTIPLY")
            c = k.mix(tm, c, tc)
            rx = k.math("MULTIPLY", tm, max(0.0, tac[2] - rough))
            mx = k.math("SUBTRACT", metal, k.math("MULTIPLY", tm, max(0.0, metal - tac[3])))
    ce = k.n("CombineColor")
    for s, q in zip(ce.inputs, (k.math("MULTIPLY", e, min(1.0, .62 * edge), clamp=True), a2.outputs["AO"], k.ramp(geo.outputs["Pointiness"], .490, .440))):
        k.val(s, q)
    rg = k.math("ADD", k.math("ADD", rough, rx), k.math("MULTIPLY", k.math("SUBTRACT", n2, .5), .25), clamp=True)
    # Relief fin
    bp = k.n("Bump")
    bp.inputs["Strength"].default_value = bump * .30
    bp.inputs["Distance"].default_value = 1.0
    k.l(k.noise(bump_scale or scale * 5, 5, streak, seed=3), bp.inputs["Height"])
    bs = k.n("BsdfPrincipled")
    k.val(bs.inputs["Base Color"], c)
    k.val(bs.inputs["Roughness"], rg)
    bs.inputs["Metallic"].default_value = metal
    k.l(bp.outputs[0], bs.inputs["Normal"])
    if emis:
        k.val(bs.inputs["Emission Color"], c)
        bs.inputs["Emission Strength"].default_value = emis * 2
    em = k.n("Emission")
    out = k.n("OutputMaterial")
    k.l(bs.outputs[0], out.inputs[0])
    cm = k.n("CombineColor")
    for s, q in zip(cm.inputs, (occ, rg, mx)):
        k.val(s, q)
    ca = k.n("CombineColor")
    for s, q in zip(ca.inputs, (team, emis, doux)):
        k.val(s, q)
    k.m["_"] = 1
    tch = touche or ((1, 1, max(.18, streak[2])) if streak else (1, 1, .55))
    PASS[k.m.name] = {"tree": k.t, "out": out, "bsdf": bs.outputs[0], "em": em, "C": c, "M": cm.outputs[0], "A": ca.outputs[0], "E": ce.outputs[0], "_bs": bs,
                      **peintre.outils(k, bp.outputs[0], tch, (8, 6, 0) if streak else (38, 22, 40))}
    if us:
        # la normale abimee part de la bosse fine, pour que seule la blessure soit ajoutee
        k.l(bp.outputs[0], us["_us"][2].inputs["Normal"])
        PASS[k.m.name].update(us)
    return k.m


PASS = {}


def vc_mat(name="vc", rough=.75, glow=False):
    """Matiere d'apercu pour les maillages peints par sommet (attribut "col")."""
    k = Nodes(name)
    a = k.n("Attribute", attribute_name="col")
    bs, out = k.n("BsdfPrincipled"), k.n("OutputMaterial")
    k.l(a.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    k.l(bs.outputs[0], out.inputs[0])
    return k.m


def vcol(o, C, a=1.0):
    C = np.clip(np.asarray(C, np.float32), 0, 1)
    A = np.broadcast_to(np.asarray(a, np.float32), (len(C),))[:, None]
    set_col(o, "col", np.concatenate([C[:, :3], A], 1))


def set_pass(o, which):
    for m in o.data.materials:
        p = PASS[m.name]
        t = p["tree"]
        if which == "N":
            t.links.new(p["bsdf"], p["out"].inputs[0])
        else:
            t.links.new(p[which], p["em"].inputs[0])
            t.links.new(p["em"].outputs[0], p["out"].inputs[0])


def unwrap(o, angle=60, margin=.004):
    only(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=.2, correct_aspect=True, scale_to_bounds=False)
    try:                                    # rangement serre : deux a trois fois plus de texture utile
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=margin * .5, shape_method="CONCAVE" if len(o.data.polygons) < 60000 else "CONVEX")
    except Exception as e:
        log("rangement", e)
    bpy.ops.object.mode_set(mode="OBJECT")


def pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


def save_png(name, A, srgb=False, folder=None):
    """A (h, w, 3|4), lineaire si srgb=True (converti), valeurs 0..1. Ligne 0 = bas de l'image."""
    A = np.clip(np.asarray(A, np.float32), 0, 1)
    if A.shape[2] == 3:
        A = np.concatenate([A, np.ones_like(A[:, :, :1])], 2)
    A = A.copy()
    if srgb:
        c = A[:, :, :3]
        A[:, :, :3] = np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055)
    h, w = A.shape[:2]
    import zlib
    B = (A[::-1] * 255 + .5).astype(np.uint8)
    raw = np.concatenate([np.zeros((h, 1), np.uint8), B.reshape(h, -1)], 1).tobytes()

    def ch(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    path = os.path.join(folder or OUT, name + ".png")
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 4)) + ch(b"IEND", b""))
    return path


def bake(o, name, res=2048, samples=24, touche=None, avant=(0, 0, 0), pied=None, force=1.0):
    """Cuit les passes brutes, les confie au peintre, puis ecrit couleur (+ equipe), normales, et AO/rugosite/metal/lueur.
    touche : taille des petites touches en cm ; avant : direction de la face ; pied : (z bas, z haut, assombrissement)."""
    s = bpy.context.scene
    s.render.bake.margin = 0
    s.render.bake.use_selected_to_active = False
    P = getV(o)
    dim = float((P.max(0) - P.min(0)).max())
    t = touche or float(np.clip(dim * .014, .9, 9))
    peintre.regle(PASS, o.data.materials, t)
    R = {}

    def passe(which, res_=res):
        img = bpy.data.images.new("bk_" + which, res_, res_, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        for m in o.data.materials:
            tr = PASS[m.name]["tree"]
            x = tr.nodes.get("BK") or tr.nodes.new("ShaderNodeTexImage")
            x.name = "BK"
            x.image = img
            tr.nodes.active = x
        set_pass(o, "N" if which == "N" else which)
        only(o)
        bpy.ops.object.bake(type="NORMAL" if which == "N" else "EMIT")
        a = pixels(img)[:, :, :3].copy()
        bpy.data.images.remove(img)
        return a
    for which in ("P", "O", "S", "C", "M", "A", "E", "U", "W"):
        s.cycles.samples = 1 if which == "P" else (samples * 2 if which in ("M", "E") else 12 if which == "U" else 6)
        R[which] = passe(which)
    log("passes", name, res, "touche %.1f cm" % t)
    C, M, N, ma, nt, n1, n2 = peintre.peins(R, t, avant, pied, force)
    A = peintre.remplit(R["A"], ma)
    # La normale peinte (repere objet) repasse dans Cycles pour devenir une normale tangente
    img = bpy.data.images.new("peint", res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.concatenate([N, np.ones_like(N[:, :, :1])], 2).ravel())
    img.update()
    old = {}
    for m in o.data.materials:
        p = PASS[m.name]
        tr, sock = p["tree"], p["_bs"].inputs["Normal"]
        tr.nodes["PEINT"].image = img
        old[m.name] = sock.links[0].from_socket
        tr.links.new(p["_relais"], sock)
    s.cycles.samples, s.render.bake.margin = 1, 8
    N = passe("N")
    N[:, :, 1] = 1 - N[:, :, 1]  # Unreal : vert inverse
    for m in o.data.materials:
        PASS[m.name]["tree"].links.new(old[m.name], PASS[m.name]["_bs"].inputs["Normal"])
    bpy.data.images.remove(img)
    save_png("T_%s_C" % name, np.concatenate([C, A[:, :, :1]], 2), True)
    save_png("T_%s_N" % name, N)
    save_png("T_%s_M" % name, np.concatenate([M, A[:, :, 1:2]], 2))
    # Les apercus montrent la texture finale
    fin = Nodes("fini")
    bs, out = fin.n("BsdfPrincipled"), fin.n("OutputMaterial")
    im = {}
    for k_, X in (("C", C), ("M", M), ("N", np.concatenate([N[:, :, :1], 1 - N[:, :, 1:2], N[:, :, 2:]], 2)), ("A", A)):
        i = bpy.data.images.new("fin_" + k_, res, res, alpha=False, float_buffer=True)
        i.colorspace_settings.name = "Non-Color"
        i.pixels.foreach_set(np.concatenate([X[:, :, :3], np.ones_like(X[:, :, :1])], 2).astype(np.float32).ravel())
        i.update()
        im[k_] = fin.n("TexImage", image=i)
    fin.l(im["C"].outputs[0], bs.inputs["Base Color"])
    sm, sa, nm = fin.n("SeparateColor"), fin.n("SeparateColor"), fin.n("NormalMap")
    fin.l(im["M"].outputs[0], sm.inputs[0])
    fin.l(im["A"].outputs[0], sa.inputs[0])
    fin.l(sm.outputs[1], bs.inputs["Roughness"])
    fin.l(sm.outputs[2], bs.inputs["Metallic"])
    fin.l(im["N"].outputs[0], nm.inputs["Color"])
    fin.l(nm.outputs[0], bs.inputs["Normal"])
    fin.l(im["C"].outputs[0], bs.inputs["Emission Color"])
    fin.l(fin.math("MULTIPLY", sa.outputs[1], 2.0), bs.inputs["Emission Strength"])
    fin.l(bs.outputs[0], out.inputs[0])
    o.data.materials.clear()
    o.data.materials.append(fin.m)
    o.data.polygons.foreach_set("material_index", np.zeros(len(o.data.polygons), np.int32))
    log("peint", name, nt, "texels")

# ------------------------------------------------------------------ Export
def export(o, name, colors=None, normals=None):
    """Format maison relu par import_art.py : positions, normales, UV, couleurs, triangles (repere Unreal)."""
    me = o.data
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    L = np.empty(nt * 3, np.int32)
    me.loop_triangles.foreach_get("loops", L)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    NL = np.empty(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get("vector", NL)
    NL = NL.reshape(-1, 3)
    if normals is not None:
        NL = np.asarray(normals, np.float32)[vi]
    UV = np.zeros((len(me.loops), 2), np.float32)
    if me.uv_layers:
        me.uv_layers.active.data.foreach_get("uv", (b := np.empty(len(me.loops) * 2, np.float32)))
        UV = b.reshape(-1, 2)
    P = getV(o)
    C = np.ones((len(P), 4), np.float32) if colors is None else np.asarray(colors, np.float32)
    # Sommets uniques (position, normale, uv)
    K = np.concatenate([vi[:, None].astype(np.float32), np.round(NL, 2), np.round(UV, 5)], 1)
    _, first, inv = np.unique(K, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    V, N, U, Co = P[vi[first]].copy(), NL[first].copy(), UV[first].copy(), C[vi[first]]
    V[:, 1] *= -1
    N[:, 1] *= -1
    U[:, 1] = 1 - U[:, 1]
    T = inv[L].astype(np.int32)
    with open(os.path.join(OUT, name + ".mesh"), "wb") as f:
        f.write(struct.pack("<II", len(V), nt))
        for a in (V, N, U, Co):
            f.write(a.astype("<f4").tobytes())
        f.write(T.astype("<i4").tobytes())
    log("export", name, len(V), "sommets", nt, "triangles")


# ------------------------------------------------------------------ Apercu
def preview(name, target=(0, 0, 100), dist=500, az=-50, el=32, res=(900, 900), samples=48, fov=35, sun=3.2, sky=.55):
    s = bpy.context.scene
    for o in [o for o in s.objects if o.type in ("LIGHT", "CAMERA")]:
        bpy.data.objects.remove(o)
    cam = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
    s.collection.objects.link(cam)
    a, e = math.radians(az), math.radians(el)
    from mathutils import Vector
    d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    cam.location = Vector(target) + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = math.radians(fov)
    cam.data.clip_end = 100000
    cam.data.clip_start = 1
    s.camera = cam
    li = bpy.data.lights.new("S", "SUN")
    li.energy, li.angle, li.color = sun, .06, (1, .90, .78)
    lo = bpy.data.objects.new("S", li)
    lo.rotation_euler = (math.radians(42), math.radians(8), math.radians(az + 130))
    s.collection.objects.link(lo)
    w = s.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    if not any(n.type == "OUTPUT_WORLD" for n in w.node_tree.nodes):
        ow = w.node_tree.nodes.new("ShaderNodeOutputWorld")
        w.node_tree.links.new(bg.outputs[0], ow.inputs[0])
    bg.inputs[0].default_value = (.42, .52, .78, 1)
    bg.inputs[1].default_value = sky
    s.render.resolution_x, s.render.resolution_y = res
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.render.filepath = os.path.join(PREVIEW, name + ".png")
    s.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    s.cycles.use_denoising = False
    log("apercu", name)
