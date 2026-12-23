"""Modelise tous les objets 3D du jeu en Python pur, puis les ecrit en binaire pour Unreal.

Usage : python make_meshes.py <dossier_sortie> [props|units|gear|terrain]
Couleurs de sommet : RVB = couleur, alpha = role :
  1.0 normal | 0.5 couleur d'equipe | 0.25 lumineux | 0.0 lumineux couleur d'equipe
"""
import array
import json
import math
import os
import random
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout as L

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
TEAM, GLOW, TGLOW = 0.5, 0.25, 0.0


def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    l = math.sqrt(dot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def xf(pos=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    """Transformation : echelle, puis rotations X, Y, Z (degres), puis translation."""
    if isinstance(scale, (int, float)):
        scale = (scale,) * 3
    rx, ry, rz = (math.radians(a) for a in rot)
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)

    def f(p):
        x, y, z = p[0] * scale[0], p[1] * scale[1], p[2] * scale[2]
        y, z = y * cx - z * sx, y * sx + z * cx
        x, z = x * cz0 + z * sz0, -x * sz0 + z * cz0
        x, y = x * cz - y * sz, x * sz + y * cz
        return (x + pos[0], y + pos[1], z + pos[2])
    cz0, sz0 = cy, sy
    return f


class Mesh:
    def __init__(self, seed=1):
        self.v, self.n, self.c, self.t = [], [], [], []
        self.r = random.Random(seed)

    def tri(self, a, b, c, inner, col, al):
        n = cross(sub(c, a), sub(b, a))
        if dot(n, n) < 1e-9:
            return
        n = norm(n)
        mid = mul(add(add(a, b), c), 1 / 3)
        if inner is not None and dot(n, sub(mid, inner)) < 0:
            b, c, n = c, b, mul(n, -1)
        i = len(self.v)
        self.v += [a, b, c]
        self.n += [n] * 3
        self.c += [(col[0], col[1], col[2], al)] * 3
        self.t.append((i, i + 1, i + 2))

    def shade(self, col, amt=.10):
        k = 1 + self.r.uniform(-amt, amt)
        return (col[0] * k, col[1] * k, col[2] * k)

    def rings(self, rings, centers, col, al=1.0, caps=True, jitter=.08, T=None):
        T = T or (lambda p: p)
        R = [[T(p) for p in r] for r in rings]
        C = [T(c) for c in centers]
        m = len(R[0])
        for i in range(len(R) - 1):
            inner = mul(add(C[i], C[i + 1]), .5)
            for j in range(m):
                k = (j + 1) % m
                s = self.shade(col, jitter)
                self.tri(R[i][j], R[i][k], R[i + 1][k], inner, s, al)
                self.tri(R[i][j], R[i + 1][k], R[i + 1][j], inner, s, al)
        if caps:
            mid = mul(add(C[0], C[-1]), .5)
            for ring, c in ((R[0], C[0]), (R[-1], C[-1])):
                s = self.shade(col, jitter)
                for j in range(m):
                    self.tri(c, ring[j], ring[(j + 1) % m], mid, s, al)

    def lathe(self, prof, sides, col, al=1.0, T=None, phase=0.0, jitter=.07, squash=1.0):
        rings = [[(max(r, .01) * math.cos(2 * math.pi * (j + phase) / sides), squash * max(r, .01) * math.sin(2 * math.pi * (j + phase) / sides), z) for j in range(sides)] for r, z in prof]
        self.rings(rings, [(0, 0, z) for _, z in prof], col, al, True, jitter, T)

    def box(self, w, d, h, col, al=1.0, T=None, top=1.0, base=0.0):
        """Boite posee a z=base ; top = facteur de retrecissement du sommet."""
        w, d = w / 2, d / 2
        a = [(-w, -d, base), (w, -d, base), (w, d, base), (-w, d, base)]
        b = [(-w * top, -d * top, base + h), (w * top, -d * top, base + h), (w * top, d * top, base + h), (-w * top, d * top, base + h)]
        self.rings([a, b], [(0, 0, base), (0, 0, base + h)], col, al, True, .06, T)

    def tube(self, path, radii, sides, col, al=1.0, T=None, jitter=.10):
        rings = []
        ref = (0.3, 0.9, 0.2)
        for i, p in enumerate(path):
            a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
            d = norm(sub(b, a))
            u = norm(cross(d, ref))
            w = cross(d, u)
            r = radii[i]
            rings.append([add(p, add(mul(u, r * math.cos(2 * math.pi * j / sides)), mul(w, r * math.sin(2 * math.pi * j / sides)))) for j in range(sides)])
        self.rings(rings, path, col, al, True, jitter, T)

    def blob(self, r, col, al=1.0, T=None, sub_=1, rough=.12, top=None, jitter=.10):
        """Sphere facettee et cabossee ; `top` eclaircit le dessus."""
        T = T or (lambda p: p)
        vs, fs = ico(sub_)
        vs = [mul(v, r * (1 + self.r.uniform(-rough, rough))) for v in vs]
        W = [T(v) for v in vs]
        c0 = T((0, 0, 0))
        for f in fs:
            z = (vs[f[0]][2] + vs[f[1]][2] + vs[f[2]][2]) / (3 * r)
            k = (z + 1) / 2
            base = col if top is None else tuple(col[q] * (1 - k) + top[q] * k for q in range(3))
            self.tri(W[f[0]], W[f[1]], W[f[2]], c0, self.shade(base, jitter), al)

    def quad2(self, a, b, c, d, col, al=1.0):
        """Panneau visible des deux cotes."""
        for q in ((a, b, c), (a, c, d)):
            s = self.shade(col, .06)
            self.tri(q[0], q[1], q[2], None, s, al)
            self.tri(q[0], q[2], q[1], None, s, al)

    def save(self, name):
        with open(os.path.join(OUT, name + ".mesh"), "wb") as f:
            f.write(struct.pack("<II", len(self.v), len(self.t)))
            for data, code in (([q for p in self.v for q in p], "f"), ([q for p in self.n for q in p], "f"), ([q for p in self.c for q in p], "f"), ([q for p in self.t for q in p], "i")):
                f.write(array.array(code, data).tobytes())


_ico = {}


def ico(n):
    if n in _ico:
        return _ico[n]
    p = (1 + 5 ** .5) / 2
    vs = [norm(v) for v in [(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)]]
    fs = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        cache, nf = {}, []

        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in cache:
                cache[k] = len(vs)
                vs.append(norm(mul(add(vs[a], vs[b]), .5)))
            return cache[k]
        for a, b, c in fs:
            x, y, z = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        fs = nf
    _ico[n] = (vs, fs)
    return _ico[n]


# Palette
STONE, STONE_D, STONE_L = (.20, .205, .20), (.105, .11, .115), (.34, .34, .32)
WOOD, WOOD_D = (.12, .075, .045), (.065, .042, .030)
GOLD, IRON, IRON_D = (.62, .38, .10), (.26, .28, .31), (.10, .11, .13)
MOSS, BONE, WHITE = (.10, .17, .05), (.55, .48, .36), (.8, .8, .8)
SKIN = (.45, .28, .19)


# ===================================================================== Decor
def tree(seed, height, leaf, leaf_top, dead=False):
    m = Mesh(seed)
    r = m.r
    path, x, y = [], 0.0, 0.0
    a = r.uniform(0, 6.28)
    n = 7
    for i in range(n + 1):
        t = i / n
        path.append((x, y, height * t))
        a += r.uniform(.5, 1.3)
        x += math.cos(a) * 26 * (1.2 - t * .4)
        y += math.sin(a) * 26 * (1.2 - t * .4)
    base = height * .062
    m.tube(path, [base * (1.55 if i == 0 else 1) * (1 - .72 * i / n) for i in range(n + 1)], 7, WOOD, jitter=.18)
    for i in range(5):  # racines
        q = i * 1.257 + r.uniform(-.3, .3)
        d = (math.cos(q), math.sin(q))
        m.tube([(d[0] * base * .6, d[1] * base * .6, base * 1.3), (d[0] * base * 2, d[1] * base * 2, base * .45), (d[0] * base * 3.4, d[1] * base * 3.4, -8)], [base * .5, base * .34, base * .1], 5, WOOD_D)
    tips = [path[-1]]
    for i in range(6 if dead else 5):
        k = r.randint(3, n - 1)
        s = path[k]
        q = i * 1.3 + r.uniform(-.4, .4)
        ln = height * r.uniform(.22, .36)
        d = (math.cos(q), math.sin(q))
        p1 = add(s, (d[0] * ln * .45, d[1] * ln * .45, ln * .22))
        p2 = add(s, (d[0] * ln * .8, d[1] * ln * .8, ln * r.uniform(.25, .6)))
        p3 = add(p2, (d[0] * ln * .22 - d[1] * ln * .2, d[1] * ln * .22 + d[0] * ln * .2, ln * r.uniform(-.05, .35)))
        m.tube([s, p1, p2, p3], [base * .42, base * .3, base * .17, base * .05], 5, WOOD)
        tips.append(p2)
        if dead:
            m.tube([p1, add(p1, (-d[1] * ln * .3, d[0] * ln * .3, ln * .22))], [base * .2, base * .04], 4, WOOD_D)
    if not dead:
        for i, p in enumerate(tips):
            R = height * (.235 if i == 0 else r.uniform(.15, .20))
            m.blob(R, leaf, 1, xf(add(p, (0, 0, R * .25)), (0, 0, r.uniform(0, 360)), (1.15, 1.05, .72)), 2, .11, leaf_top, .13)
            for _ in range(2):
                q = r.uniform(0, 6.28)
                m.blob(R * .55, leaf, 1, xf(add(p, (math.cos(q) * R * .85, math.sin(q) * R * .85, r.uniform(-.15, .3) * R)), (0, 0, 0), (1, 1, .75)), 1, .14, leaf_top, .13)
    return m


def rock(seed, r, moss=True):
    m = Mesh(seed)
    m.blob(r, STONE_D, 1, xf((0, 0, r * .25), (0, 0, seed * 40), (1.15, .9, .75)), 2, .10, MOSS if moss else STONE_L, .14)
    for i in range(2):
        q = seed * 1.7 + i * 2.6
        m.blob(r * .5, STONE_D, 1, xf((math.cos(q) * r * .95, math.sin(q) * r * .95, r * .1)), 1, .15, STONE, .14)
    return m


def props():
    olive, olive_t = (.045, .085, .022), (.19, .24, .055)
    rust, rust_t = (.13, .045, .015), (.46, .19, .040)
    teal, teal_t = (.020, .070, .050), (.080, .20, .115)
    tree(3, 520, olive, olive_t).save("SM_TreeA")
    tree(8, 600, rust, rust_t).save("SM_TreeB")
    tree(14, 460, teal, teal_t).save("SM_TreeC")
    tree(21, 480, olive, olive_t, True).save("SM_TreeDead")
    rock(1, 75).save("SM_RockA")
    rock(2, 48).save("SM_RockB")
    rock(5, 95, False).save("SM_RockC")

    # Touffe de hautes herbes
    m = Mesh(4)
    for i in range(34):
        q, d = m.r.uniform(0, 6.28), math.sqrt(m.r.random()) * 42
        x, y, h, w, a = math.cos(q) * d, math.sin(q) * d, m.r.uniform(75, 135), m.r.uniform(5, 9), m.r.uniform(0, 3.14)
        ux, uy, lx, ly = math.cos(a) * w, math.sin(a) * w, m.r.uniform(-22, 22), m.r.uniform(-22, 22)
        c0, c1 = (.020, .055, .010), (.13, .27, .035)
        p0, p1 = (x - ux, y - uy, 0), (x + ux, y + uy, 0)
        q0, q1 = (x - ux * .8 + lx * .35, y - uy * .8 + ly * .35, h * .55), (x + ux * .8 + lx * .35, y + uy * .8 + ly * .35, h * .55)
        t = (x + lx, y + ly, h)
        for tr in ((p0, p1, q1), (p0, q1, q0), (q0, q1, t)):
            for fl in (0, 1):
                a_, b_, c_ = tr if not fl else (tr[0], tr[2], tr[1])
                i0 = len(m.v)
                m.v += [a_, b_, c_]
                m.n += [norm((lx * .01, ly * .01, 1))] * 3  # normales vers le haut : eclairage doux
                m.c += [tuple(c0[k] + (c1[k] - c0[k]) * p[2] / h for k in range(3)) + (1.0,) for p in (a_, b_, c_)]
                m.t.append((i0, i0 + 1, i0 + 2))
    m.save("SM_Grass")

    m = Mesh(6)  # fougere basse
    for i in range(9):
        q = i * .7
        d = (math.cos(q), math.sin(q))
        s = (-d[1] * 7, d[0] * 7)
        m.quad2((0, 0, 2), (d[0] * 26 + s[0], d[1] * 26 + s[1], 24), (d[0] * 52, d[1] * 52, 13), (d[0] * 26 - s[0], d[1] * 26 - s[1], 24), (.05, .13, .03))
    m.save("SM_Fern")

    m = Mesh(7)  # champignons lumineux
    for x, y, s in ((0, 0, 1), (26, 10, .65), (-14, 24, .5)):
        T = xf((x, y, 0), (0, 0, 0), s)
        m.lathe([(6, 0), (4.5, 28), (5, 38)], 7, BONE, 1, T)
        m.lathe([(23, 33), (24, 38), (16, 50), (2, 56)], 9, (.10, .75, .62), GLOW, T)
    m.save("SM_Mushroom")

    m = Mesh(8)  # lanterne
    m.tube([(0, 0, 0), (0, 0, 130), (12, 0, 168), (44, 0, 176)], [8, 6, 5, 4], 6, WOOD_D)
    m.lathe([(2, 172), (13, 164), (13, 160)], 6, IRON_D, 1, xf((44, 0, 0)))
    m.lathe([(9, 160), (10, 138), (7, 134)], 6, (1.0, .50, .13), GLOW, xf((44, 0, 0)))
    m.lathe([(12, 134), (4, 126)], 6, IRON_D, 1, xf((44, 0, 0)))
    m.save("SM_Lantern")

    m = Mesh(9)  # ruine
    for i, (h, w) in enumerate(((36, 82), (52, 60), (48, 56), (34, 58))):
        z = sum(q[0] for q in ((36, 82), (52, 60), (48, 56), (34, 58))[:i])
        m.box(w, w, h - 2, STONE, 1, xf((m.r.uniform(-3, 3), m.r.uniform(-3, 3), z), (0, 0, m.r.uniform(-6, 6))), .95)
    m.box(66, 40, 34, STONE_D, 1, xf((70, 26, 0), (14, 6, 30)))
    m.blob(26, MOSS, 1, xf((0, 0, 168), (0, 0, 0), (1.1, 1, .4)), 1, .2)
    m.save("SM_Ruin")

    m = Mesh(10)  # souche
    m.lathe([(46, -6), (33, 14), (28, 42), (30, 46)], 9, WOOD, jitter=.2)
    m.lathe([(24, 46), (23, 48)], 9, (.30, .20, .11))
    m.save("SM_Stump")

    # ---- Batiments
    def tower(m, ruin):
        m.lathe([(112, -10), (112, 16), (98, 30)], 8, STONE_D, phase=.5)
        m.lathe([(82, 30), (66, 78), (58, 170), (60, 215)], 8, STONE, phase=.5) if not ruin else m.lathe([(82, 30), (66, 78), (60, 104)], 8, STONE_D, phase=.5)
        for i in range(4):
            q = 90 * i + 45
            T = xf((0, 0, 0), (0, 0, q))
            m.box(30, 40, 86 if not ruin else 40, STONE_L, 1, xf(T((76, 0, 0)), (0, 0, q)), .7, 26)
            if not ruin:
                m.box(8, 26, 86, (.5, .5, .5), TEAM, xf(T((66, 0, 0)), (0, -5, q)), .75, 118)
        if ruin:
            for i in range(9):
                q = i * .75
                m.box(m.r.uniform(25, 48), 30, 26, STONE, 1, xf((math.cos(q) * m.r.uniform(85, 135), math.sin(q) * m.r.uniform(85, 135), 4), (m.r.uniform(-30, 30), m.r.uniform(-30, 30), m.r.uniform(0, 360))), .8)
            return
        m.lathe([(60, 215), (88, 236), (90, 252), (70, 256)], 8, STONE_D, phase=.5)
        m.lathe([(91, 238), (92, 248)], 8, GOLD, phase=.5)
        for i in range(4):  # griffes qui tiennent le cristal
            q = math.radians(90 * i + 45)
            c, s = math.cos(q), math.sin(q)
            m.tube([(c * 72, s * 72, 250), (c * 92, s * 92, 300), (c * 80, s * 80, 356), (c * 48, s * 48, 398)], [15, 13, 9, 2], 5, STONE_L)
    m = Mesh(11)
    tower(m, False)
    m.save("SM_Turret")
    m = Mesh(12)
    tower(m, True)
    m.save("SM_TurretRuin")

    m = Mesh(13)  # cristal flottant (hauteur ~ 170, pose a z=20)
    m.lathe([(2, 20), (34, 78), (30, 112), (2, 190)], 6, (.8, .8, .8), TGLOW, jitter=.22)
    m.lathe([(1, 40), (11, 70), (1, 122)], 5, (.8, .8, .8), TGLOW, xf((44, 0, 0), (0, 14, 0)))
    m.lathe([(1, 44), (10, 70), (1, 112)], 5, (.8, .8, .8), TGLOW, xf((-24, 38, 0), (-12, -8, 0)))
    m.lathe([(1, 50), (9, 74), (1, 116)], 5, (.8, .8, .8), TGLOW, xf((-22, -38, 0), (12, -8, 0)))
    m.save("SM_Crystal")

    def altar(m, R, spikes, h):
        m.lathe([(R * 1.12, -10), (R * 1.12, 16), (R, 24)], 12, STONE_D)
        m.lathe([(R * .86, 24), (R * .82, 44), (R * .74, 48)], 12, STONE)
        m.lathe([(R * .60, 48), (R * .58, 53)], 12, (.6, .6, .6), TGLOW)
        m.lathe([(R * .50, 48), (R * .46, 62), (R * .3, 64)], 10, STONE_L)
        for i in range(spikes):
            q = 2 * math.pi * i / spikes
            c, s = math.cos(q), math.sin(q)
            m.tube([(c * R * .95, s * R * .95, 14), (c * R * 1.12, s * R * 1.12, h * .45), (c * R * .95, s * R * .95, h * .8), (c * R * .62, s * R * .62, h)], [R * .13, R * .11, R * .07, 2], 5, STONE_L)
            m.box(R * .12, R * .10, h * .30, GOLD, 1, xf((c * R * 1.0, s * R * 1.0, 20), (0, 0, math.degrees(q))), .8)
    m = Mesh(14)
    altar(m, 185, 6, 300)
    m.save("SM_NexusBase")
    m = Mesh(15)
    altar(m, 120, 3, 170)
    m.save("SM_InhibBase")

    m = Mesh(16)  # fontaine
    m.lathe([(430, -14), (430, 5), (412, 9)], 24, STONE_D)
    m.lathe([(395, 9), (392, 11)], 24, STONE)
    m.lathe([(300, 11), (298, 13)], 24, (.5, .5, .5), TEAM)
    m.lathe([(280, 13), (278, 15)], 24, STONE_L)
    m.lathe([(95, 15), (92, 17)], 6, (.6, .6, .6), TGLOW)
    for i in range(8):
        q = 2 * math.pi * (i + .5) / 8
        c, s = math.cos(q) * 408, math.sin(q) * 408
        m.lathe([(30, 0), (24, 22), (17, 30), (15, 150), (24, 162), (24, 170)], 6, STONE_L, 1, xf((c, s, 0)))
        m.lathe([(2, 172), (16, 196), (2, 234)], 5, (.7, .7, .7), TGLOW, xf((c, s, 0)))
    m.save("SM_Fountain")

    m = Mesh(17)  # relique
    m.lathe([(1, -34), (22, -4), (18, 14), (1, 40)], 6, (.15, 1.0, .40), GLOW, jitter=.25)
    for i in range(3):
        m.tube([(34 * math.cos(q / 8 * 2.1 + i * 2.094), 34 * math.sin(q / 8 * 2.1 + i * 2.094), -4 + 5 * math.sin(q)) for q in range(7)], [1, 3, 4, 4.5, 4, 3, 1], 5, GOLD)
    m.save("SM_Relic")

    m = Mesh(18)
    m.lathe([(1, -26), (11, -8), (13, 6), (1, 26)], 6, (1, 1, 1), GLOW, xf((0, 0, 0), (0, 90, 0)))
    m.save("SM_Bolt")
    m = Mesh(19)
    m.lathe([(1, -50), (26, -12), (20, 18), (1, 50)], 5, (1, 1, 1), GLOW, jitter=.3)
    m.save("SM_Shard")


# ===================================================================== Creatures (avant = +X)
def units():
    G = (.5, .5, .5)

    def hood_body(m, robe, trim_al):
        m.lathe([(30, 4), (25, 24), (17, 52), (13, 62)], 9, robe, 1, None, squash=.92)
        m.lathe([(31, 3), (30, 10)], 9, G, trim_al, None, squash=.92)
        for y in (-10, 10):
            m.blob(9, WOOD_D, 1, xf((6, y, 4), (0, 0, 0), (1.4, .8, .6)))

    def face(m, z, x, s=1.0):
        m.blob(15 * s, (.02, .02, .03), 1, xf((x, 0, z), (0, 0, 0), (.8, .9, .9)), 1, .02)
        for y in (-5.5, 5.5):
            m.blob(3.2 * s, G, TGLOW, xf((x + 11 * s, y * s, z + 1), (0, 0, 0), (.6, 1, 1.2)), 1, 0)

    m = Mesh(31)  # melee : casque, bouclier, masse
    hood_body(m, (.16, .13, .10), TEAM)
    m.lathe([(20, 44), (21, 58), (12, 64)], 8, IRON, 1, None, squash=1.15)
    face(m, 78, 4)
    m.lathe([(19, 74), (20, 84), (14, 98), (3, 108)], 8, IRON, 1, xf((-3, 0, 0), (0, -8, 0)))
    m.box(5, 5, 26, G, TEAM, xf((-4, 0, 96), (0, -25, 0)), .3)
    m.lathe([(24, -3), (22, 3), (8, 7)], 8, G, TEAM, xf((20, 27, 44), (0, 90, 18)))
    m.lathe([(6, 6), (3, 12)], 6, GOLD, 1, xf((20, 27, 44), (0, 90, 18)))
    m.tube([(4, -27, 40), (34, -29, 66)], [2.6, 2.6], 5, WOOD)
    m.blob(11, IRON_D, 1, xf((38, -29, 70)), 1, .22)
    m.save("SM_MinionMelee")

    m = Mesh(32)  # mage : grand chapeau, baton
    hood_body(m, (.13, .11, .16), TEAM)
    face(m, 72, 3)
    m.lathe([(34, 80), (32, 84), (15, 90), (9, 112), (2, 130)], 9, G, TEAM, xf((-4, 0, 0), (0, -9, 0)))
    m.lathe([(17, 86), (16, 91)], 9, GOLD, 1, xf((-4, 0, 0), (0, -9, 0)))
    m.tube([(14, -26, 2), (14, -26, 60), (16, -25, 92)], [2.4, 2.4, 2], 5, WOOD)
    m.lathe([(1, 90), (8, 101), (1, 116)], 5, G, TGLOW, xf((16, -25, 0)))
    m.save("SM_MinionCaster")

    m = Mesh(33)  # siege : chariot-canon
    m.box(92, 52, 22, WOOD, 1, None, .96, 22)
    m.box(96, 8, 9, G, TEAM, xf((0, 27, 40)))
    m.box(96, 8, 9, G, TEAM, xf((0, -27, 40)))
    for x in (-28, 28):
        for y in (-34, 34):
            m.lathe([(22, -5), (22, 5)], 10, WOOD_D, 1, xf((x, y, 22), (90, 0, 0)))
            m.lathe([(8, -8), (8, 8)], 6, IRON, 1, xf((x, y, 22), (90, 0, 0)))
    m.lathe([(17, -36), (19, -20), (14, 30), (17, 36), (17, 46)], 9, IRON_D, 1, xf((6, 0, 66), (0, 72, 0)))
    m.lathe([(12, 46), (12, 47.5)], 9, G, TGLOW, xf((6, 0, 66), (0, 72, 0)))
    m.lathe([(18, 24), (18.5, 29)], 9, GOLD, 1, xf((6, 0, 66), (0, 72, 0)))
    T = xf((-40, 0, 40), (0, 0, 0), .72)
    m.lathe([(22, 4), (17, 40)], 7, (.16, .13, .10), 1, T)
    m.blob(15, (.02, .02, .03), 1, xf((-37, 0, 78), (0, 0, 0), .8), 1, .02)
    for y in (-4, 4):
        m.blob(2.6, G, TGLOW, xf((-27, y, 79)), 1, 0)
    m.lathe([(15, 78), (13, 90), (2, 100)], 7, IRON, 1, xf((-39, 0, 0)))
    m.save("SM_MinionSiege")

    m = Mesh(34)  # super-sbire : colosse en armure
    for y in (-17, 17):
        m.lathe([(15, 0), (11, 14), (12, 34)], 7, IRON_D, 1, xf((0, y, 0)))
    m.lathe([(24, 30), (32, 52), (38, 78), (24, 92)], 8, IRON, 1, None, squash=1.2)
    m.box(8, 26, 34, G, TEAM, xf((34, 0, 48), (0, 8, 0)), .5)
    face(m, 100, 7, .95)
    m.lathe([(17, 96), (17, 108), (8, 120)], 8, IRON_D, 1, xf((0, 0, 0)))
    for s in (-1, 1):
        m.tube([(-2, s * 12, 112), (0, s * 30, 124), (8, s * 34, 144)], [6, 5, 1], 5, BONE)
        m.blob(21, G, TEAM, xf((0, s * 42, 84), (0, 0, 0), (1, 1, .8)), 1, .05)
        m.tube([(0, s * 44, 78), (10, s * 50, 54), (22, s * 48, 42)], [10, 9, 10], 6, IRON_D)
    m.tube([(20, -48, 20), (26, -48, 44), (40, -48, 104)], [4, 4, 4], 6, WOOD)
    m.box(26, 42, 30, IRON, 1, xf((36, -48, 92), (0, 14, 0)))
    m.box(28, 10, 32, G, TGLOW, xf((36, -48, 91), (0, 14, 0)))
    m.save("SM_MinionSuper")

    m = Mesh(35)  # loup
    fur, fur_t = (.085, .080, .085), (.22, .20, .19)
    m.blob(27, fur, 1, xf((12, 0, 46), (0, 0, 0), (1.15, .85, 1)), 2, .10, fur_t)
    m.blob(22, fur, 1, xf((-26, 0, 42), (0, 0, 0), (1.3, .8, .9)), 2, .10, fur_t)
    m.blob(16, fur, 1, xf((44, 0, 60), (0, 0, 0), (1.1, .9, .9)), 2, .06, fur_t)
    m.lathe([(9, 0), (5, 22)], 6, fur, 1, xf((52, 0, 57), (0, 98, 0)))
    for y in (-8, 8):
        m.lathe([(5, 0), (1, 17)], 4, fur, 1, xf((38, y, 70), (y * 1.6, -12, 0)))
        m.blob(2.4, (1, .55, .08), GLOW, xf((56, y * .75, 64)), 1, 0)
        m.lathe([(1.6, 0), (.3, -9)], 4, BONE, 1, xf((68, y * .4, 52)))
        for x in (22, -34):
            m.tube([(x, y * 1.6, 38), (x - 5, y * 1.8, 20), (x + 1, y * 1.8, 6), (x + 9, y * 1.8, 2)], [8, 5, 4, 3.5], 5, fur)
    m.tube([(-50, 0, 48), (-72, 0, 56), (-90, 0, 48)], [6, 9, 2], 6, fur)
    for i in range(6):
        m.lathe([(5, 0), (.5, 17)], 4, fur, 1, xf((30 - i * 12, 0, 68 - i * 2), (0, -38, 0)))
    m.save("SM_Wolf")

    m = Mesh(36)  # golem moussu
    st, mt = (.13, .135, .13), (.13, .20, .06)
    m.blob(40, st, 1, xf((0, 0, 92), (0, 0, 0), (.85, 1.2, .95)), 2, .09, mt)
    m.blob(27, st, 1, xf((0, 0, 56), (0, 0, 0), (.9, 1.1, .8)), 1, .1)
    m.blob(17, st, 1, xf((26, 0, 122), (0, 0, 0), (1, 1.1, .9)), 1, .08, mt)
    for y in (-7, 7):
        m.blob(3.4, (.25, 1, .45), GLOW, xf((41, y, 124)), 1, 0)
    for s in (-1, 1):
        m.blob(20, st, 1, xf((0, s * 48, 106)), 1, .14, mt)
        m.blob(15, st, 1, xf((8, s * 58, 74), (0, 0, 0), (1, .9, 1.3)), 1, .12)
        m.blob(20, st, 1, xf((18, s * 58, 42), (0, 0, 0), (1.1, 1, 1)), 1, .13, STONE)
        m.blob(17, st, 1, xf((0, s * 20, 28), (0, 0, 0), (1, .9, 1.2)), 1, .1)
        m.blob(17, st, 1, xf((7, s * 21, 8), (0, 0, 0), (1.3, 1, .6)), 1, .1, STONE)
    m.lathe([(2, 0), (10, 14), (1, 40)], 5, (.25, 1, .45), GLOW, xf((-12, 14, 120), (-18, -14, 0)))
    m.lathe([(2, 0), (8, 10), (1, 28)], 5, (.25, 1, .45), GLOW, xf((-16, -12, 118), (22, -20, 0)))
    m.save("SM_Golem")

    m = Mesh(37)  # feu follet
    m.lathe([(2, 6), (15, 30), (20, 52), (13, 70), (2, 96)], 8, (.09, .42, .62), GLOW, jitter=.25)
    m.blob(13, (.65, .95, 1), GLOW, xf((6, 0, 52)), 1, .1)
    for y in (-6, 6):
        m.blob(3, (.01, .02, .04), 1, xf((18, y, 55), (0, 0, 0), (.7, 1, 1.4)), 1, 0)
    for i in range(3):
        q = i * 2.09 + .5
        m.lathe([(1, -9), (6, 0), (1, 12)], 4, (.3, .8, 1), GLOW, xf((math.cos(q) * 32, math.sin(q) * 32, 40 + i * 13)))
    m.save("SM_Wisp")

    # Filandre, araignee geante de l'antre. Le corps ici, les pattes a part pour les animer.
    ch, ch_t, AMB = (.050, .042, .055), (.135, .105, .095), (1.0, .42, .06)
    m = Mesh(38)
    m.blob(72, ch, 1, xf((-86, 0, 132), (0, 16, 0), (1.35, 1.06, .98)), 2, .07, ch_t, .15)   # abdomen
    m.blob(41, ch, 1, xf((22, 0, 98), (0, 0, 0), (1.25, 1.08, .72)), 2, .07, ch_t, .15)      # thorax
    m.blob(27, ch, 1, xf((76, 0, 92), (0, 0, 0), (1.05, 1.15, .85)), 2, .06, ch_t, .12)      # tete
    for i in range(6):  # plaques d'os sur le dos
        x, z = -30 - i * 22, 196 + 11 * math.sin(i * .62)
        m.lathe([(23 - i * 1.6, -6), (17 - i, 5), (4, 11)], 7, BONE, 1, xf((x, 0, z - i * 3.2), (0, -12 + i * 7, 0), (.62, 1.15, 1)))
        m.lathe([(6, 0), (.6, 30 - i * 2.5)], 5, BONE, 1, xf((x, 0, z + 5 - i * 3.2), (0, -28, 0)))
    for s in (-1, 1):
        for i in range(4):  # veines d'ambre sur l'abdomen
            m.lathe([(2, -3), (10 - i, 0), (7 - i, 5), (1, 13)], 5, AMB, GLOW, xf((-42 - i * 26, s * (58 + 9 * math.sin(i * 1.1)), 148 - 4 * i), (-s * 62, 0, 0)), jitter=.2)
        for x, y, z, r in ((98, 8, 104, 5.6), (91, 19, 103, 4.4), (99, 15, 93, 3.4), (84, 23, 111, 3.0)):
            m.blob(r, AMB, GLOW, xf((x, s * y, z)), 1, 0)
        m.tube([(92, s * 10, 80), (116, s * 17, 73), (124, s * 13, 56), (118, s * 6, 41)], [8.5, 7.5, 5, .7], 6, BONE)  # crochets
        m.tube([(88, s * 22, 84), (112, s * 38, 88), (134, s * 34, 66)], [5, 4, 1.2], 5, ch)
    m.lathe([(13, 0), (9, 12), (1, 26)], 6, (.42, .40, .36), 1, xf((-176, 0, 112), (0, -112, 0)))
    m.blob(17, MOSS, 1, xf((-112, 24, 194), (0, 0, 0), (1.5, 1, .35)), 1, .2)
    m.save("SM_Boss")

    m = Mesh(39)  # patte : hanche a l'origine, vers +X, pied 92 plus bas
    m.tube([(0, 0, 0), (34, 0, 20), (78, 0, 66)], [12, 10, 9], 7, ch, jitter=.15)
    m.blob(11.5, ch_t, 1, xf((79, 0, 67)), 1, .08)
    m.tube([(79, 0, 67), (122, 0, 32), (150, 0, -30)], [8.5, 7, 5.5], 7, ch, jitter=.15)
    m.blob(7.5, ch_t, 1, xf((150, 0, -31)), 1, .08)
    m.tube([(150, 0, -30), (164, 0, -64), (170, 0, -94)], [5.2, 3.6, .8], 6, BONE)
    for x, z, a in ((46, 40, -34), (70, 68, -20), (104, 55, 26)):
        m.lathe([(3.6, 0), (.4, 20)], 4, BONE, 1, xf((x, 0, z), (0, a, 0)))
    m.box(26, 3, 3, AMB, GLOW, xf((42, 0, 38), (0, -44, 0)))
    m.save("SM_BossLeg")

    m = Mesh(40)  # grappe d'oeufs
    for x, y, r in ((0, 0, 27), (34, 14, 20), (-24, 26, 18), (12, -32, 16), (-28, -16, 13)):
        m.blob(r, (.40, .37, .30), 1, xf((x, y, r * .72), (0, 0, 0), (1, 1, 1.22)), 2, .04, (.68, .64, .54), .06)
        m.blob(r * .36, AMB, GLOW, xf((x + r * .52, y + r * .52, r * .95), (0, 0, 0), (1, 1, 1.2)), 1, .05)
    m.save("SM_Eggs")

    silk = (.62, .62, .60)
    m = Mesh(41)  # toile a plat, rayon 100
    N, spokes = 11, []
    for i in range(N):
        q = 2 * math.pi * (i + m.r.uniform(-.16, .16)) / N
        spokes.append((math.cos(q), math.sin(q), m.r.uniform(88, 112)))
        c, s, R = spokes[-1]
        m.tube([(0, 0, 1.2), (c * R, s * R, 1.2)], [.75, .5], 3, silk, jitter=.05)
    for k in range(1, 7):
        for i in range(N):
            (c0, s0, r0), (c1, s1, r1) = spokes[i], spokes[(i + 1) % N]
            a0, a1 = r0 * k / 6.6, r1 * k / 6.6
            mid_ = ((c0 * a0 + c1 * a1) * .46, (s0 * a0 + s1 * a1) * .46, 1.2)
            m.tube([(c0 * a0, s0 * a0, 1.2), mid_, (c1 * a1, s1 * a1, 1.2)], [.45, .45, .45], 3, silk, jitter=.05)
    m.save("SM_Web")

    m = Mesh(42)  # cocon suspendu a une branche morte
    m.tube([(0, 0, -10), (6, 0, 110), (24, 4, 190), (70, 0, 226)], [15, 11, 8, 3], 6, WOOD_D, jitter=.2)
    m.tube([(62, 0, 220), (62, 0, 176)], [1, 1.6], 4, silk)
    m.lathe([(3, 178), (13, 160), (17, 132), (12, 100), (2, 82)], 8, (.52, .51, .47), 1, xf((62, 0, 0)), jitter=.12)
    m.save("SM_Cocoon")

# ===================================================================== Equipement des champions
# Espace du mannequin : avant = +Y, gauche = +X, pieds a z=0, tete vers z=165.
def gear():
    G = (.5, .5, .5)

    def pauldrons(i, col, r, spike=None, trim=GOLD, al=1.0):
        for side, nm in ((1, "ArmL"), (-1, "ArmR")):
            m = Mesh(60 + i)
            m.lathe([(r * 1.02, -r * .35), (r, 0), (r * .8, r * .45), (r * .3, r * .7)], 8, col, al, xf((side * 21, -1, 147), (0, side * 30, 0)))
            m.lathe([(r * 1.08, -r * .40), (r * 1.08, -r * .22)], 8, trim, 1, xf((side * 21, -1, 147), (0, side * 30, 0)))
            if spike:
                m.tube([(side * 26, -1, 152), (side * 34, -2, 166), (side * 33, -3, 178)], [spike, spike * .6, .5], 5, BONE)
            m.save("SM_H%d_%s" % (i, nm))

    def cape(m, col, top, bot, w0, w1, y0=-13, y1=-34, al=TEAM):
        n = 6
        pts = []
        for i in range(n + 1):
            t = i / n
            w, z, y = w0 + (w1 - w0) * t, top + (bot - top) * t, y0 + (y1 - y0) * t ** 1.4
            pts.append([(w * (k / 4 - .5) * 2, y - 5 * math.cos((k / 4 - .5) * math.pi) + 3 * math.sin(k * 1.9 + i), z + (4 * math.sin(k * 2.1) if i == n else 0)) for k in range(5)])
        for i in range(n):
            for k in range(4):
                m.quad2(pts[i][k], pts[i][k + 1], pts[i + 1][k + 1], pts[i + 1][k], col, al)

    def hood(m, col, al=1.0):
        # Capuche ouverte devant : anneaux partiels
        rings = []
        for r, z, y in ((15.5, 149, -1), (15, 158, -2), (14.6, 168, -2.5), (12.4, 178, -3.5), (7, 185, -6), (1, 187, -10)):
            rings.append([(r * math.sin(a), y - r * math.cos(a) * 1.12, z) for a in [math.radians(-128 + 256 * j / 10) for j in range(11)]])
        for i in range(len(rings) - 1):
            for j in range(10):
                m.quad2(rings[i][j], rings[i][j + 1], rings[i + 1][j + 1], rings[i + 1][j], col, al)

    def belt(i, col, trim, tabs, al=TEAM, ln=44):
        m = Mesh(80 + i)
        m.lathe([(17.5, 95), (18, 103)], 10, col, 1, None, squash=.82)
        m.lathe([(5.5, -1.5), (4, 1.5)], 6, trim, 1, xf((0, 15.5, 99), (-90, 0, 0)))
        for y, s in ((1, 1), (-1, -1)):
            if tabs:
                m.quad2((-9, y * 14.5, 98), (9, y * 14.5, 98), (11, y * 19, 98 - ln), (-11, y * 19, 98 - ln), G, al)
        m.save("SM_H%d_Hips" % i)

    # 0 - Kaldor
    m = Mesh(50)
    m.lathe([(13.4, 154), (14, 164), (13, 174), (8, 182), (1, 185)], 9, IRON, 1, xf((0, -.5, 0)), squash=1.12)
    m.lathe([(14.3, 161), (14.3, 165)], 9, GOLD, 1, xf((0, -.5, 0)), squash=1.12)
    m.box(14, 4, 3, (1, .4, .08), GLOW, xf((0, 14.4, 160)))
    m.box(4, 5, 24, GOLD, 1, xf((0, 13, 162), (12, 0, 0)), .5)
    for s in (-1, 1):
        m.tube([(s * 12, 0, 170), (s * 24, 1, 174), (s * 30, 5, 188), (s * 26, 9, 200)], [4.4, 3.8, 2.4, .4], 6, BONE)
    m.save("SM_H0_Head")
    m = Mesh(51)
    m.lathe([(21, 120), (22.5, 134), (19, 147), (11, 151)], 9, IRON, 1, xf((0, 0, 0)), squash=.76)
    m.lathe([(7, -1), (4, 3)], 6, (1, .42, .1), GLOW, xf((0, 17, 136), (-90, 0, 0)))
    cape(m, G, 148, 52, 19, 32)
    m.save("SM_H0_Body")
    pauldrons(0, IRON, 13.5, 4)
    belt(0, IRON_D, GOLD, True)
    m = Mesh(52)  # epee a deux mains, axe +Z
    m.tube([(0, 0, -20), (0, 0, 12)], [2, 2], 6, WOOD_D)
    m.blob(3.6, GOLD, 1, xf((0, 0, -22)))
    m.box(6, 30, 5, GOLD, 1, xf((0, 0, 12)), .85)
    m.rings([[(2.4, 0, 16), (0, 8.5, 16), (-2.4, 0, 16), (0, -8.5, 16)], [(2, 0, 88), (0, 7, 88), (-2, 0, 88), (0, -7, 88)], [(.1, 0, 112), (0, .1, 112), (-.1, 0, 112), (0, -.1, 112)]], [(0, 0, 16), (0, 0, 88), (0, 0, 112)], (.42, .44, .48))
    m.box(5.6, 2.4, 58, (1, .38, .07), GLOW, xf((0, 0, 20)), .4)
    m.save("SM_H0_Weapon")

    # 1 - Sylve
    grn = (.05, .15, .07)
    m = Mesh(53)
    hood(m, grn)
    m.lathe([(15.2, 148), (16.5, 144)], 10, WOOD, 1, xf((0, -1, 0)))
    for s in (-1, 1):
        m.tube([(s * 5, 11, 176), (s * 9, 14, 171), (s * 10, 13, 156)], [2.2, 2.6, .8], 5, (.42, .18, .05))
    m.save("SM_H1_Head")
    m = Mesh(54)
    m.lathe([(18.5, 124), (19, 136), (17, 146)], 9, WOOD, 1, None, squash=.78)
    cape(m, G, 147, 78, 16, 23, -12, -26)
    m.lathe([(6.5, 0), (7.5, 46)], 7, WOOD, 1, xf((8, -20, 106), (6, -20, 0)))
    for k in range(5):
        q = k * 1.26
        m.box(3.4, .8, 11, (.4, .95, .3), GLOW, xf((-10 + math.cos(q) * 4, -25 + math.sin(q) * 4, 150), (6, -20, k * 40)), .5)
    m.save("SM_H1_Body")
    pauldrons(1, WOOD, 9)
    belt(1, WOOD, GOLD, True, 1.0, 32)
    m = Mesh(55)  # arbalete, tire vers +Y ; crosse le long de Y
    m.box(5, 58, 6, WOOD, 1, xf((0, 14, 0)))
    m.box(5, 7, 16, WOOD_D, 1, xf((0, -2, -14), (12, 0, 0)))
    for s in (-1, 1):
        m.tube([(0, 36, 4), (s * 18, 34, 4), (s * 32, 22, 4)], [3, 2.4, 1.2], 5, IRON)
        m.tube([(s * 32, 22, 4), (0, 6, 6)], [.5, .5], 3, BONE)
    m.lathe([(1.6, 0), (3, 34), (.3, 44)], 5, (.45, 1, .3), GLOW, xf((0, 4, 8), (-90, 0, 0)))
    m.save("SM_H1_Weapon")

    # 2 - Ignara
    m = Mesh(56)
    for k in range(11):
        q = math.radians(-150 + 300 * k / 10 - 90)
        h = 20 + 9 * math.sin(k * 1.9) + (8 if 3 < k < 7 else 0)
        c, s = math.cos(q), math.sin(q)
        m.tube([(c * 10, s * 11 - 1, 168), (c * 14, s * 15 - 3, 176 + h * .3), (c * 10, s * 12 - 7, 178 + h)], [5.4, 4, .4], 5, (1, .26 + .03 * (k % 4), .03), GLOW)
    m.lathe([(13.2, 168), (13.6, 172)], 10, GOLD, 1, xf((0, -.5, 0)), squash=1.1)
    m.blob(3, (1, .6, .1), GLOW, xf((0, 14.5, 171)))
    m.save("SM_H2_Head")
    m = Mesh(57)
    m.lathe([(19, 122), (19.5, 134), (16, 146), (11, 150)], 9, (.20, .03, .03), 1, None, squash=.78)
    m.lathe([(18, 146), (23, 156), (21, 157)], 9, GOLD, 1, xf((0, -4, 0)), squash=.7)
    cape(m, G, 146, 40, 17, 30)
    m.save("SM_H2_Body")
    pauldrons(2, (.25, .05, .03), 9.5, 2.5)
    belt(2, (.12, .03, .03), GOLD, True, TEAM, 62)

    def staff(m, col):
        m.tube([(0, 0, -72), (0, 0, 0), (1.5, 0, 56)], [1.8, 2.1, 2.4], 6, col)
    m = Mesh(58)
    staff(m, WOOD_D)
    for k in range(4):
        q = k * math.pi / 2
        m.tube([(1.5, 0, 54), (1.5 + math.cos(q) * 10, math.sin(q) * 10, 62), (1.5 + math.cos(q) * 8, math.sin(q) * 8, 78)], [2, 1.8, .4], 5, GOLD)
    m.blob(7.5, (1, .33, .04), GLOW, xf((1.5, 0, 70), (0, 0, 0), (1, 1, 1.35)), 1, .18)
    m.save("SM_H2_Weapon")

    # 3 - Gorn
    st, sl = (.15, .155, .155), (.30, .31, .30)
    m = Mesh(59)
    m.blob(17, st, 1, xf((0, 0, 167), (0, 0, 0), (.95, 1.0, 1.0)), 2, .07, sl)
    m.box(26, 9, 7, sl, 1, xf((0, 13, 168), (-10, 0, 0)), .8)
    m.box(20, 9, 13, st, 1, xf((0, 12, 148)), 1.1)
    for s in (-1, 1):
        m.blob(3, (.1, 1, .9), GLOW, xf((s * 6.5, 16.5, 165)), 1, 0)
    m.box(9, 26, 9, MOSS, 1, xf((0, -2, 180)), .5)
    m.save("SM_H3_Head")
    m = Mesh(61)
    m.blob(27, st, 1, xf((0, 1, 134), (0, 0, 0), (1.05, .82, .82)), 2, .08, sl)
    m.lathe([(8, 0), (5, 5)], 6, (.1, .9, .8), GLOW, xf((0, 21, 134), (-90, 0, 0)))
    for s in (-1, 0, 1):
        m.lathe([(7, 0), (5, 14), (.5, 32 - abs(s) * 8)], 5, (.12, .85, .78), GLOW, xf((s * 13, -17, 140), (34, s * 14, 0)))
    m.save("SM_H3_Body")
    for side, nm in ((1, "ArmL"), (-1, "ArmR")):
        m = Mesh(62)
        m.blob(17, st, 1, xf((side * 26, 0, 149), (0, side * 25, 0), (1.1, 1.05, .9)), 2, .1, sl)
        m.box(15, 14, 11, MOSS, 1, xf((side * 28, 0, 159), (0, side * 25, 0)), .6)
        m.save("SM_H3_" + nm)
    belt(3, st, (.12, .85, .78), True, TEAM, 34)
    m = Mesh(63)
    m.tube([(0, 0, -34), (0, 0, 62)], [2.8, 2.8], 6, WOOD_D)
    m.box(24, 46, 28, st, 1, xf((0, 0, 58)), .92)
    m.box(26, 9, 30, GOLD, 1, xf((0, 0, 57)), .95)
    for s in (-1, 1):
        m.lathe([(8, 0), (6.5, 2)], 6, (.12, .95, .85), GLOW, xf((0, s * 22, 72), (-90 * s, 0, 0)))
    m.save("SM_H3_Weapon")

    # 4 - Vesper
    vi = (.055, .025, .10)
    m = Mesh(64)
    hood(m, vi)
    m.box(17, 6, 12, (.02, .02, .03), 1, xf((0, 10, 149), (-8, 0, 0)), .9)
    for s in (-1, 1):
        m.box(5.5, 1.6, 1.9, (.75, .2, 1), GLOW, xf((s * 4.6, 13.6, 164), (0, s * -14, 0)))
    m.save("SM_H4_Head")
    m = Mesh(65)
    m.lathe([(18.5, 122), (19.5, 135), (17, 147), (12, 151)], 9, (.05, .045, .06), 1, None, squash=.78)
    m.lathe([(17, 147), (18, 153), (13, 155)], 9, vi, 1, xf((0, -1, 0)), squash=.85)
    for s in (-1, 1):
        a = 11 * s
        for i in range(5):
            t = i / 5
            t2 = (i + 1) / 5
            m.quad2((a - 9, -13 - 14 * t, 146 - 88 * t), (a + 9, -13 - 14 * t, 146 - 88 * t), (a * (1 + .4 * t2) + 9 - 7 * t2, -13 - 14 * t2, 146 - 88 * t2), (a * (1 + .4 * t2) - 9 + 7 * t2, -13 - 14 * t2, 146 - 88 * t2), G, TEAM)
    m.save("SM_H4_Body")
    pauldrons(4, (.06, .05, .08), 9.5, 3, (.35, .12, .55))
    belt(4, (.05, .04, .06), (.6, .2, .9), True, 1.0, 30)
    for nm in ("Weapon", "WeaponL"):
        m = Mesh(66)
        m.tube([(0, 0, -8), (0, 0, 7)], [1.7, 1.7], 5, WOOD_D)
        m.box(4, 13, 2.6, (.35, .12, .55), 1, xf((0, 0, 7)))
        m.rings([[(1.2, 0, 10), (0, 4.2, 10), (-1.2, 0, 10), (0, -4.2, 10)], [(1, 1, 32), (0, 5, 32), (-1, 1, 32), (0, -2, 32)], [(.1, 7, 50), (0, 7.1, 50), (-.1, 7, 50), (0, 6.9, 50)]], [(0, 0, 10), (0, 1.5, 32), (0, 7, 50)], (.62, .25, .95), GLOW)
        m.save("SM_H4_" + nm)

    # 5 - Elwen
    hair = (.62, .64, .72)
    m = Mesh(67)
    m.blob(14.6, hair, 1, xf((0, -4, 169), (0, 0, 0), (1, 1.05, .98)), 2, .05)
    for k in range(7):
        q = math.radians(180 + 180 * k / 6)
        c, s = math.cos(q), math.sin(q)
        m.tube([(c * 11, s * 11 - 3, 166), (c * 15, s * 14 - 5, 146), (c * 13, s * 13 - 9, 122 + 6 * math.sin(k * 2)), (c * 10, s * 10 - 9, 108)], [4.4, 4.8, 3.6, .6], 5, hair)
    m.tube([(20 * math.sin(math.radians(a)), 3, 190 - 17 * math.cos(math.radians(a))) for a in range(-125, 126, 25)], [.6, 1.8, 2.6, 3.2, 3.6, 3.8, 3.6, 3.2, 2.6, 1.8, .6], 5, (.55, .8, 1), GLOW)
    m.save("SM_H5_Head")
    m = Mesh(68)
    m.lathe([(18.5, 122), (19, 134), (16, 146), (10, 150)], 9, (.42, .44, .56), 1, None, squash=.78)
    m.lathe([(19.5, 139), (20.5, 146), (15, 152)], 10, (.10, .15, .36), 1, xf((0, -1, 0)), squash=.8)
    m.blob(3.4, (.5, .8, 1), GLOW, xf((0, 16.5, 143)))
    cape(m, G, 148, 34, 17, 31)
    m.save("SM_H5_Body")
    pauldrons(5, (.36, .38, .50), 8.5)
    belt(5, (.10, .15, .36), (.7, .75, .85), True, TEAM, 66)
    m = Mesh(69)
    staff(m, (.42, .42, .48))
    m.tube([(1.5, 17 * math.sin(math.radians(a)), 74 - 17 * math.cos(math.radians(a))) for a in range(-140, 141, 28)], [.5, 1.8, 2.6, 3.1, 3.4, 3.6, 3.4, 3.1, 2.6, 1.8, .5], 5, (.65, .68, .78))
    m.blob(5.6, (.45, .78, 1), GLOW, xf((1.5, 0, 77)), 1, .08)
    m.save("SM_H5_Weapon")


# ===================================================================== Relief
def terrain(part, parts):
    """Bande verticale du terrain. R = terre, V = roche, B = ombre/mousse."""
    step = 50.0
    nx, ny = int((L.MAX_X - L.MIN_X + 2400) / step), int((L.MAX_Y - L.MIN_Y + 1600) / step)
    x0, y0 = L.MIN_X - 1200, L.MIN_Y - 800
    i0, i1 = nx * part // parts, nx * (part + 1) // parts

    def vnoise(x, y):
        xi, yi = math.floor(x), math.floor(y)
        fx, fy = x - xi, y - yi
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

        def h(a, b):
            q = math.sin(a * 127.1 + b * 311.7) * 43758.5453
            return q - math.floor(q)
        return (h(xi, yi) * (1 - fx) + h(xi + 1, yi) * fx) * (1 - fy) + (h(xi, yi + 1) * (1 - fx) + h(xi + 1, yi + 1) * fx) * fy

    H, D = {}, {}
    for i in range(i0 - 1, i1 + 2):
        for j in range(-1, ny + 2):
            x, y = x0 + i * step, y0 + j * step
            s = L.sdf(x, y)
            if s <= 0:
                h = 0.0
            else:
                t = min(1.0, s / 85)
                h = 178 * t * t * (3 - 2 * t) + 46 * (vnoise(x / 130, y / 130) - .35) * t + 95 * vnoise(x / 700 + 9, y / 700) * min(1.0, max(0.0, (s - 90) / 500))
            H[i, j], D[i, j] = h, s

    m = Mesh()
    idx = {}
    for i in range(i0, i1 + 1):
        for j in range(ny + 1):
            x, y = x0 + i * step, y0 + j * step
            h, s = H[i, j], D[i, j]
            n = norm(((H[i - 1, j] - H[i + 1, j]) / (2 * step), (H[i, j - 1] - H[i, j + 1]) / (2 * step), 1.0))
            ld, pd = L.lane_dist(x, y), L.path_dist(x, y)
            w = vnoise(x / 170, y / 170) * 110 - 55
            dirt = max(1 - max(0, ld - 215 + w) / 150, (1 - max(0, pd - 75 + w * .6) / 130) * .75, min(1, max(0, (1060 + w - math.hypot(abs(x) - 5750, y)) / 260)) * .85, 0)
            rk = min(1.0, max(0.0, (1 - n[2]) * 3.0))
            sh = min(1.0, max(0.0, (s + 120) / 130)) if s < 10 else max(0.0, 1 - (s - 10) / 90) * .5
            idx[i, j] = len(m.v)
            m.v.append((x, y, h))
            m.n.append(n)
            m.c.append((min(1, dirt) if s < 0 else 0.0, rk, sh, 1.0))
    for i in range(i0, i1):
        for j in range(ny):
            a, b, c, d = idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]
            # Sens de rotation : normale vers +Z avec n = (c-a) x (b-a)
            if abs(H[i, j] - H[i + 1, j + 1]) < abs(H[i + 1, j] - H[i, j + 1]):
                m.t += [(a, c, b), (a, d, c)]
            else:
                m.t += [(a, d, b), (b, d, c)]
    p, q, r = (m.v[k] for k in m.t[0])
    assert cross(sub(r, p), sub(q, p))[2] > 0, "sens des triangles inverse"
    m.save("SM_Terrain%d" % part)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[2] if len(sys.argv) > 2 else "all"
    if what in ("all", "props"):
        props()
    if what in ("all", "units"):
        units()
    if what in ("all", "gear"):
        gear()
    if what == "terrain":
        terrain(int(sys.argv[3]), int(sys.argv[4]))
    if what == "all":
        for k in range(4):
            terrain(k, 4)
    print("ok", what)
