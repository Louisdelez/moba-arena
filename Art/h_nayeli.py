"""Nayeli, la Semeuse : jardiniere de Tlaccan, peau cuivree, robe de coton brode, epaulieres de feuilles, baton fouisseur a fleurs carnivores (voir CHAMPIONS_60.md, 86).

Lancer : pool.ps1 'h_nayeli:croquis86' | 'h_nayeli:champion86' | 'h_nayeli:arme86'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot85 import *
from h_corvan import plume

brancher(sys.modules[__name__])
SQUELETTE = "Quinn"
TEINT = (.430, .215, .120)
NOIR, NOIRC = A3(.022, .018, .024), A3(.085, .080, .115)
ROUGE, NOIRG, JAUNE_, IVOIRE = A3(.560, .035, .022), A3(.030, .022, .022), A3(.800, .520, .110), A3(.800, .700, .500)
GRAINES = (ROUGE, NOIRG, JAUNE_, ROUGE, VERTC, IVOIRE)
AXE = lambda: vers_main(unit(A3(.02, -.62, .78)))


# ------------------------------------------------------------------ Matieres
def matieres_():
    taches()
    tissage("trame", 256, 14)
    motif_fleurs("fleurs")
    motif_frises("tlac", ((.02, .05, "plein", 1, 1), (.075, .25, "dents", 9, 1), (.275, .30, "plein", 1, 1), (.335, .64, "losange", 6, 1), (.675, .70, "plein", 1, 1), (.735, .92, "dents_", 9, 1), (.95, .98, "plein", 1, 1)))
    motif_frises("galon", ((.06, .14, "plein", 1, 1), (.22, .78, "chevron", 7, 1), (.86, .94, "plein", 1, 1)))
    motif_frises("lances", ((.05, .10, "plein", 1, 1), (.16, .84, "lames", 9, 1), (.90, .95, "plein", 1, 1)))
    rayures("raies", ((.18, .10), (.42, .04), (.70, .16)), 0)
    veines()
    mats3(coton=S_((.660, .585, .455), lo=.55, hi=1.45), vert=S_((.040, .170, .075), lo=.5, hi=1.8), vertf_=S_((.022, .085, .046)), fuch=S_((.500, .030, .200), lo=.5, hi=1.7), fuch2=S_((.260, .014, .110)), rebozo=S_((.090, .040, .150), lo=.5, hi=1.7), fil=S_((.900, .740, .380)), filf=S_((.850, .090, .380)), filv=S_((.130, .420, .130)),
          cuirb=CUIR_((.200, .095, .042)), cuirn=CUIR_((.070, .036, .026)), corde=((.480, .350, .190), dict(rough=.85, edge=1.2, scale=.08, ao=4, bump=.15, cavity=1.0)),
          boisn=((.200, .110, .058), dict(rough=.55, edge=1.7, scale=.07, ao=7, bump=.24, cavity=.95)), calebasse=((.520, .270, .080), dict(rough=.34, edge=1.4, scale=.06, ao=6, bump=.06, cavity=.9, laque=1)), jade=((.060, .360, .220), dict(rough=.22, edge=1.6, scale=.06, ao=5, bump=.05, cavity=.8)), obsid=((.030, .034, .050), dict(rough=.12, edge=3.0, scale=.05, ao=5, bump=.05, cavity=.6)),
          cuivre=LAITON_((.560, .220, .075)), seve=GLOW_((1.0, .16, .52)))
    brode("coton", "taches", 30.0, (.72, .66, .60), None, .0, .6, ton=True)
    brode("coton", "tlac", 15.0, (.500, .022, .190), (.8, 15.6), .0, .95, .3)
    brode("coton", "fleurs", 15.0, (.020, .260, .075), (17.0, 60.0), .0, .85, 26.0)
    brode("fuch", "fleurs", 13.5, (.950, .660, .200), None, .0, .85)
    brode("fuch2", "lances", 7.0, (.930, .560, .160), None, .0, .70)
    brode("vert", "tlac", 11.0, (.880, .700, .260), (.8, 12.0), .0, .90, .4)
    brode("vert", "taches", 22.0, (.62, .70, .55), None, .0, .7, ton=True)
    brode("vertf_", "galon", 7.0, (.170, .400, .085), None, .0, .80)
    brode("rebozo", "raies", 8.0, (.780, .080, .340), None, .0, .85)
    brode("rebozo", "trame", 2.4, (.040, .016, .070), None, .0, .4)
    brode("calebasse", "lances", 8.0, (.090, .034, .016), None, .0, .85)
    brode("cuirb", "taches", 12.0, (.55, .50, .46), None, .0, .8, ton=True)
    for n, c in (("cuivre", (.72, .36, .16)), ("jade", (.14, .52, .34)), ("obsid", (.07, .08, .12)), ("seve", (1, .30, .62)), ("boisn", (.36, .22, .13)), ("calebasse", (.62, .36, .14))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Le baton fouisseur
def baton():
    """Baton a semer : fer d'obsidienne pour ouvrir la terre, et au bout trois gueules fuchsia qui surveillent."""
    L, g = [], np.random.default_rng(86)
    P = [(0, .2, -72), (.8, -.6, -50), (-.6, .4, -26), (0, 0, 0), (.6, .6, 26), (-.5, -.4, 46), (.4, .3, 62)]
    L.append(tailler(poutre(P, [2.0, 2.3, 2.0, 2.1, 2.3, 2.5, 3.1], [2.0, 2.2, 2.1, 2.1, 2.4, 2.4, 3.1], "boisn", (1, 0, 0), 2.4, 10, 26, 20), 3.6, .7, 16, 3))
    S = spline(np.array(P, float), 200)
    au = lambda z: S[int(np.clip((z + 72) / 134 * 199, 0, 199))]
    for z, a, l in ((-58, .4, 3.2), (-34, 2.6, 2.6), (20, 4.4, 3.4), (36, 1.2, 2.8), (52, 3.3, 3.2)):    # noeuds et chicots
        e = A3(math.cos(a), math.sin(a), .55)
        L.append(net(tube([au(z) + e * .8, au(z) + e * 2.4, au(z) + e * l * 1.1], [2.0, 1.5, 1.0], 6, M["boisn"]), 20))
    poignee(L, -12, 12, 2.3, "fuch2", "fil", 1.9, 1.1)
    bagues(L, [(-14, 1.3, 3.2), (14, 1.3, 3.2)], "cuivre", seg=10)
    # Le fer : une feuille d'obsidienne liee dans la fourche
    L.append(tailler(poutre([(0, .2, -66), (0, .2, -74), (0, .2, -84), (0, .2, -96), (0, .2, -106)], [2.4, 5.6, 6.6, 4.6, .15], [1.9, 1.7, 1.25, .85, .10], "obsid", (1, 0, 0), 1.35, 10, 14, 14), 4.5, .8, 12, 5))
    for i in range(7):
        q = np.linspace(0, TAU, 13)
        L.append(net(tube([(math.cos(b) * 2.9, .2 + math.sin(b) * 3.6, -69.5 + i * 1.15 + .5 * math.sin(b + i)) for b in q], .62, 4, M["corde" if i % 3 else "filf"]), 30))
    bagues(L, [(-60, 1.6, 3.3)], "cuivre", seg=10)
    # Liane qui monte en vis
    t = np.linspace(0, 1, 26)
    V = np.array([au(18 + 44 * x) + A3(math.cos(x * 13) * 3.2, math.sin(x * 13) * 3.2, 0) for x in t])
    L += liane_(V, .62, 6.0, 4.6, 1.8, 3, dehors=lambda p: (p - au(p[2])) * (1, 1, 0) + (0, 0, .4))
    V = np.array([au(-58 + 40 * x) + A3(math.cos(-x * 9 + 2) * 3.0, math.sin(-x * 9 + 2) * 3.0, 0) for x in t])
    L += liane_(V, .5, 8.0, 3.6, 1.4, 5, dehors=lambda p: (p - au(p[2])) * (1, 1, 0) + (0, 0, .4))
    # La tete : collerette de feuilles, trois gueules, une outre a mouches, plumes
    F, C = (lambda *d: vers_arme(AXE(), d)), A3(.4, .3, 62)
    for i in range(7):
        a = i * TAU / 7
        e = A3(math.cos(a), math.sin(a), 0)
        L.append(feuille_(C + e * 2.0, unit(e + (0, 0, .25)), (e * -.3 + (0, 0, 1)), 14 + 3 * (i % 2), 4.4, VERTF * 1.3, VERTC, A3(.70, .08, .28), "lance", .55, .25, 8, 5, .5, .05, seed=i))
    h1, h2, h3 = C + F(.05, -.25, .5) * 0 + (0, 0, 15), C + F(-.55, -.2, .4) * 14, C + F(.62, .10, .35) * 13
    L += gobeuse(h1, F(.10, -.86, .42), F(0, .42, .86), 12.0, 1.02, 4, 13, tige=[C + (0, 0, 7), C - (0, 0, 3)])
    L += gobeuse(h2, F(-.62, -.70, .22), F(-.1, .3, .95), 6.8, .85, 6, 11, tige=[C + F(-.5, .1, .1) * 7, C - (0, 0, 2)])
    L += gobeuse(h3, F(.78, -.55, -.05), F(.1, .1, 1), 5.6, .55, 8, 9, langue_=False, tige=[C + F(.5, .1, -.1) * 6, C - (0, 0, 1)])
    c = C + F(-.30, .35, -.42) * 13                                                 # l'outre a mouches, pendue
    L.append(tige_([C + (0, 0, 1), C + F(-.4, .5, .5) * 9, C + F(-.42, .5, .05) * 14, c + F(0, 0, 1) * 4], .75, VERTF, FUCH))
    zz = F(0, 0, 1)
    P_ = [c + zz * z for z in (4, 1.5, -2, -5.5, -8, -9)]
    o = tube(spline(np.array(P_), 11), np.interp(np.linspace(0, 1, 11), np.linspace(0, 1, 6), [2.8, 2.2, 2.7, 3.5, 2.6, .4]), 9, M["crin"])
    V = getV(o)
    k = np.clip(((V - c) @ zz + 9) / 13, 0, 1)[:, None]
    q = VERTC * .9 + (FUCH * 1.1 - VERTC * .9) * k
    q = np.where((np.sin(V @ F(1, 0, 0) * 3.1) * np.sin((V @ zz) * 2.3) > .4)[:, None], FUCH * .5, q)
    set_col(o, "peint", np.concatenate([np.clip(q, 0, 1), np.zeros((len(V), 1))], 1).astype(np.float32))
    L.append(net(o, 24))
    q = np.linspace(0, TAU, 13)
    ux, uy = F(1, 0, 0), F(0, 1, 0)
    r_ = tige_([c + zz * 4 + (ux * math.cos(b) + uy * math.sin(b)) * 2.9 for b in q], .62, ROSE, ROSE, 13, 5, (1, 1))
    L += [r_, feuille_(c + zz * 4.2 + uy * 2.4, unit(-uy * .7 + zz), zz * .5 + uy, 6.4, 2.9, FUCH, ROSE, VERTC, "coeur", .4, .2, 7, 5)]
    L += fleur_(C + F(.25, -.60, .12) * 7.5, F(.3, -1, .2), 6.4, FUCH, ROSE, n=6, rangs=2, ouv=.35, seed=4)
    L += fleur_(C + F(-.30, -.55, -.20) * 6.5, F(-.4, -1, -.1), 4.2, A3(.85, .42, .04), A3(1.0, .80, .30), (.5, .05, .10), 5, 1, .4, seed=6)
    for i, (dx, dy, dz, l, w) in enumerate(((-.42, .72, .30, 46, 3.0), (.30, .80, .42, 50, 3.0), (-.10, .92, .10, 42, 2.8), (.58, .62, .10, 34, 2.6), (-.70, .50, -.05, 32, 2.6), (.10, .70, .68, 38, 2.7))):
        L.append(plume(C + F(dx, dy, dz) * 2.0 - (0, 0, 2), F(dx, dy, dz), F(0, .5, 1), l, w, -.42, A3(.010, .120, .090) if i % 2 == 0 else FUCH * .7, A3(.040, .500, .260) if i % 2 == 0 else ROSE * .9, 11, 3, i, larg=(.35, .7, .85, .9, .95, 1.0, .72, .05)))
    for z, r, m_ in ((63.5, 3.7, "filf"), (61.2, 3.6, "fil"), (59.0, 3.5, "filf")):
        L.append(anneau_(au(min(z, 62)) * (1, 1, 0) + (0, 0, z - 2), (1, 0, 0), (0, 1, 0), r, .62, m_, 17, 5))
    # Grelots de graines
    for i, l in enumerate((10, 14, 8)):
        p = au(48) + F(-.5 + .5 * i, -.8, 0) * 3.0
        L.append(graines([p, p + F(-.10 + .1 * i, -.25, -.4) * l * .5, p + F(-.10 + .1 * i, -.2, -1) * l], .72, GRAINES, seed=i))
    return L


arme_seule = baton


# ------------------------------------------------------------------ La tete
def tete_(k):
    sk = np.array(TEINT)
    trait_f = (.780, .030, .260)
    v, T = tete4(k, TEINT, dict(menton=(0, -.05, .15), menton2=(.05, -.05, .10), angle=(.10, -.05, .25), joue=(.85, -.75, .05), pommette=(.70, -.70, .35), nez=(0, -.55, -.40), base_nez=(0, -.20, -.10), aile=(.70, -.15, -.05), racine=(.10, -.35, .15), arcade=(.15, .15, .30), front=(0, .15, .20), tempe=(.15, 0, 0), bouche=(.40, -.20, .0), levre=(0, -1.05, -.05), coin_ext=(.30, .05, .40), coin_int=(.05, 0, -.05), haut=(0, .3, .35), cote=(-.05, 0, 0), nuque=(0, .25, 0)), 11800, 1.0,
                 iris=(.170, .085, .030), sourcil=(.018, .012, .012), levres=(.420, .100, .100), fronce=.16, epais=1.15, cils=True, trait_=1.2, fard=(.190, .040, .060), taches=0, regard=(.0, .0), retouche=sourire(.30, .2),
                 sourcils=[(1.05, 2.15), (2.3, 2.95), (3.9, 3.35), (5.4, 2.95), (6.6, 1.95)],
                 marques=[([(2.0, -2.2), (3.8, -2.6), (5.6, -2.3), (7.2, -1.2)], [.10, .17, .17, .08], trait_f, .95, True), ([(2.6, -3.1), (4.0, -3.5), (5.6, -3.2), (6.9, -2.2)], [.05, .09, .09, .04], trait_f, .92, True), ([(0, -9.5), (0, -11.6)], [.16, .12], trait_f, .92, False), *[([(x, -9.7 - .05 * i), (x + .02, -9.72 - .05 * i)], [.13, .13], (.060, .300, .140), .95, True) for i, x in enumerate((.75, 1.45, 2.15))],
                          *[([(x, z), (x + .02, z)], [.13, .13], trait_f, .95, False) for x, z in ((0, 4.6), (0, 5.5), (0, 6.3))], ([(6.0, 1.0), (7.1, 1.6)], [.03, .07], tuple(sk * .55), .40, True), ([(6.1, .5), (7.2, .6)], [.03, .06], tuple(sk * .55), .35, True), ([(2.3, -4.8), (3.1, -5.8), (3.3, -6.8)], [.02, .07, .02], tuple(sk * .55), .35, True)])
    cap = v.nu - .35
    T.append(tag(tailler(crane_cheveux(v, NOIR * 1.3, 6.9, 2.2, -7.2, .14, 0, 6.0, faces=2200, gonfle=.5, pointe_=.35), 2.2, .6), "head"))
    # Cheveux tires du front vers la couronne, et de la couronne vers la nuque
    J_ = []
    for i, a in enumerate(np.linspace(-1.62, 1.62, 23)):
        s, c = math.sin(a), math.cos(a)
        z0 = .60 - .46 * abs(s) ** 2.4 - .05 * math.exp(-(a / .22) ** 2) + .035 * math.sin(i * 2.7)
        J_.append((A3(s * .92, -c * .92, z0), A3(s * .80, -c * .80 + .06, z0 + .30), A3(s * .62, -c * .55 + .15, z0 + .68)))
    for i, a in enumerate(np.linspace(-1.5, 1.5, 15)):
        J_.append((A3(math.sin(a) * .45, .05 + .1 * abs(math.sin(a)), .95), A3(math.sin(a) * .85, .55, .62), A3(math.sin(a) * .92, .80, .05), A3(math.sin(a) * .42, .95, -.55)))
    for a in np.linspace(-1, 1, 7):
        J_.append((A3(a * .95, .35 + .5 * (1 - abs(a)), -.10), A3(a * .75, .85, -.30), A3(a * .30, 1.0, -.62)))
    T += longues(v, cap, J_[:23], 1.25, NOIR, NOIRC * 1.3, 9, .28, (-.10, .32, .55, .45), (.10, .62, .95, .90, .5), seed=5)
    T += longues(v, cap, J_[23:], 1.45, NOIR * 1.3, NOIRC * 2.0, 9, .52, (.10, .55, .75, .45), (.30, .85, 1.0, .85, .4), seed=6)
    li, l2 = lisiere(6.9, 2.2, -7.2, .35, -.35), lisiere(6.9, 2.2, -7.2, .35, .9)
    T.append(peigne(v, cap, 2300, lambda P: np.stack([P[:, 0] * .06, 0 * P[:, 0] + .75, 0 * P[:, 0] + .75], 1), 4.2, .11, NOIR, NOIRC, lambda P: li(P) & ~l2(P) & (P[:, 1] < 4), 4, (.0, .22, .42, .50)))
    # Couronne : une grosse natte qui fait le tour de la tete, liane et fleurs prises dedans
    a = np.linspace(-PI, PI, 25)
    U = np.stack([np.sin(a), -np.cos(a), .80 + .34 * np.cos(a)], 1)
    U = unit(U)
    R = rayons(v, cap, CT, U, 0, 22)
    P = CT + U * (flou(R, 1.2, 0, True) + 1.35)[:, None]
    P[-1] = P[0]
    T += natte_(P, (1.75, 1.85, 1.9, 1.85, 1.75), NOIR, NOIRC, 25, lambda p: unit(p - CT) * (1, 1, 1) + (0, 0, .35), "head", 2, .85, 5)
    q = P + U * 1.2 + np.stack([0 * a, 0 * a, .9 * np.sin(a * 6)], 1)
    T += tags(liane_(q, .42, 5.2, 3.6, 1.5, 7, dehors=lambda p: unit(p - CT) + (0, 0, .25)), "head")
    for a_, r, m, c0, c1 in ((.62, 5.0, 6, FUCH, ROSE), (1.12, 3.3, 5, A3(.80, .36, .03), A3(1.0, .78, .28)), (.20, 2.9, 5, FUCH, ROSE), (-1.25, 3.4, 6, FUCH, ROSE), (2.5, 3.6, 6, FUCH, ROSE), (-2.6, 3.0, 5, A3(.80, .36, .03), A3(1.0, .78, .28))):
        u = unit(A3(math.sin(a_), -math.cos(a_), .80 + .34 * math.cos(a_)))
        p = CT + u * (float(rayons(v, cap, CT, u[None], 0, 22)[0]) + 2.7)
        T += tags(fleur_(p, u, r, c0, c1, n=m, rangs=2 if r > 3.5 else 1, ouv=.40, seed=int(abs(a_) * 10)), "head")
    # Longue natte dans le dos
    X = [E0 + (0, 10.4, -3.0), E0 + (-1.6, 13.0, -9.0), (-5.6, 15.0, 145.0), (-8.6, 18.6, 130.0), (-9.6, 19.6, 114.0), (-9.0, 18.4, 98.0), (-8.4, 18.0, 90.0)]
    T += natte_(X, (2.3, 2.9, 3.0, 2.8, 2.4, 1.8), NOIR, NOIRC, 20, lambda p: (0, 1, 0), "hair", 2, .85, 9)
    T += natte_(X, (2.3, 2.9, 3.0, 2.8, 2.4, 1.8), NOIR, NOIRC, 14, lambda p: (0, 1, 0), "hair", 1, .80, 10, (-1,))[1:]
    S = spline(np.array(X), 60)
    b = np.linspace(0, 1, 40)
    q = np.array([S[int(x * 52)] + A3(math.sin(x * 15) * 2.7, 1.2 + 1.5 * math.cos(x * 15), 0) for x in b])
    T += tags(liane_(q, .45, 6.4, 4.0, 1.7, 9, dehors=lambda p: A3(p[0] * .1 + .5 * math.sin(p[2]), 1, .1), fleurs=4, rf=2.6), "hair")
    e, d = S[53], unit(S[53] - S[49])
    for i, m_ in enumerate(("filf", "fil", "filf")):
        T.append(tag(net(tube([e + d * (i * 1.1 - 1.0), e + d * (i * 1.1)], [2.15, 2.15], 9, M[m_]), 24), "hair"))
    K, g = [], np.random.default_rng(3)
    for i in range(16):
        a_ = i * TAU / 16
        f = A3(math.cos(a_), .8 * math.sin(a_), 0)
        l = g.uniform(8, 13)
        K.append(([e + f * .8, e + d * l * .35 + f * 1.8, e + d * l * .7 + f * 1.6, e + d * l + f * .3], .8, NOIR, NOIRC, f))
    T.append(tag(poils(K), "hair"))
    for s in (1, -1):                                                              # meche devant l'oreille, boucles de jade
        p = E0 + A3(s * 6.8, -2.6, 3.0)
        T.append(tag(meche4([p, p + (s * .7, -.6, -4.0), p + (s * .2, -1.0, -8.5), p + (s * .9, -1.0, -13.5)], .60, NOIR, NOIRC, 10, (.4, 1, .9, .6, .03), dehors=(s * .7, -.7, 0), vrille=s * .5), "head"))
        p = e0(s * 8.1, 1.8, -3.4)
        T += tags([anneau_(p - (0, 0, 1.6), (0, 1, 0), (0, 0, 1), 1.75, .42, "cuivre", 17, 5), net(lathe([(.05, -.4), (1.25, -.35), (1.4, 0), (1.25, .35), (.05, .4)], 10, M["jade"], "disque"), 24)], "head")
        q = T[-1]
        setV(q, getV(q)[:, (2, 0, 1)] * (1, 1, 1) + p - (0, 0, 1.6))
        T.append(graines([p - (0, 0, 3.5), p - (s * -.1, .1, 5.2), p - (0, 0, 7.2)], .52, GRAINES, seed=4, t="head"))
        T.append(tag(feuille_(p - (0, 0, 7.0), (0, 0, -1), (s, -.4, 0), 4.2, 1.2, FUCH, ROSE, None, "lance", .1, .2, 6, 3, .25), "head"))
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le corps
def champion86():
    reset()
    rig("Quinn")
    axes_main()
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(vert=8.0, rebozo=5.5, cuirb=5.0)
    o = []
    k = Chair(o, "femme", {"chest": 1.10, "clav": 1.04, "spine": 1.06, "pelvis": 1.12, "neck": 1.02, "upper": 1.10, "fore": 1.10, "mi": 1.04, "hand": 1.02, "thigh": 1.10, "shin": 1.08})
    carrure(k, 3.4, 1.0)
    v, T = tete_(k)
    tv, D = k.vt, k.T
    robe(o, k, tv, D)
    membres(o, k)
    epaules(o, k)
    dos_(o, k, tv, D)
    o += pour_arme(incline(baton(), AXE()))
    leger(o, ("feutreb",), .60, 1500)
    for q in o + T:
        if q.name.startswith("cou"):
            apply_mod(q, "DECIMATE", ratio=.38)
    log("corps")
    return o, T


def robe(o, k, tv, D):
    """Huipil de coton brode, jupe fendue a gauche, tablier fuchsia, pan vert ; ceinture de graines."""
    av = lambda x, z, e: tv.onto(D, [(x, 0, z)], (0, -1, 0), e)[0]
    o.append(repere_etoffe(chairm_(k, TRONC, lambda p: (p[:, 2] > 96) & (p[:, 2] < 146) & (np.abs(p[:, 0]) > 9.5) & (p[:, 1] > -8.0) & (p[:, 1] < 9.5), TEINT, "auto", .30, "coton", "corsage", .4)))
    o.append(chairm_(k, TRONC + TETE, lambda p: (p[:, 2] > 133.5) & (p[:, 2] < 152) & (np.abs(p[:, 0]) < 14.5) & (p[:, 1] < 6), TEINT, "auto", .45, nom="gorge", gonfle=-.35))
    # Le huipil : devant et dos, encolure carree, flancs ouverts et laces
    enc = lambda a: 149.0 - 9.6 * sstep(.66, .46, np.abs(a)) + 0 * a
    H_, GH = tronc(k, D, -1.42, 1.42, enc, lambda a: 102.0 + 0 * a, "coton", "filf", 2.5, 0, 35, 13, (1, 1, 1, 1), .75, .6, (.75, .35), "auto", plis=.2)
    o.append(H_)
    H2, _ = tronc(k, D, PI - 1.42, PI + 1.42, lambda a: 151.0 + 0 * a, lambda a: 102.0 + 0 * a, "coton", "filf", 2.5, 0, 31, 12, (0, 1, 1, 1), .75, .6, (.75, .35), "auto", plis=.2)
    o.append(H2)
    P_, GP = tronc(k, D, -.60, .60, 139.0, lambda a: 118.0 - 5.0 * (1 - np.abs(a) / .6), "fuch", "fil", 3.5, 0, 17, 9, (1, 1, 1, 1), .5, .5, None, "chest")   # plastron brode
    o.append(P_)
    P2, _ = tronc(k, D, PI - .95, PI + .95, 148.0, lambda a: 127.0 - 6.0 * (1 - np.abs(a - PI) / .95), "fuch", "fil", 3.5, 0, 23, 9, (0, 1, 1, 1), .5, .5, None, "chest")
    o.append(P2)
    SH, SD = surface(H_), surface(H2)
    for s in (1, -1):                                                              # lacets des flancs
        for i in range(6):
            z = 104 + i * 5.2
            p, q = SH(s * 1.32, z, .5), SD(s * 1.82, z + 2.6, .5)
            m = (p + q) / 2 + A3(s * .3, 0, 0)
            o.append(tag(net(tube([p, m, q], .34, 4, M["filv"]), 26), "chest" if z > 114 else "belly"))
    # Jupe de dessous, jupe fendue
    o.append(jupe([(14.6, 103), (18.6, 88), (20.4, 64)], 6, 1.2, "vertf_", None, squash=.88, y=-1.0, seed=4, m=60, n=10, nu=56, nv=8, wave=.30))
    q = jupe([(15.2, 104), (19.6, 90), (22.6, 62), (26.0, 28)], 9, 2.2, "coton", "filf", ouvert=1.15, centre=.52, squash=.88, y=-1.0, seed=2, bord=.9, n=20, m=96, nu=80, nv=14, wave=.42, ourlet=lambda a: 1.6 * np.sin(a * 3))
    o.append(q)
    J_ = surface(q)
    ond = lambda P: .42 * np.clip((104 - P[:, 2]) / 76, 0, 1) ** 1.4
    # Tablier fuchsia devant a droite, pan vert sur la hanche droite et derriere
    q1, G1 = pan_sur(J_, lambda t: (-.78 + .02 * t, -.13 + .01 * t), (99, 44), 2.5, "fuch", "fil", 15, 9, .5, .6, "skirt", ond, bas=lambda u: -5.0 * (1 - abs(u * 2 - 1)))
    o.append(q1)
    q2, G2 = pan_sur(J_, lambda t: (-2.55 - .10 * t, -.90 + .04 * t), (99, 60), 2.2, "vert", "fil", 13, 17, .6, .7, "skirt", ond, bas=lambda u: -16.0 * (1 - u) + 1.5 * math.sin(u * 9))
    o.append(q2)
    q3, G3 = pan_sur(J_, lambda t: (2.55, 3.55), (99, 50), 2.5, "fuch", "fil", 13, 11, .5, .6, "skirt", ond, bas=lambda u: -5.0 * (1 - abs(u * 2 - 1)))
    o.append(q3)
    g = np.random.default_rng(1)
    for G, nb in ((G1, 7), (G3, 8), (G2, 13)):                                     # franges de graines au bas des pans
        for i in range(nb):
            u = (i + .5) / nb
            p = bil(G, np.array(u), np.array(1.0))
            d = unit(p * (1, 1, 0) + (0, 1, 0))
            l = g.uniform(4.5, 7.5)
            r = graines([p + d * .4, p + d * .7 - (0, 0, l * .5), p + d * .5 - (0, 0, l)], .80, (GRAINES * 2)[i % 6:], seed=i)
            o.append(tag(r, "skirt", ond))
    # Ceinture : large tissage, rangs de graines, medaillon de fleur
    B_, _ = tronc(k, D, -PI, PI, lambda a: 108.0 - 1.0 * np.cos(a), lambda a: 99.5 - 1.0 * np.cos(a), "fuch2", "fil", np.linspace(3.2, 4.3, 5)[:, None], 0, 57, 5, (1, 1, 0, 0), .55, .8, None, "belly")
    o.append(B_)
    for j_, (z, sag, r, K, a0, a1) in enumerate(((97.5, 3.0, 1.15, GRAINES, -2.9, 2.9), (95.5, 6.5, 1.05, (NOIRG, IVOIRE, ROUGE), -2.2, 1.5), (93.5, 10.0, 1.0, (JAUNE_, VERTC, ROUGE, VERTC), -1.4, 2.4))):
        nb = 5
        A = np.linspace(a0, a1, nb * 8 + 1)
        P = [J_(a, z - sag * abs(math.sin((a - a0) / (a1 - a0) * PI * nb)) ** .8, 3.6 + .5 * j_) for a in A]
        o.append(graines(P, r, K, seed=j_, t="pelvis"))
    c = av(-2.0, 102.5, 5.4)
    o += tags(cabochon(tuple(c), 3.4, 3.4, "jade", "cuivre", (-.12, -1, 0), 1.0, 14, .8), "belly")
    o += tags(fleur_(c + (-.1, -1.4, 0), (-.12, -1, 0), 2.6, FUCH, ROSE, n=6, ouv=.3, seed=2), "belly")
    # Bourse de semis et petite calebasse, a gauche
    a = .98
    n = A3(math.sin(a), -math.cos(a), 0)
    p = J_(a, 87, 3.4)
    L = [tailler(poutre([p + (0, 0, -6.4), p + (0, 0, -1.5), p + (0, 0, 4.6)], [3.2, 5.0, 3.6], [1.8, 3.1, 1.7], "cuirb", tuple(n), 3, 10, 6, 20), 3, .5), net(tube([p + (0, 0, 4.0) + (n * math.cos(b) * 2.1 + np.cross(n, (0, 0, 1)) * math.sin(b) * 3.8) for b in np.linspace(0, TAU, 13)], .55, 5, M["filf"]), 28)]
    for i in range(3):
        L.append(feuille_(p + (0, 0, 5.0) + n * .5, unit(A3(-.5 + .5 * i, 0, 1) + n * .5), n + (0, 0, .4), 6.5, 2.0, VERTF * 1.5, VERTC, None, "coeur", .4, .2, 7, 3, .3, seed=i))
    L.append(graines([p + n * 3.2 + (0, 0, -.5), p + n * 3.6 + (0, 0, -3.5), p + n * 2.4 + (0, 0, -8.0)], .7, GRAINES, seed=8))
    o += tags(L, "pelvis")
    # Colliers
    for j_, (z, h, w, r, K) in enumerate(((147.9, 2.0, 10.4, 1.15, GRAINES), (147.0, 11.0, 10.2, 1.05, (ROUGE, IVOIRE, ROUGE, VERTC)), (145.6, 17.0, 11.2, .95, (NOIRG, JAUNE_, NOIRG, ROUGE)))):
        t = np.linspace(-1, 1, 25)
        X = np.array([(w * math.sin(x * PI / 2), 0, z - h * math.cos(x * PI / 2) ** .8) for x in t])
        e = np.abs(.77 * X[:, 0] + .64 * (X[:, 2] - 130.5))                          # le collier passe par-dessus le rebozo
        P = np.array([tv.onto(D, [q], (0, -1, 0), (1.0 if j_ == 0 else 4.3) + 2.3 * float(sstep(6.0, 3.2, y)))[0] for q, y in zip(X, e)])
        o.append(graines(P, r, K, seed=j_ + 5, t="chest"))
    c = av(0, 127.6, 7.0)
    o += tags([net(lathe([(.05, -.6), (3.3, -.5), (3.7, 0), (3.3, .5), (1.3, .6), (.05, .2)], 14, M["jade"], "soleil"), 22)], "chest")
    setV(o[-1], getV(o[-1])[:, (0, 2, 1)] * (1, -1, 1) + c)
    for i in range(8):
        b = i * TAU / 8
        o.append(tag(net(pointe([c + A3(math.cos(b) * 3.6, 0, math.sin(b) * 3.6), c + A3(math.cos(b) * 5.6, -.2, math.sin(b) * 5.6)], .8, .05, "cuivre", 4, 4, None, [1, .05]), 14), "chest"))


def membres(o, k):
    """Bras nus peints, manches courtes, bracelets ; jambes nues, sandales, une liane qui grimpe."""
    enc = (.62, .024, .200)

    def dessin_(t):
        A = np.zeros_like(t.A)
        for z0, z1, ge, n in ((-12.6, -12.0, "plein", 1), (-11.6, -8.8, "dents", 7), (-8.4, -7.8, "plein", 1), (-6.8, -3.6, "losange", 5), (-2.6, -2.0, "plein", 1), (4.8, 5.4, "plein", 1), (5.8, 8.4, "dents_", 7), (8.9, 9.5, "plein", 1)):
            A = np.maximum(A, frise(t, z0, z1, ge, n))
        t.pose(enc, A * .92)
    for s, c_ in ((1, "l"), (-1, "r")):
        q = chairm_(k, BRAS + AVANT, lambda p, s=s: p[:, 0] * s > 0, TEINT, "auto", .62, nom="bras")
        o.append(tatoue(q, k.b * (s, 1, 1), k.c * (s, 1, 1), "bras_" + c_, dessin_))
        o.append(main_(k, s, teint=TEINT, ratio=.55))
    manche_(k, "coton", "lr", ((.44, .62, .85, 1.0), (4.2, 2.9, 2.1, 1.9)), (.44, 1.0), 5, "filf", 6, 1.3, ((.86, .10, 40, .8),), (1, 0), dome=.60, m=44, n=16, nv=11)
    TH = np.linspace(-PI, PI, 21)
    for c_, L in (("l", ((.10, 1.0), (.17, .95), (.24, 1.0))), ("r", ((.10, .95), (.17, 1.0)))):
        for i, (t, r) in enumerate(L):
            P = enroule(k.vb, k.A, k.c, k.b, TH[None], np.full((1, 21), t) + .015 * np.sin(TH + i), .9, 18, 0)[0]
            P[-1] = P[0]
            k.membre(graines(P, r, (GRAINES, (IVOIRE, FUCH, IVOIRE, VERTC), (NOIRG, JAUNE_, ROUGE))[(i + (c_ == "r")) % 3], seed=i), "lowerarm_l", c_)
    k.membre(gaine(k.vb, k.A, k.b, k.a, (.16, .34), ((.16, .34), (.9, 1.0)), "vertf_", "fil", 0, 0, (), 6, 30, .55, .5, (1, 1), nv=4, seed=6), "upperarm_l", "r")
    for i in range(5):                                                              # brassard de plumes, a droite
        a = -1.2 + .6 * i
        p = enroule(k.vb, k.A, k.b, k.a, np.array([[a]]), np.array([[.17]]), 1.6, 18, 0)[0, 0]
        e = unit(p - (k.b + (k.a - k.b) * .17))
        k.membre(plume(p, unit(unit(k.b - k.a) + e * .22), e, 9 + 2 * (i % 2), 1.9, .15, FUCH * .7 if i % 2 else A3(.010, .120, .090), ROSE if i % 2 else A3(.040, .500, .260), 7, 1, i), "upperarm_l", "r")
    # Jambes
    q = chairm_(k, CUISSE + TIBIA, lambda p: (p[:, 2] < 92) & (p[:, 2] > 11), TEINT, "auto", .34, nom="jambes")
    o.append(q)
    o.append(chairm_(k, PIED, lambda p: p[:, 2] < 14, TEINT, "auto", .22, nom="pieds"))
    vj = k.vj
    k.membre(tailler(plaque(vj, k.L, .1, 1.3, np.maximum(vj.Z - 2.0, .02 - vj.Z), "cuirb", 1300, .3), 3.0, .6), "foot_l")
    k.membre(tailler(plaque(vj, k.L, .35, 1.6, np.maximum(np.abs(vj.Z - 1.7) - .55, .02 - vj.Z), "filf", 900, .3), 3.0, .3), "foot_l")
    for y0, w_, m_ in ((-13.4, 1.0, "cuirb"), (-8.8, 1.4, "fuch2"), (-3.6, 1.0, "cuirb")):
        k.membre(tailler(plaque(vj, k.L, .10, 1.0, np.maximum(np.abs(vj.Y - y0 + .35 * vj.Z - .25 * (vj.X - 14)) - w_, 1.5 - vj.Z), m_, 520, .3), 2.4, .5), "foot_l")
    k.membre(gaine(vj, k.L, k.p, k.g, (-.02, .20), ((-.02, .20), (.8, 1.1)), "cuirb", "filf", 0, 0, (), 7, 30, .5, .5, (1, 1), nv=6, seed=3), "calf_l")
    for z, r, K in ((20.5, .95, GRAINES), (23.0, .80, (IVOIRE, FUCH, NOIRG))):
        P = enroule(vj, k.L, k.p, k.g, TH[None], ((z + .6 * np.sin(TH) - k.p[2]) / (k.g[2] - k.p[2]))[None], 1.0, 18, 0)[0]
        P[-1] = P[0]
        k.membre(graines(P, r, K, seed=int(z)), "calf_l")
    x = np.linspace(0, 1, 40)                                                       # liane : de la cheville gauche au genou
    P = enroule(vj, k.L, k.p, k.g, (x * TAU * 1.9 + .6)[None], (.24 + .86 * x)[None], .8, 18, 0)[0]
    for q in liane_(P, .55, 6.0, 4.6, 1.9, 12, dehors=lambda p: (p - (k.p + (k.g - k.p) * ((p[2] - k.p[2]) / (k.g[2] - k.p[2])))) * (1, 1, 0) + (0, 0, .3), fleurs=4, rf=2.6):
        k.membre(q, "calf_l", "l")


def epaules(o, k):
    """Epaulieres : grandes feuilles nervurees de fuchsia a gauche, avec une petite gueule ; trois feuilles et des fleurs a droite."""
    c = k.a + A3(-.5, .5, 7.6)
    L = []
    for a, e, l, w, f in ((-1.15, .24, 24, 6.0, .46), (-.45, .10, 28, 6.8, .42), (.30, .12, 29, 7.0, .42), (1.0, .20, 25, 6.2, .46)):
        d = A3(math.cos(a), math.sin(a), e)
        L.append(feuille_(c + d * 1.0 - (0, 0, 1.2), d, (0, 0, 1), l, w, VERTF * 1.4, VERTC * .95, A3(.62, .05, .25), "large", f, .16, 12, 5, .7, .04, .26, seed=int(l)))
    for a, e, l, w in ((-.85, .25, 17, 4.8), (-.05, .28, 20, 5.2), (.75, .28, 17, 4.8)):
        d = A3(math.cos(a), math.sin(a), e)
        L.append(feuille_(c + d * .5 + (0, 0, .6), d, (0, 0, 1), l, w, VERTF * 2.0, VERTC * 1.2, A3(.75, .07, .30), "large", .55, .18, 10, 5, .6, .04, .24, seed=int(l) + 5))
    L += gobeuse(c + (3.0, -1.5, 6.0), (.72, -.62, .30), (0, .1, 1), 5.0, .75, 3, 9, tige=[c + (1.5, .5, 3.5), c + (-1.0, .5, -1.0)])
    L += fleur_(c + (-3.0, -4.6, 1.6), (-.1, -.8, .7), 4.6, FUCH, ROSE, n=6, rangs=2, ouv=.35, seed=9)
    o += tags(L, "pad_l")
    c = c * (-1, 1, 1)
    L = []
    for a, l, w in ((PI + 1.0, 17, 4.6), (PI + .1, 20, 5.0), (PI - .8, 18, 4.8)):
        d = A3(math.cos(a), math.sin(a), .14)
        L.append(feuille_(c + d * .5, d, (0, 0, 1), l, w, VERTF * 1.6, VERTC, A3(.62, .05, .25), "lance", .55, .20, 10, 5, .6, .05, seed=int(l)))
    L += fleur_(c + (1.6, -3.6, 2.0), (-.2, -.7, .8), 4.0, A3(.80, .36, .03), A3(1.0, .78, .28), n=6, ouv=.35, seed=3)
    L += fleur_(c + (-2.0, -.6, 2.4), (-.5, -.2, .9), 3.2, FUCH, ROSE, n=5, ouv=.45, seed=6)
    o += tags(L, "pad_r")


def dos_(o, k, tv, D):
    """Rebozo raye noue en travers, qui porte une calebasse d'ou sort tout un jardin."""
    q = baudrier(tv, D, (0, -1, 130.5), (-.64, 0, .77), 3.1, 4.8, "rebozo", "filf")
    q = q[0] if isinstance(q, tuple) else q
    o.append(tag(q, "auto"))
    c, h = A3(6.5, 21.5, 119.0), unit(A3(.22, .20, 1))
    e1 = unit(np.cross(h, (0, 1, 0)))
    e2 = np.cross(h, e1)
    R = np.stack([e1, e2, h], 1)
    q = net(lathe([(.1, -13), (6.0, -12.2), (10.0, -7.5), (11.0, -1.5), (9.2, 4.5), (5.4, 8.6), (3.9, 11.5), (4.0, 14.0), (5.2, 16.0), (4.4, 16.4), (3.2, 14.6)], 18, M["calebasse"], "gourde"), 26)
    o.append(tag(repere_etoffe(q, (0, 0), 10.0), "chest"))
    setV(q, getV(q) @ R.T + c)
    f = lambda u, w: tuple(c + R @ A3(math.cos(TAU * u) * r_(w, u), math.sin(TAU * u) * r_(w, u), -13.8 + 15.0 * w + 2.4 * math.sin(TAU * u * 2 + 1) * w))
    r_ = lambda w, u: float(np.interp(w, [0, .15, .45, .75, 1], [1.5, 7.6, 12.0, 12.4, 11.4])) + .7 * math.sin(u * TAU * 7) * w
    G = np.array([[f(u, w) for u in np.linspace(0, 1, 40, endpoint=False)] for w in np.linspace(1, 0, 10)])
    o.append(tag(coque(G, "rebozo", "filf", tuple(c), .6, .6, .2, .14, -.4, 40, 9, True, (1, 0, 0, 0), True, angle=26), "chest"))
    for s, P in ((1, [(-14.0, 11.0, 147), (-8.0, 19.0, 138), c + R @ A3(-9.5, 1.0, 2.0)]), (1, [(17.5, 6.0, 101), (16.5, 14.0, 106), c + R @ A3(9.8, 0, -4.0)])):
        o.append(ruban(np.array(P), 3.4, "rebozo", "filf", (0, 0, 1), "chest", 0, .6, .5, 14, [.8, 1, .9], dehors=(0, 0, 122)))
    L = noue(c + R @ A3(0, 11.6, 3.0), (0, 1, 0), (0, 0, 1), "rebozo", .8)
    o += tags(L if isinstance(L, list) else [L], "chest")
    # Le jardin
    b = c + h * 15.0
    L = []
    for d, l, w, f in (((.55, .30, .85), 34, 6.6, .75), ((-.20, .55, .95), 30, 6.0, .70), ((.95, .25, .35), 27, 5.6, .60), ((.15, .10, 1.0), 25, 5.0, .45)):
        L.append(feuille_(b - h * 2, d, A3(0, .3, 1) - A3(*d) * .2 + A3(*d) * (1, 1, 0) * -.6, l, w, VERTF * 1.5, VERTC, A3(.62, .05, .25), "large", f, .18, 12, 5, .7, .05, .24, seed=int(l)))
    L += gobeuse(b + (7.0, 1.0, 22.0), (.62, .25, .62), (-.5, .2, .8), 6.4, .85, 5, 11, tige=[b + (5.0, 3.5, 14.0), b + (1.0, 2.0, 5.0), b - h * 2])
    L += gobeuse(b + (-6.0, 6.0, 9.0), (-.45, .85, .20), (0, 0, 1), 4.4, .6, 7, 9, langue_=False, tige=[b + (-3.0, 3.0, 6.0), b - h * 2])
    L += fleur_(b + (2.5, 5.0, 4.0), (.2, .9, .45), 6.0, FUCH, ROSE, n=7, rangs=2, ouv=.35, seed=5)
    L += fleur_(b + (-1.0, 3.6, 1.0), (-.4, .9, .2), 3.8, A3(.80, .36, .03), A3(1.0, .78, .28), n=5, ouv=.4, seed=8)
    P = [b, b + (4.0, 4.0, 2.0), b + (9.0, 7.0, -6.0), b + (11.5, 6.5, -18.0), b + (10.0, 5.5, -30.0), b + (12.0, 4.5, -40.0)]
    L += liane_(P, .60, 6.0, 5.2, 2.2, 15, dehors=lambda p: A3(.3, 1, .1), fleurs=4, rf=2.8)
    o += tags(L, "chest")


if __name__ == "__main__":
    recule(1.12, 8)
    principal2(globals())
