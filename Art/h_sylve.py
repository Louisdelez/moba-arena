"""Sylve, l'Arbaletriere des Brumes : elfe chasseuse de primes des Marches, et son renard de brume (voir CONCEPTS.md).

Lancer : blender -b --factory-startup -P Art/h_sylve.py -- croquis1 | champion1
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *

brancher(sys.modules[__name__])

TEINT = (.400, .215, .130)
CHEV, POINTE = A3(.500, .520, .450), A3(.780, .860, .740)
BRUME, NEIGE = A3(.120, .430, .350), A3(.560, .900, .780)


def motif_marches(res=512):
    """Tissage des Marches : losanges a gradins, dents de scie et rails."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    n = 24
    i, k = np.floor(x * n), np.floor(y * n)
    d = np.abs(i - n / 2 + .5) + np.abs(k - 14.5)
    A = ((d > 6.5) & (d < 8.6)) | (d < 3.6)
    A |= (np.abs(k - 14.5) < 9.6) & (np.abs((i + (k % 12) * np.sign(k - 14.5)) % 12) < 1.1) & (d > 10.5)
    A |= (k == 1) | (k == 3) | ((k == 2) & (i % 3 == 0)) | (k == 23)
    img = bpy.data.images.new("marches", res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.repeat(A.astype(np.float32)[..., None], 4, 2).ravel())
    img.update()
    return img


def chapeau():
    """Grand chapeau de route : bord large et use, calotte pincee, ruban, plume et carreaux."""
    c, L = E0 + A3(0, 3.4, 7.2), []
    dc = dechire(30, 6, (0, 1.6), 3)

    def bord(u, v):
        a = TAU * u
        r = 8.8 + (19.5 - .16 * dc(u)) * v
        rx, ry = r * (1.0 + .10 * v), r * (1.08 + .02 * v)
        z = -.4 + 7.8 * np.abs(np.sin(a)) ** 2.6 * v ** 2.0 - 2.6 * np.maximum(np.cos(a), 0) ** 2 * v ** 1.6 - 5.0 * np.maximum(-np.cos(a), 0) ** 2 * v ** 1.7 + .8 * np.sin(a * 3 + 1) * v ** 2
        return c[0] + np.sin(a) * rx, c[1] - np.cos(a) * ry, c[2] + z
    G = grille(bord, 12, 61)[:, :-1]
    L.append(coque(G, "chapeau", "cuir", tuple(c - (0, 0, 60)), .7, .9, .22, .16, 0, 60, 10, True, (0, 1, 0, 0), True, doublure="ombre", fil=(.9, .3), angle=22))

    def calotte_(u, v):
        a = TAU * u
        r = np.interp(v, [0, .12, .45, .72, .90, 1], [1.0, .985, .90, .78, .56, .04])
        z = np.interp(v, [0, .12, .45, .72, .90, 1], [0, 2.0, 8.2, 13.2, 15.6, 15.4])
        pince = np.exp(-(((a - .62) % TAU) / .42) ** 2) + np.exp(-(((-.62 - a) % TAU) / .42) ** 2) + np.exp(-((a - .62) / .42) ** 2) + np.exp(-((a - TAU + .62) / .42) ** 2)
        r = r * (1 - .24 * np.minimum(pince, 1) * sstep(.25, .8, v))
        z = z - 3.0 * np.exp(-(np.sin(a) / .5) ** 2) * sstep(.75, 1, v) * 1.0
        return c[0] + np.sin(a) * r * 9.2, c[1] - np.cos(a) * r * 10.3 + 2.4 * v ** 2, c[2] + z
    G = grille(calotte_, 14, 49)[:, :-1]
    L.append(coque(G, "chapeau", None, tuple(c), .6, .4, .1, .1, 0, 48, 16, True, (0, 0, 0, 0), angle=18))
    a = np.linspace(0, TAU, 48, endpoint=False)[None]                          # ruban
    k_ = np.linspace(1, -1, 4)[:, None]
    G = np.stack([c[0] + np.sin(a) * (9.6 - .2 * k_), c[1] - np.cos(a) * (10.7 - .2 * k_) + .1, c[2] + 2.7 + 1.7 * k_ + .5 * np.sin(a)], 2)
    L.append(coque(G, "brique", "laiton", tuple(c), .6, .4, .16, .12, -.3, 48, 4, True, (1, 1, 0, 0), angle=30))
    for i in range(5):                                                         # carreaux d'arbalete glisses dans le ruban
        a = 1.05 + i * .20
        p = c + (math.sin(a) * 10.3, -math.cos(a) * 11.4, .4)
        L += [net(tube([p, p + (0, .4, 6.0 + .6 * (i % 2))], .42, 5, M["bois"]), 22), net(pointe([p + (0, .4, 6 + .6 * (i % 2)), p + (0, .5, 7.4 + .6 * (i % 2)), p + (0, .6, 9.6 + .6 * (i % 2))], .85, .03, "lueur", 6, 5, None, [.8, 1, .03]), 12)]
    P0 = c + (-9.4, 1.5, 3.0)                                                  # deux plumes de corbeau des brumes
    for (d, l, w_, m_) in (((-.45, .80, .62), 23, 2.7, "plume"), ((-.62, .62, .40), 17, 2.2, "plume2")):
        L.append(petale(P0, d, (-.8, -.3, .6), l, w_, m_, None, .34, .3, .18, 16, 7, .3))
        L.append(net(tube([P0, P0 + unit(A3(*d)) * l * .5 + (-.5, -.2, 1.0), P0 + unit(A3(*d)) * l * .85 + (-2.4, -.6, 3.4)], [.3, .22, .06], 5, M["laiton"]), 20))
    for q in cabochon(tuple(P0 + (-.6, -1.2, 0)), 1.9, 1.9, "lueur", "laiton", (-.92, -.35, .1), .8, 9, .7):
        L.append(q)
    # Tout est penche vers l'arriere : le visage reste visible
    for q in L:
        P = getV(q) - c
        for ax, an in ((0, -11), (1, 6)):
            t = math.radians(an)
            i, j_ = ((1, 2), (2, 0))[ax]
            A_, B_ = P[:, i].copy(), P[:, j_].copy()
            P[:, i], P[:, j_] = A_ * math.cos(t) - B_ * math.sin(t), A_ * math.sin(t) + B_ * math.cos(t)
        setV(q, P + c)
    return [tag(q, "head") for q in L]


def renard():
    """Renard de brume couche sur les epaules : la tete a gauche, la queue qui part en fumee."""
    L = []
    corps_ = spline([(15, -4, 156), (12.5, 6, 157.5), (4, 13.5, 156.5), (-8, 14.5, 154), (-17, 11, 151)], 34)
    T_ = unit(np.gradient(corps_, axis=0))
    v = Vol((-24, -26, 140), (32, 26, 178), .42)
    w = v.new()
    w.add(limb([tuple(p) for p in corps_[::3]], [4.6, 5.4, 5.8, 5.6, 4.6, 3.0]))
    H0 = A3(17.5, -9.5, 160.5)                                                 # tete
    R = np.array([[math.cos(.30), math.sin(.30), 0], [-math.sin(.30), math.cos(.30), 0], [0, 0, 1]])
    e = lambda x, y, z: tuple(H0 + np.array((x, y, z)) * 1.18 @ R)
    w.add(limb([tuple(corps_[0]), e(0, 3, 0)], [4.4, 4.2]), 2.5)
    w.add(ell(e(0, 0, .3), (4.7, 5.2, 4.2)), 1.5)
    w.add(limb([e(0, -2.5, -.6), e(0, -6.0, -1.7), e(0, -8.6, -2.2)], [3.2, 1.8, 1.05]), 1.5)
    for s in (1, -1):
        w.add(ell(e(s * 3.1, -.6, -1.2), (2.4, 2.8, 2.2)), 1.2)
        w.sub(ell(e(s * 2.3, -3.9, .9), (1.2, 1.3, .8)), .5)
        for y0, z0 in ((-7, -5), (-11, -8.5)):                                 # pattes qui pendent devant l'epaule
            pass
        w.add(limb([tuple(corps_[2] + (0, -2, -2)), (15 + s * 2.6, -11.5, 152.5), (15.5 + s * 2.8, -14.5, 146.5 - s)], [2.8, 2.0, 1.7]), 1.4)
    q = v.mesh(w.D, M["crin_l"], 7000)
    tailler(q, 2.2, .8, 16, 3)
    P = getV(q)
    c = melange(np.tile(BRUME, (len(P), 1)), NEIGE, sstep(156, 151, P[:, 2]) * .8)
    loc = (P - H0) @ R.T / 1.18
    c = melange(c, NEIGE, (sstep(1.5, .2, loc[:, 2]) * sstep(6, 4, np.abs(loc[:, 0])) * sstep(3, 0, loc[:, 1])))
    c = melange(c, BRUME * .25, sstep(-7.6, -8.4, loc[:, 1]))
    c = melange(c, BRUME * .30, sstep(149.5, 146.5, P[:, 2]) * (P[:, 1] < -9))
    g_ = .0 * P[:, 0]
    set_col(q, "peint", np.concatenate([np.clip(c, 0, 1), g_[:, None]], 1).astype(np.float32))
    L.append(net(q, 20))
    for s in (1, -1):
        n = np.array((s * .62, -.78, .12)) @ R
        L += oeil_bete(e(s * 2.35, -3.1, .75), n, 1.15, "lueur", .72, .30, .5)
        b, d, h = A3(*e(s * 2.6, .8, 3.0)), unit(np.array((s * .34, .12, .93)) @ R), unit(np.array((s * .25, -.95, .1)) @ R)
        x_ = np.cross(d, h)
        f = lambda u, w_: np.moveaxis(b + d * (8.2 * w_)[..., None] + x_ * ((u * 2 - 1) * 2.7 * np.interp(w_, [0, .3, .7, 1], [.9, 1, .55, .02]))[..., None] - h * (1.6 * (1 - (u * 2 - 1) ** 2) * (1 - .6 * w_))[..., None], -1, 0)
        o_ = coque(grille(f, 10, 9), "crin_l", None, tuple(b + h * 30), .5, .3, .1, .1, 0, 7, 9, False, (0, 0, 0, 0), True, doublure="oreille_r", angle=26)
        P = getV(o_)
        k = np.clip(((P - b) @ d) / 8.2, 0, 1)
        set_col(o_, "peint", np.concatenate([melange(BRUME * 1.1, BRUME * .25, sstep(.45, .8, k)), 0 * k[:, None]], 1).astype(np.float32))
        L.append(o_)
        r = np.random.default_rng(4)
        for i in range(5):                                                     # joues
            p = A3(*e(s * 3.6, .4 + i * .8, .2 - i * .9))
            d_ = np.array((s * .7, .7, -.4)) @ R
            L.append(meche4([p, p + d_ * 2.4, p + d_ * 4.6 + (0, 0, -.8)], 1.05, NEIGE * .9, NEIGE * 1.1, 6, (.7, 1, .7, .02), dehors=(s, -.3, .3), mat="crin_l"))
    r = np.random.default_rng(9)
    for i in range(46):                                                        # poil du dos et de la nuque
        k = r.uniform(.05, .95)
        j_ = int(k * 33)
        a = r.uniform(-1.9, 1.9)
        u = unit(np.cross(T_[j_], (0, 0, 1)))
        n = u * math.sin(a) + A3(0, 0, 1) * math.cos(a)
        p = corps_[j_] + n * (4.6 if k > .1 else 4.0)
        L.append(meche4([p - T_[j_] * .5, p + T_[j_] * 2.6 + n * .9, p + T_[j_] * 5.6 + n * 1.1 - (0, 0, .8)], 1.35 * r.uniform(.8, 1.2), BRUME * r.uniform(.8, 1.4), NEIGE * r.uniform(.6, 1.0), 6, (.6, 1, .75, .02), dehors=n, mat="crin_l", ep=.4))
    Q = spline([corps_[-1], (-25, 15, 147), (-30, 25, 141), (-27, 36, 139), (-19, 43, 145), (-15, 45, 156), (-19, 44, 166)], 40)       # queue, puis fumee
    Tq = unit(np.gradient(Q, axis=0))
    for i in range(16):
        t0 = i / 16
        j_ = int(t0 * 39)
        d = Tq[j_]
        u = unit(np.cross(d, (.2, .1, 1)))
        w_ = np.cross(d, u)
        R0 = np.interp(t0, [0, .2, .55, .8, 1], [2.6, 5.0, 6.8, 4.8, 1.6])
        for k in range(8):
            a = TAU * (k + .5 * (i % 2)) / 8 + r.uniform(-.2, .2)
            n = u * math.cos(a) + w_ * math.sin(a)
            Pm = []
            for z_, h_ in ((0, .55), (.07, 1.0), (.15, 1.12), (.25, .75)):
                j2 = min(39, int((t0 + z_) * 39))
                Pm.append(Q[j2] + n * R0 * h_ + Tq[-1] * 18 * max(0, t0 + z_ - 1))
            L.append(meche4(Pm, 2.5 * np.interp(t0, [0, .3, 1], [.7, 1, .7]) * r.uniform(.8, 1.2), melange(BRUME, NEIGE, np.array([t0 * .8]))[0], NEIGE, 8, (.5, 1, .9, .6, .02), dehors=n, mat="crin_l", lueur=.95 * sstep(.35, .9, t0), ep=.4))
    for i in range(5):                                                         # flammeches de brume qui s'echappent
        p = Q[-1] + r.normal(0, 2.5, 3) + (0, 2, 1 + 1.8 * i)
        L.append(net(pointe([p, p + (r.uniform(-1, 1), .5, 2.0), p + (r.uniform(-2, 2), 1, 5.0)], 1.2 * r.uniform(.5, 1), .02, "lueur", 7, 5, None, [.05, 1, .03]), 10))
    return [tag(q, "chest") for q in L]


def champion1():
    reset()
    rig("Quinn")
    AT.MOTIFS["marches"] = motif_marches()
    mats3(poncho=((.060, .115, .062), dict(soie=1)), brique=((.360, .062, .024), dict(soie=1)), creme=((.520, .420, .290), dict(soie=1)), chapeau=((.120, .064, .038), dict(rough=.62, edge=1.6, scale=.06, ao=7, bump=.1, cavity=.9)), ombre=((.045, .026, .022), dict(soie=1)), corset=((.090, .044, .030), dict(rough=.5, edge=1.8, scale=.07, ao=6, bump=.1, cavity=.9)),
          pantalon=((.052, .058, .066), dict(soie=1)), plume=((.030, .055, .060), dict(soie=1)), plume2=((.500, .420, .300), dict(soie=1)), oreille_r=((.330, .640, .540), dict(soie=1)), papier=((.560, .470, .320), dict(soie=1)),
          laiton=((.400, .220, .060), dict(rough=.32, metal=1.0, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.9)), lamea=((.150, .170, .190), dict(rough=.26, metal=1.0, edge=2.2)), lueur=((.10, 1.0, .58), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    brode("poncho", "marches", 17.0, (.600, .470, .290), (1.5, 18.6), .0, .92, .4)
    brode("creme", "feuilles", 6.0, (.33, .24, .15), None, .0, .5)
    M["crin_l"].diffuse_color = (.4, .7, .6, 1)
    bd.PLANS.clear()
    bd.PLANS.update(poncho=8.0, chapeau=6.0, corset=5.0, creme=4.5, pantalon=6.0, brique=5.0)
    o = []
    k = Chair(o, "femme", {"chest": 1.02, "neck": 1.02, "upper": 1.04, "fore": 1.04, "mi": 1.04, "thigh": 1.03, "shin": 1.03})
    v, T = tete4(k, TEINT, dict(menton=(0, .25, 1.05), menton2=(-.55, .2, 1.0), angle=(-.65, 0, .90), arcade=(0, .50, .20), racine=(0, .35, 0), nez=(0, .65, .55), base_nez=(0, .30, .45), aile=(-.22, .20, .40), pommette=(.15, -.30, .10), joue=(.20, -.25, .30), bouche=(-.15, 0, .55), levre=(0, -.15, .55), front=(0, -.20, 0), coin_ext=(.22, 0, .22), oreille=(-.2, 0, 0)), 14000, 1.05, pointu=12.0, oreilles=(.95, .42, .10),
                 iris=(.20, .62, .30), iris_g=None, sourcil=A3(.30, .30, .25), levres=(.340, .085, .075), fard=(.050, .110, .080), cils=True, fronce=.22, epais=.62, taches=70,
                 marques=[([(1.2, -.9), (3.6, -1.7), (6.2, -1.1)], [.06, .20, .02], (.62, .86, .70), .92, True), ([(1.6, -1.9), (3.6, -2.6), (5.4, -2.2)], [.05, .15, .02], (.62, .86, .70), .85, True), ([(0, 1.2), (0, -.8), (0, -2.0)], [.03, .16, .02], (.62, .86, .70), .85, False)])
    T.append(tag(tailler(crane_cheveux(v, CHEV * .75, 7.6, 2.2, -7.4, .8, .3, 4.5, gonfle=.6), 2.4, .8), "head"))
    cap = v.nu - 1.0
    r = np.random.default_rng(8)
    for s, x0, x1, x2, l, w_ in ((1, 1.0, 5.6, 7.6, 15, 1.7), (1, 2.6, 7.2, 8.8, 10, 1.4), (-1, -.2, 4.6, 7.4, 13, 1.8), (-1, 1.6, 6.6, 8.6, 19, 1.5), (1, .2, 3.6, 5.6, 7, 1.2), (-1, 3.0, 7.8, 9.2, 9, 1.3)):          # meches qui encadrent le visage
        T.append(tag(meche4([E0 + (s * x0, -6.8, 8.6), E0 + (s * x1, -7.8, 5.4), E0 + (s * x2, -6.8, -.6), E0 + (s * (x2 - .4), -7.0, -l * .6), E0 + (s * (x2 - 1.8), -8.6, -l)], w_, CHEV * r.uniform(.8, 1.1), POINTE, 12, (.4, 1, 1, .75, .03), vrille=s * .3), "head"))
    for i in range(13):                                                        # nuque
        a = (i - 6) / 6
        d = [(a * .8, .55, .55), (a * .95, .70, 0), (a * .85, .85, -.55)]
        q = sur_crane(v, cap, d, .2, 1.4)
        T.append(tag(meche4(np.vstack([q, [E0 + (a * 7.8, 9.0 - 2.5 * abs(a), -13), E0 + (a * 7.0 - 1.0, 9.5 - 2 * abs(a), -19 - 3 * r.random())]]), 2.1 * r.uniform(.8, 1.15), CHEV * r.uniform(.65, 1.05), POINTE, 12, (.4, 1, 1, .85, .03)), "hair"))
    A = spline([E0 + (-6.0, 4.6, -5), E0 + (-9.4, -.5, -12), E0 + (-10.5, -9.0, -20), E0 + (-9.0, -13.4, -32), E0 + (-8.0, -14.4, -47)], 40)       # tresse sur l'epaule droite
    q = np.linspace(0, 1, 40)
    for d in range(3):
        a = q * 4.2 * TAU + d * TAU / 3
        w = np.interp(q, [0, .2, .85, 1], [.8, 1, .85, .6])
        T.append(tag(tailler(meche3(A + np.stack([np.cos(a) * 1.55 * w, np.sin(a) * 1.0 * w, 0 * a], 1), 2.0, CHEV * (.85 + .18 * d), POINTE, 50, (.8, 1, 1, 1, .95, .85, .6), .62, axe=(-9, -7, 999)), 1.6, .6, 18), "chest"))
    e = A[-1]
    for z, m_ in ((0, "laiton"), (-1.6, "brique")):
        T.append(tag(net(tube([e + (0, 0, 1.4 + z), e + (0, 0, z)], [1.9, 1.9], 9, M[m_]), 25), "chest"))
    for i in range(5):
        T.append(tag(meche4([e, e + (.9 * math.cos(i * 1.3), .7 * math.sin(i * 1.3), -5), e + (.5 * math.cos(i), -.3, -10.5 - i % 3)], 1.3, CHEV, POINTE, 7, (.5, 1, .9, .5, .03), axe=(-9, -7, 999)), "chest"))
    for s in (1, -1):                                                          # anneaux d'oreille
        for x, y, z in ((9.6, 6.5, 5.6), (11.2, 8.0, 7.2)):
            pass
    T += chapeau()
    T += renard()
    log("tete")
    tv, D = k.vt, k.T
    # Peau visible : gorge, bras gauche, mains
    o.append(tag(k.peau(TRONC, lambda p: (p[:, 2] > 130) & (p[:, 2] < 151), teint=TEINT, nom="gorge"), "auto"))
    q = k.peau(BRAS + AVANT, None, teint=TEINT, nom="bras")
    apply_mod(q, "DECIMATE", ratio=.6)
    o.append(tag(net(q, 24), "auto"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        q = k.peau(MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, teint=TEINT, nom="main")
        apply_mod(q, "DECIMATE", ratio=.6)
        o.append(tag(net(q, 24), t))
    # Chemise courte, corset de cuir lace
    corsage(k, D, lambda a: 141.0 - 6.5 * np.exp(-(a / .40) ** 2) + 5 * (np.abs(a) > 1.2) * sstep(1.2, 1.8, np.abs(a)), lambda a: 118.0 + 0 * a, "creme", "brique", .5, .4, 0, .1, None, .5, lisse=.7)
    corsage(k, D, lambda a: 127.5 - 5.0 * np.exp(-(a / .26) ** 2) + 3.4 * np.exp(-((np.abs(a) - .62) / .32) ** 2), lambda a: 98.0 - 5.5 * np.exp(-(a / .30) ** 2), "corset", "laiton", .9, .8, .4, .6, (.7, .34), .7, "belly")
    for z in (102.5, 107.5, 112.5, 117.5):
        for s in (1, -1):
            P = tv.onto(D, [(s * 2.3, 0, z + 1.8), (0, 0, z)], (0, -1, 0), 2.3)
            o.append(tag(net(tube([P[0], (P[0] + P[1]) / 2 + (0, -.2, 0), P[1]], .40, 5, M["creme"]), 22), "belly"))
            o.append(tag(net(H.blob(tuple(P[0]), (.75, .55, .75), "laiton", sub=1), 20), "belly"))
    # Poncho : releve sur l'epaule droite, long a gauche
    dc = dechire(40, 9, (0, 3.0), 4)

    def poncho(u, w_, plus=0.0):
        a = TAU * u - PI                                                       # 0 = devant, + = gauche
        g = .5 + .5 * np.sin(a + .15)                                          # 1 a gauche, 0 a droite
        L_ = 17 + 30 * g ** 1.3 + 5.0 * np.maximum(np.cos(a), 0) ** 8 + 9.0 * np.maximum(-np.cos(a), 0) ** 3 + plus * (dc(u) * .5)
        s_ = w_ * L_                                                           # longueur de tissu depuis le col
        fx, fy = np.interp(s_, [0, 6, 14, 24, 52], [8.0, 13.5, 21.5, 27.5, 37.5]), np.interp(s_, [0, 6, 14, 24, 52], [8.4, 12.6, 15.8, 17.0, 20.0])
        z = np.interp(s_, [0, 6, 14, 24, 52], [152.0, 150.0, 144.5, 135.5, 108.5])
        q = pli(a * 9 + .9 * np.sin(a * 2 + 1)) * np.interp(s_, [0, 10, 52], [.1, .5, 2.0])
        zf = z - 2.0 * np.cos(a) ** 2 * sstep(4, 20, s_) * 1.6
        return np.sin(a) * (fx + q), -.6 - np.cos(a) * (fy + q), zf
    G = grille(lambda u, w_: poncho(u, w_, 1.0), 26, 97)[:, :-1]
    q = coque(G, "poncho", "brique", (0, 0, 110), .6, 1.1, .2, .16, 0, 92, 22, True, (1, 1, 0, 0), True, doublure="ombre", angle=24)
    o.append(tag(q, "poncho", lambda P: .30 * np.clip((140 - P[:, 2]) / 34, 0, 1)))
    for i in range(33):                                                        # franges
        u = (i + .5) / 33
        p = np.array([float(x) for x in poncho(np.array(u), np.array(.985), 1.0)])
        d = unit(p * (1, 1, 0))
        o.append(tag(net(tube([p, p + d * .5 - (0, 0, 2.6), p + d * .3 - (0, 0, 5.6 + (i % 3) * .5)], [.42, .55, .62], 4, M["creme" if i % 4 else "brique"]), 22), "poncho", .34))
    o.append(tag(col_montant(149.5, 156.0, 9.8, 8.6, "brique", None, .8, 0, h=lambda u: 1.0 * np.sin(u * TAU * 3)), "neck"))
    c0 = np.array([float(x) for x in poncho(np.array(.5 - .035), np.array(.30))]) + (0, -1.0, 0)
    o += [tag(x, "chest") for x in cabochon(tuple(c0), 2.6, 2.6, "lueur", "laiton", (0, -1, .35), 1.0, 10, .9)]      # broche : une roue de train
    for i in range(8):
        a = i * TAU / 8
        o.append(tag(net(tube([c0 + (math.cos(a) * 2.8, -.3, math.sin(a) * 2.8), c0 + (math.cos(a) * 4.8, 0, math.sin(a) * 4.8)], [.5, .32], 4, M["laiton"]), 20), "chest"))
    # Bras droit : gant long et bandes ; bras gauche : brassard a carreaux
    k.membre(fourreau(k.c, k.b + (k.a - k.b) * .22, (-.05, 1), ([-.05, .05, .4, .8, 1], [3.9, 4.0, 5.4, 6.2, 6.6]), "cuir", "laiton", 4, .35, 20, 40, .5, .7, (0, 1), fronce=((.74, .08, 40, .5),), seed=4, nv=18), "auto", "r")
    for q in bandage(k.vb, k.A, k.c, k.b, .16, .62, 5, 1.5, "creme", 1.1, 3):
        k.membre(q, "lowerarm_l", "r")
    lames_bras(k, "corset", "laiton", .10, .92, 2, .7, 2.0, pt=2.2, fil=(.5, .3))
    d_, f_, l_ = repere(k.c, k.b)
    ex = unit(A3(.62, .62, .48) - d_ * (A3(.62, .62, .48) @ d_))
    sd = np.cross(d_, ex)
    for i in range(4):
        p = k.c + (k.b - k.c) * .24 + ex * 6.6 + sd * (i - 1.5) * 1.9
        k.membre(net(tube([p, p + d_ * 9], .55, 5, M["bois"]), 22), "lowerarm_l", "l")
        k.membre(net(pointe([p, p - d_ * 1.4, p - d_ * 4.4], 1.0, .03, "lueur", 6, 5, None, [.8, 1, .03]), 12), "lowerarm_l", "l")
    # Ceintures, primes roulees, etui
    o.append(bague(tv, D, 97.5, 2.5, 1.2, .8, "cuir", "laiton", 2.0, .8, t="pelvis", bord=.4))
    o.append(bague(tv, D, 92.0, 2.2, 5.5, 1.35, "corset", "laiton", 3.2, .8, t="pelvis", bord=.4))
    p = tv.onto(D, [(0, 0, 97.4)], (0, -1, 0), 3.2)[0]
    o += [tag(x, "pelvis") for x in boucle4(p, (0, -1, 0), (1, 0, 0), 4.0, 3.2, "laiton", .6)]
    TH = np.linspace(-1.5, 1.5, 11)
    for th in TH:                                                              # carreaux dans la ceinture basse
        z = 92.0 + 5.5 * math.sin(th + 1.35)
        q_ = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), np.array([[th]]), np.array([[(z - 70) / 90]]), 4.9, 30, 0)[0, 0]
        o += [tag(net(tube([q_ + (0, 0, 3.6), q_ - (0, 0, 2.6)], .75, 5, M["bois"]), 22), "pelvis"), tag(net(pointe([q_ + (0, 0, 3.4), q_ + (0, 0, 4.6), q_ + (0, 0, 7.2)], 1.05, .03, "laiton", 6, 5, None, [.8, 1, .03]), 14), "pelvis")]
    for i, (x, y, z, rz) in enumerate(((-15.5, -7.0, 88, 20), (-17.5, -3.5, 87, -14), (-14.0, -10.0, 86, 8))):            # avis de recherche roules
        a, b = A3(x - .8 * i, y, z + 7), A3(x, y - .5, z - 7)
        o += [tag(net(tube([a, b], 1.7, 8, M["papier"]), 25), "pelvis"), tag(net(tube([a * .55 + b * .45, a * .45 + b * .55], 2.0, 8, M["brique"]), 25), "pelvis")]
    # Jambieres de cuir ouvertes (chaps), pantalon ajuste, cuissardes a eperons
    k.membre(fourreau(k.g + (0, 0, -4), k.h + (.4, 0, 0), (0, 1), ([0, .10, .35, .70, 1], [6.1, 6.7, 8.2, 9.6, 9.9]), "pantalon", None, 3, .25, 24, 44, fronce=((.10, .08, 46, .5), (.86, .08, 36, .5)), seed=3, nv=22))
    ch = dechire(14, 4, (.2, 2.6), 1)

    def chap(u, w_):
        a = -.35 + 3.0 * u
        t = 1.02 - .62 * w_ * (1 + .02 * ch(u))
        P = k.g + (k.h - k.g) * t[..., None]
        rr = np.interp(t, [.35, .7, 1.02], [10.4, 11.4, 12.4]) + .5 * pli(a * 5) * w_
        return P[..., 0] + np.sin(a) * rr, P[..., 1] - np.cos(a) * rr, P[..., 2]
    k.membre(coque(grille(chap, 18, 25), "corset", "laiton", tuple((k.g + k.h) / 2), .7, .8, .26, .18, -.3, 22, 16, False, (1, 1, 1, 1), True, fil=(.6, .3), angle=24), "thigh_l")
    for t in (.62, .86):
        p = k.g + (k.h - k.g) * t + (11.6, 1.5, 0)
        k.membre(net(H.blob(tuple(p), (1.0, 1.6, 1.6), "laiton", sub=2), 22), "thigh_l")
    F = chausse(k, "cuir", "sombre", 48, pointe_=1.10)
    jambiere(k, F, "corset", "laiton", 13, 45, 1.35, 1.2, .9, 8.0, .8, fil=(.55, .32))
    sangles_nettes(k, F, (12, 22, 32), "sombre", "laiton", .95)
    p = k.p + (0, 6.6, 0)                                                      # eperons
    k.membre(net(tube([(p[0] - 4, p[1] - 3, 7), (p[0], p[1] + 2.0, 7.4), (p[0] + 4, p[1] - 3, 7)], [.5, .7, .5], 5, M["laiton"]), 22), "foot_l")
    c_ = A3(p[0], p[1] + 5.4, 7.8)
    for i in range(8):
        a = i * TAU / 8
        k.membre(net(pointe([c_, c_ + (0, math.cos(a) * 1.4, math.sin(a) * 1.4), c_ + (0, math.cos(a) * 3.0, math.sin(a) * 3.0)], .55, .03, "laiton", 5, 4, None, [.8, 1, .03]), 14), "foot_l")
    k.membre(net(tube([(p[0], p[1] + 1.6, 7.4), c_], [.7, .6], 5, M["laiton"]), 22), "foot_l")
    import armes
    o += [to_hand(q, -1) for q in armes.renarde()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal(globals())
