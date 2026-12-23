"""Kahiko, le Volcan Endormi : un homme de basalte, orgues sur l'epaule, fumee pour cheveux, braise dans les tatouages (voir CHAMPIONS_60.md, numero 75).

Lancer : pool.ps1 -Max 2 'h_kahiko:croquis75' | 'h_kahiko:champion75' | 'h_kahiko:arme75'
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from h_hilda import *
import h_hilda as HH
from anatomie import niveau
from h_cheneval import bande, cellules, peint
from h_nerys import cadre_, tourne
from h_olga import rayons
from h_theodule import dans, plein

brancher(sys.modules[__name__])
armes.coque = bd.coque

BAS, CLAIR, CENDRE, BRULE, FEU = A3(.052, .055, .076), A3(.190, .200, .240), A3(.300, .300, .315), A3(.150, .040, .024), A3(1.0, .17, .014)
FUM, FUMC = A3(.150, .135, .160), A3(.640, .610, .630)


# ------------------------------------------------------------------ Matieres
def tapa_():
    """Etoffe d'ecorce battue : triangles, chevrons et points, comme des vagues."""
    y, x = xy()[:2]
    pl = lambda d, e=.010: np.clip(.5 - d / e, 0, 1)
    A = 0 * x
    u = (x * 4) % 1
    A = np.maximum(A, pl(np.maximum(np.abs(u - .5) - (y - .05) * 1.5, y - .30)) * (y > .05))
    A = np.maximum(A, pl(np.abs(y - .35) - .012))
    v = np.abs((x * 4 + .5) % 1 - .5) * .28
    for c in (.42, .50, .58):
        A = np.maximum(A, pl(np.abs(y - c - v) - .018))
    A = np.maximum(A, pl(np.abs(y - .80) - .012))
    A = np.maximum(A, pl(np.hypot(((x * 8) % 1 - .5) / 8, y - .87) - .024))
    A = np.maximum(A, pl(np.abs(y - .94) - .012))
    return A


def matieres_kahiko():
    mats3(tapa=((.430, .310, .190), dict(soie=1, lo=.6, hi=1.4)), tapab=((.180, .095, .052), dict(soie=1)), fibre=((.300, .200, .105), dict(soie=1)), eclat=((1, 1, 1), dict(glow=1)))
    N = dict(genre=None)
    mk("os_", (.560, .510, .410), .5, .0, lo=.5, hi=1.45, edge=1.5, scale=.08, ao=5, bump=.10, cavity=.95, **N)
    braise_("lave", (1.0, .125, .008))
    braise_("braise", (1.0, .135, .010))
    braise_("vif", (1.0, .42, .09))
    image_motif("tapa_k", tapa_())
    brode("tapa", "tapa_k", 9.0, (.105, .042, .024), None, .0, .85)
    for n_, c_ in (("lave", (1.0, .36, .06)), ("braise", (1.0, .50, .12)), ("vif", (1, .85, .5)), ("os_", (.72, .68, .58))):
        M[n_].diffuse_color = (*c_, 1)
    M["crin"].diffuse_color = (.10, .09, .10, 1)


# ------------------------------------------------------------------ La pierre
def bruits(P, s=1.0, g=0.0):
    P = np.asarray(P, float) / s
    return .5 + .25 * (np.sin(P @ A3(.31, .22, .17) + g) + np.sin(P @ A3(-.19, .33, .25) + 2.1 * g + 1))


class Roche:
    """Dalles de basalte : cellules irregulieres, fentes qui s'effacent par endroits, chaud(P) = profondeur des fentes ouvertes sur la lave."""
    def __init__(s, taille=9.0, chaud=None, lisse=None, graine=1, etire=(1, 1, 1), perdu=.55):
        s.t, s.h, s.li, s.g, s.et, s.pe = taille, chaud or (lambda P: 0 * P[:, 0]), lisse or (lambda P: 0 * P[:, 0]), graine, A3(*etire), perdu

    def __call__(s, P):
        P = np.asarray(P, float)
        Q = P / (s.t * s.et) + .16 * np.sin(P[:, [1, 2, 0]] * .33 + s.g) + s.g * 7.3
        e, r, _ = cellules(Q)
        e = e + s.pe * sstep(.42, .66, bruits(P, .55, s.g)) + .9 * np.clip(s.li(P), 0, 1)
        return e, r, np.clip(s.h(P), 0, 1)


def croute(v, D, ro, reg, faces, ep=4.0, relief=2.0, creux=1.35, trou=2.6, taille=3.0, force=.62, seed=1, dedans=1.7, lave=2200, clair=1.0):
    """La peau de pierre, et la lave qui se devine dessous. Renvoie (pierre, lave)."""
    I, P = bande(v, D, 6)
    e, r, h = ro(P)
    f = 1 - sstep(.02, .17, e)
    li = np.clip(ro.li(P), 0, 1)
    d = D[I] + f * (creux + trou * h) - relief * (r - .5) * (1 - li)
    S = np.full(v.n, 9., np.float32)
    R = reg(P)
    S[I] = np.maximum(np.maximum(d, -(D[I] + ep)), R)
    o = v.mesh(S, M["crin"], faces)
    tailler(o, taille, force, 16, seed)
    peint_pierre(o, ro, clair)
    L = [net(o, 15)]
    if lave:
        S = np.full(v.n, 9., np.float32)
        S[I] = np.maximum(np.maximum(D[I] + dedans, -(D[I] + dedans + 1.6)), R + .6)
        L.append(net(v.mesh(S, M["lave"], lave), 0))
    return L


def peint_pierre(o, ro=None, clair=1.0, chaleur=None):
    P, N = getV(o), getN(o)
    if ro is None:
        e, r, h = np.full(len(P), 1.0), bruits(P, .4, 2), 0 * P[:, 0]
    else:
        e, r, h = ro(P)
    if chaleur is not None:
        h = np.clip(chaleur(P), 0, 1)
        e = 1 - h
    c = BAS * clair * (.70 + .75 * r)[:, None]
    c = melange(c, CLAIR * clair, sstep(.10, .24, e) * sstep(.55, .28, e) * .62)          # aretes ebrechees
    c = melange(c, CENDRE, sstep(.35, .95, N[:, 2]) * .42 * (.5 + bruits(P, .35, 5)))       # cendre posee dessus
    if ro is not None:
        c = melange(c, BAS * .22, sstep(.13, .03, e) * .92)                              # le fond des fentes
    c = melange(c, BRULE, h * sstep(.34, .10, e) * .75)
    k = h * sstep(.15, .05, e)
    c = melange(c, FEU, k)
    return peint(o, c, k * .85)


def prisme(p, d, r, h, seed=0, clair=1.0, chaud=1.0, pied=2.0, seg=6):
    """Une orgue de basalte : colonne a pans, tete cassee de biais, pied qui rougeoie."""
    g = np.random.default_rng(seed)
    q = lathe([(r * .92, -pied), (r, 0), (r * .98, h - .55), (r * .82, h), (.02, h + .12)], seg, M["crin"], "orgue")
    V = getV(q)
    b = g.uniform(0, TAU)
    V[:, 2] += (V[:, 2] > h * .7) * (V[:, 0] * math.cos(b) + V[:, 1] * math.sin(b)) * g.uniform(.10, .35)
    z = V[:, 2].copy()
    an = g.uniform(0, TAU)
    V = np.stack([V[:, 0] * math.cos(an) - V[:, 1] * math.sin(an), V[:, 0] * math.sin(an) + V[:, 1] * math.cos(an), V[:, 2]], 1)
    setV(q, V)
    rr = np.hypot(V[:, 0], V[:, 1]) / r
    c = np.tile(BAS * clair * g.uniform(.75, 1.7), (len(V), 1))
    c = melange(c, CLAIR * clair * g.uniform(.9, 1.5), sstep(h * .75, h, z) * .75)
    c = melange(c, BAS * 1.3, (z > h * .8) * (rr < .3) * .6)
    k = chaud * sstep(min(h * .20, 1.6), -pied * .2, z)
    c = melange(melange(c, BRULE, sstep(min(h * .42, 3.6), 0, z) * chaud * .75), FEU, k)
    peint(q, c, k * .8)
    dans([q], p, unit(d))
    return net(q, 14)


def feuille(p, d, L, w, haut, c, seed=0, tombe=.35):
    """Longue feuille souple, nervure et pointe roussie."""
    g = np.random.default_rng(seed)
    p, d, h = A3(*p), unit(d), unit(haut)
    s = unit(np.cross(d, h))
    P = [p, p + d * L * .30 + h * L * .07, p + d * L * .65 + h * L * .05 + s * g.uniform(-.06, .06) * L, p + d * L * .97 - h * L * .06 * tombe + s * g.uniform(-.14, .14) * L]
    c = np.asarray(c, float) * g.uniform(.75, 1.3)
    return meche4(P, w, c, melange(c[None] * 1.5, A3(.360, .150, .045)[None], np.array([g.uniform(.1, .9)]))[0], 8, (.35, .85, 1, .85, .45, .03), dehors=tuple(h), ep=.16, vrille=g.uniform(-.35, .35))


def tatou(v, D, a, b, formes, mat="braise", off=.75, m=5, n=3, far=26.0):
    """Tatouages : formes = [(bord A, bord B)] en (angle, position) ; chaque forme est un petit pan colle a la pierre."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    K = len(formes)
    TH, T = np.zeros((K * n, m)), np.zeros((K * n, m))
    w = np.linspace(0, 1, n)[:, None]
    for i, (A, B_) in enumerate(formes):
        A, B_ = (np.array([[np.interp(x, np.linspace(0, 1, len(q)), [y[k] for y in q]) for k in (0, 1)] for x in np.linspace(0, 1, m)]) for q in (A, B_))
        G = A[None] * (1 - w[..., None]) + B_[None] * w[..., None]
        TH[i * n:(i + 1) * n], T[i * n:(i + 1) * n] = G[..., 0], G[..., 1]
    G = enroule(v, D, a, b, TH, T, off, far, 0)
    C = a + (b - a) * T[..., None]
    V, F = G.reshape(-1, 3), []
    for i in range(K):
        o_ = i * n * m
        nn = np.cross(G[i * n, m - 1] - G[i * n, 0], G[i * n + n - 1, m // 2] - G[i * n, 0])
        s = nn @ (G[i * n + 1, m // 2] - C[i * n + 1, m // 2]) > 0
        for x in range(n - 1):
            for y in range(m - 1):
                q = [o_ + x * m + y, o_ + x * m + y + 1, o_ + (x + 1) * m + y + 1, o_ + (x + 1) * m + y]
                F.append(tuple(q if s else q[::-1]))
    return net(mesh("tatou", V, F, M[mat]), 0)


def frise(t0, nb, h, th0=-PI, th1=PI, genre="dents", lg=100.0):
    """Une rangee de motifs autour d'un membre. h en cm, lg = longueur de l'axe."""
    F, L = [], (th1 - th0) / nb
    h = h / lg
    for i in range(nb):
        x0, x1 = th0 + i * L, th0 + (i + 1) * L
        xm, e = (x0 + x1) / 2, L * .08
        if genre == "dents":
            F.append(([(x0 + e, t0), (x1 - e, t0)], [(xm, t0 + h), (xm + .001, t0 + h)]))
        elif genre == "trait":
            F.append(([(x0, t0), (x1, t0)], [(x0, t0 + h), (x1, t0 + h)]))
        elif genre == "losange":
            F.append(([(x0 + 2 * e, t0), (xm, t0 + h), (x1 - 2 * e, t0)], [(x0 + 2 * e, t0), (xm, t0 - h), (x1 - 2 * e, t0)]))
        elif genre == "vague":
            F.append(([(x0, t0), (xm, t0 + h), (x1, t0)], [(x0, t0 + h * .45), (xm, t0 + h * 1.55), (x1, t0 + h * .45)]))
    return F


# ------------------------------------------------------------------ Les poings
def poing_local(seed=1):
    """Poing de basalte. X = avant-bras vers les phalanges, Y = le dos, Z = le pouce ; poignet a l'origine."""
    Z, R = (8.6, 3.0, -2.7, -8.0), (2.95, 3.05, 2.95, 2.6)
    v = Vol((-12, -14, -16), (24, 15, 19), .42)
    w = v.new()
    w.add(limb([(-9, 0, 0), (-3, 0, 0), (3, .6, 0)], [8.6, 9.2, 9.0], 3))
    w.add(box((5.0, 1.0, 0), (6.2, 6.6, 10.6), 2.4), 2.0)
    for z, r in zip(Z, R):
        w.add(box((12.4, 3.4, z), (5.4, 3.7, r), 1.0), .15)
        w.add(box((16.6, -2.4, z), (3.1, 5.0, r * .97), 1.0), .1)
        w.add(box((11.6, -6.6, z * .97), (4.6, 2.9, r * .92), .9), .1)
    for z in (5.85, .15, -5.4):                                                    # entre les doigts, jusqu'a la braise
        w.sub(box((15.0, .5, z), (6.5, 13, .32), .1), .5)
    w.sub(box((13.8, -.2, 0), (.35, 8.5, 12.5), .1), .5)
    w.add(limb([(-1.0, -3.0, 9.0), (6.5, -5.2, 13.0), (13.0, -8.2, 10.8), (17.6, -9.8, 5.0)], [4.6, 4.3, 3.7, 2.9], 3), .3)
    D = w.D
    chaud = lambda P: sstep(1.5, .5, np.min(np.abs(P[:, 2][:, None] - A3(5.85, .15, -5.4)[None]), 1)) * sstep(7.5, 10, P[:, 0]) * (np.abs(P[:, 2]) < 11) * sstep(-9, -7, P[:, 1]) + sstep(1.2, .4, np.abs(P[:, 0] - 13.8)) * (np.abs(P[:, 2]) < 11.5) * (P[:, 0] > 9) * (P[:, 1] > -6)
    ro = Roche(8.0, lambda P: 0 * P[:, 0], lambda P: sstep(7, 11, P[:, 0]), seed, perdu=.4)
    I, P = bande(v, D, 4)
    e, r, _ = ro(P)
    S = D.copy()
    S[I] += ((1 - sstep(.02, .17, e)) * 1.0 - .9 * (r - .5) * (1 - ro.li(P))).astype(np.float32)
    o = v.mesh(S.astype(np.float32), M["crin"], 7600)
    tailler(o, 3.0, .75, 14, seed)
    P = getV(o)
    peint_pierre(o, ro, 1.12)
    c = HH_col(o)
    h = np.clip(chaud(P), 0, 1)
    c = melange(melange(c, BRULE, sstep(.1, .5, h) * .8), FEU, sstep(.35, .9, h))
    c = melange(c, CLAIR * 1.2, sstep(16.0, 19.0, P[:, 0]) * .45 * (1 - h))                # phalanges usees
    peint(o, c, sstep(.4, .95, h) * .9)
    L = [net(o, 15)]
    q = v.new()
    q.add(box((11.3, -.8, -.2), (6.2, 5.6, 9.5), 1.5))
    L.append(net(v.mesh(q.D, M["lave"], 700), 0))
    g = np.random.default_rng(seed)
    for i, (z, r) in enumerate(zip(Z, R)):                                          # une orgue par phalange
        L.append(prisme(A3(15.2, 5.6, z), (.62, .80, .02 * z), r * .86, 3.2 + g.uniform(-.4, .8), seed * 10 + i, 1.35, .55, 2.5))
    return L


def HH_col(o):
    a = np.empty(len(o.data.vertices) * 4, np.float32)
    o.data.attributes["peint"].data.foreach_get("color", a)
    return a.reshape(-1, 4)[:, :3].astype(float)


def orgues_bras(seed=1):
    """Gerbe d'orgues sur le dos de l'avant-bras, couchees vers le coude. Meme repere que le poing."""
    g = np.random.default_rng(seed)
    L = []
    for i, x in enumerate((-3.5, -7.5, -11.5, -15.5, -19.0)):
        nb = (4, 5, 4, 3, 2)[i]
        for k in range(nb):
            b = (k - (nb - 1) / 2) * .46 + .12 * (i % 2)
            n = A3(0, math.cos(b), math.sin(b))
            r = 2.25 - .13 * i
            L.append(prisme(A3(x, 0, 0) + n * 6.6, n * .74 + A3(-.68, 0, 0), r, (9.5, 10.5, 9.0, 7.5, 6.0)[i] * (1 - .16 * abs(b)) * g.uniform(.8, 1.2), seed * 40 + i * 7 + k, 1.1, .9, 3.0))
    return L


def poings75():
    """Pour la vue d'arme : le poing droit et sa gerbe d'orgues, debout."""
    L = poing_local(3) + orgues_bras(3)
    v = Vol((-26, -12, -12), (0, 12, 12), .5)
    ro = Roche(7.0, lambda P: .9 * sstep(-16, -6, P[:, 0]), None, 4)
    L += croute(v, v.full(limb([(-30, 0, 0), (-14, 0, 0), (2, 0, 0)], [7.0, 8.2, 8.4], 3)), ro, lambda P: np.maximum(P[:, 0] + 2, -P[:, 0] - 25), 3000)
    for q in L:
        P = getV(q)
        setV(q, np.stack([P[:, 2] * -1, P[:, 1] * -1, P[:, 0]], 1) + (0, 0, 10))
    return L


# ------------------------------------------------------------------ La tete
def tete_kahiko(k):
    sombre = A3(.040, .034, .042)
    v, T = tete4(k, tuple(BAS * 1.75), dict(menton=(.55, -.90, -.55), menton2=(.80, -.60, -.55), angle=(1.35, .10, -.55), arcade=(.10, -.75, -.42), racine=(.40, -.10, 0), nez=(.10, -.35, -.10), base_nez=(.10, -.15, 0), aile=(.85, -.20, .05), pommette=(.70, -.45, .05), joue=(.20, .20, 0), bouche=(.35, -.10, 0), levre=(.10, -.30, .05), coin_ext=(.05, 0, -.30)), 13500, 1.06,
                 iris=(1.0, .24, .02), iris_g=(1.0, .24, .02), brillant=2, sourcil=tuple(sombre), poil=tuple(sombre), barbe=0, fronce=.25, levres=(.150, .095, .095), epais=.4, regard=(0, -.08),
                 marques=[([(4.5, 6.4), (4.3, 4.6), (4.2, 2.9)], [.02, .20, .02], (1.0, .20, .02), 1, False, .9), ([(4.2, -2.3), (4.5, -3.8), (5.2, -5.8)], [.02, .20, .02], (1.0, .20, .02), 1, False, .9),
                          ([(5.6, 5.2), (5.5, 4.0), (5.4, 2.9)], [.02, .13, .02], (1.0, .20, .02), 1, False, .9), ([(5.5, -1.9), (5.8, -3.2), (6.3, -4.8)], [.02, .13, .02], (1.0, .20, .02), 1, False, .9),
                          ([(0, 6.6), (0, 4.8), (0, 3.4)], [.02, .20, .02], (1.0, .20, .02), 1, False, .9), ([(1.1, 6.2), (1.0, 5.0), (.7, 3.9)], [.02, .11, .02], (1.0, .20, .02), 1, True, .9)])
    garde = lambda P: np.clip(np.exp(-(((np.abs(P[:, 0]) - 3.4) / 2.3) ** 2 + ((P[:, 2] - E0[2]) / 1.5) ** 2)) * 1.6 * (P[:, 1] < E0[1] - 3), 0, 1)
    tailler(T[1], 2.5, .80, 15, 4, garde)
    P = getV(T[1])
    P[:, :2] *= (1 - .25 * sstep(156, 149, P[:, 2]))[:, None]
    setV(T[1], P)
    g = np.random.default_rng(75)
    # Arcades : deux blocs lourds, un peu tombants
    for s in (1, -1):
        for i, (x, z, r) in enumerate(((1.7, 1.75, 1.15), (3.5, 2.15, 1.35), (5.3, 1.75, 1.15))):
            c0 = E0 + (s * x, 2, z)
            y = rayons(v, v.D, c0, (0, -1, 0), 0, 14)
            q = net(H.blob(tuple(c0 - (0, y - .15, 0)), (r, .85, .72), "crin", sub=2), 15)
            tailler(q, 1.5, .9, 14, i)
            T.append(tag(peint_pierre(q, None, .95), "head"))
    # Barbe d'orgues
    c0 = E0 + (0, .5, -4.2)
    for lay, (nb, e_, l0, r0) in enumerate(((13, -.62, 3.6, 1.22), (11, -.95, 5.8, 1.32), (6, -1.35, 7.4, 1.35))):
        for i in range(nb):
            a = (-1.30 + 2.60 * (i + .5) / nb) * (1, .92, .62)[lay]
            n_ = unit(A3(math.sin(a), -math.cos(a), e_))
            p = c0 + n_ * rayons(v, v.D, c0, n_, 0, 16)
            d = unit(n_ * (.42, .30, .20)[lay] + A3(0, -.10, -1))
            l = l0 * (1 - .42 * abs(a) / 1.3) * g.uniform(.75, 1.2)
            T.append(tag(prisme(p - n_ * .9, d, r0 * g.uniform(.85, 1.12), l, 100 + lay * 20 + i, 1.15, .45, 1.0), "head"))
    # Le crane se couvre d'orgues courtes : nuque, cotes, pattes jusqu'a la barbe
    c1 = E0 + (0, 3.6, 2.0)
    for r_, (ph, nb, a0) in enumerate(((1.16, 13, 1.72), (1.44, 13, 1.98), (1.72, 12, 2.02), (1.98, 11, 2.12), (2.22, 9, 2.2))):
        for i in range(nb):
            a = PI + (PI - a0) * (2 * (i + .5 * (r_ % 2)) / (nb - .5) - 1)
            n_ = unit(A3(math.sin(a) * math.sin(ph), -math.cos(a) * math.sin(ph), math.cos(ph)))
            p = c1 + n_ * rayons(v, v.nu, c1, n_, 0, 16)
            T.append(tag(prisme(p - n_ * 1.0, unit(n_ + A3(0, .15, .45 - .22 * r_)), 1.42 * g.uniform(.9, 1.12), g.uniform(1.6, 2.9), 400 + r_ * 20 + i, 1.0, .35, 1.0), "head"))
    for s in (1, -1):
        for i, (ph, a) in enumerate(((1.12, 1.22), (1.30, 1.34), (1.50, 1.30), (1.70, 1.33), (1.90, 1.28))):
            n_ = unit(A3(s * math.sin(a) * math.sin(ph), -math.cos(a) * math.sin(ph), math.cos(ph)))
            p = c1 + n_ * rayons(v, v.nu, c1, n_, 0, 16)
            T.append(tag(prisme(p - n_ * .9, unit(n_ + A3(0, .35, -.25 * i + .25)), 1.12 * g.uniform(.9, 1.12), g.uniform(1.4, 2.2), 480 + i + 10 * s, 1.1, .35, 1.0), "head"))
    # Le cratere : couronne d'eclats, lave au milieu
    for r_, (nb, ph, l0, r0) in enumerate(((19, .94, 3.8, 1.75), (13, .62, 5.4, 1.6))):
        for i in range(nb):
            a = TAU * (i + .5 * r_) / nb
            n_ = unit(A3(math.sin(a) * math.sin(ph), -math.cos(a) * math.sin(ph) + .10, math.cos(ph)))
            c1 = E0 + (0, 3.6, 2.0)
            p = c1 + n_ * rayons(v, v.nu, c1, n_, 0, 16)
            l = l0 * (1.25 - .35 * math.cos(a)) * g.uniform(.65, 1.25)
            T.append(tag(prisme(p - n_ * 1.2, unit(n_ + A3(0, .25, .55)), r0 * g.uniform(.85, 1.15), l, 200 + r_ * 30 + i, .95, 1.0, 1.0), "head"))
    c1 = E0 + (0, 4.0, 10.6)
    T.append(tag(net(H.blob(tuple(c1 - (0, 0, 1.2)), (6.2, 6.8, 2.6), "lave", sub=3), 0), "head"))
    return v, T


def epaule_cordee(c):
    """Epauliere de lave cordee : une grosse coulee et ses orteils, rides en arcs, encore chaude au bout."""
    c = A3(*c)
    lob = [((0, 0, 0), (14.6, 13.6, 12.6), (10, 0, 11), None), ((-2.0, -9.0, -8.0), (6.8, 5.4, 9.5), (0, -7, 5), (-3, -12, -17)), ((-10.0, -1.5, -8.5), (5.6, 7.2, 10.5), (-6, 0, 5), (-12.5, -2, -18.5)),
           ((0, 9.0, -7.5), (7.4, 5.4, 9.0), (1, 7, 5), (-1, 12, -16)), ((8.5, -9.0, -5.5), (5.6, 5.0, 7.0), (7, -7, 5), (9, -12, -12))]
    v = Vol(c - (22, 20, 24), c + (20, 20, 19), .5)
    Ds = [v.full(ell(tuple(c + p), r)) for p, r, _, _ in lob]
    D = Ds[0]
    for q in Ds[1:]:
        D = smin(D, q, 1.0)
    D = np.broadcast_to(D, v.n).astype(np.float32).copy()

    def rides(P):
        W = np.stack([v.at(np.broadcast_to(q, v.n).astype(np.float32), P) for q in Ds], 1)
        i = np.argmin(W, 1)
        O = np.array([c + q[2] for q in lob])[i]
        Q = P + 1.1 * np.sin(P[:, [1, 2, 0]] * .30 + i[:, None])
        s = np.linalg.norm(Q - O, axis=1) / np.where(i == 0, 3.3, 2.7)
        r = np.abs(np.sin(PI * s)) ** .65
        h = np.zeros(len(P))
        for q in lob[1:]:
            h = np.maximum(h, np.exp(-(((P - c - A3(*q[3])) / 6.0) ** 2).sum(1)))
        a = np.sort(W, 1)
        return r, h, sstep(1.6, .2, a[:, 1] - a[:, 0])
    I, P = bande(v, D, 5)
    r, h, j_ = rides(P)
    S = np.full(v.n, 9., np.float32)
    S[I] = D[I] - 1.5 * r + .8 * j_
    S = np.where(D < -5, -5, S).astype(np.float32)
    o = v.mesh(S, M["crin"], 8600)
    tailler(o, 2.4, .40, 18, 5)
    P, N = getV(o), getN(o)
    r, h, j_ = rides(P)
    cc = BAS * (.75 + .7 * bruits(P, .5, 3))[:, None]
    cc = melange(cc, CLAIR, sstep(.55, 1.0, r) * .55)
    cc = melange(cc, CENDRE, sstep(.45, .95, N[:, 2]) * r * .45)
    f = np.clip((1 - r) * 1.3 - .25, 0, 1) * np.clip(h * 1.7 + .55 * j_ + .55 * sstep(.62, .80, bruits(P, .8, 7)), 0, 1)
    cc = melange(melange(cc, BRULE, np.clip(h * .8 + f, 0, 1) * .8), FEU, sstep(.18, .50, f))
    return net(peint(o, cc, sstep(.18, .5, f) * .9), 18)


def fumee_():
    """La chevelure : une criniere de fumee qui sort du cratere et file en arriere."""
    g = np.random.default_rng(12)
    n_ = 34
    S = spline(np.array([(0, -4.0, 180), (.3, -1.5, 188), (-1.0, 6.0, 193.5), (1.5, 15.0, 194), (-1.0, 24.0, 189.5), (1.0, 32.0, 182), (0, 39.5, 177), (-1.0, 46, 176)], float), n_)
    t_ = np.linspace(0, 1, n_)
    R = np.interp(t_, [0, .10, .28, .50, .74, .90, 1], [5.2, 6.8, 8.8, 8.0, 5.4, 3.0, 1.2])
    v = Vol((-22, -18, 158), (22, 56, 214), .55)
    w = v.new()
    for i in range(n_):
        w.add(ell(tuple(S[i]), (R[i] * .66,) * 3), 2.0)
    d_ = unit(np.gradient(S, axis=0))
    for q, (nb, a_, b_, k_) in enumerate(((13, .52, .66, 1.3), (22, .30, .44, .7), (30, .16, .26, .4))):       # gros, moyens, petits rouleaux
        for i in range(nb):
            j_ = int((i + .5 + g.uniform(-.4, .4)) / nb * (n_ - 5)) + 1
            n = g.normal(size=3) + (0, 0, .25)
            n = unit(n - d_[j_] * (n @ d_[j_]))
            r = R[j_] * g.uniform(a_, b_)
            w.add(ell(tuple(S[j_] + n * (R[j_] * (1.12, 1.15, 1.18)[q] - r)), (r, r * 1.15, r * .95)), k_)
    o = v.mesh(w.D, M["crin"], 8600)
    tailler(o, 3.0, .45, 18, 3)
    P, N = getV(o), getN(o)
    k = np.argmin(((P[:, None] - S[None]) ** 2).sum(2), 1)
    rel = np.linalg.norm(P - S[k], axis=1) / R[k]
    h = sstep(.55, 1.15, rel) * .55 + .45 * sstep(-.6, .9, N[:, 2])
    c = melange(np.tile(FUM, (len(P), 1)), FUMC, h)
    bas = sstep(.24, .03, k / n_)
    f = bas * sstep(.75, .25, h)
    c = melange(c, A3(.62, .20, .07), sstep(.36, .05, k / n_) * (1 - h) * .9)
    c = melange(c, FEU, f)
    peint(o, c, f * .7)
    L = [net(o, 22)]
    for i in range(26):                                                            # langues de fumee couchees par le vent
        j_ = int(3 + 25 * i / 26 + g.uniform(-1, 1))
        a = g.uniform(-.5, PI + .5)
        u, n = A3(math.cos(a), 0, math.sin(a)), d_[j_]
        u = unit(u - n * (u @ n))
        p = S[j_] + u * R[j_] * .82
        l = g.uniform(8, 15) * (1 - .3 * j_ / n_)
        n2 = d_[min(j_ + 5, n_ - 1)]
        P = [p - n * l * .25, p + u * l * .16 + n * l * .25, p + u * l * .24 + n2 * l * .75, p + u * l * .12 + n2 * l * 1.20, p + u * l * .34 + n2 * l * 1.55]
        L.append(meche4(P, g.uniform(2.0, 3.6), FUM * g.uniform(1.0, 1.9), FUMC * g.uniform(.7, 1.1), 11, (.25, .9, 1, .65, .04), dehors=tuple(u), ep=.55, vrille=g.uniform(-.5, .5)))
    for i in range(14):                                                            # escarbilles
        p = S[int(g.uniform(0, 16))] + g.normal(size=3) * (6, 5, 5)
        e = g.uniform(.25, .55)
        L.append(net(H.blob(tuple(p), (e, e, e * 1.4), "braise", sub=1), 14))
    return [tag(q, "head") for q in L]


# ------------------------------------------------------------------ Champion
def champion75():
    reset()
    rig("Manny")
    matieres_kahiko()
    bd.PLANS.clear()
    bd.PLANS.update(tapa=6.0)
    g = np.random.default_rng(75)
    o = []
    k = Chair(o, "homme", {"pelvis": 1.22, "spine": 1.26, "chest": 1.30, "neck": 1.45, "clav": 1.30, "upper": 1.52, "fore": 1.62, "mi": 1.55, "hand": 1.3, "thigh": 1.42, "shin": 1.46, "foot": 1.25, "toes": 1.2}, poing=True)
    # Volumes : torse large, bras et jambes massifs
    tv = Vol((-36, -30, 78), (36, 30, 166), .55)
    D = niveau(k.P, k.F, tv.lo, tv.n, tv.h, 12)
    d = unit(k.b - k.a)
    D = smax(D, -tv.full(mir(limb([k.a + d * 7.0, k.b, k.c, k.c + unit(k.c - k.b) * 24], [10.5, 10.5, 11.0, 15.0], 3))), 1.0).astype(np.float32)
    for c, r, q in (((9.6, -12.2, 133.5), (10.4, 5.4, 7.4), 3.5), ((0, -8.5, 110), (14.5, 10.5, 12), 6), ((11, 4, 147), (9, 7, 6), 5), ((12.5, 10.0, 132), (9.5, 6.5, 13), 5)):
        D = smin(D, tv.full(mir(ell(c, r))), q).astype(np.float32)
    k.vt, k.T = tv, D
    v, T = tete_kahiko(k)
    log("tete")
    T += fumee_()
    log("fumee")
    # Torse
    dist = lambda P, c, r: np.exp(-(((P - A3(*c)) / r) ** 2).sum(1))
    chT = lambda P: 1.25 * dist(P, (-2, -14, 128), A3(13, 12, 15)) + 1.2 * dist(P, (0, 14, 128), A3(9, 12, 22)) + .9 * dist(P, (22, 0, 145), A3(12, 16, 10)) + .9 * dist(P, (-22, 0, 145), A3(12, 16, 10)) - .12
    liT = lambda P: np.maximum(sstep(.55, .75, dist(P, (-11, -16, 133), A3(10, 10, 9))), sstep(.45, .65, dist(P, (-10, -14, 118), A3(12, 12, 5))))
    ro = Roche(10.0, chT, liT, 11)
    reg = lambda P: np.maximum(np.maximum(89.0 - P[:, 2], P[:, 2] - 155.0), np.abs(P[:, 0]) - 27.0)
    o += [tag(q, "auto") for q in croute(tv, D, ro, reg, 18000, taille=4.2, force=.78, seed=2, lave=2600)]
    # Tatouage de poitrine, a droite : une houle, des dents, un soleil
    a_, b_ = A3(0, -2, 70), A3(0, -2, 160)
    F_, cx, cz = [], -.60, 133.5
    P_ = lambda x, z: (cx + x / 19.0, (cz + z - 70) / 90)
    arc_ = lambda r, a0, a1, n: [P_(r * math.cos(t), r * math.sin(t)) for t in np.linspace(a0, a1, n)]
    for r0, r1 in ((2.6, 3.2), (4.3, 4.9)):
        for i in range(8):
            t0, t1 = i * TAU / 8 + .04, (i + 1) * TAU / 8 - .04
            F_.append((arc_(r0, t0, t1, 5), arc_(r1, t0, t1, 5)))
    for i in range(14):
        t = i * TAU / 14
        F_.append((arc_(5.6, t - .17, t + .17, 3), arc_(7.9 if i % 2 else 7.0, t - .005, t + .005, 3)))
    F_.append((arc_(1.4, 0, PI, 5), arc_(1.4, TAU, PI, 5)))
    o.append(tag(tatou(tv, D, a_, b_, F_, off=.62, far=40), "auto"))
    F_ = frise((118.0 - 70) / 90, 5, 2.4, -1.35, -.25, "dents", 90) + frise((116.8 - 70) / 90, 5, .55, -1.35, -.25, "trait", 90)
    o.append(tag(tatou(tv, D, a_, b_, F_, off=.62, far=40), "auto"))
    log("torse")
    # Bras
    vb = Vol((6, -37, 82), (64, 20, 158), .55)
    A = niveau(k.P, k.F, vb.lo, vb.n, vb.h, 12)
    A = smax(A, vb.full(limb([k.a - d * 1.0, k.b, k.c, k.c + unit(k.c - k.b) * 22], [14.5, 13.0, 12.5, 14.0], 4)), .6).astype(np.float32)
    A = smin(A, vb.full(limb([k.b + (k.c - k.b) * .25, k.b + (k.c - k.b) * .9], [7.2, 8.0], 3)), 3.0).astype(np.float32)
    k.vb, k.A = vb, A
    ax = unit(k.c - k.b)
    tb = lambda P: (P - k.b) @ ax / np.linalg.norm(k.c - k.b)
    ta = lambda P: (P - k.b) @ -d / np.linalg.norm(k.a - k.b)
    reg = lambda P: np.maximum((P - k.c) @ ax + 1.0, -(P - k.a) @ d - 2.0)
    for ct, lis in (("l", lambda P: sstep(.10, .22, ta(P)) * sstep(.86, .74, ta(P))), ("r", lambda P: 0 * P[:, 0])):
        ro = Roche(8.5, lambda P: 1.1 * sstep(.45, .95, tb(P)) + .9 * sstep(.70, 1.0, ta(P)) * (ct == "r"), lis, 5 if ct == "l" else 8)
        for q in croute(vb, A, ro, reg, 7600, taille=3.0, seed=3, lave=1300):
            k.membre(q, "auto", ct)
    La = float(np.linalg.norm(k.a - k.b))
    F_ = frise(.18, 9, 2.8, genre="dents", lg=La) + frise(.145, 12, .6, genre="trait", lg=La) + frise(.36, 9, 1.5, genre="vague", lg=La) + frise(.44, 9, 1.5, genre="vague", lg=La)
    k.membre(tatou(vb, A, k.b, k.a, F_, off=.60, far=22), "auto", "l")
    # Poings et orgues d'avant-bras
    ext = unit(A3(.78, -.10, .55) - ax * (A3(.78, -.10, .55) @ ax))
    cot = np.cross(ax, ext)
    for q, t in [(q, "hand_l") for q in poing_local(3)] + [(q, "lowerarm_l") for q in orgues_bras(3)]:
        P = getV(q)
        setV(q, k.c + ax * P[:, :1] + ext * P[:, 1:2] + cot * P[:, 2:])
        k.membre(q, t)
    log("bras")
    # Epaule gauche : les orgues
    n = unit(A3(.56, .04, .83))
    c = k.a + (3.0, .8, 0)
    e1, e2, n = cadre_(n, (0, 1, .1))
    o.append(tag(net(H.blob(tuple(c + n * .5), (12.2, 12.2, 9.8), "lave", sub=3), 0), "pad_l"))
    for et, (po, nb, h0) in enumerate(((1.28, 20, 5.0), (1.62, 21, 6.5), (1.98, 18, 5.0))):       # la jupe : rangs qui descendent sur le bras
        for i in range(nb):
            a = TAU * (i + .5 * et) / nb
            e = unit(e1 * math.cos(a) + e2 * math.sin(a))
            dd = n * math.cos(po) + e * math.sin(po)
            p = c + dd * A3(10.6, 10.6, 9.4)
            if p[0] < 9.5 or p[2] < 128:
                continue
            o.append(tag(prisme(p, unit(dd + n * .55 + e * .35), 2.45 * g.uniform(.9, 1.1), h0 * g.uniform(.7, 1.35) * (.55 + .45 * sstep(10, 17, p[0])), 700 + et * 30 + i, 1.0, 1.0, 3.0), "pad_l"))
    s_ = 4.35
    for i in range(-4, 5):
        for q in range(-4, 5):
            x, y = (i + .5 * (q % 2)) * s_, q * s_ * .866
            ro_ = math.hypot(x, y)
            if ro_ > 15.5:
                continue
            of = e1 * x + e2 * y
            cou = sstep(12.5, 17.5, float((c + of)[0]))                              # plus bas pres du cou
            p = c + of * .92 + n * (math.sqrt(max(0, 1 - (ro_ / 17) ** 2)) * 11.5 - 1.5)
            dd = unit(n + of / 17 * .85 + A3(0, 0, .15))
            h = (3.0 + 11.5 * math.exp(-(ro_ / 8.5) ** 2) * g.uniform(.65, 1.25)) * (.35 + .65 * cou) + g.uniform(0, 1.5)
            o.append(tag(prisme(p, dd, s_ * .5 * 1.10, h, 300 + i * 13 + q, 1.05, 1.0, 3.0), "pad_l"))
    for i in range(7):                                                              # une fougere y pousse
        a = i * TAU / 7
        o.append(tag(feuille(c + n * 13.0 + e2 * 6.5 - e1 * 3.0, unit(A3(math.cos(a), math.sin(a), .9)), g.uniform(6, 10), 1.3, unit(A3(-math.cos(a), -math.sin(a), 1)), (.060, .150, .045), i), "pad_l"))
    # Epaule droite : lave cordee, coulee figee
    o.append(tag(epaule_cordee(k.a * (-1, 1, 1) + (-2.0, .4, -1.0)), "pad_r"))
    # Dorsale d'orgues
    for i in range(9):
        z = 150 - i * 5.4
        for s in ((-.5, .5), (-1, 0, 1))[i % 2]:
            c0 = A3(s * 4.6, 0, z)
            y = float(rayons(tv, D, c0, (0, 1, 0), 0, 30))
            o.append(tag(prisme(c0 + (0, y - 1.5, 0), unit(A3(s * .32, .72, .70)), 2.35, (4.5 + 5.0 * math.sin((i + .8) / 9.5 * PI)) * g.uniform(.75, 1.25) * (1 - .22 * abs(s)), 500 + i * 5 + int(s * 2), 1.0, 1.0, 2.5), "auto"))
    log("orgues")
    # Jambes et pieds
    vj = Vol((-3, -34, -1), (34, 20, 100), .55)
    J = niveau(k.P, k.F, vj.lo, vj.n, vj.h, 12)
    J = smin(J, vj.full(limb([k.p + (k.g - k.p) * .15, k.p + (k.g - k.p) * .75], [7.6, 8.6], 3)), 3.0).astype(np.float32)
    x0, e = k.p[0], k.e
    J = smin(J, vj.full(limb([(x0, 3.0, 5.0), (x0 + .3, -5, 5.0), (e[0], e[1] + 1, 3.6)], [6.4, 7.0, 6.2], 3)), 2.0).astype(np.float32)
    for i, (dx, dy, r) in enumerate(((-4.6, -6.6, 3.0), (-.9, -7.6, 2.5), (2.2, -7.0, 2.35), (4.9, -5.6, 2.2), (7.2, -3.4, 2.1))):
        J = smin(J, vj.full(box((e[0] + dx, e[1] + dy, 2.2), (r * .86, 3.6, r * .95), .8)), .25).astype(np.float32)
    J = np.maximum(J, .15 - B(vj, vj.Z)).astype(np.float32)
    k.vj, k.L = vj, J
    kn = lambda P: np.exp(-((P[:, 2] - 50) / 8) ** 2)
    ro = Roche(9.5, lambda P: 1.0 * kn(P) * sstep(2, -6, P[:, 1]) + .8 * sstep(20, 11, P[:, 2]) * sstep(4, 8, P[:, 2]), lambda P: sstep(9, 5, P[:, 2]) * .6, 6)
    for q in croute(vj, J, ro, lambda P: np.maximum(P[:, 2] - 86.0, -P[:, 0]), 11500, taille=3.2, seed=4, lave=1500):
        k.membre(q, "auto")
    F_ = frise(.60, 9, 2.6, genre="dents", lg=42.0) + frise(.575, 10, .6, genre="trait", lg=42.0) + frise(.42, 9, 1.4, genre="vague", lg=42.0) + frise(.34, 9, 1.4, genre="vague", lg=42.0)
    k.membre(tatou(vj, J, k.p, k.g, F_, off=1.25, far=20), "auto", "r")
    log("jambes")
    # Pagne : ceinture tressee, tapa, trois rangs de feuilles
    tr = lambda a, z, off: A3(0, -1.5, z) + unit(A3(math.sin(a), -math.cos(a), 0)) * float(rayons(tv, D, A3(0, -1.5, max(z, 91)), A3(math.sin(a), -math.cos(a), 0), off, 40))
    q = np.linspace(0, TAU, 49)
    for i, (z, r) in enumerate(((96.5, 1.7), (93.4, 1.5))):
        P = np.array([tr(a, z + .8 * math.sin(a + i), 2.0) for a in q])
        o += [tag(net(x, 26), "pelvis") for x in corde(P, r, "fibre", n=130, seg=5)]
    vert, vert2, roux = A3(.052, .120, .040), A3(.105, .185, .052), A3(.230, .130, .045)
    wv = lambda P: .30 * np.clip((94 - P[:, 2]) / 45, 0, 1)
    for lay, (nb, z, L0, off, inc) in enumerate(((24, 91.5, 36, 1.6, .16), (26, 93.0, 28, 2.4, .26), (24, 94.0, 18, 3.4, .42))):
        for i in range(nb):
            a = TAU * (i + .5 * (lay % 2)) / nb + g.uniform(-.06, .06)
            if lay < 2 and abs((a + PI) % TAU - PI) < .30:
                continue
            nn = A3(math.sin(a), -math.cos(a), 0)
            L_ = L0 * g.uniform(.80, 1.15)
            c = (vert, vert2, vert, roux)[int(g.integers(0, 4))]
            o.append(tag(feuille(tr(a, z, off), unit(nn * inc + A3(0, 0, -1)), L_, 3.1 - .3 * lay, unit(nn + A3(0, 0, .2)), c, lay * 40 + i), "skirt", wv))
    f = lambda u, w: ((u * 2 - 1) * (6.2 + 1.6 * w), -20.8 - 3.8 * np.sin(np.clip(w, 0, 1) * 1.7) - .8 * pli(u * 7 + 1) * w, 97 - (47 + 2.0 * np.cos(u * 9)) * w)
    o.append(pan(f, "tapa", "tapab", 18, 20, .55, .9, (0, 30, 70), "skirt", wv, (0, 1, 1, 1), "tapab", (.9, .4), 16, 18))
    for i, s in enumerate((-1, 1, -.4, .5)):                                         # cordons, une dent, un coquillage
        p = tr(1.0 + i * .13, 92, 4.2)
        o.append(tag(net(tube(spline([p, p + (.5, -.6, -7), p + (s, -.8, -13 - 2 * i)], 8), .42, 5, M["fibre"]), 24), "skirt", wv))
        o.append(tag(net(pointe([p + (s, -.8, -13 - 2 * i), p + (s, -1.0, -15.5 - 2 * i), p + (s + .8, -1.0, -18 - 2 * i)], .95, .05, "os_", 6, 6, None, [.7, 1, .05]), 16), "skirt", wv))
    # Bracelets de fibres
    for a0, a1, t0, ct, t_ in ((k.b, k.a, (.38, .46), "r", "upperarm_l"), (k.p, k.g, (.20, .27), "l", "calf_l"), (k.p, k.g, (.22,), "r", "calf_l")):
        vv, DD = (vb, A) if t_ == "upperarm_l" else (vj, J)
        for t in t0:
            P = enroule(vv, DD, a0, a1, q[None], np.full((1, 49), t), 1.3, 26, 1.0)[0]
            P[-1] = P[0]
            for x in corde(P, 1.25, "fibre", n=90, seg=5):
                k.membre(net(x, 26), t_, ct)
    for i in range(9):                                                              # feuilles nouees a la cheville gauche
        a = i * TAU / 9
        p = enroule(vj, J, k.p, k.g, np.array([[a]]), np.array([[.22]]), 1.8, 26, 0)[0, 0]
        nn = unit((p - k.p - (k.g - k.p) * .22) * (1, 1, 0))
        k.membre(feuille(p, unit(nn * .75 + A3(0, 0, -1)), g.uniform(8, 12), 2.0, unit(nn + A3(0, 0, .4)), (vert, vert2, roux)[i % 3], 70 + i), "calf_l", "l")
    # Collier de dents, la dent de lait au milieu
    q = np.linspace(-PI, PI, 60)
    P = np.array([A3(0, 0, 0) + tr2 for tr2 in [A3(0, -1.0, 151 - 13.0 * (0.5 + .5 * math.cos(a)) ** 1.6) + unit(A3(math.sin(a), -math.cos(a), 0)) * float(rayons(tv, D, A3(0, -1.0, 151 - 13.0 * (.5 + .5 * math.cos(a)) ** 1.6), A3(math.sin(a), -math.cos(a), 0), 1.7, 34)) for a in q]])
    o += [tag(net(x, 26), "chest") for x in corde(P, .95, "fibre", n=150, seg=5)]
    for i in range(-6, 7):
        a = i * .165
        p = np.array([np.interp(a, q, P[:, x]) for x in range(3)])
        nn = unit(A3(math.sin(a), -math.cos(a), .1))
        dd = unit(A3(-math.sin(a) * .15, -.18, -1))
        if i == 0:
            o.append(tag(net(H.blob(tuple(p + nn * .6 + dd * 2.0), (.95, .75, 1.25), "braise", sub=2), 20), "chest"))
            o.append(tag(net(tube([p + nn * .5, p + nn * .6 + dd * 1.4], .35, 5, M["fibre"]), 24), "chest"))
            continue
        l = (7.6 - .55 * abs(i)) * g.uniform(.88, 1.1)
        c = A3(math.cos(a), math.sin(a), 0) * (.8 if i > 0 else -.8)
        o.append(tag(net(pointe([p + nn * .5 + (0, 0, .5), p + nn * 1.0 + dd * l * .45, p + nn * .6 + dd * l + c * .8], 1.45 - .06 * abs(i), .05, "os_", 9, 7, (tuple(nn), .72), [.75, 1.05, .75, .05], 20), 18), "chest"))
        o.append(tag(net(tube([p + nn * .6 + dd * .5, p + nn * .7 + dd * 1.5], [1.35, 1.45], 8, M["fibre"]), 22), "chest"))
    log("corps")
    return o, T


if __name__ == "__main__":
    point_entree(globals(), 75, poings75, matieres_kahiko)
