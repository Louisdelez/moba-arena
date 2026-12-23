"""Sixtine, la Joueuse de Des : assassin des Marches, croupiere en violet et or, trois des d'ivoire autour de la main, canne a lame de pique (voir CHAMPIONS_60.md, 59).

Lancer : pool.ps1 'h_sixtine:croquis59' | 'h_sixtine:champion59' | 'h_sixtine:arme59'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot55 import *

brancher(sys.modules[__name__])
_coque = bd._coque
SQUELETTE = "Quinn"
TEINT = (.330, .175, .100)
BRUN, MIEL = A3(.048, .026, .020), A3(.310, .140, .048)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    acier_("or_j", (.560, .345, .070), rough=.27, lo=.48, hi=1.65)
    acier_("or_p", (.300, .165, .040), rough=.40, lo=.5, hi=1.7)
    acier_("acier_x", (.105, .095, .130), rough=.30, lo=.5, hi=1.9)
    braise_("chance", (1.0, .560, .055))
    braise_("chance_b", (1.0, .840, .380))
    mk("laque_x", (.075, .028, .135), .18, .10, lo=.45, hi=2.3, edge=2.2, scale=.05, ao=5, bump=.02, cavity=.8, genre=None)
    mk("ivoire_x", (.620, .540, .400), .30, 0.0, lo=.62, hi=1.30, edge=1.25, scale=.10, ao=6, bump=.05, cavity=.9, genre=None)
    mk("cuir_x", (.105, .052, .040), .5, 0.0, lo=.55, hi=1.9, edge=1.7, scale=.08, ao=4, bump=.08, cavity=.9, genre=None)
    for n, c in (("tranchant", (.76, .74, .80)), ("or_j", (.72, .50, .16)), ("or_p", (.42, .27, .10)), ("acier_x", (.20, .18, .25)), ("chance", (1, .74, .20)), ("chance_b", (1, .92, .60)), ("laque_x", (.17, .08, .29)), ("ivoire_x", (.78, .71, .57)), ("cuir_x", (.20, .11, .09))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ L'arme
def pique_(k=1.0):
    """Contour de l'as de pique (y, z), pointe en haut."""
    P = [(0, 24), (3.0, 18.5), (7.2, 12.5), (9.4, 7.6), (8.6, 3.0), (5.2, .9), (2.4, 2.0), (1.5, 3.2)]
    return [(y * k, z * k) for y, z in P]


def canne():
    """Canne de croupiere : pommeau d'or qui tient un de d'amethyste, fut de laque violette a filet d'or, as de pique d'acier au bout."""
    L = []
    poignee(L, -9.6, 8.4, 1.55, "cuir_x", "or_j", 1.5, .90)
    bagues(L, [(-10.6, 1.1, 2.4), (9.4, 1.1, 2.5)], "or_j")
    # Pommeau : quatre griffes, un de d'amethyste pose sur le coin
    L.append(tournage((0, 0, -11.2), [(1.9, 0), (3.6, 1.0), (3.9, 2.2), (2.6, 3.4), (0, 3.6)], "or_j", 14, (0, 0, -1), 18))
    c = A3(0, 0, -18.6)
    L += de_(c, 7.4, tourne_((35, 45, 20)), "laque_x", "chance", "or_j", 0)
    for i in range(4):
        b = i * TAU / 4 + PI / 4
        d = A3(math.cos(b), math.sin(b), 0)
        L.append(net(pointe([c + d * 2.8 + (0, 0, 5.0), c + d * 6.4 + (0, 0, 3.2), c + d * 6.6 + (0, 0, -1.0), c + d * 4.6 + (0, 0, -4.4)], 1.0, .08, "or_j", 9, 6, None, [1, 1, .7, .1]), 18))
    # Garde : une pile de jetons, un peu de travers
    z = 11.0
    g = np.random.default_rng(5)
    for i, m_ in enumerate(("or_p", "laque_x", "ivoire_x", "laque_x", "or_j")):
        r = 5.4 - .1 * i
        q = A3(g.uniform(-.35, .35), g.uniform(-.5, .5), z)
        L.append(tournage(q, [(0, 0), (r - .3, 0), (r, .25), (r, 1.05), (r - .3, 1.3), (0, 1.3)], m_, 18, (0, 0, 1), 18))
        if m_ != "or_j":
            for j_ in range(6):                                                   # encoches du bord
                b = j_ * TAU / 6 + i * .5
                d = A3(math.cos(b), math.sin(b), 0)
                L.append(net(poutre([q + d * (r - .5) + (0, 0, .10), q + d * (r - .5) + (0, 0, 1.2)], [.75], [.62], "or_j" if m_ != "ivoire_x" else "laque_x", tuple(d), 4, 8, 3, 20), 18))
        z += 1.36
    # Fut a pans, filet d'or en spirale
    z0, z1 = z, 86.0
    L.append(net(lathe([(1.9, z0 - .4), (2.35, z0 + 1.5), (2.1, z0 + 20), (1.75, z1)], 8, M["laque_x"], "fut"), 14))
    t = np.linspace(0, 1, 90)
    r = np.interp(t, [0, .3, 1], [2.40, 2.10, 1.78])
    a = t * TAU * 4.2
    L.append(net(tube(np.stack([np.cos(a) * r, np.sin(a) * r, z0 + 4 + (z1 - z0 - 8) * t], 1), .42, 5, M["chance"]), 24))
    bagues(L, [(z0 + 1.6, 1.4, 3.0), (z0 + 24, .9, 2.8), (z1 - 1.0, 1.6, 2.9), (z1 + 2.4, 1.0, 3.5)], "or_j")
    # L'as de pique : corps d'acier, fil clair, coeur d'or
    P = pique_(1.0)
    n_ = 26
    y_ = np.array([p[0] for p in P])[::-1]
    z_ = np.array([p[1] for p in P])[::-1]
    Q = spline(np.stack([0 * y_, y_, z_], 1), n_)
    zz = np.linspace(.2, 1, 15)
    b0 = z1 + 2.4
    for e, m1, k_, ep in ((0, "acier_x", 1.0, 1.7), (1, "or_j", .60, 2.4), (2, "chance", .36, 2.8)):
        PP = [(y * k_, z * k_ + (1 - k_) * 9.0) for y, z in pique_()]
        full = [(0, PP[0][1])] + PP[1:] + [(-y, z) for y, z in PP[1:][::-1]]
        S_ = lisse_(full, 5)
        c0 = np.array((0, 9.0))
        V, F = [], []
        m = len(S_)
        for s in (1, -1):
            for f_, h in ((1.0, .06), (.72, .80), (.0, 1.0)):
                V += [(s * ep * h, *(c0 + (np.array(q) - c0) * f_)) for q in S_]
        V = np.array(V)
        for si in range(2):
            o0 = si * 3 * m
            for r_ in range(2):
                for i in range(m):
                    j_ = (i + 1) % m
                    F.append((o0 + r_ * m + i, o0 + r_ * m + j_, o0 + (r_ + 1) * m + j_, o0 + (r_ + 1) * m + i))
        F += [(i, (i + 1) % m, 3 * m + (i + 1) % m, 3 * m + i) for i in range(m)]
        q = mesh("pique", V + (0, 0, b0), F, M[m1])
        if e == 0:
            q.data.materials.append(M["tranchant"])
            idx = np.zeros(len(F), int)
            for si in range(2):
                idx[si * 2 * m:si * 2 * m + m] = 1
            idx[4 * m:] = 1
            q.data.polygons.foreach_set("material_index", idx)
        bpy_normales(q)
        apply_mod(q, "WELD", merge_threshold=.01)
        L.append(net(q, 14))
    for s in (1, -1):                                                             # deux volutes sous la lame
        C = [(0, s * 1.6, b0 + .4), (0, s * 5.4, b0 - 1.6), (0, s * 7.4, b0 - 5.4), (0, s * 5.0, b0 - 7.8), (0, s * 3.6, b0 - 5.6)]
        L.append(net(tube(spline(C, 16), np.interp(np.linspace(0, 1, 16), [0, .5, 1], [.95, .8, .35]), 6, M["or_j"]), 22))
    return L


def lisse_(P, n=5):
    """Contour ferme adouci, la pointe (premier point) reste vive."""
    P = np.array(P + [P[0]], float)
    Q = spline(np.c_[P, np.zeros(len(P))], (len(P) - 1) * n + 1)[:-1, :2]
    return [tuple(q) for q in Q]


def tourne_(r):
    a, b, c = np.radians(r)
    X_ = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y_ = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z_ = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z_ @ Y_ @ X_


POINTS = {1: [(0, 0)], 2: [(-.5, -.5), (.5, .5)], 3: [(-.52, -.52), (0, 0), (.52, .52)], 4: [(-.5, -.5), (.5, .5), (-.5, .5), (.5, -.5)], 5: [(-.52, -.52), (.52, .52), (-.52, .52), (.52, -.52), (0, 0)], 6: [(-.5, -.58), (-.5, 0), (-.5, .58), (.5, -.58), (.5, 0), (.5, .58)]}


def de_(c, t, R, mat="ivoire_x", pip="chance", bord="or_j", seed=0):
    """Un de a coins ronds : creux allumes, coins ferres. t = arete, R = rotation."""
    c, h = np.asarray(c, float), t / 2
    p = [-1, -.80, 0, .80, 1]
    V, F = [], []
    for ax in range(3):
        for sg in (1, -1):
            o0 = len(V)
            for a in p:
                for b in p:
                    q = np.zeros(3)
                    q[ax], q[(ax + 1) % 3], q[(ax + 2) % 3] = sg, a, b
                    i_ = np.clip(q, -.74, .74)
                    d = q - i_
                    V.append((i_ + d / (np.linalg.norm(d) + 1e-9) * .26) * h)
            for i in range(4):
                for j_ in range(4):
                    f = (o0 + i * 5 + j_, o0 + i * 5 + 5 + j_, o0 + i * 5 + 6 + j_, o0 + i * 5 + j_ + 1)
                    F.append(f if sg > 0 else f[::-1])
    q = mesh("de", np.array(V) @ R.T + c, F, M[mat])
    apply_mod(q, "WELD", merge_threshold=.01)
    bpy_normales(q)
    L = [net(q, 24)]
    faces_ = {(0, 1): 1, (0, -1): 6, (1, 1): 5, (1, -1): 2, (2, 1): 4, (2, -1): 3} if seed == 0 else ({(0, 1): 2, (0, -1): 5, (1, 1): 1, (1, -1): 6, (2, 1): 3, (2, -1): 4} if seed == 1 else {(0, 1): 4, (0, -1): 3, (1, 1): 2, (1, -1): 5, (2, 1): 6, (2, -1): 1})
    for (ax, sg), n_ in faces_.items():
        n = R[:, ax] * sg
        u, w = R[:, (ax + 1) % 3], R[:, (ax + 2) % 3]
        r = t * (.105 if n_ > 1 else .16)
        for a, b in POINTS[n_]:
            L.append(tournage(c + n * h + (u * a + w * b) * h, [(r * 1.28, -.12), (r * 1.22, .16), (r * .98, .16), (r * .92, .03), (0, .03)], (bord if bord else pip, pip)[0], 8, tuple(n), 22))
            L.append(tournage(c + n * (h + .04) + (u * a + w * b) * h, [(r * .95, 0), (r * .55, .13), (0, .17)], pip, 8, tuple(n), 40))
    return L


arme_seule = canne


# ------------------------------------------------------------------ La tete
def boucle_(p, d, l, r, w, tours, c0, c1, seed=0, tombe=.55):
    """Une boucle en tire-bouchon qui part de p vers d puis tombe."""
    g = np.random.default_rng(seed)
    n = int(6 + tours * 7)
    s = np.linspace(0, 1, n)
    d = unit(d)
    ax = p + d[None] * (l * s * (1 - tombe * s * .6))[:, None] + A3(0, 0, -1)[None] * (l * tombe * s ** 1.6)[:, None]
    T_ = unit(np.gradient(ax, axis=0))
    u = unit(np.cross(T_, (.31, .52, .79)))
    v = np.cross(T_, u)
    a = g.uniform(0, TAU) + s * TAU * tours * g.choice([-1, 1])
    R_ = r * np.interp(s, [0, .25, .8, 1], [.25, 1, 1.05, .55])
    P = ax + (u * np.cos(a)[:, None] + v * np.sin(a)[:, None]) * R_[:, None]
    return meche4(P, w, c0, c1, n, (.55, 1, 1.05, .95, .55, .06), axe=tuple(p + d * l * .3 - A3(0, 0, l * .2)), ep=.75)


def coiffure(v):
    r = np.random.default_rng(59)
    cap = v.nu - 1.0
    T = [tag(tailler(crane_cheveux(v, BRUN, 6.2, 2.0, -7.4, .8, .8, 6.5, gonfle=.9, faces=3000), 1.6, .9), "head")]
    n = 0
    for rg, (z, nb, l0, l1, dr) in enumerate(((.42, 15, 5.5, 8.0, .60), (.12, 17, 7.0, 10.5, .42), (-.22, 16, 8.5, 12.5, .25), (-.55, 12, 8.0, 11.5, .08))):
        for i in range(nb):
            a = math.radians((52 if rg < 2 else 66) + (256 if rg < 2 else 228) * (i + .5 * (rg % 2) + r.uniform(-.25, .25)) / (nb - .5))
            s, y = math.sin(a), -math.cos(a)
            q = sur_crane(v, cap, [(s, y, z), (s, y, z)], .2, .2, n=2)[0]
            k = r.uniform(.8, 1.7)
            l = r.uniform(l0, l1) * (1.18 if s > .2 else .92)
            T.append(tag(boucle_(q, A3(s * 1.0, y * .9 + (.10 if y > 0 else -.05), dr), l, r.uniform(1.05, 1.6), r.uniform(.98, 1.38), r.uniform(1.3, 2.3), BRUN * k, BRUN * k + (MIEL - BRUN * k) * r.uniform(.25, 1), 100 + n, .62 + .10 * rg), "head"))
            n += 1
    for x, y, z, l, sd in ((5.2, -6.4, 6.4, 7.5, 1), (6.6, -4.6, 5.6, 10.0, 2), (-5.6, -6.0, 6.2, 5.5, 3), (3.6, -7.6, 6.4, 4.5, 4), (-6.9, -4.2, 5.0, 8.5, 5)):      # accroche-coeurs sur le front et les joues
        T.append(tag(boucle_(e0(x, y, z), A3(np.sign(x) * .55, -.55, -.35), l, .85, .62, 1.7, BRUN * 1.5, MIEL, sd, .95), "head"))
    return T


def carte_(c, n, u, s=1.0, signe="chance"):
    """Une carte : ivoire, dos de laque, un losange allume."""
    c, n = np.asarray(c, float), unit(n)
    u = unit(np.asarray(u, float) - n * (np.asarray(u, float) @ n))
    w = np.cross(n, u)
    G = lambda o_: np.array([[c + n * o_ + u * a * 4.0 * s + w * b * 2.8 * s for b in np.linspace(-1, 1, 5)] for a in np.linspace(1, -1, 6)])
    L = [coque(G(.12), "ivoire_x", "or_j", tuple(c - n * 20), .22, .30, .06, .05, 0, 5, 6, False, (1, 1, 1, 1), angle=24), coque(G(-.12), "laque_x", None, tuple(c + n * 20), .20, .2, .05, .05, 0, 4, 5, False, (0, 0, 0, 0), angle=24)]
    P = [c + n * .42 + u * 1.7 * s, c + n * .42 + w * 1.15 * s, c + n * .42 - u * 1.7 * s, c + n * .42 - w * 1.15 * s, c + n * .60 * s, c + n * .20]
    L.append(net(mesh("signe", np.array(P), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], M[signe]), 10))
    return L


def chapeau(o):
    """Chapeau plat a large bord : le dessus est la face cinq d'un de, cinq clous d'or."""
    c, ax = E0 + A3(.2, 2.0, 7.0), unit(A3(-.13, -.05, 1))
    e1 = unit(np.cross((0, 1, 0), ax))
    e2 = np.cross(ax, e1)
    at = lambda a, r, z: c + e1 * np.sin(a)[..., None] * (r * .985)[..., None] - e2 * (np.cos(a) * r * 1.07)[..., None] + ax * (z + 0 * a)[..., None]
    a = np.linspace(0, TAU, 65)[None, :-1]
    w = np.linspace(0, 1, 9)[:, None]
    R = 9.3 + 9.0 * w + 0 * a
    Z = .2 + .55 * np.sin(w * PI) - 1.9 * w ** 2 * np.cos(a) ** 2 * (np.cos(a) > 0) + 1.7 * w ** 2 * np.abs(np.sin(a)) ** 3 - .6 * w ** 2 * (np.cos(a) < 0) * np.cos(a) ** 2 + .22 * np.sin(a * 3 + 1) * w
    L = [coque(at(a + 0 * w, R, Z), "feutre_v", "or_j", tuple(c - ax * 30), .75, .75, .12, .08, 0, 64, 8, True, (0, 1, 0, 0), True, doublure="satin_o", angle=26)]
    w = np.linspace(0, 1, 9)[:, None]
    R = np.interp(w, [0, .1, .9, 1], [9.35, 9.4, 9.0, 8.5]) + .10 * np.sin(a * 2 + 1) + 0 * a
    Z = w * 8.6 + .3 * np.sin(a + .5) * w
    L.append(coque(at(a + 0 * w, R, Z), "feutre_v", None, tuple(c), .5, .4, .1, .08, 0, 64, 8, True, (0, 0, 0, 0), angle=26))
    w = np.linspace(0, 1, 6)[:, None]
    L.append(coque(at(a + 0 * w, 8.6 * w + .05, 8.6 + .3 * np.sin(a + .5) * w - .85 * (1 - w ** 4)), "feutre_v", None, tuple(c), .4, .3, .1, .08, 0, 64, 5, True, (0, 0, 0, 0), angle=26))
    for r_, z_, e, m_ in ((9.75, 1.05, .42, "or_j"), (9.55, 4.0, .42, "or_j"), (8.7, 8.7, .50, "or_j")):
        b = np.linspace(0, TAU, 57)
        L.append(net(tube(at(b, np.full(57, r_), z_ + (.3 * np.sin(b + .5) if z_ > 8 else 0 * b)), e, 5, M[m_]), 24))
    w = np.linspace(0, 1, 5)[:, None]
    L.append(coque(at(a + 0 * w, 9.72 - .08 * w + 0 * a, 1.1 + 2.8 * w + 0 * a), "ruban_o", None, tuple(c), .3, .3, .06, .05, 0, 64, 4, True, (0, 0, 0, 0), angle=26))
    for x, y in ((0, 0), (.62, .62), (-.62, .62), (.62, -.62), (-.62, -.62)):      # la face cinq, vue du ciel
        p = c + e1 * x * 6.4 + e2 * y * 6.6 + ax * (7.9 + .55 * (abs(x) > 0))
        L += [net(q, 0) for q in cabochon(tuple(p), 1.55, 1.55, "chance", "or_j", tuple(ax), .6, 12, .38)]
    b = np.array([1.05])
    p = at(b, np.array([10.3]), np.array([4.6]))[0]
    n = unit((p - c) - ax * ((p - c) @ ax))
    L += carte_(p + n * .3, n, ax + np.cross(n, ax) * .35, .80)
    p2 = at(b + .42, np.array([10.4]), np.array([4.4]))[0]
    for i, (l, s) in enumerate(((13, .30), (10, -.05))):                           # deux plumes de pintade
        q = p2 + n * .2 + np.cross(n, ax) * .8 * i
        u = unit(ax * 1.0 + e2 * .75 + e1 * (.25 + s))
        L.append(petale(q, tuple(u), tuple(n), l, 1.5, "plume_v" if i else "ruban_o", "or_j", .5, .2, .2, 12, 7, .3))
    o += tags(L, "head")


def tete(k):
    F = dict(pommette=(.45, -.30, .20), joue=(-.10, .10, 0), angle=(-.80, .15, .35), menton=(0, 0, .20), menton2=(-.60, 0, .15), tempe=(0, 0, 0), nez=(.12, -.15, .20), base_nez=(.05, .05, .10), aile=(.34, 0, .05), racine=(.10, .20, 0), arcade=(0, .15, .25), bouche=(.26, -.38, .10), levre=(0, -.62, .16),
             coin_ext=(.05, 0, .30), coin_int=(0, 0, -.10), front=(0, -.10, .10))
    v, T = tete4(k, TEINT, F, 9500, 1.0, iris=(.42, .24, .05), iris_g=(.42, .24, .05), sourcil=(.030, .016, .012), levres=(.300, .050, .075), fard=(.300, .130, .030), cils=True, fronce=.05, epais=.95, regard=(.04, .02), taches=10,
                 marques=[([(2.9, -5.5), (3.05, -5.6)], [.17, .17], (.040, .018, .012), 1.0, False), ([(1.9, -3.2), (2.9, -4.5), (3.5, -5.6)], [.02, .07, .01], tuple(np.array(TEINT) * .55), .5, True),
                          ([(2.0, 4.0), (4.0, 5.2), (6.0, 4.4)], [.02, .16, .02], (.030, .016, .012), .9, False), ([(5.2, 5.1), (5.35, 3.9)], [.10, .10], TEINT, .95, False)])
    T += coiffure(v)
    chapeau(T)
    for s, l in ((1, 5.0), (-1, 3.2)):                                             # boucles d'oreilles : un de a gauche, un anneau a droite
        p = e0(s * 8.3, 1.4, -3.6)
        T.append(tag(anneau_(p - (0, 0, 1.2), (1, 0, .1), (0, 0, 1), 1.2, .24, "or_j", 15, 5), "head"))
        if s > 0:
            T += tags(de_(p - (0, 0, 4.3), 2.3, tourne_((30, 40, 10)), "or_j", "laque_x", None, 1)[:1], "head")
        else:
            T.append(tag(anneau_(p - (0, 0, 3.6), (1, 0, .1), (0, 0, 1), 1.7, .28, "or_j", 17, 5), "head"))
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
def dessins():
    x, y, pl = plan2(1024)                                                         # l'as de pique couronne, et ses rayons
    P = [(0, .62), (.10, .42), (.34, .20), (.45, .0), (.40, -.18), (.24, -.24), (.09, -.16), (.05, -.12)]
    S_ = lisse_([P[0]] + P[1:] + [(-a, b) for a, b in P[1:][::-1]], 6)
    q = poly2(x, y, S_)
    A = np.maximum(pl(np.abs(q) - .022), pl(q + .085))
    A = np.maximum(A, pl(poly2(x, y, [(-.035, -.12), (-.14, -.42), (.14, -.42), (.035, -.12)])))
    A = A * (1 - pl(poly2(x, y, [(0, .20), (.09, .03), (0, -.14), (-.09, .03)])))
    r, a = np.hypot(x, y - .05), np.arctan2(x, y - .05)
    k = np.abs(((a / TAU * 20) % 1) - .5) * TAU / 20 * r
    A = np.maximum(A, pl(np.maximum(k - .016 * (1.6 - r), np.abs(r - .80) - .085)))
    for s in (1, -1):
        A = np.maximum(A, pl(ligne2(s * x, y, [(.16, -.50), (.46, -.62), (.70, -.52), (.62, -.40), (.52, -.48)], .022)))
    motif("as", A)
    x, y, aa = toile_(512, 1.0)
    L = lambda cx, cy, w, h: np.clip((1 - np.abs(x - cx) / w - np.abs(y - cy) / h) * min(w, h) / aa * .7 + .5, 0, 1)
    A = np.maximum(L(.25, .25, .17, .22), L(.75, .75, .17, .22))
    A = np.maximum(A * (1 - np.maximum(L(.25, .25, .10, .13), L(.75, .75, .10, .13))), np.maximum(L(.75, .25, .05, .07), L(.25, .75, .05, .07)))
    motif("carreaux", A)
    rayures("raies", ((.30, .05), (.42, .05), (.86, .03)))
    rayures("fines", ((.5, .16),))


def champion59():
    reset()
    rig("Quinn")
    dessins()
    taches("usure", 6)
    mats3(veste=S_((.082, .034, .165), lo=.45, hi=1.9), veste_n=S_((.034, .022, .060), lo=.5, hi=1.9), satin_o=S_((.560, .345, .060), lo=.5, hi=1.5), gilet=S_((.500, .300, .045), lo=.5, hi=1.55), chem=S_((.520, .460, .370), lo=.62, hi=1.30), pant=S_((.058, .046, .076), lo=.55, hi=1.7), feutre_v=((.062, .028, .115), dict(rough=.75, edge=1.7, scale=.06, ao=7, bump=.12, cavity=.9)),
          ruban_o=S_((.600, .370, .060), lo=.6, hi=1.4), plume_v=S_((.200, .080, .340)), fil=S_((.560, .400, .140)), guetre=S_((.440, .375, .285), lo=.6, hi=1.35), cuirb=CUIR_((.130, .062, .040)), botte=CUIR_((.070, .036, .036)))
    matieres_()
    brode("veste", "usure", 24.0, (.030, .012, .075), None, .0, .65)
    brode("veste", "fines", 3.2, (.130, .062, .240), None, .0, .45)
    brode("veste_n", "usure", 16.0, (.016, .010, .034), None, .0, .6)
    brode("gilet", "carreaux", 5.2, (.215, .105, .016), None, .0, .85)
    brode("gilet", "usure", 15.0, (.260, .130, .020), None, .0, .5)
    brode("satin_o", "raies", 6.0, (.260, .130, .022), None, .0, .7)
    brode("chem", "usure", 14.0, (.360, .285, .200), None, .0, .6)
    brode("pant", "raies", 5.0, (.150, .110, .180), None, .0, .7)
    brode("pant", "usure", 18.0, (.026, .020, .040), None, .0, .6)
    brode("guetre", "usure", 11.0, (.260, .190, .120), None, .0, .7)
    brode("feutre_v", "usure", 14.0, (.028, .012, .060), None, .0, .6)
    bd.PLANS.clear()
    bd.PLANS.update(veste=5.5, pant=5.0, gilet=4.5, chem=4.5, botte=4.5)
    o = []
    k = Chair(o, "femme", {"chest": .92, "neck": .92, "spine": .90, "clav": .96, "upper": .86, "fore": .92, "mi": .92, "thigh": .98, "shin": .94})
    carrure(k, 2.2, 1.0)
    v, T = tete(k)
    tv, D = k.vt, k.T
    nn = lambda p: (p - (0, -1.0, p[2])) * (1, 1, 0)
    for q in T:                                                                    # le cou est presque tout cache
        if q.name.startswith("cou"):
            apply_mod(q, "DECIMATE", ratio=.45)
    # Chemise, col casse, noeud de ruban defait
    o.append(tag(peau_torse(k, "chem", 118, 147.5, 13, 6, .3, .35), "auto"))
    o.append(col_montant(145.0, 156.2, 9.0, 6.6, "chem", None, .8, .26, 1.02, .5, .4, "neck", lambda u: 1.0 * np.abs(2 * u - 1) ** 3, 40, evase=.8))
    q = k.peau(TRONC, lambda p: (p[:, 2] < 151) & (p[:, 2] > 141) & (np.abs(p[:, 0]) < 16) & (p[:, 1] > -1.5), "veste_n", nom="nuque")      # aucun jour entre le col et la veste
    setV(q, getV(q) + getN(q) * .35)
    apply_mod(q, "DECIMATE", ratio=.3)
    o.append(tag(net(q, 26), "auto"))
    o.append(col_montant(145.4, 153.0, 14.0, 8.7, "veste_n", "or_j", 1.0, 1.75, .98, .6, .7, "neck", None, 40, evase=.7))      # le col de la veste, qui ferme la nuque
    for s in (1, -1):
        c = A3(s * 1.2, -6.4, 155.0)
        o.append(tag(net(poutre([c, c + (s * 2.2, -1.2, -.4), c + (s * 3.2, -1.6, -4.4)], [1.5, 2.2, .3], [.32, .34, .2], "chem", (s * .2, -1, .2), 5, 10, 8, 20), 20), "neck"))
        P = [(s * .6, -8.8, 148.4), (s * 3.2, -10.6, 146.6), (s * 3.6, -13.0, 140.5), (s * 2.4, -15.8, 134.5 - 3 * (s > 0))]
        o.append(ruban(P, 1.35, "veste", "or_j", (1, 0, 0), "chest", .15, .35, .30, 16, [.7, 1, 1.05, 1.1], vrille=[0, s * .5, -s * .2, s * .3], dehors=(0, 20, 140)))
    # Gilet d'or a carreaux, deux pointes devant
    sur = lambda z: np.interp(z, [84, 100, 118, 134, 146], [-.26, -.16, -.14, -.34, -.62])
    sous = lambda z: np.interp(z, [84, 100, 118, 134, 146], [.10, .16, .16, .34, .62])
    q, G = croisee(D, tv, 145.0, 88.0, sur, sous, "gilet", "veste_n", "veste_n", 1.1, (1.4, 1.0), 6, .4, lambda u: 6.0 * sstep(.10, .30, np.minimum(u, 1 - u)) - 3.0 * np.exp(-((np.minimum(u, 1 - u) - .07) / .05) ** 2), taille=99.0, seed=4, bord=.8, dessus=.8, nu=70, nv=20)
    o.append(q)
    for i, z_ in enumerate((131, 124.5, 118, 111.5, 105, 98.5)):
        p = tv.onto(D, [(.3, 0, z_)], (0, -1, 0), 3.4)[0]
        o += bouton(p, (0, -1, .05), 1.0, "or_j" if i != 2 else "laque_x", "auto", None)
    P = spline(np.array([tv.onto(D, [(x, 0, z)], (0, -1, 0), 3.5)[0] for x, z in ((.5, 111.5), (3.4, 106.5), (6.6, 106.0), (9.0, 110.5))]), 30)
    o += tags(chaine_(P, .62, "or_j", m=17), "auto")
    # Trois cartes dans la poche du gilet
    n = unit(A3(-.38, -1, .06))
    c = tv.onto(D, [(-6.6, 0, 126.5)], tuple(n), 5.4)[0]
    for i, a in enumerate((-.42, 0, .42)):
        o += tags(carte_(c + n * .30 * i + A3(-a * 3.0, 0, -abs(a) * 1.4), n, (-a, 0, 1), .92, "chance" if i != 1 else "laque_x"), "auto")
    # Veste de croupier : courte devant, queue-de-pie derriere, doublee d'or
    tr = lambda z: np.interp(z, [34, 62, 84, 97, 110, 128, 140, 148], [-2.30, -2.05, -1.62, -1.10, -.72, -.62, -.60, -.70])
    tl = lambda z: np.interp(z, [34, 62, 84, 97, 110, 128, 140, 148], [2.20, 1.95, 1.55, 1.05, .72, .62, .60, .70])
    q, G = manteau(D, tv, 147.5, 36.0, tr, tl, "veste", "or_j", "satin_o", 2.4, (6.5, 13.0), 5, 2.2, lambda u: 46.0 * np.exp(-((u - .5) / .022) ** 2) + 6 * np.abs(np.sin((u - .5) * 9)) + 9 * sstep(.18, .0, np.minimum(u, 1 - u)) - 5.0 * (u > .5), taille=100.0, seed=7, bord=1.1, nu=100, nv=34, cotes=(0, 1, 1, 1), wave=.50)
    o.append(q)
    a0, b0 = float(tr(130)), float(tl(130)) - TAU
    centre_sur("veste", "as", G, (-PI - a0) / (b0 - a0), (147.5 - 127.0) / 111.5, 25.0, (.620, .385, .065), force=.95, metal=.3)
    L_, _ = revers(G, 8, "veste_n", "or_j", 20, 1.20, 1.2, 1.2, .45, "satin_o", .30)
    o += L_
    ID = lambda L: [etiquette(x, lambda P: (np.where(P[:, 2] > 98, H.ID["auto"], H.ID["skirt"]), .50 * np.clip((100 - P[:, 2]) / 64, 0, 1) ** 1.4)) for x in L]
    for u_ in (.34, .66):                                                          # coutures du dos, boutons de taille
        P = bil(G, np.full((1, 26), u_), np.linspace(.10, .90, 26)[None])[0]
        o += ID([tirets(P + unit((P - (0, -1.0, 0)) * (1, 1, 0)) * .85, nn, "fil", 2.3, 1.4, .17)])
    for u_ in (.40, .60):
        p, n = dessus(G, int(.43 * (len(G) - 1)), int(u_ * (G.shape[1] - 1)), 1.1)
        o += bouton(p, n, 1.5, "or_j", "auto", None)
    o += ID(cousu(G, .28, .80, 4.6, 5.6, .5, "gilet", None, "carre", .12, points="fil", sur=q))
    P = np.array([bil(G, np.array([[(-PI + x - a0) / (b0 - a0)]]), np.array([[(147.5 - 104.0) / 111.5]]))[0, 0] for x in np.linspace(-.80, .80, 13)])
    P = P + unit((P - (0, -1.0, 0)) * (1, 1, 0)) * 1.2
    o.append(ruban(P, 1.8, "veste_n", "or_j", (0, 0, 1), "auto", 0, .45, .3, 18, [1] * 4, dehors=(0, 0, 104)))
    # Manche droite : veste, large parement, une carte y dort
    mr = fourreau(k.b, k.a, (-.10, 1.12), ([-.10, .2, .60, .85, 1.02, 1.12], [6.6, 6.7, 6.9, 7.0, 6.7, 3.6]), "veste", None, 5, .7, 26, 42, fronce=((.0, .10, 40, .8), (.5, .1, 30, .4)), seed=8, nv=18)
    k.membre(couture_sur(mr, k.b, k.a, 2.7, .1, .95, pas=2.1, l=1.3), "auto", "r")
    k.membre(mr, "auto", "r")
    k.membre(fourreau(k.c, k.b, (.10, 1.12), ([.10, .4, .8, 1.12], [6.2, 6.3, 6.5, 6.6]), "veste", None, 4, .6, 18, 40, fronce=((.9, .12, 40, .8),), seed=9, dos=True, nv=14), "lowerarm_l", "r")
    k.membre(fourreau(k.c, k.b, (.05, .36), ([.05, .20, .36], [6.9, 7.6, 7.4]), "veste_n", "or_j", 2, .3, 9, 40, .6, .7, (1, 1), seed=2, dos=True, doublure=None) if False else fourreau(k.c, k.b, (.05, .36), ([.05, .20, .36], [6.9, 7.6, 7.4]), "veste_n", "or_j", 2, .3, 9, 40, .6, .7, (1, 1), seed=2, dos=True, nv=6), "lowerarm_l", "r")
    k.membre(fourreau(k.c, k.b, (-.04, .10), ([-.04, .04, .10], [6.0, 5.6, 5.0]), "chem", None, 7, .5, 7, 48, .4, .3, (0, 0), dos=True, nv=5), "lowerarm_l", "r")
    p, n, d = sur_bras(k, .30, .6, 8.2)
    for q in carte_(p + d * -2.0, n, d, .85):
        k.membre(q, "lowerarm_l", "r")
    for i in range(3):
        p, n, d = sur_bras(k, .12 + .075 * i, 2.3, 7.9)
        for q in bouton(p, n, .72, "or_j", "lowerarm_l"):
            k.membre(q, "lowerarm_l", "r")
    # Manche gauche : la veste s'arrete a l'epaule, chemise bouffante, jarretiere d'or, avant-bras nu et brule
    ml = fourreau(k.b, k.a, (.02, 1.12), ([.02, .14, .30, .43, .56, .75, 1.0, 1.12], [6.0, 7.8, 8.4, 7.2, 8.2, 7.6, 6.6, 3.2]), "chem", None, 7, .8, 26, 48, fronce=((.06, .07, 60, .7), (.62, .08, 50, .8)), seed=6, nv=20)
    k.membre(ml, "auto", "l")
    k.membre(fourreau(k.b, k.a, (.66, 1.26), ([.66, .74, .95, 1.12, 1.26], [10.0, 9.9, 9.0, 6.8, 2.6]), "veste", "or_j", 3, .4, 12, 42, .6, .9, (1, 0), seed=3, dos=True, nv=10), "auto", "l")
    k.membre(fourreau(k.b, k.a, (.38, .48), ([.38, .43, .48], [8.7, 8.9, 8.7]), "ruban_o", "or_j", 0, 0, 5, 40, .6, .4, (1, 1), nv=4), "auto", "l")
    k.membre(fourreau(k.c, k.b, (.84, 1.10), ([.84, .92, 1.02, 1.10], [6.2, 7.2, 7.4, 6.6]), "chem", None, 5, .5, 10, 44, .5, .5, (0, 0), seed=12, dos=True, nv=8), "lowerarm_l", "l")
    BR = A3(.460, .215, .165)
    for zones, g_, nom, ra, t in ((AVANT, lambda p: p[:, 0] > 0, "bras", .55, "auto"), (MAIN, lambda p: p[:, 0] > 0, "main", .60, "hand_l")):
        q = chair_(k, zones, g_, TEINT, nom, ra, t)
        P = getV(q)                                                                # la brulure : une carte de geographie sur le dos de la main
        w = np.sin(P[:, 0] * .55 + 1.7 * np.sin(P[:, 2] * .42)) + .8 * np.sin(P[:, 2] * .85 + 2.0 * np.sin(P[:, 1] * .60)) + .5 * np.sin(P[:, 1] * 1.7 + P[:, 0])
        d = np.linalg.norm(P - (k.c + (1.0, -1.0, -2.0)), axis=1)
        m_ = sstep(-.35, .35, w + 1.5 - d / 9.5)
        bo = np.exp(-((w + 1.5 - d / 9.5) / .30) ** 2)
        C = melange(np.tile(np.asarray(TEINT, float), (len(P), 1)), BR, m_ * .85) * (1 - .45 * bo * (d < 28))[:, None]
        set_col(q, "peint", np.concatenate([np.clip(C, 0, 1), np.ones((len(P), 1))], 1).astype(np.float32))
        o.append(q)
    for d_, i_, m_ in (("index", 1, "or_j"), ("middle", 1, "or_p"), ("ring", 1, "or_j"), ("thumb", 1, "or_j")):      # bagues
        a1, a2 = A3(*j(d_ + "_0%d" % i_, 1)), A3(*j(d_ + "_0%d" % (i_ + 1), 1))
        e_ = unit(a2 - a1)
        p = a1 + (a2 - a1) * .55
        o.append(tag(bague_(p, [(.95, -.5), (1.28, -.4), (1.28, .4), (.95, .5), (.95, -.5)], m_, 11, tuple(e_), 18), "hand_l"))
        if d_ != "middle":
            up = unit(np.cross(e_, np.cross((.35, -.2, 1), e_)))
            o += tags([net(x, 12) for x in cabochon(tuple(p + up * 1.25), .8, .8, "laque_x" if d_ == "ring" else "chance", m_, tuple(up), .6, 8, .28)], "hand_l")
    anneau_membre(k, k.vb, k.A, k.c, k.b, .10, .7, .5, "or_j", None, .5, .3, "lowerarm_l", "l", 26, far=14)
    anneau_membre(k, k.vb, k.A, k.c, k.b, .20, .35, .5, "or_p", None, .45, .2, "lowerarm_l", "l", 26, far=14)
    o.append(gant_(k, -1, "veste_n"))                                             # gant court a droite, bague par-dessus
    o += [to_hand(q, -1) for q in [anneau_((-2.9, 1.0, 2.9), (1, .4, 0), (0, 0, 1), 1.35, .38, "or_j", 15, 5)]]
    # Ceinture, chaine de jetons, montre
    obi(k, 96.5, 1.9, "cuirb", "or_j", 3.6, .8, "pelvis", 60, pente=.6)
    p = tv.onto(D, [(0, 0, 96.5)], (0, -1, 0), 4.6)[0]
    o += tags(boucle4(p, (0, -1, 0), (0, 0, 1), 5.4, 4.2, "or_j", .60), "pelvis")
    X = np.linspace(-.95, -.15, 9)
    for i, a in enumerate(X):                                                      # jetons enfiles en guirlande sur la hanche droite
        n = A3(math.sin(a), -math.cos(a), 0)
        p = A3(0, -1.0, 90.0 - 5.0 * math.sin((i / 8) * PI)) + n * A3(21.6, 20.4, 0)
        o += tags([tournage(p - n * .4, [(0, 0), (1.75, 0), (1.95, .2), (1.95, .7), (1.75, .9), (0, .9)], ("or_j", "laque_x", "ivoire_x")[i % 3], 12, tuple(n), 18), tournage(p + n * .5, [(1.0, 0), (.9, .14), (0, .16)], ("laque_x", "or_j", "or_j")[i % 3], 8, tuple(n), 18)], "pelvis", .10)
    # Pantalon raye, bottines a talon, guetres boutonnees
    A_, B_ = k.p + (0, 0, 8), k.h + (.3, 0, 0)
    jb = fourreau(A_, B_, (0, 1), ([0, .12, .30, .46, .55, .72, .88, 1], [5.4, 5.6, 6.6, 6.5, 7.2, 8.9, 9.6, 9.0]), "pant", None, 5, .7, 32, 52, fronce=((.46, .06, 40, .6), (.90, .08, 40, .7), (.12, .08, 44, .5)), seed=3, nv=28)
    for a_ in (1.57, PI - .10):
        k.membre(couture_sur(jb, A_, B_, a_, .10, .95, pas=2.0, l=1.2), "auto")
    pieces_jambe(k, jb, [(.15, 56, 4.4, 5.2, "veste", None, "carre", .10, "r"), (2.6, 74, 4.4, 4.8, "gilet", None, "carre", -.12, "l"), (-2.8, 38, 3.6, 4.4, "veste_n", None, "carre", .10, "r")], A_, B_)
    k.membre(jb)
    dg, fg, lg = repere(A_, B_)                                                    # galon d'or sur le cote, comme un pantalon de scene
    tz = np.linspace(.03, .93, 13)
    k.membre(ruban([A_ + (B_ - A_) * t + unit(lg * .98 + fg * .2) * (np.interp(t, [0, .12, .30, .46, .55, .72, .88, 1], [5.4, 5.6, 6.6, 6.5, 7.2, 8.9, 9.6, 9.0]) + .75) for t in tz], 1.15, "ruban_o", None, tuple(fg), "auto", 0, .5, .25, 22, [1] * 4, dehors=tuple((A_ + B_) / 2)))
    F = chausse(k, "botte", "sombre", 14, 2.0, 1.10)
    semelle(k, F, "sombre", 1.6)
    bout(k, F, "cuirb")
    k.membre(net(poutre([k.p + (0, 3.2, -2.6), k.p + (0, 3.6, -5.0), k.p + (0, 3.8, -7.6)], [2.8, 2.4, 2.1], [2.7, 2.2, 1.9], "laque_x", (0, 1, 0), 5, 10, 6, 20), 18), "foot_l")
    k.membre(plaque(k.vj, F, .55, 1.25, np.maximum(np.maximum(k.vj.Z - 20.5 - .08 * (k.vj.Y + 4), 6.2 - k.vj.Z - .55 * (k.vj.Y + 6) * (k.vj.Y < -6) * -1), -13.5 - k.vj.Y), "guetre", 2400, .35), "auto")
    for i in range(5):
        p = k.vj.onto(F, [tuple(k.p + (0, -.5, -.5 + 2.9 * i))], (.92, -.40, 0), 1.0)[0]
        k.membre(net(H.blob(tuple(p), (.62, .62, .62), "or_j", sub=1), 18), "auto")
    allege(o, ("botte", "veste_n", "guetre"), .62)
    allege(o, ("veste", "pant", "gilet"), .80)
    o += pour_arme(canne())
    # Trois gros des d'ivoire qui tournent autour de la main gauche
    m0 = A3(*j("middle_01", 1)) + A3(1.5, -1.0, -2.0)
    for i, (dx, dy, dz, t, r_) in enumerate(((13.5, -8.0, 9.5, 8.8, (20, 35, 10)), (6.0, -17.5, -7.5, 8.2, (48, 15, 40)), (15.5, 6.0, -10.5, 7.8, (15, 55, 70)))):
        o += tags(de_(m0 + (dx, dy, dz), t, tourne_(r_), "ivoire_x", "chance", "or_p", i), "hand_l")
    e1, e2 = unit(A3(.80, -.45, .50)), unit(A3(.25, -.75, -.62))
    e2 = unit(e2 - e1 * (e1 @ e2))
    for a0_, a1_, r_, w_ in ((.5, 1.9, 19.0, .62), (2.5, 3.6, 18.0, .50), (-1.6, -.4, 18.5, .55)):      # leur orbite
        a = np.linspace(a0_, a1_, 16)
        o.append(tag(net(tube(m0 + np.outer(np.cos(a) * r_, e1) + np.outer(np.sin(a) * r_, e2), np.interp(np.linspace(0, 1, 16), [0, .7, 1], [.03, w_, .05]), 5, M["chance_b"]), 0), "hand_l"))
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
