"""Creatures des Terres Decousues (SM_C_...).  Avant = +X, gauche = +Y, pieds a z=0, centimetres du jeu.

Croquis (couleurs a plat) :   pool.ps1 -Max 1 'betes3:k_decousu'                -> Saved/Art/preview/K_SM_C_Decousu.png
Version peinte, exportee :    pool.ps1 -Max 1 -Timeout 3400 'betes3:decousu rig=decousu'
Squelettes et mouvements :    Art/betes3_rig.py          Fiche : Art/betes3.md
"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import betes3_rig
import monstres_val as MV
import compagnons as CP
import betes2 as B2
from monstres_val import *
from betes2 import grad, colle, anneau, dehors_, sangle, points_, rapiece, bouge, matrice, feuille3, raye, raies, autour_axe, lame2, braise, limbe
from sdf import smin, smax

VIOL = np.array((.36, .09, 1.0))


# ------------------------------------------------------------------ Outils communs
def etoffes(nom, cols, ombre=(.20, .14, .17), **kw):
    """Etoffes assemblees : champ2 porte la distance a chacune des quatre couleurs (la plus proche gagne, trait sombre a la couture) ; tint : salissure, et lueur violette dans l'alpha."""
    mk(nom, (.90, .90, .90), .90, **{**dict(lo=.55, hi=1.22, edge=1.1, bump=.55, bump_scale=1.0, streak=(1, 1, .5), ao=11, genre="tissu"), **kw})
    k, p = CP._noeuds(nom)
    at = k.n("Attribute", attribute_name="champ2")
    sp = k.n("SeparateColor")
    k.l(at.outputs["Color"], sp.inputs[0])
    d = [*sp.outputs, at.outputs["Alpha"]]
    m = k.math("MINIMUM", k.math("MINIMUM", d[0], d[1]), k.math("MINIMUM", d[2], d[3]))
    c, tot = (0.0, 0.0, 0.0), None
    for q, col in zip(d, cols):
        w = k.ramp(k.math("SUBTRACT", q, m), .08, .0, smooth=False)
        c = k.mix(w, c, tuple(float(x) for x in col))
        s = k.ramp(k.math("SUBTRACT", q, m), 2.0, .4)
        tot = s if tot is None else k.math("ADD", tot, s)
    cout = k.math("SUBTRACT", tot, 1.0, clamp=True)
    c = k.mix(1.0, p["C"], c, "MULTIPLY")
    c = k.mix(k.math("MULTIPLY", cout, .85), c, k.mix(1.0, c, tuple(ombre), "MULTIPLY"))
    ti = k.n("Attribute", attribute_name="tint")
    c = k.mix(1.0, c, ti.outputs["Color"], "MULTIPLY")
    p["C"] = k.mix(ti.outputs["Alpha"], c, tuple(float(x) for x in VIOL))
    ca = k.n("CombineColor")
    for s, q in zip(ca.inputs, (0.0, ti.outputs["Alpha"], 0.0)):
        k.val(s, q)
    p["A"] = ca.outputs[0]


class Rapiecage(CP.Patron):
    """Patron a palette libre."""

    def __init__(s, P, n, cols, seed=4, onde=5.0):
        CP.Patron.__init__(s, P, n, seed)
        s.cols, s.onde = np.asarray(cols, float), onde

    def dist(s, P):
        Q = P + s.onde * np.stack([fbm(P / 26 + 3 * i, 2, 5 + i) for i in range(3)], 1)
        d = np.linalg.norm(Q[:, None] - s.S[None], axis=2)
        return np.stack([d[:, s.c == q].min(1) if (s.c == q).any() else np.full(len(P), 99.) for q in range(4)], 1), d

    def pose(s, o, bosse=.9, f=None):
        """Gonfle les pieces, creuse les coutures, colorie.  f(P, N) -> (salissure rgb, lueur)."""
        P, N = getV(o).astype(float), getN(o).astype(float)
        e = np.sort(s.dist(P)[0], 1)
        setV(o, P + N * (bosse * (sstep(0, 5, e[:, 1] - e[:, 0]) - .75))[:, None])
        d, _ = s.dist(P)
        set_col(o, "champ2", d.astype(np.float32))
        t, a = f(P, N) if f else (np.ones((len(P), 3)), np.zeros(len(P)))
        t, a = np.broadcast_to(np.asarray(t, float), (len(P), 3)), np.clip(np.broadcast_to(np.asarray(a, float), (len(P),)), 0, 1)
        set_col(o, "tint", np.concatenate([np.clip(t, 0, 2), a[:, None]], 1).astype(np.float32))
        set_col(o, "peint", np.concatenate([mel(s.cols[d.argmin(1)] * t, VIOL, a), a[:, None]], 1).astype(np.float32))
        return o

    def points(s, o, pas=5.0, L=2.6, r=.62, fil="fil_clair", seed=1, ou=None, n=30000, max_=999):
        """Gros points de couture en travers des bords."""
        P, N = surface(o, n, seed, ou)
        d, _ = s.dist(P)
        i = np.argsort(d, 1)
        e = np.take_along_axis(d, i, 1)
        k = np.nonzero((e[:, 1] - e[:, 0] < .8) & (e[:, 2] - e[:, 0] > 1.6))[0]
        k = k[espace(P[k], pas)][:max_]
        a, b = i[k, 0], i[k, 1]
        ii = np.arange(len(k))
        G = np.stack([(lambda q: q[ii, a] - q[ii, b])(s.dist(P[k] + np.eye(3)[j_])[0]) - (e[k, 0] - e[k, 1]) for j_ in range(3)], 1)
        g = np.random.default_rng(seed)
        T = np.cross(unit(G), N[k])
        return fige(poignees(P[k], unit(G) + T * np.where(g.random(len(k)) < .3, g.uniform(-.8, .8, len(k)), .22)[:, None], N[k], g.uniform(.8, 1.25, len(k)) * L, r, fil, .85, 3))


def creve(v, D, X, w, k=.5):
    """Fend un volume le long d'un trajet ; w : demi-largeurs."""
    return smax(D, -v.full(limb3(X, w)), k)


def travers(X, N):
    T_ = unit(np.gradient(np.asarray(X, float), axis=0))
    return unit(np.cross(T_, N))


def etoupe(P, D, r, seed=1, c0=(.210, .160, .095), c1=(.470, .375, .215), paille=4, tas=.55, l=3.2):
    """Bourre qui sort : un paquet d'etoupe aplati, et de la paille cassee dans tous les sens. P racines, D dehors, r rayons."""
    g = np.random.default_rng(seed)
    P, D = np.asarray(P, float), unit(np.asarray(D, float))
    r = np.broadcast_to(np.asarray(r, float), (len(P),))
    c0, c1 = np.asarray(c0, float), np.asarray(c1, float)
    out = []
    k = np.where(g.random(len(P)) < tas)[0]
    if len(k):
        out.append(fige(galets(P[k] - D[k] * r[k, None] * .3, unit(D[k] + g.normal(0, .3, (len(k), 3))), r[k] * 1.25, mel(c0, c1, g.uniform(.1, .7, len(k))) * 1.05, "peint_bourre", seed, .62, .2, 5)))
    i = np.repeat(np.arange(len(P)), paille)
    n = len(i)
    out.append(fige(epines(P[i] + g.normal(0, .3, (n, 3)) * r[i, None], unit(D[i] + g.normal(0, .62, (n, 3))), r[i] * g.uniform(.6, 1.35, n) * l, r[i] * g.uniform(.14, .24, n) + .06, "peint_bourre", c0 * .9, c1, 3, seed + 1, .35, (0, 0, -1))))
    return out


def plaie(X, N, w, seed=1, fond_=.55, bourre=9, fils_=3, fil="fil_clair", l=1.0):
    """Ce qu'on voit dans une dechirure : la lueur au fond, la bourre qui sort des levres, quelques fils encore tendus."""
    g = np.random.default_rng(seed)
    X, N = np.asarray(X, float), unit(np.asarray(N, float))
    n = len(X)
    S_ = travers(X, N)
    pr = np.sin(np.linspace(.12, PI - .12, n)) ** .6
    out = [fige(net(tube(X - N * w * fond_ + S_ * g.normal(0, w * .22, (n, 1)), w * .86 * pr * g.uniform(.7, 1.15, n) + .1, 5, M["ame_v"]), 0))]
    if bourre:
        k = g.uniform(.4, n - 1.4, bourre)
        f = lambda A: np.stack([np.interp(k, np.arange(n), A[:, i]) for i in range(3)], 1)
        s = np.where(np.arange(bourre) % 2, 1, -1)[:, None]
        Pb, Nb, Sb = f(X), unit(f(N)), unit(f(S_))
        wb = np.interp(k, np.arange(n), pr)[:, None] * w
        out += etoupe(Pb + Sb * s * wb * .95 - Nb * .5, Sb * s * .55 + Nb, g.uniform(.8, 1.35, bourre) * l * (.55 + .28 * w), seed)
    if fils_:
        k = np.linspace(1, n - 2, fils_).round().astype(int)
        out.append(fige(poignees(X[k] + N[k] * .1, S_[k] + g.normal(0, .25, (fils_, 3)), N[k], w * 1.6 + .6, .44, fil, .9, 3)))
    return out


def loques(A, B, L, w, mat, col, seed=1, n=5, chute=(0, 0, -1), ec=.12, ep=.35, dents=True):
    """Lambeaux d'etoffe qui pendent : A racines, B direction de depart (dehors), L longueurs, w demi-largeurs. Bouts dechires."""
    g = np.random.default_rng(seed)
    A, B = np.asarray(A, float), unit(np.asarray(B, float))
    m = len(A)
    L, w = np.broadcast_to(np.asarray(L, float), (m,)), np.broadcast_to(np.asarray(w, float), (m,))
    col = np.broadcast_to(np.asarray(col, float), (m, 3))
    ch = unit(np.asarray(chute, float))
    out = []
    t = np.linspace(0, 1, n)
    for i in range(m):
        s = unit(np.cross(ch, B[i]))
        X = A[i] + B[i] * (L[i] * .16 * np.sin(t * 2.2))[:, None] + ch * (L[i] * (t - .10 * t * (1 - t)))[:, None] + s * (L[i] * g.normal(0, ec) * t ** 2)[:, None]
        W = w[i] * np.interp(t, [0, .35, .8, 1], [.85, 1.05, .85, g.uniform(.45, .8)])
        G = np.zeros((n, 3, 3))
        for j_, u in enumerate((-1, 0, 1)):
            G[:, j_] = X + s[None] * (W * u)[:, None] + B[i] * ((.5 + g.uniform(-.2, .2)) * w[i] * .35 * math.cos(u * 4 + i) * (.3 + t))[:, None]
            if dents:
                G[-1, j_] += ch * L[i] * g.uniform(-.22, .12)
        q = feuille3(G, ep, mat)
        k = np.tile(np.repeat(t, 3), 2)
        P = getV(q).astype(float)
        c = col[i] * g.uniform(.8, 1.2) * (1 + .35 * fbm(P / 5 + i, 3, seed))[:, None] * (1.1 - .55 * sstep(.6, 1.0, k))[:, None]
        teint(q, c)
        set_col(q, "tt", k.astype(np.float32))
        out.append(fige(q))
    return out


def habille(o, corps, cols, n, seed, lampes, coupe=(4.0, .30, 26), npts=(36, 10, 10, 11, 11), cache=None, boue=60, fil=("fil_clair", "fil_noir"), L=2.5, r=.60, pas=5.4):
    """Le corps rapiece : taille en plans, pieces de couleurs, salissure, lueur autour des dechirures, gros points.  corps : [(piece, etiquette)] ; cache : volume du buste, ou les membres entrent (bourre et lueur au bout)."""
    for i, (q, _) in enumerate(corps):
        fige(tailler(q, coupe[0], coupe[1], coupe[2], 3 + i))
    pat = Rapiecage(np.concatenate([getV(q) for q, _ in corps]).astype(float), n, cols, seed)
    lampes = np.asarray(lampes, float).reshape(-1, 3)

    def sale(P, N):
        t = np.ones((len(P), 3)) * (1 + .45 * fbm(P / 13, 3, 9))[:, None]
        t = t * mel(np.ones(3), (.46, .36, .30), sstep(boue, 8, P[:, 2]) * .85 + sstep(.04, .26, fbm(P / 9 + 4, 3, 7)) * .75)
        a = np.exp(-(np.min(((P[:, None] - lampes[None]) ** 2).sum(2), 1) ** .5 / 2.1) ** 2) * .62 if len(lampes) else 0
        return t, a
    for i, (q, nm) in enumerate(corps):
        pat.pose(q, .9, sale)
        if cache is not None and i:
            P = getV(q).astype(float)
            k = sstep(-.5, -3.0, cache.at(cache.D, P))
            A = get_col(q, "tint")
            A[:, :3] = mel(A[:, :3], (1.5, 1.4, 1.5), k)
            A[:, 3] = np.maximum(A[:, 3], k * .5)
            set_col(q, "tint", A)
        o.append(eti(q, nm))
        if npts[i]:
            o.append(eti(pat.points(q, pas, L, r, fil[i % 2], 2 + i, None, 24000, npts[i]), nm))
    return pat


def couronne(o, vv, a, d, sx, seed, nm="", pas=5.4, L=2.8, r=.82, fil="fil_clair", paille=3):
    """Couture qui tient un membre : couronne de gros points, et la bourre qui deborde."""
    g = np.random.default_rng(seed)
    d = unit(d)
    m = np.array((1, sx, 1))
    X, N = anneau(vv, vv.D, a, d, 14, .5, 16)
    X, N = X * m, N * m
    o.append(eti(fige(points_(X, N, pas, L, r, fil, 3, .22, 5, True, .75)), nm))
    if paille:
        k = g.permutation(14)[:paille]
        o += [eti(q, nm) for q in etoupe(X[k] - d * m * 1.2, N[k] * .8 + d * m * .5, g.uniform(1.4, 2.2, paille), seed)]


def lanieres(v, D, depart, L_, col, seed=8, off=1.0, nn=6, tombe_=.80, ep=.5, mat="peint_loque"):
    """Lanieres d'etoffe posees sur un volume puis pendantes.  depart(angle) -> point ; L_ : [(angle, longueur, demi-largeur)]."""
    g = np.random.default_rng(seed)
    out = []
    for i, (an, l, w0) in enumerate(L_):
        d = np.array((math.cos(an), math.sin(an), 0.0))
        s = np.cross((0, 0, 1.0), d)
        c = np.asarray(depart(an), float)
        G = np.zeros((nn, 3, 3))
        bz = g.uniform(-.8, .8)
        for j_, t in enumerate(np.linspace(0, 1, nn)):
            for m_, u in enumerate((-1, 0, 1)):
                w1 = w0 * (.8 + .4 * math.sin(PI * min(1, t * 1.3))) * (1 - .45 * (j_ == nn - 1))
                p = c + s * w1 * u + s * bz * l * .18 * t * t + d * (1.0 + l * (.95 * t - .55 * t * t)) + (0, 0, 1.6 - l * tombe_ * t ** 1.5)
                for _ in range(8):
                    e_ = float(v.at(D, p[None])[0])
                    lim = off + .9 * (u == 0)
                    if e_ >= lim:
                        break
                    p = p + grad(v, D, p[None])[0] * (lim - e_)
                G[j_, m_] = p
        G[-1] += (0, 0, -1.0) * np.array([g.uniform(-.16, .20) * l for _ in range(3)])[:, None]
        q = feuille3(G, ep, mat)
        k = np.tile(np.repeat(np.linspace(0, 1, nn), 3), 2)
        c_ = np.asarray(col(i) if callable(col) else col, float)
        teint(q, lambda P, N: c_ * g.uniform(.75, 1.15) * (1 + .45 * fbm(P / 5 + i, 3, 8))[:, None] * (1.05 - .55 * sstep(.6, 1, k))[:, None])
        set_col(q, "tt", k.astype(np.float32))
        out.append(fige(q))
    return out


def sol_(q, z=.05):
    """Rien sous le sol."""
    P = getV(q)
    P[:, 2] = np.maximum(P[:, 2], z)
    setV(q, P)
    return q


# ================================================================== Le peuple decousu : matieres communes
ETO = np.array([(.062, .070, .102), (.098, .044, .024), (.205, .140, .108), (.175, .124, .066)])      # drap bleu de nuit, cuir, peau cendree, toile de sac
TOILE = np.array((.215, .152, .080))
ROUILLE, FER = np.array((.170, .070, .032)), np.array((.110, .105, .110))


def peuple():
    etoffes("peint_etoffe", ETO)
    peinte("peint_toile", .92, lueur_=True, edge=1.1, ao=8, bump=.9, bump_scale=.8, streak=(1, 1, .4), lo=.50, hi=1.25, genre="tissu")
    peinte("peint_loque", .92, edge=1.1, ao=8, bump=.6, bump_scale=1.0, streak=(1, 1, .3), lo=.50, hi=1.3, genre="tissu")
    peinte("peint_bourre", .96, lueur_=True, edge=.4, ao=6, bump=.7, bump_scale=1.4, lo=.6, hi=1.15, genre=None)
    peinte("peint_fer", .56, .6, edge=1.8, ao=5, bump=.5, lo=.45, hi=1.5, genre=None)
    peinte("peint_cuirs", .66, edge=1.5, ao=8, bump=.6, lo=.5, hi=1.3, genre="cuir")
    lueur("ame_v", tuple(VIOL), .9, lo=.55, hi=1.35)
    mk("fil_clair", (.270, .200, .112), .85, lo=.50, hi=1.5, edge=.9, ao=4, genre=None, cool=0)
    mk("fil_noir", (.050, .034, .040), .85, lo=.6, hi=1.9, edge=1.0, ao=4, genre=None)


def rouille(P, N):
    return mel(FER, ROUILLE, sstep(-.15, .15, fbm(P / 3, 3, 5)))


# ================================================================== 1. Decousu
def decousu():
    """Un homme de chiffons remonte de travers : chaque membre est une piece a part, tenue par de gros points (a sa mort, elles se separent)."""
    reset()
    commun()
    PS.GR["degats"] = .7
    peuple()
    o = []
    g = np.random.default_rng(17)
    K_ = {k: np.array(q, float) for k, q in betes3_rig.DEC.items()}
    EPG, COG, POG, EPD, COD, POD, HA, GE, CH, C0 = (K_[k] for k in ("EPG", "COG", "POG", "EPD", "COD", "POD", "HA", "GE", "CH", "C0"))
    m1 = np.array((1, -1, 1))
    # ---- les volumes, un par piece
    vt = fonds([(ell3((-1, 0, 87), (12.5, 15.5, 11)), 0), (ell3((0, 1, 101), (11.5, 13.0, 12)), 5), (ell3((1, 0, 119), (14.5, 18.5, 16)), 6), (ell3((-9, -6, 130), (11.5, 13.5, 11)), 6), (ell3(tuple(EPG), (8.4, 7.6, 8.6)), 4), (ell3(tuple(EPD), (10.5, 9.2, 11)), 4),
                (limb3([(3, 0, 134), (10, 0, 143)], [8.2, 6.4]), 4)], 1.0, 4)
    Dt = ronge(vt.D, vt, 1.3, 8, 4, 1.1)
    fen = []                                                   # dechirures du buste : (trajet, normales, largeur)
    for p, d, n, w in (((14, 5, 126), (.1, -.5, -1), 9, 2.5), ((-14, -9, 136), (-.2, .9, -.1), 8, 2.7), ((-11, 7, 104), (0, -.4, -1), 7, 2.1), ((9, 10, 96), (-.2, .4, -1), 5, 1.7)):
        X, N = coule(None, vt.D, vt, p, d, n, 2.6, .0, g=None)
        fen.append((X, N, w))
    for X, N, w in fen:
        Dt = creve(vt, Dt, X, [.35 * w, .9 * w, w, .8 * w, .3 * w])
    buste = vt.mesh(Dt, M["peint_etoffe"], 1250, 1)
    vg = fonds([(limb3([EPG, EPG * .5 + COG * .5 + (0, .8, 0), COG], [6.8, 6.4, 5.3]), 0), (limb3([COG, COG * .5 + POG * .5, POG], [5.3, 5.2, 4.3]), 1.5)], .9, 4)
    Dg = ronge(vg.D, vg, .8, 7, 6, .6)
    bras_g = vg.mesh(Dg, M["peint_etoffe"], 360, 1)
    vd = fonds([(limb3([EPD, EPD * .5 + COD * .5 + (0, -1, 0), COD], [8.6, 7.4, 6.2]), 0), (limb3([COD, COD * .5 + POD * .5 + (-1, -1, 0), POD], [6.2, 8.0, 6.4]), 2)], .95, 4)
    Dd = ronge(vd.D, vd, .9, 8, 8, .7)
    Xd, Nd = coule(None, vd.D, vd, COD + (7, -3, -8), (0, .1, -1), 7, 2.7, 0)
    Dd = creve(vd, Dd, Xd, [.6, 1.7, 2.0, 1.6, .5])
    bras_d = vd.mesh(Dd, M["peint_etoffe"], 500, 1)
    vj = fonds([(limb3([HA + (0, 0, 2), HA * .5 + GE * .5 + (1.2, .5, 0), GE], [10.0, 8.8, 7.0]), 0), (limb3([GE, GE * .5 + CH * .5 + (-1.6, 0, 0), CH], [7.0, 6.6, 4.8]), 2)], .95, 4)
    Dj = ronge(vj.D, vj, .9, 8, 11, .7)
    jambe_g = vj.mesh(Dj, M["peint_etoffe"], 370, 1)
    Dj2 = ronge(vj.D, vj, 1.0, 7, 23, .8)
    Xj, Nj = coule(None, vj.D, vj, HA + (9, 1, -14), (.1, .25, -1), 6, 2.6, 0)
    Dj2 = creve(vj, Dj2, Xj, [.5, 1.6, 1.9, 1.5, .5])
    jambe_d = vj.mesh(Dj2, M["peint_etoffe"], 370, 1)
    setV(jambe_d, getV(jambe_d) * (1, -1, 1))
    jambe_d.data.flip_normals()
    corps = [(buste, ""), (bras_g, "BRG"), (bras_d, "BRD"), (jambe_g, "JAG"), (jambe_d, "JAD")]
    for i, (q, _) in enumerate(corps):
        fige(tailler(q, 4.0, .30, 26, 3 + i))
    pat = Rapiecage(np.concatenate([getV(q) for q, _ in corps]).astype(float), 52, ETO, 6)
    lampes = [q for X, N, w in fen for q in X] + list(Xd) + [q * m1 for q in Xj]
    lampes = np.array(lampes)

    def sale(P, N):
        t = np.ones((len(P), 3)) * (1 + .45 * fbm(P / 13, 3, 9))[:, None]
        t = t * mel(np.ones(3), (.46, .36, .30), sstep(60, 8, P[:, 2]) * .85 + sstep(.04, .26, fbm(P / 9 + 4, 3, 7)) * .75)      # boue qui monte des pieds, taches
        a = np.exp(-(np.min(((P[:, None] - lampes[None]) ** 2).sum(2), 1) ** .5 / 2.1) ** 2) * .62
        return t, a
    for q, nm in corps:
        pat.pose(q, .9, sale)
    for q, nm in corps[1:]:                                     # le bout des membres, cache dans la couture : bourre et lueur
        P = getV(q).astype(float)
        k = sstep(-.5, -3.0, vt.at(vt.D, P))
        A = get_col(q, "tint")
        A[:, :3] = mel(A[:, :3], (1.5, 1.4, 1.5), k)
        A[:, 3] = np.maximum(A[:, 3], k * .5)
        set_col(q, "tint", A)
    o += [eti(q, nm) for q, nm in corps]
    for i, (q, nm) in enumerate(corps):
        o.append(eti(pat.points(q, (5.2, 5.4, 5.4, 5.6, 5.6)[i], 2.5, .60, "fil_clair" if i % 2 == 0 else "fil_noir", 2 + i, None, 24000, (36, 9, 14, 11, 11)[i]), nm))
    for i, (X, N, w) in enumerate(fen):
        o += [eti(q, "") for q in plaie(X, N, w, 30 + i, bourre=(6, 7, 4, 3)[i], fils_=(3, 3, 2, 1)[i])]
    o += [eti(q, "BRD") for q in plaie(Xd, Nd, 2.0, 41, bourre=5, fils_=2)]
    o += [eti(q, "JAD") for q in plaie(Xj * m1, Nj * m1, 1.9, 43, bourre=4, fils_=2)]
    # ---- les coutures des membres : couronnes de gros points, bourre qui deborde
    for vv, a, b, r_, sx in ((vg, EPG, COG, 7.5, 1), (vd, EPD, COD, 9.0, 1), (vj, HA, GE, 9.0, 1), (vj, HA, GE, 9.0, -1)):
        d = unit(b - a)
        X, N = anneau(vv, vv.D, a + d * r_, d, 14, .5, 16)
        X, N = X * (1, sx, 1), N * (1, sx, 1)
        o.append(eti(fige(points_(X, N, 5.4, 2.8, .82, "fil_clair", 3, .22, 5, True, .75)), ""))
        k = g.permutation(14)[:3]
        o += [eti(q, "") for q in etoupe(X[k] - d * (1, sx, 1) * 1.2, N[k] * .8 + d * (1, sx, 1) * .5, g.uniform(1.5, 2.3, 3), 7 + int(r_) + sx)]
    # ---- la tete : un sac, a demi vide
    vs = fonds([(ell3(tuple(C0), (12.0, 11.0, 13.0)), 0), (ell3(tuple(C0 + (4, 0, -7)), (9.4, 9.0, 7.4)), 4), (limb3([C0 + (-4, 6, 8), C0 + (-9, 10, 14.5), C0 + (-16, 12.5, 15.5), C0 + (-20, 13, 8)], [5.8, 4.2, 3.0, 1.5]), 3), (limb3([C0 + (-5, 0, -8), C0 + (-9, 0, -13)], [7.5, 6.0]), 3),
                ("-", ell3(tuple(C0 + (-1.5, -2.0, 2.5)), (10.0, 8.6, 10.4)), .6), ("-", ell3(tuple(C0 + (-3.5, -9.5, 11.5)), (10.5, 8.5, 9.5)), .8), ("-", ell3(tuple(C0 + (11.0, -4.6, 1.5)), (4.0, 2.9, 2.5)), .5),
                ("-", limb3([C0 + (10.5, -7.0, -5.4), C0 + (12.5, -3, -7.2), C0 + (13, 1.5, -6.6), C0 + (11, 6.0, -8.6)], [.6, 1.25, 1.0, .4], None, ((1, 0, 0), 3.0)), .3)], .62, 3)
    Ds = ronge(vs.D, vs, .55, 6, 5, .7)
    sac = vs.mesh(Ds, M["peint_toile"], 680, 1)
    P, N = getV(sac).astype(float), getN(sac).astype(float)
    a_ = np.arctan2(P[:, 1], P[:, 0] - C0[0] + 2)
    setV(sac, P + N * (.55 * np.sin(a_ * 9 + 2 * fbm(P / 7, 2, 3)) * sstep(C0[2] - 4, C0[2] - 12, P[:, 2]))[:, None])      # fronces du col
    fige(tailler(sac, 2.6, .28, 26, 4))
    ci = C0 + (-1.5, -2.0, 2.5)

    dedans = lambda P, N: (((P - ci) * N).sum(1) < 0) & (np.linalg.norm((P - ci) / (10.0, 8.6, 10.4), axis=1) < 1.13)      # face interieure du sac

    def toile(P, N):
        de = dedans(P, N)
        c = TOILE * (1 + .5 * fbm(P / 7, 3, 4))[:, None]
        c = mel(c, TOILE * (.42, .36, .34), sstep(.05, .28, fbm(P / 6 + 7, 3, 12)) * .8)
        c = mel(c, (.150, .055, .045), gs(P, C0 + (11, -5, -4), (6, 3.0, 5)) * .7)      # coulure rouillee sous le clou
        c = mel(c, TOILE * .35, sstep(C0[2] - 6, C0[2] - 14, P[:, 2]) * .7)
        return mel(c, VIOL * .8, de * .75)
    o.append(eti(teint(sac, toile, lambda P, N: .55 * dedans(P, N)), "TETE"))
    T = [net(H.blob(tuple(ci + (1.0, .6, -2.5)), (7.0, 6.2, 6.6), "ame_v", sub=2, rough=.35, seed=4), 0)]
    vb_ = [(-3.5, -11.5, 6.5), (-9, -8.5, 5.5), (-11.5, -3.5, 9), (-6.5, 1.0, 13.0), (2.5, -1.5, 12.5), (6.5, -7, 8.5), (4.5, -10.0, 4.5), (-8, -1, 12.0), (0, -11.5, 3.6)]
    Pb = np.array([C0 + q for q in vb_])
    T += etoupe(Pb, unit(Pb - ci), g.uniform(1.6, 2.6, 9), 3, paille=5)
    for a, b in (((-10.0, -4.5, 9.0), (4.0, -8.0, 9.5)), ((-6.0, .5, 13.0), (-5.5, -11.5, 6.5))):      # fils tendus sur le trou
        a, b = C0 + a, C0 + b
        T.append(net(tube(spline([a, (a + b) / 2 + (0, 0, 1.0), b], 6), [.5] * 6, 4, M["fil_clair"]), 60))
    p, n = vs.onto(vs.D, [C0 + (30, 4.8, 2.6)], (1, 0, 0), .3, 40)[0], unit((1, .38, .10))
    T += bouton(p, n, 3.7, "cuir_n", "fil_clair", 4, 1.5, 10)
    d = unit((1, -.30, .22))                                    # le clou
    q = C0 + (8.5, -4.6, 1.2)
    T.append(net(tube(np.array([q, q + d * 6.0, q + d * 7.0, q + d * 7.2, q + d * 8.0]), [.75, .85, .9, 2.3, 2.1], 7, M["peint_fer"]), 40))
    teint(T[-1], rouille)
    X = vs.onto(vs.D, [C0 + (30, y, z) for y, z in ((-6.6, -5.6), (-4.6, -6.6), (-2.4, -7.1), (-.2, -7.0), (2.2, -6.9), (4.6, -7.9))], (1, 0, 0), .2, 40)
    T.append(poignees(X, np.tile((0, .18, 1.0), (6, 1)), np.tile(unit((1, 0, -.15)), (6, 1)), 2.6, .46, "fil_noir", 1.1, 3))
    X = vs.onto(vs.D, [C0 + (x, 1.5 + .4 * x, 40) for x in (10, 6.5, 3, -.5)], (0, 0, 1), .1, 60)      # couture du crane
    T.append(points_(X, np.tile((.2, .1, 1.0), (4, 1)), 2.6, 1.8, .42, "fil_noir", 3, .2, 3))
    for q in T:
        o.append(eti(fige(q), "TETE"))
    # ---- mains : a gauche un gant bourre, a droite une grande patte aux clous
    MG, MD = POG + (3.0, .5, -7.0), POD + (3.5, 0, -10)
    LG = [(limb3([POG + (-.6, 0, 3), POG + (1, 0, -3), MG], [4.6, 3.4, 3.8]), 0), (ell3(tuple(MG), (3.4, 4.4, 5.0)), 2)]
    for dy, l in ((-3.4, 6.0), (-1.2, 7.5), (1.2, 7.2), (3.4, 5.6)):
        b = MG + (.6, dy, -3.6)
        LG.append((limb3([b, b + (2.4, dy * .1, -l * .55), b + (2.0, dy * .1, -l)], [1.7, 1.5, 1.0]), .8))
    LG.append((limb3([MG + (1.0, -3.4, 1.6), MG + (4.8, -4.8, -1.2), MG + (5.8, -3.8, -4.4)], [1.8, 1.5, 1.0]), .9))
    w_ = fonds(LG, .55, 2)
    q = w_.mesh(ronge(w_.D, w_, .35, 4, 5, .5), M["peint_cuirs"], 250, 1)
    o.append(eti(fige(teint(tailler(q, 2.0, .25, 28, 3), lambda P, N: ETO[1] * 1.15 * (1 + .6 * fbm(P / 5, 3, 4))[:, None])), "AVG"))
    LD = [(limb3([POD + (0, 0, 4), POD + (1, 0, -4), MD], [6.6, 5.6, 6.6]), 0), (ell3(tuple(MD), (5.4, 7.6, 7.6)), 3)]
    clous = []
    for i, (dy, l) in enumerate(((-6.0, 12.5), (-2.0, 15.0), (2.2, 14.0), (5.8, 11.0))):
        b = MD + (1.2, dy, -5.4)
        j1, j2 = b + (3.6, dy * .22, -l * .48), b + (3.0, dy * .30, -l)
        LD.append((limb3([b, j1, j2], [2.7, 2.4, 1.9]), 1.1))
        clous.append((np.array([j2 + (0, 0, 1.4), j2 + (.4, 0, -2.6), j2 + (-.6, 0, -7.6 + .6 * (i % 2))]), [1.25, .95, .10], np.ones(3), np.ones(3)))
    LD.append((limb3([MD + (2, 5.2, 2.5), MD + (8.0, 7.6, -2), MD + (9.2, 6.0, -7.5)], [2.9, 2.4, 1.8]), 1.2))
    clous.append((np.array([MD + (9.0, 6.2, -6.4), MD + (9.4, 5.8, -10), MD + (8.6, 5.0, -14)]), [1.2, .9, .1], np.ones(3), np.ones(3)))
    w_ = fonds(LD, .75, 2)
    q = w_.mesh(ronge(w_.D, w_, .55, 5, 9, .7), M["peint_toile"], 420, 1)
    o.append(eti(fige(teint(tailler(q, 2.8, .30, 26, 3), lambda P, N: mel(TOILE * .95, ETO[2] * .8, sstep(-.05, .1, fbm(P / 8, 2, 6))) * (1 + .5 * fbm(P / 5, 3, 4))[:, None] * mel(1.0, .55, sstep(MD[2] - 6, MD[2] - 18, P[:, 2])))), "AVD"))
    q = tuyaux(clous, "peint_fer", 5, 60)
    o.append(eti(fige(teint(q, rouille)), "AVD"))
    X, N = anneau(w_, w_.D, POD + (.8, 0, -2.5), (0, 0, 1), 11, .3, 16)
    o.append(eti(fige(points_(X, N, 4.0, 2.6, .66, "fil_noir", 3, .2, 6, True, .8)), "AVD"))
    X = w_.onto(w_.D, [MD + (-30, dy, dz) for dy, dz in ((-3, 5), (-1, 1.5), (.5, -2), (2.5, -5))], (-1, 0, 0), .2, 60)
    o.append(eti(fige(points_(X, np.tile((-1, 0, .1), (4, 1)), 3.0, 2.0, .5, "fil_noir", 3, .2, 6)), "AVD"))
    # ---- pieds : une botte crevee, un paquet de chiffons ficele
    vb = fonds([(limb3([(-6, 0, 4.6), (4, 0, 4.4), (13.5, .5, 3.8)], [5.0, 5.0, 4.0]), 0), (limb3([(-2, 0, 8), (-2, 0, 19)], [6.2, 6.8]), 3), ("-", ell3((-2, 0, 24), (5.6, 5.6, 6)), .4), ("-", box((0, 0, -10), (40, 20, 10)), .3)], .7, 3)
    q = vb.mesh(ronge(vb.D, vb, .5, 5, 5, .7), M["peint_cuirs"], 230, 1)
    fige(teint(tailler(q, 2.6, .28, 28, 5), lambda P, N: mel(np.array((.085, .050, .034)), (.160, .130, .100), sstep(7, 1, P[:, 2]) * .7) * (1 + .5 * fbm(P / 5, 3, 5))[:, None]))
    pose_(q, (0, 0, 9), (CH[0], CH[1], 0))
    o.append(eti(q, "PIG"))
    c = np.array((CH[0], CH[1], 0))
    for z, s_ in ((9.5, .5), (14.0, -.7)):
        X, N = anneau(vb, vb.D, (-1.5, 0, z), (.2, 0, 1), 9, .3, 16)
        o.append(eti(sangle(X @ rot(0, 0, 9).T + c, N @ rot(0, 0, 9).T, .9, .7, "peint_cuirs", (.045, .030, .026), True), "PIG"))
    vb = fonds([(limb3([(-7, 0, 5), (3, 0, 5.6), (11, 0, 4.4)], [5.6, 6.4, 4.4]), 0), (limb3([(-2, 0, 8), (-1, 0, 17)], [6.4, 6.4]), 3), ("-", box((0, 0, -10), (40, 20, 10)), .3)], .75, 3)
    q = vb.mesh(ronge(vb.D, vb, .9, 5, 15, 1.0), M["peint_toile"], 220, 1)
    fige(teint(tailler(q, 3.0, .30, 28, 5), lambda P, N: mel(TOILE * .75, (.110, .085, .062), sstep(12, 1, P[:, 2])) * (1 + .6 * fbm(P / 5, 3, 5))[:, None]))
    R9 = rot(0, 0, -14)
    pose_(q, (0, 0, -14), (CH[0], -CH[1], 0))
    o.append(eti(q, "PID"))
    L_ = []
    for c1, ax, in (((-1, 0, 13), (0, 0, 1)), ((-1, 0, 9), (-.5, .2, 1)), ((5, 0, 5), (1, .15, .3))):
        X, N = anneau(vb, vb.D, c1, unit(ax), 9, .35, 16)
        X = X @ R9.T + c * m1
        X[:, 2] = np.maximum(X[:, 2], .7)
        L_.append((np.concatenate([X, X[:1]]), .75, np.ones(3) * .9, np.ones(3) * .9))
    o.append(eti(fige(teint(tuyaux(L_, "peint_bourre", 4, 60), TOILE * .55)), "PID"))
    # ---- col de chiffon entortille, dechire en lanieres
    VIN = np.array((.112, .028, .032))
    a = np.linspace(-PI, PI, 25)
    Xc = []
    for i, an in enumerate(a[:-1]):
        d = np.array((math.cos(an), math.sin(an), 0))
        c = np.array((6.0, 0, 139.0)) + d * (10.2 + .8 * math.sin(3 * an + 1)) * (.88, 1.0, 0) + (0, 0, 2.6 * math.cos(an + 2.6) + .8 * math.sin(5 * an))
        q = vt.onto(vt.D, [c * (1, 1, 0) + (0, 0, 175)], (0, 0, 1), 1.6, 70)[0]
        c[2] = max(c[2], min(q[2], 150) if q[2] < 160 else 0)
        Xc.append(c)
    Xc = np.array(Xc + Xc[:1])
    rr = 3.0 + .8 * np.sin(a * 4 + 1)
    q = tube(Xc, rr, 7, M["peint_loque"])
    P, N = getV(q).astype(float), getN(q).astype(float)
    aa = np.arctan2(P[:, 1], P[:, 0] - 6)
    h_ = np.arctan2(P[:, 2] - np.interp(aa, a, Xc[:, 2]), np.hypot(P[:, 0] - 6, P[:, 1]) - 10.2)
    pl = np.sin(h_ * 3 + aa * 9)
    setV(q, P + N * (.75 * pl)[:, None])
    teint(q, lambda P, N: VIN * (1 + .5 * fbm(P / 5, 3, 8) + .35 * pl)[:, None])
    o.append(eti(fige(net(q, 40)), "GORGE"))
    A_, B_, Lq, wq = [], [], [], []
    for an, l, w0 in ((-2.75, 24, 5.0), (-2.2, 15, 4.2), (-1.65, 17, 4.4), (-1.0, 12, 3.8), (-.35, 15, 4.4), (.35, 19, 4.6), (1.05, 13, 4.0), (1.6, 19, 4.6), (2.15, 17, 4.4), (2.7, 31, 5.4), (3.1, 21, 4.8)):
        c = np.array([np.interp(an, a, Xc[:, i]) for i in range(3)])
        A_.append(c)
        B_.append((math.cos(an), math.sin(an), 0))
        Lq.append(l)
        wq.append(w0)
    for i, (c, d, l, w0) in enumerate(zip(A_, B_, Lq, wq)):      # les lanieres suivent l'epaule puis tombent
        d = np.array(d, float)
        s = np.cross((0, 0, 1.0), d)
        nn = 6
        G = np.zeros((nn, 3, 3))
        bz = g.uniform(-.8, .8)
        for j_, t in enumerate(np.linspace(0, 1, nn)):
            for m_, u in enumerate((-1, 0, 1)):
                w1 = w0 * (.8 + .4 * math.sin(PI * min(1, t * 1.3))) * (1 - .45 * (j_ == nn - 1))
                p = c + s * w1 * u + s * bz * l * .18 * t * t + d * (1.0 + l * (.95 * t - .55 * t * t)) + (0, 0, 1.6 - l * .80 * t ** 1.5)
                for _ in range(8):                             # posee sur le buste, jamais dedans
                    e_ = float(vt.at(vt.D, p[None])[0])
                    lim = 1.0 + .9 * (u == 0)
                    if e_ >= lim:
                        break
                    p = p + grad(vt, vt.D, p[None])[0] * (lim - e_)
                G[j_, m_] = p
        G[-1] += (0, 0, -1.0) * np.array([g.uniform(-.16, .20) * l for _ in range(3)])[:, None]
        q = feuille3(G, .5, "peint_loque")
        k = np.tile(np.repeat(np.linspace(0, 1, nn), 3), 2)
        teint(q, lambda P, N: VIN * g.uniform(.75, 1.15) * (1 + .45 * fbm(P / 5 + i, 3, 8))[:, None] * (1.05 - .55 * sstep(.6, 1, k))[:, None])
        set_col(q, "tt", k.astype(np.float32))
        o.append(eti(fige(q), "P1" if abs(B_[i][0] + 1) < .25 else "GORGE"))    # ---- ceinture de corde, lambeaux
    X, N = anneau(vt, vt.D, (0, 0, 94), (.06, .05, 1), 20, .7, 30)
    Xc = np.concatenate([X, X[:1]])
    o.append(eti(fige(net(tube(Xc, [1.3] * 21, 5, M["corde"]), 60)), ""))
    o.append(eti(fige(net(tube(Xc + np.array((0, 0, 2.3)), [1.1] * 21, 4, M["corde"]), 60)), ""))
    q = X[(np.arange(20) * 1)[np.argmax(X[:, 0] + .4 * X[:, 1])]]
    o.append(eti(cordon([q + (1, 0, 1), q + (3, 1, -4), q + (3.2, 2, -14), q + (2.2, 2.5, -22)], [1.0, .9, .8, 1.1], "peint_bourre", TOILE * .8, 5, 8), "P2"))
    cols = [ETO[0] * .75, VIN * .7, TOILE * .42, ETO[1] * .8, ETO[0] * .5]
    for nm, w0 in (("P2", 0), ("P3", PI)):
        A_, B_, Lq, cq = [], [], [], []
        for i, da in enumerate((-1.0, -.42, .22, .85)):
            an = w0 + da
            k = int(np.argmin(np.abs(np.angle(np.exp(1j * (np.arctan2(X[:, 1], X[:, 0]) - an))))))
            A_.append(X[k] + N[k] * .3 - (0, 0, .6))
            B_.append(N[k])
            Lq.append((26, 36, 22, 30)[(i + (w0 > 0)) % 4])
            cq.append(cols[(i * 2 + (w0 > 0)) % 5])
        o += [eti(q, nm) for q in loques(A_, B_, Lq, [3.4, 4.6, 2.8, 4.0], "peint_loque", cq, 8 + int(w0), 6, ec=.22)]
    # ---- pieces rapportees, une aiguille oubliee dans l'epaule
    for c, n, a, coins, robe, sd in (((3, 9, 112), (1, .5, 0), (0, 1, 0), [(-6, -7), (6, -6), (7, 6), (-5, 7)], ETO[1] * 1.2, 2), ((-9, -8, 116), (-1, -.3, .1), (0, 1, 0), [(-8, -7), (7, -8), (8, 7), (-6, 8)], TOILE * .9, 3)):
        o += [eti(q, "") for q in rapiece(vt, vt.D, c, n, a, coins, "peint_loque", robe, sd, 4, 3, .9, 6.2, 2.6, .62, "fil_noir")]
    q = EPD + (-4, -4, 7)
    d = unit((-.35, -.35, .9))
    o.append(eti(fige(net(tube(np.array([q - d * 4, q + d * 10, q + d * 14, q + d * 17]), [.55, .75, 1.1, .5], 5, M["acier"]), 40)), ""))
    X = spline([q + d * 15, q + d * 13 + (3, -3, 3), q + (6, -9, 6), q + (5, -11, -6), q + (3, -11, -16)], 12)
    o.append(eti(fige(net(tube(X, [.42] * 12, 4, M["fil_clair"]), 60)), ""))
    finir(o, "SM_C_Decousu", 14000, 1024, pied=(0, 60, .7), az=-34, el=16, vues=(("jeu", -38, 40), ("face", -18, 6), ("cote", -90, 4), ("dos", 142, 26), ("tete", -30, 40, .34, tuple(C0)), ("dessus", -90, 56)))


# ================================================================== 2. Flecheur
FLP = np.array([(.066, .092, .090), (.092, .044, .026), (.215, .150, .115), (.175, .128, .068)])      # drap vert-de-gris, cuir, peau cendree, toile


def flecheur():
    """Le tireur du meme peuple : une perche sous une capuche, un arc fait d'une cote de geant et d'un fil de la trame."""
    reset()
    commun()
    PS.GR["degats"] = .7
    peuple()
    etoffes("peint_etoffe", FLP)
    peinte("peint_oss", .62, edge=1.2, ao=7, bump=.6, bump_scale=.8, streak=(1, 1, .3), lo=.45, hi=1.35, genre=None)
    o = []
    g = np.random.default_rng(23)
    K_ = {k: np.array(q, float) for k, q in betes3_rig.FLE.items()}
    EP, CO, PO, HA, GE, CH, C0, GR, AH, AB, CQ0, CQ1 = (K_[k] for k in ("EP", "CO", "PO", "HA", "GE", "CH", "C0", "GR", "AH", "AB", "CQ0", "CQ1"))
    m1 = np.array((1, -1, 1))
    OSS, OSF = np.array((.430, .350, .235)), np.array((.150, .098, .056))
    CAP = np.array((.062, .060, .098))
    # ---- le corps
    vt = fonds([(ell3((0, 0, 85), (9.8, 12.2, 9.5)), 0), (ell3((0, 0, 98), (8.2, 9.6, 11)), 4), (ell3((0, 0, 115), (11.2, 14.2, 14)), 5), (ell3((-6, 0, 124), (9.5, 12.5, 9)), 5), (miy(ell3(tuple(EP), (6.8, 6.0, 7.2))), 3), (limb3([(1, 0, 130), (8, 0, 141)], [6.0, 4.8]), 4)], .95, 4)
    Dt = ronge(vt.D, vt, 1.1, 7, 14, 1.0)
    fen = []
    for p, d, n, w in (((11, -4, 116), (0, .35, -1), 8, 2.1), ((-13, 6, 122), (0, -.5, -1), 5, 1.9)):
        X, N = coule(None, vt.D, vt, p, d, n, 2.6, .0)
        fen.append((X, N, w))
        Dt = creve(vt, Dt, X, [.35 * w, .9 * w, w, .8 * w, .3 * w])
    buste = vt.mesh(Dt, M["peint_etoffe"], 1100, 1)
    vb = fonds([(limb3([EP, EP * .5 + CO * .5 + (0, .6, 0), CO], [5.6, 5.0, 4.3]), 0), (limb3([CO, CO * .5 + PO * .5, PO], [4.3, 4.5, 3.3]), 1.2)], .75, 4)
    bg = vb.mesh(ronge(vb.D, vb, .7, 6, 6, .7), M["peint_etoffe"], 340, 1)
    bd_ = vb.mesh(ronge(vb.D, vb, .7, 6, 19, .7), M["peint_etoffe"], 340, 1)
    vj = fonds([(limb3([HA + (0, 0, 2), HA * .5 + GE * .5 + (1.2, .5, 0), GE], [8.0, 6.8, 5.3]), 0), (limb3([GE, GE * .5 + CH * .5 + (-1.6, 0, 0), CH], [5.3, 5.2, 3.7]), 1.6)], .85, 4)
    Xj, Nj = coule(None, vj.D, vj, GE + (5, 0, 14), (0, .25, -1), 6, 2.4, 0)
    jg = vj.mesh(creve(vj, ronge(vj.D, vj, .8, 7, 11, .7), Xj, [.4, 1.4, 1.6, 1.3, .4]), M["peint_etoffe"], 360, 1)
    jd = vj.mesh(ronge(vj.D, vj, .9, 6, 23, .8), M["peint_etoffe"], 350, 1)
    for q in (bd_, jd):
        setV(q, getV(q) * m1)
        q.data.flip_normals()
    habille(o, [(buste, ""), (bg, "BRG"), (bd_, "BRD"), (jg, "JAG"), (jd, "JAD")], FLP, 46, 9, np.concatenate([X for X, N, w in fen] + [Xj]), (3.6, .30, 26), (22, 9, 9, 10, 10), vt)
    for i, (X, N, w) in enumerate(fen):
        o += [eti(q, "") for q in plaie(X, N, w, 60 + i, bourre=(5, 4)[i], fils_=(3, 2)[i])]
    o += [eti(q, "JAG") for q in plaie(Xj, Nj, 1.6, 63, bourre=3, fils_=2)]
    for s in (1, -1):
        couronne(o, vb, EP + unit(CO - EP) * 6.2, CO - EP, s, 70 + s, L=2.3, r=.7, pas=5.0, paille=2)
        couronne(o, vj, HA + unit(GE - HA) * 9.0, GE - HA, s, 74 + s, L=2.4, r=.7, pas=5.4, paille=2)
        X, N = anneau(vj, vj.D, GE * .45 + CH * .55, GE - CH, 10, .5, 12)      # jambieres ficelees
        o.append(eti(sangle(X * (1, s, 1), N * (1, s, 1), 1.0, .7, "peint_cuirs", (.050, .030, .022), True), "JAG" if s > 0 else "JAD"))
        X, N = anneau(vj, vj.D, GE * .2 + CH * .8, GE - CH + (2, 0, 0), 10, .5, 12)
        o.append(eti(sangle(X * (1, s, 1), N * (1, s, 1), 1.0, .7, "peint_cuirs", (.050, .030, .022), True), "JAG" if s > 0 else "JAD"))
    # ---- la tete dans l'ombre de la capuche
    vf = fonds([(ell3(tuple(C0 + (1, 0, -1)), (8.8, 8.0, 10.8)), 0), (ell3(tuple(C0 + (4.5, 0, -7)), (5.6, 5.6, 5.4)), 3), ("-", ell3(tuple(C0 + (9.6, -3.4, 1.4)), (3.4, 2.5, 1.8)), .5), ("-", limb3([C0 + (9.4, -4.6, -6.6), C0 + (11.4, -.5, -7.6), C0 + (9.4, 4.4, -5.6)], [.4, 1.0, .4], None, ((1, 0, 0), 3.0)), .3)], .5, 3)
    q = vf.mesh(ronge(vf.D, vf, .4, 5, 5, .6), M["peint_toile"], 520, 1)
    fige(tailler(q, 2.2, .28, 26, 4))
    o.append(eti(teint(q, lambda P, N: TOILE * .72 * (1 + .5 * fbm(P / 6, 3, 4))[:, None] * mel(1.0, .45, sstep(C0[0] + 6, C0[0] - 2, P[:, 0]))), "TETE"))
    o.append(eti(fige(net(H.blob(tuple(C0 + (3.4, -.6, -1.4)), (5.6, 5.0, 7.4), "ame_v", sub=1), 0)), "TETE"))
    X = vf.onto(vf.D, [C0 + (30, y, z) for y, z in ((-4.2, -6.9), (-1.6, -7.7), (1.0, -7.4), (3.4, -6.3))], (1, 0, 0), .15, 40)
    o.append(eti(fige(poignees(X, np.tile((0, .15, 1.0), (4, 1)), np.tile(unit((1, 0, -.1)), (4, 1)), 2.2, .42, "fil_noir", 1.0, 3)), "TETE"))
    c = vf.onto(vf.D, [C0 + (30, 3.5, 1.8)], (1, 0, 0), .2, 40)[0]      # l'oeil gauche : cousu d'une croix
    n = unit((1, .35, .1))
    o.append(eti(fige(poignees([c, c], [(0, 1, 1), (0, 1, -1)], [n, n], 2.3, .5, "fil_noir", 1.0, 3)), "TETE"))
    # ---- capuche
    vc = fonds([(ell3(tuple(C0 + (-1.5, 0, 1.0)), (13.2, 12.2, 15.0)), 0), (limb3([C0 + (-6, 0, 8), C0 + (-15, 2, 14), C0 + (-24, 5, 13), C0 + (-30, 7, 5)], [8.0, 5.0, 3.2, .8]), 4), (limb3([C0 + (-4, 0, -9), C0 + (-10, 0, -18)], [11.0, 11.5]), 5), (limb3([C0 + (6, 0, 14.5), C0 + (12.5, 0, 9.5)], [3.6, 1.6]), 3),
                ("-", ell3(tuple(C0 + (1.0, 0, -.5)), (11.6, 10.4, 13.2)), .5), ("-", ell3(tuple(C0 + (12, 0, -2.5)), (10.5, 8.6, 11.8)), .8), ("-", limb3([C0 + (-4, 0, -10), C0 + (-9, 0, -24)], [9.4, 9.8]), .5), ("-", box(tuple(C0 + (0, 0, -30)), (40, 40, 13)), .5), ("-", ell3(tuple(C0 + (-2, -9.5, 9.5)), (4.6, 4.0, 3.4), rot(38, 0, 20)), .4)], .62, 3)
    Dc = ronge(vc.D, vc, .8, 6, 15, 1.0)
    q = vc.mesh(Dc, M["peint_loque"], 980, 1)
    fige(tailler(q, 3.0, .32, 26, 6))
    ci = C0 + (1.0, 0, -.5)
    ins = lambda P, N: (((P - ci) * N).sum(1) < 0) & (np.linalg.norm((P - ci) / (11.6, 10.4, 13.2), axis=1) < 1.12)

    def capuche(P, N):
        c = CAP * (1.1 + .6 * fbm(P / 7, 3, 4))[:, None]
        c = mel(c, FLP[3] * 1.05, sstep(.10, .13, fbm(P / 9 + 2, 2, 12)) * 1.0)      # pieces d'une autre toile
        c = mel(c, (.030, .024, .022), sstep(.05, .3, fbm(P / 6 + 7, 3, 9)) * .6)
        return mel(c, (.012, .010, .018), ins(P, N) * 1.0)
    o.append(eti(teint(q, capuche), "TETE"))
    # bord de la capuche ourle, points
    a = np.linspace(.35, TAU - .35, 15) + PI / 2 * 0
    X = np.stack([np.zeros(15), 8.8 * np.sin(a), 11.6 * np.cos(a) - 1.6], 1)
    F_ = []
    for x in X:
        t = np.linspace(20, -6, 60)
        w_ = np.where(vc.at(Dc, C0 + x * 1.05 + np.array((1.0, 0, 0)) * t[:, None]) < 0)[0]
        F_.append(C0 + x * 1.05 + np.array((t[w_[0]] if len(w_) else 4.0, 0, 0)))
    F_ = np.array(F_)
    F_[:, 0] = np.convolve(np.pad(F_[:, 0], 2, mode="edge"), np.ones(5) / 5, "valid")
    o.append(eti(fige(teint(net(tube(F_ + (.2, 0, 0), [1.15] * 15, 5, M["peint_loque"]), 50), CAP * 1.7)), "TETE"))
    N_ = unit(np.stack([np.full(15, .5), np.sin(a), np.cos(a)], 1))
    o.append(eti(fige(points_(F_ + N_ * .9 + (-.8, 0, 0), N_, 4.6, 1.9, .5, "fil_clair", 3, .2, 5)), "TETE"))
    P_ = np.array([C0 + q for q in ((-2, -10.6, 12.4), (1.4, -11.6, 9.4), (-5.6, -11.0, 9.0))])      # la dechirure de la capuche
    o.append(eti(fige(net(H.blob(tuple(C0 + (-2.0, -7.6, 8.2)), (4.4, 3.0, 3.2), "ame_v", sub=1), 0)), "TETE"))
    o += [eti(q, "TETE") for q in etoupe(P_, unit(P_ - ci), [1.5, 1.3, 1.6], 77, paille=5)]
    Xh = np.array([C0 + q for q in ((-5.0, -9.6, 11.0), (-2.0, -10.8, 11.0), (1.2, -11.2, 9.6))])
    o.append(eti(fige(poignees(Xh, np.tile((.1, -.55, .8), (3, 1)), unit(Xh - ci), 4.0, .5, "fil_clair", .9, 3)), "TETE"))
    # ---- pelerine en lanieres
    dep = lambda an: vt.onto(vt.D, [np.array((-2 + 9.5 * math.cos(an), 9.5 * math.sin(an), 170))], (0, 0, 1), 1.0, 70)[0]
    LL = [(-2.9, 27, 5.2), (-2.3, 18, 4.6), (-1.8, 21, 4.8), (-1.25, 15, 4.4), (-.65, 13, 3.8), (.65, 14, 3.8), (1.25, 18, 4.6), (1.85, 15, 4.4), (2.4, 24, 5.0), (2.95, 33, 5.2)]
    for (an, l, w0), q in zip(LL, lanieres(vt, vt.D, dep, LL, lambda i: (CAP * 1.15, FLP[0] * .8, CAP * .8)[i % 3], 18)):
        o.append(eti(q, "P1" if l > 25 else "GORGE"))
    # ---- ceinture et pans de manteau
    X, N = anneau(vt, vt.D, (0, 0, 92), (.05, -.04, 1), 18, .6, 26)
    o.append(eti(sangle(X, N, 1.9, .9, "peint_cuirs", (.060, .034, .024), True), ""))
    o += [eti(fige(net(tube(np.array([X[0] + N[0] * 1.2 + (0, 2.4 * math.cos(b), 2.6 * math.sin(b)) for b in np.linspace(0, TAU, 9)]), [.55] * 9, 4, M["peint_fer"]), 40)), "")]
    teint(o[-1], rouille)
    cols = [FLP[0] * .85, CAP * .9, FLP[1], FLP[3] * .6]
    for nm, w0 in (("P2", 0), ("P3", PI)):
        A_, B_, Lq, wq, cq = [], [], [], [], []
        for i, (da, l, w_) in enumerate(((-1.15, 40, 4.6), (-.55, 24, 3.4), (.15, 20, 3.0), (.60, 28, 3.6), (1.15, 44, 4.8)) if w0 == 0 else ((-1.1, 36, 4.4), (-.45, 47, 5.0), (.25, 42, 4.8), (.95, 38, 4.4))):
            k = int(np.argmin(np.abs(np.angle(np.exp(1j * (np.arctan2(X[:, 1], X[:, 0]) - w0 - da))))))
            A_.append(X[k] + N[k] * .3 - (0, 0, .8))
            B_.append(N[k])
            Lq.append(l)
            wq.append(w_)
            cq.append(cols[(i * 2 + (w0 > 0)) % 4])
        o += [eti(q, nm) for q in loques(A_, B_, Lq, wq, "peint_loque", cq, 28 + int(w0), 6, ec=.16)]
    # ---- mains : la gauche tient l'arc, la droite pince la corde
    UZ = np.array((0, 0, 1.0))
    LG = [(limb3([PO + (-1, 0, 2.5), PO + (1.5, 0, -2), GR + (-3.4, .6, 1.2)], [3.5, 2.7, 3.0]), 0), (ell3(tuple(GR + (-2.6, 1.2, 0)), (2.6, 2.4, 4.4)), 1.6)]
    for dz in (-3.2, -1.1, 1.0, 3.1):
        c = GR + UZ * dz
        LG.append((limb3([c + (-2.6, 2.6, 0), c + (1.6, 3.0, 0), c + (3.2, .2, 0), c + (1.2, -2.6, 0)], [1.4, 1.3, 1.15, .9]), .5))
    LG.append((limb3([GR + (-3.0, -.4, 3.0), GR + (-1.4, -3.0, 4.6), GR + (1.8, -2.8, 5.0)], [1.5, 1.25, .9]), .6))
    LD = [(limb3([PO + (-1, 0, 2.5), PO + (1.5, 0, -2), PO + (3.6, 0, -6.4)], [3.5, 2.6, 3.1]), 0), (ell3(tuple(PO + (4.0, 0, -7.6)), (2.6, 3.8, 3.8)), 1.6)]
    for dy, l in ((-2.8, 6.4), (-.9, 8.0), (1.0, 7.8), (2.8, 6.2)):
        b = PO + (4.6, dy, -10.4)
        LD.append((limb3([b, b + (3.0, 0, -l * .42), b + (2.0, 0, -l * .85)], [1.35, 1.15, .7]), .6))
    LD.append((limb3([PO + (4.4, 2.6, -6.6), PO + (7.6, 3.6, -9.4), PO + (8.4, 2.4, -12.4)], [1.4, 1.15, .7]), .6))
    for Lq, nm, s in ((LG, "AVG", 1), (LD, "AVD", -1)):
        w_ = fonds(Lq, .42, 2)
        q = w_.mesh(ronge(w_.D, w_, .28, 3, 5, .5), M["peint_cuirs"], 330, 1)
        teint(q, lambda P, N: mel(FLP[1] * 1.3, FLP[2] * .7, sstep(-.05, .1, fbm(P / 5, 2, 6))) * (1 + .6 * fbm(P / 4, 3, 4))[:, None])
        if s < 0:
            setV(q, getV(q) * m1)
            q.data.flip_normals()
        o.append(eti(fige(net(q, 30)), nm))
    # ---- pieds : chausses de chiffon, une semelle clouee
    vs = fonds([(limb3([(-5.5, 0, 4.2), (3, 0, 4.2), (12, .4, 3.0)], [4.4, 4.4, 2.8]), 0), (limb3([(-1.5, 0, 7), (-1, 0, 15)], [4.8, 4.8]), 2.5), ("-", box((0, 0, -10), (40, 20, 10)), .3)], .6, 3)
    for s, nm, sd in ((1, "PIG", 5), (-1, "PID", 15)):
        q = vs.mesh(ronge(vs.D, vs, .6, 5, sd, .8), M["peint_toile"], 270, 1)
        fige(teint(tailler(q, 2.4, .28, 28, 5), lambda P, N: mel(FLP[3] * .75, (.050, .036, .026), sstep(11, 1, P[:, 2])) * (1 + .6 * fbm(P / 5, 3, sd))[:, None]))
        pose_(q, (0, 0, 9 * s), (CH[0], CH[1] * s, 0))
        o.append(eti(q, nm))
        X, N = anneau(vs, vs.D, (1.5, 0, 5), unit((1, .2, .5)), 9, .35, 14)
        X = X @ rot(0, 0, 9 * s).T + (CH[0], CH[1] * s, 0)
        X[:, 2] = np.maximum(X[:, 2], .6)
        o.append(eti(fige(teint(net(tube(np.concatenate([X, X[:1]]), [.6] * 10, 4, M["peint_bourre"]), 60), TOILE * .5)), nm))
    # ---- l'arc : une cote, un fil
    Xa = spline([AH, GR + (-10.5, 0, 54), GR + (-1.5, 0, 36), GR + (2.4, 0, 17), GR, GR + (.6, 0, -14), GR + (-1.0, 0, -31), GR + (-6.5, 0, -46), AB, AB + (-7, 0, -4)], 32)
    k = np.linspace(0, 1, 32)
    Ra = np.interp(k, [0, .1, .42, .52, .80, .90, .96, 1], [.7, 1.4, 2.35, 2.45, 2.0, 2.0, 3.2, 2.3]) * (1 + .09 * np.sin(k * 31) * (np.abs(k - .48) > .1))
    q = tube(Xa, Ra, 7, M["peint_oss"])
    P = getV(q).astype(float)                                   # section aplatie, dos aigu
    i = ((P[:, None] - Xa[None]) ** 2).sum(2).argmin(1)
    P[:, 1] = Xa[i, 1] + (P[:, 1] - Xa[i, 1]) * .66
    setV(q, P)
    teint(q, lambda P, N: mel(mel(OSS, OSF, sstep(-.05, .3, fbm(P * (1, 1, .3) / 4, 3, 5)) * .85), OSF * .6, sstep(.3, .9, np.abs(N[:, 1])) * .3))
    o.append(eti(fige(net(q, 34)), "LANT"))
    for z0, z1, n in ((-6.5, -2, 4), (5.5, 9, 3)):               # ligatures de la poignee
        for z in np.linspace(z0, z1, n):
            j_ = int(np.argmin(np.abs(Xa[:, 2] - GR[2] - z)))
            b = np.linspace(0, TAU, 8)
            o.append(eti(fige(net(tube(Xa[j_] + np.stack([2.75 * np.cos(b), 2.2 * np.sin(b), .5 * np.sin(b * .5)], 1), [.62] * 8, 4, M["fil_clair" if n == 3 else "peint_loque"]), 60)), "LANT"))
            if n == 4:
                teint(o[-1], (.120, .030, .034))
    for x in (AH + (.6, 0, -1.8), AB + (.8, 0, 2.6)):            # encoches : le fil fait des tours
        b = np.linspace(0, TAU, 7)
        for dz in (0, 1.2):
            o.append(eti(fige(net(tube(x + np.stack([1.9 * np.cos(b), 1.6 * np.sin(b), 0 * b + dz], 1), [.5] * 7, 4, M["fil_clair"]), 60)), "LANT"))
    NK = (AH + AB) / 2
    NK[2] = GR[2] + 1.4
    q = tuyaux([(np.array([AH, NK, AB]), [.42, .5, .42], (.42, .36, .26), (.42, .36, .26))], "peint_bourre", 4, 0)
    o.append(eti(fige(q), "LANT"))
    set_col(o[-1], "anim", np.concatenate([get_col(o[-1], "anim")[:, :1], np.full((12, 1), ETIQ.index("MOUL") / 64), get_col(o[-1], "anim")[:, 2:]], 1).astype(np.float32))
    for j_, (dz, l) in enumerate(((44, 13), (40, 9), (-37, 10))):  # amulettes de fil
        i = int(np.argmin(np.abs(Xa[:, 2] - GR[2] - dz)))
        X = np.array([Xa[i] + (1.2, 0, 0), Xa[i] + (1.8, .4, -l * .5), Xa[i] + (1.6, .2, -l)])
        o.append(eti(fige(tuyaux([(X, .32, (.3, .24, .15), (.3, .24, .15))], "peint_bourre", 3, 60)), "LANT"))
        o.append(eti(fige(net(teint(H.blob(tuple(X[-1]), (.9, .9, 1.7), "peint_oss", sub=1), OSS * .9), 30)), "LANT"))
    # ---- la fleche encochee, et le carquois
    def fleche_(a, d, l, tete=True):
        d = unit(d)
        u = unit(np.cross(d, (0, .3, 1)))
        w = np.cross(d, u)
        a = np.asarray(a, float)
        L = [fige(tuyaux([(np.array([a, a + d * l * .5, a + d * l]), [.55, .62, .5], OSF * 1.2, OSS * .8)], "peint_oss", 4, 40))]
        if tete:
            L.append(fige(lame2(a + d * (l - 2), a + d * (l + 9), u, 1.5, .7, "peint_fer", lambda P, N: rouille(P, N) * 1.2, (.5, 1.0, .75, .4, .03))))
            L.append(fige(net(tube(np.array([a + d * (l - 3.4), a + d * (l + .6)]), [1.0, .9], 5, M["fil_clair"]), 40)))
        P0 = [a + d * (2 + 1.2 * (i % 2)) for i in range(6)]
        L.append(fige(brins(P0, [d * .9 + (u if i < 3 else -u) * .55 + w * (.2 * (i % 3 - 1)) for i in range(6)], [7, 6, 5, 7, 6, 5], 1.1, (.105, .028, .032), (.050, .018, .024), "peint_loque", .05, 3, 5, .3, (.8, 1, .2), .2)))
        return L
    o += [eti(q, "P4") for q in fleche_(NK + (.6, -2.2, 0), (1, 0, 0), 50)]
    dq = unit(CQ1 - CQ0)
    vq = fonds([(limb3([CQ0, CQ1], [5.6, 7.2]), 0), ("-", limb3([CQ0 + dq * 10, CQ1 + dq * 8], [4.4, 5.9]), .4), ("-", ell3(tuple(CQ1 + dq * 9), (9, 9, 9)), .3)], .7, 3)
    q = vq.mesh(ronge(vq.D, vq, .7, 6, 25, .9), M["peint_cuirs"], 300, 1)
    o.append(eti(fige(teint(tailler(q, 3, .3, 28, 3), lambda P, N: mel((.090, .046, .028), (.040, .024, .020), sstep(-.1, .2, fbm(P / 6, 3, 3))))), ""))
    for t in (.25, .82):
        X, N = dehors_(vq, vq.D, CQ0 + (CQ1 - CQ0) * t, dq, 10, .5, 16)
        o.append(eti(sangle(X, N, 1.1, .7, "peint_cuirs", FLP[3] * .5, True), ""))
    X, N = anneau(vt, vt.D, (0, 0, 112), unit((.1, .55, .84)), 18, .9, 30)      # baudrier
    o.append(eti(sangle(X, N, 1.7, .8, "peint_cuirs", (.066, .036, .024), True), ""))
    for i in range(5):
        a_ = CQ0 + dq * 24 + g.normal(0, 1.8, 3)
        L = fleche_(CQ1 + dq * g.uniform(8, 15) + g.normal(0, 2.0, 3) + unit(np.cross(dq, (0, 0, 1))) * (i - 2) * 1.5, a_ - CQ1 - dq * 12, 22, False)
        o += [eti(q, "") for q in L]
    finir(o, "SM_C_Flecheur", 14000, 1024, pied=(0, 60, .7), az=-34, el=16, vues=(("jeu", -38, 40), ("face", -18, 6), ("cote", -90, 4), ("dos", 142, 26), ("tete", -30, 24, .34, tuple(C0)), ("dessus", -90, 56)))


# ================================================================== Betail : outils communs
def pattes4(V, a, b, c, d, e, f):
    """Volumes des quatre pattes.  a, b : avant et arriere en haut ; c : coude et genou ; d : canon ; e : articulations ; f : fusion avec le corps."""
    EP, CO, CA, BO, HA, GE, JR, CH = (np.array(V[k], float) for k in ("EP", "CO", "CA", "BO", "HA", "GE", "JR", "CH"))
    return [(miy(limb3([EP, CO], [a, c])), f), (miy(limb3([CO, (CO + CA) / 2, CA], [c, c * .78, d * 1.05])), f * .4), (miy(ell3(tuple(CA + (.5, 0, 0)), (e, e * .95, e * 1.1))), 1.2), (miy(limb3([CA, BO], [d, d * .92])), 1.2), (miy(ell3(tuple(BO), (e, e, e * .85))), 1.2),
            (miy(limb3([HA, GE], [b, c * 1.15])), f), (miy(limb3([GE, (GE + JR) / 2 + (0, 0, -.5), JR], [c * 1.1, c * .8, d * 1.05])), f * .4), (miy(ell3(tuple(JR + (-.6, 0, .4)), (e * 1.05, e * .9, e * 1.15))), 1.2), (miy(limb3([JR, CH], [d, d * .95])), 1.2), (miy(ell3(tuple(CH), (e, e, e * .85))), 1.2)]


def cote4(V):
    """Etiquettes des pattes sur une peau d'un seul tenant."""
    za, zr = V["CO"][2] + (V["EP"][2] - V["CO"][2]) * .35, V["GE"][2] + (V["HA"][2] - V["GE"][2]) * .35
    r0 = (V["EP"][2] - V["CO"][2]) * .56                       # portee de l'os : le ventre reste au corps

    def f(P):
        P = np.asarray(P, float)
        A = P * (1, 0, 1) + np.abs(P[:, 1:2]) * (0, 1, 0)
        g_ = np.full(len(P), "", object)
        for z, k, L in ((za, "BR", ("EP", "CO", "CA", "BO", "SB")), (zr, "JA", ("HA", "GE", "JR", "CH", "PB"))):
            d = np.min([SQ_dist(A, np.array(V[a], float), np.array(V[b], float)) for a, b in zip(L[:-1], L[1:])], 0)
            q = (P[:, 2] < z) & (d < r0 * (1 - .25 * sstep(z * .9, z, P[:, 2])))
            g_[q & (P[:, 1] > 0)], g_[q & (P[:, 1] <= 0)] = k + "G", k + "D"
        return g_
    return f


def SQ_dist(P, a, b):
    t = np.clip((P - a) @ (b - a) / max(1e-9, (b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(P - a - t[:, None] * (b - a), axis=1)


def sabots4(o, V, dx, dy, dz, ec, c0, c1, n=46, seed=80, mat="peint_corne", ergots=0):
    """Huit onglons ; dx, dy, dz : demi-taille d'un onglon ; ec : ecart au milieu."""
    for a, b, nm in (("SB", "SA", "BR"), ("PB", "PA", "JA")):
        m = (np.array(V[a], float) + V[b]) / 2
        for s in (1, -1):
            c = nm + ("G" if s > 0 else "D")
            for i, e_ in enumerate((-ec, ec)):
                q = bloc_((m[0] + .5, s * m[1] + e_, dz), (dx, dy, dz), seed + i + 7 * s + len(o), c0, n, (0, 0, e_ * 1.6), .5, 1, mat, .05, lambda P, N, C: mel(C, c1, sstep(dz, 2 * dz, P[:, 2]) * .6), .08, 0)
                Q = getV(q)
                Q[:, 0] -= (Q[:, 2] - dz) * .55
                Q[:, 2] = np.maximum(Q[:, 2], .05)
                setV(q, Q)
                o.append(eti(net(q, 34), c))
            if ergots:
                k = np.array((V[b][0] - .2, s * V[b][1], V["BO"][2] * .95))
                o.append(eti(fige(epines([k + (0, d, 0) for d in (-ec * 1.1, ec * 1.1)], [(-.5, d, -.8) for d in (-.3, .3)], [ergots] * 2, ergots * .35, mat, c0, c1, 4, 3, .1)), c))


def oeil4(o, c, n, R, iris, seed=0, fente=True, nm="TETE", lum=.18):
    """OEil de bete a proie : boule d'ambre sale, pupille couchee."""
    for s in (1, -1):
        c_, n_ = np.array(c, float) * (1, s, 1), unit(np.array(n, float) * (1, s, 1))
        b = H.blob(tuple(c_), (R, R, R), "peint_oeil", sub=1)
        o.append(eti(fige(net(teint(b, lambda P, N: np.asarray(iris, float) * (1 - .5 * sstep(.3, .9, np.abs((P - c_)[:, 2]) / R))[:, None], lambda P, N: lum), 0)), nm))
        t = unit(np.cross((0, 0, 1), n_))
        q = H.blob((0, 0, 0), (R * .16, R * (.62 if fente else .42), R * (.24 if fente else .42)), "peint_oeil", sub=1)
        P = getV(q)
        setV(q, c_ + n_ * R * .96 + P[:, :1] * n_ + P[:, 1:2] * t + P[:, 2:3] * np.cross(n_, t))
        o.append(eti(fige(net(teint(q, (.006, .005, .005)), 0)), nm))


def corne_(X, R, seg, c0, c1, seed, bagues=0.0, nb=20, mat="peint_corne", plat=1.0):
    """Corne : tube annele, use, pointe claire.  bagues : creux des anneaux."""
    n = len(X)
    k = np.linspace(0, 1, n)
    R = np.interp(k, np.linspace(0, 1, len(R)), R) * (1 + bagues * np.where(np.arange(n) % 2, 1, -1) * sstep(1, .75, k))
    q = tube(X, R, seg, M[mat])
    if plat != 1:
        P = getV(q).astype(float)
        i = ((P[:, None] - X[None]) ** 2).sum(2).argmin(1)
        P[:, 1] = X[i, 1] + (P[:, 1] - X[i, 1]) * plat
        setV(q, P)
    P = getV(q).astype(float)
    i = ((P[:, None] - np.asarray(X)[None]) ** 2).sum(2).argmin(1)
    a = np.where(i % 2, 1.18, .62) if bagues else np.ones(len(P))
    g = np.random.default_rng(seed)
    setV(q, P + g.normal(0, .03 * float(np.max(R)), P.shape))
    return fige(net(teint(q, lambda P, N: mel(c0, c1, sstep(.05, 1, k[i]))[:] * (a * (1 + .5 * fbm(P / 5, 3, seed)))[:, None]), 38))


def matieres4():
    peinte("peint_peau", .72, edge=.8, ao=8, bump=1.0, bump_scale=.6, lo=.5, hi=1.25, genre=None)
    peinte("peint_poil", .92, edge=.7, ao=9, bump=.6, bump_scale=1.0, streak=(1, 1, .35), lo=.6, hi=1.2, genre=None)
    peinte("peint_corne", .56, edge=1.4, ao=5, bump=.7, bump_scale=.9, lo=.5, hi=1.3, genre="bois")
    peinte("peint_mousse", .94, edge=.7, ao=5, bump=.5, genre=None)
    peinte("peint_cuirs", .66, edge=1.3, ao=4, bump=.6, bump_scale=1.0, lo=.5, hi=1.3, genre="cuir")
    peinte("peint_loque", .92, edge=1.0, ao=5, bump=.8, bump_scale=1.0, lo=.55, hi=1.25, genre="tissu")
    peinte("peint_fer", .55, .55, edge=1.8, ao=4, bump=.6, lo=.4, hi=1.5, genre="cuir")
    peinte("peint_oeil", .14, lueur_=True, edge=.2, ao=1, bump=0, genre=None)
    mk("fil_clair", (.36, .29, .19), .85, 0, lo=.5, hi=1.3, edge=1, ao=2)
    mk("fil_noir", (.030, .026, .032), .8, 0, lo=.5, hi=1.5, edge=1, ao=2)


MO0, MO1 = np.array((.052, .076, .022)), np.array((.130, .165, .045))      # mousse


def toison(corps, pas, sens, l, w, ou, seed, robe, mat="peint_poil", c0=.55, c1=1.5, lift=.25, arc=.45, n=9999, mi=.68, gros=1.18, tir=16000):
    """Laine cordee : meches de neuf triangles, etroites a la racine, grosses et rondes vers le bout, qui rebiquent."""
    P, N = surface(corps, tir, seed, ou)
    k = espace(P, pas)[:n]
    P, N = P[k], N[k]
    m = len(P)
    g = np.random.default_rng(seed + 50)
    d = np.asarray(sens(P, N), float) * np.ones((m, 3)) + g.normal(0, .20, (m, 3))
    d = unit(unit(d - N * ((d * N).sum(1) * .9)[:, None]) + N * lift)
    L_, W_ = l(P) * g.uniform(.72, 1.28, m), w(P) * g.uniform(.8, 1.25, m)
    s = unit(np.cross(d, N))
    cb = g.normal(0, .20, m) * L_
    V = []
    for t, q in ((0, .62), (mi, gros)):
        X = P - N * (W_ * .5)[:, None] + d * (L_ * t)[:, None] + N * (L_ * arc * (t - .75 * t * t))[:, None] + s * (cb * t * t)[:, None]
        V += [X - s * (W_ * q)[:, None], X + N * (W_ * q * .95)[:, None], X + s * (W_ * q)[:, None]]
    V.append(P + d * L_[:, None] * .98 + N * (L_ * arc * .42)[:, None] + s * cb[:, None] * 1.5)      # le bout remonte
    V = np.stack(V, 1)
    o0 = np.arange(m) * 7
    F = [tuple(int(o_ + q) for q in f_) for o_ in o0 for f_ in ((0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6))]
    q = mesh("toison", V.reshape(-1, 3), F, M[mat])
    B2.bpy_normales(q) if hasattr(B2, "bpy_normales") else None
    c = robe(P, N) * g.uniform(.78, 1.20, m)[:, None]
    f = np.array([c0 * .7, c0, c0 * .7, 1.0, 1.25, 1.0, c1])
    teint(q, np.clip(c[:, None] * f[None, :, None], 0, .92).reshape(-1, 3))
    return fige(net(q, 34))


# ================================================================== 3. Lainier
def lainier():
    """Mouton de montagne : une laine de nuit que la mousse a prise, deux cornes en colimacon, une cloche de fer battu."""
    reset()
    commun()
    PS.GR["degats"] = .5
    matieres4()
    o = []
    g = np.random.default_rng(31)
    V = betes3_rig.LAI
    LN0, LN1 = np.array((.040, .034, .037)), np.array((.128, .106, .092))
    PO, PC = np.array((.036, .030, .030)), np.array((.300, .245, .180))
    CL = np.array(V["LC"], float)
    L = [(limb3([(-36, 0, 64), (-6, 0, 61), (26, 0, 64)], [16.5, 19.5, 18.0]), 0), (ell3((-34, 0, 70), (14, 14, 11)), 5), (ell3((20, 0, 74), (15, 13, 11)), 6), (miy(ell3((-31, 10, 55), (11, 8, 13))), 6), (miy(ell3((21, 9.5, 54), (10, 8, 13))), 6), (limb3([(26, 0, 68), (37, 0, 76), (45, 0, 86)], [15.5, 12.0, 9.0]), 7),
         (ell3((49, 0, 91), (8.8, 7.8, 7.4)), 3), (limb3([(52, 0, 87), (61, 0, 79.5), (68.5, 0, 73.5)], [7.8, 6.6, 5.2]), 3), (miy(ell3((56, 5.0, 87.5), (4.2, 2.6, 1.9))), 1.2), (ell3((70.5, 0, 73.0), (4.0, 4.8, 3.8)), 1.5), ("-", miy(ell3((74, 2.5, 74.2), (1.8, 1.0, 1.2))), .5),
         (limb3([(-42, 0, 74), (-50, 0, 63), (-52, 0, 53)], [5.0, 4.6, 3.6]), 3)]
    v = fonds(L + pattes4(V, 7.0, 8.0, 4.2, 2.35, 3.1, 4), .95, 5)
    D = ronge(v.D, v, 1.2, 9, 3, 1.2)
    corps = v.mesh(D, M["peint_peau"], 2500, 1)
    fige(tailler(corps, 3.4, .34, 28, 3))
    nez = lambda P: sstep(51, 56, P[:, 0] + .25 * (92 - P[:, 2]))      # 1 : tete nue
    canon = lambda P: sstep(40, 34, P[:, 2] + .0 * P[:, 0]) * (P[:, 0] < 48)

    def peau(P, N):
        c = LN0 * (1.0 + .5 * fbm(P / 8, 3, 2))[:, None]
        t = PO * (1 + .6 * fbm(P / 5, 3, 7))[:, None]
        t = mel(t, PC * 1.25, sstep(4.6, 3.0, np.abs(P[:, 1]) + 1.6 * fbm(P / 3, 2, 4)) * sstep(52, 55, P[:, 0]) * sstep(-.3, .1, N[:, 2]) * sstep(72, 69, P[:, 0]))      # liste blanche
        t = mel(t, PC * .9, sstep(64, 68, P[:, 0]) * sstep(74, 71, P[:, 2]))
        return mel(mel(c, t, np.maximum(nez(P), canon(P))), (.060, .044, .030), sstep(18, 6, P[:, 2]) * .5)
    o.append(teint(corps, peau))
    partie = cote4(V)
    eti(corps, partie)
    # ---- la laine, en grosses meches qui tombent, la mousse sur le dos
    ax = unit((.80, 0, .60))                                    # le collier serre la laine
    cc = np.array((33.5, 0, 71.0))

    def ou(P):
        x, y, z = P.T
        r = (1 - nez(P)) * (z > 37 + 3 * fbm(P / 6, 2, 5)) * (np.abs((P - cc) @ ax) > 2.6)
        r = r * (np.linalg.norm((P - CL - (-5, 0, 2)) * (1, 1, .8), axis=1) > 9) * ((np.abs(x + 14) > 8.5) | (np.abs(z - 67) > 8) | (y > 0))      # rien sur la cloche ni sur la piece
        return r * np.where((z < 48) & (np.abs(y) < 5) & (np.abs(x) < 26), .25, 1) * (x > -50)

    def sens(P, N):
        x, y, z = P.T
        d = np.stack([-.45 + 0 * x, np.sign(y) * .42 * sstep(0, 5, np.abs(y)), -1.0 + 0 * x], 1)
        return d + (np.array((-.75, 0, .25)) - d) * (sstep(40, 48, x) * sstep(86, 92, z))[:, None]

    def robe(P, N):
        c = mel(LN0 * 1.1, LN1, sstep(-.25, .30, fbm(P / 13, 3, 3)))
        c = mel(c, (.200, .150, .100), sstep(.14, .30, fbm(P / 9 + 6, 2, 14)) * .6)      # laine roussie par le soleil
        return mel(c, mel(MO0, MO1, sstep(-.1, .25, fbm(P / 6, 2, 9))) * (1.0, .92, 1.2), sstep(-.04, .14, fbm(P / 15 + 3, 3, 8) + .20 * (N[:, 2] - .75)) * sstep(62, 72, P[:, 2]) * sstep(34, 24, P[:, 0]) * .80)
    ln = lambda P: 11.0 + 3.0 * sstep(66, 50, P[:, 2]) - 4.5 * sstep(38, 46, P[:, 0])
    o.append(eti(toison(corps, 4.05, sens, ln, lambda P: 2.45 - .5 * sstep(38, 46, P[:, 0]), ou, 3, robe), partie))
    P, N = surface(corps, 5000, 12, lambda P: (P[:, 2] > 72) * (P[:, 0] < 24) * (P[:, 0] > -46))
    k = espace(P, 3.0)
    k = k[fbm(P[k] / 15 + 3, 3, 8) > .0][:84]
    o.append(fige(brins(P[k] + N[k] * 2.2, N[k] + g.normal(0, .45, (len(k), 3)), g.uniform(4, 7.5, len(k)), g.uniform(.45, .8, len(k)), MO0, MO1 * 1.3, "peint_mousse", .45, 2, 5, .3)))
    # ---- machoire, yeux, oreilles
    vm = fonds([(limb3([(51, 0, 79.5), (60, 0, 73), (67.5, 0, 68.5)], [5.0, 4.0, 2.8]), 0)], .7, 3)
    o.append(eti(fige(teint(tailler(vm.mesh(vm.D, M["peint_peau"], 130, 1), 2, .3, 28, 2), lambda P, N: mel(PO, PC * .7, sstep(62, 67, P[:, 0])))), "MACH"))
    oeil4(o, (57.8, 6.0, 86.0), (.45, .9, .10), 1.75, (.80, .48, .10))
    for s, nm in ((1, "ORG"), (-1, "ORD")):
        a, b = np.array(V["O0"], float) * (1, s, 1), np.array(V["O1"], float) * (1, s, 1)
        d, n_ = b - a, unit((.55, 0, .55))
        w = unit(np.cross(d, n_))
        G = np.array([[a + d * t + w * r * u + n_ * (abs(u) * r * .45 - 1.0 * math.sin(PI * t)) for u in (-1, 0, 1)] for t, r in ((0, 1.6), (.35, 3.5), (.70, 3.0), (1, .5))])
        o.append(eti(fige(teint(feuille3(G, .7, "peint_peau"), lambda P, N: mel(PO * 1.3, (.150, .078, .062), sstep(.1, .5, N @ n_)))), nm))
    # ---- cornes en colimacon
    th = np.radians(np.linspace(78, 78 + 505, 31))
    k = np.linspace(0, 1, 31)
    r = 11.4 - 6.6 * k ** .9
    XC = np.stack([43.5 + 1.5 * k + r * np.cos(th), 6.0 + 15.5 * k ** 1.15, 88.0 - 1.0 * k + r * np.sin(th)], 1)
    for s, nm in ((1, "ORG"), (-1, "ORD")):
        n = 31 if s > 0 else 27                                # la droite est cassee
        X = (XC * (1, s, 1))[:n]
        o.append(eti(corne_(X, np.interp(np.linspace(0, n / 31, 6), np.linspace(0, 1, 6), [4.9, 5.0, 4.2, 3.3, 2.2, .5]), 7, (.200, .150, .092), (.400, .330, .225), 5 + s, .075), "TETE"))
    # ---- sabots
    sabots4(o, V, 4.6, 2.1, 2.9, 2.2, (.042, .034, .030), (.110, .084, .060), 46, 80, "peint_corne", 2.2)
    # ---- collier, cloche
    X, N = dehors_(v, v.D, cc, ax, 16, 1.0, 26)
    o.append(eti(sangle(X, N, 2.0, 1.1, "peint_cuirs", (.150, .046, .036), True), ""))
    q = lathe([(.6, 5.4), (2.0, 5.2), (3.2, 3.6), (3.6, .5), (4.3, -3.4), (5.4, -5.6), (4.6, -5.4), (3.0, -3.0), (0.2, 0)], 9, M["peint_fer"])
    P = getV(q)
    P[:, 1] *= 1.22
    setV(q, P + CL)
    o.append(eti(fige(teint(net(q, 34), lambda P, N: mel(mel((.62, .40, .15), (.28, .150, .065), sstep(-.1, .3, fbm(P / 2.6, 3, 4))), (.110, .210, .160), sstep(.10, .35, fbm(P / 3 + 5, 2, 8)) * .7))), "LANT"))
    o.append(eti(fige(net(teint(H.blob(tuple(CL - (0, 0, 6.2)), (1.4, 1.4, 1.7), "peint_fer", sub=1), (.07, .055, .05)), 30)), "LANT"))
    b = np.linspace(0, TAU, 8)
    o.append(eti(fige(teint(net(tube(np.stack([CL[0] + 0 * b, CL[1] + 1.7 * np.cos(b), CL[2] + 6.6 + 2.2 * np.sin(b)], 1), [.6] * 8, 4, M["peint_fer"]), 50), (.10, .08, .07))), "LANT"))
    # ---- la marque du troupeau : un carre d'etoffe cousu au flanc
    c = v.onto(D, [(-14, -60, 67)], (0, -1, 0), 3.4, 90)[0]
    U, W_ = np.array((1.0, 0, .12)), np.array((-.10, .25, 1.0))
    G = np.array([[v.onto(D, [np.array((c[0], -60, c[2])) + U * u * 8.6 + W_ * w * 7.4 + g.normal(0, .5, 3)], (0, -1, 0), 3.6 + g.uniform(0, .8), 90)[0] for u in (-1, 0, 1)] for w in (1, 0, -1)])
    o.append(fige(teint(feuille3(G, .8, "peint_loque"), lambda P, N: np.array((.190, .058, .044)) * (1 + .5 * fbm(P / 4, 3, 5))[:, None])))
    Pp = [G[0, 0], G[0, 1], G[0, 2], G[1, 2], G[2, 2], G[2, 1], G[2, 0], G[1, 0]]
    cg = G.mean((0, 1))
    o.append(fige(poignees(np.array(Pp) + (0, -.6, 0), [unit(q - cg) for q in Pp], [(0, -1.0, .1)] * 8, 3.4, .5, "fil_clair", .8, 3)))
    finir(o, "SM_C_Lainier", 10000, 1024, pied=(0, 40, .5), az=-36, el=16, vues=(("jeu", -38, 40), ("face", -20, 8), ("cote", -90, 4), ("dos", 142, 28), ("tete", -34, 26, .42, (54, 0, 82)), ("dessus", -90, 56)))


# ================================================================== 4. Cornebrousse
def cornebrousse():
    """Vache-buffle des herbages : la prairie lui pousse sur la bosse, deux longues cornes, une robe rapiecee de roux."""
    reset()
    commun()
    PS.GR["degats"] = .6
    matieres4()
    o = []
    g = np.random.default_rng(41)
    etoffes("peint_robe", [(.270, .220, .160), (.200, .072, .034), (.205, .165, .122), (.118, .042, .025)], genre=None)
    V = betes3_rig.COR
    CR, RO, ROF, SO = np.array((.270, .220, .160)), np.array((.200, .072, .034)), np.array((.095, .034, .020)), np.array((.050, .036, .030))
    HE0, HE1, PA0, PA1 = np.array((.060, .084, .024)), np.array((.190, .215, .060)), np.array((.170, .125, .052)), np.array((.430, .345, .165))
    L = [(limb3([(-60, 0, 105), (-12, 0, 98), (34, 0, 103)], [24, 30, 28]), 0), (ell3((26, 0, 116), (30, 15, 19)), 9), (ell3((-60, 0, 114), (19, 17, 14)), 8), (miy(ell3((-52, 15, 96), (19, 12, 24))), 8), (miy(ell3((33, 14, 92), (16, 11, 24))), 8),
         (limb3([(42, 0, 104), (62, 0, 106), (76, 0, 110)], [23, 18, 14]), 10), (limb3([(40, 0, 84), (60, 0, 88), (76, 0, 96)], [9, 6, 5]), 6), (ell3((81, 0, 112), (13, 12.5, 12)), 5), (ell3((80, 0, 121), (7, 11, 5)), 3), (limb3([(86, 0, 107), (102, 0, 94), (114, 0, 84)], [12.0, 9.6, 8.2]), 4),
         (ell3((117.5, 0, 82), (6.4, 8.4, 6.4)), 2.5), (miy(ell3((90, 8.4, 113), (6.0, 3.6, 2.8))), 1.6), (miy(ell3((92, 7.4, 100), (8, 3.0, 5))), 2), ("-", miy(ell3((123.4, 4.0, 84.4), (2.8, 1.7, 2.0))), .8), ("-", limb3([(118, 0, 74), (110, 0, 80)], [.6, .6], None, ((0, 1, 0), 14)), .5),
         (miy(ell3((-66, 9, 117), (7, 4, 5))), 3), ("-", miy(ell3((-38, 27, 112), (12, 6, 9))), 7)]
    v = fonds(L + pattes4(V, 11.5, 14, 7.6, 4.3, 5.6, 7), 1.55, 7)
    D = ronge(v.D, v, 1.6, 15, 3, 1.6)
    corps = v.mesh(D, M["peint_robe"], 3250, 1)
    fige(tailler(corps, 5.2, .42, 26, 3))
    COLS = np.array([CR, RO, CR * .78, ROF * 1.25])
    pat = Rapiecage(getV(corps).astype(float), 24, COLS, 12, 13.0)

    def usure(P, N):
        x, z = P[:, 0], P[:, 2]
        t = np.ones((len(P), 3)) * (1 + .5 * fbm(P / 12, 3, 2))[:, None]
        t = mel(t, (.24, .24, .30), sstep(84, 96, x + .3 * (100 - z)) * .85)      # face sombre
        t = mel(t, (.30, .28, .30), sstep(46, 26, z) * (x < 70) * .85)
        return mel(t, (.34, .30, .28), sstep(26, 6, z) * .4 + .4 * sstep(-.3, -.8, N[:, 2]) * (z > 60)), 0

    def robe(P, N):
        P = np.asarray(P, float)
        return COLS[pat.dist(P)[0].argmin(1)] * usure(P, N)[0]
    pat.pose(corps, 1.2, usure)
    o.append(corps)
    partie = cote4(V)
    eti(corps, partie)
    # ---- poil long : fanon, epaules, toupet, coudes
    def ou(P):
        x, y, z = P.T
        r = sstep(14, 30, x) * sstep(114, 100, z) * (x < 74) * (z > 58)                      # tablier
        r = np.maximum(r, sstep(70, 76, x) * sstep(112, 117, z) * (x < 90))                     # toupet
        r = np.maximum(r, ((z < 70) & (z > 48) & (x > -4) & (x < 60)) * .55)
        return np.maximum(r, ((z < 82) & (np.abs(y) < 13) & (x > -46) & (x < 20)) * .30)
    sens = lambda P, N: np.stack([np.where(P[:, 0] > 72, .55, -.30), np.sign(P[:, 1]) * .12, -1.0 + 0 * P[:, 0]], 1)
    o.append(eti(toison(corps, 5.6, sens, lambda P: 15 + 7 * sstep(100, 78, P[:, 2]) * (P[:, 0] > 20), lambda P: 3.3 + 0 * P[:, 0], ou, 5, lambda P, N: robe(P, N) * .75, "peint_poil", .55, 1.35, .22, .30, 190), partie))
    # le poil ras du dos et de la croupe, en epis couches
    ou2 = lambda P: (P[:, 0] < 16) * (P[:, 2] > 72) * np.where(fbm(P / 16 + 4, 2, 17) > -.10, 1, .15)
    o.append(eti(toison(corps, 7.4, lambda P, N: np.stack([-1.0 + 0 * P[:, 0], np.sign(P[:, 1]) * .15, -.55 + .3 * (P[:, 2] > 116)], 1), lambda P: 12.0 + 0 * P[:, 0], lambda P: 3.5 + 0 * P[:, 0], ou2, 15, lambda P, N: robe(P, N) * 1.0, "peint_poil", .72, 1.22, .06, .10, 190, .55, 1.0), partie))
    # ---- la criniere d'herbes : bosse, encolure, nuque
    P, N = surface(corps, 9000, 13, lambda P: sstep(-14, 6, P[:, 0]) * (P[:, 0] < 80) * sstep(112, 121, P[:, 2] + .30 * np.maximum(P[:, 0] - 40, 0) - .35 * np.abs(P[:, 1])))
    k = espace(P, 3.6)[:165]
    P, N = P[k], N[k]
    g_ = g.random(len(P))
    d = N * .75 + np.stack([-.25 + .45 * (P[:, 0] > 60), np.sign(P[:, 1]) * .35, .35 + 0 * g_], 1) + g.normal(0, .24, P.shape)
    sec = (g_ < .34)[:, None]
    Lh = g.uniform(20, 37, len(P)) * (1 - .40 * sstep(56, 74, P[:, 0])) * (.6 + .4 * sstep(-12, 14, P[:, 0]))
    for m, s0 in ((g_ < .34, 1), (g_ >= .34, 0)):
        c0, c1 = (PA0, PA1) if s0 else (HE0, HE1)
        for cote, nm in ((1, "P1"), (-1, "P2")):
            q = m & (P[:, 1] * cote > 0) & (P[:, 0] <= 60)
            if q.any():
                o.append(eti(fige(brins(P[q] - N[q], d[q], Lh[q], g.uniform(1.5, 2.5, int(q.sum())), c0, c1, "peint_mousse", .62, 3, 5 + s0, .3)), nm))
        q = m & (P[:, 0] > 60)
        if q.any():
            o.append(eti(fige(brins(P[q] - N[q], d[q], Lh[q], g.uniform(1.4, 2.2, int(q.sum())), c0, c1, "peint_mousse", .62, 3, 7 + s0, .3)), "P3"))
    # ---- machoire, yeux, oreilles
    vm = fonds([(limb3([(84, 0, 99), (100, 0, 86), (112, 0, 77)], [8.0, 6.4, 5.2]), 0)], 1.1, 3)
    o.append(eti(fige(teint(tailler(vm.mesh(ronge(vm.D, vm, .5, 6, 3, .4), M["peint_peau"], 170, 1), 3, .3, 28, 2), lambda P, N: mel(SO, CR * .8, sstep(101, 108, P[:, 0])))), "MACH"))
    oeil4(o, (92.5, 10.6, 110.0), (.45, .9, .10), 3.2, (.72, .36, .07), lum=.22)
    vq = unit((.78, 0, -.62))                                   # licou de cuir, anneau de fer
    X, N = dehors_(v, v.D, (105, 0, 91), vq, 14, .5, 26)
    o.append(eti(sangle(X, N, 1.9, 1.1, "peint_cuirs", (.130, .042, .034), True), "TETE"))
    for s in (1, -1):
        c = v.onto(D, [np.array((104.5, s * 40, 90))], (0, s, 0), 1.6, 60)[0]
        b = np.linspace(0, TAU, 8)
        o.append(eti(fige(teint(net(tube(c + np.stack([3.0 * np.cos(b), 0 * b, 3.0 * np.sin(b) - 2.0], 1), [.7] * 8, 4, M["peint_fer"]), 50), (.16, .13, .12))), "TETE"))
        Y = np.array([c + (0, 0, .6), v.onto(D, [np.array((94, s * 40, 99))], (0, s, 0), .8, 60)[0], v.onto(D, [np.array((84, s * 40, 108))], (0, s, 0), .8, 60)[0]])
        o.append(eti(sangle(Y, (0, s * 1.0, .1), 1.4, .9, "peint_cuirs", (.130, .042, .034)), "TETE"))
    for s, nm in ((1, "ORG"), (-1, "ORD")):
        a, b = np.array(V["O0"], float) * (1, s, 1), np.array(V["O1"], float) * (1, s, 1)
        d_, n_ = b - a, unit((.50, 0, .60))
        w = unit(np.cross(d_, n_))
        G = np.array([[a + d_ * t + w * r * u + n_ * (abs(u) * r * .45 - 1.6 * math.sin(PI * t)) for u in (-1, 0, 1)] for t, r in ((0, 2.6), (.30, 6.0), (.62, 6.2), (1, 1.0))])
        o.append(eti(fige(teint(feuille3(G, 1.1, "peint_peau"), lambda P, N: mel(RO * .6, (.210, .110, .085), sstep(.1, .5, N @ n_)))), nm))
        e_ = [a + d_ * t for t in (.45, .6, .75, .9)]
        o.append(eti(fige(epines([q - (0, 0, 3.4) for q in e_], [(-.1, s * .5, -1)] * 4, [8, 9, 8, 7], 1.2, "peint_poil", ROF, RO, 3, 4 + s, .2)), nm))
    # ---- les longues cornes
    XC = spline([(79, 9, 121), (76, 24, 124), (74, 42, 121), (79, 60, 125), (90, 71, 140), (97, 72, 157)], 25)
    for s in (1, -1):
        n = 25 if s > 0 else 23
        X = (XC * (1, s, 1))[:n] + (0 if s > 0 else np.array((0, 0, -3)) * np.linspace(0, 1, n)[:, None] ** 2)
        k = np.linspace(0, 1, 25)[:n]
        q = corne_(X, np.interp(np.linspace(0, k[-1], 8), [0, .10, .35, .7, .9, 1], [6.6, 6.2, 5.2, 3.6, 1.9, .3]), 7, (.300, .235, .150), (.085, .060, .046), 5 + s, .05)
        o.append(eti(q, "TETE"))
        for t0 in (4,):                                        # cerclage de cuir
            b = np.linspace(0, TAU, 9)
            T_ = unit(X[t0 + 1] - X[t0 - 1])
            u = unit(np.cross(T_, (0, 0, 1)))
            r = np.interp(k[t0], [0, .1, .35], [6.6, 6.2, 5.2]) + .7
            o.append(eti(fige(teint(net(tube(X[t0] + np.cos(b)[:, None] * u * r + np.sin(b)[:, None] * np.cross(T_, u) * r, [1.0] * 9, 4, M["peint_cuirs"]), 50), (.150, .046, .036))), "TETE"))
    # une guenille accrochee a la corne gauche
    c = XC[9]
    o += [eti(q, "P4") for q in loques([c + (0, -2, -3.5), c + (0, 4, -3.2)], [(0, .1, 0), (0, .2, 0)], [22, 15], [3.0, 2.4], "peint_loque", [np.array((.060, .070, .110)), np.array((.150, .046, .036))], 9, 5, ec=.1)]
    # ---- sabots, queue
    sabots4(o, V, 8.4, 3.7, 5.0, 3.9, (.050, .038, .032), (.150, .110, .075), 48, 80, "peint_corne", 3.4)
    X = spline([(-74, 0, 118), (-81, 0, 104), (-82, 1, 82), (-79, 2, 62)], 9)
    o.append(eti(fige(teint(net(tube(X, [4.2, 3.6, 3.0, 2.6, 2.3, 2.1, 2.0, 2.0, 2.4], 6, M["peint_peau"]), 40), lambda P, N: mel(RO, ROF, sstep(100, 66, P[:, 2])))), "QUEUE"))
    o.append(eti(fige(epines([X[-1] + (0, 0, 2)] * 13, [np.array((.05, 0, -1.0)) + g.normal(0, .20, 3) for _ in range(13)], g.uniform(14, 26, 13), 1.9, "peint_poil", SO * .8, ROF * 1.2, 3, 3, 0)), "QUEUE"))
    # ---- la grande couture du flanc : deux robes tenues par un fil
    for s, x0, l0 in ((-1, -18, 9), (1, 6, 7)):
        Q = [v.onto(D, [(x0 + 13 * math.sin(i * .55) + 3 * i, s * 80, 124 - 5.6 * i)], (0, s, 0), .4, 120)[0] for i in range(l0)]
        Q = np.array(Q)
        T_ = unit(np.gradient(Q, axis=0))
        o.append(fige(poignees(Q, unit(np.cross(T_, (0, s, 0)) + T_ * .15), np.tile((0, s * 1.0, .1), (len(Q), 1)), 7.5, .85, "fil_clair", 1.3, 3)))
    finir(o, "SM_C_Cornebrousse", 12000, 1024, pied=(0, 60, .5), az=-36, el=16, vues=(("jeu", -38, 40), ("face", -20, 8), ("cote", -90, 4), ("dos", 142, 28), ("tete", -34, 26, .46, (88, 0, 112)), ("dessus", -90, 56)))


# ================================================================== 5. Caquet
def caquet():
    """Poule-faisan des haies : plumes rousses bordees de suie, queue en faux, crete dechiquetee."""
    reset()
    commun()
    PS.GR["degats"] = .4
    matieres4()
    peinte("peint_plume", .70, edge=1.0, ao=5, bump=.3, streak=(1, .3, .3), lo=.6, hi=1.25, genre=None)
    peinte("peint_bec", .42, edge=1.2, ao=3, bump=.5, bump_scale=.7, lo=.5, hi=1.25, genre=None)
    o = []
    g = np.random.default_rng(51)
    V = {k: np.array(q, float) for k, q in betes3_rig.CAQ.items()}
    NO, RX, RC, OR_, VE = np.array((.020, .018, .026)), np.array((.175, .056, .024)), np.array((.255, .105, .036)), np.array((.290, .150, .052)), np.array((.020, .050, .048))
    RG, RGF = np.array((.270, .034, .032)), np.array((.105, .014, .018))
    L = [(ell3((-1, 0, 24.5), (13.0, 9.4, 9.2)), 0), (ell3((7, 0, 25.5), (8.6, 8.6, 9.0)), 4), (ell3((-12, 0, 28), (6.5, 5.6, 5.4)), 4), (limb3([(10, 0, 29), (13, 0, 36), (14, 0, 41)], [6.4, 4.2, 3.5]), 4), (ell3((15.6, 0, 43.4), (4.9, 3.7, 3.9)), 2),
         (miy(limb3([V["HA"], V["GE"]], [5.4, 2.8])), 3)]
    v = fonds(L, .62, 3)
    corps = v.mesh(ronge(v.D, v, .5, 5, 3, .6), M["peint_peau"], 900, 1)
    fige(tailler(corps, 2.4, .32, 28, 3))
    nu = lambda P: sstep(14.6, 16.6, P[:, 0]) * sstep(40, 42, P[:, 2])
    o.append(teint(corps, lambda P, N: mel(mel(RX * .35, NO * 1.4, sstep(-.1, .2, fbm(P / 6, 2, 3))), mel(RG, RGF, sstep(-.1, .3, fbm(P / 2.4, 2, 7))), nu(P))))
    def cuisse(P):
        P = np.asarray(P, float)
        d = SQ_dist(P * (1, 0, 1) + np.abs(P[:, 1:2]) * (0, 1, 0), V["HA"] - (0, 0, 2.5), V["GE"])
        return np.where((P[:, 2] < 18) & (d < 4.2), np.where(P[:, 1] > 0, "JAG", "JAD"), "").astype(object)
    eti(corps, cuisse)

    # ---- plumage : ecailles larges, rousses au milieu, suie au bord
    def sens(P, N):
        x, y, z = P.T
        d = np.stack([-1 + 0 * x, np.sign(y) * .15, -.38 - .5 * sstep(4, 14, x)], 1)
        d = d + (np.array((-.40, 0, -.95)) - d) * (sstep(8, 12, x) * sstep(28, 32, z))[:, None]
        return d + (np.array((-.25, 0, -1.0)) - d) * (sstep(3, 5, np.abs(y)) * sstep(19, 16, z))[:, None]

    def robe(P, N):
        x, y, z = P.T
        c = mel(RX, RX * .55, sstep(-.1, .25, fbm(P / 7, 2, 4)))
        c = mel(c, RC, sstep(4, 12, x) * sstep(33, 26, z))
        c = mel(c, VE * 1.3, sstep(-6, -14, x) * sstep(24, 29, z) * .9)
        c = mel(c, NO * 2.2, (np.abs(np.mod(x * .8 + z + 2 * fbm(P / 5, 2, 8), 6.0) - 3) < .95) * (z < 32) * .85)      # rangs de suie
        c = mel(c, OR_, sstep(29, 32, z) * sstep(6, 9, x))
        c = mel(c, NO * 1.6, sstep(41.5, 43.5, z))
        return mel(c, NO * 1.8, sstep(21, 15, z) * .75)
    ou = lambda P: (P[:, 2] > 13.5) * (1 - nu(P))
    cou_ = lambda P: sstep(29, 33, P[:, 2])
    o.append(eti(toison(corps, 2.25, sens, lambda P: 6.6 + 1.2 * cou_(P), lambda P: 2.15 - .85 * cou_(P), ou, 5, robe, "peint_plume", .55, .16, .10, .16, 250, .60, 1.05), cuisse))
    # ---- ailes repliees
    for s, nm in ((1, "AIG"), (-1, "AID")):
        for i in range(5):
            k = i / 4
            q = plume_((6.5 - 6 * k, s * (10.0 + 1.2 * math.sin(PI * k)), 29.5 - 3.6 * k), (-1, s * (.10 - .14 * k), -.10 - .16 * k), (0, s, .42), 13.5 + 2.5 * k, 2.9, [(0, NO, 0), (.35, RX * .8, 0), (.7, (RC, NO * 1.4)[i % 2], 0), (1, NO, 0)], 30 + i, .16, .05, "peint_plume", 4, .4)
            o.append(eti(fige(q), nm))
        for i in range(4):                                     # couvertures
            q = plume_((8.0 - 2.6 * i, s * 10.0, 31.5 - .5 * i), (-1, s * .16, -.22), (0, s, .55), 8.6, 2.8, [(0, NO, 0), (.4, NO * 1.4, 0), (.7, OR_, 0), (1, OR_ * 1.1, 0)], 40 + i, .20, .10, "peint_plume", 3, .5)
            o.append(eti(fige(q), nm))
    # ---- la queue : deux faux, cinq rectrices barrees
    bar = [((i / 8) ** .9, NO * 1.1 if i % 2 else RC * .95, 0) for i in range(8)] + [(1, OR_ * .9, 0)]
    for i, (y, l, el, w) in enumerate(((0, 44, .56, 2.7), (1.4, 47, .46, 2.5), (-1.4, 39, .50, 2.5), (2.8, 33, .30, 2.4), (-2.8, 35, .34, 2.4), (3.4, 23, .12, 2.3), (-3.4, 24, .10, 2.3))):
        q = plume_((-13.5, y * .6, 30.5 - abs(y) * .6), (-1, y * .055, el), (0, y * .10, 1), l, w, [(t, c * (1 if i % 3 else .9), e_) for t, c, e_ in bar], 60 + i, .20, .34 + .02 * i, "peint_plume", 9, .45)
        o.append(eti(fige(q), "QUEUE"))
    for i in range(5):                                         # plumes tombantes, vert de corbeau
        s = (-1) ** i
        q = plume_((-13, s * (1.5 + .8 * i), 31), (-1, s * (.35 + .08 * i), .10), (0, s * .5, 1), 15 + 1.5 * i, 2.0, [(0, NO, 0), (.5, VE * 1.2, 0), (1, NO, 0)], 80 + i, .2, .42, "peint_plume", 4, .4)
        o.append(eti(fige(q), "P1"))
    # ---- tete : bec, crete, barbillons, oeil
    vb = fonds([(limb3([(18.4, 0, 43.6), (21.6, 0, 43.2), (24.6, 0, 40.8)], [2.0, 1.5, .25]), 0)], .34, 2)
    o.append(eti(fige(teint(tailler(vb.mesh(np.maximum(vb.D, 41.5 + .0 * vb.X - vb.Z - .9 * (vb.X > 23)), M["peint_bec"], 90, 1), 1, .3, 28, 2), lambda P, N: mel((.33, .26, .14), (.09, .07, .05), sstep(20, 24, P[:, 0])))), "TETE"))
    vb = fonds([(limb3([(18.0, 0, 41.4), (20.6, 0, 40.9), (22.8, 0, 40.4)], [1.7, 1.2, .3]), 0)], .34, 2)
    o.append(eti(fige(teint(vb.mesh(vb.D, M["peint_bec"], 50, 1), (.22, .17, .10))), "MACH"))
    cr = [((18.6, 45.6), (21.6, 49.0), 1.7), ((16.8, 46.4), (18.6, 51.4), 1.9), ((14.8, 46.6), (15.0, 52.6), 2.1), ((12.8, 46.2), (11.0, 51.4), 1.9), ((11.4, 45.0), (7.8, 48.2), 1.7)]
    for i, ((x0, z0), (x1, z1), w) in enumerate(cr):
        y = .35 * (-1) ** i
        o.append(eti(fige(lame2((x0, 0, z0 - 1), (x1, y * 2, z1), (1, 0, .1), w, 1.0, "peint_peau", lambda P, N: mel(RGF, RG, sstep(45, 49, P[:, 2])), (1, 1.05, .9, .6, .06))), "TETE"))
    for s in (1, -1):
        o.append(eti(fige(lame2((18.6, s * 1.5, 41.4), (17.6, s * 2.3, 35.8), (1, 0, 0), 1.4, .9, "peint_peau", lambda P, N: mel(RG, RGF, sstep(41, 37, P[:, 2])), (.6, 1.1, 1.25, .9, .1))), "TETE"))
    oeil4(o, (17.2, 3.1, 44.3), (.35, 1, .10), 1.05, (.80, .40, .06), fente=False, lum=.25)
    # ---- pattes ecailleuses, ergots
    for s, nm in ((1, "JAG"), (-1, "JAD")):
        A, B_, C_ = (V[k] * (1, s, 1) for k in ("GE", "JR", "CH"))
        os_ = [(np.array([A + (0, 0, 1), A * .4 + B_ * .6, B_]), [2.3, 1.5, 1.35], (.200, .120, .050), (.260, .165, .065)), (np.array([B_ + (0, 0, .4), (B_ + C_) / 2, C_]), [1.4, 1.1, 1.3], (.250, .155, .060), (.150, .095, .045))]
        gr = []
        for dx, dy, l in ((8.0, .3, 3), (6.0, 4.2, 2.6), (6.2, -3.6, 2.6), (-4.6, -.6, 2.2)):
            e_ = np.array((C_[0] + dx, C_[1] + dy * s, .75))
            os_.append((np.array([C_ + (0, 0, -.3), (C_ + e_) / 2 + (0, 0, .75), e_]), [1.2, 1.0, .8], (.200, .125, .050), (.130, .085, .045)))
            u = unit(e_ - C_ * (1, 1, 0))
            gr.append((np.array([e_, e_ + u * l * .6 + (0, 0, .35), e_ + u * l + (0, 0, -.6)]), [.72, .5, .06], (.07, .055, .05), (.20, .16, .11)))
        m_ = (B_ + C_) / 2
        gr.append((np.array([m_, m_ + (-2.2, 0, .3), m_ + (-3.8, 0, 1.4)]), [.8, .5, .05], (.09, .07, .06), (.26, .21, .14)))
        for q in (tuyaux(os_, "peint_peau", 5, 40), tuyaux(gr, "peint_bec", 4, 40)):
            o.append(eti(fige(sol_(q)), nm))
    finir(o, "SM_C_Caquet", 6000, 1024, pied=(0, 20, .4), az=-36, el=16, vues=(("jeu", -38, 40), ("face", -20, 8), ("cote", -90, 4), ("dos", 142, 28), ("tete", -34, 20, .34, (15, 0, 42)), ("dessus", -90, 56)))


# ================================================================== 6. Fouisson
def fouisson():
    """Cochon-sanglier des fourres : un coin de viande sur quatre piquets, une herse de piquants sur le dos, les feuilles mortes plantees dedans."""
    reset()
    commun()
    PS.GR["degats"] = .6
    matieres4()
    o = []
    g = np.random.default_rng(61)
    V = betes3_rig.FOU
    P0, P1, GN, BO_ = np.array((.090, .062, .050)), np.array((.170, .108, .080)), np.array((.250, .130, .105)), np.array((.055, .040, .028))
    S0, S1, OS_ = np.array((.030, .025, .026)), np.array((.105, .075, .055)), np.array((.620, .530, .380))
    L = [(limb3([(-31, 0, 46), (-6, 0, 43.5), (18, 0, 47)], [14.5, 17.5, 17.5]), 0), (ell3((13, 0, 55), (17, 11, 13)), 6), (miy(ell3((-27, 9, 40), (11, 7.5, 12))), 5), (miy(ell3((18, 9, 40), (10, 7.5, 13))), 5), (limb3([(22, 0, 49), (34, 0, 49), (43, 0, 48)], [16.5, 14, 11.5]), 7),
         (ell3((46, 0, 49), (10, 9.4, 10.5)), 4), (limb3([(50, 0, 46), (62, 0, 39.5), (73, 0, 34)], [9.2, 6.4, 5.2]), 4), (ell3((76.5, 0, 32.6), (2.6, 5.6, 5.0)), 1.2), (miy(ell3((53, 6.4, 53.5), (5.5, 2.8, 2.2))), 1.2), (miy(ell3((54, 7.0, 42), (6, 3.4, 5))), 2.5),
         ("-", miy(ell3((79.4, 2.3, 33.4), (1.9, 1.15, 1.5))), .5), ("-", limb3([(56, -8, 45), (62, -7, 41)], [.7, .5]), .4)]
    v = fonds(L + pattes4(V, 7.0, 8.4, 4.4, 2.7, 3.3, 4), .92, 5)
    D = ronge(v.D, v, 1.1, 8, 3, 1.4)
    corps = v.mesh(D, M["peint_peau"], 2550, 1)
    fige(tailler(corps, 3.0, .38, 27, 3))

    def peau(P, N):
        x, y, z = P.T
        c = mel(P0, P1, sstep(-.15, .3, fbm(P / 8, 3, 2)))
        c = mel(c, S0 * 1.4, sstep(52, 62, z) * .8)
        c = mel(c, GN, sstep(66, 73, x) * .9)
        c = mel(c, (.050, .030, .030), sstep(78, 79.2, x) * sstep(2.6, 1.4, np.abs(np.abs(y) - 2.3)))
        c = mel(c, S0 * 1.3, sstep(24, 13, z) * (x < 45) * .8)
        return mel(c, BO_, np.clip(sstep(.0, .22, fbm(P / 6 + 5, 3, 9)) * sstep(44, 26, z) * .9 + sstep(12, 3, z) * .6, 0, 1))      # croute de boue
    o.append(teint(corps, peau))
    partie = cote4(V)
    eti(corps, partie)
    # ---- soies : jarres raides sur les flancs, barbe des joues
    ou = lambda P: (P[:, 2] > 27) * (P[:, 0] < 52) * (1 - .75 * sstep(38, 30, P[:, 2]) * (np.abs(P[:, 1]) < 7))
    sens = lambda P, N: np.stack([-1.0 + 0 * P[:, 0], np.sign(P[:, 1]) * .1, -.75 + 0 * P[:, 0]], 1)
    robe = lambda P, N: mel(mel(S0 * 1.5, S1, sstep(-.2, .3, fbm(P / 10, 3, 3))), (.190, .100, .050), sstep(.10, .3, fbm(P / 8 + 6, 2, 14)) * .7)
    o.append(eti(toison(corps, 4.5, sens, lambda P: 9.5 + 2.5 * sstep(24, 40, P[:, 0]), lambda P: 1.55 + 0 * P[:, 0], ou, 5, robe, "peint_poil", .5, 1.55, .16, .14, 250, .5, .9), partie))
    # ---- la herse
    P, N = surface(corps, 9000, 13, lambda P: sstep(48.5, 54, P[:, 2] + .16 * np.abs(P[:, 0]) - .30 * np.maximum(np.abs(P[:, 1]) - 4, 0)) * (P[:, 0] < 45) * (P[:, 0] > -42))
    k = espace(P, 3.7)[:150]
    P, N = P[k], N[k]
    d = N * .85 + np.stack([-.95 + 0 * P[:, 0], P[:, 1] * .012, .15 + 0 * P[:, 0]], 1) + g.normal(0, .13, P.shape)
    Lp = g.uniform(13, 21, len(P)) * (.62 + .5 * np.exp(-((P[:, 0] - 4) / 22) ** 2)) * (1 - .35 * sstep(26, 44, P[:, 0]))
    r_ = g.random(len(P))
    for m, c0, c1, e_ in ((r_ < .62, S0 * 1.2, OS_, 1), (r_ >= .62, OS_ * .55, S0 * .8, 2)):
        o.append(fige(epines(P[m] - N[m] * .8, d[m], Lp[m], 1.35, "peint_corne", c0, c1, 4, e_, .10)))
    # feuilles mortes et brindille empalees, une aiguille perdue et son fil
    k = np.argsort(-P[:, 2] + g.normal(0, 4, len(P)))[:11]
    X = P[k] + unit(d[k]) * Lp[k][:, None] * g.uniform(.45, .7, (11, 1))
    o.append(fige(brins(X, g.normal(0, 1, (11, 3)) * (1, 1, .3), g.uniform(5, 8, 11), g.uniform(1.6, 2.4, 11), (.170, .070, .022), (.300, .150, .040), "peint_mousse", .5, 2, 5, .3, (.5, 1, .1), .5)))
    c = v.onto(D, [(-4, -8, 110)], (0, 0, 1), 0, 90)[0]
    u = unit((-.55, -.30, .85))
    o.append(fige(teint(net(tube(np.array([c - u, c + u * 14, c + u * 27]), [.5, .75, .95], 4, M["peint_fer"]), 30), (.34, .33, .36))))
    e_ = c + u * 24
    o.append(fige(net(tube(spline([e_, e_ + (-3, -5, -2), e_ + (-9, -7, -9), e_ + (-10, -9, -17)], 7), [.42] * 7, 3, M["fil_clair"]), 60)))
    # ---- machoire, defenses, yeux, oreilles
    vm = fonds([(limb3([(48, 0, 41), (60, 0, 33.5), (69.5, 0, 29.2)], [6.4, 4.6, 3.4]), 0)], .75, 3)
    o.append(eti(fige(teint(tailler(vm.mesh(ronge(vm.D, vm, .4, 4, 3, .4), M["peint_peau"], 130, 1), 2, .3, 28, 2), lambda P, N: mel(P0, GN * .8, sstep(62, 68, P[:, 0])))), "MACH"))
    df = []
    for s in (1, -1):
        df.append((spline([(63, s * 4.4, 32), (66.5, s * 7.6, 33.5), (67.5, s * 9.2, 38), (64.5, s * 9.6, 42.5 - 2 * (s < 0))], 6), [1.7, 1.5, .95, .1], (.36, .28, .17), (.62, .55, .42)))
        df.append((spline([(58, s * 5.0, 36), (60, s * 7.4, 37.5), (59.5, s * 8.2, 41)], 4), [1.3, 1.0, .1], (.36, .28, .17), (.60, .52, .40)))
    o.append(eti(fige(tuyaux(df, "peint_corne", 5, 40)), "TETE"))
    oeil4(o, (56.0, 7.0, 50.6), (.45, .9, .10), 1.6, (.70, .22, .05), fente=False, lum=.30)
    for s, nm in ((1, "ORG"), (-1, "ORD")):
        a, b = np.array(V["O0"], float) * (1, s, 1), np.array(V["O1"], float) * (1, s, 1)
        d_, n_ = b - a, unit((.80, s * .25, .20))
        w = unit(np.cross(d_, n_))
        G = np.array([[a + d_ * t + w * r * q + n_ * (abs(q) * r * .4 - 1.0 * math.sin(PI * t)) for q in (-1, 0, 1)] for t, r in ((0, 2.6), (.35, 4.6), (.72, 3.4), (1, .5))])
        if s < 0:
            G[2, 2] = G[2, 1] * .7 + G[1, 1] * .3              # une entaille
        o.append(eti(fige(teint(feuille3(G, .8, "peint_peau"), lambda P, N: mel(P0 * .8, GN * .7, sstep(.1, .5, N @ n_)))), nm))
        o.append(eti(fige(epines([a + d_ * t for t in (.55, .75, .95)], [d_ / 14 + (-.2, 0, .3)] * 3, [5, 5.5, 6], .7, "peint_poil", S0, S1, 3, 4 + s, .1)), nm))
    # ---- onglons, queue en tire-bouchon
    sabots4(o, V, 4.6, 2.2, 2.5, 2.3, (.042, .034, .030), (.110, .084, .060), 46, 80, "peint_corne", 2.6)
    b = np.linspace(0, 1, 11)
    X = np.stack([-43 - 8 * b + 1.6 * np.cos(b * 9), 2.4 * np.sin(b * 9) * b ** .5, 53 - 13 * b + 1.6 * np.sin(b * 9 + 1)], 1)
    o.append(eti(fige(teint(net(tube(X, [2.0, 1.8, 1.6, 1.4, 1.3, 1.2, 1.1, 1.0, .9, .9, 1.0], 5, M["peint_peau"]), 40), P0 * .9)), "QUEUE"))
    o.append(eti(fige(epines([X[-1]] * 7, [np.array((-.3, 0, -1.0)) + g.normal(0, .3, 3) for _ in range(7)], g.uniform(5, 9, 7), .8, "peint_poil", S0, S1, 3, 3, 0)), "QUEUE"))
    finir(o, "SM_C_Fouisson", 8000, 1024, pied=(0, 34, .5), az=-36, el=16, vues=(("jeu", -38, 40), ("face", -20, 8), ("cote", -90, 4), ("dos", 142, 28), ("tete", -34, 22, .44, (54, 0, 46)), ("dessus", -90, 56)))


# ================================================================== 7. Levraut
def levraut():
    """Lievre a bois de velours : trop d'oreilles, trop de pattes, et une ramure qui n'a rien a faire la."""
    reset()
    commun()
    PS.GR["degats"] = .4
    matieres4()
    o = []
    g = np.random.default_rng(71)
    V = {k: np.array(q, float) for k, q in betes3_rig.LEV.items()}
    B0_, B1_, CR, NO = np.array((.090, .062, .042)), np.array((.225, .150, .085)), np.array((.430, .365, .270)), np.array((.028, .022, .022))
    VE0, VE1 = np.array((.110, .062, .036)), np.array((.270, .175, .105))
    L = [(ell3((-9, 0, 18.5), (9.6, 7.4, 8.6)), 0), (ell3((1, 0, 18.3), (9.5, 6.0, 6.8)), 4), (ell3((8, 0, 18.2), (6.6, 5.4, 6.8)), 4), (limb3([(9.5, 0, 21), (13, 0, 27)], [5.0, 3.9]), 3), (ell3((15, 0, 29), (5.4, 4.2, 4.5)), 2), (ell3((19.6, 0, 27.4), (3.5, 2.8, 2.7)), 1.5), (miy(ell3((17.6, 2.4, 26.8), (2.8, 1.9, 2.2))), 1), ("-", limb3([(23.6, 0, 27.2), (22.0, 0, 25.6)], [.3, .3], None, ((0, 1, 0), 4)), .2),
         (miy(ell3((-8, 5.4, 14.5), (7.4, 3.3, 6.6))), 2), (miy(limb3([V["GE"], (V["GE"] + V["JR"]) / 2 + (0, 0, -.6), V["JR"]], [3.0, 2.2, 1.6])), 1.5), (miy(limb3([V["JR"], V["CH"], V["PB"] + (1.5, 0, 1.4)], [1.75, 1.75, 1.6])), 1),
         (miy(limb3([V["EP"], V["CO"]], [3.0, 1.9])), 1.0), (miy(limb3([V["CO"], V["CA"]], [1.8, 1.35])), .5), (miy(limb3([V["CA"], V["BO"], V["SB"] + (.4, 0, 1.3)], [1.35, 1.45, 1.35])), .8), (ell3((-18, 0, 21), (4.0, 2.6, 3.4)), 2)]
    v = fonds(L, .46, 3)
    corps = v.mesh(ronge(v.D, v, .45, 4, 3, .6), M["peint_peau"], 1500, 1)
    fige(tailler(corps, 1.6, .34, 27, 3))

    def robe(P, N):
        x, y, z = P.T
        c = mel(B0_, B1_, sstep(-.2, .25, fbm(P / 4.5, 3, 2)))
        c = mel(c, B0_ * .6, sstep(23, 26, z) * sstep(6, 0, x) * .8)
        c = mel(c, CR, np.clip(sstep(-.1, -.6, N[:, 2]) * sstep(17, 13, z) * (np.abs(y) < 5) + gs(P, (-20, 0, 19.5), (3, 4, 2.6)) * 1.2 + gs(P * (1, 0, 1), (19.5, 0, 25), (4, 9, 1.6)), 0, 1))
        c = mel(c, NO * 2, gs(P, (22.9, 0, 28.4), (1.3, 1.5, 1.0)))
        return mel(c, NO * 2.2, sstep(4.5, 1.0, z) * .55)
    o.append(teint(corps, robe))
    partie = cote4({**V, "EP": V["EP"] - (0, 0, 1), "HA": V["HA"] - (0, 0, 1)})
    eti(corps, partie)
    ou = lambda P: (P[:, 2] > 9.5) * (P[:, 0] < 14.5) * ~((P[:, 0] > -.5) & (P[:, 0] < 11) & (P[:, 2] < 13.5) & (np.abs(P[:, 1]) > 2.5))
    sens = lambda P, N: np.stack([-1.0 + 0 * P[:, 0], 0 * P[:, 0], -.42 + 0 * P[:, 0]], 1)
    o.append(eti(toison(corps, 2.1, sens, lambda P: 5.8 + 0 * P[:, 0], lambda P: 1.02 + 0 * P[:, 0], ou, 5, lambda P, N: robe(P, N), "peint_poil", .62, 1.25, .14, .16, 230, .55, 1.0), partie))
    # jabot et queue blanche
    P, N = surface(corps, 3000, 8, lambda P: gs(P, (11, 0, 17), (5, 6, 6)) * (N_ := 1))
    k = espace(P, 2.2)[:14]
    o.append(fige(epines(P[k], N[k] * .30 + (-.3, 0, -1), g.uniform(3, 4.6, len(k)), 1.15, "peint_poil", CR * .45, CR * .7, 3, 5, .2, (0, 0, -1))))
    P, N = surface(corps, 3000, 8, lambda P: (P[:, 0] < -18.5) * 1.0)
    k = espace(P, 1.5)[:16]
    o.append(eti(fige(epines(P[k], N[k] + (-.4, 0, .5), g.uniform(3, 5, len(k)), .95, "peint_poil", CR * .6, CR * 1.25, 3, 6, .2)), "QUEUE"))
    # ---- oreilles
    for s, nm in ((1, "ORG"), (-1, "ORD")):
        X = spline([V["OA"] * (1, s, 1), V["OB"] * (1, s, 1), V["OC"] * (1, s, 1)], 6)
        T_ = unit(np.gradient(X, axis=0))
        n_ = unit(np.array((.75, s * .45, .15)))
        W_ = unit(np.cross(T_, n_))
        r = np.array([1.0, 2.1, 2.7, 2.6, 1.8, .25])
        G = np.stack([X - W_ * r[:, None] + n_ * r[:, None] * .5, X - n_ * .4, X + W_ * r[:, None] + n_ * r[:, None] * .5], 1)
        if s < 0:
            G[4, 2] = G[4, 1]                                   # oreille mordue
        q = feuille3(G, .5, "peint_peau")
        k = np.tile(np.repeat(np.linspace(0, 1, 6), 3), 2)
        teint(q, lambda P, N: mel(mel(B1_ * .8, np.array((.260, .130, .105)), sstep(.1, .5, N @ n_)), NO * 1.6, sstep(.68, .86, k)))
        set_col(q, "tt", k.astype(np.float32))
        o.append(eti(fige(q), nm))
    # ---- la ramure de velours
    bois = []
    for s in (1, -1):
        A = spline([(15.6, s * 1.9, 32.6), (13.4, s * 4.2, 37.0), (14.6, s * 7.2, 41.5), (18.2, s * 8.2, 45.2 - .9 * (s < 0))], 9)
        bois.append((A, [1.15, 1.0, .95, .8, .55, .12], VE0, VE1))
        for i, d, l in ((2, (1.0, s * .25, .55), 5.2), (4, (-.55, s * .45, .8), 5.6 if s > 0 else 2.2), (6, (-.15, s * .75, .75), 4.2)):
            d = unit(d)
            bois.append((np.array([A[i], A[i] + d * l * .6 + (0, 0, .3), A[i] + d * l + (0, 0, 1.0)]), [.85, .65, .12], VE0 * 1.2, VE1 * 1.1))
    o.append(eti(fige(tuyaux(bois, "peint_poil", 5, 50)), "TETE"))
    P_ = [bois[0][0][5], bois[0][0][7], bois[4][0][6], bois[1][0][2]]      # lambeaux de velours et de mousse
    o.append(eti(fige(brins(P_, [(.1, .2, -1)] * 4, [5, 3.5, 5.5, 3.5], [.55] * 4, VE0, MO1, "peint_mousse", .3, 2, 4, .2)), "TETE"))
    oeil4(o, (17.0, 3.0, 30.0), (.30, 1, .15), 1.35, (.24, .085, .025), fente=False, lum=.10)
    fm = [(np.array([(21.6, s * 1.6, 27.0), (21.8, s * 4.6, 27.2 + dz), (20.8, s * 8.0, 26.4 + 2 * dz)]), [.13, .10, .03], CR * .8, CR) for s in (1, -1) for dz in (-.5, .5)]
    o.append(eti(fige(tuyaux(fm, "peint_poil", 3, 60)), "TETE"))
    finir(o, "SM_C_Levraut", 5000, 1024, pied=(0, 12, .4), az=-36, el=16, vues=(("jeu", -38, 40), ("face", -20, 8), ("cote", -90, 4), ("dos", 142, 28), ("tete", -34, 22, .5, (15, 0, 34)), ("dessus", -90, 56)))


# ================================================================== 8. Tisserelle
def bouton_(c, n, R, col, seed=0, mat="peint_corne", trous=2):
    """Bouton cousu : disque a rebord, trous sombres, un brin de fil en travers."""
    c, n = np.asarray(c, float), unit(np.asarray(n, float))
    u = unit(np.cross(n, (.3, .1, 1.0)))
    w = np.cross(n, u)
    a = np.arange(8) / 8 * TAU + seed
    A = np.stack([np.cos(a), np.sin(a)], 1)
    V, F = [], []
    for r, h in ((1.0, -.12), (1.0, .16), (.74, .20), (.62, .08)):
        V += [c + (u * q[0] + w * q[1]) * R * r + n * R * h for q in A]
    V.append(c + n * R * .08)
    for k in range(3):
        F += [(k * 8 + i, k * 8 + (i + 1) % 8, k * 8 + 8 + (i + 1) % 8, k * 8 + 8 + i) for i in range(8)]
    F += [(24 + i, 24 + (i + 1) % 8, 32) for i in range(8)]
    q = mesh("bouton", np.array(V), F, M[mat])
    out = [fige(net(teint(q, lambda P, N: np.asarray(col, float) * (1 - .5 * sstep(.7, .3, np.linalg.norm(P - c, axis=1) / R))[:, None]), 35))]
    out.append(fige(net(tube(np.array([c - u * R * .5 - n * R * .1, c - u * R * .3 + n * R * .22, c + u * R * .3 + n * R * .22, c + u * R * .5 - n * R * .1]), [R * .10] * 4, 3, M["fil_noir"]), 60)))
    return out


def tisserelle():
    """Une pelote qui marche sur huit aiguilles.  Le fil passe dans leur chas et revient a la pelote ; ses machoires sont une paire de ciseaux."""
    reset()
    commun()
    PS.GR["degats"] = .6
    peuple()
    peinte("peint_chitine", .40, edge=1.4, ao=7, bump=.8, bump_scale=.6, lo=.5, hi=1.35, genre=None)
    peinte("peint_poil", .85, edge=.6, ao=5, bump=.2, genre=None)
    peinte("peint_corne", .50, edge=1.4, ao=5, bump=.6, bump_scale=.8, lo=.5, hi=1.3, genre=None)
    lueur("oeil_v", (.66, .42, 1.0), .95, lo=.6, hi=1.5)
    o = []
    g = np.random.default_rng(81)
    PT = betes3_rig.TIS
    CH0, CH1, CH2 = np.array((.040, .026, .030)), np.array((.125, .062, .044)), np.array((.300, .180, .095))
    AC0, AC1, OSS = np.array((.150, .145, .155)), np.array((.420, .410, .420)), np.array((.430, .350, .225))
    # ---- la pelote : des echeveaux croises autour d'un coeur qui luit
    Ca, Ra = np.array((-22.0, 0, 34.0)), np.array((20.0, 17.0, 16.5))
    Rt = rot(0, 14, 0)
    q = H.blob(tuple(Ca), tuple(Ra * .88), "peint_toile", (0, 14, 0), 2)
    o.append(eti(fige(net(teint(q, lambda P, N: mel((.055, .035, .070), VIOL * .8, sstep(-.05, .2, fbm(P / 7, 3, 5))), lambda P, N: .55 * sstep(-.05, .2, fbm(P / 7, 3, 5))), 0)), "AILES"))
    LAINE = [(.330, .265, .170), (.230, .036, .030), (.300, .165, .042), (.048, .060, .140), (.250, .200, .135), (.085, .070, .068)]
    AX = [((.10, .95, .30), .04), ((.90, .25, .35), -.08), ((.20, -.45, .88), .30), ((-.55, .70, .45), -.34), ((.60, -.75, .28), .12), ((.75, .10, -.65), .42)]
    B = []
    a = np.linspace(0, TAU, 19)
    for j, (ax, t0) in enumerate(AX):
        ax = unit(ax)
        u = unit(np.cross(ax, (.31, .17, .93)))
        w = np.cross(ax, u)
        for i in range(4):
            t = t0 + (i - 1.5) * .165
            r_ = math.sqrt(max(.05, 1 - t * t)) * (.95 + .035 * j)
            m_ = .012 * np.sin(a * 3 + i * 2 + j) + .010 * np.sin(a * 5 + j)
            m_[-1] = m_[0]
            X = (ax * t)[None] + (u[None] * np.cos(a)[:, None] + w[None] * np.sin(a)[:, None]) * (r_ + m_)[:, None] + ax[None] * (.03 * np.sin(a * 2 + i))[:, None]
            c = np.array(LAINE[j]) * g.uniform(.72, 1.22)
            B.append((Ca + (X * Ra) @ Rt.T, [1.62] * 19, c, c * g.uniform(.6, 1.3)))
    o.append(eti(fige(tuyaux(B, "peint_toile", 4, 80)), "AILES"))
    # deux aiguilles a tricoter en travers, un bouton, un bout de fil qui traine
    for p0, d, l, c in (((-26, 5, 40), (-.62, -.52, .58), 40, AC1 * .75), ((-24, -5, 41), (-.70, .42, .58), 36, OSS * .9)):
        d = unit(d)
        X = np.array(p0) - d * 9
        o.append(eti(fige(tuyaux([(np.array([X, X + d * l * .5, X + d * l]), [.75, .85, .8], c * .7, c)], "peint_corne", 5, 60)), "AILES"))
        o.append(eti(fige(net(teint(H.blob(tuple(X + d * l), (2.0, 2.0, 2.0), "peint_corne", sub=1), np.array((.200, .030, .026)) if l > 38 else np.array((.060, .070, .120))), 30)), "AILES"))
    n_ = unit((.05, -.75, .66))
    o += [eti(q, "AILES") for q in bouton_(Ca + n_ * 18.6, n_, 4.2, OSS * .8, 1)]
    X = spline([(-40, 2, 31), (-46, 5, 20), (-50, 2, 7), (-58, -5, 1.4), (-69, 2, 1.0), (-78, -3, .9)], 12)
    q = tuyaux([(X, [1.0] * 11 + [.4], LAINE[1], np.array(LAINE[1]) * .7)], "peint_toile", 4, 80)
    set_col(q, "tt", np.linspace(0, 1, 12)[((getV(q)[:, None] - X[None]) ** 2).sum(2).argmin(1)].astype(np.float32))
    o.append(eti(fige(q), "QUEUE"))
    # ---- le corps : cuir noir, recousu sur le dos, piquete d'epingles
    L = [(ell3((6, 0, 25.5), (13, 10.0, 7.0)), 0), (ell3((16.5, 0, 26.5), (8.5, 8.0, 6.8)), 3.5), (limb3([(-3, 0, 27), (-11, 0, 29)], [4.4, 3.4]), 3), (miy(ell3((21, 4.2, 30.6), (4.0, 2.8, 1.7))), 1.4), ("-", limb3([(14, 0, 34.5), (-2, 0, 33.6)], [1.2, 1.2]), 1.0)]
    L += [(miy(limb3([(5 + (q[0][0] - 5) * .35, 3, 23.5), tuple(q[0])], [4.2, 3.0])), 1.2) for q in PT]
    v = fonds(L, .62, 4)
    D = ronge(v.D, v, .6, 5, 3, .8)
    corps = v.mesh(D, M["peint_chitine"], 950, 1)
    fige(tailler(corps, 2.4, .36, 27, 3))

    def cuir(P, N):
        x, y, z = P.T
        c = mel(CH0, CH1, sstep(-.1, .3, fbm(P / 5, 3, 2)))
        an = np.arctan2(y, x - 5)
        c = mel(c, CH2, sstep(.70, .95, np.sin(an * 8 + .6 * np.sin(np.hypot(x - 5, y) / 3))) * sstep(5, 8.5, np.hypot(x - 5, y)) * (z > 24) * .8)
        return mel(c, CH2 * 1.2, gs(P * (1, 1, 1), (22, 0, 24), (3.5, 5, 3)) * .8)
    o.append(teint(corps, cuir))
    X, N = coule(None, D, v, (16, 0, 34), (-1, 0, 0), 9, 2.3, .1)
    o.append(fige(points_(X, N, 2.3, 3.4, .55, "fil_clair", 3, .25, 4, False, .8)))
    P, N = surface(corps, 2500, 6, lambda P: (P[:, 2] > 29) * (np.abs(P[:, 1]) > 2.6) * (P[:, 0] < 17) * (P[:, 0] > -4) * 1.0)
    k = espace(P, 3.8)[:13]
    d = unit(N[k] + g.normal(0, .42, (len(k), 3)))
    l = g.uniform(5.5, 10, len(k))
    o.append(fige(epines(P[k] - N[k], d, l + 1, .42, "peint_fer", AC0 * 1.6, AC1 * 1.4, 3, 3, 0)))
    o.append(fige(galets(P[k] + d * (l * .86)[:, None], d, [1.35] * len(k), np.array([(.300, .040, .030), (.420, .330, .200), (.060, .080, .170), (.330, .180, .040)])[g.integers(0, 4, len(k))], "peint_corne", 4, .95, .1, 5)))
    P, N = surface(corps, 3000, 9, lambda P: (P[:, 2] < 30) * (P[:, 0] < 19) * 1.0)
    k = espace(P, 2.6)[:52]
    o.append(fige(epines(P[k], unit(N[k] + (-.5, 0, -.2)), g.uniform(3, 6, len(k)), .5, "peint_poil", CH0 * .7, CH2, 3, 5, .2, (0, 0, -1))))
    # ---- huit yeux
    for c, R in (((23.6, 3.2, 28.2), 2.5), ((20.2, 6.6, 29.0), 1.7), ((24.2, 2.6, 24.6), 1.05), ((22.0, 6.6, 26.0), 1.05)):
        for s in (1, -1):
            o.append(eti(fige(net(H.blob((c[0], c[1] * s, c[2]), (R, R, R), "oeil_v", sub=1), 0)), "TETE"))
            o.append(eti(fige(net(teint(H.blob((c[0] - .5, c[1] * s, c[2] + R * .25), (R * 1.0, R * 1.32, R * 1.22), "peint_chitine", sub=1), CH0 * 1.4), 30)), "TETE"))
    # ---- les ciseaux
    for s, nm in ((1, "BA"), (-1, "BB")):
        a_, b_ = np.array((26.0, s * 4.2, 20.5)), np.array((42.0, -s * 1.2, 9.5))
        o.append(eti(fige(cordon([(20, s * 4.6, 24), (24, s * 5.4, 23), a_], [2.4, 3.2, 1.9], "peint_chitine", CH1, 6, 4, 3, .05)), nm))
        o.append(eti(fige(lame2(a_ - unit(b_ - a_) * 1.5, b_, (.45, s * .25, .86), 2.7, .75, "peint_fer", lambda P, N: mel(mel(AC0, AC1, sstep(26, 40, P[:, 0])), ROUILLE, sstep(.0, .25, fbm(P / 3, 3, 4)) * .8), (1, .95, .8, .5, .05))), nm))
        o.append(eti(fige(net(teint(H.blob((29.5, s * 3.4, 18.2), (1.3, 1.3, 1.3), "peint_fer", sub=1), ROUILLE * 1.3), 30)), nm))
    for s, nm in ((1, "BRG"), (-1, "BRD")):                    # palpes : deux doigts bandes de fil
        o.append(eti(fige(cordon([(17, s * 6.5, 23), (25, s * 11, 27), (31, s * 10, 21), (33.5, s * 8, 13)], [1.7, 1.9, 1.5, .5], "peint_chitine", CH1, 5, 8, 4, .1)), nm))
        o.append(eti(fige(tuyaux([(spline([(29.5, s * 10.4, 23.5), (31.4, s * 9.8, 20), (32.6, s * 9.0, 17)], 4), [1.9, 2.15, 1.9, 1.5], LAINE[2], LAINE[4])], "peint_toile", 5, 60)), nm))
    # ---- huit pattes : une cuisse de chitine, une aiguille
    for i, (h, k_, b) in enumerate(PT):
        for s in (1, -1):
            nm = "P%d" % (i + 1 + 4 * (s < 0))
            j = i + 4 * (s < 0)
            m = np.array((1, s, 1.0))
            h_, k, b_ = (np.array(q, float) * m for q in (h, k_, b))
            os_ = j in (2, 5)
            c0, c1 = (OSS * .55, OSS * 1.1) if os_ else (AC0, AC1)
            o.append(eti(fige(cordon([h_, h_ * .6 + k * .4 + (0, 0, 2.6), h_ * .25 + k * .75 + (0, 0, 1.2), k], [2.0, 2.9, 2.2, 1.5], "peint_chitine", mel(CH0, CH1, .35).ravel(), 6, 6, j, .12, CH2 * .7, 50)), nm))
            u = unit(k - b_)
            w = unit(np.cross(u, np.cross((0, 0, 1), u)))
            o.append(eti(fige(tuyaux([(np.array([b_, b_ * .8 + k * .2, b_ * .4 + k * .6, k + u * 3.4]), [.10, .85, 1.25, 1.35], c1, c0)], "peint_corne" if os_ else "peint_fer", 5, 50)), nm))
            T0, T1 = k + u * 2.6, k + u * 11.5                  # le chas
            for e in (1, -1):
                X = np.array([T0, T0 + u * 2 + w * e * 1.5, (T0 + T1) / 2 + w * e * 1.7, T1 - u * 1.2 + w * e * .8, T1 + u * .5])
                o.append(eti(fige(tuyaux([(X, [.9, .72, .68, .75, .35], c0, c1)], "peint_corne" if os_ else "peint_fer", 4, 50)), nm))
            cl = np.array(LAINE[(j * 5 + 1) % 6])
            o.append(eti(fige(tuyaux([(np.array([k - u * 3.6, k - u * 2.4, k - u * .8, k + u * .8, k + u * 2.2]), [1.6, 2.5, 2.1, 2.6, 1.6], cl, cl * .8)], "peint_toile", 6, 40)), nm))
            t_ = np.array([.25, .45, .62, .8, .9])
            e_ = np.array([unit(np.cross(k - h_, (0, 0, 1)) * q) for q in (1, -1, 1, -1, 1)])
            o.append(eti(fige(epines(h_ + (k - h_) * t_[:, None] + (0, 0, 1.6), e_ * .8 + unit(k - h_) + (0, 0, .5), 4.2, .5, "peint_poil", CH0, CH2, 3, j, .1)), nm))
            if j in (0, 1, 3, 4, 6, 7):                         # le fil qui sort du chas et retourne a la pelote
                A = (T0 + T1) / 2
                Bp = Ca + unit((np.array((4, s * 9, 12.0)) if i < 2 else np.array((-6, s * 12, 6.0)))) * 17.0
                Mi = (A + Bp) / 2 - (0, 0, 9 + 2 * i)
                X = spline([A + w * 1.2, A - w * 2.2 - u * 3, Mi, Bp], 8)
                q = tuyaux([(X, [.42] * 8, cl * 1.1, cl * .8)], "peint_toile", 3, 80)
                set_col(q, "tt", np.linspace(0, 1, 8)[((getV(q)[:, None] - X[None]) ** 2).sum(2).argmin(1)].astype(np.float32))
                o.append(eti(fige(q), "ECH"))
    finir(o, "SM_C_Tisserelle", 9000, 1024, pied=(0, 90, .45), az=-34, el=24, vues=(("jeu", -38, 40), ("face", -18, 8), ("cote", -90, 6), ("dos", 146, 28), ("tete", -26, 24, .42, (18, 0, 26)), ("dessus", -90, 56)))


# ================================================================== 9. Suintant
def suintant():
    """La roche qui a digere : une coulee pale et froide, et ce qu'elle n'a pas fini d'avaler."""
    reset()
    commun()
    PS.GR["degats"] = .4
    peinte("peint_gel", .09, lueur_=True, edge=.35, ao=15, bump=.35, bump_scale=.6, lo=.6, hi=1.35, genre=None)
    peinte("peint_pierre", .74, edge=1.1, ao=8, bump=.9, bump_scale=.5, lo=.5, hi=1.25, genre="pierre")
    peinte("peint_os", .55, edge=1.2, ao=6, bump=.6, bump_scale=.7, lo=.5, hi=1.25, genre=None)
    peinte("peint_bois", .82, edge=1.3, ao=6, bump=.9, bump_scale=.7, lo=.5, hi=1.3, genre="bois")
    peinte("peint_fer", .56, .5, edge=1.8, ao=5, bump=.6, lo=.45, hi=1.5, genre="cuir")
    o = []
    g = np.random.default_rng(91)
    G0, G1, G2 = np.array((.014, .036, .046)), np.array((.075, .140, .125)), np.array((.500, .540, .380))
    O0, O1 = np.array((.200, .140, .075)), np.array((.480, .400, .270))
    L = [(ell3((-2, 0, 8), (38, 31, 11)), 0), (limb3([(-32, -4, 10), (-14, 3, 21), (8, 1, 30), (19, -2, 38)], [11, 18, 19, 13]), 7), (ell3((27, 1, 42), (9.5, 12.5, 7.5)), 5), (ell3((-6, 17, 18), (13, 11, 12)), 6), (ell3((8, -18, 16), (14, 11, 13)), 6),
         (ell3((36, 20, 2), (15, 9, 6.5)), 6), (ell3((41, 2, 1.5), (13, 9, 5)), 6), (ell3((35, -19, 2), (15, 8.5, 6.5)), 6), (ell3((11, 32, 1.5), (9, 11, 5.5)), 6), (ell3((-19, 28, 2), (11, 12, 6)), 6), (ell3((-39, 11, 1.5), (13, 9, 5.5)), 6), (ell3((-42, -12, 1.5), (13, 8, 5)), 6), (ell3((-18, -30, 2), (10, 11, 6)), 6), (ell3((12, -33, 1.5), (9, 9, 5)), 6),
         ("-", ell3((39, 0, 24), (15, 11.5, 11.5)), 4)]
    L += [(ell3(c, (r, r, r * .9)), 1.6) for c, r in (((-20, 9, 34), 5.0), ((2, -12, 40), 4.2), ((-3, -28, 17), 4.6), ((25, 13, 38), 3.6), ((-30, -13, 17), 4.2), ((8, 24, 23), 4.4), ((-33, 7, 16), 3.4))]      # cloques
    L += [(limb3([(x, y, z), (x + 1, y * 1.04, z - l)], [2.6, .7]), 1.6) for x, y, z, l in ((35, -6, 39, 8), (36.5, 2, 38, 5), (34, 8.5, 38, 10), (29, 12.5, 36, 8), (30, -12.5, 36, 11))]      # le bord goutte
    v = fonds(L, 1.0, 4)
    v = fonds(L, 1.05, 4)
    an = np.arctan2(v.Y, v.X - 6)
    D = v.D + 1.25 * np.sin(an * 11 + 1.6 * np.sin(v.Z / 7) + 1.0 * np.sin(v.X / 9)) * np.clip((v.Z - 4) / 12, 0, 1) * np.clip((60 - v.Z) / 12, 0, 1) * np.clip((np.hypot(v.X - 6, v.Y) - 5) / 13, 0, 1)      # coulures
    D = np.maximum(ronge(D, v, 1.3, 11, 3, 0.0), .1 - v.Z)
    corps = v.mesh(D, M["peint_gel"], 2300, 1)
    fige(tailler(corps, 4.5, .12, 32, 3))
    gu = np.array((31, 0, 24.0))

    def gel(P, N):
        x, y, z = P.T
        mince = np.clip(sstep(8, 1.5, z) * .95 + sstep(.0, .8, N[:, 2]) * sstep(28, 46, z) * .75 + sstep(.02, .3, fbm(P / 8, 3, 3)) * .25, 0, 1)      # les bords minces laissent passer le jour
        c = mel(mel(G0, G1, sstep(-.2, .25, fbm(P / 14, 3, 8)) * .8 + .1), G2, mince)
        c = mel(c, (.200, .105, .034), sstep(.14, .3, fbm(P * (1, 1, .35) / 6 + 4, 3, 12)) * .55)      # veines de rouille
        return mel(c, (.300, .420, .160), np.exp(-(((P - gu) / (13, 13, 11)) ** 2).sum(1)) * .9)
    o.append(teint(corps, gel, lambda P, N: .45 * np.exp(-(((P - gu) / (11, 13, 11)) ** 2).sum(1))))
    sol_(corps, .0)
    # ---- filaments tendus dans la gueule, gouttes
    B = []
    for x, y, z0, z1, r in ((31, 9.5, 41, 6, 1.3), (33, -9, 41, 6, 1.5), (26, -11, 39, 8, 1.1), (26, 12, 39, 8, 1.0), (37, 4.5, 41, 5, .9)):
        X = spline([(x - 3, y, z0 + 2), (x - .5, y * 1.05, (z0 * .6 + z1 * .4)), (x, y * 1.1, z1 * .8 + z0 * .2), (x + 1, y * 1.15, z1 - 3)], 6)
        B.append((X, np.array([1.9, 1.0, .7, .6, .9, 2.0]) * r, G2 * .9, G2 * .6))
    o.append(eti(fige(tuyaux(B, "peint_gel", 5, 60)), "P1"))
    P, N = surface(corps, 3000, 5, lambda P: (P[:, 2] > 8) * 1.0)
    k = espace(P, 12)[:0]
    k = espace(P, 9)[:26]

    # ---- le crane : une bete a cornes, prise jusqu'aux joues
    vc = fonds([(ell3((0, 0, 0), (7.2, 5.6, 5.6)), 0), (limb3([(4, 0, -.8), (11, 0, -3), (16.5, 0, -4.6)], [4.6, 3.1, 2.3]), 2), (miy(ell3((4, 4.4, 1.2), (3.2, 1.8, 1.4))), 1), ("-", miy(ell3((5.4, 4.8, -1.2), (2.5, 2.1, 2.1))), .5), ("-", miy(limb3([(13, .9, -1.5), (17.5, 1.1, -3.2)], [.8, .9])), .3), ("-", ell3((-6, 0, -5), (6, 4, 4)), 1)], .5, 3)
    cr = [fige(teint(tailler(vc.mesh(ronge(vc.D, vc, .3, 4, 3, .5), M["peint_os"], 420, 1), 1.8, .35, 27, 3), lambda P, N: mel(mel(O1, O0, sstep(-.1, .25, fbm(P / 3, 3, 4)) * .8), (.040, .036, .028), np.maximum(gs(P * (1, 0, 1) + np.abs(P[:, 1:2]) * (0, 1, 0), (5.2, 4.2, -1.2), (2.2, 2.0, 1.9)) * 1.3, 0))))]
    for s in (1, -1):
        X = spline([(-1.5, s * 3.6, 3), (-1, s * 9, 6.5), (1, s * 14.5, 11), (5, s * 16.5, 17)], 7)
        cr.append(corne_(X[: 7 if s > 0 else 5], [2.3, 2.0, 1.5, .3 if s > 0 else 1.2], 5, O0 * .45, O0 * 1.1, 5, .10, 7, "peint_os"))
    for q in cr:
        o.append(eti(pose_(q, (-11, 16, -6), (36, -1, 28.5), 1.28), "TETE"))
    # ---- cotes, os longs, un manche de pioche
    B = []
    for i, x in enumerate((-22, -15, -8, -1)):
        r = 13.5 + 2.5 * math.sin(i * 1.1)
        a = np.linspace(2.75, .62 + .16 * (i % 2), 7)
        X = np.stack([x + 2.5 * np.cos(a * 2), 3 + r * np.cos(a), 24 + .9 * i + (r + 1.5) * np.sin(a)], 1)
        B.append((X, [1.1, 1.5, 1.5, 1.4, 1.3, 1.1, .5], O0 * 1.2, O1))
    o.append(fige(tuyaux(B, "peint_os", 5, 45)))
    for a, b, r in (((-18, -18, 14), (-34, -31, 27), 1.7), ((14, 20, 22), (22, 36, 25), 1.5)):
        a, b = np.array(a, float), np.array(b, float)
        o.append(fige(tuyaux([(np.array([a, a * .6 + b * .4, a * .1 + b * .9, b, b + unit(b - a) * r * .8]), [r, r * .85, r, r * 1.8, r * .9], O0, O1)], "peint_os", 6, 45)))
    a, b = np.array((-10.0, 8, 26)), np.array((-31.0, 21, 56))
    d = unit(b - a)
    o.append(fige(tuyaux([(np.array([a, a * .5 + b * .5, b]), [1.5, 1.6, 1.7], (.120, .078, .042), (.250, .170, .095))], "peint_bois", 6, 45)))
    w = unit(np.cross(d, (.3, .6, .2)))
    c = b - d * 3
    fe = lambda P, N: mel((.105, .100, .105), (.200, .080, .034), sstep(-.1, .2, fbm(P / 4, 3, 5)))
    for s, l in ((1, 17), (-1, 9)):
        X = np.array([c, c + w * s * l * .5 - d * .8, c + w * s * l - d * 4.2])
        o.append(fige(net(teint(tube(X, [2.5, 1.9, .25 if s > 0 else 1.5], 4, M["peint_fer"]), fe), 35)))
    # ---- pierres avalees, gravier traine
    for i, (c, r) in enumerate((((-4, -21, 24), 6.0), ((14, 17, 21), 5.2), ((-30, 6, 19), 5.0), ((3, 12, 41), 4.6), ((20, -20, 12), 4.8), ((-14, -14, 32), 3.8), ((-19, 25, 11), 4.2))):
        o.append(fige(bloc_(c, (r, r * .85, r * .8), 60 + i, np.array((.120, .115, .112)) * (.8 + .1 * (i % 5)), 74, (i * 31, i * 17, i * 57), .12, 1, "peint_pierre", .05)))
    P, N = surface(corps, 2500, 15, lambda P: (P[:, 2] < 14) * (P[:, 2] > 2) * 1.0)
    k = espace(P, 6)[:18]
    o.append(fige(galets(P[k], N[k], g.uniform(1.0, 2.4, len(k)), np.array([(.130, .125, .115), (.080, .078, .080), (.200, .170, .120)])[g.integers(0, 3, len(k))], "peint_pierre", 5, .7, .3, 5)))
    finir(o, "SM_C_Suintant", 5000, 1024, pied=(0, 20, .3), az=-34, el=18, vues=(("jeu", -38, 40), ("face", -20, 8), ("cote", -90, 6), ("dos", 146, 28), ("tete", -30, 22, .5, (30, 0, 34)), ("dessus", -90, 56)))


# ================================================================== 10. Nocturin
def troue(o, C, r):
    """Perce une toile a deux faces : enleve les faces dont le centre est dans un des trous."""
    import bmesh
    b = bmesh.new()
    b.from_mesh(o.data)
    C = np.asarray(C, float)
    r = np.broadcast_to(np.asarray(r, float), (len(C),))
    k = [f for f in b.faces if (np.linalg.norm(C - np.array(f.calc_center_median()), axis=1) < r).any()]
    bmesh.ops.delete(b, geom=k, context="FACES")
    b.to_mesh(o.data)
    b.free()
    return o


def nocturin():
    """Chauve-souris de grotte : une petite bete de poil et de dents entre deux ailes taillees dans de vieilles voiles, tendues sur des baleines."""
    reset()
    commun()
    PS.GR["degats"] = .4
    etoffes("peint_etoffe", np.array([(.070, .066, .098), (.205, .160, .110), (.135, .036, .034), (.120, .110, .100)]), ao=5, bump_scale=1.6)
    peinte("peint_peau", .66, edge=.9, ao=6, bump=.8, bump_scale=.9, lo=.5, hi=1.25, genre=None)
    peinte("peint_poil", .90, edge=.7, ao=6, bump=.4, bump_scale=1.2, streak=(1, 1, .35), lo=.6, hi=1.2, genre=None)
    peinte("peint_corne", .52, edge=1.4, ao=4, bump=.6, bump_scale=1.0, lo=.5, hi=1.3, genre=None)
    peinte("peint_oeil", .14, lueur_=True, edge=.2, ao=1, bump=0, genre=None)
    peinte("peint_loque", .92, edge=1.0, ao=4, bump=.6, lo=.55, hi=1.25, genre="tissu")
    mk("fil_clair", (.330, .260, .160), .85, lo=.50, hi=1.5, edge=.9, ao=3, genre=None, cool=0)
    o = []
    g = np.random.default_rng(101)
    V = {k: np.array(q, float) for k, q in betes3_rig.NOC.items()}
    P0, P1, PE = np.array((.040, .030, .032)), np.array((.140, .098, .078)), np.array((.230, .120, .100))
    B0_, B1_ = np.array((.080, .052, .034)), np.array((.300, .225, .140))
    # ---- le corps
    L = [(ell3((3, 0, 130), (12.5, 9.2, 9.0)), 0), (ell3((-12, 0, 126.5), (10, 6.8, 6.8)), 5), (ell3((12, 0, 133), (6, 6, 6)), 4), (ell3((19, 0, 135.5), (7.2, 6.8, 6.2)), 3), (ell3((25.5, 0, 133.4), (4.2, 3.7, 3.0)), 2), (miy(ell3((25, 2.6, 131.8), (3.2, 1.9, 2.0))), 1), (miy(ell3((22.5, 3.4, 138.4), (2.8, 2.0, 1.3))), 1),
         ("-", miy(ell3((29.4, 1.2, 134.4), (1.2, .7, .9))), .3), ("-", ell3((27.5, 0, 129.6), (4.6, 2.5, 1.7)), .5), (miy(limb3([V["EP"] * (1, .7, 1), V["EP"]], [5, 3.6])), 3), (miy(limb3([(-16, 4, 124), V["PA"]], [3.2, 1.6])), 1.5)]
    v = fonds(L, .55, 3)
    corps = v.mesh(ronge(v.D, v, .5, 5, 3, .7), M["peint_peau"], 1000, 1)
    fige(tailler(corps, 2.0, .36, 27, 3))

    def peau(P, N):
        c = mel(P0, P1, sstep(-.15, .3, fbm(P / 5, 3, 2)))
        c = mel(c, PE, sstep(22.5, 26, P[:, 0]) * .9)
        return mel(c, P0 * .5, np.maximum(gs(P, (27.5, 0, 129.8), (3.5, 2.2, 1.6)), gs(P * (1, 0, 1) + np.abs(P[:, 1:2]) * (0, 1, 0), (29.6, 1.2, 134.4), (1.2, .8, .9))) * 1.2)
    o.append(teint(corps, peau))
    eti(corps, lambda P: np.where((P[:, 0] < -17) & (np.abs(P[:, 1]) > 2) & (P[:, 2] < 124), np.where(P[:, 1] > 0, "JAG", "JAD"), np.where(P[:, 0] > 14, "TETE", "")).astype(object))
    ou = lambda P: (P[:, 0] < 20.5) * (P[:, 0] > -21) * (np.abs(P[:, 1]) < 9.5) * (1 + 1.4 * sstep(4, 12, P[:, 0]) * (P[:, 2] < 134))
    sens = lambda P, N: np.stack([-1.0 + 0 * P[:, 0], np.sign(P[:, 1]) * .2, -.35 + 0 * P[:, 0]], 1)
    robe = lambda P, N: mel(mel(P0 * 1.4, P1 * 1.1, sstep(-.15, .3, fbm(P / 6, 3, 3))), (.330, .225, .130), sstep(4, 14, P[:, 0]) * sstep(134, 126, P[:, 2]) * .8)
    lab = lambda P: np.where(P[:, 0] > 14, "TETE", "").astype(object)
    o.append(eti(toison(corps, 3.1, sens, lambda P: 5.6 + 2.4 * sstep(4, 12, P[:, 0]) * (P[:, 0] < 15), lambda P: 1.15 + 0 * P[:, 0], ou, 5, robe, "peint_poil", .5, 1.4, .24, .18, 128, .55, .95), lab))
    # ---- oreilles demesurees, feuille du nez, crocs, yeux
    for s, nm in ((1, "ORG"), (-1, "ORD")):
        a, b = V["OA"] * (1, s, 1), V["OB"] * (1, s, 1)
        d, n_ = b - a, unit((.85, s * .30, .25))
        w = unit(np.cross(d, n_))
        G = np.array([[a + d * t + w * r * q + n_ * (abs(q) * r * .55 - 1.2 * math.sin(PI * t)) for q in (-1, -.5, 0, .5, 1)] for t, r in ((0, 2.4), (.28, 4.6), (.60, 4.4), (.84, 2.4), (1, .25))])
        if s < 0:
            G[2, 4], G[3, 4] = G[2, 3] * .8 + G[2, 4] * .2, G[3, 3]      # morceau arrache
        o.append(eti(fige(teint(feuille3(G, .6, "peint_peau"), lambda P, N: mel(P0 * 1.4, PE * 1.1, sstep(.1, .5, N @ n_)))), nm))
        o.append(eti(fige(net(H.blob((24.2, s * 3.9, 136.2), (1.35, 1.35, 1.35), "peint_oeil", sub=1), 0)), "TETE"))
        teint(o[-1], (.95, .62, .16), .75)
        o.append(eti(fige(epines([(27.6, s * 1.9, 131.4), (26.0, s * 2.5, 131.2)], [(.1, 0, -1), (0, 0, -1)], [3.8, 2.2], .62, "peint_corne", B1_, (.75, .66, .50), 4, 3, .1)), "TETE"))
    G = np.array([[(28.6 - 1.8 * t - 2 * abs(q) * r / 3, q * r, 135.4 + 6.2 * t) for q in (-1, 0, 1)] for t, r in ((0, 2.0), (.45, 2.5), (1, .3))])
    o.append(eti(fige(teint(feuille3(G, .6, "peint_peau"), PE * .9)), "TETE"))
    # ---- les ailes : cinq pans de toile par cote
    m1 = np.array((1, -1, 1.0))
    li = lambda *L_: ligne([np.array(q, float) for q in L_])
    toiles = []
    for s, m in ((1, np.ones(3)), (-1, m1)):
        q = {k: x * m for k, x in V.items()}
        D1, D2, D3 = (li(q["PO"], q["J%d" % i], q["T%d" % i]) for i in (1, 2, 3))
        LC, LB = li(q["CO"], q["CO"] * .45 + q["PA"] * .55 + (0, 0, 1), q["PA"]), li(q["EP"], (-8, 6.5 * s, 129), (-19, 3.5 * s, 125.5))
        LE, LF = li(q["CO"], q["EP"]), li(q["CO"], q["PO"])
        for j_, (A, B, nu, nv, cr, bo, de) in enumerate(((D1, D2, 8, 6, .20, .05, .16), (D2, D3, 8, 6, .22, .07, .20), (D3, LC, 8, 6, .20, .08, .16), (LC, LB, 7, 5, .16, .06, .10), (LE, LF, 5, 4, .30, .02, .05))):
            w = panneau(A, B, "PAN%d" % (j_ + 1) if j_ < 4 else "MOUL", nu, nv, cr, bo, .9, 11 + j_ + 7 * (s < 0), de, (0, 0, 1) if j_ != 4 else (0, 0, 1), "peint_etoffe")
            toiles.append(w)
    pat = Rapiecage(np.concatenate([getV(q) for q in toiles]).astype(float), 46, np.array([(.070, .066, .098), (.205, .160, .110), (.135, .036, .034), (.120, .110, .100)]), 9, 2.5)

    def use(P, N):
        t = np.ones((len(P), 3)) * (1.05 + .5 * fbm(P / 12, 3, 9))[:, None]
        return t * mel(np.ones(3), (.50, .40, .32), sstep(.02, .25, fbm(P / 9 + 4, 3, 7)) * .8), np.zeros(len(P))
    trous = [(-4, 62, 133), (-20, 38, 131), (-14, -58, 131), (-12, -22, 131), (10, -66, 135)]
    bords = []                                                 # points du bord de fuite, pour les effiloches
    for i, w in enumerate(toiles):
        if i % 5 < 3:
            P = getV(w).astype(float)
            bords.append((P[7 * 6:8 * 6] + P[8 * 6 + 7 * 6:8 * 6 + 8 * 6]) / 2)
    for w in toiles:
        a = get_col(w, "anim").copy()
        pat.pose(w, 0.0, use)
        set_col(w, "anim", a)
        troue(w, trous, [4.6, 3.8, 5.0, 3.6, 3.2])
        o.append(w)
        if len(w.data.polygons) > 150:
            P, N = surface(w, 5000, 3, lambda P: 1.0 * (np.abs(P[:, 1]) > 8))
            d = np.sort(pat.dist(P)[0], 1)
            k = np.nonzero((d[:, 1] - d[:, 0] < .7) & (N[:, 2] > 0))[0]
            k = k[espace(P[k], 5.0)][:9]
            if len(k):
                o.append(eti(fige(poignees(P[k], unit(g.normal(0, 1, (len(k), 3)) * (1, 1, 0)), N[k], [2.2] * len(k), .42, "fil_clair", .7, 3)), "ROS"))
    # ---- baleines, coutures, bras
    for s, m in ((1, np.ones(3)), (-1, m1)):
        q = {k: x * m for k, x in V.items()}
        o.append(eti(fige(cordon([q["EP"], (q["EP"] + q["CO"]) / 2 + (1, 0, .6), q["CO"]], [3.4, 2.8, 2.0], "peint_peau", P1, 6, 5, 3, .08)), "BRG" if s > 0 else "BRD"))
        o.append(eti(fige(cordon([q["CO"], (q["CO"] + q["PO"]) / 2 + (1, 0, .6), q["PO"]], [2.2, 1.9, 1.5], "peint_peau", P1, 6, 6, 3, .08)), "ALG" if s > 0 else "ALD"))
        o.append(eti(fige(epines([q["PO"]], [(.9, .15 * s, .7)], [8.5], 1.1, "peint_corne", B0_, B1_, 5, 3, .7, (0, 0, -1))), "ALG" if s > 0 else "ALD"))
        for i in (1, 2, 3):
            X = spline([q["PO"], q["J%d" % i], q["T%d" % i] + unit(q["T%d" % i] - q["J%d" % i]) * 2.5], 7) + (0, 0, .35)
            o.append(eti(fige(tuyaux([(X, [1.35, 1.1, 1.0, 1.25, .8, .6, .2], B0_, B1_)], "peint_corne", 4, 60)), ("BA", "BB", "BC")[i - 1]))
            t = np.linspace(.6, 5.6, 6)
            Y = np.stack([np.interp(t, np.arange(7), X[:, j_]) for j_ in range(3)], 1)
            u = unit(X[-1] - X[0])
            o.append(eti(fige(poignees(Y + (0, 0, .2), np.cross(u, (0, 0, 1)) + g.normal(0, .15, (6, 3)), [(0, 0, 1.0)] * 6, [2.8] * 6, .40, "fil_clair", 1.0, 3)), ("BA", "BB", "BC")[i - 1]))
        # effiloches au bord de fuite
        A = np.concatenate([b[1:5] for b in bords[0 if s > 0 else 3:][:3]])
        A = A[g.permutation(12)[:9]] + (.8, 0, 0)
        o.append(eti(fige(brins(A, [(-1, 0, -.35)] * 9, g.uniform(6, 14, 9), g.uniform(.5, .9, 9), (.160, .120, .080), (.070, .050, .040), "peint_loque", .8, 3, 5, .25)), "ROS"))
        # pattes griffues
        a = q["PA"]
        o.append(eti(fige(epines([a + (0, d * s, 0) for d in (-1.2, 0, 1.2)], [(-.25, .25 * d, -1) for d in (-1, 0, 1)], [6.5, 7.5, 6.5], .85, "peint_corne", B0_, B1_, 4, 5, .8, (1, 0, -.2))), "JAG" if s > 0 else "JAD"))
    finir(o, "SM_C_Nocturin", 6000, 1024, pied=(0, 1, 0), az=-34, el=24, vues=(("jeu", -38, 40), ("face", -14, 6), ("cote", -90, 6), ("dos", 146, 34), ("tete", -30, 14, .34, (16, 0, 136)), ("dessus", -90, 80)))


# ================================================================== 11. Taupard
def taupard():
    """Taupe-homme : tout en epaules, des pioches au bout des bras, une lampe pour les autres (lui n'y voit rien), une hotte de minerai."""
    reset()
    commun()
    PS.GR["degats"] = .6
    matieres4()
    peinte("peint_verre", .12, lueur_=True, edge=.2, ao=1, bump=0, genre=None)
    peinte("peint_pierre", .72, lueur_=True, edge=1.2, ao=6, bump=.9, bump_scale=.7, lo=.5, hi=1.25, genre="pierre")
    peinte("peint_bois", .82, edge=1.3, ao=6, bump=.9, bump_scale=.7, streak=(1, 1, .3), lo=.5, hi=1.3, genre="bois")
    peinte("peint_laiton", .42, .7, edge=1.6, ao=5, bump=.5, lo=.45, hi=1.5, genre=None)
    o = []
    g = np.random.default_rng(111)
    V = {k: np.array(q, float) for k, q in betes3_rig.TPD.items()}
    EP, CO, PO, HA, GE, CH = (V[k] for k in ("EP", "CO", "PO", "HA", "GE", "CH"))
    F0, F1, PE = np.array((.028, .026, .032)), np.array((.105, .088, .082)), np.array((.340, .165, .140))
    CU0, CU1 = np.array((.050, .028, .018)), np.array((.170, .092, .050))
    AC0, AC1 = np.array((.110, .105, .110)), np.array((.400, .385, .380))
    # ---- le corps d'un bloc
    L = [(ell3((1, 0, 56), (23, 26, 22)), 0), (ell3((-1, 0, 80), (22, 30, 20)), 9), (ell3((-9, 0, 94), (18, 25, 15)), 7), (miy(ell3((0, 25, 88), (14, 12, 15))), 6), (limb3([(5, 0, 95), (18, 0, 100)], [17, 13]), 6), (ell3((21, 0, 102), (13.5, 13, 12)), 4), (limb3([(28, 0, 100), (40, 0, 95.5), (49, 0, 94)], [8.6, 5.6, 3.6]), 3), (ell3((51.5, 0, 94.6), (3.2, 4.2, 3.2)), 1), (miy(ell3((26, 8, 95), (6, 5, 5))), 2.5),
         ("-", miy(ell3((54.4, 1.7, 95.0), (1.3, .9, 1.1))), .4), ("-", limb3([(47, 0, 89.6), (34, 0, 90.5)], [1.5, 2.6]), .8)]
    v = fonds(L, 1.0, 4)
    D = ronge(v.D, v, 1.1, 8, 3, 1.2)
    corps = v.mesh(D, M["peint_peau"], 2000, 1)
    fige(tailler(corps, 3.4, .32, 28, 3))
    lim = lambda P: sstep(31, 37, P[:, 0] - .15 * (P[:, 2] - 95)) * (P[:, 2] > 84)

    def peau(P, N):
        c = mel(F0, F1, sstep(-.15, .3, fbm(P / 9, 3, 2)))
        c = mel(c, PE, lim(P))
        c = mel(c, (.055, .028, .024), np.maximum(gs(P * (1, 0, 1) + np.abs(P[:, 1:2]) * (0, 1, 0), (54.6, 1.7, 95), (1.4, 1.0, 1.1)), gs(P, (40, 0, 90), (9, 3, 1.6))) * 1.1)
        return mel(c, (.130, .090, .055), sstep(.04, .3, fbm(P / 12 + 5, 3, 7)) * sstep(75, 35, P[:, 2]) * .8)
    o.append(teint(corps, peau))
    eti(corps, lambda P: np.where((P[:, 0] > 16) & (P[:, 2] > 88), "TETE", "").astype(object))
    # ---- bras de terrassier, jambes courtes
    vb = fonds([(limb3([EP, (EP + CO) / 2 + (0, 2, 0), CO], [13.0, 11.5, 9.0]), 0), (limb3([CO, (CO + PO) / 2 + (-1, 3, 0), PO], [9.5, 12.5, 9.0]), 4), (ell3(tuple(PO + (3, 0, -5)), (8.5, 9.5, 7.0)), 4)], 1.0, 4)
    vj = fonds([(limb3([HA, GE], [12.5, 9.0]), 0), (limb3([GE, CH], [8.5, 6.6]), 4), (limb3([CH + (0, 0, -3), CH + (8, 1.5, -3.6), CH + (15, 2, -4.4)], [6.6, 5.8, 3.8]), 3)], .95, 4)
    membres = []
    for s, a, b in ((1, "BRG", "JAG"), (-1, "BRD", "JAD")):
        for vv, nm, n in ((vb, a, 620), (vj, b, 430)):
            q = vv.mesh(ronge(vv.D, vv, 1.0, 7, 5 + s, 1.0), M["peint_peau"], n, 1)
            if s < 0:
                setV(q, getV(q) * (1, -1, 1))
                q.data.flip_normals()
            fige(tailler(q, 3.0, .32, 28, 3 + s))
            teint(q, lambda P, N: mel(peau(P * (1, 1, 1) - (0, 0, 0), N), PE * .8, sstep(PO[2] + 2, PO[2] - 6, P[:, 2]) * (np.abs(P[:, 1]) > 34) + sstep(9, 5, P[:, 2]) * (np.abs(P[:, 1]) < 30) * .8))
            sol_(q)
            o.append(eti(q, nm))
            membres.append((q, nm))
    # ---- pelage ras, en ecailles de velours sale
    robe = lambda P, N: mel(mel(F0 * 1.3, F1, sstep(-.15, .3, fbm(P / 10, 3, 3))), (.190, .150, .120), sstep(.12, .35, fbm(P / 9 + 6, 2, 14)) * .6)
    sens = lambda P, N: np.stack([-.55 + 0 * P[:, 0], np.sign(P[:, 1]) * .25, -1.0 + 0 * P[:, 0]], 1)
    ou = lambda P: (1 - lim(P)) * (P[:, 0] < 31) * ((P[:, 2] > 72) | (P[:, 0] < -8)) * (P[:, 2] > 42) * ~((P[:, 0] < -8) & (P[:, 2] < 98) & (P[:, 2] > 48) & (np.abs(P[:, 1]) < 17)) * (np.abs(P[:, 2] - 107 - .5 * (P[:, 0] - 21)) > 3.0)
    o.append(eti(toison(corps, 5.0, sens, lambda P: 8.0 + 0 * P[:, 0], lambda P: 1.75 + 0 * P[:, 0], ou, 5, robe, "peint_poil", .5, 1.45, .16, .14, 205, .55, 1.0), lambda P: np.where((P[:, 0] > 16) & (P[:, 2] > 88), "TETE", "").astype(object)))
    for q, nm in membres:
        if nm[0] == "B":
            o.append(eti(toison(q, 5.0, lambda P, N: np.stack([-.2 + 0 * P[:, 0], np.sign(P[:, 1]) * .2, -1.0 + 0 * P[:, 0]], 1), lambda P: 8.5 + 0 * P[:, 0], lambda P: 1.75 + 0 * P[:, 0], lambda P: (P[:, 2] > PO[2] + 4) * 1.0, 6, robe, "peint_poil", .5, 1.45, .16, .14, 58, .55, 1.0), nm))
    # ---- les pioches : trois grandes griffes ferrees et un pouce
    for s, nm in ((1, "AVG"), (-1, "AVD")):
        m = np.array((1, s, 1.0))
        for i, (dy, l) in enumerate(((-6.0, 24), (.2, 29), (6.4, 25), (-9.0, 12))):
            a = (PO + (7, dy, -8)) if i < 3 else (PO + (4, -8.5, -4))
            d = unit((.80, .05 * dy if i < 3 else -.8, -.55))
            X = spline([a - d * 3, a + d * l * .30 + (1.0, 0, 1.6), a + d * l * .68 + (.5, 0, .2), a + d * l + (-2.6, 0, -4.4)], 6) * m
            q = tube(X, [3.0, 3.3, 3.0, 2.4, 1.5, .25], 5, M["peint_fer"])
            P = getV(q).astype(float)
            j_ = ((P[:, None] - X[None]) ** 2).sum(2).argmin(1)
            P[:, 1] = X[j_, 1] + (P[:, 1] - X[j_, 1]) * .72
            setV(q, P)
            o.append(eti(fige(net(teint(q, lambda P, N, X=X, d=d: mel(mel((.052, .040, .034), AC0, sstep(.25, .40, ((P - X[0]) @ (d * m)) / l)), AC1, sstep(.70, 1.0, ((P - X[0]) @ (d * m)) / l + .15 * fbm(P / 3, 2, 3)))), 40)), nm))
            c = X[2]
            t_ = unit(X[3] - X[1])
            r_ = np.linspace(0, TAU, 7)
            u_ = unit(np.cross(t_, (0, 1, 0)))
            o.append(eti(fige(net(teint(tube(np.stack([c + u_ * 3.5 * math.cos(x) + np.array((0, 1, 0)) * 2.7 * math.sin(x) for x in r_]), [.85] * 7, 3, M["peint_laiton"]), (.210, .110, .045)), 60)), nm))
        # bandes de cuir au poignet
        X, N = anneau(vb, vb.D, PO + (0, 0, 7), unit(PO - CO), 12, .5, 24)
        o.append(eti(sangle(X * m, N * m, 3.4, 1.2, "peint_cuirs", CU1 * .8, True), "BRG" if s > 0 else "BRD"))
        o.append(eti(fige(points_(X * m + N * m * .8, N * m, 6, 5.0, .7, "fil_clair", 3, .2, 5, True, .7)), "BRG" if s > 0 else "BRD"))
        for d_ in (-3.4, 0, 3.4):
            a = CH + (17, 2 + d_, -4.8)
            o.append(eti(fige(epines([a * m], [(1, .06 * d_ * s, -.25)], [7.5], 1.7, "peint_corne", CU0, (.330, .260, .170), 4, 3, .3, (0, 0, -1))), "PIG" if s > 0 else "PID"))
        # genouillere de fer
        a = (GE + (9.0, 1, 0)) * m
        o.append(eti(fige(bloc_(tuple(a), (2.0, 6.0, 7.0), 40 + s, AC0, 70, (0, -14, 0), .3, 2, "peint_fer", .06)), "JAG" if s > 0 else "JAD"))
    # ---- tete : yeux de lait, incisives, moustaches, oreilles roulees
    for s in (1, -1):
        o.append(eti(fige(net(teint(H.blob((33.0, s * 8.2, 101.8), (1.5, 1.5, 1.5), "peint_oeil", sub=1), (.420, .430, .440), .12), 0)), "TETE"))
        o.append(eti(fige(epines([(45 - 3 * i, s * (4.2 + .7 * i), 94 - i * .6) for i in range(4)], [(.35, s, .25 - .22 * i) for i in range(4)], [11, 13, 12, 9], .28, "peint_poil", (.34, .30, .26), (.60, .55, .48), 3, 6, .3, (0, 0, -1))), "TETE"))
        q = bloc_((43.6, s * 1.7, 91.0), (1.1, 1.55, 3.6), 50 + s, np.array((.480, .370, .200)), 34, (0, -10, 0), .15, 1, "peint_corne", .05)
        o.append(eti(fige(q), "TETE"))
        G = np.array([[np.array((15, s * 12, 106)) + np.array((-1.5 * t, s * 5 * t, 5.5 * t)) + np.array((0, s * .5, -.9)) * q_ * r + np.array((1, 0, 0)) * abs(q_) * 1.5 for q_ in (-1, 0, 1)] for t, r in ((0, 2.5), (.6, 3.4), (1, 1.2))])
        o.append(eti(fige(teint(feuille3(G, .9, "peint_peau"), PE * .55)), "TETE"))
    # ---- la lampe : bandeau de cuir, boitier de laiton cabosse, reflecteur
    ax = unit((-.45, 0, .89))
    X, N = anneau(v, D, (21, 0, 107.5), ax, 18, .7, 24)
    o.append(eti(sangle(X, N, 1.9, .9, "peint_cuirs", CU1, True), "TETE"))
    c, d = np.array((31.5, 0, 113.5)), unit((.93, 0, -.10))
    R_ = [(-4.5, 3.4), (-4.0, 4.6), (.6, 4.9), (1.0, 6.2), (3.0, 6.8), (3.4, 6.2), (1.4, 4.6)]
    u, w = np.array((0, 1.0, 0)), np.cross(d, (0, 1.0, 0))
    a = np.arange(9) / 9 * TAU
    Vv = np.array([c + d * h + (u * np.cos(x) + w * np.sin(x)) * r for h, r in R_ for x in a] + [c - d * 4.5])
    F = [(k * 9 + i, k * 9 + (i + 1) % 9, k * 9 + 9 + (i + 1) % 9, k * 9 + 9 + i) for k in range(len(R_) - 1) for i in range(9)] + [((i + 1) % 9, i, len(Vv) - 1) for i in range(9)]
    q = mesh("lampe", Vv, F, M["peint_laiton"])
    q.data.update()
    o.append(eti(fige(net(teint(B2.bpy_normales(q) or q if hasattr(B2, "bpy_normales") else q, lambda P, N: mel((.260, .140, .050), (.090, .050, .028), sstep(-.1, .2, fbm(P / 3, 3, 4)))), 40)), "TETE"))
    b = H.blob(tuple(c + d * 1.6), (1.6, 4.5, 4.5), "peint_verre", sub=2)
    o.append(eti(fige(net(teint(b, lambda P, N: mel((1.0, .52, .13), (1.0, .85, .50), sstep(3.6, 1.0, np.linalg.norm(P - c - d * 1.6, axis=1))), 1.0), 0)), "TETE"))
    o.append(eti(fige(net(teint(tube(np.array([c - (0, 0, -4.4), c + (-2, 0, 9.0)]), [1.6, 1.1], 5, M["peint_laiton"]), (.200, .110, .045)), 50)), "TETE"))
    for s in (1, -1):
        o.append(eti(fige(net(tube(np.array([c + d * 2 + (0, s * 4.3, -4), c + d * 5.2 + (0, s * 1.2, 0), c + d * 2 + (0, s * 2.0, 5.4)]), [.5, .5, .5], 3, M["fil_noir"]), 60)), "TETE"))
    # ---- tablier de cuir recousu, ceinture, bouts de chandelle
    ys = np.linspace(-1, 1, 9)
    G = np.zeros((7, 9, 3))
    for i, z in enumerate((82, 72, 62, 52, 43, 34, 25)):
        for j_, y in enumerate(ys):
            la = np.interp(z, (25, 43, 62, 82), (21, 23, 21, 13))
            p = np.array((60.0, y * la, z))
            q = v.onto(D, [tuple(p * (0, 1, 1) + (0, 0, 0))], (1, 0, 0), 1.6, 60)[0]
            x = q[0] if 42 <= z else G[4, j_, 0] + (43 - z) * .10 - abs(y) * (43 - z) * .12
            G[i, j_] = (min(x, 40), y * la, z + (g.uniform(-3, 3) if i == 6 else 0))
    G[1:-1, :, 0] = np.maximum(G[1:-1, :, 0], (G[:-2, :, 0] + G[2:, :, 0]) / 2 - .3)
    q = feuille3(G, 1.3, "peint_cuirs")
    kk = np.tile(np.repeat(np.linspace(0, 1, 7), 9), 2)
    o.append(eti(fige(teint(q, lambda P, N: mel(mel(CU1, CU0, sstep(-.1, .25, fbm(P / 9, 3, 4))), (.030, .022, .020), sstep(.65, 1, kk) * .7))), "TAPIS"))
    set_col(q, "tt", kk.astype(np.float32))
    o.append(eti(fige(poignees([G[2, 2] + (1.0, 0, -4 * i) for i in range(4)] + [G[1, 5] + (.8, 3 * i, -2 * i) for i in range(3)], [(0, 1, .2)] * 4 + [(0, .3, 1)] * 3, [(1, 0, .1)] * 7, [4.2] * 7, .65, "fil_clair", .8, 3)), ""))
    X, N = anneau(v, D, (0, 0, 47), (0, 0, 1), 22, 2.4, 60)
    o.append(eti(sangle(X, N, 2.8, 1.4, "peint_cuirs", CU0 * 1.3, True), ""))
    for an, l in ((-.95, 8), (-1.25, 5.5), (.85, 7), (1.15, 9.5), (-1.55, 7)):      # chandelles pendues par la meche
        i = int(np.argmin(np.abs(np.arctan2(N[:, 1], N[:, 0]) - an)))
        a = X[i] + N[i] * 2.4 + (0, 0, -2.5)
        o.append(eti(fige(tuyaux([(np.array([a, a - (0, 0, l * .5), a - (0, 0, l)]) + N[i] * np.array([[0], [.5], [.8]]), [1.5, 1.7, 1.6], (.520, .440, .290), (.420, .330, .200))], "peint_corne", 5, 50)), ""))
    # ---- la hotte et son minerai
    Hc = betes3_rig.TPD["HO"]
    t0 = np.array((-27.0, 0, 72.0))
    ti = matrice((0, -9, 0), (0, 0, 0))
    B = []
    niv = [(-22, 11.5, 13.5), (-11, 12.5, 15.0), (0, 13.5, 16.5), (11, 14.5, 18.0), (20, 15.0, 19.0)]
    co_ = lambda x, y, r=.75: (np.sign(np.cos(x)) * abs(np.cos(x)) ** r, np.sign(np.sin(x)) * abs(np.sin(x)) ** r)
    for i in range(11):                                         # montants
        x = i / 11 * TAU
        X = np.array([(co_(x, 0)[0] * a_, co_(x, 0)[1] * b_, z) for z, a_, b_ in niv])
        B.append((ti(X) + t0, [.95] * 5, (.110, .070, .036), (.260, .180, .095)))
    for z, a_, b_ in niv + [(-16.5, 12, 14.2), (-5.5, 13, 15.8), (5.5, 14, 17.2)]:
        x = np.linspace(0, TAU, 15)
        X = np.stack([co_(x, 0)[0] * a_ * 1.03, co_(x, 0)[1] * b_ * 1.03, z + .8 * np.sin(x * 5.5)], 1)
        X[-1] = X[0]
        B.append((ti(X) + t0, [1.15 if z < 19 else 1.7] * 15, (.130, .085, .045), (.240, .160, .085)))
    o.append(eti(fige(tuyaux(B, "peint_bois", 3, 80)), "SELLE"))
    vh = fonds([(ell3((0, 0, 0), (12.6, 14.6, 22)), 0)], 1.6, 3)
    q = vh.mesh(vh.D, M["peint_cuirs"], 160, 1)
    setV(q, ti(getV(q)) + t0)
    o.append(eti(fige(net(teint(q, CU0 * .6), 40)), "SELLE"))
    for i, (x, y, z, r, k) in enumerate(((-3, 5, 21, 7.5, 0), (4, -7, 22, 7.0, 1), (-7, -5, 23, 6.0, 0), (5, 8, 23, 5.4, 1), (0, 0, 27, 6.4, 0), (-6, 11, 22, 4.6, 0), (3, -13, 21, 4.4, 0))):
        col = np.array((.115, .110, .115)) * (1 + .1 * i)
        ve = lambda P, N, C, i=i: mel(C, (.36, .19, .045), sstep(.05, .16, fbm(P / 4 + i, 3, 21)) * .9)
        o.append(eti(fige(bloc_(tuple(ti(np.array((x, y, z))) + t0), (r, r * .85, r * .75), 70 + i, col, 70, (i * 41, i * 23, i * 67), .15, 2, "peint_pierre", .05, ve)), "SELLE"))
    for s in (1, -1):                                           # bretelles
        P = [v.onto(D, [p], d_, 1.3, 60)[0] for p, d_ in (((-12, s * 15, 60), (-1, 0, 0)), ((-13, s * 17, 140), (0, 0, 1)), ((0, s * 18, 140), (0, 0, 1)), ((60, s * 17, 84), (1, 0, 0)), ((60, s * 15, 74), (1, 0, 0)))]
        X = colle(v, D, spline(P, 13), 1.2)
        o.append(eti(sangle(X[0], X[1], 2.2, 1.1, "peint_cuirs", CU1 * .7), ""))
    finir(o, "SM_C_Taupard", 12000, 1024, pied=(0, 40, .5), az=-34, el=16, vues=(("jeu", -38, 40), ("face", -18, 6), ("cote", -90, 4), ("dos", 142, 28), ("tete", -30, 20, .42, (32, 0, 102)), ("dessus", -90, 56)))


# ================================================================== 12. Ravaudeur
AUBE = np.array((1.0, .46, .19))
PAYS = np.array([(.640, .690, .770), (.085, .130, .036), (.290, .098, .056), (.420, .340, .225), (.036, .120, .124), (.058, .050, .108)])      # neige, vigne, brique, voile, ecaille, nuit


def manteau_mat(nom="peint_manteau"):
    """Six pays cousus.  champ2 : distance aux quatre premiers ; champ : aux deux autres, puis place (u, v) en cm pour les motifs ; tint : salissure, lueur d'aube dans l'alpha."""
    mk(nom, (.90, .90, .90), .84, lo=.50, hi=1.25, edge=1.3, bump=.6, bump_scale=.45, streak=(1, 1, .5), ao=22, genre="tissu")
    k, p = CP._noeuds(nom)

    def lit(a):
        at = k.n("Attribute", attribute_name=a)
        sp = k.n("SeparateColor")
        k.l(at.outputs["Color"], sp.inputs[0])
        return [*sp.outputs, at.outputs["Alpha"]]
    a2, a1 = lit("champ2"), lit("champ")
    d, (u, v) = a2 + a1[:2], a1[2:]
    m = d[0]
    for q in d[1:]:
        m = k.math("MINIMUM", m, q)
    ve = k.n("CombineXYZ")
    k.l(u, ve.inputs[0])
    k.l(v, ve.inputs[1])
    w = [k.ramp(k.math("SUBTRACT", q, m), .22, .0, smooth=False) for q in d]
    # motifs
    tb = k.n("TexBrick")
    k.l(ve.outputs[0], tb.inputs["Vector"])
    for a, x in (("Scale", 1.0), ("Brick Width", 23.0), ("Row Height", 10.0), ("Mortar Size", 1.0), ("Mortar Smooth", .25), ("Color1", (.40, .128, .066, 1)), ("Color2", (.200, .060, .040, 1)), ("Mortar", (.330, .285, .235, 1))):
        tb.inputs[a].default_value = x
    mp = k.n("Mapping")
    k.l(ve.outputs[0], mp.inputs[0])
    mp.inputs["Scale"].default_value = (1 / 13, 1 / 10, 1)
    vo = k.n("TexVoronoi", feature="DISTANCE_TO_EDGE")
    k.l(mp.outputs[0], vo.inputs["Vector"])
    vo.inputs["Scale"].default_value = 1.0
    ec = k.ramp(vo.outputs["Distance"], .02, .22)
    ra = k.ramp(k.math("SINE", k.math("MULTIPLY", u, .16)), .25, .40)      # raies de la voile
    no = lambda s, a, b, sd: k.ramp(k.noise(s, 4, seed=sd), a, b)
    motif = [k.mix(no(.06, .42, .62, 3), (.400, .500, .660), (.800, .830, .880)), k.mix(no(.10, .40, .60, 5), (.046, .078, .022), (.150, .195, .055)), tb.outputs["Color"],
             k.mix(ra, (.450, .365, .245), (.300, .075, .050)), k.mix(ec, (.008, .030, .034), k.mix(no(.05, .40, .60, 7), (.030, .130, .125), (.090, .240, .190))), k.mix(no(.05, .42, .62, 9), (.040, .034, .080), (.095, .078, .165))]
    c, tot = (0.0, 0.0, 0.0), None
    for x, q, mo in zip(d, w, motif):
        c = k.mix(q, c, mo)
        s = k.ramp(k.math("SUBTRACT", x, m), 5.0, .9)
        tot = s if tot is None else k.math("ADD", tot, s)
    cout = k.math("SUBTRACT", tot, 1.0, clamp=True)
    c = k.mix(1.0, p["C"], c, "MULTIPLY")
    c = k.mix(k.math("MULTIPLY", cout, .88), c, k.mix(1.0, c, (.16, .11, .14), "MULTIPLY"))
    ti = k.n("Attribute", attribute_name="tint")
    c = k.mix(1.0, c, ti.outputs["Color"], "MULTIPLY")
    p["C"] = k.mix(ti.outputs["Alpha"], c, tuple(float(x) for x in AUBE))
    ca = k.n("CombineColor")
    for s, q in zip(ca.inputs, (0.0, ti.outputs["Alpha"], 0.0)):
        k.val(s, q)
    p["A"] = ca.outputs[0]
    b = next(x for x in k.t.nodes if x.type == "BUMP")
    h = k.math("MULTIPLY", b.inputs["Height"].links[0].from_socket, .6)
    h = k.math("SUBTRACT", h, k.math("MULTIPLY", k.math("MULTIPLY", tb.outputs["Fac"], w[2]), .9))
    h = k.math("ADD", h, k.math("MULTIPLY", k.math("MULTIPLY", ec, w[4]), .7))
    k.l(k.math("SUBTRACT", h, k.math("MULTIPLY", cout, .8)), b.inputs["Height"])


class Pays(Rapiecage):
    """Le manteau : six pays, chacun plutot a sa hauteur (neige en haut, ecailles en bas)."""

    def __init__(s, P, n, seed=4, onde=9.0):
        Rapiecage.__init__(s, P, n, PAYS, seed, onde)
        z, x, y = s.S[:, 2], s.S[:, 0], s.S[:, 1]
        zone = np.stack([z > 300, (z > 90) & (z < 270) & (y > -30), (z > 150) & (y < 25), (z > 60) & (z < 300), z < 130, np.ones(n, bool)], 1)
        D = np.linalg.norm(s.S[:, None] - s.S[None], axis=2)
        s.c = np.full(n, -1)
        use = np.zeros(6)
        for i in np.argsort(-z):
            pen = np.array([sum(1 / (D[i, j_] + 1) ** 2 for j_ in range(n) if s.c[j_] == q) for q in range(6)]) + use * 4e-5 + np.where(zone[i], 0, 6e-4) + np.array([0, 0, 0, 0, 0, 1.4e-4])
            s.c[i] = int(np.argmin(pen))
            use[s.c[i]] += 1

    def dist(s, P):
        Q = P + s.onde * np.stack([fbm(P / 40 + 3 * i, 2, 5 + i) for i in range(3)], 1)
        d = np.linalg.norm(Q[:, None] - s.S[None], axis=2)
        return np.stack([d[:, s.c == q].min(1) if (s.c == q).any() else np.full(len(P), 999.) for q in range(6)], 1), d

    def pose(s, o, bosse, f, uv):
        P, N = getV(o).astype(float), getN(o).astype(float)
        e = np.sort(s.dist(P)[0], 1)
        setV(o, P + N * (bosse * (sstep(0, 11, e[:, 1] - e[:, 0]) - .75))[:, None])
        d, _ = s.dist(P)
        t, a = f(P, N)
        a = np.clip(np.broadcast_to(a, (len(P),)), 0, 1)
        set_col(o, "champ2", d[:, :4].astype(np.float32))
        if CP.CUIT[0]:
            set_col(o, "champ", np.concatenate([d[:, 4:], uv(P)], 1).astype(np.float32))
        set_col(o, "tint", np.concatenate([np.clip(t, 0, 2), a[:, None]], 1).astype(np.float32))
        set_col(o, "peint", np.concatenate([mel(PAYS[d.argmin(1)] * t, AUBE, a), a[:, None]], 1).astype(np.float32))
        return o


def pave(P, N, U, d, C, mat, seed=1, jeu=.12):
    """Briques, tuiles : paves de travers (dix triangles, sans dessous).  U : sens de la longueur ; d (n, 3) demi-tailles."""
    g = np.random.default_rng(seed)
    P, N = np.asarray(P, float), unit(np.asarray(N, float))
    U = unit(np.asarray(U, float) - N * (np.asarray(U, float) * N).sum(1)[:, None])
    W_ = np.cross(N, U)
    n = len(P)
    K = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-.94, -.9, 1), (.94, -.9, 1), (.94, .9, 1), (-.94, .9, 1)], float)
    X = K[None] * np.asarray(d, float)[:, None] * (1 + g.normal(0, jeu, (n, 8, 3)))
    V = P[:, None] + U[:, None] * X[..., :1] + W_[:, None] * X[..., 1:2] + N[:, None] * X[..., 2:]
    F = [tuple(i * 8 + q for q in f) for i in range(n) for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    q = mesh("pave", V.reshape(-1, 3), F, M[mat])
    return fige(net(teint(q, np.repeat(np.asarray(C, float), 8, 0) * np.tile([.6] * 4 + [1.1] * 4, n)[:, None]), 20))


def ravaudeur():
    """Le dernier : un geant voute sous un manteau fait de tous les pays, quatre bras, une aiguille de cinq metres, l'aube lacee dans la poitrine."""
    reset()
    commun()
    PS.GR["degats"] = .6
    manteau_mat()
    peinte("peint_voile", .90, lueur_=True, edge=.9, ao=16, bump=.8, bump_scale=.6, streak=(1, 1, .25), lo=.5, hi=1.2, genre="tissu")
    peinte("peint_peau", .62, edge=1.0, ao=12, bump=.9, bump_scale=.6, lo=.5, hi=1.25, genre=None)
    peinte("peint_loque", .92, edge=1.0, ao=10, bump=.8, bump_scale=.7, streak=(1, 1, .4), lo=.5, hi=1.25, genre="tissu")
    peinte("peint_fer", .42, .75, edge=1.8, ao=8, bump=.6, bump_scale=.7, lo=.4, hi=1.5, genre="cuir")
    peinte("peint_brique", .86, edge=1.3, ao=8, bump=.9, bump_scale=.7, lo=.5, hi=1.25, genre="pierre")
    peinte("peint_neige", .62, edge=.6, ao=12, bump=.6, bump_scale=.6, lo=.75, hi=1.1, genre=None)
    peinte("peint_feuille", .72, edge=.8, ao=8, bump=.4, lo=.5, hi=1.25, genre=None)
    peinte("peint_ecaille", .34, .25, edge=1.6, ao=7, bump=.5, lo=.45, hi=1.4, genre=None)
    lueur("aube", (1.0, .50, .20), 1.0, lo=.75, hi=1.35)
    mk("fil_or", (.480, .270, .070), .42, .7, lo=.55, hi=1.6, edge=1.2, ao=5, genre=None, cool=0)
    mk("fil_clair", (.360, .280, .170), .85, lo=.50, hi=1.5, edge=.9, ao=5, genre=None, cool=0)
    mk("fil_noir", (.040, .030, .036), .85, lo=.6, hi=1.9, edge=1.0, ao=4, genre=None)
    o = []
    g = np.random.default_rng(121)
    K_ = {k: np.array(q, float) for k, q in betes3_rig.RAV.items()}
    EP, CO, PO, ep, co, po, HA, GE, CH, AI0, AI1, GR = (K_[k] for k in ("EP", "CO", "PO", "ep", "co", "po", "HA", "GE", "CH", "AI0", "AI1", "GR"))
    m1 = np.array((1, -1, 1.0))
    ACI, ACS = np.array((.420, .410, .430)), np.array((.120, .115, .135))
    PA0, PA1 = np.array((.110, .082, .074)), np.array((.290, .225, .185))
    CHAUD = np.array((20.0, 0, 296))
    # ================= le manteau
    L = [(ell3((-14, 0, 300), (46, 58, 56)), 0), (ell3((-34, 0, 338), (44, 62, 33)), 14), (miy(ell3((-5, 52, 329), (30, 27, 24))), 12), (limb3([(-2, 0, 250), (-4, 0, 196), (-8, 0, 110), (-16, 0, 26)], [43, 47, 63, 80]), 16),
         (limb3([(-62, 4, 48), (-114, 10, 16), (-172, 24, 4)], [44, 34, 15]), 18), ("-", limb3([(4, 0, 186), (4, 0, 110), (0, 0, -30)], [27, 45, 70]), 6), ("-", limb3([(74, 0, 206), (82, 2, 112), (92, 4, 0)], [15, 34, 50]), 8), ("-", ell3((44, 0, 297), (38, 21, 35)), 5)]
    v = fonds(L, 3.1, 4)
    X, Y, Z = np.broadcast_arrays(v.X, v.Y, v.Z)
    th = np.arctan2(Y, X + 8)
    D = v.D + 6.0 * np.sin(th * 13 + 1.5 * np.sin(Z / 46) + 1.2 * np.sin(th * 3)) * sstep(275, 130, Z)      # plis
    z0 = 256 + 13 * np.sin(4 * th + 1) + 8 * np.sin(9 * th + .5)
    D = D - 5.5 * sstep(-2.5, 2.5, Z - z0)                       # le mantelet deborde sur la robe
    D = np.maximum(D, np.where(X > -70, 13 + 9 * np.sin(5 * th + 1) + 8 * np.sin(11 * th), -30) * sstep(-90, -50, X) - Z)
    D = np.maximum(ronge(D, v, 2.2, 20, 3, 2.0), .3 - Z)
    corps = v.mesh(D, M["peint_manteau"], 7700, 1)
    fige(tailler(corps, 8.0, .30, 28, 3))
    vm = fonds([(limb3([EP + (0, -8, 0), EP * .5 + CO * .5 + (-2, 2, 0), CO, CO * .52 + PO * .48], [31, 27, 27, 33]), 0), ("-", limb3([CO * .9 + PO * .1, CO * .4 + PO * .6], [17, 31]), 4)], 2.3, 4)
    ax = unit(PO - CO)
    e1 = unit(np.cross(ax, (0, 1, 0)))
    e2 = np.cross(ax, e1)

    def bague(P):
        """Place le long et autour de la manche gauche."""
        l1 = np.linalg.norm(CO - EP)
        a = np.clip((P - EP) @ unit(CO - EP), 0, l1)
        b = np.clip((P - CO) @ ax, 0, None)
        q = P - CO
        return np.stack([np.arctan2(q @ e2, q @ e1) * 30, -np.where(b > 0, l1 + b, a)], 1)
    Xm = np.stack(np.broadcast_arrays(vm.X, vm.Y, vm.Z), -1).reshape(-1, 3).astype(float)
    uvm = bague(Xm)
    Dm = vm.D + (2.6 * np.sin(uvm[:, 1] / 5.2 + 1.5 * np.sin(uvm[:, 0] / 22)) + 2.4 * np.sin(uvm[:, 0] / 5.5) * sstep(-95, -125, uvm[:, 1])).reshape(vm.D.shape)
    manches = []
    for s in (1, -1):
        q = vm.mesh(ronge(Dm, vm, 1.8, 16, 7 + s, 1.6), M["peint_manteau"], 1650, 1)
        if s < 0:
            setV(q, getV(q) * m1)
            q.data.flip_normals()
        manches.append(fige(tailler(q, 7.0, .30, 28, 5 + s)))
    pat = Pays(np.concatenate([getV(q) for q in [corps] + manches]).astype(float), 74, 5)

    def sale(P, N):
        t = np.ones((len(P), 3)) * (1.02 + .45 * fbm(P / 30, 3, 9))[:, None]
        t = t * mel(np.ones(3), (.44, .35, .29), sstep(95, 12, P[:, 2]) * .85 + sstep(.05, .28, fbm(P / 22 + 4, 3, 7)) * .65)
        r = np.linalg.norm((P - CHAUD - (22, 0, 0)) / (1.0, 1.0, 1.25), axis=1)
        return t, .75 * np.exp(-((r - 16).clip(0) / 13) ** 2)
    th_ = lambda P: np.arctan2(P[:, 1], -(P[:, 0] + 8))
    pat.pose(corps, 2.2, sale, lambda P: np.stack([th_(P) * 66, P[:, 2] - np.hypot(P[:, 0] + 8, P[:, 1])], 1))
    pat.pose(manches[0], 2.0, sale, bague)
    pat.pose(manches[1], 2.0, sale, lambda P: bague(P * m1))
    noms = ["", "BRG", "BRD"]
    for q, nm, n in zip([corps] + manches, noms, (140, 26, 26)):
        o.append(eti(q, nm))
        o.append(eti(pat.points(q, 15, 7.4, 1.6, "fil_or", 2, None, 40000 if not nm else 14000, n), nm))
    pays = lambda P: pat.dist(P)[0]

    def dans_(q, *lim):
        """Masque : au coeur des pieces d'un pays."""
        def f(P):
            d = pays(P)
            e = np.sort(d, 1)
            return (d.argmin(1) == q) * (e[:, 1] - e[:, 0] > (lim[0] if lim else 6)) * 1.0
        return f
    bas = np.array((0, 0, -1.0))
    for q, nm in zip([corps] + manches, noms):
        gros = not nm
        f = lambda n: n if gros else max(3, n // 4)
        try:                                                    # briques descellees
            P, N = surface(q, 6000, 3, dans_(2, 7))
            k = espace(P, 15)[:f(46)]
            U = np.cross(N[k], bas) + g.normal(0, .06, (len(k), 3))
            C = mel((.36, .120, .062), (.170, .056, .040), g.random(len(k)))
            o.append(eti(pave(P[k] + N[k] * .6, N[k] + g.normal(0, .10, (len(k), 3)), U, np.stack([g.uniform(8, 11, len(k)), g.uniform(3.6, 4.6, len(k)), g.uniform(2.0, 4.2, len(k))], 1), C, "peint_brique", 4), nm))
        except ValueError:
            pass
        try:                                                    # ecailles
            o.append(eti(toison(q, 11.5, lambda P, N: np.stack([-.25 + 0 * P[:, 0], 0 * P[:, 0], -1.0 + 0 * P[:, 0]], 1), lambda P: 17 + 0 * P[:, 0], lambda P: 6.6 + 0 * P[:, 0], dans_(4, 5), 6, lambda P, N: mel((.020, .085, .088), (.100, .260, .200), g.random(len(P))), "peint_ecaille", .5, 1.6, .16, .10, f(120), .50, 1.1, 9000), nm))
        except ValueError:
            pass
        try:                                                    # vigne
            P, N = surface(q, 6000, 5, lambda P: dans_(1, 3)(P) * (P[:, 2] > 34))
            k = espace(P, 8.5)[:f(82)]
            d = unit(np.cross(N[k], g.normal(0, 1, (len(k), 3))) + bas * .6 + N[k] * .55)
            o.append(eti(fige(brins(P[k], d, g.uniform(11, 18, len(k)), g.uniform(4.2, 6.4, len(k)), (.050, .085, .020), (.200, .220, .055), "peint_feuille", .55, 3, 6, .30, (.35, 1.0, .06), .4)), nm))
            k2 = espace(P, 30)[:f(6)]
            if gros:
                Q = np.concatenate([P[i] + N[i] * 4 + np.array([(dx, dy, -z) for z, r in ((0, 4.5), (4.5, 4.0), (9, 2.4), (12.5, .5)) for dx, dy in [(r * math.cos(a), r * math.sin(a)) for a in (0, 2.1, 4.2)][: 3 if r > 1 else 1]]) for i in k2])
                o.append(fige(galets(Q, unit(g.normal(0, .3, Q.shape) + (.5, 0, .3)), [3.1] * len(Q), mel((.075, .018, .080), (.200, .050, .120), g.random(len(Q))), "peint_ecaille", 5, .95, .05, 5)))
                for i, (p, dd) in enumerate((((-60, 40, 250), (-.2, .5, -1)), ((-40, 66, 200), (.3, .1, -1)), ((-80, 10, 180), (0, .6, -1)))):
                    Xv, Nv = coule(None, D, v, p, dd, 13, 8, 1.2)
                    o.append(fige(tuyaux([(Xv, np.linspace(2.4, .8, 13), (.085, .052, .026), (.150, .105, .048))], "peint_loque", 5, 60)))
        except ValueError:
            pass
        try:                                                    # neige : paquets et glacons
            P, N = surface(q, 6000, 7, lambda P: dans_(0, 5)(P))
            k = espace(P, 15)
            k = k[N[k][:, 2] > .30][:f(30)]
            if len(k):
                o.append(eti(fige(galets(P[k] - N[k] * 2, unit(N[k] + (0, 0, .8)), g.uniform(8, 13, len(k)), mel((.560, .640, .780), (.800, .830, .880), g.random(len(k))), "peint_neige", 7, .42, .0, 7)), nm))
            k = espace(P, 8)
            k = k[(N[k][:, 2] < .25) & (P[k][:, 2] > 60)][:f(34)]
            if len(k):
                o.append(eti(fige(epines(P[k] - N[k] * 1.0, N[k] * .25 + bas, g.uniform(9, 26, len(k)), 1.9, "peint_ecaille", (.420, .540, .680), (.700, .800, .900), 4, 8, .02)), nm))
        except ValueError:
            pass
        try:                                                    # nuit : reprises au gros fil clair
            P, N = surface(q, 6000, 11, dans_(5, 8))
            k = espace(P, 9)[:f(44)]
            i_ = np.floor(P[k] / 30).sum(1).astype(int) % 2
            U = np.where(i_[:, None] == 0, (.3, .2, 1.0), (-.6, .7, .3))
            o.append(eti(fige(poignees(P[k] + N[k] * .3, U, N[k], g.uniform(3.6, 5.4, len(k)), .75, "fil_clair", 1.0, 3)), nm))
        except ValueError:
            pass
        try:                                                    # voile : oeillets de laiton
            P, N = surface(q, 6000, 9, dans_(3, 5))
            e = np.sort(pays(P), 1)
            k = np.where(e[:, 1] - e[:, 0] < 11)[0]
            k = k[espace(P[k], 17)][:f(18)]
            o.append(eti(fige(galets(P[k], N[k], [2.6] * len(k), np.tile((.300, .165, .050), (len(k), 1)), "peint_fer", 5, .30, -.6, 7)), nm))
        except ValueError:
            pass
    # ourlets dechires : lanieres au bas du manteau et du mantelet
    a = np.linspace(-2.6, 2.6, 23) + g.normal(0, .05, 23)
    P = np.array([v.onto(D, [(-8 + 200 * math.cos(x), 200 * math.sin(x), z_)], (math.cos(x), math.sin(x), 0), .5, 260)[0] for x, z_ in zip(a, g.uniform(26, 36, 23))])
    d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    kk = (P[:, 0] > -95) & (np.hypot(P[:, 0] + 8, P[:, 1]) < 135)
    o += loques(P[kk], d[kk], g.uniform(16, 27, kk.sum()), g.uniform(5, 8, kk.sum()), "peint_loque", PAYS[g.integers(1, 6, kk.sum())] * .55, 9, 4, ep=.8)
    # ================= l'aube
    o.append(eti(fige(net(H.blob(tuple(CHAUD), (19, 19, 27), "aube", sub=2), 0)), "CAGE"))
    B, N_ = [], 7
    bord = lambda s, z: v.onto(D, [(120, s * (24 - .10 * abs(z - 297)), z)], (1, 0, 0), 1.6, 140)[0]
    zs = np.linspace(268, 326, N_)
    for i in range(N_ - 1):
        for s in (1, -1):
            a_, b_ = bord(s, zs[i]), bord(-s, zs[i + 1])
            B.append((spline([a_ - (3, 0, 0), a_ + (1.2, -s * 2, 0), (a_ + b_) / 2 + (3 + 1.4 * s, 0, 0), b_ + (1.2, s * 2, 0), b_ - (3, 0, 0)], 7), [1.5] * 7, (.500, .300, .080), (.640, .400, .120)))
    o.append(fige(tuyaux(B, "peint_fer", 4, 60)))
    for s in (1, -1):                                           # oeillets du lacage
        o.append(fige(galets([bord(s, z) for z in zs], [(1, s * .3, 0)] * N_, [3.6] * N_, np.tile((.330, .185, .055), (N_, 1)), "peint_fer", 5, .35, -.5, 7)))
        o.append(eti(fige(tuyaux([(np.stack([20 + 24 * np.cos(x_), s * 22 * np.sin(x_), z + 0 * x_], 1), [1.0, 1.9, 1.9, 1.7, 1.0], PA1 * .7, PA1 * 1.4) for z in (277, 291, 305, 318) for x_ in [np.linspace(1.9, .45, 5)]], "peint_peau", 5, 45)), "CAGE"))
    # ================= bras, mains
    vb = fonds([(limb3([EP * .3 + CO * .7, CO, CO * .5 + PO * .5 + (-3, 2, 0), PO], [12.5, 12.0, 13.0, 8.0]), 0)], 1.8, 3)
    robe = lambda P, N: mel(mel(PA0, PA1, sstep(-.15, .25, fbm(P / 9, 3, 3))), (.075, .050, .060), sstep(.05, .3, fbm(P / 7 + 3, 3, 8)) * .7)
    for s, nm, nh in ((1, "BRG", "AVG"), (-1, "BRD", "AVD")):
        m = np.array((1, s, 1.0))
        q = vb.mesh(ronge(vb.D, vb, 1.0, 9, 5 + s, 1.0), M["peint_peau"], 420, 1)
        if s < 0:
            setV(q, getV(q) * m1)
            q.data.flip_normals()
        o.append(eti(fige(teint(tailler(q, 4, .33, 28, 3), robe)), nm))
        t = np.linspace(.30, .92, 9)
        Xb = np.array([vb.onto(vb.D, [CO + (PO - CO) * x + e1 * 40], e1, .2, 60)[0] for x in t])
        o.append(eti(fige(poignees(Xb * m, np.tile(e2, (9, 1)) * m, np.tile(e1, (9, 1)) * m, [5.2] * 9, 1.0, "fil_noir", 1.0, 4)), nm))
        for x, w_ in ((.80, 3.6), (.91, 3.0)):                  # bracelets de fil
            Xa, Na = anneau(vb, vb.D, CO + (PO - CO) * x, ax, 12, .8, 40)
            o.append(eti(sangle(Xa * m, Na * m, w_, 1.6, "fil_or", None, True), nm))
    # main gauche : ouverte, des a coudre au bout des doigts
    def doigts_(L_, nm):
        for X_, r_ in L_:
            X_ = np.asarray(X_, float)
            n = len(X_)
            r = np.interp(np.linspace(0, 1, n), [0, .5, 1], [r_, r_ * .92, r_ * .72])
            r[n // 2] *= 1.15
            o.append(eti(fige(net(teint(tube(X_, r, 6, M["peint_peau"]), robe), 40)), nm))
            d_ = unit(X_[-1] - X_[-2])
            o.append(eti(fige(tuyaux([(np.array([X_[-1] - d_ * 8.5, X_[-1] - d_ * 7.6, X_[-1] - d_ * 1, X_[-1] + d_ * 3.0, X_[-1] + d_ * 4.2]), [r_ * 1.10, r_ * 1.02, r_ * .92, r_ * .66, .3], (.340, .200, .070), (.460, .420, .330))], "peint_fer", 7, 45)), nm))
    u0 = unit(np.array((.42, .06, -1.0)))
    vh = fonds([(limb3([PO + (0, 0, 3), PO + u0 * 10, PO + u0 * 22], [8.4, 10.5, 10.5]), 0), (miy(ell3((PO[0] + 5, PO[1] - 8, PO[2] - 12), (6, 5, 8))), 3)], 1.2, 3)
    q = vh.mesh(ronge(vh.D, vh, .8, 7, 3, .8), M["peint_peau"], 640, 1)
    P = getV(q)
    if P[:, 1].min() < 0:                                       # miy a fait deux mains : on garde la gauche
        import bmesh
        b = bmesh.new()
        b.from_mesh(q.data)
        bmesh.ops.delete(b, geom=[x for x in b.verts if x.co.y < 0], context="VERTS")
        b.to_mesh(q.data)
        b.free()
    o.append(eti(fige(teint(tailler(q, 3.4, .33, 28, 3), robe)), "AVG"))
    base = PO + u0 * 26
    doigts_([(spline([base + (2 - abs(i) * 1.0, i * 5.6, 0), base + (8, i * 8.0, -14), base + (13, i * 9.2, -28), base + (8, i * 9.4, -44 + 3 * abs(i))], 6), 3.7) for i in (-1.5, -.5, .5, 1.5)] + [(spline([PO + (6, -10, -14), PO + (17, -19, -24), PO + (24, -21, -38)], 5), 4.0)], "AVG")
    # main droite : fermee sur l'aiguille
    U = unit(AI1 - AI0)
    PD = PO * m1
    f1 = unit(PD - GR - U * ((PD - GR) @ U))                    # de l'aiguille vers le poignet
    f2 = np.cross(U, f1)
    vd = fonds([(limb3([PD, PD * .45 + GR * .55 + f1 * 5], [8.6, 10.5]), 0), (limb3([GR + f1 * 11 - U * 12, GR + f1 * 11 + U * 12], [7.5, 7.5]), 3)], 1.2, 3)
    o.append(eti(fige(teint(tailler(vd.mesh(ronge(vd.D, vd, .8, 7, 4, .8), M["peint_peau"], 420, 1), 3.4, .33, 28, 3), robe)), "AVD"))
    arc = lambda h, a0, a1, R: np.array([GR + U * (h + dh) + (f1 * math.cos(x) + f2 * math.sin(x)) * R for x, dh in zip(np.linspace(a0, a1, 7), np.linspace(0, -3, 7))])
    doigts_([(arc(h, .55, 4.4 + .15 * i, 8.7), 3.7) for i, h in enumerate((-12.5, -4.4, 3.8, 11.8))] + [(arc(20, -.4, -3.4, 8.9), 4.0)], "AVD")
    # ================= l'aiguille
    fer = lambda P, N: mel(mel(ACS, ACI, sstep(-.2, .25, fbm(P / 16, 3, 5)) * .8 + .1), (.110, .230, .190), sstep(.10, .3, fbm(P / 11 + 7, 3, 9)) * .6)
    pt = lambda x: AI0 + U * x
    q = tube(np.array([pt(x) for x in (0, 26, 80, 190, 300, 400, 418)]), [.15, 2.0, 3.5, 4.3, 4.5, 4.7, 4.9], 8, M["peint_fer"])
    o.append(eti(fige(net(teint(q, lambda P, N: mel(fer(P, N), ACI * 1.6, sstep(70, 5, (P - AI0) @ U))), 45)), "LANT"))
    W1 = f2
    for s in (1, -1):
        X_ = np.array([pt(414), pt(426) + W1 * s * 5.0, pt(446) + W1 * s * 7.0, pt(468) + W1 * s * 6.4, pt(484) + W1 * s * 3.6, pt(493)])
        o.append(eti(fige(net(teint(tube(X_, [4.0, 3.2, 3.0, 3.0, 3.2, 3.0], 6, M["peint_fer"]), fer), 45)), "LANT"))
    o.append(eti(fige(net(teint(tube(np.array([pt(486), pt(494), pt(500)]), [4.6, 3.6, .4], 6, M["peint_fer"]), fer), 45)), "LANT"))
    for h0, n, c_ in ((-46, 5, (.300, .045, .035)), (34, 7, (.480, .280, .080)), (150, 4, (.300, .045, .035))):      # fil enroule
        o.append(eti(fige(tuyaux([(np.array([GR + U * (h0 + 3.4 * i + dx) for i in range(n) for dx in (0, 1.7)]), [5.2 if j_ % 2 else 6.3 for j_ in range(2 * n)], np.array(c_) * .8, c_)], "peint_loque", 8, 40)), "LANT"))
    H_ = GR + U * 172
    for i in range(3):                                          # fanions
        a_ = H_ - U * 9 * i
        o += [eti(q, "LANT") for q in loques([a_ + f2 * 4], [f2 + f1 * (i - 1) * .7], [52 - 9 * i], [6.0], "peint_loque", PAYS[(2, 3, 4)[i]] * .8, 5 + i, 6, ep=.7)]
    # le fil qui passe dans le chas et retombe au manteau
    E_ = pt(456)
    Xf = spline([E_ + W1 * 0 + f1 * 6, E_ - f1 * 5 - U * 4, E_ + (-26, 12, -52), (-62, -46, 372), (-58, -30, 352)], 14)
    q = tuyaux([(Xf, [1.5] * 14, (.480, .280, .080), (.620, .380, .110))], "peint_fer", 5, 70)
    set_col(q, "tt", np.linspace(0, 1, 14)[((getV(q)[:, None] - Xf[None]) ** 2).sum(2).argmin(1)].astype(np.float32))
    o.append(eti(fige(q), "ECH"))
    # ================= les petits bras qui cousent
    va = fonds([(limb3([ep + (-10, -4, 4), ep, (ep + co) / 2 + (0, 2, -2), co], [11, 11, 9.5, 8.5]), 0), (limb3([co, co * .45 + po * .55], [8.5, 9.0]), 2), ("-", limb3([co * .6 + po * .4, co * .3 + po * .7], [4.4, 7.6]), 1)], 1.3, 3)
    vs = fonds([(limb3([co, po], [5.0, 3.6]), 0), (ell3(tuple(po + (5, -3, -1)), (6.4, 4.4, 5.6)), 2)], .9, 3)
    def nuit(P, N):
        c = mel(PAYS[5] * .9, PAYS[5] * 2.0, sstep(-.1, .3, fbm(P / 9, 3, 3)))
        c = mel(c, PAYS[2] * 1.1, (fbm(P / 13 + 5, 2, 6) > .10) * 1.0)            # une piece rapportee
        return mel(c, (.480, .280, .080), np.exp(-((np.linalg.norm(P * (1, 0, 1) + np.abs(P[:, 1:2]) * (0, 1, 0) - (co * .4 + po * .6), axis=1) - 7) / 2.2) ** 2) * .9)
    for s, nm, nh in ((1, "ALG", "AIG"), (-1, "ALD", "AID")):
        m = np.array((1, s, 1.0))
        for vv, mat, n, f_ in ((va, "peint_loque", 640, nuit), (vs, "peint_peau", 260, robe)):
            dv = vv.D
            if vv is va:                                        # manche froncee, plis en travers
                l_ = np.where(vv.X + .4 * vv.Y > co[0] + .4 * co[1] - 6, (vv.X - vv.Y) / 1.4, vv.Z)
                dv = dv + 1.5 * np.sin(l_ / 2.3 + 1.3 * np.sin((vv.X + vv.Y + vv.Z) / 9))
            q = vv.mesh(ronge(dv, vv, .7, 7, 5 + s, .8), M[mat], n, 1)
            if s < 0:
                setV(q, getV(q) * m1)
                q.data.flip_normals()
            o.append(eti(fige(teint(tailler(q, 3, .33, 28, 3), f_)), nm))
        for i in range(3):
            a_ = po + (9, -4, 2.5 - 3.2 * i)
            X_ = spline([a_, a_ + (7, -3.5, 1 - i), a_ + (11, -9, -1.5 - .8 * i), a_ + (9, -14, -1)], 5) * m
            o.append(eti(fige(net(teint(tube(X_, [1.9, 1.7, 1.7, 1.4, .5], 5, M["peint_peau"]), robe), 40)), nh))
        X_ = spline([po + (4, -4, 5), po + (10, -9, 7.5), po + (15, -13, 4)], 4) * m
        o.append(eti(fige(net(teint(tube(X_, [2.1, 1.9, 1.7, .5], 5, M["peint_peau"]), robe), 40)), nh))
    a_, d_ = po * m1 + (17, 15, 2), unit((.25, .55, .80))
    o.append(eti(fige(net(teint(tube(np.array([a_ - d_ * 15, a_, a_ + d_ * 17, a_ + d_ * 19]), [.15, 1.0, 1.15, .4], 5, M["peint_fer"]), ACI * 1.4), 40)), "AID"))
    G = np.array([[po + (13 + 2.5 * math.sin(i * 1.3 + j_), -13 + j_ * 4.6, 6 - i * 6.6 - (g.uniform(0, 4) if i == 4 else 0)) for j_ in range(-2, 3)] for i in range(5)])
    q = feuille3(G, .9, "peint_loque")
    o.append(eti(fige(teint(q, lambda P, N: mel(PAYS[2] * 1.3, PAYS[3], sstep(-1.5, 1.5, P[:, 1] - po[1] + 14 + 2 * np.sin(P[:, 2] / 4))))), "AIG"))
    o.append(eti(fige(poignees([po + (14.5, -13 + .5 * math.sin(i), 4 - 6 * i) for i in range(4)], [(0, 1, .2)] * 4, [(1, 0, 0)] * 4, [3.4] * 4, .7, "fil_or", 1, 3)), "AIG"))
    # ================= jambes bandees, pieds
    vj = fonds([(limb3([HA, HA * .5 + GE * .5 + (3, 1, 0), GE], [21, 18.5, 14.5]), 0), (limb3([GE, GE * .5 + CH * .5 + (-4, 0, 0), CH], [14.5, 14.5, 10.5]), 4), (limb3([CH + (-4, 0, -7), CH + (22, 3, -9.5), CH + (44, 6, -12)], [12.5, 11.5, 7.5]), 5)], 1.9, 3)
    Dj = np.maximum(ronge(vj.D, vj, 1.4, 11, 3, 1.6), .2 - vj.Z)
    for s, nm in ((1, "JAG"), (-1, "JAD")):
        m = np.array((1, s, 1.0))
        q = vj.mesh(Dj, M["peint_loque"], 900, 1)
        if s < 0:
            setV(q, getV(q) * m1)
            q.data.flip_normals()
        o.append(eti(fige(teint(tailler(q, 5, .33, 28, 3), lambda P, N: mel(mel((.120, .095, .075), (.250, .200, .150), sstep(-.1, .2, fbm(P * (1, 1, 3) / 14, 3, 3))), (.060, .044, .036), sstep(40, 6, P[:, 2]) * .8))), nm))
        for t, r_ in ((.18, 0), (.42, .25), (.66, -.2), (.88, .2)):
            c = GE * (1 - t) + CH * t + (-4 * math.sin(PI * t), 0, 0)
            Xa, Na = anneau(vj, Dj, c, unit(np.array((r_, .15, 1.0))), 12, .8, 40)
            o.append(eti(sangle(Xa * m, Na * m, 3.6, 1.5, "peint_loque", (.200, .150, .105), True), nm))
    # ================= la tete voilee
    L = [(ell3((36, 0, 385), (24, 20, 27)), 0), (ell3((47, 0, 364), (13, 12.5, 14)), 6), (miy(ell3((55, 8.5, 394), (7, 9.5, 4.2))), 4), (limb3([(59, 0, 390), (68, 0, 376)], [3.4, 4.2]), 3.5), (miy(ell3((54, 13, 376), (6, 5, 6))), 5),
         ("-", miy(ell3((64, 8.8, 383.5), (8.5, 6.2, 5.6))), 2.5), ("-", ell3((65, 0, 361.5), (6, 8.5, 2.6)), 2)]
    vt = fonds(L, 1.5, 4)
    Dt = vt.D
    # le voile : une vraie nappe, posee sur le crane, qui tombe droit et fait des plis
    nt, HV = 76, np.concatenate([np.linspace(389, 353, 13), [346, 339, 332.4, 332.0, 329.6, 329.2, 322]])
    t_ = np.arange(nt) * TAU / nt - PI
    th = t_ - .42 * np.sin(t_)                                   # plus serre devant, pour le visage
    AX = np.array((34.0, 0, 388))
    rr = np.linspace(0, 60, 121)

    def rayon(c, d):
        """Sortie la plus lointaine du crane le long de chaque rayon."""
        Q = np.asarray(c, float) + d[:, None] * rr[None, :, None]
        E_ = vt.at(Dt, Q.reshape(-1, 3)).reshape(len(d), -1)
        dehors = ((Q < np.array([a[0] for a in vt.ax])) | (Q > np.array([a[-1] for a in vt.ax]))).any(2)
        return np.where((E_ < 0) & ~dehors, rr, 0).max(1)
    LG = []
    for ph in np.radians([8, 26, 44, 60, 74]):
        d = np.stack([math.sin(ph) * np.cos(th), math.sin(ph) * np.sin(th), math.cos(ph) + 0 * th], 1)
        r = rayon(AX, d) + 1.0 + 1.1 * np.sin(11 * th + .4) * sstep(.3, .8, ph)
        LG.append(AX + d * r[:, None])
    te = th + .20 * np.sin(3 * th + 1) + .10 * np.sin(7 * th)
    onde_ = 1 - 2 * np.abs(np.sin(te * 5.0 + .6)) ** .75          # dix plis : dos rond, creux serre
    d = np.stack([np.cos(th), np.sin(th), 0 * th], 1)
    face_ = np.exp(-(th / .66) ** 4)
    fend = 9 * np.exp(-((th - .98) / .07) ** 2) + 7 * np.exp(-((th + 1.75) / .08) ** 2) + 5 * np.exp(-((th - 2.3) / .10) ** 2)
    ourl = 3.0 * np.sin(4 * th + .6) + 1.8 * np.sin(13 * th) + 6 * np.exp(-(th / .8) ** 2) + fend + g.normal(0, .6, nt)
    rc = np.zeros(nt)
    for i, z in enumerate(HV):
        u_ = sstep(384, 330, z)
        r = rayon((AX[0], 0, z), d) if z > 352 else np.zeros(nt)
        pas_ = (HV[i - 1] - z) if i else 0
        rc = np.maximum(r + 1.0, rc + pas_ * (.27 - 2.0 * face_ * (z > 354)))
        rc = np.where(face_ > .5, rc, (np.roll(rc, 1) + 2 * rc + np.roll(rc, -1)) / 4)
        A = 6.2 * u_ * (1 - .96 * face_ * sstep(342, 360, z))
        LG.append(np.stack([AX[0] + np.cos(th) * (rc + A * onde_), np.sin(th) * (rc + A * onde_), z + ourl * sstep(350, 332, z)], 1))
    LG = np.array(LG)
    nl = len(LG)
    ref = LG.copy()
    LG[5:] += g.normal(0, .30, LG[5:].shape) * (1 - .8 * face_)[None, :, None] * np.where(np.arange(nl - 5) < nl - 11, 1, 0)[:, None, None]
    n_ = unit(np.cross(np.roll(LG, -1, 1) - np.roll(LG, 1, 1), np.gradient(LG, axis=0)))
    n_ *= np.sign((n_ * d[None]).sum(2).mean())
    In = (LG - n_ * 1.3)[[nl - 1, nl - 5, nl - 7, nl - 9, nl - 11]]      # doublure
    ni = len(In)
    T_ = np.concatenate([LG, In])
    m_ = len(T_)
    V_ = np.concatenate([T_.reshape(-1, 3), LG[0].mean(0)[None] + (0, 0, .5)])
    F_ = [((i + 1) * nt + j_, (i + 1) * nt + (j_ + 1) % nt, i * nt + (j_ + 1) % nt, i * nt + j_) for i in range(m_ - 1) for j_ in range(nt)] + [(j_, (j_ + 1) % nt, m_ * nt) for j_ in range(nt)]
    q = fige(net(mesh("nappe", V_, F_, M["peint_voile"]), 38))
    dedans = np.append(np.repeat(np.arange(m_) >= nl, nt), False)
    hd = np.append(np.repeat(np.concatenate([np.full(nl - 4, 2), [1, 1], [0, 0], np.full(ni, 2)]), nt), 2)
    creux_ = np.append(np.tile(onde_, m_), 0)
    oy = lambda P: gs(P * (1, 0, 1) + np.abs(P[:, 1:2]) * (0, 1, 0), (57.5, 8.8, 383.5), (7.5, 5.6, 5.0))
    bo = lambda P: gs(P, (61, 0, 361.5), (7, 8.0, 2.8))

    def gaze(P, N):
        c = mel((.420, .345, .255), (.660, .575, .450), sstep(-.2, .25, fbm(P / 14, 3, 3)))
        c = mel(c, c * (.40, .33, .36), sstep(.15, -.8, creux_) * sstep(392, 352, P[:, 2]) * .9)
        c = mel(c, (.230, .150, .110), sstep(.06, .3, fbm(P * (1, 1, .4) / 10 + 5, 3, 9)) * .50)
        c = mel(c, (.270, .036, .030), (hd == 0) * 1.0)                                     # ourlet rouge, galon d'or
        c = mel(c, (.560, .340, .100), (hd == 1) * 1.0)
        c = mel(c, (.030, .018, .022), dedans * .9)
        return mel(c, (.045, .028, .034), np.maximum(oy(P), bo(P)) * 1.2)
    o.append(eti(teint(q, gaze, lambda P, N: .45 * dedans * np.exp(-((P[:, 0] - 60) / 22) ** 2 - (P[:, 1] / 22) ** 2)), "TETE"))
    for s in (1, -1):                                           # yeux et bouche cousus
        c = vt.onto(Dt, [(100, s * 8.8, 383.5)], (1, 0, 0), .8, 90)[0]
        o.append(eti(fige(poignees([c + (0, y, 0) for y in (-3.6, 0, 3.6)] + [c + (.4, 0, 0)], [(0, .25, 1), (0, -.2, 1), (0, .15, 1), (0, 1, .1)], [(1, s * .25, 0)] * 4, [6.2, 6.8, 6.0, 7.2], .85, "fil_or", 1.2, 4)), "TETE"))
    c = vt.onto(Dt, [(100, 0, 361.5)], (1, 0, 0), .8, 90)[0]
    o.append(eti(fige(poignees([c + (-abs(y) * .16, y, 0) for y in (-7.5, -4, -.4, 3.4, 7)], [(0, .2 * (-1) ** i, 1) for i in range(5)], [(1, .05 * y, 0) for y in (-7.5, -4, -.4, 3.4, 7)], [4.6] * 5, .8, "fil_noir", 1.2, 4)), "TETE"))
    # couronne d'aiguilles
    ac = unit((-.30, 0, .95))
    Xc, Nc = anneau(vt, Dt, (33, 0, 398), ac, 20, .9, 60)
    o.append(eti(sangle(Xc, Nc, 2.6, 2.0, "fil_or", None, True), "TETE"))
    B = []
    for i in range(13):
        k = int(round((i + .5) / 13 * 20)) % 20
        d_ = unit(Nc[k] * 1.0 + ac * (.62 + .30 * (i % 2)) + g.normal(0, .06, 3) + (-.30, 0, 0))
        l = (46, 32)[i % 2] * g.uniform(.9, 1.15) * (1 if abs(Nc[k][0]) < .75 or Nc[k][0] < 0 else .62)
        a_ = Xc[k] - d_ * 7
        w_ = unit(np.cross(d_, (.2, .3, 1)))
        c_ = (ACS * 1.6, ACI * 1.3) if i % 3 else ((.300, .170, .050), (.560, .360, .130))
        B.append((np.array([a_, a_ + d_ * (l - 7), a_ + d_ * (l - 6) + w_ * 1.6, a_ + d_ * (l - 2) + w_ * 1.7, a_ + d_ * (l + 1)]), [1.5, 1.35, .95, .9, .5], *c_))
        B.append((np.array([a_ + d_ * (l - 7), a_ + d_ * (l - 6) - w_ * 1.6, a_ + d_ * (l - 2) - w_ * 1.7, a_ + d_ * (l + 1)]), [1.2, .95, .9, .5], *c_))
    o.append(eti(fige(tuyaux(B, "peint_fer", 5, 50)), "TETE"))
    for q in o:                                                 # la tete penche en avant du dos
        if "anim" in q.data.color_attributes and round(float(get_col(q, "anim")[0, 1]) * 64) == MV.ETIQ.index("TETE"):
            setV(q, getV(q) + betes3_rig.TETR)
    # ================= sur les epaules : un pan de mur, un cordage et sa poulie
    P0 = v.onto(D, [(-8, -58, 420)], (0, 0, 1), 0, 200)[0]
    R_ = matrice((14, 6, 24), P0 - (0, 0, 3))
    Pb, Ub = [], []
    for j_, (n, z_) in enumerate(((3, 3), (3, 11), (2, 19), (1, 27))):
        for i in range(n):
            Pb.append(((i - (n - 1) / 2) * 17 + (4 if j_ % 2 else -2), .8 * math.sin(i + j_), z_))
    Pb = R_(np.array(Pb))
    ro = R_(np.eye(3)) - R_(np.zeros((1, 3)))
    o.append(pave(Pb, np.tile(ro[2], (len(Pb), 1)), np.tile(ro[0], (len(Pb), 1)) + g.normal(0, .08, (len(Pb), 3)), np.tile((8.0, 7.0, 3.9), (len(Pb), 1)), mel((.38, .125, .066), (.180, .058, .042), g.random(len(Pb))), "peint_brique", 7, .07))
    Xr = colle(v, D, spline([(14, 66, 356), (-30, 70, 352), (-66, 40, 320), (-76, -8, 268), (-60, -56, 226), (-10, -78, 210)], 24), 2.0)[0]
    o.append(fige(tuyaux([(Xr, [2.5 if i % 2 else 2.0 for i in range(24)], (.255, .185, .105), (.330, .245, .140))], "peint_loque", 5, 60)))
    c = Xr[15]
    n_ = unit(c - (-8, 0, c[2]))
    o.append(fige(bloc_(tuple(c + n_ * 5 - (0, 0, 9)), (4.0, 7.5, 11.0), 77, np.array((.190, .115, .060)), 120, (0, 0, math.degrees(math.atan2(n_[1], n_[0]))), .4, 2, "peint_loque", .05)))
    # ================= les fils qui se tendront (Appel) : plies en deux sous le manteau
    for i in range(6):
        y = -30 + 12 * i
        a_, b_ = np.array((-34.0, y, 276)), np.array((-34.0, y, 52))
        q = tuyaux([(np.array([a_, b_, b_ + (3.0, 0, 0), a_ + (3.0, 0, 0)]), [1.3, 1.3, 1.3, .5], (.520, .310, .090), (.700, .450, .150))], "peint_fer", 4, 80)
        o.append(eti(fige(q), "P%d" % (i + 1)))
    finir(o, "SM_C_Ravaudeur", 45000, 2048, pied=(0, 150, .35), az=-34, el=16, vues=(("jeu", -38, 40), ("face", -14, 6), ("cote", -90, 4), ("dos", 142, 26), ("tete", -26, 16, .34, (30, 0, 340)), ("dessus", -90, 56)))


# ------------------------------------------------------------------ Lancement
if __name__ == "__main__":
    for what in sys.argv[sys.argv.index("--") + 1:]:
        if what.startswith("rig="):
            betes3_rig.lance(what[4:].split("/"))
            continue
        CUIT[0] = not what.startswith("k_")
        globals()[what[2:] if what.startswith("k_") else what]()
    log("FINI")
