"""Solveig, la Porte-Flambeau : jeune femme de Skarn, grand manteau de mouton retourne, mitaines, lanternes de glace au dos, torche geante a flamme bleue et or (voir CHAMPIONS_60.md, 85).

Lancer : pool.ps1 'h_solveig:croquis85' | 'h_solveig:champion85' | 'h_solveig:arme85'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot85 import *

brancher(sys.modules[__name__])
SQUELETTE = "Quinn"
TEINT = (.760, .520, .430)
BLOND, BLONDC, BLONDS = A3(.740, .650, .490), A3(1.0, .960, .850), A3(.380, .290, .185)
LAINE, LAINEC, BOUE = A3(.440, .340, .220), A3(.800, .690, .520), A3(.200, .135, .085)


# ------------------------------------------------------------------ Matieres
def matieres_():
    taches()
    tissage("tricot", 256, 12)
    motif_frises("nord", ((.26, .30, "plein", 1, 1), (.32, .46, "dents", 13, 1), (.50, .76, "losange", 7, 1), (.80, .92, "dents_", 13, 1), (.94, .97, "plein", 1, 1)))
    motif_frises("moufles", ((.02, .06, "plein", 1, 1), (.10, .44, "losange", 4, 1), (.50, .58, "traits", 14, 1), (.62, .90, "chevron", 6, 1), (.94, .98, "plein", 1, 1)))
    motif_frises("bandeau", ((.10, .17, "plein", 1, 1), (.25, .75, "losange", 3, 1), (.83, .90, "plein", 1, 1)))
    veines()
    mats3(peauret=S_((.430, .255, .130), lo=.50, hi=1.6), peaum=S_((.430, .255, .130), lo=.50, hi=1.6), peau2=S_((.270, .145, .070)), envers=S_((.700, .620, .480)), indigo=S_((.035, .085, .200)), bandb=S_((.035, .085, .200)), indigo2=S_((.016, .036, .090)), pantal=S_((.062, .074, .102), lo=.5, hi=1.7), feutreb=S_((.205, .160, .130), lo=.5, hi=1.6), tricotm=S_((.055, .125, .270)), fil=S_((.880, .760, .520)), filb=S_((.090, .220, .480)),
          cuirb=CUIR_((.165, .078, .036)), cuirn=CUIR_((.060, .034, .026)), corde=((.470, .350, .200), dict(rough=.85, edge=1.2, scale=.08, ao=4, bump=.15, cavity=1.0)), laiton=LAITON_((.560, .330, .095)),
          bouleau=((.560, .500, .420), dict(rough=.62, edge=1.5, scale=.07, ao=6, bump=.20, cavity=.95)), boisn=((.150, .082, .046), dict(rough=.55, edge=1.8, scale=.07, ao=7, bump=.22, cavity=.95)), os_=((.660, .580, .440), dict(rough=.45, edge=1.3, scale=.06, ao=5, bump=.08, cavity=.9)), charbon=((.030, .024, .026), dict(rough=.7, edge=2.0, scale=.06, ao=6, bump=.3, cavity=.9)),
          cire=((.760, .640, .440), dict(rough=.4, edge=1.2, scale=.06, ao=5, bump=.04, cavity=.7)), rune=GLOW_((.16, .55, 1.0)), braise=GLOW_((1.0, .42, .05)), braise2=GLOW_((1.0, .74, .26)))
    acier_("fer_f", (.070, .068, .080), rough=.46, lo=.40, hi=2.2, edge=2.3, bump=.14, scale=.06)
    acier_("fer_c", (.230, .235, .270), rough=.36, lo=.55, hi=1.7)
    brode("peauret", "taches", 30.0, (.56, .50, .46), None, .0, .85, ton=True)
    brode("peaum", "taches", 30.0, (.56, .50, .46), None, .0, .85, ton=True)
    brode("peau2", "nord", 9.0, (.600, .450, .250), (.8, 9.6), .0, .85, .4)
    brode("pantal", "taches", 20.0, (1.8, 1.7, 1.6), None, .0, .6, ton=True)
    brode("pantal", "tricot", 3.4, (.030, .036, .054), None, .0, .6)
    brode("feutreb", "taches", 16.0, (.55, .52, .50), None, .0, .85, ton=True)
    brode("tricotm", "moufles", 13.0, (.800, .720, .560), None, .0, .9)
    brode("tricotm", "tricot", 1.8, (.028, .066, .150), None, .0, .45)
    brode("bandb", "nord", 7.6, (.840, .740, .550), None, .0, .92)
    brode("indigo", "bandeau", 4.0, (.830, .740, .560), None, .0, .92)
    brode("bouleau", "veines", 9.0, (.130, .100, .085), None, .0, .8)
    brode("cuirb", "taches", 12.0, (.55, .50, .46), None, .0, .8, ton=True)
    for n, c in (("laiton", (.74, .54, .24)), ("fer_f", (.20, .20, .23)), ("fer_c", (.46, .47, .52)), ("rune", (.35, .75, 1)), ("braise", (1, .50, .10)), ("braise2", (1, .82, .40)), ("bouleau", (.74, .67, .56)), ("boisn", (.30, .19, .12)), ("os_", (.80, .72, .56)), ("cire", (.88, .78, .58))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ La torche
def torche():
    """Torche des veilles : fut de bouleau grave de runes, poignee de laine et de cuir, couronne de fer, flamme bleue a coeur d'or."""
    L, g = [], np.random.default_rng(85)
    P = [(0, .4, -58), (.3, -.7, -34), (0, 0, -8), (-.2, .5, 24), (.5, -.6, 56), (0, 0, 88)]
    L.append(tailler(poutre(P, [2.0, 2.2, 2.1, 2.3, 2.7, 3.5], [2.1, 2.2, 2.1, 2.4, 2.8, 3.5], "bouleau", (1, 0, 0), 2.4, 11, 26, 20), 3.4, .55, 16, 2))
    S = spline(np.array(P, float), 200)
    au = lambda z: S[int(np.clip((z + 58) / 146 * 199, 0, 199))]
    for i in range(15):                                                             # taches noires de l'ecorce
        z, a = g.uniform(20, 84), g.uniform(0, TAU)
        R = float(np.interp(z, [-58, 24, 88], [2.1, 2.45, 3.5]))
        q = np.linspace(-.7, .7, 5) * g.uniform(.5, 1.0) + a
        L.append(net(tube([au(z) + A3(math.cos(x) * R, math.sin(x) * R, .3 * math.sin(x * 3)) for x in q], [.05, .34, .42, .30, .05], 4, M["charbon"]), 0))
    poignee(L, -13, 13, 2.25, "cuirb", "filb", 1.8, 1.05)
    bagues(L, [(-15, 1.5, 3.4), (15, 1.5, 3.4), (-40, 1.2, 3.1), (46, 1.6, 3.8)], "fer_f", seg=10)
    for z, h in ((-20, 3.0), (21.5, 3.6)):                                          # laine nouee au-dessus et au-dessous de la main
        L += [mouton([(0, 0, z - h), (.2, .2, z), (0, 0, z + h)], 2.5, 1.0, 44, 760, LAINE, LAINEC, int(z) % 7, "auto", .4, (.8, 1.1, .8))]
        for k in (-1, 1):
            L.append(anneau_(A3(0, 0, z + k * h * .55), (1, 0, 0), (0, 1, 0), 3.7, .42, "filb", 17, 5))
    # Talon ferre
    L.append(net(lathe([(1.7, -50), (3.0, -51), (3.3, -54), (3.1, -58), (2.3, -61), (1.2, -66), (.05, -74)][::-1], 8, M["fer_f"], "talon"), 18))
    # Runes qui luisent, gravees le long du fut
    R_ = (((0, 0), (0, 5)), ((0, 5), (1.3, 3.8)), ((0, 3), (1.3, 1.8))), (((0, 0), (0, 5)), ((0, 4.6), (1.4, 3.2)), ((1.4, 3.2), (0, 2.0))), (((-.8, 0), (.8, 5)), ((.8, 0), (-.8, 5))), (((0, 0), (0, 5)), ((-1.2, 3.6), (1.2, 5.0))), (((-.8, 0), (-.8, 5)), ((.8, 0), (.8, 5)), ((-.8, 3.2), (.8, 1.8)))
    for s in (1, -1):
        for i, z in enumerate((52, 59.5, 67, 74.5, 82)):
            r = float(np.interp(z, [24, 56, 88], [2.4, 2.8, 3.5])) + .12
            for a, b in R_[(i + (s < 0)) % 5]:
                q = [au(z) + A3(s * math.sqrt(max(r * r - y * y * .8, .5)), y * .95, h - 2.5) for y, h in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b)]
                L.append(net(tube(q, .30, 4, M["rune"]), 0))
    # Tete : fagot goudronne, braises, couronne de fer a six griffes
    L.append(tailler(net(lathe([(.1, 87), (4.4, 88), (6.0, 92), (6.3, 98), (5.6, 104), (4.0, 108), (.1, 109)], 12, M["charbon"], "fagot"), 18), 2.6, .8, 14))
    for i in range(13):
        a, z0 = i * TAU / 13 + g.uniform(-.1, .1), g.uniform(88, 91)
        e = A3(math.cos(a), math.sin(a), 0)
        L.append(net(tube([e * 4.8 + (0, 0, z0), e * 6.6 + (0, 0, 97), e * g.uniform(4.6, 6.4) + (0, 0, g.uniform(107, 113))], [1.0, 1.15, .7], 5, M["charbon" if i % 3 else "braise"]), 18))
    for z, r in ((92.5, 7.2), (102.5, 7.4)):
        L.append(net(tube([A3(math.cos(a) * r, math.sin(a) * r, z + .5 * math.sin(a * 3)) for a in np.linspace(0, TAU, 25)], .85, 5, M["cuirb"]), 24))
    L.append(net(lathe([(3.4, 80), (4.6, 81), (5.0, 83.5), (4.2, 85), (5.4, 87.5), (6.4, 89), (5.2, 90)], 12, M["fer_f"], "collier"), 18))
    for z, r in ((81.2, 4.9), (89, 6.6)):
        L.append(anneau_((0, 0, z), (1, 0, 0), (0, 1, 0), r, .5, "laiton", 19, 5))
    for i in range(6):                                                               # griffes de fer, comme une fleur de givre
        a = i * TAU / 6 + .26
        e = A3(math.cos(a), math.sin(a), 0)
        L.append(net(pointe([e * 5.6 + (0, 0, 86), e * 10.6 + (0, 0, 93), e * 12.6 + (0, 0, 104), e * 10.4 + (0, 0, 114), e * 13.6 + (0, 0, 122)], 1.55, .05, "fer_f", 11, 5, (tuple(np.cross(e, (0, 0, 1))), .60), [1, 1.05, 1.0, .7, .04]), 14))
        L.append(net(pointe([e * 12.2 + (0, 0, 101), e * 15.4 + (0, 0, 104.5), e * 16.0 + (0, 0, 109)], .85, .05, "fer_f", 6, 5, None, [1, .8, .04]), 14))
        L.append(net(H.blob(tuple(e * 11.0 + (0, 0, 93.4)), (1.05, 1.05, 1.05), "laiton", sub=1), 16))
    L.append(anneau_((0, 0, 104.5), (1, 0, 0), (0, 1, 0), 12.2, .72, "fer_f", 25, 5))
    # La flamme
    L += brasier((0, 0, 97), 62, 11.5, n=9, seed=4, coeur=5, lum=.42)
    L += etincelles((0, 0, 104), 62, 15, 12, 5, r=.75)
    # Petites choses pendues : clochette de fer, glacon, ruban de laine brule
    p = A3(0, -3.6, 80)
    for (x, y, l), m_ in zip(((-1.4, -5.6, 9), (1.6, -6.0, 13)), ("os_", "laiton")):
        q = A3(x, y, 80 - l)
        L.append(net(tube([p, (p + q) / 2 + (0, -.8, .8), q], .30, 4, M["corde"]), 26))
        L += clochette(q - (0, 0, 2.2), 1.7, m_) if m_ == "laiton" else [net(pointe([q, q + (.4, 0, -3.0), q + (1.6, 0, -6.0)], 1.1, .05, m_, 7, 6, None, [.8, 1, .04]), 20)]
    ruban_(L, (0, .4, 45), 26, 2.2, "indigo", None, 2, (.15, .85, -.75))
    ruban_(L, (0, .2, 45), 17, 1.8, "envers", None, 5, (-.25, .80, -.55))
    return L


arme_seule = torche
AXE = lambda: vers_main(unit(A3(.10, -.66, .74)))                                  # torche levee, flamme a cote du visage


# ------------------------------------------------------------------ La tete
def tete_(k):
    sk = np.array(TEINT)
    rouge = tuple(sk * (1.12, .42, .36))
    v, T = tete4(k, TEINT, dict(menton=(0, .35, 1.05), menton2=(-.55, .30, .95), angle=(-.55, -.10, .95), joue=(.55, -1.25, .75), pommette=(.55, -.75, -.15), nez=(0, 1.10, .95), base_nez=(0, .40, .70), aile=(-.20, .25, .55), racine=(.0, .70, -.15), arcade=(.10, .85, .30), front=(0, -.35, -.20), tempe=(.35, 0, 0), bouche=(-.20, -.10, .45), levre=(0, -.45, .35), coin_ext=(.10, -.05, -.05), coin_int=(.05, 0, 0), haut=(0, 0, -.35), cote=(.20, 0, 0), nuque=(0, -.25, 0)), 12500, 1.0,
                 iris=(.200, .400, .560), sourcil=tuple(BLONDS * .95), levres=(.600, .230, .195), fronce=.10, epais=.95, cils=True, taches=36, regard=(-.05, .02), retouche=sourire(.35, .55),
                 sourcils=[(1.20, 2.05), (2.4, 2.55), (4.0, 2.80), (5.2, 2.45), (6.0, 1.75)],
                 marques=[([(3.2, -2.7), (4.7, -2.5), (6.2, -1.9)], [.25, 1.25, .25], rouge, .26, True), ([(3.8, -3.0), (5.0, -2.9), (5.8, -2.5)], [.10, .60, .10], tuple(sk * (1.05, .34, .30)), .24, True), ([(-.5, -3.0), (0, -3.5), (.5, -3.0)], [.25, .62, .25], rouge, .40, False),
                          ([(0, -9.0), (0, -9.4)], [.55, .4], rouge, .25, False), ([(2.5, -4.6), (3.6, -5.2), (4.9, -5.0), (5.6, -4.2)], [.02, .20, .26, .02], (.060, .045, .045), .42, False), ([(3.5, -5.7), (4.6, -5.9)], [.03, .12], (.060, .045, .045), .36, False)])
    cap = v.nu - .35
    T.append(tag(tailler(crane_cheveux(v, BLOND * .86, 7.0, 1.9, -7.2, .55, 0, 6.0, faces=2000, gonfle=.15, pointe_=.4), 2.2, .6), "head"))
    J_ = []                                                                        # de la raie aux nattes : meches longues, deux rangs
    for s in (1, -1):
        fin = A3(s * .80, .36, -.60)
        for i, a in enumerate(np.linspace(-1.02, 2.35, 20)):                         # a : du front (-) a la nuque (+), le long de la raie
            d0 = A3(s * .035, math.sin(a), math.cos(a))
            k_ = sstep(.9, -1.0, a)
            m1 = unit(d0 * .62 + A3(s * (.62 + .1 * k_), .10 - .18 * k_, .10 + .22 * k_))
            m2 = unit(A3(s * .97, .30 + .04 * a, .10 + .16 * k_ - .10 * a))
            J_.append((d0, m1, m2, fin) if a < 1.5 else (d0, unit(d0 + fin * .8), fin))
        for i, a in enumerate(np.linspace(-.95, 1.9, 13)):
            d0 = unit(A3(s * .50, math.sin(a) * .9, math.cos(a) * .9))
            J_.append((d0, unit(d0 * .5 + A3(s * .75, .20, .05)), unit(A3(s * .95, .34, -.10)), fin))
    T += longues(v, cap, J_, 1.30, BLOND * .95, BLONDC, 10, .26, (.35, .62, .60, .30), seed=3)

    def flux(P):                                                                   # cheveux fins par-dessus, meme courant
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        s = np.where(x >= 0, 1.0, -1.0)
        d = unit(np.stack([s * 7.6, 0 * x + 4.4, 0 * x - 5.2], 1) - P)
        k = sstep(2.0, 6.5, z)[:, None]
        return d * (1 - .5 * k) + np.stack([s * 1.0, .30 - .10 * y, 0 * x], 1) * k
    li = lisiere(7.2, 2.4, -7.0, .3)
    T.append(peigne(v, cap, 90, flux, lambda P: 7.5 + 1.5 * (P[:, 1] > 3), .24, BLOND * .95, BLONDC, lambda P: li(P) & (np.abs(P[:, 0]) > .25), 3, (.55, .85, .85, .55), jeu=.02))
    # Deux nattes qui passent devant les epaules
    for s in (1, -1):
        X = [E0 + (s * 6.4, 4.8, -4.6), E0 + (s * 8.9, 3.8, -9.6), E0 + (s * 10.6, -1.4, -15.0), E0 + (s * 11.0, -9.6, -20.5), E0 + (s * 10.6, -13.4, -29.0), E0 + (s * 9.4, -14.6, -38.0), E0 + (s * 9.0, -15.0, -45.0)]
        T += natte(X, (1.7, 2.15, 2.25, 2.1, 1.75, 1.3), BLOND, BLONDC, 17, "hair", (1, -1), .80, 7 + s)
        q = spline(np.array(X), 100)
        e, d = q[92], unit(q[92] - q[86])
        T.append(tag(net(tube([e - d * 2.4, e - d * 1.8, e + d * .6, e + d * 1.2], [1.5, 1.9, 1.9, 1.4], 8, M["filb"]), 22), "hair"))
        g = np.random.default_rng(5 + s)
        K = []
        for i in range(12):
            a = i * TAU / 12
            f = A3(math.cos(a), .8 * math.sin(a), 0)
            l = g.uniform(6.5, 9.5)
            K.append(([e + f * .5, e + d * l * .35 + f * 1.25, e + d * l * .7 + f * 1.2, e + d * l + f * .3], .62, BLOND, BLONDC, f))
        T.append(tag(poils(K), "hair"))
        x = X[1] + unit(X[2] - X[1]) * .5
        T.append(tag(net(tube([x - d * 0 + (0, 0, 1.0), x + (0, 0, -.8)], [2.55, 2.55], 9, M["filb"]), 22), "hair"))
    # Bandeau de laine, meches folles
    q, G = bandeau_(v, 3.7, 1.9, 1.8, "indigo", "envers", 1.15, .55, .42)
    T.append(q)
    r = np.random.default_rng(2)
    K = []
    for i in range(34):
        x = r.uniform(-6.0, 6.0)
        p = v.onto(v.nu, [tuple(E0 + A3(x, 0, 7.0 - .055 * x * x))], (0, -1, 0), .35)[0]
        s = 1 if x > 0 else -1
        l = r.uniform(1.8, 4.2) + .35 * abs(x)
        K.append(([p + (0, .8, .8), p + (s * .5, -.7, -l * .25), p + (s * (1.0 + .10 * abs(x)), -.5, -l * .65), p + (s * r.uniform(.9, 2.2), .1, -l)], .24, BLOND * r.uniform(.8, 1.1), BLONDC, A3(s * .3, -1, .1)))
    T.append(tag(poils(K), "head"))
    for s in (1, -1):                                                              # meche echappee devant l'oreille
        p = E0 + A3(s * 6.7, -3.2, 2.0)
        T.append(tag(meche4([p, p + (s * .9, -.8, -4.0), p + (s * .5, -1.0, -8.0), p + (s * 1.3, -.6, -12.5)], .62, BLOND, BLONDC, 10, (.4, 1, .9, .6, .03), dehors=(s * .7, -.7, 0), vrille=s * .5), "head"))
        T.append(tag(meche4([p + (0, 1.2, 0), p + (s * 1.1, .6, -3.6), p + (s * 1.4, .2, -6.6), p + (s * .8, -.2, -9.6)], .5, BLOND * .85, BLONDC, 9, (.4, 1, .9, .6, .03), dehors=(s, -.3, 0)), "head"))
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le corps
def champion85():
    reset()
    rig("Quinn")
    axes_main()
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(peauret=10.5, pantal=6.5, cuirb=7.0, feutreb=5.0)
    o = []
    k = Chair(o, "femme", {"chest": 1.06, "clav": 1.02, "spine": 1.10, "pelvis": 1.08, "neck": 1.02, "upper": 1.10, "fore": 1.08, "mi": 1.04, "hand": 1.02, "thigh": 1.06, "shin": 1.06})
    carrure(k, 2.8, 1.02)
    v, T = tete_(k)
    tv, D = k.vt, k.T
    o.append(tour_de_cou(k, 148.5, 157.0, 1.0, 2.3, "tricotm", "filb", 2.4, .55, av=1.8, m=64, cotes_=(16, .30))[0])
    G, sur = manteau_(o, k, tv, D)
    bras_(o, k)
    jambes_(o, k)
    ceinture_(o, k, tv, D, sur)
    portage(o, k, tv, D)
    leger(o, ("feutreb",), .60, 1500)
    for q in o + T:
        if q.name.startswith("cou"):                                                 # la peau du buste est toute cachee
            apply_mod(q, "DECIMATE", ratio=.40)
    L = torche()
    for q in L:
        setV(q, getV(q) - (0, 0, 12.0))                                              # la main tient plus haut
    o += pour_arme(incline(L, AXE()))
    log("corps")
    return o, T


def manteau_(o, k, tv, D):
    """Mouton retourne : cuir a l'exterieur, laine a l'interieur, qui deborde au col, au bord et au bas."""
    ou = lambda u: -3.5 * np.sin(np.asarray(u) * PI) ** 2 + 1.2 * np.sin(np.asarray(u) * 17)
    T0, ZB, W = 100.0, 52.0, .42
    sur_, sous = (lambda z: np.interp(z, [47, 70, 98, 120, 150], [-.02, -.12, -.36, -.46, -.30])), (lambda z: np.interp(z, [47, 80, 98, 150], [-.34, -.20, .10, .25]))
    q, G = croisee(D, tv, 149.5, ZB, sur_, sous, "peauret", "peau2", "envers", 2.6, (11.5, 15.0), 6, 1.5, ou, taille=T0, seed=3, bord=1.0, ep=.8, nu=76, nv=22, dessus=1.6, wave=W, fil=(.8, .35))
    o.append(q)
    s_ = surface(q)
    # Bourrelets de laine : bord croise, bas, col
    n = len(G)
    P = G[2:n - 1:3, 0] + unit((G[2:n - 1:3, 0] - (0, -1, 0)) * (1, 1, 0)) * 1.3
    o.append(suit(laine(P, 1.75, .95, 240, 2000, LAINE, LAINEC, 4, larg=(.9, 1, 1, 1, .9), sale=(53, 66, BOUE)), T0, ZB, W))
    P = G[-1, 1:-1:4] + (0, 0, .6)
    o.append(suit(laine(P, 2.2, 1.10, 400, 3000, LAINE, LAINEC, 5, larg=(.8, 1, 1.1, 1, 1.1, 1, .8), sale=(46, 55, BOUE)), T0, ZB, W))
    P = [(5.0, -15.5, 134.5), (9.6, -14.6, 139.8), (13.6, -9.0, 146.2), (14.2, .5, 150.8), (9.0, 9.4, 153.4), (0, 12.2, 154.2), (-9.0, 9.4, 153.4), (-14.2, .5, 150.8), (-13.6, -9.0, 146.2), (-9.0, -14.6, 138.6), (-3.0, -16.4, 131.0), (1.5, -17.0, 126.5)]
    o.append(laine(P, 3.6, 1.15, 420, 3100, LAINE, LAINEC, 7, "chest", (.6, .95, 1.1, 1.15, 1.2, 1.15, 1.1, .95, .6)))
    # Large galon indigo brode de frises, tout autour du bas
    n_ = lambda z: (149.5 - z) / (149.5 - ZB)
    o.append(suit(bande_sur(G, n_(68.5), n_(60.5), 1.15, "bandb", "filb", .012, .985, 96, 4), T0, ZB, W))
    # Coutures de tailleur : dos en trois panneaux, gros points clairs, passepoils
    for a in (2.42, -2.42, PI):
        zs = np.linspace(143, 70, 26)
        o.append(suit(net(tube(np.array([s_(a + .10 * math.copysign(1, a) * ((z - 100) / 50) ** 2 * (a != PI), z, .45) for z in zs]), .42, 5, M["peau2"]), 26), T0, ZB, W))
        for d in (.055, -.055):
            Q = np.array([s_(a + d + .10 * math.copysign(1, a) * ((z - 100) / 50) ** 2 * (a != PI), z, .35) for z in zs])
            o.append(suit(tirets(Q, lambda p: A3(p[0], p[1] + 1, 0), "fil", 2.4, 1.3, .22, .22), T0, ZB, W))
    for a in (1.45, -1.35):
        Q = np.array([s_(a, z, .35) for z in np.linspace(122, 71, 17)])
        o.append(suit(tirets(Q, lambda p: A3(p[0], p[1] + 1, 0), "fil", 2.4, 1.3, .22, .22), T0, ZB, W))
    # Empiecement brode sur les epaules, dans le dos
    H_, _ = tronc(k, D, PI - .92, PI + .92, lambda a: 149.0 + 0 * a, lambda a: 136.0 - 6.0 * np.exp(-((a - PI) / .35) ** 2) + 1.2 * np.abs(np.sin(a * 8)), "peau2", "filb", 4.3, 0, 41, 6, (0, 1, 1, 1), .7, .6, (.6, .3), "chest")
    o.append(H_)
    # Pieces rapportees, poches
    for u0, v0, w, h, m_, f_, t_ in ((.17, .62, 6.0, 6.4, "peau2", "poche", .04), (.61, .66, 5.6, 4.6, "peau2", "carre", .15), (.40, .70, 4.0, 4.6, "indigo2", "carre", -.12)):
        for x in cousu(G, u0, v0, w, h, .5, m_, None, f_, t_, (0, -1, 80), 6, 8, .5, points="fil", sur=q, bas=-1.2):
            o.append(suit(x, T0, ZB, W))
    # Brandebourgs : olives d'os et ganses bleues
    for i, z in enumerate((126.0, 117.0, 108.0)):
        a = float(sur_(z))
        p, c = s_(a - .16, z, 1.5), s_(a + .34, z + 1.0, 1.0)
        m = (p + c) / 2 + unit((p + c) * (1, 1, 0)) * 1.2
        o.append(tag(net(tube(spline(np.array([c + (0, 0, .9), m + (0, 0, 1.5), p + (0, 0, .5), p + (0, 0, -.7), m + (0, 0, -1.3), c + (0, 0, -.9)]), 17), .48, 5, M["filb"]), 26), "chest" if z > 112 else "belly"))
        o.append(tag(net(tube([p + (0, 0, 2.8), p + (0, 0, 1.6), p, p + (0, 0, -1.6), p + (0, 0, -2.8)], [.3, 1.05, 1.25, 1.05, .3], 7, M["os_"]), 24), "chest" if z > 112 else "belly"))
        o += tags(cabochon(tuple(c), 1.7, 1.5, "cuirb", "filb", tuple(unit(c * (1, 1, 0) + (0, 1, 0))), .7, 12, .35), "chest" if z > 112 else "belly")
    return G, s_


def bras_(o, k):
    """Grosses manches de peau, couture d'epaule, revers de laine, mitaines tricotees."""
    manche_(k, "peaum", "lr", ((-.05, .10, .55, 1.0), (4.1, 4.2, 3.3, 2.4)), (-.05, 1.0), 7, "peau2", 5, 1.2, ((.12, .10, 42, 1.4), (.50, .14, 36, 1.0)), (1, 0), dome=.62, m=44, n=24, nv=18)
    avant_(k, "peaum", "lr", ((.16, .50, .80, .94, 1.06), (2.9, 3.3, 3.0, 2.2, .9)), (.16, 1.06), 6, None, fronce=((.74, .14, 42, 1.2), (.26, .08, 45, .8)), plis=4, creux=.9)
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.34, .56), ((.34, .56), (4.3, 4.4)), "bandb", "filb", 4, .5, (), 5, 34, .45, .45, (1, 1), nv=4, seed=6), "lowerarm_l")
    TH = np.linspace(-PI, PI, 18)
    P = enroule(k.vb, k.A, k.c, k.b, TH[None], np.full((1, 18), .17), 2.4, 20, .5)[0]
    P[-1] = P[0]
    k.membre(laine(P, 2.1, 1.0, 110, 900, LAINE, LAINEC, 8), "lowerarm_l")
    for t in (.93, .80):                                                            # couture d'epaule et brassard brode
        TH = np.linspace(-PI, PI, 30)
        G = enroule(k.vb, k.A, k.b, k.a, TH[None], t + .05 * np.cos(TH)[None], 4.4, 22, 1.0, False)[0]
        G[-1] = G[0]
        if t > .9:
            k.membre(net(tube(G, .75, 5, M["filb"]), 26), "upperarm_l")
        else:
            N = lambda p: p - (k.b + (k.a - k.b) * ((p - k.b) @ (k.a - k.b)) / ((k.a - k.b) @ (k.a - k.b)))
            k.membre(tirets(G + [unit(N(p)) * .1 for p in G], N, "fil", 2.2, 1.3, .22, .24), "upperarm_l")
    # Mitaines et leur cordon
    o.append(moufle(k, 1, "tricotm"))
    o.append(moufle(k, -1, "tricotm", unit(A3(0, 0, 1) + unit(AXE())) ))
    for c_ in "lr":
        k.membre(gaine(k.vb, k.A, k.c, k.b, (-.02, .16), ((-.02, .16), (1.0, 1.3)), "indigo", "envers", 0, 0, (), 6, 26, .5, .4, (1, 0), nv=5), "lowerarm_l", c_)


def jambes_(o, k):
    """Culotte de laine, bottes de feutre a semelle de cuir, liens bleus croises, revers de laine."""
    jambe_(k, "pantal", ((-.02, .12, .45, .80, 1.0), (2.0, 2.4, 2.0, 1.6, 1.2)), plis=5, creux=1.1, fronce=((.06, .08, 45, 1.2), (.30, .10, 38, .8)))
    tibia_(k, "pantal", (.68, 1.04), ((.68, .80, .92, 1.04), (.2, 1.5, 2.7, 2.2)), ((.86, .08, 50, 1.4),), 5, 1.0)
    F = chausse(k, "feutreb", "sombre", 37, 0, 1.0)
    F2 = F - .8
    semelle(k, F2, "cuirn", 2.6)
    bout(k, F2, "cuirb", 13.0, 1000)
    vj = k.vj
    k.membre(tailler(plaque(vj, F2, .1, .9, np.maximum(np.maximum(2.0 - vj.Y, vj.Z - 9.0 - .3 * vj.Y), 1.0 - vj.Z), "cuirb", 800, .3), 3.0, .7), "foot_l")
    for s in (1, -1):                                                               # liens croises du pied au genou
        q = np.linspace(0, 1, 46)
        TH = s * (q * TAU * 2.25) + (PI if s < 0 else 0)
        G = enroule(vj, F2, k.p, k.g, TH[None], ((9.5 + 25 * q - k.p[2]) / (k.g[2] - k.p[2]))[None], 1.0, 18, 0)[0]
        k.membre(ruban(flou(G, 1.0, 0), 1.15, "filb" if s > 0 else "cuirb", None, tuple(k.g - k.p), "calf_l", 0, .45, .3, 60, dehors=tuple((k.g + k.p) / 2)), "calf_l")
    TH = np.linspace(-PI, PI, 22)
    P = enroule(vj, F, k.p, k.g, TH[None], ((33.0 - 1.6 * np.cos(TH) - k.p[2]) / (k.g[2] - k.p[2]))[None], .9, 22, .5)[0]
    P[-1] = P[0]
    k.membre(laine(P, 1.8, 1.0, 110, 900, LAINE, LAINEC, 9, sale=(26, 34, BOUE)), "calf_l")
    a = PI                                                                          # couture au talon
    P = enroule(vj, F2, k.p, k.g, np.full((1, 12), a), ((np.linspace(10, 33, 12) - k.p[2]) / (k.g[2] - k.p[2]))[None], 1.2, 20, 0)[0]
    k.membre(tirets(P, (0, 1, 0), "fil", 2.0, 1.2, .2, .22), "calf_l")


def ceinture_(o, k, tv, D, sur):
    """Large ceinture de cuir ; corne a huile, briquet, chandelles, meche de rechange."""
    q, G = tronc(k, D, -PI, PI, 105.5, 98.5, "cuirb", "cuirn", 4.6, 0, 53, 5, (1, 1, 0, 0), .8, 1.0, None, "belly")
    o.append(q)
    av = lambda x, z, e: tv.onto(D, [(x, 0, z)], (0, -1, 0), e)[0]
    c = av(-1.0, 102.0, 6.4)
    o += tags(boucle4(c, (0, -1, 0), (1, 0, 0), 4.0, 3.6, "laiton", .70), "belly")
    for a in (-1.9, -1.3, -.75, .75, 1.3, 1.9, 2.5, -2.5):
        p = enroule(tv, D, (0, -1, 70), (0, -1, 170), np.array([[a]]), np.array([[.32]]), 6.0, 38, 0)[0, 0]
        o.append(tag(net(H.blob(tuple(p), (1.0, 1.0, 1.0), "laiton", sub=1), 16), "belly"))
    P = np.array([c + (-3, -.4, 0), c + (-8.0, 1.2, -1.5), c + (-9.0, .8, -8.0), c + (-8.4, .2, -15.0)])      # bout de ceinture qui pend
    o.append(ruban(P, 2.4, "cuirb", "cuirn", (0, 0, 1), "pelvis", 0, .6, .4, 18, vrille=[0, 0, -PI / 2, -PI / 2], dehors=(0, 0, 95)))
    n = lambda a: A3(math.sin(a), -math.cos(a), 0)
    ond = lambda P: .25 * np.clip((100 - P[:, 2]) / 50, 0, 1)
    # Corne a huile, a gauche
    a = .95
    p = sur(a, 93, 3.4)
    e = A3(math.cos(a), math.sin(a), 0)
    L = pointe_ferree([p + e * -5.0 + (0, 0, 2.6), p + e * -1.0 + (0, 0, -1.6), p + e * 5.0 + (0, 0, -1.2), p + e * 9.4 + (0, 0, 4.4)], 3.3, "os_", "laiton", (.06, .72), (1, .95, .70, .20), 16, 9)
    for x in (-3.6, 6.4):
        L.append(net(tube(spline(np.array([p + e * x + (0, 0, 1.2), p + e * x * .7 + n(a) * -.4 + (0, 0, 6), sur(a + x * .02, 102, 5.6)]), 8), .36, 4, M["corde"]), 26))
    o += tags(L, "pelvis")
    # Trois chandelles de cire liees, a droite
    a = -.95
    p, e = sur(a, 90, 2.6), A3(math.cos(-.95), math.sin(-.95), 0)
    L = []
    for i, (x, h) in enumerate(((-2.3, 15), (0, 17.5), (2.3, 13.5))):
        b = p + e * x + n(a) * (.7 if i == 1 else 0)
        L.append(net(tube([b + (0, 0, h * .5), b + (0, 0, h * .48), b + (0, 0, -h * .5)], [.9, 1.2, 1.25], 8, M["cire"]), 24))
        L.append(net(tube([b + (0, 0, h * .5), b + (.2, 0, h * .5 + 1.6)], [.2, .14], 4, M["charbon"]), 0))
    for z in (2.0, -2.6):
        L.append(net(tube([p + e * x + n(a) * y + (0, 0, z) for x, y in ((-3.6, -1), (-3.4, 1.5), (0, 2.2), (3.4, 1.5), (3.6, -1))], .45, 5, M["filb"]), 26))
    o += tags(L, "skirt", ond)
    # Pochette a amadou et briquet de fer
    a = -1.75
    p = sur(a, 92, 2.4)
    d = n(a)
    L = [tailler(poutre([p + (0, 0, -5.4), p + (0, 0, 0), p + (0, 0, 4.4)], [4.0, 4.6, 3.8], [2.0, 2.6, 1.8], "cuirb", tuple(d), 3, 10, 6, 20), 3, .5), tailler(poutre([p + d * .7 + (0, 0, 5.0), p + d * 1.5 + (0, 0, 2.0), p + d * 1.7 + (0, 0, -.8)], [4.2, 4.6, 3.0], [1.6, 1.9, 1.5], "cuirn", tuple(d), 3, 10, 5, 20), 3, .5), net(H.blob(tuple(p + d * 3.4 + (0, 0, -.2)), (.9, .9, .9), "laiton", sub=1), 16)]
    o += tags(L, "pelvis")


def portage(o, k, tv, D):
    """Joug de bois courbe dans le dos : cinq lanternes de glace, de la plus haute a la plus lourde."""
    L = []
    for s in (1, -1):                                                              # montants
        L.append(tailler(poutre([(s * 9.0, 18.6, 92), (s * 8.2, 17.6, 122), (s * 7.8, 17.6, 148), (s * 7.4, 20.4, 169)], [1.9, 1.8, 1.7, 1.6], [1.5, 1.5, 1.4, 1.4], "boisn", (0, 1, 0), 4, 9, 14, 20), 4.5, .6, 16))
        L.append(tailler(net(lathe([(.1, 167.5), (2.1, 168), (2.5, 170), (1.6, 171.6), (1.9, 173), (.1, 174.4)], 8, M["boisn"], "pommeau"), 18), 2, .5))
        setV(L[-1], getV(L[-1]) + (s * 7.4, 20.6, 0))
    for z, w in ((100, 12.0), (128, 11.0)):
        L.append(tailler(poutre([(-w, 19.0, z), (w, 19.0, z)], [1.5], [1.2], "boisn", (0, 1, 0), 4, 8, 6, 20), 4, .6, 16))
        for s in (1, -1):
            for q in (0, .9):
                L.append(net(tube([(s * (8.4 + 1.9 * math.cos(a)), 18.6 + 2.6 * math.sin(a), z + q * 1.5 - .7 + 1.6 * math.cos(a) * (1 if q else -1)) for a in np.linspace(0, TAU, 11)], .55, 5, M["corde"]), 28))
    arc = np.array([(-37, 21.5, 165), (-31, 22.0, 159.5), (-18, 21.5, 163.5), (0, 21.0, 166.5), (18, 21.5, 163.5), (31, 22.0, 159.5), (37, 21.5, 165)], float)
    L.append(tailler(poutre(arc, [.9, 1.8, 2.1, 2.3, 2.1, 1.8, .9], [.8, 1.6, 2.0, 2.2, 2.0, 1.6, .8], "boisn", (0, 0, 1), 3, 9, 30, 20), 4.5, .6, 16))
    S = spline(arc, 60)
    for i in (12, 22, 37, 47):
        L.append(net(tube([S[i] + unit(A3(0, math.cos(a), math.sin(a))) * 2.3 for a in np.linspace(0, TAU, 9)], .60, 5, M["filb" if i in (22, 37) else "cuirb"]), 26))
    for s in (1, -1):
        for i in range(2):
            L.append(net(tube([(s * (7.5 + 2.2 * math.cos(a)), 20.2 + 3.0 * math.sin(a), 165.4 + (1 if i else -1) * 2.0 * math.cos(a)) for a in np.linspace(0, TAU, 11)], .6, 5, M["corde"]), 28))
    g = np.random.default_rng(8)
    for i in range(16):                                                             # givre pendu au joug
        q = S[int(g.uniform(3, 57))]
        L.append(glacon_(q + (0, g.uniform(-.8, .8), -1.4), g.uniform(2.0, 6.5), g.uniform(.4, .8), i))
    for c, h, r, sd, an in (((29.5, 22.0, 136.0), 14.5, 6.2, 2, 9.0), ((-29.5, 22.0, 133.0), 15.5, 6.5, 5, 11.0), ((14.0, 27.0, 113.5), 16.5, 7.0, 9, 10.0), ((-14.0, 27.0, 109.5), 17.5, 7.3, 12, 12.5), ((0, 28.0, 79.0), 19.5, 8.4, 17, 9.5)):
        L += lanterne_glace(c, h, r, sd, 9, True, "corde", an)
    for s, z in ((1, 140.0), (-1, 139.5)):                                          # potences basses
        L.append(tailler(poutre([(s * 7.8, 18.0, z - 7), (s * 10.5, 22.5, z - 1), (s * 14.4, 27.4, z + .6)], [1.4, 1.3, .9], [1.3, 1.2, .9], "boisn", (0, 0, 1), 3, 8, 8, 20), 4, .6, 16))
    L.append(tailler(poutre([(0, 18.6, 101), (0, 23.5, 106.5), (0, 28.6, 108.6)], [1.5, 1.4, 1.0], [1.4, 1.3, 1.0], "boisn", (1, 0, 0), 3, 8, 8, 20), 4, .6, 16))
    o += tags(L, "chest")
    # Bretelles larges, sur la laine du col
    for s in (1, -1):
        P = np.array([(s * 8.0, 18.0, 146), (s * 10.6, 12.6, 155.6), (s * 12.0, 2.0, 156.6), (s * 13.2, -9.0, 151.6), (s * 14.0, -15.6, 141), (s * 14.8, -16.6, 128), (s * 17.6, -11.5, 116), (s * 18.4, 2.0, 108), (s * 12.0, 15.6, 101)], float)
        o.append(ruban(P, 2.0, "cuirb", "cuirn", (1, 0, 0), "auto", 0, .7, .4, 46, dehors=(0, 0, 130)))
        o += tags(boucle4(P[5] + (0, -1.0, 2), (0, -1, .1), (1, 0, 0), 2.6, 2.2, "laiton", .45), "chest")


if __name__ == "__main__":
    recule(1.14, 9)
    principal2(globals())
