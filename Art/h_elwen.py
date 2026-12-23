"""Elwen, la Veilleuse de Lune : infirmiere des quais de Hoshira, et son poisson-lanterne (voir CONCEPTS.md).

Lancer : blender -b --factory-startup -P Art/h_elwen.py -- croquis5 | champion5
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *

brancher(sys.modules[__name__])

TEINT = (.640, .430, .330)
ENCRE, LUNE = A3(.050, .062, .120), A3(.560, .720, .900)
NUIT, CREME = A3(.040, .090, .210), A3(.700, .640, .500)
CLAIR = A3(.50, .80, 1.0)


def rayures(res=256):
    """Motif de mariniere : une raie large, un vide."""
    y = np.meshgrid(np.arange(res), (np.arange(res) + .5) / res, indexing="xy")[1]
    A = (np.abs(y - .5) < .20).astype(np.float32)
    img = bpy.data.images.new("rayures", res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.repeat(A[..., None], 4, 2).ravel())
    img.update()
    return img


def cristal(P, r, seed=1, coeur=None):
    """Eclat de lune : aiguille a facettes, bleu nuit a la base, blanc froid a la pointe."""
    o = pointe(P, r, .04, "crin_l", 8, 5, None, [.55, 1.0, .82, .04], 10)
    V = getV(o)
    P = np.asarray(P, float)
    d = unit(P[-1] - P[0])
    t = np.clip((V - P[0]) @ d / np.linalg.norm(P[-1] - P[0]), 0, 1)
    g = np.random.default_rng(seed)
    f = np.sin(V @ g.uniform(-.5, .5, 3) * 1.4 + seed) * .5 + .5
    c = melange(np.tile(A3(.10, .22, .50), (len(V), 1)), CLAIR, sstep(0, .55, t) * (.55 + .45 * f))
    c = melange(c, A3(.92, .97, 1.0), sstep(.55, 1, t) * .8)
    set_col(o, "peint", np.concatenate([c, (.35 + .55 * f)[:, None]], 1).astype(np.float32))
    return net(o, 10)


def poisson(H0, s=1.0):
    """Poisson-lanterne : gueule enorme, petites dents, nageoires dechirees et une lune au bout de sa canne."""
    L = []
    t = -.30
    R = np.array([[math.cos(t), math.sin(t), 0], [-math.sin(t), math.cos(t), 0], [0, 0, 1]])
    H0 = np.asarray(H0, float)
    e = lambda x, y, z: tuple(H0 + np.array((x, y, z)) * s @ R)
    d = lambda x, y, z: np.array((x, y, z), float) @ R
    v = Vol(H0 - 21 * s, H0 + 21 * s, .42)
    w = v.new()
    w.add(ell(e(0, 0, 0), (7.0 * s, 8.0 * s, 7.4 * s)))
    w.add(ell(e(0, -4.6, -3.2), (6.2 * s, 5.0 * s, 3.8 * s)), 2.0)
    w.add(limb([e(0, 5, .4), e(0, 10.5, 1.4), e(0, 14.0, 2.2)], [5.0 * s, 2.8 * s, 1.5 * s]), 3.0)
    for q in (1, -1):
        w.add(ell(e(q * 4.4, -4.0, 3.0), (3.0 * s, 3.0 * s, 2.8 * s)), 1.4)
    w.sub(ell(e(0, -8.6, -1.5), (5.4 * s, 4.6 * s, 1.7 * s)), .8)
    o = v.mesh(w.D, M["crin_l"], 5200)
    tailler(o, 2.4, .8, 16, 5)
    P = getV(o)
    loc = (P - H0) @ R.T / s
    g = np.random.default_rng(3)
    c = melange(np.tile(NUIT * 1.5, (len(P), 1)), CREME, sstep(-.5, -4.5, loc[:, 2] + .7 * np.sin(loc[:, 1] * .9)))
    c = melange(c, A3(.05, .30, .42), sstep(.2, 1, np.sin(loc[:, 1] * .8 + np.sin(loc[:, 2] * .6)) * .5 + .5) * sstep(-1, 3, loc[:, 2]) * .6)
    bouche = sstep(1.12, .90, np.sqrt((loc[:, 0] / 5.4) ** 2 + ((loc[:, 1] + 8.6) / 4.6) ** 2 + ((loc[:, 2] + 1.5) / 1.7) ** 2))
    c = melange(c, A3(.240, .030, .060), bouche)
    lu = np.zeros(len(P))
    for y0, z0, r_ in ((-1.0, .4, .85), (1.8, 1.0, .75), (4.4, 1.5, .62), (6.8, 1.9, .50), (9.0, 2.0, .40), (.5, -2.0, .5), (3.4, -1.2, .45)):      # points lumineux le long du flanc
        k = sstep(r_ * 1.15, r_ * .75, np.hypot(loc[:, 1] - y0, loc[:, 2] - z0)) * (np.abs(loc[:, 0]) > 1)
        c, lu = melange(c, CLAIR, k), np.maximum(lu, k)
    set_col(o, "peint", np.concatenate([np.clip(c, 0, 1), lu[:, None]], 1).astype(np.float32))
    L.append(net(o, 20))
    for q in (1, -1):
        n = d(q * .72, -.66, .20)
        L += oeil_bete(e(q * 5.4, -5.2, 3.5), n, 2.25 * s, "lueur", .66, .34, 1.0)
    for i in range(11):                                                        # petites dents de travers
        a = (i - 5) * .235
        for q in ((1, -1) if i % 2 == 0 else (1,)):
            p = A3(math.sin(a) * 5.3, -4.8 - math.cos(a) * 4.2, -1.5 - q * 1.55 - .2)
            l = g.uniform(1.3, 2.3) * (1 if q > 0 else .8)
            L.append(net(pointe([e(*p), e(*(p + (0, -.2, q * l * .6))), e(*(p + (g.uniform(-.2, .2), .1, q * l)))], .48 * s, .03, "creme", 5, 5, None, [1, .7, .03]), 14))
    C = spline([e(0, -2.5, 6.6), e(0, -4.5, 12.0), e(0, -10.0, 15.0), e(.3, -15.0, 13.0), e(.4, -16.2, 9.6)], 26)       # canne et petite lune
    L.append(net(tube(C, np.interp(np.linspace(0, 1, 26), [0, .8, 1], [.85, .36, .30]) * s, 6, M["nageoire"]), 24))
    b = A3(*C[-1]) - (0, 0, 2.4 * s)
    L.append(net(H.blob(tuple(b), (2.5 * s, 2.5 * s, 2.5 * s), "lueur", sub=2), 0))
    for i in range(5):
        a = i * TAU / 5
        L.append(petale(b + (math.cos(a) * .8, math.sin(a) * .8, 2.2 * s), (math.cos(a) * .75, math.sin(a) * .75, -.6), (math.cos(a), math.sin(a), .6), 3.4 * s, 1.0 * s, "nageoire", None, -.25, .2, .2, 6, 5))

    def nag(c0, d0, haut, l, w_, m_="nageoire", cr=.2):
        L.append(petale(e(*c0), d(*d0), d(*haut), l * s, w_ * s, m_, None, cr, .22, .22, 9, 6))
        L.append(net(tube([A3(*e(*c0)) + unit(d(*haut)) * .25, A3(*e(*c0)) + unit(d(*d0)) * l * s * .5 + unit(d(*haut)) * (.2 + cr * l * .12), A3(*e(*c0)) + unit(d(*d0)) * l * s * .92 + unit(d(*haut)) * cr * l * .3], [.34 * s, .24 * s, .06], 5, M["lueur"]), 0))
    for q in (1, -1):
        for i, (dy, dz, l) in enumerate(((.45, .75, 7.0), (.75, .30, 9.0), (.85, -.20, 7.5), (.70, -.65, 5.0))):
            nag((q * 6.2, .5, -1.2), (q * .85, dy, dz), (q * -.2, -.9, .4), l, 1.9, "nageoire" if i % 2 else "nageoire2")
    for i in range(6):                                                         # crete
        nag((0, -.5 + i * 2.0, 6.9 - .16 * i * i), (0, .55, .85 - .06 * i), (0, -.8, .5), 7.2 - .75 * i, 1.5, "nageoire" if i % 2 else "corail")
    for i in range(7):                                                         # queue en eventail
        a = (i - 3) * .33
        nag((0, 13.4, 2.2), (.25 * math.sin(i * 2.1), math.cos(a), math.sin(a) + .15), (1, 0, 0), 11.5 - 1.1 * abs(i - 3) + (i % 2), 1.9, "nageoire" if i % 2 else "nageoire2", .12)
    for i in range(6):                                                         # bulles de lumiere
        p = A3(*e(g.uniform(-7, 7), g.uniform(4, 16), 8 + i * 2.1))
        L.append(net(H.blob(tuple(p), (.75 - .07 * i,) * 3, "lueur", sub=1), 0))
    return [tag(q, "chest") for q in L]


def champion5():
    reset()
    rig("Quinn")
    AT.MOTIFS["rayures"] = rayures()
    mats3(veste=((.034, .068, .165), dict(soie=1)), creme=((.600, .530, .400), dict(soie=1)), corail=((.620, .105, .085), dict(soie=1)), short=((.105, .082, .074), dict(soie=1)), bande=((.560, .500, .390), dict(soie=1)), laine=((.030, .060, .150), dict(soie=1)), laine2=((.600, .530, .400), dict(soie=1)), doubl=((.200, .290, .400), dict(soie=1)), marin=((.580, .570, .520), dict(soie=1)),
          botte=((.180, .072, .040), dict(rough=.45, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), nageoire=((.110, .420, .560), dict(soie=1)), nageoire2=((.060, .150, .360), dict(soie=1)), verre=((.180, .430, .420), dict(laque=1)),
          laiton=((.420, .245, .070), dict(rough=.32, metal=1.0, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.9)), lueur=((.50, .80, 1.0), dict(glow=1)), chaud=((1.0, .52, .12), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    brode("veste", "vagues", 11.0, (.300, .440, .620), (1.2, 13.5), .0, .85, 4.0)
    brode("marin", "rayures", 3.6, (.030, .060, .165), None, .0, .95, .4)
    M["crin_l"].diffuse_color = (.20, .36, .60, 1)
    bd.PLANS.clear()
    bd.PLANS.update(veste=6.5, creme=6.0, corail=5.0, short=5.5, botte=5.0, bande=5.0)
    o = []
    k = Chair(o, "femme", {"chest": 1.0, "neck": .98, "spine": .99, "upper": 1.03, "fore": 1.05, "mi": 1.04, "thigh": 1.03, "shin": 1.02})
    v, T = tete4(k, TEINT, dict(menton=(0, .20, 1.15), menton2=(-.50, .2, 1.05), angle=(-.50, 0, .85), arcade=(0, .55, .25), racine=(0, .35, 0), nez=(0, .75, .70), base_nez=(0, .35, .50), aile=(-.18, .25, .45), pommette=(.10, -.20, .05), joue=(.35, -.35, .30), bouche=(-.15, 0, .60), levre=(0, -.12, .60), front=(0, -.20, 0), coin_ext=(.30, 0, .10)), 14000, 1.05,
                 iris=(.24, .56, .86), iris_g=None, sourcil=ENCRE * 1.3, levres=(.520, .170, .140), fard=(.400, .130, .110), cils=True, fronce=.26, epais=.80, taches=110,
                 marques=[([(-1.9, -.55), (0, -.35), (1.9, -.60)], [.42, .46, .42], (.700, .610, .470), .96, False), ([(-1.2, -.95), (-1.2, -.1)], [.05, .05], (.40, .32, .24), .8, False), ([(1.2, -.95), (1.2, -.1)], [.05, .05], (.40, .32, .24), .8, False),
                          ([(4.6, -3.0), (4.0, -3.9), (4.6, -4.9)], [.03, .26, .03], tuple(CLAIR), 1, False, .9), ([(5.7, -3.3), (5.7, -3.35)], [.15, .15], tuple(CLAIR), 1, False, .9), ([(5.9, -4.4), (5.9, -4.45)], [.10, .10], tuple(CLAIR), 1, False, .9)])
    T.append(tag(tailler(crane_cheveux(v, ENCRE * .8, 7.4, 2.0, -7.2, .9, .4, 4.5, gonfle=.9), 2.4, .85), "head"))
    cap = v.nu - 1.2
    r = np.random.default_rng(14)
    for rg, (nb, z_, l0, w_) in enumerate(((13, .10, 12.0, 2.5), (12, .45, 8.5, 2.2))):      # carre court, plus long devant, pointes blanchies par la lune
        for i in range(nb):
            a = -2.05 + 4.1 * (i + .5 * (rg % 2)) / (nb - 1)
            x, y = math.sin(a), math.cos(a)
            q = sur_crane(v, cap, [(x * .35, y * .35 + .05, 1.0), (x * .82, y * .82, .55 + z_ * .3), (x, y, -.05 + z_ * .4)], .2 + .5 * rg, 1.4 + .4 * rg, n=5)
            l = l0 + 2.8 * abs(a) / 2.05 + r.uniform(-1.3, 1.3)
            e = E0 + A3(x * (8.6 + .5 * rg), 1.9 + y * (9.2 + .5 * rg), 0)
            P = np.vstack([q, [e + (0, 0, -l * .55), e + (-x * 1.2, -y * 1.2 - .7 * (y < 0), -l)]])
            T.append(tag(meche4(P, w_ * r.uniform(.8, 1.15), ENCRE * r.uniform(.85, 1.5), LUNE, 12, (.4, 1, 1.05, .9, .03), lueur=.16, vrille=r.uniform(-.2, .2)), "head"))
    for i in range(8):                                                         # frange courte, en desordre
        x = -.78 + 1.56 * i / 7
        q = sur_crane(v, cap, [(x * .30 + .10, .20, 1.10), (x * .62, -.45, 1.02), (x * .92, -.92 + .35 * x * x, .62)], .3, 1.4, n=5)
        e = q[-1]
        T.append(tag(meche4(np.vstack([q, [e + (x * .9, -.7, -2.6), e + (x * 1.4 + r.uniform(-.5, .5), -.2, -4.6 - 1.6 * abs(x) - r.uniform(0, 1.0))]]), 1.75 * r.uniform(.8, 1.2), ENCRE * r.uniform(.9, 1.5), LUNE if i in (2, 5) else ENCRE * 2.6, 11, (.4, 1, 1, .8, .03), dehors=(0, -1, .2)), "head"))
    TH = np.linspace(-PI, PI, 48, endpoint=False)[None]                        # bandeau de travail et son noeud
    kk = np.linspace(1, -1, 4)[:, None]
    G = enroule(v, cap, E0 + A3(0, 1.0, -10), E0 + A3(0, 1.0, 14), TH, (9.6 - 2.2 * np.abs(np.sin(TH)) ** 1.5 - 3.4 * np.maximum(-np.cos(TH), 0) + 1.25 * kk + 10) / 24, 2.3, 18, .8, True)
    T.append(tag(coque(G, "corail", "creme", tuple(E0 + (0, 1, 6)), .6, .4, .2, .14, -.2, 48, 5, True, (1, 1, 0, 0), angle=26), "head"))
    for i in range(9):                                                         # epis rebelles au sommet du crane
        a = i * 2.4 + .4
        d = A3(math.sin(a) * .55, math.cos(a) * .55 + .15, 1.0)
        q = sur_crane(v, cap, [tuple(d * (.8, .8, 1)), tuple(d * (1.5, 1.5, .9))], .8, 1.8, n=4)
        e = q[-1]
        T.append(tag(meche4(np.vstack([q, [e + (d[0] * 5, d[1] * 5, 1.0), e + (d[0] * 9, d[1] * 9, -.6 + r.uniform(-1, 1.5))]]), 1.7 * r.uniform(.8, 1.2), ENCRE * r.uniform(1.0, 1.8), LUNE if i % 3 == 0 else ENCRE * 3, 10, (.4, 1, .95, .7, .03), vrille=r.uniform(-.5, .5)), "head"))
    n0 = E0 + A3(6.4, -4.2, 11.4)
    for dx, dz, l, w_ in ((.75, .75, 9.5, 2.6), (-.35, 1.0, 8.5, 2.4), (1.0, -.05, 6.5, 1.8)):
        T.append(tag(petale(n0, (dx, -.10, dz), (.3, -1, .2), l, w_, "corail", None, .22, .5, .35, 9, 7, .3), "head"))
    T.append(tag(net(H.blob(tuple(n0), (1.8, 1.6, 1.8), "corail", sub=2), 18), "head"))
    for q in cabochon(tuple(E0 + A3(0, -10.2, 9.8)), 1.7, 1.7, "lueur", "laiton", (0, -1, .35), .6, 10, .6):
        T.append(tag(q, "head"))
    for s, l in ((1, 4.6), (-1, 3.2)):                                         # hamecons d'oreille
        p = E0 + (s * 8.0, 1.8, -2.4)
        T.append(tag(net(tube(spline([p, p + (0, 0, -l * .7), p + (0, -1.0, -l), p + (0, -2.0, -l * .75), p + (0, -1.9, -l * .5)], 9), .22, 5, M["laiton"]), 20), "head"))
    T += poisson((32.0, -7.0, 170.0), 1.0)
    log("tete")
    tv, D = k.vt, k.T
    # Peau visible
    o.append(tag(k.peau(TRONC, lambda p: (p[:, 2] > 134) & (p[:, 2] < 151), teint=TEINT, nom="gorge"), "auto"))
    q = k.peau(BRAS + AVANT, None, teint=TEINT, nom="bras")
    apply_mod(q, "DECIMATE", ratio=.6)
    o.append(tag(net(q, 24), "auto"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        q = k.peau(MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, teint=TEINT, nom="main")
        apply_mod(q, "DECIMATE", ratio=.6)
        o.append(tag(net(q, 24), t))
    q = k.peau(CUISSE + TIBIA, lambda p: (p[:, 2] < 84) & (p[:, 2] > 41), teint=TEINT, nom="jambes")
    apply_mod(q, "DECIMATE", ratio=.6)
    o.append(tag(net(q, 24), "auto"))
    # Tatouage de maree : vagues et phases de lune qui brillent sur le bras droit
    def bras_pt(t, a, off, cote=-1):
        """Point pose sur le bras : t = 0 au poignet, 1 au coude, 2 a l'epaule."""
        A_, B_ = (k.c, k.b) if t <= 1 else (k.b, k.a)
        q_ = enroule(k.vb, k.A, tuple(A_), tuple(B_), np.array([[a]]), np.array([[t if t <= 1 else t - 1]]), off, 16, 0)[0, 0]
        return A3(q_[0] * cote * (1 if k.c[0] > 0 else -1), q_[1], q_[2])
    for j_, (a0, n_, w_) in enumerate(((0.0, 1.6, .34), (1.25, 1.9, .28), (2.5, 1.5, .34), (3.8, 2.1, .26), (5.0, 1.7, .30))):
        t_ = np.linspace(.22, .92, 24)
        P = [bras_pt(t, a0 + .34 * math.sin(t * TAU * n_ + j_), .06) for t in t_]
        o.append(tag(net(tube(P, np.interp(t_, [.22, .35, .8, .92], [.05, w_, w_, .05]), 5, M["lueur"]), 0), "lowerarm_r"))
        t_ = np.linspace(1.10, 1.62, 18)
        P = [bras_pt(t, a0 + .40 * math.sin(t * TAU * n_ + j_ * 2), .06) for t in t_]
        o.append(tag(net(tube(P, np.interp(t_, [1.10, 1.2, 1.5, 1.62], [.05, w_, w_, .05]), 5, M["lueur"]), 0), "upperarm_r"))
    for j_ in range(6):
        p = bras_pt(1.30 + .05 * (j_ % 2), j_ * TAU / 6 + .6, .02)
        o.append(tag(net(H.blob(tuple(p), (.62,) * 3, "lueur", sub=1), 0), "upperarm_r"))
    # Debardeur creme, bandeau de soin
    corsage(k, D, lambda a: 140.0 - 6.5 * np.exp(-(a / .45) ** 2) - 6.0 * np.exp(-((np.abs(a) - 1.5) / .5) ** 2), lambda a: 99.0 + 0 * a, "marin", "corail", .5, .45, 0, .1, None, .5, lisse=.8)
    for q in bandage(tv, D, (0, -1.2, 70), (0, -1.2, 160), .375, .50, 5, 2.6, "bande", 1.7, 5):
        o.append(tag(q, "belly"))
    # Veste courte de docker, ouverte, manches retroussees
    dc = dechire(22, 5, (0, .9), 1)

    def veste(u, w_):
        th = .46 + (TAU - .92) * u
        ouv = 1 - np.minimum(u, 1 - u) * 2                                      # 1 au bord de l'ouverture
        z = 149.0 - 35.0 * w_ - 3.0 * np.cos(th) * w_ + .5 * dc(u) * w_ ** 4 + 1.0 * ouv ** 6 * (1 - w_)
        th2 = np.sign(th - PI) * (np.abs(th - PI) + .16 * np.sin(w_ * PI) * ouv ** 3) + PI
        G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), th2, (z - 70) / 90, 1.5, 34, .8)
        d_ = G * (1, 1, 0)
        d_ = d_ / np.maximum(np.linalg.norm(d_, axis=2, keepdims=True), 1e-3)
        G = G + d_ * (2.4 * w_ ** 2 + (.35 + 1.1 * w_) * pli(th * 8 + 1) * .7)[..., None]
        return G[..., 0], G[..., 1], G[..., 2]
    o.append(tag(coque(grille(veste, 24, 84), "veste", "corail", (0, 0, 130), .8, 1.2, .26, .18, 0, 76, 20, False, (0, 1, 1, 1), True, doublure="doubl", fil=(.8, .35), angle=24), "auto"))
    for s in (1, -1):                                                          # revers larges et boutons
        P = tv.onto(D, [(s * 5.6, 0, 150), (s * 7.6, 0, 142), (s * 8.4, 0, 133), (s * 7.6, 0, 124)], (0, -1, 0), 3.0)
        o.append(ruban(P, 3.9, "corail", "creme", (1, 0, 0), "chest", 0, .6, .5, 20, [.55, 1.15, .95, .22], dehors=(0, 30, 135)))
        for z in (138, 129, 120):
            p = tv.onto(D, [(s * 12.4, 0, z)], (0, -1, 0), 3.4)[0]
            o.append(tag(net(H.blob(tuple(p), (1.0, .55, 1.0), "laiton", sub=2), 20), "chest"))
    p = tv.onto(D, [(12.0, 0, 134)], (0, -1, 0), 3.7)[0]                         # insigne : croissant de l'infirmerie des quais
    o.append(tag(croissant3(p + (0, -.4, 0), 2.0, 1.0, "laiton", None, 2.3, .5), "chest"))
    o.append(tag(col_montant(147.0, 154.5, 11.2, 11.8, "veste", "corail", 1.2, 1.5, h=lambda u: 1.6 * np.sin(PI * u), doublure="doubl", evase=1.1), "neck"))
    k.membre(fourreau(k.b, k.a, (.34, 1.0), ([.34, .5, .72, .88, 1.0], [6.8, 6.8, 7.4, 7.1, 5.4]), "veste", None, 4, .6, 18, 40, .7, .8, (0, 1), fronce=((.55, .10, 40, .5),), dos=True, seed=7, nv=16), "auto")
    k.membre(fourreau(k.b, k.a, (.28, .50), ([.28, .39, .50], [7.5, 8.1, 7.5]), "doubl", "corail", 3, .5, 9, 40, .9, .6, (1, 1), dos=True, seed=9, nv=8), "auto")
    # Main et avant-bras gauches : bandes et gant de soin
    for q in bandage(k.vb, k.A, k.c, k.b, .02, .60, 6, 1.7, "bande", .7, 3):
        k.membre(q, "lowerarm_l", "l")
    k.membre(fourreau(k.c, k.b, (.62, .76), ([.62, .76], [5.0, 5.5]), "corail", "laiton", 0, 0, 5, 30, .6, .35, (1, 1), nv=4), "lowerarm_l", "l")
    for t, m_ in ((.02, "laiton"), (.10, "corail")):                           # bracelets de corde a droite
        k.membre(fourreau(k.c, k.b, (t, t + .05), ([t, t + .05], [3.9, 4.1]), m_, None, 0, 0, 4, 26, .5, .3, (1, 1), nv=3), "lowerarm_l", "r")
    # Short de toile, tablier, gros noeud dans le dos
    k.membre(fourreau(k.g, k.h + (.4, 0, 0), (.42, 1), ([.42, .55, .75, 1], [10.0, 9.9, 10.3, 10.4]), "short", "creme", 5, .6, 20, 48, .7, .9, (1, 0), fronce=((.88, .08, 40, .5),), dos=True, seed=3, nv=18))
    ch = dechire(18, 8, (0, 1.6), 1)
    f = lambda u, w_: ((u * 2 - 1) * (9.0 + 4.2 * w_), -13.0 - 3.6 * np.clip(w_ * 5, 0, 1) - 3.0 * w_ + 4.8 * np.abs(u * 2 - 1) ** 2 + .8 * pli(u * TAU * 2.5) * w_, 100 - 39 * w_ + 5.0 * np.abs(u * 2 - 1) ** 3 * w_ + .5 * ch(u) * w_ ** 4)
    o.append(pan(f, "creme", "corail", 24, 25, .5, .9, (0, 40, 80), "skirt", .30, (0, 1, 1, 1), "doubl", (.5, .3)))
    f2 = lambda u, w_: ((u * 2 - 1) * 6.0, -17.3 - 2.0 * w_ + 1.6 * np.abs(u * 2 - 1) ** 2 - 1.0 * w_ * (1 - (u * 2 - 1) ** 2), 88 - 12.5 * w_)
    o.append(pan(f2, "doubl", "corail", 10, 13, .6, .8, (0, 40, 80), "skirt", .12, (1, 1, 1, 1), None, (.5, .3)))
    for x, l, m_ in ((-3.6, 5.0, "bande"), (-1.0, 7.0, "laiton"), (1.6, 5.6, "verre"), (4.0, 6.4, "acier")):          # rouleau de gaze, ciseaux, fiole, pince
        a, b = A3(x, -18.0, 84), A3(x + .4, -18.6, 88 + l)
        o.append(tag(net(tube([a, (a + b) / 2, b], [1.1, 1.1, .9] if m_ in ("bande", "verre") else [.6, .55, .35], 7, M[m_]), 22), "skirt", .08))
    o.append(bague(tv, D, 100.0, 3.6, 0, 0, "corail", "laiton", 2.0, .8, t="pelvis", bord=.4))
    o += noeud((0, 14.0, 101.5), "corail", "creme", 1.95, "pelvis", (46, 38), 1, 4.4)
    o.append(bague(tv, D, 95.0, 1.6, 6.0, 1.1, "botte", "laiton", 2.8, .7, t="pelvis", bord=.35))
    for i, (x, y, z) in enumerate(((-15.8, -6.5, 89), (-17.4, -2.0, 88), (-17.6, 2.6, 88))):       # fioles de lune a la ceinture
        o += [tag(net(H.blob((x, y, z), (1.8, 1.8, 2.5), "lueur" if i != 1 else "verre", sub=2), 14 if i == 1 else 0), "pelvis"), tag(net(tube([(x, y, z + 2.0), (x, y, z + 4.4)], [1.0, .9], 7, M["laiton"]), 22), "pelvis"), tag(net(tube([(x, y, z + 4.2), (x * .97, y, z + 6.6)], [.5, .4], 5, M["botte"]), 22), "pelvis")]
    # Sacoche d'infirmerie et sa bandouliere
    o.append(tag(poutre([(18.6, 4.0, 98), (19.4, 4.0, 90), (19.8, 4.0, 80)], [4.0, 5.0, 4.6], [7.4, 8.0, 7.8], "botte", (0, 1, 0), 5, 14, 9, 22), "pelvis"))
    o.append(tag(poutre([(19.2, 4.0, 99.6), (22.0, 4.0, 98.0), (24.2, 4.0, 92.5), (24.4, 4.0, 88.0)], [.6], [8.3, 8.4, 8.4, 7.0], "botte", (0, 1, 0), 6, 10, 10, 22), "pelvis"))
    o += [tag(q, "pelvis") for q in cabochon((25.0, 4.0, 90.0), 1.9, 1.9, "lueur", "laiton", (1, 0, .1), .6, 10, .6)]
    P = [(17.5, 1.0, 99), *tv.onto(D, [(12, 0, 112), (4, 0, 125), (-4, 0, 137), (-9, 0, 146)], (0, -1, 0), 5.0), (-11.0, -4.0, 153.6), (-11.0, 6, 152.6), (-6, 16.0, 140), (7, 17.0, 119), (17.0, 9.0, 101)]
    o.append(ruban(P, 1.5, "botte", None, (1, 0, .3), "auto", 0, .5, .3, 60, dehors=(0, 0, 128)))
    # Jambes : chaussettes rayees, genou bande, bottines de quai
    B_ = [.28, .44, .505, .57, .635, .70, .765, .83]
    for i, (t0, t1) in enumerate(zip(B_[:-1], B_[1:])):
        R_ = [float(np.interp(t_, [.28, .5, .70, .84], [6.2, 7.2, 7.7, 7.3])) + (.22 if i % 2 else 0) for t_ in (t0, t1)]
        k.membre(fourreau(k.p, k.g, (t0 - .006, t1 + .006), ([t0, t1], R_), "laine2" if i % 2 else "laine", None, 0, 0, 6, 40, .5, .3, (0, 0), seed=i, nv=5), "calf_l")
    for q in bandage(k.vj, k.L, k.p, k.g, .88, 1.06, 4, 2.4, "bande", .6, 4):
        k.membre(q, "calf_l", "l")
    F = chausse(k, "botte", "sombre", 24, pointe_=1.0)
    sangles_nettes(k, F, (9, 14.5, 20), "corail", "laiton", .8)
    k.membre(fourreau(k.p, k.g, (.30, .44), ([.30, .37, .44], [6.9, 7.8, 7.6]), "doubl", "corail", 3, .4, 6, 40, .8, .5, (1, 1), dos=True, seed=6, nv=6), "calf_l")
    import armes
    o += [to_hand(q, -1) for q in armes.gaffe_de_lune()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal(globals())
