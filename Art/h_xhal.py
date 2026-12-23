"""Xhal, la Faim d'Ailleurs : prophete insecte de l'Envers, ses elytres ouverts sur un autre ciel (voir CHAMPIONS.md, numero 9).

Lancer : pool.ps1 -Max 2 'h_xhal:croquis9' | 'h_xhal:champion9' | 'h_xhal:arme9'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *
from h_odile import image_, voir_arme
from h_nerys import cadre_, carte, couronne, croquis_ciel, etoile_, tourne

brancher(sys.modules[__name__])

ACIDE = (.19, 1.0, .018)


# ------------------------------------------------------------------ Le ciel d'Ailleurs
def ailleurs(res=1024, seed=4):
    """Un ciel qui n'est pas le notre : nuees vertes et violettes, etoiles acides, quelques yeux clos. Se repete."""
    g = np.random.default_rng(seed)
    q = (np.arange(res) + .5) / res
    y, x = np.meshgrid(q, q, indexing="ij")
    aa = 1.4 / res

    def onde(L, w=1.0):
        s = np.zeros((res, res))
        for a, b, f, h in L:
            s += h * np.sin(TAU * (a * x + b * y) + f + w * np.sin(TAU * (b * x - a * y) + f * 2))
        return s
    n1 = onde(((1, 1, .3, 1), (2, -1, 1.9, .6), (1, 3, .8, .4), (4, 2, 2.2, .25), (5, -4, .4, .16), (8, 6, 3.0, .10)))
    n2 = onde(((1, -1, 2.3, 1), (1, 2, .5, .6), (3, 1, 1.2, .4), (4, -3, .2, .22), (7, 5, 2.0, .12)))
    C = np.zeros((res, res, 3)) + A3(.007, .012, .016)
    C += A3(.070, .016, .120) * sstep(-.1, 1.7, n2)[..., None]
    v = sstep(.05, 1.8, n1)
    C += (A3(.030, .230, .030) * v[..., None] + A3(.120, .420, .012) * (v[..., None] ** 4))
    L = .40 * v ** 3
    fil = np.exp(-(np.abs(n1 - .55) / .055) ** 1.4) * sstep(-.8, .8, n2)          # filaments
    C += A3(.10, .34, .012) * (fil * .55)[..., None]
    L = np.maximum(L, fil * .30)
    boucle = lambda d: (d + .5) % 1 - .5

    def pose(m, col, lu):
        nonlocal C, L
        m = np.clip(m, 0, 1)
        C = C * (1 - m[..., None]) + np.asarray(col, float) * m[..., None]
        L = np.maximum(L * (1 - m), m * lu)
    P = []
    while len(P) < 44:
        p = g.uniform(0, 1, 2)
        if all(np.hypot(*boucle(p - q_)) > .080 for q_ in P):
            P.append(p)
    for i, p in enumerate(P):
        X_, Y_ = np.abs(boucle(x - p[0])), np.abs(boucle(y - p[1]))
        s = (.036, .020, .014, .011)[min(3, i % 6)] * g.uniform(.85, 1.15)
        d = np.minimum(X_ / s + Y_ / (s * .15), Y_ / s + X_ / (s * .15))
        r = np.hypot(X_, Y_)
        pose(np.exp(-(r / (s * .55)) ** 1.5) * .55, A3(.16, .60, .015), .6)
        pose(np.clip((1 - d) * 3, 0, 1), A3(.55, 1.0, .16), 1.0)
        pose(np.clip(.5 - (r - s * .20) / aa, 0, 1), (1, 1, .85), 1.0)
    for p in g.uniform(0, 1, (300, 2)):
        r = np.hypot(boucle(x - p[0]), boucle(y - p[1]))
        pose(np.clip(.5 - (r - g.uniform(.0008, .0024)) / aa, 0, 1), A3(.45, .95, .20), .85)
    return np.concatenate([C, np.ones((res, res, 1))], 2), np.repeat(L[..., None], 4, 2)


# ------------------------------------------------------------------ L'oeuf
def oeuf():
    """L'oeuf noir cercle d'os : il flotte devant la main droite, fendu de vert."""
    from armes import acier_, braise_, matieres, tranche
    matieres()
    braise_("acide", ACIDE)
    mk("coquille", (.022, .012, .036), .16, .25, lo=.5, hi=2.2, edge=1.8, scale=.05, ao=4, cavity=.7, genre=None)
    mk("os_a", (.470, .420, .300), .50, 0.0, lo=.55, hi=1.6, edge=1.5, scale=.07, ao=5, bump=.10, cavity=.95, genre=None)
    c = A3(2.0, -3.0, 21.0)
    ax = unit(A3(.30, -.16, 1.0))                                                 # l'oeuf penche un peu
    R_ = cadre_(ax, (0, 1, 0))
    v = Vol((-9.5, -9.5, -12), (9.5, 9.5, 14), .30)
    z = v.Z
    r = np.hypot(v.X, v.Y)
    prof = 7.6 * np.sqrt(np.clip(1 - (np.where(z < 0, z / 9.4, z / 12.0)) ** 2, 0, 1))
    D = np.broadcast_to((r - prof) * .82, v.n).astype(np.float32).copy()
    D = np.where(np.broadcast_to((z > 11.9) | (z < -9.3), v.n), np.maximum(D, .3), D)
    g = np.random.default_rng(5)
    fentes = []
    for i in range(5):                                                            # fentes en eclair, du haut vers le ventre
        a, P = i * TAU / 5 + .3, []
        for t in np.linspace(0, 1, 7):
            zz = 10.6 - t * (11.5 + 3.0 * (i % 2))
            rr = 7.6 * math.sqrt(max(.01, 1 - (zz / (12.0 if zz > 0 else 9.4)) ** 2))
            b = a + (.20 * (1 if int(t * 6) % 2 else -1) + g.normal() * .06) * (t > .05)
            P.append((math.cos(b) * rr, math.sin(b) * rr, zz))
        fentes.append(np.array(P))
    w = v.new()
    w.D = D.copy()
    for P in fentes:
        for a, b in zip(P, P[1:]):
            w.sub(limb([tuple(a), tuple(b)], [.86, .74], 5), .15)
    L = tourne([net(v.mesh(w.D, M["coquille"], 5200), 30)], c, R_)
    L += tourne([net(v.mesh((D + .40).astype(np.float32), M["acide"], 2200), 0)], c, R_)       # la lumiere dessous
    # Cercles d'os : un anneau plein, deux arcs croises, des griffes qui tiennent l'oeuf
    for n_, r0, r1, h, seg in (((0, 0, 1), 9.6, 11.6, .75, 40),):
        L += tourne([couronne(r0, r1, h, "os_a", seg, .3)], c, cadre_(R_[0] * n_[0] + R_[1] * n_[1] + R_[2] * n_[2], R_[1]))
    for i in range(14):                                                           # dents sur l'anneau
        a = i * TAU / 14
        u = R_[0] * math.cos(a) + R_[1] * math.sin(a)
        L.append(net(pointe([c + u * 11.0, c + u * 12.8, c + u * (15.6 if i % 2 else 13.8)], 1.05, .04, "os_a", 6, 5, (R_[2], .6), [1, .75, .04]), 14))
    for i in range(4):                                                            # cotes : de l'anneau vers les poles
        a = i * TAU / 4 + PI / 4
        u = R_[0] * math.cos(a) + R_[1] * math.sin(a)
        L.append(net(pointe([c + u * 10.4 - R_[2] * .3, c + u * 10.6 + R_[2] * 5.5, c + u * 7.4 + R_[2] * 11.0, c + u * 2.6 + R_[2] * 13.6], 1.15, .08, "os_a", 12, 6, None, [.9, 1, .75, .06]), 18))
        L.append(net(pointe([c + u * 10.4 + R_[2] * .3, c + u * 9.8 - R_[2] * 5.0, c + u * 5.6 - R_[2] * 9.8, c + u * .8 - R_[2] * 12.4], 1.05, .08, "os_a", 12, 6, None, [.9, 1, .75, .06]), 18))
        L += [net(x, 24) for x in cabochon(tuple(c + u * 11.0 + R_[2] * .9), .95, .95, "acide", "os_a", tuple(R_[2]), .5, 9, .35)]
    n_ = unit(R_[2] * .45 + R_[0] * .85)                                          # orbite brisee
    Q = cadre_(n_, R_[1])
    for a0, a1 in ((.2, 2.3), (2.9, 4.4), (4.9, 6.1)):
        a = np.linspace(a0, a1, 14)
        P = c + (Q[0] * np.cos(a)[:, None] + Q[1] * np.sin(a)[:, None]) * 17.0
        L += tranche(P, [(0, 0), (.15, 1.2), (.85, 1.2), (1, 0)], [(0, 0), (.15, .9), (.85, .9), (1, 0)], .7, [(-1, .3, "os_a"), (0, 1, "os_a"), (1, .3, None)], 14, nrm=tuple(n_), angle=16)
    for i in range(9):                                                            # eclats qui tournent autour
        a, l = i * 2.4, 15 + 5 * ((i * .618) % 1)
        p = c + (R_[0] * math.cos(a) + R_[1] * math.sin(a)) * l + R_[2] * (9 * math.sin(i * 1.7))
        s = .9 + .9 * ((i * .37) % 1)
        L += tourne([etoile_(s * 1.6, s * .7, "acide" if i % 3 == 0 else "coquille", 3, .5, i)], p, cadre_((math.sin(i), math.cos(i * 2), .5), (.1, .3, 1)))
    for i, (dx, dy) in enumerate(((2.6, 3.2), (-1.5, 3.6), (.6, -1.0))):          # filets de lumiere entre la paume et l'oeuf
        P = [(dx, dy, 3.0), (dx * 1.7 + 1.0, dy * .6 - 2, 6.5), tuple(c - R_[2] * 13 + R_[0] * (i - 1) * 1.6)]
        L.append(net(tube(spline(P, 12), np.interp(np.linspace(0, 1, 12), [0, .5, 1], [.05, .34, .16]), 5, M["acide"]), 0))
    return L


# ------------------------------------------------------------------ La tete
def tete_insecte():
    """Coque lisse sans bouche humaine : quatre yeux, mandibules discretes, mitre fendue."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v = Vol(E0 + (-13, -16, -17), E0 + (13, 20, 37), .26)
    w = v.new()
    w.add(ell(e(0, 2.6, 2.8), (6.9, 8.8, 8.0)))
    w.add(limb([e(0, -2.6, 2.4), e(0, -5.0, -3.6), e(0, -6.4, -9.6)], [5.6, 4.4, 2.0]), 2.4)
    w.add(limb([e(0, 3, 6.0), e(0, 7.0, 10.0)], [6.2, 4.6]), 3.0)
    w.add(mir(limb([e(3.4, 5.0, 8.0), e(7.6, 9.0, 14.5), e(10.6, 10.6, 23.0), e(9.6, 8.4, 30.5), e(5.6, 4.4, 36.0)], [3.9, 3.1, 2.4, 1.5, .2], None, ((.2, 1, 0), 1.5))), 2.0)       # mitre fendue
    w.add(limb([e(0, -6.6, 6.2), e(0, -8.8, 1.0), e(0, -9.2, -5.4), e(0, -8.0, -10.8)], [.5, .85, .75, .25]), .7)                                             # arete du masque
    w.add(mir(limb([e(1.2, -6.4, 7.0), e(4.6, -5.0, 8.2), e(7.0, .6, 11.0), e(8.8, 6.6, 15.0)], [.5, .95, .9, .4])), .8)                                         # nervures
    w.add(mir(limb([e(2.2, -8.0, -2.4), e(4.8, -5.4, -4.4), e(7.4, -.6, -5.6), e(10.6, 5.6, -4.2)], [.6, 1.25, .95, .12])), 1.2)                                  # pommettes
    w.sub(mir(limb([e(1.8, -9.2, -.6), e(4.0, -7.4, 1.3), e(5.9, -4.4, 3.4)], [.75, 1.75, .7])), .5)                                                         # quatre orbites en amande
    w.sub(mir(limb([e(1.4, -8.6, 3.4), e(2.7, -7.8, 5.0), e(3.7, -6.2, 6.8)], [.55, 1.15, .5])), .4)
    w.sub(mir(limb([e(1.2, -10.0, -6.2), e(3.1, -6.4, -7.0), e(4.6, -2.0, -7.0)], [.18, .34, .2])), .25)                                                       # joint des mandibules
    v.nu = w.D
    o = v.mesh(w.D, M["chit"], 10000)
    T = [net(tailler(o, 3.2, .42, 18, 5), 24)]
    for s in (1, -1):
        for P, R in (([(1.9, -8.55, -.55), (4.0, -6.75, 1.25), (5.7, -4.0, 3.2)], [.18, 1.42, .18]), ([(1.5, -8.1, 3.5), (2.7, -7.15, 5.0), (3.6, -5.8, 6.6)], [.14, .92, .14])):
            Q = spline([e(s * a, b, c) for a, b, c in P], 12)
            T.append(net(tube(Q, R[0] + (R[1] - R[0]) * np.sin(np.linspace(0, 1, 12) * PI) ** .75, 10, M["acide"]), 0))
            d = unit(Q[7] - Q[4])
            fr = A3(s * .25, -1.05, .15)
            fr = unit(fr - d * (fr @ d))
            u = np.cross(d, fr)
            t_ = np.linspace(-1.15, 1.15, 9)
            m = (Q[5] + Q[6]) / 2
            T.append(net(tube([m + (fr * math.cos(b) + u * math.sin(b)) * R[1] * .93 for b in t_], R[1] * .24 * np.cos(t_ * 1.3) + .02, 6, M["noirl"]), 0))                                             # pupille fendue
            T.append(net(H.blob(tuple(Q[4] + A3(s * .1, -1.0, .45) * R[1]), (R[1] * .20,) * 3, "eclat", sub=1), 0))
        # Mandibules
        T.append(net(pointe([e(s * 3.0, -5.4, -8.4), e(s * 4.9, -7.8, -10.6), e(s * 4.0, -10.4, -13.4), e(s * 1.2, -11.4, -15.6)], 1.25, .05, "chit", 14, 7, None, [.9, 1.1, .8, .04]), 18))
        T.append(net(pointe([e(s * 1.6, -7.4, -9.6), e(s * 2.6, -9.2, -11.6), e(s * 1.0, -10.2, -13.2)], .75, .04, "os", 9, 6, None, [.9, 1, .04]), 18))
        for i in range(3):
            p = e(s * (4.7 - .5 * i), -8.4 - .9 * i, -11.2 - 1.0 * i)
            T.append(net(pointe([p, A3(*p) + (-s * .9, -.3, -.5)], .34, .03, "os", 4, 5), 0))
        # Antennes couchees en arriere
        P = spline([e(s * 3.2, -4.6, 8.4), e(s * 7.0, -5.0, 14.0), e(s * 11.6, 1.5, 19.0), e(s * 14.8, 11.0, 18.5), e(s * 17.4, 20.0, 12.0)], 34)
        T.append(net(tube(P, np.interp(np.linspace(0, 1, 34), [0, .06, 1], [.85, .55, .12]), 6, M["chit"]), 24))
        for i in range(6, 31, 4):                                              # barbes
            d = unit(P[i + 1] - P[i])
            u = unit(np.cross(d, (s * .2, 0, 1)))
            l = 3.6 * math.sin(i / 34 * PI) + 1.0
            for k_ in (1, -1):
                T.append(net(pointe([P[i], P[i] + d * l * .5 + u * k_ * l * .5, P[i] + d * l * 1.1 + u * k_ * l * .75], .24, .03, "bordv", 5, 4), 0))
        # Liseres verts dans la fente de la mitre
        T.append(net(tube(spline([e(s * 2.2, 3.6, 11.0), e(s * 5.6, 7.0, 15.5), e(s * 8.2, 8.4, 23), e(s * 7.6, 6.6, 29.5)], 18), np.interp(np.linspace(0, 1, 18), [0, .5, 1], [.10, .34, .06]), 5, M["acide"]), 0))
    # Voile d'Ailleurs tendu dans la mitre
    f = lambda a, b: ((a * 2 - 1) * np.interp(b, [0, .2, .45, .75, 1], [2.0, 6.0, 9.0, 9.4, 7.8]), E0[1] + 6.2 + 3.6 * np.sin(b * 2.4) + .8 * np.abs(a * 2 - 1), E0[2] + 10.0 + 20.5 * b - 9.5 * (1 - (a * 2 - 1) ** 2) * b ** 2)
    T.append(coque(grille(f, 12, 9), "ciel2", None, tuple(E0 + (0, 60, 20)), .25, .3, .1, .1, 0, 7, 10, False, (0, 0, 0, 0), True, angle=30))
    T.append(net(H.blob(e(0, -7.6, 9.0), (.9, .55, 1.3), "acide", sub=2), 0))        # stigmate au front
    T = [tag(q, "head") for q in T]
    c = E0 + (0, 3.0, -9.0)
    for q in T:
        setV(q, c + (getV(q) - c) * 1.06)
    log("tete")
    return v, T


# ------------------------------------------------------------------ Mains a six griffes
def main_xhal(k, cote):
    """Main d'insecte : longue paume plate, cinq doigts et un sixieme en miroir du pouce."""
    s = 1 if cote == "l" else -1
    J = lambda n: A3(*j(n, 1)) * (s, 1, 1)
    c = A3(*j("hand_l")) * (s, 1, 1)
    L = []
    D_ = {}
    for d in ("index", "middle", "ring", "pinky", "thumb"):
        D_[d] = [J(d + "_0%d" % i) for i in (1, 2, 3)]
    n = unit(np.cross(D_["index"][0] - c, D_["pinky"][0] - c)) * s                      # dos de la main
    n = n if n[0] * s > 0 else -n
    lat = unit(D_["pinky"][0] - D_["index"][0])                                           # vers l'auriculaire
    p0, p1 = D_["thumb"][0], D_["thumb"][2]
    mil = c + (D_["middle"][0] - c) * .5
    ref = lambda p: p + lat * (2 * ((mil - p) @ lat) + 2.2) + n * .4                      # le pouce, de l'autre cote
    D_["sixte"] = [ref(p) + unit(D_["middle"][0] - c) * 1.0 for p in D_["thumb"]]
    v = Vol(np.minimum(c, D_["middle"][0]) - 7, np.maximum(c, D_["middle"][0]) + 7, .32)
    w = v.new()
    w.add(limb([tuple(c - unit(D_["middle"][0] - c) * 3.5), tuple(c), tuple(mil), tuple((D_["index"][0] + D_["pinky"][0]) / 2)], [2.2, 2.3, 3.0, 2.7], None, (tuple(n), .50)))
    for d in ("index", "middle", "ring", "pinky"):
        w.add(limb([tuple(mil + n * .5), tuple(D_[d][0] + n * .7)], [.7, 1.25]), .7)
    L.append(net(tailler(v.mesh(w.D, M["chair_x"], 2400), 2.0, .4, 18, 3), 26))
    for d, P in D_.items():
        P = [np.asarray(p, float) for p in P]
        court = d in ("thumb", "sixte")
        u = unit(P[2] - P[1])
        tip = P[2] + u * (3.6 if court else 5.4)                                         # phalanges trop longues
        g_ = tip + unit(u - n * .55) * (6.4 if court else 7.6)
        Q = P + [tip]
        w_ = 1.05 if court else .95
        for i in range(3):                                                                # segments a gaine, renfles aux joints
            a, b = Q[i], Q[i + 1]
            e_ = unit(b - a)
            L.append(net(tube([a - e_ * .3, a + e_ * .4, a + (b - a) * .55, b - e_ * .5, b + e_ * .25], [w_ * .75, w_ * (1.08 - .10 * i), w_ * (.74 - .06 * i), w_ * (.92 - .08 * i), w_ * .55], 8, M["chit" if i else "chair_x"]), 24))
            q = b - e_ * .1 + n * w_ * .55
            L.append(net(pointe([q, q + n * .9 - e_ * .5, q + n * 1.5 - e_ * 1.9], .42, .03, "chit", 5, 5), 0))
        L.append(net(pointe([tip - u * .9, tip + u * .8 + n * .15, (tip + g_) / 2 + n * .35, g_], .82, .02, "os", 10, 7, None, [.85, 1, .62, .02]), 20))
        L.append(net(tube([tip - u * .55, tip - u * .10], [.96, .90], 8, M["acide"]), 0))
    return [tag(q, "hand_" + cote) for q in L]


# ------------------------------------------------------------------ Elytres et ciel
def elytre(s):
    """Une aile dure, ouverte vers l'arriere : cannelee, bordee d'os, doublee de l'autre ciel."""
    A_, B_ = A3(s * 10.5, 11.5, 151.0), A3(s * 51.0, 35.0, 64.0)
    ax = unit(B_ - A_)
    n = unit(A3(s * .72, .55, .30))
    n = unit(n - ax * (n @ ax))
    e = np.cross(ax, n) * s                                                               # e : du dedans vers le dehors
    e = e if e[0] * s > 0 else -e
    Lg = np.linalg.norm(B_ - A_)
    dc = dechire(9, 3 + s, (0, .05), 0)

    def f(u, w):
        x = u * 2 - 1
        W = np.interp(w, [0, .06, .22, .50, .78, .93, 1], [4.5, 9.0, 14.0, 16.4, 13.0, 6.2, .8])
        arc_ = 7.5 * np.sin(w * PI) * -1
        dome = W * .50 * (1 - np.abs(x) ** 2.2) + .55 * np.abs(np.sin((x * 4.0 + .15 * w) * PI)) * (1 - w) ** .3
        p = A_ + ax * (Lg * w)[..., None] + e * (x * W + 4.0 * np.sin(w * PI))[..., None] + n * (dome - arc_ * .6 - 5.0 * w ** 2)[..., None]
        return p[..., 0], p[..., 1], p[..., 2]
    G = grille(f, 30, 25)
    G = G if s > 0 else G[:, ::-1]
    c = A_ + ax * Lg * .5 - n * 40
    L = [coque(G, "chitl", "os", tuple(c), 1.0, 1.0, .4, .22, -.3, 22, 26, False, (1, 1, 1, 1), True, doublure="ciel2", angle=26)]
    F = lambda u, w, h=0.0: A3(*[float(q) for q in f(np.array(u), np.array(w))]) + n * h
    # Trois veines de lumiere entre les cannelures, aiguillons sur le bord
    for x, a, b in ((.375, .10, .70), (.625, .06, .82), (.50, .30, .92)):
        P = np.array([F(x, w, 1.15) for w in np.linspace(a, b, 18)])
        L.append(net(tube(P, np.interp(np.linspace(0, 1, 18), [0, .2, 1], [.05, .42, .05]), 5, M["acide"]), 0))
    for i, w in enumerate(np.linspace(.10, .88, 8)):
        x = .99 if s > 0 else .99
        p, q = F(x, w, .4), F(x, w + .03, .4)
        o_ = unit(F(x, w) - F(.8, w))
        t_ = unit(q - p)
        l = 4.5 + 3.0 * math.sin(w * PI) + 1.5 * (i % 2)
        L.append(net(pointe([p - o_ * .6, p + o_ * l * .5 + t_ * .6, p + o_ * l + t_ * l * .55], 1.25, .04, "os", 8, 6, None, [1, .7, .03]), 18))
    q = F(.5, 1.0)                                                                         # pointe finale
    L.append(net(pointe([F(.5, .93, .4), q, q + ax * 7 - n * 2.0], 2.0, .04, "os", 9, 6, None, [1, .8, .03]), 18))
    L.append(net(tailler(H.blob(tuple(A_ + n * 1.5), (5.2, 4.6, 5.2), "chitl", sub=3), 3.0, .5), 24))
    return [tag(x, "cape", lambda P: .22 * np.clip((150 - P[:, 2]) / 95, 0, 1) ** 1.3) for x in L]


def dos_ouvert(A1):
    """Le dos beant : une nappe de ciel creuse, bordee de cotes d'os, qui coule en traine."""
    L = []
    dc = dechire(18, 12, (1.0, 13.0), 4)

    def f(u, w):
        x = u * 2 - 1
        W = np.interp(w, [0, .08, .30, .45, .70, 1], [6.5, 11.5, 14.0, 13.0, 18.0, 25.0])
        z = 151.0 - (143.0 - dc(u)) * w
        y = np.interp(w, [0, .12, .35, .50, .75, 1], [12.0, 16.5, 17.0, 17.0, 26.0, 42.0]) - 5.0 * np.abs(x) ** 2.4 * (1 - .5 * w) - 2.6 * (1 - x ** 2) * np.exp(-((w - .25) / .16) ** 2) + 2.6 * pli(x * 9.0 + 1.0) * np.clip(w * 1.6 - .5, 0, 1)
        return x * W, y, z
    q = coque(grille(f, 34, 41), "peint_ciel", "bordv", (0, -40, 95), .5, .8, .2, .14, 0, 34, 34, False, (0, 1, 1, 1), True, doublure="robe", angle=30)
    L.append(tag(croquis_ciel(q, A1, (.01, .02, .02), 62.0), "cape", lambda P: .62 * np.clip((112 - P[:, 2]) / 104, 0, 1) ** 1.3))
    F = lambda u, w: A3(*[float(a) for a in f(np.array(u), np.array(w))])
    for i in range(6):                                                                     # cotes qui se referment sur le ciel
        w = .055 + i * .072
        for s in (1, -1):
            a = F(.5 + s * .52, w)
            m, b = F(.5 + s * .36, w + .012), F(.5 + s * (.13 + .03 * (i % 2)), w + .030)
            r = 1.55 - .10 * i
            L.append(tag(net(pointe([a - (s * -1.6, 3.0, 0), a + (s * .8, 1.6, .4), m + (0, 4.4, .3), b + (0, 3.6, -.8)], r, .05, "os", 14, 7, None, [1.05, 1, .7, .03]), 20), "chest" if w < .30 else "belly"))
    for i in range(5):                                                                     # vertebres
        p = F(.5, .045 + i * .080) + A3(0, 3.0, 0)
        d = A3(0, .55, -.35)
        L.append(tag(net(pointe([p - d * 2, p + d * 3, p + d * (9 - i)], 2.0 - .16 * i, .05, "chitl", 8, 6, ((1, 0, 0), .7), [1, .8, .03]), 18), "chest" if i < 3 else "belly"))
    g = np.random.default_rng(2)
    for i in range(9):                                                                     # etoiles qui s'en detachent
        u, w = g.uniform(.12, .88), g.uniform(.10, .80)
        p = F(u, w) + A3(0, g.uniform(2.0, 6.0), 0)
        r = g.uniform(1.2, 2.6)
        t = "chest" if w < .3 else "cape"
        for x in tourne([etoile_(r, r * .28, "acide", 4, .22)], p, cadre_((g.normal() * .3, 1, g.normal() * .3))):
            L.append(tag(x, t, .3) if t == "cape" else tag(x, t))
    return L


def champion9():
    reset()
    rig("Manny")
    S_ = lambda c, **k: (c, dict(soie=1, **k))
    mats3(chit=((.050, .026, .092), dict(laque=1)), chitl=((.082, .034, .138), dict(laque=1)), chair_x=((.130, .082, .170), dict(rough=.42, edge=1.6, scale=.06, ao=5, bump=.08, cavity=.9)), noirl=((.012, .010, .018), dict(laque=1)),
          robe=S_((.022, .016, .052)), voile=S_((.030, .019, .072)), violetx=S_((.076, .024, .135)), mauve=S_((.150, .058, .205)), bordv=S_((.215, .120, .285)), peint_ciel=S_((.012, .020, .022)), ciel2=S_((.012, .020, .022)),
          os=((.440, .390, .275), dict(rough=.48, edge=1.5, scale=.07, ao=6, bump=.10, cavity=.95)), acide=(ACIDE, dict(glow=1)), eclat=((1.0, 1.0, 1.0), dict(glow=1)))
    A1, G1 = ailleurs()
    ia, ig = image_("ailleurs_c", A1), image_("ailleurs_g", G1)
    carte("peint_ciel", ia, ig, 62.0, None, (.2, .1))
    carte("ciel2", ia, ig, 44.0, None, (.45, .3))
    M["ciel2"].diffuse_color = (.05, .16, .05, 1)
    brode("violetx", "ecailles", 5.0, (.165, .070, .240), None, .0, .60)
    bd.PLANS.clear()
    bd.PLANS.update(robe=6.0, violetx=5.0, mauve=5.0, chitl=4.2)
    o = []
    k = Chair(o, "homme", {"chest": .90, "clav": .95, "neck": .80, "spine": .74, "upper": .80, "fore": .80, "mi": .82, "thigh": .86, "shin": .86})
    v, T = tete_insecte()
    tv, D = k.vt, k.T
    # Cou annele
    for i in range(5):
        z = 149.5 + i * 2.7
        r = 6.4 - .22 * i
        q = net(lathe([(r * .80, z - 1.7), (r, z - .9), (r * 1.04, z + .2), (r * .84, z + 1.6)], 20, M["chit" if i % 2 else "chitl"], "anneau", cap=False), 22)
        setV(q, getV(q) + (0, 1.6 - .10 * i, 0))
        T.append(tag(q, "neck"))
    # Tunique, abdomen de plaques, robe
    o.append(tag(coque(enroule(tv, D, (0, -1, 70), (0, -1, 170), np.linspace(-PI, PI, 48, endpoint=False)[None], (np.linspace(147, 96, 13)[:, None] - 70) / 100, .2, 34, 1.2, True), "robe", None, (0, -1, 122), .5, .4, .1, .1, 0, 42, 12, True, (0, 0, 0, 0), True, angle=24), "auto"))
    for i in range(5):                                                                     # plaques du ventre : elles se chevauchent
        z0 = 130.0 - i * 6.6
        u, w = np.linspace(-1, 1, 25)[None], np.linspace(0, 1, 6)[:, None]
        Z = z0 - (8.2 + 2.2 * np.exp(-(u / .30) ** 2)) * w + 2.0 * np.abs(u) ** 2 - .5 * w * np.abs(u)
        G = enroule(tv, D, (0, -1, 70), (0, -1, 170), u * (1.28 - .06 * i), (Z - 70) / 100, .9 + 1.4 * w, 34, .9)
        o.insert(0, tag(coque(G, "chitl" if i % 2 == 0 else "chit", "bordv", (0, -1, z0), .7, .6, .24, .14, -.3, 24, 6, False, (0, 1, 1, 1), angle=22), "belly"))
    for i in range(4):                                                                     # lueur entre les plaques
        for s in (1, -1):
            P = [tv.onto(D, [(s * x, 0, 128.4 - i * 6.6 - dz)], (0, -1, 0), 3.7)[0] for x, dz in ((1.0, 3.9), (3.6, 2.4), (6.6, 1.0))]
            o.append(tag(net(tube(spline(P, 9), np.interp(np.linspace(0, 1, 9), [0, .4, 1], [.10, .45, .05]), 5, M["acide"]), 0), "belly"))
    ch = dechire(30, 6, (0, 9.0), 5)
    ourl = lambda a: ch((np.asarray(a) / TAU) % 1)
    o.append(jupe([(9.6, 101), (12.6, 88), (16.4, 62), (20.6, 32), (27.0, 4.5)], 14, 2.4, "robe", None, squash=.86, y=-.6, seed=3, ep=.45, bord=1.0, n=20, m=88, doublure="mauve", ourlet=ourl, wave=.42, nv=20))
    ch2 = dechire(24, 9, (0, 11.0), 6)
    o.append(jupe([(10.6, 102), (14.6, 90), (19.4, 70), (24.0, 44)], 11, 2.2, "violetx", "bordv", ouvert=1.0, centre=.0, squash=.86, y=-.6, seed=8, ep=.45, bord=.9, n=16, m=80, doublure="robe", ourlet=lambda a: ch2((np.asarray(a) / TAU) % 1) * 1.2, wave=.40, nv=16))
    # Tablier de prophete, signe des deux portes
    c3 = dechire(12, 5, (0, 6.0), 2)
    tx = lambda u, w: (u * 2 - 1) * (5.4 + 3.4 * w)
    ty = lambda u, w: -13.6 - 1.0 * np.clip(w * 4, 0, 1) - 11.5 * w + 2.6 * np.abs(u * 2 - 1) ** 2 + .8 * pli(u * TAU * 1.5) * w
    tz = lambda u, w: 101.5 - (80 - c3(u)) * w
    o.append(pan(lambda u, w: (tx(u, w), ty(u, w), tz(u, w)), "mauve", "bordv", 26, 19, .5, .9, (0, 40, 80), "skirt", .36, (0, 1, 1, 1), "robe", (.7, .3), 18, 24))
    pt = lambda x, w, h=1.7: A3(x, float(ty(np.array(.5 + x / (2 * (5.4 + 3.4 * w))), np.array(w))) - h, 101.5 - 78 * w)
    sk = lambda P: .36 * np.clip((101 - P[:, 2]) / 80, 0, 1) ** 1.4
    for s in (1, -1):                                                                      # deux arcs qui se font face, un oeil entre eux
        for a, h, r in ((1.0, 1.0, .46), (1.75, .62, .28)):
            P = [pt(s * (1.6 * a + 2.2 * a * (1 - t * t)) * .86, .36 + t * .105 * h) for t in np.linspace(-1, 1, 15)]
            o.append(tag(net(tube(P, np.interp(np.linspace(0, 1, 15), [0, .5, 1], [.05, r, .05]), 5, M["acide"]), 0), "skirt", sk))
    o.append(tag(net(tube([pt(0, .30), pt(0, .36), pt(0, .42)], [.05, .85, .05], 6, M["acide"]), 0), "skirt", sk))
    for i in range(4):
        o.append(tag(net(tube([pt(-1.6 + .3 * i, .56 + i * .055), pt(0, .575 + i * .055), pt(1.6 - .3 * i, .56 + i * .055)], [.05, .30, .05], 5, M["acide"]), 0), "skirt", sk))
    # Ceinture : anneau d'os et graines pendues
    o.append(bague(tv, D, 100.5, 1.9, .8, .5, "chitl", "os", 1.7, .9, t="pelvis", bord=.45))
    p = tv.onto(D, [(0, 0, 100.0)], (0, -1, 0), 3.8)[0]
    o += [tag(q, "pelvis") for q in tourne([couronne(2.6, 4.2, .7, "os", 20, .3)] + [pointe([(math.cos(a) * 3.8, math.sin(a) * 3.8, 0), (math.cos(a) * 5.4, math.sin(a) * 5.4, .2), (math.cos(a) * 7.4, math.sin(a) * 7.4, -.4)], .85, .03, "os", 6, 5, None, [1, .7, .03]) for a in np.linspace(0, TAU, 7)[:6]], p, cadre_((0, -1, .1)))]
    o += [tag(q, "pelvis") for q in cabochon(tuple(p + A3(0, -.2, 0)), 2.4, 2.4, "acide", None, (0, -1, .1), 1.0, 14)]
    g = np.random.default_rng(7)
    for i, (x, y) in enumerate(((-13.0, -9.0), (-14.6, -6.4), (-15.6, -3.4), (13.8, -8.2))):
        l = (11, 16, 9, 13)[i]
        P = [(x, y, 99.5), (x * 1.06, y * 1.10, 99.5 - l * .6), (x * 1.08, y * 1.12, 99.5 - l)]
        o.append(tag(net(tube(spline(P, 8), .22, 4, M["os"]), 24), "pelvis", .10))
        q = A3(*P[-1])
        o += [tag(net(H.blob(tuple(q - (0, 0, 2.0)), (1.6, 1.6, 2.4), "chitl", sub=2), 20), "pelvis", .10), tag(net(tube([q - (0, 0, 3.4 - .1), q - (0, 0, 2.7)], [1.2, 1.62], 8, M["acide"]), 0), "pelvis", .10)]
    # Capuchon retombe : draperie en rond autour du col
    def capuche(u, w):
        a = TAU * u
        av = .5 + .5 * np.cos(a)
        d_ = dcap(u)
        plis_ = (pli(w * TAU * 2.5 - 2.6 * av + .9 * np.sin(a) + .35 * np.sin(a * 3 + 1)) - .3) * np.clip(w * 5, 0, 1)
        r = 7.8 + 13.2 * w ** .9 + 1.55 * plis_ * (1 - .45 * w) + .7 * pli(a * 6 + w * 3) * w
        return np.sin(a) * r * 1.04, 1.8 - np.cos(a) * r * (.84 + .06 * w), 162.0 - 5.5 * av - 16.0 * w ** 1.15 - 8.0 * av ** 2 * w - (d_ + 5.0 * np.clip(-np.sin(a), 0, 1)) * w ** 3 + 1.0 * plis_ + .8 * np.sin(a * 3 + 1) * w
    dcap = dechire(26, 13, (0, 4.0), 2)
    o.append(tag(coque(grille(capuche, 25, 97)[:, :-1], "voile", "bordv", (0, 1.5, 130), .7, .8, .24, .16, 0, 84, 23, True, (0, 1, 0, 0), True, doublure="violetx", angle=24), "auto"))
    fb = A3(*[float(q) for q in capuche(np.array(0.0), np.array(.52))]) + (0, -2.6, 0)
    o += [tag(q, "chest") for q in cabochon(tuple(fb), 2.3, 3.0, "acide", "os", (0, -1, .25), 1.1, 14, .75)]
    for s in (1, -1):                                                                      # griffes qui ferment la fibule
        o.append(tag(net(pointe([tuple(fb + (s * 2.4, .2, 2.1)), tuple(fb + (s * 5.0, -.8, 1.1)), tuple(fb + (s * 5.4, -1.4, -2.9)), tuple(fb + (s * 2.8, -1.6, -5.9))], 1.0, .04, "os", 10, 6, None, [1, .9, .6, .03]), 18), "chest"))
    # Bras : plaques fines, coude en eperon, avant-bras de chitine
    for c_ in ("l", "r"):
        k.membre(fourreau(k.b, k.a, (-.02, 1.05), ([0, .5, 1.05], [4.0, 4.6, 5.0]), "robe", None, 4, .25, 16, 30, seed=4, nv=14), "auto", c_)
        for t0, t1, r0, r1 in ((.52, .86, 6.0, 7.4), (.28, .58, 5.3, 6.5), (.08, .34, 4.7, 5.7)):
            if c_ == "l":
                k.membre(fourreau(k.b, k.a, (t0, t1), ([t0, t1], [r0, r1]), "chit", "bordv", 0, 0, 6, 26, .7, .7, (1, 0), dos=True, nv=5), "upperarm_l", c_)
        k.membre(fourreau(k.c, k.b, (-.04, 1.0), ([-.04, .10, .45, .78, 1.0], [2.6, 2.7, 3.7, 4.5, 4.4]), "chit", None, 0, 0, 14, 24, .5, .3, (0, 0), nv=12), "auto", c_)
        d_, f_, l_ = repere(k.c, k.b)
        ext = unit(A3(.55, .80, -.10))
        ext = unit(ext - d_ * (ext @ d_))
        k.membre(net(pointe([k.b - d_ * 3.0 + ext * 2.6, k.b + d_ * 1.0 + ext * 6.0, k.b + d_ * 7.0 + ext * 9.5, k.b + d_ * 14.0 + ext * 9.0], 2.3, .05, "os", 13, 7, None, [.9, 1, .6, .03]), 18), "lowerarm_l", c_)
        for i in range(4):
            p = k.c + (k.b - k.c) * (.24 + .16 * i) + ext * (3.2 + .35 * i)
            k.membre(net(pointe([p - ext * .6, p + ext * 1.8 + d_ * .8, p + ext * 3.0 + d_ * 3.4], .95, .03, "os", 7, 6, None, [1, .7, .03]), 18), "lowerarm_l", c_)
        for sg in (1, -1):                                                                  # veines
            u = unit(f_ * sg + l_ * .3)
            P = [k.c + (k.b - k.c) * t + u * r_ for t, r_ in ((.10, 3.0), (.35, 3.75), (.62, 4.45), (.86, 4.85))]
            k.membre(net(tube(spline(P, 14), np.interp(np.linspace(0, 1, 14), [0, .4, 1], [.05, .32, .05]), 5, M["acide"]), 0), "lowerarm_l", c_)
        o += main_xhal(k, c_)
    # Manche droite, large et noire, qui pend jusqu'a la cuisse
    manche_cour(k, "voile", "bordv", "violetx", (7.0, 8.4, 10.6, 13.5), 30, (-.42, 1.16), 6, 1.0, 1.0, None, 8, "r")
    k.membre(fourreau(k.b, k.a, (-.12, 1.10), ([-.12, .3, .8, 1.10], [8.4, 8.6, 9.4, 4.5]), "voile", None, 6, .9, 18, 44, fronce=((.30, .20, 24, .7),), seed=6, nv=16), "auto", "r")
    # Manches fendues qui trainent sous l'avant-bras
    for c_, sd, l_ in (("l", 4, 46),):
        dm = dechire(12, sd, (0, 8.0), 2)
        a_, b_ = k.b + (k.a - k.b) * .42, k.b + (k.c - k.b) * .90
        def f(u, w, dm=dm, l_=l_):
            p = a_ + (b_ - a_) * u[..., None]
            lg = (8 + (l_ - dm(u)) * np.sin(np.clip(u * .85 + .15, 0, 1) * PI * .62) ** .8) * w
            q = p + A3(.5, .55, 0) * (3.6 * np.sin(w * PI * .5) + 1.6 * pli(u * 11 + 1) * w)[..., None] + A3(0, .12, -1) * lg[..., None] - (b_ - a_) * (.10 * w)[..., None]
            return q[..., 0], q[..., 1], q[..., 2]
        k.membre(coque(grille(f, 16, 21), "violetx", "bordv", tuple(k.b + (-30, -20, 0)), .45, .7, .2, .14, 0, 20, 14, False, (0, 1, 1, 1), True, doublure="mauve", angle=24), "lowerarm_l", c_)
        k.membre(fourreau(k.b, k.a, (-.10, .16), ([-.10, .03, .16], [5.6, 6.0, 6.2]), "violetx", "bordv", 3, .3, 6, 28, .5, .5, (1, 1), dos=True, seed=sd, nv=5), "lowerarm_l", c_)
    # Epaule gauche : carapace a cornes, couvee luisante. Epaule droite : carapace simple.
    for c_, gr in (("l", 1.0), ("r", .82)):
        S = k.a + A3(-1.5, 0, 1.0)
        for i, (dx, dz, L_, w_, cb) in enumerate(((-1.0, 0, 26, 14.0, -.50), (-2.0, 3.6, 24, 12.5, -.36), (-3.2, 6.6, 21, 10.0, -.10))[:3 if c_ == "l" else 2]):
            d = unit(A3(1, -.04, (-.62, -.22, .22)[i]))
            k.membre(petale(S + A3(dx, 0, dz), d, unit(A3(-d[2], 0, d[0])), L_ * gr, w_ * gr, "chitl" if i != 1 else "chit", "os" if i == 2 else "bordv", cb, .9, .46, 13, 12, .7), "pad_l", c_)
        if c_ == "l":
            for (x, y, z), P, r in (((8, -5, 9), (18, -8, 21), 2.4), ((9, 2, 10), (23, 4, 29), 3.1), ((6, 9, 9), (15, 15, 23), 2.2)):       # cornes
                a_, b_ = S + A3(x, y, z), S + A3(*P)
                k.membre(net(pointe([a_, (a_ + b_) / 2 + (2.4, 0, -1.0), b_, b_ + (-2.6, 0, 4.0)], r, .05, "os", 14, 7, None, [1, .85, .5, .03]), 18), "pad_l", "l")
            r_ = np.random.default_rng(8)
            c0 = S + A3(9.5, -7.5, 5.0)
            k.membre(net(tailler(H.blob(tuple(c0), (6.6, 5.6, 4.2), "chair_x", sub=3), 2.6, .5), 24), "pad_l", "l")
            for i in range(12):                                                              # la couvee
                a, q_ = i * 2.4, .30 * math.sqrt(i)
                p = c0 + A3(math.cos(a) * math.sin(q_ * 1.35) * 6.8, -1.2 + math.sin(a) * math.sin(q_ * 1.35) * 5.8, math.cos(q_ * 1.35) * 4.6)
                rr = 1.95 - .08 * i + r_.uniform(-.2, .2)
                k.membre(net(H.blob(tuple(p), (rr, rr, rr * 1.15), "acide" if i % 4 != 3 else "chair_x", sub=2), 0 if i % 4 != 3 else 20), "pad_l", "l")
    # Elytres, dos ouvert, lambeaux flottants
    o += elytre(1) + elytre(-1) + dos_ouvert(A1)
    for i, (P, w_, m_, vr) in enumerate((
            ([(12, 12, 147), (21, 21, 142), (31, 27, 128), (43, 27, 121), (55, 22, 126), (64, 24, 133)], 4.2, "violetx", 1.6),
            ([(-12, 12, 147), (-20, 22, 140), (-30, 30, 124), (-41, 34, 112), (-54, 31, 110), (-64, 34, 117)], 4.6, "mauve", -1.4),
            ([(13, 5, 99), (21, 9, 86), (31, 12, 66), (43, 9, 53), (55, 12, 54)], 4.4, "mauve", -1.3),
            ([(-13, 4, 99), (-20, 6, 82), (-28, 9, 62), (-40, 7, 46), (-52, 11, 44)], 4.8, "violetx", 1.5))):
        d6 = np.random.default_rng(20 + i)
        lg = np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, 12), np.r_[.7, 1, 1.05, 1.0 + d6.uniform(-.15, .15, 5), .85, .62, .40, .06])
        o.append(ruban(P, w_, m_, "bordv", (0, .4, 1) if i < 2 else (0, 1, .3), "cape", .75, .35, .5, 40, lg, vr))
    # Jambes et pieds a deux ergots, a peine visibles
    F = chausse(k, "chit", "noirl", 30, 0, 1.0, True)
    for x in (-1.6, 1.4):
        p = A3(k.e[0] + x, k.e[1] - 6.6, 2.2)
        k.membre(net(pointe([p, p + (x * .3, -3.4, 1.0), p + (x * .6, -7.4, -1.6)], 1.3, .04, "os", 8, 6, None, [1, .8, .03]), 18), "foot_l")
    o += [to_hand(q, -1) for q in oeuf()]
    log("corps")
    return o, T


if __name__ == "__main__":
    if sys.argv[-1].startswith("arme"):
        voir_arme(oeuf, 9, 1.35)
        log("FINI")
    else:
        principal(globals())
