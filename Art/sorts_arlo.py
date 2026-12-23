"""Les cinq icones d'Arlo (256 x 256) : P Rappel, A Dague rebondissante, Z En l'air, E Tour de passe, R Grand final.

Lancer : pool.ps1 -Max 2 'sorts_arlo:p27_P p27_0 p27_1' 'sorts_arlo:p27_2 p27_3'      puis 'sorts_arlo:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y
from sdf import bead, mir, smax
import h_arlo as ha

I.vecu = sys.modules["vecu"]
SANG = [(0, (.030, .002, .003)), (.28, (.34, .010, .010)), (.55, (1.15, .070, .045)), (.82, (2.3, .46, .28)), (1, (3.0, 1.7, 1.3))]


def matieres_():
    import armes
    reset()
    ha.mats3(ecar=((.560, .024, .020), dict(soie=1)), nuit=((.040, .030, .050), dict(soie=1)), creme=((.680, .600, .470), dict(soie=1)), rubis=((1.0, .085, .050), dict(glow=1)), planche_=((.160, .070, .036), dict(rough=.5, streak=(.05, 1, 1), scale=.12, bump=.12, ao=8)))
    armes.matieres()
    sys.modules["vecu"].matieres()
    I.nacre("masque", 1.0, .30)


def dague_(l, r=(0, 0, 0), s=1.0, longueur=62.0):
    """La dague de lancer, milieu a l'origine, pointe vers +Z."""
    o = ha.dague(longueur)
    pose(o, (0, 0, -24), (0, 0, 90), 1.0)                                            # le plat de la lame face a la camera
    return pose(o, l, r, s)


def confettis(n, seed, R=(80, 40, 70), t=(4.0, 7.5), c=(0, 0, 0)):
    g = np.random.default_rng(seed)
    L = []
    for i in range(n):
        s = g.uniform(*t)
        o = mesh("confetti", [(0, 0, -1.5), (1, 0, 0), (0, 0, 1.5), (-1, 0, 0), (0, .12, -1.5), (1, .12, 0), (0, .12, 1.5), (-1, .12, 0)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M[("ecar", "creme", "nuit", "ecar", "or_a")[i % 5]], False)
        L.append(place(o, tuple(np.asarray(c) + g.uniform(-1, 1, 3) * R), tuple(g.uniform(-60, 60, 3)), s))
    return L


def etoile(T, p, l, w, a0=45, k=1.6):
    """Eclat a quatre branches."""
    for a, m in ((a0, 1), (a0 + 90, 1), (a0 + 45, .45), (a0 + 135, .45)):
        u = np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))
        q, _, _ = trait([p - u * l * m, p, p + u * l * m], [.001, w * (m ** .5), .001], 11)
        T.ajoute(np.clip(q, 0, 1) ** .8 * k, (2.8, 1.5, 1.2))
    halo(T, p, l * .42, (2.8, .60, .35), 1.0, 1.5)


def p27_P():
    """Rappel : le rideau s'ouvre, une dague plantee attend dans le rond de lumiere."""
    matieres_()
    o = []
    for s in (1, -1):
        n, m = 70, 110
        w, u = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
        x1 = np.interp(w, [0, .20, .42, .60, .66, .80, 1], [2, 10, 30, 56, 60, 50, 44])
        x1 = flou(x1, 3) if False else x1
        x_ = 104 + (x1 - 104) * u
        y_ = 14 + 5.2 * np.sin(u * 24 + 3 * np.sin(w * 2.4) + s) * (.55 + .45 * np.abs(w - .63)) + 6 * u * np.sin(w * PI)
        z_ = 82 - 160 * w - 10 * np.sin(u * PI * .5) * np.exp(-((w - .42) / .22) ** 2)
        F = [(i * m + j_, i * m + j_ + 1, (i + 1) * m + j_ + 1, (i + 1) * m + j_) for i in range(n - 1) for j_ in range(m - 1)]
        V = np.stack([s * x_, y_, z_], -1).reshape(-1, 3)
        q = mesh("rideau", V, F if s < 0 else [f[::-1] for f in F], M["ecar"])
        if getN(q)[:, 1].mean() > 0:
            q.data.flip_normals()
        o.append(q)
        a = np.linspace(0, PI, 20)                                                      # embrasse doree
        o.append(tu(np.stack([s * (104 - 46 * np.sin(a / 2) ** 1.0), 10 - 12 * np.sin(a), -20 + 3 * np.cos(a)], 1), 3.4, 10, "gold"))
        o.append(tu([(s * 62, -1, -21), (s * 60, -4, -30), (s * 61, -4, -48)], [2.4, 5.4, 6.4], 12, "gold", 14))
    for i in range(5):                                                                  # lambrequin
        a = np.linspace(0, 1, 40)
        w, u = np.meshgrid(np.linspace(0, 1, 16), a, indexing="ij")
        x0 = -100 + 40 * i
        z_ = 80 - w * (9 + 17 * np.sin(u * PI))
        V = np.stack([x0 + 40 * u, 0 - 5 * np.sin(u * PI) * np.sin(w * PI) + 1.0 * np.sin(w * 16), z_], -1).reshape(-1, 3)
        F = [(p * 40 + q, p * 40 + q + 1, (p + 1) * 40 + q + 1, (p + 1) * 40 + q) for p in range(15) for q in range(39)]
        q = mesh("lamb", V, F, M["ecar"])
        if getN(q)[:, 1].mean() > 0:
            q.data.flip_normals()
        o += [q, tu(V[-40:] + (0, -.6, 0), 1.9, 8, "gold")]
    sol = []
    for i in range(11):
        y = -56 + 12 * i
        sol.append(place(H.blob((0, 0, 0), (120, 5.7, 3), "planche_", sub=4), (0, y, -63)))
    d = dague_((2, -22, -18), (0, 168, 0), 1.18)
    vue(64, 36, 7, 0, (0, 0, 2))
    lumiere((1, .94, .86), 2.3, (1, .14, .08), 6, (1, .20, .12), 6, (.085, .060, .075))
    s_ = bpy.data.lights.new("spot", "SPOT")
    s_.energy, s_.color, s_.spot_size, s_.spot_blend, s_.shadow_soft_size = 2.4e6 * I.PT, (1, .90, .76), math.radians(34), .35, 4
    q = bpy.data.objects.new("spot", s_)
    q.location = (0, -40, 190)
    bpy.context.scene.collection.objects.link(q)
    im, idg = photo(o + sol + d), photo(d)
    T = Toile()
    fond(T, (.008, .003, .006), (.050, .008, .014), (.60, .045, .035), (0, .1), 1.1, .9, 4, "nuage")
    sujet(T, im, None, None, 1.25, 0, 1.3)
    k = np.clip(1 - np.abs(X - .01) / (.16 + .26 * np.clip((.98 - Y) / 1.6, 0, 1)), 0, 1) ** .7 * sstep(-.80, -.45, Y)              # cone du projecteur
    T.ajoute(k * (.30 + .12 * bruit(X * 3, Y * 1.2, 3, 4)), (1.5, .95, .70))
    p = proj([(-6, -22, -58)])[0]
    halo(T, p, .40, (2.0, .30, .16), .9, 1.5, .36)
    sujet(T, idg, (3.0, .60, .40), (3.0, 1.1, .8), 1.30, .55, 1.3)
    etoile(T, proj([(-7, -30, -52)])[0], .26, .024, 0, 1.3)
    etoile(T, proj([(10, -30, 20)])[0] + (0, .02), .15, .018, 45, 1.0)
    etincelles(T, 40, p, 1.0, SANG, 6, 90, .8, .0060, .06, 2.3, .2)
    fini(T, "p27_P")


def p27_0():
    """Dague rebondissante : trois ricochets, un zigzag ecarlate."""
    matieres_()
    K = [np.array(q) for q in ((-1.05, .20), (-.62, .74), (-.30, -.70), (.22, .48))]
    fin = np.array((.52, -.40))
    d = fin - K[-1]
    ang = math.degrees(math.atan2(d[0], d[1]))
    vue(56, 34)
    o = dague_((21, 0, -13), (0, ang, 0), 1.10)
    vue(56, 34)
    lumiere((1, .96, .92), 3.0, (1, .16, .08), 10, (1, .45, .35), 9, (.10, .085, .115))
    im = photo(o)
    T = Toile()
    fond(T, (.006, .004, .010), (.034, .010, .024), (.38, .030, .034), (.30, -.10), 1.15, 1.0, 5, (62,))
    for i, (a, b) in enumerate(zip(K, K[1:] + [fin])):
        w = .030 + .016 * i
        q, t, _ = trait([a, b], [w * .55, w], 12)
        T.ajoute(flou(np.clip(q, 0, 1).astype(np.float32), 12) * (.5 + .25 * i), (1.7, .16, .10))
        I_ = np.clip(q, 0, 1) ** .7 * (.45 + .14 * i + .20 * t)
        T.couvre(rampe(np.clip(I_, 0, 1), SANG), sstep(0, .30, q) * .95)
        for e in (-.055, .060):
            u = (b - a) / np.linalg.norm(b - a)
            n = np.array((-u[1], u[0]))
            q, t, _ = trait([a + n * e * .3 + u * .1, b + n * e], [.002, .008, .003], 9)
            T.ajoute(np.clip(q, 0, 1) * .55, (1.9, .32, .20))
    for i, p in enumerate(K[1:]):
        anneau(T, p, .15 + .02 * i, .030, (1, .20, .12), .75, .9, i, .5, 20 * i)
        etoile(T, p, .24 + .05 * i, .026, 20 + 30 * i, 1.4)
    sujet(T, im, (3.0, .60, .40), (3.0, 1.1, .8), 1.40, .95, 1.3)
    halo(T, proj([getV(o[0])[np.argmin(getV(o[0])[:, 2])]])[0], .12, (3, 1.6, 1.2), 1.0, 1.5)
    etincelles(T, 60, (.2, 0), 1.3, SANG, 3, None, .5, .0062, .10, 2.4, .2)
    fini(T, "p27_0")


def p27_1():
    """En l'air : la dague tournoie au-dessus du rond de lumiere."""
    matieres_()
    c = (0, 0, 12)
    vue(60, 34)
    lumiere((1, .96, .92), 3.0, (1, .16, .08), 10, (1, .45, .35), 9, (.10, .085, .115))
    ims = []
    for a in (-78, -52, -27):                                                            # la trace de sa rotation
        g = dague_(c, (0, a, 0), 1.06)
        ims.append(photo(g))
        for q in g:
            q.hide_render = True
    d = dague_(c, (0, 0, 0), 1.18)
    im = photo(d)
    T = Toile()
    p = proj([c])[0]
    fond(T, (.008, .004, .010), (.050, .011, .024), (.62, .045, .036), (0, .1), 1.15, 1.0, 6, (90,))
    for x0, w, y0, y1 in ((-.62, .030, -1.1, .35), (-.40, .050, -1.1, .60), (.42, .050, -1.1, .52), (.66, .030, -1.1, .25), (0, .20, -1.25, .3), (-.86, .020, -1.1, .0), (.88, .022, -1.1, .1)):                       # l'elan vers le haut
        q, t, _ = trait([(x0 * 1.15, y0), (x0, (y0 + y1) / 2), (x0 * .92, y1)], [w, w * .8, .003], 12)
        T.ajoute(rampe(np.clip(q, 0, 1) * (.72 - .55 * t), SANG) * sstep(0, .3, q)[..., None] * .75)
    b = np.array((0, -.80))
    for R, k in ((.74, 1.0), (.46, .8)):
        anneau(T, b, R, .05, (1, .20, .12), .26, k, int(R * 20), .4)
    halo(T, b, .62, (1.9, .22, .12), .9, 1.6, .30)
    for i, g in enumerate(ims):
        sujet(T, g, (2.4, .30, .18), (2.4, .4, .25), .80, .15, .8, o=.20 + .14 * i, sat=1.6)
    R = .78
    for a0, a1, w, k in ((190, 92, .17, 1.0), (10, -88, .17, 1.0), (178, 112, .09, .8), (-2, -68, .09, .8)):
        arc(T, p, R if w > .1 else R * .76, a0, a1, w, (1, .16, .09), 1.0, 0, int(abs(a0)), k, 1.0, .75)
    sujet(T, im, (3.0, .60, .40), (3.0, 1.1, .8), 1.40, .95, 1.3)
    etoile(T, proj([(0, -4, 56)])[0] - (0, .02), .22, .024, 0, 1.4)
    etincelles(T, 56, (0, -.5), 1.4, SANG, 4, 90, .35, .0062, .10, 2.4, .2)
    fini(T, "p27_1")


def p27_2():
    """Tour de passe : le masque au long nez surgit d'une bouffee de fumee rouge."""
    matieres_()
    v = Vol((-46, -92, -44), (46, 14, 42), .72)
    x, y, z = v.X, v.Y, v.Z
    D = (np.sqrt((x / 34) ** 2 + ((y - 6) / 34) ** 2 + (z / 46) ** 2) - 1) * 34
    reg = np.maximum(np.maximum(-(z + 13 + .22 * np.abs(x) - 7 * np.exp(-(x / 11) ** 2)), z - 29 + .010 * x * x), y - 4 - .1 * np.abs(x))
    reg = np.broadcast_to(reg, v.n).astype(np.float32)
    D = np.broadcast_to(D, v.n).astype(np.float32)
    trou = v.full(mir(limb([(8.5, -34, .5), (17, -31, 3.0), (27, -22, 7.0)], [2.6, 5.4, 1.2], None, ((0, 1, 0), 6.0))))
    v.D = smax(D - 3.6, reg, 1.2).astype(np.float32)
    v.add(mir(limb([(5, -31, 11), (15, -31, 19), (27, -22, 24), (36, -6, 21)], [4.4, 5.6, 4.6, .8])), 2.4)
    v.add(mir(limb([(10, -31, -9), (22, -25, -11), (31, -13, -8)], [3.6, 4.4, 2.0])), 3)
    v.add(limb([(0, -27, 15), (0, -39, 9), (0, -52, 1), (0, -62, -10), (0, -67, -24), (0, -66, -40)], [8.2, 7.2, 6.2, 4.9, 3.2, .6], None, ((1, 0, 0), .84)), 3)
    v.add(ell((0, -49, 6), (4.0, 7, 4.6)), 3)
    v.add(mir(ell((6.4, -42, 1), (4.2, 8, 4.6))), 3)
    for i in range(4):
        yy, zz = -38 - i * 5.6, 8.0 - i * 3.4
        v.sub(limb([(-9, yy + 3, zz - 7), (0, yy, zz + 9.4), (9, yy + 3, zz - 7)], [.3, 1.1, .3]), 1.0)
    for zz in (22, 27):
        v.sub(limb([(-15, -31, zz - 2), (0, -34, zz + 1), (15, -31, zz - 2)], [.4, 1.1, .4]), 1.2)
    v.D = smax(v.D, -trou, 1.4).astype(np.float32)
    v.D = np.maximum(v.D, -(D + 2.0)).astype(np.float32)
    f = v.mesh(v.D, M["masque"], 120000)
    P, N = getV(f), getN(f)
    n1 = fbm(P * .10, 4, 3)
    ax = np.abs(P[:, 0])
    nez = sstep(-34.5, -37.5, P[:, 1] + .10 * ax) * sstep(12, 9.5, ax)                       # le nez et les losanges des yeux sont rouges, le reste creme
    los = sstep(1.04, .98, np.abs(ax - 17) / 13.5 + np.abs(P[:, 2] - 3) / 17.0)
    rg = np.clip(nez + los, 0, 1)[:, None]
    c = np.array((.86, .68, .46)) * (1 - rg) + np.array((.66, .020, .016)) * rg
    c = c * (1 + .6 * n1)[:, None]
    c = c + (np.array((.16, .020, .030)) - c) * (sstep(-.1, -.8, N[:, 2]) * .65)[:, None]
    c = c + (np.array((.42, .16, .09)) - c) * (sstep(.50, .75, fbm(P * .4, 3, 8)) * .3)[:, None]
    ha_ = np.concatenate([np.clip(c, 0, 1) ** 1.25 * .62, 0 * c[:, :1]], 1).astype(np.float32)
    set_col(f, "peint", ha_)
    b = v.mesh(np.maximum(bead(D - 3.4, smax(reg, -trou, .6), 1.5), y + 2).astype(np.float32), M["gold"], 40000)
    dedans = H.blob((0, 8, 4), (31, 30, 30), "void", sub=5)
    yx = [place(H.blob((0, 0, 0), (6.0, 1.6, 1.9), "rubis", sub=4), (s * 17, -24.5, 3.0), (0, -s * 17, s * 30)) for s in (1, -1)]
    rb = []
    for s, z1, y1 in ((1, -10, 60), (1, 16, 54), (-1, 4, 50)):                              # rubans qui flottent derriere
        n = 40
        t = np.linspace(0, 1, n)
        C = spline([(s * 34, 0, 9), (s * 48, 16, 14), (s * 60, 26, 4 + z1 * .4), (s * 82, 34, z1)], n)
        W = np.stack([0 * t, .4 * np.sin(t * 6), 1 + 0 * t], 1) * (5.0 * (1 - .3 * t))[:, None]
        V = np.concatenate([C + W, C - W])
        q = mesh("ruban", V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], M["ecar"])
        apply_mod(q, "SOLIDIFY", thickness=.8)
        rb.append(q)
    o = [f, b, dedans] + yx + rb
    pose(o, (4, 0, -2), (0, 0, 0), 1.0)
    pose(o, (0, 0, 0), (0, 0, -42), 1.0)
    pose(o, (13, 0, 5), (0, -6, 0), 1.0)
    vue(56, 38, 2, 0, (0, 0, 2))
    lumiere((1, .93, .86), 1.9, (1, .20, .10), 8, (1, .42, .30), 7, (.10, .085, .115))
    im = photo(o)
    icf = photo([q for q in confettis(40, 5, (62, 30, 58), (3.6, 6.8), (0, -30, 4)) if not (-46 < getV(q).mean(0)[0] < 50 and abs(getV(q).mean(0)[2] - 2) < 30)])
    T = Toile()
    fond(T, (.006, .004, .010), (.030, .010, .024), (.34, .030, .040), (.12, .05), 1.2, .95, 8, "spirale", 1.4)
    r = np.hypot((X - .10) / 1.05, (Y + .04) / .98)
    m = sstep(1.20, .55, r + .26 * bruit(X * 2.4, Y * 2.4, 3, 5))
    fumee(T, m, (.022, .006, .014), (.36, .080, .095), 9, 2.4, (-.5, .9), .95, 1.15)
    sujet(T, im, (3.0, .70, .45), (3.0, 1.1, .8), 1.25, 1.0, 1.4)
    m = sstep(-.35, -.95, Y + .22 * bruit(X * 2.4, Y * 2.4, 3, 8) - .10 * X)
    fumee(T, m, (.030, .006, .014), (.55, .085, .085), 12, 2.6, (-.4, 1), .92, 1.1)
    m = sstep(.52, 1.05, X + .20 * bruit(X * 2.2, Y * 2.2, 3, 11)) * .9
    fumee(T, m, (.022, .006, .014), (.38, .075, .085), 15, 2.6, (-.6, .8), .8, 1.1)
    sujet(T, icf, (2.6, .60, .40), (2.8, 1.0, .7), 1.35, .45, 1.0)
    for q in yx:
        p = proj([getV(q).mean(0)])[0]
        halo(T, p, .11, (2.8, .40, .22), 1.1, 1.5)
    etincelles(T, 50, (.1, 0), 1.25, SANG, 7, None, .5, .0060, .07, 2.3, .4)
    fini(T, "p27_2")


def p27_3():
    """Grand final : une roue de dagues part dans toutes les directions."""
    matieres_()
    L = []
    for i in range(9):
        a = i * 40 + 12
        o = ha.dague(62)
        pose(o, (0, 0, 14), (0, 0, 90), 1.0)
        pose(o, (0, 0, 0), (0, 0, 24), 1.0)
        pose(o, (0, 0, 0), (0, a, 0), .98)
        L += o
    vue(74, 34)
    pose(L, (0, 0, 0), (-24, 0, 0), 1.0)
    lumiere((1, .96, .92), 3.0, (1, .16, .08), 9, (1, .45, .35), 9, (.11, .090, .120))
    point((0, -30, 0), (1, .20, .10), 26, 6)
    im = photo(L)
    T = Toile()
    fond(T, (.008, .004, .010), (.060, .012, .022), (.95, .070, .050), (0, 0), 1.3, .90, 7, "spirale", 1.7)
    rayons(T, (0, 0), (2.4, .32, .18), .85, 4, 8, 1.4)
    halo(T, (0, 0), .55, (1.7, .15, .09), .7)
    for i in range(3):
        arc(T, (0, 0), .97, 95 + i * 120, 5 + i * 120, .16, (1, .16, .09), .92, 0, 3 + i, .95, .9, .75)
    sujet(T, im, (3.0, .60, .40), (3.0, 1.1, .8), 1.40, .90, 1.3)
    for i in range(3):
        arc(T, (0, 0), .50, 150 + i * 120, 60 + i * 120, .11, (1, .22, .13), .92, 0, 13 + i, 1.0, 1.0, .85)
    halo(T, (0, 0), .17, (2.8, .60, .34), .8, 1.5)
    halo(T, (0, 0), .055, (3, 2.4, 2.0), 1.3, 1.6)
    etoile(T, np.array((0, 0)), .30, .024, 12, .8)
    etincelles(T, 80, (0, 0), 1.35, SANG, 6, None, .5, .0065, .12, 2.5, .3)
    fini(T, "p27_3")


if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            reset()
            I.bande_(["p27_P", "p27_0", "p27_1", "p27_2", "p27_3"], "sorts27", 5)
            continue
        try:
            globals()[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")
