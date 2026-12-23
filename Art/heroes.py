"""Les six champions, sculptes en entier sur la pose de reference du squelette d'animation.

Repere Blender : avant = -Y, gauche du personnage = +X, pieds a z=0 (l'export inverse Y).
Lancer : blender -b --factory-startup -P Art/heroes.py -- 0 1 2 3 4 5
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "Scripts")]
import bpy
import numpy as np
from blib import *
from units import M, arm, band, blob, displace, hairs, horn, limb, sculpt, tilt
from skin_tags import ID

J, Q = {}, {}
SIDES = ((1, "l"), (-1, "r"))


def rig(who):
    for k, v in json.load(open(os.path.join(OUT, "_bones_%s.json" % who))).items():
        J[k], Q[k] = np.array([v["p"][0], -v["p"][1], v["p"][2]]), np.array(v["q"])


def j(name, s=None, d=(0, 0, 0)):
    p = J[name if s is None else name + ("_l" if s > 0 else "_r")]
    return tuple(p + np.asarray(d, float) * ((1 if s is None else s), 1, 1))


def tag(o, name, wave=0.0):
    n = len(o.data.vertices)
    C = np.zeros((n, 4), np.float32)
    C[:, 0], C[:, 3] = ID[name], 1
    C[:, 1] = wave(getV(o)) if callable(wave) else wave
    set_col(o, "skin", C)
    return o


def to_hand(o, s):
    """Objet modele autour de l'axe de prise (Z) -> place dans la main, en pose de reference."""
    b = "hand_l" if s > 0 else "hand_r"
    P = getV(o) * (1, -1, 1) + np.array([9.0 * s, -3.0 * s, 0])
    u, w = Q[b][:3], Q[b][3]
    t = 2 * np.cross(u, P)
    P = P + w * t + np.cross(u, t)
    p = J[b] * (1, -1, 1)
    setV(o, (P + p) * (1, -1, 1))
    return tag(o, b)


def mk(k, c, rough=.8, metal=0.0, lo=.40, hi=1.8, **kw):
    c = np.array(c, float)
    a = dict(ao=9, cavity=.85, bump=.3, bump_scale=.5)
    a.update(kw)
    M[k] = paint(k, tuple(c * lo), tuple(c), tuple(np.minimum(c * hi + .015, 1)), a.pop("scale", .06), rough, metal, **a)


def mats(**extra):
    M.clear()
    V = (1, 1, .22)
    mk("leather", (.150, .078, .042), .68, edge=1.2)
    mk("dleather", (.055, .040, .042), .62, edge=1.3)
    mk("steel", (.235, .250, .300), .36, .75, edge=1.6)
    mk("dsteel", (.075, .080, .115), .38, .7, edge=1.9, hi=2.2)
    mk("mail", (.085, .088, .105), .50, .6, bump=1.0, bump_scale=1.6, edge=.7)
    mk("gold", (.560, .310, .075), .32, 1.0, hi=1.6, edge=1.1, cool=.1)
    mk("silver", (.520, .550, .620), .30, 1.0, hi=1.5, edge=1.1, cool=.1)
    mk("bone", (.440, .365, .255), .55, streak=(1, 1, .4))
    mk("wood", (.135, .080, .045), .82, streak=(1, 1, .15), bump=.6)
    mk("skin", (.780, .500, .385), .55, lo=.86, hi=1.10, edge=.10, cavity=.32, ao=4, emis=.10, bump=.04, cool=.1, grain=.15, cav_col=(.22, .06, .05))
    mk("void", (.010, .008, .014), .9, edge=.1)
    mk("white", (.80, .80, .82), .3, edge=0, cavity=.3, ao=2, lo=.9, hi=1.1, bump=0)
    mk("iris", (.060, .200, .420), .25, edge=0, bump=0, lo=.7, hi=1.6, emis=.15, cavity=.2, ao=2)
    mk("lash", (.030, .016, .018), .7, edge=0, bump=0)
    mk("lip", (.480, .110, .105), .4, edge=0, bump=0, lo=.8, hi=1.2)
    for k, (c, kw) in extra.items():
        kw = dict(kw)
        if kw.pop("cloth", 0):
            kw = {"rough": .9, "streak": V, "edge": .7, "bump": .25, "bump_scale": 1.0, **kw}
        if kw.pop("glow", 0):
            kw = {"rough": .3, "emis": 1, "edge": .8, "cavity": .15, "ao": 4, "cool": 0, "lo": .7, "hi": 1.6, **kw}
        mk(k, c, **kw)


# ------------------------------------------------------------------ Briques
DECHIRE, BRAISE = 0, None        # dechirures des etoffes (0 = neuves) ; matiere des bords brules


def trous(n, m, ferme):
    """Mailles a oter : fentes qui montent du bas, trous effiloches."""
    g = np.random.default_rng(n * 131 + m * 7 + int(DECHIRE * 10))
    K = np.zeros((n - 1, m), bool)
    if not DECHIRE or n < 18 or m < 12:
        return K
    for _ in range(max(1, round(m / 26 * DECHIRE))):
        c, L, w = g.uniform(3, m - 4), g.uniform(.10, .42) * n, g.uniform(.6, 1.9)
        for i in range(n - 2, max(4, int(n - 2 - L)), -1):
            c += g.normal(0, .38)
            f = 1 - (n - 2 - i) / L
            for k in range(int(c - w * f), int(c + w * f) + 1):
                if 2 <= k < m - 3:
                    K[i, k] = True
    for _ in range(max(1, round(m / 40 * DECHIRE))):
        c, i0, r = g.uniform(5, m - 6), g.uniform(.38, .88) * n, g.uniform(.9, 2.3)
        for i in range(n - 1):
            for k in range(3, m - 4):
                an = math.atan2(i - i0, k - c)
                if math.hypot((i - i0) * .75, k - c) < r * (1 + .45 * math.sin(an * 3 + c) + .25 * math.sin(an * 7)):
                    K[i, k] = i > 3
    return K


def cloth(G, mat, trim=None, edge=(0, 0, 0), closed=False, thick=.9, stripe=None):
    """Grille -> etoffe avec epaisseur ; edge = (rangs du bas, colonnes de cote, rangs du haut) en liseret."""
    G = np.asarray(G, np.float32)
    n, m = G.shape[:2]
    F, I = [], []
    K = trous(n, m, closed)
    bord = []
    if K.any():                                              # les bords des accrocs s'effilochent, sans suivre la trame
        g = np.random.default_rng(n + m)
        for i in range(1, n - 1):
            for k in range(1, m - 1):
                q = K[i - 1:i + 1, k - 1:k + 1]
                if q.any() and not q.all():
                    G[i, k] += (G[i, k + 1] - G[i, k - 1]) * g.uniform(-.24, .24) + (G[i + 1, k] - G[i - 1, k]) * g.uniform(-.24, .24)
    if BRAISE:                                               # et ceux d'Ignara rougeoient encore
        for i in range(n - 1):
            for k in range(1, m - 1):
                if K[i, k] != K[i, k - 1]:
                    bord.append((G[i, k], G[i + 1, k]))
                if i and K[i, k] != K[i - 1, k]:
                    bord.append((G[i, k], G[i, k + 1]))
        bord += [(G[n - 1, k], G[n - 1, k + 1]) for k in range(m - 1) if math.sin(k * .9) + math.sin(k * .37 + 1) > -.2]
    for i in range(n - 1):
        for k in range(m if closed else m - 1):
            if K[i, k]:
                continue
            a, b = i * m + k, i * m + (k + 1) % m
            F.append((a, b, b + m, a + m))
            e = i >= n - 1 - edge[0] or i < edge[2] or (not closed and (k < edge[1] or k >= m - 1 - edge[1])) or (stripe is not None and k in stripe)
            I.append(1 if e and trim else 0)
    o = mesh("etoffe", G.reshape(-1, 3), F, M[mat])
    if trim:
        o.data.materials.append(M[trim])
        o.data.polygons.foreach_set("material_index", I)
    apply_mod(o, "SOLIDIFY", thickness=thick, offset=0)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    if bord:
        V, F = [], []
        for a, b in bord:                                    # filet de braise, plus gros par endroits
            u = np.cross(b - a, (.3, .5, .8))
            u /= np.linalg.norm(u) + 1e-6
            w = np.cross(b - a, u)
            w /= np.linalg.norm(w) + 1e-6
            q = len(V)
            for p in (a, b):
                r = .34 + .46 * abs(math.sin(p[0] * .7) * math.sin(p[2] * .45))
                V += [p + u * r, p + w * r, p - u * r, p - w * r]
            F += [(q + z, q + (z + 1) % 4, q + 4 + (z + 1) % 4, q + 4 + z) for z in range(4)]
        o = join([o, mesh("braise", V, F, M[BRAISE])], "etoffe")
    return o


def cape(mat, trim, top=149, bot=34, w0=19, w1=36, y0=13, y1=42, wrap=15, folds=3.2, tear=0.0, seed=0, edge=(2, 1, 0), n=26, m=33, name="cape"):
    r = np.random.default_rng(seed)
    G = np.zeros((n, m, 3))
    for i in range(n):
        t = i / (n - 1)
        for k in range(m):
            u = k / (m - 1) * 2 - 1
            f = math.cos(u * math.pi * folds + seed) + .45 * math.cos(u * math.pi * (folds * 1.7) + 2.1 + seed)
            G[i, k] = (u * (w0 + (w1 - w0) * t ** .8), y0 + (y1 - y0) * t ** 1.25 - wrap * abs(u) ** 2.2 * (1 - .55 * t) + f * (.6 + 3.6 * t), top + (bot - top) * t - 7 * u * u * (1 - t))
    if tear:
        d = np.array([r.uniform(-.2, 1) for _ in range(m)]) * tear
        for i in range(n):
            G[i, :, 2] += d * max(0, (i / (n - 1) - .72) / .28) ** 1.5
    o = cloth(G, mat, trim, edge)
    return tag(o, name, lambda P: np.clip((top - P[:, 2]) / (top - bot), 0, 1) ** 1.4)


def skirt(prof, folds, depth, mat, trim=None, squash=.80, y=-1.5, seed=0, tear=0.0, m=72, n=22, rows=2, stripe=None, gap=0.0, name="skirt", wave=.35):
    """Jupe ou robe : prof = [(rayon, z)] de haut en bas ; gap = ouverture devant (radians)."""
    z = np.linspace(prof[0][1], prof[-1][1], n)
    R = np.interp(-z, [-q[1] for q in prof], [q[0] for q in prof])
    G = np.zeros((n, m, 3))
    r = np.random.default_rng(seed)
    d = r.uniform(-.3, 1, m) * tear
    for i in range(n):
        t = i / (n - 1)
        for k in range(m):
            a = -math.pi / 2 + gap / 2 * t ** .7 + (2 * math.pi - gap * t ** .7) * k / (m if not gap else m - 1)
            f = 1 + depth * t * (math.cos(a * folds + seed) + .4 * math.cos(a * (folds * 2 - 3) + seed * 2))
            G[i, k] = (math.cos(a) * R[i] * f, math.sin(a) * R[i] * f * squash + y, z[i] + d[k] * max(0, (t - .75) / .25) ** 1.5)
    o = cloth(G, mat, trim, (rows, 1 if gap else 0, 0), not gap, .8, stripe)
    zt, zb = prof[0][1], prof[-1][1]
    return tag(o, name, lambda P: wave * np.clip((zt - P[:, 2]) / (zt - zb), 0, 1) ** 1.4)


def panel(mat, trim, y, z0, z1, w0, w1, dy=0.0, seed=0, tear=0.0, name="skirt", x=0.0, wave=.4):
    """Pan de tissu devant ou derriere (y < 0 : devant)."""
    n, m = 18, 13
    r = np.random.default_rng(seed)
    d = r.uniform(-.3, 1, m) * tear
    G = [[(x + (k / (m - 1) * 2 - 1) * (w0 + (w1 - w0) * i / (n - 1)), y + math.copysign(1, y) * (dy * (i / (n - 1)) ** 1.1 + 1.1 * math.cos(k * 1.05 + seed) * i / (n - 1)) - math.copysign(1, y) * 1.6 * (k / (m - 1) * 2 - 1) ** 2,
           z0 + (z1 - z0) * i / (n - 1) + d[k] * max(0, i / (n - 1) - .75) * 4) for k in range(m)] for i in range(n)]
    o = cloth(G, mat, trim, (1, 1, 0))
    return tag(o, name, lambda P: wave * np.clip((z0 - P[:, 2]) / (z0 - z1), 0, 1) ** 1.4)


def hood(mat, trim, s=1.0, tip=0.0, z=0.0, open_=128, seed=0):
    """Capuche ouverte sur le visage, avec pointe tombante."""
    R = [(17.5, 149, -1.0), (16.2, 154, -1.5), (15.4, 160, -2.2), (15.0, 167, -2.8), (14.2, 174, -2.6), (12.2, 180.5, -.5), (8.4, 185.5, 3.0), (3.6, 188.0, 7.0), (.3, 188.4, 9.5)]
    n, m = 24, 41
    q = np.linspace(0, len(R) - 1, n)
    rr, zz, yy = (np.interp(q, range(len(R)), [e[c] for e in R]) for c in range(3))
    G = np.zeros((n, m, 3))
    for i in range(n):
        for k in range(m):
            a = math.radians(-open_ + 2 * open_ * k / (m - 1))
            e = abs(k / (m - 1) * 2 - 1)
            rad = rr[i] * (1 + .035 * math.cos(a * 5 + zz[i] * .12) + (.10 * sstep(.86, 1, e)))
            G[i, k] = (math.sin(a) * rad, yy[i] + math.cos(a) * rad * 1.10, zz[i] + z)
            if tip:
                G[i, k, 1] += tip * max(0, (zz[i] - 172) / 16) ** 2
                G[i, k, 2] -= tip * .35 * max(0, (zz[i] - 172) / 16) ** 2
    G = (G - (0, -1, 165)) * s + (0, -1, 165)
    o = cloth(G, mat, trim, (0, 2, 0), False, 1.3)
    return tag(o, "head")


def body(mat, legs=None, arms=None, fem=False, big=1.0):
    """Corps de base : torse, jambes, bras (poids automatiques)."""
    if fem:
        t = [blob((0, -1.5, 95), (15.5, 11, 10)), blob((0, -2.6, 110), (10.2, 7.8, 12)), blob((0, -1.6, 128), (14.4, 10.2, 13)), blob((6, -8.6, 129), (6.2, 5.6, 5.8)), blob((-6, -8.6, 129), (6.2, 5.6, 5.8)),
             limb([j("upperarm", 1, (-3, 0, 1)), (0, 1.5, 145), j("upperarm", -1, (-3, 0, 1))], [5.6, 6.6, 5.6]), limb([(0, 1.6, 143), (0, .6, 153), (0, -.5, 162)], [5.4, 4.2, 4.4])]
        LR, AR = [9.6, 8.4, 5.9, 6.4, 4.4], [5.2, 4.4, 4.6, 3.6]
    else:
        t = [blob((0, -1.5, 95), (16 * big, 11.5 * big, 11)), blob((0, -2.5, 109), (14.2 * big, 10 * big, 13)), blob((0, -1, 128), (19.5 * big, 13 * big, 15.5)), blob((8, -7, 131), (10, 7.5, 8)), blob((-8, -7, 131), (10, 7.5, 8)),
             limb([j("upperarm", 1, (-2, 0, 1)), (0, 2, 146), j("upperarm", -1, (-2, 0, 1))], [8, 9.5, 8]), limb([(0, 1.6, 144), (0, .6, 153), (0, -.5, 162)], [8, 6.6, 6.2])]
        LR, AR = [11, 9.6, 7.0, 7.6, 5.2], [7.0, 6.0, 5.8, 4.4]
    o = [tag(sculpt(t, mat, 1.3, 5, 5200), "auto")]
    for s, _ in SIDES:
        a, b, c = np.array(j("thigh", s)), np.array(j("calf", s)), np.array(j("foot", s))
        o.append(tag(limb([a * (.62, 1, 1) + (0, 0, 1), a * .72 + b * .28 + (s * .4, -.8, 0), (a + b) / 2 + (s * 1.0, -1.6, 0), b, (b + c) / 2 + (s * .6, 2.2, 5), c + (0, 0, 2)], [q * big for q in [LR[0] * .72, LR[0]] + LR[1:]], legs or mat, 20, 30), "auto"))
        a, b, c = np.array(j("upperarm", s)), np.array(j("lowerarm", s)), np.array(j("hand", s))
        o.append(tag(limb([a, (a + b) / 2 + (0, 0, -.6), b, (b * .55 + c * .45), c], [AR[0] * big, AR[0] * big, AR[1] * big, AR[2] * big, AR[3] * big], arms or mat, 18, 28), "auto"))
    return o


def boot(s, mat, trim=None, top=36, r=8.2, toe=1.0, cuff=1.0, plates=None):
    f, b = np.array(j("foot", s)), np.array(j("ball", s))
    k = np.array(j("calf", s))
    d = (f - k) / (f[2] - k[2])
    ax = lambda z: tuple(f + d * (z - f[2]))
    o = [tag(sculpt([blob((f[0], f[1] + 2.5, 5.2), (5.6, 6.2, 5.6)), blob(((f[0] + b[0]) / 2, (f[1] + b[1]) / 2, 5.6), (5.4, 9, 5.2)), blob((b[0], b[1] - 1.5, 4.0), (6.2 * toe, 7.6 * toe, 4.4)), limb([ax(6), ax(18), ax(top)], [r * .72, r * .86, r])], mat, 1.0, 4, 1500), "auto")]
    if trim:
        o.append(tag(tilt(place(band(r + .2, -2.6, 5.2 * cuff, 1.5, trim), ax(top - 1)), ax(top - 1), (0, 0, 0)), "calf_" + "lr"[s < 0]))
        o.append(tag(place(band(r * .80, -1.4, 2.8, 1.0, trim), ax(13)), "calf_" + "lr"[s < 0]))
    if plates:
        for q in range(4):
            y = b[1] - 6 + q * 5.2
            o.append(tag(place(blob((0, 0, 0), (6.9 - .2 * abs(q - 1), 4.6, 5.2 + q * .8), plates, sub=3), (b[0] + (f[0] - b[0]) * q / 4, y, 4.2 + q * .9)), "foot_" + "lr"[s < 0]))
    return o


def bracer(s, mat, trim, r0=6.6, r1=5.2, flare=1.25, z0=.16, z1=.92, spike=None):
    a, b = np.array(j("lowerarm", s)), np.array(j("hand", s))
    P = [a + (b - a) * t for t in np.linspace(z0, z1, 9)]
    R = np.interp(np.linspace(0, 1, 9), [0, .12, .5, 1], [r0 * flare, r0, (r0 + r1) / 2 * 1.03, r1])
    n = "lowerarm_" + "lr"[s < 0]
    o = [tag(tube(P, R, 22, M[mat]), n)]
    for t, r in ((0, r0 * flare), (8, r1)):
        o.append(tag(tube([P[t] - (b - a) * .012, P[t] + (b - a) * .012, P[t] + (b - a) * .035, P[t] + (b - a) * .06], [r * .9, r + .9, r + .9, r * .9], 22, M[trim]), n))
    if spike:
        d = np.array([s * .55, .75, .1])
        for t in (2, 4, 6):
            o.append(tag(horn([P[t] + d * r0 * .7, P[t] + d * (r0 + 4), P[t] + d * (r0 + 8) + (0, 0, 3)], 1.9, .25, spike, 10, 8), n))
    return o


def fist(s, mat, big=1.0, back=None):
    """Main fermee sur l'axe de prise."""
    w = np.array([-9.0 * s, -3.0 * s, 0])
    o = [limb([w * 1.02, w * .55, w * .22], [4.1 * big, 5.1 * big, 4.8 * big]), blob((0, 0, 0), (4.4 * big, 4.4 * big, 5.8 * big))]
    a0 = math.atan2(w[1], w[0])
    for k in range(4):
        z = (-4.8 + k * 3.2) * big
        o.append(limb([(math.cos(a0 + q) * 4.6 * big, math.sin(a0 + q) * 4.6 * big, z) for q in np.linspace(.75, 5.0, 8)], [1.95 * big] * 8, None, 10, 16))
    o.append(limb([tuple(w * .4 + (0, 0, 4 * big)), (w[0] * .1, w[1] * .1 - 4.2 * s, 6.2 * big), (w[0] * -.35, w[1] * -.2 - 3.4 * s, 6.0 * big)], [2.3 * big, 2.1 * big, 1.6 * big], None, 10, 12))
    r = [to_hand(sculpt(o, mat, .8, 2, 1500), s)]
    if back:
        r.append(to_hand(blob(tuple(w * .55 + np.array([-w[1], w[0], 0]) * .30 * s), (5.4 * big, 4.2 * big, 5.6 * big), back, sub=3), s))
    return r


def pauldron(s, mat, trim, r=14, n=3, spike=None, smat="bone", dz=0.0):
    o = []
    c = np.array(j("upperarm", s)) + (s * 3.5, 0, 6 + dz)
    for k in range(n):
        q = r * (1 - k * .10)
        p = blob((0, 0, 0), (q, q * .98, q * .70), mat, sub=4)
        P = getV(p)
        P[:, 2] = np.maximum(P[:, 2], -q * .12)
        setV(p, P)
        place(p, c + (s * k * r * .30, 0, -k * r * .42), (0, s * (24 + k * 15), 0))
        g = place(band(q * .985, -q * .16, q * .20, q * .07, trim), c + (s * k * r * .30, 0, -k * r * .42), (0, s * (24 + k * 15), 0))
        o += [p, g]
    for h in spike or ():
        y, l = h
        o.append(horn([c + (s * r * .35, y, r * .5), c + (s * (r * .8 + l * .3), y * 1.2, r * .55 + l * .5), c + (s * (r * .75 + l * .28), y * 1.3, r * .55 + l)], l * .19, .4, smat, 16, 10))
    return [tag(q, "pad_" + "lr"[s < 0]) for q in o]


def tdm(c, w, h, mat, d=2.0, rx=0):
    """Joyau en losange tourne vers l'avant."""
    o = lathe([(.01, -d), (1, 0), (.01, d * 1.2)], 4, M[mat], smooth=False)
    P = getV(o)
    P = np.stack([P[:, 0] * w, -P[:, 2], P[:, 1] * h], 1)
    setV(o, P)
    o.data.flip_normals()
    return place(o, c, (rx, 0, 0))


def visage(eyes, hair, ears=0, s=1.10, skin="skin"):
    """Tete de femme : peau, grands yeux, sourcils, levres, oreilles."""
    o = [sculpt([blob((0, .4, 172.5), (9.6, 11.4, 11)), blob((0, -4.2, 165), (7.0, 6.6, 7.0)), blob((0, -8.2, 160.2), (2.9, 2.7, 2.5)), blob((4.7, -6.8, 165.6), (3.3, 3.0, 3.2)), blob((-4.7, -6.8, 165.6), (3.3, 3.0, 3.2)),
                 limb([(0, -10.0, 170.5), (0, -11.6, 167.4), (0, -12.9, 164.8)], [1.0, 1.15, 1.7]), blob((0, -10.0, 161.9), (2.9, 1.7, 1.5)), limb([(-5.8, -9.4, 171.8), (0, -10.7, 172.2), (5.8, -9.4, 171.8)], [1.2, 1.5, 1.2]), limb([(0, 1, 150), (0, 0, 160)], [4.4, 4.6])], skin, .62, 3, 5200)]
    for q in (-1, 1):
        o += [blob((q * 4.3, -9.0, 168.3), (2.75, 1.9, 1.75), "white", (0, 0, q * 14), 3), blob((q * 4.1, -10.45, 168.4), (1.75, .75, 1.75), eyes, (0, 0, q * 14), 3), blob((q * 4.05, -11.05, 168.45), (.95, .34, 1.05), "void", (0, 0, q * 14), 2), blob((q * 4.05 + .55, -11.35, 169.1), (.34, .16, .34), "white", sub=1)]
        o.append(blob((q * 4.35, -9.15, 169.5), (3.05, 2.15, 1.35), skin, (18, 0, q * 14), 3))
        o.append(limb([(q * 1.7, -10.5, 169.4), (q * 4.3, -11.2, 170.7), (q * 7.4, -9.2, 170.2), (q * 8.8, -7.9, 171.4)], [.35, .75, .7, .2], "lash", 8, 14))
        o.append(limb([(q * 1.5, -11.0, 172.4), (q * 4.6, -10.9, 174.0), (q * 7.9, -8.6, 173.0)], [.55, .8, .3], hair, 8, 12))
        if ears:
            o.append(limb([(q * 9.0, -1, 167), (q * 11.4, 1.0, 169.5), (q * (12 + ears * .6), 4 + ears * .5, 171 + ears * .45)], [2.4, 2.1, .3], skin, 10, 14))
    o += [blob((0, -11.6, 162.5), (2.2, .75, .62), "lip", sub=3), blob((0, -11.4, 161.5), (1.9, .85, .72), "lip", sub=3)]
    return [scale_head(q, s) for q in o]


def scale_head(o, s=1.10, t="head", wave=0.0):
    setV(o, (getV(o) - (0, -.5, 160)) * s + (0, -.5, 160))
    return tag(o, t, wave)


def exagere(o):
    """Proportions de jeu : tete, mains, armes et epaules plus grandes pour rester lisibles de loin."""
    P, T = getV(o), get_col(o, "skin")[:, 0].round().astype(int)
    c = np.array((0, 0, 157.0))
    k = np.where(T == ID["head"], 1.17, np.where(T == ID["hair"], 1 + .17 * sstep(136, 160, P[:, 2]), 1))[:, None]
    P = c + (P - c) * k
    for s, q in SIDES:
        a, b = np.array(j("lowerarm", s)), np.array(j("hand", s))
        m = T == ID["hand_" + q]
        P[m] = b + (P[m] - b) * 1.22
        m = T == ID["lowerarm_" + q]
        d = (b - a) / np.linalg.norm(b - a)
        x = a + ((P[m] - a) @ d)[:, None] * d
        P[m] = x + (P[m] - x) * 1.14
        m = T == ID["pad_" + q]
        u = np.array(j("upperarm", s))
        P[m] = u + (P[m] - u) * 1.10
    setV(o, P)


def done(obs, i, res=2048, **pv):
    o = [q for q in obs if q]
    for q in o:
        if "skin" not in q.data.color_attributes:
            tag(q, "auto")
        for k in [a.name for a in q.data.color_attributes if a.name not in ("skin", "tint")]:
            q.data.color_attributes.remove(q.data.color_attributes[k])
    o = join(o, "SK_H%d" % i)
    exagere(o)
    unwrap(o, 66, .002)
    bake(o, "H%d" % i, res, 16, 1.7, (0, -1, 0), (0, 125, .55))
    export(o, "SK_H%d" % i, get_col(o, "skin"))
    preview("SK_H%d" % i, (0, 0, 100), 520, samples=40, res=(760, 900), **{"az": -62, "el": 12, "sun": 3.6, **pv})
    preview("SK_H%d_dos" % i, (0, 0, 100), 520, samples=24, res=(760, 900), az=112, el=30, sun=3.6)


# ------------------------------------------------------------------ 0 : Kaldor, chevalier cornu
def h0():
    rig("Manny")
    mats(crim=((.420, .035, .030), dict(cloth=1)), ember=((1.0, .26, .025), dict(glow=1)), fur=((.150, .105, .080), dict(rough=.9, streak=(1, 1, .3))), horn=((.120, .095, .090), dict(rough=.45, streak=(1, 1, .4), edge=1.4, hi=2.6)))
    o = body("mail", "mail", "mail")
    # Cuirasse
    o.append(tag(displace(sculpt([blob((0, -1.6, 128), (21.5, 15, 15.5)), blob((8.5, -9, 131), (11.5, 8.5, 10)), blob((-8.5, -9, 131), (11.5, 8.5, 10)), blob((0, 1, 139), (20, 12.5, 9))], "steel", 1.2, 4, 5200), lambda P: 1.0 * (np.abs(P[:, 0]) < 1.2) * (P[:, 1] < 0)), "chest"))
    for q in range(4):
        o.append(tag(place(lathe([(14.6 + q * .7, 0), (16.8 + q * .7, 1), (17.0 + q * .8, 5.6), (15.0 + q * .8, 7)], 40, M["dsteel" if q % 2 else "steel"], squash=.74, cap=False), (0, -2.2, 98 + q * 4.6)), "belly"))
    o += [tag(q, "chest") for q in (tdm((0, -18.6, 131), 4.6, 7.6, "ember", 2.2), place(lathe([(6.4, 0), (8.0, .8), (8.0, 1.6), (6.4, 2.4)], 4, M["gold"], smooth=False, cap=False), (0, -16.4, 131), (90, 0, 0), (.95, 1, 1.45)), limb([(-17.5, -9.5, 143), (-8, -16.6, 139.5), (0, -18.2, 141.5), (8, -16.6, 139.5), (17.5, -9.5, 143)], [1.0, 1.4, 1.7, 1.4, 1.0], "gold", 10, 30), limb([(-18.5, -7, 118), (-8, -15.2, 116), (0, -16.6, 113.6), (8, -15.2, 116), (18.5, -7, 118)], [1.0, 1.3, 1.6, 1.3, 1.0], "gold", 10, 30))]
    o += [tag(place(lathe([(9.6, 0), (12.6, 1), (12.2, 5), (10.2, 9.5), (9.4, 9.5)], 34, M["steel"], squash=.95, cap=False), (0, .5, 145)), "neck"), tag(place(band(10.4, 9, 2.4, 1.3, "gold", .95), (0, .5, 145)), "neck")]
    # Col de fourrure
    col = limb([(-24, -4, 147), (-17, 8, 153), (0, 13.5, 153.5), (17, 8, 153), (24, -4, 147)], [4.6, 7.0, 7.6, 7.0, 4.6], "fur", 14, 34)
    o += [tag(hairs(col, 620, 9.5, 1.5, "fur", 3, (0, .5, -.7), .8), "chest"), tag(col, "chest")]
    for s, k in SIDES:
        o += pauldron(s, "steel", "gold", 15.5, 3, ((-4, 15), (4, 20)), "horn")
        o += bracer(s, "steel", "gold", 7.6, 6.2, 1.35, .20, .90, "gold")
        e = j("lowerarm", s)
        o += [tag(blob(e, (7.0, 7.4, 7.0), "dsteel", sub=3), "lowerarm_" + k), tag(horn([np.array(e) + (s * 3, 5, 0), np.array(e) + (s * 6, 10, 1), np.array(e) + (s * 7, 14, 4)], 2.6, .3, "gold", 10, 8), "lowerarm_" + k)]
        o += fist(s, "dsteel", 1.16, "steel")
        a, b, c = (np.array(j(n, s)) for n in ("thigh", "calf", "foot"))
        o.append(tag(limb([a * .82 + b * .18, (a + b) / 2 + (s * 1.4, -2, 0), a * .14 + b * .86], [12.4, 11.0, 8.4], "steel", 22, 22), "thigh_" + k))
        o.append(tag(limb([b + (0, -.5, -3), (b + c) / 2 + (s * .5, 1.0, 5), c + (0, 0, 5)], [8.8, 9.0, 6.8], "steel", 22, 22), "calf_" + k))
        o += [tag(q, "calf_" + k) for q in (blob(b + (0, -4.6, .5), (7.2, 5.8, 7.6), "gold", sub=3), horn([b + (0, -8, 2), b + (0, -13, 5), b + (0, -14, 11)], 3.0, .3, "gold", 12, 8), limb([b + (0, -9.0, -7), (b + c) / 2 + (0, -8.6, 4), c + (0, -6.8, 7)], [1.1, 1.5, .9], "gold", 8, 14))]
        o += boot(s, "dsteel", None, 20, 7.0, 1.1, plates="steel")
        # Tassettes
        for q in range(3):
            o.append(tag(place(blob((0, 0, 0), (4.0, 10.5 - q * .4, 6.6), "steel" if q % 2 == 0 else "dsteel", (0, s * -12, 0), 3), (s * (17.4 + q * 1.7), -1.5, 90 - q * 6.4)), "thigh_" + k if q else "pelvis"))
    o += [tag(place(band(17.6, 93, 7, 1.8, "dleather", .76), (0, -1.6, 0)), "pelvis"), tag(tdm((0, -17.4, 96.4), 6.4, 6.0, "gold", 3), "pelvis"), tag(tdm((0, -19.6, 96.4), 2.8, 2.8, "ember", 2), "pelvis")]
    o += [panel("crim", "gold", -14.6, 94, 40, 8.5, 11.5, 5, 1, 3), panel("crim", "gold", 11.5, 94, 44, 10, 14, 6, 2, 3)]
    # Heaume
    H = lathe([(11.6, 156), (13.0, 162), (13.3, 170), (12.6, 178), (9.4, 185), (4.6, 188.8), (.01, 189.6)], 48, M["steel"], squash=1.12)
    P = getV(H)
    f = np.clip(-P[:, 1] / 14, 0, 1) ** 2
    P[:, 1] -= f * (1 - np.abs(P[:, 0]) / 14) * 4.6 * sstep(186, 170, P[:, 2])
    P[:, 2] -= f * 4.5 * (P[:, 2] < 158)
    setV(H, P)
    o.append(tag(H, "head"))
    o += [tag(q, "head") for q in (limb([(0, -19.6, 163), (0, -19.8, 170), (0, -16.2, 179), (0, -8, 187), (0, 2, 190.4), (0, 11, 184), (0, 14.6, 172)], [1.6, 2.2, 2.4, 2.4, 2.2, 1.8, 1.0], "gold", 10, 40), blob((0, -11.6, 169.6), (11.2, 6.2, 2.7), "void", sub=3))]
    for s, k in SIDES:
        o.append(tag(blob((s * 5.4, -16.2, 169.6), (3.9, 1.7, 1.25), "ember", (0, s * -15, s * 28), 3), "head"))
        o.append(tag(limb([(s * 1.4, -20.0, 172.4), (s * 7, -16.2, 173.6), (s * 13.2, -6.5, 176)], [1.3, 1.7, 1.1], "gold", 10, 18), "head"))
        for q in range(4):
            o.append(tag(blob((s * (4.0 + q * 1.8), -17.2 + q * 1.6, 161.6), (.55, 1.4, 2.6), "void", sub=2), "head"))
        o.append(tag(horn([(s * 11, 0, 177), (s * 21, 0, 180), (s * 29, -4, 191), (s * 27.5, -9, 206), (s * 21, -11, 214)], 5.2, .5, "horn", 34, 16), "head"))
        o += [tag(tube([(s * x, 0, z) for x, z in ((10.4, 176.8), (12.4, 177.4), (14.4, 178), (16.0, 178.6))], [5.0, 6.4, 6.2, 4.8], 18, M["gold"]), "head")]
    o.append(cape("crim", "gold", 151, 26, 22, 40, 15, 46, 16, 3.4, 5, 1, (2, 1, 0)))
    # Espadon runique
    L = [(0, 10.5, 15), (0, 9.4, 26), (0, 8.4, 60), (0, 9.6, 104), (0, 7.2, 118), (0, .2, 134)]
    V, F = [], []
    for _, w, z in L:
        V += [(2.3 if z < 130 else .1, 0, z), (.55, w * .72, z), (0, w, z), (-.55, w * .72, z), (-2.3 if z < 130 else -.1, 0, z), (-.55, -w * .72, z), (0, -w, z), (.55, -w * .72, z)]
    for q in range(len(L) - 1):
        F += [(q * 8 + k, q * 8 + (k + 1) % 8, q * 8 + 8 + (k + 1) % 8, q * 8 + 8 + k) for k in range(8)]
    F += [tuple(range(8))[::-1], tuple(range(len(V) - 8, len(V)))]
    S = [mesh("lame", V, F, M["steel"], False), limb([(0, 0, -24), (0, 0, 12)], [2.2, 2.3], "leather", 14, 20), blob((0, 0, -27), (4.0, 4.0, 4.2), "gold", sub=3), tdm((0, -3.2, -27), 2, 2, "ember", 1.6)]
    for q in range(6):
        S.append(place(band(2.1, 0, 1.6, .8, "dleather", seg=16), (0, 0, -20 + q * 5.4)))
    S += [limb([(0, -20, 19), (0, -13, 12.6), (0, 0, 13), (0, 13, 12.6), (0, 20, 19)], [.8, 3.0, 4.2, 3.0, .8], "gold", 14, 34), blob((0, 0, 14), (4.6, 5.4, 5.0), "gold", sub=3)]
    for x in (-1, 1):
        S += [blob((x * 4.6, 0, 14), (1.6, 2.8, 2.8), "ember", sub=2), place(block(1.0, 2.3, 74, 5, M["ember"], 7, .3), (x * 1.9, 0, 24))]
        for q in range(5):
            S.append(tube([(x * 2.1, -3.4, 36 + q * 13), (x * 2.2, 0, 39 + q * 13), (x * 2.1, 3.4, 36 + q * 13)], [.6, .8, .6], 6, M["ember"]))
    o += [to_hand(q, -1) for q in S]
    done(o, 0)


# ------------------------------------------------------------------ 1 : Sylve, arbaletriere
def h1():
    rig("Quinn")
    mats(green=((.050, .235, .085), dict(cloth=1)), dgreen=((.030, .110, .055), dict(cloth=1)), hair=((.560, .165, .035), dict(rough=.6, streak=(1, 1, .3), edge=.5)), leaf=((.300, .950, .220), dict(glow=1)), cream=((.520, .440, .310), dict(cloth=1)))
    o = body("dgreen", "dleather", "cream", True)
    mk("iris", (.080, .360, .110), .25, edge=0, bump=0, lo=.7, hi=1.7, emis=.2, cavity=.2, ao=2)
    o += visage("iris", "hair", 9)
    # Corselet de cuir lace
    o.append(tag(sculpt([blob((0, -2.4, 111), (11.8, 9.2, 13)), blob((0, -1.6, 124), (14.6, 11, 9)), blob((6.2, -9, 127), (7.0, 6.4, 6.0)), blob((-6.2, -9, 127), (7.0, 6.4, 6.0))], "leather", 1.1, 4, 3600), "auto"))
    for q in range(5):
        z = 104 + q * 5.0
        y = -12.4 - (q > 2) * (q - 2) * 1.6
        o += [tube([(-3.2, y + .5, z), (0, y - .5, z + 2), (3.2, y + .5, z + 4)], [.55] * 3, 6, M["cream"]), tube([(3.2, y + .5, z), (0, y - .5, z + 2), (-3.2, y + .5, z + 4)], [.55] * 3, 6, M["cream"])]
    o.append(tag(limb([(-15, -5, 140), (-6, -14.4, 130), (4, -14.2, 119), (12, -8, 108)], [1.7, 1.7, 1.7, 1.7], "dleather", 10, 30), "auto"))
    o.append(tag(tdm((-5.4, -16.6, 129.4), 3, 3.4, "gold", 1.6), "chest"))
    # Tunique et ceinture
    o.append(skirt([(12.5, 103), (17, 92), (21, 78), (24.5, 66)], 9, .085, "green", "gold", .82, seed=1, tear=5, rows=1, gap=.9))
    o.append(skirt([(12.2, 102), (15.5, 92), (18.5, 80), (20.5, 71)], 7, .06, "cream", None, .82, seed=4, tear=4, gap=.4))
    o += [tag(place(band(13.6, 97, 6, 1.8, "leather", .80), (0, -1.8, 0)), "pelvis"), tag(tdm((0, -13.8, 100), 4.4, 4.0, "gold", 2.4), "pelvis"), tag(tdm((0, -15.8, 100), 1.8, 1.8, "leaf", 1.6), "pelvis")]
    for s, k in SIDES:
        o.append(tag(place(block(7, 5, 9, 11 + s, M["leather"], 7, 1.0), (s * 15, -5, 88), (0, 0, s * 30)), "pelvis"))
        o += boot(s, "leather", "gold", 43, 7.6, .92, 1.4)
        o += bracer(s, "leather", "gold", 5.8, 4.4, 1.25, .14, .90)
        o += fist(s, "dleather", .92)
        # Epaulieres en feuilles
        c = np.array(j("upperarm", s)) + (s * 2, 0, 4)
        for q in range(4):
            f = blob((0, 0, 0), (9.4 - q * .8, 7.6 - q * .5, 2.6), "green" if q % 2 else "dgreen", sub=3)
            P = getV(f)
            P[:, 2] -= (P[:, 0] / 9) ** 2 * 2.6
            P[:, 1] *= np.where(P[:, 0] > 0, np.clip(1.15 - P[:, 0] / 9, .06, 1), 1)
            setV(f, P * (s, 1, 1))
            if s < 0:
                f.data.flip_normals()
            o.append(tag(place(f, c + (s * (q * 2.6), 0, 2.4 - q * 3.6), (0, s * (22 + q * 13), 0)), "pad_" + k))
        o.append(tag(place(lathe([(.01, 0), (2.8, 0), (2.2, 1.6), (.01, 2.2)], 14, M["gold"]), c + (s * 1, -7.6, 2), (80, 0, 0)), "pad_" + k))
        # Meches devant et tresse
        o.append(scale_head(limb([(s * 3, -10.6, 181), (s * 8.4, -10.6, 176), (s * 10.6, -9.2, 166), (s * 9.8, -10.4, 156), (s * 8.2, -12.4, 147)], [2.0, 3.0, 2.9, 2.4, .4], "hair", 12, 30), 1.10, "hair", .15))
        o.append(scale_head(limb([(s * 1.0, -10.4, 182.4), (s * 4.8, -12.6, 178.6), (s * 7.4, -11.6, 173)], [1.8, 2.5, .4], "hair", 12, 16), 1.10))
    o.append(scale_head(limb([(-6, -9, 180), (0, -11.4, 181.6), (6, -9, 180)], [3.4, 3.4, 3.4], "hair", 12, 14), 1.10))
    o.append(hood("green", "gold", 1.10, 7))
    o.append(tag(displace(lathe([(20, 140), (20.5, 145), (17, 150), (13, 153.5)], 48, M["green"], squash=.86, cap=False), lambda P: .9 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 9)), "chest"))
    o.append(tag(tdm((0, -18.6, 145), 3.2, 4.6, "leaf", 2), "chest"))
    o.append(cape("green", "gold", 147, 48, 17, 30, 12, 32, 13, 3.0, 9, 3, (1, 1, 0)))
    # Carquois
    qv = [limb([(9, 17, 104), (3, 18.5, 126), (-4, 20, 150)], [5.2, 5.6, 6.0], "leather", 20, 20), place(band(6, -1.5, 4, 1.2, "gold", seg=24), (-4, 20, 149), (-4, -17, 0))]
    for q in range(7):
        a = q * .9
        x, y = -5 + math.cos(a) * 3.2, 20 + math.sin(a) * 3.2
        qv.append(tube([(x + 2, y - .5, 148), (x - 2.4, y + .5, 164 + q % 3 * 2)], [.5, .5], 6, M["wood"]))
        for b in range(3):
            c, d = math.cos(b * 2.1), math.sin(b * 2.1)
            qv.append(mesh("plume", [(x - .4, y, 157 + q % 3 * 2), (x - 2.4, y + .5, 165 + q % 3 * 2), (x - 2.6 + c * 2.4, y + d * 2.4, 166 + q % 3 * 2), (x - .8 + c * 2.2, y + d * 2.2, 159 + q % 3 * 2)], [(0, 1, 2, 3), (3, 2, 1, 0)], M["leaf"], False))
    o += [tag(q, "chest") for q in qv]
    # Arbalete : tire vers -Y
    A = [place(block(5.2, 56, 6.4, 3, M["wood"], 11, .8), (0, -12, -.5)), limb([(0, 0, -11), (0, 1.0, 1)], [2.4, 2.6], "leather", 12, 12), place(block(4.6, 11, 11, 4, M["wood"], 7, .9), (0, 14, -5)), limb([(0, 10, -4), (0, 22, -7), (0, 27, -2)], [2.6, 3.2, 2.2], "wood", 12, 14)]
    for s in (-1, 1):
        A += [limb([(0, -37, 4), (s * 13, -39, 4), (s * 26, -31, 4), (s * 36, -20, 4)], [3.2, 2.9, 2.2, .8], "gold", 12, 28), limb([(s * 4, -36, 4), (s * 14, -35.6, 4), (s * 25, -28, 4)], [2.4, 2.2, 1.2], "wood", 10, 16), tube([(s * 35, -20.5, 4), (0, -4, 6)], [.42, .42], 6, M["cream"]), blob((s * 36, -20, 4), 1.9, "leaf", sub=2)]
    A += [tube([(0, -2, 7), (0, -44, 7)], [.9, .9], 8, M["wood"]), tube([(0, -43, 7), (0, -46, 7), (0, -55, 7)], [1.2, 2.6, .2], 6, M["leaf"]), limb([(0, -40, 1), (0, -46, 1), (0, -50, -4)], [2.6, 2.2, .5], "gold", 10, 12), blob((0, -8, 5), (3.4, 4.4, 3.2), "gold", sub=3)]
    o += [to_hand(q, -1) for q in A]
    done(o, 1)


# ------------------------------------------------------------------ 2 : Ignara, mage de feu
def h2():
    rig("Quinn")
    mats(red=((.480, .040, .022), dict(cloth=1)), plum=((.095, .030, .055), dict(cloth=1)), fire=((1.0, .22, .015), dict(glow=1, hi=2.6, scale=.09, streak=(1, 1, .35), cavity=.5, ao=7, cav_col=(.45, .02, 0))), glow=((1.0, .42, .05), dict(glow=1)), hairb=((.55, .10, .02), dict(rough=.6)))
    o = body("plum", "plum", "plum", True)
    mk("iris", (.800, .260, .030), .25, edge=0, bump=0, lo=.7, hi=1.5, emis=.35, cavity=.2, ao=2)
    o += visage("iris", "hairb")
    # Chevelure de flammes
    r = np.random.default_rng(5)
    for q in range(46):
        a = r.uniform(0, 2 * math.pi)
        e = r.uniform(.12, 1.0) ** .7
        c, s = math.cos(a) * e, math.sin(a) * e
        if s < -.55 and abs(c) < .75 and e > .7:
            continue
        z = 173 + math.sqrt(max(0, 1 - e * e)) * 9.5
        L = r.uniform(17, 30) * (1.12 - .35 * e)
        o.append(scale_head(tube(spline([(c * 9, s * 10.5 + .5, z - 2), (c * 13.5, s * 14 + 2, z + 3), (c * 13 + r.normal() * 2, s * 11 + 8, z + L * .55), (c * 6 + r.normal() * 3, s * 6 + 14 + L * .15, z + L)], 18), np.linspace(1, 0, 18) ** .75 * r.uniform(3.4, 4.8) + .2, 9, M["fire"]), 1.10, "head", lambda P: .30 * np.clip((P[:, 2] - 180) / 30, 0, 1)))
    for s, _ in SIDES:
        o.append(scale_head(limb([(s * 4, -10, 180), (s * 10, -8.6, 175), (s * 11.4, -7, 165), (s * 10.4, -8, 154), (s * 13, -9, 147)], [2.6, 3.6, 3.2, 2.4, .3], "fire", 12, 28), 1.10, "head", .05))
    o += [scale_head(limb([(-10.4, -4, 175.6), (-6.4, -10.4, 176), (0, -12.4, 174.8), (6.4, -10.4, 176), (10.4, -4, 175.6)], [.9, 1.1, 1.3, 1.1, .9], "gold", 10, 30)), scale_head(tdm((0, -13.6, 176.6), 2.1, 3.6, "glow", 1.5))]
    # Corsage
    o.append(tag(sculpt([blob((0, -2.4, 111), (11.6, 9.0, 13)), blob((0, -1.6, 125), (14.4, 10.8, 9)), blob((6.2, -9, 127.5), (7.0, 6.4, 6.0)), blob((-6.2, -9, 127.5), (7.0, 6.4, 6.0))], "red", 1.1, 4, 3600), "auto"))
    o += [limb([(-13.5, -6, 134), (-6.4, -15.6, 131.6), (0, -13.4, 127.8), (6.4, -15.6, 131.6), (13.5, -6, 134)], [.9, 1.2, 1.4, 1.2, .9], "gold", 10, 32), limb([(0, -13.6, 126), (0, -12.6, 112), (0, -13.2, 101)], [1.3, 1.0, 1.3], "gold", 10, 18)]
    for q in range(3):
        o += [limb([(-9.6, -7.4, 119 - q * 6), (0, -12.6, 115.6 - q * 6), (9.6, -7.4, 119 - q * 6)], [.5, .8, .5], "gold", 8, 18)]
    o.append(tag(tdm((0, -17.0, 129.0), 3.0, 4.2, "glow", 2.2), "chest"))
    # Grand col
    n, m = 9, 41
    G = np.zeros((n, m, 3))
    for i in range(n):
        for k in range(m):
            a = math.radians(-120 + 240 * k / (m - 1))
            t = i / (n - 1)
            R = 11 + t * 9 + 1.0 * t * math.cos(a * 9)
            G[n - 1 - i, k] = (math.sin(a) * R, .5 + math.cos(a) * R * .9 + t * 2, 146 + t * (17 - 9 * (abs(a) / 2.1) ** 3))
    o.append(tag(cloth(G[::-1], "red", "gold", (2, 1, 0), thick=1.2), "chest"))
    # Robe fendue, pans et traine
    o.append(skirt([(12.4, 103), (17.5, 90), (22.5, 66), (28, 38), (33, 12)], 11, .095, "red", "gold", .86, seed=2, tear=3, rows=2, gap=1.25))
    o.append(skirt([(12.0, 102), (15.8, 90), (18.5, 66), (22, 38), (26, 9)], 9, .07, "plum", None, .84, seed=6, gap=.3))
    o.append(panel("plum", "gold", -12.8, 99, 30, 5.4, 8.4, 6.5, 4, 2))
    o += [tag(place(band(13.4, 96.5, 6.4, 1.8, "gold", .80), (0, -1.8, 0)), "pelvis"), tag(tdm((0, -14.4, 99.8), 4.2, 5.4, "glow", 2.6), "pelvis")]
    for s, k in SIDES:
        o += boot(s, "dleather", "gold", 40, 7.2, .9)
        o += fist(s, "skin", .90)
        a, b, c = (np.array(j(q, s)) for q in ("upperarm", "lowerarm", "hand"))
        # Manches evasees
        P = [a * .35 + b * .65, b, b * .55 + c * .45, b * .12 + c * .88, c + (c - b) * .05]
        sl = displace(limb(P, [5.6, 6.0, 7.2, 10.4, 12.6], "red", 26, 24), lambda P: 0 * P[:, 0])
        o.append(tag(sl, "lowerarm_" + k, .1))
        d = (c - b) / np.linalg.norm(c - b)
        o.append(tag(tube([c + (c - b) * .05 + d * q for q in (-1.6, -.6, .8, 1.8)], [11.6, 13.6, 13.6, 11.8], 26, M["gold"]), "lowerarm_" + k))
        o += pauldron(s, "red", "gold", 10.8, 2, ((0, 13),), "gold", -1)
    o.append(cape("red", "gold", 146, 14, 15, 34, 12, 48, 9, 3.4, 6, 5, (3, 1, 0)))
    # Baton au brasier
    S = [limb([(0, 0, -78), (.8, 0, -30), (-.6, 0, 10), (.6, 0, 58)], [1.8, 2.1, 2.2, 2.8], "wood", 14, 50, .5), tube([(0, 0, -86), (0, 0, -80), (0, 0, -74)], [.3, 2.8, 2.4], 12, M["gold"])]
    for z in (-12, 12, 40, 56):
        S.append(band(2.5, z, 3.4, 1.1, "gold", seg=20))
    for q in range(5):
        a = q * 2 * math.pi / 5
        c, s = math.cos(a), math.sin(a)
        S.append(horn([(c * 2.4, s * 2.4, 56), (c * 11, s * 11, 63), (c * 12.6, s * 12.6, 76), (c * 6.6, s * 6.6, 90)], 2.6, .4, "gold", 24, 10))
    S.append(blob((0, 0, 73), (7.0, 7.0, 7.8), "glow", sub=3, rough=.08))
    for q in range(8):
        a = q * .785
        c, s = math.cos(a), math.sin(a)
        S.append(tube(spline([(c * 4.6, s * 4.6, 70), (c * 8, s * 8, 79), (c * 4, s * 4, 88), (c * 1.5 + 2, s * 1.5, 94 + 8 * (q % 3))], 14), np.linspace(1, 0, 14) ** .8 * 3.4 + .2, 8, M["fire"]))
    o += [to_hand(q, -1) for q in S]
    done(o, 2)


# ------------------------------------------------------------------ 3 : Gorn, golem de granit
def h3():
    rig("Manny")
    mats(teal=((.060, .780, .700), dict(glow=1)), clothb=((.030, .150, .170), dict(cloth=1)))
    M["stone"] = paint("granit", (.085, .090, .100), (.200, .205, .215), (.380, .380, .370), .035, .82, moss=.80, edge=1.3, bump=.5, bump_scale=.22, tint=.4, cavity=.9, ao=13)
    o = []

    def st(c, s, seed, t, cuts=20, sub=4, r=None):
        q = rock(seed, s, cuts, sub, .54, .93, .03, .035, M["stone"])
        set_col(q, "tint", np.full(len(q.data.vertices), .5 + .4 * math.sin(seed * 2.3), np.float32))
        R = np.random.default_rng(seed)
        o.append(tag(place(q, c, r or tuple(R.uniform(-12, 12, 3))), t))
    st((0, -1, 95), (42, 32, 27), 1, "pelvis")
    st((0, -2, 112), (44, 35, 28), 2, "belly")
    st((0, 0, 135), (70, 48, 44), 3, "chest", 24, 5)
    st((0, 8, 150), (52, 34, 26), 4, "chest")
    st((0, -5, 168), (28, 28, 29), 5, "head", 20, 5, (0, 0, 0))
    st((0, -15.5, 174.5), (29, 12, 9), 6, "head", 14, 4, (8, 0, 0))
    st((0, -14, 158.5), (24, 17, 13), 7, "head", 14, 4, (-6, 0, 0))
    st((0, -20, 167.6), (6, 7, 11), 8, "head", 12, 3, (14, 0, 0))
    for x, l in ((-8, 11), (-4, 17), (0, 21), (4, 16), (8, 11)):      # barbe de stalactites
        o.append(tag(tube([(x, -19 + abs(x) * .4, 158), (x * 1.05, -21 + abs(x) * .4, 155 - l * .5), (x * 1.0, -19 + abs(x) * .4, 154 - l)], [3.8, 2.9, .3], 7, M["stone"]), "head"))
    for s, k in SIDES:
        o.append(tag(blob((s * 6.4, -19.0, 168.8), (3.4, 2.2, 2.0), "teal", (0, s * -12, s * 16), 2), "head"))
        st((s * 32, 1, 152), (39, 38, 35), 10 + s, "pad_" + k)
        st((s * 38, 1, 165), (22, 26, 15), 13 + s, "pad_" + k, 14)
        e, h = np.array(j("lowerarm", s)), np.array(j("hand", s))
        st((s * 29, 2, 130), (21, 21, 28), 16 + s, "upperarm_" + k)
        st(tuple(e * .45 + h * .55), (30, 30, 34), 19 + s, "lowerarm_" + k, r=(-35, s * -30, 0))
        a, b, f = (np.array(j(n, s)) for n in ("thigh", "calf", "foot"))
        st(tuple(a * .5 + b * .5 + (s * 1.5, 0, 0)), (26, 27, 40), 22 + s, "thigh_" + k)
        st(tuple(b + (s * .5, -5, -1)), (19, 15, 17), 25 + s, "calf_" + k, 14)
        st(tuple(b * .42 + f * .58 + (s * 1, 0, 0)), (28, 29, 38), 28 + s, "calf_" + k)
        st((f[0] + s * 1, f[1] - 7, 8), (27, 40, 16), 31 + s, "foot_" + k, 18, 4, (0, 0, s * 6))
        for t in (-1, 0, 1):
            st((f[0] + s * 1 + t * 8, f[1] - 27, 5.6), (9, 12, 11), 34 + t + 3 * s, "foot_" + k, 12, 3)
        o += fist(s, "stone", 1.75)
        # Fissures runiques
        for c, t in ((e * .45 + h * .55 + (s * 15.6, -1, 0), "lowerarm_" + k), ((s * 13, -23.6, 138), "chest"), (b * .42 + f * .58 + (s * 2, -14.6, 2), "calf_" + k)):
            c = np.array(c)
            d = (0, 1, 0) if "arm" in t else (1, 0, 0)
            o.append(tag(tube([c + np.array(d) * u + (0, 0, w) for u, w in ((-1, 8), (2.2, 3), (-2, -2), (1, -8))], [.5, 1.3, 1.3, .4], 7, M["teal"]), t))
        for q, (x, z, l, a) in enumerate(((40, 170, 24, 26), (31, 170, 17, 6), (47, 164, 15, 46))):
            o.append(tag(place(lathe([(.01, -5), (4.6 - q * .6, 0), (4.2 - q * .6, l * .6), (.01, l)], 6, M["teal"], smooth=False), (s * x, 3, z), (-10, s * a, q * 20)), "pad_" + k))
    for q, (x, z, l) in enumerate(((0, 156, 36), (-13, 150, 27), (13, 151, 29), (-6, 138, 22), (8, 137, 21))):
        o.append(tag(place(lathe([(.01, -8), (6.6 - q * .6, 0), (6 - q * .6, l * .6), (.01, l)], 6, M["teal"], smooth=False), (x, 19, z), (-52 - q * 4, x * 1.6, q * 25)), "chest"))
    o += [tag(tdm((0, -25.4, 134), 5.6, 7.4, "teal", 3), "chest"), tag(place(lathe([(7.6, 0), (10.4, .8), (10.4, 2.4), (7.6, 3.4)], 6, M["gold"], smooth=False, cap=False), (0, -22.6, 134), (90, 0, 0)), "chest")]
    o += [tag(place(band(21.6, 97, 7.6, 2.6, "leather", .80), (0, -1.5, 0)), "pelvis"), tag(tdm((0, -20.6, 100.6), 7.6, 7.0, "gold", 3.4), "pelvis"), tag(tdm((0, -23.2, 100.6), 3.4, 3.2, "teal", 2), "pelvis")]
    o += [panel("clothb", "gold", -18.4, 97, 46, 11, 13, 4, 2, 6), panel("clothb", "gold", 15.5, 97, 48, 12, 15, 4, 3, 6)]
    # Masse colossale
    A = [limb([(0, 0, -42), (0, 0, 64)], [3.4, 3.8], "wood", 14, 34, .5), place(band(4, -41, 6, 1.8, "gold", seg=20), (0, 0, 0)), band(4.2, 40, 7, 1.8, "gold", seg=20)]
    hd = block(32, 58, 36, 41, M["stone"], 13, 1.5)
    A += [place(hd, (0, 0, 50)), place(block(35, 12, 39, 42, M["gold"], 9, .8), (0, 0, 48.5))]
    for s in (-1, 1):
        A += [place(lathe([(.01, 0), (11, 0), (12.4, 2), (9, 4.4), (.01, 5)], 8, M["gold"], smooth=False), (0, s * 28, 68), (-90 * s, 0, 0)), place(lathe([(.01, 0), (7, 0), (.01, 7)], 6, M["teal"], smooth=False), (0, s * 32, 68), (-90 * s, 0, 0))]
        for t in (-1, 1):
            A.append(tube([(s * 16.6, t * 12, 59), (s * 17.2, t * 18, 68), (s * 16.6, t * 12, 77)], [1.3, 1.6, 1.3], 7, M["teal"]))
        A.append(horn([(0, s * 8, 84), (0, s * 12, 93), (0, s * 11, 104)], 4.4, .5, "gold", 14, 8))
    o += [to_hand(q, -1) for q in A]
    done(o, 3)


# ------------------------------------------------------------------ 4 : Vesper, assassin
def h4():
    rig("Manny")
    mats(violet=((.150, .045, .260), dict(cloth=1)), night=((.050, .040, .080), dict(cloth=1)), glow=((.620, .160, 1.0), dict(glow=1)), purple=((.300, .070, .480), dict(cloth=1)))
    o = body("night", "night", "dleather", False, .88)
    # Plastron de cuir a lamelles
    o.append(tag(sculpt([blob((0, -1.8, 127), (18, 12.6, 14)), blob((7, -7.6, 130), (9, 7.4, 8)), blob((-7, -7.6, 130), (9, 7.4, 8))], "dleather", 1.2, 4, 3600), "chest"))
    for q in range(4):
        o.append(tag(place(lathe([(12.6 + q * .7, 0), (14.2 + q * .8, .8), (14.6 + q * .8, 5.4), (12.8 + q * .8, 6.4)], 36, M["dleather" if q % 2 else "night"], squash=.74, cap=False), (0, -2.2, 100 + q * 4.5)), "belly"))
    for s in (-1, 1):
        o.append(tag(limb([(s * 15, -5, 141), (s * 5, -14.8, 130), (s * -5, -13.6, 117), (s * -13, -7, 106)], [1.6] * 4, "leather", 10, 30), "auto"))
        for q in range(3):
            p = np.array([s * (9 - q * 5), -13.6 - q * .9, 134.4 - q * 5.4])
            o.append(tag(tube([p, p + (s * 1.6, -1.2, -4), p + (s * 2.6, -1.2, -10)], [1.4, 1.2, .2], 6, M["steel"]), "chest"))
    o += [tag(place(lathe([(6.8, 0), (8.2, .8), (8.2, 2), (6.8, 2.6)], 6, M["silver"], smooth=False, cap=False), (0, -15.4, 127), (90, 0, 0), (.8, 1, .8)), "chest"), tag(tdm((0, -16.6, 127), 3.8, 4.4, "glow", 2), "chest")]
    # Visage d'ombre, masque et yeux
    o += [tag(blob((0, -1, 170), (12, 12, 13), "void", sub=4), "head"), tag(displace(sculpt([blob((0, -5.8, 162.6), (9.4, 8.6, 8.2)), blob((0, -12.2, 163.6), (3.2, 3.8, 4.6))], "night", 1.0, 3, 1400), lambda P: .35 * np.cos(P[:, 2] * 2.2)), "head")]
    for s in (-1, 1):
        o.append(tag(blob((s * 5.0, -12.2, 172), (3.7, 1.5, 1.25), "glow", (0, s * -20, s * 22), 3), "head"))
    o.append(hood("violet", "purple", 1.13, 12))
    o.append(tag(displace(lathe([(21, 141), (22, 146.5), (18.5, 152), (13.6, 156)], 48, M["violet"], squash=.88, cap=False), lambda P: 1.1 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 8)), "chest"))
    # Echarpe qui flotte
    sc = displace(limb([(-13, -9, 152), (0, -16.4, 149), (13, -9, 152), (13, 8, 154), (0, 14, 154), (-13, 8, 154), (-13, -8, 152)], [4.4, 5.0, 4.4, 4.2, 4.4, 4.2, 4.4], "purple", 16, 70), lambda P: .7 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 14 + P[:, 2]))
    o.append(tag(sc, "neck"))
    for x, bot, w, sd in ((-7, 58, 7.5, 2), (8, 70, 6.5, 6)):
        n, m = 22, 9
        G = [[(x * (1 + .9 * i / (n - 1)) + (k / (m - 1) * 2 - 1) * w * (1 - .35 * i / (n - 1)), 15 + 26 * (i / (n - 1)) ** 1.1 + 2.0 * math.sin(i * .55 + sd + k * .3), 152 + (bot - 152) * i / (n - 1) + (6 * math.sin(k * 2.2 + sd) if i == n - 1 else 0)) for k in range(m)] for i in range(n)]
        o.append(tag(cloth(G, "purple", "silver", (1, 0, 0)), "cape", lambda P, b=bot: np.clip((152 - P[:, 2]) / (152 - b), 0, 1) ** 1.2))
    # Basques dechirees
    o.append(skirt([(13.8, 101), (17.5, 88), (22, 66), (26, 44)], 8, .10, "violet", "purple", .84, seed=3, tear=15, rows=1, gap=2.0, wave=.5))
    o.append(panel("night", "purple", -13.4, 97, 58, 6.4, 5, 3, 1, 6))
    o += [tag(place(band(14.8, 95, 6, 1.8, "leather", .78), (0, -1.8, 0)), "pelvis"), tag(tdm((0, -14.6, 98), 4.4, 4.0, "silver", 2.6), "pelvis"), tag(limb([(-15, -6, 97), (-6, -14.4, 90), (6, -14.6, 87), (15.5, -5, 92)], [1.4] * 4, "leather", 10, 26), "pelvis")]
    for s, k in SIDES:
        o += boot(s, "dleather", "silver", 38, 7.4, .95)
        o += bracer(s, "dleather", "silver", 6.0, 4.8, 1.25, .16, .92, "steel")
        o += fist(s, "dleather", .98)
        o += pauldron(s, "dsteel", "silver", 11.6, 3, ((-3, 12), (3, 17)), "steel")
        t, b = np.array(j("thigh", s)), np.array(j("calf", s))
        c = t * .55 + b * .45
        o += [tag(tube([c + (0, 0, q) for q in (-2.4, -1.4, 1.4, 2.4)], [8.4, 9.6, 9.6, 8.4], 22, M["leather"]), "thigh_" + k), tag(place(blob((0, 0, 0), (5.6, 4.4, 6.4), "dsteel", sub=3), b + (0, -4.6, 0)), "calf_" + k)]
        # Dague courbe
        V, F = [], []
        n = 16
        for i in range(n):
            u = i / (n - 1)
            z, y = 10 + 54 * u, -13 * u ** 2.2 + 3.5 * math.sin(u * math.pi)
            w, h = 5.4 * (1 - u ** 2.4) + .1, 1.4 * (1 - u ** 3) + .05
            V += [(h, y, z), (0, y + w, z), (-h, y, z), (0, y - w * .8, z)]
        for i in range(n - 1):
            F += [(i * 4 + q, i * 4 + (q + 1) % 4, i * 4 + 4 + (q + 1) % 4, i * 4 + 4 + q) for q in range(4)]
        F += [(3, 2, 1, 0), tuple(range(4 * n - 4, 4 * n))]
        D = [mesh("lame", V, F, M["steel"], False), limb([(0, 0, -9), (0, 0, 8)], [1.8, 1.9], "leather", 12, 12), blob((0, 0, -11), (2.7, 2.7, 3.0), "silver", sub=2), limb([(0, -10, 13), (0, -5, 8.6), (0, 5, 8.6), (0, 10, 13)], [.5, 1.9, 1.9, .5], "silver", 10, 20)]
        E = [(0, 5.4 * (1 - u ** 2.4) - 13 * u ** 2.2 + 3.5 * math.sin(u * math.pi) + .1, 10 + 54 * u) for u in np.linspace(.03, .97, 20)]
        D.append(tube(E, np.linspace(.75, .25, 20), 7, M["glow"]))
        for x in (-1, 1):
            D.append(tube([(x * 1.35, 1.0, 17), (x * 1.45, 2.0, 26), (x * 1.3, 1.6, 35)], [.4, .75, .3], 7, M["glow"]))
        o += [to_hand(q, s) for q in D]
    done(o, 4)


# ------------------------------------------------------------------ 5 : Elwen, veilleuse de lune
def h5():
    rig("Quinn")
    mats(silk=((.560, .600, .740), dict(cloth=1)), blue=((.055, .110, .400), dict(cloth=1)), hair=((.720, .740, .830), dict(rough=.55, streak=(1, 1, .3), edge=.4, lo=.55, hi=1.3, cavity=.7)), moon=((.340, .680, 1.0), dict(glow=1)))
    o = body("silk", "silk", "silk", True)
    o += visage("iris", "hair", 11)
    # Longue chevelure
    r = np.random.default_rng(8)
    for q in range(44):
        a = -math.pi * .16 + (math.pi * 1.32) * (q % 22) / 21
        c, s = math.cos(a), math.sin(a)
        lay = q // 22
        L = (r.uniform(88, 104) if s > .25 else r.uniform(112, 128)) + lay * 8
        w = .45 * math.sin(q * 1.7)
        o.append(scale_head(tube(spline([(c * 1.5, -3 + s * 1.5, 184.4 - lay), (c * 8.4, s * 8 + .5, 181 - lay), (c * (12.0 - lay), s * 12.6 + 1, 169), (c * (12.6 - lay) + w * 2, s * 12.4 + 3, 155), (c * (13 + 2 * w), 10 + s * 7 + w * 3, (155 + L) / 2 - 2), (c * (12 + 4 * w), 15 + s * 6, L)], 30), np.interp(np.linspace(0, 1, 30), [0, .15, .6, 1], [1.4, 2.8, 3.0, .3]) * r.uniform(.9, 1.15), 9, M["hair"]), 1.10, "hair", lambda P: .5 * np.clip((150 - P[:, 2]) / 60, 0, 1)))
    for s, _ in SIDES:
        o.append(scale_head(limb([(s * .8, -8.6, 183.4), (s * 6.6, -11.4, 178.6), (s * 10.4, -8.6, 170), (s * 10.6, -8.8, 158), (s * 8.6, -11.5, 145), (s * 9.4, -12.5, 134)], [1.6, 3.0, 2.9, 2.5, 2.0, .3], "hair", 12, 34), 1.10, "hair", .12))
    o.append(scale_head(limb([(-7, -6, 181.4), (0, -8, 184), (7, -6, 181.4)], [3.4, 3.4, 3.4], "hair", 12, 14)))
    # Diademe au croissant
    o.append(scale_head(limb([(-10.8, -4, 175.6), (-6.6, -11.4, 176), (0, -13.6, 174.6), (6.6, -11.4, 176), (10.8, -4, 175.6)], [.8, 1.0, 1.2, 1.0, .8], "silver", 10, 30)))

    def crescent(c, R, w, mat, d=1.6, n=30):
        P = [(c[0] + math.sin(a) * R, c[1], c[2] - math.cos(a) * R) for a in np.linspace(-2.45, 2.45, n)]
        t = tube(P, [max(.15, w * math.cos(a / 2.45 * math.pi / 2) ** .8) for a in np.linspace(-2.45, 2.45, n)], 12, M[mat])
        Z = getV(t)
        Z[:, 1] = c[1] + (Z[:, 1] - c[1]) * d / 2
        setV(t, Z)
        return t
    o += [scale_head(crescent((0, -14.0, 180.6), 3.8, 1.5, "silver")), scale_head(blob((0, -14.2, 180.4), 1.7, "moon", sub=2))]
    # Corsage et etole
    o.append(tag(sculpt([blob((0, -2.4, 111), (11.4, 8.8, 13)), blob((0, -1.6, 125), (14.2, 10.6, 9)), blob((6.0, -8.8, 127.5), (6.8, 6.2, 6.0)), blob((-6.0, -8.8, 127.5), (6.8, 6.2, 6.0))], "blue", 1.1, 4, 3600), "auto"))
    o += [limb([(-13.5, -6, 134), (-6.4, -15.4, 132), (0, -13.4, 129), (6.4, -15.4, 132), (13.5, -6, 134)], [.8, 1.1, 1.3, 1.1, .8], "silver", 10, 32), limb([(-10.6, -6.5, 109), (0, -12.4, 104.5), (10.6, -6.5, 109)], [.7, 1.0, .7], "silver", 10, 20), tag(crescent((0, -16.6, 126), 4.4, 1.5, "silver"), "chest"), tag(blob((0, -16.4, 126), 2.1, "moon", sub=2), "chest")]
    o.append(tag(displace(lathe([(20.5, 137), (21, 142), (17, 149), (11.5, 153.5)], 48, M["blue"], squash=.84, cap=False), lambda P: .9 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 10)), "chest"))
    o.append(tag(displace(place(band(20.4, 135.6, 2.8, 1.3, "silver", .84, 48), (0, 0, 0)), lambda P: .9 * np.cos(np.arctan2(P[:, 1], P[:, 0]) * 10)), "chest"))
    # Grande robe a deux jupes
    o.append(skirt([(12.2, 103), (17.5, 90), (24, 64), (31, 34), (37, 5)], 12, .085, "silk", "silver", .88, seed=1, rows=2))
    o.append(skirt([(12.8, 104), (18.6, 90), (25.4, 64), (31.5, 40), (35.5, 22)], 10, .075, "blue", "silver", .88, seed=4, rows=2, gap=1.7, tear=4))
    o.append(panel("silk", "silver", -13.2, 101, 20, 5.0, 9.2, 13, 3))
    for q in range(4):
        o.append(tag(blob((0, -17.4 - q * 3.1, 84 - q * 16), (1.9 - q * .1, 1.1, 2.7), "moon", sub=2), "skirt", .12 * q))
    o += [tag(place(band(13.2, 97, 5.6, 1.7, "silver", .80), (0, -1.8, 0)), "pelvis"), tag(crescent((0, -14.6, 100), 4.4, 1.5, "silver"), "pelvis"), tag(blob((0, -14.4, 99.8), 2.0, "moon", sub=2), "pelvis")]
    for s, k in SIDES:
        o += boot(s, "blue", "silver", 26, 6.6, .86)
        o += fist(s, "skin", .88)
        a, b, c = (np.array(j(q, s)) for q in ("upperarm", "lowerarm", "hand"))
        d = (c - b) / np.linalg.norm(c - b)
        o.append(tag(limb([a * .25 + b * .75, b, b * .55 + c * .45, b * .15 + c * .85, c + d], [5.6, 6.2, 8.0, 11.6, 14.0], "silk", 28, 24), "lowerarm_" + k))
        o.append(tag(limb([a * .3 + b * .7, b, b * .6 + c * .4], [6.2, 7.0, 8.8], "blue", 28, 16), "lowerarm_" + k))
        o.append(tag(tube([c + d * q for q in (-.8, .2, 1.6, 2.6)], [13.0, 15.0, 15.0, 13.2], 28, M["silver"]), "lowerarm_" + k))
        o += pauldron(s, "silver", "silver", 9.4, 2, None, "silver", 0)
        o.append(tag(blob(np.array(j("upperarm", s)) + (s * 5, -8.4, 7), (2.4, 1.6, 2.4), "moon", sub=2), "pad_" + k))
    o.append(cape("blue", "silver", 147, 10, 14, 36, 13, 50, 8, 3.6, 3, 7, (3, 1, 0)))
    # Baton de lune
    S = [limb([(0, 0, -80), (0, 0, 54)], [1.7, 2.2], "silver", 14, 40), tube([(0, 0, -90), (0, 0, -82), (0, 0, -76)], [.3, 2.8, 2.2], 12, M["blue"])]
    for z in (-14, 14, 36, 50):
        S.append(band(2.2, z, 3.2, 1.1, "blue" if z in (14, 36) else "silver", seg=20))
    cr = crescent((0, 0, 73), 17, 4.4, "silver", 1.7, 44)
    S += [place(cr, (0, 0, 0), (0, 0, 90)), blob((0, 0, 75), 6.6, "moon", sub=3), blob((0, 0, 54), (3.6, 3.6, 4.4), "blue", sub=3)]
    for q in range(3):
        a = q * 2.094
        S.append(tdm((math.cos(a) * 3, math.sin(a) * 11, 73 + math.cos(a) * 12), 1.6, 3.0, "moon", 1.4))
    o += [to_hand(q, -1) for q in S]
    done(o, 5)


if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        reset()
        globals()["h" + what]()
    log("FINI")
