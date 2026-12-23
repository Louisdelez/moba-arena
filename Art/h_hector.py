"""Hector, l'Epouvantail : homme de paille, de jute et de vieux cuir, haut-de-forme creve, carrick de cocher en loques, corbeaux qui nichent sur l'epaule, fourche rouillee (voir CHAMPIONS_60.md, 80).

Lancer : pool.ps1 'h_hector:croquis80' | 'h_hector:champion80' | 'h_hector:arme80'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot80 import *

brancher(sys.modules[__name__])
SQUELETTE = "Manny"
JUTE = (.500, .335, .165)
NOIRB, REFLET, VIOLET = A3(.026, .028, .044), A3(.120, .160, .270), A3(.150, .085, .220)


# ------------------------------------------------------------------ Matieres
def matieres_():
    tissage("toile_j", 256, 9)
    taches()
    veines()
    carreaux()
    dessin("interdit", [([(-.62, .62), (0, 0), (.62, -.62)], [.085, .10, .085], 1), ([(.05, -.42), (.02, -.66)], [.03, .03], 1), ([(.22, -.40), (.24, -.64)], [.03, .03], 1)] + [([(math.cos(a) * .90, math.sin(a) * .90), (math.cos(a + .35) * .90, math.sin(a + .35) * .90), (math.cos(a + .70) * .90, math.sin(a + .70) * .90)], [.075, .085, .075], 1) for a in np.arange(0, TAU, .628)],
           plein=[([(-.66, -.12), (-.30, .10), (0, .34), (.14, .50), (.36, .52), (.48, .40), (.70, .30), (.46, .24), (.44, -.02), (.30, -.32), (.02, -.44), (-.30, -.30)], 1)])
    rayures("raies", ((.25, .10), (.75, .04)), 0)
    mats3(jute=S_(JUTE), jute2=S_((.320, .200, .095)), planche=((.430, .300, .170), dict(rough=.55, edge=1.8, scale=.06, ao=7, bump=.18, cavity=.95)), drap=S_((.048, .092, .098)), drap2=S_((.026, .046, .052)), doubl=S_((.660, .175, .018)), toile=S_((.225, .150, .098)), toile2=S_((.360, .270, .175)), carro=S_((.420, .130, .045)), feutre=S_((.066, .048, .046)),
          cuirv=CUIR_((.215, .100, .046)), cuirn=CUIR_((.075, .043, .032)), fil=S_((.860, .330, .040)), filn=S_((.040, .024, .024)), corde=S_((.500, .330, .130)), bois_=((.250, .155, .085), dict(rough=.55, edge=1.8, scale=.06, ao=7, bump=.18, cavity=.95)),
          bois2=((.170, .125, .092), dict(rough=.6, edge=2.0, scale=.06, ao=7, bump=.2, cavity=.95)), corne=((.090, .085, .095), dict(rough=.36, edge=1.6, scale=.05, ao=5, bump=.06, cavity=.9)), laiton=LAITON_((.560, .360, .110)), os_=((.560, .470, .330), dict(rough=.4, edge=1.5, scale=.05, ao=6, bump=.08, cavity=.9)),
          citrouille=((.720, .210, .018), dict(rough=.42, edge=1.6, scale=.07, ao=6, bump=.08, cavity=.9)), oeuf=((.260, .520, .500), dict(rough=.4)), braise=GLOW_((1.0, .36, .02)), braise2=GLOW_((1.0, .72, .24)))
    acier_("rouille", (.270, .098, .036), .55, .58, lo=.45, hi=1.9, edge=2.4, bump=.14, scale=.05)
    acier_("rouille2", (.120, .058, .040), .55, .55, lo=.5, hi=1.9, edge=2.2, bump=.14, scale=.05)
    acier_("fer_c", (.330, .285, .250), rough=.38, lo=.55, hi=1.7)
    brode("jute", "toile_j", 2.4, (.290, .175, .075), None, .0, .85)
    brode("jute", "taches", 20.0, (.62, .54, .46), None, .0, .85, ton=True)
    brode("jute2", "toile_j", 2.4, (.170, .098, .045), None, .0, .85)
    brode("drap", "taches", 26.0, (.52, .50, .56), None, .0, .8, ton=True)
    brode("drap", "raies", 5.0, (.030, .058, .064), None, .0, .8)
    brode("doubl", "raies", 5.5, (.400, .070, .012), None, .0, .85)
    brode("toile", "taches", 24.0, (.56, .52, .50), None, .0, .8, ton=True)
    brode("toile2", "raies", 3.6, (.190, .110, .070), None, .0, .85)
    brode("carro", "carreaux", 6.5, (.120, .026, .016), None, .0, .9)
    brode("feutre", "taches", 18.0, (1.9, 1.7, 1.6), None, .0, .6, ton=True)
    brode("bois_", "veines", 9.0, (.120, .062, .030), None, .0, .8)
    brode("planche", "veines", 10.0, (.230, .140, .070), None, .0, .8)
    brode("bois2", "veines", 11.0, (.070, .048, .034), None, .0, .85)
    for n, c in (("rouille", (.46, .22, .10)), ("rouille2", (.24, .14, .10)), ("fer_c", (.58, .52, .48)), ("laiton", (.76, .56, .24)), ("braise", (1, .50, .08)), ("braise2", (1, .82, .42)), ("citrouille", (.92, .36, .06)), ("oeuf", (.42, .72, .70))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ La fourche
def fourche_():
    """Fourche forgee : hampe tordue, quatre dents dont une cassee, une braise prise dans le collet, plume, corde et chiffon."""
    L = []
    H_ = [(0, .8, -82), (0, -1.4, -50), (0, 1.0, -18), (0, 0, 12), (0, -1.2, 40), (0, .4, 72)]
    L.append(net(tube(spline(np.array(H_, float), 34), np.interp(np.linspace(0, 1, 34), [0, .3, .5, .8, 1], [2.1, 1.85, 1.75, 1.95, 2.2]), 9, M["bois_"]), 26))
    for z, a in ((-36, .4), (28, 2.4), (50, 4.0)):                                  # noeuds du bois
        L.append(net(H.blob((math.cos(a) * 1.5, math.sin(a) * 1.5 - .3, z), (1.0, 1.0, 1.7), "bois_", sub=1), 20))
    poignee(L, -9.5, 10, 1.85, "cuirn", "fil", 1.8, 1.0)
    bagues(L, [(-11.3, 1.1, 2.7), (11.8, 1.1, 2.7)], "rouille2", seg=8)
    L.append(net(lathe([(1.9, -70), (3.0, -71), (3.2, -78), (2.6, -84), (.1, -95)][::-1], 7, M["rouille2"], "talon"), 18))
    for i in range(4):                                                             # corde du haut
        L.append(anneau_((0, -.5 + .1 * i, 54 + 1.7 * i), (1, 0, 0), (0, 1, .14 * (-1) ** i), 2.5, .95, "corde", 15, 6))
    # Douille forgee et ses rivets
    L.append(net(lathe([(2.4, 62), (3.4, 63), (3.5, 67), (2.9, 69), (3.2, 80), (4.1, 83), (4.3, 88), (3.0, 91), (.1, 92)], 9, M["rouille2"], "douille"), 20))
    for s in (1, -1):
        for z in (65, 74):
            L.append(net(H.blob((s * 3.3, 0, z), (.8, 1.1, 1.1), "fer_c", sub=1), 20))
    # Joug : deux bras forges qui partent du collet
    for s in (1, -1):
        for y1, y0, z1 in ((s * 14.5, s * 1.4, 95.5), (s * 5.2, s * .8, 97.0)):
            L += tranche([(0, y0, 84), (0, y0 + (y1 - y0) * .55, 88.0), (0, y1, z1)], [(0, 2.8), (.5, 2.3), (1, 1.9)], [(0, 2.8), (.5, 2.3), (1, 1.9)], [(0, 2.3), (1, 1.6)], [(-1, .35, "fer_c"), (-.72, 1, "rouille"), (.72, 1, "fer_c"), (1, .35, None)], 9, angle=16)
    # Dents : courbees, aretes blanchies ; celle de droite est cassee net
    for y1, l, e in ((-14.5, 41, 1.12), (-5.2, 47, 1.0), (5.2, 45, 1.06), (14.5, 22, 1.0)):
        cas = l < 30
        y2, z0 = y1 * (.90 if not cas else 1.0), (95.0 if abs(y1) > 9 else 96.0)
        C = [(0, y1, z0), (-1.8, y1 * e, z0 + l * .34), (-1.6, y1 * (e + 1) / 2, z0 + l * .68), (1.8, y2, z0 + l)]
        W = [(0, 2.0), (.35, 1.75), (.75, 1.35), (1, .9 if cas else .05)]
        L += tranche(C, W, W, [(0, 1.7), (.6, 1.3), (1, .8 if cas else .08)], [(-1, .10, "fer_c"), (-.56, .92, "rouille"), (-.12, 1.0, "braise" if not cas else "rouille2"), (.12, 1.0, "rouille"), (.56, .92, "fer_c"), (1, .10, None)], 17, angle=14)
        if cas:
            for y, z, x in ((-.7, 3.2, .3), (.6, 1.8, -.3)):
                L.append(net(pointe([(1.7 + x, y1 + y, z0 + l - .6), (2.0 + x, y1 + y * 1.3, z0 + l + z)], .75, .04, "fer_c", 4, 4), 10))
    # Traverse forgee et brise, attachee au fil de fer
    L += tranche([(0, -15.4, 104), (-.6, 0, 105.5), (-.4, 15.2, 103.4)], 1.5, 1.5, 1.0, [(-1, .3, "fer_c"), (-.6, 1, "rouille2"), (.6, 1, "fer_c"), (1, .3, None)], 15, angle=16)
    for y in (-14.6, -5.3, 5.3, 14.6):
        L.append(net(tube([(-1.7, y - 1.4, 103.2), (1.5, y - .4, 104.6), (1.5, y + .6, 105.6), (-1.7, y + 1.4, 106.8)], .42, 5, M["fer_c"]), 24))
    # Coeur : une braise sertie dans un anneau, visible des deux cotes
    for s in (1, -1):
        L += [net(q, 22) for q in cabochon((s * 1.6, 0, 96.0), 3.1, 3.6, "braise", "fer_c", (s, 0, 0), 1.6, 12, 1.0)]
        for a in range(3):
            q = a * TAU / 3 + .5
            L.append(net(tube([(s * 3.3, math.cos(q) * .5, 96 + math.sin(q) * .5), (s * 2.4, math.cos(q + .4) * 2.4, 96 + math.sin(q + .4) * 2.8)], [.34, .16], 4, M["rouille2"]), 20))
    # Chiffon embroche, cordons, plumes
    for l, w, sd, d, m_ in ((30, 2.1, 1, (.25, -.6, -.75), "doubl"), (21, 1.5, 3, (-.35, -.8, -.45), "carro")):
        ruban_(L, (0, -1.0, 58), l, w, m_, None, sd, d)
    for i, (y, z, l) in enumerate(((-2.4, 57, 15), (-3.4, 56, 12))):
        d = unit(A3(.5 - i, -.55, -1))
        L.append(meche4([(0, y, z), A3(0, y, z) + d * l * .5 + (0, -.6, 0), A3(0, y, z) + d * l], 1.5, NOIRB, REFLET, 9, (.12, .8, 1.0, .85, .04), dehors=(1, 0, .1), ep=.22))
    L.append(poils(brins((0, .4, 61), (0, 0, 1), 16, 7, .55, 1.6, 4) + brins((0, .4, 56), (0, 0, -1), 14, 6, .5, 1.6, 5)))
    return L


arme_seule = fourche_


# ------------------------------------------------------------------ Corbeaux et nid
def corbeau_(c, av, s=1.0, haut=(0, 0, 1), buste=False, seed=1, bec=.10, tete=0.0):
    """Corbeau perche (ou seulement le buste qui sort d'un trou). c = entre les pattes, av = ou il regarde."""
    g = np.random.default_rng(seed)
    c, av, up = np.asarray(c, float), unit(av), unit(haut)
    up = unit(up - av * (up @ av))
    l = np.cross(av, up)
    E = lambda x, y, z: c + (l * x + av * y + up * z) * s
    ax = [(0, -5.4, 3.2), (0, -2.2, 4.1), (0, 1.2, 5.6), (0, 3.0, 8.4), (0, 3.7, 10.2)]
    R = [1.2, 2.7, 3.0, 2.0, 1.9]
    if buste:
        ax, R = [(0, .2, 1.0), (0, 1.0, 4.6), (0, 2.6, 7.8), (0, 3.7, 10.0)], [2.6, 2.6, 2.0, 1.9]
    P = np.array([E(*q) for q in ax])
    v = Vol(P.min(0) - 5 * s, P.max(0) + 5 * s, .32 * s)
    v.add(limb([tuple(q) for q in P], [r * s for r in R]))
    v.add(ell(tuple(E(0, 4.0, 10.6)), (2.0 * s, 2.0 * s, 1.9 * s)), .8 * s)
    q = v.mesh(v.D, M["crin"], 620)
    set_col(q, "peint", np.tile((*NOIRB, 0), (len(q.data.vertices), 1)).astype(np.float32))
    out = [net(q, 30)]
    S = spline(P, 30)
    T_ = unit(np.gradient(S, axis=0))
    RR = np.interp(np.linspace(0, 1, 30), np.linspace(0, 1, len(R)), R) * s
    K = []
    for i, x in enumerate(np.linspace(.10, .86, 7 if not buste else 6)):
        n = 9
        for j_ in range(n):
            a = (j_ + .5 * (i % 2) + g.uniform(-.2, .2)) * TAU / n
            k_ = int(x * 29)
            u = unit(np.cross(T_[k_], l))
            o = u * math.cos(a) + l * math.sin(a)
            p, d = S[k_] + o * RR[k_] * .86, -T_[k_]
            L_ = s * g.uniform(2.6, 3.8) * (.75 if x > .7 else 1)
            K.append(([p - d * L_ * .1, p + d * L_ * .3 + o * .30 * s, p + d * L_ * .7 + o * .34 * s, p + d * L_ + o * g.uniform(.1, .5) * s], .95 * s * g.uniform(.8, 1.2) * (.7 if x > .7 else 1), NOIRB * g.uniform(.8, 1.6), (REFLET if g.random() < .7 else VIOLET) * g.uniform(.5, 1.0), o))
    out.append(poils(K))
    if not buste:
        for w in (1, -1):                                                          # ailes repliees
            for i in range(6):
                f = i / 5
                a, b = E(w * (2.5 + .25 * f), 1.8 - 1.6 * f, 7.0 - 2.6 * f), E(w * (1.0 + .35 * f), -8.6 + 2.2 * f, 4.4 - 2.0 * f)
                m_ = (a + b) / 2 + l * w * .9 * s
                out.append(meche4([a, m_, b], 1.05 * s, NOIRB * g.uniform(1.0, 1.9), (REFLET if i % 2 else VIOLET) * .9, 7, (.55, 1, 1, .8, .05), dehors=l * w + up * .4, ep=.30))
        for i in range(5):                                                         # queue
            x = (i - 2) * .55
            out.append(meche4([E(x * .4, -4.6, 3.6), E(x * .9, -8.0, 2.8), E(x * 1.7, -12.0, 1.9)], .95 * s, NOIRB * g.uniform(.9, 1.6), REFLET * .8, 6, (.6, 1, 1, .9, .3), dehors=up, ep=.22))
        for w in (1, -1):
            out.append(net(tube([E(w * 1.1, .6, 3.4), E(w * 1.2, .5, 1.5), E(w * 1.3, 1.0, .1)], [.55 * s, .28 * s, .26 * s], 5, M["corne"]), 20))
            for t in (-.5, 0, .5):
                out.append(net(tube([E(w * 1.3, 1.0, .2), E(w * 1.3 + t * 1.7, 2.8 - abs(t), .0)], [.26 * s, .08 * s], 4, M["corne"]), 20))
    out.append(net(pointe([E(0, 5.3, 10.8), E(0, 7.2, 10.7), E(0, 9.4, 9.7)], .95 * s, .05, "corne", 8, 6, None, [1, .85, .06]), 16))
    out.append(net(pointe([E(0, 5.2, 10.1), E(0, 6.8, 9.9 - 8 * bec), E(0, 8.6, 9.3 - 12 * bec)], .75 * s, .05, "corne", 6, 6, ((0, 0, 1), .6), [1, .8, .06]), 16))
    for w in (1, -1):
        out.append(net(H.blob(tuple(E(w * 1.55, 4.75, 11.0)), (.52 * s,) * 3, "braise2", sub=1), 0))
        out.append(net(H.blob(tuple(E(w * 1.78, 5.0, 11.0)), (.27 * s,) * 3, "filn", sub=1), 0))
    return out


def nid_(c, R=7.2, seed=3):
    """Nid de paille et de brindilles : tour de brins croises, creux garni, deux oeufs."""
    g, K = np.random.default_rng(seed), []
    c = np.asarray(c, float)
    L = [net(tour([(R * .30, -1.0), (R * .92, -.6), (R * 1.08, 1.2), (R * .92, 2.8), (R * .66, 2.4), (R * .30, .8), (.05, .6)], "jute2", "z", c, 14), 24)]
    for i in range(120):
        a, h = g.uniform(0, TAU), g.uniform(-.8, 3.2)
        r = R * (1.05 - .035 * (h - 1.2) ** 2 + g.uniform(-.10, .12))
        o, t = A3(math.cos(a), math.sin(a), 0), A3(-math.sin(a), math.cos(a), 0) * (1 if i % 2 else -1)
        l = g.uniform(5.0, 9.0)
        d = unit(t + A3(0, 0, g.uniform(-.28, .34)))
        p = c + o * r + (0, 0, h)
        s = g.uniform(.6, 1.05)
        br = i % 4 == 0
        K.append(([p - d * l * .5 + o * -.3, p - d * l * .12 + o * .45, p + d * l * .22 + o * .35, p + d * l * .55 + o * g.uniform(-.2, 1.2)], g.uniform(.30, .46), PAILLES * .8 if br else PAILLE * s, PAILLES * 1.6 if br else PAILLEC * s, o))
    L.append(poils(K))
    return L


# ------------------------------------------------------------------ La tete : un sac cousu
def tete_(k):
    e = lambda x, y, z: tuple(E0 + A3(x, y, z))
    v = Vol(E0 + (-15, -15, -24), E0 + (15, 17, 17), .26)
    v.add(ell(e(0, 2.0, 2.4), (8.2, 9.6, 10.0)))
    v.add(ell(e(0, -.6, -5.4), (7.3, 7.9, 6.8)), 3.5)
    v.add(mir(ell(e(4.6, -5.4, -3.8), (3.0, 2.6, 2.7))), 1.6)
    v.add(limb([e(-7.4, -2.4, 1.6), e(-5.6, -5.8, 2.9), e(-3.0, -7.9, 3.2), e(0, -8.0, 2.4), e(3.0, -7.9, 3.7), e(5.8, -5.6, 3.3), e(7.4, -2.0, 1.4)], [.5, 1.1, 1.5, 1.3, 1.5, 1.1, .5]), 2.4)
    v.add(limb([e(0, -7.8, 2.0), e(.1, -9.9, -2.0), e(.2, -10.9, -4.0)], [.55, .85, .75]), 1.2)
    v.add(mir(limb([e(0, -10.0, -3.9), e(1.5, -8.6, -4.2)], [.7, .75])), 1.0)
    v.add(ell(e(.2, -5.6, -10.2), (4.6, 3.4, 2.5)), 3.4)
    v.sub(mir(ell(e(3.5, -9.6, .1), (2.3, 1.9, 1.9))), 1.4)
    v.sub(limb([e(-5.8, -7.2, -5.6), e(-3.0, -9.0, -7.0), e(0, -9.7, -7.4), e(3.2, -9.0, -6.7), e(6.2, -6.8, -4.9)], [.35] * 5), 1.4)
    v.add(limb([e(0, 1.2, -10.5), e(0, 2.2, -15.0), e(0, 2.4, -19)], [6.4, 5.6, 6.0]), 3.0)
    q = v.mesh(v.D, M["jute"], 6200, 0, "sac")
    P, N = getV(q), getN(q)
    r = P - E0
    a = np.arctan2(r[:, 0], -(r[:, 1] - 1.5))
    z = r[:, 2]
    co = sstep(.9, 1.5, np.abs(a))
    h = .55 * pli(a * 17 + .8 * np.sin(a * 4) + z * .10) * sstep(-10.8, -13.2, z) + .42 * pli(a * 13 + 1.2 * np.sin(z * .35)) * sstep(-4, -10, z) * co + .34 * pli(z * 1.25 + 2.4 * np.sin(a * 2 + .6)) * sstep(3, -5, z) * co + .24 * pli(a * 9 + z * .55) * sstep(1.2, 2.2, np.abs(a)) + .16 * pli(z * 2.1 + 1.7 * np.cos(a * 3)) * sstep(-7.8, -9.0, z) * sstep(-12, -11, z) * (1 - co)
    setV(q, P + N * h[:, None])
    bosses(q, .16, .55, 3)
    repere_etoffe(q, (E0[0], E0[1] + 1.5), 8.5)
    T = [tag(net(q, 28), "head")]
    F_ = lambda x, z, off=.1: v.onto(v.D, [e(x, 0, z)], (0, -1, 0), off)[0]
    N_ = lambda p: unit(p - A3(E0[0], E0[1] + 2.0, p[2] * .6 + E0[2] * .4))
    # Oeil gauche : trou brule, la lueur dedans ; oeil droit : un gros bouton
    c = F_(3.5, .3)
    n = unit(A3(.34, -1, .05))
    u = unit(np.cross((0, 0, 1), n))
    w = np.cross(n, u)
    T += tags([net(x, 0) for x in cabochon(tuple(c + n * -.05), 2.35, 2.05, "filn", None, tuple(n), .35, 18)] + [net(x, 0) for x in cabochon(tuple(c + n * .16), 1.40, 1.22, "braise", None, tuple(n), .45, 16)] + [net(x, 0) for x in cabochon(tuple(c + n * .50 + w * .1), .50, .44, "braise2", None, tuple(n), .30, 12)], "head")
    A_ = np.linspace(0, TAU, 27)
    rr = np.array([1 + .10 * math.sin(3 * x) + .06 * math.sin(7 * x) for x in A_])
    B_ = c + n * .32 + u * (np.cos(A_) * 2.35 * rr)[:, None] + w * (np.sin(A_) * 2.05 * rr)[:, None]
    B_[-1] = B_[0]
    T.append(tag(net(tube(B_, .42, 5, M["jute2"]), 24), "head"))
    T.append(tag(tirets(B_ + (B_ - c) * .20 - n * .10, tuple(n), "filn", 1.55, 1.7, .17, .30, biais=PI / 2), "head"))
    c = F_(-3.5, .2, .2)
    n = unit(A3(-.34, -1, .10))
    u = unit(np.cross((0, 0, 1), n))
    w = np.cross(n, u)
    bt = lathe([(.05, .20), (1.35, .20), (1.65, .62), (2.25, .62), (2.45, .30), (2.35, -.35), (.05, -.45)], 16, M["os_"], "bouton")
    setV(bt, getV(bt) @ np.stack([u, w, n]) + c + n * .35)
    bpy_normales(bt)
    T.append(tag(net(bt, 24), "head"))
    for s in (1, -1):
        T.append(tag(net(tube([c + n * .55 + (u + w * s) * .78, c + n * 1.15, c + n * .55 - (u + w * s) * .78], [.30, .34, .30], 5, M["fil"]), 24), "head"))
        for t in (1, -1):
            T.append(tag(net(H.blob(tuple(c + n * .62 + (u * t + w * s) * .84), (.34,) * 3, "filn", sub=1), 0), "head"))
    # Sourcils de gros fil, un plus haut que l'autre
    for s, z0, z1, z2 in ((1, 3.4, 4.7, 4.0), (-1, 2.9, 3.5, 2.4)):
        Q = np.array([F_(s * 1.6, z0, .25), F_(s * 3.6, z1, .25), F_(s * 5.8, z2, .25)])
        T.append(tag(tirets(Q, N_, "filn", 1.05, 1.7, .22, .34, biais=PI / 2 - s * .5), "head"))
    # Sourire de fil : grand trait orange d'une joue a l'autre, points en travers, le fil pend avec son aiguille
    X = np.linspace(-6.3, 6.7, 25)
    S = np.array([F_(x, -7.6 + .072 * x * x + .10 * x, .22) for x in X])
    S = flou(S, 1.0, 0)
    T.append(tag(net(tube(S, np.interp(np.linspace(0, 1, 25), [0, .08, .92, 1], [.12, .42, .42, .14]), 6, M["braise"]), 26), "head"))
    T.append(tag(tirets(S + np.array([N_(p) for p in S]) * .12, N_, "filn", 1.25, 2.5, .23, .40, biais=PI / 2 + .12), "head"))
    p = S[-1]
    Q = [p, p + (.8, -.8, -1.2), p + (.9, -.6, -4.4), p + (1.5, -.7, -7.4)]
    T.append(tag(net(tube(spline(np.array(Q), 12), .22, 4, M["braise"]), 26), "head"))
    T.append(tag(net(pointe([Q[-1] + (0, 0, .6), Q[-1] + (.5, -.1, -3.8)], .32, .04, "fer_c", 5, 5), 16), "head"))
    # Grande couture du sac, de travers ; piece a carreaux sur la joue
    Q = np.array([F_(-1.4, 7.4, .2), F_(-1.1, 5.0, .2), F_(-1.6, 2.6, .2)])
    T.append(tag(net(tube(Q, .24, 5, M["jute2"]), 24), "head"))
    T.append(tag(tirets(Q, N_, "fil", 1.0, 1.9, .18, .30, biais=PI / 2 + .3), "head"))
    U, W = np.meshgrid(np.linspace(-1, 1, 6), np.linspace(1, -1, 6))
    G = np.array([[v.onto(v.D, [e(-5.0 + a_ * 2.3 + .3 * b_, 0, -3.5 + b_ * 2.1 - .2 * a_)], (-.62, -1, 0), .12)[0] for a_, b_ in zip(ra, rb)] for ra, rb in zip(U, W)])
    T.append(tag(coque(G, "carro", None, tuple(E0), .28, .2, .1, .1, -.3, 6, 6, angle=26), "head"))
    i = [(0, j_) for j_ in range(6)] + [(i_, 5) for i_ in range(1, 6)] + [(5, j_) for j_ in range(4, -1, -1)] + [(i_, 0) for i_ in range(4, -1, -1)]
    T.append(tag(tirets(np.array([G[a_] for a_ in i]) + np.array([N_(G[a_]) for a_ in i]) * .15, N_, "fil", 1.25, 1.3, .17, .28, biais=PI / 2), "head"))
    # Dos : longue couture et deux pieces de cuir
    dos = lambda x, z, off=.15: v.onto(v.D, [e(x, 0, z)], (0, 1, 0), off)[0]
    Q = np.array([dos(1.0, z_) for z_ in np.linspace(4.0, -11, 9)])
    T.append(tag(net(tube(Q, .30, 5, M["jute2"]), 24), "head"))
    T.append(tag(tirets(Q, lambda p_: p_ - E0, "fil", 1.35, 2.3, .20, .32, biais=PI / 2), "head"))
    G = np.array([[dos(-3.8 + a_ * 2.2, -3.0 + b_ * 2.8 + .3 * a_, .15) for a_ in np.linspace(-1, 1, 5)] for b_ in np.linspace(1, -1, 5)])
    T.append(tag(coque(G, "cuirv", None, tuple(E0), .3, .2, .1, .1, -.3, 5, 5, angle=26), "head"))
    T.append(tag(tirets([G[0, 0], G[0, 4], G[4, 4], G[4, 0], G[0, 0]], lambda p_: p_ - E0, "fil", 1.5, 1.4, .17, .55, biais=PI / 2, n=60), "head"))
    # Lien de corde et collerette du sac
    b = E0 + (0, 2.0, -14.4)
    for i_ in range(2):
        T += tags(anneau_libre(b + (0, .1 * i_, -1.3 * i_), (.05 * (-1) ** i_, .10, 1), 6.7, "corde", .78, 2, 44, 11), "neck")
    nd = b + A3(2.6, -6.6, -.6)
    T.append(tag(net(H.blob(tuple(nd), (1.5, 1.2, 1.3), "corde", sub=1), 20), "neck"))
    for d, l in (((.35, -.35, -1), 9), ((-.25, -.4, -1), 7)):
        T += tags(corde([nd, nd + unit(d) * l * .5 + (0, -.4, 0), nd + unit(d) * l], .55, "corde", None, 14, 2, 5), "neck")
    bas_ = dechire(24, 5, (0, 1.6), 2)

    def fr(u_, w_):
        a_ = TAU * u_
        r_ = np.interp(w_, [0, .25, 1], [6.4, 8.2, 12.6]) + (1.5 * w_ + .2) * pli(a_ * 11 + .6 * np.sin(3 * a_))
        return np.sin(a_) * r_, b[1] - np.cos(a_) * r_ * .98, b[2] - 1.6 - (4.6 - np.clip(bas_(u_), 0, 2.5)) * w_ - 1.4 * np.cos(a_) * w_
    T.append(tag(coque(grille(fr, 7, 89)[:, :-1], "jute", None, tuple(b + (0, 0, 20)), .32, .3, .1, .1, 0, 66, 6, True, (0, 0, 0, 0), True, angle=34), "neck"))
    T.append(tag(poils([q_ for q_ in ronde(lambda a_: b + A3(math.cos(a_) * 7.6, math.sin(a_) * 7.6, -2.2), lambda a_: A3(math.cos(a_), math.sin(a_), 0), 70, 7.0, (1.0, (0, 0, -.6)), 2) if q_[0][3][1] < E0[1] - 5 and abs(q_[0][3][0]) < 9]), "neck"))
    return v, T


def chapeau_():
    """Haut-de-forme de cocher : tuyau cabosse, couvercle decousu d'ou sort un corbeau, bord mordu, ruban citrouille."""
    L, g = [], np.random.default_rng(8)
    Hc = 17.5

    def penche(P, t):
        """La calotte s'affaisse vers la droite et l'arriere."""
        return P + np.stack([-3.4 * t ** 1.7, 1.6 * t ** 1.5, 0 * t], -1)

    def tuyau(u, w):
        a, t = TAU * u, 1 - w
        r = np.interp(t, [0, .12, .5, .8, 1], [9.0, 8.8, 8.9, 9.7, 10.6]) + .55 * pli(t * 15 + 1.1 * np.sin(a * 2 + 1) + .5 * np.sin(a * 3)) + .35 * np.sin(a * 3 + 2 * t) - 1.5 * np.exp(-(((a - 2.0 + PI) % TAU - PI) / .5) ** 2 - ((t - .45) / .2) ** 2)
        z = Hc * t * (1 - .06 * np.cos(a + 1.2)) + .5 * np.sin(a * 5) * t ** 6
        P = penche(np.stack([np.sin(a) * r, -np.cos(a) * r * 1.13, z], -1), t)
        return P[..., 0], P[..., 1], P[..., 2]
    G = grille(tuyau, 26, 61)[:, :-1]
    L.append(coque(G, "feutre", None, (0, 0, 6), .7, .4, .1, .1, -.5, 48, 18, True, (0, 0, 0, 0), True, angle=30))
    Tp = lambda a, w=0.0: A3(*[float(q) for q in tuyau(np.array((a % TAU) / TAU), np.array(w))])
    haut = np.mean([Tp(a) for a in np.linspace(0, TAU, 13)[:-1]], 0)
    # Interieur garni de paille
    L.append(net(tour([(.05, .4), (9.6, -.6), (9.6, -1.6)], "jute2", "z", haut - (0, 0, 1.8), 16, (1, 1.13)), 20))
    L.append(poils(ronde(lambda a_: haut + A3(math.sin(a_) * 8.8, -math.cos(a_) * 9.8, -1.6), lambda a_: A3(math.sin(a_), -math.cos(a_), 0), 60, 8.0, (.42, (0, 0, 1)), 5)))
    # Couvercle : charniere a gauche derriere, leve
    n0 = unit(A3(.62, .78, 0))                                                      # direction de la charniere
    ch, ax = haut + n0 * 9.8, np.cross((0, 0, 1), n0)
    an = math.radians(58)

    def couv(u, w):
        a = TAU * u
        r = np.interp(w, [0, .85, 1], [.1, 10.4, 10.9]) + .3 * np.sin(a * 5) * w
        P = np.stack([np.sin(a) * r, -np.cos(a) * r * 1.10, .8 * np.cos(r * .3) + .35 * np.sin(a * 2 + 1) * w], -1) - n0 * 10.6
        d, z = P @ n0, P[..., 2]
        t = P @ ax
        P = ch + n0 * (d * math.cos(an) + z * math.sin(an) * 1.0)[..., None] + ax * t[..., None] + A3(0, 0, 1) * (z * math.cos(an) - d * math.sin(an))[..., None]
        return P[..., 0], P[..., 1], P[..., 2]
    L.append(coque(grille(couv, 8, 41)[:, :-1], "feutre", "drap2", tuple(ch - n0 * 60 + (0, 0, -20)), .5, .9, .2, .14, -.4, 36, 6, True, (0, 1, 0, 0), True, doublure="doubl", angle=30))
    ba = math.atan2(n0[0], -n0[1])
    for i in range(5):                                                             # gros points de la charniere
        a = ba + (i - 2) * .17
        p = Tp(a)
        o = unit(p - haut)
        L.append(net(tube([p + o * .5 - (0, 0, 1.6), p + o * 1.3 + (0, 0, .2), p + o * .7 + (0, 0, 2.0)], .30, 5, M["fil"]), 24))
    # Bord roule, mordu devant a droite
    ech = lambda a: 4.6 * np.exp(-(((a + 1.02 + PI) % TAU - PI) / .13) ** 2) + 2.6 * np.exp(-(((a + .72 + PI) % TAU - PI) / .07) ** 2) + 3.0 * np.exp(-(((a - 2.5 + PI) % TAU - PI) / .10) ** 2)

    def bord(u, w):
        a = TAU * u
        R = 15.6 + .5 * np.sin(3 * a) - ech(a)
        r = 8.6 + (R - 8.6) * w
        z = .3 + 2.6 * np.abs(np.sin(a)) ** 2.2 * w ** 1.6 - 1.9 * np.abs(np.cos(a)) ** 2 * w ** 1.3 + .45 * np.sin(4 * a + 1) * w ** 2
        return np.sin(a) * r, -np.cos(a) * r * 1.12, z
    L.append(coque(grille(bord, 9, 85)[:, :-1], "feutre", "drap2", (0, 0, -60), .6, .8, .2, .14, -.4, 72, 6, True, (0, 1, 0, 0), True, angle=30))
    Bd = lambda a, w=1.0: A3(*[float(q) for q in bord(np.array((a % TAU) / TAU), np.array(w))])
    # Ruban citrouille, boucle de laiton, epi et plume
    a = np.linspace(-PI, PI, 41)[:-1]
    G = np.array([[Tp(q, w) * 1.0 + unit(Tp(q, w) * (1, 1, 0)) * .75 for q in a] for w in np.linspace(.74, .955, 5)])
    L.append(coque(G, "doubl", None, (0, 0, 3), .4, .3, .1, .1, -.3, 40, 4, True, (0, 0, 0, 0), angle=26))
    p = Tp(-.42, .85)
    n = unit(p * (1, 1, 0))
    L += boucle4(p + n * 1.3, n, np.cross((0, 0, 1), n), 1.9, 2.2, "laiton", .42)
    q = Tp(-1.15, .84) + unit(Tp(-1.15, .84) * (1, 1, 0)) * 1.4
    for i, (d, l) in enumerate((((-.42, .22, 1), 17), ((-.70, .10, .85), 14))):
        d = unit(d)
        L.append(meche4([q, q + d * l * .5 + (-.5, 0, .4), q + d * l], 1.7, NOIRB * 1.3, REFLET, 10, (.10, .75, 1.0, .85, .04), dehors=(-.5, -1, .1), ep=.20))
        L.append(net(tube([q, q + d * l * .5 + (-.5, -.35, .4), q + d * l * .92], [.24, .20, .05], 4, M["os_"]), 24))
    # Piece de cuir cousue sur le tuyau, derriere ; trou devant d'ou sort la paille
    for ac, wc, da, dw, m_ in ((3.0, .46, .36, .17, "cuirv"), (.62, .42, .27, .13, "carro")):
        G = np.array([[Tp(ac + x * da, wc + y * dw) + unit(Tp(ac + x * da, wc) * (1, 1, 0)) * .9 for x in np.linspace(-1, 1, 6)] for y in np.linspace(-1, 1, 5)])
        L.append(coque(G, m_, None, (0, 0, 6), .35, .3, .1, .1, -.6, 6, 5, angle=26))
        i = [G[0, 0], G[0, 3], G[0, 5], G[2, 5], G[4, 5], G[4, 3], G[4, 0], G[2, 0], G[0, 0]]
        L.append(tirets(np.array(i) + unit(np.array(i) * (1, 1, 0)) * .30, lambda p_: p_ * (1, 1, 0), "fil", 1.4, 1.4, .18, .35, biais=PI / 2))
    c = Tp(-.30, .30)
    n = unit(c * (1, 1, 0) + (0, 0, 1.0))
    u, w = unit(np.cross((0, 0, 1), n)), np.cross(n, unit(np.cross((0, 0, 1), n)))
    L += [net(x, 0) for x in cabochon(tuple(c + n * .6), 2.8, 2.1, "filn", None, tuple(n), .30, 14)]
    for i in range(9):                                                             # languettes de feutre retournees
        a = i * TAU / 9 + g.normal(0, .1)
        d = u * math.cos(a) * 1.25 + w * math.sin(a)
        L.append(net(pointe([c + n * .6 + d * 1.9, c + n * 1.5 + d * 2.7, c + n * g.uniform(1.2, 2.0) + d * 3.7], 1.05, .05, "feutre", 5, 5, (tuple(n), .4), [1, .8, .05]), 16))
    L.append(poils(brins(c + n * .4, n + (0, 0, -.25), 30, 6.0, .55, 1.3, 9, tombe=.25)))
    # Corbeau dans le chapeau
    L += corbeau_(haut + A3(-1.2, -1.0, -2.6), (-.30, -1, 0), .98, (-.1, -.12, 1), True, 4, .16)
    t, r_ = math.radians(-7), math.radians(-7)                                      # le chapeau penche
    R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]) @ np.array([[math.cos(r_), 0, math.sin(r_)], [0, 1, 0], [-math.sin(r_), 0, math.cos(r_)]])
    for q in L:
        setV(q, getV(q) @ R.T + E0 + (0, 2.4, 6.6))
        tag(q, "head")
    return L


# ------------------------------------------------------------------ Le corps
def champion80():
    reset()
    rig("Manny")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(drap=10.5, toile=6.0)
    log("E0", E0)
    o = []
    k = Chair(o, "homme", {"chest": 1.16, "clav": 1.16, "spine": 1.20, "pelvis": 1.12, "neck": 1.10, "upper": 1.10, "fore": 1.06, "mi": 1.02, "hand": 1.12, "thigh": 1.08, "shin": 1.04, "foot": 1.10, "toes": 1.10})
    v, T = tete_(k)
    T += chapeau_()
    log("tete")
    tv, D = k.vt, k.T
    buste_(o, k, tv, D)
    carrick_(o, k, tv, D)
    bras_(o, k)
    jambes_(o, k)
    dos_(o, k)
    # Nid et corbeau sur l'epaule gauche
    c = A3(21.5, 1.0, 155.6)
    o += tags(nid_(c), "pad_l")
    o += tags([net(H.blob(tuple(c + q), (1.5, 1.5, 1.9), "oeuf", sub=2), 0) for q in ((2.4, -3.0, 2.6), (4.2, -.6, 2.6))], "pad_l")
    o += tags(corbeau_(c + (-1.0, 3.6, 3.0), (.55, -1, 0), 1.25, seed=2, bec=.05), "pad_l")
    o += [to_hand(q, -1) for q in incline(fourche_(), (-.25, .13, .95))]
    log("corps")
    return o, T


def buste_(o, k, tv, D):
    """Torse de jute bourre de paille : couture, ventre qui a craque, sangles de cuir, ceinture de corde et coloquinte."""
    q = chairm_(k, TRONC, lambda p: (p[:, 2] > 90) & (p[:, 2] < 152) & (p[:, 1] < 1) & (np.abs(p[:, 0]) < 14), JUTE, "auto", 1.0, "jute", "torse", .6)
    b_ = getV(q)[:, 2] > 139
    P0 = getV(q).copy()
    apply_mod(q, "SMOOTH", factor=.6, iterations=70)                                # plus de pectoraux : c'est un sac bourre
    P, N = getV(q), getN(q)
    P = np.where(b_[:, None], P0 + (P - P0) * sstep(147, 139, P0[:, 2])[:, None], P) + N * 1.3
    a = np.arctan2(P[:, 0], -(P[:, 1] + 1))
    P = P + N * (.42 * pli(P[:, 2] * .62 + 1.6 * np.sin(a * 2.4 + 1) + .8 * np.sin(P[:, 0] * .3)) * sstep(144, 138, P[:, 2]))[:, None]
    setV(q, P)
    apply_mod(q, "DECIMATE", ratio=.55)
    P = getV(q)
    a = np.arctan2(P[:, 0], -(P[:, 1] + 1))
    b = np.exp(-((P[:, 2] - 110) / 11) ** 2) * np.clip(np.cos(a * 2.0), 0, 1) * (np.abs(a) < .78)
    setV(q, P + np.stack([np.sin(a) * b * 1.6, -np.cos(a) * b * 2.6, 0 * b], 1))
    bosses(q, .55, .30, 5)
    o.append(repere_etoffe(q))
    tree = arbre_(q)
    av = lambda P_, e=.2: np.array([A3(x, 0, z) + A3(0, -1, 0) * (hauteur_(tree, A3(x, 0, z), A3(0, -1, 0), 40) + e) for x, z in P_])
    # Couture du milieu
    Q = av([(1.0, z) for z in np.linspace(146, 121, 9)])
    o.append(tag(net(tube(Q, .40, 5, M["jute2"]), 24), "chest"))
    o.append(tirets(Q, (0, -1, 0), "fil", 1.9, 3.0, .26, .42, "chest", biais=PI / 2 + .15))
    # Ventre craque : levres de jute, paille qui deborde
    Q = av([(1.0, 121), (2.6, 117), (2.2, 112), (.6, 108), (-.8, 111.5), (-.9, 116.5), (1.0, 121)], .1)
    c = av([(.8, 114.4)], .1)[0]
    o += tags([net(x, 0) for x in cabochon(tuple(c), 2.6, 6.2, "filn", None, (0.04, -1, .12), .45, 16)], "belly")
    o.append(tag(net(tube(spline(Q, 26), .62, 5, M["jute2"]), 24), "belly"))
    K = brins(c, (.05, -1, -.18), 60, 8.0, .42, 1.5, 6, .34, .45)
    K += brins(c + (0, 0, 3), (.1, -1, .05), 26, 6.5, .45, 1.2, 7, .32, .35) + brins(c - (0, 0, 3.4), (0, -1, -.4), 30, 8.0, .40, 1.3, 8, .34, .5)
    o.append(tag(poils(K), "belly"))
    for z, s in ((119, 1), (110.5, -1)):                                            # deux gros points qui tiennent encore
        o.append(tag(net(tube(spline(av([(-2.6, z - s), (.8, z), (4.0, z + s)], 1.0) + (0, -.6, 0), 9), .34, 5, M["fil"]), 24), "belly"))
    # Pieces cousues
    for x, z, w, h, m_ in ((6.2, 136.5, 3.1, 3.2, "drap2"), (-6.6, 114, 3.0, 3.8, "carro")):
        G = np.array([[av([(x + a_ * w, z + b_ * h + .4 * a_)], .3)[0] for a_ in np.linspace(-1, 1, 6)] for b_ in np.linspace(1, -1, 6)])
        o.append(tag(coque(flou(flou(G, .7, 0), .7, 1), m_, None, (0, 0, z), .35, .3, .1, .1, -.6, 6, 6, angle=26), "chest"))
        i = [G[0, 0], G[0, 3], G[0, 5], G[2, 5], G[5, 5], G[5, 3], G[5, 0], G[2, 0], G[0, 0]]
        o.append(tirets(np.array(i) + (0, -.35, 0), (0, -1, 0), "fil", 1.6, 1.7, .20, .35, "chest", biais=PI / 2))
    # Sangles de cuir qui le tenaient au piquet
    for s, z0, z1, e in ((1, 146, 110, 2.6), (-1, 146, 104, 3.3)):
        Q = tv.onto(D, [(s * 11.5, 0, z0), (s * 7.0, 0, z0 - 9), (s * .6, 0, 126.5), (-s * 8.5, 0, z1 + 6), (-s * 14.5, 0, z1)], (0, -1, 0), e)
        Q = spline(Q, 16)
        Q[:, 1] = flou(Q[:, 1], 2.2, 0) - .5
        o.append(ruban(Q, 1.9, "cuirv" if s > 0 else "cuirn", "cuirn" if s > 0 else None, (.7, 0, .7 * s), "chest", 0, .7, .4, 34, dehors=(0, 20, 125)))
    p = tv.onto(D, [(0, 0, 126.5)], (0, -1, 0), 5.6)[0]
    o += tags([anneau_(p, (1, 0, 0), (0, -.1, 1), 3.0, .70, "rouille2", 17, 6), net(H.blob(tuple(p + (0, .5, 0)), (1.2, .8, 1.2), "rouille", sub=2), 20)], "chest")
    # Ceinture de corde, trois tours, bouts qui pendent
    for i, z in enumerate((101.5, 99.6, 97.8)):
        o += anneau_corde(tv, D, z, 1.05, "corde", 4.0, .5, i * 1.4, t="pelvis", n=66, seg=4)
    n0 = tv.onto(D, [(-4.0, 0, 99.5)], (0, -1, 0), 5.8)[0]
    o += tags([tailler(H.blob(tuple(n0), (2.6, 2.0, 2.3), "corde", sub=2), 1.6, .7)], "pelvis")
    for d, l in (((-.15, -.25, -1), 25), ((.16, -.22, -1), 18)):
        P = [n0, n0 + unit(d) * l * .4 + (0, -.8, 0), n0 + unit(d) * l]
        o += tags(corde(P, .85, "corde", None, 24, 2, 5), "skirt", .25)
        o.append(tag(poils(brins(P[-1], d, 9, 5, .35, .7, 3)), "skirt", .25))
    # Coloquinte pendue a la hanche droite : percee de trous d'ou sort la lueur
    c = A3(-20.5, -8.5, 88.5)
    f = lambda u, w: (np.sin(w * PI) * 6.0 * (1 - .13 * np.abs(np.cos(u * PI * 9)) ** 3) * np.cos(TAU * u) + c[0], np.sin(w * PI) * 6.0 * (1 - .13 * np.abs(np.cos(u * PI * 9)) ** 3) * np.sin(TAU * u) + c[1], c[2] + np.cos(w * PI) * 5.2 - 1.0 * np.exp(-(w / .16) ** 2))
    o.append(tag(coque(grille(f, 13, 55)[:, :-1], "citrouille", None, tuple(c), .2, .2, .1, .1, 0, 54, 11, True, (0, 0, 0, 0), angle=24), "pelvis"))
    o.append(tag(net(pointe([c + (0, 0, 4.0), c + (.3, -.4, 6.6), c + (1.6, -.8, 8.0)], 1.3, .5, "bois2", 7, 6, None, [1, .6, .75]), 20), "pelvis"))
    for th, z in ((-.9, 1.2), (-.2, -1.6), (.45, 1.6), (-1.6, -1.4), (2.6, .6), (3.4, -1.6)):
        d = A3(math.sin(th) - .25, -math.cos(th), 0)
        d = unit(d)
        o += tags([net(x, 0) for x in cabochon(tuple(c + d * 5.75 * math.sqrt(1 - (z / 5.6) ** 2) + (0, 0, z)), 1.15, 1.15, "braise", "filn", tuple(d + (0, 0, z * .12)), .12, 9, .35)], "pelvis")
    o += tags(corde([c + (1.0, -.6, 7.4), c + (2.2, .8, 10.0), c + (4.2, 1.6, 12.6)], .55, "corde", None, 14, 2, 5), "pelvis")


def carrick_(o, k, tv, D):
    """Manteau de cocher en loques et ses trois collets, doubles d'orange."""
    bas_ = dechire(34, 7, (1.0, 8.0), 4)
    ouv = lambda z: float(np.interp(z, [30, 70, 100, 125, 150], [.95, .72, .60, .66, .62]))
    q, G = manteau(D, tv, 148, 29, lambda z: -ouv(z) * 1.08, lambda z: ouv(z), "drap", "drap2", "doubl", 2.4, (9.5, 17), 8, 1.7, bas_, seed=5, bord=1.1, n=46, m=100, nu=62, nv=17)
    o.append(fixe(q))
    n, m = G.shape[:2]
    # Pieces cousues sur les pans, devant et derriere
    ond = lambda q_: suit(q_, 99, 29)
    for u0, v0, w, h, m_, to in ((.86, .70, 6.0, 6.8, "carro", .12), (.10, .80, 5.2, 5.6, "toile2", -.1), (.44, .66, 6.6, 8.0, "toile2", .08), (.60, .86, 5.6, 5.0, "carro", -.15), (.30, .84, 4.6, 6.2, "jute", .1)):
        for p in cousu(G, u0, v0, w, h, 1.0, m_, None, "carre", to, (0, -1, 60), 6, 7, .4, points="fil"):
            o.append(ond(p))
    for u0, v0, w, h, to in ((.72, .80, 2.6, 4.2, .2), (.22, .62, 2.2, 3.4, -.3), (.36, .90, 3.0, 3.6, .1), (.55, .56, 2.0, 3.6, .3), (.93, .84, 2.2, 3.6, -.2), (.06, .60, 1.9, 3.0, .2)):      # trous : la doublure se voit
        L = cousu(G, u0, v0, w, h, .72, "doubl", None, "trou", to, (0, -1, 60), 7, 9, .06)
        o += [ond(p) for p in L]
        Q = getV(L[0])
        c_ = Q.mean(0)
        n_ = unit((c_ + (0, 1, -c_[2])) * (1, 1, 0))
        e_ = np.cross((0, 0, 1), n_)
        X = [c_ + e_ * math.cos(a_) * w * (1.05 + .10 * math.sin(3 * a_)) + A3(0, 0, 1) * math.sin(a_) * h * (1.03 + .08 * math.sin(5 * a_)) + n_ * .28 for a_ in np.linspace(0, TAU, 19)]
        o.append(ond(net(tube(X, .34, 4, M["drap2"]), 24)))
    # Fente du dos et sa couture qui lache
    P = np.array([dessus(G, i, m // 2, .9)[0] for i in range(17, 36)])
    o.append(ond(tirets(P, lambda p: p * (1, 1, 0) + (0, 1, 0), "fil", 2.6, 3.2, .26, .4, biais=PI / 2 + .2)))
    # Martingale au dos, deux boutons
    G2 = enroule(tv, D, (0, -1, 70), (0, -1, 170), np.linspace(PI - .95, PI + .95, 26)[None], (np.array([106.5, 104.5, 102.5])[:, None] - 70) / 100, 4.6, 34, 1.4)
    o.append(tag(coque(G2, "drap2", "doubl", (0, -1, 104), .6, .5, .2, .14, -.6, 22, 3, False, (1, 1, 1, 1), angle=26), "belly"))
    for j_ in (2, 23):
        p = G2[1, j_]
        o += bouton(p + unit((p + (0, 1, -p[2])) * (1, 1, 0)) * .9, (p + (0, 1, -p[2])) * (1, 1, 0), 1.35, "laiton", "belly", "cuirn")
    # Trois collets
    for i, (s1, off, ev, sd, trous) in enumerate(((1.0, 3.4, 2.6, 11, 3), (.70, 4.7, 2.2, 12, 3), (.42, 6.0, 1.6, 13, 2))):
        d_ = dechire(26, sd, (.0, .055 + .02 * i), trous)
        de = lambda u, d_=d_: -np.clip(d_(u), 0, .20) * (.5 + .5 * np.random.default_rng(1).random())
        d2 = dechire(26, sd, (0, 1.0), 0)
        en = [(np.random.default_rng(sd + 40 + j_).uniform(.06, .94), np.random.default_rng(sd + 60 + j_).uniform(.07, .15), np.random.default_rng(sd + 80 + j_).uniform(.010, .022)) for j_ in range(5)]
        ou = lambda u, d2=d2, en=en: -.055 * d2(u) - np.max([a_ * np.clip(1 - np.abs(u - c_) / w_, 0, 1) for c_, a_, w_ in en], 0)
        a0 = .50 + .05 * i
        C = collet(k, a0, TAU - a0, .02, s1, np.interp(np.linspace(0, 1, 16)[:, None], [0, .3, 1], [1.8, off * .8, off]), 11 - i, .55, ou, 16, 72, sd, haut=.5 * i, evase=ev)
        o.append(fixe(tag(coque(C, "drap", "drap2" if i < 2 else "doubl", (0, 0, 120), .6, .95, .22, .15, 0, 46, 8, False, (0, 1, 1, 1), True, doublure="doubl", angle=30), "poncho")))
        if i == 1:
            for p in cousu(C, .40, .62, 3.6, 3.0, .8, "carro", None, "carre", .1, (0, 0, 120), 6, 7, .4, points="fil"):
                o.append(tag(p, "poncho"))
    # Col droit, casse, rabattu a droite
    def col(u, w):
        a = .62 + (TAU - 1.24) * u
        s = np.sin(a)
        r = 9.4 + 3.4 * w ** 1.2 + .35 * pli(a * 9) * w
        z = 153.5 + (8.2 - 1.6 * np.cos(a) + 1.2 * np.sin(a * 2)) * w - 1.6 * (1 + np.cos(a)) * .5
        return s * r, 1.4 - np.cos(a) * r * .98, z
    o.append(tag(coque(grille(col, 9, 56), "drap", "drap2", (0, 1.4, 156), .6, .8, .2, .14, 0, 44, 7, False, (0, 1, 1, 1), True, doublure="doubl", angle=28), "neck"))
    # Agrafe de chaine rouillee
    a, b = A3(8.6, -11.4, 147.5), A3(-8.8, -11.2, 147.0)
    for p in (a, b):
        o += [tag(net(H.blob(tuple(p + (0, -.6, 0)), (1.6, 1.1, 1.6), "rouille2", sub=2), 20), "chest")]
    o += tags(chaine_([a, a * .5 + b * .5 + (0, -3.6, -5.2), b], 1.25, "rouille", .66, 5, 9), "chest")


def bras_(o, k):
    """Manches trop larges, retournees, bourrees de paille ; gants de cuir rapieces."""
    for s, c_ in ((1, "l"), (-1, "r")):
        manche_(k, "drap", c_, ((-.06, .10, .55, 1.0), (2.8, 3.0, 2.4, 1.8)), (-.06, 1.0), 5 + s, None, 5, 1.2, ((.10, .10, 45, 1.2), (.55, .10, 40, .8)), dome=.55, m=36, n=20, nv=14)
        q = gaine(k.vb, k.A, k.c, k.b, (.10, 1.08), ((.10, .22, .5, .95, 1.08), (3.2, 2.6, 2.2, 2.8, 2.2)), "drap", None, 5, 1.1, ((.90, .10, 45, 1.0), (.45, .10, 34, .6)), 20, 36, .5, seed=4 + s, nv=13, far=18, cotes=(0, 0))
        for t, th, w, h, m_ in (((.62, .5, 5.0, 6.0, "carro"),) if s > 0 else ((.70, .2, 6.0, 7.0, "cuirv"), (.36, 2.4, 5.0, 5.0, "toile2"))):
            for p in colle(q, k.c, k.b, th, t, w, h, m_, None):
                k.membre(p, "lowerarm_l", c_)
        k.membre(q, "lowerarm_l", c_)
        # Parement retourne, orange, dechire
        d, f, l = repere(k.c, k.b)
        L_ = np.linalg.norm(k.b - k.c)
        bas_ = dechire(12, 20 + s, (0, .05), 0)

        def par(u, w, bas_=bas_):
            a = TAU * u
            t = .30 - (.21 - bas_(u) - .03 * (np.sin(a * 3) > .6)) * w
            r = 7.4 + 1.9 * w + .35 * pli(a * 7) * w
            P = k.c + (k.b - k.c) * t[..., None] + (f * np.cos(a)[..., None] + l * np.sin(a)[..., None]) * r[..., None]
            return P[..., 0], P[..., 1], P[..., 2]
        k.membre(coque(grille(par, 6, 45)[:, :-1], "doubl", "drap2", tuple(k.c + (k.b - k.c) * .6), .5, .8, .2, .14, 0, 36, 5, True, (0, 1, 0, 0), True, angle=30), "lowerarm_l", c_)
        C = k.c + (k.b - k.c) * .20
        K = ronde(lambda a: C + (f * math.cos(a) + l * math.sin(a)) * 5.4, lambda a: f * math.cos(a) + l * math.sin(a), 40, 9.5, (.38, tuple(-d)), 6 + s, .32, .24)
        k.membre(poils(K), "lowerarm_l", c_)
        for q in tags(anneau_libre(k.c + (k.b - k.c) * .06, d, 4.4, "corde", .62, 2, 30, 8), "lowerarm_l"):
            k.membre(q, "lowerarm_l", c_)
    for c_ in (1, -1):
        o.append(gant_(k, c_, "cuirv", .35, .42))
    # Dos de la main gauche : piece cousue
    a, b = k.c, A3(*j("middle_01", 1))
    d = unit(b - a)
    n = unit(np.cross(d, A3(*j("index_01", 1)) - A3(*j("pinky_01", 1))))
    n = n if n @ A3(1, 0, .6) > 0 else -n
    u = np.cross(d, n)
    for s in (1, -1):
        c = a + (b - a) * .62 + n * 2.1
        c = c * (s, 1, 1)
        n_, u_, d_ = n * (s, 1, 1), u * (s, 1, 1), d * (s, 1, 1)
        if s > 0:
            o.append(tag(tirets([c - u_ * 1.6 - d_ * 1.6, c + u_ * 1.6 - d_ * 1.4, c + u_ * 1.4 + d_ * 1.8, c - u_ * 1.6 + d_ * 1.6, c - u_ * 1.6 - d_ * 1.6], tuple(n_), "fil", 1.0, 1.0, .15, .22, biais=PI / 2, n=60), "hand_l"))


def jambes_(o, k):
    """Pantalon rapiece, ficele aux genoux ; botte de cuir a gauche, sac ficele a droite."""
    from h_marla import seul
    for s, c_ in ((1, "l"), (-1, "r")):
        a, b = k.p + (0, .4, 21 if s > 0 else 9), k.h + (.6, -.4, 1.0)
        L_ = b[2] - a[2]
        tg = (k.g[2] - 6 - a[2]) / L_
        q = fourreau(a, b, (0, 1), ([0, .06, tg - .10, tg, tg + .10, .80, 1], [7.0, 8.0, 8.5, 7.0, 9.2, 10.2, 9.2]), "toile", None, 6, 1.0, 30, 48, fronce=((tg - .07, .06, 60, 1.0), (tg + .08, .06, 60, 1.1), (.07, .07, 50, 1.2), (.70, .10, 34, .7), (.92, .06, 40, .7)), seed=6 + s, nv=20)
        for th, t, w, h, m_ in (((.25, tg + .16, 9.5, 9.0, "carro"), (2.9, .72, 10.5, 11, "jute"), (3.4, .22, 8, 9, "cuirv")) if s > 0 else ((-.15, .66, 9.5, 11, "toile2"), (.2, .20, 8.0, 8.5, "jute"), (3.0, .46, 9.5, 9.5, "carro"))):
            for p in colle(q, a, b, th, t, w, h, m_, None):
                k.membre(p, "auto", c_)
        k.membre(q, "auto", c_)
        c = a + (b - a) * tg
        for i in range(2):
            for p in anneau_libre(c + (0, 0, 1.4 * i - .7), (.06, .05 * (-1) ** i, 1), 7.6, "corde", .70, 2, 34, 9, seg=4):
                k.membre(p, "calf_l", c_)
        n0 = c + A3(5.6, -5.4, 0)
        k.membre(net(H.blob(tuple(n0), (1.4, 1.2, 1.3), "corde", sub=1), 20), "calf_l", c_)
        for d, l in (((.35, -.25, -1), 10), ((.05, -.35, -1), 7)):
            for p in corde([n0, n0 + unit(d) * l * .5 + (.5, -.4, 0), n0 + unit(d) * l], .5, "corde", None, 14, 2, 5):
                k.membre(p, "calf_l", c_)
        K = ronde(lambda x: c + A3(math.sin(x) * 7.0, -math.cos(x) * 7.0, -1.6), lambda x: A3(math.sin(x), -math.cos(x), 0), 22, 6.5, (.50, (0, 0, -1)), 8 + s, .30, .3)
        k.membre(poils(K), "calf_l", c_)
        B0 = a + (0, 0, .5)
        K = ronde(lambda x: B0 + A3(math.sin(x) * 6.3, -math.cos(x) * 6.3, 1.0), lambda x: A3(math.sin(x), -math.cos(x), 0), 44, 8.5, (.40, (0, 0, -1)), 12 + s, .32, .26)
        k.membre(poils(K), "calf_l", c_)
    bassin_ = bassin(k, "toile", 82, 102, 1.4)
    o.append(bassin_)
    # Botte gauche : cuir use, semelle qui baille, lacets orange
    with seul(k, "l"):
        F = chausse(k, "cuirn", "sombre", 31, .8, 1.08)
        bout(k, F, "cuirv", 14.0, 800)
        for z, m_ in ((16.0, "cuirv"), (22.5, "cuirv")):
            anneau_membre(k, k.vj, F, k.p, k.g, (z - k.p[2]) / (k.g[2] - k.p[2]), 1.1, .9, m_, "rouille2", .6, .3, "calf_l", "l", 26)
        Q = k.vj.onto(F, [(k.e[0] + x, k.e[1] - 1.0 + y, 6) for x, y in ((-2.6, 0), (0, .6), (2.8, 0))], (0, 0, 1), .3)
        k.membre(tirets(Q, (0, 0, 1), "fil", 1.2, 1.8, .2, .35, biais=PI / 2), "foot_l")
    # Pied droit : sac de jute ficele
    with seul(k, "r"):
        n0 = len(o)
        F = chausse(k, "jute", "cuirv", 17, .4, 1.02)
        for q in o[n0:]:
            if q.data.materials[0].name.startswith("jute"):
                P, N = getV(q), getN(q)
                h = .42 * pli(P[:, 1] * 1.5 + 1.8 * np.sin(P[:, 0] * .8) + P[:, 2] * .5) * sstep(1.2, 4.0, P[:, 2]) + .35 * pli(np.arctan2(P[:, 0] - k.p[0] * np.sign(P[:, 0]), P[:, 1] - k.p[1]) * 9) * sstep(7, 11, P[:, 2])
                setV(q, P + N * h[:, None])
                repere_etoffe(q, (0, 0), 9.0)
        for y, r in ((-4.5, 0), (-10.0, 0)):
            S_1 = [k.vj.onto(F, [(k.p[0], y, 3.0)], (-1, 0, 0), .5)[0]] + list(k.vj.onto(F, [(k.p[0] + x, y, 4.0) for x in (-3.2, 0, 3.2)], (0, 0, 1), .5)) + [k.vj.onto(F, [(k.p[0], y, 3.0)], (1, 0, 0), .5)[0]]
            for p in corde(np.array(S_1), .62, "corde", None, 20, 2, 5):
                k.membre(p, "foot_l")
        for z in (9.5, 12.0):
            for p in anneau_libre(k.p + (0, -.2, z - k.p[2]), (.1, .12, 1), 5.7, "corde", .68, 2, 34, 9):
                k.membre(p, "foot_l")
        k.membre(poils(brins((k.e[0] + .4, k.e[1] - 6.4, 3.6), (.1, -1, .15), 24, 5.0, .45, 1.2, 4)), "foot_l")


def dos_(o, k):
    """Le bout de piquet qu'il n'a jamais rendu, et sa pancarte clouee de travers : un corbeau barre."""
    a, b = A3(3.0, 21.5, 84.0), A3(-19.5, 19.0, 163.0)
    d = unit(b - a)
    L = [tailler(poutre([a, a * .66 + b * .34 + (.4, .4, 0), a * .33 + b * .67 - (.3, 0, 0), b], [3.0, 3.2, 3.1, 2.9], [2.7, 2.8, 2.7, 2.6], "bois2", (0, 1, 0), 6, 10, 14, 22), 5.0, .7, 16)]
    g = np.random.default_rng(3)
    u = unit(np.cross(d, (0, 1, 0)))
    w = np.cross(d, u)
    for i in range(9):                                                             # eclats de la cassure
        p = b + u * g.uniform(-2.1, 2.1) + w * g.uniform(-1.8, 1.8)
        L.append(net(pointe([p - d * 1.5, p + d * g.uniform(3, 8) + g.normal(0, .4, 3)], g.uniform(.7, 1.3), .04, "bois_", 4, 4), 10))
    L.append(net(pointe([a + d * .5, a - d * 5, a - d * 10], 3.0, .2, "bois2", 5, 5, None, [1, .7, .05]), 12))
    # Pancarte : trois planchettes et leur dessin a la chaux
    c = a + (b - a) * .60 + (3.0, 4.0, 0)
    e = unit(A3(1, .05, -.20))
    h = np.cross(e, (0, 1, 0))
    h = h if h[2] > 0 else -h
    n = unit(np.cross(e, h))
    n = n if n[1] > 0 else -n
    dents = np.random.default_rng(5).uniform(-1.6, 1.4, (3, 2))
    G = np.array([[c + e * (x * 14.0 + (0 if abs(x) < .9 else np.sign(x) * dents[int(min(2, (1 - y) * 1.5)), int(x > 0)])) + h * y * 9.6 + n * .35 * math.sin(x * 2 + y * 3) for x in np.linspace(-1, 1, 15)] for y in np.linspace(1, -1, 10)])
    q = coque(G, "planche", None, tuple(c - n * 30), .9, .3, .15, .1, -.5, 14, 9, False, (0, 0, 0, 0), True, angle=22)
    centre_sur("planche", "interdit", G, .5, .5, 17.5, (.030, .026, .034))
    L.append(q)
    for y in (3.2, -3.2):                                                          # joints des planchettes
        L.append(net(tube([c + e * x + h * (y + .1 * math.sin(x)) + n * 1.0 for x in (-14, -5, 4, 14)], .26, 4, M["bois2"]), 20))
    for x, y in ((-2.2, 6.6), (1.8, 6.2), (-1.6, -6.6)):
        L.append(net(H.blob(tuple(c + e * x + h * y + n * 1.1), (.85, .5, .85), "rouille", sub=1), 20))
    for i in range(7):
        s = 1 if i % 2 else -1
        p = c + e * s * 13.6 + h * g.uniform(-8.5, 8.5) + n * .2
        L.append(net(pointe([p - e * s, p + e * s * g.uniform(1.5, 4.5) + g.normal(0, .3, 3)], g.uniform(.5, .8), .04, "planche", 4, 4), 10))
    o += tags(L, "chest")
    for t in (.28, .84):                                                            # tours de corde autour du piquet
        p = a + (b - a) * t
        for i in range(3):
            o += tags(anneau_libre(p + d * (1.5 * i), d + A3(.08 * (-1) ** i, 0, 0), 4.3, "corde", .72, 2, 30, 8), "chest")

if __name__ == "__main__":
    recule(1.10, 9)
    principal2(globals())
