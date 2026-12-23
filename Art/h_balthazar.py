"""Balthazar, le Montreur d'Ombres : une lanterne magique sur le ventre, des marionnettes plates dans le dos, un col de theatre (voir CHAMPIONS_60.md, 34).

Lancer : pool.ps1 'h_balthazar:croquis34' | 'h_balthazar:champion34' | 'h_balthazar:arme34'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot30 import *
from h_hagen import crane_rase

brancher(sys.modules[__name__])
_coque = bd._coque

TEINT = (.545, .400, .320)
SUIE = A3(.060, .050, .055)
IVOIRE = (1.0, .93, .78)
SOLDAT = [(-1.0, 12.0), (.2, 15.5), (1.3, 12.2), (2.4, 11.8), (2.3, 9.4), (3.8, 8.4), (4.6, 4.6), (3.0, 1.2), (5.0, -2.6), (3.6, -5.0), (4.4, -10.6), (6.8, -12), (2.0, -12), (1.0, -5.4), (-.2, -2.4), (-1.8, -6), (-2.6, -12), (-6.8, -12), (-4.6, -10.2), (-4.2, -4.0), (-5.2, -2.0), (-2.8, 1), (-4.2, 5), (-3.4, 8.4), (-1.8, 9.3), (-2.5, 10.6)]
OISEAU = [(-14, 2.5), (-9, 3.4), (-5, 2.4), (-7.5, 7.5), (-6.5, 14), (-4.4, 11.5), (-3.2, 14.5), (-1.5, 11), (.3, 12.4), (1.6, 7.5), (2.8, 4.2), (6, 3.6), (9, 5.2), (14, 3.4), (10.4, 1.6), (7, -.4), (3, -2.8), (-3, -3.0), (-7, -1.6), (-12.5, -5.0), (-10.5, -.4)]
MASQUE = [(-4.6, 4.4), (-2.4, 5.6), (0, 4.9), (2.4, 5.6), (4.6, 4.4), (5.1, 1.2), (4.2, -2.6), (2.0, -5.6), (0, -6.6), (-2.0, -5.6), (-4.2, -2.6), (-5.1, 1.2)]
CERF = [(-9.6, -13), (-8.4, -4), (-10, 1), (-7.4, 4.4), (-1, 4.0), (3.8, 4.8), (5.6, 8), (5.2, 10.4), (2.2, 12.4), (.6, 15.8), (3.2, 14.2), (3.4, 18.6), (4.8, 14.2), (6.4, 11.4), (8.0, 13.6), (7.0, 18.4), (9.2, 15.2), (11.8, 16.8), (10.0, 12.6), (8.8, 10.4), (12.4, 8.0), (11.8, 6.4), (8.8, 6.0), (8, 1.6), (6.4, -2.4), (7.0, -13), (5.4, -13), (4.0, -4.2), (-2, -2.8), (-5.6, -4.4), (-7.4, -13)]


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    acier_("laiton_a", (.430, .240, .080), rough=.34, lo=.42, hi=1.6)
    acier_("laiton_c", (.470, .235, .072), rough=.31, lo=.46, hi=1.38)
    mk("ivoire_a", (.580, .510, .390), .34, .0, lo=.45, hi=1.35, edge=1.3, scale=.08, ao=6, bump=.03, cavity=.95)
    mk("ebene", (.030, .025, .034), .26, .0, lo=.5, hi=2.3, edge=2.6, scale=.05, ao=5, bump=.02, cavity=.9)
    mk("carton", (.022, .018, .028), .70, .0, lo=.6, hi=1.9, edge=2.4, scale=.08, ao=4, bump=.02, cavity=.9)
    mk("ombre", (.030, .022, .046), .85, .0, lo=.5, hi=2.2, edge=1.5, scale=.10, ao=3, bump=.02, cavity=.9)
    braise_("feu_a", (1.0, .80, .48))
    braise_("feu_b", (1.0, .95, .80))
    for n, c in (("laiton_a", (.55, .38, .18)), ("laiton_c", (.72, .54, .30)), ("ivoire_a", (.68, .61, .49)), ("ebene", (.055, .048, .065)), ("carton", (.04, .035, .05)), ("ombre", (.05, .04, .08)), ("feu_a", (1, .85, .55)), ("feu_b", (1, .95, .8))):
        M[n].diffuse_color = (*c, 1)


def decoupe(P2, c, ex, ez, ep, mat="carton", lisere=None, s=1.0, r=.20):
    """Silhouette plate decoupee dans du carton : contour P2 pose dans le plan (ex, ez), epaisseur ep, lisere clair."""
    P2 = np.asarray(P2, float) * s
    if ((P2[:, 0] * np.roll(P2[:, 1], -1)) - (np.roll(P2[:, 0], -1) * P2[:, 1])).sum() < 0:
        P2 = P2[::-1]
    c, ex, ez = np.asarray(c, float), unit(ex), unit(ez)
    n = np.cross(ex, ez)
    m = len(P2)
    B_ = c + P2[:, :1] * ex + P2[:, 1:] * ez
    V = np.concatenate([B_ + n * ep / 2, B_ - n * ep / 2])
    o = mesh("decoupe", V, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)], M[mat])
    apply_mod(o, "TRIANGULATE")
    bpy_normales(o)
    L = [net(o, 20)]
    if lisere:
        L.append(net(tube(np.concatenate([B_, B_[:1]]), r, 4, M[lisere]), 30))
    return L


def losange(c, ex, ez, w, h, n, mat="feu_a", d=.25):
    c, n = np.asarray(c, float), unit(n)
    V = [c + unit(ex) * w, c + unit(ez) * h, c - unit(ex) * w, c - unit(ez) * h, c + n * d, c - n * d]
    o = mesh("jour", V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], M[mat])
    bpy_normales(o)
    return net(o, 0)


# ------------------------------------------------------------------ L'arme
def baguette():
    """Baguette de theatre d'ombres : tige d'ebene, poignee d'ivoire tournee, un croissant de lune ou pend un cavalier articule."""
    L = [net(lathe([(.9, -88), (1.15, -84), (1.5, -40), (1.7, -18)], 8, M["ebene"], "tige"), 14), net(lathe([(1.7, 18), (1.55, 40), (1.35, 72), (1.9, 76)], 8, M["ebene"], "tige"), 14)]
    L.append(net(lathe([(1.6, -18.5), (2.5, -18), (2.8, -16), (2.0, -14.5), (2.1, -12.5), (1.75, -10), (1.75, -4), (1.95, 0), (1.75, 4), (1.75, 9), (2.1, 11.5), (2.0, 13.5), (3.0, 15.0), (3.2, 16.6), (2.3, 18.4), (1.6, 19)], 14, M["ivoire_a"], "poignee"), 20))
    a = np.linspace(0, TAU * 3.2, 60)
    L.append(net(tube(np.stack([np.cos(a) * 2.0, np.sin(a) * 2.0, np.linspace(-9.5, 9.0, 60)], 1), .30, 4, M["laiton_c"]), 0))
    bagues(L, [(-19.6, 1.6, 2.6), (20.0, 1.6, 2.7), (46, 1.3, 2.3), (-44, 1.3, 2.2), (-78, 1.2, 1.9), (72.5, 1.8, 2.8)], "laiton_a")
    for z in (24.0, 27.0, 30.0):
        L.append(net(H.blob((0, 0, z), (2.3, 2.3, 1.5), "ivoire_a", sub=2), 22))
    L.append(net(pointe([(0, 0, -86), (0, 0, -92), (0, 0, -101)], 1.5, .05, "ivoire_a", 8, 6, None, [.8, 1, .04]), 16))
    # Le croissant
    c, R = A3(0, 2.0, 95), 20.0
    t = np.linspace(-2.75, 1.05, 13)
    C = [c + A3(0, math.cos(b) * (R - 3), math.sin(b) * (R - 3)) for b in t]
    W = [(0, 0), (.22, 3.0), (.5, 4.8), (.78, 3.2), (1, 0)]
    L += tranche(C, W, W, [(0, .2), (.2, 1.6), (.5, 2.4), (.8, 1.6), (1, .2)], [(-1, .06, "ivoire_a"), (-.72, .80, "ebene"), (-.10, 1.0, "laiton_a"), (.10, 1.0, "ebene"), (.60, .80, "feu_a"), (.86, .45, "ivoire_a"), (1, .06, None)], 44, angle=16)
    for i in range(7):                                                                 # rayons decoupes au dos du croissant
        b = -2.35 + i * .50
        d = A3(0, math.cos(b), math.sin(b))
        p = c + d * (R + .6)
        l = 7.5 if i % 2 else 4.5
        L += tranche([p - d * 1.5, p + d * l * .5, p + d * l], [(0, 1.7), (1, 0)], [(0, 1.7), (1, 0)], [(0, 1.4), (1, .1)], [(-1, .06, "ebene"), (0, 1, "ebene"), (1, .06, None)], 7, angle=16)
    L.append(net(lathe([(1.9, 74), (3.2, 75), (3.6, 77), (2.6, 79.5), (1.8, 80)], 12, M["laiton_a"], "culot"), 20))
    # La marionnette pendue dans le croissant
    e = c + A3(0, math.cos(1.05) * (R - 3), math.sin(1.05) * (R - 3))
    q = c + A3(0, 1.2, -2.0)
    L += decoupe(SOLDAT, q, (0, 1, 0), (0, 0, 1), .8, "carton", "ivoire_a", .80, .24)
    L += decoupe([(-1.2, 1.2), (6.0, 4.4), (9.6, 9.6), (8.6, 10.2), (4.6, 6.2), (-1.4, -.8)], q + (1.0, 2.0, 6.2), (0, 1, 0), (0, 0, 1), .5, "carton", "ivoire_a", .85, .20)   # bras articule
    L.append(poutre([q + (1.0, 9.8, -8), q + (1.0, 10.2, 16.5)], [.5, .5], [.4, .4], "ivoire_a", (1, 0, 0), 4, 6, 3, 20))       # sa pique
    L.append(losange(q + (1.0, 10.3, 19.5), (0, 1, 0), (0, 0, 1), 1.4, 3.6, (1, 0, 0), "feu_a", .5))
    for s in (1, -1):
        for y, z, w, h in ((0, 9.0, .5, .3), (0, 5.4, .8, 1.5), (0, 2.6, .5, .8)):
            L.append(losange(q + A3(s * .5, y, z), (0, 1, 0), (0, 0, 1), w, h, (1, 0, 0), "feu_b", .3))
        L.append(net(H.blob(tuple(q + A3(s * .9, 2.4, 6.0)), (.55, .75, .75), "laiton_c", sub=1), 22))
    for p in ((0, 0, 12.6), (0, 9.4, 13.6)):
        L.append(net(tube([q + p, (q + p + e) / 2 + (0, .6, 0), e], .14, 4, M["feu_b"]), 0))
    return L


arme_seule = baguette


# ------------------------------------------------------------------ La lanterne magique
def lanterne_magique(c):
    """Caisse de laiton, cheminee coiffee, objectif allume, plaque de verre peinte qui depasse des deux cotes."""
    c = np.asarray(c, float)
    L = [poutre([c - (0, 0, 7.5), c + (0, 0, 0), c + (0, 0, 7.5)], [7.6, 7.9, 7.6], [5.6, 5.8, 5.6], "laiton_a", (0, -1, 0), 7, 20, 7, 22)]
    for z, w, h, m_ in ((-8.2, 8.8, 6.8, "laiton_c"), (8.2, 8.8, 6.8, "laiton_c"), (9.6, 7.0, 5.2, "laiton_a")):
        L.append(poutre([c + (0, 0, z - .8), c + (0, 0, z + .8)], [w, w], [h, h], m_, (0, -1, 0), 6, 20, 3, 22))
    for sx in (1, -1):
        for sy in (1, -1):                                                             # montants et pieds en griffe
            L.append(net(tube([c + (sx * 7.6, sy * 5.5, -8), c + (sx * 7.6, sy * 5.5, 8)], [.75, .75], 6, M["laiton_c"]), 22))
            L.append(net(pointe([c + (sx * 7.6, sy * 5.6, -8.4), c + (sx * 8.6, sy * 6.4, -10.4), c + (sx * 8.0, sy * 6.0, -12.2)], 1.2, .2, "laiton_a", 6, 6, None, [1, 1, .3]), 20))
        L.append(poutre([c + (sx * 8.0, 0, -5.4), c + (sx * 8.3, 0, 0), c + (sx * 8.0, 0, 5.4)], [3.8, 4.2, 3.8], [.45, .5, .45], "laiton_c", (sx, 0, 0), 5, 12, 5, 20))
        for z in (-3.0, 0, 3.0):                                                       # ouies : la lumiere passe
            L.append(poutre([c + (sx * 8.55, -2.6, z), c + (sx * 8.55, 2.6, z)], [.55, .55], [.35, .35], "feu_a", (sx, 0, 0), 4, 6, 3, 20))
        L.append(net(H.blob(tuple(c + (sx * 8.9, 3.6, -4.6)), (.7, .7, .7), "ivoire_a", sub=1), 22))
    y = A3(0, -1, 0)                                                                    # objectif
    p = c + (0, -5.4, .4)
    L.append(tournage(p, [(5.9, 0), (6.1, .9), (5.0, 1.6), (4.9, 5.4), (5.9, 5.9), (6.0, 7.4), (4.8, 7.9), (4.5, 8.0)], "laiton_a", 22, tuple(y)))
    L.append(bague_(p + y * 8.0, [(4.2, 0), (4.9, 0), (4.9, 4.2), (6.4, 5.2), (6.6, 6.4), (5.6, 6.6), (4.6, 4.8), (4.2, 0)], "laiton_c", 24, tuple(y), 22))
    L.append(tournage(p + y * 8.0, [(4.5, .2), (4.5, 2.2), (3.2, 3.4), (1.4, 4.1), (0, 4.2)], "feu_b", 18, tuple(y), 0))
    for i in range(8):
        a = i * TAU / 8
        L.append(net(H.blob(tuple(p + y * 6.6 + A3(math.cos(a) * 6.0, 0, math.sin(a) * 6.0)), (.6, .6, .6), "laiton_c", sub=1), 22))
    h = c + (0, .8, 10.0)                                                               # cheminee
    L.append(net(lathe([(4.4, 0), (4.0, .8), (3.0, 1.6), (3.0, 7.0), (3.9, 7.6), (3.9, 8.8), (3.0, 9.4), (2.8, 11.5)], 14, M["laiton_a"], "cheminee"), 20))
    setV(L[-1], getV(L[-1]) + h)
    L.append(net(lathe([(2.4, 11.6), (2.4, 13.0)], 12, M["feu_a"], "flamme"), 0))
    setV(L[-1], getV(L[-1]) + h)
    L.append(net(lathe([(4.6, 12.8), (5.4, 13.4), (3.8, 15.2), (1.6, 16.6), (1.4, 18.0), (.02, 19.0)], 14, M["laiton_c"], "chapeau"), 20))
    setV(L[-1], getV(L[-1]) + h)
    for i in range(4):
        a = i * TAU / 4 + PI / 4
        L.append(net(tube([h + (math.cos(a) * 2.9, math.sin(a) * 2.9, 10.8), h + (math.cos(a) * 3.9, math.sin(a) * 3.9, 13.6)], [.35, .35], 5, M["laiton_c"]), 22))
    s0 = c + (2.5, -4.2, .6)                                                            # plaque de verre : quatre vignettes
    L.append(poutre([s0 - (19, 0, 0), s0 + (19, 0, 0)], [3.7, 3.7], [.30, .30], "feu_a", (0, -1, 0), 8, 10, 3, 20))
    for z in (-3.9, 3.9):
        L.append(poutre([s0 + (-19.4, 0, z), s0 + (19.4, 0, z)], [.65, .65], [.7, .7], "ebene", (0, -1, 0), 5, 8, 3, 20))
    for x in (-19.2, -10.6, 10.6, 19.2):
        L.append(poutre([s0 + (x, 0, -3.8), s0 + (x, 0, 3.8)], [.65, .65], [.65, .65], "ebene", (0, -1, 0), 5, 8, 3, 20))
    for x, P in ((-15.0, OISEAU), (15.0, CERF)):
        L += decoupe(np.array(P) - (0, 3), s0 + (x, -.5, 0), (1, 0, 0), (0, 0, 1), .3, "carton", None, .25)
    return L


# ------------------------------------------------------------------ Marionnettes du dos
def marionnettes():
    """Trois silhouettes plates sur leurs tiges, en eventail derriere les epaules."""
    L = []
    b = A3(2, 15.5, 112)
    for P, c, bas, inc, s in ((CERF, (33, 21, 174), (6, 15.5, 112), -.24, .95), (OISEAU, (-34, 21, 184), (-5, 15.5, 112), .16, .98), (SOLDAT, (7, 25, 206), (1, 16.5, 112), -.06, .82)):
        c, bas = A3(*c), A3(*bas)
        ex, ez = A3(math.cos(inc), .10, math.sin(inc)), A3(-math.sin(inc), 0, math.cos(inc))
        L += decoupe(P, c, ex, ez, .8, "carton", "ivoire_a", s, .30)
        L.append(net(tube([bas, (bas * .45 + c * .55), c - ez * 1.0 * s + (0, 1.0, 0)], [.62, .55, .38], 6, M["ebene"]), 22))
        n = np.cross(ex, ez)
        for sg in (1, -1):
            for x, z, w, h in {id(CERF): ((8.6, 7.6, .55, .40), (-5.5, 1.4, .8, 1.2), (-2.4, 1.2, .8, 1.2), (.8, 1.2, .8, 1.2), (4.4, 1.6, .7, 1.4)), id(OISEAU): ((9.4, 3.6, .5, .4), (-4.6, 7.6, .7, 2.0), (-2.2, 7.4, .7, 2.0), (0, 5.8, .6, 1.5), (2.6, .6, .9, .7), (-1.0, .2, .9, .7)), id(SOLDAT): ((0, 10.7, .8, .35), (0, 6.6, .9, 1.7), (0, 3.4, .6, .9), (3.2, -7.0, .4, 1.4), (-3.3, -7.0, .4, 1.4))}[id(P)]:
                L.append(losange(c + ex * x * s + ez * z * s + n * sg * .42, ex, ez, w, h, n, "feu_a", .3))
        L.append(net(H.blob(tuple(c - ez * .5 * s + (0, -.5, 0)), (.9, .7, .9), "laiton_c", sub=1), 22))
    L.append(poutre([b + (0, -.4, -13), b + (0, .6, 0), b + (0, -.2, 8)], [6.6, 7.4, 8.2], [1.9, 2.2, 2.0], "cuir_h", (0, 1, 0), 5, 16, 7, 22))        # etui
    for z in (-10, 5.5):
        L.append(poutre([b + (0, .2, z - 1), b + (0, .2, z + 1)], [8.6 if z > 0 else 7.6, 8.7 if z > 0 else 7.6], [2.7, 2.7], "laiton_a", (0, 1, 0), 5, 16, 3, 22))
    return L


# ------------------------------------------------------------------ La tete
def tete(k):
    sk = np.array(TEINT)
    noir = (.030, .022, .034)
    v, T = tete4(k, TEINT, dict(menton=(0, -.75, -.35), menton2=(-.95, -.35, .05), angle=(-.70, 0, .45), arcade=(0, -.45, .05), racine=(-.05, .10, 0), nez=(0, -.95, -.35), base_nez=(0, -.35, -.10), aile=(-.05, 0, 0), pommette=(.45, -.55, .15), joue=(-1.05, .95, .10), bouche=(.35, 0, .10), levre=(0, .20, .02), tempe=(-.55, .35, 0), oreille=(.55, 0, .25), front=(0, 0, .4), coin_ext=(.10, 0, .15)), 14500, 1.0, retouche=vieux(.30),
                 iris=(.80, .58, .22), sourcil=noir, levres=(.330, .190, .160), fronce=.12, epais=.80, barbe=.70, poil=tuple(SUIE * 1.5), fard=(.120, .080, .085), trait_=1.0, regard=(.0, -.04),
                 sourcils=[(1.5, 2.15), (2.7, 3.45), (4.0, 4.60), (5.3, 4.35), (6.3, 3.05)],
                 marques=traits_age(TEINT, 1.0, True) + [([(3.15, .2), (3.15, 2.9)], [.24, .02], noir, .92, True), ([(3.15, -1.2), (3.10, -3.0), (3.15, -5.2)], [.24, .13, .01], noir, .92, True),
                                                       ([(2.3, -3.1), (3.9, -4.7), (4.6, -6.9)], [.02, .40, .05], tuple(sk * (.52, .42, .48)), .42, True)])
    for q in T:
        if q.data.attributes.get("vis"):
            crane_rase(q, SUIE * 1.6, .50, 7.0, 2.4, -5.0)
    for s in (1, -1):                                                                  # moustache ciree, fine et relevee
        for i, (x, l) in enumerate(((.30, 1.0), (.75, 1.25))):
            T.append(tag(meche4([e0(s * x, -9.05 + .15 * i, -4.35 - .12 * i), e0(s * (x + 1.5), -8.75 + .15 * i, -5.10 - .10 * i), e0(s * (x + 2.9 * l), -7.55 + .1 * i, -5.05), e0(s * (x + 3.9 * l), -6.75, -3.95 + .2 * i)], .40, SUIE * 1.0, SUIE * 2.2, 8, (.5, 1, .7, .05), dehors=(s * .3, -1, .1), ep=.45), "head"))
    for i, x in enumerate((-.55, 0, .55, -.28, .28)):                                      # barbiche en pointe
        T.append(tag(meche4([e0(x * 1.3, -8.55 + .25 * (i > 2), -7.55 - .15 * (i > 2)), e0(x * 1.1, -8.80, -8.9), e0(x * .5, -8.55, -10.6), e0(x * .15, -8.75, -12.2 - .4 * (i == 1))], .62, SUIE * 1.0, SUIE * 2.4, 7, (.5, 1, .75, .05), dehors=(x * .3, -1, .1), ep=.5), "head"))
    for s in (1, -1):                                                                  # larmes d'ivoire aux oreilles
        p = e0(s * 8.4, 1.0, -4.6)
        T += [tag(q, "head") for q in [anneau_(p, (0, 1, 0), (0, 0, 1), .75, .18, "laiton_c", 11, 5), net(pointe([p - (0, 0, .7), p - (0, 0, 2.6), p - (0, 0, 4.2)], .7, .1, "ivoire_a", 8, 7, None, [.2, 1, .5]), 20)]]
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
def champion34():
    reset()
    rig("Manny")
    rayures("raies", ((.25, .115), (.75, .115)), 0)
    rayures("rayons_", ((.5, .045),), 0)
    rayures("fines", ((.25, .05), (.75, .05)), 0)
    mats3(raye=S_((.545, .480, .370), lo=.62, hi=1.25), raye_n=S_((.040, .032, .046), lo=.5, hi=1.9), noir_s=S_((.036, .030, .044), lo=.45, hi=2.2), gilet=S_((.055, .042, .058), lo=.5, hi=2.0), lin=S_((.600, .555, .460), lo=.72, hi=1.2), gant_b=S_((.620, .580, .500), lo=.70, hi=1.2), prune=S_((.090, .040, .075), lo=.5, hi=1.7), panta=S_((.066, .052, .070), lo=.5, hi=1.9),
          cuir_h=CUIR_((.120, .062, .036)), botte=CUIR_((.042, .034, .042)), lueur=GLOW_(IVOIRE), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("raye", "raies", 6.4, (.034, .027, .040), None, .0, 1.0)
    brode("raye_n", "rayons_", 4.4, (.520, .440, .310), None, .1, .95)
    brode("gilet", "fines", 2.4, (.190, .130, .080), None, .2, .8)
    brode("panta", "fines", 3.4, (.250, .200, .150), None, .1, .85)
    bd.PLANS.clear()
    bd.PLANS.update(noir_s=6.5, panta=6.5, gant_b=6.0, lin=5.0)
    o = []
    k = Chair(o, "homme", {"chest": .84, "clav": .88, "spine": .80, "pelvis": .84, "neck": .86, "upper": .71, "fore": .76, "mi": .80, "hand": .99, "thigh": .78, "shin": .82})
    v, T = tete(k)
    tv, D = k.vt, k.T
    # Chemise, lavalliere, gilet de soie
    o.append(peau_torse(k, "lin", 134, 151, 10, 4, .5, .35))
    o.append(tag(col_montant(147.0, 154.5, 7.6, 6.3, "lin", None, 1.0, 0, h=lambda u: 1.2 * np.cos(TAU * u), doublure="lin", bord=.4), "neck"))
    corsage(k, D, lambda a: 142.0 - 12.0 * np.exp(-(a / .30) ** 2) + 2.0 * np.clip(np.abs(a) / 1.2, 0, 1), lambda a: 95.0 - 3.5 * np.exp(-((np.abs(a) - .32) / .2) ** 2), "gilet", "laiton_a", .9, .5, .3, .2, None, .4, lisse=1.0)
    p = tv.onto(D, [(0, 0, 146.0)], (0, -1, 0), 2.6)[0]
    for a, l, w in ((.35, 10.5, 3.3), (-.35, 11.5, 3.3), (1.25, 7.5, 3.0), (-1.25, 7.0, 3.0), (.05, 8.0, 2.8)):
        d = A3(math.sin(a), -.30, -math.cos(a))
        o.append(tag(petale(p, d, (0, -1, .1), l, w, "lin", None, .10, .35, .45, 8, 7, .3), "chest"))
    o += tags(cabochon(tuple(p + (0, -1.7, 0)), 1.7, 1.7, "feu_a", "laiton_c", (0, -1, .1), 1.1, 14, .55), "chest")
    # Queue-de-pie rayee : ajustee, coupee devant, deux longs pans derriere qui finissent en ombre
    ch = dechire(20, 6, (0, 5.0), 2)
    ouv = lambda z: np.interp(z, [30, 60, 84, 95, 104, 126, 150], [2.45, 2.20, 1.70, 1.05, .74, .52, .50])
    q, G = manteau(D, tv, 150.0, 30, lambda z: -ouv(z), ouv, "raye", "laiton_a", "noir_s", 1.35, (4, 17), 5, 1.6, lambda u: ch(u) + 11 * np.exp(-((u - .5) / .035) ** 2), seed=3, bord=.8, taille=101, wave=.45)
    o.append(q)
    L_, CC = revers(G, 8, "noir_s", "laiton_a", 20, 1.25, 1.2, 1.3, .5, "noir_s", .55)
    o += L_
    o += coutures(G, (26, 40, 55, 69), 3, 40, "laiton_a", .26, 101, 30, .8)
    for j_ in (40, 55):                                                                  # boutons de taille, au dos
        for i in (15, 18):
            p, n = dessus(G, i, j_, 1.0)
            o += [suit(x, 101, 30) for x in bouton(p, n, 1.15, "ivoire_a", "belly", "laiton_a")]
    wv = lambda P: .50 * np.clip((96 - P[:, 2]) / 90, 0, 1) ** 1.2
    g = np.random.default_rng(8)
    for i in range(17):                                                                 # langues d'ombre qui coulent des pans
        t = i / 16
        a = -1.12 + 2.24 * t
        r0 = A3(math.sin(a) * 25.5, 0, 0) + A3(0, math.cos(a) * 20 - 1, 0)
        d = unit(r0 * (1, 1, 0))
        z0 = 58 + 6 * g.uniform(-1, 1)
        l = g.uniform(.8, 1.15)
        c_ = np.cross(d, (0, 0, 1))
        P = [r0 * .86 + (0, 0, z0), r0 * .98 + (0, 0, z0 - 20), r0 * 1.10 + c_ * g.normal(0, 2.5) + (0, 0, 20), r0 * (1.25 + .15 * l) + c_ * g.normal(0, 4) + (0, 0, 7), r0 * (1.42 + .3 * l) + c_ * g.normal(0, 5) + (0, 0, 4.5 + 4 * g.random())]
        o.append(ruban(P, 4.2 * g.uniform(.75, 1.15), "ombre", None, tuple(c_), "skirt", wv, .5, .3, 22, [.75, 1, .95, .6, .05], vrille=[0, .25, -.3, .5]))
    # Col de theatre : un grand eventail raide, ourle de laiton, en trois hauteurs
    A0, A1 = .62, TAU - .62
    n_ = 9

    def col_(u, w):
        a = A0 + (A1 - A0) * u
        dd = .5 - .5 * np.cos(a)
        feston = np.abs(np.cos(u * n_ * PI)) ** .7
        h = (9 + 24 * dd ** .8) * (1 + .14 * np.sin(a)) * (.86 + .14 * feston)
        r = 8.6 + (3.4 + 11.0 * dd) * w ** 1.25 + 1.1 * np.cos(u * n_ * TAU) * w
        return np.sin(a) * r * 1.10, .9 - np.cos(a) * r * (.96 + .06 * w), 146.5 + 2.6 * dd + h * w * (1 - .10 * w)
    o.append(tag(coque(grille(col_, 14, 91), "noir_s", "laiton_c", (0, 0, 200), .55, .8, .22, .16, 0, 80, 12, False, (1, 1, 1, 1), True, doublure="raye_n", angle=24), "chest"))
    # Manches rayees jusqu'au coude, manchettes ; longs gants blancs
    for c_, sd in (("l", 5), ("r", 8)):
        manche_(k, "raye", c_, ((-.06, .10, .55, .85, 1.0), (.7, .55, .45, .85, 1.0)), seed=sd, plis=4, creux=.6, fronce=((.86, .10, 60, .7), (.30, .12, 60, .4)), dome=.45)
    for i, dy in enumerate((-5.2, 5.2, 0)):                                              # epaulettes en pans de rideau, franges de laiton
        c0, d = k.a + A3(-6.0, dy * .62, 9.6 + 1.0 * (i == 2)), unit(A3(1, dy * .085, -.24))
        k.membre(petale(c0, d, (.35, 0, 1), 18.5 if i == 2 else 16.0, 5.4, "noir_s", "laiton_c", -.34, .55, .30, 12, 9, .5), "pad_l")
    for i in range(11):
        a = -1.25 + 2.5 * i / 10
        p = k.a + A3(8.4 + 2.4 * math.cos(a), 9.2 * math.sin(a), 2.6 - 1.8 * abs(math.sin(a)))
        k.membre(net(tube([p, p + (.7, 0, -2.6), p + (.8, 0, -5.6 + .8 * (i % 2))], [.42, .55, .30], 5, M["laiton_a" if i % 2 else "ivoire_a"]), 20), "pad_l")
    k.membre(gaine(k.vb, k.A, k.b, k.a, (-.10, .16), ([-.10, .02, .16], [2.9, 2.1, 1.7]), "noir_s", "laiton_a", 0, 0, (), 10, 40, .6, .6, (1, 1), dos=True, nv=6, far=18), "auto")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (-.06, 1.02), ([-.06, .06, .5, .9, 1.02], [.55, .50, .60, .9, 1.1]), "gant_b", None, 3, .35, ((.12, .10, 60, .5), (.88, .12, 55, .7)), 22, 40, .4, .4, (0, 0), dos=False, seed=5, nv=18, far=18), "lowerarm_l")
    d_, f_, l_ = repere(k.c, k.b)
    for i in range(5):                                                                 # petits boutons du gant
        q, n, _ = sur_bras(k, .10 + .085 * i, 2.5, 4.4 + .32 * i)
        for x in bouton(q, n, .62, "laiton_c", "lowerarm_l"):
            k.membre(x, "lowerarm_l")
    o += [main_(k, 1, "gant_b", None, .12, .46), main_(k, -1, "gant_b", None, .12, .46)]
    # Lanterne et son harnais
    c = A3(0, -21.5, 108.5)
    for s in (1, -1):
        q, p_ = baudrier(tv, D, (0, -1, 122), (s * .52, 0, .85), 1.7, 4.4, "cuir_h", "laiton_a")
        o.append(tag(q, "chest"))
        o.append(ruban([c + (s * 7.4, 5.0, 7.5), c + (s * 9.0, 8.0, 12.0), tv.onto(D, [(s * 8.6, 0, 127)], (0, -1, 0), 5.0)[0]], 1.5, "cuir_h", "laiton_a", (1, 0, 0), "belly", 0, .5, .4, 12))
        o.append(tag(anneau_(c + (s * 7.6, 5.4, 8.6), (1, 0, 0), (0, .5, .8), 1.5, .42, "laiton_c", 17, 5), "belly"))
    o.append(bague(tv, D, 104.0, 2.4, .4, .2, "cuir_h", "laiton_a", 2.2, .8, t="belly", bord=.4))
    o += tags(lanterne_magique(c), "belly")
    o += tags(marionnettes(), "chest", lambda P: .16 * np.clip((P[:, 2] - 125) / 90, 0, 1))
    # Pantalon etroit, guetres d'ivoire, souliers pointus
    jambe_(k, "panta", ((-.10, .04, .30, .70, 1.0), (.9, 1.2, .9, .7, .6)), (-.10, 1.0), creux=.5)
    tibia_(k, "panta", (.16, 1.05), ((.16, .30, .70, 1.05), (.8, .9, .8, .8)), creux=.4)
    for A_, B_, t0, t1, D_, t in ((k.g, k.h, .02, .92, k.L, "thigh_l"), (k.p, k.g, .30, 1.0, k.L, "calf_l")):      # galon de laiton et boutons sur le cote
        _, f_, l_ = repere(A_, B_)
        th = math.atan2(l_[0], f_[0])
        P = enroule(k.vj, D_, A_, B_, np.array([[th]]), np.linspace(t0, t1, 16)[:, None], 1.7, 20, 0)[:, 0]
        k.membre(net(tube(P + (0, -.7, 0), .32, 5, M["laiton_a"]), 22), t)
        k.membre(net(tube(P + (0, .7, 0), .32, 5, M["laiton_a"]), 22), t)
        for q in P[2::3]:
            for x in bouton(q + (.2, 0, 0), (1, 0, 0), .62, "ivoire_a", t):
                k.membre(x, t)
    F = chausse(k, "botte", "ebene", 13, pointe_=1.22)
    semelle(k, F, "ebene", 2.0)
    k.membre(gaine(k.vj, F, k.p, k.g, (-.02, .40), ([-.02, .08, .24, .40], [1.0, .9, 1.0, 1.7]), "gant_b", "laiton_a", 2, .15, (), 14, 44, .5, .5, (1, 1), dos=True, seed=3, nv=9, far=20), "calf_l")
    for i in range(5):
        a = k.p + (k.g - k.p) * (.05 + .075 * i)
        q = a + A3(5.6 + .22 * i, -1.0, 0)
        for x in bouton(q, (1, -.2, 0), .75, "laiton_c", "calf_l"):
            k.membre(x, "calf_l")
    wm = lambda P: .15 * np.clip((100 - P[:, 2]) / 30, 0, 1)
    for x, y, l, m1, m2, a in ((14.5, -9.0, 9.0, "ivoire_a", "ebene", .15), (17.2, -3.0, 15.0, "carton", "feu_a", -.12)):      # les deux masques, a la hanche gauche
        p = A3(x, y, 100)
        n = unit(A3(x, y * 1.6, 0))
        ex = unit(np.cross((0, 0, 1), n))
        ex, ez = ex * math.cos(a) + A3(0, 0, 1) * math.sin(a), A3(0, 0, 1) * math.cos(a) - ex * math.sin(a)
        c = p + n * 3.0 - (0, 0, l)
        o += tags(decoupe(MASQUE, c, ex, ez, 1.1, m1, "laiton_c", .95, .28) + [losange(c + ex * s * 2.0 + ez * .9 + n * .5, ex, ez, 1.35, .62, n, m2, .3) for s in (1, -1)] + [losange(c + ez * -3.0 + n * .5, ex, ez, 1.7, .55, n, m2, .3), net(tube([p, c + ez * 5.0], .28, 5, M["cuir_h"]), 0), net(H.blob(tuple(c + ez * 5.4 + n * .4), (.8, .8, .8), "laiton_c", sub=1), 22)], "skirt", wm)
    allege(o, ("botte",), .8)
    o += pour_arme(baguette())
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
