"""Cassien, le Masque de Cuivre : assassin de Noctaine, masque martele sans bouche, capuche noire, griffe-lame double (voir CHAMPIONS_60.md, 52).

Lancer : pool.ps1 'h_cassien:croquis52' | 'h_cassien:champion52' | 'h_cassien:arme52'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot50 import *

brancher(sys.modules[__name__])
_coque = bd._coque

TEINT = (.500, .340, .250)
CUIVRE = (1.0, .34, .16)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    acier_("cuivre_m", (.620, .185, .070), rough=.27, lo=.42, hi=1.60)
    acier_("cuivre_q", (.560, .175, .072), metal=.20, rough=.38, lo=.66, hi=1.34)  # masque et epaule : cuivre patine, sans les bandes de reflet qui cachaient les traits
    acier_("cuivre_b", (.250, .078, .036), rough=.38, lo=.5, hi=1.7)
    acier_("acier_n", (.040, .038, .050), rough=.32)
    acier_("acier_t", (.560, .500, .490), rough=.18, lo=.80, hi=1.30)
    braise_("braise_c", (1.0, .120, .028))
    braise_("braise_d", (1.0, .360, .130))
    mk("cuir_n", (.040, .028, .030), .50, 0.0, lo=.6, hi=2.0, edge=1.8, scale=.08, ao=4, bump=.08, cavity=.9, genre=None)
    if "etoffe_a" not in M:
        mk("etoffe_a", (.460, .080, .034), .7, 0.0, lo=.55, hi=1.5, edge=1.2, scale=.08, ao=5, bump=.08, cavity=.9, genre=None)
    for n, c in (("cuivre_m", (.72, .27, .13)), ("cuivre_b", (.36, .14, .08)), ("acier_n", (.11, .10, .12)), ("acier_t", (.72, .68, .68)), ("braise_c", (1, .28, .12)), ("braise_d", (1, .52, .28)), ("cuir_n", (.09, .07, .07))):
        M[n].diffuse_color = (*c, 1)


# ------------------------------------------------------------------ L'arme
def griffe_double():
    """Deux longues griffes d'acier noir nees d'un petit masque de cuivre ; un filet de braise court entre les deux."""
    L = []
    poignee(L, -9.5, 8.0, 1.75, "cuir_n", "cuivre_b", 1.4, .85)
    bagues(L, [(-10.8, 1.3, 2.8), (9.0, 1.2, 2.9)], "cuivre_m")
    # Eperon du talon : une troisieme griffe, tournee vers le coude
    L += tranche([(0, 0, -11), (0, .8, -18), (0, 4.2, -26), (0, 10.5, -32)], [(0, 2.2), (.4, 2.5), (1, 0)], [(0, 2.2), (.4, 2.2), (1, 0)], [(0, 1.6), (1, .1)], [(-1, .08, "acier_t"), (-.35, .85, "acier_n"), (.2, 1.0, "cuivre_m"), (1, .3, None)], 16, angle=16)
    # Arceau devant les doigts, a pointes
    P = [(0, -3.0, 10.5), (0, -7.4, 8.0), (0, -8.6, 0), (0, -7.0, -8.0), (0, -2.4, -11.5)]
    L += tranche(P, [(0, 1.0), (.5, 1.5), (1, 1.0)], [(0, 1.0), (.5, 1.5), (1, 1.0)], [(0, 1.5), (.5, 2.3), (1, 1.4)], [(-1, .5, "cuivre_b"), (-.3, 1.0, "cuivre_m"), (1, .4, None)], 20, angle=20)
    for z in (5.0, -.5, -6.0):
        L.append(net(pointe([(0, -8.2, z), (0, -10.6, z + .3), (0, -13.0, z + 1.8)], 1.25, .05, "acier_t", 6, 5, None, [1, .7, .04]), 14))
    # La garde : un masque sans bouche, deux fentes allumees
    for s in (1, -1):
        n, m = 9, 11
        w, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
        larg = np.interp(w, [0, .25, .55, .85, 1], [5.4, 7.6, 7.2, 4.6, 2.0])
        G = np.stack(np.broadcast_arrays(s * (2.0 + 2.2 * np.cos(u * 1.35) * (1 - .35 * w) + .9 * np.exp(-(u / .18) ** 2) * np.clip(np.sin(w * PI), 0, 1) ** .8), 1.0 + u * larg, 23.5 - 17.0 * w), 2)
        L.append(net(coque(G, "cuivre_m", "cuivre_b", (0, 1.0, 14), .8, .55, .2, .14, -.6, 14, 10, False, (1, 1, 1, 1), angle=14), 14))
        for k in (1, -1):
            e = [(s * 4.9, 1.0 + k * 1.4, 16.4), (s * 4.5, 1.0 + k * 3.2, 17.2), (s * 3.6, 1.0 + k * 5.6, 19.2)]
            L.append(net(tube(spline(e, 8), np.interp(np.linspace(0, 1, 8), [0, .4, 1], [.45, 1.0, .12]), 6, M["braise_d"]), 12))
            for i in range(2):
                L.append(net(tube([(s * (4.6 - .5 * i), 1.0 + k * (2.3 + 1.6 * i), 14.8 + .4 * i), (s * (4.3 - .5 * i), 1.0 + k * (2.4 + 1.5 * i), 11.0 + 1.4 * i)], [.42, .10], 5, M["acier_n"]), 0))
        for y, z in ((-4.6, 21.0), (6.6, 21.0), (1.0, 8.6)):
            L.append(net(H.blob((s * 2.9, y, z), (.7, .75, .75), "cuivre_b", sub=1), 18))
    L.append(tailler(poutre([(0, 1.0, 8), (0, 1.0, 14), (0, 1.0, 22)], [4.0, 6.2, 5.6], [1.8, 2.4, 2.0], "acier_n", (1, 0, 0), 3, 12, 8, 20), 3.0, .5))
    # Les deux griffes : longue en haut, courte dessous, recourbees du meme cote, tranchant dans le creux
    A = [(0, 5.6, 19), (0, 11.5, 38), (0, 15.5, 60), (0, 14.0, 83), (0, 6.0, 104), (0, -8.0, 120)]
    B_ = [(0, -3.6, 19), (0, -4.0, 33), (0, -2.0, 50), (0, -4.0, 67), (0, -11.0, 82), (0, -21.5, 91)]
    coupe = [(-1, .05, "acier_t"), (-.56, .62, "acier_n"), (-.12, 1.0, "braise_c"), (.02, .96, "acier_n"), (.34, 1.0, "cuivre_m"), (.70, .80, "cuivre_b"), (1, .25, None)]
    for C, k in ((A, 1.0), (B_, .80)):
        L += tranche(C, [(0, 3.2 * k), (.3, 3.4 * k), (.65, 3.4 * k), (.9, 1.5 * k), (1, 0)], [(0, 3.6 * k), (.10, 4.6 * k), (.35, 5.6 * k), (.65, 5.8 * k), (.88, 3.0 * k), (1, 0)], [(0, 2.0 * k), (.5, 1.7 * k), (.85, 1.1 * k), (1, .08)], coupe, 46, angle=14)
        S = spline(C, 60)
        T = unit(np.gradient(S, axis=0))
        N = np.cross(T, (1, 0, 0))
        for i, l in ((14, 5.0), (24, 6.0), (34, 5.0)):                              # crans du dos
            w = float(np.interp(i / 59, [0, .3, .65, .9, 1], [3.2, 3.4, 3.4, 1.5, 0])) * k
            L.append(net(pointe([S[i] + N[i] * (w - 1.0), S[i] + N[i] * (w + l * .35) - T[i] * .6, S[i] + N[i] * (w + l * .62 * k) - T[i] * l * .75 * k], 1.35 * k, .05, "cuivre_b", 6, 6, None, [1, .75, .04]), 14))
        for i in (5, 11):                                                            # colliers rives
            e = float(np.interp(i / 59, [0, .1, .35], [3.6, 4.6, 5.6])) * k
            L += [net(q, 18) for q in tranche([S[i] - T[i] * 1.1, S[i] + T[i] * 1.1], 3.8 * k, e + .5, 2.5 * k, [(-1, .5, "cuivre_m"), (0, 1, "cuivre_m"), (1, .5, None)], 3, angle=18)]
            for s in (1, -1):
                L.append(net(H.blob(tuple(S[i] - N[i] * .8 + (s * 2.5 * k, 0, 0)), (.55, .8, .8), "cuivre_b", sub=1), 18))
    # Traverse entre les lames
    L += tranche([(0, -4.4, 40.5), (0, 3.0, 45.0), (0, 13.0, 44.0)], 2.4, 2.0, 1.4, [(-1, .4, "cuivre_b"), (-.2, 1.0, "cuivre_m"), (1, .4, None)], 10, angle=16)
    for s in (1, -1):
        L += [net(q, 16) for q in cabochon((s * 1.4, 3.4, 45.0), 1.5, 1.5, "braise_d", "cuivre_b", (s, 0, 0), .7, 10, .35)]
    # Lambeau d'etoffe noue au talon
    for i, (y, l) in enumerate(((-.8, 15), (.9, 11))):
        P = [(0, y, -10.6), (.8 * (-1) ** i, y * 2.4 - 2.0, -14.5), (-.6, y * 3.5 - 3.0, -14.5 - l * .5), (1.2 * (-1) ** i, y * 4 - 5.0, -13 - l)]
        L.append(net(ruban(P, 1.5, "etoffe_a", None, (1, 0, 0), "auto", 0, .3, .2, 12, [.6, 1, 1.05, .5], vrille=[0, .5, -.3, .6], dehors=(0, 20, -20)), 20))
    return L


arme_seule = griffe_double


# ------------------------------------------------------------------ La tete
def capuche_(o):
    """Capuche de laine noire : visiere en bec, fond qui pend, plis ramasses au cou, bord dechire sur les epaules."""
    v = Vol((-28, -22, 128), (28, 34, 192), .50)
    X_, Y_, Z_ = v.X, v.Y, v.Z
    F = v.new()
    F.add(ell((0, 1.2, 172.0), (10.0, 11.4, 11.9)))
    F.add(limb([(0, -4.0, 180.6), (0, -11.6, 180.2)], [5.6, 1.7]), 4)                 # bec
    F.add(limb([(0, 6, 180), (0, 14, 178.5), (0, 20, 172), (0, 22.5, 163)], [7.0, 4.6, 2.8, 1.5]), 5)
    F.add(limb([(0, 3.2, 164), (0, 2.4, 153)], [9.4, 11.8]), 4)
    F.add(ell((0, 1.8, 146.5), (22.5, 14.5, 9.0)), 5)
    th = np.arctan2(X_, -(Y_ - 2))
    pl = 1.9 * (1 - 2 * np.abs(np.sin(th * 4.0 + Z_ * .10 + .5 * np.sin(th * 3)))) * np.exp(-((Z_ - 152) / 8) ** 2) + .95 * np.sin(Z_ * .60 + 2.6 * np.cos(th) + 1.0) * sstep(.4, 2.2, np.abs(th)) * sstep(154, 160, Z_) + .6 * np.sin(th * 11 + 1) * sstep(150, 142, Z_)
    pl = pl + 1.1 * np.exp(-(X_ / .5) ** 2) * sstep(158, 168, Z_)
    D = (F.D - pl * (1 - .7 * np.exp(-((Z_ - 154.6) / 3.2) ** 2)) + 1.5 * np.exp(-((Z_ - 154.6) / 2.6) ** 2)).astype(np.float32)      # le foulard etrangle la laine
    O = v.full(ell((0, -14.5, 167.6), (7.5, 11.4, 12.0)))
    bas = 138.0 + 2.2 * np.cos(th * 2) + 3.2 * np.abs(((th * 3.1 + .4) % 1.0) - .5) + 1.6 * np.abs(((th * 7.3) % 1.0) - .5)
    R = smax(-O, np.broadcast_to(bas - Z_, v.n).astype(np.float32), .6)
    q = plaque(v, D, -.45, .55, R, "capuche", 7600, .35)
    o.append(tag(tailler(q, 3.0, .85), "hair"))
    o.append(tag(net(filet(v, D, .05, R + .35, .80, "capuche", 1700, bas + 1 - Z_), 20), "hair"))
    o.append(tag(net(plaque(v, D, -1.75, -.85, np.maximum(R + .55, 157.0 - Z_), "sombre_e", 2200, .3), 24), "hair"))
    P = v.onto(D, [(0, -40, z) for z in np.linspace(181.5, 178.5, 3)], (0, -1, 0), .6)
    nn = lambda p: p - A3(0, 1.0, min(p[2], 172))
    a = np.linspace(-.1, 2.35, 22)                                                 # couture du milieu
    S = np.array([v.onto(D, [(0, 2.0 + 30 * math.sin(b - .55), 172 + 30 * math.cos(b - .55))], (0, math.sin(b - .55), math.cos(b - .55)), .25)[0] for b in a])
    o.append(tag(tirets(S + (.9, 0, 0), nn, "fil", 1.8, 1.05, .16), "hair"))
    c = A3(0, 22.6, 161.5)
    o += tags([bague_(c + (0, .2, 1.2), [(1.5, -1.0), (2.2, -.8), (2.2, .8), (1.5, 1.0), (1.5, -1.0)], "cuivre_m", 12, (0, .25, -1), 18), net(pointe([c, c + (0, .8, -3.5), c + (0, .4, -8.5)], 1.15, .05, "cuivre_m", 7, 6), 16)], "hair", .0)
    return v, D


def tete(k):
    v, T = tete4(k, TEINT, dict(menton=(0, -.30, -.40), angle=(.25, 0, -.10), arcade=(0, -.35, -.15), joue=(-.45, .35, 0)), 4600, 1.0, iris=(.25, .10, .05))
    e = lambda x, y, z: tuple(E0 + (x, y, z))
    w = v.new()
    w.D = v.nu.copy()
    w.add(ell(e(0, -4.4, -6.8), (4.4, 3.3, 5.0)), 2.2)                               # ni levres ni menton : une plaque
    D, x, y, z = w.D, v.X - E0[0], v.Y - E0[1], v.Z - E0[2]
    ici = (np.abs(D) < .35) & (z > -11) & (z < 9) & (y < 1.5)                        # grands plans de forge : joues, machoire, front, tempes
    for n_, c_ in (((.60, -.76, -.24), .85), ((.66, -.42, -.62), .95), ((.42, -.74, .52), .55), ((.92, -.36, .16), .55), ((0, -.86, -.50), .35)):
        n_ = unit(n_)
        q = np.broadcast_to(np.abs(x) * n_[0] + y * n_[1] + z * n_[2], v.n)
        D = smax(D, (q - (float(q[ici].max()) - c_)).astype(np.float32), .30)
    w.D = D.astype(np.float32)
    w.add(limb([e(0, -6.9, 3.0), e(0, -8.9, -1.6), e(0, -9.5, -4.4), e(0, -7.6, -6.2)], [.62, .66, .74, .30]), .45)      # arete du nez, vive
    w.add(mir(limb([e(.5, -7.7, 1.5), e(3.4, -7.2, 2.7), e(6.9, -3.6, 3.4)], [.62, .82, .40])), .45)
    w.add(mir(limb([e(2.4, -7.0, -3.4), e(5.7, -4.6, -2.2), e(7.3, -.6, .4)], [.35, .70, .40])), .7)
    D = w.D
    ax = np.abs(x)
    f = np.minimum(seg2(ax, z, (1.65, -.55), (3.4, .05))[0] - .70, seg2(ax, z, (3.4, .05), (5.7, 1.50))[0] - .42)
    f = np.maximum(f, y + 1.0)                                                       # les fentes
    bord = np.maximum.reduce(np.broadcast_arrays(y - 1.2 - .16 * z, z - 10.6 + .05 * ax ** 2, -11.6 - z + .11 * ax ** 2))
    fele = np.maximum(np.minimum(seg2(x, z, (-3.2, 1.9), (-2.3, 4.2))[0], np.minimum(seg2(x, z, (-2.3, 4.2), (-3.4, 5.6))[0], seg2(x, z, (-3.4, 5.6), (-2.6, 8.2))[0])) - .11, y + 1.0)
    R = np.maximum(np.maximum(bord, -f), -fele).astype(np.float32)
    g = np.random.default_rng(3)
    coups = np.zeros(v.n, np.float32)                                                # martelage : creux ronds qui se touchent
    for i in range(95):
        a, b = g.uniform(-1.3, 1.3), g.uniform(-11, 9)
        r = g.uniform(.9, 1.7)
        coups = np.maximum(coups, .30 * np.clip(1 - ((x - math.sin(a) * 7.0) ** 2 + (z - b) ** 2) / r ** 2, 0, 1))
    m_ = plaque(v, (D + coups).astype(np.float32), .45, 1.45, R, "cuivre_q", 8200, .12)
    T.append(tag(net(tailler(m_, .8, .40), 13), "head"))
    T.append(tag(net(filet(v, D, 1.38, bord + .45, .34, "cuivre_b", 1500), 20), "head"))
    T.append(tag(net(plaque(v, D, .25, .62, f - .35, "braise_c", 500, .05), 0), "head"))
    for s in (1, -1):                                                                # la lueur sort des fentes
        P = v.onto(D, [e(s * a, -30, b) for a, b in ((1.7, -.40), (2.6, -.14), (3.5, .16), (4.6, .82), (5.4, 1.30))], (0, -1, 0), .55)
        T.append(tag(net(tube(P, [.14, .36, .38, .24, .06], 6, M["braise_d"]), 0), "head"))
        for j_, (x0, z1) in enumerate(((2.4, -8.0), (3.5, -6.6), (4.5, -5.2))):      # trois larmes gravees
            P = v.onto(D, [e(s * (x0 + .12 * i), -30, zz) for i, zz in enumerate(np.linspace(-1.6 + .25 * j_, z1, 6))], (0, -1, 0), 1.44)
            T.append(tag(net(tube(P, [.10, .20, .21, .19, .13, .03], 5, M["acier_n"]), 0), "head"))
    for za in (4.6, 6.4):                                                            # agrafes de la felure
        P = v.onto(D, [e(xx, -30, za + .15 * i) for i, xx in enumerate((-4.1, -3.4, -2.5, -1.8))], (0, -1, 0), 1.5)
        T.append(tag(net(tube(P, [.18, .24, .24, .18], 5, M["or_a"]), 18), "head"))
    c = v.onto(D, [e(0, -30, 4.9)], (0, -1, 0), 1.5)[0]                               # le sceau du contrat, au front
    T += tags([net(q, 14) for q in cabochon(tuple(c), 1.15, 1.15, "braise_c", "cuivre_b", (0, -1, .28), .5, 12, .34)], "head")
    riv = []
    for s in (1, -1):
        for zz, xx in ((6.0, 3.4), (4.4, 6.0), (-4.2, 6.6), (-7.6, 5.0), (-10.0, 2.6)):
            p = v.onto(D, [e(s * xx * 3, -16, zz)], unit((s * xx * .30, -1, 0)), 1.4)[0]
            riv.append(net(H.blob(tuple(p), (.36, .36, .36), "or_a", sub=1), 18))
        P = [e(s * 7.4, 1.8, 1.4), e(s * 8.5, 4.4, 1.8), e(s * 7.4, 8.6, 1.2), e(s * 3.0, 11.6, .8)]
        T.append(tag(ruban(P, .95, "cuir_n", None, (0, 0, 1), "head", 0, .35, .2, 12, [1, 1, 1, 1], dehors=e(0, 2, 1)), "head"))
    T += tags(riv, "head")
    log("tete")
    return v, T


# ------------------------------------------------------------------ Petites pieces
def etoile_(c, n, u, r=4.6, e=.62, crochet=.30, mats_=("cuivre_m", "acier_t")):
    """Etoile de jet a quatre pointes crochues, taillee en facettes. n : normale, u : direction d'une pointe."""
    c, n = np.asarray(c, float), unit(n)
    u = unit(np.asarray(u, float) - n * (np.asarray(u, float) @ n))
    w = np.cross(n, u)
    q = lambda a, rr: c + (u * math.cos(a) + w * math.sin(a)) * rr
    L = []
    for i in range(4):
        a = i * PI / 2
        t, b0, b1, m = q(a + crochet, r), q(a - .55, r * .34), q(a + PI / 2 - .55, r * .34), q(a + .06, r * .46)
        V = np.array([c + n * e, c - n * e, t, b0, b1, m + n * e * .8, m - n * e * .8])
        F = [(0, 3, 5), (3, 2, 5), (5, 2, 4), (0, 5, 4), (1, 6, 3), (3, 6, 2), (6, 4, 2), (1, 4, 6)]
        o = mesh("etoile", V, F, M[mats_[0]])
        o.data.materials.append(M[mats_[1]])
        o.data.polygons.foreach_set("material_index", [0, 1, 1, 0, 0, 1, 1, 0])
        bpy_normales(o)
        L.append(net(o, 8))
    L += [net(H.blob(tuple(c + n * s * e * .8), (.95, .95, .95), "braise_c", sub=1), 0) for s in (1, -1)]
    return L


def contrat():
    """Le contrat, roule a la ceinture : un sceau, une signature, et une ligne restee vide."""
    a, b = A3(-20.5, 12.5, 101.0), A3(-8.0, 19.5, 94.5)
    d = unit(b - a)
    L = [net(tube([a, a + d * 1.0, b - d * 1.0, b], [2.0, 2.35, 2.35, 2.0], 10, M["papier"]), 22), net(tube([a - d * .4, a + d * 2.0], [1.2, 1.2], 8, M["sombre"]), 22)]
    n = unit(A3(-.45, 1, -.1))
    n = unit(n - d * (n @ d))
    w = np.cross(d, n)
    G = lambda u, q: a + d * (3.0 + 8.4 * u)
    P = lambda u, q: a + d * (2.6 + 9.0 * u + .5 * np.sin(q * 5)) + n * (2.6 + .9 * math.sin(q * 2.2)) - A3(0, 0, 1) * (q * 12.5) + w * .2
    U, Q = np.linspace(0, 1, 7), np.linspace(0, 1, 11)
    g = np.array([[P(u, q) for u in U] for q in Q])
    L.append(coque(g, "papier", None, (0, 0, 95), .22, .2, .1, .08, 0, 8, 12, False, (0, 0, 0, 0), True, angle=30))
    N = lambda p: n
    for i in range(6):                                                             # l'ecriture
        q = .12 + .11 * i
        L.append(tirets(np.array([P(u, q) + n * .20 for u in np.linspace(.10, .92 - .12 * (i % 3), 8)]), n, "sombre_e", 1.1, .8, .13, .06))
    L.append(net(tube(np.array([P(u, .88) + n * .26 for u in np.linspace(.12, .60, 6)]), .09, 4, M["sombre_e"]), 0))
    c = P(.78, .86) + n * .2
    L += [net(q, 14) for q in cabochon(tuple(c), 1.5, 1.5, "cire", None, tuple(n), .6, 11)]
    for t in (.24, .80):
        p = a + (b - a) * t
        L.append(bague_(p, [(2.4, -.8), (2.75, -.6), (2.75, .6), (2.4, .8), (2.4, -.8)], "cuir_n", 12, tuple(d), 20))
    return L


# ------------------------------------------------------------------ Le champion
def dessins():
    x, y, pl = plan2()
    r = np.hypot(x / .62, y / .86)
    L = [pl(np.abs(r - .86) - .05), pl(np.minimum(ligne2(np.abs(x), y, [(.10, .10), (.42, .26)], .055), 9))]
    L += [pl(ligne2(np.abs(x), y, [(.12 + .13 * i, .0 - .02 * i), (.14 + .13 * i, -.46 + .12 * i)], .022)) for i in range(3)]
    L.append(pl(ligne2(x, y, [(0, .30), (0, -.16)], .03)))
    for i in range(14):                                                            # rayons griffes autour
        a = i * TAU / 14 + .2
        L.append(pl(ligne2(x, y, [(math.cos(a) * .74, math.sin(a) * .92), (math.cos(a) * .90, math.sin(a) * 1.0)], .02)))
    motif("masque", np.max(L, 0))


def champion52():
    reset()
    rig("Manny")
    dessins()
    taches("usure", 6)
    rayures("raies", ((.10, .02), (.5, .035), (.62, .02)))
    mats3(encre=S_((.026, .040, .082), lo=.55, hi=1.85), encre_t=S_((.085, .100, .150)), capuche=S_((.046, .038, .048), lo=.55, hi=1.9), sombre_e=S_((.012, .010, .014)), rouge_d=S_((.260, .042, .022), lo=.5, hi=1.6), etoffe_a=S_((.460, .080, .034), lo=.55, hi=1.5),
          pant=S_((.066, .058, .062), lo=.6, hi=1.6), bande=S_((.190, .160, .145)), fil=S_((.330, .200, .140)), papier=S_((.600, .490, .320)), cuirp=CUIR_((.085, .046, .036)), cuirb=CUIR_((.125, .062, .040)), botte=CUIR_((.046, .032, .030)), gant=CUIR_((.050, .034, .034)), cire=((.500, .030, .022), dict(rough=.28, edge=1.2, scale=.06, ao=4, bump=.05, cavity=.8)))
    matieres_()
    brode("encre", "usure", 26.0, (.014, .026, .066), None, .0, .7)
    brode("encre", "raies", 7.0, (.070, .095, .170), None, .0, .55)
    brode("pant", "usure", 18.0, (.030, .026, .030), None, .0, .6)
    brode("capuche", "usure", 20.0, (.062, .056, .070), None, .0, .6)
    brode("etoffe_a", "usure", 16.0, (.250, .035, .018), None, .0, .6)
    bd.PLANS.clear()
    bd.PLANS.update(encre=6.0, capuche=5.0, pant=5.5, cuirp=5.0, botte=4.5)
    o = []
    k = Chair(o, "homme", {"chest": .94, "neck": .96, "spine": .90, "upper": .92, "fore": .96, "mi": .95, "thigh": .93, "shin": .95})
    carrure(k, 2.8, 1.05)
    v, T = tete(k)
    capuche_(T)
    tv, D = k.vt, k.T
    T += echarpe([(153.0, 13.2, 1.9, 1.5), (155.6, 12.3, 1.8, -1.2)], "etoffe_a", 7)          # le foulard cuivre serre la capuche
    q, bas_ = drape([(-5.6, -13.0, 153.0), (-8.2, -17.6, 143.5), (-9.4, -18.5, 131.0), (-10.4, -19.0, 120.0)], (2.2, 3.2, 3.8, 3.4), (0, 10, 130), "etoffe_a", "rouge_d", "etoffe_a", 5, 1.0, 3, .4, .5, 18, 13, "chest", (0, 1, 1, 1), wave=lambda V: .2 * np.clip((144 - V[:, 2]) / 30, 0, 1) ** 1.3, ourlet=lambda x: 3.0 * np.abs(np.sin(x * 5)))
    o.append(q)
    # Manteau court, ouvert, pans en lambeaux ; doublure rouge
    tr = lambda z: np.interp(z, [40, 80, 99, 118, 138, 150], [-1.25, -1.0, -.80, -.72, -.62, -.50])
    tl = lambda z: np.interp(z, [40, 80, 99, 118, 138, 150], [1.05, .86, .72, .66, .58, .50])
    dc = dechire(34, 8, (0, 7.5), 9)
    long_ = lambda u: dc(u) * .95 - 9.0 * np.exp(-((u - .36) / .10) ** 2) - 14.0 * np.exp(-((u - .66) / .07) ** 2) + 6.0 * np.exp(-((u - .50) / .05) ** 2)
    q, G = manteau(D, tv, 147.2, 62.0, tr, tl, "encre", "encre_t", "rouge_d", 3.4, (8, 13), 9, 3.0, long_, taille=100.0, seed=5, bord=1.0, nu=104, nv=26, cotes=(0, 1, 0, 1))
    o.append(q)
    a0, b0 = float(tr(128)), float(tl(128)) - TAU
    centre_sur("encre", "masque", G, (-PI - a0) / (b0 - a0), (147.2 - 124.0) / 85.2, 24.0, (.360, .105, .050), metal=.4)
    for s in (1, -1):                                                              # coutures du dos, piece au coude du dos
        u_ = (-PI + s * .95 - a0) / (b0 - a0)
        P = bil(G, np.full((1, 18), u_), np.linspace(.08, .56, 18)[None])[0]
        n_ = lambda p: (p - (0, -1.0, p[2])) * (1, 1, 0)
        o.append(tirets(P + unit((P - (0, -1.0, 0)) * (1, 1, 0)) * .72, n_, "fil", 1.9, 1.1, .16, t="auto"))
    for u_, v_, w_, h_, m_, a_ in ((.30, .80, 4.4, 5.0, "pant", .12), (.70, .74, 3.8, 4.4, "capuche", -.10)):
        o += tags(cousu(G, u_, v_, w_, h_, .5, m_, None, "carre", a_, points="fil", sur=q), "skirt", .3)
    P = np.array([bil(G, np.array([[(-PI + x - a0) / (b0 - a0)]]), np.array([[(147.2 - 105.0) / 85.2]]))[0, 0] for x in np.linspace(-.85, .85, 13)])
    P = P + unit((P - (0, -1.0, 0)) * (1, 1, 0)) * 1.3
    o.append(ruban(P, 1.7, "cuirb", "cuivre_b", (0, 0, 1), "auto", 0, .45, .3, 18, [1] * 4, dehors=(0, 0, 105)))
    for i in (2, 10):
        o += bouton(P[i] + unit((P[i] - (0, -1.0, 105)) * (1, 1, 0)) * .5, (P[i] - (0, -1.0, 105)) * (1, 1, 0), 1.0, "cuivre_m", "auto")
    for i, (x0, y0, z0, x1, y1, z1, w0) in enumerate(((-7, 16.5, 84, -12, 36, 30, 3.6), (4, 17.5, 82, 9, 43, 22, 4.2), (13, 13.5, 86, 24, 32, 38, 3.2), (-15, 11, 88, -26, 27, 44, 2.8))):
        P = [(x0, y0, z0), (x0 * .8 + x1 * .2 + 2 * (-1) ** i, y0 * .7 + y1 * .3, z0 * .66 + z1 * .34), (x0 * .4 + x1 * .6 - 3 * (-1) ** i, y0 * .35 + y1 * .65 - 2, z0 * .30 + z1 * .70), (x1, y1, z1)]
        o.append(ruban(P, w0, "sombre_e", "braise_c" if i == 1 else None, (1, 0, 0), "skirt", lambda V, z0=z0, z1=z1: .85 * np.clip((z0 - V[:, 2]) / (z0 - z1), 0, 1) ** 1.2, .3, .16, 20, [1, .95, .8, .06], vrille=[0, .25 * (-1) ** i, -.35 * (-1) ** i, .5], dehors=(0, 0, 60)))      # son ombre, qui n'a pas signe
    # Plastron de cuir : poitrine d'une piece, trois lames sur le ventre, sangles
    corsage(k, D, lambda a: 143.0 - 9.0 * np.exp(-(a / .30) ** 2) - 14.0 * np.exp(-((np.abs(a) - 1.55) / .35) ** 2), lambda a: 117.5 - 3.0 * np.cos(a), "cuirp", "cuivre_b", 1.1, .9, .9, .5, None, .7)
    for i, z_ in enumerate((113.5, 107.8, 102.1)):
        o.append(bague(tv, D, z_, 3.5, 0, 0, "cuirp" if i % 2 == 0 else "cuirb", "cuivre_b", 1.0 + .2 * i, .8, t="belly"))
    for x_, z_ in ((-7.4, 133.5), (7.4, 133.5), (-9.8, 124.5), (9.8, 124.5)):
        p = tv.onto(D, [(x_, 0, z_)], (0, -1, 0), 2.3)[0]
        o.append(tag(net(H.blob(tuple(p), (.95, .6, .95), "cuivre_m", sub=1), 18), "chest"))
    for z_, tl_ in ((128.5, .05), (121.0, -.06)):
        o.append(bague(tv, D, z_, 1.05, tl_, 0, "cuir_n", None, 1.9, .5, t="chest"))
        p = tv.onto(D, [(3.6, 0, z_ - tl_ * 3)], (0, -1, 0), 3.4)[0]
        o += tags(boucle4(p, (0, -1, 0), (0, 0, 1), 3.2, 2.5, "cuivre_m", .36), "chest")
    # Ceinture, sacoches, etoiles, contrat
    obi(k, 97.5, 3.2, "cuirb", "cuivre_b", 2.3, .9, "pelvis", 60)
    p = tv.onto(D, [(0, 0, 97.5)], (0, -1, 0), 4.0)[0]
    o += tags(boucle4(p, (0, -1, 0), (0, 0, 1), 6.0, 5.4, "cuivre_m", .75), "pelvis")
    o += poche_((14.5, -11.5, 92.5), 3.3, 2.0, 3.8, "cuirb", "cuirp", "cuivre_m")
    for i in range(3):
        c = A3(-11.0 - 4.4 * i, -14.6 + 3.6 * i, 91.0 - .8 * i)
        n_ = unit(A3(-.35 - .3 * i, -1 + .25 * i, .05))
        o += tags(etoile_(c + n_ * .8, n_, (.3 * (-1) ** i, 0, 1), 4.3), "pelvis", .05)
        o.append(tag(poutre([c + (0, 0, 6.6), c + (0, 0, 3.0), c - n_ * .4], [1.0, 1.0, .8], [.25], "cuir_n", tuple(n_), 4, 8, 5, 20), "pelvis", .05))
    o += tags(contrat(), "pelvis", .06)
    # Bras : manche droite arrachee au coude, manche gauche longue ; lames de cuivre, gants
    mr = fourreau(k.b, k.a, (.10, 1.12), ([.10, .35, .70, 1.0, 1.12], [7.7, 7.4, 7.4, 7.0, 3.6]), "encre", None, 5, .8, 22, 44, seed=5, nv=18)
    dr = dechire(18, 4, (0, 3.2), 3)
    P = getV(mr)
    dg, fg, lg = repere(k.b, k.a)
    t_ = (P - k.b) @ unit(k.a - k.b)
    an = np.arctan2((P - k.b) @ lg, (P - k.b) @ fg) / TAU + .5
    setV(mr, P + unit(k.a - k.b) * (dr(an) * .55 * sstep(8, 2, t_))[:, None])
    k.membre(couture_sur(mr, k.b, k.a, 2.6, .2, .95, pas=1.9), "auto", "r")
    k.membre(mr, "auto", "r")
    ml = fourreau(k.b, k.a, (-.12, 1.12), ([-.12, .2, .60, .85, 1.02, 1.12], [6.9, 7.2, 7.3, 7.3, 6.8, 3.6]), "encre", None, 5, .8, 26, 44, fronce=((.0, .10, 40, .8),), seed=8, nv=20)
    GA = gaine_grille(k.vb, k.A, k.b, k.a, 3.0)
    for q in cousu(GA, (1.7 + PI) / TAU, .78, 3.8, 4.6, .4, "pant", None, "carre", .1, tuple((k.a + k.b) / 2), points="fil", sur=ml):
        k.membre(q, "auto", "l")
    k.membre(ml, "auto", "l")
    k.membre(fourreau(k.c, k.b, (.26, 1.12), ([.26, .6, 1.12], [6.0, 6.7, 6.6]), "encre", "encre_t", 4, .6, 16, 40, .5, .9, (1, 0), seed=9, dos=True, nv=12), "lowerarm_l", "l")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (.04, 1.05), .5, "bande", None, 0, 0, ((.2, .1, 50, .5), (.6, .1, 50, .5)), 22, 34, .4, nv=12, far=16), "lowerarm_l", "r")
    lames_bras(k, "cuivre_m", "cuivre_b", .08, .80, 4, 1.0, 1.55, (.62, .50, .60), 2.4)
    for t in (.16, .44, .70):
        anneau_membre(k, k.vb, k.A, k.c, k.b, t, .65, 1.3, "cuir_n", None, .5, .3, "lowerarm_l", "lr", 28, far=16)
    o.append(gant_(k, -1, "gant"))
    o.append(gant_(k, 1, "gant"))
    for d in ("thumb", "index", "middle", "ring", "pinky"):                          # doigts gauches griffes de cuivre
        a1, a2, a3 = (A3(*j(d + "_0%d" % i, 1)) for i in (1, 2, 3))
        e_ = unit(a3 - a2)
        for p0, p1, r in ((a1, a2, 1.12), (a2, a3, 1.02)):
            q_ = unit(p1 - p0)
            m_ = (p0 + p1) / 2
            o.append(tag(bague_(m_, [(r * .80, -.9), (r, -.8), (r * 1.06, .5), (r * .85, .8), (r * .80, -.9)], "cuivre_m", 9, tuple(q_), 14), "hand_l"))
        o.append(tag(net(pointe([a3 + e_ * .2, a3 + e_ * 3.2 + (0, 0, -.2), a3 + e_ * 6.6 + (0, 0, -1.6), a3 + e_ * 8.6 + (0, 0, -3.6)], 1.08, .05, "cuivre_m", 7, 9, None, [1, .92, .5, .03]), 14), "hand_l"))
    # Epaule droite : trois lames de cuivre martele qui se recouvrent, rivees ; gauche : rien, la capuche suffit
    c = k.a + A3(-.6, .2, -2.6)
    for i, (e0_, e1_, R, la) in enumerate(((.95, 1.80, 12.2, .95), (.35, 1.12, 12.7, 1.04), (-.42, .52, 13.2, 1.05))):
        u, w = np.linspace(-1, 1, 21)[None], np.linspace(0, 1, 8)[:, None]
        el = e0_ + (e1_ - e0_) * w + .10 * np.cos(u * 2.4) * w
        b_ = u * la
        Rr = R + .5 * w + .35 * np.exp(-(b_ / .12) ** 2)
        G_ = c + np.stack(np.broadcast_arrays(np.cos(b_) * np.sin(el) * Rr, np.sin(b_) * Rr * .92, np.cos(b_) * np.cos(el) * Rr), 2)
        k.membre(net(tailler(coque(G_, "cuivre_q", "cuivre_b", tuple(c), .9, .7, .3, .18, -.6, 22, 9, False, (1, 1, 1, 1), angle=14), 1.9, .45), 14), "pad_l", "r")
        for u_ in (3, 10, 17):
            p = G_[1, u_] + unit(G_[1, u_] - c) * 1.0
            k.membre(net(H.blob(tuple(p), (.62, .62, .62), "or_a", sub=1), 18), "pad_l", "r")
    # Pantalon, pieces, jambiere a gauche, bandes a droite, bottes
    A_, B_ = k.p + (0, 0, 24), k.h + (.4, 0, 0)
    jb = fourreau(A_, B_, (0, 1), ([0, .10, .20, .30, .42, .55, .80, 1], [5.6, 6.4, 8.6, 9.0, 8.8, 9.6, 10.2, 9.8]), "pant", None, 6, .9, 34, 56, fronce=((.18, .06, 44, 1.0), (.38, .07, 34, .8)), seed=4, nv=30)
    for a_ in (1.57, PI - .15):
        k.membre(couture_sur(jb, A_, B_, a_, .20, .95, pas=2.1, l=1.25), "auto")
    pieces_jambe(k, jb, [(.10, 53, 5.4, 6.4, "cuirb", None, "carre", .08, "r"), (.05, 54, 4.8, 5.2, "encre", None, "losange", .0, "l"), (2.6, 76, 4.2, 5.0, "encre", None, "carre", .10, "l"), (-2.7, 68, 3.8, 4.4, "cuirb", None, "carre", -.12, "r")], A_, B_)
    k.membre(jb)
    m0 = k.h + (k.g - k.h) * .42                                                    # bretelle de cuisse, a gauche, deux etoiles
    for t in (.34, .52):
        c_ = k.h + (k.g - k.h) * t
        k.membre(fourreau(c_ - (0, 0, 1.2), c_ + (0, 0, 1.2), (0, 1), ([0, 1], [11.3, 11.5]), "cuir_n", None, 0, 0, 4, 36, .6, .3, (0, 0), nv=3), "thigh_l", "l")
    d = unit(A3(.95, -.32, 0))
    for i, z_ in enumerate((1.6, -5.4)):
        for q in etoile_(m0 + d * 12.6 + (0, 0, z_), d, (0, .3, 1), 4.0):
            k.membre(q, "thigh_l", "l")
    F = chausse(k, "botte", "sombre", 34, 1.0, 1.04)
    semelle(k, F, "sombre", 2.2)
    bout(k, F, "acier_n")
    sangles_nettes(k, F, (12, 18), "cuir_n", "cuivre_m", 1.0)
    for i, (z0, z1) in enumerate(((13, 24), (22, 33), (31, 44))):
        piece_jambe(k, F, z0, z1, -1.05 + .05 * i, 1.05 - .05 * i, "acier_n", "cuivre_m", 1.5 + .35 * i, "l", "calf_l", 13, 6, .7, .45, bombe=.8)
    for q in bandage(k.vj, F, k.p + (0, 0, 8), k.p + (0, 0, 30), .1, .95, 7, 1.5, "bande", .7, 7, r=16):
        k.membre(q, "calf_l", "r")
    allege(o, ("botte", "gant"), .5)
    o += [to_hand(q, -1) for q in griffe_double()]
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
