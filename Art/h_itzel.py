"""Itzel, la Plume du Serpent : guerriere danseuse de Tlaccan, coiffe de plumes et lance d'obsidienne (voir CHAMPIONS.md, numero 23).

Lancer : pool.ps1 -Max 2 'h_itzel:croquis23' | 'h_itzel:champion23' | 'h_itzel:arme23'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from h_hilda import *
import h_hilda as HH

brancher(sys.modules[__name__])
armes.coque = bd.coque

TEINT = (.420, .215, .120)
NUIT, JADE, JADEC, TURQ, OR = A3(.012, .075, .060), A3(.020, .270, .150), A3(.110, .760, .430), A3(.030, .330, .380), A3(.620, .400, .110)
CHEV = A3(.024, .020, .026)


# ------------------------------------------------------------------ Outils
def greca(res=512):
    """Frise en gradins : la grecque a escalier des temples de Tlaccan."""
    y, x, aa = xy(res)
    aa *= 2
    r = lambda x0, y0, x1, y1: np.clip(.5 - np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1)) / aa, 0, 1)
    A = np.zeros_like(x)
    for i in range(5):                                                            # l'escalier
        A = np.maximum(A, r(.04 + i * .085, .10, .04 + (i + 1) * .085, .18 + i * .13))
    for q in ((.52, .74, .94, .82), (.86, .28, .94, .82), (.62, .28, .94, .36), (.62, .28, .70, .60), (.62, .52, .80, .60)):      # le crochet
        A = np.maximum(A, r(*q))
    A = np.maximum(A, np.maximum(r(0, 0, 1, .045), r(0, .92, 1, .965)))
    return HH.image_motif("greca", A)


def ocelles(res=512):
    """Robe de jaguar : rosettes irregulieres."""
    y, x, aa = xy(res)
    aa *= 3
    g = np.random.default_rng(4)
    A = np.zeros_like(x)
    for i in range(5):
        for k in range(5):
            cx, cy = (i + .5 * (k % 2) + g.uniform(-.16, .16)) / 5, (k + g.uniform(-.14, .14)) / 5
            r0, a0 = g.uniform(.050, .068), g.uniform(0, TAU)
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1):
                    dx, dy = x - cx - ox, y - cy - oy
                    r, a = np.hypot(dx, dy * 1.15), np.arctan2(dy, dx)
                    d = np.abs(r - r0 * (1 + .18 * np.sin(a * 3 + a0))) - .019 * (1 + .5 * np.sin(a * 2 + a0))
                    A = np.maximum(A, np.clip(.5 - d / aa, 0, 1) * (np.sin(a * 3 + a0 * 2) > -.72))
    return HH.image_motif("ocelles", A)


def plume_(c, d, haut, L, w, c1, c2, courbe=.18, t=None, wave=0.0, seed=1, n=9, fentes=2, bout=None, larg=(.10, .30, .82, 1.0, .96, .66, .05), ep=.10, mat="crin", lueur=0.0):
    """Une plume : tige en relief, barbes fendues, degrade du pied vers la pointe ; bout = couleur de l'extremite."""
    g = np.random.default_rng(seed)
    c, d, h = np.asarray(c, float), unit(d), np.asarray(haut, float)
    h = unit(h - d * (h @ d))
    s = np.cross(d, h)
    f = {k: np.sort(g.uniform(.30, .93, fentes)) for k in (1, -1)}
    T = np.unique(np.concatenate([np.linspace(0, 1, n), *[np.array((q - .012, q, q + .045)) for k in (1, -1) for q in f[k]]]).clip(0, 1))
    m = len(T)
    W = {}
    for k in (1, -1):
        b = np.interp(T, np.linspace(0, 1, len(larg)), larg) * w * (1 + .06 * k)
        for q in f[k]:
            b = b * (1 - g.uniform(.35, .6) * np.clip(1 - np.abs(T - q - .004) / .02, 0, 1))
        W[k] = b
    P = c + d * (L * T)[:, None] + h * (L * courbe * T ** 2)[:, None] + s * (L * .05 * g.uniform(-1, 1) * T ** 2)[:, None]
    N = unit(h - d * 2 * courbe * T[:, None])
    r = np.interp(T, [0, .8, 1], [1, .5, .1]) * w * ep + .06
    V = np.stack([P + s * W[1][:, None] - N * (w * .13 * T)[:, None], P + N * r[:, None], P - s * W[-1][:, None] - N * (w * .13 * T)[:, None], P - N * (r * .8)[:, None]], 1).reshape(-1, 3)
    F = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(m - 1) for k in range(4)] + [(0, 1, 2, 3), tuple((m - 1) * 4 + k for k in (3, 2, 1, 0))]
    o = mesh("plume", V, F, M[mat])
    bpy_normales(o)
    c1, c2 = np.asarray(c1, float) * g.uniform(.80, 1.20), np.asarray(c2, float) * g.uniform(.82, 1.15)
    C = c1 + (c2 - c1) * sstep(.15, .80, T)[:, None]
    if bout is not None:
        C = C + (np.asarray(bout, float) - C) * sstep(.80, .90, T)[:, None]
    C = np.repeat(C[:, None], 4, 1) * np.array([1.12, .62, .92, .55])[None, :, None]
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1).reshape(-1, 3), np.repeat(lueur * sstep(.4, 1, T), 4)[:, None]], 1).astype(np.float32))
    net(o, 16)
    return tag(o, t, wave) if t else o


def serpent_or(jaw=1.0):
    """Tete de serpent a plumes, gueule ouverte vers +Z, dessus du crane vers +Y. Or et jade."""
    v = Vol((-7, -14, -8), (7, 16, 34), .30)
    w = v.new()
    w.add(limb([(0, 0, -7), (0, 0, 0), (0, .6, 6)], [2.9, 3.3, 4.2]))
    w.add(ell((0, 1.4, 9.5), (4.7, 5.6, 6.8)), 2.0)
    w.add(limb([(0, 4.0, 11), (0, 6.6, 18), (0, 8.2 * jaw, 25.0), (0, 8.4 * jaw, 29.0)], [4.3, 3.9, 3.5, 2.7], None, ((0, 1, 0), .82)), 1.6)
    w.add(limb([(0, 9.8 * jaw, 28.0), (0, 13.0 * jaw, 29.5), (0, 15.0 * jaw, 26.5)], [1.7, 1.2, .5]), .8)      # corne du museau
    w.add(limb([(0, -2.6, 9), (0, -5.6, 15), (0, -7.2 * jaw, 21.5), (0, -6.6 * jaw, 25.0)], [3.6, 3.1, 2.7, 1.9], None, ((0, 1, 0), .70)), 1.4)
    w.add(mir(limb([(3.0, 4.0, 9), (3.8, 7.0, 13.5), (2.8, 9.2, 19)], [1.2, 1.5, .7])), .8)      # arcades
    w.sub(mir(ell((4.6, 4.4, 14.6), (1.6, 1.5, 1.9))), .5)
    w.sub(limb([(0, .2, 11.0), (0, .4, 18), (0, .6, 34)], [.6, 3.3, 4.7]), .7)
    w.sub(mir(ell((2.0, 9.6, 27.5), (.8, .8, 1.1))), .3)
    o = v.mesh(w.D, M["or_a"], 4600)
    L = [tailler(o, 1.8, .85, 14, 5)]
    for s in (1, -1):
        L += [net(H.blob((s * 3.9, 4.5, 14.6), (1.0, 1.25, 1.45), "jadel", sub=2), 0)]
        for y, z, dy, l, r_ in ((5.6, 28.6, -5.6, 1.2, 1.0), (5.0, 25.2, -2.6, .4, .72), (4.6, 22.2, -2.3, .3, .66), (4.0, 19.4, -2.0, .2, .6)):
            L.append(net(pointe([(s * 1.5, y, z), (s * 1.6, y + dy * .6, z + .2), (s * 1.3, y + dy, z + l)], r_, .03, "nacre", 7, 6, None, [1, .8, .03]), 14))
        for y, z in ((-4.8, 24.6), (-4.6, 21.6), (-3.8, 18.8)):
            L.append(net(pointe([(s * 1.6, y, z), (s * 1.6, y + 2.6, z + .3)], .66, .03, "nacre", 4, 5), 14))
        for y, z, r_ in ((6.2, 21.5, 1.0), (7.0, 25.0, .8), (-5.2, 17.0, .85), (-6.0, 20.6, .7), (-1.0, 8.6, 1.0)):      # ecailles de jade
            L += [net(q, 18) for q in cabochon((s * (3.4 - .02 * z), y, z), r_, r_ * 1.2, "jadep", None, (s, 0, 0), .8, 8)]
        a = np.linspace(0, 1, 20)                                                 # volute de jade derriere l'oeil
        L.append(net(tube(np.stack([np.full(20, s * 4.35), 2.6 + (3.2 * (1 - a)) * np.cos(a * 9 + 1) * .8, 5.8 + (3.4 * (1 - a)) * np.sin(a * 9 + 1)], 1), np.interp(a, [0, .1, 1], [.05, .75, .45]), 5, M["jadep"]), 22))
    for i in range(6):                                                            # crete en gradins
        z, y = 3 + i * 3.6, 5.6 + 1.05 * i - .02 * i * i
        L.append(tailler(poutre([(0, y - .4, z), (0, y + 2.6 - .18 * i, z - .8)], [1.0, .75], [1.3, 1.0], "jadep" if i % 2 else "or_a", (1, 0, 0), 6, 8, 3, 20), 1.6, .4))
    return L


def lance_serpent():
    """Lance de Tlaccan : une longue feuille d'obsidienne sort de la gueule d'un serpent d'or a collerette de plumes."""
    armes.matieres()
    L = [poutre([(0, .4, -104), (0, -.4, -50), (0, .3, 0), (0, 0, 62)], [1.45, 1.35, 1.45, 1.7], [1.45, 1.35, 1.45, 1.7], "bois", (1, 0, 0), 2.3, 9, 22, 20)]
    poignee(L, -17, 17, 1.62, "cuirs" if "cuirs" in M else "cuir", "or_a", 1.8, 1.0)
    bagues(L, [(-19, 1.3, 2.4), (19, 1.3, 2.4), (-78, 1.5, 2.4), (-101, 1.6, 2.5)], "or_a", seg=10)
    for z0, z1 in ((26, 31), (34, 36.5), (-70, -66), (-62, -60)):                 # bagues de jade
        L.append(net(lathe([(1.7, z0), (2.15, z0 + .5), (2.15, z1 - .5), (1.7, z1)], 8, M["jadep"], "jade"), 18))
    q = np.linspace(38, 60, 44)                                                    # serpent de jade enroule
    L.append(net(tube(np.stack([np.cos(q * .75) * 2.1, np.sin(q * .75) * 2.1, q], 1), np.interp(q, [38, 41, 60], [.08, .75, .85]), 6, M["jadep"]), 24))
    for o in serpent_or():
        setV(o, getV(o) + (0, 0, 66))
        L.append(o)
    # Lame : feuille longue, dents taillees, coeur de jade
    W = [(0, 1.6), (.10, 1.9), (.24, 2.3), (.30, 6.6), (.34, 5.5), (.39, 7.4), (.425, 6.2), (.48, 7.5), (.515, 6.2), (.57, 7.0), (.605, 5.7), (.66, 6.1), (.695, 4.9), (.75, 4.9), (.80, 3.7), (.90, 2.0), (1, 0)]
    co = [(0, .1), (.30, .12), (.45, .16), (.8, .14), (1, .1)]
    k = lambda f: [(t, f * a) for t, a in co]
    L += tranche([(0, 0, 74), (0, 0, 156)], W, W, [(0, 1.5), (.3, 1.7), (.8, 1.1), (1, .08)],
                 [(-1, 0, "filv"), (-.70, .42, "obsid"), (-.40, .78, "obsid2"), (k(-1.7), 1.0, "or_a"), (k(-1.0), .80, "jadel"), (0, .72, "jadel"), (k(1.0), .80, "or_a"), (k(1.7), 1.0, "obsid2"), (.40, .78, "obsid"), (.70, .42, "filv"), (1, 0, None)], 72, angle=8)
    for s in (1, -1):                                                              # eclats de taille
        for i in range(9):
            z = 101 + i * 5.2
            for sy in (1, -1):
                y1 = 5.4 - .42 * i
                L.append(net(tube([(s * (1.32 - .06 * i), sy * 1.7, z), (s * (.92 - .05 * i), sy * (1.7 + y1 * .5), z + 1.8), (s * .28, sy * (y1 + .7), z + 2.4)], [.05, .15, .03], 4, M["filv"]), 0))
    # Collerette de plumes couchees vers l'arriere, longues plumes qui flottent
    r = np.random.default_rng(2)
    for lay, (n, z, l, w, ou, c1, c2, b) in enumerate(((9, 59, 30, 2.7, .42, NUIT * 1.6, JADE * 1.5, TURQ * 1.5), (8, 61, 20, 2.4, .62, JADE, JADEC, None), (8, 63, 11, 1.8, .95, OR * .6, OR * 1.1, None))):
        for i in range(n):
            a = (i + .5 * (lay % 2)) * TAU / n
            e = A3(math.cos(a), math.sin(a), 0)
            L.append(plume_(e * 2.0 + (0, 0, z), e * ou + (0, 0, -1), e, l * r.uniform(.85, 1.12), w, c1, c2, -.10, seed=lay * 20 + i, bout=b, n=7))
    for i, (l, dy) in enumerate(((44, .30), (38, .42), (50, .20))):
        L.append(plume_((0, 1.5, 57), (.22 * (i - 1), dy, -1), (0, 1, .2), l, 2.4, NUIT * 2, JADEC, .22, seed=90 + i, bout=TURQ * 1.6, n=10, larg=(.12, .3, .4, .5, .7, 1.0, .05)))
    for i in range(4):                                                             # grelots
        a = i * TAU / 4 + .4
        L.append(net(H.blob((math.cos(a) * 2.9, math.sin(a) * 2.9, 55.5), (.95, .95, 1.15), "or_a", sub=1), 18))
    # Talon : eclat d'obsidienne
    L += tranche([(0, .4, -100), (0, .4, -107), (0, .4, -121)], [(0, 1.5), (.3, 2.6), (1, 0)], [(0, 1.5), (.3, 2.6), (1, 0)], [(0, 1.5), (1, .1)], [(-1, .05, "filv"), (-.4, .8, "obsid2"), (.4, .8, "filv"), (1, .05, None)], 14, angle=8)
    for i in range(5):
        a = i * TAU / 5
        e = A3(math.cos(a), math.sin(a), 0)
        L.append(plume_(e * 1.6 + (0, 0, -99), e * .5 + (0, 0, 1), e, 11, 1.5, NUIT * 2, JADEC, -.1, seed=60 + i, n=7))
    return L


def matieres_itzel():
    mats3(coton=((.440, .390, .295), dict(soie=1)), coton2=((.440, .390, .295), dict(soie=1)), vertf=((.018, .115, .085), dict(soie=1)), jaguar=((.330, .190, .075), dict(soie=1)), cuirs=((.120, .060, .034), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), brunf=((.090, .050, .034), dict(soie=1)),
          jadep=((.030, .300, .175), dict(laque=1, metal=.18, hi=2.0)), turqp=((.040, .330, .360), dict(laque=1, metal=.18)), jadel=((.10, 1.0, .55), dict(glow=1)))
    mk("obsid", (.016, .024, .026), .14, .45, lo=.5, hi=2.8, edge=2.3, scale=.05, ao=4, bump=.03, cavity=.8, genre=None)
    mk("obsid2", (.030, .052, .050), .16, .45, lo=.5, hi=2.4, edge=2.2, scale=.05, ao=4, bump=.03, cavity=.8, genre=None)
    mk("filv", (.300, .520, .440), .18, .60, lo=.7, hi=1.5, edge=1.6, scale=.05, ao=4, bump=.03, cavity=.7, genre=None)
    armes.acier_("or_a", (.560, .310, .080), rough=.26)
    greca(), ocelles()
    M["gold"].diffuse_color, M["or_a"].diffuse_color = (.62, .40, .12, 1), (.66, .42, .13, 1)
    M["obsid"].diffuse_color, M["obsid2"].diffuse_color = (.05, .07, .08, 1), (.09, .13, .13, 1)
    M["crin"].diffuse_color = (.10, .08, .07, 1)


def coiffe():
    """Coiffe de guerre : bandeau d'or a gradins, serpent au front, trois rangs de plumes en eventail et une traine."""
    T = []
    r = np.random.default_rng(23)
    B_ = lambda a, dy=0.0, k=1.0: E0 + A3(math.sin(a) * 9.0 * k, 4.0 + dy, 5.4 + math.cos(a) * 8.0 * k)
    for lay, (n, am, l0, l1, w, dy, inc, c1, c2, b) in enumerate((
            (19, 1.78, 47, 34, 3.7, 3.4, .50, NUIT * 1.8, JADE * 1.7, TURQ * 1.6),
            (17, 1.70, 33, 26, 3.4, 2.2, .40, NUIT * 1.4, TURQ * 1.25, NUIT * 1.5),
            (16, 1.62, 21, 17, 2.9, 1.0, .30, JADE * .8, JADEC, None),
            (15, 1.55, 11, 9, 2.1, -.2, .18, OR * .45, OR * 1.05, None))):
        for i in range(n):
            a = am * ((i + .5) / n * 2 - 1)
            d = unit(A3(math.sin(a * .98), inc, math.cos(a * .98)))
            l = (l0 + (l1 - l0) * (abs(a) / am) ** 1.5) * r.uniform(.93, 1.05)
            T.append(plume_(B_(a, dy, .92), d, (math.sin(a) * .35, 1.0, -.45), l, w * r.uniform(.92, 1.08), c1, c2, .16, "head", seed=lay * 30 + i, bout=b, n=10 if lay < 2 else 7, fentes=3 if lay == 0 else 2, larg=(.16, .42, .80, .98, 1.0, .72, .05)))
        if lay == 0:                                                              # yeux d'or au bout des grandes plumes
            for i in range(1, n, 2):
                a = am * ((i + .5) / n * 2 - 1)
                d = unit(A3(math.sin(a * .98), inc, math.cos(a * .98)))
                l = (l0 + (l1 - l0) * (abs(a) / am) ** 1.5)
                h = A3(math.sin(a) * .35, 1.0, -.45)
                h = unit(h - d * (h @ d))
                p = B_(a, dy, .92) + d * l * .80 + h * l * .16 * .64
                T += [tag(q, "head") for q in cabochon(tuple(p - h * .7), 1.25, 1.9, "jadel", "or_a", tuple(-h), .45, 10, .5)]
    for lay, (ph, n, l) in enumerate(((1.25, 13, 9.5), (.80, 10, 8.5), (.35, 6, 7.5))):      # calotte de petites plumes derriere la tete
        for i in range(n):
            a = (i + .5 * (lay % 2)) * TAU / n
            e = A3(math.cos(a), 0, math.sin(a))
            nm = e * math.sin(ph) + A3(0, math.cos(ph), 0)
            p = E0 + A3(0, 5.0, 5.5) + nm * A3(8.6, 6.8, 8.6)
            T.append(plume_(p, e * math.cos(ph) + A3(0, -math.sin(ph) + .30, 0), nm, l, 2.3, JADE * .9 if lay % 2 else NUIT * 1.8, JADEC if lay % 2 else TURQ * 1.3, .06, "head", seed=400 + lay * 20 + i, n=6, fentes=1))
    c = E0 + A3(0, 13.2, 5.5)
    T += [tag(net(q, 20), "head") for q in cabochon(tuple(c), 4.2, 4.2, "or_a", "or_a", (0, 1, 0), 1.2, 14, .9)] + [tag(net(q, 20), "head") for q in cabochon(tuple(c + (0, .8, 0)), 2.2, 2.2, "jadep", "or_a", (0, 1, 0), .9, 12, .5)]
    # Traine : cinq longues plumes de quetzal dans le dos
    for i, (x, l, y) in enumerate(((-6, 66, 0), (-3, 78, 1.0), (0, 86, 1.8), (3.2, 76, 1.0), (6, 64, 0))):
        P0 = E0 + A3(x * .7, 11.0, 3.0)
        o = plume_(P0, (x * .010, .34, -1), (0, 1, .3), l, 3.0, NUIT * 1.7, JADEC * .95, -.10, seed=140 + i, bout=TURQ * 1.7, n=14, fentes=4, larg=(.20, .50, .60, .62, .70, .85, 1.0, .82, .05))
        T.append(tag(o, "hair", lambda P, z0=P0[2], l=l: .34 * np.clip((z0 - P[:, 2]) / l, 0, 1) ** 1.4))
    return T


def champion23():
    reset()
    rig("Quinn")
    matieres_itzel()
    brode("coton", "greca", 6.6, tuple(JADE * 1.2), (15.2, 21.6), .0, .95, .2)
    brode("coton2", "greca", 6.6, tuple(JADE * 1.2), (13.4, 19.6), .0, .95, .2)
    brode("vertf", "greca", 6.4, (.360, .250, .080), (1.6, 7.8), .3, .9, .3)
    brode("jaguar", "ocelles", 15.0, (.040, .022, .018), None, .0, .95)
    bd.PLANS.clear()
    bd.PLANS.update(coton=6.0, coton2=6.0, vertf=6.0, jaguar=5.5, obsid=3.6)
    o = []
    k = Chair(o, "femme", {"chest": 1.02, "neck": .98, "spine": 1.0, "clav": 1.06, "upper": 1.14, "fore": 1.10, "mi": 1.06, "thigh": 1.06, "shin": 1.05})
    jade, jadec, orl = (.022, .300, .180), (.10, .80, .46), (.78, .50, .15)
    v, T = tete4(k, TEINT, dict(menton=(0, .20, .95), menton2=(-.40, .2, .85), angle=(-.35, 0, .65), arcade=(0, .45, .20), racine=(0, .10, 0), nez=(0, .25, .35), base_nez=(0, .15, .30), aile=(.05, .05, .25), pommette=(.35, -.35, .10), joue=(.10, -.10, .20), bouche=(.05, 0, .55), levre=(0, -.28, .50), front=(0, -.10, 0), coin_ext=(.35, 0, .35), coin_int=(0, 0, -.05)), 14000, 1.04,
                 iris=(.20, .62, .34), sourcil=CHEV, levres=(.330, .085, .070), fard=jade, cils=True, fronce=.36, epais=.90, trait_=1.25,
                 marques=[([(3.0, -1.30), (4.6, -1.05), (6.4, -.10)], [.30, .46, .10], jade, .95, True), ([(3.2, -2.0), (4.7, -1.85), (6.0, -1.25)], [.05, .12, .03], orl, .95, True), ([(0, 2.4), (0, 4.6), (0, 7.2)], [.12, .30, .22], jade, .95, False), ([(.62, 3.0), (.72, 5.4)], [.05, .10], orl, .95, True),
                          ([(0, -8.25), (0, -9.5), (0, -10.8)], [.30, .24, .10], jade, .95, False), ([(4.9, -2.8), (4.9, -2.86)], [.13, .13], jadec, 1, True, .6), ([(5.5, -2.5), (5.5, -2.56)], [.10, .10], jadec, 1, True, .6), ([(4.4, -3.1), (4.4, -3.15)], [.09, .09], jadec, 1, True, .6)])
    T.append(tag(tailler(crane_cheveux(v, CHEV * 1.3, 6.9, 2.2, -7.2, .8, 0, 5.0, gonfle=.8), 2.4, .85), "head"))
    cap = v.nu - 1.2
    r = np.random.default_rng(5)
    for i in range(9):                                                            # cheveux tires vers l'arriere
        x = -.84 + 1.68 * i / 8
        D_ = [(x, -.90 + .42 * x * x, .60 - .26 * abs(x) ** 1.5), (x * .98, -.30 + .3 * x * x, .80 - .35 * abs(x)), (x * .72, .55, .45), (x * .30, 1.0, -.20)]
        T.append(tag(meche4(sur_crane(v, cap, D_, .1, 1.6, n=8), 2.0 * r.uniform(.85, 1.15), CHEV * r.uniform(.9, 1.6), A3(.05, .10, .10), 10, (.35, 1, 1, .9, .5), ep=.5), "head"))
    for s in (1, -1):                                                             # deux nattes cerclees d'or devant les epaules
        P = [E0 + (s * 6.2, 6.0, -1.5), E0 + (s * 9.0, 2.5, -8.5), E0 + (s * 9.6, -4.0, -16.0), E0 + (s * 8.6, -11.4, -25.0), E0 + (s * 7.8, -13.8, -38.0)]
        T += tresse(P, [1.7, 1.9, 1.8, 1.6, 1.2], CHEV * 1.5, A3(.05, .12, .11), 14, "hair", (1, -1), .8, 7 + s)
        for z_ in (.62, .97):
            Q = spline(np.array(P, float), 60)
            i_ = int(z_ * 58)
            d = unit(Q[i_ + 1] - Q[i_])
            T.append(tag(net(tube([Q[i_] - d * 1.3, Q[i_] - d * .7, Q[i_] + d * .7, Q[i_] + d * 1.3], [1.7, 2.05, 2.05, 1.7], 8, M["or_a"]), 22), "hair"))
        T.append(plume_(P[-1] + (0, -.4, -.5), (s * .10, -.10, -1), (0, -1, 0), 12, 1.5, JADE, JADEC, .05, "hair", .1, seed=170 + s, n=7))
        c = E0 + (s * 8.3, .6, -2.6)                                              # tampons d'oreille en jade
        T += [tag(q, "head") for q in cabochon(tuple(c), 2.0, 2.0, "jadep", "or_a", (s, -.30, 0), .7, 14, .7)]
        T.append(tag(net(H.blob(tuple(c + (s * .8, -.3, 0)), (.7, .7, .7), "or_a", sub=2), 20), "head"))
        for i in range(3):
            T.append(tag(net(tube([c + (s * .3, (i - 1) * .9, -1.6), c + (s * .3, (i - 1) * 1.1, -4.4 - (i == 1))], [.30, .55], 5, M["or_a"]), 20), "head"))
    # Bandeau d'or a gradins et son serpent
    TH = np.linspace(-PI, PI, 48, endpoint=False)[None]
    kk = np.linspace(1, -1, 4)[:, None]
    G = enroule(v, cap, E0 + A3(0, 1.0, -10), E0 + A3(0, 1.0, 14), TH, (8.4 - 1.4 * np.abs(np.sin(TH)) ** 1.5 - 1.6 * np.maximum(-np.cos(TH), 0) + 1.5 * kk + 10) / 24, 2.0, 18, .8, True)
    T.append(tag(coque(G, "cuirs", "or_a", tuple(E0 + (0, 1, 6)), .7, .5, .25, .16, -.2, 48, 5, True, (1, 1, 0, 0), angle=26), "head"))
    for i in range(11):                                                           # plaques en gradins, de plus en plus hautes vers le front
        a = (i - 5) * .27
        if i == 5:
            continue
        h_ = 4.6 - .34 * abs(i - 5)
        c = E0 + A3(math.sin(a) * 9.9, 1.0 - math.cos(a) * 10.6, 7.6)
        n_ = unit(A3(math.sin(a), -math.cos(a), .12))
        T.append(tag(tailler(poutre([c, c + (0, 0, h_ * .55)], [1.35], [.55], "or_a", tuple(n_), 7, 8, 3, 20), 2.4, .3), "head"))
        T.append(tag(poutre([c + (0, .2, h_ * .5), c + (0, .5, h_)], [.80], [.5], "jadep" if i % 2 else "or_a", tuple(n_), 7, 8, 3, 20), "head"))
    for q in serpent_or(.8):
        place(q, (0, 0, 0), (0, 0, 0), .36)
        P = getV(q)
        setV(q, np.stack([P[:, 0] * 1.15, -P[:, 2], P[:, 1]], 1))                  # la gueule vers l'avant, le crane vers le haut
        T.append(tag(place(q, tuple(E0 + (0, -8.6, 9.6)), (-10, 0, 0)), "head"))
    T += coiffe()
    log("tete")
    tv, D = k.vt, k.T
    # Peau visible
    o.append(chair_(k, TRONC, lambda p: p[:, 2] > 132, TEINT, "auto", 1.0, nom="gorge"))
    o.append(chair_(k, BRAS + AVANT, None, TEINT, "auto", .6, nom="bras"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        o.append(chair_(k, MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, TEINT, t, .6, nom="main"))
    o.append(chair_(k, CUISSE + TIBIA, lambda p: (p[:, 2] < 90) & (p[:, 2] > 34), TEINT, "auto", .6, nom="jambes"))
    o.append(chair_(k, PIED + TIBIA, lambda p: p[:, 2] < 14, TEINT, "auto", .45, nom="pieds"))
    # Tunique de coton, frise en gradins au bas ; dessous sombre
    corsage(k, D, lambda a: 143.0 - 5.0 * np.exp(-(a / .5) ** 2) - 6.5 * np.exp(-((np.abs(a) - 1.5) / .5) ** 2), lambda a: 88.0 + 0 * a, "coton", "vertf", .7, .5, 0, 1.2, None, .8, lisse=1.0, nv=20, t="auto")
    q = chair_(k, TRONC, lambda p: p[:, 2] < 96, TEINT, "auto", .4, "brunf", "culotte", .5)
    o.append(q)
    k.membre(fourreau(k.g, k.h + (.4, 0, 0), (.50, 1), ([.50, .60, .75, 1], [8.7, 8.8, 9.3, 9.8]), "brunf", "or_a", 4, .4, 14, 44, .6, .7, (1, 0), dos=True, seed=3, nv=12))
    # Pectoral : trois rangs de plaques de jade serties d'or, grand disque, grelots
    zc = 150.5

    def poitrine(a, r_, off):
        Q = tv.onto(D, np.stack([np.sin(a) * r_, 0 * a, zc - np.cos(a) * r_ * 1.06], -1).reshape(-1, 3), (0, -1, 0), off)
        return Q.reshape(*a.shape, 3)
    for lay, (r0, r1, n, m_) in enumerate(((7.4, 11.0, 9, "jadep"), (11.3, 15.2, 13, "turqp"), (15.5, 19.8, 15, "jadep"))):
        am = (1.42, 1.40, 1.18)[lay]
        for i in range(n):
            a0, a1 = am * (i / n * 2 - 1) + .018, am * ((i + 1) / n * 2 - 1) - .018
            aa, rr = np.meshgrid(np.linspace(a0, a1, 5), np.linspace(r0, r1, 5))
            G = poitrine(aa, rr + (.7 * np.cos((aa - a0) / (a1 - a0) * PI - PI / 2) * (rr - r0) / (r1 - r0) if lay == 2 else 0), 1.5 + .5 * lay * 0)
            o.append(tag(coque(G, m_ if i % 4 != 2 else ("turqp" if m_ == "jadep" else "jadep"), "or_a", (0, 12, 135), .55, .45, .22, .12, -.9, 3, 3, False, (1, 1, 1, 1), simple=True, gonfle=.25, angle=22), "chest"))
        aa = np.linspace(-am, am, 40)
        o.append(tag(net(tube(poitrine(aa, 0 * aa + r1 + .15, 1.7), .42, 5, M["or_a"]), 24), "chest"))
    c = poitrine(np.array([0.0]), np.array([15.6]), 2.4)[0]
    o += [tag(net(q, 20), "chest") for q in cabochon(tuple(c), 3.6, 3.6, "jadep", "or_a", (0, -1, .12), 1.0, 16, 1.0)]
    o += [tag(net(q, 0), "chest") for q in cabochon(tuple(c + (0, -.9, .1)), 1.4, 1.4, "jadel", "or_a", (0, -1, .12), .6, 12, .45)]
    for i in range(8):                                                            # rayons du soleil autour du disque
        a = i * TAU / 8 + PI / 8
        e = A3(math.cos(a), 0, math.sin(a))
        o.append(tag(net(pointe([c + e * 4.0 + (0, -.3, 0), c + e * 6.0 + (0, .1, 0)], .8, .04, "or_a", 5, 4, ((0, 1, 0), .5)), 14), "chest"))
    for i in range(12):                                                           # grelots au bord
        a = 1.08 * (i / 11 * 2 - 1)
        p = poitrine(np.array([a]), np.array([20.8]), 2.0)[0]
        o.append(tag(net(H.blob(tuple(p + (0, 0, -.6)), (.8, .8, 1.05), "or_a", sub=1), 18), "chest"))
    TH = np.linspace(.95, TAU - .95, 40)[None]                                      # le collier continue derriere
    G = enroule(tv, D, (0, -1, 80), (0, -1, 160), TH, (np.linspace(148.6, 141.5, 5)[:, None] - 80) / 80, 1.0, 34, 1.4)
    o.append(tag(coque(G, "jadep", "or_a", (0, -1, 140), .6, .7, .24, .14, -.4, 32, 6, False, (1, 1, 1, 1), fil=(.6, .4), angle=20), "chest"))
    # Epaule gauche : mante de plumes
    S = k.a + A3(-1.5, 0, 1.5)
    r = np.random.default_rng(9)
    for lay, (z_, n, l, w, R_, c1, c2, b) in enumerate(((-3.5, 11, 21, 3.2, 8.2, NUIT * 1.7, JADE * 1.6, TURQ * 1.5), (.5, 10, 15, 2.9, 7.8, NUIT * 1.3, TURQ * 1.2, None), (3.6, 9, 10, 2.5, 6.6, JADE, JADEC, None))):
        for i in range(n):
            a = -2.0 + 4.0 * (i + .5) / n
            e = A3(math.cos(a), math.sin(a), 0)
            p = S + e * A3(R_, R_ * 1.05, 0) + (0, 0, z_ + 1.5 * math.cos(a))
            o.append(plume_(p - e * 2.0, e * .50 + A3(.10, 0, -1), e, l * r.uniform(.88, 1.1), w, c1, c2, -.14, "pad_l", seed=200 + lay * 20 + i, bout=b, n=7))
    ep_ = lambda u, w_: np.moveaxis(S + A3(1, 0, -.35) * (w_ * 11.0 - 3.0)[..., None] + A3(0, 1, 0) * ((u * 2 - 1) * (6.4 + 2.2 * np.sin(w_ * PI * .6)))[..., None] + A3(.35, 0, 1) * (4.9 - 3.2 * (u * 2 - 1) ** 2 - 3.4 * w_ ** 2.0)[..., None], -1, 0)
    k.membre(coque(grille(ep_, 12, 17), "obsid", "or_a", tuple(S - (0, 0, 8)), .8, .9, .4, .2, -.6, 14, 10, False, (1, 1, 1, 1), fil=(.6, .4), angle=14), "pad_l", "l")
    P = [(5.0, -11.5, 147.5), (9.0, -9.5, 149.5), (13.0, -6.0, 150.8), (S[0] + 1, -2.0, S[2] + 4.6)]          # lanieres qui tiennent la plaque
    for s in (1, -1):
        o.append(tag(ruban([(x, y if s > 0 else 5.0 - y * .55, z - (0 if s > 0 else 1.0)) for x, y, z in P], 1.1, "cuirs", "or_a", (0, 0, 1) if s > 0 else (0, 0, 1), "auto", 0.0, .5, .3, 20, None, 0, 4, (0, 2, 140)), "auto"))
    for q in cabochon(tuple(S + A3(2.6, 0, 6.2)), 2.2, 2.2, "jadel", "or_a", unit(A3(.40, 0, 1)), .8, 12, .8):
        k.membre(net(q, 20), "pad_l", "l")
    # Bras : anneaux d'or, garde d'obsidienne a droite, bandes et grelots a gauche
    k.membre(fourreau(k.b, k.a, (.46, .60), ([.46, .53, .60], [6.0, 6.5, 6.0]), "or_a", None, 0, 0, 6, 32, .6, .3, (0, 0), nv=5), "upperarm_l", "r")
    k.membre(fourreau(k.b, k.a, (.505, .555), ([0, 1], [6.95, 6.95]), "jadep", None, 0, 0, 4, 32, .4, .3, (0, 0), nv=3), "upperarm_l", "r")
    TH_ = np.linspace(-PI, PI, 32, endpoint=False)[None]
    k.membre(coque(enroule(k.vb, k.A, k.c, k.b, TH_, np.linspace(.80, .08, 9)[:, None], .4, 18, 1.0, True), "cuirs", "or_a", tuple((k.b + k.c) / 2), .5, .6, .2, .14, -.2, 32, 9, True, (1, 1, 0, 0), True, angle=26), "lowerarm_l", "r")
    n0 = len(o)
    lames_bras(k, "obsid", "or_a", .12, .80, 3, 1.3, 1.30, (.62, .62, .48), 2.2, .5, fil=None)
    o[:] = [q for i, q in enumerate(o) if i < n0 or getV(q)[:, 0].mean() < 0]
    for q in bandage(k.vb, k.A, k.c, k.b, .02, .52, 5, 1.7, "vertf", .5, 3):
        k.membre(q, "lowerarm_l", "l")
    for t_, m_ in ((.60, "or_a"), (.68, "jadep"), (.76, "or_a")):
        k.membre(fourreau(k.c, k.b, (t_, t_ + .055), ([0, 1], [5.6 + t_, 5.6 + t_]), m_, None, 0, 0, 4, 28, .6, .3, (0, 0), nv=3), "lowerarm_l", "l")
    # Pagne : jupe courte de jaguar a droite, deux longs pans brodes, ceinture d'or et de jade
    def jup(u_, v_):
        a_ = -2.75 + 4.55 * u_                                                     # angle 0 = devant ; peau de jaguar sur la hanche droite
        r_ = 16.6 + 7.0 * v_
        z = 97.0 - (25.0 + 7.0 * np.sin(a_ * 1.0 - 1.2) + 1.6 * np.sin(a_ * 6)) * v_
        r_ = r_ + .8 * pli(a_ * 6) * v_
        return np.sin(a_) * r_ * 1.04, -1.8 - np.cos(a_) * r_ * .84, z
    ondj = lambda P: .25 * np.clip((97 - P[:, 2]) / 40, 0, 1) ** 1.4
    jc = lambda u_, v_: jup(.02 + .96 * u_, v_)
    q = dict(prof=[(15.4, 98.0), (19.4, 88), (21.6, 76.0)])
    o.append(jupe(q["prof"], 9, 1.0, "vertf", "or_a", 0, 0, .84, -1.8, 3, .5, .9, 14, 90, None, None, None, .2))
    o.append(pan(jc, "jaguar", "cuirs", 14, 60, .7, .7, (0, -1.8, 80), "skirt", ondj, (0, 1, 1, 1), "brunf", None, 44, 10))
    ch = dechire(12, 6, (0, 1.2), 0)
    f = lambda u_, w_: ((u_ * 2 - 1) * (7.4 + 1.8 * w_), -15.6 - 7.0 * w_ ** 1.1 + 2.2 * np.abs(u_ * 2 - 1) ** 2 + .8 * pli(u_ * 9 + 1) * w_, 98.0 - (57 - 9.0 * np.abs(u_ * 2 - 1) ** 1.6) * w_)
    o.append(pan(f, "coton2", "or_a", 24, 21, .5, 1.1, (0, 40, 80), "skirt", .32, (0, 1, 1, 1), "vertf", (.8, .4), 16, 22))
    f2 = lambda u_, w_: ((u_ * 2 - 1) * (8.4 + 3.0 * w_), 12.6 + 9.0 * w_ ** 1.1 - 2.0 * np.abs(u_ * 2 - 1) ** 2 + 1.0 * pli(u_ * 11 + 2) * w_, 98.0 - (62 - 10.0 * np.abs(u_ * 2 - 1) ** 1.6) * w_)
    o.append(pan(f2, "coton2", "or_a", 24, 21, .5, 1.1, (0, -40, 80), "skirt", .32, (0, 1, 1, 1), "vertf", (.8, .4), 16, 22))
    for x, z, m_ in ((0, 73, "jadep"), (0, 64, "or_a")):                           # plaques cousues sur le pan
        w_ = (98 - z) / 57
        p = A3(x, -15.6 - 7.0 * w_ ** 1.1 - 1.4, z)
        o += [tag(net(q_, 18), "skirt", .08) for q_ in cabochon(tuple(p), 2.2 if m_ == "jadep" else 1.3, 2.8 if m_ == "jadep" else 1.3, m_, "or_a", (0, -1, .1), .7, 12 if m_ == "jadep" else 8, .5)]
    o.append(bague(tv, D, 98.5, 3.4, .3, .8, "cuirs", "or_a", 2.2, .9, t="pelvis", bord=.7))
    for i in range(13):                                                           # mosaique de la ceinture
        a = (i - 6) * .30
        p = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), np.array([[a]]), np.array([[(98.5 + .3 * math.sin(a + .8) - 70) / 90]]), 3.2, 30, 0)[0, 0]
        n_ = unit((p - (0, -1.2, p[2])) * (1, 1, 0))
        if i != 6:
            o.append(tag(tailler(poutre([p - (0, 0, 1.9), p + (0, 0, 1.9)], [1.75], [.5], "jadep" if i % 2 else "turqp", tuple(n_), 7, 8, 3, 20), 2, .3), "pelvis"))
    p = tv.onto(D, [(0, 0, 98.5)], (0, -1, 0), 3.4)[0]
    o += [tag(net(q_, 20), "pelvis") for q_ in cabochon(tuple(p), 4.2, 4.2, "or_a", "or_a", (0, -1, 0), 1.2, 14, .8)] + [tag(net(q_, 0), "pelvis") for q_ in cabochon(tuple(p + (0, -1.0, 0)), 1.7, 1.7, "jadel", "or_a", (0, -1, 0), .7, 12, .5)]
    for i in range(10):
        a = i * TAU / 10
        e = A3(math.cos(a), 0, math.sin(a))
        o.append(tag(net(pointe([p + e * 2.4 + (0, -1.2, 0), p + e * 3.9 + (0, -.8, 0)], .5, .04, "jadep", 4, 4), 14), "pelvis"))
    for i, (x, l) in enumerate(((13.6, 24), (15.4, 30), (16.6, 22))):              # plumes pendues a la hanche gauche
        o.append(plume_((x, -7.5 + 4.5 * i, 97), (.16, -.08 + .06 * i, -1), (1, -.4, 0), l, 2.7, NUIT * 2, JADEC, .06, "skirt", .25, seed=260 + i, bout=TURQ * 1.6 if i == 1 else None, n=9))
        o.append(tag(net(H.blob((x, -7.7 + 4.5 * i, 97.4), (1.2, 1.2, 1.5), "or_a", sub=2), 20), "pelvis"))
    # Jambes : greves d'obsidienne, genou de jade, plumes au mollet, sandales
    F = k.L.copy()
    vj = k.vj
    TH_ = np.linspace(-PI, PI, 36, endpoint=False)[None]
    k.membre(coque(enroule(vj, F, k.p, k.g, TH_, np.linspace(.88, .12, 12)[:, None] + .03 * np.cos(TH_), .4, 16, 1.0, True), "cuirs", "or_a", tuple((k.p + k.g) / 2), .5, .6, .2, .14, -.2, 36, 12, True, (1, 1, 0, 0), True, angle=26), "calf_l")
    jambiere(k, F, "obsid", "or_a", 9, 42, 1.45, 1.8, 1.5, 7.5, .8, fil=(.6, .4))
    sangles_nettes(k, F, (15, 26, 36), "vertf", "or_a", .9)
    for q in cabochon(tuple(k.g + (.4, -8.6, -1.0)), 2.3, 2.8, "jadep", "or_a", (0, -1, .1), .9, 12, .6):
        k.membre(net(q, 20), "calf_l")
    for z in (32, 24, 16.5):                                                      # dents de jade sur la crete
        p = vj.onto(F, [(k.p[0] + (k.g[0] - k.p[0]) * z / 45, 0, z)], (0, -1, 0), 3.0)[0]
        k.membre(net(pointe([p + (0, .3, -1.8), p + (0, -.7, 0), p + (0, .3, 1.8)], .9, .05, "jadep", 5, 4, None, [.05, 1, .05], 10), 10), "calf_l")
    for i in range(7):                                                            # plumes derriere le mollet
        a = PI + (i - 3) * .42
        e = A3(math.sin(a), -math.cos(a), 0)
        c = k.p + (k.g - k.p) * .82 + e * 5.6
        k.membre(plume_(c, e * .42 + A3(0, 0, -1), e, 13.5 - 1.2 * abs(i - 3), 2.1, NUIT * 2, JADEC if i % 2 else TURQ * 1.3, -.12, seed=300 + i, n=7), "calf_l")
    w = vj.new()                                                                  # sandales : semelle, brides
    w.D = k.L.copy()
    semelle = np.maximum(vj.Z - 1.3, .02 - vj.Z)
    k.membre(tailler(plaque(vj, w.D, -1.0, .9, semelle, "cuirs", 1500, .3), 3.0, .5), "foot_l")
    for (y0, dz) in ((-14.5, .10), (-9.0, .32), (-4.5, .60)):
        k.membre(plaque(vj, w.D, .05, .75, np.maximum(np.abs(vj.Y - y0 - dz * vj.Z) - .95, 1.0 - vj.Z), "cuirs", 700, .2), "foot_l")
    k.membre(net(H.blob((k.e[0], -13.8, 4.6), (1.3, 1.1, .9), "jadep", sub=2), 20), "foot_l")
    for i in range(9):                                                            # grelots de cheville
        a = i * TAU / 9
        k.membre(net(H.blob((k.p[0] + math.cos(a) * 5.6, k.p[1] + .6 + math.sin(a) * 5.8, 10.2), (.85, .85, 1.0), "or_a", sub=1), 18), "calf_l")
    o += [to_hand(q, -1) for q in lance_serpent()]
    log("corps")
    return o, T


if __name__ == "__main__":
    point_entree(globals(), 23, lance_serpent, matieres_itzel)
