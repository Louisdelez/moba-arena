"""Oriel, la Voix des Falaises : barde voyageur de Hautegarde et sa harpe-luth (voir CHAMPIONS.md, fiche 29).

Lancer : pool.ps1 'h_oriel:croquis29' | 'h_oriel:champion29'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from heros4 import *

brancher(sys.modules[__name__])

TEINT = (.152, .074, .044)
GRIS, ACIERG, ARGENT = A3(.150, .140, .145), A3(.300, .285, .290), A3(.520, .500, .490)

_tube0 = tube


def tube(P, R, seg=8, mat=None):
    """Tube dont les rayons sont donnes en quelques points."""
    R = np.atleast_1d(np.asarray(R, float))
    if len(R) != len(P):
        R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R)
    return _tube0(P, R, seg, mat)


def peint(o, C, lueur=0.0):
    C = np.asarray(C, float)
    C = np.broadcast_to(C, (len(o.data.vertices), 3)) if C.ndim == 1 else C
    L = np.broadcast_to(np.asarray(lueur, float), (len(C),))
    set_col(o, "peint", np.concatenate([np.clip(C, 0, 1), L[:, None]], 1).astype(np.float32))
    return o


# ------------------------------------------------------------------ Etoffes
def image(nom, A):
    res = A.shape[0]
    img = bpy.data.images.new(nom, res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.repeat(np.clip(A, 0, 1)[..., None], 4, 2).astype(np.float32).ravel())
    img.update()
    AT.MOTIFS[nom] = img


def partition(res=1024):
    """Deux portees qui ondulent, avec leurs notes : raccord des quatre cotes."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    aa = 1.6 / res
    pl = lambda d: np.clip(.5 - d / aa, 0, 1)
    A = np.zeros((res, res))
    g = np.random.default_rng(6)
    pas = .050
    for q, y0 in enumerate((.27, .76)):
        onde = lambda t: .022 * np.sin(TAU * t + q * 2.0)
        Y_ = y - y0 - onde(x)
        for i in range(5):
            A = np.maximum(A, pl(np.abs(Y_ - (i - 2) * pas) - .0042))
        for bx in (.02, .52):                                                      # barres de mesure
            A = np.maximum(A, pl(np.maximum(np.abs(x - bx) - .005, np.abs(Y_) - 2 * pas)))
        xs = [(.13, 0), (.22, 1), (.31, 1), (.42, 0), (.62, 1), (.71, 1), (.80, 0), (.92, 0)]
        hs = g.integers(-3, 4, len(xs)) * pas * .5
        tetes = []
        for (nx, lie), h in zip(xs, hs):
            cx, cy = nx, y0 + float(onde(nx)) + h
            u, w = (x - cx) * .92 + (y - cy) * .39, -(x - cx) * .39 + (y - cy) * .92
            d = np.sqrt((u / .032) ** 2 + (w / .023) ** 2) - 1
            A = np.maximum(A, pl(d * .023))
            haut = cy + .155
            A = np.maximum(A, pl(np.maximum(np.abs(x - cx - .027) - .0048, np.maximum(cy - y, y - haut))))
            tetes.append((cx + .027, haut, lie))
            if not lie:                                                             # crochet
                t = np.clip((haut - y) / .085, 0, 1)
                A = np.maximum(A, pl(np.maximum(np.abs(x - cx - .027 - .040 * np.sin(t * PI * .75)) - .010 * (1 - t) - .002, np.maximum(haut - .085 - y, y - haut))))
        for a, b in ((1, 2), (4, 5)):                                              # croches liees
            (x0, h0, _), (x1, h1, _) = tetes[a], tetes[b]
            t = (x - x0) / (x1 - x0)
            m = np.maximum(h0, h1) * 0 + h0 + (h1 - h0) * t
            A = np.maximum(A, pl(np.maximum(np.abs(y - m + .012) - .013, np.abs(t - .5) - .5 - .02)))
    image("partition", A)


def carreaux(res=512):
    """Tartan : bandes larges, puis fils."""
    y, x = np.meshgrid((np.arange(res) + .5) / res, (np.arange(res) + .5) / res, indexing="ij")
    b = lambda t, c, w: (np.abs(t - c) < w).astype(float)
    serge = .72 + .28 * (np.sin((x + y) * TAU * 32) > 0)
    image("tartan", np.maximum(b(x, .5, .17), b(y, .5, .17)) * .55 * serge + b(x, .5, .17) * b(y, .5, .17) * .45)
    image("tartan2", np.maximum(np.maximum(b(x, .08, .014), b(y, .08, .014)), np.maximum(b(x, .92, .014), b(y, .92, .014))) * 1.0)


# ------------------------------------------------------------------ La harpe-luth
def harpe():
    """Harpe-luth de bois clair : caisse cotelee, manche, bras de harpe en aile, cordes de lumiere. Tenue par le manche, main gauche."""
    import armes
    L = []
    o0 = A3(49.95, -20.53, 96.6)
    S_ = unit(A3(-.91, -.36, .12))
    N = unit(A3(-.30, -.93, .22) - S_ * (A3(-.30, -.93, .22) @ S_))
    H_ = np.cross(N, S_)
    H_ = H_ if H_[2] > 0 else -H_
    P = lambda s, h, n: o0 + S_ * s + H_ * h + N * n
    PP = lambda K: np.array([P(*q) for q in K])
    larg = [(0, 1.9), (.10, 3.6), (.30, 9.8), (.55, 14.0), (.76, 13.2), (.92, 7.8), (1, 1.2)]
    prof = [(0, 1.8), (.15, 3.2), (.40, 7.2), (.70, 8.4), (.92, 5.0), (1, .8)]
    s0, s1 = 20.0, 60.0
    n = 26
    t = np.linspace(0, 1, n)
    W, D_ = armes.courbe(larg, t), armes.courbe(prof, t)
    nr = 9
    for i in range(nr):                                                            # cotes de la caisse
        a0, a1 = PI * i / nr, PI * (i + 1) / nr
        V, F = [], []
        for q in range(n):
            for a, e in ((a0, -.18), (a0 + .06, .10), ((a0 + a1) / 2, .22), (a1 - .06, .10), (a1, -.18)):
                V.append(P(s0 + (s1 - s0) * t[q], (W[q] + e) * math.cos(a), -.9 - (D_[q] + e) * math.sin(a)))
        F = [(q * 5 + m, q * 5 + m + 1, q * 5 + m + 6, q * 5 + m + 5) for q in range(n - 1) for m in range(4)]
        o = mesh("cote", V, F, M["boisc" if i % 2 == 0 else "boisf"])
        bpy_normales(o)
        c = getV(o).mean(0) - P(42, 0, -2)
        nn = np.array(o.data.polygons[len(F) // 2].normal)
        if nn @ c < 0:
            o.data.flip_normals()
        L.append(net(o, 24))
    V, m = [], 11                                                                  # table d'harmonie, legerement bombee
    x = np.linspace(-1, 1, m)
    for q in range(n):
        for b in x:
            V.append(P(s0 + (s1 - s0) * t[q], W[q] * b * .985, .35 + 1.1 * (1 - b * b) * math.sin(PI * min(1, t[q] * 1.02)) ** .7))
    F = [(q * m + b, q * m + b + 1, (q + 1) * m + b + 1, (q + 1) * m + b) for q in range(n - 1) for b in range(m - 1)]
    o = mesh("table", V, F, M["table"])
    bpy_normales(o)
    if np.array(o.data.polygons[len(F) // 2].normal) @ N < 0:
        o.data.flip_normals()
    L.append(net(o, 40))
    for r_, off, e, mt in ((1.0, .15, .62, "or_a"), (.86, .75, .20, "azur"), (.80, .85, .14, "or_a")):          # filets du pourtour
        K = [(s0 + (s1 - s0) * a, w * r_, off) for a, w in zip(t[1 if r_ < 1 else 0:-1], W[1 if r_ < 1 else 0:-1])]
        K = K + [(q[0], -q[1], q[2]) for q in K[::-1]]
        K = [(s0 + 20 + (q[0] - s0 - 20) * (r_ if r_ < 1 else 1), q[1], q[2] + (.55 if r_ < 1 else 0)) for q in K]
        Q = PP(K + K[:1])
        L.append(net(tube(Q, [e] * len(Q), 5, M[mt]), 26))
    c = P(38.5, 0, 1.55)                                                             # rosace : un soleil derriere trois arches
    a = np.linspace(0, TAU, 33)
    for R, e, mt in ((5.4, .42, "or_a"), (4.6, .20, "azur"), (2.0, .26, "or_a")):
        L.append(net(tube(c + np.cos(a)[:, None] * S_ * R + np.sin(a)[:, None] * H_ * R, [e] * 33, 5, M[mt]), 26))
    V = [c - N * .12] + [c - N * .15 + (S_ * math.cos(x) + H_ * math.sin(x)) * 5.3 for x in a[:-1]]
    o = mesh("ouie", V, [(0, 1 + i, 1 + (i + 1) % 32) for i in range(32)], M["noir"])
    if np.array(o.data.polygons[0].normal) @ N < 0:
        o.data.flip_normals()
    L.append(net(o, 0))
    L += [net(q, 22) for q in cabochon(tuple(c), 1.7, 1.7, "corde_l", None, tuple(N), .8, 12)]
    for i in range(12):
        x = i * TAU / 12
        d = S_ * math.cos(x) + H_ * math.sin(x)
        L.append(net(pointe([c + d * 2.1, c + d * 3.3, c + d * 4.7], .46 if i % 2 == 0 else .30, .03, "or_a", 4, 4, (tuple(N), .6), [1, .8, .03], 14), 14))
    L.append(net(poutre(PP([(53.0, -5.6, 1.2), (53.6, 0, 1.6), (53.0, 5.6, 1.2)]), [1.0, 1.2, 1.0], [1.1, 1.5, 1.1], "boisf", tuple(N), 4, 8, 7, 22), 22))      # chevalet
    # Manche, touches, tete sculptee en volute
    L.append(net(poutre(PP([(26.0, 0, .5), (14.0, 0, .3), (0, 0, 0), (-9.0, 0, 0)]), [2.3, 1.95, 1.65, 1.8], [2.2, 1.9, 1.65, 1.8], "boisf", tuple(N), 3, 10, 14, 24), 24))
    L.append(net(poutre(PP([(31.0, 0, 2.1), (14.0, 0, 2.0), (-8.0, 0, 1.75)]), [2.5, 2.1, 1.75], [.55, .5, .5], "noir", tuple(N), 5, 8, 10, 22), 22))
    for i in range(9):
        s = 28.0 - 4.0 * i * (1 - .018 * i)
        L.append(net(tube(PP([(s, -2.2 + .04 * i, 2.45 - .03 * i), (s, 2.2 - .04 * i, 2.45 - .03 * i)]), [.22, .22], 4, M["or_a"]), 24))
    K = [(-8, 0, .2), (-13, .6, -.4), (-18.5, 3.0, -.8), (-21.5, 7.6, -.8), (-19.4, 12.0, -.6), (-15.2, 12.2, -.4), (-13.6, 9.0, -.2), (-16.0, 7.4, 0)]
    L.append(net(poutre(spline(PP(K), 26), [2.0, 2.1, 2.0, 1.7, 1.4, 1.1, .8, .5], [1.9, 2.0, 1.9, 1.7, 1.5, 1.2, .9, .6], "boisc", tuple(N), 3.4, 10, 26, 24), 24))
    L.append(net(H.blob(tuple(P(-16.4, 8.4, 0)), (1.3,) * 3, "corde_l", sub=2), 0))
    for i in range(4):                                                             # chevilles
        q = P(-10.5 - 2.7 * i, .4 + .5 * i * i * .4, -.4)
        d = unit(-H_ * .9 - N * .15)
        L.append(net(poutre([q, q + d * 3.4, q + d * 5.6], [.42, .40, .95], [.42, .40, .5], "azur" if i % 2 else "or_a", tuple(S_), 3, 7, 5, 24), 24))
    # Bras de harpe : une aile de faucon qui se leve de la tete et retombe sur la caisse
    A_ = [(-13.0, 1.2, -.6), (-10.0, 9.0, -.8), (-3.0, 18.0, -.8), (8.0, 24.0, -.6), (20.0, 24.5, -.4), (31.0, 27.5, -.3), (41.0, 34.5, -.3), (48.5, 36.0, -.3), (52.5, 31.0, -.3)]
    arc_ = spline(PP(A_), 44)
    L.append(net(poutre(arc_, [1.5, 1.9, 2.2, 2.4, 2.5, 2.5, 2.3, 1.7, .6], [1.4, 1.6, 1.7, 1.8, 1.8, 1.7, 1.6, 1.3, .6], "boisc", tuple(N), 3.4, 10, 44, 24), 24))
    L.append(net(tube(arc_[2:-3] + N * 1.75, [.10, .34, .40, .40, .34, .10], 5, M["or_a"]), 24))
    C_ = [(46.0, 34.0, -.4), (53.5, 27.0, -.5), (57.5, 18.0, -.7), (57.0, 10.0, -1.2), (54.0, 5.0, -2.0)]                   # colonne
    col = spline(PP(C_), 26)
    L.append(net(poutre(col, [1.5, 1.8, 1.7, 1.9, 1.6], [1.5, 1.7, 1.6, 1.8, 1.6], "boisf", tuple(N), 3, 10, 26, 24), 24))
    for u in (.36, .58):
        i = int(u * 25)
        d = unit(col[i + 1] - col[i - 1])
        L.append(net(tube([col[i] - d * 1.0, col[i] - d * .5, col[i] + d * .5, col[i] + d * 1.0], [2.0, 2.45, 2.45, 2.0], 9, M["or_a"]), 24))
    for i, (u, l) in enumerate(((.20, 5.0), (.29, 6.6), (.38, 8.2), (.47, 9.4), (.56, 9.8), (.65, 9.0), (.74, 7.6))):         # plumes taillees dans le bras
        k_ = int(u * 43)
        q = arc_[k_]
        d = unit(arc_[k_ + 1] - arc_[k_ - 1])
        h = unit(np.cross(N, d))
        h = h if h @ H_ > 0 else -h
        e = unit(h * .75 - d * .80)
        L.append(net(poutre([q + h * .8, q + e * l * .55 + h * 1.0, q + e * l + h * .5], [1.55, 1.35, .25], [.85, .70, .20], "azur" if i % 2 else "boisc", tuple(N), 3, 8, 7, 22), 22))
        L.append(net(tube([q + h * 1.5 + N * .8, q + e * l * .5 + h * 1.0 + N * .72, q + e * l * .9 + h * .5 + N * .3], [.18, .16, .04], 4, M["or_a"]), 0))
    for i in range(9):                                                             # cordes de lumiere : du bras a la table
        u = .24 + .072 * i
        q = arc_[int(u * 43)] + N * .9 - H_ * 1.0
        s = 26.5 + 3.2 * i
        b = P(s, 1.4 + 2.6 * math.sin(PI * i / 9), 2.2)
        L.append(net(tube([q, (q + b) / 2, b], [.17, .15, .17], 4, M["corde_l"]), 0))
        L.append(net(H.blob(tuple(q), (.55, .55, .55), "or_a", sub=1), 0))
    for i in range(4):                                                             # cordes du luth
        h = (i - 1.5) * .95
        L.append(net(tube(PP([(-8.5, h * .75, 2.7), (20, h * .9, 3.0), (53.2, h * 1.5, 2.9)]), [.13] * 3, 4, M["corde_l"]), 0))
    q = P(-14, -1.0, -.5)                                                             # ruban jaune noue a la tete
    for l, dx in ((19, 3.0), (14, -2.0)):
        L.append(ruban([q, q + (dx * .5 + 1.5, .5, -l * .3), q + (dx + 1.0, 1.2, -l * .65), q + (dx * 1.6, .6, -l)], 1.7, "jaune", None, (.5, .8, 0), "hand_l", .1, .3, .25, 18, [.5, 1, 1, 1.05], vrille=[0, .4, -.3, .5]))
    return [tag(x, "hand_l") for x in L]


# ------------------------------------------------------------------ Tete
def dread(P, r, g, anneau_=None, n=None):
    """Une locks : corde irreguliere, plus claire vers la pointe."""
    P = np.asarray(P, float)
    l = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    n = n or max(9, int(l / 1.9))
    S_ = spline(P, n)
    t = np.linspace(0, 1, n)
    R = r * np.interp(t, [0, .14, .8, 1], [.34, 1.0, .88, .45]) * (1 + .13 * np.sin(t * l * 1.5 + g.uniform(0, 6)) + g.uniform(-.09, .09, n))
    o = tube(S_, R, 6, M["crin"])
    V = getV(o)
    k = np.argmin(((V[:, None] - S_[None]) ** 2).sum(-1), 1) / (n - 1)
    b = g.uniform(.65, 1.25)
    c = melange(melange(np.tile(GRIS * b, (len(V), 1)), ACIERG * b, sstep(.05, .5, k)), ARGENT * b, sstep(.55, 1, k) * .8)
    c = c * (1 + .22 * np.sin(k * l * 3.1 + V[:, 0] * 2.0))[:, None]
    out = [peint(net(o, 32), c)]
    for a, m_ in (anneau_ or ()):
        i = min(n - 2, max(1, int(a * (n - 1))))
        d = unit(S_[i + 1] - S_[i - 1])
        out.append(net(tube([S_[i] - d * .8, S_[i] - d * .4, S_[i] + d * .4, S_[i] + d * .8], [r * 1.05, r * 1.35, r * 1.35, r * 1.05], 7, M[m_]), 24))
    return out


def tete(k):
    e = lambda x, y, z: E0 + A3(x, y, z)
    sk = np.asarray(TEINT)
    v, T = tete4(k, TEINT, dict(bouche=(.62, .10, .80), levre=(0, .25, .05), joue=(.40, -.55, .75), pommette=(.25, -.45, .30), aile=(.38, 0, .05), nez=(0, .25, -.15), base_nez=(0, .1, -.1), racine=(0, .30, 0), menton=(0, -.35, -.10), menton2=(.25, -.2, -.1), angle=(.20, 0, -.10), front=(0, 0, .5), coin_ext=(.05, 0, -.10)), 14000,
                 iris=(.17, .085, .035), sourcil=ACIERG * .9, levres=(.200, .082, .066), poil=ACIERG * .62, barbe=.92, fronce=-.05, epais=1.15,
                 marques=[([(-2.95, -6.42), (-1.65, -6.98), (0, -7.24), (1.65, -6.98), (2.95, -6.42)], [.12, .44, .56, .44, .12], (.050, .012, .014), .98, False),                       # le sourire : bouche, puis dents
                          ([(-2.45, -6.52), (-1.4, -6.90), (0, -7.08), (1.4, -6.90), (2.45, -6.52)], [.06, .30, .38, .30, .06], (.760, .710, .630), .97, False),
                          ([(1.75, -3.55), (2.95, -4.75), (3.75, -6.60)], [.03, .13, .03], tuple(sk * (.34, .28, .30)), .85, True), ([(3.15, -7.0), (3.45, -6.75)], [.10, .02], tuple(sk * .3), .8, True),
                          ([(5.05, .55), (6.35, 1.15)], [.07, .01], tuple(sk * .40), .8, True), ([(5.10, .15), (6.55, .25)], [.07, .01], tuple(sk * .40), .8, True), ([(5.0, -.25), (6.2, -.75)], [.06, .01], tuple(sk * .40), .8, True),
                          ([(-2.6, 5.3), (0, 5.6), (2.6, 5.3)], [.01, .08, .01], tuple(sk * .5), .7, False), ([(-2.2, 6.6), (0, 6.9), (2.2, 6.6)], [.01, .07, .01], tuple(sk * .5), .6, False)])
    g = np.random.default_rng(17)
    T.append(tag(tailler(crane_cheveux(v, GRIS * .62, 7.6, 2.2, -7.4, .5, 0, 6.5, gonfle=.35), 2.2, .7), "head"))
    cap = v.nu - .8
    nd = e(0, 10.6, 9.4)                                                              # le noeud, haut derriere la tete
    for rg, (y0, z0, nb) in enumerate(((-.96, .64, 10), (-.55, 1.02, 9), (-.02, 1.2, 7))):                                     # tirees en arriere jusqu'au noeud
        for i in range(nb):
            x = (-.88 + 1.76 * (i + .25 * (rg % 2)) / (nb - 1)) * (1 - .10 * rg)
            q = sur_crane(v, cap, [(x, y0 + .42 * x * x, z0 - .30 * abs(x) ** 1.5), (x * .98, y0 + .55, z0 + .26 - .25 * abs(x)), (x * .72, y0 + 1.15 + .1 * rg, max(.35, z0 - .15))], .1 + .15 * rg, .95 + .35 * rg, n=6)
            for m_ in dread(np.vstack([q, [q[-1] * .45 + nd * .55 + (0, .6, .5), nd + (x * 1.6, 0, 0)]]), .86, g):
                T.append(tag(m_, "head"))
    T.append(tag(net(tube([nd + (0, -1.8, -.6), nd + (0, -.7, -.1), nd + (0, .9, .1), nd + (0, 2.0, 0)], [3.0, 3.7, 3.6, 2.7], 12, M["jaune"]), 28), "head"))         # lien jaune
    for i in range(13):                                                               # la gerbe qui retombe du noeud
        a = -1.25 + 2.5 * i / 12
        l = 31 + g.uniform(-6, 5) - 5 * abs(a)
        b = nd + (math.sin(a) * 1.6, 1.4, .8 * math.cos(a * 2))
        P = [b, b + (math.sin(a) * 4.0, 4.4, 1.6 - abs(a)), b + (math.sin(a) * 7.0, 6.6, -5.5), b + (math.sin(a) * 9.5, 6.4 + .6 * math.cos(a), -l * .55), b + (math.sin(a) * 10.0 + g.uniform(-1, 1), 6.0 + g.uniform(-.6, 1.0), -l)]
        T += [tag(q, "hair", lambda P_: .25 * np.clip((E0[2] - P_[:, 2]) / 30, 0, 1)) for q in dread(P, 1.02, g, [(.72, "or_a")] if i in (2, 7) else ([(.60, "azur"), (.66, "jaune")] if i == 10 else None))]
    for s in (1, -1):                                                                 # les longues, devant les epaules
        for i in range(6):
            q = sur_crane(v, cap, [(s * .97, -.30 + .24 * i, .30 - .03 * i), (s * 1.0, -.24 + .26 * i, -.16)], .1, .8, n=3)
            l = (33 - 2.6 * i if s > 0 else 25 - 1.6 * i) + g.uniform(-2, 2)
            av = 1 - i / 5
            z = q[-1]
            P = np.vstack([q, [z + (s * 1.3, -.2, -4.0), A3(s * (9.4 + 1.4 * i), -7.6 + 3.2 * i, E0[2] - 14.5), A3(s * (10.2 + 2.1 * i), -15.8 * av + 3.0 * (1 - av) * 2.0, E0[2] - 21.5), A3(s * (9.8 + 2.3 * i) + g.uniform(-.8, .8), -17.4 * av + 4.5 * (1 - av) * 2.0, E0[2] - 6 - l)]])
            T += [tag(x, "hair", lambda P_: .20 * np.clip((E0[2] - 12 - P_[:, 2]) / 25, 0, 1)) for x in dread(P, 1.0, g, [(.80, "or_a"), (.85, "azur")] if i == 0 and s > 0 else ([(.70, "or_a")] if i in (1, 3) else None))]
    for i in range(7):                                                                # nuque
        a = (-1 + 2 * i / 6) * .95
        q = sur_crane(v, cap, [(math.sin(a), math.cos(a), -.05), (math.sin(a) * .95, math.cos(a), -.42)], .1, .8, n=3)
        l = 25 + g.uniform(-3, 4)
        z = q[-1]
        P = np.vstack([q, [z + (math.sin(a) * 1.2, 1.8, -4.5), z + (math.sin(a) * 3.0, 4.2, -11), z + (math.sin(a) * 4.0, 4.6, -l)]])
        T += [tag(x, "hair", .15) for x in dread(P, 1.0, g)]
    for i in range(15):                                                               # barbe courte, taillee, plus longue au menton
        a = (i - 7) / 7
        p = v.onto(v.nu, [e(a * 5.4, 0, -9.7 + 2.7 * a * a)], (0, -1, 0), .05)[0]
        l = 4.4 - 2.6 * abs(a) + g.uniform(-.4, .4)
        c = melange(GRIS[None], ARGENT, np.array([g.uniform(.2, .8)]))[0]
        T.append(tag(meche4([p + (0, .7, .9), p + (0, -.35, -.4), p + (a * .3, -.5, -l * .6), p + (a * .2, .3, -l)], 1.35 * g.uniform(.85, 1.15), c * .7, c * 1.25, 7, (.6, 1.05, .9, .5, .03), dehors=(a, -1, 0), ep=.5), "head"))
    for i, (dx, l, h) in enumerate(((2.2, 17, 8.5), (4.6, 14, 6.0), (3.4, 11, 10.5))):                    # trois plumes de faucon piquees dans le lien
        b = nd + (1.0 + .5 * i, .6, 1.4)
        f = unit(A3(.55 + .12 * i, .62, .70 - .22 * i))
        w_ = unit(np.cross(f, (0, 1, .2)))
        n_ = unit(np.cross(w_, f))
        t = np.linspace(0, 1, 13)
        W_ = np.interp(t, [0, .12, .45, .82, 1], [.15, 1.3, 1.9, 1.35, .05])
        C_ = b + f * (l * t)[:, None] - np.array((0, 0, 1.0)) * (3.2 * t ** 2)[:, None]
        V_ = np.stack([C_ - w_ * W_[:, None] - n_ * .30, C_ + n_ * .22, C_ + w_ * W_[:, None] * .8 - n_ * .30, C_ - n_ * .45], 1).reshape(-1, 3)
        o_ = mesh("plume", V_, [(4 * q + m, 4 * q + (m + 1) % 4, 4 * q + 4 + (m + 1) % 4, 4 * q + 4 + m) for q in range(12) for m in range(4)], M["crin"])
        bpy_normales(o_)
        tt = np.repeat(t, 4)
        cc = melange(np.tile(A3(.060, .210, .430), (len(V_), 1)), A3(.560, .520, .440), sstep(.55, .62, tt) - sstep(.80, .86, tt))
        T.append(tag(peint(net(o_, 20), cc * np.tile([.85, 1.25, .85, .7], 13)[:, None]), "head"))
    a = np.linspace(0, TAU, 13)
    for s in (1, -1):
        T.append(tag(net(tube(e(s * 8.1, 1.4, -4.1) + np.stack([0 * a, np.cos(a) * 1.25, np.sin(a) * 1.25], 1), .28, 6, M["or_a"]), 22), "head"))
    return v, T


def coudre(L, mat, periode, ou):
    """Raccorde le motif d'une etoffe fermee : nombre entier de motifs sur le tour, et la couture tourne du cote cache.
    ou(centre) -> direction ou ranger la couture (None : on n'y touche pas)."""
    nom = M[mat].name
    for o in L:
        me = o.data
        if "uvm" not in me.attributes or nom not in [m_.name for m_ in me.materials if m_]:
            continue
        U = np.empty(len(me.vertices) * 3, np.float32)
        me.attributes["uvm"].data.foreach_get("vector", U)
        U = U.reshape(-1, 3)
        P = getV(o)
        ok = np.abs(U).sum(1) > 1e-6                                                 # les tranches n'ont pas de repere : elles restent unies
        q = np.unique(np.round(U[ok, 0], 2))
        d = ou(P[ok].mean(0))
        if d is None or len(q) < 6:
            continue
        lu = float(q[-1] + (q[-1] - q[-2]))
        c0 = P[ok].mean(0)
        i = int(np.argmax([unit(P[ok & (np.abs(U[:, 0] - x) < .03)].mean(0) - c0) @ np.asarray(d, float) for x in q]))
        k = max(1, round(lu / periode)) * periode / lu
        x = (U[:, 0] - q[i]) % lu
        U[ok, 0] = (x * k + periode)[ok]
        me.attributes["uvm"].data.foreach_set("vector", U.ravel())


# ------------------------------------------------------------------ Le champion
def champion29():
    reset()
    rig("Manny")
    partition()
    carreaux()
    mats3(ciel=((.120, .335, .560), dict(soie=1)), azur=((.050, .180, .400), dict(soie=1)), marine=((.028, .055, .125), dict(soie=1)), jaune=((.760, .470, .055), dict(soie=1)), jaune2=((.760, .470, .055), dict(soie=1)), creme=((.600, .520, .390), dict(soie=1)), gilet=((.270, .085, .034), dict(soie=1)), culotte=((.115, .082, .066), dict(soie=1)), papier=((.600, .510, .360), dict(soie=1)),
          cuirb=((.175, .082, .038), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)), cuirf=((.085, .044, .028), dict(rough=.5, edge=1.7, scale=.07, ao=6, bump=.1, cavity=.9)),
          boisc=((.500, .290, .120), dict(rough=.38, streak=(1, 1, .15), edge=1.5, scale=.12, ao=5, bump=.06, cavity=.9)), boisf=((.240, .110, .046), dict(rough=.38, streak=(1, 1, .15), edge=1.7, scale=.12, ao=5, bump=.06, cavity=.9)), table=((.620, .420, .210), dict(rough=.42, streak=(1, 1, .10), edge=1.2, scale=.16, ao=5, bump=.05, cavity=.85)),
          corde_l=((1.0, .80, .26), dict(glow=1)))
    import armes
    armes.matieres()
    brode("ciel", "partition", 21.0, (.740, .600, .330), (2.0, 24.0), .25, .92, 3.0)
    brode("gilet", "tartan", 7.4, (.045, .120, .200), None, .0, .95)
    brode("gilet", "tartan2", 7.4, (.720, .520, .200), None, .0, .9)
    M["ciel"].diffuse_color, M["jaune"].diffuse_color, M["crin"].diffuse_color = (.22, .50, .78, 1), (.85, .60, .10, 1), (.35, .33, .33, 1)
    bd.PLANS.clear()
    bd.PLANS.update(ciel=8.0, jaune=5.0, creme=4.5, marine=5.5, culotte=6.0, cuirb=5.0)
    o = []
    k = Chair(o, "homme", {"chest": 1.06, "clav": 1.04, "neck": 1.06, "spine": 1.05, "upper": 1.03, "fore": 1.02, "mi": 1.02, "thigh": 1.02, "shin": 1.02})
    v, T = tete(k)
    log("tete")
    tv, D = k.vt, k.T
    # --- Chemise, echarpe jaune jetee par-dessus l'epaule
    q = k.peau(TRONC, lambda p: (p[:, 2] < 150) & (p[:, 2] > 124) & (np.abs(p[:, 0]) < 14) & (p[:, 1] < 4), "creme", nom="chemise")
    setV(q, getV(q) + getN(q) * .15)
    apply_mod(q, "DECIMATE", ratio=.25)
    o.append(tag(q, "auto"))
    for i, (z, rx, e, tl) in enumerate(((150.6, 10.8, 3.3, 2.2), (154.8, 9.6, 2.9, -1.4))):
        a = np.linspace(0, TAU, 48, endpoint=False)[None]
        c = np.linspace(0, TAU, 11)[:, None]
        f_ = 1 + .17 * pli(a * 5 + c * 1.0 + i) + .10 * np.sin(a * 3 + i)
        X = np.stack([np.sin(a) * (rx + np.cos(c) * e * f_), .4 - np.cos(a) * (rx * 1.02 + np.cos(c) * e * f_) - 1.8 * np.cos(a) * (i == 0), z + tl * np.cos(a) + np.sin(c) * e * 1.02 * f_ - 2.0 * (np.cos(a) > 0) * np.cos(a)], 2)
        T.append(tag(coque(X[::-1], "jaune", None, (0, .4, z), .3, .3, .1, .1, 0, 48, 10, True, (0, 0, 0, 0)), "neck"))
    f = lambda u, w: (5.6 + 1.6 * w + (u * 2 - 1) * (3.4 + 2.3 * w), -15.4 - 5.2 * np.sin(np.clip(w * 2.4, 0, 1.9)) + .9 * pli(u * 8 + 1.2 * w), 150.5 - 25 * w - 4 * (1 - u) * w)
    o.append(pan(f, "jaune2", "creme", 18, 25, .8, .9, (0, 20, 135), "chest", .0, (0, 0, 1, 0), None, None, 16, 16))
    for i in range(6):
        p = np.array([float(x) for x in f(np.array((i + .5) / 6), np.array(1.0))])
        o.append(tag(net(tube([p, p + (.1, -.2, -2.0), p + (0, .3, -4.0 - (i % 2))], [.42, .55, .12], 5, M["jaune"]), 24), "chest"))
    f = lambda u, w: (12.5 + 6.5 * w + (u * 2 - 1) * (3.4 + 2.4 * w), 11.0 + 13.0 * w ** .8 + 1.1 * pli(u * 9 + 3 * w), 152.0 + 3.0 * np.sin(w * PI) - 48 * w ** 1.5 + 3 * (u - .5) * w)
    o.append(pan(f, "jaune2", "creme", 22, 25, .7, .9, (0, -10, 130), "cape", .5, (0, 0, 1, 0), None, None, 16, 20))
    for w0, fx in ((1.0, f), ):
        for i in range(8):                                                           # franges
            p = np.array([float(x) for x in fx(np.array((i + .5) / 8), np.array(w0))])
            o.append(tag(net(tube([p, p + (.2, .6, -2.4), p + (0, .5, -5.0 - (i % 2))], [.42, .55, .12], 5, M["jaune"]), 24), "cape", .5))
    # --- Gilet a carreaux
    n, m = 14, 40
    w, u = np.linspace(0, 1, n)[:, None], np.linspace(-1, 1, m)[None]
    zt = 142 + 5.0 * np.abs(u) ** .8 - 13.0 * np.exp(-(u / .17) ** 2)
    zb = 96.5 - 5.5 * np.exp(-((np.abs(u) - .20) / .13) ** 2)
    Z = zt + (zb - zt) * w
    G = enroule(tv, D, (0, -1, 70), (0, -1, 170), u * 1.6, (Z - 70) / 100, 1.5, 34, .9)
    o.append(tag(coque(G, "gilet", "or_a", (0, -1, 122), .6, .6, .26, .16, -.4, 40, 16, False, (1, 1, 0, 0), fil=(.5, .3), angle=24), "belly"))
    for z in (127, 120, 113, 106, 99.5):
        p = tv.onto(D, [(0, 0, z)], (0, -1, 0), 2.4)[0]
        o.append(tag(net(H.blob(tuple(p), (1.15, .85, 1.15), "or_a", sub=2), 25), "belly"))
    P = tv.onto(D, [(1.0, 0, 111), (3.6, 0, 107.6), (7.0, 0, 108.2), (9.6, 0, 111.0)], (0, -1, 0), 2.6)                       # chaine et diapason
    o.append(tag(net(tube(spline(P, 14), [.30] * 14, 5, M["or_a"]), 24), "belly"))
    # --- Grand manteau bleu ciel
    ch = dechire(20, 9, (0, 2.0), 2)
    tr, tl = lambda z: -np.interp(z, [26, 80, 100, 128, 150], [.72, .60, .70, .78, .60]), lambda z: np.interp(z, [26, 80, 100, 128, 150], [.95, .74, .78, .84, .62])
    q, G = manteau(D, tv, 150.5, 29, tr, tl, "ciel", "or_a", "marine", 2.0, (12, 22), 8, 3.0, lambda u: ch(u) * .6 - 5 * np.exp(-((u - .5) / .2) ** 2), seed=11, bord=1.0, taille=101, ep=1.0)
    o.append(q)
    for bord_, larg in ((0, 8), (-1, 8)):                                             # larges revers marine a boutons
        Q = (G[:21, :larg + 1] if bord_ == 0 else G[:21, -larg - 1:][:, ::-1])[:, ::-1]
        d = unit((Q - (0, -1, 0)) * (1, 1, 0))
        t_, w_ = np.linspace(0, 1, larg + 1)[None, :, None], np.linspace(0, 1, 21)[:, None, None]
        Q = Q[:, -1:] + (Q - Q[:, -1:]) * (1.30 * np.sin(np.clip(w_ * .98 + .10, 0, 1) * PI) ** .45)
        Q = Q + d * (1.7 + 1.5 * np.sin(t_ * PI * .65))
        o.append(tag(coque(Q, "marine", "or_a", (0, -1, 130), .6, .6, .24, .16, -.4, 9, 18, False, (0, 1, 1, 1), True, angle=26), "chest"))
        for i in (9, 13, 17):
            p = G[i, 11] if bord_ == 0 else G[i, -12]
            o.append(tag(net(H.blob(tuple(p + unit((p - (0, -1, p[2])) * (1, 1, 0)) * 1.1), (1.25, 1.25, 1.25), "or_a", sub=2), 25), "chest"))
    for s in (1, -1):                                                                 # martingale et boutons dans le dos
        q = tv.onto(D, [(s * 5.0, 0, 104)], (0, 1, 0), 5.4)[0]
        o.append(tag(net(H.blob(tuple(q), (1.3, .9, 1.3), "or_a", sub=2), 25), "belly"))
    for s, a0 in ((1, 1.42), (-1, -1.30)):                                            # rabats de poche galonnes
        ix = int(np.argmin(np.abs(np.arctan2(G[24, :, 0], -(G[24, :, 1] + 1)) - a0)))
        jz = int(np.argmin(np.abs(G[:, ix, 2] - 88)))
        c_ = G[jz, ix]
        nn = unit((c_ - (0, -1, c_[2])) * (1, 1, 0))
        e1 = unit(np.cross((0, 0, 1), nn))
        U_, W_ = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 5))
        Q = c_ + nn * 3.0 + e1 * (U_ * 6.2)[..., None] + np.array((0, 0, 1.0)) * (-W_ * (5.2 + 1.8 * (1 - np.abs(U_))))[..., None] + nn * (W_ * 1.6 - .06 * (U_ * 6.2) ** 2 * .6)[..., None]
        o.append(tag(coque(Q, "marine", "or_a", tuple(c_ - nn * 30), .7, .6, .24, .16, -.6, 10, 6, False, (0, 1, 1, 1), True, angle=24), "cape", .12))
        o.append(tag(net(H.blob(tuple(c_ + nn * 5.2 - (0, 0, 4.4)), (1.2, 1.2, 1.2), "or_a", sub=2), 25), "cape", .12))
    G2 = enroule(tv, D, (0, -1.2, 70), (0, -1.2, 160), PI + np.linspace(-.42, .42, 14)[None], (104 + np.linspace(2.0, -2.0, 4)[:, None] - 70) / 90, 4.6, 34, 1.4)
    o.append(tag(coque(G2, "marine", "or_a", (0, -1, 104), .6, .45, .2, .12, -.3, 14, 4, False, (1, 1, 1, 1), angle=24), "belly"))
    # --- Pelerine courte sur les epaules, fendue devant, portee par-dessus les manches
    def pele(u, w):
        a = .62 + (TAU - 1.24) * u
        s_, c_ = np.sin(a), np.cos(a)
        e_ = np.interp(w, [0, .30, .58, .80, 1], [0, .46, .80, .95, 1.02])
        X_ = s_ * (10.4 + 19.6 * e_)
        Y_ = .6 - c_ * (9.4 + 10.2 * e_)
        z_ = 152.6 - 1.0 * w - np.interp(w, [0, .3, .58, .80, 1], [0, .6, 5.2, 13.0, 21.5]) * (.82 + .18 * np.abs(s_)) - 5.0 * (1 - np.abs(s_)) ** 1.5 * np.clip(w * 2.4, 0, 1)
        r_ = 1 + .030 * pli(a * 11) * w
        return X_ * r_, Y_ * r_, z_
    o.append(tag(coque(grille(pele, 16, 90), "ciel", "or_a", (0, 0, 130), 1.0, .9, .26, .16, 0, 76, 14, False, (0, 1, 1, 1), True, doublure="marine", angle=28), "poncho"))
    for i in range(15):                                                               # petits glands jaunes au bord de la pelerine
        p = np.array([float(x) for x in pele(np.array(.05 + .90 * i / 14), np.array(1.0))])
        o += [tag(q, "poncho") for q in gland(p + (0, 0, -.4), 4.6, "jaune", "or_a", .75)]
    # --- Manches, parements marine, gants sans doigts
    k.membre(fourreau(k.c + (k.b - k.c) * .26, k.a, (0, .84), ([0, .10, .36, .55, .75, .84], [6.6, 7.0, 7.4, 8.0, 8.2, 7.6]), "ciel", None, 5, .7, 28, 44, fronce=((.38, .12, 30, .8), (.62, .10, 34, .6)), seed=5, nv=24), "auto")
    a_, b_ = k.c + (k.b - k.c) * .16, k.c + (k.b - k.c) * .58
    k.membre(fourreau(b_, a_, (0, 1), ([0, .12, 1], [7.8, 8.4, 9.8]), "marine", "or_a", 0, 0, 12, 36, .6, .9, (1, 1), dos=True, nv=10), "lowerarm_l")
    d_, f_, l_ = repere(k.b, k.c)
    for t0 in (.52, .66, .78):
        p = k.b + (k.c - k.b) * t0 + unit(A3(.75, -.6, .2)) * 9.0
        k.membre(net(H.blob(tuple(p), (1.0, 1.0, 1.0), "or_a", sub=2), 25), "lowerarm_l")
    k.membre(fourreau(k.c + (k.b - k.c) * .02, b_, (0, .5), ([0, .10, .5], [5.0, 4.6, 5.2]), "creme", None, 7, .5, 10, 40, fronce=((.25, .12, 30, .5),), seed=8, nv=8), "lowerarm_l")
    for c_, t in ((1, "hand_l"), (-1, "hand_r")):
        q = k.peau(MAIN, lambda p, c_=c_: p[:, 0] * c_ > 0, teint=TEINT, nom="main")
        apply_mod(q, "DECIMATE", ratio=.6)
        o.append(tag(net(q, 24), t))
    for t_, mt in ((-.10, "or_a"), (-.16, "azur")):                                         # bracelets
        k.membre(fourreau(k.c, k.c + (k.c - k.b) * .2, (-t_ - .04, -t_ + .10), ([-t_ - .04, -t_ + .10], [4.5, 4.7]), mt, None, 0, 0, 4, 24, .5, .3, (1, 1), nv=3), "hand_l", "r")
    # --- Ceinture, etui a flutes, sacoche
    o.append(bague(tv, D, 97.5, 2.4, .8, .4, "cuirf", "or_a", 1.9, .8, t="pelvis", bord=.4))
    p = tv.onto(D, [(0, 0, 97.5)], (0, -1, 0), 3.2)[0]
    o += [tag(x, "pelvis") for x in boucle4(p, (0, -1, 0), (1, 0, 0), 2.8, 3.4, "or_a", .5)]
    for i, (dx, l, mt) in enumerate(((0, 15, "boisc"), (2.4, 19, "boisf"), (4.6, 13, "or_a"))):          # flute de Pan pendue a droite
        q = A3(-15.8, -9.0 + dx, 92)
        o.append(tag(net(tube([q + (0, 0, 2), q + (0, 0, 1.2), q + (0, 0, -l + 1), q + (0, 0, -l)], [1.05, 1.25, 1.25, 1.05], 8, M[mt]), 25), "pelvis", .1))
    o.append(tag(net(poutre([(-16.4, -10.4, 88), (-16.4, -6.6, 88), (-16.4, -2.6, 88)], [.8], [.45], "cuirf", (1, 0, 0), 4, 8, 4, 22), 22), "pelvis", .1))
    # --- Etui de partitions en travers du dos
    A_, B_ = A3(-15.5, 20.5, 111), A3(9.0, 21.5, 150)
    d = unit(B_ - A_)
    L_ = np.linalg.norm(B_ - A_)
    o.append(tag(net(tube([A_ - d * .6, A_, A_ + d * 1.5, A_ + d * L_ * .5, B_ - d * 1.5, B_], [2.6, 4.2, 4.6, 4.5, 4.6, 4.3], 14, M["cuirb"]), 26), "chest"))
    for t0 in (.05, .30, .72, .96):
        c = A_ + d * L_ * t0
        o.append(tag(net(tube([c - d * 1.0, c - d * .5, c + d * .5, c + d * 1.0], [4.5, 5.0, 5.0, 4.5], 14, M["or_a" if t0 in (.05, .96) else "cuirf"]), 26), "chest"))
    e1 = unit(np.cross(d, (0, 1, 0)))
    e2 = np.cross(d, e1)
    for i, (x, y, l, r_) in enumerate(((0, 0, 11, 1.7), (2.2, 1.0, 7.5, 1.4), (-2.2, .8, 8.5, 1.5), (.4, -2.3, 6.0, 1.3), (.2, 2.4, 9.0, 1.2))):   # rouleaux
        c = B_ + e1 * x + e2 * y
        dd = unit(d + e1 * x * .035 + e2 * y * .035)
        o.append(tag(net(tube([c - d * 2, c + dd * l, c + dd * l, c + dd * (l - 2.5)], [r_, r_, r_ * .62, r_ * .50], 10, M["papier"]), 26), "chest"))
        if i < 3:
            q = c + dd * l * .55
            o.append(tag(net(tube([q - dd * .5, q + dd * .5], [r_ * 1.18, r_ * 1.18], 10, M["azur" if i == 0 else "jaune"]), 26), "chest"))
    for t0, sg in ((.30, 1), (.72, 1)):                                                # deux attaches cousues sur la pelerine
        c = A_ + d * L_ * t0
        for s in (1, -1):
            o.append(tag(net(poutre([c + e1 * s * 4.6 - (0, .5, 0), c + e1 * s * 6.6 - (0, 3.0, 0), c + e1 * s * 8.4 - (0, 5.2, 0)], [1.1], [.45], "cuirf", tuple(d), 4, 8, 5, 22), 22), "chest"))
    # --- Culotte, bottes de voyage a revers
    k.membre(fourreau(k.g + (0, 0, -9), k.h + (.4, 0, 0), (0, 1), ([0, .06, .16, .30, .62, 1], [6.2, 6.6, 7.6, 8.8, 10.0, 10.2]), "culotte", None, 5, .7, 28, 52, fronce=((.16, .07, 46, .9), (.84, .10, 34, .7)), seed=3, nv=26))
    F = chausse(k, "cuirb", "sombre", 40, 0, 1.02)
    k.membre(fourreau(k.p, k.g, (.66, .92), ([.66, .80, .92], [9.4, 9.0, 7.8]), "cuirf", "or_a", 3, .35, 10, 42, .7, .7, (1, 0), dos=True, seed=9, nv=9), "calf_l")
    sangles_nettes(k, F, (12, 19, 26), "cuirf", "or_a", 1.0)
    vj = k.vj
    k.membre(tailler(plaque(vj, F, .1, 1.3, np.maximum(vj.Z - 2.6, .02 - vj.Z), "sombre", 1500, .3), 3.0, .6), "foot_l")
    k.membre(tailler(plaque(vj, F, .35, 1.0, np.maximum(np.maximum(vj.Y + 13.0 + .5 * vj.Z, vj.Z - 6.5), 1.6 - vj.Z), "cuirf", 1300, .3), 2.4, .5), "foot_l")
    for z in (12, 19, 26):
        p = vj.onto(F, [(30, -4.0, z)], (1, 0, 0), 1.0)[0]
        k.membre(net(H.blob(tuple(p), (.7, 1.2, 1.2), "or_a", sub=2), 25), "calf_l")
    o += harpe()
    coudre(o, "ciel", 21.0, lambda c: (0, .3, -1) if 24 < abs(c[0]) < 46 else None)             # les manches seulement : couture dessous
    log("corps")
    return o, T


if __name__ == "__main__":
    principal(globals())
