"""Kaoru, le Maitre des Cerfs-volants : veilleur de vent du port flottant de Hoshira, une raie et une carpe de papier au bout du fil (voir CHAMPIONS_60.md, 32).

Lancer : pool.ps1 'h_kaoru:croquis32' | 'h_kaoru:champion32' | 'h_kaoru:arme32'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot30 import *

brancher(sys.modules[__name__])
_coque = bd._coque

TEINT = (.520, .325, .235)
BRUN, PAILLE = A3(.085, .050, .036), A3(.300, .185, .105)
CIEL = (.40, .80, 1.0)


# ------------------------------------------------------------------ Matieres
def matieres_():
    matieres()
    mk("laque", (.022, .062, .135), .16, .0, lo=.45, hi=2.1, edge=2.4, scale=.04, ao=5, bump=.02, cavity=.9)
    mk("laque_c", (.105, .330, .560), .18, .0, lo=.55, hi=1.6, edge=1.6, scale=.04, ao=5, bump=.02, cavity=.9)
    mk("bambou", (.430, .300, .150), .5, .0, lo=.5, hi=1.5, edge=1.3, scale=.12, ao=4, bump=.06, cavity=.9)
    acier_("fil_m", (.430, .500, .600), rough=.26, lo=.5, hi=1.6)
    braise_("fil_a", (.46, .82, 1.0))
    braise_("ciel_a", (.16, .62, 1.0))
    for n, c in (("laque", (.04, .10, .20)), ("laque_c", (.16, .46, .72)), ("bambou", (.52, .38, .2)), ("fil_m", (.55, .62, .72)), ("fil_a", (.65, .9, 1)), ("ciel_a", (.3, .75, 1))):
        M[n].diffuse_color = (*c, 1)


def bobineau(c, d, r, h, mat, joue="laque", bout="fil_m", n=9):
    """Bobine de fil : deux joues laquees, un ventre raye."""
    c, d = np.asarray(c, float), unit(d)
    L = [bague_(c + d * s * h * .5, [(r * .30, -.09 * h), (r * .9, -.09 * h), (r, 0), (r * .9, .09 * h), (r * .30, .09 * h), (r * .30, -.09 * h)], joue, 12, tuple(d)) for s in (1, -1)]
    k = np.linspace(-.42, .42, n)
    L.append(net(tube([c + d * h * x for x in k], [r * (.74 + (.07 if i % 2 else 0)) for i in range(n)], 10, M[mat]), 14))
    L += [net(tube([c + d * s * h * .56, c + d * s * h * .72], [r * .32, r * .26], 8, M[bout]), 22) for s in (1, -1)]
    return L


# ------------------------------------------------------------------ L'arme
def devidoir():
    """Grand devidoir laque : une roue-moulinet, l'arceau qui guide le fil d'argent, et le fil qui part au vent."""
    L = []
    L.append(net(lathe([(1.2, -72), (1.75, -68), (1.7, -20), (1.75, 14), (2.3, 34), (2.9, 42)], 8, M["laque"], "fut"), 14))
    for a in range(4):                                                              # filets d'argent sur les pans
        b = a * TAU / 4 + PI / 4
        d = A3(math.cos(b), math.sin(b), 0)
        L.append(net(tube([d * 1.72 + (0, 0, -64), d * 1.80 + (0, 0, -44)], [.05, .34], 4, M["laque_c"]), 20))
    poignee(L, -10, 10, 1.85, "cuirb" if "cuirb" in M else "cuir", "fil_a", 1.5, .95)
    bagues(L, [(-11.5, 1.5, 2.8), (11.5, 1.5, 2.8), (-66, 1.3, 2.6), (40, 1.7, 3.7)], "argent_a")
    L += bobineau((0, 0, -30), (0, 0, 1), 5.4, 14, "fil_a", "laque_c")
    L.append(net(pointe([(0, 0, -70), (0, 0, -76), (0, 0, -88)], 2.0, .05, "argent_a", 10, 6, None, [.7, 1.1, .04]), 16))
    # La roue
    c, R = A3(0, 0, 66), 17.5
    for s in (1, -1):
        x = A3(s * 3.9, 0, 0)
        L.append(bague_(c + x, [(R - 3.6, -.9), (R - .8, -.9), (R, 0), (R - .8, .9), (R - 3.6, .9), (R - 3.6, -.9)], "laque", 40, (1, 0, 0), 24))
        L.append(anneau_(c + x * 1.24, (0, 1, 0), (0, 0, 1), R - 3.5, .36, "argent_a", 41, 5))
        L.append(anneau_(c + x * 1.24, (0, 1, 0), (0, 0, 1), R - .7, .30, "tranchant", 41, 5))
        for i in range(6):
            a = i * TAU / 6 + .26
            d = A3(0, math.sin(a), math.cos(a))
            L.append(poutre([c + x + d * 3.0, c + x + d * 8.5, c + x + d * (R - 3.4)], [1.7, .85, 1.5], [.55, .55, .55], "laque_c" if i % 2 else "laque", (1, 0, 0), 4, 8, 6, 20))
        L.append(bague_(c + x, [(1.6, -1.3), (4.0, -1.1), (4.6, 0), (4.0, 1.1), (1.6, 1.3), (1.6, -1.3)], "argent_a", 20, (1, 0, 0), 22))
    k = np.linspace(-3.4, 3.4, 11)                                                   # le fil bobine
    L.append(net(tube([c + (x, 0, 0) for x in k], [9.6 + 1.3 * math.cos(x / 3.4 * 1.2) + (.35 if i % 2 else -.15) for i, x in enumerate(k)], 26, M["fil_m"]), 14))
    for i in range(4):
        a = np.linspace(0, TAU, 31)
        L.append(net(tube(np.stack([(i - 1.5) * 1.7 + .9 * np.sin(a + i * 1.7), np.sin(a) * 11.4, c[2] + np.cos(a) * 11.4], 1), .34, 5, M["fil_a"]), 0))
    L.append(net(tube([c - (7.6, 0, 0), c + (7.6, 0, 0)], [1.5, 1.5], 10, M["argent_a"]), 22))
    for s in (1, -1):
        L += cabochon(tuple(c + (s * 7.4, 0, 0)), 1.9, 1.9, "ciel_a", "argent_a", (s, 0, 0), .9, 12, .5)
        q = tranche([(s * 1.2, 0, 39), (s * 5.4, 0, 46), (s * 6.6, 0, 56), (s * 6.5, 0, 68.5)], [(0, 2.6), (.5, 1.7), (.86, 2.0), (1, 1.2)], [(0, 2.6), (.5, 1.7), (.86, 2.0), (1, 1.2)], [(0, .9), (1, .7)], [(-1, .3, "laque"), (-.55, 1, "laque_c"), (.55, 1, "laque"), (1, .3, None)], 18, nrm=(1, 0, 0) if 0 else unit(A3(1, 0, .15 * -s)), angle=20)
        L += q
    for i in range(6):                                                               # pales de moulin a vent sur la jante
        a = i * TAU / 6 + .05
        P = [c + A3(0, math.sin(a + t), math.cos(a + t)) * r for r, t in ((R - 1.6, 0), (R + 3.6, .13), (R + 6.6, .34), (R + 7.4, .60))]
        L += tranche(P, [(0, 2.6), (.4, 2.2), (1, 0)], [(0, 2.6), (.4, 1.7), (1, 0)], [(0, 1.5), (1, .12)], [(-1, .05, "tranchant"), (-.35, .9, "laque_c"), (.35, .9, "tranchant"), (1, .05, None)], 13, angle=18)
    # Manivelle
    p0, p1 = c + A3(8.2, 0, 0), c + A3(8.8, 4.6, -7.6)
    L += [poutre([p0, (p0 + p1) / 2, p1], [1.3, .85, 1.1], [.45, .45, .45], "argent_a", (1, 0, 0), 4, 8, 5, 20), net(lathe([(0, 0), (1.3, .2), (1.6, 1.6), (1.2, 4.6), (.9, 5.2), (0, 5.4)], 10, M["bambou"], "bouton"), 24)]
    V = getV(L[-1])
    setV(L[-1], np.stack([V[:, 2], V[:, 1], -V[:, 0]], 1) + p1)
    # Arceau
    C = [(0, -2.2, 42), (0, -17, 44), (0, -28, 56), (0, -29.5, 76), (0, -20, 95), (0, -4, 104), (0, 11, 104)]
    W = [(0, 2.9), (.25, 2.6), (.6, 1.8), (1, .9)]
    L += tranche(C, W, W, [(0, 1.7), (.6, 1.2), (1, .7)], [(-1, .10, "tranchant"), (-.55, .85, "laque"), (-.10, 1.0, "laque_c"), (.40, .85, "laque"), (1, .15, None)], 46, angle=18)
    for t, z in (((-28, 57), 0), ((-27.5, 82), 0), ((-12, 101), 0)):                     # guides et ligatures
        L.append(net(H.blob((0, *t), (1.7, 2.0, 2.0), "argent_a", sub=2), 20))
    P = [(0, 3, 43), (0, 14, 40), (0, 22, 45), (0, 24, 54)]                               # contrepoids en croissant
    L += tranche(P, [(0, 2.3), (.4, 2.4), (1, 0)], [(0, 2.3), (.4, 1.9), (1, 0)], [(0, 1.5), (1, .1)], [(-1, .06, "tranchant"), (-.3, .9, "laque"), (.4, .9, "laque_c"), (1, .06, None)], 18, angle=18)
    an = A3(0, 13.6, 104)
    L.append(anneau_(an, (0, 1, 0), (0, 0, 1), 2.6, .62, "argent_a", 19, 6))
    # Le fil : de la roue a l'anneau, puis au vent
    P = [(0, -10.5, 70), (0, -9, 86), (0, 2, 98), tuple(an), (1.5, 19, 103), (0, 24, 97), (-2.5, 21, 91), (-1, 16, 90), (2, 13, 94)]
    S = spline(np.array(P, float), 60)
    L.append(net(tube(S, np.interp(np.linspace(0, 1, 60), [0, .85, 1], [.40, .40, .06]), 5, M["fil_a"]), 0))
    for i, t in enumerate((30, 37, 44)):                                             # fanions de papier noues au fil
        p, d = S[t], unit(S[t + 1] - S[t - 1])
        n = unit(np.cross(d, (1, 0, 0)))
        n = n if n[2] < 0 else -n
        L.append(net(pointe([p, p + n * 3.0, p + n * (7.6 - i)], 1.9, .05, "laque_c" if i % 2 else "argent_a", 4, 6, (tuple(np.cross(d, n)), .18), [1, .6, .03]), 14))
    return L


arme_seule = devidoir


# ------------------------------------------------------------------ Les cerfs-volants
def repere_(c, nez, haut):
    """Local (x travers, y vers le nez, z dessus) -> monde."""
    f = unit(nez)
    h = unit(np.asarray(haut, float) - f * (np.asarray(haut, float) @ f))
    B_ = np.stack([np.cross(f, h), f, h], 1)
    return lambda P: np.asarray(P, float) @ B_.T + np.asarray(c, float)


def raie(c, nez, haut, attache):
    """Raie manta de papier peint : ailes, baguettes de bambou, deux cornes, longue queue nouee."""
    W_ = repere_(c, nez, haut)
    S = 38.0
    av, ar = lambda u: 21 - 25 * np.abs(u) ** 1.7, lambda u: -19 + 12.5 * np.abs(u) ** .75

    def f(u, w, off=0.0):
        a = np.abs(u)
        y = av(u) + (ar(u) - av(u)) * w
        z = 9.5 * a ** 1.5 + 3.4 * (1 - a ** 2) * np.sin(np.clip(w, 0, 1) * PI) ** .8 - 2.2 * np.sin(np.clip(w, 0, 1) * PI) * np.sin(np.clip((a - .12) / .75, 0, 1) * PI) + off
        return np.stack(np.broadcast_arrays(S * u, y - 3.5 * a ** 3, z), -1)
    dess = W_((0, 0, -60))
    U, V = np.meshgrid(np.linspace(-1, 1, 33), np.linspace(0, 1, 15))
    L = [coque(W_(f(U, V)), "papier", "laque_c", dess, .35, .8, .14, .10, 0, 34, 14, False, (1, 1, 1, 1), True, doublure="ciel", angle=22)]
    for s in (1, -1):                                                                 # peinture : ailes bleues, taches, rayons
        for u0, u1, w0, w1, m_ in ((.26, .97, .10, .34, "ciel"), (.20, .86, .66, .84, "ciel"), (.40, .92, .44, .54, "marine")):
            U, V = np.meshgrid(np.linspace(u0, u1, 13), np.linspace(-1, 1, 5))
            t = (U - u0) / (u1 - u0)
            w = (w0 + w1) / 2 + V * (w1 - w0) / 2 * np.sin(np.clip(t * .94 + .03, 0, 1) * PI) ** .6
            L.append(_coque(W_(f(U * s, w, 1.0)) if s > 0 else W_(f(U * s, w, 1.0))[:, ::-1], m_, None, dess, .16, .2, .06, .06, 0, 12, 4, False, (0, 0, 0, 0), False, angle=24))
        a = np.linspace(0, TAU, 21, endpoint=False)[None]                               # oeil peint
        for r0, m_, h in ((4.2, "marine", 1.05), (3.1, "papier", 1.25), (1.9, "lueur", 1.45)):
            q = np.linspace(.05, 1, 4)[:, None] * r0
            G = f((s * 9.0 + np.cos(a) * q) / S, .27 + np.sin(a) * q / 38, h)
            L.append(_coque(W_(G[::-1]), m_, None, dess, .16, .2, .06, .06, 0, 20, 3, True, (0, 0, 0, 0), False, angle=24))
        P = W_(f(np.linspace(0, .98, 12) * s, .10 + .10 * np.linspace(0, 1, 12), -.9))      # baguettes
        L.append(net(tube(P, np.linspace(.75, .4, 12), 6, M["bambou"]), 24))
        L.append(petale(W_((s * 5.0, 18.5, 1.0)), W_((s * 9, 30, 1)) - W_((s * 5, 18.5, 1)), W_((-s * 30, 0, 6)) - W_((0, 0, 0)), 14.5, 3.0, "ciel", "laque_c", .45, .3, .25, 10, 7, .4))
        for t in (.52, .97):                                                             # rubans au bout des ailes
            p = W_(f(np.array(s * t), np.array(.96), 0))
            d0 = -unit(nez)
            q = np.cross(d0, unit(haut))
            L.append(ruban([p, p + d0 * 7 + q * 2.0 * s, p + d0 * 14 - q * 1.6 * s, p + d0 * (22 if t < .9 else 27) + q * 2.0 * s], 1.0, "papier" if t < .9 else "ciel", None, tuple(q), "chest", 0, .22, .3, 16, [.6, 1, .9, .3], vrille=[0, .6, -.5, .8]))
    L.append(net(tube(W_([(0, 21, -.9), (0, 8, 1.6), (0, -8, 1.8), (0, -22, -.6)]), [.5, .85, .85, .6], 6, M["bambou"]), 24))
    nz, hz = unit(nez), unit(haut)                                                       # queue
    tr = np.cross(nz, hz)
    b = W_((0, -20, 0))
    P = [b, b - nz * 14 + tr * 5, b - nz * 30 - tr * 4 - hz * 2, b - nz * 47 + tr * 5 - hz * 1, b - nz * 66 - tr * 3 + hz * 3, b - nz * 82 + tr * 4 + hz * 7]
    L.append(ruban(P, 1.7, "papier", "laque_c", tuple(tr), "chest", 0, .3, .35, 44, [.8, 1, 1, .9, .7, .15], vrille=[0, .7, -.7, .7, -.5]))
    S_t = spline(np.array(P), 44)
    for i, k in enumerate((9, 17, 25, 33)):
        for s in (1, -1):
            q = tr * s + nz * .2
            L.append(net(pointe([S_t[k], S_t[k] + q * 3, S_t[k] + q * (6.2 - .6 * i)], 2.3 - .2 * i, .05, "ciel" if i % 2 else "marine", 5, 6, (tuple(hz), .16), [.15, .62, 1]), 14))
    m = W_((0, 4, -13))                                                                 # bride et fil
    for p in ((0, 16, -.5), (-13, 0, 0), (13, 0, 0), (0, -14, 0)):
        L.append(net(tube([W_(p), m], .16, 4, M["fil_a"]), 0))
    a = np.asarray(attache, float)
    L.append(net(tube(spline([m, (m + a) / 2 + A3(0, 5, -7), a], 22), .24, 5, M["fil_a"]), 0))
    return L


def carpe(c, nez, haut, attache):
    """Carpe de papier, bouche ouverte au vent : ecailles peintes, nageoires, deux longues voiles de queue."""
    W_ = repere_(c, nez, haut)
    n, m = 25, 26
    s = np.linspace(0, 1, n)
    cy = 31 - 62 * s
    cx = 5.0 * np.sin(s * 4.4 + .4) * s
    cz = 2.5 * np.sin(s * 3.0)
    R = np.interp(s, [0, .06, .18, .38, .62, .82, 1], [6.4, 7.6, 9.0, 9.8, 7.4, 4.4, 3.2])
    a = np.linspace(0, TAU, m, endpoint=False)
    G = np.stack([cx[:, None] + np.sin(a) * R[:, None] * .80, np.repeat(cy[:, None], m, 1), cz[:, None] + np.cos(a) * R[:, None] * 1.12], 2)
    H_ = W_(G)
    cen = W_(np.stack([cx, cy, cz], 1))
    L = [coque(H_[:8], "papier", "laque_c", tuple(cen[4]), .35, .9, .2, .12, 0, 26, 7, True, (0, 1, 0, 0), True, doublure="marine", angle=24),
         coque(H_[7:], "papier_c", None, tuple(cen[15]), .35, .5, .1, .1, 0, 26, 18, True, (0, 0, 0, 0), True, doublure="ciel", angle=24)]
    P = W_(np.stack([np.sin(a) * 5.4, np.full(m, 31.4), np.cos(a) * 7.4], 1))
    L.append(net(tube(np.concatenate([P, P[:1]]), .72, 6, M["argent_a"]), 24))
    L.append(tag(_coque(W_(np.stack([G[0] * (.93, 1, .93) + (0, 0, 0), G[3] * (.55, 1, .55) + (0, 0, 0)])), "marine", None, tuple(W_((0, 90, 0))), .1, .1, .03, .03, 0, 24, 3, True, (0, 0, 0, 0), True), "chest"))
    nor = lambda x: W_(x) - W_((0, 0, 0))
    for q in (1, -1):
        e_ = A3(q * 6.8, 22.5, 3.4)                                                       # yeux ronds
        for r_, m_, h in ((3.3, "marine", 0), (2.6, "papier", .30), (1.5, "lueur", .55), (.75, "sombre", .75)):
            L.append(tournage(W_(e_ + A3(q * h, 0, 0)), [(r_, -.5), (r_, .1), (r_ * .8, .4), (0, .5)], m_, 16, tuple(nor((q, .12, .18))), 0))
        L.append(net(tube(W_(spline(np.array([(q * 3.6, 30.5, -4), (q * 7.5, 36, -7.5), (q * 9.5, 34, -12), (q * 9.0, 29, -14)], float), 11)), np.linspace(.55, .06, 11), 5, M["laque_c"]), 22))       # barbillons
        L.append(petale(W_((q * 7.0, 13, -4.0)), nor((q * .85, -.75, -.55)), nor((0, .2, 1)), 17, 5.0, "ciel", "laque_c", .22, .3, .22, 10, 9, .5))
        L.append(petale(W_((q * 5.5, -4, -5.0)), nor((q * .75, -.95, -.5)), nor((0, .2, 1)), 11, 3.4, "papier", "laque_c", .22, .3, .22, 8, 7, .45))
    for i in range(11):                                                                  # collerette d'ecailles entre tete et corps
        b = i * TAU / 11
        d = A3(math.sin(b) * .8, 0, math.cos(b) * 1.12)
        k = 8
        L.append(petale(W_(A3(cx[k], cy[k] + 1.5, cz[k]) + d * R[k] * 1.03), nor(d * .12 + (0, -1, 0)), nor(d), 7.4, 2.9, "papier_c" if i % 2 else "ciel", None, .10, .25, .2, 6, 5))
    t = np.linspace(.20, .74, 15)                                                         # dorsale
    i = t * (n - 1)
    base_ = W_(np.stack([np.interp(i, range(n), cx), np.interp(i, range(n), cy), np.interp(i, range(n), cz + R * 1.10)], 1))
    dr = nor((0, -.55, 1))
    h_ = 9.5 * np.interp(t, [.20, .28, .5, .74], [.25, 1, .72, .30]) * (1 + .10 * (np.arange(15) % 2))
    G2 = np.stack([base_ + unit(dr) * (h_[:, None] * q) + nor((1, 0, 0)) * (.8 * np.sin(np.arange(15) * .9) * q)[:, None] for q in np.linspace(1, 0, 5)])
    L.append(coque(G2, "ciel", "laque_c", tuple(W_((-60, 0, 10))), .28, .5, .12, .08, 0, 16, 5, False, (1, 0, 1, 1), True, doublure="papier", angle=24))
    b = W_((cx[-1], cy[-1], cz[-1]))                                                     # queue : quatre voiles
    y_, z_, x_ = nor((0, -1, 0)), nor((0, 0, 1)), nor((1, 0, 0))
    for q, l, m_, w_ in ((.85, 34, "papier_c", 3.6), (-.85, 30, "ciel", 3.4), (.28, 24, "papier", 2.8), (-.3, 26, "papier", 2.6)):
        P = [b + z_ * q * 1.5, b + y_ * l * .33 + z_ * q * 6 + x_ * 1.5, b + y_ * l * .68 + z_ * q * 11 - x_ * 2.5, b + y_ * l + z_ * q * 12.5 + x_ * 3]
        L.append(ruban(P, w_, m_, "laque_c", tuple(z_), "chest", 0, .3, .4, 20, [.6, 1.0, 1.15, .75, .12], vrille=[0, .35, -.45, .5]))
    m_ = W_((0, 41, 0))
    for p in ((5.0, 31.4, 2), (-5.0, 31.4, 2), (0, 31.4, -7)):
        L.append(net(tube([W_(p), m_], .16, 4, M["fil_a"]), 0))
    a_ = np.asarray(attache, float)
    L.append(net(tube(spline([m_, (m_ + a_) / 2 + A3(4, 6, -5), a_], 20), .24, 5, M["fil_a"]), 0))
    return L


# ------------------------------------------------------------------ La tete
def tete(k):
    clair = tuple(np.minimum(np.array(TEINT) * 1.2, 1))
    v, T = tete4(k, TEINT, dict(menton=(0, -.25, .05), angle=(-.15, 0, .05), arcade=(0, -.25, 0), racine=(.05, -.10, 0), nez=(0, -.35, .05), base_nez=(0, -.05, 0), pommette=(.10, -.20, .10), joue=(-.30, .35, 0), bouche=(.15, 0, .05), levre=(0, -.05, 0), tempe=(-.10, .05, 0), oreille=(.20, 0, 0)), 13000, 1.0,
                 iris=(.18, .52, .78), sourcil=tuple(BRUN * .9), levres=(.400, .190, .150), fronce=-.05, epais=1.05, barbe=.95, poil=tuple(BRUN * 1.1), taches=26, regard=(-.10, .10),
                 sourcils=[(1.35, 2.05), (2.6, 2.75), (4.2, 3.35), (5.5, 3.05), (6.4, 2.25)],
                 marques=[([(1.75, -2.6), (2.7, -4.1), (3.3, -5.6)], [.02, .08, .02], tuple(np.array(TEINT) * (.55, .42, .40)), .5, True), ([(5.1, .1), (5.9, .35), (6.6, .3)], [.05, .04, .01], tuple(np.array(TEINT) * (.55, .42, .40)), .5, True), ([(-4.9, -1.6), (-1.5, -2.1), (1.5, -2.1), (4.9, -1.6)], [.10, .50, .50, .10], (.62, .27, .19), .22, False)])
    cap = v.nu - .5
    T.append(tag(tailler(crane_cheveux(v, BRUN * .9, 7.0, 1.6, -6.8, .75, .6, 5.5, gonfle=.6, pointe_=.6), 2.6, .8), "head"))
    g = np.random.default_rng(5)
    noeud = np.array((.10, .98, .16))                                                      # tout part vers l'attache, derriere
    L, F_ = [], []
    for a in np.linspace(-1.75, 1.75, 25):                                                 # front et tempes, tires en arriere
        d0 = np.array((math.sin(a) * .95, -math.cos(a) * .88, .43 - .11 * abs(a)))
        m = np.array((math.sin(a) * .85, .18, .80 - .34 * abs(a)))
        L.append([tuple(d0), tuple((d0 + m) / 2 + (0, 0, .15)), tuple(m), tuple((m + noeud * 1.6) / 2), tuple(noeud)])
    for a in np.linspace(-1.0, 1.0, 9):                                                    # nuque relevee
        L.append([(math.sin(a) * .9, math.cos(a) * .8, -.72), (math.sin(a) * .8, .95, -.35), (math.sin(a) * .4, 1.0, 0), tuple(noeud)])
    T += peignees(v, cap, L, BRUN * 1.1, PAILLE * 1.1, 1.55, 6, larg=(.10, .85, 1.1, .95, .40), ep=.55, l0=.40, l1=1.55, var=(.7, 1.45))
    n0 = sur_crane(v, cap, [tuple(noeud)] * 2, 1.0, 1.0, n=2)[0]
    T.append(tag(bague_(n0 + (0, .8, .4), [(1.5, -1.3), (2.6, -1.1), (2.8, 0), (2.6, 1.1), (1.5, 1.3), (1.5, -1.3)], "argent_a", 14, (.25, .85, .45)), "head"))
    for i in range(15):                                                                    # queue de cheval prise par le vent, vers sa gauche
        q = (i % 5 - 2) / 2
        r = (i // 5 - 1)
        l = 1 + .12 * g.normal()
        P = [n0 + (q * .7, .6, r * .7), n0 + (3.0 + q, 5.0 + r, 2.2 + q * .6), n0 + (11 * l, 9.5 + r * 1.5, -2.0 + q * 2.2), n0 + (20 * l, 10 + r * 2 + q, -9.5 + q * 3.0), n0 + (30 * l, 8 + r * 2, -12.5 + q * 4.5 + g.normal())]
        T.append(tag(meche4(P, 1.55 * g.uniform(.75, 1.2), BRUN * g.uniform(1.0, 1.6), PAILLE * g.uniform(.9, 1.5), 11, (.55, 1, 1.05, .75, .04), ep=.5, vrille=g.uniform(-.5, .5)), "hair"))
    for x, z, l, w in ((3.0, 7.4, 8.5, .75), (4.6, 6.4, 11, .65), (-2.2, 7.6, 7.0, .62), (-5.8, 5.2, 9.5, .60), (6.2, 4.6, 7.5, .5)):      # meches libres au vent
        p = v.onto(v.nu, [e0(x, -16, z)], (0, -1, 0), .4)[0]
        T.append(tag(meche4([p, p + (1.2, -1.9, .6), p + (3.0, -2.2, -l * .32), p + (4.2 + .2 * l, -1.4, -l * .62)], w, BRUN * 1.3, PAILLE * 1.3, 9, (.5, 1, .9, .55, .03), vrille=.4), "head"))
    T.append(tag(tailler(couronne_cheveux(v, BRUN * 1.0, bas=((0, -14), (60, -14), (80, -10), (95, -6), (100, 0)), haut=((0, -8.75), (14, -8.6), (24, -7.7), (34, -6.2), (58, -4.4), (76, -2.2), (90, 1.0), (97, 0), (101, -30)), ep=.22, freq=9.0, faces=1500), 1.6, .4), "head"))
    for rg, (h0, nb, l, w) in enumerate(((-1.06, 9, .8, .95), (-.96, 13, .85, .95), (-.86, 16, .85, .90), (-.76, 17, .80, .80), (-.66, 16, .70, .70))):    # barbe courte, taillee au rasoir
        for i in range(nb):
            a = ((i + g.uniform(-.25, .25)) / (nb - 1) * 2 - 1) * (.92 + .11 * rg)
            if (rg == 4 and abs(a) < .62) or (rg == 3 and abs(a) < .30) or (rg > 1 and abs(a) > .86):
                continue
            h = h0 + .19 * abs(a) ** 1.6 + g.uniform(-.05, .05)
            d = [(math.sin(a) * math.cos(f), -math.cos(a) * math.cos(f), math.sin(f)) for f in (h, h - .10)]
            q = sur_crane(v, v.D, d, -.24, .10, n=3)
            t_ = unit(A3(-.42 * math.sin(a) + g.uniform(-.12, .12), -.22 * math.cos(a), -1.0))
            q = np.vstack([q, [q[-1] + t_ * l * g.uniform(.8, 1.2) * (1 + .45 * max(0, math.cos(a)) ** 6)]])
            T.append(tag(meche4(q, w * g.uniform(.8, 1.2), BRUN * g.uniform(.9, 1.3), BRUN * g.uniform(1.4, 2.3), 5, (.08, .85, 1, .7, .05), dehors=A3(*d[0]) * (1, 1, .2), ep=.28, vrille=g.uniform(-.4, .4)), "head"))
    for s_ in (1, -1):                                                                     # moustache fournie, tombante
        for i, (x, l) in enumerate(((.25, 1.2), (.8, 1.5), (1.4, 1.7))):
            T.append(tag(meche4([e0(s_ * x, -8.75 + .22 * i, -4.6 - .10 * i), e0(s_ * (x + .9), -8.70 + .30 * i, -5.25), e0(s_ * (x + 1.75), -7.95 + .22 * i, -4.6 - l)], .66, BRUN * g.uniform(1, 1.4), BRUN * 2.0, 7, (.4, 1, .9, .06), dehors=(s_ * .3, -1, .1), ep=.42), "head"))
    p = e0(8.0, 1.0, -4.6)
    T += [tag(q, "head") for q in [anneau_(p - (0, 0, 1.0), (0, 1, 0), (0, 0, 1), 1.0, .20, "argent_a", 13, 5)] + [petale(p - (0, 0, 2.0), (.1, .1, -1), (1, 0, 0), 4.4, .9, "ciel", None, .15, .2, .2, 6, 5)]]
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
def champion32():
    reset()
    rig("Manny")
    rayures("mariniere", ((.5, .17),), 1)
    mats3(ecru=S_((.690, .650, .570), lo=.68, hi=1.20), ciel=S_((.085, .300, .540), lo=.6, hi=1.5), marine=S_((.030, .052, .105), lo=.5, hi=1.9), tricot=S_((.560, .530, .470), lo=.7, hi=1.2), toile=S_((.085, .125, .180), lo=.55, hi=1.6),
          papier=S_((.690, .640, .540), lo=.75, hi=1.2), papier_c=S_((.120, .390, .640), lo=.65, hi=1.4), cuirb=CUIR_((.180, .088, .042)), botte=CUIR_((.150, .078, .044)), liege=CUIR_((.330, .205, .110)), lueur=GLOW_(CIEL), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("ecru", "nuages", 13.0, (.110, .340, .580), (1.2, 15.0), .0, .95, 1.2)
    brode("ciel", "vagues", 6.5, (.190, .460, .700), None, .0, .55)
    brode("tricot", "mariniere", 3.6, (.040, .090, .190), None, .0, 1.0)
    brode("papier_c", "ecailles", 7.0, (.640, .620, .540), None, .0, .95)
    brode("papier", "nuages", 11.0, (.300, .480, .640), None, .0, .35)
    brode("marine", "vagues", 5.0, (.060, .110, .200), None, .0, .6)
    bd.PLANS.clear()
    bd.PLANS.update(ecru=5.2, tricot=6.0, toile=6.5)
    o = []
    k = Chair(o, "homme", {"chest": .92, "clav": .95, "spine": .90, "pelvis": .94, "neck": .94, "upper": .91, "fore": .92, "mi": .93, "thigh": .90, "shin": .93})
    v, T = tete(k)
    tv, D = k.vt, k.T
    # Mariniere, harnais
    corsage(k, D, lambda a: 149.5 - 3.5 * np.exp(-(a / .5) ** 2), lambda a: 95.0 + 0 * a, "tricot", "marine", .7, .3, 0, .2, None, .5, lisse=1.1)
    q, p_ = baudrier(tv, D, (0, -1, 124), (.62, 0, .78), 2.0, 1.9, "cuirb", "argent_a")
    o.append(tag(q, "chest"))
    # Manteau court : ecru, revers ciel, pan gauche souleve par le vent
    ch = dechire(14, 5, (0, 1.0), 1)
    tr, tl = lambda z: -np.interp(z, [70, 100, 126, 150], [.92, .60, .62, .50]), lambda z: np.interp(z, [70, 100, 126, 150], [1.05, .66, .66, .50])
    ourlet = lambda u: ch(u) * .5 - 6 * np.exp(-((u - .5) / .22) ** 2) + 5 * np.exp(-((u - .88) / .10) ** 2)
    q, G = manteau(D, tv, 150.5, 72, tr, tl, "ecru", "ciel", "ciel", 1.6, (9, 15), 7, 2.0, ourlet, seed=4, bord=1.2, taille=102, wave=.40)
    o.append(q)
    L_, CC = revers(G, 8, "ciel", "ecru", 22, 1.12, 1.4, 1.3, .7, "ecru", None)
    o += L_
    o += coutures(G, (28, 67), 3, 42, "ciel", .32, 102, 72, wave=.40)
    for i, z in enumerate((121, 113)):                                                      # brandebourgs de corde
        a, b = (G[j_, c_] for j_, c_ in ((np.argmin(np.abs(G[:, 3, 2] - z)), 3), (np.argmin(np.abs(G[:, -4, 2] - z)), -4)))
        m = (a + b) / 2 + A3(0, -3.6, -1.6)
        o += tags(corde([a + (0, -2.2, 0), m, b + (0, -2.2, 0)], .52, "bambou", n=24), "belly")
        for q in (a, b):
            d = unit((q - (0, -1, q[2])) * (1, 1, 0))
            o.append(tag(net(tube([q + d * 1.8 + (0, 0, -2.2), q + d * 2.4, q + d * 1.8 + (0, 0, 2.2)], [.5, .95, .5], 7, M["argent_a"]), 20), "belly"))
    # Echarpe et ses deux pans qui filent a gauche
    o += echarpe([(152.6, 9.0, 2.5, -1.1), (149.4, 10.6, 2.3, -1.4)], "ciel", 5)
    for dz, l, w, tw in ((0, 1.0, 4.4, .6), (-3.5, .78, 3.8, -.5)):
        P = [(5.0, 9.5, 151 + dz), (13, 15, 153 + dz), (26 * l + 2, 20, 147 + dz), (42 * l, 22, 141 + dz * 2), (58 * l, 19, 143 + dz * 3), (72 * l, 22, 137 + dz * 3)]
        o.append(ruban(P, w, "ciel" if dz == 0 else "ecru", "marine" if dz == 0 else "ciel", (.1, .25, 1), "chest", lambda Q: .5 * np.clip((Q[:, 0] - 12) / 60, 0, 1), .4, .6, 36, [.55, .9, 1, 1.05, 1.0, .9], vrille=[0, tw, -tw, tw, 0]))
    # Manches larges, doublees de ciel ; avant-bras bandes de fil
    for c_, sd in (("l", 5), ("r", 8)):
        manche_(k, "ecru", c_, ((-.06, .10, .55, 1.0), (2.2, 2.3, 1.9, 1.5)), seed=sd)
        gauche = c_ == "l"
        a, b = k.b, k.c
        rr = (6.4, 8.4, 11.6, 15.5) if gauche else (6.4, 8.2, 10.6, 13.0)
        q = fourreau(a, b, (-.14, .92 if gauche else .80), (np.linspace(-.14, .92 if gauche else .80, 4), rr), "ecru", "ciel", 5, .9, 22, 48, .4, 1.4, (0, 1), seed=sd, dos=True, doublure="ciel", chute=(lambda x, h=(13 if gauche else 8): h * sstep(.10, .92, x) ** 1.3), nv=16) if 0 else None
        manche_cour(k, "ecru", "ciel", "ciel", rr, 14 if gauche else 8, (-.16, .92 if gauche else .78), 5, .9, 1.4, (.5, .35), sd, c_)
        k.membre(gaine(k.vb, k.A, k.c, k.b, (.0, .95), ([0, .5, .95], [.5, .7, .8]), "marine", None, 3, .3, (), 12, 34, .3, .3, (0, 0), dos=False, nv=8, far=18), "lowerarm_l", c_)
        for q in bandage(k.vb, k.A, k.c, k.b, .04, .42, 5, 1.0, "ecru", 1.2, sd):
            k.membre(q, "lowerarm_l", c_)
        d_, f_, l_ = repere(k.c, k.b)
        for i in range(4):
            k.membre(anneau_(k.c + d_ * (3.2 + 1.0 * i), unit(f_ + d_ * .10 * (i % 2)), l_, 4.05 + .18 * i, .20, "fil_a", 19, 4), "lowerarm_l", c_)
    o += [main_(k, 1, "chair", TEINT, ratio=.42), main_(k, -1, "chair", TEINT, ratio=.42)]
    # Epaule droite : anemometre sur sa calotte de cuir
    q = k.vb
    R_ = np.maximum(np.hypot((q.X - k.a[0] - 1.0) / 8.0, (q.Y - k.a[1]) / 7.2) * 7.5 - 7.5, k.a[2] - 1.5 - q.Z)
    k.membre(tailler(plaque(q, k.A, 2.0, 3.4, R_, "cuirb", 1300, .4), 4.0, .7), "pad_l", "r")
    p = k.a + A3(1.0, 0, 9.4)
    An = [tournage(p, [(0, -1), (3.4, -1), (3.0, .6), (1.4, 1.4), (1.0, 3.2), (0, 3.4)], "argent_a", 14), net(tube([p, p + (0, 0, 14.5)], [.75, .5], 7, M["laque"]), 22), net(H.blob(tuple(p + A3(0, 0, 15.2)), (1.1, 1.1, 1.3), "ciel_a", sub=2), 0)]
    for i in range(4):
        a = i * TAU / 4 + .5
        d, t_ = A3(math.cos(a), math.sin(a), 0), A3(-math.sin(a), math.cos(a), 0)
        e_ = p + d * 7.6 + (0, 0, 13.0)
        An.append(net(tube([p + (0, 0, 13.0), e_], [.42, .36], 5, M["argent_a"]), 22))
        An.append(bague_(e_, [(2.5, 0), (2.7, .2), (2.3, 1.7), (1.2, 2.7), (.05, 3.0), (.05, 2.6), (1.0, 2.3), (2.0, 1.4), (2.3, .1), (2.5, 0)], "laque_c" if i % 2 else "argent_a", 14, tuple(t_)))
    for q in An:
        k.membre(q, "pad_l", "r")
    # Ceinture de corde, bobines
    o.append(bague(tv, D, 101.0, 2.6, .5, .4, "cuirb", "argent_a", 3.6, .9, t="pelvis", bord=.45))
    for z in (103.8, 98.4):
        P = np.concatenate([(P_ := enroule(tv, D, (0, -1.2, z - 20), (0, -1.2, z + 20), np.linspace(-PI, PI, 60, endpoint=False)[None], np.full((1, 1), .5), 4.4, 32, 1.2, True)[0]), P_[:1]])
        o += tags(corde(P, .55, "bambou", n=130), "pelvis")
    for a, z, r_, h_, m_, j_ in ((-.62, 96.0, 3.3, 8.0, "fil_a", "laque"), (-.98, 94.0, 2.8, 7.0, "ciel", "laque_c"), (-1.34, 95.0, 3.0, 7.5, "ecru", "laque"), (.70, 95.0, 2.9, 7.0, "ciel", "laque"), (1.10, 92.5, 4.0, 9.5, "fil_a", "laque_c"), (1.52, 95.5, 2.7, 6.5, "marine", "laque")):
        q = enroule(tv, D, (0, -1.2, 80), (0, -1.2, 120), np.array([[a]]), np.array([[.5]]), 6.2 + r_, 34, 0)[0, 0]
        d = unit((q - (0, -1.2, q[2])) * (1, 1, 0))
        q[2] = z
        o += tags(bobineau(q, (d[0] * .12, d[1] * .12, 1), r_, h_, m_, j_), "pelvis")
        o.append(ruban([q + d * -1.0 + (0, 0, h_ * .7), q - d * 1.6 + (0, 0, h_ * .7 + 2.2), q - d * 3.6 + (0, 0, 101.5 - z)], .9, "cuirb", None, tuple(np.cross(d, (0, 0, 1))), "pelvis", 0, .35, .3, 8))
    # Pantalon ample, bottes de liege et de cuir
    jambe_(k, "toile", ((-.10, .04, .20, .50, .80, 1.0), (1.4, 3.4, 3.2, 2.4, 1.6, 1.0)), (-.10, 1.0), ((.04, .10, 42, 1.0), (.85, .08, 40, .5)), 6, 1.2)
    tibia_(k, "toile", (.62, 1.05), ((.62, .70, .88, 1.05), (.9, 2.9, 3.6, 3.0)), ((.72, .07, 60, .9),), 6, 1.0)
    F = chausse(k, "botte", "liege", 34, pointe_=1.02)
    semelle(k, F, "liege", 3.0)
    k.membre(gaine(k.vj, F, k.p, k.g, (.50, .67), ([.50, .58, .67], [.8, 1.5, 2.3]), "ecru", "ciel", 0, 0, (), 8, 40, .7, .9, (1, 1), dos=True, seed=2, nv=6, far=20), "calf_l")
    sangles_nettes(k, F, (9, 17, 25), "cuirb", "argent_a", 1.0)
    for i in range(6):
        k.membre(anneau_(k.p + (k.g - k.p) * (.27 + .032 * i), unit(A3(1, 0, .10 * (i % 2))), (0, 1, 0), 5.9 + .14 * i, .24, "fil_a", 23, 4), "calf_l", "r")
    # Les deux cerfs-volants
    att = A3(0, 17.5, 131)
    o += tags(cabochon(tuple(att), 2.4, 2.4, "ciel_a", "argent_a", (0, 1, 0), .9, 14, .7), "chest")
    fl = lambda Q: .30
    o += tags(raie((-39, 37, 186), (-.30, .42, .86), (.06, -.80, .52), att), "chest", fl)
    o += tags(carpe((43, 33, 156), (-.42, -.12, .90), (.86, -.30, .40), att), "chest", fl)
    allege(o, ("botte", "liege"), .5)
    allege(o, ("ecru",), .64)
    allege(o, ("chair",), .6)
    allege(o, ("cuirb",), .6)
    o += pour_arme(devidoir())
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
