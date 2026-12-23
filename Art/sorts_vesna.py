"""Les cinq icones de sorts de Vesna (256 x 256), dans la peinture de icones.py.

P Deux coups   0 Percee   1 Croix d'aurore   2 Pas de cote   3 Fusillade
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_vesna:P 0 1 2 3'   puis   'sorts_vesna:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_vesna as V_
from sorts_lot40 import *
from sorts_lot40 import H, M, PI, S, X, Y

ROSE = (1.0, .50, .72)
AUR = [(0, (.028, .004, .016)), (.25, (.34, .050, .16)), (.55, (1.20, .38, .66)), (.82, (2.0, 1.15, 1.45)), (1, (2.8, 2.3, 2.5))]
GEL = [(0, (.004, .010, .030)), (.25, (.050, .110, .30)), (.55, (.36, .58, 1.10)), (.82, (1.1, 1.5, 2.1)), (1, (2.4, 2.7, 3.0))]
FEU_ = [(0, (.030, .008, .003)), (.25, (.44, .120, .030)), (.55, (1.45, .58, .20)), (.82, (2.2, 1.40, .75)), (1, (3.0, 2.6, 2.0))]
VERT = [(0, (.002, .016, .016)), (.25, (.012, .16, .13)), (.55, (.12, .72, .52)), (.82, (.70, 1.55, 1.25)), (1, (2.0, 2.6, 2.4))]
G_, D_ = (1.9, .75, 1.15), (.60, .85, 1.75)
LUM = dict(cle=(1, .95, .94), kc=2.7, g=(1, .42, .60), kg=9, d=(.45, .62, 1), kd=8, amb=(.085, .085, .115))


def mat_():
    scene(V_, ROSE)
    mk("laiton_b", (.480, .290, .110), .24, .95, lo=.45, hi=1.9, edge=2.0, scale=.05, ao=6, bump=.08, cavity=.9)
    gemme("glacon", (.020, .060, .22), (.26, .46, 1.0), (.88, .95, 1), 1.2, .07, .06, .8)
    gemme("braise_v", (.30, .040, .030), (1.0, .34, .16), (1, .84, .62), 1.8, .07, .10, .8)
    mk("neige", (.560, .620, .760), .85, .0, lo=.6, hi=1.5, edge=.8, scale=.12, ao=8, bump=.35, bump_scale=.7, cavity=.8, genre=None)


def arme(chaud):
    """Le vrai pistolet, couche sur le cote : canon vers +X."""
    o = V_.pistolet(chaud)
    pose(o, (0, 0, -9))
    pose(o, (0, 0, 0), (0, 0, 90))
    return o


def balle(mat, s=1.0):
    """Une balle d'argent : ogive de cristal, bague gravee, culot."""
    o = [lathe([(.01, -20), (8.0, -20), (8.6, -19), (8.6, -17.6), (7.4, -16.8), (7.4, -15.6), (8.3, -14.8), (8.3, 5), (7.9, 6)], 30, M["laiton_b"], "culot"),
         lathe([(8.6, 1.5), (9.2, 2.4), (9.2, 4.6), (8.6, 5.5)], 30, M["argent_m"], "bague"),
         lathe([(7.7, 5.6), (7.6, 12), (6.7, 19), (4.9, 25.5), (2.4, 30), (.01, 31.6)], 26, M[mat], "ogive")]
    for i in range(7):                                                             # griffes d'argent sur l'ogive
        a = i * TAU_ / 7
        o.append(tu([(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((8.5, 5), (8.3, 11), (7.3, 18), (6.0, 23))], [.9, .75, .5, .1], 6, "argent_m"))
    for i in range(12):
        a = i * TAU_ / 12
        o.append(H.blob((math.cos(a) * 8.35, math.sin(a) * 8.35, -5.5 + 3.0 * (i % 2)), (.8, .8, .8), "argent_m", sub=1))
    for q in o:
        net(q, 30)
        setV(q, getV(q) * s)
    return o


def p():
    """Deux coups : deux balles soeurs, l'une gele, l'autre brule."""
    mat_()
    a, b = balle("glacon", 1.12), balle("braise_v", 1.12)
    pose(a, (0, 0, 0), (18, 50, 0))
    pose(a, (-5, 4, 21))
    pose(b, (0, 0, 0), (18, 50, 0))
    pose(b, (16, -10, -17))
    vue(54, 34)
    lumiere(**LUM)
    im, ib = photo(a), photo(b)
    T = Toile()
    fond(T, (.007, .006, .015), (.030, .024, .046), (.44, .14, .28), (0, 0), 1.4, .8, 6, (40,))
    u = np.array((math.sin(math.radians(50)), math.cos(math.radians(50))))
    n_ = np.array((-u[1], u[0]))
    g = np.random.default_rng(4)
    for c, pal, sd in ((np.array((-.10, .39)), GEL, 3), (np.array((.30, -.32)), FEU_, 6)):
        L = []
        for i in range(9):
            q = c - u * .1 + n_ * (i - 4) * .042
            l = g.uniform(.75, 1.5) * (1.25 - .08 * abs(i - 4))
            L.append(([q, q - u * l * .35, q - u * l * .7 + n_ * g.normal() * .03, q - u * l + n_ * g.normal() * .05], [.055, .060, .034, .003]))
        feu(T, L, pal, sd, .05, 1.0, 2.4, .5, .5, .9)
        halo(T, c + u * .30, .34, pal[2][1], .8, 1.7)
    sujet(T, im, G_, D_, 1.45, 1.0, 1.35)
    sujet(T, ib, G_, D_, 1.45, 1.0, 1.35)
    for c, pal in ((np.array((-.10, .39)), GEL), (np.array((.30, -.32)), FEU_)):       # onde de choc au nez
        k, _, _ = trait([c + u * .44 + n_ * .28 - u * .26, c + u * .62, c + u * .44 - n_ * .28 - u * .26], [.004, .022, .004], 16)
        T.ajoute(np.clip(k, 0, 1) ** .8 * 1.0, pal[3][1])
        halo(T, c + u * .56, .10, pal[4][1], .8, 1.5)
    etincelles(T, 26, (-.2, .3), 1.0, GEL, 5, 220, .5, .0058, .07, 2.2)
    etincelles(T, 26, (.2, -.4), 1.0, FEU_, 6, 220, .5, .0058, .07, 2.2)
    fini(T, "p47_P")


def a0():
    """Percee : le pistolet de givre tire un rayon droit, qui troue tout."""
    mat_()
    o = arme(False)
    pose(o, (0, 0, 0), (-14, -33, -16), 1.22)
    pose(o, (-36, -8, -30))
    vue(54, 34)
    lumiere(**LUM)
    a = proj([A3(-36, -8, -30) + (A3(26, 0, 8) * 1.22) @ rot(-14, -33, -16).T])[0]
    b = proj([A3(-36, -8, -30) + (A3(52, 0, 8) * 1.22) @ rot(-14, -33, -16).T])[0]
    im = photo(o)
    T = Toile()
    u = (b - a) / np.linalg.norm(b - a)
    n_ = np.array((-u[1], u[0]))
    fond(T, (.005, .007, .018), (.022, .028, .056), (.34, .16, .34), tuple(b), 1.2, .8, 6, (math.degrees(math.atan2(u[1], u[0])),))
    e = b + u * 2.2
    for w, c, k in ((.26, (.95, .28, .62), .30), (.14, (.45, .75, 1.7), .75), (.070, (.9, 1.4, 2.3), 1.1), (.028, (2.6, 2.8, 3), 1.5)):
        q, t, _ = trait([b - u * .06, (b + e) / 2, e], [w * .8, w, w * 1.1], 12)
        T.ajoute(np.clip(q, 0, 1) ** 1.2 * k, c)
    for i, (d, r) in enumerate(((.20, .22), (.46, .28), (.78, .34))):                # les plaques traversees
        c = b + u * d
        inc = math.degrees(math.atan2(n_[1], n_[0]))
        anneau(T, c, r, .042, (.62, .72, 1.0) if i % 2 else ROSE, .32, 1.8, 3 + i, .5, inc)
        g = np.random.default_rng(i)
        for s in range(11):
            f = g.uniform(0, TAU_)
            v = n_ * math.cos(f) * r + u * (math.sin(f) * r * .32 + g.uniform(.02, .14))
            k, _, _ = trait([c + v * .8, c + v * 1.3 + u * .04], [.018, .002], 2)
            T.ajoute(np.clip(k, 0, 1) * 1.1, (1.2, 1.3, 2.0))
    halo(T, b, .30, (1.7, .8, 1.5), 1.0, 1.6)
    sujet(T, im, G_, D_, 1.45, 1.0, 1.4)
    for i in range(6):
        f = i * TAU_ / 6 + .4
        v = np.array((math.cos(f), math.sin(f)))
        k, _, _ = trait([b, b + v * .24], [.030, .001], 2)
        T.ajoute(np.clip(k, 0, 1) ** .8 * 1.2, (2.0, 1.4, 2.0))
    halo(T, b, .11, (3, 2.6, 3), 1.3, 1.5)
    etincelles(T, 40, tuple(b), 1.2, GEL, 5, math.degrees(math.atan2(u[1], u[0])), .35, .0058, .09, 2.3)
    fini(T, "p47_0")


def a1():
    """Croix d'aurore : quatre lames d'aurore s'ouvrent en croix dans la nuit."""
    mat_()
    g = np.random.default_rng(6)
    o = []
    for i in range(4):
        a = i * 90 + 14
        for j_, (l, w, d) in enumerate(((44, 8.2, 0), (27, 5.6, 21), (25, 5.0, -23))):
            q = [cristal((0, 0, 0), w * .62, l, (0, 0, 0), 6, "glacon" if j_ else ("glacon", "braise_v")[i % 2])]
            pose(q, (0, 0, 7))
            pose(q, (0, 0, 0), (10, a + d, 0))
            o += q
    o.append(H.blob((0, -4, 0), (8.5, 8.5, 8.5), "eclat", sub=3))
    vue(56, 34)
    lumiere(**LUM)
    point((0, -16, 0), ROSE, 60, 6)
    im = photo(o)
    T = Toile()
    fond(T, (.003, .008, .016), (.012, .040, .046), (.10, .32, .26), (0, 0), 1.3, .9, 9)
    r_, a_ = np.hypot(X, Y), np.arctan2(Y, X)
    for i in range(4):                                                            # rideaux d'aurore le long des bras
        d = math.radians(76 - i * 90)
        u = np.array((math.cos(d), math.sin(d)))
        n_ = np.array((-u[1], u[0]))
        L = []
        for k in range(7):
            s = (k - 3) / 3
            l = 1.45 * (1 - .22 * abs(s))
            L.append(([u * .02 + n_ * s * .05, u * l * .35 + n_ * (s * .16 + g.normal() * .02), u * l * .7 + n_ * (s * .20 + g.normal() * .04), u * l + n_ * s * .13], [.05, .085, .060, .004]))
        feu(T, L, AUR if i % 2 == 0 else VERT, 4 + i, .06, 1.0, 2.2, .45, .5, .85)
    halo(T, (0, 0), .55, (1.4, .60, .95), .8, 1.7)
    sujet(T, im, G_, (.5, 1.5, 1.2), 1.40, .7, 1.35)
    for R, w, c in ((.50, .030, ROSE), (.80, .016, (.4, 1.0, .8))):
        anneau(T, (0, 0), R, w, c, 1.0, 1.0, 3, .5)
    halo(T, (0, 0), .20, (3, 2.2, 2.7), 1.3, 1.5)
    etincelles(T, 54, (0, 0), 1.25, AUR, 5, None, .5, .0060, .08, 2.3, .25)
    fini(T, "p47_1")


def a2():
    """Pas de cote : une botte chasse dans la neige, la trainee rose derriere elle."""
    mat_()
    mk("leather", (.130, .062, .052), .46, lo=.32, hi=2.2, edge=1.8, scale=.05, bump=.35, bump_scale=.8, cavity=.95)
    mk("fourr", (.560, .500, .460), .95, lo=.45, hi=1.7, bump=1.0, bump_scale=1.6)
    mk("cousu", (.560, .310, .300), .3, .9)
    b = I.botte(1, 3)
    b = b if isinstance(b, list) else [b]
    pose(b, (0, 6, -26))
    pose(b, (0, 0, 0), (0, 0, 68))
    pose(b, (0, 0, 0), (0, 17, 0), 1.24)
    pose(b, (17, 0, 5))
    n = [terrain(lambda x, y: -31 + 2.4 * np.sin(x * .07 + 1) * np.cos(y * .05) + 5.0 * np.exp(-((x - 44) / 9) ** 2 - ((y + 2) / 16) ** 2), -130, 130, -70, 150, 120, 150, "neige")]
    vue(54, 36, 8, 0, (0, 0, 2))
    lumiere(**LUM)
    im, ne = photo(b), photo(n)
    T = Toile()
    fond(T, (.006, .009, .020), (.028, .036, .064), (.42, .20, .34), (-.1, .25), 1.3, .9, 5, (6,))
    sujet(T, ne, None, None, 1.2, .2, 1.2)
    L = []
    g = np.random.default_rng(3)
    for i in range(12):                                                           # la trainee qui balaie depuis la gauche
        y = -.48 + .098 * i
        L.append(([(.34, y * .85 - .04), (-.10, y + .05), (-.62, y * 1.05 + .02), (-1.25 + g.uniform(-.1, .3), y * 1.1 - .12)], [.055, .060, .034, .003]))
    feu(T, L, AUR, 5, .05, 1.0, 2.2, .50, .5, .85)
    for k, dx in ((.30, -.62), (.52, -.33)):                                         # deux echos de la botte
        e = transforme(im, 1.0, dx, 0)
        a = e.a * k
        T.couvre(np.broadcast_to(np.array((.70, .22, .42), np.float32), (S, S, 3)) * (.35 + e.C.mean(2)[..., None] * 1.5), a)
        T.ajoute(np.clip(e.a - decale(I.flou(e.a, 1), 0, 4), 0, 1) * k * 1.6, (1.7, .9, 1.25))
    sujet(T, im, G_, D_, 1.55, 1.0, 1.35)
    G2 = []
    for i in range(15):                                                           # la neige gicle devant
        a = math.radians(g.uniform(8, 100))
        q = np.array((.34 + g.uniform(-.25, .42), -.50))
        l = g.uniform(.18, .50)
        v = np.array((math.cos(a), math.sin(a)))
        G2.append(([q, q + v * l * .5, q + v * l + (0, -.05)], [.055, .042, .004]))
    feu(T, G2, GEL, 6, .06, 1.0, 3.0, .35, .25, .95)
    etincelles(T, 46, (.35, -.45), 1.0, GEL, 7, 55, .6, .0070, .04, 2.4)
    fini(T, "p47_2")


def a3():
    """Fusillade : elle avance les bras ouverts sous l'aurore, une gueule de givre, une gueule de feu."""
    mat_()
    g = np.random.default_rng(8)
    D = []
    for i in range(13):                                                            # douilles qui volent, plus pres de nous
        q = balle("glacon" if i % 2 else "braise_v", .30 + .16 * g.random())[:2]
        pose(q, (0, 0, 0), tuple(g.uniform(0, 360, 3)))
        x = g.choice((-1, 1)) * g.uniform(10, 44)
        pose(q, (x, g.uniform(-22, 0), g.uniform(-44, 14)))
        D += q
    sol_ = terrain(lambda x, y: -41 + 1.8 * np.sin(x * .07 + 1) * np.cos(y * .05), -150, 150, -60, 170, 90, 120, "neige")
    vue(50, 36, 4)
    lumiere(**LUM)
    im, ne = photo(D), photo([sol_])
    T = Toile()
    fond(T, (.004, .008, .018), (.020, .030, .050), (.40, .14, .26), (0, .25), 1.4, .8, 6)
    for x0, dx, w, pal, sd in ((-.75, .10, .13, VERT, 3), (-.30, -.06, .16, AUR, 5), (.22, .08, .17, AUR, 7), (.70, -.10, .13, VERT, 9)):    # rideaux d'aurore
        L = []
        for k in range(8):
            x = x0 + (k - 3.5) * .062
            h = .62 + .28 * g.random()
            L.append(([(x + dx, -.35), (x + dx * .4 + g.normal() * .02, .05), (x, .45), (x - dx * .4, .45 + h * .6)], [.030, .060, .055, .003]))
        feu(T, L, pal, sd, .04, .85, 2.0, .3, .35, .75)
    halo(T, (0, .12), .62, (1.7, .75, 1.15), 1.0, 1.9)
    sujet(T, ne, None, None, 1.1, .0, 1.2)
    c, s = np.array((0., -.17)), 1.92                                              # Vesna, peinte piece par piece
    f = lambda *q: [c + np.array(k) * s for k in q]
    v_ = np.clip(.62 + bruit(X * 5, Y * 5, 3, 4) * .9 + .30 * (Y - X) * .5, .25, 1.5)

    tout = np.zeros((S, S), np.float32)

    def piece(L, coul, bas=None, g=.8, d=.8):                                      # en contre-jour : couleurs sourdes, liseres internes a peine poses
        nonlocal tout
        m = np.zeros((S, S), np.float32)
        for P, w in L:
            m = np.maximum(m, sstep(0, .22, trait(f(*P), [q * s for q in w], 16)[0]))
        m = np.clip(m, 0, 1).astype(np.float32)
        T.assombrit(flou(m, 4) * .50 * (1 - m))
        tout = np.maximum(tout, m)
        k = np.asarray(coul, np.float32) * v_[..., None] * .40
        if bas is not None:
            h = sstep(-.45, -1.0, Y + .10 * np.sin(X * 19) + bruit(X * 7, Y * 2, 3, 5) * .35)[..., None]
            k = k * (1 - h) + np.asarray(bas, np.float32) * v_[..., None] * h * .55
        T.couvre(k.astype(np.float32), m)
        b = I.flou(m, 1)
        T.ajoute(np.clip(m - decale(b, -3, 3), 0, 1) * g * .10, (.75, 1.15, 2.1))
        T.ajoute(np.clip(m - decale(b, -3, -3), 0, 1) * d * .10, (2.2, 1.15, .75))
    ard, ros, cuir = (.050, .062, .098), (.62, .130, .27), (.075, .040, .034)
    piece([(((.03, -.04), (.075, -.25), (.07, -.50)), (.050, .044, .034)), (((-.03, -.04), (-.075, -.25), (-.08, -.50)), (.050, .044, .034))], (.030, .024, .030))         # jambes
    piece([(((-.055, .02), (-.135, -.20), (-.235, -.46)), (.050, .072, .098)), (((.055, .02), (.135, -.20), (.245, -.46)), (.050, .072, .098)), (((.10, -.03), (.28, -.10), (.44, -.05)), (.018, .040, .003))], ard, ros)       # basques
    piece([(((.095, .225), (.190, .235), (.280, .315)), (.044, .036, .028)), (((-.095, .225), (-.190, .195), (-.285, .242)), (.044, .036, .028))], ard)       # bras
    piece([(((0, .265), (0, .12), (0, -.03)), (.098, .074, .084))], ard)            # buste
    piece([(((.030, .245), (.040, .14), (.022, .05)), (.030, .034, .006))], ros, g=.3, d=.3)     # revers
    piece([(((.222, .262), (.262, .298)), (.036, .036)), (((-.225, .213), (-.262, .230)), (.036, .036))], ros)       # parements
    piece([(((.290, .325), (.312, .336)), (.024, .022)), (((-.292, .245), (-.316, .252)), (.024, .022))], cuir)       # gants
    piece([(((.300, .330), (.38, .352), (.480, .379)), (.017, .020, .011)), (((.305, .335), (.322, .280)), (.013, .014)), (((-.300, .250), (-.39, .257), (-.502, .265)), (.017, .020, .011)), (((-.312, .252), (-.322, .198)), (.013, .014))], (.42, .43, .52), g=1.2, d=1.2)
    piece([(((-.084, .032), (0, .012), (.086, .034)), (.013,) * 3), (((-.092, .225), (0, .125), (.080, .045)), (.011,) * 3)], cuir, g=.5, d=.5)       # ceinture, baudrier
    piece([(((-.012, .014), (.012, .014)), (.016, .016))], (.55, .55, .62))
    piece([(((-.088, .365), (-.066, .30), (-.040, .255)), (.008, .034, .030)), (((.088, .365), (.066, .30), (.040, .255)), (.008, .034, .030))], ros)       # grand col
    piece([(((-.034, .300), (.004, .284), (.040, .300)), (.020, .026, .020)), (((.010, .285), (.026, .235), (.020, .175)), (.018, .022, .010))], (.40, .36, .38), g=.4, d=.4)       # foulard
    P_ = []
    for k in range(17):                                                            # l'epaulette de fourrure
        a = math.radians(-75 + 13 * k)
        q = np.array((.118, .258)) + np.array((math.cos(a), math.sin(a))) * .020
        P_.append(((q, q + np.array((math.cos(a), math.sin(a) - .35)) * (.075 + .014 * (k % 2))), (.026, .003)))
    piece(P_ + [(((.095, .265), (.140, .255)), (.038, .034))], (.66, .60, .64))
    piece([(((.002, .345), (.002, .395), (.002, .445)), (.030, .045, .040))], (.50, .27, .22), g=.6, d=.6)       # visage, dans l ombre
    piece([(((-.030, .403), (.002, .407), (.034, .403)), (.006, .012, .006)), (((.004, .40), (.008, .378)), (.004, .008))], (.20, .09, .09), g=0, d=0)       # orbites, nez
    piece([(((-.044, .395), (-.040, .450), (.010, .478), (.054, .440), (.060, .375), (.046, .325)), (.010, .022, .030, .026, .018, .003)), (((-.030, .465), (.012, .452), (.040, .415)), (.020, .024, .004))], (.50, .37, .20))      # cheveux
    piece([(((-.008, .366), (.012, .366)), (.0045, .0045))], (.30, .07, .08), g=0, d=0)
    b = I.flou(tout, 1)                                                            # un seul lisere, sur le contour : givre a gauche, feu a droite
    T.ajoute(np.clip(tout - decale(b, -3, 3), 0, 1) * 1.1, (.75, 1.2, 2.2))
    T.ajoute(np.clip(tout - decale(b, -3, -3), 0, 1) * 1.1, (2.3, 1.2, .70))
    gueules = ((f((.486, .378))[0], np.array((.965, .255)), FEU_, 1), (f((-.508, .265))[0], np.array((-.998, .06)), GEL, 2))
    for q, u, pal, sd in gueules:
        L = []
        for k in range(9):
            a = math.atan2(u[1], u[0]) + (k - 4) * .42
            v = np.array((math.cos(a), math.sin(a)))
            l = (.42 - .055 * abs(k - 4)) * g.uniform(.8, 1.15)
            L.append(([q, q + v * l * .5, q + v * l], [.060, .055, .003]))
        feu(T, L, pal, 4 + sd, .05, 1.0, 2.8, .5, .8, .95)
        for k in range(8):                                                         # la rafale
            a = math.atan2(u[1], u[0]) + g.uniform(-.55, .55)
            v = np.array((math.cos(a), math.sin(a)))
            r0 = g.uniform(.15, .55)
            z, _, _ = trait([q - v * .02 + v * r0, q + v * (r0 + .30)], [.004, .017], 3)
            T.ajoute(np.clip(z, 0, 1) ** .8 * 1.3, pal[3][1])
        halo(T, q, .34, pal[2][1], .9, 1.6)
        halo(T, q, .10, (3, 2.8, 2.8), 1.4, 1.5)
        etincelles(T, 30, tuple(q), .9, pal, 7 + sd, math.degrees(math.atan2(u[1], u[0])), .8, .0062, .10, 2.4)
    sujet(T, im, G_, D_, 1.5, .8, 1.35)
    fini(T, "p47_3")

SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 47)
