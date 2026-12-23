"""Icones peintes des 24 nouveaux objets de la boutique : I15 a I38 (256 x 256, pleines, sans bord).

Meme chaine que icones.py : sujet sculpte et rendu en 3D (Cycles, fond transparent), puis peint par-dessus en 2D.
Lancer : pool.ps1 -Max 2 'icones_objets:lot0' ... ou blender -b --factory-startup -P Art/icones_objets.py -- I15 | lot0 | planche
Reperes : camera en -Y, X vers la droite, Z vers le haut ; a la distance de l'origine, le cadre va de -L a +L.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import icones as IC
from icones import *

IC.vecu = sys.modules["vecu"]            # blib a gagne depuis une fonction du meme nom, qui masquait le module dans icones.py


# ================================================================== Outils propres aux objets
def tr(o, *L):
    """Suite de poses (position, rotation, echelle) ; les memes servent a place_pts."""
    for l, r, s in L:
        pose(o, l, r, s)
    return o


def pt(p, *L):
    """Point du monde apres une suite de poses -> toile."""
    return proj(place_pts(np.array([p], float), *L))[0]


def photo_v(obs=None, spp=56):
    """Comme photo(), mais garde la vraie transparence du verre et des voiles."""
    im = photo(obs, 16)
    s = bpy.context.scene
    cache = [q for q in s.objects if q.type == "MESH" and obs is not None and q not in obs and not q.hide_render]
    for q in cache:
        q.hide_render = True
    A = IC._rendu(spp, True)
    for q in cache:
        q.hide_render = False
    im.plein = im.a
    im.a = np.clip(A[..., 3], 0, 1)
    im.C = np.clip(A[..., :3] / np.maximum(A[..., 3:4], 1e-3), 0, 30)
    return im


def manche(z0, z1, r, mat="leather", n=90, pas=1.0, amp=.16, plat=1.0):
    """Poignee gainee le long de Z."""
    zz = np.linspace(z0, z1, n)
    o = tube(np.stack([0 * zz, 0 * zz, zz], 1), r * (1 + amp * np.abs(np.sin(zz * pas))), 18, M[mat])
    P = getV(o)
    P[:, 0] *= plat
    setV(o, P)
    return o


def bague(z, r, h, mat, seg=28):
    return place(lathe([(r * .8, -h), (r, -h * .7), (r * 1.08, 0), (r, h * .7), (r * .8, h)], seg, M[mat], cap=False), (0, 0, z))


def acier(nom="acier", c=(.300, .315, .360), rough=.28, lo=.38, hi=1.8, edge=2.2, **kw):
    mk(nom, c, rough, .92, lo=lo, hi=hi, edge=edge, **{**dict(scale=.08, ao=7, bump=.22, bump_scale=.8, cavity=.9), **kw})


def cuir(nom, c, **kw):
    mk(nom, c, .55, **{**dict(lo=.32, hi=2.1, edge=1.6, scale=.06, bump=.45, bump_scale=.8, cavity=.95), **kw})


def bosse_(o, a, e, seed=0):
    """Petites bosses : rien n'est parfaitement lisse."""
    return displace_(o, a, e, seed)


def taille(l, r, seed, mat, sub=6):
    """Cristal naturel : six pans francs, pointe a facettes, pied casse."""
    g = np.random.default_rng(seed)
    o = ico(sub, M[mat])
    P = getV(o) * l * .62
    F = [((math.cos(a), math.sin(a), g.normal() * .05), r * g.uniform(.78, 1.12)) for a in np.arange(6) * PI / 3 + g.normal(size=6) * .16]
    for a in np.arange(5) * 2 * PI / 5 + g.uniform(0, 1):   # pointe
        e = math.radians(g.uniform(50, 64))
        n = (math.cos(a) * math.sin(e), math.sin(a) * math.sin(e), math.cos(e))
        F.append((n, l * .5 * n[2] * g.uniform(.92, 1.04)))
    for a in np.arange(3) * 2 * PI / 3 + g.uniform(0, 2):   # cassure du pied
        e = math.radians(g.uniform(18, 50))
        n = (math.cos(a) * math.sin(e), math.sin(a) * math.sin(e), -math.cos(e))
        F.append((n, l * .5 * -n[2] * g.uniform(.80, 1.0)))
    for _ in range(5):
        for n, d in F:
            P = cut(P, n, d, r * .012)
    k = sstep(-l * .30, -l * .5, P[:, 2])                   # le pied est ecaille
    P = P + (fbm(P / (r * .45) + seed, 3, seed) * k * r * .22)[:, None] * P / (np.linalg.norm(P, axis=1)[:, None] + 1e-6)
    setV(o, P)
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    return o


# ================================================================== 15 a 20
def i15():
    """Lame d'apprenti : courte, large, ebrechee ; poignee de cuir."""
    base()
    acier("lam", (.300, .300, .315), .34, streak=(1, 1, .3), bump=.35)
    acier("fer", (.125, .122, .130), .46, .32, 2.2)
    cuir("leather", (.100, .047, .024))
    mk("wood", (.150, .105, .045), .6, lo=.32, hi=2.0, edge=1.4, streak=(1, 1, .15), bump=.5, scale=.10, cavity=.9)
    L, P, N, a, b = lame([(0, 12), (0, 38), (0, 64), (0, 88)], [9.6, 9.4, 9.2, 9.0, 7.6, .1], [9.6, 9.4, 9.2, 9.0, 7.6, .1], [2.4, 2.2, 1.8, .1], "lam", 72, True, ((.24, 1, .20, .022), (.33, 1, .12, .016), (.50, -1, .26, .026), (.63, 1, .16, .02), (.74, -1, .13, .018)))
    o = [L]
    v = Vol((-7, -25, 2), (7, 25, 20), .4)                  # garde : une simple barre de fer forge
    g = v.new()
    g.add(limb([(0, -20, 11), (0, -8, 11.4), (0, 8, 11.4), (0, 20, 11)], [3.9, 3.0, 3.0, 3.9], 24, ((1, 0, 0), .95)))
    g.add(ell((0, 0, 11), (4.6, 6.0, 4.8)), 1.5)
    D = g.D + .5 * fbm(np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3) / 3.5, 3, 4).reshape(v.n).astype(np.float32)
    o.append(v.mesh(D, M["fer"], 6000))
    o.append(manche(-22, 8, 3.4, "leather", 100, .85, .17, .8))
    o.append(bosse_(lathe([(.01, -34), (4.0, -33), (6.0, -29.5), (6.2, -26.5), (4.6, -23.5), (3.2, -22)], 24, M["wood"]), .4, 4))
    o.append(bague(-22, 4.0, 1.3, "fer"))
    o.append(tu([(2.5, 2, -20), (5, 6, -25), (4, 9, -31), (2, 6, -38), (1, 8, -43)], [.8, .9, .8, .6], 7, "leather", 26))      # lanière
    o.append(tu([(2.5, 1, -20), (5, -3, -26), (4, -1, -34), (3, 2, -42)], [.8, .8, .5], 7, "leather", 22))
    TR = (((0, 0, -27), (0, 0, -90), 1), ((0, 0, 0), (-10, 0, -20), 1), ((-2, 0, 5), (0, -40, 0), .98))
    tr(o, *TR)
    vue(53, 30)
    lumiere((1, .94, .84), 3.4, (1, .70, .38), 6, (.60, .74, 1), 6, (.13, .12, .13))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.80, .52, .26), 11, 1.35)
    sujet(T, im, (1.8, 1.1, .5), (.9, 1.1, 1.7), 1.45, .8, 1.1)
    fini(T, "I15")


def i16():
    """Anneau d'apprenti : argent simple, petite pierre bleu-violet."""
    base()
    mk("silver", (.430, .445, .500), .24, 1.0, lo=.30, hi=1.8, edge=1.5, cool=.1, ao=8, scale=.10, cavity=.9, bump=.16, bump_scale=.6)
    gemme("pierre_", (.018, .012, .22), (.11, .085, 1.0), (.52, .54, 1), 1.8, .07, .05, .45)
    pr = [(25.5, -5.0), (28.5, -5.4), (30.6, -3.6), (31.4, 0), (30.6, 3.6), (28.5, 5.4), (25.5, 5.0), (25.0, 0), (25.5, -5.0)]
    a = lathe(pr, 120, M["silver"], cap=False)
    P = getV(a)
    t = np.arctan2(P[:, 0], P[:, 1])                        # 0 : le haut de l'anneau, sous la pierre
    e = np.exp(-(t / .62) ** 2)
    P[:, 2] *= 1 + .75 * e
    r = np.hypot(P[:, 0], P[:, 1])
    k = 1 + (r > 28) * (.05 * e + .10 * np.exp(-((np.abs(t) - .55) / .10) ** 2) * .35)
    P[:, :2] *= k[:, None]
    setV(a, P)
    bosse_(a, .35, 7, 3)
    o = [a]
    for s in (1, -1):                                       # filets graves sur les epaules
        for q in (.52, .66, .80):
            u = np.array((math.sin(q * s), math.cos(q)))
            w = 5.4 * (1 + .75 * math.exp(-(q / .62) ** 2))
            z = np.linspace(-w * .92, w * .92, 12)
            R = 31.9 - 2.6 * (np.abs(z) / w) ** 2.4
            o.append(tu(np.stack([u[0] * R, u[1] * R, z], 1), .55, 7, "silver"))
    ch = [lathe([(8.0, -6), (10.6, -3), (12.6, 1.6), (12.8, 3.2), (11.2, 3.4), (10.2, 0)], 40, M["silver"], cap=False)]
    ch.append(lathe([(.01, -5), (10.6, .8), (11.4, 2.8), (8.0, 7.4), (.01, 8.6)], 8, M["pierre_"], smooth=False))
    for i in range(4):                                      # griffes
        q = i * PI / 2 + PI / 4
        c, s = math.cos(q), math.sin(q)
        ch.append(tu([(c * 11.6, s * 11.6, -1), (c * 12.6, s * 12.6, 3.0), (c * 10.6, s * 10.6, 6.4), (c * 8.8, s * 8.8, 7.2)], [1.9, 1.8, 1.5, .9], 9, "silver", 14))
    pose(ch, (0, 35.0, 0), (-90, 0, 0), 1.28)
    o += ch
    tr(o, ((0, 0, -6), (90, 0, 0), 1), ((0, 0, 0), (0, 0, 40), 1), ((3, 0, -4), (36, -16, 0), .98))
    vue(46, 30)
    lumiere((1, .96, .92), 3.4, (.48, .40, 1), 8, (.70, .82, 1), 7, (.115, .115, .18))
    im = photo(o, 80)
    T = Toile()
    fond_objet(T, (.40, .34, 1.0), 13, 1.5)
    c = proj([getV(ch[1]).mean(0)])[0]
    halo(T, c, .36, (.38, .26, 1.6), .55, 1.5)
    sujet(T, im, (1.0, .9, 2.5), (1.3, 1.6, 2.4), 1.35, .8, 1.1)
    halo(T, c + (-.03, .04), .05, (2.0, 1.9, 3.0), .9, 1.1)
    halo(T, c, .20, (.40, .26, 1.7), .35, 1.5)
    fini(T, "I16")


def i17():
    """Bouclier d'apprenti : planches cerclees de fer, cabosse et entaille."""
    base()
    mk("planche", (.330, .180, .075), .62, lo=.32, hi=1.9, edge=1.5, streak=(1, 1, .12), bump=.7, scale=.09, cavity=.95, tint=.9)
    acier("fer", (.150, .160, .190), .40, .32, 2.2, ao=9)
    v = Vol((-44, -14, -44), (44, 16, 44), .55)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    r, an = np.sqrt(Xv ** 2 + Zv ** 2), np.arctan2(Zv, Xv)
    bord = 38.5 - 3.4 * np.exp(-((an - .62) / .12) ** 2) - 2.2 * np.exp(-((an + 2.35) / .10) ** 2) + .35 * np.sin(an * 5)
    R = r - bord
    C = B(v, r ** 2 / 210 - Yv)
    en = np.zeros((v.n[0], 1, v.n[2]), np.float32)           # entailles de lames d'entrainement
    for (x0, z0), (x1, z1), p in (((-30, 20), (-12, 5), 2.2), ((14, 31), (29, 13), 2.4), ((7, -14), (24, -27), 1.9), ((-25, -12), (-16, -27), 1.6)):
        d = np.array((x1 - x0, z1 - z0), float)
        t = np.clip(((Xv - x0) * d[0] + (Zv - z0) * d[1]) / (d @ d), 0, 1)
        q = np.hypot(Xv - x0 - t * d[0], Zv - z0 - t * d[1])
        en = np.maximum(en, p * np.clip(1 - q / 1.5, 0, 1) * np.sin(np.clip(t, .08, .92) * PI) ** .5)
    L = [-41, -25.5, -12.5, .5, 13, 25.5, 41]
    J_ = [x + .5 * np.sin(Zv * .10 + i * 2.1) for i, x in enumerate(L)]
    g = np.random.default_rng(5)
    o = []
    for i in range(6):
        q = np.maximum(np.maximum(J_[i] + .42 - Xv, Xv - J_[i + 1] + .42), R + 2.0)
        p = plaque(v, (C + en).astype(np.float32), -2.4, .8 + g.uniform(-.5, .6), q, "planche", 6000, .9)
        set_col(p, "tint", np.full(len(p.data.vertices), (.25, .75, .45, .95, .3, .65)[i], np.float32))
        o.append(p)
    o.append(plaque(v, C, -3.6, -1.6, R + 2, "dleather", 3000))
    n = fbm(np.stack(np.broadcast_arrays(Xv, Yv, Zv), -1).reshape(-1, 3) / 6, 3, 4).reshape(v.n)
    o.append(v.mesh(plate((C + n * .7).astype(np.float32), -3.0, 2.7, B(v, np.maximum(R, -R - 5.8)), 1.4).astype(np.float32), M["fer"], 14000))
    o.append(v.mesh(bead(C - 2.7, B(v, R + 1.3), 1.0).astype(np.float32), M["fer"], 7000))
    for i in range(14):
        a = i * 2 * PI / 14 + .1
        q = 38.5 - 3.2 - 3.4 * math.exp(-(((a + PI) % (2 * PI) - PI - .62) / .12) ** 2)
        o.append(H.blob((math.cos(a) * q, q * q / 210 - 3.4, math.sin(a) * q), (1.7, 1.2, 1.7), "fer", sub=2))
    u = lathe([(15.5, -1), (16.0, 1.2), (14.0, 2.0), (11.6, 2.4), (11.0, 5.5), (9.0, 9.6), (5.2, 12.4), (.01, 13.2)], 48, M["fer"])
    P = getV(u)                                             # umbo, un coup l'a enfonce
    d = np.linalg.norm(P - (6, 5, 11), axis=1)
    P -= np.array((.45, .35, .8)) * (2.6 * np.exp(-(d / 4.2) ** 2))[:, None]
    setV(u, P)
    o.append(place(u, (0, 0, 0), (90, 0, 0)))
    for i in range(6):
        a = i * PI / 3 + .3
        o.append(H.blob((math.cos(a) * 13.6, -2.4, math.sin(a) * 13.6), (1.5, 1.2, 1.5), "fer", sub=2))
    tr(o, ((0, 0, 0), (0, -9, 0), 1.08), ((0, 0, 0), (7, 0, 27), 1))
    vue(47, 32)
    lumiere((1, .94, .84), 3.4, (.50, .66, 1), 7, (1, .72, .42), 6, (.12, .125, .155))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.46, .56, .80), 16, 1.35)
    sujet(T, im, (.9, 1.2, 2.0), (1.9, 1.2, .6), 1.45, .8, 1.1)
    fini(T, "I17")


def i18():
    """Cape de soie : plis profonds, revers clair, fermoir d'argent."""
    base()
    mk("soie", (.007, .015, .080), .20, lo=.45, hi=2.2, streak=(1, 1, .12), edge=.9, bump=.05, bump_scale=.6, scale=.05, grain=.15, cavity=.95, ao=16)
    mk("soie_d", (.075, .115, .260), .40, lo=.20, hi=2.0, streak=(1, 1, .25), edge=.8, bump=.12, bump_scale=1.0, scale=.05, cavity=.95, ao=14)
    mk("silver", (.460, .480, .540), .26, 1.0, lo=.32, hi=1.8, edge=1.6, cool=.1, ao=7, scale=.10, cavity=.9)
    gemme("eau", (.01, .05, .30), (.10, .40, 1), (.75, .92, 1), 1.8)
    n, m = 60, 181
    pr = spline([(9.5, 43, 0), (13, 40.5, 0), (21, 35, 0), (26, 25, 0), (28.5, 8, 0), (33, -16, 0), (41, -45, 0)], n)[:, :2]

    def nappe(d, ouv0, ouv1, dz=0.0):
        G = np.zeros((n, m, 3))
        for i in range(n):
            t = i / (n - 1)
            u = np.linspace(-1, 1, m)
            a = u * np.radians(180 - (ouv0 + (ouv1 - ouv0) * t ** 1.3))
            am = .03 + .22 * sstep(.05, .7, t)
            f = np.cos(a * 8 + .8 * np.sin(a * 2) + t * 1.1) + .45 * np.cos(a * 15 + 1.7 + t * 2)
            R = (pr[i, 0] + d) * (1 + am * f)
            G[i] = np.stack([np.sin(a) * R + 9 * t ** 2.2, np.cos(a) * R * .74 + 2, pr[i, 1] - 3.0 * np.cos(a * 4 + 1) * t ** 3 + 1.5 * np.sin(a) * t + dz], 1)
        return G
    o = [cloth(nappe(0, 4, 17), "soie", "silver", (1, 1, 0), thick=1.0), cloth(nappe(-1.8, 5.5, 18.5, .4), "soie_d", None, thick=.6)]
    G = np.zeros((14, 90, 3))                               # col dresse et retourne
    for i in range(14):
        t = i / 13
        a = np.linspace(-1, 1, 90) * math.radians(168 - 26 * t)
        R = 9.8 + 7.5 * t ** 1.6 + .5 * np.cos(a * 7) * t
        G[i] = np.stack([np.sin(a) * R, np.cos(a) * R * .8 + 2, 41 + 12 * t - 3.5 * t ** 3 + 3.0 * t * np.abs(np.sin(a * .5)) ** 6], 1)
    o.append(cloth(G, "soie", "silver", (1, 1, 0), thick=1.1))
    c = np.array((0, -13.5, 37.5))                          # fermoir : ovale cisele, pierre, deux attaches et leur chainette
    F = [place(lathe([(5.4, 0), (7.6, 1.2), (7.2, 2.8), (5.2, 3.0), (4.4, 1.4)], 40, M["silver"], cap=False), tuple(c), (84, 0, 0)), H.blob(tuple(c + (0, -1.6, 0)), (4.8, 2.6, 4.8), "eau", sub=4)]
    for s in (1, -1):
        F.append(tu([c + (s * 6.5, 0, .5), c + (s * 11, 1.0, 3.5), c + (s * 15.5, 3.6, 2.0), c + (s * 14.5, 3.4, -2.2), c + (s * 11.2, 1.6, -1.4)], [2.3, 2.0, 1.6, 1.2, .3], 9, "silver", 26))
        F.append(tu([c + (s * 5, -.5, -5), c + (s * 6.5, -.6, -9.5), c + (s * 2.6, -1, -13)], [1.5, 1.2, .15], 8, "silver", 16))
    F.append(cristal(tuple(c + (0, -1, -8)), 1.7, 8, (180, 0, 0), 3, "eau"))
    o += F
    tr(o, ((-8, 0, -3), (0, 0, 0), 1.0), ((0, 0, 0), (7, 0, -26), .84))
    vue(52, 32, 3)
    lumiere((1, .97, .94), 3.4, (.30, .50, 1), 8, (.70, .84, 1), 7, (.09, .11, .20))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.34, .48, .95), 18, 1.35)
    sujet(T, im, (.7, 1.1, 2.6), (1.3, 1.6, 2.4), 1.5, .8, 1.3)
    halo(T, proj([getV(F[1]).mean(0)])[0] + (-.02, .03), .05, (2.0, 2.4, 3.0), .8, 1.1)
    fini(T, "I18")


def i19():
    """Cristal de saphir : un eclat brut, une faible lumiere dedans."""
    base()
    gemme("saphir", (.002, .010, .13), (.012, .13, .92), (.40, .74, 1), 1.55, .05, .05, .42)
    o = [place(taille(98, 20, 4, "saphir"), (4, 0, 3), (6, 27, 10)), place(taille(54, 12.5, 9, "saphir"), (-20, -9, -21), (4, -24, 30)), place(taille(36, 9.5, 15, "saphir"), (23, -10, -30), (40, 58, 70))]
    g = np.random.default_rng(6)
    for i, (x, z, s) in enumerate(((-33, 15, 13), (-25, 33, 8), (35, 1, 10), (41, -16, 6), (-41, -9, 7), (10, -46, 8), (-5, 46, 6))):
        o.append(place(taille(s * 1.5, s * .36, 30 + i, "saphir", 3), (x, g.uniform(-8, 8), z), tuple(g.uniform(0, 360, 3))))
    tr(o, ((0, 0, 0), (0, 0, 0), .97))
    vue(52, 30, 5)
    lumiere((.95, .98, 1), 3.4, (.12, .40, 1), 8, (.55, .82, 1), 8, (.07, .09, .16))
    point((4, -34, 0), (.15, .45, 1), 12, 6)
    im = photo(o, 80)
    T = Toile()
    fond_objet(T, (.14, .38, 1), 19, 1.35)
    c = proj([(4, 0, 4)])[0]
    halo(T, c, .70, (.05, .28, 1.0), .5, 1.5)
    sujet(T, im, (.35, 1.0, 2.6), (1.0, 1.8, 2.8), 1.35, .8, 1.0)
    halo(T, c + (.02, -.04), .24, (.12, .55, 1.6), .45, 1.5)
    halo(T, proj([(11, -20, 33)])[0], .05, (1.9, 2.6, 3.0), 1.0, 1.1)
    fini(T, "I19")


def i20():
    """Sablier terni : laiton pique de vert-de-gris, sable pale."""
    base()
    mk("laiton", (.195, .140, .068), .46, .90, lo=.14, hi=2.1, edge=1.9, cool=.1, ao=9, scale=.09, bump=.4, bump_scale=.6, cavity=.98, moss=.9)
    mk("sable_doux", (.760, .610, .400), .95, lo=.62, hi=1.25, edge=.2, bump=.8, bump_scale=2.6, ao=8, cavity=.6, emis=.05)
    verre("verre", (.90, .97, .94), 1.0)
    p = spline([(2.3, 0, 0), (3.4, 3.2, 0), (9.5, 8.5, 0), (15.8, 15, 0), (18.2, 22, 0), (17.6, 29, 0), (15.5, 33.5, 0)], 30)[:, :2]
    prof = np.r_[p[::-1] * (1, -1), p[1:]]
    o = [lathe([tuple(q) for q in prof], 64, M["verre"], cap=False)]
    ri = lambda z: np.interp(abs(z), p[:, 1], p[:, 0]) - .9
    bas = [(.01, -33)] + [(ri(z), z) for z in np.linspace(-33, -20, 10)] + [(11.5, -14.6), (6.0, -10.6), (1.6, -8.0), (.01, -7.4)]
    haut = [(.01, .5)] + [(max(.6, ri(z)), z) for z in np.linspace(.6, 17, 14)] + [(10.5, 15.8), (4.5, 12.6), (.01, 11.6)]
    for L in (bas, haut):
        o.append(bosse_(lathe(L, 56, M["sable_doux"]), .35, 3))
    o.append(tu([(0, 0, 2), (0, 0, -9)], [.75, .75], 8, "sable_doux"))
    for s in (1, -1):                                       # plateaux moulures
        q = lathe([(.01, 0), (21, 0), (25.5, 1.2), (26.5, 3.2), (24.5, 4.6), (24.2, 6.0), (27.0, 7.4), (27.0, 9.2), (23.5, 10.6), (12, 11.4), (.01, 11.8)], 64, M["laiton"])
        bosse_(q, .4, 5, 2 + s)
        o.append(place(q, (0, 0, s * 33.5), (0 if s > 0 else 180, 0, 0)))
        o.append(place(lathe([(15.0, -3.2), (17.6, -2.6), (18.2, 0), (16.8, .8)], 48, M["laiton"], cap=False), (0, 0, s * 33.5), (0 if s > 0 else 180, 0, 0)))
    for i in range(4):                                      # colonnettes tournees
        a = i * PI / 2 + .62
        q = lathe([(2.0, -34), (3.4, -32), (2.2, -29.5), (2.0, -20), (2.9, -9), (3.2, -5), (2.0, -3.6), (3.9, 0), (2.0, 3.6), (3.2, 5), (2.9, 9), (2.0, 20), (2.2, 29.5), (3.4, 32), (2.0, 34)], 18, M["laiton"], cap=False)
        o.append(place(q, (math.cos(a) * 22.2, math.sin(a) * 22.2, 0)))
    TR = (((0, 0, 0), (0, 0, 0), .97), ((0, 0, -1), (9, 14, 0), 1))
    tr(o, *TR)
    vue(53, 28)
    lumiere((1, .95, .84), 3.2, (.55, .95, .62), 6, (1, .80, .45), 6, (.115, .12, .10))
    im = photo_v(o, 90)
    T = Toile()
    fond_objet(T, (.52, .62, .36), 21, 1.4)
    halo(T, (0, 0), .55, (.75, .62, .30), .35)
    sujet(T, im, (.9, 1.5, .9), (1.8, 1.3, .7), 1.35, .7, 1.1)
    fini(T, "I20")


# ================================================================== 21 a 26
def i21():
    """Croc de vampire : un croc monte en dague, gemme rouge, une goutte au bout."""
    base()
    mk("ivoire", (.640, .530, .370), .34, lo=.34, hi=1.45, edge=1.2, streak=(1, 1, .3), scale=.07, bump=.3, bump_scale=.7, cavity=.9, ao=9, height=(26, -8))
    acier("noir", (.085, .080, .100), .32, .34, 2.8)
    mk("silver", (.400, .390, .420), .28, 1.0, lo=.28, hi=1.9, edge=1.7, cool=.1, ao=7, scale=.10, cavity=.9)
    cuir("leather", (.075, .030, .036), hi=2.8)
    gemme("rubis", (.14, .000, .010), (.95, .012, .035), (1, .42, .36), 2.0, .07, .05, .5)
    gemme("sang", (.10, .000, .004), (.62, .004, .010), (1, .16, .12), .9, .07, .06, .5)
    o = []
    v = Vol((-46, -13, -52), (26, 13, 32), .45)
    ch = [(14, 0, 18), (1, 0, 15), (-14, 0, 6), (-25, 0, -9), (-29, 0, -27), (-27.5, 0, -46)]
    v.add(limb(ch, [9.6, 10.4, 9.4, 7.4, 4.4, .25], 44, ((0, 1, 0), .66)))
    v.sub(limb([(x + 1.5, -7.6, z + 1) for x, _, z in ch[:5]], [1.7, 1.9, 1.6, 1.1, .2], 34), 1.8)       # sillon
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    D = (v.D + .35 * fbm(P / 7, 3, 4).reshape(v.n)).astype(np.float32)
    o.append(v.mesh(D, M["ivoire"], 26000))
    zl = -20 + 4.5 * np.sin(v.X * .95 + 1) + 2.5 * np.sin(v.X * 2.1)
    o.append(v.mesh(smax(D - .75, B(v, v.Z - zl), 1.0).astype(np.float32), M["sang"], 9000))
    g = lathe([(.01, 8), (.9, 4.6), (2.6, .8), (3.9, -2.4), (3.6, -5.0), (2.0, -6.8), (.01, -7.4)], 26, M["sang"])
    o.append(place(g, (-26.8, 0, -53)))
    u = np.array((23., 0, 21.))                             # axe de la poignee
    u /= np.linalg.norm(u)
    w = np.array((-u[2], 0, u[0]))
    c = np.array((15., 0, 19.))
    k = Vol((-14, -14, -8), (44, 14, 50), .4)
    G = k.new()
    G.add(limb([tuple(c - u * 1), tuple(c + u * 5)], [9.2, 6.6], 8, ((0, 1, 0), .8)))
    for s in (1, -1):                                       # garde en ailes de chauve-souris
        q = [c + u * 2 + w * s * 4, c + u * 2.5 + w * s * 12, c - u * 1.5 + w * s * 19, c - u * 10 + w * s * 22]
        G.add(limb([tuple(e) for e in q], [5.0, 3.8, 2.9, .3], 24, ((0, 1, 0), .8)), 2)
        q = [c + u * 2 + w * s * 8, c - u * 3 + w * s * 11, c - u * 9 + w * s * 11.5]
        G.add(limb([tuple(e) for e in q], [3.4, 2.4, .3], 16, ((0, 1, 0), .8)), 1.5)
        q = [c + u * 3 + w * s * 12, c + u * 7 + w * s * 15, c + u * 12 + w * s * 14]
        G.add(limb([tuple(e) for e in q], [2.8, 1.8, .2], 16, ((0, 1, 0), .8)), 1)
    o.append(k.mesh(G.D, M["silver"], 14000))
    m = manche(5, 27, 4.3, "leather", 80, .95, .15, .9)
    a = math.degrees(math.atan2(u[0], u[2]))
    pose([m], (0, 0, 0), (0, a, 0))
    pose([m], tuple(c), (0, 0, 0))
    o.append(m)
    for z, r in ((6, 5.0), (27, 5.2)):
        o.append(place(place(bague(z, r, 1.7, "silver"), (0, 0, 0), (0, a, 0)), tuple(c)))
    for q in range(3):                                      # pommeau : trois griffes
        e = q * 2 * PI / 3 + .5
        t = tu([(math.cos(e) * 3, math.sin(e) * 3, 27), (math.cos(e) * 5.6, math.sin(e) * 5.6, 32), (math.cos(e) * 2.6, math.sin(e) * 2.6, 39)], [2.2, 2.0, .2], 8, "silver", 16)
        o.append(place(place(t, (0, 0, 0), (0, a, 0)), tuple(c)))
    b = H.blob((0, 0, 32.5), 4.2, "rubis", sub=3)
    o.append(place(place(b, (0, 0, 0), (0, a, 0)), tuple(c)))
    e = c + u * 1.5
    o.append(place(lathe([(5.0, 0), (6.8, 1.2), (6.3, 2.8), (4.6, 2.6)], 32, M["silver"], cap=False), (e[0], -6.2, e[2]), (90, 0, 0)))
    o.append(H.blob((e[0], -7.6, e[2]), (5.0, 3.6, 5.0), "rubis", sub=4))
    j_ = o[-1]
    tr(o, ((0, 0, 6), (0, 0, 0), .96), ((0, 0, 0), (0, 0, -14), 1))
    vue(55, 30)
    lumiere((1, .95, .88), 3.4, (1, .14, .14), 7, (1, .60, .48), 6, (.115, .09, .105))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.95, .10, .16), 22, 1.15)
    sujet(T, im, (1.9, .32, .32), (2.0, .95, .75), 1.4, .8, 1.1)
    halo(T, proj([getV(j_).mean(0)])[0], .13, (1.8, .10, .10), .6, 1.3)
    halo(T, proj([getV(g).mean(0)])[0] + (-.012, .02), .022, (3, 1.6, 1.5), .9, 1.2)
    fini(T, "I21")


def i22():
    """Pioche de guerre : bec d'acier sombre, marteau au dos, hampe ferree."""
    base()
    acier("sombre", (.105, .118, .150), .34, .30, 2.6, bump=.35)
    acier("vif", (.330, .350, .400), .26)
    mk("wood", (.062, .038, .026), .6, lo=.30, hi=2.4, edge=1.5, streak=(1, 1, .15), bump=.5, scale=.10, cavity=.9)
    cuir("leather", (.036, .017, .014), hi=2.6)
    o = []
    L, P, N, a, b = lame([(-1, 39), (-17, 42.5), (-34, 39), (-48, 28), (-57, 12)], [8.6, 8.2, 6.6, 4.4, .1], [8.6, 8.0, 6.4, 4.0, .1], [6.4, 6.0, 4.8, 3.2, .1], "sombre", 60, False, ((.40, -1, .16, .02), (.62, -1, .18, .02)))
    o.append(L)
    v = Vol((-13, -12, 14), (13, 36, 62), .45)               # douille, marteau et pique du dessus
    g = v.new()
    g.add(box((0, 0, 39), (7.6, 8.6, 10.5), 2.4))
    g.add(limb([(0, 0, 47), (0, 0, 58)], [5.2, .4], 8), 1.5)
    g.add(box((0, 13, 39), (5.0, 8, 5.4), 1.6), 2.0)
    g.add(box((0, 25, 39), (8.2, 6.0, 8.6), 1.8), 1.2)
    for s in (-1, 1):                                       # rainures du marteau
        g.sub(box((s * 8.6, 25, 39), (1.4, .9, 12), .3), .5)
        g.sub(box((0, 25, 39 + s * 9.0), (12, .9, 1.4), .3), .5)
    n = fbm(np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3) / 5, 3, 4).reshape(v.n)
    o.append(v.mesh((g.D + .5 * n).astype(np.float32), M["sombre"], 16000))
    o.append(bosse_(place(block(17.5, 3.0, 17.5, 3, M["vif"], 10, .5), (0, 31.6, 30.2)), .3, 3))
    for y in (-11, 9.0):                                     # frettes d'acier clair
        o.append(place(block(13.4, 2.6, 17.4 if y < 0 else 13.5, 5, M["vif"], 8, .4), (0, y, 30.6 if y < 0 else 32.2)))
    m = H.limb([(0, 0, 32), (0, .8, 0), (0, -.6, -34), (0, .4, -62)], [4.0, 3.7, 3.6, 3.9], "wood", 16, 70, .5)
    o.append(m)
    for s in (1, -1):                                       # attelles de fer rivetees
        o.append(place(block(1.6, 5.4, 34, 7, M["sombre"], 10, .5), (s * 4.0, .3, 0)))
        for z in (6, 17, 27):
            o.append(H.blob((s * 5.0, .3, z), (1.2, 1.5, 1.5), "vif", sub=2))
    o.append(manche(-60, -32, 4.3, "leather", 110, .8, .15))
    for z in (-31, -2.5):
        o.append(bague(z, 5.0, 1.8, "sombre"))
    o.append(lathe([(.01, -70), (3.4, -68), (5.4, -64), (5.4, -60), (4.2, -58)], 8, M["sombre"], smooth=False))
    tr(o, ((0, 0, 0), (0, 0, -90), 1), ((0, 0, 0), (0, 0, 22), 1), ((0, 0, 0), (-7, 0, 0), 1), ((-2, 0, -3), (0, 37, 0), .89))
    vue(56, 30)
    lumiere((1, .96, .90), 3.8, (.52, .72, 1), 8, (1, .66, .36), 8, (.13, .145, .175))
    im = photo(o)
    T = Toile()
    fond_objet(T, (.50, .60, .70), 24, 1.5)
    sujet(T, im, (1.0, 1.5, 2.3), (2.2, 1.3, .6), 1.65, .8, 1.1)
    halo(T, proj([(getV(L)[getV(L)[:, 0].argmin()])])[0], .05, (1.7, 2.1, 2.7), .9, 1.1)
    fini(T, "I22")


def i23():
    """Baguette ardente : bois torsade, griffes, une braise au bout."""
    base(ember=((1.0, .28, .02), dict(glow=1, hi=2.2)))
    mk("wood", (.075, .036, .024), .5, lo=.26, hi=2.8, edge=1.7, streak=(1, 1, .15), bump=.5, scale=.10, cavity=.95)
    mk("gold", (.460, .240, .062), .32, 1.0, lo=.26, hi=2.0, edge=1.5, cool=.1, ao=8, scale=.10, cavity=.9)
    lave("braise_l", (.090, .030, .018), (1, .20, .015), .16, .16, 13, .8, 0, 2.0, .8, .5)
    zz = np.linspace(-60, 30, 260)
    R = np.interp(zz, [-60, -55, -48, -40, -22, -17, -12, 4, 22, 30], [2.2, 4.4, 3.4, 4.3, 4.6, 5.6, 4.2, 3.6, 3.9, 5.4])
    t = tube(np.stack([0 * zz, 0 * zz, zz], 1), R, 40, M["wood"])
    P = getV(t)
    an = np.arctan2(P[:, 1], P[:, 0])
    k = np.interp(P[:, 2], [-60, -16, -12, 26, 30], [0, 0, 1, 1, .2])
    s = np.abs(np.sin((an * 2 + P[:, 2] * .30) * .5))         # torsade a deux brins
    P[:, :2] *= (1 + k * (.42 * s ** .6 - .22))[:, None]
    q = np.interp(P[:, 2], [-42, -40, -23, -21], [0, 1, 1, 0])
    P[:, :2] *= (1 - q * .10 * (np.abs(np.sin(P[:, 2] * .9 + an)) < .35))[:, None]
    setV(t, P)
    o = [bosse_(t, .45, 5)]
    e = np.linspace(0, 1, 120)                              # filet de braise dans la torsade
    for d in (0, PI):
        a = -(e * 38 - 11) * .30 / 1.0 * 1.0
        z = -11 + e * 38
        r = np.interp(z, [-12, 4, 22, 30], [4.2, 3.6, 3.9, 5.4]) * .84
        a = (d * 1.0 - z * .30) / 2 * 1.0 + d / 2
        o.append(tu(np.stack([np.cos(a) * r, np.sin(a) * r, z], 1), .62, 7, "ember"))
    for z, r in ((-17, 5.6), (-46, 4.4), (29, 5.6)):
        o.append(bague(z, r, 1.7, "gold"))
    o.append(lathe([(.01, -67), (2.6, -64), (3.6, -61), (2.4, -58)], 8, M["gold"], smooth=False))
    for i in range(5):                                      # griffes de bois
        a = i * 2 * PI / 5 + .35
        c, s = math.cos(a), math.sin(a)
        o.append(horn([(c * 3.6, s * 3.6, 27), (c * 10.0, s * 10.0, 34), (c * 12.4, s * 12.4, 44), (c * 8.0, s * 8.0, 55)], 2.9, .3, "wood", 26, 10))
    b = rock(77, (18, 18, 20), 16, 5, .62, .92, .02, .04, M["braise_l"])
    o.append(place(b, (0, 0, 42.5)))
    TR = (((0, 0, 4), (0, 0, 0), (1.28, 1.28, 1.0)), ((0, 0, 0), (-12, 0, 0), 1), ((-3, 0, -5), (0, 40, 0), .90))
    tr(o, *TR)
    point(place_pts(np.array([(0., -9, 42)]), *TR)[0], (1, .32, .05), 40, 5)
    vue(54, 30)
    lumiere((1, .93, .86), 3.2, (1, .34, .08), 6, (.80, .70, .80), 5, (.12, .10, .115))
    im = photo(o)
    c = pt((0, 0, 43), *TR)
    T = Toile()
    fond_objet(T, (1, .40, .12), 25, 1.35, tuple(c * .7))
    halo(T, c, .52, (1.0, .22, .03), .75, 1.5)
    L_ = langues(c + (0, -.02), 98, 9, .56, .100, .30, 7, .22, .06)
    feu(T, L_, seed=3, ond=.07, k=.95, halo_=.45)
    sujet(T, im, (2.0, .80, .25), (1.5, .95, .7), 1.45, .75, 1.1)
    feu(T, langues(c + (.0, .0), 95, 4, .34, .035, .5, 12, .2, .07), seed=9, ond=.06, k=.9, halo_=.2, op=.8)
    halo(T, c, .17, (2.0, .75, .14), .55, 1.4)
    etincelles(T, 34, c, .9, FEU, 5, 92, .7, .0055, .05, 2.2)
    fini(T, "I23")


def i24():
    """Ceinture de geant : cuir epais, grande boucle de fer, pierre rouge."""
    base()
    cuir("leather", (.135, .060, .028), lo=.28, hi=2.2, bump=.6)
    cuir("dleather", (.080, .036, .022), hi=2.5)
    acier("fer", (.170, .175, .195), .38, .30, 2.3, ao=8, bump=.35)
    mk("gold", (.430, .230, .070), .34, 1.0, lo=.26, hi=2.0, edge=1.5, cool=.1, ao=8, scale=.10, cavity=.9)
    mk("fil", (.520, .400, .230), .8)
    gemme("rouge", (.16, .000, .010), (.95, .020, .030), (1, .46, .34), 2.0, .05, .05, .55)
    v = Vol((-52, -38, -22), (52, 36, 22), .6)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    an = np.arctan2(Xv, -Yv / .68)
    z0 = -3.0 * np.cos(an) + .8 * np.sin(an * 3 + 1)
    C = B(v, (np.sqrt(Xv ** 2 + (Yv / .68) ** 2) - 43 + .035 * (Zv - z0) * np.cos(an) * -1) * .82 + .5 * np.sin(an * 7) * np.exp(-((np.abs(an) - 1.3) / .5) ** 2))
    P = np.stack(np.broadcast_arrays(Xv, Yv, Zv), -1).reshape(-1, 3)
    C = (C + .5 * fbm(P / 9, 3, 4).reshape(v.n)).astype(np.float32)
    q = Zv - z0
    o = [plaque(v, C, -1.8, 1.4, np.abs(q) - 12.5 - .5 * np.sin(an * 6), "leather", 22000, 1.0)]
    o.append(plaque(v, C, 1.0, 3.2, np.abs(q) - 6.0, "dleather", 12000, .8))
    for s in (1, -1):
        o.append(filet(v, C, 1.5, q - s * 10.0, .55, "fil", 7000, .28 - np.abs(np.sin(an * 26))))
        o.append(filet(v, C, 1.2, q - s * 12.4, .95, "dleather", 9000))
    for a in np.radians([-80, -62, -44, 44, 62, 80]):       # gros clous
        for s in (1, -1):
            d = np.array((math.sin(a), -math.cos(a) * .68, 0))
            Q = v.onto(C, [(0, 0, -3.0 * math.cos(a) + s * 0)], tuple(d / np.linalg.norm(d)), 3.2, 50)[0]
            if s > 0:
                o.append(H.blob(tuple(Q), (3.1, 2.6, 3.1), "fer", sub=3))
                o.append(H.blob(tuple(Q + d * 2.0), (1.5, 1.2, 1.5), "gold", sub=2))
    c = np.array((0, -31.5, -3.5))                          # la boucle : cadre forge, plaque, cabochon
    w = Vol((-26, -12, -26), (26, 8, 26), .45)
    d8 = np.maximum(np.maximum(np.abs(w.X), np.abs(w.Z)) - 19.5, (np.abs(w.X) + np.abs(w.Z)) * .7071 - 22.0)
    n = fbm(np.stack(np.broadcast_arrays(w.X, w.Y, w.Z), -1).reshape(-1, 3) / 5, 3, 7).reshape(w.n)
    F = np.maximum(d8, 12.2 - np.sqrt(w.X ** 2 + w.Z ** 2))
    D = np.maximum(F * .9, np.abs(w.Y) - np.minimum(5.0, 2.2 + np.maximum(-F, 0) * .85)) + .55 * n
    k = [w.mesh(D.astype(np.float32), M["fer"], 14000)]
    k.append(w.mesh((np.maximum(d8 + 3, np.abs(w.Y - 2.0) - 1.6) + .4 * n).astype(np.float32), M["dleather"], 4000))
    for i in range(8):                                      # rivets
        a = i * PI / 4 + PI / 8
        r = 18.0
        k.append(H.blob((math.cos(a) * r, -4.6, math.sin(a) * r), (1.9, 1.6, 1.9), "gold", sub=2))
    k.append(place(lathe([(10.0, 0), (12.6, 1.6), (11.8, 3.8), (9.4, 4.2), (8.4, 2.0)], 44, M["gold"], cap=False), (0, -.5, 0), (90, 0, 0)))
    k.append(place(lathe([(.01, -1), (9.6, 0), (9.2, 3.2), (6.2, 6.6), (.01, 7.6)], 8, M["rouge"], smooth=False), (0, -1.2, 0), (90, 22, 0)))
    pose(k, tuple(c), (6, 0, 0), 1.0)
    o += k
    tr(o, ((0, 0, 0), (0, 0, 10), 1.0), ((1, 0, 1), (0, 5, 0), .94))
    vue(50, 32, 27, 0, (0, -6, 0))
    lumiere((1, .94, .84), 3.6, (1, .44, .20), 7, (1, .74, .42), 6, (.125, .105, .10))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.85, .42, .20), 26, 1.35)
    sujet(T, im, (2.0, .95, .40), (2.0, 1.2, .6), 1.5, .8, 1.1)
    e = proj([getV(k[-1]).mean(0)])[0]
    halo(T, e, .20, (1.8, .14, .08), .55, 1.4)
    halo(T, e + (-.035, .045), .035, (3, 1.9, 1.6), .9, 1.1)
    fini(T, "I24")


def i25():
    """Marteau de Hautegarde : une main, tete gravee, tour de bronze."""
    base()
    acier("acier", (.105, .118, .155), .32, .28, 2.5, bump=.35)
    mk("bronze", (.480, .235, .070), .34, 1.0, lo=.26, hi=2.0, edge=1.7, cool=.1, ao=8, scale=.10, bump=.25, cavity=.9)
    cuir("leather", (.022, .032, .085), hi=2.4)
    mk("wood", (.130, .070, .038), .6, lo=.30, hi=2.2, edge=1.5, streak=(1, 1, .15), bump=.5, scale=.10, cavity=.9)
    v = Vol((-42, -20, 18), (42, 20, 64), .5)
    g = v.new()
    g.add(box((0, 0, 40), (22, 10.5, 11.5), 2.2))
    for s in (1, -1):
        g.add(box((s * 27.5, 0, 40), (7.0, 14.0, 15.5), 2.4), 2.5)
    n = fbm(np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3) / 6, 3, 4).reshape(v.n)
    D = (g.D + .45 * n).astype(np.float32)
    G = v.new()
    G.D = D
    for s in (1, -1):                                       # gravures : chevrons et filets sur les joues
        for y in (-1, 1):
            G.sub(limb([(s * 23.6, y * 14.3, 51), (s * 23.6, y * 14.3, 29)], [.8, .8], 4), .4)
            G.sub(limb([(s * 31.6, y * 14.3, 51), (s * 31.6, y * 14.3, 29)], [.8, .8], 4), .4)
            for z in (46, 40, 34):
                G.sub(limb([(s * 25.2, y * 14.4, z), (s * 27.6, y * 14.4, z + 3), (s * 30.0, y * 14.4, z)], [.75, .85, .75], 9), .4)
            G.sub(limb([(s * 10, y * 10.9, 49), (s * 17.5, y * 10.9, 40), (s * 10, y * 10.9, 31)], [.8, .9, .8], 14), .4)
    o = [v.mesh(G.D, M["acier"], 30000)]
    for s in (1, -1):                                       # cerclages de bronze
        for x, a, b, e in ((18.6, 12.0, 13.0, 1.9), (35.0, 14.6, 16.2, 1.5)):
            q = Vol((s * x - 5, -20, 18), (s * x + 5, 20, 62), .45)
            q.add(box((s * x, 0, 40), (e, a, b), 1.4))
            o.append(q.mesh(q.D, M["bronze"], 4000))
        o.append(bosse_(place(block(4.0, 23, 26, 4, M["acier"], 12, .5), (s * 37.6, 0, 27)), .35, 4))
    TOUR = [(-6.6, -9), (6.6, -9), (5.4, -5.5), (5.4, 3), (8.0, 4.8), (8.0, 10), (4.6, 10), (4.6, 7.4), (1.8, 7.4), (1.8, 10), (-1.8, 10), (-1.8, 7.4), (-4.6, 7.4), (-4.6, 10), (-8.0, 10), (-8.0, 4.8), (-5.4, 3), (-5.4, -5.5)]
    for y in (-1, 1):
        k = relief(TOUR, 1.7, "bronze", .9, .4, faces=5000, base_=.8)
        o.append(place(k, (0, y * 10.8, 39.5)))
    o.append(bosse_(lathe([(5.4, 50), (6.2, 52), (4.4, 54.4), (2.6, 56), (3.4, 58.4), (.01, 63)], 8, M["bronze"], smooth=False), .1, 4))
    o.append(H.limb([(0, 0, 30), (0, 0, -8)], [4.4, 3.8], "wood", 16, 30, .4))
    o.append(lathe([(4.2, 20), (6.6, 22), (7.4, 28), (6.6, 29.5)], 24, M["bronze"], cap=False))
    o.append(manche(-44, -6, 4.0, "leather", 130, .8, .16))
    for z in (-5, -45):
        o.append(bague(z, 5.0, 2.0, "bronze"))
    o.append(bosse_(lathe([(.01, -60), (4.6, -57), (7.0, -52), (6.4, -48), (4.0, -45)], 8, M["bronze"], smooth=False), .15, 4))
    tr(o, ((0, 0, -4), (0, 0, -30), 1), ((0, 0, 0), (8, 0, 0), 1), ((-5, 0, -6), (0, 33, 0), .87))
    vue(57, 30)
    lumiere((1, .96, .90), 3.6, (.36, .56, 1), 8, (1, .74, .36), 7, (.105, .125, .185))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.22, .42, 1), 27, 1.35)
    sujet(T, im, (.8, 1.2, 2.5), (2.0, 1.3, .6), 1.4, .8, 1.2)
    fini(T, "I25")


def i26():
    """Grimoire d'echos : ouvert, les pages rayonnent en ondes violettes."""
    base(papier=((.420, .330, .420), dict(rough=.9, streak=(.05, .05, 3.0), scale=.5, lo=.40, hi=1.5)))
    cuir("cuir_n", (.060, .034, .105), hi=2.6)
    mk("silver", (.420, .400, .500), .28, 1.0, lo=.28, hi=1.9, edge=1.7, cool=.1, ao=7, scale=.10, cavity=.9)
    nacre("pages", 1.0, .75)
    zt = lambda x: 11.5 * (1 - np.exp(-np.abs(x) / 3.6)) * (1 - .50 * (np.abs(x) / 36) ** 2.0) + .8

    def lueur(x, y):
        """Couleur et lueur des pages : cercles qui se propagent depuis la reliure."""
        u = np.abs(x) - 18.5
        r = np.hypot(u, y)
        e = np.exp(-(np.hypot(u + 6, y) / 21) ** 2)
        w = sum(np.exp(-((r - q) / l) ** 2) for q, l in ((3.0, .75), (7.2, .60), (12.6, .70)))
        a = np.arctan2(y, u)
        ra = np.exp(-((np.abs((a * 6 / PI) % 1 - .5)) / .11) ** 2) * (np.abs(r - 9.9) < 1.9)
        g = np.clip(w + .7 * ra, 0, 1)
        c = np.array((.20, .115, .27)) + (np.array((.42, .11, .80)) - (.20, .115, .27)) * np.clip(e * 1.1, 0, 1)[..., None]
        c = c + (np.array((1.0, .78, 1.0)) - c) * (g * .85)[..., None]
        c *= (.62 + .38 * sstep(35, 27, np.abs(x)) * sstep(25, 19, np.abs(y)))[..., None]
        return np.concatenate([np.clip(c, 0, 1), (.04 + .30 * e + 1.7 * g)[..., None]], -1)
    o = []
    for s in (1, -1):
        nx, ny = 150, 190
        x, y = np.meshgrid(np.linspace(.2, 34, nx), np.linspace(-24, 24, ny), indexing="ij")
        z = zt(x) + .25 * np.sin(y * .22 + x * .1)
        V_ = np.stack([s * x, y, z], -1).reshape(-1, 3)
        F = [(i * ny + k, (i + 1) * ny + k, (i + 1) * ny + k + 1, i * ny + k + 1)[::s] for i in range(nx - 1) for k in range(ny - 1)]
        q = mesh("page", V_, F, M["pages"])
        set_col(q, "peint", lueur(s * x, y).reshape(-1, 4).astype(np.float32))
        o.append(q)
        xs = np.linspace(.2, 34, 60)                        # tranches de papier, devant, derriere et sur le cote
        for y0 in (-24, 24):
            t = np.linspace(0, 1, 9)
            G = np.stack([np.repeat(s * xs[:, None], 9, 1), np.repeat((y0 + 0 * xs)[:, None], 9, 1) + .3 * np.sin(np.arange(9) * 2.3), t[None] * zt(xs)[:, None]], -1)
            o.append(cloth(G, "papier", None, thick=.2))
        t = np.linspace(0, 1, 9)
        ys = np.linspace(-24, 24, 20)
        G = np.stack([np.tile(s * (34 + .5 * np.sin(np.arange(9) * 2.1)), (20, 1)), np.repeat(ys[:, None], 9, 1), np.tile(t * zt(np.array(34.)), (20, 1))], -1)
        o.append(cloth(G, "papier", None, thick=.2))
        o.append(place(block(38.5, 54, 2.6, 4 + s, M["cuir_n"], 14, .5), (s * 18.2, 0, -2.8)))      # plats
        for y in (-1, 1):                                   # coins d'argent
            c_ = np.array((s * 37.6, y * 27.2))
            T_ = [c_, c_ + (-s * 11, 0), c_ + (-s * 7, -y * 3.5), c_ + (-s * 3.5, -y * 7), c_ + (0, -y * 11)]
            k = relief(T_ if s * y < 0 else T_[::-1], 1.5, "silver", .8, .45, faces=1500, base_=1.6)
            o.append(place(k, (0, 0, -1.6), (90, 0, 0)))
            setV(o[-1], getV(o[-1]) * (1, -1, 1))
    o.append(tu([(0, -27.5, -2.4), (0, 0, -2.6), (0, 27.5, -2.4)], [3.4, 3.4, 3.4], 14, "cuir_n", 20))
    TR = (((0, 0, 0), (0, 0, -16), 1.10),)
    tr(o, *TR)
    point((0, -2, 34), (.60, .20, 1), 22, 8)
    vue(52, 34, 43, 0, (0, 0, 15))
    lumiere((1, .92, .90), 3.0, (.60, .22, 1), 8, (.90, .50, 1), 7, (.095, .075, .15))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.58, .20, 1), 28, 1.2, (0, .15))
    c = pt((0, 0, 6), *TR)
    rayons(T, c, (.70, .24, 1.5), .75, 5, 5, .95)
    halo(T, c + (0, .28), .50, (.60, .16, 1.3), .50, 1.6)
    sujet(T, im, (1.3, .6, 2.6), (1.8, .9, 2.4), 1.12, .75, 1.3)
    halo(T, c, .20, (.95, .45, 1.7), .55, 1.5)
    for i, (h, R, k) in enumerate(((.16, .22, 1.15), (.38, .36, 1.0), (.63, .50, .8))):   # les echos montent
        anneau(T, (c[0], c[1] + h), R, .030, (.80, .36, 1), .28, k, 4 + i, .2, -5)
        anneau(T, (c[0], c[1] + h), R * .985, .010, (1, .80, 1), .28, k * .8, 9 + i, .2, -5)
    etincelles(T, 34, c + (0, .15), .85, (.80, .40, 1), 6, 90, .7, .005, .035, 2.0)
    fini(T, "I26")


# ================================================================== 27 a 32
def epine(p, d, l, r, mat, courbe=(0, 0, -.35)):
    """Epine crochue plantee en p, dirigee vers d."""
    p, d = np.asarray(p, float), np.asarray(d, float)
    d = d / np.linalg.norm(d)
    c = np.asarray(courbe, float) * l
    return tu([p - d * r * .6, p + d * l * .45, p + d * l * .92 + c], [r, r * .62, .06], 6, mat, 9)


def i27():
    """Gilet de ronces : cuir vert sombre enserre de tiges d'acier epineuses."""
    base(fil=((.300, .260, .130), dict(rough=.8)))
    cuir("cuir_v", (.062, .098, .040), hi=2.4, bump=.6)
    cuir("dleather", (.075, .046, .028), hi=2.4)
    acier("ronce", (.300, .325, .340), .28, .30, 2.0, edge=1.8, ao=6)
    acier("fer", (.110, .120, .125), .40, .32, 2.3)
    v = Vol((-46, -24, -52), (46, 24, 50), .7)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    g = v.new()
    g.add(ell((0, 0, 18), (24, 14.5, 26)))
    g.add(ell((0, 0, -12), (19.5, 12.5, 26)), 7)
    g.add(ell((0, 0, -38), (25, 16, 14)), 9)
    g.add(mir(limb([(6, 1, 37), (16, 1, 35), (23, 1, 31)], [7.5, 8.0, 7.0])), 6)
    an = np.arctan2(Xv, -Yv)
    D = (g.D + .5 * np.abs(np.sin(an * 9)) ** 3 * (Zv < -18)).astype(np.float32)
    a = np.abs(Xv)
    cou = np.sqrt((Xv / 1.0) ** 2 + ((Zv - 46) / 1.55) ** 2) - 13.0        # encolure en V
    cou = np.minimum(cou, (a * 1.0 + (22 - Zv) * .62) * .85)
    emm = np.sqrt((a - 35) ** 2 + ((Zv - 14) * .72) ** 2) - 14.5
    bas = -44 + 5.0 * np.exp(-(Xv / 5) ** 2) + 1.5 * np.sin(an * 5)
    R = np.maximum(np.maximum(-cou, -emm), bas - Zv)
    o = [plaque(v, D, -1.4, 1.0, R, "cuir_v", 26000, .8)]
    o.append(filet(v, D, .9, R + .4, 1.35, "dleather", 9000))
    o.append(filet(v, D, 1.0, R + 3.6, .42, "fil", 7000, .3 - np.abs(np.sin(Zv * 1.1 + Xv * .9))))
    fr = np.where(Yv < 0, -9, 9)
    o.append(plaque(v, D, .6, 2.2, np.maximum(np.maximum(a - 2.6, R + 1), fr), "dleather", 4000))
    for z in np.arange(-36, 18, 9.0):                       # pattes de fermeture
        P = v.onto(D, [(0, 0, z)], (0, -1, 0), 2.6)[0]
        o.append(H.blob(tuple(P), (1.6, 1.2, 1.6), "fer", sub=2))
    for s in (1, -1):                                       # plaques rivetees sous le cuir : rangees de clous
        for z in (4, -8, -20, -32):
            for x in (8, 15):
                P = v.onto(D, [(s * (x + .1 * abs(z)), 0, z)], (0, -1, 0), 1.0)[0]
                o.append(H.blob(tuple(P), (1.15, .9, 1.15), "fer", sub=2))
    r = np.random.default_rng(8)

    def tige(A, Z, off=1.6, rr=1.55, n=90, l=9.5, pas=6, bord=1.0):
        A, Z = (np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(q)), q) for q in (A, Z))
        A = np.radians(A)
        Z = Z + 1.6 * np.sin(np.linspace(0, 1, n) * 17 + r.uniform(0, 6))
        P, U = [], []
        for q, z in zip(A, Z):
            d = np.array((math.sin(q), -math.cos(q), 0))
            P.append(v.onto(D, [(0, 0, z)], tuple(d), off, 48)[0])
            U.append(d)
        P, U = spline(np.array(P)[::4], n), np.array(U)
        o.append(tu(P, rr * (1 + .16 * np.sin(np.arange(n) * 1.1)), 9, "ronce"))
        T_ = np.gradient(P, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        for i in range(3, n - 2, pas):
            u = U[i] * r.uniform(.5, 1.0) + np.array((0, 0, 1.0)) * r.choice((-1, 1)) * r.uniform(.35, 1.0) + T_[i] * r.uniform(-.2, .5)
            lat = abs(U[i][0]) ** 3
            o.append(epine(P[i], u + U[i] * lat * 1.4, l * r.uniform(.7, 1.15) * (1 + .5 * lat), rr * .95, "ronce", tuple(T_[i] * .30)))
    tige([-118, -40, 40, 118], [18, 4, -2, -14])
    tige([-118, -50, 30, 118], [-10, -12, -28, -34])
    tige([118, 40, -40, -118], [12, 12, -14, -30], 2.8)
    tige([118, 60, -20, -118], [-26, -34, -38, -40], 2.4, 1.4)
    for s in (1, -1):                                       # une tige passe sur chaque epaule
        K = [(s * 17, -13.5, 14), (s * 19.5, -11.5, 27), (s * 19, -5, 38), (s * 17, 3, 44.5), (s * 15, 11, 38)]
        P = spline(K, 40)
        o.append(tu(P, 1.7 * (1 + .16 * np.sin(np.arange(40) * 1.1)), 9, "ronce"))
        for i in range(3, 38, 4):
            d = P[i] - (s * 13, 0, 22)
            o.append(epine(P[i], d / np.linalg.norm(d) + r.normal(size=3) * .30, r.uniform(9, 14), 1.6, "ronce", (s * .15, 0, .1)))
    tr(o, ((0, 0, 1), (0, 0, 0), .90), ((0, 0, 0), (6, 0, -20), 1))
    vue(53, 30, 3)
    lumiere((1, .97, .90), 3.8, (.55, 1, .45), 6, (.80, .92, 1), 7, (.11, .13, .11))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.42, .72, .26), 31, 1.25)
    sujet(T, im, (1.0, 1.7, .8), (1.4, 1.7, 1.8), 1.65, .8, 1.1)
    fini(T, "I27")


def spectre(nom, sombre, clair, k=1.0, z0=-26, z1=-62, plein=.80):
    """Etoffe fantome : bords lumineux, coeur translucide, le bas se dissout."""
    n = Nodes(nom)
    lw = n.n("LayerWeight")
    lw.inputs[0].default_value = .5
    f = lw.outputs["Facing"]
    st = n.noise(.085, 5, (1, 1, .22))
    ao = n.n("AmbientOcclusion", samples=12)
    ao.inputs["Distance"].default_value = 12
    q = n.math("ADD", n.math("MULTIPLY", n.math("POWER", f, 1.6), .85), n.math("MULTIPLY", n.math("SUBTRACT", st, .45), 1.1))
    q = n.math("MULTIPLY", n.math("ADD", q, .22), n.ramp(ao.outputs["AO"], .15, .95, .12, 1.0))
    c = n.mix(n.ramp(q, .0, .75), sombre, clair)
    b, tp, m, o = n.n("BsdfPrincipled"), n.n("BsdfTransparent"), n.n("MixShader"), n.n("OutputMaterial")
    n.val(b.inputs["Base Color"], c)
    b.inputs["Roughness"].default_value = .55
    n.val(b.inputs["Emission Color"], c)
    n.val(b.inputs["Emission Strength"], n.math("MULTIPLY", n.ramp(q, .05, .9), k))
    sp = n.n("SeparateXYZ")
    n.l(n.n("TexCoord").outputs["Object"], sp.inputs[0])
    z = n.math("ADD", sp.outputs[2], n.math("MULTIPLY", n.math("SUBTRACT", n.noise(.07, 4, (1, 1, .3), seed=4), .5), 34))
    a = n.math("MULTIPLY", n.ramp(z, z1, z0), n.math("ADD", plein, n.math("MULTIPLY", f, 1 - plein)), clamp=True)
    n.val(m.inputs[0], a)
    n.l(tp.outputs[0], m.inputs[1])
    n.l(b.outputs[0], m.inputs[2])
    n.l(m.outputs[0], o.inputs[0])
    M[nom] = n.m
    return n.m


def i28():
    """Manteau spectral : une grande cape a capuche, vide, qui flotte."""
    base()
    spectre("voile", (.004, .050, .056), (.300, .800, .720), .62, -10, -45, .72)
    spectre("fond_", (.000, .003, .004), (.004, .030, .032), .15, -10, -45, 1.0)
    mk("silver", (.400, .470, .480), .28, 1.0, lo=.30, hi=1.9, edge=1.6, cool=.1, ao=7, scale=.10, cavity=.9)
    gemme("perle", (.01, .16, .16), (.12, .85, .72), (.85, 1, .95), 2.2)
    v = Vol((-40, -28, -10), (40, 32, 58), .6)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    F = v.new()                                             # capuche profonde et mante
    F.add(ell((0, 0, 28), (17.0, 16.5, 16.5)))
    F.add(limb([(0, 4, 36), (0, 14, 35), (0, 21, 25)], [10, 7.0, 1.2]), 7)
    F.add(limb([(-9, -13, 34), (0, -17.5, 41.5), (9, -13, 34)], [2.0, 3.2, 2.0]), 5)
    F.add(limb([(0, 2, 20), (0, 1.5, 9)], [14.5, 17]), 6)
    F.add(ell((0, 1, 2), (31, 17, 11)), 7)
    th = np.arctan2(Xv, -(Yv - 1))
    pl = 1.5 * np.abs(np.sin(th * 4 + Zv * .10)) * sstep(20, 8, Zv) + .9 * np.abs(np.sin(Zv * .34 + 2.0 * np.cos(th))) * sstep(14, 24, Zv) * sstep(.5, 1.8, np.abs(th))
    D = (F.D + pl).astype(np.float32)
    O_ = v.full(ell((0, -17.0, 25.0), (11.6, 14.0, 14.5)))
    zb = -3 + 3.5 * np.cos(th * 4)
    R = smax(-O_, B(v, zb - Zv), .8)
    o = [plaque(v, D, -.6, .6, R, "voile", 26000, .4), v.mesh(bead(D, B(v, R + .3), 1.15).astype(np.float32), M["voile"], 9000)]
    o.append(plaque(v, D, -2.2, -1.2, R + .5, "fond_", 8000, .3))
    n, m = 56, 161
    pr = spline([(18, 6, 0), (26, 0, 0), (28, -12, 0), (31, -30, 0), (38, -48, 0), (47, -66, 0)], n)[:, :2]

    def pan(d, o0, o1):
        G = np.zeros((n, m, 3))
        for i in range(n):
            t = i / (n - 1)
            a = np.linspace(-1, 1, m) * np.radians(180 - (o0 + (o1 - o0) * t ** 1.2))
            f = np.cos(a * 7 + 1.1 * np.sin(a * 2) + t * 1.6) + .45 * np.cos(a * 13 + 1.7 + t * 2)
            Q = (pr[i, 0] + d) * (1 + (.02 + .15 * sstep(.05, .7, t)) * f)
            G[i] = np.stack([np.sin(a) * Q + 13 * t ** 1.8 + 4 * np.sin(t * 5) * t, np.cos(a) * Q * .72 + 2, pr[i, 1] + 5 * np.cos(a * 5 + 1) * t ** 2 + 6 * np.sin(a) * t ** 2], 1)
        return G
    H.DECHIRE = 1.3
    try:
        o.append(cloth(pan(0, 5, 26), "voile", None, thick=.7))
    finally:
        H.DECHIRE = 0
    o.append(cloth(pan(-2.0, 6, 27), "fond_", None, thick=.5))
    P = v.onto(D, [(0, 0, 7)], (0, -1, 0), 1.6)[0]
    o.append(place(lathe([(4.0, 0), (5.8, 1.0), (5.4, 2.4), (3.8, 2.4)], 32, M["silver"], cap=False), tuple(P + (0, 1.2, 0)), (90, 0, 0)))
    o.append(H.blob(tuple(P), (3.9, 2.4, 3.9), "perle", sub=3))
    for s in (1, -1):
        o.append(tu([P + (s * 5, 1, 1), P + (s * 9, 2.0, 4), P + (s * 13, 4, 3)], [1.3, 1.0, .1], 8, "silver", 14))
    TR = (((-5, 0, 10), (0, 0, 0), .84), ((0, 0, 0), (4, 0, -26), 1), ((0, 0, 0), (0, 6, 0), 1))
    tr(o, *TR)
    vue(54, 30, 2)
    lumiere((.92, 1, .98), 2.4, (.20, 1, .85), 8, (.55, 1, .95), 7, (.05, .11, .11))
    im = photo_v(o, 90)
    T = Toile()
    fond_objet(T, (.24, .72, .68), 32, 1.25)
    c = pt((0, 0, -4), *TR)
    halo(T, c, .75, (.05, .55, .48), .55, 1.5)
    TEAL = [(0, (.002, .02, .02)), (.25, (.01, .12, .11)), (.55, (.06, .45, .40)), (.85, (.35, 1.0, .85)), (1, (.8, 1.5, 1.3))]
    fumee(T, np.exp(-((X - .12) / .75) ** 2 - ((Y + .80) / .26) ** 2) * .9, (.004, .03, .032), (.08, .42, .38), 5, 2.4, (-.4, .8), .75)
    L_ = [([(x, -.62), (x + .05, -.74), (x - .02 + w, -.86), (x + .08 + w, -1.0)], [.035, .050, .030, .004]) for x, w in ((-.42, -.05), (-.20, .02), (.02, .0), (.22, .05), (.44, .08), (.60, .12))]
    feu(T, L_, TEAL, 6, .08, .8, 2.4, .5, .4, .55)
    sujet(T, im, (.4, 1.7, 1.45), (.7, 1.9, 1.7), 1.25, .75, 1.6, 1.0, 1.0, 1.0, 1.10)
    e = pt((0, -8, 25), *TR)
    halo(T, e + (0, -.03), .13, (.03, .42, .36), .22, 1.6)
    etincelles(T, 26, c, 1.0, (.35, 1, .85), 7, 80, .8, .005, .03, 1.8, .3)
    fini(T, "I28")


def i29():
    """Lames jumelles : deux dagues courbes croisees."""
    base()
    acier("lam", (.330, .370, .390), .24, .36, 1.8, edge=2.4, streak=(1, 1, .3))
    mk("gold", (.460, .260, .072), .32, 1.0, lo=.26, hi=2.0, edge=1.5, cool=.1, ao=8, scale=.10, cavity=.9)
    cuir("leather", (.120, .018, .016), hi=2.3)
    gemme("vert_", (.004, .14, .08), (.03, .80, .42), (.60, 1, .80), 2.0)
    acier("grave", (.075, .090, .095), .40, .40, 2.0)
    tous = []
    for s, y0 in ((1, -4.5), (-1, 4.5)):
        ch = [(0, 11), (5.5, 28), (7.5, 47), (2, 66), (-13, 84)]
        L, P, N, a, b = lame(ch, [6.6, 8.6, 10.2, 9.6, 6.0, .1], [6.0, 5.2, 5.2, 5.0, 3.4, .1], [2.4, 2.2, 1.6, .1], "lam", 74, True, ((.35 if s > 0 else .58, 1, .16, .016), (.72, 1, .12, .014), (.46, -1, .20, .02)))
        o = [L]
        for x in (1, -1):                                   # volute gravee le long de la gouttiere
            Q = P[6:46] + N[6:46] * (1.3 * np.sin(np.linspace(0, 11, 40)))[:, None]
            o.append(tu(np.c_[np.full(40, x * 1.35) * np.linspace(1, .72, 40), Q], np.linspace(.75, .3, 40), 6, "grave"))
        v = Vol((-8, -24, -34), (8, 24, 26), .4)
        g = v.new()
        g.add(limb([(0, -4, 10), (0, -12, 11.5), (0, -17, 18), (0, -14, 23)], [3.8, 3.0, 2.2, .2], 24, ((1, 0, 0), .85)))
        g.add(limb([(0, 4, 10), (0, 12, 8.5), (0, 17, 2), (0, 15, -4)], [3.8, 3.0, 2.2, .2], 24, ((1, 0, 0), .85)), 1)
        g.add(ell((0, 0, 10), (4.6, 6.6, 5.2)), 1.5)
        o.append(v.mesh(g.D, M["gold"], 9000))
        for x in (1, -1):
            o.append(H.blob((x * 4.2, 0, 10), (1.8, 3.2, 3.2), "vert_", sub=3))
        o.append(manche(-20, 6, 3.3, "leather", 90, .95, .17, .9))
        e = np.linspace(0, 2 * PI, 40)
        o.append(bague(-20, 4.0, 1.5, "gold"))
        o.append(tu(np.stack([0 * e, np.cos(e) * 5.0, np.sin(e) * 5.0 - 27], 1), 1.75, 10, "gold"))      # anneau du pommeau
        tr(o, ((0, 0, -31), (0, 0, -90), 1), ((0, 0, 0), (0, 0, 14), 1), ((0, 0, 0), (0, 40, 0), .98))
        if s < 0:
            for q in o:
                setV(q, getV(q) * (-1, 1, 1))
                q.data.flip_normals()
        pose(o, (0, y0, 0))
        tous += o
    pose(tous, (0, 0, -1), (0, 0, 0), .98)
    vue(53, 30)
    lumiere((1, .97, .92), 3.6, (.30, 1, .72), 6, (1, .80, .48), 6, (.11, .135, .13))
    im = photo(tous, 64)
    T = Toile()
    fond_objet(T, (.18, .66, .48), 33, 1.3)
    arc(T, (0, -.10), .93, 28, 152, .10, (.40, 1, .75), .95, 0, 3, .35, .6, .35)
    sujet(T, im, (.7, 1.8, 1.4), (1.7, 1.5, .9), 1.5, .85, 1.1)
    for x in (-1, 1):
        halo(T, (x * .50, .52), .045, (2.0, 2.5, 2.4), .7, 1.1)
    fini(T, "I29")


def chausse(haut, r, bout, rb, ymin=-34, larg=1.0, pas=.5, talon=0.0, lx=15.0):
    """Corps d'une botte : tige (rayons r de haut en bas), pied (points bout, rayons rb). La pointe regarde -Y, la semelle est a z = 0."""
    v = Vol((-lx, ymin, -1), (lx, 20, haut + 8), pas)
    g = v.new()
    g.add(limb([(0, 3.2, haut), (0, 3.4, haut * .66), (0, 4.4, haut * .34 + 2), (0, 4.2, 9 + talon)], r, 24))
    g.add(limb([(0, 5, 6 + talon)] + bout, rb, 30, ((1, 0, 0), larg)), 3.5)
    return v, g


def semelle(v, D, mat, h=3.0, talon=6.0, b=1.5, yt=3.5):
    o = [v.mesh(smax((D - b).astype(np.float32), B(v, np.maximum(v.Z - h, .2 - v.Z)), .4).astype(np.float32), M[mat], 5000)]
    if talon:
        o.append(v.mesh(smax((D - b - .3).astype(np.float32), B(v, np.maximum(np.maximum(v.Z - talon, .2 - v.Z), yt - v.Y)), .4).astype(np.float32), M[mat], 3000))
    return o


def i30():
    """Bottes de celerite : souples et basses, de petites ailes de lumiere aux chevilles."""
    base(azur=((.040, .175, .300), dict(cloth=1, lo=.32, hi=2.2)))
    cuir("creme", (.430, .345, .230), lo=.36, hi=1.6)
    cuir("dleather", (.110, .070, .046), hi=2.2)
    mk("gold", (.520, .290, .080), .32, 1.0, lo=.26, hi=1.9, edge=1.5, cool=.1, ao=8, scale=.10, cavity=.9)
    nacre("plume", 1.0, .5)

    def une(seed, ailes=(1, -1)):
        v, g = chausse(27, [10.4, 9.0, 7.6, 7.2], [(0, -7, 7.0), (0, -18, 5.4), (0, -27, 4.4)], [7.0, 7.2, 6.4, 3.6], -36)
        Xv, Yv, Zv = v.X, v.Y, v.Z
        an = np.arctan2(Yv - 3, Xv)
        pli = .9 * np.abs(np.sin(Zv * .55 + 1.4 * np.sin(an + seed))) * np.exp(-((Zv - 15) / 7) ** 2) + .5 * np.abs(np.sin((Yv + Zv) * .55)) * np.exp(-((Yv + 11) / 6) ** 2)
        F = (g.D + pli).astype(np.float32)
        zt = 27 + 3.0 * np.sin(an) * 1.0                    # le haut plonge devant
        o = [v.mesh(smax(F, B(v, np.maximum(1.6 - Zv, Zv - zt)), .6).astype(np.float32), M["creme"], 14000)]
        o += semelle(v, g.D, "dleather", 2.8, 5.0)
        zb = zt - 7.5 + 2.2 * np.cos(an * 3)
        o.append(plaque(v, F, .3, 1.7, np.maximum(Zv - zt - .4, zb - Zv), "azur", 5000))
        o.append(filet(v, F, 1.6, zb + .3 - Zv, .60, "gold", 2500))
        o.append(filet(v, F, 1.2, zt - Zv, .85, "gold", 2500))
        q = np.abs((Zv - 11.5) - .32 * (Yv + 2)) - 1.7      # bride en travers du cou-de-pied
        o.append(plaque(v, F, .2, 1.5, np.maximum(q, Yv - 16), "azur", 3500, .4))
        o.append(plaque(v, F, .1, 1.1, np.maximum((Yv + 20) - (Zv - 8) * .4 + .02 * Xv ** 2, 2.4 - Zv), "dleather", 3000))
        o.append(filet(v, F, 1.0, (Yv + 20) - (Zv - 8) * .4 + .02 * Xv ** 2 + .3, .5, "gold", 1500, 3 - Zv))
        for s in ailes:
            c = v.onto(F, [(0, 7, 15)], (s, 0, 0), 1.2)[0]
            o.append(place(lathe([(.01, 0), (4.6, 0), (4.8, 1.2), (3.0, 2.6), (.01, 3.0)], 28, M["gold"]), tuple(c), (0, s * 90, 0)))
            for i in range(2):                              # grandes plumes ecartees, couvertures courtes
                for k in range((6, 4)[i]):
                    e = math.radians((12 + k * 15.5) if i == 0 else (24 + k * 17))
                    l = (38 - k * 2.4 - (k == 0) * 6, 17 - abs(k - 1.5) * 1.5)[i]
                    w = (4.1, 3.7)[i]
                    d, n_ = np.array((math.cos(e), math.sin(e))), np.array((-math.sin(e), math.cos(e)))
                    a = np.array((8.5, 16.5)) + n_ * (k - 2.5) * .5
                    f, *_ = lame([tuple(a), tuple(a + d * l * .35 - n_ * l * .05), tuple(a + d * l * .72 - n_ * l * .04), tuple(a + d * l + n_ * l * .07)], [w * .3, w * .9, w, w * .8, .1], [w * .3, w * .8, w * .9, w * .6, .1], [.55, .6, .4, .1], "plume", 44, False)
                    V_ = getV(f)[:, 1:] - a              # racine ambree, pointe claire, tige et barbes marquees
                    t_, u_ = np.clip(V_ @ d / l, 0, 1), V_ @ n_ / w
                    c_ = np.array((.62, .22, .035)) + (np.array((1.0, .84, .52)) - (.62, .22, .035)) * sstep(.02, .80, t_)[:, None]
                    c_ = c_ * (1 - .45 * np.exp(-(u_ / .13) ** 2) - .30 * (np.sin((t_ * l - np.abs(u_) * w * 1.1) * 2.1) > .55) - .35 * sstep(.55, .95, np.abs(u_)))[:, None]
                    set_col(f, "peint", np.concatenate([np.clip(c_, 0, 1), (.05 + .30 * t_)[:, None]], 1).astype(np.float32))
                    pose([f], (c[0] + s * (1.6 + i * 1.3 + k * .22), 0, 0))
                    o.append(f)
        return o
    A, Z = une(0, (-1,)), une(2, (-1,))
    TA = (((0, 0, -14), (18, 0, 0), 1.0), ((0, 0, 0), (0, 0, 74), 1.0), ((0, -12, -12), (0, 0, 0), 1.18))
    TB = (((0, 0, -14), (-4, 0, 0), 1.0), ((0, 0, 0), (0, 0, 66), 1.0), ((16, 22, 14), (0, 0, 0), 1.0))
    tr(A, *TA)
    tr(Z, *TB)
    vue(52, 32, 8)
    lumiere((1, .96, .88), 3.4, (1, .80, .38), 6, (.55, .80, 1), 7, (.11, .135, .17))
    im = photo(A + Z, 72)
    T = Toile()
    fond_objet(T, (.24, .60, 1.0), 34, 1.9)
    ca, cb = pt((-10, 22, 32), *TA), pt((-10, 22, 32), *TB)
    halo(T, ca, .48, (1.0, .70, .30), .42, 1.5)
    halo(T, cb, .30, (1.0, .70, .30), .25, 1.5)
    for y, l in ((-.62, .7), (-.35, .5), (-.80, .45)):      # filets de vitesse
        q, t, _ = trait([(-1.0, y + .06), (-1.0 + l, y)], [.002, .012], 8)
        T.ajoute(np.clip(q, 0, 1) * .8, (.9, .85, .7))
    sujet(T, im, (2.0, 1.4, .6), (.9, 1.4, 2.1), 1.3, .8, 1.3)
    halo(T, ca, .30, (1.4, .8, .25), .16, 1.5)
    etincelles(T, 26, ca, .8, (1, .80, .40), 6, 150, .7, .005, .05, 2.0)
    fini(T, "I30")


def i31():
    """Bottes du bourreau : cuir noir, plaques et pointes, touches de rouge."""
    base(sangv=((1.0, .040, .030), dict(glow=1, hi=1.9)), pourpre=((.240, .012, .016), dict(cloth=1, lo=.30, hi=2.4)))
    cuir("noir", (.046, .036, .040), hi=3.0)
    cuir("dleather", (.028, .022, .026), hi=3.0)
    acier("fer", (.095, .098, .118), .36, .30, 2.6, edge=2.6, ao=9)
    acier("pointe", (.250, .255, .280), .28, .30, 2.0, ao=6)

    def une(m, seed):
        v, g = chausse(52, [11.6, 10.2, 8.2, 7.8], [(0, -8, 7.6), (0, -19, 6.0), (0, -27, 5.0)], [7.4, 7.8, 7.6, 5.0], -40, pas=.55, lx=18)
        Xv, Yv, Zv = v.X * m, v.Y, v.Z
        an = np.arctan2(Yv - 3, Xv)
        pli = .9 * np.abs(np.sin(Zv * .40 + 1.4 * np.sin(an + seed))) * np.exp(-((Zv - 20) / 9) ** 2)
        F = (g.D + pli).astype(np.float32)
        zt = 52 - 4.0 * np.sin(an) + 2.6 * np.abs(np.cos(an * 2))
        G = (F - np.clip((Zv - 42) * .16, 0, 2.4)).astype(np.float32)
        o = [v.mesh(smax(G, B(v, np.maximum(1.6 - Zv, Zv - zt)), .6).astype(np.float32), M["noir"], 16000)]
        o += semelle(v, g.D, "dleather", 3.4, 6.5, 1.9)
        o.append(plaque(v, G, .4, 2.0, np.maximum(Zv - zt - .3, zt - 8 + 2.4 * np.cos(an * 4) - Zv), "pourpre", 5000))
        o.append(filet(v, G, 1.6, zt - Zv, .95, "fer", 3000))
        fr = np.abs(np.arctan2(Xv, -(Yv - 3)))              # jambiere : trois lames en chevron
        for i in range(3):
            z0 = 17 + i * 9.6
            c = z0 + 6.0 * (1 - fr) + .0
            R = np.maximum(np.maximum(Zv - c - 11.0, c - Zv), (fr - 1.35) * 9)
            Q = (F - (Zv - c) * -.10 - .6 - i * .35).astype(np.float32)
            o.append(plaque(v, Q, .3, 1.9, R, "fer", 5000, .6))
            P = v.onto(Q, [(0, 0, z0 + 11.0)], (0, -1, 0), 1.0)[0]
            o.append(epine(P, (0, -1, .35), 11 + i * 1.5, 2.7, "pointe", (0, 0, .28)))
            for s in (1, -1):
                d = np.array((s * .80, -.60, 0))
                P = v.onto(Q, [(0, 0, z0 + 8.0)], tuple(d), 1.2)[0]
                o.append(epine(P, d + (0, 0, .35), 7.5, 1.9, "pointe", (0, 0, .25)))
        o.append(filet(v, F, 1.0, np.maximum(np.abs(fr - 1.55) * 9 - .5, np.maximum(14 - Zv, Zv - 40)), .7, "sangv", 3000))
        for i in range(4):                                  # lames du pied
            y0 = -30 + i * 6.4
            q = Yv - y0 - (Zv - 8) * .35 + .025 * Xv ** 2
            Q = (F - .5 - (3 - i) * .28).astype(np.float32)
            o.append(plaque(v, Q, .2, 1.6, np.maximum(np.maximum(-q if i else -9, q - 7.6), 3.0 - Zv), "fer", 4000, .5))
            if i < 3:
                P = v.onto(Q, [(0, y0 + 5, 0)], (0, 0, 1), 1.2)[0]
                o.append(epine(P, (0, -.35, 1), 6.5 + i, 2.0, "pointe", (0, .10, 0)))
        for s in (1, -1):
            o.append(epine((s * 5.5, -28, 5), (s * .5, -1, .10), 8.5, 2.1, "pointe", (0, 0, .15)))
        o.append(epine((0, 12.5, 9), (0, 1, .15), 12, 2.4, "pointe", (0, 0, .3)))
        q = np.abs(Zv - 13.5 - .22 * (Yv - 3)) - 1.9
        o.append(plaque(v, F, .8, 2.4, q, "pourpre", 3500, .4))
        return o
    A, Z = une(1, 0), une(-1, 2)
    tr(A, ((12.5, 0, -27), (0, 0, 14), 1.0))
    tr(Z, ((-14, 3, -27), (0, 0, -16), 1.0))
    o = tr(A + Z, ((0, 0, 0), (0, 0, -30), 1.05))
    vue(49, 34, 17, 0, (-3, 0, -1))
    lumiere((1, .94, .90), 4.2, (1, .10, .08), 9, (1, .46, .34), 8, (.135, .115, .13))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.80, .10, .10), 36, 1.35)
    T.assombrit(np.exp(-((X + .02) / .85) ** 2 - ((Y + .72) / .16) ** 2) * .7)
    sujet(T, im, (2.2, .30, .25), (1.8, .85, .7), 1.45, .8, 1.2)
    fini(T, "I31")


SIGNES = [[[(0, -1.9), (0, -.95)], [(0, .95), (0, 1.9)], [(-.85, 0), (0, 1.0), (.85, 0), (0, -1.0), (-.85, 0)], [(-.7, 1.5), (0, 1.9), (.7, 1.5)]],
          [[(-.8, -1.2), (.8, 1.2)], [(-.8, 1.2), (.8, -1.2)], [(0, -.5), (0, .5)]], [[(-.8, 0), (0, 1.2), (.8, 0), (0, -1.2), (-.8, 0)]]]


def rune_(k, s, r, mat="ember"):
    """Signe invente, du plan XY, trait franc de rayon r."""
    o = []
    for L in SIGNES[k]:
        P = np.array([(x * s * .95, z * s, 0) for x, z in L], float)
        for a, b in zip(P, P[1:]):
            o.append(tu(a + (b - a) * np.linspace(0, 1, 7)[:, None], [r * .7, r, r, r, r, r, r * .7], 7, mat))
    return o


def i32():
    """Bottes de sorcier : velours violet, pointes recourbees, runes d'or."""
    base(velours=((.095, .026, .200), dict(cloth=1, lo=.26, hi=2.6, bump=.35, bump_scale=1.2, scale=.07, edge=1.0)), revers=((.210, .070, .360), dict(cloth=1, lo=.30, hi=2.0)), ember=((1.0, .60, .14), dict(glow=1, hi=1.7)))
    mk("gold", (.500, .270, .072), .32, 1.0, lo=.26, hi=2.0, edge=1.5, cool=.1, ao=8, scale=.10, cavity=.9)
    cuir("dleather", (.060, .030, .062), hi=2.6)
    gemme("amet", (.06, .005, .14), (.55, .10, 1.0), (.95, .70, 1), 2.2)

    def une(seed):
        v, g = chausse(44, [11.8, 9.2, 7.6, 7.2], [(0, -8, 7.0), (0, -20, 5.4), (0, -32, 5.2), (0, -42, 9.5), (0, -45.5, 17), (0, -41, 23)], [7.0, 7.2, 6.4, 4.7, 3.4, 2.4, 1.3], -52)
        Xv, Yv, Zv = v.X, v.Y, v.Z
        an = np.arctan2(Yv - 3, Xv)
        pied = sstep(-14, -22, Yv)
        pli = 1.7 * np.abs(np.sin(Zv * .33 + 1.3 * np.sin(an + seed))) * np.exp(-((Zv - 21) / 10) ** 2) * (1 - pied) + .6 * np.abs(np.sin((Yv + Zv * .6) * .45)) * sstep(-4, -12, Yv)
        F = (g.D + pli).astype(np.float32)
        zt = 44 + 5.5 * np.cos(an * 2 + PI) * .6 + 3.2 * np.cos(an * 5) * .6
        G = (F - np.clip((Zv - 32) * .30, 0, 5.0)).astype(np.float32)
        o = [v.mesh(smax(G, B(v, np.maximum(.8 - Zv, Zv - zt)), .5).astype(np.float32), M["velours"], 22000)]
        s_ = smax((g.D - 1.4).astype(np.float32), B(v, np.maximum(np.maximum(Zv - 2.8, .2 - Zv), -31 - Yv)), .4)
        o.append(v.mesh(s_.astype(np.float32), M["dleather"], 4000))
        o.append(v.mesh(smax((g.D - 1.6).astype(np.float32), B(v, np.maximum(np.maximum(Zv - 5.5, .2 - Zv), 4 - Yv)), .4).astype(np.float32), M["dleather"], 2500))
        zb = zt - 6.5 + 2.4 * np.cos(an * 5)
        o.append(plaque(v, G, .4, 1.7, np.maximum(Zv - zt - .3, zb - Zv), "revers", 7000))
        o.append(filet(v, G, 1.6, zb + .4 - Zv, .75, "gold", 4000))
        o.append(filet(v, G, 1.4, zt - Zv, .95, "gold", 4000))
        o.append(filet(v, F, .6, Zv - 4.4, .55, "gold", 4000, -30 - Yv))
        q = np.abs(Zv - 12.5 - .25 * (Yv - 3)) - 1.6
        o.append(plaque(v, F, .4, 1.8, np.maximum(q, -9), "revers", 3500, .4))
        c = np.array((0, -41, 23.0))                        # grelot d'or a la pointe
        o.append(H.blob(tuple(c + (0, 2.0, .6)), 3.7, "gold", sub=3))
        o.append(tu([c + (0, -2.5, -1.2), c + (0, -1.0, -.3), c + (0, .4, .1)], [2.6, 2.8, 2.0], 14, "gold"))
        for i, (y, z, t) in enumerate(((3.2, 25.2, 5.0), (-10.5, 9.4, 2.7), (-22.5, 6.4, 2.0))):       # runes
            for s in (1, -1):
                for k in rune_(i, t, .18 * t):
                    P = getV(k)
                    Q = np.stack([0 * P[:, 0], y + s * P[:, 0], z + P[:, 1]], 1)
                    n_ = P[:, 2] * .8
                    W = v.onto(g.D, np.stack([0 * n_, Q[:, 1], Q[:, 2]], 1), (s, 0, 0), .7, 30)
                    W[:, 0] += s * n_
                    setV(k, W)
                    o.append(k)
        P = v.onto(F, [(0, -5.5, 12.5 - 2.1)], (.75, -.66, 0), 2.4)[0]
        o.append(H.blob(tuple(P), (2.8, 2.8, 2.8), "amet", sub=3))
        return o
    A, Z = une(0), une(2)
    tr(A, ((-1, -13, -22), (0, 0, -76), 1.0))
    tr(Z, ((19, 20, -15), (0, 0, -60), 1.0))
    o = tr(A + Z, ((5, 0, 1), (0, -3, 0), 1.06))
    vue(53, 32, 9)
    lumiere((1, .94, .90), 3.4, (.66, .26, 1), 8, (1, .56, .80), 6, (.11, .085, .16))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.55, .22, .95), 37, 1.35)
    T.assombrit(np.exp(-((X + .02) / .85) ** 2 - ((Y + .66) / .12) ** 2) * .7)
    sujet(T, im, (1.5, .6, 2.6), (2.1, 1.0, 1.7), 1.6, .8, 1.1)
    etincelles(T, 18, (-.1, .1), .9, (1, .70, .28), 8, 90, .8, .005, .025, 1.8)
    fini(T, "I32")


# ================================================================== 33 a 38
def bruit_v(v, e, a, seed=4, oct_=3):
    """Bruit de volume, pour cabosser ou eroder un champ."""
    return a * fbm(np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3) / e, oct_, seed).reshape(v.n)


def i33():
    """Bottes de fer : solerets a lames, genouillere evasee, acier cabosse."""
    base()
    acier("acier", (.200, .215, .255), .28, .24, 2.4, bump=.35, ao=9)
    acier("sombre", (.080, .087, .112), .34, .28, 2.8, ao=9)
    mk("laiton", (.400, .235, .080), .36, 1.0, lo=.26, hi=2.0, edge=1.5, cool=.1, ao=8, scale=.10, cavity=.9)
    cuir("dleather", (.070, .040, .026), hi=2.5)

    def une(m, seed):
        v, g = chausse(38, [10.6, 9.4, 8.4, 8.0], [(0, -8, 8.2), (0, -20, 6.8), (0, -31, 4.8), (0, -39, 3.4)], [7.8, 8.6, 8.4, 5.6, 1.2], -46, pas=.55, lx=20)
        Xv, Yv, Zv = v.X * m, v.Y, v.Z
        g.add(limb([(0, -6.5, 40), (0, -6.0, 26), (0, -5.0, 15)], [2.4, 2.2, 1.6]), 3.5)       # arete du tibia
        g.add(limb([(0, -10, 14.5), (0, -22, 11.5), (0, -34, 7.0)], [1.8, 1.8, 1.0]), 4)
        D = (g.D + bruit_v(v, 6, .8, seed)).astype(np.float32)
        o = [v.mesh(smax((D + .6).astype(np.float32), B(v, np.maximum(1.2 - Zv, Zv - 39)), .5).astype(np.float32), M["dleather"], 9000)]
        o += semelle(v, g.D, "dleather", 2.6, 5.0, 1.8)
        for i in range(6):                                  # six lames qui se chevauchent, la pointe par-dessous
            y1 = 2.0 - i * 6.6
            q = Yv - y1 - (Zv - 8) * .40 + .030 * Xv ** 2
            Q = (D - .5 - .32 * np.clip(-q, 0, 9)).astype(np.float32)
            R = np.maximum(np.maximum(q, -q - (9.4 if i < 5 else 30)), 2.4 - Zv)
            o.append(v.mesh(plate(Q, -.6, .8, B(v, R), .5).astype(np.float32), M["acier" if i % 2 == 0 else "sombre"], 6000))
            o.append(filet(v, Q, .8, -q - 8.7, .80, "laiton" if i == 0 else "acier", 2500, 3 - Zv) if i < 5 else None)
            for s in (1, -1):
                P = v.onto(Q, [(s * m * 0, y1 - 3.8, 5.6)], (s, 0, 0), .9, 30)[0]
                o.append(H.blob(tuple(P), (1.0, 1.35, 1.35), "laiton", sub=2))
        an = np.arctan2(Xv, -(Yv - 3.6))
        for i, (z0, z1, ev, mat) in enumerate(((11, 21.5, .0, "sombre"), (17, 38, .30, "acier"))):       # cheville puis greve evasee
            Q = (D - 1.1 - i * .7 - np.clip(Zv - 28, 0, 20) * ev * i).astype(np.float32)
            zt = z1 + (5.5 * np.exp(-(an / .55) ** 2) - 2 if i else 0)
            zb = z0 + 2.4 * np.cos(an * 2)
            R = np.maximum(Zv - zt, zb - Zv)
            o.append(v.mesh(plate(Q, -.6, .8, B(v, R), .5).astype(np.float32), M[mat], 9000))
            o.append(filet(v, Q, .9, zt - .3 - Zv, 1.05 if i else .7, "laiton" if i else "acier", 3500))
            o.append(filet(v, Q, .8, zb + .3 - Zv, .75, "acier", 3000))
        for z in (22.5, 30):                                # sangles et rivets du mollet
            q = Zv - z
            Q = (D - 1.8 - np.clip(Zv - 28, 0, 20) * .30).astype(np.float32)
            o.append(plaque(v, Q, .5, 1.7, np.maximum(np.abs(q) - 1.7, 1.0 - np.abs(an)), "dleather", 3500, .4))
            for s in (1, -1):
                P = v.onto(Q, [(0, 3, z)], (s * .92, -.38, 0), 1.7)[0]
                o.append(H.blob(tuple(P), (1.7, 1.7, 1.7), "laiton", sub=2))
        o = [q for q in o if q]
        e = np.arange(8) * PI / 4                           # eperon a molette
        o.append(tu([(0, 11.5, 11), (0, 17, 12.5), (0, 22, 12)], [2.0, 1.5, 1.2], 10, "laiton", 12))
        for a in e:
            o.append(epine((0, 23.5, 12), (0, math.cos(a), math.sin(a)), 6.2, 1.2, "acier", (0, 0, 0)))
        return o
    A, Z = une(1, 3), une(-1, 8)
    tr(A, ((4, -14, -24), (0, 0, 62), 1.0))
    tr(Z, ((-9, 19, -20), (0, 0, 50), 1.0))
    o = tr(A + Z, ((-5, 0, 0), (0, 0, 0), 1.06))
    vue(53, 34, 13, 0)
    lumiere((1, .97, .93), 3.9, (1, .74, .48), 6, (.50, .72, 1), 8, (.105, .115, .145), dc=(-.35, -.50, .85))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.70, .55, .40), 41, 1.45)
    T.assombrit(np.exp(-((X + .02) / .9) ** 2 - ((Y + .68) / .13) ** 2) * .75)
    sujet(T, im, (1.9, 1.3, .7), (.9, 1.4, 2.3), 1.55, .8, 1.3)
    fini(T, "I33")


def i34():
    """Bottes lunaires : argent clair, haut croissant, lueur bleue."""
    base(nuit=((.030, .058, .170), dict(cloth=1, lo=.28, hi=2.6)))
    mk("silver", (.370, .400, .480), .30, .9, lo=.32, hi=1.8, edge=1.7, cool=.1, ao=8, scale=.08, cavity=.9, bump=.2)
    cuir("clair", (.300, .330, .420), lo=.34, hi=1.7)
    cuir("dleather", (.040, .050, .095), hi=2.6)
    mk("lune_", (.60, .82, 1.0), .5, lo=.55, hi=1.25, edge=.8, scale=.10, bump=1.0, bump_scale=.5, ao=6, cavity=.6, emis=.18, cool=0, cav_col=(.05, .14, .40))
    gemme("perle", (.03, .12, .42), (.25, .62, 1.0), (.90, .98, 1), 2.4)

    def une(m, seed):
        v, g = chausse(56, [9.8, 9.0, 6.8, 6.2], [(0, -7, 9.0), (0, -17, 6.2), (0, -27, 4.0), (0, -36, 4.6)], [6.2, 6.4, 5.4, 3.6, .6], -44, .95, .5, 4.0, 16)
        Xv, Yv, Zv = v.X * m, v.Y, v.Z
        an = np.arctan2(Xv, -(Yv - 3.4))
        pli = .8 * np.abs(np.sin(Zv * .50 + 1.4 * np.sin(an + seed))) * np.exp(-((Zv - 19) / 6) ** 2)
        F = (g.D + pli + bruit_v(v, 7, .4, seed)).astype(np.float32)
        zt = 52 + 9.0 * np.exp(-(an / .75) ** 2) - 3.0 * np.cos(an * 2) * 0
        G = (F - np.clip((Zv - 44) * .16, 0, 2.6)).astype(np.float32)
        cambre = np.maximum(.6 * 0 + (2.0 + 4.2 * sstep(-17, 0, Yv)) - Zv, 0)            # voute sous le pied
        o = [v.mesh(smax(G, B(v, np.maximum(1.2 + 3.4 * sstep(-20, -6, Yv) - Zv, Zv - zt)), .5).astype(np.float32), M["clair"], 18000)]
        o.append(v.mesh(smax((g.D - 1.2).astype(np.float32), B(v, np.maximum(np.maximum(Zv - 3.0 - 3.6 * sstep(-20, -4, Yv), .2 + 3.0 * sstep(-20, -4, Yv) - Zv), Yv - 12)), .4).astype(np.float32), M["dleather"], 4000))
        o.append(tu([(0, 7.2, 6.5), (0, 7.6, 3), (0, 7.6, .2)], [4.4, 3.2, 2.8], 18, "dleather", 12))      # talon
        o.append(plaque(v, G, .4, 1.8, np.maximum(Zv - zt - .3, zt - 9 - 5 * np.exp(-(an / .8) ** 2) - Zv), "nuit", 7000))
        o.append(filet(v, G, 1.7, zt - Zv, 1.05, "silver", 4500))
        o.append(filet(v, G, 1.6, zt - 9 - 5 * np.exp(-(an / .8) ** 2) - Zv, .70, "silver", 4000))
        R = np.maximum(np.abs(an) * 6.4 - np.interp(Zv, [14, 24, 42, 52], [1.6, 4.4, 6.4, 5.2]), np.maximum(15 - Zv, Zv - zt + 11))
        o.append(plaque(v, F, .6, 1.9, R, "silver", 7000))   # plaque de tibia et cou-de-pied
        o.append(filet(v, F, 1.8, R + .3, .55, "silver", 4000))
        q = Yv + 13 - (Zv - 8) * .5
        o.append(plaque(v, F, .5, 1.6, np.maximum(np.maximum(q - .035 * Xv ** 2, 3.4 - Zv), -9), "silver", 5000))
        o.append(filet(v, F, 1.5, q - .035 * Xv ** 2, .60, "silver", 2500, 3.6 - Zv))
        for z in (17.5, 22.0):
            o.append(plaque(v, F, .4, 1.5, np.abs(Zv - z - .25 * (Yv - 3)) - 1.0, "nuit", 3000, .3))
        P = v.onto(F, [(0, 1.5, 38)], (-m, -.12, 0), 2.0)[0]  # croissant d'argent sur le cote
        k = C5.croissant((0, 0, 0), 6.0, 2.0, "lune_", 1.6, 40)
        pose([k], (0, 0, 0), (0, 40, 0))
        pose([k], tuple(P), (0, 0, -90 * m))
        o.append(k)
        o.append(H.blob(tuple(P + (0, -.6, 1.2)), (2.0, 2.2, 2.2), "perle", sub=3))
        return o
    A, Z = une(1, 2), une(1, 6)
    tr(A, ((4, -12, -28), (0, 0, 68), 1.0))
    tr(Z, ((-15, 14, -25), (0, 0, 60), .98))
    o = tr(A + Z, ((0, 0, -2), (0, -3, 0), .93))
    c = C5.croissant((0, 0, 0), 37, 8.0, "lune_", .9, 90)
    bosse_(c, .7, 5)
    tr([c], ((0, 0, 0), (0, 62, 0), 1), ((3, 44, 3), (0, 0, 0), 1.12))
    vue(51, 32, 6)
    lumiere((.97, .98, 1), 3.4, (.35, .62, 1), 8, (.62, .85, 1), 8, (.085, .11, .185))
    im = photo(o + [c], 72)
    T = Toile()
    fond_objet(T, (.30, .46, 1), 42, 1.3)
    e = proj([(3, 44, 3)])[0]
    halo(T, e, .80, (.16, .42, 1.1), .60, 1.6)
    r = np.random.default_rng(3)
    for i in range(16):
        halo(T, r.uniform(-.95, .95, 2), r.uniform(.006, .013), (1.3, 1.8, 2.6), r.uniform(.4, 1.0), 1.4)
    sujet(T, im, (.8, 1.4, 2.7), (1.1, 1.8, 2.7), 1.35, .85, 1.1)
    fini(T, "I34")


def i35():
    """Arc du couchant : grand arc d'or et d'acajou, la corde brule d'un soleil bas."""
    base(ember=((1.0, .34, .04), dict(glow=1, hi=2.2)))
    mk("wood", (.150, .044, .026), .42, lo=.28, hi=2.6, edge=1.7, streak=(1, 1, .15), bump=.4, scale=.10, cavity=.9)
    mk("gold", (.540, .280, .072), .30, 1.0, lo=.24, hi=1.9, edge=1.6, cool=.1, ao=8, scale=.10, cavity=.9)
    cuir("leather", (.080, .034, .050), hi=2.6)
    gemme("soleil", (.35, .04, .0), (1, .36, .03), (1, .85, .45), 2.6)
    o = []
    ch = [(-3, 8), (-9, 22), (-8, 40), (4, 56), (20, 65), (30, 62), (33, 54)]
    for s in (1, -1):
        L, P, N, a, b = lame(ch, [4.0, 5.6, 6.4, 5.6, 4.0, 2.4, .1], [4.0, 4.6, 5.0, 4.4, 3.4, 2.2, .1], [4.0, 3.8, 3.0, 2.0, 1.4, .1], "wood", 70, False)
        q = [L]
        Q = P[3:66] - N[3:66] * (b[3:66, None] * .96)       # filet d'or sur le dos et sur le ventre
        q.append(tu(np.c_[0 * Q[:, 0], Q], np.linspace(1.5, .5, 63), 8, "gold"))
        Q = P[3:66] + N[3:66] * (a[3:66, None] * .96)
        q.append(tu(np.c_[0 * Q[:, 0], Q], np.linspace(1.3, .4, 63), 8, "gold"))
        for (u, l, w) in ((.16, 19, 3.6), (.34, 20, 3.4), (.52, 16, 2.9)):       # feuilles d'or qui s'ouvrent en rayons
            i = int(u * 69)
            T_ = (P[i + 1] - P[i]) / np.linalg.norm(P[i + 1] - P[i])
            c = P[i] - N[i] * b[i] * .5
            d = -N[i] * .72 + T_ * .70
            k, *_ = lame([tuple(c), tuple(c + d * l * .5 + T_ * .8), tuple(c + d * l + T_ * 3.0)], [w * .7, w, w * .7, .1], [w * .7, w * .9, w * .5, .1], [1.8, 1.2, .1], "gold", 20)
            q.append(k)
        for u, w in ((.05, 5.8), (.70, 4.6)):               # viroles
            i = int(u * 69)
            T_ = np.r_[0, (P[i + 1] - P[i]) / np.linalg.norm(P[i + 1] - P[i])]
            c = np.r_[0, P[i]]
            t = tu([c - T_ * 2.4, c - T_ * 1.4, c + T_ * 1.4, c + T_ * 2.4], [w * .92, w * 1.12, w * 1.12, w * .92], 20, "gold")
            V_ = getV(t)
            V_[:, 0] *= .85
            setV(t, V_)
            q.append(t)
        for x in (1, -1):                                   # flammes incrustees
            Q = P[12:46] + N[12:46] * (1.5 * np.sin(np.linspace(0, 9, 34)))[:, None]
            q.append(tu(np.c_[x * np.linspace(3.2, 2.2, 34), Q], np.linspace(.9, .3, 34), 6, "gold"))
        if s < 0:
            for k in q:
                setV(k, getV(k) * (1, 1, -1))
                k.data.flip_normals()
        o += q
    o.append(place(manche(-9, 9, 4.2, "leather", 60, 1.0, .14), (0, -2.6, 0)))
    for z in (-9.5, 9.5):
        o.append(place(bague(z, 5.4, 1.8, "gold"), (0, -2.8, 0)))
    o.append(tu([(0, -6, -7), (0, -12, 0), (0, -6, 7)], [1.6, 2.4, 1.6], 9, "gold", 16))
    for x in (1, -1):                                       # soleil a la poignee
        o.append(place(lathe([(.01, -1), (4.6, -.5), (3.8, 2.2), (.01, 3.0)], 8, M["soleil"], smooth=False), (x * 3.6, -2.6, 0), (0, x * 90, 0)))
    TR = (((0, -6, 0), (0, 0, -90), 1), ((0, 0, 0), (0, 0, 12), 1), ((-7, 0, 8), (0, 26, 0), .77))
    tr(o, *TR)
    vue(56, 32)
    lumiere((1, .92, .80), 3.4, (1, .62, .22), 6, (1, .46, .16), 8, (.125, .095, .115))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (1, .40, .14), 45, 1.2, (.30, -.10))
    T.C = T.C + (np.array((.10, .018, .07), np.float32) * sstep(-.1, 1.0, Y)[..., None]) * .55
    s0 = np.array((.36, -.14))                              # le soleil bas, a demi couche derriere des bandes de brume
    d = np.hypot(X - s0[0], Y - s0[1])
    st = np.clip(.5 + bruit(X * 1.2, Y * 9 + bruit(X * 2, Y * 2, 2, 5) * 1.2, 3, 6) * 1.4, 0, 1)
    m = sstep(.41, .385, d) * (1 - .92 * sstep(-.02, -.42, Y + .10) * sstep(.25, .75, st)) * sstep(-.56, -.30, Y)
    halo(T, s0, .62, (1.2, .34, .06), .55, 1.4)
    T.couvre(rampe(np.clip(.60 + (Y - s0[1]) * .45, 0, 1), [(0, (.45, .030, .02)), (.5, (.95, .16, .02)), (1, (1.25, .52, .10))]), m * .82)
    e0, e1, c = pt((0, 27, 63), *TR), pt((0, 27, -63), *TR), pt((0, 36, 0), *TR)
    sujet(T, im, (2.2, 1.2, .40), (2.6, 1.1, .30), 1.45, .85, 1.1)
    for a, b in ((e0, c), (c, e1)):                         # la corde
        D = distance(np.array([a, b]), .30)
        T.ajoute(np.exp(-D / .055) * .55, (1.3, .36, .05))
        T.ajoute(np.exp(-(D / .017) ** 2) * 1.5, (1.5, .62, .12))
        T.ajoute(np.exp(-(D / .0075) ** 2) * 2.0, (1.4, 1.1, .6))
    halo(T, c, .16, (2.2, .95, .20), .8, 1.2)
    halo(T, c, .05, (2.6, 2.0, 1.1), 1.0, 1.2)
    etincelles(T, 30, c, .75, FEU, 7, 20, 1.2, .005, .04, 1.9)
    fini(T, "I35")


def i36():
    """Masque de cendre : craquele, des braises couvent dans les fentes."""
    base(ember=((1.0, .26, .02), dict(glow=1, hi=2.3)))
    lave("cendre", (.250, .240, .238), (1, .20, .015), .050, .011, 7, .95, 0, 3.4, 1.2, .75)
    mk("nuit_", (.030, .012, .010), .95, edge=.2)
    v = Vol((-36, -34, -46), (36, 18, 46), .62)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    a = np.abs(Xv)
    g = v.new()
    g.add(ell((0, 4, 8), (27, 25, 30)))
    g.add(ell((0, 1, -16), (19.5, 21, 24)), 8)
    g.add(ell((0, -13, -33), (8.0, 7.5, 7)), 6)             # menton
    g.add(mir(limb([(4, -20.5, 11), (12, -21.0, 14.5), (22, -13, 19)], [3.0, 3.6, 2.6])), 3.5)      # arcades relevees
    g.add(limb([(0, -20, 12), (0, -25, 2), (0, -28.5, -7)], [2.6, 2.9, 3.9]), 3.5)                 # nez
    g.add(mir(ell((3.4, -24, -8), (2.4, 3.2, 2.4))), 2)
    g.add(mir(limb([(20, -9, -1), (14, -17.5, -6), (9.5, -18.5, -13)], [3.6, 4.2, 2.6])), 4)       # pommettes
    g.add(limb([(-9, -17.5, -19.5), (0, -21.6, -18.0), (9, -17.5, -19.5)], [1.4, 2.4, 1.4], 15), 2.0)       # levres
    g.add(limb([(-7.5, -17.0, -26), (0, -20.6, -26.6), (7.5, -17.0, -26)], [1.4, 2.4, 1.4], 15), 2.0)
    n = bruit_v(v, 8, 1.0, 5) + .8 * np.clip(bruit_v(v, 3.2, 1.0, 9, 4), 0, 1)
    D = (g.D + n).astype(np.float32)
    oe = np.maximum(((a - 11.5) + (Zv - 5.5) * .1) ** 2 / 7.2 ** 2 + ((Zv - 5.0 - (a - 11.5) * .30) / 3.9) ** 2 - 1, -1) * 3.4       # yeux en amande, obliques
    bo = np.maximum((Xv / 10.5) ** 2 + ((Zv + 22.8 + .012 * Xv ** 2) / 1.9) ** 2 - 1, -1) * 2.4
    nx = 27.5 - .6 * np.abs(np.sin(Zv * .4)) * 0
    casse = (Xv * .80 + Zv * .60) - 29.5 + bruit_v(v, 9, 9.0, 13, 4)          # un coin du front est tombe
    casse2 = (-Xv * .72 - Zv * .69) - 33.5 + bruit_v(v, 7, 7.0, 21, 4)
    R = np.maximum(np.maximum(-oe, -bo), np.maximum(np.maximum(casse, casse2), Yv - 6))
    o = [v.mesh(plate(D, -3.4, 0, B(v, R), .9).astype(np.float32), M["cendre"], 60000)]
    o.append(v.mesh(plate(D, -6.5, -4.6, B(v, Yv - 2), .5).astype(np.float32), M["nuit_"], 9000))
    for F_ in (casse, casse2):                              # les cassures rougeoient encore
        o.append(v.mesh(smax(bead((D + 1.7).astype(np.float32), B(v, F_ + .4), 1.15), B(v, np.maximum(np.maximum(-oe, -bo), Yv - 5)), .3).astype(np.float32), M["ember"], 6000))
    for pts in ([(-3, 36), (-6, 27), (-4, 20), (-8, 13)], [(-6, 27), (-14, 24), (-19, 26)], [(15, 1), (17, -7), (14, -14), (17, -22)], [(-12, 0.5), (-14, -8), (-12, -15), (-15, -24)], [(3, -28), (1, -34), (4, -40)], [(-4, 20), (3, 17), (6, 22), (12, 24)], [(14, -14), (8, -16)]):       # grandes fentes
        Q = v.onto(D, [(x, 0, z) for x, z in spline([(x, z, 0) for x, z in pts], 30)[:, :2] + np.random.default_rng(len(pts)).normal(size=(30, 2)) * .35], (0, -1, 0), -.25, 45)
        o.append(tu(Q, np.interp(np.linspace(0, 1, 30), [0, .2, .7, 1], [.5, 1.35, 1.0, .15]), 7, "ember"))
    g_ = np.random.default_rng(11)
    for i in range(13):                                     # eclats qui se detachent
        e = g_.uniform(0, 1)
        s = 6.5 * (1 - .7 * e) * g_.uniform(.7, 1.2)
        o.append(place(rock(300 + i, (s, s * .45, s * .8), 11, 3, .5, .85, .02, .05, M["cendre"]), (20 + 24 * e + g_.normal() * 3, -6 + g_.normal() * 4, 27 + 17 * e + g_.normal() * 6), tuple(g_.uniform(0, 360, 3))))
    TR = (((0, 6, 1), (0, 0, 0), 1.05), ((0, 0, 0), (4, 0, -24), 1), ((-3, 0, -1), (0, -5, 0), 1))
    tr(o, *TR)
    for x in (-11, 11):                                     # la braise couve derriere les yeux
        point(place_pts(np.array([(x, -12, 4)]), *TR)[0], (1, .25, .03), 5, 3)
    vue(50, 32, 2)
    lumiere((1, .95, .90), 3.0, (1, .34, .08), 8, (1, .58, .34), 6, (.115, .11, .12))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.80, .36, .20), 46, 1.25, (.15, .1))
    q = np.hypot((X - .62) / .60, (Y - .62) / .52)
    fumee(T, np.exp(-q ** 2) * .85, (.012, .010, .011), (.26, .19, .17), 7, 2.4, (-.7, .5), .8)
    sujet(T, im, (2.3, .85, .25), (2.0, 1.1, .7), 1.35, .8, 1.2)
    for x in (-11.2, 11.2):
        p = pt((x, -17, 5), *TR)
        halo(T, p, .085, (1.9, .42, .04), .85, 1.5)
        halo(T, p, .028, (2.6, 1.3, .3), .9, 1.3)
    etincelles(T, 46, (.36, .42), .80, FEU, 8, 45, .6, .006, .035, 2.2)
    fini(T, "I36")


def i37():
    """Couperet noir : lame brutale, fil ebreche, rune rouge sombre."""
    base(rune=((.85, .020, .018), dict(glow=1, hi=1.7)))
    acier("noir", (.042, .040, .050), .36, .34, 3.4, edge=2.6, ao=9, bump=.5, scale=.06)
    acier("fil", (.330, .330, .355), .28, .34, 1.8, bump=.5, bump_scale=1.4, streak=(.2, 1, 1))
    acier("fer", (.095, .095, .110), .42, .30, 2.6)
    cuir("leather", (.058, .018, .016), hi=2.5)
    v = Vol((-20, -7, 0), (40, 7, 88), .42)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    pts = [(-5, 6), (-10, 13), (-12.5, 34), (-12, 58), (-15, 74), (-4, 78), (14, 81), (33, 84), (35, 70), (34, 48), (30, 28), (23, 13), (10, 8)]
    d = poly(v, pts)
    x, z = Xv[:, 0, :] * np.ones_like(Zv[:, 0, :]), Zv[:, 0, :] * np.ones_like(Xv[:, 0, :])
    bord = np.interp(z, [8, 13, 28, 48, 70, 84], [10, 23, 30, 34, 35, 33])
    for zc, p, l, k in ((22, 3.4, 2.6, .3), (33, 6.8, 3.6, -.4), (41, 2.2, 1.6, .2), (52, 4.6, 2.8, .5), (63, 8.0, 4.2, -.3), (73, 2.8, 2.0, .3)):      # breches triangulaires
        bord = bord - p * np.clip(1 - np.abs(z - zc - k * (x - 30)) / l, 0, 1)
    bord = bord + .5 * bruit(x / 4, z / 4, 3, 5)
    q2 = (bord - x)[:, None, :].astype(np.float32)          # distance au tranchant
    trou = (4.2 - np.hypot(x + 3.5, z - 68.5))[:, None, :]
    n = bruit_v(v, 7, .7, 3, 4)
    e = np.minimum(np.minimum(3.3, np.maximum(-d, 0) * .9 + .5), .25 + np.maximum(q2, 0) * .24)
    e = np.minimum(e, 1.6 + np.maximum(-trou, 0) * .8)
    lim = 11.0 + 1.2 * np.sin(Zv * .3)
    D = np.maximum(np.maximum(np.maximum(d, -q2), trou), np.abs(Yv) - e + .25 * n)
    o = [v.mesh(np.maximum(D, lim - q2).astype(np.float32), M["noir"], 30000), v.mesh(np.maximum(D + .12, q2 - lim).astype(np.float32), M["fil"], 26000)]
    for y in (-1, 1):                                       # la rune : trois traits de coupe, un cercle brise
        for L, r in (([(4, 26), (6.5, 40), (4, 54)], 1.35), ([(6.4, 41), (13, 49), (15.5, 58)], 1.2), ([(6.2, 38), (-1.5, 46), (-4, 54)], 1.2), ([(5, 31), (12, 27), (15, 21)], 1.1), ([(5, 31), (-2, 28), (-4.5, 21)], 1.1)):
            P = spline([(a, y * 3.25, b) for a, b in L], 24)
            t = tu(P, np.interp(np.linspace(0, 1, 24), [0, .25, .7, 1], [.35, 1, .9, .1]) * r, 8, "rune")
            V_ = getV(t)
            V_[:, 1] = y * 3.0 + (V_[:, 1] - y * 3.25) * .5
            setV(t, V_)
            o.append(t)
    g = Vol((-14, -9, -4), (18, 9, 16), .45)                # talon forge
    g.add(box((1, 0, 6), (9.5, 5.2, 5.0), 1.6))
    g.add(limb([(-6, 0, 5), (-13, 0, 2)], [3.6, .6], 6), 2)
    g.add(limb([(8, 0, 5), (15, 0, 1)], [3.6, .6], 6), 2)
    o.append(g.mesh((g.D + bruit_v(g, 4, .7, 6)).astype(np.float32), M["fer"], 7000))
    for x_ in (-4, 6):
        for y in (1, -1):
            o.append(H.blob((x_, y * 5.2, 6), (1.9, 1.4, 1.9), "fil", sub=2))
    m = manche(-38, 2, 4.4, "leather", 110, .78, .16, 1.0)
    P = getV(m)
    P[:, 0] += 1 + .004 * (P[:, 2] + 18) ** 2 - 1.3
    setV(m, P)
    o.append(m)
    o.append(bague(-38, 5.2, 2.0, "fer"))
    e_ = np.linspace(0, 2 * PI, 40)
    o.append(tu(np.stack([1 + np.cos(e_) * 5.4, 0 * e_, -46 + np.sin(e_) * 5.4], 1), 2.0, 10, "fer"))
    o.append(tu([(2, -4.6, -34), (7, -5, -40), (6, -5, -49), (10, -4, -56)], [1.4, 1.6, 1.5, .4], 5, "leather", 20))
    TR = (((-6, 0, -20), (0, 0, 0), 1), ((0, 0, 0), (-10, 0, 14), 1), ((-1, 0, 2), (0, 34, 0), .80))
    tr(o, *TR)
    vue(54, 30)
    lumiere((1, .96, .92), 4.0, (1, .22, .16), 7, (.80, .84, 1), 8, (.135, .13, .145))
    im = photo(o, 64)
    T = Toile()
    fond_objet(T, (.62, .46, .44), 47, 1.55)
    sujet(T, im, (2.0, .60, .45), (1.4, 1.5, 1.9), 1.7, .85, 1.2)
    c = pt((5, -3, 40), *TR)
    halo(T, c, .26, (1.1, .035, .03), .42, 1.6)
    fini(T, "I37")


def i38():
    """Egide des veilleurs : grand ecu d'argent bleu, un oeil de lune au centre."""
    base(email=((.024, .070, .250), dict(rough=.28, lo=.30, hi=2.6, edge=1.2, bump=.15)))
    mk("silver", (.380, .410, .480), .27, 1.0, lo=.28, hi=1.9, edge=1.7, cool=.1, ao=8, scale=.10, cavity=.9)
    mk("gold", (.470, .290, .100), .32, 1.0, lo=.26, hi=2.0, edge=1.5, cool=.1, ao=8, scale=.10, cavity=.9)
    acier("sombre", (.060, .075, .125), .36, .32, 2.6)
    gemme("lune", (.02, .10, .42), (.22, .60, 1.0), (.90, .98, 1), 2.6, .09, .05, .45)
    v = Vol((-42, -14, -64), (42, 22, 64), .62)
    Xv, Yv, Zv = v.X, v.Y, v.Z
    demi = [(0, 60), (6, 50), (16, 46), (29, 52), (36, 45), (33, 30), (35, 12), (31, -8), (22, -30), (10, -48), (0, -62)]
    pts = [(x, z) for x, z in demi] + [(-x, z) for x, z in demi[-2:0:-1]]
    S_ = spline([(x, z, 0) for x, z in demi], 60)[:, :2]    # flancs legerement galbes
    S_[0, 0] = S_[-1, 0] = 0
    pts = np.r_[S_, S_[-2:0:-1] * (-1, 1)]
    R = poly(v, pts)
    s = Xv ** 2 / 95 + Zv ** 2 / 620 + np.abs(Xv) * .05
    C = (B(v, s - Yv) + bruit_v(v, 9, .5, 3)).astype(np.float32)
    o = [v.mesh(plate(C, -2.2, .6, B(v, R + 1), .5).astype(np.float32), M["email"], 26000)]
    a = np.abs(Xv)
    o.append(v.mesh(plate(C, -2.8, 3.0, B(v, np.maximum(R, -R - 5.4)), 1.5).astype(np.float32), M["silver"], 24000))
    o.append(v.mesh(bead(C - 2.6, B(v, R + 6.8), .85).astype(np.float32), M["gold"], 12000))
    o.append(v.mesh(bead(C - 3.0, B(v, R + 1.6), .9).astype(np.float32), M["silver"], 12000))
    ar = np.maximum(a - np.interp(np.abs(Zv - 4), [12, 24, 62], [4.6, 2.8, 1.0]), R + 6)       # arete centrale
    o.append(v.mesh(plate(C - np.clip(3.2 - a, 0, 3.2) * .7, 0, 1.8, B(v, ar), .8).astype(np.float32), M["silver"], 9000))
    for s_ in (1, -1):                                      # panneaux : deux ailes gravees de part et d'autre
        for z0, z1, x1 in ((44, 29, 24), (-15, -24, 20), (-27, -35, 14)):
            P = v.onto(C, [(s_ * x, 0, z) for x, z in spline([(3, z0 - 6, 0), (x1 * .5, z0 - 3, 0), (x1, z1 + 9, 0)], 18)[:, :2]], (0, -1, 0), .9)
            o.append(tu(P, np.interp(np.linspace(0, 1, 18), [0, .3, .8, 1], [1.7, 1.5, 1.0, .1]), 7, "silver"))
        for z in (38, 14, -18, -40):                        # rivets du bord
            x = float(np.interp(z, S_[::-1, 1], S_[::-1, 0])) - 3.0
            P = v.onto(C, [(s_ * x, 0, z)], (0, -1, 0), 3.0)[0]
            o.append(H.blob(tuple(P), (1.9, 1.4, 1.9), "gold", sub=2))
    # l'oeil : paupieres d'argent, orbite sombre, iris de lune en croissant
    zc = 5.0
    al = np.maximum(np.hypot(Xv, Zv - zc + 17) - 31.5, np.hypot(Xv, Zv - zc - 17) - 31.5)
    o.append(v.mesh(plate(C, .2, 2.6, B(v, al), .6).astype(np.float32), M["sombre"], 9000))
    o.append(v.mesh(plate(C, .4, 5.2, B(v, np.maximum(al - 3.4, -al)), 1.4).astype(np.float32), M["silver"], 14000))
    c = v.onto(C, [(0, 0, zc)], (0, -1, 0), 3.4)[0]
    o.append(H.blob(tuple(c), (11.0, 5.0, 11.0), "lune", sub=5))
    o.append(place(lathe([(10.6, -2), (12.6, 0), (12.0, 2.2), (10.0, 2.8)], 48, M["gold"], cap=False), tuple(c), (90, 0, 0)))
    k = C5.croissant((0, 0, 0), 6.0, 2.7, "silver", 1.2, 50)
    pose([k], (0, 0, 0), (0, 58, 0))
    o.append(pose([k], tuple(c + (0, -4.6, 0)))[0])
    for i, (e, l) in enumerate(((-52, 11), (-30, 14), (-10, 17), (10, 17), (30, 14), (52, 11))):       # cils : rayons d'argent
        e = math.radians(e)
        p = np.array((math.sin(e) * 25, zc - 6 + math.cos(e) * 22.5))
        q = p + np.array((math.sin(e * .9), math.cos(e * .9))) * l
        P = v.onto(C, [(p[0], 0, p[1]), ((p[0] + q[0]) / 2, 0, (p[1] + q[1]) / 2), (q[0], 0, q[1])], (0, -1, 0), 2.0)
        o.append(tu(P, [1.9, 2.0, .1], 5, "silver", 9, False))
    P = v.onto(C, [(0, 0, 50)], (0, -1, 0), 3.6)[0]
    o.append(H.blob(tuple(P), (3.0, 2.4, 4.0), "lune", sub=3))
    P = v.onto(C, [(0, 0, -44)], (0, -1, 0), 3.0)[0]
    o.append(H.blob(tuple(P), (2.2, 1.8, 3.2), "lune", sub=3))
    TR = (((0, 0, 0), (0, -5, 0), .86), ((1, 0, 0), (3, 0, 24), 1))
    tr(o, *TR)
    vue(56, 32)
    lumiere((.98, .98, 1), 3.5, (.34, .60, 1), 8, (.75, .88, 1), 8, (.10, .125, .195))
    im = photo(o, 72)
    T = Toile()
    fond_objet(T, (.32, .56, 1), 48, 1.35)
    e = pt(tuple(c + (0, -4, 0)), *TR)
    rayons(T, e, (.35, .75, 1.5), .55, 4, 5, 1.0)
    sujet(T, im, (.8, 1.4, 2.6), (1.3, 1.8, 2.5), 1.45, .8, 1.1)
    halo(T, e, .30, (.30, .80, 1.8), .55, 1.5)
    halo(T, e + (-.03, .045), .035, (2.2, 2.6, 3.0), .9, 1.1)
    fini(T, "I38")


# ================================================================== Planches et lancement
ICONES = {k.upper(): f for k, f in list(globals().items()) if len(k) == 3 and k[0] == "i" and k[1:].isdigit() and int(k[1:]) >= 15 and callable(f)}
LOTS = {"lot0": range(15, 18), "lot1": range(18, 21), "lot2": range(21, 24), "lot3": range(24, 27), "lot4": range(27, 30), "lot5": range(30, 33), "lot6": range(33, 36), "lot7": range(36, 39)}
PLANCHES = {"planche": range(15, 39), "p0": range(15, 21), "p1": range(21, 27), "p2": range(27, 33), "p3": range(33, 39), "bottes": (3, 30, 31, 32, 33, 34)}


def planche_(quoi):
    reset()
    N = ["I%d" % i for i in PLANCHES[quoi]]
    bande_(N, "objets_" + quoi, 6 if len(N) > 6 else 3)
    log("planche", quoi)


if __name__ == "__main__":
    for quoi in sys.argv[sys.argv.index("--") + 1:]:
        if quoi in PLANCHES:
            planche_(quoi)
            continue
        for n in (["I%d" % i for i in LOTS[quoi]] if quoi in LOTS else [quoi]):
            try:
                ICONES[n]()
            except Exception:
                import traceback
                traceback.print_exc()
                log("Error", n)
    log("FINI")
