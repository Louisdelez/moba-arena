"""Les cinq icones de Xhal (256 x 256) : P Mue, A Appel de l'Envers, Z Portee, E Peste affamee, R Festin.

Lancer : pool.ps1 -Max 2 'sorts_xhal:p9_P p9_0 p9_1' 'sorts_xhal:p9_2 p9_3'      puis 'sorts_xhal:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]
ACIDE = (.42, 1.0, .06)
ACIDES = [(0, (.008, .018, .010)), (.28, (.050, .19, .012)), (.55, (.36, 1.0, .040)), (.82, (1.35, 2.3, .28)), (1, (2.4, 2.9, 1.3))]


def matieres_():
    base()
    mk("chitine", (.060, .024, .115), .20, .35, lo=.22, hi=2.4, edge=2.0, scale=.05, ao=9, bump=.12, bump_scale=.35, cavity=.95)
    mk("chitine2", (.130, .050, .210), .24, .30, lo=.25, hi=2.2, edge=2.0, scale=.05, ao=9, bump=.12, bump_scale=.35, cavity=.95)
    mk("os", (.50, .43, .30), .50, lo=.30, hi=1.8, edge=1.4, scale=.08, ao=9, bump=.25, bump_scale=.4, cavity=.95)
    gemme("acide", (.020, .085, .004), (.30, .85, .025), (.90, 1, .55), 2.0, .055, .16, .5)
    mk("coeur_", (.80, 1.0, .40), .3, emis=1.8, lo=.8, hi=1.2, edge=0, cavity=.1, ao=3)


def griffe(P, r, mat="chitine", seg=10, n=36, r1=.1):
    k = np.linspace(0, 1, n)
    return tu(P, r1 + (r - r1) * (1 - k) ** .75, seg, mat, n)


def coque_tete(v):
    """La coque-visage de Xhal : quatre orbites en amande, mitre fendue."""
    m = lambda f: mir(f)
    v.add(ell((0, 4, 0), (25, 25, 27)), 1)
    v.add(limb([(0, -6, -4), (0, -13, -24), (0, -16, -42)], [21, 15.5, 6.5]), 8)
    v.add(limb([(0, 6, 18), (0, 13, 32)], [20, 14]), 8)
    v.add(m(limb([(8, 10, 26), (17, 13, 42), (18, 14, 54), (9, 9, 68)], [11, 9.5, 6, .5], None, ((1, 0, .1), .7))), 6)
    v.add(limb([(0, -19, 20), (0, -27, 2), (0, -28, -20), (0, -22, -44)], [1.5, 2.8, 2.6, .8]), 2.4)
    v.add(m(limb([(4, -18, 23), (15, -14, 27), (21, 2, 34)], [1.6, 3.2, 1.6])), 2.6)
    v.add(m(limb([(7, -24, -11), (17, -15, -14), (23, 2, -17)], [2.0, 4.4, 4.0])), 3.2)
    v.sub(m(limb([(5.5, -27.5, -4), (13.5, -22, 3), (20.5, -11, 11.5)], [2.0, 6.2, 2.0])), 1.6)
    v.sub(m(limb([(4.0, -24.5, 11), (9.0, -22, 16.5), (13, -16, 23)], [1.6, 4.1, 1.4])), 1.3)
    return v


def p9_P():
    """Mue : la vieille coque se fend en deux, la lumiere d'Ailleurs en sort."""
    matieres_()
    v = coque_tete(Vol((-38, -40, -56), (38, 34, 74), .85))
    v.D = np.broadcast_to(v.D, v.n).astype(np.float32).copy()
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    n_ = (fbm(P * (.02, .02, .11), 3, 5) * 9 + 3.2 * np.sign(np.sin(P[:, 2] * .55)) * np.abs(np.sin(P[:, 2] * .55)) ** .4).reshape(v.n)
    vide = np.maximum(v.D, -(v.D + 4.2))                                       # la coque est creuse
    trou = np.full(v.n, 9., np.float32)
    w = v.new()
    w.add(mir(limb([(5.5, -30, -4), (13.5, -25, 3), (20.5, -13, 11.5)], [1.8, 6.0, 1.8])), 1)
    w.add(mir(limb([(4.0, -28, 11), (9.0, -25, 16.5), (13, -19, 23)], [1.4, 4.2, 1.3])), 1)
    vide = np.maximum(vide, -w.D)
    o = []
    for s in (1, -1):                                                          # deux moities qui s'ecartent
        q = v.mesh(np.maximum(vide, -(s * (v.X - n_ * .55))).astype(np.float32), M["chitine" if s > 0 else "chitine2"], 60000)
        o.append(place(q, (s * 6.0, 0, 0), (0, s * 8.0, s * 4)))
        o += [place(H.blob(c_, r_, "coeur_", sub=4), (s * 6.0, 0, 0), (0, s * 8.0, s * 4)) for c_, r_ in (((s * 13.0, -17.0, 3.5), (6.5, 3.0, 5.0)), ((s * 8.6, -17.5, 16.5), (4.2, 2.6, 4.0)))]
        for a, b, c, r in (((9, -15, -35), (17, -22, -46), (4, -27, -58), 3.6), ((4, -20, -40), (8, -26, -48), (1, -28, -53), 2.0)):
            g = griffe([(s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), (s * c[0], c[1], c[2])], r, "os" if r < 3 else "chitine")
            o.append(place(g, (s * 6.0, 0, 0), (0, s * 8.0, s * 4)))
    pose(o, (0, 6, 1), (0, 0, 0), .90)
    pose(o, (0, 0, -2), (4, 0, -9))
    vue(56, 34)
    lumiere((.96, 1, .90), 2.7, (.55, 1, .12), 9, (.55, .25, 1), 9, (.085, .075, .13))
    point((0, 6, 10), (.45, 1, .08), 42, 6)
    point((0, 4, -24), (.45, 1, .08), 20, 5)
    im = photo(o)
    T = Toile()
    fond(T, (.006, .004, .014), (.036, .018, .078), (.17, .46, .030), (0, .1), 1.1, .70, 4, "rayons")
    rayons(T, (0, .1), (.80, 1.8, .16), .85, 6, 6, 1.4)
    q, t, _ = trait([(.02, -.62), (0, .05), (.02, .98)], [.10, .24, .30], 12, bruit(X * 3, Y * 2, 3, 4) * .06)
    T.couvre(rampe(np.clip(q * 1.25, 0, 1), ACIDES) * 1.0, sstep(0, .30, q))
    sujet(T, im, (1.3, 2.6, .4), (1.4, .9, 2.8), 1.25, .55, 1.3)
    halo(T, (0, .10), .34, (.85, 1.9, .20), .7, 1.5)
    L = [([np.array((x, y)), np.array((x * 1.4, y + .20)), np.array((x * 1.1 + .05, y + .42)), np.array((x * 2.0, y + .66))], [.03, .048, .030, .003]) for x, y in ((-.05, .35), (.06, .40), (.0, .10))]
    feu(T, L, ACIDES, 5, .06, .9, 3.0, .5, .4, .8)
    etincelles(T, 60, (0, .1), 1.2, ACIDES, 6, None, .5, .006, .09, 2.3, .2)
    fini(T, "p9_P")


def p9_0():
    """Appel de l'Envers : deux portes de chitine se referment sur un cri coupe."""
    matieres_()
    o = []
    for s in (-1, 1):
        a = np.radians(np.linspace(-78, 78, 40))
        P = np.stack([s * (12 + np.cos(a) * 34), 0 * a, np.sin(a) * 50], 1)
        w = np.interp(np.linspace(0, 1, 40), [0, .12, .5, .88, 1], [.6, 6.5, 11.5, 6.5, .6])
        q = tu(P, w, 14, "chitine")
        Q = getV(q)
        Q[:, 1] *= .75
        setV(q, Q)
        o.append(q)
        for r_, w_, y, m in ((1.13, 2.0, -4, "chitine2"), (.80, 1.7, -4.5, "chitine2"), (.965, 1.5, -8.4, "acide")):       # nervures et veine
            o.append(tu(np.stack([s * (12 + np.cos(a[3:-3]) * 34 * r_ + (1 - r_) * 6), 0 * a[3:-3] + y * np.cos(a[3:-3]) ** .4, np.sin(a[3:-3]) * 50 * (r_ if r_ != .965 else 1)], 1), np.interp(np.linspace(0, 1, 34), [0, .5, 1], [.3, w_, .3]), 8, m))
        for i, b in enumerate(np.linspace(-56, 56, 7)):                        # crocs tournes vers l'autre porte
            b = math.radians(b)
            p = np.array((s * (12 + math.cos(b) * 26), -2, math.sin(b) * 43))
            l = 15 + 7 * math.cos(b) + 2 * (i % 2)
            o.append(griffe([p + (s * 5, 0, 0), p + (-s * l * .4, -3, 2), p + (-s * l, -2, -2.5 * math.sin(b))], 4.2, "os", 10, 18))
        for i, b in enumerate((-66, -40, -12, 16, 44, 68)):                    # aiguillons dehors
            b = math.radians(b)
            u = np.array((s * math.cos(b), 0, math.sin(b) * 1.2))
            p = np.array((s * (12 + math.cos(b) * 40), 0, math.sin(b) * 56))
            o.append(griffe([p - u * 3, p + u * 5, p + u * 12 + (0, 0, 4)], 3.4, "chitine", 8, 16))
    pose(o, (0, 0, 0), (0, 0, 0), .94)
    pose(o, (0, 0, 0), (0, -9, 0))
    vue(56, 34)
    lumiere((.96, 1, .90), 2.7, (.50, .25, 1), 9, (.50, .25, 1), 9, (.085, .075, .13))
    point((0, -6, 0), (.45, 1, .08), 90, 7)
    point((0, 10, 0), (.45, 1, .08), 70, 7)
    im = photo(o)
    T = Toile()
    fond(T, (.006, .004, .014), (.038, .018, .080), (.18, .50, .035), (0, 0), 1.1, .75, 6, "spirale", 1.5)
    c = np.array((0, 0))
    a = math.radians(9)
    ux, uy = (X * math.cos(a) + Y * math.sin(a)) / .50, (-X * math.sin(a) + Y * math.cos(a)) / .84
    q, t = np.hypot(ux, uy), np.arctan2(uy, ux)
    w = t + 2.8 * np.log(q + .15)
    n = np.clip(.5 + 1.2 * bruit(np.cos(w) * 1.9, np.sin(w) * 1.9, 4, 5, z=q * 1.3), 0, 1)
    i = np.clip((.22 + .85 * n * (.55 + .45 * np.cos(w * 3))) * (1.15 - .75 * q) + .75 * np.exp(-(q / .24) ** 1.6), 0, 1)
    T.couvre(pinceau(rampe(i, ACIDES).astype(np.float32), 5, 6), sstep(1.10, .80, q))
    halo(T, c, .60, (.55, 1.3, .10), .6)
    sujet(T, im, (1.6, 1.1, 2.9), (1.4, .9, 2.8), 1.3, .85, 1.3)
    q, _, _ = trait([(-.11, .70), (0, 0), (.11, -.70)], [.004, .040, .004], 14, bruit(X * 5, Y * 5, 2, 4) * .02)
    T.ajoute(np.clip(q, 0, 1) ** .8 * 1.5, (1.4, 2.4, .5))
    halo(T, c, .13, (2.0, 2.8, .9), 1.1, 1.5)
    for s in (-1, 1):                                                          # l'elan de fermeture
        for y in (-.78, .80):
            q, _, _ = trait([(s * .98, y), (s * .70, y * 1.04), (s * .38, y)], [.002, .013, .002], 10)
            T.ajoute(np.clip(q, 0, 1) * .9, (.9, 1.9, .25))
    etincelles(T, 46, c, 1.1, ACIDES, 6, None, .5, .0055, .06, 2.2, .15)
    fini(T, "p9_0")


def insecte(k=1.0, ouvre=1.0, seed=0, faces=18000):
    """Sauterelle-scarabee de l'Envers : tete vers +X, ailes levees, mandibules ouvertes."""
    v = Vol((-46, -18, -20), (36, 18, 22), .75)
    v.add(ell((0, 0, 0), (13, 10.5, 10)), 1)
    v.add(ell((17, 0, 1.5), (9.5, 8.5, 8.0)), 2.5)
    for i, (x, r) in enumerate(((-13, 9.5), (-22, 8.2), (-30, 6.4), (-37, 4.2))):
        v.add(ell((x, 0, -1.5 - i * 1.3), (6.2, r, r * .92)), .8)
    v.add(limb([(-39, 0, -6), (-45, 0, -7)], [2.4, .3]), 1)
    v.sub(mir(ell((20, -8, 5), (3, 3, 3))) if False else ell((21, -8.6, 4), (3.4, 2.4, 3.4)), .5)
    o = [v.mesh(np.broadcast_to(v.D, v.n).astype(np.float32).copy(), M["chitine"], faces)]
    o += [H.blob((20.5, s * 6.8, 4), (4.0, 2.8, 4.0), "coeur_", sub=3) for s in (-1, 1)] + [H.blob((25, s * 4.4, 6.6), (2.0, 1.6, 2.0), "coeur_", sub=3) for s in (-1, 1)]
    for s in (-1, 1):
        o.append(griffe([(23, s * 5, -2), (31, s * 8.5, -4), (37, s * 5, -5), (39, s * .8, -4)], 2.6, "os"))
        o.append(griffe([(21, s * 3, 8), (30, s * 7, 16), (36, s * 12, 18), (42, s * 15, 15)], .9, "chitine2", 6))
        for i, (x, dx, l) in enumerate(((7, 9, 15), (0, 1, 17), (-7, -10, 20))):
            o.append(griffe([(x, s * 8, -4), (x + dx * .5, s * (8 + l * .7), 3), (x + dx, s * (8 + l), -6), (x + dx * 1.5, s * (8 + l * 1.15), -19)], 2.2, "chitine2", 7, 26, .2))
        w = lambda u, t, s=s: None
        for j_, (L_, w0, a0, mt) in enumerate(((40, 10.5, 40, "chitine2"), (48, 12.5, 24, "aile_"))):       # elytre puis aile
            n = 18
            t = np.linspace(0, 1, n)
            W = w0 * np.interp(t, [0, .25, .6, .9, 1], [.35, .95, 1, .6, .04])
            u = np.linspace(-1, 1, 9)
            b = math.radians(a0 * ouvre)
            d = np.array((-.80, s * .62, math.sin(b)))
            d /= np.linalg.norm(d)
            e = np.cross(d, (0, -s * .5, .85))
            e /= np.linalg.norm(e)
            h = np.cross(e, d)
            h = h if h[2] > 0 else -h
            G = np.array([[np.array((4 - 5 * j_, s * 5, 8)) + d * L_ * a + e * x * q + h * (3.2 * (1 - x * x) * (j_ == 0) - 4 * a * a) for x in u] for a, q in zip(t, W)])
            V = G.reshape(-1, 3)
            F = [(i * 9 + c, i * 9 + c + 1, i * 9 + 10 + c, i * 9 + 9 + c) for i in range(n - 1) for c in range(8)]
            q = mesh("aile", V, F, M[mt])
            apply_mod(q, "SOLIDIFY", thickness=.9 if j_ == 0 else .3, offset=0)
            o.append(q)
    return pose(o, (0, 0, 0), (0, 0, 0), k)


def p9_1():
    """Portee : l'oeuf noir eclot, une patte puis une gueule en sortent."""
    matieres_()
    v = Vol((-32, -32, -40), (32, 32, 46), .72)
    r, z = np.hypot(v.X, v.Y), v.Z
    D = ((r - 27 * np.sqrt(np.clip(1 - (np.where(z < 0, z / 34, z / 42)) ** 2, 1e-4, 1))) * .85)
    D = np.where((z > 41.6) | (z < -33.6), np.maximum(D, .4), D)
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    D = np.broadcast_to(D, v.n) + .8 * np.abs(fbm(P * .10, 3, 4)).reshape(v.n)
    a = np.arctan2(v.X, -v.Y)
    bord = 12 + 9 * np.abs(((a * 5 / PI) % 1) * 2 - 1) + 5 * np.sin(a * 2 + 1)                        # la calotte a saute, bord en dents
    coq = np.maximum(np.maximum(D, -(D + 3.2)), z - bord)
    fentes = v.new()
    g = np.random.default_rng(5)
    for a0 in (-62, -22, 16, 55, 95, -100, 150):
        b, zz, L_ = math.radians(a0), 14 + 8 * g.random(), []
        for i in range(6):
            q = 27 * math.sqrt(max(.02, 1 - (zz / (42 if zz > 0 else 34)) ** 2))
            L_.append((math.sin(b) * q, -math.cos(b) * q, zz))
            zz -= g.uniform(5, 9)
            b += g.uniform(-.24, .24)
        for p, q in zip(L_, L_[1:]):
            fentes.add(limb([p, q], [1.15, .95], 6), .3)
    coq = np.maximum(coq, -fentes.D)
    o = [v.mesh(coq.astype(np.float32), M["chitine"], 90000), v.mesh(np.maximum(D + 3.4, z - 9).astype(np.float32), M["coeur_"], 9000)]
    e = []
    for x, y, h, k in ((-13, -14, 1, 1.0), (14, -12, 1, .95), (-20, 4, 1, .9), (21, 6, 1, .9), (3, -21, .6, .8)):       # pattes agrippees au bord
        s = 1 if x > 0 else -1
        q = np.array((x, y, 12.0))
        u = np.array((x, y * 1.0, 0)) / math.hypot(x, y)
        e.append(griffe([q - (0, 0, 8), q + (0, 0, 22 * k * h) + u * 5, q + u * 19 * k + (0, 0, 21 * k * h), q + u * 25 * k + (0, 0, 2)], 3.8 * k, "chitine2", 9, 34, .3))
    t = [H.blob((0, -6, 33), (12.5, 13, 12), "chitine2", sub=5)]                # le petit : tete ronde, quatre yeux, crocs
    for s in (-1, 1):
        t += [H.blob((s * 5.6, -16.0, 36), (3.5, 2.7, 3.7), "coeur_", sub=4), H.blob((s * 3.6, -13.5, 42.5), (1.9, 1.7, 2.0), "coeur_", sub=3)]
        t.append(griffe([(s * 6, -14, 27), (s * 9.5, -21, 22), (s * 6.0, -25, 16), (s * .8, -25, 13)], 2.9, "os"))
        t.append(griffe([(s * 5, -5, 43), (s * 11, -5, 54), (s * 19, -3, 59), (s * 26, -2, 55)], 1.2, "chitine2", 7))
    c = []
    for i in range(9):                                                         # morceaux de coquille
        b, l = g.uniform(-.3, PI + .3), g.uniform(36, 58)
        s = g.uniform(3.5, 7.5)
        q = rock(200 + i, (s, s * .35, s * 1.2), 9, 2, .5, .85, .01, 0, M["chitine"])
        c.append(place(q, (math.cos(b) * l, g.uniform(-26, 6), 18 + math.sin(b) * l * .72), tuple(g.uniform(0, 360, 3))))
    oss = [cercle_(z0, r0) for z0, r0 in ((-17, 26.6),)]
    for i in range(12):
        a_ = i * PI / 6
        u = np.array((math.cos(a_), math.sin(a_), 0))
        oss.append(griffe([u * 25 + (0, 0, -17), u * 31 + (0, 0, -17), u * 38 + (0, 0, -12)], 2.8, "os", 7, 14))
    tout = o + e + t + c + oss
    pose(tout, (0, 0, -11), (0, 0, 0), .98)
    pose(tout, (0, 0, 0), (9, 5, 0))
    vue(57, 34)
    lumiere((.96, 1, .90), 2.7, (.50, .25, 1), 10, (.55, 1, .12), 9, (.085, .075, .13))
    point((0, -2, 8), (.45, 1, .08), 40, 6)
    im = photo(tout)
    T = Toile()
    p = proj([(0, 0, 8)])[0]
    fond(T, (.006, .004, .014), (.038, .018, .080), (.20, .52, .035), p, 1.15, .75, 8, "rayons")
    rayons(T, p, (.80, 1.8, .16), .9, 3, 6, 1.4)
    halo(T, p + (0, .08), .50, (.65, 1.5, .12), .9)
    sujet(T, im, (1.3, .9, 2.7), (1.3, 2.5, .4), 1.25, .85, 1.3)
    halo(T, p + (0, -.02), .24, (.7, 1.6, .14), .35, 1.6)
    m = sstep(-.55, -.98, Y + .12 * bruit(X * 2, Y * 2, 3, 6)) * .9
    fumee(T, m, (.012, .010, .020), (.16, .34, .05), 7, 2.2, (0, 1), .75, 1.0)
    etincelles(T, 54, p, 1.2, ACIDES, 6, 90, .9, .006, .07, 2.3, .2)
    fini(T, "p9_1")


def cercle_(z, r, w=2.4, mat="os"):
    a = np.linspace(0, 2 * PI, 57)
    return tu(np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + z], 1), w, 9, mat)


def p9_2():
    """Peste affamee : l'essaim fond sur sa proie dans une trainee verte."""
    matieres_()
    gemme("aile_", (.05, .16, .012), (.30, .75, .05), (.85, 1, .55), 1.0, .11, .2, 1.0)
    g = insecte(1.0, 1.25)
    pose(g, (0, 0, 0), (0, 0, -52))
    pose(g, (0, 0, 0), (0, 30, 0))
    pose(g, (9, -14, -8), (0, 0, 0), 1.12)
    L = []
    for i, (x, y, z, k, a, b) in enumerate(((-38, 30, 34, .55, -40, 34), (-6, 40, 47, .46, -60, 28), (-48, 22, -12, .50, -35, 26), (34, 44, 40, .40, -70, 38), (-26, 60, 8, .36, -45, 30))):
        q = insecte(k, .8 + .15 * i, i, 7000)
        pose(q, (0, 0, 0), (0, 0, a))
        pose(q, (0, 0, 0), (0, b, 0))
        L.append(pose(q, (x, y, z)))
    vue(56, 36, 6)
    lumiere((.96, 1, .90), 2.9, (.55, .28, 1), 10, (.55, 1, .12), 10, (.09, .08, .135))
    loin, pres = photo(sum(L, [])), photo(g)
    T = Toile()
    p = np.array((.40, -.40))
    fond(T, (.007, .005, .015), (.036, .024, .075), (.26, .60, .035), (-.2, .3), 1.2, 1.0, 11, (-42,))
    r = np.random.default_rng(3)
    d = np.array((.74, -.67))
    n = np.array((.67, .74))
    F = []
    for i in range(9):
        e = r.uniform(-.75, .75)
        F.append(([p + n * e * .25 - d * .1, p - d * .55 + n * e * .7, p - d * 1.05 + n * e * 1.0, p - d * 1.7 + n * e * 1.3], [.05, .12 * r.uniform(.6, 1.2), .10, .004]))
    feu(T, F, ACIDES, 6, .13, .50, 2.2, .45, .5, .65)
    m = sstep(.95, .15, np.abs((X - p[0]) * n[0] + (Y - p[1]) * n[1])) * sstep(.5, -.4, (X - p[0]) * d[0] + (Y - p[1]) * d[1])
    fumee(T, m * .62, (.014, .010, .024), (.20, .36, .06), 9, 2.4, (-.4, 1), .75, 1.0)
    sujet(T, loin, (1.1, 1.8, .4), (1.2, 2.2, .4), .95, .7, 1.1)
    for i in range(46):                                                        # le nuage de petites betes
        q = np.array((-.15, .15)) - d * r.uniform(-.6, .95) + n * r.normal() * .42
        s = r.uniform(.012, .030)
        a = r.uniform(-.5, .5)
        for b in (-1, 1):
            u = np.array((math.cos(2.4 * b + a), math.sin(2.4 * b + a)))
            k, _, _ = trait([q, q + u * s * 1.4], [s * .30, .002], 2)
            T.couvre(np.array((.014, .010, .022)), np.clip(k * 3, 0, 1) * .9)
        T.couvre(np.array((.012, .008, .020)), sstep(s * .42, s * .30, np.hypot(X - q[0], Y - q[1])))
        halo(T, q + d * s * .3, s * .30, (1.2, 2.4, .3), .9, 1.6)
    sujet(T, pres, (1.5, 1.1, 2.9), (1.4, 2.7, .4), 1.35, .95, 1.3)
    for q in g[1:3]:
        halo(T, proj([getV(q).mean(0)])[0], .08, (1.0, 2.3, .2), .45, 1.5)
    etincelles(T, 50, (.2, -.2), 1.2, ACIDES, 6, 138, .5, .006, .08, 2.2)
    fini(T, "p9_2")


def p9_3():
    """Festin : une gueule ronde jaillit du sol, rangs de crocs, gosier de lumiere."""
    matieres_()
    roche("sol_", (.030, .026, .040))
    o = []
    v = Vol((-52, -52, -40), (52, 52, 30), 1.15)                               # la gorge : un entonnoir de chair annelee
    r, z = np.hypot(v.X, v.Y), v.Z
    a = np.arctan2(v.Y, v.X)
    R = 25 + 15 * np.clip((z + 40) / 60, 0, 1) ** 1.6 + 1.7 * np.sin(z * .75) + 1.5 * np.cos(a * 8)
    D = np.maximum(np.maximum(np.abs(r - R) - 4.8, z - 20 - 2.5 * np.cos(a * 8)), -39 - z)
    o.append(v.mesh(np.broadcast_to(D, v.n).astype(np.float32).copy(), M["chitine2"], 60000))
    for R_, n, l, z0, inc, w in ((38, 16, 34, 17, .28, 4.8), (31, 14, 22, 5, .75, 3.8), (26, 11, 15, -8, 1.05, 3.0)):          # trois couronnes de crocs
        for i in range(n):
            b = (i + .5 * (n % 4 == 2)) * 2 * PI / n
            u = np.array((math.cos(b), math.sin(b), 0))
            p = u * R_ + (0, 0, z0)
            k = 1.0 + .16 * (i % 2)
            e = -u * math.sin(inc) + np.array((0, 0, math.cos(inc)))
            o.append(griffe([p - e * 5, p + e * l * .45 * k + u * 3.5, p + e * l * .85 * k - u * 1.5, p + e * l * k - u * l * .34], w, "os", 9, 22))
            if R_ == 38:
                o.append(tu([p - e * 6, p + e * 4], [w * 1.7, w * 1.15], 9, "chitine"))
    o.append(place(H.blob((0, 0, 0), (24, 24, 7), "coeur_", sub=5), (0, 0, -25)))
    for i in range(5):                                                         # langues-pattes qui claquent dehors
        b = -PI / 2 + (i - 2) * .95 + .2
        u, t = np.array((math.cos(b), math.sin(b), 0)), np.array((-math.sin(b), math.cos(b), 0))
        s = 1 if i % 2 else -1
        o.append(griffe([u * 36 + (0, 0, 2), u * 54 + (0, 0, 25), u * 66 + t * 10 * s + (0, 0, 10), u * 62 + t * 24 * s + (0, 0, -8)], 5.0, "chitine", 10, 40, .3))
    s = sol(9, "sol_", R=(60, 80, 106), N=(15, 20, 26), h=16, leve=34, creux=4)
    pose(s, (0, 0, -8))
    vue(66, 44, 47, 0, (0, 0, 8))
    lumiere((.96, 1, .90), 2.5, (.50, .25, 1), 5, (.50, .25, 1), 6, (.055, .050, .085))
    point((0, 0, -6), (.45, 1, .08), 260, 8)
    point((0, 0, 24), (.45, 1, .08), 60, 8)
    im = photo(o + s)
    T = Toile()
    p = proj([(0, 0, 0)])[0]
    fond(T, (.007, .005, .016), (.040, .020, .085), (.22, .55, .035), p, 1.1, .9, 5, "spirale", 1.4)
    halo(T, p, .75, (.45, 1.1, .08), .7)
    sujet(T, im, (1.6, 1.1, 2.9), (1.5, 1.0, 2.9), 1.25, .6, 1.35)
    halo(T, p + (0, -.02), .26, (1.0, 2.1, .22), .8, 1.5, .75)
    halo(T, p + (0, -.04), .10, (2.2, 2.9, 1.1), .9, 1.6, .75)
    L = [([p + (x, 0), p + (x * 1.5 + .04, .26), p + (x * 1.3 - .05, .52), p + (x * 2.2, .82)], [.03, .050, .032, .003]) for x in (-.14, .0, .13)]
    feu(T, L, ACIDES, 5, .07, .75, 3.0, .55, .3, .55)
    etincelles(T, 60, p, 1.2, ACIDES, 6, 90, .8, .006, .08, 2.3, .15)
    fini(T, "p9_3")


if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p9_P", "p9_0", "p9_1", "p9_2", "p9_3"], "sorts9", 5)
            continue
        try:
            globals()[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
