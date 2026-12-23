"""Maelle, la Chanteuse de Marees : femme ronde et forte de Kaimana, boucles prises dans un filet de coquillages, tunique drapee bleu lagon et sable, conque geante sur la hanche, crosse-harpon (voir CHAMPIONS_60.md, 88).

Lancer : pool.ps1 'h_maelle:croquis88' | 'h_maelle:champion88' | 'h_maelle:arme88'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot85 import *
from h_perle import coquille

brancher(sys.modules[__name__])
SQUELETTE = "Quinn"
TEINT = (.345, .170, .095)
BRUN, BRUNC = A3(.040, .018, .011), A3(.330, .135, .050)
PAILLE, PAILLEC = A3(.330, .235, .120), A3(.720, .560, .330)
OCEAN = ((0, (.004, .060, .160)), (.35, (.015, .300, .520)), (.75, (.08, .75, .95)), (1, (.70, 1.0, 1.0)))
ENCRE = (.016, .040, .062)
AXE = lambda: vers_main(unit(A3(-.05, -.50, .86)))


# ------------------------------------------------------------------ Matieres
def matieres_():
    taches()
    tissage("trame", 256, 14)
    veines()
    motif_frises("vagues", ((.03, .07, "plein", 1, 1), (.11, .33, "dents", 11, 1), (.37, .40, "plein", 1, 1), (.44, .70, "lames", 9, 1), (.74, .77, "plein", 1, 1), (.80, .93, "dents_", 13, 1), (.96, .99, "plein", 1, 1)))
    motif_frises("kapa", ((.02, .06, "plein", 1, 1), (.12, .40, "chevron", 5, 1), (.46, .50, "plein", 1, 1), (.56, .84, "losange", 6, 1), (.90, .94, "plein", 1, 1)))
    rayures("raies", ((.18, .06), (.36, .10), (.62, .04), (.80, .08)), 0)
    mats3(sable=S_((.560, .420, .240), lo=.5, hi=1.5), sable2=S_((.300, .195, .100), lo=.5, hi=1.7), lagon=S_((.012, .210, .330), lo=.5, hi=1.9), lagon2=S_((.006, .085, .170), lo=.5, hi=2.0), fil=S_((.880, .780, .560)), filb=S_((.230, .640, .700)), corail=S_((.640, .130, .070)),
          boisf=((.330, .250, .175), dict(rough=.70, edge=1.7, scale=.07, ao=7, bump=.26, cavity=1.0)), os_=((.700, .600, .440), dict(rough=.42, edge=1.5, scale=.06, ao=6, bump=.10, cavity=1.0)), nacre=((.720, .690, .640), dict(rough=.18, edge=1.4, scale=.05, ao=5, bump=.04, cavity=.8)), corde=((.440, .320, .175), dict(rough=.88, edge=1.2, scale=.08, ao=4, bump=.16, cavity=1.0)),
          verre=((.030, .330, .310), dict(rough=.08, edge=2.4, scale=.06, ao=6, bump=.02, cavity=.5)), verre2=((.110, .420, .200), dict(rough=.08, edge=2.4, scale=.06, ao=6, bump=.02, cavity=.5)), bronze=LAITON_((.330, .230, .110)), vert_g=LAITON_((.110, .290, .240)), eau_l=GLOW_((.10, .78, .95)))
    brode("sable", "taches", 26.0, (.70, .64, .60), None, .0, .7, ton=True)
    brode("sable", "kapa", 16.0, (.170, .062, .026), None, .0, .85)
    brode("sable2", "taches", 20.0, (.60, .56, .52), None, .0, .7, ton=True)
    brode("sable2", "raies", 9.0, (.600, .450, .260), None, .0, .75)
    brode("lagon", "taches", 32.0, (.52, .62, .74), None, .0, .85, ton=True)
    brode("lagon", "vagues", 20.0, (.860, .800, .620), (1.2, 21.0), .0, .92, .3)
    brode("lagon2", "taches", 24.0, (1.8, 1.7, 1.6), None, .0, .5, ton=True)
    brode("lagon2", "trame", 2.4, (.003, .040, .090), None, .0, .4)
    for n, c in (("boisf", (.50, .40, .30)), ("os_", (.82, .74, .58)), ("nacre", (.86, .84, .80)), ("verre", (.08, .52, .48)), ("verre2", (.22, .60, .32)), ("bronze", (.52, .40, .22)), ("vert_g", (.20, .44, .37)), ("eau_l", (.25, .85, 1.0))):
        M[n].diffuse_color = (*c, 1)


def eau_(P, r, n=22, lum=.34, seg=6, prof=(.10, .7, 1.0, .9, .55, .05)):
    """Ruban d'eau vivante."""
    return langue(P, r, OCEAN, n, seg, prof, lum)


# ------------------------------------------------------------------ La crosse-harpon
def crosse():
    """Crosse-harpon : bois flotte, fer barbele de bronze, crosse en os de baleine ou chante une conque."""
    L, g = [], np.random.default_rng(88)
    F = lambda *d: vers_arme(AXE(), d)
    e = F(1, 0, 0) * (1, 1, 0)
    e = e / np.linalg.norm(e)
    f = np.cross((0, 0, 1), e)                                                       # f = vers l'arriere
    W = lambda x, z, y=0.0: e * x + f * y + A3(0, 0, z)
    P = [(0, .2, -84), (.9, -.5, -58), (-.7, .5, -30), (0, 0, 0), (.6, .5, 26), (-.4, -.2, 48), (0, 0, 64)]
    L.append(tailler(poutre(P, [1.7, 2.1, 2.0, 2.1, 2.2, 2.4, 2.3], [1.7, 2.1, 2.0, 2.1, 2.2, 2.4, 2.3], "boisf", (1, 0, 0), 2.2, 10, 26, 20), 3.6, .6, 16, 5))
    S = spline(np.array(P, float), 200)
    au = lambda z: S[int(np.clip((z + 84) / 148 * 199, 0, 199))]
    poignee(L, -11, 11, 2.25, "lagon2", "fil", 1.9, 1.05)
    for z, h in ((-13, 1.3), (13, 1.3), (-70, 1.5), (34, 1.1)):
        L.append(net(tube([au(z) - (0, 0, h), au(z) + (0, 0, h)], [3.0, 3.0], 9, M["vert_g"]), 24))
    L.append(net(pointe([au(-80), (0, .2, -92), (0, .2, -104)], 2.6, .06, "bronze", 7, 5, None, [1.0, 1.0, .03]), 14))   # talon ferre
    # Le harpon
    L.append(tailler(poutre([W(0, 58), W(0, 66), W(0, 84), W(0, 100), W(0, 118)], [2.6, 3.4, 2.7, 2.3, .12], [2.4, 1.9, 1.3, 1.0, .1], "bronze", tuple(e), 1.1, 10, 16, 14), 4.0, .7, 13, 3))
    for s, z, l in ((1, 101, 11), (-1, 95, 11.5), (1, 88, 11), (-1, 81.5, 10.5)):
        L.append(tailler(net(pointe([W(s * 1.2, z), W(s * 5.4, z - 3.0), W(s * 8.4, z - l)], 2.3, .06, "bronze", 8, 6, (f, .42), [1.2, .95, .03]), 14), 4.0, .4, 13))
    for i in range(6):
        b = np.linspace(0, TAU, 13)
        L.append(net(tube([W(math.cos(x) * 3.7, 57.5 + i * 1.35 + .4 * math.sin(x + i), math.sin(x) * 3.4) for x in b], .72, 5, M["corde" if i % 3 != 1 else "filb"]), 30))
    # La crosse d'os, du cote exterieur
    K = [W(1.6, 40, 1), W(-2.2, 52, .4), W(-7, 68), W(-17, 80), W(-30, 80), W(-38.5, 69), W(-37, 55), W(-28, 49), W(-22.5, 54), W(-24.5, 59)]
    q = net(tube(spline(np.array(K), 44), np.interp(np.linspace(0, 1, 44), [0, .15, .5, .85, 1], [2.2, 3.1, 2.7, 1.7, .5]), 9, M["os_"]), 24)
    L.append(tailler(q, 4.5, .45, 15, 2))
    SK = spline(np.array(K), 100)
    for t_, r, m_ in ((.05, 3.6, "corde"), (.09, 3.7, "corde"), (.13, 3.6, "filb"), (.42, 3.2, "vert_g"), (.45, 3.3, "corde"), (.60, 3.0, "vert_g"), (.76, 2.5, "corde")):
        i = int(t_ * 99)
        d = unit(SK[i + 1] - SK[i - 1])
        u = unit(np.cross(d, f))
        L.append(anneau_(SK[i], u, np.cross(d, u), r, .62, m_, 15, 5))
    for i in range(20, 88, 5):                                                       # crans graves de la crosse
        d = unit(SK[i + 1] - SK[i - 1])
        u = np.cross(d, f)
        L.append(net(H.blob(tuple(SK[i] + u * (2.5 - .012 * i)), (.62, .62, .62), "os_", sub=1), 20))
    # La conque qui chante
    c = W(-20.5, 65, 0)
    q = conque(8.4, 4.0, 18, 8, d0=A3(.010, .220, .360), d1=A3(.10, .80, .95), c0=A3(.400, .140, .060), mat_i="crin_l", lueur=.0)
    set_i = get_col(q[1], "peint")
    set_i[:, 3] = .34
    set_col(q[1], "peint", set_i)
    ex, ey, ez = repere_(F(.38, -.1, .92), F(.25, -1, .1))
    L += tourne(q, c, ex, ey, ez)
    for x in (-15.5, -20, -25.5):
        a, b = W(x, 79.4 if x > -25 else 80), c + ez * (6.5 if x != -20 else 9.5) + e * (x + 20.5) * .9
        L.append(net(tube([a, (a + b) / 2 + f * .8, b], .42, 5, M["corde"]), 30))
    # L'eau qui monte a l'appel
    t = np.linspace(0, 1, 26)
    for ph, r in ((0, 1.05), (PI, .8)):
        Q = np.array([au(20 + 30 * x) + (e * math.cos(x * 11 + ph) + f * math.sin(x * 11 + ph)) * (3.2 + 2.6 * x) for x in t])
        L.append(eau_(Q, r * 1.15, 34))
    Q = [c + F(.25, -1, .1) * 6, c + F(-.2, -1, -.25) * 13, c + F(-.75, -.9, .05) * 19, c + F(-1.1, -.55, .5) * 24, c + F(-.95, -.3, 1.0) * 29]
    L.append(eau_(Q, 2.7, 24, .36, 8, (.6, 1.1, 1, .75, .45, .05)))
    for i in range(9):
        d = unit(F(-.9 + g.uniform(-.5, .5), -.5 + g.uniform(-.5, .4), .5 + g.uniform(-.4, .7)))
        p = c + d * g.uniform(20, 33)
        L.append(langue([p - (0, 0, .9), p, p + (0, 0, 1.5)], g.uniform(.6, 1.15), OCEAN[1:], 5, 5, (.5, 1.1, .05), .36))
    # Corde lovee, cauris qui tintent
    x = np.linspace(0, 1, 64)
    L.append(net(tube(np.stack([np.cos(x * TAU * 5) * 3.1, np.sin(x * TAU * 5) * 3.1, 18 + 9 * x], 1) + np.array([au(18 + 9 * v) * (1, 1, 0) for v in x]), .80, 5, M["corde"]), 34))
    for i, l in enumerate((9, 14, 11)):
        p = au(33) + F(-.7 + .7 * i, -.8, 0) * 3.0
        b = p + F(-.10 + .1 * i, -.2, -1) * l
        L.append(net(tube([p, (p + b) / 2 + F(0, -.6, 0), b], .30, 4, M["corde"]), 30))
        L += [cauri(b, F(.2, -1, 0), F(.1, 0, 1), 1.9), cauri((p + b) / 2 + F(0, -.8, 0), F(-.2, -1, 0), F(0, 0, 1), 1.5)]
    return L


arme_seule = crosse


# ------------------------------------------------------------------ La tete
def tete_(k):
    sk = np.array(TEINT)
    bl = (.030, .330, .440)
    v, T = tete4(k, TEINT, dict(menton=(.05, -.15, .20), menton2=(1.00, -.40, .05), angle=(1.00, -.45, -.25), joue=(1.75, -1.45, -.10), pommette=(.95, -.80, .0), nez=(.10, .35, .25), base_nez=(0, .05, .10), aile=(.70, -.25, .05), racine=(.55, .55, -.15), arcade=(.35, .30, .25), front=(0, -.25, .25), tempe=(.65, 0, 0), bouche=(.35, -.30, .0), levre=(0, -1.30, -.05), coin_ext=(.25, .05, .10), coin_int=(.15, 0, -.05), haut=(0, 0, .15), cote=(.35, 0, 0), nuque=(0, .25, 0)), 12000, 1.04,
                 iris=(.120, .052, .020), sourcil=(.024, .012, .010), levres=(.420, .105, .085), fronce=.02, epais=1.25, cils=True, trait_=1.1, fard=(.020, .200, .270), taches=26, regard=(.0, .0), retouche=sourire(.70, .15),
                 sourcils=[(1.3, 2.75), (2.7, 3.55), (4.3, 3.80), (5.8, 3.35), (6.9, 2.35)],
                 marques=[*[([(x, -9.3), (x * .92, -12.0)], [.17, .10], ENCRE, .90, False) for x in (-1.5, -.75, 0, .75, 1.5)], ([(-2.4, -9.0), (0, -8.75), (2.4, -9.0)], [.05, .13, .05], ENCRE, .90, False), *[([(x, z), (x + .02, z)], [.14, .14], bl, .95, True) for x, z in ((3.0, -2.6), (4.1, -2.75), (5.2, -2.5), (6.2, -1.9))], ([(-1.5, .9), (-.7, 1.7), (0, .9), (.7, 1.7), (1.5, .9)], [.06, .13, .13, .13, .06], bl, .90, False),
                          ([(2.0, -4.2), (3.2, -5.2), (3.7, -6.6)], [.02, .10, .02], tuple(sk * .60), .30, True)])
    cap = v.nu - .4
    T.append(tag(tailler(crane_cheveux(v, BRUN * 1.4, 7.0, 2.4, -7.4, .20, 0, 6.0, faces=1600, gonfle=.6, pointe_=.2), 2.2, .6), "head"))
    li = lisiere(7.0, 2.4, -7.4, .20, .1)
    T.append(peigne(v, cap, 620, lambda P: np.stack([P[:, 0] * .10 + .35 * np.sin(P[:, 1] * 1.3 + P[:, 0]), 0 * P[:, 0] + 1.0, 0 * P[:, 0] + .25], 1), 5.4, .42, BRUN * 1.3, BRUNC * .9, lambda P: li(P) & (P[:, 1] < 5) & (P[:, 2] > 4.5), 4, (.10, .75, .85, .55), jeu=.14))
    # Grosse masse bouclee : dessus du crane, puis tout le chignon dans le filet
    ez = E0[2]
    g_ = lambda p: not (p[2] < ez + 7.0 and p[1] < E0[1] + 2.2) and not (p[2] < ez + 3.0 and p[1] < E0[1] + 5.4)
    P = [E0 + (0, 2.2, 4.8), E0 + (0, 5.2, 4.9), E0 + (0, 9.0, 2.4), E0 + (0, 12.5, -3.6), E0 + (0, 13.4, -10.5), E0 + (0, 12.6, -15.0)]
    T += boucles(P, 9.6, 1500, 165, 2.35, 1.05, BRUN, BRUNC, 5, "head", (.74, .92, .98, 1.02, .98, .66), .9, tours=1.35, bas_=-.75, serre=1.20, garde=g_)
    T += filet_chignon(P)
    # Boucles echappees : tempes, front, nuque
    for i, (a, b, l, r) in enumerate((((6.9, -2.4, 5.6), (8.9, -3.6, -2.0), 14, 1.15), ((7.6, .2, 5.0), (10.0, -.4, -4.0), 17, 1.25), ((7.8, 3.0, 2.0), (10.6, 2.4, -8.0), 18, 1.2), ((5.9, -4.4, 6.9), (8.3, -5.6, 2.6), 9, .95))):
        for s in (1, -1):
            p, q = E0 + A3(*a) * (s, 1, 1), E0 + A3(*b) * (s, 1, 1)
            e = q + (s * .5, .3, -l * .45)
            T.append(tire_bouchon([p, (p + q) / 2 + (s * .8, -.4, .6), q, (q + e) / 2 + (s * .3, 0, 0), e], r, .56, 2.0 + l * .16, BRUN * 1.2, BRUNC * 1.1, i * 2 + s))
    for i in range(5):
        x = -6.5 + 3.25 * i
        p = E0 + A3(x, 12.5 + 3 * math.cos(x * .2), -15.5)
        T.append(tire_bouchon([p, p + (x * .10, 1.5, -5), p + (x * .16, 1.2, -11 - 2 * (i % 2))], 1.35, .66, 3.4, BRUN * 1.2, BRUNC, 20 + i, t="hair"))
    # Bandeau de cordelette et de coquillages, peigne de nacre ; boucles d'oreilles
    TH = np.linspace(-2.05, 2.05, 23)
    Z = lambda a: E0[2] + 7.9 - 2.6 * (1 - math.cos(a)) * .5 - .9 * abs(math.sin(a))
    B_ = np.array([(lambda u, z: CTZ(v, cap, u, z))(a, Z(a)) for a in TH])
    T.append(tag(net(tube(spline(B_, 46), .62, 5, M["corde"]), 34), "head"))
    for i in range(1, 22):
        n = unit((B_[i] - (0, E0[1] + 2, B_[i][2])) * (1, 1, 0) + (0, 0, .15))
        T.append(tag(cauri(B_[i] + n * .85, n, (0, 0, 1), 1.25 if i % 2 else 1.55, None if i % 2 else A3(.10, .52, .58), None if i % 2 else A3(.01, .10, .14)), "head"))
    c = B_[11] + A3(0, -1.6, 1.4)
    T += tags(tourne([coquille(5.0, "nacre", "filb", 7, 1.10, .30, (0, 0), .5, .45, 8, dents=.09)], c - (0, 0, 2.0), (1, 0, 0), (0, .10, 1), (0, -1, .10)), "head")
    for s in (1, -1):
        p = e0(s * 8.4, 1.8, -3.6)
        T += [tag(net(tube([p, p + (s * .3, 0, -1.6)], .28, 4, M["corde"]), 30), "head"), *tags(tourne([coquille(3.4, "nacre", "filb", 5, 1.15, .26, (0, 0), .4, .35, 6, dents=.08)], p + (s * .3, 0, -1.2), (1, 0, 0) if s > 0 else (1, 0, 0), (0, 0, -1), (s * .8, -.7, 0)), "head")]
        T.append(tag(cauri(p + (s * .3, 0, -6.0), (s * .6, -1, 0), (0, 0, 1), 1.2), "head"))
    log("tete")
    return v, T


def CTZ(v, cap, a, z):
    """Point du crane a l'angle a (0 devant), a la hauteur z."""
    c = A3(0, E0[1] + 2.0, z)
    u = A3(math.sin(a), -math.cos(a), 0)
    return c + u * (float(rayons(v, cap, c, u[None], 0, 22)[0]) + .8)


def filet_chignon(P):
    """Filet de corde sur la masse de cheveux, un coquillage a chaque noeud."""
    L = []
    S = spline(np.array(P), 60)
    R = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 6), (.74, .92, .98, 1.02, .98, .66)) * 9.6 + 2.0

    def f(x, a):
        i = int(np.clip(x, 0, 1) * 59)
        T_ = unit(S[min(i + 1, 59)] - S[max(i - 1, 0)])
        s = A3(1, 0, 0)
        n = unit(np.cross(s, T_))
        n = n if n[1] + .3 * n[2] > 0 else -n
        return S[i] + (s * math.sin(a) + n * math.cos(a)) * R[i], s * math.sin(a) + n * math.cos(a)
    na, nx = 7, 7
    for s in (1, -1):
        for i in range(-nx, na + nx):
            Q = []
            for j_ in np.linspace(0, nx, nx * 3 + 1):
                u = (i + s * j_) / na
                if -.001 <= u <= 1.001:
                    Q.append(f(.14 + .82 * j_ / nx, -1.75 + 3.5 * u)[0])
            if len(Q) > 3:
                L.append(net(tube(np.array(Q), .36, 4, M["corde"]), 30))
    for j_ in range(1, nx + 1):
        for i in range(na + 1):
            if (i + j_) % 2:
                continue
            p, n = f(.14 + .82 * j_ / nx, -1.75 + 3.5 * i / na)
            L.append(cauri(p + n * .4, n, (0, 0, 1), 1.35, None if (i + 2 * j_) % 3 else A3(.95, .52, .38)))
    return tags(L, "head")


# ------------------------------------------------------------------ Le corps
def champion88():
    reset()
    rig("Quinn")
    axes_main()
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(lagon2=7.0)
    o = []
    k = Chair(o, "femme", {"chest": 1.32, "clav": 1.10, "spine": 1.50, "pelvis": 1.46, "neck": 1.16, "upper": 1.46, "fore": 1.30, "mi": 1.20, "hand": 1.06, "thigh": 1.32, "shin": 1.24})
    carrure(k, 3.6, 1.06)
    v, T = tete_(k)
    tv, D = k.vt, k.T
    J_ = robe(o, k, tv, D)
    membres(o, k)
    epaules(o, k)
    hanches(o, k, tv, D, J_)
    o += pour_arme(incline(crosse(), AXE()))
    for q in o + T:
        if q.name.startswith("cou"):
            apply_mod(q, "DECIMATE", ratio=.38)
    log("corps")
    return o, T


def robe(o, k, tv, D):
    """Tunique de tapa sable, grand drape lagon epingle a l'epaule gauche, jupe lagon a vagues sur jupon rayé."""
    av = lambda x, z, e: tv.onto(D, [(x, 0, z)], (0, -1, 0), e)[0]
    o.append(chairm_(k, TRONC + TETE + BRAS + AVANT, lambda p: ((p[:, 2] > 131) & (p[:, 2] < 152) & ((p[:, 2] > 134) | (np.abs(p[:, 0]) > 13))) | (np.abs(p[:, 0]) > 24), TEINT, "auto", .50, nom="peau_h", gonfle=-.30))
    zt = lambda a: 134.6 + 4.2 * np.cos(a * 2) + .8 * np.cos(a)
    q, _ = tronc(k, D, -PI, PI, zt, lambda a: 102.0 + 0 * a, "sable", "filb", 2.9, 0, 57, 17, (1, 1, 0, 0), .8, .7, (.9, .35), "auto", plis=.75)
    o.append(q)
    # Jupon, puis jupe lagon fendue a droite
    o.append(jupe([(20.4, 104), (23.6, 88), (24.6, 58), (27.0, 24)], 9, 2.2, "sable2", "corail", ouvert=.75, centre=-.42, squash=.88, y=-1.0, seed=3, bord=.9, n=18, m=84, nu=70, nv=12, wave=.42))
    ch = lambda a: 13.0 * np.exp(-((a + .42 - 0) / .75) ** 2) + 13.0 * np.exp(-((a + .42 - TAU) / .75) ** 2) + 1.4 * np.sin(a * 4)
    q = jupe([(22.2, 105.5), (26.4, 88), (29.2, 62), (32.6, 34)], 13, 3.3, "lagon", "fil", ouvert=1.05, centre=-.42, squash=.88, y=-1.0, seed=6, bord=1.0, n=20, m=96, nu=84, nv=14, wave=.40, ourlet=ch)
    o.append(q)
    J_ = surface(q)
    # Le grand drape : du dos, par l'epaule gauche, en travers de la poitrine, jusqu'a la hanche droite
    P = [(-15.0, 16.0, 99), (-9.0, 18.5, 110), (1.5, 18.5, 126), (11.5, 11.5, 143), (15.2, -.5, 151), (11.0, -11.5, 143), (1.5, -19.5, 130), (-9.5, -21.0, 117), (-19.0, -14.5, 107), (-23.5, -4.0, 101)]
    q, G = echarpe(k, P, [6.5, 8.0, 7.6, 6.2, 5.4, 6.4, 8.4, 8.6, 7.0, 5.0], 4.3, "lagon", "fil", 6, 1.15, 2, n=42, m=23, nu=21, nv=36, lisser=2)
    o.append(q)
    # Le pan qui retombe de la hanche droite
    a = -1.30
    p = J_(a, 101, 3.2)
    n = A3(math.sin(a), -math.cos(a), 0)
    e = np.cross(A3(0, 0, 1), n)
    q, _ = echarpe(k, [p + (0, 0, 3), p + n * 1.5 + (0, 0, -8), J_(a - .04, 80, 5.2), J_(a - .10, 58, 5.8), J_(a - .14, 40, 6.2)], [3.2, 5.0, 7.0, 8.6, 9.4], 1.0, "lagon", "fil", 4, 1.3, 1, n=20, m=15, t="skirt", dedans=tuple(p - n * 26 - (0, 0, 30)), wave=lambda P: .45 * np.clip((100 - P[:, 2]) / 60, 0, 1) ** 1.3, tours=1, nu=13, nv=16, ourlet=lambda u: 5.0 * u)
    o.append(q)
    L = noue(p + n * 1.2 + (0, 0, 1.5), n, (0, 0, 1), "lagon2", 1.9, (8, 6), "pelvis")
    o += L if isinstance(L, list) else [L]
    # Broche de nacre a l'epaule
    c = A3(12.4, -10.2, 147.4)
    c = repousse(k, c[None, None], 6.6, 3, 0)[0, 0]
    o += tags(tourne([coquille(6.2, "nacre", "corail", 9, 1.18, .34, (0, 0), .6, .5, 9, dents=.08)], c - A3(0, -1, 0) * .4 + (0, 0, 2.6), (1, 0, 0), (-.25, -.25, -1), (.25, -1, .25)), "chest")
    o.append(tag(cauri(c + (0, -2.6, -.2), (.2, -1, .2), (0, 0, 1), 1.6, A3(.95, .50, .36)), "chest"))
    # Colliers : gros lei de coquillages qui cache la base du cou, dents et cauris
    TH = np.linspace(-PI, PI, 41)[None]
    zc = 147.8 - 1.5 * np.cos(TH)
    G = enroule(tv, D, (0, 0, 100), (0, 0, 200), TH, (zc - 100) / 100, 1.1, 24, .6)[0]
    for i in range(40):
        n = unit((G[i] - (0, 1, G[i][2])) * (1, 1, 0) + (0, 0, .5))
        o.append(tag(cauri(G[i] + (0, 0, .3 * (-1) ** i), n, unit(G[i + 1] - G[i]) if i % 2 else (0, 0, 1), 1.75, (None, A3(.96, .56, .42), None, A3(.20, .62, .66))[i % 4]), "neck"))
    t = np.linspace(-1, .34, 19)                                                     # collier de dents : il passe sous le drape
    P = np.array([av(12.0 * math.sin(x * PI / 2), 149.0 - 8.4 * math.cos(x * PI / 2) ** .8, 1.3) for x in t])
    o.append(graines(P, .85, (A3(.10, .46, .52), A3(.80, .70, .50), A3(.05, .22, .30)), seed=4, t="chest"))
    for i in range(4, 17, 2):
        l = 5.4 - .25 * abs(i - 13)
        o.append(tag(net(pointe([P[i] + (0, -.4, 0), P[i] + (0, -1.6, -l * .5), P[i] + (.2, -2.6, -l)], .95, .05, "os_", 6, 4, None, [.8, 1, .04]), 16), "chest"))
    return J_


def membres(o, k):
    def dessin_(L):
        def f(t):
            A = np.zeros_like(t.A)
            for z0, z1, ge, n in L:
                A = np.maximum(A, frise(t, z0, z1, ge, n))
            t.pose(ENCRE, A * .92)
        return f
    HA = [(-12, -11.2, "plein", 1), (-10.8, -6.0, "lames", 9), (-5.4, -4.6, "plein", 1), (-4.0, .2, "dents", 9), (.8, 1.4, "plein", 1), (2.0, 5.2, "chevron", 9), (5.8, 6.4, "plein", 1)]
    BA = [(-9.4, -8.6, "plein", 1), (-8.0, -4.6, "dents_", 8), (-4.0, .6, "losange", 6), (1.2, 1.8, "plein", 1), (2.4, 6.2, "dents", 8)]
    q = [q_ for q_ in o if q_.name.startswith("peau_h")][0]
    tatoue(q, k.a, k.b, "haut_l", dessin_(HA))
    tatoue(q, k.b, k.c, "bas_l", dessin_(BA))
    tatoue(q, k.b * (-1, 1, 1), k.c * (-1, 1, 1), "bas_r", dessin_(BA))
    for s in (1, -1):
        o.append(main_(k, s, teint=TEINT, ratio=.55))
    TH = np.linspace(-PI, PI, 21)
    for c_, L in (("l", ((.10, "c"), (.16, "g"), (.22, "c"))), ("r", ((.12, "g"), (.18, "c")))):
        for i, (t, ty) in enumerate(L):
            P = enroule(k.vb, k.A, k.c, k.b, TH[None], np.full((1, 21), t) + .015 * np.sin(TH + i), .9, 20, 0)[0]
            P[-1] = P[0]
            if ty == "g":
                k.membre(graines(P, 1.05, (A3(.10, .52, .58), A3(.84, .72, .52), A3(.95, .50, .36)), seed=i), "lowerarm_l", c_)
            else:
                k.membre(net(tube(P, .85, 6, M["corde"]), 34), "lowerarm_l", c_)
                for j_ in range(0, 20, 3):
                    n = unit(P[j_] - P[:-1].mean(0))
                    k.membre(cauri(P[j_] + n * .7, n, unit(k.b - k.c), 1.35), "lowerarm_l", c_)
    P = np.concatenate([enroule(k.vb, k.A, k.b, k.a, TH[None], np.full((1, 21), .40 + .035 * i), 1.0, 20, 0)[0][:-1] for i in range(3)])
    k.membre(net(tube(P, .80, 5, M["corde"]), 34), "upperarm_l", "r")                # corde de peche au bras droit
    # Jambes et pieds nus, bracelets de cheville
    o.append(chairm_(k, CUISSE + TIBIA, lambda p: (p[:, 2] < 92) & (p[:, 2] > 11), TEINT, "auto", .30, nom="jambes"))
    q = chairm_(k, PIED, lambda p: p[:, 2] < 14, TEINT, "auto", .34, nom="pieds")
    o.append(q)
    tatoue([q_ for q_ in o if q_.name.startswith("jambes")][0], k.g * (-1, 1, 1), k.p * (-1, 1, 1), "mollet_r", dessin_([(-14, -13.2, "plein", 1), (-12.6, -7.0, "lames", 9), (-6.4, -5.6, "plein", 1), (-5.0, .0, "dents", 9), (.6, 1.2, "plein", 1), (1.8, 6.4, "losange", 7), (7.0, 7.6, "plein", 1)]))
    vj = k.vj
    for i, (z, ty) in enumerate(((11.5, "c"), (14.0, "g"), (16.4, "c"))):
        P = enroule(vj, k.L, k.p, k.g, TH[None], ((z + .5 * np.sin(TH + i) - k.p[2]) / (k.g[2] - k.p[2]))[None], .9, 18, 0)[0]
        P[-1] = P[0]
        if ty == "g":
            k.membre(graines(P, 1.15, (A3(.10, .52, .58), A3(.84, .72, .52), A3(.95, .50, .36)), seed=i), "calf_l")
        else:
            k.membre(net(tube(P, .82, 6, M["corde"]), 34), "calf_l")
    for y0 in (-9.0, -4.6):                                                          # lien de corde sur le pied
        k.membre(tailler(plaque(vj, k.L, .12, .95, np.maximum(np.abs(vj.Y - y0 + .35 * vj.Z - .3 * (vj.X - 14)) - .75, 1.4 - vj.Z), "corde", 420, .3), 2.4, .3), "foot_l")


def epaules(o, k):
    """A droite, trois grandes coquilles l'une sur l'autre, cousues sur un bout de filet ; a gauche, le noeud du drape."""
    a = k.a * (-1, 1, 1)
    L = []
    for i, (dx, dz, R, m_, tr, el) in enumerate(((-3.0, 1.6, 13.0, "nacre", "filb", -.62), (0.5, 4.6, 12.0, "corail", "fil", -.40), (4.2, 7.0, 10.0, "nacre", "filb", -.16))):
        y = unit(A3(-1, -.12, el))
        z = unit(A3(el * .9, -.10, 1))
        L += tourne([coquille(R, m_, tr, 9, 1.22, .40, (R * .25, R * .42), .7, .6, 11, dents=.07)], a + (dx, .5, dz), np.cross(y, z), y, z)
        c = a + (dx, .5, dz) + y * R * .16 + z * 2.2
        L.append(cauri(c, z, y, 1.9))
    for i in range(7):                                                               # franges de cordes et de cauris
        x = (i - 3) / 3
        p = a + A3(-11.5 + 2.4 * x * x, .5 + 9.5 * x, -5.6 - 1.5 * x * x)
        l = 7 + 3 * (i % 2)
        L.append(net(tube([p, p + (-.8, 0, -l * .5), p + (-.4, 0, -l)], .30, 4, M["corde"]), 30))
        L.append(cauri(p + (-.4, 0, -l), (-1, x * .6, 0), (0, 0, 1), 1.4))
    o += tags(L, "pad_r")


def hanches(o, k, tv, D, J_):
    """Ceinture de corde tressee, conque geante a gauche dans son filet, flotteurs de verre et filet de peche dans le dos."""
    A = np.linspace(-PI, PI, 41)
    P = np.array([J_(a, 103.0 - 1.2 * math.cos(a), 2.3) for a in A])
    P[-1] = P[0]
    o += corde_tour(P, 2.1, PAILLE, PAILLEC, 40, 3, lambda p: unit((p - (0, -1, p[2])) * (1, 1, 0)), "pelvis", 2)
    P2 = P + np.array([unit((p - (0, -1, p[2])) * (1, 1, 0)) for p in P]) * .2 - (0, 0, 3.6)
    o.append(tag(net(tube(P2, .75, 5, M["filb"]), 34), "pelvis"))
    c = J_(.02, 102.0, 5.2)                                                          # boucle : disque de nacre et vague
    o += tags(cabochon(tuple(c), 4.4, 4.4, "nacre", "vert_g", (0, -1, 0), 1.2, 18, 1.0), "pelvis")
    o += tags(tourne([coquille(3.6, "corail", "fil", 7, 1.15, .34, (0, 0), .45, .4, 7, dents=.08)], c + (0, -1.4, -1.9), (1, 0, 0), (0, 0, 1), (0, -1, 0)), "pelvis")
    # Filet de peche sur la hanche arriere
    w = lambda P: .40 * np.clip((104 - P[:, 2]) / 70, 0, 1) ** 1.4
    L, B_ = filet_sur(J_, (2.05, 4.35), (99, 62), 9, 5, .42, "corde", 1.0, "skirt", w, bas=lambda u: 9.0 * math.sin(u * PI))
    o += L
    for i, p in enumerate(B_[1:-1]):
        n = unit((p - (0, -1, p[2])) * (1, 1, 0))
        if i % 2:
            o.append(tag(cauri(p + n * .6 - (0, 0, 1.4), n, (0, 0, 1), 1.8), "skirt", w))
        else:
            o.append(tag(net(tube([p + n * .5, p + n * .7 - (0, 0, 1.2), p + n * .5 - (0, 0, 3.4)], [.7, 1.15, .8], 6, M["vert_g"]), 24), "skirt", w))
    # Trois flotteurs de verre dans leurs cordes
    for i, (a, z, r, m_) in enumerate(((2.62, 88.0, 6.6, "verre"), (3.36, 81.0, 7.6, "verre2"), (4.05, 90.0, 5.8, "verre"))):
        n = A3(math.sin(a), -math.cos(a), 0)
        c = J_(a, z, r + 1.2)
        L = [net(H.blob(tuple(c), (r, r, r), m_, sub=3), 60)]
        e = np.cross(n, (0, 0, 1))
        b = np.linspace(0, TAU, 21)
        for q in (0, 1, 2):
            d = n * math.cos(q * PI / 3) + e * math.sin(q * PI / 3)
            L.append(net(tube([c + d * math.cos(x) * (r + .3) + A3(0, 0, 1) * math.sin(x) * (r + .3) for x in b], .42, 4, M["corde"]), 34))
        L.append(net(tube([c + (n * math.cos(x) + e * math.sin(x)) * (r + .35) for x in b], .46, 4, M["corde"]), 34))
        L += [net(H.blob(tuple(c + (0, 0, r + .5)), (1.4, 1.4, 1.0), "corde", sub=2), 30), net(tube([c + (0, 0, r + .5), c + (0, 0, r + 4) - n * r * .5, J_(a, 101, 2.2)], .55, 5, M["corde"]), 34)]
        o += tags(L, "pelvis")
    # La conque geante
    a = 1.42
    n = A3(math.sin(a), -math.cos(a), 0)
    c = J_(1.25, 80.5, 15.0) + (0, -3.0, 0)
    ex, ey, ez = repere_((-.16, .30, .94), (.70, -.71, .08))
    Cq = conque(12.6, 4.2, 22, 8, pic=.34, d0=A3(.86, .30, .22), d1=A3(1.0, .72, .56))
    A_ = [cerceau(Cq, z) for z in (4.6, -13.0)]                                 # harnais de corde qui epouse la coquille
    H_ = [net(tube(P_, .60, 5, M["corde"]), 34) for P_ in A_]
    n_ = len(A_[0]) - 1
    haut_ = np.array([[0, 0, 13.0 + .6]])
    for i in (4, 13, 20):                                                           # derriere et de cote : l'ouverture reste libre
        H_.append(net(tube(np.linspace(A_[0][i], A_[1][i], 5) + (A_[0][i] * (1, 1, 0) / np.linalg.norm(A_[0][i][:2])) * np.array([0, 2.2, 2.6, 1.6, 0])[:, None], .48, 5, M["corde"]), 34))
        for q_ in A_[:2]:
            H_.append(net(H.blob(tuple(q_[i]), (1.1, 1.1, 1.1), "corde", sub=1), 30))
    B4 = [c + ex * A_[0][i][0] + ey * A_[0][i][1] + ez * A_[0][i][2] for i in (4, 11, 18, 25)]
    L = tourne(Cq + H_, c, ex, ey, ez)
    for p, a2 in ((max(B4, key=lambda v: v[2] - .3 * v[1]), a + .20), (max(B4, key=lambda v: v[2] + .3 * v[1]), a - .30)):
        q = J_(a2, 102, 2.6)
        L.append(net(tube([p, (p + q) / 2 + n * 1.5, q], .85, 6, M["corde"]), 34))
    o += tags(L, "pelvis")


if __name__ == "__main__":
    recule(1.14, 6)
    principal2(globals())
