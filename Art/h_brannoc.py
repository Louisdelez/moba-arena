"""Brannoc, le Dernier Passeur : batelier noye du Sel-Morne, son ancre et sa lanterne (voir CHAMPIONS.md, fiche 12).

Lancer : pool.ps1 'h_brannoc:croquis12' | 'h_brannoc:champion12' | 'h_brannoc:arme12'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot10 import *

brancher(sys.modules[__name__])

TEINT = (.270, .375, .290)
VASE, GOEMON, OLIVE = A3(.022, .040, .028), A3(.060, .130, .045), A3(.330, .360, .110)


mele = lambda a, b, k: np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


# ------------------------------------------------------------------ Ce que la mer a laisse
def oriente(o, p, n, tour_=0.0, s=1.0):
    """Pose une piece modelee debout (axe z) sur le point p, le long de la normale n."""
    n = unit(np.asarray(n, float))
    u = unit(np.cross(n, (.31, .22, .92) if abs(n[2]) < .9 else (1, 0, 0)))
    w = np.cross(n, u)
    V = getV(o) * s
    c, q = math.cos(tour_), math.sin(tour_)
    a, b = V[:, 0] * c - V[:, 1] * q, V[:, 0] * q + V[:, 1] * c
    setV(o, np.asarray(p, float) + np.outer(a, u) + np.outer(b, w) + np.outer(V[:, 2], n))
    return o


def bernacle(p, n, r, g, lueur=False):
    h = r * g.uniform(.9, 1.5)
    k = g.uniform(.40, .55)
    L = [tour([(r * 1.08, -r * .3), (r, 0), (r * .80, h * .60), (r * (k + .10), h), (r * (k - .06), h * .94), (r * (k - .16), h * .55)], "nacre_", "z", (0, 0, 0), 7, (1, g.uniform(.8, 1.0)), 16)]
    L.append(tour([(r * (k - .10), h * .60), (.02, h * (.80 if lueur else .55))], "ame" if lueur else "creux", "z", (0, 0, 0), 5))
    a = g.uniform(0, TAU)
    n = unit(np.asarray(n, float) + g.normal(0, .16, 3))
    return [oriente(q, p, n, a) for q in L]


def moule(p, n, l, g):
    """Une moule : deux coques en goutte, bleu nuit, entrouvertes."""
    a, out = g.uniform(0, TAU), []
    n = unit(np.asarray(n, float) + g.normal(0, .35, 3))
    for s in (1, -1):
        o = H.blob((0, 0, 0), (l * .30, l * .20, l * .62), "moule", sub=2)
        V = getV(o)
        V[:, 0] *= 1 - .45 * V[:, 2] / (l * .62)
        V[:, 1] = np.maximum(V[:, 1] * s, -.02 * l) * s
        V[:, 1] += s * (.05 * l + .10 * (V[:, 2] + l * .6))
        V[:, 2] += l * .5
        setV(o, V)
        out.append(oriente(net(o, 26), p, n, a))
    return out


def goemon(p, d, l, g, w=1.5, c=GOEMON, n=11, mat_t="cape", vague=None, ep=.22, dehors=None):
    """Laniere de varech : bord ondule, pointe effilee."""
    p, d = A3(*p), unit(d)
    u = np.linspace(0, 1, n)
    k = unit(np.cross(d, (.3, .9, .2)))
    q = np.cross(d, k)
    X = p + np.outer(u * l, d) + np.outer(np.sin(u * 7 + g.uniform(0, 6)) * w * .55 * u, k) + np.outer(np.sin(u * 5 + g.uniform(0, 6)) * w * .5 * u, q)
    f = g.uniform(.7, 1.5)
    o = meche4(X, w, c * f, mele(c, OLIVE, g.uniform(.4, .9)), n, (.5, 1, .75, 1.05, .7, .85, .04), dehors=dehors, ep=ep, vrille=g.uniform(-.8, .8))
    return tag(o, mat_t, vague) if vague else tag(o, mat_t)


# ------------------------------------------------------------------ L'arme
def matieres_():
    matieres()
    braise_("ame", (.045, .800, .220))
    braise_("ame2", (.560, 1.0, .660))
    acier_("rouille", (.185, .062, .026), metal=.35, rough=.72, lo=.34, hi=2.3, scale=.07, edge=1.7, bump=.35, cavity=.95)
    acier_("rouille2", (.080, .038, .028), metal=.35, rough=.75, lo=.40, hi=2.2, scale=.07, edge=1.6, bump=.3, cavity=.95)
    acier_("fer", (.135, .128, .118), rough=.50, lo=.35, hi=2.0, scale=.07, edge=1.9, bump=.3, cavity=.95)
    mk("nacre_", (.520, .490, .400), .62, .0, lo=.45, hi=1.45, edge=1.7, scale=.10, ao=4, bump=.2, cavity=.95, genre=None)
    mk("moule", (.030, .048, .110), .20, .15, lo=.5, hi=2.4, edge=2.2, scale=.10, ao=4, bump=.1, cavity=.9, genre=None)
    mk("bulbe", (.300, .300, .085), .35, .0, lo=.6, hi=1.5, edge=1.4, scale=.1, ao=3, bump=.05, cavity=.8, genre=None)
    mk("vase", (.120, .130, .095), .7, .0, lo=.4, hi=1.9, edge=1.5, scale=.08, ao=6, bump=.4, cavity=.95, genre=None)
    mk("chanvre", (.235, .180, .105), .8, .0, lo=.45, hi=1.7, edge=1.4, scale=.08, ao=4, bump=.3, cavity=.95, genre=None)


BAS = -A3(.63, .72, .28)                                                        # le bas du monde vu depuis la main


def ancre():
    """L'ancre du dernier bac : fer rouille, pattes affutees, une veine d'ames dans la verge, sa chaine qui pend."""
    g = np.random.default_rng(4)
    L = [poutre([(0, 0, -24), (0, 0, 10), (0, 0, 52), (0, 0, 90)], [1.7, 1.8, 2.5, 3.6], [1.7, 1.9, 3.0, 4.6], "rouille", (1, 0, 0), 2.8, 8, 12, 18)]
    poignee(L, -15, 14.5, 1.7, "chanvre", None, pas=1.9)
    bagues(L, [(-18, 1.7, 3.0), (17.0, 1.6, 3.2), (57, 2.2, 5.0)], "rouille2")
    L += tranche([(0, 0, 27), (0, 0, 54), (0, 0, 86)], [(0, 0), (.15, .75), (.85, 1.2), (1, 0)], [(0, 0), (.15, .75), (.85, 1.2), (1, 0)], [(0, 2.5), (.4, 3.1), (1, 4.2)], [(-1, .70, "creux"), (-.62, .92, "ame"), (-.28, 1.0, "ame2"), (.28, 1.0, "ame"), (.62, .92, "creux"), (1, .70, None)], 22, angle=16)
    # Bras et pattes
    B_ = tranche([(0, -.5, 92), (0, 16, 90), (0, 32, 78), (0, 42.5, 57)], [(0, 6.5), (.35, 4.6), (.8, 3.4), (1, 1.6)], [(0, 7.5), (.35, 6.4), (.8, 4.6), (1, .8)], [(0, 3.6), (.6, 2.6), (1, 1.2)],
                 [(-1, .05, "fer"), (-.62, .62, "rouille"), (-.18, 1.0, "rouille2"), (.0, 1.15, "ame"), (.14, 1.15, "rouille2"), (.32, 1.0, "rouille"), (1, .45, None)], 30, angle=18)
    B_ += tranche([(0, 26.5, 78), (0, 38.5, 60), (0, 45.5, 43), (0, 49.0, 27)], [(0, 1.5), (.26, 11.5), (.42, 10.6), (.75, 4.6), (1, 0)], [(0, 1.5), (.26, 11.5), (.42, 10.6), (.75, 4.6), (1, 0)], [(0, 1.6), (.4, 1.9), (1, .2)],
                  [(-1, .05, "fer"), (-.74, .66, "rouille"), (-.16, 1.25, "rouille2"), (.16, 1.25, "rouille"), (.74, .66, "fer"), (1, .05, None)], 24, nrm=(0, .86, .51), angle=16)
    for s in (1, -1):
        for q in ((0, 34.5, 71), (0, 39.5, 61)):
            B_.append(net(H.blob((s * 4.6, q[1], q[2]), (1.5, 1.4, 1.4), "rouille2", sub=1), 20))
    L += deux(B_, 1)
    L += tranche([(0, 0, 94), (0, 0, 105), (0, 0, 121)], [(0, 7.0), (.28, 3.4), (.45, 4.4), (1, 0)], [(0, 7.0), (.28, 3.4), (.45, 4.4), (1, 0)], [(0, 3.4), (.4, 2.2), (1, .15)], [(-1, .05, "fer"), (-.5, .75, "rouille"), (0, 1.1, "rouille"), (.5, .75, "fer"), (1, .05, None)], 16, angle=16)
    for s in (1, -1):
        L += [net(q, 22) for q in cabochon((s * 3.4, 0, 92.5), 3.4, 3.4, "ame", "rouille2", (s, 0, 0), 1.6, 9, 1.0)]
    # Jas de bois cercle de fer, en garde au-dessus du poing
    L.append(poutre([(-27, 0, 25.5), (-13, 0, 22.6), (0, 0, 21.5), (13, 0, 22.6), (27, 0, 25.5)], [1.5, 2.3, 2.9, 2.3, 1.5], [1.6, 2.5, 3.2, 2.5, 1.6], "bois", (0, 0, 1), 3.2, 8, 14, 18))
    for s in (1, -1):
        for x, z, r in ((8.0, 22.0, 3.1), (17.5, 23.3, 2.6)):
            L.append(tour([(r * .86, x - 1.2), (r, x - .9), (r, x + .9), (r * .86, x + 1.2)] if s > 0 else [(r * .86, -x - 1.2), (r, -x - .9), (r, -x + .9), (r * .86, -x + 1.2)], "rouille2", "x", (0, 0, z), 8))
        L.append(net(H.blob((s * 28.0, 0, 25.8), (2.7, 2.6, 2.6), "rouille", sub=2), 20))
    # Organeau et chaine
    L.append(anneau_((0, 0, -29.5), (0, 1, 0), (0, 0, 1), 6.0, 1.35, "rouille", 17, 6))
    L += chaine_([(0, 0, -34), (-6, -9, -45), (-10, -22, -50), (-3, -30, -42), (8, -24, -26), (15, -9, -11)], 2.7, "rouille2", .72, 4, 9)
    q = np.linspace(0, 1, 40)
    a = q * TAU * 2.6
    L += chaine_(np.stack([np.cos(a) * 5.4, np.sin(a) * 5.8, 34 + 15 * q], 1), 2.3, "rouille2", .72, 4, 9)
    # Coquillages et varech
    for p, n, r in (((3.4, 9, 87), (1, .2, -.4), 1.5), ((3.2, 13, 84.5), (1, 0, -.3), 1.1), ((3.4, 6.5, 84), (1, -.2, -.6), 1.0), ((2.6, 11, 91.5), (1, 0, .4), 1.2), ((-3.2, -10, 87), (-1, -.2, -.3), 1.5), ((-3.2, -14, 85), (-1, 0, -.3), 1.1), ((-3.0, -7, 84), (-1, 0, -.5), .9), ((2.4, 3.2, 63), (1, .8, 0), 1.3), ((2.6, 3.4, 67), (1, .7, 0), 1.0), ((-2.6, -3.2, 61), (-1, -.8, 0), 1.2),
                    ((3.0, -25, 85), (1, -.2, 0), 1.3), ((3.0, -28, 81.5), (1, 0, 0), 1.0), ((9, 1.5, 24.6), (.1, .5, 1), 1.0), ((-11, 1.8, 24.6), (-.1, .6, 1), 1.2), ((-13.5, 1.2, 25), (-.1, .4, 1), .8)):
        L += bernacle(p, n, r, g, r > 1.4)
    for p, l, w in (((0, 20, 85), 20, 1.8), ((1, 17, 86), 13, 1.4), ((0, -24, 83), 24, 1.9), ((0, -21, 85), 15, 1.4), ((-20, 0, 23), 15, 1.4), ((0, 4, 56), 12, 1.3)):
        o = goemon(p, unit(BAS + g.normal(0, .10, 3)), l, g, w, GOEMON, 10, "hand_r")
        L.append(o)
    return L


arme_seule = ancre


# ------------------------------------------------------------------ La lanterne des morts
def lanterne(c, s=1.0):
    L = [tour([(.1, -13.4), (3.0, -13.2), (3.4, -12.2), (7.4, -11.6), (7.8, -10.4), (6.6, -9.4), (5.6, -9.0)], "rouille2", "z", (0, 0, 0), 6, angle=18),
         tour([(5.3, -9.2), (6.1, -1.0), (4.9, 7.8)], "ame", "z", (0, 0, 0), 6, angle=8),
         tour([(5.4, 7.4), (7.6, 7.2), (8.0, 8.2), (5.4, 10.8), (3.4, 11.6), (3.2, 13.0), (3.9, 13.6), (2.2, 15.4), (.1, 15.8)], "rouille2", "z", (0, 0, 0), 6, angle=18),
         tour([(6.5, -1.7), (7.0, -1.3), (7.0, -.5), (6.5, -.1)], "rouille", "z", (0, 0, 0), 6, angle=18)]
    for i in range(6):
        a = i * TAU / 6
        e = A3(math.cos(a), math.sin(a), 0)
        L.append(net(tube([e * 6.3 + (0, 0, -10), e * 6.9 + (0, 0, -1), e * 5.9 + (0, 0, 8)], [.62, .55, .62], 5, M["rouille"]), 20))
        L.append(net(pointe([e * 7.4 + (0, 0, 8), e * 9.0 + (0, 0, 9.2), e * 9.2 + (0, 0, 11.6)], .8, .05, "rouille2", 6, 5), 16))
        b = a + TAU / 12                                                        # une ame colle son visage de flamme a chaque vitre
        n, t = A3(math.cos(b), math.sin(b), 0), A3(-math.sin(b), math.cos(b), 0)
        k = (-1) ** i
        L += tranche([n * 4.75 + (0, 0, -8), n * 5.25 + t * k * .7 + (0, 0, -3), n * 5.1 - t * k * .6 + (0, 0, 1.6), n * 4.5 + t * k * .3 + (0, 0, 6.6)], [(0, .6), (.35, 2.0), (.7, 1.0), (1, 0)], [(0, .6), (.35, 2.0), (.7, 1.0), (1, 0)], [(0, .5), (.4, .6), (1, .1)], [(-1, .05, "ame2"), (0, 1, "ame2"), (1, .05, None)], 9, nrm=tuple(n), angle=12)
    L.append(anneau_((0, 0, 18.2), (1, 0, 0), (0, 0, 1), 3.0, .62, "rouille", 15, 5))
    for q in L:
        setV(q, getV(q) * s + np.asarray(c, float))
    return L


# ------------------------------------------------------------------ Le champion
OUV = .46


def pelerine(u, w):
    """Le col de cire qui tombe sur les epaules et les fait paraitre basses."""
    th = OUV + (TAU - 2 * OUV) * u
    K = [0, .2, .42, .64, .84, 1]
    s = np.abs(np.sin(th)) ** 1.7
    dos = .5 - .5 * np.cos(th)
    rx = np.interp(w, K, [9.4, 14.5, 21.0, 28.5, 35.0, 38.8])
    ry = np.interp(w, K, [9.6, 11.4, 13.2, 15.2, 17.0, 18.6]) + 1.6 * dos * np.clip(w * 2, 0, 1)
    z = np.interp(w, K, [156.0, 151.5, 146.0, 139.0, 131.5, 123.5]) * (1 - s) + np.interp(w, K, [157.0, 154.4, 152.4, 147.4, 139.0, 128.0]) * s
    q = pli(th * 6 + 1.0 + .8 * np.sin(th * 2)) * (.15 + 1.25 * np.clip(w, 0, 1) ** 1.3)
    return np.sin(th) * (rx + q), 1.0 - np.cos(th) * (ry + q), z


def sur_pelerine(u, w, off=0.0):
    f = lambda a, b: np.array([float(x) for x in pelerine(np.array(a), np.array(b))])
    p = f(u, w)
    n = unit(np.cross(f(u + .01, w) - p, f(u, w + .01) - p))
    n = n if n @ (p - A3(0, 1, 128)) > 0 else -n
    return p + n * off, n


def suroit(v):
    """Chapeau de marin, bord releve devant, longue nuque dechiree derriere."""
    ch = dechire(18, 6, (0, 2.6), 2)
    c = E0 + A3(0, 2.3, 0)

    def f(u, w):
        th = u * TAU
        dos = .5 - .5 * np.cos(th)
        zb = 2.9 + 2.9 * np.cos(th) - .8 * np.abs(np.sin(th))
        q = np.clip(w / .52, 0, 1)
        s = np.clip((w - .52) / .48, 0, 1)
        k = 1 + .025 * np.cos(th * 6) * np.sin(q * PI)
        rx, ry = 10.3 * np.sin(q * PI / 2) ** .72 * k, 12.6 * np.sin(q * PI / 2) ** .72 * k
        l = 5.0 + 9.5 * dos ** 1.5 + 1.0 * np.sin(th * 3 + .7)
        z = zb + (16.9 - zb) * np.cos(q * PI / 2) ** .80 + s ** 1.3 * (4.6 * (1 - dos) ** 2.2 - 8.8 * dos ** 1.4 - 1.6 * np.abs(np.sin(th)) + 1.1 * np.sin(th * 4 + 1)) + ch(u) * dos * s ** 3
        return c[0] + np.sin(th) * (rx + l * s), c[1] - np.cos(th) * (ry + l * s), c[2] + z
    G = grille(lambda u, w: f(u, .03 + .97 * w), 24, 57)
    return tag(coque(G, "cire", "ourle", tuple(c + (0, 0, 2)), .6, .9, .26, .16, 0, 56, 24, False, (0, 0, 0, 1), True, doublure="doub", fil=(.8, .3), angle=22), "head"), f


def champion12():
    reset()
    rig("Manny")
    mats3(cire=((.034, .044, .052), dict(rough=.30, edge=2.0, scale=.05, ao=8, bump=.12, cavity=.95, lo=.45, hi=2.3)), ourle=CUIR_((.120, .125, .085)), doub=S_((.085, .112, .088)), tricot=S_((.150, .195, .205)), toile=S_((.110, .118, .098)), botte=((.092, .074, .050), dict(rough=.38, edge=1.8, scale=.06, ao=7, bump=.15, cavity=.95)), cuirb=CUIR_((.110, .062, .034)), algue=S_((.075, .150, .048)), laiton=LAITON_((.300, .230, .090)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("cire", "vagues", 9.0, (.185, .215, .200), (22.0, 50.0), .0, .55, 12.0)      # le sel a laisse ses marees au bas du manteau
    M["crin"].diffuse_color = (.10, .18, .08, 1)
    bd.PLANS.clear()
    bd.PLANS.update(cire=6.5, toile=6.0, botte=5.5, cuirb=4.5)
    g = np.random.default_rng(12)
    o = []
    k = Chair(o, "homme", {"chest": 1.04, "clav": .98, "spine": 1.03, "neck": 1.04, "upper": 1.03, "fore": 1.06, "mi": 1.0, "thigh": 1.0, "shin": 1.0}, poing=True)
    v, T = tete4(k, TEINT, dict(menton=(0, -.20, -.30), arcade=(0, -.55, -.25), racine=(0, -.20, 0), nez=(0, -.70, -.35), base_nez=(0, -.35, -.10), aile=(.30, -.05, 0), pommette=(.25, -.25, .05), joue=(-.55, .60, -.10), bouche=(.05, .05, -.05), front=(0, -.15, 0)), 14000, 1.05,
                 iris=(.090, .620, .240), iris_g=(.640, .690, .650), sourcil=VASE * 1.2, levres=(.190, .230, .200), fard=(.075, .135, .110), barbe=.55, poil=tuple(VASE * 1.3), brillant=-1, fronce=.42, epais=1.7, regard=(.0, -.05),
                 marques=[([(-5.3, -2.0), (-3.4, -2.75), (-1.7, -2.3)], [.03, .16, .03], (.120, .190, .155), .65, True), ([(2.3, 5.2), (3.6, 2.0), (4.1, -2.6), (3.6, -4.6)], [.02, .11, .13, .02], (.520, .600, .500), .85, False),
                          ([(-6.0, 2.0), (-5.0, .4), (-5.4, -1.6), (-4.4, -3.6)], [.02, .05, .05, .02], (.090, .230, .150), .7, False), ([(5.6, .5), (4.9, -1.4), (5.3, -3.2)], [.02, .05, .02], (.090, .230, .150), .7, False)])
    log("tete")
    # Barbe de varech
    cap = v.nu - .1
    menton = lambda x, y, z: sur_crane(v, cap, [(x, y - 1.7, z - 2.6), (x, y - 1.75, z - 2.7)], -.1, .1, n=2)[0]
    for i in range(46):
        a = (g.uniform(-1, 1) if i > 22 else (i - 11) / 11.5) * 1.32
        r_ = 0 if i <= 22 else 1
        p = menton(math.sin(a) * 6.3, -3.6 - 4.6 * math.cos(a), -9.6 + 3.2 * (1 - math.cos(a)) + 1.6 * r_)
        l = (19 - 8.5 * abs(math.sin(a)) ** 1.6) * g.uniform(.72, 1.12)
        q = np.linspace(0, 1, 11)
        X = np.stack([p[0] * (1 + .16 * q) + 1.1 * np.sin(q * 5.5 + g.uniform(0, 6)) * q, p[1] - 3.6 * math.cos(a) * np.sin(np.clip(q * 1.5, 0, 1) * PI / 2) - 1.8 * q * math.cos(a) - .8 * r_ * np.sin(q * PI), p[2] - l * q + .8 * np.sin(q * PI)], 1)
        c = mele(VASE * 1.6, GOEMON, g.uniform(0, 1)) * g.uniform(.8, 1.3)
        T.append(tag(meche4(X, g.uniform(1.0, 1.9), c, mele(GOEMON * 1.4, OLIVE, g.uniform(.1, .9)), 11, (.55, 1, .75, 1.05, .75, .8, .04), dehors=(math.sin(a), -1, .1), ep=.38, vrille=g.uniform(-.7, .7)), "head"))
    for x, l, w in ((-3.6, 21, 1.9), (.6, 25, 2.2), (3.9, 18, 1.8)):                 # grandes laminaires a flotteurs
        p = menton(x, -7.4, -9.0)
        q = np.linspace(0, 1, 14)
        X = np.stack([p[0] + (x * .12 + .3) * q * 3 + 1.0 * np.sin(q * 6 + x), p[1] - 4.8 * np.sin(np.clip(q * 1.6, 0, 1) * PI / 2) - 1.6 * q, p[2] - l * q], 1)
        T.append(tag(meche4(X, w, GOEMON * 1.2, OLIVE * .9, 14, (.4, 1, .7, 1.1, .75, 1.05, .7, .9, .05), dehors=(0, -1, 0), ep=.26), "head"))
        for t in (4, 7, 10):
            T.append(tag(net(H.blob(tuple(X[t] + (.9 * (-1) ** t, -.7, 0)), (.85, .85, 1.15), "bulbe", sub=2), 24), "head"))
    for s in (1, -1):
        for i in range(5):                                                      # moustache
            p = menton(s * (.5 + .35 * i), -8.4, -4.9 - .12 * i)
            X = [p, p + (s * 1.7, -.7, -.7), p + (s * (3.2 + .3 * i), .1, -2.6 - .5 * i), p + (s * (3.9 + .5 * i), .3, -6.0 - 1.3 * i)]
            T.append(tag(meche4(X, 1.05, VASE * 2.0, GOEMON * 1.5, 9, (.5, 1, .9, .6, .03), dehors=(s * .3, -1, 0), ep=.5), "head"))
        for i in range(3):                                                      # sourcils broussailleux
            p = menton(s * (1.7 + 1.5 * i), -7.4, 2.5 + .35 * i - .2 * i * i)
            T.append(tag(meche4([p + (0, .1, 0), p + (s * .9, -.7, .5), p + (s * 2.3, -.5, .2 - .5 * i)], .62, VASE * 1.6, GOEMON * 1.2, 6, (.6, 1, .8, .04), dehors=(0, -1, 0), ep=.6), "head"))
    for i in range(26):                                                         # cheveux trempes sous le chapeau
        a = 1.02 + (TAU - 2.04) * i / 25
        d = A3(math.sin(a), -math.cos(a), 0)
        p = E0 + (0, 1.8, 3.0) + d * (8.6, 10.4, 0) * 1.0
        l = g.uniform(13, 18)                                                   # les pointes restent dans le col
        X = [p, p + d * 1.2 + (0, 0, -l * .35), p + d * 1.0 + (g.normal(0, .4), 0, -l * .7), p + d * g.uniform(-.8, .4) + (g.normal(0, .5), 0, -l)]
        T.append(tag(meche4(X, g.uniform(1.2, 1.9), VASE * g.uniform(.9, 1.7), GOEMON * g.uniform(.6, 1.2), 9, (.7, 1, .95, .6, .04), dehors=d, ep=.45, vrille=g.uniform(-.4, .4)), "hair"))
    for x, l, dx in ((-4.6, 9.5, -1.0), (-3.2, 6.0, .4), (3.9, 10.5, 1.1), (2.3, 5.0, -.5)):       # meches collees au front
        a_, b_ = menton(x, -7.2, 7.4), menton(x + dx * .6, -7.6, 7.4 - l * .55)
        c_ = menton(x + dx * 1.5, -7.0, 7.4 - l)
        T.append(tag(meche4([a_ + (0, -.35, .8), b_ + (0, -.45, 0), c_ + (0, -.30, 0)], .62, VASE * 1.2, GOEMON * 1.1, 9, (.7, 1, .9, .6, .04), dehors=(0, -1, 0), ep=.40), "head"))
    ch_, fch = suroit(v)
    T.append(ch_)
    P = np.array([[float(x) for x in fch(np.array(t), np.array(.50))] for t in np.linspace(0, 1, 60)])
    P = P + unit(P - (E0 + A3(0, 1.8, 0))) * .7
    T += tags(corde(P, .85, "chanvre", n=60, brins=2), "head")
    for u, w, r in ((.18, .44, 1.2), (.205, .50, .9), (.16, .52, .8), (.22, .40, .8), (.235, .47, 1.0)):
        p = np.array([float(x) for x in fch(np.array(u), np.array(w))])
        T += tags(bernacle(p, p - (E0 + A3(0, 1.8, 2)), r, g, r > 1.1), "head")
    for u, l in ((.40, 13), (.46, 18), (.55, 15), (.62, 11)):                       # varech accroche a la nuque
        p = np.array([float(x) for x in fch(np.array(u), np.array(.97))])
        T.append(goemon(p + (0, -1.0, .3), (0, .10, -1), l, g, 1.5, GOEMON, 9, "head"))
    log("chapeau")
    tv, D = k.vt, k.T
    # Chandail de laine, col roule
    a = np.linspace(-1.25, 1.25, 72)[None]
    z = np.linspace(151, 99, 16)[:, None]
    G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), a, (z - 70) / 90, .9, 34, .9)
    G = G + unit(G * (1, 1, 0) + (0, 1.2, 0)) * (.40 * np.abs(np.sin(a * 13)) + .16 * np.sin(z * 1.9 + 3 * np.sign(np.sin(a * 13))))[..., None]
    o.append(tag(coque(G, "tricot", None, (0, 0, 125), .5, .4, .1, .1, 0, 71, 15, False, (0, 0, 0, 0), angle=28), "auto"))
    o += echarpe(((151.4, 10.0, 2.7, 1.2), (155.4, 9.0, 2.0, .8)), "tricot", 9)
    # Long cire dechire
    trou = dechire(30, 12, (0, 13), 5)
    tl = lambda z: .30 + .30 * np.clip((z - 128) / 20, 0, 1) + .34 * np.clip((96 - z) / 60, 0, 1)
    tr = lambda z: -(.42 + .24 * np.clip((z - 128) / 20, 0, 1) + .30 * np.clip((96 - z) / 60, 0, 1))
    q, G = manteau(D, tv, 150.5, 26.0, tr, tl, "cire", "ourle", "doub", 1.9, (8, 17), 7, 2.3, trou, seed=4, bord=1.0, nu=84, nv=30, wave=.5)
    o.append(q)
    for z_ in (141, 131, 121, 111):                                               # gros boutons de laiton terni et leurs brandebourgs
        p = tv.onto(D, [(6.6 - .02 * (150 - z_), 0, z_)], (0, -1, 0), 3.2)[0]
        o += tags(cabochon(tuple(p), 1.5, 1.5, "laiton", "ourle", (.25, -1, 0), .6, 9, .35), "auto")
    # Pelerine
    dp = dechire(24, 8, (0, 4.5), 3)

    def fp(u, w):
        x, y, z = pelerine(u, w)
        return x, y, z + dp(u) * np.clip(w, 0, 1) ** 6
    o.append(tag(coque(grille(fp, 20, 80), "cire", "ourle", (0, 1, 118), .7, 1.0, .28, .18, 0, 66, 16, False, (0, 1, 1, 1), True, doublure="doub", fil=(.8, .35), angle=24), "poncho"))
    o.append(tag(col_montant(150.5, 160.5, 11.6, 13.8, "cire", "ourle", .8, .95, bord=.8, ep=.7, doublure="doub"), "neck"))
    p = A3(0, -9.6, 152.0)
    o += tags(chaine_([p + (-6.0, .6, 0), p + (0, -1.4, -2.2), p + (6.0, .6, 0)], 1.25, "laiton", .7, 4, 9), "neck")
    # Croute de coquillages sur l'epaule droite
    for u, w, r in ((.775, .40, (10.0, 9.2, 6.0)), (.815, .58, (7.8, 7.2, 5.2)), (.735, .60, (7.8, 6.8, 5.0)), (.79, .78, (6.2, 5.8, 3.8)), (.70, .38, (6.0, 6.0, 3.8))):
        p, n = sur_pelerine(u, w, -.6)
        b = H.blob((0, 0, 0), r, "vase", sub=3)
        o.append(tag(tailler(oriente(b, p, n), 3.2, .9), "pad_r"))
    r = np.random.default_rng(31)
    pris = []
    for i in range(400):
        u, w = r.uniform(.66, .88), r.uniform(.22, .95)
        e = ((u - .775) / .10) ** 2 + ((w - .52) / .36) ** 2
        if e > r.uniform(.4, 1.25):
            continue
        t = r.uniform(.95, 2.3) * (1.15 - .4 * e)
        p, n = sur_pelerine(u, w, 0)
        b = max(0, 5.4 * (1 - e * .95))
        p = p + n * b
        if any(np.linalg.norm(p - q) < (t + s) * .92 for q, s in pris):
            continue
        pris.append((p, t))
        if len(pris) > 46:
            break
        n = unit(n + (p - sur_pelerine(.775, .50, -3)[0]) * .05)
        o += tags(moule(p, n, t * 2.7, r) if i % 4 == 1 else bernacle(p, n, t, r, i % 7 == 0), "pad_r")
    for u, w, l in ((.70, .80, 15), (.755, .92, 20), (.80, .95, 14), (.83, .88, 18), (.73, .72, 11)):
        p, n = sur_pelerine(u, w, 1.0)
        o.append(goemon(p, (n[0] * .15, n[1] * .15, -1), l, r, 1.7, GOEMON, 10, "upperarm_r"))
    # Filet de peche jete sur l'epaule gauche et le dos
    P_ = lambda u, w: sur_pelerine(u, w, 1.0)[0]
    for s in (1, -1):
        for i in range(13):
            c = -.34 + i * .115
            X = [P_(.10 + .42 * t, w) for t in np.linspace(0, 1, 12) for w in [(.62 + s * (t - .5) * .75 + (c - .34))] if .30 < w < 1.0]
            if len(X) > 2:
                o.append(tag(net(tube(np.array(X), [.26] * len(X), 4, M["chanvre"]), 26), "poncho"))
    X = [P_(.10 + .42 * t, .99) for t in np.linspace(0, 1, 26)]
    o += tags(corde(X, .62, "chanvre", n=44, brins=2), "poncho")
    for t in (.04, .30, .56, .84):
        o.append(tag(net(H.blob(tuple(P_(.10 + .42 * t, .99) + (0, 0, -1.4)), (1.7, 1.7, 1.5), "bois", sub=2), 22), "poncho"))
    # Collier d'oboles : le prix du passage
    X = spline(np.array([(-17.5, -8.5, 97), (-16.5, -13.0, 90.5), (-12.5, -17.0, 86.0), (-8.0, -18.6, 88.5), (-5.0, -17.4, 96)]), 40)
    o.append(tag(net(tube(X, .34, 5, M["chanvre"]), 24), "pelvis"))
    for i in range(9):
        p = X[2 + i * 4] + (0, -.5, -1.5)
        q = tour([(.55, -.22), (1.65, -.22), (1.75, 0), (1.65, .22), (.55, .22)], "laiton", "y", tuple(p), 11, (1, 1), 18)
        o.append(tag(q, "pelvis"))
    # Manches de cire, revers, mains nues
    k.membre(fourreau(k.c + (k.b - k.c) * .20, k.a, (0, .95), ([0, .10, .32, .50, .72, 1], [7.4, 7.7, 7.6, 7.6, 7.4, 6.6]), "cire", None, 5, .7, 28, 46, fronce=((.38, .12, 30, .9), (.16, .08, 40, .7)), seed=5, nv=24), "auto")
    k.membre(fourreau(k.c, k.b, (.16, .40), ([.16, .26, .40], [8.6, 8.9, 8.2]), "doub", "ourle", 3, .35, 12, 40, .7, .8, (1, 1), dos=True, seed=8, nv=8), "lowerarm_l", "l")
    k.membre(fourreau(k.c, k.b, (.14, .34), ([.14, .24, .34], [8.4, 8.6, 8.0]), "ourle", None, 3, .35, 10, 40, .7, .8, (0, 0), dos=True, seed=8, nv=7), "lowerarm_l", "r")
    o.append(main_(k, 1, "chair", TEINT, 0, .7))
    o.append(main_(k, -1, "chair", TEINT, 0, .6))
    d_, f_, l_ = repere(k.b, k.c)                                                  # la chaine fait trois tours de l'avant-bras droit
    q = np.linspace(0, 1, 60)
    a = q * TAU * 3.1
    X = (k.c + np.outer(.30 + .56 * q, k.b - k.c)) + (np.outer(np.cos(a), f_) + np.outer(np.sin(a), l_)) * 9.0
    for b in chaine_(X, 2.5, "rouille2", .72, 4, 9):
        k.membre(b, "lowerarm_l", "r")
    for t in (.30, .62):                                                          # cordages au bras gauche
        q = np.linspace(0, 1, 40)
        a = q * TAU * 3
        X = (k.c + np.outer(t + .10 * q, k.b - k.c)) + (np.outer(np.cos(a), f_) + np.outer(np.sin(a), l_)) * (9.4 if t < .4 else 8.6)
        for b in corde(X, .72, "chanvre", n=54, brins=2):
            k.membre(b, "lowerarm_l", "l")
    # Ceinture de cordage, noeud, crochet
    for i, (z_, tl_) in enumerate(((102.5, .8), (99.4, -.6), (96.4, .9))):
        a = np.linspace(0, TAU, 60)[None]
        G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), a, (np.array([[z_], [z_ + .1]]) + tl_ * np.cos(a) - 70) / 90, 4.0, 34, .9)[0]
        G[-1] = G[0]
        o += tags(corde(G, 1.35, "chanvre", n=84, brins=2), "pelvis")
    p = tv.onto(D, [(-4.5, 0, 99)], (0, -1, 0), 5.6)[0]
    o.append(tag(tailler(H.blob(tuple(p), (3.2, 2.4, 3.6), "chanvre", sub=3), 1.6, .8), "pelvis"))
    for x, l in ((-6.2, 26), (-3.2, 19)):
        X = [p, p + (x + 4.5, -2.0, -5), p + ((x + 4.5) * 1.6, -3.4, -l * .6), p + ((x + 4.5) * 1.9, -4.8, -l)]
        o += tags(corde(X, 1.05, "chanvre", n=26, brins=2), "skirt", .12)
        o.append(tag(net(H.blob(tuple(A3(*X[-1]) + (0, 0, -1)), (1.6, 1.6, 2.0), "chanvre", sub=2), 20), "skirt", .15))
    # Lanterne a la hanche gauche
    c = A3(28.0, -9.5, 74.0)
    o += tags(lanterne(c, 1.18), "pelvis")
    o += tags([net(tube([(15.0, -9.5, 99), (22.0, -10.5, 102), (27.6, -10.0, 101.5), (28.6, -9.6, 98.4), (27.2, -9.5, 96.6)], [1.2, 1.1, 1.0, .9, .4], 6, M["rouille2"]), 20)], "pelvis")
    # Bottes cuissardes
    k.membre(fourreau(k.g + (0, 0, 12), k.h + (.4, 0, 0), (0, 1), ([0, .3, 1], [8.4, 9.4, 10.2]), "toile", None, 4, .6, 16, 40, seed=3, nv=12))
    F = chausse(k, "botte", "sombre", 47, pointe_=1.04)
    k.membre(fourreau(k.p, k.g, (.14, 1.04), ([.14, .25, .5, .8, 1.04], [6.7, 6.4, 7.6, 8.0, 8.0]), "botte", None, 3, .5, 24, 42, .6, .5, (0, 0), fronce=((.24, .08, 60, .9), (.90, .08, 40, .8)), seed=12, nv=22), "calf_l")
    k.membre(fourreau(k.g, k.h, (-.04, .50), ([-.04, .15, .50], [8.0, 8.6, 10.4]), "botte", None, 3, .5, 18, 44, .6, .5, (0, 0), fronce=((.06, .10, 44, .9),), seed=6, nv=14), "thigh_l")
    k.membre(fourreau(k.g, k.h, (.30, .58), ([.30, .42, .58], [11.6, 11.8, 10.6]), "doub", "ourle", 4, .6, 14, 46, .8, .9, (1, 0), dos=True, seed=7, nv=10), "thigh_l")
    k.membre(tailler(plaque(k.vj, F, .1, 1.3, np.maximum(k.vj.Z - 2.6, .02 - k.vj.Z), "sombre", 1400, .3), 3.0, .6), "foot_l")
    k.membre(tailler(plaque(k.vj, F, .1, .9, np.maximum(k.vj.Y + 12.0 + .30 * k.vj.Z, 1.2 - k.vj.Z), "rouille2", 1100, .3), 3.0, .8), "foot_l")
    for t in (.20, .60):
        r_ = 7.2 if t < .4 else 8.6
        k.membre(fourreau(k.p, k.g, (t - .035, t + .035), ([0, 1], [r_, r_]), "cuirb", None, 0, 0, 4, 32, .7, .3, (0, 0), nv=3), "calf_l")
        for b in boucle4(k.p + (k.g - k.p) * t + (.3, -r_ - .9, 0), (0, -1, 0), (1, 0, 0), 2.2, 2.4, "laiton", .4):
            k.membre(b, "calf_l")
    for i in range(16):                                                           # le sel a gagne la botte gauche
        a, t = r.uniform(-1.7, 1.0), r.uniform(.25, .80)
        r_ = float(np.interp(t, [.14, .25, .5, .8], [6.7, 6.4, 7.6, 8.0])) + .4
        n = A3(math.sin(a), -math.cos(a), 0)
        for b in bernacle(k.p + (k.g - k.p) * t + n * r_, n, r.uniform(.6, 1.25), r, i % 6 == 0):
            k.membre(b, "calf_l", "l")
    o += [to_hand(q, -1) for q in ancre()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
