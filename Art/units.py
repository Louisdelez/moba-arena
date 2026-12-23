"""Sbires, monstres de la jungle et Filandre, l'araignee geante.  Avant = +X, pieds a z=0.

Lancer : blender -b --factory-startup -P Art/units.py -- melee mage siege colosse loup golem follet boss patte oeufs toile cocon
La couleur de sommet porte l'animation de marche : R = groupe (0 ou 1, .5 = fixe), G = distance sous la hanche / 100.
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
    c = dict(ao=9, cavity=.85)
    M["cloth"] = paint("tissu", (.20, .20, .20), (.40, .40, .40), (.62, .62, .62), .05, .9, team=1, streak=(1, 1, .22), edge=.6, bump=.25, bump_scale=1.1, cool=0, cav_col=(.05, .05, .05), **c)
    M["tmetal"] = paint("metal_equipe", (.24, .24, .24), (.44, .44, .44), (.72, .72, .72), .06, .38, .35, team=1, edge=1.5, bump=.2, bump_scale=.4, cool=0, cav_col=(.05, .05, .05), **c)
    M["robe"] = paint("robe", (.045, .032, .038), (.100, .072, .074), (.175, .130, .120), .05, .9, streak=(1, 1, .22), edge=.7, bump=.3, bump_scale=1.1, **c)
    M["leather"] = paint("cuir", (.060, .030, .018), (.145, .078, .042), (.260, .155, .085), .07, .7, edge=1.1, bump=.35, bump_scale=.6, **c)
    M["iron"] = paint("fer", (.060, .062, .078), (.150, .152, .175), (.310, .312, .335), .06, .42, .85, edge=1.5, bump=.25, bump_scale=.4, **c)
    M["dark"] = paint("fer_noir", (.022, .022, .032), (.058, .057, .075), (.130, .126, .150), .06, .42, .8, edge=1.6, bump=.25, bump_scale=.4, **c)
    M["gold"] = paint("or", (.190, .085, .020), (.460, .255, .062), (.820, .560, .200), .08, .36, 1.0, edge=1.1, bump=.2, bump_scale=.5, cool=.1, **c)
    M["wood"] = paint("bois", (.055, .032, .020), (.135, .083, .048), (.240, .160, .095), .06, .85, streak=(1, 1, .15), edge=1.0, bump=.6, bump_scale=.7, **c)
    M["bone"] = paint("os", (.200, .150, .095), (.430, .360, .255), (.700, .630, .490), .06, .6, streak=(1, 1, .4), edge=.7, bump=.35, bump_scale=.6, **c)
    M["void"] = paint("ombre", (.006, .005, .010), (.010, .009, .016), (.018, .016, .026), .05, .9, edge=.2, **c)
    M["eye"] = paint("oeil", (.6, .6, .6), (.9, .9, .9), (1, 1, 1), .05, .3, team=1, emis=1, edge=0, cavity=0, ao=2, cool=0)
    M["stone"] = paint("pierre", (.062, .064, .072), (.140, .142, .150), (.260, .258, .255), .03, .85, moss=.95, edge=1.2, bump=.5, bump_scale=.2, tint=.5, cavity=.9, ao=16)
    M["rune"] = paint("rune_verte", (.05, .55, .22), (.16, .95, .42), (.60, 1.0, .70), .05, .3, emis=1, edge=.5, cavity=.1, ao=4, cool=0)
    M["amber"] = paint("ambre", (.75, .16, .010), (1.0, .40, .035), (1.0, .78, .25), .05, .2, emis=.95, edge=1.0, cavity=.25, ao=6, cool=0, cav_col=(.4, .05, 0))
    M["ghost"] = paint("spectre", (.020, .16, .34), (.05, .42, .72), (.45, .92, 1.0), .022, .5, emis=.85, edge=.8, cavity=.3, ao=20, cool=0, streak=(1, 1, .4), cav_col=(.01, .06, .20))


def anim(o, group=.5, hip=None, fade=8):
    P = getV(o)
    A = np.zeros((len(P), 4), np.float32)
    A[:, 0], A[:, 3] = group, 1
    if hip is not None:
        A[:, 1] = np.clip((hip - P[:, 2]) / 100, 0, 1)
    set_col(o, "anim", A)
    return o


def piece(o, num, w=1.0):
    """Piece articulee : 1 bras de l'arme, 2 autre bras, 3 tete, 4 etoffe, 5 roue avant, 6 roue arriere, 7 canon ; w = entrainement (nombre ou tableau)."""
    A = np.zeros((len(o.data.vertices), 4), np.float32)
    A[:, 0], A[:, 2], A[:, 3] = .5, num / 8, w
    set_col(o, "anim", A)
    return o


def blob(c, r, mat=None, rt=(0, 0, 0), sub=4, rough=0.0, seed=0):
    o = ico(sub, M.get(mat), "b")
    P = getV(o)
    if rough:
        P = P * (1 + rough * fbm(P * 1.8 + seed * 2.7, 3, seed))[:, None]
    setV(o, P)
    return place(o, c, rt, (r, r, r) if np.isscalar(r) else r)


def limb(pts, radii, mat=None, seg=14, n=None, wob=0.0, seed=0):
    n = n or 6 * len(pts)
    S = spline(pts, n)
    R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii)
    return tube(S, R, seg, M.get(mat), wob=wob, seed=seed)


def sculpt(parts, mat, voxel=2.0, smooth=6, faces=6000):
    """Fond des volumes en une seule peau lisse (remaillage + lissage), facon argile."""
    for o in parts:
        o.data.materials.clear()
    o = join(parts, "chair")
    o.data.attributes.active = None
    apply_mod(o, "REMESH", mode="VOXEL", voxel_size=voxel, use_smooth_shade=True)
    if smooth:
        apply_mod(o, "SMOOTH", factor=.5, iterations=smooth)
    if len(o.data.polygons) > faces:
        apply_mod(o, "DECIMATE", ratio=faces / len(o.data.polygons))
    o.data.materials.append(M[mat])
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    return o


def displace(o, f):
    P = getV(o)
    setV(o, P + getN(o) * np.asarray(f(P))[:, None])
    return o


def hairs(o, n, L, w, mat, seed=0, back=(-1, 0, -.25), lift=.45, mask=None, tri=False):
    """Poils ou touffes : petites lames effilees plantees sur la surface."""
    r = np.random.default_rng(abs(int(seed)))
    me = o.data
    me.calc_loop_triangles()
    T = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", T)
    T = T.reshape(-1, 3)
    P, N = getV(o), getN(o)
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    if mask is not None:
        ar = ar * np.clip(mask((a + b + c) / 3), 0, None)
    k = r.choice(len(T), n, p=ar / ar.sum())
    u, v = r.random(n), r.random(n)
    f = u + v > 1
    u[f], v[f] = 1 - u[f], 1 - v[f]
    p = a[k] + (b[k] - a[k]) * u[:, None] + (c[k] - a[k]) * v[:, None]
    nn = N[T[k, 0]]
    d = nn * lift + np.asarray(back, float) + r.normal(size=(n, 3)) * .22
    d -= nn * np.minimum((d * nn).sum(1), 0)[:, None]
    d /= np.linalg.norm(d, axis=1)[:, None]
    s = np.cross(d, nn)
    s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9
    l = L * r.uniform(.6, 1.3, (n, 1))
    V = np.stack([p - s * w - nn * .8, p + s * w - nn * .8, p + d * l * .5 + nn * w * .8, p + d * l], 1).reshape(-1, 3)
    i = np.arange(n) * 4
    F = np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i, i + 2, i + 3], 1), np.stack([i + 1, i + 3, i + 2], 1)])
    return mesh("poils", V, F, M[mat])


def robe(prof, folds, depth, mat, seg=54, squash=.92, seed=0, tear=0.0):
    """Robe a plis : le rayon ondule de plus en plus vers le bas. prof = [(rayon, z)] de bas en haut."""
    z = np.array([q[1] for q in prof], float)
    r = np.array([q[0] for q in prof], float)
    zz = np.linspace(z[0], z[-1], 22)
    rr = np.interp(zz, z, r)
    V, F = [], []
    for i, (q, h) in enumerate(zip(rr, zz)):
        t = 1 - i / 21
        for k in range(seg):
            a = 2 * math.pi * k / seg
            f = 1 + depth * t * (math.cos(a * folds + seed) + .4 * math.cos(a * (folds * 2 - 3) + seed * 2))
            V.append((math.cos(a) * q * f, math.sin(a) * q * f * squash, h + (tear * math.sin(a * 9 + seed) * (i == 0))))
    for i in range(21):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F.append((a, b, b + seg, a + seg))
    F.append(tuple(range(21 * seg, 22 * seg)))
    F.append(tuple(range(seg))[::-1])
    return mesh("robe", V, F, M[mat])


def horn(pts, r0, r1, mat="bone", n=24, seg=12):
    t = np.linspace(0, 1, n)
    return tube(spline(pts, n), (r0 + (r1 - r0) * t ** .9) * (1 + .09 * np.abs(np.sin(t * n * .6))), seg, M[mat])


def band(r, z, h, t=1.2, mat="gold", squash=1.0, seg=40):
    return lathe([(r - 1, z), (r + t, z + h * .15), (r + t * .6, z + h * .5), (r + t, z + h * .85), (r - 1, z + h)], seg, M[mat], squash=squash, cap=False)


def tilt(o, c, r):
    """Tourne autour d'un point."""
    P = getV(o) - np.asarray(c)
    setV(o, P @ rot(*r).T + np.asarray(c))
    return o


def done(obs, nm, res=1024, dist=420, z=55, ground=None, **pv):
    for o in obs:
        if "anim" not in o.data.color_attributes:
            anim(o)
    for o in obs:
        for k in [a.name for a in o.data.color_attributes if a.name != "anim"]:
            o.data.color_attributes.remove(o.data.color_attributes[k])
    o = join(obs, nm)
    unwrap(o, 66, .003)
    z1 = float(getV(o)[:, 2].max())
    bake(o, nm[3:], res, 20, float(np.clip(z1 * .013, 1.2, 4)), (1, 0, 0), (0, z1 * .7, .55))
    export(o, nm, get_col(o, "anim"))
    preview(nm, (0, 0, z), dist, samples=40, res=(640, 640), **{"az": -35, "el": 28, **pv})
    bpy.data.objects.remove(o)


# ------------------------------------------------------------------ Sbires
def boots(w=11, x=3, big=1.0, mat="leather", hip=36):
    out = []
    for s, g in ((-1, 0.0), (1, 1.0)):
        b = sculpt([blob((x + 5 * big, s * w, 5 * big), (13 * big, 8 * big, 6.5 * big)), blob((x - 2, s * w, 9 * big), (8.5 * big, 8 * big, 9 * big)), limb([(x - 2, s * w, 8), (x - 1, s * w, hip)], [7.5 * big, 7 * big])], mat, 1.4, 4, 900)
        cu = place(band(8.6 * big, 15 * big, 4.5, 1.2, "iron"), (x - 2, s * w, 0))
        out += [anim(b, g, hip), anim(cu, g, hip)]
    return out


def face(x, z, s=1.0, wide=6.2):
    o = [blob((x, 0, z), (13.5 * s, 14.5 * s, 14.5 * s), "void", sub=3)]
    for y in (-1, 1):
        e = blob((x + 11.6 * s, y * wide * s, z + 1.2 * s), (2.6 * s, 3.7 * s, 2.5 * s), "eye", (y * 16, 0, y * 18), 2)
        o.append(e)
    return o


def arm(sh, el, ha, r, sleeve, glove, g, hip):
    a = limb([sh, el, ha], [r * 1.15, r * .95, r * .85], sleeve, 14, 14, .5)
    c = tilt(place(lathe([(r * .8, -5), (r * 1.55, -4), (r * 1.3, 4), (r * .9, 5)], 20, M[sleeve]), ha), ha, (0, 60, 0))
    h = sculpt([blob(ha, (r * 1.35, r * 1.3, r * 1.25)), blob((ha[0] + r * .9, ha[1] - math.copysign(r * .5, ha[1]), ha[2] + r * .5), r * .62), blob((ha[0] + r * 1.0, ha[1], ha[2] - r * .4), (r * .85, r * 1.0, r * .7))], glove, 1.0, 3, 500)
    return [a, c, h]


def melee():
    reset()
    mats()
    o = boots()
    o.append(robe([(31, 12), (27, 28), (21, 46), (17, 58)], 11, .085, "cloth", seed=1, tear=2))
    o.append(robe([(25.5, 9), (24, 26), (18, 48)], 9, .06, "robe", seed=3, tear=2))
    o.append(band(19.6, 44, 6, 2, "leather", .95))
    o.append(place(lathe([(5.5, 0), (6, 1.5), (4, 3.4), (0.01, 4)], 18, M["gold"]), (19.5, 0, 47), (0, 90, 0)))
    o.append(displace(lathe([(17, 48), (22, 54), (23.5, 63), (20, 71), (13, 76)], 40, M["tmetal"], squash=1.12), lambda P: np.where(np.abs(P[:, 1]) < 1.6, 1.4, 0)))
    o.append(band(13.6, 74, 4, 1.8, "gold", 1.05))
    o += face(4, 86)
    # Casque a cimier, visiere et cornes
    h = lathe([(16.5, 78), (17.6, 86), (17.4, 94), (14.5, 103), (8, 109), (0.01, 111)], 44, M["tmetal"], squash=1.04)
    P = getV(h)
    a = np.arctan2(P[:, 1], P[:, 0])
    P[:, 2] += np.where((np.abs(a) < .80) & (P[:, 2] < 90), 9 + 4 * np.cos(a * 3.5), 0)
    setV(h, P)
    o.append(place(h, (0, 0, 0)))
    o.append(limb([(17.5, 0, 82), (18.6, 0, 92), (16, 0, 101), (8, 0, 109)], [1.2, 2.3, 2.1, 1.2], "gold", 8, 14))
    o.append(tilt(place(band(17.4, 95, 4.5, 1.4, "gold", 1.04), (0, 0, 0)), (0, 0, 97), (0, 8, 0)))
    for s in (-1, 1):
        o.append(horn([(-1, s * 15, 98), (0, s * 27, 100), (3, s * 34, 111), (5, s * 31, 124)], 5, .6))
        pad = displace(blob((0, s * 25, 68), (13, 12, 9.5), "tmetal", (s * -22, 0, 0)), lambda P: .8 * np.cos(P[:, 2] * 1.1))
        o += [pad, blob((0, s * 27, 75), (3, 3, 4.5), "gold", sub=2)]
    crest = [limb([(-2 - i * 3.4, 0, 108 - i * i * .5), (-6 - i * 4.6, 0, 124 - i * 3.4), (-13 - i * 5, 0, 128 - i * 5.5)], [3.2, 3.6, .6], "cloth", 8, 10) for i in range(5)]
    o += crest
    # Masse et bouclier
    o += arm((2, -27, 64), (10, -34, 50), (23, -30, 50), 6.4, "robe", "leather", .5, 0)
    o.append(limb([(17, -30, 36), (25, -30, 58), (33, -30, 82)], [2.1, 2.1, 2.3], "wood", 10, 10))
    ball = blob((35.5, -30, 88), 9.2, "iron", sub=3)
    o += [ball, tilt(place(band(3.4, 74, 5, 1), (31, -30, 0)), (31, -30, 76), (0, 20, 0))]
    for k in range(9):
        q = np.random.default_rng(k).normal(size=3)
        q /= np.linalg.norm(q)
        c = np.array([35.5, -30, 88])
        o.append(tube([c + q * 7, c + q * 11, c + q * 15.5], [3.1, 2.2, .3], 8, M["iron"]))
    o += arm((2, 27, 64), (11, 34, 52), (19, 28, 50), 6.4, "robe", "leather", .5, 0)
    sh = [lathe([(0.01, 5), (9, 4), (20, 1), (25, -2.5), (25, -4), (0.01, -2)], 44, M["cloth"]), lathe([(23, -4.5), (27.5, -4), (28, -1), (24, 1.2), (22, .5)], 44, M["iron"], cap=False), lathe([(0.01, 11), (5, 9.5), (8.5, 6), (9.5, 3), (0.01, 3)], 24, M["gold"])]
    for k in range(4):
        a = k * math.pi / 2 + .785
        sh.append(tube([(math.cos(a) * 8, math.sin(a) * 8, 4.8), (math.cos(a) * 16, math.sin(a) * 16, 3.4), (math.cos(a) * 24, math.sin(a) * 24, -.3)], [2.0, 1.6, 1.4], 8, M["iron"]))
    for q in sh:
        o.append(place(q, (28, 29, 48), (0, 82, 22)))
    done(o, "SM_MinionMelee")


def mage():
    reset()
    mats()
    o = boots(9, 3, .85)
    o.append(robe([(30, 6), (25, 24), (17, 46), (13, 60)], 12, .10, "robe", seed=2, tear=2.5))
    o.append(robe([(28, 22), (24, 38), (18, 54), (14, 66)], 10, .07, "cloth", seed=5, tear=2))
    o.append(band(16.8, 48, 5, 1.6, "gold", .94))
    for s in (-1, 1):                                    # etole brodee
        L = [(14, s * 6, 64), (22, s * 7, 46), (27, s * 8, 26), (29, s * 8, 14)]
        S = spline(L, 14)
        V = [(p[0] + 1.5, p[1] + d * 4.2, p[2]) for p in S for d in (-1, 1)]
        o.append(mesh("etole", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) if s else () for i in range(13)], M["gold"]))
    o.append(displace(blob((1, 0, 66), (17, 19, 8), "cloth"), lambda P: 1.0 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 9)))
    o += face(3, 79, .92)
    # Grand chapeau casse
    hat = lathe([(0.01, 84), (17, 84), (34, 80), (37, 82), (35, 85), (18, 90), (15, 100), (11, 114), (6.5, 127), (3, 138), (0.01, 141)], 48, M["cloth"])
    P = getV(hat)
    a = np.arctan2(P[:, 1], P[:, 0])
    rr = np.hypot(P[:, 0], P[:, 1])
    P[:, 2] += np.where(rr > 19, 4.5 * np.sin(a * 2 + .6) + 2 * np.sin(a * 5), 0) + 1.2 * np.sin(P[:, 2] * .7) * (rr < 17)
    t = np.clip((P[:, 2] - 92) / 48, 0, 1)
    P[:, 0] -= t ** 2 * 26 + 3
    P[:, 2] -= t ** 2 * 12
    setV(hat, P)
    o.append(tilt(hat, (0, 0, 84), (0, -7, 0)))
    o += [tilt(place(band(17.3, 87, 6, 1.6, "leather"), (-3.2, 0, 0)), (0, 0, 84), (0, -7, 0)), place(lathe([(0.01, 0), (5, 0), (5.4, 1.6), (0.01, 2.4)], 6, M["gold"], smooth=False), (15.4, 0, 93), (0, 82, 0))]
    o += arm((2, -17, 60), (10, -26, 48), (20, -26, 50), 6.8, "robe", "leather", .5, 0)
    o += arm((2, 17, 60), (12, 24, 47), (23, 15, 47), 6.8, "robe", "leather", .5, 0)
    o.append(limb([(21, -27, 2), (22, -26, 40), (20, -27, 74), (23, -26, 96)], [2.0, 2.2, 2.0, 2.4], "wood", 10, 24, .5))
    for k in range(3):
        a = k * 2.094 + .5
        o.append(horn([(23 + math.cos(a) * 2, -26 + math.sin(a) * 2, 92), (23 + math.cos(a) * 11, -26 + math.sin(a) * 11, 101), (23 + math.cos(a) * 7, -26 + math.sin(a) * 7, 117)], 2.6, .4, "gold", 16, 10))
    o.append(blob((23, -26, 107), (6, 6, 8.5), "eye", sub=1))
    done(o, "SM_MinionCaster", z=62)


ARTILLEUR = None


def siege():
    reset()
    mats()
    o = []
    r = np.random.default_rng(4)
    for i in range(6):                                   # plancher en planches
        b = block(100 + r.uniform(-5, 4), 9.2, 6, 700 + i, M["wood"], 7, .7)
        o.append(place(b, (0, -25 + i * 10, 30 + r.uniform(-.7, .7))))
    for s in (-1, 1):
        for k, z in enumerate((36, 46)):
            o.append(place(block(96 - k * 12, 5, 9, 720 + k + s, M["wood"], 7, .7), (-1, s * 28, z)))
        for x in (-38, 0, 36):
            o.append(place(block(5, 7, 27, 730 + x + s, M["iron"], 5, .5), (x, s * 29.5, 31)))
        p = [(-46 + 92 * t, s * (32.8), 50 - 9 * math.sin(t * 6.28) ** 2) for t in np.linspace(0, 1, 9)]
        q = mesh("tenture", [v for a in p for v in ((a[0], a[1], 55), (a[0], a[1] + s * .8, a[2] - 16))], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)[::s] for i in range(8)], M["cloth"])
        o.append(q)
        for x in (-30, 30):                              # roues a rayons
            w = [lathe([(17.5, -4), (22.5, -4.4), (23.5, 0), (22.5, 4.4), (17.5, 4), (17.5, -4)], 40, M["wood"], cap=False), lathe([(23, -2.6), (24.6, -2.2), (24.6, 2.2), (23, 2.6)], 40, M["iron"], cap=False),
                 lathe([(0.01, -6.5), (5.5, -6), (6.5, 0), (5.5, 6), (3, 8.5), (0.01, 9)], 20, M["iron"])]
            for k in range(8):
                a = k * math.pi / 4
                w.append(tube([(math.cos(a) * 4, math.sin(a) * 4, 0), (math.cos(a) * 19, math.sin(a) * 19, 0)], [2.3, 1.9], 8, M["wood"]))
            for q in w:
                o.append(piece(place(q, (x, s * 38, 24), (90, 0, 0)), 5 if x > 0 else 6))
        o.append(tube([(-30, 0, 24), (-30, s * 36, 24)], [3, 3], 10, M["iron"]))
        o.append(tube([(30, 0, 24), (30, s * 36, 24)], [3, 3], 10, M["iron"]))
    # Canon a gueule de dragon
    T = (12, 0, 62)
    gun = [lathe([(0.01, -40), (7, -39), (15, -33), (18, -22), (16.5, 0), (14.5, 26), (15, 34), (0.01, 34)], 44, M["dark"]), lathe([(0.01, 30), (10.5, 30), (9, 33), (0.01, 33)], 24, M["eye"]), lathe([(0.01, -50), (4.5, -48), (5, -44), (3, -40), (0.01, -40)], 18, M["gold"])]
    gun += [band(17.6, -25, 6, 1.7), band(16.2, -4, 5, 1.6), band(14.6, 17, 5, 1.6)]
    for k in range(8):
        a = k * math.pi / 4
        gun.append(horn([(math.cos(a) * 14, math.sin(a) * 14, 26), (math.cos(a) * 19, math.sin(a) * 19, 38), (math.cos(a) * 14, math.sin(a) * 14, 50)], 4, .5, "bone", 12, 8))
    for s in (-1, 1):
        gun.append(horn([(-10, s * 9, 18), (-21, s * 13, 10), (-29, s * 12, -4)], 5, .7, "bone", 16, 10))
        gun.append(blob((-13.5, s * 8, 27), (3.4, 2.6, 3.6), "eye", sub=2))
    for q in gun:
        o.append(piece(place(q, T, (0, 72, 0)), 7))
    for s in (-1, 1):
        o.append(place(block(26, 6, 26, 760 + s, M["wood"], 6, .8), (8, s * 19, 36)))
    if ARTILLEUR:
        o += ARTILLEUR()
    else:
        # Artilleur
        o.append(place(robe([(20, 0), (17, 14), (12, 28)], 9, .07, "cloth", seed=2), (-38, 0, 36)))
        for q in face(0, 0, .82):
            o.append(place(q, (-37, 0, 75)))
        o.append(place(lathe([(13.5, 72), (15, 80), (12.5, 89), (6, 94), (0.01, 95)], 32, M["leather"]), (-40, 0, 0)))
        o.append(place(band(14.4, 77, 4, 1.3, "iron"), (-40, 0, 0)))
        for s in (-1, 1):
            o += [place(q, (-38, 0, 0)) for q in arm((0, s * 12, 60), (8, s * 18, 52), (18, s * 11, 60), 4.6, "robe", "leather", .5, 0)]
            o.append(blob((-26.5, s * 5.6, 82), (2, 4, 4), "gold", sub=2))
    done(o, "SM_MinionSiege", 1024, 520, 50)


def colosse():
    reset()
    mats()
    o = []
    for s, g in ((-1, 0.0), (1, 1.0)):                   # jambieres
        p = [limb([(0, s * 17, 44), (3, s * 19, 26), (0, s * 19, 10)], [12, 11, 12], "dark", 18, 14), displace(blob((6, s * 19, 6), (18, 12, 9), "iron"), lambda P: .7 * np.cos(P[:, 0] * .9)), blob((9, s * 19, 29), (7, 9, 9), "iron", sub=3), place(band(13, 12, 6, 1.6), (0, s * 19, 0)),
             tube([(14, s * 19, 31), (20, s * 19, 34), (24, s * 19, 41)], [3, 2, .3], 8, M["gold"])]
        o += [anim(q, g, 46) for q in p]
    o.append(robe([(27, 22), (27, 36), (24, 50)], 7, .06, "cloth", seed=1, squash=1.12, tear=3))
    o.append(sculpt([blob((0, 0, 58), (22, 27, 17)), blob((3, 0, 80), (29, 38, 20)), blob((7, -14, 82), (22, 17, 15)), blob((7, 14, 82), (22, 17, 15)), blob((-8, 0, 88), (22, 32, 15))], "tmetal", 2.0, 5, 5000))
    for i in range(3):                                   # abdominaux en lames
        o.append(place(lathe([(24 + i * 1.3, 0), (27 + i * 1.6, 2), (26 + i * 1.6, 7), (23 + i, 8)], 40, M["dark"], squash=1.18, cap=False), (0, 0, 46 + i * 7)))
    o.append(band(27, 41, 7, 2, "gold", 1.16))
    o.append(blob((31, 0, 82), (5, 8, 10), "eye", sub=2))
    o.append(place(lathe([(8, -1), (11, 0), (11.5, 2.5), (8, 4)], 6, M["gold"], smooth=False, cap=False), (30, 0, 82), (0, 86, 0)))
    o += face(12, 104, .92)
    hl = lathe([(15, 94), (16.5, 102), (15.5, 111), (11, 119), (0.01, 123)], 36, M["tmetal"])
    P = getV(hl)
    a = np.arctan2(P[:, 1], P[:, 0])
    P[:, 2] += np.where((np.abs(a) < .7) & (P[:, 2] < 106), 9, 0)
    setV(hl, P)
    o.append(place(hl, (8, 0, 0)))
    o.append(limb([(24.5, 0, 99), (25.5, 0, 108), (20, 0, 118), (4, 0, 124)], [1.5, 2.8, 2.6, 1.6], "gold", 8, 14))
    for s in (-1, 1):
        o.append(horn([(4, s * 13, 114), (2, s * 27, 121), (10, s * 38, 134), (22, s * 35, 146)], 6.5, .7))
        for k in range(3):                               # spallieres a lames
            o.append(displace(blob((0, s * (40 + k * 4.5), 98 - k * 9), (21 - k * 2, 17 - k * 1.5, 11 - k), "tmetal", (s * (-24 - k * 12), 0, 0)), lambda P: .5 * np.cos(P[:, 0] * .7)))
        for k in range(3):
            o.append(horn([(-9 + k * 9, s * 44, 105), (-9 + k * 9, s * 52, 113), (-9 + k * 9, s * 54, 124 - abs(k - 1) * 5)], 4, .5, "gold", 12, 8))
        o += arm((2, s * 45, 84), (8, s * 54, 62), (26, s * 50, 54), 10.5, "dark", "iron", .5, 0)
        o.append(tilt(place(band(12, -4, 8, 2), (20, s * 51, 56)), (20, s * 51, 56), (0, 70, 0)))
    # Marteau de guerre
    ax = [limb([(0, 0, -40), (0, 0, 0), (0, 0, 62)], [3.2, 3.2, 3.4], "wood", 12, 12)]
    ax += [place(block(27, 48, 30, 790, M["iron"], 11, 1.0), (0, 0, 52)), place(block(30, 11, 33, 791, M["gold"], 7, .6), (0, 0, 50.5)), band(4, -38, 6, 1.5), band(4, 34, 6, 1.5)]
    for s in (-1, 1):
        ax.append(place(lathe([(0.01, 0), (10, 0), (11, 2), (8, 4), (0.01, 4.5)], 24, M["eye"]), (0, s * 23.5, 67), (-90 * s, 0, 0)))
        ax.append(tube([(0, s * 10, 80), (0, s * 12, 88), (0, s * 14, 97)], [4, 2.6, .4], 8, M["gold"]))
    for q in ax:
        o.append(place(q, (30, -51, 54), (0, 12, 0)))
    done(o, "SM_MinionSuper", 2048, 560, 72)


# ------------------------------------------------------------------ Jungle
def loup():
    reset()
    mats()
    fur = dict(edge=.5, streak=(.35, 1, 1), bump=.7, bump_scale=.7, cavity=.9, ao=12)
    M["fur"] = paint("pelage", (.034, .030, .058), (.090, .080, .135), (.215, .200, .290), .09, .9, **fur)
    M["mane"] = paint("criniere", (.105, .070, .120), (.230, .160, .250), (.480, .390, .500), .09, .9, **fur)
    b = [blob((14, 0, 52), (25, 17, 21)), blob((-8, 0, 50), (26, 14.5, 16)), blob((-32, 0, 51), (18, 15, 17)), blob((32, 0, 64), (17, 12, 15), rt=(0, -40, 0)), blob((46, 0, 73), (14.5, 12, 11.5)), blob((62, 0, 68), (13, 6.6, 6)), blob((60, 0, 62.5), (11, 5.4, 3.8), rt=(0, 6, 0)), blob((50, 0, 80), (8, 9, 4))]
    b.append(limb([(-46, 0, 56), (-66, 0, 58), (-86, 0, 48), (-101, 0, 42)], [5, 9.5, 8.5, 1.5]))
    body = sculpt(b, "fur", 1.6, 5, 5200)
    o = [body]
    for s in (-1, 1):
        for x, g, back in ((24, 0.0 if s > 0 else 1.0, 0), (-34, 1.0 if s > 0 else 0.0, 1)):
            if back:
                p = [blob((x, s * 11, 44), (13, 8, 16), rt=(0, 18, 0)), limb([(x - 2, s * 12, 40), (x + 5, s * 12.5, 26), (x - 8, s * 12.5, 15), (x - 5, s * 12.5, 5)], [8, 6.5, 4, 4.2])]
            else:
                p = [blob((x, s * 12, 44), (9.5, 7.5, 14)), limb([(x, s * 13, 40), (x - 4, s * 13, 24), (x + 2, s * 13, 12), (x + 1, s * 13, 5)], [7.5, 5.6, 4.2, 4.3])]
            p.append(blob((x + (0 if back else 5), s * 12.8, 3.6), (8.5, 5.4, 4)))
            leg = anim(sculpt(p, "fur", 1.3, 4, 1100), g, 46)
            o.append(leg)
            o.append(anim(hairs(leg, 50, 8, 1.9, "fur", 60 + x + s, (-.6, 0, -.9), .3, lambda P: P[:, 2] - 14), g, 46))
            for k in (-1, 0, 1):
                fx = x + (7.5 if back else 12.5)
                o.append(anim(tube([(fx - 1, s * 12.8 + k * 3, 4), (fx + 3, s * 12.8 + k * 3.2, 3), (fx + 5.5, s * 12.8 + k * 3.3, .4)], [1.4, 1.1, .2], 6, M["bone"]), g, 46))
        e = blob((40, s * 9, 85), (3.4, 5.4, 11), "fur", (s * -16, -16, 0), 3)
        o += [e, blob((42.2, s * 8.8, 84.5), (2, 3.6, 8), "void", (s * -16, -16, 0), 2)]
        o.append(blob((55.5, s * 6.8, 75), (2.6, 2.0, 1.7), "amber", (s * 10, 0, s * -24), 2))
        for x, l in ((71, 7), (65, 4)):
            o.append(tube([(x, s * 3.8, 65), (x + .8, s * 4.2, 65 - l * .5), (x - .4, s * 4.1, 65 - l)], [1.5, 1.1, .2], 6, M["bone"]))
    o.append(blob((74, 0, 70.5), (3, 3.4, 2.6), "void", sub=2))
    o.append(hairs(body, 700, 14, 2.6, "fur", 1, (-1, 0, -.25), .38, lambda P: (P[:, 0] < 40) * 1.0))
    o.append(hairs(body, 420, 21, 3.4, "mane", 2, (-1, 0, .25), .75, lambda P: ((P[:, 0] > 6) & (P[:, 0] < 41) & (P[:, 2] > 52)) * 1.0 + ((P[:, 2] > 62) & (P[:, 0] < 6)) * .8))
    o.append(hairs(body, 130, 17, 3.0, "fur", 3, (-1, 0, -.1), .3, lambda P: (P[:, 0] < -52) * 1.0))
    import vecu
    vecu.M.update(M)                                         # lance en direct, ce script a son propre dictionnaire
    vecu.monstres()
    vecu.loup(o)
    done(o, "SM_Wolf", 1024, 430, 50, az=-40, el=25)


def golem():
    reset()
    mats()
    o = []

    def st(c, s, seed, g=.5, hip=None, sub=4, cuts=22):
        q = rock(seed, s, cuts, sub, .52, .93, .03, .04, M["stone"])
        set_col(q, "tint", np.full(len(q.data.vertices), .5 + .4 * math.sin(seed * 2.3), np.float32))
        r = np.random.default_rng(seed)
        place(q, c, tuple(r.uniform(-14, 14, 3)))
        o.append(anim(q, g, hip))
        return q
    st((-2, 0, 96), (84, 104, 74), 1, sub=5)
    st((0, 0, 60), (58, 66, 48), 2)
    st((-20, 0, 124), (58, 78, 40), 3)
    st((30, 0, 122), (42, 44, 38), 4)                    # tete
    st((36, 0, 107), (30, 34, 15), 5)                    # machoire
    st((38, 0, 136), (30, 46, 12), 6)                    # arcade
    for s, g in ((-1, 0.0), (1, 1.0)):
        o.append(blob((50, s * 9.5, 125), (4, 5, 3.4), "rune", (s * 12, 0, 0), 2))
        st((0, s * 58, 118), (52, 46, 46), 10 + s)
        for c, z, sd in (((6, s * 66, 84), (32, 32, 38), 20), ((20, s * 66, 52), (46, 42, 46), 24), ((30, s * 64, 24), (42, 40, 30), 28)):
            st(c, z, sd + s, 1 - g, 100)
        for k in (-1, 0, 1):
            st((47, s * 64 + k * 12, 18), (18, 11, 17), 40 + k + s * 4, 1 - g, 100, 3, 14)
        st((0, s * 24, 36), (36, 34, 36), 50 + s, g, 60)
        st((8, s * 25, 11), (52, 38, 24), 54 + s, g, 60)
    # Coeur de lumiere entre les pierres, spirale runique sur le torse
    o += [blob((-4, 0, 74), (27, 31, 27), "rune", sub=4), blob((4, 0, 114), (20, 48, 7), "rune", sub=3)]
    for s, g in ((-1, 0.0), (1, 1.0)):
        o += [anim(blob((10, s * 66, 69), (9, 9, 11), "rune", sub=3), 1 - g, 100), anim(blob((26, s * 65, 38), (10, 10, 7), "rune", sub=3), 1 - g, 100), blob((2, s * 60, 101), (11, 11, 9), "rune", sub=3), anim(blob((2, s * 24, 24), (10, 9, 9), "rune", sub=3), g, 60)]
    o.append(tube([(44.5 - .010 * q * q * .9, math.cos(a) * q, 90 + math.sin(a) * q) for a, q in zip(np.linspace(0, 13.5, 60), np.linspace(1.5, 17, 60))], [1.9] * 60, 7, M["rune"]))
    r = np.random.default_rng(3)
    for i, (x, y, h, w) in enumerate(((-26, 16, 58, 11), (-34, -10, 74, 13), (-14, -28, 44, 9), (-46, 10, 40, 9), (-10, 32, 32, 7))):   # cristaux du dos
        c = lathe([(0.01, -8), (w, 0), (w * .92, h * .62), (0.01, h)], 6, M["rune"], smooth=False)
        o.append(place(c, (x, y, 128), (r.uniform(-22, 22) - y * .6, -26, r.uniform(0, 60))))
    vine = [limb([(20, -50, 128), (44, -20, 100), (38, 20, 84), (8, 52, 92)], [3, 2.6, 2.6, 2], "leather", 8, 30, .6)]
    o += vine
    import vecu
    vecu.M.update(M)                                         # lance en direct, ce script a son propre dictionnaire
    vecu.monstres()
    vecu.golem(o)
    done(o, "SM_Golem", 2048, 620, 78, az=-30)


def follet():
    reset()
    mats()
    r = np.random.default_rng(7)
    o = [displace(blob((0, 0, 52), (21, 20, 25), "ghost", sub=4), lambda P: 3 * fbm(P / 16, 3, 2))]
    for i in range(13):                                  # langues de flamme
        a = i * 6.283 / 13 + r.normal() * .15
        c, s, h = math.cos(a), math.sin(a), r.uniform(82, 124)
        o.append(tube(spline([(c * 15, s * 14, 44), (c * 24, s * 22, 62), (c * 15 - 8, s * 14, 82), (c * 7 - 20, s * 7, h)], 22), np.linspace(1, 0, 22) ** .8 * r.uniform(8, 11) + .3, 9, M["ghost"]))
    for i in range(6):                                   # traine
        a = i * 1.05
        o.append(tube(spline([(math.cos(a) * 10, math.sin(a) * 10, 34), (math.cos(a) * 9 - 6, math.sin(a) * 9, 16), (-16, math.sin(a) * 4, 2)], 14), np.linspace(8, .4, 14), 8, M["ghost"]))
    for s in (-1, 1):
        o.append(blob((17, s * 8, 56), (4, 4.2, 6.4), "void", (0, 0, s * 20), 3))
    o.append(blob((19, 0, 43), (3, 5.5, 2.6), "void", sub=3))
    for i in range(5):                                   # pierres runiques en orbite
        a = i * 1.2566 + .4
        c, s, z = math.cos(a) * 43, math.sin(a) * 43, 46 + 16 * math.sin(i * 2.1)
        k = rock(80 + i, (13, 20, 26), 16, 3, .55, .9, .04, .04, M["stone"])
        o.append(place(k, (c, s, z), (0, 0, math.degrees(a))))
        o.append(tube([(c * 1.16, s * 1.16, z - 6), (c * 1.19, s * 1.19, z), (c * 1.16, s * 1.16, z + 6)], [1.7] * 3, 6, M["ghost"]))
    done(o, "SM_Wisp", 1024, 420, 60)


# ------------------------------------------------------------------ Filandre
def chitin():
    c = dict(ao=22, cavity=.9)
    M["shell"] = paint("carapace", (.012, .015, .034), (.034, .046, .098), (.105, .145, .260), .025, .34, edge=1.7, bump=.45, bump_scale=.22, edge_col=(.30, .40, .62), **c)
    M["flesh"] = paint("chair", (.026, .024, .044), (.070, .062, .100), (.165, .140, .190), .03, .7, edge=.6, bump=.6, bump_scale=.3, **c)
    M["seta"] = paint("soies", (.018, .020, .038), (.050, .056, .100), (.140, .155, .240), .05, .8, edge=.4, bump=.2, ao=6, cavity=.6)


def boss():
    reset()
    mats()
    chitin()
    o = []
    ab = displace(sculpt([blob((-88, 0, 134), (96, 76, 70), rt=(0, 14, 0)), blob((-128, 0, 128), (58, 60, 54)), blob((-168, 0, 108), (22, 24, 20))], "flesh", 4, 6, 9000), lambda P: 4.5 * fbm(P / 38, 4, 3) - 3.4 * np.clip(fbm(P / (70, 26, 26), 3, 9, ridged=True) - .5, 0, 1) * 4)
    th = displace(sculpt([blob((22, 0, 98), (52, 45, 30)), blob((-10, 0, 104), (28, 30, 24)), blob((58, 0, 96), (26, 32, 24))], "shell", 3, 5, 6000), lambda P: 2.2 * fbm(P / 22, 4, 5) - 5 * np.clip(fbm(P / (40, 14, 30), 3, 11, ridged=True) - .55, 0, 1))
    hd = displace(sculpt([blob((82, 0, 96), (28, 31, 23)), blob((98, 0, 88), (17, 22, 17)), blob((76, 0, 110), (22, 24, 10))], "shell", 2.4, 4, 4000), lambda P: 1.6 * fbm(P / 13, 4, 6))
    o += [ab, th, hd]
    # Plaques dorsales qui se chevauchent
    for i in range(7):
        x = -24 - i * 22.5
        w = 62 * math.sin((i + 1.4) / 9 * math.pi) + 12
        z = 134 + math.sin(math.pi * min(1, (i + 1.6) / 8.6)) * 74 - i * 3.0
        p = blob((0, 0, 0), (21, w, 11), "shell", sub=4)
        P = getV(p)
        P[:, 2] -= (P[:, 1] / w) ** 2 * w * .62                       # bombee en travers
        P[:, 0] -= (1 - (P[:, 1] / w) ** 2) * 7
        P = P + getN(p) * (1.6 * fbm(P / 13 + i, 4, 20 + i))[:, None]
        setV(p, P)
        o.append(place(p, (x, 0, z), (0, 14 - i * 8.5, 0)))
        for y, h in ((0, 44 - i * 3.6), (-.42, 25 - i * 2), (.42, 25 - i * 2)):   # epines
            yy = y * w * 1.5
            zz = z + 6 - (yy / w) ** 2 * w * .62
            o.append(horn([(x - 2, yy, zz), (x - 11, yy * 1.12, zz + h * .55), (x - 26, yy * 1.2, zz + h)], 7.5 if y == 0 else 4.8, .5, "bone", 18, 10))
    # Poches d'ambre luisantes entre les plaques
    r = np.random.default_rng(2)
    for s in (-1, 1):
        for i in range(6):
            x, q = -42 - i * 19, 9 + 5 * math.sin(i * 1.6)
            y = s * 74 * math.sin((i + 2.6) / 9.4 * math.pi)
            o.append(blob((x, y, 138 - 4 * i + 7 * math.sin(i * 2.2)), (q * 1.1, q * .62, q), "amber", (0, 0, 0), 3, .15, i))
            o.append(place(lathe([(q * .95, -2), (q * 1.35, 0), (q * 1.25, 3), (q * .95, 3.5)], 18, M["shell"], cap=False), (x, y * .97, 138 - 4 * i + 7 * math.sin(i * 2.2)), (90, 0, 0)))
        # Yeux
        for x, y, z, q in ((107, 9, 103, 7.4), (99, 21, 103, 5.4), (111, 17, 92, 4.4), (90, 28, 107, 3.8)):
            o.append(blob((x, s * y, z), q, "amber" if (s, z) != (-1, 103) else "flesh", sub=3))
            o.append(blob((x - 1.5, s * y * 1.01, z), (q * 1.02, q * 1.28, q * 1.28), "shell", sub=2))
        # Cheliceres et crochets
        o.append(displace(limb([(96, s * 11, 86), (115, s * 15, 80), (124, s * 15, 66)], [11, 11.5, 9], "shell", 18, 14), lambda P: .9 * fbm(P / 7, 3, 2)))
        o.append(horn([(122, s * 15, 68), (133, s * 15, 52), (130, s * 10, 34), (120, s * 5, 22)], 8, .5, "bone", 30, 14))
        o.append(limb([(92, s * 27, 88), (116, s * 44, 98), (142, s * 42, 76), (150, s * 36, 52)], [6.5, 6, 5, 2.4], "shell", 12, 26, .7))
        for k in range(4):
            o.append(horn([(100 + k * 12, s * (34 + k * 2.6), 98 - abs(k - 1) * 3), (103 + k * 12, s * (41 + k * 2.6), 104), (108 + k * 12, s * (46 + k * 2), 106)], 2.2, .3, "bone", 8, 6))
        o.append(horn([(70, s * 20, 116), (58, s * 34, 130), (36, s * 40, 140)], 6.5, .6, "bone", 22, 12))   # cornes
        for q in range(3):                               # hanches ou s'accrochent les pattes
            pass
        for q in range(4):
            o.append(blob((48 - q * 21, s * 29, 92), (13, 14, 12), "shell", sub=3))
    o.append(horn([(66, 0, 118), (50, 0, 136), (28, 0, 146)], 8, .6, "bone", 22, 12))
    for a in (-.5, 0, .5):
        o.append(horn([(-182, a * 18, 104), (-198, a * 26, 96), (-206, a * 28, 82)], 6, .8, "flesh", 14, 10))
    o.append(hairs(ab, 1300, 17, 1.6, "seta", 1, (-1, 0, -.35), .55, lambda P: (P[:, 2] < 176) * 1.0))
    o.append(hairs(th, 500, 13, 1.3, "seta", 2, (-1, 0, .1), .7))
    o.append(hairs(hd, 320, 9, 1.1, "seta", 3, (-.3, 0, .6), .8, lambda P: (P[:, 0] < 104) * 1.0))
    import vecu
    vecu.M.update(M)                                         # lance en direct, ce script a son propre dictionnaire
    vecu.monstres()
    vecu.araignee(o)
    done(o, "SM_Boss", 2048, 900, 110, az=-32, el=28)


def patte():
    """Patte : hanche a l'origine, vers +X, pied 94 plus bas."""
    reset()
    mats()
    chitin()

    def seg_(pts, rad, wob, n=26):
        return displace(limb(pts, rad, "shell", 18, n), lambda P: wob * fbm(P / 8, 4, 3) - wob * 1.6 * np.clip(fbm(P / (22, 6, 6), 3, 5, ridged=True) - .5, 0, 1))
    a = seg_([(-6, 0, -2), (30, 0, 16), (58, 0, 44), (79, 0, 68)], [13, 13.5, 11, 9], 1.6)
    b = seg_([(78, 0, 69), (102, 0, 57), (128, 0, 22), (150, 0, -30)], [9, 11, 9, 6], 1.3)
    c = horn([(149, 0, -28), (160, 0, -54), (168, 0, -78), (171, 0, -96)], 6.4, .5, "bone", 30, 14)
    o = [a, b, c, blob((79, 0, 68), (12, 11, 12), "flesh", sub=3, rough=.1), blob((150, 0, -29), (8.4, 8, 8.4), "flesh", sub=3, rough=.1)]
    for x, z, q in ((26, 22, 15), (44, 36, 19), (62, 56, 22), (88, 78, 26), (106, 66, 20), (122, 45, 16), (138, 14, 12)):
        o.append(horn([(x, 0, z), (x + 1, 0, z + q * .55), (x - 6, 0, z + q)], q * .19, .4, "bone", 14, 9))
    for x, z in ((36, 24), (54, 41), (100, 52), (118, 33)):
        for s in (-1, 1):
            o.append(blob((x, s * 9.6, z), (6, 2.6, 3.4), "amber", (0, -42 if x < 80 else 50, 0), 2))
    o.append(hairs(a, 260, 12, 1.2, "seta", 1, (1, 0, -.2), .8))
    o.append(hairs(b, 320, 14, 1.2, "seta", 2, (.4, 0, -1), .7))
    done(o, "SM_BossLeg", 1024, 480, 0, az=-70, el=15)


def oeufs():
    reset()
    mats()
    chitin()
    M["egg"] = paint("oeuf", (.050, .036, .046), (.185, .140, .130), (.430, .360, .290), .07, .5, edge=1.2, bump=.6, bump_scale=.4, ao=14, cavity=1.0)
    M["silk"] = paint("soie", (.20, .20, .21), (.42, .41, .42), (.70, .69, .70), .09, .8, edge=.6, bump=.3, ao=8, cavity=.7)
    r = np.random.default_rng(4)
    o = []
    for i, (x, y, q) in enumerate(((0, 0, 25), (34, 15, 18), (-27, 27, 17), (11, -33, 16), (-31, -17, 13), (40, -19, 11), (13, 37, 11))):
        n, h = 5 + i % 3, q * (2.7 + .25 * (i % 3))
        nz, na = 90, 120
        t, a = np.meshgrid(np.linspace(0, 1, nz), np.arange(na) / na * 2 * math.pi, indexing="ij")
        cote = np.abs(np.sin(a * n / 2 + .5 * np.sin(t * 3 + i)))                       # quartiers separes par des sillons
        R = q * np.interp(t, [0, .10, .32, .60, .82, .94, 1], [.62, .92, 1.0, .82, .50, .36, .44])
        R = R * (.86 + .16 * cote ** .45) + q * .10 * sstep(.86, 1, t) * cote
        P = np.stack([R * np.cos(a), R * np.sin(a), t * h * (1 + .10 * sstep(.85, 1, t) * cote)], -1).reshape(-1, 3)
        P += (P * (1, 1, .2)) / (np.linalg.norm(P * (1, 1, .2), axis=1) + 1e-6)[:, None] * (1.5 * np.clip(fbm(P / 9 + i, 4, i, ridged=True) - .45, 0, 1) * 2.2 + .7 * fbm(P / 5 + 7, 3, i))[:, None]
        F = [(k * na + l, k * na + (l + 1) % na, (k + 1) * na + (l + 1) % na, (k + 1) * na + l) for k in range(nz - 1) for l in range(na)]
        e = mesh("oeuf", P, F, M["egg"])
        lean = tuple(r.uniform(-9, 9, 2) + np.array((y, -x)) * -.22) + (r.uniform(0, 360),)
        o += [place(e, (x, y, -3), lean), place(blob((0, 0, h * .88), (q * .37, q * .37, q * .30), "amber", sub=3), (x, y, -3), lean)]
        for k in range(n):                                                             # sillons qui laissent passer la lueur
            b = (k * 2 * math.pi) / n
            zz = np.linspace(.60, .93, 12)
            rr = q * np.interp(zz, [.60, .82, .94], [.82, .50, .36]) * .90
            o.append(place(tube([(rr_ * math.cos(b - .5 * math.sin(z_ * 3 + i) * 2 / n), rr_ * math.sin(b - .5 * math.sin(z_ * 3 + i) * 2 / n), z_ * h) for rr_, z_ in zip(rr, zz)], np.linspace(.25, 1.0, 12), 6, M["amber"]), (x, y, -3), lean))
        for k in range(9):                                                             # filets de soie colles a la coque
            b, b2 = r.uniform(0, 6.28), r.normal() * .9
            zz = np.linspace(.70, .02, 16)
            rr = q * np.interp(zz, [0, .10, .32, .60, .82], [.62, .92, 1.0, .82, .50]) * 1.03
            pt = [(math.cos(b + b2 * (1 - z_)) * rr_, math.sin(b + b2 * (1 - z_)) * rr_, z_ * h) for rr_, z_ in zip(rr, zz)]
            pt.append((math.cos(b + b2) * q * r.uniform(1.5, 2.3), math.sin(b + b2) * q * r.uniform(1.5, 2.3), 1))
            o.append(place(tube(pt, np.linspace(.35, .9, 17), 5, M["silk"]), (x, y, -3)))
    done(o, "SM_Eggs", 1024, 360, 25, el=40)

def toile():
    """Toile a plat, rayon 100 : fils tendus qui ploient, gouttes de rosee."""
    reset()
    r = np.random.default_rng(41)
    vm = vc_mat()
    obs, N, sp = [], 15, []

    def fil(pts, w, c=.62):
        o = tube(pts, [w] * len(pts), 5, vm)
        vcol(o, np.full((len(o.data.vertices), 3), c) * (1, 1, 1.03), 0)
        obs.append(o)
    for i in range(N):
        q = 2 * math.pi * (i + r.uniform(-.2, .2)) / N
        R = r.uniform(84, 118)
        sp.append((math.cos(q), math.sin(q), R))
        fil([(sp[-1][0] * R * t, sp[-1][1] * R * t, 1.2) for t in np.linspace(0, 1, 6)], .30, .50)
    for k in range(1, 12):
        for i in range(N):
            if r.random() < .06:
                continue
            (c0, s0, r0), (c1, s1, r1) = sp[i], sp[(i + 1) % N]
            t = (k + r.uniform(-.14, .14)) / 12.4
            a, b = np.array([c0 * r0 * t, s0 * r0 * t, 1.2]), np.array([c1 * r1 * t, s1 * r1 * t, 1.2])
            m = (a + b) / 2 * (.90 - .02 * r.random())
            fil(spline([a, m, b], 7), .17, .40)
    o = join(obs, "SM_Web")
    export(o, "SM_Web", get_col(o, "col"))
    preview("SM_Web", (0, 0, 0), 420, el=70, samples=24, res=(500, 500))


def cocon():
    reset()
    mats()
    M["silk"] = paint("soie", (.30, .29, .28), (.54, .53, .51), (.80, .79, .77), .08, .8, streak=(1, 1, 3), edge=.8, bump=.5, bump_scale=.6, ao=9, cavity=.8)
    from decor import tronc
    M["bark"] = paint("ecorce_cocon", (.014, .010, .018), (.062, .046, .060), (.170, .130, .145), .05, .82, tint=.9, edge=1.5, bump=.55, bump_scale=.4, ao=12, cavity=1.0)
    o = [tronc(spline([(0, 0, -20), (8, 0, 60), (-4, 4, 130), (18, 0, 196), (62, 0, 228), (92, 0, 214)], 60), np.interp(np.linspace(0, 5, 60), range(6), [19, 14.5, 12, 9, 5.5, 1.5]), 0, 4, M["bark"])]
    for i in range(4):
        a = i * 1.6 + .4
        o.append(tronc(spline([(0, 0, 34), (math.cos(a) * 24, math.sin(a) * 24, 10), (math.cos(a) * 54, math.sin(a) * 54, -12)], 20), np.linspace(10, 3, 20), 0, i, M["bark"]))
    body = displace(blob((64, 0, 122), (20, 19, 46), "silk", sub=5), lambda P: 1.5 * np.sin(P[:, 2] * .55 + np.arctan2(P[:, 1], P[:, 0] - 64) * 1.0) + 2.2 * fbm(P / 15, 3, 3))
    o += [body, limb([(63, 0, 226), (64, 0, 196), (64, 0, 164)], [1.4, 1.8, 6], "silk", 10, 12)]
    for k in range(7):
        a = k * .9
        o.append(tube(spline([(64 + math.cos(a) * 19, math.sin(a) * 18, 122 + 24 * math.sin(k)), (64 + math.cos(a + .8) * 8, math.sin(a + .8) * 8, 180), (40 + k * 7, math.sin(a) * 6, 222)], 14), [.8] * 14, 5, M["silk"]))
    done(o, "SM_Cocoon", 1024, 640, 110)


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        globals()[what]()
    log("FINI")
