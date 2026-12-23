"""Batiments : tour, ruine de tour, Nexus, inhibiteur, fontaine, cristal, lanterne, ruines, relique.

Lancer : blender -b --factory-startup -P Art/buildings.py -- tour ruine nexus ...
Chaque pierre est un bloc taille et use ; tout est ensuite cuit dans des textures.
Alpha de la couleur = masque de couleur d'equipe, alpha du masque = lueur.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
import bpy
import numpy as np
from blib import *

M = {}


def mats():
    M.clear()
    M["st"] = paint("pierre", (.115, .108, .125), (.235, .222, .228), (.385, .362, .345), .035, .82, tint=.75, edge=1.2, cavity=.9, ao=16, bump=.4, moss=.12, bump_scale=.18)
    M["sd"] = paint("pierre_sombre", (.055, .054, .078), (.118, .114, .145), (.215, .205, .225), .035, .8, tint=.7, edge=1.2, cavity=.9, ao=16, bump=.4, moss=.42, bump_scale=.18)
    M["core"] = paint("coeur", (.020, .019, .026), (.032, .030, .040), (.050, .046, .055), .05, .9, ao=10, moss=0)
    M["gold"] = paint("or", (.165, .075, .018), (.420, .230, .058), (.760, .500, .175), .07, .38, 1.0, edge=1.1, cavity=.9, ao=8, bump=.22, bump_scale=.35, cool=.15)
    M["iron"] = paint("fer", (.040, .040, .052), (.095, .095, .115), (.190, .188, .205), .06, .45, .85, edge=1.4, cavity=.8, ao=8, bump=.3, bump_scale=.3)
    M["wood"] = paint("bois", (.050, .030, .020), (.120, .075, .045), (.210, .140, .085), .05, .85, streak=(1, 1, .12), edge=.9, ao=10, bump=.6, bump_scale=.5)
    M["cloth"] = paint("tissu", (.22, .22, .22), (.42, .42, .42), (.62, .62, .62), .035, .9, team=1, streak=(1, 1, .25), edge=.45, cavity=.65, ao=14, bump=.25, bump_scale=.9, cool=.0, cav_col=(.06, .06, .06))
    M["glow"] = paint("rune", (.45, .45, .45), (.75, .75, .75), (1.0, 1.0, 1.0), .05, .4, team=1, emis=1.0, edge=.3, cavity=.25, ao=4, cool=0, cav_col=(.3, .3, .3))
    M["gem"] = paint("cristal", (.16, .16, .16), (.42, .42, .42), (.95, .95, .95), .018, .22, team=1, emis=.75, edge=1.6, cavity=.3, ao=20, cool=0, edge_r=2.4, streak=(1, 1, .35), cav_col=(.10, .10, .10))
    M["fire"] = paint("braise", (.60, .16, .02), (1.0, .42, .06), (1.0, .80, .30), .06, .5, emis=1.0, edge=.2, cavity=.1, ao=4, cool=0)
    M["green"] = paint("vie", (.03, .30, .10), (.08, .70, .25), (.45, 1.0, .55), .05, .3, emis=.9, edge=1.0, cavity=.2, ao=6, cool=0)


def flag_cull(o, mask):
    set_col(o, "cull", np.asarray(mask, np.float32))
    return o


def finish(obs, nm, res=2048, ground=-14, target=(0, 0, 150), dist=1000, export_=True, touche=None, **pv):
    for o in obs:
        if "cull" not in o.data.color_attributes:
            flag_cull(o, np.zeros(len(o.data.vertices)))
    o = join(obs, nm)
    c = get_col(o, "cull")[:, 0]
    P = getV(o)
    b = bmesh.new()
    b.from_mesh(o.data)
    b.verts.ensure_lookup_table()
    dead = [f for f in b.faces if all(c[v.index] > .9 or P[v.index][2] < ground for v in f.verts)]
    bmesh.ops.delete(b, geom=dead, context="FACES")
    b.to_mesh(o.data)
    b.free()
    o.data.color_attributes.remove(o.data.color_attributes["cull"])
    log(nm, len(o.data.polygons), "faces")
    unwrap(o, 62, .0015)
    bake(o, nm[3:], res, 16, touche=touche)
    export(o, nm)
    preview(nm, target, dist, samples=40, res=(800, 800), **pv)
    bpy.data.objects.remove(o)


def ring(r0, depth, h, z, n, mat, seed, gap=1.6, prof=None, sub=5, wear=1.0, da=0.0, jit=1.2, skip=()):
    """Assise de blocs courbes autour de l'axe ; faces cachees vers l'interieur retirees."""
    r = np.random.default_rng(seed)
    out = []
    for i in range(n):
        if i in skip:
            r.random(3)
            continue
        w = 2 * math.pi * (r0 + depth) / n - gap
        o = block(depth, w, h - gap * .5, seed * 131 + i, mat, sub, wear)
        P = getV(o)
        cull = P[:, 0] < -depth * .30
        rad = r0 + depth / 2 + P[:, 0] + r.uniform(-jit, jit)
        g = np.random.default_rng(seed * 977 + i)               # chaque pierre a pousse ou s'est affaissee a sa facon
        if wear >= .75:
            P[:, 2] += (P[:, 1] / max(w, 1)) * g.normal(0, 1.5) + (P[:, 0] / depth) * g.normal(0, 1.2)
            if g.random() < .16:
                rad = rad + g.uniform(-4.5, 4.0)
                P[:, 2] -= g.uniform(0, 2.6)
        a = da + 2 * math.pi * i / n + P[:, 1] / (r0 + depth)
        zz = z + P[:, 2]
        if prof:
            rad = rad + np.interp(zz, [q[0] for q in prof], [q[1] for q in prof])
        setV(o, np.stack([np.cos(a) * rad, np.sin(a) * rad, zz], 1))
        out.append(flag_cull(o, cull))
    return out


def disc(r, z, mat, seg=48, t=4):
    return lathe([(0.01, z - t), (r, z - t), (r, z), (0.01, z)], seg, mat, smooth=False)


def paving(rings, z, h, mat, seed, gap=1.8, sub=5, wear=.8):
    """Dallage en anneaux concentriques : rings = [(rayon interieur, rayon exterieur, nombre)]."""
    out = []
    for k, (a, b, n) in enumerate(rings):
        for o in ring(a, b - a - gap, h, z - h, n, mat, seed + k, gap, None, sub, wear, k * .37, .4):
            P = getV(o)
            get = np.random.default_rng(len(out) + seed).uniform(-1.2, .8)
            P[:, 2] += get
            setV(o, P)
            flag_cull(o, P[:, 2] < z - h * .7)
            out.append(o)
    return out


def gold_ring(r, z, h, t=3.0, studs=0, mat="gold", seg=72):
    o = [lathe([(r - 2, z), (r + t * .6, z), (r + t, z + h * .18), (r + t * .55, z + h * .34), (r + t * .55, z + h * .66), (r + t, z + h * .82), (r + t * .6, z + h), (r - 2, z + h)], seg, M[mat], cap=False)]
    for i in range(studs):
        a = 2 * math.pi * i / studs
        b = ico(2, M[mat], "clou")
        o.append(place(b, (math.cos(a) * (r + t * .8), math.sin(a) * (r + t * .8), z + h / 2), s=(h * .2,) * 3))
    return o


def rune(seed, r, a0, z, s, w=1.4):
    """Glyphe lumineux grave sur un cylindre de rayon r."""
    g = np.random.default_rng(seed)
    pts = {0: (-1, -1), 1: (1, -1), 2: (1, 1), 3: (-1, 1), 4: (0, 0), 5: (0, 1.4), 6: (0, -1.4), 7: (-1, 0), 8: (1, 0)}
    sets = [[(5, 6), (3, 4), (4, 2)], [(5, 7), (7, 6), (6, 8), (8, 5)], [(3, 1), (0, 4), (5, 4)], [(5, 6), (7, 0), (8, 2)], [(3, 5), (5, 2), (5, 6), (7, 8)], [(0, 5), (5, 1), (7, 8)]]
    out = []
    for a, b in sets[seed % len(sets)]:
        p, q = np.array(pts[a]) * s, np.array(pts[b]) * s
        L = [p + (q - p) * t for t in np.linspace(0, 1, 5)]
        path = [(math.cos(a0 + u / r) * r, math.sin(a0 + u / r) * r, z + v) for u, v in L]
        out.append(tube(path, [w] * 5, 6, M["glow"]))
    return out


def banner(a, r_top, r_bot, z_top, z_bot, w, seed, emblem=True):
    """Etendard en tissu, plis verticaux, bas en pointe, galon dore."""
    nu, nv = 20, 34
    rg = np.random.default_rng(seed)
    ph = rg.uniform(0, 6)

    def pt(u, v, off=0.0):
        ww = w * (1 - .06 * math.sin(v * math.pi))
        y = u * ww * .5
        fold = 2.6 * math.sin(u * 7.5 + ph) * (.35 + .9 * v) + 1.4 * math.sin(v * 9 + u * 3 + ph)
        rr = r_top + (r_bot - r_top) * v + fold * .7 + off
        zz = z_top + (z_bot - z_top) * v - (1 - abs(u)) * v * w * .34
        q = a + y / max(rr, 1)
        return (math.cos(q) * rr, math.sin(q) * rr, zz)
    V, F = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            V.append(pt(i / nu * 2 - 1, j / nv))
    for j in range(nv):
        for i in range(nu):
            q = j * (nu + 1) + i
            F.append((q, q + nu + 1, q + nu + 2, q + 1))
    out = [mesh("etendard", V, F, M["cloth"])]
    e = [pt(-1, v, .8) for v in np.linspace(0, 1, 18)] + [pt(u, 1, .8) for u in np.linspace(-1, 1, 14)[1:-1]] + [pt(1, v, .8) for v in np.linspace(1, 0, 18)]
    out.append(tube(e, [1.5] * len(e), 6, M["gold"]))
    if emblem:                                       # losange et rayons brodes
        for s in (1.0, .55):
            L = [pt(s * .42 * math.cos(t), .46 + s * .20 * math.sin(t), 1.6) for t in np.linspace(0, 2 * math.pi, 5 if s == 1 else 25)]
            out.append(tube(L, [1.3] * len(L), 6, M["gold"]))
    b = tube([pt(-1.12, -.01, 1), pt(0, -.01, 2.2), pt(1.12, -.01, 1)], [2.6] * 3, 8, M["wood"])
    return out + [b]


def horn(pts, r0, r1, mat, n=40, bands=0, seg=16, rid=.10):
    """Griffe effilee a anneaux, avec cerclages dores."""
    S = spline(pts, n)
    t = np.linspace(0, 1, n)
    R = r0 + (r1 - r0) * t ** .9
    o = tube(S, R * (1 + rid * np.abs(np.sin(t * n * .55))), seg, mat, wob=r0 * .10, seed=int(abs(S[0][0]) * 7) % 91)
    out = [o]
    T = np.gradient(S, axis=0)
    for b in range(bands):
        i = int(n * (.12 + .2 * b))
        d = T[i] / np.linalg.norm(T[i])
        out.append(tube([S[i] - d * 4, S[i] - d * 3.2, S[i], S[i] + d * 3.2, S[i] + d * 4], np.array([.9, 1.22, 1.14, 1.22, .9]) * R[i], 20, M["gold"]))
    return out


def gem(h, r, seed, mat="gem", n=6, loc=(0, 0, 0), rt=(0, 0, 0), waist=.36):
    """Cristal taille : prisme a facettes nettes, pointes decalees."""
    g = np.random.default_rng(seed)
    V, F = [(g.normal() * r * .12, g.normal() * r * .12, 0)], []
    A = np.sort((np.arange(n) + g.uniform(-.22, .22, n)) * 2 * math.pi / n)
    for z, k in ((waist * h, .92), (waist * h + (1 - waist) * h * .52, 1.0)):
        for a in A:
            q = r * k * g.uniform(.88, 1.10)
            V.append((math.cos(a) * q, math.sin(a) * q, z + g.uniform(-.05, .05) * h))
    V.append((g.normal() * r * .15, g.normal() * r * .15, h))
    for i in range(n):
        j = (i + 1) % n
        F += [(0, 1 + j, 1 + i), (1 + i, 1 + j, 1 + n + j, 1 + n + i), (1 + n + i, 1 + n + j, 2 * n + 1)]
    o = mesh("gemme", V, F, M[mat], False)
    me = o.data
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.bevel(b, geom=b.edges[:], offset=r * .045, segments=1, affect="EDGES")
    bmesh.ops.triangulate(b, faces=b.faces[:])
    bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=2, use_grid_fill=True)
    b.to_mesh(me)
    b.free()
    return place(o, loc, rt)


# ------------------------------------------------------------------ Tour
BODY = [(20, 0), (70, -9), (130, -17), (200, -21), (232, -21), (262, 3), (300, 6)]


def base(R, n, seed, steps=2):
    o = []
    for k in range(steps):
        o += ring(R - 34 - k * 21, 34, 19, -8 + k * 17, n - k * 2, M["sd"], seed + k, sub=6, wear=1.5, da=k * .17, jit=2)
    return o


def tour():
    reset()
    mats()
    o = base(122, 16, 10)
    o.append(lathe([(74, 5), (64, 80), (56, 150), (52, 222), (54, 236)], 40, M["core"]))
    o.append(disc(96, 28, M["sd"]))
    z = 26
    for k, h in enumerate((30, 26, 25, 24, 23, 22, 21)):    # fut appareille
        o += ring(60, 22, h, z, 11 - (k > 3), M["st"], 20 + k, prof=BODY, da=k * .31, wear=1.15, jit=1.6)
        z += h
        if k == 3:                                          # ceinture de runes
            o += gold_ring(66, z + 1, 5, 4)
            o.append(lathe([(60, z), (64.5, z + 4), (64.5, z + 25), (60, z + 28)], 60, M["iron"], cap=False))
            for i in range(12):
                o += rune(i, 65.2, i * math.pi / 6 + .26, z + 14.5, 5.4)
            o += gold_ring(66, z + 23, 5, 4)
            z += 29
    # Corbeaux et couronne
    for i in range(12):
        a = i * math.pi / 6
        b = block(34, 13, 26, 300 + i, M["sd"], 5, 1.0)
        P = getV(b)
        P[:, 0] *= .45 + .55 * P[:, 2] / 26
        setV(b, P + (17, 0, 0))
        o.append(place(b, (math.cos(a) * 54, math.sin(a) * 54, z - 14), (0, 0, math.degrees(a))))
    zc = z + 10
    o += ring(56, 36, 17, zc, 14, M["sd"], 41, wear=1.0, jit=.8)
    o += gold_ring(91, zc + 4, 8, 3.5, 14)
    o.append(disc(70, zc + 8, M["core"]))
    o += paving([(36, 70, 11)], zc + 17, 9, M["st"], 47)
    o.append(disc(35, zc + 14, M["iron"]))
    o += gold_ring(33, zc + 12, 6, 3) + gold_ring(17, zc + 12, 5, 2.5)
    o.append(lathe([(0.01, zc + 13), (16, zc + 13), (14, zc + 17), (0.01, zc + 17)], 32, M["glow"]))
    o += ring(68, 20, 16, zc + 17, 16, M["st"], 43, skip=(1, 3, 5, 7, 9, 11, 13, 15), wear=1.2)
    # Contreforts sculptes et etendards
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        for k, (rr, ww, hh, zz) in enumerate(((92, 40, 46, 20), (84, 34, 40, 64), (76, 28, 34, 102))):
            b = block(42 - k * 5, ww, hh, 60 + i * 5 + k, M["sd"], 7, 1.3)
            o.append(place(b, (math.cos(a) * rr, math.sin(a) * rr, zz), (0, 0, math.degrees(a))))
        o += horn([(math.cos(a) * 88, math.sin(a) * 88, 126), (math.cos(a) * 106, math.sin(a) * 106, 146), (math.cos(a) * 98, math.sin(a) * 98, 182)], 11, 1.5, M["iron"], 20, 1)
        o += banner(a + math.pi / 4, 78, 86, zc + 4, 96, 46, 70 + i)
        g = gem(24, 7, 90 + i)
        o.append(place(g, (math.cos(a) * 106, math.sin(a) * 106, 60), (0, 0, 0)))
    # Griffes qui portent le cristal
    for i in range(4):
        a = i * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        zz = zc + 12
        o += horn([(c * 78, s * 78, zz - 4), (c * 104, s * 104, zz + 38), (c * 98, s * 98, zz + 88), (c * 66, s * 66, zz + 128), (c * 40, s * 40, zz + 138)], 16, 2, M["iron"], 48, 3, 18)
        o += horn([(c * 100, s * 100, zz + 46), (c * 120, s * 120, zz + 62), (c * 124, s * 124, zz + 86)], 7, .8, M["gold"], 14, 0, 12)
    finish(o, "SM_Turret", 2048, target=(0, 0, 190), dist=1250, el=38)


def ruine():
    reset()
    mats()
    r = np.random.default_rng(5)
    o = base(122, 16, 10)
    o.append(disc(96, 28, M["core"]))
    o.append(lathe([(60, 20), (54, 50), (30, 66), (0.01, 60)], 30, M["core"]))
    z = 26
    for k, (h, sk) in enumerate(((30, ()), (26, (2, 3, 7)), (25, (1, 2, 3, 4, 7, 8, 9)), (24, (0, 1, 2, 3, 4, 6, 7, 8, 9)))):
        o += ring(60, 22, h, z, 11, M["st"], 20 + k, prof=BODY, da=k * .31, wear=1.6, jit=3, skip=sk)
        z += h
    for i in range(26):
        a, d = r.uniform(0, 6.28), r.uniform(88, 185)
        s = r.uniform(.6, 1.2)
        o.append(place(block(26 * s, 36 * s, 24 * s, 400 + i, M["st" if r.random() < .6 else "sd"], 6, 2.0), (math.cos(a) * d, math.sin(a) * d, -5 + (6 if d < 125 else 0)), (r.uniform(-24, 24), r.uniform(-24, 24), r.uniform(0, 360))))
    for i in range(3):
        a = i * 2.1 + .4
        c, s = math.cos(a), math.sin(a)
        o += horn([(c * 70, s * 70, 22), (c * 130, s * 130, 18), (c * 170, s * 170, 8)], 13, 3, M["iron"], 26, 2)
    finish(o, "SM_TurretRuin", 1024, target=(0, 0, 40), dist=850)


def cristal():
    reset()
    mats()
    o = [gem(172, 37, 1, loc=(0, 0, 18)), gem(92, 13, 2, loc=(40, 4, 40), rt=(0, 11, 0)), gem(80, 11, 3, loc=(-24, 36, 48), rt=(-10, -7, 0)), gem(84, 12, 4, loc=(-24, -36, 40), rt=(10, -7, 0)), gem(46, 8, 5, loc=(18, 34, 96), rt=(-14, 8, 0))]
    finish(o, "SM_Crystal", 1024, -99, (0, 0, 100), 560)


def autel(nm, R, n, H, seed, big):
    reset()
    mats()
    o = ring(R * 1.12 - 38, 38, 22, -8, int(R / 7.5), M["sd"], seed, sub=6, wear=1.5, jit=2)
    o += ring(R * .96 - 34, 34, 20, 12, int(R / 8.5), M["st"], seed + 1, sub=6, wear=1.2, jit=1.5)
    o.append(disc(R * .93, 28, M["core"]))
    o += paving([(R * .60, R * .92, int(R / 9)), (R * .30, R * .505, int(R / 14))], 36, 12, M["st"], seed + 3)
    o.append(lathe([(R * .51, 26), (R * .512, 35), (R * .59, 35), (R * .60, 26)], 72, M["iron"], cap=False))
    for i in range(16 if big else 12):                       # cercle de runes au sol
        k = 16 if big else 12
        g = rune(i, R * .55, 0, 0, R * .026, 1.5 if big else 1.2)
        for q in g:                                          # couche la rune a plat
            P = getV(q)
            u, v = np.arctan2(P[:, 1], P[:, 0]) * R * .55, P[:, 2]
            d = np.hypot(P[:, 0], P[:, 1]) - R * .55
            a = i * 2 * math.pi / k + u / (R * .55)
            setV(q, np.stack([np.cos(a) * (R * .55 + v), np.sin(a) * (R * .55 + v), 35.6 + d], 1))
            q.data.flip_normals()
        o += g
    o += gold_ring(R * .505, 32, 6, 2.4)
    o += gold_ring(R * .595, 32, 6, 2.4)
    o += ring(R * .22, R * .10, 14, 34, 10, M["sd"], seed + 8)
    o += gold_ring(R * .31, 44, 6, 3, 10)
    o.append(lathe([(0.01, 44), (R * .29, 44), (R * .27, 50), (0.01, 50)], 48, M["glow"]))
    for i in range(n):
        a = 2 * math.pi * i / n + (0 if big else math.pi)
        c, s = math.cos(a), math.sin(a)
        for k, (w, h, zz, dd) in enumerate(((.36, .24, 8, 1.0), (.30, .17, 8 + H * .22, .99))):   # pylones
            b = block(R * (w - .04), R * w, H * h, seed * 7 + i * 5 + k, M["sd" if k == 0 else "st"], 8, 1.4)
            o.append(place(b, (c * R * dd, s * R * dd, zz), (0, 0, math.degrees(a))))
        zz = 8 + H * .38
        o += horn([(c * R * .98, s * R * .98, zz - 8), (c * R * 1.22, s * R * 1.22, zz + H * .22), (c * R * 1.10, s * R * 1.10, zz + H * .50), (c * R * .66, s * R * .66, zz + H * .68), (c * R * .42, s * R * .42, zz + H * .66)], R * .115, 2, M["iron"], 60, 4, 20)
        o += horn([(c * R * 1.17, s * R * 1.17, zz + H * .20), (c * R * 1.40, s * R * 1.40, zz + H * .32), (c * R * 1.44, s * R * 1.44, zz + H * .50)], R * .05, 1, M["gold"], 18, 0, 12)
        g = gem(H * .16, R * .055, seed + 40 + i)
        o.append(place(g, (c * R * 1.18, s * R * 1.18, 8 + H * .05)))
        if big:
            m = a + math.pi / n
            cc, ss = math.cos(m), math.sin(m)
            for k in range(3):                               # colonnes brisees entre les griffes
                o.append(place(block(R * .17, R * .17, 26, seed * 9 + i * 3 + k, M["st"], 6, 1.4), (cc * R * 1.0, ss * R * 1.0, 28 + k * 25), (0, 0, math.degrees(m) + k * 9)))
            top = lathe([(0.01, 0), (R * .11, 0), (R * .135, 7), (R * .11, 14), (0.01, 14)], 24, M["gold"])
            o.append(place(top, (cc * R, ss * R, 28 + 75)))
            o.append(place(gem(40, R * .06, seed + 70 + i, waist=.4), (cc * R, ss * R, 28 + 88)))
    finish(o, nm, 2048, target=(0, 0, H * .38), dist=R * 6.4, el=42)


def nexus():
    autel("SM_NexusBase", 185, 6, 330, 14, True)


def inhib():
    autel("SM_InhibBase", 120, 3, 205, 15, False)


def fontaine():
    reset()
    mats()
    o = ring(396, 38, 24, -14, 44, M["sd"], 1, wear=1.4, sub=6)
    o.append(disc(400, 2, M["core"], 64))
    o += paving([(334, 396, 34), (272, 326, 28), (150, 214, 17), (92, 150, 12)], 10, 10, M["st"], 5, sub=6)
    o += paving([(222, 264, 26)], 11, 10, M["sd"], 25, sub=5)
    o += gold_ring(268, 6, 6, 3, seg=96) + gold_ring(217, 6, 6, 3, seg=96) + gold_ring(329, 6, 6, 3, seg=96)
    for i in range(24):                                      # runes de la couronne
        for q in rune(i, 243, 0, 0, 9, 2.0):
            P = getV(q)
            u, v = np.arctan2(P[:, 1], P[:, 0]), P[:, 2]
            d = np.hypot(P[:, 0], P[:, 1]) - 243
            a = i * 2 * math.pi / 24 + u
            setV(q, np.stack([np.cos(a) * (243 + v), np.sin(a) * (243 + v), 11.4 + d], 1))
            q.data.flip_normals()
            o.append(q)
    o += ring(58, 34, 26, 4, 10, M["st"], 31, wear=1.2, sub=7)
    o += gold_ring(90, 20, 8, 3, 10)
    o.append(lathe([(0.01, 22), (58, 22), (60, 25), (40, 27), (0.01, 28)], 48, M["glow"]))
    for i in range(8):
        a = 2 * math.pi * (i + .5) / 8
        c, s = math.cos(a) * 404, math.sin(a) * 404
        p = ring(6, 24, 16, 0, 5, M["sd"], 50 + i, wear=1.3) + [lathe([(20, 14), (20, 22), (16, 28), (14.5, 60), (14, 120), (16, 140), (22, 148), (22, 156), (0.01, 156)], 28, M["st"])]
        for k in range(8):
            q = k * math.pi / 4
            p.append(tube([(math.cos(q) * 15.4, math.sin(q) * 15.4, 30), (math.cos(q) * 14.9, math.sin(q) * 14.9, 138)], [2.2, 2.2], 8, M["st"]))
        p += gold_ring(15, 26, 8, 4, seg=28) + gold_ring(20, 146, 8, 4, 8, seg=28)
        for k in range(4):
            q = k * math.pi / 2 + .5
            p += horn([(math.cos(q) * 17, math.sin(q) * 17, 154), (math.cos(q) * 27, math.sin(q) * 27, 176), (math.cos(q) * 17, math.sin(q) * 17, 204)], 5, .8, M["iron"], 14, 0, 10)
        p.append(gem(62, 13, 80 + i, loc=(0, 0, 160)))
        for q in p:
            o.append(place(q, (c, s, 0)))
    finish(o, "SM_Fountain", 4096, target=(0, 0, 40), dist=1700, el=48)


def lanterne():
    reset()
    mats()
    o = [tube(spline([(0, 0, -20), (3, 2, 60), (-4, -2, 130), (4, 0, 185), (30, 0, 214), (56, 0, 206)], 60), np.interp(np.linspace(0, 1, 60), [0, .1, .7, 1], [11, 8, 6, 2.4]), 16, M["wood"], wob=2.2, seed=4)]
    o.append(tube(spline([(1, 0, 150), (-16, 4, 170), (-22, 8, 194)], 14), np.linspace(4.5, 1, 14), 10, M["wood"], wob=1))
    for i in range(4):
        a = i * 1.57 + .3
        o.append(tube(spline([(0, 0, 26), (math.cos(a) * 14, math.sin(a) * 14, 8), (math.cos(a) * 32, math.sin(a) * 32, -8)], 14), np.linspace(6, 2, 14), 10, M["wood"], wob=1.2, seed=i))
    o += ring(8, 22, 13, -6, 6, M["sd"], 3, wear=1.6)
    x = 54
    o.append(tube([(x, 0, 208), (x, 0, 190)], [.9, .9], 6, M["iron"]))
    o.append(place(lathe([(0.01, 192), (4, 190), (17, 180), (18, 176), (0.01, 176)], 6, M["iron"], smooth=False), (x, 0, 0)))
    o.append(place(lathe([(0.01, 142), (15, 142), (16, 148), (0.01, 148)], 6, M["iron"], smooth=False), (x, 0, 0)))
    for k in range(6):
        a = k * math.pi / 3
        o.append(tube([(x + math.cos(a) * 14, math.sin(a) * 14, 146), (x + math.cos(a) * 15.5, math.sin(a) * 15.5, 178)], [1.3, 1.3], 6, M["iron"]))
    o.append(place(lathe([(0.01, 148), (8, 151), (10.5, 160), (7, 170), (0.01, 176)], 16, M["fire"]), (x, 0, 0)))
    finish(o, "SM_Lantern", 1024, -14, (20, 0, 100), 620, el=25)


def ruines():
    """Arche brisee moussue."""
    reset()
    mats()
    r = np.random.default_rng(8)
    o = []
    for sx, n in ((-1, 7), (1, 4)):
        z = -12
        o.append(place(block(74, 74, 24, 500 + sx, M["sd"], 9, 1.6), (0, sx * 92, z)))
        z += 22
        for k in range(n):
            h = r.uniform(26, 34)
            o.append(place(block(48, 48, h, 510 + k + sx * 20, M["st"], 9, 1.7), (r.normal() * 1.6, sx * 92 + r.normal() * 1.6, z), (0, 0, r.normal() * 4)))
            z += h - 1
        if n == 7:
            o.append(place(block(64, 64, 18, 540, M["sd"], 8, 1.3), (0, sx * 92, z)))
            for k in range(4):                             # depart de voute
                a = math.pi - k * .27
                o.append(place(block(42, 34, 36, 550 + k, M["st"], 8, 1.4), (0, math.cos(a) * 92 + 0, z + 14 + math.sin(a) * 92), (0 + math.degrees(math.pi - a) * -1, 0, 0)))
    for i in range(9):
        a, d = r.uniform(0, 6.28), r.uniform(50, 130)
        s = r.uniform(.5, 1.0)
        o.append(place(block(38 * s, 46 * s, 32 * s, 570 + i, M["st" if i % 3 else "sd"], 7, 2.0), (math.cos(a) * d * .8, 40 + math.sin(a) * d, -8), (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 360))))
    finish(o, "SM_Ruin", 2048, target=(0, 0, 110), dist=950, az=-20)


def petits():
    """Relique de soin, projectile, eclat."""
    reset()
    mats()
    o = [gem(76, 19, 3, "green", loc=(0, 0, -36))]
    for i in range(3):
        a = i * 2.094
        o += horn([(34 * math.cos(q / 8 * 2.1 + a), 34 * math.sin(q / 8 * 2.1 + a), -4 + 6 * math.sin(q)) for q in range(7)], 3.4, 1, M["gold"], 30, 0, 12)
    finish(o, "SM_Relic", 1024, -99, (0, 0, 0), 260)
    reset()
    mats()
    b = lathe([(0.01, -26), (7, -14), (11, 0), (10, 10), (5, 20), (0.01, 26)], 20, M["glow"])
    o = [place(b, r=(0, 90, 0))]
    unwrap(o[0])
    export(o[0], "SM_Bolt")
    g = gem(100, 24, 9, "glow", 5, loc=(0, 0, -50))
    unwrap(g)
    export(g, "SM_Shard")


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        globals()[what]()
    log("FINI")
