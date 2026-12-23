"""Jinpa, le Moine aux Cent Pas : pelerin de Tsering, robe safran et bordeaux, chapelet geant, bandeau peint, hotte et drapeaux, baton a anneaux (CHAMPIONS_60.md, 63).

Lancer : pool.ps1 'h_jinpa:croquis63' | 'h_jinpa:champion63' | 'h_jinpa:arme63'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from h_hagen import *

brancher(sys.modules[__name__])

SQUELETTE = "Manny"
TEINT = (.520, .315, .195)
POIL, POILC = A3(.050, .040, .038), A3(.300, .260, .230)
DRAPEAUX = ("d_bleu", "d_blanc", "d_rouge", "d_vert", "d_jaune")


def image_mandala(res=1024):
    """Oeil ouvert dans un soleil a seize rayons : peint sur le bandeau et la toile de la hotte."""
    y, x = np.meshgrid((np.arange(res) + .5) / res * 2 - 1, (np.arange(res) + .5) / res * 2 - 1, indexing="ij")
    aa = 5 / res
    pl = lambda d: np.clip(.5 - d / aa, 0, 1)
    r, a = np.hypot(x, y), np.arctan2(y, x)
    am = .30 * np.clip(1 - (np.abs(x) / .56) ** 1.7, 0, 1)
    A = pl(np.abs(np.abs(y) - am) - .032) * (np.abs(x) < .60)
    A = np.maximum(A, pl(np.abs(r - .185) - .030))
    A = np.maximum(A, pl(r - .085))
    b = (a * 16 / TAU + 40) % 1 - .5
    A = np.maximum(A, pl(np.maximum(np.abs(b) - .26 * np.clip((.93 - r) / .22, 0, 1), np.maximum(.70 - r, r - .93)) * .5))
    A = np.maximum(A, pl(np.abs(r - .655) - .016))
    g = np.random.default_rng(5)
    n = sum(np.sin(x * p + y * q + c) for p, q, c in g.uniform(-40, 40, (18, 3)))
    image_motif("oeil", A * sstep(1.7, 1.1, n / n.std()))


def matieres_():
    matieres()
    acier_("fer_h", (.074, .066, .070), rough=.42, lo=.50, hi=2.1, edge=2.2, bump=.12, scale=.06)
    acier_("bronze", (.430, .215, .050), rough=.34, lo=.50, hi=1.75, edge=2.0, scale=.06, ao=6, bump=.06)
    braise_("safr", (1.0, .30, .030))
    braise_("safr2", (1.0, .68, .24))
    mk("perle", (.185, .048, .020), .38, lo=.38, hi=1.6, edge=1.7, scale=.10, ao=7, bump=.10, streak=(1, .12, 1), genre=None)
    mk("perle2", (.330, .125, .040), .42, lo=.42, hi=1.6, edge=1.7, scale=.10, ao=7, bump=.10, streak=(1, .12, 1), genre=None)
    for n, c in (("safr", (1, .42, .10, 1)), ("safr2", (1, .75, .35, 1)), ("bronze", (.50, .32, .15, 1))):
        M[n].diffuse_color = c


def cloche(c, s=1.0, mat="bronze", d=(0, 0, -1)):
    """Clochette de priere ouverte, battant et ruban."""
    c, d = A3(*c), unit(d)
    P = [(.30, 0), (.9, .3), (1.25, 1.1), (1.45, 2.4), (1.95, 3.4), (2.15, 3.9), (1.85, 3.9), (1.2, 2.6)]
    u = unit(np.cross(d, (.1, 1, .2)))
    w = np.cross(d, u)
    a = np.linspace(0, TAU, 13)[:-1]
    G = np.array([[c + d * z * s + (u * math.cos(t) + w * math.sin(t)) * r * s for t in a] for r, z in P])
    q = coque(G, mat, None, tuple(c + d * 2 * s), .12, .2, .1, .1, 0, 12, 8, True, (0, 0, 0, 0), angle=26)
    return [q, net(tube([c + d * 2.2 * s, c + d * 4.4 * s, c + d * 5.0 * s], [.16 * s, .22 * s, .55 * s], 6, M["safr"]), 20), net(tube([c - d * .7 * s, c + d * .2 * s], [.35 * s, .42 * s], 6, M[mat]), 24)]


def baton():
    """Baton de pelerin ferre : volute de bronze, soleil a l'oeil, six anneaux, embout en pointe de pas."""
    L = [poutre([(0, .3, -66), (0, -.5, -35), (0, .4, 5), (0, -.2, 45), (0, 0, 70)], [2.2, 1.95, 1.9, 1.95, 2.2], [2.25, 2.0, 1.95, 2.0, 2.25], "bois", (1, 0, 0), 2.5, 10, 26, 20)]
    poignee(L, -13, 14, 2.0, "bordeaux" if "bordeaux" in M else "cuir", "bronze", 1.6, .95)
    bagues(L, [(-15, 1.5, 3.2), (16, 1.5, 3.2), (36, 1.2, 2.9), (54, 1.6, 3.2), (-40, 1.4, 3.0)], "bronze", seg=8)
    for s in (1, -1):                                                              # sutras graves dans le fer, entre deux bagues
        L.append(net(tube([(s * 2.35, 0, 38.5), (s * 2.5, 0, 45), (s * 2.35, 0, 51.5)], [.1, .75, .1], 6, M["safr"]), 22))
    n0 = len(L)
    # Embout ferre a quatre ailettes : il frappe le sol
    L.append(tailler(net(lathe([(1.7, -78), (2.7, -79), (3.0, -84), (3.7, -90), (3.4, -95), (1.6, -98), (.05, -103)][::-1], 8, M["fer_h"], "talon"), 18), 2.4, .6, 14))
    for i in range(4):
        a = i * TAU / 4
        d = A3(math.cos(a), math.sin(a), 0)
        L.append(net(pointe([d * 2.6 + (0, 0, -82), d * 4.6 + (0, 0, -90), d * 3.0 + (0, 0, -99)], 1.0, .05, "fer_h", 7, 5, None, [.6, 1, .04]), 14))
    L.append(net(tube([(0, 0, -87.4), (0, 0, -86.2)], [3.75, 3.75], 10, M["safr"]), 18))
    for q in L[n0:]:
        setV(q, (getV(q) - (0, 0, -78)) * 1.22 + (0, 0, -57))
    n0 = len(L)
    bagues(L, [(90, 1.9, 3.1)], "bronze", seg=8)
    # Tete : grande boucle de bronze en goutte, soleil suspendu au milieu
    C = [(0, 0, 91), (0, 5.5, 97), (0, 13.0, 107), (0, 14.0, 119), (0, 7.5, 129), (0, 0, 134.5)]
    w = [(0, 2.6), (.5, 3.5), (.85, 2.6), (1, 1.5)]
    demi = tranche(C, w, [(0, 1.5), (.5, 2.0), (1, 1.2)], [(0, 1.5), (.5, 1.35), (1, 1.0)], [(-1, .25, "bronze"), (-.50, 1, "fer_h"), (-.24, .85, "safr"), (.24, .85, "fer_h"), (.42, 1.05, "bronze"), (.7, .9, "bronze"), (1, .25, None)], 36, nrm=(1, 0, 0), angle=16)
    L += demi + miroir(demi, 1)
    L.append(net(pointe([(0, 0, 133), (0, .5, 141), (0, 0, 149)], 2.3, .05, "bronze", 9, 6, None, [1, 1.05, .6, .03]), 14))
    for s in (1, -1):                                                              # petites cornes de nuage au bas de la boucle
        L.append(net(pointe([(0, s * 4.5, 94), (0, s * 10.5, 94.5), (0, s * 14.5, 99.5), (0, s * 12.5, 103)], 1.5, .05, "bronze", 9, 6, None, [1, .9, .7, .03]), 16))
    c = A3(0, 0, 113)
    a = np.linspace(0, TAU, 33)
    L.append(net(tube(c + np.stack([0 * a, np.cos(a) * 6.4, np.sin(a) * 6.4], 1), [.85] * 33, 7, M["bronze"]), 22))
    for i in range(12):
        t = i * TAU / 12
        d = A3(0, math.cos(t), math.sin(t))
        L.append(net(pointe([c + d * 6.8, c + d * (9.4 if i % 2 else 8.0)], .75, .05, "bronze", 4, 5), 14))
    for s in (1, -1):
        L += [net(q, 22) for q in cabochon(tuple(c + (s * .2, 0, 0)), 4.0, 4.0, "safr2", "bronze", (s, 0, 0), 1.5, 14, .7)]
        for i in range(2):                                                          # paupieres de l'oeil
            q = np.linspace(-1, 1, 9)
            L.append(net(tube([c + (s * (1.0 + .9 * (1 - x * x)), x * 5.4, (1 - 2 * i) * 2.9 * (1 - x * x)) for x in q], np.interp(np.abs(q), [0, 1], [.55, .15]), 5, M["fer_h"]), 20))
    for z in (100.5, 126.0):                                                       # tirants du soleil
        L.append(net(tube([(0, 0, z - 2), (0, 0, z)], [.6, .6], 6, M["bronze"]), 20))
    L.append(net(tube([(0, 0, 92), (0, 0, 106)], [1.0, .7], 7, M["bronze"]), 20))
    L.append(net(tube([(0, 0, 119.5), (0, 0, 133)], [.7, 1.0], 7, M["bronze"]), 20))
    for s in (1, -1):                                                              # six anneaux enfiles
        for i, (y, z, t_) in enumerate(((11.0, 102.0, .45), (14.2, 110.5, .15), (14.0, 120.5, -.15))):
            o_ = A3(0, s * (y + 2.0), z - 4.2 + i * .3)
            L.append(anneau_(o_, unit(A3(.55, .5 * s, 0)), (0, s * .25, 1), 5.4 - .4 * i, .78, "bronze" if i != 1 else "fer_h", 21, 6))
    ruban_(L, (0, -2.0, 90), 30, 1.7, "bordeaux" if "bordeaux" in M else "cuir", None, 2, (.2, -.55, -.85))
    ruban_(L, (0, 2.0, 90), 24, 1.5, "safran" if "safran" in M else "cuir", None, 5, (-.2, .45, -.9))
    L += cloche((0, -7.0, 91.5), 1.15)
    for q in L[n0:]:
        setV(q, (getV(q) - (0, 0, 89)) * 1.18 + (0, 0, 67))
    return L


arme_seule = baton


def barbe_(v):
    """Barbe fine : moustache a deux brins, bouc etroit serre d'une perle."""
    T, r = [], np.random.default_rng(63)
    for s in (1, -1):
        for i in range(4):
            x = .45 + .55 * i
            T.append(tag(meche4([E0 + (s * x * .6, -9.0, -5.2), E0 + (s * (x + 1.1), -9.0, -6.0), E0 + (s * (x * .6 + 2.4), -8.4, -8.2), E0 + (s * (x * .4 + 2.7), -8.4, -10.8 - 1.0 * i)], .46, POIL * r.uniform(.8, 1.6), POILC, 9, (.5, 1, .9, .55, .03), dehors=(s * .3, -1, .2), ep=.55), "head"))
    for i in range(9):
        a = -1 + 2 * i / 8
        p = E0 + A3(a * 2.3, -8.6 + 1.2 * a * a, -9.0 - .5 * abs(a))
        T.append(tag(meche4([p, p + (a * .1, -.9, -2.2), E0 + (a * .7, -9.9, -14.5), E0 + (a * .5, -10.2, -16.6)], .62 * r.uniform(.85, 1.15), POIL * r.uniform(.8, 1.5), POILC * r.uniform(.6, 1), 8, (.7, 1, .9, .6, .35), dehors=(a * .5, -1, 0), ep=.55), "head"))
    c = E0 + A3(0, -10.1, -16.0)
    T.append(tag(net(H.blob(tuple(c), (1.25, 1.25, 1.1), "safr", sub=2), 24), "head"))
    for i in range(6):
        d = A3(math.cos(i * TAU / 6), math.sin(i * TAU / 6), 0)
        T.append(tag(meche4([c + d * .5 + (0, 0, -.5), c + d * .9 + (0, -.3, -3.0), c + d * .2 + (0, -.4, -7.5 - (i % 3))], .72, POIL * 1.3, POILC, 7, (.7, 1, .8, .5, .03), dehors=tuple(d)), "head"))
    return T


def bandeau(v):
    """Bandeau de lin noue derriere la tete, l'oeil peint au milieu ; deux longs pans."""
    L = []
    c = E0 + A3(0, 1.7, 0)
    a = np.linspace(-PI, PI, 57)[:-1][None]
    k = np.linspace(1, -1, 7)[:, None]
    X = np.stack([np.sin(a) * 9.0 + 0 * k, -np.cos(a) * 10.35 + 0 * k, 0 * a + 0 * k + .35 + 2.45 * k * (1 - .28 * (np.abs(a) / PI) ** 2) + 1.6 * (np.abs(a) / PI) ** 2], 2)
    # epouse le visage : on serre jusqu'a la peau
    P = X.reshape(-1, 3)
    d = unit(P * (1, 1, 0))
    t = np.linspace(14, 4, 90)
    D = v.nu
    G = (E0 + A3(0, 1.7, 0) + P * (0, 0, 1))[:, None] + d[:, None] * t[None, :, None]
    W = v.at(D, G.reshape(-1, 3)).reshape(len(P), -1) - .45
    i = np.argmax(W < 0, 1)
    R = np.where((W < 0).any(1), t[i], 8.6).reshape(X.shape[:2])
    R = np.maximum(R, R.max(0, keepdims=True) - .9)                                 # tendu : ne descend pas dans les orbites
    for _ in range(3):
        R = (np.roll(R, 1, 1) + 2 * R + np.roll(R, -1, 1)) / 4
    R = R + .10 * np.sin(k * 7 + a * 3)
    G = c + np.stack([d[:, 0].reshape(R.shape) * R, d[:, 1].reshape(R.shape) * R, X[..., 2]], 2)
    q = coque(G, "bandl", "bordeaux", tuple(c), .45, .55, .2, .12, 0, 56, 6, True, (1, 1, 0, 0), True, angle=30)
    L.append(tag(q, "head"))
    f = G[3, 28] + (0, -.75, 0)                                                      # l'oeil : tresse d'or et prunelle de safran
    u = np.linspace(-1, 1, 11)
    for s in (1, -1):
        L.append(tag(net(tube([f + (x * 3.4, .95 * x * x, s * 1.45 * (1 - x * x)) for x in u], np.interp(np.abs(u), [0, 1], [.26, .06]), 5, M["bronze"]), 20), "head"))
    L += tags([net(q, 22) for q in cabochon(tuple(f + (0, -.05, 0)), .85, .85, "safr2", "bronze", (0, -1, 0), .4, 10, .3)], "head")
    for i in range(5):
        x = (i - 2) * 1.15
        L.append(tag(net(tube([f + (x, .10 + .06 * x * x, 1.75 - .10 * x * x), f + (x * 1.25, .2 + .08 * x * x, 2.45 - .16 * x * x)], [.16, .03], 4, M["bronze"]), 0), "head"))
    n0 = c + A3(0, 9.6, 1.6)
    L.append(tag(tailler(H.blob(tuple(n0), (2.0, 1.6, 1.7), "bandl", sub=3), 1.8, .7), "head"))
    for s, l in ((1, 30), (-1, 23)):
        P = [n0 + (s * .4, .4, -.4), n0 + (s * 2.2, 3.4, -4.5), n0 + (s * 3.4, 5.2, -l * .5), n0 + (s * 5.2, 8.0, -l)]
        L.append(ruban(P, 1.9, "bandl", None, (1, 0, 0), "hair", .7, .4, .4, 24, [.55, .9, 1, 1.05], vrille=.5 * s, dehors=(0, 0, 160)))
        e = P[-1]
        L.append(tag(net(tube([e + (-1.9, 0, 1.2), e + (1.9, 0, 1.2)], [.5, .5], 5, M["safr"]), 0), "hair"))
    return L


def champion63():
    reset()
    rig("Manny")
    mats3(safran=S_((.640, .215, .022)), bordeaux=S_((.150, .018, .034)), ecru=S_((.430, .350, .250)), bandl=S_((.560, .480, .350)), cuirh=CUIR_((.130, .062, .034)), laine=S_((.300, .120, .060)), bande=S_((.460, .375, .265)),
          d_bleu=S_((.060, .200, .400)), d_blanc=S_((.560, .520, .450)), d_rouge=S_((.460, .050, .040)), d_vert=S_((.080, .270, .130)), d_jaune=S_((.640, .400, .060)), corde_=S_((.330, .235, .130)))
    matieres_()
    taches()
    image_mandala()
    entailles()
    brode("safran", "taches", 30.0, (.50, .42, .46), None, .0, .8, ton=True)
    brode("bordeaux", "taches", 26.0, (.50, .45, .60), None, .0, .7, ton=True)
    brode("safran", "vagues", 7.5, (.330, .045, .035), (2.5, 9.5), .0, .85, .6)
    brode("bordeaux", "asanoha", 4.2, (.420, .150, .040), (1.8, 7.5), .3, .8, .6)
    brode("laine", "asanoha", 5.0, (.560, .330, .110), None, .0, .6)
    brode("bandl", "taches", 9.0, (.62, .55, .50), None, .0, .6, ton=True)
    for n in DRAPEAUX:
        brode(n, "entailles", 4.0, (.060, .040, .050), None, .0, .65)
    M["crin"].diffuse_color = (.12, .10, .10, 1)
    bd.PLANS.clear()
    bd.PLANS.update(safran=7.0, bordeaux=7.6, laine=4.0, ecru=4.0, fer_h=5.0)
    o = []
    k = Chair(o, "homme", {"chest": 1.13, "clav": 1.14, "spine": 1.08, "pelvis": 1.04, "neck": 1.16, "upper": 1.30, "fore": 1.24, "mi": 1.20, "hand": 1.10, "thigh": 1.08, "shin": 1.08, "foot": 1.04, "toes": 1.04})
    v, T = tete4(k, TEINT, dict(menton=(0, -.15, -.10), menton2=(.10, -.15, 0), angle=(.35, 0, 0), arcade=(.05, -.20, 0), racine=(.10, .25, 0), nez=(.10, .05, -.10), base_nez=(.10, .05, 0), aile=(.20, 0, 0), pommette=(.55, -.35, 0), joue=(-.10, .10, 0), bouche=(.05, 0, 0), front=(0, .05, .10)), 14000, 1.04,
                 iris=(.16, .10, .06), sourcil=POIL, levres=(.360, .175, .125), poil=POIL, barbe=.35, fronce=.10, epais=1.1,
                 marques=[([(-3.0, 6.6), (0, 6.25), (3.0, 6.65)], [.02, .07, .02], (.30, .16, .10), .8, False), ([(-2.6, 7.8), (0, 7.5), (2.6, 7.85)], [.02, .06, .02], (.30, .16, .10), .7, False), ([(1.8, -3.0), (2.8, -4.6), (3.2, -6.2)], [.02, .10, .02], (.28, .15, .09), .75, True),
                          ([(0, 8.8), (0, 9.4)], [.16, .16], (.72, .30, .06), .85, False), ([(-1.2, 8.9), (-1.2, 9.5)], [.13, .13], (.72, .30, .06), .85, False), ([(1.2, 8.9), (1.2, 9.5)], [.13, .13], (.72, .30, .06), .85, False)])
    crane_rase(T[0], (.235, .165, .135), .55)
    T += barbe_(v) + bandeau(v)
    for s in (1, -1):                                                             # lobes etires, anneaux de bronze
        T.append(tag(anneau_(E0 + (s * 8.2, 2.0, -4.6), (0, 1, 0), (0, 0, 1), 1.3, .34, "bronze", 13, 5), "head"))
    log("tete")
    tv, D = k.vt, k.T
    av = lambda P, e=1.6: tv.onto(D, P, (0, -1, 0), e)
    dos = lambda P, e=1.6: tv.onto(D, P, (0, 1, 0), e)
    # Peau : tout le buste, bras droit nu avec un moulin de prieres tatoue
    o.append(chairm_(k, TRONC, lambda p: (p[:, 2] > 108) & ((p[:, 0] < 9) | (p[:, 2] > 146)), TEINT, "auto", .55, nom="gorge", gonfle=.35))

    def priere(t):
        e, s_ = (.075, .045, .040), (.560, .170, .030)
        for j_ in range(5):
            z = 9.6 - j_ * 2.0
            t.trace([(-6.5, z), (-2, z - .25), (2, z - .25), (6.5, z)], [.03, .16, .16, .03], e if j_ % 2 else s_, .88, False)
            for i in range(9):
                x = -4.8 + i * 1.2
                t.trace([(x, z - .55), (x + .30, z - 1.45)], [.13, .05], e, .82, False)
                if (i + j_) % 3 == 0:
                    t.trace([(x + .45, z - .7), (x - .05, z - 1.1)], [.10, .06], e, .82, False)
    q = chairm_(k, BRAS + AVANT, lambda p: p[:, 0] < 0, TEINT, "auto", .8, nom="bras")
    o.append(tatoue(q, k.a * (-1, 1, 1), k.c * (-1, 1, 1), "priere", priere, tour=.85))
    o.append(chairm_(k, AVANT, lambda p: p[:, 0] > 0, TEINT, "auto", .6, nom="avant"))
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        o.append(chairm_(k, MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, TEINT, t, .6, nom="main"))
    # Robe de dessous bordeaux : croise bas, epaule droite degagee
    TH = np.linspace(-PI, PI, 60, endpoint=False)[None]
    bord_ = lambda th: 126 + 17.5 * np.sin(th - .10) - 4.0 * np.cos(th * 2) * (np.sin(th) < 0)      # monte a gauche, passe sous le bras droit
    W = np.linspace(0, 1, 14)[:, None]
    Z = bord_(TH) + (98 - bord_(TH)) * W
    G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), TH, (Z - 70) / 90, 1.0, 34, .9)
    d = unit(G * (1, 1, 0) + (0, 1.2, 0))
    G = G + d * (.5 + .8 * W + .55 * pli(TH * 9 + 3 * W) * (.4 + W))[..., None]
    o.append(tag(coque(G, "bordeaux", "ecru", (0, -1, 120), .6, .9, .24, .16, 0, 56, 9, True, (1, 0, 0, 0), True, angle=26), "auto"))
    # Longue robe : deux epaisseurs, fendue sur les cotes, bas use
    dc, dd_ = dechire(26, 7, (0, 2.6), 1), dechire(30, 9, (0, 3.0), 2)
    ond = lambda P: .32 * np.clip((100 - P[:, 2]) / 72, 0, 1) ** 1.4

    def robe(u, w):
        a = TAU * u
        r = np.interp(w, [0, .18, .5, 1], [16.8, 18.4, 21.6, 28.5]) + 1.7 * pli(a * 13 + .9 * np.sin(a * 2) + .5 * w) * (.25 + .75 * w)
        return np.sin(a) * r, -1.2 - np.cos(a) * r * .88, 100 - (77 - dc(u)) * w
    o.append(tag(coque(grille(robe, 13, 93)[:, :-1], "bordeaux", "ecru", (0, -1, 70), .5, .9, .2, .14, 0, 84, 11, True, (0, 1, 0, 0), True, angle=30), "skirt", ond))

    def sur(u, w):
        a = -2.05 + 3.95 * u                                                       # ouverte sur la jambe droite
        r = np.interp(w, [0, .18, .5, 1], [18.2, 20.0, 23.2, 29.5]) + 1.7 * pli(a * 9 + .8 * np.sin(a * 2) + 1.2) * (.25 + .75 * w)
        return np.sin(a) * r, -1.2 - np.cos(a) * r * .88, 101 - (55 + 11 * np.sin(np.clip((a + 1.0) / 2.6, -1, 1) * 1.4) - dd_(u)) * w
    o.append(pan(sur, "safran", "bordeaux", 15, 66, .6, 1.2, (0, -1, 70), "skirt", ond, (0, 1, 1, 1), None, (.9, .35), 60, 14))
    # Kasaya safran : drape de l'epaule gauche au flanc droit, retombe dans le dos
    bl = lambda th: 101.5 + 2.5 * np.sin(th + .1)                                   # rentre sous la ceinture
    hh = lambda th: np.where(np.sin(th) > 0, 128 + 27.0 * np.sin(np.clip(th, 0, PI)) ** .72, 128 - 15.0 * np.abs(np.sin(th)))
    Z = hh(TH) + (bl(TH) - hh(TH)) * W
    G = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 170), TH, (Z - 70) / 100, 2.0, 34, .9)
    d = unit(G * (1, 1, 0) + (0, 1.2, 0))
    fl = (Z - 110) / 30 - .75 * np.sin(TH)                                          # plis en biais, qui remontent vers l'epaule
    sr = 1 - sstep(107.5, 104.5, Z)                                                 # serre par la ceinture
    G = G + d * (.4 + (.5 + 1.1 * np.exp(-((Z - 111) / 4.5) ** 2) + 1.05 * pli(fl * 13 + 2.2 * np.sin(TH))) * sr)[..., None]
    o.append(tag(coque(G, "safran", "bordeaux", (0, -1, 118), .7, 1.2, .28, .18, 0, 64, 14, True, (1, 1, 0, 0), True, fil=(.9, .35), angle=24), "auto"))

    def epaule(u, w):                                                              # pan qui couvre l'epaule et tombe sur le bras gauche
        a = (u * 2 - 1) * 1.45
        r = np.interp(w, [0, .25, .6, 1], [9.0, 11.6, 12.4, 14.0]) + .9 * pli(u * 26 + 2 * w) * (.3 + .7 * w)
        c = np.stack([np.interp(w, [0, .25, .6, 1], [10.0, 20.5, 27.5, 32.5]), 1.0 + 1.2 * w, np.interp(w, [0, .25, .6, 1], [153.5, 150.0, 138.5, 122.0])], -1)
        dd2, nn2 = np.array([.52, 0, -.85]), np.array([.85, 0, .52])
        k_ = np.interp(w, [0, .25, 1], [.55, .85, 1.0])
        return c[..., 0] + nn2[0] * (np.cos(a) * r * .62 - 2.0) * k_, c[..., 1] + np.sin(a) * r, c[..., 2] + nn2[2] * (np.cos(a) * r * .62 - 2.0) * k_ - (3.5 * np.abs(np.sin(a)) + dd_(u) * .5) * w
    o.append(pan(epaule, "safran", "bordeaux", 13, 34, .6, 1.2, (16, 0, 130), "pad_l", 0, (0, 1, 1, 1), None, (.9, .35), 32, 12))
    # Ceinture de laine tissee, noeud, gourde et bol
    for i in range(3):
        o.append(bague(tv, D, 104.0 - 2.7 * i, 2.0, .5 * (-1) ** i, .6 + i, "laine", "ecru" if i == 1 else None, (4.0, 4.7, 5.6)[i], .9, t="pelvis", bord=.4))
    n0 = av([(-6.5, 0, 101.5)], 5.6)[0]
    o.append(tag(tailler(H.blob(tuple(n0), (3.0, 2.5, 2.8), "laine", sub=3), 2.4, .7), "pelvis"))
    for l, w_, x, sd in ((46, 3.2, -3.4, 0), (35, 2.8, 2.6, 1)):
        P = [n0 + (0, -.8, 0), n0 + (x * .5, -3.0, -l * .26), n0 + (x, -6.2, -l * .62), n0 + (x * 1.3, -8.0, -l)]
        o.append(ruban(P, w_, "laine", "ecru", (1, .2, 0), "skirt", ond, .5, .5, 26, [.5, .9, 1, 1.05], vrille=.22 * (-1) ** sd, dehors=(0, 0, 70)))
        for i in range(5):
            e = P[-1] + ((i - 2) * w_ * .42, 0, 0)
            o += [tag(q, "skirt", ond) for q in gland(tuple(e), 5.0, "bordeaux", "safr", .55)]
    c = tv.onto(D, [(0, 3.0, 99)], (-1, 0, 0), 5.0)[0]
    o += tags([tour([(.05, -11.5), (3.2, -11.2), (4.6, -8.0), (4.0, -4.6), (2.0, -2.6), (2.3, -.6), (3.4, 1.8), (2.8, 4.4), (1.1, 5.2), (1.0, 6.4)][::1], "perle2", "z", tuple(c + (-1.5, 0, -3)), 14), net(tube([c + (-1.5, 0, 3.0), c + (-1.5, 0, 5.4)], [1.2, 1.0], 8, M["bordeaux"]), 20), anneau_(c + (-1.5, 0, -5.6), (1, 0, 0), (0, 1, 0), 2.5, .5, "corde_", 15, 5)], "pelvis")
    # Chapelet geant, en travers du torse : perles de bois grosses comme le poing
    P1 = av([(11.5, 0, 139.0), (4.0, 0, 131), (-4.5, 0, 121), (-12.5, 0, 111)], 6.0)
    P2 = dos([(-12.5, 0, 110), (-4.0, 0, 121), (5.0, 0, 134), (11.0, 0, 144)], 6.0)
    ch = np.concatenate([[(13.8, -4.0, 153.0)], P1, tv.onto(D, [(0, -3.0, 105.0)], (-1, 0, 0), 6.0), tv.onto(D, [(0, 4.0, 105.0)], (-1, 0, 0), 6.0), P2, [(13.6, 6.0, 154.5), (13.8, 1.0, 156.0), (13.8, -4.0, 153.0)]])
    S_p = spline(ch, 400)
    L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S_p, axis=0), axis=1))])
    n = int(L_[-1] / 7.35)
    for i in range(n):
        s = (i + .5) / n * L_[-1]
        j_ = int(np.clip(np.searchsorted(L_, s), 1, 398))
        c, d = S_p[j_], unit(S_p[j_ + 1] - S_p[j_ - 1])
        grosse = i % 6 == 3
        r_ = 3.85 if grosse else 3.45
        u = unit(np.cross(d, (.1, .2, 1)))
        w_ = np.cross(d, u)
        a = np.linspace(0, TAU, 13)[:-1]
        pr = [(.55, -3.3), (1.7, -3.1), (3.0, -1.9), (3.5, 0), (3.0, 1.9), (1.7, 3.1), (.55, 3.3)]
        G = np.array([[c + d * z * r_ / 3.5 + (u * math.cos(t) + w_ * math.sin(t)) * q * r_ / 3.5 for t in a] for q, z in pr])
        q = coque(G, "perle2" if grosse else "perle", None, tuple(c), .1, .2, .1, .1, 0, 12, 6, True, (0, 0, 0, 0), angle=24)
        t_ = "chest" if c[2] > 112 else "belly"
        o.append(tag(q, t_))
        if grosse:                                                                 # ligne de safran gravee
            o.append(tag(net(tube([c + (u * math.cos(t) + w_ * math.sin(t)) * r_ * 1.02 for t in np.linspace(0, TAU, 17)], [.32] * 17, 5, M["safr"]), 0), t_))
    j_ = int(np.argmin(np.linalg.norm(S_p - P1[1], axis=1)))
    c = S_p[j_] + (0, -1.5, -3.6)
    o += tags(gland(tuple(c + (0, -.5, -1.5)), 11.0, "bordeaux", "safr", 1.3), "chest")
    # Hotte de pelerin : cadre de bois, rouleau de couchage, drapeaux de priere, cloche du matin
    y0 = 21.5
    fr = lambda x, z, y=0: A3(x, y0 + y, z)
    B = []
    for s in (1, -1):
        B.append(poutre([fr(s * 11.5, 96), fr(s * 12.0, 125, .4), fr(s * 12.5, 152, 1.0), fr(s * 14.5, 173, 3.0)], [1.0], [1.1], "bois", (0, 1, 0), 3, 9, 14, 20))
        B.append(net(tube([fr(s * 14.4, 172, 2.9), fr(s * 14.9, 176.5, 3.4)], [1.7, 1.2], 8, M["bronze"]), 20))
    for z, w_ in ((99, 13.5), (120, 14), (150, 14.5), (167, 16.0)):
        y = .4 if z < 140 else 1.4 if z < 160 else 2.4
        B.append(poutre([fr(-w_, z, y), fr(0, z + .4, y), fr(w_, z, y)], [.9], [.9], "bois", (0, 1, 0), 3, 9, 8, 20))
        for s in (1, -1):                                                          # ligatures
            B.append(net(tube([fr(s * 12.4 - 1.5, z, y - .1), fr(s * 12.4 + 1.5, z, y - .1)], [1.75, 1.75], 7, M["corde_"]), 20))
    for i, (z, r_, m_) in enumerate(((104.5, 6.0, "laine"), (157.5, 5.4, "ecru"))):    # rouleaux
        a = np.linspace(0, TAU, 25)[:-1]
        G = np.array([[fr(x, z + math.cos(t) * r_ * e, 5.4 + math.sin(t) * r_ * e) for t in a] for x, e in ((-17.5, .62), (-17.0, .98), (-9, 1.03), (0, 1.0), (9, 1.03), (17.0, .98), (17.5, .62))])
        B.append(coque(G, m_, None, tuple(fr(0, z, 5.4)), .4, .4, .1, .1, 0, 24, 12, True, (0, 0, 0, 0), angle=26))
        for s in (1, -1):
            B.append(H.blob(tuple(fr(s * 17.3, z, 5.4)), (.7, r_ * .60, r_ * .60), "bordeaux" if i == 0 else "corde_", sub=2))
            B.append(net(tube([fr(s * 9.5, z + math.cos(t) * (r_ + .6), 5.4 + math.sin(t) * (r_ + .6)) for t in np.linspace(0, TAU, 17)], [.75] * 17, 6, M["cuirh"]), 20))
    q = coque(np.array([[fr(x, z, 1.6 + 2.6 * (1 - (x / 11) ** 2) * math.sin((z - 112) / 39 * PI) ** .6) for x in np.linspace(-11, 11, 13)] for z in np.linspace(151, 112, 13)]), "bandl", "bordeaux", tuple(fr(0, 130, -10)), .6, 1.0, .25, .16, 0, 18, 18, False, (1, 1, 1, 1), True, fil=(.7, .3), angle=26)
    B.append(q)                                                                    # toile tendue, l'oeil brode dessus
    c = fr(0, 131.5, 5.4)
    u = np.linspace(-1, 1, 13)
    for s in (1, -1):
        B.append(net(tube([c + (x * 8.0, -.9 * x * x, s * 4.0 * (1 - x * x)) for x in u], np.interp(np.abs(u), [0, 1], [.75, .2]), 5, M["bordeaux"]), 20))
    B += [net(q, 22) for q in cabochon(tuple(c), 2.5, 2.5, "safr", "bronze", (0, 1, 0), .8, 14, .7)]
    for i in range(16):
        a = i * TAU / 16
        e = A3(math.cos(a), 0, math.sin(a))
        B.append(net(tube([c + e * 8.6 + (0, -1.0, 0), c + e * (11.0 if i % 2 else 10.0) * (1, 1, 1) + (0, -1.6, 0)], [.42, .06], 4, M["bordeaux"]), 0))
    for q in B:
        o.append(tag(q, "chest"))
    # Drapeaux de priere : deux cordes, des coins du cadre vers l'exterieur
    r = np.random.default_rng(3)
    for s, e, nb in ((1, fr(34, 150, 9), 5), (-1, fr(-33, 146, 10), 5)):
        a = fr(s * 14.6, 175, 3.2)
        SC = spline(np.array([a, (a + e) / 2 + (0, 1.0, -5.0), e]), 40)
        o.append(tag(net(tube(SC[::3], [.28] * len(SC[::3]), 5, M["corde_"]), 0), "cape", lambda P, a=a: .75 * np.clip(np.linalg.norm(P - a, axis=1) / 30, 0, 1)))
        for i in range(nb):
            j_ = int((.12 + .84 * i / nb) * 39)
            j2 = int((.12 + .84 * (i + .80) / nb) * 39)
            A_, B_ = SC[j_], SC[j2]
            l = 10.5 + r.uniform(-1, 1)
            f = lambda u, w, A_=A_, B_=B_, l=l, i=i: (A_[0] + (B_[0] - A_[0]) * u, A_[1] + (B_[1] - A_[1]) * u + (1.1 * np.sin(u * 5 + i) + 1.6 * w) * w, A_[2] + (B_[2] - A_[2]) * u - l * w * (1 - .06 * np.abs(np.sin(u * 9 + i))))
            o.append(pan(f, DRAPEAUX[i % 5], None, 8, 8, .3, .4, tuple((A_ + B_) / 2 - A3(0, 20, 5)), "cape", lambda P, a=a: .75 * np.clip(np.linalg.norm(P - a, axis=1) / 30, 0, 1), (0, 0, 0, 0), None, None, 7, 7))
    o += tags(cloche(fr(14.2, 166.0, 4.0), 1.9), "chest")
    # Bretelles de la hotte
    for s in (1, -1):
        P = np.concatenate([av([(s * 10.5, 0, 119), (s * 11.6, 0, 131), (s * 12.4, 0, 142)], 3.6 if s > 0 else 1.6), [(s * 13.4, -3.0, 153.8 + (2.0 if s > 0 else 0)), (s * 12.8, 8.0, 155.0), (s * 12.2, y0 - .5, 149.0)]])
        o.append(ruban(P, 1.6, "cuirh", None, (1, 0, 0), "chest", 0, .7, .4, 40, dehors=(0, 0, 130)))
        P = np.concatenate([av([(s * 10.5, 0, 119)], 3.6 if s > 0 else 1.6), tv.onto(D, [(0, -1.0, 111)], (s, 0, 0), 3.6 if s < 0 else 4.4), [(s * 12.0, y0 - .5, 101)]])
        o.append(ruban(P, 1.3, "cuirh", None, (0, 0, 1), "chest", 0, .6, .4, 30, dehors=(0, 0, 112)))
    # Avant-bras : bandes, rosaire court ; jambes bandees, pieds nus
    for q in bandage(k.vb, k.A, k.c, k.b, .05, .74, 5, 2.3, "bande", .5, 4, m=20):
        k.membre(q, "lowerarm_l", "lr")
    for q in bandage(k.vb, k.A, k.c, k.c + (k.c - k.b) * .28, -.05, .80, 2, 1.8, "bande", .45, 6, m=20):
        k.membre(q, "hand_l", "lr")
    a = np.linspace(0, TAU, 17)[:-1]
    c = k.c + (k.b - k.c) * .16
    G = enroule(k.vb, k.A, k.c, k.b, a[None], np.full((1, 16), .17), 1.5, 18, .5, True)[0]
    for i, p in enumerate(G):
        k.membre(net(H.blob(tuple(p), (1.35, 1.35, 1.35), "safr" if i % 8 == 0 else "perle", sub=2), 24), "lowerarm_l", "l")
    k.membre(fourreau(k.g + (0, 0, -10), k.h + (.4, 0, 0), (0, 1), ([0, .10, .30, .62, 1], [6.8, 7.2, 7.8, 7.8, 7.0]), "ecru", None, 5, .5, 12, 28, fronce=((.12, .10, 40, 1.0),), seed=3, nv=9))
    F = chausse(k, "bande", "cuirh", 34, 0, .72)
    vj = k.vj
    for q in bandage(vj, F, k.p, k.g, .12, .62, 5, 2.4, "bande", .4, 4, dt=.7, m=20):
        k.membre(q, "calf_l")
    for i in range(3):
        t = np.linspace(-PI, PI, 24, endpoint=False)[None]
        G = enroule(vj, F, k.p, k.g, t, .30 + .20 * i + .07 * np.sin(t) * (-1) ** i + .014 * np.linspace(1, -1, 3)[:, None], 1.2, 16, .5, True)
        k.membre(coque(G, "bordeaux", None, tuple((k.p + k.g) / 2), .35, .3, .1, .1, -.2, 24, 2, True, (0, 0, 0, 0), angle=26), "calf_l")
    x0 = k.e[0]
    I_ = np.argwhere(np.asarray(F) < 0)                                            # bout reel du pied bande
    ty = float(vj.Y.ravel()[I_[:, 1].min()])
    for i, (y, w_) in enumerate(((-6.6, 1.5), (-9.4, 1.5), (-12.2, 1.4))):          # bandes en travers du cou-de-pied
        S_x = np.linspace(-1, 1, 9)
        P = vj.onto(F, [(x0 - .6 + 4.3 * x, y - .8 * x, 1.6) for x in S_x], (0, 0, 1), .30)
        k.membre(ruban(P, w_, "bande" if i != 1 else "bordeaux", None, (0, 1, 0), "foot_l", 0, .35, .3, 14, m=5, dehors=(x0, y, -6)), "foot_l")
    for i in range(5):                                                             # orteils nus
        q = H.blob((x0 - 3.0 + 1.75 * i, ty + .9 + .45 * i + .16 * i * i, 2.0 - .10 * i), (1.45 - .13 * i, 3.6 - .22 * i, 1.6 - .12 * i), "chair", sub=2)
        set_col(q, "peint", np.tile((*TEINT, 0), (len(q.data.vertices), 1)).astype(np.float32))
        k.membre(q, "foot_l")
        q = H.blob((x0 - 3.0 + 1.75 * i, ty - 1.5 + .62 * i + .16 * i * i, 2.95 - .17 * i), (.75 - .07 * i, .8, .5), "ecru", sub=1)
        k.membre(q, "foot_l")
    o += [to_hand(q, -1) for q in baton()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
