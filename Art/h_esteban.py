"""Esteban, le Torero des Ombres : habit de lumiere noir et or terni, cape cramoisie devoree d'ombre au bras gauche, epee fine (CHAMPIONS_60.md, 64).

Lancer : pool.ps1 'h_esteban:croquis64' | 'h_esteban:champion64' | 'h_esteban:arme64'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from h_hagen import *

brancher(sys.modules[__name__])

SQUELETTE = "Manny"
TEINT = (.500, .285, .175)
JAIS, JAISC = A3(.016, .012, .014), A3(.085, .055, .055)


def image_volutes(res=1024):
    """Broderie d'or de Tlaccan : spirales carrees, soleils et epis, repetee sans couture."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    A = np.zeros_like(x)
    aa = 2.2 / res

    def put(cx, cy, r, f):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                u, w = (x - cx - dx) / r, (y - cy - dy) / r
                A[:] = np.maximum(A, np.clip(.5 - f(u, w) * r / aa, 0, 1))
    for cx, cy, s in ((.25, .25, 1), (.75, .75, -1)):                                # spirale a pans carres
        def sp(u, w, s=s):
            m = np.maximum(np.abs(u), np.abs(w))
            a = np.arctan2(w, u * s) / TAU
            d = np.abs(((m * 3.6 - a) % 1) - .5) - .19
            return np.maximum(np.maximum(d / 3.6, m - .92), .06 - m)
        put(cx, cy, .215, sp)
    for cx, cy in ((.75, .25), (.25, .75)):                                         # soleil a douze rayons
        def so(u, w):
            r, a = np.hypot(u, w), np.arctan2(w, u)
            b = np.abs((a * 12 / TAU + 40) % 1 - .5)
            return np.minimum(np.minimum(np.abs(r - .36) - .05, r - .16), np.maximum(b * .35 - .16 * np.clip((.95 - r) / .45, 0, 1), np.maximum(.48 - r, r - .95)))
        put(cx, cy, .215, so)
    for cx, cy in ((.5, .5), (0, 0), (.5, 0), (0, .5)):                             # grains
        put(cx, cy, .030, lambda u, w: np.hypot(u, w) - 1)
    return image_motif("volutes", A)


def matieres_():
    matieres()
    acier_("fer_h", (.070, .062, .070), rough=.36, lo=.50, hi=2.1, edge=2.2, bump=.08, scale=.06)
    acier_("orv", (.400, .235, .075), rough=.32, lo=.45, hi=1.85, edge=2.1, scale=.05, ao=6, bump=.08)
    braise_("cram", (1.0, .026, .050))
    braise_("cram2", (1.0, .34, .26))
    for n, c in (("cram", (1, .12, .20, 1)), ("cram2", (1, .6, .6, 1)), ("orv", (.62, .42, .18, 1))):
        M[n].diffuse_color = c


def estoc():
    """Estoc de matador : lame etroite a gouttiere de lumiere, pointe courbee, garde en cornes de taureau, pommeau de cramoisi."""
    L = []
    C = [(0, 0, 9), (0, 0, 45), (0, .1, 90), (0, .7, 116), (0, 2.6, 135)]
    W = [(0, 3.2), (.06, 2.3), (.5, 1.85), (.80, 1.5), (.93, 1.1), (1, 0)]
    co = lambda q: [(t, q * v) for t, v in ((0, 1), (.70, 1), (.86, .3), (.9, 0), (1, 0))]
    L += tranche(C, W, W, [(0, 1.5), (.6, 1.15), (1, .1)], [(-1, 0, "tranchant"), (-.60, .85, "fer_c" if "fer_c" in M else "orv"), (co(-.34), 1.0, "cram"), (0, .55, "cram"), (co(.34), 1.0, "fer_c" if "fer_c" in M else "orv"), (.60, .85, "tranchant"), (1, 0, None)], 70, angle=18)
    # Ricasso d'or
    L += tranche([(0, 0, 8), (0, 0, 14), (0, 0, 27)], [(0, 4.4), (.35, 3.8), (1, 0)], [(0, 4.4), (.35, 3.8), (1, 0)], [(0, 2.1), (1, 1.0)], [(-1, .3, "orv"), (-.5, 1, "fer_h"), (.5, 1, "orv"), (1, .3, None)], 14, angle=16)
    # Garde : deux cornes qui remontent
    for s in (1, -1):
        L.append(net(pointe([(0, 0, 7.4), (0, s * 5.5, 6.2), (0, s * 11.5, 8.0), (0, s * 14.5, 13.5), (0, s * 12.8, 19.5)], 1.75, .05, "orv", 16, 9, None, [1.05, 1.1, 1.0, .72, .03]), 24))
        L.append(net(tube([(0, s * 4.6, 6.3), (0, s * 5.6, 6.2)], [2.1, 2.1], 9, M["fer_h"]), 20))
        L.append(net(tube([(0, s * 9.4, 6.9), (0, s * 10.2, 7.3)], [2.0, 1.95], 9, M["cram"]), 20))
        L.append(net(tube(spline(np.array([(0, s * 6.0, 5.0), (0, s * 8.0, -.5), (0, s * 6.4, -7.0), (0, s * 1.6, -10.2)], float), 14), [.62] * 14, 7, M["orv"]), 24))     # branches de garde
        L += [net(q, 20) for q in cabochon((s * 2.2, 0, 7.4), 1.9, 1.9, "cram2", "orv", (s, 0, 0), .8, 12, .6)]
    L.append(tailler(H.blob((0, 0, 7.2), (2.7, 4.2, 2.7), "orv", sub=3), 2.2, .8))
    poignee(L, -9.5, 5.4, 1.55, "cape_c" if "cape_c" in M else "cuir", "orv", 1.45, .85)
    bagues(L, [(-9.6, 1.1, 2.3)], "orv", seg=8)
    L.append(tailler(H.blob((0, 0, -12.6), (2.4, 2.4, 2.4), "cram", sub=2), 2.0, .8))
    for i in range(5):
        a = i * TAU / 5
        d = A3(math.cos(a), math.sin(a), 0)
        L.append(net(pointe([d * 1.6 + (0, 0, -9.8), d * 2.9 + (0, 0, -12.6), d * 1.3 + (0, 0, -15.8)], .72, .05, "orv", 7, 5, None, [1, .9, .1]), 16))
    L += gland((0, 0, -16.0), 11.0, "cape_c" if "cape_c" in M else "cuir", "orv", 1.15, (.1, -.25, -1))
    return L


arme_seule = estoc


def banderille(p, d, L_, n=9, q=5):
    """Dard de bois habille de papier frise, pointe d'acier."""
    p, d = A3(*p), unit(d)
    o = [net(tube([p, p + d * L_], [.75, .75], 7, M["bois"]), 22), net(pointe([p + d * L_, p + d * (L_ + 3.0), p + d * (L_ + 8.0)], 1.3, .05, "fer_h", 5, 5, None, [.7, 1, .03]), 14), net(tube([p + d * (L_ - .8), p + d * (L_ + .4)], [1.25, 1.25], 8, M["orv"]), 20)]
    u = unit(np.cross(d, (.2, 1, .1)))
    w = np.cross(d, u)
    g = np.random.default_rng(int(abs(p[0]) * 10))
    for i in range(n):
        c = p + d * (2.0 + (L_ - 9) * i / (n - 1))
        for j_ in range(q):
            a = j_ * TAU / q + i * .6
            e = u * math.cos(a) + w * math.sin(a)
            o.append(meche4([c + e * .5, c + e * 2.2 - d * .8, c + e * 3.1 - d * g.uniform(2.2, 3.4)], .95, (.42, .020, .045) if i % 3 else (.56, .40, .17), (.70, .060, .100) if i % 3 else (.74, .58, .30), 4, (.7, 1.1, .5), dehors=tuple(e), ep=.3))
    return o


def montera():
    """Coiffe de torero : tambour de laine noire frisee, deux cornes tronquees sur les cotes, bandeau d'or."""
    L = []
    c0 = E0 + A3(0, 1.6, 6.3)

    def f(u, w):
        a = TAU * u
        k = np.abs(np.sin(a)) ** 5
        r = np.interp(w, [0, .12, .5, .82, .95, 1], [1.0, 1.05, 1.02, .98, .80, .02])
        z = np.interp(w, [0, .12, .5, .82, .95, 1], [0, .8, 3.8, 6.6, 7.4, 7.5])
        return np.sin(a) * 8.6 * r * (1 + .07 * k), -np.cos(a) * 10.0 * r, z - 1.3 * k * np.sin(w * PI) * 0 + .8 * np.cos(a) * (1 - w)
    G = grille(f, 12, 49)[:, :-1]
    L.append(coque(G, "laine_n", None, (0, 0, -8), .7, .5, .1, .1, 0, 48, 12, True, (0, 0, 0, 0), angle=30))
    a = np.linspace(0, TAU, 41)
    for z, r, m_, e in ((.5, 1.06, "orv", .42), (1.9, 1.07, "cram", .26)):
        L.append(net(tube(np.stack([np.sin(a) * 8.7 * r * (1 + .07 * np.abs(np.sin(a)) ** 5), -np.cos(a) * 10.1 * r, z + .8 * np.cos(a) * (.94 if z < 1 else .80)], 1), [e] * 41, 6, M[m_]), 22))
    g = np.random.default_rng(5)
    for i in range(62):                                                            # laine frisee
        t, w = g.uniform(0, TAU), g.uniform(.24, .97)
        p = A3(*[float(x) for x in f(np.array(t / TAU), np.array(w))])
        e = unit(A3(math.sin(t), -math.cos(t), .9 if w > .8 else .15))
        L.append(net(H.blob(tuple(p + e * .12), tuple(g.uniform(1.05, 1.60, 3)), "laine_n", sub=1), 80))
    for s in (1, -1):                                                              # les deux lobes de la montera
        L.append(tailler(H.blob((s * 9.0, .6, 3.4), (3.9, 5.2, 3.5), "laine_n", sub=3), 3.0, .6))
        for i in range(16):
            e = unit(A3(s * g.uniform(.2, 1), g.normal() * .8, g.normal() * .8))
            L.append(net(H.blob(tuple(A3(s * 9.0, .6, 3.4) + e * (3.4, 4.7, 3.0)), tuple(g.uniform(.95, 1.35, 3)), "laine_n", sub=1), 80))
        L += [net(q, 22) for q in cabochon((s * 12.7, -.6, 3.0), 1.5, 1.5, "cram", "orv", (s, -.25, 0), .6, 10, .55)]
    R = rot(-7, 0, 3).T
    for q in L:
        setV(q, getV(q) @ R + c0)
        tag(q, "head")
    return L


def cheveux(v, cap):
    """Cheveux plaques, favoris nets, petit chignon bas noue de cramoisi, une meche echappee."""
    q = crane_cheveux(v, JAIS, 6.2, 1.8, -7.4, .7, 0, 5.0, gonfle=.35)
    apply_mod(q, "DECIMATE", ratio=.32)
    T = [tag(tailler(q, 2.2, .85), "head")]
    r = np.random.default_rng(64)
    for i in range(12):
        a = -2.0 + 4.0 * i / 11
        D_ = [(math.sin(a) * .98, -math.cos(a) * .9, .42 - .16 * abs(a)), (math.sin(a) * .9, .35 - math.cos(a) * .4, .15), (math.sin(a) * .45, 1.0, -.35), (math.sin(a) * .08, 1.0, -.62)]
        T.append(tag(meche4(sur_crane(v, cap, D_, .1, 1.0, n=7), 2.3 * r.uniform(.8, 1.15), JAIS * r.uniform(.9, 1.9), JAISC * r.uniform(.6, 1.0), 9, (.35, 1, 1, .85, .4), ep=.42), "head"))
    n0 = sur_crane(v, cap, [(0, 1.0, -.60)] * 2, 2.4, 2.4, n=2)[0]
    T.append(tag(tailler(H.blob(tuple(n0 + (0, 1.0, 0)), (2.5, 2.3, 2.7), "crin", sub=3), 1.8, .8), "head"))
    set_col(T[-1], "peint", np.tile((*JAIS * 1.4, 0), (len(T[-1].data.vertices), 1)).astype(np.float32))
    a = np.linspace(0, TAU, 17)
    T.append(tag(net(tube(np.stack([n0[0] + np.cos(a) * 2.2, n0[1] - .8 + 0 * a, n0[2] + np.sin(a) * 2.4], 1), [.55] * 17, 6, M["cram"]), 22), "head"))
    for s, l in ((1, 13), (-1, 10)):
        T.append(ruban([n0 + (s * .4, .2, -1.8), n0 + (s * 1.6, 1.6, -5), n0 + (s * 2.4, 1.8, -l)], .85, "cape_c", None, (1, 0, 0), "hair", .5, .3, .3, 12, [.6, 1, 1], dehors=(0, 0, 160)))
        for i in range(3):                                                         # favoris
            T.append(tag(meche4([E0 + (s * 7.6, -1.0 - 1.1 * i, 2.6), E0 + (s * 7.7, -1.5 - 1.0 * i, -1.0), E0 + (s * 7.2, -2.4 - .8 * i, -5.2 + i)], 1.05, JAIS * 1.2, JAISC * .8, 7, (.8, 1, .7, .03), dehors=(s, -.25, 0), ep=.35), "head"))
    T.append(tag(meche4([E0 + (2.2, -8.2, 7.4), E0 + (3.8, -10.2, 6.2), E0 + (5.0, -9.6, 3.0), E0 + (4.6, -9.0, .8)], .85, JAIS * 1.6, JAISC, 9, (.6, 1, .8, .4, .03)), "head"))
    return T


def moustache():
    T = []
    for s in (1, -1):                                                             # fine, relevee au bout
        for i in range(3):
            T.append(tag(meche4([E0 + (s * .35, -9.15, -5.0 - .16 * i), E0 + (s * 1.7, -9.0, -5.5 - .20 * i), E0 + (s * 3.1, -8.2, -5.6 - .10 * i), E0 + (s * 4.3, -7.6, -4.7 + .15 * i)], .32, JAIS * (1.1 + .3 * i), JAISC, 9, (.6, 1, .8, .5, .03), dehors=(s * .3, -1, .1), ep=.6), "head"))
    for x, l in ((-.45, 1.5), (0, 2.3), (.45, 1.5)):                               # mouche au menton
        T.append(tag(meche4([E0 + (x, -8.7, -9.1), E0 + (x * .8, -9.1, -9.9), E0 + (x * .4, -8.9, -9.5 - l)], .42, JAIS * 1.2, JAISC, 6, (.7, 1, .7, .05), dehors=(0, -1, 0)), "head"))
    return T


def champion64():
    reset()
    rig("Manny")
    mats3(noir_s=S_((.034, .026, .036)), noir_v=S_((.056, .040, .052)), ivoire=S_((.560, .500, .420)), cape_c=S_((.470, .012, .040)), cape_o=S_((.130, .010, .036)), bas=S_((.420, .030, .060)), laine_n=S_((.030, .025, .030)), cuirn=CUIR_((.045, .028, .030)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    acier_("fer_c", (.300, .290, .320), rough=.26, lo=.60, hi=1.7)
    taches()
    image_volutes()
    brode("noir_v", "volutes", 11.5, (.400, .235, .080), None, .85, .95, rug=.32)
    brode("noir_s", "volutes", 15.0, (.150, .085, .036), None, .6, .75, rug=.4)
    brode("cape_c", "taches", 34.0, (.42, .36, .46), None, .0, .85, ton=True)
    brode("cape_c", "volutes", 13.0, (.480, .270, .080), (2.6, 12.0), .75, .9, rug=.34)
    brode("cape_o", "taches", 20.0, (2.6, 1.4, 1.6), None, .0, .55, ton=True)
    M["crin"].diffuse_color = (.06, .045, .05, 1)
    for n, c in (("noir_v", (.20, .14, .12, 1)), ("noir_s", (.11, .09, .11, 1)), ("cape_c", (.62, .05, .10, 1)), ("laine_n", (.09, .08, .09, 1))):
        M[n].diffuse_color = c
    bd.PLANS.clear()
    bd.PLANS.update(cape_c=9.4, noir_v=7.4, cape_o=10.5)
    o = []
    k = Chair(o, "homme", {"chest": 1.10, "clav": 1.10, "spine": 1.0, "pelvis": .98, "neck": 1.08, "upper": 1.10, "fore": 1.08, "mi": 1.12, "hand": 1.02, "thigh": 1.10, "shin": 1.10, "foot": 1.0, "toes": 1.0})
    v, T = tete4(k, TEINT, dict(menton=(0, -.25, -.15), menton2=(-.05, -.15, 0), angle=(.30, 0, .10), arcade=(.05, -.25, -.05), racine=(0, .10, 0), nez=(0, -.25, -.20), base_nez=(0, -.10, -.05), aile=(.05, 0, 0), pommette=(.45, -.30, .10), joue=(-.20, .15, 0), bouche=(0, 0, 0), levre=(0, -.10, 0)), 14000, 1.04,
                 iris=(.300, .130, .050), sourcil=JAIS, levres=(.400, .160, .130), poil=JAIS, barbe=.22, fronce=.16, epais=1.35, cils=True, regard=(.05, -.05), fard=(.120, .030, .050),
                 marques=[([(4.2, -2.4), (5.4, -3.6), (5.9, -5.4)], [.03, .15, .03], (.72, .43, .32), .95, False), ([(1.8, -3.0), (2.7, -4.4), (3.0, -5.8)], [.02, .07, .02], (.28, .13, .09), .7, True)])
    crane_rase(T[0], JAIS * 1.5, .8)
    T += cheveux(v, v.nu - .9) + moustache() + montera()
    T.append(tag(anneau_(E0 + (-8.0, 2.0, -3.9), (0, 1, 0), (0, 0, 1), 1.0, .26, "orv", 13, 5), "head"))
    log("tete")
    tv, D = k.vt, k.T
    av = lambda P, e=1.6: tv.onto(D, P, (0, -1, 0), e)
    dos = lambda P, e=1.6: tv.onto(D, P, (0, 1, 0), e)
    # Chemise d'ivoire, col et jabot, cravate cramoisie ; gilet cache sous la veste
    o.append(chairm_(k, TRONC, lambda p: p[:, 2] > 150, TEINT, "auto", .4, nom="gorge", gonfle=.35))
    o.append(repere_etoffe(chairm_(k, TRONC, lambda p: (p[:, 2] < 157) & (p[:, 2] > 88) & (np.hypot(p[:, 0], p[:, 1] - 1) > 6.2), TEINT, "auto", .45, "ivoire", "chemise", .8)))
    o.append(tag(col_montant(148.0, 154.5, 9.3, 8.2, "ivoire", None, .8, .5, h=lambda u: 1.0 * np.abs(np.cos(PI * u)) ** 6), "neck"))
    for i in range(7):                                                             # jabot plisse
        x = (i - 3) * 1.15
        P = av([(x, 0, 144), (x * 1.1, 0, 137), (x * 1.15, 0, 129), (x * .9, 0, 121)], 1.6 + .5 * (i % 2))
        o.append(ruban(P, .80, "ivoire", None, (1, .4 * (-1) ** i, 0), "chest", 0, .35, .3, 18, dehors=(0, 0, 130)))
    P = av([(0, 0, 146.5), (.2, 0, 140), (-.2, 0, 130), (.1, 0, 120)], 2.9)
    o.append(ruban(P, 1.25, "cape_c", None, (1, 0, 0), "chest", 0, .5, .3, 26, [.55, .8, 1.15, 1.3], dehors=(0, 0, 130)))
    o.append(tag(tailler(H.blob(tuple(P[0] + (0, -.5, .6)), (1.7, 1.3, 1.5), "cape_c", sub=2), 1.4, .7), "neck"))
    # Chaquetilla : veste courte, rigide, brodee d'or, ouverte
    q, G = veste_(tv, D, "noir_v", "orv", "cape_c", 152.5, 113.0, lambda w: np.interp(w, [0, .10, .45, .85, 1], [.60, .50, .46, .60, .78]), 1.6, lambda w: .3 + 1.3 * np.sin(np.clip(w, 0, 1) * PI * .9), 4, .22, ourlet=lambda u: 3.0 * np.abs(np.sin(u * PI)) ** 6 * 0 - 3.2 * np.exp(-((u - .5) / .12) ** 2), seed=2, fil=(1.0, .40), bord=1.35, ep=1.0, n=24, m=72, nu=58)
    o.append(q)
    for j_, s in ((0, 1), (-1, -1)):                                                # boutons et brandebourgs a glands
        for i, w in enumerate((8, 12, 16, 20)):
            p = G[w, j_] + rayon_(G[w, j_]) * 1.6 + (s * .9, 0, 0)
            o += tags([net(H.blob(tuple(p), (1.05, .8, 1.05), "orv", sub=2), 22)], "chest")
            for t in (.0, 1.0):
                e = p + A3(s * (3.0 + t), .4, .6 - 2.2 * t)
                o.append(tag(net(tube(av([tuple(p), tuple((p + e) / 2 + (0, 0, .7)), tuple(e)], 3.0), .34, 5, M["orv"]), 24), "chest"))
            o += tags(gland(tuple(p + A3(s * .4, -.4, -.9)), 4.6, "orv", "cram", .55), "chest")
    # Manches de la veste : droite entiere ; la gauche disparait sous la cape
    for c_ in "r":
        k.membre(fourreau(k.b, k.a, (0, .97), ([0, .15, .45, .70, .88, .97], [6.6, 7.0, 7.3, 7.7, 7.9, 7.0]), "noir_v", "orv", 3, .3, 20, 44, .8, 1.0, (0, 0), fronce=((.10, .10, 34, .6),), dos=True, seed=5, nv=18), "auto", c_)
        k.membre(fourreau(k.c, k.b, (.20, 1.02), ([.20, .35, .70, 1.02], [5.3, 5.7, 6.6, 6.8]), "noir_v", "orv", 3, .25, 18, 42, .8, 1.1, (1, 0), fronce=((.92, .08, 34, .6),), dos=True, seed=8, nv=16), "lowerarm_l", c_)
    for c_ in "lr":
        k.membre(fourreau(k.c, k.b, (.08, .27), ([.08, .14, .27], [5.7, 6.0, 5.0]), "ivoire", None, 9, .7, 8, 48, .4, .4, (0, 0), dos=True, seed=11, nv=7), "lowerarm_l", c_)
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        o.append(chairm_(k, MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, TEINT, t, .6, nom="main"))
    # Epaulettes (hombreras) : dome d'or cisele, corne courte, longue frange
    for c_ in "lr":
        f_, S, nn_ = epauliere_(k, c_, 2, 6.6, "noir_v", "orv", None, 1.02, 8.4, -6.0, 1.2, 1.20, 1.2, 1.1)
        for i in range(17):
            u_ = .04 + .92 * i / 16
            p = f_(u_, 7.6, .8)
            q = f_(u_, 9.2, .8)
            d = unit(unit(q - p) + (0, 0, -.9))
            e = unit(p - (S - nn_ * 8))
            k.membre(meche4([p, p + d * 3.2 + e * .7, p + d * (7.2 + (i % 2))], .72, (.30, .175, .055), (.56, .37, .14), 5, (.8, 1.1, .6), dehors=tuple(e), ep=.7), "pad_l", c_)
        p0 = f_(.5, -.5, 1.4)
        e = unit(p0 - (S - nn_ * 12))
        k.membre(net(pointe([p0 - e * 1.0, p0 + e * 4.6, p0 + e * 8.6 + (1.0, 0, 2.6), p0 + e * 10.4 + (.4, 0, 6.6)], 2.6, .05, "orv", 13, 9, None, [1.15, .9, .6, .03]), 22), "pad_l", c_)
        k.membre(net(tube([p0 + e * 1.2, p0 + e * 2.2], [2.9, 2.75], 11, M["cram"]), 20), "pad_l", c_)
        for u_ in (.18, .82):
            for q in cabochon(tuple(f_(u_, 0, 1.6)), 1.5, 1.5, "cram", "orv", tuple(e), .7, 10, .6):
                k.membre(net(q, 22), "pad_l", c_)
    # Ceinture de soie large, taleguilla (culotte) a bande d'or, bas cramoisis, zapatillas
    TH = np.linspace(-PI, PI, 60, endpoint=False)[None]
    W = np.linspace(0, 1, 18)[:, None]
    Z = 111.5 + .8 * np.sin(TH + 1) - 15.0 * W
    G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 170), TH, (Z - 70) / 100, 2.0, 34, .9)
    G = G + (unit(G * (1, 1, 0) + (0, 1.2, 0)) * (.9 * np.abs(np.sin((W * 3.0 + .12 * np.sin(TH + .8)) * PI)) ** .7)[..., None])
    o.append(tag(coque(G, "cape_c", "orv", (0, -1, 104), .7, .8, .24, .16, 0, 64, 18, True, (1, 1, 0, 0), True, angle=24), "pelvis"))
    n0 = av([(-8.5, 0, 101)], 3.8)[0]                                               # bouts de la ceinture, sur la hanche droite
    o.append(tag(tailler(H.blob(tuple(n0), (2.7, 2.3, 2.6), "cape_c", sub=3), 2.2, .7), "pelvis"))
    onds = lambda P: .32 * np.clip((100 - P[:, 2]) / 50, 0, 1) ** 1.3
    for l, w, x, sd in ((44, 3.7, -2.4, 0), (31, 3.1, 2.8, 1)):
        P = [n0 + (0, -.6, 0), n0 + (x * .5, -2.6, -l * .26), n0 + (x, -4.6, -l * .62), n0 + (x * 1.4, -5.4, -l)]
        o.append(ruban(P, w, "cape_c", "orv", (1, -.15, 0), "skirt", onds, .5, .55, 26, [.45, .85, 1, 1.06], vrille=.22 * (-1) ** sd, dehors=(0, 0, 70)))
        for i in range(5):
            o += [tag(q, "skirt", onds) for q in gland(tuple(P[-1] + ((i - 2) * w * .42, 0, .4)), 5.4, "orv", "cram", .5)]
    p = av([(0, 0, 105)], 3.4)[0]
    o += tags([net(q, 22) for q in cabochon(tuple(p), 3.2, 3.0, "fer_h", "orv", (0, -1, 0), 1.2, 14, 1.0)] + [net(q, 22) for q in cabochon(tuple(p + (0, -1.0, 0)), 1.3, 1.3, "cram2", "orv", (0, -1, 0), .6, 10, .4)], "belly")
    for s in (1, -1):                                                             # cornes de la boucle
        o.append(tag(net(pointe([p + (s * 2.6, -.4, 0), p + (s * 5.4, .2, -.4), p + (s * 7.4, 1.0, 1.4), p + (s * 7.2, 1.0, 4.2)], .95, .05, "orv", 11, 7, None, [1, .95, .7, .03]), 20), "belly"))
    k.membre(fourreau(k.g + (0, 0, -6.5), k.h + (.4, 0, 0), (0, 1), ([0, .08, .30, .62, 1], [6.4, 6.9, 8.0, 9.7, 10.4]), "noir_s", "orv", 5, .45, 28, 48, .5, 1.0, (0, 0), fronce=((.10, .10, 36, .9), (.86, .10, 30, .7)), seed=3, nv=24))
    o.append(repere_etoffe(chairm_(k, TRONC, lambda p: (p[:, 2] < 101) & (p[:, 2] > 80), TEINT, "auto", .4, "noir_s", "taille", 1.2)))
    for i in range(9):                                                             # bande d'or sur la couture
        t = i / 8
        c = k.h + (k.g + A3(0, 0, -3) - k.h) * (.02 + .96 * t)
        c = c + A3(np.interp(t, [0, .4, 1], [11.6, 10.2, 7.6]), .3, 0)
        q = [net(x, 22) for x in cabochon(tuple(c), 1.9, 2.6, "noir_v" if i % 2 else "cram", "orv", (1, 0, 0), .6, 8, .65)]
        for x in q:
            k.membre(x, "auto")
    F = chausse(k, "bas", "sombre", 41, 0, 1.0)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .2, .9, np.maximum(vj.Z - 7.6 - .10 * vj.Y - 2.6 * np.exp(-((vj.Y - 4) / 5) ** 2) + 5.0 * np.exp(-((vj.Y + 5.5) / 3.2) ** 2), .02 - vj.Z), "cuirn", 2200, .3), 2.6, .8), "foot_l")
    k.membre(tailler(plaque(vj, F, .1, 1.2, np.maximum(vj.Z - 1.8, .02 - vj.Z), "sombre", 1000, .3), 3.0, .6), "foot_l")
    p = vj.onto(F, [(k.p[0] + .6, 0, 6.4)], (0, -1, 0), 1.4)[0]
    for s in (1, -1):                                                             # noeud de soulier
        k.membre(net(pointe([p, p + (s * 1.6, -.4, 1.0), p + (s * 3.4, .4, .6)], 1.3, .1, "cape_c", 7, 6, None, [.35, 1.2, .5]), 20), "foot_l")
    k.membre(net(H.blob(tuple(p + (0, -.4, .2)), (.8, .7, .8), "orv", sub=2), 22), "foot_l")
    for z0, w_ in ((42.6, 1.4),):                                                  # jarretiere a glands (machos)
        TH = np.linspace(-PI, PI, 32, endpoint=False)[None]
        T_ = (z0 + np.linspace(w_, -w_, 5)[:, None] - k.p[2]) / (k.g[2] - k.p[2])
        G = enroule(vj, F, k.p, k.g, TH, T_, 1.0, 18, 1.0, True)
        k.membre(coque(G, "noir_v", "orv", tuple(k.g), .7, .45, .2, .14, -.2, 32, 4, True, (1, 1, 0, 0), angle=26), "calf_l")
        c = G[2, 24] + A3(.8, -.2, -.6)
        for dx, l in ((0, 9.5), (.9, 7.5)):
            for q in gland(tuple(c + A3(0, dx * 1.8, 0)), l, "orv", "cram", .95):
                k.membre(q, "calf_l")
    for s_ in (.2, .5, .8):                                                        # baguette brodee sur le bas
        P = vj.onto(F, [(30, k.p[1] - 1.0, 12 + 26 * (s_ - .12)), (30, k.p[1] - 1.0, 12 + 26 * (s_ + .12))], (1, 0, 0), .35)
        k.membre(net(tube([P[0], (P[0] + P[1]) / 2 + (.2, 0, 0), P[1]], [.05, .40, .05], 5, M["orv"]), 20), "calf_l")
    # Banderilles croisees dans le dos
    for s, x0 in ((1, -13), (-1, 13)):
        for q in banderille((x0, 17.5 + s * 1.4, 158), (s * .42, .02, -1), 48, 8, 4):
            o.append(tag(q, "chest"))
    for z, w_ in ((134, 9.5),):
        P = dos([(-w_, 0, z + 3), (0, 0, z), (w_, 0, z + 3)], 3.0) + (0, 2.6, 0)
        o.append(ruban(P, 1.6, "cuirn", "orv", (0, 0, 1), "chest", 0, .7, .4, 20, dehors=(0, 0, 130)))
    # La cape : jetee sur l'epaule gauche, enroulee deux fois autour du bras, elle tombe jusqu'aux mollets et finit en ombre
    a, b, c = k.a, k.b, k.c
    A_ = spline(np.array([a + (-3.0, 0, 4.0), a + (3.0, 0, -1.0), (a + b) / 2, b, (b + c) / 2, c, c + unit(c - b) * 9]), 60)
    TA = unit(np.gradient(A_, axis=0))
    r = np.random.default_rng(9)
    TH = np.linspace(-PI, PI, 52, endpoint=False)[None]
    ss = np.linspace(0, 1, 40)[:, None]

    def drape(ss, TH, extra=0.0):
        """Etoffe jetee sur le bras : plis francs en biais, et le poids du tissu qui pend dessous."""
        ii = np.clip(ss + .035 * np.sin(TH + .6), 0, 1) * 59
        P = np.stack([np.interp(ii, np.arange(60), A_[:, j_]) for j_ in range(3)], 2)
        d = np.stack([np.interp(ii, np.arange(60), TA[:, j_]) for j_ in range(3)], 2)
        f = np.array((0, -1.0, 0)) - d * (-d[..., 1:2])
        f /= np.linalg.norm(f, axis=2)[..., None]
        l = np.cross(d, f)
        n_ = f * np.cos(TH)[..., None] + l * np.sin(TH)[..., None]
        s = ss + 0 * TH
        R = np.interp(s, [0, .12, .35, .62, .85, 1], [11.0, 12.4, 11.2, 10.0, 8.4, 7.4])
        t = s * 7.6 + TH / TAU * 1.0 + .22 * np.sin(TH * 2 + s * 5)
        k = np.abs(((t + .5) % 1) * 2 - 1)                                         # crete vive, creux large
        R = R - .5 + 2.7 * k ** 1.5 * (.55 + .45 * np.sin(TH * 1.0 + s * 5) ** 2)
        b_ = np.clip(-n_[..., 2], 0, 1) ** 1.5                                     # le dessous du bras s'alourdit
        G = P + n_ * (R + extra)[..., None]
        G[..., 2] -= b_ * (3.0 + 5.5 * np.sin(np.clip(s, 0, 1) * PI) ** .8 + 1.2 * np.sin(s * 14 + TH))
        return G
    o.append(tag(coque(drape(ss, TH)[::-1], "cape_c", "orv", tuple(A_[30]), .7, 1.0, .25, .15, 0, 50, 28, True, (1, 0, 0, 0), True, angle=24), "auto"))
    sp = np.linspace(.10, .93, 70)                                                 # le galon d'or fait deux fois le tour du bras
    for dph, m_, w_ in ((0, "orv", .75), (.24, "cape_o", 1.5)):
        Q = drape(sp[:, None], (dph + sp * TAU * 2.1 - .9)[:, None], .55)[:, 0]
        c_ = np.stack([np.interp(sp * 59, np.arange(60), A_[:, j_]) for j_ in range(3)], 1)
        o.append(tag(net(tube(Q, w_ * .55, 5, M[m_]), 24), "auto"))
    dh = dechire(34, 11, (2.0, 13.0), 6)

    def chute(u, w):
        """Le grand pan : attache le long du bras, du dos de l'epaule au poignet, il s'evase en tombant."""
        s = u
        x = np.interp(s, [0, .22, .5, .78, 1], [15.0, 23.0, 34.0, 45.5, 53.0])
        y = np.interp(s, [0, .22, .5, .78, 1], [13.5, 10.5, 8.0, -4.0, -17.5])
        z = np.interp(s, [0, .22, .5, .78, 1], [148.0, 143.0, 125.0, 111.0, 103.0])
        long_ = np.interp(s, [0, .22, .5, .78, 1], [126, 124, 106, 90, 76]) - dh(u) * 1.0
        q = pli(u * 6.2 * PI + .9 * np.sin(u * 5) + .8 * w)
        ev = w ** 1.1
        return x + (5.0 + 15.0 * (s - .30)) * ev + .6 * q * w, y + np.interp(s, [0, .22, .5, .78, 1], [9.0, 5.0, 0, 3.5, 7.5]) * ev + 2.2 * (1 - .40 * s) * q * (.15 + .85 * w ** .8), z - long_ * w
    ondc = lambda P: .85 * np.clip((140 - P[:, 2]) / 110, 0, 1) ** 1.1
    q = pan(chute, "cape_c", "orv", 24, 56, .6, 1.4, (45, 90, 90), "cape", ondc, (0, 1, 1, 1), "cape_o", (1.6, .5), 52, 20)
    o.append(q)

    def ombre_(u, w):
        """La doublure d'ombre depasse et s'effiloche sous l'ourlet."""
        x, y, z = chute(u, np.clip(.42 + w * .66, 0, 1.08))
        return x + .8 * np.sin(u * 19) * w, y + 2.7 - .4 * w, z - 7.0 * np.abs(np.sin(u * 23.0 + 1.0)) ** 3 * w
    o.append(pan(ombre_, "cape_o", None, 16, 60, .4, .5, (45, 90, 90), "cape", ondc, (0, 0, 0, 0), None, None, 48, 10))
    for i in range(15):                                                            # langues d'ombre a la pointe rouge
        u = .03 + .94 * i / 14
        p = A3(*[float(x) for x in chute(np.array(u), np.array(1.0))])
        l = r.uniform(7, 15)
        d = A3(r.normal() * 1.2, r.normal() * 1.2, 0)
        e = unit(A3(.5, -.9, 0))
        o.append(tag(meche4([p + (0, 0, 6), p + (0, -.4, 0), p + d - (0, 0, l * .55), p + d * 2.4 - (0, 0, l)], 2.5, (.030, .006, .016), (.52, .015, .045), 8, (.55, 1.0, .8, .45, .02), dehors=tuple(e), ep=.22), "cape", ondc))
    # Agrafe d'or : tete de taureau stylisee sur l'epaule
    p = a + A3(-2.0, -11.5, 6.0)
    o += tags(tranche([p + (0, -1.0, 4.0), p + (0, -1.6, 0), p + (0, -1.0, -5.6)], [(0, 3.4), (.4, 3.0), (1, 1.0)], [(0, 3.4), (.4, 3.0), (1, 1.0)], [(0, 1.1), (.5, 1.6), (1, .8)], [(-1, .1, "orv"), (-.4, 1, "fer_h"), (.4, 1, "orv"), (1, .1, None)], 12, nrm=(0, -1, 0), angle=16), "chest")
    for s in (1, -1):
        o.append(tag(net(pointe([p + (s * 2.6, -1.0, 3.0), p + (s * 6.6, -1.4, 3.6), p + (s * 8.2, -1.6, 7.4)], 1.15, .05, "orv", 10, 7, None, [1, .85, .03]), 20), "chest"))
        o += tags([net(q, 22) for q in cabochon(tuple(p + (s * 1.5, -2.4, 1.0)), .75, .6, "cram2", None, (s * .3, -1, 0), .4, 8)], "chest")
    o += [to_hand(q, -1) for q in estoc()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
