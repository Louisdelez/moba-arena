"""Les cinq icones de sorts de Ruadh (256 x 256), dans la peinture de icones.py.

P Mains baladeuses   0 Sourire   1 Boite a surprise   2 Poignard glisse   3 Tour de passe-passe
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_ruadh:P 0 1 2 3'   puis   'sorts_ruadh:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_ruadh as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

POMME = (.55, 1.0, .20)
R_ = [(0, (.008, .024, .003)), (.25, (.075, .26, .012)), (.55, (.62, 1.25, .16)), (.82, (1.6, 2.2, .70)), (1, (2.6, 2.9, 1.9))]
OR_ = [(0, (.030, .012, .003)), (.25, (.34, .14, .014)), (.55, (1.25, .70, .10)), (.82, (2.2, 1.6, .50)), (1, (2.9, 2.6, 1.6))]
ROUX_ = [(0, (.030, .006, .002)), (.25, (.36, .060, .010)), (.55, (1.25, .38, .060)), (.82, (2.2, 1.2, .36)), (1, (2.9, 2.4, 1.5))]
VIO = [(0, (.014, .004, .030)), (.25, (.16, .030, .34)), (.55, (.80, .26, 1.4)), (.82, (1.8, 1.1, 2.3)), (1, (2.7, 2.4, 3.0))]


def matieres_():
    socle(POMME)
    C_.matieres_()
    mk("noir", (.022, .017, .019), .25, 0.0, lo=.6, hi=2.2, edge=1.2, scale=.1, ao=3, bump=.03, cavity=.6, genre=None)
    mk("patte", (.052, .036, .036), .55, 0.0, lo=.5, hi=2.0, edge=1.8, scale=.10, ao=6, bump=.14, cavity=.9, genre=None)
    mk("coussin", (.160, .085, .080), .48, 0.0, lo=.6, hi=1.7, edge=1.4, scale=.12, ao=5, bump=.10, cavity=.9, genre=None)
    mk("croc", (.700, .620, .470), .35, 0.0, lo=.7, hi=1.3, edge=1.4, scale=.12, ao=4, bump=.05, cavity=.8, genre=None)
    mk("sombre", (.030, .022, .024), .5, 0.0, lo=.6, hi=1.8, edge=1.2, scale=.1, ao=4, bump=.05, cavity=.8, genre=None)
    mk("gilet_i", (.420, .235, .030), .75, 0.0, lo=.55, hi=1.5, edge=1.4, scale=.07, ao=8, bump=.10, cavity=.9, genre=None)
    mk("bourse", (.330, .125, .040), .65, 0.0, lo=.5, hi=1.6, edge=1.6, scale=.08, ao=7, bump=.14, cavity=.9, genre=None)
    mk("piece", (.640, .390, .080), .22, .95, lo=.45, hi=1.6, edge=1.8, scale=.08, ao=5, bump=.05, cavity=.9, genre=None)
    mk("rouge_l", (.500, .040, .026), .34, 0.0, lo=.55, hi=1.5, edge=1.5, scale=.10, ao=6, bump=.06, cavity=.9, genre=None)
    mk("creme_l", (.660, .570, .400), .40, 0.0, lo=.6, hi=1.3, edge=1.4, scale=.10, ao=6, bump=.06, cavity=.9, genre=None)
    C_.braise_("iris", (.360, 1.0, .050))
    M["crin"] = M.get("crin") or mk("crin", (.5, .15, .03), .6, 0.0)


def lum(k=2.8, g=(.45, 1, .20), d=(1, .75, .40), amb=(.11, .12, .09)):
    lumiere((1, .92, .80), k, g, 9, d, 8, amb)


def p():
    """Mains baladeuses : deux doigts noirs tirent une bourse par son cordon ; les pieces suivent."""
    matieres_()
    g = np.random.default_rng(3)
    o = []
    v = C_.Vol((-34, -30, -44), (34, 30, 22), .8)                                    # la bourse
    w = v.new()
    w.add(C_.ell((0, 0, -20), (22, 19, 18)))
    w.add(C_.limb([(0, 0, -8), (0, 0, 4), (0, 0, 12)], [13, 6.2, 9.5]), 5)
    th = np.arctan2(v.X, -v.Y)
    D = w.D - (1.5 * (1 - 2 * np.abs(np.sin(th * 5 + .4 * np.sin(v.Z * .2)))) * np.exp(-((v.Z - 0) / 13) ** 2)).astype(np.float32)
    D = np.maximum(D, v.Z - 11 - 2.2 * np.sin(th * 7)).astype(np.float32)
    o.append(C_.tailler(v.mesh(D, M["bourse"], 9000), 3.2, .8))
    a = np.linspace(0, TAU_, 41)
    for z in (3.0, 5.4):
        o.append(tu(np.stack([np.cos(a) * 8.0, np.sin(a) * 8.0, z + 0 * a + .5 * np.sin(a * 2)], 1), 1.05, 7, "piece"))
    o.append(H.blob((0, -18.6, -20), (6.8, 1.6, 6.8), "rouge_l", sub=3))
    o.append(C_.enseigne_("coeur", (0, -20.4, -20), (1, 0, 0), (0, 0, 1), (0, -1, 0), 4.2, "piece", .5))
    pose(o, (0, 0, 0), (0, 14, 0), 1.0)
    pose(o, (-9, -4, -8), (0, 0, 0), 1.0)
    b = A3(-6, -6, 0)
    o += [tu([b + (1, 0, -2), b + (6, -2, 10), A3(6, -10, 20)], [1.0, 1.0, 1.0], 7, "piece"), tu([b + (-2, -3, -2), b + (0, -4, 11), A3(5, -11, 21)], [1.0, 1.0, 1.0], 7, "piece")]
    # La patte, qui vient d'en haut a droite
    doigts = [([(40, 2, 52), (26, -8, 45), (14, -12, 34), (5, -14, 20)], (7.0, 6.2, 5.2, 3.8)), ([(46, 4, 40), (32, -6, 28), (18, -10, 20), (8, -9, 18)], (7.0, 6.0, 5.0, 3.7)),
              ([(44, 10, 58), (24, 6, 64), (6, 4, 60), (-10, 0, 50)], (6.8, 6.0, 5.0, 3.6)), ([(48, 14, 62), (32, 14, 74), (14, 14, 76), (-2, 11, 70)], (6.4, 5.4, 4.5, 3.3))]
    o.append(C_.tailler(H.blob((50, 6, 52), (17, 13, 18), "patte", sub=4), 3, .7))
    for P, r in doigts:
        S_ = spline(np.array(P, float), 26)
        o.append(tu(S_, np.interp(np.linspace(0, 1, 26), [0, .33, .66, 1], r) * (1 + .12 * np.abs(np.sin(np.linspace(0, PI * 3, 26)))), 12, "patte"))
        d = C_.unit(S_[-1] - S_[-4])
        o.append(C_.pointe([S_[-1] - d, S_[-1] + d * 5 + (0, -1.2, -.5), S_[-1] + d * 11 + (0, -3.0, -2.0)], 2.9, .1, "croc", 9, 8))
    K = []
    for rg in range(4):
        for i in range(24):
            b_ = i * TAU_ / 24 + .13 * rg
            ax = C_.unit(A3(1, .1, .55))
            u = C_.unit(np.cross(ax, (0, 1, 0)))
            n = u * math.cos(b_) + np.cross(ax, u) * math.sin(b_) * .85
            q = A3(56, 6, 56) + ax * rg * 5 + n * 15
            l = g.uniform(8, 13)
            c = A3(.46, .13, .025) * g.uniform(.6, 1.3)
            K.append(([q + ax * 3, q + n * 2.4 - ax * l * .3, q + n * 3.2 - ax * l * .7, q + n * 2.0 - ax * l], 1.8 * g.uniform(.7, 1.3), c, c * 1.6, n))
    o.append(C_.poils(K))
    for i, (x, y, z, r0, r1) in enumerate(((-34, -8, -38, 30, 20), (-20, -14, -47, -40, 10), (14, -12, -40, 20, -50), (30, -6, -26, -25, 30), (-40, 0, -14, 50, -20), (34, -8, -48, 10, 45))):      # les pieces
        q = [C_.tournage((0, 0, 0), [(0, -1.3), (5.2, -1.3), (6.8, -1.6), (7.2, 0), (6.8, 1.6), (5.2, 1.3), (0, 1.3)], "piece", 24, (0, -1, 0), 24), C_.enseigne_(("pique", "trefle", "carreau")[i % 3], (0, -1.6, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), 3.2, "bronze", .3)]
        pose(q, (x, y, z), (r0, r1, r0 - r1), .98)
        o += q
    pose(o, (-2, 0, -6), (0, 0, 0), .92)
    vue(58, 32, 4, 0)
    lum(2.9, (1, .60, .15), (1, .80, .40))
    im = photo(o)
    T = Toile()
    fond(T, (.030, .014, .004), (.110, .054, .012), (.80, .40, .060), (-.1, -.1), 1.5, .95, 5, "rayons")
    halo(T, (-.10, -.15), .90, (1.3, .70, .12), .8, 1.8)
    sujet(T, im, (2.8, 1.7, .5), (3.0, 1.9, .7), 1.4, .95, 1.4)
    for x, y in ((-.62, -.72), (-.72, -.22), (.55, -.44), (.62, -.86), (-.34, -.88)):
        for q in (0, 90):
            for s in (1, -1):
                k_, _, _ = trait([(x, y), np.array((x, y)) + rot2(q) * s * .13], [.016, .001], 2)
                T.ajoute(np.clip(k_, 0, 1) * 1.2, (2.8, 2.2, 1.0))
    etincelles(T, 40, (-.1, -.2), 1.0, OR_, 5, -90, .8, .006, .06, 2.3, .2)
    fini(T, "p54_P")


def a0():
    """Sourire : dans le noir, rien que deux yeux verts et le sourire, avec sa dent en or ; le poison goutte."""
    matieres_()
    o = []
    c = spline(np.array([(-46, -6, 4), (-30, -16, -13), (0, -22, -21), (28, -16, -13), (48, -4, 12)], float), 60)
    h = lambda t: 10.5 * np.sin(np.clip(t, 0, 1) * PI) ** .55 + .4
    k = np.linspace(0, 1, 60)
    for s in (1, -1):                                                              # levres
        P = c + np.stack([0 * k, 0 * k + 1.0, s * (h(k) + .8)], 1)
        o.append(tu(P, 1.6 + 1.1 * np.sin(k * PI), 9, "sombre"))
    G = np.stack([np.stack([c[:, 0], c[:, 1] + 6, c[:, 2] + q * h(k)], 1) for q in np.linspace(1, -1, 7)])
    o.append(C_.coque(G, "noir", None, (0, 40, 0), .6, .1, .1, .1, 0, 60, 7, False, (0, 0, 0, 0), True))
    n = 13
    for s in (1, -1):                                                              # dents : longues sur les cotes
        for i in range(n):
            t = (i + .5 + (.5 if s < 0 else 0)) / (n + .5)
            p0 = A3(*[np.interp(t, k, c[:, q]) for q in range(3)])
            H_ = float(h(np.array(t)))
            l = H_ * (1.75 if i in (2, n - 3) else 1.18 if 3 < i < n - 4 else 1.35) * (1 if s > 0 else .92)
            m_ = "piece" if (s > 0 and i == n - 3) else "croc"
            a = p0 + A3(0, 1.0, s * H_ * 1.02)
            o.append(C_.pointe([a, a - A3(0, 1.4, s * l * .5), a - A3(0, .2, s * l)], 3.5 if i not in (2, n - 3) else 4.0, .15, m_, 9, 9, None, [.85, 1, .05]))
    for s in (1, -1):                                                              # les yeux
        o += C_.oeil_bete((s * 24, -8, 28), (s * .12, -1, -.05), 9.0, "iris", .80, .40, .55)
        o.append(tu([(s * 11, -14, 27), (s * 20, -18, 36), (s * 32, -14, 38), (s * 41, -6, 34)], [1.0, 3.6, 3.0, .6], 9, "sombre"))
    for x, l in ((-20, 13), (6, 19), (31, 11)):                                       # gouttes de poison
        i = int(np.argmin(np.abs(c[:, 0] - x)))
        b = c[i] - A3(0, 3.0, h(k)[i] * .8)
        o += [tu([b, b - (0, 0, l * .6), b - (0, 0, l)], [.7, .9, 1.7], 8, "pomme_a"), H.blob(tuple(b - (0, 0, l + 1.2)), (2.3, 2.3, 2.8), "pomme_a", sub=3)]
    pose(o, (0, 0, -3), (0, -4, 0), .96)
    vue(56, 32, 2, 0)
    lum(2.7, (.40, 1, .15), (.40, .9, .25), (.09, .12, .07))
    im = photo(o)
    T = Toile()
    fond(T, (.004, .014, .003), (.014, .052, .008), (.12, .42, .040), (0, -.1), 1.3, .85, 6, "spirale")
    x, y = X, Y - .06                                                              # la tete, a peine visible
    d = np.minimum(np.hypot(x / .80, (y - .08) / .74), 9)
    m = sstep(1.04, .92, d)
    for s in (1, -1):
        t = np.clip((y - .35) / .75, 0, 1)
        m = np.maximum(m, sstep(.02, -.02, np.abs(x - s * (.50 + .12 * t)) - .27 * (1 - t) ** .8) * (y > .3) * (y < 1.09))
    T.couvre(np.ones((S, S, 1)) * np.array((.006, .012, .005)), m * .94)
    T.ajoute(np.clip(m - I.flou(np.roll(np.roll(m, 5, 0), 0, 1), 3), 0, 1) * .75, (.55, 1.5, .20))
    for s in (1, -1):
        e = proj([tuple(A3(s * 23, -8, 24))])[0]
        halo(T, e, .34, (.45, 1.4, .16), 1.0, 1.7)
    sujet(T, im, (1.4, 2.8, .7), (1.2, 2.6, .6), 1.5, .6, 1.4)
    for s in (1, -1):
        e = proj([tuple(A3(s * 23, -8, 24))])[0]
        halo(T, e, .20, (.5, 1.5, .18), .7, 1.7)
    e = proj([tuple(A3(27, -18, -9))])[0]
    for q in (45, 135, 225, 315):
        k_, _, _ = trait([e, e + rot2(q) * .16], [.020, .001], 2)
        T.ajoute(np.clip(k_, 0, 1) * 1.4, (3.0, 2.4, 1.1))
    etincelles(T, 30, (0, -.5), .9, R_, 5, -90, .7, .006, .06, 2.0, .2)
    fini(T, "p54_0")


def a1():
    """Boite a surprise : le couvercle saute, une machoire sur ressort en jaillit."""
    matieres_()
    o = [q for q in C_.boite_surprise((0, 0, 0), 0, 3.6)]
    pose(o, (0, 0, 0), (0, 0, 28), 1.0)
    pose(o, (-3, 0, -37), (0, 0, 0), 1.0)
    couv = []
    for q in list(o):                                                              # le couvercle est rejete en arriere
        P = getV(q)
        if P[:, 2].min() > -37 + 13.2:
            o.remove(q)
            q.hide_render = True
    couv = [C_.poutre([(-17, 0, 0), (17, 0, 0)], [17], [1.8], "ronce", (0, 0, 1), 5, 12, 3, 18)] + [C_.net(q, 16) for q in C_.cabochon((0, 0, 1.8), 5, 5, "pomme_b", "laiton_a", (0, 0, 1), 2.4, 14, 1.2)]
    for s in (1, -1):
        couv += [tu([(-17, s * 16.4, 0), (17, s * 16.4, 0)], 1.8, 7, "laiton_a"), tu([(s * 17, -16.4, 0), (s * 17, 16.4, 0)], 1.8, 7, "laiton_a")]
    pose(couv, (0, 0, 0), (-112, 0, 28), 1.0)
    pose(couv, (4, 19, -8), (0, 0, 0), 1.0)
    a = np.linspace(0, TAU_ * 4.6, 150)                                              # le ressort
    k = a / a[-1]
    ax = np.stack([-3 + 7 * k ** 1.5, -2 - 14 * k, -26 + 38 * k], 1)
    r = 9.5 - 1.5 * k
    o.append(tu(ax + np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a], 1), 1.45, 8, "etain"))
    t = []                                                                         # la machoire de bois
    for s, inc in ((1, -30), (-1, 24)):
        g_ = []
        v = C_.Vol((-26, -34, -4), (26, 20, 20), .8)
        w = v.new()
        w.add(C_.ell((0, -4, 2), (21, 25, 13.5)))
        D = np.maximum(np.maximum(w.D, -v.Z), -(v.full(C_.ell((0, -8, -2), (15.5, 23, 9)))))
        g_.append(C_.tailler(v.mesh(D.astype(np.float32), M["rouge_l"], 5000), 3, .7))
        for i in range(9):
            b = math.radians(-172 + 164 * i / 8)
            q = A3(math.cos(b) * 18.2, -4 + math.sin(b) * 21.8, 1.0)
            g_.append(C_.pointe([q, q + (0, 0, -5), q + (math.cos(b) * -1.5, math.sin(b) * -1.5, -10.5)], 3.3, .15, "croc", 8, 7, None, [1, .8, .04]))
        if s < 0:
            for q in g_:
                setV(q, getV(q) * (1, 1, -1))
                q.data.flip_normals()
        else:
            for sx in (1, -1):                                                     # deux yeux peints, qui louchent
                g_ += [H.blob((sx * 9, -12, 14), (6.4, 5.4, 6.4), "creme_l", sub=3), H.blob((sx * 7.6, -17.0, 15.0), (2.7, 1.6, 2.7), "noir", sub=3)]
        pose(g_, (0, 14, 0), (0, 0, 0), 1.0)
        pose(g_, (0, 0, 0), (inc, 0, 0), 1.0)
        t += g_
    pose(t, (0, -14, 0), (0, 0, 0), 1.0)
    pose(t, (5, -16, 21), (0, 0, 14), 1.0)
    im_o = o + couv + t
    pose(im_o, (0, 0, 1), (0, 0, 0), .90)
    vue(60, 32, 7, 0)
    lum(2.9, (.75, .25, 1), (.55, 1, .25), (.12, .09, .14))
    point((0, -10, -12), (.55, 1, .20), 7, 6)
    im = photo(im_o)
    T = Toile()
    fond(T, (.016, .005, .030), (.062, .020, .115), (.46, .14, .80), (0, 0), 1.45, 1.0, 8, "rayons")
    e = np.array((-.04, -.28))
    rayons(T, e, (.70, 1.6, .25), 1.2, 5, 6, 1.4)
    halo(T, e, .85, (.45, 1.3, .16), .75, 1.8)
    sujet(T, im, (1.8, .9, 3.0), (1.6, 2.7, .8), 1.4, .95, 1.4)
    halo(T, e, .32, (.40, 1.2, .16), .45, 1.8)
    r = np.random.default_rng(6)
    for i in range(16):                                                            # confettis
        c = np.array((r.uniform(-.95, .95), r.uniform(-.1, .95)))
        if np.hypot(*c) < .52:
            c = c / np.hypot(*c) * r.uniform(.62, .9)
        q = r.uniform(0, 180)
        k_, _, _ = trait([c - rot2(q) * .035, c + rot2(q) * .035], [.020, .020], 2)
        T.couvre(np.ones((S, S, 1)) * np.array(((.85, .10, .06), (.95, .60, .08), (.45, .95, .15), (.92, .84, .66))[i % 4]) * 1.1, sstep(0, .3, k_))
    etincelles(T, 34, tuple(e), 1.1, R_, 7, 90, .7, .006, .08, 2.4, .2)
    fini(T, "p54_1")


def a2():
    """Poignard glisse : il sort d'une manche a carreaux, au ras de la table, un as colle a la lame."""
    matieres_()
    L = C_.tranche([(0, 0, 10), (0, .6, 36), (0, 0, 68)], [(0, 6.0), (.35, 7.0), (.75, 4.8), (1, 0)], [(0, 6.0), (.35, 7.0), (.75, 4.8), (1, 0)], [(0, 2.6), (.6, 2.0), (1, .1)],
                   [(-1, .04, "acier_t"), (-.55, .55, "acier_n"), (-.14, .95, "pomme_a"), (.14, .95, "acier_n"), (.55, .55, "acier_t"), (1, .04, None)], 28, angle=11)
    L += [C_.net(tu([(0, -13.5, 9), (0, -7, 6.5), (0, 0, 7), (0, 7, 6.5), (0, 13.5, 9)], [1.4, 1.8, 2.8, 1.8, 1.4], 9, "laiton_a"), 24), H.blob((0, -14, 9.4), (2.3, 2.3, 2.3), "pomme_b", sub=3), H.blob((0, 14, 9.4), (2.3, 2.3, 2.3), "pomme_b", sub=3)]
    C_.poignee(L, -18, 5, 2.5, "ronce", "laiton_a", 2.6, .7)
    pose(L, (0, 0, 0), (0, 0, 90), 1.0)
    pose(L, (0, 0, 0), (0, -116, 0), 1.0)
    pose(L, (16, -8, 5), (0, 0, 0), 1.0)
    d = A3(-math.sin(math.radians(116)), 0, math.cos(math.radians(116)))
    ca = C_.carte_((0, 0, 0), (1, 0, 0), (0, 0, 1), "pique", 4.6)
    pose(ca, (0, 0, 0), (0, 22, 14), 1.0)
    pose(ca, (16, 6, 12), (0, 0, 0), 1.0)
    ca2 = C_.carte_((0, 0, 0), (1, 0, 0), (0, 0, 1), "coeur", 4.6)
    pose(ca2, (0, 0, 0), (0, 52, -10), 1.0)
    pose(ca2, (26, 14, 4), (0, 0, 0), 1.0)
    vue(56, 32, 6, 0)
    lum(3.0, (.40, .85, 1), (.60, 1, .30), (.10, .13, .14))
    im = photo(L + ca + ca2)
    T = Toile()
    fond(T, (.004, .018, .020), (.012, .070, .072), (.08, .42, .38), (-.1, 0), 1.4, 1.0, 7, (-26,))
    r = np.random.default_rng(4)
    u = rot2(180 + 26)
    n_ = np.array((-u[1], u[0]))
    for i in range(22):                                                            # vitesse
        a = n_ * r.uniform(-1.1, 1.1) - u * r.uniform(-.3, 1.2)
        k_, t_, _ = trait([a, a + u * r.uniform(.4, .9)], [.003, .005 + .012 * r.random()], 2)
        T.ajoute(np.clip(k_, 0, 1) * (.3 + .7 * t_) * r.uniform(.25, .85), (.8, 2.0, 1.6))
    P = [-u * 1.35 + n_ * .16, -u * .5 + n_ * .06, u * .95]
    k_, t_, _ = trait(P, [.24, .22, .02], 24, .03 * np.sin(X * 12), 0)                 # la trainee de poison
    T.ajoute(I.flou(np.clip(k_, 0, 1), 14) * .55, R_[2][1])
    T.couvre(np.asarray(I.rampe(np.clip(np.clip(k_, 0, 1) ** .8 * (.55 + .5 * bruit(X * 5, Y * 5, 4, 3)), 0, 1), R_)), sstep(0, .3, k_) * .80)
    sujet(T, im, (.9, 2.4, 2.4), (1.6, 2.7, .8), 1.45, .95, 1.4)
    e = proj([tuple(A3(16, -8, 5) + d * 67)])[0]
    halo(T, e, .22, (.7, 1.8, .4), 1.1, 1.6)
    for q in (0, 90, 180, 270):
        k_, _, _ = trait([e, e + rot2(q + 20) * .22], [.022, .001], 2)
        T.ajoute(np.clip(k_, 0, 1) * 1.4, (2.2, 2.9, 1.8))
    etincelles(T, 30, (0, 0), 1.0, R_, 6, 206, .4, .006, .10, 2.2, .2)
    fini(T, "p54_2")


def a3():
    """Tour de passe-passe : un renard, deux renards ; le second n'est que cartes qui s'envolent."""
    matieres_()
    v, o = C_.tete_renard()
    e0 = np.asarray(C_.E0, float)
    o = list(o)
    g = np.random.default_rng(4)
    K = []
    for rg in range(7):                                                            # col de poil
        for i in range(44):
            b = i * TAU_ / 44 + rg * .1
            n = A3(math.sin(b), -math.cos(b) * .9, 0)
            a = e0 + A3(0, 3.0, -7.5 - 2.0 * rg) + n * (6.6 + rg * .85)
            l = g.uniform(3.4, 5.8)
            c = (C_.CREME * .7 if n[1] < -.2 else C_.ROUX * .8) * g.uniform(.6, 1.25)
            K.append(([a, a + n * 1.6 + (0, 0, -l * .3), a + n * 2.6 + (0, 0, -l * .7), a + n * 2.4 + (0, 0, -l)], .80 * g.uniform(.7, 1.3), c, c * 1.35, n))
    o.append(C_.poils(K))
    pose(o, tuple(-e0 + (0, 0, 1.0)), (0, 0, 0), 1.0)
    pose(o, (0, 0, 0), (0, 0, 30), 2.05)
    pose(o, (-13, 0, -7), (0, 0, 0), 1.0)
    vue(58, 32, 0, 0)
    lum(2.9, (1, .45, .12), (.45, 1, .20))
    im = photo(o)
    for q in o:
        q.hide_render = True
    c_ = []
    r = np.random.default_rng(9)
    for i in range(11):                                                            # les cartes du double
        q = C_.carte_((0, 0, 0), (1, 0, 0), (0, 0, 1), ("pique", "coeur", "trefle", "carreau")[i % 4], 2.0 + .9 * (i % 3) * .5, dos=False)
        pose(q, (0, 0, 0), (r.uniform(-35, 35), r.uniform(-60, 60), r.uniform(-45, 45)), 1.0)
        b = math.radians(-70 + 17 * i)
        R = 24 + 11 * (i % 3) * .6
        pose(q, (18 + math.cos(b) * R * .85, -8 + 5 * (i % 2), 4 + math.sin(b) * R * 1.15), (0, 0, 0), 1.0)
        c_ += q
    im2 = photo(c_)
    T = Toile()
    fond(T, (.030, .010, .004), (.110, .034, .010), (.80, .25, .045), (.3, .1), 1.4, 1.0, 5, "spirale")
    e = np.array((.46, .08))
    rayons(T, e, (.7, 1.6, .25), 1.1, 6, 6, 1.4)
    halo(T, e, .75, (.55, 1.5, .18), 1.0, 1.7)
    b = np.roll(im.a, int(S * .27), 1)                                               # le double : la meme silhouette, en lumiere verte
    b[:, :int(S * .27)] = 0
    b = I.flou(b.astype(np.float32), 2)
    T.couvre(np.asarray(I.rampe(np.clip(b * (.40 + .35 * bruit(X * 5, Y * 5, 4, 5) + .12 * np.sin(Y * 60)), 0, 1), R_)), b * .92)
    T.ajoute(np.clip(b - I.flou(b, 9), 0, 1) * 1.6, (1.4, 2.6, .6))
    sujet(T, im2, (1.4, 2.7, .7), (1.4, 2.7, .7), 1.35, .9, 1.4)
    sujet(T, im, (3.0, 1.5, .5), (1.4, 2.7, .7), 1.4, .95, 1.35)
    etincelles(T, 60, tuple(e), 1.0, R_, 7, None, .5, .0065, .08, 2.5, .3)
    fini(T, "p54_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 54)
