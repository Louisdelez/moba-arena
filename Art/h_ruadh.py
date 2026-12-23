"""Ruadh, le Renard des Foires : renard roux du Vieux-Rouvre, gilet a carreaux, cartes truquees et canne-epee (voir CHAMPIONS_60.md, 54).

Lancer : pool.ps1 'h_ruadh:croquis54' | 'h_ruadh:champion54' | 'h_ruadh:arme54'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot50 import *

brancher(sys.modules[__name__])
_coque = bd._coque

POMME = (.55, 1.0, .20)
ROUX, BRULE, BRAISE_, CREME, NOIR = A3(.560, .155, .026), A3(.250, .058, .018), A3(.760, .270, .055), A3(.860, .760, .610), A3(.028, .020, .022)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    acier_("laiton_a", (.560, .320, .085), rough=.27, lo=.50, hi=1.5)
    acier_("bronze", (.160, .090, .044), rough=.38)
    acier_("acier_n", (.046, .052, .050), rough=.32)
    acier_("acier_t", (.500, .530, .490), rough=.18, lo=.80, hi=1.28)
    acier_("etain", (.290, .300, .290), rough=.36, lo=.5, hi=1.5)
    braise_("pomme_a", (.300, 1.0, .055))
    braise_("pomme_b", (.640, 1.0, .300))
    mk("ronce", (.150, .058, .022), .30, 0.0, lo=.5, hi=2.0, edge=1.5, scale=.07, ao=4, bump=.05, cavity=.9, genre=None)
    mk("cuir_r", (.110, .050, .028), .5, 0.0, lo=.6, hi=1.9, edge=1.7, scale=.08, ao=4, bump=.08, cavity=.9, genre=None)
    mk("carte", (.800, .730, .590), .5, 0.0, lo=.80, hi=1.15, edge=1.0, scale=.15, ao=4, bump=.02, cavity=.9, genre=None)
    mk("carte_r", (.560, .040, .024), .5, 0.0, lo=.7, hi=1.3, edge=.8, scale=.15, ao=3, bump=.0, cavity=.6, genre=None)
    mk("carte_n", (.030, .026, .030), .5, 0.0, lo=.7, hi=1.6, edge=.8, scale=.15, ao=3, bump=.0, cavity=.6, genre=None)
    mk("carte_v", (.080, .260, .036), .5, 0.0, lo=.7, hi=1.4, edge=.8, scale=.15, ao=3, bump=.0, cavity=.6, genre=None)
    if "echarpe" not in M:
        mk("echarpe", (.200, .480, .040), .7, 0.0, lo=.55, hi=1.5, edge=1.2, scale=.08, ao=5, bump=.08, cavity=.9, genre=None)
    for n, c in (("laiton_a", (.68, .46, .16)), ("bronze", (.25, .16, .09)), ("acier_n", (.12, .13, .13)), ("acier_t", (.72, .75, .71)), ("etain", (.45, .46, .45)), ("pomme_a", (.48, .95, .18)), ("pomme_b", (.75, 1, .45)), ("ronce", (.28, .13, .06)), ("cuir_r", (.20, .10, .06))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ Cartes
def forme_enseigne(k, n=9):
    """Contour d'une enseigne, haute de 2 environ : pique, coeur, carreau, trefle."""
    if k == "carreau":
        return [(0, 1.05), (-.72, 0), (0, -1.05), (.72, 0)]
    t = np.linspace(0, PI, n)
    if k in ("coeur", "pique"):
        P = [(-16 * math.sin(a) ** 3 / 17, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 15) for a in np.linspace(0, TAU, 19)[:-1]]
        return P if k == "coeur" else [(-x * .92, -y * .85 + .20) for x, y in P[:9]] + [(.10, -.62), (.38, -1.05), (-.38, -1.05), (-.10, -.62)][::1] + [(-x * .92, -y * .85 + .20) for x, y in P[10:]]
    L = []
    for cx, cy, a0 in ((.50, -.22, -2.2), (0, .55, -.62), (-.50, -.22, .95)):
        L += [(cx + .44 * math.cos(a0 + q), cy + .44 * math.sin(a0 + q)) for q in np.linspace(0, 1.44 * PI, 7)]
    return L[:21] + [(-.10, -.40), (-.36, -1.05), (.36, -1.05), (.10, -.40)]


def enseigne_(k, c, u, w, n, r, mat, h=.10):
    """Une enseigne posee a plat : centre c, haut w, droite u, normale n."""
    P = forme_enseigne(k)
    c, u, w, n = np.asarray(c, float), unit(u), unit(w), unit(n)
    m = len(P)
    V = [c + u * x * r + w * y * r + n * h for x, y in P] + [c + u * x * r + w * y * r - n * h * .2 for x, y in P]
    a = sum(P[i][0] * P[(i + 1) % m][1] - P[(i + 1) % m][0] * P[i][1] for i in range(m))
    s = 1 if a * (np.cross(u, w) @ n) > 0 else -1
    F = [tuple(range(m))[::s]] + [(i, i + m, (i + 1) % m + m, (i + 1) % m)[::s] for i in range(m)]
    return net(mesh("enseigne", np.array(V), F, M[mat]), 0)


def carte_(c, u, w, k="pique", s=1.0, courbe=.12, dos=False):
    """Une carte a jouer un peu cintree, coins casses ; au dos, un losange vert et un filet."""
    c, u, w = np.asarray(c, float), unit(u), unit(w)
    n = np.cross(u, w)
    X_, Y_ = 2.5 * s, 3.7 * s
    P = [(-X_ + .5, -Y_), (X_ - .5, -Y_), (X_, -Y_ + .5), (X_, Y_ - .5), (X_ - .5, Y_), (-X_ + .5, Y_), (-X_, Y_ - .5), (-X_, -Y_ + .5)]
    f = lambda x, y, h: c + u * x + w * y + n * (h - courbe * (x / X_) ** 2 * X_)
    V = [f(0, -Y_, .07), f(0, Y_, .07)] + [f(x, y, .07) for x, y in P] + [f(0, -Y_, -.07), f(0, Y_, -.07)] + [f(x, y, -.07) for x, y in P]
    H1, H2 = (0, 3, 4, 5, 6, 1), (1, 7, 8, 9, 2, 0)
    F = [H1, H2] + [tuple(q + 10 for q in H1[::-1]), tuple(q + 10 for q in H2[::-1])]
    T_ = [2, 0, 3, 4, 5, 6, 1, 7, 8, 9]
    F += [(T_[i] + 10, T_[(i + 1) % 10] + 10, T_[(i + 1) % 10], T_[i]) for i in range(10)]
    L = [net(mesh("carte", np.array(V), F, M["carte"]), 0)]
    m_ = "carte_r" if k in ("coeur", "carreau") else "carte_n"
    a = -1 if dos else 1
    if dos:
        L += [enseigne_("carreau", c - n * .10, -u, w, -n, 1.9 * s, "carte_v", .04), enseigne_("carreau", c - n * .15, -u, w, -n, .9 * s, "carte", .04)]
    L.append(enseigne_(k, c + n * .09, u, w, n, 1.15 * s, m_, .05))
    for q in (1, -1):
        L.append(enseigne_(k, f(-q * (X_ - .75 * s), q * (Y_ - 1.0 * s), .08), u * q, w * q, n, .46 * s, m_, .05))
    return L


# ------------------------------------------------------------------ L'arme
def canne_epee():
    """Canne de bonimenteur : boule de verre pomme en pommeau, roue de foire en garde, lame gravee des quatre enseignes."""
    L = []
    # Pommeau : la boule de cristal du voyant
    c = A3(0, 0, -17.0)
    L += [net(H.blob(tuple(c), (3.9, 3.9, 3.9), "pomme_a", sub=4), 0), net(H.blob(tuple(c + (1.2, -2.6, 1.6)), (.9, .9, .9), "pomme_b", sub=2), 0)]
    for i in range(5):
        a = i * TAU / 5 + .3
        d = A3(math.cos(a), math.sin(a), 0)
        L.append(net(tube(spline([d * 1.6 + (0, 0, -11.6), d * 3.7 + (0, 0, -13.4), d * 4.25 + (0, 0, -16.6), d * 3.3 + (0, 0, -19.6)], 9), np.interp(np.linspace(0, 1, 9), [0, .5, 1], [.85, .70, .12]), 6, M["laiton_a"]), 18))
    bagues(L, [(-11.6, 1.5, 2.7), (-9.6, .5, 2.2)], "laiton_a")
    poignee(L, -9.0, 9.0, 1.75, "ronce", "laiton_a", 2.2, .55)
    bagues(L, [(9.8, 1.2, 2.7)], "laiton_a")
    # Garde : une roue de foire, huit rayons, huit lampions
    g_ = A3(0, 0, 13.0)
    a = np.linspace(0, TAU, 41)
    ex = .62                                                                     # ecrasee : la main passe derriere
    L.append(net(tube(g_ + np.stack([np.cos(a) * 9.2 * ex, np.sin(a) * 9.2, 0 * a], 1), 1.0, 7, M["laiton_a"]), 22))
    L.append(net(tube(g_ + np.stack([np.cos(a) * 5.6 * ex, np.sin(a) * 5.6, 0 * a], 1), .50, 6, M["bronze"]), 22))
    for i in range(8):
        b = i * TAU / 8 + PI / 8
        d = A3(math.cos(b) * ex, math.sin(b), 0)
        L.append(net(tube([g_ + d * 1.8, g_ + d * 8.8], [.62, .42], 6, M["bronze"]), 22))
        L.append(net(H.blob(tuple(g_ + d * 10.6 + (0, 0, .3)), (1.05, 1.25, 1.05), "pomme_b" if i % 2 else "carte_r", sub=2), 0))
        L.append(net(tube([g_ + d * 9.2, g_ + d * 10.0], [1.05, .85], 7, M["laiton_a"]), 22))
    L.append(tournage((0, 0, 11.0), [(2.6, 0), (3.6, 1.0), (3.6, 3.0), (2.8, 4.4), (2.4, 7.0), (0, 7.0)], "laiton_a", 14, (0, 0, 1), 18))
    # Virole : le bois de la canne, encore attache a la lame
    L.append(net(tube([(0, 0, 17.5), (0, 0, 24.5), (0, .1, 31.0)], [2.5, 2.35, 2.15], 9, M["ronce"]), 16))
    bagues(L, [(18.8, .9, 2.95), (24.6, .7, 2.75), (30.6, 1.1, 2.75)], "laiton_a")
    for s in (1, -1):
        L += [net(q, 16) for q in cabochon((s * 2.35, 0, 21.7), 1.1, 1.5, "pomme_a", "laiton_a", (s, 0, 0), .6, 10, .32)]
    # Lame : fine, un tranchant, un dos de laiton ajoure
    C = [(0, 0, 31), (0, -.3, 55), (0, -.2, 82), (0, .8, 106), (0, 3.2, 126)]
    L += tranche(C, [(0, 2.2), (.12, 2.7), (.5, 2.5), (.82, 1.9), (1, 0)], [(0, 2.4), (.10, 3.8), (.45, 4.0), (.80, 3.6), (.93, 2.0), (1, 0)], [(0, 1.7), (.4, 1.45), (.85, .95), (1, .06)],
                 [(-1, .04, "acier_t"), (-.52, .60, "acier_n"), (-.02, 1.0, "pomme_a"), (.14, .98, "acier_n"), (.46, 1.05, "laiton_a"), (.78, .85, "laiton_a"), (1, .30, None)], 44, angle=13)
    S = spline(C, 70)
    T = unit(np.gradient(S, axis=0))
    N = np.cross(T, (1, 0, 0))
    X_ = lambda i: float(np.interp(i / 69, [0, .4, .85, 1], [1.7, 1.45, .95, .06]))
    for i, k in zip((9, 19, 29, 39), ("pique", "coeur", "trefle", "carreau")):       # les quatre enseignes, incrustees
        for s in (1, -1):
            p = S[i] - N[i] * 1.55
            L.append(enseigne_(k, p + A3(s * X_(i) * .86, 0, 0), N[i] * s, T[i], (s, 0, 0), 1.6, "laiton_a", .24))
    for i in (12, 24, 36, 48):                                                     # petites dents du dos, comme une roue de loterie
        w = float(np.interp(i / 69, [0, .12, .5, .82, 1], [2.2, 2.7, 2.5, 1.9, 0]))
        L.append(net(pointe([S[i] + N[i] * (w - .8), S[i] + N[i] * (w + 1.2) + T[i] * .5, S[i] + N[i] * (w + 2.0) + T[i] * 2.6], 1.15, .05, "laiton_a", 6, 6, None, [1, .75, .04]), 14))
    # Ruban a la garde
    for i, (y, l) in enumerate(((-7.0, 17), (-6.0, 12))):
        P = [(0, y, 12.0), (1.4 * (-1) ** i, y - 4.0, 9.0), (-1.0, y - 5.5 + 2 * i, 9.0 - l * .5), (1.4 * (-1) ** i, y - 8.0, 9.0 - l)]
        L.append(net(ruban(P, 1.35, "echarpe", None, (1, 0, 0), "auto", 0, .28, .2, 12, [.6, 1, 1.05, .8], vrille=[0, .5, -.3, .6], dehors=(0, 20, 10)), 20))
    return L


arme_seule = canne_epee


# ------------------------------------------------------------------ La tete
SOURIRE = spline([(-3.9, -6.0, -5.5), (-2.3, -10.4, -5.75), (-.9, -14.2, -5.65), (0, -15.6, -5.35), (1.0, -14.2, -5.65), (2.5, -10.4, -5.45), (4.3, -6.8, -4.0), (5.9, -4.6, -1.9), (6.3, -3.8, -.8)], 64)


def pelage_renard(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    c = np.tile(ROUX, (len(p), 1))
    c = melange(c, BRULE, sstep(2.4, .2, x) * sstep(3.0, 7.5, z) * .55)               # raie sombre du front
    c = melange(c, BRAISE_, sstep(1.0, 3.0, z) * sstep(2.4, 5.0, x) * sstep(4, -3, y) * .55)
    lig = np.interp(y, [-16, -11, -7, -3, 2, 6], [-4.0, -3.7, -2.6, -1.9, -2.6, -4.5])
    c = melange(c, CREME, sstep(.35, -.45, z - lig) * sstep(7, 3, y))                  # museau et joues clairs
    d = np.min([seg2(x, z, a, b)[0] - w for a, b, w in (((1.7, .5), (3.2, .9), 1.35), ((3.2, .9), (6.0, 2.2), 1.15))], 0)
    c = melange(c, NOIR * 1.4, sstep(5, 1, y) * sstep(.40, -.30, d) * .95)               # khol
    d = seg2(y, z, (-5.8, -.6), (-11.0, -3.1))[0] - .40
    c = melange(c, BRULE * .55, sstep(.55, -.1, d) * sstep(-4.5, -5.5, y) * (x > .7))   # trait du larmier au museau
    d = seg2(x, z, (1.9, 4.2), (5.0, 4.8))[0] - .55
    c = melange(c, CREME * .95, sstep(3, 0, y) * sstep(.35, -.25, d))                   # sourcils
    q = np.stack([p[:, 0], p[:, 1], p[:, 2]], 1)
    d = np.min(np.linalg.norm(q[:, None] - SOURIRE[None], axis=2), 1)
    return melange(c, NOIR * .7, sstep(.80, .42, d))


def tete_renard():
    """Crane etroit, museau long et fin, joues en pointe, grandes oreilles ; le coin gauche de la bouche remonte."""
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    v = Vol(E0 + (-13, -21, -15), E0 + (13, 15, 13), .20)
    w = v.new()
    w.add(ell(e(0, 3.0, 1.6), (7.5, 8.4, 6.8)))
    w.add(limb([e(0, -1.6, -1.0), e(0, -8.6, -2.9), e(0, -15.4, -4.2)], [5.0, 2.75, 1.35]), 2.8)
    w.add(limb([e(0, .8, -5.2), e(0, -6.6, -6.6), e(0, -13.2, -6.3)], [4.2, 2.1, 1.05]), .9)
    w.add(mir(ell(e(5.0, .8, -3.2), (3.5, 4.0, 3.6))), 2.4)
    w.add(mir(limb([e(1.2, -6.0, 2.6), e(3.8, -5.6, 3.5), e(7.0, -1.4, 3.6)], [.7, 1.15, .7])), 1.0)
    w.add(ell(e(4.7, -3.9, -3.0), (1.6, 1.4, 1.2)), 1.4)                               # la joue qui se releve sur le sourire
    w.sub(mir(ell(e(3.55, -6.7, 1.0), (2.35, 2.5, 1.55))), .6)
    global SOURIRE                                                                 # la ligne du sourire se pose sur le museau, exactement
    P = []
    for s, y_, z_ in ((-1, -5.9, -4.7), (-1, -8.4, -5.0), (-1, -10.8, -5.15), (-1, -13.2, -5.25), (0, -15, -5.3), (1, -13.2, -5.25), (1, -10.8, -5.0), (1, -8.4, -4.4), (1, -6.7, -3.5), (1, -5.5, -2.4), (1, -4.6, -1.3)):
        Q = E0 + (np.array([(s * q, y_, z_) for q in np.linspace(.2, 9, 90)]) if s else np.array([(0, q, z_) for q in np.linspace(-9, -18, 90)]))
        P.append(Q[int(np.argmax(np.ravel(v.at(w.D, Q)) > 0))] - E0)
    SOURIRE = spline(np.array(P), 64)
    w.sub(limb([tuple(E0 + q) for q in SOURIRE[::4]], [.14] + [.46] * 13 + [.40, .20]), .28)
    v.nu = w.D
    o = v.mesh(w.D, M["crin"], 9500)
    tailler(o, 1.5, .55, 16, 3, lambda P: sstep(3.0, 1.8, np.hypot(np.abs(P[:, 0]) - 3.55, P[:, 2] - E0[2] - 1.0)) * (P[:, 1] < E0[1] - 2.5))
    pelage(o, pelage_renard)
    T = [net(o, 22), net(H.blob(e(0, -16.4, -3.5), (1.35, 1.15, 1.0), "noir", sub=3), 14)]
    for s in (1, -1):
        T.append(net(H.blob(e(s * .62, -17.25, -3.55), (.32, .30, .26), "sombre", sub=2), 0))
        T += oeil_bete(e(s * 3.40, -5.15, .95), (s * .42, -.90, .05), 1.95, "iris", .74, .40, .62, paup=((19, -20, 15) if s > 0 else (8, -24, 13)) + (NOIR * 2.2,))
        T += oreille_(e, s, (s * 4.9, 2.4, 6.6), (s * .34, .04, 1.0), (s * .30, -1, .10), 11.6, 3.7, 1.7, ROUX * .85, CREME * .85, NOIR * 1.3, 3 + s, bout=.46, larg=(.78, 1.0, .92, .62, .05), poils=7)
        for i in range(4):
            p = E0 + A3(s * 1.5, -13.0 + i * .9, -4.1 - i * .22)
            T.append(net(tube(spline([p, p + (s * 4.0, -.7, .8 - i * .5), p + (s * 8.6, .8, .4 - i * 1.4)], 8), np.linspace(.11, .03, 8), 4, M["noir"]), 0))
    T.append(net(pointe([e(2.55, -10.1, -5.1), e(2.62, -10.4, -5.9), e(2.55, -10.3, -7.0)], .46, .04, "laiton_a", 8, 7), 0))      # une dent en or
    for a_, b_ in (((7.6, 1.2, 14.2), (8.6, 1.0, 15.0)),):                              # deux petits anneaux a l'oreille droite
        for k_ in (0, 1):
            T.append(anneau_(E0 + A3(-8.6 - .2 * k_, 1.0, 11.6 + 2.3 * k_), (0, -1, .1), (0, 0, 1), 1.05, .20, "laiton_a", 15, 5))
    # Poils : favoris longs et pointus, crane lisse, toupet
    r = np.random.default_rng(6)
    K = []
    for s in (1, -1):
        for rg, (dx, l, cc, bb) in enumerate(((0, 8.2, ROUX * .8, BRAISE_), (-.4, 7.6, CREME * .7, CREME), (-1.2, 6.2, CREME * .8, CREME), (-2.3, 4.6, CREME * .8, CREME))):
            for i in range(16):
                t = (i + .5 * (rg % 2)) / 16
                p = A3(s * (6.9 + dx + 1.0 * math.sin(t * 3)), 1.4 - 1.3 * rg + 2.0 * t, 1.8 - 8.8 * t)
                d = unit(A3(s * (1.0 - .45 * t), .45 - .15 * rg + r.uniform(-.1, .1), -.45 - 1.0 * t + r.uniform(-.12, .12)))
                l_ = l * r.uniform(.7, 1.2) * (.75 + .5 * math.sin(t * PI))
                K.append(([E0 + p - d * 1.0, E0 + p + d * l_ * .30 + (s * .3, 0, .1), E0 + p + d * l_ * .66 + (s * .4, .1, .1), E0 + p + d * l_ + A3(0, .6, .3)], .82 * r.uniform(.75, 1.25), cc * r.uniform(.8, 1.15), bb * r.uniform(.85, 1.1), (s, -.6, .25)))
    for i in range(8):
        a0 = 1.36 - i * .30
        for k_ in range(17):
            b = (k_ - 8 + .5 * (i % 2) + r.uniform(-.25, .25)) * .180
            n = A3(math.sin(b) * math.cos(a0), math.cos(b) * math.cos(a0), math.sin(a0))
            p = A3(0, 3.0, 1.6) + n * A3(7.3, 8.3, 6.7)
            h_ = A3(n[0] * .5 + r.uniform(-.15, .15), .55, -1.0 - .3 * n[2])
            t_ = unit(h_ - n * (h_ @ n) * .8)
            c, l = ROUX * r.uniform(.62, 1.05), r.uniform(.75, 1.25)
            K.append(([E0 + p - t_ * 1.0, E0 + p + t_ * 1.6 * l + n * .55, E0 + p + t_ * 3.6 * l + n * .75, E0 + p + t_ * 6.0 * l + n * .75], .98 * r.uniform(.8, 1.2), c, c + (BRAISE_ - c) * r.uniform(.2, .9), n))
    T.append(poils(K))
    for i, (x, l, k_) in enumerate(((-1.4, 4.6, .3), (-.2, 6.6, .7), (1.0, 7.4, 1.1), (2.0, 5.6, 1.5), (.4, 5.0, .2))):      # meche rejetee sur le cote
        p = E0 + A3(x, 1.2 + .5 * i, 7.4)
        T.append(meche4([p, p + (k_ * .8, -1.4, 1.5), p + (k_ * 2.4, -2.4, l * .42), p + (k_ * 3.9, -2.0, l * .40)], 1.05, ROUX * .75, BRAISE_, 8, (.7, 1, .85, .5, .03), dehors=(k_ * .3, -.6, 1), ep=.5))
    T = grandit([tag(q, "head") for q in T], E0 + (0, 3.0, -8.0), 1.01)
    log("tete")
    return v, T


# ------------------------------------------------------------------ Petites pieces
def boite_surprise(c, rz=0.0, s=1.0):
    """La boite a surprise : bois peint a rayures, coins de laiton, manivelle, couvercle mal ferme sur une lueur."""
    L = []
    a = 4.4
    for i in range(4):
        b = i * PI / 2
        d, u = A3(math.cos(b), math.sin(b), 0), A3(-math.sin(b), math.cos(b), 0)
        for j_ in range(4):
            x = (j_ - 1.5) * a * .5
            L.append(poutre([d * a + u * x - (0, 0, a * .95), d * a + u * x + (0, 0, a * .80)], [a * .235], [.35], ("carte_v", "carte")[j_ % 2] if i % 2 == 0 else ("carte_r", "carte")[j_ % 2], tuple(d), 5, 8, 2, 16))
        L.append(net(tube([d * a + u * a - (0, 0, a * 1.0), d * a + u * a + (0, 0, a * .85)], [.62, .62], 6, M["laiton_a"]), 22))
        for z in (-a * .98, a * .84):
            L.append(net(tube([d * a - u * a + (0, 0, z), d * a + u * a + (0, 0, z)], [.55, .55], 6, M["laiton_a"]), 22))
    L += [poutre([(-a * .95, 0, -a), (a * .95, 0, -a)], [a * .95], [.3], "bronze", (0, 0, 1), 5, 10, 2, 20), poutre([(-a * .9, 0, a * .62), (a * .9, 0, a * .62)], [a * .9], [.3], "pomme_a", (0, 0, 1), 5, 10, 2, 0)]
    h = [poutre([(-a * 1.08, 0, 0), (a * 1.08, 0, 0)], [a * 1.08], [.50], "ronce", (0, 0, 1), 5, 12, 3, 18)] + [q for q in cabochon((0, 0, .5), 1.5, 1.5, "pomme_b", "laiton_a", (0, 0, 1), .8, 10, .35)]
    for q in h:
        place(q, (0, .9, a * 1.22), (-14, 0, 0))
    L += h
    L += [net(tube([(a, 0, 0), (a + 1.6, 0, 0), (a + 1.7, 0, 2.6), (a + 3.0, 0, 2.7)], [.42, .42, .42, .42], 6, M["laiton_a"]), 22), net(H.blob((a + 3.6, 0, 2.7), (.85, .85, .85), "carte_r", sub=2), 20)]
    return [place(net(q, 18), tuple(c), (0, 0, rz), s) for q in L]


def gobelets(c, d, n=3):
    """Trois gobelets d'etain emboites, et la petite balle qui n'est jamais dessous."""
    c, d = np.asarray(c, float), unit(d)
    L = []
    for i in range(n):
        L.append(tournage(c + d * 2.3 * i, [(0, 6.4), (1.9, 6.4), (2.2, 6.0), (2.9, .9), (3.35, .5), (3.35, 0), (2.8, 0), (2.5, .6)], "etain" if i % 2 == 0 else "laiton_a", 14, tuple(d), 18))
    return L


# ------------------------------------------------------------------ Le champion
def dessins():
    x, y, aa = toile_(512, 1.0)
    u, v = x % 1, y % 1
    b = lambda q, c, w: np.clip((w - np.abs(q - c)) / aa + .5, 0, 1)
    motif("carreaux", np.clip(.58 * (b(u, .25, .25) + b(v, .25, .25)), 0, 1))              # grands carreaux verts
    motif("filets", np.maximum.reduce([b(u, .25, .018), b(v, .25, .018), b(u, .75, .012), b(v, .75, .012), b(u, .70, .008), b(v, .70, .008)]))
    x, y, pl = plan2()
    r, a = np.hypot(x, y), np.arctan2(y, x)                                               # la grande roue, dans le dos
    L = [pl(np.abs(r - .84) - .035), pl(np.abs(r - .50) - .015), pl(r - .11)]
    for i in range(10):
        q = i * TAU / 10
        L.append(pl(ligne2(x, y, [(math.cos(q) * .1, math.sin(q) * .1), (math.cos(q) * .84, math.sin(q) * .84)], .014)))
        L.append(pl(np.hypot(x - math.cos(q) * .84, y - math.sin(q) * .84) - .085))
    L += [pl(ligne2(np.abs(x), y, [(0, 0), (.44, -1.0)], .03)), pl(np.maximum(np.abs(y + .99) - .03, np.abs(x) - .56))]
    motif("roue", np.max(L, 0))


def champion54():
    reset()
    rig("Manny")
    dessins()
    taches("usure", 6)
    rayures("raies", ((.20, .020), (.70, .020)))
    mats3(gilet=S_((.420, .235, .030), lo=.62, hi=1.45), satin=S_((.040, .088, .034), lo=.5, hi=1.9), chemise=S_((.560, .500, .390), lo=.66, hi=1.3), chemise_b=S_((.400, .340, .250)), echarpe=S_((.200, .480, .040), lo=.52, hi=1.5), echarpe_f=S_((.330, .620, .090)), pant=S_((.105, .072, .060), lo=.6, hi=1.6), guetre=S_((.290, .245, .180), lo=.62, hi=1.35), fil=S_((.520, .420, .270)),
          cuirb=CUIR_((.170, .078, .036)), botte=CUIR_((.082, .042, .030)), croc=((.560, .490, .370), dict(rough=.35, edge=1.3)), iris=((.360, 1.0, .070), dict(glow=1)), eclat=GLOW_((1, 1, 1)))
    matieres_()
    M["crin"].diffuse_color = (.62, .24, .07, 1)
    brode("gilet", "carreaux", 7.0, (.062, .110, .036), None, .0, .92)
    brode("gilet", "filets", 7.0, (.640, .500, .220), None, .0, .8)
    brode("gilet", "usure", 22.0, (.180, .110, .030), None, .0, .4)
    brode("chemise", "raies", 2.6, (.300, .360, .200), None, .0, .55)
    brode("chemise", "usure", 22.0, (.400, .330, .230), None, .0, .4)
    brode("pant", "raies", 3.4, (.200, .140, .095), None, .0, .8)
    brode("pant", "usure", 18.0, (.052, .036, .032), None, .0, .55)
    brode("echarpe", "usure", 14.0, (.085, .260, .022), None, .0, .6)
    brode("satin", "usure", 18.0, (.020, .050, .020), None, .0, .5)
    bd.PLANS.clear()
    bd.PLANS.update(gilet=6.0, chemise=5.5, pant=5.5, cuirb=5.0, botte=4.5, satin=6.0)
    o = []
    k = Chair(o, "homme", {"chest": .83, "clav": .90, "neck": 1.02, "spine": .80, "upper": .80, "fore": .88, "mi": .90, "hand": .98, "thigh": .80, "shin": .82})
    carrure(k, 2.0, 1.0)
    v, T = tete_renard()
    tv, D = k.vt, k.T
    N_ = lambda p: (p - (0, -1.0, p[2])) * (1, 1, 0)
    # Cou de fourrure, jabot creme
    cou = k.peau(TRONC + TETE, lambda p: (p[:, 2] < E0[2] - 9.0 + .6 * np.minimum(p[:, 1] - E0[1] + 2, 6)) & (p[:, 2] > 143) & (np.abs(p[:, 0]) < 14), "crin", nom="cou")
    apply_mod(cou, "DECIMATE", ratio=.18)
    T.append(tag(net(pelage(cou, lambda p: np.where((p[:, 1] < 0)[:, None], CREME * .7, ROUX * .8)), 24), "auto"))
    a = np.linspace(-PI, PI, 17)[:-1]
    T += fourrure_(np.stack([np.sin(a) * 6.8, .8 - np.cos(a) * 7.4, 156.4 - 1.4 * np.cos(a)], 1), lambda p: A3(p[0], p[1] - .8, 0), 6.2, 5, 38, .95, tuple(ROUX * .75), tuple(BRAISE_), seed=9, base=2.3, a0=2.4, a1=-.6, ferme=True)
    # Chemise : plastron et col rabattu
    q = peau_torse(k, "chemise", 116, 154, 21, 12, .7, .40)
    o.append(repere_etoffe(q))
    for i in range(4):
        p = tv.onto(D, [(0, 0, 141 - 5.2 * i)], (0, -1, 0), .9)[0]
        o += bouton(p, (0, -1, .1), .62, "carte", "chest")
    # Gilet croise a carreaux, dos de satin vert, la grande roue peinte
    sur = lambda z: np.interp(z, [80, 92, 104, 118, 128, 138, 151], [-.62, -.44, -.36, -.34, .02, .44, .74])
    sous = lambda z: np.interp(z, [80, 92, 104, 118, 128, 138, 151], [.10, .28, .36, .34, -.02, -.44, -.74])
    hem = lambda u: -7.5 * np.exp(-((np.abs(u * 2 - 1) - .86) / .10) ** 2) + 3.0 * np.exp(-((u - .5) / .12) ** 2) * 0
    gi, G = croisee(D, tv, 150.5, 87.0, sur, sous, "gilet", "satin", "satin", 1.35, (2.2, 2.6), 6, .8, hem, taille=100.0, seed=4, bord=.8, dessus=1.0, fil=(.55, .3), nv=22, nu=80)
    o.append(gi)
    dd = lambda z: (float(sur(z)), TAU + float(sous(z)))
    a0, b0 = dd(126)
    for q in cousu(G, (PI - a0) / (b0 - a0), (150.5 - 126.5) / 63.5, 11.0, 15.5, .35, "satin", "gilet", "ecu", 0, n=13, m=15, bord=.5, fil=(.5, .3), sur=gi):
        o.append(tag(q, "auto"))
    embleme("satin", "roue", (11.0, 17.5), 17.0, (.560, .360, .070), metal=.5)
    a0, b0 = dd(106)
    for z_, l in ((107.5, 8.6),):                                                    # martingale et sa boucle
        P = np.array([bil(G, np.array([[(PI + x - a0) / (b0 - a0)]]), np.array([[(150.5 - z_) / 63.5]]))[0, 0] for x in np.linspace(-.80, .80, 13)])
        P = P + unit((P - (0, -1.0, 0)) * (1, 1, 0)) * 1.1
        o.append(ruban(P, 1.35, "satin", "fil", (0, 0, 1), "auto", 0, .4, .25, 18, [1] * 4, dehors=(0, 0, z_)))
        o += tags(boucle4(P[6] + (0, .8, 0), (0, 1, 0), (0, 0, 1), 3.4, 3.2, "laiton_a", .40), "auto")
    for z_ in (118.5, 110.5, 102.5, 94.5):                                            # deux rangs de boutons
        for x in (-.25, .27):
            a0, b0 = dd(z_)
            p = bil(G, np.array([[max(0.0, (x - a0) / (b0 - a0)) if x > a0 else 1 + (x - a0) / (b0 - a0) * 0]]), np.array([[(150.5 - z_) / 63.5]]))[0, 0]
            p = tv.onto(D, [(p[0], 0, z_)], (0, -1, 0), 4.0)[0]
            o += bouton(p, (p[0] * .05, -1, .05), 1.05, "laiton_a", "auto")
    # Revers de satin le long de l'encolure
    for s, of in ((-1, 3.0), (1, 3.7)):
        P = [tv.onto(D, [(s * x, 0, z)], (0, -1, 0), of)[0] for x, z in ((8.2, 146.5), (6.4, 139.0), (3.6, 131.5), (.4, 124.5))]
        P[0] = np.array(P[0]) + (s * .8, .8, 0)
        o.append(ruban(P, 2.5, "satin", "gilet", (1, 0, .35 * s), "chest", 0, .5, .45, 20, [.75, 1.15, 1.0, .12], dehors=(0, 6, 128)))
    # Poches : un oeillet de cartes, une chaine de montre
    a0, b0 = dd(98)
    for x, w_ in ((.95, 4.4), (-1.15, 4.4)):
        u_ = ((x - a0) % TAU) / (b0 - a0)
        for q in cousu(G, u_, (150.5 - 99.5) / 63.5, w_, 1.5, .5, "satin", "gilet", "carre", .06 * (1 if x > 0 else -1), n=5, m=10, bord=.35, sur=gi):
            o.append(tag(q, "auto"))
    P = [tv.onto(D, [(x, 0, z)], (0, -1, 0), 4.4)[0] for x, z in ((2.0, 109.5), (6.0, 103.5), (10.5, 101.5), (13.0, 101.0))]
    o += tags(chaine_(P, .36, "laiton_a"), "belly")
    p = tv.onto(D, [(6.4, 0, 100.0)], (0, -1, 0), 4.6)[0]
    o += tags([tournage(p, [(0, -.3), (1.9, -.3), (2.1, .2), (1.7, .6), (0, .7)], "laiton_a", 14, (0, -1, 0), 20), net(tube([p + (0, 0, 1.8), p + (.1, 0, 3.0)], [.4, .3], 6, M["laiton_a"]), 22)], "belly")
    # Echarpe vert pomme, nouee sur le cote
    o += echarpe([(149.8, 10.2, 2.0, 1.9), (152.4, 9.2, 2.0, -1.4), (154.8, 8.2, 1.7, .9)], "echarpe", 7)
    for (P, W, sd) in (([(5.0, -10.4, 149.0), (7.6, -15.0, 142.0), (9.8, -17.0, 130.0), (9.0, -17.8, 118.0), (11.0, -19.0, 108.0)], (2.2, 3.4, 4.2, 4.6, 4.8), 2), ([(3.6, -10.6, 149.0), (3.6, -15.2, 142.5), (2.0, -17.0, 133.0), (3.6, -18.0, 124.0)], (2.0, 3.0, 3.8, 4.0), 5)):
        q, bas_ = drape(P, W, (0, 10, 130), "echarpe", "echarpe_f", "echarpe", 6, 1.1, sd, .45, .5, 20, 15, "chest", (0, 1, 1, 1), wave=lambda V: .22 * np.clip((144 - V[:, 2]) / 36, 0, 1) ** 1.3)
        o.append(q)
        for p in bas_[::2]:                                                         # franges
            o.append(tag(net(tube([p, p + (.2, -.1, -2.0), p + (.1, .2, -4.2)], [.36, .44, .10], 5, M["echarpe_f"]), 24), "chest", .22))
    for i, (x0, z0, l_) in enumerate(((-.9, 1.9, 2.3), (.9, 1.5, 2.0))):               # le noeud : deux tours qui se croisent
        o.append(ruban([(4.4 + x0, -9.0, 150.0 + z0), (4.6 + x0 * .4, -12.8, 150.4 + z0 * .5), (4.6 - x0 * .5, -14.6 - .3 * i, 148.6), (4.6 - x0, -12.6, 146.2), (4.6 - x0, -9.4, 146.2)], l_, "echarpe", "echarpe_f", (1, 0, .25 * (-1) ** i), "chest", 0, .5, .3, 16, [.8, 1, 1.1, 1, .8], dehors=(4.6, -8, 148.4)))
    # Manches retroussees, jarretelles de manche, pattes noires
    ch = fourreau(k.b, k.a, (.06, 1.14), ([.06, .25, .55, .85, 1.02, 1.14], [7.2, 7.9, 8.2, 8.7, 8.4, 3.8]), "chemise", None, 7, 1.0, 26, 44, fronce=((.18, .10, 40, 1.0), (.62, .07, 40, .8)), seed=5, nv=20)
    k.membre(couture_sur(ch, k.b, k.a, 2.8, .3, .98, pas=1.9), "auto")
    k.membre(ch, "auto")
    for t0, t1, r_ in ((-.10, .08, 7.5), (.00, .17, 8.1)):
        k.membre(fourreau(k.b, k.a, (t0, t1), ([t0, (t0 + t1) / 2, t1], [r_ - .6, r_, r_ - .5]), "chemise_b", "chemise", 2, .4, 8, 40, .9, .5, (1, 1), seed=int(20 * t1), dos=True, nv=5), "upperarm_l")
    for t in (.48,):
        c_ = k.b + (k.a - k.b) * t
        dg = unit(k.a - k.b)
        k.membre(fourreau(c_ - dg * .9, c_ + dg * .9, (0, 1), ([0, 1], [8.9, 8.9]), "echarpe", "echarpe_f", 0, 0, 4, 36, .5, .4, (0, 0), nv=3), "upperarm_l")
    q = k.peau(AVANT, lambda p: np.abs(p[:, 0]) < 60, "crin", nom="bras")
    apply_mod(q, "DECIMATE", ratio=.22)
    sb = lambda p: np.clip((np.linalg.norm(p - np.where(p[:, :1] > 0, 1, -1) * 0 - np.stack([np.sign(p[:, 0]) * k.c[0], 0 * p[:, 0] + k.c[1], 0 * p[:, 0] + k.c[2]], 1), axis=1) - 9) / 7, 0, 1)
    o.append(tag(net(pelage(q, lambda p: NOIR * 1.8 + (ROUX * .85 - NOIR * 1.8) * sb(p)[:, None]), 24), "auto"))
    m_ = k.b + (k.c - k.b) * .50
    k.membre(pelisse_(k.b, m_, (-.04, 1.0), (5.0, 5.0, 4.4), 14, 6, 4.4, .85, tuple(ROUX * .8), tuple(BRAISE_)), "lowerarm_l")
    k.membre(pelisse_(m_, k.c, (.0, .86), (4.4, 3.7, 3.2), 13, 5, 4.0, .75, tuple(NOIR * 1.6), tuple(BRULE), seed=5), "lowerarm_l")
    anneau_membre(k, k.vb, k.A, k.c, k.b, .10, .9, 1.5, "cuirb", "laiton_a", .55, .3, "lowerarm_l", "r", 28, far=16)
    o += patte_(k, -1, NOIR * 1.7, poing_=True)
    o += patte_(k, 1, NOIR * 1.7)
    for i, (t, a_) in enumerate(((.20, 1.35), (.24, 1.70), (.28, 2.05))):                  # des cartes plein la manche gauche
        p, n_, d_ = sur_bras(k, .62 + .03 * i, a_, 6.2 + .3 * i)
        w_ = unit(-d_ + np.cross(d_, n_) * (.25 * (i - 1)))
        u_ = unit(np.cross(w_, n_))
        for q in carte_(p, u_, w_, ("trefle", "coeur", "pique")[i], .86):
            k.membre(q, "lowerarm_l", "l")
    anneau_membre(k, k.vb, k.A, k.c, k.b, .60, .8, 2.3, "cuir_r", "laiton_a", .5, .3, "lowerarm_l", "l", 30, far=16)
    # Ceinture : cartes truquees, gobelets, boite a surprise, fourreau de la canne
    obi(k, 97.0, 2.6, "cuirb", "laiton_a", 3.6, .9, "pelvis", 60)
    p = tv.onto(D, [(0, 0, 97.0)], (0, -1, 0), 5.2)[0]
    o += tags(boucle4(p, (0, -1, 0), (0, 0, 1), 5.4, 4.6, "laiton_a", .60), "pelvis")
    c = tv.onto(D, [(-9.0, 0, 97.0)], unit(A3(-.45, -1, 0)), 5.4)[0]
    n_ = unit(A3(-.45, -1, 0))
    u_ = unit(np.cross((0, 0, 1), n_))
    for i, kd in enumerate(("carreau", "pique", "coeur", "trefle", "coeur")):             # l'eventail : deux as de coeur
        b = math.radians(-50 + 25 * i)
        w_ = A3(0, 0, 1) * math.cos(b) + u_ * math.sin(b)
        o += tags(carte_(c + w_ * 4.0 + n_ * (.30 * i), np.cross(w_, n_) * -1 if (np.cross(np.cross(w_, n_), w_) @ n_) < 0 else np.cross(w_, n_), w_, kd, 1.10), "pelvis")
    o.append(tag(tailler(poutre([c - (0, 0, 5.0), c - (0, 0, 1), c + (0, 0, 1.6)], [2.8, 3.6, 3.9], [1.1, 1.5, 1.4], "cuir_r", tuple(n_), 4, 12, 5, 20), 2.2, .5), "pelvis"))
    o += tags(gobelets(A3(17.8, 9.5, 96.0), (.18, .10, -1)), "pelvis", .06)
    o.append(tag(net(tube([(17.0, 8.6, 98.6), (17.9, 9.6, 93.0)], [.45, .45], 6, M["cuir_r"]), 22), "pelvis", .06))
    o += tags(boite_surprise((-13.8, 15.8, 88.5), 40, 1.0), "pelvis", .06)
    for x, y in ((-16.2, 13.2), (-10.6, 17.6)):
        o.append(tag(ruban([(x * .96, y * .82, 99.0), (x * 1.02, y * 1.05, 95.0), (x * 1.0, y * 1.06, 90.0), (x, y, 84.5)], 1.0, "cuir_r", None, unit(A3(-y, x, 0)), "pelvis", .06, .35, .2, 10, [1] * 4, dehors=(0, 0, 92)), "pelvis", .06))
    A, B_ = A3(20.5, -8.0, 103.0), A3(27.5, 25.0, 46.0)                                  # le bois de la canne, vide
    d = unit(B_ - A)
    o += tags([net(tube([A, A + (B_ - A) * .5, B_], [2.15, 2.0, 1.55], 10, M["ronce"]), 18)] + [bague_(A + (B_ - A) * t, [(r - .4, -l), (r + .35, -l * .8), (r + .35, l * .8), (r - .4, l), (r - .4, -l)], "laiton_a", 12, tuple(d), 20) for t, r, l in ((.01, 2.2, 1.0), (.14, 2.2, .6), (.34, 2.1, .6), (.96, 1.7, 1.8))] + [net(pointe([B_, B_ + d * 2.0, B_ + d * 4.2], 1.5, .4, "laiton_a", 8, 5, None, [1, .8, .3]), 18)], "pelvis", .10)
    # Pantalon raye, piece au genou, fond rapiece ; guetres et souliers
    A_, H_ = k.p + (0, 0, 15), k.h + A3(.4, 0, 0)
    jb = fourreau(A_, H_, (0, 1), ([0, .12, .34, .50, .64, .82, 1], [7.0, 7.3, 7.7, 7.9, 8.8, 9.9, 10.2]), "pant", None, 7, 1.5, 34, 54, fronce=((.06, .08, 44, 1.1), (.47, .07, 36, .8), (.93, .08, 40, .7)), seed=3, nv=28)
    for a_ in (1.57, PI - .15):
        k.membre(couture_sur(jb, A_, H_, a_, .08, .95, pas=2.1, l=1.25), "auto")
    pieces_jambe(k, jb, [(.10, 51, 5.0, 5.8, "satin", None, "carre", .10, "l"), (-.05, 52, 4.6, 5.4, "cuirb", None, "carre", -.05, "r"), (2.6, 80, 4.6, 5.2, "gilet", None, "carre", .08, "r"), (2.8, 40, 3.6, 4.6, "guetre", None, "carre", -.14, "l")], A_, H_)
    k.membre(jb)
    F = chausse(k, "botte", "sombre", 12, 0, 1.22)
    semelle(k, F, "sombre", 2.4)
    bout(k, F, "cuirb")
    vj = k.vj
    k.membre(gaine(vj, F, k.p + (0, 0, -3.5), k.p + (0, 0, 19), (0, 1), ([0, .25, .6, 1], [1.5, 1.2, 1.5, 2.2]), "guetre", "cuirb", 3, .3, ((.5, .2, 40, .4),), 20, 44, .55, .6, (1, 1), nv=12, far=18), "calf_l")
    P = np.array([vj.onto(F, [(k.p[0], k.p[1] - 1.0, z)], (1, 0, 0), 2.4)[0] for z in np.linspace(7.0, 26.0, 14)])
    k.membre(ruban(P, 1.5, "guetre", "cuirb", (0, 1, 0), "calf_l", 0, .35, .3, 16, [1] * 4, dehors=(k.p[0], k.p[1], 16)), "calf_l")
    for i in range(7):                                                              # patte de boutonnage, dehors
        k.membre(net(H.blob(tuple(P[1 + 2 * i if i < 6 else 12] + (.5, 0, 0)), (.45, .72, .72), "laiton_a", sub=2), 20), "calf_l")
    k.membre(tirets(np.array([vj.onto(F, [(k.p[0], k.p[1], z)], (0, -1, 0), 2.5)[0] for z in np.linspace(9.5, 26.0, 12)]), lambda p: A3(0, -1, 0), "fil", 1.8, 1.1, .17), "calf_l")
    # La grande queue rousse a bout blanc
    def couleur_(s):
        if s > .80:
            return CREME * 1.05
        if s > .68:
            return NOIR * 2.0 + (BRULE - NOIR * 2.0) * (.80 - s) / .12
        return ROUX * (.75 + .5 * s)
    P = [(-2, 9, 92), (-7, 20, 82), (-17, 33, 69), (-30, 42, 63), (-43, 44, 71), (-50, 40, 87), (-48, 36, 103)]
    o += toison(P, (3.0, 5.6, 8.4, 10.0, 10.4, 9.4, 6.4, 2.2), couleur_, 9.0, 32, 19, 1.75, 3, wave=lambda V: .5 * np.clip((V[:, 1] - 12) / 30, 0, 1) ** 1.3)
    allege(o, ("botte",), .5)
    allege(o, ("gilet", "chemise", "pant"), .75)
    o += pour_arme(canne_epee())
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
