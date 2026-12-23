"""Les cinq icones de sorts de Tibalt (256 x 256), dans la peinture de icones.py.

P Heure volee   0 Bombe a retardement   1 Remonter   2 Avance, retard   3 Dernier tour de cle
Lancer : pool.ps1 -Max 2 -Timeout 900 'sorts_tibalt:P 0 1 2 3'   puis   'sorts_tibalt:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_tibalt as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

ROSE = (1.0, .40, .62)
R_ = [(0, (.030, .003, .012)), (.25, (.30, .030, .12)), (.55, (1.05, .22, .48)), (.82, (1.9, .85, 1.15)), (1, (2.8, 2.0, 2.3))]
F_ = (0, -1, 0)


def matieres_():
    socle(ROSE)
    C_.matieres_()
    mk("cadran_r", (1.0, .34, .52), .3, 0.0, emis=1, lo=.8, hi=1.4, edge=.4, scale=.08, ao=3, bump=0, cavity=.2, genre=None)
    gemme("verre_r", (.10, .006, .03), (1.0, .10, .32), (1.0, .62, .78), 1.3)


def fond_(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.010, .005, .015), (.046, .018, .050), (.27, .075, .16), c, k, .85, seed, genre)


def lum(k=2.6):
    lumiere((1, .92, .82), k, (1, .30, .55), 8, (1, .72, .55), 7, (.13, .085, .12))


def chiffres(c, r, m="sombre", w=1.3, n=12):
    L = []
    for i in range(n):
        d = A3(math.sin(i * TAU_ / n), 0, math.cos(i * TAU_ / n))
        L.append(tu([A3(*c) + d * r * .80, A3(*c) + d * r * (.98 if i % 3 else 1.02)], w * (1.5 if i % 3 == 0 else .8), 5, m))
    return L


def p():
    """Heure volee : une montre ouverte, l'heure manquante brille entre les aiguilles et s'envole en eclats."""
    matieres_()
    c = A3(0, 0, -6)
    o = [C_.bague_(c, [(1, -9), (30, -9), (40, -5), (43, 0), (43, 3), (40, 7), (35.5, 8), (34.5, 3), (1, -9)], "laiton_a", 48, F_, 24), C_.tournage(c, [(35, 4.4), (0, 5)], "email", 40, F_, 0)]
    f = c + A3(0, -6, 0)
    o += chiffres(f, 31)
    a = np.linspace(math.radians(18), math.radians(72), 14)                          # le quartier vole : creux sombre et braise
    V = [f + A3(0, -.4, 0)] + [f + A3(math.sin(q) * 33.5, -.4, math.cos(q) * 33.5) for q in a]
    q = mesh("part", V, [(0, i, i + 1) for i in range(1, 14)], M["cadran_r"])
    o.append(q)
    for b, l, w in ((18, 30, 2.3), (72, 24, 3.0)):
        d = A3(math.sin(math.radians(b)), 0, math.cos(math.radians(b)))
        n = A3(d[2], 0, -d[0])
        o.append(tu([f + A3(0, -2.6, 0) - d * 7, f + A3(0, -2.6, 0), f + A3(0, -2.6, 0) + d * l * .7, f + A3(0, -2.6, 0) + d * l], [w * .6, w, w * 1.25, .1], 6, "sombre", None, False))
    o.append(H.blob(tuple(f + A3(0, -3, 0)), (3.6, 2.6, 3.6), "laiton_a", sub=3))
    o += [tu([c + A3(0, 0, 41), c + A3(0, 0, 47), c + A3(0, 0, 51)], [5, 7, 6], 12, "laiton_a", None, False), tu(cercle(c + A3(0, 0, 58), 8.5, 33), 1.9, 8, "laiton_a")]
    pose(o, (0, 0, 0), (0, -12, 0), .98)
    vue(56, 32, 4, -8)
    lum()
    im = photo(o)
    T = Toile()
    fond_(T, (.25, .3), 1.4, 4)
    halo(T, (.22, .22), .75, (1.1, .30, .60), .75, 1.9)
    sujet(T, im, (2.8, .9, 1.6), (2.6, 1.7, 1.1), 1.25, .9, 1.3)
    ce = proj([(0, -8, -6)])[0]
    halo(T, ce + rot2(57) * .30, .26, (1.9, .55, 1.0), .9, 1.7)
    g = np.random.default_rng(5)
    L = []
    for i in range(9):                                                               # le temps s'echappe en ruban
        b = 57 + g.uniform(-20, 20)
        p0 = ce + rot2(b) * .30
        L.append(([p0, p0 + rot2(b + 18) * .30, p0 + rot2(b + 34) * .62, p0 + rot2(b + 60) * .95], [.03, .055, .04, .01]))
    feu(T, L, R_, 4, .05, .8, 2.0, .45, .6, .85)
    fleche(T, (0, -.02), .84, 40, 158, .15, R_, 1.2, 3, .17)
    etincelles(T, 46, tuple(ce + rot2(57) * .35), 1.0, R_, 5, 60, .9, .0065, .06, 2.4, .15)
    fini(T, "p30_P")


def a0():
    """Bombe a retardement : une boule de fonte au cadran rose, sa meche siffle."""
    matieres_()
    lave("fonte", (.050, .044, .060), (1.0, .20, .45), .05, .06, 5.0)
    c = A3(0, 0, -10)
    o = [H.blob(tuple(c), (37, 37, 37), "fonte", sub=5)]
    f = c + A3(0, -33, 0)
    o += [C_.bague_(f, [(18, -4), (27, -4), (28, 3), (25, 7), (21.5, 6), (20.5, 1), (18, -4)], "laiton_a", 40, F_, 24), C_.tournage(f, [(21, 1), (0, 4)], "cadran_r", 32, F_, 0)] + chiffres(f + A3(0, -4, 0), 18.5, w=1.3)
    for b, l, w in ((-2, 15, 1.9), (-62, 11, 2.4)):
        d = A3(math.sin(math.radians(b)), 0, math.cos(math.radians(b)))
        o.append(tu([f + A3(0, -6.5, 0) - d * 3, f + A3(0, -6.5, 0) + d * l * .6, f + A3(0, -6.5, 0) + d * l], [w, w, .1], 6, "sombre", None, False))
    o.append(H.blob(tuple(f + A3(0, -6.5, 0)), (2.8, 2, 2.8), "laiton_a", sub=3))
    for s in (1, -1):                                                                # cerclages et rivets
        o.append(tu(cercle(c, 37.4, 61, a0=0) @ np.array(rot(0, 0, 38 * s)).T + c * 0, 1.9, 8, "laiton_a"))
    k = unit(A3(.42, -.10, 1))
    o += [tu([c + k * 34, c + k * 41, c + k * 42.5], [10.5, 10.0, 8.5], 16, "laiton_a", None, False)]
    P = [c + k * 41, c + k * 48 + (2, 0, 1), c + k * 52 + (9, 0, 2), c + k * 51 + (16, 0, 1.5)]
    o.append(tu(P, [2.0, 2.0, 1.9, 1.7], 8, "creme_" if "creme_" in M else "email"))
    pose(o, (-4, 0, -2), (0, 0, 0), 1.02)
    vue(56, 32, 5, 6)
    lum(2.8)
    im = photo(o)
    T = Toile()
    fond_(T, (.45, .6), 1.4, 6, "rayons")
    halo(T, (0, -.1), .85, (1.0, .24, .50), .7, 2.0)
    e = proj([np.array(P[-1]) * 1.02 + (-4, 0, -2)])[0]
    rayons(T, e, (1.5, .5, .85), 1.0, 4, 7, 1.0)
    sujet(T, im, (2.8, .9, 1.6), (2.7, 1.5, 1.2), 1.25, .9, 1.3)
    halo(T, proj([(-4, -42, -12)])[0], .32, (1.6, .45, .85), .55, 1.8)
    halo(T, e, .30, (2.4, .9, 1.4), 1.0, 1.5)
    halo(T, e, .08, (3, 3, 3), 1.6, 1.6)
    for q in range(0, 360, 45):
        k_, _, _ = trait([e, e + rot2(q + 12) * (.34 if q % 90 == 0 else .20)], [.020, .001], 2)
        T.ajoute(np.clip(k_, 0, 1) ** .8 * 1.4, (2.8, 1.7, 2.2))
    etincelles(T, 60, tuple(e), .85, R_, 6, None, .5, .0065, .07, 2.6)
    fini(T, "p30_0")


def a1():
    """Remonter : le ressort et ses roues, relances d'un tour."""
    matieres_()
    o = []
    a = np.linspace(0, TAU_ * 3.35, 150)
    r = np.linspace(6.5, 28, 150)
    G = np.stack([np.stack([np.cos(a) * r, np.full(150, y), np.sin(a) * r], 1) for y in (-9, -2)])
    n, m = 2, 150
    V = np.concatenate([G.reshape(-1, 3), (G * ((r - 1.7) / r)[None, :, None] * (1, 0, 1) + G * (0, 1, 0)).reshape(-1, 3)])
    F = []
    for i in range(m - 1):
        a_, b_, c_, d_ = i, i + 1, m + i, m + i + 1
        F += [(a_, c_, d_, b_), (2 * m + a_, 2 * m + b_, 2 * m + d_, 2 * m + c_), (a_, b_, 2 * m + b_, 2 * m + a_), (c_, 2 * m + c_, 2 * m + d_, d_)]
    q = mesh("ressort", V, F, M["cadran_r"])
    L30.bpy_normales(q)
    o.append(q)
    big = C_.roue((0, 4, 0), (0, 1, 0), 45, 18, 3.4, "laiton_a", .18, 6, .1)
    p1 = C_.roue((-41, 12, 36), (0, 1, 0), 21, 10, 3.0, "bronze", .35, 5, .2) + C_.roue((40, 10, -37), (0, 1, 0), 24, 11, 3.0, "bronze", .35, 5, .5)
    o += big + p1 + [C_.tournage((0, -6, 0), [(0, -4), (6.6, -4), (7.2, 0), (6.0, 6), (3.4, 8), (0, 8)], "laiton_a", 20, F_, 22), C_.tournage((0, 0, 0), [(33.0, 0), (35.5, 0), (35.5, 7), (33.0, 7), (33.0, 0)], "laiton_a", 48, F_, 24)]
    o += [H.blob((0, -15.0, 0), (3.0, 1.8, 3.0), "rose_b", sub=3)]
    pose(o, (0, 0, 0), (0, 8, 0), 1.0)
    vue(56, 32, -8, 14)
    lum(2.6)
    im = photo(o)
    T = Toile()
    fond_(T, (0, 0), 1.35, 8)
    halo(T, (0, 0), .85, (1.0, .26, .52), .75, 2.0)
    sujet(T, im, (2.8, .9, 1.6), (2.6, 1.6, 1.1), 1.2, .9, 1.35)
    halo(T, (0, 0), .55, (1.5, .42, .80), .55, 1.8)
    for q, sd in ((25, 3), (205, 5)):
        fleche(T, (0, 0), .84, q, q + 128, .19, R_, 1.25, sd, .20)
    etincelles(T, 40, (0, 0), 1.1, R_, 7, None, .5, .006, .06, 2.2, .35)
    fini(T, "p30_1")


def a2():
    """Avance, retard : un sablier couche, le sable rose fonce d'un cote, se fige bleu de l'autre."""
    matieres_()
    gemme("sable_r", (.16, .010, .05), (1.0, .14, .38), (1.0, .70, .84), 1.5)
    gemme("sable_b", (.010, .030, .14), (.10, .34, 1.0), (.62, .84, 1.0), 1.4)
    verre("vitre", (.95, .85, .95), 1.0)
    prof = [(3.0, 0), (4.2, 3), (9.5, 9), (17, 17), (21.5, 26), (22.5, 35), (21, 41)]
    o = []
    for s, m_ in ((1, "sable_r"), (-1, "sable_b")):
        q = C_.tournage((0, 0, 0), [(0, 6)] + [(r * .90, z) for r, z in prof[2:]] + [(0, 41)], m_, 28, (0, 0, s), 30)
        o.append(q)
    v = [C_.bague_((0, 0, 0), [(r, z) for r, z in prof] + [(r - 1.0, z) for r, z in prof[::-1]] + [prof[0]], "vitre", 32, (0, 0, s), 40) for s in (1, -1)]
    for s in (1, -1):
        o += [C_.tournage((0, 0, s * 41), [(0, 0), (27, 0), (29.5, 1.5), (29.5, 5), (26, 7.5), (21, 8.5), (0, 9)], "laiton_a", 32, (0, 0, s), 24)]
        o += [H.blob((0, 0, s * 52), (5, 5, 4), "laiton_a", sub=3)]
    for i in range(4):
        b = i * TAU_ / 4 + PI / 4
        d = A3(math.cos(b), math.sin(b), 0) * 25.5
        o += [tu([d + (0, 0, -41), d + (0, 0, -20), d, d + (0, 0, 20), d + (0, 0, 41)], [2.2, 1.7, 2.8, 1.7, 2.2], 8, "laiton_a", 25)]
    o.append(C_.bague_((0, 0, 0), [(3.4, -3), (6.8, -2.4), (6.8, 2.4), (3.4, 3), (3.4, -3)], "laiton_a", 20))
    pose(o + v, (0, 0, 0), (0, 0, 22), .92)
    pose(o + v, (0, 0, 0), (0, 58, 0), 1.0)
    vue(56, 32, 0, 0)
    lumiere((1, .94, .90), 2.6, (.30, .50, 1), 8, (1, .35, .60), 9, (.11, .09, .14))
    im = photo(o)
    T = Toile()
    u = rot2(32)
    fond(T, (.012, .006, .020), (.050, .024, .070), (.42, .16, .32), tuple(u * .4), 1.3, .85, 5, (32,))
    B_ = rampe_((.25, .50, 1.0))
    halo(T, u * .5, .65, (1.2, .30, .60), .8, 1.9)
    halo(T, -u * .55, .65, (.18, .42, 1.2), .75, 1.9)
    g = np.random.default_rng(6)
    n_ = np.array((-u[1], u[0]))
    L = []
    for i in range(10):                                                              # vitesse : langues roses vers l'avant
        q = u * g.uniform(.15, .45) + n_ * g.uniform(-.55, .55)
        L.append(([q, q + u * .35, q + u * .8, q + u * 1.3], [.012, .05, .05, .02]))
    feu(T, L, R_, 4, .05, .8, 2.0, .4, .55, .8)
    sujet(T, im, (.8, 1.4, 3.0), (3.0, .9, 1.6), 1.25, .9, 1.3)
    for i in range(3):                                                               # lenteur : ondes figees
        arc(T, tuple(-u * .10), .70 + .15 * i, 146 + 32, 214 + 32, .10, B_, 1.0, 0, 5 + i, 1.0 - .2 * i, 1.0, .6)
    etincelles(T, 36, tuple(u * .4), 1.0, R_, 5, 32, .5, .006, .10, 2.3, .1)
    fini(T, "p30_2")


def a3():
    """Dernier tour de cle : un coeur mecanique, la cle dedans, qui se remet a battre."""
    matieres_()
    t = np.linspace(0, TAU_, 90, endpoint=False)
    P = np.stack([16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)], 1) * 2.35
    q = relief([tuple(x) for x in P], 17, "verre_r", 1.1, .8, True, 9000)
    B = getV(q)
    o = [q]
    e = np.vstack([P, P[:1]])
    o.append(tu(np.stack([e[:, 0] * 1.02, np.full(len(e), -4.0), e[:, 1] * 1.02], 1), 2.9, 8, "laiton_a", 120))
    y0 = float(B[:, 1].min())
    for k in (-1, 1):                                                                 # cerclage rive
        W = np.stack([np.linspace(-34, 34, 24), np.full(24, 0.), 6 * k + 9 * np.cos(np.linspace(-1.4, 1.4, 24))], 1)
    r_ = C_.roue((-17, y0 - .5, 11), F_, 13, 11, 1.8, "laiton_a", .4, 5) + C_.roue((17.5, y0 - .5, 12), F_, 11.5, 10, 1.8, "bronze", .4, 5, .3)
    pl = [C_.tournage((0, y0 + 1, -4), [(0, 0), (12.5, 0), (13.5, 1.5), (12, 4), (0, 5)], "laiton_a", 28, F_, 24), C_.tournage((0, y0 - 4.2, -4), [(6.0, 0), (0, .6)], "sombre", 20, F_, 0)]
    o += r_ + pl
    K = [tu([(0, y0 + 2, 0), (0, y0 - 34, 0)], [3.2, 3.2], 12, "laiton_a", None, False)]    # la cle
    for s in (1, -1):
        a = np.linspace(0, TAU_, 41)
        K.append(tu(np.stack([s * (16 + 12.5 * np.cos(a)), np.full(41, y0 - 37.), 10.0 * np.sin(a)], 1), 3.4, 9, "laiton_a", 60))
    K += [H.blob((0, y0 - 37, 0), (5.2, 4.2, 5.2), "laiton_a", sub=3), H.blob((0, y0 - 41, 0), (2.4, 1.6, 2.4), "rose_b", sub=3)]
    pose(K, (0, 0, -4), (0, 0, 0), 1.0)
    pose(K, (0, 0, 0), (0, -52, 0), 1.0)
    pose(o + K, (0, 0, 0), (0, 0, 0), .98)
    vue(56, 32, 10, -26, (-4, -10, -2))
    lum(2.7)
    im = photo(o + K)
    T = Toile()
    fond_(T, (0, 0), 1.6, 9, "rayons")
    rayons(T, (0, 0), (1.7, .50, .90), 1.2, 4, 6, 1.3)
    halo(T, (0, 0), .90, (1.3, .34, .66), .85, 1.8)
    for R, k in ((.93, .9), (.74, .5)):                                                # cadran a l'envers derriere le coeur
        anneau(T, (0, 0), R, .035, ROSE, 1.0, k, 3, .4)
    for i in range(12):
        d = rot2(i * 30)
        q, _, _ = trait([d * .77, d * .90], [.016, .016] if i % 3 else [.030, .030], 2)
        T.ajoute(np.clip(q, 0, 1) * 1.1, (2.4, 1.1, 1.6))
    sujet(T, im, (3.0, 1.0, 1.7), (2.8, 1.6, 1.2), 1.25, .9, 1.3)
    halo(T, proj([(0, -14, 0)])[0], .50, (1.6, .42, .82), .50, 1.8)
    fleche(T, (0, 0), .84, -35, -145, .16, R_, 1.25, 6, .18)
    etincelles(T, 54, (0, 0), 1.15, R_, 8, None, .5, .0065, .07, 2.4, .4)
    fini(T, "p30_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 30)
