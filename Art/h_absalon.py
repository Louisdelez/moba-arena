"""Absalon, le Geolier des Ames : vieux gardien de prison de Noctaine, barbe blanche carree, oeil de fer, cage-lanterne pleine d'ames, longue chaine a menottes (voir CHAMPIONS_60.md, 87).

Lancer : pool.ps1 'h_absalon:croquis87' | 'h_absalon:champion87' | 'h_absalon:arme87'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot85 import *

brancher(sys.modules[__name__])
SQUELETTE = "Manny"
TEINT = (.600, .400, .320)
BLANC, BLANCC, GRISB = A3(.600, .630, .670), A3(.930, .950, .970), A3(.250, .260, .285)
AME0, AME1, AME2 = A3(.006, .180, .150), A3(.025, .640, .460), A3(.460, 1.0, .780)
AXE = lambda: vers_main((0, 0, 1))


# ------------------------------------------------------------------ Matieres
def matieres_():
    taches()
    tissage("drap", 256, 16)
    rayures("cotele", ((.25, .20), (.75, .20)), 0)
    veines()
    dessin("serrure", [([(-.62, -.62), (-.30, -.86), (.30, -.86), (.62, -.62)], [.05, .06, .06, .05], 1), ([(math.cos(a) * .84, math.sin(a) * .84) for a in np.linspace(.75, 5.5, 14) + 1.57], [.05], 1)], plein=(([(math.cos(a) * .30, .22 + math.sin(a) * .30) for a in np.linspace(0, TAU, 26)[:-1]], 1), ([(-.12, .10), (.12, .10), (.26, -.56), (-.26, -.56)], 1)))
    mats3(uni=S_((.036, .056, .078), lo=.45, hi=2.1), uni2=S_((.020, .030, .044), lo=.5, hi=2.0), unip=S_((.036, .056, .078), lo=.45, hi=2.1), lis=S_((.060, .300, .290)), doubl=S_((.050, .150, .160)), pantal=S_((.040, .042, .052), lo=.5, hi=2.0), chemise=S_((.420, .400, .350)), papier=S_((.640, .540, .370)), fil=S_((.420, .400, .330)),
          cuirn=CUIR_((.052, .034, .030)), cuirb=CUIR_((.135, .066, .036)), rouge=CUIR_((.190, .030, .028)), laiton=LAITON_((.500, .300, .090)), corde=((.300, .240, .160), dict(rough=.85, edge=1.2, scale=.08, ao=4, bump=.15, cavity=1.0)),
          noir=((.010, .012, .016), dict(rough=.5, edge=.6, scale=.06, ao=4, bump=.05, cavity=.5)), ame_l=GLOW_((.10, .90, .78)), ame_c=GLOW_((.60, 1.0, .92)))
    acier_("fer_n", (.060, .062, .072), rough=.48, lo=.40, hi=2.3, edge=2.4, bump=.16, scale=.06)
    acier_("fer_c", (.210, .220, .240), rough=.38, lo=.50, hi=1.8)
    acier_("rouil", (.170, .085, .050), rough=.60, lo=.45, hi=1.9, edge=1.9, bump=.20, scale=.06)
    brode("uni", "taches", 34.0, (.52, .54, .58), None, .0, .85, ton=True)
    brode("uni", "drap", 2.6, (.020, .030, .044), None, .0, .45)
    brode("unip", "taches", 30.0, (.50, .53, .58), None, .0, .85, ton=True)
    brode("unip", "drap", 2.6, (.020, .030, .044), None, .0, .45)
    brode("uni2", "taches", 20.0, (.55, .55, .60), None, .0, .8, ton=True)
    brode("pantal", "taches", 20.0, (1.9, 1.8, 1.7), None, .0, .5, ton=True)
    brode("pantal", "cotele", 1.6, (.022, .023, .030), None, .0, .5)
    brode("cuirb", "taches", 12.0, (.55, .50, .46), None, .0, .8, ton=True)
    brode("cuirn", "taches", 12.0, (1.8, 1.6, 1.5), None, .0, .5, ton=True)
    for n, c in (("laiton", (.72, .50, .22)), ("fer_n", (.20, .20, .23)), ("fer_c", (.46, .48, .52)), ("rouil", (.36, .20, .13)), ("ame_l", (.25, .95, .85)), ("ame_c", (.75, 1, .95)), ("noir", (.03, .03, .04))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Les ames et leur quincaillerie
def ame_(P, r, face=(0, -1, 0), lum=.42, seed=0, triste=0.0):
    """Une ame : tete ronde, longue traine qui ondule, deux yeux et une bouche noire. P = de la tete a la queue."""
    P = np.asarray(P, float)
    o = langue(P, r, ((0, AME2), (.18, AME1 * 1.25 + .05), (.55, AME1), (1, AME0)), 17, 8, (.12, .62, .92, 1.0, .92, .70, .52, .38, .24, .12, .03), lum)
    L = [o]
    d = unit(P[0] - spline(P, 20)[3])
    f = unit(np.asarray(face, float) - d * (np.asarray(face, float) @ d))
    s = np.cross(d, f)
    c = spline(P, 15)[2]
    for x in (-1, 1):
        L.append(tag_noir(c + f * r * .80 + s * x * r * .38 + d * r * .22, r * .20, r * .27, f, d, s))
    L.append(tag_noir(c + f * r * .84 - d * r * .34, r * .15, r * (.20 + .1 * (seed % 2)), f, d, s))
    return L


def tag_noir(c, w, h, f, d, s):
    q = H.blob((0, 0, 0), (1, 1, 1), "noir", sub=1)
    V = getV(q)
    setV(q, c + s * (V[:, :1] * w) + d * (V[:, 2:3] * h) + f * (V[:, 1:2] * w * .45))
    return net(q, 40)


def cle_(l, r, mat="fer_c", seed=0, trefle=True):
    """Grande cle : anneau (trefle ou coeur) en haut a l'origine, fut, panneton dente. Pend vers -Z, dans le plan XZ."""
    g = np.random.default_rng(seed)
    L = []
    w = l * .15
    a = np.linspace(0, TAU, 15)
    if trefle:
        for x, z in ((0, -w * .2), (-w * .92, -w * 1.55), (w * .92, -w * 1.55)):
            L.append(net(tube(np.stack([x + np.cos(a) * w * .74, 0 * a, z + np.sin(a) * w * .74], 1), r * .72, 6, M[mat]), 24))
        z0 = -w * 2.3
    else:
        L.append(net(tube(np.stack([np.cos(a) * w * 1.3, 0 * a, -w * .9 + np.sin(a) * w * 1.1], 1), r * .85, 6, M[mat]), 24))
        z0 = -w * 2.0
    L.append(net(lathe([(.05, -l), (r * .9, -l + .2), (r * 1.05, -l * .95), (r * .80, -l * .92), (r * .80, z0 - 2.4), (r * 1.5, z0 - 1.9), (r * 1.0, z0 - 1.2), (r * 1.6, z0 - .5), (r * 1.0, z0 + .4)], 8, M[mat], "fut"), 24))
    h = l * .24
    z1 = -l * .94
    n = 3 + seed % 2
    for i in range(n):                                                             # dents du panneton
        zz = z1 + h * (i + .5) / n
        L.append(net(poutre([(r * .5, 0, zz), (r * .5 + l * g.uniform(.11, .19), 0, zz)], [r * .42, r * .42], [h / n * .36, h / n * .30], mat, (0, 0, 1), 6, 8, 2), 20))
    L.append(net(poutre([(r * .5, 0, z1 + h * .5), (r * .5 + l * .085, 0, z1 + h * .5)], [r * .34, r * .34], [h * .5, h * .5], mat, (0, 0, 1), 8, 8, 2), 20))
    return L


def tourne(L, c, ex, ey, ez):
    """Pose des pieces dans le repere (ex, ey, ez) a l'origine c."""
    R = np.stack([unit(ex), unit(ey), unit(ez)], 1)
    for q in L:
        setV(q, getV(q) @ R.T + np.asarray(c, float))
        if np.linalg.det(R) < 0:
            q.data.flip_normals()
    return L


def fers(c, axe, bas, R=6.4, h=2.6, ouv=0.0, lum=True, mat="fer_n"):
    """Un bracelet de menotte : deux demi-cercles d'acier, charniere, boite a serrure. axe = axe du poignet, bas = ou se trouve la charniere, ouv = ecart des machoires."""
    ax = unit(axe)
    b = np.asarray(bas, float)
    b = unit(b - ax * (b @ ax))
    s = np.cross(ax, b)
    c = np.asarray(c, float)
    L = []
    p0 = c + b * R                                                                  # charniere
    for k in (1, -1):
        a = np.linspace(.10, PI - .06, 11)
        P = np.stack([np.cos(a), np.sin(a) * k], 1) * R
        q = -k * ouv                                                                # les machoires s'ecartent, elles ne se croisent pas
        P = np.stack([(P[:, 0] - R) * math.cos(q) - P[:, 1] * math.sin(q) + R, (P[:, 0] - R) * math.sin(q) + P[:, 1] * math.cos(q)], 1)
        X = c + b * P[:, :1] + s * P[:, 1:]
        n_ = unit(X - (X.mean(0) - b * R * .1))
        L.append(tailler(poutre(X, [h, h * 1.05, h], [1.05, 1.05, 1.05], mat, tuple(n_[5]), 6, 8, 11, 20), 2.6, .5, 14))
        for z in (1, -1):
            L.append(net(tube(X + ax * z * h * .92 + (X - (c + b * R * 0)) * .02, .52, 5, M["fer_c"]), 24))
        if lum:
            L.append(net(tube(X[1:-1] + unit(X[1:-1] - X.mean(0)) * 1.05, .34, 4, M["ame_l"]), 0))
        L.append(net(poutre([X[-1] - unit(X[-1] - X[-2]) * .6, X[-1] + unit(X[-1] - X[-2]) * 2.2], [h * .7, h * .5], [.8, .6], "fer_c", tuple(n_[-1]), 5, 8, 3), 20))
    L.append(net(tube([p0 - ax * h * 1.35, p0 + ax * h * 1.35], [1.45, 1.45], 9, M["fer_c"]), 24))
    L.append(tailler(poutre([p0 + b * .4, p0 + b * 4.6], [h * .95, h * .85], [2.4, 2.0], mat, tuple(s), 6, 8, 5, 20), 2.4, .6, 14))
    for k in (1, -1):
        L += cabochon(p0 + b * 2.6 + s * 2.1 * k, .85, .85, "ame_c", "laiton", tuple(s * k), .3, 10, .34)
    return L


def chaine85():
    """La longue chaine : la main en tient trois tours ; un bracelet se dresse devant comme une tete de serpent, l'autre traine."""
    L = []
    F = lambda *d: vers_arme(AXE(), d)
    W = lambda P: np.array([F(*p) for p in P])
    q = np.linspace(0, 1, 70)
    a = q * TAU * 2.5 + PI / 2                                                      # la boucle tenue dans la main
    tour = np.stack([-1.0 + 5.0 * (q - .5) + 1.3 * np.sin(a * 2), np.cos(a) * (9.5 + 2.0 * q), -13.5 - 1.6 * q + np.sin(a) * (14.5 + 2.2 * q)], 1)
    L += chaine_(W(tour), 2.35, "fer_n", .62, 5, 8)
    t1 = [(1.5, 8.5, -8), (-2, 14, -34), (-9, 9, -62), (-14, -8, -80), (-13, -26, -82), (-6, -40, -70), (-8, -48, -52)]
    L += chaine_(W(t1), 2.35, "fer_n", .62, 5, 8)
    t2 = [(-3.5, -9.0, -6), (-7, -20, -14), (-14, -33, -6), (-17, -37, 12), (-12, -31, 30), (-13, -30, 46)]
    L += chaine_(W(t2), 2.35, "fer_n", .62, 5, 8)
    x = np.linspace(0, 1, 44)                                                       # la lueur qui la fait tenir debout
    S = spline(np.array(t2, float), 44)
    for k in (0, PI):
        P = S + np.stack([np.cos(x * 15 + k) * 3.6, np.sin(x * 15 + k) * 3.6, 0 * x], 1) * (.35 + .65 * np.sin(x * PI))[:, None]
        L.append(langue(W(P), .85, ((0, AME0), (.5, AME1), (1, AME2)), 30, 4, (.05, .8, 1, .9, .05), .55))
    L += fers(F(-14, -36, 57), F(1, .25, 0), F(.0, .5, -1), 7.6, 2.9, .52)
    L += fers(F(-9, -52, -42), F(.35, 1, .1), F(.15, .2, -1), 7.0, 2.7, .0)
    for P, r, sd in (([(-13, -42, 92), (-15, -44, 84), (-10, -43, 76), (-15, -40, 67), (-13, -37, 55)], 3.4, 1),):
        P = np.array(P, float)
        L += ame_(W(P), r, F(-.1, -1, .1), .45, sd)
    for z in (-1, 1):                                                              # poignee de cuir la ou la main serre
        pass
    L.append(tailler(poutre([(0, .2, -6.5), (0, .4, 0), (0, .2, 6.5)], [2.2, 2.4, 2.2], [2.2, 2.4, 2.2], "cuirb", (1, 0, 0), 3, 10, 6, 20), 3.0, .5))
    for z in (-6.8, 6.8):
        L.append(anneau_((0, .2, z), (1, 0, 0), (0, 1, 0), 2.5, .75, "fer_c", 15, 5))
    return L


arme_seule = chaine85


# ------------------------------------------------------------------ La tete
def tete_(k):
    sk = np.array(TEINT)
    v, T = tete4(k, TEINT, dict(menton=(0, -.55, -.75), menton2=(.75, -.25, -.55), angle=(.95, -.10, -.55), joue=(.10, .10, -.55), pommette=(.45, -.10, -.40), nez=(.15, -.70, -1.05), base_nez=(0, -.10, -.55), aile=(.70, -.20, -.35), racine=(.25, -.85, .35), arcade=(.35, -.95, -.25), front=(0, .55, .35), tempe=(-.15, .2, 0), bouche=(.15, .05, -.35), levre=(0, .25, -.25), coin_ext=(.05, .0, -.35), coin_int=(.05, 0, .05), haut=(0, .2, -.15), cote=(.40, 0, 0), nuque=(0, .60, 0)), 12000, 1.03,
                 iris=(.100, .260, .270), sourcil=tuple(BLANC * .9), levres=(.330, .170, .150), fronce=.52, epais=1.25, cils=False, taches=22, regard=(.0, -.04), retouche=vieux(.95), barbe=.35, poil=tuple(GRISB),
                 sourcils=[(1.0, 1.55), (2.3, 2.25), (3.9, 2.70), (5.4, 2.25), (6.5, 1.25)],
                 marques=[([(2.2, 6.0), (3.4, 4.0), (4.9, 2.6)], [.10, 1.1, .5], tuple(sk * (.92, .62, .58)), .55, False), ([(5.4, 1.0), (6.3, -1.4), (5.6, -4.4)], [.5, 1.3, .2], tuple(sk * (.92, .60, .56)), .55, False), ([(4.0, 5.2), (5.6, 3.6), (6.8, 1.4)], [.02, .16, .02], tuple(sk * (1.15, .85, .80)), .7, False), ([(4.7, -2.6), (6.0, -3.3), (6.6, -4.8)], [.02, .14, .02], tuple(sk * (1.15, .85, .80)), .7, False),
                          ([(-1.0, -2.6), (0, -3.1), (1.0, -2.6)], [.3, .7, .3], tuple(sk * (1.02, .60, .52)), .5, False), ([(-3.4, -2.4), (-4.8, -2.5), (-5.9, -1.9)], [.2, .9, .2], tuple(sk * (1.02, .62, .55)), .35, False)])
    g = np.random.default_rng(87)
    T.append(tag(tailler(couronne_cheveux(v, BLANC * .85, ep=.45, faces=1500), 2.2, .6), "head"))
    for s in (1, -1):                                                              # cotes et nuque coupes court, favoris
        for i in range(9):
            q = i / 8
            a0 = E0 + A3(s * np.interp(q, [0, .4, 1], [7.6, 8.0, 3.0]), np.interp(q, [0, .4, 1], [-1.2, 4.2, 10.6]), np.interp(q, [0, 1], [4.6, 4.0]))
            T.append(tag(meche4([a0, a0 + (s * .4, .8, -2.4), a0 + (s * .1, 1.2, -5.2), a0 + (-s * .5, 1.0, -8.0)], 1.25, BLANC * g.uniform(.7, 1.0), BLANCC, 8, (.6, 1, .85, .5, .05), dehors=(s, .3 * q, 0), ep=.32), "head"))
    T += barbe_carree(g)
    for s in (1, -1):                                                              # gros sourcils blancs
        for i in range(8):
            q = i / 7
            p = v.onto(v.nu, [tuple(E0 + A3(s * (1.3 + 4.9 * q), 0, 1.95 + 1.3 * math.sin(PI * (q * .72 + .08))))], (0, -1, 0), .25)[0]
            T.append(tag(meche4([p, p + (s * .7, -.75, .35), p + (s * 1.5, -.6, .05), p + (s * 2.2, -.1, -.55)], .40, BLANC, BLANCC, 6, (.6, 1, .7, .04), dehors=(0, -1, .3)), "head"))
    T += kepi(v)
    # L'oeil de fer : coque rivetee sur l'orbite gauche, fente turquoise
    c = v.onto(v.nu, [tuple(E0 + A3(3.35, 0, .05))], (0, -1, 0), 0)[0]
    n = unit(A3(.26, -1, .02))
    L = cabochon(c + n * -.30, 2.35, 2.05, "fer_c", None, tuple(n), 1.45, 18)
    L.append(net(tube([c + n * .55 + unit(np.cross(n, (0, 0, 1))) * math.cos(a) * 2.45 + A3(0, 0, 1) * math.sin(a) * 2.15 - n * .25 * math.cos(a) ** 2 for a in np.linspace(0, TAU, 23)], .52, 6, M["rouil"]), 26))
    e = unit(np.cross(n, (0, 0, 1)))
    e = e if e[0] > 0 else -e
    L += cabochon(c + n * .98, .78, .78, "ame_l", "fer_n", tuple(n), .30, 14, .30)
    L += cabochon(c + n * 1.25, .30, .30, "ame_c", None, tuple(n), .12, 10)
    for a in (.5, 1.6, 2.7, 3.7, 4.7, 5.8):
        L.append(net(H.blob(tuple(c + n * .75 + e * math.cos(a) * 2.5 + A3(0, 0, 1) * math.sin(a) * 2.2), (.36, .36, .36), "laiton", sub=1), 20))
    P = np.array([E0 + A3(5.4, 0, .5), E0 + A3(6.9, 0, 1.3), E0 + A3(7.8, 0, 2.0)])
    P = np.concatenate([v.onto(v.nu, [tuple(P[0])], (0, -1, 0), .5), v.onto(v.nu, [tuple(P[1])], (.5, -1, 0), .5), [E0 + A3(8.5, -.2, 2.2), E0 + A3(8.8, 3.2, 2.6)]])
    L.append(ruban(P, .85, "cuirn", "cuirb", (0, 0, 1), "head", 0, .4, .25, 14, dehors=tuple(CT)))
    T += tags(L, "head")
    log("tete")
    return v, T


def barbe_carree(g):
    """Barbe blanche, peignee et coupee droit comme un registre ; moustache epaisse, une petite cle nouee dedans."""
    T = []
    bas = E0[2] - 29.0
    for s in (1, -1):
        for rang, (dz, dy, w, nb, k) in enumerate(((0, .3, 1.25, 11, .42), (-.9, -.4, 1.15, 11, .66), (-1.8, -1.1, 1.05, 10, .86), (-2.6, -1.7, .95, 9, 1.02), (-3.2, -2.3, .85, 7, 1.15))):
            for i in range(nb):
                f = np.clip((i + .5 * (rang % 2)) / (nb - 1), 0, 1)
                a = E0 + A3(*[np.interp(f, [0, .25, .5, .75, 1], q) for q in ((7.4, 7.2, 6.2, 3.8, .7), (1.4, -1.2, -4.2, -7.0, -8.2), (-1.0, -5.4, -8.6, -9.8, -9.6))]) * (s, 1, 1) + (0, dy + .2, dz * (.4 + .6 * f) + .5)
                x = s * np.interp(f, [0, .35, 1], [9.2, 7.8, .5]) * (1 - .05 * rang) + g.normal(0, .25)
                c = A3(x, E0[1] + np.interp(f, [0, .4, 1], [-6.4, -10.8, -13.4]) + dy * .9, bas + g.uniform(-1.0, 1.4) + (1.8 if rang == 4 else 0))
                on = (.55 if i % 2 else -.55) * g.uniform(.5, 1.2)                      # chaque meche ondule
                m1 = a + (c - a) * .26 + A3(s * np.interp(f, [0, 1], [1.6, .2]) + on, -1.7, 0) + g.normal(0, .25, 3)
                m2 = a + (c - a) * .52 + A3(s * np.interp(f, [0, 1], [1.3, .1]) - on, -1.5, 0) + g.normal(0, .30, 3)
                m3 = a + (c - a) * .78 + A3(s * np.interp(f, [0, 1], [.7, .0]) + on * .8, -.8, 0) + g.normal(0, .30, 3)
                q = k * g.uniform(.72, 1.2)
                T.append(tag(meche4([a, m1, m2, m3, c], w * g.uniform(.8, 1.2), BLANC * q, BLANCC * min(q, 1.0), 8, (.38, .95, 1.05, .95, .30), dehors=(s * np.interp(f, [0, 1], [.9, .12]), -1, .05), ep=.42, vrille=g.uniform(-.4, .4)), "head"))
        for i, (x, l) in enumerate(((.4, 4.0), (.9, 5.2), (1.4, 6.4), (1.9, 7.2), (2.4, 7.8))):      # moustache
            T.append(tag(meche4([E0 + (s * x * .6, -9.0 + .1 * i, -4.6), E0 + (s * (x + 1.9), -9.7 + .2 * i, -5.5), E0 + (s * (x + 3.3), -8.8 + .1 * i, -7.4), E0 + (s * (x * .8 + 3.6), -8.6, -5.2 - l)], .80, BLANC * g.uniform(.6, 1.1), BLANCC * g.uniform(.8, 1), 9, (.5, 1, 1, .75, .05), dehors=(s * .3, -1, .2), ep=.65), "head"))
    q = net(poutre([E0 + (0, -3.6, -11.0), E0 + (0, -6.4, -15.0), E0 + (0, -9.4, -21.0), E0 + (0, -11.0, -27.2)], [4.6, 6.4, 7.0, 6.6], [1.2, 2.0, 2.2, 1.6], "crin", (0, -1, 0), 3, 10, 9), 40)
    set_col(q, "peint", np.tile((*(GRISB * 1.3), 0), (len(q.data.vertices), 1)).astype(np.float32))      # fond de barbe : pas de trou noir entre les meches
    T.append(tag(q, "head"))
    K = []
    for i in range(110):                                                            # brins fins par-dessus
        s = 1 if i % 2 else -1
        f = g.uniform(0, 1)
        x = s * np.interp(f, [0, 1], [8.0, .4])
        y = E0[1] - np.interp(f, [0, 1], [8.6, 15.6])
        z0, l = E0[2] - g.uniform(11, 21), g.uniform(5, 9)
        z1 = max(z0 - l, bas)
        p = A3(x * .92, y + 1.0 - .02 * (E0[2] - z0), z0)
        d = A3(x, y - .3, z1)
        K.append(([p, p + (d - p) * .35 + (0, -.5, 0), p + (d - p) * .7 + (0, -.5, 0), d], .26, BLANC * g.uniform(.7, 1.1), BLANCC, A3(s * .2, -1, 0)))
    T.append(tag(poils(K), "head"))
    p = A3(3.6, E0[1] - 15.4, bas + 5.0)
    L = cle_(8.0, .52, "laiton", 1, False)
    T += tags(tourne(L, p, (1, .1, 0), (0, 1, 0), (0, 0, 1)), "head")
    T.append(tag(net(tube([p + (-1.6, 1.2, 1.2), p + (0, -.6, .6), p + (1.6, 1.2, 1.2)], .42, 5, M["lis"]), 26), "head"))
    return T


def kepi(v):
    """Casquette de gardien : calot haut un peu ecrase, bandeau turquoise, plaque a trou de serrure, visiere de cuir fendillee."""
    L = []
    TH = np.linspace(-PI, PI, 44, endpoint=False)[None]
    y0 = E0[1] + 1.7
    q, G = bandeau_(v, 6.1, 2.0, .9, "lis", None, 1.25, .5, .3, 44, n=5)
    L.append(q)
    base = G[0]
    c = base.mean(0)
    R = base - c
    N = [(1.00, 0, .0), (1.05, 1.2, .1), (1.13, 4.4, .5), (1.17, 6.6, 1.0), (1.12, 7.6, 1.3), (.96, 7.7, 1.4), (.55, 7.1, 1.4), (.06, 6.9, 1.4)]
    G2 = np.array([c + R * (k, k, 1) + A3(0, 0, z) + A3(.6, -1, 0) * d * .4 + np.stack([0 * TH[0], 0 * TH[0], (1.1 * np.cos(TH[0]) + .55 * np.sin(TH[0] * 3 + 1)) * min(z / 7, 1)], 1) for k, z, d in N])
    L.append(tag(coque(G2[::-1], "unip", None, tuple(c + (0, 0, 2)), .5, .4, .1, .1, -.3, 36, 10, True, (0, 0, 0, 0), True, angle=34), "head"))
    for G_, z, m_, r in ((base, .15, "laiton", .34), (G[-1], -.1, "lis", .40)):
        P = np.concatenate([G_, G_[:1]]) + (0, 0, z)
        L.append(tag(net(tube(P, r, 5, M[m_]), 26), "head"))
    P = np.concatenate([G2[3], G2[3][:1]])
    L.append(tag(net(tube(P, .42, 5, M["lis"]), 26), "head"))
    a = np.linspace(-1.12, 1.12, 21)[None]                                          # visiere
    w = np.linspace(0, 1, 6)[:, None]
    B_ = np.stack([np.interp(a[0], TH[0], G[-1][:, i]) for i in range(3)], 1)
    dd = unit((B_ - (0, y0, 0)) * (1, 1, 0))
    G3 = B_[None] + dd[None] * (.2 + w[..., None] * 5.4 * (np.cos(a[0] * 1.25) ** .7)[None, :, None]) - A3(0, 0, 1) * (w ** 1.5 * 2.6)[..., None]
    L.append(tag(coque(G3, "cuirn", "laiton", tuple(c - (0, 0, 12)), .55, .4, .16, .12, .2, 22, 6, False, (0, 1, 0, 0), True, angle=30), "head"))
    p = B_[10] + A3(0, -.8, 2.9)                                                    # plaque
    s_ = unit(A3(0, -1, .05))
    L += tags(cabochon(p, 2.1, 2.4, "laiton", "laiton", tuple(s_), .5, 14, .4), "head")
    L.append(tag(tag_noir(p + s_ * .62 + (0, 0, .45), .62, .62, s_, A3(0, 0, 1), A3(1, 0, 0)), "head"))
    L.append(tag(net(poutre([p + s_ * .55 + (0, 0, .2), p + s_ * .55 - (0, 0, 1.3)], [.28, .62], [.30, .30], "noir", tuple(s_), 5, 8, 3), 20), "head"))
    for s in (1, -1):
        i = 0 if s < 0 else 20
        L.append(tag(net(H.blob(tuple(B_[i] + dd[i] * .8 + (0, 0, .6)), (.8, .8, .8), "laiton", sub=2), 20), "head"))
    q = np.array([B_[i] + dd[i] * .85 + (0, 0, .55 - .5 * math.sin(PI * i / 20)) for i in range(0, 21, 2)])
    L.append(ruban(q, .55, "cuirn", None, (0, 0, 1), "head", 0, .3, .2, 22, dehors=tuple(c)))
    return L


# ------------------------------------------------------------------ Le corps
def champion87():
    reset()
    rig("Manny")
    axes_main()
    matieres_()
    bd.PLANS.clear()
    bd.PLANS.update(uni=11.0, pantal=7.0, cuirb=6.0)
    o = []
    k = Chair(o, "homme", {"chest": 1.18, "clav": 1.13, "spine": 1.24, "pelvis": 1.16, "neck": 1.12, "upper": 1.20, "fore": 1.18, "mi": 1.10, "hand": 1.12, "thigh": 1.16, "shin": 1.12})
    carrure(k, 4.5, 1.10)
    v, T = tete_(k)
    tv, D = k.vt, k.T
    s_ = capote(o, k, tv, D)
    bras_(o, k)
    jambes_(o, k)
    ceinture_(o, k, tv, D, s_)
    cage(o, k, tv, D)
    o += pour_arme(incline(chaine85(), AXE()))
    leger(o, ("cuirn",), .55, 3000)
    for q in o + T:
        if q.name.startswith("cou"):
            apply_mod(q, "DECIMATE", ratio=.25)
    log("corps")
    return o, T


def capote(o, k, tv, D):
    """Longue capote croisee a deux rangs de boutons, passepoil turquoise, bas brule ; pelerine courte sur les epaules."""
    T0, ZB, W = 100.0, 23.0, .42
    ch = dechire(30, 5, (.2, 3.4), 3)
    sur_, sous = (lambda z: np.interp(z, [23, 60, 100, 125, 150], [.02, -.10, -.42, -.52, -.40])), (lambda z: np.interp(z, [23, 60, 100, 150], [-.30, -.12, -.22, -.20]))
    q, G = croisee(D, tv, 150.0, ZB, sur_, sous, "uni", "lis", "doubl", 2.4, (12.0, 18.0), 7, 2.0, lambda u: ch(u) * .9, taille=T0, seed=7, bord=.7, ep=.8, nu=60, nv=20, dessus=2.3, wave=W, fil=(1.4, .30))
    o.append(q)
    centre_sur("uni", "serrure", G, .497, .63, 27.0, (.070, .420, .400), force=.75)
    s_ = surface(q)
    n_ = lambda z: (150.0 - z) / (150.0 - ZB)
    for z in (140.5, 131.0, 121.5, 112.0, 90.5, 80.0):                             # deux rangs de boutons
        for a in (float(sur_(z)) + .14, float(sur_(z)) + .74):
            p, d = s_(a, z, .5), unit(A3(math.sin(a), -math.cos(a), 0))
            for x in cabochon(p, 1.35, 1.35, "laiton", "laiton", tuple(d), .55, 9, .34):
                o.append(suit(x, T0, ZB, W))
    for a in (1.38, -1.38, 2.45, -2.45):                                            # coutures des panneaux
        zs = np.linspace(143, 34, 30)
        o.append(suit(net(tube(np.array([s_(a + .08 * math.copysign(1, a) * ((z - 100) / 60) ** 2, z, .40) for z in zs]), .36, 5, M["uni2"]), 26), T0, ZB, W))
    Q = np.array([s_(PI, z, .4) for z in np.linspace(92, 30, 22)])                  # fente du dos, passepoil
    o.append(suit(net(tube(Q, .50, 5, M["lis"]), 26), T0, ZB, W))
    q, _ = pan_sur(s_, (2.42, TAU - 2.42), (106.5, 99.5), .9, "uni2", "lis", 5, 15, .6, .5, "belly", cotes=(1, 1, 1, 1))   # martingale
    o.append(q)
    for a in (2.56, TAU - 2.56):
        p, d = s_(a, 103.0, 2.0), unit(A3(math.sin(a), -math.cos(a), 0))
        o += tags(cabochon(p, 1.5, 1.5, "laiton", "laiton", tuple(d), .6, 12, .36), "belly")
    for u0, v0, w, h, m_, f_, t_ in ((.13, n_(84), 6.6, 3.6, "uni2", "carre", .05), (.80, n_(84), 6.6, 3.6, "uni2", "carre", -.05), (.66, n_(56), 5.0, 6.0, "uni2", "carre", .12), (.27, n_(44), 4.6, 4.2, "cuirn", "carre", -.18)):
        for x in cousu(G, u0, v0, w, h, .5, m_, "lis" if h < 4 else None, f_, t_, (0, -1, 80), 6, 8, .5, points=None if h < 4 else "fil", sur=q if False else o[0], bas=-1.2):
            o.append(suit(x, T0, ZB, W))
    # Pelerine
    P_, GP = pelerine(k, D)
    o += P_
    # Col droit, col de chemise
    o.append(col_montant(149.0, 157.5, 10.4, 11.6, "uni2", "lis", 1.4, .55, 1.02, .7, .6, "neck", evase=.8))
    return s_


def pelerine(k, D):
    TH = np.linspace(.42, TAU - .42, 74)[None]
    w = np.linspace(0, 1, 13)[:, None]
    c, s = np.cos(TH), np.sin(TH)
    X = 8.6 + (32.0 - 8.6) * w ** .92
    Y = 9.6 + (19.5 - 9.6) * w ** .8
    Z = 156.0 - 17.0 * w ** 1.15 - 9.0 * w ** 2.4 - 3.0 * np.abs(c) * w
    q = 0 * TH
    G = np.stack([s * (X + q), 1.0 - c * (Y + q), Z + np.broadcast_to(1.0 * np.sin(TH * 5) * w ** 3, Z.shape)], 2)
    G = repousse(k, G, np.interp(w, [0, .3, 1], [2.8, 4.6, 5.8]), 6, .7)
    f_ = (pli(TH * 8 + .9 * np.sin(TH * 2 + .5)) + 1) * 1.15 * w ** 1.1 + (pli(TH * 15 + 1.3) + 1) * .35 * w ** 2     # les plis, une fois posee
    G = G + unit((G - (0, 1, 0)) * (1, 1, 0) + (0, 0, 9.0 * (1 - 0))) * f_[..., None]
    L = [tag(coque(G, "unip", "lis", (0, 1, 135), .75, .8, .3, .18, -.3, 62, 11, False, (1, 1, 1, 1), True, doublure="doubl", fil=(1.6, .32), angle=28), "auto")]
    L[0]["fixe"] = 1
    for u in (.18, .335, .665, .82):                                                # coutures de la pelerine
        Q = np.array([bil(G, np.array(u), np.array(x)) for x in np.linspace(.10, .97, 15)])
        L.append(tag(net(tube(Q + unit((Q - (0, 1, 0)) * (1, 1, 0) + (0, 0, 8)) * .95, .38, 4, M["uni2"]), 26), "auto"))
    for u0, v0, w_, h_, m_, t_ in ((.27, .62, 4.4, 3.8, "uni2", .2), (.60, .70, 4.8, 3.6, "cuirn", -.15)):
        L += tags(cousu(G, u0, v0, w_, h_, .7, m_, None, "carre", t_, (0, 1, 130), 5, 7, .45, points="fil", sur=L[0], bas=-1.2), "auto")
    a_ = np.linspace(.50, TAU - .50, 34)[None]                                     # grand col rabattu, borde de turquoise
    v_ = np.linspace(0, 1, 5)[:, None]
    C = np.stack(np.broadcast_arrays(np.sin(a_) * (9.6 + 8.6 * v_), .8 - np.cos(a_) * (10.2 + 7.0 * v_ + 1.2 * np.cos(a_) * v_), 158.6 - 2.4 * v_ - 5.2 * v_ ** 2 - 1.6 * np.cos(a_) * v_), 2)
    C = repousse(k, C, np.array([3.4, 6.6, 8.8, 9.6, 9.8])[:, None], 4, .6)
    L.append(tag(coque(C, "uni2", "lis", (0, 1, 140), .7, .7, .26, .16, -.3, 34, 5, False, (0, 1, 1, 1), True, doublure="doubl", angle=28), "auto"))
    for s_, t in ((1, "pad_l"), (-1, "pad_r")):                                    # epaulettes a franges de laiton
        a = k.a * (s_, 1, 1) + A3(s_ * .6, 0, 12.6)
        P = [a + A3(-s_ * 9.5, .3, 2.6), a + A3(-s_ * 3, 0, 2.4), a + A3(s_ * 3.4, 0, -.2)]
        L.append(tag(tailler(poutre(P, [2.6, 3.0, 3.6], [.55, .6, .6], "uni2", (0, 0, 1), 5, 10, 8, 20), 4, .4), t))
        q = np.linspace(-.5, PI + .5, 13)
        e = P[-1]
        R = np.array([e + A3(s_ * math.sin(x) * 4.0, -math.cos(x) * 4.3, .35 - .5 * math.sin(x)) for x in q])
        L.append(tag(net(tube(R, .85, 6, M["laiton"]), 26), t))
        for x in q[1:-1]:
            p = e + A3(s_ * math.sin(x) * 4.2, -math.cos(x) * 4.5, 0)
            L.append(tag(net(tube([p, p + A3(s_ * math.sin(x) * .8, -math.cos(x) * .7, -1.8), p + A3(s_ * math.sin(x) * .7, -math.cos(x) * .6, -4.6)], [.55, .62, .50], 5, M["laiton"]), 24), t))
    for x in (-1, 1):                                                              # agrafe de la pelerine : une chainette
        p = G[1, 0 if x > 0 else -1]
        L += tags(cabochon(tuple(p + A3(-x * 1.4, -1.6, 0)), 1.7, 1.7, "laiton", "laiton", (0, -1, .2), .6, 12, .4), "chest")
    return L, G


def bras_(o, k):
    """Manches de la capote, chevrons d'anciennete, parements ; gant de cuir a gauche, main nue et bracelet de fer a droite."""
    manche_(k, "unip", "lr", ((-.06, .12, .55, 1.0), (3.2, 3.0, 2.2, 1.6)), (-.06, 1.0), 7, None, 5, 1.8, ((.10, .12, 40, 1.6), (.52, .20, 30, 1.9), (.95, .10, 40, 1.4)), dome=.60, m=36, n=26, nv=22)
    avant_(k, "unip", "lr", ((.12, .50, .85, 1.10), (2.6, 2.8, 2.8, 2.0)), (.12, 1.10), 6, None, fronce=((.90, .16, 38, 2.0), (.45, .14, 40, 1.5)), plis=4, creux=1.4)
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.06, .36), ((.06, .36), (3.6, 4.6)), "uni2", "lis", 0, 0, (), 7, 32, .7, .7, (1, 1), dos=True, nv=6), "lowerarm_l")
    for i in range(3):                                                              # boutons du parement
        p = enroule(k.vb, k.A, k.c, k.b, np.array([[1.9]]), np.array([[.12 + .085 * i]]), 5.2, 22, 0)[0, 0]
        a = k.c + (k.b - k.c) * (.12 + .085 * i)
        for q in cabochon(tuple(p), 1.0, 1.0, "laiton", "laiton", tuple(unit(p - a)), .4, 9, .28):
            k.membre(q, "lowerarm_l")
    for i in range(4):                                                              # chevrons
        a = np.linspace(-.85, .85, 9)
        P = enroule(k.vb, k.A, k.b, k.a, (a + PI * .52)[None], (.30 + .085 * i + .10 * np.abs(a))[None], 3.6, 22, .3)[0]
        k.membre(ruban(P, .85, "lis" if i < 3 else "laiton", None, tuple(k.a - k.b), "upperarm_l", 0, .35, .2, 14, dehors=tuple((k.a + k.b) / 2)), "upperarm_l", "l")
    o.append(gant_(k, 1, "cuirn", .25, .45))
    o.append(main_(k, -1, teint=TEINT, ratio=.60))
    menotte(k, "r", "fer_n", "fer_c", .03, .055, 1.1, 1.3, .5)
    c = k.c * (-1, 1, 1) + (k.b - k.c) * (-1, 1, 1) * .03
    L = chaine_([c + (1.0, -4.8, -2.4), c + (1.6, -6.2, -6.0), c + (2.4, -5.0, -11.0), c + (3.0, -4.6, -16.0)], 1.5, "fer_n", .66, 5, 9)
    o += tags(L, "lowerarm_r")


def jambes_(o, k):
    jambe_(k, "pantal", ((-.02, .12, .45, .80, 1.0), (2.0, 2.2, 1.9, 1.7, 1.3)), plis=5, creux=1.0, fronce=((.06, .08, 45, 1.1), (.30, .10, 38, .7)))
    tibia_(k, "pantal", (.52, 1.04), ((.52, .70, .90, 1.04), (.6, 2.2, 2.4, 2.0)), ((.66, .10, 46, 1.4),), 5, 1.0)
    F = chausse(k, "cuirn", "sombre", 32, 1.6, 1.04)
    bout(k, F, "fer_n", 13.0, 700)
    couture_jambe(k, F, PI, "fil", 1.0, 8, 30)
    couture_jambe(k, F, 1.5, "fil", 1.0, 6, 30)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, .95, np.maximum(np.maximum(2.5 - vj.Y, vj.Z - 10.0 - .3 * vj.Y), 1.0 - vj.Z), "cuirb", 800, .3), 3.0, .7), "foot_l")
    for z in (13.0, 20.0, 27.0):
        t = (z - k.p[2]) / (k.g[2] - k.p[2])
        k.membre(gaine(vj, F, k.p, k.g, (t - .035, t + .035), .7, "cuirb", None, 0, 0, (), 4, 26, .5, .35, nv=3), "calf_l")
        p = enroule(vj, F, k.p, k.g, np.array([[.9]]), np.array([[t]]), 1.4, 20, 0)[0, 0]
        for q in boucle4(p, unit((p - (k.p + (k.g - k.p) * t)) * (1, 1, 0)), (0, 0, 1), 1.7, 1.5, "laiton", .34):
            k.membre(q, "calf_l")


def ceinture_(o, k, tv, D, sur):
    """Ceinturon a cadenas ; a gauche l'anneau et ses cinq grandes cles, a droite le registre enchaine."""
    q = jupe_ceinture(k, tv, D)
    o.append(q)
    e_ = surface(q)
    c = e_(-.10, 102.0, .6)
    L = [tailler(poutre([c + (0, -.6, -5.4), c + (0, -1.2, -1), c + (0, -.6, 3.6)], [4.2, 4.7, 4.0], [1.6, 2.2, 1.6], "laiton", (0, -1, 0), 5, 12, 6, 20), 3.2, .5)]
    L.append(net(tube([c + A3(math.cos(a) * 3.0, -1.0, 3.2 + math.sin(a) * 4.4) for a in np.linspace(0, PI, 11)], .95, 7, M["fer_c"]), 26))
    L.append(net(tube([c + A3(math.cos(a) * 1.9, -3.4, -.6 + math.sin(a) * 1.9) for a in np.linspace(0, TAU, 15)], .34, 5, M["fer_n"]), 26))
    L.append(tag_noir(c + (0, -3.2, -.2), .75, .75, A3(0, -1, 0), A3(0, 0, 1), A3(1, 0, 0)))
    L.append(net(poutre([c + (0, -3.1, -.4), c + (0, -3.0, -2.4)], [.34, .72], [.35, .35], "ame_l", (0, -1, 0), 5, 8, 3), 20))
    o += tags(L, "belly")
    for a in (-1.3, -.85, .5, .95, 1.45, 2.3, -2.3, -1.8):
        p = e_(a, 102, .5)
        o.append(tag(net(H.blob(tuple(p), (.95, .95, .95), "laiton", sub=1), 16), "belly"))
    # L'anneau de cles
    a = .86
    n = unit(A3(math.sin(a), -math.cos(a), 0))
    e = np.cross(A3(0, 0, 1), n)
    p = sur(a, 88.0, 4.8)
    L = [net(tube([p + e * math.cos(t) * 8.8 + A3(0, 0, 1) * math.sin(t) * 8.8 for t in np.linspace(0, TAU, 31)], 1.05, 7, M["rouil"]), 26)]
    L += [net(tube([p + e * math.cos(t) * 2.4 + A3(0, 0, 11.6 + math.sin(t) * 3.4) + n * .2 for t in np.linspace(0, TAU, 15)], .8, 6, M["fer_c"]), 26), tailler(poutre([p + (0, 0, 13.6), p + (0, 0, 17.5)], [2.2, 2.0], [.7, .7], "cuirb", tuple(n), 5, 8, 3), 3, .4)]
    for i, (th, l, m_, tr) in enumerate(((-2.35, 25, "fer_c", True), (-2.0, 31, "laiton", False), (-1.58, 34, "fer_c", True), (-1.18, 29, "rouil", False), (-.80, 24, "laiton", True))):
        d = e * math.cos(th) + A3(0, 0, 1) * math.sin(th)
        b = unit(A3(0, 0, -1) + e * .42 * math.cos(th) * 1.5 + n * .10)
        q = p + d * 8.8 + n * (1.0 * (i % 3) - .4)
        x = unit(np.cross(n, -b)) if i % 2 else unit(n * .85 + e * .5)
        x = unit(x - b * (x @ b))
        L += tourne(cle_(l, 1.15, m_, i, tr), q - b * l * .10, x, np.cross(-b, x), -b)
    o += tags(L, "pelvis")
    # Le registre
    a = -1.95
    n = unit(A3(math.sin(a), -math.cos(a), 0))
    e = np.cross(A3(0, 0, 1), n)
    p = sur(a, 82, 5.0)
    z = unit(A3(0, 0, 1) + e * .10)
    L = [net(poutre([p - z * 11.5, p + z * 11.5], [8.0, 8.0], [2.2, 2.2], "papier", tuple(n), 9, 12, 3), 20)]
    for s in (1, -1):
        L.append(tailler(poutre([p + n * s * 2.9 - z * 12.6, p + n * s * 2.9 + z * 12.6], [9.0, 9.0], [.62, .62], "rouge", tuple(n), 9, 12, 4, 20), 5, .3))
        for x in (1, -1):
            for y in (1, -1):
                q = p + n * s * 3.0 + e * x * 7.6 + z * y * 11.2
                L.append(net(poutre([q - z * 1.9, q + z * 1.9], [1.9, 1.9], [.85, .85], "laiton", tuple(n), 7, 8, 2), 20))
    L.append(tailler(poutre([p - e * 8.8 - z * 12.6, p - e * 8.8 + z * 12.6], [3.4, 3.4], [.9, .9], "rouge", tuple(-e), 4, 10, 4, 20), 4, .3))
    for y in (-7, 0, 7):
        L.append(net(poutre([p - e * 9.4 + z * (y - .7), p - e * 9.4 + z * (y + .7)], [3.7, 3.7], [.9, .9], "laiton", tuple(-e), 4, 10, 2), 20))
    L += cabochon(p + n * 3.7, 3.0, 3.4, "laiton", "laiton", tuple(n), .5, 14, .5)
    L.append(tag_noir(p + n * 4.4 + z * .5, .9, .9, n, z, e))
    L.append(net(poutre([p + n * 4.3, p + n * 4.3 - z * 2.0], [.35, .8], [.3, .3], "noir", tuple(n), 5, 8, 2), 20))
    L.append(ruban([p + z * 12.0 + e * 2, p - z * 13.0 + e * 2.5, p - z * 18.0 + e * 1.0], .9, "lis", None, tuple(e), "pelvis", 0, .25, .2, 8, dehors=tuple(p - n * 9)))
    L += chaine_([p + z * 11 + e * 6 + n, p + z * 16 + e * 3 + n * .5, sur(a + .10, 102, 4.0)], 1.35, "fer_c", .66, 5, 9)
    L += chaine_([p + z * 11 - e * 6 + n, p + z * 16 - e * 4 + n * .5, sur(a - .12, 102, 4.0)], 1.35, "fer_c", .66, 5, 9)
    o += tags(L, "pelvis")


def jupe_ceinture(k, tv, D):
    q, _ = tronc_(k, D, 106.0, 98.0, "cuirb", "cuirn", 5.0)
    return q


def tronc_(k, D, z1, z0, mat, trim, off):
    TH = np.linspace(-PI, PI, 60, endpoint=False)[None]
    Z = np.linspace(z1, z0, 5)[:, None]
    G = enroule(k.vt, D, (0, -1, 70), (0, -1, 170), TH, (Z - 70) / 100, off, 40, 2.4, True)
    return tag(coque(G, mat, trim, (0, -1, (z0 + z1) / 2), .9, .7, .2, .14, -.4, 60, 4, True, (1, 1, 0, 0), True, angle=26), "belly"), G


def cage(o, k, tv, D):
    """Potence de fer dans le dos, comme un reverbere ; la cage-lanterne y pend, porte ouverte, et les ames y restent."""
    L = []
    c = A3(17.0, 35.0, 129.0)                                                       # fond de la cage
    R, h = 11.0, 32.0
    crosse = [(2.0, 24.6, 96), (2.6, 24.6, 125), (3.2, 24.8, 150), (3.8, 26.0, 170), (5.6, 29.0, 185), (11.0, 33.0, 191.5), (16.2, 35.0, 188), (17.0, 35.0, 181.5), (13.8, 34.0, 179.0)]
    L.append(tailler(net(tube(spline(np.array(crosse, float), 40), np.interp(np.linspace(0, 1, 40), [0, .5, 1], [1.9, 1.6, .9]), 7, M["fer_n"]), 22), 3.0, .4))
    for i, (z, r) in enumerate(((103, 2.7), (128, 2.5), (152, 2.5), (170, 2.3))):
        L.append(net(tube([(2.4 + .02 * (z - 100), 24.6 + (.0 if z < 160 else 1.2), z - 1), (2.4 + .02 * (z - 100), 24.6 + (.0 if z < 160 else 1.2), z + 1)], [r, r], 9, M["fer_c"]), 24))
    v = np.linspace(0, 1, 16)                                                       # volute de ferronnerie
    L.append(net(tube(np.stack([5.0 + 9.5 * v, 26.0 + 8.0 * v, 164 + 17 * v ** 1.6 - 6 * np.sin(v * PI)], 1), np.interp(v, [0, .5, 1], [.7, .9, .4]), 6, M["fer_n"]), 26))
    for z, x in ((104, 15), (118, 16), (136, 17)):                                            # platine et brides
        L.append(tailler(poutre([(-x * .62, 23.4, z), (x * .72, 23.6, z)], [2.4, 2.4], [.7, .7], "fer_n", (0, 1, 0), 5, 8, 4, 20), 4, .5))
        for s in (-.5, .6):
            L.append(net(H.blob((x * s, 24.6, z), (1.0, .7, 1.0), "fer_c", sub=1), 18))
    for x, m_ in ((-7.4, 'cuirb'), (0.2, 'cuirn'), (7.8, 'cuirb')):                      # planches gainees de cuir contre le dos
        L.append(tailler(poutre([(x, 21.0, 95), (x, 21.6, 118), (x, 21.8, 141)], [3.5, 3.6, 3.4], [1.5, 1.5, 1.4], m_, (0, 1, 0), 4, 10, 8, 20), 4, .6))
    for x in (-11.0, 11.4):
        L.append(tailler(poutre([(x, 19.0, 93), (x, 20.4, 118), (x, 20.4, 144)], [1.3, 1.3, 1.2], [1.6, 1.6, 1.5], 'fer_n', (0, 1, 0), 3, 8, 6, 20), 4, .5))
    # La cage : fond, barreaux, toit de lanterne
    L += chaine_([(17.0, 35.0, 188.5), c + (0, 0, h + 17.0)], 1.7, "fer_c", .62, 5, 8)
    prof = [(.1, -5.5), (3.0, -4.6), (4.6, -2.6), (10.0, -1.6), (11.8, -.6), (12.2, .8), (11.2, 1.8), (9.8, 1.4), (.1, 1.2)]
    toit = [(12.6, h), (12.9, h + 1.4), (11.4, h + 3.0), (7.6, h + 7.4), (5.2, h + 9.0), (5.6, h + 10.4), (4.2, h + 11.4), (3.8, h + 14.0), (1.4, h + 15.8), (.1, h + 16.2)]
    for P, m_ in ((prof, "fer_n"), (toit, "fer_n")):
        q = tailler(net(lathe(P, 14, M[m_], "cage"), 20), 4.5, .4, 14)
        setV(q, getV(q) + c)
        L.append(q)
    L.append(net(lathe([(.1, h - .2), (12.0, h), (12.4, h + .4)], 14, M["doubl"], "plafond"), 20))
    setV(L[-1], getV(L[-1]) + c)
    for z, r, m_ in ((1.0, 12.3, "laiton"), (h - .2, 12.8, "laiton"), (h * .52, 11.6, "fer_c"), (h + 9.6, 5.8, "laiton")):
        L.append(net(tube([c + A3(math.cos(a) * r, math.sin(a) * r, z) for a in np.linspace(0, TAU, 25)], .55, 5, M[m_]), 26))
    porte = 3.35                                                                    # la porte, cote exterieur-arriere
    for i in range(12):
        a = i * TAU / 12 + .13
        if abs((a - porte + PI) % TAU - PI) < .42:
            continue
        L.append(net(tube([c + A3(math.cos(a) * r, math.sin(a) * r, z) for z, r in ((1.0, R), (h * .3, R + .55), (h * .7, R + .55), (h, R + .8))], [.72, .66, .66, .72], 6, M["fer_n"]), 26))
    b0 = c + A3(math.cos(porte - .45) * R, math.sin(porte - .45) * R, 0)            # battant grand ouvert, la cle dessus
    d = unit(A3(math.cos(porte - .45), math.sin(porte - .45), 0) * .8 + A3(-math.sin(porte), math.cos(porte), 0) * -.5)
    for x in (0, 3.0, 6.0, 9.0):
        L.append(net(tube([b0 + d * x + (0, 0, 2.5), b0 + d * x + (0, 0, h * .80)], [.62, .62], 6, M["fer_n"]), 26))
    for z in (2.6, h * .42, h * .80):
        L.append(net(poutre([b0 + (0, 0, z), b0 + d * 9.0 + (0, 0, z)], [.75, .75], [.6, .6], "fer_c", (0, 0, 1), 5, 8, 2), 20))
    nn = np.cross(d, (0, 0, 1))
    L += tourne(cle_(9.0, .62, "laiton", 3, True), b0 + d * 7.4 + nn * 5.0 + (0, 0, h * .42), (0, 0, 1), np.cross(-nn, (0, 0, 1)) * -1, nn)
    # Les ames : une flamme au milieu, quatre pensionnaires, trois qui prennent l'air
    L += brasier(c + (0, 0, 2.0), 17, 3.4, n=5, seed=8, dehors=((0, AME0), (.4, AME1), (1, AME2)), dedans=((0, AME1), (1, AME2)), coeur=3, seg=5, pts=9, lum=.30)
    f = A3(0, -1, 0)
    for P, r, fa, sd in (([(4.5, -5, 24), (5.5, -5.5, 18), (2, -6, 12), (4, -4, 7), (1, -3, 3)], 3.1, (.3, -1, 0), 0), ([(-5.0, 3.0, 26), (-6, 3, 20), (-3, 5, 14), (-6, 2, 8), (-3, 1, 3)], 2.9, (-.8, .6, 0), 1), ([(4.5, 5.5, 17), (6, 5, 12), (3, 6, 7), (4, 4, 3)], 2.6, (.6, .8, 0), 2), ([(-5.0, -4.6, 14), (-6, -5, 9), (-4, -4, 5), (-5, -2, 2)], 2.5, (-.6, -.8, 0), 3)):
        L += ame_(c + np.array(P, float), r, fa, .42, sd)
    for P, r, fa, sd in (([(31.5, 18, 172), (33, 21, 164), (28, 27, 157), (26, 32, 148), (20, 34, 140)], 3.2, (.2, -1, 0), 1), ([(-6.0, 34.0, 152), (-9, 33, 144), (-4, 34, 136), (2, 34, 131), (9, 35, 136)], 3.0, (-.2, 1, .1), 2)):
        L += ame_(np.array(P, float), r, fa, .42, sd)
    o += tags(L, "chest")
    # Bretelles de cuir et de fer
    for s in (1, -1):
        P = np.array([(s * 9.0, 21.5, 137), (s * 10.6, 17.5, 151), (s * 12.2, 3.0, 159.0), (s * 13.6, -10.0, 154.0), (s * 15.0, -18.6, 142), (s * 16.4, -19.4, 128), (s * 20.4, -12.0, 114), (s * 22.0, 4.0, 108), (s * 10.0, 21.0, 107)], float)
        P = repousse(k, P[None], np.array([[4.0, 6.6, 7.4, 7.8, 7.6, 6.4, 5.2, 4.6, 4.0]]), 3, 0)[0]
        o.append(ruban(P, 2.3, "cuirb", "cuirn", (1, 0, 0), "auto", 0, .8, .4, 46, dehors=(0, 0, 130)))
        o += tags(boucle4(P[4] + (0, -1.2, -3), (s * .2, -1, .1), (1, 0, 0), 3.0, 2.5, "laiton", .50), "chest")


if __name__ == "__main__":
    recule(1.16, 9)
    principal2(globals())
