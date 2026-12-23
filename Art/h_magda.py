"""Magda, la Forgeronne : tablier de plaques rivetees, chaudiere legere dans le dos, marteau qui se deplie en canon (voir CHAMPIONS_60.md, 66).

Deux corps complets, une seule planche de textures :
  pool.ps1 'h_magda:croquis66'    -> K66_*.png (marteau) et K66B_*.png (canon)
  pool.ps1 'h_magda:champion66'   -> T_H66_C/_M/_N.png et la reunion corps + marteau + canon (SK_H66.mesh, copie dans Saved/Art/brut)
  pool.ps1 'finition:66'          -> une seule fois, sur la reunion : le canon recoit la meme usure
  pool.ps1 'h_magda:partage66'    -> SK_H66.mesh (corps + marteau) et SK_H66B.mesh (corps + canon), memes UV, memes textures T_H66_*
"""
import os
import shutil
import struct
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot65 import *

brancher(sys.modules[__name__])
SQUELETTE = "Quinn"
TEINT = (.610, .365, .262)
CHATAIN, CLAIRC, GRIS = A3(.110, .050, .024), A3(.330, .175, .080), A3(.430, .390, .360)
NOIRCI = (.060, .046, .044)
ZC = -21.0
DX = -260.0                                                                        # le canon est cuit a cote du corps, sans lui faire d'ombre


# ------------------------------------------------------------------ Matieres
def matieres_():
    tissage()
    taches()
    veines()
    x, y, tr = plan2(256)
    motif("pois", np.maximum(tr(np.hypot(x - .5, y - .5) - .17), tr(np.hypot(x + .5, y + .5) - .17)).astype(np.float32))
    mats3(toile=S_((.400, .325, .220)), pantalon=S_((.075, .066, .068)), foulard=S_((.225, .058, .034)), tablierc=CUIR_((.215, .100, .044)), cuirn=CUIR_((.060, .038, .030)), gants=CUIR_((.260, .125, .050)), fil=S_((.560, .420, .230)),
          cuivre=LAITON_((.480, .185, .070)), laiton=LAITON_((.560, .360, .110)), email=((.700, .640, .500), dict(rough=.3, edge=1.0, ao=4, bump=0, cavity=.6)), papier=S_((.620, .500, .330)))
    acier_("fer", (.090, .086, .092), rough=.42, lo=.5, hi=2.0, edge=2.2, bump=.12, scale=.06)
    acier_("fer_c", (.140, .130, .134), rough=.38, lo=.45, hi=2.1, edge=2.2, bump=.12, scale=.06)
    acier_("tranchant", (.165, .148, .146), rough=.34, lo=.42, hi=2.2, edge=2.4, bump=.14, scale=.06)
    braise_("braise", (1.0, .40, .06))
    braise_("braise2", (1.0, .74, .36))
    brode("tranchant", "taches", 15.0, (.52, .34, .24), None, .0, .8, ton=True)      # suie et couleurs de chauffe
    brode("fer_c", "taches", 13.0, (.60, .44, .34), None, .0, .7, ton=True)
    brode("toile", "taches", 20.0, (.46, .42, .40), None, .0, .85, ton=True)
    brode("pantalon", "taches", 24.0, (1.9, 1.7, 1.5), None, .0, .6, ton=True)
    brode("tablierc", "taches", 26.0, (.34, .32, .34), None, .0, .85, ton=True)
    brode("foulard", "pois", 3.4, (.560, .420, .250), None, .0, .85)
    for n, c in (("fer", (.22, .21, .22)), ("fer_c", (.46, .45, .45)), ("tranchant", (.70, .69, .70)), ("cuivre", (.66, .34, .17)), ("laiton", (.74, .54, .24)), ("braise", (1, .55, .15)), ("braise2", (1, .84, .52))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Armes
def bloc(L, c, ouvert=False):
    """Tete de forge commune aux deux formes, axe long Y : face polie a +Y, panne a -Y, coeur incandescent derriere les ouies."""
    c = A3(*c)
    P = lambda Y, W, H_, m, an=20, ex=5: L.append(poutre([c + (0, y, 0) for y in Y], W, H_, m, (0, 0, 1), ex, 12, len(Y), an))
    P((-9.5, 9.5), [7.4], [8.4], "fer")
    for s in (1, -1):                                                              # colliers et fentes de braise
        P((s * 8.2, s * 8.8, s * 11.2, s * 11.8), [8.0, 9.0, 9.0, 8.2], [9.0, 10.0, 10.0, 9.2], "fer_c")
        P((s * 11.4, s * 14.0), [7.2], [8.2], "braise2", 0)
    P((13.4, 14.2, 20.4, 21.6), [8.4, 10.0, 10.0, 8.8], [9.4, 11.0, 11.0, 9.8], "tranchant")
    P((21.5, 22.1), [6.4, 6.0], [7.4, 7.0], "fer_c")
    for y in (15.4, 18.8):
        P((y - .35, y + .35), [10.25], [11.25], "fer")
    if not ouvert:                                                                 # panne en coin
        P((-13.4, -14.4, -19.0, -26.0, -28.6), [8.2, 9.4, 8.2, 4.0, 1.6], [9.2, 10.4, 10.0, 8.6, 7.6], "tranchant")
    else:                                                                          # la panne s'ouvre en deux machoires
        for s in (1, -1):
            K = [c + (0, -13.0, s * 5.0), c + (0, -17.0, s * 9.4), c + (0, -23.5, s * 13.6), c + (0, -31.0, s * 14.8)]
            L.append(poutre(K, [8.2, 9.2, 7.0, 3.4], [2.8, 3.0, 2.2, .5], "tranchant", (0, 0, 1), 4, 12, 9, 20))
            L.append(net(tube([c + (0, -12.5, s * 5.2) + (x, 0, 0) for x in (-8.6, 8.6)], [1.9, 1.9], 9, M["cuivre"]), 22))
    for s in (1, -1):                                                              # flancs : ouies, plaque rivetee, tuyau
        for y in (-4.6, 0, 4.6):
            L.append(poutre([c + (s * 7.5, y, -4.9), c + (s * 7.9, y, 0), c + (s * 7.5, y, 4.9)], [1.45], [.55], "braise2", (1, 0, 0), 3, 8, 4, 0))
            for d in (-2.1, 2.1):
                L.append(poutre([c + (s * 7.4, y + d, -5.6), c + (s * 8.2, y + d, 0), c + (s * 7.4, y + d, 5.6)], [.5], [.7], "fer_c", (1, 0, 0), 4, 8, 4, 20))
        L += boulons([c + (s * 9.0, y, z) for y in (-10, 10) for z in (-6.8, 0, 6.8)], [(s, 0, 0)] * 6, 1.15, "cuivre")
        L += boulons([c + (s * 10.0, 17.2, z) for z in (-7.4, 7.4)], [(s, 0, 0)] * 2, 1.2, "fer")
    return L


def marteau():
    """Marteau de forge : manche a coulisse, canon replie en deux demi-tubes sous la tete."""
    L = []
    bloc(L, (0, 0, 66))
    L.append(net(lathe([(2.0, -46), (2.1, -44), (2.0, 20), (2.5, 24), (2.5, 54), (3.2, 57)], 10, M["fer"], "manche"), 20))
    poignee(L, -9.5, 9.5, 2.0, "cuirn", "cuivre", 1.9, 1.05)
    poignee(L, -40, -26, 2.1, "tablierc", "cuivre", 1.9, 1.05)
    bagues(L, [(-11.5, 1.4, 3.1), (11.5, 1.4, 3.1), (-24, 1.2, 3.0), (-42, 1.3, 3.1), (20.5, 1.9, 4.0)], "cuivre", seg=10)
    for s in (1, -1):                                                              # demi-tubes : le canon attend
        a = np.linspace(-1.25, 1.25, 9)[None]
        z = np.linspace(22.5, 53, 5)[:, None]
        G = np.stack([s * (2.0 + 4.0 * np.cos(a) + 0 * z), 5.0 * np.sin(a) + 0 * z, z + 0 * a], 2)
        L.append(coque(G, "fer", "fer_c", (0, 0, 38), 1.0, .8, .25, .2, -.6, 9, 5, False, (1, 1, 1, 1), angle=22))
        for z0 in (29, 38, 47):
            G = np.stack([s * (2.0 + 5.0 * np.cos(a) + 0 * z[:2]), 6.0 * np.sin(a) + 0 * z[:2], np.array([[z0 - 1.1], [z0 + 1.1]]) + 0 * a], 2)
            L.append(coque(G, "cuivre", None, (0, 0, z0), .6, .3, .1, .1, -.6, 9, 1, False, (0, 0, 0, 0), angle=22))
        L.append(net(tube([(s * 6.6, -3.0, 24), (s * 7.0, -3.4, 38), (s * 7.6, -4.6, 52), (s * 7.8, -5.4, 57.5)], [.7, .7, .7, .7], 7, M["cuivre"]), 24))
        L.append(poutre([(s * 3.4, 0, 53), (s * 5.0, 0, 56), (s * 5.6, 0, 58.5)], [3.4, 4.4, 5.2], [1.4, 1.6, 1.8], "fer_c", (1, 0, 0), 4, 10, 4, 20))
        L.append(net(tube([(s * 1.4, 4.9, 24), (s * 1.4, 4.9, 53)], [.55, .55], 5, M["braise"]), 0))
        L.append(net(tube([(s * 1.4, -4.9, 24), (s * 1.4, -4.9, 53)], [.55, .55], 5, M["braise"]), 0))
    # Dessus : trappe de chargement ; talon : contrepoids et crochet
    L += [tour([(5.6, 74.0), (6.4, 74.6), (6.4, 76.6), (5.2, 77.6), (3.6, 77.6)], "fer_c", "z", (0, 0, 0), 14), tour([(3.6, 76.4), (3.6, 77.2), (.1, 78.0)], "braise", "z", (0, 0, 0), 12, angle=0)]
    for i in range(4):
        a = i * TAU / 4 + .4
        L.append(poutre([(math.cos(a) * 1.0, math.sin(a) * 1.0, 78.2), (math.cos(a) * 5.6, math.sin(a) * 5.6, 77.8)], [.6], [.5], "fer", (0, 0, 1), 4, 6, 2, 20))
    L += [tour([(2.2, -46), (3.8, -47), (4.4, -50), (4.4, -54), (3.0, -57), (.1, -57.6)][::-1], "fer_c", "z", (0, 0, 0), 8), anneau_((0, 0, -59.6), (1, 0, 0), (0, 0, 1), 2.4, .55, "cuivre", 13, 6)]
    for l, w, sd, d in ((21, 1.8, 1, (.2, -.75, -.7)), (14, 1.5, 3, (-.3, -.85, -.45))):
        ruban_(L, (0, -1.6, 17.5), l, w, "foulard", None, sd, d)
    return L


def canon():
    """La meme tete, retournee : la panne s'ouvre en machoires autour du tube, le manche replie sert de crosse."""
    L = []
    c = A3(0, -8.0, ZC + 4)
    bloc(L, c, True)
    T_ = lambda pr, m_, seg=14, an=22: L.append(tournee(pr, m_, (0, 0, ZC + 4), seg, an))
    # Tube : la braise se voit entre les nervures
    T_([(5.0, 19), (5.4, 24), (4.8, 66), (5.0, 78)], "braise", 12, 0)
    for i in range(6):
        a = i * TAU / 6 + PI / 6
        n_ = A3(math.cos(a), 0, math.sin(a))
        L.append(poutre([A3(0, -20, ZC + 4) + n_ * 6.0, A3(0, -46, ZC + 4) + n_ * 5.7, A3(0, -77, ZC + 4) + n_ * 5.6], [2.3, 2.0, 1.9], [1.3, 1.1, 1.1], "fer", tuple(n_), 4, 8, 5, 20))
    for av, r in ((25, 8.0), (39, 7.6), (53, 7.4), (67, 7.4)):
        T_([(r - 1.2, av - 1.9), (r, av - 1.4), (r + .3, av), (r, av + 1.4), (r - 1.2, av + 1.9)], "cuivre")
    T_([(5.4, 75), (7.6, 76), (8.4, 79), (9.8, 85), (10.4, 89), (10.0, 91), (7.6, 91.4), (6.2, 88), (5.6, 80), (.1, 79.6)], "fer_c", 16)
    T_([(.1, 82), (3.0, 81.6), (5.4, 80.6), (5.7, 79.6)], "braise2", 12, 0)
    T_([(9.6, 84.0), (10.5, 84.4), (10.9, 86.4), (10.5, 87.2)], "cuivre", 16)
    for i in range(8):                                                             # events de la bouche
        a = i * TAU / 8 + .2
        n_ = A3(math.cos(a), 0, math.sin(a))
        L.append(poutre([A3(0, -78.4, ZC + 4) + n_ * 8.2, A3(0, -82.6, ZC + 4) + n_ * 9.4], [.9], [.5], "braise2", tuple(n_), 4, 6, 2, 0))
    # Poignee de portage : la main passe par-dessus, le canon pend dessous
    L.append(net(tube([(0, 11, 0), (0, -11, 0)], [1.9, 1.9], 10, M["fer"]), 22))
    for y in np.arange(-8.2, 8.3, 1.64):
        L.append(poutre([(0, y - .62, 0), (0, y + .62, 0)], [2.15], [2.15], "cuirn", (0, 0, 1), 2.4, 10, 2, 22))
    for y in (-11, 11):
        L.append(poutre([(0, y, 1.6), (0, y * 1.02, -3.0), (0, y * .90, ZC + 12.5)], [2.0, 1.9, 2.8], [2.4, 2.1, 3.0], "fer_c", (0, 1, 0), 4, 10, 8, 22))
        L.append(net(H.blob((0, y, .2), (2.7, 1.5, 2.7), "cuivre", sub=2), 22))
    L.append(net(pointe([(0, -8.4, -2.0), (0, -7.6, -4.6), (0, -5.4, -6.0)], .8, .15, "cuivre", 7, 5), 16))       # detente
    # Crosse : le manche replie
    L.append(net(tube([(0, 12, ZC - .5), (0, 24, ZC - 2.0), (0, 42, ZC - 5.0)], [2.3, 2.1, 2.1], 10, M["fer"]), 22))
    L.append(net(tube([(0, 13, ZC + 8.5), (0, 26, ZC + 5.6), (0, 41, ZC + 1.6)], [1.1, 1.0, 1.0], 7, M["cuivre"]), 22))
    for y in (28, 32, 36):
        L.append(poutre([(0, y - 1.7, ZC - 2.6 - (y - 24) * .17), (0, y + 1.7, ZC - 2.6 - (y + 3.4 - 24) * .17)], [2.7], [2.7], "tablierc", (0, 0, 1), 3, 10, 2, 22))
    L.append(poutre([(0, 41, ZC - 2.0), (0, 43.5, ZC - 2.4), (0, 46.0, ZC - 2.8)], [3.0, 3.6, 3.2], [7.4, 8.6, 8.0], "fer_c", (0, 0, 1), 3, 12, 4, 22))
    L.append(poutre([(0, 45.6, ZC - 2.8), (0, 48.6, ZC - 3.2)], [3.3, 2.8], [8.2, 7.4], "cuirn", (0, 0, 1), 3, 12, 3, 22))
    # Viseur, rail de boulets du cote de dehors
    L += [anneau_((0, -52, ZC + 14.2), (1, 0, 0), (0, 0, 1), 2.0, .42, "cuivre", 13, 5), net(tube([(0, -52, ZC + 11), (0, -52, ZC + 12.4)], [.7, .6], 6, M["fer_c"]), 22), net(tube([(0, -52, ZC + 14.0), (0, -52, ZC + 15.9)], [.18, .18], 4, M["fer"]), 0)]
    for i, (y, m_) in enumerate(((1.0, "fer_c"), (-7.0, "fer_c"), (-15.0, "braise2"))):
        L.append(net(H.blob((-13.2, y, ZC + 6.0), (3.5, 3.5, 3.5), m_, sub=3 if i == 2 else 2), 0 if i == 2 else 30))
        if i == 2:
            L.append(net(H.blob((-13.2, y, ZC + 6.0), (3.7, 1.2, 3.7), "braise", sub=2), 0))
    for z in (-1.5, 9.4):
        L.append(net(tube(spline([(-9.0, 5, ZC + 4 + (z - 4) * .3), (-16.0, 4.5, ZC + z), (-16.4, -7, ZC + z), (-16.0, -19, ZC + z), (-9.0, -19.6, ZC + 4 + (z - 4) * .3)], 12), .62, 6, M["cuivre"]), 24))
    for s in (1, -1):
        L.append(net(tube(spline([(s * 7.6, -2, ZC + 13.6), (s * 8.6, -20, ZC + 14.6), (s * 6.4, -30, ZC + 11.6), (s * 5.4, -38, ZC + 10.4)], 12), .75, 7, M["cuivre"]), 24))
    for l, w, sd, d in ((17, 1.8, 1, (.2, .55, -.8)), (12, 1.5, 3, (-.3, .5, -.75))):
        ruban_(L, (0, 26, ZC - 4), l, w, "foulard", None, sd, d)
    for q in L:                                                                    # tube dans l'axe Z de la main, dessous vers -X
        P = getV(q)
        setV(q, np.stack([P[:, 2], -P[:, 0], -P[:, 1]], 1))
    return L


arme_seule = marteau


# ------------------------------------------------------------------ Tete
def suie_(q, k=.7, seed=1, f=8.0, seuil=(.02, .30)):
    """Noir de forge en larges trainees sur une peau peinte."""
    P, C = getV(q), get_col(q, "peint").copy()
    n = fbm(P / (f, f, f * 1.7), 3, seed)
    a = (sstep(*seuil, n) * k)[:, None]
    C[:, :3] = C[:, :3] * (1 - a) + np.array(NOIRCI) * a
    set_col(q, "peint", C)
    return q


def coiffe(v):
    """Foulard noue sur la nuque, meches echappees, natte courte sur l'epaule."""
    T = []
    T.append(tag(net(crane_cheveux(v, CHATAIN, front=6.5, tempe=1.6, nuque=-7.2, ep=.55, gonfle=.35, freq=7, faces=4200), 26), "head"))
    X, Y, Z = v.X - E0[0], v.Y - E0[1], v.Z - E0[2]
    TB, ZB = [0, 20, 45, 66, 85, 105, 140, 180], [8.3, 8.2, 7.2, 4.8, 3.0, .4, -3.8, -5.6]
    th = np.degrees(np.arctan2(np.abs(X), -(Y + .5)))
    zl = np.interp(th, TB, ZB)
    a = np.arctan2(X, Z + 5.0)
    s = np.abs(np.sin(a * 6.5 + .5 * np.sin(Y * .35))) ** .5
    D = smax(v.nu - (1.25 + .9 * sstep(-2, 7, Y) + .55 * s * sstep(-6, 3, Y)), np.broadcast_to((zl - Z) * .8, v.n).astype(np.float32), .5).astype(np.float32)
    o = v.mesh(D, M["foulard"], 4600)
    T.append(tag(repere_etoffe(tailler(o, 2.6, .6, 16, 2), (0, float(E0[1])), 9.0), "head"))
    TH = np.linspace(-PI, PI, 41)
    G = enroule(v, v.nu, E0 + (0, .5, 0), E0 + (0, .5, 10), TH[None], np.interp(np.degrees(np.abs(TH)), TB, ZB)[None] / 10 + .03, 1.35, 22, .4, False)[0]
    r = 1.0 + .16 * np.sin(np.arange(41) * 1.9)
    T.append(tag(net(tube(G, r, 7, M["foulard"]), 26), "head"))                  # bord roule
    n = E0 + A3(0, 11.4, -4.6)
    T.append(tag(tailler(H.blob(tuple(n), (2.6, 1.9, 2.1), "foulard", sub=3), 1.7, .8), "head"))
    for s_, l in ((1, 15), (-1, 11)):
        T.append(ruban([n, n + (s_ * 2.0, 2.2, -1.2), n + (s_ * 3.6, 3.0, -l * .5), n + (s_ * 3.4, 2.4, -l)], 2.4, "foulard", None, (1, 0, .3 * s_), "hair", .25, .35, .3, 14, [.35, .95, 1.1, .15], vrille=[0, .3 * s_, -.3 * s_], dehors=tuple(E0 + (0, 0, -6))))
    g = np.random.default_rng(66)
    for s_ in (1, -1):                                                             # meches des tempes
        for i, (x, l) in enumerate(((5.0, 3.6), (6.6, 6.5), (7.4, 11.0), (7.7, 8.0))):
            if s_ < 0 and i == 1:
                continue
            p = E0 + A3(s_ * x, [-6.2, -4.6, -2.6, -.6][i], [6.4, 5.2, 3.8, 2.2][i])
            d = A3(s_ * (.55 + .1 * i), -.7 + .2 * i, 0)
            c = CHATAIN * g.uniform(.9, 1.6)
            T.append(tag(meche4([p, p + d * 1.8 + (0, 0, -l * .25), p + d * 1.6 + (0, .3, -l * .65), p + d * .9 + (0, .6, -l)], .72 * g.uniform(.8, 1.2), c, GRIS * .8 if (i == 2 and s_ > 0) else CLAIRC, 9, (.4, 1, 1, .7, .03), dehors=tuple(d), ep=.45, vrille=g.uniform(-.5, .5)), "head"))
    P = [E0 + A3(-2.0, 9.2, -7.4), E0 + A3(-7.0, 8.0, -11.4), E0 + A3(-11.6, 1.0, -15.4), E0 + A3(-12.6, -8.2, -22.0), E0 + A3(-11.6, -11.6, -29.0)]
    T += tresse(P, 2.1, CHATAIN * 1.25, CLAIRC * .9, seg=6)
    e, d = np.array(P[-1]), unit(np.array(P[-1]) - P[-2])
    T.append(tag(net(tube([e - d * 1.2, e + d * .8], [1.5, 1.5], 8, M["cuivre"]), 22), "chest"))
    for i in range(6):
        a_ = i * TAU / 6
        f = A3(math.cos(a_), .5 * math.sin(a_), 0)
        T.append(tag(meche4([e + d * .6 + f * .5, e + d * 2.8 + f * 1.1, e + d * 5.6 + f * .5], .9, CHATAIN * 1.3, CLAIRC, 5, (.6, 1, .7, .03), dehors=f), "chest"))
    return T


# ------------------------------------------------------------------ Chaudiere
def chaudiere():
    """Petite chaudiere de cuivre : foyer grille, manometre, deux cheminees, volant et piston."""
    c, L = A3(0, 21.5, 125.0), []
    L.append(tour([(.1, -18.6), (4, -18.2), (6.8, -16.2), (7.5, -13.6), (7.5, 11.6), (6.8, 14.4), (4.4, 16.6), (2.2, 17.4), (2.2, 19.2), (.1, 19.6)], "cuivre", "z", c, 18))
    for z in (-12.6, 1.6, 10.8):
        L.append(tour([(7.3, z - 1.4), (8.2, z - 1.1), (8.2, z + 1.1), (7.3, z + 1.4)], "fer", "z", c, 18))
        A = np.linspace(-1.9, 1.9, 9)
        L += boulons([c + (math.sin(a) * 8.2, math.cos(a) * 8.2, z) for a in A], [(math.sin(a), math.cos(a), 0) for a in A], .62, "fer_c")
    L.append(poutre([c + (0, 6.0, -5.6), c + (0, 8.9, -5.6)], [5.2], [4.8], "fer", (0, 0, 1), 5, 12, 2, 20))      # foyer
    L.append(poutre([c + (0, 8.5, -5.6), c + (0, 9.4, -5.6)], [4.0], [3.6], "braise2", (0, 0, 1), 5, 12, 2, 0))
    for x in (-2.7, -.9, .9, 2.7):
        L.append(net(tube([c + (x, 10.0, -9.8), c + (x, 10.0, -1.4)], [.48, .48], 6, M["fer_c"]), 22))
    L.append(poutre([c + (-4.6, 10.0, -5.6), c + (4.6, 10.0, -5.6)], [.4], [.5], "fer_c", (0, 0, 1), 4, 6, 2, 20))
    p = c + A3(-2.6, 8.4, 6.4)                                                      # manometre
    L += [tour([(.1, 0), (2.8, 0), (3.1, .6), (3.1, 1.6), (2.6, 1.9), (2.5, 1.4)], "laiton", "y", p, 16), tour([(2.6, 1.35), (.05, 1.45)], "email", "y", p, 14, angle=0), net(tube([p + (0, 1.7, 0), p + (1.3, 1.7, 1.2)], [.3, .10], 4, M["noir"]), 0)]
    for a in np.linspace(-2.2, 2.2, 7):
        L.append(net(tube([p + (math.sin(a) * 1.8, 1.6, math.cos(a) * 1.8), p + (math.sin(a) * 2.3, 1.6, math.cos(a) * 2.3)], [.14, .14], 4, M["braise" if a > 1 else "noir"]), 0))
    # Cheminees : une grande a droite, une courte a gauche
    for K, r, s in (([(-5.6, 21, 139), (-9.5, 21.5, 146), (-12.0, 22.0, 154), (-12.6, 22.4, 169)], 2.3, 1), ([(4.6, 22, 139.5), (7.6, 23.0, 145), (9.0, 23.6, 155)], 1.9, 2)):
        S = spline(K, 14)
        L.append(net(tube(S, r, 10, M["fer"]), 24))
        e, d = S[-1], unit(S[-1] - S[-2])
        L.append(net(tube([e - d * 1.6, e - d * .8, e + d * .8, e + d * 2.0, e + d * 1.8, e - d * .5], [r * 1.05, r * 1.4, r * 1.45, r * 1.25, r * .8, r * .7], 10, M["cuivre"]), 22))
        L.append(net(tube([e + d * .2, e + d * .9], [r * .85, r * .7], 8, M["braise"]), 0))
        for i in (4, 9):
            q = unit(S[i + 1] - S[i])
            L.append(net(tube([S[i] - q * .8, S[i] + q * .8], [r * 1.25, r * 1.25], 10, M["cuivre"]), 22))
    # Volant et piston au flanc gauche
    q = c + A3(10.6, 1.0, -2.0)
    L += [anneau_(q, (0, 1, 0), (0, 0, 1), 5.4, .8, "fer_c", 21, 6), tour([(.1, -1.6), (1.5, -1.5), (1.5, 1.4), (.1, 1.6)], "cuivre", "x", q, 10)]
    for i in range(5):
        a = i * TAU / 5
        L.append(net(tube([q, q + (0, math.cos(a) * 5.2, math.sin(a) * 5.2)], [.62, .42], 5, M["fer"]), 22))
    L.append(net(tube([q + (1.6, 1.8, 2.0), q + (1.8, 2.0, 9.5)], [.6, .6], 6, M["fer_c"]), 22))
    L.append(net(tube([q + (1.8, 2.0, 7.6), q + (1.8, 2.0, 8.2), q + (1.8, 2.0, 14.6), q + (1.8, 2.0, 15.2)], [1.4, 1.9, 1.9, 1.4], 10, M["cuivre"]), 22))
    # Dosseret de cuir, chassis
    for s in (1, -1):
        L.append(poutre([(s * 6.4, 13.0, 144), (s * 6.8, 14.0, 128), (s * 6.4, 13.4, 107)], [1.2], [.8], "fer", (0, 1, 0), 4, 8, 6, 20))
        for z in (138, 113):
            L.append(net(tube([(s * 6.6, 13.6, z), (s * 6.0, 17.5, z)], [.8, .8], 6, M["fer"]), 22))
    # Tuyau annele jusqu'a la hanche droite
    S = spline([c + (-4.0, 3.0, -17.4), (-9.5, 24.0, 102), (-18.0, 14.0, 100), (-20.0, 2.0, 104.5), (-15.8, -9.5, 104.0)], 40)
    L.append(net(tube(S, 1.15 + .22 * (np.arange(40) % 2), 7, M["cuirn"]), 0))
    for i in (0, 39):
        d = unit(S[min(i + 1, 39)] - S[max(i - 1, 0)])
        L.append(net(tube([S[i] - d * 1.2, S[i] + d * 1.2], [1.8, 1.8], 8, M["cuivre"]), 22))
    return tags(L, "chest")


# ------------------------------------------------------------------ Corps
def champion66():
    reset()
    rig("Quinn")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(tablierc=9.0, pantalon=9.0)
    o = []
    k = Chair(o, "femme", {"chest": 1.16, "clav": 1.18, "spine": 1.20, "pelvis": 1.12, "neck": 1.24, "upper": 1.36, "fore": 1.32, "mi": 1.26, "hand": 1.10, "thigh": 1.14, "shin": 1.14, "foot": 1.08, "toes": 1.08})
    carrure(k, 3.2, 1.06)
    noir_ = lambda K, W, al, sy: (K, W, NOIRCI, al, sy)
    v, T = tete4(k, TEINT, dict(menton=(0, .10, .60), menton2=(-.20, .10, .50), angle=(.05, -.10, .35), pommette=(.55, -.40, -.15), joue=(.60, -.45, .10), nez=(.10, .40, .30), base_nez=(.05, .30, .30), aile=(.14, .20, .28), racine=(.08, .42, -.05), arcade=(0, .55, .12), front=(0, -.05, -.10), tempe=(.20, 0, 0),
                              bouche=(-.05, -.05, .40), levre=(0, -.42, .42), haut=(0, 0, -.3), coin_ext=(.12, .08, -.06), coin_int=(.04, 0, 0)), 13000, 1.035, retouche=vieux(.28),
                 iris=(.190, .240, .165), sourcil=(.080, .040, .022), levres=(.440, .165, .130), fronce=.22, epais=1.05, cils=True, regard=(0, -.03),
                 marques=[(K, W, c, a * .9, s) for K, W, c, a, s in traits_age(TEINT, .48)] + [noir_([(5.6, -1.4), (4.6, -2.7), (3.2, -3.6)], [.25, 1.0, .20], .62, True), noir_([(5.9, -3.6), (4.6, -5.2), (3.9, -5.6)], [.10, .55, .08], .42, True), noir_([(-4.6, 4.6), (-2.6, 5.4), (-.6, 5.0)], [.08, .55, .06], .50, False),
                                                                                                   noir_([(.2, -3.0), (1.0, -3.4)], [.32, .10], .45, False), noir_([(-.6, -9.6), (1.0, -9.9), (2.6, -9.2)], [.08, .42, .06], .40, False), ([(-5.0, 2.2), (-4.5, 3.4), (-4.4, 4.6)], [.02, .11, .02], (.80, .50, .42), .85, False)])
    T += coiffe(v)
    T.append(tag(anneau_(E0 + (8.0, 2.2, -3.9), (0, 1, 0), (0, 0, 1), 1.0, .28, "cuivre", 13, 5), "head"))
    log("tete")
    tv, D = k.vt, k.T
    av = lambda P, e=1.6: tv.onto(D, P, (0, -1, 0), e)
    dos = lambda P, e=1.6: tv.onto(D, P, (0, 1, 0), e)
    # Peau noircie, chemise de grosse toile sans col
    col_ = lambda p, m=0.0: (p[:, 2] < 151.0 - m) & ((p[:, 1] > 1.5 + m) | (p[:, 2] < 137.5 - m + .95 * np.abs(p[:, 0])))
    q = chairm_(k, TRONC + TETE, lambda p: (p[:, 2] > 124) & (p[:, 2] < 154) & (np.abs(p[:, 0]) < 15) & ~col_(p, 1.6), TEINT, "auto", .5, nom="gorge", gonfle=.14)
    o.append(coupe_z(q, 151.2))
    G = enroule(tv, D, (0, 0, 70), (0, 0, 170), np.linspace(-PI, PI, 41)[None], np.full((1, 41), .812), .55, 20, .5, False)[0]      # lacet de cuir et ecrou porte-bonheur
    o.append(tag(net(tube(G, .48, 6, M["cuirn"]), 26), "neck"))
    p = G[20]
    o += tags([net(tube([p + (0, -.2, 0), p + (0, -1.0, -3.0)], [.36, .36], 5, M["cuirn"]), 24), anneau_(p + (0, -1.3, -4.6), (1, 0, 0), unit(A3(0, -.35, -1)), 1.35, .62, "laiton", 6, 5)], "neck")
    o.append(suie_(chairm_(k, BRAS + AVANT, None, TEINT, "auto", .5, nom="bras"), .75, 5, 7.0, (.0, .26)))
    o.append(repere_etoffe(chairm_(k, TRONC, lambda p: (p[:, 2] > 88) & col_(p), TEINT, "auto", .42, "toile", "chemise", 1.0)))
    for s in (1, -1):                                                              # encolure rabattue
        P = av([(s * .4, 0, 137.6), (s * 4, 0, 141.4), (s * 7.6, 0, 145.0)], 1.5)
        o.append(ruban(np.concatenate([P, [(s * 10.6, -1.0, 150.4), (s * 9.6, 5.6, 152.6)]]), 1.5, "toile", None, (1, 0, -.8 * s), "chest", 0, .6, .3, 16, [.4, 1, 1, 1, .9], dehors=(0, 20, 130)))
    for c_ in "lr":
        manche_(k, "toile", c_, ((.58, .8, 1.0), (2.4, 2.2, 1.6)), (.58, 1.0), 5 + (c_ == "l"), None, 5, 1.0, ((.66, .10, 50, .9),), dome=.75, m=32, n=16, nv=11)
        for t, e in ((.60, 2.2), (.545, 1.8)):
            anneau_membre(k, k.vb, k.A, k.b, k.a, t, 1.5, e, "toile", None, 1.1, .3, "upperarm_l", c_, 26)
    tablier_(o, k, tv, D, av)
    harnais(o, k, tv, D, av, dos)
    o += chaudiere()
    gants_(o, k)
    jambes(o, k)
    log("corps")
    return o, T


def tablier_(o, k, tv, D, av):
    """Bavette et deux pans de cuir couverts de plaques de fer rivetees ; une plaque de cuivre rapportee."""
    g = np.random.default_rng(7)
    q, G = cuir_plat(k, D, 137.0, 98.0, lambda w: np.interp(w, [0, .12, .34, .7, 1], [.50, .58, .98, 1.30, 1.38]), 0, "tablierc", "cuirn", 2.0, 18, 33, .9, .9, None, haut=lambda u, w: -1.2 * (1 - np.abs(u) ** 1.6) * (1 - w) ** 3)
    o.append(q)

    def plaque_(G, i0, i1, j0, j1, m_, tr, t, wave=None, n=4, m=6):
        q, P = lambeau(G, i0, i1, j0, j1, 1.35, m_, tr, n, m, .7, .55, 0, t=t)
        if wave:
            tag(q, t, wave)
        L = [q]
        for a, b in ((.18, .12), (.82, .12), (.18, .88), (.82, .88)):
            p = bil(P, np.array([[b]]), np.array([[a]]))[0, 0]
            n_ = unit(p - A3(0, 4, p[2]))
            q = net(H.blob(tuple(p + n_ * .9), (.72, .72, .72), "cuivre" if m_ == "fer" else "fer_c", sub=1), 24)
            L.append(tag(q, t, wave) if wave else tag(q, t))
        return L
    for i, (i0, i1, n) in enumerate(((1.0, 4.6, 2), (4.9, 8.6, 3), (8.9, 12.6, 4), (12.9, 16.4, 4))):
        for j_ in range(n):
            a, b = 1.6 + 28.8 * j_ / n, 1.6 + 28.8 * (j_ + 1) / n
            m_ = "cuivre" if (i, j_) == (1, 2) else "fer"
            o += plaque_(G, i0 + g.uniform(-.1, .1), i1 + g.uniform(-.1, .1), a + .35, b - .35, m_, "fer_c" if m_ == "fer" else "laiton", "chest" if i < 2 else "belly")
    bas_ = dechire(16, 5, (.2, 2.0), 1)

    def pan_(u, w, s=1):
        a = s * (.03 + .10 * w ** 2 + (1.22 - .03 - .10 * w ** 2) * u)
        r = np.interp(w, [0, .25, 1], [18.4, 20.6, 26.0]) + .7 * pli(a * 6 + s) * w
        return np.sin(a) * r, -1.2 - np.cos(a) * r * .88, 100.0 - (52.0 - bas_(np.clip(.5 + .5 * s * u, 0, 1)) - 6.0 * u ** 2) * w
    ond = lambda P: .22 * np.clip((100 - P[:, 2]) / 52, 0, 1) ** 1.4
    for s in (1, -1):
        o.append(pan(lambda u, w, s=s: pan_(u, w, s), "tablierc", "cuirn", 16, 15, .8, .9, (0, -1, 70), "skirt", ond, (0, 1, 1, 1), None, None, 12, 13))
        G = grille(lambda u, w, s=s: pan_(u, w, s), 19, 21)
        for i, (i0, i1) in enumerate(((1.4, 5.4), (5.8, 9.8), (10.2, 14.2))):
            for j_ in range(2):
                a, b = 1.0 + 9.4 * j_, 10.0 + 9.4 * j_
                if (s, i, j_) == (-1, 2, 1):                                       # une plaque a saute : reste les trous
                    continue
                o += plaque_(G, i0, i1, a, b, "cuivre" if (s, i, j_) == (1, 1, 1) else "fer", "fer_c", "skirt", ond)


def harnais(o, k, tv, D, av, dos):
    """Bretelles de cuir qui portent la chaudiere, ceinture d'outils, tenailles et leur lingot chauffe a blanc."""
    for s in (1, -1):
        P = np.concatenate([av([(s * 11.3, 0, 129.2), (s * 11.4, 0, 134), (s * 11.6, 0, 140)], 3.2), [(s * 12.4, -3.6, 151.4), (s * 11.6, 4.0, 153.4), (s * 9.4, 11.6, 147.5), (s * 7.4, 13.4, 140)]])
        o.append(ruban(P, 2.1, "cuirn", "tablierc", (1, 0, 0), "auto", 0, .8, .4, 34, dehors=(0, 0, 130)))
        p = av([(s * 11.4, 0, 131)], 4.4)[0]
        o += tags(boucle4(p, (s * .3, -1, 0), (1, 0, 0), 2.9, 2.0, "cuivre", .5), "chest")
        a = av([(s * 9.0, 0, 134.6)], 3.4)[0]                                      # attaches de la bavette
        o.append(tag(anneau_(a, (1, 0, 0), (0, 0, 1), 1.5, .42, "cuivre", 13, 5), "chest"))
    q, G = tronc(k, D, -PI, PI, 102.0, 95.0, "cuirn", "fer_c", (1.9 + 2.7 * sstep(-.1, .5, np.cos(np.linspace(-PI, PI, 41))))[None], 0, 41, 4, (1, 1, 0, 0), .5, 1.1, None, "pelvis")
    o.append(q)
    p = av([(0, 0, 98.6)], 5.8)[0]
    o += tags(boucle4(p, (0, -1, 0), (1, 0, 0), 4.2, 3.8, "cuivre", .7), "pelvis")
    o += tags([net(q, 22) for q in cabochon(tuple(p + (0, .2, 0)), 1.6, 1.6, "braise2", "fer_c", (0, -1, 0), .8, 12, .5)], "pelvis")
    q, _ = tronc(k, D, -PI, PI, 114.5, 110.5, "cuirn", "tablierc", .9, 0, 41, 4, (1, 1, 0, 0), .5, .8, (.6, .25), "belly")      # sangle du dosseret
    o.append(q)
    for s in (1, -1):                                                              # dos : harnais croise, pieces rapportees sur la chemise
        o.append(ruban(dos([(s * 13.4, 0, 141), (s * 9, 0, 130), (s * 11.5, 0, 119), (s * 14.0, 0, 112)], 1.7), 1.6, "cuirn", "tablierc", (1, 0, 0), "auto", 0, .6, .3, 24, dehors=(0, 0, 130)))
    o += tags([applique(tv, D, -12.4, 107.0, 3.4, 3.8, 1.0, "pantalon", "fil", .45, .35, (0, 1, 0)), applique(tv, D, 13.6, 126.0, 2.8, 4.0, 1.0, "tablierc", "cuirn", .45, .35, (0, 1, 0))], "auto")
    P = dos([(-6.0, 0, 97), (-7.5, 0, 91), (-12.0, 0, 88.5), (-16.0, 0, 92), (-16.5, 0, 97)], 4.2)                    # chaine de levage a la ceinture
    o += tags(chaine_(P, 1.55, "fer_c", .62, 5, 9), "pelvis")
    # Tenailles et lingot a la hanche droite
    c = A3(-20.5, -9.0, 95.0)
    n_ = unit(A3(-.85, -.5, 0))
    u = np.cross((0, 0, 1), n_)
    L = []
    for s in (1, -1):
        L.append(net(tube(spline([c + u * s * 2.2 + (0, 0, 4), c + u * s * 2.0 - (0, 0, 6), c + u * s * .4 - (0, 0, 15), c - u * s * 2.0 - (0, 0, 19.5), c - u * s * 1.6 - (0, 0, 25.0)], 14), np.interp(np.linspace(0, 1, 14), [0, .55, .65, 1], [.75, .85, 1.2, .8]), 7, M["fer_c"]), 22))
    L.append(net(H.blob(tuple(c - (0, 0, 15.2) + n_ * .8), (1.2, 1.2, 1.2), "cuivre", sub=2), 22))
    L.append(poutre([c - (0, 0, 21.0), c - (0, 0, 30.5)], [2.0], [1.5], "braise2", tuple(n_), 5, 10, 2, 0))
    L.append(poutre([c - (0, 0, 20.4), c - (0, 0, 22.6)], [2.1], [1.6], "braise", tuple(n_), 5, 10, 2, 0))
    o += tags(L, "pelvis")
    o.append(tag(anneau_(c + (0, 0, .6), u, n_, 3.0, .55, "cuirn", 13, 5), "pelvis"))
    # Sacoche, poincons et marteau de poche a gauche
    o += [q if "skin" in q.data.color_attributes else tag(q, "pelvis") for q in poche_((19.6, -5.5, 92.0), 4.6, 2.6, 5.4, "tablierc", "cuirn", "cuivre")]
    for i, (a, l, m_) in enumerate(((2.05, 11, "fer_c"), (2.28, 13, "laiton"), (2.52, 10, "fer_c"))):
        p = enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[a]]), np.array([[.27]]), 6.4, 34, 0)[0, 0]
        d = unit(A3(p[0], p[1] + 1, 0))
        o += tags([net(tube([p + (0, 0, 4.5), p + (0, 0, 3.6), p - (0, 0, 3)], [1.05, .85, .8], 7, M["tablierc"]), 22), net(pointe([p - (0, 0, 2.6), p - (0, 0, l * .7), p - (0, 0, l)], .62, .1, m_, 6, 6), 22)], "pelvis")
        o.append(tag(poutre([p - d * .5 + (0, 0, 1.6), p - d * .5 - (0, 0, 1.6)], [1.7], [1.5], "cuirn", tuple(d), 4, 8, 2, 22), "pelvis"))


def gants_(o, k):
    """Gros gants de cuir a manchette evasee, plaque de fer et jointures chaudes."""
    for c_ in (1, -1):
        o.append(gant_(k, c_, "gants", .55, .40))
    TH = np.linspace(-PI, PI, 30, endpoint=False)[None]
    t = np.linspace(0, 1, 9)[:, None]
    G = enroule(k.vb, k.A, k.c, k.b, TH, -.06 + .56 * t, .9 + 2.6 * t ** 2 + .25 * pli(TH * 5), 18, 1.0, True)
    k.membre(coque(G, "gants", "cuirn", tuple((k.c + k.b) / 2), .8, .9, .3, .2, -.4, 28, 8, True, (1, 1, 0, 0), True, angle=24), "lowerarm_l")
    for t_ in (.10, .30):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t_, 1.0, 1.9 + 4.0 * t_ ** 2, "cuirn", "fer_c", .6, .3, "lowerarm_l", "lr", 24)
    d, f, l = repere(k.c, k.b)
    ext = unit(A3(.70, .10, .70) - d * (A3(.70, .10, .70) @ d))
    e = np.cross(d, ext)
    c = k.c + d * 7.0 + ext * 5.4
    q = coque(np.array([[c + d * x + e * y * (1 + .06 * x) + ext * (1.2 + .16 * x - .10 * y * y) for y in np.linspace(-3.2, 3.2, 5)] for x in np.linspace(-5, 6, 6)]), "fer", "fer_c", tuple(k.c), .8, .6, .25, .2, -.5, 5, 6, False, (1, 1, 1, 1), angle=22)
    k.membre(q, "lowerarm_l")
    for x in (-2.6, .4, 3.4):
        k.membre(poutre([c + d * x - e * 1.9 + ext * (1.6 + .16 * x), c + d * x + ext * (2.3 + .16 * x), c + d * x + e * 1.9 + ext * (1.6 + .16 * x)], [.42], [.5], "braise", tuple(ext), 3, 6, 4, 0), "lowerarm_l")
    # Epauliere de fer a gauche, cerclee de cuivre
    f_, S, nn_ = epauliere_(k, "l", 3, 5.6, "fer", "cuivre", "cuirn", 1.02, 7.0, -6.4, 1.6, 1.16, 1.0, .8, fil=None)
    for i in range(3):
        for u_ in (.14, .5, .86):
            p = f_(u_, -6.4 + i * 5.6 + 3.4, 2.4)
            k.membre(rivets([p], [p - (S - nn_ * 6)], .85, "fer_c")[0], "pad_l", "l")
    for q in bandage(k.vb, k.A, k.b, k.a, .16, .40, 3, 1.5, "toile", .4, 4):
        k.membre(q, "upperarm_l", "r")


def jambes(o, k):
    """Pantalon de grosse toile rapiece, genouilleres de cuir, bottes ferrees a guetres boutonnees."""
    jambe_(k, "pantalon", ((-.02, .12, .45, .80, 1.0), (1.2, 2.0, 1.9, 1.8, 1.5)), fronce=((.08, .08, 50, .9), (.5, .1, 40, .5), (.85, .08, 40, .7)))
    F = chausse(k, "cuirn", "sombre", 32, 1.5, 1.10)
    tibia_(k, "pantalon", (.58, 1.04), ((.58, .68, .85, 1.04), (2.6, 2.4, 1.9, 1.5)))
    for a in (1.75, -1.6):
        couture_jambe(k, k.L, a, "fil", 3.2, 46, 88, c_="lr")
    piece_jambe(k, k.L, 62, 76, 2.4, 3.9, "tablierc", "cuirn", 3.4, "r", "thigh_l", a="g", b="h", bombe=.3)
    piece_jambe(k, k.L, 70, 82, -.6, .9, "toile", "cuirn", 3.4, "l", "thigh_l", a="g", b="h", bombe=.3)
    piece_jambe(k, k.L, 77, 89, 2.70, 3.75, "tablierc", "cuirn", 2.6, "lr", "thigh_l", a="g", b="h", bombe=.4)          # poches arriere
    vj = k.vj
    k.membre(tailler(H.blob(tuple(k.g + (.2, -5.6, .6)), (5.6, 3.6, 6.4), "tablierc", sub=3), 4.0, 1.0), "calf_l")
    for z in (-4.0, 4.4):
        G = enroule(vj, k.L, k.p, k.g, np.linspace(-PI, PI, 28, endpoint=False)[None], (k.g[2] + z + np.linspace(1, -1, 3)[:, None] - k.p[2]) / (k.g[2] - k.p[2]), 2.6, 18, .8, True)
        k.membre(coque(G, "cuirn", None, tuple(k.g), .6, .3, .1, .1, -.2, 26, 2, True, (0, 0, 0, 0), angle=26), "calf_l")
    piece_jambe(k, F, 9, 31, -1.35, 1.35, "tablierc", "cuirn", 1.0, "lr", "calf_l", 11, 6, .7, .6)          # guetre
    for i in range(5):
        q = enroule(vj, F, tuple(k.p), tuple(k.g), np.array([[1.12]]), np.array([[(12 + i * 4.2 - k.p[2]) / (k.g[2] - k.p[2])]]), 2.2, 22, 0)[0, 0]
        k.membre(net(H.blob(tuple(q), (.75,) * 3, "cuivre", sub=1), 20), "calf_l")
    sangles_nettes(k, F, (10.5, 28.5), "cuirn", "fer_c", 1.0)
    semelle(k, F, "sombre", 2.6)
    bout(k, F, "fer", 12.0, 1000)


# ------------------------------------------------------------------ Deux corps, une planche
def groupe(L, g):
    for q in L:
        C = get_col(q, "skin")
        C[:, 2] = g
        set_col(q, "skin", C)
    return L


def prepare():
    o, T = champion66()
    a, b = (groupe([to_hand(q, -1) for q in incline(f(), ax)], g) for f, ax, g in ((marteau, (-.25, .13, .95), 1), (canon, (-.25, .13, .95), 2)))
    groupe(T, 3)
    n = {}
    for nom, L in (("corps", o), ("marteau", a), ("canon", b)):
        for q in L:
            nt = len(q.data.loops) - 2 * len(q.data.polygons)
            if nt > 700 and not q.get("fixe"):
                apply_mod(q, "DECIMATE", ratio=max(.5, 700 / nt) if nt < 2500 else .55)
        n[nom] = sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in L)
    n["corps"] += sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in T)
    log("triangles", n, "SK_H66", n["corps"] + n["marteau"], "SK_H66B", n["corps"] + n["canon"])
    bilan(o + T, 16)
    return o, T, a, b


def vue66(cache, montre, f):
    for q in cache:
        q.hide_render = True
    for q in montre:
        q.hide_render = False
    f()


def cuit66():
    import blib
    o, T, a, b = prepare()
    for q in o + T + a + b:
        for k in [x.name for x in q.data.color_attributes if x.name not in ("skin", "tint", "peint")]:
            q.data.color_attributes.remove(q.data.color_attributes[k])
        if len(q.data.polygons) > 500 and not q.get("net"):
            apply_mod(q, "DECIMATE", ratio=.75 if q in T else .6)
    for q in b:
        setV(q, getV(q) + (DX, 0, 0))
    m = join(T + o + a + b, "SK_H66")
    C = get_col(m, "skin")
    P = getV(m).copy()
    big, t = P.copy(), np.round(C[:, 2]) == 3
    big[t] = EYE + (P[t] - EYE) * 2.0
    setV(m, big)
    unwrap(m, 66, .0015)
    setV(m, P)
    bd.GR.update(degats=.0, vif=.95)
    bd.GR["L"] = bd.lumiere(m, RES)
    bake(m, "H66", RES, 16, 1.9, (0, -1, 0), (0, 120, .66))
    export(m, "SK_H66", C)
    os.makedirs(os.path.join(OUT, "brut"), exist_ok=True)
    shutil.copy2(os.path.join(OUT, "SK_H66.mesh"), os.path.join(OUT, "brut", "SK_H66_reunion.mesh"))
    seuls, g = os.environ.get("MOBA_VUES"), np.round(C[:, 2])
    m.hide_render = True
    for nom, ote in (("66", 2), ("66B", 1)):
        q = blib.copy(m)
        q.hide_render = False
        V = getV(q)
        V[g == 2] -= (DX, 0, 0)
        setV(q, V)
        w = bmesh.new()
        w.from_mesh(q.data)
        w.verts.ensure_lookup_table()
        bmesh.ops.delete(w, geom=[w.verts[int(i)] for i in np.nonzero(g == ote)[0]], context="VERTS")
        w.to_mesh(q.data)
        w.free()
        q.data.materials[0] = q.data.materials[0].copy()
        h = bd.habille(q)
        for n, az, el, d, res, c in heros4.VUES:
            if not seuls or n in seuls.split(","):
                bd.lumieres("C%s_%s" % (nom, n), c, d, az, el, res, 24, 24)
        q.hide_render = h.hide_render = True


def partage():
    """Coupe la reunion en deux corps complets qui partagent les memes UV."""
    with open(os.path.join(OUT, "brut", "SK_H66_reunion.mesh"), "rb") as f:
        nv, nt = struct.unpack("<II", f.read(8))
        A = [np.frombuffer(f.read(4 * nv * k), "<f4").reshape(nv, k).copy() for k in (3, 3, 2, 4)]
        F = np.frombuffer(f.read(12 * nt), "<i4").reshape(nt, 3)
    g = np.round(A[3][:, 2]).astype(int)
    A[0][g == 2] -= (DX, 0, 0)
    A[3][:, 2] = 0
    for nom, ote in (("SK_H66", 2), ("SK_H66B", 1)):
        T_ = F[g[F[:, 0]] != ote]
        u, inv = np.unique(T_, return_inverse=True)
        with open(os.path.join(OUT, nom + ".mesh"), "wb") as f:
            f.write(struct.pack("<II", len(u), len(T_)))
            for a in A:
                f.write(a[u].astype("<f4").tobytes())
            f.write(inv.reshape(-1, 3).astype("<i4").tobytes())
        log("export", nom, len(u), "sommets", len(T_), "triangles")


if __name__ == "__main__":
    import bmesh
    recule(1.04, 4)
    for what in sys.argv[sys.argv.index("--") + 1:]:
        if what.startswith("croquis"):
            o, T, a, b = prepare()
            vue66(b, a, lambda: croquis("66"))
            vue66(a, b, lambda: croquis("66B"))
        elif what.startswith("champion"):
            cuit66()
        elif what.startswith("partage"):
            partage()
        elif what.startswith("arme"):
            reset()
            rig(SQUELETTE)
            matieres_()
            voir_arme(marteau(), 66)
        elif what.startswith("canon"):
            reset()
            rig(SQUELETTE)
            matieres_()
            voir_arme(canon(), 660, lambda c, h: [("a", 0, 6, 330, (1000, 560), (0, -22, 14)), ("b", -55, 22, 330, (1000, 560), (0, -22, 14)), ("c", 180, 6, 330, (1000, 560), (0, -22, 14))])
    log("FINI")
