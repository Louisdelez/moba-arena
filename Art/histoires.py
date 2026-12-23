"""Pieces uniques qui racontent le Bois Tordu : geants de pierre abattus, bataille oubliee, bete morte, offrandes, gibet.

Aucune n'est repetee a la chaine : chacune est posee une fois (deux au plus) par Scripts/build_world.py.
Lancer : blender -b --factory-startup -P Art/histoires.py -- geant | lame | bataille | carcasse | chariot | offrandes | gibet | arche
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import champion as K
import decor as D
import soldats as S
import units as U
from champions import *
from buildings import finish
from decor import flames, tronc
from soldats import ecu, heaume, poing

Q = U.M


def mats():
    U.mats()
    D.mats()
    Q["bone"] = paint("ossement", (.070, .052, .040), (.215, .175, .130), (.420, .365, .280), .05, .75, tint=.5, edge=1.3, cavity=.95, ao=14, bump=.45, moss=.25, bump_scale=.3)
    Q["cloth"] = paint("tissu", (.060, .014, .016), (.165, .036, .034), (.300, .090, .066), .05, .92, streak=(1, 1, .22), edge=.7, bump=.4, bump_scale=.7, cavity=.9, ao=12)
    Q["leather"] = paint("cuir", (.030, .016, .011), (.085, .046, .028), (.175, .105, .062), .06, .75, edge=1.4, bump=.4, bump_scale=.5, ao=10)
    Q["wax"] = paint("cire_os", (.180, .140, .095), (.390, .320, .225), (.620, .540, .400), .06, .55, edge=.8, cavity=.7, ao=6, bump=.3, bump_scale=.6)
    Q["eye"] = Q["void"]
    Q["wood"] = paint("bois", (.026, .017, .014), (.082, .055, .042), (.185, .132, .098), .05, .9, streak=(1, 1, .12), edge=1.2, ao=12, bump=.7, bump_scale=.4)


def total(o):
    return sum(sum(len(p.vertices) - 2 for p in q.data.polygons) for q in o)


def allege(o, cible):
    n = total(o)
    for q in o:
        if n > cible and len(q.data.polygons) > 260:
            apply_mod(q, "DECIMATE", ratio=cible / n)
    return o


def pose(o, loc=(0, 0, 0), r=(0, 0, 0), s=1.0):
    for q in o:
        place(q, loc, r, s)
    return o


def chaine(a, b, r=3.2, mat="rust", mou=0.0, casse=False):
    """Maillons alternes entre deux points, avec du mou."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    n = max(2, int(L * (1 + mou * .6) / (r * 2.5)))
    o = []
    for i in range(n):
        t = (i + .5) / n
        if casse and .55 < t < .68:
            continue
        p = a + (b - a) * t - np.array((0, 0, mou * L * 4 * t * (1 - t)))
        d = b - a - np.array((0, 0, mou * L * 4 * (1 - 2 * t)))
        d /= np.linalg.norm(d)
        u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        e = u if i % 2 else w
        q = np.linspace(0, 2 * PI, 13)
        o.append(tube([p + d * math.cos(z) * r * 1.6 + e * math.sin(z) * r * .85 for z in q], [r * .30] * 13, 6, Q[mat]))
    return o


def crane(c, s=1.0, r=(0, 0, 0), bete=False, seed=0):
    """Crane humain, ou de bete a museau long."""
    if bete:
        v = Vol((-14, -34, -14), (14, 16, 16), .55)
        v.add(ell((0, 4, 3), (8.5, 10.5, 8.0)))
        v.add(limb([(0, -4, 1), (0, -16, -2.5), (0, -28, -5.5)], [6.8, 5.0, 3.0]), 2.5)
        v.add(mir(limb([(9.0, 3, 1), (8.5, -5, 0), (4.5, -13, -1)], [1.6, 2.0, 1.2])), 1.4)
        v.add(mir(limb([(8, -2, 6.5), (4, -7, 6.4), (2, -14, 3)], [1.6, 1.8, .8])), 1.2)
        v.sub(mir(ell((6.4, -6.0, 3.2), (3.2, 3.6, 2.6))), .6)
        v.sub(mir(ell((1.7, -26.5, -3.2), (1.0, 3.4, 1.1))), .4)
        v.sub(mir(ell((9.0, 9, 2), (2.0, 4, 3))), .8)
        for i in range(8):
            y, k = -29 + i * 2.6, 1.25 if i == 1 else .62
            v.add(mir(limb([(2.2 + i * .48, y, -6.2 + i * .35), (2.4 + i * .5, y - .4, -9.2 * k - 1.6 + i * .3)], [1.0 * k, .22])), .3)
        S_ = v.onto(v.D, [(3, 6, 14), (1, 0, 14), (4, -6, 14), (2, -13, 12)], (0, 0, -1))
        v.sub(limb(S_, [.2, .5, .4, .1]), .25)
    else:
        v = Vol((-10, -13, -14), (10, 13, 12), .36)
        v.add(ell((0, 2, 3), (7.2, 9, 7.4)))
        v.add(ell((0, -4.6, -3.8), (5.0, 4.6, 5.0)), 2)
        v.add(mir(limb([(6.6, 0, -2), (5.6, -5.6, -2.7), (3.4, -7.6, -3.4)], [.9, 1.1, 1.0])), .8)
        v.add(mir(limb([(6.0, -6.0, 2.4), (2.4, -8.6, 2.2), (.6, -8.5, 1.2)], [.9, 1.0, .7])), 1)
        v.sub(mir(ell((3.0, -8.8, -.6), (2.2, 3.4, 1.9))), .5)
        v.sub(ell((0, -9.4, -4.0), (1.1, 2.2, 1.7)), .35)
        v.sub(mir(ell((6.6, -3.0, .2), (1.4, 3.2, 2.6))), .8)
        v.add(mir(limb([(5.6, 1, -5), (4.8, -3, -10.6), (1.2, -7.6, -12.0)], [1.0, 1.2, 1.2])), .5)
        for x in (-2.4, -1.2, 0, 1.2, 2.4):
            v.sub(limb([(x, -9.6, -6.2), (x, -9.0, -10.4)], [.16, .16]), .1)
        v.sub(limb([(-3.2, -8.6, -8.4), (0, -9.8, -8.5), (3.2, -8.6, -8.4)], [.2, .32, .2]), .15)
        S_ = v.onto(v.D, [(4, 4, 12), (2.5, 0, 12), (4.5, -4, 12), (3, -7, 9)], (0, 0, -1))
        v.sub(limb(S_, [.12, .3, .3, .1]), .2)
    o = v.mesh(v.D.astype(np.float32), Q["bone"], 2600 if bete else 1500)
    return place(o, c, r, s)


def bougie(c, r, h, seed, feu=True):
    g = np.random.default_rng(seed)
    o = [lathe([(.01, 0), (r * 1.7, 0), (r * 1.25, 1.2), (r, 3), (r * .96, h - 1), (r * 1.06, h), (r * .7, h - .9), (.01, h - 1.4)], 14, Q["wax"])]
    P = getV(o[0])
    setV(o[0], P + (fbm(P / 5 + seed, 3, seed) * .8)[:, None] * (1, 1, .5))
    for i in range(4):                                      # coulures
        a, l = g.uniform(0, 6.28), g.uniform(.3, .95) * h
        x, y = math.cos(a) * r * 1.02, math.sin(a) * r * 1.02
        o.append(tube([(x, y, h - .4), (x * 1.06, y * 1.06, h - l * .5), (x * 1.10, y * 1.10, h - l)], [r * .16, r * .20, r * .30], 7, Q["wax"]))
    if feu:
        t = np.linspace(0, 1, 9)
        o.append(tube(np.stack([np.sin(t * 3) * .5, 0 * t, h - .6 + t * r * 3.0], 1), np.sin(np.clip(t * .93 + .07, 0, 1) * PI) ** .8 * r * .62 * (1 - t * .45) + .04, 9, Q["fire"]))
    return pose(o, c)


def caillou(c, z, seed, mat="mid"):
    return place(rock(seed, (30 * z, 26 * z, 21 * z), 15, 3, .5, .9, .03, .05, Q[mat]), c, tuple(np.random.default_rng(seed).uniform(-40, 40, 3)))


def eboulis(n, R, seed, h=0.0, trou=.25, z=(.4, 1.5)):
    g = np.random.default_rng(seed)
    o = []
    for i in range(n):
        a, d = g.uniform(0, 6.28), R * math.sqrt(g.uniform(trou, 1))
        k = z[0] + (z[1] - z[0]) * g.random() ** 2.2
        o.append(caillou((math.cos(a) * d, math.sin(a) * d, h + k * 3), k, seed * 31 + i, ("st", "mid", "sd")[i % 3]))
    return o


def lierre(pts, r, seed, mat="root", n=40, wob=4.0):
    P = np.array(spline(pts, n))
    P += np.stack([fbm(np.stack([np.linspace(0, 5, n), np.full(n, k * 9.1 + seed), np.zeros(n)], 1), 3, seed + k) for k in range(3)], 1) * wob
    return tronc(P, np.linspace(r, r * .22, n), 1.2, seed, Q[mat])


def lame_(L, w, e, seed, casse=True, mat="iron"):
    """Lame ebrechee, pointe en bas (z=0) si entiere, section en losange."""
    g = np.random.default_rng(seed)
    n = 46
    t = np.linspace(0, 1, n)
    W = w * np.clip(t / .10, .04, 1) ** .7
    V, F = [], []
    for i in range(n):
        a, b = W[i] - max(0, g.normal(-.4, .6)) * w * .11, W[i] - max(0, g.normal(-.4, .6)) * w * .11
        z = t[i] * L
        V += [(-a, 0, z), (-w * .22, -e, z), (w * .22, -e, z), (b, 0, z), (w * .22, e, z), (-w * .22, e, z)]
        if i:
            for k in range(6):
                p, q = (i - 1) * 6 + k, (i - 1) * 6 + (k + 1) % 6
                F.append((p, q, q + 6, p + 6))
    F += [tuple(range(5, -1, -1)), tuple((n - 1) * 6 + k for k in range(6))]
    return mesh("lame", V, F, Q[mat], False)


def epee(L, w, seed, garde="gold", poignee="leather"):
    """Epee plantee, pointe vers le bas ; z=0 a la pointe."""
    o = [lame_(L, w, w * .22, seed)]
    o.append(tube(spline([(-w * 3.4, 0, L + w * 1.2), (-w * 1.5, 0, L + w * .3), (0, 0, L), (w * 1.5, 0, L + w * .3), (w * 3.4, 0, L + w * 1.2)], 18), [w * .30 + w * .22 * math.sin(i / 17 * PI) for i in range(18)], 8, Q[garde]))
    z = np.linspace(L, L + w * 5.2, 26)
    o.append(tube(np.stack([0 * z, 0 * z, z], 1), w * .36 + w * .07 * np.abs(np.sin(np.arange(26) * 1.2)), 10, Q[poignee]))
    o.append(U.blob((0, 0, L + w * 5.7), (w * .62, w * .62, w * .62), garde, sub=2))
    return o


def geant():
    """Tete de roi geant, tombee de sa statue : tempe arrachee, couronne tordue, racines, bougies posees par des pelerins."""
    reset()
    mats()
    K.oeil = lambda *a, **k: []
    Q["peau"] = Q["st"]
    v, T = K.tete_homme(beard=0, scar=True)
    cap, L = K.cheveux_arriere(v)
    T.append(K.meches(v, cap, L, "st", 9000))
    cap, L = K.barbe(v)
    T.append(K.meches(v, cap, L, "st", 7000, .14))
    T.append(K.meches(v, np.full(v.n, 9., np.float32), K.sourcils(v), "st", 1200, .14))
    for s in (1, -1):                                       # yeux de pierre, sans pupille
        T.append(U.blob(tuple(K.EYE + (s * 3.18, -5.30, 0)), (1.3, 1.3, 1.3), "st", sub=3))
    ng = np.array((.62, -.30, .72))
    ng /= np.linalg.norm(ng)
    for q in T:
        for n in [a.name for a in q.data.color_attributes]:
            q.data.color_attributes.remove(q.data.color_attributes[n])
        P = (getV(q) - K.EYE)
        d = P @ ng - 8.2 - fbm(P / 5 + 3, 4, 8) * 2.4        # la tempe gauche a eclate
        P = P - ng * np.maximum(d, 0)[:, None]
        nq = np.array((0, .25, -1.0))
        nq /= np.linalg.norm(nq)
        d = P @ nq - 13.5 - fbm(P / 6 + 9, 4, 5) * 2.6       # cou brise
        P = P - nq * np.maximum(d, 0)[:, None]
        P += getN(q) * (fbm(P / 1.9, 4, 3) * .16)[:, None]
        setV(q, P)
    # Couronne de bronze, tordue, trois fleurons manquants
    a = np.linspace(0, 2 * PI, 61)
    R = np.stack([np.cos(a) * 8.6, 1.4 + np.sin(a) * 10.4, 7.0 + .5 * np.sin(a * 2)], 1)
    ok = R @ ng < 8.4
    k0 = int(np.argmax(~ok))
    arc = np.roll(R[:-1], -k0, 0)
    arc = arc[np.roll(ok[:-1], -k0)]
    T.append(tube(arc, [.75] * len(arc), 8, Q["bronze"]))
    T.append(tube(arc + (0, 0, 1.7), [.42] * len(arc), 6, Q["bronze"]))
    for i in range(0, 15):
        p = arc[min(len(arc) - 1, int((i + .5) / 15 * len(arc)))]
        if i in (4, 9, 10):
            continue
        h = 6.4 if i % 2 == 0 else 3.6
        o_ = p - (0, 1.4, 0)
        o_ = np.array((o_[0], o_[1], 0)) / (np.linalg.norm(o_[:2]) + 1e-6)
        bend = o_ * (1.2 if i != 6 else 5.0)
        T.append(tube(spline([p + (0, 0, .4), p + (0, 0, h * .5) + bend * .3, p + (0, 0, h if i != 6 else h * .5) + bend], 9), np.linspace(.75, .08, 9), 5, Q["bronze"], smooth=False))
    allege(T, 64000)
    pose(T, (0, 0, 78), (-24, 17, 0), 12.5)
    o = T
    o += [lierre([(-150, 40, -20), (-122, -20, 90), (-60, -96, 150), (20, -130, 130), (92, -120, 40), (120, -110, -20)], 11, 3, n=60), lierre([(-60, 150, -20), (-40, 120, 150), (10, 40, 236), (60, -40, 214), (118, -30, 90), (140, 10, -20)], 9, 5, n=60), lierre([(-30, 160, -10), (-96, 80, 120), (-110, -10, 60), (-128, -70, -16)], 7, 8)]
    o += eboulis(26, 190, 4, -4, .45)
    g = np.random.default_rng(3)
    for i in range(16):                                      # bougies au pied du visage
        q = g.uniform(-2.3, -.7)
        d = g.uniform(150, 196)
        o += bougie((math.cos(q) * d, math.sin(q) * d, -2), g.uniform(2.6, 4.6), g.uniform(9, 32), i)
    o += [crane((-52, -178, 6), 1.15, (0, 8, 24)), crane((74, -170, 5), 1.05, (12, 0, -30))]
    finish(o, "SM_Geant", 2048, -14, (0, 0, 80), 900, az=-60, el=28, touche=3.0)


def lame():
    """Epee de geant fichee en terre ; le poing de pierre arrache a la statue la serre encore."""
    reset()
    mats()
    b = epee(300, 27, 5, "bronze", "leather")
    for i in range(7):                                       # sillon grave de runes
        b += [tube([(x, -6.6, z) for x, z in q], [1.0] * len(q), 5, Q["glow" if i in (2, 3, 5) else "void"]) for q in ([(-6, 90 + i * 26), (0, 102 + i * 26), (6, 90 + i * 26)] if i % 2 else [(0, 88 + i * 26), (0, 106 + i * 26)], [(-5, 97 + i * 26), (5, 97 + i * 26)])]
    n = len(b)
    f = [poing("st", (0, 0, 0), 1, "sd")]
    P = getV(f[0])
    P -= P.mean(0)
    setV(f[0], P * 6.6)
    f = [place(f[0], (0, 4, 372), (0, 0, 0))]
    ab = U.limb([(0, 40, 372), (0, 120, 400), (6, 190, 452)], [44, 50, 60], "st", 26, 34, 2.0, 4)      # avant-bras a plates
    PP = getV(ab)
    d = PP[:, 1] - 176 - fbm(PP / 30, 4, 6) * 34
    PP[:, 1] -= np.maximum(d, 0)
    setV(ab, PP)
    f.append(ab)
    for t, w in ((.18, 1.18), (.45, 1.14), (.74, 1.12)):
        q = np.linspace(0, 2 * PI, 30)
        y = 40 + 150 * t
        z = 372 + 62 * t ** 1.4
        r = (44 + 14 * t) * w
        f.append(tube([(math.cos(a) * r, y + 6 * math.sin(a), z + math.sin(a) * r) for a in q], [6.5] * 30, 7, Q["sd"]))
    b += f
    pose(b, (0, 0, -52), (8, 13, 24))
    o = b + [lierre([(40, 40, -20), (30, -22, 60), (-22, -10, 130), (10, 24, 190), (34, -8, 250), (0, -14, 300)], 9, 11, n=60, wob=7), lierre([(-50, -20, -20), (-20, 18, 70), (36, 6, 150), (30, -20, 215)], 6, 14, n=50, wob=6)]
    o += eboulis(24, 118, 9, -5, .10, (.5, 1.9))
    o += chaine((58, 40, 372), (108, -30, 6), 6.5, "rust", .16)
    finish(o, "SM_Lame", 2048, -14, (0, 60, 190), 1100, az=-50, el=22, touche=2.6)


def bataille():
    """Derniers debout : trois epees, une lance a l'etendard dechire, un heaume sur une garde, un bouclier fendu, des fleches."""
    reset()
    mats()
    g = np.random.default_rng(8)
    o = []
    for i, (x, y, L, w, r) in enumerate(((0, 0, 92, 5.4, (7, -12, 20)), (52, 30, 78, 4.6, (-14, 17, -40)), (-58, 24, 86, 4.8, (18, 10, 70)))):
        o += pose(epee(L, w, i + 2, ("bronze", "iron", "rust")[i]), (x, y, -20), r)
    h = allege(heaume("iron", "bronze", "cloth", 4), 9000)
    pose(h, (0, 0, -170))
    o += pose(h, (-13, -4, 92), (10, 24, -18))
    e = allege(ecu((0, 0, 0), 0), 6000)
    o += pose(e, (34, -36, 22), (-52, 12, 28), 1.35)
    # Lance et etendard en lambeaux
    b = [U.limb([(0, 0, -20), (3, 0, 90), (-2, 0, 190), (0, 0, 262)], [2.8, 2.6, 2.4, 2.0], "wood", 9, 40, .7), lame_(46, 6.5, 1.6, 9)]
    place(b[1], (0, 0, 262 + 44), (180, 0, 0))
    b.append(U.limb([(-6, -3, 236), (40, -4, 240), (74, -3, 234)], [2.0, 1.9, 1.6], "wood", 8, 16, .5))
    nu, nv = 26, 40
    V, F = [], []
    bas = .62 + .30 * np.abs(np.sin(np.linspace(0, 9, nu + 1))) + g.uniform(-.16, .12, nu + 1)
    for j_ in range(nv + 1):
        for i in range(nu + 1):
            u, t = i / nu, j_ / nv * bas[i]
            x = 2 + 68 * u
            V.append((x + 9 * t * math.sin(t * 5) - 12 * t * t, -4 + 8 * math.sin(u * 8 + t * 3) * (.2 + t) + 26 * t * t, 236 - 116 * t))
    trous = [(.30, .46, .10), (.68, .34, .08), (.52, .72, .12), (.12, .66, .06)]
    for j_ in range(nv):
        for i in range(nu):
            u, t = (i + .5) / nu, (j_ + .5) / nv
            if any(((u - a) / c) ** 2 + ((t - b_) / c / .8) ** 2 < 1 + .5 * math.sin(math.atan2(t - b_, u - a) * 5) for a, b_, c in trous):
                continue
            q = j_ * (nu + 1) + i
            F.append((q, q + 1, q + nu + 2, q + nu + 1))
    dr = mesh("etendard", V, F, Q["cloth"])
    apply_mod(dr, "SOLIDIFY", thickness=.9, offset=0)
    b.append(dr)
    o += pose(b, (-20, 52, 0), (6, -9, -24))
    for i in range(7):                                       # fleches
        x, y = g.uniform(-90, 90), g.uniform(-60, 60)
        r = (g.uniform(-38, 38), g.uniform(-38, 38), 0)
        f = [U.limb([(0, 0, -6), (0, 0, 46)], [.8, .8], "wood", 6, 6)]
        for k in range(3):
            m = mesh("plume", [(0, 0, 34), (4.2, 0, 38), (4.2, 0, 46), (0, 0, 44)], [(0, 1, 2, 3)], Q["cloth"], False)
            apply_mod(m, "SOLIDIFY", thickness=.35, offset=0)
            f.append(place(m, (0, 0, 0), (0, 0, k * 120)))
        o += pose(f, (x, y, 0), r)
    o += [crane((62, -30, 6), 1.1, (20, -14, 40)), U.limb([(-80, -36, 2), (-58, -40, 4), (-36, -52, 2)], [2.6, 1.7, 2.8], "bone", 9, 12), U.limb([(84, 4, 2), (72, 22, 3), (66, 44, 1)], [2.4, 1.6, 2.6], "bone", 9, 12)]
    o += eboulis(15, 112, 21, -4, .15, (.3, 1.0))
    finish(o, "SM_Bataille", 2048, -14, (0, 0, 100), 700, az=-65, el=22, touche=1.8)


def carcasse():
    """Squelette d'une bete enorme que la foret avale : cotes dressees, crane cornu, fils d'araignee."""
    reset()
    mats()
    g = np.random.default_rng(6)
    o = []
    x = np.linspace(-250, 190, 60)
    sp = lambda q: np.array((q, 14 * math.sin(q / 90), 118 - ((q + 20) / 200) ** 2 * 74 + 4 * math.sin(q / 31)))
    for i in range(21):                                      # vertebres
        q = -250 + i * 22
        p = sp(q)
        s = 1.25 - abs(q + 20) / 300
        o.append(place(rock(40 + i, (24 * s, 30 * s, 26 * s), 12, 3, .6, .95, .05, .04, Q["bone"]), tuple(p), (0, -20 * (q + 20) / 200, 0)))
        o.append(U.horn([tuple(p + (0, 0, 8 * s)), tuple(p + (-5, 0, 26 * s)), tuple(p + (-14, g.normal() * 3, 42 * s))], 5.5 * s, 1.4, "bone", 9, 7))
    for i in range(9):                                       # cotes
        q = -170 + i * 38
        p = sp(q)
        R = 104 - abs(i - 4) * 9
        for s in (1, -1):
            k = 1.0 if (i, s) not in ((2, 1), (6, -1), (7, 1)) else g.uniform(.40, .55)
            t = np.linspace(0, 1, 26) * k
            a = t * 2.75
            pts = np.stack([p[0] + 26 * t - 10 * t * t, p[1] + s * np.sin(a) * R * (1 - .10 * t), p[2] - 4 - (1 - np.cos(a)) * (p[2] + 26) * .5], 1)
            r = (8.6 - 3.0 * t) * (1 + .12 * np.sin(t * 9))
            if k == 1:
                r = r * np.clip((1 - t) / .1, .15, 1)
            c = tube(pts, r, 9, Q["bone"])
            P = getV(c)
            setV(c, P + getN(c) * (fbm(P / 12, 3, i) * 1.6)[:, None])
            o.append(c)
    cr = crane((0, 0, 0), 5.0, (0, 0, 0), True)
    cn = []
    for s in (1, -1):
        L = [(s * 34, 18, 34), (s * 88, 26, 62), (s * 124, -8, 96), (s * 118, -58, 118), (s * 92, -88, 108)]
        cn.append(U.horn(L if s > 0 else L[:3], 15, 1.2 if s > 0 else 9.0, "bone", 40, 12))
    o += pose([cr] + cn, (262, 26, 40), (6, 10, 74))
    o += [lierre([(-240, 90, -14), (-150, 60, 70), (-60, 10, 138), (30, -40, 96), (110, -96, -14)], 11, 31, n=70, wob=10), lierre([(-120, -120, -14), (-70, -70, 90), (20, 0, 134), (96, 70, 60), (120, 110, -14)], 8, 33, n=60, wob=9)]
    for i in range(34):                                      # toiles entre les cotes
        a = o[42 + int(g.integers(0, 16))]
        b = o[42 + int(g.integers(0, 16))]
        A, C = getV(a), getV(b)
        p, q = A[g.integers(len(A))], C[g.integers(len(C))]
        if 20 < np.linalg.norm(p - q) < 130 and min(p[2], q[2]) > 10:
            t = np.linspace(0, 1, 9)[:, None]
            o.append(tube(p + (q - p) * t - (0, 0, 1) * (4 * t * (1 - t)) * 7, [.7] * 9, 4, Q["wax"]))
    o += eboulis(16, 210, 17, -5, .3, (.4, 1.5))
    finish(o, "SM_Carcasse", 2048, -14, (20, 0, 60), 1000, az=-60, el=30, touche=2.6)


def roue(R, casse, seed):
    """Roue cerclee de fer ; casse : numeros des rayons brises."""
    q = np.linspace(0, 2 * PI, 61)
    o = [tube([(math.cos(a) * R, 0, math.sin(a) * R) for a in q], [R * .085] * 61, 6, Q["wood"], smooth=False)]
    o.append(tube([(math.cos(a) * R * 1.075, 0, math.sin(a) * R * 1.075) for a in q[:52]], [R * .045] * 52, 5, Q["rust"], smooth=False))
    o.append(place(lathe([(.01, -R * .22), (R * .13, -R * .22), (R * .19, -R * .08), (R * .19, R * .08), (R * .13, R * .22), (.01, R * .22)], 14, Q["wood"]), (0, 0, 0), (90, 0, 0)))
    for i in range(10):
        a = i * 2 * PI / 10 + .1
        k = .98 if i not in casse else .45 + .1 * (i % 3)
        o.append(tube([(math.cos(a) * R * t, 0, math.sin(a) * R * t) for t in (.12, k * .6, k)], [R * .055, R * .05, R * (.05 if k > .9 else .012)], 6, Q["wood"], smooth=False))
    return o


def planche(L, w, e, seed, casse=False):
    o = block(L, w, e, seed, Q["wood"], 7, .7)
    P = getV(o)
    g = np.random.default_rng(seed)
    P[:, 2] += (P[:, 0] / L) ** 2 * g.uniform(-9, 9)
    if casse:                                                # bout en echardes
        d = P[:, 0] - L * (.22 + .22 * np.sin(P[:, 1] * 2.2 + seed) * np.sin(P[:, 1] * .9 + 1))
        P[:, 0] -= np.maximum(d, 0) * .9
    setV(o, P)
    return o


def chariot():
    """Chariot de guerre renverse : roue brisee, ridelles arrachees, tonneau eventre, bache dechiree, coffre pille."""
    reset()
    mats()
    g = np.random.default_rng(4)
    o = pose(roue(48, (2, 5, 6), 1), (-46, -62, 40), (12, 0, 6)) + pose(roue(48, (), 2), (64, -96, 4), (84, 10, 40))
    c = []
    for i in range(6):                                       # plancher
        if i != 3:
            c.append(place(planche(210, 21, 5, 10 + i, i in (1, 5)), (0, -55 + i * 22, 0)))
    for x in (-74, 10, 78):
        c.append(place(planche(136, 11, 9, 230 + int(x), False), (x, 0, -9), (0, 0, 90)))
    for i, y in enumerate((-62, 62)):                        # ridelles
        for x in (-96, -40, 20, 84):
            if (i, x) != (0, 20):
                c.append(U.limb([(x, y, -6), (x + g.normal() * 3, y + (4 if i else -4), 52 + g.uniform(-14, 10))], [4.2, 3.4], "wood", 7, 8, .5))
        c.append(place(planche(200, 13, 4, 50 + i, i == 0), (0, y + (4 if i else -4), 34), (90, 0, 0)))
    c.append(U.limb([(100, 0, -4), (190, 6, 2), (262, 4, -10)], [6, 5, 4.4], "wood", 9, 20, .8))
    q = np.linspace(0, 1, 22)                                # bache
    V, F = [], []
    for a in q:
        for b in q:
            z = 58 + 26 * math.sin(a * PI) - 30 * b ** 2 + 5 * math.sin(a * 14 + b * 5) - 62 * max(0, b - .62) ** 1.2
            V.append((-100 + 118 * a, -66 + 150 * b, z))
    for i in range(21):
        for j_ in range(21):
            u, w = (i + .5) / 21, (j_ + .5) / 21
            if (u - .35) ** 2 / .018 + (w - .42) ** 2 / .034 < 1 + .5 * math.sin(math.atan2(w - .42, u - .35) * 5) or (u > .82 and w < .30 + .2 * math.sin(j_ * 1.7)) or w > .86 + .12 * math.sin(i * 1.9):
                continue
            F.append((i * 22 + j_, (i + 1) * 22 + j_, (i + 1) * 22 + j_ + 1, i * 22 + j_ + 1))
    ba = mesh("bache", V, F, Q["cloth"])
    apply_mod(ba, "SOLIDIFY", thickness=1.2, offset=0)
    c.append(ba)
    o += pose(c, (0, 0, 44), (-19, 11, 4))
    t = []                                                   # tonneau eventre
    for i in range(14):
        if i in (3, 4, 9):
            continue
        a = i * 2 * PI / 14
        z = np.linspace(-34, 34, 9)
        r = 22 + 5.5 * (1 - (z / 34) ** 2)
        s = tube(np.stack([np.cos(a) * r, np.sin(a) * r, z], 1), [4.9] * 9, 5, Q["wood"], smooth=False)
        t.append(s)
    for z in (-24, 0, 24):
        a = np.linspace(.4, 2 * PI - .1, 30)
        t.append(tube(np.stack([np.cos(a) * 31, np.sin(a) * 31, 0 * a + z], 1), [1.9] * 30, 5, Q["rust"], smooth=False))
    o += pose(t, (122, 26, 20), (82, 0, 52))
    k = [place(block(52, 34, 26, 70, Q["wood"], 8, .9), (0, 0, 0)), place(block(56, 38, 6, 71, Q["wood"], 7, .8), (0, 22, 34), (-68, 0, 0))]
    for x in (-20, 20):
        k.append(place(block(5, 37, 28, 72 + x, Q["rust"], 5, .5), (x, 0, -.5)))
    k.append(place(block(42, 24, 6, 75, Q["void"], 4, .3), (0, 0, 23)))
    for i in range(16):
        k.append(place(lathe([(.01, 0), (3.2, 0), (3.2, .9), (.01, .9)], 10, Q["gold"], smooth=False), (g.uniform(-30, 30), g.uniform(-34, -14) if i > 6 else g.uniform(-9, 9), g.uniform(0, 1) if i > 6 else 28), tuple(g.uniform(-16, 16, 3))))
    o += pose(k, (-118, -34, -2), (0, 0, -32))
    for i in range(5):
        o.append(place(planche(g.uniform(50, 100), 14, 4, 90 + i, True), (g.uniform(-120, 130), g.uniform(-126, -80), 0), (g.uniform(-8, 8), g.uniform(-8, 8), g.uniform(0, 180))))
    o += eboulis(9, 150, 23, -4, .4, (.3, .9))
    finish(o, "SM_Chariot", 2048, -14, (0, 0, 40), 800, az=-65, el=30, touche=1.9)


def offrandes():
    """Autel de fortune : pierre levee gravee d'un oeil, bougies fondues, cranes, bols, talismans pendus a une branche."""
    reset()
    mats()
    g = np.random.default_rng(12)
    st = block(56, 24, 128, 3, Q["st"], 14, 1.7)
    P = getV(st)
    P[:, 0] *= 1 - .24 * (P[:, 2] / 128) ** 2 + .10 * fbm(P / 40, 3, 4)
    setV(st, P)
    e = []
    q = np.linspace(0, 2 * PI, 41)
    for s, m in ((1.0, "void"), (.52, "green")):             # oeil grave
        e.append(tube([(math.cos(a) * 17 * s, -13.6, 80 + math.sin(a) * (9.5 if s == 1 else 17) * s * (1 - .25 * abs(math.cos(a)) * (s == 1))) for a in q], [1.5 if s == 1 else 1.0] * 41, 6, Q[m]))
    e.append(U.blob((0, -13.4, 80), (3.2, 1.6, 6.8), "green", sub=2))
    for i in range(7):
        a = PI * (i + .5) / 7
        e.append(tube([(math.cos(a) * 21, -13.4, 80 + math.sin(a) * 15), (math.cos(a) * 28, -13.0, 80 + math.sin(a) * 23)], [1.3, .7], 5, Q["void"]))
    o = pose([st] + e, (6, 22, -10), (-7, 5, 8))
    o += [place(block(118, 66, 15, 5, Q["mid"], 10, 1.9), (0, -10, -6), (3, -2, 6)), place(block(70, 40, 12, 6, Q["sd"], 9, 1.9), (-12, -30, 6), (-3, 3, -11))]
    for i in range(24):
        x, y = g.uniform(-62, 62), g.uniform(-58, 4)
        z = 17 if abs(x + 12) < 30 and abs(y + 30) < 17 else (8 if abs(x) < 54 and -40 < y < 20 else -2)
        o += bougie((x, y, z), g.uniform(2.4, 4.4), g.uniform(7, 30), i, i % 6 != 5)
    o += [crane((-26, -30, 26), 1.05, (0, 0, 14)), crane((-6, -34, 25), .95, (8, 0, -22)), crane((-17, -30, 42), .9, (0, 6, -4)), crane((56, -30, 8), 1.0, (0, 30, 60))]
    for x, y, r in ((34, -40, 10), (18, -56, 8)):
        o.append(place(lathe([(.01, 0), (r * .5, 0), (r * .8, 3), (r, 7), (r * .9, 7), (r * .7, 3.6), (.01, 2.6)], 18, Q["bronze"]), (x, y, 7 if x > 30 else -1), (6, 4, 0)))
    b = [tronc(np.array(spline([(-70, 22, -20), (-66, 24, 60), (-52, 16, 132), (-10, 2, 168), (42, -8, 156)], 44)), np.linspace(8, 1.8, 44), 1.2, 7, Q["wood"])]
    for i, (x, z, l) in enumerate(((-34, 150, 34), (-12, 165, 52), (10, 163, 30), (28, 158, 44))):          # talismans
        y = 8 - i * 4.5
        b.append(U.limb([(x, y, z), (x + g.normal(), y, z - l)], [.7, .7], "leather", 5, 6))
        w = [crane((x, y, z - l - 6), .55, (0, 0, g.uniform(-40, 40)))] if i == 1 else [tube([(x + math.cos(a) * 7, y, z - l - 7 + math.sin(a) * 7) for a in np.linspace(0, 2 * PI, 21)], [.9] * 21, 5, Q["wood"])]
        if i != 1:
            w += [tube([(x + math.cos(a) * 7, y, z - l - 7 + math.sin(a) * 7), (x - math.cos(a) * 7, y, z - l - 7 - math.sin(a) * 7)], [.4, .4], 4, Q["cloth"]) for a in (.3, 1.4, 2.4)]
            for k in (-4, 0, 4):
                m = D.feather(20, 5, i * 7 + k, "cloth")
                w += [place(z_, (x + k, y, z - l - 13), (0, 0, 0)) for z_ in (m if isinstance(m, list) else [m])]
        b += w
    o += b + eboulis(10, 86, 27, -4, .5, (.3, .8))
    finish(o, "SM_Offrandes", 2048, -14, (0, 0, 60), 560, az=-70, el=24, touche=1.6)


def corbeau(c, rz, vol=False):
    v = Vol((-9, -20, -10), (9, 24, 14), .45)
    v.add(ell((0, 0, 0), (5.2, 9.2, 5.4), rot(24, 0, 0)))
    v.add(ell((0, -8.6, 7.4), (3.4, 4.0, 3.4)), 2.0)
    v.add(limb([(0, -11, 7.4), (0, -15, 6.8), (0, -18, 5.6)], [1.5, 1.0, .15]), .5)
    v.add(limb([(0, 6, -2.4), (0, 14, -5), (0, 22, -7.4)], [3.0, 2.2, 1.0]), 1.4)
    v.add(mir(limb([(4.6, -4, 2), (5.4, 4, .2), (3.2, 14, -3.6)], [2.0, 2.4, .5])), .5)
    o = [v.mesh(v.D.astype(np.float32), Q["iron"], 1300)]
    for s in (1, -1):
        o.append(tube([(s * 2, 0, -5), (s * 2.2, -1, -10)], [.5, .45], 5, Q["void"]))
    return pose(o, c, (0, 0, rz), 1.25)


def gibet():
    """Potence tordue : cage de fer au bout d'une chaine, un crane et des lucioles dedans, deux corbeaux, une corde coupee."""
    reset()
    mats()
    o = [tronc(np.array(spline([(0, 0, -30), (6, 4, 70), (-6, 0, 170), (10, -4, 270), (4, 0, 330)], 60)), np.concatenate([np.linspace(21, 11, 54), np.linspace(10, 3, 6)]), 1.8, 3, Q["wood"]), tronc(np.array(spline([(2, 0, 282), (60, -4, 306), (118, -10, 300), (150, -14, 286)], 36)), np.linspace(9.5, 5, 36), 1.4, 5, Q["wood"]), U.limb([(-2, 0, 196), (30, -2, 250), (62, -5, 298)], [6.2, 5.4, 5.0], "wood", 9, 14, .6)]
    for z in (92, 206, 284):                                 # ligatures de corde
        q = np.linspace(0, 8 * PI, 70)
        r = 17 if z < 100 else 13.5
        o.append(tube(np.stack([np.cos(q) * r + (4 if z < 250 else 8), np.sin(q) * r, z + q * .9], 1), [1.9] * 70, 5, Q["leather"]))
    o += chaine((132, -12, 288), (130, -12, 216), 4.4, "rust")
    c = []
    q = np.linspace(0, 2 * PI, 33)
    for z, r in ((0, 27), (44, 33), (84, 24)):
        c.append(tube([(math.cos(a) * r, math.sin(a) * r, z) for a in q], [2.0] * 33, 6, Q["rust"], smooth=False))
    for i in range(10):
        a = i * PI / 5
        k, s = math.cos(a), math.sin(a)
        p = [(k * 27, s * 27, 0), (k * 33, s * 33, 40), (k * 26, s * 26, 80), (k * 8, s * 8, 106)]
        if i == 7:                                           # barreau force
            p = [(k * 27, s * 27, 0), (k * 44, s * 44, 26), (k * 50, s * 50, 52)]
        c.append(tube(spline(p, 14), [1.6] * 14, 6, Q["rust"], smooth=False))
        c.append(U.horn([(k * 27, s * 27, 1), (k * 31, s * 31, -8), (k * 30, s * 30, -16)], 1.8, .1, "rust", 6, 5))
    c += [lathe([(.01, -2), (27, -2), (27, 1), (.01, 1)], 20, Q["rust"], smooth=False), U.blob((0, 0, 108), (6, 6, 5), "rust", sub=2), crane((4, -4, 12), 1.15, (0, 0, 30)), U.limb([(-14, 6, 3), (10, 14, 5)], [2.4, 2.2], "bone", 8, 8)]
    g = np.random.default_rng(5)
    for i in range(12):
        c.append(U.blob(tuple(g.uniform((-17, -17, 14), (17, 17, 78))), (1.9, 1.9, 1.9), "green", sub=1))
    o += pose(c, (130, -12, 104), (5, -4, 12))
    o += corbeau((74, -6, 324), 70) + corbeau((8, -2, 344), -34)
    o += [U.limb([(100, -8, 296), (102, -9, 260), (98, -8, 238)], [1.7, 1.7, 1.9], "leather", 7, 14, .5)]
    o += eboulis(15, 58, 33, -5, .08, (.5, 1.3)) + [lierre([(26, -20, -14), (18, -14, 50), (-16, 6, 110), (10, 14, 160)], 5, 41)]
    o += [bz for i, (x, y) in enumerate(((44, -40), (30, -56), (60, -30), (-36, -44))) for bz in bougie((x, y, -3), 3.4, 12 + i * 5, i)]
    finish(o, "SM_Gibet", 2048, -14, (50, 0, 160), 860, az=-75, el=18, touche=2.0)


def arche():
    """Porte ancienne a demi ecroulee : un pied debout, l'autre brise, la clef de voute retenue par ses chaines."""
    reset()
    mats()
    g = np.random.default_rng(9)
    o = []
    R, zc = 122, 232
    for s, n in ((-1, 5), (1, 3)):
        o += [place(block(84, 88, 30, 3 + s, Q["sd"], 11, 1.7), (s * 140, 0, -14)), place(block(70, 74, 16, 6 + s, Q["st"], 9, 1.4), (s * 140, 0, 14))]
        for k in range(n):
            o.append(place(block(54 + g.uniform(-4, 4), 58 + g.uniform(-4, 4), 42, 20 + k + s * 7, Q[("st", "mid", "sd")[k % 3]], 10, 1.5 if k < n - 1 else 2.6), (s * 140 + g.normal() * 2.4, g.normal() * 2.4, 29 + k * 41), (g.normal() * 1.4, g.normal() * 1.4, g.normal() * 4)))
    o.append(place(block(74, 78, 14, 50, Q["st"], 9, 1.5), (-140, 0, 232), (1, 2, 3)))
    for i in range(8):                                       # voussoirs encore en place, qui glissent
        a = PI - (i + .5) * PI / 11
        r = R + 20
        z = zc + 14 + math.sin(a) * r
        d = max(0, i - 5) * 5
        o.append(place(block(46, 56 - i, 41, 60 + i, Q[("mid", "st")[i % 2]], 10, 1.5), (math.cos(a) * r, 0, z - 20 - d), (0, 90 - math.degrees(a), g.normal() * (1 + i * .8))))
    k = [place(block(58, 62, 64, 80, Q["st"], 12, 1.9), (0, 0, -32))]          # clef de voute, visage de lion efface
    k.append(U.blob((0, -31, 2), (18, 10, 21), "st", sub=4, rough=.10, seed=3))
    for s in (1, -1):
        k += [U.blob((s * 7.5, -40, 7), (4.0, 3, 3.0), "void", sub=2), U.horn([(s * 14, -34, 14), (s * 27, -36, 21), (s * 26, -40, 35)], 6, 1.0, "st", 12, 8)]
    k += [U.blob((0, -42, -4), (5.4, 6, 6.6), "st", sub=3), tube([(-9, -39, -13), (0, -42, -15), (9, -39, -13)], [1.8, 2.4, 1.8], 6, Q["void"])]
    q = np.linspace(0, 2 * PI, 25)
    k.append(tube([(math.cos(a) * 12, -46, -20 + math.sin(a) * 12) for a in q], [2.2] * 25, 7, Q["bronze"]))
    o += pose(k, (58, -4, 214), (5, -21, 9))
    o += chaine((30, -8, 352), (44, -10, 252), 6.0, "rust") + chaine((-40, 6, 366), (70, 8, 250), 6.0, "rust", .10) + chaine((-96, -30, 300), (-100, -44, 96), 5.0, "rust", .02)
    for i in range(6):                                       # voussoirs tombes
        o.append(place(block(46, 54, 41, 90 + i, Q[("mid", "st", "sd")[i % 3]], 10, 2.2), ((70, 176, 104, 36, 196, 128)[i], (-58, -66, -112, -98, 52, 74)[i], (-14, -16, -18, -20, -12, -16)[i]), tuple(g.uniform(-34, 34, 3))))
    o += [lierre([(-168, 40, -14), (-176, 8, 90), (-150, -34, 170), (-104, -30, 270), (-50, -26, 344), (20, -34, 366), (44, -40, 300)], 12, 51, n=90, wob=9), lierre([(-110, 40, -14), (-104, -26, 80), (-150, -38, 150), (-172, 10, 230)], 8, 53, n=60, wob=7), lierre([(170, 30, -14), (174, -20, 60), (136, -36, 120), (110, -8, 158)], 8, 55, n=50, wob=7)]
    o += eboulis(26, 210, 37, -5, .2, (.4, 1.6))
    finish(o, "SM_Arche", 2048, -14, (0, 0, 180), 1150, az=-70, el=18, touche=3.0)


for NAME in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []):
    if __name__ == "__main__":
        globals()[NAME]()
log("FINI")
