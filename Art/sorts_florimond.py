"""Les cinq icones de sorts de Florimond (256 x 256).

P Accord   0 Marche   1 Ballade   2 Gigue   3 Rappel
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_florimond:P 0 1 2 3'   puis   'sorts_florimond:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_florimond as C_
from sorts_lot80 import *

TAU = TAU_


def depart():
    scene(C_)
    mk("or_", (.88, .50, .085), .20, 1.0, lo=.45, hi=1.8, edge=2.0, scale=.05, ao=8, bump=.07, cavity=.9)
    mk("cuir_i", (.46, .215, .085), .40, lo=.45, hi=1.8, edge=2.0, scale=.05, ao=10, bump=.18, cavity=.95)
    mk("cuir_n", (.200, .095, .050), .42, lo=.5, hi=1.9, edge=1.9, scale=.05, ao=9, bump=.18, cavity=.95)
    mk("bois_i", (.62, .20, .060), .28, lo=.5, hi=1.7, edge=1.8, scale=.05, ao=9, bump=.12, cavity=.95)
    mk("peau_i", (.80, .66, .46), .5, lo=.6, hi=1.3, edge=1.3, scale=.05, ao=9, bump=.10, cavity=.8)
    gemme("coeur_i", (.20, .004, .030), (1.0, .070, .20), (1, .56, .62), .95, .035, .07, .5)
    gemme("menthe_i", (.004, .10, .050), (.10, 1.0, .46), (.80, 1, .90), 1.2, .05, .10, .5)


def corps_(L, mat, pas=.6, faces=14000, k=.6, D0=None):
    """Volume fondu a partir de primitives. L = [(champ(v), adouci)]."""
    P0, P1 = D0
    v = Vol(P0, P1, pas)
    v.D = np.full(v.n, 9., np.float32)
    for f, s in L:
        v.add(f, s)
    return v


def note3(s=1.0, crochets=1, mat="or_", double=False):
    """Note de musique en volume : tetes, hampes, barre ou crochet."""
    tetes = [(-13, -20), (15, -14)] if double else [(-6, -20)]
    v = Vol((-32, -9, -34), (34, 9, 38), .55)
    v.D = np.full(v.n, 9., np.float32)
    X_, Y_, Z_ = v.X, v.Y, v.Z
    for x, z in tetes:
        c, q = math.cos(math.radians(24)), math.sin(math.radians(24))
        a, b = (X_ - x) * c + (Z_ - z) * q, -(X_ - x) * q + (Z_ - z) * c
        v.D = np.minimum(v.D, (np.sqrt((a / 10.6) ** 2 + (Y_ / 6.4) ** 2 + (b / 7.6) ** 2) - 1) * 6.6).astype(np.float32)
        v.add(limb([(x + 8.6, 0, z + 2), (x + 8.6, 0, z + 46)], [1.9, 1.9]), .8)
    if double:
        for dz in (0, -9.5):
            v.add(limb([(x_ + 8.6, 0, z_ + 43.4 + dz) for x_, z_ in tetes], [3.6, 3.6]), .5)
    else:
        v.add(limb([(2.6, 0, 26), (9, 0, 18), (17, 0, 10), (17.5, 0, 0), (13, 0, -8)], [3.4, 4.2, 3.6, 2.4, .5]), .8)
    return v.mesh(v.D, M[mat] if isinstance(mat, str) else mat, 24000)


def p():
    """Accord : la vielle ronronne, la roue tourne, la troisieme note sera la bonne."""
    depart()
    L = C_.vielle_()
    pose(L, (-3, 0, 0))
    pose(L, (0, 0, 0), (-14, 0, 0))
    pose(L, (0, 0, 0), (0, -40, 0), 2.12)
    pose(L, (1, 0, -3))
    vue(62, 32)
    lumiere((1, .92, .78), 1.35, (.12, 1, .55), 8, (1, .72, .30), 6, (.06, .09, .08))
    im = photo(L)
    T = Toile()
    fond(T, (.003, .026, .017), (.014, .120, .072), (.18, 1.0, .55), (0, 0), 1.4, .95, 4, "spirale")
    c = proj([(-9, -9, -8)])[0]
    for i, k in ((0, .7), (1, .9), (2, 1.6)):                                        # trois cordes vibrent, la troisieme luit
        anneau(T, (0, 0), .56 + .19 * i, .045 + .012 * (i == 2), (.35, 1.2, .72) if i < 2 else (1.5, 1.25, .45), 1.0, k, i, .4)
    sujet(T, im, (.7, 2.6, 1.5), (3.0, 2.0, .7), 1.12, 1.0, 1.45)
    halo(T, c, .16, (.7, 2.4, 1.3), .30, 1.6)
    poussieres(T, 30, (0, 0), 1.15, (1.0, 2.6, 1.6), 5)
    fini(T, "p84_P")


def a0():
    """Marche : une note de laiton qui traverse tout droit, et qui ne s'excuse pas."""
    depart()
    o = [note3(double=True)]
    o += [H.blob((x * 1.0, -6.4, z), (1.5, .8, 1.5), "menthe_i", sub=3) for x, z in ((-13, -20), (15, -14))]
    pose(o, (0, 0, -2), (0, 16, -16), 1.18)
    pose(o, (9, 0, 2))
    vue(60, 32)
    lumiere((1, .93, .80), 2.8, (1, .30, .04), 13, (1, .75, .25), 10, (.15, .09, .06))
    im = photo(o)
    T = Toile()
    u, n = u_(12), u_(102)
    fond(T, (.034, .010, .003), (.205, .055, .010), (1.15, .38, .04), (.3, .05), 1.4, .9, 5, (12,))
    g = np.random.default_rng(4)
    L = []
    for i in range(12):
        w = n * (-.80 + 1.6 * i / 11)
        q = w * .72 + u * g.uniform(-.05, .30)
        e = w + u * -1.35
        L.append(([e, e * .55 + q * .45 + n * .05 * math.sin(i * 2.2), q * .8 + e * .2, q], [.004, .045, .070, .012]))
    feu(T, L, ORANGE, 6, .05, .95, 2.2, .35, .45, .9)
    for d in (.50, .34, .18):                                                       # sillage : les memes contours en arriere
        a = np.roll(im.a, (int(round(d * .21 * im.a.shape[0] / 2)), -int(round(d * im.a.shape[1] / 2))), (0, 1)) if im.a.ndim == 2 else im.a
        T.ajoute(.55 * a * (1 - d) * .8, (1.4, .52, .08))
    sujet(T, im, (3.0, 1.1, .2), (3.0, 2.0, .6), 1.45, 1.0, 1.35)
    c = proj([(30, -4, 22)])[0]
    eclat_(T, c, .20, (2.9, 2.2, 1.0), 1.0, (12, 102, 192, 282), .40)
    etincelles(T, 34, (.1, 0), 1.3, ORANGE, 6, 192, .4, .0065, .13, 2.5, .3)
    fini(T, "p84_0")


def a1():
    """Ballade : le meme air, mais au creux de l'oreille ; il saute d'un coeur a l'autre."""
    depart()
    H2 = I.coeur_2d(1.62, 70)
    H2 = np.asarray(H2) * 1.28
    o = [relief([(x, z) for x, z in H2], 11, "coeur_i", 1.0, .65, True, 20000)]
    b = [note3(mat="or_")]
    pose(b, (0, 0, 0), (0, 6, 0), .92)
    pose(b, (1.0, -12.5, 3))
    pose(o + b, (0, 0, 0), (0, -9, 0), 1.0)
    pose(o + b, (0, 0, 3))
    vue(60, 32)
    lumiere((1, .92, .86), 2.7, (1, .20, .40), 11, (1, .62, .45), 9, (.16, .08, .10))
    im = photo(o + b)
    T = Toile()
    fond(T, (.034, .003, .010), (.190, .014, .045), (1.15, .16, .34), (0, 0), 1.4, .9, 8, "spirale")
    halo(T, (0, .05), .85, (1.5, .35, .50), .7, 2.0)
    for q in ([(-1.10, -.55), (-1.02, .10), (-.80, .42)], [(-.72, .66), (-.38, .98), (.30, 1.0), (.70, .74)], [(.90, .44), (1.02, .05), (.96, -.30), (.80, -.50)], [(.56, -.80), (.20, -.98), (-.30, -.94), (-.80, -1.10)]):   # les bonds
        P = np.array(spline(np.array([(x, y, 0) for x, y in q], float), 24))[:, :2]
        m, t, c_ = trait([tuple(x) for x in P], [.012, .030, .036, .012], 60)
        T.ajoute(1.1 * np.clip(m, 0, 1) ** .8, (2.0, 1.25, .45))
    sujet(T, im, (3.0, .8, 1.1), (3.0, 1.8, 1.2), 1.35, 1.0, 1.35)
    for (x, y), s in (((-.72, .50), .155), ((.76, .56), .125), ((.70, -.66), .165)):    # les trois amis
        u, w = (X - x) / s, (Y - y) / s
        h = (u ** 2 + (w * 1.1 - .55 * np.sqrt(np.abs(u))) ** 2) - .85
        halo(T, (x, y), s * 1.9, (2.2, .5, .6), .7, 1.6)
        T.couvre((.42, .012, .050), sstep(.42, .30, h))
        T.couvre((1.9, .34, .46), sstep(.06, -.06, h))
        T.couvre((2.6, 1.6, 1.5), sstep(.10, .03, np.hypot(u + .38, w - .42) - .10))
    poussieres(T, 26, (0, 0), 1.15, (2.6, 1.4, 1.0), 5)
    fini(T, "p84_1")


def a2():
    """Gigue : la botte a compris l'air avant son proprietaire."""
    depart()
    v = Vol((-40, -16, -36), (34, 16, 42), .7)
    v.D = np.full(v.n, 9., np.float32)
    v.add(limb([(12, 0, 34), (11.5, 0, 14), (11, 0, -4)], [11.4, 9.8, 9.4]), 1)
    v.add(limb([(12, 0, -10), (0, 0, -12), (-14, 0, -14.5), (-25, 0, -14)], [9.8, 9.4, 9.0, 6.6]), 5)
    D = v.D
    for x0, k in ((-3, 1.2), (3, 1.4), (9, 1.1)):                                       # plis de la cheville
        D = D + k * np.exp(-((v.X + v.Z * .75 - x0 + 2 + 1.2 * np.sin(v.Y * .3)) / 1.2) ** 2) * (v.Z > -14) * (v.Z < 14)
    D = np.maximum(D, -21.5 - v.Z).astype(np.float32)
    o = [v.mesh(D, M["cuir_i"], 36000)]
    s = Vol((-40, -16, -36), (34, 16, 0), .7)
    s.D = np.full(s.n, 9., np.float32)
    s.add(limb([(12, 0, -22), (0, 0, -22), (-14, 0, -22), (-26, 0, -21)], [10.8, 9.2, 10.4, 7.6]), 3)
    D = np.maximum(s.D, np.abs(s.Z + 22.6) - 1.7)
    D = np.minimum(D, np.maximum(np.maximum(s.D, 3.5 - s.X), np.abs(s.Z + 27) - 4.0))    # talon
    o.append(s.mesh(D.astype(np.float32), M["cuir_n"], 14000))
    a = np.linspace(0, TAU, 57)
    prof = [(11.8, 20), (14.6, 21), (16.6, 34), (16.2, 38), (14.8, 38.6), (12.4, 36), (11.0, 30)]     # grand revers
    V = [(12 + (r + .9 * math.sin(b * 3 + z * .1)) * math.cos(b) * 1.02, (r + .9 * math.sin(b * 3 + z * .1)) * math.sin(b) * .92, z + 2.0 * math.cos(b * 2 + .5)) for r, z in prof for b in a[:-1]]
    q = mesh("revers", np.array(V), [(i * 56 + j_, i * 56 + (j_ + 1) % 56, (i + 1) * 56 + (j_ + 1) % 56, (i + 1) * 56 + j_) for i in range(len(prof) - 1) for j_ in range(56)], M["cuir_n"])
    o.append(q)
    for z, r in ((6, 10.6), (-3, 10.8)):                                               # sangles et boucles
        P = np.array([(11.6 + r * math.cos(b), r * .98 * math.sin(b), z + 1.6 * math.cos(b)) for b in a[::2]])
        o.append(tu(P, 1.5, 8, "cuir_n"))
        q = C_.boucle4((11.6 - r * .35, -r * .98 - .9, z), (-.3, -1, 0), (1, 0, 0), 6.5, 6.0, "or_", 1.0)
        o += q if isinstance(q, (list, tuple)) else [q]
    for i in range(10):                                                              # couture claire du coup de pied
        x = -26 + 2.6 * i
        y = -8.6 + .35 * abs(i - 4)
        o.append(tu([(x, y - .4, -10.5 + .25 * i), (x + 1.5, y - .5, -10.2 + .25 * i)], .55, 6, "or_"))
    for i in range(3):                                                               # grelots au bout
        o.append(H.blob((-25.0 + i * 4.6, -7.4 - .8 * i, -5.0 + 1.6 * i), (2.5,) * 3, "or_", sub=3))
    pose(o, (3, 0, 0), (0, 0, 0), 1.0)
    pose(o, (0, 0, 0), (0, 27, 0), 1.02)
    vue(62, 32, 5, 10)
    lumiere((1, .95, .86), 2.8, (.20, .65, 1), 12, (.55, .90, 1), 10, (.08, .12, .19))
    im = photo(o)
    T = Toile()
    fond(T, (.003, .014, .044), (.014, .080, .215), (.18, .62, 1.15), (0, -.1), 1.4, .95, 5, "spirale")
    flux(T, (0, -.10), 7, 1.35, .35, BLEU, 5, 170, .075, 1.0, 1, .72)
    sujet(T, im, (.6, 1.8, 3.0), (2.6, 2.3, 1.6), 1.45, 1.0, 1.35)
    for R, k in ((.96, 1.2), (.76, .8)):                                                # la pirouette passe devant
        arc(T, (0, -.36), R, 205, 338, .055, BLEU, .36, 0, 4, k)
    c = proj([(-28, -6, -18)])[0]
    eclat_(T, (c[0], c[1] - .04), .17, (1.8, 2.5, 3.0), .9, (20, 110, 200, 290), .36)
    for x, y, s in ((-.68, .54, .115), (.74, -.30, .095), (-.40, .80, .080)):              # petites notes
        h = np.minimum(np.hypot((X - x) * 1.0 + (Y - y) * .35, (Y - y) * 1.35) - s * .52, np.maximum(np.abs(X - x - s * .44) - s * .09, np.abs(Y - y - s * .85) - s * .85))
        h = np.minimum(h, np.maximum(np.hypot(X - x - s * .72, Y - y - s * 1.45) - s * .34, -(X - x - s * .40)))
        halo(T, (x, y + s * .5), s * 2, (.5, 1.3, 2.2), .7, 1.6)
        T.couvre((1.5, 2.2, 2.7), sstep(.012, -.004, h))
    fini(T, "p84_2")


def a3():
    """Rappel : le tambourin frappe, la salle danse, que cela lui plaise ou non."""
    depart()
    R = 27.0
    o = []
    A_ = np.linspace(0, TAU, 97)
    pr = [(R - 1.8, -5.5), (R + .4, -5.5), (R + 1.4, -4.4), (R + 1.4, 4.4), (R + .4, 5.5), (R - 1.8, 5.5)]
    o.append(place(lathe(pr, 96, M["bois_i"], "cercle", cap=False), (0, 0, 0), (90, 0, 0)))
    o.append(place(lathe([(R - .6, 5.0), (R - 3, 5.9), (R * .5, 5.3), (.05, 4.6)], 96, M["peau_i"], "peau"), (0, 0, 0), (90, 0, 0)))
    a = np.linspace(.4, 4.6 * PI, 90)                                                  # spirale peinte
    r = np.linspace(1.5, 18.5, 90)
    o.append(tu(np.array([(rr * math.cos(b), -5.7 - .035 * rr, rr * math.sin(b)) for b, rr in zip(a, r)]), np.interp(np.linspace(0, 1, 90), [0, .2, .9, 1], [.6, 1.5, 1.5, .3]), 6, "menthe_i"))
    for i in range(12):
        b = i * TAU / 12
        o.append(H.blob((math.cos(b) * 22.3, -6.0, math.sin(b) * 22.3), (1.15, .6, 1.15), "or_", sub=2))
    for i in range(18):                                                              # clous
        b = (i + .5) * TAU / 18
        o.append(H.blob((math.cos(b) * (R - .4), -6.0, math.sin(b) * (R - .4)), (.95, .6, .95), "or_", sub=2))
    g = np.random.default_rng(3)
    for i in range(7):                                                               # sequins, secoues
        b = i * TAU / 7 + .3
        d = np.array((math.cos(b), 0, math.sin(b)))
        for s in (1, -1):
            q = lathe([(.05, -.9), (2.2, -.7), (2.6, 0), (6.2, .5), (6.5, .2), (6.3, -.2), (3, -.8)], 36, M["or_"], "sequin")
            c = d * (R + 1.4 + g.uniform(.5, 2.0)) + (0, s * 2.1 - .5, 0)
            o.append(place(q, tuple(c), (90 + s * 14 + g.uniform(-9, 9), g.uniform(-9, 9), 0)))
    rb = []
    for x0, m_, w in ((-1, "or_e", 1), (1, "menthe", -1)):
        G = np.array([[(x0 * 3 + w * (3 + 9 * t) + 3.0 * math.sin(t * 6 + x0) + u * 2.6, 3 + 2 * math.sin(t * 5), -R - 1 - 17 * t) for u in (-1, -.3, .3, 1)] for t in np.linspace(0, 1, 18)])
        rb.append(C_.coque(G, m_, None, (0, 40, -40), .5, .3, .1, .1, 0, 4, 18, False, (0, 0, 0, 0), True, angle=40))
    pose(o + rb, (0, 0, 0), (12, 0, -26), 1.17)
    pose(o + rb, (0, 0, 0), (0, 14, 0), .98)
    pose(o + rb, (0, 0, 4))
    vue(62, 34)
    lumiere((1, .92, .82), 2.7, (.55, .18, 1), 13, (1, .45, .85), 10, (.12, .07, .18))
    im = photo(o + rb)
    T = Toile()
    fond(T, (.018, .004, .040), (.100, .020, .190), (.80, .22, 1.20), (0, .05), 1.4, .95, 6, "rayons")
    a = np.arctan2(Y - .05, X)                                                         # ondes qui dansent
    r = np.hypot(X, Y - .05)
    for i in range(4):
        q = r - (.74 + .15 * i) - .030 * np.sin(a * 9 + i * 1.3)
        T.ajoute((1.15 - .2 * i) * np.exp(-(q / .020) ** 2) + .35 * np.exp(-(q / .06) ** 2), (1.25, .40, 1.7))
    sujet(T, im, (1.9, .6, 3.0), (3.0, 1.3, 2.3), 1.35, 1.0, 1.35)
    for i in (1, 3, 5):
        b = i * TAU / 7 + .3
        x, y = 0.0 + math.cos(b) * .82, .06 + math.sin(b) * .82
        eclat_(T, (x, y), .13, (2.8, 2.2, 1.6), .85, (45, 135, 225, 315), .34)
    etincelles(T, 30, (0, .05), 1.25, ROSE, 5, None, .5, .006, .10, 2.4, .75)
    fini(T, "p84_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 84)
