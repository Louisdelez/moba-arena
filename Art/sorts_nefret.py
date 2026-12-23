"""Les cinq icones de sorts de Nefret (256 x 256), dans la peinture de icones.py.

P Ecrit dans le sable   0 Rafale de tessons   1 Hieroglyphe   2 Dunes minees   3 Muraille du delta
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_nefret:P 0 1 2 3'   puis   'sorts_nefret:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_nefret as N_
from sorts_lot40 import *
from sorts_lot40 import H, M, PI, S, X, Y

TURQ = (.10, .85, .80)
EAU = [(0, (.002, .020, .024)), (.25, (.010, .19, .20)), (.55, (.06, .85, .80)), (.82, (.55, 1.9, 1.7)), (1, (1.9, 2.8, 2.6))]
OCRE = [(0, (.020, .009, .003)), (.25, (.22, .100, .030)), (.55, (.72, .40, .13)), (.82, (1.35, .92, .42)), (1, (2.2, 1.8, 1.1))]
G_, D_ = (1.6, .95, .40), (.25, 1.5, 1.4)
LUM = dict(cle=(1, .90, .74), kc=2.7, g=(1, .62, .26), kg=8, d=(.10, .85, .80), kd=7, amb=(.090, .085, .100))


def mat_():
    scene(N_, TURQ)
    roche("gres", (.300, .185, .090))
    roche("gres_s", (.150, .090, .048))
    mk("sable_i", (.430, .260, .105), .92, lo=.55, hi=1.6, edge=.7, scale=.10, ao=8, bump=.35, bump_scale=.5, cavity=.8, genre=None)
    mk("sable_n", (.165, .105, .075), .92, lo=.50, hi=1.8, edge=.9, scale=.10, ao=8, bump=.35, bump_scale=.5, cavity=.9, genre=None)
    mk("tesson", (.020, .340, .330), .22, .06, lo=.45, hi=1.9, edge=2.0, scale=.06, ao=8, bump=.10, cavity=.9)
    mk("terre_c", (.420, .185, .085), .80, .0, lo=.5, hi=1.7, edge=1.4, scale=.05, ao=8, bump=.30, cavity=.9)


def signe_(i, s, ep, mat, pas=None):
    return forme(lambda u, w: N_.signe(i, u, w), s, ep, mat, pas or s * .035, 5000)


def p():
    """Ecrit dans le sable : une file de pas qui luisent au pied d'un mur grave."""
    mat_()
    P = [(-21, -30, 10), (6, -4, -9), (-9, 27, 9), (12, 66, -8), (2, 112, 8), (18, 165, -6), (10, 225, 6)]

    def h(x, y):
        z = 1.3 * np.sin(y * .17 + x * .10 + 1.4 * np.sin(x * .06)) + 4.0 * np.exp(-((x - 34) / 9.0) ** 2)
        for px, py, _ in P:
            q = ((x - px) / 8.6) ** 2 + ((y - py) / 15.5) ** 2
            z = z - 4.6 * np.exp(-q ** 2.0) + 2.0 * np.exp(-((np.sqrt(q) - 1.28) / .25) ** 2)
        return z - 30
    o = [terrain(h, -130, 60, -90, 420, 300, 190, "sable_n")]
    r = np.random.default_rng(3)
    for k in range(8):                                                             # le mur, a droite, en fuite
        for e in range(3):
            y = -92 + 66 * k + (33 if e % 2 else 0)
            o.append(bloc((56 + r.uniform(-1, 1), y, -14 + 35 * e), (34, 65, 34.4), "gres", k * 5 + e))
    for k, (i, y, z, s) in enumerate(((0, -28, 10, 19), (3, 26, 8, 19), (7, 82, 10, 19), (1, 140, 10, 19), (6, 200, 10, 19), (4, -2, 47, 12), (8, 54, 47, 12), (2, 110, 47, 12), (9, 170, 47, 12))):
        g = signe_(i, s, 2.2, "lueur_c" if k < 5 else "lueur_t", s * .045)
        o.append(place(place(g, (0, 0, 0), (0, 0, 90)), (38.6, y, z)))
    for px, py, a in P:                                                            # le creux du pas : l'encre
        o.append(place(H.blob((0, 0, 0), (5.6, 12.5, .8), "lueur_t", sub=3), (px, py, -33.6), (0, 0, a)))
        for t in range(4):
            o.append(H.blob((px - 4.2 + 2.8 * t, py + 17.0 - .6 * abs(t - 1), -31.4), (1.25, 1.9, .7), "lueur_t", sub=2))
    vue(42, 56, 20, -5, (-2, -10, -4))
    lumiere(**{**LUM, "kc": 1.5, "kd": 2.0, "g": (.9, .45, .55), "kg": 6})
    for px, py, _ in P[:5]:
        point((px, py, -23), TURQ, 34, 3)
    for y in (-28, 26, 82, 140):
        point((25, y, 8), TURQ, 80, 5)
    im = photo(o)
    T = Toile()
    fond(T, (.010, .010, .024), (.040, .032, .062), (.75, .34, .16), (-.35, .52), 1.5, .7, 4, (12,))
    halo(T, (-.32, .46), .50, (1.6, .75, .32), 1.0, 1.7)
    sujet(T, im, None, D_, 1.25, .4, 1.4)
    L = []
    for (px, py, _), l in zip(P[:5], (.80, .60, .42, .30, .2)):                      # le sable s'envole derriere le coureur
        c = proj([(px, py - 6, -30)])[0]
        for d in (-.10, .02, .12):
            L.append(([c + (d * .5, 0), c + (d - .05, l * .22), c + (d - .20, l * .50), c + (d - .48, l * .62)], [.012, .035 * l / .5, .022 * l / .5, .003]))
    feu(T, L[::3], EAU, 5, .05, .7, 2.4, .5, .30, .35)
    etincelles(T, 40, (-.2, -.3), 1.3, EAU, 6, 118, .4, .0055, .09, 2.2)
    fini(T, "p40_P")


def tesson_(s, seed, num, mat="tesson"):
    """Un tesson de poterie : eclat bombe, tranche de terre cuite, bande d'email, un signe."""
    g = np.random.default_rng(seed)
    a = np.array([0, 58, 124, 180, 240, 306]) + g.uniform(-9, 9, 6)
    R = np.array([1.62, .92, .84, 1.10, .84, .90]) * g.uniform(.94, 1.06, 6)
    P = np.stack([np.cos(np.radians(a)) * R, np.sin(np.radians(a)) * R], 1) * s
    o = [relief(P, s * .16, "terre_c", 1.2, s * .035, faces=2600, base_=s * .06)]
    o.append(place(relief(P * .84, s * .10, mat, .9, s * .035, faces=2600, base_=s * .02), (0, -s * .15, 0)))
    q = signe_(num, s * .50, s * .05, "lueur_c", s * .024)
    o.append(place(q, (0, -s * .27, 0)))
    return o


def a0():
    """Rafale de tessons : cinq tessons partent en file, le sable derriere eux."""
    mat_()
    o = []
    C = [A3(27, -20, 25), A3(12, -8, 1), A3(-9, 4, -10), A3(-31, 14, -16), A3(-52, 26, -27)]
    C = [A3(29, -22, 22), A3(3, -6, 21), A3(8, -2, -11), A3(-22, 8, -2), A3(-27, 14, -35)]
    for i, (c, s) in enumerate(zip(C, (18.5, 13.5, 14.5, 12.5, 12.5))):
        t = tesson_(s, 11 + i, (4, 1, 3, 8, 5)[i])
        pose(t, (0, 0, 0), ((14, -26, 22, -18, 30)[i], -40 + (0, 7, -8, 6, -5)[i], (-12, 24, -28, 16, -20)[i]))
        pose(t, tuple(c))
        o += t
    vue(54, 38, 4, 0, (2, 0, 0))
    lumiere(**LUM)
    im = photo(o)
    T = Toile()
    fond(T, (.006, .010, .014), (.030, .030, .034), (.34, .20, .08), (.2, .1), 1.4, .9, 6, (40,))
    p_ = [proj([c])[0] for c in C]
    r = np.random.default_rng(2)
    L = []
    v = np.array((.77, .64))
    n_ = np.array((-v[1], v[0]))
    for i, c in enumerate(p_):
        w = (.24, .18, .19, .16, .16)[i]
        for k in range(7):
            q = c + n_ * (k - 3) / 3 * w * .8
            l = r.uniform(.6, 1.15) * (1.1 - .1 * abs(k - 3))
            L.append(([q + v * .02, q - v * l * .35 + n_ * r.normal() * .02, q - v * l * .75 + n_ * r.normal() * .04, q - v * l * 1.2], [w * .14, w * .26, w * .16, .003]))
    feu(T, L, OCRE, 4, .05, .95, 2.6, .45, .30, .85)
    halo(T, p_[0], .60, (.10, .75, .70), .8, 1.8)
    sujet(T, im, G_, D_, 1.40, 1.0, 1.35)
    for i, c in enumerate(p_):
        w = (.30, .22, .23, .20, .20)[i]
        for s_, co in ((1, (.4, 1.5, 1.4)), (-1, (1.5, 1.0, .45))):
            k, _, _ = trait([c + n_ * w * s_ * .9, c - v * .5 + n_ * w * s_ * .7, c - v * 1.1 + n_ * w * s_ * .4], [.004, .017, .003], 12)
            T.ajoute(np.clip(k, 0, 1) * .8, co)
    etincelles(T, 50, tuple(p_[1]), 1.1, OCRE, 5, 220, .5, .0060, .08, 2.0)
    etincelles(T, 18, tuple(p_[0]), .7, EAU, 6, None, .5, .0060, .08, 2.4)
    fini(T, "p40_0")


def a1():
    """Hieroglyphe : un pilier marque de l'oeil jaillit du sol, les dalles volent."""
    mat_()
    s = sol(14, "gres_s", R=(38, 58, 84, 114), N=(9, 13, 18, 24), h=13, leve=38, creux=7)
    b = [bloc((0, 0, 0), (54, 50, 88), "gres", 4, (0, 0, 0), 15, .9, 9)]
    b.append(bloc((0, 0, 47), (62, 58, 11), "gres", 5, (0, 0, 0), 13, .7, 7))
    b.append(place(signe_(0, 23, 3.0, "lueur_c", .7), (0, -25.5, 10)))
    for z in (-19,):                                                               # un filet de vagues sous l'oeil
        x = np.linspace(-20, 20, 60)
        b.append(tu(np.stack([x, 0 * x - 26, z + 2.0 * np.abs(((x * .20) % 2) - 1)], 1), np.full(60, 1.3), 8, "lueur_t"))
    pose(b, (0, 0, 0), (0, 0, 24))
    pose(b, (0, 0, 0), (0, 6, 0))
    pose(b, (-4, 0, 24))
    o = s + b + cailloux(16, (0, -20, 30), 58, 5.5, 5, "gres", ouv=230, d0=90, r0=.62)
    for i, (x, z, a, w) in enumerate(((-47, 48, 30, 17), (49, 60, -24, 20), (43, 22, 50, 13), (-52, 16, -40, 14))):
        o.append(bloc((x, -6, z), (w, w * .8, w * .42), "gres", 30 + i, (a, a * .8, a * 2)))
    vue(60, 44, 9, 0, (0, 0, 32))
    lumiere(**{**LUM, "kc": 2.4})
    point((0, -48, 26), TURQ, 200, 8)
    point((0, -10, -2), TURQ, 260, 10)
    im = photo(o)
    T = Toile()
    c = proj([(0, -20, -2)])[0]
    fond(T, (.006, .009, .013), (.030, .028, .030), (.08, .34, .32), (0, .0), 1.2, .85, 7, (88,))
    r = np.random.default_rng(5)
    L = [([c + (x * .9, -.02), c + (x * 1.0, .5), c + (x * 1.25, 1.0), c + (x * 1.6, 1.75)], [w, w * .9, w * .8, w * .5]) for x, w in ((0, .30), (-.42, .16), (.42, .16))]
    feu(T, L, [(t, tuple(np.array(q) * .55)) for t, q in EAU], 3, .10, .8, 2.0, .55, .6, .8)
    sujet(T, im, G_, D_, 1.40, .8, 1.4)
    L = []
    for i in range(18):                                                           # filets de sable aspires vers le haut
        x = r.choice((-1, 1)) * r.uniform(.42, .85)
        z = r.uniform(-.1, .5)
        L.append(([c + (x, z), c + (x * .93 + .03, z + .28), c + (x * .90 - .03, z + .62), c + (x * 1.02, z + r.uniform(.8, 1.1))], [.008, .030, .022, .003]))
    feu(T, L, OCRE, 5, .04, .9, 2.4, .3, .25, .85)
    e = proj([A3(-6, -26, 34)])[0]
    halo(T, e, .42, (.20, 1.3, 1.2), .30, 1.7)
    etincelles(T, 50, tuple(c), 1.5, EAU, 5, 90, .6, .0060, .10, 2.3)
    fini(T, "p40_1")


def a2():
    """Dunes minees : des pierres gravees dorment dans les dunes ; la premiere eclate."""
    mat_()
    lave("mine", (.110, .066, .040), (1.0, .30, .05), .050, .070, 8, seed=3, dilue=.4, bosse=.7)
    h = lambda x, y: 9 * np.sin(x * .036 + y * .022 + .6) * np.cos(y * .030 - x * .012) + 1.1 * np.sin(x * .32 + y * .16 + 1.8 * np.sin(y * .05)) - 14
    S_ = [(2, -20, 27), (-52, 44, 19), (56, 56, 19), (4, 118, 17)]

    def f(x, y):
        z = h(x, y)
        for i, (a, b, r) in enumerate(S_):
            q = np.hypot(x - a, y - b) / r
            z = z + (5.5 if i else 3.5) * np.exp(-((q - 1.25) / .30) ** 2) - 6 * np.exp(-q ** 4)
        return z
    o = [terrain(f, -170, 170, -80, 330, 230, 200, "sable_n")]
    for i, (a, b, r) in enumerate(S_):
        z = float(h(np.array(a), np.array(b))) + r * .30
        q = rock(31 + i, (r * 1.8, r * 1.8, r * 1.5), 25, 3, .62, .97, .02, .02, M["mine" if i == 0 else "gres_s"])
        o.append(place(q, (a, b, z), (8, 6, 20 * i)))
        g = signe_((8, 3, 9, 6)[i], r * .50, 2.4, "eclat" if i == 0 else "lueur_t", r * .03)
        o.append(place(place(g, (0, 0, 0), (-38, 0, 0)), (a, b - r * .70, z + r * .42)))
    o += cailloux(20, (0, -24, 34), 50, 5.0, 8, "gres_s", ouv=190, d0=90, r0=.62)
    vue(58, 42, 24, 0, (0, 0, 10))
    lumiere(**{**LUM, "kc": 1.5, "g": (1, .42, .14), "kg": 6, "kd": 6})
    point((0, -26, 34), (1, .38, .08), 130, 8)
    for a, b, r in S_[1:]:
        point((a, b - r * 1.4, r * .8), TURQ, 70, 4)
    av = [q for q in o if q.data.materials and q.data.materials[0].name.startswith(M["mine"].name)] + [q for q in o if q.data.materials and q.data.materials[0] == M["eclat"]]
    im, ip = photo([q for q in o if q not in av]), photo(av)
    T = Toile()
    fond(T, (.008, .009, .024), (.032, .030, .060), (.50, .18, .10), (0, .55), 1.3, .8, 9, (4,))
    c = proj([(2, -20, 10)])[0]
    F_ = [(0, (.03, .006, .001)), (.25, (.42, .10, .012)), (.55, (1.25, .42, .07)), (.82, (2.0, 1.15, .34)), (1, (2.8, 2.3, 1.4))]
    halo(T, c + (0, .15), .80, (1.3, .42, .10), .8, 1.7)
    sujet(T, im, G_, D_, 1.35, .6, 1.4)
    halo(T, c + (0, .10), .62, (1.7, .55, .12), .8, 1.7)
    feu(T, langues(c + (0, .02), 90, 19, .95, .105, .62, 5, .20, .17), F_, 5, .09, .95, 2.4, .55, .5, .95)
    sujet(T, ip, (2.0, .8, .25), (2.0, .8, .25), 1.35, .5, 1.4)
    halo(T, c + (0, .02), .30, (1.8, .75, .20), .4, 1.6)
    etincelles(T, 70, tuple(c), 1.3, F_, 5, 90, .7, .0065, .10, 2.4)
    fini(T, "p40_2")

def a3():
    """Muraille du delta : une vague de sable se dresse et file au loin, la scribe debout sur la crete."""
    mat_()
    n, m = 90, 330
    a, b = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
    # le trace : de l'avant droit vers le fond gauche
    x0, y0 = 44 - 160 * b + 34 * np.sin(b * PI * 1.15), -36 + 300 * b ** 1.35
    dx, dy = np.gradient(x0, axis=1), np.gradient(y0, axis=1)
    l = np.hypot(dx, dy)
    nx, ny = -dy / l, dx / l                                                       # vers la gauche : la face qui deferle
    nx, ny = np.where(nx > 0, -nx, nx), np.where(nx > 0, -ny, ny)
    h = 66 * (1 + .07 * np.sin(b * 23) + .05 * np.sin(b * 51 + 1)) * (1 - .12 * b)
    q = a * 1.18
    prof = np.where(q < .78, 13 * np.clip(1 - q / .78, 0, 1) ** 1.6 - 1, -1 + 30 * np.clip(q - .78, 0, 1) ** 1.25 * 1.6)    # pied evase, levre qui retombe
    z = h * np.sin(np.clip(q, 0, 1.18) * PI * .5) - 30
    st = 1.5 * np.sin(a * 46 + 3.0 * np.sin(b * 17) + b * 11) + .9 * np.sin(a * 95 + b * 60)      # strates
    V = np.stack([x0 + nx * (prof + st * .7), y0 + ny * (prof + st * .7), z], -1).reshape(-1, 3)
    i, j_ = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    k = (i * m + j_).ravel()
    o = [net(mesh("vague", V, np.stack([k, k + 1, k + m + 1, k + m], 1).tolist(), M["sable_n"]), 70)]
    o.append(terrain(lambda x, y: -31 + 1.6 * np.sin(y * .11 + x * .06 + 1.3 * np.sin(x * .05)), -260, 200, -90, 420, 160, 160, "sable_n"))
    for w, num, s in ((.085, 0, 19), (.215, 7, 17), (.335, 1, 17), (.45, 3, 17), (.57, 6, 17)):      # signes pris dans la face
        c = int(w * (m - 1))
        an = math.degrees(math.atan2(-nx[0, c], ny[0, c]))
        g = signe_(num, s, 1.8, "lueur_c", .7)
        place(g, (0, 0, 0), (0, 0, math.degrees(math.atan2(ny[0, c], nx[0, c])) + 90))
        o.append(place(g, (float(x0[0, c] + nx[0, c] * 3.0), float(y0[0, c] + ny[0, c] * 3.0), -2)))
    vue(50, 58, -5, -14, (-4, -20, 6))
    lumiere(**{**LUM, "kc": 1.5, "g": (.35, .75, 1), "kg": 7, "kd": 5})
    for w in (.075, .20, .33, .46):
        c = int(w * (m - 1))
        point((float(x0[0, c] + nx[0, c] * 18), float(y0[0, c] + ny[0, c] * 18), 0), TURQ, 90, 5)
    im = photo(o)
    T = Toile()
    c0 = proj([V.reshape(n, m, 3)[int(n * .84), int(.27 * (m - 1))]])[0] + (-.02, -.03)
    lune = c0 + (-.05, .24)
    fond(T, (.004, .009, .024), (.016, .032, .062), (.10, .42, .46), tuple(lune), 1.4, .75, 5, "spirale")
    halo(T, lune, .62, (.35, 1.4, 1.35), .8, 1.8)
    T.couvre(np.array((.50, 1.35, 1.30)) * (.62 + .5 * np.clip(.5 + bruit(X * 3, Y * 3, 4, 4) * 1.2, 0, 1))[..., None], sstep(.335, .32, np.hypot(X - lune[0], Y - lune[1])))
    sujet(T, im, (.5, 1.5, 1.6), (1.6, .9, .4), 1.45, .6, 1.45)
    r = np.random.default_rng(4)
    C = [proj([V.reshape(n, m, 3)[-1, int(w * (m - 1))]])[0] for w in np.linspace(.005, .80, 26)]
    L = []
    for i, q in enumerate(C):                                                     # le sable retombe de la levre
        d = r.uniform(.16, .40) * (1.15 - .028 * i)
        L.append(([q + (.02, .02), q + (-.04, -.02), q + (-.11, -d * .45), q + (-.15, -d)], [.018, .034, .022, .003]))
    feu(T, L, OCRE, 5, .05, .75, 2.6, .5, .2, .85)
    # la scribe, au plus haut de la crete
    x_, y_ = X - c0[0], Y - c0[1]
    k = .66
    corps = np.interp(y_ / k, [-.10, 0, .20, .33, .41, .465, .50], [.165, .135, .092, .070, .092, .070, .020]) * k
    m_ = sstep(.010, -.010, np.abs(x_ + .015 * np.sin(y_ * 11)) - corps) * (y_ < .50 * k) * (y_ > -.05)
    m_ = np.maximum(m_, sstep(1.06, .94, np.hypot(x_ / .050, (y_ - .555 * k) / .066)))
    for P, w in (([(-.02, .57), (-.12, .50), (-.27, .50), (-.44, .40)], [.05, .060, .045, .004]), ([(.05, .43), (.15, .41), (.215, .47)], [.030, .026, .020]), ([(-.05, .43), (-.13, .33), (-.20, .27)], [.030, .024, .016]),
                 ([(.10, -.02), (.215, .47), (.27, .72)], [.010, .012, .012])):
        q, _, _ = trait([c0 + np.array(p_) * k for p_ in P], [v * k for v in w], 16)
        m_ = np.maximum(m_, sstep(0, .2, q))
    peint(T, np.clip(m_, 0, 1).astype(np.float32), (.020, .016, .024), (.6, 2.0, 1.9), (1.6, .9, .4), 1.1)
    q, _, _ = trait([c0 + np.array(p_) * k for p_ in ((.265, .70), (.300, .86), (.300, 1.06))], [.016, .052, .003], 16)     # le bec du stylet
    T.couvre(rampe(np.clip(q, 0, 1) ** .6 * .9, EAU), sstep(0, .15, q))
    f = c0 + np.array((.300, .92)) * k
    halo(T, f, .20, (.6, 2.2, 2.0), 1.0, 1.5)
    etincelles(T, 50, tuple(c0), 1.2, OCRE, 5, 200, .6, .0060, .08, 2.0)
    etincelles(T, 20, tuple(f), .6, EAU, 5, None, .5, .0060, .07, 2.4)
    fini(T, "p40_3")

SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 40)
