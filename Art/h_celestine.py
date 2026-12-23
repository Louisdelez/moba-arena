"""Celestine, la Soeur des Ruches : nonne apicultrice, voile releve sur un grand chapeau, robe ecrue, tablier de cire, ruche de paille au dos, enfumoir de cuivre au bout d'une chaine (voir CHAMPIONS_60.md, 81).

Lancer : pool.ps1 'h_celestine:croquis81' | 'h_celestine:champion81' | 'h_celestine:arme81'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot80 import *

brancher(sys.modules[__name__])
SQUELETTE = "Quinn"
TEINT = (.700, .455, .345)
MECHE, MECHEC = A3(.230, .165, .120), A3(.560, .470, .380)


# ------------------------------------------------------------------ Matieres
def matieres_():
    tissage("lin_", 256, 14)
    taches()
    veines()
    alveoles("cire_", n=4, trait=.11)
    alveoles("cire2", n=4, trait=.09, plein=.22)
    alveoles("filet", n=6, trait=.13)
    rayures("raies", ((.25, .08), (.75, .03)), 0)
    y, x, _ = xy(256)
    r = np.abs(((y * 2) % 1) - .5) * 2                                              # paille en boudins : brins couches
    b = np.abs((((x * 9 + y * 5) % 1)) - .5) * 2
    image_motif("boudin", np.maximum(sstep(.80, 1.0, r), sstep(.70, .98, b) * .75))
    mats3(ecru=S_((.620, .520, .370)), ecru2=S_((.420, .330, .215)), lin=S_((.690, .635, .540)), voile=S_((.700, .600, .420)), miel=S_((.640, .330, .050)), miel2=S_((.330, .150, .030)), tablier=S_((.500, .235, .045)), laine=S_((.260, .135, .060)),
          lavande=S_((.300, .250, .560)), feutre=S_((.560, .420, .230)), fil=S_((.880, .600, .160)), filn=S_((.050, .034, .028)), corde=S_((.500, .340, .150)), cuirm=CUIR_((.260, .125, .050)), cuirn=CUIR_((.110, .058, .036)),
          paille=((.600, .380, .120), dict(rough=.62, edge=1.6, scale=.05, ao=7, bump=.28, cavity=.95)), bois_=((.270, .150, .070), dict(rough=.5, edge=1.8, scale=.06, ao=7, bump=.16, cavity=.95)), cire=((.860, .480, .110), dict(rough=.36, edge=1.4, scale=.06, ao=5, bump=.05, cavity=.7)),
          cuivre=((.560, .200, .080), dict(rough=.28, metal=1.0, edge=2.0, scale=.05, ao=6, bump=.06, cavity=.95)), cuivre2=((.250, .090, .045), dict(rough=.40, metal=.9, edge=2.0, scale=.05, ao=6, bump=.08, cavity=.95)), laiton=LAITON_((.700, .350, .075)), verdi=((.170, .340, .270), dict(rough=.6, metal=.3)),
          abeille=GLOW_((1.0, .50, .045)), abeille2=((.060, .036, .028), dict(rough=.5, edge=2.2, scale=.06, ao=4, bump=.05, cavity=.6)), aile=GLOW_((.66, .46, .23)), lueur=GLOW_((1.0, .44, .030)), lueur2=GLOW_((1.0, .82, .34)))
    acier_("fer_c", (.300, .285, .270), rough=.36, lo=.55, hi=1.7)
    brode("ecru", "taches", 24.0, (.70, .64, .54), None, .0, .8, ton=True)
    brode("ecru", "cire_", 11.0, (.560, .290, .050), (3.0, 15.0), .3, .95, 1.2)
    brode("ecru", "lin_", 3.4, (.500, .405, .270), None, .0, .5)
    brode("lin", "taches", 22.0, (.78, .72, .64), None, .0, .7, ton=True)
    brode("lin", "raies", 4.4, (.560, .490, .390), None, .0, .6)
    brode("voile", "filet", 3.6, (.300, .185, .070), None, .0, .85)
    brode("miel", "cire2", 9.0, (.330, .140, .020), None, .0, .85)
    brode("tablier", "taches", 20.0, (.50, .44, .40), None, .0, .85, ton=True)
    brode("tablier", "cire_", 9.0, (.780, .480, .110), (2.0, 11.0), .3, .95, .8)
    brode("laine", "raies", 3.0, (.150, .070, .030), None, .0, .8)
    brode("feutre", "taches", 18.0, (.60, .54, .46), None, .0, .8, ton=True)
    brode("feutre", "boudin", 5.0, (.330, .220, .100), None, .0, .6)
    brode("paille", "boudin", 4.6, (.240, .125, .034), None, .0, .85)
    brode("paille", "taches", 24.0, (.60, .52, .42), None, .0, .8, ton=True)
    brode("bois_", "veines", 9.0, (.120, .058, .026), None, .0, .8)
    brode("cuivre", "taches", 14.0, (.55, .50, .50), None, .0, .8, ton=True)
    for n, c in (("cuivre", (.78, .40, .22)), ("cuivre2", (.42, .22, .14)), ("laiton", (.82, .62, .28)), ("fer_c", (.55, .53, .50)), ("lueur", (1, .66, .14)), ("lueur2", (1, .88, .50)), ("cire", (.92, .70, .30)), ("paille", (.80, .58, .26)), ("aile", (1, .92, .74)), ("abeille", (.95, .62, .14))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ L'enfumoir
def enfumoir_():
    """Enfumoir de cuivre a soufflet, lance au bout d'une chaine : poignee de bois, maillons de laiton, corps ajoure ou couve la braise."""
    L = []
    L.append(net(lathe([(.1, -17.5), (2.1, -17.0), (2.6, -15.2), (1.9, -13.2), (1.5, -11.8), (1.9, -8), (1.9, 6), (1.5, 9), (2.0, 11.5), (2.5, 13), (2.2, 15), (.1, 15.6)], 10, M["bois_"], "manche"), 24))
    poignee(L, -8.4, 6.6, 1.75, "cuirm", "fil", 1.8, 1.0)
    bagues(L, [(-10.2, 1.0, 2.4), (8.6, 1.0, 2.4), (15.6, 1.1, 2.3)], "laiton", seg=10)
    L.append(anneau_((0, 0, 18.4), (0, 1, 0), (0, 0, 1), 1.9, .50, "laiton", 17, 6))
    P = [A3(0, 0, 20), A3(0, 2.6, 28), A3(0, 1.4, 37), A3(0, -1.6, 46), A3(0, -1.8, 52)]
    L += chaine_(P, 1.75, "laiton", .62, 5, 11)
    ruban_(L, (0, -.6, 16.4), 24, 1.6, "lavande", None, 2, (.25, -.75, -.6))
    ruban_(L, (0, -.4, 16.4), 17, 1.3, "miel", None, 5, (-.35, -.7, -.6))
    # Corps : pose en local (axe Z), puis penche au bout de la chaine
    K = []
    K.append(net(lathe([(.1, 0), (5.6, .2), (7.6, 1.4), (8.0, 3.0), (7.6, 4.2), (7.8, 5.0), (7.8, 17.6), (7.5, 18.4), (8.1, 19.6), (8.1, 21.0), (7.2, 22.2)], 16, M["cuivre"], "corps"), 20))
    K.append(net(lathe([(8.15, 21.0), (8.5, 21.8), (8.3, 23.0), (7.0, 25.6), (5.2, 28.6), (3.7, 32.0), (3.0, 36.0), (3.5, 37.4), (3.6, 38.6), (2.9, 38.8), (2.6, 36.8), (.1, 36.0)], 16, M["cuivre"], "bec"), 20))
    for z, r_ in ((4.6, 8.0), (18.6, 7.9), (28.6, 5.3)):
        K.append(tour([(r_ - .3, -.7), (r_ + .55, -.45), (r_ + .55, .45), (r_ - .3, .7)], "laiton", "z", (0, 0, z), 18))
    for i in range(8):                                                             # fenetres en alveoles, la braise derriere
        for j_ in range(2):
            a = (i + .5 * j_) * TAU / 8
            n = A3(math.cos(a), math.sin(a), 0)
            c = n * 7.75 + A3(0, 0, 8.4 + 5.6 * j_)
            u = A3(-math.sin(a), math.cos(a), 0)
            H6 = [c + u * math.cos(b) * 2.15 + A3(0, 0, 1) * math.sin(b) * 2.5 for b in np.arange(6) * TAU / 6 + PI / 6]
            K.append(net(mesh("fenetre", np.array(H6 + [c + n * .12]), [(q, (q + 1) % 6, 6) for q in range(6)], M["lueur"]), 0))
            K.append(net(tube(np.array([p + n * .15 for p in H6 + H6[:1]]), .40, 4, M["laiton"]), 20))
    # Soufflet de cuir, planchette, ressort
    G = np.array([[A3(0, 0, 0) + A3(-9.0 - 4.4 * t + 0 * s, (3.9 + .55 * (i % 2)) * math.cos(b) , 11.5 + (6.0 + .7 * (i % 2)) * math.sin(b)) for b in np.linspace(0, TAU, 13)[:-1]] for i, t in enumerate(np.linspace(0, 1, 9)) for s in (0,)])
    K.append(coque(G, "cuirn", None, (-11, 0, 11.5), .3, .2, .1, .1, -.3, 12, 8, True, (0, 0, 0, 0), angle=20))
    for x in (-8.7, -13.9):
        K.append(tailler(poutre([(x, 0, 4.0), (x, 0, 19.0)], [5.2, 4.8], [.55], "bois_", (1, 0, 0), 5, 10, 6, 20), 4.0, .5, 16))
    for z in (6.0, 17.0):
        K.append(net(H.blob((-14.6, 0, z), (.7, .9, .9), "laiton", sub=1), 20))
    # Cage de fer, crochet
    for i in range(4):
        a = i * TAU / 4 + PI / 4
        n = A3(math.cos(a), math.sin(a), 0)
        K.append(net(tube(spline(np.array([n * 8.4 + (0, 0, 19), n * 9.6 + (0, 0, 24), n * 7.6 + (0, 0, 29.5), n * 4.2 + (0, 0, 35.5)]), 9), .42, 5, M["cuivre2"]), 24))
    K.append(anneau_((0, 0, -2.0), (0, 1, 0), (0, 0, 1), 2.4, .62, "laiton", 17, 6))
    for q in (0, 1, 2):
        a = q * TAU / 3
        K.append(net(tube([(math.cos(a) * 1.0, math.sin(a) * 1.0, -.2), (math.cos(a) * 5.2, math.sin(a) * 5.2, 1.0)], [.6, .5], 5, M["cuivre2"]), 22))
    # Coulures de cire, abeilles
    g = np.random.default_rng(4)
    for i in range(7):
        a = g.uniform(0, TAU)
        n, l = A3(math.cos(a), math.sin(a), 0), g.uniform(3, 7)
        K.append(net(pointe([n * 8.3 + (0, 0, 21.6), n * 8.6 + (0, 0, 21.6 - l * .5), n * 8.5 + (0, 0, 21.6 - l)], 1.0, .5, "cire", 7, 6, None, [.6, .7, 1.0]), 26))
    for c, d, n, s in (((6.4, 2.6, 27.2), (-.3, -.4, 1), (1, .3, .5), 1.25), ((2.0, -7.9, 15.0), (.8, 0, .6), (.2, -1, 0), 1.2), ((-3.0, 3.6, 33.0), (.2, .6, -.6), (-.6, .8, .3), 1.05)):
        K += abeille_(c, d, n, s)
    t = math.radians(-12)
    R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]])
    for q in K:
        setV(q, getV(q) @ R.T * .94 + (0, -1.8, 57.6))
    return L + K


arme_seule = enfumoir_


# ------------------------------------------------------------------ Tete : guimpe, chapeau, voile
def guimpe_(k, v):
    """Coiffe de lin : elle serre le visage, couvre les oreilles et le cou, puis s'etale en plis sur les epaules."""
    X, Y, Z = v.X - E0[0], v.Y - E0[1], v.Z - E0[2]
    zc = Z + 1.3
    ov = ((np.abs(X / 6.95) ** 2.4 + np.abs(zc / np.where(zc > 0, 8.6, 10.6)) ** 2.4) ** (1 / 2.4) - 1) * 6
    keep = smin(np.broadcast_to(-ov, v.n).astype(np.float32), np.broadcast_to(-(Y + 1.5), v.n).astype(np.float32), 1.0)
    th = np.arctan2(X, -(Y - 1))
    pl = .30 * np.abs(np.sin(th * 9 + Z * .22)) ** .6 * sstep(.9, 1.5, np.abs(th))
    ore = (np.sqrt(((np.abs(X) - 7.1) / 2.3) ** 2 + ((Y - 3.6) / 5.0) ** 2 + ((Z + 1.4) / 6.4) ** 2) - 1) * 2.6      # les oreilles, sous le lin
    base = smin(v.nu - (1.0 + pl), np.broadcast_to(ore, v.n).astype(np.float32), 2.2)
    D = smax(smax(base, keep, .35), np.broadcast_to(-17.0 - Z, v.n).astype(np.float32), .3).astype(np.float32)
    q = v.mesh(D, M["lin"], 3800, 0, "coiffe")
    repere_etoffe(q, (0, E0[1] + 1.5), 9.0)
    T = [tag(net(q, 28), "head")]
    # Lisere brode autour du visage
    A_ = np.linspace(-PI, PI, 61)
    P = []
    for a in A_:
        c_, s_ = math.cos(a), math.sin(a)
        x, z = np.sign(s_) * abs(s_) ** .833 * 7.0, -1.3 + np.sign(c_) * abs(c_) ** .833 * (8.7 if c_ > 0 else 10.7)
        p = v.onto(v.nu, [tuple(E0 + A3(x, 0, z))], (0, -1, 0), 1.0)[0]
        P.append(p if p[1] < E0[1] + 3 else E0 + A3(x, -1.0, z))
    P = np.array(P)
    P[:, 1] = flou(P[:, 1:2], 2.0, 0, True)[:, 0]
    P[-1] = P[0]
    T.append(tag(net(tube(P, .46, 6, M["miel"]), 26), "head"))
    # Menton et cou : plis serres, puis bavolet
    b = A3(0, .4, 0)

    def cou(u, w):
        a = TAU * u
        rx = np.interp(w, [0, .30, .60, 1], [6.8, 6.9, 7.4, 10.4])
        r = rx + .34 * pli(a * 10 + 1.6 * w) + .25 * pli(w * 22 + .8 * np.sin(a * 2))
        z = np.interp(w, [0, .6, 1], [161.0, 154.4, 149.2]) + 2.6 * (1 - w) * (-np.cos(a))
        return np.sin(a) * r, np.interp(w, [0, 1], [-1.0, .4]) - np.cos(a) * r * 1.02, z
    T.append(tag(coque(grille(cou, 16, 61)[:, :-1], "lin", None, (0, 0, 154), .3, .2, .1, .1, -.2, 52, 11, True, (0, 0, 0, 0), angle=30), "neck"))
    return T


def chapeau_(v):
    """Grand chapeau plat d'apicultrice : calotte basse, bord immense, ruban d'alveoles, lavande ; le filet est rejete par-dessus."""
    L, g = [], np.random.default_rng(5)
    B_ = lambda a: 25.5 + .8 * np.sin(2 * a + .6) + .5 * np.sin(5 * a)

    def f(u, w):
        a = u * TAU
        R = B_(a)
        r = np.where(w < .42, np.interp(w, [0, .10, .20, .36, .42], [.3, 6.2, 9.0, 10.2, 10.9]), 10.9 + (R - 10.9) * np.clip((w - .42) / .58, 0, 1))
        t = np.clip((w - .42) / .58, 0, 1)
        h = np.interp(w, [0, .10, .20, .36, .42], [8.6, 8.4, 7.2, 1.6, .3]) * (w < .42) + (w >= .42) * (.3 + 1.2 * t - 3.4 * t ** 2.2 + t ** 1.6 * (.9 * np.sin(2 * a + 1.0) + .6 * np.sin(3 * a)))
        return np.sin(a) * r, -np.cos(a) * r * 1.03, h
    G = grille(f, 36, 89)
    L.append(coque(G, "feutre", "miel2", (0, 0, -60), .8, .9, .22, .15, -.3, 60, 17, True, (0, 1, 0, 0), True, angle=30, relief=lambda u, w: .12 * pli(w * TAU * 12)))
    P = lambda a, w: A3(*[float(np.asarray(q)) for q in f(np.array((a % TAU) / TAU), np.array(w))])
    a = np.linspace(-PI, PI, 41)[:-1]
    G = np.array([[P(q, w) * (1.05, 1.05, 1) for q in a] for w in np.linspace(.40, .24, 5)])
    L.append(coque(G, "miel", "fil", (0, 0, 3), .45, .45, .16, .12, -.2, 40, 4, True, (1, 1, 0, 0), angle=26))
    # Bouquet de lavande a gauche
    c = P(.95, .36) * 1.10
    d0 = unit(c * (1, 1, 0))
    K = []
    for i in range(11):
        d = unit(d0 * .7 + A3(g.normal(0, .35), g.normal(0, .35) + .25, 1.0))
        l = g.uniform(7, 12)
        q = c + g.normal(0, .5, 3)
        e = q + d * l
        K.append(([q, q + d * l * .4, q + d * l * .7, e], .22, A3(.10, .20, .07), A3(.22, .34, .12), d0))
        for j_ in range(9):
            p = q + d * l * (.52 + .06 * j_)
            o_ = unit(np.cross(d, (math.cos(j_ * 2.4), math.sin(j_ * 2.4), .3)))
            K.append(([p, p + o_ * .5 + d * .3, p + o_ * .8 + d * .7, p + o_ * .75 + d * 1.3], .52 * (1 - .05 * j_), A3(.17, .12, .42), A3(.46, .38, .86), o_))
    L.append(poils(K))
    L += tags(noue(tuple(c + (0, 0, -.6)), tuple(d0), (0, 0, 1), "lavande", 1.0, (6, 5), "head", 1.3), "head")
    # Voile releve : il part du bord avant, passe par-dessus la calotte, retombe derriere
    cy = [(-20.5, 2.0), (-13.0, 6.4), (-7.0, 10.6), (2.0, 11.4), (10.0, 8.0), (17.0, 3.6), (25.0, 1.2), (28.6, -3.0), (28.6, -12.0), (27.0, -21.0), (26.6, -29.0)]
    S = spline(np.array([(0, y_, z_) for y_, z_ in cy], float), 60)

    def vo(u, w, e=0.0):
        x = u * 2 - 1
        q = np.linspace(0, 1, 60)
        y_, z_ = np.interp(w, q, S[:, 1]), np.interp(w, q, S[:, 2])
        W = np.interp(w, [0, .10, .22, .40, .55, .70, 1], [11.5, 11.0, 9.6, 13.0, 18.5, 20.5, 23.0])
        pl = pli(x * 13 + 1.4 * np.sin(x * 3 + 4 * w)) * np.interp(w, [0, .2, .5, 1], [.45, .5, .8, 1.5])
        over = np.interp(w, [0, .1, .25, .45, .62, .72], [.35, .55, .8, .7, .35, 0])
        z = z_ - over * 6.5 * np.abs(x) ** 2.4 + (w < .66) * pl * .9 + e
        y = y_ + (w >= .6) * (pl * np.interp(w, [.6, .75], [0, 1]) - 9.0 * np.abs(x) ** 2.2 * np.interp(w, [.6, .8], [0, 1])) - 1.5 * x * x * (w < .1) + e * .4
        return x * W, y, np.where(w < .64, np.maximum(z, np.interp(np.hypot(x * W / 1.0, y), [0, 9, 10.6, 14, 25], [9.6, 9.0, 2.4, 2.0, -.6]) + .6 + .5 * np.abs(pl)), z)
    ond = lambda P_: .25 * np.clip((-6 - (P_[:, 2] - E0[2] - 8)) / 24, 0, 1)
    ourl = dechire(14, 3, (0, 1.2), 0)
    G = grille(vo, 34, 57)
    G[-8:, :, 2] -= (np.linspace(0, 1, 8)[:, None] ** 2) * ourl(np.linspace(0, 1, 57))[None]
    L.append(coque(G, "voile", "miel", (0, 4, -30), .30, .8, .14, .10, 0, 46, 24, False, (1, 1, 1, 1), True, angle=34))
    # Rouleau du voile sur le devant, retenu par deux epingles-abeilles
    Q = np.array([P(q, .93) + (0, 0, 1.6 + .3 * math.sin(q * 9)) for q in np.linspace(-.72, .72, 21)])
    L.append(net(tube(Q, 1.15 + .30 * np.sin(np.arange(21) * 1.7), 8, M["voile"]), 24))
    for q in (-.52, -.12, .36):
        p = P(q, .93) + (0, 0, 1.7)
        L.append(anneau_(p, (0, 0, 1), unit(p * (1, 1, 0)), 1.75, .32, "miel", 13, 5))
    for (q, w), d, s in (((-.62, .74), (-.6, -.8, 0), 1.35), ((.30, .62), (.3, -1, 0), 1.2), ((2.2, .80), (.9, .4, 0), 1.3), ((-1.75, .86), (-.2, -1, 0), 1.25)):
        L += abeille_(P(q, w) + (0, 0, 2.2 if abs(q) < 1 else .9), d, (0, 0, 1), s)
    t, r_ = math.radians(-9), .05
    R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]) @ np.array([[math.cos(r_), 0, math.sin(r_)], [0, 1, 0], [-math.sin(r_), 0, math.cos(r_)]])
    for q in L:
        setV(q, getV(q) @ R.T + E0 + (0, 2.2, 8.0))
        tag(q, "head")
    # Cordons sous le menton, laches
    for s in (1, -1):
        X = [E0 + A3(s * 9.4, .4, 11.0), E0 + A3(s * 9.2, -1.6, -1.0), E0 + A3(s * 6.4, -5.4, -11.0), E0 + A3(s * .8, -7.6, -15.6)]
        L.append(tag(net(tube(spline(np.array(X), 14), .36, 5, M["miel2"]), 26), "head"))
    p = E0 + A3(0, -7.9, -16.0)
    L.append(tag(net(H.blob(tuple(p), (1.0, .8, .9), "miel2", sub=1), 20), "head"))
    for s, l in ((1, 8), (-1, 6)):
        L.append(tag(net(tube([p, p + (s * 1.0, -.5, -l * .5), p + (s * 1.3, .2, -l)], [.34, .34, .30], 5, M["miel2"]), 26), "chest"))
    return L


# ------------------------------------------------------------------ Corps
def champion81():
    reset()
    rig("Quinn")
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(ecru=5.6, tablier=7.0)
    o = []
    k = Chair(o, "femme", {"chest": 1.10, "clav": 1.04, "spine": 1.18, "pelvis": 1.16, "neck": 1.06, "upper": 1.18, "fore": 1.14, "mi": 1.06, "hand": 1.04, "thigh": 1.12, "shin": 1.08})
    carrure(k, 2.6, 1.02)
    doux = sourire(1.45, .12)
    paupieres(.72, .92, .22)
    v, T = tete4(k, TEINT, dict(menton=(0, .35, .35), menton2=(.35, .10, .30), angle=(.35, -.25, -.30), joue=(.85, -.75, -.35), pommette=(.45, -.55, -.30), nez=(.05, .55, .55), base_nez=(0, .30, .30), aile=(.20, .15, .25), racine=(0, .35, -.05), arcade=(-.05, .40, .25), front=(0, -.15, .10), tempe=(.20, 0, 0),
                              bouche=(.10, .05, .10), levre=(0, -.05, .05), coin_ext=(.05, .15, -.20), coin_int=(-.05, 0, -.05), haut=(0, 0, -.4)), 14500, 1.01,
                 iris=(.260, .130, .035), sourcil=MECHE * .9, levres=(.560, .235, .185), fronce=-.28, epais=.75, cils=True, regard=(.02, .03), retouche=vieux(.34, doux),
                 marques=traits_age(TEINT, .66) + [([(3.6, -3.2), (4.8, -3.0), (5.6, -2.6)], [.10, .55, .10], (.86, .42, .32), .32, True)])
    T += guimpe_(k, v)
    g = np.random.default_rng(81)
    for x, z, l, dx in ((-4.6, 6.4, 7.5, -.8), (-5.5, 5.0, 10.0, -.6), (4.9, 5.9, 6.0, .7)):          # trois meches echappees
        s = np.sign(x)
        p = v.onto(v.nu, [tuple(E0 + A3(x, 0, z))], (0, -1, 0), .3)[0]
        T.append(tag(meche4([p, p + (s * .9, -1.0, -l * .25), p + (dx * 1.5, -.7, -l * .65), p + (dx * .8 + s * .3, -.2, -l)], .55, MECHE * g.uniform(.9, 1.2), MECHEC, 9, (.4, 1, .9, .6, .03), dehors=(s * .4, -1, 0), ep=.45, vrille=s * .6), "head"))
    T += chapeau_(v)
    log("tete")
    tv, D = k.vt, k.T
    av = lambda P, e=1.6: tv.onto(D, P, (0, -1, 0), e)
    dos = lambda P, e=1.6: tv.onto(D, P, (0, 1, 0), e)
    # Corsage de la robe
    o.append(repere_etoffe(chairm_(k, TRONC, lambda p: (p[:, 2] > 99.5) & (p[:, 2] < 152), TEINT, "auto", .40, "ecru", "corsage", 1.1)))
    robe_(o, k, tv, D, av, dos)
    camail_(o, k)
    ruche_(o, k, tv, D, av, dos)
    bras_(o, k)
    F = chausse(k, "cuirm", "sombre", 22, 1.6, 1.02)
    for z in (12.5, 18.0):
        anneau_membre(k, k.vj, F, k.p, k.g, (z - k.p[2]) / (k.g[2] - k.p[2]), .8, .7, "cuirn", "laiton", .5, .25, "calf_l", "lr", 24)
    for q in o:                                                                    # cou et bottes : presque tout est cache
        if q.name.startswith("cou"):
            apply_mod(q, "DECIMATE", ratio=.30)
    allege(o, ("cuirm",), .62)
    L = enfumoir_()
    o += [to_hand(q, -1) for q in incline(L, (-.20, .10, .97))]
    log("corps")
    return o, T


def robe_(o, k, tv, D, av, dos):
    """Robe ecrue a gros plis, ourlet brode d'alveoles ; tablier de toile ciree ; ceinture d'outils."""
    ourl = dechire(30, 4, (0, 2.2), 2)
    q = jupe([(14.2, 103), (18.0, 92), (21.5, 72), (25.5, 42), (29.5, 9.5)], 11, 3.6, "ecru", "miel", squash=.88, y=-1.0, seed=6, ep=.5, bord=1.3, n=24, m=132, doublure="ecru2", wave=.30, ourlet=lambda a: ourl((a % TAU) / TAU) * .30, fil=(.8, .35))
    o.append(q)
    e_ = arbre_(q)

    def sur(a, z, e):
        """Point pose sur la jupe a l'angle a."""
        d = A3(math.sin(a), -math.cos(a) * .88, 0)
        d = d / np.linalg.norm(d)
        c = A3(0, -1.0, z)
        return c + d * (hauteur_(e_, c, d, 60) + e)
    # Tablier : bavette et jupe, bretelles, ourlet d'alveoles, coulures de cire
    o.append(cuir_plat(k, D, 134.0, 101, lambda w: np.interp(w, [0, .12, .5, 1], [.58, .66, .92, 1.10]), 0, "tablier", "miel2", 3.1, 16, 34, 1.0, .7, (.7, .28), haut=lambda u, w: -1.0 * (1 - np.abs(u) ** 1.6) * (1 - w) ** 3)[0])
    ond = lambda P: .30 * np.clip((101 - P[:, 2]) / 92, 0, 1) ** 1.4
    n, m = 18, 26
    G = np.array([[sur(-1.12 + 2.24 * u_ + .06 * math.sin(w_ * 5), 101.5 - (66 - 9 * abs(u_ * 2 - 1) ** 2.2) * w_, 1.0 + .6 * w_) for u_ in np.linspace(0, 1, m)] for w_ in np.linspace(0, 1, n)])
    G = flou(flou(G, 1.2, 0), 1.0, 1)
    o.append(tag(coque(G, "tablier", "miel2", (0, -1, 70), .6, 1.0, .22, .15, 0, 24, 18, False, (0, 1, 1, 1), True, doublure="ecru2", fil=(.7, .28), angle=26), "skirt", ond))
    for u0, v0, w, h in ((.27, .33, 5.6, 6.4), (.74, .30, 5.2, 5.6)):                  # poches
        for p in cousu(G, u0, v0, w, h, .9, "miel", "miel2", "poche", 0, (0, 20, 70), 7, 9, .5, .8, bombe=1.0):
            o.append(tag(p, "skirt", ond))
    for p in cousu(G, .56, .66, 4.6, 5.2, .9, "ecru2", None, "carre", .12, (0, 20, 70), 6, 7, .4, points="fil"):
        o.append(tag(p, "skirt", ond))
    # Scapulaire de laine dans le dos, brode au bas, et pieces cousues
    G2 = np.array([[sur(PI - .62 + 1.24 * u_ + .05 * math.sin(w_ * 6), 102.0 - 74 * w_, 1.1 + .5 * w_ + .45 * math.sin(u_ * 19) * w_) for u_ in np.linspace(0, 1, 22)] for w_ in np.linspace(0, 1, 20)])
    G2 = flou(G2, 1.0, 0)
    G2[-1, :, 2] += dechire(9, 8, (0, 1.6), 0)(np.linspace(0, 1, 22))
    o.append(tag(coque(G2, "laine", "miel", (0, -1, 70), .6, 1.2, .22, .15, 0, 26, 18, False, (0, 1, 1, 1), True, doublure="ecru2", fil=(.8, .3), angle=28), "skirt", ond))
    for u0, v0, w, h, m_, fo, to in ((.34, .72, 6.4, 7.0, "miel", "carre", .10), (.70, .45, 5.0, 6.0, "ecru2", "carre", -.14)):
        o += tags(cousu(G2, u0, v0, w, h, .8, m_, None, fo, to, (0, 0, 70), 7, 8, .4, points="fil"), "skirt", ond)
    for a0, z0, w, h, m_, to in ((2.05, 40, 7.0, 8.0, "lin", .12), (-2.2, 56, 6.0, 6.6, "miel", -.10), (-1.75, 28, 7.5, 7.0, "ecru2", .2), (1.55, 62, 5.6, 6.6, "miel2", .06)):
        P_ = np.array([[sur(a0 + (u_ - .5) * .50, z0 + 7 - 14 * w_, .35) for u_ in np.linspace(0, 1, 9)] for w_ in np.linspace(0, 1, 9)])
        o += tags(cousu(P_, .5, .5, w, h, .5, m_, None, "carre", to, (0, 0, 70), 8, 8, .4, points="fil"), "skirt", ond)
    g = np.random.default_rng(4)
    for i in range(12):                                                            # cire tombee
        u_, v_ = g.uniform(.08, .92), g.uniform(.12, .9)
        p = bil(G, np.array([[u_]]), np.array([[v_]]))[0, 0]
        d = unit((p + (0, 1, -p[2])) * (1, 1, 0))
        l = g.uniform(1.2, 4.5)
        o.append(tag(net(pointe([p + d * .75 + (0, 0, l * .5), p + d * .8, p + d * .75 - (0, 0, l * .6)], g.uniform(.5, .95), .3, "cire", 6, 6, (tuple(d), .5), [.35, .7, 1.0]), 26), "skirt", ond))
    # Outils dans la poche : leve-cadre, cuillere a miel
    p = bil(G, np.array([[.27]]), np.array([[.24]]))[0, 0]
    d = unit((p + (0, 1, -p[2])) * (1, 1, 0))
    o += tags([net(tube([p + d * 1.5 - (0, 0, 3), p + d * 2.0 + (-.8, 0, 8.6)], [.55, .50], 6, M["bois_"]), 24)] + [net(tour([(.3, -.45), (1.75, -.3), (1.75, .3), (.3, .45)], "bois_", "z", p + d * 2.0 + (-.8 - .05 * j_, 0, 8.4 + 1.15 * j_), 10), 20) for j_ in range(5)], "pelvis")
    o += tags([poutre([p + d * 1.4 + (2.4, 0, -3), p + d * 1.8 + (3.0, 0, 7.4)], [1.0, 1.2], [.35], "fer_c", tuple(d), 4, 8, 4, 20), poutre([p + d * 1.8 + (3.0, 0, 7.2), p + d * 3.4 + (3.1, 0, 9.0)], [1.2, 1.7], [.3], "fer_c", tuple(d), 4, 8, 3, 20)], "pelvis")
    # Corde de ceinture a trois noeuds, chapelet de cire
    for z, ph in ((102.0, .4), (100.0, 2.2)):
        o += anneau_corde(tv, D, z, 1.0, "corde", 3.4, .4, ph, t="pelvis", n=60, seg=4)
    c = av([(6.4, 0, 100.6)], 5.4)[0]
    o.append(tag(tailler(H.blob(tuple(c), (2.0, 1.6, 1.9), "corde", sub=2), 1.4, .7), "pelvis"))
    for x, l in ((.25, 40), (-.10, 31)):
        P = np.array([c, sur(.44 + x * .2, 92, 3.2), sur(.42 + x * .4, 78, 3.2), sur(.42 + x * .5, 100 - l, 3.4)])
        o += tags(corde(P, .80, "corde", None, 34, 2, 4), "skirt", ond)
        for t in (.5, .72, .97):
            q_ = spline(P, 40)[int(t * 39)]
            o.append(tag(net(H.blob(tuple(q_), (1.45, 1.45, 1.6), "corde", sub=1), 20), "skirt", ond))
    a = np.linspace(-.40, -1.55, 22)                                                 # chapelet : perles de cire et medaille-alveole
    P = np.array([sur(x, 99 - 17 * math.sin((x + .40) / -1.15 * PI) ** .8, 2.6) for x in a])
    o += tags(perles(P, 1.05, "cire", "miel2", 5), "skirt")
    p = P[11] - (0, 0, 3.6)
    d = unit((p + (0, 1, -p[2])) * (1, 1, 0))
    u = np.cross((0, 0, 1), d)
    X = [p + u * math.cos(b) * 2.5 + A3(0, 0, 1) * math.sin(b) * 2.5 for b in np.arange(7) * TAU / 6 + PI / 6]
    o += tags([net(tube(np.array(X), .5, 5, M["laiton"]), 22), net(mesh("med", np.array(X[:6] + [p + d * .3]), [(q_, (q_ + 1) % 6, 6) for q_ in range(6)], M["lueur"]), 0)], "skirt")
    # Pot de miel qui luit, a gauche
    c = sur(1.38, 93.5, 5.4)
    o += tags([net(lathe([(.1, -5.6), (3.6, -5.4), (4.5, -4.0), (4.6, 1.6), (3.5, 3.2), (3.4, 3.6), (.1, 3.7)], 12, M["lueur"], "pot"), 22), net(lathe([(4.75, -1.6), (4.95, -1.4), (4.95, .2), (4.75, .4)], 12, M["miel2"], "b"), 20), net(lathe([(.1, 6.6), (3.0, 6.2), (4.6, 5.0), (4.9, 3.6), (4.2, 3.2), (3.6, 3.4)][::-1], 12, M["lin"], "t"), 22), anneau_((0, 0, 3.6), (1, 0, 0), (0, 1, 0), 3.9, .42, "corde", 15, 5)], "pelvis")
    for q_ in o[-4:]:
        setV(q_, getV(q_) + c)
    o += tags(corde([c + (0, 0, 5.6), c * .5 + A3(17, -3, 99) * .5 + (.5, 0, 2.6), A3(17.2, -3.5, 100.5)], .5, "corde", None, 14, 2, 4), "pelvis")


def camail_(o, k):
    """Pelerine de laine miel a rayons, sur un bavolet de lin."""
    ou = lambda u: -.03 * np.abs(np.sin(u * PI * 11))
    C = collet(k, .16, TAU - .16, .06, .69, np.interp(np.linspace(0, 1, 14)[:, None], [0, .3, 1], [1.9, 2.6, 2.8]), 10, .55, ou, 14, 66, 3, COLLETF, .2, 1.0)
    o.append(fixe(tag(coque(C, "miel", "miel2", (0, 0, 120), .6, 1.0, .24, .16, 0, 48, 9, False, (0, 1, 1, 1), True, doublure="laine", fil=(.7, .3), angle=30), "poncho")))
    d_ = lambda u: -.04 * np.abs(np.sin(u * PI * 15)) ** .7
    C2 = collet(k, 0, TAU * 71 / 72, .02, .44, np.interp(np.linspace(0, 1, 12)[:, None], [0, .3, 1], [2.6, 3.8, 4.2]), 13, .5, d_, 12, 72, 5, COLLETF, .6, .9)
    o.append(fixe(tag(coque(C2, "lin", "ecru2", (0, 0, 120), .5, .5, .16, .12, 0, 72, 7, True, (0, 1, 0, 0), True, angle=30), "chest")))
    p = C2[-1, 0]
    c = A3(0, C2[6, 0][1] - 1.2, C2[6, 0][2])                                         # broche : alveole sertie
    n = unit(A3(0, -1, .35))
    u, w = A3(1, 0, 0), np.cross(n, A3(1, 0, 0))
    X = [c + u * math.cos(b) * 2.7 + w * math.sin(b) * 2.7 for b in np.arange(7) * TAU / 6 + PI / 6]
    o += tags([net(tube(np.array(X) + n * .3, .62, 5, M["laiton"]), 22), net(mesh("broche", np.array(X[:6] + [c + n * 1.3]), [(q_, (q_ + 1) % 6, 6) for q_ in range(6)], M["lueur"]), 0)], "chest")
    o += tags(abeille_(C[9, 47] + unit(C[9, 47] - A3(0, 0, 138)) * .9, (.2, -.5, .8), unit(C[9, 47] - A3(0, 0, 138)), 1.3), "poncho")


def ruche_(o, k, tv, D, av, dos):
    """Ruche de paille tressee sur un crochet de bois, bretelles de cuir, miel qui coule, abeilles."""
    L = []
    c = A3(0, 28.5, 107.0)
    HT, R = 40.0, 14.6
    rg = 12

    def f(u, w):
        a = TAU * u
        t = 1 - w
        r = R * np.interp(t, [0, .10, .45, .70, .86, .95, 1], [.96, 1.0, .98, .84, .60, .36, .06])
        r = r + 1.05 * np.abs(np.sin(t * PI * rg)) ** .65 * np.interp(t, [0, .93, 1], [1, 1, .2]) - .5
        return np.sin(a) * r + c[0], c[1] - np.cos(a) * r, c[2] + HT * t
    G = grille(f, rg * 6 + 1, 49)[:, :-1]
    L.append(coque(G, "paille", None, tuple(c + (0, 0, 14)), .2, .2, .1, .1, 0, 30, rg * 5, True, (0, 0, 0, 0), angle=40))
    P = lambda a, t: A3(*[float(np.asarray(q)) for q in f(np.array((a % TAU) / TAU), np.array(1 - t))])
    for i in range(18):                                                            # liens d'ecorce qui cousent les boudins
        a = i * TAU / 18
        if abs((a - PI + PI) % TAU - PI) < .42:
            zs = np.linspace(.36, .86, 7)
        else:
            zs = np.linspace(.04, .86, 11)
        for j_, t in enumerate(zs):
            p, q = P(a + .10 * (j_ % 2), t), P(a + .10 * (j_ % 2) + .05, t + .055)
            d = unit((p - c) * (1, 1, 0))
            L.append(net(tube([p + d * .15, (p + q) / 2 + d * .75, q + d * .15], .34, 4, M["cuirn"]), 24))
    # Porte : arche de cire, lueur dedans, planchette
    e = A3(0, 1, 0)
    p = c + A3(0, R * .99, 0)
    A_ = np.linspace(0, PI, 13)
    X = np.array([p + (math.cos(a) * 4.4, .9 - .10 * math.cos(a) ** 2, 4.6 + math.sin(a) * 6.6) for a in A_])
    X = np.vstack([[p + (4.4, .8, 1.0)], X, [p + (-4.4, .8, 1.0)]])
    L.append(net(tube(X, 1.1, 7, M["paille"]), 26))
    n_ = len(X)
    L.append(net(mesh("porte", np.vstack([X + (0, -.35, 0), [p + (0, -.1, 4.5)]]), [(i, i + 1, n_) for i in range(n_ - 1)] + [(n_ - 1, 0, n_)], M["lueur"]), 0))
    bpy_normales(L[-1])
    if getN(L[-1])[:, 1].mean() < 0:
        L[-1].data.flip_normals()
    L.append(net(H.blob(tuple(p + (0, .1, 3.6)), (2.6, .5, 2.8), "lueur2", sub=2), 0))
    L.append(tailler(poutre([p + (-7.2, 3.2, .2), p + (7.2, 3.2, .2)], [3.4], [.7], "bois_", (0, 0, 1), 5, 10, 4, 20), 4, .5, 16))
    # Miel qui coule du sommet et de la porte
    g = np.random.default_rng(9)
    for i in range(11):
        a, t0, l = g.uniform(0, TAU), .93, g.uniform(.10, .34)
        Q = np.array([P(a + .02 * j_, t0 - l * j_ / 5) + unit((P(a, .5) - c) * (1, 1, 0)) * .5 for j_ in range(6)])
        L.append(net(tube(Q, np.array([1.5, 1.2, .95, .8, .95, 1.15]) * g.uniform(.7, 1.1), 6, M["cire"]), 30))
    for x, l in ((-2.6, 7.0), (.6, 10.0), (3.0, 5.0)):
        Q = np.array([p + (x, 4.6, .8), p + (x, 6.9, .4), p + (x, 6.9, -l * .6), p + (x + .2, 6.7, -l)])
        L.append(net(tube(spline(Q, 9), np.linspace(.9, 1.0, 9), 6, M["lueur"]), 30))
    L.append(net(tour([(.1, 2.0), (2.6, 1.6), (3.6, .2), (3.2, -1.2)][::-1], "cire", "z", c + (0, 0, HT + .4), 12), 24))
    L += anneau_libre(c + (0, 0, HT + 3.6), (1, 0, .1), 3.1, "corde", .85, 2, 26, 7)
    # Crochet de portage : deux montants, trois traverses, un pied
    for s in (1, -1):
        L.append(tailler(poutre([(s * 8.6, 15.0, 90), (s * 8.4, 14.6, 118), (s * 7.4, 13.8, 150)], [1.6, 1.6, 1.4], [1.2], "bois_", (0, 1, 0), 5, 9, 9, 20), 5, .6, 16))
        L.append(tailler(poutre([(s * 8.6, 15.0, 103.6), (s * 8.6, 42.0, 103.6)], [1.5], [1.1], "bois_", (0, 0, 1), 5, 9, 5, 20), 5, .6, 16))
        L.append(net(tube([(s * 8.6, 15.6, 92.5), (s * 8.6, 27, 102.4)], [.9, .9], 6, M["bois_"]), 24))
    for z, y_ in ((94, 15.0), (124, 14.6), (146, 14.0)):
        L.append(tailler(poutre([(-11.0, y_, z), (11.0, y_, z)], [1.4], [1.0], "bois_", (0, 1, 0), 5, 9, 5, 20), 4, .6, 16))
    for y_ in (22, 32, 41):
        L.append(tailler(poutre([(-12.5, y_, 105.6), (12.5, y_, 105.6)], [2.0], [.7], "bois_", (0, 0, 1), 5, 9, 5, 20), 4, .6, 16))
    for t in (.30, .66):                                                           # sangles autour de la ruche
        Q = np.array([P(a, t) + unit((P(a, .3) - c) * (1, 1, 0)) * .6 for a in np.linspace(0, TAU, 25)])
        L.append(ruban(Q, 1.0, "cuirm", None, (0, 0, 1), "chest", 0, .4, .3, 32, dehors=tuple(c + (0, 0, HT * t))))
    # Abeilles en ronde
    for a, t, h, s, ph in ((2.4, .60, .6, 1.45, .4), (3.9, .42, .6, 1.4, -.6), (3.1, .78, .6, 1.3, 1.6), (4.8, .74, 4.0, 1.5, 1.0), (1.5, .86, 4.6, 1.4, -1.0), (2.7, .24, 5.4, 1.35, .8)):
        p_ = P(a, t)
        n = unit((p_ - c - (0, 0, HT * .35)) * (1, 1, .6))
        d = unit(np.cross(n, (0, 0, 1)) * math.cos(ph) + A3(0, 0, 1) * math.sin(ph))
        L += abeille_(p_ + n * h, d, n, s, .9 if h > 2 else .4)
    o += tags(L, "chest")
    # Bretelles
    for s in (1, -1):
        P_ = np.concatenate([repousse(k, av([(s * 10.6, 0, 134.4), (s * 11.4, 0, 131), (s * 12.6, 0, 126), (s * 14.2, 0, 118)], 4.7)[None], 4.7, 2, 0)[0], [(s * 18.6, 0.0, 111.0), (s * 13.0, 13.4, 103.0)]])
        o.append(ruban(P_, 1.8, "cuirm", "cuirn", (1, 0, 0), "auto", 0, .6, .35, 36, dehors=(0, 0, 128)))
        p = P_[1] + (0, -1.0, 0)
        o.append(tag(net(H.blob(tuple(P_[0] + (0, -.5, .2)), (1.2, .7, 1.2), "laiton", sub=1), 20), "chest"))
        o += tags(boucle4(p, (0, -1, .1), (1, 0, 0), 2.4, 2.0, "laiton", .42), "chest")


def bras_(o, k):
    """Manches larges ; gros gant d'apicultrice a droite, bras gauche nu bande de lin, une abeille posee sur la main."""
    for s, c_ in ((1, "l"), (-1, "r")):
        manche_(k, "ecru", c_, ((-.06, .12, .55, 1.0), (4.2, 3.6, 2.4, 1.6)), (-.06, 1.0), 7 + s, "miel", 7, 1.5, ((.34, .10, 45, 1.0), (.62, .12, 40, .9)), (1, 0), dome=.62, m=44, n=26, nv=20)
    # Gauche : manche retroussee au coude, avant-bras nu, bandes
    for t, e, w_ in ((.98, 2.6, 2.0), (.88, 2.1, 1.7)):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, w_, e, "ecru" if t > .9 else "ecru2", None, 1.1, .3, "lowerarm_l", "l", 28)
    o.append(chairm_(k, AVANT, lambda p: p[:, 0] > 0, TEINT, "auto", .5, nom="bras"))
    o.append(chairm_(k, MAIN, lambda p: p[:, 0] > 0, TEINT, "hand_l", .6, nom="main"))
    for q in bandage(k.vb, k.A, k.c, k.b, .03, .50, 5, 1.6, "lin", .45, 5):
        k.membre(q, "lowerarm_l", "l")
    a, b = A3(*j("middle_01", 1)), k.c
    n = A3(.62, -.2, .76)
    o += tags(abeille_(b * .30 + a * .70 + unit(n) * 1.5, unit(a - b), n, 1.35), "hand_l")
    # Droite : gant de cuir jusqu'au coude, manchette d'alveoles
    q = gaine(k.vb, k.A, k.c, k.b, (.0, 1.10), ((.0, .12, .5, 1.0, 1.10), (.7, 1.1, 1.4, 2.4, 2.8)), "cuirm", "miel2", 3, .5, ((.16, .10, 60, .8), (.6, .12, 45, .7)), 20, 36, .6, 1.2, seed=4, nv=13, far=18, cotes=(0, 1), dos=True)
    k.membre(q, "lowerarm_l", "r")
    for t in (.10, .80):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, .9, 2.0 if t < .5 else 3.0, "cuirn", "laiton", .5, .25, "lowerarm_l", "r", 26)
    o.append(gant_(k, -1, "cuirm", .30, .42))


if __name__ == "__main__":
    recule(1.05, 5)
    principal2(globals())
