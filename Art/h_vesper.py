"""Vesper, l'Ombre de Minuit : chauve-souris humanoide, vedette des theatres de Noctaine (voir CONCEPTS.md).

Lancer : blender -b --factory-startup -P Art/h_vesper.py -- croquis4 | champion4
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *

brancher(sys.modules[__name__])

NOIR, PRUNE, CENDRE, LILAS = A3(.040, .026, .042), A3(.105, .062, .098), A3(.330, .270, .340), A3(.660, .590, .660)


def oreille(s, L=34.0, w=9.4):
    """Immense oreille en cornet, bord dechire a gauche."""
    B_, d, h = E0 + (s * 5.0, 3.0, 7.0), unit(A3(s * .56, .10, .83)), unit(A3(s * .30, -.94, .10))
    h = unit(h - d * (h @ d))
    e = np.cross(d, h) * s                                                      # vers l'exterieur

    def f(u, v):
        x = u * 2 - 1
        W = w * np.interp(v, [0, .10, .30, .55, .78, .92, 1], [.62, .86, 1.0, .92, .60, .28, .02])
        if s > 0:
            W = W * (1 - .42 * np.exp(-((v - .60) / .035) ** 2) * (x > .3) - .25 * np.exp(-((v - .74) / .02) ** 2) * (x > .3))
        p = B_ + d * (L * v)[..., None] + e * (x * W + 5.0 * v ** 2.2)[..., None] - h * (W * .62 * (1 - x * x) * (1 - .35 * v) - .28 * np.sin(v * 34) * (1 - x * x) * (v > .12) + 2.5 * v ** 2)[..., None]
        return p[..., 0], p[..., 1], p[..., 2]
    G = grille(f, 26, 17)
    o = coque(G if s > 0 else G[:, ::-1], "crin", None, tuple(B_ + d * L * .5 + h * 30), .42, .3, .1, .1, 0, 12, 20, False, (0, 0, 0, 0), True, doublure="pavillon", angle=30)
    P = getV(o)
    k = np.clip(((P - B_) @ d) / L, 0, 1)
    set_col(o, "peint", np.concatenate([melange(PRUNE * 1.2, NOIR * .9, k), 0 * k[:, None]], 1).astype(np.float32))
    out = [o]
    r = np.random.default_rng(3)
    for i in range(7):                                                         # poils clairs a la base du pavillon
        x = -.7 + i * .22
        p = B_ + d * 1.5 + e * x * w * .8 + h * .2
        out.append(meche4([p, p + d * 4 + h * .5, p + d * (8 + 3 * r.random()) + h * 1.2 + e * x * 1.5], 1.1, CENDRE, LILAS, 6, (.8, 1, .6, .02), dehors=h, ep=.35))
    if s > 0:                                                                  # anneaux d'or
        for v0 in (.30, .38, .46):
            c = np.array([float(q) for q in f(np.array(.99), np.array(v0))])
            a = np.linspace(0, TAU, 15)
            out.append(net(tube(c + e * np.cos(a)[:, None] * 1.15 + h * np.sin(a)[:, None] * 1.15 - d * .2, .26, 6, M["gold"]), 30))
    return [tag(q, "head") for q in out]


def tete_chauve_souris():
    """Tete de roussette : museau court, sourire en coin, demi-masque de porcelaine a droite."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v = Vol(E0 + (-13, -20, -15), E0 + (13, 15, 13), .20)
    w = v.new()
    w.add(ell(e(0, 3.4, 2.6), (7.5, 9.0, 7.6)))
    w.add(limb([e(0, -2, -.8), e(0, -7.0, -2.0), e(0, -9.9, -2.7)], [5.6, 4.5, 3.2]), 2.6)
    w.add(limb([e(0, 0, -5.5), e(0, -5.6, -7.2), e(0, -8.9, -7.3)], [4.8, 3.2, 1.9]), 1.0)
    w.add(mir(ell(e(4.6, -1.8, -2.6), (3.7, 4.6, 3.9))), 1.8)
    w.add(mir(limb([e(1.1, -7.0, 2.2), e(3.8, -6.6, 3.9), e(7.2, -2.0, 4.9)], [1.0, 1.45, .8])), 1.1)
    w.sub(mir(ell(e(4.4, -7.0, .9), (2.7, 2.6, 2.0))), .7)
    w.sub(mir(limb([e(0, -13.6, -5.35), e(3.0, -10.4, -5.5), e(5.3, -5.4, -4.3), e(6.4, -3.6, -2.5)], [.36, .40, .38, .12])), .35)      # bouche : le coin remonte
    w.add(ell(e(0, -12.7, -2.3), (2.1, 1.1, 1.3)), .5)
    w.add(limb([e(0, -12.6, -1.6), e(0, -12.4, 1.0), e(0, -11.0, 4.2)], [1.5, 1.35, .10], None, ((0, 1, .2), .34)), .4)                                                 # feuille du nez
    w.sub(mir(ell(e(.95, -13.7, -2.4), (.5, .7, .42))), .2)
    D = w.D
    v.nu = D
    o = v.mesh(D, M["crin"], 15000)
    tailler(o, 1.7, .75, 16, 3, lambda P: sstep(3.4, 2.0, np.hypot(np.abs(P[:, 0]) - 4.4, P[:, 2] - E0[2] - .9)) * (P[:, 1] < E0[1] - 3))

    def f(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        c = np.tile(PRUNE * 1.7, (len(p), 1))
        c = melange(c, CENDRE * .85, sstep(-5, 1, y) * sstep(1.5, 5.0, x) * sstep(3, -3, z))               # joues claires
        c = melange(c, CENDRE * .70, sstep(3.0, .6, x) * sstep(1.5, 4.5, z) * .8)                          # etoile au front
        c = melange(c, NOIR * 1.6, sstep(-7.6, -9.4, y))                                                       # museau noir
        c = melange(c, NOIR * .7, sstep(3.9, 2.4, np.hypot(x - 4.4, (z - .9) * 1.1)) * (y < -2))            # fard autour des yeux
        c = melange(c, A3(.150, .058, .088), sstep(2.4, 1.6, x) * sstep(-3.9, -3.3, z) * sstep(-11.2, -11.9, y))   # truffe
        return c
    pelage(o, f)
    T = [net(o, 22)]
    for s in (1, -1):
        T += oeil_bete(e(s * 4.25, -4.95, .85), (s * .42, -.90, .06), 2.35, "iris", .66, .32, paup=(12, -30, 17, PRUNE * 1.1))
        T.append(meche4([e(s * 2.0, -8.3, 2.6), e(s * 4.4, -7.9, 4.2), e(s * 7.6, -4.6, 5.6), e(s * 9.4, -2.5, 6.8)], .80, NOIR * .5, None, 9, (.5, 1, .8, .5, .03), ep=.5))                       # sourcil de scene
        T.append(net(pointe([e(s * 2.1, -11.3, -4.9), e(s * 2.2, -11.7, -6.3), e(s * 2.05, -11.4, -7.8)], .56, .03, "nacre", 8, 7), 0))
        T.append(net(pointe([e(s * 3.5, -9.3, -5.2), e(s * 3.6, -9.5, -6.4)], .36, .03, "nacre", 5, 6), 0))
    # Demi-masque
    x, y, z = v.X - E0[0], v.Y - E0[1], v.Z - E0[2]
    R = np.maximum(np.maximum(x + .55 - .10 * np.sin(z * 1.1), -(z + 3.4 + .28 * (x + 4) - .16 * (y + 6))), np.maximum(z - 6.6 - .20 * (x + 4), np.maximum(y + .2 - .5 * z * 0, -y - 10.2)))
    trou = v.full(limb([e(-2.4, -9, .3), e(-4.5, -8, 1.0), e(-7.2, -5, 2.2)], [1.1, 1.85, .45], None, ((0, 1, 0), 9.0)))
    P_ = smax(plate(D, .30, .85, B(v, R), .25), -trou, .15).astype(np.float32)
    q = v.mesh(P_, M["nacre"], 4200)
    T.append(tailler(q, 2.2, .6, 20, 5))
    T.append(net(v.mesh(smax(bead(D - .62, smax(B(v, R), -trou, .1), .24), B(v, R - .35), .1).astype(np.float32), M["gold"], 2600), 0))
    for P in ([(-2.2, 6.0), (-3.0, 4.4), (-2.4, 3.2)], [(-6.0, -.4), (-5.2, -1.6), (-5.6, -2.8)]):                                          # fentes recousues d'or
        Q = v.onto(P_, spline([(E0[0] + a, 0, E0[2] + b) for a, b in P], 9), (0, -1, 0), .02)
        T.append(net(pointe(Q, .20, .03, "gold", 9, 5, None, [.2, 1, .8, .1]), 0))
    T.append(net(pointe(v.onto(P_, spline([(E0[0] - a, 0, E0[2] + b) for a, b in ((4.3, -1.0), (4.1, -1.9), (4.35, -2.6))], 8), (0, -1, 0), .03), .34, .03, "lueur", 8, 6, ((0, 1, 0), .5), [.1, .7, 1, .3]), 0))    # larme peinte
    # Poils : joues, houppe
    r = np.random.default_rng(6)
    for s in (1, -1):
        for i in range(11):
            f_ = i / 10
            p = A3(s * (5.6 + .9 * math.sin(f_ * 3)), -2.6 + 3.0 * f_ + .6 * (i % 2), 3.6 - 11.5 * f_)
            q = p + A3(s * (3.2 + 1.2 * f_), 3.2, -2.0 - 1.2 * f_)
            z_ = q + A3(s * (1.6 - .6 * f_) + r.uniform(-.5, .5), 3.0, -3.2 - 1.5 * f_)
            T.append(meche4([E0 + p, E0 + (p + q) / 2 + (s * .8, -.4, .5), E0 + q, E0 + z_], 1.7 * r.uniform(.8, 1.2), CENDRE * r.uniform(.55, .9), LILAS * r.uniform(.75, 1.0), 8, (.6, 1, .95, .6, .02), dehors=(s, -.5, .2), ep=.4))
    for i, (x0, l, h_) in enumerate(((0, 13, 4.6), (1.5, 11.5, 3.8), (-1.6, 12, 4.0), (2.9, 9, 2.6), (-2.9, 9.5, 2.7), (.8, 8, 5.4), (-.9, 7.5, 5.2))):
        T.append(meche4([e(x0 * .5, -6.6, 5.2), e(x0 * .9, -5.6, 8.6 + h_ * .35), e(x0 * 1.2, -1.0, 10.4 + h_ * .7), e(x0 * 1.4, l - 8, 9.6 + h_), e(x0 * 1.5, l - 3, 7.5 + h_ * 1.3)], 1.75, NOIR * 1.3, CENDRE if i % 2 else LILAS * .9, 11, (.4, 1, 1, .7, .03), dehors=(x0 * .1, -.3, 1), ep=.6, vrille=.2 * (1 if x0 > 0 else -1)))
    for i in range(6):                                                         # criniere derriere la tete
        a0 = 1.30 - i * .36
        for j_ in range(7):
            b_ = (j_ - 3 + .5 * (i % 2)) * .36
            n_ = A3(math.sin(b_) * math.cos(a0), math.cos(b_) * math.cos(a0), math.sin(a0))
            p = A3(0, 3.4, 2.6) + n_ * A3(7.4, 8.9, 7.5)
            t_ = unit(A3(n_[0] * .5, .55, -1.0 - .3 * n_[2]) - n_ * (A3(n_[0] * .5, .55, -1.0 - .3 * n_[2]) @ n_) * .7)
            T.append(meche4([E0 + p - t_ * 1.0, E0 + p + t_ * 2.6 + n_ * 1.0, E0 + p + t_ * 6.8 + n_ * 1.3], 1.9 * r.uniform(.85, 1.2), PRUNE * r.uniform(1.0, 1.7), CENDRE * r.uniform(.7, 1.25), 7, (.6, 1, .95, .55, .02), dehors=n_, ep=.42))
    T = [tag(q, "head") for q in T]
    for s in (1, -1):
        T += oreille(s)
    c = E0 + (0, 3.0, -9.0)                                                    # tete un peu plus grande : le visage doit se lire de loin
    for q in T:
        setV(q, c + (getV(q) - c) * 1.12)
    log("tete")
    return v, T


def ailes():
    """Ailes repliees portees comme une cape : un poignet griffu au-dessus de chaque epaule, quatre doigts, membrane festonnee."""
    out = []
    onde = lambda P: .55 * np.clip((140 - P[:, 2]) / 110, 0, 1) ** 1.3
    for s in (1, -1):
        W = A3(23.5, 15.0, 171.0)
        tips = np.array([(33.0, 4.0, 58), (35.0, 19.0, 30), (25.0, 33.0, 22), (12.0, 37.0, 27), (0.0, 33.0, 38)], float)
        tops = np.array([W, W + (-.6, .5, -.4), W + (-1.6, 1.4, -1.6), W + (-7.0, 1.0, -9.0), (0, 13.5, 150.5)], float)
        k_ = np.linspace(0, 1, 5)

        def lie(A, u):
            return np.stack([np.interp(u, k_, A[:, i]) for i in range(3)], -1)

        def surf(u, v, creux=1.0):
            a, b = lie(tops, u), lie(tips, u)
            q = np.abs(np.sin(u * 4 * PI))                                       # 0 sur les doigts, 1 entre
            t = v * (1 - .20 * q ** .8 * v ** 2)
            p = a + (b - a) * t[..., None]
            bombe = np.sin(np.clip(t, 0, 1) * PI) ** .8
            p = p + A3(1.5, 6.5, 0) * bombe[..., None] * (.6 + .6 * u)[..., None]     # les doigts s'arquent
            d = unit(p * (1, 1, 0) - A3(0, -4, 0))
            return p - d * (q * creux * 4.2 * v ** .7 * (1 - .3 * u))[..., None]
        dc = dechire(20, 4 + s, (0, 3.0), 2)
        f = lambda u, v: tuple(np.moveaxis(surf(u, v * (1 - dc(u) / 150)), -1, 0))
        G = grille(f, 26, 65)
        q = coque(G, "aile", None, (0, -20, 95), .35, .3, .1, .1, 0, 48, 22, False, (0, 0, 0, 0), True, doublure="doublure", angle=30)
        out.append((q, s, onde))
        for i, u in enumerate(k_[:4]):                                            # doigts
            P = np.array([surf(np.array(u), np.array(x), 0) + A3(.3, .9, 0) for x in np.linspace(0, 1.03, 12)])
            out.append((pointe(P, 1.35, .1, "osaile", 22, 7, None, [1, .75, .95, .60, .75, .45, .40, .22, .04], 24), s, onde))
            for x in (.34, .66):
                p = surf(np.array(u), np.array(x), 0) + A3(.3, .9, 0)
                out.append((net(H.blob(tuple(p), (1.45 - x * .5,) * 3, "osaile", sub=2), 20), s, onde))
        out.append((poutre([(5, 11.0, 140), (15, 17, 146), (21, 17, 158), W + (0, .5, 1.0)], [2.6, 2.3, 1.9, 1.7], [2.6, 2.3, 1.9, 1.7], "osaile", (0, 1, 0), 3, 9, 12, 22), s, 0))
        out.append((net(H.blob(tuple(W + (0, .4, .6)), (2.6, 2.4, 2.6), "osaile", sub=2), 20), s, 0))
        out.append((pointe([W + (0, 0, 1.5), W + (1.0, -2.5, 5.5), W + (.5, -7.0, 8.0), W + (-1.0, -10.5, 6.6)], 1.7, .03, "noir", 14, 7, ((1, 0, 0), .7), [1.1, 1, .6, .03], 22), s, 0))
        out.append((net(tube([W + (.2, -.6, 2.6), W + (.5, -1.2, 3.8)], [2.0, 1.8], 10, M["gold"]), 25), s, 0))
    L = []
    for q, s, w in out:
        if s < 0:
            m = mirror(q)
            bpy.data.objects.remove(q)
            q = m
        L.append(tag(q, "cape", w))
    return L


def petit_masque(c, n, s, rire):
    """Masque de comedie ou de tragedie, a la ceinture."""
    c, n = np.asarray(c, float), unit(n)
    e = unit(np.cross((0, 0, 1), n))
    h = np.cross(n, e)
    f = lambda u, v: np.moveaxis(c + e * ((u * 2 - 1) * s * .80 * np.interp(v, [0, .25, .6, 1], [.62, 1, .92, .34]))[..., None] + h * (s * (1.05 - 2.2 * v))[..., None] + n * (s * .55 * (1 - (u * 2 - 1) ** 2) ** .6 * (1 - .5 * np.abs(v * 2 - 1) ** 2))[..., None], -1, 0)
    L = [coque(grille(f, 11, 13), "nacre" if rire else "dgold", "gold" if rire else None, tuple(c - n * 9), .3, .22, .08, .06, -.2, 12, 10, False, (1, 1, 1, 1), angle=20)]
    p = lambda x, y: c + e * x * s + h * y * s + n * (s * .55 * max(0, 1 - (x / .85) ** 2) ** .6 * (1 - .5 * (y / 1.1) ** 2) + .32)
    k = 1 if rire else -1
    for x in (1, -1):
        L.append(net(tube([p(x * .16, .22), p(x * .36, .22 + .14 * k), p(x * .58, .20)], [.02, .16 * s ** .5, .02], 5, M["noir"]), 0))
    L.append(net(tube([p(-.42, -.42 + .10 * k), p(-.2, -.42 - .16 * k), p(0, -.42 - .22 * k), p(.2, -.42 - .16 * k), p(.42, -.42 + .10 * k)], [.02, .22, .30, .22, .02], 6, M["noir"]), 0))
    return L


def champion4():
    reset()
    rig("Manny")
    mats3(violet=((.092, .022, .165), dict(soie=1)), nuit=((.020, .014, .034), dict(soie=1)), gilet=((.330, .165, .024), dict(soie=1)), doublure=((.330, .030, .105), dict(soie=1)), aile=((.046, .022, .070), dict(soie=1)), osaile=((.070, .044, .078), dict(soie=1)), pavillon=((.330, .125, .175), dict(soie=1)),
          dentelle=((.640, .600, .600), dict(soie=1, lo=.7, hi=1.25)), satin=((.028, .018, .048), dict(laque=1)), soie=((.150, .030, .230), dict(soie=1)), lame=((.130, .120, .190), dict(rough=.26, metal=1.0, edge=2.2, scale=.04, ao=5, bump=.05, cavity=.85)),
          lueur=((.62, .12, 1.0), dict(glow=1)), iris=((1.0, .52, .04), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    M["gold"].diffuse_color, M["crin"].diffuse_color = (.62, .40, .12, 1), (.13, .08, .12, 1)
    brode("violet", "feuilles", 8.0, (.40, .20, .55), (2.4, 12), .3, .85, 4.0)
    brode("gilet", "asanoha", 3.6, (.62, .38, .09), None, .5, .7)
    brode("soie", "nuages", 8.0, (.62, .36, .12), None, .6, .7)
    bd.PLANS.clear()
    bd.PLANS.update(violet=7.0, doublure=5.0, nuit=5.5, gilet=4.0)
    o = []
    k = Chair(o, "homme", {"chest": .98, "clav": 1.0, "spine": .96, "upper": 1.0, "fore": 1.0, "mi": 1.0, "thigh": .98, "shin": 1.0})
    v, T = tete_chauve_souris()
    tv, D = k.vt, k.T
    # Collerette de fourrure pale : du cou vers les epaules
    haut = lambda p: A3(p[0], p[1] - .5, 0) + A3(0, 0, 1.0)
    cou = k.peau(TRONC + TETE, lambda p: (p[:, 2] < E0[2] - 5) & (p[:, 2] > 143) & (np.abs(p[:, 0]) < 13), "crin", nom="cou")
    apply_mod(cou, "DECIMATE", ratio=.3)
    T.append(tag(net(pelage(cou, lambda p: np.tile(PRUNE, (len(p), 1))), 24), "auto"))
    for a, b, rx, ry, L_, n_, sd in ((151.0, 3.2, 10.6, 9.6, 9.5, 40, 4), (158.0, 2.6, 7.2, 7.0, 6.5, 28, 9)):       # deux rangs, fermes devant par le jabot
        c_ = np.linspace(-PI + .30, PI - .30, 13)
        T += fourrure(np.stack([np.sin(c_) * rx, 1.2 + np.cos(c_) * ry, a + 2.0 * np.cos(c_)], 1), lambda p: A3(p[0], p[1] - 1.0, 0), L_, 5, n_, 1.7, tuple(CENDRE * .55), tuple(LILAS * 1.1), seed=sd, base=b, a0=2.5, a1=-.7)
    # Chemise, jabot de dentelle
    q = k.peau(TRONC, lambda p: (p[:, 2] < 150) & (p[:, 2] > 96) & (np.abs(p[:, 0]) < 14) & (p[:, 1] < 4), "dentelle", nom="chemise")
    setV(q, getV(q) + getN(q) * .4)
    apply_mod(q, "DECIMATE", ratio=.25)
    o.append(tag(q, "auto"))
    for i in range(5):
        z0, L_, w_ = 150.0 - i * 4.6, 8.5 + .8 * i, 5.0 + 1.15 * i
        f = lambda u, w: ((u * 2 - 1) * w_ * (.45 + .75 * w), -12.4 - .35 * i - 4.2 * w ** .8 + 1.35 * np.sin(u * TAU * 3.5 + i) * w, z0 - L_ * w * (1 - .25 * np.abs(u * 2 - 1) ** 2))
        o.insert(0, pan(f, "dentelle", None, 8, 29, .3, .3, (0, 20, z0), "chest", 0, (0, 0, 0, 0), None, None, 28, 6))
    o += [tag(x, "chest") for x in cabochon((0, -16.6, 148.4), 2.0, 2.4, "lueur", "gold", (0, -1, .2), 1.0, 12, .7)]
    # Gilet brode, deux rangs de boutons
    n, m = 14, 40
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    zt = 141 + 6.0 * np.abs(u) ** .8 - 16.0 * np.exp(-(u / .16) ** 2)
    zb = 97.5 - 6.0 * np.exp(-((np.abs(u) - .20) / .13) ** 2)
    Z = zt + (zb - zt) * w
    G = enroule(tv, D, (0, -1, 70), (0, -1, 170), u * 1.55, (Z - 70) / 100, .8, 34, 1.8)
    o.append(tag(coque(G, "gilet", "gold", (0, -1, 122), .6, .7, .26, .16, -.4, 40, 16, False, (1, 1, 0, 0), fil=(.5, .3), angle=24), "belly"))
    for z in (124, 117.5, 111, 104.5):
        for s in (1, -1):
            p = tv.onto(D, [(s * (3.4 + (z - 104) * .10), 0, z)], (0, -1, 0), 1.7)[0]
            o.append(tag(net(H.blob(tuple(p), (1.05, .8, 1.05), "gold", sub=2), 25), "belly"))
    # Queue-de-pie : court devant, deux pointes derriere
    ourlet = lambda u: 52 * np.abs(np.cos(PI * u)) ** 2.2 + 20 * np.exp(-((u - .5) / .035) ** 2) - 6 * np.exp(-((np.abs(u - .5) - .13) / .07) ** 2)
    tr, tl = lambda z: -np.interp(z, [38, 92, 104, 128, 150], [1.35, 1.25, .95, .66, .62]), lambda z: np.interp(z, [38, 92, 104, 128, 150], [1.35, 1.25, .95, .66, .62])
    q, G = manteau(D, tv, 150.5, 40, tr, tl, "violet", "gold", "doublure", 1.7, (6, 13), 7, 1.8, ourlet, seed=2, taille=100)
    o.append(q)
    for b_ in (0, 1):                                                          # grands revers de satin
        Q = (G[:24, :9] if b_ == 0 else G[:24, -9:][:, ::-1])[:, ::-1]
        d = unit((Q - (0, -1, 0)) * (1, 1, 0))
        t_, w_ = np.linspace(0, 1, 9)[None, :, None], np.linspace(0, 1, 24)[:, None, None]
        c_ = Q[:, -1:] + (Q - Q[:, -1:]) * (1.35 * np.sin(np.clip(w_ * 1.05 + .04, 0, 1) * PI) ** .55 * (1 - .28 * (np.abs(w_ - .30) < .035)))
        c_ = c_ + d * (.8 + 1.4 * np.sin(t_ * PI * .7))
        o.append(tag(coque(c_, "satin", "gold", (0, -1, 130), .5, .5, .2, .12, -.4, 10, 22, False, (0, 1, 1, 1), True, angle=24), "chest"))
    for s in (1, -1):                                                          # boutons de taille dans le dos
        o.append(tag(net(H.blob((s * 5.5, 12.4, 104), (1.2, .8, 1.2), "gold", sub=2), 25), "belly"))
    # Manches, manchettes de dentelle, gants griffus
    k.membre(fourreau(k.c + (k.b - k.c) * .24, k.a, (0, .97), ([0, .10, .36, .55, .75, 1], [5.2, 5.6, 6.3, 6.8, 7.4, 8.4]), "violet", None, 5, .5, 30, 44, fronce=((.38, .12, 30, .7), (.66, .10, 30, .5)), seed=5, nv=26))
    a_, b_ = k.c + (k.b - k.c) * .20, k.c + (k.b - k.c) * .60
    k.membre(fourreau(b_, a_, (0, 1), ([0, .12, 1], [6.3, 7.0, 8.8]), "satin", "gold", 0, 0, 12, 36, .6, .8, (1, 1), dos=True, nv=10), "lowerarm_l")
    d_, f_, l_ = repere(k.b, k.c)
    for i, (t0, L_, r0) in enumerate(((.80, 6.5, 6.4), (.86, 6.0, 5.2))):
        g_ = lambda u, w: np.moveaxis(k.b + (k.c - k.b) * t0 + d_ * (L_ * w)[..., None] + (f_ * np.cos(TAU * u)[..., None] + l_ * np.sin(TAU * u)[..., None]) * (r0 * (.72 + .5 * w) + 1.0 * w * np.sin(TAU * u * 9 + i))[..., None], -1, 0)
        k.membre(coque(grille(g_, 6, 73)[:, :-1], "dentelle", None, tuple(k.c), .28, .3, .1, .1, 0, 64, 5, True, (0, 0, 0, 0), True, angle=24), "lowerarm_l")
    for z_, nom in ((lambda p: p[:, 0] > 0, "hand_l"), (lambda p: p[:, 0] < 0, "hand_r")):
        q = k.peau(MAIN, z_, "satin", nom="gant")
        setV(q, getV(q) + getN(q) * .15)
        apply_mod(q, "DECIMATE", ratio=.32)
        o.append(tag(net(q, 26), nom))
    for d in ("thumb", "index", "middle", "ring", "pinky"):
        a, b = np.array(j(d + "_02", 1), float), np.array(j(d + "_03", 1), float)
        e = unit(b - a)
        o.append(tag(pointe([b + e * .8, b + e * 2.8 + (0, 0, -.2), b + e * 5.2 + (0, 0, -1.2)], .88, .03, "gold", 8, 7, None, [1, .7, .03], 20), "hand_l"))
    # Epaulette a franges, a gauche seulement
    S = k.a + A3(-1.0, 0, 3.0)
    ep_ = lambda u, w: np.moveaxis(S + A3(1, 0, -.42) * (w * 12.5 - 2.0)[..., None] + A3(0, 1, 0) * ((u * 2 - 1) * (6.2 + 3.0 * np.sin(w * PI * .62)))[..., None] + A3(.40, 0, 1) * (5.9 - 2.8 * (u * 2 - 1) ** 2 - 3.0 * w ** 2.4)[..., None], -1, 0)
    k.membre(coque(grille(ep_, 12, 17), "satin", "gold", tuple(S - (0, 0, 8)), .8, 1.1, .4, .2, -.6, 14, 10, False, (1, 1, 1, 1), fil=(.7, .4), angle=20), "pad_l", "l")
    for i in range(13):
        u_ = i / 12
        p = np.array([float(x) for x in ep_(np.array(u_), np.array(.97))])
        dv = unit(A3(.75, (u_ * 2 - 1) * .55, -.55))
        k.membre(net(tube([p, p + dv * 2.0, p + dv * 3.6 + (0, 0, -2.6), p + dv * 4.2 + (0, 0, -7.0 - .8 * (i % 2))], [.75, .85, .85, .95], 6, M["gold"]), 22), "pad_l", "l")
    for q in cabochon(tuple(S + A3(3.6, 0, 7.6)), 2.0, 2.0, "lueur", "gold", unit(A3(.42, 0, 1)), .9, 10, .7):
        k.membre(net(q, 22), "pad_l", "l")
    o += ailes()
    # Ceinture d'etoffe, masques de theatre, chainette
    obi(k, 98.5, 3.4, "doublure", None, 1.5, .8, plis=2)
    for x in noeud((-11.5, -10.0, 98.0), "doublure", "gold", .72, "pelvis", (30, 23), -1, 3.0):
        o.append(x)
    for (x, y, z, s_, r_) in ((13.2, -10.6, 91.0, 4.0, True), (16.6, -5.8, 86.5, 3.5, False)):
        o += [tag(q, "pelvis", .08) for q in petit_masque((x, y, z), (x * .06, -1, .10) if r_ else (.75, -.65, 0), s_, r_)]
        o.append(tag(net(tube([(x, y + 1, z + s_), (x - .8, y + 1.6, z + s_ + 4)], .3, 5, M["gold"]), 20), "pelvis"))
    # Culotte rayee, guetres, bottines
    k.membre(fourreau(k.g + (0, 0, -9), k.h + (.4, 0, 0), (0, 1), ([0, .06, .16, .30, .62, 1], [5.6, 6.0, 7.0, 8.2, 9.4, 9.6]), "nuit", None, 6, .6, 28, 52, fronce=((.16, .07, 46, .8), (.84, .10, 34, .6)), seed=3, nv=26))
    F = chausse(k, "satin", "sombre", 46, 0, 1.08)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .45, 1.15, np.maximum(vj.Z - 27.5 - .3 * vj.Y, 3.6 + np.maximum(0, -(vj.Y + 9)) * .75 - vj.Z), "dentelle", 3200, .3), 3.6, .7), "calf_l")
    for z in (8, 13, 18, 23):
        p = vj.onto(F, [(30, -3.0, z)], (1, 0, 0), 1.3)[0]
        k.membre(net(H.blob(tuple(p), (.6, .75, .75), "gold", sub=2), 25), "calf_l")
    k.membre(tailler(plaque(vj, F, .1, 1.3, np.maximum(vj.Z - 2.4, .02 - vj.Z), "sombre", 1500, .3), 3.0, .6), "foot_l")
    sangles_nettes(k, F, (30.5, 43.5), "doublure", "gold", 1.1)
    import armes
    o += [to_hand(q, -1) for q in armes.eventail_minuit()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal(globals())
