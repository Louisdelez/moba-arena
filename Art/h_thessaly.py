"""Thessaly, la Tisse-Orage : une chasseuse de foudre d'Ombare, tresses soulevees par l'electricite, paratonnerre plie dans le dos (voir CHAMPIONS_60.md, 33).

Lancer : pool.ps1 'h_thessaly:croquis33' | 'h_thessaly:champion33' | 'h_thessaly:arme33'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from lot30 import *
import h_hagen as HG_
from h_hagen import tatoue

brancher(sys.modules[__name__])
_coque = bd._coque

TEINT = (.130, .062, .040)
NOIR, PRUNE = A3(.030, .024, .032), A3(.130, .070, .210)
VIOLET = (.70, .45, 1.0)
F_ = (0, -1, 0)


# ------------------------------------------------------------------ Matieres et motifs
def matieres_():
    matieres()
    acier_("cuivre_a", (.450, .150, .062), rough=.32, lo=.42, hi=1.5)
    acier_("cuivre_c", (.560, .200, .088), rough=.28, lo=.48, hi=1.35)
    mk("vertdegris", (.085, .230, .200), .62, .3, lo=.5, hi=1.7, edge=1.4, scale=.10, ao=5, bump=.08, cavity=.9)
    mk("porcel", (.470, .420, .520), .16, .0, lo=.6, hi=1.4, edge=1.3, scale=.04, ao=5, bump=.01, cavity=.9)
    mk("caout", (.030, .030, .038), .60, .0, lo=.55, hi=2.0, edge=2.0, scale=.08, ao=5, bump=.05, cavity=.9)
    if "cuir_g" not in M:                                                               # arme ou icone seule
        mk("cuir_g", (.150, .078, .042), .52, .0, lo=.5, hi=1.8, edge=1.8, scale=.07, ao=6, bump=.1, cavity=.9)
    if "tranchant_c" not in M:
        mk("tranchant_c", (.840, .560, .400), .18, 1.0, lo=.7, hi=1.3, edge=1.4, scale=.05, ao=4, bump=.02, cavity=.8)
    braise_("arc", (.78, .62, 1.0))
    braise_("arc_v", (.24, .070, 1.0))
    for n, c in (("cuivre_a", (.62, .29, .15)), ("cuivre_c", (.80, .44, .26)), ("vertdegris", (.15, .34, .30)), ("porcel", (.6, .55, .66)), ("caout", (.06, .06, .075)), ("arc", (.85, .7, 1)), ("arc_v", (.55, .25, 1))):
        M[n].diffuse_color = (*c, 1)


def motif_foudre(res=512):
    """Zigzags brises qui se ramifient, raccord dans les deux sens."""
    x, y, aa = toile_(res)
    A = np.zeros_like(x)
    zig = lambda t, L: np.interp(t % 1, *zip(*L))
    for x0, L, w in ((.28, ((0, 0), (.16, .10), (.24, .02), (.46, .13), (.55, .03), (.80, -.09), (.87, -.01), (1, 0)), .012), (.74, ((0, .02), (.22, -.10), (.30, -.01), (.58, -.12), (.66, -.02), (.9, .08), (1, .02)), .010)):
        d = np.abs((x - x0 - zig(y, L) + .5) % 1 - .5)
        A = np.maximum(A, np.clip((w * (.6 + .4 * np.sin(y * TAU)) - d) / aa + .5, 0, 1))
        for y0, s in ((.24, 1), (.58, -1), (.80, 1)):                                 # branches
            t = (y - y0) % 1
            d = np.abs((x - x0 - zig(np.full_like(y, y0), L) - s * (t * .62 + .035 * pli(t * 60, .9)) + .5) % 1 - .5)
            A = np.maximum(A, np.clip((w * .75 * (1 - t / .26) - d) / aa + .5, 0, 1) * (t < .26))
    motif("foudre_m", A)


def tatoue_plie(q, a, b, c, nom, dessin, tour=0.0):
    """Comme h_hagen.tatoue, mais l'axe suit le coude : l'image ne s'etire plus la ou un axe droit sortirait du bras plie."""
    t = HG_.visages_.Toile(1024)
    dessin(t)
    vis = t.image("tat_" + nom)
    t.C, t.A = np.zeros_like(t.C), np.ones_like(t.A)
    M["chair_" + nom] = HG_.peau4("chair_" + nom, vis, t.image("tat_m_" + nom))
    P = getV(q)
    a, b, c = (np.asarray(x, float) for x in (a, b, c))
    d, f, l = HG_.repere(a, c)
    L = np.linalg.norm(c - a)
    s = (P - a) @ d / L
    sb = (b - a) @ d / L
    eb = (b - a) - ((b - a) @ d) * d                                                     # ecart du coude a la droite epaule-poignet
    w = np.interp(s, [0, sb * .8, sb, sb + (1 - sb) * .2, 1], [0, .80, .93, .80, 0])
    X = P - a - (s * L)[:, None] * d - w[:, None] * eb
    th = (np.arctan2(X @ l, X @ f) - tour + PI) % TAU - PI
    W = np.stack([th / PI * 9, 12.5 - 26 * s, sstep(PI, PI - .25, np.abs(th)) * (s > -.02) * (s < 1.02)], 1)
    at = q.data.attributes.new("vis", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", W.astype(np.float32).ravel())
    q.data.materials.clear()
    q.data.materials.append(M["chair_" + nom])
    return q


def foudre(seed, x0=0.0, s=1):
    """Tatouage : une figure de Lichtenberg, de l'epaule au poignet."""
    def dessin(t):
        g = np.random.default_rng(seed)
        blanc, halo = (.880, .860, .960), (.200, .090, .420)
        L = []

        def branche(p, a, l, w, n):
            P = [np.array(p, float)]
            for i in range(max(3, int(l / 1.15))):
                b = a + g.uniform(.25, .75) * (1 if i % 2 else -1)
                P.append(P[-1] + np.array((math.sin(b), -math.cos(b))) * g.uniform(.8, 1.5))
                if n and g.random() < (.72 if n > 1 else .45):
                    branche(P[-1], a + g.choice((-1, 1)) * g.uniform(.55, 1.05), l * g.uniform(.24, .44), w * .62, n - 1)
            L.append((np.array(P), w))
        branche((x0, 13.0), .04 * s, 26, .30, 2)
        branche((x0 + 5.5 * s, 11.5), -.15 * s, 14, .19, 1)
        branche((x0 - 5.0 * s, 9.0), .10 * s, 11, .16, 1)
        for c, k_, al in ((halo, 1.9, .55), (blanc, 1.0, 1.0)):
            for P, w in L:
                for i in range(len(P) - 1):
                    f = lambda j_: max(.040, w * (1 - .78 * j_ / (len(P) - 1))) * k_
                    t.trace([tuple(P[i]), tuple(P[i + 1])], [f(i), f(i + 1)], c, al, False)
    return dessin


# ------------------------------------------------------------------ Petites pieces
def eclair_(P, r, mat="arc", seed=0, amp=.16, n=9, seg=4, branches=2, fin=.12):
    """Arc electrique : ligne brisee effilee, deux ou trois branches courtes."""
    g = np.random.default_rng(seed)
    P = spline(np.asarray(P, float), n) if len(P) > 2 else np.linspace(np.asarray(P[0], float), np.asarray(P[-1], float), n)
    l = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    Q = P + g.normal(0, 1, P.shape) * amp * l / n * 2.2 * np.sin(np.linspace(.0, 1, n) * PI)[:, None] ** .5
    L = [net(tube(Q, r * np.interp(np.linspace(0, 1, n), [0, .35, 1], [.7, 1, fin]), seg, M[mat]), 0)]
    for i in g.choice(np.arange(2, n - 1), min(branches, n - 3), replace=False):
        d = unit(unit(Q[i + 1] - Q[i]) + g.normal(0, .8, 3))
        e = l * g.uniform(.12, .22)
        m = unit(g.normal(0, 1, 3)) * e * .22
        L.append(net(tube([Q[i], Q[i] + d * e * .5 + m, Q[i] + d * e], [r * .6, r * .42, r * .05], seg, M[mat]), 0))
    return L


def isolateur(c, d, r, n=3, h=2.2, mat="porcel", seg=16):
    """Pile de cloches de porcelaine, comme sur une ligne electrique."""
    c, d = np.asarray(c, float), unit(d)
    L = []
    for i in range(n):
        q = 1 - .10 * i
        L.append(bague_(c + d * (i - (n - 1) / 2) * h, [(r * .40, -.42 * h), (r * .94 * q, -.40 * h), (r * q, -.18 * h), (r * .80 * q, .10 * h), (r * .46, .34 * h), (r * .40, .50 * h), (r * .30, .5 * h), (r * .30, -.42 * h), (r * .40, -.42 * h)], mat, seg, tuple(d)))
    return L


def natte_(P, r, c, bout_, n=None, t="hair", seg=6, lueur=0.0, fin=.45, seed=0):
    """Tresse fine : un seul boudin noueux, brins alternes clairs et sombres."""
    g = np.random.default_rng(seed)
    P = np.asarray(P, float)
    L = np.linalg.norm(np.diff(spline(P, 60), axis=0), axis=1).sum()
    n = n or max(10, int(L / (r * 1.25)))
    S = spline(P, n)
    T_ = unit(np.gradient(S, axis=0))
    u = unit(np.cross(T_, (.15, 1, .1)))
    k = np.linspace(0, 1, n)
    alt = np.where(np.arange(n) % 2, 1, -1)
    R = r * np.interp(k, [0, .05, .8, 1], [.8, 1, .88, fin]) * (1 + .20 * alt)
    o = tube(S + u * (alt * r * .20)[:, None], R, seg, M["crin"])
    V = getV(o)
    q = np.argmin(((V[:, None] - S[None]) ** 2).sum(-1), 1)
    C = melange(np.tile(np.asarray(c, float) * g.uniform(.85, 1.25), (len(V), 1)), np.asarray(bout_, float), sstep(.55, 1, k[q])) * np.where(alt[q] > 0, 1.55, .62)[:, None]
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), (lueur * sstep(.80, 1, k[q]))[:, None]], 1).astype(np.float32))
    return tag(net(o, 30), t), S, T_


def anneau_c(p, d, r, h=1.5, mat="cuivre_c", seg=10):
    return bague_(p, [(r * .95, -h * .5), (r * 1.32, -h * .42), (r * 1.42, 0), (r * 1.32, h * .42), (r * .95, h * .5), (r * .95, -h * .5)], mat, seg, tuple(d))


# ------------------------------------------------------------------ L'arme
def lance_():
    """Lance-paratonnerre : trois pointes de cuivre, un tore, une bobine, des isolateurs, et la foudre qui saute d'une pointe a l'autre."""
    L = [net(lathe([(1.35, -76), (1.75, -72), (1.65, -30), (1.65, 20), (1.9, 34)], 8, M["caout"], "hampe"), 14)]
    a = np.linspace(0, TAU * 5.0, 90)                                                   # fil de cuivre qui monte autour de la hampe
    for s in (0, PI):
        L.append(net(tube(np.stack([np.cos(a + s) * 1.95, np.sin(a + s) * 1.95, np.linspace(-68, -16, 90)], 1), .30, 4, M["cuivre_c"]), 0))
    poignee(L, -11, 11, 1.8, "cuir_g", "cuivre_c", 1.6, 1.0)
    bagues(L, [(-13, 1.8, 2.9), (13, 1.8, 2.9), (-70, 1.8, 2.8), (23, 1.3, 2.7)], "cuivre_a")
    L += isolateur((0, 0, 30.5), (0, 0, 1), 5.2, 4, 3.0)
    L.append(net(lathe([(1.9, 37), (3.6, 38), (4.0, 40), (3.0, 41.5), (2.4, 42)], 14, M["cuivre_a"], "collet"), 20))
    z = np.linspace(42.5, 56.5, 118)                                                   # bobine
    a = np.linspace(0, TAU * 11, 118)
    L.append(net(lathe([(2.5, 42), (2.5, 57)], 10, M["arc_v"], "ame"), 20))
    L.append(net(tube(np.stack([np.cos(a) * 3.5, np.sin(a) * 3.5, z], 1), .62, 5, M["cuivre_c"]), 24))
    for i in range(4):
        b = i * TAU / 4 + PI / 4
        d = A3(math.cos(b), math.sin(b), 0)
        L.append(poutre([d * 4.7 + (0, 0, 41), d * 4.9 + (0, 0, 49), d * 4.7 + (0, 0, 58)], [1.0, .7, 1.0], [.7, .5, .7], "cuivre_a", tuple(d), 4, 8, 5, 20))
    L.append(net(lathe([(2.4, 57), (5.4, 57.6), (6.0, 59.5), (4.4, 62), (3.6, 65), (2.6, 67)], 12, M["cuivre_a"], "culot"), 20))
    # Tore, tenu par trois bras
    L.append(anneau_((0, 0, 69), (1, 0, 0), (0, 1, 0), 9.4, 1.15, "cuivre_c", 37, 8))
    for i in range(4):
        b = i * TAU / 4 + PI / 4
        d = A3(math.cos(b), math.sin(b), 0)
        L.append(poutre([d * 3.0 + (0, 0, 62), d * 6.5 + (0, 0, 64), d * 9.2 + (0, 0, 68.6)], [1.3, .9, 1.1], [.7, .5, .6], "vertdegris", tuple(d), 4, 8, 5, 20))
    # Pointe centrale : longue feuille a gorge de lumiere
    W = [(0, 1.8), (.14, 2.2), (.30, 5.0), (.44, 5.4), (.80, 2.4), (1, 0)]
    L += tranche([(0, 0, 64), (0, 0, 90), (0, 0, 126)], W, W, [(0, 2.4), (.35, 2.2), (.8, 1.3), (1, .12)], [(-1, .05, "tranchant_c"), (-.62, .75, "cuivre_c"), (-.26, 1.0, "cuivre_a"), (-.12, .72, "arc_v"), (.12, .72, "cuivre_a"), (.26, 1.0, "cuivre_c"), (.62, .75, "tranchant_c"), (1, .05, None)], 30, angle=16)
    # Pointes laterales en lyre
    for s in (1, -1):
        C = [(0, s * 2.0, 63), (0, s * 10, 66), (0, s * 17.5, 75), (0, s * 18.5, 88), (0, s * 14.5, 100), (0, s * 12.5, 112)]
        We = [(0, 1.5), (.25, 2.3), (.5, 3.2), (.68, 3.0), (1, 0)]
        Wi = [(0, 1.5), (.25, 1.8), (.5, 2.2), (.68, 2.4), (1, 0)]
        L += tranche(C, We if s > 0 else Wi, Wi if s > 0 else We, [(0, 2.2), (.5, 1.8), (.85, 1.1), (1, .10)], [(-1, .06, "tranchant_c"), (-.45, .90, "cuivre_a"), (.0, 1.05, "cuivre_c"), (.45, .90, "cuivre_a"), (1, .06, None)], 34, angle=16)
        C = [(0, s * 18.0, 79), (0, s * 23.5, 80), (0, s * 26.5, 87)]                       # ergot exterieur
        L += tranche(C, [(0, 2.0), (1, 0)], [(0, 2.0), (1, 0)], [(0, 1.3), (1, .1)], [(-1, .06, "tranchant_c"), (0, 1, "cuivre_a"), (1, .06, None)], 10, angle=16)
        L += isolateur((0, s * 10.6, 66.4), (0, s * .85, .52), 2.7, 2, 1.7, seg=12)
    # La foudre
    L += eclair_([(0, 15.5, 90), (.8, 8, 95), (0, 3.0, 92)], .60, "arc", 3, .2, 8)
    L += eclair_([(0, -13.5, 101), (-.8, -7, 104), (0, -2.2, 108)], .55, "arc", 8, .2, 8)
    L += eclair_([(0, -16.0, 82), (.8, -9, 77), (0, -3.8, 84)], .50, "arc_v", 5, .2, 8)
    # Talon : piquet de terre
    L.append(net(pointe([(0, 0, -72), (0, 0, -80), (0, 0, -96)], 2.4, .05, "cuivre_a", 10, 6, None, [.7, 1.0, .04]), 16))
    for z_, r in ((-76, 3.4), (-80, 2.8)):
        L.append(anneau_((0, 0, z_), (1, 0, 0), (0, 1, 0), r, .5, "cuivre_c", 17, 5))
    return L


arme_seule = lance_


# ------------------------------------------------------------------ Le paratonnerre plie
def mat_plie():
    """Mat telescopique porte en diagonale : trois tubes de cuivre, baleines repliees, isolateurs, cable love."""
    A, B_ = A3(-11, 17.5, 97), A3(19.5, 17.0, 208)
    d = unit(B_ - A)
    l_ = np.linalg.norm(B_ - A)
    u = unit(np.cross(d, (0, 1, 0)))
    w = np.cross(d, u)
    P = lambda t, x=0.0, y=0.0: A + d * (t * l_) + u * x + w * y
    L = []
    for x, y, t0, t1, r, m_ in ((0, 0, 0, .86, 1.9, "cuivre_a"), (3.1, .6, .06, .62, 1.35, "cuivre_c"), (-3.1, .6, .06, .55, 1.35, "vertdegris")):
        L.append(net(tube([P(t0, x, y), P((t0 + t1) / 2, x, y), P(t1, x, y)], [r, r, r * .9], 10, M[m_]), 24))
        L += [anneau_c(P(t, x, y), d, r * .95, 2.0, "cuivre_c" if m_ != "cuivre_c" else "cuivre_a", 12) for t in (t0 + .015, t1 - .01)]
    for t in (.16, .46):                                                               # colliers qui serrent le faisceau
        for q in (-.9, .9):
            Q = [P(t, math.cos(a) * 5.4, .4 + math.sin(a) * 2.7) + d * q for a in np.linspace(0, TAU, 25)]
            L.append(net(tube(Q, .62, 5, M["cuir_g"]), 26))
        L += cabochon(tuple(P(t, 0, .4) + A3(0, 3.0, 0)), 1.7, 1.7, "cuivre_c", "caout", (0, 1, 0), .8, 10, .5)
    L += isolateur(P(.70), d, 5.2, 4, 3.0)
    L.append(net(H.blob(tuple(P(.79)), (3.3, 3.3, 3.3), "cuivre_a", sub=2), 24))              # moyeu
    for i in range(6):                                                                 # baleines repliees vers le haut, un peu ouvertes
        a = i * TAU / 6 + .3
        e = u * math.cos(a) + w * math.sin(a)
        l = 21 + 5 * (i % 2)
        p = P(.79)
        L.append(net(tube([p + e * 2.4, p + e * 4.4 + d * l * .30, p + e * (7.6 + (i % 3)) + d * l * .72, p + e * (6.6 + 1.2 * (i % 3)) + d * l], [.85, .62, .50, .05], 6, M["cuivre_c" if i % 2 else "cuivre_a"]), 24))
        L.append(net(H.blob(tuple(p + e * 4.4 + d * l * .30), (1.05, 1.05, 1.05), "vertdegris", sub=1), 24))
    L.append(net(pointe([P(.84), P(.92), P(1.0), P(1.17)], 1.7, .05, "cuivre_c", 12, 6, None, [1, .8, 1.15, .03]), 18))
    L.append(net(H.blob(tuple(P(.95)), (2.3, 2.3, 2.3), "arc_v", sub=2), 0))
    p = P(.79)
    e = u * math.cos(.3) + w * math.sin(.3)
    L += eclair_([P(.95), P(.97, -4, -1), p + (-e * 7) + d * 15], .42, "arc", 4, .2, 8) + eclair_([P(1.05), P(1.0, 4.5, 1), p + e * 8 + d * 17], .42, "arc", 9, .2, 8)
    c = P(.10) + A3(1.5, 3.2, -2.5)                                                       # cable enroule, au creux des reins
    for i in range(4):
        L.append(anneau_(c + A3(.5 * (i % 2), .85 * i - .6, .4 * i), (1, 0, .1 * i), (0, 0, 1), 7.4 - .35 * i, .85, "caout" if i % 2 else "cuivre_c", 25, 6))
    return L


# ------------------------------------------------------------------ La tete
def coiffure(v):
    """Tresses collees jusqu'a un haut noeud, puis une gerbe de tresses fines que l'electricite souleve."""
    g = np.random.default_rng(12)
    T = [tailler(crane_cheveux(v, NOIR * .9, 7.4, 2.0, -7.2, .30, 0, 7.5, gonfle=.10, pointe_=.5), 2.2, .5)]
    cap = v.nu - .35
    noeud = np.array((.04, .62, .82))
    for i, a in enumerate(np.linspace(-1.72, 1.72, 13)):
        d0 = np.array((math.sin(a) * .95, -math.cos(a) * .86, .56 - .20 * abs(a)))
        m = np.array((math.sin(a) * .80, .05 - .10 * math.cos(a), .92 - .30 * abs(a)))
        q = sur_crane(v, cap, [tuple(d0), tuple((d0 + m) / 2 + (0, 0, .12)), tuple(m), tuple((m + noeud * 1.5) / 2), tuple(noeud)], .15, .75, n=15)
        T.append(natte_(q, .82, NOIR * 1.7, NOIR * 1.9, 17, "head", 6, fin=.8, seed=i)[0])
    for i, a in enumerate(np.linspace(-1.05, 1.05, 7)):
        q = sur_crane(v, cap, [(math.sin(a) * .92, math.cos(a) * .8, -.70), (math.sin(a) * .8, .95, -.2), (math.sin(a) * .35, .95, .45), tuple(noeud)], .15, .75, n=11)
        T.append(natte_(q, .82, NOIR * 1.7, NOIR * 1.9, 13, "head", 6, fin=.8, seed=20 + i)[0])
    n0 = sur_crane(v, cap, [tuple(noeud)] * 2, 1.0, 1.0, n=2)[0]
    ax = unit(A3(.02, .55, .84))
    T.append(tag(bague_(n0 + ax * 1.4, [(2.5, -2.2), (4.2, -2.0), (3.6, 0), (4.4, 2.0), (2.7, 2.3), (2.5, -2.2)], "cuivre_a", 16, tuple(ax)), "head"))
    for i in range(3):
        T.append(tag(anneau_(n0 + ax * (.1 + 1.3 * i), unit(np.cross(ax, (1, 0, 0))), (1, 0, 0), 4.1 - .5 * (i == 1), .36, "cuivre_c", 21, 5), "head"))
    c0 = n0 + ax * 3.0
    H_ = []
    for i in range(24):                                                                    # la gerbe : a droite elle s'envole, a gauche elle retombe
        t = i / 23
        a = -1.45 + 2.75 * t + g.normal(0, .06)
        env = np.clip((-a + .2) / 1.4, 0, 1)                                                # 1 = soulevee
        rg = i % 3
        l = g.uniform(.90, 1.12) * (52 - 6 * rg + 6 * env)
        s = math.sin(a)
        y = 3.5 + 3.2 * rg
        p1 = c0 + A3(s * 5.0, 2.0 + .4 * y, 5.0 + 2.6 * env)
        p2 = c0 + A3(s * (12 + 5 * env), 3.5 + y, 3.4 + 7.0 * env - 2 * rg)
        p3 = c0 + A3(s * (15 + 13 * env) + g.normal(0, 1), 5.5 + y, -l * (.34 - .36 * env))
        p4 = c0 + A3(s * (15 + 21 * env) + g.normal(0, 1.5), 5 + y, -l * (.66 - .68 * env))
        p5 = c0 + A3(s * (17 + 25 * env) + g.normal(0, 2), 3.5 + y, -l * (.98 - 1.16 * env))
        lum = i % 4 == 1
        o, S, D_ = natte_([c0 + A3(s * 1.6, .8, -1.5), p1, p2, p3, p4, p5], .98 if rg == 0 else .84, NOIR * 1.8, A3(*VIOLET) if lum else PRUNE * 1.2, None, "hair", 6, 1.0 if lum else 0.0, .5, 40 + i)
        T.append(o)
        for q in ((.44, .80) if i % 2 else (.62, .90)):
            j_ = int(q * (len(S) - 1))
            T.append(tag(anneau_c(S[j_], D_[j_], .98 if rg == 0 else .88, 1.7, "cuivre_c" if i % 3 else "cuivre_a", 8), "hair"))
        H_.append(S[-1])
    for i, j_ in ((1, 4), (3, 7), (6, 9)):                                                  # l'electricite saute d'une tresse a l'autre
        T += [tag(q, "hair") for q in eclair_([H_[i], (H_[i] + H_[j_]) / 2 + (0, 0, 2), H_[j_]], .30, "arc", i, .2, 8, branches=1)]
    for x, z, l, s in ((5.9, 4.4, 17, 1), (-5.9, 4.6, 15, -1), (-6.6, 3.0, 12, -1)):               # tresses libres le long du visage
        p = v.onto(v.nu, [e0(x, -16, z)], (0, -1, 0), .3)[0]
        o, S, D_ = natte_([p, p + (s * 1.6, -1.2, -1.6), p + (s * 2.3, -1.4, -l * .5), p + (s * 1.7, -1.8, -l)], .58, NOIR * 1.8, PRUNE * 1.2, None, "head", 6, 0, .5, int(l))
        T += [o] + [tag(anneau_c(S[int(q * (len(S) - 1))], D_[int(q * (len(S) - 1))], .62, 1.2, "cuivre_c", 8), "head") for q in (.60, .90)]
    return T


def tete(k):
    sk = np.array(TEINT)
    v, T = tete4(k, TEINT, dict(bouche=(.42, .0, .35), levre=(0, -.30, .02), joue=(-.10, .10, .20), pommette=(.20, -.42, .28), aile=(.36, 0, .05), nez=(0, .15, -.05), base_nez=(0, .05, -.05), racine=(0, .20, 0), menton=(0, -.20, 0), menton2=(-.40, -.15, 0), angle=(-.35, 0, .15), arcade=(0, .05, 0), coin_ext=(.18, 0, .25), front=(0, 0, .25)), 13500, 1.0,
                 iris=(.42, .20, .86), sourcil=tuple(NOIR * .8), levres=(.215, .075, .085), fronce=-.10, epais=.85, cils=True, fard=(.120, .045, .200), trait_=1.1, regard=(-.08, .02),
                 sourcils=[(1.35, 2.05), (2.7, 2.75), (4.3, 3.45), (5.5, 3.20), (6.5, 2.35)],
                 marques=[([(5.5, 5.8), (4.5, 4.4), (5.3, 3.9), (4.25, 1.9), (4.8, 1.6)], [.10, .16, .12, .15, .05], (.78, .74, .88), .95, False), ([(4.8, -1.4), (4.1, -2.8), (4.75, -3.2), (3.9, -5.2), (4.2, -5.5), (3.6, -7.0)], [.06, .15, .11, .14, .09, .02], (.78, .74, .88), .95, False),
                          ([(4.75, -3.2), (5.9, -4.4), (5.7, -5.1)], [.09, .07, .02], (.78, .74, .88), .95, False), ([(4.5, 4.4), (3.1, 5.0), (2.9, 5.7)], [.09, .07, .02], (.78, .74, .88), .95, False),
                          ([(0, -8.2), (0, -9.7)], [.17, .05], (.78, .74, .88), .92, False), ([(1.75, -2.6), (2.7, -4.0), (3.2, -5.3)], [.02, .08, .02], tuple(sk * .5), .5, True)])
    T += [tag(q, "head") if q.get("tag") is None and not q.vertex_groups and False else q for q in coiffure(v)]
    for s in (1, -1):                                                                       # boucles : petites cloches de porcelaine
        p = e0(s * 7.9, 1.0, -4.8)
        T += [tag(q, "head") for q in [anneau_(p - (0, 0, .8), (0, 1, 0), (0, 0, 1), .9, .20, "cuivre_c", 13, 5)] + isolateur(p - (0, 0, 3.4), (0, 0, 1), 1.15, 2, 1.1, seg=10) + [net(pointe([p - (0, 0, 4.2), p - (0, 0, 7.0)], .30, .04, "cuivre_a", 4, 5), 20)]]
    log("tete")
    return v, T


# ------------------------------------------------------------------ Le champion
def champion33():
    reset()
    rig("Quinn")
    motif_foudre()
    rayures("cotes_", ((.25, .07), (.75, .07)), 0)
    mats3(ciree=CUIR_((.082, .098, .130)), ciree_c=CUIR_((.130, .150, .185)), violet=S_((.110, .040, .270), lo=.5, hi=1.7), laine_v=S_((.105, .085, .150), lo=.6, hi=1.5), toile=S_((.050, .052, .066), lo=.5, hi=1.8), cuir_g=CUIR_((.150, .078, .042)), botte=CUIR_((.062, .050, .052)),
          tranchant_c=((.840, .560, .400), dict(rough=.18, metal=1.0, edge=1.4, lo=.7, hi=1.3)), lueur=GLOW_(VIOLET), eclat=GLOW_((1, 1, 1)))
    matieres_()
    brode("ciree", "foudre_m", 19.0, (.330, .210, .620), (0, 64), .0, .95, 16.0)
    brode("laine_v", "cotes_", 2.6, (.060, .045, .095), None, .0, .8)
    brode("violet", "foudre_m", 9.0, (.250, .120, .520), None, .0, .8)
    bd.PLANS.clear()
    bd.PLANS.update(ciree=6.0, laine_v=5.5, toile=6.5)
    o = []
    k = Chair(o, "femme", {"chest": .95, "clav": .97, "spine": .92, "neck": .92, "upper": .94, "fore": .95, "mi": .94, "thigh": .95, "shin": .96})
    v, T = tete(k)
    tv, D = k.vt, k.T
    # Peau : gorge, deux bras tatoues
    o.append(chair_(k, TRONC, lambda p: p[:, 2] > 139, TEINT, "gorge", .6))
    for s, sd, tr_ in ((1, 7, -.75), (-1, 21, .75)):
        q = chair_(k, BRAS + AVANT, lambda p, s=s: p[:, 0] * s > 0, TEINT, "bras", .85)
        o.append(tatoue_plie(q, k.a * (s, 1, 1), k.b * (s, 1, 1), k.c * (s, 1, 1), "foudre%d" % (s > 0), foudre(sd, 0, s), tour=tr_))
    # Haut de laine cotelee, plastron de cuir et harnais
    corsage(k, D, lambda a: 146.5 - 3.0 * np.exp(-(a / .5) ** 2), lambda a: 95.0 + 0 * a, "laine_v", "cuivre_a", .7, .35, 0, .2, None, .4, lisse=1.0)
    q, p_ = baudrier(tv, D, (0, -1, 125), (-.60, 0, .80), 2.6, 1.8, "cuir_g", "cuivre_a")
    o.append(tag(q, "chest"))
    p = tv.onto(D, [(0, 0, 125)], (0, -1, 0), 3.2)[0]
    o += tags(cabochon(tuple(p), 3.0, 3.0, "arc_v", "cuivre_c", F_, 1.4, 16, .8) + [anneau_(p + (0, -.4, 0), (1, 0, 0), (0, 0, 1), 4.3, .45, "cuivre_a", 25, 5)], "chest")
    for i in range(3):
        a = PI / 2 + i * TAU / 3
        e = A3(math.cos(a), 0, math.sin(a))
        o.append(tag(net(pointe([p + e * 3.6 + (0, -.3, 0), p + e * 6.4 + (0, -.1, 0), p + e * 8.6 + (0, .8, 0)], 1.15, .05, "cuivre_c", 7, 5, ((0, 1, 0), .5), [1, .8, .04]), 18), "chest"))
    # Manteau de pluie sans manches : cuir huile, doublure violette, pans dechires, plus long a gauche
    ch = dechire(18, 11, (0, 3.2), 2)
    tr, tl = lambda z: -np.interp(z, [40, 74, 100, 126, 150], [1.18, .92, .66, .70, .58]), lambda z: np.interp(z, [40, 74, 100, 126, 150], [.86, .74, .62, .70, .58])
    ourlet = lambda u: ch(u) + 17 * np.clip(1 - u / .55, 0, 1) ** 1.3 - 5 * np.exp(-((u - .86) / .13) ** 2)
    q, G = manteau(D, tv, 150.0, 38, tr, tl, "ciree", "cuivre_a", "violet", 2.25, (12, 27), 8, 3.1, ourlet, seed=9, bord=1.1, taille=101, wave=.45)
    o.append(q)
    L_, CC = revers(G, 6, "violet", "cuivre_a", 22, 1.25, 1.7, 1.6, .55, "ciree", None)
    o += L_
    o += coutures(G, (20, 47, 75), 3, 41, "ciree_c", .42, 101, 38)
    for a_, b_ in ((9, 21), (75, 87)):                                                      # poches a rabat, boutonnees de cuivre
        for i0, i1, h, m_ in ((18, 27, .9, "ciree"), (17, 21, 1.8, "ciree_c")):
            Q = G[i0:i1, a_:b_]
            n = unit((Q - (0, -1, 0)) * (1, 1, 0))
            o.append(suit(coque(Q + n * h, m_, "cuivre_a", (0, -1, 80), .6, .45, .18, .12, -.4, 12, i1 - i0, False, (1, 1, 1, 1), angle=24), 101, 38))
        p, n = dessus(G, 19, (a_ + b_) // 2, 3.0)
        o += [suit(x, 101, 38) for x in bouton(p, n, 1.2, "cuivre_c", "belly")]
    # Emmanchures : bourrelets de cuir
    for c_ in ("l", "r"):
        k.membre(gaine(k.vb, k.A, k.b, k.a, (.74, 1.02), ([.74, .86, 1.02], [2.1, 1.7, 2.3]), "ciree_c", "cuivre_a", 3, .3, (), 16, 40, .8, .8, (1, 0), dos=True, doublure="violet", seed=3, nv=7, far=16), "upperarm_l", c_)
    # Pelerine courte, sur l'epaule droite seulement
    dc = dechire(12, 5, (0, 1.4), 1)

    def pel(u, w):
        a = .12 - 3.30 * u
        s_ = w * (9 + 27 * sstep(.05, .42, u) - 4 * sstep(.7, 1, u) - dc(u))
        fx, fy = np.interp(s_, [0, 5, 11, 18, 27, 36], [8.4, 13.0, 19.0, 24.6, 28.2, 30.5]), np.interp(s_, [0, 5, 11, 18, 27, 36], [9.4, 12.6, 15.2, 17.4, 19.4, 21.0])
        z = np.interp(s_, [0, 5, 11, 18, 27, 36], [153.0, 152.2, 149.4, 143.6, 134.8, 126.0])
        q_ = pli(a * 6 + .9 * np.sin(a * 2)) * np.interp(s_, [0, 9, 30], [.1, .5, 1.7])
        return np.sin(a) * (fx + q_), .6 - np.cos(a) * (fy + q_), z
    Gp = grille(pel, 18, 53)
    o.append(tag(coque(Gp, "ciree", "cuivre_a", (0, 0, 125), .7, 1.0, .24, .16, 0, 46, 16, False, (0, 1, 1, 1), True, doublure="violet", angle=26), "poncho", lambda P: .30 * np.clip((144 - P[:, 2]) / 30, 0, 1) ** 1.2))
    # Capuche rabattue
    Pc = [(-6.5, -13.5, 146.0), (-11.5, -9.0, 151.0), (-13.2, 0, 154.0), (-11.0, 9.0, 155.5), (0, 13.6, 156.0), (11.0, 9.0, 155.5), (13.2, 0, 154.0), (11.5, -9.0, 151.0), (6.5, -13.5, 146.0)]
    q = tube(spline(Pc, 34), np.interp(np.linspace(0, 1, 34), [0, .1, .3, .5, .7, .9, 1], [.9, 2.4, 3.3, 4.2, 3.3, 2.4, .9]), 12, M["ciree"])
    o.append(tag(tailler(net(q, 30), 4.0, .7, 15, 3), "chest"))
    q = tube(spline([p_ * A3(.97, .97, 1) + A3(0, 0, 2.6 + .5 * (abs(p_[0]) < 9)) for p_ in np.array(Pc)], 34), np.interp(np.linspace(0, 1, 34), [0, .1, .5, .9, 1], [.4, .8, 1.0, .8, .4]), 6, M["violet"])
    o.append(tag(net(q, 26), "chest"))
    # Paratonnerre plie
    o += tags(mat_plie(), "chest")
    # Ceinture : isolateurs, cable, gants de ligne
    o.append(bague(tv, D, 99.5, 2.8, .7, .2, "cuir_g", "cuivre_a", .9, .7, t="pelvis", bord=.45))
    p = tv.onto(D, [(0, 0, 99.5)], (0, -1, 0), 3.0)[0]
    o += tags(boucle4(p, F_, (1, 0, 0), 3.4, 4.2, "cuivre_c", .6), "pelvis")
    wv = lambda P: .12 * np.clip((96 - P[:, 2]) / 20, 0, 1)
    for x, l, n in ((-7.5, 4, 3), (-11.5, 7.5, 4), (8.0, 5, 3)):
        a = tv.onto(D, [(x, 0, 97.0)], (0, -1, 0), 3.4)[0]
        b = a + A3(x * .05, -1.0, -l)
        o += tags(chaine_([a, b], .75, "cuivre_a", .7, 4, 7), "skirt", wv)
        o += tags(isolateur(b - (0, 0, 3.6), (0, 0, 1), 2.5, n, 1.9, seg=12) + [net(pointe([b - (0, 0, 3.6 + n * .95), b - (0, 0, 9.0 + n * .95)], .55, .04, "cuivre_c", 5, 5), 20)], "skirt", wv)
    # Pantalon, bottes de caoutchouc et de cuivre
    jambe_(k, "toile", ((-.10, .04, .20, .50, .80, 1.0), (1.0, 1.6, 1.5, 1.2, 1.1, .9)), (-.10, 1.0))
    tibia_(k, "toile", (.50, 1.05), ((.50, .60, .85, 1.05), (.9, 1.4, 1.6, 1.3)))
    k.membre(gaine(k.vj, k.L, k.g, k.h, (.34, .46), ([.34, .40, .46], [2.2, 1.9, 2.2]), "cuir_g", "cuivre_a", 0, 0, (), 24, 44, .6, .4, (1, 1), dos=True, nv=4, far=20), "auto", "l")
    F = chausse(k, "botte", "caout", 36, pointe_=1.06)
    semelle(k, F, "caout", 3.4)
    bout(k, F, "cuivre_a", 12.6)
    k.membre(gaine(k.vj, F, k.p, k.g, (.12, .60), ([.12, .22, .45, .60], [.9, 1.3, 1.7, 3.2]), "ciree_c", "cuivre_a", 3, .35, ((.16, .06, 60, .5),), 18, 44, .7, .6, (1, 1), dos=True, doublure="violet", seed=6, nv=8, far=20), "calf_l")      # hautes bottes de pluie, revers evase
    sangles_nettes(k, F, (8.5,), "cuir_g", "cuivre_a", 1.0)
    for i in range(3):                                                                      # tiges de terre, sur le mollet
        a = k.p + (k.g - k.p) * .24 + A3(6.6, 2.0 * (i - 1), 0)
        k.membre(net(pointe([a + (0, 0, 21), a + (.6, 0, 8), a - (.6, 0, 7)], .62, .05, "cuivre_c", 6, 5, None, [.8, 1, .04]), 20), "calf_l", "l")
    # Poignets : bracelets de cuivre ; main droite gantee
    d_, f_, l_ = repere(k.c, k.b)
    for i in range(4):
        k.membre(anneau_(k.c + d_ * (2.6 + 1.35 * i), unit(f_ + d_ * .08 * (i % 2)), l_, 3.75 + .16 * i, .48 if i % 2 else .36, "cuivre_c" if i % 2 else "cuivre_a", 21, 6), "lowerarm_l", "l")
    k.membre(gaine(k.vb, k.A, k.c, k.b, (-.04, .30), ([-.04, .10, .30], [.9, 1.0, 1.7]), "cuir_g", "cuivre_a", 2, .2, ((.08, .08, 60, .4),), 10, 36, .5, .5, (0, 1), dos=True, seed=4, nv=7, far=18), "lowerarm_l", "r")
    o += [main_(k, 1, "chair", TEINT, ratio=.5), main_(k, -1, "cuir_g", None, .14, .42)]
    p, q = A3(*j("index_03", 1)), A3(*j("thumb_03", 1))
    o += tags(eclair_([p, (p + q) / 2 + (1.5, -2.5, -3.5), q], .30, "arc", 2, .2, 8) + eclair_([A3(*j("ring_03", 1)), p + (1.0, -2, -5), p], .22, "arc_v", 6, .2, 8), "hand_l")
    allege(o, ("botte", "caout"), .5)
    o += pour_arme(lance_())
    log("corps")
    return o, T


if __name__ == "__main__":
    principal2(globals())
