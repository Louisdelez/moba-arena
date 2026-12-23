"""Les cinq icones de sorts d'Anouk (256 x 256), dans la peinture de icones.py.

P Engelure   0 Harpon de glace   1 Banquise   2 Eclat   3 Blizzard
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_anouk:P 0 1 2 3'   puis   'sorts_anouk:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_anouk as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

CYAN = (.35, .95, 1.0)
G_ = [(0, (.002, .014, .028)), (.25, (.010, .13, .22)), (.55, (.08, .68, .95)), (.82, (.75, 1.70, 1.95)), (1, (2.1, 2.8, 3.0))]
R_ = [(0, (.034, .004, .004)), (.25, (.36, .030, .022)), (.55, (1.20, .17, .09)), (.82, (2.0, .95, .55)), (1, (2.9, 2.4, 1.8))]


def matieres_():
    socle(CYAN)
    sys.modules["atelier"].MOTIFS.clear()
    for n, c in (("corde", (.420, .330, .210)), ("cuirb", (.150, .070, .042)), ("laineR", (.420, .024, .022)), ("crin_l", (.300, .290, .290))):
        if n not in M:
            mk(n, c, .75, .0, lo=.4, hi=1.6, edge=1.6, scale=.05, ao=6, bump=.12, cavity=.9, genre=None)
    C_.matieres_()
    gemme("glace_g", (.004, .035, .080), (.060, .42, .70), (.72, .97, 1.0), 1.35)
    gemme("glace_c", (.030, .15, .22), (.28, .74, .90), (.93, 1.0, 1.0), 1.5)


def fond_(T, c=(0, 0), k=1.0, seed=3, genre="spirale", nuit=0.0):
    a = np.array((.020, .150, .215)) * (1 - nuit) + np.array((.045, .060, .17)) * nuit
    fond(T, (.004, .008, .020), (.012, .038, .070), tuple(a), c, k, .85, seed, genre)


def lum(k=2.5):
    lumiere((1, .97, .93), k, (.18, .75, 1.0), 8, (.75, .90, 1.0), 7, (.075, .110, .150))


def neige(T, n, seed, d=None, r=(.004, .020), k=1.0, c=(1.9, 2.3, 2.5), etire=1.0, ang=0.0):
    """Flocons : points doux de tailles tres differentes."""
    g = np.random.default_rng(seed)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for _ in range(n):
        x, y = g.uniform(-1.05, 1.05, 2)
        q = r[0] + (r[1] - r[0]) * g.random() ** 2.6
        u, w = (X - x) * ca + (Y - y) * sa, -(X - x) * sa + (Y - y) * ca
        T.ajoute(np.exp(-(np.hypot(u / etire, w) / q) ** 2) * g.uniform(.35, 1.0) * k, c)


def p():
    """Engelure : un pavot rouge pris vivant dans la glace, le givre qui gagne le bord."""
    matieres_()
    mk("petale_r", (.62, .040, .026), .45, .0, lo=.45, hi=1.7, edge=1.1, scale=.08, ao=6, bump=.05, cavity=.9, genre=None)
    mk("tige_v", (.10, .20, .09), .6, .0, lo=.45, hi=1.6, edge=1.2, scale=.06, ao=5, bump=.10, cavity=.9, genre=None)
    g = np.random.default_rng(5)
    c, ax = A3(1, -3, 14), unit(A3(.14, -.62, .78))
    F_ = C_.cadre_(ax, (0, 0, 1))
    o = []
    for rg, (n, L_, w, inc, dec) in enumerate(((4, 27, 17, .52, 0), (4, 23, 14.5, 1.00, .6))):
        for i in range(n):
            a = i * TAU_ / n + dec
            e = F_[0] * math.cos(a) + F_[1] * math.sin(a)
            U, W = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(0, 1, 13))
            la = w * np.interp(W, [0, .3, .7, .92, 1], [.16, .62, 1.0, .92, .70])
            el = inc * (1 - .55 * W) + .10 * np.sin(U * 7 + i) * W
            P = c + e[None, None] * (np.cos(el) * L_ * W)[..., None] + ax[None, None] * (np.sin(el) * L_ * W + 2.2 * U ** 2 * W + .8 * np.sin(U * 11 + 2 * i) * W ** 2)[..., None] + np.cross(ax, e)[None, None] * (U * la)[..., None]
            o.append(C_._coque(P, "petale_r", None, tuple(c - ax * 40), .5, .4, .2, .1, -.2, 14, 12, False, (0, 0, 0, 0), True, angle=40))
    o.append(H.blob(tuple(c + ax * 4), (5.2, 5.2, 5.4), "tige_v", sub=3))
    for i in range(22):
        a = i * TAU_ / 22
        e = F_[0] * math.cos(a) + F_[1] * math.sin(a)
        q = c + ax * 10 + e * (7.5 + 2.5 * (i % 2))
        o += [tu([c + ax * 2 + e * 3, q], [.35, .28], 4, "sombre"), H.blob(tuple(q), (1.2, 1.2, 1.2), "osc", sub=2)]
    o.append(tu([c - ax * 2, c + (-2, 6, -20), (3, 4, -34), (0, 2, -56)], [2.4, 1.9, 1.9, 2.4], 10, "tige_v", 24))
    for s, z in ((1, -20), (-1, -32)):
        o.append(C_.petale((1.5, 3, z), unit(A3(s, -.3, .45)), (0, -1, .3), 20, 5.0, "tige_v", None, .5, .4, .3, 10, 7, .3))
    K = []                                                                           # la gangue : grands cristaux autour, ouverts devant
    for i, (x, l, r, inc) in enumerate(((-31, 52, 8.5, -.16), (-22, 74, 9.5, -.09), (-41, 34, 6.5, -.30), (32, 60, 9.0, .15), (22, 44, 7.0, .07), (42, 36, 6.5, .30), (-12, 30, 6.0, -.05), (12, 26, 5.5, .10))):
        b = A3(x, -4 + 3 * (i % 3), -52)
        d = unit(A3(inc, -.05, 1))
        K.append(C_.glacon(b, b + d * l, r, .85, "glace_g" if i % 3 else "glace_c", (0, -1, 0), .70))
    for i in range(18):                                                              # aiguilles posees sur les petales
        a = g.uniform(0, TAU_)
        e = F_[0] * math.cos(a) + F_[1] * math.sin(a)
        q = c + e * g.uniform(15, 24) + ax * g.uniform(6, 11)
        d = unit(ax + e * .7 + g.normal(size=3) * .3)
        K.append(C_.glacon(q - d * 2, q + d * g.uniform(5, 10), g.uniform(1.0, 1.7), .8, "glace_c", (0, -1, 0), .3))
    vue(57, 32, 6, 0, (0, 0, -3))
    lum(2.6)
    im, ik = photo(o), photo(K)
    T = Toile()
    fond_(T, (0, .15), 1.9, 5)
    halo(T, (0, .22), .85, (.12, .60, .85), .8, 1.9)
    sujet(T, im, (.7, 1.9, 2.4), (.9, 1.6, 2.0), 1.3, .8, 1.3)
    sujet(T, ik, (.8, 2.2, 2.7), (.8, 2.0, 2.5), 1.25, .55, 1.3, o=.90)
    d = np.maximum(np.abs(X), np.abs(Y))                                              # givre en fougeres sur les bords
    f = np.clip(.5 + bruit(X * 5 + bruit(X * 9, Y * 9, 3, 2) * .6, Y * 5, 5, 4, ridged=True), 0, 1)
    m = sstep(.62, 1.05, d + .16 * bruit(X * 4, Y * 4, 4, 8)) * (.45 + .75 * f)
    T.couvre(np.array((.95, 1.45, 1.65)), np.clip(m, 0, 1) * .85)
    neige(T, 26, 4, k=.9)
    etincelles(T, 30, (0, .2), 1.0, G_, 6, None, .5, .0060, .03, 2.2, .4)
    fini(T, "p38_P")


def a0():
    """Harpon de glace : le fer part, la ligne derriere lui, et le retour fait un crochet."""
    matieres_()
    L = [q for q in C_.narval()]
    R = C_.rot(0, 52, 0)
    for q in L:
        P = C_.getV(q)
        C_.setV(q, ((P - (0, 0, 118)) * .98) @ R.T + (2, 0, 4))
    vue(58, 32, 0, 0)
    lum(2.6)
    im = photo(L)
    T = Toile()
    fond_(T, (.35, .30), 1.7, 4, (38,))
    u = rot2(38)
    n = np.array((-u[1], u[0]))
    tip = proj([(np.array((0, 0, 156 - 118)) * .98) @ R.T + (2, 0, 4)])[0]
    halo(T, tuple(tip), .75, (.14, .60, .85), .7, 1.8)
    rayons(T, tuple(tip), (.7, 1.6, 2.0), 1.6, 5, 6, .40)
    L_ = [([tip + u * .05 + n * s * .02, tip - u * .30 + n * s * .20, tip - u * .85 + n * s * .27, tip - u * 1.6 + n * s * .30], [.03, .085, .10, .02]) for s in (-1, -.55, .55, 1)]
    feu(T, L_, G_, 5, .05, .9, 2.2, .3, .6, .85)
    t = np.linspace(0, 1, 40)                                                          # la ligne fait sa boucle
    P = np.stack([-1.1 + 1.25 * t + .16 * np.sin(t * 9), -.95 + .78 * t + .30 * np.sin(t * 6.4 + .6) * (1 - t)], 1)
    for w, col in ((.034, (.045, .025, .015)), (.022, (.95, .70, .42))):
        q, tt, _ = trait(P[::4], [w, w, w * .9], 34)
        T.couvre(np.array(col) * (.6 + .5 * (np.sin(tt * 150) > 0))[..., None], sstep(0, .25, q))
    sujet(T, im, (.9, 2.3, 2.8), (1.0, 2.2, 2.6), 1.12, .95, 1.4)
    halo(T, tuple(tip), .09, (2.0, 2.8, 3.0), .9, 1.5)
    fleche(T, (.05, -.05), .80, -20, -78, .085, G_, .95, 3, .12)
    etincelles(T, 54, tuple(tip), 1.3, G_, 6, 218, .4, .0070, .08, 2.4, .1)
    neige(T, 22, 9, k=.8, etire=2.6, ang=38)
    fini(T, "p38_0")


def a1():
    """Banquise : le mur de glace leve ses dalles hors de l'eau noire, un oiseau de mer passe devant pour l'echelle."""
    matieres_()
    g = np.random.default_rng(7)
    o = []
    for rg, (y, n, h0, r0) in enumerate(((16, 7, 74, 12.0), (0, 6, 56, 11.0), (-15, 7, 28, 9.0))):
        for i in range(n):
            x = (i - (n - 1) / 2) * (104 / n) + g.uniform(-3, 3)
            h = h0 * (1 - .30 * (abs(x) / 52) ** 1.6) * g.uniform(.80, 1.12)
            r = r0 * g.uniform(.85, 1.2)
            ang = g.uniform(0, 1.2)
            m, V, F = 6, [], []
            inc = A3(g.uniform(-.10, .10), g.uniform(-.04, .06), 0)
            for k_, (t, q) in enumerate(((0, 1.12), (.45, 1.0), (.80, .92), (1.0, .66))):
                for j_ in range(m):
                    a = ang + j_ * TAU_ / m
                    V.append(A3(x, y, -40) + A3(math.cos(a) * r * q * 1.15, math.sin(a) * r * q * .8, h * t + (4.5 * math.sin(a * 1.0 + i) if k_ == 3 else 0)) + inc * h * t)
            F = [(k_ * m + j_, k_ * m + (j_ + 1) % m, k_ * m + m + (j_ + 1) % m, k_ * m + m + j_) for k_ in range(3) for j_ in range(m)] + [tuple(range(18, 24)), tuple(range(6))[::-1]]
            q = C_.mesh("dalle", np.array(V), F, M["glace_c" if (i + rg) % 4 == 1 else "glace_g"])
            C_.bpy_normales(q)
            o.append(C_.net(q, 6))
            top = np.array(V[18:24])                                                    # la neige posee dessus
            c = top.mean(0)
            q = C_.mesh("neige", np.concatenate([top + (top - c) * .06 + (0, 0, .2), c + (top - c) * .72 + (0, 0, 3.4)]), [(j_, (j_ + 1) % 6, 6 + (j_ + 1) % 6, 6 + j_) for j_ in range(6)] + [tuple(range(6, 12))], M["givre"])
            C_.bpy_normales(q)
            o.append(C_.net(q, 30))
    for i in range(16):
        x = g.uniform(-52, 52)
        q = A3(x, -26 + g.uniform(-6, 4), -39 + g.uniform(-2, 2))
        o.append(C_.glacon(q, q + unit(A3(g.uniform(-.7, .7), -.4, 1)) * g.uniform(8, 17), g.uniform(2.2, 4.0), .8, ("glace_c", "glace_g")[i % 2], (0, -1, 0), .3))
    pose(o, (0, 0, -4), (0, 0, 10), .98)
    vue(58, 32, 9, 0)
    lum(2.6)
    im = photo(o)
    T = Toile()
    fond_(T, (0, .1), 1.7, 6, "nuage")
    halo(T, (0, .20), .95, (.12, .55, .80), .9, 1.9)
    sujet(T, im, (.9, 2.3, 2.7), (.8, 2.0, 2.4), 1.25, .9, 1.35)
    h = -.72 + .025 * np.sin(X * 9) + .015 * np.sin(X * 23 + 1)                          # l'eau
    m = sstep(.02, -.03, Y - h)
    v = np.clip(.5 + .9 * bruit(X * 2.2, (Y + X * .04) * 11, 4, 3), 0, 1)
    T.couvre(np.array((.004, .022, .038)) + (np.array((.10, .52, .68)) * (v ** 3)[..., None]), m * .94)
    fumee(T, np.exp(-((Y - h) / .11) ** 2) * (.55 + .3 * np.sin(X * 7 + 1)), (.05, .12, .17), (1.05, 1.55, 1.75), 5, 3.0, op=.85)
    for x, y, s in ((.60, .62, .17), (.38, .76, .10)):                                   # deux oiseaux
        for e in (1, -1):
            q, _, _ = trait([(x, y), (x + e * s * .45, y + s * .42), (x + e * s, y + s * .10)], [.016 * s / .13, .013 * s / .13, .002], 12)
            T.couvre(np.array((.010, .020, .036)), sstep(0, .3, q))
    neige(T, 46, 5, k=.9)
    fini(T, "p38_1")


def a2():
    """Eclat : une lame de glace traverse la plaque gelee, tout part en morceaux derriere elle."""
    matieres_()
    g = np.random.default_rng(12)
    u = unit(A3(.80, -.25, -.52))
    o = [C_.glacon(A3(0, 0, 0) - u * 40, A3(0, 0, 0) + u * 44, 11.5, .62, "glace_c", (0, -1, 0), .66)]
    o += [C_.glacon(A3(0, 0, 0) - u * 30 + (3, -6, 4), A3(0, 0, 0) + u * 30 + (3, -7, 4), 4.6, .5, "cyan_b", (0, -1, 0), .60)]
    K = []
    c = A3(-6, 6, 4)                                                                   # la plaque : morceaux en couronne autour du trou
    for rg, (r0, r1, n) in enumerate(((17, 31, 9), (32, 50, 13))):
        for i in range(n):
            a0_, a1_ = (i + .06 + .3 * rg) * TAU_ / n, (i + .94 + .3 * rg) * TAU_ / n
            q = np.array([(math.cos(a) * r, 0, math.sin(a) * r) for a, r in ((a0_, r0 * g.uniform(.95, 1.2)), (a1_, r0 * g.uniform(.95, 1.2)), (a1_, r1 * g.uniform(.85, 1.1)), ((a0_ + a1_) / 2, r1 * g.uniform(.95, 1.15)), (a0_, r1 * g.uniform(.85, 1.1)))])
            m = q.mean(0)
            R = C_.rot(*(g.normal(size=3) * (26 - 10 * rg)))
            q = (q - m) @ R.T + m * (1.05 + .10 * rg) + A3(g.uniform(-2, 2), -g.uniform(0, 14) * (1.4 - rg), 0)
            nrm = unit(np.cross(q[1] - q[0], q[3] - q[0]))
            V = np.concatenate([q + nrm * 1.7, q - nrm * 1.7]) + c
            F = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(j_, (j_ + 1) % 5, 5 + (j_ + 1) % 5, 5 + j_) for j_ in range(5)]
            x = C_.mesh("bris", V, F, M["glace_g" if (i + rg) % 3 else "glace_c"])
            C_.bpy_normales(x)
            K.append(C_.net(x, 6))
    for i in range(26):                                                              # petits bris vers nous
        a = g.uniform(0, TAU_)
        q = c + A3(math.cos(a), 0, math.sin(a)) * g.uniform(14, 48) - (0, g.uniform(10, 34), 0)
        d = unit(g.normal(size=3))
        K.append(C_.glacon(q - d * 2.2, q + d * g.uniform(2.5, 6), g.uniform(1.0, 2.6), .7, ("glace_c", "glace3")[i % 2], (0, -1, .2), .4))
    vue(57, 32, 2, 0)
    lum(2.7)
    im, ik = photo(o), photo(K)
    T = Toile()
    fond_(T, (-.1, .1), 1.6, 3, "rayons")
    q0, q1 = proj([c])[0], proj([u * 44])[0]
    halo(T, tuple(q0), .75, (.25, .95, 1.2), 1.0, 1.8)
    rayons(T, tuple(q0), (.7, 1.8, 2.2), 1.8, 7, 6, 1.0)
    sujet(T, ik, (.8, 2.2, 2.7), (.8, 1.9, 2.4), 1.2, .8, 1.3)
    d = unit(np.append(q1 - q0, 0))[:2]
    n = np.array((-d[1], d[0]))
    L = [([q1 - d * .20 + n * s * .05, q0 - d * .10 + n * s * .15, q0 - d * .55 + n * s * .19, q0 - d * 1.15 + n * s * .20], [.03, .070, .080, .01]) for s in (-1, 0, 1)]
    feu(T, L, G_, 4, .05, 1.0, 2.2, .4, .7, .9)
    sujet(T, im, (1.1, 2.6, 3.0), (1.0, 2.4, 2.9), 1.4, .9, 1.35)
    halo(T, tuple(q1), .24, (1.7, 2.7, 3.0), 1.3, 1.5)
    halo(T, tuple(q1), .07, (3, 3, 3), 1.5, 1.6)
    etincelles(T, 64, tuple(q0), 1.2, G_, 8, None, .5, .0075, .08, 2.5, .2)
    fini(T, "p38_2")


def a3():
    """Blizzard : le masque d'os dans l'oeil de la tempete, les yeux allumes, toute la neige qui tourne autour."""
    matieres_()
    o = C_.masque()
    pose(o, (0, 0, -3), (4, 0, -9), 3.0)
    vue(57, 32, 0, 0)
    lum(1.5)
    im = photo(o)
    T = Toile()
    fond_(T, (0, 0), 1.9, 7, "spirale", .3)
    r, a = np.hypot(X, Y), np.arctan2(Y, X)
    for i, (q, k, sd) in enumerate(((3, .9, 2), (5, .7, 6))):                            # bras de la tempete
        v = np.clip(.5 + .5 * np.sin(a * q + np.log(r + .05) * (5.0 + 1.5 * i) + bruit(X * 2.4, Y * 2.4, 4, sd) * 2.4), 0, 1) ** 2.0
        T.couvre(np.asarray(I.rampe(np.clip(v * .80, 0, 1).astype(np.float32), G_)) * .85, v * k * sstep(.30, .62, r) * (1 - .25 * sstep(.9, 1.3, r)))
    halo(T, (0, 0), .70, (.12, .55, .80), .8, 2.0)
    sujet(T, im, (.8, 2.1, 2.6), (.8, 1.9, 2.4), .95, .95, 1.4)
    E = proj([A3(s * 3.75, -7.0, 2.3) @ C_.rot(4, 0, -9).T * 3.0 + (0, 0, -3) for s in (1, -1)])
    for q in E:                                                                      # les yeux
        T.couvre(np.array((.006, .020, .034)), sstep(1.1, .8, np.hypot((X - q[0]) / .155, (Y - q[1]) / .075)))
        m = sstep(1.1, .6, np.hypot((X - q[0]) / .095, (Y - q[1]) / .036))
        T.couvre(np.array((1.4, 2.6, 2.9)), m)
        halo(T, tuple(q), .26, (.5, 1.9, 2.4), 1.0, 1.5)
    for q, R, sd, w in ((200, .84, 3, .15), (325, .92, 5, .13), (80, .88, 8, .14)):         # rafales devant
        arc(T, (0, 0), R, q, q + 118, w, G_, .92, 12, sd, 1.0, .9, .85)
    g = np.random.default_rng(4)
    for i in range(110):                                                             # flocons etires le long du tourbillon
        q = g.uniform(.42, 1.35)
        b = g.uniform(0, TAU_)
        p0 = np.array((math.cos(b), math.sin(b))) * q
        p1 = np.array((math.cos(b + .10 / q), math.sin(b + .10 / q))) * q * .985
        s = g.uniform(.004, .014)
        f, t, _ = trait([p0, p1], [s, s * .4], 4)
        T.ajoute(np.clip(f, 0, 1) ** .8 * g.uniform(.5, 1.2), (1.7, 2.3, 2.6))
    neige(T, 34, 11, k=1.0, r=(.006, .028))
    fini(T, "p38_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 38)
