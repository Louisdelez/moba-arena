"""Ignara, la Derniere Braise : femme de verre fume nee dans le dernier four de Sahr-Vey (voir CONCEPTS.md).

Lancer : blender -b --factory-startup -P Art/h_ignara.py -- croquis2 | champion2
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *

brancher(sys.modules[__name__])

VERRE, VERRE2 = A3(.030, .024, .040), A3(.110, .060, .085)
FEU, OR = A3(1.0, .20, .015), A3(1.0, .56, .08)


def fissures(P, pas=9.0, seed=3, ep=.42):
    """Reseau de fissures en volume : bords de cellules tirees au hasard. Rend (proximite 0..1, numero de cellule)."""
    g = np.random.default_rng(seed)
    lo, hi = P.min(0) - pas, P.max(0) + pas
    n = np.ceil((hi - lo) / pas).astype(int)
    G = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing="ij"), -1).reshape(-1, 3)
    C = lo + (G + g.uniform(.05, .95, G.shape)) * pas
    d1, d2, k1 = np.full(len(P), 1e9), np.full(len(P), 1e9), np.zeros(len(P), int)
    for q in np.array_split(np.arange(len(P)), len(P) // 3000 + 1):
        D = np.linalg.norm(P[q][:, None] - C[None], axis=2)
        k = np.argpartition(D, 1, 1)[:, :2]
        a, b = np.take_along_axis(D, k[:, :1], 1)[:, 0], np.take_along_axis(D, k[:, 1:], 1)[:, 0]
        m = a > b
        d1[q], d2[q], k1[q] = np.minimum(a, b), np.maximum(a, b), np.where(m, k[:, 1], k[:, 0])
    return d2 - d1, k1


def verre(o, chaleur, pas=9.0, seed=3, ep=.55, fin=2):
    """Chair de verre fume : plaques sombres, bords clairs, et le feu dans les fentes. chaleur(P) = 0..1, la ou ca brule."""
    if fin:
        apply_mod(o, "SUBSURF", levels=fin - 1, render_levels=fin - 1, subdivision_type="SIMPLE") if fin > 1 else None
    P = getV(o)
    r = np.random.default_rng(seed)
    a = r.uniform(-.9, .9, (6, 3))
    t = np.stack([np.sin(P @ q + i) for i, q in enumerate(a)], 1)
    d, k = fissures(P + t[:, :3] * .55, pas, seed)
    h = np.clip(chaleur(P), 0, 1)
    ouv = ep * (.25 + 1.9 * h)
    f = sstep(ouv, ouv * .35, d) * (h > .04)
    bord = sstep(ouv * 3.2, ouv * 1.2, d) * (1 - f)
    ton = .55 + .9 * r.random(int(k.max()) + 1)[k]
    c = VERRE[None] * ton[:, None]
    c = melange(c, VERRE2, .35 * (.5 + .5 * t[:, 3]))
    c = c + bord[:, None] * A3(.30, .055, .015) * (.3 + h[:, None])
    c = melange(c, FEU, f)
    c = melange(c, OR, f * sstep(ouv * .30, 0, d) * h)
    N = getN(o)
    setV(o, P - N * (f * .16)[:, None])
    set_col(o, "peint", np.concatenate([np.clip(c, 0, 1), (f > .5).astype(float)[:, None]], 1).astype(np.float32))
    if len(P) > 4000:
        apply_mod(o, "DECIMATE", ratio=.72)
    return o


def flammes(L, base, n, seed, mats=("feu", "or_feu"), l=(8, 17), w=2.0, dirs=None, t="head"):
    """Langues de verre en fusion taillees a la serpe."""
    g = np.random.default_rng(seed)
    for i in range(n):
        p, d = base(i, n)
        d = unit(d)
        s = unit(np.cross(d, g.normal(size=3)))
        q = g.uniform(*l)
        w_ = w * g.uniform(.7, 1.25)
        for k, (m, e) in enumerate(((mats[0], 1.0), (mats[1], .56))):
            o = pointe([p, p + d * q * .32 * e + s * 1.2, p + d * q * .68 * e - s * 1.1, p + d * q * e + s * .7 + (0, 0, 1.0)], w_ * (1 - .32 * k), .03, m, 10, 6, (s, .62), [.75, 1.1, .75, .35, .02], 16)
            if k:
                setV(o, getV(o) + unit(p * (1, 1, 0) - A3(0, 3, 0)) * .75)
            L.append(tag(o, t))
    return L


def champion2():
    reset()
    rig("Quinn")
    mats3(cuivre=((.420, .150, .062), dict(rough=.30, metal=1.0, edge=2.0, scale=.05, ao=5, bump=.05, cavity=.9)), laiton=((.420, .240, .065), dict(rough=.32, metal=1.0, edge=1.9, scale=.05, ao=5, bump=.05, cavity=.9)), sable=((.560, .400, .235), dict(soie=1)), garance=((.330, .030, .030), dict(soie=1)), safran=((.600, .260, .030), dict(soie=1)),
          suie=((.040, .030, .036), dict(soie=1)), bande=((.480, .380, .270), dict(soie=1)), feu=((1.0, .20, .015), dict(glow=1)), or_feu=((1.0, .50, .06), dict(glow=1)), fumee=((.070, .040, .062), dict(laque=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)), cuirv=((.130, .055, .036), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)))
    brode("garance", "ecailles", 7.0, (.62, .33, .08), (2.4, 15), .5, .85, 5.0)
    brode("sable", "asanoha", 6.0, (.36, .20, .10), (1.8, 8), .0, .7, 2.0)
    M["crin_l"].diffuse_color = (.10, .06, .08, 1)
    bd.PLANS.clear()
    bd.PLANS.update(garance=7.0, sable=6.0, suie=6.0, cuivre=5.0, cuirv=5.0)
    o = []
    k = Chair(o, "femme", {"chest": 1.0, "neck": .98, "spine": .97, "upper": 1.0, "fore": 1.0, "mi": 1.0})
    teint = tuple(VERRE * 2.2)
    v, T = tete4(k, teint, dict(menton=(0, .15, .75), menton2=(-.60, .15, .75), angle=(-.60, 0, .75), arcade=(0, .40, .20), racine=(0, .30, 0), nez=(0, .45, .35), base_nez=(0, .20, .25), aile=(-.25, .20, .25), pommette=(.25, -.45, .25), joue=(-.10, -.05, .20), levre=(0, -.25, .30), bouche=(-.05, 0, .30), coin_ext=(.25, 0, .35), front=(0, -.2, 0)), 15000, 1.03,
                 iris=tuple(OR), iris_g=tuple(OR), brillant=2, sourcil=FEU * .9, levres=(.420, .100, .035), fard=(.260, .040, .015), cils=True, fronce=.30, epais=.70,
                 marques=[([(3.2, -.9), (3.5, -2.6), (3.1, -4.6), (3.6, -7.0)], [.05, .13, .10, .03], tuple(FEU), 1, False, .95), ([(3.5, -2.6), (5.2, -3.6), (6.4, -3.2)], [.10, .08, .02], tuple(FEU), 1, False, .95), ([(-1.4, 8.6), (-1.9, 6.0), (-1.2, 4.2), (-2.4, 2.9)], [.12, .14, .10, .02], tuple(FEU), 1, False, .95), ([(-1.9, 6.0), (-4.2, 5.2), (-5.8, 5.9)], [.10, .08, .02], tuple(FEU), 1, False, .95),
                          ([(-4.6, -1.6), (-5.0, -3.4), (-4.2, -5.2)], [.02, .10, .02], tuple(FEU), 1, False, .95), ([(.3, -8.2), (.5, -9.4), (.1, -11)], [.03, .09, .02], tuple(FEU), 1, False, .95)])
    M["chair"].diffuse_color = (.09, .06, .08, 1)
    # Cou : meme verre que le corps
    cou = T[-1]
    cou.data.materials.clear()
    cou.data.materials.append(M["crin_l"])
    verre(cou, lambda P: .30 + .25 * np.sin(P[:, 0] * .5 + P[:, 2] * .3), 5.0, 4, .40, 2)
    # Couronne de verre en fusion : cheveux qui coulent vers le haut et l'arriere
    T.append(tag(tailler(crane_cheveux(v, VERRE * 2.4, 7.0, 2.2, -7.2, .8, 0, 4.5, gonfle=.7), 2.4, .85), "head"))
    r = np.random.default_rng(5)
    cap = v.nu - 1.0
    for rg, (nb, y0, z0, l, inc) in enumerate(((7, -.95, .70, 15, .95), (8, -.62, .95, 21, 1.25), (8, -.15, 1.1, 24, 1.5), (7, .40, .95, 20, 1.75), (6, .85, .45, 15, 2.1), (6, 1.0, -.05, 12, 2.5), (5, .95, -.50, 9, 2.8))):
        for i in range(nb):
            x = (-.86 + 1.72 * i / (nb - 1)) * (1 - .06 * rg)
            q = sur_crane(v, cap, [(x, y0 + .3 * x * x, z0 - .32 * abs(x) ** 1.5), (x * 1.05, y0 + .22 + .3 * x * x, z0 - .20 * abs(x) ** 1.5)], -.2, .8, n=3)
            d = unit(A3(x * .85, .20 + .30 * rg, 1.35 - .32 * rg))
            e = q[-1]
            l_ = l * r.uniform(.75, 1.2) * (1 - .30 * abs(x))
            s_ = A3(r.uniform(-1, 1), r.uniform(-1, 1), 0)
            P = np.vstack([q, [e + d * l_ * .35 + s_ * .7, e + d * l_ * .70 + (0, 2.6, 0) - s_ * 1.3, e + d * l_ + (0, 4.6, 1.0) + s_ * .8]])
            chaud = (i + rg) % 3
            c0, c1 = (VERRE * 2.6, FEU) if chaud == 0 else (A3(.22, .035, .012), OR) if chaud == 1 else (VERRE * 2.0, A3(.55, .09, .01))
            T.append(tag(meche4(P, 2.0 * r.uniform(.75, 1.25), c0, c1, 11, (.55, 1.05, 1.0, .70, .02), dehors=unit(d * (.3, -1, .2) + (0, -.4, .2)), ep=.62, vrille=r.uniform(-.7, .7), mat="crin_l", lueur=.98 if chaud < 2 else .6), "head"))
    n_, a_ = 9, np.linspace(-1.25, 1.25, 9)                                       # diademe de souffleur : cercle de cuivre et larmes de verre
    TH = np.linspace(-PI, PI, 48, endpoint=False)[None]
    kk = np.linspace(1, -1, 4)[:, None]
    Z = 8.0 + 1.05 * kk + 1.3 * np.exp(-(TH / .5) ** 2) - .9 * np.abs(np.sin(TH)) ** 2
    G = enroule(v, cap, E0 + A3(0, 1.0, -10), E0 + A3(0, 1.0, 14), TH, (Z + 10) / 24, 1.5, 18, .8, True)
    T.append(tag(coque(G, "cuivre", "laiton", tuple(E0 + (0, 1, 6)), .55, .35, .16, .12, -.3, 48, 4, True, (1, 1, 0, 0), angle=26), "head"))
    for i, a in enumerate(a_):
        z = 8.4 + 1.3 * math.exp(-(a / .5) ** 2) - .9 * math.sin(a) ** 2
        p = enroule(v, cap, E0 + A3(0, 1.0, -10), E0 + A3(0, 1.0, 14), np.array([[a]]), np.array([[(z + 10) / 24]]), 2.4, 18, 0)[0, 0]
        n = unit((p - E0) * (1, 1, .1))
        big = 1.45 if i == 4 else 1.0
        T += [tag(q, "head") for q in cabochon(tuple(p), .85 * big, 1.25 * big, "or_feu" if i % 2 == 0 else "feu", "laiton", n, .6 * big, 10, .4)]
        T.append(tag(net(pointe([p + (0, 0, 1.3 * big), p + (0, .2, 3.2 * big), p + (0, .8, 6.0 * big)], .55 * big, .03, "laiton", 6, 5, None, [1, .7, .03]), 16), "head"))
    for s in (1, -1):                                                             # boucles d'oreille : gouttes de verre
        p = E0 + (s * 7.7, 2.2, -2.4)
        T += [tag(net(tube([p, p + (0, 0, -2.2)], .20, 5, M["laiton"]), 20), "head"), tag(net(pointe([p + (0, 0, -2.0), p + (0, 0, -4.4), p + (0, 0, -6.0)], 1.05, .05, "feu", 8, 7, None, [.05, 1, .5]), 14), "head")]
    log("tete")
    # Corps de verre : chaleur au coeur et aux mains, froid ailleurs
    coeur = A3(3.0, -9, 134)
    main_g, main_d = np.array(j("hand", 1), float), np.array(j("hand", -1), float)

    def chaleur(P):
        a = np.exp(-(np.linalg.norm(P - coeur, axis=1) / 13) ** 2)
        b = np.exp(-(np.minimum(np.linalg.norm(P - main_g, axis=1), np.linalg.norm(P - main_d, axis=1)) / 20) ** 2)
        g = .5 + .5 * np.sin(P @ A3(.11, .07, .09) + 1)
        return np.clip(.10 + 1.1 * a + .85 * b + .34 * g ** 3, 0, 1)
    tv, D = k.vt, k.T
    q = k.peau(TRONC, lambda p: (p[:, 2] < 151) & (p[:, 2] > 117), "crin_l", nom="tronc")
    o.append(tag(net(verre(q, chaleur, 8.0, 3, .50, 2), 22), "auto"))
    q = k.peau(BRAS + AVANT, lambda p: (p[:, 0] < 0) | (p[:, 2] > 124), "crin_l", nom="bras")
    o.append(tag(net(verre(q, chaleur, 7.0, 6, .50, 2), 22), "auto"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        q = k.peau(MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, "crin_l", nom="main")
        o.append(tag(net(verre(q, chaleur, 3.6, 7, .30, 1), 22), t))
    q = k.peau(CUISSE + TIBIA, lambda p: (p[:, 2] < 92) & (p[:, 2] > 20), "crin_l", nom="jambes")
    o.append(tag(net(verre(q, lambda P: np.clip(.16 + .5 * (.5 + .5 * np.sin(P @ A3(.13, .10, .08))) ** 2, 0, 1), 8.5, 9, .50, 2), 22), "auto"))
    # Eclats de verre qui poussent a l'epaule droite, comme une fleur de four
    S = np.array(j("upperarm", -1), float) + A3(-.5, 0, 3.0)
    g = np.random.default_rng(11)
    for i in range(13):
        a, b = g.uniform(0, TAU), g.uniform(.15, 1.05)
        d = unit(A3(-.75, 0, .85) + A3(math.cos(a) * .55, math.sin(a) * 1.15, math.cos(a) * .75) * b)
        l = g.uniform(13, 27) * (1.25 - .5 * b)
        w_ = g.uniform(2.2, 3.9)
        q = net(pointe([S + d * 2, S + d * l * .5, S + d * l], w_, .06, "fumee", 5, 5, None, [1.0, .92, .04], 10), 10)
        o.append(tag(q, "pad_r"))
        o.append(tag(net(pointe([S + d * 3 + (0, -w_ * .7, 0), S + d * l * .5 + (0, -w_ * .72, 0), S + d * l * .8 + (0, -w_ * .3, 0)], .45, .03, "feu", 5, 4), 0), "pad_r"))
    # Buste : tablier de souffleuse en cuir et cuivre, une seule bretelle ; foyer ouvert sur le coeur
    corsage(k, D, lambda a: 139.0 - 8.0 * np.exp(-(a / .30) ** 2) - 7.0 * sstep(.9, 1.7, np.abs(a)) + 1.5 * np.sin(a), lambda a: 120.0 + 0 * a, "garance", "laiton", 1.0, .55, .2, .2, (.6, .32), .7, lisse=.9)
    corsage(k, D, lambda a: 122.5 - 3.5 * np.exp(-(a / .30) ** 2) + 2.8 * np.exp(-((np.abs(a) - .65) / .34) ** 2), lambda a: 99.0 - 7.0 * np.exp(-(a / .34) ** 2), "cuirv", "cuivre", .8, .8, .5, .5, (.7, .34), .8, "belly")
    p = tv.onto(D, [(coeur[0], 0, coeur[2])], (0, -1, 0), 1.0)[0]                      # hublot du four
    o += [tag(x, "chest") for x in cabochon(tuple(p), 3.4, 3.4, "or_feu", "cuivre", (.15, -1, .05), 1.3, 12, 1.1)]
    for i in range(8):
        a = i * TAU / 8 + .2
        q = p + A3(math.cos(a) * 4.1, .1, math.sin(a) * 4.1)
        o.append(tag(net(H.blob(tuple(q), (.6, .6, .6), "laiton", sub=1), 20), "chest"))
        o.append(tag(net(tube([p + A3(math.cos(a) * 4.8, 0, math.sin(a) * 4.8), p + A3(math.cos(a + .1) * (6.8 + 2 * (i % 2)), .8, math.sin(a + .1) * (6.8 + 2 * (i % 2)))], [.45, .03], 4, M["feu"]), 0), "chest"))
    for s in (1,):                                                                 # bretelle de cuir et clous
        P = np.concatenate([tv.onto(D, [(s * 9.6, 0, z) for z in (136, 141, 146)], (0, -1, 0), 1.4), [(s * 10.5, -1.5, 151.5), (s * 10, 6, 150.5), (s * 8, 11.0, 143), (s * 5, 12.0, 130)]])
        o.append(ruban(P, 2.4, "cuirv", "cuivre", (1, 0, 0), "chest", 0, .6, .4, 28, dehors=(0, 0, 130)))
    # Col-collier : plastron de plaques de cuivre battu
    for i in range(9):
        a = (i - 4) * .30
        c0 = A3(math.sin(a) * 10.4, -.4 - math.cos(a) * 9.6, 149.5 - 1.6 * math.cos(a))
        d = unit(A3(math.sin(a) * .85, -math.cos(a) * .75, -.75))
        o.append(tag(petale(c0, d, (math.sin(a), -math.cos(a), .9), 8.8 - 1.0 * abs(i - 4) * .5, 2.4, "cuivre" if i % 2 else "laiton", None, .10, .5, .20, 8, 5), "chest"))
        o += [tag(x, "chest") for x in cabochon(tuple(c0 + d * 3.2 + unit(A3(math.sin(a), -math.cos(a), .8)) * .9), .8, 1.0, "feu", None, (math.sin(a), -math.cos(a), .8), .4, 8)]
    o.append(tag(col_montant(148.5, 153.5, 9.6, 7.6, "cuivre", "laiton", .6, 1.2, h=lambda u: 1.6 * np.sin(PI * u)), "neck"))
    # Bras gauche : grand gant de souffleur en cuir brule ; bras droit : bracelets de cuivre
    k.membre(fourreau(k.c + (k.b - k.c) * .02, k.b + (k.a - k.b) * .30, (0, 1), ([0, .08, .35, .70, .90, 1], [4.6, 5.0, 6.6, 7.4, 8.2, 9.8]), "cuirv", "cuivre", 4, .45, 22, 44, .8, 1.0, (0, 1), fronce=((.58, .10, 34, .7),), dos=True, seed=4, nv=18), "auto", "l")
    q = k.peau(MAIN, lambda p: p[:, 0] > 0, "cuirv", nom="gant")
    setV(q, getV(q) + getN(q) * .42)
    apply_mod(q, "DECIMATE", ratio=.35)
    o.append(tag(net(q, 26), "hand_l"))
    for t in (.16, .30, .44):
        k.membre(fourreau(k.c, k.b, (t - .04, t + .04), ([0, 1], [4.5, 5.6]), "cuivre", "laiton", 0, 0, 4, 30, .6, .35, (1, 1), nv=3), "lowerarm_l", "r")
    k.membre(fourreau(k.b, k.a, (.30, .46), ([.3, .46], [5.3, 5.6]), "cuivre", "laiton", 0, 0, 5, 30, .6, .4, (1, 1), nv=4), "upperarm_l", "r")
    # Epaule gauche : cape courte de feutre brule, agrafee
    dc = dechire(26, 3, (0, 4.0), 3)

    def mante(u, w_):
        th = .95 + 2.75 * u                                                         # de l'epaule gauche au dos : le coeur de braise reste visible
        a = th - PI / 2
        L_ = 34 + 10 * np.sin(u * PI) - .8 * dc(u)
        s_ = w_ * L_
        fx, fy = np.interp(s_, [0, 6, 14, 24, 46], [8.6, 13.5, 20.5, 26.0, 33.0]), np.interp(s_, [0, 6, 14, 24, 46], [8.6, 12.4, 15.4, 17.0, 20.0])
        z = np.interp(s_, [0, 6, 14, 24, 46], [152.0, 150.2, 145.5, 136.5, 114.5])
        q = pli(a * 7 + 1) * np.interp(s_, [0, 10, 46], [.1, .5, 2.2])
        return np.sin(th) * (fx + q), -.4 - np.cos(th) * (fy + q), z
    q = coque(grille(mante, 24, 70), "garance", "laiton", (0, 0, 110), .6, 1.1, .2, .16, 0, 60, 20, False, (1, 1, 1, 1), True, doublure="suie", angle=24)
    o.append(tag(q, "poncho", lambda P: .30 * np.clip((140 - P[:, 2]) / 28, 0, 1)))
    # Jupe : pans de lin brule par le bas, grande traine ; braises sur l'ourlet
    ch = dechire(44, 7, (.5, 8.5), 6)
    q = jupe([(13.0, 101), (15.4, 95), (18.4, 82), (21.8, 62), (26.0, 38), (31.0, 14)], 9, 2.6, "garance", None, 1.75, .50, seed=4, m=120, nv=24, nu=92, doublure="suie", ourlet=lambda a: ch((a % TAU) / TAU) * .9 + 12 * np.maximum(np.cos(a), 0) ** 2, wave=.45)
    o.append(q)
    q = jupe([(12.6, 102), (15.0, 96), (17.6, 84), (19.6, 70), (21.0, 60)], 11, 1.5, "sable", "cuivre", 2.6, .75, seed=6, m=110, nv=14, nu=80, doublure="suie", ourlet=lambda a: -5 * cusp(a * 7, .7) + 3, wave=.35, bord=1.0)
    o.append(q)
    for i in range(24):                                                            # bord incandescent
        a = .5 + .95 + (TAU - 1.9) * i / 23
        rr, z = 31.8, 14 + ch((a % TAU) / TAU) * .9 + 12 * max(0, math.cos(a)) ** 2
        p = A3(math.sin(a) * rr, -1.5 - math.cos(a) * rr * .82, z)
        o.append(tag(net(pointe([p, p + (0, 0, 1.4), p + (g.uniform(-.8, .8), 0, 4.4 + 2.5 * g.random())], 1.0, .03, "feu" if i % 3 else "or_feu", 6, 5, None, [.4, 1, .02]), 12), "skirt", .45))
    obi(k, 100.5, 2.6, "safran", "cuivre", 1.7, .8, plis=2)
    o += noeud((10.5, -10.5, 100.0), "safran", None, .8, "pelvis", (34, 25), -1, 3.0)
    p = tv.onto(D, [(0, 0, 100.5)], (0, -1, 0), 3.0)[0]
    o += [tag(x, "pelvis") for x in cabochon(tuple(p), 2.6, 2.2, "feu", "cuivre", (0, -1, 0), 1.0, 10, .8)]
    for i, (x, y, l, m_) in enumerate(((-13.5, -9.6, 17, "acier"), (-15.8, -6.0, 14, "cuivre"), (-11.0, -12.0, 12, "acier"))):          # pinces et outils de verriere
        o += [tag(net(tube([(x + .7, y - 1.5, 98), (x + 1.5, y - 2, 98 - l * .5), (x + .3, y - 2, 98 - l)], [.55, .6, .25], 5, M[m_]), 22), "pelvis"), tag(net(tube([(x - .7, y - 1.5, 98), (x - 1.5, y - 2, 98 - l * .5), (x - .3, y - 2, 98 - l)], [.55, .6, .25], 5, M[m_]), 22), "pelvis")]
    # Jambes : bandes de lin, sandales montantes de cuivre
    F = chausse(k, "cuirv", "sombre", 12, pointe_=1.05)
    for q in bandage(k.vj, k.L, k.p, k.g, .16, .56, 7, 1.7, "bande", .5, 7):
        k.membre(q, "calf_l")
    jambiere(k, F, "cuivre", "laiton", 10, 36, 1.0, 1.3, 1.0, 6.0, .8, fil=(.55, .32))
    k.membre(net(cabochon((k.g[0] + .2, k.g[1] - 8.4, 36.5), 1.6, 2.2, "feu", None, (0, -1, .1), .7, 9)[0], 16), "calf_l")
    import armes
    o += [to_hand(q, -1) for q in armes.torchere()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal(globals())
