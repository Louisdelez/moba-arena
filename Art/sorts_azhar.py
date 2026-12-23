"""Les cinq icones de sorts d'Azhar (256 x 256), dans la peinture de icones.py.

P Sang de dragon   0 Double morsure   1 Fournaise bleue   2 Souffle   3 Envol
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_azhar:P 0 1 2 3'   puis   'sorts_azhar:planche'
"""
import math
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import atelier as AT
import numpy as np
import h_azhar as C_
import icones as I
from icones import *
from icones import H, M, PI, S, X, Y
from sorts_hagen import eclat, ecrase, u_, vitesse
from sorts_hilda import A3, au_plan, autour, lancer, montre_seule, silhouette

I.vecu = sys.modules["vecu"]
unit = C_.unit
BLEU = [(0, (.001, .006, .040)), (.25, (.010, .070, .46)), (.55, (.075, .52, 1.9)), (.82, (.70, 1.75, 2.9)), (1, (2.3, 2.9, 3.1))]
OCRE = [(0, (.022, .010, .003)), (.25, (.20, .085, .018)), (.55, (.85, .46, .12)), (.82, (1.8, 1.25, .52)), (1, (2.8, 2.4, 1.5))]


def depart():
    base()
    AT.MOTIFS.clear()                                                              # les images de l'icone precedente ont ete effacees
    C_.matieres_()
    gemme("feu_b", (.008, .08, .62), (.08, .55, 1.0), (.80, .98, 1), 2.2, .05, .12, .6)
    mk("ecaille_r", (.340, .098, .034), .36, .10, lo=.35, hi=2.2, edge=2.2, scale=.07, ao=9, bump=.22, cavity=.95)
    mk("ecaille_s", (.560, .340, .150), .38, .08, lo=.40, hi=1.9, edge=2.0, scale=.07, ao=9, bump=.20, cavity=.95)
    mk("ecaille_n", (.100, .040, .028), .36, .10, lo=.40, hi=2.4, edge=2.4, scale=.07, ao=9, bump=.22, cavity=.95)
    mk("peau_b", (.036, .080, .230), .50, lo=.35, hi=2.4, edge=1.8, scale=.05, ao=9, bump=.35, cavity=.9)
    mk("pupille", (.004, .004, .010), .10, lo=.8, hi=1.2)


def lampe(k=1.0, g=(.20, .55, 1), d=(1, .72, .40), amb=(.11, .11, .13)):
    lumiere((1, .93, .82), 2.7 * k, g, 7 * k, d, 7 * k, amb)


def ecaille_(c, d, n, l, w, h, mat):
    """Une ecaille carenee, large, en relief."""
    c, d, n = np.asarray(c, float), unit(d), unit(n)
    s = np.cross(d, n)
    V, F = [], []
    for v_, q, e in ((0, .55, .2), (.30, .98, .75), (.62, .92, 1.0), (.86, .50, .85), (1.0, .02, .45)):
        for u in (-1, -.55, 0, .55, 1):
            V.append(c + d * (v_ * l) + s * (u * q * w) + n * (e * h * (1 - .75 * abs(u) ** 1.6)))
    for i in range(4):
        for j_ in range(4):
            a = i * 5 + j_
            F.append((a, a + 1, a + 6, a + 5))
    o = mesh("ecaille", np.array(V), F, M[mat], True)
    apply_mod(o, "SOLIDIFY", thickness=1.6, offset=0.0)
    return o


def p():
    """Sang de dragon : l'oeil bleu, serti d'ecailles rouille."""
    depart()
    o = []
    G = H.blob((0, 6, 0), (27, 16, 21), "feu_b", sub=5)
    pu = H.blob((0, -9.0, 0), (3.9, 3.0, 16.5), "pupille", sub=4)
    g = np.random.default_rng(6)
    T_ = []
    for rg, (rx, rz, n, l, w) in enumerate(((24, 14.5, 17, 19, 6.4), (33, 25, 19, 23, 8.6), (45, 38, 21, 26, 11.0))):      # ecailles en couronne, du bord vers l'oeil
        for i in range(n):
            a = 2 * PI * (i + .5 * (rg % 2)) / n
            c = A3(math.cos(a) * (rx + 17), -9 + 5.5 * rg, math.sin(a) * (rz + 17) - 1)
            d = A3(-math.cos(a) * .9, -.30, -math.sin(a))
            haut = math.sin(a)
            m_ = "ecaille_n" if rg == 0 else ("ecaille_r", "ecaille_r", "ecaille_s", "ecaille_n")[g.integers(4)] if haut > -.2 else ("ecaille_s", "ecaille_r")[g.integers(2)]
            T_.append(ecaille_(c, d, (d[0] * .15, -1, d[2] * .15), l * g.uniform(.92, 1.08), w, 5.0, m_))
    for s_, z0, k in ((1, 12.5, 1.0), (-1, -13.0, .8)):                               # paupieres
        a = np.linspace(-1, 1, 25)
        T_.append(tu(np.stack([a * 31, -11 - 4 * (1 - a * a), z0 * (1 - a * a) ** .8 + (3 * a if s_ > 0 else 3 * a)], 1), 3.6 * k * (.35 + .65 * (1 - a * a)), 9, "ecaille_n"))
    for i in range(5):                                                             # arcade cornue
        b = -.75 + .38 * i
        T_.append(tu([(b * 40, -13, 23 - 5 * b * b), (b * 46, -19, 31 - 5 * b * b), (b * 54 + 4, -17, 42 - 5 * b * b)], [4.6, 3.4, .1], 7, "ecaille_n", 10))
    o = [G, pu] + T_
    pose(o, (0, 0, 0), (0, -10, 0), 1.0)
    vue(56, 32)
    lampe(1.15)
    im, ig = photo(o), photo([G, pu])
    T = Toile()
    fond(T, (.012, .005, .003), (.05, .02, .010), (.3, .1, .05), (0, 0), 1.0, .9, 4, "spirale")
    sujet(T, im, (.4, 1.2, 2.6), (2.6, 1.3, .6), 1.35, .5, 1.35)
    m = np.zeros((S, S), np.float32)
    q = math.radians(-10)
    x, y = X * math.cos(q) - Y * math.sin(q), X * math.sin(q) + Y * math.cos(q)
    e = np.abs(x / .53) ** 2 + np.abs(y / (.245 * np.sqrt(np.clip(1 - (x / .56) ** 2, .02, 1)) + .01)) ** 2
    m = sstep(1.05, .80, e)
    r = np.hypot(x / 1.15, y)
    f = np.clip(.5 + bruit(np.arctan2(y, x) * 5, r * 2.4, 3, 4) * 1.4, 0, 1)
    iris = np.clip(1.02 - r / .46 + .40 * (f - .5), 0, 1)
    T.couvre(rampe(iris.astype(np.float32), BLEU), m)
    pf = sstep(1.05, .85, (np.abs(x) / .060) ** 1.6 + (np.abs(y) / .215) ** 1.8)
    T.couvre(np.array((.002, .004, .014)), pf * m)
    T.ajoute(flou((m * (1 - pf)).astype(np.float32), 16) * .55, (.10, .50, 1.5))
    halo(T, (-.13, .105), .055, (3, 3, 3), 1.6, 2.2)
    halo(T, (.15, -.09), .030, (2, 2.6, 3), .9, 2.0)
    etincelles(T, 26, (0, 0), 1.1, BLEU, 5, None, .5, .0055, .05, 2.0, .5)
    fini(T, "p69_P")


def a0():
    """Double morsure : les griffes de bronze passent, et repassent."""
    depart()
    C_.rig("Manny")
    o = C_.griffes_seules()
    k = C_.Chair([], "homme", {"hand": 1.05, "fore": 1.08}, poing=False)
    o.append(C_.peau_l(k, C_.MAIN, lambda p: p[:, 0] > 0, .40, "hand_l", lambda p: np.tile(C_.CUIRG, (len(p), 1)), .35, "main"))
    o = montre_seule(o)
    P = np.concatenate([getV(q) for q in o])
    k_ = np.asarray(C_.A3(*C_.j("hand", 1))) if hasattr(C_, "j") else P.mean(0)
    w = np.asarray(C_.A3(*C_.j("middle_03", 1)))
    ax = unit(w - k_)
    ix = np.asarray(C_.A3(*C_.j("index_01", 1))) - np.asarray(C_.A3(*C_.j("pinky_01", 1)))
    ix = unit(ix - ax * (ix @ ax))
    nn = np.cross(ax, ix)
    for q in o:                                                                    # doigts vers +X, dos de la main vers nous
        V = getV(q) - k_
        setV(q, np.stack([V @ ax, V @ nn, V @ ix], 1))
    if np.mean([getV(q)[:, 1].mean() for q in o]) > 0:
        for q in o:
            setV(q, getV(q) * (1, -1, -1))
    P = np.concatenate([getV(q) for q in o])
    autour(o, (float(np.percentile(P[:, 0], 80)), 0, float(P[:, 2].mean())), (0, 0, 0), 2.35)
    autour(o, (0, 0, 0), (0, 40, 0), 1.0, (-7, 0, 9))
    vue(56, 32)
    lampe(1.3)
    im = photo(o)
    T = Toile()
    fond(T, (.010, .007, .018), (.044, .032, .078), (.60, .30, .16), (.1, -.2), 1.2, .9, 5, (-42,))
    for rg, (dx, dy, pal, k1) in enumerate(((.26, .20, OCRE, .60), (0, 0, BLEU, 1.0))):         # deux passages de quatre griffes
        L = []
        for i in range(4):
            q = (i - 1.5) * .25
            c = np.array((q * .74 + dx, q * .74 + dy))
            L.append(([c + (-.78, .74), c + (-.30, .22), c + (.16, -.26), c + (.62, -.86)], [.004, .060 * k1, .075 * k1, .004]))
        feu(T, L, pal, 5 + rg, .012, 1.0 if rg else .8, 3.0, .10, .6, .95)
    sujet(T, im, (.6, 1.5, 3.0), (3.0, 1.7, .7), 1.55, .95, 1.35)
    etincelles(T, 50, (.25, -.35), 1.1, BLEU, 6, -48, .5, .0065, .10, 2.3, .1)
    fini(T, "p69_0")


def a1():
    """Fournaise bleue : une flamme bleue qui tourne sur elle-meme dans une couronne d'ecailles."""
    depart()
    o = []
    for i in range(18):
        a = 2 * PI * i / 18
        c = A3(math.cos(a) * 36, math.sin(a) * 36, 0)
        d = unit(A3(math.cos(a) * .55, math.sin(a) * .55, 1.0))
        o.append(ecaille_(c, d, (math.cos(a), math.sin(a), -.45), 20 + 5 * (i % 2), 7.6, 3.4, ("ecaille_r", "ecaille_n", "ecaille_s")[i % 3]))
    t = np.linspace(0, 2 * PI, 60)
    o.append(tu(np.stack([np.cos(t) * 35, np.sin(t) * 35, 0 * t], 1), 3.6, 10, "or_"))
    pose(o, (0, 0, -40), (0, 0, 0), 1.0)
    vue(56, 30, 20, 0)
    lampe(1.2, (.20, .60, 1), (.30, .65, 1))
    point((0, 0, -20), (.10, .45, 1), 120, 12)
    av = [q for q in o if getV(q)[:, 1].mean() < -6]
    ar = [q for q in o if q not in av]
    iA, iR = photo(ar), photo(av)
    T = Toile()
    fond(T, (.014, .005, .004), (.066, .020, .014), (.12, .16, .50), (0, -.1), 1.2, .9, 4, "spirale", 1.5)
    halo(T, (0, -.05), .85, (.05, .32, 1.15), 1.0, 2.0)
    sujet(T, iA, (.3, 1.2, 2.8), (.3, 1.2, 2.8), 1.2, .8, 1.3)
    b = -.60
    L = [([(0, b), (.24, -.10), (-.16, .42), (.10, .98)], [.30, .32, .19, .004]), ([(-.24, b), (-.52, -.12), (-.34, .22), (-.50, .62)], [.18, .17, .10, .004]), ([(.26, b), (.54, -.14), (.42, .24), (.62, .56)], [.18, .17, .10, .004]),
         ([(-.44, b + .06), (-.72, -.22), (-.68, .06), (-.82, .30)], [.10, .10, .06, .004]), ([(.46, b + .06), (.74, -.26), (.74, .02), (.88, .24)], [.10, .10, .06, .004])]
    feu(T, L, BLEU, 6, .085, 1.0, 2.2, .58, .8, 1.0)
    feu(T, [([(0, b + .02), (.12, -.20), (-.07, .12), (.04, .46)], [.17, .18, .10, .004])], [(q, tuple(np.asarray(c) * 1.3 + .10)) for q, c in BLEU], 9, .05, 1.1, 2.6, .30, .5, .9)
    sujet(T, iR, (.4, 1.4, 3.0), (.4, 1.4, 3.0), 1.45, .7, 1.35)
    halo(T, (0, -.52), .46, (.20, .75, 1.9), .7, 1.7)
    etincelles(T, 54, (0, -.3), 1.35, BLEU, 5, 90, .55, .0065, .06, 2.4, .1)
    fini(T, "p69_1")


def a2():
    """Souffle : la gueule de profil, et une seule ligne de feu bleu."""
    depart()
    v, T0 = C_.tete_lezard()
    o = montre_seule(list(T0))
    e0 = np.asarray(C_.E0, float)
    autour(o, tuple(e0 + (0, 3, 3)), (0, 0, 74), 1.95)
    autour(o, (0, 0, 0), (0, 6, 0), 1.0, (-21, 0, 9))
    n = silhouette([([(-36, 0, 4), (-46, 0, -22), (-58, 0, -62)], [15.0, 17.0, 22.0])], "ecaille_r", 2.0, .9, 12000, ((-90, -26, -80), (0, 26, 30)))
    g = np.random.default_rng(4)
    K = [n]
    for i in range(7):                                                             # ecailles du cou
        for j_ in range(5):
            t = i / 6
            c = A3(-32 - 22 * t, 0, 2 - 58 * t) + A3((j_ - 2) * (6.2 + 1.2 * t), -(15.5 + 5 * t) + 1.5 * abs(j_ - 2) ** 1.5, (j_ - 2) * -2.0 + (3 if i % 2 else 0))
            K.append(ecaille_(c, (-.35, -.1, -1), ((j_ - 2) * .28, -1, .1), 13, 6.4, 3.2, ("ecaille_r", "ecaille_r", "ecaille_n", "ecaille_s")[g.integers(4)]))
    vue(56, 30)
    lampe(1.25, (1, .70, .40), (.25, .60, 1))
    point((26, -12, -2), (.12, .50, 1), 70, 5)
    im = photo(o + K)
    T = Toile()
    fond(T, (.020, .012, .006), (.105, .064, .030), (.62, .40, .17), (.2, .1), 1.2, .95, 7, (-6,))
    q = proj([(9, -4, -4.5)])[0]
    d = u_(-9)
    nn = np.array((-d[1], d[0]))
    L = [([q - d * .05, q + d * .30 + nn * .01, q + d * .75, q + d * 1.6], [.030, .125, .190, .27])]
    for i in range(8):
        s = -1 if i % 2 else 1
        a = g.uniform(.15, .75)
        L.append(([q + d * a, q + d * (a + .22) + nn * s * (.10 + .12 * a), q + d * (a + .42) + nn * s * (.20 + .16 * a), q + d * (a + .62) + nn * s * (.24 + .24 * a)], [.05, .07, .045, .004]))
    feu(T, L, BLEU, 6, .045, 1.05, 2.8, .16, .9, 1.0)
    sujet(T, im, (2.6, 1.6, .8), (.5, 1.6, 3.0), 1.40, .95, 1.35)
    feu(T, [([q - d * .02, q + d * .16, q + d * .42], [.022, .060, .010])], BLEU, 9, .02, 1.2, 3.0, .10, .5, .95)
    halo(T, q + d * .12, .26, (.35, 1.1, 2.4), .9, 1.7)
    etincelles(T, 50, tuple(q + d * .2), 1.2, BLEU, 6, -9, .35, .0065, .10, 2.4, .1)
    fini(T, "p69_2")


def aile(s):
    """Aile de dragon tendue : bras, quatre doigts, membrane festonnee."""
    A = [A3(s * 5, 2, 6), A3(s * 20, 0, 27), A3(s * 33, -2, 37)]
    D = [A3(s * 62, 2, 30), A3(s * 60, 1, 4), A3(s * 47, 1, -16), A3(s * 28, 1, -26)]
    o = [tu(A, [4.8, 3.6, 2.6], 9, "ecaille_r", 24), tu([A[2], A[2] + (s * 3, -1, 6), A[2] + (s * 9, -2, 10)], [2.2, 1.6, .1], 7, "ecaille_n", 10)]
    Q = []
    for i, d in enumerate(D):
        m = (A[2] + d) / 2 + A3(s * 3, -1.5, 5 - 1.5 * i)
        P = I.spline(np.array([A[2], m, d]), 16)
        Q.append(P)
        o.append(tu(P, [2.2, 1.7, 1.2, .15], 7, "ecaille_n"))
    Q.append(I.spline(np.array([A[2], (A[1] + A[2]) / 2 + (0, 0, -2), A[1], (A[0] + A[1]) / 2, A[0] + (0, 0, -14)]), 16))
    V, F = [], []
    n, m = 16, 9
    for k in range(4):
        i0 = len(V)
        for i in range(n):
            for j_ in range(m):
                t = j_ / (m - 1)
                w = i / (n - 1)
                a, b = Q[k][i], Q[k + 1][i]
                c = a * (1 - t) + b * t
                c = c + (A[2] - c) * (.24 * math.sin(PI * t) * w ** 2) + A3(0, 3.0 * math.sin(PI * t) * w, 0)
                V.append(c)
        F += [(i0 + i * m + j_, i0 + i * m + j_ + 1, i0 + (i + 1) * m + j_ + 1, i0 + (i + 1) * m + j_) for i in range(n - 1) for j_ in range(m - 1)]
    q = mesh("membrane", np.array(V), F, M["peau_b"], True)
    apply_mod(q, "SOLIDIFY", thickness=.7, offset=0.0)
    return o + [q]


def a3():
    """Envol : le dragon s'ouvre au-dessus des dunes, devant le soleil."""
    depart()
    o = aile(1) + aile(-1)
    c = silhouette([([(0, -2, 10), (0, -3, -2), (0, 0, -14)], [7.6, 9.0, 6.4]), ([(0, -3, 12), (2, -7, 24), (0, -13, 32)], [5.6, 4.4, 3.9]), ([(0, -14, 33), (-1, -21, 31), (-2, -27, 28)], [4.9, 3.6, 2.0]),
                    ([(0, 0, -14), (5, 2, -30), (-3, 3, -44), (-16, 2, -52), (-26, 1, -47)], [6.0, 4.0, 2.6, 1.6, .5]),
                    ([(5, -3, -10), (11, -8, -18), (9, -6, -28)], [4.4, 3.2, 1.8]), ([(-5, -3, -10), (-11, -8, -18), (-9, -6, -28)], [4.4, 3.2, 1.8])], "ecaille_r", 2.0, .6, 30000, ((-34, -34, -60), (34, 20, 50)))
    o.append(c)
    for s in (1, -1):
        o.append(tu([(s * 2.6, -13, 36), (s * 6, -9, 42), (s * 8, -5, 50)], [1.9, 1.3, .1], 7, "ecaille_n", 12))
    for i in range(7):                                                             # braise du ventre
        o.append(H.blob((0, -11.4 + .10 * i * i, 8 - 3.6 * i), (3.4 - .22 * i, 1.6, 1.1), "feu_b", sub=2))
    pose(o, (0, 0, 2), (-8, 0, 0), .88)
    vue(56, 32)
    lampe(1.2, (.30, .60, 1), (1, .74, .40))
    im = photo(o)
    T = Toile()
    fond(T, (.050, .022, .008), (.26, .120, .042), (1.25, .74, .26), (0, .12), 1.35, .95, 5, "rayons")
    k = (0, .14)
    r = np.hypot(X - k[0], Y - k[1])
    T.couvre(pinceau(rampe(np.clip(.92 - .22 * (r / .56) ** 2 + .12 * bruit(X * 4, Y * 4, 4, 3), 0, 1).astype(np.float32), OCRE), 4, 6), sstep(.585, .57, r))
    rayons(T, k, (1.8, 1.1, .4), 1.0, 4, 5, 1.4)
    sujet(T, im, (.4, 1.3, 2.8), (2.6, 1.5, .6), 1.20, .95, 1.4)
    halo(T, proj([(0, -11, 0)])[0], .24, (.15, .60, 1.7), .8, 1.7)

    m = sstep(-.42, -.95, Y + .10 * bruit(X * 2.4, Y * 2.4, 3, 6))
    fumee(T, m, (.085, .036, .014), (1.05, .62, .28), 6, 2.3, (0, 1), .9, 1.1)
    feu(T, [([(x, -1.06), (x + .05, -.86), (x - .04, -.66), (x + .03, y)], [.07, .08, .045, .004]) for x, y in ((-.66, -.42), (-.36, -.34), (.34, -.36), (.64, -.44))], BLEU, 6, .06, .9, 2.4, .5, .6, .85)
    etincelles(T, 44, (0, -.6), 1.4, BLEU, 6, 90, .7, .006, .06, 2.2, .1)
    fini(T, "p69_3")


if __name__ == "__main__":
    lancer(dict(zip("P0123", (p, a0, a1, a2, a3))), 69, "sorts_p69")
