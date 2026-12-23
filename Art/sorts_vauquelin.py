"""Les cinq icones de sorts de Vauquelin (256 x 256), dans la peinture de icones.py.

P Meche courte   0 Petard rebondissant   1 Fusee dorsale   2 Champ de petards   3 Bouquet final
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_vauquelin:P 0 1 2 3'   puis   'sorts_vauquelin:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_vauquelin as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

CERISE = (1.0, .20, .35)
R_ = [(0, (.034, .004, .008)), (.25, (.36, .026, .050)), (.55, (1.25, .16, .20)), (.82, (2.05, .95, .55)), (1, (2.9, 2.4, 1.7))]
O_ = [(0, (.034, .010, .002)), (.25, (.36, .10, .010)), (.55, (1.25, .52, .06)), (.82, (2.05, 1.35, .45)), (1, (2.9, 2.6, 1.7))]
T_ = [(0, (.002, .016, .020)), (.25, (.010, .16, .18)), (.55, (.06, .80, .85)), (.82, (.65, 1.85, 1.80)), (1, (2.0, 2.8, 2.7))]
J_ = [(0, (.016, .004, .030)), (.25, (.14, .030, .30)), (.55, (.55, .16, 1.10)), (.82, (1.35, .85, 1.95)), (1, (2.6, 2.3, 2.9))]


def matieres_():
    socle(CERISE)
    sys.modules["atelier"].MOTIFS.clear()
    if "corde" not in M:
        mk("corde", (.360, .260, .150), .8, .0, lo=.4, hi=1.6, edge=1.6, scale=.05, ao=6, bump=.12, cavity=.9, genre=None)
    if "cuirb" not in M:
        mk("cuirb", (.150, .070, .036), .5, .0, lo=.4, hi=1.8, edge=1.8, scale=.05, ao=6, bump=.12, cavity=.9, genre=None)
    C_.matieres_()


def fond_(T, c=(0, 0), k=1.0, seed=3, genre="spirale", bleu=0.0):
    a = np.array((.30, .040, .055)) * (1 - bleu) + np.array((.035, .055, .18)) * bleu
    fond(T, (.014, .005, .012), (.055, .016, .028), tuple(a), c, k, .85, seed, genre)


def lum(k=2.5, g=(1, .30, .22), d=(1, .72, .22)):
    lumiere((1, .92, .80), k, g, 8, d, 8, (.110, .070, .085))


def etincelle(T, c, r=1.0, k=1.0, seed=2, d=None):
    """La meche qui crepite : coeur blanc, aigrette de traits."""
    g = np.random.default_rng(seed)
    halo(T, c, .42 * r, (1.7, .55, .18), .8 * k, 1.6)
    for i in range(26):
        a = g.uniform(0, TAU_) if d is None else math.radians(d) + g.normal() * .8
        l = r * g.uniform(.12, .42)
        u = np.array((math.cos(a), math.sin(a)))
        q, t, _ = trait([np.asarray(c) + u * .03 * r, np.asarray(c) + u * l * .6, np.asarray(c) + u * l + (0, -.05 * r)], [.010 * r, .008 * r, .002], 8)
        q = np.clip(q, 0, 1)
        T.ajoute(q ** .7 * (1.6 - t) * k, (2.6, 1.7, .7))
    halo(T, c, .12 * r, (3, 2.6, 1.7), 1.6 * k, 1.5)


def p():
    """Meche courte : la bombe de la cour, scellee au lion ; il ne reste plus qu'un doigt de meche."""
    matieres_()
    R = 33
    o = [H.blob((0, 0, -8), (R, R, R), "laqueR", sub=5)]
    o += [C_.bague_((0, 0, -8), [(R - 1, -4), (R + 1.8, -3.4), (R + 1.8, 3.4), (R - 1, 4)], "orb", 64, (.10, .22, 1), 24)]
    o += [C_.bague_((0, 0, -8), [(R - 1, -1.8), (R + 1.4, -1.4), (R + 1.4, 1.4), (R - 1, 1.8)], "orb", 64, (1, .15, -.10), 24)]
    ax = unit(A3(.18, -.42, 1))
    c = A3(0, 0, -8) + ax * (R - 1)
    o += [C_.bague_(c, [(0, -2), (11, -2), (12, 0), (10.5, 2.6), (8.0, 3.6), (7.6, 9), (8.8, 10.2), (8.4, 12), (5.0, 12.2), (4.4, 8), (0, 8)], "bronze_c", 34, ax, 24)]
    P = [c + ax * 6, c + ax * 14 + (1, 0, 0), c + ax * 19 + (4.5, -1, 0), c + ax * 21 + (9.5, -2, -1.0)]
    o += C_.corde(P, 4.2, "corde", 4, 24, 3, 7)
    sc = A3(0, 0, -8) + unit(A3(-.10, -1, .06)) * (R + 1.0)                             # le sceau : une tete de lion
    n = unit(A3(-.10, -1, .06))
    o += [C_.bague_(sc, [(0, -2), (13.5, -2), (14.5, -.6), (13.2, 1.0), (11.2, .6), (0, .8)], "orb", 40, n, 22)]
    f = lambda x, z, h: sc + A3(x, -h, z)
    o += [H.blob(tuple(f(0, 1.0, 1.4)), (6.2, 3.6, 7.0), "bronze_c", sub=3), H.blob(tuple(f(0, -2.0, 4.2)), (3.8, 2.6, 3.0), "bronze_c", sub=3), H.blob(tuple(f(0, -.6, 6.6)), (1.7, 1.0, 1.1), "sombre", sub=2)]
    for s in (1, -1):
        o += [H.blob(tuple(f(s * 2.7, 2.8, 4.4)), (1.0, .8, .8), "rubis", sub=2), H.blob(tuple(f(s * 4.6, 6.4, 1.6)), (1.8, 1.3, 1.8), "bronze_c", sub=2)]
    for i in range(16):
        a = i * TAU_ / 16
        e = A3(math.sin(a), 0, math.cos(a))
        o.append(C_.net(C_.pointe([sc + e * 6.2 + (0, -1.2, .6), sc + e * 9.2 + (0, -2.4, .6), sc + e * (12.4 if i % 2 else 10.8) + (0, -1.4, .6)], 2.1, .1, "orb", 7, 6, ((0, 1, 0), .6)), 30))
    pose(o, (-3, 0, -3), (0, -7, 0), .92)
    vue(56, 32, 6, 0)
    lum(2.6)
    im = photo(o)
    tip = P[-1] @ C_.rot(0, -7, 0).T * .92 + (-3, 0, -3)
    q = proj([tip])[0]
    T = Toile()
    fond_(T, tuple(q), 1.9, 4, "rayons")
    halo(T, tuple(q), .95, (1.0, .30, .16), .8, 1.9)
    sujet(T, im, (2.6, .7, .45), (2.6, 1.6, .5), 1.25, .9, 1.35)
    etincelle(T, tuple(q), 1.55, 1.15, 5)
    fumee(T, np.clip(1 - np.hypot((X - q[0] + .18) / .42, (Y - q[1] - .30) / .30), 0, 1), (.060, .020, .026), (.62, .36, .30), 7, 2.8, op=.55)
    etincelles(T, 56, tuple(q), 1.3, O_, 5, None, .5, .0070, .06, 2.4, .12)
    fini(T, "p37_P")


def a0():
    """Petard rebondissant : trois rebonds, trois eclats, et le petard repart encore."""
    matieres_()
    d = unit(A3(.70, -.18, .72))
    o = C_.fusee(A3(-15, 0, -14), d, 46, 12.5, ("cerise", "creme"), "creme", 0, 0, 26, (0, -1, 0))
    for i in (1,):                                                                   # un petard n'a pas d'ogive : un bouchon plat
        o[i].hide_render = True
        bpy.data.objects.remove(o.pop(i))
    o += [C_.bague_(A3(-15, 0, -14) + d * 32, [(0, 0), (12.7, 0), (14.6, .8), (14.6, 5.0), (12.7, 6.0), (0, 6.0)], "orb", 30, d, 22), C_.bague_(A3(-15, 0, -14) + d * 0, [(0, -1.2), (12.7, -1.2), (14.2, 0), (14.2, 3.4), (12.7, 4.2), (0, 4.2)], "orb", 30, d, 22)]
    m = A3(-15, 0, -14) + d * 37
    P = [m, m + d * 6 + (1, 0, 1), m + d * 10 + (6, -1, 0), m + d * 11 + (11, -2, -3)]
    o += C_.corde(P, 3.0, "corde", 4, 22, 3, 6)
    pose(o, (14, 0, 13), (0, 0, 0), .86)
    vue(56, 32, 0, 0)
    lum(2.7)
    im = photo(o)
    tip = proj([np.asarray(P[-1]) * .86 + (14, 0, 13)])[0]
    T = Toile()
    fond_(T, (.2, .2), 1.6, 6)
    sol = -.70
    T.assombrit(sstep(sol + .02, sol - .10, Y) * .55)
    B = [np.array((-.93, sol)), np.array((-.52, sol)), np.array((.02, sol))]
    H_ = (.42, .66)
    for i in range(2):                                                               # les arcs deja faits
        a, b = B[i], B[i + 1]
        t = np.linspace(0, 1, 15)
        L = np.stack([a[0] + (b[0] - a[0]) * t, sol + 4 * H_[i] * t * (1 - t)], 1)
        q, t_, _ = trait(L, [.018, .030 + .012 * i, .018 + .014 * i], 30)
        h = np.clip(q, 0, 1)
        T.ajoute(flou(h, 12) * .8, (1.2, .20, .16))
        T.couvre(np.asarray(I.rampe(np.clip(.35 + .6 * h, 0, 1).astype(np.float32), R_ if i else O_)), sstep(0, .25, q) * (.65 + .3 * i))
    c = proj([(10, 0, 8)])[0]
    L = [([B[2] + (s * .02, 0), B[2] * .6 + c * .4 + (s * .07 - .06, .02), c + (s * .16 - .12, -.08)], [.02, .075, .10]) for s in (-1, 0, 1)]
    feu(T, L, R_, 5, .05, 1.0, 2.2, -.3, .7, .95)
    for i, b in enumerate(B):                                                        # les eclats au sol
        k = (.55, .80, 1.25)[i]
        rayons(T, tuple(b), (1.9, .9, .35), 1.6 * k, 4 + i, 6, .42 * k + .10)
        halo(T, tuple(b), .30 * k, (2.0, .8, .28), 1.0, 1.6)
        halo(T, tuple(b), .09 * k, (3, 2.7, 2.0), 1.5, 1.6)
        anneau(T, tuple(b), .26 * k, .026, (1, .62, .28), .28, 1.2, i, .4)
        etincelles(T, 16, tuple(b), .55 * k, O_, 9 + i, 90, .7, .0065, .06, 2.4, .1)
    sujet(T, im, (2.6, .7, .45), (2.7, 1.6, .5), 1.3, .9, 1.35)
    etincelle(T, tuple(tip), 1.0, 1.1, 8)
    etincelles(T, 24, tuple(c), 1.0, R_, 6, 230, .5, .0065, .08, 2.3, .3)
    fini(T, "p37_0")


def a1():
    """Fusee dorsale : le harnais vu de dos, deux grosses fusees sanglees, les flammes poussent tout le reste."""
    matieres_()
    mk("habit_", (.330, .016, .034), .70, .0, lo=.45, hi=1.9, edge=1.2, scale=.10, ao=7, bump=.08, cavity=.9, genre=None)
    o = []
    v = [H.blob((0, 6, 8), (25, 13, 24), "habit_", sub=5), H.blob((0, 6, 27), (27, 11, 9), "habit_", sub=4)]       # un dos rond, en habit rouge
    for s in (1, -1):
        v += [tu([(s * 24, 6, 27), (s * 36, 2, 18), (s * 44, -4, 30)], [10, 8.5, 7], 14, "habit_", 16), H.blob((s * 46, -5, 34), (7, 6, 7.5), "sombre", sub=3), C_.bague_((s * 43, -3, 28), [(6.6, -2.5), (8.6, -2.0), (8.6, 2.0), (6.6, 2.5)], "orb", 26, (s * .2, -.2, .9), 24)]
    v += [H.blob((0, 5, 41), (10.5, 10.5, 11.5), "roux_", sub=4)] if "roux_" in M else [H.blob((0, 5, 41), (10.5, 10.5, 11.5), "cuivrs", sub=4)]
    g = np.random.default_rng(3)
    for i in range(26):                                                              # la chevelure rousse, soufflee vers le bas
        a = g.uniform(0, TAU_)
        e = A3(math.sin(a), -abs(math.cos(a)) * .9, g.uniform(-.3, .9))
        p0 = A3(0, 5, 41) + e * 9
        v.append(C_.meche4([p0, p0 + e * 5 - (0, 0, 2), p0 + e * 8 - (0, 0, 9)], 3.4, C_.ROUX * 1.4, C_.ROUXC, 8, (.6, 1, .9, .5, .03), dehors=tuple(e), ep=.55))
    for s in (1, -1):                                                                # les deux fusees
        o += C_.fusee(A3(s * 11.5, -14, -27), (s * .03, 0, 1), 62, 8.6, ("creme", "cerise") if s > 0 else ("turq", "creme"), "orb", 0, 0, 26, (0, -1, 0))
        o.append(C_.bague_(A3(s * 11.5, -14, -29), [(5.0, 3), (8.4, 3), (9.0, 0), (11.0, -7), (9.8, -7.4), (6.0, 0)], "bronze_c", 26, (0, 0, 1), 24))
    for z in (-14, 10):                                                              # sangles et boucle
        o.append(C_.net(C_.poutre([(-27, -6, z), (-20, -19, z), (-11.5, -24.0, z), (0, -21.0, z), (11.5, -24.0, z), (20, -19, z), (27, -6, z)], [3.2], [1.2], "cuirb", (0, -1, 0), 3, 9, 30, 22), 22))
        o += [C_.net(q, 24) for q in C_.boucle4((0, -23.0, z), (0, -1, 0), (1, 0, 0), 4.6, 4.6, "orb", .9)]
    pose(o + v, (0, 0, 5), (0, 14, 0), .82)
    vue(56, 32, 0, 0)
    lum(2.6, (1, .55, .15), (1, .55, .15))
    im = photo(o + v)
    T = Toile()
    fond_(T, (-.2, -.6), 1.9, 9, (76,))
    b = [proj([A3(s * 11.5, -14, -35) @ C_.rot(0, 14, 0).T * .82 + (0, 0, 5)])[0] for s in (1, -1)]
    u = rot2(-104)
    n = np.array((-u[1], u[0]))
    halo(T, tuple((b[0] + b[1]) / 2 + u * .2), .85, (1.6, .60, .12), .9, 1.8)
    for i, q in enumerate(b):
        L = [([q + n * s * .02, q + u * .22 + n * s * .10, q + u * .52 + n * s * .14, q + u * (1.0 - .15 * abs(s)) + n * s * .30], [.06, .115, .085, .01]) for s in (-1, -.4, .4, 1)]
        feu(T, L, O_, 4 + i, .07, 1.05, 2.2, .35, .7, .97)
        halo(T, tuple(q + u * .05), .16, (3, 2.4, 1.4), 1.3, 1.6)
    fumee(T, sstep(-.62, -1.0, Y + .12 * np.sin(X * 5)), (.070, .022, .020), (.80, .42, .26), 5, 2.4, op=.80)
    sujet(T, im, (2.4, .9, .4), (2.6, 1.2, .4), 1.3, .85, 1.35)
    for x0, y0, l in ((-.90, .20, .55), (-.72, .62, .35), (.88, -.05, .5), (.74, .45, .35), (-.60, -.35, .3)):          # la vitesse
        q, t, _ = trait([(x0, y0), (x0 - .10 * l, y0 - l)], [.013, .002], 6)
        T.ajoute(np.clip(q, 0, 1) * (1 - t) * .9, (1.9, 1.2, .8))
    etincelles(T, 60, tuple((b[0] + b[1]) / 2), 1.1, O_, 7, -104, .5, .0080, .07, 2.4, .1)
    fini(T, "p37_1")


def a2():
    """Champ de petards : neuf marrons ficeles poses sur le pave, neuf meches ; le premier deja qui part."""
    matieres_()
    mk("papier_", (.62, .48, .28), .8, .0, lo=.45, hi=1.5, edge=1.4, scale=.08, ao=6, bump=.12, cavity=.9, genre=None)
    roche("pave", (.055, .042, .056))
    o, tips = [], []
    g = np.random.default_rng(6)
    for i in range(3):
        for j_ in range(3):
            x, y = (j_ - 1) * 27 + g.uniform(-1.5, 1.5), (i - 1) * 27 + g.uniform(-1.5, 1.5)
            m_ = ("cerise", "papier_", "turq", "jaune", "cerise", "rosef", "papier_", "viol", "cerise")[i * 3 + j_]
            t = g.uniform(-28, 28)
            s = 7.6
            L = [C_.poutre([(0, 0, 0), (0, 0, s * 1.9)], [s], [s], m_, (0, 1, 0), 9, 16, 5, 26)]
            for d in (0, 1):                                                         # la ficelle, en croix sur les faces
                for q in (-.42, .42):
                    b = np.array([(-1, 0), (-1, 1), (1, 1), (1, 0)], float)
                    P = np.stack([b[:, 0] * s * 1.04, np.full(4, q * s), b[:, 1] * s * 1.94], 1)
                    P = P if d == 0 else P[:, [1, 0, 2]]
                    P = np.concatenate([np.linspace(P[k_], P[k_ + 1], 5)[:-1] for k_ in range(3)] + [P[-1:]])
                    L.append(C_.net(C_.tube(P, .75, 6, M["corde"]), 24))
            z = s * .95
            L.append(C_.net(C_.tube(np.array([(a, b_, z) for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]) * (s * 1.05, s * 1.05, 1), .75, 6, M["corde"]), 24))
            P = [(0, 0, s * 1.8), (.6, 0, s * 2.5), (3.0, -1, s * 3.0), (5.0, -2, s * 3.2)]
            L += C_.corde(P, 1.5, "corde", 4, 16, 2, 6)
            pose(L, (x, y, -8), (0, 0, t), 1.0)
            o += L
            tips.append(C_.rot(0, 0, t) @ A3(*P[-1]) + (x, y, -8))
    S_ = []
    for i in range(-3, 4):
        for j_ in range(-3, 4):
            S_.append(pose([I.rock(70 + i * 9 + j_, (21, 21, 12), 14, 3, .55, .92, .02, .04, M["pave"])], (j_ * 19 + 9.5 * (i % 2), i * 19, -13.5 + g.uniform(-1, 1)), (0, 0, g.uniform(-8, 8)))[0])
    vue(60, 32, 47, 14, (0, 0, -3))
    lum(2.4)
    for i in (4, 0, 8):
        point(tuple(tips[i]), (1, .55, .18), 9 if i == 4 else 5, 5)
    im, isol = photo(o), photo(S_)
    T = Toile()
    fond_(T, (0, 0), 1.2, 5)
    sujet(T, isol, None, None, .95, .2, 1.2)
    T.assombrit(sstep(.55, 1.25, np.hypot(X, Y)) * .7)
    sujet(T, im, (2.4, .7, .45), (2.6, 1.5, .5), 1.3, .9, 1.35)
    Q = proj(tips)
    for i, q in enumerate(Q):
        if i != 4:
            etincelle(T, tuple(q), .30, .70, 20 + i)
    c = proj([tips[4] - (0, 0, 8)])[0]                                                   # celui du milieu saute
    rayons(T, tuple(c), (2.0, 1.0, .4), 1.8, 6, 6, .30)
    L = I.langues(tuple(c), 90, 11, .46, .085, 1.5, 4, .2, .03)
    feu(T, L, O_, 8, .08, 1.05, 2.3, .55, .8, .95)
    halo(T, tuple(c), .24, (2.2, 1.1, .35), .8, 1.6)
    halo(T, tuple(c), .10, (3, 2.8, 2.2), 1.4, 1.6)
    etincelles(T, 80, tuple(c), 1.1, O_, 7, None, .5, .0080, .07, 2.5, .15)
    fini(T, "p37_2")


def gerbe(T, c, R, P, n=22, seed=0, k=1.0, chute=.22, ep=1.0, double=True):
    """Chrysantheme de feu d'artifice : traits courbes qui retombent, une perle brillante au bout de chacun."""
    g = np.random.default_rng(seed)
    c = np.asarray(c, float)
    halo(T, tuple(c), R * 1.15, P[2][1], .55 * k, 1.8)
    for rg, (m, r0) in enumerate(((n, 1.0), (int(n * .6), .60)) if double else ((n, 1.0),)):
        for i in range(m):
            a = (i + .5 * rg + g.uniform(-.18, .18)) * TAU_ / m
            l = R * r0 * g.uniform(.86, 1.08)
            u = np.array((math.cos(a), math.sin(a)))
            L = [c + u * l * t - (0, chute * R * t ** 2.2 * r0) for t in (.08, .35, .65, 1.0)]
            q, t, _ = trait(L, [.004 * ep, .011 * ep, .017 * ep, .012 * ep], 14)
            h = np.clip(q, 0, 1) ** .8 * (.35 + .65 * t)
            T.ajoute(flou(h, 7) * .7 * k, P[2][1])
            T.couvre(np.asarray(I.rampe(np.clip(h * 1.05, 0, 1).astype(np.float32), P)) * k + T.C * .3, sstep(.0, .35, h))
            e = L[-1]
            T.ajoute(np.exp(-(np.hypot(X - e[0], Y - e[1]) / (.022 * ep)) ** 2) * 1.5 * k, P[4][1])


def a3():
    """Bouquet final : tout le ciel eclate au-dessus du palais ; au sol, les gens ont leve la tete."""
    matieres_()
    T = Toile()
    fond_(T, (0, .2), 1.5, 8, "nuage", .55)
    fumee(T, np.clip(1 - np.hypot(X / 1.0, (Y - .2) / .75), 0, 1) * .8, (.020, .008, .022), (.30, .070, .11), 6, 2.0, op=.7)
    gerbe(T, (-.62, .56), .40, T_, 16, 3, .9, .26, .85)
    gerbe(T, (.66, .60), .36, J_, 15, 5, .95, .26, .85)
    gerbe(T, (.70, .00), .24, O_, 12, 8, .85, .3, .7, False)
    gerbe(T, (-.74, -.02), .22, J_, 11, 9, .8, .3, .7, False)
    q, t, _ = trait([(.03, -.95), (-.01, -.4), (0, .16)], [.030, .020, .012], 16)           # la trainee de la fusee
    T.ajoute(np.clip(q, 0, 1) ** .7 * (.3 + .7 * t) * 1.3, (2.0, .9, .35))
    rayons(T, (0, .18), (1.8, .45, .35), 1.6, 5, 6, .95)
    gerbe(T, (0, .18), .74, R_, 26, 2, 1.15, .20, 1.45)
    gerbe(T, (0, .18), .40, O_, 16, 7, 1.0, .18, 1.1, False)
    halo(T, (0, .18), .30, (2.4, 1.0, .5), 1.1, 1.6)
    halo(T, (0, .18), .10, (3, 2.8, 2.3), 1.7, 1.6)
    prof = [(-1.05, -.60), (-.86, -.60), (-.86, -.46), (-.80, -.36), (-.74, -.46), (-.74, -.62), (-.40, -.62), (-.40, -.52), (-.30, -.52), (-.22, -.40), (-.05, -.34), (0, -.20), (.05, -.34), (.22, -.40), (.30, -.52), (.40, -.52), (.40, -.62), (.74, -.62), (.74, -.46), (.80, -.36), (.86, -.46), (.86, -.60), (1.05, -.60)]
    h = np.interp(X, *zip(*prof))                                                      # le palais, en ombre
    m = sstep(.012, -.012, Y - h)
    T.couvre(np.array((.020, .008, .018)), m)
    T.ajoute(np.exp(-((Y - h) / .016) ** 2) * (Y < h + .01) * .75 * np.exp(-(X / .75) ** 2), (2.0, .65, .40))
    for x in np.arange(-.66, .70, .11):                                                # fenetres eclairees
        for y in (-.72, -.84):
            if abs(x) > .04:
                T.couvre(np.array((1.35, .75, .20)), sstep(1.15, .85, np.maximum(np.abs(X - x) / .020, np.abs(Y - y) / .034)))
    etincelles(T, 70, (0, .15), 1.15, R_, 5, None, .5, .0070, .05, 2.4, .35)
    etincelles(T, 40, (0, .2), 1.1, O_, 6, 270, .9, .0060, .06, 2.0, .3)
    fini(T, "p37_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 37)
