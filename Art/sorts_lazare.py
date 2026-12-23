"""Les cinq icones de sorts de Lazare (256 x 256), dans la peinture de icones.py.

P Trois canons   0 Tir du canon   1 Barillet   2 Cercueil   3 Lune rouge
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_lazare:P 0 1 2 3'   puis   'sorts_lazare:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_lazare as Z_
from sorts_lot40 import *
from sorts_lot40 import H, M, PI, S, X, Y

SANG = (.95, .06, .14)
RG = [(0, (.026, .002, .005)), (.25, (.36, .012, .035)), (.55, (1.25, .080, .150)), (.82, (2.1, .72, .66)), (1, (2.9, 2.0, 1.8))]
OS = [(0, (.022, .017, .010)), (.25, (.22, .17, .110)), (.55, (.78, .66, .46)), (.82, (1.5, 1.35, 1.05)), (1, (2.5, 2.4, 2.1))]
LU = [(0, (.008, .007, .026)), (.25, (.110, .100, .26)), (.55, (.56, .53, .96)), (.82, (1.35, 1.3, 1.8)), (1, (2.6, 2.6, 2.9))]
G_, D_ = (1.9, .30, .32), (.62, .60, 1.35)
LUM = dict(cle=(1, .94, .88), kc=2.7, g=(1, .12, .14), kg=9, d=(.50, .50, .95), kd=8, amb=(.085, .078, .100))


def mat_():
    scene(Z_, SANG)
    gemme("sang_v", (.12, .000, .010), (.95, .030, .060), (1, .42, .32), 1.5, .06, .06, .6)
    mk("lune_a", (.560, .560, .680), .30, .85, lo=.45, hi=1.8, edge=1.8, scale=.06, ao=8, bump=.10, cavity=.9)


def p():
    """Trois canons : l'os, le sang, la lune, dresses comme trois tuyaux d'orgue qui fument chacun leur couleur."""
    mat_()
    o = []
    # os
    L = [Z_.tailler(net(Z_.tube([(0, 0, -60), (0, 0, -20), (0, 0, 4), (0, 0, 22), (0, 0, 30)], [9.0, 8.2, 8.6, 11.0, 12.5], 16, M["os"]), 26), 7, 1.4, 20)]
    for s in (1, -1):
        L.append(Z_.tailler(H.blob((s * 7.4, 0, 32), (8.6, 9.5, 8.4), "os", sub=4), 6, 1.6, 20))
    L.append(H.blob((0, -1, 36.5), (6.6, 6.6, 5.0), "os_n", sub=3))
    L += [Z_.bague_((0, 0, z), [(8, -2.4), (10.4, -2.0), (11.2, 0), (10.4, 2.0), (8, 2.4), (8, -2.4)], "laiton_v", 26, (0, 0, 1), 20) for z in (-12, -34)]
    L.append(tu([(-1.5, -8.6, 16), (.8, -8.4, 6), (-1.0, -8.5, -4), (.4, -8.5, -9)], [.2, .9, .7, .1], 6, "os_n"))
    pose(L, (0, 0, 0), (0, 0, 0), .92)
    o += pose(L, (-31, 4, -8))
    # sang
    L = [net(Z_.tube([(0, 0, -95), (0, 0, 10), (0, 0, 34)], [9.4, 9.4, 8.6], 28, M["sang_v"]), 40)]
    t = np.linspace(0, 1, 90)
    for s in (0, PI):
        L.append(tu(np.stack([np.cos(t * TAU_ * 2.8 + s) * 10.6, np.sin(t * TAU_ * 2.8 + s) * 10.6, -94 + 126 * t], 1), np.full(90, 2.0), 9, "fer_s"))
    L.append(Z_.bague_((0, 0, 32), [(7, -3), (12, -2.4), (14.5, 1.5), (12.5, 6), (8, 7), (7, -3)], "fer_s", 22, (0, 0, 1), 20))
    L.append(H.blob((0, -1, 38), (7.2, 7.2, 2.4), "sang_c", sub=3))
    for i in range(4):
        a = -PI / 2 + (i - 1.5) * .6
        e = A3(math.cos(a), math.sin(a), 0) * 12.8
        l = 7 + 6 * (i % 2)
        L.append(Z_.pointe([e + (0, 0, 35), e + (0, 0, 31 - l * .6), e + (0, 0, 31 - l)], 1.2, 2.0, "sang_v", 10, 10, None, [.8, .7, 1.5]))
    pose(L, (0, 0, 0), (0, 0, 0), .90)
    o += pose(L, (1, -10, -1))
    # lune
    L = [net(Z_.tube([(0, 0, -60), (0, 0, 20), (0, 0, 30)], [8.6, 8.0, 9.2], 12, M["lune_a"]), 14)]
    for i, w in enumerate((.35, .62, 1.0, .62, .35)):
        L += [net(q, 0) for q in Z_.cabochon((0, -8.0, 16 - 12.5 * i), 1.2 + w * 3.2, 4.4, "lune", "argent_v", (0, -1, 0), .8, 20, .5)]
    c = Z_.croissant3((0, 0, 0), 19, 8.0, "lune_a", None, 2.45, 3.2, "xz")
    c = c if isinstance(c, list) else [c]
    L += pose(c, (0, -2, 36), (0, 0, 0))
    L.append(H.blob((0, -2, 37), (6.0, 5, 6.0), "lune", sub=3))
    o += pose(L, (32, 4, -7), (0, 0, 0), .92)
    pose(o, (0, 0, 0), (-8, 0, 0))
    vue(56, 34, -7, 0, (0, 0, -4))
    lumiere(**LUM)
    point((1, -24, 24), SANG, 34, 5)
    im = photo(o)
    T = Toile()
    fond(T, (.008, .005, .010), (.034, .020, .034), (.32, .040, .060), (0, .15), 1.3, .85, 5, (90,))
    g = np.random.default_rng(3)
    for c, pal, sd in ((proj([(-31, 0, 26)])[0], OS, 3), (proj([(32, 0, 29)])[0], LU, 5), (proj([(1, -10, 35)])[0], RG, 8)):
        L = [([c + (g.normal() * .05, -.03), c + (g.normal() * .07, .16), c + (g.normal() * .12, .36), c + (g.normal() * .18, .72)], [.075, .085, .060, .004]) for _ in range(6)]
        feu(T, L, pal, sd, .09, 1.0, 2.2, .45, .6, .85)
        halo(T, c + (0, .05), .30, pal[2][1], .9, 1.7)
    sujet(T, im, G_, D_, 1.50, 1.0, 1.4)
    for c, pal in ((proj([(-31, 0, 28)])[0], OS), (proj([(32, 0, 29)])[0], LU), (proj([(1, -10, 35)])[0], RG)):
        halo(T, c, .12, pal[4][1], .8, 1.5)
        etincelles(T, 12, tuple(c), .7, pal, 4, 90, .5, .0060, .07, 2.3)
    fini(T, "p49_P")


def a0():
    """Tir du canon : le pistolet-harmonium crache, tous ses tuyaux sifflent."""
    mat_()
    o = Z_.harmonium()
    pose(o, (0, 0, -9))
    pose(o, (0, 0, 0), (0, 0, 64))                                                # canon vers la droite, un peu vers nous
    R = (-10, -19, 0)
    pose(o, (0, 0, 0), R, 1.30)
    d = A3(-14, -4, -10)
    pose(o, tuple(d))
    w = lambda q: (A3(*q) - (0, 0, 9)) @ rot(0, 0, 64).T @ (rot(*R).T * 1.30) + d
    vue(50, 36)
    lumiere(**LUM)
    b = proj([w((0, -46, 14))])[0]
    a = proj([w((0, -10, 13.6))])[0]
    t = [proj([w((0, 4.6 - 2.1 * i, 17.2 + h))])[0] for i, h in enumerate((10.5, 13.5, 11.5, 9.0, 7.0))]
    im = photo(o)
    T = Toile()
    u = (b - a) / np.linalg.norm(b - a)
    n_ = np.array((-u[1], u[0]))
    fond(T, (.008, .004, .008), (.034, .016, .028), (.42, .040, .060), tuple(b), 1.4, .85, 5, "rayons")
    g = np.random.default_rng(4)
    L = []
    for i, q in enumerate(t):                                                     # la musique : des filets qui montent en ondes
        s = 1 if i % 2 else -1
        L.append(([q, q + (-.06 + s * .07, .20), q + (-.16 - s * .08, .44), q + (-.30 + s * .05, .74)], [.018, .038, .030, .003]))
    feu(T, L, LU, 5, .05, 1.0, 2.6, .35, .4, .8)
    halo(T, b, .70, (1.5, .16, .20), 1.0, 1.7)
    L = [([b - u * .06, b + u * .5, b + u * 1.1, b + u * 1.9], [.11, .15, .10, .02])]
    for i in range(12):
        f = (i - 5.5) / 5.5 * 1.15
        v = u * math.cos(f) + n_ * math.sin(f)
        l = g.uniform(.35, .62) * (1.25 - .5 * abs(f))
        L.append(([b, b + v * l * .5, b + v * l], [.09, .075, .004]))
    feu(T, L, RG, 7, .06, 1.05, 2.6, .35, .8, .95)
    k, _, _ = trait([b, b + u * .9, b + u * 2.0], [.020, .034, .020], 10)
    T.ajoute(np.clip(k, 0, 1) * 1.8, (2.4, 1.8, 1.6))
    sujet(T, im, G_, D_, 1.55, 1.0, 1.45)
    for d_, r in ((.16, .24), (.46, .16)):
        anneau(T, b + u * d_, r, .024, (1, .50, .45), .34, 1.2, 4, .5, math.degrees(math.atan2(n_[1], n_[0])))
    halo(T, b + u * .05, .15, (3, 2.2, 2.0), 1.3, 1.5)
    etincelles(T, 44, tuple(b), 1.2, RG, 5, math.degrees(math.atan2(u[1], u[0])), .55, .0065, .09, 2.4)
    fini(T, "p49_0")


def goutte_(mat, r):
    """Goutte de sang."""
    t = np.linspace(0, 1, 26)
    P = [(max(.01, r * math.sin(q * PI) ** .9 * (1 - .52 * q)), r * (-1.0 + 3.0 * q ** 1.15)) for q in t]
    return net(lathe(P, 36, M[mat], "goutte"), 40)


def a1():
    """Barillet : l'os, la goutte et la lune tournent ; c'est au tour de la lune."""
    mat_()
    o = []
    # l'os : un femur en biais, petit
    L = [Z_.tailler(net(Z_.tube([(0, 0, -19), (0, 0, -12), (0, 0, 0), (0, 0, 12), (0, 0, 19)], [5.2, 3.6, 3.0, 3.6, 5.2], 14, M["os"]), 26), 4, .8, 20)]
    for z in (20, -20):
        for s in (1, -1):
            L.append(Z_.tailler(H.blob((s * 4.4, 0, z), (5.4, 5.6, 5.4), "os", sub=4), 4, 1.0, 20))
    pose(L, (0, 0, 0), (0, 52, 0))
    o += pose(L, (-31, 8, -22))
    # la goutte
    g_ = goutte_("sang_v", 12.5)
    o += pose([g_], (31, 8, -26), (0, 14, 0))
    # la lune : un grand croissant grave, et son visage de clou
    c = Z_.croissant3((0, 0, 0), 27, 14.5, "lune_a", "argent_v", 2.35, 5.0, "xz")
    c = c if isinstance(c, list) else [c]
    pose(c, (0, 0, 0), (0, -58, 0))
    c.append(H.blob((5, 0, 0), (7.5, 7.5, 7.5), "lune", sub=4))
    o += pose(c, (0, -12, 21))
    vue(56, 34)
    lumiere(**{**LUM, "kc": 3.0})
    point((5, -30, 21), (.80, .78, 1), 30, 5)
    im = photo(o)
    T = Toile()
    fond(T, (.006, .005, .014), (.026, .020, .044), (.26, .22, .46), (0, .30), 1.3, .8, 7)
    halo(T, (0, .36), .72, (.80, .76, 1.7), .9, 1.8)
    halo(T, (-.55, -.42), .38, (.75, .60, .38), .7, 1.8)
    halo(T, (.55, -.40), .38, (1.6, .10, .16), .8, 1.8)
    ce = (0, -.04)
    for a0, a1_, pal in ((212, 158, OS), (24, -26, RG), (-62, -122, LU)):                 # trois fleches de rotation
        fleche(T, ce, .84, a0, a1_, .13, pal, 1.05, 3, .11)
    sujet(T, im, G_, D_, 1.55, 1.0, 1.45)
    halo(T, (.09, .36), .17, (2.4, 2.4, 2.9), 1.1, 1.5)
    for i in range(8):
        d = rot2(i * 45 + 20)
        k, _, _ = trait([np.array((.09, .36)) + d * .13, np.array((.09, .36)) + d * (.36 if i % 2 else .27)], [.018, .001], 2)
        T.ajoute(np.clip(k, 0, 1) * 1.0, (1.8, 1.8, 2.6))
    etincelles(T, 34, (0, .35), 1.1, LU, 6, None, .5, .0060, .06, 2.3, .3)
    fini(T, "p49_1")


def a2():
    """Cercueil : le couvercle glisse, une lumiere rouge et deux doigts gris en sortent."""
    mat_()
    mk("bois_c", (.078, .038, .032), .42, .0, lo=.45, hi=2.1, edge=1.9, streak=(1, .15, 1), scale=.08, ao=9, bump=.35, cavity=.95)
    mk("velours_c", (.420, .018, .040), .80, .0, lo=.4, hi=2.0, edge=1.5, scale=.10, ao=8, bump=.30, bump_scale=1.4, cavity=.9)
    F_ = np.array([(-13, 52), (13, 52), (24.5, 23), (14.5, -56), (-14.5, -56), (-24.5, 23)], float)
    o = []

    def bord(P, r, mat, y=0.0):
        Q = [(*q, 0) for q in np.vstack([P, P[:1]])]
        for a, b in zip(Q, Q[1:]):
            o_ = tu([(a[0], y, a[1]), (b[0], y, b[1])], [r, r], 8, mat)
            yield o_
        for a in Q[:-1]:
            yield H.blob((a[0], y, a[1]), (r * 1.35,) * 3, "argent_v", sub=2)
    # la caisse : parois, fond capitonne
    n = len(F_)
    V = [(x * k, y, z * k) for k, y in ((1, 9), (1, -9), (.86, -9), (.84, 6)) for x, z in F_]
    F = [(i * n + a, i * n + (a + 1) % n, (i + 1) * n + (a + 1) % n, (i + 1) * n + a) for i in range(3) for a in range(n)] + [tuple(range(n))]
    q = mesh("caisse", np.array(V, float), F, M["bois_c"])
    Z_.bpy_normales(q)
    L = [net(q, 20)]
    L += list(bord(F_ * 1.005, 1.3, "argent_v", -9))
    f = relief(F_ * .85, 5.0, "velours_c", .5, .9, True, 6000, .5)
    L.append(place(f, (0, 5.5, 0)))
    for i, (x, z) in enumerate([(x + (4.4 if k % 2 else 0), 36 - 9.5 * k) for k in range(9) for x in (-13, -4.4, 4.4, 13)]):
        if abs(x) < np.interp(z, [-50, 23, 45], [10, 18.5, 10]):
            L.append(H.blob((x, .4, z), (1.0, .7, 1.0), "laiton_v", sub=2))
    L.append(H.blob((0, -2, 34), (10, 4.4, 6.4), "chemise" if "chemise" in M else "guetre" if "guetre" in M else "os", sub=4))       # oreiller
    o += L
    # le couvercle, pousse de cote
    C = [relief(F_ * 1.03, 5.0, "bois_c", .45, .8, faces=7000, base_=1.6)]
    C += [place(q, (0, 0, 0)) for q in bord(F_ * .72, .8, "argent_v", -6.0)]
    C.append(place(relief([(math.cos(a) * r, math.sin(a) * r) for a, r in ((i * PI / 8, 8.6 if i % 2 else 5.0) for i in range(16))], 1.6, "argent_v", .9, .5, faces=2500), (0, -7.0, 18)))
    C += [net(q, 20) for q in Z_.cabochon((0, -8.6, 18), 3.4, 3.4, "sang", "argent_v", (0, -1, 0), 1.0, 20, .6)]
    for z in (-8, -34):
        C.append(tu([(-7, -7.0, z + 1.5), (0, -8.2, z - 2.5), (7, -7.0, z + 1.5)], [1.0, 1.3, 1.0], 8, "argent_v"))
    pose(C, (0, 0, 0), (0, 17, 0))
    pose(C, (24, -17, -5), (0, 0, -20))
    o += C
    pose(o, (0, 0, 0), (-8, 19, 0), .98)
    pose(o, (-9, 0, 3))
    vue(58, 36)
    lumiere(**LUM)
    point((-14, -7, 6), SANG, 90, 6)
    im = photo(o)
    T = Toile()
    fond(T, (.007, .004, .009), (.028, .016, .030), (.44, .035, .060), (-.2, .05), 1.4, .8, 6)
    g = np.random.default_rng(6)
    L = [([(x, -.9), (x * 1.1, -.35), (x * 1.25 + .06, .3), (x * 1.5, 1.1)], [.10, .15, .11, .01]) for x in (-.62, -.28, .10, .46)]
    feu(T, L, RG, 5, .12, .85, 1.9, .5, .6, .8)
    sujet(T, im, G_, D_, 1.50, 1.0, 1.45)
    L = []
    for i in range(10):                                                          # la lumiere s'echappe par l'ouverture
        y = -.55 + .12 * i
        L.append(([(-.16 + .10 * y, y), (-.40 + .10 * y, y + .10), (-.70, y + .22 + g.uniform(0, .1)), (-1.05, y + .44)], [.018, .040, .026, .003]))
    feu(T, L, RG, 8, .06, 1.0, 2.4, .35, .5, .65)
    fumee(T, np.clip(1.15 - (Y + 1.0) * 2.1, 0, 1), (.030, .016, .030), (.36, .24, .32), 4, 2.0, op=.85)       # brume au sol
    etincelles(T, 40, (-.3, .1), 1.1, RG, 5, 110, .7, .0060, .07, 2.3)
    fini(T, "p49_2")


def a3():
    """Lune rouge : l'astre se fend au-dessus des tombes et ses eclats tombent."""
    mat_()
    lave("lune_r", (.300, .040, .048), (1.0, .020, .035), .060, .055, 9, .75, 0, 2.0, .9, .5)
    lave("lune_d", (.160, .026, .036), (1.0, .040, .040), .060, .13, 11, .75, 0, 4.0, .9, .5)
    g = np.random.default_rng(5)
    q = rock(12, (66, 66, 66), 40, 3, .98, 1.0, .012, .03, M["lune_r"])
    for _ in range(9):                                                            # crateres
        V = getV(q)
        d = unit(A3(g.uniform(-.8, .8), -1, g.uniform(-.8, .8)))
        r_ = g.uniform(5, 11)
        c = d * np.linalg.norm(V, axis=1).mean()
        e = np.linalg.norm(V - c, axis=1) / r_
        setV(q, V - d * (np.exp(-(e / .85) ** 4) * r_ * .26 - np.exp(-((e - 1.05) / .20) ** 2) * r_ * .12)[:, None])
    o = [place(q, (-4, 0, 17))]
    for i in range(20):                                                           # quartier arrache, en bas a droite
        a = math.radians(g.uniform(-85, 15))
        r = g.uniform(33, 60)
        s = g.uniform(3.5, 11) * (1.2 - .5 * (r - 33) / 27)
        o.append(place(rock(40 + i, (s * 1.5, s, s * 1.1), 13, 3, .45, .9, .03, .05, M["lune_d"]), (-4 + math.cos(a) * r, g.uniform(-14, 6), 17 + math.sin(a) * r), tuple(g.uniform(0, 360, 3))))
    vue(58, 36)
    lumiere(**{**LUM, "kc": 2.2})
    im = photo(o)
    T = Toile()
    c = proj([(-4, 0, 17)])[0]
    fond(T, (.010, .003, .007), (.046, .012, .022), (.75, .050, .060), tuple(c), 1.5, .85, 5, "spirale")
    rayons(T, c, (2.2, .30, .26), 1.6, 4, 7, 1.6)
    halo(T, c, .95, (1.5, .13, .15), 1.0, 1.9)
    L = []
    for i in range(12):                                                          # sillages des eclats
        a = math.radians(g.uniform(-88, 10))
        u = np.array((math.cos(a), math.sin(a)))
        r0, l = g.uniform(.55, .75), g.uniform(.35, .75)
        L.append(([c + u * r0, c + u * (r0 + l * .5), c + u * (r0 + l)], [.040, .032, .003]))
    feu(T, L, RG, 5, .05, 1.0, 2.4, .4, .5, .9)
    sujet(T, im, (2.4, .60, .45), (2.0, .35, .35), 1.45, .7, 1.45)
    anneau(T, c, .67, .026, (1, .20, .18), 1.0, .9, 3, .5)
    halo(T, c + np.array((.36, -.36)), .22, (2.8, 1.0, .75), 1.1, 1.5)
    # les tombes : une ligne d'horizon noire, des steles penchees, une silhouette qui tend le bras
    y0 = -.70 + .05 * np.sin(X * 3.1 + 1) + .02 * np.sin(X * 11)
    m = sstep(.012, -.012, Y - y0)
    for x, h, w, i in ((-.72, .30, .085, 9), (-.40, .20, .070, -7), (.30, .22, .075, 6), (.80, .34, .090, -11)):
        q = math.radians(i)
        u, v = (X - x) * math.cos(q) + (Y + .74) * math.sin(q), -(X - x) * math.sin(q) + (Y + .74) * math.cos(q)
        if i in (9, 6):
            m = np.maximum(m, sstep(.010, -.010, np.maximum(np.abs(u) - w * (.72 - .30 * v / h), v - h + np.abs(u) * .9)) * (v > -.1))
        else:
            m = np.maximum(m, sstep(.010, -.010, np.where(v < h - w, np.abs(u) - w, np.hypot(u, v - h + w) - w)) * (v > -.1))
    J = dict(hanche=(0, 0), cou=(-.02, .27), tete=(-.035, .385), genou_a=(.05, -.18), pied_a=(.08, -.40), orteil_a=(.12, -.41), genou_b=(-.05, -.18), pied_b=(-.09, -.40), orteil_b=(-.13, -.41), coude_a=(-.12, .36), main_a=(-.19, .50), coude_b=(.13, .13), main_b=(.10, -.03))
    f, P = figure(J, (-.08, -.46), .72, 1.15)
    b, _, _ = trait([P["hanche"] + (-.02, .04), P["hanche"] + (.06, -.12), P["hanche"] + (.15, -.24)], [.045, .050, .012], 10)    # basque du frac
    m = np.maximum(m, np.maximum(f, sstep(0, .2, b)))
    peint(T, m, (.012, .006, .010), (1.6, .25, .22), (1.9, .35, .30), .9)
    etincelles(T, 60, tuple(c), 1.5, RG, 5, -50, .8, .0062, .08, 2.4)
    fini(T, "p49_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 49)
