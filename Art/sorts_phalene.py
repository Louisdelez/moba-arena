"""Les cinq icones de Phalene (256 x 256) : P Poudre d'ailes, A Lune jouet, Z Trois lucioles, E Regard dore, R Vol de minuit.

Lancer : pool.ps1 -Max 2 'sorts_phalene:p28_P p28_0 p28_1' 'sorts_phalene:p28_2 p28_3'      puis 'sorts_phalene:planche'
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
LAVANDE = [(0, (.016, .006, .034)), (.28, (.140, .050, .300)), (.55, (.58, .26, 1.10)), (.82, (1.60, 1.00, 2.5)), (1, (2.7, 2.3, 3.0))]
OR_PALE = [(0, (.034, .014, .003)), (.28, (.36, .15, .024)), (.55, (1.15, .60, .13)), (.82, (2.3, 1.55, .55)), (1, (3.0, 2.6, 1.6))]


def matieres_():
    base(oeil_l=((1.0, .66, .20), dict(glow=1, hi=1.8)), lilas=((.80, .52, 1.0), dict(glow=1, hi=1.6)), or_p=((.620, .410, .150), dict(rough=.26, metal=1.0, edge=1.8, scale=.05, ao=6, bump=.05, cavity=.9)), pupille=((.012, .006, .022), dict(rough=.12, edge=.2, bump=0)))
    I.nacre("aile", 1.0, .55)
    for q in M["aile"].node_tree.nodes:
        if q.type == "BSDF_PRINCIPLED":
            q.inputs["Coat Weight"].default_value = .12


def col(o, C, lueur=0.0):
    C = np.asarray(C, float)
    C = np.broadcast_to(C, (len(o.data.vertices), 3)) if C.ndim == 1 else C
    L = np.broadcast_to(np.asarray(lueur, float), (len(C),))
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), L[:, None]], 1).astype(np.float32))
    return o


def m3(a, b, k):
    k = np.clip(k, 0, 1)[..., None]
    return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


def aile(nerv, couleur, creux=2.2, n=150, m=190, feston=.05, nb=7, ep=.7):
    """Aile tendue entre ses nervures (courbes de la racine au bord), peinte point par point : couleur(u, v, x)."""
    K = np.array([spline(np.array(q, float), n) for q in nerv])
    D = np.array([spline(K[:, i], m) for i in range(n)])
    v, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
    f = 1 - feston * np.abs(np.sin(u * nb * PI)) ** .7
    iv = v * f * (n - 1)
    i0 = np.minimum(iv.astype(int), n - 2)
    t = (iv - i0)[..., None]
    jj = np.arange(m)[None].repeat(n, 0)
    G = D[i0, jj] * (1 - t) + D[i0 + 1, jj] * t
    q = np.abs(np.sin(u * (len(nerv) - 1) * PI))
    nerf = np.exp(-(q / .10) ** 2)
    G = G + np.array((0, 1, 0)) * (creux * q * v ** .6 - creux * .5 * nerf + .25 * fbm(np.stack([u * 40, v * 9, 0 * u], -1).reshape(-1, 3), 3, 2).reshape(n, m))[..., None]
    F = [(i * m + j_, i * m + j_ + 1, (i + 1) * m + j_ + 1, (i + 1) * m + j_) for i in range(n - 1) for j_ in range(m - 1)]
    o = mesh("aile", G.reshape(-1, 3), F, M["aile"])
    if getN(o)[:, 1].mean() > 0:
        o.data.flip_normals()
    C = couleur(u, v * f, G)
    e = fbm(np.stack([u * 90, v * 26, 0 * u], -1).reshape(-1, 3), 3, 7).reshape(n, m)                      # ecailles
    C = m3(C * (1 + 1.1 * e)[..., None], np.array((.10, .045, .15)), nerf * .55 * (v > .03))
    return col(o, C.reshape(-1, 3), .06)


def ocelle(C, x, z, c, r, pr=1.0):
    """Peint un oeil dore : anneaux concentriques."""
    d = np.hypot((x - c[0]) / r, (z - c[1]) / (r * pr))
    for a, col_ in ((1.10, (.055, .022, .085)), (.90, (1.0, .66, .20)), (.68, (.075, .030, .11)), (.56, (.52, .20, .72)), (.36, (.040, .016, .06))):
        C = m3(C, col_, sstep(a, a - .07, d))
    k = np.hypot((x - c[0] + .13 * r) / (.17 * r), (z - c[1] - .17 * r) / (.13 * r))
    return m3(C, (1.0, .95, .82), sstep(1, .75, k))


def fourrure_(c, R, n, l, seed, c0=(.34, .26, .42), c1=(.82, .76, .84), bas=(0, 0, -1), av=-.1):
    """Boule de duvet : touffes couchees."""
    g = np.random.default_rng(seed)
    L = []
    c, R = np.asarray(c, float), np.asarray(R, float)
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.39996
        d = np.array((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z))
        if d[1] > .35:
            continue
        p = c + d * R
        t = np.asarray(bas, float) + g.normal(0, .22, 3)
        t -= d * (t @ d)
        t /= np.linalg.norm(t) + 1e-6
        q = l * g.uniform(.75, 1.25)
        o = tu([p - t * q * .15 - d * .8, p + d * q * .22 + t * q * .30, p + d * q * .24 + t * q * .72, p + d * q * .10 + t * q], [q * .10, q * .20, q * .14, .05], 7, "aile", 12)
        k = np.repeat(np.linspace(0, 1, 12), 7)
        k = np.r_[k, np.zeros(max(0, len(o.data.vertices) - len(k)))][:len(o.data.vertices)]
        L.append(col(o, m3(np.array(c0), np.array(c1) * g.uniform(.85, 1.1), sstep(.05, .8, k)), .03))
    b = H.blob(tuple(c), tuple(R * .98), "aile", sub=4)
    return L + [col(b, np.array(c0) * .5)]


def antenne_(p, s, k=1.0, l=11):
    P = spline(np.asarray(p, float) + np.array([(0, 0, 0), (s * 7, -3, 13), (s * 20, -5, 23), (s * 36, -4, 25), (s * 46, -2, 17)]) * k, 46)
    T_ = np.gradient(P, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    L = [col(tu(P, [1.5 * k, 1.1 * k, .3 * k], 8, "aile"), (.42, .22, .20))]
    for i in range(5, 45):
        n = np.cross(T_[i], (0, 1, 0))
        q = l * k * math.sin(PI * (i - 3) / 43) ** .7
        for r in (1, -1):
            d = n * r + T_[i] * .7
            d /= np.linalg.norm(d)
            L.append(col(tu([P[i], P[i] + d * q * .5, P[i] + d * q + T_[i] * q * .25], [.75 * k, .62 * k, .08], 5, "aile", 7), (.90, .66, .42), .10))
    return L


def papillon(k=1.0, ouvert=1.0, corps=True, yeux=True):
    """Sphinx de nuit vu de face, ailes ouvertes. ouvert < 1 : ailes relevees."""
    o = []
    for s in (1, -1):
        def haute(u, v, G, s=s):
            w = .030 * np.sin(u * 21) + .018 * np.sin(u * 47 + 2) + .05 * np.sin(u * 3)
            C = m3(np.tile((.30, .17, .44), (*u.shape, 1)), (.66, .50, .76), sstep(.40, .0, v))
            C = m3(C, (.150, .070, .230), sstep(.30, .33, v + w) * sstep(.42, .39, v + w))
            C = m3(C, (.95, .78, .62), sstep(.415, .425, v + w) * sstep(.455, .445, v + w))
            C = m3(C, (.50, .24, .62), sstep(.46, .60, v + w) * sstep(.86, .70, v + w) * .8)
            C = m3(C, (.95, .78, .62), sstep(.785, .795, v + w * 1.3) * sstep(.825, .815, v + w * 1.3))
            C = m3(C, (.085, .035, .135), sstep(.86, .97, v))
            C = m3(C, (.120, .055, .190), sstep(.14, .03, u + .03 * np.sin(v * 24)) * sstep(.10, .3, v) * .85)
            return ocelle(C, G[..., 0], G[..., 2], (s * 49 * k, 22 * k), 11.5 * k, .92) if yeux else C

        def basse(u, v, G, s=s):
            w = .03 * np.sin(u * 15)
            C = m3(np.tile((.62, .34, .60), (*u.shape, 1)), (.90, .62, .62), sstep(.40, .75, v))
            C = m3(C, (.110, .045, .170), sstep(.80, .87, v + w))
            C = m3(C, (.34, .16, .46), sstep(.45, 0, v))
            return ocelle(C, G[..., 0], G[..., 2], (s * 36 * k, -27 * k), 11.5 * k) if yeux else C
        A = np.array([[(3, 0, 6), (24, 2, 34), (52, 6, 50), (90, 10, 52)], [(4, 0, 4), (26, 2, 22), (52, 6, 30), (84, 9, 28)], [(4, 0, 2), (26, 2, 11), (48, 6, 12), (74, 9, 8)], [(4, 0, 0), (22, 2, 2), (40, 6, -2), (60, 9, -8)], [(3, 0, -2), (16, 2, -4), (28, 6, -8), (42, 8, -14)]], float)
        B_ = np.array([[(3, 5, -2), (22, 7, -4), (42, 10, -10), (62, 13, -16)], [(3, 5, -5), (20, 7, -14), (38, 10, -26), (54, 13, -40)], [(3, 5, -7), (14, 7, -20), (26, 10, -38), (36, 13, -58)], [(2, 5, -8), (6, 7, -20), (10, 10, -36), (13, 12, -50)]], float)
        o += [aile(A * (s * k, k, k), haute, 2.0 * k), aile(B_ * (s * k, k, k), basse, 1.8 * k, nb=5)]
    if corps:
        v = Vol((-13 * k, -16 * k, -50 * k), (13 * k, 12 * k, 26 * k), .5 * k)
        v.add(limb([(0, 0, -4 * k), (0, 1, -18 * k), (0, 1, -34 * k), (0, 0, -47 * k)], [7.2 * k, 6.6 * k, 4.8 * k, .8 * k], 26), 1)
        q = v.mesh(v.D, M["aile"], 20000)
        P = getV(q) / k
        b = np.sin(P[:, 2] * 1.15)
        o.append(col(q, m3(np.array((.62, .48, .66)), (.13, .055, .19), sstep(-.1, .5, b)), .03))
        o += fourrure_((0, -2 * k, 5 * k), (10 * k, 8 * k, 11 * k), 130, 9 * k, 3)
        o += fourrure_((0, -7 * k, 17 * k), (6.6 * k, 5.4 * k, 6.0 * k), 60, 5.5 * k, 5, bas=(0, -.2, 1))
        for s in (1, -1):
            o.append(H.blob((s * 5.4 * k, -12.0 * k, 17.5 * k), (3.0 * k, 2.4 * k, 3.4 * k), "pupille", sub=4))
            o.append(H.blob((s * 5.8 * k, -14.2 * k, 18.8 * k), (.8 * k, .5 * k, .9 * k), "oeil_l", sub=2))
            o += antenne_((s * 2.4 * k, -9 * k, 22 * k), s, k * .92)
    return o


def lune_(c, R, seed=5, lueur=.85):
    """Petit astre dore creuse de crateres."""
    g = np.random.default_rng(seed)
    q = H.blob((0, 0, 0), (1, 1, 1), "aile", sub=6)
    d = getV(q)
    d = d / np.linalg.norm(d, axis=1)[:, None]
    cc = np.tile(np.array((1.0, .78, .42)), (len(d), 1)) * (1 + .9 * fbm(d * 2.4, 4, 3))[:, None]
    h = .025 * fbm(d * 3, 4, 4)
    for i in range(26):
        a = g.normal(0, 1, 3)
        a[1] = -abs(a[1])
        a /= np.linalg.norm(a)
        r = g.uniform(.09, .34)
        x = np.arccos(np.clip(d @ a, -1, 1)) / r
        h += (-.075 * sstep(1, .70, x) + .040 * np.exp(-((x - 1.05) / .16) ** 2)) * r / .3
        cc = m3(cc, (.62, .34, .40), sstep(1.0, .8, x) * .62)
        cc = m3(cc, (1.0, .92, .66), np.exp(-((x - 1.05) / .13) ** 2) * .5)
    setV(q, d * R * (1 + h)[:, None] + np.asarray(c, float))
    return col(q, np.clip(cc, 0, 1) ** 1.5 * .66, lueur * .30)


def croissant_(c, R, w, e, a0, a1, mat="or_p", n=70, tilt=(0, 0, 0)):
    P = []
    t = np.linspace(0, 1, n)
    a = np.radians(a0 + (a1 - a0) * t)
    k = np.maximum(np.sin(PI * t), .01) ** .75
    seg = 14
    for i in range(n):
        d = np.array((math.cos(a[i]), 0, math.sin(a[i])))
        for b in np.linspace(0, 2 * PI, seg, endpoint=False):
            r = math.copysign(abs(math.cos(b)) ** 1.35, math.cos(b)) * w * k[i]
            P.append(d * (R + r * (.6 if r > 0 else 1)) + np.array((0, math.copysign(abs(math.sin(b)) ** 1.35, math.sin(b)) * e * k[i], 0)))
    F = [(i * seg + j_, i * seg + (j_ + 1) % seg, (i + 1) * seg + (j_ + 1) % seg, (i + 1) * seg + j_) for i in range(n - 1) for j_ in range(seg)] + [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    o = mesh("croissant", P, F, M[mat])
    if (getN(o)[seg * (n // 2):seg * (n // 2 + 1)] * (np.array(P)[seg * (n // 2):seg * (n // 2 + 1)] - np.array(P)[seg * (n // 2):seg * (n // 2 + 1)].mean(0))).sum() < 0:
        o.data.flip_normals()
    return place(place(o, (0, 0, 0), tilt), c)


def poudre(T, n, c, R, seed, d=None, ouv=.5, t=.0065, L=.03):
    etincelles(T, n, c, R, OR_PALE, seed, d, ouv, t, L, 2.4, .1)
    etincelles(T, n // 2, c, R, LAVANDE, seed + 1, d, ouv, t * .9, L, 2.3, .1)


def p28_P():
    """Poudre d'ailes : une aile s'ouvre, sa poudre d'or tombe en pluie."""
    matieres_()

    def c_(u, v, G):
        w = .030 * np.sin(u * 21) + .018 * np.sin(u * 47 + 2) + .05 * np.sin(u * 3)
        C = m3(np.tile((.34, .19, .50), (*u.shape, 1)), (.70, .54, .80), sstep(.45, .0, v))
        C = m3(C, (.150, .070, .230), sstep(.27, .30, v + w) * sstep(.40, .37, v + w))
        C = m3(C, (1.0, .80, .60), sstep(.395, .405, v + w) * sstep(.435, .425, v + w))
        C = m3(C, (.54, .26, .66), sstep(.44, .60, v + w) * sstep(.86, .70, v + w) * .85)
        C = m3(C, (1.0, .80, .60), sstep(.795, .805, v + w * 1.3) * sstep(.840, .830, v + w * 1.3))
        C = m3(C, (.085, .035, .135), sstep(.88, .97, v))
        C = m3(C, (.120, .055, .190), sstep(.12, .03, u + .03 * np.sin(v * 24)) * sstep(.10, .3, v) * .85)
        return ocelle(C, G[..., 0], G[..., 2], (10, 12), 18.5, .95)
    A = [[(-66, 0, -40), (-40, -6, 14), (-4, -8, 48), (62, -4, 66)], [(-65, 0, -42), (-34, -4, 2), (8, -6, 28), (70, -2, 34)], [(-64, 0, -44), (-26, -2, -12), (16, -4, 4), (66, 0, 0)], [(-63, 0, -46), (-22, 0, -26), (14, -2, -20), (50, 2, -28)], [(-63, 0, -48), (-26, 0, -38), (0, -1, -40), (26, 2, -48)]]
    o = [aile(A, c_, 3.4, 220, 280, .045, 9)]
    for i, q in enumerate(A):
        o.append(col(tu(np.array(q, float) - (0, 1.2, 0), [3.4 if i == 0 else 1.9, 2.6 if i == 0 else 1.5, 1.6, .3], 9, "aile", 60), (.16, .075, .22)))
    f = fourrure_((-68, -4, -50), (17, 13, 17), 120, 17, 4, bas=(-.4, -.2, .7))
    vue(60, 34, 0, 0, (2, 0, 4))
    lumiere((1, .95, .92), 2.7, (.75, .45, 1), 9, (1, .72, .35), 8, (.105, .090, .130))
    im = photo(o + f)
    T = Toile()
    fond(T, (.007, .004, .014), (.040, .020, .078), (.36, .16, .62), (.1, .05), 1.15, .95, 5, (118,))
    halo(T, (.18, .12), .70, (.75, .34, 1.35), .75)
    sujet(T, im, (1.7, 1.0, 2.8), (3.0, 2.0, .85), 1.45, .85, 1.25)
    p = proj([(10, -6, 12)])[0]
    halo(T, p, .30, (2.0, 1.25, .35), .55, 1.6)
    for x0, x1, w in ((-.05, .02, .16), (.32, .46, .20), (.62, .80, .14), (-.40, -.36, .12)):                    # voiles de poudre qui tombent
        q, t, _ = trait([(x0, -.10), ((x0 + x1) / 2 + .05, -.55), (x1, -1.1)], [w * .35, w, w * 1.3], 14)
        g_ = np.clip(.45 + 1.5 * bruit(X * 9, Y * 3, 4, 6), 0, 1)
        T.ajoute(rampe(np.clip(np.clip(q, 0, 1) * g_ * (.85 - .45 * t), 0, 1), OR_PALE) * sstep(0, .5, q)[..., None] * .75)
    r = np.random.default_rng(4)
    for i in range(6):                                                                         # la poudre scintille
        etincelles(T, 26, (r.uniform(-.3, .8), r.uniform(-.5, .1)), .55, OR_PALE if i % 3 else LAVANDE, 20 + i, -80, .6, .0068, .05, 2.5, .05)
    fini(T, "p28_P")


def p28_0():
    """Lune jouet : la lune-lanterne file et revient, sa boucle de lumiere derriere elle."""
    matieres_()
    c = (20, -10, 16)
    o = [lune_(c, 25)]
    cr = [croissant_(c, 33, 10, 5.2, -215, 20, "or_p", 90, (0, 28, 0)), croissant_(c, 30.4, 2.4, 4.6, -205, 10, "lilas", 90, (0, 28, 0))]
    vue(60, 36)
    lumiere((1, .95, .86), 2.6, (.70, .40, 1), 9, (1, .75, .38), 9, (.105, .090, .135))
    im = photo(o + cr)
    T = Toile()
    p = proj([c])[0]
    fond(T, (.007, .004, .014), (.036, .020, .075), (.38, .17, .68), p, 1.15, 1.0, 5, (35,))
    q0 = (-1.15, -.52)
    for pts, w, k in (([q0, (-.70, -.05), (-.20, .30), tuple(p)], [.02, .10, .20, .27], .85), ([tuple(p), (.52, -.40), (-.05, -.78), (-.62, -.80), (-1.1, -.66)], [.24, .15, .09, .055, .012], 1.0)):       # l'aller, le retour
        q, t, _ = trait(pts, w, 34)
        g_ = 1 + .8 * bruit(X * 5, Y * 5, 3, 6)
        if k < 1:
            i = np.clip(q, 0, 1) ** .8 * (.18 + .55 * t) * g_
        else:
            i = np.clip(q, 0, 1) ** .8 * (.85 - .45 * t) * g_
        T.ajoute(flou(np.clip(i, 0, 1).astype(np.float32), 16) * .9, (.75, .38, 1.5))
        T.couvre(rampe(np.clip(i, 0, 1), LAVANDE), sstep(0, .30, q) * k)
        q, t, _ = trait(pts, [x * .22 for x in w], 34)
        i = np.clip(q, 0, 1) * ((.2 + .7 * t) if k < 1 else (1 - .6 * t))
        T.ajoute(rampe(np.clip(i, 0, 1), OR_PALE) * sstep(0, .3, q)[..., None] * .9)
    halo(T, p, .62, (1.4, .85, .55), .8)
    sujet(T, im, (1.9, 1.1, 2.9), (3.0, 2.2, 1.0), 1.35, .85, 1.25)
    halo(T, p - (.10, -.10), .24, (2.0, 1.35, .50), .35, 1.7)
    poudre(T, 50, p, 1.4, 6)
    fini(T, "p28_0")


def p28_1():
    """Trois lucioles : trois petits papillons de lumiere fondent sur leur proie."""
    matieres_()
    ims = []
    K = [((-24, -24, 20), 1.06, (10, 24, 16)), ((36, 0, 32), .70, (8, 38, 26)), ((-34, 14, -34), .58, (6, 12, 10))]
    vue(60, 36)
    lumiere((1, .95, .92), 2.6, (.75, .45, 1), 9, (1, .75, .40), 8, (.12, .10, .15))
    for (c, k, r) in K:
        o = []
        for s in (1, -1):
            def c1(u, v, G):
                C = m3(np.tile((.95, .52, .12), (*u.shape, 1)), (.52, .22, .80), sstep(.20, .62, v))
                return m3(C, (.10, .035, .20), sstep(.78, .92, v))
            A = np.array([[(2, 0, 3), (12, -2, 20), (28, -4, 30), (42, -4, 34)], [(2, 0, 1), (14, 0, 11), (28, -1, 16), (42, -1, 18)], [(2, 0, 0), (13, 1, 2), (24, 1, 1), (34, 2, -2)]], float)
            B_ = np.array([[(2, 2, -1), (12, 3, -4), (22, 4, -8), (30, 5, -12)], [(2, 2, -2), (10, 3, -11), (18, 4, -20), (24, 5, -30)], [(1, 2, -3), (4, 3, -12), (7, 4, -22), (9, 5, -31)]], float)
            for W in (A, B_):
                q = aile(W * (s, 1, 1), c1, 1.0, 60, 70, .05, 4)
                C = get_col(q, "peint")
                C[:, 3] = .20
                set_col(q, "peint", C)
                o.append(q)
        o += [H.blob((0, -2, -4), (3.0, 2.8, 9.5), "oeil_l", sub=4), H.blob((0, -2.5, 6), (2.8, 2.6, 3.0), "oeil_l", sub=4)]
        for s in (1, -1):
            o.append(tu([(s * 1, -3, 8), (s * 5, -5, 16), (s * 12, -5, 20)], [.7, .5, .2], 6, "or_p", 14))
        pose(o, (0, 0, 0), r, k)
        pose(o, c)
        ims.append((photo(o), proj([c])[0], k))
        for q in o:
            q.hide_render = True
    T = Toile()
    cible = np.array((.74, -.72))
    fond(T, (.006, .004, .014), (.034, .020, .075), (.36, .17, .66), (.1, 0), 1.1, 1.0, 7, "spirale", 1.2)
    for (im, p, k), dep in zip(ims, ((-1.15, .95), (-.25, 1.15), (-1.15, -1.0))):                                 # leurs trainees
        m = (np.asarray(dep) + p) / 2 + np.array((-.18, .22)) * (1 if k != .74 else -1.4)
        q, t, _ = trait([dep, tuple(m), tuple(p)], [.004, .06 * k, .13 * k], 26)
        g_ = 1 + .7 * bruit(X * 6, Y * 6, 3, 6)
        i = np.clip(np.clip(q, 0, 1) ** .8 * (.12 + .75 * t) * g_, 0, 1)
        T.ajoute(flou(i.astype(np.float32), 14) * .8, (1.1, .65, .9))
        T.couvre(rampe(i, LAVANDE), sstep(0, .3, q) * .9)
        q, t, _ = trait([dep, tuple(m), tuple(p)], [.002, .012 * k, .034 * k], 26)
        T.ajoute(rampe(np.clip(q, 0, 1) * (.2 + .75 * t), OR_PALE) * sstep(0, .3, q)[..., None])
    for R_ in (.17, .29):
        anneau(T, cible, R_, .024, (1, .70, .28), 1.0, .85, 3, .5)
    halo(T, cible, .20, (2.2, 1.4, .45), .7)
    for im, p, k in ims[::-1]:
        halo(T, p, .52 * k, (1.3, .70, 1.1), .7, 1.6)
        sujet(T, im, (1.9, 1.1, 2.9), (3.0, 2.0, .8), 1.15, .80, 1.2)
        halo(T, p, .15 * k, (2.8, 1.7, .5), .45, 1.6)
    poudre(T, 44, (0, 0), 1.35, 9)
    fini(T, "p28_1")


def p28_2():
    """Regard dore : l'oeil de l'aile s'ouvre et charme."""
    matieres_()
    v = Vol((-74, -40, -46), (74, 30, 46), .95)
    x, z = v.X, v.Z
    h = 27 * np.clip(1 - (np.abs(x + 2) / 62) ** 2.0, 0, 1) ** .85
    ouv = np.where(z > 0, np.abs(z) - h * 1.02, np.abs(z) - h * .78)
    bourre = np.maximum(np.abs(ouv + 0) - 9 * np.clip(1 - (np.abs(x) / 72) ** 2.4, .05, 1), 0)
    D = np.hypot(np.maximum(np.abs(ouv - 5) - 3.0, 0), v.Y + 13 - .0045 * x * x) - 6.8 * np.clip(1 - (np.abs(x) / 74) ** 3, .02, 1)
    v.D = np.broadcast_to(D * .85, v.n).astype(np.float32).copy()
    p_ = v.mesh(v.D, M["aile"], 60000)
    P, N = getV(p_), getN(p_)
    n1 = fbm(P * .10, 4, 3)
    col(p_, m3(np.tile((.24, .115, .36), (len(P), 1)), (.72, .52, .86), sstep(-.1, .9, N[:, 2]) * .9) * (1 + .7 * n1)[:, None], .03)
    g = H.blob((0, 4, 0), (45, 26, 34), "aile", sub=6)
    P = getV(g)
    r, a = np.hypot(P[:, 0] + 0, P[:, 2] - 1), np.arctan2(P[:, 2] - 1, P[:, 0])
    f = fbm(np.stack([np.cos(a) * 9, np.sin(a) * 9, r * .05], 1), 4, 5)
    f2 = np.abs(np.sin(a * 26 + 3 * f))
    C = m3(np.tile((.090, .035, .135), (len(P), 1)), (.42, .20, .62), sstep(28.0, 40, r) * .7)
    ir = m3(np.tile((1.0, .60, .13), (len(P), 1)), (1.0, .90, .50), sstep(21, 11, r)) * (.62 + .62 * f2 + .9 * f)[:, None]
    ir = m3(ir, (.62, .20, .05), sstep(21.5, 25.5, r) * .8)
    C = m3(C, ir, sstep(26.2, 25.0, r))
    C = m3(C, (.10, .035, .05), sstep(1.4, .6, np.abs(r - 26.6)))
    e_ = np.exp(-((r - 24) / 4) ** 2) * 0
    lu = np.where(r < 25.6, .62 * (.6 + .5 * f2), .02)
    pu = sstep(1.0, .86, np.hypot(P[:, 0] / 5.6, (P[:, 2] - 1) / 17.5))                                 # prunelle en amande
    C, lu = m3(C, (.010, .004, .018), pu), lu * (1 - pu)
    col(g, C, lu + e_)
    o = [p_, g, H.blob((-9, -23.5, 11), (4.6, 1.6, 5.0), "white", sub=4), H.blob((9, -23, -8), (2.0, 1.0, 2.2), "white", sub=4)]
    c = []
    for i in range(17):                                                                        # cils en barbes de plume
        t = -1 + 2 * i / 16
        x0 = t * 60
        h0 = 27 * max(0, 1 - (abs(x0 + 2) / 62) ** 2) ** .85 * 1.02 + 8
        l = 24 - 7 * abs(t)
        c.append(col(tu([(x0, -17 + .0045 * x0 * x0, h0 - 4), (x0 + t * 7, -24, h0 + l * .45), (x0 + t * 19, -25, h0 + l)], [3.0, 2.3, .15], 8, "aile", 16), (.16, .060, .25), .02))
    o += c
    o += [croissant_((0, -28, 46), 8, 4.0, 2.4, 200, 340, "or_p", 40)]
    pose(o, (0, 0, -5), (0, 0, 0), .93)
    vue(60, 34)
    lumiere((1, .95, .90), 2.6, (.75, .42, 1), 9, (1, .75, .40), 9, (.105, .090, .135))
    im = photo(o)
    T = Toile()
    q = proj([(0, -20, -4)])[0]
    fond(T, (.007, .004, .014), (.044, .020, .080), (.62, .34, .22), q, 1.25, .95, 5, "rayons")
    rayons(T, q, (2.4, 1.6, .50), 1.5, 6, 8, 1.4)
    for R in (.70, .93):
        anneau(T, q, R, .035, (.85, .50, 1.0), 1.0, .85, int(R * 20), .45)
    halo(T, q, .70, (1.7, 1.0, .35), .7)
    sujet(T, im, (1.9, 1.1, 2.9), (3.0, 2.2, 1.0), 1.35, .90, 1.25)
    halo(T, q, .42, (2.4, 1.5, .40), .50, 1.7)
    for a0 in (0, 180):
        u = np.array((math.cos(math.radians(a0)), .04))
        k_, _, _ = trait([q + u * .30, q + u * .70, q + u * 1.15], [.002, .012, .001], 9)
        T.ajoute(np.clip(k_, 0, 1) * 1.1, (2.6, 1.9, .8))
    poudre(T, 48, q, 1.3, 11)
    fini(T, "p28_2")


def p28_3():
    """Vol de minuit : le grand sphinx s'envole devant la lune, ailes ouvertes."""
    matieres_()
    o = papillon(1.0)
    pose(o, (0, 0, 0), (0, -12, 0), .80)
    pose(o, (2, -8, 2), (0, 0, 0), 1.0)
    vue(62, 36, -4, 0)
    lumiere((1, .95, .92), 2.7, (.75, .45, 1), 10, (1, .72, .36), 9, (.115, .095, .145))
    im = photo(o)
    vue(62, 36, -4, 0)
    l_ = lune_((8, 90, 30), 74, 8, 2.2)
    il = photo([l_])
    T = Toile()
    q = proj([(8, 90, 30)])[0]
    fond(T, (.005, .003, .013), (.022, .012, .060), (.16, .075, .36), q, 1.2, 1.1, 9, "spirale", 1.3)
    halo(T, q, .95, (.95, .55, .45), .7, 1.7)
    sujet(T, il, None, None, 1.9, 0, .8, sat=1.1)
    for i, (a0, a1, R) in enumerate(((205, 330, .98), (222, 318, .84), (240, 306, .70))):                        # trois envols, trois sillages
        arc(T, (.0, .06), R, a0, a1, .10, (.70, .40, 1), .92, -8, i + 3, .9, .9, .7)
    T.assombrit(flou(im.a, 14) * .55)
    sujet(T, im, (1.9, 1.1, 2.9), (3.0, 2.2, 1.0), 1.30, .95, 1.3)
    for x, z in ((49, 22), (-49, 22), (36, -27), (-36, -27)):
        a = math.radians(12)
        p = proj([(.80 * (x * math.cos(a) - z * math.sin(a)) + 2, -8, .80 * (x * math.sin(a) + z * math.cos(a)) + 2)])[0]
        halo(T, p, .12, (2.4, 1.5, .4), .45, 1.6)
    m = sstep(-.62, -1.05, Y + .16 * bruit(X * 2, Y * 2, 3, 6)) * .9
    fumee(T, m, (.016, .008, .036), (.30, .16, .52), 7, 2.4, (.2, 1), .8, 1.0)
    poudre(T, 60, (0, -.1), 1.35, 5, -90, .9)
    fini(T, "p28_3")


if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p28_P", "p28_0", "p28_1", "p28_2", "p28_3"], "sorts28", 5)
            continue
        try:
            globals()[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
