"""Roches, falaises, arbres tordus, plantes.

Lancer : blender -b --factory-startup -P Art/nature.py -- rochers falaise0 arbreA fougere ...
Roches et falaises : textures cuites. Arbres et plantes : vraies feuilles modelisees, peintes par sommet.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from blib import *

PIERRE = dict(dark=(.075, .072, .095), mid=(.165, .158, .178), light=(.285, .268, .262))


def mat_pierre(name="pierre", moss=.75, scale=.02, **kw):
    return paint(name, **{**PIERRE, **kw}, scale=scale, moss=moss, edge=1.1, cavity=.85, ao=28, bump=.45, tint=.5, bump_scale=.16)


def under(o, z=-25):
    """Retire ce qui est enterre."""
    me = o.data
    P = getV(o)
    import bmesh
    b = bmesh.new()
    b.from_mesh(me)
    b.verts.ensure_lookup_table()
    dead = [f for f in b.faces if all(P[v.index][2] < z for v in f.verts)]
    bmesh.ops.delete(b, geom=dead, context="FACES")
    b.to_mesh(me)
    b.free()
    return o


# ------------------------------------------------------------------ Roches
def rochers():
    reset()
    m = mat_pierre()
    for nm, parts in {
        "SM_RockA": [((150, 120, 110), (0, 0, 30), 11), ((80, 70, 60), (70, 40, 12), 12), ((60, 55, 40), (-60, 55, 8), 13)],
        "SM_RockB": [((95, 80, 62), (0, 0, 14), 21), ((48, 42, 34), (46, -26, 6), 22), ((30, 28, 20), (-42, 26, 4), 23)],
        "SM_RockC": [((130, 100, 330), (0, 0, 120), 31), ((90, 80, 170), (62, 24, 40), 32), ((100, 90, 60), (-56, -30, 8), 33)],
    }.items():
        obs = []
        for size, loc, seed in parts:
            o = rock(seed, size, 24, 5, .50, .92, .03, .035, m)
            r = np.random.default_rng(seed)
            set_col(o, "tint", np.full(len(o.data.vertices), r.uniform(.2, .8), np.float32))
            place(o, loc, (r.uniform(-8, 8), r.uniform(-8, 8), r.uniform(0, 360)))
            obs.append(o)
        o = under(join(obs, nm))
        unwrap(o)
        bake(o, nm[3:], 1024 if nm != "SM_RockC" else 2048)
        export(o, nm)
        preview(nm, (0, 0, 60 if nm != "SM_RockC" else 130), 620 if nm != "SM_RockC" else 900, samples=32, res=(500, 500))
        bpy.data.objects.remove(o)


def falaise(k):
    """Module de paroi, face vers +X, large de 420 le long de Y, haut de 230 environ."""
    reset()
    r = np.random.default_rng(100 + k)
    m = mat_pierre(moss=.95)
    obs = []

    def add(size, loc, rz=0, tilt=4, cuts=20, up=.55):
        s = int(r.integers(1e6))
        o = ico(5, m, "bloc")
        P = getV(o)
        P = P * (1 + .10 * fbm(P * 1.4 + s % 97, 2, s))[:, None]
        # Surtout des coupes verticales : la pierre se debite en colonnes
        P = chiseled(P, np.random.default_rng(s), cuts, .56, .92, .03, up)
        P = cut(P, (r.normal() * .10, r.normal() * .10, 1), .66, .03)
        P /= np.abs(P).max(0)
        n = P / (np.linalg.norm(P, axis=1)[:, None] + 1e-6)
        P = P + n * (fbm(P * 3 + s % 31, 4, s) * .035 - np.clip(fbm(P * (3.5, 3.5, 1.1) + 9, 3, s + 9, ridged=True) - .60, 0, 1) * .13)[:, None]
        setV(o, P * np.asarray(size) * .5)
        set_col(o, "tint", np.full(len(P), r.uniform(.1, .9), np.float32))
        place(o, loc, (r.normal() * tilt, r.normal() * tilt, rz + r.normal() * 14))
        obs.append(o)

    y = -215
    while y < 200:                                     # colonnes principales
        w = r.uniform(95, 165)
        h = r.uniform(230, 330)
        add((r.uniform(150, 200), w * 1.25, h), (-75 + r.uniform(-18, 22), y + w / 2, h * .5 - 80 - r.uniform(0, 25)))
        y += w * .92
    y = -200
    while y < 200:                                     # gradins au pied
        w = r.uniform(60, 120)
        h = r.uniform(80, 170)
        if r.random() < .85:
            add((r.uniform(80, 130), w * 1.2, h), (r.uniform(-6, 26), y + w / 2, h * .5 - 38), cuts=22)
        y += w * r.uniform(.95, 1.35)
    for _ in range(6):                                 # eboulis
        s = r.uniform(28, 62)
        add((s * 1.3, s, s * .8), (r.uniform(38, 82), r.uniform(-200, 200), s * .10), r.uniform(0, 360), 12, 16, .1)
    for _ in range(3):                                 # surplombs moussus au sommet
        add((r.uniform(150, 210), r.uniform(130, 190), r.uniform(50, 80)), (-110, r.uniform(-150, 150), r.uniform(150, 185)), cuts=16)
    nm = "SM_Cliff%d" % k
    o = under(join(obs, nm), -30)
    unwrap(o, 66, .002)
    bake(o, nm[3:], 2048, 16)
    export(o, nm)
    preview(nm, (0, 0, 90), 1050, az=-25, el=40, samples=32, res=(700, 600))


# ------------------------------------------------------------------ Arbres
def trunk(path, rad, seg, twist, seed, ridge=.16, bark=((.030, .022, .026), (.105, .078, .072), (.215, .165, .135)), moss=.0):
    """Tronc ou branche a cotes torsadees. Renvoie (V, F, N calculees plus tard, couleurs)."""
    P = np.asarray(path)
    R = np.asarray(rad)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    ref = np.array([1.0, 0, 0]) if abs(T[0][0]) < .9 else np.array([0, 1.0, 0])
    N = np.cross(T[0], ref)
    N /= np.linalg.norm(N)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V, C = [], []
    d, m, l = (np.array(q) for q in bark)
    for i in range(len(P)):
        N = N - T[i] * np.dot(N, T[i])
        N /= np.linalg.norm(N) + 1e-9
        B = np.cross(T[i], N)
        tw = a + twist * L[i]
        Q = np.stack([np.cos(tw) * 1.7, np.sin(tw) * 1.7, np.full(seg, L[i] * .010 + seed * 3.7)], 1)
        rg = fbm(Q, 3, seed, ridged=True) + .28 * fbm(Q * (3.2, 3.2, 5.0), 3, seed + 4, ridged=True)   # cotes puis ecorce
        lobes = .5 + .5 * np.cos(tw * 4 + 1.3 * math.sin(L[i] * .008 + seed))
        k = 1 + ridge * (rg - .35) + ridge * .75 * (lobes - .5)
        V.append(P[i] + (N * np.cos(a)[:, None] + B * np.sin(a)[:, None]) * (R[i] * k)[:, None])
        t = np.clip((rg - .05) * .9 + (lobes - .5) * .45, 0, 1)[:, None]
        c = np.where(t < .5, d + (m - d) * t * 2, m + (l - m) * (t * 2 - 1))
        C.append(c)
    V, C = np.concatenate(V), np.concatenate(C)
    F = []
    for i in range(len(P) - 1):
        for j in range(seg):
            q, w = i * seg + j, i * seg + (j + 1) % seg
            F.append((q, w, w + seg, q + seg))
    F.append(tuple(range((len(P) - 1) * seg, len(P) * seg)))
    return V, F, C


class Tree:
    def __init__(self, seed):
        self.r = np.random.default_rng(seed)
        self.V, self.F, self.C, self.n = [], [], [], 0
        self.tips = []

    def add(self, V, F, C):
        self.V.append(V)
        self.C.append(C)
        self.F += [tuple(i + self.n for i in f) for f in F]
        self.n += len(V)

    def branch(self, p, d, length, rad, depth, seed, curl=.55, up=.25, **kw):
        """Branche tortueuse, puis ses filles."""
        r = self.r
        n, pts = 6, [np.array(p, float)]
        d = np.array(d, float) / np.linalg.norm(d)
        ax = r.normal(size=3)
        ax /= np.linalg.norm(ax)
        for i in range(n):
            d = d + np.cross(ax, d) * curl * .5 + r.normal(size=3) * curl * .28 + np.array([0, 0, up * .35])
            d /= np.linalg.norm(d)
            pts.append(pts[-1] + d * length / n)
        S = spline(pts, 10 + int(length / 9))
        t = np.linspace(0, 1, len(S))
        self.add(*trunk(S, rad * (1 - t * .78), max(7, int(8 + rad * .8)), .02, seed, **kw))
        if depth > 0:
            for q in range(2 + int(r.random() < .6)):
                i = int(len(S) * r.uniform(.45, .92))
                dd = S[min(i + 2, len(S) - 1)] - S[i - 2]
                dd = dd / np.linalg.norm(dd) + r.normal(size=3) * .75 + (0, 0, .15)
                self.branch(S[i], dd, length * r.uniform(.5, .72), rad * (1 - t[i] * .78) * .75, depth - 1, seed + q * 7 + 1, curl, up, **kw)
        self.tips.append(S[-1])


def leaves(blobs, seed, size, pal, dens=1.0, hang=.25, tip=1.5):
    """Feuilles sur des volumes : (centre, rayons). Normales tirees du volume pour un ombrage doux."""
    r = np.random.default_rng(seed)
    PV, PC, PN, PF, b = [], [], [], [], 0
    zs = np.array([c[2] for c, _ in blobs])
    for k, (c, R) in enumerate(blobs):
        c, R = np.asarray(c, float), np.asarray(R, float)
        area = 4 * math.pi * ((R[0] * R[1]) ** 1.6 / 3 + (R[0] * R[2]) ** 1.6 / 3 + (R[1] * R[2]) ** 1.6 / 3) ** (1 / 1.6)
        n = int(area / (size * size * .42) * dens)
        u = r.normal(size=(n, 3))
        u /= np.linalg.norm(u, axis=1)[:, None]
        u = u[(u[:, 2] > -.55) | (r.random(n) < .35)]
        n = len(u)
        bump = 1 + .20 * fbm(u * 2.3 + k * 5.1, 3, seed + k)                 # contour irregulier
        depth = r.random(n) ** 2.2 * .34
        pos = c + u * R * (bump * (1 - depth))[:, None]
        others = np.zeros(n, bool)                                           # pas de feuilles au coeur d'un autre volume
        for j, (c2, R2) in enumerate(blobs):
            if j != k:
                others |= (((pos - c2) / (np.asarray(R2) * .72)) ** 2).sum(1) < 1
        pos, u, depth, bump = pos[~others], u[~others], depth[~others], bump[~others]
        n = len(pos)
        t = np.cross(u, r.normal(size=(n, 3)))
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
        d = t * .9 + u * r.uniform(.05, .75, (n, 1)) + np.array([0, 0, -hang])  # direction de la feuille
        d /= np.linalg.norm(d, axis=1)[:, None]
        w = np.cross(d, u)
        w /= np.linalg.norm(w, axis=1)[:, None] + 1e-9
        nn = np.cross(w, d)
        L = size * r.uniform(.70, 1.25, (n, 1))
        W = L * .30
        q = [pos, pos + d * L * .45 + w * W + nn * L * .10, pos + d * L * .45 - w * W + nn * L * .10, pos + d * L * .52, pos + d * L - nn * L * .14]
        V = np.stack(q, 1).reshape(-1, 3)
        # Couleur : fonce au coeur et dessous, clair sur le dessus et a la pointe
        up = np.clip(u[:, 2] * .5 + .5, 0, 1)
        hi = np.clip(up * .75 + (bump - 1) * 1.1 + (c[2] - zs.min()) / (np.ptp(zs) + 60) * .22 - depth * 1.7 + r.normal(size=n) * .07, 0, 1)
        p0, p1, p2 = (np.array(x) for x in pal[k % len(pal)])
        h = hi[:, None]
        base = np.where(h < .5, p0 + (p1 - p0) * h * 2, p1 + (p2 - p1) * (h * 2 - 1)) * r.uniform(.82, 1.18, (n, 1))
        C = np.stack([base * .55, base * 1.0, base * .92, base * .72, base * tip], 1).reshape(-1, 3)
        N = np.repeat(u * .80 + nn * .35 + np.array([0, 0, .12]), 5, 0)
        i = np.arange(n) * 5 + b
        PF.append(np.concatenate([np.stack([i, i + 3, i + 1], 1), np.stack([i, i + 2, i + 3], 1), np.stack([i + 1, i + 3, i + 4], 1), np.stack([i + 3, i + 2, i + 4], 1)]))
        PV.append(V), PC.append(C), PN.append(N)
        b += len(V)
    return np.concatenate(PV), np.concatenate(PF), np.concatenate(PC), np.concatenate(PN)


VERT = [((.010, .026, .020), (.042, .088, .034), (.135, .190, .052)), ((.010, .024, .024), (.034, .078, .042), (.105, .170, .062)),
        ((.012, .024, .016), (.055, .092, .028), (.165, .200, .050))]
SOMBRE = [((.010, .018, .024), (.026, .056, .050), (.070, .125, .085)), ((.012, .016, .028), (.030, .050, .056), (.085, .120, .100))]
VIOLET = [((.022, .010, .026), (.078, .030, .068), (.205, .085, .130)), ((.020, .010, .030), (.062, .028, .078), (.165, .080, .155)),
          ((.026, .012, .020), (.100, .036, .052), (.240, .105, .095))]


def arbre(kind):
    reset()
    cfg = {
        "A": dict(seed=1, h=300, rad=36, lean=60, twist=.012, pal=VERT, leaf=21, nb=5, spread=150, blob=(92, 125)),
        "B": dict(seed=2, h=390, rad=30, lean=95, twist=.018, pal=SOMBRE, leaf=20, nb=5, spread=135, blob=(80, 112)),
        "C": dict(seed=5, h=280, rad=33, lean=80, twist=.015, pal=VIOLET, leaf=19, nb=5, spread=145, blob=(82, 112)),
        "D": dict(seed=8, h=330, rad=42, lean=120, twist=.020, pal=None, leaf=0, nb=6, spread=190, blob=(0, 0)),
        "G": dict(seed=11, h=520, rad=78, lean=170, twist=.010, pal=SOMBRE, leaf=26, nb=7, spread=260, blob=(135, 180)),
    }[kind]
    r = np.random.default_rng(cfg["seed"])
    t = Tree(cfg["seed"])
    h, R = cfg["h"], cfg["rad"]
    q0 = r.uniform(0, 6.28)
    pts = []
    for i in range(6):                                  # tronc en tire-bouchon
        u = i / 5
        a = q0 + u * 4.2
        s = math.sin(u * math.pi * .9) * cfg["lean"] * .55
        pts.append((math.cos(a) * s, math.sin(a) * s, -20 + (h + 20) * u))
    S = spline(pts, 170)
    u = np.linspace(0, 1, 170)
    rad = R * (1.0 - .50 * u) * (1 + .42 * np.exp(-u * 9)) * (1 + .10 * np.sin(u * 17 + q0))
    t.add(*trunk(S, rad, 120, cfg["twist"], cfg["seed"], .30))
    for i in range(7):                                  # racines qui s'etalent
        a = q0 + i * 6.283 / 7 + r.normal() * .25
        L = R * r.uniform(2.6, 4.6)
        c, s = math.cos(a), math.sin(a)
        b = r.normal() * .5
        P = [(c * R * .50, s * R * .50, R * 2.3), (c * R * 1.02, s * R * 1.02, R * 1.05), (c * R * 1.75 - s * b * 12, s * R * 1.75 + c * b * 12, R * .42), (c * L * .68 - s * b * 36, s * L * .68 + c * b * 36, R * .16), (c * L - s * b * 80, s * L + c * b * 80, -R * .45)]
        t.add(*trunk(spline(P, 70), R * (.50 - .38 * np.linspace(0, 1, 70) ** .8), 30, .02, cfg["seed"] + 30 + i, .30))
    tips = []
    for i in range(cfg["nb"]):
        a = q0 + i * 6.283 / cfg["nb"] + r.normal() * .3
        k = int(170 * r.uniform(.60, .97))
        t.tips = []
        t.branch(S[k - 1], (math.cos(a), math.sin(a), r.uniform(.25, .8)), cfg["spread"] * r.uniform(.85, 1.2), rad[k - 1] * .62, 2 if kind == "D" else 1, cfg["seed"] * 10 + i, .75 if kind == "D" else .5, .30)
        tips.append(t.tips[-1])
    t.branch(S[-1], (r.normal() * .4, r.normal() * .4, 1), cfg["spread"] * .8, rad[-1] * .95, 1, cfg["seed"] * 10 + 9, .5, .4)
    tips.append(t.tips[-1])
    V, C = np.concatenate(t.V), np.concatenate(t.C)
    vm = vc_mat()
    wood = mesh("bois", V, t.F, vm)
    # Mousse au pied et sur le dessus, base assombrie
    N = getN(wood)
    ms = sstep(.15, .75, N[:, 2] + fbm(V / 34, 3, 3) * .7) * sstep(h * .9, 30, V[:, 2]) * .85
    C = C + (np.array([.060, .100, .024]) * (1 + .6 * fbm(V / 9, 2, 5))[:, None] - C) * ms[:, None]
    C = C * (.42 + .58 * sstep(-15, 60, V[:, 2]))[:, None]
    C = peins_sommets(V, N, C, 12, cfg["seed"])
    if cfg["pal"]:
        blobs, B = [], np.mean(cfg["blob"])
        top = np.mean(tips, 0)
        for p in list(tips) + [top + (0, 0, B * .35)]:
            p = top + (p - top) * (1.0, 1.0, .55)       # couronne etalee
            blobs.append((p + (0, 0, 12), np.array([1, 1, .70]) * B * r.uniform(.72, .92)))
            for i in range(3):
                a, d = r.uniform(0, 6.28), B * r.uniform(.62, .92)
                blobs.append((p + (math.cos(a) * d, math.sin(a) * d, r.uniform(-.30, .42) * B), np.array([1, 1, r.uniform(.66, .84)]) * B * r.uniform(.42, .66)))
        C = C * (1 - .55 * sstep(h * .55, h * 1.05, V[:, 2]))[:, None]      # ombre de la ramure
        LV, LF, LC, LN = leaves(blobs, cfg["seed"], cfg["leaf"], cfg["pal"], 2.5)
        cv, cf, cc, cn, nb0 = [LV], [LF], [LC], [LN], len(LV)          # coeurs sombres : on ne voit plus au travers
        ball = ico(3)
        BV = getV(ball).copy()
        BF = np.array([tuple(p.vertices) for p in ball.data.polygons])
        bpy.data.objects.remove(ball)
        for k, (c, R_) in enumerate(blobs):
            q = 1 + .20 * fbm(BV * 2.3 + k * 5.1, 3, cfg["seed"] + k)
            cv.append(c + BV * R_ * (q * .80)[:, None])
            cf.append(BF + nb0)
            nb0 += len(BV)
            p0, p1, _ = (np.array(x) for x in cfg["pal"][k % len(cfg["pal"])])
            cc.append(p0 * .7 + (p1 * .55 - p0 * .7) * np.clip(BV[:, 2:3] * .6 + .35, 0, 1))
            cn.append(BV)
        LV, LF, LC, LN = np.concatenate(cv), np.concatenate(cf), np.concatenate(cc), np.concatenate(cn)
        vcol(wood, C, 0.0)
        fo = mesh("feuilles", LV, LF, vm, False)
        vcol(fo, LC, 1.0)
        nv = len(V)
        o = join([wood, fo], "SM_Tree" + kind)
        NN = np.concatenate([N, LN])
        NN /= np.linalg.norm(NN, axis=1)[:, None]
        assert len(o.data.vertices) == len(NN), "ordre des sommets"
        assert np.allclose(getV(o)[nv:nv + 9], LV[:9], atol=.01)
    else:
        vcol(wood, C, 0.0)
        o = join([wood], "SM_TreeDead")
        NN = None
    export(o, o.name, get_col(o, "col"), NN)
    preview(o.name, (0, 0, h * .62), 1500 if kind != "G" else 2500, az=-90, el=48, samples=32, res=(640, 640))


# ------------------------------------------------------------------ Plantes
def strips(seed, n, h, w, spread, pal, arch=1.0, seg=6, tip=1.5, lean0=.25, flat=0.0):
    """Feuilles longues arquees. Renvoie V, F, C, vent."""
    r = np.random.default_rng(seed)
    V, F, C, A = [], [], [], []
    for _ in range(n):
        a = r.uniform(0, 6.283)
        d = r.random() ** .7 * spread
        x, y, q = math.cos(a) * d, math.sin(a) * d, a + r.normal() * .5
        L, lean = h * r.uniform(.65, 1.15), lean0 + arch * r.uniform(.45, 1.2) * (.4 + .6 * d / max(spread, 1))
        dx, dy = math.cos(q), math.sin(q)
        c = np.array(pal[r.integers(len(pal))]) * r.uniform(.78, 1.2)
        b, px, pz = len(V), 0.0, 0.0
        for i in range(seg + 1):
            t = i / seg
            if i:
                g = lean * t + flat
                px += L / seg * math.sin(g)
                pz += L / seg * math.cos(g)
            ww = w * (math.sin(math.pi * min(1, t * .85 + .18)) ** .8) * (1 - t ** 5)
            for s in (-1, 0, 1):
                V.append((x + dx * px - dy * ww * s, y + dy * px + dx * ww * s, pz + (abs(s) - .5) * ww * .35))
                C.append(c * (.22 + 1.0 * t ** .8) * (.80 if s == 0 else 1.05) * (1 + (tip - 1) * t ** 4))
                A.append(t * t)
            if i:
                for s in (0, 1):
                    k = b + (i - 1) * 3 + s
                    F.append((k, k + 1, k + 4, k + 3))
    return np.array(V), F, np.array(C), np.array(A)


def save_plant(nm, parts, tgt=40, dist=420, normal_up=.6):
    vm = vc_mat()
    obs = []
    for V, F, C, A in parts:
        o = mesh("p", V, F, vm)
        vcol(o, C, A)
        obs.append(o)
    o = join(obs, nm)
    N = getN(o) * (1 - normal_up) + np.array([0, 0, 1]) * normal_up
    N /= np.linalg.norm(N, axis=1)[:, None]
    export(o, nm, get_col(o, "col"), N)
    preview(nm, (0, 0, tgt), dist, el=45, samples=24, res=(420, 420))
    bpy.data.objects.remove(o)


def frond(seed, n, L, pal):
    """Fougere : frondes a folioles."""
    r = np.random.default_rng(seed)
    V, F, C, A = [], [], [], []
    for k in range(n):
        q = k * 6.283 / n + r.normal() * .25
        c = np.array(pal[r.integers(len(pal))]) * r.uniform(.85, 1.15)
        l = L * r.uniform(.8, 1.15)
        pts, px, pz = [], 3.0, 2.0
        for i in range(17):
            t = i / 16
            g = .45 + 1.55 * t
            px += l / 16 * math.sin(g)
            pz += l / 16 * math.cos(g)
            pts.append((px, pz))
        dx, dy = math.cos(q), math.sin(q)
        for i in range(1, 17):
            t = i / 16
            w = l * .34 * math.sin(math.pi * min(1, t * .92 + .10)) ** .9
            for s in (-1, 1):
                b = len(V)
                x, z = pts[i - 1]
                x2 = x + l * .035
                for ax, ay, az, m in ((x, 0, z, .4), (x2 + w * .30, s * w * .55, z + w * .06, .95), (x2 + l * .05, 0, pts[i][1], .45), (x + w * .55, s * w, z - w * .22, 1.35)):
                    V.append((dx * ax - dy * ay, dy * ax + dx * ay, az))
                    C.append(c * m * (.35 + .8 * t))
                    A.append(t)
                F += [(b, b + 2, b + 1), (b + 1, b + 2, b + 3)] if s > 0 else [(b, b + 1, b + 2), (b + 1, b + 3, b + 2)]
    return np.array(V), F, np.array(C), np.array(A)


def plantes():
    reset()
    H = [(.080, .135, .034), (.100, .160, .036), (.062, .118, .040), (.130, .170, .044)]
    # Hautes herbes des buissons : grandes et denses, plus claires que le sol
    for i in range(3):
        save_plant("SM_Grass%d" % i, [strips(200 + i, 46, 118, 3.4, 34, [(.092, .168, .040), (.120, .195, .044), (.072, .145, .050), (.150, .200, .050)], .75, 7, 1.7, .10),
                                      strips(210 + i, 16, 80, 5.0, 38, [(.050, .110, .045), (.070, .130, .040)], 1.1, 6, 1.2, .3)], 50, 420)
    for i in range(3):                                   # touffes basses semees partout
        save_plant("SM_Tuft%d" % i, [strips(220 + i, 26, 26 + 5 * i, 1.5, 13, H, 1.0, 4, 1.6, .15)], 10, 170)
    save_plant("SM_Fern", [frond(230, 9, 74, [(.040, .098, .040), (.052, .115, .034), (.036, .085, .048)])], 25, 330)
    save_plant("SM_Broad", [strips(240, 13, 62, 11, 7, [(.030, .085, .050), (.044, .105, .046), (.026, .070, .056)], 1.25, 7, 1.3, .35)], 20, 300)

    def flowers(nm, seed, head, core):
        r = np.random.default_rng(seed)
        V, F, C, A = strips(seed, 20, 24, 1.5, 15, H, 1.0, 4, 1.4, .15)
        V, C, A = list(map(tuple, V)), list(C), list(A)
        for _ in range(9):
            a, d = r.uniform(0, 6.283), r.random() ** .6 * 17
            x, y, z = math.cos(a) * d, math.sin(a) * d, r.uniform(20, 34)
            for p in range(5):
                q = p * 1.2566 + r.uniform(0, .3)
                b, c, s = len(V), math.cos(q), math.sin(q)
                R = r.uniform(3.4, 4.8)
                V += [(x, y, z), (x + c * R * .6 - s * R * .42, y + s * R * .6 + c * R * .42, z + 1.6), (x + c * R * .6 + s * R * .42, y + s * R * .6 - c * R * .42, z + 1.6), (x + c * R, y + s * R, z + .8)]
                hc = np.array(head) * r.uniform(.8, 1.2)
                C += [np.array(core), hc, hc, hc * 1.25]
                A += [1.0] * 4
                F += [(b, b + 2, b + 1), (b + 1, b + 2, b + 3)]
        save_plant(nm, [(np.array(V), F, np.array(C), np.array(A))], 14, 200)
    flowers("SM_FlowerA", 250, (.32, .20, .62), (.75, .55, .12))
    flowers("SM_FlowerB", 260, (.70, .62, .52), (.70, .42, .08))


def champignons():
    reset()
    m1 = paint("pied", (.16, .13, .12), (.30, .25, .22), (.46, .40, .34), .12, .8, bump=.3, streak=(1, 1, .2), ao=10)
    m2 = paint("chapeau", (.020, .10, .13), (.035, .24, .28), (.10, .48, .50), .09, .45, emis=.40, ao=8, edge=.8)
    m3 = paint("lamelles", (.10, .32, .32), (.22, .62, .58), (.45, .95, .85), .3, .7, emis=.85, ao=3, cavity=.5)
    r = np.random.default_rng(5)
    obs = []
    for x, y, h, R in ((0, 0, 46, 25), (26, 12, 30, 16), (-20, 18, 24, 14), (10, -24, 19, 11), (-24, -14, 14, 8), (36, -10, 12, 7)):
        b = r.normal(size=2) * 4
        obs.append(tube(spline([(x, y, -6), (x + b[0], y + b[1], h * .5), (x, y, h)], 14), np.array([1.35, 1.0, .85, .75, .7, .68, .66, .65, .65, .66, .68, .72, .8, .9]) * R * .26, 16, m1, wob=1.0, seed=int(h)))
        cap = lathe([(R * math.sin(a) * (1 + .06 * math.sin(a * 9)), h - R * .10 + R * .62 * math.cos(a)) for a in np.linspace(.01, 1.72, 16)], 40, m2)
        P = getV(cap)
        setV(cap, P + getN(cap) * (fbm(P / R * 1.6, 3, int(R)) * R * .10)[:, None])
        obs += [place(cap, (x, y, 0)), place(lathe([(R * .95, h - R * .14), (R * .5, h - R * .02), (R * .2, h - R * .18)], 40, m3), (x, y, 0))]
    o = join(obs, "SM_Mushroom")
    unwrap(o)
    bake(o, "Mushroom", 1024, 16)
    export(o, "SM_Mushroom")
    preview("SM_Mushroom", (0, 0, 20), 230, samples=32, res=(420, 420))


def souche():
    reset()
    t = Tree(3)
    r = np.random.default_rng(3)
    S = spline([(0, 0, -15), (2, 0, 30), (6, 3, 62), (8, 4, 84)], 50)
    t.add(*trunk(S, 40 * (1 + .35 * np.exp(-np.linspace(0, 1, 50) * 5)), 130, .01, 4, .32))
    for i in range(7):
        a = i * .9 + r.normal() * .2
        c, s, L = math.cos(a), math.sin(a), r.uniform(95, 165)
        t.add(*trunk(spline([(c * 20, s * 20, 66), (c * 42, s * 42, 32), (c * 72, s * 72, 11), (c * L, s * L, -14)], 60), 21 - 16 * np.linspace(0, 1, 60) ** .8, 28, .02, 40 + i, .3))
    V, C = np.concatenate(t.V), np.concatenate(t.C)
    # Coeur casse, plus clair, en dents de scie
    top = V[:, 2] > 78
    V[:, 2] += np.where(top, 22 * fbm(V / 11, 3, 8, ridged=True) - 8, 0)
    o = mesh("souche", V, t.F, vc_mat())
    N = getN(o)
    ms = sstep(.1, .7, N[:, 2] + fbm(V / 26, 3, 3) * .8) * .9
    C = np.where((V[:, 2] > 80)[:, None], np.array([.24, .165, .095]) * (1 + .5 * fbm(V / 5, 2, 2))[:, None], C)
    C = C + (np.array([.070, .115, .026]) * (1 + .6 * fbm(V / 8, 2, 5))[:, None] - C) * (ms * (V[:, 2] < 82))[:, None]
    vcol(o, C, 0)
    o.name = "SM_Stump"
    export(o, "SM_Stump", get_col(o, "col"))
    preview("SM_Stump", (0, 0, 30), 620, samples=32, res=(420, 420))


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        if what.startswith("falaise"):
            falaise(int(what[7:]))
        elif what.startswith("arbre"):
            arbre(what[5:])
        else:
            globals()[what]()
    log("FINI")
