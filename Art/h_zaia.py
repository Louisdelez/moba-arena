"""Zaia, la Lame-Retour : gardienne des caravanes de Sahr-Vey, grand croissant de quatre flammes et foulard safran (voir CHAMPIONS.md, 20).

Lancer : blender -b --factory-startup -P Art/h_zaia.py -- croquis20 | champion20 | arme20
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *
from armes import acier_, bagues, braise_, courbe, filet_, miroir, poignee, ruban_, tranche
from h_marla import baudrier, colle_a, dents_, gaine, motif, seul, sourire, tendre, tourne, voir

brancher(sys.modules[__name__])

TEINT = (.215, .102, .064)
NUIT, CUIVRE = A3(.034, .024, .032), A3(.190, .095, .070)


# ------------------------------------------------------------------ Matieres
def matieres_():
    y, x = np.meshgrid((np.arange(512) + .5) / 512, (np.arange(512) + .5) / 512, indexing="ij")
    d = np.abs(x - .5) + np.abs(y - .5)                                         # losanges emboites, points et bandes de dunes
    los = ((d < .44) & (d > .34)) | (d < .20) & (d > .11) | (np.hypot(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) < .10)
    motif("losanges", los.astype(np.float32))
    dune = ((y * 3 + .32 * np.sin(x * TAU) + .16 * np.sin(x * TAU * 2 + 1)) % 1 < .34)
    motif("dunes", dune.astype(np.float32))
    mats3(safran=((.820, .300, .020), dict(soie=1)), safran_s=((.480, .125, .018), dict(soie=1)), turq=((.020, .230, .240), dict(soie=1)), nuit_b=((.018, .058, .092), dict(soie=1)), lin=((.560, .440, .300), dict(soie=1)),
          cuirp=((.200, .072, .030), dict(rough=.48, edge=1.8, scale=.07, ao=6, bump=.12, cavity=.95)), cuirb=((.110, .048, .028), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), botte=((.130, .056, .030), dict(rough=.5, edge=1.8, scale=.07, ao=6, bump=.12, cavity=.9)),
          orc=((.560, .310, .060), dict(rough=.27, metal=1.0, edge=2.0, scale=.05, ao=5, bump=.05, cavity=.95)), peint_t=((.030, .390, .380), dict(rough=.6, edge=.4, lo=.9, hi=1.2, bump=0, cavity=.1)), peint_b=((.660, .560, .420), dict(rough=.6, edge=.4, lo=.9, hi=1.2, bump=0, cavity=.1)),
          lueur=((.04, .90, .84), dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    brode("safran", "dunes", 9.0, (.930, .560, .120), (1.8, 15.0), .15, .85, .6)
    brode("turq", "losanges", 5.2, (.780, .460, .110), None, .3, .60)
    brode("nuit_b", "losanges", 4.4, (.030, .180, .200), None, .1, .55)
    acier_("tranchant", (.560, .600, .660), rough=.18, lo=.78, hi=1.30)
    acier_("bleui", (.018, .062, .150), rough=.26, lo=.45, hi=2.2)
    acier_("or_a", (.620, .345, .070), rough=.24)
    acier_("corps", (.050, .046, .060), rough=.34)
    braise_("turq_b", (.05, .95, .86))
    braise_("turq_c", (.66, 1.0, .95))
    M["orc"].diffuse_color, M["crin"].diffuse_color = (.75, .48, .14, 1), (.10, .07, .09, 1)


# ------------------------------------------------------------------ Le croissant de jet
CX, RA = A3(0, -13.5, 0), 25.0


def rond(f, r):
    """Point de l'anneau : f = angle en degres (0 = devant, + = vers le haut)."""
    f = np.radians(f)
    return CX + np.stack([0 * f, -np.cos(f) * r, np.sin(f) * r], -1)


def vent_de_sable():
    """Croissant ouvert, poignee en corde, quatre flammes de tailles differentes qui tournent dans le meme sens."""
    L = []
    F0 = 122.0
    # L'anneau : fil exterieur clair, acier bleui, filet d'or, bord interieur
    L += tranche(rond(np.linspace(-F0, F0, 9), RA), [(0, 2.0), (.5, 3.2), (1, 2.0)], [(0, 1.6), (.5, 3.6), (1, 1.6)], [(0, 1.2), (.5, 1.7), (1, 1.2)],
                 [(-1, .06, "tranchant"), (-.55, .80, "or_a"), (-.38, 1.05, "bleui"), (.40, 1.05, "or_a"), (.68, .85, "bleui"), (1, .30, None)], 42)
    for s in (1, -1):                                                              # gravure : vague de turquoise prise dans l'acier
        f = np.linspace(-100, 100, 81)
        P = rond(f, RA + .95 * np.sin(np.radians(f) * 12)[:]) if False else np.array([rond(a, RA - .1 + .85 * math.sin(math.radians(a) * 11)) for a in f])
        P[:, 0] = s * np.interp(np.abs(f), [0, 100], [1.80, 1.45])
        L.append(net(tube(P, np.interp(np.abs(f), [0, 85, 100], [.30, .26, .05]), 4, M["turq_b"]), 0))
    # Quatre flammes
    for i, (f, l, w, tw) in enumerate(((96, 24, 6.4, 44), (34, 35, 8.6, 50), (-28, 28, 7.6, 46), (-82, 20, 5.8, 42))):
        r = np.array((-1.0, .16, .42, .72, 1.0))
        a = f + np.array((-7, -3, 7, 25, tw))
        C = np.array([rond(q, RA + 2.0 + l * h if h > 0 else RA - .5) for q, h in zip(a, r)])
        co = [(-1, .05, "tranchant"), (-.56, .70, "or_a"), (-.42, 1.0, "bleui"), (.30, 1.0, "or_a"), (.44, .74, "tranchant"), (1, .05, None)]
        L += tranche(C, [(0, w * .55), (.28, w * .72), (.60, w * .46), (1, 0)], [(0, w * .45), (.28, w * .62), (.55, w * .55), (.80, w * .30), (1, 0)], [(0, 1.5), (.5, 1.1), (1, .10)], co, 26)
        # contre-pointe : petite langue qui repart en arriere
        b = a[0] - 6
        L += tranche([rond(b, RA + 1), rond(b - 3, RA + 1 + l * .26), rond(b - 12, RA + 1 + l * .46)], [(0, w * .34), (.5, w * .24), (1, 0)], [(0, w * .34), (.5, w * .24), (1, 0)], [(0, 1.2), (1, .1)], [(-1, .06, "tranchant"), (-.3, 1, "or_a"), (.3, 1, "tranchant"), (1, .06, None)], 14)
        for s in (1, -1):                                                         # verre turquoise au pied de la flamme, serti d'or
            p = rond(f - 1.5, RA + .4)
            p[0] = s * 1.5
            L += [net(q, 22) for q in cabochon(tuple(p), 2.1 * (w / 7), 2.1 * (w / 7), "turq_b", "or_a", (s, 0, 0), .9, 10, .75)]
            K = np.array([rond(q, RA + 2.0 + l * h) for q, h in ((f + 1, .12), (f + 7, .34), (f + 16, .55), (f + 27, .74))])
            K[:, 0] = s * np.array((1.42, 1.22, .95, .62))
            L.append(net(tube(spline(K, 16), np.interp(np.linspace(0, 1, 16), [0, .15, .7, 1], [.08, .46, .30, .03]), 5, M["turq_b"]), 0))
    # Poignee en corde du cercle, garde de cuir et d'or
    zh = 21.3
    L.append(poutre([(0, 0, -zh), (0, .5, -10), (0, .8, 0), (0, .5, 10), (0, 0, zh)], [1.45, 1.35, 1.6, 1.35, 1.45], [2.0, 1.6, 1.9, 1.6, 2.0], "corps", (0, 1, 0), 3.0, 10, 18, 22))
    for i in range(9):
        z = -7.6 + i * 1.9
        L.append(poutre([(0, .75, z + .85), (0, .75, z - .85)], [1.95], [2.3], "cuirb" if i % 4 else "turq", (0, 1, 0), 3, 10, 3, 22))
    for s in (1, -1):
        L.append(net(tube([(0, .4, s * 9.3), (0, .4, s * 10.8)], [2.9, 2.5], 10, M["or_a"]), 22))
        L.append(net(tube([(0, .1, s * 18.6), (0, 0, s * 20.6)], [2.4, 3.1], 10, M["or_a"]), 22))
        L.append(net(H.blob((0, .3, s * 21.6), (2.6, 3.2, 2.4), "or_a", sub=2), 22))
        L += tranche([(0, .6, s * 21), (0, 5.0, s * 24.5), (0, 11.5, s * 24.0)], [(0, 2.2), (.5, 1.6), (1, 0)], [(0, 2.2), (.5, 1.6), (1, 0)], [(0, 1.1), (1, .1)], [(-1, .06, "tranchant"), (0, 1, "bleui"), (1, .1, None)], 14)
    # Rayons courbes et coeur de verre
    c = A3(0, -13.5, 0)
    for f in (62, 0, -62):
        P = [c + (0, 0, 0), (c + rond(f + 16, 11)) / 2 * 1.0, rond(f + 10, 12.5), rond(f, RA - 2.2)]
        P[1] = rond(f + 14, 6)
        L.append(poutre(P, [.75, .8, .7, .9], [1.3, 1.1, .8, 1.3], "or_a", (1, 0, 0), 3, 8, 12, 20))
    L.append(net(tube(spline([(0, -1.2, 9.6), (0, -6, 6.0), (0, -9.4, 3.0)], 8), .8, 6, M["or_a"]), 22))
    L.append(net(tube(spline([(0, -1.2, -9.6), (0, -6, -6.0), (0, -9.4, -3.0)], 8), .8, 6, M["or_a"]), 22))
    a = np.linspace(0, TAU, 25)
    L.append(net(tube(c + np.stack([0 * a, np.cos(a) * 5.2, np.sin(a) * 5.2], 1), 1.15, 7, M["or_a"]), 24))
    L.append(net(H.blob(tuple(c), (2.0, 4.4, 4.4), "turq_b", sub=3), 14))
    L.append(net(H.blob(tuple(c), (2.35, 2.0, 2.0), "turq_c", sub=2), 0))
    for i in range(8):
        q = i * TAU / 8
        L.append(net(H.blob(tuple(c + (0, math.cos(q) * 5.2, math.sin(q) * 5.2)), (1.7, .7, .7), "corps", sub=1), 20))
    # Etoffe safran nouee en bas, perle et plume
    ruban_(L, (0, 1.0, -22), 30, 2.2, "safran", None, 1, (.10, .55, -.82))
    ruban_(L, (0, 1.0, -22), 21, 1.7, "safran_s", None, 4, (-.15, .75, -.62))
    L.append(net(H.blob((0, 1.0, -23.4), (2.1, 2.1, 1.7), "safran", sub=2), 22))
    return L


# ------------------------------------------------------------------ Tresses
def tresse(P, r, c, bout, n=26, tours=None, mat="crin", or_=(), seed=0):
    """Tresse a deux brins, serree, avec des anneaux d'or aux positions or_."""
    S = spline(np.asarray(P, float), n)
    L_ = np.linalg.norm(np.diff(S, axis=0), axis=1).sum()
    T_ = unit(np.gradient(S, axis=0))
    a = unit(np.cross(T_, A3(.3, .9, .2)))
    b = np.cross(T_, a)
    t = np.linspace(0, 1, n)
    q = (L_ / (r * 3.4) if tours is None else tours) * TAU / 2 * t + seed
    e = r * np.interp(t, [0, .06, .85, 1], [.7, 1, .85, .35])
    out = []
    for s in (0, PI):
        X_ = S + (a * np.cos(q + s)[:, None] + b * np.sin(q + s)[:, None]) * (e * .42)[:, None]
        o = tube(X_, e * .80, 4, M[mat])
        C = np.zeros((len(o.data.vertices), 4), np.float32)
        k = np.clip(np.argmin(((getV(o)[:, None] - S[None]) ** 2).sum(2), 1) / (n - 1), 0, 1)[:, None]
        C[:, :3] = np.asarray(c) + (np.asarray(bout) - np.asarray(c)) * k ** 1.6 * .9
        C[:, :3] *= (1.0 if s else .78)
        set_col(o, "peint", C)
        out.append(net(o, 30))
    for u in or_:
        i = int(u * (n - 1))
        out.append(net(tube([S[i] - T_[i] * r * .75, S[i] + T_[i] * r * .75], [e[i] * 1.42, e[i] * 1.42], 8, M["orc"]), 24))
    return out


def champion20():
    reset()
    rig("Quinn")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(safran=7.0, turq=6.0, cuirp=5.5, nuit_b=6.0, botte=5.0, safran_s=6.0)
    o = []
    k = Chair(o, "femme", {"chest": 1.02, "spine": .97, "neck": 1.02, "clav": 1.05, "upper": 1.10, "fore": 1.08, "mi": 1.05, "thigh": 1.06, "shin": 1.05})
    v, T = tete4(k, TEINT, dict(menton=(0, .15, .45), menton2=(-.10, .1, .45), angle=(-.10, 0, .30), arcade=(0, .35, .15), racine=(0, .40, 0), nez=(0, .45, .30), base_nez=(0, .10, .35), aile=(.42, .10, .20), pommette=(.40, -.40, .15), joue=(-.10, .05, .10), bouche=(.12, -.20, .45), levre=(0, -.42, .30), front=(0, -.25, .10), coin_ext=(.30, 0, .30)), 11500, 1.05, retouche=sourire(.55, .4),
                 iris=(.86, .50, .08), iris_g=None, sourcil=NUIT, levres=(.235, .070, .060), fard=(.050, .022, .030), cils=True, fronce=.30, epais=1.05,
                 marques=[([(2.0 + .95 * i, -2.0 - .10 * i), (2.1 + 1.0 * i, -3.1 + .15 * i)], [.17, .10], (.040, .520, .490), .96, True) for i in range(3)] + [([(0, -9.1), (0, -10.9)], [.20, .10], (.040, .520, .490), .96, False), ([(-3.4, 5.6), (0, 4.7), (3.4, 5.6)], [.05, .16, .05], (.780, .330, .050), .95, False)])
    cap = v.nu - .7
    q = crane_cheveux(v, NUIT, 7.6, 2.4, -7.0, .55, 0, 5.0, gonfle=.15)
    apply_mod(q, "DECIMATE", ratio=.52)                                         # cache sous les nattes : maille legere
    T.append(tag(tailler(q, 2.6, .8), "head"))
    r = np.random.default_rng(3)
    # A droite : nattes collees au crane. Le reste part en queue haute vers la gauche
    noeud_ = E0 + A3(2.2, 9.5, 9.4)
    for i in range(6):
        a = -1.15 + i * .30
        f = [(a, -.80, .62), (a * 1.05, -.25, .95), (a * .8 + .04, .45, .95), (.16, .92, .62)] if i > 1 else [(-.92, -.52 + .30 * i, .22 - .22 * i), (-1.0, .05 + .2 * i, .42 - .15 * i), (-.68, .68, .55), (.05, .98, .55)]
        P = sur_crane(v, cap, f, .35, .75, n=9)
        T += [tag(x, "head") for x in tresse(np.vstack([P, [noeud_]]), .82, NUIT, NUIT * 1.3, 20, 10)]
    for s in (1,):
        for i in range(3):
            P = sur_crane(v, cap, [(.92, -.50 + .32 * i, .30 - .24 * i), (1.0, .10 + .2 * i, .45 - .15 * i), (.70, .70, .55), (.22, .95, .60)], .35, .75, n=9)
            T += [tag(x, "head") for x in tresse(np.vstack([P, [noeud_]]), .82, NUIT, NUIT * 1.3, 20, 10)]
    for i, z in enumerate((0, 1.6, 3.2)):                                       # gaine d'or de la queue
        d = unit(A3(.10, .70, .70))
        T.append(tag(net(tube([noeud_ + d * (z - .7), noeud_ + d * (z + .7)], [3.5 - .25 * i, 3.4 - .25 * i], 12, M["orc" if i != 1 else "peint_t"]), 24), "head"))
    for i in range(15):                                                         # la gerbe de tresses, plus fournie a gauche
        q = i * 2.4
        e = A3(math.cos(q), math.sin(q) * .5, 0) * (1.1 + .5 * (i % 3))
        lx = .55 + .75 * math.cos(q) + r.uniform(-.25, .25)
        l = 34 + 12 * r.random() + 8 * (lx > .6)
        p0 = noeud_ + unit(A3(.10, .70, .70)) * 3.6 + e
        P = [p0, p0 + (lx * 2.5, 4.2 + e[1], 3.6 + r.uniform(-.8, 1.2)), p0 + (lx * 6.0, 7.8 + e[1] * 1.6, -4.5), p0 + (lx * 8.6, 7.6 + e[1] * 1.8, -l * .55), p0 + (lx * 9.6 + 1.0, 8.4 + e[1] * 2, -l)]
        T += [tag(x, "hair") for x in tresse(P, 1.02 * r.uniform(.85, 1.15), NUIT * r.uniform(.8, 1.4), CUIVRE, 19, 8, or_=((.52, .90) if i % 3 == 0 else (.74,) if i % 3 == 1 else (.90,)), seed=i)]
    for s, l in ((1, 17), (-1, 14)):                                            # deux tresses fines qui encadrent le visage
        P = sur_crane(v, cap, [(s * .62, -.62, .72), (s * .95, -.40, .18)], .4, .9, n=4)
        e = P[-1]
        T += [tag(x, "head") for x in tresse(np.vstack([P, [e + (s * .8, -.6, -l * .4), e + (s * 1.2, -1.2, -l * .75), e + (s * .9, -1.4, -l)]]), .72, NUIT, CUIVRE, 24, 12, or_=(.60, .92))]
    a_ = np.linspace(-1.75, 1.75, 21)                                            # diademe d'or et goutte de turquoise
    P = [colle_a(T[0], [E0 + (math.sin(a) * .5, 1.0, 5.6 + 1.0 * math.cos(a) * -1 + 1.4)], (math.sin(a), -math.cos(a), .10), .5)[0] for a in a_]
    T.append(tag(net(tube(P, np.interp(np.abs(a_), [0, .3, 1.75], [.75, .5, .42]), 6, M["orc"]), 24), "head"))
    p = A3(*P[10])
    T += [tag(net(x, 20), "head") for x in cabochon(tuple(p + (0, -.2, -.6)), 1.05, 1.5, "lueur", "orc", (0, -1, .12), .8, 10, .5)]
    for s in (1, -1):                                                           # creoles
        p = E0 + A3(s * 8.3, .8, -4.4)
        a = np.linspace(0, TAU, 21)
        T.append(tag(net(tube(p + np.stack([.12 * s * np.cos(a), np.sin(a) * 2.5, np.cos(a) * 2.5 - 2.3], 1), .15 + .35 * (.5 - .5 * np.cos(a)), 6, M["orc"]), 20), "head"))
        T.append(tag(net(H.blob(tuple(p + (0, 0, -5.6)), (.8, .8, .95), "lueur", sub=2), 20), "head"))
    log("tete")
    tv, D = k.vt, k.T
    # Peau : epaules, bras gauche, mollets
    o.append(tag(k.peau(TRONC, lambda p: (p[:, 2] > 130) & (p[:, 2] < 151), teint=TEINT, nom="gorge"), "auto"))
    q = k.peau(BRAS + AVANT, None, teint=TEINT, nom="bras")
    apply_mod(q, "DECIMATE", ratio=.42)
    o.append(tag(net(q, 24), "auto"))
    for c_, t_ in ((1, "hand_l"), (-1, "hand_r")):
        q = k.peau(MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, teint=TEINT, nom="main")
        apply_mod(q, "DECIMATE", ratio=.45)
        o.append(tag(net(q, 24), t_))
    q = k.peau(TIBIA, lambda p: (p[:, 2] < 52) & (p[:, 2] > 12), teint=TEINT, nom="jambes")
    apply_mod(q, "DECIMATE", ratio=.36)
    o.append(tag(net(q, 24), "auto"))
    # Tunique turquoise nuit a col montant, puis plastron de cuir peint
    corsage(k, D, lambda a: 147.5 - 1.5 * np.exp(-(a / .5) ** 2), lambda a: 92.0 + 0 * a, "nuit_b", "orc", .35, .4, 0, .2, None, .45, lisse=.8)

    def plast(u, w_):
        th = -PI + TAU * u
        c_ = np.cos(th)
        zh = 139.5 + 3.2 * np.abs(np.sin(th)) ** 3 - 3.8 * np.exp(-(th / .33) ** 2) - 3.5 * np.maximum(-c_, 0)
        zb = 100.5 - 6.5 * np.exp(-(np.abs(th) / .38) ** 1.4) + 1.5 * np.abs(np.sin(th))
        z = zh + (zb - zh) * w_
        G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), th, (z - 70) / 90, 1.5, 34, 1.3, True)
        G = G + unit(G * (1, 1, 0)) * (.9 * np.exp(-((w_ - 1) / .10) ** 2) + .55 * np.exp(-(th / .10) ** 2) * sstep(0, .3, w_))[..., None]
        return G[..., 0], G[..., 1], G[..., 2]
    Gp = grille(plast, 22, 65)[:, :-1]
    Gp = tendre(Gp, k=.62)
    qp = coque(Gp, "cuirp", "orc", (0, -1.2, 120), .9, 1.1, .26, .16, -.2, 56, 15, True, (1, 1, 0, 0), False, fil=(.9, .4), angle=22)
    o.append(tag(qp, "auto"))
    dev = lambda L_, off=.25: colle_a(qp, L_, (0, -1, 0), off)
    der = lambda L_, off=.25: colle_a(qp, L_, (0, 1, 0), off)
    for f_, s0 in ((dev, 1), (der, -1)):                                        # peinture de guerre : soleil fendu et dunes
        c0 = A3(0, 0, 122.0 if s0 > 0 else 124.0)
        for R_, w_, m_ in ((7.6, .75, "peint_b"), (5.4, .55, "peint_t")):
            a = np.linspace(-.25, PI + .25, 25)
            o.append(tag(net(tube(f_([c0 + (math.cos(q_) * R_, 0, math.sin(q_) * R_) for q_ in a], .1), np.interp(np.linspace(0, 1, 25), [0, .1, .9, 1], [.05, w_, w_, .05]), 5, M[m_]), 0), "auto"))
        for i in range(9):
            q_ = .10 + (PI - .20) * i / 8
            e = A3(math.cos(q_), 0, math.sin(q_))
            P = f_([c0 + e * 9.0, c0 + e * (11.0 + .8 * (i % 2)), c0 + e * (13.4 + 1.6 * (i % 2))], .12)
            o.append(tag(net(tube(P, [.8, .6, .04], 5, M["peint_t" if i % 2 else "peint_b"]), 0), "auto"))
        for j_ in range(3):
            x = np.linspace(-11 + j_ * 1.5, 11 - j_ * 1.5, 27)
            P = f_(np.stack([x, 0 * x, 116.5 - j_ * 3.6 + 1.0 * np.sin(x * .62 + j_ * 1.4)], 1), .1)
            o.append(tag(net(tube(P, np.interp(np.abs(x), [0, 8, 11], [.62, .55, .05]), 5, M["peint_b" if j_ != 1 else "peint_t"]), 0), "belly"))
    o += [tag(net(x, 22), "chest") for x in cabochon(tuple(dev([(0, 0, 124.5)], .3)[0]), 2.6, 2.6, "lueur", "orc", (0, -1, .1), 1.5, 14, 1.0)]
    for s in (1, -1):                                                           # bretelles et lacets
        P = spline([dev([(s * 9.5, 0, 137.5)], .5)[0], k.a * (s * .62, 1, 1) + A3(0, -9.0, 4.6), k.a * (s * .62, 1, 1) + A3(0, -1.0, 8.0), k.a * (s * .62, 1, 1) + A3(0, 7.0, 5.0), der([(s * 9.5, 0, 136.0)], .5)[0]], 22)
        o.append(ruban(P, 3.4, "cuirp", "orc", (1, 0, .25), "chest", 0, .8, .5, 22, [1, 1, 1, 1, 1]))
    # Epaule gauche : plumes de cuir peint en trois rangs
    S = k.a + A3(1.4, 0, 2.0)
    dd, nn = unit(A3(.72, 0, -.70)), unit(A3(.70, 0, .72))
    for j_ in range(4):
        for i in range(5 - (j_ == 3)):
            a = (-1.05 + 2.1 * i / 4 + (.26 if j_ == 3 else 0)) * (1.05 - .05 * j_)
            p = S + nn * (8.2 + .3 * (3 - j_) - 1.1 * abs(a)) + dd * (7.4 - j_ * 4.3) + A3(0, math.sin(a) * 9.6, -1.8 * abs(math.sin(a)) ** 2)
            d_ = unit(dd + A3(0, math.sin(a) * .55, -.10))
            m_ = ("safran_s", "cuirp", "turq", "cuirp")[j_]
            k.membre(petale(p, d_, unit(nn + A3(0, math.sin(a) * .9, 0)), 11.5 - .4 * j_, 6.6, m_, "orc", .22, .50, .35, 7, 6, bord=.32), "pad_l", "l")
    for x in cabochon(tuple(S + nn * 9.4 - dd * 6.0), 2.7, 2.7, "lueur", "orc", tuple(nn), 1.4, 12, 1.0):
        k.membre(net(x, 22), "pad_l", "l")
    # Bras gauche : bracelets d'or, brassard de cuir ; bras droit bande
    def tour(t, mat, r_, off, tg, cote, a=None, b=None, n=22, seg=6):
        a, b = (k.c, k.b) if a is None else (a, b)
        P = [enroule(k.vb, k.A, tuple(a), tuple(b), np.array([[q_]]), np.array([[t]]), off, 18, 0)[0, 0] for q_ in np.linspace(0, TAU, n)]
        k.membre(net(tube(P, r_, seg, M[mat]), 24), tg, cote)
    for t, m_, r_ in ((.06, "orc", .62), (.115, "peint_t", .50), (.165, "orc", .62), (.215, "orc", .50)):
        tour(t, m_, r_, .35, "lowerarm_l", "l")
    tour(.52, "orc", .85, .30, "upperarm_l", "l", k.b, k.a)
    tour(.60, "orc", .55, .25, "upperarm_l", "l", k.b, k.a)
    with seul(k, "l"):
        lames_bras(k, "cuirp", "orc", .34, .92, 2, .7, 1.9, fil=(.6, .35))
    for a, b, t0, t1, n_, sd, tg in ((k.c, k.b, .02, .98, 9, 3, "lowerarm_l"), (k.b, k.a, .04, .66, 6, 8, "upperarm_l")):
        for x in bandage(k.vb, k.A, a, b, t0, t1, n_, 2.0, "lin", .30, sd, m=20):
            k.membre(x, tg, "r")
    for i in range(2):                                                          # bouts de bande qui pendent
        p = k.b + (k.a - k.b) * (.62 - .5 * i) + A3(5.4, 2.0, 0)
        k.membre(ruban([p, p + (1.8, 1.6, -3), p + (2.4, 3.0, -8), p + (3.6, 4.4, -13 + 3 * i)], 1.5, "lin", None, (0, 1, 0), "auto", .2, .25, .2, 14, [.8, 1, 1, .8], m=4), "upperarm_l", "r")
    tour(.80, "orc", .75, .55, "upperarm_l", "r", k.b, k.a)
    # Ceinture : large cuir, disques d'or, echarpe
    obi(k, 97.0, 4.6, "safran", "orc", 1.6, .8, plis=3)
    o.append(bague(tv, D, 95.0, 2.3, .8, .4, "cuirb", "orc", 3.0, .9, t="pelvis", bord=.45))
    for i, x in enumerate((-10.5, -5.4, 0, 5.4, 10.5)):
        p = tv.onto(D, [(x, 0, 95.0 - (.6 if i != 2 else 0))], (0, -1, 0), 4.4)[0]
        n_ = unit(A3(p[0] * .045, -1, 0))
        o += [tag(net(q_, 22), "pelvis") for q_ in cabochon(tuple(p), 3.0 if i == 2 else 2.0, 3.0 if i == 2 else 2.0, "lueur" if i == 2 else "peint_t", "orc", tuple(n_), 1.0, 12, .9)]
    # Jupe de lanieres : cuir, turquoise et safran, embouts d'or
    a_s = np.linspace(-PI, PI, 19, endpoint=False) + .06
    for j_, (off, dl, dec) in enumerate(((1.6, 0, 0), (5.6, -13, TAU / 38))):
        for i, a in enumerate(a_s + dec):
            if j_ == 1 and i % 2:
                continue
            d_ = A3(math.sin(a), -math.cos(a), 0)
            p = colle_a(o[-1], [(0, -1, 95)], tuple(d_), 0)[0] if False else enroule(tv, D, (0, -1.2, 60), (0, -1.2, 160), np.array([[a]]), np.array([[.35]]), off + .6, 34, 0)[0, 0]
            l = 38 + dl + 3.0 * math.sin(i * 2.3) + 5 * max(0, math.sin(a)) - 4 * math.exp(-(a / .5) ** 2)
            ev = 5.5 + 2.6 * max(0, -math.cos(a))
            P = [p, p + d_ * (ev * .55) - (0, 0, l * .28), p + d_ * (ev * 1.05) - (0, 0, l * .64), p + d_ * (ev * 1.25) - (0, 0, l)]
            m_ = ("cuirp", "cuirb", "turq")[i % 3] if j_ == 0 else "safran_s"
            w_ = 4.3 if j_ == 0 else 3.0
            sk = lambda Q, l=l: .42 * np.clip((96 - Q[:, 2]) / 40, 0, 1)
            q = ruban(P, w_, m_, "orc" if j_ == 0 else None, (math.cos(a), math.sin(a), 0), "skirt", .4, .55, .45, 8, [1.0, 1.02, 1.0, .96], m=4, dehors=tuple(d_))
            o.append(q)
            if j_ == 0:
                e = A3(*P[-1])
                t_ = A3(math.cos(a), math.sin(a), 0)
                g_ = [e + t_ * x + (0, 0, z) + d_ * .5 for x, z in ((-2.2, 1.0), (0, -2.6), (2.2, 1.0))]
                o.append(tag(net(tube([g_[0], g_[1], g_[2]], .55, 5, M["orc"]), 22), "skirt", .4))
                o.append(tag(net(H.blob(tuple(e + d_ * .7 + (0, 0, 1.2)), (.95, .95, .95), "orc", sub=1), 20), "skirt", .4))
    c0 = A3(12.5, -10.5, 95.5)                                                   # pan d'echarpe a la hanche gauche
    for dx, l, w_ in ((0, 46, 4.4), (3.6, 34, 3.6)):
        o.append(ruban([c0 + (dx, 0, 0), c0 + (dx + 1.8, -4.8, -l * .28), c0 + (dx + 3.6, -6.2, -l * .64), c0 + (dx + 5.0, -5.8, -l)], w_, "safran", "turq", (.85, .5, 0), "skirt", .45, .4, .9, 24, [.5, .9, 1.1, 1.15], vrille=[0, .25, -.2, .2]))
    o.append(tag(tailler(H.blob(tuple(c0 + (.5, -.6, .5)), (3.2, 2.6, 3.0), "safran", sub=3), 2.2, .9), "pelvis"))
    # Pantalon court bouffant, chevilleres d'or, bandes au tibia droit
    k.membre(gaine(k.vj, k.L, k.g, k.h + (.4, 0, 0), (-.14, 1.0), ([-.14, -.05, .15, .45, .80, 1.0], [.7, 2.4, 2.6, 2.0, 1.3, 1.0]), "nuit_b", None, 6, 1.3, ((-.02, .10, 50, .8),), 26, 48, .5, seed=3, nv=22, far=20))
    k.membre(gaine(k.vj, k.L, k.p, k.g, (.80, .92), ([.80, .86, .92], [.6, 1.3, .9]), "turq", "orc", 0, 0, (), 6, 40, .6, .6, (1, 1), dos=True, nv=4, far=20), "calf_l")
    F = chausse(k, "botte", "sombre", 15, pointe_=1.05)
    k.membre(tailler(plaque(k.vj, F, .2, 1.2, np.maximum(k.vj.Y + 12.0 + .30 * k.vj.Z, 1.2 - k.vj.Z), "orc", 1000, .3), 3.0, .8), "foot_l")

    def cheville(z, mat, r_, off, cote="lr", coul=None):
        P = [enroule(k.vj, F, tuple(k.p), tuple(k.g), np.array([[q_]]), np.array([[(z - k.p[2]) / (k.g[2] - k.p[2])]]), off, 20, 0)[0, 0] for q_ in np.linspace(0, TAU, 25)]
        k.membre(net(tube(P, r_, 6, M[mat]), 24), "calf_l", cote)
        return P
    for z, m_, r_ in ((14.5, "orc", .75), (16.4, "peint_t", .50), (18.2, "orc", .70)):
        P = cheville(z, m_, r_, .7)
    for i in range(0, 24, 3):                                                    # grelots
        p = A3(*P[i])
        d_ = unit((p - k.p) * (1, 1, 0))
        k.membre(net(pointe([p + d_ * .6 + (0, 0, .2), p + d_ * 1.4 - (0, 0, 1.4), p + d_ * 1.5 - (0, 0, 3.2)], .9, .25, "orc", 5, 6, None, [.35, .75, 1]), 20), "calf_l")
    for z, m_, r_ in ((21.0, "orc", .55), (22.6, "orc", .55)):
        cheville(z, m_, r_, .5, "l")
    for x in bandage(k.vj, k.L, k.p, k.g, .34, .74, 5, 2.2, "lin", .30, 4, m=22):
        k.membre(x, "calf_l", "r")

    # Le foulard safran : deux tours epais, deux grands pans que le vent emporte
    for i, (z, rx, e, tl, ph) in enumerate(((148.6, 12.4, 3.3, 2.2, 0), (152.6, 10.4, 2.9, -1.3, 1.4))):
        a, c = np.linspace(0, TAU, 40, endpoint=False)[None], np.linspace(0, TAU, 11)[:, None]
        f_ = 1 + .17 * pli(a * 4 + c * 1.0 + ph) + .10 * np.sin(a * 3 + ph)
        X = np.stack([np.sin(a) * (rx + np.cos(c) * e * f_), .4 - np.cos(a) * (rx * .92 + np.cos(c) * e * f_) - 1.4 * np.cos(a) * (i == 0), z + tl * -np.cos(a) + np.sin(c) * e * 1.05 * f_], 2)
        o.append(tag(coque(X[::-1], "safran" if i else "safran", None, (0, .4, z), .3, .3, .1, .1, 0, 40, 10, True, (0, 0, 0, 0)), "neck"))
    c0 = A3(9.5, 11.0, 149.5)
    o.append(tag(tailler(H.blob(tuple(c0), (4.4, 3.6, 4.0), "safran", sub=3), 2.6, .9), "chest"))
    for (dx, l, w_, m_, y) in ((15, 104, 13.0, "safran", 13.0), (-11.0, 80, 10.0, "safran_s", 10.5)):
        P = [c0, c0 + (dx * .30, y * .62, -l * .08), c0 + (dx * .62, y * 1.15, -l * .32), c0 + (dx * .90, y * 1.25, -l * .58), c0 + (dx * 1.35, y * 1.75, -l * .82), c0 + (dx * 2.1, y * 2.5, -l * .97)]
        o.append(ruban(P, w_, m_, "turq", (1, .25, 0), "cape", .62, .5, 1.1, 28, [.28, .62, .95, 1.10, 1.20, 1.15], vrille=[0, .15, -.25, .20, .40, .30], m=11))
        p, d_ = A3(*P[-1]), unit(A3(*P[-1]) - A3(*P[-2]))
        larg_ = unit(A3(1, .25, 0) - d_ * float(np.dot(A3(1, .25, 0), d_)))       # le travers du pan, a son extremite
        haut_ = np.cross(d_, larg_)
        larg_, haut_ = larg_ * math.cos(.30) + haut_ * math.sin(.30), haut_ * math.cos(.30) - larg_ * math.sin(.30)
        for j_ in range(6):                                                      # franges et perles d'or
            u_ = (j_ - 2.5) / 2.9
            e = p + (larg_ * u_ + haut_ * .16 * (1 - u_ ** 2)) * w_ * 1.15
            o.append(tag(net(pointe([e - d_ * .5, e + d_ * 3.0, e + d_ * 6.5], .55, .12, "safran_s", 5, 5), 20), "cape", .65))
            o.append(tag(net(H.blob(tuple(e + d_ * 1.2), (.85, .85, .85), "orc", sub=1), 20), "cape", .65))
    arme = [place(q, (0, 0, 0), (0, 0, 36)) for q in vent_de_sable()]             # tourne dans la main : la face se montre de devant comme de dos
    o += [to_hand(q, -1) for q in arme]
    log("corps")
    return o, T


VA = [("a", 180, 4, 300, (900, 620), (0, -18, 0)), ("b", -130, 25, 300, (900, 620), (0, -18, 0)), ("c", -100, 12, 300, (900, 620), (0, -18, 0)), ("d", 200, 10, 130, (900, 620), (0, -14, 0))]

if __name__ == "__main__":
    if sys.argv[-1].startswith("arme"):
        voir(20, matieres_, vent_de_sable, VA)
        log("FINI")
    else:
        principal(globals())
