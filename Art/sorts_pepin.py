"""Les cinq icones de sorts de Pepin (256 x 256), dans la peinture de icones.py.

P Doigts agiles   0 Elastique   1 Catapulte   2 Bille explosive   3 Grosse bille
Lancer : pool.ps1 -Max 1 -Timeout 900 'sorts_pepin:P 0 1 2 3'   puis   'sorts_pepin:planche'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import h_pepin as C_
from sorts_lot30 import *
from sorts_lot30 import TAU_, H, M, PI, S, X, Y

BLEU = (.12, .45, 1.0)
R_ = [(0, (.002, .008, .040)), (.25, (.010, .070, .38)), (.55, (.10, .46, 1.35)), (.82, (.80, 1.45, 2.3)), (1, (2.2, 2.6, 3.0))]
ROUGE_ = rampe_((1.0, .13, .05))
FEU_ = [(0, (.030, .006, .002)), (.25, (.38, .055, .008)), (.55, (1.30, .36, .040)), (.82, (2.3, 1.20, .28)), (1, (3.0, 2.5, 1.5))]


def matieres_():
    socle(BLEU)
    C_.matieres_()
    mk("noir", (.022, .018, .022), .25, 0.0, lo=.6, hi=2.2, edge=1.2, scale=.1, ao=3, bump=.03, cavity=.6, genre=None)
    mk("patte", (.060, .044, .050), .55, 0.0, lo=.5, hi=2.0, edge=1.8, scale=.10, ao=6, bump=.14, cavity=.9, genre=None)
    mk("coussin", (.170, .095, .098), .48, 0.0, lo=.6, hi=1.7, edge=1.4, scale=.12, ao=5, bump=.10, cavity=.9, genre=None)
    mk("croc", (.660, .580, .450), .35, 0.0, lo=.7, hi=1.3, edge=1.4, scale=.12, ao=4, bump=.05, cavity=.8, genre=None)
    mk("cuirb", (.150, .066, .036), .5, 0.0, lo=.6, hi=1.7, edge=1.6, scale=.1, ao=4, bump=.08, cavity=.9, genre=None)
    mk("drap", (.022, .070, .240), .75, 0.0, lo=.5, hi=1.7, edge=1.5, scale=.07, ao=8, bump=.12, cavity=.9, genre=None)
    C_.braise_("iris", (.030, .260, 1.0))
    C_.braise_("orange_v", (1.0, .34, .03))
    gemme("verre", (.006, .030, .16), (.06, .34, 1.0), (.60, .85, 1.0), 1.3)
    gemme("blanc_v", (.30, .36, .46), (.80, .88, 1.0), (1.0, 1.0, 1.0), 1.0)
    gemme("bleu_v", (.004, .018, .15), (.04, .26, 1.0), (.55, .82, 1.0), 1.5)
    verre("paroi", (.84, .93, 1.0), 1.0)


def fond_(T, c=(0, 0), k=1.0, seed=3, genre="spirale"):
    fond(T, (.004, .008, .020), (.016, .034, .078), (.06, .20, .50), c, k, .85, seed, genre)


def lum(k=2.6):
    lumiere((1, .92, .80), k, (.20, .50, 1), 8, (1, .70, .45), 7, (.085, .10, .14))


def oeil_de_chat(c, r, tors=1.1, mats_=("bleu_v", "orange_v", "blanc_v"), incl=(20, 0, 25)):
    """Une bille d'ecole : trois petales de verre tordus dans une boule transparente. Rend (coeur, paroi)."""
    L = []
    mats_ = (mats_ * 2)[:6]
    for i, m_ in enumerate(mats_):
        u, w = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(.02, 1, 10))
        b = i * TAU_ / 6 + u * tors
        R = r * .86 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) * w
        G = np.stack([np.cos(b) * R, np.sin(b) * R, u * r * .90], 2)
        L.append(C_.coque(G, m_, None, (0, 0, 0), r * .045, .1, .1, .1, 0, 30, 12, False, (0, 0, 0, 0), True, angle=40))
    q = [H.blob((0, 0, 0), (r, r, r), "paroi", sub=5)]
    pose(L + q, (0, 0, 0), incl, 1.0)
    pose(L + q, tuple(c), (0, 0, 0), 1.0)
    return L, q


def p():
    """Doigts agiles : la petite main de raton attrape une bille du bout des griffes ; les cercles de visee s'elargissent."""
    matieres_()
    g = np.random.default_rng(3)
    o = [C_.tailler(H.blob((2, 0, -13), (15.5, 8.5, 17.5), "patte", sub=5), 2.2, .7)]
    o += [H.blob((x, -7.2, z), (a, 3.4, b), "coussin", sub=3) for x, z, a, b in ((-6, -2, 5.0, 4.2), (3.5, 0, 5.0, 4.4), (12, -5, 4.4, 4.2), (-6.5, -16, 6.2, 6.0), (8, -18, 6.5, 6.4))]
    doigts = [([(-9, 0, -14), (-23, -5, -6), (-27, -10, 10), (-19, -15, 23)], (6.0, 5.2, 4.6, 3.4)),
              ([(-7, 1, 0), (-10, 5, 18), (-9, 4, 36), (-4, -6, 50)], (5.6, 5.0, 4.4, 3.2)),
              ([(3, 1, 3), (11, 4, 19), (17, 0, 33), (13, -10, 42)], (5.6, 5.0, 4.4, 3.2)),
              ([(12, 1, -2), (25, 3, 9), (34, 0, 21), (36, -7, 33)], (5.3, 4.7, 4.1, 3.0)),
              ([(14, 1, -12), (29, 1, -9), (40, -2, -1), (45, -7, 9)], (5.0, 4.3, 3.7, 2.8))]
    for P, r in doigts:
        S_ = spline(np.array(P, float), 26)
        w = np.interp(np.linspace(0, 1, 26), [0, .33, .66, 1], r) * (1 + .13 * np.abs(np.sin(np.linspace(0, PI * 3, 26))))
        o.append(tu(S_, w, 12, "patte"))
        d = unit(S_[-1] - S_[-4])
        o.append(H.blob(tuple(S_[-2] + A3(0, -1.8, 0)), (3.2, 2.6, 3.6), "coussin", sub=3))
        o.append(C_.pointe([S_[-1] - d * 1.0, S_[-1] + d * 5 + (0, -1.2, 0), S_[-1] + d * 11 + (0, -4.0, 0)], 2.4, .1, "croc", 9, 8))
    K = []
    for rg in range(5):                                                            # manchette de poils
        for i in range(26):
            b = i * TAU_ / 26 + .12 * rg
            n = A3(math.cos(b), math.sin(b) * .75, 0)
            a = A3(3, 0, -31 - rg * 6.0) + n * (13.5 + rg * .8)
            l = g.uniform(8, 13)
            c = A3(.19, .18, .19) * g.uniform(.6, 1.3)
            K.append(([a, a + n * 2.2 + (0, 0, l * .35), a + n * 3.0 + (0, 0, l * .7), a + n * 2.4 + (0, 0, l)], 1.7 * g.uniform(.7, 1.3), c, c * 2.6, n))
    o.append(C_.poils(K))
    o.append(tu([(3, 0, -28), (4, 0, -60)], [12, 15], 16, "patte"))
    o.append(C_.bague_((4, 0, -53), [(15, 6), (22, 7), (24, 0), (25, -20), (18, -20), (15, 6)], "drap", 28, (.05, 0, 1), 24))
    ch, pa = oeil_de_chat((-8, -17, 30), 15.5, 1.2, ("bleu_v", "blanc_v", "bleu_v"))
    pose(o + ch + pa, (-2, 0, 0), (0, -6, 0), 1.0)
    vue(58, 32, 3, -6, (3, 0, 4))
    lum(2.9)
    im = photo(o + ch + pa)
    T = Toile()
    fond_(T, (-.1, .4), 1.5, 4)
    e = proj([(-10 + 30 * math.sin(math.radians(-6)), -17, 30)])[0]
    e = np.array((-.17, .47))
    for i, R in enumerate((.42, .66, .94)):                                          # la portee grandit
        for q in range(0, 360, 30):
            arc(T, tuple(e), R, q + 6 * i, q + 6 * i + 20, .030 + .012 * i, R_, 1.0, 0, i, .95 - .18 * i, 1.4, .8)
    halo(T, e, .55, (.18, .55, 1.4), .8, 1.7)
    sujet(T, im, (.5, 1.2, 2.8), (2.6, 1.7, 1.0), 1.35, .9, 1.3)
    halo(T, e, .26, (.25, .70, 1.8), .55, 1.8)
    etincelles(T, 34, tuple(e), .9, R_, 5, None, .5, .006, .06, 2.3, .3)
    fini(T, "p50_P")


def a0():
    """Elastique : le caoutchouc rouge tendu a craquer vers nous, la bille dans le godet, trois tirs deja partis."""
    matieres_()
    L = []
    for q in C_.grande_fronde():
        P = getV(q)
        m_ = q.data.materials[0].name if q.data.materials else ""
        c, e = (P.min(0) + P.max(0)) / 2, P.max(0) - P.min(0)
        if ("gomme" in m_ and e[2] > 25) or (abs(c[1]) < 9 and 51 < c[2] < 72):
            bpy_ = C_.H.bpy if hasattr(C_.H, "bpy") else None
            q.hide_render = True
            continue
        L.append(q)
    pose(L, (0, 0, -72), (0, 0, 90), 1.0)
    b = A3(3, -58, -13)
    o = []
    for s in (1, -1):
        for k in (1, -1):
            a = A3(s * 21.5, k * 1.6, 32.5)
            f = b + A3(s * 8.5, 3, k * 2.0)
            o.append(tu([a + (s * 1.2, 3, 1.5), a, a * .66 + f * .34 + (0, 0, -.8), a * .33 + f * .67 + (0, 0, -.6), f], [1.9, 1.9, 1.35, 1.25, 1.9], 8, "gomme", 30))
        o.append(H.blob(tuple(b + (s * 9.0, 2, 0)), (2.2, 2.0, 4.2), "laiton_a", sub=3))
    G = C_.grille(lambda u, v: ((u * 2 - 1) * 9.4, -4.5 * np.cos((u * 2 - 1) * 1.35), (v * 2 - 1) * 6.0 * (1 - .3 * np.abs(u * 2 - 1) ** 2)), 9, 21)
    o.append(pose([C_.coque(G, "cuir_f", "laiton_a", (0, 40, 0), .9, .6, .2, .1, 0, 20, 8, False, (1, 1, 1, 1), True, angle=30)], tuple(b), (0, 0, 0), 1.0)[0])
    o.append(H.blob(tuple(b + (0, 3.5, 4.5)), (8.2, 8.2, 8.2), "bleu_v", sub=5))
    pose(L + o, (0, 0, 0), (0, -9, 0), 1.0)
    vue(54, 32, 15, 6, (0, 0, -1))
    lumiere((1, .90, .78), 2.9, (1, .25, .12), 9, (.35, .55, 1), 6, (.13, .08, .08))
    im = photo(L + o)
    T = Toile()
    fond(T, (.020, .006, .008), (.080, .018, .016), (.62, .10, .035), (0, .25), 1.5, .9, 5, "rayons")
    rayons(T, (0, .30), (1.6, .30, .10), 1.0, 4, 6, 1.3)
    for i, (x, y) in enumerate(((-.62, .90), (.04, 1.0), (.66, .88))):               # trois billes parties, trainees bleues
        d = np.array((x, y))
        a = np.array((.02, .22)) + d * .22
        k_, t_, _ = trait([a, a + (d - a) * .5, d * .86], [.004, .040, .062], 22)
        T.couvre(np.asarray(I.rampe(np.clip(k_, 0, 1) * (.35 + .65 * t_), R_)), sstep(0, .25, k_) * (.25 + .75 * t_))
        halo(T, d * .86, .13, (.9, 1.6, 2.6), 1.3, 1.6)
    sujet(T, im, (3.0, .75, .40), (.7, 1.3, 2.8), 1.3, .9, 1.3)
    e = proj([tuple(b + (-3, 3.5, 4.5))])[0]
    halo(T, e, .30, (.25, .75, 1.9), .75, 1.7)
    for s in (1, -1):                                                              # vibration des elastiques
        for i in range(3):
            k_, _, _ = trait([(s * (.40 + .06 * i), .52 - .10 * i), (s * (.36 + .06 * i), .18 - .08 * i), (s * (.28 + .05 * i), -.10 - .06 * i)], [.003, .013, .003], 20)
            T.ajoute(np.clip(k_, 0, 1) * (1.0 - .22 * i), (2.4, .70, .35))
    etincelles(T, 40, (0, .30), 1.0, ROUGE_, 6, 90, .7, .006, .08, 2.3, .15)
    fini(T, "p50_0")


def a1():
    """Catapulte : Pepin s'est mis dans le godet ; il file, lunettes au front, poussiere d'or derriere lui."""
    matieres_()
    v, o = C_.tete_raton()
    e0 = np.asarray(C_.E0, float)
    g = np.random.default_rng(4)
    o = list(o)
    for q in (0, 1):                                                                 # col du blouson qui claque
        th = np.linspace(.35, TAU_ - .35, 40)
        G = np.stack([np.stack([np.sin(th) * R, 5.0 - np.cos(th) * R * .86, np.full(40, z) + 1.3 * np.sin(th * 5 + z)], 1) for R, z in ((13.5, -20 + 0), (12.6, -14), (14.6, -7.5))]) if q == 0 else None
        if G is not None:
            o.append(C_.coque(G + e0, "drap", "laiton_a", tuple(e0 + (0, 5, -12)), 1.0, .5, .3, .2, 0, 44, 10, False, (0, 0, 1, 0), True, angle=30))
    K = []
    for rg in range(4):
        for i in range(44):
            b = i * TAU_ / 44 + rg * .1
            n = A3(math.sin(b), -math.cos(b) * .9, 0)
            a = e0 + A3(0, 3.5, -7.5 - 2.1 * rg) + n * (8.4 + rg * .75)
            l = g.uniform(3.4, 5.6)
            c = A3(.085, .075, .085) * g.uniform(.6, 1.4)
            K.append(([a, a + n * 1.3 + (0, 0, -l * .3), a + n * 1.7 + (0, 0, -l * .7), a + n * 1.2 + (0, 0, -l)], .72 * g.uniform(.7, 1.3), c, c * 1.75, n))
    o.append(C_.poils(K))
    pose(o, tuple(-e0 + (0, 0, 2.5)), (0, 0, 0), 1.0)
    pose(o, (0, 0, 0), (-8, 0, 26), 1.0)
    pose(o, (0, 0, 0), (0, -28, 0), 2.35)
    pose(o, (9, 0, 5), (0, 0, 0), 1.0)
    vue(56, 32, 0, 0)
    lumiere((1, .90, .74), 3.0, (.25, .55, 1), 8, (1, .70, .28), 10, (.12, .10, .09))
    im = photo(o)
    T = Toile()
    d = rot2(52)
    n_ = np.array((-d[1], d[0]))
    fond(T, (.030, .016, .004), (.110, .060, .014), (.80, .42, .08), (.2, .3), 1.35, .95, 6, (52,))
    r = np.random.default_rng(8)
    for i in range(26):                                                            # vent
        a = n_ * r.uniform(-1.2, 1.2) + d * r.uniform(-1.2, .5)
        k_, t_, _ = trait([a, a + d * r.uniform(.35, .9)], [.003, .006 + .012 * r.random()], 2)
        T.ajoute(np.clip(k_, 0, 1) * (.3 + .7 * t_) * r.uniform(.25, .9), (2.2, 1.4, .55))
    m = np.zeros((S, S), np.float32)
    for i in range(16):                                                            # nuage de poussiere
        c = -d * r.uniform(.30, 1.25) + n_ * r.uniform(-.38, .38)
        m = np.maximum(m, np.exp(-(np.hypot(X - c[0], Y - c[1]) / r.uniform(.16, .36)) ** 2.4))
    fumee(T, m, (.34, .175, .050), (1.10, .68, .27), 4, 1.5, op=1.0, contraste=.7)
    sujet(T, im, (.6, 1.3, 2.7), (3.0, 1.8, .7), 1.35, .9, 1.3)
    m2 = np.zeros((S, S), np.float32)
    for i in range(18):
        c = -d * r.uniform(.60, 1.20) + n_ * r.uniform(-.70, .55)
        m2 = np.maximum(m2, np.exp(-(np.hypot(X - c[0], Y - c[1]) / r.uniform(.14, .30)) ** 2.4))
    fumee(T, m2, (.42, .22, .065), (1.35, .86, .36), 9, 1.6, op=1.0, contraste=.7)
    etincelles(T, 40, tuple(-d * .5), 1.1, FEU_, 7, 52, .35, .006, .12, 2.1, .1)
    fini(T, "p50_1")


def a2():
    """Bille explosive : collee a une plaque d'armure, elle gonfle, se fend et saute."""
    matieres_()
    lave("croute", (.030, .040, .085), (1.0, .42, .06), .052, .075, 7.0, .35, .0, 3.0)
    g = np.random.default_rng(6)
    o = [H.blob((0, -10, 2), (30, 30, 30), "croute", sub=5)]
    for i in range(16):                                                            # bouts de verre arraches
        b = i * TAU_ / 16 + g.uniform(-.15, .15)
        d = unit(A3(math.cos(b), g.uniform(-.9, .1), math.sin(b)))
        l = g.uniform(6, 15)
        o.append(C_.cristal_(A3(0, -10, 2) + d * g.uniform(34, 42), unit(d + g.normal(size=3) * .5), l, l * .28, ("bleu_v", "bille_n")[i % 2], 5, i))
    pl = []
    for i, (r0, r1, a0_, a1_) in enumerate(((0, 62, 8, 118), (0, 60, 124, 236), (0, 62, 242, 362))):      # la plaque eclate en trois
        a = np.radians(np.linspace(a0_, a1_, 12))
        P = [(0, 0)] + [(math.cos(q) * r1 * (.90 + .1 * math.sin(q * 9)), math.sin(q) * r1 * (.90 + .1 * math.sin(q * 9))) for q in a]
        q = relief(P, 3.2, "tranchant", .8, 1.0)
        m_ = math.radians((a0_ + a1_) / 2)
        pose([q], (math.cos(m_) * 6, 26, math.sin(m_) * 6 + 2), (math.degrees(.22 * math.sin(m_)), 0, math.degrees(-.22 * math.cos(m_))), 1.0)
        pl.append(q)
        for k in (.2, .5, .8):
            q_ = math.radians(a0_ + (a1_ - a0_) * k)
            pl.append(H.blob((math.cos(q_) * 50, 21, math.sin(q_) * 50 + 2), (2.8, 2.4, 2.8), "laiton_a", sub=3))
    vue(56, 32, 4, -8, (0, 0, 2))
    lumiere((1, .86, .62), 2.6, (1, .42, .10), 9, (1, .60, .20), 9, (.13, .085, .06))
    point((0, -52, 10), (1, .50, .12), 9, 6)
    im0 = photo(pl)
    im = photo(o)
    T = Toile()
    fond(T, (.024, .010, .004), (.085, .030, .010), (.85, .26, .040), (0, 0), 1.6, .9, 9, "rayons")
    rayons(T, (0, 0), (1.9, .70, .16), 1.3, 4, 7, 1.4)
    sujet(T, im0, (2.8, 1.0, .3), (2.8, 1.3, .4), .9, .7, 1.2)
    halo(T, (0, .03), .85, (1.6, .52, .10), .9, 1.8)
    r = np.random.default_rng(3)
    L = []
    for i in range(18):
        b = i * 20 + r.uniform(-7, 7)
        l = (.98 if i % 2 == 0 else .70) * r.uniform(.88, 1.1)
        L.append(([rot2(b) * .34, rot2(b + 5) * (l * .62), rot2(b + r.uniform(-7, 7)) * l], [.15, .085, .004]))
    feu(T, L, FEU_, 5, .05, 1.0, 2.4, .5, .7, .95)
    sujet(T, im, (3.2, 1.5, .5), (3.0, 1.2, .3), 1.25, .4, 1.4)
    halo(T, (.0, .03), .42, (1.8, .75, .16), .45, 2.0)
    etincelles(T, 70, (0, 0), 1.2, FEU_, 8, None, .5, .007, .08, 2.7, .45)
    fini(T, "p50_2")


def a3():
    """Grosse bille : une bille d'ecole haute comme une maison roule sur le pave et envoie tout le monde ailleurs."""
    matieres_()
    roche("pave", (.115, .125, .150))
    ch, pa = oeil_de_chat((-13, 0, 10), 41, .95, ("bleu_v", "orange_v", "bleu_v", "blanc_v"), (38, 18, 20))
    o = sol(5, "pave", R=(16, 36, 60, 88), N=(6, 10, 14, 18), h=13, leve=26, creux=6)
    pose(o, (-10, 0, -36), (0, 0, 0), .92)
    k = cailloux(20, (34, -8, -10), 44, 4.2, 6, "pave", ouv=150, d0=38, r0=.25)
    vue(56, 32, 13, 6, (0, 0, 0))
    lumiere((1, .96, .90), 3.0, (.35, .70, 1), 9, (.55, .85, 1), 9, (.11, .14, .19))
    im1 = photo(o)
    im = photo(ch + pa)
    im2 = photo(k)
    T = Toile()
    fond(T, (.006, .022, .034), (.030, .100, .140), (.26, .80, 1.05), (.35, .15), 1.35, .95, 7, (14,))
    c = np.array((-.22, .16))
    halo(T, (.35, .10), .8, (.30, .85, 1.2), .7, 1.8)
    sujet(T, im1, (.6, 1.5, 2.6), (1.0, 2.0, 2.6), 1.3, .7, 1.3)
    for i, (R, a) in enumerate(((.86, .95), (1.02, .75), (1.19, .55))):             # onde qui pousse
        arc(T, tuple(c), R, -58 + 5 * i, 58 - 5 * i, .13, rampe_((.35, .85, 1.0)), 1.0, 0, 4 + i, a, 1.3, .85)
    sujet(T, im, (.8, 1.7, 3.0), (1.4, 2.3, 3.0), 1.45, .85, 1.25)
    d = np.hypot(X - c[0], Y - c[1])
    T.ajoute(np.exp(-((d - .735) / .030) ** 2) * 1.0 * np.clip(.35 + .65 * (Y - c[1] - (X - c[0])), 0, 1), (1.2, 2.2, 3.0))
    q, _, _ = trait([c + (-.44, .30), c + (-.30, .47), c + (-.10, .57)], [.012, .055, .010], 20)
    T.ajoute(np.clip(q, 0, 1) ** .7 * 1.5, (2.2, 2.6, 3.0))
    sujet(T, im2, (.6, 1.4, 2.6), (1.0, 2.0, 2.6), 1.2, .7, 1.3)
    etincelles(T, 46, (.40, -.10), .9, rampe_((.35, .85, 1.0)), 5, 15, .8, .006, .09, 2.3, .1)
    fini(T, "p50_3")


SORTS = dict(zip("P0123", (p, a0, a1, a2, a3)))

if __name__ == "__main__":
    lance(SORTS, 50)
