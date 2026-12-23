"""Dorian, le Spectre des Coulisses : assassin de Noctaine, prince de theatre mort en scene, visage de platre, couronne de carton (voir CHAMPIONS_60.md, 58).

Lancer : pool.ps1 'h_dorian:croquis58' | 'h_dorian:champion58' | 'h_dorian:arme58'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot55 import *

brancher(sys.modules[__name__])
_coque = bd._coque
SQUELETTE = "Manny"
TEINT = (.520, .550, .610)
JAIS, NUIT, BLEU = A3(.022, .028, .050), A3(.045, .085, .230), A3(.270, .580, 1.0)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    for n, c in (("carton_o", (.620, .400, .095)), ("carton_b", (.290, .200, .115)), ("papier", (.62, .58, .46)), ("fil", (.4, .42, .5))):
        if n not in M:                                                             # l'arme seule, sans les matieres du costume
            mk(n, c, .5, 0.0, lo=.5, hi=1.7, edge=1.7, scale=.05, ao=6, bump=.08, cavity=.9, genre=None)
    acier_("argent_d", (.270, .300, .370), rough=.30, lo=.5, hi=1.7)
    acier_("acier_d", (.060, .068, .100), rough=.30, lo=.5, hi=2.0)
    braise_("spectre", (.060, .260, 1.0))
    braise_("spectre_b", (.420, .720, 1.0))
    mk("verre_n", (.010, .016, .042), .06, .30, lo=.35, hi=3.0, edge=3.0, scale=.05, ao=3, bump=.0, cavity=.6, genre=None)
    mk("cuir_d", (.050, .046, .062), .45, 0.0, lo=.55, hi=1.9, edge=1.8, scale=.08, ao=4, bump=.08, cavity=.9, genre=None)
    for n, c in (("tranchant", (.72, .76, .84)), ("argent_d", (.48, .52, .62)), ("acier_d", (.14, .16, .22)), ("spectre", (.22, .50, 1)), ("spectre_b", (.60, .84, 1)), ("verre_n", (.045, .06, .12)), ("cuir_d", (.12, .11, .15))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ L'arme
def epee_noire():
    """Epee de theatre devenue vraie : garde en carton dore qui s'effrite, lame de nuit fendue en deux, le bout parti en eclats."""
    L = []
    poignee(L, -10.0, 8.6, 1.60, "cuir_d", "argent_d", 1.5, .90, True)
    bagues(L, [(-11.0, 1.1, 2.4), (9.6, 1.1, 2.5)], "carton_o")
    # Pommeau : un croissant de lune decoupe au canif, une etoile de verre dedans
    a = np.linspace(-2.3, 2.3, 21)
    C = np.stack([0 * a, np.sin(a) * 4.6, -17.2 - np.cos(a) * 4.6 * -1 * -1], 1)
    L += tranche(C, [(0, .05), (.5, 1.35), (1, .05)], [(0, .05), (.5, 1.35), (1, .05)], 1.6, [(-1, .6, "carton_b"), (-.7, 1, "carton_o"), (.7, 1, "carton_o"), (1, .6, None)], 26, angle=18)
    L += [net(q, 12) for s in (1, -1) for q in cabochon((s * .9, 0, -16.8), 1.7, 1.7, "spectre", "argent_d", (s, 0, 0), .8, 8, .32)]
    L.append(net(tube([(0, 0, -11.6), (0, 0, -15.4)], [1.1, 1.3], 8, M["carton_o"]), 18))
    # Coquille de souffleur : un eventail cannele qui protege la main, un morceau a manque
    n, m = 8, 49
    r, b = np.linspace(0, 1, n)[:, None], np.linspace(0, TAU, m)[None, :-1]
    arr = np.interp(b, [0, 1.0, 1.10, 1.9, 2.0, TAU], [1, 1, .70, .62, 1, 1])
    R = (2.0 + 7.6 * r * arr) * (1 + .06 * np.abs(np.cos(b * 6)) * r)
    G = np.stack([np.cos(b) * R * .74, np.sin(b) * R, 11.2 + 5.2 * r ** 1.8 * arr - .55 * np.abs(np.sin(b * 6)) * r - 1.2], 2)
    L.append(net(coque(G, "carton_o", "carton_b", (0, 0, 40), .75, .5, .2, .12, 0, 48, 7, True, (0, 1, 0, 0), True, doublure="carton_b", angle=22), 22))
    # Quillons : deux rideaux roules, tires par une cordeliere
    for s in (1, -1):
        C = [(0, s * 2.0, 13.0), (0, s * 8.0, 13.6), (0, s * 14.0, 16.0), (0, s * 18.4, 21.0)]
        L += tranche(C, [(0, 2.0), (.5, 1.7), (.85, 1.2), (1, 0)], [(0, 2.0), (.5, 1.7), (.85, 1.2), (1, 0)], [(0, 1.9), (.6, 1.4), (1, .1)], [(-1, .35, "carton_o"), (-.35, .92, "carton_b"), (-.12, 1.05, "carton_o"), (.45, 1, "carton_o"), (1, .35, None)], 18, angle=16)
        for t, w in ((.30, 1.0), (.62, .85)):
            p = spline(C, 40)[int(39 * t)]
            L.append(bague_(p, [(1.5 * w, -.6), (2.5 * w, -.4), (2.5 * w, .4), (1.5 * w, .6), (1.5 * w, -.6)], "argent_d", 10, (0, s, .25), 18))
    P = [(0, -5.6, 12.2), (0, -9.6, 7.0), (0, -9.8, -2.0), (0, -6.0, -10.5), (0, -1.6, -12.6)]      # arc de jointure
    L += tranche(P, [(0, .8), (.5, 1.15), (1, .8)], [(0, .8), (.5, 1.15), (1, .8)], [(0, 1.3), (.5, 1.7), (1, 1.1)], [(-1, .5, "argent_d"), (-.2, 1, "carton_o"), (1, .5, None)], 20, angle=20)
    # Talon de lame
    L.append(tailler(poutre([(0, 0, 12.4), (0, 0, 16.0), (0, 0, 21.0)], [4.6, 5.0, 4.4], [1.7, 1.9, 1.5], "argent_d", (1, 0, 0), 3, 10, 8, 18), 2.6, .5, 14))
    # Deux lames de verre noir, un voile de lumiere entre les deux
    for s in (1, -1):
        C = [(0, s * 2.65, 18), (0, s * 2.9, 40), (0, s * 2.45, 66), (0, s * 1.8, 92), (0, s * 1.0, 104 if s > 0 else 112)]
        ext = [(0, 2.0), (.08, 2.9), (.12, 2.0), (.5, 1.9), (.9, 1.5), (1, .2)]
        int_ = [(0, 1.5), (.5, 1.4), (.9, 1.0), (1, .2)]
        wa, wb = (ext, int_) if s > 0 else (int_, ext)
        co = [(-1, 0, "verre_n"), (-.45, .8, "verre_n"), (.10, 1, "acier_d"), (.40, .72, "tranchant"), (1, 0, None)]
        if s < 0:
            co = [(-1, 0, "tranchant"), (-.40, .72, "acier_d"), (-.10, 1, "verre_n"), (.45, .8, "verre_n"), (1, 0, None)]
        L += tranche(C, wa, wb, [(0, 1.5), (.6, 1.15), (1, .35)], co, 40, angle=10)
    L += tranche([(0, 0, 18), (0, 0, 50), (0, 0, 84), (0, 0, 106)], [(0, 1.5), (.6, 1.1), (1, .1)], [(0, 1.5), (.6, 1.1), (1, .1)], [(0, .5), (1, .2)], [(-1, .3, "spectre"), (-.35, 1, "spectre_b"), (.35, 1, "spectre"), (1, .3, None)], 24, angle=30)
    for z, t in ((33, .25), (55, -.3), (77, .3), (95, -.2)):                         # agrafes d'argent qui tiennent les deux moities
        L += [net(q, 16) for q in tranche([(0, -2.6, z - t * 4), (0, 2.6, z + t * 4)], .75, .75, 2.1, [(-1, .5, "argent_d"), (0, 1, "argent_d"), (1, .5, None)], 6, angle=18)]
    g = np.random.default_rng(6)
    for i, (y, z, l, w) in enumerate(((-1.0, 116.5, 8.0, 1.9), (.9, 109.5, 6.0, 1.5), (.2, 125.0, 6.5, 1.4), (1.6, 119.0, 3.6, .9), (-2.2, 125.5, 3.4, .8), (-.4, 131.5, 4.2, .9))):      # eclats qui flottent encore a leur place
        d = unit(A3(g.uniform(-.1, .1), g.uniform(-.25, .25), 1))
        c = A3(g.uniform(-.6, .6), y, z)
        L += tranche([c - d * l * .5, c, c + d * l * .5], [(0, .1), (.4, w), (1, 0)], [(0, .1), (.6, w), (1, 0)], [(0, .2), (.5, .9), (1, .1)], [(-1, 0, "tranchant"), (-.3, .8, "verre_n"), (.3, .8, "spectre"), (1, 0, None)], 6, angle=10)
    # Etiquette de l'accessoiriste
    a_ = A3(1.4, 1.2, -13.0)
    L.append(net(tube(spline([a_, a_ + (.8, 2.0, -3.5), a_ + (.6, 3.2, -6.5)], 8), .16, 4, M["fil"]), 0))
    L += tranche([a_ + (.6, 3.2, -6.3), a_ + (.7, 3.8, -8.0), a_ + (.9, 5.0, -12.2)], [(0, .7), (.3, 1.8), (1, 1.8)], [(0, .7), (.3, 1.8), (1, 1.8)], .30, [(-1, 1, "papier"), (0, 1, "papier"), (1, 1, None)], 6, angle=24)
    return L


arme_seule = epee_noire


# ------------------------------------------------------------------ La tete
def volute(P, w, c0=NUIT, c1=BLEU, lueur=1.0, n=14, vr=1.6, ep=.45, larg=(.25, .85, 1.0, .80, .50, .22, .02), dehors=None, axe=None):
    """Une langue de fumee : large et sombre a la racine, mince et lumineuse au bout."""
    return meche4(P, w, np.asarray(c0), np.asarray(c1), n, larg, dehors, axe, ep, vr, "crin", lueur)


def crosse(p, d, l, tour_=1.0, r=.22, cote=(1, 0, 0)):
    """Trajet qui part de p vers d et finit en crosse."""
    p, d = np.asarray(p, float), unit(d)
    s = unit(np.cross(d, cote)) * np.sign(tour_)
    P = [p + d * l * t + s * l * .10 * math.sin(t * 5) for t in np.linspace(0, .72, 5)]
    c = P[-1] + s * l * r
    for b in np.linspace(.5, 3.6 * abs(tour_), 6):
        P.append(c - s * math.cos(b) * l * r * (1 - .13 * b) + d * math.sin(b) * l * r * (1 - .13 * b))
    return P


def couronne():
    """Couronne de carton dore : sept pointes au canif, une pliee, une arrachee, fausses pierres, et un vrai saphir venu on ne sait d'ou."""
    c, ax = E0 + A3(0, 2.0, 6.7), unit(A3(.13, .16, 1))
    e2 = unit(np.cross(ax, (1, 0, 0)))
    e1 = np.cross(e2, ax)
    m = 71
    b, w = np.linspace(0, TAU, m)[None, :-1], np.linspace(1, 0, 8)[:, None]
    k = b * 7 / TAU
    i_ = np.floor(k)
    tri = 1 - np.abs((k % 1) * 2 - 1)
    ht = 3.0 + tri * np.where(i_ == 4, 1.6, np.where(i_ == 0, 8.4, 6.6)) + np.where(i_ == 4, .8 * np.sin(k * 40), 0)
    H_ = ht * w
    R = 9.7 + H_ * .12 + .20 * np.sin(b * 3 + 1)
    plie = (i_ == 6) * np.clip(H_ - 5.0, 0, 9)                                   # la pointe qui casse vers le dehors
    R, H_ = R + plie * 1.0, H_ - plie * 1.35
    G = c + ax * H_[..., None] + e1 * (np.sin(b) * R)[..., None] - e2 * (-np.cos(b) * R * 1.06)[..., None] * -1
    if (G[0, 0] - c)[1] > 0:                                                    # le devant au bon endroit
        G = c + ax * H_[..., None] + e1 * (np.sin(b) * R)[..., None] + e2 * (-np.cos(b) * R * 1.06)[..., None] * -1
    L = [coque(G, "carton_o", "carton_b", tuple(c), .55, .35, .10, .06, 0, m - 1, 7, True, (1, 1, 0, 0), True, doublure="carton_b", angle=20)]
    at = lambda bb, h, o: c + ax * h + (G[0, int(bb / TAU * (m - 1)) % (m - 1)] * 0) + e1 * math.sin(bb) * (9.7 + h * .12 + o) + (unit((G[-1, 0] - c) - ax * ((G[-1, 0] - c) @ ax))) * math.cos(bb) * (9.7 + h * .12 + o) * 1.06
    for h in (.55, 2.5):
        L.append(net(tube([at(x, h, .55) for x in np.linspace(0, TAU, 45)], .24, 5, M["argent_d"]), 22))
    for j_ in range(7):
        bb = (j_ + .5) * TAU / 7
        p = at(bb, 1.55, .60)
        n = unit((p - c) - ax * ((p - c) @ ax))
        if j_ == 0:
            q0 = at(bb, 4.6, .5)
            L += [net(q, 10) for q in cabochon(tuple(q0), 1.25, 1.75, "spectre", "argent_d", tuple(n), .9, 8, .30)]
        if j_ != 2:
            L += [net(q, 10) for q in cabochon(tuple(p), .85, .75, ("papier", "verre_n", "papier", "satinb", "verre_n", "satinb", "verre_n")[j_], "carton_b", tuple(n), .5, 6, .2)]
    return L, at


def coiffure(v):
    r = np.random.default_rng(58)
    cap = v.nu - 1.2
    T = [tag(tailler(crane_cheveux(v, JAIS, 6.9, 1.7, -7.4, .8, .8, 4.5, gonfle=.7, faces=2500), 2.2, .8), "head")]
    K = []
    for i in range(30):                                                            # tout est coiffe en arriere, en vagues
        x = -.95 + 1.9 * i / 29
        K.append([(x * .74, -1.0, .52 + .20 * (1 - x * x)), (x * .92, -.35, .95), (x * .98, .40, .72), (x * .80, .95, .10), (x * .62, 1.0, -.45)])
    T += peignees(v, cap, K, JAIS * 1.5, NUIT, 1.35, 8, larg=(.2, .9, 1.1, 1.0, .5), ep=.46, l0=.25, l1=1.5, n=9, vr=.3)
    for i in range(26):                                                            # les pointes flottent comme sous l'eau
        a = PI + (-1.42 + 2.84 * i / 25)
        s, y = math.sin(a), -math.cos(a)
        q = sur_crane(v, cap, [(s * .9, y * .9, .45), (s * .97, y * .97, -.05)], .5, 1.4, n=4)
        out = unit(A3(s, y, 0))
        l = r.uniform(5.5, 10.0) * (.62 + .38 * max(0, y))
        z = -.75 + .5 * r.random()
        p = q[-1]
        P = np.vstack([q, [p + out * l * .16 + (0, 0, z * l * .55 - .6), p + out * l * .38 + (r.uniform(-1, 1), 0, z * l * .95 - 1.0), p + out * l * .74 + (r.uniform(-1.5, 1.5), 0, z * l * .95 - .2)]])
        T.append(tag(meche4(P, 1.25 * r.uniform(.7, 1.3), JAIS * r.uniform(1, 2.2), BLEU * r.uniform(.45, .9), 12, (.3, 1, 1.05, .85, .45, .03), ep=.45, vrille=r.uniform(-.9, .9), lueur=.55), "head"))
    for x, l, w in ((1.6, 8.5, .85), (2.6, 6.2, .65)):                             # une meche rebelle, tres etudiee
        T.append(tag(meche4([e0(x * .4, -5.0, 9.5), e0(x * 1.0, -8.2, 8.0), e0(x * 1.5 + .4, -9.0, 9.0 - l * .55), e0(x * 1.25, -8.8, 9.6 - l)], w, JAIS * 1.6, NUIT * 1.5, 9, (.4, 1, .9, .5, .03), ep=.5), "head"))
    return T


def tete(k):
    F = dict(pommette=(.35, -.40, .10), joue=(-.75, .45, 0), angle=(.75, .10, -.35), menton=(0, -.45, -.55), menton2=(.55, -.10, -.35), tempe=(-.1, 0, 0), nez=(0, -.35, .15), base_nez=(-.10, -.20, .10), aile=(-.18, 0, .10), racine=(-.05, -.35, 0), arcade=(.10, -.45, -.10), bouche=(.20, -.10, 0), levre=(0, -.20, .05),
             coin_ext=(.10, 0, .15), coin_int=(0, 0, -.05), front=(0, -.10, .45), cote=(-.20, 0, 0))
    no, pl = (.075, .090, .150), (.330, .350, .420)
    v, T = tete4(k, TEINT, F, 9500, 1.0, iris=(.16, .48, 1.0), iris_g=(.45, .80, 1.0), sourcil=(.020, .024, .042), levres=(.210, .110, .160), fard=(.060, .075, .150), cils=True, fronce=.12, epais=1.05, regard=(0, .02),
                 marques=[([(-3.2, 9.0), (-2.4, 6.4), (-3.9, 4.2), (-3.5, 2.2)], [.07, .11, .10, .04], no, .95, False), ([(-3.7, -1.2), (-4.4, -3.0), (-3.4, -4.6), (-4.3, -6.6), (-3.7, -8.8)], [.05, .11, .10, .10, .03], no, .95, False),
                          ([(-4.4, -3.0), (-5.8, -3.5), (-6.8, -2.7)], [.09, .07, .02], no, .9, False), ([(-3.4, -4.6), (-2.3, -5.1), (-1.5, -4.7)], [.08, .05, .01], no, .9, False), ([(-3.9, 4.2), (-5.6, 4.7), (-6.9, 3.8)], [.09, .08, .03], no, .9, False),
                          ([(4.9, 8.0), (4.2, 6.3), (5.3, 4.6)], [.06, .07, .02], no, .85, False), ([(5.3, -5.4), (4.2, -7.2), (4.6, -9.2)], [.02, .08, .03], no, .85, False), ([(4.2, -7.2), (2.6, -8.1), (1.2, -7.7)], [.07, .05, .01], no, .85, False),
                          ([(3.35, -1.5), (3.30, -3.3), (3.20, -5.0)], [.16, .13, .02], (.030, .040, .090), .9, False),
                          ([(2.4, -2.8), (3.5, -3.8), (4.2, -5.0)], [.02, .10, .02], pl, .5, True)])
    T += coiffure(v)
    L = []
    sur = lambda P, o: np.array([v.onto(v.nu, [tuple(e0(x, -30, z))], (0, -1, 0), o)[0] for x, z in P])
    for P, W in (([(-3.0, 8.4), (-2.4, 6.4), (-3.15, 5.3), (-3.9, 4.2)], (.04, .13, .15, .06)), ([(-4.1, -2.3), (-4.4, -3.0), (-3.4, -4.6), (-4.3, -6.6), (-3.9, -8.0)], (.05, .16, .15, .13, .03)), ([(-4.4, -3.0), (-5.6, -3.4), (-6.5, -2.9)], (.13, .10, .03)), ([(4.8, -6.2), (4.2, -7.2), (3.0, -7.9)], (.03, .10, .02))):
        Q = spline(sur(P, .02), 14)
        L.append(net(tube(Q, np.interp(np.linspace(0, 1, 14), np.linspace(0, 1, len(W)), W), 5, M["spectre_b"]), 0))
    x, y, z = v.X - E0[0], v.Y - E0[1], v.Z - E0[2]
    for poly, m_, a, b, d_ in (([(-4.2, 3.6), (-5.3, 5.0), (-6.6, 4.6), (-7.4, 3.0), (-6.3, 2.3), (-5.2, 2.6)], "spectre", -.10, .08, 0), ([(-4.2, 3.6), (-5.3, 5.0), (-6.6, 4.6), (-7.4, 3.0), (-6.3, 2.3), (-5.2, 2.6)], "platre", .02, .32, 1)):
        r_ = poly2(x, z, poly)
        r_ = np.maximum(r_ if not d_ else np.maximum(-r_, r_ - .42), y - 3.0)      # le trou de la tempe, et l'epaisseur du platre autour
        L.append(net(plaque(v, v.nu, a, b, r_.astype(np.float32), m_, 420, .06), 12 if d_ else 0))
    L += couronne()[0]
    for s in (1, -1):                                                              # l'elastique
        P = [e0(s * 8.6, 1.4, 6.6), e0(s * 8.1, .4, 2.0), e0(s * 7.5, -.8, -4.0), e0(s * 5.4, -2.6, -10.2), e0(0, -4.2, -13.0)]
        L.append(net(tube(spline(P, 14), .13, 4, M["sombre"]), 0))
    T += tags(L, "head")
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le costume
def fraise_(o):
    """Grand col de theatre dresse derriere la tete, tuyaute, dechire a droite ; le bout des dents s'en va en lumiere."""
    n, m = 10, 91
    v, u = np.linspace(1, 0, n)[:, None], np.linspace(0, 1, m)[None]
    a = 1.02 + (TAU - 2.04) * u
    q = pli(u * PI * 34, .8)
    man = np.interp(u, [0, .10, .13, .20, .24, .31, .35, .60, .64, .67, .71, 1], [1, 1, .62, .55, .98, 1, 1, 1, .70, .76, 1, 1])
    k = v * man
    dent = 1.3 * np.abs((u * 17) % 1 - .5) * 2 * v ** 3
    R = 7.4 + (8.8 + 2.6 * np.sin(u * PI)) * k ** .85 - dent
    Z = 149.6 + (12.5 + 6.0 * np.sin(u * PI)) * k ** 1.25 + q * (.25 + 1.05 * k) - dent * .8
    G = np.stack([np.sin(a) * R, 1.6 - np.cos(a) * R + 2.0 * k, Z], 2)
    o.append(fixe(tag(coque(G, "dentelle", "argent_t", (0, -4, 176), .30, .55, .14, .10, 0, m - 1, 9, False, (1, 0, 0, 0), True, angle=26), "neck")))
    for i in range(5, 88, 8):                                                    # baleines d'argent
        o.append(tag(net(tube(G[::-1, i] + (0, .35, -.35), np.linspace(.26, .10, n), 4, M["argent_d"]), 0), "neck"))


def demi_cape(o):
    """Cape de prince jetee sur l'epaule gauche : l'horloge du quatrieme acte dans le dos, et le bas qui part en fumee."""
    haut, bas_ = 151.0, 40.0
    dc = dechire(22, 11, (0, 9.0), 6)
    our = lambda u: dc(u) + 26 * sstep(.30, .0, u) - 7 * np.exp(-((u - .62) / .12) ** 2)

    def f(u, v):
        x = u * 2 - 1
        W = 16.5 + 11.0 * v ** .9
        q = pli(x * PI * 3.6 + .6 + .8 * np.sin(x * 2.4) + .5 * v * np.sin(x * 5 + 2))
        z = haut - 5.5 * x * x * (1 - v) + (bas_ - haut + our(u)) * v
        y = 13.0 + 19.0 * v ** 1.3 - 9.5 * np.abs(x) ** 2.2 * (1 - .55 * v) + q * 1.35 * (.10 + .90 * v ** .8)
        return x * W + 5.0 + 4.0 * v, y, z
    vague = lambda P: np.clip((haut - P[:, 2]) / (haut - bas_), 0, 1) ** 1.4
    G = grille(f, 25, 58)
    o.append(tag(coque(G, "velours_c", "argent_t", (0, -20, 90), .5, 1.1, .18, .14, 0, 44, 19, False, (1, 1, 1, 1), True, doublure="satinb", fil=(.75, .4), angle=40), "cape", vague))
    centre_sur("velours_c", "horloge", G, .47, .43, 37.0, (.520, .640, .900), force=.95)
    g = np.random.default_rng(4)
    for i in range(17):                                                            # l'ourlet s'en va
        u = (i + .5) / 17
        p = bil(G, np.array([[u]]), np.array([[.985]]))[0, 0]
        l = g.uniform(13, 24)
        d = A3(g.uniform(-.25, .25), g.uniform(.10, .45), -1)
        o.append(tag(volute(crosse(p + (0, 0, 3.0), d, l, g.choice([-1, 1]) * g.uniform(.6, 1.0), .16, (0, 1, 0)), g.uniform(1.6, 2.7), NUIT * .7, BLEU * g.uniform(.7, 1.1), .9), "cape", vague))
    for i in range(3):                                                             # agrafe et cordeliere sur la poitrine
        P = [A3(17.0, -3.5, 149.5 - i * 1.3), A3(10.0, -13.0, 143.5 - i * 2.2), A3(-3.0, -16.8, 139.5 - i * 2.4), A3(-14.0, -10.5, 145.5 - i * 1.4), A3(-15.5, 4.0, 150.5 - i * .6)]
        if i < 2:
            o += tags([net(x, 24) for x in corde(P, .52, "argent_t", n=34, seg=5)], "chest")
    o += tags([net(q, 12) for q in cabochon((16.8, -5.6, 148.4), 2.6, 2.6, "spectre", "argent_d", (.55, -.75, .4), 1.0, 9, .4)], "chest")
    c = A3(16.8, -5.4, 148.4)
    for i in range(8):                                                             # l'agrafe est une etoile
        b = i * TAU / 8 + .2
        n = unit(A3(.55, -.75, .4))
        e1 = unit(np.cross(n, (0, 0, 1)))
        e2 = np.cross(n, e1)
        d = e1 * math.cos(b) + e2 * math.sin(b)
        o.append(tag(net(pointe([c + d * 2.0, c + d * 3.6, c + d * (5.6 if i % 2 else 4.2)], .85, .04, "argent_d", 6, 5, (tuple(n), .5)), 14), "chest"))


def jambe_fumee(k):
    """Sous le genou gauche il n'y a plus de jambe : une torsade de fumee qui en garde a peu pres la forme."""
    P = spline([k.g + (.2, .4, 16), k.g + (.2, .2, 4), k.g + (.4, .8, -12), k.p + (0, 1.0, 8), k.p + (.2, -2.0, -2.0), k.p + (.6, -4.0, -7.2)], 34)
    t = np.linspace(0, 1, 34)
    r = np.interp(t, [0, .2, .42, .70, .86, 1], [7.4, 6.2, 5.6, 3.3, 2.7, 1.5])
    b = np.linspace(0, TAU, 33)[None, :-1]
    tw = b + t[:, None] * 4.6
    R = r[:, None] * (1 + .17 * pli(tw * 3) + .08 * np.sin(tw * 5 + 1))
    G = np.stack([P[:, None, 0] + np.sin(b) * R, P[:, None, 1] - np.cos(b) * R, P[:, None, 2] + 0 * R], 2)[::-1]
    q = coque(G, "crin", None, tuple(P.mean(0)), .4, .3, .1, .1, 0, 32, 28, True, (0, 0, 0, 0), True, angle=26)
    V = getV(q)
    h = sstep(56, 8, V[:, 2])[:, None]
    C = NUIT * .55 * (1 - h) + (NUIT * 1.1 + BLEU * .50) * h
    cr = pli((np.arctan2(V[:, 0] - k.p[0], -(V[:, 1])) + 0) * 3)[:, None]
    set_col(q, "peint", np.concatenate([np.clip(C * (1 + .30 * cr), 0, 1), .60 * h * (.75 + .25 * cr)], 1).astype(np.float32))
    L = [q]
    g = np.random.default_rng(7)
    for i in range(17):                                                            # langues qui s'enroulent
        t0, b0, l = g.uniform(.05, .72), g.uniform(0, TAU), g.uniform(.24, .40)
        X = []
        for s in np.linspace(0, 1, 7):
            u = min(1.0, t0 + l * s)
            c = np.array([np.interp(u, t, P[:, a]) for a in range(3)])
            rr = np.interp(u, t, r) * (1.02 + .55 * s ** 2)
            bb = b0 + 3.0 * s
            X.append(c + A3(math.sin(bb) * rr, -math.cos(bb) * rr, 2.5 * s ** 2))
        L.append(volute(X, g.uniform(1.3, 2.4), NUIT * 1.1, BLEU * g.uniform(.6, 1), .8, 13, .5, .5, axe=tuple(k.g)))
    for i in range(5):                                                             # filets de lumiere qui montent dans la fumee
        t0, b0 = g.uniform(.22, .42), i * TAU / 5
        X = []
        for s in np.linspace(0, 1, 9):
            u = t0 + (.97 - t0) * s
            c = np.array([np.interp(u, t, P[:, a]) for a in range(3)])
            rr, bb = np.interp(u, t, r) * 1.20 + .25, b0 + 3.4 * s
            X.append(c + A3(math.sin(bb) * rr, -math.cos(bb) * rr, 0))
        L.append(net(tube(spline(X, 16), np.interp(np.linspace(0, 1, 16), [0, .3, .8, 1], [.03, .24, .30, .04]), 5, M["spectre_b" if i % 2 else "spectre"]), 0))
    for i in range(11):                                                            # au sol
        b0 = i * TAU / 11 + g.uniform(-.2, .2)
        d = A3(math.sin(b0), -math.cos(b0) * 1.15, 0)
        p = P[-1] + d * 1.2 + (0, 0, 2.0)
        l = g.uniform(8, 14) * (1.25 if d[1] < -.3 else 1)
        L.append(volute([p, p + d * l * .35 + (0, 0, .8), p + d * l * .75 + (0, 0, -.6), p + d * l * 1.0 + (0, 0, .8), p + d * l * .92 + (0, 0, 2.6), p + d * l * .74 + (0, 0, 2.6)], g.uniform(1.2, 1.9), NUIT * 1.6, BLEU * 1.15, 1.0, 13, .3, .5, dehors=(0, 0, 1)))
    return [tag(q, "calf_l") for q in L]


# ------------------------------------------------------------------ Le champion
def dessins():
    x, y, pl = plan2(1024)                                                         # l'horloge du quatrieme acte : minuit pile
    r, a = np.hypot(x, y), np.arctan2(x, y)
    A = np.maximum(pl(np.abs(r - .90) - .030), pl(np.abs(r - .78) - .010))
    k = (a / TAU * 12) % 1
    k = np.minimum(k, 1 - k) * TAU / 12 * r
    A = np.maximum(A, pl(np.maximum(k - .022, np.abs(r - .69) - .055)))
    k = (a / TAU * 4) % 1
    k = np.minimum(k, 1 - k) * TAU / 4 * r
    A = np.maximum(A, pl(np.maximum(k - .042, np.abs(r - .67) - .085)))
    A = np.maximum(A, pl(poly2(x, y, [(-.012, -.14), (-.085, .20), (0, .60), (.085, .20), (.012, -.14)])))      # les deux aiguilles, l'une sur l'autre
    A = np.maximum(A, pl(poly2(x, y, [(.02, -.10), (.17, .14), (.12, .42), (.04, .16)])) * .7)
    A = np.maximum(A, pl(np.maximum(np.hypot(x, y + .34) - .20, .155 - np.hypot(x - .07, y + .28))))      # croissant
    for cx, cy, s in ((-.40, .10, .075), (.43, -.10, .06), (-.30, -.42, .045), (.34, -.46, .055)):
        u, v = np.abs(x - cx), np.abs(y - cy)
        A = np.maximum(A, pl((np.sqrt(u + 1e-6) + np.sqrt(v + 1e-6)) ** 2 - s))
    A = A * (1 - pl(np.abs(x - y * .35 - .56) - .018) * (y > .1)) * (1 - pl(np.abs(x + y * .5 + .30) - .015) * (y < -.2))      # le velours est craquele
    motif("horloge", A)
    x, y, aa = toile_(512, 1.0)
    A = np.zeros_like(x)
    for cx, cy, s in ((.25, .25, .085), (.75, .75, .085), (.75, .25, .035), (.25, .75, .035)):
        u, v = np.abs(x - cx), np.abs(y - cy)
        A = np.maximum(A, np.clip((s - (np.sqrt(u) + np.sqrt(v)) ** 2) / aa * .6 + .5, 0, 1))
    motif("semis", A)
    rayures("raies", ((.25, .20), (.62, .04)))


def champion58():
    reset()
    rig("Manny")
    dessins()
    taches("usure", 6)
    mats3(velours=S_((.030, .042, .098), lo=.45, hi=2.1), velours_c=S_((.030, .042, .098), lo=.45, hi=2.1), noirp=S_((.028, .034, .066), lo=.5, hi=2.0), satinb=S_((.040, .125, .480), lo=.5, hi=1.6), dentelle=S_((.360, .395, .480), lo=.55, hi=1.35), argent_t=S_((.230, .270, .370), lo=.55, hi=1.6), bas_=S_((.052, .058, .092), lo=.55, hi=1.8), fil=S_((.360, .400, .500)), papier=S_((.560, .530, .440)),
          gantb=S_((.300, .320, .390), lo=.6, hi=1.4), platre=((.560, .590, .640), dict(rough=.75, edge=1.2, scale=.05, ao=5, bump=.12, cavity=.9)), carton_o=((.560, .360, .085), dict(rough=.42, metal=.55, edge=1.7, scale=.05, ao=6, bump=.10, cavity=.9)), carton_b=((.270, .185, .105), dict(rough=.85, edge=1.4, scale=.05, ao=6, bump=.12, cavity=.9)))
    matieres_()
    for n in ("velours", "velours_c"):                                             # deux etoffes : l'horloge ne doit pas deteindre sur le pourpoint
        brode(n, "semis", 9.0, (.120, .160, .290), None, .0, .60)
        brode(n, "usure", 22.0, (.012, .018, .050), None, .0, .65)
    brode("noirp", "usure", 18.0, (.018, .018, .028), None, .0, .6)
    brode("noirp", "semis", 5.0, (.070, .080, .130), None, .0, .5)
    brode("satinb", "usure", 16.0, (.016, .050, .230), None, .0, .6)
    brode("bas_", "raies", 5.0, (.095, .130, .260), None, .0, .65)
    brode("dentelle", "usure", 9.0, (.190, .220, .300), None, .0, .6)
    brode("carton_o", "usure", 7.0, (.240, .160, .085), None, .0, .75)
    brode("carton_b", "raies", .9, (.160, .105, .058), None, .0, .6)
    bd.PLANS.clear()
    bd.PLANS.update(velours=5.0, velours_c=5.0, noirp=5.0, satinb=4.5, bas_=4.5)
    o = []
    k = Chair(o, "homme", {"chest": .92, "neck": .92, "spine": .84, "clav": .97, "upper": .88, "fore": .92, "mi": .92, "thigh": .92, "shin": .92})
    carrure(k, 2.4, 1.0)
    v, T = tete(k)
    tv, D = k.vt, k.T
    nn = lambda p: (p - (0, -1.0, p[2])) * (1, 1, 0)
    # Pourpoint de velours, boutonne de travers, crevasse au coeur
    n_f, m_f = 8, 91                                                              # collerette tuyautee, fermee devant : le cou n'est plus nu
    vf, uf = np.linspace(1, 0, n_f)[:, None], np.linspace(0, TAU, m_f)[None, :-1]
    qf = pli(uf * 15, .8)
    Rf = 6.5 + 5.6 * vf ** .8 - .9 * np.exp(-(uf - 2.2) ** 2 / .02) * vf
    Gf = np.stack([np.sin(uf) * Rf, .6 - np.cos(uf) * Rf * 1.02, 155.8 - 3.4 * vf ** 1.6 + qf * 1.15 * vf ** .7 - .8 * np.cos(uf)], 2)
    o.append(fixe(tag(coque(Gf, "dentelle", "argent_t", (0, 0, 120), .34, .42, .12, .10, 0, m_f - 1, 7, True, (1, 0, 0, 0), True, angle=26), "neck")))
    q = net(lathe([(8.6, 145.5), (8.8, 147.5), (7.9, 149.6), (7.0, 151.8), (6.7, 153.4), (6.2, 153.6)], 40, M["noirp"]), 26)
    setV(q, getV(q) * (1, .90, 1) + (0, .8, 0))
    o.append(tag(peau_torse(k, "noirp", 136, 152, 16, 15, .30, .30), "auto"))        # la chemise noire, sous le pourpoint
    o.append(tag(q, "neck"))
    corsage(k, D, lambda a: 149.0 + .0 * a, lambda a: 98.5 - 8.0 * np.exp(-(a / .38) ** 2), "velours", "argent_t", 1.0, .9, 1.3, .7, (.62, .36), .8, m=70, nv=13)
    G = enroule(tv, D, (0, -1, 80), (0, -1, 150), np.linspace(-.24, .24, 5)[None], np.linspace((147.5 - 80) / 70, (93.5 - 80) / 70, 22)[:, None], 2.1, 30, 1.0)
    G[..., 1] -= 1.3 * np.exp(-(np.linspace(-.24, .24, 5)[None] / .16) ** 2)
    o.append(tag(coque(G, "noirp", "argent_t", (0, 5, 120), .5, .5, .15, .1, -.5, 5, 18, False, (1, 1, 1, 1), angle=26), "auto"))
    for i in range(10):
        if i != 6:                                                                 # un bouton a saute
            o += bouton(G[1 + 2 * i, 2] + (0, -.6, 0), (0, -1, .05), .82, "argent_d", "auto")
    for i, z_ in enumerate((143, 137, 131, 125, 119, 113, 107)):                  # brandebourgs d'argent terni
        for s in (1, -1):
            X = np.linspace(.27, .95 - .055 * i, 7) * s
            P = enroule(tv, D, (0, -1, 80), (0, -1, 150), X[None], ((z_ + 2.6 * np.linspace(0, 1, 7) ** 1.5 - 80) / 70)[None], 2.0, 30, .6)[0]
            if (i, s) == (2, 1):
                continue
            o.append(tag(net(tube(P, [.34, .36, .36, .36, .36, .36, .30], 5, M["argent_t"]), 22), "auto"))
            o.append(tag(net(H.blob(tuple(P[-1]), (.85, .7, .85), "argent_d", sub=1), 16), "auto"))
    c = tv.onto(D, [(6.6, 0, 132.0)], (0, -1, 0), 2.1)[0]                          # la blessure du troisieme acte
    n_ = unit(A3(.30, -1, .05))
    d_ = unit(A3(.35, .08, 1))
    o += tags(tranche([c - d_ * 5.2, c, c + d_ * 5.2], [(0, 0), (.3, 1.1), (.6, 1.6), (1, 0)], [(0, 0), (.4, 1.5), (.75, .8), (1, 0)], .7, [(-1, .4, "spectre"), (-.3, 1, "spectre_b"), (.3, 1, "spectre"), (1, .4, None)], 12, tuple(n_), 30), "auto")
    w_ = unit(np.cross(n_, d_))
    for i, (t, s, l) in enumerate(((-.55, 1, 2.4), (-.1, 1, 3.0), (.35, 1, 2.2), (-.35, -1, 2.6), (.15, -1, 3.0), (.6, -1, 2.0))):
        p = c + d_ * t * 5 + w_ * s * 2.6 - n_ * .3
        o.append(tag(net(pointe([p, p - w_ * s * 1.0 + n_ * 1.0, p - w_ * s * 1.1 + n_ * l + d_ * .6], 1.5, .05, "velours", 6, 5, (tuple(n_), .4)), 16), "auto"))
    for i in range(5):
        a = -1.2 + .75 * i
        d = d_ * math.sin(a) + w_ * math.cos(a)
        o.append(tag(volute([c + n_ * .4, c + n_ * 2.0 + d * 2.4, c + n_ * 2.4 + d * 5.0 + (0, 0, 1), c + n_ * 1.2 + d * 7.0 + (0, 0, 3.0)], 1.1, BLEU * .5, BLEU, .9, 10, .8), "auto"))
    fraise_(o)
    demi_cape(o)
    # Basques decoupees
    for i in range(11):
        a = -PI + (i + .5) * TAU / 11
        if abs(a) < .22:
            continue
        lz = 13.5 + 2.0 * math.cos(a * 2) - (4.0 if i == 7 else 0)
        f = lambda u, w, a=a, lz=lz: (np.sin(a + (u - .5) * .56) * (17.2 + 5.2 * w), -1.0 - np.cos(a + (u - .5) * .56) * (14.6 + 5.4 * w), 100.0 - lz * w * (1 - .22 * np.abs(u * 2 - 1) ** 2.5) - 1.2 * (i % 2 == 0))
        o.append(pan(f, "velours" if i % 2 else "noirp", "argent_t", 9, 9, .55, .6, (0, -1, 95), "pelvis", .06, (0, 1, 1, 1), "satinb", None, 7, 7))
    obi(k, 101.5, 1.7, "cuir_d", "argent_d", 2.4, .8, "pelvis", 60, pente=1.2)
    o += tags(boucle4(tv.onto(D, [(0, 0, 100.5)], (0, -1, 0), 4.6)[0], (0, -1, 0), (0, 0, 1), 4.6, 4.0, "argent_d", .55), "pelvis")
    # Le manuscrit roule du quatrieme acte, une page qui s'envole
    a_, b_ = A3(-21.0, -6.5, 101.0), A3(-19.5, 6.5, 91.5)
    d = unit(b_ - a_)
    o += tags([net(tube([a_ - d * 3, a_ - d * 2, b_, b_ + d], [2.0, 2.4, 2.4, 2.0], 10, M["papier"]), 22), bague_((a_ + b_) / 2 - d, [(2.4, -.8), (2.8, -.6), (2.8, .6), (2.4, .8), (2.4, -.8)], "satinb", 12, tuple(d), 20)], "pelvis", .05)
    U, Q = np.linspace(0, 1, 6), np.linspace(0, 1, 9)
    g_ = np.array([[A3(-23.5 - 1.2 * math.sin(q * 3) - 1.2 * q, -5.0 + 8.0 * u + 1.5 * q, 97.0 - 16.0 * q - 3.5 * u) for u in U] for q in Q])
    o.append(tag(coque(g_, "papier", None, (0, 0, 92), .2, .2, .1, .08, 0, 7, 9, False, (0, 0, 0, 0), True, angle=30), "pelvis", .25))
    for i in range(5):
        P = np.array([bil(g_, np.array([[u]]), np.array([[.16 + .15 * i]]))[0, 0] + (-.28, 0, 0) for u in np.linspace(.12, .88 - .1 * (i % 3), 7)])
        o.append(tag(net(tube(P, .09, 4, M["sombre"]), 0), "pelvis", .25))
    # Hauts-de-chausses bouffants a crevés bleus
    A_, B_ = k.g + (0, 0, 13), k.h + (.6, .4, 4.0)
    RT = ([0, .10, .32, .62, .88, 1], [7.6, 10.4, 12.4, 12.8, 11.6, 9.6])
    k.membre(fourreau(A_, B_, (0, 1), RT, "satinb", None, 9, .8, 22, 54, fronce=((.06, .07, 60, .7), (.5, .3, 34, .5)), seed=3, nv=18))
    dg, fg, lg = repere(A_, B_)
    for i in range(9):
        b = i * TAU / 9 + .2
        m_ = fg * math.cos(b) + lg * math.sin(b)
        P = [A_ + (B_ - A_) * t + m_ * (np.interp(t, *RT) + 1.1) for t in np.linspace(.02, .98, 9)]
        k.membre(ruban(P, 2.55, "velours" if i % 2 else "noirp", "argent_t", tuple(np.cross(m_, dg)), "auto", 0, .45, .45, 11, [.62, .95, 1.05, 1.05, 1.0, .85], m=5, dehors=tuple((A_ + B_) / 2)))
    k.membre(fourreau(A_, B_, (-.035, .075), ([-.035, .02, .075], [7.9, 8.9, 8.3]), "noirp", "argent_t", 3, .3, 7, 40, .6, .5, (1, 1), dos=True, nv=5))
    # Jambe droite : bas raye, jarretiere, soulier de scene. Jambe gauche : fumee
    with seul(k, "r"):
        k.membre(gaine(k.vj, k.L, k.p + (0, .3, -1.0), k.h, (0, .74), .55, "bas_", None, 0, 0, ((.52, .05, 60, .5), (.08, .05, 60, .4)), 30, 38, .35, .4, (0, 0), nv=22, far=20), "auto")
        F = chausse(k, "cuir_d", "sombre", 10, 0, 1.12)
        semelle(k, F, "satinb", 2.0)
        bout(k, F, "noirp")
        c = k.p + (.4, -5.6, 4.6)                                                  # languette dressee
        f_ = lambda u, w: (c[0] + (u - .5) * (5.4 + 2.2 * w), c[1] + 1.0 - 2.6 * w ** 1.6 - 1.2 * np.cos((u - .5) * 3), c[2] - .8 + 4.6 * w)
        k.membre(pan(f_, "noirp", "argent_t", 7, 7, .45, .6, tuple(c + (0, 9, 0)), "foot_l", .06, (0, 1, 1, 1), "satinb", None, 6, 6), "foot_l")
        for z_ in (57.5, 60.0):
            t_ = (z_ - k.g[2]) / (k.h[2] - k.g[2])
            anneau_membre(k, k.vj, k.L, k.g, k.h, t_, 1.0, 1.4, "satinb", None, .5, .3, "auto", "r", 30)
        p = k.g + (6.6, -5.4, 8.0)
        for q in noue(p, (.75, -.66, 0), (0, 0, 1), "satinb", 1.0, (8, 6), "calf_l"):
            k.membre(q, "calf_l")
        c = k.p + (.6, -9.0, 1.0)                                                  # rosette et boucle du soulier
        for i in range(8):
            b = i * TAU / 8
            d = A3(math.cos(b), -.45 * math.sin(b) - .1, math.sin(b))
            k.membre(petale(c, tuple(d), (0, -.75, .65), 3.4, 1.5, "satinb", "argent_t", .3, .25, .3, 6, 5), "foot_l")
        for q in cabochon(tuple(c + (0, -.8, .6)), 1.2, 1.2, "spectre", "argent_d", (0, -.75, .65), .8, 9, .35):
            k.membre(net(q, 12), "foot_l")
    g = np.random.default_rng(14)
    for i in range(7):                                                             # la fumee gagne aussi l'autre jambe
        z0, b0 = g.uniform(12, 48), g.uniform(0, TAU)
        X = [k.p * (-1, 1, 0) + A3(-.6 * s + math.sin(b0 + 2.6 * s) * (6.4 + 4.5 * s * s), .5 - math.cos(b0 + 2.6 * s) * (6.4 + 4.5 * s * s), z0 + 7 * s) for s in np.linspace(0, 1, 6)]
        o.append(tag(volute(X, g.uniform(1.0, 1.7), NUIT, BLEU * g.uniform(.5, .9), .7, 11, .5, .5, axe=(-14, 0, 40)), "calf_r"))
    o += jambe_fumee(k)
    # Manche droite : ballon a crevés, avant-bras boutonne, manchette de dentelle
    RB = ([-.10, .0, .25, .55, .80, .92, 1.10], [5.0, 8.4, 10.2, 10.0, 7.4, 6.2, 5.4])
    with seul(k, "r"):
        k.membre(fourreau(k.b, k.a, (.02, 1.12), ([.02, .14, .40, .75, 1.0, 1.12], [5.8, 7.6, 9.8, 9.8, 8.0, 3.8]), "satinb", None, 9, .7, 20, 50, fronce=((.06, .08, 60, .7), (.5, .3, 30, .5)), seed=5, nv=16), "auto")
        A2, B2 = k.b, k.a
        dg, fg, lg = repere(A2, B2)
        for i in range(8):
            b = i * TAU / 8
            m_ = fg * math.cos(b) + lg * math.sin(b)
            P = [A2 + (B2 - A2) * t + m_ * (np.interp(t, [.02, .14, .40, .75, 1.0, 1.10], [5.8, 7.6, 9.8, 9.8, 8.0, 4.6]) + 1.0) for t in np.linspace(.05, 1.06, 8)]
            k.membre(ruban(P, 2.2, "velours" if i % 2 else "noirp", "argent_t", tuple(np.cross(m_, dg)), "auto", 0, .4, .4, 10, [.65, .95, 1.05, 1.0, .55], m=5, dehors=tuple((A2 + B2) / 2)), "auto")
        k.membre(fourreau(k.c, k.b, (.02, 1.10), ([.02, .3, .7, 1.10], [4.9, 5.4, 6.2, 6.4]), "velours", None, 3, .5, 20, 36, fronce=((.85, .12, 44, .6), (.3, .12, 40, .35)), seed=9, dos=True, nv=14), "lowerarm_l")
        k.membre(fourreau(k.c, k.b, (.90, 1.02), ([.90, .96, 1.02], [6.7, 7.5, 6.9]), "noirp", "argent_t", 2, .3, 6, 36, .6, .5, (1, 1), dos=True, nv=5), "lowerarm_l")
    k.membre(fourreau(k.c, k.b, (-.13, .13), ([-.13, .0, .08, .13], [8.6, 6.6, 5.6, 5.2]), "dentelle", "argent_t", 13, .75, 8, 90, .30, .45, (1, 0), dos=True, nv=6), "lowerarm_l", "r")
    o.append(gant_(k, -1, "gantb"))
    # Manche gauche arrachee au-dessus du coude, bras de platre fendu
    ml = fourreau(k.b, k.a, (.16, 1.12), ([.16, .35, .75, 1.0, 1.12], [7.8, 7.6, 7.6, 7.2, 3.8]), "velours", None, 5, .8, 20, 44, fronce=((.5, .1, 40, .7),), seed=8, nv=16)
    dr, P = dechire(16, 4, (0, 4.0), 3), getV(ml)
    dg, fg, lg = repere(k.b, k.a)
    t_ = (P - k.b) @ unit(k.a - k.b)
    an = np.arctan2((P - k.b) @ lg, (P - k.b) @ fg) / TAU + .5
    setV(ml, P + unit(k.a - k.b) * (dr(an) * .5 * sstep(10, 3, t_))[:, None])
    k.membre(ml, "auto", "l")
    for b_, t0, t1 in ((-.75, .42, .80), (.10, .36, .74), (.95, .44, .82)):         # trois taillades, le bleu dessous
        m_ = fg * math.cos(b_) + lg * math.sin(b_)
        P = [k.b + (k.a - k.b) * t + m_ * 8.15 for t in np.linspace(t0, t1, 6)]
        k.membre(ruban(P, 1.15, "satinb", "argent_t", tuple(np.cross(m_, dg)), "auto", 0, .5, .4, 9, [.10, .9, 1.0, .9, .10], m=5, dehors=tuple((k.a + k.b) / 2)), "auto", "l")
    k.membre(couture_sur(ml, k.b, k.a, 2.7, .20, .95, pas=2.1, l=1.3), "auto", "l")
    o.append(chair_(k, AVANT + BRAS, lambda p: p[:, 0] > 25, TEINT, "bras", .5))
    o.append(chair_(k, MAIN, lambda p: p[:, 0] > 0, TEINT, "main", .55, "hand_l"))
    dg, fg, lg = repere(k.c, k.b)
    for b, Z in ((.5, (.16, .34, .50, .72, .90)), (2.4, (.10, .26, .44, .60)), (-1.5, (.3, .5, .66, .86))):      # fentes de lumiere
        X = []
        for i, t in enumerate(Z):
            m_ = fg * math.cos(b + .35 * (-1) ** i) + lg * math.sin(b + .35 * (-1) ** i)
            c0_ = k.c + (k.b - k.c) * t
            X.append(k.vb.onto(k.A, [tuple(c0_)], tuple(m_), .05)[0])
        X = np.array(X)
        if np.isfinite(X).all():
            o.append(tag(net(tube(spline(X, 14), np.interp(np.linspace(0, 1, 14), [0, .3, .7, 1], [.03, .22, .18, .03]), 5, M["spectre_b"]), 0), "lowerarm_l"))
    for i in range(6):                                                             # la manche finit en fumee
        b = i * TAU / 6
        m_ = fg * math.cos(b) + lg * math.sin(b)
        p = k.b + m_ * 6.6
        X = [p + unit(k.a - k.b) * 5, p + m_ * .8, p - dg * 5 + m_ * 2.0, p - dg * 9 + m_ * 1.0 + (0, 0, 1.5), p - dg * 12 + m_ * 3.4 + (0, 0, 3.0)]
        o.append(tag(volute(X, 1.35, NUIT * .8, BLEU * .85, .8, 11, .9, .5, axe=tuple(k.b)), "lowerarm_l"))
    for q in T:                                                                    # le cou est presque tout cache
        if q.name.startswith("cou"):
            apply_mod(q, "DECIMATE", ratio=.40)
    allege(o, ("velours", "velours_c"), .55)
    allege(o, ("satinb", "cuir_d", "noirp"), .66)
    allege(o, ("dentelle",), .80)
    allege(T, ("carton_o",), .75)
    o += pour_arme(epee_noire())
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
