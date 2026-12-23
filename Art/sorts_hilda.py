"""Les cinq icones de sorts de Hilda (256 x 256), dans la peinture de icones.py.

P Morsure du froid   0 Grande volee   1 Fend-genou   2 Crochet   3 Verdict du Nord
Lancer : pool.ps1 -Max 2 'sorts_hilda:P 0 1 2 3'   puis   'sorts_hilda:planche'
Les outils du debut servent aussi a sorts_itzel, sorts_ossian et sorts_ormond.
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import h_hilda as HH
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y

I.vecu = sys.modules["vecu"]             # blib a une fonction du meme nom
TAU_ = 2 * PI
A3 = lambda *a: np.array(a, float)
GIVRE_ = [(0, (.004, .03, .09)), (.28, (.03, .17, .48)), (.58, (.17, .72, 1.55)), (.84, (.80, 1.7, 2.35)), (1, (2.0, 2.7, 2.95))]
SANG_ = [(0, (.030, .001, .003)), (.25, (.22, .005, .012)), (.55, (.95, .030, .045)), (.82, (1.9, .28, .22)), (1, (2.9, 1.5, 1.2))]
FOND_H = ((.004, .009, .020), (.018, .052, .105), (.07, .34, .70))


# ------------------------------------------------------------------ Outils communs
def au_plan(L):
    """Arme (epaisseur, largeur, longueur) -> image (longueur en X, epaisseur en Y, largeur en Z)."""
    for q in L:
        P = getV(q)
        setV(q, np.stack([P[:, 2], P[:, 0], P[:, 1]], 1))
    return L


def autour(L, c, r=(0, 0, 0), s=1.0, loc=(0, 0, 0)):
    """Ramene le point c a l'origine, tourne, agrandit, deplace."""
    R = rot(*r).T
    for q in L:
        setV(q, (getV(q) - np.asarray(c, float)) * s @ R + np.asarray(loc, float))
    return L


def montre_seule(L):
    """Cache tout ce qui n'est pas dans L (les fabriques laissent parfois des essais dans la scene)."""
    k = set(q.name for q in L)
    for q in list(bpy.context.scene.objects):
        if q.type == "MESH" and q.name not in k:
            bpy.data.objects.remove(q)
    return L


def aiguilles(n, c, d, L, r, ouv, seed, mat="gel_i", etale=0.0, seg=5):
    """Bouquet de cristaux."""
    g = np.random.default_rng(seed)
    out = []
    d = A3(*d) / np.linalg.norm(d)
    for i in range(n):
        u = d + g.normal(size=3) * ouv
        u /= np.linalg.norm(u)
        l = L * g.uniform(.45, 1.1)
        p = A3(*c) + g.normal(size=3) * etale
        w = r * g.uniform(.6, 1.15)
        out.append(tu([p - u * l * .12, p + u * l * .25, p + u * l * .72, p + u * l], [w * .7, w, w * .72, .05], seg, mat, None, False))
    return out


def planche(noms, titre):
    reset()
    I.bande_(noms, titre, 5)


def lancer(SORTS, n, titre):
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        if nom == "planche":
            planche(["p%d_%s" % (n, q) for q in "P0123"], titre)
            continue
        try:
            SORTS[nom]()
        except Exception:
            import traceback
            traceback.print_exc()
            log("Error", nom)
    log("FINI")


def silhouette(L, mat, k=2.6, pas=.7, faces=40000, boite=((-60, -26, -60), (60, 26, 60)), brode=None):
    """Petit corps d'un seul tenant : L = [(points, rayons)] ou [(centre, rayons)]."""
    v = Vol(*boite, pas)
    for p, r in L:
        v.add(limb(p, r, 6 * (len(p) - 1) + 1) if isinstance(p, list) else ell(p, r), k)
    if brode:
        brode(v)
    return v.mesh(v.D.astype(np.float32), M[mat], faces)


# ------------------------------------------------------------------ Hilda
def depart():
    base()
    HH.matieres_hilda()
    gemme("gel_i", (.02, .11, .30), (.20, .62, .95), (.88, .98, 1), 1.5, .06, .10, .7)
    gemme("sang_i", (.22, .002, .008), (1.0, .035, .045), (1, .55, .45), 1.6, .06, .10, .6)
    gemme("sang_f", (.10, .001, .004), (.62, .012, .020), (1, .16, .12), .9, .06, .12, .7)
    mk("fer_i", (.075, .085, .115), .36, .9, lo=.4, hi=2.4, edge=2.4, scale=.05, ao=10, bump=.20, bump_scale=.35, cavity=.95)
    roche("roc_i", (.085, .098, .125))


def lumiere_froide(k=1.0):
    lumiere((.92, .97, 1), 2.8 * k, (.25, .62, 1), 9, (.55, .85, 1), 9, (.085, .11, .17))


def p():
    """Morsure du froid : cinq entailles givrees dans une plaque de fer, le sang gele au bord."""
    depart()
    mk("sang_p", (.110, .001, .004), .45, .0, lo=.35, hi=1.4, edge=1.0, scale=.08, ao=12, bump=.25, cavity=.95)
    v = Vol((-60, -14, -60), (60, 14, 60), .75)
    q = np.hypot(v.X, v.Z)
    dome = 8 * np.clip(1 - (q / 78) ** 2, 0, 1)
    D = np.maximum(np.abs(v.Y + dome * .6) - 5.0, v.full(box((0, 0, 0), (54, 40, 54), 9)))
    P = np.stack(np.broadcast_arrays(v.X, v.Y, v.Z), -1).reshape(-1, 3)
    v.D = (np.broadcast_to(D, v.n) + .8 * fbm(P * .055, 3, 5).reshape(v.n)).astype(np.float32).copy()
    C = [((-34, 34), (-46, -8), 4.4), ((-13, 43), (-33, -24), 5.6), ((9, 45), (-14, -38), 6.6), ((31, 40), (9, -41), 5.6), ((47, 24), (31, -34), 4.4)]
    lu, o2 = [], []
    for i, (a, b, w) in enumerate(C):
        m = ((a[0] + b[0]) / 2 + 3.0, (a[1] + b[1]) / 2 + 1.0)
        L = [(a[0], -9, a[1]), (m[0], -8, m[1]), (b[0], -9, b[1])]
        v.sub(limb(L, [.8, w * 1.10, .5], 26, ((0, 1, 0), 2.6)), .5)
        lu.append(tu([(x, 7.5, z) for x, _, z in L], [.8, w * 1.5, .5], 8, "sang_p", 26))
        lu += [tu([(x + dx * w, 1.0 + 2 * abs(dx), z) for x, _, z in L], [.05, .55, .05], 5, "sang_i", 26) for dx in (-.35, .15, .5)]      # filets clairs au fond
        g = np.random.default_rng(i)
        for t in np.linspace(.06, .94, 11):                                       # givre le long des levres
            for s in (1, -1):
                x, z = np.interp(t, [0, .5, 1], [a[0], m[0], b[0]]), np.interp(t, [0, .5, 1], [a[1], m[1], b[1]])
                r_ = w * math.sin(PI * min(.97, max(.05, t))) + .4
                n_ = A3(b[1] - a[1], 0, -(b[0] - a[0])) / math.hypot(b[0] - a[0], b[1] - a[1]) * -s
                o2 += aiguilles(1, A3(x, -6.6 - dome.max() * .25, z) + n_ * r_, n_ * .9 + A3(g.normal() * .3, -.55, g.normal() * .3), g.uniform(4, 8.5) * (w / 5.6), 1.25, .10, i * 40 + int(t * 99) + (s > 0), seg=5)
        for t, l in ((.62, 7), (.86, 10)):                                         # gouttes prises en coulant
            x, z = np.interp(t, [0, .5, 1], [a[0], m[0], b[0]]), np.interp(t, [0, .5, 1], [a[1], m[1], b[1]])
            o2.append(tu([(x, -8, z), (x - .3, -10.5, z - l * .5), (x, -10.5, z - l), (x, -10.0, z - l - 1.5)], [1.0, 1.0, 2.3, .4], 9, "sang_i", 14))
    o = [v.mesh(v.D, M["fer_i"], 90000)] + lu + o2
    for x, z in ((-46, 46), (46, 46), (-46, -46), (46, -46)):
        o.append(H.blob((x, -9, z), (4.0, 3.0, 4.0), "ferc", sub=3))
    pose(o, (0, 0, 0), (4, 0, -9))
    vue(55, 34)
    lumiere_froide()
    im = photo(montre_seule(o))
    T = Toile()
    fond(T, *FOND_H, (0, 0), 1.1, .9, 3)
    sujet(T, im, (.8, 1.9, 3.0), (1.3, 2.3, 3.0), 1.10, .7, 1.25)
    R_ = rot(4, 0, -9).T
    for i, (a, b, w) in enumerate(C):
        m = ((a[0] + b[0]) / 2 + 3.0, (a[1] + b[1]) / 2 + 1.0)
        Q = [tuple(q_) for q_ in proj(np.array([(a[0], -9, a[1]), (m[0], -9, m[1]), (b[0], -9, b[1])]) @ R_)]
        k, _, _ = trait(Q, [.006, w * .017, .004], 24)
        r_, _, _ = trait(Q, [.008, w * .026, .006], 24)                            # chair rouge sombre au fond des entailles
        r_ = np.clip(flou(np.clip(r_ * 1.6, 0, 1), 1), 0, 1)[..., None]
        T.C = T.C * (1 - r_ * (1 - np.array((1.15, .13, .17), np.float32)))
        T.ajoute(flou(np.clip(k, 0, 1), 9) * .30, (1.4, .05, .06))
        T.ajoute(flou(np.clip(k + .5, 0, 1) * (k > -.5), 5) * .16, (.3, .9, 1.7))
    halo(T, (0, .1), .8, (.10, .40, .80), .35)
    etincelles(T, 46, (0, 0), 1.2, GIVRE_, 5, 110, .9, .0055, .04, 2.0)
    fini(T, "p22_P")


def la_hache(k=1.0):
    return au_plan(HH.hache_givre())


def a0():
    """Grande volee : la hache tourne, un anneau de glace l'accompagne."""
    depart()
    o = autour(montre_seule(la_hache()), (66, 0, 12), (0, 0, 0), .64)
    autour(o, (0, 0, 0), (0, -52, 0), 1.0, (4, 0, 4))
    vue(54, 32)
    lumiere_froide()
    im = photo(o)
    T = Toile()
    fond(T, *FOND_H, (0, 0), 1.25, .95, 6, "spirale", 1.7)
    arc(T, (0, -.03), .93, 420, 190, .34, (.40, .85, 1.0), .86, 12, 5, .95, 1.1, .9)
    arc(T, (0, -.03), .97, 230, 20, .26, (.40, .85, 1.0), .86, 12, 8, .9, 1.0, .85)
    arc(T, (0, -.03), .70, 380, 170, .12, (.55, .90, 1.0), .86, 12, 2, .55, .8, .55)
    sujet(T, im, (.8, 1.9, 3.0), (1.3, 2.3, 3.0), 1.12, .9, 1.2)
    arc(T, (0, -.03), .97, 60, -40, .16, (.45, .90, 1.0), .86, 12, 3, 1.0, 1.0, .9)
    g = np.random.default_rng(7)
    L = []
    for i in range(20):                                                            # eclats de glace arraches par la lame
        a = g.uniform(0, TAU_)
        p_ = A3(math.cos(a), math.sin(a) * .86) * g.uniform(.80, 1.02)
        u = A3(math.sin(a), -math.cos(a) * .86)
        k, _, _ = trait([p_, p_ + u * g.uniform(.05, .13)], [g.uniform(.010, .022), .002], 3)
        T.couvre(rampe(np.clip(k, 0, 1) ** .5, GIVRE_), sstep(0, .15, k))
    etincelles(T, 60, (0, 0), 1.25, GIVRE_, 5, None, .5, .006, .06, 2.2, .55)
    fini(T, "p22_0")


def a1():
    """Fend-genou : la lame de glace mord une jambiere, le pied est deja pris dans la glace."""
    depart()
    mk("cuir_i", (.120, .062, .040), .6, lo=.45, hi=2.0, edge=1.6, scale=.07, ao=8, bump=.2)
    J = silhouette([([(16, 0, 62), (13, 0, 40), (8, 0, 17), (4, 0, 6)], [17, 16, 11.5, 10.5]), ([(4, 0, 6), (9, 0, -10), (12, 0, -30), (12, 0, -42)], [10.5, 11.5, 8.6, 7.6]), ([(12, 0, -42), (0, 0, -49), (-13, 0, -52)], [8.4, 7.4, 5.0])], "cuir_i", 3.0, boite=((-40, -24, -62), (42, 24, 72)))
    v = Vol((-34, -26, -58), (40, 26, 34), .65)
    w = v.new()
    w.add(limb([(4, 0, 4), (9, 0, -10), (12, 0, -30), (12, 0, -41)], [14.0, 15.2, 12.2, 11.2], 24))
    w.add(limb([(-9, 0, 2), (-3, 0, -14), (1.5, 0, -30), (2, 0, -40)], [1.6, 2.2, 1.8, 1.0], 24), 2.0)
    gr = np.maximum(np.maximum(w.D, v.X - 12 - .10 * v.Z), np.maximum(v.Z + 2 + .25 * v.X, -41 - v.Z))
    gen = np.maximum(v.full(ell((-1, 0, 8), (14.5, 16.5, 14.5))), v.X - 9)
    G = [v.mesh(np.broadcast_to(gr, v.n).astype(np.float32).copy(), M["ferc"], 26000), v.mesh(np.broadcast_to(gen, v.n).astype(np.float32).copy(), M["ferc"], 16000)]
    for z in (-12, -24, -36):
        a = np.linspace(-2.2, 2.2, 21)
        x0, r_ = np.interp(z, [-41, -10], [12, 9]), np.interp(z, [-41, -30, -10], [11.8, 12.8, 15.8])
        G.append(tu(np.stack([x0 - np.cos(a) * r_, np.sin(a) * r_, 0 * a + z + 1.2 * np.cos(a)], 1), 1.3, 8, "fer_i"))
    glace = aiguilles(15, (2, -3, -52), (-.25, -.35, 1), 26, 5.2, .55, 4, etale=8.0) + aiguilles(9, (18, 2, -52), (.7, -.2, .9), 22, 4.6, .45, 9, etale=5.0) + aiguilles(7, (-18, -6, -53), (-.9, -.2, .7), 17, 4.0, .40, 2, etale=4.0)
    sol_ = [place(rock(70 + i, (s, s * .8, s * .34), 13, 3, .5, .9, .03, .04, M["roc_i"]), (x, y, z), (0, 0, i * 50)) for i, (x, y, z, s) in enumerate(((0, 6, -68, 130), (-40, -10, -58, 24), (40, -8, -58, 26)))]
    jambe = [J] + G + glace + sol_
    h_ = [q for q in la_hache()]
    autour(h_, (82, 0, 33), (0, 0, 0), .80)                                       # centre sur le tranchant
    for q in h_:
        P_ = getV(q)
        setV(q, np.stack([P_[:, 2], P_[:, 1], -P_[:, 0]], 1))                       # tranchant vers +X
    autour(h_, (0, 0, 0), (0, -20, 0), 1.0, (-9, -13, 9))
    vue(56, 34, 4, 0, (2, 0, 2))
    lumiere_froide()
    im = photo(montre_seule(jambe + h_))
    T = Toile()
    fond(T, *FOND_H, (-.1, .1), 1.15, .9, 8, (12,))
    c = proj([(-5, -14, 9)])[0]
    arc(T, (.05, -.55), 1.05, 165, 78, .24, (.42, .86, 1.0), .9, 0, 4, .8, 1.0, .75)
    sujet(T, im, (.8, 1.9, 3.0), (1.3, 2.3, 3.0), 1.12, .8, 1.2)
    halo(T, c, .30, (.7, 1.6, 2.4), .65, 1.6)
    halo(T, c, .09, (2.6, 2.9, 3), 1.2, 1.5)
    g = np.random.default_rng(3)
    for i in range(11):                                                            # choc
        a = math.radians(-70 + i * 14 + g.uniform(-5, 5))
        u = A3(math.cos(a), math.sin(a))
        k, _, _ = trait([c + u * .06, c + u * g.uniform(.28, .62)], [.020, .001], 3)
        T.ajoute(np.clip(k, 0, 1) ** .7 * .9, (.9, 1.9, 2.7))
    etincelles(T, 50, c, 1.0, GIVRE_, 5, None, .5, .006, .08, 2.4, .1)
    fini(T, "p22_1")


def a2():
    """Crochet : le croc de fer au dos de la hache ramene un guerrier."""
    depart()
    mk("cape_i", (.200, .030, .036), .7, lo=.4, hi=1.9, edge=1.2, scale=.06, ao=9)
    mk("proie", (.085, .062, .060), .6, lo=.4, hi=2.2, edge=1.8, scale=.06, ao=10, bump=.25)
    E = [([(10, 0, 13), (4, 0, 2), (-1, 0, -8)], [9.5, 8.0, 7.4]), ((15, 0, 25), (6.6, 6.6, 7.8)), ([(11, 0, 15), (14, 0, 22)], [4.0, 3.6]),
         ([(12, -9, 15), (25, -12, 20), (38, -12, 28)], [4.8, 4.0, 2.8]), ([(12, 9, 15), (22, 13, 25), (31, 13, 37)], [4.8, 4.0, 2.8]),
         ([(-2, -5, -9), (10, -8, -20), (22, -8, -27), (28, -8, -24)], [6.6, 5.4, 4.0, 2.4]), ([(-2, 5, -9), (6, 8, -24), (17, 8, -37), (24, 8, -36)], [6.6, 5.4, 4.0, 2.4])]
    e = [silhouette(E, "proie", 2.2, .6, 40000, ((-20, -24, -48), (48, 24, 42)))]
    c_ = Vol((4, -10, 14), (28, 10, 40), .4)                                      # casque a fente
    cas = np.maximum(np.minimum(c_.full(ell((15, 0, 25.5), (8.4, 8.2, 9.2))), c_.full(limb([(8.5, 0, 33.5), (15, 0, 36), (21.5, 0, 32)], [1.0, 1.7, 1.0], 14))), -np.maximum(np.abs(c_.Z - 25.5 + .35 * (c_.X - 15)) - 1.15, 17.0 - c_.X))
    e.append(c_.mesh(cas.astype(np.float32), M["ferc"], 14000))
    e.append(H.blob((22.0, 0, 23.0), (1.6, 5.0, 2.6), "sang_f", sub=3))
    e += [tu([(9 - i * .4, y, 35 - i), (2 + 4 * i, y * 1.6, 41 - i), (16 + 7 * i, y * 2.2, 44 - 2 * i), (30 + 6 * i, y * 2.6, 40 - 3 * i)], [1.2, 2.2, 1.7, .1], 7, "sang_f", 18) for i, y in ((0, 0), (1, -1.2), (2, 1.2))]
    for y in (-9.5, 9.5):
        e.append(H.blob((11.5, y, 16.5), (6.6, 5.0, 6.2), "ferc", sub=4))
        e.append(tu([(5.2, y, 14.5), (11.5, y * 1.32, 12.6), (17.8, y, 14.5)], [.5, 1.0, .5], 7, "fer_i", 14))
    for p0, p1 in (((29, -12, 23), (35, -12, 27)), ((25, 13, 29), (30, 13, 36)), ((15, -8, -23), (22, -8, -27)), ((10, 8, -29), (17, 8, -37))):      # canons de bras et bottes
        e.append(tu([p0, p1], [4.7, 4.0], 10, "ferc"))
    e.append(tu([(-7.5, 0, -6), (-1, -8.0, -8), (5.5, 0, -10)], [1.4, 1.6, 1.4], 8, "cuirh", 16))
    u, w_ = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 20))
    V = np.stack([4 + 50 * w_ + 3 * np.sin(u * 3), 3 + u * (8 + 5 * w_), 16 - 2 * w_ + 5.5 * np.sin(w_ * 6 + u * 1.4) * w_ + 10 * w_ * w_], 2)
    k_ = mesh("cape", V.reshape(-1, 3), [(a * 9 + b, a * 9 + b + 1, a * 9 + b + 10, a * 9 + b + 9) for a in range(19) for b in range(8)], M["cape_i"])
    apply_mod(k_, "SOLIDIFY", thickness=.8)
    e.append(k_)
    pose(e, (11, 6, 0), (0, 8, 0), 1.04)
    h_ = la_hache()
    autour(h_, (82, 0, -12), (0, 0, 0), 1.30)
    for q in h_:                                                                  # croc (−Z) vers +X
        P_ = getV(q)
        setV(q, np.stack([-P_[:, 2], P_[:, 1], P_[:, 0]], 1))
    autour(h_, (0, 0, 0), (0, 12, 0), 1.0, (-16, -8, 4))
    vue(56, 34, 0, 0, (2, 0, 0))
    lumiere_froide()
    im = photo(montre_seule(e + h_))
    T = Toile()
    fond(T, *FOND_H, (-.3, 0), 1.15, .95, 11, (4,))
    for i, (y, x0, x1, w) in enumerate(((.55, .98, .05, .026), (.30, 1.05, .30, .034), (.05, 1.05, .45, .030), (-.22, 1.02, .40, .034), (-.50, 1.0, .20, .026), (.78, .95, .30, .016), (-.76, .9, .10, .018))):
        q, t, _ = trait([(x0, y), ((x0 + x1) / 2, y - .02), (x1, y)], [w * .3, w, .002], 14)
        T.couvre(rampe(np.clip(q, 0, 1) * (1 - .5 * t), GIVRE_), sstep(0, .3, q) * .75)
        T.ajoute(flou(np.clip(q, 0, 1), 8) * .4, (.15, .6, 1.3))
    sujet(T, im, (.8, 1.9, 3.0), (2.4, .50, .45), 1.15, .9, 1.2)
    arc(T, (.15, .0), .80, -60, -250, .16, (.42, .86, 1.0), .8, 0, 4, .75, 1.0, .65)
    etincelles(T, 44, (.2, 0), 1.2, GIVRE_, 5, 0, .5, .0055, .10, 2.0)
    fini(T, "p22_2")


def a3():
    """Verdict du Nord : la hache tombe droit, l'aurore derriere, le sol eclate."""
    depart()
    o = la_hache()
    autour(o, (80, 0, 34), (0, 0, 0), .92)
    for q in o:
        P_ = getV(q)
        setV(q, np.stack([P_[:, 0], P_[:, 1], -P_[:, 2]], 1))                        # tranchant vers le bas
    autour(o, (0, 0, 0), (0, 13, 0), 1.0, (0, -6, -24))
    g = np.random.default_rng(5)
    s_ = [place(rock(30 + i, (s, s * .9, s * .8), 13, 3, .5, .9, .03, .04, M["roc_i"]), (x, y, z), tuple(g.uniform(0, 360, 3))) for i, (x, y, z, s) in enumerate(((-34, 0, -52, 34), (34, 2, -52, 36), (-13, -8, -57, 24), (14, -8, -57, 26), (-54, 4, -46, 28), (56, 4, -46, 28), (0, 14, -58, 60)))]
    s_ += aiguilles(8, (-20, -4, -46), (-.75, -.2, 1), 34, 5.0, .22, 5, etale=5) + aiguilles(8, (22, -4, -46), (.75, -.2, 1), 34, 5.0, .22, 6, etale=5)
    vue(56, 34, 3, 0, (0, 0, 2))
    lumiere_froide(1.05)
    im = photo(montre_seule(o + s_))
    T = Toile()
    fond(T, (.003, .008, .020), (.012, .045, .085), (.06, .42, .55), (0, .2), 1.1, 1.0, 14, (90,))
    y0 = .15 + .22 * np.sin(X * 3.1 + .6) + .10 * bruit(X * 2.2, 0 * Y, 3, 4)           # aurore : rideaux verts et bleus
    r_ = np.clip(.5 + bruit(X * 9 + bruit(X * 2, Y * .6, 2, 3) * 1.5, Y * .5, 3, 6) * 1.5, 0, 1)
    a = np.where(Y > y0, np.exp(-(Y - y0) / .55), np.exp(-((Y - y0) / .06) ** 2)) * (.25 + r_ ** 1.6)
    T.ajoute(a * .55, (.10, 1.05, .75))
    T.ajoute(a * np.clip((Y - y0) / .7, 0, 1) * .9, (.18, .35, 1.4))
    c = proj([(0, -8, -30)])[0]
    for x, w in ((-.30, .030), (-.12, .05), (.16, .05), (.36, .030), (-.52, .018), (.56, .018)):     # l'air fendu au-dessus
        q, t, _ = trait([(x * 1.0 + .14, 1.05), (x * .8, .1)], [w, .003], 10)
        T.ajoute(np.clip(q, 0, 1) * .55, (.5, 1.3, 2.2))
    sujet(T, im, (.7, 2.2, 2.4), (1.0, 2.0, 3.0), 1.12, .9, 1.2)
    halo(T, c, .42, (.45, 1.5, 2.4), .75, 1.6, .55)
    halo(T, c, .13, (2.6, 2.9, 3), 1.0, 1.5, .5)
    anneau(T, c, .62, .07, (.4, .85, 1.0), .24, 1.1, 3)
    for i in range(13):
        q = math.radians(g.uniform(15, 165))
        u = A3(math.cos(q), math.sin(q) * .75)
        k, _, _ = trait([c + u * .10, c + u * g.uniform(.35, .80)], [.022, .001], 3)
        T.ajoute(np.clip(k, 0, 1) ** .7 * .75, (.9, 1.9, 2.7))
    etincelles(T, 60, c, 1.2, GIVRE_, 5, 90, .7, .006, .08, 2.4, .1)
    fini(T, "p22_3", expo=.82)


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lancer(SORTS, 22, "sorts_p22")
